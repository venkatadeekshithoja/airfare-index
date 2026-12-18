"""End-to-end build: clean -> index -> hypothesis tests -> figures/dashboard/API files."""

import json

import pandas as pd

from . import config, index, report, stats
from .clean import clean, load_raw


def _fmt_p(p: float) -> str:
    return "< 0.001" if p < 0.001 else f"{p:.3f}"


def _records(df: pd.DataFrame) -> list[dict]:
    out = df.copy()
    for col in out.columns:
        if pd.api.types.is_datetime64_any_dtype(out[col]):
            out[col] = out[col].dt.strftime("%Y-%m-%d")
    return json.loads(out.to_json(orient="records"))


def build() -> dict:
    for d in (config.OUTPUT_DIR, config.FIG_DIR, config.TABLE_DIR):
        d.mkdir(parents=True, exist_ok=True)

    quotes, latest = load_raw()
    if quotes.empty:
        raise SystemExit("No data. Run `python run.py collect` first.")
    cleaned, clean_log = clean(quotes, latest)
    cleaned.to_csv(config.DATA_DIR / "quotes_clean.csv", index=False)

    last_day = cleaned["collected_on"].max()
    snapshot = cleaned[cleaned["collected_on"] == last_day]
    direct = snapshot[snapshot["direct_only"] == 1].copy()
    any_stop = snapshot[snapshot["direct_only"] == 0].copy()
    print(f"Clean rows: {len(cleaned)}; analysis sample (non-stop, {last_day:%Y-%m-%d}): {len(direct)}")

    idx = index.departure_indices(direct)
    idx["lead"] = index.lead_time_index(direct)
    idx["collection"] = index.collection_index(cleaned[cleaned["direct_only"] == 1])
    dist_w = index.distance_weights(direct)
    idx["daily_distance"] = index.departure_indices(direct, dist_w)["daily"]
    idx["monthly_distance"] = index.departure_indices(direct, dist_w)["monthly"]
    idx["monthly_any_stop"] = index.departure_indices(any_stop)["monthly"]
    idx["monthly_jevons"] = index.matched_jevons(direct, "departure_month", config.INDEX_BASE_MONTH)

    results = stats.run_all(direct, cleaned[cleaned["direct_only"] == 1])

    tables = {
        "index_daily": idx["daily"],
        "index_weekly": idx["weekly"],
        "index_monthly": idx["monthly"],
        "index_lead_time": idx["lead"],
        "index_collection_series": idx["collection"],
        "index_daily_distance_weighted": idx["daily_distance"],
        "index_monthly_distance_weighted": idx["monthly_distance"],
        "index_monthly_any_stop": idx["monthly_any_stop"],
        "index_monthly_matched_jevons": idx["monthly_jevons"],
        "hypothesis_tests": results["tests"],
        "route_descriptives": results["routes"],
        "by_lead_window": results["by_window"],
        "by_day_of_week": results["by_dow"],
        "by_carrier": results["by_airline"],
        "by_time_of_day": results["by_time_band"],
        "by_festive": results["by_festive"],
        "regression_coefficients": results["regression"],
        "regression_anova": results["anova"],
        "day_on_day_pairs": results["day_on_day"],
    }
    for name, table in tables.items():
        keep_index = name.startswith(("route_", "by_", "regression_"))
        table.to_csv(config.TABLE_DIR / f"{name}.csv", index=keep_index)
    (config.TABLE_DIR / "regression_summary.txt").write_text(str(results["model"].summary()))
    pd.Series(clean_log, name="rows").rename_axis("step").to_csv(config.TABLE_DIR / "cleaning_log.csv")

    api = {
        "collected_on": f"{last_day:%Y-%m-%d}",
        "base_month": config.INDEX_BASE_MONTH,
        "lead_base_window": config.LEAD_BASE_WINDOW,
        "routes": config.ROUTES,
        "daily": _records(idx["daily"]),
        "weekly": _records(idx["weekly"]),
        "monthly": _records(idx["monthly"]),
        "lead_time": _records(idx["lead"]),
        "collection_series": _records(idx["collection"]),
    }
    (config.OUTPUT_DIR / "index.json").write_text(json.dumps(api, indent=1))

    figures = report.make_figures(direct, idx, results)
    pairs = results["day_on_day"]

    lead = idx["lead"].set_index("lead_window")["index"]
    monthly = idx["monthly"].set_index("departure_month")["index"]
    festive_row = results["tests"].set_index("id").loc["H4"]
    routes = results["routes"]
    kpis = {
        "Non-stop quotes analyzed": f"{len(direct):,}",
        "Routes priced": f"{direct['route'].nunique()} / {len(config.ROUTES)}",
        "Departure dates": f"{direct['departure_date'].nunique()}",
        "Median fare": f"INR {direct['price'].median():,.0f}",
        "T+1 vs T+30 index": f"{lead.get('T+1', float('nan')):.0f}",
        "Widest route max/min": f"{routes['max_min_ratio'].max():.2f}x",
        "Collection days": f"{cleaned['collected_on'].nunique()}",
    }
    if not pairs.empty:
        kpis["Fares changed day-on-day"] = f"{100 * (pairs['log_change'] != 0).mean():.0f}%"
    meta = {"collected": f"{last_day:%d %b %Y}", "days": cleaned["collected_on"].nunique(), "kpis": kpis, "api": {"monthly": api["monthly"]}}
    (config.OUTPUT_DIR / "dashboard.html").write_text(report.make_dashboard(direct, idx, results, meta))

    tests_md = "\n".join(
        f"| {r.id} | {r.hypothesis} | {r.test} | {r.statistic} | {_fmt_p(r.p_value)} | {r.effect_size} | {r.decision} |"
        for r in results["tests"].itertuples()
    )
    coef_md = "\n".join(
        f"| {name} | {row.coef:.4f} | {row.effect_pct:+.1f}% | {_fmt_p(row.p_value)} |"
        for name, row in results["regression"].iterrows()
    )
    model = results["model"]
    summary = f"""# Results summary (auto-generated)

Collection date: {last_day:%d %B %Y}. Source: Travelpayouts/Aviasales Data API.
Sample: lowest non-stop one-way economy fare per route per departure date.

## Data pipeline

| Step | Rows |
|---|---|
| Raw quotes (all samples, all collection days) | {clean_log['raw_rows']} |
| After removing missing values | {clean_log['after_missing']} |
| After staleness filter (observed within 7 days) | {clean_log['after_staleness']} |
| After non-stop consistency check | {clean_log['after_nonstop_check']} |
| Implausible fares removed (< 0.25x or > 4x route median) | {clean_log['outliers_flagged']} |
| Clean rows | {clean_log['clean_rows']} |
| Analysis sample (non-stop, latest collection) | {len(direct)} |

## Key indicators

{chr(10).join(f'- **{k}:** {v}' for k, v in kpis.items())}

## Monthly index by departure month ({config.INDEX_BASE_MONTH} = 100)

{idx['monthly'][['departure_month', 'index', 'routes_priced', 'avg_fare']].to_markdown(index=False)}

Distance-weighted (sensitivity): {', '.join(f"{r.departure_month}: {r.index:.1f}" for r in idx['monthly_distance'].itertuples())}
Matched-model Jevons (cross-check): {', '.join(f"{r.departure_month}: {r.index:.1f} ({r.matched_routes} routes)" for r in idx['monthly_jevons'].itertuples())}
Any-stops sample (robustness): {', '.join(f"{r.departure_month}: {r.index:.1f}" for r in idx['monthly_any_stop'].itertuples())}

## Collection-date series (T+7 to T+37 horizon, first collection day = 100)

{idx['collection'][['collected_on', 'index', 'routes_priced', 'n_quotes', 'avg_fare']].assign(collected_on=lambda t: t['collected_on'].dt.strftime('%Y-%m-%d')).to_markdown(index=False)}

Day-on-day re-observed pairs: {len(pairs)} (up: {int((pairs['log_change'] > 0).sum()) if not pairs.empty else 0}, down: {int((pairs['log_change'] < 0).sum()) if not pairs.empty else 0}, unchanged: {int((pairs['log_change'] == 0).sum()) if not pairs.empty else 0}).

## Lead-time index ({config.LEAD_BASE_WINDOW} = 100)

{idx['lead'][['lead_window', 'index', 'routes_priced', 'avg_fare']].to_markdown(index=False)}

## Hypothesis tests (alpha = 0.05)

| ID | Hypothesis | Test | Statistic | p-value | Effect size | Decision |
|---|---|---|---|---|---|---|
{tests_md}

## Multivariate model

OLS on log fare with route fixed effects, HC3 robust standard errors.
n = {int(model.nobs)}, R-squared = {model.rsquared:.3f}, adjusted R-squared = {model.rsquared_adj:.3f}.

| Term | Coefficient | Effect on fare | p-value |
|---|---|---|---|
{coef_md}

## Route descriptives

{routes.to_markdown()}

## Figures

{chr(10).join(f'- figures/{f}' for f in figures)}
"""
    (config.OUTPUT_DIR / "results.md").write_text(summary)
    print(f"Wrote {len(tables)} tables, {len(figures)} figures, dashboard.html, index.json, results.md")
    return {"direct": direct, "idx": idx, "results": results, "clean_log": clean_log}

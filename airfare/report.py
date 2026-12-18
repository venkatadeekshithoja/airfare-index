"""Static report figures (PNG) and an interactive HTML dashboard."""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from . import config

plt.rcParams.update(
    {
        "figure.dpi": 110,
        "savefig.dpi": 110,
        "font.family": "serif",
        "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
    }
)


def _save(fig, name: str) -> str:
    config.FIG_DIR.mkdir(parents=True, exist_ok=True)
    path = config.FIG_DIR / f"{name}.png"
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)
    return path.name


def _shade_festive(ax) -> None:
    for start, end in config.FESTIVE_PERIODS:
        ax.axvspan(pd.Timestamp(start), pd.Timestamp(end), color="#f4a261", alpha=0.2, lw=0)


def make_figures(df: pd.DataFrame, idx: dict, results: dict) -> list[str]:
    names = []

    daily = idx["daily"].dropna(subset=["index"])
    fig, ax = plt.subplots(figsize=(7.5, 3.4))
    _shade_festive(ax)
    ax.plot(daily["departure_date"], daily["index"], color="#1d3557", lw=0.8, alpha=0.6, label="Daily TPD index")
    ax.axhline(100, color="grey", lw=0.8, ls="--")
    ax.plot(daily["departure_date"], daily["index"].rolling(7, center=True, min_periods=3).mean(), color="#e63946", lw=1.8, label="7-day centered average")
    ax.legend(frameon=False, fontsize=8)
    ax.set_title(f"Daily Airfare Price Index by departure date ({config.INDEX_BASE_MONTH} = 100)")
    ax.set_ylabel("Index")
    ax.set_xlabel("Departure date (shaded: festive period)")
    names.append(_save(fig, "fig1_daily_index"))

    lead = idx["lead"]
    fig, ax = plt.subplots(figsize=(6, 3.2))
    ax.bar(lead["lead_window"], lead["index"], color="#457b9d")
    ax.axhline(100, color="grey", lw=0.8, ls="--")
    for x, y in zip(lead["lead_window"], lead["index"]):
        ax.text(x, y + 1, f"{y:.0f}", ha="center", fontsize=9)
    ax.set_title(f"Lead-time index by advance-purchase window ({config.LEAD_BASE_WINDOW} = 100)")
    ax.set_ylabel("Index")
    ax.set_xlabel("Advance-purchase window")
    names.append(_save(fig, "fig2_lead_time_index"))

    fig, ax = plt.subplots(figsize=(6.5, 3.4))
    ax.scatter(df["lead_days"], 100 * np.expm1(df["rel_log_price"]),
               s=6, alpha=0.3, color="#457b9d")
    curve = df.groupby("lead_days")["rel_log_price"].mean().rolling(7, center=True, min_periods=3).mean()
    ax.plot(curve.index, 100 * np.expm1(curve), color="#e63946", lw=2)
    ax.axhline(0, color="grey", lw=0.8, ls="--")
    ax.set_title("Lead-time curve: fare relative to route average")
    ax.set_xlabel("Days between observation and departure")
    ax.set_ylabel("% vs route average")
    names.append(_save(fig, "fig3_lead_time_curve"))

    heat = df.pivot_table(index="route", columns="departure_week", values="rel_log_price", aggfunc="mean")
    heat = 100 * np.expm1(heat)
    fig, ax = plt.subplots(figsize=(8, 5.2))
    im = ax.imshow(heat.values, aspect="auto", cmap="RdYlGn_r", vmin=-40, vmax=40)
    ax.set_yticks(range(len(heat.index)), heat.index, fontsize=8)
    ax.set_xticks(range(len(heat.columns)), [c.strftime("%d %b") for c in heat.columns], rotation=90, fontsize=7)
    ax.set_title("Sector heatmap: weekly fare vs route average (%)")
    ax.set_xlabel("Departure week starting")
    fig.colorbar(im, ax=ax, shrink=0.8, label="% vs route average")
    names.append(_save(fig, "fig4_route_week_heatmap"))

    for key, col, title, fname in [
        ("by_dow", "dow", "Fare by departure day of week", "fig5_day_of_week"),
        ("by_airline", "airline_name", "Fare by carrier (same routes)", "fig6_carrier"),
        ("by_time_band", "time_band", "Fare by departure time of day", "fig7_time_of_day"),
    ]:
        table = results[key]
        fig, ax = plt.subplots(figsize=(6, 3))
        colors = ["#e63946" if v > 0 else "#2a9d8f" for v in table["vs_route_avg_pct"]]
        ax.bar([str(i) for i in table.index], table["vs_route_avg_pct"], color=colors)
        ax.axhline(0, color="grey", lw=0.8)
        for i, (v, n) in enumerate(zip(table["vs_route_avg_pct"], table["n"])):
            ax.text(i, v + (0.5 if v >= 0 else -1.5), f"{v:+.1f}%\n(n={n})", ha="center", fontsize=7)
        ax.set_title(title)
        ax.set_ylabel("% vs route average")
        names.append(_save(fig, fname))

    routes = results["routes"].sort_values("median")
    fig, ax = plt.subplots(figsize=(6.5, 4.6))
    order = list(routes.index)
    ax.boxplot([df.loc[df["route"] == r, "price"] for r in order], vert=False, showfliers=False)
    ax.set_yticks(range(1, len(order) + 1), order, fontsize=8)
    ax.set_title("Fare distribution by route (non-stop, lowest daily fare)")
    ax.set_xlabel("Fare (INR)")
    names.append(_save(fig, "fig8_route_distribution"))

    monthly = idx["monthly"]
    fig, ax = plt.subplots(figsize=(5, 3))
    ax.bar(monthly["departure_month"], monthly["index"], color="#1d3557")
    ax.axhline(100, color="grey", lw=0.8, ls="--")
    for x, y in zip(monthly["departure_month"], monthly["index"]):
        ax.text(x, y + 1, f"{y:.1f}", ha="center", fontsize=9)
    ax.set_title("Monthly Airfare Price Index by departure month")
    ax.set_ylabel("Index")
    names.append(_save(fig, "fig9_monthly_index"))

    pairs = results.get("day_on_day")
    if pairs is not None and not pairs.empty:
        change = 100 * np.expm1(pairs["log_change"])
        fig, ax = plt.subplots(figsize=(6, 3.2))
        ax.hist(change.clip(-30, 30), bins=30, color="#457b9d", edgecolor="white")
        ax.axvline(0, color="grey", lw=0.8, ls="--")
        ax.set_title(f"Day-on-day change in re-observed fares (n = {len(pairs)})")
        ax.set_xlabel("Change in fare for the same route and departure date (%)")
        ax.set_ylabel("Number of fares")
        names.append(_save(fig, "fig10_day_on_day_change"))
    return names


def make_dashboard(df: pd.DataFrame, idx: dict, results: dict, meta: dict) -> str:
    daily = idx["daily"].dropna(subset=["index"])
    figs = []

    f = go.Figure()
    f.add_trace(go.Scatter(x=daily["departure_date"], y=daily["index"], name="APIx (equal weights)",
                           line=dict(color="#1d3557")))
    alt = idx["daily_distance"].dropna(subset=["index"])
    f.add_trace(go.Scatter(x=alt["departure_date"], y=alt["index"], name="APIx (distance weights)",
                           line=dict(color="#e76f51", dash="dot")))
    for start, end in config.FESTIVE_PERIODS:
        f.add_vrect(x0=str(start), x1=str(end), fillcolor="#f4a261", opacity=0.2, line_width=0,
                    annotation_text="Festive", annotation_position="top left")
    f.add_hline(y=100, line_dash="dash", line_color="grey")
    f.update_layout(title=f"Daily Airfare Price Index by departure date ({config.INDEX_BASE_MONTH} = 100)")
    figs.append(f)

    lead = idx["lead"]
    figs.append(px.bar(lead, x="lead_window", y="index", text_auto=".0f",
                       title=f"Lead-time elasticity: index by booking window ({config.LEAD_BASE_WINDOW} = 100)"))

    heat = df.pivot_table(index="route", columns="departure_week", values="rel_log_price", aggfunc="mean")
    heat = (100 * np.expm1(heat)).round(1)
    figs.append(px.imshow(heat, x=[c.strftime("%d %b") for c in heat.columns], color_continuous_scale="RdYlGn_r",
                          zmin=-40, zmax=40, aspect="auto",
                          title="Sector heatmap: weekly fare vs route average (%)"))

    route_sel = df.sort_values("departure_date")
    figs.append(px.line(route_sel, x="departure_date", y="price", color="route",
                        title="Lowest non-stop fare by route and departure date (INR)"))

    for key, title in [("by_dow", "Fare by day of week (% vs route average)"),
                       ("by_airline", "Fare by carrier (% vs route average)"),
                       ("by_time_band", "Fare by departure time (% vs route average)")]:
        t = results[key].reset_index()
        figs.append(px.bar(t, x=t.columns[0], y="vs_route_avg_pct", text="vs_route_avg_pct", title=title))

    tests = results["tests"][["id", "hypothesis", "test", "statistic", "p_value", "decision"]].copy()
    tests["p_value"] = tests["p_value"].map(lambda p: f"{p:.2e}")
    routes = results["routes"].reset_index()

    body = "".join(
        f'<section id="chart-{i}">{fig.to_html(full_html=False, include_plotlyjs=False)}</section>'
        for i, fig in enumerate(figs, start=1)
    )
    cards = "".join(
        f"<div class='card'><div class='v'>{v}</div><div class='k'>{k}</div></div>" for k, v in meta["kpis"].items()
    )
    return f"""<!doctype html><html><head><meta charset="utf-8">
<title>India Airfare Price Index (APIx)</title>
<script src="https://cdn.plot.ly/plotly-2.35.2.min.js"></script>
<style>body{{font-family:system-ui,sans-serif;margin:24px;max-width:1200px;color:#1d3557}}
.cards{{display:flex;gap:12px;flex-wrap:wrap}}.card{{background:#f1faee;padding:12px 16px;border-radius:8px;min-width:150px}}
.v{{font-size:22px;font-weight:700}}.k{{font-size:12px;color:#457b9d}}
table{{border-collapse:collapse;font-size:13px;margin:12px 0}}td,th{{border:1px solid #ccc;padding:4px 8px}}
.note{{font-size:12px;color:#555}}</style></head><body>
<section id="overview"><h1>India Airfare Price Index (APIx)</h1>
<p class="note">SIH problem statement 26056 prototype. Source: Travelpayouts/Aviasales Data API
(lowest one-way economy fare per route and departure date). Collected {meta['collected']}.
Basket: {len(config.ROUTES)} routes. Non-stop fares only. Collection days: {meta['days']}.</p>
<div class="cards">{cards}</div></section>
{body}
<section id="tests"><h2>Hypothesis tests</h2>{tests.to_html(index=False)}</section>
<h2>Route statistics</h2>{routes.to_html(index=False)}
<script type="application/json" id="index-data">{json.dumps(meta['api'])}</script>
</body></html>"""

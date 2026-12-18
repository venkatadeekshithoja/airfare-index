"""Descriptive statistics and hypothesis tests for the study.

H1  Advance-purchase window affects fares.
H2  Departure day of week affects fares.
H3  Fares differ between carriers on the same routes.
H4  Fares are higher in the festive (year-end holiday) period.
H5  Departure time of day affects fares.
H6  Re-observed fares drift systematically from one collection day to the next.

Pooled tests use the route-relative log fare (log fare minus the route mean),
so differences in route price levels do not drive the results. A multivariate
OLS model with route fixed effects estimates each factor holding others fixed.
"""

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.anova import anova_lm

from . import config

ALPHA = 0.05
MIN_GROUP_SIZE = 20


def pct(log_diff: float) -> float:
    return round(100 * (np.exp(log_diff) - 1), 2)


def describe_routes(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("route")["price"]
    out = pd.DataFrame(
        {
            "n": g.size(),
            "mean": g.mean().round(0),
            "median": g.median().round(0),
            "min": g.min(),
            "max": g.max(),
            "std": g.std().round(0),
        }
    )
    out["cv_pct"] = (100 * out["std"] / out["mean"]).round(1)
    out["max_min_ratio"] = (out["max"] / out["min"]).round(2)
    out["distance_km"] = df.groupby("route")["distance_km"].first()
    out["fare_per_km"] = (out["median"] / out["distance_km"]).round(2)
    return out.sort_values("median", ascending=False)


def group_summary(df: pd.DataFrame, col: str) -> pd.DataFrame:
    g = df.groupby(col, observed=True)
    out = pd.DataFrame(
        {
            "n": g.size(),
            "median_fare": g["price"].median().round(0),
            "mean_rel_log": g["rel_log_price"].mean(),
        }
    )
    out["vs_route_avg_pct"] = out["mean_rel_log"].map(pct)
    return out.drop(columns="mean_rel_log")


def kruskal(df: pd.DataFrame, col: str, name: str, hypothesis: str) -> dict:
    groups = {
        k: v["rel_log_price"].values
        for k, v in df.groupby(col, observed=True)
        if len(v) >= MIN_GROUP_SIZE
    }
    h, p = stats.kruskal(*groups.values())
    n = sum(len(v) for v in groups.values())
    # Epsilon-squared effect size for Kruskal-Wallis.
    eps2 = (h - len(groups) + 1) / (n - len(groups))
    return {
        "id": name,
        "hypothesis": hypothesis,
        "test": "Kruskal-Wallis H",
        "statistic": round(float(h), 3),
        "df": len(groups) - 1,
        "p_value": float(p),
        "effect_size": f"epsilon^2 = {eps2:.3f}",
        "n": n,
        "groups": list(map(str, groups)),
        "decision": "Reject H0" if p < ALPHA else "Fail to reject H0",
    }


def test_lead_time(df: pd.DataFrame) -> list[dict]:
    data = df.dropna(subset=["lead_window"])
    kw = kruskal(
        data,
        "lead_window",
        "H1",
        "H0: fares do not differ across advance-purchase windows",
    )
    rho, p = stats.spearmanr(df["lead_days"], df["rel_log_price"])
    spearman = {
        "id": "H1b",
        "hypothesis": "H0: no monotonic association between lead days and fare",
        "test": "Spearman rank correlation",
        "statistic": round(float(rho), 3),
        "df": None,
        "p_value": float(p),
        "effect_size": f"rho = {rho:.3f}",
        "n": len(df),
        "groups": [],
        "decision": "Reject H0" if p < ALPHA else "Fail to reject H0",
    }
    # Festive departures cluster at short lead times in a single snapshot, so
    # the lead-time effect is re-tested on non-festive departures only.
    non_festive = kruskal(
        data[~data["festive"]],
        "lead_window",
        "H1c",
        "H0: fares do not differ across windows (non-festive departures only)",
    )
    return [kw, spearman, non_festive]


def test_festive(df: pd.DataFrame) -> dict:
    festive = df.loc[df["festive"], "rel_log_price"]
    regular = df.loc[~df["festive"], "rel_log_price"]
    u, p = stats.mannwhitneyu(festive, regular, alternative="greater")
    # Rank-biserial correlation as effect size.
    r = 1 - 2 * u / (len(festive) * len(regular))
    return {
        "id": "H4",
        "hypothesis": "H0: festive-period fares are not higher than other fares",
        "test": "Mann-Whitney U (one-sided)",
        "statistic": round(float(u), 1),
        "df": None,
        "p_value": float(p),
        "effect_size": f"rank-biserial r = {-r:.3f}; median premium = "
        f"{pct(festive.median() - regular.median())}%",
        "n": len(festive) + len(regular),
        "groups": ["festive", "regular"],
        "decision": "Reject H0" if p < ALPHA else "Fail to reject H0",
    }


def day_on_day_pairs(df: pd.DataFrame) -> pd.DataFrame:
    """Match each route and departure date across consecutive collection days.

    Only pairs whose later quote was observed more recently are kept, so an
    unchanged cached quote is not counted as an unchanged price.
    """
    days = sorted(df["collected_on"].unique())
    cols = ["route", "departure_date", "price", "observed_on"]
    pairs = []
    for earlier, later in zip(days, days[1:]):
        merged = df.loc[df["collected_on"] == earlier, cols].merge(
            df.loc[df["collected_on"] == later, cols],
            on=["route", "departure_date"],
            suffixes=("_before", "_after"),
        )
        merged = merged[merged["observed_on_after"] > merged["observed_on_before"]]
        pairs.append(merged.assign(collected_before=earlier, collected_after=later))
    out = pd.concat(pairs, ignore_index=True) if pairs else pd.DataFrame()
    if not out.empty:
        out["log_change"] = np.log(out["price_after"] / out["price_before"])
    return out


def test_day_on_day(pairs: pd.DataFrame) -> dict | None:
    if len(pairs) < MIN_GROUP_SIZE:
        return None
    changes = pairs["log_change"]
    nonzero = changes[changes != 0]
    w, p = stats.wilcoxon(nonzero)
    return {
        "id": "H6",
        "hypothesis": "H0: re-observed fares show no systematic day-on-day change",
        "test": "Wilcoxon signed-rank",
        "statistic": round(float(w), 1),
        "df": None,
        "p_value": float(p),
        "effect_size": f"{100 * (changes != 0).mean():.0f}% of fares changed; "
        f"median |change| = {100 * np.expm1(changes.abs().median()):.1f}%; "
        f"mean change = {pct(changes.mean()):+.2f}%",
        "n": len(changes),
        "groups": ["up", "down"],
        "decision": "Reject H0" if p < ALPHA else "Fail to reject H0",
    }


def regression(df: pd.DataFrame):
    data = df.dropna(subset=["lead_window", "time_band", "airline"]).copy()
    keep = data["airline"].value_counts()
    data = data[data["airline"].isin(keep[keep >= MIN_GROUP_SIZE].index)]
    data["lead_window"] = data["lead_window"].astype(str)
    data["dow"] = data["dow"].astype(str)
    data["time_band"] = data["time_band"].astype(str)
    data["festive"] = data["festive"].astype(int)
    formula = (
        "log_price ~ C(route)"
        f" + C(lead_window, Treatment('{config.LEAD_BASE_WINDOW}'))"
        " + C(dow, Treatment('Tue'))"
        " + C(airline, Treatment('6E'))"
        " + C(time_band, Treatment('Day (08-17)'))"
        " + festive"
    )
    model = smf.ols(formula, data=data).fit(cov_type="HC3")
    anova = anova_lm(smf.ols(formula, data=data).fit(), typ=2)
    coefs = pd.DataFrame(
        {
            "coef": model.params,
            "std_err": model.bse,
            "p_value": model.pvalues,
            "effect_pct": model.params.map(pct),
        }
    )
    coefs = coefs[~coefs.index.str.startswith("C(route)") & (coefs.index != "Intercept")]
    return model, coefs, anova


def run_all(df: pd.DataFrame, panel: pd.DataFrame | None = None) -> dict:
    """Tests on the latest snapshot `df`; H6 uses all collection days in `panel`."""
    tests = test_lead_time(df)
    tests.append(
        kruskal(df, "dow", "H2", "H0: fares do not differ by departure day of week")
    )
    tests.append(
        kruskal(df, "airline_name", "H3", "H0: fares do not differ between carriers")
    )
    tests.append(test_festive(df))
    tests.append(
        kruskal(
            df.dropna(subset=["time_band"]),
            "time_band",
            "H5",
            "H0: fares do not differ by departure time of day",
        )
    )
    pairs = day_on_day_pairs(panel) if panel is not None else pd.DataFrame()
    h6 = test_day_on_day(pairs) if not pairs.empty else None
    if h6:
        tests.append(h6)
    model, coefs, anova = regression(df)
    return {
        "tests": pd.DataFrame(tests),
        "day_on_day": pairs,
        "routes": describe_routes(df),
        "by_window": group_summary(df.dropna(subset=["lead_window"]), "lead_window").reindex(
            [w for w in config.LEAD_WINDOWS if w in set(df["lead_window"].dropna())]
        ),
        "by_dow": group_summary(df, "dow"),
        "by_airline": group_summary(df, "airline_name")
        .query(f"n >= {MIN_GROUP_SIZE}")
        .sort_values("vs_route_avg_pct"),
        "by_time_band": group_summary(df.dropna(subset=["time_band"]), "time_band"),
        "by_festive": group_summary(df, "festive"),
        "regression": coefs,
        "anova": anova,
        "model": model,
    }

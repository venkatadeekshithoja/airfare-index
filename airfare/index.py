"""Airfare Price Index (APIx) construction.

Web-scraped fares are unbalanced: on a given departure day only some basket
routes are quoted. A fixed-basket index would then mix route composition with
price change. The headline index therefore uses the weighted Time-Product
Dummy (TPD) method used by statistical offices for scanner and web data:

    ln p(r,t) = a_r + d_t + e(r,t)

estimated by weighted least squares, with route fixed effects a_r and period
effects d_t. The index is 100 * exp(d_t - mean of d over the base period).
Each route's observations are weighted w_r / n_r so that every route counts
in proportion to its basket weight, not to how often it happens to be quoted.

A matched-model Jevons index (geometric mean of route price relatives) is kept
as a transparent cross-check for balanced comparisons.
"""

import numpy as np
import pandas as pd

from . import config


def geometric_mean(values) -> float:
    values = np.asarray(values, dtype=float)
    return float(np.exp(np.log(values).mean()))


def weighted_geometric_index(relatives: pd.Series, weights: dict[str, float]) -> float:
    """Aggregate route price relatives (indexed by route) into one index value."""
    w = pd.Series({route: weights.get(route, 0.0) for route in relatives.index}, dtype=float)
    if w.sum() <= 0:
        return float("nan")
    w = w / w.sum()
    return float(100 * np.exp((w * np.log(relatives)).sum()))


def tpd_effects(df: pd.DataFrame, period_col: str, weights: dict[str, float]) -> pd.Series:
    """Weighted TPD regression; returns the log period effect d_t for each period."""
    data = df[df["route"].map(lambda r: weights.get(r, 0) > 0)]
    periods = sorted(data[period_col].unique())
    routes = sorted(data["route"].unique())
    n_route = data["route"].map(data["route"].value_counts())
    obs_w = data["route"].map(weights) / n_route

    # Period dummies (first period is the reference) and route dummies (all routes).
    p_idx = data[period_col].map({p: i for i, p in enumerate(periods)}).to_numpy()
    r_idx = data["route"].map({r: i for i, r in enumerate(routes)}).to_numpy()
    X = np.zeros((len(data), len(routes) + len(periods) - 1))
    X[np.arange(len(data)), r_idx] = 1.0
    has_period = p_idx > 0
    X[np.flatnonzero(has_period), len(routes) + p_idx[has_period] - 1] = 1.0
    y = np.log(data["price"].to_numpy(dtype=float))
    sw = np.sqrt(obs_w.to_numpy(dtype=float))
    beta, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
    effects = np.concatenate([[0.0], beta[len(routes):]])
    return pd.Series(effects, index=periods)


def tpd_index(
    df: pd.DataFrame,
    period_col: str,
    base_periods,
    weights: dict[str, float] | None = None,
    min_routes: int = 1,
) -> pd.DataFrame:
    weights = weights or config.ROUTE_WEIGHTS
    g = df.groupby(period_col)
    counts = pd.DataFrame(
        {
            "routes_priced": g["route"].nunique(),
            "n_quotes": g.size(),
            "avg_fare": g["price"].apply(geometric_mean).round(0),
        }
    )
    # Periods with too few routes are excluded from estimation, not just hidden.
    keep = counts.index[counts["routes_priced"] >= min_routes]
    effects = tpd_effects(df[df[period_col].isin(keep)], period_col, weights)
    base = [p for p in effects.index if p in set(base_periods)]
    if not base:
        raise ValueError(f"No base periods present for {period_col}")
    level = 100 * np.exp(effects - effects[base].mean())
    out = counts.join(level.rename("index")).reset_index()
    out["index"] = out["index"].round(2)
    return out[[period_col, "index", "routes_priced", "n_quotes", "avg_fare"]]


def departure_indices(df: pd.DataFrame, weights: dict[str, float] | None = None) -> dict:
    """Daily, weekly and monthly APIx by departure date (base month = 100)."""
    in_base = df["departure_month"] == config.INDEX_BASE_MONTH
    base_days = df.loc[in_base, "departure_date"].unique()
    base_weeks = df.loc[in_base, "departure_week"].unique()
    return {
        "daily": tpd_index(df, "departure_date", base_days, weights, config.MIN_ROUTES_PER_DAY),
        "weekly": tpd_index(df, "departure_week", base_weeks, weights),
        "monthly": tpd_index(df, "departure_month", [config.INDEX_BASE_MONTH], weights),
    }


def lead_time_index(df: pd.DataFrame, weights: dict[str, float] | None = None) -> pd.DataFrame:
    """Index by advance-purchase window (base window = 100)."""
    data = df.dropna(subset=["lead_window"])
    out = tpd_index(data, "lead_window", [config.LEAD_BASE_WINDOW], weights)
    order = list(config.LEAD_WINDOWS)
    return out.sort_values("lead_window", key=lambda s: s.map(order.index)).reset_index(drop=True)


def collection_index(df: pd.DataFrame, weights: dict[str, float] | None = None) -> pd.DataFrame:
    """Headline time series by collection date for a fixed booking horizon.

    Each collection day prices the basket for departures 7-37 days ahead
    (T+7 to T+30). The first collection day is the base (= 100). The series
    gains one point for every scheduled daily collection.
    """
    data = df[df["lead_days"].between(7, 37)]
    return tpd_index(data, "collected_on", [data["collected_on"].min()], weights)


def matched_jevons(df: pd.DataFrame, period_col: str, base_period, weights=None) -> pd.DataFrame:
    """Matched-model Jevons index: only routes priced in both base and current period."""
    weights = weights or config.ROUTE_WEIGHTS
    gm = df.groupby([period_col, "route"])["price"].apply(geometric_mean).unstack()
    base = gm.loc[base_period]
    rows = []
    for period, prices in gm.iterrows():
        matched = prices.dropna().index.intersection(base.dropna().index)
        rel = prices[matched] / base[matched]
        rows.append(
            {period_col: period, "index": round(weighted_geometric_index(rel, weights), 2),
             "matched_routes": len(matched)}
        )
    return pd.DataFrame(rows)


def distance_weights(df: pd.DataFrame) -> dict[str, float]:
    """Alternative weights proportional to route distance (sensitivity check)."""
    return df.groupby("route")["distance_km"].first().fillna(0).to_dict()

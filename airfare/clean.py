"""Turn raw quotes into an analysis-ready, quality-controlled dataset."""

import sqlite3

import numpy as np
import pandas as pd

from . import config

DOW_ORDER = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
TIME_BANDS = ["Early (00-08)", "Day (08-17)", "Evening (17-24)"]
MAX_STALENESS_DAYS = 7
# Plausibility bounds relative to the route median. Dynamic pricing legitimately
# produces 2-3x peaks, so only values outside these bounds are treated as errors.
MIN_MEDIAN_RATIO = 0.25
MAX_MEDIAN_RATIO = 4.0


def load_raw(db_path=None) -> tuple[pd.DataFrame, pd.DataFrame]:
    with sqlite3.connect(db_path or config.DB_PATH) as conn:
        quotes = pd.read_sql("SELECT * FROM quotes", conn)
        latest = pd.read_sql("SELECT * FROM latest_quotes", conn)
    return quotes, latest


def lead_window(days: int) -> str | None:
    for label, (low, high) in config.LEAD_WINDOWS.items():
        if low <= days <= high:
            return label
    return None


def time_band(hhmm: str | None) -> str | None:
    if not hhmm:
        return None
    hour = int(hhmm[:2])
    if hour < 8:
        return TIME_BANDS[0]
    if hour < 17:
        return TIME_BANDS[1]
    return TIME_BANDS[2]


def is_festive(day: pd.Timestamp) -> bool:
    return any(start <= day.date() <= end for start, end in config.FESTIVE_PERIODS)


def route_distances(latest: pd.DataFrame) -> dict[str, int]:
    """Great-circle distance per route from the API, made symmetric across directions."""
    known = latest[latest["distance_km"] > 0].groupby("route")["distance_km"].max().to_dict()
    for route in config.ROUTES:
        origin, destination = route.split("-")
        reverse = f"{destination}-{origin}"
        if route not in known and reverse in known:
            known[route] = known[reverse]
    return known


def flag_outliers(df: pd.DataFrame) -> pd.Series:
    """Flag implausible fares far outside the route median (likely data errors)."""
    median = df.groupby(["collected_on", "route", "direct_only"])["price"].transform("median")
    ratio = df["price"] / median
    return (ratio < MIN_MEDIAN_RATIO) | (ratio > MAX_MEDIAN_RATIO)


def clean(quotes: pd.DataFrame, latest: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Return the cleaned quote table and a log of how many rows each step removed."""
    log = {"raw_rows": len(quotes)}
    df = quotes.copy()

    df = df.dropna(subset=["observed_on", "price", "departure_date"])
    df = df[df["price"] > 0]
    log["after_missing"] = len(df)

    for col in ("collected_on", "departure_date", "observed_on"):
        df[col] = pd.to_datetime(df[col])
    df["lead_days"] = (df["departure_date"] - df["observed_on"]).dt.days
    df["staleness_days"] = (df["collected_on"] - df["observed_on"]).dt.days
    df = df[(df["lead_days"] >= 0) & (df["staleness_days"].between(0, MAX_STALENESS_DAYS))]
    log["after_staleness"] = len(df)

    # The direct-only sample must contain non-stop itineraries only.
    df = df[~((df["direct_only"] == 1) & (df["transfers"].fillna(0) > 0))]
    log["after_nonstop_check"] = len(df)

    df["is_outlier"] = flag_outliers(df)
    log["outliers_flagged"] = int(df["is_outlier"].sum())
    df = df[~df["is_outlier"]].drop(columns="is_outlier")
    log["clean_rows"] = len(df)

    df["lead_window"] = df["lead_days"].map(lead_window)
    df["dow"] = pd.Categorical(df["departure_date"].dt.strftime("%a"), DOW_ORDER, ordered=True)
    df["weekend"] = df["dow"].isin(["Fri", "Sat", "Sun"])
    df["time_band"] = pd.Categorical(df["departure_time"].map(time_band), TIME_BANDS, ordered=True)
    df["festive"] = df["departure_date"].map(is_festive)
    df["departure_month"] = df["departure_date"].dt.strftime("%Y-%m")
    df["departure_week"] = df["departure_date"].dt.to_period("W-SUN").dt.start_time
    df["airline_name"] = df["airline"].map(config.AIRLINES).fillna(df["airline"])
    df["distance_km"] = df["route"].map(route_distances(latest))
    df["fare_per_km"] = df["price"] / df["distance_km"]
    df["log_price"] = np.log(df["price"])
    # Route-relative log fare removes level differences between routes, so
    # pooled comparisons (lead time, weekday, carrier) are like-for-like.
    df["rel_log_price"] = df["log_price"] - df.groupby(
        ["collected_on", "route", "direct_only"]
    )["log_price"].transform("mean")
    return df.reset_index(drop=True), log

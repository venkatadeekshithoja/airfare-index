import numpy as np
import pandas as pd
import pytest

from airfare import index
from airfare.clean import clean, flag_outliers, lead_window
from airfare.collect import departure_months, observed_on


def make_panel(route_levels, periods, growth, missing=()):
    """Synthetic fares: price = route level * period factor, optionally with gaps."""
    rows = []
    for route, level in route_levels.items():
        for period, factor in zip(periods, growth):
            if (route, period) in missing:
                continue
            rows.append({"route": route, "period": period, "price": level * factor})
    return pd.DataFrame(rows)


def test_tpd_recovers_common_price_change_with_unbalanced_panel():
    df = make_panel(
        {"A-B": 5000, "C-D": 12000, "E-F": 8000},
        ["p1", "p2", "p3"],
        [1.0, 1.2, 0.9],
        missing={("C-D", "p2"), ("E-F", "p3")},
    )
    weights = {"A-B": 1, "C-D": 1, "E-F": 1}
    out = index.tpd_index(df, "period", ["p1"], weights).set_index("period")["index"]
    assert out["p1"] == pytest.approx(100)
    assert out["p2"] == pytest.approx(120)
    assert out["p3"] == pytest.approx(90)


def test_naive_average_is_biased_by_route_mix_but_tpd_is_not():
    # The expensive route is only quoted in p2, so a plain average jumps
    # even though no route's fare changed.
    df = make_panel(
        {"A-B": 5000, "C-D": 15000}, ["p1", "p2"], [1.0, 1.0], missing={("C-D", "p1")}
    )
    naive = df.groupby("period")["price"].mean()
    assert naive["p2"] / naive["p1"] > 1.5
    out = index.tpd_index(df, "period", ["p1"], {"A-B": 1, "C-D": 1})
    assert out.set_index("period")["index"]["p2"] == pytest.approx(100)


def test_route_weights_change_aggregate():
    df = make_panel({"A-B": 5000, "C-D": 9000}, ["p1", "p2"], [1.0, 1.0])
    df.loc[(df.route == "A-B") & (df.period == "p2"), "price"] *= 1.5
    heavy_a = index.tpd_index(df, "period", ["p1"], {"A-B": 3, "C-D": 1})
    equal = index.tpd_index(df, "period", ["p1"], {"A-B": 1, "C-D": 1})
    assert heavy_a["index"].iloc[1] > equal["index"].iloc[1]
    expected = 100 * np.exp(0.75 * np.log(1.5))
    assert heavy_a["index"].iloc[1] == pytest.approx(expected, abs=0.01)


def test_matched_jevons_uses_only_routes_priced_in_both_periods():
    df = make_panel(
        {"A-B": 5000, "C-D": 9000}, ["p1", "p2"], [1.0, 1.1], missing={("C-D", "p2")}
    )
    out = index.matched_jevons(df, "period", "p1", {"A-B": 1, "C-D": 1}).set_index("period")
    assert out.loc["p2", "index"] == pytest.approx(110)
    assert out.loc["p2", "matched_routes"] == 1


def test_observed_on_parses_search_date_from_link():
    assert observed_on("/search/X?t=abc&search_date=15122026&x=1") == "2026-12-15"
    assert observed_on("/search/X?t=abc") is None


def test_departure_months_rolls_over_year():
    assert departure_months(pd.Timestamp("2026-11-30").date(), 3) == ["2026-11", "2026-12", "2027-01"]


@pytest.mark.parametrize("days,label", [(0, "T+1"), (7, "T+7"), (30, "T+30"), (45, "T+45"), (500, None)])
def test_lead_window_bins(days, label):
    assert lead_window(days) == label


def test_outlier_rule_keeps_dynamic_pricing_peaks_but_drops_errors():
    df = pd.DataFrame(
        {
            "collected_on": "2026-12-17",
            "route": "A-B",
            "direct_only": 1,
            "price": [5000, 5100, 5200, 12000, 99, 60000],
        }
    )
    assert flag_outliers(df).tolist() == [False, False, False, False, True, True]


def test_clean_computes_lead_time_and_drops_stale_or_inconsistent_quotes():
    base = {
        "collected_on": "2026-12-17",
        "route": "A-B",
        "origin": "A",
        "destination": "B",
        "direct_only": 1,
        "departure_time": "09:30",
        "airline": "6E",
        "flight_number": "1",
        "price": 5000,
        "transfers": 0,
        "duration_min": 120,
        "gate": "x",
    }
    quotes = pd.DataFrame(
        [
            {**base, "departure_date": "2026-12-27", "observed_on": "2026-12-16"},
            {**base, "departure_date": "2026-12-28", "observed_on": "2026-12-01"},  # stale
            {**base, "departure_date": "2026-12-29", "observed_on": "2026-12-16", "transfers": 1},
        ]
    )
    latest = pd.DataFrame({"route": ["A-B"], "distance_km": [1000]})
    out, log = clean(quotes, latest)
    assert len(out) == 1
    row = out.iloc[0]
    assert row["lead_days"] == 11
    assert row["lead_window"] == "T+15"
    assert bool(row["festive"]) is True
    assert row["fare_per_km"] == pytest.approx(5.0)
    assert log["after_staleness"] == 2

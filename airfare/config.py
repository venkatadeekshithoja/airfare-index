"""Study configuration: route basket, weights, windows and calendar flags."""

from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
DB_PATH = DATA_DIR / "airfare.db"
OUTPUT_DIR = ROOT / "output"
FIG_DIR = OUTPUT_DIR / "figures"
TABLE_DIR = OUTPUT_DIR / "tables"

API_BASE = "https://api.travelpayouts.com"
CURRENCY = "inr"
REQUEST_PAUSE_SECONDS = 0.5
# Months of departure dates requested on each collection run.
DEPARTURE_MONTHS_AHEAD = 4

# Ten high-traffic metro city pairs, collected in both directions (20 routes).
# The first six pairs are the examples named in SIH problem statement 26056.
CITY_PAIRS = [
    ("DEL", "BOM"),
    ("DEL", "BLR"),
    ("BOM", "BLR"),
    ("DEL", "CCU"),
    ("BLR", "HYD"),
    ("DEL", "MAA"),
    ("DEL", "HYD"),
    ("BOM", "HYD"),
    ("BLR", "CCU"),
    ("BOM", "MAA"),
]
ROUTES = [f"{a}-{b}" for a, b in CITY_PAIRS] + [f"{b}-{a}" for a, b in CITY_PAIRS]

# Upper-level route weights. Equal by default because DGCA city-pair passenger
# shares were not available in machine-readable form; replace with traffic
# shares when available. Weights are normalized when used.
ROUTE_WEIGHTS = {route: 1.0 for route in ROUTES}

# Advance-purchase windows from the problem statement (T+1 ... T+45), extended
# to T+60 and T+90. Each maps to an inclusive range of lead days.
LEAD_WINDOWS = {
    "T+1": (0, 3),
    "T+7": (4, 10),
    "T+15": (11, 22),
    "T+30": (23, 37),
    "T+45": (38, 52),
    "T+60": (53, 75),
    "T+90": (76, 120),
}

# Christmas, New Year and school winter-vacation peak travel window.
FESTIVE_PERIODS = [
    (date(2026, 12, 19), date(2027, 1, 4)),
]

# Base period for departure-date indices (index = 100 over this month).
INDEX_BASE_MONTH = "2027-01"
# Booking window used as the base of the lead-time index (= 100).
LEAD_BASE_WINDOW = "T+30"
# Minimum number of basket routes priced on a day for it to enter the daily index.
MIN_ROUTES_PER_DAY = 3

AIRLINES = {
    "6E": "IndiGo",
    "AI": "Air India",
    "IX": "Air India Express",
    "QP": "Akasa Air",
    "SG": "SpiceJet",
    "9I": "Alliance Air",
}

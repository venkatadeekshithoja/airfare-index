"""Collect airfare quotes from the Travelpayouts (Aviasales) Data API.

Each run stores the raw JSON responses under data/raw/<collection date>/ and
upserts parsed quotes into SQLite, so it is safe to re-run on the same day.
"""

import json
import os
import re
import sqlite3
import time
from datetime import date, datetime

import requests

from . import config

SEARCH_DATE_RE = re.compile(r"search_date=(\d{2})(\d{2})(\d{4})")

SCHEMA = """
CREATE TABLE IF NOT EXISTS quotes (
    collected_on   TEXT NOT NULL,
    route          TEXT NOT NULL,
    origin         TEXT NOT NULL,
    destination    TEXT NOT NULL,
    direct_only    INTEGER NOT NULL,
    departure_date TEXT NOT NULL,
    departure_time TEXT,
    airline        TEXT,
    flight_number  TEXT,
    price          INTEGER NOT NULL,
    transfers      INTEGER,
    duration_min   INTEGER,
    gate           TEXT,
    observed_on    TEXT,
    PRIMARY KEY (collected_on, route, direct_only, departure_date)
);
CREATE TABLE IF NOT EXISTS latest_quotes (
    collected_on   TEXT NOT NULL,
    route          TEXT NOT NULL,
    departure_date TEXT NOT NULL,
    found_at       TEXT NOT NULL,
    price          INTEGER NOT NULL,
    transfers      INTEGER,
    duration_min   INTEGER,
    distance_km    INTEGER,
    gate           TEXT,
    PRIMARY KEY (collected_on, route, departure_date, found_at, price, transfers)
);
"""


def load_token() -> str:
    token = os.environ.get("TRAVELPAYOUTS_TOKEN")
    env_file = config.ROOT / ".env"
    if not token and env_file.exists():
        for line in env_file.read_text().splitlines():
            key, _, value = line.partition("=")
            if key.strip() == "TRAVELPAYOUTS_TOKEN":
                token = value.strip()
    if not token:
        raise SystemExit("Set TRAVELPAYOUTS_TOKEN in the environment or in .env")
    return token


def connect(db_path=None) -> sqlite3.Connection:
    db_path = db_path or config.DB_PATH
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript(SCHEMA)
    return conn


def departure_months(today: date, count: int) -> list[str]:
    months = []
    year, month = today.year, today.month
    for _ in range(count):
        months.append(f"{year:04d}-{month:02d}")
        month += 1
        if month > 12:
            year, month = year + 1, 1
    return months


def observed_on(link: str) -> str | None:
    """Date the fare was observed, encoded as search_date=DDMMYYYY in the link."""
    match = SEARCH_DATE_RE.search(link or "")
    if not match:
        return None
    day, month, year = match.groups()
    return f"{year}-{month}-{day}"


def parse_v3(record: dict, collected_on: str, direct_only: bool) -> tuple:
    departure = datetime.fromisoformat(record["departure_at"])
    origin, destination = record["origin"], record["destination"]
    return (
        collected_on,
        f"{origin}-{destination}",
        origin,
        destination,
        int(direct_only),
        departure.date().isoformat(),
        departure.strftime("%H:%M"),
        record.get("airline"),
        str(record.get("flight_number") or ""),
        int(record["price"]),
        record.get("transfers"),
        record.get("duration_to") or record.get("duration"),
        record.get("gate"),
        observed_on(record.get("link", "")),
    )


def parse_v2(record: dict, collected_on: str) -> tuple:
    return (
        collected_on,
        f"{record['origin']}-{record['destination']}",
        record["depart_date"],
        record["found_at"],
        int(record["value"]),
        record.get("number_of_changes"),
        record.get("duration"),
        record.get("distance"),
        record.get("gate"),
    )


class Client:
    def __init__(self, token: str, pause: float = config.REQUEST_PAUSE_SECONDS):
        self.session = requests.Session()
        self.session.headers["X-Access-Token"] = token
        self.session.headers["User-Agent"] = "AirfareIndexResearch/1.0 (academic study)"
        self.pause = pause

    def get(self, path: str, params: dict, retries: int = 4) -> dict:
        for attempt in range(retries):
            time.sleep(self.pause)
            response = self.session.get(config.API_BASE + path, params=params, timeout=30)
            if response.status_code == 200:
                return response.json()
            if response.status_code in (429, 500, 502, 503, 504):
                time.sleep(2 ** (attempt + 1))
                continue
            response.raise_for_status()
        response.raise_for_status()
        return {}


def save_raw(run_dir, name: str, payload: dict) -> None:
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / f"{name}.json").write_text(json.dumps(payload, ensure_ascii=False))


def collect(today: date | None = None, routes=None, log=print) -> dict:
    today = today or date.today()
    collected_on = today.isoformat()
    routes = routes or config.ROUTES
    months = departure_months(today, config.DEPARTURE_MONTHS_AHEAD)
    run_dir = config.RAW_DIR / collected_on
    client = Client(load_token())
    conn = connect()
    counts = {"v3": 0, "v2": 0, "errors": 0}

    for route in routes:
        origin, destination = route.split("-")
        for month in months:
            for direct_only in (True, False):
                params = {
                    "origin": origin,
                    "destination": destination,
                    "departure_at": month,
                    "one_way": "true",
                    "direct": str(direct_only).lower(),
                    "currency": config.CURRENCY,
                    "sorting": "price",
                    "limit": 1000,
                }
                try:
                    payload = client.get("/aviasales/v3/prices_for_dates", params)
                except requests.RequestException as exc:
                    counts["errors"] += 1
                    log(f"  ! {route} {month} direct={direct_only}: {exc}")
                    continue
                save_raw(run_dir, f"v3_{route}_{month}_{'direct' if direct_only else 'any'}", payload)
                rows = [parse_v3(r, collected_on, direct_only) for r in payload.get("data", [])]
                conn.executemany(
                    "INSERT OR REPLACE INTO quotes VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", rows
                )
                counts["v3"] += len(rows)

        params = {
            "origin": origin,
            "destination": destination,
            "currency": config.CURRENCY,
            "period_type": "year",
            "one_way": "true",
            "limit": 1000,
            "show_to_affiliates": "true",
        }
        try:
            payload = client.get("/v2/prices/latest", params)
        except requests.RequestException as exc:
            counts["errors"] += 1
            log(f"  ! {route} latest: {exc}")
        else:
            save_raw(run_dir, f"v2_{route}_latest", payload)
            rows = [parse_v2(r, collected_on) for r in payload.get("data", [])]
            conn.executemany(
                "INSERT OR REPLACE INTO latest_quotes VALUES (?,?,?,?,?,?,?,?,?)", rows
            )
            counts["v2"] += len(rows)
        conn.commit()
        log(f"  {route}: done")

    conn.close()
    return counts

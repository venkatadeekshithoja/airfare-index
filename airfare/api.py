"""Read-only JSON API over the latest build (output/index.json).

    uvicorn airfare.api:app --port 8000
"""

import json

from fastapi import FastAPI, HTTPException, Query

from . import config

app = FastAPI(title="India Airfare Price Index (APIx)", version="1.0")
SERIES = ("daily", "weekly", "monthly", "lead_time", "collection_series")


def _load() -> dict:
    path = config.OUTPUT_DIR / "index.json"
    if not path.exists():
        raise HTTPException(503, "Index not built yet. Run `python run.py build`.")
    return json.loads(path.read_text())


@app.get("/")
def meta() -> dict:
    data = _load()
    return {k: data[k] for k in ("collected_on", "base_month", "lead_base_window", "routes")} | {
        "series": list(SERIES)
    }


@app.get("/index/{series}")
def get_series(series: str, start: str | None = Query(None), end: str | None = Query(None)) -> list[dict]:
    if series not in SERIES:
        raise HTTPException(404, f"Unknown series. Choose one of {SERIES}")
    rows = _load()[series]
    key = next(iter(rows[0])) if rows else None
    if key and (start or end):
        rows = [r for r in rows if (not start or str(r[key]) >= start) and (not end or str(r[key]) <= end)]
    return rows

# Chapter 4: System Design and Implementation

## 4.1 Architecture

The prototype is a Python 3.12 application organized as a pipeline of independent modules (Figure 4.1). The collector writes raw responses and parsed quotes to storage; the build step cleans the data, computes the indices, runs the tests and renders every output<!-- full -->. Because each stage reads only the output of the previous one, the pipeline can be rerun at any time, and a daily scheduled run extends the time series without changes to the code<!-- /full -->.

![Figure 4.1: System architecture of the APIx prototype](report/images/fig-architecture.jpg)

Figure 4.2 shows how the research steps map onto this pipeline, from defining the basket to publishing the results.

![Figure 4.2: Research and data-processing workflow](report/images/fig-workflow.jpg)

## 4.2 Modules

The code is split into single-purpose modules for configuration, collection, cleaning, index construction, statistics, reporting, the build pipeline and the API.

<!-- full -->
| Module | Responsibility |
|---|---|
| `config.py` | Route basket, weights, booking windows, festive period, base periods |
| `collect.py` | API client with rate limiting and retries, raw archive, SQLite storage |
| `clean.py` | Quality checks and derived variables |
| `index.py` | Weighted TPD index, matched Jevons cross-check, distance weights |
| `stats.py` | Descriptive statistics, hypothesis tests H1–H6, OLS model |
| `report.py` | Report figures and the interactive dashboard |
| `pipeline.py` | End-to-end build and auto-generated results summary |
| `api.py` | Read-only JSON API built with FastAPI |
| `run.py` | Command-line entry point: `collect`, `build` or `all` |

: Table 4.1: Software modules and responsibilities
<!-- /full -->

<!-- full -->The main libraries are requests for HTTP, pandas and NumPy for data handling (McKinney, 2010), SciPy for the non-parametric tests (Virtanen et al., 2020), statsmodels for the regression (Seabold & Perktold, 2010), Matplotlib and Plotly for charts, and FastAPI for the API.<!-- /full -->

<!-- full -->
## 4.3 Data Model

The database has two tables. `quotes` holds one row per collection day, route, sample (non-stop or any-stop) and departure date, with the fare, carrier, flight number, departure time, stops, duration and observation date. Its primary key makes collection idempotent: rerunning the collector on the same day replaces rather than duplicates rows. `latest_quotes` holds the secondary endpoint's records, which supply route distances.

| Column | Type | Description |
|---|---|---|
| `collected_on` | TEXT | Date the collector ran (part of the key) |
| `route` | TEXT | Origin and destination IATA codes, for example DEL-BOM |
| `direct_only` | INTEGER | 1 for the non-stop sample, 0 for the any-stop sample |
| `departure_date` | TEXT | Flight date (part of the key) |
| `departure_time` | TEXT | Local departure time, HH:MM |
| `airline` | TEXT | IATA airline code (6E, AI, IX, QP, SG) |
| `flight_number` | TEXT | Flight number of the lowest fare |
| `price` | INTEGER | Total one-way fare in INR for one adult |
| `transfers` | INTEGER | Number of stops |
| `duration_min` | INTEGER | Journey time in minutes |
| `gate` | TEXT | Booking site where the fare was found |
| `observed_on` | TEXT | Date the fare was observed, parsed from the result link |

: Table 4.2: Structure of the `quotes` table

## 4.4 Collection Design

The collector authenticates with an access token held in an environment file excluded from version control. For each of the 20 routes it makes eight requests (four departure months, each for the non-stop and any-stop samples) plus one distance request, or 180 requests per run, which take about three minutes. The observation date of each fare is not a separate field in the API response, so it is parsed from the `search_date` parameter in the result link. This date is essential: it gives each quote its lead time and allows the cleaning step to exclude stale observations.

The core of the request loop is shown below. Errors are logged and counted rather than stopping the run, so a temporary failure on one route does not lose the others.

```python
for route in routes:
    origin, destination = route.split("-")
    for month in months:
        for direct_only in (True, False):
            params = {"origin": origin, "destination": destination,
                      "departure_at": month, "one_way": "true",
                      "direct": str(direct_only).lower(),
                      "currency": "inr", "limit": 1000}
            payload = client.get("/aviasales/v3/prices_for_dates", params)
            save_raw(run_dir, f"v3_{route}_{month}_...", payload)
            rows = [parse_v3(r, collected_on, direct_only)
                    for r in payload.get("data", [])]
            conn.executemany("INSERT OR REPLACE INTO quotes VALUES (...)", rows)
```

## 4.5 Index Engine

The TPD index is implemented directly with NumPy rather than through a regression library, so that the weighting is explicit. The function builds a design matrix with one dummy per route and one per period (the first period being the reference), multiplies each row by the square root of its weight, and solves the least-squares problem. The period coefficients are then rebased so that the mean over the base period equals 100.

```python
X = np.zeros((len(data), len(routes) + len(periods) - 1))
X[np.arange(len(data)), r_idx] = 1.0                       # route dummies
has_period = p_idx > 0
X[np.flatnonzero(has_period), len(routes) + p_idx[has_period] - 1] = 1.0
y = np.log(data["price"].to_numpy(dtype=float))
sw = np.sqrt(obs_w.to_numpy(dtype=float))                  # w(r) / n(r)
beta, *_ = np.linalg.lstsq(X * sw[:, None], y * sw, rcond=None)
effects = np.concatenate([[0.0], beta[len(routes):]])
level = 100 * np.exp(effects - effects[base].mean())
```
<!-- /full -->

<!-- portal -->
## 4.3 Storage and Index Engine

Quotes are stored in an SQLite database whose primary key makes collection idempotent: rerunning the collector on the same day replaces rather than duplicates rows. The observation date of each fare is parsed from the result link so that lead times can be computed. The index engine implements the weighted TPD regression directly in NumPy so that the weighting is explicit.
<!-- /portal -->

## 4.6 Dashboard and API

The build produces an HTML dashboard (Figure 4.3) with summary indicators, the indices, a route-by-week heatmap<!-- full -->, route-level fare trends, the factor comparisons<!-- /full --> and the hypothesis tests. A FastAPI service (Figure 4.4) exposes the same series as JSON at `/index/{series}` so that other systems can consume the index directly.

![Figure 4.3: Dashboard summary indicators](report/images/fig-dashboard-overview.jpg)

![Figure 4.4: Interactive documentation of the JSON API](report/images/fig-api-docs.jpg)

<!-- full -->
![Figure 4.5: Dashboard daily index with distance-weighted sensitivity series](report/images/fig-dashboard-daily.jpg)

![Figure 4.6: Dashboard sector heatmap](report/images/fig-dashboard-heatmap.jpg)
<!-- /full -->

## 4.7 Testing

Thirteen automated unit tests (pytest) verify the parts of the system on which the results depend: the index calculations, the parsing of API responses and every cleaning rule. The index tests use synthetic data with known answers: if all fares rise by 20%, the index must read exactly 120 even when some routes are missing. All tests pass<!-- full -->. In addition, the API was tested by querying each endpoint, including an invalid series name (which correctly returns HTTP 404), and the dashboard was checked in a browser<!-- /full -->.

<!-- full -->
| Area | What is verified |
|---|---|
| TPD index | Recovers a known common price change with missing route quotes |
| Route mix | A naive average is biased by route mix but the TPD index is not |
| Weights | Route weights change the aggregate by the expected amount |
| Jevons | Matched index uses only routes priced in both periods |
| Parsing | Observation date is read from the result link; month list rolls over the year |
| Cleaning | Lead windows, plausibility rule, staleness and non-stop checks, derived variables |

: Table 4.3: Summary of automated tests
<!-- /full -->

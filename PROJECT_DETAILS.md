# APIx: Complete Project Details

A full reference for how the India Airfare Price Index (APIx) was built: the problem, the data source decision, the architecture, every module, the statistical methods, the outputs and the report tooling.

- **Source code:** https://github.com/venkatadeekshithoja/airfare-index
- **Problem statement:** SIH 2026, ID 26056 (Ministry of Statistics and Programme Implementation)
- **Student:** Oja Venkata Deekshith, BCA, Amity University Online

---

## 1. What the project is

APIx collects domestic airfares for a basket of 20 metro routes, cleans them, builds a price index suitable for the Consumer Price Index (CPI), and tests what drives fares. It is both a software prototype (collector, index engine, dashboard, API) and a quantitative research study with six hypotheses.

| Research question | Answered by |
|---|---|
| How do fares change with days before departure? | Lead-time index, H1, regression |
| Do weekday, carrier, time of day and holidays matter? | H2–H5, regression |
| How volatile are fares from day to day? | H6, collection-date series |
| Is an index from incomplete online data stable? | TPD index and three robustness checks |

## 2. Data source decision

The problem statement requires collection that respects robots.txt and terms of service. On 17 December 2026 the candidates were checked:

| Source | Result |
|---|---|
| MakeMyTrip, Goibibo, Cleartrip, Ixigo, EaseMyTrip, Yatra | Search pages disallowed in robots.txt, or automated requests refused |
| Google Flights | `/travel/flights/search` disallowed; bot verification page |
| IndiGo, Air India, SpiceJet | Refuse non-browser requests |
| Akasa Air | Fares served by a private booking API |
| **Travelpayouts / Aviasales Data API** | Official API, free token, used |

No CAPTCHA solving, fingerprint spoofing or IP rotation is used. The token lives in `.env`, which git ignores.

Endpoints used:

| Endpoint | Purpose |
|---|---|
| `GET /aviasales/v3/prices_for_dates` | Lowest one-way fare per departure date for a route and month, with carrier, flight, time, stops and observation link |
| `GET /v2/prices/latest` | Recent fares with route distance |

The observation date is parsed from `search_date=DDMMYYYY` in each result link.

## 3. Technology stack

| Layer | Tools |
|---|---|
| Language | Python 3.12 (virtual environment created with `uv`) |
| HTTP | requests |
| Storage | SQLite (standard library) and raw JSON archive |
| Data handling | pandas, NumPy |
| Statistics | SciPy (non-parametric tests), statsmodels (OLS, ANOVA) |
| Charts | Matplotlib (report figures), Plotly (dashboard) |
| API | FastAPI, Uvicorn |
| Tests | pytest |
| Report | pandoc, headless Chrome (PDF), python-docx, pypdf, Pillow, macOS textutil |

## 4. Architecture

```
Travelpayouts API
      |  collect.py (rate-limited, retries, raw archive)
      v
data/airfare.db  +  data/raw/<date>/*.json
      |  clean.py  (quality checks, derived variables)
      v
data/quotes_clean.csv
      |  index.py (weighted TPD, matched Jevons)      stats.py (H1-H6, OLS)
      v                                                v
output/tables/*.csv, output/index.json, output/figures/*.png, output/results.md
      |                                   |
      v                                   v
output/dashboard.html               api.py (FastAPI /index/{series})
```

`run.py collect` runs the first stage; `run.py build` runs the rest; `run.py all` does both.

## 5. Modules

### 5.1 `config.py`
Route basket (10 city pairs in both directions), route weights (equal), booking windows, festive period (19 December 2026 to 4 January 2027), index base month (January 2027), lead-time base window (T+30) and the minimum of 3 routes for a daily index value.

### 5.2 `collect.py`
For each route: 4 departure months × 2 samples (non-stop and any-stop) plus one distance request, 180 requests per run, about 3 minutes. A 0.5-second pause between requests and exponential back-off on HTTP 429 and 5xx. Rows are upserted on the key (collection date, route, sample, departure date), so rerunning on the same day is safe.

### 5.3 `clean.py`
Removes missing values; keeps quotes observed within 7 days; checks that the non-stop sample has zero stops; removes fares below 0.25× or above 4× the route median (dynamic-pricing peaks of 2–3× are kept). Adds lead days, booking window, weekday, time band, festive flag, carrier name, distance, fare per km, log fare and route-relative log fare.

### 5.4 `index.py`
- **Weighted Time-Product Dummy (TPD):** `ln p(r,t) = a(r) + d(t) + e`, solved by weighted least squares with observation weights `w(r)/n(r)`; index = `100 × exp(d(t) − mean d over base)`.
- **Matched-model Jevons:** geometric mean of route price relatives over routes priced in both periods.
- Series: daily, weekly and monthly by departure date; lead-time by booking window; collection-date series for departures 7–37 days ahead; distance-weighted and any-stop variants.

### 5.5 `stats.py`
| ID | Test | Effect size |
|---|---|---|
| H1, H1c | Kruskal-Wallis on booking window (all and non-festive) | ε² |
| H1b | Spearman, lead days vs fare | ρ |
| H2, H3, H5 | Kruskal-Wallis on weekday, carrier, time band | ε² |
| H4 | One-sided Mann-Whitney U, festive vs other | rank-biserial r |
| H6 | Wilcoxon signed-rank on day-on-day change of re-observed fares | share changed, median change |

Plus OLS of log fare with route fixed effects, HC3 standard errors and a type II ANOVA.

### 5.6 `report.py` and `pipeline.py`
Ten report figures, the Plotly dashboard and an auto-generated `results.md` with every table.

### 5.7 `api.py`
`GET /` returns metadata; `GET /index/{series}?start=&end=` returns `daily`, `weekly`, `monthly`, `lead_time` or `collection_series`. Unknown series return HTTP 404.

## 6. Key results (17–18 December 2026)

| Measure | Value |
|---|---|
| Quotes collected | 2,642 (651 non-stop on 18 December analyzed) |
| Monthly APIx (January 2027 = 100) | December 111.3, February 99.6, March 98.7 |
| Daily peaks | 140.5 on 3 January 2027, 127.4 on 24 December 2026 |
| Lead time (regression vs T+30) | T+1 +17.3%, T+7 +11.5%, T+15 +5.0% |
| Significant factors | Booking window, carrier, festive period, time of day (H1, H3, H4, H5) |
| Not significant | Day of week (H2), day-on-day drift (H6) |
| Day-on-day | 98% of re-observed fares changed; median change 2.0% |
| Regression fit | R² = 0.858, n = 648 |

## 7. Testing

13 pytest unit tests cover the TPD index (known answers with missing routes, route-mix bias, weights), the matched Jevons index, link parsing, month roll-over, booking windows, the plausibility rule and the cleaning steps. The API and dashboard were checked manually.

## 8. Report tooling

`report/build/build.py` turns `report/src/*.md` into:

| Output | Notes |
|---|---|
| `APIx_Project_Report.pdf/.docx/.doc` | Portal version, under 35,000 characters |
| `APIx_Project_Report_Full.pdf/.docx/.doc` | Full version with appendices and code |
| `APIx_Extended_Abstract.pdf/.docx/.doc` | Sections (a)–(f) required by Amity, 3,000–5,000 words |

Formatting follows the Amity guidelines: Times New Roman 12 pt, double spacing, 1-inch margins, APA running head and American spelling. Tables are generated from the analysis CSVs; figure and table numbers, section numbers and the table of contents are computed automatically; the build fails if a cited figure or table is missing.

```sh
.venv/bin/python report/build/build.py             # rebuild from the frozen snapshot in report/data
.venv/bin/python report/build/build.py --refresh   # copy the latest outputs first (update the text too)
```

## 9. Limitations

Two collection days; lowest fare per day only; cached observations; total fare only; equal weights; metro-only basket; overlap of holiday and short-lead departures. See Chapter 7 of the report.

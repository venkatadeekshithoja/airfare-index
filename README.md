# India Airfare Price Index (APIx)

A prototype for **SIH 2026 problem statement 26056** (MoSPI): *Development of a Real-time Airfare Price Index for India through Automated Web Scraping of Airline and Online Travel Aggregator Portals for Augmentation of the Consumer Price Index (CPI).*

The system collects domestic airfares for a basket of 20 metro routes, cleans them, computes a daily, weekly and monthly Airfare Price Index (APIx) plus a lead-time (advance-purchase) index, tests six hypotheses about what drives Indian airfares, and publishes the results as figures, an interactive dashboard and a JSON API. The Amity project report, full report and extended abstract are built from the same results.

## Contents

- [Quick start](#quick-start)
- [Data source and ethics](#data-source-and-ethics)
- [Research methodology](#research-methodology)
- [Index methodology](#index-methodology)
- [Headline results](#headline-results)
- [Outputs](#outputs)
- [Project report](#project-report)
- [Project structure](#project-structure)
- [Limitations](#limitations)
- [Continuing data collection](#continuing-data-collection)

## Quick start

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
echo "TRAVELPAYOUTS_TOKEN=<your token>" > .env   # free token from travelpayouts.com

.venv/bin/python run.py collect   # fetch today's quotes (about 3 minutes)
.venv/bin/python run.py build     # clean, index, test, render outputs
.venv/bin/python -m pytest        # unit tests
.venv/bin/uvicorn airfare.api:app --port 8000   # JSON API
```

Open `output/dashboard.html` in a browser for the interactive dashboard.

## Data source and ethics

The problem statement requires scraping that complies with each site's `robots.txt` and terms of service. Before collecting, the candidate sources were checked on 17 December 2026:

| Source | Finding | Used |
|---|---|---|
| MakeMyTrip, Goibibo, Cleartrip, Ixigo, EaseMyTrip, Yatra | `robots.txt` disallows flight-search result pages, or the site refuses automated requests | No |
| Google Flights | `robots.txt` disallows `/travel/flights/search`; automated requests receive a bot-verification page | No |
| IndiGo, Air India, SpiceJet | Refuse non-browser requests | No |
| Akasa Air | `robots.txt` allows crawling, but fares are served by a private booking API | No |
| **Travelpayouts / Aviasales Data API** | Official, documented API with a free token; aggregates fares found on OTA and airline sites | **Yes** |

No CAPTCHA solving, browser fingerprint spoofing or IP rotation is used. Requests are rate-limited (0.5 s pause, exponential back-off on errors) and identify the client as an academic study. Every raw API response is archived in `data/raw/<date>/` for audit and reproducibility.

**What one quote is:** the lowest one-way economy fare (total fare, in INR, for one adult) found for a route and departure date, with airline, flight number, departure time, number of stops, duration and the date it was observed.

## Research methodology

| Element | Choice |
|---|---|
| Research design | Descriptive (index construction) and causal-comparative (hypothesis testing on observational price data) |
| Population | Domestic economy airfares offered online in India |
| Sampling technique | Non-probability purposive sampling of 10 high-traffic metro city pairs (both directions, 20 routes), including the six pairs named in the problem statement; census of all departure dates up to about 3.5 months ahead |
| Data collection | Automated collection from the Travelpayouts Data API (`/aviasales/v3/prices_for_dates`, `/v2/prices/latest`) |
| Data preparation | Missing-value removal, staleness filter (observed within 7 days), non-stop consistency check, plausibility filter (fares below 0.25x or above 4x the route median), derived variables (lead days, booking window, weekday, time of day, festive flag, distance, fare per km) |
| Data analysis | Index construction (TPD and Jevons), Kruskal-Wallis, Mann-Whitney U, Spearman correlation, Wilcoxon signed-rank, OLS regression with route fixed effects and HC3 robust standard errors |
| Significance level | alpha = 0.05 |

### Hypotheses

Pooled tests use the **route-relative log fare** (log fare minus the route's mean log fare), so a route being expensive does not drive the result.

| ID | Null hypothesis (H0) | Test |
|---|---|---|
| H1 | Fares do not differ across advance-purchase windows | Kruskal-Wallis |
| H1b | No monotonic association between lead days and fare | Spearman |
| H1c | H1 restricted to non-festive departures | Kruskal-Wallis |
| H2 | Fares do not differ by departure day of week | Kruskal-Wallis |
| H3 | Fares do not differ between carriers | Kruskal-Wallis |
| H4 | Festive-period fares are not higher than other fares | One-sided Mann-Whitney U |
| H5 | Fares do not differ by departure time of day | Kruskal-Wallis |
| H6 | Re-observed fares show no systematic day-on-day change | Wilcoxon signed-rank |

A multivariate OLS model of log fare on route, booking window, weekday, carrier, time of day and festive period estimates each effect while holding the others constant.

## Index methodology

Web-scraped fares are **unbalanced**: on any departure day only some routes are quoted. A plain average would then rise or fall simply because an expensive route happened to be quoted. The headline index therefore uses the weighted **Time-Product Dummy (TPD)** method, which statistical offices use for scanner and web-scraped data:

```
ln p(r,t) = a_r + d_t + e(r,t)
APIx(t)   = 100 * exp(d_t - mean of d over the base period)
```

- `a_r` is a route fixed effect and `d_t` a period effect, estimated by weighted least squares.
- Each route's quotes are weighted `w_r / n_r`, so every route counts by its basket weight, not by how often it was quoted.
- Base periods: departure month January 2027 = 100 for daily, weekly and monthly indices; booking window T+30 = 100 for the lead-time index.
- Days with fewer than 3 routes priced are excluded from the daily index.
- Route weights are equal by default (`ROUTE_WEIGHTS` in `airfare/config.py`). Replace them with DGCA city-pair passenger shares when available. A distance-weighted version is reported as a sensitivity check.
- A matched-model **Jevons** index (the CPI standard for elementary aggregates) is computed as a cross-check.

## Headline results

Data: 2,642 quotes collected on 17 and 18 December 2026. Analysis sample: 651 non-stop quotes from 18 December, 20 routes, 100 departure dates (18 Dec 2026 to 28 Mar 2027). Full numbers are in `output/results.md`.

- **Seasonal peak:** December departures are priced 11.3% above January (monthly index 111.3). The daily index peaks at 140.5 on 3 January 2027, the return day after New Year, and at 127.4 on 24 December. February (99.6) and March (98.7) are flat. Distance-weighted, matched-Jevons and any-stop versions agree within about 1.5 points.
- **Lead time:** fares within two weeks of departure are 9–17% higher than about a month ahead (lead-time index T+7 = 117, T+15 = 109, T+30 = 100). In the regression, T+1 is +17.3%, T+7 +11.5% and T+15 +5.0%. Booking more than 30 days ahead saves nothing further.
- **Carriers:** Akasa Air's lowest fares are 4.5% below the route average, but in the regression its discount (−1.8%) is not significant; only Air India Express differs significantly from IndiGo (+3.7%, p = 0.049).
- **Festive period:** +7.8% median premium (H4, p < 0.001) and +6.5% in the regression (p = 0.019).
- **Day of week:** no significant effect (H2, p = 0.125).
- **Day-on-day:** 98% of fares observed on both days changed price (median 2.0%), but without a systematic direction (H6, p = 0.102). The collection-date index moved from 100 to 99.4.
- **Model fit:** R-squared = 0.858 (n = 648).

## Outputs

| Path | Contents |
|---|---|
| `output/results.md` | Auto-generated results summary with all tables |
| `output/figures/*.png` | Ten report figures (Times New Roman, sized for a 2 MB document) |
| `output/dashboard.html` | Interactive dashboard: daily index, lead-time curve, sector heatmap, route trends, tests |
| `output/tables/*.csv` | All indices, descriptives, test results, regression coefficients and ANOVA |
| `output/tables/regression_summary.txt` | Full statsmodels regression output |
| `output/index.json` | Index series served by the API |
| `data/airfare.db` | SQLite database of all collected quotes |
| `data/quotes_clean.csv` | Cleaned analysis dataset |
| `data/raw/<date>/` | Raw API responses |

### API

| Endpoint | Returns |
|---|---|
| `GET /` | Metadata: collection date, base periods, route basket |
| `GET /index/{series}?start=&end=` | `daily`, `weekly`, `monthly`, `lead_time` or `collection_series` |

## Project report

The Amity Online submission documents are in `report/`:

| File | Contents |
|---|---|
| `report/output/APIx_Project_Report.pdf` (`.docx`, `.doc`) | Portal version, 31 pages, under the 35,000-character limit |
| `report/output/APIx_Project_Report_Full.pdf` (`.docx`, `.doc`) | Full version with data model, code excerpts and appendices |
| `report/output/APIx_Extended_Abstract.pdf` (`.docx`, `.doc`) | Extended abstract, sections (a) to (f) |
| `report/SUBMISSION_FORM.md` | Text for every portal field and an upload checklist |
| `report/VIVA_ANSWERS.md` | Draft answers to the five viva questions |
| `PROJECT_DETAILS.md` | Complete technical reference |

The report follows the Amity guidelines (Times New Roman 12 pt, double spacing, 1-inch margins, APA running head, APA 6th references). Rebuild it with:

```sh
.venv/bin/python report/build/build.py             # from the frozen snapshot in report/data
.venv/bin/python report/build/build.py --refresh   # copy the latest outputs first
```

The report text quotes the 17–18 December 2026 results, so update `report/src/*.md` if you refresh the snapshot with new data. Building needs pandoc, Node.js and Google Chrome.

## Project structure

```
airfare/
  config.py     route basket, weights, booking windows, festive periods
  collect.py    API client, raw archive, SQLite storage
  clean.py      cleaning and derived variables
  index.py      TPD and Jevons index construction
  stats.py      descriptives, hypothesis tests, regression
  report.py     figures and HTML dashboard
  pipeline.py   end-to-end build and results summary
  api.py        FastAPI JSON API
run.py          CLI: collect | build | all
scripts/collect_daily.sh   scheduled daily run
tests/          unit tests (pytest)
report/
  src/          report chapters (Markdown)
  src-ea/       extended-abstract preface
  build/        build.py, styles, diagram page, Chrome helpers
  data/         frozen tables and figures used by the report
  images/       diagrams and screenshots
  output/       PDF, DOCX and DOC deliverables
```

## Limitations

1. **Two collection days.** The data mainly prices future departures, not how prices change over calendar time. The collection-date series (`index_collection_series`) gains a point every day the scheduler runs. The problem statement's 30-day back-test against DGCA data needs at least 30 days of collection.
2. **Festive period and lead time overlap.** In a short sample, the nearest departures are also the year-end holidays, so the two effects cannot be fully separated. H1c and the regression partly address this. Repeated daily collection removes the overlap.
3. **Lowest fare per day only.** The API returns the cheapest fare found per route and departure date, not every flight. The index tracks the lowest available fare, as consumer fare trackers do.
4. **Cached fares.** Quotes are fares found by other users' searches within the last 7 days, so less-searched routes such as BOM-HYD and BLR-HYD have fewer dates (7 to 15) than others (up to 86). The TPD method handles the gaps, but sparse routes have less precise estimates.
5. **Total fare only.** The API does not split base fare, taxes, user development fee and convenience charges.
6. **Equal route weights.** DGCA city-pair passenger shares were not available in machine-readable form. The distance-weighted sensitivity check changes the monthly index by less than 1 point.

## Continuing data collection

Run the collector once a day to build a real time series:

```sh
crontab -e
# add (adjust the path):
0 9 * * * /path/to/airfare-index/scripts/collect_daily.sh >> /path/to/airfare-index/data/cron.log 2>&1
```

Each run is idempotent for its date, and `run.py build` recomputes every output from the full database.

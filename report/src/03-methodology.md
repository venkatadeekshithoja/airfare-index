# Chapter 3: Research Methodology

## 3.1 Research Design {ea="d"}

The study uses a **descriptive** design to construct the index and summarize fares, and a **causal-comparative** (ex post facto) design to test how observed factors such as booking window and carrier are associated with fares. Fares are observed rather than manipulated, so the tests identify associations<!-- full -->; the multivariate model strengthens these by holding the other factors constant. The approach is quantitative and uses secondary data collected automatically from an official interface<!-- /full -->.

## 3.2 Population and Sampling {ea="d"}

The population is the set of domestic economy fares offered online to Indian consumers. A **non-probability, purposive** sample of routes was drawn: the ten city pairs connecting India's six largest metropolitan airports, collected in both directions to give 20 routes. These include all six pairs named in the problem statement plus DEL-HYD, BOM-HYD, BLR-CCU and BOM-MAA. Within each route, the study takes a **census** of all departure dates over the next four months, giving up to one non-stop quote per route and date on each collection day.

## 3.3 Data Source and Collection {ea="d"}

The problem statement requires collection that complies with each website's robots.txt file and terms of service. Before choosing a source, the candidate websites were checked on 17 December 2026 (Table 3.1).

| Source | Finding | Used |
|---|---|---|
| MakeMyTrip, Goibibo, Cleartrip, Ixigo, EaseMyTrip, Yatra | robots.txt disallows search pages, or automated requests are refused | No |
| Google Flights | robots.txt disallows flight search; bot verification page | No |
| IndiGo, Air India, SpiceJet | Refuse non-browser requests | No |
| Akasa Air | Fares come from a private booking API | No |
| Travelpayouts (Aviasales) Data API | Official, documented API with a free token | Yes |

: Table 3.1: Assessment of candidate fare data sources

The Travelpayouts API was therefore used. For every route, the collector requests each of the next four departure months, once for non-stop flights only and once for any number of stops. Each response lists the lowest one-way economy fare for every departure date, with the airline, flight number, departure time, stops and the date the fare was observed. <!-- full -->A second endpoint supplies route distances. <!-- /full -->Requests are rate-limited and every raw response is archived. Data was collected on 17 and 18 December 2026.

## 3.4 Data Preparation {ea="d"}

Quotes were stored in an SQLite database and processed by a cleaning pipeline that (1) removes records with missing fares or dates, (2) keeps only quotes observed within seven days of collection, (3) checks that every quote in the non-stop sample has zero stops, and (4) removes implausible values below 0.25 times or above 4 times the route median. Peaks of two to three times the median were kept as genuine dynamic pricing. No record failed these checks.

Each quote was classified by lead days (departure minus observation date), booking window (T+1 = 0–3 days, T+7 = 4–10, T+15 = 11–22, T+30 = 23–37, T+45 = 38–52, T+60 = 53–75, T+90 = 76–120), weekday, time band (early before 08:00, day, evening after 17:00), carrier, distance and a festive flag for departures from 19 December 2026 to 4 January 2027. The analysis sample is the 651 non-stop quotes from the latest collection day, 18 December 2026.

## 3.5 Hypotheses {ea="b"}

Pooled tests compare **route-relative log fares** (log fare minus the route's mean log fare), so a route being expensive does not affect the comparison. Table 3.2 lists the null hypotheses; each alternative is that the stated difference exists.

| ID | Null hypothesis (H0) | Test |
|---|---|---|
| H1 | Fares do not differ across advance-purchase windows | Kruskal-Wallis H |
| H1b | There is no monotonic association between lead days and fare | Spearman rank correlation |
| H1c | H1 holds for non-festive departures only | Kruskal-Wallis H |
| H2 | Fares do not differ by departure day of week | Kruskal-Wallis H |
| H3 | Fares do not differ between carriers | Kruskal-Wallis H |
| H4 | Festive-period fares are not higher than other fares | Mann-Whitney U (one-sided) |
| H5 | Fares do not differ by departure time of day | Kruskal-Wallis H |
| H6 | Re-observed fares show no systematic day-on-day change | Wilcoxon signed-rank |

: Table 3.2: Study hypotheses and tests

## 3.6 Statistical Techniques {ea="d"}

Fare distributions are right-skewed, so rank-based (non-parametric) tests were chosen. The Kruskal-Wallis test (Kruskal & Wallis, 1952) compares three or more groups, with epsilon-squared as the effect size. The Mann-Whitney U test (Mann & Whitney, 1947) compares two groups, with the rank-biserial correlation as the effect size. Spearman's rank correlation (Spearman, 1904) measures monotonic association. The Wilcoxon signed-rank test (Wilcoxon, 1945) compares fares for the same route and date on consecutive days, using only re-observed fares. All tests use α = 0.05.

Because the factors overlap (for example, the nearest departures are also holiday departures), a multivariate ordinary least squares (OLS) model was also estimated:

```
ln(fare) = route effects + booking window + weekday + carrier
           + time band + festive + error
```

The reference categories are the T+30 window, Tuesday, IndiGo and the day time band. Standard errors use the HC3 heteroskedasticity-consistent estimator (MacKinnon & White, 1985). A coefficient *b* translates into a fare effect of 100 × (e^*b* − 1) percent.

## 3.7 Index Construction {ea="d"}

Because routes are not priced on every departure date, the index uses the weighted Time-Product Dummy method described in Section 2.3:

```
ln p(r,t) = a(r) + d(t) + e(r,t)
APIx(t)   = 100 × exp( d(t) − mean of d over the base period )
```

Here *a(r)* is a route fixed effect and *d(t)* a period effect, estimated by weighted least squares. Each quote on route *r* receives the weight *w(r)* / *n(r)*, where *w(r)* is the route's basket weight and *n(r)* its number of quotes, so that every route counts according to its weight rather than how often it happens to be quoted. Route weights are equal because Directorate General of Civil Aviation (DGCA) city-pair passenger data was not available in machine-readable form; a distance-weighted index is a sensitivity check.

The outputs are daily, weekly and monthly indices by departure date (January 2027 = 100), a lead-time index (T+30 = 100) and a collection-date series pricing departures 7–37 days ahead on each collection day. A matched-model Jevons index is a cross-check<!-- full -->, and days with fewer than three priced routes are excluded from the daily index<!-- /full -->.

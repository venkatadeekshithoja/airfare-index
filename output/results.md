# Results summary (auto-generated)

Collection date: 18 December 2026. Source: Travelpayouts/Aviasales Data API.
Sample: lowest non-stop one-way economy fare per route per departure date.

## Data pipeline

| Step | Rows |
|---|---|
| Raw quotes (all samples, all collection days) | 2642 |
| After removing missing values | 2642 |
| After staleness filter (observed within 7 days) | 2642 |
| After non-stop consistency check | 2642 |
| Implausible fares removed (< 0.25x or > 4x route median) | 0 |
| Clean rows | 2642 |
| Analysis sample (non-stop, latest collection) | 651 |

## Key indicators

- **Non-stop quotes analyzed:** 651
- **Routes priced:** 20 / 20
- **Departure dates:** 100
- **Median fare:** INR 9,075
- **T+1 vs T+30 index:** 115
- **Widest route max/min:** 2.25x
- **Collection days:** 2
- **Fares changed day-on-day:** 98%

## Monthly index by departure month (2027-01 = 100)

| departure_month   |   index |   routes_priced |   avg_fare |
|:------------------|--------:|----------------:|-----------:|
| 2026-12           |  111.32 |              20 |       9002 |
| 2027-01           |  100    |              19 |       8426 |
| 2027-02           |   99.6  |              15 |       8579 |
| 2027-03           |   98.68 |              14 |       8703 |

Distance-weighted (sensitivity): 2026-12: 110.5, 2027-01: 100.0, 2027-02: 99.2, 2027-03: 98.4
Matched-model Jevons (cross-check): 2026-12: 111.8 (19 routes), 2027-01: 100.0 (19 routes), 2027-02: 100.0 (15 routes), 2027-03: 98.6 (14 routes)
Any-stops sample (robustness): 2026-12: 112.7, 2027-01: 100.0, 2027-02: 98.1, 2027-03: 97.1

## Collection-date series (T+7 to T+37 horizon, first collection day = 100)

| collected_on   |   index |   routes_priced |   n_quotes |   avg_fare |
|:---------------|--------:|----------------:|-----------:|-----------:|
| 2026-12-17     |  100    |              20 |        321 |       8810 |
| 2026-12-18     |   99.44 |              20 |        317 |       8677 |

Day-on-day re-observed pairs: 88 (up: 58, down: 28, unchanged: 2).

## Lead-time index (T+30 = 100)

| lead_window   |   index |   routes_priced |   avg_fare |
|:--------------|--------:|----------------:|-----------:|
| T+1           |  114.86 |              10 |      11071 |
| T+7           |  117.03 |              20 |       8750 |
| T+15          |  108.98 |              19 |       9142 |
| T+30          |  100    |              16 |       8384 |
| T+45          |  101.26 |              18 |       8042 |
| T+60          |  102.96 |              15 |       8753 |
| T+90          |  101.11 |              15 |       8521 |

## Hypothesis tests (alpha = 0.05)

| ID | Hypothesis | Test | Statistic | p-value | Effect size | Decision |
|---|---|---|---|---|---|---|
| H1 | H0: fares do not differ across advance-purchase windows | Kruskal-Wallis H | 204.426 | < 0.001 | epsilon^2 = 0.318 | Reject H0 |
| H1b | H0: no monotonic association between lead days and fare | Spearman rank correlation | -0.426 | < 0.001 | rho = -0.426 | Reject H0 |
| H1c | H0: fares do not differ across windows (non-festive departures only) | Kruskal-Wallis H | 29.295 | < 0.001 | epsilon^2 = 0.067 | Reject H0 |
| H2 | H0: fares do not differ by departure day of week | Kruskal-Wallis H | 9.981 | 0.125 | epsilon^2 = 0.006 | Fail to reject H0 |
| H3 | H0: fares do not differ between carriers | Kruskal-Wallis H | 120.516 | < 0.001 | epsilon^2 = 0.182 | Reject H0 |
| H4 | H0: festive-period fares are not higher than other fares | Mann-Whitney U (one-sided) | 81587.0 | < 0.001 | rank-biserial r = 0.675; median premium = 7.76% | Reject H0 |
| H5 | H0: fares do not differ by departure time of day | Kruskal-Wallis H | 27.925 | < 0.001 | epsilon^2 = 0.040 | Reject H0 |
| H6 | H0: re-observed fares show no systematic day-on-day change | Wilcoxon signed-rank | 1491.0 | 0.102 | 98% of fares changed; median |change| = 2.0%; mean change = +0.25% | Fail to reject H0 |

## Multivariate model

OLS on log fare with route fixed effects, HC3 robust standard errors.
n = 648, R-squared = 0.858, adjusted R-squared = 0.850.

| Term | Coefficient | Effect on fare | p-value |
|---|---|---|---|
| C(lead_window, Treatment('T+30'))[T.T+1] | 0.1595 | +17.3% | < 0.001 |
| C(lead_window, Treatment('T+30'))[T.T+15] | 0.0483 | +5.0% | 0.035 |
| C(lead_window, Treatment('T+30'))[T.T+45] | 0.0107 | +1.1% | 0.249 |
| C(lead_window, Treatment('T+30'))[T.T+60] | 0.0274 | +2.8% | 0.002 |
| C(lead_window, Treatment('T+30'))[T.T+7] | 0.1085 | +11.5% | < 0.001 |
| C(lead_window, Treatment('T+30'))[T.T+90] | 0.0172 | +1.7% | 0.112 |
| C(dow, Treatment('Tue'))[T.Fri] | 0.0196 | +2.0% | 0.186 |
| C(dow, Treatment('Tue'))[T.Mon] | -0.0047 | -0.5% | 0.712 |
| C(dow, Treatment('Tue'))[T.Sat] | 0.0007 | +0.1% | 0.958 |
| C(dow, Treatment('Tue'))[T.Sun] | 0.0188 | +1.9% | 0.247 |
| C(dow, Treatment('Tue'))[T.Thu] | 0.0248 | +2.5% | 0.096 |
| C(dow, Treatment('Tue'))[T.Wed] | -0.0056 | -0.6% | 0.669 |
| C(airline, Treatment('6E'))[T.AI] | 0.0111 | +1.1% | 0.345 |
| C(airline, Treatment('6E'))[T.IX] | 0.0365 | +3.7% | 0.049 |
| C(airline, Treatment('6E'))[T.QP] | -0.0180 | -1.8% | 0.181 |
| C(time_band, Treatment('Day (08-17)'))[T.Early (00-08)] | 0.0099 | +1.0% | 0.448 |
| C(time_band, Treatment('Day (08-17)'))[T.Evening (17-24)] | -0.0129 | -1.3% | 0.287 |
| festive | 0.0628 | +6.5% | 0.019 |

## Route descriptives

| route   |   n |   mean |   median |   min |   max |   std |   cv_pct |   max_min_ratio |   distance_km |   fare_per_km |
|:--------|----:|-------:|---------:|------:|------:|------:|---------:|----------------:|--------------:|--------------:|
| MAA-DEL |  25 |  11942 |    11916 | 11058 | 13627 |   513 |      4.3 |            1.23 |          1760 |          6.77 |
| DEL-MAA |  46 |  11720 |    11344 | 10700 | 13983 |   797 |      6.8 |            1.31 |          1760 |          6.45 |
| CCU-BLR |  13 |  10998 |    10707 |  8170 | 18350 |  2669 |     24.3 |            2.25 |          1545 |          6.93 |
| DEL-BLR |  56 |  10806 |    10513 |  9182 | 18459 |  1569 |     14.5 |            2.01 |          1708 |          6.16 |
| DEL-HYD |  23 |  10346 |    10089 |  9123 | 12210 |   928 |      9   |            1.34 |          1265 |          7.98 |
| BLR-DEL |  52 |  10172 |     9812 |  8663 | 15512 |  1352 |     13.3 |            1.79 |          1708 |          5.74 |
| DEL-CCU |  54 |   9881 |     9686 |  9188 | 13835 |   688 |      7   |            1.51 |          1312 |          7.38 |
| HYD-DEL |  21 |   9490 |     9252 |  8578 | 11875 |   796 |      8.4 |            1.38 |          1265 |          7.31 |
| CCU-DEL |  47 |   8846 |     9075 |  7195 | 11098 |   911 |     10.3 |            1.54 |          1312 |          6.92 |
| BLR-CCU |  86 |   8865 |     8252 |  7902 | 14323 |  1638 |     18.5 |            1.81 |          1545 |          5.34 |
| MAA-BOM |  17 |   7949 |     7843 |  7352 |  8966 |   388 |      4.9 |            1.22 |          1033 |          7.59 |
| DEL-BOM |  66 |   7108 |     6886 |  5546 | 12479 |  1017 |     14.3 |            2.25 |          1139 |          6.05 |
| BOM-DEL |  56 |   7139 |     6853 |  6121 | 13263 |  1318 |     18.5 |            2.17 |          1139 |          6.02 |
| BOM-MAA |  16 |   7013 |     6830 |  6293 |  9264 |   687 |      9.8 |            1.47 |          1033 |          6.61 |
| HYD-BOM |   7 |   6699 |     6664 |  6597 |  6938 |   112 |      1.7 |            1.05 |           621 |         10.73 |
| BOM-HYD |  11 |   6625 |     6553 |  6439 |  6955 |   163 |      2.5 |            1.08 |           621 |         10.55 |
| BLR-BOM |  13 |   5759 |     5552 |  4461 |  7568 |   991 |     17.2 |            1.7  |           834 |          6.66 |
| HYD-BLR |  13 |   5594 |     5458 |  4897 |  7217 |   574 |     10.3 |            1.47 |           455 |         12    |
| BLR-HYD |  14 |   5885 |     5358 |  4709 |  8316 |  1097 |     18.6 |            1.77 |           455 |         11.78 |
| BOM-BLR |  15 |   5566 |     5331 |  4521 |  8017 |   864 |     15.5 |            1.77 |           834 |          6.39 |

## Figures

- figures/fig1_daily_index.png
- figures/fig2_lead_time_index.png
- figures/fig3_lead_time_curve.png
- figures/fig4_route_week_heatmap.png
- figures/fig5_day_of_week.png
- figures/fig6_carrier.png
- figures/fig7_time_of_day.png
- figures/fig8_route_distribution.png
- figures/fig9_monthly_index.png
- figures/fig10_day_on_day_change.png

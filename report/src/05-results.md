# Chapter 5: Data Analysis and Results

## 5.1 Data Collected

Table 5.1 summarizes the data pipeline. Across the two collection days and both samples, 2,642 quotes were collected and all passed the quality checks. The analysis sample contains the 651 non-stop quotes from 18 December 2026, covering all 20 routes and 100 departure dates from 18 December 2026 to 28 March 2027. IndiGo (236 quotes), Akasa Air (202), Air India (112) and Air India Express (98) account for almost all lowest fares. The median fare is INR 9,075<!-- full -->, and 233 quotes (36%) fall in the festive period<!-- /full -->.

{{TABLE:cleaning}}

Fares follow distance only loosely: the long Chennai–Delhi routes are the most expensive (median about INR 11,300–11,900), while short Bengaluru–Hyderabad flights cost more than INR 11 per kilometer compared with about INR 5.3 on Bengaluru–Kolkata. Within routes, the highest fare is up to 2.25 times the lowest, confirming the dynamic pricing described in the problem statement.

<!-- full -->
Table 5.2 gives the statistics for each route.

{{TABLE:routes}}
<!-- /full -->

## 5.2 The Airfare Price Index {ea="e"}

Table 5.3 reports the monthly APIx by departure month. December departures are priced 11.3% above January (index 111.3), while February (99.6) and March (98.7) are close to January. The distance-weighted index, the matched Jevons index and the any-stop sample agree within about 1.5 points, so the result does not depend on weights, formula or the exclusion of connecting flights.

{{TABLE:monthly}}

The daily index (Figure 5.1) shows where the December premium comes from. It peaks at 140.5 on 3 January 2027, the main return day after the New Year holidays, and at 127.4 on 24 December, the start of the Christmas break. From mid-January it settles between about 90 and 105.

![Figure 5.1: Daily Airfare Price Index by departure date (January 2027 = 100)](report/data/figures/fig1_daily_index.png)

<!-- full -->
Figure 5.2 shows the same pattern route by route. The pre-Christmas premium is strongest on departures from Bengaluru to Kolkata and Delhi and from Mumbai to Delhi, where weekly fares in the two weeks before Christmas are roughly 20–45% above the route average. In the week starting 28 December the pattern reverses direction: Kolkata–Bengaluru fares rise to about 70% above average as travelers return after the New Year.

![Figure 5.2: Sector heatmap of weekly fares relative to each route's average](report/data/figures/fig4_route_week_heatmap.png)
<!-- /full -->

## 5.3 Lead Time {ea="e"}

The lead-time index (Table 5.4 and Figure 5.3) compares fares by booking window, with booking about a month ahead (T+30) as the base. Fares are 9–17% higher for departures within two weeks, and beyond 30 days they are 1–3% higher than at T+30 rather than lower. T+1 covers only ten routes, which is why it is slightly below T+7 here; the regression in Section 5.5 gives a steady gradient of +17.3% (T+1), +11.5% (T+7) and +5.0% (T+15).

{{TABLE:lead}}

![Figure 5.3: Lead-time index by advance-purchase window (T+30 = 100)](report/data/figures/fig2_lead_time_index.png)

## 5.4 Hypothesis Tests {ea="e"}

Table 5.5 reports the hypothesis tests on route-relative log fares.

{{TABLE:tests}}

- **H1 (booking window): rejected.** Fares differ strongly by window (ε² = 0.318) and fall as lead time increases (ρ = −0.426), also for non-festive departures alone (H1c).
- **H2 (day of week): not rejected.** Sunday is about 3% above the route average and Tuesday–Wednesday about 2% below, but not significantly.
- **H3 (carrier): rejected.** Akasa Air's lowest fares are 4.5% below the route average; the other carriers are 2–3% above.
- **H4 (festive period): rejected.** Festive departures carry a median premium of 7.8% over other departures (r = 0.675).
- **H5 (time of day): rejected.** Early departures are about 2% above the route average and evening departures 1.5% below.
- **H6 (day-on-day drift): not rejected.** Of 88 re-observed fares, 98% changed price (median 2.0%), but 58 rose and 28 fell, and the mean change of +0.25% is not significant.

<!-- full -->
Table 5.6 gives the group-level figures behind H2 to H5.

{{TABLE:factors}}
<!-- /full -->

## 5.5 Multivariate Model {ea="e"}

The single-factor tests do not show whether factors overlap. The OLS model (Table 5.7) explains 85.8% of the variance in log fares (adjusted R-squared = 0.850, n = 648). Holding route and the other factors constant:

- Booking window remains the strongest factor: +17.3% for T+1, +11.5% for T+7 and +5.0% for T+15 relative to T+30. Windows beyond 30 days add only 1–3%.
- The festive period adds 6.5% (p = 0.019).
- Carriers differ jointly (ANOVA F = 5.34, p = 0.001), but only Air India Express is significantly above IndiGo (+3.7%, p = 0.049); Akasa Air's raw discount shrinks to −1.8% and is not significant.
- Time of day is no longer significant (ANOVA p = 0.057), so H5 mainly reflects which routes and carriers fly at each time.
- No weekday effect is significant at the 5% level.

{{TABLE:regression}}

## 5.6 Change Over Time {ea="e"}

The collection-date series prices the basket for departures 7–37 days ahead on each collection day. Between 17 and 18 December 2026 it moved from 100 to 99.4 (Table 5.8). Two observations are not yet a trend, but they show how the index becomes a daily series as collection continues. Figure 5.4 shows that individual fares move in both directions every day<!-- full -->, which is why an index needs many quotes to give a stable reading<!-- /full -->.

{{TABLE:collection}}

![Figure 5.4: Day-on-day change in fares observed on both collection days](report/data/figures/fig10_day_on_day_change.png)

<!-- full -->
## 5.7 Additional Views

Figure 5.5 shows the full lead-time curve, using every individual lead day rather than windows, and Figure 5.6 compares carriers on the same routes. Figure 5.7 shows the spread of fares within each route.

![Figure 5.5: Lead-time curve: fare relative to route average by days before departure](report/data/figures/fig3_lead_time_curve.png)

![Figure 5.6: Fare by carrier relative to route average](report/data/figures/fig6_carrier.png)

![Figure 5.7: Fare distribution by route](report/data/figures/fig8_route_distribution.png)
<!-- /full -->

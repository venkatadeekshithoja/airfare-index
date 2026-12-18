# Chapter 7: Conclusion and Future Work

## 7.1 Conclusion

This project built and evaluated a prototype Airfare Price Index for India in response to SIH problem statement 26056. All five objectives were met: an ethical collector, a documented cleaning pipeline, a weighted TPD index engine, tests of six hypotheses with a multivariate model, and a dashboard and JSON API supported by automated tests.

The analysis shows that Indian domestic fares are driven mainly by route, booking window and the holiday calendar. December departures are 11.3% more expensive than January departures, last-minute bookings cost up to 17% more than bookings a month ahead, and individual fares change almost every day. Manual price collection cannot capture these movements, which supports an index based on online fare data.

## 7.2 Limitations

1. **Short collection period.** Two collection days mainly compare future departure dates, not change over calendar time; the problem statement's 30-day back-test against DGCA fares needs 30 days of collection.
2. **Lowest fare only.** The API reports the cheapest fare found per route and date, not every flight or fare class, so the index tracks the lowest available fare.
3. **Cached observations.** Fares come from recent user searches, so less-searched routes have fewer dates.
4. **Total fare only.** Taxes and fees cannot be separated from the base fare.
5. **Equal weights and a metro-only basket.**
6. **Overlap of factors.** In a short sample, the nearest departures are also holiday departures; the regression reduces but cannot fully remove this overlap.

## 7.3 Future Work

- Run the collector daily (a scheduler script is included) to build a continuous series and perform the 30-day back-test against DGCA data.
- Obtain a licensed feed from airlines or travel platforms covering every fare class and the tax breakdown.
- Introduce DGCA passenger weights and tier-2 and tier-3 routes.
- Add seasonal adjustment once a year of data is available, and deploy the dashboard and API publicly.

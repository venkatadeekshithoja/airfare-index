# Chapter 1: Introduction

## 1.1 Background

The Consumer Price Index (CPI) compiled by the National Statistical Office (NSO) of the Ministry of Statistics and Programme Implementation (MoSPI) is India's main measure of retail inflation. The Reserve Bank of India uses it as the target of its inflation-targeting framework<!-- full -->, so errors in the CPI affect monetary policy, wage indexation and government programs that are linked to prices<!-- /full -->.

Air travel is one of the items in the CPI's transport sub-group. Its prices are collected mainly by hand, from a small set of outlets and ticketing offices. <!-- full -->This approach was designed for goods whose prices change slowly. <!-- /full -->Domestic airfares behave very differently: airlines use revenue-management systems that change prices continuously in response to remaining seats, time to departure, competitor fares and expected demand. The SIH problem statement notes that the same sector can vary by 200–400% within a single day, and that more than 90% of domestic tickets are now sold online through airline websites and online travel agencies (OTAs). A few manually collected quotes cannot represent what Indian travelers actually pay.

<!-- full -->
India's domestic aviation market has grown rapidly over the last decade, with new low-cost carriers, regional connectivity schemes and the consolidation of full-service airlines. Travel between the six largest metropolitan areas accounts for a large share of passengers, and fares on these routes are visible to millions of consumers every day through comparison and booking websites. At the same time, statistical offices in several countries have started to replace or supplement manual price collection with scanner data and web data, because these sources are cheaper to collect, larger, and closer to the transactions consumers make. The combination of a fast-moving market and new data sources makes airfares a natural candidate for a modernized price-collection approach in India.
<!-- /full -->

## 1.2 Problem Statement

Smart India Hackathon (SIH) 2026 problem statement 26056, published by MoSPI, asks for "a Real-time Airfare Price Index for India through Automated Web Scraping of Airline and Online Travel Aggregator Portals for Augmentation of the Consumer Price Index." The expected solution includes a collection engine that respects robots.txt and terms of service, a cleaned database, an index for a basket of city pairs and advance-purchase windows (T+1 to T+45 days), and a dashboard with an API.

This project treats the problem as both a software prototype and a research study<!-- full -->: beyond building the system, it asks what the collected data reveals about how Indian airfares are set, and whether those patterns are strong enough that an official index must account for them<!-- /full -->.

## 1.3 Objectives

1. To design an ethical, automated collector of domestic airfare quotes for a representative basket of routes and booking windows.
2. To clean and classify the quotes into an analysis-ready dataset with documented quality checks.
3. To construct daily, weekly and monthly Airfare Price Indices, and a lead-time index, using a method suitable for incomplete web data.
4. To test whether booking window, day of week, carrier, holiday period and departure time affect fares, and whether fares drift from day to day.
5. To present the results through a dashboard and an API that statistical users could consume.

## 1.4 Research Questions

- RQ1: How do fares change with the number of days between booking and departure?
- RQ2: Do day of week, carrier, time of day and the holiday period affect fares?
- RQ3: How volatile are fares for the same route and date from day to day?
- RQ4: Is an index built from incomplete online fare data stable?

## 1.5 Scope and Significance

The study covers one-way economy fares for 20 directional routes between Delhi (DEL), Mumbai (BOM), Bengaluru (BLR), Kolkata (CCU), Hyderabad (HYD) and Chennai (MAA), for departures up to four months ahead, collected on 17 and 18 December 2026. International travel, premium cabins, ancillary charges and the fares of individual intermediaries are out of scope.

The work offers official statisticians a reproducible method for an airfare index from online data<!-- full -->, gives researchers evidence on dynamic pricing in Indian domestic aviation, and translates into practical booking advice for travelers<!-- /full -->.

<!-- full -->
## 1.6 Organization of the Report

Chapter 2 reviews the literature on CPI measurement, online price data, index-number methods and airline pricing. Chapter 3 describes the research design, sampling, data collection, hypotheses and statistical techniques. Chapter 4 explains the design and implementation of the software. Chapter 5 presents the results, Chapter 6 interprets them and draws out recommendations and implications, and Chapter 7 concludes with limitations and future work. Appendices document the data dictionary, the full regression output and selected source code.
<!-- /full -->

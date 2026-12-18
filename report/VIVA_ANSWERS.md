# Amity Online "Viva Submission" answers: APIx

Five questions, 6 marks each. Copy the text inside each box into the matching answer field and click **Save as Draft** after each one.

Questions 3 and 5 ask how your guide and organization supported you. The answers below are drafts based on how this project was set up: a self-initiated project with a guide from HCL Technologies. **Edit them so they describe the support you actually received.** Examiners compare viva answers with the report, so keep the facts consistent with it.

---

## 1. Describe your project work in brief? (6 marks)

```text
My project is APIx, a real-time Airfare Price Index for India built from online fare data. It is based on Smart India Hackathon 2026 problem statement 26056 from the Ministry of Statistics and Programme Implementation (MoSPI). The official Consumer Price Index still collects air fares manually from a few outlets, although most tickets are now sold online at prices that change every day.

I built a Python system that collects the lowest one-way economy fare for every departure date over the next four months on 20 routes between Delhi, Mumbai, Bengaluru, Kolkata, Hyderabad and Chennai. I first reviewed the robots.txt files and terms of service of travel and airline websites. Because they do not allow automated access to search pages, I used the official Travelpayouts Data API. I collected 2,642 fare quotes on 17 and 18 December 2026, stored them in an SQLite database, cleaned them and classified them by booking window, weekday, departure time, carrier and holiday period.

I then calculated daily, weekly and monthly price indices using the Time-Product Dummy method, which handles routes that are not priced every day. I tested six hypotheses with Kruskal-Wallis, Mann-Whitney U, Spearman and Wilcoxon tests and an OLS regression model. The results are shown in an interactive dashboard and a JSON API, and the code is covered by 13 automated tests.
```

## 2. What you concluded in your project? (6 marks)

```text
I concluded that an airfare index built from online data captures price movements that manual collection misses, and that it is stable enough to support the official Consumer Price Index.

The main findings were:
1. Seasonal peak: December departures were priced 11.3% above January departures, with daily peaks around Christmas (24 December) and the New Year return day (3 January).
2. Booking window: fares booked within two weeks of departure were 5-17% higher than fares booked about a month ahead, and booking more than 30 days ahead gave no further saving.
3. Carrier, holiday period and departure time had significant effects on fares, but day of week did not, which contradicts the common belief that midweek flights are much cheaper.
4. Fares are very volatile: 98% of the fares I observed on both days had changed price within one day, but without a consistent upward or downward direction.
5. The regression model explained 85.8% of the variation in fares, and the index gave almost the same result with distance weights, the Jevons formula and connecting flights included.

I recommended that MoSPI supplement manual collection with official or licensed data feeds, use a multilateral index method, price a fixed booking horizon each day, and adopt passenger-based route weights. The main limitation is the short collection period; running the collector daily would allow the 30-day comparison with DGCA data that the problem statement asks for.
```

## 3. At what level Organization and your project guide supported in project execution? (6 marks)

> Draft: change the details so they match the support you actually received.

```text
This was a self-initiated academic project, so there was no sponsoring organization; the data came from a public, official API and the work was done independently. My project guide, Mr. Pushpak Gadge, Remote Desktop Engineer at HCL Technologies, supported me at a guidance level rather than in the hands-on development.

He helped me choose a topic that was relevant and feasible, and encouraged me to take a real government problem statement instead of a generic project. He guided me on structuring the work as a research study with clear objectives, hypotheses and a methodology, as the Amity guidelines require. From his industry experience in IT infrastructure, he advised me to design the data collection to be reliable and repeatable, with error handling, rate limiting and secure handling of the API token. He also reviewed my progress and gave feedback on the report's structure and clarity.

The coding, data collection, statistical analysis and report writing were carried out by me, using his feedback to improve the work at each stage.
```

## 4. How well were your academic and professional talents put to use in this project? (6 marks)

```text
The project used most of what I learned in my BCA program and applied it to a real problem.

Programming: I wrote the complete system in Python, including an API client, a data-cleaning pipeline, the index calculations, an interactive dashboard and a FastAPI web service, organized into separate modules.
Database management: I designed an SQLite database with a primary key that prevents duplicate records when the collector is run again on the same day.
Statistics and mathematics: I applied descriptive statistics, non-parametric hypothesis tests, correlation, regression with fixed effects and index-number methods, and interpreted p-values and effect sizes.
Web technologies and APIs: I worked with REST APIs, JSON data and the robots.txt standard, and built my own API for others to use the index.
Software engineering: I used version control with Git and GitHub, wrote 13 automated unit tests, and documented the system so it can be reproduced.
Research and communication: I reviewed academic literature on price indices and airline pricing, followed the APA referencing style, and wrote the report and presented results in tables, charts and a dashboard.

Professionally, the project developed my problem solving, especially in choosing a legal and ethical data source when websites blocked scraping, and my ability to manage a complete project from idea to deliverable.
```

## 5. Which stage of the projects execution received the most assistance from the organisation or your project guide? (6 marks)

> Draft: name the stage where you actually received the most help.

```text
The planning and research-design stage received the most assistance from my project guide.

At the start, the main challenge was turning a broad hackathon problem statement into a focused, feasible academic project. My guide helped me define clear objectives and research questions, decide which routes and booking windows to include, and frame the work as a study with testable hypotheses rather than only a software build. He also guided me when I found that most travel and airline websites do not allow automated data collection. His advice was to stay compliant with their terms and look for an official data source, which led me to use the Travelpayouts Data API.

In the later stages, the development, data collection and analysis were mostly my own work, with the guide reviewing progress. At the end, he gave feedback on the report's structure and on presenting the results and limitations clearly. Because there was no sponsoring organization, the support came from my guide rather than from an organization.
```

---

## Viva preparation

Like the Sentinel project's checklist, these are questions an examiner may ask in a follow-up viva. Be ready to answer them in your own words.

1. **What problem does the project solve?** The CPI collects air fares by hand from a few outlets, but fares are sold online and change daily. APIx builds an index from online fare data, as asked by SIH problem statement 26056 (MoSPI).
2. **Why did you not scrape MakeMyTrip or airline websites?** Their robots.txt files disallow search pages, or they block automated requests. The problem statement requires compliance with robots.txt and terms of service, so I used the official Travelpayouts Data API.
3. **What exactly is one data point?** The lowest one-way economy fare (total, in INR, one adult) found for one route and one departure date, with carrier, flight, time, stops and the date it was observed.
4. **What is the Time-Product Dummy (TPD) method, and why use it?** A regression of log fare on route effects and period effects. Not every route is priced every day; a simple average would rise just because an expensive route was quoted. TPD separates price change from route mix.
5. **What is the difference between TPD and Jevons?** Jevons is the geometric mean of price relatives for routes priced in both periods (the CPI standard for elementary indices). TPD uses all data even when routes are missing. I used Jevons as a cross-check; both gave December about 111-112.
6. **Why non-parametric tests?** Fares are right-skewed and not normally distributed, so rank-based tests (Kruskal-Wallis, Mann-Whitney U, Spearman, Wilcoxon) are more reliable than t-tests or ANOVA on raw fares.
7. **What is a route-relative log fare?** Log fare minus the route's average log fare. It removes the effect of a route simply being expensive, so comparisons across routes are fair.
8. **Why use a regression as well as the tests?** The factors overlap: in December the nearest departures are also holiday departures. The regression measures each factor while holding the others constant. For example, Akasa Air's raw 4.5% discount fell to an insignificant 1.8%.
9. **What does p < 0.05 mean here?** If the null hypothesis were true, a difference this large would happen less than 5% of the time by chance, so I reject the null hypothesis.
10. **What are the limitations?** Only two collection days; lowest fare per day only; cached observations; total fare without the tax breakdown; equal route weights; metro routes only; holiday and short-lead departures overlap.
11. **How would you make it a real "real-time" index?** Run the collector daily (the script is included), build the collection-date series over at least 30 days, compare it with DGCA average fares, and use DGCA passenger weights.
12. **How did you test the software?** 13 pytest unit tests, including synthetic data with known answers (if all fares rise 20%, the index must be exactly 120 even with missing routes), plus manual checks of the API and dashboard.

## Before final submission

- Read the **Terms and Conditions**: if the project report is rejected, the viva answers are not evaluated, and the viva has to be answered again with the revised report.
- Tick **I Understood, agreed and Noted** only after all five answers are saved.
- Click **Final Project Viva Submission** last. Submit the project report and plagiarism report on the Project Work tab first.
- If you replace the report text with your rewritten version, check that these answers still match its numbers and wording.

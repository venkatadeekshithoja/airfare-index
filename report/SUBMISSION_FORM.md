# Amity Online "Project Work" form: APIx

Fields are listed in the order they appear on the **Project Work** tab: the left column from top to bottom, then the right column. Copy the text inside each box into the matching field.

---

## Left column

### 1. Project Title

```text
A Real-Time Airfare Price Index for India Using Online Fare Data
```

11 words; the guidelines allow up to 12.

### 2. Project Area (Specialization/Stream)

```text
Data Analytics / Applied Statistics and Software Development
```

If the portal expects your official BCA specialization name, enter it exactly as shown in your enrollment record.

### 3. Abstract

```text
India's Consumer Price Index records air fares through manual price collection, although most domestic tickets are now sold online at prices that change daily. This project, based on Smart India Hackathon 2026 problem statement 26056 from the Ministry of Statistics and Programme Implementation, builds a prototype Airfare Price Index (APIx) from online fare data. A Python system collects the lowest one-way economy fare for every departure date on 20 metro routes through the official Travelpayouts Data API, cleans the data, and computes daily, weekly and monthly indices with the Time-Product Dummy method. Six hypotheses about booking window, weekday, carrier, holiday period, time of day and daily volatility are tested with non-parametric tests and a regression model. December departures cost 11.3% more than January departures, and fares within two weeks of departure are 5-17% higher than a month ahead, while day of week has no significant effect. Results are published through a dashboard and a JSON API.
```

### 4. Why this topic has been chosen

```text
Air fares in India change every day, but the official price index still relies on a few manually collected quotes. The problem was published by the Government of India through the Smart India Hackathon, so it addresses a real need. It also combines my interests in programming and data analysis: it required building an automated data collector, applying index-number methods used by statistical offices, and testing hypotheses on real data that I collected myself.
```

### 5. Project Objective

```text
1. To design an ethical, automated collector of domestic airfares for a representative basket of routes and booking windows.
2. To clean and classify the fares into an analysis-ready dataset with documented quality checks.
3. To construct daily, weekly and monthly Airfare Price Indices and a lead-time index using a method suitable for incomplete web data.
4. To test whether booking window, day of week, carrier, holiday period and departure time affect fares, and whether fares drift from day to day.
5. To present the results through a dashboard and an API that statistical users could consume.
```

### 6. Scope of the Project

```text
The project covers one-way economy fares on 20 directional routes between Delhi, Mumbai, Bengaluru, Kolkata, Hyderabad and Chennai, for departures up to four months ahead, collected on 17 and 18 December 2026 (2,642 fare quotes). It includes data collection, cleaning, index construction, hypothesis testing, an interactive dashboard and a JSON API. International flights, premium cabins, ancillary fees, non-metro routes and a 30-day back-test against DGCA data are outside the scope of this submission.
```

### 7. Contribution of this Project

```text
The project shows how a statistical office could produce an airfare index from online data in a compliant way, using an official API instead of scraping websites that prohibit it. It applies the Time-Product Dummy method to handle incomplete daily data, provides new evidence on dynamic pricing in Indian domestic aviation, and delivers a working, tested prototype (collector, index engine, dashboard and API) that can run daily to build a continuous price series.
```

### 8. Organization

```text
Self-initiated academic project
```

Use an organization's official name only if it formally sponsored or supervised the project. HCL Technologies is the guide's employer, not the project sponsor.

### 9. Methodology

```text
Research design: descriptive and causal-comparative, using secondary data.
Sampling: purposive sample of 20 metro routes, with a census of all departure dates up to four months ahead.
Data collection: automated collection from the Travelpayouts Data API, chosen after reviewing the robots.txt files and terms of service of travel and airline websites.
Data preparation: checks for missing values, stale observations, non-stop consistency and implausible fares; classification by booking window, weekday, time of day, carrier and holiday period.
Data analysis: weighted Time-Product Dummy price index; Kruskal-Wallis, Mann-Whitney U, Spearman and Wilcoxon signed-rank tests at a 5% significance level; OLS regression with route fixed effects and robust standard errors.
```

---

## Right column

### 10. Chapters (Add + table)

Click **Add +** once for each row and enter the chapter and description.

| S.No. | Chapter | Description |
|---|---|---|
| 1 | Introduction | Background, problem statement, objectives, research questions and scope. |
| 2 | Literature Review | CPI measurement, online price data, index methods and airline pricing. |
| 3 | Research Methodology | Design, sampling, data source and collection, preparation, hypotheses and statistical techniques. |
| 4 | System Design and Implementation | Architecture, modules, storage, index engine, dashboard, API and testing. |
| 5 | Data Analysis and Results | Index results, lead-time analysis, hypothesis tests and regression model. |
| 6 | Discussion, Recommendations and Implications | Interpretation, recommendations and implications for theory and practice. |
| 7 | Conclusion and Future Work | Conclusions, limitations and future work. |

### 11. References

```text
1. IMF, ILO, Eurostat, UNECE, OECD, & World Bank. (2020). Consumer price index manual: Concepts and methods. Washington, DC: International Monetary Fund.
2. Cavallo, A., & Rigobon, R. (2016). The Billion Prices Project: Using online prices for measurement and research. Journal of Economic Perspectives, 30(2), 151-178.
3. Diewert, W. E., & Fox, K. J. (2022). Substitution bias in multilateral methods for CPI construction. Journal of Business & Economic Statistics, 40(1), 355-369.
4. Eurostat. (2022). Guide on multilateral methods in the Harmonised Index of Consumer Prices. Luxembourg: Publications Office of the European Union.
5. Alderighi, M., Nicolini, M., & Piga, C. A. (2015). Combined effects of capacity and time on fares: Insights from the yield management of a low-cost airline. The Review of Economics and Statistics, 97(4), 900-915.
6. Borenstein, S., & Rose, N. L. (1994). Competition and price dispersion in the U.S. airline industry. Journal of Political Economy, 102(4), 653-683.
7. Ministry of Education's Innovation Cell. (2026). Smart India Hackathon 2026: Problem statements (ID 26056). Retrieved from https://www.sih.gov.in/sih2026PS
```

The complete APA reference list is in the report.

### 12. Name and designation of project guide

```text
Pushpak Gadge, Remote Desktop Engineer, HCL Technologies
```

### 13. Qualification and Years and Experience

```text
B.Tech in Information Technology, Periyar Maniammai University (2010-2014). 9 years of experience in IT support and infrastructure.
```

> **Check first:** the Amity guidelines require a guide who is a postgraduate with at least 10 years of work experience. These details (a B.Tech and 9 years) do not meet that rule as written. Confirm with the university before submitting.

Click **Save as Draft** once the text fields are filled.

### 14. File uploads

Each upload accepts **.pdf or .doc only, up to 4 MB**. Upload PDFs: the `.doc` copies are missing the images.

| Field | File | Size |
|---|---|---|
| Guide Resume Upload | The guide's résumé PDF | — |
| Project Report | `report/output/APIx_Project_Report.pdf` | 1.2 MB |
| Plagiarism Report | The plagiarism checker's result report, showing at least 85% originality | — |

For the plagiarism check, paste the text from `report/output/APIx_Project_Report.txt`, which matches the portal report. After you replace it with the rewritten text, rebuild and upload the new PDF.

This tab has no field for the **Extended Abstract** (`report/output/APIx_Extended_Abstract.pdf`). Keep it ready in case another stage of the portal asks for it.

### 15. Save & Continue to Viva

Click this only after all text fields are filled and all three files are uploaded. Once you continue, the viva questions open. Answers for the five viva questions are in [VIVA_ANSWERS.md](VIVA_ANSWERS.md).

### 16. Read-only fields

**Date of Submission**, **Evaluated Status**, **Evaluation Remarks** and **Date of Project Work Completion** are filled in by the portal. Leave them blank.

---

## Details for reference

| Item | Value |
|---|---|
| Student | Oja Venkata Deekshith |
| Enrollment number | A9922524001075(el) |
| Program | Bachelor of Computer Applications (BCA) |
| Date printed on the certificate and declaration | 18 December 2026 |
| Source code | https://github.com/venkatadeekshithoja/airfare-index |

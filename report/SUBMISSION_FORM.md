# APIx: Amity Online project submission form

Copy the text under each heading into the matching portal field.

## Project Title

A Real-Time Airfare Price Index for India Using Online Fare Data

(11 words; the guidelines allow up to 12.)

## Project Area (Specialization/Stream)

Data Analytics / Applied Statistics and Software Development

If the portal expects the official name of your BCA specialization rather than a project area, enter the name shown in your enrollment record.

## Abstract

India's Consumer Price Index records air fares through manual price collection, although most domestic tickets are now sold online at prices that change daily. This project, based on Smart India Hackathon 2026 problem statement 26056 from the Ministry of Statistics and Programme Implementation, builds a prototype Airfare Price Index (APIx) from online fare data. A Python system collects the lowest one-way economy fare for every departure date on 20 metro routes through the official Travelpayouts Data API, cleans the data, and computes daily, weekly and monthly indices with the Time-Product Dummy method. Six hypotheses about booking window, weekday, carrier, holiday period, time of day and daily volatility are tested with non-parametric tests and a regression model. Results are published through a dashboard and a JSON API.

## Why this topic has been chosen

Air fares in India change every day, but the official price index still relies on a few manually collected quotes. The problem was published by the government through the Smart India Hackathon, so it addresses a real need. It also combines my interests in programming and data analysis: it required building a data collector, applying index-number methods used by statistical offices, and testing hypotheses on real data that I collected myself.

## Project Objective

To build an automated, ethical system that collects domestic airfares, computes an Airfare Price Index suitable for official statistics, and tests which factors (booking window, day of week, carrier, holiday period and departure time) significantly affect fares.

## Scope of the Project

The project covers one-way economy fares on 20 directional routes between Delhi, Mumbai, Bengaluru, Kolkata, Hyderabad and Chennai, for departures up to four months ahead, collected on 17 and 18 December 2026 (2,642 quotes). It includes data collection, cleaning, index construction, hypothesis testing, a dashboard and an API. International flights, premium cabins, ancillary fees, non-metro routes and the 30-day back-test against DGCA data are outside the scope of this submission.

## Contribution of this Project

The project shows how a statistical office could produce an airfare index from online data in a compliant way, using an official API instead of scraping sites that prohibit it. It applies the Time-Product Dummy method to handle incomplete daily data, provides new evidence on dynamic pricing in Indian domestic aviation, and delivers a working, tested prototype (collector, index engine, dashboard and API) that can run daily to build a continuous series.

## Organization

Self-initiated academic project

Use the official organization name instead if the project was formally sponsored or supervised by an organization. HCL Technologies is listed as the guide's employer, not as the project sponsor.

## Methodology

Descriptive and causal-comparative research design using secondary data. Purposive sampling of 20 metro routes with a census of departure dates up to four months ahead. Data was collected automatically from the Travelpayouts Data API after a robots.txt and terms-of-service review of travel and airline websites. Data preparation covered missing values, staleness, non-stop consistency and plausibility checks, and classification by booking window, weekday, time band, carrier and holiday period. Analysis used the weighted Time-Product Dummy index, Kruskal-Wallis, Mann-Whitney U, Spearman and Wilcoxon signed-rank tests at α = 0.05, and an OLS regression with route fixed effects and robust standard errors.

## Chapters

Select **Add +** once per row.

| S.No. | Chapter | Description |
|---|---|---|
| 1 | Introduction | Background, problem statement, objectives, research questions and scope. |
| 2 | Literature Review | CPI measurement, online price data, index methods and airline pricing. |
| 3 | Research Methodology | Design, sampling, data source and collection, preparation, hypotheses and statistical techniques. |
| 4 | System Design and Implementation | Architecture, modules, storage, index engine, dashboard, API and testing. |
| 5 | Data Analysis and Results | Index results, lead-time analysis, hypothesis tests and regression model. |
| 6 | Discussion, Recommendations and Implications | Interpretation, recommendations and implications for theory and practice. |
| 7 | Conclusion and Future Work | Conclusions, limitations and future work. |

## References

1. IMF, ILO, Eurostat, UNECE, OECD, & World Bank. (2020). Consumer price index manual: Concepts and methods. Washington, DC: International Monetary Fund.
2. Cavallo, A., & Rigobon, R. (2016). The Billion Prices Project: Using online prices for measurement and research. Journal of Economic Perspectives, 30(2), 151–178.
3. Diewert, W. E., & Fox, K. J. (2022). Substitution bias in multilateral methods for CPI construction. Journal of Business & Economic Statistics, 40(1), 355–369.
4. Eurostat. (2022). Guide on multilateral methods in the Harmonised Index of Consumer Prices. Luxembourg: Publications Office of the European Union.
5. Alderighi, M., Nicolini, M., & Piga, C. A. (2015). Combined effects of capacity and time on fares: Insights from the yield management of a low-cost airline. The Review of Economics and Statistics, 97(4), 900–915.
6. Borenstein, S., & Rose, N. L. (1994). Competition and price dispersion in the U.S. airline industry. Journal of Political Economy, 102(4), 653–683.
7. Ministry of Education's Innovation Cell. (2026). Smart India Hackathon 2026: Problem statements (ID 26056). https://www.sih.gov.in/sih2026PS

The full reference list (APA 6th edition) is in the report.

## Name and designation of project guide

Pushpak Gadge, Remote Desktop Engineer, HCL Technologies

## Qualification and Years and Experience

B.Tech in Information Technology, Periyar Maniammai University (2010–2014). 9 years of experience in IT support and infrastructure.

**Check before submitting:** the Amity guidelines state that the project guide "must be Post Graduate with a minimum of 10 years of work experience." The details above (a B.Tech and 9 years) do not meet that rule as written. Confirm with the university whether this guide is acceptable, or choose a guide who meets the requirement.

## Upload checklist

The portal accepts `.pdf` and `.doc` only, with a maximum of **4 MB per file**; the guidelines also ask for a project document of no more than **2 MB**. Upload the PDFs.

| Portal field | File to use |
|---|---|
| Extended Abstract | [APIx_Extended_Abstract.pdf](output/APIx_Extended_Abstract.pdf) (0.6 MB, about 3,600 words with sections (a) to (f)) |
| Guide Resume Upload | The guide's original résumé PDF |
| Project Report | [APIx_Project_Report.pdf](output/APIx_Project_Report.pdf) (1.2 MB, 34,913 characters, under the 35,000-character limit used for the plagiarism check) |
| Plagiarism Report | The checker's actual result report showing at least 85% originality. The formatted project report is not a substitute for that result. |

The detailed version is `APIx_Project_Report_Full.pdf` (1.7 MB). The `.doc` copies are produced with macOS `textutil`, which keeps the text and tables but **drops the images**; use the PDFs, or open the `.docx` in Microsoft Word and save as `.doc` if a `.doc` is required. In the `.docx` files, right-click the table of contents and choose **Update Field** to fill in page numbers.

Enrollment number for the report: **A9922524001075(el)**.

The certificate and declaration have no signature lines and are dated **18 December 2026**; confirm whether the university needs signed copies. That date is not the portal's submission date.

For the plagiarism check, paste the text from `output/APIx_Project_Report.txt`, which matches the portal report.

The guidelines also ask for a word count of 15,000–30,000 words for the complete project work. The full report is about 8,100 words and the portal report about 5,500 words, so confirm the required length with the university before final submission.

Use **Save as Draft** while anything is missing, and **Save & Continue to Viva** only after reviewing every entry and uploading all required files.

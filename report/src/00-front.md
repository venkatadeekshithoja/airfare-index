::: {custom-style="Cover Text"}
A PROJECT REPORT
:::

::: {custom-style="Cover Text"}
on
:::

::: {custom-style="Cover Title"}
APIx
:::

::: {custom-style="Cover Subtitle"}
{{TITLE}}
:::

::: {custom-style="Cover Text"}
Submitted in partial fulfillment of the requirements for the award of the degree of
:::

::: {custom-style="Cover Bold"}
{{PROGRAM}}
:::

::: {custom-style="Cover Text"}
Submitted by
:::

::: {custom-style="Cover Bold"}
{{STUDENT}}
:::

::: {custom-style="Cover Text"}
Enrollment Number: {{ENROLLMENT}}
:::

::: {custom-style="Cover Text"}
Under the guidance of
:::

::: {custom-style="Cover Bold"}
{{GUIDE}}
:::

::: {custom-style="Cover Text"}
{{UNIVERSITY}}
:::

::: {custom-style="Cover Text"}
{{MONTH_YEAR}}
:::

# Certificate

This is to certify that the project report entitled **"{{TITLE}}"**, submitted by **{{STUDENT}}** (Enrollment Number: {{ENROLLMENT}}) to **{{UNIVERSITY}}** in partial fulfillment of the requirements for the award of the degree of **{{PROGRAM}}**, is a record of bona fide project work carried out under my guidance and supervision.

To the best of my knowledge, the work reported here has not been submitted, either in part or in full, to any other university or institution for the award of any degree or diploma.

&nbsp;

Signature: ______________________

Name and designation: {{GUIDE}}

Organization: {{ORG}}

Date: {{DATE}}

# Declaration

I, **{{STUDENT}}**, hereby declare that the project report entitled **"{{TITLE}}"** is a record of original project work that I carried out for the degree of **{{PROGRAM}}** at **{{UNIVERSITY}}**.

The software was designed, built and tested, and the data was collected and analyzed, as described in this report. Ideas, facts and figures taken from other sources are acknowledged in the list of references. Software development and writing tools, including AI-assisted tools, were used during this project, and this use is disclosed here in line with academic integrity guidelines.

This report has not been submitted to any other university or institution for the award of any degree or diploma.

&nbsp;

Signature: ______________________

Name: {{STUDENT}}

Enrollment Number: {{ENROLLMENT}}

Date: {{DATE}}

# Acknowledgement

I thank my project guide, {{GUIDE}}, for the direction and constructive feedback that shaped this work. I am grateful to the faculty and staff of {{UNIVERSITY}} for the academic framework that made this project possible<!-- full -->, and to the Ministry of Statistics and Programme Implementation for publishing the problem statement, Travelpayouts for free access to its fare data API, and the maintainers of the open-source Python libraries used in this work<!-- /full -->. Finally, I thank my family and friends for their encouragement.

{{STUDENT}}

# Abstract

India's Consumer Price Index (CPI) records air fares through manual price collection, although most domestic tickets are now sold online at prices that change daily. In response to Smart India Hackathon 2026 problem statement 26056 from the Ministry of Statistics and Programme Implementation, this project builds and evaluates a prototype Airfare Price Index (APIx) computed from online fare data.

A Python system collects the lowest one-way economy fare for every departure date over the next four months on 20 routes linking Delhi, Mumbai, Bengaluru, Kolkata, Hyderabad and Chennai, using the official Travelpayouts Data API after a compliance review ruled out scraping travel websites. Fares are cleaned, classified and combined into daily, weekly and monthly indices with the weighted Time-Product Dummy method, which handles routes that are not priced every day.

Two collection days in December 2026 yielded 2,642 quotes. In the latest 651 non-stop quotes, December departures cost 11.3% more than January departures, and fares within two weeks of departure are 5–17% higher than a month ahead. Booking window, carrier, departure time and the holiday period significantly affect fares; day of week does not. Fares for the same flight date changed in 98% of cases from one day to the next, without a systematic direction. The study shows that an index built from online data captures movements that manual collection misses, and delivers a working collector, index engine, dashboard and API.

**Keywords:** consumer price index, airfare, web data, dynamic pricing, time-product dummy, price index, India, hypothesis testing.

# References

::: references
Aizcorbe, A., Corrado, C., & Doms, M. (2003). *When do matched-model and hedonic techniques yield similar measures?* (Working Paper No. 2003-14). San Francisco, CA: Federal Reserve Bank of San Francisco.

Alderighi, M., Nicolini, M., & Piga, C. A. (2015). Combined effects of capacity and time on fares: Insights from the yield management of a low-cost airline. *The Review of Economics and Statistics, 97*(4), 900–915.

Borenstein, S., & Rose, N. L. (1994). Competition and price dispersion in the U.S. airline industry. *Journal of Political Economy, 102*(4), 653–683.

Cavallo, A. (2013). Online and official price indexes: Measuring Argentina's inflation. *Journal of Monetary Economics, 60*(2), 152–165.

Cavallo, A., & Rigobon, R. (2016). The Billion Prices Project: Using online prices for measurement and research. *Journal of Economic Perspectives, 30*(2), 151–178.

<!-- full -->de Haan, J., & Krsinich, F. (2014). Scanner data and the treatment of quality change in nonrevisable price indexes. *Journal of Business & Economic Statistics, 32*(3), 341–358.<!-- /full -->

Diewert, W. E., & Fox, K. J. (2022). Substitution bias in multilateral methods for CPI construction. *Journal of Business & Economic Statistics, 40*(1), 355–369.

Directorate General of Civil Aviation. (n.d.). *Domestic traffic data*. Retrieved December 17, 2026, from https://www.dgca.gov.in

Escobari, D. (2012). Dynamic pricing, advance sales and aggregate demand learning in airlines. *The Journal of Industrial Economics, 60*(4), 697–724.

Eurostat. (2022). *Guide on multilateral methods in the Harmonised Index of Consumer Prices*. Luxembourg: Publications Office of the European Union.

Gaggero, A. A., & Piga, C. A. (2011). Airline market power and intertemporal price dispersion. *The Journal of Industrial Economics, 59*(4), 552–577.

IMF, ILO, Eurostat, UNECE, OECD, & World Bank. (2020). *Consumer price index manual: Concepts and methods*. Washington, DC: International Monetary Fund.

Ivancic, L., Diewert, W. E., & Fox, K. J. (2011). Scanner data, time aggregation and the construction of price indexes. *Journal of Econometrics, 161*(1), 24–35.

Koster, M., Illyes, G., Zeller, H., & Sassman, L. (2022). *Robots Exclusion Protocol* (RFC 9309). Internet Engineering Task Force. Retrieved from https://www.rfc-editor.org/rfc/rfc9309

Kruskal, W. H., & Wallis, W. A. (1952). Use of ranks in one-criterion variance analysis. *Journal of the American Statistical Association, 47*(260), 583–621.

MacKinnon, J. G., & White, H. (1985). Some heteroskedasticity-consistent covariance matrix estimators with improved finite sample properties. *Journal of Econometrics, 29*(3), 305–325.

Mann, H. B., & Whitney, D. R. (1947). On a test of whether one of two random variables is stochastically larger than the other. *The Annals of Mathematical Statistics, 18*(1), 50–60.

<!-- full -->McKinney, W. (2010). Data structures for statistical computing in Python. In S. van der Walt & J. Millman (Eds.), *Proceedings of the 9th Python in Science Conference* (pp. 56–61).<!-- /full -->

Ministry of Education's Innovation Cell. (2026). *Smart India Hackathon 2026: Problem statements* (Problem statement ID 26056). Retrieved December 17, 2026, from https://www.sih.gov.in/sih2026PS

<!-- full -->Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical modeling with Python. In S. van der Walt & J. Millman (Eds.), *Proceedings of the 9th Python in Science Conference* (pp. 92–96).<!-- /full -->

Spearman, C. (1904). The proof and measurement of association between two things. *The American Journal of Psychology, 15*(1), 72–101.

Travelpayouts. (n.d.). *Aviasales Data API*. Retrieved December 17, 2026, from https://www.travelpayouts.com

<!-- full -->Virtanen, P., Gommers, R., Oliphant, T. E., Haberland, M., Reddy, T., Cournapeau, D., ... SciPy 1.0 Contributors. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*(3), 261–272.<!-- /full -->

Wilcoxon, F. (1945). Individual comparisons by ranking methods. *Biometrics Bulletin, 1*(6), 80–83.

<!-- full -->Williams, K. R. (2022). The welfare effects of dynamic pricing: Evidence from airline markets. *Econometrica, 90*(2), 831–858.<!-- /full -->
:::

<!-- full -->
# Appendix A: Data Dictionary

| Variable | Definition |
|---|---|
| `price` | Total one-way economy fare for one adult, in INR |
| `lead_days` | Departure date minus the date the fare was observed |
| `lead_window` | Booking window: T+1 (0–3 days), T+7 (4–10), T+15 (11–22), T+30 (23–37), T+45 (38–52), T+60 (53–75), T+90 (76–120) |
| `staleness_days` | Collection date minus observation date (kept if 0–7) |
| `dow` | Departure day of week |
| `time_band` | Early (00:00–08:00), Day (08:00–17:00), Evening (17:00–24:00) |
| `festive` | 1 if departure falls between 19 December 2026 and 4 January 2027 |
| `airline_name` | Carrier of the lowest fare |
| `distance_km` | Great-circle route distance |
| `fare_per_km` | Fare divided by distance |
| `log_price` | Natural log of the fare |
| `rel_log_price` | Log fare minus the mean log fare of the route (same collection day and sample) |

: Table A.1: Variables in the cleaned dataset

# Appendix B: Full Regression Output

```
{{FILE:regression_summary}}
```

# Appendix C: Reproducing the Results

```sh
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.txt
echo "TRAVELPAYOUTS_TOKEN=<token>" > .env
.venv/bin/python run.py collect      # collect today's fares
.venv/bin/python run.py build        # clean, index, test, render outputs
.venv/bin/python -m pytest           # run the unit tests
.venv/bin/uvicorn airfare.api:app    # start the JSON API
```

The source code, collected data and all outputs are available in the project repository: {{REPO_URL}}.
<!-- /full -->

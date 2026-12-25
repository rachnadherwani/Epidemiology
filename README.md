# Epidemiology

Infectious disease epidemiology projects in Python and NetLogo: analyzing NYC's current
respiratory virus surveillance data, investigating an outbreak, fitting a transmission
model to real data, and agent-based models of epidemics in New York
City and Philadelphia. Each folder has its own README with the question, data source,
methods, results and how to run it.

| Project | Language | What it covers |
|---|---|---|
| [NYC respiratory virus surveillance](nyc-respiratory-virus-surveillance/) | Python | COVID-19, influenza and RSV in NYC, 2023 to 2026, from the Health Department's weekly data: season comparisons, case rates by borough with Poisson CIs, data quality checks |
| [Oswego church supper outbreak](oswego-outbreak-investigation/) | Python | Epidemic curve, incubation period, food-specific attack rates and risk ratios to find the vehicle |
| [SIR model of a 1978 boarding school flu outbreak](sir-model-boarding-school-flu/) | Python | SIR model fitted by least squares, R0 with bootstrap CIs, herd immunity and immunity scenarios |
| [NYC borough commuting epidemic](netlogo-nyc-borough-commuting-epidemic/) | NetLogo | Agent-based SEIR model on 2020 Census borough populations, with commuting into Manhattan |
| [Philadelphia 1918 influenza](netlogo-philadelphia-1918-influenza/) | NetLogo | Agent-based model of the Liberty Loan parade and the timing of the city's closures |

## Figures

![NYC weekly ED visits for COVID-19, influenza and RSV](nyc-respiratory-virus-surveillance/figures/ed_visits_timeseries.png)

| Oswego outbreak | Boarding school flu |
|---|---|
| ![Epidemic curve](oswego-outbreak-investigation/figures/epi_curve.png) | ![SIR fit](sir-model-boarding-school-flu/figures/sir_fit.png) |
| ![Food-specific risk ratios](oswego-outbreak-investigation/figures/food_risk_ratios.png) | ![Prior immunity scenarios](sir-model-boarding-school-flu/figures/immunity_scenarios.png) |

## Running the projects

- **Python:** `pip install numpy pandas scipy matplotlib`, then run the script in each folder.
- **NetLogo:** install [NetLogo](https://ccl.northwestern.edu/netlogo/) 6.4 or later and open the `.nlogo` file.

Related: [Biostatistics Projects](https://github.com/rachnadherwani/Biostatistics-Projects)
(survival analysis and case-control analysis in R).

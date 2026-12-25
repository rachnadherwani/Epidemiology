# NYC Respiratory Virus Surveillance: COVID-19, Influenza and RSV, 2023 to 2026 (Python)

Analysis of the NYC Health Department's weekly respiratory illness surveillance data:
how COVID-19, influenza and RSV activity compares across seasons, where the current
season stands, and who is most affected this winter.

![Weekly ED visits for COVID-19, influenza and RSV](figures/ed_visits_timeseries.png)

## Questions

1. How do the timing and size of COVID-19, influenza and RSV activity compare across the
   2023-24, 2024-25 and 2025-26 respiratory seasons?
2. Where does the current 2026-27 season stand compared with the same week in earlier
   seasons?
3. How many laboratory-reported cases did each season bring, and how do case rates
   differ by borough and age group this season?

## Data

Weekly surveillance data published by the New York City Department of Health and Mental
Hygiene (DOHMH). The files in [`data/`](data/) are copies downloaded on 25 December 2026,
covering weeks ending 9 September 2023 to 19 December 2026.

| File | What it holds |
|---|---|
| [`historical_ED_data.csv`](data/historical_ED_data.csv) | Share of emergency department (ED) visits and ED hospitalizations for each virus, citywide and by borough, Sep 2023 to Sep 2026 |
| [`emergencyDeptData.csv`](data/emergencyDeptData.csv) | The same measures for the current season, plus age groups and neighborhoods |
| [`caseData.csv`](data/caseData.csv) | Weekly laboratory-reported cases: citywide since Sep 2024, and by borough, age group, race and ethnicity and influenza subtype for the current season |

> New York City Department of Health and Mental Hygiene. *NYC Respiratory Illness Data.*
> https://github.com/nychealth/respiratory-illness-data (accessed 25 December 2026).
> Visualized on the Health Department's
> [Respiratory Illness Data page](https://www.nyc.gov/assets/doh/respiratory-illness-data/index.html#/).
>
> Borough denominators: 2020 Census populations, NYC Department of City Planning.

ED measures come from syndromic surveillance of all 52 NYC emergency departments, using
ICD-10 codes (COVID-19: U07.1, J12.82; influenza: J09-J11; RSV: B97.4, J12.1, J20.5,
J21.0). Weeks end on Saturday, and seasons run from early September to late August, as
DOHMH presents them.

## Methods

- Combined the historical and current ED files into one weekly series per virus
  (three weeks in September 2026 are not in either file and are left as gaps)
- For each complete season: peak week, peak share of ED visits, mean weekly share, and
  the number of weeks at or above half the peak (a simple measure of season length)
- Aligned seasons by week since early September to compare the current season with the
  same week in earlier seasons
- Laboratory-reported case rates per 100,000 by borough for the current season, with
  exact Poisson 95% confidence intervals, and rate ratios for each borough against the
  rest of the city with log-scale Wald intervals
- Data checks before analysis: borough counts must add up to the citywide total for the
  same weeks

## Key results

**Season comparison** (share of all ED visits, from
[`output/season_summary.csv`](output/season_summary.csv)):

| Season | Influenza peak | COVID-19 peak | RSV peak |
|---|---|---|---|
| 2023-24 | 4.66% (week ending 30 Dec) | 2.70% (30 Dec) | 0.54% (2 Dec) |
| 2024-25 | 6.39% (25 Jan) | 0.85% (22 Mar) | 0.56% (7 Dec) |
| 2025-26 | **8.86%** (20 Dec) | 0.63% (6 Sep) | 0.39% (21 Feb) |

- Influenza was the largest driver of respiratory ED visits in every season, and each
  winter's flu peak was higher than the last. The 2025-26 peak was the highest and the
  sharpest: it stayed at or above half its peak for only 4 weeks, against 8 to 9 weeks
  in the two earlier seasons.
- COVID-19 winter waves shrank after 2023-24. In 2025-26 the highest COVID-19 week was at
  the very start of the season, the tail of a summer wave, rather than in winter.
- RSV peaked in early December in 2023-24 and 2024-25, before influenza, but came late in
  2025-26 (21 February), with a lower and longer season (17 weeks at half its peak or more).
- Laboratory-reported influenza cases fell from 223,373 in 2024-25 to 186,030 in 2025-26,
  even though the ED peak was higher, so the two measures do not always move together.

![Current season against earlier seasons](figures/season_overlay.png)

**The current season** (week ending 19 December 2026):

- Influenza rose earlier than in any of the last three seasons. It passed 1% of ED visits
  in the week ending 31 October, three to six weeks earlier than before (22 November 2025,
  2 December 2023, 14 December 2024), reached 3.69% in the week ending 28 November, and
  was at 2.68% in the latest week. That is close to
  2023-24 (2.85%) and 2024-25 (2.23%) at the same week, and far below 2025-26 (8.86%).
- Among influenza A viruses that were subtyped, 99% were H1 (13,990 of 14,074). Most
  influenza A cases (76% of all flu cases) were not subtyped.
- COVID-19 (0.49% of ED visits) is above the same week in 2024-25 and 2025-26 but well
  below 2023-24. RSV (0.27%) is still rising.

**Who is affected this season** (laboratory-reported cases, weeks ending 3 October to 19 December 2026):

| Borough | Influenza per 100,000 | RR vs rest of city | COVID-19 per 100,000 | RR vs rest of city |
|---|---|---|---|---|
| Bronx | 930 (914 to 946) | **1.18** (1.16 to 1.20) | 279 (271 to 288) | **1.21** (1.17 to 1.25) |
| Brooklyn | 829 (818 to 840) | 1.03 (1.02 to 1.05) | 211 (206 to 216) | 0.84 (0.81 to 0.86) |
| Manhattan | 697 (684 to 709) | 0.83 (0.81 to 0.85) | 250 (242 to 257) | 1.06 (1.02 to 1.09) |
| Queens | 804 (792 to 815) | 0.99 (0.97 to 1.00) | 231 (225 to 237) | 0.96 (0.93 to 0.99) |
| Staten Island | 788 (763 to 813) | 0.97 (0.94 to 1.00) | 273 (259 to 288) | 1.15 (1.09 to 1.22) |

- The Bronx had the highest reported rates of both influenza and COVID-19.
- RSV cases were concentrated in young children: 69% were under 5. COVID-19 cases skewed
  older (26% aged 65+), and influenza was spread across ages, with 29% aged 5 to 17
  ([`output/cases_by_age.csv`](output/cases_by_age.csv)).

![Case rates by borough](figures/case_rates_by_borough.png)

![Age distribution of cases](figures/cases_by_age.png)

## Data quality finding

In the published file, the RSV-by-borough counts are identical to the influenza-by-borough
counts, and they add up to 71,408 cases against a citywide RSV total of 8,014 for the same
weeks. This looks like a publishing error, so RSV is left out of the borough analysis.
The script runs this check every time and prints the result.

## Limitations

- Laboratory-reported cases depend on who gets tested and where. Home tests are not
  reported, and testing access differs across boroughs, so borough differences in case
  rates may partly reflect testing rather than infection.
- Borough rates use 2020 Census populations and are not age-adjusted. Boroughs with
  more children or older adults would be expected to show more RSV or COVID-19 cases.
- The age distribution shows each group's share of cases, not rates. Children under 5 are
  a small part of the population, so their share of RSV cases understates how much higher
  their risk is.
- ED measures are percentages of all ED visits, so they also move when visits for other
  reasons rise or fall.
- Recent weeks are provisional and may be revised as DOHMH receives late reports.

## How to run

```bash
pip install -r requirements.txt
python analysis.py
```

Prints the results (saved in [`output/console_output.txt`](output/console_output.txt)),
writes CSV tables to `output/` and figures to `figures/`. To update with the latest week,
replace the three files in `data/` with new copies from the DOHMH repository and rerun.

## Skills shown

Public health surveillance analysis, working with real and messy government data,
seasonal comparisons, rates with exact Poisson confidence intervals, rate ratios, data
quality checks, and `pandas` and `matplotlib` in Python.

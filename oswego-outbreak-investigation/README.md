# Oswego Church Supper Outbreak Investigation (Python)

A step-by-step foodborne outbreak investigation: attack rates, an epidemic curve,
the incubation period, and food-specific risk ratios to identify the vehicle.

![Food-specific risk ratios](figures/food_risk_ratios.png)

## Question

After a church supper in Oswego, New York, on 18 April 1940, many attendees developed
acute gastrointestinal illness. Which food most likely caused the outbreak?

## Data

[`data/oswego.csv`](data/oswego.csv): 75 interviewed attendees, with age, sex, meal time,
illness, onset date and time, and which of 14 foods each person ate. Exported from the
R package **epitools**, which reproduces the classic CDC teaching case.

> Centers for Disease Control and Prevention. *Oswego: An Outbreak of Gastrointestinal
> Illness Following a Church Supper.* CDC Epidemiology Program Office case study.
>
> Aragon TJ. *epitools: Epidemiology Tools.* R package, `oswego` dataset.

## Methods

- Overall and group-specific (sex, age) attack rates
- Epidemic curve by hour of onset
- Incubation period from reported meal time to onset
- For each food: attack rates in those who ate and did not eat it, risk ratio with a 95%
  Wald confidence interval on the log scale (Haldane correction for zero cells), Fisher's
  exact test, and the share of cases who ate it

## Key results

- 46 of 75 attendees fell ill: overall attack rate **61%**.
- Onsets cluster between about 9 PM on 18 April and 3 AM on 19 April, a **point-source**
  pattern. The median incubation period was **4 hours** (range 3 to 7 hours, n = 22 with a
  known meal time), which fits a preformed toxin such as *Staphylococcus aureus*
  enterotoxin.

![Incubation period](figures/incubation.png)

- One case fell ill at 3 PM on 18 April after a reported 11 AM meal, before the evening
  supper; this is flagged rather than dropped.
- **Vanilla ice cream** stands out:

| Food | Attack rate, ate | Attack rate, did not eat | RR (95% CI) | Fisher p |
|---|---|---|---|---|
| Vanilla ice cream | 43/54 (80%) | 3/21 (14%) | **5.6 (1.9 to 16.0)** | < 0.001 |
| Cakes | 27/40 (68%) | 19/35 (54%) | 1.2 (0.9 to 1.8) | 0.34 |
| Chocolate ice cream | 25/47 (53%) | 21/28 (75%) | 0.7 (0.5 to 1.0) | 0.09 |

  43 of the 46 cases (93%) ate vanilla ice cream. No other food had a risk ratio whose
  confidence interval excluded 1. The full table is in
  [`output/food_attack_rates.csv`](output/food_attack_rates.csv).

![Epidemic curve](figures/epi_curve.png)

## How to run

```bash
pip install -r requirements.txt
python analysis.py
```

The script prints the tables shown above (saved in `output/console_output.txt`), writes
`output/food_attack_rates.csv`, and saves the figures to `figures/`.

## Skills shown

Outbreak investigation steps, attack rates, risk ratios and confidence intervals, exact
tests, epidemic curves, `pandas` data cleaning (dates and times), and `matplotlib` graphics.

# SIR Model of a 1978 Boarding School Influenza Outbreak (Python)

Fitting a compartmental (SIR) transmission model to real outbreak data with `scipy`:
parameter estimation, bootstrap uncertainty, R0, herd immunity and a model check.

![SIR fit](figures/sir_fit.png)

## Question

In January 1978, influenza A/H1N1 spread through a boarding school of 763 boys in
northern England. How transmissible was it (R0), how long were boys infectious, and how
much would prior immunity have reduced the outbreak?

## Data

[`data/boarding_school_flu_1978.csv`](data/boarding_school_flu_1978.csv): number of boys
confined to bed each day from 22 January to 4 February 1978 (14 days). 512 of the 763
boys were reported ill.

> Anonymous. Influenza in a boarding school. *British Medical Journal.* 1978;1(6112):587.
>
> The original report gives the counts only as a graph; the digitised series used here
> matches the one distributed in the R package **outbreaks**
> (`influenza_england_1978_school`), which cites De Vries G, et al. *A Course in
> Mathematical Biology.* SIAM; 2006.

## Methods

- SIR ordinary differential equations solved with `scipy.integrate.solve_ivp`
- Transmission rate (beta), recovery rate (gamma) and initial infected (I0) estimated by
  nonlinear least squares (`scipy.optimize.least_squares`), on the log scale so they stay
  positive, treating boys in bed as the infected compartment
- 500-replicate parametric bootstrap (Poisson noise around the fitted curve) for 95% CIs
- R0 = beta / gamma, herd immunity threshold 1 - 1/R0, and final size from the
  final-size equation z = s0 (1 - e^(-R0 z))
- Scenario analysis: predicted outbreak size if 0 to 90% of boys were immune beforehand
- Model check: refit with the initial susceptible fraction free, compared by AIC

## Key results

| Parameter | Estimate (95% bootstrap CI) |
|---|---|
| R0 | **3.93 (3.66 to 4.31)** |
| Mean infectious period (1/gamma) | 2.2 days (2.1 to 2.3) |
| beta | 1.79 per day (1.66 to 1.94) |
| Herd immunity threshold | about 75% |

- The model reproduces the rise and peak closely (RMSE 16 boys; observed peak 298 on day 6).

![SIR compartments over time](figures/sir_compartments.png)

![Bootstrap distribution of R0](figures/r0_bootstrap.png)

- **Prior immunity:** with 30% of boys immune, the model predicts about 490 ill instead of
  about 750; at 80% or more, no outbreak takes off
  ([`output/immunity_scenarios.csv`](output/immunity_scenarios.csv)).

![Prior immunity scenarios](figures/immunity_scenarios.png)

## Model check and limitations

The fitted SIR curve implies about 98% of boys were infected, but only 512 (67%) were
reported ill. Letting the starting susceptible fraction vary did not help (estimate
about 1.0; AIC 85.7 vs 83.7), so pre-existing immunity does not explain the gap. More
likely reasons:

- "Confined to bed" is not the same as "infectious": mild infections that never reached
  bed are missed, and bed rest is not the infectious period.
- The SIR model assumes an exponentially distributed infectious period, which gives a
  longer tail than the data show after day 11. An SEIR model or gamma-distributed stages
  would be natural next steps.
- The bootstrap only reflects counting noise around this model, so the CIs are narrower
  than the true uncertainty, which also includes model misspecification.

## How to run

```bash
pip install -r requirements.txt
python sir_fit.py
```

Prints the estimates (saved in `output/console_output.txt`), writes CSVs to `output/`
and figures to `figures/`. The bootstrap takes about a minute.

## Skills shown

Mathematical modeling of infectious disease, ODEs, nonlinear optimization, bootstrap
inference, model comparison, and honest reporting of model limitations in Python.

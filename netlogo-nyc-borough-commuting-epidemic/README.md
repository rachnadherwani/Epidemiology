# NYC Borough Commuting Epidemic (NetLogo)

An agent-based SEIR model of a respiratory infection spreading across New York City's
five boroughs, built in NetLogo. Agents are placed by 2020 Census borough populations,
and a share of outer-borough residents commute into Manhattan each day.

## Question

How does daily commuting into a dense business district shape which boroughs are hit
hardest, how fast an outbreak spreads, and whether it takes off at all?

## Data

Borough populations from the U.S. Census Bureau's 2020 Decennial Census, as published by
the NYC Department of City Planning:

| Borough | 2020 population | Agents (1 agent = 2,000 people) |
|---|---|---|
| Bronx | 1,472,654 | 736 |
| Brooklyn | 2,736,074 | 1,368 |
| Manhattan | 1,694,251 | 847 |
| Queens | 2,405,464 | 1,203 |
| Staten Island | 495,747 | 248 |
| **New York City** | **8,804,190** | **4,402** |

## How the model works

- Each tick is one day with two contact periods: daytime at a work location, night at home.
- `commute-percent` of outer-borough residents work in Manhattan; everyone else works in
  their home borough. Manhattan is drawn smallest, so it is the most crowded borough, and
  Staten Island the least, as in reality.
- Infectious agents infect susceptible agents within `contact-radius` with probability
  `transmission-prob`; latent and infectious periods are set in days.
- Interventions to explore: staying home when sick (`isolate-when-sick?`) and prior
  immunity (`percent-immune`).
- Plots show citywide S, E, I and R (scaled to people) and the share of each borough's
  residents infected so far.

## Experiments included (BehaviorSpace)

- **commuting-sweep:** commuting at 0, 10, 25 and 40%, 10 runs each; records each
  borough's attack rate, the peak day and the peak number infectious.
- **isolation-and-immunity:** staying home when sick on or off, crossed with 0, 20 and 40%
  prior immunity.

In a single run of a Python prototype of the same rules ([`prototype/`](prototype/), used to choose the default
settings), the default run infected about 55% of the city, with almost all of Manhattan infected and about 26%
of Staten Island; with commuting set to 0%, an outbreak seeded in Queens died out.

## How to run

1. Install [NetLogo](https://ccl.northwestern.edu/netlogo/) 6.4 or later (free).
2. Open `nyc_borough_commuting_epidemic.nlogo`, press **setup**, then **go**.
3. For the experiments: Tools > BehaviorSpace, pick an experiment, and run it. Or headless:

```bash
NetLogo_Console --headless \
  --model nyc_borough_commuting_epidemic.nlogo \
  --experiment commuting-sweep \
  --table commuting-sweep.csv
```

The **Info** tab inside the model explains every setting, things to try and the model's limits.

## Assumptions and limitations

Borough populations are real. The map, commuting share and disease parameters are
illustrative assumptions, not estimates fitted to data. Contact is purely spatial (no
households, schools or transit), and the model is stochastic, so compare repeated runs.

## Skills shown

Agent-based modeling, SEIR dynamics, using census data to set up a synthetic population,
intervention experiments with BehaviorSpace, and clear documentation of assumptions.

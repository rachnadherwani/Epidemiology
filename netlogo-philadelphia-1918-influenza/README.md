# Philadelphia 1918: Parade, Closures and Pandemic Influenza (NetLogo)

An agent-based SEIRD model of the 1918 influenza pandemic in Philadelphia, built in
NetLogo, to explore how the 28 September Liberty Loan parade and the timing of the city's
closures shaped the epidemic.

## Background

Philadelphia reported its first civilian influenza cases on 17 September 1918, went ahead
with a city-wide Liberty Loan parade on 28 September that drew more than 200,000 people,
and closed schools, churches, bars and theaters and banned public gatherings on
3 October. Its peak weekly excess pneumonia and influenza death rate reached 257 per
100,000, about eight times St. Louis's peak of 31 per 100,000 while St. Louis had its
measures in place (Hatchett, Mecher and Lipsitch, 2007).

## Question

How much would cancelling the parade, or closing earlier, have changed the size, peak and
death toll of the epidemic?

## How the model works

- Day 0 is 17 September 1918; a monitor shows the calendar date.
- 1,823,779 people (1920 Census) are represented by about 3,650 agents (1 agent = 500 people).
- Each day, agents travel to a random spot near home and can infect others within
  `contact-radius`.
- **Parade** (default day 11 = 28 September): 11% of people (about 200,000) crowd onto
  Broad Street near City Hall, where transmission between parade-goers is boosted.
- **Closures** (default day 16 = 3 October, for 30 days): shorter trips and less
  transmission per contact.
- Exposed, infectious, recovered and died states; deaths are reported per 100,000 so they
  can be compared with the historical 719 per 100,000 cumulative excess death rate.

## Experiments included (BehaviorSpace)

- **parade-and-closure-timing:** parade on or off, crossed with closures starting on day 5,
  11, 16 or 25 (20 runs each); records the share infected, deaths per 100,000, the peak day
  and the peak number infectious.
- **closure-length:** closures lasting 15, 30, 60 or 90 days, to see when lifting them
  leads to a rebound.

In single runs of a simplified Python prototype ([`prototype/`](prototype/), used to choose the default settings),
closing on day 5 stopped the epidemic early, while closing on day 16 lowered the peak but
dragged the epidemic out to more than five months. The defaults sit close to the epidemic
threshold, so single runs vary; use the repeated BehaviorSpace runs for conclusions.

## How to run

1. Install [NetLogo](https://ccl.northwestern.edu/netlogo/) 6.4 or later (free).
2. Open `philadelphia_1918_influenza.nlogo`, press **setup**, then **go**.
3. Turn off `parade?` or move `closure-day` and compare. For the experiments: Tools >
   BehaviorSpace, or headless:

```bash
NetLogo_Console --headless \
  --model philadelphia_1918_influenza.nlogo \
  --experiment parade-and-closure-timing \
  --table parade-and-closure-timing.csv
```

The **Info** tab inside the model explains every setting, things to try and the model's limits.

## Sources

- Hatchett RJ, Mecher CE, Lipsitch M. Public health interventions and epidemic intensity
  during the 1918 influenza pandemic. *Proc Natl Acad Sci USA.* 2007;104(18):7582-7587.
  doi:10.1073/pnas.0610941104
- U.S. Census Bureau. Fourteenth Census of the United States, 1920 (Philadelphia: 1,823,779).
- Parade attendance of more than 200,000: contemporary accounts summarized in the
  Wikipedia article "Philadelphia Liberty Loans Parade".

## Assumptions and limitations

The dates, population and parade size are historical. The disease parameters, crowd
multiplier, closure effect and closure length are illustrative assumptions chosen to give
a plausible epidemic, not values fitted to Philadelphia's death records. The city is a
uniform grid with no neighborhoods, households, ages or hospitals.

## Skills shown

Agent-based modeling, historical epidemiology, nonpharmaceutical interventions,
scenario analysis with BehaviorSpace, and transparent reporting of assumptions.

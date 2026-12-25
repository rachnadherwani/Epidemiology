;; =====================================================================
;; Philadelphia 1918: Parade, Closures and Pandemic Influenza (SEIRD, agent-based)
;;
;; Philadelphia reported its first civilian influenza cases on 17 September
;; 1918, held a city-wide Liberty Loan parade on 28 September, and closed
;; schools, churches and theaters and banned public gatherings on 3 October
;; (Hatchett, Mecher & Lipsitch, PNAS 2007). This model asks how the timing of
;; that parade and of the closures changes the size and peak of the epidemic.
;;
;; Day 0 of the model is 17 September 1918.
;; Population: 1,823,779 (U.S. Census 1920), represented by scaled agents.
;; =====================================================================

globals [
  city-population      ; real population represented by the model
  deaths               ; number of agents who have died
  peak-infectious      ; highest number of infectious people seen so far
  peak-day             ; day (tick) of that peak
  closures-on?         ; true while closures are in force
]

turtles-own [
  home-patch           ; patch where the agent lives
  state                ; "S", "E", "I", "R" (recovered) or "D" (died)
  was-infected?        ; true once the agent has been infected during this run
  at-parade?           ; true on parade day for agents who attend
]

;; ---------------------------------------------------------------------
;; Setup
;; ---------------------------------------------------------------------
to setup
  clear-all
  set city-population 1823779
  set deaths 0
  set closures-on? false
  draw-city
  set-default-shape turtles "circle"
  create-turtles round (city-population / people-per-agent) [
    set home-patch one-of patches
    set state "S"
    set was-infected? false
    set at-parade? false
    set size 0.5
    move-to home-patch
    recolor
  ]
  ask n-of initial-infected turtles [
    set state "I"
    set was-infected? true
    recolor
  ]
  set peak-infectious 0
  set peak-day 0
  reset-ticks
end

;; A plain city grid. Broad Street runs north-south (pxcor 0) and Market
;; Street east-west (pycor 0); they meet at City Hall.
to draw-city
  ask patches [
    set pcolor gray - 4
    if pxcor = 0 [ set pcolor gray - 2 ]
    if pycor = 0 [ set pcolor gray - 2 ]
  ]
  ask patch 0 0 [ set pcolor yellow - 2 ]
  ask patch 1 (max-pycor - 1) [ set plabel "Broad St" set plabel-color white ]
  ask patch (max-pxcor - 1) 1 [ set plabel "Market St" set plabel-color white ]
end

;; ---------------------------------------------------------------------
;; Main loop: one tick = one day
;; ---------------------------------------------------------------------
to go
  if not any? turtles with [state = "E" or state = "I"] [ stop ]

  set closures-on? closures? and ticks >= closure-day and ticks < closure-day + closure-length

  ;; Daily movement: away from home, then back at night
  ask turtles with [state != "D"] [
    set at-parade? false
    move-to home-patch
    ifelse ticks = parade-day and parade?
      [ if random-float 100 < parade-attendance-percent [ go-to-parade ] ]
      [ wander ]
  ]

  transmit
  progress-disease
  ask turtles [ recolor ]

  let n-infectious people-in-state "I"
  if n-infectious > peak-infectious [
    set peak-infectious n-infectious
    set peak-day ticks
  ]
  tick
end

;; Daily trip: a random spot within daily-travel patches of home.
;; Closures shorten trips by closure-effect percent.
to wander
  let reach daily-travel
  if closures-on? [ set reach reach * (1 - closure-effect / 100) ]
  rt random 360
  fd random-float reach
end

;; Parade-goers crowd onto Broad Street near City Hall for the day
to go-to-parade
  set at-parade? true
  setxy (random-float 3 - 1.5) (random-float 21 - 10.5)
end

;; Each infectious agent may infect each susceptible agent within contact-radius.
;; Closures cut the chance per contact; crowding at the parade raises it.
to transmit
  let p transmission-prob
  if closures-on? [ set p p * (1 - closure-effect / 100) ]
  ask turtles with [state = "I"] [
    let source-at-parade? at-parade?
    ask other turtles in-radius contact-radius with [state = "S"] [
      let p-contact p
      if source-at-parade? and at-parade? [ set p-contact min (list 1 (p * crowd-multiplier)) ]
      if random-float 1 < p-contact [
        set state "E"
        set was-infected? true
      ]
    ]
  ]
end

;; E -> I with daily probability 1 / latent-days.
;; I ends with daily probability 1 / infectious-days, in death with probability
;; case-fatality-percent, otherwise recovery.
to progress-disease
  ask turtles with [state = "I"] [
    if random-float 1 < 1 / infectious-days [
      ifelse random-float 100 < case-fatality-percent
        [ set state "D" set deaths deaths + 1 hide-turtle ]
        [ set state "R" ]
    ]
  ]
  ask turtles with [state = "E"] [
    if random-float 1 < 1 / latent-days [ set state "I" ]
  ]
end

to recolor
  if state = "S" [ set color white ]
  if state = "E" [ set color orange ]
  if state = "I" [ set color red ]
  if state = "R" [ set color lime ]
end

;; ---------------------------------------------------------------------
;; Reporters
;; ---------------------------------------------------------------------
to-report people-in-state [s]
  report (count turtles with [state = s]) * people-per-agent
end

to-report attack-rate
  report 100 * (count turtles with [was-infected?]) / (count turtles)
end

;; Deaths per 100,000 population, comparable with the excess death rates
;; reported by Hatchett et al. (2007)
to-report deaths-per-100k
  report 100000 * deaths / (count turtles)
end

;; Calendar date for a model day (day 0 = 17 September 1918)
to-report date-of [day]
  let months ["Sep" "Oct" "Nov" "Dec" "Jan" "Feb" "Mar"]
  let lengths [30 31 30 31 31 28 31]
  let d day + 17
  let m 0
  while [m < length lengths and d > item m lengths] [
    set d d - item m lengths
    set m m + 1
  ]
  if m >= length months [ report (word "day " day) ]
  report (word d " " item m months)
end

to-report today
  report date-of ticks
end
@#$#@#$#@
GRAPHICS-WINDOW
225
10
691
476
-1
-1
9.0
1
12
1
1
1
0
0
0
1
-25
25
-25
25
1
1
1
days
30.0

BUTTON
10
10
105
45
setup
setup
NIL
1
T
OBSERVER
NIL
NIL
NIL
NIL
1

BUTTON
115
10
210
45
go
go
T
1
T
OBSERVER
NIL
NIL
NIL
NIL
0

SLIDER
10
55
210
88
people-per-agent
people-per-agent
250
2000
500.0
250
1
NIL
HORIZONTAL

SLIDER
10
93
210
126
initial-infected
initial-infected
1
100
20.0
1
1
NIL
HORIZONTAL

SLIDER
10
131
210
164
transmission-prob
transmission-prob
0
0.4
0.15
0.01
1
NIL
HORIZONTAL

SLIDER
10
169
210
202
contact-radius
contact-radius
0.5
2
1.0
0.1
1
NIL
HORIZONTAL

SLIDER
10
207
210
240
daily-travel
daily-travel
0
15
6.0
1
1
NIL
HORIZONTAL

SLIDER
10
245
210
278
latent-days
latent-days
1
5
1.5
0.5
1
NIL
HORIZONTAL

SLIDER
10
283
210
316
infectious-days
infectious-days
1
7
3.0
0.5
1
NIL
HORIZONTAL

SLIDER
10
321
210
354
case-fatality-percent
case-fatality-percent
0
5
1.5
0.1
1
"%"
HORIZONTAL

SWITCH
10
362
210
395
parade?
parade?
0
1
-1000

SLIDER
10
400
210
433
parade-day
parade-day
0
40
11.0
1
1
NIL
HORIZONTAL

SLIDER
10
438
210
471
parade-attendance-percent
parade-attendance-percent
0
30
11.0
1
1
"%"
HORIZONTAL

SLIDER
10
476
210
509
crowd-multiplier
crowd-multiplier
1
5
3.0
0.5
1
NIL
HORIZONTAL

SWITCH
10
517
210
550
closures?
closures?
0
1
-1000

SLIDER
10
555
210
588
closure-day
closure-day
0
60
16.0
1
1
NIL
HORIZONTAL

SLIDER
10
593
210
626
closure-length
closure-length
0
120
30.0
5
1
NIL
HORIZONTAL

SLIDER
10
631
210
664
closure-effect
closure-effect
0
90
50.0
5
1
"%"
HORIZONTAL

MONITOR
700
10
820
55
date
today
0
1
11

MONITOR
825
10
975
55
closures in force
closures-on?
0
1
11

MONITOR
980
10
1100
55
peak date
date-of peak-day
0
1
11

PLOT
700
65
1100
270
SEIRD (people)
day since 17 Sep 1918
people
0.0
10.0
0.0
100.0
true
true
"" ""
PENS
"susceptible" 1.0 0 -7500403 true "" "plot people-in-state \"S\""
"exposed" 1.0 0 -955883 true "" "plot people-in-state \"E\""
"infectious" 1.0 0 -2674135 true "" "plot people-in-state \"I\""
"recovered" 1.0 0 -10899396 true "" "plot people-in-state \"R\""
"died" 1.0 0 -16777216 true "" "plot people-in-state \"D\""

PLOT
700
280
1100
470
Infectious people
day since 17 Sep 1918
people
0.0
10.0
0.0
100.0
true
true
"" ""
PENS
"infectious" 1.0 0 -2674135 true "" "plot people-in-state \"I\""

MONITOR
700
480
860
525
deaths per 100,000
deaths-per-100k
0
1
11

MONITOR
865
480
1100
525
share infected (%)
attack-rate
1
1
11

MONITOR
700
530
900
575
peak infectious people
peak-infectious
0
1
11

MONITOR
905
530
1100
575
agents
count turtles
0
1
11

TEXTBOX
700
585
1100
640
Dots: white susceptible, orange exposed, red infectious, green recovered. Agents who die disappear. Lighter lines are Broad and Market Streets; yellow is City Hall.
11
0.0
1
@#$#@#$#@
## WHAT IS IT?

An agent-based SEIRD model of the 1918 influenza pandemic in Philadelphia. Philadelphia reported its first civilian cases on 17 September 1918, went ahead with a Liberty Loan parade on 28 September that drew more than 200,000 people, and closed schools, churches, bars and theaters and banned public gatherings on 3 October. It became one of the hardest-hit US cities.

The question it explores: **how much did the parade and the timing of the closures matter?** You can cancel the parade, move the closures earlier or later, and compare outcomes.

## HOW IT WORKS

* Day 0 is 17 September 1918. One tick is one day. The **date** monitor shows the calendar date.
* Each agent represents `people-per-agent` Philadelphians (500 by default, about 3,650 agents for the 1920 Census population of 1,823,779).
* Each day an agent leaves home for a random spot within `daily-travel` patches, where it can infect or be infected by others within `contact-radius`, with probability `transmission-prob` per contact.
* **Parade:** on `parade-day` (default day 11, 28 September), `parade-attendance-percent` of people (default 11%, about 200,000) crowd onto Broad Street near City Hall instead. Contacts between two parade-goers are `crowd-multiplier` times as likely to transmit.
* **Closures:** from `closure-day` (default day 16, 3 October) for `closure-length` days, trips are shorter and each contact is less likely to transmit, both by `closure-effect` percent.
* Exposed agents become infectious with daily probability 1 / `latent-days`. Infectious agents leave that state with daily probability 1 / `infectious-days`, dying with probability `case-fatality-percent`.

## HOW TO USE IT

1. Keep the historical defaults, press **setup**, then **go**.
2. Note the deaths per 100,000, the peak date and the share infected.
3. Turn `parade?` off, or move `closure-day` earlier (for example to day 5), and run again.

## THINGS TO NOTICE

* The defaults put the model close to its epidemic threshold, so single runs vary a lot. Use the BehaviorSpace experiments, which repeat each setting 20 times.
* Early closures can stop the epidemic; closures that start after spread is well under way mostly flatten the peak.
* When closures are lifted while many people are still susceptible, infections can climb again.

## THINGS TO TRY

* **parade-and-closure-timing** (Tools > BehaviorSpace): parade on or off, with closures on day 5, 11, 16 or 25.
* **closure-length**: how long do closures need to last to prevent a rebound?
* Compare `deaths-per-100k` with Philadelphia's cumulative excess pneumonia and influenza death rate of 719 per 100,000 (Hatchett et al., 2007).

## ASSUMPTIONS AND LIMITATIONS

* The dates and the population are historical; the disease parameters, crowd multiplier, closure effect and closure length are illustrative assumptions chosen to give a plausible epidemic, not estimates.
* The city is a uniform grid with no neighborhoods, households, ages or hospitals.
* Case fatality is constant, and the model does not include the 1918 virus's unusual age pattern of deaths.

## CREDITS AND REFERENCES

* Hatchett RJ, Mecher CE, Lipsitch M. Public health interventions and epidemic intensity during the 1918 influenza pandemic. Proc Natl Acad Sci USA. 2007;104(18):7582-7587. doi:10.1073/pnas.0610941104
* U.S. Census Bureau. Fourteenth Census of the United States (1920): Philadelphia population 1,823,779.
* Parade attendance: "More than 200,000 Philadelphians attended the parade" (Wikipedia, Philadelphia Liberty Loans Parade, citing contemporary accounts).
* Built with NetLogo: Wilensky, U. (1999). NetLogo. http://ccl.northwestern.edu/netlogo/. Center for Connected Learning and Computer-Based Modeling, Northwestern University, Evanston, IL.
@#$#@#$#@
default
true
0
Polygon -7500403 true true 150 5 40 250 150 205 260 250

circle
false
0
Circle -7500403 true true 0 0 300

person
false
0
Circle -7500403 true true 110 5 80
Polygon -7500403 true true 105 90 120 195 90 285 105 300 135 300 150 225 165 300 195 300 210 285 180 195 195 90
Rectangle -7500403 true true 127 79 172 94
Polygon -7500403 true true 195 90 240 150 225 180 165 105
Polygon -7500403 true true 105 90 60 150 75 180 135 105
@#$#@#$#@
NetLogo 6.4.0
@#$#@#$#@
setup
repeat 40 [ go ]
@#$#@#$#@

@#$#@#$#@
<experiments>
  <experiment name="parade-and-closure-timing" repetitions="20" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="200"/>
    <metric>attack-rate</metric>
    <metric>deaths-per-100k</metric>
    <metric>peak-day</metric>
    <metric>peak-infectious</metric>
    <enumeratedValueSet variable="parade?">
      <value value="true"/>
      <value value="false"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="closure-day">
      <value value="5"/>
      <value value="11"/>
      <value value="16"/>
      <value value="25"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="closure-length" repetitions="20" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="200"/>
    <metric>attack-rate</metric>
    <metric>deaths-per-100k</metric>
    <metric>peak-day</metric>
    <metric>peak-infectious</metric>
    <enumeratedValueSet variable="closure-length">
      <value value="15"/>
      <value value="30"/>
      <value value="60"/>
      <value value="90"/>
    </enumeratedValueSet>
  </experiment>
</experiments>
@#$#@#$#@

@#$#@#$#@
default
0.0
-0.2 0 0.0 1.0
0.0 1 1.0 0.0
0.2 0 0.0 1.0
link direction
true
0
Line -7500403 true 150 150 90 180
Line -7500403 true 150 150 210 180
@#$#@#$#@
0
@#$#@#$#@


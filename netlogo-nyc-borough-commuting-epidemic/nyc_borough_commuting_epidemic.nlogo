;; =====================================================================
;; NYC Borough Commuting Epidemic (SEIR, agent-based)
;;
;; Each agent stands for `people-per-agent` New Yorkers. Agents live in one
;; of the five boroughs, in numbers proportional to the 2020 Census, and
;; spend each day at a work location and each night at home. A share of
;; outer-borough residents commute into Manhattan, so the crowded daytime
;; Manhattan population can carry infection back to every borough.
;;
;; Population source: U.S. Census Bureau, 2020 Decennial Census, as reported
;; by NYC Department of City Planning (NYC total 8,804,190).
;; =====================================================================

globals [
  borough-names        ; list of the five borough names
  borough-pops         ; matching 2020 Census populations
  peak-infectious      ; highest number of infectious people seen so far
  peak-day             ; day on which that peak happened
]

patches-own [
  borough              ; borough name, or "water"
]

turtles-own [
  home-borough         ; borough where the agent lives
  home-patch           ; patch where the agent spends the night
  work-patch           ; patch where the agent spends the day
  commuter?            ; true if the agent commutes from an outer borough to Manhattan
  state                ; "S" susceptible, "E" exposed, "I" infectious, "R" recovered or immune
  was-infected?        ; true once the agent has been infected during this run
]

;; ---------------------------------------------------------------------
;; Setup
;; ---------------------------------------------------------------------
to setup
  clear-all
  set borough-names ["Bronx" "Brooklyn" "Manhattan" "Queens" "Staten Island"]
  set borough-pops  [1472654 2736074 1694251 2405464 495747]
  draw-map
  create-population
  seed-infection
  set peak-infectious 0
  set peak-day 0
  reset-ticks
end

;; Stylized map: each borough is a block of patches. Manhattan is drawn
;; smallest so that, as in reality, it is the most crowded borough and
;; Staten Island the least.
to draw-map
  ask patches [
    set borough "water"
    if in-box? -5 -1 -4 14     [ set borough "Manhattan" ]
    if in-box? -5 12 16 25     [ set borough "Bronx" ]
    if in-box? 2 24 -6 14      [ set borough "Queens" ]
    if in-box? -6 10 -24 -8    [ set borough "Brooklyn" ]
    if in-box? -28 -14 -28 -14 [ set borough "Staten Island" ]
    set pcolor ifelse-value (borough = "water") [ blue - 3 ] [ borough-color borough ]
  ]
  foreach borough-names [ b ->
    let p max-one-of patches with [borough = b] [pycor + (pxcor / 100)]
    ask p [ set plabel b set plabel-color white ]
  ]
end

to-report in-box? [x0 x1 y0 y1]
  report pxcor >= x0 and pxcor <= x1 and pycor >= y0 and pycor <= y1
end

to-report borough-color [b]
  if b = "Manhattan"     [ report gray - 2 ]
  if b = "Bronx"         [ report green - 3 ]
  if b = "Brooklyn"      [ report brown - 2 ]
  if b = "Queens"        [ report violet - 3 ]
  report cyan - 3        ; Staten Island
end

to create-population
  set-default-shape turtles "circle"
  (foreach borough-names borough-pops [ [b pop] ->
    let home-patches patches with [borough = b]
    let manhattan-patches patches with [borough = "Manhattan"]
    create-turtles round (pop / people-per-agent) [
      set home-borough b
      set home-patch one-of home-patches
      set commuter? (b != "Manhattan") and (random-float 100 < commute-percent)
      ifelse commuter? or b = "Manhattan"
        [ set work-patch one-of manhattan-patches ]
        [ set work-patch one-of home-patches ]
      set size 0.5
      set state "S"
      set was-infected? false
      if random-float 100 < percent-immune [ set state "R" ]
      go-to home-patch
      recolor
    ]
  ])
end

to seed-infection
  ask n-of min (list initial-infected count turtles with [home-borough = seed-borough and state = "S"])
      turtles with [home-borough = seed-borough and state = "S"] [
    set state "I"
    set was-infected? true
    recolor
  ]
end

;; ---------------------------------------------------------------------
;; Main loop: one tick = one day (daytime at work, night at home)
;; ---------------------------------------------------------------------
to go
  if not any? turtles with [state = "E" or state = "I"] [ stop ]

  ;; Daytime: everyone goes to work, except sick people who stay home if the switch is on
  ask turtles [
    ifelse state = "I" and isolate-when-sick?
      [ go-to home-patch ]
      [ go-to work-patch ]
  ]
  transmit

  ;; Night: everyone returns home
  ask turtles [ go-to home-patch ]
  transmit

  progress-disease
  ask turtles [ recolor ]

  let n-infectious people-in-state "I"
  if n-infectious > peak-infectious [
    set peak-infectious n-infectious
    set peak-day ticks + 1
  ]
  tick
end

;; Move to a random spot inside the given patch
to go-to [p]
  move-to p
  setxy (xcor - 0.5 + random-float 1) (ycor - 0.5 + random-float 1)
end

;; Each infectious agent may infect each susceptible agent within contact-radius
to transmit
  ask turtles with [state = "I"] [
    ask other turtles in-radius contact-radius with [state = "S"] [
      if random-float 1 < transmission-prob [
        set state "E"
        set was-infected? true
      ]
    ]
  ]
end

;; E -> I and I -> R happen with a daily probability of 1 / (mean duration)
to progress-disease
  ask turtles with [state = "I"] [
    if random-float 1 < 1 / infectious-days [ set state "R" ]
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
;; Reporters used by plots, monitors and BehaviorSpace
;; ---------------------------------------------------------------------
to-report people-in-state [s]
  report (count turtles with [state = s]) * people-per-agent
end

;; Share of a borough's residents infected so far, in percent
to-report attack-rate [b]
  let residents turtles with [home-borough = b]
  if not any? residents [ report 0 ]
  report 100 * (count residents with [was-infected?]) / (count residents)
end

;; Share of all New Yorkers infected so far, in percent
to-report citywide-attack-rate
  report 100 * (count turtles with [was-infected?]) / (count turtles)
end

;; Total number of people infected so far (agents scaled up to people)
to-report total-infected-people
  report (count turtles with [was-infected?]) * people-per-agent
end
@#$#@#$#@
GRAPHICS-WINDOW
225
10
720
505
-1
-1
8.0
1
12
1
1
1
0
0
0
1
-30
30
-30
30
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
500
5000
2000.0
500
1
NIL
HORIZONTAL

CHOOSER
10
95
210
140
seed-borough
seed-borough
"Bronx" "Brooklyn" "Manhattan" "Queens" "Staten Island"
3

SLIDER
10
145
210
178
initial-infected
initial-infected
1
50
10.0
1
1
NIL
HORIZONTAL

SLIDER
10
183
210
216
commute-percent
commute-percent
0
60
25.0
1
1
"%"
HORIZONTAL

SLIDER
10
221
210
254
transmission-prob
transmission-prob
0
0.05
0.01
0.001
1
NIL
HORIZONTAL

SLIDER
10
259
210
292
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
297
210
330
latent-days
latent-days
1
7
2.0
0.5
1
NIL
HORIZONTAL

SLIDER
10
335
210
368
infectious-days
infectious-days
1
10
5.0
0.5
1
NIL
HORIZONTAL

SLIDER
10
373
210
406
percent-immune
percent-immune
0
90
0.0
5
1
"%"
HORIZONTAL

SWITCH
10
411
210
444
isolate-when-sick?
isolate-when-sick?
1
1
-1000

TEXTBOX
10
450
215
520
Dot colors: white susceptible, orange exposed, red infectious, green recovered or immune. One tick is one day.
11
0.0
1

PLOT
730
10
1130
215
Citywide SEIR (people)
day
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

PLOT
730
225
1130
430
Share of residents infected so far (%)
day
%
0.0
10.0
0.0
100.0
true
true
"" ""
PENS
"Bronx" 1.0 0 -10899396 true "" "plot attack-rate \"Bronx\""
"Brooklyn" 1.0 0 -6459832 true "" "plot attack-rate \"Brooklyn\""
"Manhattan" 1.0 0 -16777216 true "" "plot attack-rate \"Manhattan\""
"Queens" 1.0 0 -8630108 true "" "plot attack-rate \"Queens\""
"Staten Island" 1.0 0 -11221820 true "" "plot attack-rate \"Staten Island\""

MONITOR
730
440
860
485
people infected
total-infected-people
0
1
11

MONITOR
865
440
995
485
citywide %
citywide-attack-rate
1
1
11

MONITOR
1000
440
1130
485
peak day
peak-day
0
1
11

MONITOR
730
490
930
535
peak infectious people
peak-infectious
0
1
11

MONITOR
935
490
1130
535
agents
count turtles
0
1
11
@#$#@#$#@
## WHAT IS IT?

An agent-based SEIR model of a respiratory infection spreading across New York City's five boroughs. Agents live in their home borough in numbers proportional to the 2020 Census and travel to a work location every day. Some outer-borough residents commute into Manhattan, so the crowded daytime population of Manhattan can seed infections in every borough.

The question it explores: **how does commuting into a dense business district shape who gets infected, and when?**

## HOW IT WORKS

* Each agent represents `people-per-agent` real New Yorkers (2,000 by default, about 4,400 agents).
* Boroughs are stylized blocks on the map, not true geography. Manhattan is drawn smallest, so it is the most crowded (as in reality), and Staten Island the least.
* One tick is one day with two contact periods. In the daytime, agents stand at their work patch; at night, at their home patch.
* During each contact period, every infectious agent can infect each susceptible agent within `contact-radius` with probability `transmission-prob`.
* Exposed agents become infectious with daily probability 1 / `latent-days`, and infectious agents recover with daily probability 1 / `infectious-days`.
* `percent-immune` makes that share of agents immune at the start (for example, from vaccination).
* With `isolate-when-sick?` on, infectious agents stay home during the day.

## HOW TO USE IT

1. Choose a `seed-borough` and `initial-infected`, then press **setup**.
2. Press **go**. The run stops when no one is exposed or infectious.
3. Watch the citywide SEIR curves and the share of each borough's residents infected so far.

## THINGS TO NOTICE

* Manhattan usually has the highest share infected, because both its residents and the daytime commuters crowd into it.
* With the default settings and `commute-percent` set to 0, an outbreak seeded in Queens often fades out: the outer boroughs are not crowded enough on their own.
* Runs differ from each other because the model is stochastic. Use BehaviorSpace for repeated runs.

## THINGS TO TRY

* Run the **commuting-sweep** BehaviorSpace experiment (Tools > BehaviorSpace) to see how the commuting share changes each borough's attack rate.
* Run **isolation-and-immunity** to compare staying home when sick with prior immunity.
* Seed the outbreak in Staten Island instead of Manhattan. How long does it take to reach the other boroughs?

## EXTENDING THE MODEL

* Replace the stylized map with real borough shapefiles using the GIS extension.
* Use measured commuting flows (for example, from the Census Bureau's commuting data) in place of one commuting percentage.
* Add age groups, households or schools.

## ASSUMPTIONS AND LIMITATIONS

* Borough populations are real; the map, commuting share and disease parameters are illustrative assumptions, not estimates.
* Everyone commutes every day, and only into Manhattan or within their own borough.
* Contact is purely spatial; there are no households, schools or transit.

## CREDITS AND REFERENCES

* Population: U.S. Census Bureau, 2020 Decennial Census, as published by the NYC Department of City Planning (Bronx 1,472,654; Brooklyn 2,736,074; Manhattan 1,694,251; Queens 2,405,464; Staten Island 495,747; total 8,804,190).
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
repeat 60 [ go ]
@#$#@#$#@

@#$#@#$#@
<experiments>
  <experiment name="commuting-sweep" repetitions="10" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="365"/>
    <metric>citywide-attack-rate</metric>
    <metric>attack-rate "Bronx"</metric>
    <metric>attack-rate "Brooklyn"</metric>
    <metric>attack-rate "Manhattan"</metric>
    <metric>attack-rate "Queens"</metric>
    <metric>attack-rate "Staten Island"</metric>
    <metric>peak-day</metric>
    <metric>peak-infectious</metric>
    <enumeratedValueSet variable="commute-percent">
      <value value="0"/>
      <value value="10"/>
      <value value="25"/>
      <value value="40"/>
    </enumeratedValueSet>
  </experiment>
  <experiment name="isolation-and-immunity" repetitions="10" runMetricsEveryStep="false">
    <setup>setup</setup>
    <go>go</go>
    <timeLimit steps="365"/>
    <metric>citywide-attack-rate</metric>
    <metric>peak-day</metric>
    <metric>peak-infectious</metric>
    <enumeratedValueSet variable="isolate-when-sick?">
      <value value="false"/>
      <value value="true"/>
    </enumeratedValueSet>
    <enumeratedValueSet variable="percent-immune">
      <value value="0"/>
      <value value="20"/>
      <value value="40"/>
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


# Follow-through of bar 2 on bar 1, on GC, ES and NQ: results

## Reading

Written 2026-10-21 on top of the engine output below, which is unedited. One run, at
`--permutations 10000`, from `main` at `639da315`.

**Nothing passes, in any of the four families.** 44 of 48 members were tested; 3 cleared stage 1
in the discovery half, where chance alone gives 2.01 (0.14 + 0.27 + 0.14 + 1.46), and none held in
the holdout.

- **Primary, the 30m slope of the outcome on F.** All three slopes are slightly *negative*: GC
  -0.006 (t -0.33), ES -0.042 (t -1.76), NQ -0.052 (t -2.10) units per unit of F. More follow-through
  on bar 2 came with a little *less* move after it, not more. Only NQ cleared stage 1 (discovery t
  -2.00), and its holdout t of -1.06 is short of the line of 1.645.
- **Secondary slopes at 15m and 1h.** 0 of 6 cleared stage 1.
- **Flow, the operator's engulfing case.** Among 30m answers that closed past bar 1's open, the
  ones where bar 1's flow opposed its body and bar 2's flow agreed with its own did no different from
  the rest: contrasts -0.018, -0.038 and +0.017 units, every t under 0.5 in size. The flow story
  adds nothing measurable on these bars.
- **Readings.** 32 of 36 cells tested, 2 stage-1 candidates against 1.46 by chance, 0 confirmed.
  ES 30m FAILED_PUSH (31 events) went against bar 1 by -1.158 units in discovery and -0.588 in the
  holdout, t -1.20 against a line of 1.96; ES 1h PAUSE went from -0.650 to -0.143. The 30m REVERSAL
  cells, the reading that holds the operator's example, sit at t -1.16 (GC), +0.63 (ES) and -0.88
  (NQ).
- **Timing.** 17 window or weekday cells reach t >= 2 against 10.10 expected, none clears the line
  of 3.689; no slot test clears 0.00192 (the smallest are NQ 30m PAUSE 0.0043 and the NQ 30m slope
  0.0051); 1 member shows clustered runs against 0.93 expected.

**Descriptive only, not tested.** The largest follow-through bin (F >= 1) has a negative mean on all
three products at 30m: GC -0.070 (453 pairs), ES -0.069 (278), NQ -0.188 (281). The slope
contributions are negative in the US data and cash-open windows on all three primaries. Both point
the same way as the negative slopes: a bar that carries far past the one before it tends to give a
little back. Neither was a named question, and neither clears anything; a later discovery round
could name one.

**What it means for the product.** Scoring bar 2's answer to bar 1, with or without the candle's
flow, doesn't say where price goes in the next two bars on these products and timeframes. There is
no candidate to replace the live 30m candles vote, and no change to the bias or candle prompts
follows. Together with the one-bar replay (`tasks/candle-replay-results.md`) and the ten named
patterns (`tasks/bar-patterns-results-2026-10-20.md`), this is the third candle reading in a row
with no measurable direction on these six months. The question was chosen after the bar-pattern
result was read, so even a pass here would have been a candidate for sessions after 2026-10-19.

## Scope

Source: `public.minute_bars`, all sources (history and live), the seven front-month contracts of the bar-pattern run, bars from 2026-03-22 22:00:00+00 to 2026-10-19 21:00:00+00, with their volume and bid and ask volume

Front-month windows by session date and the split date of each product, from the bar-pattern run:

| product | contract | first session | last session | discovery last |
|---|---|---|---|---|
| GC | GCM6 | 2026-03-23 | 2026-05-26 | 2026-07-01 |
| GC | GCQ6 | 2026-05-27 | 2026-07-28 | 2026-07-01 |
| GC | GCZ6 | 2026-08-03 | 2026-10-19 | 2026-07-01 |
| ES | ESU6 | 2026-06-15 | 2026-09-17 | 2026-08-17 |
| ES | ESZ6 | 2026-09-18 | 2026-10-19 | 2026-08-17 |
| NQ | NQU6 | 2026-06-15 | 2026-09-17 | 2026-08-17 |
| NQ | NQZ6 | 2026-09-18 | 2026-10-19 | 2026-08-17 |

| product | sessions | discovery | holdout |
|---|---|---|---|
| GC | 147 | 72 | 75 |
| ES | 90 | 45 | 45 |
| NQ | 90 | 45 | 45 |

| product | timeframe | candles | pairs scored | doji bar 1 | candles with no unit | no forward window | clipped (abs F > 3) | pairs with a missing flow |
|---|---|---|---|---|---|---|---|---|
| GC | 15m | 13261 | 12490 | 100 | 460 | 69 | 60 | 482 |
| GC | 30m | 6631 | 6143 | 47 | 230 | 69 | 33 | 192 |
| GC | 1h | 3314 | 2977 | 11 | 115 | 69 | 35 | 82 |
| ES | 15m | 7994 | 7022 | 245 | 444 | 140 | 29 | 0 |
| ES | 30m | 4027 | 3597 | 81 | 222 | 41 | 18 | 0 |
| ES | 1h | 2013 | 1749 | 24 | 111 | 43 | 15 | 0 |
| NQ | 15m | 8013 | 7261 | 37 | 444 | 133 | 40 | 0 |
| NQ | 30m | 4034 | 3680 | 6 | 222 | 41 | 29 | 0 |
| NQ | 1h | 2018 | 1778 | 3 | 111 | 41 | 17 | 0 |

## Family summary

Tested: at least 30 rows and 10 sessions in each half. Expected by chance is tested x 0.04550 (two-sided). The stage-2 line is one-sided on the candidate's direction.

| family | members | tested | stage-1 candidates (K) | expected by chance | stage-2 line | confirmed | consistent bar | PASS |
|---|---|---|---|---|---|---|---|---|
| primary | 3 | 3 | 1 | 0.14 | 1.645 | 0 | 1 | none |
| secondary | 6 | 6 | 0 | 0.27 | n/a | 0 | 0 | none |
| flow | 3 | 3 | 0 | 0.14 | n/a | 0 | 0 | none |
| readings | 36 | 32 | 2 | 1.46 | 1.960 | 0 | 3 | none |

- Bucket family (window and weekday buckets of the timed members with at least 30 rows): K_b = 222, two-sided line 3.689. Reaching abs(t) >= 2.0: 17 against 10.10 expected. Timing candidates: 0.
- Slot family: K_s = 26 timed members with a p, line 0.00192 (10000 permutations, seed 20261019). Members that clear it: 0.
- Runs across sessions: 1 timed members with z <= -2.0 against 0.93 expected.
- The question was chosen after the bar-pattern result had been read on both halves, so neither half is untouched by it. A pass is a candidate for sessions after 2026-10-19, never an edge. A timing candidate is a candidate for the next discovery round.

## Primary: slope of the 2-bar outcome on F, 30m

| product | tf | n | sessions | estimate | t | discovery | discovery t | holdout | holdout t | consistent bar | stage 1 | holdout dir x t | PASS | slope on raw[1] (t) | slope on raw[4] (t) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GC | 30m | 6143 | 141 | -0.006 | -0.33 | 0.003 | 0.12 | -0.013 | -0.51 | no | no | n/a | no | -0.009 (-0.71) | 0.014 (0.54) |
| ES | 30m | 3597 | 84 | -0.042 | -1.76 | -0.066 | -1.62 | -0.023 | -0.82 | no | no | n/a | no | -0.018 (-0.97) | -0.045 (-1.41) |
| NQ | 30m | 3680 | 84 | -0.052 | -2.10 | -0.070 | -2.00 | -0.036 | -1.06 | yes | - | 1.06 | no | -0.020 (-1.27) | -0.064 (-2.01) |

## F bins (primary members, descriptive)

| product | F bin | n | mean y |
|---|---|---|---|
| GC | < -1 | 450 | -0.021 |
| GC | -1 to -0.25 | 1626 | 0.013 |
| GC | -0.25 to 0.25 | 2071 | 0.010 |
| GC | 0.25 to 1 | 1543 | 0.012 |
| GC | >= 1 | 453 | -0.070 |
| ES | < -1 | 258 | 0.078 |
| ES | -1 to -0.25 | 950 | -0.016 |
| ES | -0.25 to 0.25 | 1229 | 0.017 |
| ES | 0.25 to 1 | 882 | -0.032 |
| ES | >= 1 | 278 | -0.069 |
| NQ | < -1 | 269 | -0.041 |
| NQ | -1 to -0.25 | 990 | 0.028 |
| NQ | -0.25 to 0.25 | 1202 | -0.013 |
| NQ | 0.25 to 1 | 938 | 0.005 |
| NQ | >= 1 | 281 | -0.188 |

## Secondary: slope at 15m and 1h

| product | tf | n | sessions | estimate | t | discovery | discovery t | holdout | holdout t | consistent bar | stage 1 | holdout dir x t | PASS | slope on raw[1] (t) | slope on raw[4] (t) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GC | 15m | 12490 | 142 | -0.019 | -1.32 | -0.009 | -0.42 | -0.029 | -1.39 | no | no | n/a | no | -0.012 (-1.14) | -0.019 (-1.04) |
| GC | 1h | 2977 | 141 | -0.011 | -0.45 | -0.010 | -0.27 | -0.013 | -0.36 | no | no | n/a | no | -0.009 (-0.59) | -0.014 (-0.38) |
| ES | 15m | 7022 | 84 | -0.023 | -1.08 | -0.027 | -0.78 | -0.018 | -0.72 | no | no | n/a | no | -0.015 (-0.89) | -0.049 (-1.94) |
| ES | 1h | 1749 | 84 | -0.036 | -0.89 | -0.068 | -1.04 | -0.012 | -0.23 | no | no | n/a | no | -0.027 (-0.95) | -0.010 (-0.17) |
| NQ | 15m | 7261 | 84 | 0.012 | 0.63 | 0.001 | 0.04 | 0.021 | 0.87 | no | no | n/a | no | 0.007 (0.49) | -0.013 (-0.55) |
| NQ | 1h | 1778 | 84 | -0.066 | -1.72 | -0.077 | -1.19 | -0.056 | -1.20 | no | no | n/a | no | -0.043 (-1.49) | -0.034 (-0.59) |

## Flow: against-then-with among 30m answers past bar 1's open

| product | rows | sessions | rows with x = 1 | mean y x = 1 | mean y x = 0 | contrast | t | discovery | discovery t | holdout | holdout t | consistent bar | stage 1 | holdout dir x t | PASS |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GC | 1446 | 141 | 264 | -0.014 | 0.004 | -0.018 | -0.24 | 0.009 | 0.10 | -0.042 | -0.35 | no | no | n/a | no |
| ES | 860 | 84 | 147 | -0.015 | 0.023 | -0.038 | -0.44 | 0.003 | 0.03 | -0.069 | -0.50 | no | no | n/a | no |
| NQ | 917 | 84 | 99 | 0.056 | 0.039 | 0.017 | 0.13 | 0.035 | 0.31 | -0.015 | -0.08 | no | no | n/a | no |

## Readings

| product | tf | reading | expected sign | n | sessions | estimate | t | discovery | discovery t | holdout | holdout t | consistent bar | stage 1 | holdout dir x t | PASS | share y > 0 | mean raw[1] | mean raw[4] |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GC | 15m | CONTINUATION | + | 387 | 127 | -0.078 | -1.18 | -0.135 | -1.56 | -0.038 | -0.41 | no | no | n/a | no | 45.2% | -0.085 | -0.078 |
| GC | 15m | PAUSE | none | 320 | 128 | -0.106 | -1.55 | -0.109 | -0.97 | -0.104 | -1.21 | no | no | n/a | no | 47.2% | -0.051 | -0.102 |
| GC | 15m | REVERSAL | - | 566 | 136 | 0.023 | 0.40 | 0.051 | 0.56 | 0.003 | 0.04 | no | no | n/a | no | 52.5% | -0.010 | -0.086 |
| GC | 15m | FAILED_PUSH | - | 66 | 49 | 0.091 | 0.65 | -0.163 | -0.95 | 0.277 | 1.43 | no | no | n/a | no | 48.5% | 0.005 | 0.191 |
| GC | 30m | CONTINUATION | + | 170 | 93 | -0.033 | -0.41 | -0.098 | -0.72 | 0.014 | 0.14 | no | no | n/a | no | 50.0% | -0.033 | 0.003 |
| GC | 30m | PAUSE | none | 159 | 95 | 0.072 | 1.08 | 0.008 | 0.07 | 0.129 | 1.54 | no | no | n/a | no | 52.8% | 0.041 | 0.082 |
| GC | 30m | REVERSAL | - | 260 | 121 | -0.080 | -1.16 | -0.001 | -0.01 | -0.132 | -1.44 | no | no | n/a | no | 45.4% | 0.010 | -0.033 |
| GC | 30m | FAILED_PUSH | - | 37 | 33 | 0.058 | 0.31 | -0.139 | -0.44 | 0.208 | 0.92 | no | no | n/a | no | 51.4% | 0.007 | -0.107 |
| GC | 1h | CONTINUATION | + | 83 | 61 | -0.026 | -0.32 | 0.044 | 0.28 | -0.081 | -1.05 | no | no | n/a | no | 44.6% | -0.054 | -0.117 |
| GC | 1h | PAUSE | none | 98 | 76 | 0.127 | 1.44 | 0.193 | 1.30 | 0.071 | 0.71 | no | no | n/a | no | 45.9% | 0.148 | 0.100 |
| GC | 1h | REVERSAL | - | 130 | 86 | -0.054 | -0.62 | -0.196 | -1.22 | 0.054 | 0.59 | no | no | n/a | no | 54.6% | -0.015 | -0.153 |
| GC | 1h | FAILED_PUSH | - | 17 | 17 | thin | - | - | - | - | - | - | - | - | - | - | - | - |
| ES | 15m | CONTINUATION | + | 208 | 75 | -0.247 | -2.45 | -0.169 | -1.14 | -0.323 | -2.34 | yes | no | n/a | no | 42.8% | -0.143 | -0.391 |
| ES | 15m | PAUSE | none | 191 | 71 | -0.125 | -1.57 | -0.134 | -1.16 | -0.116 | -1.05 | no | no | n/a | no | 51.3% | -0.105 | -0.168 |
| ES | 15m | REVERSAL | - | 270 | 75 | 0.060 | 0.69 | 0.130 | 1.09 | 0.002 | 0.01 | no | no | n/a | no | 50.7% | 0.010 | 0.086 |
| ES | 15m | FAILED_PUSH | - | 53 | 38 | -0.077 | -0.39 | 0.212 | 0.70 | -0.401 | -1.88 | no | no | n/a | no | 49.1% | -0.053 | -0.364 |
| ES | 30m | CONTINUATION | + | 94 | 57 | -0.000 | -0.00 | -0.071 | -0.42 | 0.068 | 0.38 | no | no | n/a | no | 48.9% | -0.057 | 0.100 |
| ES | 30m | PAUSE | none | 102 | 56 | 0.010 | 0.08 | -0.017 | -0.11 | 0.032 | 0.17 | no | no | n/a | no | 50.0% | -0.035 | -0.004 |
| ES | 30m | REVERSAL | - | 137 | 69 | 0.067 | 0.63 | 0.056 | 0.38 | 0.076 | 0.50 | no | no | n/a | no | 51.1% | -0.028 | 0.081 |
| ES | 30m | FAILED_PUSH | - | 31 | 25 | -0.901 | -2.95 | -1.158 | -3.20 | -0.588 | -1.20 | yes | - | 1.20 | no | 19.4% | -0.743 | -0.885 |
| ES | 1h | CONTINUATION | + | 46 | 40 | 0.270 | 1.41 | 0.271 | 0.76 | 0.270 | 1.17 | no | no | n/a | no | 63.0% | -0.013 | 0.371 |
| ES | 1h | PAUSE | none | 45 | 33 | -0.335 | -2.49 | -0.650 | -2.66 | -0.143 | -1.04 | yes | - | 1.04 | no | 44.4% | -0.366 | -0.389 |
| ES | 1h | REVERSAL | - | 55 | 39 | -0.140 | -1.09 | 0.093 | 0.47 | -0.273 | -1.65 | no | no | n/a | no | 41.8% | -0.093 | -0.059 |
| ES | 1h | FAILED_PUSH | - | 14 | 12 | thin | - | - | - | - | - | - | - | - | - | - | - | - |
| NQ | 15m | CONTINUATION | + | 263 | 76 | -0.087 | -1.23 | -0.181 | -1.98 | 0.012 | 0.12 | no | no | n/a | no | 46.4% | -0.088 | -0.333 |
| NQ | 15m | PAUSE | none | 206 | 74 | 0.067 | 0.94 | -0.035 | -0.35 | 0.141 | 1.48 | no | no | n/a | no | 54.9% | 0.004 | -0.049 |
| NQ | 15m | REVERSAL | - | 376 | 82 | -0.056 | -0.94 | 0.017 | 0.17 | -0.119 | -1.70 | no | no | n/a | no | 44.1% | -0.035 | 0.014 |
| NQ | 15m | FAILED_PUSH | - | 63 | 43 | -0.197 | -1.08 | 0.016 | 0.06 | -0.403 | -1.80 | no | no | n/a | no | 41.3% | -0.129 | -0.197 |
| NQ | 30m | CONTINUATION | + | 116 | 54 | 0.019 | 0.17 | -0.040 | -0.19 | 0.061 | 0.45 | no | no | n/a | no | 50.9% | 0.064 | 0.042 |
| NQ | 30m | PAUSE | none | 124 | 67 | -0.041 | -0.39 | -0.107 | -0.90 | 0.013 | 0.08 | no | no | n/a | no | 49.2% | -0.051 | -0.021 |
| NQ | 30m | REVERSAL | - | 165 | 72 | -0.088 | -0.88 | -0.032 | -0.24 | -0.142 | -0.93 | no | no | n/a | no | 49.7% | -0.098 | -0.124 |
| NQ | 30m | FAILED_PUSH | - | 33 | 23 | thin | - | - | - | - | - | - | - | - | - | - | - | - |
| NQ | 1h | CONTINUATION | + | 44 | 33 | 0.166 | 0.92 | 0.374 | 1.18 | 0.022 | 0.11 | no | no | n/a | no | 56.8% | 0.067 | 0.320 |
| NQ | 1h | PAUSE | none | 57 | 44 | -0.040 | -0.38 | -0.187 | -0.96 | 0.046 | 0.43 | no | no | n/a | no | 50.9% | -0.174 | -0.053 |
| NQ | 1h | REVERSAL | - | 61 | 43 | 0.016 | 0.12 | -0.053 | -0.27 | 0.070 | 0.38 | no | no | n/a | no | 49.2% | 0.050 | -0.027 |
| NQ | 1h | FAILED_PUSH | - | 16 | 12 | thin | - | - | - | - | - | - | - | - | - | - | - | - |

## Timing: windows, slot test and runs

Mean value (rows) per window on the exchange clock, the slot-test p, and the runs z (negative means wins and losses come in streaks). A slope member's value is its contribution to the slope.

| member | asia | london | us data | cash open | midday | close | late | slot p | runs z |
|---|---|---|---|---|---|---|---|---|---|
| primary GC 30m slope | 0.028 (2223) | 0.038 (1384) | -0.262 (415) | -0.109 (277) | 0.001 (1230) | 0.038 (270) | -0.067 (344) | 0.0603 | 0.45 |
| primary ES 30m slope | 0.007 (1291) | 0.001 (814) | -0.103 (240) | -0.346 (163) | -0.031 (721) | -0.189 (163) | -0.124 (205) | 0.3409 | -2.22 |
| primary NQ 30m slope | -0.010 (1324) | 0.003 (828) | -0.212 (248) | -0.342 (166) | -0.055 (740) | -0.180 (164) | 0.002 (210) | 0.0051 | 1.15 |
| secondary GC 15m slope | -0.001 (4725) | -0.025 (2764) | -0.152 (830) | 0.013 (554) | -0.028 (2469) | 0.032 (533) | 0.006 (615) | 0.7151 | 1.33 |
| secondary GC 1h slope | 0.045 (975) | -0.004 (691) | -0.177 (278) | -0.248 (139) | -0.025 (548) | 0.153 (135) | 0.009 (211) | 0.1808 | 0.56 |
| secondary ES 15m slope | -0.020 (2686) | -0.080 (1607) | -0.008 (481) | -0.129 (320) | 0.021 (1450) | 0.095 (319) | 0.047 (159) | 0.8782 | -1.83 |
| secondary ES 1h slope | -0.032 (563) | -0.025 (408) | 0.177 (162) | -0.029 (82) | -0.042 (325) | -0.420 (82) | -0.104 (127) | 0.3782 | 1.64 |
| secondary NQ 15m slope | -0.008 (2804) | -0.046 (1651) | 0.101 (494) | 0.210 (331) | -0.008 (1478) | 0.056 (327) | 0.334 (176) | 0.2311 | -1.30 |
| secondary NQ 1h slope | -0.023 (578) | -0.006 (414) | -0.206 (165) | -0.513 (83) | 0.000 (329) | -0.362 (82) | 0.039 (127) | 0.0525 | 2.81 |
| readings GC 15m CONTINUATION | -0.109 (152) | 0.168 (60) | -0.764 (34) | 0.069 (41) | -0.020 (84) | 0.272 (11) | -0.348 (5) | 0.0396 | 0.71 |
| readings GC 15m PAUSE | -0.119 (136) | -0.025 (59) | -0.455 (29) | -0.227 (9) | 0.031 (63) | -0.006 (17) | -0.416 (7) | 0.0550 | -1.41 |
| readings GC 15m REVERSAL | 0.081 (223) | -0.018 (113) | 0.267 (54) | -0.063 (36) | -0.061 (116) | -0.364 (18) | -0.229 (6) | 0.0340 | -0.36 |
| readings GC 15m FAILED_PUSH | 0.051 (32) | 0.058 (6) | 0.367 (6) | 0.214 (7) | 0.055 (14) | -0.477 (1) | n/a (0) | n/a | 0.44 |
| readings GC 30m CONTINUATION | 0.139 (66) | -0.020 (22) | -0.336 (14) | -0.237 (13) | -0.137 (42) | -0.084 (8) | -0.039 (5) | 0.7546 | -0.29 |
| readings GC 30m PAUSE | 0.013 (61) | 0.168 (39) | -0.234 (3) | 0.283 (10) | 0.085 (29) | 0.084 (7) | -0.109 (10) | 0.5696 | 0.19 |
| readings GC 30m REVERSAL | -0.116 (108) | -0.129 (46) | 0.498 (20) | 0.152 (22) | -0.348 (51) | -0.289 (5) | 0.457 (8) | 0.0166 | 0.13 |
| readings GC 30m FAILED_PUSH | -0.357 (17) | 0.483 (7) | 0.810 (5) | 0.358 (1) | 0.103 (5) | -0.194 (1) | 0.102 (1) | n/a | 0.89 |
| readings GC 1h CONTINUATION | -0.016 (34) | 0.203 (13) | -0.760 (5) | -0.007 (6) | -0.029 (18) | n/a (0) | 0.011 (7) | n/a | -0.55 |
| readings GC 1h PAUSE | 0.170 (31) | 0.060 (22) | 0.848 (3) | 1.300 (2) | -0.169 (23) | 1.264 (2) | 0.136 (15) | 0.7853 | 0.01 |
| readings GC 1h REVERSAL | -0.003 (55) | 0.286 (15) | 0.141 (18) | -0.322 (10) | -0.279 (21) | -0.181 (7) | -0.831 (4) | 0.7020 | 0.44 |
| readings ES 15m CONTINUATION | -0.195 (54) | -0.004 (30) | -0.633 (20) | -0.707 (17) | -0.179 (79) | -0.409 (5) | 0.034 (3) | 0.6754 | -0.39 |
| readings ES 15m PAUSE | 0.094 (66) | -0.222 (38) | 0.104 (19) | 0.008 (7) | -0.242 (41) | -0.880 (12) | -0.386 (8) | 0.5357 | -0.80 |
| readings ES 15m REVERSAL | -0.068 (83) | 0.163 (48) | 0.139 (29) | 0.299 (15) | 0.045 (84) | 0.703 (8) | -1.267 (3) | 0.0187 | -0.64 |
| readings ES 15m FAILED_PUSH | 0.251 (8) | 0.470 (6) | -0.804 (3) | 0.161 (12) | -0.866 (18) | 1.271 (4) | 1.032 (2) | n/a | -0.93 |
| readings ES 30m CONTINUATION | -0.124 (23) | 0.265 (10) | 0.198 (12) | -0.514 (7) | 0.125 (33) | -0.330 (7) | -0.199 (2) | n/a | -0.93 |
| readings ES 30m PAUSE | 0.089 (32) | 0.147 (13) | 0.376 (6) | 0.354 (7) | -0.279 (28) | 0.039 (5) | -0.078 (11) | n/a | 1.63 |
| readings ES 30m REVERSAL | 0.137 (35) | -0.059 (24) | 0.087 (14) | 0.593 (6) | 0.020 (49) | -0.036 (6) | 0.088 (3) | n/a | -0.85 |
| readings ES 30m FAILED_PUSH | -0.990 (6) | -1.217 (6) | -0.015 (5) | -1.275 (4) | -0.439 (9) | -5.562 (1) | n/a (0) | n/a | 1.01 |
| readings ES 1h CONTINUATION | 0.263 (12) | 0.226 (12) | -1.456 (2) | 0.494 (8) | 0.712 (9) | 0.270 (2) | -1.434 (1) | n/a | 0.77 |
| readings ES 1h PAUSE | -0.139 (12) | -0.326 (10) | n/a (0) | -0.468 (1) | -0.337 (15) | 1.098 (1) | -0.952 (6) | n/a | -0.49 |
| readings ES 1h REVERSAL | 0.039 (15) | -0.168 (11) | -0.703 (5) | -0.589 (7) | -0.033 (15) | 0.886 (1) | 0.807 (1) | n/a | -1.43 |
| readings NQ 15m CONTINUATION | -0.197 (97) | 0.010 (43) | 0.168 (17) | 0.102 (18) | -0.103 (75) | -0.159 (8) | 0.025 (5) | 0.4695 | 1.03 |
| readings NQ 15m PAUSE | 0.133 (76) | 0.349 (39) | 0.005 (23) | -0.461 (11) | -0.051 (44) | -0.065 (7) | -0.394 (6) | 0.1912 | 0.01 |
| readings NQ 15m REVERSAL | -0.053 (142) | 0.065 (70) | -0.017 (37) | -0.578 (21) | -0.043 (92) | 0.214 (10) | -0.869 (4) | 0.8905 | 1.39 |
| readings NQ 15m FAILED_PUSH | -0.266 (15) | -0.506 (8) | -0.596 (2) | -0.139 (9) | -0.179 (22) | 0.869 (5) | -1.163 (2) | n/a | 0.04 |
| readings NQ 30m CONTINUATION | -0.072 (46) | 0.019 (23) | 0.200 (13) | -0.098 (6) | 0.051 (24) | -0.853 (2) | 1.796 (2) | n/a | 0.55 |
| readings NQ 30m PAUSE | 0.177 (39) | 0.168 (16) | -0.173 (8) | -0.544 (7) | -0.254 (41) | 1.748 (2) | -0.234 (11) | 0.0043 | 0.86 |
| readings NQ 30m REVERSAL | 0.015 (63) | -0.366 (34) | 0.379 (13) | -0.663 (10) | -0.007 (32) | 0.353 (4) | -0.285 (9) | 0.7435 | -0.73 |
| readings NQ 1h CONTINUATION | 0.218 (15) | 0.214 (13) | -1.114 (2) | 1.731 (2) | 0.002 (12) | n/a (0) | n/a (0) | n/a | -0.41 |
| readings NQ 1h PAUSE | 0.029 (18) | -0.027 (11) | n/a (0) | n/a (0) | 0.100 (18) | -0.237 (2) | -0.476 (8) | n/a | 0.36 |
| readings NQ 1h REVERSAL | 0.060 (24) | 0.142 (14) | -0.326 (4) | 0.145 (10) | -0.235 (5) | 0.091 (2) | -0.806 (2) | 0.6548 | 1.81 |

### Weekday of the session

| member | Mon | Tue | Wed | Thu | Fri |
|---|---|---|---|---|---|
| primary GC 30m slope | -0.019 (1278) | 0.030 (1234) | 0.043 (1253) | -0.020 (1247) | -0.067 (1131) |
| primary ES 30m slope | -0.054 (763) | 0.038 (740) | -0.053 (697) | -0.042 (706) | -0.103 (691) |
| primary NQ 30m slope | -0.012 (773) | 0.009 (753) | -0.151 (719) | -0.040 (718) | -0.070 (717) |
| secondary GC 15m slope | -0.061 (2583) | -0.013 (2501) | 0.002 (2532) | 0.005 (2525) | -0.028 (2349) |
| secondary GC 1h slope | -0.043 (620) | 0.049 (605) | 0.033 (614) | -0.022 (610) | -0.083 (528) |
| secondary ES 15m slope | -0.124 (1472) | 0.002 (1419) | 0.060 (1370) | 0.046 (1373) | -0.090 (1388) |
| secondary ES 1h slope | 0.022 (372) | 0.037 (362) | -0.093 (343) | -0.082 (347) | -0.075 (325) |
| secondary NQ 15m slope | -0.068 (1529) | 0.041 (1474) | 0.058 (1409) | 0.073 (1406) | -0.039 (1443) |
| secondary NQ 1h slope | 0.024 (378) | -0.008 (366) | -0.178 (351) | -0.123 (350) | -0.055 (333) |
| readings GC 15m CONTINUATION | -0.223 (65) | -0.147 (67) | -0.117 (88) | -0.151 (95) | 0.262 (72) |
| readings GC 15m PAUSE | -0.011 (70) | -0.208 (54) | -0.192 (63) | -0.110 (80) | -0.019 (53) |
| readings GC 15m REVERSAL | 0.143 (117) | 0.133 (110) | 0.028 (105) | -0.002 (124) | -0.190 (110) |
| readings GC 15m FAILED_PUSH | 0.314 (16) | 0.167 (9) | 0.066 (14) | -0.065 (15) | -0.043 (12) |
| readings GC 30m CONTINUATION | -0.337 (22) | -0.025 (40) | 0.035 (39) | 0.004 (43) | 0.048 (26) |
| readings GC 30m PAUSE | 0.018 (37) | 0.064 (23) | 0.064 (31) | -0.065 (33) | 0.270 (35) |
| readings GC 30m REVERSAL | 0.170 (49) | -0.176 (50) | -0.322 (50) | -0.077 (62) | 0.013 (49) |
| readings GC 30m FAILED_PUSH | -0.299 (10) | -0.086 (4) | 0.461 (8) | 0.171 (8) | 0.060 (7) |
| readings GC 1h CONTINUATION | -0.073 (14) | 0.047 (18) | -0.020 (15) | -0.056 (16) | -0.042 (20) |
| readings GC 1h PAUSE | -0.137 (17) | 0.387 (19) | -0.048 (24) | 0.290 (22) | 0.136 (16) |
| readings GC 1h REVERSAL | 0.082 (23) | -0.337 (24) | -0.033 (25) | -0.131 (29) | 0.133 (29) |
| readings ES 15m CONTINUATION | -0.711 (30) | 0.033 (45) | -0.475 (49) | -0.054 (51) | -0.167 (33) |
| readings ES 15m PAUSE | -0.012 (55) | -0.129 (36) | -0.231 (29) | -0.122 (45) | -0.243 (26) |
| readings ES 15m REVERSAL | 0.215 (55) | 0.264 (61) | 0.024 (53) | -0.226 (52) | -0.025 (49) |
| readings ES 15m FAILED_PUSH | 0.156 (13) | -0.351 (11) | -0.484 (11) | 0.318 (6) | 0.097 (12) |
| readings ES 30m CONTINUATION | -0.007 (15) | 0.016 (21) | 0.144 (14) | -0.237 (28) | 0.273 (16) |
| readings ES 30m PAUSE | 0.142 (18) | -0.055 (13) | 0.253 (26) | -0.171 (25) | -0.157 (20) |
| readings ES 30m REVERSAL | 0.119 (35) | 0.146 (27) | 0.574 (19) | -0.289 (28) | -0.063 (28) |
| readings ES 30m FAILED_PUSH | -1.181 (4) | -1.235 (5) | -1.261 (11) | -0.396 (8) | 0.006 (3) |
| readings ES 1h CONTINUATION | 0.163 (9) | 0.232 (11) | 0.375 (7) | 0.155 (9) | 0.439 (10) |
| readings ES 1h PAUSE | 0.084 (16) | -0.433 (6) | -1.063 (11) | -0.119 (6) | -0.236 (6) |
| readings ES 1h REVERSAL | -0.388 (10) | -0.096 (16) | 0.102 (14) | 0.253 (8) | -0.819 (7) |
| readings NQ 15m CONTINUATION | -0.222 (46) | 0.053 (59) | -0.247 (61) | -0.123 (60) | 0.182 (37) |
| readings NQ 15m PAUSE | -0.029 (58) | 0.015 (36) | 0.217 (29) | 0.366 (46) | -0.224 (37) |
| readings NQ 15m REVERSAL | -0.008 (87) | 0.025 (76) | -0.196 (77) | 0.045 (70) | -0.157 (66) |
| readings NQ 15m FAILED_PUSH | 0.916 (10) | -0.305 (14) | -0.844 (12) | -0.156 (16) | -0.425 (11) |
| readings NQ 30m CONTINUATION | 0.082 (27) | 0.165 (23) | -0.326 (20) | 0.192 (30) | -0.187 (16) |
| readings NQ 30m PAUSE | 0.054 (32) | -0.332 (25) | -0.368 (18) | 0.048 (27) | 0.309 (22) |
| readings NQ 30m REVERSAL | -0.209 (42) | 0.096 (29) | 0.186 (32) | -0.584 (32) | 0.137 (30) |
| readings NQ 1h CONTINUATION | 0.297 (7) | 0.265 (13) | -0.121 (4) | 0.111 (16) | 0.121 (4) |
| readings NQ 1h PAUSE | 0.047 (16) | 0.021 (10) | -0.295 (11) | -0.075 (9) | 0.063 (11) |
| readings NQ 1h REVERSAL | -0.348 (7) | -0.349 (17) | 0.305 (12) | 0.184 (17) | 0.316 (8) |

## Detail blocks

### primary NQ 30m slope (stage-1 candidate)

| bucket | n | mean value | t |
|---|---|---|---|
| asia | 1324 | -0.010 | -0.34 |
| london | 828 | 0.003 | 0.08 |
| us data | 248 | -0.212 | -1.37 |
| cash open | 166 | -0.342 | -1.08 |
| midday | 740 | -0.055 | -1.43 |
| close | 164 | -0.180 | -1.62 |
| late | 210 | 0.002 | 0.03 |
| Mon | 773 | -0.012 | -0.20 |
| Tue | 753 | 0.009 | 0.20 |
| Wed | 719 | -0.151 | -2.72 |
| Thu | 718 | -0.040 | -0.64 |
| Fri | 717 | -0.070 | -1.29 |

| ISO week | n | mean value |
|---|---|---|
| 2026-W26 | 222 | -0.266 |
| 2026-W27 | 215 | -0.050 |
| 2026-W28 | 223 | -0.085 |
| 2026-W29 | 131 | -0.099 |
| 2026-W30 | 223 | 0.036 |
| 2026-W31 | 223 | -0.110 |
| 2026-W32 | 222 | -0.041 |
| 2026-W33 | 222 | 0.039 |
| 2026-W34 | 223 | -0.013 |
| 2026-W35 | 223 | -0.200 |
| 2026-W36 | 222 | -0.115 |
| 2026-W37 | 180 | -0.022 |
| 2026-W38 | 218 | 0.084 |
| 2026-W39 | 223 | -0.012 |
| 2026-W40 | 222 | 0.050 |
| 2026-W41 | 223 | 0.064 |
| 2026-W42 | 222 | -0.157 |
| 2026-W43 | 43 | -0.024 |

stage 1 yes, consistent bar yes, PASS no.

### readings ES 30m FAILED_PUSH (stage-1 candidate)

| bucket | n | mean value | t |
|---|---|---|---|
| asia | 6 | -0.990 | -3.44 |
| london | 6 | -1.217 | -1.84 |
| us data | 5 | -0.015 | -0.02 |
| cash open | 4 | -1.275 | -1.87 |
| midday | 9 | -0.439 | -1.36 |
| close | 1 | -5.562 | n/a |
| Mon | 4 | -1.181 | -4.34 |
| Tue | 5 | -1.235 | -1.73 |
| Wed | 11 | -1.261 | -1.91 |
| Thu | 8 | -0.396 | -0.81 |
| Fri | 3 | 0.006 | 0.01 |

| ISO week | n | mean value |
|---|---|---|
| 2026-W26 | 5 | -0.926 |
| 2026-W27 | 1 | 0.273 |
| 2026-W28 | 1 | -0.395 |
| 2026-W29 | 2 | -0.599 |
| 2026-W30 | 2 | -1.262 |
| 2026-W31 | 3 | -2.945 |
| 2026-W32 | 1 | -1.238 |
| 2026-W33 | 2 | -0.570 |
| 2026-W34 | 3 | -0.848 |
| 2026-W35 | 1 | 2.501 |
| 2026-W36 | 2 | -3.396 |
| 2026-W37 | 2 | 0.281 |
| 2026-W39 | 1 | -1.325 |
| 2026-W40 | 3 | 0.556 |
| 2026-W41 | 1 | -0.164 |
| 2026-W42 | 1 | -2.141 |

stage 1 yes, consistent bar yes, PASS no.

### readings ES 1h PAUSE (stage-1 candidate)

| bucket | n | mean value | t |
|---|---|---|---|
| asia | 12 | -0.139 | -0.77 |
| london | 10 | -0.326 | -1.25 |
| cash open | 1 | -0.468 | n/a |
| midday | 15 | -0.337 | -1.16 |
| close | 1 | 1.098 | n/a |
| late | 6 | -0.952 | -2.00 |
| Mon | 16 | 0.084 | 0.51 |
| Tue | 6 | -0.433 | -2.51 |
| Wed | 11 | -1.063 | -3.02 |
| Thu | 6 | -0.119 | -0.31 |
| Fri | 6 | -0.236 | -0.83 |

| ISO week | n | mean value |
|---|---|---|
| 2026-W26 | 5 | -1.228 |
| 2026-W27 | 1 | 0.096 |
| 2026-W28 | 2 | -1.382 |
| 2026-W30 | 2 | -0.173 |
| 2026-W31 | 6 | -0.500 |
| 2026-W34 | 1 | 1.098 |
| 2026-W35 | 3 | -0.205 |
| 2026-W36 | 4 | 0.101 |
| 2026-W37 | 2 | -0.592 |
| 2026-W38 | 3 | -0.275 |
| 2026-W39 | 1 | 0.493 |
| 2026-W40 | 6 | -0.611 |
| 2026-W41 | 2 | 0.900 |
| 2026-W42 | 6 | -0.172 |
| 2026-W43 | 1 | 0.616 |

stage 1 yes, consistent bar yes, PASS no.


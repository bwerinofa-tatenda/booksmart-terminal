# Where the constructed signals lose, 2026-09-01 to 2026-09-18

Population: every constructed signal with `generated_at >= 2026-09-01T00:00Z`. n = **125**, all of which carry printed geometry and tape and are measured here; 0 dropped. EP emissions: 67. Tape ends ESU6 2026-09-18T13:29Z, GCZ6 2026-09-18T20:59Z, NQU6 2026-09-18T13:29Z. Era is the deploy at 2026-09-14T16:35:00Z; week 38 is 09-14 to 09-19 and holds both eras. t0 is the first full minute after the minute holding `generated_at`; `sigma60` is the stdev of 1-minute close-to-close changes over the 240 minutes before t0, times sqrt(60). Every rate carries a binomial standard error.

## 2. Random-walk null, the geometry-neutral edge measure

For a driftless walk a target at distance t with a stop at distance s is reached first with probability s/(s+t). Rows are restricted to the races the tape decided, and on that set the null is exact, so this controls for the printed geometry completely. `exp` sums p over the decided rows, `SE` is sqrt(sum p(1-p)). Census, and note there is no censoring at all: T1 51 hit / 74 stopped / 0 undecided; T2 36 hit / 89 stopped / 0 undecided; T3 28 hit / 97 stopped / 0 undecided.

**2a. Null taken from the printed entry**, p = s/(s+t), as specified.

| cohort | T1 n | T1 obs | T1 exp | T1 SE | T1 z | T2 n | T2 obs | T2 exp | T2 SE | T2 z | T3 n | T3 obs | T3 exp | T3 SE | T3 z |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ALL | 125 | 51 | 56.5 | 5.4 | -1.01 | 125 | 36 | 38.4 | 5.1 | -0.47 | 125 | 28 | 29.1 | 4.7 | -0.24 |
| GC | 42 | 21 | 20.3 | 3.2 | 0.21 | 42 | 13 | 13.7 | 3.0 | -0.22 | 42 | 11 | 10.3 | 2.8 | 0.26 |
| ES | 24 | 11 | 11.6 | 2.4 | -0.25 | 24 | 6 | 7.9 | 2.3 | -0.82 | 24 | 4 | 5.9 | 2.1 | -0.91 |
| NQ | 59 | 19 | 24.5 | 3.6 | -1.52 | 59 | 17 | 16.9 | 3.4 | 0.04 | 59 | 13 | 12.9 | 3.2 | 0.02 |
| LONG | 70 | 27 | 30.1 | 4.0 | -0.78 | 70 | 22 | 20.7 | 3.8 | 0.35 | 70 | 19 | 15.8 | 3.5 | 0.93 |
| SHORT | 55 | 24 | 26.4 | 3.7 | -0.64 | 55 | 14 | 17.7 | 3.5 | -1.07 | 55 | 9 | 13.4 | 3.2 | -1.37 |
| pre-deploy | 95 | 38 | 43.2 | 4.7 | -1.10 | 95 | 28 | 29.4 | 4.5 | -0.31 | 95 | 21 | 22.3 | 4.1 | -0.31 |
| post-deploy | 30 | 13 | 13.2 | 2.6 | -0.09 | 30 | 8 | 9.0 | 2.5 | -0.41 | 30 | 7 | 6.8 | 2.3 | 0.07 |
| week 38 | 38 | 15 | 17.4 | 3.0 | -0.80 | 38 | 10 | 11.7 | 2.8 | -0.61 | 38 | 7 | 8.8 | 2.6 | -0.71 |

**2b. Null taken from the price the race actually starts at.** The scorer races from the emission-minute close and never waits for the entry to fill, so where the entry is not that close the printed-entry p is not the null for the race that was run. This is the same gambler's ruin from the close: p = (close - stop) / (target - stop), signed. It is the one to read.

| cohort | T1 n | T1 obs | T1 exp | T1 SE | T1 z | T2 n | T2 obs | T2 exp | T2 SE | T2 z | T3 n | T3 obs | T3 exp | T3 SE | T3 z |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ALL | 105 | 41 | 52.8 | 4.8 | -2.43 | 110 | 31 | 39.8 | 4.8 | -1.82 | 110 | 23 | 30.3 | 4.5 | -1.61 |
| GC | 36 | 18 | 18.9 | 2.8 | -0.32 | 37 | 11 | 13.4 | 2.8 | -0.86 | 37 | 9 | 10.1 | 2.6 | -0.41 |
| ES | 20 | 9 | 10.8 | 2.1 | -0.85 | 22 | 6 | 8.8 | 2.2 | -1.26 | 22 | 4 | 6.6 | 2.1 | -1.24 |
| NQ | 49 | 14 | 23.0 | 3.3 | -2.77 | 51 | 14 | 17.5 | 3.2 | -1.10 | 51 | 10 | 13.6 | 3.0 | -1.20 |
| LONG | 57 | 20 | 27.3 | 3.5 | -2.08 | 61 | 19 | 22.0 | 3.5 | -0.84 | 61 | 16 | 16.9 | 3.3 | -0.26 |
| SHORT | 48 | 21 | 25.4 | 3.3 | -1.34 | 49 | 12 | 17.8 | 3.3 | -1.77 | 49 | 7 | 13.4 | 3.1 | -2.10 |
| pre-deploy | 78 | 28 | 39.7 | 4.1 | -2.82 | 83 | 23 | 30.8 | 4.2 | -1.87 | 83 | 16 | 23.5 | 3.9 | -1.90 |
| post-deploy | 27 | 13 | 13.1 | 2.5 | -0.03 | 27 | 8 | 8.9 | 2.4 | -0.40 | 27 | 7 | 6.8 | 2.2 | 0.09 |
| week 38 | 34 | 15 | 17.3 | 2.8 | -0.82 | 34 | 10 | 11.7 | 2.7 | -0.63 | 34 | 7 | 8.9 | 2.5 | -0.74 |

## 1. Direction, is the side informative on its own?

Signed forward return from the close of the emission minute, positive in the signal's direction. Each cell is sign accuracy with its standard error and n, then the mean signed return in sigma60 units.

| cohort | 15 min | 30 min | 60 min | 120 min | 240 min |
| --- | --- | --- | --- | --- | --- |
| ALL | 46% +/-4.5 (n=124), -0.09 | 42% +/-4.4 (n=125), -0.22 | 42% +/-4.5 (n=122), -0.47 | 44% +/-4.5 (n=124), -0.51 | 38% +/-4.4 (n=121), -0.83 |
| GC | 55% +/-7.7 (n=42), -0.02 | 52% +/-7.7 (n=42), -0.08 | 51% +/-7.8 (n=41), -0.20 | 52% +/-7.7 (n=42), -0.09 | 52% +/-7.7 (n=42), +0.07 |
| ES | 52% +/-10.4 (n=23), +0.04 | 46% +/-10.2 (n=24), -0.16 | 39% +/-10.2 (n=23), -0.42 | 42% +/-10.1 (n=24), -0.13 | 36% +/-10.3 (n=22), -1.34 |
| NQ | 37% +/-6.3 (n=59), -0.19 | 32% +/-6.1 (n=59), -0.34 | 36% +/-6.3 (n=58), -0.68 | 40% +/-6.4 (n=58), -0.96 | 28% +/-6.0 (n=57), -1.30 |
| LONG | 41% +/-5.9 (n=70), -0.10 | 40% +/-5.9 (n=70), -0.25 | 39% +/-5.9 (n=69), -0.62 | 48% +/-6.0 (n=69), -0.50 | 36% +/-5.7 (n=70), -0.66 |
| SHORT | 52% +/-6.8 (n=54), -0.07 | 44% +/-6.7 (n=55), -0.19 | 45% +/-6.8 (n=53), -0.28 | 40% +/-6.6 (n=55), -0.51 | 41% +/-6.9 (n=51), -1.07 |
| pre-deploy | 45% +/-5.1 (n=94), -0.10 | 40% +/-5.0 (n=95), -0.26 | 39% +/-5.0 (n=94), -0.54 | 41% +/-5.1 (n=94), -0.65 | 29% +/-4.7 (n=94), -1.13 |
| post-deploy | 50% +/-9.1 (n=30), -0.04 | 47% +/-9.1 (n=30), -0.10 | 50% +/-9.4 (n=28), -0.24 | 53% +/-9.1 (n=30), -0.04 | 70% +/-8.8 (n=27), +0.19 |

**1c. The EP emissions, same measure**, n = 67.

| EP cohort | 15 min | 30 min | 60 min | 120 min | 240 min |
| --- | --- | --- | --- | --- | --- |
| ALL | 55% +/-6.1 (n=66), +0.10 | 50% +/-6.2 (n=64), +0.05 | 45% +/-6.1 (n=66), +0.22 | 52% +/-6.2 (n=65), +0.47 | 49% +/-6.1 (n=67), +0.51 |
| LONG | 49% +/-8.4 (n=35), +0.17 | 54% +/-8.4 (n=35), +0.13 | 47% +/-8.3 (n=36), +0.48 | 71% +/-7.6 (n=35), +1.34 | 69% +/-7.7 (n=36), +1.15 |
| SHORT | 61% +/-8.7 (n=31), +0.03 | 45% +/-9.2 (n=29), -0.03 | 43% +/-9.0 (n=30), -0.10 | 30% +/-8.4 (n=30), -0.59 | 26% +/-7.9 (n=31), -0.23 |

## 3. Stop and T1 in noise units, quartiles of each distance over sigma60

| cohort | n | stop q1 | stop med | stop q3 | T1 q1 | T1 med | T1 q3 | median sigma60 (pts) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ALL | 125 | 0.35 | 0.49 | 0.65 | 0.41 | 0.53 | 0.67 | 25.00 |
| GC | 42 | 0.38 | 0.49 | 0.61 | 0.38 | 0.49 | 0.61 | 11.90 |
| ES | 24 | 0.41 | 0.60 | 0.89 | 0.41 | 0.60 | 0.89 | 9.27 |
| NQ | 59 | 0.25 | 0.46 | 0.64 | 0.44 | 0.53 | 0.68 | 47.28 |

## 4. Trend alignment

| cohort | prior 30 min | prior 60 min | prior 240 min | r(side, prior60) |
| --- | --- | --- | --- | --- |
| ALL | -0.16, with 47% (n=125) | +0.02, with 46% (n=125) | +0.44, with 58% (n=120) | 0.030 |
| GC | +0.05, with 62% (n=42) | +0.48, with 64% (n=42) | +0.42, with 63% (n=41) | 0.436 |
| ES | -0.08, with 50% (n=24) | +0.00, with 42% (n=24) | +0.97, with 62% (n=24) | -0.007 |
| NQ | -0.33, with 36% (n=59) | -0.29, with 36% (n=59) | +0.23, with 53% (n=55) | -0.164 |
| LONG | -0.21, with 44% (n=70) | -0.10, with 43% (n=70) | +0.64, with 59% (n=66) | n/a |
| SHORT | -0.09, with 51% (n=55) | +0.18, with 51% (n=55) | +0.21, with 57% (n=54) | n/a |

Positive means the signal points the way the prior move went. `r(side, prior60)` is Pearson between the side (+1 LONG, -1 SHORT) and the unsigned prior 60-minute return in sigma60 units; it is undefined inside a single-side cohort.

**4b. T1-first rate by tercile of 60-minute alignment**, decided rows only.

| tercile | n | alignment (sigma60) | T1 first | exp entry | z | exp close | z |
| --- | --- | --- | --- | --- | --- | --- | --- |
| against the prior move | 41 | -3.66 to -0.52 | 29% +/-7.1 (n=41) | 17.8 | -1.90 | 17.3 | -2.63 |
| mid | 41 | -0.52 to +0.68 | 39% +/-7.6 (n=41) | 18.7 | -0.87 | 15.9 | -0.69 |
| with the prior move | 43 | +0.71 to +3.38 | 53% +/-7.6 (n=43) | 19.9 | 0.96 | 19.6 | -0.90 |

## 5. After the stop

Forward from the minute the stop was first touched, over the rows whose T1 verdict is STOP_FIRST. `mirror` is the control: the level the same distance past the stop in the adverse direction. A thesis that was right and merely stopped early shows T1 well above mirror; a walk shows them close.

| cohort | stopped n | T1 in 240 | T2 in 240 | mirror in 240 | covers 240 | T1 in 1440 | T2 in 1440 | mirror in 1440 | covers 1440 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ALL | 74 | 54% +/-5.8 (n=74) | 41% +/-5.7 (n=74) | 70% +/-5.3 (n=74) | 74 | 73% +/-5.2 (n=74) | 62% +/-5.6 (n=74) | 82% +/-4.4 (n=74) | 73 |
| GC | 21 | 71% +/-9.9 (n=21) | 62% +/-10.6 (n=21) | 62% +/-10.6 (n=21) | 21 | 86% +/-7.6 (n=21) | 81% +/-8.6 (n=21) | 81% +/-8.6 (n=21) | 20 |
| ES | 13 | 54% +/-13.8 (n=13) | 23% +/-11.7 (n=13) | 69% +/-12.8 (n=13) | 13 | 62% +/-13.5 (n=13) | 38% +/-13.5 (n=13) | 69% +/-12.8 (n=13) | 13 |
| NQ | 40 | 45% +/-7.9 (n=40) | 35% +/-7.5 (n=40) | 75% +/-6.8 (n=40) | 40 | 70% +/-7.2 (n=40) | 60% +/-7.7 (n=40) | 88% +/-5.2 (n=40) | 40 |
| LONG | 43 | 44% +/-7.6 (n=43) | 35% +/-7.3 (n=43) | 74% +/-6.7 (n=43) | 43 | 60% +/-7.5 (n=43) | 53% +/-7.6 (n=43) | 86% +/-5.3 (n=43) | 42 |
| SHORT | 31 | 68% +/-8.4 (n=31) | 48% +/-9.0 (n=31) | 65% +/-8.6 (n=31) | 31 | 90% +/-5.3 (n=31) | 74% +/-7.9 (n=31) | 77% +/-7.5 (n=31) | 31 |

## 6. Entry staleness

Absolute staleness `abs(entry - close) / R`: q1 0.11, median 0.26, q3 0.65, max 14.00 over n=125. Signed staleness is positive when the printed entry sits further along the trade's own direction than the emission-minute close, so positive is a chase and negative is a pullback limit: mean -0.341, median -0.020, so the typical entry is close to the market and the mean is pulled by a long pullback-limit tail.

**6b. Split at the median absolute staleness.**

| half | n | staleness (R) | T1 first | exp entry | z | exp close | z | entry traded through |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fresh half | 62 | 0.00 to 0.25 | 39% +/-6.2 (n=62) | 30.7 | -1.69 | 30.4 | -1.63 | 95% +/-2.7 (n=62) |
| stale half | 63 | 0.26 to 14.00 | 43% +/-6.2 (n=63) | 25.8 | 0.32 | 22.4 | -1.90 | 98% +/-1.6 (n=63) |

Entry never traded through inside 1440 minutes: 4 of 125 (ids 404, 451, 495, 585). **Signals whose emission-minute close already sat outside the printed stop-to-T1 span, so the race was over before it opened: 20 of 125.** 10 were already beyond their own stop and 10 of those 10 are counted as STOP_FIRST; 10 were already beyond their own T1 and 10 of those 10 are counted as a T1 win. Worked example, signal 482, GC LONG at 2026-09-04T14:40:00Z: entry 4481.6, stop 4479.8, T1 4484.6, and the 14:40 bar closed 4475.6, which is 4.2 points below the stop; the 14:41 bar low of 4474.8 books the loss on the first forward minute.

## 7. Runs

A run is consecutive same-product same-side signals each within 120 minutes of the previous one, taken over the per-(product, side) sequence.

| position | n | T1 first | exp entry | z | exp close | z |
| --- | --- | --- | --- | --- | --- | --- |
| first in run | 55 | 38% +/-6.6 (n=55) | 25.8 | -1.32 | 24.5 | -2.28 |
| later in run | 70 | 43% +/-5.9 (n=70) | 30.7 | -0.17 | 28.2 | -1.20 |
| in a run of 2 or more | 104 | 38% +/-4.8 (n=104) | 46.0 | -1.21 | 42.0 | -2.53 |
| singletons | 21 | 52% +/-10.9 (n=21) | 10.5 | 0.21 | 10.8 | -0.37 |

Runs: 55 total, 34 with more than one member, longest 8 signals. Runs of 2 or more in which every member was stopped before T1: **7 of 34**, covering 25 signals.

## 8. Counterfactual geometry, the same side at a different scale

Same side, same minute, entry at the emission-minute close, stop at k x sigma60, targets at 1x and 2x the stop, raced over 1440 minutes by the shipped `score_constructed`. The printed ladder is not used, so this measures the side alone. Each cell is T1-first against a 50% null, then T2-first against 33.3%.

| cohort | k = 1 | k = 1.5 | k = 2 | k = 3 |
| --- | --- | --- | --- | --- |
| ALL | 36% z-3.1 (n=118) / 25% z-2.0 (n=118) | 43% z-1.5 (n=116) / 28% z-1.2 (n=114) | 42% z-1.7 (n=116) / 29% z-0.9 (n=106) | 42% z-1.7 (n=112) / 24% z-2.0 (n=93) |
| GC | 43% z-0.8 (n=37) / 27% z-0.8 (n=37) | 44% z-0.7 (n=36) / 28% z-0.7 (n=36) | 42% z-1.0 (n=36) / 26% z-0.8 (n=34) | 43% z-0.8 (n=35) / 31% z-0.2 (n=32) |
| ES | 38% z-1.2 (n=24) / 29% z-0.4 (n=24) | 50% z0.0 (n=24) / 30% z-0.3 (n=23) | 46% z-0.4 (n=24) / 30% z-0.3 (n=20) | 41% z-0.9 (n=22) / 7% z-2.1 (n=14) |
| NQ | 30% z-3.0 (n=57) / 21% z-2.0 (n=57) | 39% z-1.6 (n=56) / 27% z-1.0 (n=55) | 41% z-1.3 (n=56) / 31% z-0.4 (n=52) | 42% z-1.2 (n=55) / 23% z-1.4 (n=47) |
| LONG | 29% z-3.3 (n=65) / 25% z-1.5 (n=65) | 42% z-1.2 (n=64) / 33% z-0.1 (n=64) | 47% z-0.5 (n=64) / 37% z0.5 (n=60) | 45% z-0.8 (n=64) / 29% z-0.8 (n=56) |
| SHORT | 43% z-1.0 (n=53) / 25% z-1.4 (n=53) | 44% z-0.8 (n=52) / 22% z-1.7 (n=50) | 37% z-1.9 (n=52) / 20% z-2.0 (n=46) | 38% z-1.7 (n=48) / 16% z-2.2 (n=37) |
| pre-deploy | 31% z-3.6 (n=88) / 19% z-2.8 (n=88) | 40% z-1.9 (n=86) / 25% z-1.6 (n=84) | 40% z-1.9 (n=86) / 28% z-1.0 (n=78) | 40% z-1.9 (n=83) / 25% z-1.5 (n=72) |
| post-deploy | 50% z0.0 (n=30) / 40% z0.8 (n=30) | 53% z0.4 (n=30) / 37% z0.4 (n=30) | 50% z0.0 (n=30) / 32% z-0.1 (n=28) | 48% z-0.2 (n=29) / 19% z-1.4 (n=21) |

## Method, deviations and drops

- **Instruments.** `scripts/score_week_signals.py` supplied the signals, the verdicts and the tape query; `episode_outcomes.forward_window` cut every forward slice against the product's own `MarketHoursSpec`; `signal_outcomes.score_constructed` raced measurement 8. Script: `tasks/signal-diagnosis-2026-09-20/decompose.py`.
- **Deviation, added null 2b.** The task specified p = s/(s+t) from the printed entry. That is table 2a. 2b is added because the scored race starts at the emission close, and the two differ by the staleness measured in section 6.
- **Deviation, sigma60.** Only consecutive stored bars exactly one minute apart contribute a change, so a hole in the tape does not enter as one large jump. An estimate needs 30 changes; 0 rows lack sigma60.
- **Deviation, added mirror control in 5**, because a driftless walk also returns to a level after a stop, so the raw come-back rate alone rules nothing in or out. A forward or prior return uses the last stored bar at or before the wanted stamp and is dropped when that bar sits more than 15 minutes away, so a closed market never supplies a stale close; every cell prints its own n.
- **Drops and truncation.** 0 signals excluded from the population. Table 2b excludes the 20 born-decided rows because no ruin probability is defined for them, and those split 10 automatic losses against 10 automatic wins. ES and NQ tape ends 2026-09-18T13:29Z and GC 20:59Z, so a 1440-minute window opened near the end is short; measurement 5 prints how many windows the tape covers, and in measurement 8 the rows excluded as undecided are k=1: 7, k=1.5: 9, k=2: 9, k=3: 13 of 125.

## What the numbers rule in and out

- **Ruled out: the geometry alone explains the loss rate.** The printed ladder expects 56.5 T1 wins of 125 under a driftless walk (2a) and 52.8 of 105 once the null is taken from the price the race starts at (2b). Observed 51 and 41. Geometry accounts for most of the gap from 50%, and the residual is negative, not zero: z -1.01 on 2a and **z -2.43** on 2b.
- **Ruled in: the side is worse than a coin at the scale the stop sits on.** Measurement 8 removes the printed ladder entirely and still returns 36% T1-first at k=1 (z -3.1, n=118) against a 50% null. Sign accuracy of the forward return is 42% at 60 minutes (n=122) and the mean signed return is -0.47 sigma60, falling to -0.83 at 240 minutes.
- **Ruled out: the thesis was right and the stop was too tight.** After a stop, the tape reaches the adverse mirror level more often than it reaches T1: 70% against 54% within 240 minutes and 82% against 73% within 1440, n=74. The come-back is real and the continuation against the signal is larger.
- **Ruled in: a timing defect in construction, and it is not small.** 20 of 125 signals printed geometry the market had already passed at the emission minute, 10 beyond their own stop and 10 beyond their own T1. All 10 of the first group are recorded as losses and all 10 of the second as T1 wins, so this both manufactures losses and flatters the win column.
- **Ruled in: direction against the prior move is where the loss concentrates.** T1-first runs 29% (n=41), 39% (n=41), 53% (n=43) across terciles of 60-minute alignment, and the against-the-move tercile is z -2.63 against its own null. NQ fires against the prior 60-minute move on 64% of signals and is the worst cohort everywhere (2b z -2.77, counterfactual k=1 30%); GC aligns with it on 64% and is the only product at its null.
- **Ruled out: re-emission and stale entries as the driver.** Later-in-run signals hit T1 43% (n=70) against 38% for first-in-run (n=55), and only 7 of 34 multi-signal runs lost every member. The stale half of the entry distribution hits T1 43% against 39% for the fresh half, and 121 of 125 entries were traded through inside 1440 minutes.
- **Not settled: the era.** Post-deploy is at its null on every measure (2b z -0.03, counterfactual k=1 50%, 240-minute mean +0.19 sigma60) where pre-deploy is well below it (2b z -2.82, k=1 31%, -1.13 sigma60). n=30 post against 95 pre, and the post window carries the truncated ES and NQ tape, so this is a difference worth re-measuring rather than a demonstrated change.

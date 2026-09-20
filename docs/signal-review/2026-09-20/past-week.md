# Past-week signal forensic, the 30 constructed signals since the 09-14 deploy

Population: every constructed signal with `generated_at >= 2026-09-14T16:35:00Z`, the deploy
boundary. n = 30: GC 20, NQ 7, ES 3, ids 549 to 590. 13 reached T1 before the stop and 17 were
stopped first. All 10 ES and NQ rows were emitted on the Monday evening, so this is not a weekly
sample of three products. Every figure is printed as a count over its n.

## What the deploy changed

The image was built 2026-09-14T16:34:44Z from `af81482a`, containers created 16:34:57Z. The
image before it was built 2026-09-13T19:19:38Z from `4063a247`, with a 40-minute intermediate
image at 15:54Z from `434905ec`. `4063a247..af81482a` is 154 commits; these touch emission.

| commit | decision | what it changes |
| --- | --- | --- |
| 7770a8fc | D565/D566 | `BiasLedger.filing_side()` flips a PROMOTED BREAK_ACCEPT to the opposite case, so an episode files its evidence for the other side |
| 637f37e2, 45cd5cb8, c3e067f2, 9a3332ad | - | expiration-ledger settle: a stale ledger also withholds its largest block, SETTLED is re-decided at read time rather than from a poll ratio, a stampless front settles at the cash close, and a settle overrides a lower gamma reason. All four change what the options dimension sees |
| add100a9 + a688dd2e | - | narrative shadow envelope recorded on the mech row; recording only, no emission arm reads it |

`config/` and `skills/` ship without a rebuild and both are unchanged: `git log 4063a247..af81482a -- config skills` and `git log af81482a..HEAD -- config skills` each return 0.

## Per-signal forensic (n = 30)

| id | UTC | P | sd | tier | L/S | votes | regime | rules | conv | net | close | entry | stop | T1 | born | stop/s60 | prior60 | run | path (min) | f60 | f240 | T1 post | mirror post |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 549 | 09-14 17:10 | ES | S | LOW | 0.0/1.0 | LNSNNd | REV_TOP | R3/R8s | WEAK | 1.25 | 7640.75 | 7642 | 7644.25 | 7639.5 | - | 0.15 | -0.66 | 1/3 | stop@2, T1@4, T2@5, T3@115 | 0.02 | 0.56 | Y | - |
| 550 | 09-14 17:20 | ES | S | LOW | 0.0/1.0 | LNSNNd | REV_TOP | R3/R8s | WEAK | 1.25 | 7639 | 7636.5 | 7637.76 | 7634 | Y | 0.08 | -0.02 | 2/3 | stop@1, T1@106, T2@108, T3@150 | -0.00 | n/a | Y | Y |
| 551 | 09-14 17:40 | ES | S | LOW | 0.0/1.0 | LNSNNd | REV_TOP | R3/R8s | WEAK | 2.25 | 7644.25 | 7644.25 | 7646.25 | 7641.75 | - | 0.13 | -0.44 | 3/3 | T1@2, T2@19, T3@25 | 0.25 | n/a |  |  |
| 552 | 09-14 17:40 | NQ | S | LOW | 0.0/1.0 | LNSdNd | REV_TOP | R3/R8s | WEAK | 2.25 | 29281.8 | 29280.2 | 29286 | 29261.5 | - | 0.07 | -0.95 | 7/8 | stop@5, T1@42, T2@47, T3@80 | 0.05 | n/a | Y | - |
| 553 | 09-14 18:00 | NQ | S | LOW | 0.0/1.0 | LNSdNd | REV_TOP | R3/R8s | WEAK | 2.25 | 29284.2 | 29280.5 | 29301 | 29260 | - | 0.26 | -0.28 | 8/8 | T1@25, T2@66, T3@82 | 0.43 | 1.37 |  |  |
| 554 | 09-14 18:10 | NQ | L | LOW | 2.0/0.0 | LNLNNd | CONT_UP | R5 | WEAK | 3.25 | 29283 | 29285.5 | 29284 | 29304.2 | Y | 0.02 | 0.43 | 1/5 | stop@1 | -0.62 | -1.53 | - | Y |
| 555 | 09-14 18:30 | NQ | L | LOW | 2.0/0.0 | LNLNNd | CONT_UP | R5 | WEAK | 3.25 | 29265.2 | 29261 | 29259 | 29279.8 | - | 0.03 | -0.25 | 2/5 | stop@1, T1@7, T2@7 | -0.55 | -1.35 | Y | Y |
| 556 | 09-14 18:50 | NQ | L | LOW | 2.0/0.0 | LNLNNd | CONT_UP | R5 | WEAK | 3.25 | 29267.2 | 29271.5 | 29259 | 29290.2 | - | 0.18 | -0.28 | 3/5 | stop@5 | -0.93 | -1.40 | - | Y |
| 557 | 09-14 19:10 | NQ | L | LOW | 1.0/0.0 | LNNNNd | CONT_UP | - | WEAK | 3.25 | 29235.5 | 29235.2 | 29174 | 29296.5 | - | 1.00 | -0.78 | 4/5 | stop@45 | -1.29 | -1.19 | - | - |
| 559 | 09-14 20:00 | NQ | L | LOW | 1.0/0.0 | LNNNNd | CONT_UP | - | WEAK | 2.25 | 29159 | 29153 | 29149 | 29171.8 | - | 0.08 | -1.73 | 5/5 | T1@30, T2@30, T3@30, stop@245 | 0.66 | 0.16 | Y | Y |
| 560 | 09-14 20:10 | GC | S | LOW | 1.0/2.0 | SNLSNd | CONT_DOWN | - | MODE | 3.00 | 4327.4 | 4326.5 | 4332.2 | 4320.8 | - | 0.64 | 1.92 | 1/2 | stop@9, T1@692, T2@710, T3@713 | -1.42 | 0.16 | - | Y |
| 561 | 09-14 20:30 | GC | S | LOW | 1.0/2.0 | SNLSNd | CONT_DOWN | - | MODE | 3.00 | 4338.8 | 4337.5 | 4346.2 | 4328.8 | - | 1.04 | -0.25 | 2/2 | T1@170, stop@303, T2@682, T3@692 | n/a | 1.36 | - | - |
| 562 | 09-15 06:20 | GC | S | LOW | 1.0/2.0 | SNLSNd | CONT_DOWN | - | MODE | 3.00 | 4328.9 | 4330 | 4333.2 | 4326.8 | - | 0.39 | 1.35 | 1/1 | T1@12, stop@25, T2@81, T3@91 | -0.15 | 1.99 | Y | - |
| 566 | 09-15 16:10 | GC | S | MED | 0.0/2.0 | LNSSNd | REV_TOP | R3/R8s | MODE | 4.00 | 4329.9 | 4330.7 | 4338.2 | 4323.2 | - | 0.53 | -0.52 | 1/2 | stop@23, T1@437, T2@525 | -0.36 | -0.51 | - | - |
| 567 | 09-15 17:00 | GC | S | MED | 0.0/2.0 | LNSSNd | REV_TOP | R3/R8s | MODE | 4.00 | 4336.3 | 4335.6 | 4340.2 | 4331 | - | 0.34 | -0.46 | 2/2 | T1@5, stop@72, T2@362, T3@416 | 0.09 | 0.22 | - | Y |
| 568 | 09-15 23:20 | GC | S | LOW | 1.0/2.0 | SSLSdd | CONT_DOWN | - | MODE | 2.50 | 4327.2 | 4326.9 | 4331.2 | 4322.6 | - | 0.73 | 0.90 | 1/1 | T1@8, T2@94, stop@125, T3@1155 | 0.32 | -8.75 | Y | Y |
| 569 | 09-16 01:50 | GC | S | LOW | 1.0/2.0 | SNLSNd | CONT_DOWN | - | MODE | 2.50 | 4325 | 4327.4 | 4332.2 | 4322.6 | - | 0.56 | -0.45 | 1/1 | T1@6, stop@21, T2@1005, T3@1006 | -3.66 | -5.27 | - | Y |
| 570 | 09-16 03:10 | GC | L | LOW | 2.0/1.0 | LLLSNd | CONT_UP | R8s | MODE | 4.00 | 4367.8 | 4367.4 | 4357.9 | 4376.9 | - | 0.85 | 3.38 | 1/1 | T1@3, T2@419, T3@603, stop@891 | -0.01 | 0.50 | Y | Y |
| 571 | 09-16 04:10 | GC | S | MED | 0.0/2.0 | SNSNNd | CONT_DOWN | - | MODE | 4.00 | 4367.7 | 4367.1 | 4376.2 | 4358 | - | 0.78 | 0.01 | 1/1 | stop@173, T1@831, T2@847, T3@862 | 0.45 | 0.26 | - | Y |
| 577 | 09-16 14:10 | GC | S | MED | 0.0/3.0 | SNSSNd | CONT_DOWN | R5 | MODE | 6.00 | 4376.4 | 4371.2 | 4376.2 | 4366.2 | Y | 0.44 | 1.33 | 1/4 | stop@1, T1@231, T2@231, T3@232 | -1.92 | 0.53 | Y | Y |
| 578 | 09-16 14:20 | GC | S | MED | 0.0/3.0 | SNSSNd | CONT_DOWN | R5 | MODE | 6.00 | 4374.6 | 4374.2 | 4380.2 | 4368.2 | - | 0.53 | 1.42 | 2/4 | stop@10, T1@221, T2@221, T3@222 | -1.60 | 1.11 | Y | Y |
| 579 | 09-16 14:40 | GC | S | MED | 0.0/3.0 | SNSSNd | CONT_DOWN | R5 | MODE | 5.00 | 4383.6 | 4382.7 | 4388.2 | 4377.2 | - | 0.48 | 0.22 | 3/4 | stop@5, T1@201, T2@201, T3@201 | -0.76 | 4.76 | Y | Y |
| 580 | 09-16 14:50 | GC | S | LOW | 0.0/3.0 | SNSSNd | CONT_DOWN | R5 | MODE | 3.50 | 4395.3 | 4392.4 | 4400.2 | 4384.6 | - | 0.67 | -0.89 | 4/4 | stop@19, T1@40, T2@191, T3@191 | 0.15 | 5.70 | Y | - |
| 584 | 09-17 02:10 | GC | L | MED | 2.0/0.0 | LLLNdd | CONT_UP | - | MODE | 4.00 | 4327.4 | 4325.4 | 4316.8 | 4334 | - | 0.58 | -0.76 | 1/2 | stop@43, T1@92, T2@225, T3@259 | -0.28 | 1.49 | Y | - |
| 585 | 09-17 03:00 | GC | L | MED | 2.0/0.0 | LLLNdd | CONT_UP | - | MODE | 4.00 | 4316.9 | 4315.2 | 4306.8 | 4323.6 | - | 0.54 | -1.32 | 2/2 | T1@7, T2@38, T3@173 | 1.04 | 2.10 |  |  |
| 586 | 09-17 09:10 | GC | S | MED | 0.0/2.0 | SNSNdd | CONT_DOWN | - | MODE | 4.00 | 4357.2 | 4354 | 4360.2 | 4347.8 | - | 0.56 | 0.62 | 1/1 | T1@17, stop@101 | 0.71 | -4.14 | - | Y |
| 587 | 09-17 13:10 | GC | S | LOW | 0.0/1.0 | NNSNNd | REV_TOP | R3/R8s | WEAK | 2.75 | 4403.3 | 4406.6 | 4413.3 | 4400.2 | - | 0.45 | -0.80 | 1/1 | stop@8, T1@31, T2@107, T3@376 | -0.92 | 0.05 | Y | - |
| 588 | 09-18 04:10 | GC | L | MED | 2.0/0.0 | LNLNdd | CONT_UP | - | MODE | 5.00 | 4398.7 | 4398.3 | 4391.8 | 4404.8 | - | 0.60 | 1.35 | 1/3 | stop@10, T1@34, T2@88, T3@94 | 0.71 | 3.18 | Y | - |
| 589 | 09-18 04:30 | GC | L | MED | 2.0/0.0 | LNLNdd | CONT_UP | - | MODE | 5.00 | 4398.5 | 4396.9 | 4391.8 | 4402 | - | 0.49 | 1.74 | 2/3 | T1@13, T2@30, T3@68, stop@547 | 0.46 | 2.78 | Y | Y |
| 590 | 09-18 05:40 | GC | L | MED | 3.0/0.0 | LNLLdd | CONT_UP | - | STRO | 6.00 | 4412.2 | 4412.3 | 4407.8 | 4416.8 | - | 0.44 | 1.31 | 3/3 | T1@4, T2@20, T3@21, stop@400 | 2.28 | 0.91 | - | Y |

Votes are svi, cumulative_delta, liquidity, options, large_trades, volume_profile: `L` long, `S` short,
`N` neutral, `d` degraded. `L/S` is the panel's long and short alignment score, `born` an emission-minute
close already outside the printed stop-to-T1 span, `s` a suspended rule. The four sigma60 columns use the
60-minute deviation of the prior 240 one-minute closes, signed so positive is the signal's own way. The
last two columns are blank unless the row stopped: within 240 minutes of a stop, price reached T1 on 16/27
and the stop's mirror through the entry on 17/27.

## Loss mechanisms

| mechanism | stop first (n=17) | T1 then stop (n=5) | T1 first (n=13) |
| --- | --- | --- | --- |
| against prior 60-min move | 10/17 (549, 550, 552, 555, 556, 557, 566, 580, 584, 587) | 3/5 (561, 567, 569) | 7/13 (551, 553, 559, 561, 567, 569, 585) |
| later in a run of 2+ | 8/17 (550, 552, 555, 556, 557, 578, 579, 580) | 2/5 (561, 567) | 8/13 (551, 553, 559, 561, 567, 585, 589, 590) |
| born decided | 3/17 (550, 554, 577) | 0/5 | 0/13 |
| stop < 0.5 sigma60 | 9/17 (549, 550, 552, 554, 555, 556, 577, 579, 587) | 2/5 (562, 567) | 7/13 (551, 553, 559, 562, 567, 589, 590) |
| WEAK conviction | 8/17 (549, 550, 552, 554, 555, 556, 557, 587) | 0/5 | 3/13 (551, 553, 559) |
| n_agree <= 1 | 5/17 (549, 550, 552, 557, 587) | 0/5 | 3/13 (551, 553, 559) |

The T1-then-stop column is a subset of the T1-first column. No mechanism separates the two outcomes:
the widest gap is WEAK conviction at 8/17 against 3/13, 11 rows in all, and born-decided is the only
one-sided one at 3/17 against 0/13, which is 3 rows. Two further candidates are flat: no row had two
or fewer live dimensions (0/30), and a dimension opposed the side on 5/17 against 8/13.

## The five T1-then-stop GC shorts

| id | UTC | P | side | MFE (R) | T1 at (min) | T1 to stop (min) | MFE / T2 distance | T2 first |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 561 | 09-14 20:30 | GC | SHORT | 1.57 | 170 | 133 | 0.79 | - |
| 562 | 09-15 06:20 | GC | SHORT | 1.28 | 12 | 13 | 0.64 | - |
| 567 | 09-15 17:00 | GC | SHORT | 1.11 | 5 | 67 | 0.55 | - |
| 569 | 09-16 01:50 | GC | SHORT | 1.67 | 6 | 15 | 0.83 | - |
| 586 | 09-17 09:10 | GC | SHORT | 1.65 | 17 | 84 | 0.82 | - |

All five are GC shorts, and they are exactly the T1-first rows that never reached T2. Maximum favourable
excursion runs 1.11R to 1.67R, or 0.55 to 0.83 of the distance to T2, so none approached T2 before
reversing; the T1 touch to the stop runs 13 to 133 minutes. The scorer's paths show 10 of the 13 T1-first
rows touching the stop eventually, but the other five (559, 568, 570, 589, 590) reached T2 first.

## The breakeven counterfactual on the 13 T1-first rows

| outcome with the stop moved to entry at the T1 touch | n (of 13) | ids |
| --- | --- | --- |
| scratched at breakeven before T2 | 10 | 551, 553, 561, 562, 567, 568, 569, 570, 586, 590 |
| still running to T2 or beyond | 3 | 559, 585, 589 |
| as shipped: reached T2 (7 of them reached T3) before the stop | 8 | 551, 553, 559, 568, 570, 585, 589, 590 |

Moving the stop to entry at the T1 touch scratches 10 of the 13, including 7 of the 8 that reached T2 and 6 of the 7 that reached T3, so on this window the rule costs more than it saves.

## Emission funnel since the deploy

| day (UTC) | ES emitted | ES no-signal | NQ emitted | NQ no-signal | GC emitted | GC gated | GC no-signal |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-09-14 | 4 | 28 | 11 | 21 | 3 | 0 | 30 |
| 2026-09-15 | 0 | 112 | 0 | 112 | 4 | 4 | 105 |
| 2026-09-16 | 0 | 136 | 0 | 136 | 7 | 2 | 128 |
| 2026-09-17 | 0 | 136 | 0 | 136 | 4 | 6 | 127 |
| 2026-09-18 | 0 | 72 | 0 | 72 | 3 | 6 | 104 |

| product | panel names a side | directive names a side | MECH_WAIT | MECH_POSITION_OPEN | MECH_BIAS_INVALID | SCORE_BELOW_FLOOR | H4_RISK_UNDER_MIN_T1 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GC | 76/103 | 18/103 | 419 | 68 | 13 | 12 | 6 |
| ES | 35/102 | 1/102 | 472 | 2 | 10 | 0 | 0 |
| NQ | 11/102 | 3/102 | 455 | 7 | 15 | 0 | 0 |

| dimension (of 103 GC, 102 ES, 102 NQ findings) | GC degraded | ES degraded | NQ degraded | commonest reason |
| --- | --- | --- | --- | --- |
| volume_profile | 103 | 102 | 102 | developing_va_unimplemented |
| svi | 18 | 83 | 86 | stale_clock |
| options | 12 | 27 | 82 | hedging_data_stale |
| large_trades | 24 | 26 | 8 | absorption_at_levels_absent |

ES and NQ emitted on 09-14 only and then nothing for four days, and they are not refused at the emission
scorer: every ES and NQ refusal is `MECH_WAIT` and neither has a single `GATED` row, so the directive
never names a side and the emission arms are never reached. The directive is the choke point rather than
the score floor: of the panels that do name a side it converts 1 of 35 on ES, 3 of 11 on NQ, 18 of 76 on GC. R6, chop or rotation inside value,
is the commonest rule on all three (GC 29, ES 22, NQ 25). The inputs that most often go missing are svi on
ES and NQ (`stale_clock`, 78/102 and 81/102 against 14/103 on GC) and options on NQ
(`hedging_data_stale`, 82/102); `cumulative_delta` and `liquidity` are degraded on 15 to 24 cycles
per product. GC's losses are a different shape: 68 `MECH_POSITION_OPEN` refusals and 18 `GATED`
rows. Directives are sampled at a lower cadence than attempts, so these tables are not one funnel.

## Episode emissions in the same window (n = 13)

| id | UTC | P | side | code | fwd60 sig | fwd240 sig |
| --- | --- | --- | --- | --- | --- | --- |
| 558 | 09-14 19:55 | ES | SHORT | EP140926NY3 | -0.47 | -0.05 |
| 563 | 09-15 14:40 | ES | SHORT | EP150926NY1 | -0.56 | -0.25 |
| 564 | 09-15 14:51 | ES | SHORT | EP150926NY2 | -0.67 | -0.59 |
| 565 | 09-15 14:52 | ES | SHORT | EP150926NY3 | -0.57 | -0.55 |
| 572 | 09-16 13:29 | ES | SHORT | EP160926NY1 | 0.62 | -0.59 |
| 573 | 09-16 13:31 | ES | SHORT | EP160926NY2 | 0.39 | -0.39 |
| 574 | 09-16 13:47 | NQ | SHORT | EP160926NY1 | -0.28 | 0.09 |
| 575 | 09-16 13:52 | ES | SHORT | EP160926NY3 | 0.39 | 0.45 |
| 576 | 09-16 14:09 | NQ | SHORT | EP160926NY2 | -1.41 | -0.88 |
| 581 | 09-16 15:52 | GC | SHORT | EP160926NY1 | 0.84 | 6.75 |
| 582 | 09-16 23:45 | GC | SHORT | EP160926SYD1 | -1.33 | -1.93 |
| 583 | 09-17 00:10 | GC | SHORT | EP170926ASIA1 | -1.89 | -1.44 |
| 591 | 09-18 14:15 | GC | LONG | EP180926NY1 | -0.01 | 2.88 |

Signed against each emission's own side: ALL 4/13 right, mean -0.38 sigma60 at 60 minutes and 4/13 right, mean +0.27 sigma60 at 240; LONG 0/1 right, mean -0.01 sigma60 at 60 minutes and 1/1 right, mean +2.88 sigma60 at 240; SHORT 4/12 right, mean -0.41 sigma60 at 60 minutes and 3/12 right, mean +0.05 sigma60 at 240.

## What I could not measure

- **High-impact release membership.** Not measured in this leg, and the reason first written here
  was a false negative: the calendar is `src/booksmart/news/calendar.py` over
  `booksmart_data.news_items`, which a table-name regex of `calend|econ|event|release|macro` does
  not match. `past-week-diagnosis.md` carries the measurement.
- **ES and NQ past 09-18T13:29Z**, where the U6 contracts expired and the tape ends. No row here is
  truncated by it, since all 10 ES and NQ rows are dated 09-14.
- **Three 240-minute forward windows** print `n/a`: 550, 551, and 552. Row 561 is the same at 60.

## What this window shows and what it cannot

The 30 rows split 13 to 17 on T1 against the stop, which is where a 1R stop and a 1R first target put a
coin. No mechanism in the table separates the winners from the losers: every candidate the brief named
appears on both sides at similar counts, and signed forward returns at 60 and 240 minutes are scattered
either side of zero in both cohorts. The five named GC shorts did give back 1.1R to 1.7R and a breakeven
stop would have caught all five, but the same rule scratches 10 of the 13 winners.

What it cannot show is whether the deploy changed anything. n = 30 over four trading days, 20 of them one
product and 10 of them one evening; a 13/30 T1 count has a standard error near 0.09, so it is consistent
with anything from roughly 0.25 to 0.62, which spans both the null and any effect worth deploying for.
The funnel is the part that is not sample-limited: ES and NQ produced 927 `MECH_WAIT` refusals and
0 `GATED` rows in four days, read at n = 927 rather than at n = 30.

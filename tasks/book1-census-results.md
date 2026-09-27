# BOOK-1 failed-auction census

## 1. Run

| item | value |
|---|---|
| commit | 7274d856fed9de5527577b2267a9af24d328a67a |
| started (UTC) | 2026-09-25T12:28:32+00:00 |
| ended (UTC) | 2026-09-25T12:29:16+00:00 |
| wall seconds | 45 |
| statement_timeout | 2min |
| span ES | 2026-06-01 to 2026-09-24 |
| span NQ | 2026-06-01 to 2026-09-24 |
| span GC | 2026-04-01 to 2026-09-24 |
| START | {'ES': datetime.date(2026, 6, 1), 'NQ': datetime.date(2026, 6, 1), 'GC': datetime.date(2026, 4, 1)} |
| SYSTEM_ERA | 2026-08-25 |
| GATE_TICKS | {'ES': 1.6, 'GC': 5.0, 'NQ': 12.5} |
| BREAK_BAND_TICKS | {'ES': 18, 'GC': 40, 'NQ': 95} |
| ZONE_TICKS | {'ES': 16, 'GC': 20, 'NQ': 60} |
| EPISODE_MATCH_TICKS | 4 |
| EPISODE_MATCH_S | 900 |
| JOIN_S | 3600 |
| SCAN_BARS | 30 |
| PIT_WINDOW | (datetime.time(8, 20), datetime.time(13, 30)) |
| COVERAGE_MIN | 0.95 |
| FIRST_MIN_N | 10 |
| Z_99 | 2.5758 |
| PERMUTATIONS | 10000 |
| SEED | 20260925 |
| RECLAIM_WINDOW_BARS | 3 |
| RECLAIM_WINDOW_S | 600.0 |
| CONFIRMATION_DEADLINE_S | 300.0 |

## 2. Days

### ES

Trading days: 83.

Contract changes: 2026-09-18 ESU6 to ESZ6.

Short days (RTH coverage under 0.95), n=7: 2026-06-01, 2026-06-02, 2026-06-03, 2026-06-04, 2026-06-19, 2026-07-15, 2026-07-31.

### NQ

Trading days: 83.

Contract changes: 2026-09-18 NQU6 to NQZ6.

Short days (RTH coverage under 0.95), n=6: 2026-06-01, 2026-06-02, 2026-06-03, 2026-06-04, 2026-06-19, 2026-07-15.

### GC

Trading days: 126.

Contract changes: 2026-05-27 GCM6 to GCQ6, 2026-08-03 GCQ6 to GCZ6.

Short days (RTH coverage under 0.95), n=5: 2026-06-19, 2026-07-13, 2026-07-14, 2026-07-30, 2026-07-31.

## 3. References

### ES

| reference | days live | days None | None days |
|---|---|---|---|
| prior_rth_high | 73 | 10 | (ten or more) |
| prior_rth_low | 73 | 10 | (ten or more) |
| overnight_high | 73 | 10 | (ten or more) |
| overnight_low | 73 | 10 | (ten or more) |
| prior_day_high | 70 | 13 | (ten or more) |
| prior_day_low | 70 | 13 | (ten or more) |
| prior_week_high | 63 | 20 | (ten or more) |
| prior_week_low | 63 | 20 | (ten or more) |

Around each contract change:

| trading day | contract | references None |
|---|---|---|
| 2026-09-17 | ESU6 | - |
| 2026-09-18 | ESZ6 | prior_rth_high, prior_rth_low, overnight_high, overnight_low, prior_day_high, prior_day_low, prior_week_high, prior_week_low |
| 2026-09-21 | ESZ6 | prior_day_high, prior_day_low, prior_week_high, prior_week_low |

### NQ

| reference | days live | days None | None days |
|---|---|---|---|
| prior_rth_high | 74 | 9 | 2026-06-01, 2026-06-02, 2026-06-03, 2026-06-04, 2026-06-05, 2026-06-22, 2026-07-06, 2026-07-17, 2026-09-18 |
| prior_rth_low | 74 | 9 | 2026-06-01, 2026-06-02, 2026-06-03, 2026-06-04, 2026-06-05, 2026-06-22, 2026-07-06, 2026-07-17, 2026-09-18 |
| overnight_high | 70 | 13 | (ten or more) |
| overnight_low | 70 | 13 | (ten or more) |
| prior_day_high | 69 | 14 | (ten or more) |
| prior_day_low | 69 | 14 | (ten or more) |
| prior_week_high | 58 | 25 | (ten or more) |
| prior_week_low | 58 | 25 | (ten or more) |

Around each contract change:

| trading day | contract | references None |
|---|---|---|
| 2026-09-17 | NQU6 | overnight_high, overnight_low |
| 2026-09-18 | NQZ6 | prior_rth_high, prior_rth_low, overnight_high, overnight_low, prior_day_high, prior_day_low, prior_week_high, prior_week_low |
| 2026-09-21 | NQZ6 | prior_day_high, prior_day_low, prior_week_high, prior_week_low |

### GC

| reference | days live | days None | None days |
|---|---|---|---|
| prior_rth_high | 119 | 7 | 2026-05-26, 2026-06-22, 2026-07-06, 2026-07-14, 2026-07-15, 2026-07-31, 2026-08-03 |
| prior_rth_low | 119 | 7 | 2026-05-26, 2026-06-22, 2026-07-06, 2026-07-14, 2026-07-15, 2026-07-31, 2026-08-03 |
| pit_high | 119 | 7 | 2026-05-26, 2026-06-22, 2026-07-06, 2026-07-14, 2026-07-15, 2026-07-31, 2026-08-03 |
| pit_low | 119 | 7 | 2026-05-26, 2026-06-22, 2026-07-06, 2026-07-14, 2026-07-15, 2026-07-31, 2026-08-03 |
| overnight_high | 121 | 5 | 2026-07-13, 2026-07-14, 2026-07-29, 2026-07-30, 2026-07-31 |
| overnight_low | 121 | 5 | 2026-07-13, 2026-07-14, 2026-07-29, 2026-07-30, 2026-07-31 |
| prior_day_high | 120 | 6 | 2026-06-22, 2026-07-14, 2026-07-15, 2026-07-30, 2026-07-31, 2026-08-03 |
| prior_day_low | 120 | 6 | 2026-06-22, 2026-07-14, 2026-07-15, 2026-07-30, 2026-07-31, 2026-08-03 |
| prior_week_high | 108 | 18 | (ten or more) |
| prior_week_low | 108 | 18 | (ten or more) |

Around each contract change:

| trading day | contract | references None |
|---|---|---|
| 2026-05-26 | GCM6 | prior_rth_high, prior_rth_low, pit_high, pit_low |
| 2026-05-27 | GCQ6 | prior_week_high, prior_week_low |
| 2026-05-28 | GCQ6 | prior_week_high, prior_week_low |
| 2026-07-31 | GCQ6 | prior_rth_high, prior_rth_low, pit_high, pit_low, overnight_high, overnight_low, prior_day_high, prior_day_low |
| 2026-08-03 | GCZ6 | prior_rth_high, prior_rth_low, pit_high, pit_low, prior_day_high, prior_day_low, prior_week_high, prior_week_low |
| 2026-08-04 | GCZ6 | prior_week_high, prior_week_low |

## 4. Penetration counts

### ES (sessions=83)

| reference | level | probes | failed | first failed | first per session |
|---|---|---|---|---|---|
| prior_rth_high | one_tick | 438 | 282 | 36 | 0.434 |
| prior_rth_high | gate | 343 | 199 | 35 | 0.422 |
| prior_rth_high | double_gate | 213 | 99 | 27 | 0.325 |
| prior_rth_high | break_band | 22 | 5 | 5 | 0.060 |
| prior_rth_low | one_tick | 417 | 257 | 35 | 0.422 |
| prior_rth_low | gate | 327 | 183 | 34 | 0.410 |
| prior_rth_low | double_gate | 203 | 91 | 25 | 0.301 |
| prior_rth_low | break_band | 23 | 4 | 4 | 0.048 |
| overnight_high | one_tick | 291 | 197 | 35 | 0.422 |
| overnight_high | gate | 239 | 150 | 32 | 0.386 |
| overnight_high | double_gate | 167 | 93 | 29 | 0.349 |
| overnight_high | break_band | 22 | 10 | 10 | 0.120 |
| overnight_low | one_tick | 363 | 250 | 34 | 0.410 |
| overnight_low | gate | 300 | 190 | 33 | 0.398 |
| overnight_low | double_gate | 213 | 121 | 32 | 0.386 |
| overnight_low | break_band | 19 | 5 | 5 | 0.060 |
| prior_day_high | one_tick | 348 | 223 | 26 | 0.313 |
| prior_day_high | gate | 280 | 161 | 25 | 0.301 |
| prior_day_high | double_gate | 164 | 79 | 21 | 0.253 |
| prior_day_high | break_band | 20 | 4 | 4 | 0.048 |
| prior_day_low | one_tick | 307 | 187 | 31 | 0.373 |
| prior_day_low | gate | 253 | 142 | 30 | 0.361 |
| prior_day_low | double_gate | 161 | 72 | 23 | 0.277 |
| prior_day_low | break_band | 17 | 5 | 5 | 0.060 |
| prior_week_high | one_tick | 112 | 68 | 9 | 0.108 |
| prior_week_high | gate | 85 | 43 | 9 | 0.108 |
| prior_week_high | double_gate | 52 | 20 | 8 | 0.096 |
| prior_week_high | break_band | 7 | 0 | 0 | 0.000 |
| prior_week_low | one_tick | 219 | 138 | 14 | 0.169 |
| prior_week_low | gate | 165 | 94 | 13 | 0.157 |
| prior_week_low | double_gate | 101 | 48 | 13 | 0.157 |
| prior_week_low | break_band | 10 | 3 | 3 | 0.036 |

### NQ (sessions=83)

| reference | level | probes | failed | first failed | first per session |
|---|---|---|---|---|---|
| prior_rth_high | one_tick | 624 | 410 | 35 | 0.422 |
| prior_rth_high | gate | 403 | 217 | 35 | 0.422 |
| prior_rth_high | double_gate | 270 | 123 | 29 | 0.349 |
| prior_rth_high | break_band | 44 | 12 | 10 | 0.120 |
| prior_rth_low | one_tick | 648 | 434 | 37 | 0.446 |
| prior_rth_low | gate | 424 | 240 | 36 | 0.434 |
| prior_rth_low | double_gate | 287 | 141 | 32 | 0.386 |
| prior_rth_low | break_band | 52 | 13 | 9 | 0.108 |
| overnight_high | one_tick | 266 | 168 | 25 | 0.301 |
| overnight_high | gate | 193 | 99 | 25 | 0.301 |
| overnight_high | double_gate | 139 | 55 | 22 | 0.265 |
| overnight_high | break_band | 24 | 3 | 3 | 0.036 |
| overnight_low | one_tick | 360 | 254 | 35 | 0.422 |
| overnight_low | gate | 264 | 162 | 35 | 0.422 |
| overnight_low | double_gate | 189 | 102 | 29 | 0.349 |
| overnight_low | break_band | 50 | 13 | 10 | 0.120 |
| prior_day_high | one_tick | 459 | 287 | 30 | 0.361 |
| prior_day_high | gate | 317 | 164 | 29 | 0.349 |
| prior_day_high | double_gate | 190 | 79 | 24 | 0.289 |
| prior_day_high | break_band | 28 | 7 | 6 | 0.072 |
| prior_day_low | one_tick | 610 | 409 | 30 | 0.361 |
| prior_day_low | gate | 388 | 209 | 27 | 0.325 |
| prior_day_low | double_gate | 258 | 113 | 25 | 0.301 |
| prior_day_low | break_band | 47 | 12 | 9 | 0.108 |
| prior_week_high | one_tick | 48 | 29 | 3 | 0.036 |
| prior_week_high | gate | 24 | 7 | 3 | 0.036 |
| prior_week_high | double_gate | 14 | 3 | 2 | 0.024 |
| prior_week_high | break_band | 1 | 0 | 0 | 0.000 |
| prior_week_low | one_tick | 376 | 264 | 18 | 0.217 |
| prior_week_low | gate | 223 | 129 | 18 | 0.217 |
| prior_week_low | double_gate | 129 | 68 | 17 | 0.205 |
| prior_week_low | break_band | 17 | 6 | 6 | 0.072 |

### GC (sessions=126)

| reference | level | probes | failed | first failed | first per session |
|---|---|---|---|---|---|
| prior_rth_high | one_tick | 1027 | 696 | 73 | 0.579 |
| prior_rth_high | gate | 741 | 440 | 72 | 0.571 |
| prior_rth_high | double_gate | 496 | 257 | 66 | 0.524 |
| prior_rth_high | break_band | 75 | 25 | 20 | 0.159 |
| prior_rth_low | one_tick | 1127 | 750 | 77 | 0.611 |
| prior_rth_low | gate | 816 | 470 | 75 | 0.595 |
| prior_rth_low | double_gate | 542 | 261 | 68 | 0.540 |
| prior_rth_low | break_band | 91 | 28 | 23 | 0.183 |
| pit_high | one_tick | 857 | 582 | 67 | 0.532 |
| pit_high | gate | 606 | 361 | 66 | 0.524 |
| pit_high | double_gate | 400 | 200 | 59 | 0.468 |
| pit_high | break_band | 60 | 16 | 16 | 0.127 |
| pit_low | one_tick | 1082 | 714 | 75 | 0.595 |
| pit_low | gate | 778 | 446 | 74 | 0.587 |
| pit_low | double_gate | 510 | 242 | 69 | 0.548 |
| pit_low | break_band | 76 | 24 | 19 | 0.151 |
| overnight_high | one_tick | 420 | 284 | 45 | 0.357 |
| overnight_high | gate | 310 | 187 | 44 | 0.349 |
| overnight_high | double_gate | 203 | 102 | 37 | 0.294 |
| overnight_high | break_band | 39 | 19 | 13 | 0.103 |
| overnight_low | one_tick | 505 | 347 | 46 | 0.365 |
| overnight_low | gate | 366 | 218 | 45 | 0.357 |
| overnight_low | double_gate | 247 | 127 | 41 | 0.325 |
| overnight_low | break_band | 47 | 16 | 12 | 0.095 |
| prior_day_high | one_tick | 670 | 436 | 52 | 0.413 |
| prior_day_high | gate | 498 | 280 | 51 | 0.405 |
| prior_day_high | double_gate | 344 | 164 | 44 | 0.349 |
| prior_day_high | break_band | 64 | 19 | 15 | 0.119 |
| prior_day_low | one_tick | 896 | 602 | 63 | 0.500 |
| prior_day_low | gate | 690 | 415 | 60 | 0.476 |
| prior_day_low | double_gate | 490 | 252 | 56 | 0.444 |
| prior_day_low | break_band | 100 | 37 | 26 | 0.206 |
| prior_week_high | one_tick | 288 | 181 | 15 | 0.119 |
| prior_week_high | gate | 220 | 122 | 14 | 0.111 |
| prior_week_high | double_gate | 148 | 72 | 13 | 0.103 |
| prior_week_high | break_band | 15 | 2 | 2 | 0.016 |
| prior_week_low | one_tick | 371 | 242 | 19 | 0.151 |
| prior_week_low | gate | 273 | 158 | 18 | 0.143 |
| prior_week_low | double_gate | 184 | 93 | 18 | 0.143 |
| prior_week_low | break_band | 24 | 5 | 5 | 0.040 |

## 5. Reclaim window

### ES (gate probes n=1992)

| bars_to_reclaim | probes |
|---|---|
| 1 | 626 |
| 2 | 373 |
| 3 | 163 |
| 4 to 5 | 171 |
| 6 to 10 | 174 |
| 11 to 30 | 168 |
| none within 30 | 317 |

Within 3 bars but past 600 s: 0.

### NQ (gate probes n=2236)

| bars_to_reclaim | probes |
|---|---|
| 1 | 687 |
| 2 | 361 |
| 3 | 179 |
| 4 to 5 | 214 |
| 6 to 10 | 207 |
| 11 to 30 | 238 |
| none within 30 | 350 |

Within 3 bars but past 600 s: 0.

### GC (gate probes n=5298)

| bars_to_reclaim | probes |
|---|---|
| 1 | 1649 |
| 2 | 999 |
| 3 | 449 |
| 4 to 5 | 435 |
| 6 to 10 | 500 |
| 11 to 30 | 550 |
| none within 30 | 716 |

Within 3 bars but past 600 s: 0.

## 6. Check 2

ES decides; GC and NQ are information.

| product | first events / sessions | per session | bar 0.5 | srr or fade signal / system-era events | share | bar under 0.5 |
|---|---|---|---|---|---|---|
| ES | 211/83 | 2.542 | PASS | 22/264 | 0.083 | PASS |
| NQ | 208/83 | 2.506 | information | 24/296 | 0.081 | information |
| GC | 519/126 | 4.119 | information | 73/651 | 0.112 | information |

## 7. Which references ship (ES)

| reference | first events | sessions | per session | 0.1 or more |
|---|---|---|---|---|
| prior_rth_high | 35 | 83 | 0.422 | ships |
| prior_rth_low | 34 | 83 | 0.410 | ships |
| overnight_high | 32 | 83 | 0.386 | ships |
| overnight_low | 33 | 83 | 0.398 | ships |
| prior_day_high | 25 | 83 | 0.301 | ships |
| prior_day_low | 30 | 83 | 0.361 | ships |
| prior_week_high | 9 | 83 | 0.108 | ships |
| prior_week_low | 13 | 83 | 0.157 | ships |

## 8. The system at each event

### ES

| field | count | n | share |
|---|---|---|---|
| srr_match | 0 | 264 | 0.000 |
| ba_match | 31 | 264 | 0.117 |
| liq_against | 21 | 264 | 0.080 |
| signal_any | 59 | 264 | 0.223 |
| signal_fade | 22 | 264 | 0.083 |
| signal_ep | 31 | 264 | 0.117 |
| absorption_defending | 12 | 264 | 0.045 |
| liquidity finding joined | 246 | 264 | 0.932 |

| fade side | liquidity state | liquidity bias | count |
|---|---|---|---|
| LONG | BREAKOUT | LONG | 4 |
| LONG | BREAKOUT | NEUTRAL | 58 |
| LONG | BREAKOUT | SHORT | 9 |
| LONG | CONTINUATION | LONG | 6 |
| LONG | CONTINUATION | SHORT | 1 |
| LONG | TWO_SIDED | NEUTRAL | 71 |
| SHORT | BREAKOUT | LONG | 2 |
| SHORT | BREAKOUT | NEUTRAL | 33 |
| SHORT | BREAKOUT | SHORT | 3 |
| SHORT | CONTINUATION | LONG | 9 |
| SHORT | CONTINUATION | SHORT | 3 |
| SHORT | TWO_SIDED | NEUTRAL | 47 |

### NQ

| field | count | n | share |
|---|---|---|---|
| srr_match | 0 | 296 | 0.000 |
| ba_match | 16 | 296 | 0.054 |
| liq_against | 28 | 296 | 0.095 |
| signal_any | 53 | 296 | 0.179 |
| signal_fade | 24 | 296 | 0.081 |
| signal_ep | 19 | 296 | 0.064 |
| absorption_defending | 6 | 296 | 0.020 |
| liquidity finding joined | 291 | 296 | 0.983 |

| fade side | liquidity state | liquidity bias | count |
|---|---|---|---|
| LONG | BREAKOUT | LONG | 14 |
| LONG | BREAKOUT | NEUTRAL | 75 |
| LONG | BREAKOUT | SHORT | 4 |
| LONG | CONTINUATION | LONG | 3 |
| LONG | CONTINUATION | SHORT | 2 |
| LONG | TWO_SIDED | NEUTRAL | 72 |
| SHORT | BREAKOUT | LONG | 17 |
| SHORT | BREAKOUT | NEUTRAL | 33 |
| SHORT | BREAKOUT | SHORT | 10 |
| SHORT | CONTINUATION | LONG | 5 |
| SHORT | CONTINUATION | SHORT | 4 |
| SHORT | TWO_SIDED | NEUTRAL | 52 |

### GC

| field | count | n | share |
|---|---|---|---|
| srr_match | 2 | 651 | 0.003 |
| ba_match | 45 | 651 | 0.069 |
| liq_against | 167 | 651 | 0.257 |
| signal_any | 104 | 651 | 0.160 |
| signal_fade | 71 | 651 | 0.109 |
| signal_ep | 12 | 651 | 0.018 |
| absorption_defending | 13 | 651 | 0.020 |
| liquidity finding joined | 616 | 651 | 0.946 |

| fade side | liquidity state | liquidity bias | count |
|---|---|---|---|
| LONG | ABSORPTION_WALL | LONG | 19 |
| LONG | BREAKOUT | LONG | 138 |
| LONG | BREAKOUT | NEUTRAL | 87 |
| LONG | BREAKOUT | SHORT | 86 |
| LONG | CONTINUATION | LONG | 21 |
| LONG | CONTINUATION | SHORT | 3 |
| LONG | TWO_SIDED | NEUTRAL | 70 |
| SHORT | ABSORPTION_WALL | LONG | 3 |
| SHORT | BREAKOUT | LONG | 64 |
| SHORT | BREAKOUT | NEUTRAL | 19 |
| SHORT | BREAKOUT | SHORT | 60 |
| SHORT | CONTINUATION | LONG | 11 |
| SHORT | CONTINUATION | SHORT | 12 |
| SHORT | TWO_SIDED | NEUTRAL | 23 |

## 9. B or A

| product | defending absorption / events | census share | stored promoted / reclaimed | promoted share | through absorption / reclaimed | absorption share | rule |
|---|---|---|---|---|---|---|---|
| ES | 12/264 | 0.045 | 3/7 | 0.429 | 1/7 | 0.143 | A |
| NQ | 6/296 | 0.020 | 1/1 | 1.000 | 0/1 | 0.000 | - |
| GC | 13/651 | 0.020 | 16/30 | 0.533 | 2/30 | 0.067 | - |
| pooled | 31/1211 | 0.026 | 20/38 | 0.526 | 3/38 | 0.079 | A |

## 10. Excursion

### ES

| reference | events | exc15 n | exc15 mean | exc60 n | exc60 mean |
|---|---|---|---|---|---|
| prior_rth_high | first | 35 | 0.881 | 34 | 1.614 |
| prior_rth_high | all | 193 | 0.901 | 188 | 1.730 |
| prior_rth_low | first | 32 | 0.963 | 30 | 1.514 |
| prior_rth_low | all | 177 | 1.172 | 175 | 1.892 |
| overnight_high | first | 32 | 1.096 | 32 | 2.497 |
| overnight_high | all | 146 | 1.033 | 144 | 2.279 |
| overnight_low | first | 32 | 1.369 | 31 | 2.755 |
| overnight_low | all | 189 | 1.013 | 187 | 1.516 |
| prior_day_high | first | 25 | 0.929 | 24 | 1.701 |
| prior_day_high | all | 157 | 0.942 | 151 | 1.606 |
| prior_day_low | first | 29 | 1.048 | 27 | 1.701 |
| prior_day_low | all | 138 | 1.149 | 135 | 2.259 |
| prior_week_high | first | 9 | 0.770 | 9 | 2.000 |
| prior_week_high | all | 43 | 0.687 | 43 | 1.517 |
| prior_week_low | first | 12 | 0.900 | 12 | 1.081 |
| prior_week_low | all | 87 | 0.730 | 86 | 1.316 |

### NQ

| reference | events | exc15 n | exc15 mean | exc60 n | exc60 mean |
|---|---|---|---|---|---|
| prior_rth_high | first | 35 | 0.997 | 32 | 1.862 |
| prior_rth_high | all | 213 | 0.823 | 202 | 1.603 |
| prior_rth_low | first | 33 | 0.651 | 33 | 0.901 |
| prior_rth_low | all | 232 | 0.617 | 231 | 1.194 |
| overnight_high | first | 24 | 0.925 | 23 | 2.197 |
| overnight_high | all | 98 | 0.768 | 93 | 1.889 |
| overnight_low | first | 34 | 1.300 | 33 | 2.219 |
| overnight_low | all | 157 | 0.973 | 153 | 1.592 |
| prior_day_high | first | 29 | 0.673 | 26 | 1.137 |
| prior_day_high | all | 161 | 0.681 | 152 | 1.253 |
| prior_day_low | first | 26 | 0.614 | 26 | 1.142 |
| prior_day_low | all | 208 | 0.588 | 207 | 1.168 |
| prior_week_high | first | 3 | 0.489 | 3 | 0.812 |
| prior_week_high | all | 7 | 0.394 | 7 | 0.548 |
| prior_week_low | first | 17 | 0.645 | 15 | 1.175 |
| prior_week_low | all | 127 | 0.641 | 122 | 1.195 |

### GC

| reference | events | exc15 n | exc15 mean | exc60 n | exc60 mean |
|---|---|---|---|---|---|
| prior_rth_high | first | 70 | 0.686 | 63 | 1.243 |
| prior_rth_high | all | 431 | 0.633 | 415 | 1.399 |
| prior_rth_low | first | 75 | 0.776 | 70 | 1.309 |
| prior_rth_low | all | 466 | 0.704 | 447 | 1.307 |
| pit_high | first | 62 | 0.762 | 59 | 1.504 |
| pit_high | all | 350 | 0.638 | 342 | 1.327 |
| pit_low | first | 74 | 0.747 | 69 | 1.208 |
| pit_low | all | 442 | 0.617 | 421 | 1.081 |
| overnight_high | first | 44 | 1.006 | 44 | 1.781 |
| overnight_high | all | 185 | 0.947 | 181 | 1.672 |
| overnight_low | first | 44 | 1.110 | 44 | 1.644 |
| overnight_low | all | 217 | 0.753 | 214 | 1.286 |
| prior_day_high | first | 49 | 0.794 | 48 | 1.674 |
| prior_day_high | all | 276 | 0.725 | 269 | 1.676 |
| prior_day_low | first | 59 | 1.142 | 56 | 1.956 |
| prior_day_low | all | 409 | 0.886 | 395 | 1.427 |
| prior_week_high | first | 14 | 1.221 | 14 | 1.864 |
| prior_week_high | all | 121 | 0.768 | 119 | 1.331 |
| prior_week_low | first | 18 | 0.765 | 18 | 1.175 |
| prior_week_low | all | 158 | 0.569 | 158 | 0.973 |

## 11. GC's reference window

| window | n | mean exc60_t3 | clustered se |
|---|---|---|---|
| prior_rth | 133 | 1.277 | 0.106 |
| pit | 128 | 1.345 | 0.109 |

Difference -0.067, combined SE 0.152. Pick: `pit`.

## 12. Firing hours

### ES

| bucket | n | mean move60_t3 | clustered se | lo | hi | verdict |
|---|---|---|---|---|---|---|
| overnight | 77 | -0.110 | 0.222 | -0.682 | 0.461 | in |
| cash_open | 58 | 0.530 | 0.323 | -0.302 | 1.362 | in |
| midday | 56 | 0.364 | 0.557 | -1.070 | 1.798 | in |
| cash_close | 7 | 0.095 | 0.446 | -1.053 | 1.243 | in (n<10) |
| after_close | 1 | 0.800 | - | - | - | in (n<10) |

Day of the week (information):

| day | n | mean |
|---|---|---|
| Mon | 34 | 0.095 |
| Tue | 45 | 0.016 |
| Wed | 46 | 0.696 |
| Thu | 44 | -0.030 |
| Fri | 30 | 0.314 |

ISO week (information):

| week | n | mean | share positive |
|---|---|---|---|
| 2026-W24 | 9 | 1.959 | 1.000 |
| 2026-W25 | 12 | 0.397 | 0.333 |
| 2026-W26 | 15 | 1.138 | 0.667 |
| 2026-W27 | 14 | 0.312 | 0.571 |
| 2026-W28 | 18 | 0.196 | 0.556 |
| 2026-W29 | 6 | 0.956 | 0.833 |
| 2026-W30 | 17 | 0.361 | 0.588 |
| 2026-W31 | 13 | 1.244 | 0.615 |
| 2026-W32 | 12 | 0.361 | 0.583 |
| 2026-W33 | 10 | -0.263 | 0.300 |
| 2026-W34 | 14 | -0.417 | 0.500 |
| 2026-W35 | 14 | 0.279 | 0.500 |
| 2026-W36 | 11 | -0.373 | 0.273 |
| 2026-W37 | 12 | -0.583 | 0.417 |
| 2026-W38 | 12 | -1.631 | 0.333 |
| 2026-W39 | 10 | -0.043 | 0.600 |

### NQ

| bucket | n | mean move60_t3 | clustered se | lo | hi | verdict |
|---|---|---|---|---|---|---|
| overnight | 91 | -0.083 | 0.168 | -0.515 | 0.349 | in |
| cash_open | 56 | 0.489 | 0.495 | -0.787 | 1.765 | in |
| midday | 40 | 0.468 | 0.279 | -0.250 | 1.185 | in |
| cash_close | 3 | 0.726 | 0.217 | 0.166 | 1.286 | in (n<10) |
| after_close | 1 | 0.436 | - | - | - | in (n<10) |

Day of the week (information):

| day | n | mean |
|---|---|---|
| Mon | 36 | -0.080 |
| Tue | 47 | 0.383 |
| Wed | 48 | 0.559 |
| Thu | 33 | -0.378 |
| Fri | 27 | 0.433 |

ISO week (information):

| week | n | mean | share positive |
|---|---|---|---|
| 2026-W24 | 4 | 3.776 | 1.000 |
| 2026-W25 | 10 | -0.367 | 0.500 |
| 2026-W26 | 11 | 2.500 | 0.909 |
| 2026-W27 | 11 | 0.440 | 0.727 |
| 2026-W28 | 14 | 0.243 | 0.571 |
| 2026-W29 | 7 | 0.123 | 0.571 |
| 2026-W30 | 9 | 0.422 | 0.667 |
| 2026-W31 | 18 | -0.948 | 0.278 |
| 2026-W32 | 15 | 0.548 | 0.533 |
| 2026-W33 | 14 | 0.389 | 0.643 |
| 2026-W34 | 17 | 0.554 | 0.647 |
| 2026-W35 | 15 | -0.384 | 0.267 |
| 2026-W36 | 17 | -0.736 | 0.235 |
| 2026-W37 | 10 | 0.024 | 0.600 |
| 2026-W38 | 10 | 0.083 | 0.500 |
| 2026-W39 | 9 | 0.056 | 0.444 |

### GC

| bucket | n | mean move60_t3 | clustered se | lo | hi | verdict |
|---|---|---|---|---|---|---|
| overnight | 331 | 0.016 | 0.127 | -0.311 | 0.342 | in |
| cash_open | 79 | 0.481 | 0.276 | -0.231 | 1.193 | in |
| midday | 64 | -0.583 | 0.586 | -2.093 | 0.926 | in |
| cash_close | 8 | -0.539 | 0.417 | -1.612 | 0.535 | in (n<10) |
| after_close | 3 | 0.085 | 0.188 | -0.398 | 0.569 | in (n<10) |

Day of the week (information):

| day | n | mean |
|---|---|---|
| Mon | 74 | 0.358 |
| Tue | 112 | 0.321 |
| Wed | 102 | -0.759 |
| Thu | 113 | 0.292 |
| Fri | 84 | -0.193 |

ISO week (information):

| week | n | mean | share positive |
|---|---|---|---|
| 2026-W14 | 10 | -1.103 | 0.200 |
| 2026-W15 | 18 | -0.264 | 0.444 |
| 2026-W16 | 24 | -0.579 | 0.333 |
| 2026-W17 | 15 | 0.157 | 0.267 |
| 2026-W18 | 21 | -0.428 | 0.571 |
| 2026-W19 | 18 | 0.130 | 0.389 |
| 2026-W20 | 22 | 0.811 | 0.682 |
| 2026-W21 | 22 | 0.944 | 0.818 |
| 2026-W22 | 13 | -0.226 | 0.538 |
| 2026-W23 | 20 | 0.436 | 0.500 |
| 2026-W24 | 22 | -0.065 | 0.545 |
| 2026-W25 | 16 | -2.126 | 0.438 |
| 2026-W26 | 13 | -0.095 | 0.462 |
| 2026-W27 | 21 | 0.646 | 0.667 |
| 2026-W28 | 16 | 0.920 | 0.812 |
| 2026-W29 | 11 | 0.557 | 0.727 |
| 2026-W30 | 17 | -0.482 | 0.294 |
| 2026-W31 | 9 | -0.562 | 0.111 |
| 2026-W32 | 12 | -0.516 | 0.500 |
| 2026-W33 | 23 | 0.142 | 0.478 |
| 2026-W34 | 28 | -0.152 | 0.607 |
| 2026-W35 | 31 | 0.507 | 0.581 |
| 2026-W36 | 20 | -0.413 | 0.300 |
| 2026-W37 | 22 | 0.283 | 0.500 |
| 2026-W38 | 24 | -0.225 | 0.417 |
| 2026-W39 | 17 | 0.344 | 0.529 |

## 13. Slots

### ES

| slot | n | mean move60_t3 |
|---|---|---|
| 0 | 8 | -0.671 |
| 1 | 0 | - |
| 2 | 6 | -0.594 |
| 3 | 3 | -0.578 |
| 4 | 3 | 0.400 |
| 5 | 3 | 1.778 |
| 6 | 0 | - |
| 7 | 3 | -0.422 |
| 8 | 3 | 0.267 |
| 9 | 0 | - |
| 10 | 0 | - |
| 11 | 0 | - |
| 12 | 1 | -1.567 |
| 13 | 1 | 2.367 |
| 14 | 1 | -1.233 |
| 15 | 6 | -0.733 |
| 16 | 2 | -0.617 |
| 17 | 4 | 0.833 |
| 18 | 1 | -1.833 |
| 19 | 2 | 0.200 |
| 20 | 7 | -0.562 |
| 21 | 2 | -0.033 |
| 22 | 2 | 0.333 |
| 23 | 0 | - |
| 24 | 2 | 0.633 |
| 25 | 0 | - |
| 26 | 1 | -4.233 |
| 27 | 1 | 1.300 |
| 28 | 7 | -0.867 |
| 29 | 7 | 1.305 |
| 30 | 1 | 2.200 |
| 31 | 43 | 0.653 |
| 32 | 15 | 0.176 |
| 33 | 15 | 0.502 |
| 34 | 5 | -1.193 |
| 35 | 7 | 0.467 |
| 36 | 3 | -0.489 |
| 37 | 9 | -0.063 |
| 38 | 3 | -0.233 |
| 39 | 8 | 3.008 |
| 40 | 2 | 1.217 |
| 41 | 4 | -2.058 |
| 42 | 4 | -0.533 |
| 43 | 3 | 0.933 |
| 44 | 0 | - |
| 45 | 1 | 0.800 |

Tested slots (n >= 10): [31, 32, 33]. Statistic 0.03978, p 0.9528.

### NQ

| slot | n | mean move60_t3 |
|---|---|---|
| 0 | 9 | 0.070 |
| 1 | 2 | -1.449 |
| 2 | 5 | 0.280 |
| 3 | 8 | 0.053 |
| 4 | 8 | 1.119 |
| 5 | 2 | -0.091 |
| 6 | 0 | - |
| 7 | 0 | - |
| 8 | 2 | -0.022 |
| 9 | 1 | 0.987 |
| 10 | 2 | 1.196 |
| 11 | 2 | 0.071 |
| 12 | 8 | -0.279 |
| 13 | 0 | - |
| 14 | 1 | 1.644 |
| 15 | 5 | -0.577 |
| 16 | 6 | -0.769 |
| 17 | 2 | 1.107 |
| 18 | 2 | -1.164 |
| 19 | 1 | -1.840 |
| 20 | 3 | -0.686 |
| 21 | 3 | -0.649 |
| 22 | 3 | 0.161 |
| 23 | 1 | 0.538 |
| 24 | 2 | -0.582 |
| 25 | 0 | - |
| 26 | 1 | -1.480 |
| 27 | 4 | -1.773 |
| 28 | 3 | 0.452 |
| 29 | 1 | -2.542 |
| 30 | 4 | 1.149 |
| 31 | 41 | 0.723 |
| 32 | 15 | -0.150 |
| 33 | 17 | 0.298 |
| 34 | 12 | 0.663 |
| 35 | 3 | -0.182 |
| 36 | 2 | 0.502 |
| 37 | 0 | - |
| 38 | 2 | 2.164 |
| 39 | 1 | 0.569 |
| 40 | 2 | 0.240 |
| 41 | 1 | -0.156 |
| 42 | 0 | - |
| 43 | 3 | 0.726 |
| 44 | 0 | - |
| 45 | 1 | 0.436 |

Tested slots (n >= 10): [31, 32, 33, 34]. Statistic 0.12120, p 0.9946.

### GC

| slot | n | mean move60_t3 |
|---|---|---|
| 0 | 35 | 0.065 |
| 1 | 6 | -1.748 |
| 2 | 13 | -0.362 |
| 3 | 17 | -0.041 |
| 4 | 31 | 0.338 |
| 5 | 12 | 0.534 |
| 6 | 38 | 0.032 |
| 7 | 20 | 0.120 |
| 8 | 14 | 0.258 |
| 9 | 11 | -0.066 |
| 10 | 2 | 0.672 |
| 11 | 5 | 0.171 |
| 12 | 5 | 1.827 |
| 13 | 4 | 1.144 |
| 14 | 12 | -0.410 |
| 15 | 6 | -0.006 |
| 16 | 14 | 0.840 |
| 17 | 10 | -0.076 |
| 18 | 3 | 0.800 |
| 19 | 6 | -0.939 |
| 20 | 4 | -0.161 |
| 21 | 0 | - |
| 22 | 3 | 0.633 |
| 23 | 6 | 0.309 |
| 24 | 1 | 0.344 |
| 25 | 3 | 0.300 |
| 26 | 4 | 0.322 |
| 27 | 6 | 0.296 |
| 28 | 12 | -0.315 |
| 29 | 21 | -1.787 |
| 30 | 7 | 1.513 |
| 31 | 52 | 0.641 |
| 32 | 27 | 0.172 |
| 33 | 14 | -0.848 |
| 34 | 14 | -0.019 |
| 35 | 10 | 0.103 |
| 36 | 5 | 1.029 |
| 37 | 2 | 0.444 |
| 38 | 2 | -1.944 |
| 39 | 1 | 2.911 |
| 40 | 3 | 2.274 |
| 41 | 13 | -2.932 |
| 42 | 5 | -0.547 |
| 43 | 3 | -0.526 |
| 44 | 0 | - |
| 45 | 3 | 0.085 |

Tested slots (n >= 10): [0, 2, 3, 4, 5, 6, 7, 8, 9, 14, 16, 17, 28, 29, 31, 32, 33, 34, 35, 41]. Statistic 0.69282, p 0.0132.

| slot | n | mean | reading |
|---|---|---|---|
| 0 | 35 | 0.065 | candidate, needs its own holdout |
| 2 | 13 | -0.362 | candidate, needs its own holdout |
| 3 | 17 | -0.041 | candidate, needs its own holdout |
| 4 | 31 | 0.338 | candidate, needs its own holdout |
| 5 | 12 | 0.534 | candidate, needs its own holdout |
| 6 | 38 | 0.032 | candidate, needs its own holdout |
| 7 | 20 | 0.120 | candidate, needs its own holdout |
| 8 | 14 | 0.258 | candidate, needs its own holdout |
| 9 | 11 | -0.066 | candidate, needs its own holdout |
| 14 | 12 | -0.410 | candidate, needs its own holdout |
| 16 | 14 | 0.840 | candidate, needs its own holdout |
| 17 | 10 | -0.076 | candidate, needs its own holdout |
| 28 | 12 | -0.315 | candidate, needs its own holdout |
| 29 | 21 | -1.787 | candidate, needs its own holdout |
| 31 | 52 | 0.641 | candidate, needs its own holdout |
| 32 | 27 | 0.172 | candidate, needs its own holdout |
| 33 | 14 | -0.848 | candidate, needs its own holdout |
| 34 | 14 | -0.019 | candidate, needs its own holdout |
| 35 | 10 | 0.103 | candidate, needs its own holdout |
| 41 | 13 | -2.932 | candidate, needs its own holdout |

## 14. Author fidelity

| date | product | reference | side | author price | census failed probes | our price | difference ticks |
|---|---|---|---|---|---|---|---|
| 2026-06-08 | ES | prior_day_low | LONG | - | 0 | - | - |
| 2026-06-22 | ES | prior_rth_high | SHORT | - | 0 | - | - |
| 2026-07-16 | ES | overnight_low | LONG | 7580.50 | 0 | - | - |
| 2026-08-03 | ES | overnight_low | LONG | - | 1 | 7543.5 | - |
| 2026-08-06 | ES | prior_day_low | LONG | - | 3 | 7745.75 | - |
| 2026-08-06 | ES | overnight_low | LONG | - | 4 | 7747.5 | - |
| 2026-08-10 | ES | prior_day_high | SHORT | - | 6 | 7786.75 | - |
| 2026-08-24 | ES | prior_week_low | LONG | 7659 | 3 | 7659.0 | 0.0 |
| 2026-09-02 | ES | prior_day_low | LONG | - | 0 | 7621.5 | - |

## Appendix: every trading day

### ES

| trading day | contract | RTH bars | overnight bars | short |
|---|---|---|---|---|
| 2026-06-01 | ESU6 | 282 | 203 | short |
| 2026-06-02 | ESU6 | 312 | 236 | short |
| 2026-06-03 | ESU6 | 356 | 270 | short |
| 2026-06-04 | ESU6 | 347 | 464 | short |
| 2026-06-05 | ESU6 | 388 | 616 |  |
| 2026-06-08 | ESU6 | 384 | 722 |  |
| 2026-06-09 | ESU6 | 390 | 823 |  |
| 2026-06-10 | ESU6 | 390 | 919 |  |
| 2026-06-11 | ESU6 | 390 | 923 |  |
| 2026-06-12 | ESU6 | 390 | 930 |  |
| 2026-06-15 | ESU6 | 390 | 930 |  |
| 2026-06-16 | ESU6 | 390 | 930 |  |
| 2026-06-17 | ESU6 | 390 | 930 |  |
| 2026-06-18 | ESU6 | 390 | 930 |  |
| 2026-06-19 | ESU6 | 210 | 930 | short |
| 2026-06-22 | ESU6 | 390 | 930 |  |
| 2026-06-23 | ESU6 | 390 | 930 |  |
| 2026-06-24 | ESU6 | 390 | 930 |  |
| 2026-06-25 | ESU6 | 390 | 930 |  |
| 2026-06-26 | ESU6 | 390 | 930 |  |
| 2026-06-29 | ESU6 | 390 | 930 |  |
| 2026-06-30 | ESU6 | 390 | 930 |  |
| 2026-07-01 | ESU6 | 390 | 930 |  |
| 2026-07-02 | ESU6 | 390 | 930 |  |
| 2026-07-03 | ESU6 | 210 | 930 | - |
| 2026-07-06 | ESU6 | 390 | 930 |  |
| 2026-07-07 | ESU6 | 390 | 930 |  |
| 2026-07-08 | ESU6 | 390 | 930 |  |
| 2026-07-09 | ESU6 | 390 | 930 |  |
| 2026-07-10 | ESU6 | 390 | 930 |  |
| 2026-07-13 | ESU6 | 390 | 930 |  |
| 2026-07-14 | ESU6 | 390 | 930 |  |
| 2026-07-15 | ESU6 | 0 | 47 | short |
| 2026-07-17 | ESU6 | 390 | 861 |  |
| 2026-07-20 | ESU6 | 390 | 924 |  |
| 2026-07-21 | ESU6 | 390 | 928 |  |
| 2026-07-22 | ESU6 | 390 | 926 |  |
| 2026-07-23 | ESU6 | 390 | 930 |  |
| 2026-07-24 | ESU6 | 387 | 929 |  |
| 2026-07-27 | ESU6 | 383 | 929 |  |
| 2026-07-28 | ESU6 | 388 | 924 |  |
| 2026-07-29 | ESU6 | 386 | 930 |  |
| 2026-07-30 | ESU6 | 389 | 928 |  |
| 2026-07-31 | ESU6 | 203 | 885 | short |
| 2026-08-03 | ESU6 | 390 | 930 |  |
| 2026-08-04 | ESU6 | 388 | 930 |  |
| 2026-08-05 | ESU6 | 390 | 929 |  |
| 2026-08-06 | ESU6 | 390 | 930 |  |
| 2026-08-07 | ESU6 | 386 | 930 |  |
| 2026-08-10 | ESU6 | 390 | 930 |  |
| 2026-08-11 | ESU6 | 390 | 930 |  |
| 2026-08-12 | ESU6 | 390 | 929 |  |
| 2026-08-13 | ESU6 | 390 | 930 |  |
| 2026-08-14 | ESU6 | 390 | 930 |  |
| 2026-08-17 | ESU6 | 390 | 930 |  |
| 2026-08-18 | ESU6 | 390 | 929 |  |
| 2026-08-19 | ESU6 | 390 | 930 |  |
| 2026-08-20 | ESU6 | 390 | 930 |  |
| 2026-08-21 | ESU6 | 390 | 930 |  |
| 2026-08-24 | ESU6 | 390 | 930 |  |
| 2026-08-25 | ESU6 | 390 | 930 |  |
| 2026-08-26 | ESU6 | 390 | 930 |  |
| 2026-08-27 | ESU6 | 390 | 930 |  |
| 2026-08-28 | ESU6 | 390 | 930 |  |
| 2026-08-31 | ESU6 | 390 | 930 |  |
| 2026-09-01 | ESU6 | 390 | 930 |  |
| 2026-09-02 | ESU6 | 390 | 930 |  |
| 2026-09-03 | ESU6 | 390 | 929 |  |
| 2026-09-04 | ESU6 | 390 | 929 |  |
| 2026-09-07 | ESU6 | 0 | 509 | - |
| 2026-09-08 | ESU6 | 390 | 570 |  |
| 2026-09-09 | ESU6 | 390 | 929 |  |
| 2026-09-10 | ESU6 | 390 | 929 |  |
| 2026-09-11 | ESU6 | 390 | 930 |  |
| 2026-09-14 | ESU6 | 390 | 930 |  |
| 2026-09-15 | ESU6 | 390 | 929 |  |
| 2026-09-16 | ESU6 | 390 | 923 |  |
| 2026-09-17 | ESU6 | 390 | 919 |  |
| 2026-09-18 | ESZ6 | 390 | 844 |  |
| 2026-09-21 | ESZ6 | 390 | 930 |  |
| 2026-09-22 | ESZ6 | 390 | 930 |  |
| 2026-09-23 | ESZ6 | 390 | 930 |  |
| 2026-09-24 | ESZ6 | 390 | 930 |  |

### NQ

| trading day | contract | RTH bars | overnight bars | short |
|---|---|---|---|---|
| 2026-06-01 | NQU6 | 265 | 274 | short |
| 2026-06-02 | NQU6 | 239 | 236 | short |
| 2026-06-03 | NQU6 | 314 | 277 | short |
| 2026-06-04 | NQU6 | 311 | 334 | short |
| 2026-06-05 | NQU6 | 389 | 382 |  |
| 2026-06-08 | NQU6 | 376 | 604 |  |
| 2026-06-09 | NQU6 | 390 | 421 |  |
| 2026-06-10 | NQU6 | 383 | 615 |  |
| 2026-06-11 | NQU6 | 390 | 812 |  |
| 2026-06-12 | NQU6 | 390 | 924 |  |
| 2026-06-15 | NQU6 | 390 | 930 |  |
| 2026-06-16 | NQU6 | 390 | 930 |  |
| 2026-06-17 | NQU6 | 390 | 930 |  |
| 2026-06-18 | NQU6 | 390 | 930 |  |
| 2026-06-19 | NQU6 | 210 | 930 | short |
| 2026-06-22 | NQU6 | 390 | 930 |  |
| 2026-06-23 | NQU6 | 390 | 930 |  |
| 2026-06-24 | NQU6 | 390 | 930 |  |
| 2026-06-25 | NQU6 | 390 | 930 |  |
| 2026-06-26 | NQU6 | 390 | 930 |  |
| 2026-06-29 | NQU6 | 390 | 930 |  |
| 2026-06-30 | NQU6 | 390 | 930 |  |
| 2026-07-01 | NQU6 | 390 | 930 |  |
| 2026-07-02 | NQU6 | 390 | 930 |  |
| 2026-07-03 | NQU6 | 210 | 929 | - |
| 2026-07-06 | NQU6 | 390 | 930 |  |
| 2026-07-07 | NQU6 | 390 | 930 |  |
| 2026-07-08 | NQU6 | 390 | 930 |  |
| 2026-07-09 | NQU6 | 390 | 930 |  |
| 2026-07-10 | NQU6 | 390 | 930 |  |
| 2026-07-13 | NQU6 | 390 | 930 |  |
| 2026-07-14 | NQU6 | 390 | 930 |  |
| 2026-07-15 | NQU6 | 0 | 47 | short |
| 2026-07-17 | NQU6 | 390 | 861 |  |
| 2026-07-20 | NQU6 | 390 | 926 |  |
| 2026-07-21 | NQU6 | 388 | 927 |  |
| 2026-07-22 | NQU6 | 390 | 928 |  |
| 2026-07-23 | NQU6 | 390 | 930 |  |
| 2026-07-24 | NQU6 | 387 | 929 |  |
| 2026-07-27 | NQU6 | 388 | 928 |  |
| 2026-07-28 | NQU6 | 390 | 930 |  |
| 2026-07-29 | NQU6 | 387 | 930 |  |
| 2026-07-30 | NQU6 | 388 | 928 |  |
| 2026-07-31 | NQU6 | 390 | 924 |  |
| 2026-08-03 | NQU6 | 390 | 930 |  |
| 2026-08-04 | NQU6 | 390 | 930 |  |
| 2026-08-05 | NQU6 | 390 | 930 |  |
| 2026-08-06 | NQU6 | 390 | 930 |  |
| 2026-08-07 | NQU6 | 387 | 930 |  |
| 2026-08-10 | NQU6 | 390 | 930 |  |
| 2026-08-11 | NQU6 | 390 | 930 |  |
| 2026-08-12 | NQU6 | 390 | 930 |  |
| 2026-08-13 | NQU6 | 390 | 930 |  |
| 2026-08-14 | NQU6 | 390 | 930 |  |
| 2026-08-17 | NQU6 | 390 | 930 |  |
| 2026-08-18 | NQU6 | 390 | 930 |  |
| 2026-08-19 | NQU6 | 390 | 930 |  |
| 2026-08-20 | NQU6 | 390 | 930 |  |
| 2026-08-21 | NQU6 | 390 | 930 |  |
| 2026-08-24 | NQU6 | 390 | 930 |  |
| 2026-08-25 | NQU6 | 390 | 930 |  |
| 2026-08-26 | NQU6 | 390 | 930 |  |
| 2026-08-27 | NQU6 | 390 | 930 |  |
| 2026-08-28 | NQU6 | 390 | 930 |  |
| 2026-08-31 | NQU6 | 390 | 930 |  |
| 2026-09-01 | NQU6 | 390 | 930 |  |
| 2026-09-02 | NQU6 | 390 | 930 |  |
| 2026-09-03 | NQU6 | 390 | 930 |  |
| 2026-09-04 | NQU6 | 390 | 930 |  |
| 2026-09-07 | NQU6 | 0 | 510 | - |
| 2026-09-08 | NQU6 | 390 | 570 |  |
| 2026-09-09 | NQU6 | 390 | 930 |  |
| 2026-09-10 | NQU6 | 390 | 930 |  |
| 2026-09-11 | NQU6 | 390 | 930 |  |
| 2026-09-14 | NQU6 | 390 | 930 |  |
| 2026-09-15 | NQU6 | 390 | 921 |  |
| 2026-09-16 | NQU6 | 390 | 912 |  |
| 2026-09-17 | NQU6 | 390 | 864 |  |
| 2026-09-18 | NQZ6 | 390 | 844 |  |
| 2026-09-21 | NQZ6 | 390 | 930 |  |
| 2026-09-22 | NQZ6 | 390 | 930 |  |
| 2026-09-23 | NQZ6 | 390 | 930 |  |
| 2026-09-24 | NQZ6 | 390 | 930 |  |

### GC

| trading day | contract | RTH bars | overnight bars | short |
|---|---|---|---|---|
| 2026-04-01 | GCM6 | 390 | 930 |  |
| 2026-04-02 | GCM6 | 390 | 930 |  |
| 2026-04-06 | GCM6 | 390 | 929 |  |
| 2026-04-07 | GCM6 | 390 | 928 |  |
| 2026-04-08 | GCM6 | 390 | 930 |  |
| 2026-04-09 | GCM6 | 390 | 930 |  |
| 2026-04-10 | GCM6 | 390 | 929 |  |
| 2026-04-13 | GCM6 | 390 | 930 |  |
| 2026-04-14 | GCM6 | 390 | 928 |  |
| 2026-04-15 | GCM6 | 390 | 929 |  |
| 2026-04-16 | GCM6 | 390 | 929 |  |
| 2026-04-17 | GCM6 | 390 | 891 |  |
| 2026-04-20 | GCM6 | 390 | 930 |  |
| 2026-04-21 | GCM6 | 390 | 930 |  |
| 2026-04-22 | GCM6 | 390 | 930 |  |
| 2026-04-23 | GCM6 | 390 | 930 |  |
| 2026-04-24 | GCM6 | 390 | 929 |  |
| 2026-04-27 | GCM6 | 390 | 929 |  |
| 2026-04-28 | GCM6 | 390 | 928 |  |
| 2026-04-29 | GCM6 | 390 | 928 |  |
| 2026-04-30 | GCM6 | 390 | 929 |  |
| 2026-05-01 | GCM6 | 390 | 925 |  |
| 2026-05-04 | GCM6 | 390 | 929 |  |
| 2026-05-05 | GCM6 | 390 | 927 |  |
| 2026-05-06 | GCM6 | 390 | 929 |  |
| 2026-05-07 | GCM6 | 390 | 930 |  |
| 2026-05-08 | GCM6 | 390 | 930 |  |
| 2026-05-11 | GCM6 | 390 | 930 |  |
| 2026-05-12 | GCM6 | 390 | 930 |  |
| 2026-05-13 | GCM6 | 390 | 929 |  |
| 2026-05-14 | GCM6 | 390 | 929 |  |
| 2026-05-15 | GCM6 | 390 | 930 |  |
| 2026-05-18 | GCM6 | 390 | 930 |  |
| 2026-05-19 | GCM6 | 390 | 930 |  |
| 2026-05-20 | GCM6 | 390 | 929 |  |
| 2026-05-21 | GCM6 | 390 | 929 |  |
| 2026-05-22 | GCM6 | 390 | 919 |  |
| 2026-05-25 | GCM6 | 297 | 928 | - |
| 2026-05-26 | GCM6 | 390 | 930 |  |
| 2026-05-27 | GCQ6 | 390 | 930 |  |
| 2026-05-28 | GCQ6 | 390 | 929 |  |
| 2026-05-29 | GCQ6 | 390 | 926 |  |
| 2026-06-01 | GCQ6 | 390 | 930 |  |
| 2026-06-02 | GCQ6 | 390 | 929 |  |
| 2026-06-03 | GCQ6 | 390 | 930 |  |
| 2026-06-04 | GCQ6 | 390 | 929 |  |
| 2026-06-05 | GCQ6 | 390 | 930 |  |
| 2026-06-08 | GCQ6 | 390 | 930 |  |
| 2026-06-09 | GCQ6 | 390 | 925 |  |
| 2026-06-10 | GCQ6 | 390 | 930 |  |
| 2026-06-11 | GCQ6 | 390 | 930 |  |
| 2026-06-12 | GCQ6 | 390 | 930 |  |
| 2026-06-15 | GCQ6 | 390 | 930 |  |
| 2026-06-16 | GCQ6 | 390 | 928 |  |
| 2026-06-17 | GCQ6 | 390 | 924 |  |
| 2026-06-18 | GCQ6 | 390 | 930 |  |
| 2026-06-19 | GCQ6 | 210 | 930 | short |
| 2026-06-22 | GCQ6 | 390 | 930 |  |
| 2026-06-23 | GCQ6 | 390 | 924 |  |
| 2026-06-24 | GCQ6 | 390 | 929 |  |
| 2026-06-25 | GCQ6 | 390 | 929 |  |
| 2026-06-26 | GCQ6 | 390 | 929 |  |
| 2026-06-29 | GCQ6 | 390 | 929 |  |
| 2026-06-30 | GCQ6 | 390 | 930 |  |
| 2026-07-01 | GCQ6 | 389 | 929 |  |
| 2026-07-02 | GCQ6 | 390 | 930 |  |
| 2026-07-03 | GCQ6 | 210 | 925 | - |
| 2026-07-06 | GCQ6 | 390 | 930 |  |
| 2026-07-07 | GCQ6 | 390 | 920 |  |
| 2026-07-08 | GCQ6 | 390 | 927 |  |
| 2026-07-09 | GCQ6 | 390 | 928 |  |
| 2026-07-10 | GCQ6 | 390 | 920 |  |
| 2026-07-13 | GCQ6 | 0 | 674 | short |
| 2026-07-14 | GCQ6 | 0 | 0 | short |
| 2026-07-15 | GCQ6 | 390 | 930 |  |
| 2026-07-16 | GCQ6 | 390 | 929 |  |
| 2026-07-17 | GCQ6 | 390 | 929 |  |
| 2026-07-20 | GCQ6 | 389 | 925 |  |
| 2026-07-21 | GCQ6 | 390 | 925 |  |
| 2026-07-22 | GCQ6 | 390 | 921 |  |
| 2026-07-23 | GCQ6 | 388 | 927 |  |
| 2026-07-24 | GCQ6 | 390 | 918 |  |
| 2026-07-27 | GCQ6 | 390 | 927 |  |
| 2026-07-28 | GCQ6 | 390 | 926 |  |
| 2026-07-29 | GCQ6 | 386 | 867 |  |
| 2026-07-30 | GCQ6 | 142 | 473 | short |
| 2026-07-31 | GCQ6 | 0 | 45 | short |
| 2026-08-03 | GCZ6 | 390 | 930 |  |
| 2026-08-04 | GCZ6 | 389 | 918 |  |
| 2026-08-05 | GCZ6 | 390 | 928 |  |
| 2026-08-06 | GCZ6 | 390 | 930 |  |
| 2026-08-07 | GCZ6 | 386 | 927 |  |
| 2026-08-10 | GCZ6 | 390 | 929 |  |
| 2026-08-11 | GCZ6 | 390 | 930 |  |
| 2026-08-12 | GCZ6 | 390 | 927 |  |
| 2026-08-13 | GCZ6 | 390 | 930 |  |
| 2026-08-14 | GCZ6 | 390 | 929 |  |
| 2026-08-17 | GCZ6 | 390 | 930 |  |
| 2026-08-18 | GCZ6 | 390 | 930 |  |
| 2026-08-19 | GCZ6 | 390 | 930 |  |
| 2026-08-20 | GCZ6 | 390 | 930 |  |
| 2026-08-21 | GCZ6 | 390 | 930 |  |
| 2026-08-24 | GCZ6 | 390 | 930 |  |
| 2026-08-25 | GCZ6 | 390 | 930 |  |
| 2026-08-26 | GCZ6 | 390 | 930 |  |
| 2026-08-27 | GCZ6 | 390 | 930 |  |
| 2026-08-28 | GCZ6 | 390 | 929 |  |
| 2026-08-31 | GCZ6 | 390 | 930 |  |
| 2026-09-01 | GCZ6 | 390 | 929 |  |
| 2026-09-02 | GCZ6 | 390 | 930 |  |
| 2026-09-03 | GCZ6 | 390 | 930 |  |
| 2026-09-04 | GCZ6 | 390 | 929 |  |
| 2026-09-07 | GCZ6 | 0 | 506 | - |
| 2026-09-08 | GCZ6 | 390 | 570 |  |
| 2026-09-09 | GCZ6 | 390 | 930 |  |
| 2026-09-10 | GCZ6 | 390 | 930 |  |
| 2026-09-11 | GCZ6 | 390 | 929 |  |
| 2026-09-14 | GCZ6 | 390 | 930 |  |
| 2026-09-15 | GCZ6 | 390 | 930 |  |
| 2026-09-16 | GCZ6 | 390 | 930 |  |
| 2026-09-17 | GCZ6 | 390 | 930 |  |
| 2026-09-18 | GCZ6 | 390 | 930 |  |
| 2026-09-21 | GCZ6 | 390 | 929 |  |
| 2026-09-22 | GCZ6 | 390 | 930 |  |
| 2026-09-23 | GCZ6 | 390 | 930 |  |
| 2026-09-24 | GCZ6 | 390 | 928 |  |

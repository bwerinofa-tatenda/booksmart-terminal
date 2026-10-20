# 30m bias backtest quick run: 5-loss limit, ES at 4 micros (2026-10-20)

**STATUS:** done. **LAST UPDATED:** 2026-10-20. **DONE:** this file. **NEXT:** none. **DECIDED:** run
as a scratchpad wrapper (`quickrun.py`) that patches the engine at c6eb0f60: `MAX_LOSSES = 5`,
`R_FLOOR = -5.0`, `CONTRACTS` 4 for ES and 2 for GC and NQ, set per `simulate` call; "max loss 5"
read as both halves of the 3 / -3R pair. The engine, its frozen CONTRACT and the D650/D651 results
are unchanged. **OPEN:** none. Ruling: `tasks/operator-rulings.md`, 2026-10-20 quick run.

Same on-mark replay snapshot of 2,852 runs, sessions 2026-09-21 to 2026-10-19. The $400 cases are
left out by the operator's word. Dashboard: https://claude.ai/artifact/VJ8NfGvtqXwaK6bzusSho2

| Case | Trades (was) | Mean R (was) | t | Holdout | Total R (was) | Total $ (was) | Edge |
|---|---|---|---|---|---|---|---|
| Base (NONE holds) | 543 (353) | +0.007 (+0.077) | 0.15 | -0.065 | +3.70 (+27.10) | +978 (+3,327) | no |
| Variant (NONE exits) | 537 (337) | -0.045 (-0.038) | -1.33 | -0.053 | -24.26 (-12.68) | -2,583 (-831) | no |
| Hold through flip | 545 (347) | +0.002 (+0.032) | 0.03 | -0.097 | +0.94 (+11.02) | -1,049 (+605) | no |
| Add-ons, shared stop | 490 (306) | -0.021 (+0.031) | -0.41 | -0.105 | -10.49 (+9.40) | +626 (+3,091) | no |
| Add-ons, never loosen | 491 (306) | -0.026 (+0.027) | -0.51 | -0.115 | -12.89 (+8.27) | +243 (+3,001) | no |

Readings (mechanism): the looser limit lets each product trade on after its third loss, about 190
more trades in the base case, and those trades lose: base total R falls from +27.10 to +3.70. ES
at 4 micros doubles ES dollars, and ES is the losing product in every case (base -$1,540), so the
pooled dollars fall further than the R. R per trade is unchanged by the ES size, apart from add
rounding.

The full engine output follows (the $400 sections cut).

# 30m bias: forward-return check and two-close backtest

Plan: `tasks/bias-backtest-2026-10-19.md`. Input: the replay file `C:/Users/TATEND~1/AppData/Local/Temp/claude/C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal/44364e19-e80a-4699-8b9c-3ea701a103a3/scratchpad/replay_snapshot.jsonl` (2852 runs read, 0 dropped as generated before 2026-09-20 22:00:00+00). Discovery sessions 2026-09-21 to 2026-10-02, holdout 2026-10-05 to 2026-10-19. Edge bar, fixed in advance: pooled mean above zero, session-clustered t of at least 2.0, and a positive mean in both halves. Profit factor and drawdown are in R; exit reasons count contracts.

## Part A: the bias alone, 60-minute forward return

| scope | side | n | mean pts | hit rate | t (pts) | n ATR | mean ATR | t (ATR) |
|---|---|---|---|---|---|---|---|---|
| GC | ALL | 607 | -0.56 | 48.6% | -1.38 | 567 | -0.183 | -1.68 |
| GC | LONG | 280 | -1.23 | 44.6% | -2.51 | 262 | -0.370 | -2.25 |
| GC | SHORT | 327 | 0.02 | 52.0% | 0.02 | 305 | -0.023 | -0.11 |
| ES | ALL | 563 | 0.15 | 51.3% | 0.37 | 530 | -0.031 | -0.30 |
| ES | LONG | 285 | 0.42 | 51.9% | 0.70 | 265 | 0.050 | 0.31 |
| ES | SHORT | 278 | -0.13 | 50.7% | -0.17 | 265 | -0.113 | -0.62 |
| NQ | ALL | 592 | -1.54 | 49.7% | -0.54 | 549 | -0.103 | -0.83 |
| NQ | LONG | 291 | -4.43 | 46.4% | -0.94 | 264 | -0.315 | -1.34 |
| NQ | SHORT | 301 | 1.26 | 52.8% | 0.35 | 285 | 0.094 | 0.62 |
| POOLED | ALL | 1762 | - | 49.6% | - | 1646 | -0.108 | -1.25 |
| POOLED | LONG | 856 | - | 46.9% | - | 791 | -0.211 | -1.42 |
| POOLED | SHORT | 906 | - | 52.0% | - | 855 | -0.012 | -0.09 |

NONE runs, the control for how far the market moved (mean absolute move):

| product | n | mean abs pts | mean abs ATR |
|---|---|---|---|
| GC | 337 | 7.63 | 1.980 |
| ES | 381 | 6.75 | 1.962 |
| NQ | 352 | 41.31 | 1.808 |

By half:

| scope | half | n | mean pts | mean ATR |
|---|---|---|---|---|
| GC | discovery | 286 | 0.06 | -0.063 |
| ES | discovery | 263 | -0.00 | 0.009 |
| NQ | discovery | 281 | -1.41 | -0.034 |
| POOLED | discovery | 778 | - | -0.030 |
| GC | holdout | 321 | -1.11 | -0.292 |
| ES | holdout | 300 | 0.28 | -0.067 |
| NQ | holdout | 311 | -1.65 | -0.165 |
| POOLED | holdout | 868 | - | -0.177 |

**Part A: NO EDGE** by the fixed bar (pooled mean -0.108, clustered t -1.25, discovery mean -0.030, holdout mean -0.177, n=1646). With 21 sessions this is a smoke test, not proof.

#### Timing: Part A, signed ATR by run time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 1114 | -0.150 | 49.3% |
| cash open | 87 | 0.144 | 58.6% |
| midday | 373 | 0.059 | 52.0% |
| close | 72 | -0.612 | 30.6% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 388 | 0.136 | 52.6% |
| Tue | 320 | -0.274 | 48.4% |
| Wed | 299 | -0.242 | 47.8% |
| Thu | 317 | -0.022 | 49.2% |
| Fri | 322 | -0.196 | 49.1% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 450.380, p = 0.0044, which passes at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.

| slot | n | mean |
|---|---|---|
| 00:00 | 37 | 0.654 |
| 00:30 | 36 | -0.384 |
| 01:00 | 38 | -0.258 |
| 01:30 | 31 | -0.136 |
| 02:00 | 34 | 0.595 |
| 02:30 | 34 | -0.279 |
| 03:00 | 45 | 0.874 |
| 03:30 | 35 | 0.029 |
| 04:00 | 38 | 0.104 |
| 04:30 | 35 | -0.380 |
| 05:00 | 43 | 0.072 |
| 05:30 | 37 | -0.614 |
| 06:00 | 30 | -1.069 |
| 06:30 | 37 | -0.856 |
| 07:00 | 37 | -0.682 |
| 07:30 | 43 | 0.418 |
| 08:00 | 37 | -0.773 |
| 08:30 | 43 | -0.804 |
| 09:00 | 43 | -0.638 |
| 09:30 | 41 | 0.116 |
| 10:00 | 46 | 0.169 |
| 10:30 | 45 | -0.554 |
| 11:00 | 45 | 0.333 |
| 11:30 | 39 | -0.074 |
| 12:00 | 40 | 0.805 |
| 12:30 | 45 | 0.241 |
| 13:00 | 38 | -0.789 |
| 13:30 | 39 | 0.273 |
| 14:00 | 40 | -0.121 |
| 14:30 | 42 | 0.381 |
| 15:00 | 40 | -0.698 |
| 15:30 | 32 | -0.505 |
| 16:00 | 36 | 0.039 |
| 19:30 | 39 | -0.660 |
| 20:00 | 46 | -0.953 |
| 20:30 | 44 | 0.142 |
| 21:00 | 44 | -0.435 |
| 21:30 | 38 | 0.185 |
| 22:00 | 45 | 0.400 |
| 22:30 | 32 | 0.453 |
| 23:00 | 43 | 0.737 |
| 23:30 | 34 | -0.432 |


| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 72 | 0.164 | 56.9% |
| 2026-09-22 | 77 | 0.166 | 54.5% |
| 2026-09-23 | 70 | -0.982 | 37.1% |
| 2026-09-24 | 80 | 0.110 | 56.2% |
| 2026-09-25 | 85 | 0.449 | 56.5% |
| 2026-09-28 | 76 | 0.568 | 59.2% |
| 2026-09-29 | 81 | -0.387 | 48.1% |
| 2026-09-30 | 72 | 0.166 | 48.6% |
| 2026-10-01 | 85 | 0.077 | 48.2% |
| 2026-10-02 | 80 | -0.709 | 50.0% |
| 2026-10-05 | 76 | 0.293 | 51.3% |
| 2026-10-06 | 74 | -0.460 | 43.2% |
| 2026-10-07 | 71 | 0.309 | 59.2% |
| 2026-10-08 | 77 | 0.088 | 54.5% |
| 2026-10-09 | 80 | -0.540 | 37.5% |
| 2026-10-12 | 83 | -0.140 | 47.0% |
| 2026-10-13 | 88 | -0.397 | 47.7% |
| 2026-10-14 | 86 | -0.437 | 46.5% |
| 2026-10-15 | 75 | -0.387 | 37.3% |
| 2026-10-16 | 77 | -0.018 | 51.9% |
| 2026-10-19 | 81 | -0.157 | 49.4% |

## Part B: the two-close strategy

### base case (NONE holds)

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 186 | 45.2% | 0.043 | 7.96 | -111 | 1.09 | 11.25 | 43.1% | 40.3% / 25.8% | 0 |
| ES | 171 | 40.9% | -0.099 | -16.95 | -1540 | 0.83 | 26.41 | 45.6% | 36.3% / 22.8% | 4 |
| NQ | 186 | 44.6% | 0.068 | 12.68 | 2629 | 1.15 | 13.50 | 41.3% | 38.7% / 24.7% | 0 |
| POOLED | 543 | 43.6% | 0.007 | 3.70 | 978 | 1.01 | 25.52 | 43.3% | 38.5% / 24.5% | 4 |

Exit reasons, counted per contract:

| scope | breakeven | flip | news | stop | tp1 | tp2 |
|---|---|---|---|---|---|---|
| GC | 23 | 62 | 2 | 162 | 75 | 48 |
| ES | 38 | 130 | 2 | 312 | 124 | 78 |
| NQ | 20 | 84 | 0 | 150 | 72 | 46 |
| POOLED | 81 | 276 | 4 | 624 | 271 | 172 |

Skipped signals by reason:

| product | daily_limit | news | no_atr | position_open |
|---|---|---|---|---|
| GC | 366 | 3 | 42 | 299 |
| ES | 278 | 3 | 26 | 316 |
| NQ | 343 | 4 | 40 | 264 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 86 | 45.3% | 0.048 | 4.13 |
| ES | discovery | 82 | 43.9% | -0.017 | -1.41 |
| NQ | discovery | 99 | 50.5% | 0.192 | 18.98 |
| POOLED | discovery | 267 | 46.8% | 0.081 | 21.70 |
| GC | holdout | 100 | 45.0% | 0.038 | 3.84 |
| ES | holdout | 89 | 38.2% | -0.175 | -15.54 |
| NQ | holdout | 87 | 37.9% | -0.072 | -6.30 |
| POOLED | holdout | 276 | 40.6% | -0.065 | -18.00 |

**Part B, base case (NONE holds): NO EDGE** by the fixed bar (pooled mean 0.007, clustered t 0.15, discovery mean 0.081, holdout mean -0.065, n=543). With 21 sessions this is a smoke test, not proof.

#### Timing: Part B, base case (NONE holds), net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 489 | 0.010 | 43.8% |
| cash open | 18 | 0.093 | 50.0% |
| midday | 30 | -0.049 | 40.0% |
| close | 6 | -0.217 | 33.3% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 122 | -0.053 | 41.0% |
| Tue | 99 | -0.031 | 41.4% |
| Wed | 96 | -0.057 | 40.6% |
| Thu | 118 | 0.111 | 50.0% |
| Fri | 108 | 0.051 | 44.4% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 30.673, p = 0.8534, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 11:30 (n=2), 12:00 (n=4), 12:30 (n=4), 13:00 (n=3), 13:30 (n=2), 14:00 (n=1), 14:30 (n=2), 15:00 (n=3), 15:30 (n=3), 16:00 (n=1), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 25 | 0.138 | 52.0% |
| 2026-09-22 | 23 | -0.142 | 34.8% |
| 2026-09-23 | 21 | -0.284 | 28.6% |
| 2026-09-24 | 31 | 0.170 | 51.6% |
| 2026-09-25 | 35 | 0.331 | 57.1% |
| 2026-09-28 | 29 | 0.204 | 48.3% |
| 2026-09-29 | 27 | 0.108 | 51.9% |
| 2026-09-30 | 22 | -0.073 | 45.5% |
| 2026-10-01 | 30 | 0.224 | 50.0% |
| 2026-10-02 | 24 | -0.139 | 37.5% |
| 2026-10-05 | 20 | -0.440 | 25.0% |
| 2026-10-06 | 20 | -0.413 | 25.0% |
| 2026-10-07 | 27 | 0.089 | 44.4% |
| 2026-10-08 | 30 | 0.164 | 53.3% |
| 2026-10-09 | 28 | 0.085 | 46.4% |
| 2026-10-12 | 24 | -0.171 | 37.5% |
| 2026-10-13 | 29 | 0.191 | 48.3% |
| 2026-10-14 | 26 | -0.012 | 42.3% |
| 2026-10-15 | 27 | -0.141 | 44.4% |
| 2026-10-16 | 21 | -0.244 | 28.6% |
| 2026-10-19 | 24 | -0.120 | 37.5% |

### variant (NONE exits)

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 198 | 47.5% | 0.021 | 4.24 | 648 | 1.06 | 9.09 | 46.1% | 25.8% / 15.2% | 0 |
| ES | 164 | 37.2% | -0.113 | -18.52 | -1729 | 0.75 | 25.86 | 44.0% | 23.2% / 14.6% | 4 |
| NQ | 175 | 40.0% | -0.057 | -9.98 | -1501 | 0.86 | 13.35 | 43.7% | 22.3% / 13.1% | 0 |
| POOLED | 537 | 41.9% | -0.045 | -24.26 | -2583 | 0.89 | 28.48 | 44.8% | 23.8% / 14.3% | 4 |

Exit reasons, counted per contract:

| scope | breakeven | flip | none | stop | tp1 | tp2 |
|---|---|---|---|---|---|---|
| GC | 15 | 47 | 135 | 118 | 51 | 30 |
| ES | 14 | 80 | 262 | 176 | 76 | 48 |
| NQ | 10 | 40 | 130 | 108 | 39 | 23 |
| POOLED | 39 | 167 | 527 | 402 | 166 | 101 |

Skipped signals by reason:

| product | daily_limit | news | no_atr | position_open |
|---|---|---|---|---|
| GC | 356 | 3 | 42 | 296 |
| ES | 337 | 3 | 26 | 262 |
| NQ | 401 | 4 | 42 | 219 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 97 | 49.5% | 0.054 | 5.26 |
| ES | discovery | 77 | 36.4% | -0.128 | -9.87 |
| NQ | discovery | 84 | 40.5% | -0.059 | -4.92 |
| POOLED | discovery | 258 | 42.6% | -0.037 | -9.53 |
| GC | holdout | 101 | 45.5% | -0.010 | -1.02 |
| ES | holdout | 87 | 37.9% | -0.099 | -8.65 |
| NQ | holdout | 91 | 39.6% | -0.056 | -5.05 |
| POOLED | holdout | 279 | 41.2% | -0.053 | -14.73 |

**Part B, variant (NONE exits): NO EDGE** by the fixed bar (pooled mean -0.045, clustered t -1.33, discovery mean -0.037, holdout mean -0.053, n=537). With 21 sessions this is a smoke test, not proof.

#### Timing: Part B, variant (NONE exits), net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 495 | -0.048 | 42.0% |
| cash open | 12 | 0.295 | 50.0% |
| midday | 24 | -0.131 | 37.5% |
| close | 6 | -0.179 | 33.3% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 129 | -0.108 | 42.6% |
| Tue | 94 | -0.123 | 36.2% |
| Wed | 99 | -0.017 | 40.4% |
| Thu | 115 | 0.054 | 48.7% |
| Fri | 100 | -0.032 | 40.0% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 18.598, p = 0.8844, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 08:00 (n=4), 10:30 (n=4), 11:30 (n=1), 12:00 (n=4), 12:30 (n=2), 13:00 (n=2), 13:30 (n=1), 14:00 (n=3), 14:30 (n=2), 15:00 (n=4), 15:30 (n=2), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 27 | -0.062 | 48.1% |
| 2026-09-22 | 24 | -0.236 | 37.5% |
| 2026-09-23 | 21 | -0.277 | 28.6% |
| 2026-09-24 | 34 | 0.143 | 55.9% |
| 2026-09-25 | 31 | 0.200 | 51.6% |
| 2026-09-28 | 30 | 0.021 | 50.0% |
| 2026-09-29 | 21 | -0.174 | 28.6% |
| 2026-09-30 | 24 | -0.017 | 41.7% |
| 2026-10-01 | 24 | -0.086 | 37.5% |
| 2026-10-02 | 22 | -0.087 | 31.8% |
| 2026-10-05 | 21 | -0.397 | 28.6% |
| 2026-10-06 | 22 | -0.141 | 31.8% |
| 2026-10-07 | 27 | 0.194 | 44.4% |
| 2026-10-08 | 27 | 0.163 | 48.1% |
| 2026-10-09 | 24 | -0.089 | 37.5% |
| 2026-10-12 | 25 | -0.103 | 40.0% |
| 2026-10-13 | 27 | 0.032 | 44.4% |
| 2026-10-14 | 27 | -0.026 | 44.4% |
| 2026-10-15 | 30 | -0.035 | 50.0% |
| 2026-10-16 | 23 | -0.231 | 34.8% |
| 2026-10-19 | 26 | -0.077 | 42.3% |

### hold through the flip (flip exit off)

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 191 | 47.6% | 0.106 | 20.33 | 1206 | 1.20 | 9.79 | 43.2% | 47.6% / 34.0% | 0 |
| ES | 171 | 42.1% | -0.110 | -18.86 | -1827 | 0.83 | 29.10 | 46.8% | 42.1% / 26.9% | 4 |
| NQ | 183 | 44.3% | -0.003 | -0.53 | -428 | 0.99 | 15.43 | 44.4% | 44.3% / 27.9% | 0 |
| POOLED | 545 | 44.8% | 0.002 | 0.94 | -1049 | 1.00 | 35.24 | 44.7% | 44.8% / 29.7% | 4 |

Exit reasons, counted per contract:

| scope | breakeven | news | stop | tp1 | tp2 |
|---|---|---|---|---|---|
| GC | 26 | 0 | 200 | 91 | 65 |
| ES | 48 | 4 | 396 | 144 | 92 |
| NQ | 29 | 1 | 204 | 81 | 51 |
| POOLED | 103 | 5 | 800 | 316 | 208 |

Skipped signals by reason:

| product | daily_limit | news | no_atr | position_open |
|---|---|---|---|---|
| GC | 292 | 3 | 33 | 375 |
| ES | 244 | 3 | 27 | 351 |
| NQ | 275 | 4 | 38 | 339 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 95 | 49.5% | 0.179 | 16.97 |
| ES | discovery | 83 | 45.8% | 0.023 | 1.89 |
| NQ | discovery | 91 | 47.3% | 0.096 | 8.77 |
| POOLED | discovery | 269 | 47.6% | 0.103 | 27.64 |
| GC | holdout | 96 | 45.8% | 0.035 | 3.36 |
| ES | holdout | 88 | 38.6% | -0.236 | -20.76 |
| NQ | holdout | 92 | 41.3% | -0.101 | -9.30 |
| POOLED | holdout | 276 | 42.0% | -0.097 | -26.69 |

**Part B, hold through the flip (flip exit off): NO EDGE** by the fixed bar (pooled mean 0.002, clustered t 0.03, discovery mean 0.103, holdout mean -0.097, n=545). With 21 sessions this is a smoke test, not proof.

#### Timing: Part B, hold through the flip (flip exit off), net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 477 | 0.022 | 45.3% |
| cash open | 18 | 0.238 | 55.6% |
| midday | 41 | -0.195 | 39.0% |
| close | 9 | -0.673 | 22.2% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 121 | -0.096 | 40.5% |
| Tue | 99 | -0.019 | 43.4% |
| Wed | 94 | -0.153 | 39.4% |
| Thu | 120 | 0.207 | 52.5% |
| Fri | 111 | 0.035 | 46.8% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 56.876, p = 0.3695, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 11:30 (n=2), 12:30 (n=4), 13:30 (n=1), 14:00 (n=1), 14:30 (n=1), 15:30 (n=3), 16:00 (n=1), 16:30 (n=1), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 24 | 0.123 | 50.0% |
| 2026-09-22 | 21 | -0.204 | 33.3% |
| 2026-09-23 | 21 | -0.354 | 28.6% |
| 2026-09-24 | 32 | 0.254 | 53.1% |
| 2026-09-25 | 37 | 0.464 | 62.2% |
| 2026-09-28 | 32 | 0.230 | 53.1% |
| 2026-09-29 | 26 | 0.146 | 50.0% |
| 2026-09-30 | 21 | -0.224 | 38.1% |
| 2026-10-01 | 33 | 0.333 | 54.5% |
| 2026-10-02 | 22 | -0.287 | 31.8% |
| 2026-10-05 | 20 | -0.487 | 25.0% |
| 2026-10-06 | 22 | -0.228 | 36.4% |
| 2026-10-07 | 28 | 0.105 | 50.0% |
| 2026-10-08 | 30 | 0.116 | 53.3% |
| 2026-10-09 | 29 | 0.034 | 48.3% |
| 2026-10-12 | 22 | -0.249 | 31.8% |
| 2026-10-13 | 30 | 0.122 | 50.0% |
| 2026-10-14 | 24 | -0.216 | 37.5% |
| 2026-10-15 | 25 | 0.091 | 48.0% |
| 2026-10-16 | 23 | -0.348 | 34.8% |
| 2026-10-19 | 23 | -0.289 | 34.8% |

### add-ons (up to 2 adds, shared stop)

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 168 | 38.7% | 0.018 | 3.10 | 12 | 1.03 | 10.84 | 37.9% | 39.3% / 22.6% | 0 |
| ES | 151 | 32.5% | -0.152 | -22.94 | -1227 | 0.80 | 36.39 | 37.6% | 34.4% / 23.2% | 4 |
| NQ | 171 | 38.6% | 0.055 | 9.34 | 1841 | 1.10 | 16.36 | 36.3% | 37.4% / 24.6% | 0 |
| POOLED | 490 | 36.7% | -0.021 | -10.49 | 626 | 0.96 | 33.74 | 37.6% | 37.1% / 23.5% | 4 |

Exit reasons, counted per contract:

| scope | breakeven | flip | news | stop | tp1 | tp2 |
|---|---|---|---|---|---|---|
| GC | 18 | 65 | 2 | 205 | 93 | 51 |
| ES | 30 | 102 | 5 | 505 | 161 | 98 |
| NQ | 16 | 86 | 0 | 207 | 85 | 51 |
| POOLED | 64 | 253 | 7 | 917 | 339 | 200 |

Skipped signals by reason:

| product | add_cap | daily_limit | news | no_atr | same_run |
|---|---|---|---|---|---|
| GC | 18 | 412 | 3 | 42 | 207 |
| ES | 17 | 315 | 3 | 26 | 211 |
| NQ | 11 | 360 | 4 | 42 | 203 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 78 | 38.5% | 0.000 | 0.02 |
| ES | discovery | 76 | 38.2% | -0.069 | -5.26 |
| NQ | discovery | 92 | 45.7% | 0.221 | 20.34 |
| POOLED | discovery | 246 | 41.1% | 0.061 | 15.10 |
| GC | holdout | 90 | 38.9% | 0.034 | 3.08 |
| ES | holdout | 75 | 26.7% | -0.236 | -17.68 |
| NQ | holdout | 79 | 30.4% | -0.139 | -11.00 |
| POOLED | holdout | 244 | 32.4% | -0.105 | -25.59 |

**Part B, add-ons (up to 2 adds, shared stop): NO EDGE** by the fixed bar (pooled mean -0.021, clustered t -0.41, discovery mean 0.061, holdout mean -0.105, n=490). With 21 sessions this is a smoke test, not proof.

#### Timing: Part B, add-ons (up to 2 adds, shared stop), net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 461 | -0.033 | 36.9% |
| cash open | 11 | 0.507 | 36.4% |
| midday | 15 | -0.048 | 33.3% |
| close | 3 | -0.041 | 33.3% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 107 | -0.094 | 32.7% |
| Tue | 89 | -0.092 | 32.6% |
| Wed | 90 | -0.085 | 35.6% |
| Thu | 107 | 0.146 | 43.9% |
| Fri | 97 | -0.002 | 38.1% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 53.678, p = 0.6770, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 10:00 (n=4), 10:30 (n=4), 11:00 (n=3), 11:30 (n=1), 12:00 (n=2), 12:30 (n=2), 13:00 (n=1), 13:30 (n=1), 14:00 (n=1), 15:00 (n=1), 15:30 (n=2), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 23 | 0.186 | 47.8% |
| 2026-09-22 | 22 | -0.104 | 31.8% |
| 2026-09-23 | 21 | -0.220 | 28.6% |
| 2026-09-24 | 29 | 0.105 | 48.3% |
| 2026-09-25 | 33 | 0.333 | 54.5% |
| 2026-09-28 | 24 | 0.121 | 37.5% |
| 2026-09-29 | 23 | -0.029 | 34.8% |
| 2026-09-30 | 21 | -0.165 | 38.1% |
| 2026-10-01 | 28 | 0.268 | 46.4% |
| 2026-10-02 | 22 | -0.117 | 31.8% |
| 2026-10-05 | 18 | -0.537 | 16.7% |
| 2026-10-06 | 18 | -0.409 | 16.7% |
| 2026-10-07 | 25 | 0.159 | 40.0% |
| 2026-10-08 | 27 | 0.322 | 44.4% |
| 2026-10-09 | 23 | -0.119 | 34.8% |
| 2026-10-12 | 19 | -0.266 | 21.1% |
| 2026-10-13 | 26 | 0.080 | 42.3% |
| 2026-10-14 | 23 | -0.156 | 34.8% |
| 2026-10-15 | 23 | -0.159 | 34.8% |
| 2026-10-16 | 19 | -0.306 | 21.1% |
| 2026-10-19 | 23 | -0.108 | 34.8% |

Add counts (positions by number of adds, and adds by contract count):

| scope | positions | 1 add | 2 adds | adds of 1 | adds of 2 | adds of 3 | adds of 4 | adds of 5 | adds of 6 |
|---|---|---|---|---|---|---|---|---|---|
| GC | 168 | 37 | 12 | 28 | 29 | 4 | 0 | 0 | 0 |
| ES | 151 | 41 | 18 | 0 | 0 | 27 | 37 | 10 | 3 |
| NQ | 171 | 42 | 10 | 24 | 35 | 3 | 0 | 0 | 0 |
| POOLED | 490 | 120 | 40 | 52 | 64 | 34 | 37 | 10 | 3 |

### add-ons, stops never loosen

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 168 | 38.7% | 0.020 | 3.31 | 21 | 1.03 | 10.86 | 37.9% | 39.3% / 22.6% | 0 |
| ES | 151 | 32.5% | -0.167 | -25.15 | -1501 | 0.78 | 38.61 | 38.2% | 34.4% / 21.9% | 4 |
| NQ | 172 | 39.0% | 0.052 | 8.95 | 1724 | 1.10 | 17.11 | 36.7% | 37.2% / 24.4% | 0 |
| POOLED | 491 | 36.9% | -0.026 | -12.89 | 243 | 0.96 | 36.29 | 37.9% | 37.1% / 23.0% | 4 |

Exit reasons, counted per contract:

| scope | breakeven | flip | news | stop | tp1 | tp2 |
|---|---|---|---|---|---|---|
| GC | 19 | 63 | 2 | 206 | 93 | 51 |
| ES | 34 | 102 | 5 | 505 | 161 | 94 |
| NQ | 20 | 84 | 0 | 207 | 85 | 51 |
| POOLED | 73 | 249 | 7 | 918 | 339 | 196 |

Skipped signals by reason:

| product | add_cap | daily_limit | news | no_atr | same_run |
|---|---|---|---|---|---|
| GC | 18 | 412 | 3 | 42 | 207 |
| ES | 17 | 315 | 3 | 26 | 211 |
| NQ | 11 | 359 | 4 | 42 | 203 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 78 | 38.5% | 0.000 | 0.00 |
| ES | discovery | 76 | 38.2% | -0.072 | -5.43 |
| NQ | discovery | 92 | 45.7% | 0.225 | 20.70 |
| POOLED | discovery | 246 | 41.1% | 0.062 | 15.26 |
| GC | holdout | 90 | 38.9% | 0.037 | 3.31 |
| ES | holdout | 75 | 26.7% | -0.263 | -19.72 |
| NQ | holdout | 80 | 31.2% | -0.147 | -11.74 |
| POOLED | holdout | 245 | 32.7% | -0.115 | -28.15 |

**Part B, add-ons, stops never loosen: NO EDGE** by the fixed bar (pooled mean -0.026, clustered t -0.51, discovery mean 0.062, holdout mean -0.115, n=491). With 21 sessions this is a smoke test, not proof.

#### Timing: Part B, add-ons, stops never loosen, net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 461 | -0.037 | 37.1% |
| cash open | 12 | 0.395 | 33.3% |
| midday | 15 | -0.038 | 33.3% |
| close | 3 | -0.041 | 33.3% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 107 | -0.092 | 32.7% |
| Tue | 89 | -0.090 | 32.6% |
| Wed | 91 | -0.106 | 36.3% |
| Thu | 107 | 0.138 | 43.9% |
| Fri | 97 | -0.001 | 38.1% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 54.960, p = 0.6865, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 10:30 (n=4), 11:00 (n=3), 11:30 (n=1), 12:00 (n=2), 12:30 (n=2), 13:00 (n=1), 13:30 (n=1), 14:00 (n=1), 15:00 (n=1), 15:30 (n=2), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 23 | 0.186 | 47.8% |
| 2026-09-22 | 22 | -0.104 | 31.8% |
| 2026-09-23 | 21 | -0.220 | 28.6% |
| 2026-09-24 | 29 | 0.105 | 48.3% |
| 2026-09-25 | 33 | 0.328 | 54.5% |
| 2026-09-28 | 24 | 0.127 | 37.5% |
| 2026-09-29 | 23 | -0.021 | 34.8% |
| 2026-09-30 | 21 | -0.165 | 38.1% |
| 2026-10-01 | 28 | 0.268 | 46.4% |
| 2026-10-02 | 22 | -0.117 | 31.8% |
| 2026-10-05 | 18 | -0.537 | 16.7% |
| 2026-10-06 | 18 | -0.409 | 16.7% |
| 2026-10-07 | 26 | 0.079 | 42.3% |
| 2026-10-08 | 27 | 0.328 | 44.4% |
| 2026-10-09 | 23 | -0.119 | 34.8% |
| 2026-10-12 | 19 | -0.266 | 21.1% |
| 2026-10-13 | 26 | 0.080 | 42.3% |
| 2026-10-14 | 23 | -0.156 | 34.8% |
| 2026-10-15 | 23 | -0.203 | 34.8% |
| 2026-10-16 | 19 | -0.294 | 21.1% |
| 2026-10-19 | 23 | -0.108 | 34.8% |

Add counts (positions by number of adds, and adds by contract count):

| scope | positions | 1 add | 2 adds | adds of 1 | adds of 2 | adds of 3 | adds of 4 | adds of 5 | adds of 6 |
|---|---|---|---|---|---|---|---|---|---|
| GC | 168 | 37 | 12 | 28 | 29 | 4 | 0 | 0 | 0 |
| ES | 151 | 41 | 18 | 0 | 0 | 27 | 37 | 10 | 3 |
| NQ | 172 | 42 | 10 | 24 | 35 | 3 | 0 | 0 | 0 |
| POOLED | 491 | 120 | 40 | 52 | 64 | 34 | 37 | 10 | 3 |



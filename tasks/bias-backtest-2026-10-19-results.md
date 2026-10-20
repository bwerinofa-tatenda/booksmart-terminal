# 30m bias: forward-return check and two-close backtest

Plan: `tasks/bias-backtest-2026-10-19.md`. Input: the replay file `D:/booksmart-data/research/bias_replay_2026-10-19.jsonl` (2852 runs read, 0 dropped as generated before 2026-09-20 22:00:00+00). Discovery sessions 2026-09-21 to 2026-10-02, holdout 2026-10-05 to 2026-10-19. Edge bar, fixed in advance: pooled mean above zero, session-clustered t of at least 2.0, and a positive mean in both halves. Profit factor and drawdown are in R; exit reasons count contracts.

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
| GC | 125 | 50.4% | 0.154 | 19.25 | 1962 | 1.34 | 6.24 | 43.1% | 46.4% / 28.0% | 0 |
| ES | 110 | 43.6% | -0.025 | -2.79 | 44 | 0.96 | 13.83 | 44.8% | 39.1% / 28.2% | 4 |
| NQ | 118 | 46.6% | 0.090 | 10.64 | 1321 | 1.20 | 10.73 | 42.2% | 39.8% / 24.6% | 0 |
| POOLED | 353 | 47.0% | 0.077 | 27.10 | 3327 | 1.16 | 15.10 | 43.4% | 41.9% / 26.9% | 4 |

Exit reasons, counted per contract:

| scope | breakeven | flip | news | stop | tp1 | tp2 |
|---|---|---|---|---|---|---|
| GC | 19 | 44 | 0 | 94 | 58 | 35 |
| ES | 11 | 34 | 1 | 100 | 43 | 31 |
| NQ | 14 | 54 | 0 | 92 | 47 | 29 |
| POOLED | 44 | 132 | 1 | 286 | 148 | 95 |

Skipped signals by reason:

| product | daily_limit | news | no_atr | position_open |
|---|---|---|---|---|
| GC | 525 | 3 | 42 | 216 |
| ES | 458 | 3 | 26 | 198 |
| NQ | 527 | 4 | 42 | 170 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 60 | 51.7% | 0.207 | 12.43 |
| ES | discovery | 52 | 44.2% | 0.022 | 1.13 |
| NQ | discovery | 67 | 55.2% | 0.271 | 18.13 |
| POOLED | discovery | 179 | 50.8% | 0.177 | 31.69 |
| GC | holdout | 65 | 49.2% | 0.105 | 6.82 |
| ES | holdout | 58 | 43.1% | -0.068 | -3.92 |
| NQ | holdout | 51 | 35.3% | -0.147 | -7.49 |
| POOLED | holdout | 174 | 43.1% | -0.026 | -4.59 |

**Part B, base case (NONE holds): NO EDGE** by the fixed bar (pooled mean 0.077, clustered t 1.70, discovery mean 0.177, holdout mean -0.026, n=353). With 21 sessions this is a smoke test, not proof.

#### Timing: Part B, base case (NONE holds), net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 343 | 0.059 | 46.1% |
| cash open | 3 | 1.318 | 100.0% |
| midday | 4 | 0.305 | 75.0% |
| close | 3 | 0.598 | 66.7% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 83 | 0.089 | 47.0% |
| Tue | 67 | 0.100 | 46.3% |
| Wed | 66 | 0.039 | 47.0% |
| Thu | 71 | 0.088 | 49.3% |
| Fri | 66 | 0.064 | 45.5% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 19.772, p = 0.8404, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 02:30 (n=3), 05:30 (n=3), 06:00 (n=3), 06:30 (n=4), 08:00 (n=1), 08:30 (n=1), 09:00 (n=3), 09:30 (n=2), 10:00 (n=1), 10:30 (n=1), 11:30 (n=1), 12:30 (n=1), 14:30 (n=1), 15:00 (n=1), 15:30 (n=2), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 21 | 0.361 | 61.9% |
| 2026-09-22 | 16 | 0.103 | 43.8% |
| 2026-09-23 | 15 | -0.007 | 40.0% |
| 2026-09-24 | 18 | 0.100 | 50.0% |
| 2026-09-25 | 22 | 0.307 | 59.1% |
| 2026-09-28 | 20 | 0.388 | 55.0% |
| 2026-09-29 | 19 | 0.180 | 52.6% |
| 2026-09-30 | 17 | 0.001 | 52.9% |
| 2026-10-01 | 18 | 0.278 | 50.0% |
| 2026-10-02 | 13 | -0.168 | 30.8% |
| 2026-10-05 | 12 | -0.278 | 25.0% |
| 2026-10-06 | 13 | -0.324 | 30.8% |
| 2026-10-07 | 15 | 0.039 | 40.0% |
| 2026-10-08 | 17 | -0.005 | 47.1% |
| 2026-10-09 | 17 | 0.062 | 47.1% |
| 2026-10-12 | 14 | -0.330 | 35.7% |
| 2026-10-13 | 19 | 0.307 | 52.6% |
| 2026-10-14 | 19 | 0.112 | 52.6% |
| 2026-10-15 | 18 | -0.028 | 50.0% |
| 2026-10-16 | 14 | -0.101 | 35.7% |
| 2026-10-19 | 16 | 0.001 | 43.8% |

### variant (NONE exits)

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 125 | 49.6% | 0.045 | 5.60 | 691 | 1.12 | 6.57 | 46.8% | 28.8% / 17.6% | 0 |
| ES | 104 | 39.4% | -0.101 | -10.51 | -441 | 0.78 | 17.08 | 45.5% | 22.1% / 15.4% | 3 |
| NQ | 108 | 41.7% | -0.072 | -7.77 | -1081 | 0.82 | 12.74 | 46.5% | 21.3% / 11.1% | 0 |
| POOLED | 337 | 43.9% | -0.038 | -12.68 | -831 | 0.91 | 26.60 | 46.3% | 24.3% / 14.8% | 3 |

Exit reasons, counted per contract:

| scope | breakeven | flip | none | stop | tp1 | tp2 |
|---|---|---|---|---|---|---|
| GC | 11 | 25 | 80 | 76 | 36 | 22 |
| ES | 3 | 20 | 90 | 56 | 23 | 16 |
| NQ | 7 | 27 | 79 | 68 | 23 | 12 |
| POOLED | 21 | 72 | 249 | 200 | 82 | 50 |

Skipped signals by reason:

| product | daily_limit | news | no_atr | position_open |
|---|---|---|---|---|
| GC | 554 | 3 | 42 | 182 |
| ES | 501 | 3 | 26 | 166 |
| NQ | 574 | 4 | 42 | 138 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 65 | 53.8% | 0.101 | 6.57 |
| ES | discovery | 45 | 33.3% | -0.228 | -10.27 |
| NQ | discovery | 53 | 43.4% | -0.110 | -5.84 |
| POOLED | discovery | 163 | 44.8% | -0.059 | -9.54 |
| GC | holdout | 60 | 45.0% | -0.016 | -0.97 |
| ES | holdout | 59 | 44.1% | -0.004 | -0.24 |
| NQ | holdout | 55 | 40.0% | -0.035 | -1.93 |
| POOLED | holdout | 174 | 43.1% | -0.018 | -3.14 |

**Part B, variant (NONE exits): NO EDGE** by the fixed bar (pooled mean -0.038, clustered t -0.90, discovery mean -0.059, holdout mean -0.018, n=337). With 21 sessions this is a smoke test, not proof.

#### Timing: Part B, variant (NONE exits), net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 333 | -0.036 | 44.1% |
| cash open | 2 | 0.308 | 50.0% |
| midday | 2 | -0.605 | 0.0% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 85 | -0.059 | 47.1% |
| Tue | 61 | -0.010 | 41.0% |
| Wed | 59 | -0.092 | 39.0% |
| Thu | 72 | -0.022 | 50.0% |
| Fri | 60 | -0.001 | 40.0% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 11.800, p = 0.8761, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 02:30 (n=4), 04:30 (n=2), 05:30 (n=3), 06:00 (n=3), 06:30 (n=4), 08:30 (n=2), 09:00 (n=3), 09:30 (n=1), 10:00 (n=1), 10:30 (n=1), 12:30 (n=1), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 19 | -0.035 | 52.6% |
| 2026-09-22 | 17 | -0.045 | 47.1% |
| 2026-09-23 | 15 | -0.115 | 40.0% |
| 2026-09-24 | 22 | 0.071 | 59.1% |
| 2026-09-25 | 16 | 0.142 | 43.8% |
| 2026-09-28 | 23 | 0.159 | 60.9% |
| 2026-09-29 | 11 | -0.349 | 18.2% |
| 2026-09-30 | 16 | -0.164 | 43.8% |
| 2026-10-01 | 11 | -0.551 | 18.2% |
| 2026-10-02 | 13 | -0.102 | 30.8% |
| 2026-10-05 | 13 | -0.340 | 30.8% |
| 2026-10-06 | 13 | -0.052 | 30.8% |
| 2026-10-07 | 15 | 0.205 | 40.0% |
| 2026-10-08 | 17 | 0.081 | 47.1% |
| 2026-10-09 | 15 | -0.090 | 40.0% |
| 2026-10-12 | 13 | -0.363 | 30.8% |
| 2026-10-13 | 20 | 0.235 | 55.0% |
| 2026-10-14 | 13 | -0.320 | 30.8% |
| 2026-10-15 | 22 | 0.068 | 59.1% |
| 2026-10-16 | 16 | 0.021 | 43.8% |
| 2026-10-19 | 17 | 0.069 | 47.1% |


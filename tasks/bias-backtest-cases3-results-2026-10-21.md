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

### hold through the flip (flip exit off)

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 121 | 47.9% | 0.116 | 14.00 | 954 | 1.21 | 13.66 | 43.1% | 47.9% / 34.7% | 0 |
| ES | 113 | 45.1% | -0.036 | -4.12 | -221 | 0.94 | 15.56 | 46.7% | 45.1% / 30.1% | 4 |
| NQ | 113 | 44.2% | 0.010 | 1.14 | -128 | 1.02 | 17.21 | 43.8% | 44.2% / 29.2% | 0 |
| POOLED | 347 | 45.8% | 0.032 | 11.02 | 605 | 1.06 | 25.15 | 44.5% | 45.8% / 31.4% | 4 |

Exit reasons, counted per contract:

| scope | breakeven | news | stop | tp1 | tp2 |
|---|---|---|---|---|---|
| GC | 16 | 0 | 126 | 58 | 42 |
| ES | 16 | 1 | 124 | 51 | 34 |
| NQ | 16 | 1 | 126 | 50 | 33 |
| POOLED | 48 | 2 | 376 | 159 | 109 |

Skipped signals by reason:

| product | daily_limit | news | no_atr | position_open |
|---|---|---|---|---|
| GC | 514 | 3 | 39 | 236 |
| ES | 427 | 3 | 26 | 227 |
| NQ | 518 | 4 | 42 | 186 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 56 | 46.4% | 0.119 | 6.67 |
| ES | discovery | 52 | 44.2% | -0.004 | -0.22 |
| NQ | discovery | 64 | 53.1% | 0.223 | 14.27 |
| POOLED | discovery | 172 | 48.3% | 0.120 | 20.72 |
| GC | holdout | 65 | 49.2% | 0.113 | 7.33 |
| ES | holdout | 61 | 45.9% | -0.064 | -3.90 |
| NQ | holdout | 49 | 32.7% | -0.268 | -13.13 |
| POOLED | holdout | 175 | 43.4% | -0.055 | -9.70 |

**Part B, hold through the flip (flip exit off): NO EDGE** by the fixed bar (pooled mean 0.032, clustered t 0.51, discovery mean 0.120, holdout mean -0.055, n=347). With 21 sessions this is a smoke test, not proof.

#### Timing: Part B, hold through the flip (flip exit off), net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 333 | 0.037 | 45.9% |
| cash open | 5 | -0.158 | 40.0% |
| midday | 7 | -0.029 | 42.9% |
| close | 2 | -0.202 | 50.0% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 77 | -0.008 | 42.9% |
| Tue | 69 | 0.083 | 47.8% |
| Wed | 61 | -0.136 | 41.0% |
| Thu | 72 | 0.154 | 50.0% |
| Fri | 68 | 0.046 | 47.1% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 21.810, p = 0.9148, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 02:30 (n=3), 05:30 (n=1), 06:00 (n=3), 08:00 (n=2), 08:30 (n=1), 09:00 (n=4), 09:30 (n=1), 10:00 (n=4), 10:30 (n=1), 11:00 (n=1), 11:30 (n=1), 12:00 (n=1), 12:30 (n=1), 14:00 (n=1), 14:30 (n=1), 15:00 (n=1), 15:30 (n=1), 16:30 (n=1), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 18 | 0.209 | 55.6% |
| 2026-09-22 | 15 | -0.048 | 40.0% |
| 2026-09-23 | 15 | -0.066 | 40.0% |
| 2026-09-24 | 18 | 0.176 | 50.0% |
| 2026-09-25 | 23 | 0.459 | 60.9% |
| 2026-09-28 | 21 | 0.394 | 57.1% |
| 2026-09-29 | 18 | 0.074 | 50.0% |
| 2026-09-30 | 13 | -0.388 | 30.8% |
| 2026-10-01 | 18 | 0.237 | 50.0% |
| 2026-10-02 | 13 | -0.299 | 30.8% |
| 2026-10-05 | 11 | -0.572 | 18.2% |
| 2026-10-06 | 13 | -0.324 | 30.8% |
| 2026-10-07 | 16 | -0.106 | 43.8% |
| 2026-10-08 | 17 | -0.031 | 47.1% |
| 2026-10-09 | 17 | 0.028 | 47.1% |
| 2026-10-12 | 12 | -0.390 | 25.0% |
| 2026-10-13 | 23 | 0.405 | 60.9% |
| 2026-10-14 | 17 | -0.032 | 47.1% |
| 2026-10-15 | 19 | 0.219 | 52.6% |
| 2026-10-16 | 15 | -0.268 | 40.0% |
| 2026-10-19 | 15 | -0.111 | 40.0% |

### add-ons (up to 2 adds, shared stop)

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 106 | 40.6% | 0.135 | 14.31 | 2529 | 1.24 | 6.70 | 35.4% | 43.4% / 24.5% | 0 |
| ES | 95 | 33.7% | -0.113 | -10.71 | -340 | 0.84 | 18.89 | 37.6% | 33.7% / 27.4% | 4 |
| NQ | 105 | 40.0% | 0.055 | 5.80 | 902 | 1.11 | 15.08 | 37.6% | 35.2% / 21.9% | 0 |
| POOLED | 306 | 38.2% | 0.031 | 9.40 | 3091 | 1.05 | 22.86 | 37.0% | 37.6% / 24.5% | 4 |

Exit reasons, counted per contract:

| scope | breakeven | flip | news | stop | tp1 | tp2 |
|---|---|---|---|---|---|---|
| GC | 13 | 47 | 0 | 123 | 69 | 38 |
| ES | 6 | 32 | 2 | 146 | 49 | 33 |
| NQ | 12 | 62 | 0 | 116 | 50 | 29 |
| POOLED | 31 | 141 | 2 | 385 | 168 | 100 |

Skipped signals by reason:

| product | add_cap | daily_limit | news | no_atr | same_run |
|---|---|---|---|---|---|
| GC | 17 | 575 | 3 | 42 | 130 |
| ES | 12 | 497 | 3 | 26 | 122 |
| NQ | 10 | 555 | 4 | 42 | 115 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 54 | 44.4% | 0.209 | 11.30 |
| ES | discovery | 46 | 34.8% | -0.167 | -7.70 |
| NQ | discovery | 59 | 49.2% | 0.298 | 17.60 |
| POOLED | discovery | 159 | 43.4% | 0.133 | 21.21 |
| GC | holdout | 52 | 36.5% | 0.058 | 3.01 |
| ES | holdout | 49 | 32.7% | -0.061 | -3.01 |
| NQ | holdout | 46 | 28.3% | -0.257 | -11.80 |
| POOLED | holdout | 147 | 32.7% | -0.080 | -11.81 |

**Part B, add-ons (up to 2 adds, shared stop): NO EDGE** by the fixed bar (pooled mean 0.031, clustered t 0.50, discovery mean 0.133, holdout mean -0.080, n=306). With 21 sessions this is a smoke test, not proof.

#### Timing: Part B, add-ons (up to 2 adds, shared stop), net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 303 | 0.022 | 38.3% |
| cash open | 1 | 4.028 | 100.0% |
| midday | 1 | -1.052 | 0.0% |
| close | 1 | -0.373 | 0.0% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 70 | -0.004 | 35.7% |
| Tue | 54 | 0.025 | 33.3% |
| Wed | 55 | -0.106 | 34.5% |
| Thu | 66 | 0.164 | 45.5% |
| Fri | 61 | 0.055 | 41.0% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 31.120, p = 0.7580, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 02:30 (n=2), 04:30 (n=1), 05:30 (n=2), 06:00 (n=1), 06:30 (n=4), 07:00 (n=2), 07:30 (n=4), 08:30 (n=1), 09:30 (n=1), 10:30 (n=1), 15:30 (n=1), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 16 | -0.054 | 43.8% |
| 2026-09-22 | 15 | 0.198 | 40.0% |
| 2026-09-23 | 15 | 0.082 | 40.0% |
| 2026-09-24 | 18 | 0.037 | 50.0% |
| 2026-09-25 | 22 | 0.463 | 59.1% |
| 2026-09-28 | 16 | 0.439 | 43.8% |
| 2026-09-29 | 12 | -0.298 | 25.0% |
| 2026-09-30 | 16 | 0.001 | 43.8% |
| 2026-10-01 | 17 | 0.353 | 47.1% |
| 2026-10-02 | 12 | -0.204 | 25.0% |
| 2026-10-05 | 12 | -0.354 | 25.0% |
| 2026-10-06 | 10 | -0.493 | 10.0% |
| 2026-10-07 | 13 | -0.298 | 30.8% |
| 2026-10-08 | 16 | 0.178 | 43.8% |
| 2026-10-09 | 14 | -0.166 | 35.7% |
| 2026-10-12 | 11 | -0.184 | 18.2% |
| 2026-10-13 | 17 | 0.405 | 47.1% |
| 2026-10-14 | 11 | -0.290 | 18.2% |
| 2026-10-15 | 15 | 0.086 | 40.0% |
| 2026-10-16 | 13 | -0.157 | 30.8% |
| 2026-10-19 | 15 | -0.013 | 40.0% |

Add counts (positions by number of adds, and adds by contract count):

| scope | positions | 1 add | 2 adds | adds of 1 | adds of 2 | adds of 3 |
|---|---|---|---|---|---|---|
| GC | 106 | 28 | 10 | 21 | 24 | 3 |
| ES | 95 | 24 | 11 | 16 | 28 | 2 |
| NQ | 105 | 21 | 7 | 13 | 20 | 2 |
| POOLED | 306 | 73 | 28 | 50 | 72 | 7 |

### $400 account day limit (replaces 3 losses / -3R)

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 154 | 41.6% | -0.001 | -0.19 | -572 | 1.00 | 13.74 | 41.6% | 34.4% / 24.0% | 0 |
| ES | 124 | 35.5% | -0.213 | -26.39 | -1140 | 0.65 | 34.65 | 46.0% | 30.6% / 17.7% | 3 |
| NQ | 150 | 34.0% | -0.132 | -19.83 | -2163 | 0.75 | 24.63 | 40.6% | 30.0% / 18.0% | 0 |
| POOLED | 428 | 37.1% | -0.108 | -46.41 | -3875 | 0.80 | 59.35 | 42.5% | 31.8% / 20.1% | 3 |

Exit reasons, counted per contract:

| scope | account_limit | breakeven | flip | news | stop | tp1 | tp2 |
|---|---|---|---|---|---|---|---|
| GC | 14 | 13 | 59 | 2 | 130 | 53 | 37 |
| ES | 12 | 14 | 43 | 1 | 118 | 38 | 22 |
| NQ | 18 | 14 | 62 | 0 | 134 | 45 | 27 |
| POOLED | 44 | 41 | 164 | 3 | 382 | 136 | 86 |

Skipped signals by reason:

| product | account_limit | news | no_atr | position_open |
|---|---|---|---|---|
| GC | 472 | 3 | 42 | 234 |
| ES | 461 | 3 | 27 | 191 |
| NQ | 448 | 4 | 45 | 200 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 82 | 41.5% | 0.036 | 2.99 |
| ES | discovery | 67 | 37.3% | -0.172 | -11.50 |
| NQ | discovery | 82 | 37.8% | -0.041 | -3.34 |
| POOLED | discovery | 231 | 39.0% | -0.051 | -11.86 |
| GC | holdout | 72 | 41.7% | -0.044 | -3.18 |
| ES | holdout | 57 | 33.3% | -0.261 | -14.89 |
| NQ | holdout | 68 | 29.4% | -0.242 | -16.49 |
| POOLED | holdout | 197 | 35.0% | -0.175 | -34.55 |

**Part B, $400 account day limit (replaces 3 losses / -3R): NO EDGE** by the fixed bar (pooled mean -0.108, clustered t -1.57, discovery mean -0.051, holdout mean -0.175, n=428). With 21 sessions this is a smoke test, not proof.

#### Timing: Part B, $400 account day limit (replaces 3 losses / -3R), net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 359 | -0.081 | 39.0% |
| cash open | 15 | -0.034 | 40.0% |
| midday | 44 | -0.232 | 27.3% |
| close | 10 | -0.670 | 10.0% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 108 | -0.039 | 38.9% |
| Tue | 71 | -0.248 | 28.2% |
| Wed | 80 | -0.197 | 35.0% |
| Thu | 91 | -0.097 | 40.7% |
| Fri | 78 | -0.000 | 41.0% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 49.046, p = 0.4231, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 02:30 (n=4), 06:00 (n=4), 10:30 (n=2), 11:30 (n=2), 12:30 (n=3), 14:00 (n=2), 15:30 (n=2), 16:00 (n=4), 16:30 (n=1), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 26 | -0.108 | 38.5% |
| 2026-09-22 | 9 | -0.312 | 11.1% |
| 2026-09-23 | 25 | -0.383 | 24.0% |
| 2026-09-24 | 49 | 0.158 | 49.0% |
| 2026-09-25 | 47 | 0.202 | 51.1% |
| 2026-09-28 | 44 | 0.152 | 47.7% |
| 2026-09-29 | 7 | -0.531 | 14.3% |
| 2026-09-30 | 12 | -0.449 | 25.0% |
| 2026-10-01 | 7 | -0.884 | 0.0% |
| 2026-10-02 | 5 | -1.065 | 0.0% |
| 2026-10-05 | 13 | -0.269 | 23.1% |
| 2026-10-06 | 15 | -0.676 | 13.3% |
| 2026-10-07 | 37 | 0.090 | 48.6% |
| 2026-10-08 | 7 | -0.536 | 28.6% |
| 2026-10-09 | 9 | -0.361 | 22.2% |
| 2026-10-12 | 7 | -0.542 | 14.3% |
| 2026-10-13 | 40 | -0.023 | 40.0% |
| 2026-10-14 | 6 | -0.690 | 16.7% |
| 2026-10-15 | 28 | -0.237 | 39.3% |
| 2026-10-16 | 17 | -0.057 | 35.3% |
| 2026-10-19 | 18 | -0.043 | 38.9% |

The $400 limit touched 16 of 21 sessions (2026-09-21, 2026-09-22, 2026-09-23, 2026-09-29, 2026-09-30, 2026-10-01, 2026-10-02, 2026-10-05, 2026-10-06, 2026-10-08, 2026-10-09, 2026-10-12, 2026-10-14, 2026-10-15, 2026-10-16, 2026-10-19). Every open leg of every product is marked at its adverse extreme in the same minute and commission is charged in full at the fill, so this limit fires at least as often as it would on a real account.

### $400 account day limit on top of 3 losses / -3R

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 101 | 46.5% | 0.061 | 6.12 | 734 | 1.13 | 9.87 | 43.6% | 40.6% / 25.7% | 0 |
| ES | 84 | 36.9% | -0.153 | -12.82 | -402 | 0.76 | 23.38 | 43.6% | 32.1% / 25.0% | 3 |
| NQ | 102 | 41.2% | -0.020 | -1.99 | -321 | 0.96 | 15.76 | 42.2% | 34.3% / 20.6% | 0 |
| POOLED | 287 | 41.8% | -0.030 | -8.68 | 10 | 0.94 | 38.03 | 43.3% | 35.9% / 23.7% | 3 |

Exit reasons, counted per contract:

| scope | account_limit | breakeven | flip | news | stop | tp1 | tp2 |
|---|---|---|---|---|---|---|---|
| GC | 6 | 13 | 32 | 0 | 84 | 41 | 26 |
| ES | 4 | 5 | 26 | 1 | 84 | 27 | 21 |
| NQ | 8 | 11 | 45 | 0 | 84 | 35 | 21 |
| POOLED | 18 | 29 | 103 | 1 | 252 | 103 | 68 |

Skipped signals by reason:

| product | account_limit | daily_limit | news | no_atr | position_open |
|---|---|---|---|---|---|
| GC | 203 | 397 | 3 | 42 | 163 |
| ES | 202 | 352 | 3 | 26 | 134 |
| NQ | 130 | 451 | 4 | 42 | 135 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 53 | 50.9% | 0.163 | 8.66 |
| ES | discovery | 44 | 38.6% | -0.105 | -4.62 |
| NQ | discovery | 54 | 48.1% | 0.097 | 5.26 |
| POOLED | discovery | 151 | 46.4% | 0.062 | 9.31 |
| GC | holdout | 48 | 41.7% | -0.053 | -2.54 |
| ES | holdout | 40 | 35.0% | -0.205 | -8.20 |
| NQ | holdout | 48 | 33.3% | -0.151 | -7.25 |
| POOLED | holdout | 136 | 36.8% | -0.132 | -17.99 |

**Part B, $400 account day limit on top of 3 losses / -3R: NO EDGE** by the fixed bar (pooled mean -0.030, clustered t -0.42, discovery mean 0.062, holdout mean -0.132, n=287). With 21 sessions this is a smoke test, not proof.

#### Timing: Part B, $400 account day limit on top of 3 losses / -3R, net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 280 | -0.059 | 40.4% |
| cash open | 2 | 1.649 | 100.0% |
| midday | 3 | 0.757 | 100.0% |
| close | 2 | 1.132 | 100.0% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 76 | 0.108 | 46.1% |
| Tue | 58 | -0.024 | 39.7% |
| Wed | 53 | -0.069 | 41.5% |
| Thu | 50 | -0.173 | 40.0% |
| Fri | 50 | -0.065 | 40.0% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 20.112, p = 0.6563, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 01:30 (n=4), 02:30 (n=1), 04:30 (n=3), 05:00 (n=4), 05:30 (n=3), 06:00 (n=2), 06:30 (n=3), 07:00 (n=3), 07:30 (n=4), 08:30 (n=1), 09:00 (n=2), 09:30 (n=1), 10:00 (n=1), 11:30 (n=1), 12:30 (n=1), 14:30 (n=1), 15:30 (n=2), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 21 | 0.361 | 61.9% |
| 2026-09-22 | 16 | 0.103 | 43.8% |
| 2026-09-23 | 15 | -0.007 | 40.0% |
| 2026-09-24 | 18 | 0.100 | 50.0% |
| 2026-09-25 | 22 | 0.307 | 59.1% |
| 2026-09-28 | 20 | 0.388 | 55.0% |
| 2026-09-29 | 10 | -0.463 | 20.0% |
| 2026-09-30 | 17 | 0.001 | 52.9% |
| 2026-10-01 | 7 | -0.884 | 0.0% |
| 2026-10-02 | 5 | -1.065 | 0.0% |
| 2026-10-05 | 12 | -0.278 | 25.0% |
| 2026-10-06 | 13 | -0.324 | 30.8% |
| 2026-10-07 | 15 | 0.039 | 40.0% |
| 2026-10-08 | 7 | -0.536 | 28.6% |
| 2026-10-09 | 9 | -0.361 | 22.2% |
| 2026-10-12 | 7 | -0.542 | 14.3% |
| 2026-10-13 | 19 | 0.307 | 52.6% |
| 2026-10-14 | 6 | -0.690 | 16.7% |
| 2026-10-15 | 18 | -0.028 | 50.0% |
| 2026-10-16 | 14 | -0.101 | 35.7% |
| 2026-10-19 | 16 | 0.001 | 43.8% |

The $400 limit touched 7 of 21 sessions (2026-09-29, 2026-10-01, 2026-10-02, 2026-10-08, 2026-10-09, 2026-10-12, 2026-10-14). Every open leg of every product is marked at its adverse extreme in the same minute and commission is charged in full at the fill, so this limit fires at least as often as it would on a real account.

### add-ons, stops never loosen

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 106 | 40.6% | 0.137 | 14.53 | 2537 | 1.25 | 6.70 | 35.3% | 43.4% / 24.5% | 0 |
| ES | 95 | 33.7% | -0.125 | -11.90 | -426 | 0.83 | 19.06 | 38.1% | 33.7% / 26.3% | 4 |
| NQ | 105 | 40.0% | 0.054 | 5.65 | 890 | 1.11 | 15.23 | 37.6% | 35.2% / 21.9% | 0 |
| POOLED | 306 | 38.2% | 0.027 | 8.27 | 3001 | 1.05 | 23.00 | 37.2% | 37.6% / 24.2% | 4 |

Exit reasons, counted per contract:

| scope | breakeven | flip | news | stop | tp1 | tp2 |
|---|---|---|---|---|---|---|
| GC | 14 | 45 | 0 | 124 | 69 | 38 |
| ES | 7 | 32 | 2 | 146 | 49 | 32 |
| NQ | 12 | 60 | 0 | 118 | 50 | 29 |
| POOLED | 33 | 137 | 2 | 388 | 168 | 99 |

Skipped signals by reason:

| product | add_cap | daily_limit | news | no_atr | same_run |
|---|---|---|---|---|---|
| GC | 17 | 575 | 3 | 42 | 130 |
| ES | 12 | 497 | 3 | 26 | 122 |
| NQ | 10 | 555 | 4 | 42 | 115 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 54 | 44.4% | 0.209 | 11.29 |
| ES | discovery | 46 | 34.8% | -0.171 | -7.87 |
| NQ | discovery | 59 | 49.2% | 0.298 | 17.60 |
| POOLED | discovery | 159 | 43.4% | 0.132 | 21.02 |
| GC | holdout | 52 | 36.5% | 0.062 | 3.24 |
| ES | holdout | 49 | 32.7% | -0.082 | -4.03 |
| NQ | holdout | 46 | 28.3% | -0.260 | -11.95 |
| POOLED | holdout | 147 | 32.7% | -0.087 | -12.74 |

**Part B, add-ons, stops never loosen: NO EDGE** by the fixed bar (pooled mean 0.027, clustered t 0.44, discovery mean 0.132, holdout mean -0.087, n=306). With 21 sessions this is a smoke test, not proof.

#### Timing: Part B, add-ons, stops never loosen, net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 303 | 0.019 | 38.3% |
| cash open | 1 | 4.028 | 100.0% |
| midday | 1 | -1.052 | 0.0% |
| close | 1 | -0.373 | 0.0% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 70 | -0.005 | 35.7% |
| Tue | 54 | 0.025 | 33.3% |
| Wed | 55 | -0.108 | 34.5% |
| Thu | 66 | 0.148 | 45.5% |
| Fri | 61 | 0.057 | 41.0% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 30.528, p = 0.7605, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 02:30 (n=2), 04:30 (n=1), 05:30 (n=2), 06:00 (n=1), 06:30 (n=4), 07:00 (n=2), 07:30 (n=4), 08:30 (n=1), 09:30 (n=1), 10:30 (n=1), 15:30 (n=1), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 16 | -0.054 | 43.8% |
| 2026-09-22 | 15 | 0.198 | 40.0% |
| 2026-09-23 | 15 | 0.082 | 40.0% |
| 2026-09-24 | 18 | 0.037 | 50.0% |
| 2026-09-25 | 22 | 0.455 | 59.1% |
| 2026-09-28 | 16 | 0.437 | 43.8% |
| 2026-09-29 | 12 | -0.298 | 25.0% |
| 2026-09-30 | 16 | 0.001 | 43.8% |
| 2026-10-01 | 17 | 0.353 | 47.1% |
| 2026-10-02 | 12 | -0.203 | 25.0% |
| 2026-10-05 | 12 | -0.354 | 25.0% |
| 2026-10-06 | 10 | -0.493 | 10.0% |
| 2026-10-07 | 13 | -0.310 | 30.8% |
| 2026-10-08 | 16 | 0.178 | 43.8% |
| 2026-10-09 | 14 | -0.166 | 35.7% |
| 2026-10-12 | 11 | -0.184 | 18.2% |
| 2026-10-13 | 17 | 0.405 | 47.1% |
| 2026-10-14 | 11 | -0.290 | 18.2% |
| 2026-10-15 | 15 | 0.018 | 40.0% |
| 2026-10-16 | 13 | -0.139 | 30.8% |
| 2026-10-19 | 15 | -0.013 | 40.0% |

Add counts (positions by number of adds, and adds by contract count):

| scope | positions | 1 add | 2 adds | adds of 1 | adds of 2 | adds of 3 |
|---|---|---|---|---|---|---|
| GC | 106 | 28 | 10 | 21 | 24 | 3 |
| ES | 95 | 24 | 11 | 16 | 28 | 2 |
| NQ | 105 | 21 | 7 | 13 | 20 | 2 |
| POOLED | 306 | 73 | 28 | 50 | 72 | 7 |


## Part C: cases C1 to C5 on GC and NQ

### C1 base

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 125 | 50.4% | 0.154 | 19.25 | 1962 | 1.34 | 6.24 | 43.1% | 46.4% / 28.0% | 0 |
| NQ | 118 | 46.6% | 0.090 | 10.64 | 1321 | 1.20 | 10.73 | 42.2% | 39.8% / 24.6% | 0 |
| POOLED | 243 | 48.6% | 0.123 | 29.89 | 3284 | 1.27 | 8.80 | 42.6% | 43.2% / 26.3% | 0 |

Exit reasons, counted per contract:

| scope | breakeven | flip | stop | tp1 | tp2 |
|---|---|---|---|---|---|
| GC | 19 | 44 | 94 | 58 | 35 |
| NQ | 14 | 54 | 92 | 47 | 29 |
| POOLED | 33 | 98 | 186 | 105 | 64 |

Skipped signals by reason:

| product | daily_limit | news | no_atr | position_open |
|---|---|---|---|---|
| GC | 525 | 3 | 42 | 216 |
| NQ | 527 | 4 | 42 | 170 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 60 | 51.7% | 0.207 | 12.43 |
| NQ | discovery | 67 | 55.2% | 0.271 | 18.13 |
| POOLED | discovery | 127 | 53.5% | 0.241 | 30.56 |
| GC | holdout | 65 | 49.2% | 0.105 | 6.82 |
| NQ | holdout | 51 | 35.3% | -0.147 | -7.49 |
| POOLED | holdout | 116 | 43.1% | -0.006 | -0.67 |

**Part C, C1 base: NO EDGE** by the fixed bar (pooled mean 0.123, clustered t 2.17, discovery mean 0.241, holdout mean -0.006, n=243). With 21 sessions this is a smoke test, not proof.

#### Timing: Part C, C1 base, net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 238 | 0.114 | 47.9% |
| cash open | 2 | 1.158 | 100.0% |
| midday | 1 | 0.292 | 100.0% |
| close | 2 | 0.081 | 50.0% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 55 | 0.075 | 45.5% |
| Tue | 48 | 0.220 | 50.0% |
| Wed | 49 | 0.153 | 53.1% |
| Thu | 44 | -0.002 | 45.5% |
| Fri | 47 | 0.165 | 48.9% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 22.448, p = 0.5100, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 02:30 (n=1), 04:30 (n=4), 05:00 (n=4), 05:30 (n=3), 06:30 (n=2), 07:30 (n=3), 08:30 (n=1), 09:00 (n=3), 09:30 (n=2), 11:30 (n=1), 15:00 (n=1), 15:30 (n=1), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 12 | -0.017 | 50.0% |
| 2026-09-22 | 12 | 0.246 | 50.0% |
| 2026-09-23 | 11 | 0.169 | 45.5% |
| 2026-09-24 | 11 | -0.071 | 45.5% |
| 2026-09-25 | 18 | 0.470 | 66.7% |
| 2026-09-28 | 15 | 0.633 | 60.0% |
| 2026-09-29 | 13 | 0.270 | 53.8% |
| 2026-09-30 | 13 | 0.136 | 61.5% |
| 2026-10-01 | 12 | 0.242 | 50.0% |
| 2026-10-02 | 10 | 0.058 | 40.0% |
| 2026-10-05 | 8 | -0.262 | 25.0% |
| 2026-10-06 | 10 | -0.068 | 40.0% |
| 2026-10-07 | 11 | 0.136 | 45.5% |
| 2026-10-08 | 8 | -0.433 | 25.0% |
| 2026-10-09 | 10 | -0.003 | 40.0% |
| 2026-10-12 | 10 | -0.125 | 40.0% |
| 2026-10-13 | 13 | 0.369 | 53.8% |
| 2026-10-14 | 14 | 0.170 | 57.1% |
| 2026-10-15 | 13 | 0.098 | 53.8% |
| 2026-10-16 | 9 | -0.138 | 33.3% |
| 2026-10-19 | 10 | -0.184 | 40.0% |

### C2 adds only after TP1, stops never loosen

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 118 | 47.5% | 0.169 | 19.91 | 3076 | 1.36 | 6.13 | 40.0% | 45.8% / 25.4% | 0 |
| NQ | 111 | 43.2% | 0.085 | 9.43 | 1165 | 1.18 | 9.91 | 39.2% | 36.9% / 22.5% | 0 |
| POOLED | 229 | 45.4% | 0.128 | 29.34 | 4241 | 1.27 | 8.33 | 39.6% | 41.5% / 24.0% | 0 |

Exit reasons, counted per contract:

| scope | breakeven | flip | stop | tp1 | tp2 |
|---|---|---|---|---|---|
| GC | 14 | 45 | 122 | 72 | 38 |
| NQ | 11 | 56 | 107 | 51 | 31 |
| POOLED | 25 | 101 | 229 | 123 | 69 |

Skipped signals by reason:

| product | add_cap | before_tp1 | daily_limit | news | no_atr | same_run |
|---|---|---|---|---|---|---|
| GC | 17 | 52 | 528 | 3 | 42 | 130 |
| NQ | 8 | 43 | 536 | 4 | 42 | 103 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 56 | 48.2% | 0.259 | 14.51 |
| NQ | discovery | 59 | 49.2% | 0.273 | 16.10 |
| POOLED | discovery | 115 | 48.7% | 0.266 | 30.61 |
| GC | holdout | 62 | 46.8% | 0.087 | 5.40 |
| NQ | holdout | 52 | 36.5% | -0.128 | -6.67 |
| POOLED | holdout | 114 | 42.1% | -0.011 | -1.27 |

**Part C, C2 adds only after TP1, stops never loosen: NO EDGE** by the fixed bar (pooled mean 0.128, clustered t 1.86, discovery mean 0.266, holdout mean -0.011, n=229). With 21 sessions this is a smoke test, not proof.

#### Timing: Part C, C2 adds only after TP1, stops never loosen, net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 227 | 0.115 | 44.9% |
| cash open | 1 | 2.961 | 100.0% |
| close | 1 | 0.261 | 100.0% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 53 | 0.093 | 43.4% |
| Tue | 40 | 0.193 | 40.0% |
| Wed | 47 | 0.152 | 51.1% |
| Thu | 44 | -0.037 | 45.5% |
| Fri | 45 | 0.248 | 46.7% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 28.726, p = 0.6709, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 02:30 (n=2), 04:30 (n=3), 05:30 (n=3), 06:30 (n=2), 07:30 (n=4), 08:30 (n=1), 09:00 (n=2), 09:30 (n=1), 15:30 (n=1), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 12 | -0.014 | 50.0% |
| 2026-09-22 | 11 | 0.408 | 45.5% |
| 2026-09-23 | 11 | 0.288 | 45.5% |
| 2026-09-24 | 11 | -0.124 | 45.5% |
| 2026-09-25 | 18 | 0.441 | 66.7% |
| 2026-09-28 | 13 | 0.831 | 53.8% |
| 2026-09-29 | 7 | -0.243 | 14.3% |
| 2026-09-30 | 12 | 0.184 | 58.3% |
| 2026-10-01 | 11 | 0.302 | 45.5% |
| 2026-10-02 | 9 | 0.215 | 33.3% |
| 2026-10-05 | 8 | -0.262 | 25.0% |
| 2026-10-06 | 10 | -0.121 | 40.0% |
| 2026-10-07 | 12 | 0.205 | 50.0% |
| 2026-10-08 | 8 | -0.433 | 25.0% |
| 2026-10-09 | 10 | 0.154 | 40.0% |
| 2026-10-12 | 10 | -0.125 | 40.0% |
| 2026-10-13 | 12 | 0.512 | 50.0% |
| 2026-10-14 | 12 | -0.056 | 50.0% |
| 2026-10-15 | 14 | -0.009 | 57.1% |
| 2026-10-16 | 8 | -0.031 | 25.0% |
| 2026-10-19 | 10 | -0.234 | 40.0% |

Add counts (positions by number of adds, and adds by contract count):

| scope | positions | 1 add | 2 adds | adds of 1 | adds of 2 | adds of 3 |
|---|---|---|---|---|---|---|
| GC | 118 | 17 | 8 | 15 | 14 | 4 |
| NQ | 111 | 9 | 5 | 6 | 11 | 2 |
| POOLED | 229 | 26 | 13 | 21 | 25 | 6 |

### C3 structure stop, $121 risk

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 119 | 47.1% | 0.203 | 24.17 | 2868 | 1.38 | 7.72 | 39.1% | 44.5% / 27.7% | 0 |
| NQ | 102 | 38.2% | -0.022 | -2.23 | -71 | 0.96 | 13.12 | 39.1% | 34.3% / 17.6% | 0 |
| POOLED | 221 | 43.0% | 0.099 | 21.94 | 2796 | 1.18 | 13.42 | 39.1% | 39.8% / 23.1% | 0 |

Exit reasons, counted per contract:

| scope | breakeven | flip | stop | tp1 | tp2 |
|---|---|---|---|---|---|
| GC | 21 | 22 | 177 | 80 | 43 |
| NQ | 17 | 38 | 192 | 52 | 22 |
| POOLED | 38 | 60 | 369 | 132 | 65 |

Skipped signals by reason:

| product | daily_limit | news | no_atr | position_open |
|---|---|---|---|---|
| GC | 545 | 3 | 42 | 200 |
| NQ | 583 | 4 | 42 | 133 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 56 | 46.4% | 0.331 | 18.55 |
| NQ | discovery | 52 | 42.3% | 0.027 | 1.40 |
| POOLED | discovery | 108 | 44.4% | 0.185 | 19.96 |
| GC | holdout | 63 | 47.6% | 0.089 | 5.62 |
| NQ | holdout | 50 | 34.0% | -0.073 | -3.64 |
| POOLED | holdout | 113 | 41.6% | 0.018 | 1.98 |

**Part C, C3 structure stop, $121 risk: NO EDGE** by the fixed bar (pooled mean 0.099, clustered t 1.09, discovery mean 0.185, holdout mean 0.018, n=221). With 21 sessions this is a smoke test, not proof.

#### Timing: Part C, C3 structure stop, $121 risk, net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 217 | 0.095 | 42.9% |
| cash open | 2 | 1.652 | 100.0% |
| midday | 1 | -1.054 | 0.0% |
| close | 1 | -1.034 | 0.0% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 50 | 0.202 | 40.0% |
| Tue | 46 | 0.220 | 47.8% |
| Wed | 48 | 0.229 | 50.0% |
| Thu | 36 | -0.324 | 33.3% |
| Fri | 41 | 0.059 | 41.5% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 16.345, p = 0.9280, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 02:30 (n=1), 03:30 (n=4), 04:00 (n=4), 04:30 (n=3), 05:00 (n=4), 05:30 (n=1), 06:30 (n=1), 07:00 (n=4), 07:30 (n=2), 09:00 (n=3), 09:30 (n=2), 11:30 (n=1), 15:00 (n=1), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 10 | -0.188 | 40.0% |
| 2026-09-22 | 10 | 0.134 | 40.0% |
| 2026-09-23 | 11 | 0.363 | 45.5% |
| 2026-09-24 | 8 | -0.608 | 25.0% |
| 2026-09-25 | 13 | 0.414 | 53.8% |
| 2026-09-28 | 15 | 1.088 | 60.0% |
| 2026-09-29 | 13 | 0.297 | 53.8% |
| 2026-09-30 | 12 | 0.117 | 50.0% |
| 2026-10-01 | 7 | -0.655 | 14.3% |
| 2026-10-02 | 9 | -0.113 | 33.3% |
| 2026-10-05 | 8 | -0.172 | 25.0% |
| 2026-10-06 | 10 | 0.079 | 40.0% |
| 2026-10-07 | 11 | 0.213 | 45.5% |
| 2026-10-08 | 8 | -0.317 | 25.0% |
| 2026-10-09 | 10 | 0.134 | 40.0% |
| 2026-10-12 | 7 | -0.413 | 14.3% |
| 2026-10-13 | 13 | 0.317 | 53.8% |
| 2026-10-14 | 14 | 0.231 | 57.1% |
| 2026-10-15 | 13 | 0.025 | 53.8% |
| 2026-10-16 | 9 | -0.367 | 33.3% |
| 2026-10-19 | 10 | -0.007 | 40.0% |

### C4 C2 and C3

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 118 | 46.6% | 0.212 | 24.96 | 3376 | 1.39 | 7.69 | 38.5% | 43.2% / 22.9% | 0 |
| NQ | 105 | 40.0% | 0.060 | 6.26 | 881 | 1.10 | 10.95 | 37.7% | 36.2% / 19.0% | 0 |
| POOLED | 223 | 43.5% | 0.140 | 31.23 | 4257 | 1.25 | 8.90 | 38.1% | 39.9% / 21.1% | 0 |

Exit reasons, counted per contract:

| scope | breakeven | flip | stop | tp1 | tp2 |
|---|---|---|---|---|---|
| GC | 21 | 25 | 217 | 101 | 45 |
| NQ | 13 | 40 | 219 | 64 | 29 |
| POOLED | 34 | 65 | 436 | 165 | 74 |

Skipped signals by reason:

| product | add_cap | before_tp1 | daily_limit | news | no_atr | same_run |
|---|---|---|---|---|---|---|
| GC | 11 | 51 | 540 | 3 | 42 | 125 |
| NQ | 5 | 39 | 563 | 4 | 42 | 87 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 55 | 45.5% | 0.376 | 20.70 |
| NQ | discovery | 56 | 46.4% | 0.194 | 10.88 |
| POOLED | discovery | 111 | 45.9% | 0.285 | 31.58 |
| GC | holdout | 63 | 47.6% | 0.068 | 4.26 |
| NQ | holdout | 49 | 32.7% | -0.094 | -4.62 |
| POOLED | holdout | 112 | 41.1% | -0.003 | -0.36 |

**Part C, C4 C2 and C3: NO EDGE** by the fixed bar (pooled mean 0.140, clustered t 1.34, discovery mean 0.285, holdout mean -0.003, n=223). With 21 sessions this is a smoke test, not proof.

#### Timing: Part C, C4 C2 and C3, net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 218 | 0.148 | 43.1% |
| cash open | 2 | 0.391 | 100.0% |
| midday | 1 | 0.176 | 100.0% |
| close | 2 | -1.053 | 0.0% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 48 | 0.285 | 37.5% |
| Tue | 47 | 0.115 | 48.9% |
| Wed | 49 | 0.195 | 51.0% |
| Thu | 40 | -0.067 | 40.0% |
| Fri | 39 | 0.136 | 38.5% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 23.745, p = 0.9284, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 02:30 (n=1), 03:30 (n=2), 04:00 (n=4), 04:30 (n=3), 05:00 (n=4), 05:30 (n=1), 06:30 (n=1), 07:30 (n=4), 08:30 (n=1), 09:00 (n=2), 09:30 (n=2), 11:00 (n=1), 15:00 (n=1), 15:30 (n=1), 18:00 (n=1)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 10 | -0.184 | 40.0% |
| 2026-09-22 | 11 | 0.051 | 45.5% |
| 2026-09-23 | 11 | 0.601 | 45.5% |
| 2026-09-24 | 8 | -0.608 | 25.0% |
| 2026-09-25 | 13 | 0.344 | 53.8% |
| 2026-09-28 | 13 | 1.565 | 53.8% |
| 2026-09-29 | 13 | 0.088 | 53.8% |
| 2026-09-30 | 13 | -0.056 | 53.8% |
| 2026-10-01 | 11 | 0.503 | 45.5% |
| 2026-10-02 | 8 | 0.043 | 25.0% |
| 2026-10-05 | 8 | -0.172 | 25.0% |
| 2026-10-06 | 10 | 0.020 | 40.0% |
| 2026-10-07 | 11 | 0.345 | 45.5% |
| 2026-10-08 | 8 | -0.317 | 25.0% |
| 2026-10-09 | 10 | 0.292 | 40.0% |
| 2026-10-12 | 7 | -0.413 | 14.3% |
| 2026-10-13 | 13 | 0.269 | 53.8% |
| 2026-10-14 | 14 | -0.010 | 57.1% |
| 2026-10-15 | 13 | -0.063 | 53.8% |
| 2026-10-16 | 8 | -0.305 | 25.0% |
| 2026-10-19 | 10 | -0.057 | 40.0% |

Add counts (positions by number of adds, and adds by contract count):

| scope | positions | 1 add | 2 adds | adds of 1 | adds of 2 | adds of 3 | adds of 4 | adds of 5 | adds of 6 |
|---|---|---|---|---|---|---|---|---|---|
| GC | 118 | 17 | 7 | 11 | 7 | 10 | 1 | 1 | 1 |
| NQ | 105 | 11 | 4 | 4 | 8 | 5 | 1 | 1 | 0 |
| POOLED | 223 | 28 | 11 | 15 | 15 | 15 | 2 | 2 | 1 |

### C5 no-bias control (candle colour, no flip exit)

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 108 | 40.7% | -0.120 | -12.91 | -551 | 0.81 | 19.43 | 46.0% | 40.7% / 24.1% | 0 |
| NQ | 116 | 45.7% | -0.021 | -2.47 | -710 | 0.96 | 8.48 | 46.7% | 45.7% / 24.1% | 0 |
| POOLED | 224 | 43.3% | -0.069 | -15.38 | -1261 | 0.88 | 21.85 | 46.4% | 43.3% / 24.1% | 0 |

Exit reasons, counted per contract:

| scope | breakeven | stop | tp1 | tp2 |
|---|---|---|---|---|
| GC | 18 | 128 | 44 | 26 |
| NQ | 25 | 126 | 53 | 28 |
| POOLED | 43 | 254 | 97 | 54 |

Skipped signals by reason:

| product | daily_limit | news | no_atr | position_open |
|---|---|---|---|---|
| GC | 2172 | 10 | 86 | 291 |
| NQ | 1869 | 11 | 91 | 528 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 50 | 40.0% | -0.109 | -5.47 |
| NQ | discovery | 57 | 47.4% | 0.063 | 3.57 |
| POOLED | discovery | 107 | 43.9% | -0.018 | -1.90 |
| GC | holdout | 58 | 41.4% | -0.128 | -7.45 |
| NQ | holdout | 59 | 44.1% | -0.102 | -6.04 |
| POOLED | holdout | 117 | 42.7% | -0.115 | -13.49 |

**Part C, C5 no-bias control (candle colour, no flip exit): NO EDGE** by the fixed bar (pooled mean -0.069, clustered t -0.87, discovery mean -0.018, holdout mean -0.115, n=224). With 22 sessions this is a smoke test, not proof.

#### Timing: Part C, C5 no-bias control (candle colour, no flip exit), net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 224 | -0.069 | 43.3% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 56 | 0.034 | 46.4% |
| Tue | 49 | 0.008 | 49.0% |
| Wed | 40 | -0.221 | 40.0% |
| Thu | 43 | 0.009 | 44.2% |
| Fri | 36 | -0.256 | 33.3% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 19.073, p = 0.5487, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 00:30 (n=3), 03:30 (n=1), 04:00 (n=2), 04:30 (n=2), 06:30 (n=1), 22:30 (n=3), 23:30 (n=2)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-09-21 | 13 | 0.099 | 53.8% |
| 2026-09-22 | 10 | -0.262 | 40.0% |
| 2026-09-23 | 9 | -0.372 | 33.3% |
| 2026-09-24 | 7 | -0.656 | 14.3% |
| 2026-09-25 | 9 | -0.367 | 33.3% |
| 2026-09-28 | 15 | 0.448 | 60.0% |
| 2026-09-29 | 10 | -0.164 | 40.0% |
| 2026-09-30 | 10 | -0.073 | 40.0% |
| 2026-10-01 | 13 | 0.329 | 53.8% |
| 2026-10-02 | 11 | 0.185 | 45.5% |
| 2026-10-05 | 6 | -1.039 | 0.0% |
| 2026-10-06 | 12 | 0.127 | 50.0% |
| 2026-10-07 | 11 | -0.103 | 45.5% |
| 2026-10-08 | 7 | -0.663 | 14.3% |
| 2026-10-09 | 7 | -0.660 | 14.3% |
| 2026-10-12 | 10 | 0.042 | 40.0% |
| 2026-10-13 | 16 | 0.264 | 62.5% |
| 2026-10-14 | 10 | -0.364 | 40.0% |
| 2026-10-15 | 16 | 0.333 | 62.5% |
| 2026-10-16 | 9 | -0.371 | 33.3% |
| 2026-10-19 | 12 | -0.025 | 50.0% |
| 2026-10-20 | 1 | -1.093 | 0.0% |

### Portfolio on a $10,000 account

| case | trades | return | max DD ($) | max DD (%) | total R | win rate | PF ($) | R discovery | R holdout |
|---|---|---|---|---|---|---|---|---|---|
| C1 | 243 | 32.8% | 1100 | 7.7% | 29.89 | 48.6% | 1.25 | 30.56 | -0.67 |
| C2 | 229 | 42.4% | 1210 | 7.8% | 29.34 | 45.4% | 1.33 | 30.61 | -1.27 |
| C3 | 221 | 28.0% | 1403 | 10.3% | 21.94 | 43.0% | 1.20 | 19.96 | 1.98 |
| C4 | 223 | 42.6% | 1227 | 9.6% | 31.23 | 43.5% | 1.30 | 31.58 | -0.36 |
| C5 | 224 | -12.6% | 2523 | 23.6% | -15.38 | 43.3% | 0.91 | -1.90 | -13.49 |

### Candidates and the control

A case beats another when it has strictly more total R, pooled and in each half. A case that beats C1 is a candidate; the control holds when C1 beats C5.

- C2 adds only after TP1, stops never loosen: not a candidate.
- C3 structure stop, $121 risk: not a candidate.
- C4 C2 and C3: a candidate.
- Control: C1 beats C5.

The candidate rule was written to the plan after its author had seen the in-sample numbers, so these lines describe the in-sample block and do not test it. Only the forward block confirms.

### Forward block: confirmation only

No forward runs were given.


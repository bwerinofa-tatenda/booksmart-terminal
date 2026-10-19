# 30m bias: forward-return check and two-close backtest

Plan: `tasks/bias-backtest-2026-10-19.md`. Discovery sessions 2026-10-07 to 10-13, holdout 10-14 to 10-19. Edge bar, fixed in advance: pooled mean above zero, session-clustered t of at least 2.0, and a positive mean in both halves. Profit factor and drawdown are in R; exit reasons count contracts.

## Part A: the bias alone, 60-minute forward return

| scope | side | n | mean pts | hit rate | t (pts) | n ATR | mean ATR | t (ATR) |
|---|---|---|---|---|---|---|---|---|
| GC | ALL | 237 | -0.66 | 51.5% | -1.55 | 223 | -0.173 | -1.36 |
| GC | LONG | 96 | -0.19 | 54.2% | -0.21 | 91 | -0.210 | -0.57 |
| GC | SHORT | 141 | -0.98 | 49.6% | -0.98 | 132 | -0.148 | -0.44 |
| ES | ALL | 221 | 0.57 | 49.3% | 0.67 | 209 | 0.010 | 0.06 |
| ES | LONG | 105 | -0.83 | 48.6% | -1.28 | 96 | -0.240 | -0.92 |
| ES | SHORT | 116 | 1.84 | 50.0% | 1.19 | 113 | 0.223 | 0.93 |
| NQ | ALL | 240 | 2.66 | 54.2% | 0.63 | 228 | 0.009 | 0.07 |
| NQ | LONG | 97 | -11.78 | 48.5% | -2.02 | 90 | -0.505 | -1.91 |
| NQ | SHORT | 143 | 12.46 | 58.0% | 2.62 | 138 | 0.345 | 2.12 |
| POOLED | ALL | 698 | - | 51.2% | - | 660 | -0.052 | -0.55 |
| POOLED | LONG | 298 | - | 49.5% | - | 277 | -0.316 | -1.41 |
| POOLED | SHORT | 400 | - | 52.5% | - | 383 | 0.139 | 0.85 |

NONE runs, the control for how far the market moved (mean absolute move):

| product | n | mean abs pts | mean abs ATR |
|---|---|---|---|
| GC | 148 | 6.42 | 1.740 |
| ES | 158 | 6.48 | 1.775 |
| NQ | 145 | 48.67 | 1.852 |

By half (the holdout coincides with the D646 cadence, bias fired about 29 minutes late, so a difference between halves can't be pinned on chance or on the cadence alone):

| scope | half | n | mean pts | mean ATR |
|---|---|---|---|---|
| GC | discovery | 157 | -0.50 | -0.091 |
| ES | discovery | 131 | -0.14 | -0.041 |
| NQ | discovery | 152 | 0.88 | 0.028 |
| POOLED | discovery | 412 | - | -0.035 |
| GC | holdout | 80 | -0.98 | -0.332 |
| ES | holdout | 90 | 1.61 | 0.082 |
| NQ | holdout | 88 | 5.73 | -0.023 |
| POOLED | holdout | 248 | - | -0.081 |

**Part A: NO EDGE** by the fixed bar (pooled mean -0.052, clustered t -0.55, discovery mean -0.035, holdout mean -0.081, n=660). With 9 sessions this is a smoke test, not proof.

#### Timing: Part A, signed ATR by run time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 447 | -0.077 | 50.3% |
| cash open | 31 | 0.175 | 64.5% |
| midday | 153 | 0.037 | 55.6% |
| close | 29 | -0.382 | 27.6% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 132 | -0.003 | 52.3% |
| Tue | 93 | -0.195 | 52.7% |
| Wed | 144 | 0.003 | 54.2% |
| Thu | 136 | -0.329 | 45.6% |
| Fri | 155 | 0.183 | 51.6% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 242.268, p = 0.6248, which does not pass at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.
Not tested (under 5 rows): 19:00 (n=4)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-10-07 | 78 | 0.303 | 57.7% |
| 2026-10-08 | 70 | -0.251 | 48.6% |
| 2026-10-09 | 87 | -0.052 | 48.3% |
| 2026-10-12 | 84 | 0.026 | 53.6% |
| 2026-10-13 | 93 | -0.195 | 52.7% |
| 2026-10-14 | 66 | -0.350 | 50.0% |
| 2026-10-15 | 66 | -0.411 | 42.4% |
| 2026-10-16 | 68 | 0.483 | 55.9% |
| 2026-10-19 | 48 | -0.053 | 50.0% |

## Part B: the two-close strategy

### base case (NONE holds)

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 48 | 43.8% | 0.034 | 1.61 | -322 | 1.07 | 6.59 | 42.2% | 41.7% / 27.1% | 0 |
| ES | 53 | 49.1% | 0.007 | 0.40 | -176 | 1.01 | 8.43 | 48.7% | 41.5% / 26.4% | 2 |
| NQ | 42 | 35.7% | -0.174 | -7.31 | -757 | 0.68 | 8.29 | 45.0% | 28.6% / 11.9% | 0 |
| POOLED | 143 | 43.4% | -0.037 | -5.30 | -1256 | 0.93 | 16.72 | 45.2% | 37.8% / 22.4% | 2 |

Exit reasons, counted per contract:

| scope | breakeven | flip | news | stop | tp1 | tp2 |
|---|---|---|---|---|---|---|
| GC | 7 | 14 | 2 | 40 | 20 | 13 |
| ES | 8 | 14 | 2 | 46 | 22 | 14 |
| NQ | 5 | 17 | 3 | 42 | 12 | 5 |
| POOLED | 20 | 45 | 7 | 128 | 54 | 32 |

Skipped signals by reason:

| product | daily_limit | news | no_atr | position_open |
|---|---|---|---|---|
| GC | 218 | 0 | 13 | 93 |
| ES | 140 | 2 | 11 | 110 |
| NQ | 255 | 0 | 12 | 74 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 31 | 51.6% | 0.222 | 6.88 |
| ES | discovery | 33 | 54.5% | 0.199 | 6.56 |
| NQ | discovery | 22 | 31.8% | -0.237 | -5.21 |
| POOLED | discovery | 86 | 47.7% | 0.096 | 8.23 |
| GC | holdout | 17 | 29.4% | -0.310 | -5.27 |
| ES | holdout | 20 | 40.0% | -0.308 | -6.16 |
| NQ | holdout | 20 | 40.0% | -0.105 | -2.10 |
| POOLED | holdout | 57 | 36.8% | -0.237 | -13.54 |

**Part B, base case (NONE holds): NO EDGE** by the fixed bar (pooled mean -0.037, clustered t -0.37, discovery mean 0.096, holdout mean -0.237, n=143). With 9 sessions this is a smoke test, not proof.

#### Timing: Part B, base case (NONE holds), net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 137 | -0.005 | 44.5% |
| midday | 6 | -0.781 | 16.7% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 34 | 0.029 | 47.1% |
| Tue | 19 | 0.374 | 52.6% |
| Wed | 24 | -0.418 | 25.0% |
| Thu | 35 | -0.024 | 48.6% |
| Fri | 31 | -0.081 | 41.9% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 35.747, p = 0.0008, which passes at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.

| slot | n | mean |
|---|---|---|
| 00:30 | 6 | -1.076 |
| 01:00 | 7 | 0.447 |
| 02:00 | 9 | -0.870 |
| 19:00 | 7 | 1.341 |
| 19:30 | 8 | -0.698 |
| 20:00 | 15 | -0.036 |
| 20:30 | 9 | -0.398 |
| 21:00 | 9 | -0.301 |
| 21:30 | 8 | 0.530 |
| 22:00 | 9 | -0.052 |
| 23:00 | 5 | 0.112 |
| 23:30 | 7 | -0.166 |

Not tested (under 5 rows): 00:00 (n=2), 01:30 (n=3), 02:30 (n=4), 03:00 (n=3), 03:30 (n=1), 04:00 (n=1), 04:30 (n=4), 05:00 (n=2), 06:00 (n=2), 06:30 (n=4), 07:00 (n=1), 07:30 (n=2), 08:00 (n=4), 08:30 (n=2), 10:30 (n=2), 11:00 (n=2), 11:30 (n=1), 13:30 (n=1), 18:00 (n=1), 22:30 (n=2)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-10-07 | 13 | -0.251 | 30.8% |
| 2026-10-08 | 16 | -0.159 | 43.8% |
| 2026-10-09 | 18 | 0.181 | 50.0% |
| 2026-10-12 | 20 | 0.183 | 55.0% |
| 2026-10-13 | 19 | 0.374 | 52.6% |
| 2026-10-14 | 11 | -0.616 | 18.2% |
| 2026-10-15 | 19 | 0.090 | 52.6% |
| 2026-10-16 | 13 | -0.445 | 30.8% |
| 2026-10-19 | 14 | -0.192 | 35.7% |

### variant (NONE exits)

| scope | trades | win rate | mean R | total R | total $ | PF (R) | max DD (R) | break-even win rate | TP1 / TP2 hit | floor binds |
|---|---|---|---|---|---|---|---|---|---|---|
| GC | 48 | 43.8% | -0.010 | -0.47 | -388 | 0.98 | 5.30 | 44.3% | 27.1% / 16.7% | 0 |
| ES | 57 | 52.6% | 0.084 | 4.76 | 277 | 1.22 | 5.93 | 47.6% | 29.8% / 17.5% | 2 |
| NQ | 41 | 34.1% | -0.172 | -7.06 | -696 | 0.63 | 7.08 | 45.3% | 17.1% / 9.8% | 0 |
| POOLED | 146 | 44.5% | -0.019 | -2.76 | -806 | 0.96 | 14.86 | 45.6% | 25.3% / 15.1% | 2 |

Exit reasons, counted per contract:

| scope | breakeven | flip | news | none | stop | tp1 | tp2 |
|---|---|---|---|---|---|---|---|
| GC | 3 | 6 | 2 | 30 | 34 | 13 | 8 |
| ES | 4 | 10 | 2 | 49 | 22 | 17 | 10 |
| NQ | 2 | 8 | 2 | 29 | 30 | 7 | 4 |
| POOLED | 9 | 24 | 6 | 108 | 86 | 37 | 22 |

Skipped signals by reason:

| product | daily_limit | news | no_atr | position_open |
|---|---|---|---|---|
| GC | 224 | 0 | 13 | 81 |
| ES | 133 | 2 | 11 | 111 |
| NQ | 268 | 1 | 12 | 62 |

By half:

| scope | half | trades | win rate | mean R | total R |
|---|---|---|---|---|---|
| GC | discovery | 28 | 46.4% | 0.110 | 3.09 |
| ES | discovery | 36 | 58.3% | 0.172 | 6.18 |
| NQ | discovery | 24 | 37.5% | -0.043 | -1.04 |
| POOLED | discovery | 88 | 48.9% | 0.094 | 8.23 |
| GC | holdout | 20 | 40.0% | -0.178 | -3.56 |
| ES | holdout | 21 | 42.9% | -0.068 | -1.42 |
| NQ | holdout | 17 | 29.4% | -0.354 | -6.02 |
| POOLED | holdout | 58 | 37.9% | -0.190 | -11.00 |

**Part B, variant (NONE exits): NO EDGE** by the fixed bar (pooled mean -0.019, clustered t -0.22, discovery mean 0.094, holdout mean -0.190, n=146). With 9 sessions this is a smoke test, not proof.

#### Timing: Part B, variant (NONE exits), net R by fill time

| bucket | n | mean | win rate |
|---|---|---|---|
| overnight | 141 | -0.008 | 44.7% |
| midday | 4 | -0.135 | 50.0% |
| close | 1 | -1.059 | 0.0% |

| weekday of session | n | mean | win rate |
|---|---|---|---|
| Mon | 33 | 0.057 | 45.5% |
| Tue | 22 | 0.294 | 59.1% |
| Wed | 24 | -0.427 | 25.0% |
| Thu | 34 | -0.055 | 47.1% |
| Fri | 33 | 0.031 | 45.5% |

30-minute slots, one question (10000 permutations within each session, seed 20261019): statistic 26.885, p = 0.0104, which passes at 0.05. A single slot is read only if it passes, and even then it is a candidate for a new holdout.

| slot | n | mean |
|---|---|---|
| 00:30 | 6 | -0.584 |
| 01:00 | 6 | -0.005 |
| 01:30 | 5 | -0.058 |
| 02:00 | 8 | -0.683 |
| 02:30 | 5 | -0.031 |
| 06:00 | 5 | 0.203 |
| 19:00 | 7 | 1.359 |
| 19:30 | 8 | -0.667 |
| 20:00 | 15 | 0.009 |
| 20:30 | 9 | -0.151 |
| 21:00 | 9 | -0.042 |
| 21:30 | 8 | 0.643 |
| 22:00 | 9 | -0.058 |
| 23:00 | 9 | -0.294 |
| 23:30 | 7 | -0.168 |

Not tested (under 5 rows): 00:00 (n=2), 03:00 (n=4), 03:30 (n=1), 04:30 (n=3), 05:00 (n=2), 05:30 (n=2), 06:30 (n=1), 07:00 (n=1), 07:30 (n=1), 08:00 (n=3), 08:30 (n=2), 10:30 (n=2), 11:00 (n=1), 13:30 (n=1), 15:30 (n=1), 18:00 (n=1), 22:30 (n=2)

| session | n | mean | win rate |
|---|---|---|---|
| 2026-10-07 | 13 | -0.303 | 30.8% |
| 2026-10-08 | 16 | -0.075 | 43.8% |
| 2026-10-09 | 19 | 0.262 | 52.6% |
| 2026-10-12 | 18 | 0.107 | 50.0% |
| 2026-10-13 | 22 | 0.294 | 59.1% |
| 2026-10-14 | 11 | -0.574 | 18.2% |
| 2026-10-15 | 18 | -0.037 | 50.0% |
| 2026-10-16 | 14 | -0.284 | 35.7% |
| 2026-10-19 | 15 | -0.002 | 40.0% |


# State expectancy screen: results

Plan: `tasks/edge-screen-round-two-2026-09-23.md`. Run 2026-09-23 from `main` at `4816b501`, with
the script as committed in `f2afe831`, read-only. The command was
`$env:PYTHONPATH="src"; python scripts/score_state_expectancy.py --csv tasks/state-expectancy-cells.csv`.
It took 55 seconds. The CSV holds every cell of both halves, 5,344 rows, and is committed beside
this file.

Units are R after costs, where 1 R is the stop distance `s * T3`. `E_net` is the mean net outcome,
`E_ctrl` the mean of the same trade taken at the grid minutes within plus or minus 60 minutes, `z0`
tests `E_net` against zero, and `zc` tests `E_net` minus `E_ctrl`, both on standard errors clustered
by session date. A win is a gross outcome above zero.

## Reading, against the answers written before the run

The plan wrote three answers before the numbers existed (step 5). The result is the second one,
**B: candidates only.** Fifteen condition-rules pass discovery, none passes the holdout, and 0
promoted is below the chance expectation of 1.05. There is no edge yet.

- **Plain momentum passed discovery and failed the holdout, and it accounts for almost every other
  pass.** The `ALL` baseline, MOMENTUM at s 0.67, k 2, H 60, earned +0.148 R in the discovery half
  (z0 +4.62) and -0.038 R in the holdout (z0 -0.58), exactly its control there. Fourteen of the
  fifteen passes are MOMENTUM, and all fifteen are at s 0.67. The pooled state passes sit at or
  below the baseline in discovery: cumulative_delta BALANCED +0.132, large_trades TWO_SIDED +0.127,
  svi NEUTRAL +0.134, against +0.148 for `ALL`. So the discovery half's sessions rewarded going with
  the last hour, whatever the state, and the holdout half's sessions did not.
- **No state adds to plain momentum out of sample.** Five of the fourteen eligible holdout cells are
  positive, and the best z0 is +1.01: cumulative_delta BALANCED on GC, +0.112 R over 129 rows,
  against +0.062 for `ALL` on GC at the same geometry (s 0.67, k 2, H 240). The state's margin over
  the baseline, +0.05 R, is under half the state cell's own standard error of about 0.11 R.
- **The states that beat their product's baseline most in discovery were the worst in the
  holdout.** On ES, `ALL` MOMENTUM earned +0.049 R in discovery and did not pass, while
  cumulative_delta BALANCED earned +0.136 and options BALANCE +0.330 on the same side rule. In the
  holdout those two returned -0.254 (z0 -2.45) and -0.268. That is what selection on noise looks
  like.
- **Round one's side lean did not hold.** svi DRIFT_LONG, faded at s 0.67, k 3, H 60, was the
  largest discovery pass at +0.479 R over 46 rows and returned -0.074 R over 40 in the holdout. Its
  holdout control was worse, -0.243, so it still beat nearby minutes (zc +1.19), but a trade on it
  lost money. The other two flow leans round one observed did not pass discovery: svi DRIFT_SHORT
  and cumulative_delta UNREWARDED.
- **WITH and REVERSION never passed.** No directional state's own side cleared z0 2.0 in
  discovery; the nearest were options BALANCE WITH on GC (+0.151 R, z0 +1.89) and liquidity
  BREAKOUT WITH on GC (+0.120 R, z0 +1.87). REVERSION is negative in 20 of the 26 REVERSION rows
  printed, zero in one, and positive in five.
- **ES pays three times gold's cost and about seven times the Nasdaq's.** Gross minus net at s 0.67
  is 0.100 R on ES, 0.033 on GC and 0.013 on NQ (the `ALL` rows by product), and 0.202 on ES at
  s 0.33. ES's T3 is 30 ticks, so a two-tick round trip is a large share of any stop set in T3
  units. An ES edge has to clear that before it shows.
- **What the screen could see.** At 8 sessions a half, a discovery pass needs about +0.25 R (premise
  20). B says no state carries an edge of that size in this window. It does not rule out a smaller
  one, and it is one three-week window in one regime.

## What B commits to, and what it needs first

Step 5's answer B: the candidates as selected now are fixed, the script re-runs weekly on sessions
after this run's last session alone, with the weekly signal review (D506), and a candidate becomes
an edge when it passes the holdout rule on those sessions.

The fixed candidates are the fifteen rows of the holdout table below, each with the geometry it
carries. The CSV's `selected` column marks the same fifteen in both halves.

⚠️ **The script cannot run that confirmation yet.** Every run splits the sessions it reads into two
halves and runs discovery again, so `--since 2026-09-24` would be a fresh screen over new sessions,
not a test of these fifteen. Scoring fixed candidates on new sessions is a new mode. Under the
plan's anti-goal, a change after the first run is a new round with its own plan, so it is D597's
gate rather than work done here. The earliest the confirmation can mean anything is the weekend
review of 2026-10-03, when five sessions after 09-23 exist (09-24, 09-25, 09-28, 09-29, 09-30), and
the thinner candidates will need more weeks than that to reach 30 rows.

## What was not scored

- **Degraded:** 2,396 of 6,486 findings, 37%. All of volume_profile's are degraded, as in round
  one, so its states are absent again.
- **Dying contract:** 763 findings keyed to ESU6 or NQU6 on or after 2026-09-14.
- **Per trade:** 749 without a complete window, 17 without a momentum reference within 120 minutes,
  and 21 with zero momentum.

## Output, verbatim

```
findings since 2026-09-01T00:00:00+00:00: 6486 read, 3327 kept
dropped before scoring, degraded: 2396
dropped before scoring, dying contract: 763
discovery sessions (8): 2026-09-01, 2026-09-03, 2026-09-08, 2026-09-10, 2026-09-14, 2026-09-16, 2026-09-18, 2026-09-22
holdout sessions (8): 2026-09-02, 2026-09-04, 2026-09-09, 2026-09-11, 2026-09-15, 2026-09-17, 2026-09-21, 2026-09-23
scored trades: 130451
not scored, incomplete window: 749
not scored, no momentum reference: 17
not scored, zero momentum: 21
units are R after costs; win is a gross outcome above zero

## discovery: 66 condition-rules with an eligible geometry, 98 with none

| specialist       | state       | bias        | product | rule      | s    | k   | H   | n   | sess | win | avg_win | avg_loss | E_gross | E_net  | E_ctrl | z0    | zc    | amb | pass |
|------------------|-------------|-------------|---------|-----------|------|-----|-----|-----|------|-----|---------|----------|---------|--------|--------|-------|-------|-----|------|
| ALL              | ALL         | ALL         | *       | MOMENTUM  | 0.67 | 2   | 60  | 393 | 8    | 49% | 1.32    | -0.87    | 0.194   | 0.148  | 0.035  | 4.62  | 3.80  | 0   | PASS |
| ALL              | ALL         | ALL         | *       | REVERSION | 0.67 | 3   | 240 | 391 | 8    | 26% | 2.63    | -0.99    | -0.054  | -0.099 | -0.024 | -2.00 | -2.17 | 0   | no   |
| cumulative_delta | BALANCED    | neutral     | *       | MOMENTUM  | 0.67 | 2   | 60  | 286 | 8    | 47% | 1.36    | -0.88    | 0.175   | 0.132  | 0.018  | 3.51  | 3.07  | 0   | PASS |
| cumulative_delta | BALANCED    | neutral     | *       | REVERSION | 0.33 | 0.5 | 60  | 286 | 8    | 68% | 0.50    | -1.00    | 0.017   | -0.070 | -0.116 | -1.60 | 1.07  | 1   | no   |
| cumulative_delta | UNREWARDED  | directional | *       | FADE      | 0.67 | 3   | 60  | 45  | 7    | 47% | 1.16    | -0.82    | 0.105   | 0.061  | -0.077 | 0.45  | 3.23  | 0   | no   |
| cumulative_delta | UNREWARDED  | directional | *       | WITH      | 0.33 | 1   | 60  | 46  | 7    | 50% | 1.00    | -1.00    | 0.000   | -0.092 | -0.041 | -0.70 | -0.54 | 0   | no   |
| large_trades     | NEUTRAL     | neutral     | *       | MOMENTUM  | 0.67 | 1   | 240 | 35  | 8    | 69% | 0.93    | -0.95    | 0.337   | 0.296  | 0.057  | 1.65  | 1.80  | 0   | no   |
| large_trades     | NEUTRAL     | neutral     | *       | REVERSION | 0.67 | 3   | 60  | 35  | 8    | 34% | 1.12    | -0.72    | -0.092  | -0.133 | -0.210 | -0.65 | 0.47  | 0   | no   |
| large_trades     | TWO_SIDED   | neutral     | *       | MOMENTUM  | 0.67 | 2   | 60  | 268 | 8    | 48% | 1.31    | -0.88    | 0.176   | 0.127  | 0.006  | 3.38  | 3.30  | 0   | PASS |
| large_trades     | TWO_SIDED   | neutral     | *       | REVERSION | 0.33 | 0.5 | 60  | 268 | 8    | 65% | 0.50    | -1.00    | -0.026  | -0.124 | -0.119 | -4.08 | -0.14 | 0   | no   |
| liquidity        | BREAKOUT    | directional | *       | FADE      | 0.67 | 0.5 | 240 | 144 | 8    | 66% | 0.50    | -1.00    | -0.013  | -0.047 | -0.024 | -0.87 | -0.49 | 0   | no   |
| liquidity        | BREAKOUT    | directional | *       | WITH      | 0.67 | 3   | 240 | 143 | 8    | 34% | 2.48    | -0.99    | 0.200   | 0.166  | -0.016 | 1.13  | 2.69  | 0   | no   |
| liquidity        | BREAKOUT    | neutral     | *       | MOMENTUM  | 0.67 | 3   | 60  | 87  | 8    | 49% | 1.35    | -0.85    | 0.238   | 0.200  | 0.033  | 2.37  | 2.76  | 0   | PASS |
| liquidity        | BREAKOUT    | neutral     | *       | REVERSION | 0.67 | 3   | 240 | 86  | 8    | 29% | 2.52    | -1.00    | 0.024   | -0.013 | -0.022 | -0.11 | 0.12  | 0   | no   |
| liquidity        | TWO_SIDED   | neutral     | *       | MOMENTUM  | 0.67 | 0.5 | 60  | 133 | 8    | 68% | 0.49    | -0.90    | 0.042   | -0.022 | -0.065 | -0.46 | 2.34  | 0   | no   |
| liquidity        | TWO_SIDED   | neutral     | *       | REVERSION | 0.33 | 0.5 | 60  | 133 | 8    | 68% | 0.50    | -1.00    | 0.026   | -0.103 | -0.128 | -3.06 | 0.69  | 1   | no   |
| options          | BALANCE     | directional | *       | FADE      | 0.67 | 2   | 60  | 94  | 8    | 43% | 1.32    | -0.89    | 0.051   | 0.002  | 0.065  | 0.02  | -0.82 | 0   | no   |
| options          | BALANCE     | directional | *       | WITH      | 0.33 | 1   | 240 | 94  | 8    | 61% | 1.00    | -1.00    | 0.213   | 0.114  | -0.161 | 1.38  | 4.95  | 0   | no   |
| options          | BALANCE     | neutral     | *       | MOMENTUM  | 0.67 | 2   | 240 | 165 | 8    | 40% | 1.81    | -1.00    | 0.126   | 0.071  | -0.071 | 0.97  | 2.90  | 0   | no   |
| options          | BALANCE     | neutral     | *       | REVERSION | 0.33 | 0.5 | 60  | 165 | 8    | 67% | 0.50    | -1.00    | 0.000   | -0.110 | -0.127 | -3.15 | 0.51  | 1   | no   |
| svi              | CHOPPY      | neutral     | *       | MOMENTUM  | 0.67 | 1   | 60  | 47  | 7    | 57% | 0.91    | -0.85    | 0.159   | 0.113  | -0.065 | 1.09  | 2.01  | 0   | no   |
| svi              | CHOPPY      | neutral     | *       | REVERSION | 0.67 | 0.5 | 240 | 47  | 7    | 72% | 0.50    | -1.00    | 0.085   | 0.039  | -0.023 | 0.40  | 0.71  | 1   | no   |
| svi              | DRIFT_LONG  | directional | *       | FADE      | 0.67 | 3   | 60  | 46  | 8    | 61% | 1.48    | -0.97    | 0.523   | 0.479  | 0.064  | 3.10  | 3.33  | 0   | PASS |
| svi              | DRIFT_LONG  | directional | *       | WITH      | 0.33 | 0.5 | 240 | 46  | 8    | 65% | 0.50    | -1.00    | -0.022  | -0.110 | -0.177 | -0.90 | 0.51  | 0   | no   |
| svi              | DRIFT_SHORT | directional | *       | FADE      | 0.67 | 3   | 240 | 43  | 8    | 40% | 2.60    | -0.97    | 0.440   | 0.398  | -0.018 | 1.12  | 1.62  | 0   | no   |
| svi              | DRIFT_SHORT | directional | *       | WITH      | 0.33 | 2   | 240 | 43  | 8    | 42% | 1.92    | -1.00    | 0.221   | 0.137  | 0.135  | 0.51  | 0.01  | 0   | no   |
| svi              | NEUTRAL     | neutral     | *       | MOMENTUM  | 0.67 | 2   | 60  | 184 | 8    | 47% | 1.42    | -0.92    | 0.174   | 0.134  | 0.046  | 2.51  | 2.07  | 0   | PASS |
| svi              | NEUTRAL     | neutral     | *       | REVERSION | 0.33 | 1   | 60  | 184 | 8    | 51% | 1.00    | -1.00    | 0.022   | -0.061 | -0.114 | -2.28 | 1.78  | 1   | no   |
| ALL              | ALL         | ALL         | ES      | MOMENTUM  | 0.67 | 1   | 60  | 106 | 6    | 58% | 0.89    | -0.86    | 0.149   | 0.049  | -0.064 | 2.15  | 6.59  | 0   | no   |
| ALL              | ALL         | ALL         | ES      | REVERSION | 0.67 | 2   | 240 | 104 | 6    | 31% | 1.90    | -0.99    | -0.100  | -0.199 | -0.067 | -1.79 | -2.08 | 0   | no   |
| ALL              | ALL         | ALL         | GC      | MOMENTUM  | 0.67 | 2   | 240 | 179 | 8    | 44% | 1.90    | -1.00    | 0.264   | 0.231  | 0.024  | 4.87  | 3.45  | 0   | PASS |
| ALL              | ALL         | ALL         | GC      | REVERSION | 0.67 | 0.5 | 240 | 179 | 8    | 69% | 0.50    | -1.00    | 0.031   | -0.002 | -0.036 | -0.06 | 0.82  | 0   | no   |
| ALL              | ALL         | ALL         | NQ      | MOMENTUM  | 0.67 | 1   | 60  | 108 | 6    | 59% | 0.89    | -0.79    | 0.206   | 0.193  | 0.068  | 2.98  | 2.61  | 0   | PASS |
| ALL              | ALL         | ALL         | NQ      | REVERSION | 0.67 | 0.5 | 240 | 108 | 6    | 59% | 0.50    | -0.98    | -0.102  | -0.116 | -0.066 | -1.37 | -0.85 | 0   | no   |
| cumulative_delta | BALANCED    | neutral     | ES      | MOMENTUM  | 0.67 | 1   | 60  | 65  | 6    | 63% | 0.87    | -0.86    | 0.235   | 0.136  | -0.044 | 2.96  | 4.46  | 0   | PASS |
| cumulative_delta | BALANCED    | neutral     | ES      | REVERSION | 0.33 | 0.5 | 60  | 65  | 6    | 72% | 0.50    | -1.00    | 0.085   | -0.117 | -0.246 | -2.15 | 1.73  | 0   | no   |
| cumulative_delta | BALANCED    | neutral     | GC      | MOMENTUM  | 0.67 | 2   | 240 | 148 | 8    | 42% | 1.91    | -1.00    | 0.218   | 0.185  | 0.013  | 2.77  | 2.68  | 0   | PASS |
| cumulative_delta | BALANCED    | neutral     | GC      | REVERSION | 0.33 | 1   | 240 | 148 | 8    | 53% | 1.00    | -1.00    | 0.068   | 0.000  | -0.067 | 0.01  | 1.41  | 0   | no   |
| cumulative_delta | BALANCED    | neutral     | NQ      | MOMENTUM  | 0.67 | 1   | 60  | 73  | 6    | 58% | 0.89    | -0.83    | 0.159   | 0.146  | 0.013  | 3.20  | 5.59  | 0   | PASS |
| cumulative_delta | BALANCED    | neutral     | NQ      | REVERSION | 0.33 | 1   | 60  | 73  | 6    | 51% | 0.99    | -0.98    | 0.017   | -0.010 | -0.039 | -0.16 | 0.37  | 0   | no   |
| large_trades     | TWO_SIDED   | neutral     | ES      | MOMENTUM  | 0.67 | 1   | 60  | 85  | 6    | 59% | 0.92    | -0.93    | 0.159   | 0.059  | -0.087 | 3.41  | 7.57  | 0   | no   |
| large_trades     | TWO_SIDED   | neutral     | ES      | REVERSION | 0.33 | 0.5 | 60  | 85  | 6    | 73% | 0.50    | -1.00    | 0.094   | -0.108 | -0.193 | -1.91 | 1.25  | 0   | no   |
| large_trades     | TWO_SIDED   | neutral     | GC      | MOMENTUM  | 0.67 | 2   | 240 | 102 | 8    | 41% | 1.86    | -1.00    | 0.178   | 0.145  | -0.055 | 1.96  | 2.25  | 0   | no   |
| large_trades     | TWO_SIDED   | neutral     | GC      | REVERSION | 0.33 | 1   | 60  | 102 | 8    | 54% | 1.00    | -1.00    | 0.078   | 0.011  | -0.082 | 0.26  | 1.42  | 0   | no   |
| large_trades     | TWO_SIDED   | neutral     | NQ      | MOMENTUM  | 0.67 | 0.5 | 240 | 81  | 6    | 80% | 0.50    | -1.00    | 0.204   | 0.190  | 0.017  | 3.72  | 6.60  | 0   | PASS |
| large_trades     | TWO_SIDED   | neutral     | NQ      | REVERSION | 0.67 | 0.5 | 60  | 81  | 6    | 58% | 0.48    | -0.91    | -0.105  | -0.118 | -0.075 | -2.22 | -1.00 | 0   | no   |
| liquidity        | BREAKOUT    | directional | GC      | FADE      | 0.33 | 2   | 240 | 117 | 8    | 32% | 2.00    | -1.00    | -0.051  | -0.119 | -0.024 | -1.10 | -0.94 | 0   | no   |
| liquidity        | BREAKOUT    | directional | GC      | WITH      | 0.67 | 1   | 240 | 117 | 8    | 57% | 1.00    | -0.98    | 0.153   | 0.120  | -0.042 | 1.87  | 2.63  | 0   | no   |
| liquidity        | BREAKOUT    | neutral     | NQ      | MOMENTUM  | 0.67 | 1   | 240 | 45  | 6    | 62% | 1.00    | -1.00    | 0.244   | 0.231  | 0.022  | 2.38  | 2.64  | 0   | PASS |
| liquidity        | BREAKOUT    | neutral     | NQ      | REVERSION | 0.67 | 3   | 240 | 45  | 6    | 31% | 2.29    | -1.00    | 0.023   | 0.010  | 0.013  | 0.06  | -0.02 | 0   | no   |
| liquidity        | TWO_SIDED   | neutral     | ES      | MOMENTUM  | 0.67 | 1   | 240 | 72  | 5    | 58% | 0.98    | -0.98    | 0.163   | 0.064  | -0.124 | 0.61  | 2.55  | 0   | no   |
| liquidity        | TWO_SIDED   | neutral     | ES      | REVERSION | 0.33 | 0.5 | 240 | 72  | 5    | 69% | 0.50    | -1.00    | 0.042   | -0.160 | -0.181 | -3.71 | 0.34  | 0   | no   |
| liquidity        | TWO_SIDED   | neutral     | NQ      | MOMENTUM  | 0.67 | 1   | 60  | 37  | 5    | 65% | 0.87    | -0.73    | 0.312   | 0.299  | 0.085  | 4.80  | 2.96  | 0   | PASS |
| liquidity        | TWO_SIDED   | neutral     | NQ      | REVERSION | 0.67 | 0.5 | 240 | 37  | 5    | 65% | 0.50    | -1.00    | -0.027  | -0.040 | -0.051 | -0.58 | 0.22  | 0   | no   |
| options          | BALANCE     | directional | GC      | FADE      | 0.67 | 2   | 60  | 64  | 8    | 44% | 1.47    | -0.93    | 0.120   | 0.087  | 0.080  | 0.42  | 0.05  | 0   | no   |
| options          | BALANCE     | directional | GC      | WITH      | 0.33 | 1   | 240 | 64  | 8    | 61% | 1.00    | -1.00    | 0.219   | 0.151  | -0.117 | 1.89  | 4.16  | 0   | no   |
| options          | BALANCE     | neutral     | ES      | MOMENTUM  | 0.67 | 3   | 60  | 58  | 6    | 53% | 1.60    | -0.91    | 0.430   | 0.330  | -0.000 | 3.34  | 9.33  | 0   | PASS |
| options          | BALANCE     | neutral     | ES      | REVERSION | 0.33 | 0.5 | 240 | 58  | 6    | 72% | 0.50    | -1.00    | 0.086   | -0.116 | -0.222 | -2.19 | 1.49  | 0   | no   |
| options          | BALANCE     | neutral     | GC      | MOMENTUM  | 0.67 | 2   | 240 | 89  | 8    | 36% | 1.88    | -1.00    | 0.034   | 0.001  | -0.088 | 0.01  | 2.36  | 0   | no   |
| options          | BALANCE     | neutral     | GC      | REVERSION | 0.33 | 2   | 60  | 89  | 8    | 40% | 1.95    | -1.00    | 0.192   | 0.124  | 0.038  | 1.57  | 0.82  | 0   | no   |
| svi              | NEUTRAL     | neutral     | ES      | MOMENTUM  | 0.33 | 2   | 240 | 36  | 5    | 42% | 2.00    | -1.00    | 0.250   | 0.048  | -0.205 | 0.56  | 1.87  | 0   | no   |
| svi              | NEUTRAL     | neutral     | ES      | REVERSION | 0.33 | 0.5 | 60  | 36  | 5    | 78% | 0.50    | -1.00    | 0.167   | -0.035 | -0.222 | -0.69 | 2.51  | 0   | no   |
| svi              | NEUTRAL     | neutral     | GC      | MOMENTUM  | 0.67 | 2   | 240 | 96  | 8    | 40% | 1.90    | -1.00    | 0.148   | 0.115  | -0.018 | 1.62  | 1.78  | 0   | no   |
| svi              | NEUTRAL     | neutral     | GC      | REVERSION | 0.33 | 1   | 60  | 96  | 8    | 53% | 1.00    | -1.00    | 0.062   | -0.005 | -0.089 | -0.10 | 1.58  | 0   | no   |
| svi              | NEUTRAL     | neutral     | NQ      | MOMENTUM  | 0.67 | 3   | 240 | 52  | 6    | 38% | 2.04    | -1.00    | 0.168   | 0.155  | 0.037  | 0.60  | 1.60  | 0   | no   |
| svi              | NEUTRAL     | neutral     | NQ      | REVERSION | 0.33 | 1   | 60  | 52  | 6    | 52% | 1.00    | -1.00    | 0.038   | 0.012  | -0.070 | 0.13  | 0.99  | 0   | no   |

## holdout: 15 selected geometries

| specialist       | state      | bias        | product | rule     | s    | k   | H   | D_E_net | D_zc | n   | sess | win | avg_win | avg_loss | E_gross | E_net  | E_ctrl | z0    | zc    | amb | verdict               |
|------------------|------------|-------------|---------|----------|------|-----|-----|---------|------|-----|------|-----|---------|----------|---------|--------|--------|-------|-------|-----|-----------------------|
| ALL              | ALL        | ALL         | *       | MOMENTUM | 0.67 | 2   | 60  | 0.148   | 3.80 | 398 | 8    | 44% | 1.11    | -0.84    | 0.009   | -0.038 | -0.038 | -0.58 | -0.01 | 0   | candidate             |
| cumulative_delta | BALANCED   | neutral     | *       | MOMENTUM | 0.67 | 2   | 60  | 0.132   | 3.07 | 295 | 8    | 44% | 1.11    | -0.83    | 0.026   | -0.019 | -0.038 | -0.29 | 0.53  | 0   | candidate             |
| large_trades     | TWO_SIDED  | neutral     | *       | MOMENTUM | 0.67 | 2   | 60  | 0.127   | 3.30 | 252 | 8    | 40% | 1.07    | -0.85    | -0.085  | -0.135 | -0.061 | -1.50 | -1.62 | 0   | candidate             |
| liquidity        | BREAKOUT   | neutral     | *       | MOMENTUM | 0.67 | 3   | 60  | 0.200   | 2.76 | 94  | 8    | 40% | 1.02    | -0.84    | -0.090  | -0.120 | -0.047 | -0.85 | -0.92 | 0   | candidate             |
| svi              | DRIFT_LONG | directional | *       | FADE     | 0.67 | 3   | 60  | 0.479   | 3.33 | 40  | 8    | 35% | 1.52    | -0.88    | -0.036  | -0.074 | -0.243 | -0.46 | 1.19  | 0   | candidate             |
| svi              | NEUTRAL    | neutral     | *       | MOMENTUM | 0.67 | 2   | 60  | 0.134   | 2.07 | 174 | 8    | 41% | 1.21    | -0.90    | -0.038  | -0.081 | 0.029  | -0.89 | -3.68 | 0   | candidate             |
| ALL              | ALL        | ALL         | GC      | MOMENTUM | 0.67 | 2   | 240 | 0.231   | 3.45 | 163 | 8    | 37% | 1.90    | -0.99    | 0.095   | 0.062  | -0.032 | 0.89  | 1.70  | 0   | candidate             |
| ALL              | ALL        | ALL         | NQ      | MOMENTUM | 0.67 | 1   | 60  | 0.193   | 2.61 | 119 | 6    | 50% | 0.74    | -0.74    | 0.007   | -0.006 | -0.001 | -0.07 | -0.11 | 0   | candidate             |
| cumulative_delta | BALANCED   | neutral     | ES      | MOMENTUM | 0.67 | 1   | 60  | 0.136   | 4.46 | 79  | 6    | 42% | 0.81    | -0.85    | -0.155  | -0.254 | -0.118 | -2.45 | -3.29 | 0   | candidate             |
| cumulative_delta | BALANCED   | neutral     | GC      | MOMENTUM | 0.67 | 2   | 240 | 0.185   | 2.68 | 129 | 8    | 39% | 1.95    | -1.00    | 0.145   | 0.112  | -0.017 | 1.01  | 1.62  | 0   | candidate             |
| cumulative_delta | BALANCED   | neutral     | NQ      | MOMENTUM | 0.67 | 1   | 60  | 0.146   | 5.59 | 89  | 6    | 53% | 0.70    | -0.72    | 0.026   | 0.013  | -0.005 | 0.19  | 0.38  | 0   | candidate             |
| large_trades     | TWO_SIDED  | neutral     | NQ      | MOMENTUM | 0.67 | 0.5 | 240 | 0.190   | 6.60 | 84  | 6    | 68% | 0.50    | -1.00    | 0.018   | 0.005  | -0.035 | 0.06  | 0.54  | 0   | candidate             |
| liquidity        | BREAKOUT   | neutral     | NQ      | MOMENTUM | 0.67 | 1   | 240 | 0.231   | 2.64 | 57  | 6    | 53% | 1.00    | -0.95    | 0.078   | 0.065  | 0.097  | 0.36  | -0.25 | 0   | candidate             |
| liquidity        | TWO_SIDED  | neutral     | NQ      | MOMENTUM | 0.67 | 1   | 60  | 0.299   | 2.96 | 29  | 6    | 45% | 0.88    | -0.70    | 0.012   | -0.002 | -0.043 | -0.01 | 0.31  | 0   | candidate, ineligible |
| options          | BALANCE    | neutral     | ES      | MOMENTUM | 0.67 | 3   | 60  | 0.330   | 9.33 | 60  | 6    | 37% | 0.97    | -0.83    | -0.168  | -0.268 | -0.111 | -1.44 | -1.58 | 0   | candidate             |

summary: 66 eligible condition-rules, 15 pass discovery, 0 promoted, chance expectation 1.05
cells written to tasks\state-expectancy-cells.csv
```

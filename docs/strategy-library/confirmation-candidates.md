# Confirmation candidates. The fifteen from round two

**Status:** candidate, all fifteen. **Track:** confirmation. **Prior:** none in the index.
**Products:** GC, ES, and NQ; each candidate is pooled or on one product. **Data, from:** specialist
findings, scored only on sessions starting 2026-09-24. **Timeframes:** a 60 or 240-minute horizon.
**Written:** 2026-09-27, from sources at `bba31395`.

## The idea

Round two turned every non-degraded specialist finding since 2026-09-01 into a bracket trade and
asked which state, traded one way at one stop, target and horizon, earned money after costs. Fifteen
condition-rules passed its discovery half and none passed its holdout, so they are fixed as
candidates and scored again only on sessions round two never saw. Fourteen of the fifteen go with the
last hour's move on a subset of the panel times; the fifteenth fades an svi long drift. The round
mostly asks whether momentum on the last hour survives new sessions (library section 7).

## Why it should work

- Plain momentum (#1) earned +0.148 R a trade in discovery (z0 +4.62) and -0.038 R in the holdout,
  exactly its control; no state added to it out of sample (*measured*, round two results).
- At 8 sessions a half, a discovery pass needs about +0.25 R. Round two rules out an edge that large
  in this window, not a smaller one, and the window is three weeks in one regime (*measured* for the
  window, *not measured and it matters* below it; ledger 8.70).
- No specialist state leads price on its own side, on four instruments, and momentum is the control
  every idea has to beat, not an idea (*measured*, catalog M1 and M3).

## Definition

Round two's definitions, frozen 2026-09-23, apply unchanged (round two plan):

- **Population:** non-degraded findings with a nonblank instrument and state; `ALL` is one row per
  contract and minute. **Entry:** the reference close at the finding's time.
- **Side rules:** `MOMENTUM` is the sign of the entry minus the close 60 minutes earlier, from a bar
  no older than 120 minutes. `FADE` is the opposite of a directional finding's bias.
- **Geometry `(s, k, H)`:** a stop at `s` times T3, a target at `k` times the stop, `H` minutes.
  Target first is `+k`; stop first or an ambiguous order is -1; neither is the last close, in stops.
- **Cost:** `2 * tick / (s * T3)` R on every trade and control. **Control:** the same trade at
  the grid minutes divisible by 5, within 60 minutes either side.
- **Session:** the UTC date plus 2 hours, the cluster for standard errors. **Eligible:** at least 30
  trades on at least 5 sessions.

The confirmation round adds (confirmation plan, CONTRACT, frozen 2026-09-23):

- **Sessions:** 2026-09-24 onward; 2026-09-23 is left out, since round two's holdout scored part of
  it. **Looks:** at 16 and 32 complete sessions, each reading the first `L` sessions only.
- **Edge bar:** `t.isf(0.05 / 30, sessions - 1)`, 3.484 at 16 sessions and 3.180 at 32. Fifteen
  candidates at two looks is 30 tests, which holds the chance of any false edge to 5%.
- **Edge:** eligible, `E_net > 0`, `E_net - E_ctrl > 0` unless the condition is `ALL`, and z0 at or
  above the bar. An interim table between looks carries no verdict. No edge at look 2 retires it.
- **Test-ready:** no parameter is open; a change after the first database run is a new round (plan
  anti-goals).

## The fifteen, with round two's numbers

R after costs. D is discovery, H the holdout; each half had 8 sessions pooled and 5 to 8 by product.
All numbers are from `tasks/state-expectancy-results.md` (*measured*, run 2026-09-23 from
`4816b501`); conditions and geometries match the confirmation plan's CANDIDATES table.

| # | Condition | Rule | Product | s, k, H | D n | D E_net | D z0 | D zc | H n | H E_net | H E_ctrl | H z0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | ALL | MOMENTUM | pooled | 0.67, 2, 60 | 393 | +0.148 | 4.62 | 3.80 | 398 | -0.038 | -0.038 | -0.58 |
| 2 | ALL | MOMENTUM | GC | 0.67, 2, 240 | 179 | +0.231 | 4.87 | 3.45 | 163 | +0.062 | -0.032 | 0.89 |
| 3 | ALL | MOMENTUM | NQ | 0.67, 1, 60 | 108 | +0.193 | 2.98 | 2.61 | 119 | -0.006 | -0.001 | -0.07 |
| 4 | cumulative_delta `BALANCED` | MOMENTUM | pooled | 0.67, 2, 60 | 286 | +0.132 | 3.51 | 3.07 | 295 | -0.019 | -0.038 | -0.29 |
| 5 | cumulative_delta `BALANCED` | MOMENTUM | ES | 0.67, 1, 60 | 65 | +0.136 | 2.96 | 4.46 | 79 | -0.254 | -0.118 | -2.45 |
| 6 | cumulative_delta `BALANCED` | MOMENTUM | GC | 0.67, 2, 240 | 148 | +0.185 | 2.77 | 2.68 | 129 | +0.112 | -0.017 | 1.01 |
| 7 | cumulative_delta `BALANCED` | MOMENTUM | NQ | 0.67, 1, 60 | 73 | +0.146 | 3.20 | 5.59 | 89 | +0.013 | -0.005 | 0.19 |
| 8 | large_trades `TWO_SIDED` | MOMENTUM | pooled | 0.67, 2, 60 | 268 | +0.127 | 3.38 | 3.30 | 252 | -0.135 | -0.061 | -1.50 |
| 9 | large_trades `TWO_SIDED` | MOMENTUM | NQ | 0.67, 0.5, 240 | 81 | +0.190 | 3.72 | 6.60 | 84 | +0.005 | -0.035 | 0.06 |
| 10 | liquidity `BREAKOUT` | MOMENTUM | pooled | 0.67, 3, 60 | 87 | +0.200 | 2.37 | 2.76 | 94 | -0.120 | -0.047 | -0.85 |
| 11 | liquidity `BREAKOUT` | MOMENTUM | NQ | 0.67, 1, 240 | 45 | +0.231 | 2.38 | 2.64 | 57 | +0.065 | +0.097 | 0.36 |
| 12 | liquidity `TWO_SIDED` | MOMENTUM | NQ | 0.67, 1, 60 | 37 | +0.299 | 4.80 | 2.96 | 29 | -0.002 | -0.043 | -0.01 |
| 13 | options `BALANCE` | MOMENTUM | ES | 0.67, 3, 60 | 58 | +0.330 | 3.34 | 9.33 | 60 | -0.268 | -0.111 | -1.44 |
| 14 | svi `DRIFT_LONG` | FADE | pooled | 0.67, 3, 60 | 46 | +0.479 | 3.10 | 3.33 | 40 | -0.074 | -0.243 | -0.46 |
| 15 | svi `NEUTRAL` | MOMENTUM | pooled | 0.67, 2, 60 | 184 | +0.134 | 2.51 | 2.07 | 174 | -0.081 | +0.029 | -0.89 |

Single rows (*measured*, round two results). #12 had 29 holdout trades, one short of eligible. #6
was the best holdout cell (z0 +1.01) against +0.062 for #2 at the same geometry, a margin under half
its standard error of about 0.11 R. #5 and #13 beat ES's plain momentum (+0.049 R, no pass) most in
discovery and were the two worst in the holdout. #14 lost in the holdout, but its control lost more
(zc +1.19). #4, #8 and #15 sat at or below #1 in discovery. Five of the fourteen eligible holdout
cells were positive; 0 promoted is below the chance expectation of 1.05.

## How it would be measured

- **The script:** `scripts/confirm_state_candidates.py`, read-only, importing round two's scorer
  unchanged, with results in `tasks/edge-confirmation-results.md`, which doesn't exist yet.
- **Reach:** a pass is a coin flip at a true edge of 0.15 to 0.40 R (median 0.22) at look 1 and 0.10
  to 0.26 R (median 0.14) at look 2, if the error falls with root sessions (*mechanism*, P11).
- **Dates:** with a session every weekday, the looks fall at the weekly reviews of 2026-10-17 and
  2026-11-07; a dark day moves both later (*mechanism*, P13).
- **Timing:** the 2026-09-24 timing ruling doesn't re-slice this frozen family; a timing candidate
  goes to the next discovery round (confirmation plan, DECIDED).

## Evidence so far

None on the new sessions: no look is reached and no run is recorded. **The build state, two
ways.** Library section 7 says the round "is planned and frozen, and not
built (ruling 2026-09-24)". The confirmation plan's STATUS, updated 2026-09-25, says the hold is
lifted for this read-only script, on a recommendation of the session's that the operator took, and
the script waits on the implementer route, whose first Cline probe is the operator's to run. Both say
it isn't built. The sessions accrue meanwhile: neither table the scorer reads has a retention policy.

**Two rules for "edge".** Round two's results say a candidate becomes an edge when it passes round
two's holdout rule (z0 at least 1.65) on new sessions. The confirmation plan replaces that with the
bar above, because fifteen null candidates under the old rule give a false pass with probability
about 0.60 (*mechanism*, P9). The frozen bar is the plan's.

**A composition shift.** The 2026-09-22 repoint raised the usable svi share on ES from 48% to 62% and
on NQ from 60% to 90%, so #14 and #15 will draw relatively more ES and NQ rows than in discovery
(*measured*, confirmation plan, DECIDED).

## Related entries

- **M3:** plain momentum is the control every strategy has to beat; #1 to #3 are it.
- **F1, F4, A4 and A5:** the first screen, run 2026-09-27, is a separate ledger row with its own 132
  tests; the fifteen here count 30 of their own (library section 11).

## What would move it

- At a look, a candidate that is eligible, above zero, above its control unless it is `ALL`, and at
  or above the bar: an edge, recorded in the ledger (confirmation plan).
- No edge at look 2: all fifteen retire, and a further search is a new round.

## Sources

- `tasks/state-expectancy-results.md:16-68`, `:81-90`, `:96-160` (D), `:163-183` (H).
- `tasks/edge-screen-round-two-2026-09-23.md:37-91`; `tasks/combination-ideas-2026-09-24.md:80`, `:82`.
- `tasks/edge-confirmation-2026-09-23.md:10-14`, `:19-109`, `:115-127`, `:149-209`.
- `docs/strategy-library.md:32`, `:49`, `:298-324`, `:425-428`; ledger 8.70 at `:8137-8178`.

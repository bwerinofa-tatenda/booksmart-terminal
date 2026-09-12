# Episodes: do they precede action? (follow-up to ledger 8.60)

## STATUS

- **STATUS**: step 1 done; steps 2 to 4 not started, and two of them are refuted (see DECIDED)
- **LAST UPDATED**: 2026-09-12
- **DONE**:
  - 8.60 census and outcome scoring, `e9e0d761`
  - `scripts/score_episode_followthrough.py` written and run at 15 and 60 min; ledger 8.61 appended
    (this commit)
- **NEXT**: operator decision on the four product questions under OPEN. No code step is unblocked
  until one is taken; the replay harness (step 2 below) is the only step that is useful under every
  answer, and it is a build, not a measurement.
- **DECIDED** (mine, on the measurement in 8.61):
  - A minimum inter-burst gap for LOADING_AGGRESSIVE is NOT built: campaigns >= 900 s carry no
    direction at either horizon (93 rows), and the short flurry is the only cell with a range lift.
  - A 3-to-5-close acceptance for BREAK_ACCEPT is NOT built on the stored evidence: rows that took
    longer to promote fade the same as fast ones. A replay could still test it, but the duration
    proxy gives no reason to expect a different sign.
  - Multi-slot passive tracking stays worth building for SAMPLE SIZE only (13 scored rows), not as
    an edge claim.
- **OPEN** (product decisions, operator's):
  1. BREAK_ACCEPT: invert the ledger contribution (it is a 0.2 T3 fade on 586 rows), zero its
     weight, or keep it as is.
  2. LOADING_AGGRESSIVE: keep contributing a SIDE to the ledger (measured no side at any horizon) or
     re-type it as an activity flag (+0.11 T3 range at 15 min, z +5.9).
  3. FLOW_ABSORPTION: it precedes quiet (-0.61 T3 range at 60 min). Surface as a "no move expected"
     marker, or leave it.
  4. Chart episode layer with EXPIRED markers: UI design, unchanged from 8.60.

## Premises

| claim | label | evidence | date |
|---|---|---|---|
| At 60 min no PROMOTED type's realised range differs from its +/-60 min neighbourhood by more than 0.05 T3 | measured | `python scripts/score_episode_followthrough.py --horizons 15,60`, "by type" table at 60 min | 2026-09-12 |
| BREAK_ACCEPT MFE -0.21 / MAE +0.20 T3 at 60 min on 586 rows, same sign on every product, regime and session with 20 rows | measured | same run, the three 60 min split tables | 2026-09-12 |
| LOADING_AGGRESSIVE rows with duration >= 900 s show no side at 15 or 60 min (93 to 100 rows) | measured | same run, "open-to-promote duration" tables | 2026-09-12 |
| Therefore a minimum inter-burst gap would not add direction | inference from the row above | duration is a proxy for gap; the replay would be the direct test | 2026-09-12 |
| BREAK_ACCEPT rows promoted in < 60 s and in < 300 s fade equally (-0.18/+0.18, -0.23/+0.21) | measured | same run | 2026-09-12 |
| Therefore a slower acceptance is not supported by stored rows | inference from the row above | duration is not a close count; a replay is the direct test | 2026-09-12 |
| STOP_RUN_RECLAIM range +0.50, MFE +0.39 at 15 min | measured, 16 rows | same run | 2026-09-12 |
| The scorer's control drops incomplete windows on both sides symmetrically | mechanism | `scripts/score_episode_followthrough.py`, `control_samples` and `score_all` both test `_window_complete` | 2026-09-12 |

## Steps as originally proposed (2026-09-11) and their state

1. Follow-through metric. DONE, refutes 3.1 and 3.2 below.
2. Replay harness over `public.trades` through the real detectors, shaped like
   `scripts/replay_absorption_offline.py`. Not started. Still the instrument for STOP_RUN_RECLAIM's
   sample and for any acceptance sweep the operator still wants.
3. Definition changes: 3.1 inter-burst gap REFUTED; 3.2 longer acceptance NOT SUPPORTED; 3.3
   multi-slot passive still justified for sample size.
4. Ledger weight sweep with `scripts/replay_ledger.py`. Runs after OPEN 1 and 2 are decided.

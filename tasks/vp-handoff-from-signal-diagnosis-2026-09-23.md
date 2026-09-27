# Volume profile findings from the signal diagnosis

**For:** the session that owns `tasks/vp-specialist-upgrade-2026-09-21.md` and
`tasks/vp-upgrade-implementation-2026-09-22.md`, to read when it plans.
**From:** the signal-diagnosis session, which owns this file. Nothing here edits the VP plans.
**Why:** operator ruling 2026-09-23 in `tasks/operator-rulings.md`. The volume profile fixes the
signal diagnosis needed fold into the VP upgrade, and the signal diagnosis plans none of its own.
**Answered:** 2026-09-23 by the VP session at `4c63dff6`, in
`tasks/vp-upgrade-implementation-2026-09-22.md`, section "The signal diagnosis handoff". All three
recommendations were taken, net expectancy as I26.

These are findings and where they were measured. The design calls stay with the VP session, per the
ruling of the same day that the VP design is that session's to reason out.

## What the VP upgrade inherits

1. **Work-order item 4's volume profile half:** *"`volume_profile` never votes"*
   (`docs/signal-review/2026-09-20/past-week-diagnosis.md:116`). The other two halves of item 4 are
   planned elsewhere, and both plans exclude volume profile by contract:
   `tasks/divergence-gate-2026-09-22.md:56` and `tasks/panel-unblind-2026-09-22.md:40`.
2. **The edge screen's open re-run.** Once `classify_volume_profile` returns non-degraded findings,
   its states get scored with `scripts/score_dimension_states.py` before they carry weight. D595 in
   `docs/work-inventory.md` and the OPEN list of `tasks/edge-screen-2026-09-22.md` both carry it.

## Measured facts

| # | Finding | Evidence | Already in the VP plan |
|---|---|---|---|
| 1 | Since 2026-09-01, all 1,075 volume profile findings are degraded, state BALANCE, on `developing_va_unimplemented` | `select state, degraded, count(*) from booksmart_data.staging_specialist_findings where specialist_key='volume_profile' and generated_at >= '2026-09-01' group by 1,2`, run 2026-09-23 | Yes: premises 10, 12a, and 26 |
| 2 | Degraded on 892 of 892 panels over the month (`developing_va_unimplemented` 867, `developing_va_disabled` 25), and 307 of 307 in the week after the 09-14 deploy | `docs/signal-review/2026-09-20/feature-attribution.md:51-52`, `past-week-diagnosis.md:38` | Partly, premise 26 counts rows over 30 days |
| 3 | **The only non-degraded volume profile states on record are from the LLM specialist:** 601 BALANCE, 88 CONTINUATION and 47 REVERSAL, dated 2026-06-29 to 2026-08-05, before the mech switch | Same table with no date bound, grouped by `state, degraded` with `min` and `max` of `generated_at`, run 2026-09-23 | No |
| 4 | So those counts are not a base rate for a mech volume profile state. Two of my own records printed them without the date range: `tasks/signal-diagnosis-2026-09-20.md:104` and premise row 81 of `tasks/edge-screen-2026-09-22.md`. Both now carry the correction | Row 3 | No |
| 5 | Volume profile has zero scorable directional votes in the component accuracy table, so there is no evidence either way on whether a profile state carries a side | `feature-attribution.md:104` | No |
| 6 | R8's `_fstate(vp) != "CONTINUATION"` escape can never close while the classifier defers | `feature-attribution.md:52`; `ai/mech_directive.py:647` | Yes, premise 18b |
| 7 | Volume profile is not in `_DIM_OF_KEY`, so a state that stops deferring still adds no vote | `ai/specialists/fusion.py:30-37` | Yes: premises 11 and 18 |

## What the edge screen found on the other five dimensions

Run 2026-09-23 from `main` at `cff3d527`. Full tables in `tasks/dimension-edge-results.md`, the
numbers in ledger entry 8.69, the decision in D595.

- **No directional state precedes movement on its own side beyond a local control** at either
  horizon in the pooled table or in any product. The screen compares each finding's forward range and excursions
  with those of findings within 60 minutes of it, in T3 units.
- **The flow states lean slightly against the side they name.** At 60 minutes, pooled, `d_mfe`
  minus `d_mae` is -0.22 for svi DRIFT_LONG, -0.18 for cumulative_delta UNREWARDED and -0.15 for svi
  DRIFT_SHORT, against a local range of about 1.8 T3. Observed and not tested, since the screen puts
  a z on range and not on side.
- **One cell is outside flat and has no side:** large_trades NEUTRAL, which marks a quiet stretch
  that then gets busier (z +4.3 at 15 minutes, +3.1 at 60, on ES and NQ and not on GC).
- **The z values overstate independence**, because findings a few minutes apart share most of a
  forward window. ⚠️ **Corrected the same day:** findings are hourly per instrument and specialist
  (median gap 60.0 minutes), so the overlap is small. ES and NQ moving together at the same hour
  inflate the pooled z and nothing else. The per-product large_trades result stands.
- **Round two scores what a trade on each state earns**, in R after costs, with a holdout:
  `tasks/edge-screen-round-two-2026-09-23.md`. Its script can score volume profile states the same
  way once they stop deferring.

## What I would weigh when planning

These are recommendations of mine (D298), offered to a session whose design calls are its own.

1. **Screen a new state before it votes or lifts a gate.** Nothing the four votable dimensions emit
   has shown a side edge, and the upgrade's premise 18f already notes that a CONTINUATION lifting
   R8's WAIT makes the system more active. The edge screen can only score findings that have been
   persisted, so it measures after a deploy. A screen before deploy needs the VP plan's own replay.
2. **The standing aim is win rate toward 80% without lowering the number of signals.** A state
   that lifts a WAIT raises the count; one that votes a side moves the win rate only if the side
   carries information, which row 5 says nobody has measured yet. 🔀 **Reframed by operator ruling
   2026-09-23:** the aim is maximised net expectancy per trade, win rate and payoff together, and
   80% was a figure of speech. So a new state is worth a vote when a trade on it earns more than
   the same trade at a nearby minute, which is what round two's control measures.
3. **Two held plans touch the same files as F8b.** Neither has started, and each needs a go in
   words. Whichever lands second rebases.

| Plan | Files it changes that F8b is likely to touch |
|---|---|
| `tasks/divergence-gate-2026-09-22.md` (items 2 and 4's delta half) | `ai/mech_dimensions.py` (`classify_cumulative_delta`, near `classify_volume_profile`); `ai/mech_directive.py` (`SynthInputs` and a conviction modifier beside the R5 and R7 maps, the same file as R8) |
| `tasks/panel-unblind-2026-09-22.md` (item 4's panel half) | `ai/specialists/fusion.py` (`fuse_flow_vote`, the file holding `_DIM_OF_KEY`); `ai/mech_dimensions.py` (a log line at the delta tie); `signals/repository.py` (`_FLOW_DOCTRINE`) |

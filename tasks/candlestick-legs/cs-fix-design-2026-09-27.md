# Candles review fixes F3, F4, F5, F6, F8: the brief's design

Written 2026-09-27 for `tasks/candlestick-specialist-plan.md` NEXT. The brief isn't written yet;
this file holds every call already taken so a resume doesn't re-derive them. Target: branch
`candles-specialist` at `96cfdf12`, worktree `Projects/booksmart-candles`. Findings are in
`docs/candles-specialist-code-review-2026-09-27.md`. F1 and F2 wait on the operator.

## Decided (mine)

- **Apply mechanism:** the brief uses the Tower format (`#### S1.1 EDIT \`path\`` with `find` and
  `replace` blocks), applied by `tasks/tower-plan/apply-edits.mjs` copied untracked to
  `<wt>/.csfix/bin/apply-edits.mjs` (its REPO is two directories up, so it resolves to `<wt>`).
  Run `--check` before each apply. The precondition then allows untracked `BRIEF-*.md` and `.csfix/`.
- **F6 is pinned through `_candles_15m_state` with a fixed `now`**, not through wiring arms at
  `now - 7200`: the orchestrator reads the wall clock later than the test, so a wiring arm at the
  edge is stale and the `>=` mutant can't be killed.
- **F5 is stated, not fixed:** the replay population is emitted signals only.
- **F7 is discounted** (see the review).
- The vote in the replay is read at the panel the signal used (`staging_fusion_panels`,
  `cycle_mode = 'live_bias'`, newest at or before the signal), not at the signal's epoch.

## Commits, in order

1. **S1, F6 (tests only).** CREATE `tests/ai/test_orchestrator_candles_state.py`: `_AS_OF` =
   2026-09-15 14:00Z epoch; `_ctx(timeframes)`; `_at(seconds_after)`; a state at exactly
   `_CANDLES_STALE_SECONDS` is read; one second past it is None.
2. **S2, F8 red.** Add `test_a_timeframes_value_that_is_not_a_mapping_reads_as_no_state`:
   `_candles_15m_state(_ctx(["15m"]), _at(0)) is None`. Today it raises AttributeError.
3. **S3, F8 green.** In `orchestrator.py`, replace
   `cell = (payload.get("timeframes") or {}).get("15m")` with
   `timeframes = payload.get("timeframes")` and
   `cell = timeframes.get("15m") if isinstance(timeframes, dict) else None`.
4. **S4, F3 and F4 red.** In `tests/test_candle_replay.py`, import `cap_move` and `score` in
   place of `cap_raised`; replace the last test with: `cap_move("LONG", float(n), 0.0, "with")`
   over `range(5)` is `["same","raised","same","raised","same"]`; `"none"` gives `"same"`;
   `cap_move("LONG", 2.0, 2.0, "with") == "raised"`; `cap_move("LONG", 2.0, 1.0, "against") ==
   "lowered"`; and a `score([row], [], {"GC": _days()})` test with the signal at `_TURN + 2000`
   and `panel_at` at `_TURN + 200`, asserting the vote is `"with"`. The dry run must show the vote
   at `_TURN + 2000` is not `"with"`, or the timing test doesn't discriminate.
5. **S5, F3, F4 and F5 green** in `scripts/candle_replay.py`: import `FusionPanel` and
   `_TIER_ORDER`; the SQL gains `p.generated_at as panel_at, p.long_alignment_score as
   long_score, p.short_alignment_score as short_score` from a lateral join on
   `booksmart_data.staging_fusion_panels` (same root by `split_part`, `live_bias`, newest
   `generated_at <= s.generated_at`); `aligned_for(side, long, short)` builds a `FusionPanel`
   (flow_vote None, empty dim_votes, `dimensions_aligned = floor(max)`) and returns
   `dimensions_for_bias(side)`, which is 0 on a tie; `cap_move` compares `_TIER_ORDER` of
   `_clamp_cap` before and after adding the vote to its side; `cap_raised` goes; `Scored.aligned`
   becomes `cap: str | None` and `control: bool | None` (stored `panel_aligned` equals
   `aligned_for`); `render` reports raised and lowered, the control count, and the F5 line "The
   population is emitted signals only, so a candidate the vote would have lifted past
   `MECH_WAIT` or a gate is not in it."

## After the leg (the session's)

Rerun the replay by the container route and commit `tasks/candle-replay-results.md` on the
branch; mutate `>` to `>=`, the threshold, the F8 guard, and the vote's read time, each killed;
full suite and ruff; record DECIDED in the plan.

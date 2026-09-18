# DeepSeek V4.1 Flash vs Sonnet 5 on three mech signals that reached T3

**STATUS:** IN PROGRESS
**LAST UPDATED:** 2026-09-18, prompts built and controls passed, model calls next
**DONE:**
- Cases chosen from `booksmart_data.signal_events` (see DECIDED).
- `llmcmp_probe.py` (scratchpad) gained `dsmax`, `ds_micro`, `t3score` and `replay`. Prompts built
  in-container for `t3gc 22191`, `t3es 20862`, `t3nqb 20245`. The directive in every prompt
  matches the mech's `decision_json.inputs`.
- Controls passed: `t3score <case> mech` rebuilds the stored entry, stop and targets exactly on
  all three, and `replay <case> mech 480` reaches T3 with no stop on all three.
**NEXT:**
- `ds_micro <case> deepseek-flash 393216` for t3gc, t3es, t3nqb, one at a time, in the product
  container that owns the case. Then Sonnet through `claude -p` with
  `CLAUDE_CODE_MAX_OUTPUT_TOKENS=128000`, one at a time.
**DECIDED:**
- The operator asked for "one signal that hit t3 for each of the assets". `target_index` is
  0-based (`telegram/formatters.py:633` renders `T{target_index + 1}`), so T3 is index 2.
- Cases: GC 22191 (`180926ASIA2` LONG MEDIUM, 09-18), ES 20862 (`140926NY3` SHORT LOW, 09-14),
  NQ 20245 (`110926ASIA2` LONG LOW, 09-11). Each was emitted by `mech-directive-v1`, is not a
  suppressed duplicate, has no STOP_HIT, rebuilds to its stored geometry, and replays to T3 on
  minute bars with the stop checked first.
- NQ 20870 (`140926NY6`) was the first NQ pick and is dropped: NQ printed 29301 and 29301.25
  (5 lots) at 18:00:27.83Z, 27 s after emission, against a 29301.0 stop. The tracker never saw
  it. NQ 19306 is dropped because today's geometry puts its stop at 29641, not the stored 29661.
- Output ceilings: DeepSeek's API rejects `max_tokens` above 393,216 (measured with `dsmax`);
  Sonnet 5's is 128K (`claude-api` skill, `shared/models.md:68`).
- Micro pipeline only. The mech replaces the micro call, not the brief, so the question is
  whether the LLM micro, handed the same inputs, takes the same trade.
- "The raw information that led the mech to emit" is what `_build_mech_candidate` reads
  (`orchestrator.py:3617-3732`): the directive (`parsed_brief`), the bias status, and the
  context for the entry price and the mechanical geometry. The prompt is
  `build_signal_prompt(ctx, macro_brief=<brief in effect>, bias_status=<stored>)`. No UOA,
  because it is not persisted and the mech does not read it.
- No output cap: DeepSeek gets its API maximum `max_tokens`, Sonnet gets its maximum through
  `CLAUDE_CODE_MAX_OUTPUT_TOKENS`. Thinking off on both, verified per call.
- Calls run one at a time, so latency is not inflated by concurrency.
- Accuracy is scored three ways: direction against the mech, the geometry production would
  write from the model's own entry and tier, and a replay of that geometry over `minute_bars`.
**OPEN:**
- The live tracker checks only the first print of each exchange second
  (`main.py:6551-6560`), so an intra-second stop touch is never seen and a recorded T3 can be a
  stop-out. Seen on NQ 20870. Its prevalence across post-sprint signals is not measured yet.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| All three signals reached T3 | measured | `signals.payload.targets`: T3 `hit_at` 05:39:32Z (GC), 18:05:52Z (ES), 19:22:26Z (NQ) | 2026-09-18 |
| The mech reads only the directive, bias status, open position and context | measured | `orchestrator.py:3640-3732` | 2026-09-18 |
| On the LLM path the model sets direction, tier and entry; stop and targets are mechanical | measured | `_parse_signal_response` calls `_extract_trade_plan` then `_apply_mechanical_geometry` (`orchestrator.py:3767-3777`) | 2026-09-18 |
| Geometry uses ATR 8.6 on GC and none on ES and NQ | measured | `signal_attempts.atr_points` 8.6 (GC), NULL with `atr_reason` THIN (ES, NQ) | 2026-09-18 |
| `minute_bars` covers the replay windows | measured | GC 431 rows, ES 347, NQ 347 over the two windows, 432 minutes in all | 2026-09-18 |

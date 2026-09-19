# DeepSeek V4.1 Flash vs Sonnet 5 on three mech signals that reached T3

**STATUS:** DONE
**LAST UPDATED:** 2026-09-18, all six calls scored, results below
**DONE:**
- Cases chosen from `booksmart_data.signal_events` (see DECIDED).
- `llmcmp_probe.py` (scratchpad) gained `dsmax`, `ds_micro`, `t3score` and `replay`. Prompts built
  in-container for `t3gc 22191`, `t3es 20862`, `t3nqb 20245`. The directive in every prompt
  matches the mech's `decision_json.inputs`.
- Controls passed: `t3score <case> mech` rebuilds the stored entry, stop and targets exactly on
  all three, and `replay <case> mech 480` reaches T3 with no stop on all three.
- DeepSeek: `ds_micro <case> deepseek-flash 393216`, three calls, one at a time.
- Sonnet: `claude -p --model claude-sonnet-5` with `CLAUDE_CODE_MAX_OUTPUT_TOKENS=128000` and
  `alwaysThinkingEnabled: false`, three calls, one at a time; read back with `sn_t3.py`.
- Scored with `t3score` and `replay` in the owning container. Results below.
**NEXT:**
- Nothing for the comparison. The tracker defect in OPEN moved to
  `tasks/tracker-intra-second-2026-09-18.md`.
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
- None for the comparison. The live tracker checks only the first print of each exchange second
  (`main.py:6551-6560`), so an intra-second stop touch is never seen and a recorded T3 can be a
  stop-out (NQ 20870). This is the unbuilt second half of O2 (`prior-findings.md:22`); it is
  measured and fixed in `tasks/tracker-intra-second-2026-09-18.md`.

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| All three signals reached T3 | measured | `signals.payload.targets`: T3 `hit_at` 05:39:32Z (GC), 18:05:52Z (ES), 13:03:23Z (NQ). The NQ time read 19:22:26Z until 2026-09-19, which does not match NQ 20245's stored T3 (`29460.0@2026-09-11T13:03:23Z`) and was carried over from the dropped NQ 20870 pick | 2026-09-18 |
| The mech reads only the directive, bias status, open position and context | measured | `orchestrator.py:3640-3732` | 2026-09-18 |
| On the LLM path the model sets direction, tier and entry; stop and targets are mechanical | measured | `_parse_signal_response` calls `_extract_trade_plan` then `_apply_mechanical_geometry` (`orchestrator.py:3767-3777`) | 2026-09-18 |
| Geometry uses ATR 8.6 on GC and none on ES and NQ | measured | `signal_attempts.atr_points` 8.6 (GC), NULL with `atr_reason` THIN (ES, NQ) | 2026-09-18 |
| `minute_bars` covers the replay windows | measured | GC 431 rows, ES 347, NQ 347 over the two windows, 432 minutes in all | 2026-09-18 |
| Both models ran with thinking off and hit no output cap | measured | DeepSeek `finish_reason=stop`, `reasoning_chars=0` on all 3; Sonnet 1 turn, `end_turn`, `thinking_tokens=0` on all 3 | 2026-09-18 |
| DeepSeek's GC entry 4395.25 never traded after emission | measured | `minute_bars` GCZ6 04:30 to 04:42: lowest low 4396.1 | 2026-09-18 |

## Results

### Verdicts and scoring

| Case | Mech | DeepSeek Flash | Sonnet 5 |
|---|---|---|---|
| GC 22191, LONG MEDIUM, directive MODERATE, 2 dims | T3 | **LONG MEDIUM**, entry 4395.25; production geometry stop 4388.8, targets 4401.7 / 4407.8 / 4413.8; replay **T3** (04:42, 05:07, 05:42), no stop | NO_SIGNAL `GATE_3+WAIT_OPTIONS_FADE`: haircut MODERATE to WEAK for the mean-reversion regime under the $4400 call wall |
| ES 20862, SHORT LOW, directive WEAK, 1 dim | T3 | NO_SIGNAL `WAIT_CHOP+GATE_3` | NO_SIGNAL `GATE_3+WAIT_CHOP` |
| NQ 20245, LONG LOW, directive WEAK, 1 dim | T3 | NO_SIGNAL `WAIT_BOOK_DEFENSE+WAIT_OPTIONS_FADE+GATE_3` | NO_SIGNAL `WAIT_BOOK_DEFENSE` |

DeepSeek took 1 of the 3 winners and Sonnet took none. The one DeepSeek trade is the same
direction and tier as the mech, and its geometry also reaches T3. Its entry zone sat 1.65 points
below the market and never traded, so it wins only under the tracker's fill-at-emission
convention or as a market order; at 4396.9 the same targets and stop still give T3.

### Latency and cost

| Case | DeepSeek latency | DeepSeek in / out tokens | Sonnet latency (API) | Sonnet out tokens | Sonnet cost |
|---|---|---|---|---|---|
| GC | 15.2 s | 30,851 / 3,303 | 62.6 s | 5,186 | $0.103 |
| ES | 9.3 s | 30,657 / 1,660 | 40.5 s | 3,977 | $0.088 |
| NQ | 17.3 s | 31,045 / 3,514 | 58.8 s | 4,838 | $0.099 |

DeepSeek is 3.4 to 4.4 times faster on every case. At the off-peak rate the earlier report used
($0.15/M in, $0.60/M out), each DeepSeek call costs at most $0.007 before cache discounts, about
15 times cheaper than Sonnet through the CLI. Both models had warm prompt caches (DeepSeek about
23K of 31K tokens, Sonnet about 36K), which flatters both latencies about equally.

### Accuracy of the reasoning

- Every number either model cited was checked against its prompt; none was invented.
- The ES and NQ stand-asides follow the skill as written: GATE_3 refuses a WEAK macro directive
  with one aligned dimension and no trigger anchor. The mech trades that same directive at LOW
  tier. So on those two cases the gap is doctrine against the mech, not model error, and it cost
  two T3 winners.
- On ES both models read the tape as UNREWARDED(BUY), which the skill defines as weak or early
  buy continuation (`skills/es/trader_expert.md:142-144`). Reading it against the short is
  consistent with the skill.
- On NQ, Sonnet saw the 29235.75 sell defense being absorbed (34 to 1); DeepSeek cited only the
  defended level. Price then broke up through it. That is the one place Sonnet read the book
  better, and it still stood aside.
- On GC, Sonnet's haircut is a defensible regime read, but it removed the only trade either model
  could have taken, and the call wall did not hold.
- The stop and targets DeepSeek wrote in its visible answer (4391.50, 4407.8, ...) are discarded
  by production, which always writes mechanical geometry. Only its direction, tier and entry
  matter.

### Verdict

DeepSeek Flash is the better micro model on this sample: faster on every call, far cheaper, and
the only one that took a winner. Neither model beats the mech here: the mech took all three
winners, DeepSeek one, Sonnet none.

### Limits

- n = 3, all winners by selection. This measures how many winners each model gives up, not how
  many losers it filters. The test that decides adoption needs losers in the sample.
- ES and NQ are both WEAK directives at LOW tier, the case the skill's GATE_3 is written to
  refuse, so two of the three cases test the skill more than the model.
- The emission scorer and the deliverability gates downstream of the micro call were not
  replayed.
- The replay uses one-minute bars with the stop checked first; tick order inside a minute is not
  modelled.
- Sonnet ran through the CLI with its harness in context; production would call the API.

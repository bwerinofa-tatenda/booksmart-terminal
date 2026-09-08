# Plan: O4 re-emission split (record and do not send)

Revision 1. Planner: `fable-planner` at `xhigh`. Brief: `tasks/o4-reemission-split-brief.md`.
HEAD read by this leg: `93154d03` (2026-09-08 00:02Z).

```
STATUS: in progress
LAST UPDATED: Working notes complete (probe 2 and code findings batch 3 appended: HEAD moved to
              4d8aec9b with zero source-path diff, EXPLAIN 2.99 ms, the three lag bands, the shadow
              and episode paths, the WS buffer, the test harnesses, the golden-fixture precedent)
TOOLS: PowerShell works (side-effect probe landed and read back). Bash accepts calls but its stdout
       is not trustworthy this session (prior leg: side-effect file landed, `wc -l` returned empty).
       All computation via PowerShell; files via Read; search via Grep.
DONE: nothing committed by this leg (leg does not commit)
NEXT: write the Goal, Premises, Decisions, Steps and Risks sections, in that order, updating this
      block after each lands
DECIDED: nothing locked in the file yet (candidate decisions are in Working notes, marked as such)
OPEN: everything in the brief's five questions plus the classification definition
```

## Working notes

Established this run at `93154d03`, each with its anchor. Not decisions.

- **Emission block, `generate_signal`** (`src/booksmart/ai/orchestrator.py`): same-direction cooldown
  suppression at `:1716-1742` records `OUTCOME_EMITTED` with `suppressed_duplicate=True`, logs, and
  `return None` BEFORE the dict write, so that existing suppression is the WRONG shape for this rule
  (it skips `_active_signals`). Reversal label + `_invalidate_opposing_active_signals` `:1747-1756`.
  `_init_placement_path` call `:1761-1763` (placement plan's region). **`self._active_signals[signal["id"]] = signal` at `:1765`.** `SignalGenerated` publish `:1768-1776`. Attempt recorded
  `OUTCOME_EMITTED`, `suppressed_duplicate=False` at `:1790-1808`. `_last_directional_emission` set
  `:1809-1813`. `return signal` `:1814`.
- **Mech gates** `_build_mech_candidate` `:3478-3593`: `MECH_BIAS_INVALID` `:3536-3545` (reads
  `bias_status.status`, logs `fired_trigger`), `MECH_WAIT` `:3548-3550`, `MECH_POSITION_OPEN`
  `:3555-3568` via `_select_active_position(instrument)`. `_select_active_position` `:1137-1156`
  filters `status == "ACTIVE"`, instrument, `signal_type in (LONG, SHORT)`, `_has_unhit_target`;
  reads nothing about delivery. Confirmed as the brief says.
- **Live loop** `main.py`: `generate_signal` `:5763-5770` with `macro_brief_override=(snapshot.brief_text,
  snapshot.parsed_brief)`, `brief_producer=snapshot.producer`; `signal["specialist_bias_generated_at"] = snapshot.generated_at.isoformat()` `:5802`; `_save_signal(signal)` `:5804`;
  `_low_tier_broadcast_suppressed` branch `:5818-5826` with `await bot.broadcast_signal(signal)` in
  the `else` at `:5826`. `_low_tier_broadcast_suppressed` def `:805-819` (reversal exempt).
- **Second topology** `main.py:3459-3463`: `EpisodeEmissionService(deliver=fan_out(("telegram",
  bot.broadcast_signal), ("ws", _ws_deliver)))`, driven by `EpisodeArmed` (comment `:3435`). To
  verify it cannot carry a mech constructed signal.
- **Staging path** `main.py:942-961`: `orchestrator.generate_signal(instrument)` then
  `broadcast_signal_staging`. Caller and activation to verify.
- **SQL definition** (`scripts/sql/signal_directive_lag.sql`): over `booksmart_data.staging_mech_directives`
  with `generated_at >= '2026-08-01'`, per instrument ordered by `generated_at`, a run breaks where
  `bias IS DISTINCT FROM prev_bias` (so the instrument's first row and every NEUTRAL transition are
  flips); a signal attaches to the most recent directive row with `generated_at <= signal.generated_at`;
  `mins_since_flip = ROUND(EXTRACT(EPOCH FROM signal.generated_at - run_start)/60, 1)`. The rule's
  predicate in `scripts/reemission_split.py:462-464, 478-480` is `mins_since_flip <= 10.0`
  (`FIRST_LOOP_MINUTES`). The SPLIT's predicate (`is_repeat`, `:165-190`) is a same-side signal in the
  strictly previous 60 minutes and is NOT the rule's predicate; the report §7 shows they agree on 168
  of 175 (70 first-loop rows, all cluster heads; 7 heads at a later loop; 0 repeats at the first loop).
  The counterfactual row "suppress the first loop after a flip" (70 suppressed, 105 sent, +7) is the
  rule's predicate. So the deployed rule must implement `mins_since_flip <= 10.0`, not "cluster head".
- **Attempt outcomes** `signals/attempts.py:37-49`: `EMITTED`, `NO_SIGNAL`, `VETOED`, `PIPELINE_ERROR`,
  `GATED`, `SKIPPED`. The cooldown precedent keeps `EMITTED` and flags `suppressed_duplicate`.
- **`staging_mech_directives`** is read in `websocket/history_api.py:776`, `signals/repository.py:635`
  (writer?), `:1161` (diff aggregate), model `core/booksmart_data_models.py:300`.
- **Placement plan** (`tasks/placement-path-parse-plan.md`, complete, rev 1 at `55619e94`): edits
  `_init_placement_path` body at `:4078-4081` only, plus two docstrings; it does NOT touch
  `:1761-1765`. Its tests live in `tests/ai/test_mech_candidate.py` and
  `tests/signals/test_construction_wiring.py`, and it extends the `_orchestrator` helper in the first.
- **Phase 0 hits**: `tasks/signal-options-2026-09-06.md:72,199,236,255,356` (O4 item; mentions
  `rehydrate_active_signals` and migration `0045`, and a 24-hour `load_active_signals` bound);
  `tasks/signal-council-2026-09-05.md:15,94,106,165`; `tasks/brief-directive-diagnosis-2026-09-04.md:332`.
  No prior *predicted/expected* claim about the suppression mechanism found yet in those hits.

### Live-table probes, 2026-09-08 (PowerShell, `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A`, counts only)

Population: `booksmart_data.signals` where `payload->>'ai_provider'='mech'` and `payload ? 'entry_price'`
(the O4 population, 175 rows).

- `mech_rows` 175; `mech_reversal` (rows carrying `reversal_against_position`) **0**; `mech_with_sbga`
  (rows carrying `specialist_bias_generated_at`) 175.
- `sbga_matches_a_directive_row` **0**: the snapshot's `generated_at` never equals any
  `staging_mech_directives.generated_at`. **But `cycle_id_matches_a_directive_row` 175 and
  `cycle_row_is_latest_at_or_before_signal` 175**: the row whose `cycle_id` equals the payload's
  `specialist_cycle_id` IS the row the SQL attaches the signal to, on all 175. The directive row's
  `generated_at` runs 0.003 s to 17.67 s EARLIER than the snapshot's (`directive_minus_sbga_seconds`
  min/med/max -17.67 / -0.012 / -0.003), so the in-process snapshot cannot supply the row timestamp
  the SQL's `run_start` is computed from; the rows themselves must be read.
- `signals.generated_at` (set by `save_signal` at save time, `repository.py:61`) minus
  `payload->>'timestamp'` (set inside `generate_signal`): 171 of 175 under 1 s; the four others are
  2.45, 2.45, 4.85 and **25.45 s** (`gaps_over_1s`).
- `directive_rows_total` 2,439; since 08-14: 1,241 with 0 null instruments, bias LONG 46 / NEUTRAL 1,131
  / SHORT 64; `directive_dup_instr_ts` 0 (no two rows share instrument and timestamp);
  `directive_pairs_within_10min_same_instr` 61, all 61 same-bias (`pairs_within_10min_same_bias` 61).
  Only index: the primary key. `directive_created_minus_generated_max_s` 0.0 (`created_at` equals
  `generated_at` on every row since 08-14).
- First-loop count under three readings of the signal timestamp, same flip definition:
  `ROUND(.../60,1) <= 10.0` on `signals.generated_at` **70**; `seconds < 603` on `signals.generated_at`
  **70**; `seconds < 603` on `payload->>'timestamp'` **70**. So the rounding is equivalent to a strict
  603-second bound and, on these rows, the save-time gap moved no classification.
- **The first-loop distribution sits on the threshold.** Seconds since flip for the rows in [590, 620]:
  63 rows, almost all 598.1 to 600.7, one at 602.7, none in [603, 620]. The mode is about 3 s under the
  SQL's bound. A first-loop row whose save gap exceeds roughly 3 s therefore crosses the bound between
  the in-process reading and the SQL's reading. This is the divergence to name (see Decisions).
- Container env (names and boolean values only): all three product containers carry
  `AI_BROADCAST_LOW_SIGNALS=true`, `AI_MECH_CANDIDATE_ENABLED=true`, `AI_BRIEF_MODE=mech`; no
  `AI_REVERSAL_*`, `AI_SHADOW*` or `AI_SIGNAL_INTERVAL_SECONDS` name is set (pattern-matched; the
  shadow name is re-checked below with the exact name).
- `sqlite3.sqlite_version` 3.49.1 on the host (window functions available in the in-memory fixture).

### Code findings, batch 2

- `core/types.py:823-840`: `SignalGenerated(signal_id, instrument, signal_type, timestamp, full_signal)`;
  `SignalUpdated(signal_id, update_type, timestamp, target_index, instrument, signal_type, confidence)`
  with `confidence` added "for LOW-broadcast gating". A `delivery_suppressed: bool = False` field on
  each is the same shape.
- `websocket/server.py:110-142` `EVENT_TYPES` includes both signal events; `:462` subscribes each to
  `self._on_event` (`:1059`).
- `SignalUpdated` publish sites: `orchestrator.py:1221-1229` (REVERSED, inside
  `_invalidate_opposing_active_signals`), `:3989-3997` (STOP_HIT), `:4018-4027` (TARGET_HIT); each
  reads the tracked dict. Subscribers: `main.py:1660` `_persist_signal_event` (writes
  `signal_events`, which `scripts/score_week_signals.py:84` reads) and `main.py:5106`
  `on_signal_update` (Telegram, gated by `_signal_update_broadcast_suppressed` `:822-832`).
- `rehydrate_active_signals` `:4153-4204`: reloads ACTIVE payloads from the last 24 h and writes them
  into `_active_signals` `:4194` verbatim, so a payload key survives a restart.
- `_record_attempt_safely` `:2007-2081`: takes `outcome`, `signal`, `suppressed_duplicate`,
  `decision_json`; the row's `signal_id` is the signal code (`:2034`).
- `OUTCOME_EMITTED` consumers in `src`: the two orchestrator sites (`:1719` cooldown, `:1792` emit) and
  `telegram/formatters.py:1599` `outcome_order` for `/signal_stats`. The cooldown site records
  `EMITTED` for a signal that is neither saved nor sent, so `EMITTED` already means "the orchestrator
  produced a directional signal".
- `scripts/score_week_signals.py:75,84` reads `booksmart_data.signals` and `booksmart_data.signal_events`;
  it does not read `signal_attempts`.
- `_maybe_build_active_position` `:1102-1120` returns `("", None)` unless `_reversal_surfacing_enabled`;
  constructor default `reversal_surfacing_enabled=False` (`:422`), threaded from
  `ai_config.reversal_surfacing_enabled` at the live site `main.py:3194`; env name absent from the
  containers (above), so REVERSED is unreachable in production today (0 of 175 rows labelled).
- Orchestrator construction sites in `main.py`: live `:3160-3199` (carries `mech_candidate_enabled`,
  `reversal_surfacing_enabled`), shadow staging `:3224-3250` (`repo_binding=staging_binding`),
  specialist `:3306-3349` (directive producer; never delivers).
- `AIConfig` (`config.py:216-231`): `broadcast_low_signals` at `:221`, `signal_shadow_enabled: bool =
  False  # env: AI_SIGNAL_SHADOW_ENABLED` at `:228`. Flags are `# env: AI_*` fields on the class.
- `telegram/bot.py:583-610`: `broadcast_signal` -> `_send_to_topic(self.signals_thread_id, ...)`;
  `broadcast_signal_staging` returns early when `signals_staging_thread_id` is unset (`:595-597`);
  `broadcast_signal_update` -> the signals thread.
- `save_staging_mech_directive` is `signals/repository.py:924`, row built at `:965`. Snapshot accessors:
  `get_live_specialist_bias` `orchestrator.py:662`, `install_live_specialist_bias` `:665`, installed
  from `main.py:3976`.
- Tests that touch the live loop or `broadcast_signal`: `tests/test_specialist_live_runtime.py`,
  `tests/test_signal_shadow_loop.py`, `tests/test_telegram_bot.py`, `tests/ai/test_llm_slot_budget.py`,
  `tests/ai/test_armed_setup.py`.

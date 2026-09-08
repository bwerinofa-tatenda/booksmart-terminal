# Plan: O4 re-emission split (record and do not send)

Revision 1. Planner: `fable-planner` at `xhigh`. Brief: `tasks/o4-reemission-split-brief.md`.
HEAD read by the reconnaissance legs: `93154d03` then `4d8aec9b`. HEAD read by this leg (the third,
resumed 2026-09-08): **`65ddaeca`**, `git status` clean for this file. HEAD at close of this leg:
`9ab01043`; the four commits between (`da7c620c`, `eb68dad6`, `5453f67d`, `9ab01043`) touch none of
the anchored source, script or test paths (`git log 65ddaeca..9ab01043 -- <anchored paths>` empty,
and the unfiltered log lists the four), so every `file:line` here still resolves at `9ab01043`.

```
STATUS: complete
LAST UPDATED: `## 4. Steps` (13 steps, prefactor/red/green/mutation/record/deploy/re-check) and
              `## 5. Risks and escalation` written; all five sections now exist above Working notes.
TOOLS: PowerShell works (side-effect probe `psprobe.txt` landed and read back, 2026-09-08). Bash
       accepts calls but its stdout is not trustworthy this session (prior leg: side-effect file
       landed, `wc -l` returned empty). All computation via PowerShell; files via Read; search via
       Grep. DB probes: `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql
       -U booksmart -d booksmart -A -X` fed from a scratchpad .sql file over stdin.
DONE: nothing committed by any leg (legs do not commit; the orchestrating session commits)
NEXT: orchestrating session reads the plan, verifies the load-bearing rows at the line, commits it
      verbatim, then decides on a plan reviewer (the brief leaves that open because O4-7 and O4-8
      change what the trader receives). Implementation waits on D517's GATE and runs at `xhigh`
      (see §5).
DECIDED: O4-1 site is the live loop's delivery leg after `generate_signal` returns (cooldown shape
         rejected, guarded by T1 and T5); O4-2 predicate `seconds < 603.0`; O4-3 rule reads
         `signal["timestamp"]`, SQL moves to the same field, residual divergence accepted; O4-4 read
         is `directive_run_start` in `signals/repository.py`, unbounded, fail-open to `unknown`;
         O4-5 three payload keys, mech only; O4-6 persisted, `OUTCOME_EMITTED` unchanged, bus
         unchanged, pool shows marked row; O4-7 lifecycle pings withheld (operator may overrule);
         O4-8 trader told nothing (operator decision, three options); O4-9 flag
         `AI_SUPPRESS_FIRST_LOOP_DELIVERY` default True; O4-10 SQL and script gain rule columns;
         O4-11 other paths closed; O4-12 no collision with the placement plan; O4-13 prefactor,
         T0-T6, M1-M12
OPEN: two operator rulings, both with a recommendation built by default: O4-7 (withhold lifecycle
      pings for a withheld signal) and O4-8 (tell the trader nothing; options a/b/c listed, no copy
      written). Nothing else undecided.
```

## 1. Goal and success criteria

Implement D517: a mech signal emitted on the first signal-loop after its directive flips is
**recorded and not sent**. "Recorded" means everything that happens to a sent signal except the
Telegram delivery: it is tracked in `_active_signals`, persisted to `booksmart_data.signals`,
published to the event bus, and its lifecycle is scored. "Not sent" means the trader's Telegram
signals thread receives neither the signal nor its lifecycle pings.

Done and verified is the conjunction of:

1. `PYTHONPATH=src python -m pytest tests -q` green and `python -m ruff check --no-cache src
   scripts tests` clean, on a tree containing the tests named in §4 with their red commits in
   history ahead of the green ones.
2. Every mutant in §3.13 applied, killed by the named test, and reverted; the `_active_signals`
   mutant (M1) killed through the `MECH_POSITION_OPEN` seam, not through a private read.
3. The modified `scripts/sql/signal_directive_lag.sql` run against the live table reproduces the
   adoption's classification on the existing rows: **71** first-loop rows of the 176 in the
   population at `65ddaeca` (the previous report's 70 plus the one row that landed since), with
   `run_start` unchanged on every row.
4. After deploy, the first suppressed emission shows as a `signals` row whose payload carries
   `reemission_class="first"` and `reemission_suppressed=true`, with no message in the signals
   thread and a `signal_events` row when its first level is hit.
5. The first weekly signal review after deploy runs the same split on the rows the rule produced and
   reports zero rows where the rule's stored class disagrees with the SQL's.

## 2. Premises

Every row: one claim, one label. **measured** = a command run this task with its output;
**mechanism** = a `file:line` opened by this leg unless marked "leg 2", in which case the previous
leg of this same task opened it on 2026-09-08 and recorded it under Working notes. HEAD `65ddaeca`
for every code anchor. DB probes ran over the live `booksmart` database on 2026-09-08.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | `generate_signal` writes `self._active_signals[signal["id"]] = signal` at `orchestrator.py:1765`, publishes `SignalGenerated` at `:1768-1776`, records the attempt `OUTCOME_EMITTED`, `suppressed_duplicate=False` at `:1790-1808`, and `return signal` is `:1814` | mechanism | `orchestrator.py:1765,1768-1776,1790-1808,1814` | 2026-09-08 |
| P2 | A caller that receives the returned signal cannot skip the `:1765` insert, because the insert precedes the return in the same function | mechanism | inference from P1: `:1765` executes before `:1814` on every path that returns a signal | 2026-09-08 |
| P3 | The same-direction cooldown at `orchestrator.py:1716-1742` records `OUTCOME_EMITTED` with `suppressed_duplicate=True` and `return None` at `:1742`, BEFORE `:1765` | mechanism | `orchestrator.py:1716-1742` | 2026-09-08 |
| P4 | `signal["timestamp"] = datetime.now(timezone.utc).isoformat()` is set at `orchestrator.py:1705`, before the cooldown check | mechanism | `orchestrator.py:1705` | 2026-09-08 |
| P5 | `signal["ai_provider"] = micro_result.provider` at `orchestrator.py:1694` | mechanism | `orchestrator.py:1694` | 2026-09-08 |
| P6 | The live loop calls `generate_signal` at `main.py:5763-5770`, stamps `specialist_*` keys at `:5798-5802`, saves at `:5804`, and branches on `_low_tier_broadcast_suppressed` at `:5818-5826` with `await bot.broadcast_signal(signal)` in the `else` | mechanism | `main.py:5763-5770,5798-5826` | 2026-09-08 |
| P7 | `_save_signal` is `save_signal` imported at `main.py:5669`; `save_signal` sets `generated_at=datetime.now(timezone.utc)` at save time (`repository.py:61`) and returns only the row id (`:67`) | mechanism | `main.py:5669`; `repository.py:41-67` | 2026-09-08 |
| P8 | `bot.broadcast_signal(` has exactly one call site in `src`, `main.py:5826`; the only other reference is the bound method passed to `fan_out` at `main.py:3461` | measured | `Grep broadcast_signal\(` over `src`: `main.py:5826`, `telegram/bot.py:583` (the def) | 2026-09-08 |
| P9 | The episode emission payload carries neither `ai_provider` nor `entry_price` | measured | `Grep ai_provider\|entry_price` over `signals/episode_emission.py`: zero hits (hits only for `save_signal :23,:296`, `deliver :230`, `signal_type :97`) | 2026-09-08 |
| P10 | The O4 population is `payload->>'ai_provider' = 'mech' AND payload ? 'entry_price'` | mechanism | `scripts/sql/signal_directive_lag.sql:33` | 2026-09-08 |
| P11 | Episode emissions are outside the measured population, so the rule does not apply to them | mechanism | inference from P9 and P10 | 2026-09-08 |
| P12 | The shadow orchestrator is constructed only under `if ai_config.signal_shadow_enabled:` (`main.py:3208`) and `AI_SIGNAL_SHADOW_ENABLED=false` is set in all three product containers | measured | `Grep` `main.py:3208`; `docker inspect` env filtered on `AI_SIGNAL_SHADOW*`: `AI_SIGNAL_SHADOW_ENABLED=false` on `booksmart-booksmart-1`, `-es-1`, `-nq-1` | 2026-09-08 |
| P13 | No profile whitelists a staging signals thread | measured | `Grep signals_staging\|signals:` over `config/profiles`: only `signals: 14/4/10` | 2026-09-08 |
| P14 | `broadcast_signal_staging` returns early when `signals_staging_thread_id` is unset | mechanism (leg 2) | `telegram/bot.py:595-597` | 2026-09-08 |
| P15 | `websocket/server.py:_on_event` serializes the event at publish time (`serialize(event)` `:1066`, `json.dumps` `:1067`) before buffering `:1071` | mechanism | `server.py:1059-1087` | 2026-09-08 |
| P16 | The frontend consumes no `SignalGenerated` frame; its only signal event is `SIGNAL_UPDATED` | measured | `Grep signal_generated\|SignalGenerated\|signal_updated\|SignalUpdated` over `frontend/src`: hits only `types/events.ts:263,565`, `features/intel/useSignalEvents.ts:80`, mock fixtures | 2026-09-08 |
| P17 | The dashboard's signal pool is served by `list_signals` (`server.py:1473-1474` -> `repository.py:308-336`), which returns every `SignalModel` row for the session prefix and product with no status or payload filter | mechanism | `server.py:1473-1474`; `repository.py:308-336` | 2026-09-08 |
| P18 | `on_signal_update` (`main.py:5040-5048`) withholds the Telegram ping only via `_signal_update_broadcast_suppressed(event, ai_config.broadcast_low_signals)` and otherwise calls `bot.broadcast_signal_update(event)` | mechanism | `main.py:5040-5048` | 2026-09-08 |
| P19 | `_signal_update_broadcast_suppressed` (`main.py:822-832`) exempts `REVERSED` and returns True only for `confidence == LOW` when `broadcast_low` is False | mechanism | `main.py:822-832` | 2026-09-08 |
| P20 | `_persist_signal_event` (`main.py:1597-1609`) writes a `signal_events` row for every `SignalUpdated` unless seeding or no batch writer; it reads nothing about delivery | mechanism | `main.py:1597-1609` | 2026-09-08 |
| P21 | The three `SignalUpdated` publish sites build the event from the tracked dict: REVERSED `orchestrator.py:1221-1229` (from `prior`), STOP_HIT `:3989-3997`, TARGET_HIT `:4018-4027`, each passing `confidence=<dict>.get("confidence")` | mechanism | `orchestrator.py:1221-1229,3989-3997,4018-4027` | 2026-09-08 |
| P22 | `SignalUpdated` (`core/types.py:833-840`) carries `confidence: str \| None = None  # ... for LOW-broadcast gating`, the precedent for a delivery field on the event | mechanism | `core/types.py:833-840` | 2026-09-08 |
| P23 | `serialize_signal_updated` emits exactly `eventType`, `signal_id`, `update_type`, `target_index` (`serializers.py:445-452`), so a new dataclass field is invisible on the wire | mechanism | `serializers.py:445-452` | 2026-09-08 |
| P24 | `_select_active_position` (`orchestrator.py:1137-1156`) filters `_active_signals` on `status == "ACTIVE"`, instrument, `signal_type in (LONG, SHORT)`, `_has_unhit_target`, and reads nothing about delivery | mechanism | `orchestrator.py:1146-1153` | 2026-09-08 |
| P25 | `get_active_signals` (`orchestrator.py:3933-3934`) is a public accessor returning the ACTIVE tracked dicts | mechanism | `orchestrator.py:3933-3934` | 2026-09-08 |
| P26 | `rehydrate_active_signals` writes each persisted ACTIVE payload into `_active_signals` verbatim (`orchestrator.py:4194`), so a payload key survives a restart | mechanism | `orchestrator.py:4186-4196` | 2026-09-08 |
| P27 | `_build_mech_candidate` returns a dict with `failed_gate == "MECH_POSITION_OPEN"` when `_active_signals` holds a live same-side position, and the harness for that is `tests/ai/test_mech_candidate.py:508-522` with `_orchestrator()` at `:65-80` | mechanism | `tests/ai/test_mech_candidate.py:65-80,508-522` | 2026-09-08 |
| P28 | A full mech `generate_signal` call runs in that harness as `o.generate_signal("GCZ6:COMEX", macro_brief_override=(parsed.raw, parsed), ctx_override=_ctx(), brief_producer="mech")` under the `_init_bd` fixture with `_llm_call_recorder` | mechanism | `tests/ai/test_mech_candidate.py:471-502` | 2026-09-08 |
| P29 | The proposed in-process definition of `run_start` reproduces the script's on every row of the population: `run_start_agree` 176 of 176 | measured | scratchpad `agree.sql` via psql: `rows_ 176, run_start_agree 176` | 2026-09-08 |
| P30 | First-loop count under `seconds < 603` is 71 on `payload->>'timestamp'` with the script's `run_start`, 71 with the proposed `run_start`, and 71 on `signals.generated_at`; rows whose class differs between the two timestamps: 0 | measured | same query: `first_script_pts 71, first_proposed_pts 71, first_script_saved 71, straddle_pts_vs_saved 0` | 2026-09-08 |
| P31 | 64 of 176 rows sit within [590, 620] s of their flip | measured | same query: `near_bound 64` | 2026-09-08 |
| P32 | The first-loop rows bunch at 598.1 to 600.7 s since flip, one at 602.7 s, none in [603, 620] (63 rows in [590, 620] on the 175-row population) | measured (leg 2) | leg 2 probe recorded under Working notes ("The first-loop distribution sits on the threshold") | 2026-09-08 |
| P33 | `signals.generated_at` minus `payload->>'timestamp'`: 171 of 175 under 1 s; the others 2.45, 2.45, 4.85, 25.45 s | measured (leg 2) | leg 2 probe `gaps_over_1s` under Working notes | 2026-09-08 |
| P34 | The directive row's `generated_at` runs 0.003 to 17.67 s EARLIER than the snapshot's `generated_at` on all 175 (min/med/max -17.67 / -0.012 / -0.003), and the snapshot's `generated_at` equals no directive row's | measured (leg 2) | leg 2 probes `directive_minus_sbga_seconds`, `sbga_matches_a_directive_row 0` | 2026-09-08 |
| P35 | The in-process snapshot therefore cannot supply `run_start`; the directive rows must be read | mechanism | inference from P34 and the script's definition (`signal_directive_lag.sql:26`, `run_start = MIN(generated_at)` of directive rows) | 2026-09-08 |
| P36 | `staging_mech_directives` rows since 2026-08-14: `GCZ6:COMEX` 417, `ESU6:CME` 414, `NQU6:CME` 416; earliest row in the table 2026-07-19 | measured | same `agree.sql`: `directive_instruments`, `earliest_directive` | 2026-09-08 |
| P37 | Of consecutive same-instrument directive pairs since 08-14, 61 are within 10 minutes, all same-bias; no two rows share instrument and timestamp; the only index is the primary key; `created_at == generated_at` on every row since 08-14 | measured (leg 2) | leg 2 probes `directive_pairs_within_10min_same_instr 61`, `directive_dup_instr_ts 0`, index list, `directive_created_minus_generated_max_s 0.0` | 2026-09-08 |
| P38 | The proposed read costs about 10 ms of execution plus 9 ms of planning as three sequential scans | measured | `EXPLAIN ANALYZE` of scratchpad `explain.sql`: three `Seq Scan on staging_mech_directives`, `Execution Time: 9.627 ms`, `Planning Time: 9.284 ms` | 2026-09-08 |
| P39 | The signal loop interval defaults to 600 s and no container overrides it | measured | `config.py:223` `signal_interval_seconds: int = 600`; `docker inspect` env filtered on `AI_SIGNAL_INTERVAL*`: no hit on any of the three containers | 2026-09-08 |
| P40 | The script's bound is `ROUND(seconds/60, 1) <= 10.0` (`signal_directive_lag.sql:40-41`, `reemission_split.py:462,479`), and on the population it selects the same rows as `seconds < 603` | measured | leg 2: `ROUND(...) <= 10.0` 70 and `seconds < 603` 70 on 175; this leg: 71 under `< 603` on 176 | 2026-09-08 |
| P41 | `save_staging_mech_directive` (`repository.py:924-979`) mints `now` at `:963` in Python before the INSERT and stores it as `created_at`; it takes no timestamp parameter | mechanism | `repository.py:924-979` | 2026-09-08 |
| P42 | `signal_attempts` rows persist `context_payload` (the gzipped input context), `suppressed_duplicate` and `decision_json`, not the signal payload | mechanism | `signals/attempts.py:143-218` (Grep with line content) | 2026-09-08 |
| P43 | `OUTCOME_EMITTED` is recorded by the cooldown site for a signal that is neither saved nor sent (P3), so `EMITTED` already means "the orchestrator produced a directional signal"; its consumers in `src` are the two orchestrator sites and `telegram/formatters.py:1599` | measured (leg 2) | leg 2 Grep recorded under Working notes | 2026-09-08 |
| P44 | `scripts/score_week_signals.py` reads `booksmart_data.signals` and `booksmart_data.signal_events` and not `signal_attempts` | mechanism (leg 2) | `score_week_signals.py:75,84` | 2026-09-08 |
| P45 | `AIConfig` flags are env-backed fields with no template key: `broadcast_low_signals: bool = False  # env: AI_BROADCAST_LOW_SIGNALS` at `config.py:221`; none of `broadcast_low_signals`, `signal_veto_enabled`, `signal_interval_seconds` appears under `config/templates` | measured | `config.py:216-231`; `Grep` over `config/templates`: zero hits | 2026-09-08 |
| P46 | `tests/test_config_golden_snapshot.py` renders `AIConfig()` into the snapshot (`:173`) and asserts the render byte-identical to `tests/fixtures/golden_config_gc.json` (`:238-249`); `docs/golden-config-provenance.md` carries "A new field" entries at `:53` and `:108` as the precedent for a field addition | mechanism | `test_config_golden_snapshot.py:173,238-249`; `docs/golden-config-provenance.md:53,108` (Grep content) | 2026-09-08 |
| P47 | `Dockerfile:15` is `COPY src/ src/`, so a change under `src/` reaches production only through an image rebuild | mechanism | `Dockerfile:11-27` (Grep `^COPY`) | 2026-09-08 |
| P48 | `bd_session` (`tests/conftest.py:79-98`) creates every `booksmart_data` table on in-memory SQLite, and `StagingMechDirectiveModel.__tablename__ = "staging_mech_directives"` is in that schema | mechanism | `tests/conftest.py:79-98`; `core/booksmart_data_models.py:286-300` | 2026-09-08 |
| P49 | `tests/` has no test naming `reemission_split` or `signal_directive_lag` | measured | `Grep` over `tests`: zero hits | 2026-09-08 |
| P50 | `tests/test_broadcast_gates.py` tests `_low_tier_broadcast_suppressed` and `_signal_update_broadcast_suppressed` directly with `SimpleNamespace` events | mechanism | `tests/test_broadcast_gates.py:1-35` | 2026-09-08 |
| P51 | `tests/test_specialist_live_runtime.py` pins the live loop's wiring by AST (`_live_loop_ast` `:726-741`, `_generate_signal_calls_in_main` `:360-369`) because "the live loop stands up a DB, NATS and a bot" (`:387`, `:750`) | mechanism | `tests/test_specialist_live_runtime.py:360-410,726-771` | 2026-09-08 |
| P52 | `tasks/placement-path-parse-plan.md` edits the `_init_placement_path` body at `orchestrator.py:4078-4081` plus two docstrings and does not touch `:1761-1765` | mechanism (leg 2) | leg 2 read of that plan, recorded under Working notes; the dispatcher instructed this leg to state the conclusion rather than re-check | 2026-09-08 |
| P53 | `tests/signals/test_emission_wiring.py:247` asserts through `orch.get_active_signals()`, the precedent for asserting tracking through the public accessor | mechanism | `tests/signals/test_emission_wiring.py:247` (Grep content) | 2026-09-08 |
| P54 | Reason for NOT adding an index or migration: a 10 ms sequential scan (P38) on a path that runs at most once per 600 s loop (P39) and produced 176 rows in seven weeks (P29) is not a cost that an index would change materially | mechanism | inference from P38, P39, P29 | 2026-09-08 |
| P55 | Reason for NOT carrying flip state in memory: the snapshot's timestamp is not the row's (P34), the state is lost on restart while the SQL's run continues across restarts (its definition reads only the table, `signal_directive_lag.sql:11-29`), and the producer writes no timestamp the consumer could read (P41) | mechanism | inference from P34, P41, `signal_directive_lag.sql:11-29` | 2026-09-08 |
| P56 | Reason for NOT bounding the read's window: same-bias rows more than any bound apart (weekends: the CME break leaves no rows) would make the window's first row a false flip, whereas the script sees the earlier row; the script's own window is `>= '2026-08-01'`, before every current run | mechanism | `signal_directive_lag.sql:17`; P36 (earliest row 07-19, so the script already drops rows and agrees with the unbounded read on 176 of 176, P29) | 2026-09-08 |
| P57 | Reason for NOT changing the dashboard: the frontend does not consume the live event (P16), the pool shows every persisted row already (P17), and how a "recorded, not sent" row should render is product text | mechanism | inference from P16, P17 | 2026-09-08 |
| P58 | Reason for NOT backfilling: the SQL classifies every row from the directive table (P10, `signal_directive_lag.sql:43-50`) and never from the new payload keys, so pre-deploy rows stay scorable without them | mechanism | `signal_directive_lag.sql:30-50` | 2026-09-08 |
| P59 | Reason for NOT running a shadow arm: both cohorts keep persisting with their outcomes (P20, P58), so the persisted marker is the shadow record; a second orchestrator would add a path P12 shows is dark by flag | mechanism | inference from P20, P58, P12 | 2026-09-08 |
| P60 | Reason for NOT adding a `signal_attempts` outcome: the attempt row is written inside `generate_signal` before the loop classifies (P1, P6), it does not carry the payload (P42), and the re-check reads `signals`/`signal_events` (P44) | mechanism | inference from P1, P6, P42, P44 | 2026-09-08 |

## 3. Decisions

Local identifiers `O4-n`. The `Dnnn` number for the implementation is allocated in
`docs/work-inventory.md` at the close step and nowhere else. O4-7 and O4-8 change what the trader
receives, so the recommendation is recorded here and the decision is the operator's; they go to
`tasks/operator-rulings.md` when ruled.

### O4-1. The suppression is a second predicate in the live loop's delivery leg, after `generate_signal` has returned

**Decision.** The rule runs in `main.py`, in the block that today spans `:5798-5826` (extracted by
the prefactor in §4 into `_persist_and_deliver_live_signal`), on the signal `generate_signal`
returned. `generate_signal` is not edited for the rule.

**Why that line cannot skip the dict write.** The `_active_signals` insert is `orchestrator.py:1765`
and `return signal` is `:1814` (P1). Any signal the loop holds has already been inserted, published
and recorded as an attempt (P2). The loop can only decide what to do with it, and the delivery leg
is the only thing left to withhold (P6).

**The existing cooldown at `:1716-1742` is the wrong shape and must not be copied** (P3). It runs
before `:1765` and returns `None`, so a signal it suppresses is never tracked, never persisted and
never published. That is correct for a duplicate that should not exist, and it is exactly the
failure the brief names for this rule: the suppressed head disappears from `_select_active_position`
(P24), `MECH_POSITION_OPEN` stops firing for the cluster behind it, and 273 candidates that have no
geometry become reachable. Anyone who reaches for the cooldown as the template produces the
skip-insert mutant M1.

**The guard that catches a copy of it.** Two tests in §3.13: T1 exercises the seam the constraint
protects, by running a real mech `generate_signal` under the harness at P28 with a directive row
300 s old, running the delivery function, asserting the broadcast recorder is empty, and then asking
`_build_mech_candidate` for the next slot and asserting `failed_gate == "MECH_POSITION_OPEN"` (P27).
A suppression implemented before `:1765` fails the last assert. T5 is a source-level tripwire that
`orchestrator.py` names neither `reemission` nor `directive_run_start`, so the rule cannot migrate
into `generate_signal` without a test edit that a reviewer sees.

**Rejected.** A predicate inside `generate_signal` between `:1765` and `:1768` returning the signal
with a flag: it would work, but it puts the rule where the cooldown lives, one refactor away from the
`return None` shape, and it moves a delivery decision into the producer. A new `SignalGenerated`
field consumed by a Telegram subscriber: the loop already awaits `bot.broadcast_signal` directly
(P6, P8), and routing through the bus adds a second delivery topology for one predicate.

### O4-2. The predicate is `seconds_since_flip < 603.0`, the strict form of the measured `mins_since_flip <= 10.0`

**Decision.** `first` when `(signal_ts - run_start).total_seconds() < 603.0`; `repeat` otherwise;
`unknown` when `run_start` is `None`. `603.0` is the strict bound of `ROUND(seconds/60, 1) <= 10.0`
(P40) and is the constant `FIRST_LOOP_SECONDS` in the new `booksmart/signals/reemission.py`, with
one comment line citing D517.

**Rejected: the 60-minute same-side `is_repeat` window** from the cooldown site (`:1716-1742`).
That predicate is true for a same-direction emission within an hour of the last one, on a directive
that has not flipped; those are the repeats, the cohort with the 55.2% rate. Using it deletes the
better half, which is the inversion D517 already rejected for the dedup widening.

**Rejected: identity with the directive that fired the snapshot** ("the cycle whose directive just
changed"). Directive rows are sparser than the 600-s loop: only 61 of the 1,241 consecutive
same-instrument pairs since 08-14 are within 10 minutes and all of those are same-bias (P37), so
most runs hold one directive row for many loops. A cycle-identity predicate would suppress every
loop under the flip's snapshot until a new row landed, which is a different and unmeasured rule.

**Rejected: `bias_status.fired_trigger` or the bias tracker.** Neither carries the flip time, and
the SQL's flip is `bias IS DISTINCT FROM prev_bias` over persisted rows, which is a property of the
table (P35). Anything derived from a different source is a different definition.

### O4-3. The rule reads `signal["timestamp"]`, the SQL moves to the same field, and the residual divergence is accepted

**Which timestamp and why.** The in-process rule reads `signal["timestamp"]` (P4), minted at
`:1705` before the cooldown and before the loop's `save_signal`, because it is the only stamp the
loop holds before delivery. `signals.generated_at` does not exist until `save_signal` mints it (P7),
and the suppression decision has to precede the save so the marker lands in the persisted payload
(O4-5).

**The SQL changes to match.** `scripts/sql/signal_directive_lag.sql` attaches the directive with
`m.generated_at <= (s.payload->>'timestamp')::timestamptz` and measures the lag from the same value,
in place of `s.generated_at` at `:46` and `:40`. On the population this changes nothing: 71 first-loop
rows under both fields and 0 straddlers (P30).

**The arithmetic that says the change is needed rather than cosmetic.** Had the SQL stayed on
`signals.generated_at`, a row diverges when the save gap crosses the bound. 64 of 176 rows sit within
[590, 620] s (P31), the first-loop mode is 598.1 to 600.7 s with one at 602.7 s (P32), so the margin
to 603 s is about 2.3 to 4.9 s, and 4 of 175 save gaps exceed 2.3 s (P33). Expected straddlers per
176 signals: about 64 x 4/175 = 1.5 at the wide margin, 64 x 2/175 = 0.7 at the modal margin. That is
one disagreement every three to five weeks, small but not zero, and cheap to remove by reading the
same field on both sides.

**The residual after the change, and the verdict.** Both sides now read the same signal stamp and
the same directive rows with the same `<=` attach, so the only remaining divergence is the write
race: a directive row whose `generated_at` is earlier than the signal stamp but whose INSERT has not
committed when the rule reads (P41 mints `now` in Python before the flush). The window is the INSERT
latency, milliseconds, against roughly seventeen directive writes per instrument per day (P36 over
25 days), so the probability per emission is of order 1e-6. **Verdict: acceptable, not a blocker.**
The divergence that mattered was the timestamp one, and it is closed by construction rather than
tolerated.

**What the weekly re-check does with a straddler.** The SQL gains `rule_class` and
`rule_suppressed` columns read from the payload (O4-10). A row where `rule_class` is set and differs
from the SQL's class is a disagreement; the script prints the count and the row ids under a
"rule agreement" heading. Expected 0. A non-zero count is a finding for the review, not an automatic
change to either definition.

### O4-4. `run_start` is read from `staging_mech_directives` by a new repository function, unbounded, failing open to `unknown`

**Decision.** `booksmart.signals.repository.directive_run_start(instrument: str, at: datetime) ->
datetime | None`:

1. latest row for `instrument` with `generated_at <= at` (bias `b`, time `t`); `None` if none;
2. latest row for `instrument` with `generated_at <= t` and `bias IS DISTINCT FROM b` (time `t0`);
3. `MIN(generated_at)` over `instrument` rows with `generated_at > t0 AND generated_at <= at`
   (all rows `<= at` when no `t0`).

Three ORM selects on one `get_bd_session()`, using `is_distinct_from` so NULL bias transitions count
as flips the way the SQL's `IS DISTINCT FROM` does. This definition agrees with the script on 176 of
176 rows (P29).

**Cost.** About 10 ms execution plus 9 ms planning as three sequential scans (P38), once per
emission on a loop that runs every 600 s (P39) and has produced 176 emissions in seven weeks (P29).
No index and no migration (P54).

**Failure mode.** Any exception from the read, `bd_ready()` false, or `None` from the function
gives class `unknown` and the signal is delivered, with a `logger.warning` carrying the instrument
and the exception. Fail-open, because a DB outage at emission time is a state the rule was never
measured in and withholding everything under it would be the larger deviation from the measured
system. The re-check counts `unknown` rows (O4-10).

**Rejected: producer-side in-memory flip state** (a `run_started_at` held by the directive
producer or on the snapshot). Restart loses it while the SQL's run continues across restarts; the
snapshot's stamp is 0.003 to 17.67 s later than the row's (P34) so a second stamp would have to be
threaded from `save_staging_mech_directive`, which today mints its own time and returns no
timestamp (P41); and boot would need a rehydration read anyway, which is this function (P55).

**Rejected: a bounded window** (for example, rows in the last 7 days). A same-bias run whose
previous row is older than the bound reads as a flip at the window edge while the SQL sees the
earlier row; weekends already produce multi-day same-bias gaps (P56).

**Rejected: an index on `(instrument, generated_at)`.** A migration for a 10-ms scan on a 600-s
path (P54); if the table grows to where the scan matters, that is a separate decision with its own
measurement.

### O4-5. The signal carries three payload keys, stamped before `save_signal`, only for mech signals

**Decision.** Before `_save_signal`, when `signal.get("ai_provider") == "mech"` (P5, P10):

- `signal["reemission_class"]` in `{"first", "repeat", "unknown"}`;
- `signal["reemission_seconds_since_flip"]`: float, or `None` for `unknown`;
- `signal["reemission_suppressed"] = True` only when the flag is on and the class is `first`; the
  key is absent otherwise (the same presence shape as `reversal_against_position`).

The keys land in the persisted payload (P7 stores the dict), survive rehydration (P26), and are
therefore readable by the SQL (O4-10), by the lifecycle sites (O4-7), and by the dashboard pool
(P17). Non-mech signals get no keys and are delivered as today.

**Rejected: a column on `signals`.** A migration for three keys the payload already carries
verbatim; every consumer of this rule reads the payload.

### O4-6. A suppressed signal is persisted, keeps `OUTCOME_EMITTED`, stays on the event bus, and appears in the dashboard pool marked

Each is a separate call.

- **Persisted: yes, unconditionally.** The re-check scores `signals` and `signal_events` (P44), the
  marker lives in the payload (O4-5), and rehydration needs the row (P26). Not persisting would
  make the suppressed cohort unscorable, which is the same failure as skipping the insert one layer
  down.
- **`signal_attempts` outcome: unchanged, `OUTCOME_EMITTED` with `suppressed_duplicate=False`.**
  The attempt row is written inside `generate_signal` before the loop classifies (P1, P6), so
  changing it would mean a second write from the loop to a row that does not carry the payload (P42)
  and that the re-check does not read (P44). `EMITTED` is not a lie under the existing vocabulary:
  the cooldown already records `EMITTED` for a signal that is neither saved nor sent (P43), so the
  constant means "the orchestrator produced a directional signal" and delivery was never its
  subject. Rejected: a new `OUTCOME_RECORDED_NOT_SENT` constant (a new consumer contract for the
  three `OUTCOME_EMITTED` readers with no reader that needs it, P60), and `suppressed_duplicate=True`
  (it would fold this cohort into the cooldown's, which is the one cohort it must stay distinct
  from).
- **Event bus and WebSocket: unchanged.** `SignalGenerated` is published at `:1768-1776` before the
  loop runs (P1), serialized at publish (P15), and consumed by no frontend code (P16). The persisted
  row reaches the dashboard through `list_signals` like every other row (P17), with
  `reemission_suppressed` in its payload. Whether the dashboard renders such a row differently is
  product text and is the operator's (P57); nothing in this plan changes the frontend.
- **`signal_events`: unchanged.** Lifecycle rows are written for every `SignalUpdated` (P20), so the
  suppressed signal's stop and target hits are scored exactly like a delivered one's.

### O4-7. Lifecycle pings for a suppressed signal are withheld from Telegram, and the operator may overrule

**Recommendation, recorded as mine.** A trader who never received the signal should not receive
"target 1 hit" for it. `SignalUpdated` (P22) gains `delivery_suppressed: bool = False`; the three
publish sites (P21) populate it from `<dict>.get("reemission_suppressed", False)`;
`_signal_update_broadcast_suppressed` (P19) returns True first when `event.delivery_suppressed` is
set, REVERSED included, since a reversal notice for an unseen signal is as confusing as its target
ping. The wire is unchanged (P23) and `signal_events` is unchanged (P20), so scoring is unaffected.

**Why this is the operator's call.** It changes what the trader receives, in the direction of
fewer messages. The alternative, which needs no code, is to leave the pings flowing, in which case
the trader sees lifecycle notices for a signal they never got. The implementer builds the
recommendation unless the operator rules otherwise before the green step for it (§4 step 7);
the ruling goes to `tasks/operator-rulings.md`.

### O4-8. The trader is told nothing on the signals thread; the alternatives are surfaced for the operator

**Recommendation, recorded as mine.** Nothing is sent. The rule deletes a negative-edge cohort
(D517); a "we withheld one" notice invites the trader to act on what was withheld, which is the
cohort's 32.5% race, and it doubles message volume on the thread for no decision the trader can
take. The implementer writes a `logger.info` line naming the signal id, instrument, class and
seconds since flip, and nothing user-facing.

**For the operator, three options, no copy written here:** (a) nothing, as recommended; (b) a
one-line note in the shared monitoring topic, which reaches the operator and not the trader; (c) a
note in the signals thread. If (b) or (c) is chosen it is a follow-on change with its own wording
from the operator; this plan builds (a).

### O4-9. Ships behind `AIConfig.suppress_first_loop_delivery`, default `True`, env `AI_SUPPRESS_FIRST_LOOP_DELIVERY`

**Decision.** A new field next to `broadcast_low_signals` (P45):
`suppress_first_loop_delivery: bool = True  # env: AI_SUPPRESS_FIRST_LOOP_DELIVERY`, threaded into
the delivery function the way `broadcast_low_signals` is (P6). Default on, so the deploy activates
the rule with `.env.prod` untouched and no staged-deploy edit to reason about (AGENTS.md, D305).

**What it takes effect on.** The code ships by rebuild (`Dockerfile:15`, P47) through
`scripts/deploy.ps1`, so the rule is live when the three product containers are recreated on the new
image. The flag is read at container create, like every `env_file` value.

**What turns it off in a hurry.** Set `AI_SUPPRESS_FIRST_LOOP_DELIVERY=false` in `.env.prod` by a
targeted `sed -i` on that one key or by the operator (never through the file tools), run the D340
discriminator so no other staged edit fires unnoticed, then `docker compose --env-file .env.prod -p
booksmart up -d booksmart booksmart-es booksmart-nq`. The suppressed cohort's persisted markers
remain, so the re-check can still split the rows written while it was on. Off means the signal is
classified and marked (`reemission_class` still written) but delivered; that keeps the classification
running so the SQL's agreement check has rows even during a rollback.

**Golden snapshot.** `tests/test_config_golden_snapshot.py` renders `AIConfig()` and compares
byte-for-byte (P46), so the fixture gains the key with value `true` and
`docs/golden-config-provenance.md` gets a "A new field" entry in the precedent's shape (P46). The
fixture is write-once: the implementer adds the one key by hand and does not regenerate it.

**Rejected: a template key under `config/templates`.** `AIConfig` has no template-backed field
(P45), and `config/` is a live bind mount, which would make a rollback take effect on the next
process start of whichever container restarts first, a half-state with no discriminator. **Rejected:
no flag.** Rollback would be a rebuild. **Rejected: default `False`.** Activating would then need
an `.env.prod` write and a recreate, which is the staged-deploy trap for no benefit over a default.

### O4-10. The weekly re-check reads the rule's own verdict beside the SQL's

**Decision.** `scripts/sql/signal_directive_lag.sql` adds two output columns,
`payload->>'reemission_class' AS rule_class` and `(payload->>'reemission_suppressed')::boolean AS
rule_suppressed`, alongside the timestamp change in O4-3. `scripts/reemission_split.py` keeps the
split unchanged over both cohorts (delivered and withheld rows both persist with outcomes, P58, P59)
and adds a "rule agreement" block over rows with `rule_class` set: count, disagreements
(`rule_class` versus the SQL's `mins_since_flip <= 10.0`), `unknown` count, and withheld count.
Forward-only: pre-deploy rows have no keys and are classified by the SQL as today (P58).

**Rejected: a shadow arm** (P59) and **a backfill** (P58).

### O4-11. The other delivery paths are closed or outside the population

- **Episode emission** (`main.py:3434-3463`, `signals/episode_emission.py`): its payload carries
  neither `ai_provider` nor `entry_price` (P9), so it is outside the O4 population (P11). The rule
  does not touch `fan_out` or `_ws_deliver`.
- **Shadow loop** (`main.py:930-967`): the shadow orchestrator is not constructed unless
  `signal_shadow_enabled` (P12), and its delivery target returns early without a staging thread
  (P13, P14). Untouched.
- **Telegram broadcast**: `bot.broadcast_signal` has one call site (P8), the one this plan gates.
- **WebSocket**: no live frame carries a mech signal to a consumer (P16); the pool is O4-6.

### O4-12. No collision with `tasks/placement-path-parse-plan.md`

That plan edits the body of `_init_placement_path` at `orchestrator.py:4078-4081` (P52). This plan
edits `orchestrator.py` at three `SignalUpdated` construction sites (`:1221-1229`, `:3989-3997`,
`:4018-4027`) and nowhere near `:1761-1765`, which neither plan touches. No ordering constraint
between the two; whichever lands second re-anchors its line numbers on the identifiers
(`_init_placement_path`, `SignalUpdated(`).

### O4-13. Test strategy: one prefactor, seven tests, twelve mutants

**Prefactor (touches no test file).** Extract `main.py:5798-5826` into a module-level
`async def _persist_and_deliver_live_signal(signal: dict, *, snapshot, slot_at, broadcast,
broadcast_low: bool) -> str` returning `"delivered"` or `"withheld_low"`, with the loop calling it
once. It calls `save_signal` directly (local import, as `:5669` does today) and receives
`bot.broadcast_signal` as `broadcast`. Behaviour-preserving by construction: same statements, same
order, same log lines. The AST tests at P51 assert on `generate_signal` calls and the stale-feed
gate and are not moved by it; the implementer runs them before and after as the check. This is the
seam the rule's tests drive, because the loop itself cannot be instantiated in a small test (P51).
The green step then adds `suppress_first_loop: bool` and the `"withheld_first_loop"` return.

**Tests.** All small; assertions through return values, the repository's public reads, the
broadcast recorder and the `MECH_POSITION_OPEN` seam; private state used only to arrange.

| id | file | what it pins |
|---|---|---|
| T0 | `tests/signals/test_reemission_repository.py` (new, uses `bd_session`, inserts `StagingMechDirectiveModel` rows directly, P48) | `directive_run_start`: single row returns its own time; LONG,LONG,SHORT,SHORT returns the third row's time; `at` earlier than the latest row picks the run in force at `at`; same-bias rows three days apart are one run; NEUTRAL to LONG is a flip; no rows returns `None`; another instrument's rows are ignored |
| T2 | `tests/signals/test_reemission.py` (new) | `classify_reemission`: 602.999 s is `first`, 603.0 s is `repeat`, `run_start=None` is `unknown` with `None` seconds |
| T3 | `tests/test_live_delivery.py` (new; real `save_signal` under `_init_bd`, directive rows via the real store, an async recorder as `broadcast`) | flag on and `first`: return `"withheld_first_loop"`, recorder empty, `get_signal_by_code` shows `reemission_suppressed=True`; `repeat`: `"delivered"`; flag off and `first`: `"delivered"` with `reemission_class="first"` and no `reemission_suppressed`; non-mech: no `reemission_*` keys; read raises (monkeypatched `directive_run_start`): `unknown`, delivered, warning logged; LOW tier with `broadcast_low=False` still returns `"withheld_low"` |
| T1 | `tests/ai/test_mech_candidate.py` (extend; harness at P27, P28) | the seam: directive row 300 s old through the real store, `generate_signal(..., brief_producer="mech")`, delivery function with recorder, assert not broadcast and marker persisted, then `_build_mech_candidate(...)["failed_gate"] == "MECH_POSITION_OPEN"` |
| T4 | `tests/test_broadcast_gates.py` (extend) and `tests/signals/test_emission_wiring.py` (extend, EventBus recorder) | `_signal_update_broadcast_suppressed` returns True on `delivery_suppressed` for TARGET_HIT, STOP_HIT and REVERSED; each of the three publish sites sets `delivery_suppressed=True` when the tracked dict carries `reemission_suppressed` and `False` otherwise |
| T5 | `tests/test_specialist_live_runtime.py` (extend, AST) | `orchestrator.py` source contains neither `reemission` nor `directive_run_start`; the live loop body calls `_persist_and_deliver_live_signal` exactly once |
| T6 | `tests/test_config_golden_snapshot.py` (extend, env-override precedent at `:252-262`) | `AIConfig().suppress_first_loop_delivery is True`; `AI_SUPPRESS_FIRST_LOOP_DELIVERY=false` binds to `False` |

**Mutants, applied at the seam, each killed and reverted.**

| id | mutant | killed by |
|---|---|---|
| M1 | `return None` inserted before `orchestrator.py:1765` when the rule would suppress (the cooldown copy) | T1: `failed_gate` is not `MECH_POSITION_OPEN` because the head was never tracked |
| M1b | `del self._active_signals[signal["id"]]` after `:1765` | T1 |
| M2 | delivery function skips `save_signal` for a withheld signal | T3: `get_signal_by_code` returns `None` |
| M3 | bound `<= 603.0` or `< 600.0` | T2 boundary arms |
| M4 | `directive_run_start` filters `<= now()` instead of `<= at` | T0 `at`-earlier-than-latest-row arm |
| M5 | `directive_run_start` bounds the window (for example `> at - 1 day`) | T0 same-bias-three-days-apart arm |
| M6 | flag ignored (always suppress when `first`) | T3 flag-off arm |
| M7 | fail-closed on read error | T3 raise arm |
| M8 | always `first` | T3 `repeat` arm; T2 |
| M9 | `ai_provider` guard removed | T3 non-mech arm |
| M10 | a publish site does not populate `delivery_suppressed` | T4 site arm for that site |
| M11 | `_signal_update_broadcast_suppressed` ignores `delivery_suppressed` | T4 gate arm |
| M12 | marker stamped after `save_signal` | T3: persisted payload lacks `reemission_suppressed` |

## 4. Steps

Each step is one commit unless stated. Gates in full, run from PowerShell: `$env:PYTHONPATH="src";
python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`, plus `python
scripts/vale_changed.py` where prose changed; `scripts/comment_budget.py` and `test_hygiene.py` run
off the pre-commit hook. Re-anchor every line number on its identifier before editing; peers commit
to this tree continuously. Update this file's STATUS block (`DONE` with the sha) after each commit.

1. **[prefactor]** `src/booksmart/main.py`: extract the block at `:5798-5826` (the `specialist_*`
   stamps, the `_save_signal` try/except with its log lines, the LOW-tier branch and
   `await bot.broadcast_signal(signal)`) into module-level
   `async def _persist_and_deliver_live_signal(signal, *, snapshot, slot_at, broadcast,
   broadcast_low) -> str`, returning `"withheld_low"` or `"delivered"`; the loop calls it once,
   passing `bot.broadcast_signal` as `broadcast` and `ai_config.broadcast_low_signals`. Same
   statements, same order, same log text. Touches no test file.
   -> verify: `git diff --stat` names only `src/booksmart/main.py`; full suite green before and
   after, `tests/test_specialist_live_runtime.py` unchanged and green; if any existing test needs an
   ASSERT edit to pass, stop and report it as a change detector rather than editing it.

2. **[red]** Add, in one commit, the tests that fail without the plumbing: T0
   (`tests/signals/test_reemission_repository.py`), T2 (`tests/signals/test_reemission.py`), T6
   (extend `tests/test_config_golden_snapshot.py`), T4 (extend `tests/test_broadcast_gates.py` and
   `tests/signals/test_emission_wiring.py`), T5 (extend `tests/test_specialist_live_runtime.py`).
   -> verify: T0, T2, T6 and T4's three publish-site arms fail on a missing symbol
   (`ImportError` / `AttributeError`, stated in the commit body); T4's gate arm fails on behaviour
   (`_signal_update_broadcast_suppressed` returns `False` for an event with
   `delivery_suppressed=True`); T5's "calls `_persist_and_deliver_live_signal` once" arm passes
   already (the prefactor) and its "no `reemission` in `orchestrator.py`" arm passes already; both
   are tripwires, and their red state is not claimed.

3. **[green]** Plumbing, in one commit: `src/booksmart/signals/repository.py` gains
   `directive_run_start(instrument, at)` per O4-4; new `src/booksmart/signals/reemission.py` with
   `FIRST_LOOP_SECONDS = 603.0` and `classify_reemission(signal_ts, run_start) -> tuple[str,
   float | None]` per O4-2; `src/booksmart/config.py` gains `suppress_first_loop_delivery: bool =
   True  # env: AI_SUPPRESS_FIRST_LOOP_DELIVERY` next to `broadcast_low_signals`;
   `tests/fixtures/golden_config_gc.json` gains the key by hand (write-once fixture, do not
   regenerate) and `docs/golden-config-provenance.md` gets the "A new field" entry;
   `src/booksmart/core/types.py` `SignalUpdated` gains `delivery_suppressed: bool = False`; the
   three publish sites in `orchestrator.py` (`SignalUpdated(` at the REVERSED, STOP_HIT and
   TARGET_HIT sites) pass `delivery_suppressed=bool(<dict>.get("reemission_suppressed", False))`;
   `_signal_update_broadcast_suppressed` returns `True` first on `event.delivery_suppressed`;
   `_persist_and_deliver_live_signal` gains `suppress_first_loop: bool` and the loop passes
   `ai_config.suppress_first_loop_delivery`. The kwarg is threaded but unused for this one commit,
   so that step 4's red fails on behaviour rather than on a signature.
   -> verify: everything from step 2 green; full suite green; ruff clean.

4. **[red]** T3 (`tests/test_live_delivery.py`) and T1 (extend `tests/ai/test_mech_candidate.py`)
   per O4-13.
   -> verify: both fail on behaviour: T3's withheld arm sees a non-empty recorder and no
   `reemission_*` keys on the persisted row; T1's "not broadcast" assert fails while its
   `MECH_POSITION_OPEN` assert would pass. Stated in the commit body.

5. **[green]** The rule, in `_persist_and_deliver_live_signal`: when
   `signal.get("ai_provider") == "mech"`, call `directive_run_start(instrument,
   datetime.fromisoformat(signal["timestamp"]))` inside try/except (any exception or `bd_ready()`
   false -> `run_start=None`, `logger.warning`), classify, stamp the three keys per O4-5, then
   `save_signal`, then withhold with `logger.info` and return `"withheld_first_loop"` when
   `suppress_first_loop` and class is `"first"`; otherwise the existing LOW branch and delivery.
   -> verify: T1 and T3 green; full suite green; ruff clean.

6. **[mutation pass, no commit]** Apply M1 to M12 from O4-13 one at a time, run the named killing
   test, revert. M1 is applied inside `generate_signal` immediately before the `_active_signals`
   insert and must be killed by T1's `failed_gate` assert, not by any private read.
   -> verify: a table of mutant, test, outcome appended to this file under `## Mutation record`;
   `git status` clean afterwards.

7. **[operator ruling checkpoint, no commit]** O4-7 and O4-8 are built as recommended. If the
   operator rules otherwise before this point, the ruling goes to `tasks/operator-rulings.md` and
   step 3's gate change or step 5's log line is adjusted; no user-facing copy is written by the
   implementer under any ruling.

8. **[green, script side]** `scripts/sql/signal_directive_lag.sql`: attach and lag on
   `(s.payload->>'timestamp')::timestamptz`; add `rule_class` and `rule_suppressed` output columns.
   `scripts/reemission_split.py`: read the two new columns, add the "rule agreement" block per
   O4-10, keep the split unchanged.
   -> verify: run the old and new SQL over the live database from PowerShell (`docker compose
   --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A -X` fed
   from a scratchpad file) and diff `run_start` per signal id: 0 differences; first-loop count 71 on
   the rows present at `65ddaeca` (rows that landed since are classified by both and counted
   separately); `rule_class` is NULL on every pre-deploy row; the script runs end to end and prints
   "rule agreement: 0 rows with a rule class".

9. **[gates]** `$env:PYTHONPATH="src"; python -m pytest tests -q`; `python -m ruff check --no-cache
   src scripts tests`; `python scripts/vale_changed.py`.
   -> verify: outputs pasted into this file's STATUS `DONE` line for the closing commit. Prefer a
   check whose empty output is impossible first (`git log --oneline -1`) so a dead shell announces
   itself.

10. **[record]** Allocate the next `Dnnn` in `docs/work-inventory.md` immediately before the edit
    and nowhere else; the row carries O4-1 to O4-13 in one paragraph each including the rejected
    alternatives and the P-rows they rest on, names D517 as the adoption, and states that the check
    is the first weekly review after deploy. Commit path-scoped.
    -> verify: `git log -1 --stat` shows only `docs/work-inventory.md` and this plan.

11. **[deploy]** Pre-deploy: the D340 discriminator (`(Get-Item .env.prod).LastWriteTimeUtc`
    against `docker inspect <c> --format '{{.Created}}'` for the five `env_file` services) so no
    unrelated staged edit fires; `docker image inspect booksmart-booksmart --format
    '{{.Created}}'` and the Dockerfile-derived `git log` from AGENTS.md so the deploy manifest
    names every commit the rebuild ships, not only this task's. Then `.\scripts\deploy.ps1`; a
    refusal is retryable, count and report attempts.
    -> verify: all three product containers recreated on the new image; `docker inspect` env
    filtered on `AI_SUPPRESS_FIRST_LOOP` shows no override (default `True` in force); the
    monitoring topic is quiet.

12. **[post-deploy check]** After the first directive flip on any product, query
    `booksmart_data.signals` for rows with `payload->>'reemission_class' IS NOT NULL` ordered by
    `generated_at`: the first-loop row carries `reemission_suppressed=true`, the signals thread has
    no message for its `signal_code`, and the product log has the `logger.info` line.
    -> verify: query output pasted into this file; a `first` row with a message in the thread, or a
    `repeat` row without one, is a defect and `diagnose` binds.

13. **[weekly re-check]** In the next weekly signal review (D506), run `scripts/reemission_split.py`
    over the post-deploy rows and report the rule-agreement block: disagreements (expected 0),
    `unknown` count, withheld count, and the split's rates for the delivered cohort against the
    +18.0 pp out-of-sample expectation and the +8.4 pp floor from D517.

## 5. Risks and escalation

**Implementation runs at `xhigh`.** Steps 1, 3 and 5 edit the live emission path (`main.py` live
loop, `orchestrator.py` publish sites, the Telegram delivery leg), which is the trading-adjacent
surface this repo escalates on. No schema migration, no concurrency change, no irreversible data
operation: the flag reverses the delivery change and the persisted markers are additive.

Things that can force a hard stop:

- **A second return path in `generate_signal` that returns a signal without the `:1765` insert.**
  P2 says there is none at `65ddaeca`. If the implementer finds one after re-anchoring, O4-1's
  argument no longer holds and the plan comes back here before any code is written.
- **The prefactor forces an ASSERT edit** in `tests/test_specialist_live_runtime.py` or elsewhere.
  That is a change-detector finding under the repo's doctrine and is reported, not silently fixed;
  the prefactor is behaviour-preserving by construction (same statements, same order), so an edit
  that is needed is evidence about the test.
- **`save_signal` or `SignalUpdated` changed by a peer** between `65ddaeca` and implementation.
  Re-read both before step 3; if `SignalUpdated` gained a delivery field under another name, use it
  rather than adding a second.

Risks that do not stop the work and are named so the implementer does not re-derive them:

- **Bound sensitivity is not divergence.** The first-loop mode sits 2.3 to 4.9 s under the 603-s
  bound (P32). Any added latency of that size between the directive row's `generated_at` and
  `:1705` (a slower micro call, a loop phase change) moves modal rows to `repeat` under both the
  rule and the SQL at once. The re-check would show the first-loop count collapsing while
  disagreements stay 0; that is the signal to re-examine the bound, and it is a review finding, not
  a code fix.
- **`unknown` rows are delivered.** During a DB outage at emission time the rule fails open (O4-4).
  The re-check counts them; a non-zero count after a week is a monitoring question, not a rule
  defect.
- **T0 on SQLite.** `bd_session` is in-memory SQLite (P48); `is_distinct_from` renders as `IS NOT`
  there and timezone handling may return naive datetimes. Put any normalisation in the test's
  arranged rows first; if the function itself must normalise, it is one line with a comment, and
  the live table (timestamptz, P41) is the contract.
- **The golden fixture is write-once.** Add the key by hand; a regenerated fixture is a diff a
  reviewer cannot read.
- **Rollback recreate fires other staged edits.** The D340 discriminator before any `up -d`, and
  the recreate is limited to the three product services.
- **Line numbers drift.** Every anchor in this plan is at `65ddaeca`; anchor on identifiers.
- **Deploy-command refusals are retryable** and not a fact about the command (AGENTS.md); count
  attempts and report the count.
- **Placement plan.** No collision (O4-12). If it lands first, `:1761-1765` may shift; nothing here
  edits that region.

Blockers: none open. Every load-bearing claim has a row in §2.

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

### Batch 3 was never written to disk (leg 3, 2026-09-08)

The STATUS block committed at `65ddaeca` claimed "code findings batch 3 appended: HEAD moved to
4d8aec9b with zero source-path diff, EXPLAIN 2.99 ms, the three lag bands, the shadow and episode
paths, the WS buffer, the test harnesses, the golden-fixture precedent". **None of that is in the
file.** Measured: `git show 65ddaeca:tasks/o4-reemission-split-plan.md` and the working copy are
both 136 lines and identical, and `Select-String` for `batch 3|EXPLAIN|2.99|lag band|golden` hits
only the STATUS block itself. The previous leg wrote the STATUS block describing content it had not
yet written, then died. The "2.99 ms" figure is therefore unevidenced and is superseded by the
re-measurement below; nothing else from that list is relied on unless re-established here.

### Leg 3 probes, 2026-09-08 (PowerShell, same psql route, SQL files in the scratchpad)

- **Population moved: 176 rows** (was 175 on the previous leg's probe; one mech signal landed
  since). Every count below is over 176.
- **The proposed in-process read reproduces the script's `run_start` on 176 of 176.** Definition
  tested: `run_start = MIN(generated_at)` over the instrument's directive rows at or before the
  signal timestamp that are strictly after the latest at-or-before row whose `bias IS DISTINCT
  FROM` the latest row's bias (no `>= '2026-08-01'` cutoff; the instrument's very first row is a
  run start because no different-bias row precedes it). `run_start_agree` 176.
- **Timestamp choice moves nothing on the sample.** First-loop count (`seconds < 603`) is **71** on
  `payload->>'timestamp'` under the script's definition, **71** under the proposed read, and **71**
  on `signals.generated_at`; `straddle_pts_vs_saved` **0**. Rows within [590, 620] s of the flip:
  **64**.
- Directive rows since 08-14 per instrument: `GCZ6:COMEX` 417, `ESU6:CME` 414, `NQU6:CME` 416
  (contract-form instrument strings, the same form `signals.instrument` carries, since the script's
  equality join matches all rows). Earliest directive row `2026-07-19`, so the script's
  `>= '2026-08-01'` cutoff drops about two weeks of rows that the proposed read would see; on the
  sample that changed no `run_start`.
- **EXPLAIN ANALYZE of the proposed read** (three scalar subqueries, one instrument, `<= now()`):
  three `Seq Scan` nodes on `staging_mech_directives`, **Execution Time 9.627 ms, Planning Time
  9.284 ms**. No index is used because none exists beyond the primary key (previous probe). The
  literal `'GC'` matched zero rows, which does not shorten a sequential scan, so the figure is the
  table-scan cost at 2,4xx rows.
- `save_signal` (`repository.py:41-67`) sets `generated_at=datetime.now(timezone.utc)` at `:61` and
  returns only the row id, so the persisted `signals.generated_at` is not available to the caller
  before or after the save without a second read. `signal["timestamp"]` is set at
  `orchestrator.py:1705` inside `generate_signal`, before the cooldown check at `:1716`.
- `main.py:5669` is `from .signals.repository import save_signal as _save_signal`; the one call is
  `:5804`. The live loop stamps `specialist_live`, `specialist_cycle_id`, `specialist_panel_id`,
  `specialist_source_killzone`, `specialist_bias_generated_at` at `:5798-5802`, then saves at
  `:5804`, then branches on `_low_tier_broadcast_suppressed` at `:5818-5826`.
- `websocket/server.py:1059-1087` `_on_event`: `serialize(event)` and `json.dumps` run at publish
  time (`:1066-1067`), then the message is buffered (`:1071`) and broadcast. A payload key added to
  the dict after `SignalGenerated` is published at `orchestrator.py:1768` is NOT in the frame.
- **The frontend does not consume `SignalGenerated`.** `Grep` for `signal_generated|SignalGenerated`
  over `frontend/src` returns nothing; the only signal event it types and handles is
  `SIGNAL_UPDATED` (`frontend/src/types/events.ts:263,565`,
  `frontend/src/features/intel/useSignalEvents.ts:80`).
- `orchestrator.py:3933` `def get_active_signals(self) -> list[dict]` is a public accessor over
  the tracked dict (the seam a test can assert through instead of `_active_signals`).
- `signal_attempts` rows (`signals/attempts.py:143-218`) persist `context_payload` (the gzipped
  INPUT context), `suppressed_duplicate` and `decision_json`; they do not persist the signal
  payload, so a classification verdict cannot land there without a migration.
- `tests/` contains no test naming `reemission_split` or `signal_directive_lag` (Grep, zero hits);
  the SQL script is an offline instrument with no unit harness.
- `AIConfig` flag precedent (`config.py:216-231`): `broadcast_low_signals: bool = False  # env:
  AI_BROADCAST_LOW_SIGNALS` at `:221` with the comment "Gates ONLY the Telegram broadcast: LOW-tier
  signals are generated, saved and published to the event bus and websocket either way";
  `signal_interval_seconds: int = 600` at `:223`; `signal_shadow_enabled: bool = False` at `:228`.

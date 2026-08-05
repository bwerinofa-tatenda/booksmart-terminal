# Sprint Plan — Promote the Specialist Workflow to Live

Date: 2026-06-23

Status: implementation-ready plan only; no runtime behavior is changed by this document.

## 1. Outcome

Promote the specialist-fused workflow from shadow evaluation to the production signal path:

1. Produce the authoritative directional bias from the existing pre-killzone schedule.
2. Run the production micro-signal API on a fixed 10-minute cadence while GC is open, including outside killzones.
3. Feed every live micro call the latest validated specialist panel and its matching fused brief.
4. Keep the current minute-by-minute, killzone-only loop as a no-AI shadow observer.
5. Change the micro model to OpenRouter `qwen/qwen3.7-plus`.

The implementation must not create another Rithmic path, modify feed interfaces, write `.env`, or disturb the known database limitations in `AGENTS.md`.

## 2. Assumptions and final interpretations

These decisions remove ambiguity for the implementer:

- “Throughout the day” means whenever `is_gc_market_open(now)` is true. Do not call AI during the daily COMEX maintenance break, market holidays marked CLOSED, or weekends.
- “Bias from kill zone times” means retain the existing production-grade pre-killzone scheduler and its five-minute lead. There are 14 scheduled killzone occurrences per full midweek day.
- “Every 10 minutes” means fixed UTC wall-clock slots (`:00`, `:10`, `:20`, and so on), not `sleep(600)` after each response. Calls must not drift and must never overlap.
- The 10-minute cadence applies to the live micro signal cycle. Specialist fan-out and fused-brief generation remain tied to pre-killzone runs.
- The exact requested micro model is the repository’s existing OpenRouter slug `qwen/qwen3.7-plus`.
- The specialist model is separate from the micro model and is not changed in this sprint.
- The pre-trade veto is a separate task. Switching the micro model must not silently switch the veto model through the current “inherit micro when empty” behavior.
- When live mode is enabled, the old 60-second killzone loop remains observable but performs no context build, no provider call, no signal persistence, no EventBus publication, and no Telegram send.
- A live signal must never silently fall back to the raw/non-specialist canonical brief. If no current specialist bias snapshot exists, skip the 10-minute slot without calling AI.

## 3. Current state that the implementation must respect

There are three distinct paths today:

1. `signal_generation_loop()` in `src/booksmart/main.py`
   - production;
   - runs every 60 seconds inside active killzones;
   - calls `orchestrator.generate_signal(...)`;
   - persists to `signals` / `signal_attempts`;
   - publishes events and sends production Telegram signals;
   - supports off-cycle `signal_wake`.

2. `signal_shadow_loop()` in `src/booksmart/main.py`
   - shadow/staging;
   - runs every `AI_SIGNAL_SHADOW_INTERVAL_SECONDS` (currently 300 seconds) whenever GC is open;
   - calls a plain shadow orchestrator;
   - reads the production raw brief cache;
   - persists to `staging_signals` / `staging_signal_attempts`;
   - posts to the staging Telegram thread.

3. `specialist_shadow_loop()` plus `AIOrchestrator.generate_specialist_shadow_cycle(...)`
   - specialist shadow path;
   - runs once five minutes before each killzone;
   - creates the specialist panel, deterministic fusion, validated fused brief, and paired control/specialist shadow signals;
   - persists specialist audit lineage to staging tables;
   - never affects production consumption.

Also note:

- The normal pre-killzone brief scheduler independently creates and broadcasts the raw production brief. Live specialist promotion must replace this job’s bias-generation branch, not race it with a second scheduler.
- There are active uncommitted edits in `src/booksmart/ai/specialists/runtime.py`, `src/booksmart/config.py`, `src/booksmart/main.py`, and related specialist tests. They add specialist fallback-model handling and change the specialist primary model. Preserve those edits and build on top of them.

## 4. Target architecture

```text
Existing pre-killzone scheduler (5-minute lead, missed-job recovery, catch-up)
        |
        +-- AI_SPECIALIST_LIVE=false --> existing raw production brief
        |                                + existing specialist shadow comparison
        |
        +-- AI_SPECIALIST_LIVE=true  --> build specialist bias cycle
                                         - 8 specialist findings
                                         - deterministic fusion
                                         - validated fused canonical brief
                                         - staging audit persistence
                                         - production brief persistence/broadcast
                                         - atomically publish SpecialistBiasSnapshot

Fixed 10-minute GC-open scheduler
        |
        +-- read one SpecialistBiasSnapshot
        +-- build fresh live context
        +-- call production generate_signal(
                specialist_panel=snapshot.panel_block,
                macro_brief_override=snapshot.brief,
                ctx_override=fresh_context,
            )
        +-- production attempt persistence / EventBus / lifecycle / Telegram

Legacy 60-second killzone observer
        |
        +-- evaluate whether the old loop would have called AI
        +-- log/count only
        +-- zero AI, persistence, EventBus, or Telegram dependencies
```

## 5. Detailed implementation decisions

### 5.1 Introduce one atomic live-bias value

Add a frozen `SpecialistBiasSnapshot` dataclass in `src/booksmart/ai/orchestrator.py` with:

- `cycle_id: str`
- `panel_id: str`
- `source_killzone: str`
- `generated_at: datetime`
- `panel_block: str`
- `brief_text: str`
- `parsed_brief: ParsedBrief`

Store it on the production `AIOrchestrator` as `_live_specialist_bias`.

Expose small synchronous methods:

- `get_live_specialist_bias() -> SpecialistBiasSnapshot | None`
- `install_live_specialist_bias(snapshot) -> None`
- `invalidate_live_specialist_bias(expected_killzone: str) -> None`

Build the complete immutable object before assigning it. A single object assignment avoids a panel/brief mismatch without adding an unnecessary lock.

`install_live_specialist_bias` must reset the production bias tracker so the first micro cycle against the new directive starts cleanly.

Do not use `_latest_canonical_brief` as the live specialist source of truth. Manual/raw brief generation may still update that cache. The live signal loop must always pass the snapshot as an explicit `macro_brief_override`.

### 5.2 Split specialist bias construction from shadow comparison

Refactor `AIOrchestrator.generate_specialist_shadow_cycle(...)` without changing its shadow behavior:

1. Extract existing steps 1–5 into:
   `_build_specialist_bias_cycle(instrument, source_killzone, session, monitoring, cycle_mode)`.
2. The common method must:
   - build context once;
   - generate and persist findings;
   - fuse and persist the panel;
   - render `panel_block`;
   - generate the fused brief with `cache=False`;
   - validate/repair the directive;
   - persist the staging audit brief;
   - return a typed result containing the snapshot inputs and audit summary.
3. It must not generate a micro signal.
4. `generate_specialist_shadow_cycle(...)` calls the common method and then runs the existing paired control/specialist signal comparison exactly as today.
5. Add `generate_specialist_live_bias(...)` which calls the common method, does not run paired signals, and returns a `SpecialistBiasSnapshot` only when:
   - findings persistence succeeded;
   - fusion persistence succeeded;
   - the fused brief exists;
   - directive validation succeeded;
   - the staging audit brief persisted.

Pass the scheduled `source_killzone` explicitly. Do not derive it from `ctx["killzone"]`, because the job runs five minutes before the killzone starts and the live context may correctly report no active killzone yet.

### 5.3 Make audit completion mode-aware

The current `cycle_complete` definition requires both paired shadow streams. Live bias cycles intentionally make no paired micro calls, so leaving the definition unchanged would mark every healthy live cycle incomplete.

Add a nullable `cycle_mode` column to `staging_fusion_panels`:

- `shadow_compare`
- `live_bias`

Use the existing SQLite nullable-column backfill pattern; do not add Alembic for this SQLite table.
All new writes must set it explicitly. Readers must treat legacy `NULL` rows as
`shadow_compare`.

Completion rules:

- `shadow_compare`: existing rule — findings + fusion + valid persisted brief + both paired streams persisted.
- `live_bias`: findings + fusion + valid persisted brief.

Update monitoring/digest queries so live cycles are not reported as broken merely because paired comparison signals are absent. G4 control-vs-specialist queries must filter to `cycle_mode="shadow_compare"`.

Do not add production specialist tables. Keep the existing `staging_specialist_*` tables as the detailed specialist audit store.

### 5.4 Reuse the production pre-killzone scheduler

Do not run a second live specialist timer.

In `src/booksmart/main.py`, split the existing brief flow into:

- `generate_raw_market_brief(...)`;
- `_publish_market_brief_result(...)`, which accepts an already-generated `BriefGenerationResult`;
- `generate_killzone_bias_brief(...)`, the mode dispatcher.

The dispatcher behavior:

- `AI_SPECIALIST_LIVE=false`: run the current raw brief path unchanged.
- `AI_SPECIALIST_LIVE=true`:
  1. invalidate the prior live snapshot for the incoming killzone;
  2. call `generate_specialist_live_bias(...)`;
  3. if it fails, record the existing brief-failure telemetry and leave the live snapshot empty;
  4. persist/publish/broadcast the specialist brief digest through the existing production brief delivery path;
  5. only after production persistence succeeds, install the returned snapshot.

Route all killzone-derived entry points through this dispatcher:

- scheduled pre-killzone jobs;
- missed-job recovery;
- startup catch-up for an active killzone.

Manual and weekly briefs remain raw and must not replace `_live_specialist_bias`.

The live specialist brief is the public pre-killzone brief. Do not also generate or broadcast a raw brief for the same occurrence.

### 5.5 Add the fixed 10-minute production loop

Add `AI_SIGNAL_INTERVAL_SECONDS` with default `600`.

Create a pure scheduling helper that returns the next UTC-aligned slot. Required behavior:

- slots align to Unix-epoch multiples of the configured interval;
- startup before a boundary waits for the next boundary;
- startup exactly on a boundary runs once;
- after a call completes, compute the next future boundary;
- if a call overruns one or more slots, skip missed slots;
- never start overlapping cycles.

The live loop:

1. Wait for the next aligned slot.
2. Check `is_gc_market_open(now)`. If false, skip without AI.
3. Read one local snapshot via `get_live_specialist_bias()`.
4. Reject it when:
   - absent;
   - its `generated_at` is before the current GC session open;
   - it has been invalidated for an incoming killzone.
5. If rejected, log a stable skip reason and make no AI call.
6. Build fresh context once with `context_engine.build_context(active_instrument)`.
7. Add non-votable lineage metadata under `ctx["specialist_bias"]`:
   - `cycle_id`
   - `panel_id`
   - `source_killzone`
   - `generated_at`
8. Call the production orchestrator:

   ```python
   await orchestrator.generate_signal(
       active_instrument,
       specialist_panel=snapshot.panel_block,
       macro_brief_override=(snapshot.brief_text, snapshot.parsed_brief),
       ctx_override=ctx,
   )
   ```

9. For emitted signals, copy the same lineage fields into the signal payload before `save_signal`.
10. Reuse current production behavior:
    - macro fallback alert handling where applicable;
    - `signals` persistence;
    - production `signal_attempts`;
    - active-signal lifecycle;
    - EventBus publication already performed by `generate_signal`;
    - LOW-tier Telegram gate;
    - production Telegram signal thread.

Do not add the staging loop’s separate 30-minute cooldown. The production orchestrator’s existing `AI_SIGNAL_DEDUP_WINDOW_MINUTES` remains the single dedup policy.

### 5.6 Prevent unscheduled bias regeneration

When `macro_brief_override` is supplied to `generate_signal`, do not set `_pending_brief_refresh`.

The live specialist bias may only change through the killzone-bias dispatcher. This prevents:

- bias-flip refreshes from making off-schedule macro API calls;
- the raw canonical brief from replacing the specialist directive;
- hidden departures from “bias comes from killzone times.”

The old `_maybe_refresh_canonical_brief` behavior remains available to the legacy production path when `AI_SPECIALIST_LIVE=false`.

### 5.7 Convert the old minute loop to a true no-AI shadow

Keep the current `signal_generation_loop()` intact for rollback mode.

Add a separate `legacy_killzone_shadow_loop()` used only when specialist live mode is active:

- polls on fixed 60-second boundaries;
- checks the current killzone;
- increments a local in-memory per-killzone opportunity counter and logs
  `legacy_signal_shadow.would_call` with the killzone and sequence;
- does not receive an orchestrator, context engine, repository function, EventBus, bot, or wake event;
- performs no writes to `signal_attempts` or `staging_signal_attempts`;
- does not consume `signal_wake`;
- never runs off-cycle.

This is telemetry, not a fake signal pipeline. Do not manufacture NO_SIGNAL rows because no AI decision occurred.

### 5.8 Make task selection explicit

At startup:

| Mode | Production AI loop | Specialist bias | Plain staging AI loop | Legacy 60s shadow |
| --- | --- | --- | --- | --- |
| `AI_SPECIALIST_LIVE=false` | current 60s killzone loop | current specialist shadow comparison when enabled | current 5m staging loop when enabled | off |
| `AI_SPECIALIST_LIVE=true` | new 10m all-day specialist loop | production pre-killzone dispatcher | forced off | on, no AI |

Rules:

- `AI_SPECIALIST_LIVE=true` requires `AI_SPECIALIST_ENABLED=true`; reject invalid config at startup.
- Live mode must not depend on `AI_SIGNAL_SHADOW_ENABLED`.
- Do not construct the plain shadow orchestrator in live mode.
- Do not start `signal_shadow_loop()` or `specialist_shadow_loop()` in live mode.
- Keep dark-mode behavior unchanged so rollback is one flag flip.
- In live mode, a specialist model startup probe failure is fatal. In shadow mode it remains warning/degrade behavior.

### 5.9 Change the micro model without changing veto behavior

Update:

- `AIConfig.micro_provider` default to `openrouter`
- `AIConfig.micro_model` default to `qwen/qwen3.7-plus`
- `.env.example`
- `README.md` AI configuration example
- `AIOrchestrator` constructor defaults and stale “DeepSeek micro” comments

Pin the default veto configuration to its pre-sprint behavior instead of leaving it empty/inheriting the new micro model:

- `veto_provider="deepseek"`
- `veto_model="deepseek-v4-pro"`

Do not change specialist provider/model defaults as part of the micro-model task. Preserve the current uncommitted specialist fallback-model work.

Do not write the operator’s `.env`. Provide this deployment snippet:

```dotenv
AI_SPECIALIST_ENABLED=true
AI_SPECIALIST_LIVE=true
AI_SIGNAL_INTERVAL_SECONDS=600
AI_SIGNAL_DEDUP_WINDOW_MINUTES=10
AI_MICRO_PROVIDER=openrouter
AI_MICRO_MODEL=qwen/qwen3.7-plus
AI_VETO_PROVIDER=deepseek
AI_VETO_MODEL=deepseek-v4-pro
```

`AI_SIGNAL_SHADOW_ENABLED` should be false for the live deploy, although live-mode wiring must forcibly suppress that AI shadow path even if an old environment accidentally leaves it true.

## 6. File-by-file implementation map

### `src/booksmart/config.py`

- Add `signal_interval_seconds: int = 600`.
- Wire `AI_SIGNAL_INTERVAL_SECONDS`.
- Make `specialist_live` a real mode switch.
- Validate live implies enabled.
- Change micro defaults to OpenRouter Qwen.
- Pin veto defaults so veto does not inherit Qwen accidentally.
- Preserve current specialist fallback-model edits.

### `src/booksmart/ai/orchestrator.py`

- Add `SpecialistBiasSnapshot` and live snapshot accessors.
- Extract common specialist bias-cycle construction.
- Keep shadow paired comparison behavior.
- Add live bias generation with no micro signal calls.
- Add cycle mode to staging persistence.
- Suppress `_pending_brief_refresh` when an explicit macro override is used.
- Update micro defaults/comments.

### `src/booksmart/signals/repository.py`

- Add/backfill `staging_fusion_panels.cycle_mode`.
- Make specialist-cycle completion mode-aware.
- Update lineage/summary reads that assume paired streams for every complete cycle.
- Do not alter `market_briefs` schema or add its intentionally absent `instrument` column.

### `src/booksmart/main.py`

- Preserve and incorporate the current uncommitted specialist fallback-model shim.
- Avoid constructing AI shadow orchestrators in live mode.
- Refactor brief delivery so a validated specialist result can use the existing production persistence/EventBus/Telegram path.
- Dispatch scheduled/catch-up killzone bias to specialist live generation.
- Add the fixed 10-minute production signal loop.
- Add the no-AI legacy 60-second observer.
- Select tasks by the mode table above.
- Keep the current legacy production and shadow loops for rollback mode.

### `.env.example` and `README.md`

- Document the 10-minute live cadence, mode flags, Qwen micro model, explicit veto model, and rollback.
- Clarify that the five-minute shadow interval is dark-mode evaluation only.

### `.gitignore`

- Keep the narrow exception for this plan so it remains tracked.

## 7. Test plan

Write tests before implementation changes where practical.

### Specialist live bias

Add `tests/ai/test_specialist_live_bias.py`:

- common cycle produces a snapshot only after all required persistence and validation succeeds;
- source killzone comes from the scheduler argument, not live context;
- live mode performs zero `_run_paired_shadow_signal` calls;
- invalid directive, findings write failure, fusion write failure, or staging brief write failure returns no snapshot;
- installing a snapshot resets the production bias tracker;
- a new scheduled run invalidates the prior snapshot before work starts;
- `cycle_mode=live_bias` can become complete without paired streams;
- existing `shadow_compare` completion semantics remain unchanged.

### Killzone brief dispatch

Extend scheduler/brief tests:

- live pre-killzone jobs call specialist bias generation and never raw brief generation;
- non-live jobs remain byte-for-byte on the raw path;
- specialist digest uses existing production save/EventBus/Telegram delivery;
- missed-job and startup catch-up use the same dispatcher;
- manual and weekly briefs do not replace the live specialist snapshot;
- one killzone occurrence emits one public brief, not raw + specialist duplicates.

### Ten-minute production loop

Add `tests/test_specialist_live_signal_loop.py`:

- aligned schedule produces `00/10/20/...` slots with no drift;
- an overrun skips missed slots and never overlaps;
- market-closed slot makes zero AI calls;
- absent, invalidated, or prior-session snapshot makes zero AI calls;
- a valid snapshot is passed as one matching panel/brief pair;
- fresh context contains specialist lineage metadata;
- emitted payload contains lineage metadata;
- production save and Telegram paths are used, staging paths are not;
- LOW-tier broadcast gate is preserved;
- production dedup remains the only cooldown;
- explicit macro override cannot request an out-of-band brief refresh.

### Legacy no-AI shadow

Add `tests/test_legacy_signal_shadow.py`:

- no active killzone produces no observation;
- active killzone produces one 60-second “would call” observation;
- opportunity sequence increments per killzone occurrence;
- helper/loop has no orchestrator/provider/context/repository/bot dependency;
- no off-cycle wake exists;
- use mocks that fail the test if any AI, persistence, EventBus, or Telegram method is touched.

### Mode wiring and config

Update/add tests:

- live requires specialist enabled;
- live mode starts the 10-minute loop and no-AI observer only;
- live mode does not construct/start either AI shadow loop;
- dark mode still starts the current legacy production/shadow paths;
- default micro provider/model are `openrouter` / `qwen/qwen3.7-plus`;
- default veto remains DeepSeek and does not inherit Qwen;
- existing OpenRouter fallback-chain test still recognizes `qwen/qwen3.7-plus`.

### Regression suites

Run:

```powershell
python -m pytest tests/ai/test_specialist_shadow_lineage.py -q
python -m pytest tests/ai/test_specialist_shadow_schedule.py -q
python -m pytest tests/test_signal_shadow_loop.py -q
python -m pytest tests/test_signal_generation_loop.py -q
python -m pytest tests/test_signal_wake.py -q
python -m pytest tests/ai tests/test_signal*.py tests/test_scheduler.py tests/test_killzone_scheduler.py -q
python -m pytest tests -q
python -m ruff check src scripts tests
```

If any test is already failing before implementation, stop and report it per `AGENTS.md`.

## 8. Implementation sequence

1. **Protect the baseline**
   - inspect the current diff in the specialist runtime/config/main/tests;
   - preserve the fallback-model changes;
   - run the focused existing specialist and signal tests.

2. **Add failing mode/config/scheduling tests**
   - verify Qwen defaults, live flag validation, aligned 600-second scheduling, and no-AI shadow contract.

3. **Refactor the specialist cycle**
   - extract common bias construction;
   - add typed snapshot;
   - preserve shadow paired comparison;
   - add mode-aware audit completion.

4. **Promote killzone bias generation**
   - refactor shared brief persistence/delivery;
   - dispatch scheduled/catch-up jobs to live specialists;
   - make publication/invalidation fail closed.

5. **Add the 10-minute production loop**
   - consume snapshot explicitly;
   - preserve production persistence, lifecycle, dedup, EventBus, LOW gate, and Telegram;
   - remove off-cycle wake behavior from this mode.

6. **Add the no-AI legacy observer**
   - retain the old production loop for rollback;
   - prove the live-mode observer has no side-effect dependencies.

7. **Update model/config documentation**
   - switch micro to Qwen;
   - pin veto;
   - document deployment and rollback without writing `.env`.

8. **Verify**
   - focused tests;
   - complete test suite;
   - Ruff;
   - inspect startup logs in both live and dark modes.

## 9. Acceptance criteria

The sprint is complete only when all are true:

- A successful pre-killzone specialist cycle produces the sole public brief and atomically installs the sole live bias snapshot for that occurrence.
- A failed or invalid specialist cycle leaves no usable live snapshot for the incoming killzone.
- Production micro AI calls occur only on fixed 10-minute GC-open slots.
- Live micro prompts always contain a matching specialist panel and fused brief.
- No live micro call occurs without a current-session specialist snapshot.
- The old 60-second killzone path makes zero AI calls in live mode.
- No plain staging AI loop runs in live mode.
- Production signal persistence, attempts, lifecycle, EventBus, LOW gate, and Telegram delivery still work.
- Dark mode remains a one-flag rollback to the current production behavior.
- The micro model recorded in new signal attempts is `qwen/qwen3.7-plus`.
- The veto model does not change as a side effect of the micro switch.
- Existing specialist shadow comparison and lineage tests still pass.
- Full pytest and Ruff pass.

## 10. Explicitly out of scope

- Changing specialist prompts, fusion doctrine, indicator weighting, or the eight-specialist roster.
- Changing `BaseFeed` / `BaseOptionsFeed`.
- Adding a Python Rithmic client.
- Persisting runtime configuration back to `.env`.
- Fixing the known `market_briefs`, `system_metrics`, or `HedgingPressureModel` schema limitations.
- Renaming historical staging tables.
- Adding dashboard/WebSocket work.
- Adding a second scheduler for live specialist bias.

# Plan — Specialist-always-on signal path + hourly market briefs

Status: **READY TO IMPLEMENT (2026-06-26, post verification pass).**
Branch: `specialist-runtime`

Two coupled changes:

1. **Micro consumes the specialist panel directly.** Today the panel only reaches micro on the `AI_SPECIALIST_LIVE` path. This collapses the two-loop fork into one specialist-fed signal loop, always on, with no plain-brief fallback. The panel also still constrains the macro brief (the code-owned dimension tally survives).
2. **Hourly market briefs replace killzone-based briefs.** Briefs generate every hour 00:00–22:00 UTC (23×/day) plus one session-open brief, skipping hours where GC is closed. All killzone scheduling/monitoring becomes disconnected shadow code (present, unwired), except the per-session delta-CVD reset is preserved.

### Refinements (2026-06-26 round 2)

- **All UOA severities fire** (incl. MEDIUM) — construct `UOASignalProvider(killzone_filter=False)`.
- **Briefs + signals are grouped by a 4-session model: ASIA / SYD / LON / NY.** SYD (Sydney) is new — see Change 4. Hourly briefs and every signal carry their session; the session also drives delta-CVD reset and previous-session recap boundaries.
- **Retry-3 + backup-model downgrade is kept** (it already exists) — we only go dark when that whole chain is exhausted. See Change 5.

---

## Locked design decisions

1. **Specialists feed BOTH macro and micro, unconditionally.** The `<specialist_panel>` constrains the hourly macro brief (`validate_directive` enforced) AND is passed directly to micro on every signal slot. No plain-brief fallback.
2. **Delete `AI_SPECIALIST_ENABLED` and `AI_SPECIALIST_LIVE`.** The two-loop fork collapses to a single specialist-fed 10-min signal loop.
3. **Hourly briefs 00:00–22:00 UTC (23×/day), skip when GC closed.** Plus one **session-open brief** to cover the winter 23:00-UTC open gap.
4. **Brief content pipeline is untouched.** Same panel, same fusion, same `validate_directive`, same previous-session/brief awareness (`_format_previous_session`), same broadcast/persist. Only the **schedule trigger** changes.
5. **Signals gate on `is_gc_market_open()`, not killzones.**
6. **Freeze `killzone_monitor`** (no `KillzoneActivated/Deactivated` events, no UOA killzone-gating) BUT **keep per-session delta-CVD resets** (reset at GC session open) so the delta specialist keeps its semantics.
7. **On startup**, if no current-session brief exists, generate one immediately.
8. **Killzone code becomes disconnected shadow code** — present but unwired.

### Why change 1 is smaller than it sounds

The panel is *already* plumbed into micro end-to-end:
- `build_signal_prompt` (`prompt_builder.py:148`) already handles `specialist_panel` via `_wrap_with_panel` and `_with_panel_system_addendum` — on the **signal** path, not just the brief path.
- `generate_signal` (`orchestrator.py:680`) already accepts `specialist_panel` and forwards it.
- The `specialist_live_signal_loop` (`main.py:3953`) already passes `specialist_panel=snapshot.panel_block` AND `macro_brief_override=(brief_text, parsed_brief)`.

The only reason micro doesn't "always" get the panel is the **mutually-exclusive dispatch** at `main.py:4743`: `specialist_live_signal_loop() if ai_config.specialist_live else signal_generation_loop()`. The legacy 60s loop passes no panel. So change 1 is mostly **deletion of the fork + flags**, not new plumbing.

### Brief continuity is preserved (verified)

"Briefs aware of previous sessions and briefs" comes from `_format_previous_session(context.get("previous_session"))` (`prompt_builder.py:294`) — a ContextEngine field, **not** killzone-derived. Removing killzone *times* does not break brief continuity. `generate_brief_result` (`orchestrator.py:1154`) is the single canonical entrypoint, already accepts `specialist_panel`, byte-identical when empty. The whole brief content pipeline stays as-is.

---

## Change 1 — Collapse to a single specialist-fed path

### 1a. Remove the flags and their validation
- `src/booksmart/config.py:201-205` — delete `specialist_enabled` and `specialist_live`. **Keep** `specialist_refresh_seconds`, `specialist_model`, `specialist_provider`, `specialist_fallback_models`, `specialist_reasoning_effort`, `specialist_timeout_seconds`, `specialist_concurrency` (all still needed).
- `src/booksmart/main.py:243-253` (`_specialist_live_warning` startup validation) → delete.
- `src/booksmart/main.py:1816-1836` (specialist model slug startup probe) → **keep, but re-gate.** This probe (`probe_model`, best-effort, never raises) is the only thing that validates the specialist slug is reachable at startup. In `specialist_live` mode it is FATAL on a bad slug; with the flags gone and specialists always-on, **keep the probe but make an unreachable specialist slug FATAL unconditionally** (since the fused panel is now the sole bias source for both macro and micro). Deleting it silently would defer slug failures to first brief generation — a regression in operator visibility.

### 1b. Collapse the signal-loop dispatch (`main.py:4743-4747`)
```python
# Was: specialist_live_signal_loop() if ai_config.specialist_live else signal_generation_loop()
signal_task = asyncio.create_task(specialist_live_signal_loop())
```
Disconnect (leave defined as shadow): the `signal_shadow_loop` task (`4748-4756`), `specialist_shadow_loop` task (`4759-4769`), `legacy_killzone_shadow_loop` task (`4772-4776`). All three `asyncio.create_task` blocks become `None`.

### 1c. `specialist_shadow_orchestrator` becomes always-constructed
Currently guarded at `main.py:1739` by `if ai_config.specialist_enabled and (ai_config.signal_shadow_enabled or ai_config.specialist_live):`. Make it always constructed (unconditional). Notes verified from source:
- It carries `brief_source=orchestrator` (`main.py:1805`) — the CONTROL signal reads prod's raw-data canonical brief. This coupling is only relevant if we keep the shadow-compare path, which we're disconnecting (Change 3a); harmless once disconnected.
- It owns `external_brief_cache=False` (`1804`) — it GENERATES its own fused brief. That's exactly the behavior we want as the sole path now.
- `specialist_runtime=SpecialistRuntime(orchestrator, _spec_runtime_cfg)` (`1806`) — the runtime is constructed against the **prod `orchestrator`**, so folding the capability onto the main orchestrator instead would be a larger refactor. **Decision: keep the second orchestrator instance, just construct it unconditionally** (smaller diff, preserves the isolation).

### 1d. Collapse `generate_killzone_bias_brief` fork (`main.py:2188-2205`)
The `if not ai_config.specialist_live: return await generate_market_brief(...)` branch is dead → delete it. The function becomes the single specialist path. `generate_market_brief` (`main.py:2136`) becomes shadow (leave defined; reroute its only remaining caller — the manual trigger, see 2e).

### 1e. `source_killzone` identity carries the hour/session label (no rename)
**Decision (revised under the "don't change logic unless it's a bug" rule): do NOT rename.** `SpecialistBiasSnapshot.source_killzone` (`orchestrator.py:198`) is a plain string identity field; it already flows unchanged into `save_staging_market_brief(killzone=...)` (a nullable label column) and the signal stamp `specialist_source_killzone`. Renaming the field + 4 method signatures + 2 stamps is cosmetic churn with cross-file blast radius, not a bug fix.

Instead, **feed it the new identity value** at the call site:
- `generate_specialist_live_bias(source_killzone=source_hour, ...)` where `source_hour` is the hour label (e.g. `"H14"`) or session-tagged label (e.g. `"NY_H14"`).
- The DB column `staging_market_briefs.killzone` stays (nullable label, now stores `H14`-style values).
- `cycle_id` remains the lineage key throughout — untouched.

This keeps the diff minimal and avoids touching `invalidate_live_specialist_bias`, `_build_specialist_bias_cycle`, `generate_specialist_shadow_cycle` signatures at all. The field name is slightly legacy ("killzone") but its *content* is the hour label. Acceptable.

---

## Change 2 — Hourly market briefs

### 2a. New hourly cron + entrypoint (replaces the 00:01 pre-killzone cron at `main.py:3161-3166`)
```python
scheduler.add_cron_job(
    generate_hourly_brief,
    hour="0-22", minute=0,
    job_id="hourly_market_brief",
)
```
New `generate_hourly_brief()` (replaces `generate_pre_killzone_brief`, `main.py:2267`):
1. Compute `now`, derive `source_hour = f"H{now.hour:02d}"`.
2. **Skip if `not is_gc_market_open(now)`** (weekends/holidays/maintenance break). Log the skip.
3. `orchestrator.invalidate_live_specialist_bias(source_hour)`.
4. `build = await specialist_shadow_orchestrator.generate_specialist_live_bias(active_instrument, source_hour=source_hour, session=..., monitoring=...)`.
5. `brief_id = await _publish_market_brief_result(build.brief_result, killzone_name=source_hour, trigger_source=f"hourly:{source_hour}", ...)` — reuses broadcast/persist as-is; the `killzone_name=` arg receives the hour label.
6. If `brief_id is not None: orchestrator.install_live_specialist_bias(build.snapshot)`.
7. Record `brief_generation_lock` already serializes; reuse it.

### 2b. Session-open brief (the 24th, for the winter 23:00 gap) — paired DST/STD crons
Mirror the existing `reset_svi_session` pattern (`main.py:2887-2888`). GC opens ~22:00 UTC in summer (DST) / ~23:00 UTC in winter:
```python
scheduler.add_cron_job(generate_session_open_brief, hour=22, minute=0, job_id="session_open_brief_dst")
scheduler.add_cron_job(generate_session_open_brief, hour=23, minute=0, job_id="session_open_brief_std")
```
`generate_session_open_brief()`:
1. Read the hour off the job context (or infer DST match) — skip if `_is_dst_active(now)` doesn't match the job's hour.
2. Skip if `not is_gc_market_open(now)`.
3. Call into the shared brief-generation core with `source_hour="H_OPEN"`.
4. A `_last_brief_at` timestamp guard inside the shared core (skip if a brief was generated in the last ~5 min) dedups against the 22:00 summer hourly slot.

### 2c. Disconnect pre-killzone scheduling
- Delete the `schedule_pre_killzone_briefs` cron (`main.py:3161-3166`) and the `_periodic_brief_rebuild_and_audit` interval (`main.py:3172-3176`).
- Delete the startup `schedule_pre_killzone_briefs()` call (`main.py:4515`).
- Leave defined as shadow: `generate_pre_killzone_brief`, `schedule_pre_killzone_briefs`, `_pre_killzone_*` helpers, `_killzone_brief_already_generated`, `_catch_up_brief_for_killzone`, `_on_pre_killzone_brief_missed`, `rebuild_pre_killzone_brief_jobs` (`briefs/scheduling.py`), `get_pre_killzone_brief_runs` (`killzones/scheduler.py`).

### 2d. Startup brief (`main.py` `run_startup_recovery` area)
Add: on startup, if no current-session brief exists (`_live_specialist_bias_is_current` false), call the shared brief-generation core once so the 10-min signal loop has a snapshot from the start.

### 2e. Reroute the manual trigger (the `brief_now.txt` path)
`manual_brief_trigger_loop` (`main.py:2430`) currently calls `generate_market_brief(killzone_name="MANUAL", ...)` — the **plain** path, which would produce a panel-free brief inconsistent with the live snapshot. Reroute it to the shared specialist/hourly core (e.g. `generate_hourly_brief(source_hour="MANUAL")` or a thin wrapper), so a manual brief is panel-constrained and installs a fresh snapshot just like an hourly one.

---

## Change 3 — Killzone disconnection (shadow) + ripple handling

### 3a. Freeze `killzone_monitor` (`main.py:4735`)
Don't start `kz_monitor_task`. This stops:
- `KillzoneActivated/Deactivated` events
- `delta.reset_killzone()` / `delta.clear_killzone_name()` calls
- `uoa_signal_provider.set_killzone_active(...)` calls

### 3b. Keep per-session delta-CVD resets (the ripple you chose to handle)
Add a paired DST/STD session-open cron that resets delta CVD (mirrors svi):
```python
scheduler.add_cron_job(reset_delta_session, hour=22, minute=1, job_id="delta_reset_dst")
scheduler.add_cron_job(reset_delta_session, hour=23, minute=1, job_id="delta_reset_std")
```
`reset_delta_session()`: DST-gated; calls a new minimal `delta.reset_session()` on `src/booksmart/indicators/delta/tracker.py`. Avoid reusing the killzone-named methods (`reset_killzone`/`clear_killzone_name`) to keep the semantics clear; the new method resets `_killzone_cvd` and clears `_killzone_name` to a session sentinel.

### 3c. Re-gate signal policy on market-open (`src/booksmart/signals/policy.py`)
`SignalLoopPolicy.evaluate` (`41-59`) returns `outside_killzone` when `current_killzone is None`. Re-gate on `is_gc_market_open(now)`:
- GC closed → `should_generate=False, reason="market_closed"`.
- GC open → `should_generate=True, reason="ready"`.
Drop the killzone-keyed slot counting or re-key it on date+hour. (`specialist_live_signal_loop` already has its own market-open skip at `main.py:3933`; align both.)

### 3d. Prompt context for the killzone freeze
- `src/booksmart/ai/context_engine.py:179-184` — `context["killzone"]` is injected only inside `if self.killzone_scheduler:`; `context["session"]` is injected in the same block. **Verified:** keep `context["session"]` (clock-based, stays fresh); drop `context["killzone"]` (or leave the scheduler wired but rely on `get_current_killzone()` returning `None` outside zones — see decision below).
- `src/booksmart/ai/prompt_builder.py:1504` reads `kz_name = killzone.get("name", "Unknown") if killzone else "Unknown"`. **Verified safe on `None`** — `.get(..., "Unknown")` with a falsy guard means it renders `"Unknown"`, no KeyError. No code change required here for correctness. The `<frame>` header will just show `session_now: NEW_YORK (Unknown)` — acceptable, or we can pass the hour label through instead.
- Specialist `adapters.py:221-285` reads `killzone_cvd` from delta state — that field is now **session-reset** rather than killzone-reset (4e), so the read still works; semantics shift from per-killzone to per-session (acceptable, arguably better). **No code change required.**

**Decision (revised):** because `_format_frame` is already `None`-safe and the adapters read delta state directly (not `context["killzone"]`), the lowest-risk move is to **leave `context_engine` injecting `context["killzone"]` as it does today** (`get_current_killzone()` returns `None` outside zones) rather than surgically removing the injection. This avoids touching `context_engine` and keeps the frame's session rendering working. Only `context["session"]` matters for attribution and it's unaffected. (If we want the hour label in the frame, that's a separate cosmetic enhancement.)

### 3e. UOA provider — ALL severities fire (incl. MEDIUM)
`UOASignalProvider._is_killzone_active` defaults to `False` (`signal_provider.py:92`). `_should_alert` (`signal_provider.py:163-182`) gates **MEDIUM** alerts on `_is_killzone_active` when `_killzone_filter=True`; EXTREME/HIGH always fire.

**Decision (round 2): fire all UOA alerts, including MEDIUM.** Construct `UOASignalProvider(..., killzone_filter=False)` so MEDIUM alerts pass unconditionally. This retires the killzone-gating cleanly. (Alternative — `set_killzone_active(True)` at startup — leaves dead killzone state around; not preferred.)

Also: the UOA engine polling cadence (`options/engine.py:785-792`) currently switches 30s-in-killzone vs 30min-otherwise via `is_in_killzone()`. Once `killzone_monitor` is frozen it falls back to 30min always — acceptable, but the killzone-naming should be cleaned up later. Verify no unexpected behaviour at construction.

### 3f. Leave working as-is (low risk — verified)
- DB schema columns (`killzone`, `killzone_slot_number` in repository/attempts/level_reactions/brief_failures/core.models) — nullable label columns, unaffected.
- `killzones/scheduler.py` `KILLZONES` dict, `Killzone` enum, `KillzoneActivated/Deactivated` types, `killzone_monitor` fn, `_killzone_brief_already_generated` — all stay defined as shadow, just unwired.

---

## Change 4 — Group briefs + signals into sessions (ASIA / SYD / LON / NY)

**Goal (round 2):** each hourly brief and each signal is attributed to its trading session. This replaces killzone identity with session identity for display, grouping, recap boundaries, and CVD resets. The session is derived purely from UTC clock time (as today), independent of killzones.

### 4a. Current state (verified)
- `KillzoneScheduler.get_current_session` (`killzones/scheduler.py:309-319`) returns one of `"ASIA"` / `"LONDON"` / `"NEW_YORK"` / `"OFF_HOURS"` from bare UTC clock windows. Note the gaps: 00:00-01:00, 05:00-06:00, 21:00-00:00 fall to `OFF_HOURS`.
- **No `Session` enum exists** — values are bare string literals scattered across 4 files.
- **SYD / Sydney does NOT exist anywhere** in the codebase (only Rithmic gateway hostnames). Adding it is greenfield.
- `resolve_brief_session` (`briefs/formatting.py:18-40`) and `session_abbrev` (`signals/signal_code.py:22-45`) both derive session from killzone-NAME prefix (ASIA1→ASIA, NY3→NEW_YORK). With killzones gone, these need to derive from clock time instead.
- `SIGNAL_CODE_RE` (`signal_code.py:19`) pins legal abbreviations: `^\d{6}(ASIA|LON|NY|OFF)\d+$` — adding `SYD` requires editing this regex or SYD codes fail validation.
- `prompt_builder._format_previous_session` label map (`prompt_builder.py:456-461`) hardcodes `{"ASIA":"Asia","LONDON":"London","NEW_YORK":"New York","OFF_HOURS":"Off-Hours"}`.
- `market_briefs.session` column exists (`briefs/repository.py:26`) — written but never queried by session.
- Session transitions are detected by the `killzone_monitor` poll loop (`main.py:4155-4220`) calling `context_engine.on_session_change` → `capture_session_snapshot` (the previous-session recap source).

### 4b. Researched session windows (UTC) — the real FX/gold session times

Sources: Investopedia (3-session system), BabyPips (4-session forex hours), FXStreet (gold market hours), TMGM (gold 24h), CME Globex open times. Standard convention:

| Session | Local market | UTC window (standard convention) |
|---|---|---|
| **SYD** (Sydney) | Sydney open | ~21:00 – 06:00 (overlaps Tokyo) |
| **ASIA** (Tokyo) | Tokyo open | ~00:00 – 09:00 |
| **LON** (London) | London open | ~07:00 – 16:00 |
| **NY** (New York / COMEX) | NY open | ~13:00 – 22:00 |

**Critical reconciliation with GC's actual hours** (`core/market_hours.py`, verified):
- GC trades ~23h/day, **open 18:00 ET → close 17:00 ET next day** (≈ 22:00 UTC DST / 23:00 UTC standard), with a daily 17:00–18:00 ET maintenance break, closed Saturdays + CME holidays.
- So GC's live window is essentially **~22:00 UTC → ~21:00 UTC next day**. Sessions are about *which geographic liquidity pool is dominant while GC trades*, not when those local markets independently open.

**Proposed GC-aware attribution** (rounding to clean hour boundaries, DST-stable in UTC):

| Session | UTC window | Rationale |
|---|---|---|
| **SYD** | 21:00 – 00:00 | Sydney open; covers the GC session-open hour (22:00/23:00 UTC) |
| **ASIA** | 00:00 – 07:00 | Tokyo dominance after midnight UTC |
| **LON** | 07:00 – 13:00 | London pre-open through NY pre-open |
| **NY** | 13:00 – 21:00 | New York / COMEX core (GC's home session) |

This is **continuous 24h, no OFF_HOURS band** — every hour maps to exactly one session. Boundaries chosen at clean UTC hours aligned to the standard session conventions, biased so the NY session (GC's home, highest liquidity) spans the US trading day. **These are proposed; confirm before implementation.** Note sessions are DST-stable in UTC (the underlying local markets shift, but the UTC buckets are fixed — same approach as the existing `get_current_session`).

**Edge case — the CME/COMEX daily maintenance break.** The break is 17:00–18:00 ET (source: `core/market_hours.py`, `daily_break_start=17:00`/`daily_break_end=18:00`). In UTC this is **DST-dependent**:
- **Summer (EDT, UTC−4):** 21:00–22:00 UTC (= **23:00–00:00 Harare** / UTC+2) ← current
- **Winter (EST, UTC−5):** 22:00–23:00 UTC (= 00:00–01:00 Harare)

GC reopens at the end of the break — i.e. **session open = 22:00 UTC (summer) / 23:00 UTC (winter)** (`_current_gc_session_open`, `main.py:193`). The break lands at the **start of the SYD window** (21:00 UTC): in summer the 21:00 hourly brief skips (GC closed), and the first *live* SYD brief is the session-open brief at 22:00 UTC. During the break `is_gc_market_open()` is false, so hourly briefs + signals skip anyway (Change 2a/3c); the session label for the closed hour is still computed (SYD) but no brief/signal is produced — no special handling needed. The break's DST drift is absorbed by the `is_gc_market_open()` gate (which converts to ET internally), so the UTC-stable session buckets stay correct year-round.

### 4c. Edit surface for the 4-session model
1. **`killzones/scheduler.py:309-319`** (`get_current_session`) — replace the window table with the 4-session model. Returns `SYD/ASIA/LON/NY` (drop the full-name `LONDON`/`NEW_YORK`? or keep mapping — see open question below).
2. **`briefs/formatting.py:18-40`** (`resolve_brief_session`) — re-derive from clock time (since killzone-name prefixes are gone), or just delegate to `get_current_session`.
3. **`signals/signal_code.py:19`** (`SIGNAL_CODE_RE`) — add `SYD` to the regex: `^\d{6}(ASIA|SYD|LON|NY|OFF)\d+$`.
4. **`signals/signal_code.py:22-45`** (`session_abbrev`) — add `SYD` branch.
5. **`prompt_builder.py:456-461`** (label map) — add `"SYD": "Sydney"`.
6. **`indicators/liquidity/historical_levels.py:47`** (`_SESSION_GROUPS = ("ASIA","LON","NY")`) — **DO NOT add `"SYD"`.** Verified: `_SESSION_GROUPS` drives `session_group_window_utc(group, d)`, which looks up killzones by prefix in the `KILLZONES` dict. There is no SYD killzone, so adding `"SYD"` raises `ValueError("unknown killzone group: 'SYD'")`. Historical-levels recompute stays on the 3 groups it has killzone data for. (Adding SYD there would require also adding synthetic SYD killzones — out of scope.)

### 4d. Session-transition detection without `killzone_monitor`
Since `killzone_monitor` is frozen (3a), its session-transition detection (which drives `context_engine.on_session_change` → `capture_session_snapshot` → the previous-session recap) stops. **The previous-session recap breaks unless we re-host it.**

Two options (confirm preference):
- **Lightweight session loop** (recommended): a small async task polling `get_current_session()` every ~30-60s, calling `context_engine.on_session_change(...)` on a change. Mirrors what `killzone_monitor` did for sessions, minus all the killzone/event/CVD-reset baggage. Also hosts the per-session delta-CVD reset (4e).
- Reuse the existing `specialist_live_signal_loop`'s tick to detect session change inline (no new task). Less clean — couples session detection to the signal cadence.

### 4e. Per-session delta-CVD reset (supersedes Change 3b)
With a proper session model, the delta-CVD reset (originally Change 3b's paired DST/STD crons) becomes **session-boundary-driven** instead: the new session loop (4d) calls `delta.reset_session()` on each session transition (SYD→ASIA→LON→NY). This is cleaner than fixed-hour crons and aligns CVD scope with the session attribution. `reset_session()` already exists on `DeltaTracker` (`delta/tracker.py:325-349` — zeros session + killzone CVD).

> Note: the field is still *named* `killzone_cvd` in delta state and read by `specialists/adapters.py:221-285`. Renaming that field is deferred (out of scope); it just now resets per-session rather than per-killzone.

### 4f. What each brief/signal carries
- **Brief:** `source_hour` (e.g. `H14`) stays as the trigger identity; the **session** is computed at generation time and stored in the existing `market_briefs.session` column. The session label renders in the `<frame>` header via `session_now`.
- **Signal:** session is embedded in `signal_code` (`DDMMYY` + abbrev + seq, e.g. `260626NY1`) via `session_abbrev`, as today.

### 4g. Decisions confirmed (round 2)
- **Naming:** canonical full name `SYDNEY` with abbrev `SYD` — matches the existing `LONDON`/`LON`, `NEW_YORK`/`NY` pattern. (Confirmed.)
- **Continuous 24h:** yes, no OFF_HOURS band — every hour attributed. (Confirmed.)
- **Session windows:** proposed in 4b (SYD 21:00–00:00, ASIA 00:00–07:00, LON 07:00–13:00, NY 13:00–21:00 UTC) — **confirm these boundaries before implementation.** They're researched and GC-aware but a judgment call on where to draw the lines.

---

## Change 5 — Keep retry-3 + backup-model downgrade (only go dark when fully exhausted)

**Goal (round 2):** the no-silent-fallback contract holds, but we only "go dark" after the full retry+backup chain is exhausted. **This machinery already exists** — no new construction needed.

### 5a. Current state (verified)
- `_generate_text_with_fallback` (`orchestrator.py:512-589`) is the **single shared engine** for brief, micro/signal, veto, weekly, AND specialist calls. It iterates an attempt chain.
- **Retry count:** `1 + PRIMARY_RETRIES` = **3 primary attempts** (`PRIMARY_RETRIES=2`, `orchestrator.py:236`, applied at `:414`). Specialists are capped to 1 (`_SPECIALIST_MAX_ATTEMPTS`, `runtime.py:65`) — that cap should be revisited.
- **Downgrade to backup:** yes. `_build_attempt_chain` (`orchestrator.py:376-453`) appends (a) configured `*_fallback_models` CSV slugs, (b) hardcoded `PROVIDER_ALT_MODELS` (`:239-247` — e.g. deepseek→v4-pro/v4-flash/chat), (c) `CROSS_PROVIDER_FALLBACK` (Claude→DeepSeek).
- **Provider layer does NOT retry** — `DeepSeekProvider`/`OpenRouterProvider` `generate()` are single-shot POSTs (`providers.py:361, 417`); all retry is orchestrator-level.
- **On successful downgrade:** `fallback_alert` is stamped (`orchestrator.py:562-567`) and surfaced to operators via `_broadcast_brief_fallback_alert_if_needed` / `_broadcast_macro_fallback_alert_if_needed` (`main.py:1967, 1989`).
- **On full exhaustion:** chain raises `RuntimeError` (`:584-589`) → caller returns `None` (brief: `:1244`; signal: outer `except` `:1010`) → main.py logs + `record_brief_failure` + **skips the slot silently**.

### 5b. What to keep / confirm (no construction needed)
- Keep `PRIMARY_RETRIES=2` (3-attempt primary) and the `_fallback_models` chain as-is.
- **Confirm `AI_BRIEF_FALLBACK_MODELS` is populated** in `.env`/`.env.example` — it defaults to `""` (`config.py:157`), so brief's only backups today are the hardcoded deepseek alternates. If you want explicit backup slugs for brief, set this. (Specialist already has a default: `specialist_fallback_models = "deepseek/deepseek-v4-flash"`.)
- **Revisit `_SPECIALIST_MAX_ATTEMPTS=1`** (`runtime.py:65`). Specialists currently get only 1 primary attempt with no orchestrator-level retry. **Decision (round 2): match retry-3.** Since the specialist panel now drives *both* macro and micro, raise `_SPECIALIST_MAX_ATTEMPTS` so the panel gets the full retry+backup chain like brief and signal do. (Confirmed — removes the single-attempt cap so the panel benefits from the same resilience.)

### 5c. Refined "go dark" semantics
With retry+backup preserved, the freshness-TTL consequence (Change "Freshness TTL") is softened: an hourly brief only goes dark when the **entire** chain (3 primary + all backups) fails for that hour. The next hourly slot retries fresh. Each 10-min signal slot within that dark hour skips with no AI call (no silent fallback to a plain brief). This is the accepted contract.

---

## Freshness TTL (judgment call)

Tighten `_live_specialist_bias_is_current` (`main.py:273`) to require the snapshot be **≤ 75 min old** in addition to the existing `generated_at >= session_open` check. (75 min, not the `specialist_refresh_seconds` config value of 300s — a 5-min TTL would make every hourly brief stale within minutes. 75 min lets a brief generated at HH:00 stay valid through the HH:10/20/.../50 slots and the (HH+1):00 generation before being superseded.)

**Consequence (accepted, softened by Change 5):** if an hourly brief generation fails its **full** retry+backup chain (provider down across all backups), all signal slots skip until the next hour's fresh retry — this is the no-silent-fallback contract. Within an hour, the retry-3 + backup chain runs first (Change 5); only total exhaustion causes the dark hour.

---

## Files touched (summary)

| File | Change |
|---|---|
| `src/booksmart/config.py` | Delete `specialist_enabled`, `specialist_live` (keep the `specialist_*` model/provider fields) |
| `src/booksmart/main.py` | Collapse loop dispatch (`4743`); new `generate_hourly_brief` + session-open cron; disconnect pre-killzone scheduling (`3161-3176`, `4515`); disconnect `killzone_monitor` task (`4735`); disconnect shadow tasks (`4748-4778`); pass hour label as `source_killzone` at call site; startup brief; reroute manual trigger; tighten freshness TTL; keep but re-gate the slug probe (`1816`); construct specialist orchestrator unconditionally (`1739`); **new session-transition loop** (Change 4d) |
| `src/booksmart/ai/orchestrator.py` | No signature changes. Specialist orchestrator constructed unconditionally from main.py. |
| `src/booksmart/signals/policy.py` | Re-gate `evaluate` on `is_gc_market_open` |
| `src/booksmart/ai/context_engine.py` | **No change** (leave `context["killzone"]` injection as-is; `get_current_killzone()` returns `None` outside zones, `_format_frame` is `None`-safe) |
| `src/booksmart/ai/prompt_builder.py` | Add `SYDNEY`/`SYD` to `_format_previous_session` label map (Change 4c.5). No killzone guard needed (`_format_frame` already `None`-safe). |
| `src/booksmart/indicators/delta/tracker.py` | **No change** — reuse existing `reset_session()` (`325`) from the new session loop |
| `src/booksmart/options/uoa/signal_provider.py` | Construct with `killzone_filter=False` (Change 3e) |
| `src/booksmart/killzones/scheduler.py` | `get_current_session` (`309`) → 4-session model SYDNEY/ASIA/LONDON/NEW_YORK (Change 4c.1) |
| `src/booksmart/briefs/formatting.py` | Add `SYDNEY` branch to `resolve_brief_session` (`18`) (Change 4c.2) |
| `src/booksmart/signals/signal_code.py` | Add `SYD` to `SIGNAL_CODE_RE` (`19`) + `session_abbrev` (`22`) (Change 4c.3-4) |
| `src/booksmart/indicators/liquidity/historical_levels.py` | **No change** — adding SYD to `_SESSION_GROUPS` would crash `session_group_window_utc` (no SYD killzone). Deliberate skip. |
| `src/booksmart/ai/specialists/runtime.py` | Raise `_SPECIALIST_MAX_ATTEMPTS` (Change 5b) |
| `.gitignore` | Add `!docs/archive/specialist-always-on-hourly-briefs.md` exception (this file is otherwise gitignored under `docs/*`) |

**Key revisions from the verification pass:** (1) no `source_killzone` rename — feed the hour label into the existing field; (2) no `context_engine` or `prompt_builder._format_frame` changes — both are already `None`-safe; (3) no `delta/tracker.py` change — reuse `reset_session()`; (4) keep the slug probe but make it FATAL unconditionally; (5) no new retry/fallback code — Change 5 reuses `_generate_text_with_fallback` as-is.

Left as **shadow** (defined, unwired): `generate_market_brief`, `generate_pre_killzone_brief`, `schedule_pre_killzone_briefs`, `_pre_killzone_*`, `specialist_shadow_loop`, `legacy_killzone_shadow_loop`, `killzone_monitor`, `killzones/scheduler.py` schedule fns + `KILLZONES` dict, `briefs/scheduling.py`, `Killzone`/`KillzoneActivated/Deactivated` types, `_killzone_brief_already_generated`, `signal_generation_loop`.

---

## Testing

- `python -m pytest tests -q` — focus on `tests/ai/test_specialist_*`, `tests/test_specialist_live_runtime.py`, `tests/test_config_specialist_live.py`. These will need updating: remove the flag-gated branches and the two-flag assumption.
- New unit tests:
  - Hourly schedule produces 23 runs/day, skipping closed hours.
  - Session-open DST/STD gating fires the right slot.
  - Freshness TTL rejects a >1h-old snapshot.
  - Signal policy returns `market_closed` when GC closed, `ready` when open.
- `python -m ruff check src scripts tests`.
- Manual: drop a `brief_now.txt` to confirm the manual trigger now produces a **panel-constrained** brief and installs a fresh snapshot.

---

## Out of scope / deferred (flag for later)

- Renaming the DB column `killzone` → keeps storing labels; a real schema rename is a separate migration.
- `session_abbrev` / `resolve_brief_session` ASIA/LON/NY prefix handling for hour labels.
- Hourly **shadow-compare** A/B runs (the old `specialist_shadow_loop` cadence) — not requested; shadow loop stays disconnected.

---

## Session-open timing (reference)

GC session open in UTC (`_current_gc_session_open`, `main.py:183-199`); break from `core/market_hours.py` (17:00–18:00 ET):
- **Summer (EDT, UTC−4):** maintenance break **21:00–22:00 UTC** (= 23:00–00:00 Harare); session reopens **22:00 UTC**.
- **Winter (EST, UTC−5):** maintenance break **22:00–23:00 UTC** (= 00:00–01:00 Harare); session reopens **23:00 UTC**.
- Saturdays closed; CME holidays closed (`core/market_hours.CME_HOLIDAYS_2026`).

The hourly window 00:00–22:00 + the session-open brief covers the full GC session including the winter 23:00 open. The break is DST-dependent in UTC; `is_gc_market_open()` converts to ET internally so the gate stays correct year-round.

---

## Changelog

- **2026-06-26** — Plan approved. All open risks resolved (UOA MEDIUM-alert silencing → `killzone_filter=False`; manual trigger reroute → specialist core; provider-outage signal-dark → accepted).
- **2026-06-26 (round 2)** — Three refinements: (1) all UOA severities fire incl. MEDIUM; (2) briefs + signals grouped into a 4-session SYDNEY/ASIA/LONDON/NEW_YORK model (Change 4 — SYDNEY is greenfield); (3) retry-3 + backup-model downgrade is kept (Change 5 — machinery already exists in `_generate_text_with_fallback`, no new construction). Session windows researched (SYD 21:00, ASIA 00:00, LON 07:00, NY 13:00 UTC — continuous 24h), `SYDNEY`/`SYD` naming confirmed, continuous-24h confirmed, specialist retry-3 confirmed. Remaining: confirm exact session-window boundaries (4b).
- **2026-06-26 (verification pass)** — Every load-bearing claim checked against source. Five overstatements corrected to minimize diff under the "no logic change unless bug" rule: (1) **no `source_killzone` rename** — feed hour label into existing field; (2) **no `context_engine` change** — injection is already `None`-safe via `if self.killzone_scheduler`; (3) **no `prompt_builder._format_frame` change** — `.get("name", "Unknown")` is `None`-safe, no KeyError; (4) **no `delta/tracker.py` change** — `reset_session()` already exists (`325`); (5) **keep the slug probe** (`main.py:1816`) but make unreachable slug FATAL unconditionally since specialists are now the sole bias source. Also corrected: the specialist-orchestrator construction guard (`1739`) depends on `signal_shadow_enabled` too, and the construction uses `brief_source=orchestrator` + `external_brief_cache=False` — keep the second orchestrator instance rather than fold onto prod. Signal-code `source_date_for` confirmed a pure function of `now` (no killzone dependency) — no change needed. Status: ready to implement.

# booksmart-data Sprint — Implementation Plan

**Version:** v1 · 2026-07-03
**Source of truth for findings:** `docs/archive/bridge-options-storage-improvement-plan.md` (52 verified findings: 22 CORROBORATED · 30 CONFIRMED; council report). This plan implements **all 52** plus the approved booksmart-data design and the specialist history lane.
**Builder:** Opus 4.8 @ xhigh effort, inside a Workflow, phases strictly sequential. Every design and architecture decision is **locked in this document** — the builder makes NO design decisions. Where a choice could exist, this plan has already made it.

---

## 0. Build protocol (read first, follow exactly)

### 0.1 Where the work lands
- Branch **`sprint/booksmart-data`** off `main` (7c375b0 line), built **in-place** in this repo (no worktree).
- **Auto-commit after each completed + verified phase** without asking. Commit messages: informational point-form body (what/why per bullet), **no AI attribution, no `Co-Authored-By`, no emoji footers**. Subject lines are given per phase.

### 0.2 Per-phase loop
1. Read the phase section **fully** before touching a file.
2. Implement exactly what the phase specifies. **No scope creep**: every changed line must trace to this plan.
3. Run the phase's **Verify** block. Fix until green.
4. Review pass: the workflow's per-phase reviewer (**Fable 5 @ xhigh**) reviews the phase diff — findings only; the implementer (Opus 4.8 @ xhigh) fixes real findings; **max 2 fix cycles**, then carry open findings forward in the summary.
5. Commit with the given message. Move to the next phase.
6. After ALL phases: ONE final adversarial pass over the whole sprint diff by **GPT-5.5 @ xhigh** (codex, read-only — findings only), each finding verified by **Fable 5 @ max**; verified findings are fixed by the implementer, then the §A acceptance gate runs.

### 0.3 Global hard rules
- **NEVER open any `.db` file with any tool** — sole exception: Phase 3's ETL reads a **copied** `options.db` offline with prod down, exactly as specified there.
- **No live/prod data access** anywhere else. **Docker is authorized wherever a phase needs it** (timescaledb service, scratch rehearsal container, staging soak, NATS + rithmic-bridge for Phase 6B) — the prod **app** container stays down except where a phase explicitly boots it (P6B.4 supervised recovery boot). Context (2026-07-03): the recent prod downtime was a temporary Rithmic data-access restriction, now lifted — live Rithmic connectivity for backfill (P6B) is available and sanctioned.
- **Prod-frozen surfaces:** `skills/trader_expert.md` and the prod orchestrator context path are UNTOUCHABLE. `tests/` byte-identical guard (`test_prod_orchestrator_unchanged`) must be green after **every** phase.
- **Killzones are scratched** as a concept. Never introduce killzone constructs; sessions (ASIA/LONDON/NY) exist. `flow_analyst` is removed — do not reference it.
- **Frontend is out of scope.** Backend + Telegram consumers only. Where a frontend/WS reader touches a migrated store, the plan says exactly what to repoint; change nothing else about it.
- Line numbers cited are from the audit (2026-07-03 tree). If a pointer has drifted, `grep` to relocate the exact construct — do **not** redesign around it.
- If a genuine blocker appears (missing file, contradicting reality), **stop the phase and report**; do not improvise a design.

### 0.4 Verification commands (canonical forms)
- Python tests: `.\venv\Scripts\python.exe -m pytest tests -q` (full) or the per-phase targeted paths. (If the venv python differs, use the project's established interpreter — the one prior sprints used.)
- Lint: `.\venv\Scripts\python.exe -m ruff check .`
- C# bridge: `dotnet test services/rithmic-bridge/tests/BookSmart.Tests/BookSmart.Tests.csproj`
- Migration rehearsal (new harness, built in Phase 1): `powershell -File scripts/test_migrations_timescale.ps1`
- Full-suite gates: end of Phases 4, 8, 9, 10, 12 run the FULL pytest suite; other phases run targeted paths listed in-phase.

### 0.5 New config/env keys introduced by this sprint (single source of truth)

| Settings field (src/booksmart/config.py) | Env var | Default | Introduced in |
|---|---|---|---|
| `ai_specialist_history_enabled` | `AI_SPECIALIST_HISTORY_ENABLED` | `False` | P8 |
| `ai_specialist_history_sessions` | `AI_SPECIALIST_HISTORY_SESSIONS` | `5` | P8 |
| `recorder_mbp_enabled` | `RECORDER_MBP_ENABLED` | `False` | P6 |
| `retention_delta_metrics_days` | `RETENTION_DELTA_METRICS_DAYS` | `30` | P6 |
| `retention_session_cvd_days` | `RETENTION_SESSION_CVD_DAYS` | `30` | P6 |
| `retention_svi_metrics_days` | `RETENTION_SVI_METRICS_DAYS` | `30` | P6 |
| `retention_bbo_days` (existing) | `RETENTION_BBO_DAYS` | change default `90` → `14` | P6 |
| `retention_options_strike_days` | `RETENTION_OPTIONS_STRIKE_DAYS` | `90` | P6 |
| `retention_staging_days` | `RETENTION_STAGING_DAYS` | `90` | P6 |
| `retention_attempt_blob_days` | `RETENTION_ATTEMPT_BLOB_DAYS` | `180` | P6 |
| `OptionsConfig.spot_stale_seconds` | `OPTIONS_SPOT_STALE_SECONDS` | `300` | P9 |
| — (C# RithmicConfig) | `RITHMIC_GATEWAYS` | unset → `[RITHMIC_GATEWAY]` | P10 |
| — (C# RithmicConfig) | `RITHMIC_HISTORY_SINGLE_OWNER` | `false` | P10 |
| — (host tools) | `BOOKSMART_RO_URL` | `postgresql://booksmart_ro:***@localhost:5432/booksmart` | P4 |
| — (backup) | `BACKUP_DIR` | `C:\booksmart-backups` (operator confirms in P0) | P6 |
| — (backup) | `BACKUP_RETENTION_DAYS` | `7` | P6 |
| `backfill_lookback_days` (existing knob, `backfill/orchestrator.py:663`) | `BACKFILL_LOOKBACK_DAYS` | `3` (default unchanged) — temporarily overridden during P6B.4 recovery boot, then reverted | P6B |

---

## 1. Locked decisions ledger

User-approved rulings (2026-07-03). The builder treats every row as immutable.

| # | Decision | Locked choice |
|---|---|---|
| 1 | Engine + placement | **Postgres schema `booksmart_data`** inside the existing `booksmart` TimescaleDB database, same Alembic chain (0014+), async writers. `options.db` retires entirely. Raw hypertables stay in `public`. |
| 2 | Cutover | **Cold cutover** during the prod-down window. No dual-write. |
| 3 | Write-only indicator tables | **CRUD with committed readers.** All indicator-output tables live; they gain typed READ APIs consumed by the specialist history lane (P8) + retention (P6). *(Planning lock: they physically STAY in the `public` schema — see §1.1 deviation D-a.)* |
| 4 | AI read path | **Live-primary intraday** + **committed historical augmentation for specialists** (async, prefetched, fail-open, flag-gated). Not a stale-fallback; storage never substitutes for live state. Micro/macro untouched. |
| 5 | Firehose retention | `delta_metrics`/`session_cvd`/`svi_metrics` → **14–30d bounded retention** (defaults 30d), registered in the reconcile job. **No downsampling this sprint.** |
| 6 | `mbp_snapshots` | **Off-by-default flag** (`RECORDER_MBP_ENABLED=false`) + retention default → 14d. |
| 7 | `bbo_quotes` | Retention default **90 → 14d** (env-tunable, reconcile-managed). |
| 8 | Compression vs backfill | `compress_after` for `trades` + `minute_bars` → **14 days** (> lookback 3d + margin). Deep backfill runs before compression catches up. |
| 9 | `data_coverage` keys | **Natural key** `(data_type, instrument, start_ts, source)` + ON CONFLICT DO UPDATE. Client negative-id scheme deleted. |
| 10 | booksmart_data retention | Calibration corpora long (signals/level_reactions 730d, attempts skeletons 365d), bulk aggressive (strike data 90d, staging 90d, attempt blobs 180d). Confirm vs P0 measurements within approved ranges only. |
| 11 | `options.db` endgame | Frozen archive 30d post-verification, then delete (+`-wal`/`-shm`). In-sprint: archive step only; deletion is a +30d operator follow-up. |
| 12 | Dormant drops | AG-2 (PG 0005 legacy `signals`/`signal_updates`/`signal_outcomes`/`rd_performance`), AG-3 (`liquidity_markers`,`max_liquidity_levels`), AG-4 (`absorption_at_levels`), AG-5 (dead `hedging_pressure.oi_shift_score`/`snapshot_id` columns — see D-e), AG-9 (`iceberg_evaluation_reports`) — **all dropped**, each `pg_dump`ed first + zero-use verified at execution. |
| 13 | `options_strike_data` | Archive-then-drop past retention (90d) + **convert to hypertable** keyed `fetched_at`. |
| 14 | Staging/attempt blobs | ETL do-not-migrate cutoff: staging_* rows > 90d skipped; attempt context blobs > **180d** migrated as skeletons (blob columns NULL). |
| 15 | OI-shift plumbing | **REVIVE**: new `booksmart_data.oi_daily` EOD OI baseline + real `oi_change_1d` + real `oi_shift_score` feeding the hedging composite + options specialist. Dead `options_daily_reference` is NOT migrated (AG-12); the six dead repo methods + skew pair are deleted. |
| 16 | `session_premium` | Gets a reader: rolling **premium ADV** as a secondary severity input for block-trade conviction + surfaced in UOA calibration. |
| 17 | `session_cvd` honesty | Buy/sell columns → nullable, writer writes NULL. Value-column semantics verified against the tracker's actual reset boundary and named/commented accordingly (P6). |
| 18 | Gateway failover | Implement `RITHMIC_GATEWAYS` ordered list + rotation (transport failures only), **default = current single gateway** until the user confirms alternate hostnames with Rithmic. |
| 19 | HISTORY_PLANT ownership | Mechanism shipped config-driven: `RITHMIC_HISTORY_SINGLE_OWNER` (default false = current behavior); rp_code-13-specific retry/backoff + structured status in ALL history-plant logins; misleading comment rewritten (verbatim text in §V). User confirms the real session budget with Rithmic separately. |
| 20 | Provenance top-up | Handled outside this plan (report provenance notes). No build impact. |
| 21 | Landing | Branch `sprint/booksmart-data`, in-place. |
| 22 | Scope | Single phased sprint: P0 measurement → storage foundation/cutover → integrity → retention → events → history lane → options batch → bridge batch → disposals → decommission. All 52 findings included. |
| 23 | `staging_*` naming | Keep names as-is through cutover. No rename this sprint. |

### 1.1 Planning-level locks and flagged deviations (user-visible)

- **D-a (deviation from the design chat, locked here):** the existing public indicator/event tables (`absorption_events`, `sweep_events`, `program_detections`, `liquidity_*`, `hedging_pressure`, `svi_alerts`, `uoa_events`, `large_trade_followthroughs`) **stay in `public`** rather than moving into `booksmart_data`. Rationale: `ALTER TABLE … SET SCHEMA` on live hypertables + model/raw-SQL churn adds cutover risk for zero functional gain — CRUD is satisfied by the new read APIs + retention regardless of schema placement; same-database joins make location cosmetic. `booksmart_data` = SQLite-migrated app-state + new tables.
- **D-b:** `seeded-oi-key-collision` fix lands in **Phase 9** (options batch), not the cutover phase — it is engine code independent of storage; report §3.5 step 3 sequencing is otherwise honored.
- **D-c:** `history-replay-cap-reported-complete` → **honest failure** (`status='truncated'` treated as failure, no coverage row, no pagination this sprint). Report allowed either; this is the smaller, safer change.
- **D-d:** CRUD "U" (outcome enrichment) is computed **at read time** by joining `public.minute_bars` — no materialized outcome columns, no update jobs this sprint.
- **D-e:** AG-5's dead `hedging_pressure` columns: `snapshot_id` is dropped; **`oi_shift_score` is NOT dropped** — decision 15 revives it with a real writer (P9). This supersedes the AG-5 wording for that one column.
- **D-f:** No retention is added to `minute_bars` (chart/backfill store, modest volume, keep-forever stands).
- **D-g:** Wave-2 history suites (delta, svi) are **explicitly deferred** until after the shadow A/B shows wave-1 history helps. Do not build them.
- **D-h:** The specialist registry is **7 keys** (`specialists/registry.py:29-37`) and no `key_levels.md` exists — the approved "key-levels" history ships inside the **liquidity** specialist's block (`level_reactions` outcomes), which owns levels. Wave 1 = liquidity, large_trades, buysell_program, options.
- **D-i:** The codex provenance top-up on the 8 Opus-fallback findings was stopped before completing; those findings stand as reported (report §6 flags the 4 Opus-on-Opus items). All are approved for build regardless; the flags remain in the report for audit honesty.
- **D-j (user-directed addition, 2026-07-03):** Rithmic data access is RESTORED (the recent prod downtime was a temporary access restriction, now lifted). The user directed: run every backfill that is now possible, and Docker is authorized wherever needed. This adds **Phase 6B — historical backfill**. Grounded capability facts (mapper-verified 2026-07-03): deep minute-bar history is backfillable via `scripts/backfill_minute_bars.py` (HISTORY_PLANT template-202 replays, UPSERT `source=history` — the proven June invocation); in-app `BackfillOrchestrator` (startup recovery, `main.py:2827+`) fills `minute_bar` gaps + **synthetic VP-derived trades** within `BACKFILL_LOOKBACK_DAYS` (default 3) and `maintain_daily_bars` keeps 30d of dailies; **bbo/mbp/real tick history is NOT backfillable** (Rithmic exposes no quote/tick replay — `_collect_unfillable_coverage_gaps` already treats these as warn-only) and historical OI has no source (AG-12 table is dead) — those gaps are recorded honestly, never fabricated.

---

## 2. Architecture overview (target state)

```
                                Postgres/TimescaleDB `booksmart` (single instance, pinned image)
                                ├── schema public              — raw tape + indicator event streams (unchanged home)
                                │     trades, bbo_quotes, minute_bars, options_trades, mbp_snapshots(gated),
                                │     daily_bars, data_coverage(natural key), delta_metrics*, session_cvd*,
                                │     svi_metrics*, svi_alerts, absorption_events, sweep_events,
                                │     program_detections, liquidity_*, hedging_pressure, uoa_events,
                                │     large_trade_alerts, large_trade_followthroughs, uoa_adv_state,
                                │     clusterer_checkpoints, volume_profile_snapshots, system_metrics
                                │     (* = bounded retention added this sprint)
                                └── schema booksmart_data      — app-state + new event tables (SQLite retired)
                                      signals, signal_events[NEW], signal_attempts, staging_signal_attempts,
                                      market_briefs, brief_failures, level_reactions,
                                      specialist_findings, fusion_panels, specialist_briefs, staging_*,
                                      staging_signals, options_snapshots, options_strike_data(hypertable),
                                      oi_daily[NEW], flow_absorption_events[NEW], uoa_alerts[NEW],
                                      ingest_loss_events[NEW]

  WRITE lanes: async PG repos (same module paths + function names as the SQLite repos, now async;
               enumerated await-site conversion in P2) + BatchWriter (commit-coupled coverage)
  READ lanes:  live in-memory get_state()  = intraday AI (UNCHANGED, hot path, zero DB reads)
               SpecialistHistoryProvider   = flag-gated <historical_context> blocks (prefetch, fail-open)
               boot rehydration / signal_lab / eval_* / Telegram digests = PG (host tools via booksmart_ro)
  BACKUP:      nightly pg_dump (booksmart_data + public minus raw hypertables), pruned, non-pgdata volume
```

---

## Phase 0 — Preflight + measurement

**Goal:** measured facts (row volumes, Timescale version, disk) that Phases 1/6 consume; green baseline.

**Steps:**
1. `git checkout -b sprint/booksmart-data` (from the current `main` tip).
2. Baseline: run full pytest + ruff + `dotnet test` (see §0.4). Record pass counts in the phase commit body. If the baseline is red, STOP and report.
3. Start ONLY the DB: `docker compose up -d timescaledb` (prod app stays down).
4. Write + run `scripts/phase0_measure.ps1` which:
   a. Captures Timescale version: `docker compose exec -T timescaledb psql -U booksmart -d booksmart -c "SELECT extversion FROM pg_extension WHERE extname='timescaledb'; SHOW server_version;"` → **this exact version is the pin Phase 1 uses.**
   b. Row counts + sizes for every `public` table: `SELECT relname, n_live_tup FROM pg_stat_user_tables ORDER BY n_live_tup DESC;` and `SELECT hypertable_name, pg_size_pretty(hypertable_size(format('%I.%I', hypertable_schema, hypertable_name)::regclass)) FROM timescaledb_information.hypertables;` plus `pg_total_relation_size` for the plain tables.
   c. Copies the SQLite file (prod is down): `Copy-Item D:\booksmart-data\options.db "$env:TEMP\options-copy.db"` and row-counts every table in the COPY via python stdlib `sqlite3` (`SELECT name FROM sqlite_master WHERE type='table'` then `COUNT(*)` each). **Never touch the original beyond the file copy.** Delete the copy afterward.
   d. Disk: `Get-PSDrive C,D | Select Name,Used,Free`.
5. Write results to `docs/archive/booksmart-data-phase0-measurements.md` (table form).
6. **Retention confirmation rule (locked):** the defaults in §0.5 stand unless a measured volume is >3× the audit's cadence-derived estimate, in which case pick the nearest bound of the approved range (delta/cvd/svi within 14–30d; strike data within 30–90d; bbo within 7–14d). Never leave an approved range; record any adjustment in the measurements doc.
7. Confirm `BACKUP_DIR` target (default `C:\booksmart-backups`) has ≥2 GB free; if not, note the alternative the operator must set and continue.

**Verify:** measurements doc exists with all four sections; baseline suites recorded green.
**Commit:** `Phase 0: booksmart-data preflight + volume measurements`

---

## Phase 1 — Schema foundation (alembic 0014, models, pin, migration harness)

**Goal:** the `booksmart_data` schema exists end-to-end (models → migration → rehearsed on a scratch Timescale container), image pinned, nothing behavioral changed.

### 1.1 Pin the Timescale image (`timescale-floating-tag`)
- `docker-compose.yml:64` `image: timescale/timescaledb:latest-pg16` → pin to the exact version measured in P0 (e.g. `timescale/timescaledb:2.XX.Y-pg16`). Same edit in `docker-compose.dev.yml` / `docker-compose.staging.yml` if they name the image.

### 1.2 New models module — `src/booksmart/core/booksmart_data_models.py`
- All classes on the **shared core `Base`** (`src/booksmart/core/database.py:29`), each with `__table_args__ = (..., {"schema": "booksmart_data"})`.
- Tables + exact columns: **§DDL below is normative** — implement it 1:1. Type mapping from the SQLite originals (`options/models.py`, `signals/repository.py`, `signals/attempts.py`, `signals/level_reactions.py`, `signals/brief_failures.py`, `briefs/repository.py` — pointer map in §DDL): `Integer` id PKs → `BigInteger` + `Identity()`; `String` timestamps/datetimes → `TIMESTAMPTZ`; JSON-as-TEXT (`payload`, `evidence_json`, `top_5_gex`, `bucket_metrics`, `raw`, `context_payload` stays `LargeBinary`) → `JSONB` except `context_payload` (gzip bytes → `BYTEA`); floats → `Numeric` only where the SQLite model used Numeric, else `Float`; booleans stay `Boolean`.
- Column names are carried **verbatim** from the SQLite models (killzone columns included — no semantic renames this sprint).
- Register: in `alembic/env.py` add `from booksmart.core import booksmart_data_models  # noqa: F401` next to the existing models import (env.py:13-18).

### 1.3 alembic 0014 — `alembic/versions/0014_booksmart_data_schema.py`
- `upgrade()`: `op.execute("CREATE SCHEMA IF NOT EXISTS booksmart_data")`, then explicit `op.create_table(..., schema="booksmart_data")` for every §DDL table (NO `create_all`), then:
  - `SELECT create_hypertable('booksmart_data.options_strike_data', 'fetched_at', chunk_time_interval => INTERVAL '7 days', migrate_data => true, if_not_exists => true);` (helper-style per 0013:105-113)
  - indexes exactly as §DDL lists.
- `down()`: drop tables in reverse dependency order, then `DROP SCHEMA IF EXISTS booksmart_data CASCADE` guarded to only run when empty of other objects.
- `alembic/env.py`: add `include_schemas=True` to BOTH `context.configure(...)` calls (offline + online); version table stays default (`public.alembic_version`). Keep the existing `include_object` filtering (env.py:32-38) — extend its managed-objects awareness only if autogenerate is later used; 0014 itself is hand-written.

### 1.4 Migration rehearsal harness (`migration-ddl-untested-against-timescale`)
- New `scripts/test_migrations_timescale.ps1`: starts a throwaway container of the **pinned** image on port 5439 with a scratch volume, exports `DATABASE_URL=postgresql+asyncpg://postgres:test@localhost:5439/postgres`, runs `alembic upgrade head`, asserts via psql: (a) every 0013/0014 hypertable exists in `timescaledb_information.hypertables`, (b) compression + retention policies present in `timescaledb_information.jobs`, (c) `booksmart_data` tables exist; then `alembic downgrade -1` + `alembic upgrade head` again (idempotence); tears the container down. Non-zero exit on any assertion failure.
- This harness is run in EVERY phase that adds a migration (P1, P5, P6, P11).

**Verify:** `powershell -File scripts/test_migrations_timescale.ps1` green · targeted pytest `tests/test_migration_0013.py` still green · ruff · full-suite spot: `-k "migration or models"`.
**Commit:** `Phase 1: booksmart_data schema (alembic 0014) + models + Timescale pin + migration rehearsal harness`
- Body bullets: schema tables created; hypertable options_strike_data; image pinned to measured version; harness added; env.py include_schemas.



## Phase 2 — Async booksmart_data repositories + all call sites (`retire-sqlite-app-state-for-postgres`, part 1)

**Goal:** every app-state repo is async-PG on the `booksmart_data` schema; every call site awaits it; tests green on an async in-memory fallback. After this phase the app no longer touches SQLite at runtime (data arrives in P3).

### 2.1 Session layer — new `src/booksmart/core/booksmart_data.py`
- `init_booksmart_data(database_url: str) -> None` — creates a dedicated async engine + `async_sessionmaker`. When the URL dialect is sqlite (tests), apply `execution_options(schema_translate_map={"booksmart_data": None})`; on PG, identity. `get_bd_session()` async contextmanager; `bd_ready() -> bool`.
- Degraded mode (locked): if init fails or was never called, every repo WRITE logs once per function and returns a benign default (`None`/`0`); READS return empty defaults. (Matches today's `postgres_ready=False` behavior — the app must boot with the DB down.)
- Add `aiosqlite` to dev/test dependencies; `psycopg2-binary` to runtime deps (sync read-only engines for host tools, P4).
- Tests: `tests/` conftest fixture `bd_session` that `init_booksmart_data("sqlite+aiosqlite://")` + creates the §DDL tables via `Base.metadata.create_all` (schema translated to None) and tears down.

### 2.2 Repo conversions (same module paths, same public names, now `async def`)
Rewrite in place; delete the SQLite model classes + `ensure_*_columns` helpers in these modules; import models from `core/booksmart_data_models.py`:
- `src/booksmart/signals/repository.py` — all functions listed in the pointer map (save_signal:66, update_signal_payload:86, get_latest_signal:126, load_active_signals:137, count_signals_for_session:186, list_signal_sessions:211, list_signals:246, get_signal_by_code:262, and every staging_* function through load_specialist_lineage:950). `reconstruct_emerging_ab_outcomes` + `summarize_staging_specialist_findings` become async and stream with `LIMIT`-batched queries instead of full-table loads (fixes the linear-growth readers noted in `options-sqlite-unbounded-no-purge`).
- `src/booksmart/signals/attempts.py` (record_attempt:217, summarize:300, list_attempts:388, get_attempt_context:418, record_staging_attempt:552, mark_last_staging_attempt_suppressed:643; `decompress_context` stays sync/pure).
- `src/booksmart/signals/level_reactions.py` (record_level_reaction:120, list_level_reactions:183).
- `src/booksmart/signals/brief_failures.py` (record_brief_failure:75, list_brief_failures:133).
- `src/booksmart/briefs/repository.py` (all 13 functions :90-:291). `BriefsBase` dies with this module's models.
- `src/booksmart/options/repository.py` — class `OptionsRepository` methods become async: keep ONLY `insert_snapshot_with_strikes`, `get_recent_snapshots`, `get_latest_snapshot`, `get_strikes_by_snapshot`. **Delete** the six dead methods (`insert_snapshot`, `insert_strike_data`, `get_previous_strike_data`, `get_daily_reference`, `upsert_daily_reference`, `get_snapshot_count`) and `purge_old_data` (retention replaces it) — per `dead-options-plumbing` + `options-sqlite-retention-dead`.

### 2.3 Call-site awaits (enumerated; then grep-sweep each function name to catch stragglers)
- `ai/orchestrator.py`: `_persist_signal_mutation` region 2710-2812 (save/update on stop/target transitions — now awaited async, killing the event-loop-blocking commit), staging saves :1973, cycle completion :1901/:2185, attempts recording, brief saves.
- `main.py`: startup block 1197-1199 — DELETE `init_sqlite()`/`create_options_tables()`/`create_briefs_tables()`; add `init_booksmart_data(settings.database_url)` right after `init_postgres` (:1191); the staging/specialist repo callables passed at 1849-1856 and 1916-1933 are now async — their consumers await them; `on_level_reaction` :3775 awaits `record_level_reaction`.
- `telegram/bot.py`: `_handle_signal_stats_command` :493 awaits `signal_attempts.summarize` (:532 call).
- `websocket/server.py`: `_send_latest_brief_on_connect` :658-663 awaits `get_latest_brief`; `list_signal_sessions` ws action :821 awaits.
- `options/engine.py`: refactor `_run_pipeline_blocking` (:795) to RETURN `(snapshot_data, strikes, timings)` without touching the repository; the awaiting caller in `run_stream` (:913) performs `await self.repository.insert_snapshot_with_strikes(...)` after `to_thread` returns. `run()` :168 awaits directly. `seed_oi_baseline` :709 becomes async (awaits the two repo reads); `backfill/seeder.py:497` awaits it directly (drop the `to_thread`).
- Sweep: `grep -n "save_signal(\|update_signal_payload(\|record_attempt(\|save_brief(\|record_brief_failure(\|record_level_reaction(\|list_signal_sessions(\|get_latest_brief(\|load_active_signals(\|count_signals_for_session(\|save_staging\|record_staging\|mark_specialist_cycle_complete(\|summarize(" src scripts` — every hit is either awaited or a P4 host-tool (leave those for P4).
- Update every affected test under `tests/signals`, `tests/ai`, `tests/options`, `tests/websocket` to async usage with the `bd_session` fixture (asyncio_mode=auto already set in pyproject).

**Verify:** `python -m pytest tests/signals tests/ai tests/options tests/websocket -q` green · `python -m pytest tests -q` FULL green (no SQLite runtime path remains imported by main) · ruff · `test_prod_orchestrator_unchanged` green.
**Commit:** `Phase 2: booksmart_data async repositories + call-site conversion (SQLite runtime path removed)`

---

## Phase 3 — One-time ETL options.db → booksmart_data + parity gate

**Goal:** all legacy app-state data lands in `booksmart_data`, verified, with the approved do-not-migrate filters.

**New `scripts/etl_options_db.py`** (stdlib `sqlite3` reader + async SQLAlchemy writer):
1. Preconditions (hard-fail otherwise): `--source` path exists; prod containers down (`docker compose ps` shows no running `booksmart` app); operator flag `--prod-is-down` passed. **Copy the file first** (`options.db` → `%TEMP%\etl-options-copy.db`) and read ONLY the copy (`file:...?mode=ro`).
2. Table map (source → target, all `booksmart_data.*`): `signals→signals`, `staging_signals→staging_signals`, `signal_attempts→signal_attempts`, `staging_signal_attempts→staging_signal_attempts`, `staging_specialist_findings`, `staging_fusion_panels`, `staging_market_briefs`, `market_briefs`, `brief_failures`, `level_reactions`, `options_snapshots`, `options_strike_data`. **NOT migrated:** `options_daily_reference` (AG-12).
3. Approved filters (locked): `staging_*` rows older than **90d** (by their created/generated timestamp column) are skipped; `signal_attempts`/`staging_signal_attempts` rows older than **180d** migrate with `context_payload=NULL` (skeletons; keep `context_payload_size_bytes`).
4. Preserve primary-key ids verbatim; after each table, `SELECT setval(pg_get_serial_sequence(...), max(id))`.
5. Type coercions: TEXT timestamps → aware UTC `TIMESTAMPTZ` (source strings are naive UTC — attach `timezone.utc`); JSON TEXT columns → parsed JSONB (on parse failure, wrap as `{"_raw": <text>}` and count it); gzip blobs pass through as bytea.
5b. **Type-validation quarantine (locked, 2026-07-04 ruling — resolves the Phase 3 data-integrity block):** before insert, validate each row's values against their target column types. Any row with a value that cannot be coerced to its target column's type (e.g. a non-timestamp string in a `TIMESTAMPTZ` column) is a **do-not-migrate 'quarantine' category**: do NOT insert it, and append it (source table, id, every source column value, and the failing column + reason) to `docs/archive/booksmart-data-etl-quarantine.md`. This rule is GENERAL — it applies to every table, not just the known instance. **Known instance:** `market_briefs` has **57 of 219** rows that are mis-filed `options_strike_data` records (`generated_at` ∈ {`call`,`put`}; `content`=snapshot_id, `killzone`=strike, `session`=expiration, `is_weekly`=a float) — those 57 quarantine, the **162 valid briefs migrate**. Do NOT attempt to re-file quarantined rows into another table (user ruling: quarantine + exclude, not recover). Log a one-line per-table quarantine count to stdout.
6. Parity gate — `scripts/verify_booksmart_data_parity.py`: per-table `(sqlite_count_after_filters_and_quarantine == pg_count)` — the SQLite source count EXCLUDES both the age-filtered rows (step 3) and the quarantined rows (step 5b), so parity compares only rows that were eligible to migrate (e.g. `market_briefs`: 162 == 162, not 219). The gate ALSO asserts, per table, `raw_source_count == migrated + age_filtered + quarantined` (nothing silently lost) and echoes the quarantine doc's per-table counts. Spot-check: latest `options_snapshots` row's `total_gex_vol`, `zero_gamma_strike`, `call_wall_strike` byte-equal; latest 3 `signals.signal_code` present. Writes `docs/archive/booksmart-data-etl-parity.md`. Non-zero exit on any mismatch.
7. Delete the temp copy.

**Verify:** run ETL + parity against the real file (prod is down — this is the sanctioned exception of §0.3); parity doc + quarantine doc (`docs/archive/booksmart-data-etl-quarantine.md`, whitelisted in `.gitignore`) committed; full pytest still green.
**Commit:** `Phase 3: options.db -> booksmart_data ETL + parity verification`

---

## Phase 4 — Cutover completion: host tools, read-only role, staging soak

**Goal:** every out-of-process reader points at PG; the stack soaks clean.

1. **Read-only role** — new `scripts/sql/booksmart_ro.sql`: `CREATE ROLE booksmart_ro LOGIN PASSWORD :'pw'; GRANT CONNECT ON DATABASE booksmart; GRANT USAGE ON SCHEMA public, booksmart_data; GRANT SELECT ON ALL TABLES IN SCHEMA public, booksmart_data; ALTER DEFAULT PRIVILEGES ... GRANT SELECT`. Apply via `docker compose exec -T timescaledb psql ... -f -`. Document `BOOKSMART_RO_URL` in `.env.example`.
2. **Host tools retarget** (sync SQLAlchemy engine on `BOOKSMART_RO_URL`, fallback `DATABASE_URL` swapped to `postgresql+psycopg2://`):
   - `signal_lab/tier_1_measure/replay_harness/loaders.py:18` `_connect_readonly` → returns a SQLAlchemy Connection; `load_attempts` :24 / `load_brief_failures` :70 rewritten to `text()` SQL against `booksmart_data.signal_attempts` / `booksmart_data.brief_failures` (same returned dict shape — runner/report untouched).
   - `signal_lab/tier_1_measure/reaction_calibration/reaction_calibration.py:210` connect → same pattern over `booksmart_data.level_reactions`.
   - `signal_lab/tier_1_measure/attempt_counter/inspect_attempts.py:76` and `inspect_attempts_context.py:277` → same.
   - `scripts/eval_macro_briefs.py:80-86` → RO engine over `booksmart_data.market_briefs` (env var renamed use: `BOOKSMART_RO_URL` first, keep old env as deprecated fallback warning).
   - `scripts/backfill_signal_codes.py:146-154` → async `booksmart_data` session (it mutates — uses `DATABASE_URL`, not the RO role) — or mark clearly `LEGACY: already executed 2026-06-16; retarget minimally` and convert.
   - `scripts/eval_signals.py` — no change (reads JSONL, mapper-verified).
   - All DEFAULT_DB constants pointing at `D:/booksmart-data/options.db` are replaced by the RO URL default.
3. **Env files:** `.env`, `.env.prod`, `.env.staging`, `.env.example` — remove `SQLITE_PATH`, add `BOOKSMART_RO_URL` placeholder. (`Settings.sqlite_path` field itself is deleted in P12.)
4. **Staging soak (locked gate):** `docker compose -p booksmart-staging -f docker-compose.staging.yml up -d timescaledb` → `run --rm booksmart alembic upgrade head` → boot the app container for ~120s → assert logs contain no tracebacks and contain the booksmart_data init line → `down`. 
5. WS brief-on-connect + `/signal_stats` are exercised by existing tests updated in P2; confirm both suites again here.

**Verify:** FULL pytest + ruff green · soak log criteria met (paste tail into commit body) · `git grep -l "options.db" src/` returns nothing outside comments/docs.
**Commit:** `Phase 4: cutover complete — host tools + WS on PG, read-only role, staging soak`



## Phase 5 — Ingest integrity (the critical fix): commit-coupled coverage, natural key, typed backfill, loss events

**Goal:** `data_coverage` can no longer lie; every loss is durable + alertable. Covers `coverage-ledger-not-coupled-to-committed-writes` (critical), `coverage-negative-id-scheme`, `backfill-type-blind-fill`, `history-replay-cap-reported-complete` (python side), `bbo-tie-first-write-wins`, `recorder-global-side-inference`.

### 5.1 Migration 0015 — `alembic/versions/0015_coverage_natural_key_uoa_identity.py`
- `data_coverage`: de-dupe existing rows (keep max `end_ts` per `(data_type, instrument, start_ts, source)` via a CTE delete), then `CREATE UNIQUE INDEX uq_data_coverage_natural ON data_coverage (data_type, instrument, start_ts, source);`
- `uoa_events` (for P9's `uoa-events-lack-source-identity`): `ADD COLUMN source_trade_id TEXT NULL`, `ADD COLUMN event_seq INTEGER NOT NULL DEFAULT 0`; extend the PK-equivalent uniqueness by creating `CREATE UNIQUE INDEX uq_uoa_events_identity ON uoa_events (ts, symbol, signal_type, event_seq);` (hypertable-compatible: includes the partition column).
- Run the P1 rehearsal harness.

### 5.2 BatchWriter — accepted/committed/loss contract (`recorder/batch_writer.py`)
- `add(table_key, row) -> bool` (:93): returns `False` on drop; on drop calls `self._on_loss(table_key, [row])` if set. New `add_threadsafe(...)` variant that defers the wake-event set via `loop.call_soon_threadsafe` (available for thread-context producers; currently none after P2's engine refactor — implement anyway, tested).
- New callbacks (constructor-injected, optional): `on_loss(table_key, rows: list[dict])` and `on_commit(table_key, min_ts, max_ts, count)`.
- `flush_once` (:146-167): on per-table success, compute the batch's min/max event-ts (per-table ts column map below) and call `on_commit`; on exception, call `on_loss(table_key, batch_rows)` in addition to `write_errors += 1`.
- Per-table ts column map (module const): `trades/bbo_quotes/mbp_snapshots/options_trades → "ts"`, `minute_bars → "timestamp"`, others → `None` (no coverage coupling).
- Replace `_write_coverage_updates` (:235-255) UPDATE-by-id with a natural-key upsert: `pg_insert(DataCoverageModel).values(...).on_conflict_do_update(index_elements=[data_type, instrument, start_ts, source], set_={end_ts: greatest(existing, excluded), updated_at: excluded})` — the `data_coverage_update` queue key now carries full natural-key rows.
- `bbo_quotes` conflict policy (`bbo-tie-first-write-wins`): in `_write_insert` (:202-232) add `bbo_quotes` to a per-table policy map using `on_conflict_do_update` over `(ts, instrument)` setting bid/ask/sizes; de-dupe same-PK rows within the batch first keeping the LAST (avoids "cannot affect row a second time").

### 5.3 CoverageTracker — committed-truth semantics (`recorder/coverage.py`)
- Delete the negative-id counter (:28-46) and id-keyed updates entirely.
- `record(...)` still handles interval OPEN/SPLIT decisions on row-ts (`_SPLIT_GAP_SECONDS` unchanged) but **only for rows `BatchWriter.add` accepted** (CaptureRecorder passes the bool through).
- `end_ts` advancement now comes ONLY from `on_commit`: tracker subscribes as the BatchWriter `on_commit` callback; per `(data_type, instrument)` it extends the open interval to the committed `max_ts` and enqueues the natural-key upsert row (30s throttle kept, keyed off committed ts).
- `on_loss` handler: force-close the open interval at the last COMMITTED ts, enqueue one `booksmart_data.ingest_loss_events` row via BatchWriter (`kind='overflow'|'flush_failure'`, `rows_lost`, `first_ts/last_ts` from the lost rows), and require a fresh accepted+committed row to re-open. (`ingest_loss_events` is in `_TABLES` from this phase.)
- `CaptureRecorder` (`recorder/capture.py`): thread the accept-bool (:137,:149,:176,:304); key the side-inference fields per instrument (`recorder-global-side-inference`, :74-78 → `dict[str, ...]`, `_infer_trade_side(symbol, price)` :311-325).

### 5.4 Backfill honesty (`backfill/orchestrator.py`)
- Typed fill (`backfill-type-blind-fill`): `fill()` (:149) keeps gaps typed end-to-end — `_merge_intervals` groups per `data_type`; `_fill_chunk` (:230-336) fetches/writes minute bars ONLY for `minute_bar` gaps and VP-synthetic trades ONLY for `trade` gaps; `_insert_backfill_coverage` (:470-500) writes coverage ONLY for the repaired type. Add trade-row-presence cross-check (`SELECT 1 FROM trades WHERE ts BETWEEN ... LIMIT 1`) before synthesizing trades — if live rows exist, log + skip synthesis for that sub-range. Synthetic rows stop stamping `aggressor_raw` (leave NULL).
- Truncation honesty (python side of `history-replay-cap-reported-complete`, D-c): `_require_chunk_status` accepts `complete|empty` and treats **`truncated`** (new bridge status, P10) as failure — no coverage row, structured warning log.
- Regression tests named in §T.

### 5.5 Monitoring + deploy gate (C-1 consumption)
- `monitoring/service.py`: `_collect_recorder_metric` (:396-420) additionally publishes `recorder.ingest_loss_rows` (count of loss rows enqueued since start, from a BatchWriter counter). Add threshold rule (pattern :92-98): `{"key": "recorder.ingest_loss_rows", "op": "delta_gt", "value": 0, "severity": "CRITICAL", "template": <§V.4 text>, "sustain": 0}`.
- `scripts/deploy.ps1` health gate (after :382 pass line): query `SELECT count(*) FROM booksmart_data.ingest_loss_events WHERE ts > now() - interval '10 minutes'` via `docker compose exec -T timescaledb psql -tA`; non-zero → `Write-Warning` (do NOT fail the deploy).

**Verify:** `python -m pytest tests/test_backfill_orchestrator.py tests/ -k "coverage or batch_writer or recorder or backfill" -q` green (incl. new tests §T) · migration harness green · full-suite spot `tests/e2e` · ruff.
**Commit:** `Phase 5: commit-coupled data_coverage + natural key, typed backfill, ingest_loss_events`

---

## Phase 6 — Retention, schema honesty, backups (migration 0016 + reconcile extension)

**Goal:** disk growth bounded everywhere; schema stops lying; nightly backups exist. Covers `delta-metrics-firehose-no-retention` (AG-8/DC-3), `bbo-retention-oversized` (AG-11), `mbp-snapshots-unconsumed` (AG-10/DC-9), `backfill-vs-compression-overlap` (DC-11), `schema-tells-lies` (the session_cvd half — 17A), `no-backup-story` (C-12), plus `booksmart_data` retention (decision 10).

### 6.1 Migration 0016 — `alembic/versions/0016_retention_honesty_compression.py`
- Retention policies (idempotent add): `delta_metrics` 30d, `session_cvd` 30d, `svi_metrics` 30d (values are the P0-confirmed defaults; read them from the settings defaults at migration authoring time, hard-coded in the migration with a comment — the reconcile job owns future drift).
- Compression window (`DC-11`): `remove_compression_policy` + `add_compression_policy` **14 days** for `trades` and `minute_bars` (0013 set 3d at :356-357 + retrofit list).
- `session_cvd` honesty (17A): `ALTER COLUMN session_buy_volume DROP NOT NULL`, same for `session_sell_volume`. Then verify the tracker's actual reset boundary: read `DeltaTracker`'s session/CVD reset logic — if the value column resets on the daily session boundary, add `COMMENT ON COLUMN session_cvd.session_cvd IS 'CVD reset at daily session boundary'` (adjust wording to the verified truth); if the semantics are anything else, rename the column to match via this migration. Writer change: `main.py:1102-1110` `_persist_delta_update` writes `None` for buy/sell instead of `0`.
- `mbp_snapshots` retention → 14d (policy replace).
- Rehearsal harness run.

### 6.2 Reconcile job extension (`main.py:625-684`)
- `_retention_policy_targets` additions: `("delta_metrics", settings.retention_delta_metrics_days)`, `("session_cvd", settings.retention_session_cvd_days)`, `("svi_metrics", settings.retention_svi_metrics_days)`, `("mbp_snapshots", settings.retention_mbp_days)` (already listed — default now 14), `("options_strike_data" [schema booksmart_data], settings.retention_options_strike_days)`. Teach the job schema-awareness: query `timescaledb_information.jobs` with the right `hypertable_schema` per entry (extend the tuple to `(schema, table, days)`).
- NEW plain-table DELETE prune in the same weekly job (non-hypertables can't take policies): table→(schema, ts_column, settings key) map — `public.absorption_events(timestamp)`, `public.sweep_events(timestamp)`, `public.program_detections(timestamp)`, `public.liquidity_dynamics/liquidity_regimes/liquidity_key_levels(timestamp)`, `public.hedging_pressure(timestamp)` → `retention_indicator_events_days` (365); `booksmart_data.signals/level_reactions(generated_at/created_at)` → 730d; `booksmart_data.signal_attempts(created_at)` → blob-strip at 180d (`UPDATE ... SET context_payload=NULL WHERE created_at < ...`) + row delete at 365d; `booksmart_data.staging_*` → `retention_staging_days` (90); `booksmart_data.market_briefs/brief_failures` → 365d/90d; `booksmart_data.flow_absorption_events/uoa_alerts` → 365d; `booksmart_data.ingest_loss_events/signal_events/oi_daily` → 180d/730d/730d. Batched deletes (`LIMIT 10_000` loops), logged counts.
- MBP capture gate (AG-10): new `Settings.recorder_mbp_enabled` (default `False`); `recorder/capture.py` subscribes `rithmic.mbp.>` and runs `_on_mbp_message`/`_emit_mbp_row` ONLY when enabled. `.env.prod` gets `RECORDER_MBP_ENABLED=false` explicitly.
- BBO default (AG-11): `Settings.retention_bbo_days` default `90` → `14` (config.py:424). Reconcile updates the live policy on next run.

### 6.3 Backups (C-12)
- New `scripts/pg_backup.ps1`: `docker compose exec -T timescaledb pg_dump -U booksmart -d booksmart -n booksmart_data -n public -T public.trades -T public.bbo_quotes -T public.mbp_snapshots -T public.options_trades -T public.delta_metrics -T public.session_cvd -T public.svi_metrics -T public.minute_bars | gzip > "$env:BACKUP_DIR\booksmart_$(Get-Date -Format yyyyMMdd_HHmm).sql.gz"`, then prune files older than `BACKUP_RETENTION_DAYS` (default 7). Fails loudly (non-zero) on empty output.
- Register: `schtasks /Create /SC DAILY /ST 03:17 /TN BookSmartPgBackup /TR "powershell -NoProfile -File <repo>\scripts\pg_backup.ps1"` — put the exact command in the script header + `docs/archive/booksmart-data-phase0-measurements.md` runbook section; actually registering the task is an operator step recorded in the commit body (the builder runs it once and verifies a dump lands).
- Restore runbook (10 lines) appended to the script header comment.

**Verify:** migration harness green · run the reconcile function once against the scratch container and assert `timescaledb_information.jobs` shows the new windows · run `pg_backup.ps1` once against the dev DB (nonzero-size gz lands, prune works) · targeted pytest `-k "retention or reconcile or delta_persist"` + full suite · ruff.
**Commit:** `Phase 6: bounded retention everywhere + session_cvd honesty + nightly pg_dump backups`



## Phase 6B — Historical backfill (restored data access; user-directed, D-j)

**Goal:** with Rithmic access restored, repair the outage-window data gap and deepen minute-bar history — using ONLY the existing, proven mechanisms. Runs strictly AFTER P5 (typed backfill + commit-coupled coverage are live) and P6 (compress_after widened to 14d), BEFORE P7+ (so the P7 calibration CLI and P8 history-lane verification have data under them). This is an operational phase: it connects to live Rithmic and writes to the live DB — that is its purpose and it is sanctioned (§0.3).

**Steps:**
1. **Preconditions:** P5 + P6 committed and green. `docker compose up -d timescaledb nats rithmic-bridge`; confirm from bridge logs that the Rithmic login succeeded (STREAMING/connected). If login fails → STOP the phase and report (access may still be restricted). Prod **app** container stays down except step 4.
2. **Measure the outage window:** via `docker compose exec -T timescaledb psql`, query `data_coverage` for `minute_bar` and `trade`: last continuous `end_ts` before the restriction began and first `start_ts` after it ended; plus per-day `minute_bars` counts over the last 90d. Record the window + counts in a new **"Backfill"** section of `docs/archive/booksmart-data-phase0-measurements.md`.
3. **Deep minute-bar backfill (operator script — proven invocation):**
   - Pause minute_bars compression first (backfill lands in chunks older than the compression window): `SELECT alter_job(job_id, scheduled => false) FROM timescaledb_information.jobs WHERE proc_name = 'policy_compression' AND hypertable_name = 'minute_bars';` (leave the `trades` job alone — this script writes no trades).
   - Run: `python scripts/backfill_minute_bars.py --symbols <contracts that were front month at any point in the past 3 months, plus current front + next — from P0 measurement; June exemplar: GCQ6,GCM6,GCJ6 pattern> --exchange COMEX --months 3 --chunk-days 7`. UPSERT `source=history` semantics make re-running over existing coverage safe.
   - Re-enable compression and recompress: `SELECT alter_job(job_id, scheduled => true) ...` (same predicate), then `CALL run_job(<job_id>);` once.
4. **In-app gap recovery (minute-bar gaps + synthetic VP trades + daily bars) — supervised boot:** startup recovery (`main.py:2827+`) is an app-boot path, so this step boots the real app once, supervised and time-boxed: set env override `BACKFILL_LOOKBACK_DAYS=<outage-window days + 2, capped at 14>` (default 3 is too small if the outage exceeded 3d) → `docker compose up -d booksmart` → watch logs for the "Startup recovery" stats line (gaps found, bars written, synthetic trades written) and let `maintain_daily_bars` complete → `docker compose stop booksmart` → REMOVE the override (default 3 returns). Locked bounds: synthetic-trade recovery beyond 14d is intentionally skipped — indicator seeding windows are ≤ 9h, so older synthetic trades have no consumer; minute bars beyond the cap are already covered by step 3. **Deferral alternative (operator's choice, record which):** set the override in `.env.prod` with a `# revert after first boot` comment and let the recovery run at the next real prod boot instead.
5. **Verify (psql, results into the measurements doc):** (a) per-day `minute_bars` counts across the outage window are ≈ the market-open minutes for each day (no day below ~90% of its open window); (b) `data_coverage` for `minute_bar` shows no intra-market-hours gap > 10 min over the last 90d; (c) `daily_bars` holds the last 30 trading days.
6. **Unfillable honesty:** `bbo`/`mbp`/real-tick gaps over the outage window CANNOT be backfilled (no Rithmic quote/tick replay — the coverage audit already classes these warn-only). Record the unfillable window explicitly in the measurements doc; `data_coverage` keeps showing the true gap — never fabricate coverage rows.
7. **OI note:** historical OI has no backfill source (AG-12's `options_daily_reference` is dead and unmigrated). `booksmart_data.oi_daily` fills FORWARD from P9's EOD job + `seed_oi_baseline`. Nothing to do here.

**Verify:** step 5 checks green · measurements doc "Backfill" section committed · compression job re-enabled (assert `scheduled=true` in `timescaledb_information.jobs`).
**Commit:** `Phase 6B: historical backfill after restored data access (deep minute bars + gap recovery)`



## Phase 7 — Event-persistence completion + their readers

**Goal:** the Telegram-only event streams become durable with working readers. Covers `signal-lifecycle-history-unpersisted` (C-7), `emitted-alerts-not-persisted` (C-8), plus the dead specialist-digest poster (nothing-unconsumed repair).

1. **`signal_events` writer** — new `_persist_signal_event` in `main.py` following the exemplar pattern (def like :1053-1059, subscribe grouped at :1112-1135, `SEEDING_ACTIVE`/writer-None guard): on `SignalUpdated` (class `core/types.py:630`; fields signal_id, update_type, timestamp, target_index, instrument, signal_type, confidence) → `batch_writer.add("signal_events", {...})`. `update_type` values observed: CONFIRMATION/INVALIDATION/TARGET_HIT/STOP_HIT/REVERSED. Add `signal_events` to `batch_writer._TABLES` with the new model. Belt-and-braces: in `ai/orchestrator.py` `check_signal_levels` (:2750-2795), stamp `target["hit_at"] = <iso ts>` when setting `hit=True` (payload-side timestamp).
2. **`flow_absorption_events` writer** — `_persist_flow_absorption` on `FlowAbsorptionEvent` (class `core/types.py:306`; fields per §DDL), subscribe next to the existing broadcast-only subscription (main.py:1135).
3. **`uoa_alerts` writer** — inside `on_uoa_alert` (main.py:1008-1019), before the broadcast, `batch_writer.add("uoa_alerts", <row from UOAAlert fields — signal_provider.py:34: timestamp, symbol, underlying, signal_type, severity, headline, details, directional_bias, conviction_weight>)`. (UOAAlert is a provider callback, not an EventBus event — persist in the callback.)
4. **Readers (each named, each real):**
   - `/signal_stats` outcome section: extend `signals/attempts.summarize()`-based reply — `telegram/bot.py:493` `_handle_signal_stats_command` additionally awaits a new `booksmart_data` query helper `signals/outcomes.py: summarize_signal_events(since, until)` (counts by update_type, mean time-to-first-target per tier where computable) and `telegram/formatters.py: format_signal_stats` (:1412) gains an "Outcomes" block rendering it (omit block when empty).
   - `signal_lab` outcome calibration: new `signal_lab/tier_1_measure/outcome_calibration/outcome_calibration.py` (mirror `reaction_calibration.py` structure) reading `booksmart_data.signal_events` joined to `booksmart_data.signals` via the RO engine — win-rate by tier/trigger, stop-before-target sequencing, time-to-target histogram. CLI with `--since/--until`.
   - Flow-absorption/UOA-alert calibration reader: extend the SAME new tool with `--stream flow_absorption|uoa_alerts` summarizing counts/severities/rate-limit behavior per day.
   - **Repair the dead digest poster:** `telegram/bot.py` — add `broadcast_signal_staging_text(text)` (mirror `broadcast_monitoring`, bot.py:645) so `monitoring/specialist_findings_digest.py:69` stops hitting the `no_poster` branch. One test asserting the digest posts through a fake bot with the real method name.

**Verify:** targeted pytest `-k "signal_event or flow_absorption or uoa_alert or digest or signal_stats"` + `tests/ai` + ruff; run the new signal_lab CLI against the dev DB (ETL data) and paste its header into the commit body.
**Commit:** `Phase 7: durable signal lifecycle + alert streams (signal_events, flow_absorption_events, uoa_alerts) with committed readers`

---

## Phase 8 — Specialist history lane (wave 1: liquidity, large_trades, buysell_program, options)

**Goal:** decision 3/4's CRUD read path — specialists receive a budgeted, fail-open `<historical_context>` block sourced from storage, flag-gated dark. **Roster fact (D-h):** the registry is 7 keys (`specialists/registry.py:29-37`); there is no key_levels specialist — level/`level_reactions` history ships inside the **liquidity** block. Wave 2 (svi, cumulative_delta, volume_profile) is deferred (D-g).

### 8.1 Config (AIConfig, env prefix `AI_`)
- `specialist_history_enabled: bool = False` (env `AI_SPECIALIST_HISTORY_ENABLED`)
- `specialist_history_sessions: int = 5` (env `AI_SPECIALIST_HISTORY_SESSIONS`)

### 8.2 Provider — new `src/booksmart/ai/specialists/history.py`
- `class SpecialistHistoryProvider:` ctor `(session_factory=get_bd_session, settings)`. Public: `async def build_block(self, suite: str, ctx: HistoryQueryContext) -> str | None` where `HistoryQueryContext(instrument, spot: float | None, session_date, k_sessions)`; returns `None` on any error, missing spot, disabled table, or empty data (**fail-open, never raises, never logs above DEBUG once per cycle**).
- All queries are SQLAlchemy Core/ORM selects over the model classes (so aiosqlite tests work), LIMIT-bounded, wrapped in `asyncio.wait_for(..., timeout=1.0)` by the caller.
- **Per-suite content (locked; each block ≤ 12 rendered lines, `_HISTORY_LINE_BUDGET = 12` module const):**
  - `liquidity`: (a) `absorption_events` + `sweep_events` within ±$5.00 of `spot`, today: count, majority side, and rejected-≤10min share — "rejected" = `minute_bars` shows ≥5.0pt move away from the event price within 10min (read-time join, D-d); (b) same-band absorbed-in-m-of-K prior sessions; (c) latest sweep + its 15-min follow-through pts; (d) `booksmart_data.level_reactions` within the band, today + prior K: hold/break/trap counts by tier.
  - `large_trades`: `large_trade_followthroughs` today: count by side, follow-through rate (share with `net_volume > 0` in trigger direction), mean `net_volume`; prior K sessions' follow-through rate.
  - `buysell_program`: `program_detections` today: count by regime, mean `duration_seconds`, faded share (an opposite-regime detection within 20min), detections/hour vs prior K mean.
  - `options`: last 3 `hedging_pressure` rows (score, direction, regime); `uoa_events` today: top 3 symbols by event count with max severity; `booksmart_data.oi_daily` day-over-day: net call/put OI shift near spot (±$100) when present (P9 fills this table; omit lines while empty).
- Render via the exact templates in §V.1.

### 8.3 Runtime splice (`ai/specialists/runtime.py`)
- Ctor accepts `history_provider: SpecialistHistoryProvider | None = None` (wired in `main.py` specialist-runtime block :1916-1933 only when `ai_config.specialist_history_enabled`).
- In `generate_panel` (:321), BEFORE the per-specialist plans loop: `history = {}` → if provider set, `asyncio.gather` over the wave-1 suites present in `SPECIALISTS`, each `wait_for(provider.build_block(key, ctx), 1.0)`, exceptions→`None`.
- `_compose_user` (:627-635) gains `history: str | None = None`; when set, append the block AFTER `</session_evolution>` and BEFORE `cross_inputs` in `parts`. Call site :398 passes `history.get(key)`.
- Cache key: `_cache_key` (:485) additionally hashes the history block string (history evidence changes → fresh read).
- **Flag-off guarantee:** when disabled, provider is `None`, `_compose_user` output is byte-identical to today — test asserts exact equality of the composed user prompt for a fixed ctx.

### 8.4 Skill doctrine sections (verbatim §V.2; insertion anchors)
- `skills/specialists/liquidity.md` — insert §V.2a immediately BEFORE line-344 header `## OUTPUT CONTRACT (emit exactly this, nothing before it)`.
- `skills/specialists/large_trades.md` — insert §V.2b immediately BEFORE line-130 header `== YOUR JOB EACH TIME ==` (match its `== … ==` style).
- `skills/specialists/buysell_program.md` — insert §V.2c BEFORE line-93 `## OUTPUT CONTRACT …`.
- `skills/specialists/options.md` — insert §V.2d BEFORE line-137 `## OUTPUT CONTRACT …`.
- Do NOT touch the other three skill files, `skills/trader_expert.md`, or `skills/market_macro.md`.

### 8.5 Tests
- Renderer unit tests per suite with seeded rows (aiosqlite fixture): line budget respected, aggregates correct, empty→`None`.
- Fail-open: session factory raising → `build_block` returns `None`; `generate_panel` proceeds.
- Flag-off byte-identity test (8.3). Prompt-injection integration test: flag on + seeded events → composed user contains `<historical_context` exactly once, after `</session_evolution>`.
- `test_prod_orchestrator_unchanged` green (prod path untouched).

**Verify:** `python -m pytest tests/ai -q` FULL green + full suite + ruff.
**Commit:** `Phase 8: specialist historical-context lane (wave 1), flag-gated dark`



## Phase 9 — Options batch (all 19 options findings)

**Goal:** the options machinery's fixes, each locked below. Files: `options/engine.py`, `options/uoa/{detector,adv_fetcher,signal_provider,snapshot_adapter}.py`, `options/feeds/{nats_options_feed,config,factory}.py`, `options/gex.py`, `main.py` wiring. Work through in the listed order; one commit at phase end.

1. **`uoa-volume-spike-storm` + `rolling-adv-no-floor`** (`uoa/detector.py`): add to `SymbolState` (:30-47): `last_spike_tier: int = 0`, `last_spike_mult: float = 0.0`. In `check_volume_spike` (:252-310): map severity→tier int; emit ONLY when `tier > last_spike_tier` OR `volume_ratio >= last_spike_mult + 0.5`; update both on emit; clear in `reset_session()` (:136-151). ADV floor: in `_rolling_adv` (`adv_fetcher.py:162-176`) return `max(mean, 25.0)`; add module const `_ADV_FLOOR = 25.0` with comment "calibrate offline". Defense in depth: `signal_provider.py:184-208` give EXTREME a 60s cooldown (replace the 0-sec exemption).
2. **`uoa-oi-dimension-dead`** (C-6): mirror the greeks_sink pattern — `engine.run()`/`run_stream()` after each calc push `{symbol: open_interest}` from the enriched chain into the detector via a new `detector.update_open_interest(oi_by_symbol)` that sets `SymbolState.open_interest`; `vol_oi_ratio` then computes naturally (:285-287). One `main.py` wiring line next to the existing greeks_sink push (engine.py:210-214). Severity: where `vol_oi_ratio > config.volume_oi_ratio_threshold` (`uoa/config.py:110`), bump conviction one tier (single clamp).
3. **`uoa-single-classification-per-trade`** (C-9): `process_trade` (:187-248) returns `list[UOAEvent]` — evaluate all three checks, collect every hit (block + short-dated + spike), delete the first-match early returns (:233-248) and the :231-232 TODO. Callers: `main.py:1687-1689` publish loop iterates the list; persistence/broadcast unchanged per event (rate limiting stays in the provider).
4. **`uoa-events-lack-source-identity`**: `OptionTrade`/`UOAEvent` (`uoa/types.py:52/:97`) gain `source_trade_id: str | None = None`; `_build_option_trade` (`nats_options_feed.py:1371`) synthesizes it once as `f"{symbol}:{ssboe}:{usecs}"` (same recipe as raw `options_trades`); events carry it + an `event_seq` disambiguator (increment per (ts,symbol,signal_type) collision within the detector). Persist both (0015 columns, P5); `uoa_event_to_row_dict` (`core/models.py:882-900`) extended.
5. **`quote-cache-session-hygiene`** (`nats_options_feed.py`): (a) at the daily session boundary — reuse the DST-guarded boundary logic of `record_uoa_daily_volumes` (main.py:3204-3238) via a feed method `reset_session_volumes()` scheduled alongside it — rebuild `_quotes` with `volume=0`; (b) evict quotes whose exact expiry instant (`expiry_datetime_utc`) has passed (piggyback the recalibration loop tick); (c) engine second line of defense: `_calculate_from_chain` pass-1 loop (engine.py:306) skips quotes with `dte < 0` (calendar DTE).
6. **`fallback-spot-contamination`**: snapshot gains `spot_source: Literal["live","stale","fallback"]` — `_build_snapshot` (:1482-1493) sets it (`live` when `_spot_price` fresh, `stale` when older than `OptionsConfig.spot_stale_seconds` (new, default 300, env `OPTIONS_SPOT_STALE_SECONDS`), `fallback` when using `_SPOT_FALLBACK`); `_spot_price` invalidated (set None) when stale. Engine `run/run_stream`: on `spot_source != "live"` set the existing degraded status and SKIP pipeline/persist/broadcast for that cycle. Subscribe-time fallback (:651): if no live spot yet, defer chain subscription to the retry loop instead of subscribing a fallback-centered band.
7. **`recalibration-band-mismatch`**: `_spot_recalibration_loop` trigger → `abs(current_spot - last_sub_spot) > strike_band_dollars * 0.5` (:1015-1016); delete the `strike_range_pct` read from the live path (config field stays, marked legacy).
8. **`options-discovery-calendar-roots`**: `_candidate_option_contracts` (:896) takes the RESOLVED underlying (from `_resolve_underlying_contract`) and derives the first monthly OG root from ITS month/year (GCQ6→OGQ6), next root from the chain relative to that contract — `date.today()`/`GCContractCalendar` no longer drive roots. Regression test: provider returns GCQ6 after calendar rolled → candidates include OGQ6.
9. **`subscribe-exception-kills-chain`**: `subscribe_chain` (:659) wraps `_do_subscribe_chain` in try/except (log, set `_last_error`), and ALWAYS evaluates the retry/recalibration/wildcard task creation (:673-690) — retry condition extended to `discovery_empty OR not _subscribed_symbols OR _last_error_set`.
10. **`weekly-expiry-heuristic-fallback`**: `_resolve_expiry` fallback (:1199-1213) computes weekly expiries exactly from `parse_option_symbol`'s week+family (nth-week weekday of contract month → `expiry_datetime_utc`); `backfill/seeder.py:557-562` defers UOA replay until discovery populates `_expiry_by_root` OR uses the same exact computation; detector refreshes `state.expiry` when a later trade carries a differing resolved expiry.
11. **`detector-dte-floored`**: shared helper `calendar_dte(expiry, now)` (date-diff, as `engine._bucket_dte` :656-666); `_calculate_dte` (`detector.py:664-670`) delegates to it.
12. **`seeded-oi-key-collision`** (D-b): `_seeded_oi_symbol_key` (engine.py:97-112) → `f"{expiration.date().isoformat()}|{'C' if is_call else 'P'}|{strike:g}"`; writer+reader share the helper, no compatibility constraint. Test reproduces the weekly/monthly collision and asserts distinct keys.
13. **`gex-persistence-contract-ambiguous`**: engine computes and the snapshot dict carries `total_gex_weighted` (the current mixed net), `gross_gex`, `gex_basis`, `oi_coverage` (already computed :533-541 inputs), plus a PURE `total_gex_oi` (sum over per-strike `net_gex_by_strike_oi`); `top_5_gex` persisted AGGREGATED by strike (matching walls). Repo write maps all (columns exist in §DDL). `total_gex_vol` unchanged (already pure).
14. **`dead-options-plumbing` REVIVE half (15A/C-5)**: (a) new EOD OI job `record_options_eod_oi` in `main.py` — copy the DST-safe dual-cron pattern (:3204-3238; job ids `oi_eod_dst` 21:12 / `oi_eod_std` 22:12): snapshot per-symbol OI from the engine's latest enriched chain into `booksmart_data.oi_daily` rows `(symbol, strike, option_type, expiration, observation_date, open_interest)` via `batch_writer.add`; (b) engine `_compute_hedging_pressure` (:521-654): replace the hardcoded `oi_shift_score = 0.0` (:592-594) with: load yesterday's `oi_daily` near-spot (±$100) once per pipeline run (async caller passes it in), `call_shift = Σ(OI_today − OI_prev)` over near-spot calls, `put_shift` likewise, `oi_shift_score = tanh((call_shift − put_shift) / max(1.0, 0.1 * total_near_oi))`; (c) composite (:597) becomes `0.35*wall_gravity + 0.25*zero_gamma_score + 0.25*pc_trend_score + 0.15*oi_shift_score`; (d) DELETE the dead skew pair `check_skew_shift`/`record_skew_snapshot` (`detector.py:451-534`) and the inert killzone-UOA path (`engine.py:44,784-793`). Readers: hedging narrative (existing) + the P8 options history block (already reads `oi_daily`).
15. **`uoa-adv-session-premium-unread` (16A)**: `adv_fetcher` gains `_rolling_premium_adv(symbol)` (same window/floor discipline, floor $5k); `check_block_trade` severity: if `trade premium / premium_adv >= 5` bump conviction one tier; surfaced in the P7 calibration CLI (`--stream uoa_alerts` shows premium ratios).
16. **`snapshot-uoa-adapter-unwired` (C-10)**: `main.py` OptionsEngine construction (:1628-1634): when `OPTIONS_PROVIDER=oic`, construct `UOASnapshotAdapter` (`uoa/snapshot_adapter.py:51`) and pass it; `engine.run()` (:114-217) gains the same `uoa_adapter.process_snapshot` hook `run_stream` has (:975-994), with provider status noting "UOA: volume-spike only (snapshot provider)". It shares the ADVFetcher instance.
17. **`buckets-redundant-greeks`**: `_calculate_from_chain` accepts pre-enriched quotes; engine enriches the full chain ONCE per run (cache per-symbol greeks dict), `_compute_buckets` (:668-707) filters the enriched list per bucket instead of re-enriching; `_zero_gamma_profile` computed for the "all" view only — grep bucket consumers first: if any reader uses per-bucket `zero_gamma`, keep it for that bucket and note in commit.
18. **`options-sqlite-retention-dead` / `options-sqlite-unbounded-no-purge`**: already structurally resolved (P2 deleted `purge_old_data`; P6 retention owns lifetimes) — verify here: grep confirms no `purge_old_data` references; reconcile targets include `booksmart_data.options_strike_data`.
19. **`fallback-spot-contamination` subscribe-band note**: covered by 6; assert with a test that no subscription happens while `spot_source != live`.

**Tests:** each numbered item names its regression test in §T; minimum new tests: spike latch, ADV floor, multi-label list, OI sink, session-volume reset, expiry eviction, DTE<0 skip, spot provenance skip, recalibration trigger, discovery roots, subscribe-exception retry, weekly expiry fallback, calendar DTE, seeded-OI key, GEX contract columns, oi_shift_score + composite, premium ADV bump, OIC adapter wired, single-enrichment call-count.
**Verify:** `python -m pytest tests/options tests/ai -q` + FULL suite + ruff.
**Commit:** `Phase 9: options batch — UOA latch/multi-label/OI, spot provenance, discovery roots, GEX contract, OI-shift revival`



## Phase 10 — C# bridge batch (all 14 bridge findings)

**Goal:** the bridge's silent-loss/silent-outage classes closed. All paths under `services/rithmic-bridge/`. xunit tests per item; `dotnet test` is the gate. One commit at phase end.

1. **`rpcode-substring-matching`** (do FIRST — later items build on it): replace joined-string `Contains("0")` with exact repeated-field element semantics at ALL SIX sites — `RithmicConnection.cs:154-161`, `HistoryPlantClient.cs:98-103`, `LiveBarClient.cs:110-116`, `MessageRouter.cs:327`, `:359`, `FrontMonthResolver.cs:239` + `:254`. Success iff `resp.RpCode.Contains("0")` (element match on the RepeatedField); maintenance iff `resp.RpCode.Any(c => c == "7")`. Central helper `RpCodes.IsSuccess(RepeatedField<string>)` in a new `src/Rithmic/RpCodes.cs`. Tests: codes `"10"`, `"1006"`, `"1011"` reject; `"0"` accepts; front-month rp `"17"` is NOT maintenance.
2. **`mbo-batch-drop`** (`MessageRouter.cs:285-308`): loop `i` over `min(dbo.UpdateType.Count, dbo.TransactionType.Count, dbo.DepthPrice.Count, dbo.DepthSize.Count, dbo.ExchangeOrderId.Count)`; publish one NormalizedTick per element in order (exactly the HandleMbp pattern :216-261). Metric: `BridgeMetrics.IncrementMboBatchedElements(count - 1)` when count>1. Test: 3-element frame → 3 publishes in order.
3. **`reconnect-loses-commanded-subscriptions` + `subscription-hashsets-unlocked`** (one pass, `SubscriptionManager.cs`): (a) add `private readonly object _subsLock` guarding `_activeSubscriptions`/`_activeMboSubscriptions` (:30-31) on every Add/Remove/Clear/Count (same discipline as `_byUnderlyingLock` :36-38); (b) desired/sent split — new lock-guarded `_desiredFutures` / `_desiredMbo` dictionaries keyed `"SYM:EXCH"`; `SubscribeMarketData`/`SubscribeDepthByOrder` (CommandListener paths :95/:97) write desired AND send; unsubscribes remove desired; roll (:118-122) moves desired old→new; `ClearAll` (:233-238) clears only the active(sent) sets; (c) new `ResubscribeFuturesAsync(ct)` replaying desired futures+MBO under a snapshot taken inside the lock; `RithmicConnection.cs:84-97` reconnect sequence subscribes `config.Instruments ∪ desired` then calls it alongside `ResubscribeByUnderlyingAsync`. Tests: reconnect replays a runtime-added symbol + a rolled front-month; concurrent add/remove/Count under stress test.
4. **`connect-auth-handshake-no-timeout`** (`RithmicConnection.cs`, `LiveBarClient.cs`, `Program.cs`, `docker-compose.yml`): wrap each full handshake (sysinfo+connect+login: RithmicConnection :123-167 awaits at 133/138/140/148/151/152; LiveBarClient :104-116) in `CancellationTokenSource.CreateLinkedTokenSource(ct)` + `CancelAfter(TimeSpan.FromSeconds(20))` — mirror `HistoryPlantClient.cs:80-82`; timeout throws → existing backoff path. STREAMING honesty: new `volatile bool _authenticated` set true after heartbeat start (:165-167), cleared on disconnect; `Program.cs:104` metrics loop reports `state = _authenticated ? "STREAMING" : (_ws open ? "CONNECTING" : "DISCONNECTED")`. Healthcheck: bridge status loop (`NatsPublisher.cs:269-296`) additionally touches `/tmp/bridge-health` each 5s tick; `docker-compose.yml` bridge service gains `healthcheck: test: ["CMD-SHELL", "find /tmp/bridge-health -mmin -1 | grep -q ."]  interval: 30s retries: 3 start_period: 90s`.
5. **`single-gateway-no-failover` (DC-4/C-4)**: `RithmicConfig.cs` — `Gateways: List<string>` from env `RITHMIC_GATEWAYS` (csv, each `NormalizeGateway`d :97-102; fallback `[Gateway]`). New `src/Rithmic/GatewaySelector.cs`: `Current`, `ReportTransportFailure()` (rotate after 3 consecutive, 5-min per-gateway cooldown), `ReportAuthFailure()` (never rotates), `ReportStableSession()` (reset preference to first). `RithmicConnection` classifies: handshake timeout / socket / TLS exceptions → transport; rp_code login rejection → auth. `HistoryPlantClient.cs:92` + `LiveBarClient.cs:105` read `GatewaySelector.Current` (rotation driven only by the main connection). Metrics → status json: `current_gateway`, `gateway_rotations`, `last_gateway_error`. Python: `monitoring/service.py` (:355-379 block) maps `bridge.gateway_rotations` with threshold rule `delta_gt 0 → WARNING` (template §V.4b). Tests: 3 transport failures rotate; auth failure doesn't; cooldown honored.
6. **`dual-history-plant-uncoordinated` (DC-5)**: `RithmicConfig.cs` — `HistorySingleOwner: bool` from env `RITHMIC_HISTORY_SINGLE_OWNER` (default false); when true, force `LiveBarsEnabled=false` at parse time (log why). rp_code-13 handling in BOTH history logins (`HistoryPlantClient.cs:98-103`, `LiveBarClient.cs:110-116`): detect element `"13"` → throw `HistoryPlantBusyException`; HistoryPlantClient retries the replay up to 3× with 5s/15s/30s + jitter inside the existing timeout budget; LiveBarClient lets RunAsync backoff handle it; both publish `last_history_rpcode` into status. Rewrite the wrong comment at `HistoryPlantClient.cs:36` with §V.3 verbatim. Tests: rp13 → busy-retry; single-owner env forces live bars off.
7. **`tick-fallback-pollutes-minute-bars`** (D-c): DELETE the tick-bar fallback in `HistoryPlantClient.cs:125-136` (+ its builder/mapper if now unreferenced, :251-272 region) — an errored minute replay returns `status='error'` (orchestrator already skips coverage on error). Test: minute replay error ⇒ no tick request issued, status error.
8. **`history-replay-cap-reported-complete`** (bridge side of D-c): status derivation (:172-189) — when `barCount == 5000 || barCount == 10000` (named consts + comment "suspected server caps — confirm with Rithmic") publish `status="truncated"` instead of complete. (Python treats it as failure — P5.4.) Test: 5000-bar reply → truncated.
9. **`livebar-no-liveness-watchdog`** (`LiveBarClient.cs`): track `_lastFrameUtc` on EVERY received frame in ReadLoopAsync (:251-330, incl. template-19 replies :278-280); in the heartbeat loop (:337-358): if `now - _lastFrameUtc > 90s` → log + `ws.Abort()` (read loop exits → RunAsync reconnects); a heartbeat SEND exception also aborts instead of continue. Test: frozen clock advance → abort called.
10. **`websocket-dispose-race`** (`RithmicConnection.cs`): `DisposeWebSocketAsync` (:383-397) claims atomically — `var ws = Interlocked.Exchange(ref _ws, null); if (ws is null) return;` try CloseAsync catch all, finally `ws.Dispose()`. `ReconnectAsync` (:335-340) stops the heartbeat + `ws.Abort()` only (single disposal owner = RunAsync cleanup :112-114, now inside its try/finally). Test: concurrent double-call does not throw.
11. **`command-listener-hol-blocking`** (`CommandListener.cs`): dispatch `list_options` (:144-145) and `get_front_month` (:148-149) via `Task.Run` exactly like `history_replay` (:466-487); fail-fast — `SubscriptionManager.SearchOptionSymbolsAsync` checks connection state up front (or `SendFrameAsync` reports unsent, `RithmicConnection.cs:312-314`) and completes the pending search exceptionally instead of waiting out 30s. Test: disconnected list_options returns error immediately; subscribe commands process during a slow search.
12. **`unbounded-nats-publish-backpressure` (C-11)** (`NatsPublisher.cs`): bounded `Channel<(string subject, byte[] payload)>` (capacity 10_000, `BoundedChannelFullMode.DropWrite`) for the tick funnel — `PublishTickAsync` (:252-267) becomes sync `EnqueueTick` (TryWrite; on false increment `NatsDroppedTicks`); single consumer task (started with StatusPublishLoop :47-49) drains + awaits real publishes with the existing per-call try/catch. Low-rate paths (live bars, history bars/status, rithmic.status) stay direct-await. Metrics: `nats_queue_depth` (Reader.Count), `nats_dropped_ticks`, `nats_publish_errors` (exists) → status json; Python threshold rule `bridge.nats_dropped_ticks delta_gt 0 → WARNING` (template §V.4c). `MessageRouter` call sites (:187,:213,:260,:282,:306) call the sync enqueue. Tests: overflow drops + counts; order preserved.
13. **`reconnect-counter-and-backoff-reset`**: inject `BridgeMetrics` into `RithmicConnection`; call `IncrementReconnects()` in the reconnect path (:112 region, before `WaitAsync` :118). Defer `Reset()`: remove the immediate resets (RithmicConnection :74-75, LiveBarClient :118); instead start a 60s one-shot timer post-login — if still connected+authenticated when it fires, `Reset()`. Tests: login-then-kick loop backs off (attempt grows); reconnect increments the counter.
14. **`bbo-tie-first-write-wins`** — storage-side, already fixed in P5.2 (BatchWriter upsert). Bridge side: nothing (cache is last-write-wins already, mapper-verified). Confirm via the P5 test; no bridge change.

**Verify:** `dotnet test services/rithmic-bridge/tests/BookSmart.Tests/BookSmart.Tests.csproj` green (all new tests) · `python -m pytest tests/feeds tests/ -k "monitoring or status" -q` (python-side status fields) · full pytest · ruff.
**Commit:** `Phase 10: bridge batch — subscription persistence, handshake timeouts, gateway failover, MBO batching, bounded NATS publisher`



## Phase 11 — Approved disposals (AG-1…AG-12, migration 0017)

**Goal:** execute exactly the user-approved disposals — nothing more. Every drop is `pg_dump`ed first and zero-use-verified at execution time. If ANY zero-use grep finds a live reference, STOP that item and report (do not force it).

1. **Pre-drop archives** — `scripts/phase11_predrop_dumps.ps1`: per table below, `docker compose exec -T timescaledb pg_dump -U booksmart -d booksmart -t public.<table> | gzip > "$env:BACKUP_DIR\predrop_<table>_$(date).sql.gz"`; assert nonzero size.
2. **Zero-use gates** — for each table: `git grep -n "<table_name>"` across `src/ scripts/ signal_lab/ tests/` must show only: its model definition, migration files, and this plan/report. Delete the model classes + `batch_writer._TABLES` entries (none expected) + tests asserting their existence in the same commit.
3. **Migration 0017 — `alembic/versions/0017_approved_disposals.py`** (`DROP TABLE IF EXISTS ... CASCADE`):
   - **AG-2:** `public.signals`, `public.signal_updates`, `public.signal_outcomes`, `public.rd_performance` (legacy 0005 journal; models `core/models.py:264-340` — the name-collision landmine with `booksmart_data.signals` dies here).
   - **AG-3:** `public.liquidity_markers`, `public.max_liquidity_levels` (models :147-174).
   - **AG-4:** `public.absorption_at_levels` (:249-261).
   - **AG-5:** `ALTER TABLE public.hedging_pressure DROP COLUMN IF EXISTS snapshot_id;` (**`oi_shift_score` column KEPT** — D-e: P9 now writes it; extend `hedging_pressure_update_to_row_dict` (`core/models.py:768-783`) + `HedgingPressureUpdate` type to carry it end-to-end — do that wiring HERE since the column becomes real in the same migration window).
   - **AG-9:** `public.iceberg_evaluation_reports`; delete `src/booksmart/indicators/iceberg/evaluation/repository.py` (dormant, mapper-verified never constructed) + its tests; remove the table + its 4 indexes from `alembic/env.py` `MIGRATION_MANAGED_TABLES/INDEXES` (:22-29).
   - **AG-6:** one-time prune of migrated `booksmart_data.options_strike_data` rows older than `retention_options_strike_days` (pg_dump of the aged slice first → `predrop_strike_history`); ongoing lifetime is P6's reconcile.
   - **AG-12:** confirm `options_daily_reference` was never migrated (P3) and its SQLite model died in P2 — nothing to drop in PG; record the confirmation in the commit body.
4. **AG-1 (`options.db` archive):** `Compress-Archive D:\booksmart-data\options.db* → "$env:BACKUP_DIR\options-db-final-<date>.zip"`; record SHA256 in the commit body. **Do NOT delete the live file** — deletion is the +30d operator follow-up (§Acceptance lists it).
5. Rehearsal harness run (0017 upgrade/downgrade/upgrade).

**Verify:** harness green · full pytest + ruff (model deletions clean) · dumps exist and are nonzero · `git grep` gates all passed (paste the gate outputs into the commit body).
**Commit:** `Phase 11: approved disposals AG-1..AG-12 (pre-dumped, zero-use-verified)`

---

## Phase 12 — SQLite decommission + final sweep

**Goal:** the WAL-on-bind-mount failure surface is gone; the sprint's acceptance gate passes.

1. **`core/database.py`:** delete `_set_sqlite_pragmas` (:117-128 + its `event.listen` :144), `init_sqlite` (:131), `get_sqlite_session` (:150), `sqlite_health_check` (:167), `close_sqlite` (:177), `create_options_tables` (:186), `create_briefs_tables` (:201) and the `ensure_*` imports they pull. Grep `get_sqlite_session\|init_sqlite\|create_options_tables\|create_briefs_tables` — zero hits afterward.
2. **`config.py`:** delete `Settings.sqlite_path` (:413) and the never-instantiated `DatabaseConfig` class (:63-69). Compose files: remove `SQLITE_PATH` env lines (docker-compose.yml:7-8 and variants). **The `/app/data` bind mount STAYS** (logs / recordings / `calendar_state.json`).
3. **`setup-db-wrong-sqlite-schema`:** rewrite `scripts/setup_db.py` → prints the one true path (`alembic upgrade head` against `DATABASE_URL`) and exits nonzero if invoked with any legacy `--sqlite` intent; all `create_all`/SQLite branches deleted.
4. **Ops-rule retirement:** append to `docs/archive/booksmart-data-phase0-measurements.md` runbook section: "The 'DB Browser must stay closed while prod runs' rule is retired — the SQLite app-state file no longer exists on the hot path. Inspect data via `psql`/`BOOKSMART_RO_URL`." If `AGENTS.md` mentions `options.db`/SQLITE_PATH, update those lines minimally.
5. **Final sweep (acceptance gate §A):** FULL pytest · ruff · `dotnet test` · migration harness (0013→0017 chain) · `git grep -in "sqlite" src/` → only the aiosqlite test fixture + comments remain · staging soak repeat (P4.4 procedure) · `test_prod_orchestrator_unchanged` green.

**Verify:** §A checklist all green; paste the checklist with results into the commit body.
**Commit:** `Phase 12: SQLite decommissioned — booksmart-data cutover complete`



---

## §V — Verbatim texts (use EXACTLY as written; do not paraphrase)

### V.1 Runtime `<historical_context>` block (renderer output format)

Wrapper (exact):
```
<historical_context source="booksmart_data" window="today + prior {K} sessions">
{lines}
</historical_context>
```
`{K}` = `ai_config.specialist_history_sessions`. `{lines}` ≤ 12, most-recent-first within each group, rendered from these per-suite line templates (omit any line whose data is absent; omit the entire block — return `None` — when no line renders):

**liquidity:**
```
ABSORPTION near {band_lo:.1f}-{band_hi:.1f}: today {n} events, defender={side}, rejected<=10min {r}/{n} (mean {mean_pts:.1f}pt)
PRIOR {K} SESSIONS: this band absorbed in {m}/{K}; mean rejection {prior_mean:.1f}pt
SWEEP: {hh:mm} ET swept {level:.1f} -> {ft:+.1f}pt/15min
LEVEL REACTIONS in band: tier A {a_hold}/{a_total} held, tier B {b_hold}/{b_total} held, traps {traps}
```
**large_trades:**
```
META-ORDERS today: {n} ({n_buy} buy / {n_sell} sell), follow-through {ft_rate:.0%}, mean net {mean_net:+.0f}
PRIOR {K} SESSIONS: follow-through {prior_ft_rate:.0%} ({prior_n} orders)
```
**buysell_program:**
```
PROGRAMS today: {n} ({dir_counts}), mean duration {dur:.0f}s, faded<=20min {faded}/{n}
RATE: {per_hr:.1f}/hr today vs {prior_per_hr:.1f}/hr prior {K}-session mean
```
**options:**
```
HEDGING PRESSURE last 3 cycles: {s1:+.2f}/{d1} -> {s2:+.2f}/{d2} -> {s3:+.2f}/{d3} ({regime})
UOA recurrence today: {sym1} x{c1} (max {sev1}), {sym2} x{c2} (max {sev2}), {sym3} x{c3} (max {sev3})
OI SHIFT d/d near spot: calls {call_shift:+,.0f}, puts {put_shift:+,.0f} (fresh {dominant}-side positioning)
```

### V.2 Skill doctrine sections (insert verbatim at the P8.4 anchors)

**V.2a — `skills/specialists/liquidity.md`** (before `## OUTPUT CONTRACT …`):
```
## HISTORICAL CONTEXT (booksmart-data)

When your input contains a <historical_context> block, it is REAL persisted history from the
booksmart-data store — today's session plus up to the last 5 sessions of absorption, sweep and
level-reaction outcomes near the current price. It is evidence, not model memory and not simulation.

- Use it to sharpen conviction, timing and failure-modes: a band that absorbed repeatedly and held is
  a DEFENDED level (conviction up one notch when the live book agrees); absorbed-then-swept history
  is a trap signature; tier hold/break rates tell you how this market has actually been treating its levels.
- History QUALIFIES the live read; it never vetoes it. If history and the live payload disagree, say so
  in one clause and weight the LIVE read.
- Cite history in your finding ONLY when it changes your read (conviction notch, added failure-mode,
  timing caveat). Never summarize or restate the block.
- If the block is absent, reason from live state exactly as before. Never ask for it or mention its absence.
```

**V.2b — `skills/specialists/large_trades.md`** (before `== YOUR JOB EACH TIME ==`, matching house style):
```
== HISTORICAL CONTEXT (BOOKSMART-DATA) ==

A <historical_context> block, when present, is real persisted history: today's meta-orders and their
measured follow-through, plus the prior sessions' follow-through rate. It is evidence, not memory.

Read it one way: follow-through regime. High recent follow-through means size has been getting paid —
trend participation; treat aligned live meta-orders as more trustworthy. Low or failing follow-through
means size is being absorbed — fade/absorption regime; treat fresh aggression with suspicion and say
which regime you are in. History qualifies the live tape, never replaces it. Cite it only when it moves
your conviction or adds a failure-mode; if absent, proceed exactly as before without mentioning it.
```

**V.2c — `skills/specialists/buysell_program.md`** (before `## OUTPUT CONTRACT …`):
```
## HISTORICAL CONTEXT (booksmart-data)

When present, <historical_context> carries real persisted program history: today's detections, their
direction mix, mean duration, how many faded within 20 minutes, and today's detection rate against the
prior-session baseline. It is evidence, not model memory.

- A cluster of same-direction programs with low fade rate = algorithmic participation regime — weight
  fresh aligned detections up one notch. High fade rate = programs are being absorbed — flag
  continuation reads as lower-conviction and name the fade risk.
- An unusually high detections/hour vs baseline is itself information (activity regime shift) — say it.
- History qualifies the live read, never vetoes it; cite it only when it changes your conviction, timing
  or failure-mode. If the block is absent, reason exactly as before and do not mention it.
```

**V.2d — `skills/specialists/options.md`** (before `## OUTPUT CONTRACT …`):
```
## HISTORICAL CONTEXT (booksmart-data)

When present, <historical_context> carries real persisted options history: the last few hedging-pressure
cycles (score/direction), which strikes have produced repeated UOA today, and the day-over-day open-interest
shift near spot (fresh positioning vs churn). It is evidence from storage, not model memory.

- Hedging-pressure persistence across cycles distinguishes a REGIME from a one-print blip — a flip that
  survives 2-3 cycles deserves conviction; a single-cycle wobble does not.
- Repeated UOA at one strike marks a strike the flow keeps caring about — connect it to walls/zero-gamma
  when the live surface agrees.
- OI shift tells you whether yesterday's flow BUILT positions (fresh risk) or churned; use it to grade
  whether today's UOA is opening or noise.
- History qualifies the live read, never vetoes it; cite it only when it changes your read. If the block
  is absent, reason exactly as before and do not mention it.
```

### V.3 `HistoryPlantClient.cs:36` replacement comment (verbatim)
```
// HISTORY_PLANT session budget: empirically >= 2 concurrent sessions are permitted on this login
// (the persistent LiveBarClient session and one-shot replays coexisted in production, 2026-06-15).
// The exact ceiling is UNCONFIRMED with Rithmic. This gate serializes one-shot REPLAY logins to avoid
// rp_code 13 capacity denials under burst; it does NOT mean "one session per login", and LiveBarClient
// intentionally does not take this gate (a persistent holder would starve replays). If Rithmic confirms
// the real budget, record it here and in RITHMIC_HISTORY_SINGLE_OWNER's doc line.
```

### V.4 Operational alert templates (verbatim)
- **a. Ingest loss (monitoring threshold rule template):** `"INGEST LOSS: {value:.0f} rows dropped before commit — data_coverage force-closed; window preserved as a gap for backfill. Check DB health / recorder queue."`
- **b. Gateway rotation:** `"BRIDGE FAILOVER: rotated Rithmic gateway ({value:.0f} rotation(s)) — verify feed continuity; regional gateway may be down."`
- **c. NATS backpressure:** `"BRIDGE BACKPRESSURE: {value:.0f} tick(s) dropped at the NATS publisher queue — downstream may have gaps; check NATS health."`



---

## §DDL — booksmart_data schema (normative)

Type-mapping rule for MIGRATED tables (P1.2): columns carried **verbatim by name** from the cited SQLite models; `Integer` id PK → `BigInteger` + `Identity()`; datetime/TEXT-timestamps → `TIMESTAMPTZ`; JSON-as-TEXT → `JSONB`; gzip `LargeBinary` → `BYTEA`; numerics keep their SQLite model types. Indexes carried from the source models plus the ones named below.

**Migrated (source of column truth = the cited model):**
| Table | Source model | Notes / extra indexes |
|---|---|---|
| `signals` | `signals/repository.py:19-32` | + `ix_bd_signals_generated_at`, `ix_bd_signals_signal_code` |
| `staging_signals` | `:294-314` | |
| `signal_attempts` | `signals/attempts.py:60-101` | carry its :96-101 indexes; `context_payload` → BYTEA |
| `staging_signal_attempts` | `:468-515` | carry :510-515 indexes |
| `staging_specialist_findings` | `signals/repository.py:505-530` | `raw` → JSONB |
| `staging_fusion_panels` | `:597-620` | |
| `staging_market_briefs` | `:819-839` | |
| `market_briefs` | `briefs/repository.py:25-41` | |
| `brief_failures` | `signals/brief_failures.py:44-72` | carry :68-72 indexes |
| `level_reactions` | `signals/level_reactions.py:45-80` | carry :77-80 indexes; `evidence_json` → JSONB |
| `options_snapshots` | `options/models.py:22-55` | + NEW columns: `total_gex_weighted FLOAT NULL`, `gross_gex FLOAT NULL`, `gex_basis TEXT NULL`, `oi_coverage FLOAT NULL`, `spot_source TEXT NULL`; `top_5_gex`/`bucket_metrics` → JSONB (`top_5_gex` now strike-aggregated, P9.13) |
| `options_strike_data` | `options/models.py:58-97` | + `fetched_at TIMESTAMPTZ NOT NULL` (denormalized from parent snapshot; ETL backfills); **hypertable** on `fetched_at` (PK `(id, fetched_at)`); keep `snapshot_id` FK to `options_snapshots` |

**New tables (full spec):**
```sql
booksmart_data.signal_events (
  id BIGINT GENERATED ALWAYS AS IDENTITY, ts TIMESTAMPTZ NOT NULL,
  signal_id TEXT NOT NULL, update_type TEXT NOT NULL,        -- CONFIRMATION|INVALIDATION|TARGET_HIT|STOP_HIT|REVERSED
  target_index INT NULL, instrument TEXT NULL, signal_type TEXT NULL, confidence TEXT NULL,  -- HIGH/MEDIUM/LOW tier string
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(), PRIMARY KEY (id));
  INDEX ix_bd_sigev_signal (signal_id); INDEX ix_bd_sigev_ts (ts);

booksmart_data.oi_daily (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, symbol TEXT NOT NULL, underlying TEXT NULL,
  strike NUMERIC NOT NULL, option_type TEXT NOT NULL, expiration TIMESTAMPTZ NOT NULL,
  observation_date DATE NOT NULL, open_interest BIGINT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(), UNIQUE (symbol, observation_date));
  INDEX ix_bd_oidaily_obs (observation_date);

booksmart_data.flow_absorption_events (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, ts TIMESTAMPTZ NOT NULL, instrument TEXT NOT NULL,
  detection_method TEXT NULL, timeframe TEXT NULL, window_seconds DOUBLE PRECISION NULL, side TEXT NULL,
  returns_points DOUBLE PRECISION NULL, directional_return_points DOUBLE PRECISION NULL,
  returns_floor_points DOUBLE PRECISION NULL, delta DOUBLE PRECISION NULL, delta_threshold DOUBLE PRECISION NULL,
  ft_volume_total DOUBLE PRECISION NULL, originating_trade_id TEXT NULL, signal_horizon TEXT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now());  INDEX ix_bd_fae_ts (ts);

booksmart_data.uoa_alerts (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, ts TIMESTAMPTZ NOT NULL, symbol TEXT NOT NULL,
  underlying TEXT NULL, signal_type TEXT NOT NULL, severity TEXT NOT NULL, headline TEXT NULL,
  details TEXT NULL, directional_bias TEXT NULL, conviction_weight DOUBLE PRECISION NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now());  INDEX ix_bd_uoaal_ts_sym (ts, symbol);

booksmart_data.ingest_loss_events (
  id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY, ts TIMESTAMPTZ NOT NULL,
  data_type TEXT NOT NULL, instrument TEXT NULL, kind TEXT NOT NULL,   -- overflow|flush_failure
  rows_lost INT NOT NULL, first_ts TIMESTAMPTZ NULL, last_ts TIMESTAMPTZ NULL, details JSONB NULL);
  INDEX ix_bd_ile_ts (ts);
```

**Retention (owned by the P6 reconcile job):** signals/signal_events/level_reactions/oi_daily 730d · signal_attempts blob-strip 180d, rows 365d · staging_* 90d · market_briefs 365d · brief_failures 90d · flow_absorption_events/uoa_alerts 365d · ingest_loss_events 180d · options_snapshots 365d · options_strike_data 90d (hypertable policy).

**Reader ledger (nothing unconsumed — every table's committed reader):** signals/signal_attempts/staging_* → boot rehydration + signal_lab + `/signal_stats` + A/B helpers · signal_events → P7 outcome calibration + `/signal_stats` outcomes block · market_briefs → main.py brief dedup + WS on-connect + eval_macro_briefs · brief_failures → ops digest/list · level_reactions → reaction_calibration + P8 liquidity history · options_snapshots/strike_data → engine cycle reads + seed_oi_baseline + P8 options history · oi_daily → P9 oi_shift_score + P8 options history · flow_absorption_events/uoa_alerts → P7 calibration CLI · ingest_loss_events → monitoring rule + deploy gate + backfill forensics.



---

## §T — Traceability: all 52 findings → phase

**Bridge (14):** `mbo-batch-drop`→P10.2 · `reconnect-loses-commanded-subscriptions`→P10.3 · `single-gateway-no-failover`→P10.5 · `connect-auth-handshake-no-timeout`→P10.4 · `dual-history-plant-uncoordinated`→P10.6 · `history-replay-cap-reported-complete`→P10.8+P5.4 · `rpcode-substring-matching`→P10.1 · `livebar-no-liveness-watchdog`→P10.9 · `command-listener-hol-blocking`→P10.11 · `reconnect-counter-and-backoff-reset`→P10.13 · `tick-fallback-pollutes-minute-bars`→P10.7 · `unbounded-nats-publish-backpressure`→P10.12 · `subscription-hashsets-unlocked`→P10.3 · `websocket-dispose-race`→P10.10.

**Options (19):** `options-sqlite-retention-dead`→P2.2+P6+P9.18 · `uoa-volume-spike-storm`→P9.1 · `fallback-spot-contamination`→P9.6/9.19 · `uoa-oi-dimension-dead`→P9.2 · `dead-options-plumbing`→P2.2 (dead methods) + P9.14 (revival) · `gex-persistence-contract-ambiguous`→P9.13+§DDL · `quote-cache-session-hygiene`→P9.5 · `recalibration-band-mismatch`→P9.7 · `options-discovery-calendar-roots`→P9.8 · `seeded-oi-key-collision`→P9.12 · `rolling-adv-no-floor`→P9.1 · `subscribe-exception-kills-chain`→P9.9 · `uoa-single-classification-per-trade`→P9.3 · `snapshot-uoa-adapter-unwired`→P9.16 · `uoa-events-lack-source-identity`→P5.1+P9.4 · `weekly-expiry-heuristic-fallback`→P9.10 · `detector-dte-floored`→P9.11 · `uoa-adv-session-premium-unread`→P9.15 · `buckets-redundant-greeks`→P9.17.

**Storage (19):** `coverage-ledger-not-coupled-to-committed-writes` (critical)→P5.2/5.3/5.5 · `backfill-type-blind-fill`→P5.4 · `retire-sqlite-app-state-for-postgres`→P1-P4+P12 · `options-sqlite-unbounded-no-purge`→P2.2+P6.2 · `write-only-derived-tables-no-reader`→P8 (readers) + P6.2 (retention) · `delta-metrics-firehose-no-retention`→P6.1/6.2 · `signal-lifecycle-history-unpersisted`→P1(§DDL)+P7.1 · `schema-tells-lies`→P6.1 (session_cvd) + P11 (drops) · `emitted-alerts-not-persisted`→P7.2/7.3 · `no-backup-story`→P6.3 · `mbp-snapshots-unconsumed`→P6.1/6.2 · `bbo-retention-oversized`→P6.2 · `backfill-vs-compression-overlap`→P6.1 · `weekly-expiry…`(options, listed above) · `bbo-tie-first-write-wins`→P5.2 · `recorder-global-side-inference`→P5.3 · `coverage-negative-id-scheme`→P5.1/5.2/5.3 · `timescale-floating-tag`→P1.1 · `migration-ddl-untested-against-timescale`→P1.4 · `setup-db-wrong-sqlite-schema`→P12.3.

**Capability adds (C-1…C-12)** land in P5 (C-1), P2-P4 (C-2), P8 (C-3), P10.5 (C-4), P9.14 (C-5), P9.2 (C-6), P7.1 (C-7), P7.2/7.3 (C-8), P9.3 (C-9), P9.16 (C-10), P10.12 (C-11), P6.3 (C-12). **Decision changes DC-1…DC-13** are the ledger rows 1, 3, 5–9, 15–19 + D-a…D-h.

---

## §A — Acceptance checklist (Phase 12 gate; paste results into the final commit)

1. ☐ FULL `python -m pytest tests -q` green — count ≥ baseline (P0) + all new tests.
2. ☐ `ruff check .` clean.
3. ☐ `dotnet test` green (bridge suite incl. all P10 tests).
4. ☐ Migration harness green over the full chain 0013→0017 (upgrade/downgrade/upgrade, policies asserted).
5. ☐ `test_prod_orchestrator_unchanged` green (prod prompt path byte-identical).
6. ☐ ETL parity doc committed; spot-checks passed.
7. ☐ Staging soak (P4.4 procedure) repeated clean post-P12.
8. ☐ `git grep -in "sqlite" src/` → only aiosqlite test fixture + comments.
9. ☐ Flag states confirmed dark: `AI_SPECIALIST_HISTORY_ENABLED=false`, `RECORDER_MBP_ENABLED=false`, `RITHMIC_HISTORY_SINGLE_OWNER=false`, `RITHMIC_GATEWAYS` unset (single-gateway behavior) in `.env.prod`.
10. ☐ Backups: one real dump present in `BACKUP_DIR`; scheduled task registered; restore runbook in script header.
11. ☐ `options.db` archived (zip + SHA256 recorded); live file untouched.
12. ☐ Coverage force-close + ingest_loss path exercised by tests both directions (loss→gap preserved; recovery→interval reopens).
13. ☐ Backfill (P6B): outage window measured + repaired — per-day minute_bars ≥ ~90% of market-open minutes across the window, no intra-hours `minute_bar` coverage gap > 10 min over 90d, daily_bars current 30d; unfillable bbo/mbp window recorded honestly; minute_bars compression job re-enabled; `BACKFILL_LOOKBACK_DAYS` override reverted (or deferral to next prod boot recorded).

**Post-sprint operator follow-ups (NOT the builder's):** investigate the source `market_briefs` pollution — 57 `options_strike_data` records were written into `options.db.market_briefs` (see `docs/archive/booksmart-data-etl-quarantine.md`); confirm no LIVE writer still mis-routes strike data into a briefs table before enabling any new brief writer (the retired SQLite path won't recur post-cutover, but verify the culprit is gone); delete `options.db` (+`-wal`/`-shm`) after the 30-day archive window (AG-1); confirm alternate gateway hostnames + HISTORY_PLANT session budget with Rithmic, then set `RITHMIC_GATEWAYS` / `RITHMIC_HISTORY_SINGLE_OWNER`; enable `AI_SPECIALIST_HISTORY_ENABLED=true` in the SHADOW lane once deployed and compare A/B before any live use; revisit wave-2 history suites (svi, cumulative_delta, volume_profile) after the A/B verdict.

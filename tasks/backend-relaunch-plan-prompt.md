# Codex planning brief — backend relaunch sprint (missing migrations + ES/NQ processes)

You are the PLANNER for a 2-commit backend sprint on this repo (branch `symbol-agnostic`).
Produce a complete implementation build sheet in markdown ON STDOUT. This is a READ-ONLY
run: read/grep any tracked file, but write nothing, mutate nothing, commit nothing.
Ignore AGENTS.md's "enter plan mode / write tasks/todo.md" instruction — this run IS the
plan; emit the sheet to stdout only. AGENTS.md is also partially stale: the repo is now
symbol-agnostic (GC/ES/NQ via `BOOKSMART_PROFILE` SessionProfiles), Telegram chat/thread
ids live in profile YAML (env vars are a legacy override), and `market_briefs` HAS an
`instrument` column since migration 0020.

## HARD RULES
- NEVER open `.env.prod` or any `.env*` file other than `.env.example`. Env var NAMES from
  `.env.example` are fine; machine-local values are operator-only. Never propose committing
  a secret (bot tokens, API keys, DSNs).
- The working tree contains many unrelated modified/untracked files — ignore them entirely.
- Scope is FROZEN: the two commits + operator runbook below. Nothing speculative. Adjacent
  problems you notice (schema drift beyond the listed objects, stale docs) go in a
  "Findings out of scope" section — never into the commits.
- Every load-bearing claim must be verified by reading the code — cite `file:line`. Where
  the repo contradicts this brief, say so in a "Contradictions" section instead of silently
  picking a side.
- Test-env quirk: tests run as `PYTHONPATH=src python -m pytest` (an editable install
  points elsewhere — the prefix is mandatory). The suite baseline is NOT green (~135
  pre-existing failures): gates must name TARGETED test paths expected green, never "full
  suite green".

## LOCKED OPERATOR DECISIONS (do not relitigate)
- One shared spine (timescaledb + nats + rithmic-bridge) + three product app processes:
  GC live, ES observe, NQ observe.
- New Telegram supergroup `chat_id "-1004419477368"`; topic thread ids: monitoring 1,
  ES briefs 2, ES signals 4, news (shared, all products) 6, NQ briefs 8, NQ signals 10,
  GC briefs 12, GC signals 14. GC is deliberately slimmed to briefs/signals/news/monitoring;
  the old 15-topic map is retired.
- News ownership: GC keeps `news: broadcast`; ES and NQ move to `news: fetch` (calendar
  still consumed for AI context, no posting).
- Modes: GC → `mode: live`, features `emission_decision: enforce` +
  `archetype_construction: shadow`. ES/NQ → `mode: observe`, features
  `emission_decision: shadow` + `archetype_construction: shadow` (+ existing `uoa: true`,
  `cross_context` pairing).
- Per-product bot tokens are machine-local env (never committed). Operator fills values;
  you design where the vars live.
- Migrations are applied by the existing deploy gate (`alembic upgrade head`) — do NOT add
  app-startup auto-migration.

## COMMIT A — alembic migration 0022 (+ tests)
Objects (models are the source of truth — `src/booksmart/core/booksmart_data_models.py`):
1. CREATE `booksmart_data.staging_mech_directives` per `StagingMechDirectiveModel` (~line 266).
2. CREATE `booksmart_data.regime_transitions` per `BdRegimeTransitionModel` (~line 487)
   including `ix_bd_regtrans_created_at` / `ix_bd_regtrans_kind`. Note `Identity(always=True)`.
3. ADD COLUMN `decision_json TEXT NULL` to `booksmart_data.signal_attempts` AND
   `booksmart_data.staging_signal_attempts` (both created in 0014; killzone columns dropped
   in 0018; cycle_id/panel_id/signal_stream already present from 0014).
Chain: `down_revision = "0021"` (today's head). Follow the file pattern of
`alembic/versions/0021_user_settings.py` (`_SCHEMA = "booksmart_data"`). env.py is async
(`async_engine_from_config`) — migration body must be plain `op.*` operations.

You must:
- Read the runtime writers and confirm the migration satisfies them:
  `src/booksmart/signals/repository.py` (mech-directive insert + attempt writes),
  `src/booksmart/recorder/batch_writer.py` (regime_transitions insert),
  `src/booksmart/signals/attempts.py` + `src/booksmart/ai/orchestrator.py` (decision_json
  write path). Flag any writer column absent from model/migration and vice versa.
- Confirm no OTHER drift exists between these four tables' models and the migration state
  at head; wider drift goes to Findings.
- Specify `downgrade()` exactly (drop 2 tables, drop 2 columns).
- Specify tests following the repo's migration-test conventions (read
  `tests/test_migration_0020.py` and `tests/test_migration_0013.py` first) + what, if
  anything, to extend in `scripts/test_migrations_timescale.ps1` if it enumerates expected
  objects. State exact gate commands (scratch-container upgrade head + `downgrade -1` +
  re-upgrade; `PYTHONPATH=src python -m pytest <targets>`).
- Check `alembic/env.py` `include_object` / autogenerate viability and state whether an
  "autogenerate empty diff" assertion is a feasible extra gate; if yes, give the command.

## COMMIT B — ES/NQ product processes + Telegram profile remap
1. `config/profiles/gc.yaml`: new chat_id + slim thread map {briefs 12, signals 14, news 6,
   monitoring 1}; features {options true, news broadcast, emission_decision enforce,
   archetype_construction shadow}. Verify against `src/booksmart/products/profiles.py`:
   exact feature keys/enums, the construction≤emission rank rule, that
   `archetype_construction: shadow` passes the pre-checkpoint guard (only `enforce` is
   rejected — we do NOT use enforce), whether `tag_messages` should now be set for GC in
   the shared supergroup, and what happens to categories ABSENT from the whitelist map
   (must be silent drop — cite the code; also state what the three inbound-command threads
   lose). Confirm the template ref `config/templates/gc-default.yaml` needs no edits.
2. `config/profiles/es-draft.yaml` + `nq-draft.yaml`: fill real chat_id/thread ids (ES 2/4,
   NQ 8/10, news 6, monitoring if the category applies), keep `mode: observe`, set features
   per the locked decisions. Read `config/templates/es-draft.yaml` + `nq-draft.yaml` and
   STATE whether they are deploy-ready (no TODO placeholders / missing calibration
   anchors) — anything blocking goes in Contradictions; invent nothing.
3. `docker-compose.yml`: add `booksmart-es` / `booksmart-nq` app services sharing the spine.
   Decide and justify the per-service env mechanism (multiple `env_file` overlays like
   `.env.prod.es` vs `environment:` interpolation like `${ES_TELEGRAM_BOT_TOKEN}` resolved
   from the `--env-file`) — optimize for: one obvious place for the operator to put 3
   tokens, zero risk of a token in git, `scripts/deploy.ps1` compatibility. Whichever you
   choose, specify any `.gitignore` addition needed BEFORE such a file could exist. Mirror
   mounts/depends_on from the existing `booksmart` service only where actually needed
   (justify the `D:/booksmart-data` mount per service). Confirm no host-port collisions
   (WS server is off: backend-only deploys run `WS_AUTH_ENABLED=false`). Decide what
   happens to the `watchdog` service — read `python -m booksmart.monitoring`'s config path:
   does it abort without `BOOKSMART_PROFILE` (Δ4)? Keep one watchdog if possible.
4. VERIFY the delivery precedence hazard: gc.yaml's comment says explicit
   `TELEGRAM_*_THREAD_ID` env vars OVERRIDE whitelist-present categories ("one precedence
   rule everywhere"). Find that code. The runbook must enumerate the exact env var names
   that MUST BE REMOVED from `.env.prod` so profile maps govern (stale thread ids would
   silently mis-route posts in the new supergroup), and whether `TELEGRAM_GROUP_ID` env
   overrides profile `chat_id` (if yes: removed or re-pointed — say which, and what still
   consumes it, e.g. the watchdog/monitoring path).
5. Bridge/env: confirm the C# bridge parses multi-pair `RITHMIC_FRONT_MONTH_TRACK`
   (`GC:COMEX,ES:CME,NQ:CME`) — read the parsing code in `services/rithmic-bridge`; state
   what `RITHMIC_INSTRUMENTS` should be for a three-product relaunch (blank auto vs
   explicit list — cite bridge behavior). Confirm ES/NQ boot with `features.options: true`
   + `CBOE_BASE_URL` unset is degraded-but-non-fatal (cite it) and that the ES/NQ UOA tap
   runs off Rithmic trade prints regardless of CBOE.
6. `.env.example`: document any NEW var names introduced by your compose design +
   multi-service `BOOKSMART_PROFILE` guidance. Surgical edits only.

## OPERATOR RUNBOOK (final sheet section; var NAMES only, no values)
Exact ordered relaunch sequence: `.env.prod` edit list (BOOKSMART_PROFILE handling, the 3
token vars, TELEGRAM_GROUP_ID, the thread-id vars to DELETE, `AI_BRIEF_MODE=mech_shadow`,
regime flips `AI_PRICE_REGIME_ENABLED=true` / `AI_VOL_REGIME_ENABLED=true` /
`BARS_LOOKBACK_HOURS=25` / `AI_REGIME_TRANSITION_ENABLED=true`, `RITHMIC_FRONT_MONTH_TRACK`,
anything else your reading surfaces) → build → migration gate → up. Read
`scripts/deploy.ps1` END TO END first and state whether it is the right relaunch vehicle
for a backend-only deploy (it may be frontend-centric) or whether plain
`docker compose build` + `run --rm booksmart alembic upgrade head` + `up -d` is correct —
give exact commands. Then day-1 confirmations: log lines / SQL probes proving
`staging_mech_directives` rows land (`brief_mode='mech_shadow'`), `regime_transitions`
writable, `decision_json` populated on shadow attempts, `construction.divergence` in GC
logs, posts landing in the new topics, ES/NQ up in observe with zero outbound sends.

## SHEET FORMAT
```
# Backend relaunch build sheet — 2026-07-19
## Commit A — <title>        (per file: exact change; FULL new-content blocks for the
## Commit B — <title>         migration, the three profile YAMLs, the compose additions)
## Verification gates         (per commit: commands + expected results)
## Operator runbook
## Contradictions (repo vs brief)
## Findings out of scope
```
Every load-bearing fact cited `file:line`. No prose padding.

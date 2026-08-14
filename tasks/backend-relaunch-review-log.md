# Backend relaunch sprint — review log (2026-07-19/20)

Routing (operator, 2026-07-19): Codex `gpt-5.6-sol` xhigh plans → Codex `gpt-5.6-sol`
medium implements → Fable max reviews → Opus 4.8 xhigh fixes. Deviation: the PLANNER ran
on the companion CLI's default model — flags embedded in the quoted prompt string are not
parsed (`handleTask` parses argv tokens; gotcha recorded in memory). The sheet was
line-by-line fact-checked by the orchestrator before use; implementer/reviewer/fixer ran
on the specified routing with correctly passed flags.

Commits: `3e3dff7` plan (build sheet + prompt) · `7406584` Commit A (migration 0022 +
test + harness) · `a27946b` Commit B (profiles/compose/env-example/main.py + tests).

## Phases

- **Plan**: `tasks/backend-relaunch-build-sheet.md` — 9 Contradictions surfaced; A1
  orchestrator amendment (news `fetch` must be fetch-only) folded into Commit B; the rest
  recorded (tag_messages unconsumed; observe command replies bypass the send choke;
  digest staging-thread path disabled by env removal; ES/NQ templates + UOA specs stay
  draft-calibration).
- **Implement** (Codex medium): 12 files per sheet + A1. Its sandbox could not run
  python — diff shipped test-unverified; orchestrator ran the gates.
- **Review** (Fable max, empirical): verdict NEEDS-FIXES. Migration vs models/writers,
  harness simulation, profiles (parsed through load_profile), compose render (dummy-env),
  main.py A1, secret sweep — all CLEAN. Findings: F1 test_migration_0022 nullable
  exclusion missing `created_at` (test bug; migration correct — probe proved sole fix);
  F2 construction guard obsolete vs the 2026-07-19 committed-shadow ruling (reshape to
  no-committed-enforce); F3 NEW `tests/test_wp10_fix_c_esnq.py` stale news params — the
  only 2 net-new failures vs baseline; F4 bridge container inherited all three bot tokens
  via env_file (blank them); F5 hardening: wiring-level fetch-never-broadcasts assert;
  F6 record-only: repo-wide ruff has 4 pre-existing errors (3 tracked untouched files +
  untracked `scripts/calibrate_regime_cdf.py`) — gates scoped to sprint files; F7
  record-only: off-mode delta observably nil (`NewsStoreReader` never invokes callback).
- **Fix** (Opus 4.8 xhigh, workflow-wrapped): all six applied; targeted gate 172 green;
  ruff clean on the eight sprint Python files.
- **Orchestrator mechanical fixes** (logged deviations, gate-unblocking only):
  `scripts/test_migrations_timescale.ps1` mbp_snapshots retention assert 14d→90d — the
  0016-era assert was stale since 0020 raised retention back to 90d; harness python
  fallback was Opus FIX 6.

## Gates (final)

1. Targeted pytest (14 files): **172 passed, 0 failed**.
2. Ruff (sprint-touched Python files): **clean**.
3. `scripts/test_migrations_timescale.ps1` on `timescale/timescaledb:2.26.1-pg16`:
   **FULL PASS** — upgrade head (0022 objects/identities/indexes asserted), downgrade -1
   (0021 + objects absent + user_settings retained), re-upgrade idempotence.
4. Full-suite A/B vs clean-worktree baseline at `3e3dff7`: **zero net-new, zero drift**
   (126 failed + 9 errors identical both sides; passed 3905→3911 = the 6 new tests).

## Discoveries for the record

- **Prod stack is RUNNING** (app/watchdog/bridge/timescaledb/nats/caddy) under the old
  topology — the "prod DARK" memory was stale; consistent with the observed per-cycle
  mech-write failures. The relaunch is a redeploy of a live stack; current deployment
  includes the caddy overlay (plain-compose commands emit an orphan warning for it —
  harmless; caddy keeps serving the SPA).
- **Relaunch-night discovery (first ES/NQ boot ever): WP2-leftover template loader.**
  `products/templates.py:365` (`load_product_template` → `{product_id}-default.yaml`;
  its own docstring says WP3 "supersedes this with the profile-selected template path")
  is still called at import time via `ai/specialists/registry.py:44` → `PromptBuilder()`
  (`ai/prompt_builder.py:270`). GC booted for months on the naming coincidence
  (`gc-default.yaml`); ES/NQ crash-looped on FileNotFoundError at the 2026-07-20
  relaunch. Containment: `config/templates/es-default.yaml` + `nq-default.yaml` created
  as documented copies of the `-draft` templates (headers carry the why + keep-in-sync
  rule). OBLIGATION (next planning session): make the bare `PromptBuilder()` default
  resolve the active profile's template path and delete the copies. Also record: the
  build sheet's §6 regime-writability psql probe needs `"window"` quoted (reserved
  word); the ORM-side writer is unaffected (SQLAlchemy quotes identifiers).
  - **OBLIGATION HALF-DISCHARGED 2026-08-14.** The first clause is done and committed:
    `registry.py:44` is a lazily-built cached accessor (`ab7bc57`) and the bare
    `PromptBuilder()` now resolves product and template from the active profile, falling
    back to the shipped profiles rather than to `{product_id}-default.yaml` (`12c2939`).
    Tests moved off the copies in `fd669b8`. **The second clause, deleting the copies, is
    NOT done and must not be done until the image carrying `12c2939` is deployed**:
    `config/` is bind-mounted into the running containers from this working tree, so
    deleting the file while the old image is live reproduces the 2026-07-20 crash-loop
    exactly. It was reproduced on 2026-08-14 and reverted. Gate and commands in
    `docs/session-2026-08-14-open-items.md` §24. What this obligation was blocking, and
    why it was worth discharging, is that the stale copies were feeding every ES and NQ
    specialist an SVI trend gate of 0.13 against trackers running 0.065 and 0.075.
- **Soak-night incident (2026-07-20 03:27–06:20 SAST, resolved):** Postgres died with
  SIGBUS in autovacuum after ~30 min of WAL-segment visibility errors on the
  `D:/booksmart-data/pgdata` WSL2 bind mount; the container stayed down for ~3 h because
  `timescaledb` was the ONLY service without a restart policy (fixed: `5e89ddd`,
  `restart: unless-stopped`, applied to the live container). Recovery: WAL crash recovery
  clean, `alembic_version` 0022 intact, apps bounced, 0 connection errors post-recovery,
  mech-directive rows at 10 and accumulating. Data impact: recorder tape batches
  (trades/CVD) dropped between 03:27 and recovery — bounded-queue losses, unrecoverable;
  bars self-heal via gap-heal. DURABLE HAZARD for a planning session: pgdata on a WSL2
  bind mount is the fragile link — consider a named-volume migration.
- **Incident 2 (2026-07-20 ~07:00 SAST, resolved) — "migrations never landed" report from
  the frontend session was WRONG, but its symptom was real.** All booksmart_data tables
  exist (verified repeatedly); the INTEL/FLOW panels failed because the HOST→DB read path
  was broken at two layers: (1) `booksmart_ro` had NEVER been created — the documented
  cold-cutover step `scripts/sql/booksmart_ro.sql` was never applied to prod (a role-less
  `information_schema` view shows zero tables, producing the "tables don't exist"
  misreading; app tables also live in schema `booksmart_data`, so `\dt` in public shows
  none of them); (2) host port 5432 was NOT published — a non-forced
  `docker compose up -d timescaledb` recreate silently dropped the port binding
  (PortBindings={} despite compose config rendering it); `--force-recreate` applied it.
  Fixes: ro.sql applied (role + SELECT on all 21 booksmart_data tables + ALTER DEFAULT
  PRIVILEGES so future migrations are covered), DB force-recreated with
  `5432/tcp -> 0.0.0.0:5432` + policy retained. End-to-end proof over the frontend's
  exact path (host → localhost:5432 → booksmart_ro): staging_specialist_findings 801
  rows, signal_attempts 5193, staging_mech_directives 14, regime_transitions **11 rows —
  the live Plan 2 detector is recording real transitions**; RO writes correctly denied.
  LESSON: after any timescaledb recreate, verify `docker port booksmart-timescaledb-1`
  shows 5432 — non-forced recreates can drop it.
- **Incident 3 (2026-07-20 04:30–07:52Z, resolved) — out-of-band GC recreate rolled back
  the relaunch env; WS layer made declarative for all three products.** The frontend
  session recreated the GC container by hand (WS auth vars added, but from a PRE-REMAP
  env snapshot): GC silently lost `AI_BRIEF_MODE=mech_shadow` (briefs regressed to
  `shadow` — brain canonical), ALL FOUR regime envs (Plan 2 dark on GC; transitions
  stopped after 01:24Z while NQ kept firing), and multi-pair `RITHMIC_FRONT_MONTH_TRACK`
  — ~3.4h degraded window, evidenced by `staging_mech_directives` `shadow` rows.
  CORRECTION (verified post-fix): GCQ6:COMEX is the CORRECT active contract
  (`source=bridge_push`, Rithmic volume-based front month — the designed authority);
  the relaunch-night GCV6 rows were the CALENDAR fallback's early-roll opinion while
  the bridge was still erroring during boot order. Contract identity was never part
  of the regression. Fix (per Codex
  `gpt-5.6-sol` xhigh investigation, prompt at tasks/ws-esnq-investigation-prompt.md;
  findings verified, its generated diff's context lines were fabricated and discarded):
  compose now declares `WS_HOST=0.0.0.0` + `WS_AUTH_ENABLED=true` +
  `WS_AUTH_ALLOWED_ORIGINS` on all three app services; secrets travel via env_file ONLY —
  compose `${}` interpolation MANGLES the scrypt hash (`$` segments read as variables;
  proven in-container), so `.env.prod` stores the hash with `$$` escaping and the bridge
  blanks both WS secrets like the bot tokens. Force-recreate ×3 restored GC's full
  relaunch env (verified) and brought ES/NQ WS up: in-network probe = tokenless 101 +
  invalid-token 401 on all three (hash md5-verified in-container). RULE GOING FORWARD:
  every stack mutation goes through THIS repo's compose + `.env.prod` — hand-run
  container recreates from env snapshots are how this incident happened. Codex residual
  risks parked for the Friday agenda (F11 RESOLVED 2026-07-20 ~08:10Z, commit 60eff0a:
  NatsFeed.latest_bbo_mid wired into the CBOE feed; CBOE_BASE_URL set machine-locally
  under the operator's R6 ToS acceptance; 5,277 live SPX quotes parsed in-container):
  OPTIONS/UOA_STATUS can report falsely healthy; Signal Lab/specialist/fusion/settings
  queries not product-scoped (cross-product mixing); GC-oriented killzone session labels
  on ES/NQ sockets; WS rate-limiting keys on the proxy IP.
- **Incident 3b (2026-07-20 06:21Z + 06:41Z, resolved ~08:50Z) — the out-of-band deploys
  KEEP HAPPENING.** Two more foreign recreates this morning (not from this session):
  ES/NQ/watchdog at 06:21:32Z (current env — harmless) and GC ALONE at 06:41:01Z using
  this repo's compose but a STALE `.env.prod` copy (compose-pinned vars present,
  env_file vars old): GC regressed AGAIN to the OLD supergroup `-1003872663727` +
  `shadow` brief mode + regime dark, ~2.1h degraded (its 07:02Z/08:02Z directives say
  `shadow`; monitoring alerts posted into the OLD group — the operator saw the NEW
  group's Monitoring go silent at 06:39Z, which was the correctly-configured GC dying).
  Fixed by force-recreate from this repo (env verified: new group, mech_shadow, regime
  on, CBOE base). THE RULE IS NOW BLOCKING: deploys/recreates happen ONLY from
  `Projectsooksmart-terminal` with its `.env.prod` — any other checkout's compose or
  env copy is forbidden; the frontend session must delete/never use its own copy.
- Runbook lives in the build sheet (§Operator runbook): env kill-list verified against
  `products/profiles.py` alias table; `RITHMIC_INSTRUMENTS` must be explicitly blank
  (unset falls back to a stale `GCM6:COMEX` bridge default); `OPTIONS_PROVIDER` /
  `OPTIONS_SYMBOL` deleted so per-product defaults resolve (GC label default remains GLD
  — byte-identical); watchdog keeps consuming `TELEGRAM_GROUP_ID` from env.

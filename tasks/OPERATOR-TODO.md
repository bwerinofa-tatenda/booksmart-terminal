# OPERATOR TODO: Symbol-Agnostic BookSmart

_The symbol-agnostic build is **COMPLETE through WP9**. All WPs committed on branch `symbol-agnostic`,
gates green (zero net-new failures, GC byte-identical), per `tasks/reconciled-plan.md`. GC runs on its
**parity profile using your existing real IDs** (no action needed for GC). ES/NQ ship with **placeholder
IDs + `mode: observe`**, so they run the full pipeline but never broadcast. Nothing below blocks the code
build, and these are the human-only steps deliberately deferred. Per-WP flagged decisions and residuals are
in §F / §H._

## A. Telegram provisioning — unblocks ES/NQ delivery + the slim topology (plan A.6)
To move ES/NQ off placeholders and onto the slim per-asset topology:
1. **BotFather:** create 2 new bots (ES bot, NQ bot); GC keeps its existing bot. Record all 3 tokens.
2. **One supergroup** (Topics enabled) with topics: `gc-briefs`, `gc-signals`, `es-briefs`, `es-signals`,
   `nq-briefs`, `nq-signals`, `news` (shared). Record the 7 topic thread IDs + the supergroup chat ID.
3. **One monitoring group** (shared by all products). Record its chat ID.
4. Make all 3 bots **admins** of both groups; enable privacy-off / admin so plain-text commands route.
5. Put tokens in **per-service env** (`TELEGRAM_BOT_TOKEN` per process). Never in repo or chat.
6. Fill IDs into `config/profiles/es-draft.yaml`, `config/profiles/nq-draft.yaml`
   (`delivery.chat_id`, `delivery.threads.*`, `delivery.monitoring_chat_id`) and the GC slim-topology
   profile edit. Placeholder lines are marked `# TODO-OPERATOR`.

## B. Ratify the decisions I took to stay unblocked (override any you dislike)
- **OD-1 killzones: DROPPED entirely.** No Python killzone config surface remained in this repo
  (the 14-slot machinery was already removed), and the 4-band UTC session classifier serves all products.
  The ES calibration §5 "killzone remap" has no code target → treated as a **non-goal**.
- **OD-2 retention: IMPLEMENTED (WP5, migration `0020`).** `0020` raises `bbo_quotes` + depth/`mbp_snapshots`
  → 90d and extends `delta_metrics` → 120d, and `config.py` `retention_*` defaults were raised to match
  (the weekly `reconcile_retention_policies` job reads them, so it no longer fights
  the migration, because the old config default had silently held `bbo` at 14d). It **leaves `trades` and `options_trades`
  at 730d**, and I did NOT shrink your calibration corpus (irreversible). Plan decision-16 says "90d raw".
  **confirm whether `trades` should shrink to 90d BEFORE the migration runs** (this is the sole
  decision-16 tension, and everything else in `0020` is settled).
- **OD-7 `_SESSION_GROUP_SPANS`** stays a GC-tuned module constant. Revisit it per-product after the soak.
- **WP8 draft-template omissions (GAP-3).** `config/templates/{es,nq}-draft.yaml` transcribe the
  calibration §9 YAML verbatim **minus** the `killzones:` stanza (OD-1, no loader schema or runtime
  surface, and the 4-band UTC classifier serves all products) and **minus** the `buysell:` stanza (§5.1,
  dimension removed). `AnalysisTemplate` models neither, so the loader would hard-error on them.
  The equity-session killzone remap stays a non-goal until a killzone config surface is re-introduced.
- **ES/NQ UOA calibration: RATIFIED (no longer pending).** The premium ladders (ES $100K/$2M,
  NQ $150K/$3M), ADV seeds (ES 500 / NQ 50), and dimension weights (45/35/20) carried in the ES/NQ
  templates + `docs/{es,nq}-calibration-plan.md` §7/§9 are RATIFIED values, not placeholders. The
  **2026-07-10 live probe CONFIRMED** CME ES/NQ options entitlement + symbology
  (`docs/es-nq-options-symbology-probe.md`). **2026-07-11: the §H residual UOA-enablement set is
  CLEARED code-side and `features.uoa` is FLIPPED TRUE in both draft profiles (`mode: observe`
  unchanged, zero sends, and it was Saturday/market-closed at flip time, so only OFFLINE gates ran:
  unit/integration tests + full-suite failure-set diff).** What remains for you is the LIVE soak
  validation (**HARD STOP 4**, a market-open step): the soak checklist in the next bullet, plus
  the **E1/E2 DEPLOY RULE** in §C. **WP10 resolved the runtime-config side earlier** (detector
  config, ADV seed, options-policy trio, `CobConfig`, seeder premium multiplier).
- **WP8 ES/NQ UOA source: FLIPPED ON 2026-07-11 (observe). Your market-open soak checklist
  (HARD STOP 4).** `products/es.py` / `nq.py` carry the probe-confirmed CME options-on-futures UOA
  source (micros MES/MNQ excluded). The de-gold set (§H items 1 to 6 plus the NEW E1/E2
  exchange-scoped wildcards) landed and `features.uoa` is **true** in `es-draft.yaml` /
  `nq-draft.yaml` (`mode: observe`, so every outbound send still chokes at `telegram/bot.py`, and
  persistence runs, which IS the observe corpus). Offline gates passed, and the following are YOUR
  validation steps at the first market-open session:
  1. **First-hour discovery audit.** Per product, the first discovery log shows
     `discovered>0 matched>0` with only ES*/EW*/E{w}{A-D}/QN*/NQ* roots. Every
     `subscribe_options_underlying` carries an ES*/NQ* quarterly underlying. No OG/GC symbols appear.
     Eyeball the `Discovery excluded unsupported option instruments: product=N` line. A large
     product-reject count on day one means the monthly_roots/product_code mapping needs a
     one-line correction.
  2. **Expiry-rule empirical lock (deferred from the Saturday flip, because the market was closed).**
     Capture ONE discovery reply per product. Diff the bridge's real per-root expirations against the
     computed DRAFT rules before you trust replayed DTE. The DRAFT rules are:
     - monthly = 3rd Friday, with a holiday walk-back
     - EW{n}/QN{n} = nth Friday
     - EW/QN = last business day
     - E{w}{A-D} = nth weekday, A=Mon…D=Thu

     Any mismatch → correct `EquityIndexOptionSymbology.resolve_expiry_datetime` + its tests
     (`tests/options/test_equity_expiry_resolution.py`) in the same commit.
  3. **Expiry-week settlement check (B1b DRAFT).** In the first quarterly expiry week (Sep 2026),
     confirm every discovered root family actually streams. A silent family ⇒ flip that family's
     inclusive/strict rule in `settlement_contract`.
  4. **Walltime flag (Q2 decision).** ALL ES/NQ families carry a single 15:00 America/Chicago
     expiry walltime. AM-settled monthlies (~8:30 CT SOQ) are mis-timed ~6.5h in REPLAYED sub-day
     DTE only (live-tap expiry comes from bridge discovery). Split `RithmicOptionsSpec` into
     per-family walltimes if soak evidence demands it. Strike-interval fields remain drafts to
     finalize during the soak.
  5. **DB spot-check.** New `options_trades` rows carry `underlying` ∈ {ES,NQ} + plausible CME
     expirations. `uoa_events`/`uoa_alerts` rows accrue with ZERO Telegram sends.
  6. **Load watch.** Bridge `ActiveOptionSubscriptionCount` + SlowConsumer logs in the first
     sessions. Trim the `E*` daily roots in `es.py` (pre-authorized lever) if symbol count
     strains. Stagger ES/NQ process starts, because discovery is serialized on the one shared bridge.

## C. Hard stops. I will NOT do these, and only you trigger them
- **Execute migration `0020` against prod** (`D:/booksmart-data`). Run it only in the dark window against
  a fresh backup. I author + test it (up/down + scratch DB). I do not run it against prod.
  - **R2 (system_metrics PK surgery): scratch-verified, one path deferred to you.** `0020` swaps the
    `system_metrics` PK to `(time, component, metric_name, instrument)`. Because that table is a
    **compressed** hypertable (migration 0002), the migration `decompress_chunk`s all chunks first, then
    swaps the PK. I ran the full `0001→0020` chain on a throwaway TimescaleDB `2.26.1-pg16` container
    (`scripts/test_migrations_timescale.ps1` extended with `Assert-0020Applied`/`Reverted`): upgrade,
    GC+ES heartbeats coexisting under the 4-col PK, `downgrade -1`, and `upgrade head` all pass. The one
    path a fresh scratch DB cannot exercise is the decompress over **real historical compressed chunks**.
    Verify that against a fresh **prod backup** in the dark window before the prod run. The documented
    fallback (new instrument-keyed table + compatibility view) was NOT needed. The direct PK surgery
    succeeded. Note: the `0020` **downgrade is lossy for multi-instrument data**. It collapses rows
    sharing a `(time, component, metric_name)` key to one before restoring the 3-col PK (a rollback returns
    to the single-product world). Harmless on today's GC-only data.
- Any **`mode: live` flip**, **GC relaunch**, or **launching a live-data ES/NQ observe soak**.
  - **DEPLOY RULE (E1/E2, read before ANY relaunch):** once `features.uoa` is live on ES/NQ, NO
    process may join the shared NATS/bridge spine on a pre-E1/E2 image. In particular the future
    **GC relaunch MUST run the E1/E2-patched image** (exchange-scoped
    `rithmic.options.trade.*.{exchange}` wildcards in both the tap and the recorder): GC's option
    grammar ACCEPTS ES daily roots (`E1AN6 C4400` parses as a GC week-1 weekly), so an unpatched
    live GC process would ingest ES daily prints into GC UOA (GC broadcasts live!) and persist
    them as `underlying='GC'` options_trades rows the moment the bridge publishes CME options.
- Setting `CBOE_BASE_URL` to the free gflows endpoint / launching any ES/NQ soak **is your recorded ToS
  acceptance** (OD-5). The paid same-shape endpoint is the compliant path. The adapter is endpoint-agnostic.
- ~~REGISTER THE DOCKER AUTO-HEAL SCHEDULED TASK.~~ **DONE 2026-08-06**, by me, under a one-time
  explicit permission grant from the operator. Left in this section because the standing rule is
  unchanged: task registration is an operator action and I do not do it unasked. Registered via
  `Register-ScheduledTask` rather than `schtasks /Create`, because `schtasks`' `/TR` quoting does not
  survive PowerShell (the `^` continuation in the script header is cmd syntax and errors out with
  `Invalid argument/option - '^'`). The cmdlet form takes one level of quoting instead of three:

  ```powershell
  $action  = New-ScheduledTaskAction -Execute powershell -Argument '-NoProfile -ExecutionPolicy Bypass -File "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal\scripts\docker_autoheal.ps1"'
  $trigger = New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5)
  Register-ScheduledTask -TaskName BookSmartDockerAutoHeal -Action $action -Trigger $trigger -Force
  Set-ScheduledTask -TaskName BookSmartDockerAutoHeal -Settings (New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -MultipleInstances IgnoreNew)
  ```

  Undo is `Unregister-ScheduledTask -TaskName BookSmartDockerAutoHeal -Confirm:$false`.

  **That fourth line is not optional, and without it the whole thing is decorative.** The default
  settings `Register-ScheduledTask` applies include `DisallowStartIfOnBatteries=True`. This is a
  laptop. The first scheduled run recorded `LastRunTime` and `LastTaskResult 0` and did **nothing**:
  no log line, no state write, no probe. Task Scheduler creates the instance, then declines to launch
  the action, and reports that as success. Proven by control rather than argued: the identical command
  line run by hand wrote state at `05:57:55Z`, the task did not; after flipping the setting the task
  wrote state at `05:59:14Z`. `StopIfGoingOnBatteries` matters just as much, because it would abort a
  recovery already in flight, and the dangerous moment to be killed is between `wsl --shutdown` and
  the engine coming back.

  Generalise it: a scheduled task reporting result `0` is not evidence it ran. The evidence is a side
  effect it should have produced. Here that is `lastHealthyUtc` advancing in
  `C:\booksmart-logs\docker-autoheal-state.json`, which is the only positive signal a healthy run
  gives, since healthy runs are deliberately unlogged.

  **Verified 2026-08-06 by driving every branch for real** (`DOCKER_HOST` pointed at a dead or
  blackholed endpoint, so no wedge had to be induced):

  | Path | How | Result |
  |---|---|---|
  | healthy | live engine, `-DryRun` | exit 0 in 1s, no log line, `lastHealthyUtc` advanced |
  | wedge, fast error | `DOCKER_HOST=tcp://127.0.0.1:1` | `probes":"error,error,error"`, `wedge-detected`, exit 0 |
  | wedge, hang | `DOCKER_HOST=tcp://10.255.255.1:2375` | `probes":"timeout,timeout,timeout"` after 64s, `wedge-detected` |
  | cooldown, **dry run OFF** | `lastRecoveryUtc` = now | exit 2, `skipped reason=cooldown`, 8 containers untouched |

  The cooldown row is the one that matters: dry run was **off**, so the guard and not the flag is what
  stopped it, and that guard is what prevents a failed heal turning into a restart loop that never lets
  Postgres finish WAL replay. Detection cost is bounded at roughly 6 minutes (5-minute tick plus 3
  probes 20s apart), against the 105 minutes this cost untriggered.

  **Not verified by execution:** the DESKTOP-DOWN guard (`scripts/docker_autoheal.ps1:212`), which skips
  when the `Docker Desktop` process is absent so the script cannot override you deliberately stopping
  Docker. Testing it means stopping Docker Desktop; it is read-correct but unexercised. Also note an
  `Ubuntu-22.04` distro is installed on this host. It was **not running** during the 2026-08-06
  recovery so `wsl --shutdown` had zero collateral, but the script does not check for it, and
  `wsl --shutdown` stops every distro. If you ever leave Ubuntu running, this task will kill it.

## D. Deploy-window config refresh
- `RITHMIC_INSTRUMENTS` / `RITHMIC_FRONT_MONTH_TRACK`: refresh concrete contracts (for example
  GCQ6/ESU6/NQU6 as-of 2026-07). Verify the live front months at deploy.
- **Re-verify `alembic heads`** right before running `0020` (more cleanup migrations may have landed).
- **Bridge symbol-count headroom.** Bringing ES/NQ live adds futures + CME options-on-futures
  subscriptions on the shared Rithmic bridge on top of GC. Confirm the bridge's subscription headroom /
  ticker-plant limits before the ES/NQ deploy so the added option-chain subs do not starve GC.

## E. Branch / merge (OD-6)
- Merging `remove-buysell-program` + the symbol-agnostic branch to `main` is your call after reviewing
  the GC byte-equivalence / parity evidence.

---
_Per-WP flagged items (appended as work proceeds):_

## F. Per-WP review records
- **WP1d (silent defaults + prompt frame) — two decisions for the mandatory review:**
  1. **`ProductProse` introduced early.** The spine assigns the `<frame>` to WP1d but the prompt
     pack (§1.3) owns `spec.prose` in WP4. To render the frame from the spec byte-identically I added
     `ProductProse` now with only the two frame fields (`frame_descriptor`, `frame_tick_line`),
     transcribed verbatim from pack §2.1. WP4 extends this same dataclass with the nine persona
     strings + `vocab_tokens`. The four `_GOLDEN_*` prompt hashes did NOT move.
  2. **`volume_profile/tracker.py` uses a neutral default, not `require config`.** The plan says
     "require config" for both `for_gold()` sites, but `VolumeProfileConfig.for_gold()` is identical
     to the dataclass defaults (no gold-specific values), so requiring config would break ~40 passing
     unit tests for zero de-gold benefit. I replaced the silent preset with `VolumeProfileConfig()` —
     removes the `for_gold` reference (WP9 grep gate) with identical behaviour. `heatmap.py` (a genuine
     GC preset) DOES require config (raises), as specified.
- **WP2 (AnalysisTemplate + loader) — decisions + WP3 handoff:**
  1. **Template applied at RUNTIME now.** `main.py` resolves the active product early and loads
     `config/templates/<product_id>-default.yaml` (GC → `gc-default.yaml`), then `apply_template`
     runs the three mutators + the defaults-audit log, and the template is threaded into the five
     factories / FlowAbsorption / LargeTradeTracker / brief titles. **WP3 supersedes only the template
     SOURCE** (profile-selected `profile.template` instead of the active-product default); the
     `apply_template` + call-site threading is reused unchanged.
  2. **Schema LOCKED incl. ES/NQ extensions.** `products/templates.py` encodes the full locked schema
     (plan §WP2): the absorption/svi/heatmap extension keys + new `cob`/`tier`/`cross_context`
     sections. `gc-default.yaml` OMITS them (dataclass defaults are GC-correct). WP2 WIRES only the
     task's surfaces (5 factories, `flow_absorption`, the 2 `concentration` sites, 3 mutators, brief
     titles, `options_engine.fetch_interval_min` loader-test). `cob`/`tier`/`uoa`/`options_policy`/
     `cross_context` are schema-only (loadable, validated) until their consuming WP wires them (WP7b/
     WP7c/WP7d/WP8) — no template-schema churn expected there.
  3. **`options_engine.fetch_interval_min: 30` is carried + loader-tested only.** The real consumer
     (`main.py:2743` hardcoded 30) is wired to read it in WP7b, not here; the pin is excluded from the
     golden fixture (dataclass defaults are 20).
  4. **Decision 12 default-pinning verified.** HeatmapConfig (8 fields) + SVIConfig
     (`directional_min_buckets`) dataclass defaults were re-pinned to the GC (fixture) values and
     `for_gold/for_es/for_nq` deleted; measured zero net-new failures across the liquidity/SVI suites.
     The defaults-audit INFO log ships in the first WP2 commit (inside `apply_template`).
- **WP3 (SessionProfile + mandatory BOOKSMART_PROFILE) — NON-BLOCKING review record (gate green, proceeded):**
  - **Gate outputs.** Full baseline: **zero net-new** failures (135 fail/err == baseline, byte-for-byte;
    none removed). Golden config fixture **untouched** (Δ4 changes no config values). Ruff **no-new**
    (only the pre-existing `main.py:1892` F841 remains). 20 new WP3 tests pass (`tests/test_session_profile.py`).
    `graphify update .` run.
  - **GC byte-identity proof (3 ways).** (a) Resolving `config/profiles/gc.yaml` → its selected template
    (`gc-default.yaml`) → the six merge factories is byte-equal to the WP0 fixture (`test_profile_template_
    factories_byte_equal_fixture`); (b) the profile's chat id + 15 thread ids equal today's `TelegramConfig`
    defaults (`test_profile_delivery_map_matches_telegram_config_defaults`) → GC Telegram delivery unchanged;
    (c) the recorder's COMEX-scoped tick subjects (`rithmic.{trade,bbo,mbp}.*.COMEX`) capture the identical
    row set the old `rithmic.{dt}.>` wildcard did (only COMEX flows on GC's bridge).
  - **Decisions taken (spec-supported).**
    1. **Recorder capture scope = exchange-token subject scope** for the futures ticks (trade/bbo/mbp), driven
       by `ProductSpec.exchange`. `rithmic.options.trade.>` was left a wildcard — the options wildcard-capture
       parse-gate is WP7b (§5.7 point 4), and GC options are the only options on GC's bridge. Byte-identical
       for GC; cleanly separates a COMEX process from a CME process on the shared spine.
    2. **`group_id` now comes from `profile.delivery.chat_id`** (per plan A.3/decision 12); the per-product bot
       TOKEN + `delta_returns_mode` still come from env (`TelegramConfig`). GC chat id matches the old default.
    3. **Front-month resolution stays env-driven.** The profile drives spec/template/delivery/mode; the concrete
       active contract still comes from `RITHMIC_ROOT_SYMBOL`/`RITHMIC_INSTRUMENTS` (`ActiveInstrumentProvider`),
       which you refresh at deploy (§D). For GC both resolve GC — keep them consistent per product at deploy.
    4. **Profile schema is forward-locked.** `delivery.{tag_messages, monitoring_chat_id}` and
       `features.{uoa, cross_context}` are parsed + validated now (so the WP8 ES/NQ + A.6 slim profiles load
       without schema churn) but consumed by their WP (WP7b/WP7d/WP8). `tag_messages` prefixing is NOT wired
       into the bot yet — ES/NQ ship `mode: observe`, which suppresses every send, so it is never rendered
       until a shared-chat product goes live (deploy).

- **WP5 (DB keying + retention + news store) — gate green, decisions:**
  - **Gate outputs.** Full baseline: **zero net-new** failures (135 fail/err == baseline, byte-for-byte).
    Golden config fixture **untouched** (retention `Settings` fields are the documented WP5 delta, excluded
    from the fixture by the WP0 snapshot test). Ruff **no-new** (only the pre-existing `main.py` F841).
    New tests: `tests/test_migration_0020.py`, `tests/test_news_store.py`, updated `TestSystemMetricModel`.
    Live up/down verified on a scratch TimescaleDB (see §C, R2). `graphify update .` run.
  - **Instrument keying.** `booksmart_data.market_briefs` + `brief_failures` gained `instrument`
    (`save_brief`/`record_brief_failure` now pass the active product's root; both default to it when a caller
    omits it, so existing call sites are unchanged). `system_metrics` PK gained `instrument`
    (`MonitoringService` stamps `product_spec.root_symbol`; the watchdog's `_HEARTBEAT_QUERY` filters
    `AND instrument = :instrument` bound to `GC.root_symbol` — GC-only today, per WP1b).
  - **News store built, NOT wired into GC/ES.** `booksmart_data.news_items` + `booksmart.news.store`
    (`upsert_news_item` insert-wins + `NewsStoreReader` exposing the calendar consumer interface for
    `news: "off"` instances). Deliberately NOT wired into the GC/ES fetch/broadcast path — that is the
    decision-14 Telegram arbitration + NQ-consumption integration (later WP), and touching the GC calendar
    path now risks parity. The upsert write API + reader are ready for that wiring.
  - **UPDATE (WP8/WP10) — a `news: "off"` instance now EXISTS and runs with NO macro/news context.**
    The earlier "no `news: \"off\"` instance exists yet" note is stale: `nq-draft` ships
    `features.news: "off"` (WP8), so `main.py` builds a `NewsStoreReader` for NQ. That reader reads
    `booksmart_data.news_items` — but **no committed runtime caller invokes `upsert_news_item`** (the
    producer is decision-14, still deferred), and `EconomicCalendar` is not wired to `news_items`. So NQ's
    observe run currently has **NO economic-event / macro context** until the news-owner (a fetch/broadcast
    instance) wires the decision-14 upsert producer. Safe today (NQ is `mode: observe` → suppresses sends;
    GC/ES broadcast unchanged), but NQ analytical correctness is degraded until the producer lands.
  - **Also flagged: `features.news: "fetch"` is not yet distinguished from `"broadcast"`.** The sole
    selector (`main.py` `news_fetch_enabled = instance.features.news != "off"`) makes `"fetch"` collapse to
    the full fetch-AND-broadcast path (fetch === broadcast). Distinguishing them (fetch-without-post) is
    also decision-14. Flagged in-code at that site.

- **WP7d (cross-market ES↔NQ context block) — gate green, decisions:**
  - **Gate outputs.** Full baseline: **zero net-new** failures (135 fail/err == baseline, byte-for-byte).
    Golden config fixture **untouched** (no config values touched; `cross_context` adds no factory). Ruff
    **no-new** (only the pre-existing `main.py` F841). New: `tests/ai/test_cross_context.py` (10 tests).
    `graphify update .` run.
  - **GC byte-identity proof.** GC carries no `features.cross_context` → `main.py` builds NO binding →
    the orchestrator passes no `cross_context` kwarg. `build_brief_prompt` gained `cross_context: str = ""`
    that renders nothing when empty: `build_brief_prompt(ctx) == build_brief_prompt(ctx, cross_context="")`
    with no `CROSS-MARKET` marker (`test_brief_prompt_default_is_byte_identical`), and the pinned golden
    prompt bytes (`test_prod_orchestrator_unchanged.py`) are unchanged.
  - **Prose is VERBATIM.** The two §10 strings are byte-equal to `docs/prompt-pack.md` (guarded by
    `test_prompt_strings_verbatim_from_pack`, which skips if docs/ is absent — it is gitignored until WP9).
    Rendered right after `</frame>`, before the indicator sections.
  - **Dormant until WP8.** The machinery ships now (provider + binding + prompt seam) but is only exercised
    end-to-end once WP8 registers `products/es.py`/`nq.py` and the `es-draft`/`nq-draft` profiles set
    `features.cross_context: [NQ]`/`[ES]`. A profile naming an UNREGISTERED sibling fails open (logs a
    warning, disables the block — bulkhead: context lost, not boot), so a premature ES/NQ profile cannot
    crash startup. Cross-context boot smoke belongs to the WP8 gate.
  - **Fail-open shape I chose (ratify if you disagree).** The staleness guard renders the *unavailable*
    variant only when the sibling has bars but its latest is older than `staleness_minutes`. The
    data-present variant requires fresh bars AND a computable price/Δ%/rvol AND a headline; a sibling with
    **no bars at all**, an incomputable rvol (no prior-session history), a missing headline, or any DB error
    → the block is **omitted** (returns None), never a partial or invented-text block and never a dishonest
    "0m ago" age. rvol = today's cumulative session volume ÷ mean cumulative volume to the same
    elapsed-into-session point across up to 20 prior sessions (holiday-aware, sibling market-hours). The
    read is time-boxed (2s) so a hung DB never blocks brief generation.

- **WP8 (ES/NQ draft artifacts + Δ3) — gate green, decisions:**
  - **Gate outputs.** Full baseline: **zero net-new** failures vs `tasks/baseline-tests.txt`. Golden
    config fixture **untouched** (Δ3 `reference_price` is a ProductSpec field, excluded from the
    fixture). Ruff **no-new** on touched files. New tests: `tests/test_equity_index_calendar.py`,
    `tests/test_es_nq_products.py`, `tests/integration/test_wp8_boot_smoke.py`; `test_synthetic_feed_spec.py`
    updated for Δ3. `graphify update .` run.
  - **GAP-6 synthetic boot smoke (this WP's gate).** All three profiles boot under
    `FEED_MODE=synthetic python -m booksmart` and log the right instrument — `Active instrument:
    ESU6:CME` / `NQU6:CME` / `GCV6:COMEX` — with template-fed indicators (`LiquidityHeatmap … cluster=
    16/60/20ticks`). The UOA tap is NOT constructed (features.uoa false). The only boot error is the
    local Postgres auth (environmental, caught/degraded — not a WP8 defect). Codified deterministically
    in `test_wp8_boot_smoke.py` (no live DB/NATS).
  - **Integration fix (surfaced by the boot smoke).** `ActiveInstrumentProvider.__init__` rebuilt the
    product calendar with `type(spec.calendar)(roll_days=…)` — a GC-only single-arg reconstruction that
    broke on `EquityIndexContractCalendar` (needs root/exchange). Fixed generically with
    `copy.copy(spec.calendar)` + roll-days override (GC byte-identical). See lessons.md.
  - **Δ3.** GC `reference_price` refreshed 3400.0 → 4185.0 (2026-07-03 settle). Both consumers read it
    dynamically (`SyntheticConfig.base_price`, `NatsOptionsFeed._SPOT_FALLBACK["GC"]`), so the one-line
    spec change propagated; pinned in `test_es_nq_products.py`.
  - **Draft uoa_source values I authored (ratify at enablement).** Expiry wall-time `15:00 America/Chicago`
    and strike intervals (ES 5/25, NQ 25/100) on the ES/NQ `RithmicOptionsSpec` are placeholder drafts —
    the roots + grammar are probe-real, these numeric fallbacks are not. They have zero runtime effect
    while `features.uoa: false` (the tap never constructs). See §B.

- **WP9 (docs / env / gitignore / lessons + de-gold grep gate) — final WP:**
  - **De-gold grep gate (end state).** `rg '"GC"|GCM|for_gold|is_gc_market_open|GOLD MARKET|COMEX|"GLD"'
    src/booksmart` returns only KNOWN-BLESSED hits: the allowlist (`products/gc.py`; the deprecated
    `core/market_hours.py` + `feeds/rithmic/config.py` re-export shims; dead `core/types.py`;
    `killzones/scheduler.py` comment/docstring `COMEX` + `is_gc_market_open` prose, GAP-9) PLUS the
    GC-default-product references the plan blesses as byte-identical defaults — the GC `ContractCalendar`
    ClassVars, `ActiveInstrumentProvider` root `"GC"` compat default, `OptionsConfig.symbol="GLD"` env
    truth, the GC options-spec dataclass defaults (`products/base.py`), the `"GOLD MARKET BRIEF"` title
    fallbacks (overridden by the template title), the FROZEN GC specialist-prose token map
    (`prompt_builder.py`, byte-identity), and doc/example comments. **No net-new hardcode; nothing to
    fix.** (`client/`, `scripts/`, `tests/` keep GC literals — outside the src gate scope.)
  - **Docs whitelisted + design doc flipped.** `.gitignore` now un-ignores the 6 authority docs
    (product-config-model-design, calibration-guide, symbol-agnostic-implementation-plan,
    es/nq-calibration-plan, prompt-pack); `docs/product-config-model-design.md` status DRAFT→IMPLEMENTED.
  - **README + `.env.example` de-golded.** README tagline / config snippet / auto-roll reframed around the
    config triad + `BOOKSMART_PROFILE`; `.env.example` gained `BOOKSMART_PROFILE` (required), the
    per-product `TELEGRAM_BOT_TOKEN` note, a fuller `RITHMIC_ROOT_SYMBOL` doc, and the
    `CBOE_BASE_URL`/`CBOE_API_KEY` section + ToS caveat.

## H. Optional cleanups (non-blocking)
- **WP9 grep-gate residual — `main.py:4645` bars-exchange fallback.** The live-bar startup derives the
  exchange from `active_instrument.partition(":")` and falls back to the `"COMEX"` literal only when the
  instrument string carries no `:EXCHANGE` suffix. For any configured product the `ActiveInstrumentProvider`
  yields `ROOT:EXCHANGE` (e.g. `ESU6:CME`), so the fallback never fires — the value is inert / GC-flavoured.
  The bars feed was not in any de-gold WP's scope. Optional: derive the fallback from the active
  `ProductSpec.exchange` instead of the literal. Non-blocking; GC byte-identical either way.
- **WP3 recorder capture dedup — RESOLVED (WP10 FIX-B #9).** The council found ES+NQ sharing CME would
  double-write; WP10 FIX-B #9 added an application-level instrument-root filter (`CaptureRecorder`
  `instrument_root` → drop any futures tick whose symbol does not start with the active root), so an ES
  process keeps only ES prints and an NQ process only NQ. The original same-exchange analysis (kept below
  for context) no longer describes live behavior. — The recorder now scopes futures-tick capture by
  the instance's exchange (`rithmic.{trade,bbo,mbp}.*.{exchange}`), so a COMEX process (GC) and a CME process
  never double-write across exchanges. ES and NQ, however, **share CME** — exchange-token scoping cannot
  separate them at the NATS-subject level (the symbol is one opaque token; `*` matches a whole token, so
  there is no root-prefix wildcard). When ES and NQ run as two live CME processes on the shared spine, each
  would capture BOTH ES and NQ ticks → 2× rows for those two. Fully solving it needs per-front-month
  subscription (roll-aware) or an application-level instrument filter — deferred to WP8/deploy. Until then the
  ES/NQ stacks are `mode: observe` (WP8) and the concern is inert. Options capture is likewise still a wildcard
  (`rithmic.options.trade.>`) — its parse-gate is WP7b (§5.7 point 4).
- **WP4 — shared specialists still carry dead Buy/Sell-Program references.** OD-3 scrubbed only the top-level
  macro/trader/options skills (mirroring the on-branch `trader_expert.md`); the six shared
  `skills/specialists/*.md` were deliberately NOT scrubbed, because the WP4 GC byte-identity gate pins them to
  today's bytes (a scrub would move them). Residual program mentions remain (e.g. `cumulative_delta.md`,
  `svi.md`, `large_trades.md`, `liquidity.md`, `volume_profile.md`, `options.md`). Scrubbing them is a separate
  follow-up that MUST land together with a golden-prompt-hash + specialist-SHA refresh (the WP4 gate SHAs in
  `tests/ai/test_wp4_prompt_byte_identity.py` re-pin in the same commit) — do not fold it into token wiring.
- **WP7b — cross-source greeks/OI enrichment (designed non-goal, §5.7).** On the ES/NQ stacks the OptionsEngine
  computes per-symbol deltas/OI on CBOE legs while the UOA detector sees CME option symbols, so the symbol-keyed
  greeks/OI sinks (`main.py:1633-1634`) never match: moneyness falls back to strike-vs-`underlying_price`
  (adequate) and `volume_oi_ratio` is 0 except where a Rithmic trade tick carries OI. Optional follow-up:
  cross-source enrichment keyed by `{expiry_date}|{C/P}|{strike}` (the engine's collision-free key already
  exists — `options/engine.py:95-108`; CBOE strikes are basis-translated into futures points, so the keys are
  comparable modulo basis error). Not built in the sprint.
- **WP7b — CBOE basis carry-clamp inputs need ratification.** The additive basis is clamped to ±3× a carry
  estimate `index × (SOFR − div) × t`. The SOFR (0.043), dividend yield (0.013) and front-quarterly horizon
  (90 d) in `options/feeds/cboe_feed.py` are conservative ENGINEERING safety-clamp defaults — NOT calibration §9
  values (§9 gives no carry stanza). They only bound a wild basis; they do not size the map. Ratify or override
  (per-construction kwargs) before the ES/NQ options soak; the soak's "basis audit" (es-calibration §7) measures
  the real front-quarterly basis (~10–30 pts) against the clamp.
- **WP7b — backfill seeder premium multiplier (ES/NQ) — RESOLVED (WP10 FIX-B #3).** The DB-replay backfill
  seeder now reads `uoa_contract_multiplier` off the runtime bundle (`backfill/seeder.py`, defaulting to GC
  100) and stamps it onto every replayed `OptionTrade`; `main.py` builds the bundle with
  `uoa_contract_multiplier=product_spec.contract_multiplier` (ES 50 / NQ 20), so replayed premiums are no
  longer 2× the truth. GC stays byte-identical (100). Proven in `tests/test_wp10_fix_b_esnq.py`.
- **WP7b/WP10 — ES/NQ UOA tap GC hardwires — ALL RESOLVED 2026-07-11 (the flip landed).** The ≥6
  GC pins the WP10 council review catalogued were de-golded together, plus TWO NEW cross-process
  fixes the council set missed (E1/E2), and `features.uoa` was flipped true for ES/NQ (observe).
  Per-item disposition (commits on `symbol-agnostic`):
  1. **Discovery seed codes — RESOLVED (`78f2a2c`).** `EquityIndexOptionSymbology.
     candidate_monthly_contracts` (serial+quarterly option-expiry walk, first two months whose
     adjusted 3rd Friday ≥ today) feeds `_candidate_option_contracts` via getattr strategy
     discovery; GC keeps its OG pair derivation.
  2. **Underlying resolution — RESOLVED (`78f2a2c`).** `settlement_contract` (monthly inclusive
     `>=` via `get_front_month(expiry-1d)`; weekly/daily/EOM strict `>` via
     `get_front_month(expiry)`) feeds `_underlying_for_root`; GC keeps the OG embed +
     discovery-anchored weekly logic. DRAFT expiry-week rule — soak item 3 in §B.
  3. **Calendar — RESOLVED (`78f2a2c`).** `NatsOptionsFeed(calendar=…)` threaded from the
     ProductSpec by `create_uoa_tap_feed` (which also pins the discovery-fallback contract to the
     product front month); `None` → GC.calendar, byte-identical.
  4. **Market-hours gate — RESOLVED (`78f2a2c`).** Module-level `_market_open()` deleted; the
     discovery-retry gate and `is_market_open()`/FeedStatus read the instance market hours (ES/NQ
     honor the 16:15–16:30 ET halt + CME-equity holidays); `None` → GC.market_hours.
  5. **Recorder options underlying — RESOLVED (`9ba2d25`).** `main.py` stamps
     `options_underlying` from the active spec's UOA source (`_rec_uoa_spec.underlying`); GC ==
     env default, byte-identical rows.
  6. **Seeder replay expiry — RESOLVED (`fa03205`).** `EquityIndexOptionSymbology.
     resolve_expiry_datetime` (DRAFT rules: 3rd-Friday walk-back monthlies, nth-Friday weeklies,
     EOM last business day, E{w}{A-D} dailies, single 15:00 CT walltime) is getattr-discovered by
     the seeder with zero seeder changes. DRAFT dates + walltime — soak items 2/4 in §B.
  - **NEW: E1 (`78f2a2c`) / E2 (`9ba2d25`) — exchange-scoped options wildcards.** The tap and the
    recorder subscribe `rithmic.options.trade.*.{exchange}` instead of `.>`: GC's grammar ACCEPTS
    ES daily roots (`E1AN6 C4400` parses as a GC week-1 weekly), so an unscoped live GC process
    would ingest CME prints into GC UOA + options_trades the moment ES/NQ publish. GC's delivered
    stream today is byte-identical (only COMEX prints exist). **See the §C DEPLOY RULE** — the GC
    relaunch image MUST carry E1/E2. Optional follow-up only (deferred — touches the GC hot
    path): harden `parse_option_symbol`'s weekly acceptance to the real OG1-5/G{1-5}{M,T,W,R}
    product set.
  - **Watchdog/override/log minors — RESOLVED (`eab9c79`).** `python -m booksmart.monitoring`
    loads `.env`; `RITHMIC_CONTRACT_OVERRIDE` is validated + normalized against the profile
    product (`SYMBOL:EXCHANGE`); the options-feed failure branch logs the EFFECTIVE provider;
    `gc_market_closed` → `market_closed`; the fusion.py grid comment reads the real template
    grids (ES 16×0.25=$4, NQ 60×0.25=$15).
- **WP7c — dealer-flow adds an outbound FRED -> yfinance risk-free-curve fetch (CBOE path only).** The ported
  gflows tenor-matched risk-free curve (`options/dealer_flow.py`) calls FRED (public Fed CSV) and, on failure,
  yfinance (Yahoo scrape — same automated-use ToS grey zone as the CBOE free endpoint, R6/OD-5); it is cached 4h
  and degrades to a static ~3% curve if both are blocked, so a firewalled/egress-locked host still runs (charm /
  zero_delta just use the neutral curve). It fires ONLY when a CBOE chain is actually fetched — i.e. only after
  you set `CBOE_BASE_URL` — so it is already behind your CBOE enablement; GC never calls it. Before the ES/NQ
  options soak: whitelist `fred.stlouisfed.org` (and Yahoo if you want the fallback) on the egress firewall, or
  inject a fixed curve via `OptionsEngine(risk_free_curve_provider=…)` if outbound calls are disallowed.

## Plan 1 (emission decision) — Commit B shadow wiring (2026-07-15)

Takes effect at the NEXT process launch — relaunch is operator-only. Committed
defaults are DARK-safe: `FeaturesConfig.emission_decision` defaults to `shadow`
in code and no profile ships `enforce`; the orchestrator param defaults to
`legacy` so direct/test constructions are byte-identical.

- **Prod DB ALTERs (both attempts tables — additive, nullable, prod is DARK; run at next bring-up):**
  ```sql
  ALTER TABLE booksmart_data.signal_attempts ADD COLUMN decision_json text;
  ALTER TABLE booksmart_data.staging_signal_attempts ADD COLUMN decision_json text;
  ```
  Tests get the column free via `bd_session` `create_all`; prod needs the manual ALTER.
- **ES/NQ `emission_entry_distance_pts` — SEEDED (2026-07-15, `080325b`).** GC ships `10.0`
  (5m drift rung); ES now ships `10.0` and NQ `70.0`, each symbol's da10c4f CDF 5m drift rung
  (H3 ENTRY_SANITY armed — exercised in shadow during the soak). Re-anchor these in lockstep
  with the template ladder rungs after the ES/NQ shadow soak. ES/NQ stay shadow per their own
  checkpoints regardless.
- **Flag semantics.** `features.emission_decision: legacy | shadow | enforce` (per-product profile
  YAML). Default `shadow`: the decision is computed + persisted (attempt `decision_json`, signal
  payload `emission_decision`) with NO behavior change and an `EMISSION-DIVERGENCE` WARNING logged
  on would-block / tier-mismatch. `enforce` (Commit D) is the code-owned tier + GATED block. The
  GC relaunch flip to `enforce` is an operator deploy-time edit of the runtime profile (Plan 1
  §1.5, 2026-07-15 rollout ruling); rollback = one YAML line back to `shadow`.

## Plan 1 (emission decision) — Commit D enforcement flip (2026-07-15)

**The enforcement flip is operator-only, at deploy/relaunch time**, and is GATED on
the Commit-C replay report (`tasks/emission-replay-report.md`) approval per the
2026-07-15 rollout ruling — there is NO live shadow-soak precondition. Committed
defaults stay DARK-safe: no profile ships `enforce`; the code default is `shadow`.

- **Flip GC to enforce:** edit `config/profiles/gc*.yaml` to add
  `features.emission_decision: enforce`. Enforce mode then (a) skips the veto
  confidence downgrade (the veto reason still feeds the P1 score), (b) records a
  `GATED` attempt + returns None on any BLOCK decision (no store / no broadcast /
  no `_active_signals`), and (c) sets the code-owned `final_tier` +
  `confidence_explicit` on EMIT before dedup and the LOW-broadcast gate.
- **Rollback:** flip the one YAML line back to `shadow` (or remove the key —
  `shadow` is the default). No code path is removed; instant, deploy-time revert.
- **Post-flip monitoring:** `GATED` outcomes + `decision_json` telemetry (the
  shadow `EMISSION-DIVERGENCE` log lines never fire in enforce).
- **ES/NQ stay shadow** per their own checkpoints — do NOT flip them until their
  live shadow soak produces its own §C.2-style checkpoint evidence (decision ×
  outcome telemetry incl. a soak-exercised H3; entry-distance seeds landed in
  `080325b`, so the seed precondition is met — the soak evidence is the gate).

## Plan 2 (regime transitions) — Commit B prod DDL (2026-07-16)

- **Prod CREATE TABLE (additive; prod is DARK — run at next bring-up).** Matches
  `BdRegimeTransitionModel` exactly; note `"window"` must stay quoted (reserved
  word in Postgres):
  ```sql
  CREATE TABLE booksmart_data.regime_transitions (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL,
    instrument TEXT NOT NULL,
    axis TEXT NOT NULL,
    "window" TEXT NOT NULL,
    previous_label TEXT NOT NULL,
    new_label TEXT NOT NULL,
    kind TEXT NOT NULL,
    magnitude FLOAT,
    vol_regime TEXT,
    window_fill_pct FLOAT,
    confirmed_minutes INTEGER NOT NULL,
    grade TEXT,
    conjunction_json TEXT,
    advisory_sent BOOLEAN NOT NULL DEFAULT FALSE
  );
  CREATE INDEX ix_bd_regtrans_created_at ON booksmart_data.regime_transitions (created_at);
  CREATE INDEX ix_bd_regtrans_kind ON booksmart_data.regime_transitions (kind);
  ```
  Tests get the table free via `bd_session` create_all; prod needs this manual DDL.
- **Env flips** for the detector/advisories live in the Commit D section (per the
  2026-07-15 rollout ruling all five regime envs flip together at relaunch).

## Plan 2 (regime transitions) — Commit D enablement (2026-07-16)

- **Enable order — per the 2026-07-15 rollout ruling, ALL FIVE flip together AT
  RELAUNCH in `.env.prod`** (the earlier one-session stagger between prompt
  exposure and detector is WAIVED): `AI_PRICE_REGIME_ENABLED=true`,
  `AI_VOL_REGIME_ENABLED=true`, `BARS_LOOKBACK_HOURS=25` (co-requisite —
  `.env` currently ships 16), `AI_REGIME_TRANSITION_ENABLED=true`. LOCAL-only
  edits, never a commit. **Takes effect at next process launch — relaunch is
  operator-only.**
- **Pre-flip gate (D.6 HARD STOP):** review `tasks/regime-replay-jul8.md` (the
  July-8 replay timeline) + the advisory renderings BEFORE flipping any env.
  Weights / window-set changes go back to a planning session.
- **Tuning knobs** `AI_REGIME_TRANSITION_CONFIRM_MINUTES` / `_COOLDOWN_SECONDS`
  / `_ALIGN_DECAY_MINUTES` / `AI_REGIME_WATCH_MAX_PER_HOUR` exist for operator
  tuning ONLY on planning-session instruction.
- **Cross-effect worth knowing:** the first env pair ALSO lights the frontend's
  Regime Monitor — its `REGIME_UPDATE` websocket loop reads `get_state()` and
  broadcasts all-null rungs until these flags flip (the frontend sprint-state
  carries the mirror note: an all-· Regime Monitor before this flip is EXPECTED).
- Prod DDL for `booksmart_data.regime_transitions` is in the Commit B section
  above (additive; run at next bring-up).
- **Known limitation (council finding 2, 2026-07-16, planning item):** the detector's
  `instrument` stamp binds `active_symbol` at construction while its ladder/SVI
  getters follow contract rolls live — after a roll (e.g. GCQ6→GCZ6) evidence
  comes from the new contract but events/rows stay stamped with the old symbol
  until process restart (detector streaks + TRANSITION_ALIGN arms also survive
  the roll). §1.1 locks `instrument: str`, so the fix is a planning-session
  change; operationally: restart after rolls (quarterly; ES/NQ inherit this).
- **Council verdict + open items:** `tasks/plan2-council-report.md` (2026-07-16,
  SOUND-WITH-FIXES, all fixes landed). Two items for future forums: marks-only
  Flow/Brief rendering → planning session (ship as-is at relaunch); the
  decomposed-reversal question (FADE→opposite-ONSET signature) → the
  ≥5-session checkpoint alongside the D.6 replay review.

## Plan 3 (mech directive) — Commit B prod DDL (2026-07-16)

- **Prod CREATE TABLE (additive; prod is DARK — run at next bring-up).** Matches
  `StagingMechDirectiveModel` exactly. `brief_mode` is NOT NULL (the EFFECTIVE
  mode the row was written under — `shadow` | `mech_shadow` | `mech`; it scopes
  C.1 reference-health, so it must never be inferred from NULL brain fields):
  ```sql
  CREATE TABLE booksmart_data.staging_mech_directives (
    id BIGINT GENERATED BY DEFAULT AS IDENTITY PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL,
    cycle_id TEXT,
    panel_id TEXT,
    instrument TEXT,
    brief_mode TEXT NOT NULL,
    regime TEXT,
    bias TEXT,
    conviction TEXT,
    primary_p FLOAT,
    dimensions_aligned INTEGER,
    invalidation TEXT,
    squeeze_watch TEXT,
    alt1_bias TEXT,
    alt1_p FLOAT,
    alt1_activation TEXT,
    alt2_bias TEXT,
    alt2_p FLOAT,
    alt2_activation TEXT,
    rules_fired TEXT,
    digest_text TEXT,
    brain_regime TEXT,
    brain_bias TEXT,
    brain_conviction TEXT,
    brain_primary_p FLOAT,
    brain_malformed BOOLEAN,
    brain_text TEXT,
    match_bias BOOLEAN,
    match_regime BOOLEAN,
    match_conviction BOOLEAN,
    generated_at TIMESTAMPTZ NOT NULL
  );
  ```
  Tests get the table free via `bd_session` create_all; prod needs this manual DDL.
- **Committed default stays `AI_BRIEF_MODE=shadow`** (the mech synthesizer runs
  alongside the brain and its directive is diffed into `staging_mech_directives`;
  the brain stays canonical). The `mech`/`mech_shadow` env values are accepted from
  Commit B (forward-declarable) but only take real effect once Commit D lands the
  `generate_brief_result` `mech_override` seam — at the Commit-B tree state they
  route to the shadow branch (inert; row written `brief_mode="shadow"`). The
  relaunch flip to `mech_shadow` + the `.env.example` documentation land in D.4.

## Plan 3 (mech directive) — Commit C operator checkpoint (2026-07-16)

These are **guidance for your review, NOT auto-gates** — no code enforces them.
The mech-vs-brain diff surfaces two ways: the 24h `staging_mech_directives`
digest (`monitoring/specialist_findings_digest.py` MECH DIRECTIVE section, via
`summarize_mech_directive_diff`) and the one-shot replay report
(`tasks/mech-directive-replay-report.md`, from `scripts/replay_mech_directive.py`).

- **Interpretation aids (read the LIVE `mech_shadow` diff against these — not the
  ladder-blind replay).** Judge the numbers by:
  - **bias match ≥ 85% on cycles where the BRAIN is non-WAIT** — read the digest's
    `bias match (brain non-WAIT, C.3)` cell (`bias_match_rate_brain_nonwait` /
    `bias_match_brain_nonwait_compared` from `summarize_mech_directive_diff`), NOT
    the unscoped `bias match` cell: the unscoped rate is padded by brain-WAIT cycles
    where mech NEUTRAL trivially matches, so only the non-WAIT-scoped cell makes this
    aid operable. The synthesizer should agree with the brain's directional calls;
    sustained sub-85% is a §1-table concern, not an implementer fix.
  - **mech-only-WAIT ≤ 15%** — the synthesizer standing aside where the brain
    acted. Above 15% means the mech is over-conservative (or, live, the ladder
    reversal-gate is under-arming); take it to planning, do not tune tables here.
  - **brain-only-WAIT cycles are reviewed INDIVIDUALLY** against `brain_text`
    (populated only in `mech_shadow`): each is either a mech MISS or a brain
    HALLUCINATION — the two July-8 failure classes. A brain-only-WAIT that reads
    as a brain hallucination is retirement evidence; one that reads as a mech miss
    is a §1-table concern.
  - **reference-health (mech_shadow only):** `reference_failures` (NULL brain =
    reference-call failure) and `brain_malformed` (ungrammatical brain directive)
    are counted, never hidden — both are brain-retirement evidence. A brain that
    frequently fails or emits malformed directives strengthens the retirement case.
- **Replay caveat (do NOT read the replay as the diff).** The replay reconstructs
  from staging panel/fusion rows only; the ctx (price/value-area/events/options)
  and the **ladder** were never persisted, so the reversal-candidate gate can
  never arm and every reconstructed cycle skews BALANCE/WAIT. The current report
  shows 87/87 cycles reconstructed with the July-8 ~17:00Z cycle present
  (`dabd60df…`, brain REVERSAL_TOP/SHORT vs ladder-blind mech BALANCE/WAIT) — that
  divergence is a ladder-absence artifact, NOT the §1.10 flip. **The live
  `mech_shadow` forward diff is the authoritative evidence; the replay is context.**
- **OPERATOR CHECKPOINT (HARD STOP — reframed by the 2026-07-16 ruling).** After
  **≥ 5 sessions of live `mech_shadow` diff** reviewed alongside the replay report,
  the decision is the **BRAIN-RETIREMENT flip** (`AI_BRIEF_MODE=mech_shadow` →
  `mech`, ending the brief-brain LLM spend):
  - **approve retirement** → flip to `mech` (Commit D / D.4 seam; mech already
    canonical under `mech_shadow`, so this only drops the reference brain call);
  - **hold** → keep `mech_shadow` longer, gather more sessions;
  - **bounce the §1 tables to a planning session** — with **rollback to `shadow`**
    (brain resumes canonical, synthesizer keeps logging) if the mech directive
    itself is in question.
  The implementer NEVER adjusts the §1 tables; any table change is a planning act
  requiring new evidence (the §1.10 July-8 REVERSAL_BOTTOM vector is canonical and
  must survive any change).

## Plan 3 (mech directive) — Commit D cutover landed (2026-07-16)

Commit D shipped the `mech_override` seam on `generate_brief_result` plus the
`mech` / `mech_shadow` branches in BOTH specialist cycle methods. The committed
default is still `AI_BRIEF_MODE=shadow` (brain canonical). The deploy-time flip
matrix — an operator env edit in `.env.prod`, NOT a code change (all four values
are documented in `.env.example`):

- **Relaunch flip → `AI_BRIEF_MODE=mech_shadow`.** The mech directive becomes
  canonical from day one (it authors the bias tracker, signal loop, and Telegram
  briefs); the brain LLM runs as a `cache=False` reference call feeding the B.3
  diff (`brain_*` + `brain_text` on `brief_mode="mech_shadow"` rows). One extra
  brain call/cycle — no extra latency saving until the `mech` flip.
- **Brain-retirement flip → `AI_BRIEF_MODE=mech`.** After the C.3 checkpoint
  approval (≥5 sessions of live `mech_shadow` diff reviewed): drops the reference
  brain call entirely (ends the brief-brain LLM spend). `mech` rows carry
  `brain_*` NULL by design — excluded from C.1 reference-health / match cells.
- **Rollback at any point → `AI_BRIEF_MODE=shadow`.** Brain resumes canonical; the
  synthesizer keeps logging into `staging_mech_directives`.

Safety: mech substitution activates ONLY through the explicit cycle-produced
override, so the raw-hourly / WebSocket / cache-warm brief callers stay brain-only
regardless of the global flag. The DDL from the Commit-B section above is the only
prod schema change — no new table lands with Commit D.

## Plan 4 (archetype construction) — ES/NQ construction shadow option (operator ruling 2026-07-17)

- At the relaunch (any time once Commit 3 is deployed), ES/NQ MAY start their own
  construction soak alongside GC: add `archetype_construction: shadow` to each
  profile. The §1.3 cross-mode matrix allows (emission shadow, construction
  shadow), so this is valid while ES/NQ emission is still in shadow per the
  2026-07-15 rollout ruling. It starts accumulating the PRODUCT-SPECIFIC
  divergence/soak evidence that §4.3 requires for their separate activation —
  GC evidence is never reused for ES/NQ.
- ES/NQ construction ENFORCE stays structurally unavailable until their Plan-1
  emission decision graduates to enforce (the matrix rejects shadow-emission +
  enforce-construction at startup), and then still requires their own
  §3.5-grade evidence review and explicit operator approval.
- Rollback identical to GC: change the line to `legacy` (or remove it) + restart.

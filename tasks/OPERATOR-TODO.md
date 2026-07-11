# OPERATOR TODO — Symbol-Agnostic BookSmart

_The symbol-agnostic build is **COMPLETE through WP9** — all WPs committed on branch `symbol-agnostic`,
gates green (zero net-new failures, GC byte-identical), per `tasks/reconciled-plan.md`. GC runs on its
**parity profile using your existing real IDs** (no action needed for GC). ES/NQ ship with **placeholder
IDs + `mode: observe`** — they run the full pipeline but never broadcast. Nothing below blocks the code
build; these are the human-only steps deliberately deferred. Per-WP flagged decisions and residuals are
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
- **OD-1 killzones — DROPPED entirely.** No Python killzone config surface remained in this repo
  (the 14-slot machinery was already removed); the 4-band UTC session classifier serves all products.
  The ES calibration §5 "killzone remap" has no code target → treated as a **non-goal**.
- **OD-2 retention — IMPLEMENTED (WP5, migration `0020`).** `0020` raises `bbo_quotes` + depth/`mbp_snapshots`
  → 90d and extends `delta_metrics` → 120d, and `config.py` `retention_*` defaults were raised to match
  (the weekly `reconcile_retention_policies` job reads them, so it no longer fights the migration —
  `bbo` had been silently held at 14d by the old config default). It **leaves `trades` and `options_trades`
  at 730d** — I did NOT shrink your calibration corpus (irreversible). Plan decision-16 says "90d raw";
  **confirm whether `trades` should shrink to 90d BEFORE the migration runs** (this is the sole
  decision-16 tension; everything else in `0020` is settled).
- **OD-7 `_SESSION_GROUP_SPANS`** stays a GC-tuned module constant; revisit per-product after the soak.
- **WP8 draft-template omissions (GAP-3).** `config/templates/{es,nq}-draft.yaml` transcribe the
  calibration §9 YAML verbatim **minus** the `killzones:` stanza (OD-1 — no loader schema / runtime
  surface; the 4-band UTC classifier serves all products) and **minus** the `buysell:` stanza (§5.1 —
  dimension removed). `AnalysisTemplate` models neither, so the loader would hard-error on them.
  The equity-session killzone remap stays a non-goal until a killzone config surface is re-introduced.
- **ES/NQ UOA calibration — RATIFIED (no longer pending).** The premium ladders (ES $100K/$2M,
  NQ $150K/$3M), ADV seeds (ES 500 / NQ 50), and dimension weights (45/35/20) carried in the ES/NQ
  templates + `docs/{es,nq}-calibration-plan.md` §7/§9 are RATIFIED values, not placeholders. The
  **2026-07-10 live probe CONFIRMED** CME ES/NQ options entitlement + symbology
  (`docs/es-nq-options-symbology-probe.md`). What remains for you: flip `features.uoa` + run the live
  soak (**HARD STOP 4**), after clearing the **§H residual UOA-enablement set** (the WP10 council review
  found the tap discovery seed root is only ONE of ≥6 GC pins on the tap path — see §H, corrected). **WP10
  (the council fix phase) resolved the runtime-config side**: the UOA runtime
  (detector config, ADV seed, options-policy trio) + `CobConfig` now build from the template, and the
  backfill-seeder premium multiplier is now stamped from the active `ProductSpec` (§H updated).
- **WP8 ES/NQ UOA source is DRAFT / probe-gated (`features.uoa: false`).** `products/es.py` / `nq.py`
  carry a real CME options-on-futures UOA source (roots + spaced-symbol grammar from the confirmed
  2026-07-10 probe, `docs/es-nq-options-symbology-probe.md`; micros MES/MNQ excluded). But the
  **expiry wall-time (`15:00 America/Chicago`) and strike-interval fields are placeholder drafts** —
  finalize them when you enable the tap. `features.uoa` is **false** in both draft profiles; flipping
  it true + running a live soak is **HARD STOP 4**. Before enabling, also clear the **§H residual
  UOA-enablement set** (the WP10 council review found ≥6 GC pins on the tap path, not one — see §H,
  corrected; the backfill-seeder premium multiplier was resolved in WP10 FIX-B #3; the UOA/cob template
  sections are now wired).

## C. Hard stops — I will NOT do these; only you trigger them
- **Execute migration `0020` against prod** (`D:/booksmart-data`) — run only in the dark window against
  a fresh backup. I author + test it (up/down + scratch DB); I do not run it against prod.
  - **R2 (system_metrics PK surgery) — scratch-verified, one path deferred to you.** `0020` swaps the
    `system_metrics` PK to `(time, component, metric_name, instrument)`. Because that table is a
    **compressed** hypertable (migration 0002), the migration `decompress_chunk`s all chunks first, then
    swaps the PK. I ran the full `0001→0020` chain on a throwaway TimescaleDB `2.26.1-pg16` container
    (`scripts/test_migrations_timescale.ps1` extended with `Assert-0020Applied`/`Reverted`): upgrade,
    GC+ES heartbeats coexisting under the 4-col PK, `downgrade -1`, and `upgrade head` all pass. The one
    path a fresh scratch DB can't exercise is the decompress over **real historical compressed chunks** —
    verify that against a fresh **prod backup** in the dark window before the prod run. The documented
    fallback (new instrument-keyed table + compatibility view) was NOT needed — the direct PK surgery
    succeeded. Note: the `0020` **downgrade is lossy for multi-instrument data** — it collapses rows
    sharing a `(time, component, metric_name)` key to one before restoring the 3-col PK (a rollback returns
    to the single-product world). Harmless on today's GC-only data.
- Any **`mode: live` flip**, **GC relaunch**, or **launching a live-data ES/NQ observe soak**.
- Setting `CBOE_BASE_URL` to the free gflows endpoint / launching any ES/NQ soak **is your recorded ToS
  acceptance** (OD-5). The paid same-shape endpoint is the compliant path. The adapter is endpoint-agnostic.

## D. Deploy-window config refresh
- `RITHMIC_INSTRUMENTS` / `RITHMIC_FRONT_MONTH_TRACK`: refresh concrete contracts (e.g. GCQ6/ESU6/NQU6
  as-of 2026-07 — verify the live front months at deploy).
- **Re-verify `alembic heads`** right before running `0020` (more cleanup migrations may have landed).
- **Bridge symbol-count headroom.** Bringing ES/NQ live adds futures + CME options-on-futures
  subscriptions on the shared Rithmic bridge on top of GC. Confirm the bridge's subscription headroom /
  ticker-plant limits before the ES/NQ deploy so the added option-chain subs don't starve GC.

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
- **WP7b/WP10 — the ES/NQ UOA tap path carries MULTIPLE GC hardwires (BLOCKS live ES/NQ UOA — the residual
  code-side enablement set).** The WP10 council review corrected the earlier "SOLE remaining blocker" framing:
  the tap discovery seed root is only ONE of ≥6 GC pins on the ES/NQ UOA path. The tap CONSTRUCTS and idles
  correctly under synthetic mode (WP8 gate) — the config allow-lists (`option_products`/`weekly_option_products`)
  ARE spec-correct (ES/EW roots from `uoa_source`), and the symbology + multiplier + callback wiring are done —
  but the following GC pins must be de-golded **together** BEFORE `features.uoa` is flipped for a live ES/NQ tap.
  They were left untouched on purpose (outside WP7b's grep-anchor scope; touching the GC hot path risks
  byte-identity). Fold the whole set into the post-probe live-enablement change (hard stop 4):
  1. **Discovery seed codes** — `NatsOptionsFeed._candidate_option_contracts`
     (`options/feeds/nats_options_feed.py:994-1024`) builds `"OG" + contract.symbol[2:]` off `self._calendar`,
     so ES/NQ would send `OGU6`-style seeds instead of `ES`/`EW`. De-gold to the spec's monthly roots.
  2. **Underlying resolution** — `_underlying_for_root` (`:258-266`) returns `"GC" + root[2:]`.
  3. **Calendar** — `self._calendar = GC.calendar` (`:126`), the source feeding items 1 + 2.
  4. **Market-hours gate** — `_market_open()` (`:32-34`) returns `GC.market_hours.is_open()`; used by the
     discovery/recalibration gate (`:1204`) and the feed status (`:1245`), so the ES/NQ tap can report wrong
     status / retry during the 16:15–16:30 CME equity-futures halt.
  5. **Recorder options underlying (report B2)** — `main.py:1335` passes `options_settings.rithmic_underlying`
     (default GC / blank) into `CaptureRecorder`, which stamps it on every options row (`recorder/capture.py:355`);
     replay propagates it (`backfill/seeder.py`). Stamp from the active options/uoa spec instead
     (`_rec_uoa_spec` is already resolved at `main.py:1328`). Inert until the Rithmic options capture runs.
  6. **Seeder replay expiry (report B3)** — `backfill/seeder.py:419` falls back to GC monthly/weekly + 12:30 CT
     expiry rules for replayed ES/NQ prints (`EquityIndexOptionSymbology` has no `resolve_expiry_datetime`),
     yielding wrong DTE. Live-tap expiry comes from bridge discovery, so this bites replay only.

  **Correction:** commit `c98f764`'s "discovery roots from `uoa_source`" message describes ONLY the client-side
  discovery FILTER (the `option_products` allow-list), NOT the seed-code derivation in item 1 — the emitted
  seeds are still GC/OG. The `_market_open()` GC-pin (item 4) is contained today by main's product-hours
  supervisor; items 5–6 are inert until `features.uoa` runs the Rithmic options capture/replay.
- **WP7c — dealer-flow adds an outbound FRED -> yfinance risk-free-curve fetch (CBOE path only).** The ported
  gflows tenor-matched risk-free curve (`options/dealer_flow.py`) calls FRED (public Fed CSV) and, on failure,
  yfinance (Yahoo scrape — same automated-use ToS grey zone as the CBOE free endpoint, R6/OD-5); it is cached 4h
  and degrades to a static ~3% curve if both are blocked, so a firewalled/egress-locked host still runs (charm /
  zero_delta just use the neutral curve). It fires ONLY when a CBOE chain is actually fetched — i.e. only after
  you set `CBOE_BASE_URL` — so it is already behind your CBOE enablement; GC never calls it. Before the ES/NQ
  options soak: whitelist `fred.stlouisfed.org` (and Yahoo if you want the fallback) on the egress firewall, or
  inject a fixed curve via `OptionsEngine(risk_free_curve_provider=…)` if outbound calls are disallowed.

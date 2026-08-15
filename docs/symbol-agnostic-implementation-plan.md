# Symbol-Agnostic BookSmart — Implementation Plan

**Status:** ✅ **IMPLEMENTED.** Corrected 2026-08-15. ~~PROPOSED — awaiting operator confirmation of the settings shapes in Appendix A. No implementation yet.~~ The product-config model this plan specifies is live: `src/booksmart/products/` carries `base.py`, `gc.py`, `es.py`, `nq.py`, `registry.py`, `templates.py`, `profiles.py` and `cme_holidays.py`, and ES and NQ run in production against it. `docs/product-config-model-design.md:3` has read IMPLEMENTED since; this header is the half that never got updated, and the two have disagreed for weeks. Read this document as the design record, not as a work list. ⚠️ One line below is now actively misleading and is corrected in place: `for_gold()` retirement is **done**, and `rg "for_gold" src/` returns nothing at all.
**Implementer:** Opus 4.8 (xhigh). All design/architecture decisions are pre-locked across this plan and its companions — implementation is transcription + wiring, not design.
**Companion sources (implementation-time inputs):** `docs/es-calibration-plan.md` + `docs/nq-calibration-plan.md` (every ES/NQ template value, §9 of each) · `docs/prompt-pack.md` (every prompt-surface string, verbatim).
**Date:** 2026-07-05
**Branch:** `sprint/booksmart-data`
**Note:** `docs/*` is gitignored; WP9 adds the `!docs/` whitelist entries for this file and its companions.
**Revision 2026-07-07 (operator):** shared-spine deployment (one bridge / one NATS / one shared DB), slim Telegram delivery, mandatory profile + `for_gold()` retirement, news ownership, cross-market context (WP7d), 90d raw retention — locked decisions 11–16 and the rewritten A.5/A.6 supersede earlier text where they conflict.

## Context

BookSmart is hardwired to COMEX gold futures: C# Rithmic bridge → NATS → Python pipeline (absorption, buy/sell programs, delta, SVI, volume profile, large trades, liquidity heatmap, options GEX/UOA) → LLM briefs/signals → Telegram. The GC coupling is smeared across `for_gold()` presets, a GC-only contract calendar, `is_gc_market_open()` at ~15+ sites, OG-hardcoded options symbology, gold prose in AI skills, module-constant tunables, and silent `"GC"`/`"GCM5"`/`"COMEX"` defaults.

**Goal:** any futures product runnable from configuration — with GC analysis behavior provably unchanged (its configuration is production-proven; prod is currently dark pending the data-sprint relaunch, and the golden snapshot keeps the refactor honest). Honest scope statement: analysis tuning, delivery, and mode become pure config; onboarding a brand-new product family additionally needs one small spec module (~50 lines of facts-with-behavior: calendar rule, hours, symbology) — that is deliberate (decision 1), not a gap.

**Foundation:** the repo's own `docs/product-config-model-design.md` (DRAFT v1, decisions D1–D10, migration steps 0–6) specifies the 3-layer model this plan implements. Its claims were verified against current code and extended where incomplete (contract-multiplier field, calendar *rules* vs month lists, tunables it missed, container visibility of `config/`). Template values are transcribed **from code** (`for_gold()` + `options/uoa/calibration.py`), not from `docs/indicator-suites-reference.md`, which has drifted.

## Locked decisions

1. **Architecture = the design doc's triad** — ProductSpec (typed Python + registry) / AnalysisTemplate (YAML) / SessionProfile (YAML, `BOOKSMART_PROFILE`). Alternatives rejected: everything-YAML (calendar/symbology are behavior needing tests; a declarative rule-DSL is more code than per-product modules); extending `for_gold()`-style code presets (new product = code churn everywhere, calibration buried in code); env-only (100+ tunables unmanageable).
2. **Precedence, exactly:** `env var > template value > for_gold() dataclass default`. Verified against the per-field merge in `config.py:492–707`; the template becomes the middle tier of the existing merge. Flat env stays global (design doc D5). Exception: **instrument facts (e.g. `tick_size`) are spec-owned** — templates may not set them (loader rejects), factories inject them from the spec; explicit env override retained. **End-state (decision 12):** after WP2's transcription is golden-proven, the `for_gold()` tier is deleted — precedence becomes `env var > template value > dataclass field default`, with `gc-default.yaml` carrying the former preset values.
3. **Single active product per process** (Pattern 3-compatible). The repo's sprint plan explicitly forbids in-process multi-product; the config triad is runtime-agnostic either way. Concurrent multi-product runtime stays out of scope.
4. **Proof products: ES + NQ.** They prove the plumbing (different calendar *rule*: quarterly third-Friday vs GC's prior-month rule; different month set; hours variant with an extra intraday break; a second options-source pathway — decision 9) **without** Rithmic options-symbology guessing. SI/CL become follow-ups via the calibration guide (`docs/calibration-guide.md`) after a probing session. The dead `for_es()/for_nq()` presets are superseded by the calibration docs.
5. **Scope: backend only** (operator direction) — WP0–WP9 below. The React client stays a GC-only scaffold; all client de-golding is a non-goal. Natural checkpoint after WP3 (core triad landed, GC byte-equivalent) where work can pause if priorities shift.
6. **Two intentional behavior deltas — everything else is golden-enforced byte-equivalent.** Flagged per AGENTS.md's no-silent-fixes rule; approving this plan approves them:
   - **Δ1 (WP1):** `RithmicOptionsConfig.options_underlying_contract` no-env default changes from the stale literal `"GCM6"` (an expired contract) to *derived from the active front month*. Env override (`RITHMIC_OPTIONS_UNDERLYING_CONTRACT`) unchanged.
   - **Δ2 (WP6):** synthetic-feed GC base price `2350.0` → `spec.reference_price` (today's options spot-fallback value). Affects `FEED_MODE=synthetic` only.
   - **Δ3 (WP8):** GC `reference_price` refreshed `3400.0` → `4185.0` (gold settled 4,187.3 on 2026-07-03 — the 3400 fallback is 23% stale). Supersedes Δ2's landing value (synthetic base becomes 4185). Touches only the synthetic base and the options spot fallback; no analysis math reads it.
   - **Δ4 (WP3):** `BOOKSMART_PROFILE` becomes REQUIRED — startup fails loud when unset (the implicit-GC env-only boot path is not built; decision 12). A deployment-contract change, not an analysis change: with `config/profiles/gc.yaml` set, output is golden-identical.
7. **DB gaps are sanctioned here.** AGENTS.md says `market_briefs`/`system_metrics`/`HedgingPressureModel` gaps are "intentionally unfixed — don't touch in *unrelated* work". This refactor is the related work those were deferred for; WP5 fixes the first two, leaves `HedgingPressureModel.symbol` naming alone.
9. **ES/NQ options come from CBOE index chains (SPX→ES, NDX→NQ), not CME options on futures** (operator direction 2026-07-06: CME ES/NQ options are thin; the index complexes carry the gamma that moves these products). Consequences: options is a FIRST-CLASS dimension for ES/NQ (prompt-pack posture reversal); the feed is a REST snapshot adapter (WP7b) with in-adapter basis translation to futures points; UOA runs snapshot-grade (VOLUME_SPIKE + live OI ratios; BLOCK_TRADE/SHORT_DATED_OTM structurally unavailable without trade prints); NDX trades RTH-only → the NQ options dimension votes only in RTH. Rithmic options probing is no longer a prerequisite for ES/NQ.
10. **AGENTS.md norms honored:** spec to `tasks/todo.md` before implementation; `python -m pytest tests -q` + `python -m ruff check src scripts tests` per WP (no CI exists); `graphify update .` after each WP; `tasks/lessons.md` entry at the end; no `BaseFeed`/`BaseOptionsFeed` interface changes anywhere in this plan; clean commit messages, no AI attribution.
11. **Shared-spine deployment (operator, 2026-07-07):** ONE Rithmic bridge (additive subscriptions, single login), ONE NATS, ONE shared TimescaleDB `booksmart` — three per-product BookSmart processes on top. Supersedes the per-product full-stack isolation A.5 previously specified and WITHDRAWS the `booksmart_es`/`booksmart_nq` DB naming. Rationale: the schema is instrument-keyed by design; the DB is the operator's indicator console (one endpoint); cross-market context (decision 15) becomes a SQL read; per-product DBs on one machine isolate little that matters; the single-Rithmic-login constraint is satisfied structurally. Bulkhead rules in A.5 keep one pipeline's death from touching the others.
12. **Mandatory profile + `for_gold()` retirement (operator, 2026-07-07):** `BOOKSMART_PROFILE` is required (Δ4). WP0's fixture captures the `for_gold()` values FIRST; WP2 proves `gc-default.yaml` byte-equivalent; then the `for_gold()/for_es()/for_nq()` classmethods are DELETED (the dead ES/NQ presets with them). Dataclass field defaults remain as the structural bottom tier, pinned by the fixture; a startup **defaults-audit log** lists every template-omitted field per section so inheritance is visible, never silent.
13. **Telegram topology (operator, 2026-07-07):** ONE supergroup with per-asset `briefs` + `signals` topics plus ONE shared `news` topic; a separate monitoring group shared by all products; **per-product bot tokens** (Telegram allows one `getUpdates` poller per token — three processes on one token would 409; separate tokens also isolate rate budgets). Delivery maps become **whitelists**: a category absent from `delivery.threads` is suppressed at the send choke point (indicator detail lives in the shared DB instead — WP5 persistence audit). Messages carry a product tag when `delivery.tag_messages: true` (default false → GC parity). The 16-topic layout survives only in A.3's parity profile; the slim topology lands as a deploy-time profile edit once the operator's group/topic ids exist (A.6).
14. **News ownership (operator, 2026-07-07; DB store added per operator direction 2026-07-07):** news/econ state becomes DB-backed — the audit found none existed (in-process only) and the operator opted to build the store (WP5: `booksmart_data.news_items`). `features.news` becomes `broadcast | fetch | off`: GC = `broadcast` (gold-shaped feed), ES = `broadcast` (equity feed), NQ = `"off"` — no fetch, NQ briefs read the store. **Insert-wins arbitration replaces domain ownership for dedup:** every fetching instance upserts items by natural key (`ON CONFLICT DO NOTHING`) and a `broadcast` instance posts ONLY items its own insert created — the shared topic gets each item exactly once even where the gold and equity feeds overlap (CPI/FOMC — they fetch the same Forex Factory calendar, relevance tags being a non-goal), and if one broadcaster is dark the other's inserts win and post, so the broadcaster-dark exception shrinks to items only the dark instance's filter captures.
15. **Cross-market context (operator, 2026-07-07): new WP7d.** ES and NQ briefs each carry a sibling-context block (price, session Δ%, relative volume, latest sibling brief headline) read from the shared DB, staleness-guarded (>30 min → labeled unavailable, block omitted), never blocking, never a hard dependency. GC cross-context deferred. Prompt text verbatim in `docs/prompt-pack.md` §10.
16. **Retention (operator, 2026-07-07; reconciled with code in review 2026-07-07):** raw tick-grade hypertables (`trades`, `bbo_quotes`, depth/MBP snapshots) keep **90 days**; `delta_metrics` EXTENDED to ≥120d (0016 set 30d, which truncates the lock window); `minute_bars` indefinite. Alert/event/brief tables KEEP the data sprint's existing plain-table prunes (`main.py:699` `_plain_table_prune_targets`: indicator events 365d, `market_briefs` 365d, `brief_failures` 90d, signal corpus 730d) — the earlier "indefinite" wording is WITHDRAWN as inaccurate; those windows exceed every calibration need. Revisit only on disk pressure.

## Architecture (what gets built)

**ProductSpec** — frozen dataclass in new `src/booksmart/products/` package, `registry.py` keyed by `product_id` (unknown id → loud KeyError, never a gold fallback):
`product_id, name, root_symbol, exchange, tick_size, tick_value, contract_multiplier` (design doc omitted it; `gex.py:13`/`engine.py:332` need it — kept explicit, not derived), `price_decimals, unit_label` ("USD per oz", for the prompt frame), `reference_price` (3400.0 — options spot fallback + synthetic base), `calendar: ContractCalendar`, `market_hours: MarketHoursSpec`, `options: OptionsSpec | None`.
`OptionsSpec`: monthly/weekly roots, symbology grammar object (wraps today's `build/parse_option_symbol` verbatim for GC), expiry walltime + tz, strike intervals, OIC proxy (`"GLD"`, stock_id 18838). No `NatsKeys` helper (subjects are built inline today; abstraction would be speculative).

**AnalysisTemplate** — YAML in new `config/templates/`, typed loader (unknown keys → error, to catch typos; missing sections → None → defaults tier). Sections: the 6 factory-backed indicator configs, plus the surfaces the design doc missed: `flow_absorption` (constructed bare at `main.py:1551`), `concentration` (three sites: `detection_manager.py:200`, `large_trades/tracker.py:55,88` — template supplies base values, per-site arg overrides preserved), `uoa` (calibration.py values + ADV seeds), `options_policy` (strike band/DTE), `killzones` (window map), `price_regime` (`delta/price_regime.py:23` ladders), `reward_floors` (`prompt_builder.py:117,119`), `bias_tracker` (`price_tolerance_ticks: 5` — stored in ticks since today's $0.50 is derived as 5×tick), `ai` (skills paths, brief titles).

**SessionProfile** — YAML in `config/profiles/`, env `BOOKSMART_PROFILE` (**required — Δ4**; unset → loud startup error naming the variable and the profiles dir; the implicit-GC env-only path is not built, decision 12). Design-doc schema (instances list) with **v1 enforcing exactly one instance**: `{instance_id, product, template, mode: live|observe, delivery: {chat_id, tag_messages, threads: {name→id whitelist}}, features: {options, news: broadcast|fetch|off, cross_context: [siblings]}}`. Delivery threads are a **whitelist** (decision 13): absent category = suppressed at the send choke point. `RITHMIC_ROOT_SYMBOL` conflicting with the profile's product root → loud startup error, never silent precedence.

**Three mechanical wiring patterns (used consistently):**
- *Factory template tier:* each `load_*_config(template: Mapping | None = None)` — one-line change to the existing per-field merge comprehension (`env if set, else template key if present, else default`). `load_large_trade_config`'s hand-expanded merge converts to the same comprehension (equivalence proven by golden test).
- *Startup `configure_*()` mutators* for module-constant tunables (`KILLZONES`, `PRICE_REGIME_THRESHOLDS`, `REWARD_*` floors, bias-tracker constants): validate then **mutate in place** (`clear()`/`update()` — `telegram/bot.py:22` import-binds the `KILLZONES` dict object, so rebinding would strand it). Called once from startup; no template → untouched. Rejected alternative: threading these through ~10 constructor chains — larger diff, zero behavioral gain in a one-product process.
- *Spec injection* at the seams: `ActiveInstrumentProvider` gains a `calendar` param (kills the hardwired `GCContractCalendar()` at `active_instrument.py:125`); market-hours gates take the spec's `MarketHoursSpec`; options config defaults derive from `spec.options`; prompt frame renders from spec.

**Container visibility (new, missed by the design doc):** compose mounts only `data/` + `skills/`, and the Dockerfile `COPY` ends at `skills/` — a new `config/` dir would be invisible in deployments. WP3 adds `./config:/app/config` mounts (booksmart + watchdog services, all three compose files — watchdog shares `.env.prod`, so a set `BOOKSMART_PROFILE` must resolve there too) and `COPY config/ config/` to the Dockerfile.

## Work packages (ordered; every WP lands with the full gate green)

**Per-WP gate:** golden snapshot equality + `python -m pytest tests -q` + `python -m ruff check src scripts tests` + `graphify update .`. Focused commit(s) per WP on `sprint/booksmart-data`.

### WP0 — Golden config snapshot test `[S]`
- **The snapshot class list is enumerated** (sweep completed 2026-07-06): the 6 `load_*_config()` outputs; bare-constructed `FlowAbsorptionConfig` (`main.py:1551`); the three `ConcentrationConfig` sites (`detection_manager.py:200`, `large_trades/tracker.py:55,88`); `HeatmapConfig`; `TierConfig` (`liquidity/tiering.py`); `CobConfig` (`liquidity/cob.py`); `VolumeProfileConfig`; `IcebergConfig` (`indicators/iceberg/config.py`). WP0 runs `rg 'class \w+Config' src/booksmart/indicators` once to confirm nothing new appeared; a new hit is ADDED to the snapshot, never skipped.
- Serialize to a normalized sorted-key dict: the 6 `load_*_config()` outputs; every bare-constructed config found by the sweep (incl. `FlowAbsorptionConfig()` and the three `ConcentrationConfig` construction shapes); `CALIBRATED_UOA_CONFIG` + ADV seeds; `OptionsConfig` + `RithmicOptionsConfig` (secret-shaped fields excluded — plus `OptionsConfig.fetch_interval_min`, which the template pins to 30 for the WP7b scheduler and is therefore verified by a spec unit test, not this snapshot; see WP2); `KILLZONES`; `PRICE_REGIME_THRESHOLDS`; `REWARD_DELTA_FLOOR`/`REWARD_RETURNS_FLOOR_POINTS`; bias-tracker `_TICK_SIZE`/`_PRICE_TOLERANCE`; `TelegramConfig` group + 16 thread ids (not token); the two brief-title literals (via signature default + source assertion until WP2 makes them config).
- **Env isolation is the hard part:** every `BaseSettings` here reads `env_file=".env"` — the "defaults" case must `monkeypatch.chdir(tmp_path)` + scrub all relevant env prefixes (`tests/conftest.py` provides only an `event_bus` fixture; no isolation exists to reuse). Two cases: clean defaults; representative env overrides (locks precedence semantics).
- Values-not-shape: the serializer may adapt across refactors; **values may never change undocumented**. Fixture: `tests/fixtures/golden_config_gc.json` (`.json`, not `.jsonl` — the latter is gitignored). Files: `tests/test_config_golden_snapshot.py`, fixture.
- **The fixture doubles as the `for_gold()` retirement baseline (decision 12):** captured from current code BEFORE any refactor, so WP2's transcription proof and the post-deletion suite both compare against it. The "clean defaults" case is retired in WP3 when the profile becomes mandatory; the fixture itself never changes for that reason.

### WP1 — ProductSpec + registry; de-gold product facts `[L — the critical WP]`
Four slices, each suite-green:
- **1a Calendar + provider.** Generalize `core/contract_calendar.py`: base `ContractCalendar(root, exchange, contract_months, roll_days)` with overridable `calculate_expiry`/`calculate_first_notice` — the GC rules (3rd-to-last business day of prior month; FND = last business day of M−2) stay in `GCContractCalendar(ContractCalendar)` with its ClassVars, so `tests/test_contract_calendar.py` passes untouched. Month-code maps go module-level. New `products/{base,gc,registry}.py`; GC spec content transcribed from code. `ActiveInstrumentProvider` takes `calendar` (default: registry lookup by root); root/exchange ctor defaults come from spec.
- **1b Market hours.** `MarketHoursSpec` (tz, open/close, daily break, `extra_breaks: tuple = ()` — empty for GC, needed for ES's 16:15–16:30 halt; holidays map) with `is_open/get_closure_reason/get_market_status` ported from `core/market_hours.py` (logic is already shape-parameterized). All production call sites switch to the injected spec: `main.py` (~15 sites + `_current_gc_session_open()` helpers at :197–232), `monitoring/service.py`, `monitoring/watchdog.py` (ctor param), `killzones/scheduler.py:10`, `options/feeds/nats_options_feed.py`, and **`backfill/orchestrator.py:16,901` + `backfill/seeder.py:16,66`** (review finding — previously omitted sites; unmigrated, ES/NQ backfill would use GC hours and poison the day-1 anchors). `is_gc_market_open` becomes a deprecated shim **delegating to the GC spec via lazy import** (single source of truth, no import cycle, no divergence); `is_maintenance_window` stays module-level (Rithmic platform fact, not product). `CME_HOLIDAYS_2026` moves to a shared CME-exchange table in `products/`.
- **1c Options spec.** Symbology grammar object on `OptionsSpec` absorbing `build/parse_option_symbol` + roots (`options/feeds/config.py:21–56, 222–320`) — GC grammar verbatim. `OptionsConfig.rithmic_underlying`/`symbol`(GLD proxy) and `RithmicOptionsConfig.underlying`/`exchange`/expiry-walltime/strike-interval defaults derive from spec (env still wins). `options_underlying_contract`: **Δ1** — derived from front month when env unset. `_SPOT_FALLBACK` (`nats_options_feed.py:638`) → `spec.reference_price`. `gex.py:13` + `engine.py:332` multiplier → `spec.contract_multiplier`. **`ProductSpec.options` becomes a small discriminated union:** `RithmicOptionsSpec` (GC — today's fields verbatim) | `CboeIndexOptionsSpec(underlying_symbol, endpoint_path, translation="additive", strike_band_pct=0.04, max_days_to_expiry=45, poll_minutes=10, rth_only)` (ES: `_SPX`, `rth_only=False`; NQ: `_NDX`, `rth_only=True`) — consumed only by the feed factory (WP7b); the GEX/hedging/UOA analytics stay source-agnostic.
- **1d Silent defaults + prompt frame.** Kill or spec-derive: `heatmap.py:60` + `volume_profile/tracker.py:53` `for_gold()` hard defaults (require config), `nats_feed.py:297,337,701` + `backfill/orchestrator.py:806,811` `"COMEX"` defaults (spec exchange), `websocket/server.py:832` root default (active spec root — kept as a default for compat), `historical_levels._gold_root()` (spec root, length-agnostic), `bias_tracker.py:28–29` tick from spec. `prompt_builder.py:1792–1800` frame renders `name/tick_size/tick_value/unit_label` from spec; `:416,1778` `context.get("instrument","GC")` fallbacks → active product's resolved symbol + warning log (never literal "GC"). UOA ADV seed constants renamed spec-agnostic (values move to template in WP2). `core/types.py:136–156` `Instrument/GOLD/ES/NQ` dead code: untouched, flagged for later cleanup.

### WP2 — AnalysisTemplate + loader; `gc-default.yaml` `[M]`
- Add `pyyaml>=6.0` to `pyproject.toml` (verified absent). Template dataclass + loader (`products/templates.py`); factories gain the template tier; `configure_killzones/configure_price_regime/configure_reward_floors/configure_bias_tracker` mutators added with current values as untouched defaults; `FlowAbsorptionConfig`/`ConcentrationConfig` construction sites take template-fed values (per-site arg overrides preserved); killzone scheduler/bot consume the configured dict; brief titles (`formatters.py:1109` default, `main.py:2593`) become template-fed (`brief_title`, `daily_brief_title`).
- **Template schema (locked 2026-07-06):** sections/keys = exactly `gc-default.yaml` (Appendix A.2) **plus** the ES/NQ-required extensions whose dataclass defaults are gold-tuned: `absorption.{break_band_ticks, hold_band_ticks, sweep_min_volume}` · `svi.divergence_min_price_move` · `heatmap.{block_min_size, near_max_ticks, medium_max_ticks, verified_band_dollars, approach_ticks, acceptance_min_volume, acceptance_max_beyond_ticks, s1_flip_min_volume, tier_min_t1_distance_ticks, tier_front_run_ticks, tier_strong_front_run_ticks, regime_range_max_shift, regime_breakout_shift, regime_trend_shift}` · new section `cob: {ladder_window_dollars, bin_dollars, block_min_size, block_window_dollars, verified_band_dollars}` · new section `tier: {block_min_size, min_t1_distance_ticks, front_run_ticks, strong_front_run_ticks, verified_band_dollars}` — wired to the `CobConfig`/`TierConfig` construction sites · new section `options_engine: { fetch_interval_min }` — WP7b's poll cadence. **GC pins 30 explicitly in `gc-default.yaml`** (review finding: the dataclass defaults are 20 — `config.py:120`, `options/config.py:17`; today's 30 is a `main.py:3245` hardcode, so omitting the key would silently flip GC to 20); ES/NQ drafts set 10. Because this pin (30) deliberately differs from the `OptionsConfig` dataclass default (20), `fetch_interval_min` is EXCLUDED from the WP0 byte-equivalence snapshot and asserted instead by a dedicated spec unit test (the loader yields 30 under `gc-default.yaml`) — the same out-of-fixture treatment Δ2/Δ3 get (verification item 1), so the WP2 `(fixture) ≡ (gc-default.yaml)` gate stays green. Post-WP7b `main.py:3244` and the OIC `factory.py:111` poller both read this one value, keeping scheduler and feed cadence single-sourced. `gc-default.yaml` does NOT set the extensions (its dataclass defaults are already correct → golden gate unaffected); the ES/NQ drafts DO (values: calibration docs §9).
- `config/templates/gc-default.yaml` transcribed from code values (see Appendix A). **`ai.skills` points at the CURRENT root-level `skills/*.md` paths** (files move in WP4 — avoids referencing paths that don't exist yet).
- Template schema addition: optional `cross_context: { staleness_minutes: 30 }` section (consumed by WP7d; absent → feature inert).
- Gate: golden equality with **no template** AND with **gc-default.yaml explicitly passed** (proves transcription is byte-equivalent) — run BEFORE the deletion step below; after deletion, the template-passed case must still equal the fixture.
- **`for_gold()` retirement (decision 12), same WP, after the gate is green:** delete the `for_gold()/for_es()/for_nq()` classmethods; the factories' bottom tier becomes the dataclass field defaults (values pinned by the WP0 fixture). Add the **defaults-audit startup log**: one INFO line per section listing template-omitted fields resolving to dataclass defaults — visible inheritance, never silent (the gold-tuned-defaults trap countermeasure).

### WP3 — SessionProfile + mandatory `BOOKSMART_PROFILE` `[M]`
- Profile loader (`products/profiles.py`, v1 = exactly one instance); `config/profiles/gc.yaml` (A.3 — the 16-thread PARITY map, byte-equal to today's env deployment). **`BOOKSMART_PROFILE` unset → loud startup error (Δ4)** — no implicit-GC path (decision 12). `TelegramConfig`'s 16 flat thread ids become the GC delivery map (env shim: explicitly-set env ids override profile values for whitelist-present categories only — see the whitelist bullet; one precedence rule everywhere). The three inbound-input threads (Large Trades, Liquidity, Key Levels) keep working via the name→id map.
- **Delivery whitelist (decision 13):** the send choke point in `telegram/bot.py` resolves each category through `delivery.threads`; a category absent from the map is logged-and-suppressed. A.3's parity map lists all 16 → GC output unchanged; the slim topology (A.6) is a deploy-time profile edit once the operator's supergroup/topic ids exist. `delivery.tag_messages: true` prefixes every outbound message with `[<product_id>]` (default false → GC parity; required in shared chats). Schema carries optional `delivery.monitoring_chat_id` (A.6): when set, the monitoring category routes to that separate chat (plain chat id, no thread); absent → monitoring resolves through `threads` as today. **Env-override scope (review finding):** explicitly-set `TELEGRAM_*_THREAD_ID` env values override ONLY categories already present in the profile's whitelist — env can never resurrect a suppressed category.
- **`features.news: broadcast | fetch | off`** (decision 14): `broadcast` = fetch + write the DB store + post to the shared topic (post only items whose insert won — WP5); `fetch` = fetch + write the store, post nothing; `off` = no fetch — brief news context reads the store (NQ's mode). A boolean `news` value is rejected by the loader with a message naming the enum (`options` stays boolean) — the guard exists because YAML 1.1 parses bare `off` as `False`; profiles must write `"off"` quoted.
- `mode: observe` = drop at the same outbound choke point (log + suppress); DB/logs/websocket unaffected. (Monitoring-thread exemption noted as follow-up if the first soak needs it — not built speculatively.)
- `main.py` startup order: resolve profile → spec + template → configs/mutators → constructors. Recorder/capture NATS subjects scoped to the instance's instruments (A.5 wildcard-capture rule — no cross-product duplicate rows). Dockerfile `COPY config/ config/` + compose `./config:/app/config` mounts (booksmart + watchdog services; per-service `BOOKSMART_PROFILE` + `TELEGRAM_BOT_TOKEN` env in the shared-spine compose — A.5).
- Gate: golden equality — gc profile ≡ gc profile+template ≡ the WP0 fixture; unset-profile startup fails with the exact documented error.

### WP4 — Skills reorg + prompt de-golding `[M]` (grew from [S]: consumes the verbatim prompt pack)
- **Single text source: `docs/prompt-pack.md`. All prose is FINAL there — the implementer copies, never authors.** Architecture per pack §1: top-level skills fork per product (`skills/{gc,es,nq}/{market_macro,trader_expert,options_flow}.md`; gc = current files moved unchanged); the seven `skills/specialists/*.md` stay SHARED and gain `{{token}}` placeholders substituted at load (token table + per-file old→new patches: pack §5); code personas parameterize via new frozen `ProductSpec.prose` (`noun`, `noun_exchange`, `noun_hyphen`, `frame_descriptor`, `frame_tick_line`, `vocab_tokens`) covering all NINE sites (pack §2.2: `prompt_builder.py:399, 472, 1794, 1795, 2177, 2185`; `eval.py:222, 277`; `orchestrator.py:2380`); `output_quality._MARKET_TOKENS` drops `"comex"`/`"gold"` literals and unions `spec.prose.vocab_tokens` (pack §2.3).
- ES/NQ skill files are BUILT per pack §6–§8 (copy gc file → apply that product's patch list, exemplar numeric maps, section replacements, options-FIRST-CLASS posture per pack §4). Not stubs — full pre-authored content. `gc-default.yaml` `ai.skills` → `skills/gc/*` same commit; ES/NQ templates already point at `skills/{es,nq}/*`. Compose `./skills:/app/skills` mount already covers subdirs.
- Gate: **byte-identity for GC** across all nine persona strings + the rendered frame + all seven token-substituted specialists + brief titles (pack §1 item 5). Unresolved `{{…}}` after substitution → startup error. Any OLD-string patch mismatch → stop and surface (never adapt).

### WP5 — DB keying gaps + retention + persistence audit `[M]`
- Alembic 0018 (verify actual head first — files show 0017): `market_briefs` + `brief_failures` gain `instrument` TEXT NOT NULL (backfill `'GC'`, writers updated to pass the active product); `system_metrics` PK gains `instrument` — **prod is dark (no live writers), so the migration runs in the dark window against a fresh full backup**; verify Timescale hypertable PK-change mechanics on 0002's table first; if PK surgery is still ugly, fallback = new instrument-keyed table + compatibility view (decided inside the WP, documented in the migration). Up/down migration tests. Verify-list (fix only if broken): signals SQLite repo, bias-tracker state, econ-calendar state, `minute_bars` keying. `HedgingPressureModel.symbol` naming untouched.
- **Retention policies (decision 16, reconciled with the data sprint's 0016):** 0016 already bounded retention (e.g. `delta_metrics` = 30d; trades/minute_bars compression 3d→14d). This WP sets raw tick-grade hypertables (`trades`, `bbo_quotes`, depth snapshots) to **90d** and **EXTENDS `delta_metrics` to ≥120d** — the calibration lock harness needs ≥30 *trading* days (~45 calendar) of per-tf |delta| history, which 0016's 30d silently truncates. Keep 0016's compression windows. **The plain-table prune list (`main.py:699-730`) stays AS-IS** — it already implements decision 16's alert/brief windows (365d/90d/730d); do NOT add Timescale policies to those tables and do NOT remove the prunes. `news_items` gets NO prune target (rows are tiny). Same migration.
- **Persistence audit (decision 13 prerequisite) — matrix VERIFIED 2026-07-07 against the merged data sprint:** every broadcast category already persists — absorption (`absorption_events`), large trades (`large_trade_alerts`/`_followthroughs`), programs (`program_detections`), SVI (`svi_alerts`/`svi_metrics`), sweeps (`sweep_events`), liquidity markers → **`liquidity_dynamics`** (the legacy empty `liquidity_markers` table was DROPPED by 0017/AG-3; marker events persist via `_persist_liquidity_marker`, `main.py:1156`), key levels (`liquidity_key_levels` + periodic snapshots), volume profile (`volume_profile_snapshots`), delta (`delta_metrics`, `session_cvd.window_cvd` — column renamed by 0016), hedging (`hedging_pressure` + `booksmart_data.options_snapshots`), UOA (`uoa_events` + `booksmart_data.uoa_alerts`), briefs (`booksmart_data.market_briefs`), signals (`booksmart_data.signals` + `signal_events`; SQLite decommissioned in sprint Phase 12 — the old "signals SQLite repo" verify item is moot). Sole exception: **bias-tracker state is in-memory by design** (recomputed per brief cycle) — acceptable; bias renders in briefs. Remaining verify item: whether the sprint-rebuilt `booksmart_data.market_briefs`/`brief_failures` already carry `instrument` — if yes, 0018's column additions shrink accordingly.
- **Shared-spine watchdog keying (review finding):** the heartbeat writer stamps `instrument`, and the watchdog's `_HEARTBEAT_QUERY` (`monitoring/watchdog.py:29` — today `WHERE component='heartbeat' AND metric_name='alive'`, no product filter) gains `AND instrument = <the watchdog's product>`. Each per-product watchdog watches ONLY its product — without this, GC's heartbeat satisfies a dead ES/NQ watchdog and masks the failure. Same migration/WP as the `system_metrics` keying.
- **News/econ store (operator 2026-07-07 — build it):** new `booksmart_data.news_items` in 0018 — `id`, `kind` (`econ_event | holiday | headline`), `natural_key` TEXT UNIQUE (dedup anchor), `event_time` nullable, `title`, `impact`/`country`/`forecast`/`previous`/`actual` nullable, `source`, `first_seen_by` (instance id), `fetched_at`, `payload` JSONB. Write path: every fetching instance upserts `ON CONFLICT (natural_key) DO NOTHING`; the insert outcome feeds decision 14's insert-wins broadcast arbitration. Read path: a small store-backed reader exposing the calendar's consumer interface, used by `news: "off"` instances (NQ) — fetching instances keep today's in-memory path untouched (zero GC-parity risk). Restart re-post suppression comes free (conflict on existing key); the legacy posted-keys state file stays as-is. Retention: no prune target — rows are tiny (decision 16).

### WP6 — Synthetic feed from spec `[S]`
- `feeds/simulator/synthetic_feed.py:35–52` takes `tick_size`/`base_price` from spec (**Δ2**). No `BaseFeed` interface change. Makes synthetic mode the per-product smoke vehicle (no Rithmic entitlement needed for ES/NQ).

### WP7 — Per-chat Telegram rate limiter `[S]`
- Token bucket per `chat_id` in the `telegram/bot.py` send path (design-doc step 6; hard prerequisite before any second live chat exists). Unit tests with a fake clock. Independent of WP4–6.

### WP7b — CBOE index-options adapter (ES/NQ options source) `[L]`
- **Vendor posture (operator decision recorded here):** the adapter is built against the **CBOE delayed-quotes JSON payload shape** (`…/delayed_quotes/options/_SPX.json` / `_NDX.json`: per-leg bid/ask/last/volume/**OI**/IV/delta/gamma/theta/vega + underlying quote block; ~15-min delay). Endpoint base URL + optional auth header are config (`CBOE_BASE_URL`, `CBOE_API_KEY`), so the free endpoint, a paid CBOE product, or any same-shape mirror is a config swap. **ToS note:** automated use of the free endpoint is barred by CBOE ToS — running it is an explicit operator acceptance; the paid same-shape path is the compliant upgrade.
- **Reference implementation: gflows (github.com/aaguiar10/gflows, MIT) — the operator-designated project** (BookSmart's zero-gamma docstring already cites it). It confirms the contract verbatim: default endpoint `cdn.cboe.com/api/global/delayed_quotes/options/{ticker}.json` (env-overridable), default tickers `^SPX,^NDX,^RUT`, payload fields consumed = per-leg `iv/open_interest/volume/delta/gamma` + `data.current_price` (underlying index level) + `timestamp` (convention: payload time − 15 min), retry on 504/500, **and the identical 0DTE rule ours uses** (DTE ≤ 1 → volume-over-OI with OI fallback — `calc.py:339-364` ≡ our engine's `DTE_VOLUME_PREFERRED_MAX=1`). Port targets for the adapter: the option-symbol strike/expiry regexes (`\d[A-Z](\d+)\d\d\d`, `(\d{6})[CP]`), the interleaved call/put `data.options` parsing, and the timestamp handling.
- `CboeOptionsFeed(BaseOptionsFeed)` — non-streaming (`is_streaming()→False`, so main.py schedules `options.run()` polls; `subscribe_chain` is a no-op), `provides_greeks()→True` (vendor greeks pass through — the r=0 Black-76 recompute is bypassed; with per-leg OI, `gex_basis="oi"` becomes the norm, structurally better walls than GC's BBO-only path ever had), `is_market_open()` from the spec (`rth_only` → NDX 09:30–16:15 ET; SPX near-24×5 GTH), `fetch_chain()` = GET → parse → filter (strike band ±`strike_band_pct` of forward; DTE ≤ 45; drop zero-bid wings) → basis-translate → `OptionsChainSnapshot`.
- **Basis translation (in-adapter, additive — everything downstream runs in futures points):** F₀ = ATM put-call parity (K + C_mid − P_mid) on the nearest 0/1-DTE expiry **at the payload timestamp**; basis = own-futures price at that same timestamp (in-process bar/BBO history) − F₀; median over the last 5 fetches, clamped to ±3× the carry-formula estimate (index × (SOFR−div) × t); every strike += basis; `spot_price` = live futures mid; `spot_source="live"` only when both legs are fresh (else `"stale"` → engine skips the cycle — the existing contract, a safe no-op). The 15-min payload delay cancels out of the basis because both legs are as-of payload time. `is_weekly` := expiry is not the 3rd-Friday AM monthly.
- Wiring deltas (all enumerated, nothing else): provider enum value `cboe` + factory arm + `initialize_options_feed`; the `main.py:1827` provider gate gains `cboe` → `UOASnapshotAdapter` (volume-spike UOA from per-strike deltas between consecutive snapshots; OI push live from payload → `volume_oi_ratio` finally real); `main.py:3244` interval job reads `OptionsEngineConfig.fetch_interval_min` instead of the hardcoded 30 (GC parity requires `gc-default.yaml` to PIN `options_engine.fetch_interval_min: 30` — the dataclass defaults are 20, only the scheduler hardcode says 30; ES/NQ templates set 10); NQ polls additionally gated to RTH±15min. `options_trades` (Rithmic capture tap) stays empty on these stacks — documented, not a bug.
- Tests: recorded `_SPX.json` fixture → snapshot golden (field mapping, translation, `is_weekly`); parity-basis unit tests incl. stale-futures → `"stale"`; two-fixture UOA snapshot-adapter integration; NQ market-hours gate.
- Explicitly NOT built in v1 (non-goals): a `ratio` translation mode (QQQ/SPY ETF proxy — the escape hatch if NDX proves too thin in soak).

### WP7c — Dealer-flow enrichment: gflows port (CBOE-sourced products only) `[M]`
- **Source: gflows (MIT — attribution comment in ported modules).** Port `modules/stats.py` (numba closed-form BS delta/gamma/vanna/charm exposure kernels) plus two `calc.py` helpers: the tenor-matched risk-free curve (FRED CSV → yfinance → static-curve fallback chain, 4h TTL cache) and the exposure-profile construction.
- New hedging outputs, **additive** to the existing `hedging` dict (GC's shape untouched): `zero_delta` (delta-flip level, same linear-crossing method as zero-gamma), `net_vanna`, `net_charm` (chain-level, call−put convention), each also per DTE bucket. Rendered as one added line in the prompt hedging block and one in the Telegram digest (verbatim strings: prompt pack §4 point 5).
- **Profile grid is spec-gated:** `CboeIndexOptionsSpec.profile_range=0.50` → exposure/flip profiles evaluated across 0.5×–1.5× spot on 300 levels (gflows convention — catches far flips the narrow grid misses); the Rithmic/GC path keeps today's ±5%/201 grid → golden-safe, byte-identical.
- Rates: vanna/charm use the tenor-matched curve; the existing zero-carry Black-76 enrich path is untouched (CBOE vendor greeks bypass it anyway).
- Gate: golden GC equality (zero GC-surface change); unit tests pinned to gflows-derived fixture values; ES fixture chain → sign/magnitude sanity for zero_delta/vanna/charm.

### WP7d — Cross-market context block (ES↔NQ) `[S]`
- **Scope (decision 15):** each of ES/NQ briefs gains a sibling-context section; GC untouched (`cross_context` absent → feature inert, golden-safe).
- Data (all shared-DB reads; sibling = the one product id in `features.cross_context`): last price + session Δ% and relative volume vs own 20d pace from `minute_bars`; latest sibling brief headline from `booksmart_data.market_briefs` (instrument keying — WP5). Follow the in-repo cross-process read precedent: `ai/specialists/history.py` (data-sprint Phase 8) already reads durable history via `get_bd_session`. No cross-process RPC, no shared memory — SQL only.
- **Staleness guard:** sibling `minute_bars` older than `cross_context.staleness_minutes` (default 30) → render the unavailable variant and omit the data block; NEVER block, NEVER raise — a dark sibling costs context, not uptime (bulkhead rule, A.5).
- Prompt text **verbatim from `docs/prompt-pack.md` §10** (block + unavailable variant + doctrine lines); rendered between the instrument frame and the indicator sections.
- Tests: fixture rows → rendered block snapshot; stale-sibling → unavailable variant; absent feature → zero output (GC golden unaffected).

### WP8 — ES + NQ specs, draft templates, draft profiles `[M]`
- `products/es.py`, `products/nq.py`: `EquityIndexContractCalendar` (H/M/U/Z, expiry = third Friday of contract month, FND := expiry, roll window off it), CME equity Globex hours (using `extra_breaks` for the 16:15–16:30 halt), `options=CboeIndexOptionsSpec(...)` per WP1c (ES `_SPX`, NQ `_NDX`), reference prices flagged approximate. Calendar unit tests against known 2026 third Fridays (Mar 20, Jun 19, Sep 18, Dec 18).
- `config/templates/{es,nq}-draft.yaml`: **values are pre-derived — transcribe verbatim from `docs/es-calibration-plan.md` §9 and `docs/nq-calibration-plan.md` §9** (annotated derivations + confidence flags included there; the dead `for_es()/for_nq()` presets are superseded and stay untouched dead code). No conversion judgment at implementation time. Reference prices: ES `7550.0`, NQ `29950.0`; GC refreshed to `4185.0` (**Δ3**). ES/NQ killzone maps, `ProductProse` values, and skill files come from the calibration docs §5/§9 + `docs/prompt-pack.md`. **`features.options: true`** (CBOE source via WP7b — options is first-class for these products, decision 9); draft profiles `mode: observe`, `features.news` per decision 14 (ES `broadcast`, NQ `"off"` — reads the WP5 store), `features.cross_context` (ES↔NQ — WP7d). Shared-spine registration per A.5 — same DB, same NATS, additive bridge subscription; no new stacks.
- Gate additions: boot smoke per product — `FEED_MODE=synthetic BOOKSMART_PROFILE=config/profiles/{gc,es-draft,nq-draft}.yaml python -m booksmart` boots, indicators construct, events carry the right instrument, 10-minute soak without crash.

### WP9 — Docs, env, gitignore, lessons `[S]`
- README de-gold (tagline, config snippet, auto-roll section); `.env.example`: `BOOKSMART_PROFILE` (**required** — Δ4), per-product `TELEGRAM_BOT_TOKEN` note (decision 13), document `RITHMIC_ROOT_SYMBOL` (currently missing per AGENTS.md); **the general product-onboarding recipe is already written — `docs/calibration-guide.md`** (method, families, seed→soak→lock, onboarding checklist incl. bridge env alignment `RITHMIC_INSTRUMENTS`/`RITHMIC_FRONT_MONTH_TRACK`, zero C# code); WP9 does **not** author a recipe doc, only whitelists it. That guide is for symbols *beyond* ES/NQ (SI, CL, …) and does **not** apply to or supersede the already-written `es-calibration-plan.md`/`nq-calibration-plan.md`, which WP8 consumes. **Add `!docs/product-config-model-design.md`, `!docs/calibration-guide.md`, `!docs/symbol-agnostic-implementation-plan.md`, `!docs/es-calibration-plan.md`, `!docs/nq-calibration-plan.md`, and `!docs/prompt-pack.md` to `.gitignore`** (docs/* is ignored; the foundation design doc is currently untracked). Design doc status DRAFT→IMPLEMENTED. `tasks/lessons.md` entry.

**Dependencies:** WP0 → WP1 → WP2 → WP3 → {WP4, WP5, WP6, WP7, WP7b in parallel} → {WP7c, WP7d} → WP8 → WP9 (WP7d additionally needs WP5's `market_briefs.instrument`). Checkpoint after WP3.

## Execution & model routing

Per AGENTS.md: spec goes to `tasks/todo.md` before implementation starts; `tasks/lessons.md` reviewed at session start. **Implementer: Opus 4.8 (xhigh).** Design authority stays with this plan and its companions — implementation is transcription + wiring. Rules of engagement:
1. **Prose is copied verbatim** from `docs/prompt-pack.md` — never authored, never paraphrased.
2. **Config values are transcribed** from the calibration docs §9 — never re-derived or "corrected".
3. **Stop-on-contradiction:** if reality contradicts a spec anchor (an OLD string doesn't match, a referenced line moved, a gate fails in an unexplained way), STOP and surface it — no improvised fixes (AGENTS.md no-autonomous-fixes rule).
4. **The gates are the arbiter:** golden snapshot + byte-identity + suite + ruff close a WP — not judgment.
5. Optional delegation inside the run: **haiku** for pure YAML/docs transcription only; everything touching code paths stays with the implementer.

**No-Fable constraint (operator, 2026-07-07):** the designing model is NOT available at implementation time. This plan and its companions are the COMPLETE design authority — there is no one to ask for design intent beyond what is written. Consequences:

6. **Stop-on-gap:** if a needed decision is not answerable from this plan + companions (not contradicted — simply absent), STOP and surface the specific question to the operator. Never fill a gap with judgment.
7. **Review without Fable:** before a WP closes, its diff gets an adversarial review by a SECOND Opus 4.8 instance (max thinking) checking the diff against this plan's text — MANDATORY for WP1 and WP7b (the two largest judgment surfaces: the ~15-site market-hours migration and the most new code), recommended for the rest. The reviewer reports findings only; the implementer applies only fixes the plan's text supports, else rule 6.
8. **Operator checkpoints** unchanged: after WP3 (core triad), before GC relaunch, before any `mode: live` flip.
9. **The blast-radius design is the final backstop:** GC errors are caught by byte-equivalence before deploy; ES/NQ errors surface as out-of-band alert rates inside `mode: observe` before anything can broadcast. Errors are engineered to be detectable-before-harmful, not assumed impossible.

## Verification program

1. **Golden gate (every WP):** snapshot equality + full suite + ruff + graphify update. Fixture changes only at the enumerated deltas: Δ1 (WP1) certain; Δ2 (WP6) and Δ3 (WP8) only if their fields fall inside the WP0 snapshot scope (synthetic base and `spec.reference_price` are not in the WP0 class list — decide when WP0 fixes the scope, and cover whichever lands outside the fixture with a spec unit test instead); Δ4 changes no config values (startup contract only). Every fixture change ships with an explanatory commit message.
2. **Byte-equivalence proof (WP2/WP3):** golden values identical across (WP0 fixture) ≡ (gc-default.yaml) ≡ (gc profile), before AND after the `for_gold()` deletion. GC prompt-frame/title snapshot identical (WP4).
3. **Per-product boot smoke (WP8):** synthetic-mode boots for gc / es-draft / nq-draft profiles, correct instrument on emitted events, 10-min soak clean.
4. **De-gold grep gate (end state):** `rg -n '"GC"|GCM|for_gold|is_gc_market_open|GOLD MARKET|COMEX|"GLD"' src/booksmart` returns only the allowlist: `products/gc.py`, the deprecated `market_hours` shims, dead `core/types.py` — the `for_gold()/for_es()/for_nq()` classmethods are DELETED by WP2 (decision 12), so any surviving `for_gold` hit outside the allowlist is a bug. (Client, scripts/, tests keep GC literals — out of gate scope, documented.)
5. **Live equivalence (optional, operator-run):** the A.3 parity profile on staging vs the last known-good GC output — identical Telegram rendering (prod is dark, so this runs at relaunch rather than side-by-side).

## Non-goals (explicit)

Concurrent multi-product runtime (MS-0…7); SI/CL onboarding (needs live Rithmic options-symbology probing — recipe documents the path); ES/NQ threshold calibration (drafts stay seeded until the observe soak locks them); a `ratio` ETF-proxy translation mode (QQQ/SPY — NDX escape hatch, designed but not built); the React client entirely (symbol switcher, `useHistoryBackfill`/`chartOverlaySlice` GC hardcodes, `DateTimeKillzone.tsx` hours duplication, and the websocket hello-payload metadata that would feed them — backend-only scope); product-level LLM routing changes (`AI_*` env untouched); removing `Instrument` dead code (the `for_gold()/for_es()/for_nq()` classmethods ARE removed — decision 12 supersedes the earlier keep); `CME_HOLIDAYS_2026` refresh beyond relocation; `HedgingPressureModel.symbol` rename; econ-calendar relevance tags; cross-market context beyond the ES↔NQ v1 block (GC context, correlation analytics); a news micro-service (decision 14's ownership model instead); fleet orchestration beyond the single compose stack.

## Risks

- **R1 Golden-test env leakage** — `.env` file + ambient env contaminate the "defaults" case → WP0 isolates via tmp-cwd + prefix scrub; this is the plan's keystone, built first.
- **R2 `system_metrics` hypertable PK surgery** — unknown Timescale friction → verified inside WP5 before committing; prod is dark (zero live writers) and a full backup precedes the migration, so worst case = restore + fallback (new table + view).
- **R3 Module-mutator binding** — `KILLZONES` is import-bound in `bot.py` → mutate in place, never rebind; covered by a test asserting bot sees configured windows.
- **R4 Prompt-frame drift breaking LLM contracts** — frame text feeds specialist parsing → byte-identical GC render enforced by snapshot (WP4).
- **R5 Calibration debt masquerading as config** — ES/NQ drafts produce confidently wrong signals if run live → drafts ship `mode: observe`, every behavioral value flagged; go-live requires the recipe's calibration steps.
- **R6 Options vendor/licensing** — the free CBOE endpoint's ToS bars automated use; operator must explicitly accept that or fund the paid same-shape path; the adapter is endpoint-agnostic so the swap is config-only.
- **R7 NDX thinness** — walls may ride `volume_fallback` / low `oi_coverage`; the soak audits pin-rate and OI coverage; the QQQ `ratio` mode is the documented escape hatch.
- **R8 Basis estimator failure** — missing/stale parity leg → `spot_source="stale"` → engine skips (safe no-op) + monitoring alert; carry-formula clamp bounds drift.
- **R9 Delayed options map** — ~15-min payload lag: OI-built structure is fine, 0DTE volume reads are directional only; the skills carry this caveat verbatim (prompt pack §4) so the LLM never times entries off the options map alone.
- **R10 Shared-DB blast radius** — every migration now touches the DB all three products write → migrations carry tested up/down, run against a fresh backup, and land in the dark window where possible; the schema is instrument-keyed so one product's rows never shadow another's.
- **R11 Disk growth (ES/NQ quote volume ~10–30× GC)** — 90d raw retention (decision 16) + a disk-usage gauge in monitoring with an alert threshold; the most likely real shared-fate incident, so it gets a first-class alert.

---

# Appendix A — Concrete settings artifacts (FOR CONFIRMATION)

These are the exact shapes the implementation will produce. **All GC values below are transcribed from current code** (file:line noted per section) — nothing invented. Transcription policy: the template carries exactly the fields each `for_gold()` preset explicitly sets (plus module constants moving in); omitted fields fall through to the dataclass defaults — identical effective values, and the golden snapshot proves it. Instrument facts (tick_size) live in the spec only, never in templates.

## A.1 `src/booksmart/products/gc.py` — the GC ProductSpec

```python
GC = ProductSpec(
    product_id="GC",
    name="COMEX Gold Futures",
    root_symbol="GC",
    exchange="COMEX",
    tick_size=0.10,
    tick_value=10.0,           # $ per tick per contract
    contract_multiplier=100,   # oz per contract (feeds gex.py / engine.py, today literal 100)
    price_decimals=1,
    unit_label="USD per oz",   # prompt frame: "tick_size: 0.10 USD per oz, 10 USD per tick..."
    reference_price=3400.0,    # today's _SPOT_FALLBACK["GC"]; also synthetic base (Δ2); Δ3 → 4185.0 in WP8
    prose=ProductProse(        # WP4 prompt parameterization — GC renders byte-identical (docs/prompt-pack.md §2.1)
        noun="gold futures (GC)",
        noun_exchange="gold futures (GC, COMEX)",
        noun_hyphen="gold-futures (GC)",
        frame_descriptor="COMEX gold futures",
        frame_tick_line="tick_size: 0.10 USD per oz, 10 USD per tick per contract",
        vocab_tokens=("comex", "gold"),
    ),
    calendar=GCContractCalendar(),   # even months G/J/M/Q/V/Z; expiry = 3rd-to-last business
                                     # day of prior month; FND = last business day of M-2
    market_hours=MarketHoursSpec(
        tz="America/New_York",
        open="18:00", close="17:00",
        daily_break=("17:00", "18:00"),
        extra_breaks=(),                 # ES uses this for the 16:15-16:30 halt
        holidays=CME_HOLIDAYS_2026,      # relocated shared CME table
    ),
    options=OptionsSpec(
        monthly_roots=("OG",),
        weekly_roots=(                   # live-probed 2026-06-04, verbatim from options/feeds/config.py:30-56
            "OG1","OG2","OG3","OG4","OG5",
            "G1M","G2M","G3M","G4M","G5M",
            "G1T","G2T","G3T","G4T","G5T",
            "G1W","G2W","G3W","G4W","G5W",
            "G1R","G2R","G3R","G4R","G5R",
        ),
        symbology=GCOptionSymbology(),   # wraps today's build/parse_option_symbol verbatim
        expiry_local_time="12:30",
        expiry_timezone="America/Chicago",
        strike_interval_near=10.0,
        strike_interval_far=50.0,
        oic_proxy_symbol="GLD",          # today OptionsConfig.symbol
        oic_stock_id=18838,
    ),
)
```

## A.2 `config/templates/gc-default.yaml` — the GC AnalysisTemplate (complete)

```yaml
# Transcribed 1:1 from code. Precedence: env var > this file > dataclass default.
# The golden snapshot test proves loading this template is byte-equivalent to not loading it.
meta: { id: gc-default, product: GC, status: production, calibrated: 2026-06-04 }

absorption:                        # AbsorptionConfig.for_gold()  (indicators/absorption/config.py:50)
  trigger_volume: 50
  confirmation_window_ms: 45000
  cooldown_ms: 30000

flow_absorption:                   # FlowAbsorptionConfig defaults (constructed bare, main.py:1551)
  delta_threshold_5m: 200
  returns_floor_5m_points: 5.0
  delta_threshold_10m: 400
  returns_floor_10m_points: 10.0
  ft_returns_floor_points: 5.0
  min_window_fill_pct: 0.5
  ft_resolve_grace_s: 60.0
  cooldown_5m_s: 300.0
  cooldown_10m_s: 600.0

buysell:                           # BuySellConfig.for_gold()  (buysell_program/config.py:135)
  zscore_threshold: 1.75
  consecutive_intervals: 30
  min_active_fraction: 0.5
  termination_intervals: 20
  baseline_lag_seconds: 180
  min_regime_duration_seconds: 240
  bocpd_max_run_length_seconds: 600
  ofi_smoothing_window: 3
  ofi_baseline_seconds: 300
  reconfirmation_interval_seconds: 180
  bocpd_direction_min_zscore: 1.0
  tape_window_seconds: 60
  tape_min_ratio: 0.1
  confidence_gate: 0.6
  confidence_gate_bocpd: 0.7
  bocpd_threshold: 0.5
  concentration_low: 0.2
  concentration_high: 0.5
  concentration_weight: 0.15
  cusum_drift_k: 0.35
  cusum_z_clip: 1.5
  cusum_trigger_h: 5.0
  cusum_min_seconds: 120

concentration:                     # ConcentrationConfig defaults (3 construction sites keep their
  burst_timeout_seconds: 5.0       # per-site price_anchor / close_on_opposite arg overrides)
  price_tolerance_ticks: 2
  window_seconds: 300.0
  min_window_volume: 50

svi:                               # SVIConfig.for_gold()  (svi/config.py:110)
  bucket_volume: 500
  short_window: 10
  long_window: 50
  warm_up_buckets: 20
  directional_min_buckets: 5

large_trades:                      # LargeTradeConfig.for_gold()  (large_trades/config.py:30)
  threshold_contracts: 20
  recent_alert_limit: 10
  followthrough_1m_threshold: 100
  followthrough_5m_threshold: 500
  followthrough_1m_window_seconds: 60.0
  followthrough_5m_window_seconds: 300.0

heatmap:                           # HeatmapConfig.for_gold()  (liquidity/config.py:88); tick_size
  depth_levels: 3000               # comes from the spec, not this file
  cluster_ticks: 20
  min_cluster_persistence_pct: 0.10
  min_cluster_volume: 5
  marker_threshold: 10
  distance_clip_dollars: 200.0
  top_n_per_side: 8
  hilo_enabled: true
  naked_near_max_ticks: 200

volume_profile:                    # VolumeProfileConfig.for_gold() == dataclass defaults
  value_area_pct: 0.70
  max_hvns: 9
  hvn_prominence_pct: 0.25
  lvn_max_pct: 0.40
  naked_poc_lookback_sessions: 10
  developing_va_enabled: false
  developing_window_minutes: 120
  developing_slice_minutes: 30
  developing_min_coverage_minutes: 30

uoa:                               # options/uoa/calibration.py (calibrated 2026-06-04) + ADV seeds
  volume_adv_multipliers: { low: 2.0, medium: 5.0, high: 10.0, extreme: 20.0 }
  block_premium_usd: { min: 100000, extreme: 2000000 }
  short_dated: { max_dte: 2, max_delta: 0.30, min_contracts: 10 }
  futures_adv_seed: 200000         # today GC_FUTURES_ADV_SEED (uoa/config.py:148)
  options_adv_seed_per_strike: 500 # today GC_OPTIONS_ADV_SEED_PER_STRIKE (uoa/config.py:151)

options_policy:                    # RithmicOptionsConfig policy fields (chain-structure facts → spec)
  strike_band_dollars: 200.0
  max_days_to_expiry: 75
  weekly_max_days_to_expiry: 14

options_engine:                    # REQUIRED for parity (review finding): main.py:3245 hardcodes 30
  fetch_interval_min: 30           # today, but the dataclass defaults are 20 (config.py:120,
                                   # options/config.py:17) — omitting this key would flip GC to 20

killzones:                         # killzones/scheduler.py:46 KILLZONES (source times UTC+2)
  source_tz: "+02:00"
  windows:
    ASIA1: ["00:00", "00:40"]
    ASIA2: ["01:30", "02:50"]
    ASIA3: ["03:40", "04:40"]
    LON1:  ["06:30", "07:25"]
    LON2:  ["07:40", "08:30"]
    LON3:  ["09:40", "10:25"]
    LON4:  ["11:00", "11:30"]
    NY1:   ["13:00", "13:30"]
    NY2:   ["13:40", "14:30"]
    NY3:   ["14:40", "15:30"]
    NY4:   ["15:50", "16:20"]
    NY5:   ["16:40", "17:30"]
    NY6:   ["18:40", "19:30"]
    NY7:   ["21:20", "21:40"]

price_regime:                      # delta/price_regime.py:23 (points; 5m/10m/15m deliberately absent)
  "30m": { drift: 20.0, trend: 40.0 }
  "1h":  { drift: 20.0, trend: 40.0 }
  "4h":  { drift: 30.0, trend: 60.0 }
  "8h":  { drift: 30.0, trend: 60.0 }
  "12h": { drift: 40.0, trend: 80.0 }
  "24h": { drift: 60.0, trend: 120.0 }

reward_floors:                     # ai/prompt_builder.py:117-120
  delta:          { 5m: 200, 10m: 400, 15m: 500, 30m: 600, 1h: 800, 4h: 1600, 8h: 1600 }
  returns_points: { 5m: 5.0, 10m: 10.0, 15m: 12.5, 30m: 15.0, 1h: 20.0, 4h: 40.0, 8h: 40.0 }

bias_tracker:                      # signals/bias_tracker.py:28-29 (tick itself comes from spec)
  price_tolerance_ticks: 5         # today: 5 x $0.10 = $0.50

ai:
  skills:                          # current root paths; WP4 moves to skills/gc/ + updates this
    macro: skills/market_macro.md
    trader: skills/trader_expert.md
    options: skills/options_flow.md
  brief_title: "GOLD MARKET BRIEF"        # telegram/formatters.py:1109
  daily_brief_title: "GOLD DAILY BRIEF"   # main.py:2593
```

## A.3 `config/profiles/gc.yaml` — the GC SessionProfile

```yaml
# PARITY profile — byte-equivalent to today's env-driven deployment (the WP3 gate
# proves it against the WP0 fixture). BOOKSMART_PROFILE is REQUIRED (Δ4); this file
# IS the GC deployment. The slim delivery topology (decision 13) replaces this
# thread map at deploy time once the operator's supergroup/topic ids exist — A.6.
meta: { id: gc, description: "GC live (production parity)" }
instances:                         # v1: exactly one instance enforced
  - instance_id: gc
    product: GC
    template: config/templates/gc-default.yaml
    mode: live                     # live | observe (observe = suppress outbound Telegram sends)
    delivery:
      chat_id: "-1003872663727"    # today TelegramConfig.group_id
      threads:                     # today's 16 TELEGRAM_*_THREAD_ID values, keyed by name
        liquidity: 1037            # (ids below = current code defaults; the three inbound-input
        key_levels: 2350           #  threads — large_trades, liquidity, key_levels — keep their
        svi: 1035                  #  chat-command behavior via this name→id map; explicitly-set
        signals: 4                 #  TELEGRAM_* env vars still override, one precedence rule)
        buysell: 1033
        delta: 1041
        liquidity_marker: 11249
        hedging: 1046
        hedging_0dte: 0
        signals_staging: 0
        large_trades: 1039
        absorption: 1050
        monitoring: 1
        uoa: 2
        briefs: 3
        news: 2353
    features: { options: true, news: broadcast }   # news is an enum (decision 14) — a boolean here is rejected by the loader
```

## A.4 ES draft artifacts (WP8) — representative excerpts

```python
# src/booksmart/products/es.py
ES = ProductSpec(
    product_id="ES", name="CME E-mini S&P 500", root_symbol="ES", exchange="CME",
    tick_size=0.25, tick_value=12.50, contract_multiplier=50, price_decimals=2,
    unit_label="index points", reference_price=7550.0,          # ES settle ≈7,557 on 2026-07-03 (es-calibration-plan §2)
    # + prose=ProductProse(...) — exact ES strings in docs/prompt-pack.md §2.1
    calendar=EquityIndexContractCalendar(root="ES", exchange="CME"),  # H/M/U/Z, 3rd-Friday expiry
    market_hours=MarketHoursSpec(tz="America/New_York", open="18:00", close="17:00",
                                 daily_break=("17:00", "18:00"),
                                 extra_breaks=(("16:15", "16:30"),),   # equity futures halt
                                 holidays=CME_HOLIDAYS_2026),
    options=CboeIndexOptionsSpec(          # decision 9 / WP7b — SPX chain, basis-translated to ES points
        underlying_symbol="_SPX", endpoint_path="delayed_quotes/options/_SPX.json",
        translation="additive", strike_band_pct=0.04, max_days_to_expiry=45,
        poll_minutes=10, rth_only=False,   # NQ mirror: underlying_symbol="_NDX", rth_only=True
    ),
)
```

```yaml
# config/templates/es-draft.yaml — DO NOT seed from this excerpt.
# The COMPLETE template is pre-derived in docs/es-calibration-plan.md §9 (annotated
# derivations + confidence flags) — transcribe it verbatim (WP8 rule). Representative
# lines, for shape only:
meta: { id: es-draft, product: ES, status: draft, calibrated: null }
absorption:
  trigger_volume: 500            # [RTH-rate x12 vs ADV x8.5; GC 50; L band 250-750]
svi:
  bucket_volume: 4000            # [0.43% of ADV, measured; GC 500; M]
large_trades:
  threshold_contracts: 100       # [p99.75-of-prints rule; GC 20; L band 50-150 -> soak day 1]
# killzones: the calibration doc's §5 equity-session remap (NOT copied from GC).
cross_context:
  staleness_minutes: 30          # WP7d sibling-block guard
```

```yaml
# config/profiles/es-draft.yaml
meta: { id: es-draft, description: "ES observation soak — options first-class via CBOE, broadcasts suppressed" }
instances:
  - instance_id: es
    product: ES
    template: config/templates/es-draft.yaml
    mode: observe                  # full pipeline + DB persistence; outbound Telegram suppressed
    delivery:                      # slim map (decision 13) — ids assigned when the operator's
      chat_id: "0"                 # supergroup/topics exist (A.6); tag required in shared chats
      tag_messages: true
      threads: { briefs: 0, signals: 0, news: 0 }
    features: { options: true, news: broadcast, cross_context: [NQ] }   # decisions 9/14/15
```

## A.5 Environment & deployment — shared spine (decision 11)

**Topology: one spine, three limbs.** One C# bridge (single Rithmic login, additive subscriptions) → one NATS → three per-product BookSmart processes → one shared TimescaleDB `booksmart`. One compose stack.

```bash
# .env / .env.prod — BOOKSMART_PROFILE is REQUIRED per process (Δ4)
BOOKSMART_PROFILE=config/profiles/gc.yaml        # per-service value in compose

# Bridge env (no code — the bridge is already additive/multi-product):
RITHMIC_INSTRUMENTS=GCQ6:COMEX,ESU6:CME,NQU6:CME   # concrete contracts as-of 2026-07 — refresh at deploy
RITHMIC_FRONT_MONTH_TRACK=GC:COMEX,ES:CME,NQ:CME    # rolls come from front-month tracking, NOT wildcards
# Bridge parser verified in review (RithmicConfig.cs:68-84): a comma list of LITERAL SYM:EXCH
# pairs — wildcards like GC* are unsupported and would be subscribed verbatim.

# ES/NQ options source (WP7b) — per-service env:
OPTIONS_PROVIDER=cboe
CBOE_BASE_URL=https://cdn.cboe.com/api/global    # or paid same-shape endpoint
CBOE_API_KEY=                                     # optional (paid path)
# Operator acknowledgment of the free endpoint's ToS constraint is recorded by choosing this URL.

# Synthetic smoke per product (no Rithmic entitlement needed):
FEED_MODE=synthetic BOOKSMART_PROFILE=config/profiles/es-draft.yaml python -m booksmart
```

```yaml
# ONE docker-compose stack: timescaledb, nats, booksmart-gc, booksmart-es, booksmart-nq,
# one watchdog per product. Product services differ ONLY by env:
#   BOOKSMART_PROFILE, TELEGRAM_BOT_TOKEN (per-product bots — decision 13), OPTIONS_*.
# All product + watchdog services gain:
volumes:
  - ./config:/app/config
# Dockerfile COPY block gains:  COPY config/ config/
```

**Shared resources (single set — supersedes the withdrawn per-product isolation table):**

| Resource | Value |
|---|---|
| Host data root | `D:/booksmart-data` (one) |
| `POSTGRES_DB` | `booksmart` (one — instrument-keyed rows; `booksmart_es`/`booksmart_nq` WITHDRAWN) |
| Host ports pg / NATS / NATS-http | `5432 / 4222 / 8222` (one set) |
| Rithmic bridge | one process, one login — additive env above |
| Telegram | one supergroup + one monitoring group; per-product bot tokens (A.6) |

**Bulkhead rules (decision 11 — one pipeline dark must not touch the others):**

| Coupling | Rule |
|---|---|
| Same host | per-container `mem_limit`/`cpus` on every product service |
| Shared NATS | one connection per process, never shared; NATS disconnects only the slow consumer |
| Shared NATS — wildcard capture | `recorder/capture.py` subscribes wildcards (`rithmic.trade.>` etc.) — on the shared spine each process MUST scope capture subjects to its profile's instrument set (or exactly one process owns wildcard capture), else every row lands N× in the shared DB |
| Shared bridge | live flows are independent; stagger backfills (shared Rithmic history quota) |
| Shared DB | per-process pool ≤15 connections (fits default `max_connections=100`), `statement_timeout` set, bounded write batches |
| Disk | 90d raw retention (decision 16) + disk-usage gauge with alert threshold in monitoring (R11) |
| Cross-context reads | best-effort + staleness-guarded (WP7d); never blocking |
| Telegram | per-product tokens; per-chat limiter (WP7) |
| Watchdog | one per product; EVERY watchdog also checks the spine (DB/NATS/bridge/disk) — redundant spine alerts are a feature |
| Compose | product services `depends_on` only spine services, never each other; `restart: unless-stopped` |

**Migrations run in the dark window** (prod not live) against a fresh backup; the historical GC data (bars since March, prints Jun 12–30) is the calibration baseline — preserved, not wiped.

## A.6 Deploy-time Telegram topology (decision 13 — operator supplies ids)

Target layout, replacing A.3's 16-topic parity map once the refactor has landed and GC is confirmed byte-equivalent on the parity profile:

- **One supergroup** (Topics enabled): `gc-briefs`, `gc-signals`, `es-briefs`, `es-signals`, `nq-briefs`, `nq-signals`, `news` (shared — GC and ES post, insert-wins deduped via the WP5 store; NQ posts nothing; decision 14).
- **One monitoring group** shared by all products (every message product-tagged via `tag_messages: true`).
- **Three bots** (per-product tokens), all admins of both groups; each process polls only its own token (`getUpdates` single-poller constraint). Plain-text runtime commands route by topic → instance.
- Per-product profile delivery: `{chat_id: <supergroup>, monitoring_chat_id: <monitoring group>, tag_messages: true, threads: {briefs: <id>, signals: <id>, news: <id — GC/ES only>}}`. **`monitoring_chat_id` is a separate top-level chat destination** (review finding: the monitoring group is a different CHAT, not a topic of the supergroup — it cannot live in `threads`, which maps names to `message_thread_id`s of `chat_id`). When `monitoring_chat_id` is absent (A.3 parity profile), monitoring resolves through `threads` exactly as today. Indicator-detail categories are deliberately absent — the shared DB is the console (WP5 persistence audit guarantees coverage).
- Operator supplies at deploy time: 2 new bot tokens (BotFather; GC keeps its bot), the supergroup + monitoring chat ids, 7 topic thread ids. Tokens land in per-service env, never in chat or repo.

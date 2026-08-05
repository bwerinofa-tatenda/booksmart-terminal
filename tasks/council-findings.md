# End-of-sprint COUNCIL review — findings (2026-07-10)

Two-model council on the complete symbol-agnostic implementation (WP0→WP9). Final full-suite gate = CLEAN
(zero net-new, GC byte-identical). GC parity independently CONFIRMED sound by the council. The findings below
are all about **ES/NQ correctness** — the per-WP gates only checked GC byte-identity, so they could not see them.

## Core insight (Fable 5 max)
De-golding was often executed as *replace literal with a reference to the GC spec object* (`from .products.gc import GC`),
NOT *resolve the active product's spec*. GC byte-identity gates pass by construction under that pattern while ES/NQ
correctness silently doesn't exist. "ES/NQ run the full pipeline correctly in observe mode" is NOT yet true.

## Findings (Fable 5 max — verdict NEEDS-FIXES; 11 survived a refutation pass)

**[BLOCKER] tick_size never spec-injected.** `HeatmapConfig.tick_size`/`AbsorptionConfig.tick_size`/`ConcentrationConfig.tick_size`
stay 0.10 (GC) for ES/NQ (spec tick 0.25) → every tick→price conversion 2.5× wrong (heatmap bins, VP, absorption
displacement, concentration tolerance, tiering, COB, bot key-level bucketing). Plan §22 explicitly: factories inject
tick_size from spec. FIX: inject `spec.tick_size` in `load_heatmap_config`/`load_absorption_config`/`load_concentration_config`
(they have no other source) + bot `price_tick_size`. Runtime-proven (es-draft: spec 0.25, configs 0.1).

**[MAJOR] ~30 GC-pin sites resolve `products.gc.GC` not the active spec.** main.py:182 (`_market_data_broadcasts_allowed`
funnel behind ~25 sites) + :185-220,448,3267,3595,3919-4187,4481,4563,4662; monitoring/service.py:34; backfill/seeder.py:65;
backfill/orchestrator.py:902; ai/specialists/history.py:109-118; indicators/liquidity/historical_levels.py:477-479;
options/feeds/nats_options_feed.py:34; options/engine.py:348 + options/gex.py:15 (GEX multiplier = GC.contract_multiplier;
ES's 50 never applies — 100 coincides w/ SPX/NDX option mult). ES/NQ MarketHoursSpec (incl. 16:15-16:30 halt) is dead config.
FIX: one profile-resolved active-spec accessor replacing the `from .products.gc import GC` idiom. `ai/cross_context.py:221`
already shows the correct pattern.

**[MAJOR] watchdog.py:42-45 inverted on shared spine.** Standalone watchdog pins GC.root_symbol+GC hours; writer stamps
active product (main.py:2211). GC heartbeats satisfy a dead ES/NQ watchdog — the exact failure 0020 keying prevents; the
module's own comment claims a guarantee the code doesn't implement. FIX: resolve instrument+hours from BOOKSMART_PROFILE in run_watchdog().

**[MAJOR] UOA/options_policy/cob/tier template sections are DEAD YAML (zero consumers).** Detector always gets GC
CALIBRATED_UOA_CONFIG + seed 500 → NQ's RATIFIED $150K/$3M ladder + seed 50 never apply. Tap factory
(options/feeds/factory.py:235-247) omits the policy trio → GC 200/75/14 not NQ 1200. Recorder stamps GC underlying
(main.py:1300). CobConfig stays GC defaults. All inert while features.uoa:false, BUT OPERATOR-TODO §B falsely claims
only "two §H blockers" remain. FIX: wire the four sections + pass policy trio in tap factory; correct §B/§H.

**[MAJOR] main.py:1682 — ES/NQ options analytics labeled "GLD".** GLD→underlying relabel fires only for provider==RITHMIC;
with cboe the engine keeps symbol="GLD" → GEX/events/repo keys all say GLD on an ES/NQ soak. FIX: add a cboe branch
labeling from `spec.underlying_symbol`.

**[MAJOR] active_instrument.py:165 + .env.example:74 — blank RITHMIC_ROOT_SYMBOL crashes boot.** `.env.example` ships
`RITHMIC_ROOT_SYMBOL=` (blank) w/ comment "defaults to GC"; dotenv→"", from_env passes it, get_product_by_root("") raises.
(The exact WP1a-review deferred regression.) Plus: no cross-check profile.product vs provider root; OPTIONS_PROVIDER
defaults "rithmic" so ES boot w/o that env runs GC Rithmic options. FIX: `or "GC"` in from_env; boot-time equality check
profile-product vs provider-root (loud); fix stale .env.example comments.

**[MINOR]** reconciled-plan.md §5.7 correction is UNCOMMITTED working-tree edit — commit it.
**[MINOR]** main.py:4645 COMEX bars fallback DOES fire (suffix-less RITHMIC_CONTRACT_OVERRIDE).
**[MINOR]** nats_options_feed.py _SPOT_FALLBACK lacks ES/NQ → 4185 for ES/NQ (contained by fresh-spot guards).
**[MINOR]** contract_calendar.py:581-593 equity third-Friday never holiday-adjusts (Juneteenth); MarketHoursSpec.holidays is 2026-only for all products.

## Council-CONFIRMED sound (Fable)
GC byte-identity HOLDS (fixture untouched since WP0, 14 hash tests pass, zero net-new, baseline never padded). Triad
precedence env>template>default; GAP-1 guard exact; §5.7 two-source design correct (gate OIC-only, tap gated on
CBOE-arm∧uoa_source∧features.uoa, multiplier stamped+tested, symbology GC-byte-identical, ES/NQ roots match the probe);
migration 0020 matches OD-2; WP4/WP7d skills fork + cross-context correct. Refuted (dropped): fetch-interval-30,
bias_tracker import-order, formatters/bot/main titles (inert parity defaults).

## GPT-5.6 Sol / GPT-5 Codex (codex exec, high effort) — verdict NEEDS-FIXES (13 findings)
Strongly CORROBORATES Fable + adds depth. Full text: scratchpad/gpt-review.txt (lines ~20549-20690).
Root cause (both councils): no single active ProductSpec resolved from BOOKSMART_PROFILE + injected — consumers pin GC or read RITHMIC_ROOT_SYMBOL.

- **[BLOCKER 1] boot/active-product binding** (main.py:1177/1373, active_instrument.py:165, .env.example:74): BOOKSMART_PROFILE doesn't set the active product; provider reads RITHMIC_ROOT_SYMBOL (default GC); blank root→KeyError; NQ profile+ES env mixes. FIX: build provider from product_spec.root/exchange/calendar; normalize blank; reject root≠profile; bind for all get_active_product consumers.
- **[BLOCKER 2] CBOE analytics source not auto-selected** (config.py:109, main.py:1242, factory.py:57, .env.example:78): OptionsConfig defaults to rithmic → ES/NQ build the GC Rithmic analytics feed, not CBOE, w/o env edit. features.options parsed, never consumed. FIX: default provider from product_spec.options.source; gate on features.options; reject incompatible env.
- **[BLOCKER 3] UOA template calibration never reaches runtime** (main.py:1738-9, factory.py:235, nats_options_feed.py:1008, seeder.py:411): detector always gets CALIBRATED_UOA_CONFIG; ADVFetcher always 500 seed; tap omits options_policy (GC 200/75/14); discovery seeds OG; replay uses GC parser+mult 100. NQ gets $100K/$2M+seed500+200/75/14 not $150K/$3M+seed50+1200/45/14. FIX: build UOAConfig+instance ADV seed from template.uoa; pass options_policy to tap; discovery roots from uoa_source.monthly_roots; inject symbology/mult into replay.
- **[BLOCKER 4] watchdog GC-pinned** (watchdog.py:28/40/45): queries instrument='GC'+GC hours → GC heartbeat satisfies dead ES/NQ watchdog. FIX: resolve BOOKSMART_PROFILE spec in watchdog.
- **[MAJOR 5] tick_size** (config.py:569/593/623, main.py:1433/1464/1539): absorption/heatmap/concentration keep GC 0.10; ES/NQ need 0.25 (bands 40% too narrow). FIX: tick_size a required factory arg from spec. [Fable rated this BLOCKER.]
- **[MAJOR 6] GEX multiplier + GLD label** (engine.py:348, main.py:1682, options/config.py:14): OptionsEngine mult fixed 100 (ES GEX 2x/NQ 5x overstated); CBOE feed persists under GLD. FIX: pass spec.contract_multiplier; label from CboeIndexOptionsSpec.underlying_symbol.
- **[MAJOR 7] market-hours GC-pin family** (main.py:179/3658/4187, backfill/orchestrator:902, seeder:65, history:109, historical_levels:477, monitoring/service:34): consumers pin GC.market_hours → ES/NQ 16:15-16:30 halt treated open; backfill treats it as missing. FIX: bind spec.market_hours at boot, inject; remove GC imports from active paths.
- **[MAJOR 8] briefs/repository readers unfiltered by instrument** (repository.py:79/106/143/315, main.py:2871/3515): writers stamp instrument but readers don't filter → one product suppresses another's brief; weekly recaps aggregate GC+ES+NQ; list_brief_failures too. FIX: filter every product-local read by instrument.
- **[MAJOR 9] recorder futures scoping by exchange only** (capture.py:96/104/238, main.py:1301): ES+NQ both CME → each observe process persists both products' trades (observe DOES persist — "inert" claim false); dup trade_ids. FIX: pass active root; drop ticks not resolving to it.
- **[MAJOR 10] features.news:"off" ignored** (nq-draft.yaml:24, main.py:1840/3005/3072): NQ always builds EconomicCalendar+fetches, never NewsStoreReader. FIX: select news impl from instance.features.news (off→NewsStoreReader).
- **[MAJOR 11] specialist fusion GC $2 co-location grid** (adapters.py:115/711, fusion.py:54/304): ES/NQ confluence uses 2pts not 4/15 → suppresses valid ES/NQ confluence. FIX: per-product grid = heatmap.cluster_ticks × spec.tick_size.
- **[MAJOR 12] cob CobConfig dead** (es/nq-draft.yaml:127, heatmap.py:97): CobConfig gets GC defaults (ES 25/2/100 not 50/4/80; NQ not 200/15/600). FIX: build CobConfig from template.cob.
- **[MINOR 13] active ES/NQ output strings** (formatters.py:1574, prompt_builder.py:2135, main.py:4438): "GC futures resumed"/"high GC sensitivity"/"paused while GC closed" — not inert once ES/NQ delivery enabled. FIX: parameterize from ProductSpec.prose.

GPT VERIFIED sound (matches Fable): _pick precedence; mandatory profile+guard; registry loud KeyError; CBOE analytics-only (no snapshot-UOA); UOA tap multiplier stamped ES50/NQ20 (but detector/seeds/discovery/replay don't follow); migration 0020 correct; brief-title fallbacks harmless (templates supply titles); bars COMEX inert.

## SYNTHESIS — both councils agree: GC sound, ES/NQ needs a correctness fix phase (WP10).
~13 deduped fixes, common root = thread the active ProductSpec (from BOOKSMART_PROFILE) into every consumer instead of GC-pins/env. Fix gate = GC byte-identity (golden+hashes+net-new) AND NEW ES/NQ-correctness (boot es-draft/nq-draft; assert configs resolve ES/NQ values, not GC).

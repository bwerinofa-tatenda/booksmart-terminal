<!-- Final reconciliation spine (Fable-max, 2026-07-10). AUTHORITATIVE over docs/symbol-agnostic-implementation-plan.md wherever they conflict. Line numbers are approximate — grep-for-string at edit time. -->

# Symbol-Agnostic BookSmart — Final Reconciliation Spine (rev 2, FINAL)

**Date:** 2026-07-10 · **Authority:** ground truth for the implementer. Supersedes `docs/symbol-agnostic-implementation-plan.md` (2026-07-05) and the draft spine wherever they conflict; the plan + companions (`docs/es-calibration-plan.md`, `docs/nq-calibration-plan.md`, `docs/prompt-pack.md`, `docs/product-config-model-design.md`) remain the design authority for everything not amended here.
**Repo root:** `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal`
**Status:** all seven operator rulings (OD-1…OD-7, §8) TAKEN and applied. No blocking ambiguities remain; nothing waits on the operator except the four hard stops (§3).

---

## 1. Confirmed scope

- **Target repo:** `booksmart-terminal` (separate remote-tracked repo seeded 2026-07-10; NOT sibling `Projects/booksmart`). Start from `remove-buysell-program` whose buysell/killzone removal is uncommitted working-tree state — Pre-WP0 commits it, then cuts branch `symbol-agnostic`. The plan's `sprint/booksmart-data` reference is void here.
- **Posture:** adapt to ACTUAL current code. Drop what's gone, keep what's present. Product decisions ruled in §8; implementation never blocks.
- **IN (backend only):** WP0–WP9 as amended (§6) — ProductSpec/AnalysisTemplate/SessionProfile triad, market-hours/calendar/options de-golding, prompt de-golding per prompt-pack, DB keying + retention (migration **0020**, authored+tested, NOT executed vs prod), CBOE adapter + gflows port, cross-context, ES/NQ draft artifacts, docs/env.
- **OUT (non-goals):** the React `client/` entirely; concurrent multi-product runtime; SI/CL onboarding; `ratio` ETF translation; LLM routing; `HedgingPressureModel.symbol` rename; econ relevance tags; `Instrument` dead code (`core/types.py:113-133`); **the ES/NQ calibration §5 killzone remap** (OD-1 — no code target).
- **DROPPED (buysell removal, §5.1):** `buysell:` template section; `BuySellConfig` snapshot entry; buysell Telegram thread 1033; `skills/specialists/buysell_program.md` + `{{bsp_instrument}}`; the `detection_manager.py:200` ConcentrationConfig site; the `program_detections` matrix row.
- **DROPPED (OD-1 killzones):** the `killzones:` AnalysisTemplate section, `configure_killzones()` mutator, R3 killzone test, `KILLZONES` from WP0 snapshot. The 4-band UTC `get_current_session()` (`killzones/scheduler.py:126-155`) stays untouched, serves all products. `_SESSION_GROUP_SPANS` (`scheduler.py:50`) stays a GC-tuned module constant (OD-7).
- **Deferral posture:** build ALL code. GC parity profile uses today's real ids with `mode: live` in-file (inert — prod dark); ES/NQ use placeholder ids + `mode: observe`. Synthetic-mode boot smokes are gate work, no authorization needed. Activation actions are the only hard stops (§3).

---

## 2. Amended verification program

**Env keystone:** a bare `python -m pytest` imports the SIBLING `Projects/booksmart` (editable install) → tests the WRONG code. Every python call sets `PYTHONPATH=src`; every session starts with a sanity check that `import booksmart` resolves to `...\booksmart-terminal\src\booksmart\__init__.py` — else STOP.

**Baseline is NOT green: 129 FAILED + 9 ERROR.** Frozen at
`…\scratchpad\baseline-failures.txt` and installed repo-tracked as `tasks/baseline-tests.txt`.
Per-WP gate = **NO NET-NEW failures vs baseline**, never suite-green.

### 2.1 Pre-WP0 baseline install (once)
1. Commit the working tree on `remove-buysell-program`; cut branch `symbol-agnostic`.
2. Copy the frozen file → `tasks/baseline-tests.txt`, commit (mutable per the strip rule).
3. Drift-verify: re-run the capture; sorted output MUST equal `tasks/baseline-tests.txt`; drift → STOP.
4. Capture `tasks/baseline-ruff.txt` (`ruff check src scripts tests --statistics`), commit.

### 2.2 Per-WP gate (all four, in order)
1. **Pytest no-net-new:** `PYTHONPATH=src python -m pytest tests -q -rfE --tb=no --continue-on-collection-errors`; extract sorted `^(FAILED|ERROR)` node-ids; `Compare-Object` vs `tasks/baseline-tests.txt`; any `=>` (new) line = fail.
2. **Golden byte-equivalence** (WP0 on): `tests/test_config_golden_snapshot.py` passes. Fixture `tests/fixtures/golden_config_gc.json` is **written once in WP0, NEVER changes**; any later diff = stop-on-contradiction.
3. **Ruff no-new:** no rule-code count increases vs `tasks/baseline-ruff.txt`; touched files introduce zero new violations.
4. **Graph:** `graphify update .`.

### 2.3 Baseline-strip rule (OD-4, generalized)
Any baseline failure a WP intentionally fixes is stripped from `tasks/baseline-tests.txt` in the SAME commit (message names the node-ids) → a re-break is net-new. WP0 re-pins the four `_GOLDEN_*` hashes AND strips the 3 `test_prod_orchestrator_unchanged.py` node-ids. Deleted/renamed tests update the baseline same-commit with explanation. Incidental fixes stripped in the WP's closing commit.

### 2.4 Intentional deltas + fixture-immutability
- **Δ1 (WP1c):** `options_underlying_contract` stale `"GCM6"` → derived from front month. **EXCLUDED from fixture**; frozen-clock unit test + env-override case.
- **Δ2 (WP6):** synthetic base `2350.0` → `spec.reference_price`. Spec unit test.
- **Δ3 (WP8):** GC `reference_price` → 4185.0. Spec field, spec unit test.
- **Δ4 (WP3):** `BOOKSMART_PROFILE` REQUIRED. No config values change; fixture untouched.
- **Invariant:** `golden_config_gc.json` never changes after WP0. Fixture exclusions: secrets, `fetch_interval_min` (template pins 30; dataclass defaults 20; consumer `main.py:2743`), `options_underlying_contract`.

### 2.5 Prompt byte-identity guard (two-stage)
- **WP0:** re-pin the four `_GOLDEN_*` hashes to current output (post-buysell + already-scrubbed trader_expert). Live guard through WP3.
- **WP4 scrub commit:** hashes EMBED skills content (`market_macro.md`→BRIEF_SYS, `trader_expert.md`→SIGNAL_SYS). The OD-3 scrub moves BRIEF_SYS (SIGNAL_SYS must NOT move — if it does, STOP). Re-pin the moved hashes in the same commit. Any hash movement in any other commit = stop-on-contradiction.
- WP4 gate then enforces byte-identity of POST-scrub GC content: 9 persona strings, frame, 6 specialists, brief titles.

---

## 3. Model routing, rules of engagement, hard stops
Supersedes the plan's "No-Fable constraint." **Fable IS available.**
- **Implementer:** Opus 4.8 HIGH.
- **Reviewer:** Fable-max, adversarial, findings-only, after every WP — **MANDATORY for WP1a/b/c/d + WP7b**. Implementer applies only fixes the spec supports; else stop-on-gap.
- **Sonnet/Haiku:** ONLY pure YAML/docs transcription (no code path). Same gates.
- **Stop-on-contradiction:** OLD string mismatch / unexplained gate or fixture/hash diff → STOP. Never trust a line number — grep-for-string; §4 is the starting map. Prompt-pack OLD-string mismatch → STOP (carve-out: a mismatch caused by the WP4 scrub is a scrub defect — fix the scrub, never adapt the pack).
- **Stop-on-gap:** decision not answerable from spine+plan+companions → STOP, write it to OPERATOR-TODO, halt that WP (parallel tracks continue).
- Prose copied verbatim (prompt-pack); config values transcribed verbatim (calibration §9). Never authored/"corrected."
- **After-WP3 = NON-BLOCKING REVIEW RECORD** (write to OPERATOR-TODO §F, proceed immediately).
- **HARD STOPS — exactly four:** (1) any `mode: live` flip; (2) GC relaunch; (3) executing migration 0020 vs prod (`D:/booksmart-data`); (4) launching a live-data ES/NQ observe soak (synthetic smokes are NOT a stop).
- Commits clean, no AI attribution; focused per WP.

---

## 4. Corrected GLOBAL anchor map (deltas vs plan — trust over any plan citation; still grep at edit time)

**Config & precedence**
- Merge factories (**5**, not 6): `config.py` `load_large_trade_config`:489, `load_heatmap_config`:551, `load_absorption_config`:578, `load_svi_config`:616, `load_volume_profile_config`:645.
- `load_buysell_config`/`BuySellConfig`/`BuySellSettings` → **ABSENT**.
- `BarsSettings`/`load_bars_config` (env-only, `BARS_` prefix, `lookback_hours=16`): `feeds/bars/config.py:8/:23` — **NEW**, add to WP0 snapshot; env-only (no template tier).
- `OptionsConfig` (env truth: `symbol="GLD"`:118, `stock_id`:119, `fetch_interval_min=20`:121, `rithmic_underlying="GC"`:128); `OptionsProvider` enum :24-28 — `config.py:91-140`.
- `OptionsEngineConfig` (derived copy, `fetch_interval_min=20`): `options/config.py:17`; built at `main.py:1565-1568`.
- Bare `FlowAbsorptionConfig()`: `main.py:1368` (plan 1551 wrong).
- `ConcentrationConfig` sites (**2**, not 3): `indicators/large_trades/tracker.py:55,:88`. `detection_manager.py:200` **ABSENT**.
- `TelegramConfig` thread ids (**15**, not 16; buysell 1033 deleted).
- Options fetch-interval hardcode (30): `main.py:2740-2745` (`:2743`) (plan 3244/3245 wrong).
- Options provider gate (`if provider == OptionsProvider.OIC:`): `main.py:1637` (plan 1827 wrong).
- `env_file` inconsistency: `OptionsConfig`/`AIConfig` set none (rely on `load_dotenv()` at `main.py:1134`) — WP2 tests set env explicitly.

**Calendar & instrument**
- Hardwired `GCContractCalendar()`: `core/active_instrument.py:125`; `from_env`:136-152 (no exchange env var — none added; exchange from spec via registry keyed by root).
- Month maps (ClassVars) — **6 refs**: `core/contract_calendar.py:52-67`; refs :35 (class-qualified in `FuturesContract.contract_month`), :120, :151, :374, :401, :412.
- Bare `GCContractCalendar()` in options feed: `options/feeds/nats_options_feed.py:230,:967,:1258` → **WP1c**.
- `products/`, `config/`, base `ContractCalendar` → ABSENT (greenfield).

**Market hours & sessions**
- Core: `core/market_hours.py`: `COMEX_GOLD_HOURS`:10, `CME_HOLIDAYS_2026`:17, `is_gc_market_open`:60, `is_market_open` alias:89, `is_maintenance_window`:93, `get_closure_reason`:106, `get_market_status`:142 (**dead — do NOT port**).
- `main.py`: root helper `_market_data_broadcasts_allowed`:179 (**migrate ONCE — ~25 sites funnel through the `market_data_allowed` closure :3478**); hand-rolled `_current_gc_session_open`:185-201 + `_completed_gc_daily_session`:204-220; **13 lazy local `is_gc_market_open` imports** (:182,192,210,214,3087,3415,3739,3836,3883,3929,3956,4000,4446); `get_closure_reason` :4261/:4342; `COMEX_GOLD_HOURS`+`ET_TZ` import :446 → `_coverage_audit_window`:440-459.
- **Hand-rolled duplicates a name-grep MISSES:** `backfill/seeder.py:~63-76` (dup `_current_gc_session_open`, call :65); `ai/specialists/history.py:104-126` (literal `time(18,0)`/`time(17,0)`); `indicators/liquidity/historical_levels.py:475-477` (`COMEX_GOLD_HOURS`) → **WP1b pattern-driven**.
- Options feed hours gates: `nats_options_feed.py:18` import, **:1165, :1206** calls (GAP-10).
- `monitoring/market_hours.py` (new 7-line shim); consumers `monitoring/service.py:26/:350` (ctor injection fine) and `monitoring/watchdog.py:21/:59` (**bare async fn, NO ctor — inject inside `run_watchdog()`**). Shim deleted in WP1b after migration.
- `backfill/orchestrator.py`: import :16, call :901 in `_market_open_windows` (def :888); `"COMEX"` defaults :806/:811.

**Killzones (post-removal)**
- `KILLZONES`, `configure_killzones()`, `bot.py:22` bind → **ABSENT (dropped, OD-1)**.
- Surviving: `killzones/scheduler.py`: import :14 (`CME_HOLIDAYS_2026`,`ET_TZ`), `_SESSION_GROUP_SPANS`:50 (sole consumer `historical_levels.py:276`), `get_current_session()`:126-155; instantiated `main.py:1549`, passed :1786/:2032; brief labels `main.py:2204,2373,2501,4119`; **docstring/comment COMEX/is_gc_market_open prose :137-154 → WP9 allowlist**.
- `TelegramBot.killzone_scheduler` param (stored `bot.py:100`, never read) — leave.

**Options**
- Roots `options/feeds/config.py:21-56`; `build_option_symbol`:302-328/`parse_option_symbol`:331-400; **six expiry helpers :79-208** (incl. `resolve_option_expiry_datetime`, weekly logic) — absorbed by the WP1c symbology wrapper.
- `RithmicOptionsConfig`: class :211; `underlying`:236, `exchange`:237, walltime/tz:245-246, strike intervals:251-252, **`GCM6` literal :259-262 (Δ1)**, policy :265/:268/:272 (200.0/75/14). Default factories are GC-hardwired via `_gc_options_spec()` — the ES/NQ UOA tap must pass explicit kwargs (§5.7).
- **`3400.0` (three):** `nats_options_feed.py:639` (dict), **:1095, :1616** (`.get(…,3400.0)`) → WP1c.
- Multiplier: `options/gex.py:13`; `options/engine.py:331`; **UOA premium `*100` hardcode `uoa/types.py:140-142` → spec multiplier (WP7b — ES 50 / NQ 20; default 100 = GC byte-identical)**. `snapshot_adapter.py:249` stays (OIC-only path).
- UOA config: `options/uoa/calibration.py:34-50`; `options/uoa/config.py:148,:151`.
- **UOA trade path (the GC pipeline ES/NQ CME-UOA reuses — §5.7):** provider gate `main.py:1636-1646` (OIC → snapshot adapter; NEVER extended to cboe); trade wiring `main.py:1674-1684` (`set_trade_callback`:1683 → `uoa_detector.process_trade`:1680); sinks `main.py:1633-1634` (symbol-keyed — cross-source mismatch documented); feed trade machinery `nats_options_feed.py` per-symbol subs :851-856, wildcard `rithmic.options.trade.>` :731-748, `_build_option_trade`:1481-1557, wildcard handler :1559-1592; bridge commands :833-839 (subscribe), :1000-1077 (discovery), :280-316 (restart resub); moneyness fallback `detector.py:471-472`; OI-on-tick `nats_options_feed.py:1446-1448`.
- **Symbology hardwire (WP7b injects, GC default byte-identical):** `parse_option_symbol` OG-only; module import `nats_options_feed.py:23`, uses :924/:1082/:1334/:1418/:1499; recorder `capture.py:293`.
- **Recorder options tap:** `capture.py:100` (`rithmic.options.trade.>`), `_options_trade_row`:283-308 (writes `underlying=""` rows for non-parsing prints — parse-gate in WP7b per A.5 wildcard-capture rule); `options_underlying` from `main.py:1213`.
- WP1c spec union: `products/base.py:185-206` (Rithmic arm) / :209-225 (CBOE arm) / :230 (union) — **WP7b adds `CboeIndexOptionsSpec.uoa_source` (additive)**; shape test `tests/options/test_options_spec_wp1c.py:88-97` unaffected.
- Factory/startup/interfaces: `options/feeds/factory.py:35`; `options/startup.py:21-58`; `BaseOptionsFeed`+`BaseFeed` — never change. Engine snapshot-UOA hook `engine.py:222-227/:1178-1184` inert when `uoa_adapter is None` (the cboe case).

**Prompts/prose/skills**
- 9 persona sites: `prompt_builder.py:399,:472` (exact); `:1759,:1760,:2142,:2150` (−35); `eval.py:222,:277`; `orchestrator.py:2362` (veto :2373) — locate by string.
- `_format_frame`: `prompt_builder.py:1740-1765` (plan 1792-1800 wrong function).
- `context.get("instrument","GC")`: `prompt_builder.py:416,:1745` + `orchestrator.py:756`.
- `_MARKET_TOKENS`: `output_quality.py:16-45` ("comex":27,"gold":33).
- Titles: `formatters.py:1063` ("GOLD MARKET BRIEF"); `main.py:2386` ("GOLD DAILY BRIEF" in `generate_daily_brief`:2294).
- Golden hashes: `test_prod_orchestrator_unchanged.py:240-243`; provenance :224-239; **embed skills content**.
- Skills: `skills/specialists/` = **6**; `market_macro.md` pack-line-exact but Buy/Sell doctrine woven through (scrub is content-pattern-driven); `options_flow.md` buysell ref :7; `trader_expert.md` already scrubbed (pack §7 drift −4..−22).
- Tunables: `prompt_builder.py:117,:119`; `delta/price_regime.py:23`; `bias_tracker.py:28-29`.

**Silent defaults**
- `for_gold()` hard defaults: `liquidity/heatmap.py:60`; `volume_profile/tracker.py:53`.
- `"COMEX"`: `nats_feed.py:297,:337,:701` + **:441**; `backfill/orchestrator.py:806/:811`.
- Root default: `websocket/server.py:828`.
- `_gold_root()`: `historical_levels.py:169-180`.
- Synthetic feed: `feeds/simulator/synthetic_feed.py:~33-34`.

**DB & migrations**
- Alembic head **0019** → WP5 migration = **0020** (re-verify `alembic heads` first).
- `market_briefs`/`brief_failures` (no `instrument` col): `core/booksmart_data_models.py:246-259/:261-279`.
- `system_metrics` PK (time,component,metric_name): `core/models.py:219-226`; R2 — verify PK surgery in scratch DB, keep fallback (new table + view).
- `liquidity_dynamics` already instrument-keyed; `HedgingPressureModel` symbol kept.
- Watchdog heartbeat query (no product filter): `monitoring/watchdog.py:29-30`.
- Plain-table prune list (AS-IS): `main.py:645-675`.
- Retention: `config.py:425-430` — trades **730**, bbo **14**, mbp **14**, options_trades **730**, delta_metrics **30**.
- `news_items` → ABSENT, created in 0020.

**Calibration/env facts**
- §9 stanzas to OMIT: `es-calibration-plan.md` buysell:337/killzones:421; `nq-calibration-plan.md` buysell:338/killzones:422.
- `pyyaml` absent → WP2 adds `pyyaml>=6.0`.
- `tests/conftest.py`: autouse `_isolate_environ`:9-26 + `event_bus`:29 + `bd_session`:36; WP0 adds tmp-cwd + prefix scrub.
- Cross-process read (WP7d): `ai/specialists/history.py:31/:132/:143`.
- Compose: `docker-compose.yml`,`.dev.yml`,`.staging.yml` + `Dockerfile` (WP3); `deploy/docker-compose.caddy.yml` out of scope.
- `.gitignore`: `docs/*` ignored :55, whitelist :56-73 lacks the 6 docs; `*.jsonl` ignored :36.
- `tasks/OPERATOR-TODO.md` EXISTS (A–E seeded); `tasks/todo.md`,`tasks/lessons.md` exist.

---

## 5. Reconciliation rulings (condensed — see §8 for OD record)

**5.1 Buysell:** WP0 snapshot = 5 factories / 2 ConcentrationConfig / 15 threads / no BuySellConfig / +`load_bars_config`. A.2 no `buysell:`, concentration comment "2 sites". A.3 15 threads. WP4: 6 specialists, drop `{{bsp_instrument}}` + `buysell_program.md` patch. **OD-3 scrub = dedicated commit at START of WP4 before fork** (mirror the on-branch trader_expert diff; GAP-11: minimal edits never touching pack OLD-string targets; after scrub, grep-verify all pack OLD strings; same-commit hash re-pin). WP5 matrix no `program_detections`.

**5.2 Killzones (OD-1):** config surface dropped entirely; 4-band UTC classifier serves all; `_SESSION_GROUP_SPANS` stays GC-tuned (OD-7); ES §5 remap = non-goal; `test_killzone_scheduler.py` stays a baseline collection error.

**5.3 Test env:** `PYTHONPATH=src`; no-net-new vs repo-tracked baseline; strip rule §2.3; collection errors are baseline items.

**5.5 Retention (OD-2, conservative):** 0020 = bbo/mbp→90d, delta_metrics→120d; **trades + options_trades stay 730d** (irreversible shrink deferred; ratify before prod execution — hard stop 3). `minute_bars` indefinite; prune list untouched; `news_items` no prune. Authored+tested now, never run vs prod by implementer.

**5.6 Other supersessions:** branch `symbol-agnostic`; Δ1 fixture-excluded + frozen-clock-tested (not "one fixture update"); trades stays 730d; after-WP3 non-blocking; WP3 guard = error iff `mode==live` AND `chat_id ∈ {unset,"","0",0}` (zero THREAD ids legal); wrong plan anchors superseded by §4; `get_market_status` dead (untouched); watchdog injected inside `run_watchdog()`; `monitoring/market_hours.py` shim deleted after migration; `CME_HOLIDAYS_2026`→`products/` with compat re-export in `core/market_hours.py`; `ET_TZ`+`is_maintenance_window` stay; no `RITHMIC_EXCHANGE` env; month maps hoisted + ClassVar aliases (all 6 refs); plan doc + prompt-pack NOT rewritten (WP9 flips status + whitelists).

**5.7 Two-source ES/NQ options (operator correction 2026-07-10 — supersedes decision 9's UOA clause and the WP7b snapshot-UOA design):** CBOE index chains are ANALYTICS ONLY (GEX/walls/zero-gamma + WP7c dealer-flow); **ES/NQ UOA comes from CME options-on-futures trade prints via the existing Rithmic bridge**, reusing the GC UOA pipeline verbatim (detector, signal provider, persistence, ADV cron). Consequences: (1) the plan's `UOASnapshotAdapter`-for-cboe arm is DELETED — the `main.py:1637` gate stays OIC-only, the two-fixture snapshot-UOA integration test is not built, and no code may infer trades from CBOE snapshot deltas; the pre-existing `UOASnapshotAdapter` class survives untouched as the GC/OIC degraded path. (2) `CboeIndexOptionsSpec` gains `uoa_source: RithmicOptionsSpec | None = None` (additive WP1c follow-up landed inside WP7b; the CBOE arm no longer implies a sole source). (3) WP7b slice ii wires the UOA tap: a second engine-less `NatsOptionsFeed` built from `uoa_source` with explicit kwargs (never the GC-hardwired `RithmicOptionsConfig` default factories), instrument-provider-resolved discovery contract, `set_trade_callback` → the shared detector; profile gate `features.uoa` (only meaningful on CBOE-arm products; GC wiring untouched); symbology injected into `NatsOptionsFeed` + `recorder/capture.py` (GC-default byte-identical); `OptionTrade.contract_multiplier` (default 100) fixes the `uoa/types.py:142` premium hardcode (ES 50 / NQ 20). (4) The plan's "`options_trades` stays empty on these stacks — documented, not a bug" is WITHDRAWN — CME prints flow to `options_trades` once UOA is enabled; the A.5 wildcard-capture rule is instantiated as a symbology parse-gate in `_options_trade_row` (intentional recorder-side delta: GC stops writing today's rare `underlying=""` rows; capture-only table, no analytics consumer). (5) ES/NQ UOA is DISABLED in the draft profiles (`features.uoa: false`) until the operator's Rithmic ES/NQ options symbology probe (OPERATOR-TODO — same procedure as GC's 2026-06-04 probe); enabling it during a live soak falls under hard stop 4. (6) NQ split-hours: the NDX map stays RTH-gated; CME NQ options trade ~24×5, so UOA may fire overnight — the RTH freeze applies to the map only. (7) Companion-doc amendments (prompt-pack UOA-capability lines, calibration §7/§9 uoa stanzas) are pre-authored in the correction file and transcribed as a dedicated docs commit BEFORE WP4's fork — GC OLD strings untouched, so WP4's hash regime is unaffected. Cross-source greeks/OI enrichment by `{expiry|C/P|strike}` key is a designed non-goal (OPERATOR-TODO §H).

---

## 6. Amended WP graph

```
Pre-WP0 → WP0 → WP1a → WP1b → WP1c → WP1d → WP2 → WP3 [review record, non-blocking]
        → {WP4, WP5, WP6, WP7, WP7b} → {WP7c, WP7d} → WP8 → WP9
```
WP7d also needs WP5. Every WP: §2.2 gate + Fable review (mandatory WP1a/b/c/d + WP7b).

- **Pre-WP0 (XS):** commit uncommitted buysell/killzone tree; cut `symbol-agnostic`; install baseline (`tasks/baseline-tests.txt` drift-verified + `tasks/baseline-ruff.txt`); verify `tasks/OPERATOR-TODO.md` present.
- **WP0 (S):** golden config snapshot — 5 factories, 2 ConcentrationConfig, 15 threads, +`load_bars_config`; no KILLZONES/BuySellConfig; sweep `rg "class \w+(Config|Settings)" src/booksmart`; fixture exclusions (secrets, `fetch_interval_min`, `options_underlying_contract`); env isolation on `_isolate_environ` + tmp-cwd + prefix scrub; **re-pin 4 `_GOLDEN_*` hashes + strip 3 baseline ids, same commit**. Fixture write-once.
- **WP1a (L):** base `ContractCalendar` + `products/{base,gc,registry}.py`; GC spec from code; provider gains `calendar` param; month maps hoisted + ClassVar aliases (6 refs); no exchange env; 3 bare calendars in options feed deferred to WP1c; `test_contract_calendar.py` untouched. **Mandatory review.**
- **WP1b (L):** `MarketHoursSpec`; **PATTERN-DRIVEN** migration; migrate root `_market_data_broadcasts_allowed`:179 once; 13 lazy imports; hand-rolled pair; **`seeder.py`, `history.py`, `historical_levels.py`, `nats_options_feed.py:1165/:1206`**; `monitoring/*` (watchdog via `run_watchdog()`); delete shim; `is_gc_market_open` deprecated shim; `get_market_status` NOT ported; `CME_HOLIDAYS_2026` relocate + re-export. **Mandatory review.**
- **WP1c (L):** `GCOptionSymbology` absorbs build/parse + 6 expiry helpers; discriminated union spec; spec-derivation on `OptionsConfig`; **Δ1** + frozen-clock test + env-override; multiplier→spec; **3400.0 sweep (:639/:1095/:1616)**; replace 3 bare calendars. **Mandatory review.**
- **WP1d (L):** pattern-driven de-gold sweeps; `for_gold()` hard defaults require config; `+nats_feed.py:441`, `+orchestrator.py:756`; frame in `_format_frame`; hashes must NOT move. **Mandatory review.**
- **WP2 (M):** `pyyaml>=6.0`; template + loader; **3 mutators only** (no configure_killzones); FlowAbsorption + 2 Concentration template-fed; titles→template; `fetch_interval_min:30` pin + test vs `main.py:2743`; gate golden no-template AND template-passed; then `for_gold/es/nq` deletion + defaults-audit log.
- **WP3 (M):** profile loader (v1=1 instance); `config/profiles/gc.yaml` = 15-thread parity, real ids, `mode: live`; `BOOKSMART_PROFILE` required (Δ4); whitelist + news enum; **guard (GAP-1): error iff mode==live AND chat_id∈{unset,"","0",0}; 3 guard tests**; compose (3) + Dockerfile `config/`. Gate + **non-blocking review record; proceed**.
- **WP4 (M):** (1) OD-3 scrub commit + hash re-pin; (2) grep-verify pack OLD strings; (3) fork `skills/{gc,es,nq}/` (6 specialists, no `{{bsp_instrument}}`), 9 persona sites via `ProductSpec.prose`, `_MARKET_TOKENS` union; `ai.skills`→`skills/gc/*`. Gate byte-identity vs post-scrub GC.
- **WP5 (M):** migration **0020** (heads re-verified): instrument keying + PK surgery (R2 scratch DB, fallback table+view); watchdog query + instrument; `news_items`; **retention OD-2 (bbo/mbp 90d, delta 120d, trades/options_trades 730d)**; up/down tests. **Authored+tested only — prod exec is hard stop 3.**
- **WP6 (S):** synthetic feed base/tick from spec (Δ2); spec test.
- **WP7 (S):** per-chat token bucket; fake-clock tests.
- **WP7b (L, two slices):** *(i) CBOE analytics adapter* — corrected anchors: enum, factory:35, startup, interval `main.py:2740-2745`; `provides_greeks()→True`, basis translation, endpoint-agnostic (never set a live endpoint or launch a soak — OD-5); **NO UOASnapshotAdapter arm, no trade inference — the `main.py:1637` gate stays OIC-only** (§5.7). *(ii) CME UOA plumbing* — `CboeIndexOptionsSpec.uoa_source` (additive WP1c follow-up); second engine-less `NatsOptionsFeed` tap from `uoa_source` → `set_trade_callback` → shared detector; `features.uoa` profile gate (GC wiring untouched); symbology injection into `nats_options_feed.py` (:23/:924/:1082/:1334/:1418/:1499) + `capture.py:293` with GC defaults byte-identical; `OptionTrade.contract_multiplier` premium fix (`uoa/types.py:140-142`); capture parse-gate (`capture.py:283-308`, A.5 rule). Tests: CBOE fixture→snapshot golden + parity-basis + NQ hours gate (as before, minus snapshot-UOA); tap wiring unit tests (callback reaches detector; cboe feed never gets `uoa_adapter`; multiplier flows to premium); GC golden untouched. **Mandatory review.**
- **WP7c (M):** gflows dealer-flow port (MIT attribution; additive; GC untouched) — enriches the **CBOE analytics chain only**; no UOA surface (§5.7).
- **WP7d (S):** cross-context; `history.py:31/:132/:143` precedent; needs WP5; pack §10 verbatim; staleness-guarded.
- **WP8 (M):** `products/es.py`/`nq.py` (`EquityIndexContractCalendar`, third-Friday tests); `options=CboeIndexOptionsSpec(..., uoa_source=RithmicOptionsSpec(underlying="ES"|"NQ", exchange="CME", roots/symbology DRAFT — probe-gated §5.7))` with draft ES/NQ option-symbology grammar objects flagged unverified; templates = §9 verbatim MINUS killzones AND buysell stanzas, uoa stanza per the corrected values (correction file B.6.2 — trade-grade ladder ACTIVE, seeds confidence-L, soak-locked); profiles placeholder + observe + **`features.uoa: false`** (flip = operator, post-probe; live-soak enablement = hard stop 4); Δ3; **synthetic boot smokes are THIS WP's gate — no authorization (GAP-6)**; smoke must show the UOA tap NOT constructed when `features.uoa: false` and constructed-but-idle under synthetic mode when true.
- **WP9 (S):** README de-gold; `.env.example`; `.gitignore` whitelist 6 docs; design-doc→IMPLEMENTED; finalize OPERATOR-TODO; lessons; **grep-gate allowlist += `killzones/scheduler.py`**.

---

## 7. Deferral / OPERATOR-TODO
Build everything; activate nothing. GC parity = real values + `mode: live` in-file (inert). ES/NQ = `chat_id "0"` + `mode: observe` + `tag_messages: true`; NQ `news:"off"`. Guard makes a live flip with `chat_id "0"` impossible; observe suppresses sends regardless. `tasks/OPERATOR-TODO.md` sections A (Telegram provisioning) · B (ratify OD-1/2/7 + GAP-3 + Bars note) · C (hard stops) · D (deploy-window) · E (branch merge) · F (per-WP review records) · G (post-provisioning profile edits) · H (optional cleanups).

## 8. Operator rulings (APPLIED)
OD-1 killzones dropped · OD-2 retention conservative (trades 730d, ratify before prod exec) · OD-3 skills scrub ratified · OD-4 hash re-pin + baseline strip · OD-5 CBOE ToS operator-only · OD-6 branch merge operator · OD-7 `_SESSION_GROUP_SPANS` GC-tuned (post-soak).

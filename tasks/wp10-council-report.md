# WP10 fix-phase — full council review (findings only)

**Date:** 2026-07-11 · **Council:** Fable-5 (max) + GPT-5.6-sol (xhigh), independent seats, full coverage (all 13 findings + minors) · **Both verdicts: NEEDS-FIXES.**
**Verification:** Fable self-culled 12 raw → 8; GPT 9; pooled + deduped below. Every MAJOR + both GPT-unique/disputed findings were independently re-verified against the code by the orchestrator (Opus). GC byte-identity + the pre-existing economic_calendar failure were independently reconfirmed by **both** seats.

**Bottom line:** the 13 fixes are *substantively correct* and GC parity is intact everywhere both seats probed. NEEDS-FIXES is driven by **completeness gaps on the persistence/label path** (corrupt the ES/NQ observe options corpus — active now) plus **UOA-enablement residuals** (inert today, but the operator doc is wrong). Nothing here breaks GC or the current gate.

---

## A. ACTIVE NOW — corrupts the ES/NQ observe options-analytics corpus

**A1 · [MAJOR] #6 GEX multiplier omitted on the PERSIST path.** *(Fable + GPT + verified)*
`OptionsEngine._calculate_from_chain` gets the spec multiplier (in-memory GEX correct), but **both** persist calls — `engine.py:189-195` and `:1234-1238` — call `repository.insert_snapshot_with_strikes(...)` with **no `multiplier`**, so `repository.py:38` defaults 100 and recomputes `gex_oi/gex_vol/total_gex_vol/top_5_gex` at 100. ES persisted GEX is 2× overstated, NQ 5×, and the snapshot row is internally inconsistent (`total_gex_oi` at 50/20 vs `total_gex_vol` at 100). The proof only asserts `eng._contract_multiplier`, never the persist path. GC unaffected (100==100).
**Fix:** pass `multiplier=self._contract_multiplier` at both call sites (2 lines).

**A2 · [MAJOR] #6 CBOE label skipped when `OPTIONS_SYMBOL=` is blank.** *(GPT + verified)*
Relabel is gated `if options_config.symbol == "GLD":` (main.py:1746). `.env.example:97` ships `OPTIONS_SYMBOL=` **blank** → pydantic reads `symbol=""` (≠ "GLD") → relabel skips → ES/NQ `options_snapshots.symbol`, repo keys, `OptionsUpdate`/`HedgingPressureUpdate` persist as `""` instead of ES/NQ. Same blank-env class as #1's root normalization, left unfixed for OPTIONS_SYMBOL. (Only bites if OPTIONS_SYMBOL is explicitly blank — but the shipped `.env.example` does exactly that.)
**Fix:** treat blank as unset (normalize like #1), i.e. relabel when `symbol in {"GLD", ""}` or strip-blank→default.

*A1 + A2 together mean the ES/NQ observe options corpus is both mislabeled and mis-scaled from day one — these are the two findings that actually matter for the observe proof.*

**A3 · [MAJOR] #10 NQ observe runs with EMPTY news/macro context.** *(GPT primary + Fable angle + verified)*
`news:"off"` → `NewsStoreReader`, which reads `news_items` — but **no committed runtime caller invokes `upsert_news_item`** (the producer is decision-14, deferred) and `EconomicCalendar` is not wired to `news_items`. So NQ's observe run has no economic-event context. Also: `features.news:"fetch"` validates but collapses to broadcast behavior (fetch-and-post), unflagged; and `OPERATOR-TODO` still claims no `news:"off"` instance exists (false after WP8/WP10). Safe for GC/ES (broadcast, byte-identical) and NQ suppresses sends in observe — but NQ *correctness* is degraded.
**Fix (choose):** wire the `news_items` producer (decision-14), OR explicitly document that NQ observe has no macro context until the news-owner writes `news_items`; correct the TODO; flag `fetch`.

## B. INERT TODAY (features.uoa=false) — but block UOA enablement / mislead the operator

**B1 · [MAJOR] UOA tap is still GC/OG-hardwired; §H doc understates it.** *(Fable + GPT + verified)*
`_candidate_option_contracts()` emits `"OG"+suffix` from `GC.calendar` (nats_options_feed.py:1004-1021), `_underlying_for_root()` returns `"GC"+root[2:]` (:258-266), `self._calendar = GC.calendar` (:126). So ES/NQ discovery/subscription would address gold. Commit `c98f764`'s "discovery roots from uoa_source" message is **false** (that field only feeds the client-side filter allow-list). `OPERATOR-TODO §H` calls the seed-codes the "SOLE remaining blocker" — there are ≥4. Inert (tap off), but enabling UOA per §H's checklist yields a broken tap.
**Fix:** de-gold tap discovery/underlying/calendar/hours from the active uoa spec; correct §H to the true residual set.

**B2 · [MAJOR/inert] recorder stamps GC/blank underlying on options rows.** *(GPT major / Fable minor)*
`main.py:1312` passes `options_settings.rithmic_underlying` (default GC / blank) into `CaptureRecorder`; `capture.py:355` stamps it on every options row; replay propagates it (`seeder.py:429-443`). #9's futures-root filter doesn't touch options rows. Inert until the rithmic options capture runs (features.uoa). Council-cited (#4/BLOCKER-3), neither fixed nor in §H.
**Fix:** stamp from the active uoa/options spec (`_rec_uoa_spec` is already resolved at main.py:1304-1306).

**B3 · [minor/inert] seeder replay uses GC option-expiry rules for ES/NQ.** *(Fable)*
`seeder.py`: `resolve_expiry = getattr(symbology, 'resolve_expiry_datetime', None) or <GC resolver>`; `EquityIndexOptionSymbology` has no `resolve_expiry_datetime`, so replayed ES/NQ prints get GC monthly/weekly + 12:30 CT rules → wrong DTE. Live tap unaffected (expiry from bridge discovery). Gated.

**B4 · [minor/inert] NATS options-feed `_market_open()` still GC-pinned.** *(Fable + GPT)*
`nats_options_feed.py:32-34` `return GC.market_hours.is_open()`, used by the discovery/recalibration gate (:1204) and status (:1245). Council explicitly listed `:34`. Contained by main's product-hours supervisor, but the ES/NQ tap can report wrong status / retry during the 16:15-16:30 halt.

## C. MINOR — environment-specific

**C1 · [minor] standalone watchdog doesn't `load_dotenv()`.** *(GPT + verified)*
`load_dotenv()` runs only in `main.py:1141`. `run_watchdog()` now resolves the product via `load_profile_from_env()` (os.getenv, REQUIRED). `python -m booksmart.monitoring` with a `.env`-only `BOOKSMART_PROFILE` → raises before start. Docker `env_file` (production shared-spine) injects it → safe. New WP10 dependency; dev-invocation only.
**Fix:** `load_dotenv()` in `monitoring/__main__.py` (1 line).

**C2 · [minor] suffix-less `RITHMIC_CONTRACT_OVERRIDE` routes ES/NQ bars to COMEX.** *(GPT; known WP1a-deferred)*
`active_instrument.py` returns `RITHMIC_CONTRACT_OVERRIDE=ESU6` verbatim (no exchange validation); bar startup then hits the hardcoded COMEX fallback. TODO calls the fallback inert, but an accepted suffix-less override makes it reachable.

## D. COSMETIC (log/comment only — no runtime effect)

- **D1** active logs still say GC/rithmic under ES/NQ: CBOE-fail log interpolates `options_settings.provider.value` (=`rithmic` default) not `effective_options_provider` (main.py:4535); closure logs internal reason `gc_market_closed` (:4631). *(GPT nit)*
- **D2** stale comment `fusion.py:53` says ES grid "20×0.25=$5"; real is 16×0.25=$4 (code/tests correct). *(Fable nit)*
- **D3** whitespace-only line `main.py:4623` (residue of a removed GC import). *(Fable nit)*

---

## Confirmed SOUND by both seats (not exhaustive)
FIX-A #1 (singleton binding + mismatch reject), #2 (CBOE default + features.options gate), #4 (watchdog product resolution), #5 (tick 0.25 all three factories), #6 in-memory GEX 50/20, #7 market-hours funnel + off-main consumers (16:15-16:30 halt live); FIX-B #3 core (NQ $150K/$3M, seed 50, policy 1200/45/14, GC rebuild byte-identical), #8 (all 11 brief readers instrument-filtered), #9 (foreign-root futures drop), #12 (cob 50/4/80 · 200/15/600); FIX-C #11 (grid GC$2/ES$4/NQ$15 threaded), #13 (3 user-facing strings), minors _SPOT_FALLBACK + Juneteenth. **GC byte-identity intact; the lone over-baseline `test_economic_calendar` failure is genuinely pre-existing (blob-identical at `a8bfc43`/`7a9f728`/HEAD, confirmed by both seats + orchestrator).**

## Recommended fix set (all cheap, GC-safe)
1. **A1** — 2 kwargs (`multiplier=self._contract_multiplier`) at engine.py:189, :1234. *(highest value)*
2. **A2** — normalize blank `OPTIONS_SYMBOL` → relabel fires for ES/NQ.
3. **A3** — document NQ-observe-no-news (or wire decision-14 producer); fix TODO line 167; flag `fetch`.
4. **B1 + §H** — correct `OPERATOR-TODO §H` to the true UOA residual set now; de-gold the tap when UOA is scheduled.
5. **B2/B3/B4** — fold into the UOA-enablement work (inert until then); list in §H.
6. **C1** — `load_dotenv()` in `monitoring/__main__.py`.
7. **C2, D1-D3** — opportunistic.

Per audit discipline: **findings only — no code changed.** Awaiting go-ahead on which to fix (recommend A1+A2+A3+§H now; B/C/D fold into UOA-enablement or a cleanup pass).

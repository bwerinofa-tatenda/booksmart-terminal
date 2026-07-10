<!-- STAGING FILE (Fable-max, 2026-07-10). Design correction to the ES/NQ options architecture.
     NOT yet applied: a live workflow is reading tasks/reconciled-plan.md — the operator (or the next
     re-planning session) pastes §B blocks into the spine and hands §D to the workflow script.
     All line numbers grep-verified against the working tree on branch `symbol-agnostic` @ 04689da (WP1d). -->

# WP7b CORRECTION — Two-source ES/NQ options (CBOE = analytics only · CME/Rithmic = UOA)

**Operator correction (2026-07-10):** CBOE index chains (SPX→ES, NDX→NQ) are for options ANALYTICS
ONLY (GEX, walls, zero-gamma/zero-delta, vanna/charm, greeks — WP7b feed + WP7c enrichment). **UOA
for ES/NQ comes from CME options-on-futures via the existing Rithmic bridge** — real trade prints →
genuine BLOCK_TRADE / SHORT_DATED_OTM / VOLUME_SPIKE. The plan's `UOASnapshotAdapter`-for-cboe path
(deriving pseudo-UOA from per-strike deltas between consecutive CBOE snapshots) is DELETED from the
design, and no design surface may treat CBOE as the sole ES/NQ options source. GC is untouched:
Rithmic serves GC analytics + UOA through one feed, byte-identical.

---

## A. Corrected architecture

### A.1 Source matrix (per product, one process each)

| Product | Options analytics (OptionsEngine feed) | Options UOA (UOADetector feed) | options_trades rows |
|---|---|---|---|
| GC | `NatsOptionsFeed` (Rithmic OG chain) — **unchanged** | same feed's trade callback — **unchanged** | GC prints (unchanged) |
| ES | `CboeOptionsFeed` (SPX, WP7b) | **second** `NatsOptionsFeed` on CME ES options-on-futures, trade-tap only | ES CME prints (once UOA enabled) |
| NQ | `CboeOptionsFeed` (NDX, RTH-only map, WP7b) | **second** `NatsOptionsFeed` on CME NQ options-on-futures, trade-tap only | NQ CME prints (once UOA enabled) |

The two roles never mix: the CBOE feed never reaches the UOA detector (no `uoa_adapter`, no trade
inference); the CME tap's chain snapshots are never consumed by the OptionsEngine.

### A.2 How ES/NQ CME UOA is wired — concrete reuse of the GC path

The GC UOA pipeline is already product-agnostic downstream of the feed; every stage below is
existing code, grep-verified:

1. **Bridge subscription is command-driven, no C# change.** The Python feed publishes
   `{"action": "subscribe_options_underlying", underlying, exchange, expiration_date}` on
   `rithmic.command` (`options/feeds/nats_options_feed.py:833-839`; discovery request/reply on
   `rithmic.options.discovered.{contract}.{exchange}` :1000-1077; bridge-restart resubscribe
   :280-316; contract-roll teardown :318+). The same commands with `underlying="ESU6"/exchange="CME"`
   drive ES/NQ — the bridge is generic.
2. **Trade prints → OptionTrade.** Per-symbol subjects `rithmic.options.trade.{token}.{exchange}`
   (:851-856) plus the single wildcard `rithmic.options.trade.>` for far-OTM/weekly prints outside
   the subscribed set (:731-748, handler `_on_wildcard_option_trade` :1559-1592).
   `_build_option_trade` (:1481-1557) yields `OptionTrade` with aggressor, bid/ask from the feed's
   own quote cache, `underlying_price` from the feed's spot BBO, and a stable `source_trade_id`.
3. **Detector.** `main.py:1674-1684` — `options_feed.set_trade_callback(_on_option_trade)` →
   `uoa_detector.process_trade(trade)` → `UOAEvent`s on the event bus. For ES/NQ the identical
   callback is attached to the **UOA tap feed** instead of the engine feed. Detector, signal
   provider, persistence (`_persist_uoa` → `uoa_events`, `main.py:1010-1013`; alerts →
   `booksmart_data.uoa_alerts` :950-976), EOD ADV cron (:2912-2950) — all reused verbatim.
4. **Construction.** In main.py §7b: when the active spec's options arm is
   `CboeIndexOptionsSpec` AND its new `uoa_source` field (see B-flag below) is set AND the profile
   enables it (`features.uoa`), build a second `NatsOptionsFeed` from `uoa_source` (underlying,
   exchange, monthly/weekly product roots, symbology, strike/DTE policy passed as explicit kwargs —
   the `RithmicOptionsConfig` default factories are GC-hardwired via `_gc_options_spec()`,
   `options/feeds/config.py:211-215/:254-308`, and must not be used for the tap). Wire
   `set_instrument_provider` (the ES process's provider resolves the ES front month — the tap's
   discovery contract comes from there, `nats_options_feed.py:244-259`), call `subscribe_chain`,
   attach the trade callback. Do NOT hand this feed to `OptionsEngine`.
5. **WP1c spec follow-up (FLAG — required, small, additive).** `products/base.py:209-230`: the
   committed `OptionsSpec` union models ONE source per product, and `CboeIndexOptionsSpec` therefore
   implicitly implied "CBOE is the sole source". Correction: add
   `uoa_source: "RithmicOptionsSpec | None" = None` to `CboeIndexOptionsSpec` and reword the union
   comment (:228-229) — analytics source is the union arm; a CBOE-arm product MAY carry a Rithmic
   UOA source. `RithmicOptionsSpec` (:185-206) is reused as the arm type for ES/NQ instances
   (its `oic_proxy_symbol`/`oic_stock_id` GC defaults are inert for ES/NQ — provider `oic` is never
   selected there). GC's spec is untouched; `tests/options/test_options_spec_wp1c.py:88-97` still
   passes (additive field). Land this edit INSIDE WP7b — do not reopen WP1c.
6. **Symbology injection (new de-golding work decision 9 had avoided).**
   `parse_option_symbol` is OG-hardwired (`options/feeds/config.py:359-405`: literal `"OG"` root
   checks, 5-char weekly-root rule). `NatsOptionsFeed` imports it at module level
   (`nats_options_feed.py:23`) and uses it at :924 (discovery filter), :1082, :1334, :1418, :1499;
   `recorder/capture.py:293` uses it too. The corrected WP7b threads the spec symbology object
   (WP1c's `GCOptionSymbology` pattern, `products/base.py:109-181`) through both — default = today's
   GC functions, byte-identical. ES/NQ grammar objects are authored in WP8 as DRAFT (probe-gated,
   see E.1): the CME weekly-root families (ES: EW/EW1–EW4, Mon–Thu E1A…E5D families; NQ analogues)
   and Rithmic's spaced-symbol forms must be confirmed live, exactly as GC's were on 2026-06-04.
7. **Premium multiplier fix (correctness bug on the CME path).**
   `OptionTrade.premium` hardcodes `price * size * 100` (`options/uoa/types.py:140-142`) — correct
   for GC (100 oz) and for the OIC/GLD equity path, WRONG for ES ($50/pt) and NQ ($20/pt); every
   block/severity threshold in the detector is premium-driven (`detector.py:390-405,:497`).
   Fix: `contract_multiplier: int = 100` field on `OptionTrade`, set by the feed from the spec;
   default 100 keeps GC byte-identical. (`snapshot_adapter.py:249`'s own `*100` stays — it now lives
   only on the GC/OIC degraded path.)
8. **Recorder tap goes real + must be scoped.** `recorder/capture.py:100` subscribes
   `rithmic.options.trade.>` and `_options_trade_row` (:283-308) currently writes a row for EVERY
   print, stamping `underlying=""` when the symbol doesn't parse (:293-294). On the shared spine
   with ES/NQ options subscribed, each product's recorder would triple-write foreign prints into the
   shared `options_trades`. Correction (the options instantiation of the plan's A.5
   wildcard-capture rule): parse-gate the row on the ACTIVE product's symbology — non-parsing prints
   are dropped, parsing prints stamp `underlying = spec root`. Intentional recorder-side delta:
   GC stops persisting the rare unparseable/event-contract rows it writes today with
   `underlying=""` — capture-only table, no analytics consumer, flagged not silent.

### A.3 Enrichment realities on the CME tap (documented degradations, v1)

- **Greeks/OI sinks are symbol-keyed and cross-source.** `main.py:1633-1634` pushes the ENGINE's
  computed per-symbol deltas/OI into the detector — for ES/NQ the engine's symbols are CBOE legs,
  the detector's are CME option symbols: no matches. Consequences: moneyness classification falls
  back to strike-vs-`underlying_price` (`detector.py:471-472` — present and adequate; the tap
  supplies `underlying_price` from its spot BBO), and `volume_oi_ratio` is 0 except where Rithmic
  trade ticks carry OI (`nats_options_feed.py:1446-1448`). BLOCK_TRADE (premium/size),
  SHORT_DATED_OTM (DTE + strike-fallback moneyness) and VOLUME_SPIKE (daily-ADV multiples via
  ADVFetcher) all function.
- **Designed follow-up, not v1:** cross-source enrichment keyed by `{expiry_date}|{C/P}|{strike}`
  (the engine's collision-free key already exists — `options/engine.py:95-108`; CBOE strikes are
  basis-translated into futures points, so keys are comparable modulo basis error). Record as an
  OPERATOR-TODO §H optional cleanup; do not build in the sprint.
- **VOLUME_SPIKE semantics improve:** the trade-fed detector uses true daily-ADV multiples (the
  snapshot adapter's per-interval baseline caveat, `snapshot_adapter.py:57-62`, no longer applies to
  any ES/NQ path).
- **NQ hours split:** the NDX analytics map stays RTH-gated (unchanged), but CME NQ options trade
  nearly 24×5 on Globex — **UOA prints can legitimately fire overnight**. The RTH freeze applies to
  the map, not to UOA. (Prompt-pack patches in B.6 encode this.)

### A.4 Tension with decision 9 — surfaced for the operator

Decision 9 rejected CME ES/NQ options because they are **thin relative to the index complexes** —
that argument targeted the GAMMA MAP (structure quality) and stands. Real TRADE PRINTS for UOA are
a different use: sparse prints are still genuine evidence (a $500K block on thin CME ES options is
MORE informative, not less). Assumptions this correction rests on, for ratification (E.2/E.3):
(a) CME options-on-futures liquidity is sufficient for meaningful UOA event rates (soak-verifiable,
observe mode); (b) decision 9's "Rithmic options probing is no longer a prerequisite for ES/NQ" is
PARTIALLY REVERSED — probing is now a prerequisite **for enabling ES/NQ UOA only**, not for the
CBOE analytics feed, not for the observe soak (drafts ship `features.uoa: false`, soak runs
analytics-first).

### A.5 GC guarantees (unchanged, byte-identical)

One `NatsOptionsFeed` serves engine + UOA; provider gate `main.py:1636-1646` stays OIC-only (the
pre-existing `UOASnapshotAdapter` remains the OIC/GLD degraded path — it is pre-sprint code, kept,
never on any ES/NQ path); comment `main.py:1608-1610` stays accurate; symbology/multiplier
parameterization defaults reproduce today's bytes; WP0 fixture and golden prompt hashes unaffected.

---

## B. Ready-to-paste reconciled-plan replacements

### B.1 §4 anchor map — replace the whole `**Options**` block (currently the 6 bullets at "Roots `options/feeds/config.py:21-56`…" through "…never change.")

```markdown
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
```

### B.2 NEW ruling — insert as §5.7 (after §5.6)

```markdown
**5.7 Two-source ES/NQ options (operator correction 2026-07-10 — supersedes decision 9's UOA clause and the WP7b snapshot-UOA design):** CBOE index chains are ANALYTICS ONLY (GEX/walls/zero-gamma + WP7c dealer-flow); **ES/NQ UOA comes from CME options-on-futures trade prints via the existing Rithmic bridge**, reusing the GC UOA pipeline verbatim (detector, signal provider, persistence, ADV cron). Consequences: (1) the plan's `UOASnapshotAdapter`-for-cboe arm is DELETED — the `main.py:1637` gate stays OIC-only, the two-fixture snapshot-UOA integration test is not built, and no code may infer trades from CBOE snapshot deltas; the pre-existing `UOASnapshotAdapter` class survives untouched as the GC/OIC degraded path. (2) `CboeIndexOptionsSpec` gains `uoa_source: RithmicOptionsSpec | None = None` (additive WP1c follow-up landed inside WP7b; the CBOE arm no longer implies a sole source). (3) WP7b slice ii wires the UOA tap: a second engine-less `NatsOptionsFeed` built from `uoa_source` with explicit kwargs (never the GC-hardwired `RithmicOptionsConfig` default factories), instrument-provider-resolved discovery contract, `set_trade_callback` → the shared detector; profile gate `features.uoa` (only meaningful on CBOE-arm products; GC wiring untouched); symbology injected into `NatsOptionsFeed` + `recorder/capture.py` (GC-default byte-identical); `OptionTrade.contract_multiplier` (default 100) fixes the `uoa/types.py:142` premium hardcode (ES 50 / NQ 20). (4) The plan's "`options_trades` stays empty on these stacks — documented, not a bug" is WITHDRAWN — CME prints flow to `options_trades` once UOA is enabled; the A.5 wildcard-capture rule is instantiated as a symbology parse-gate in `_options_trade_row` (intentional recorder-side delta: GC stops writing today's rare `underlying=""` rows; capture-only table, no analytics consumer). (5) ES/NQ UOA is DISABLED in the draft profiles (`features.uoa: false`) until the operator's Rithmic ES/NQ options symbology probe (OPERATOR-TODO — same procedure as GC's 2026-06-04 probe); enabling it during a live soak falls under hard stop 4. (6) NQ split-hours: the NDX map stays RTH-gated; CME NQ options trade ~24×5, so UOA may fire overnight — the RTH freeze applies to the map only. (7) Companion-doc amendments (prompt-pack UOA-capability lines, calibration §7/§9 uoa stanzas) are pre-authored in the correction file and transcribed as a dedicated docs commit BEFORE WP4's fork — GC OLD strings untouched, so WP4's hash regime is unaffected. Cross-source greeks/OI enrichment by `{expiry|C/P|strike}` key is a designed non-goal (OPERATOR-TODO §H).
```

### B.3 §6 — replace the WP7b row

```markdown
- **WP7b (L, two slices):** *(i) CBOE analytics adapter* — corrected anchors: enum, factory:35, startup, interval `main.py:2740-2745`; `provides_greeks()→True`, basis translation, endpoint-agnostic (never set a live endpoint or launch a soak — OD-5); **NO UOASnapshotAdapter arm, no trade inference — the `main.py:1637` gate stays OIC-only** (§5.7). *(ii) CME UOA plumbing* — `CboeIndexOptionsSpec.uoa_source` (additive WP1c follow-up); second engine-less `NatsOptionsFeed` tap from `uoa_source` → `set_trade_callback` → shared detector; `features.uoa` profile gate (GC wiring untouched); symbology injection into `nats_options_feed.py` (:23/:924/:1082/:1334/:1418/:1499) + `capture.py:293` with GC defaults byte-identical; `OptionTrade.contract_multiplier` premium fix (`uoa/types.py:140-142`); capture parse-gate (`capture.py:283-308`, A.5 rule). Tests: CBOE fixture→snapshot golden + parity-basis + NQ hours gate (as before, minus snapshot-UOA); tap wiring unit tests (callback reaches detector; cboe feed never gets `uoa_adapter`; multiplier flows to premium); GC golden untouched. **Mandatory review.**
```

### B.4 §6 — replace the WP7c row (clarification only; scope unchanged)

```markdown
- **WP7c (M):** gflows dealer-flow port (MIT attribution; additive; GC untouched) — enriches the **CBOE analytics chain only**; no UOA surface (§5.7).
```

### B.5 §6 — replace the WP8 row

```markdown
- **WP8 (M):** `products/es.py`/`nq.py` (`EquityIndexContractCalendar`, third-Friday tests); `options=CboeIndexOptionsSpec(..., uoa_source=RithmicOptionsSpec(underlying="ES"|"NQ", exchange="CME", roots/symbology DRAFT — probe-gated §5.7))` with draft ES/NQ option-symbology grammar objects flagged unverified; templates = §9 verbatim MINUS killzones AND buysell stanzas, uoa stanza per the corrected values (correction file B.6.2 — trade-grade ladder ACTIVE, seeds confidence-L, soak-locked); profiles placeholder + observe + **`features.uoa: false`** (flip = operator, post-probe; live-soak enablement = hard stop 4); Δ3; **synthetic boot smokes are THIS WP's gate — no authorization (GAP-6)**; smoke must show the UOA tap NOT constructed when `features.uoa: false` and constructed-but-idle under synthetic mode when true.
```

### B.6 Companion-doc amendments (pre-authored — transcribe verbatim, dedicated docs commit before WP4)

**B.6.1 `docs/prompt-pack.md` patches** (only ES/NQ-new strings touched; no GC OLD-string targets move):

- `:91` table row header: `| UOA premium ladder (dormant on CBOE source) | …` → `| UOA premium ladder (LIVE — CME options-on-futures prints) | \`uoa.block_premium_usd\` | \`$100K / $2M\` | \`$100K / $2M\` | \`$150K / $3M\` |` (values per B.6.2, operator-ratified E.2).
- `:102` item 3 replace entirely: `3. **UOA capability** — UOA is fed by CME options-on-futures TRADE PRINTS via Rithmic (not the CBOE chain): BLOCK_TRADE, SHORT_DATED_OTM and VOLUME_SPIKE all fire. CME options are thinner than the index complexes — prints are sparse but genuine; committed premium remains the cleanest read of intent. Until the operator enables the CME tap (features.uoa), the UOA dimension is simply ABSENT — skill text must handle absence, never infer.`
- `:108` ES options-note, final sentence: `UOA on this source emits VOLUME_SPIKE only (no block/short-dated prints).` → `UOA is separate: CME ES options trade prints via Rithmic (block/short-dated/volume-spike all live when enabled; absent otherwise).`
- `:111` NQ options-note, sentence `UOA on this source emits VOLUME_SPIKE only.` → `UOA is separate: CME NQ options trade prints via Rithmic — prints can fire overnight even while this map is frozen (block/short-dated/volume-spike all live when enabled; absent otherwise).`
- `:272` ES/NQ dimension-4 line, clause `UOA on this source is VOLUME_SPIKE-only (no block prints) — a volume-vs-ADV confirmer` → `UOA is fed by CME options-on-futures prints — sparse but genuine; committed premium is the cleanest read of intent` (weights 45/35/20 KEPT — E.3).
- `:342` ES dimension description, clause `UOA on this source is VOLUME_SPIKE-only` → `UOA runs on CME ES options prints via Rithmic (separate source, all signal types)`.
- `:359` NQ equivalent, same replacement with `CME NQ options prints` + append `; UOA prints may fire overnight while the map is frozen`.
- `:445` ES §8 line-2 insert, sentence `UOA on this source emits VOLUME_SPIKE only — block/short-dated trade reads never fire.` → `UOA arrives separately from CME ES options prints via Rithmic — block/short-dated/volume-spike are all live when the tap is enabled.`
- `:449` NQ §8 line-2 insert, sentence `UOA emits VOLUME_SPIKE only.` → `UOA arrives separately from CME NQ options prints (near-24×5 — may fire overnight while this map is frozen).`
- `:458` severity-table caption: drop `(premium rows are DORMANT on this source — no trade prints; the ladder applies when a trade-grade feed exists. Volume-multiple severities are live.)` → `(premium rows are LIVE on the CME print source; ladder values are soak-calibration seeds.)`; ES rows re-seed LOW `<$100K` / MEDIUM `$100K–$500K` / HIGH `$500K–$2M` / EXTREME `>$2M`; NQ rows LOW `<$150K` / MEDIUM `$150K–$750K` / HIGH `$750K–$3M` / EXTREME `>$3M` (E.2).
- `§8 item 4` (`Interpreting UOA…` replacement sections, :463-482): prepend one bullet to each product's `### Patterns` list — ES: `- **Print source ≠ map source**: UOA prints come from CME ES options-on-futures (Rithmic), NOT the SPX chain that builds this map. Read print strikes directly as ES levels; expect sparse prints — one genuine block outweighs quiet tape.` NQ analogue with `CME NQ options` + the overnight note.

**B.6.2 Calibration-plan stanza corrections** (`docs/es-calibration-plan.md` §7 :285-288 + §9 uoa stanza :406-411; `docs/nq-calibration-plan.md` :286-289, :293(e), §9 :407-412):
- UOA capability rows → `BLOCK_TRADE / SHORT_DATED_OTM / VOLUME_SPIKE via CME options-on-futures prints (Rithmic tap); disabled until symbology probe (features.uoa)`.
- ES `uoa.block_premium_usd` → `{ min: 100000, extreme: 2000000 }` — notional parity: ES option ≈ $378K/contract (7550×50) vs GC ≈ $418K (4185×100); the old `$250K/$5M` was SPX-scale ($748K/contract) for a dormant ladder. Confidence L, soak-locked.
- NQ `uoa.block_premium_usd` → `{ min: 150000, extreme: 3000000 }` — NQ option ≈ $599K/contract (29950×20). Confidence L, soak-locked.
- `short_dated` stanzas: drop `[DORMANT …]` annotations — ACTIVE; values unchanged (scale-free).
- `options_adv_seed_per_strike`: re-annotate — the old seeds (ES 2500 / NQ 100) were derived from SPX/NDX chain volume for the snapshot adapter; the CME print stream is far thinner. Re-seed ES `500`, NQ `50`, confidence L; the ADVFetcher's rolling 5-day baseline supersedes seeds in soak.
- `futures_adv_seed`: unchanged (futures leg unaffected).
- Stanza header comments `LIVE via CBOE … — snapshot-grade UOA` → `UOA via CME options-on-futures prints (Rithmic tap, §5.7 correction); CBOE = analytics only`.

---

## C. Cleanup task list — "remove CBOE trade-inference" + "remove CBOE-as-sole-source"

Grep-verified (`cboe|CBOE|Cboe` across the repo): **no CBOE adapter code exists in `src/` yet** — WP7b
is unimplemented, so the trade-inference path is removed by NOT building it. The concrete items:

| # | Where | What | Owner |
|---|---|---|---|
| 1 | plan design (was `docs/symbol-agnostic-implementation-plan.md:115`) | `cboe → UOASnapshotAdapter` wiring arm + "`options_trades` … stays empty — documented, not a bug" | superseded by §5.7 — DO NOT BUILD (plan doc itself is not rewritten, per §5.6) |
| 2 | plan design (`…plan.md:116`) | "two-fixture UOA snapshot-adapter integration" test | not built; replaced by WP7b slice-ii tap tests (B.3) |
| 3 | plan design (`…plan.md:32`, decision 9) | "UOA runs snapshot-grade (VOLUME_SPIKE + live OI ratios; BLOCK_TRADE/SHORT_DATED_OTM structurally unavailable)" clause | superseded by §5.7 |
| 4 | `src/booksmart/products/base.py:209-230` | committed WP1c union implies one source per product (CBOE arm = sole source for ES/NQ) | WP7b slice ii: add `uoa_source` field + reword :228-229 comment (additive; test :88-97 unaffected) |
| 5 | `src/booksmart/main.py:1636-1646` | provider gate — the ONLY place a snapshot-UOA arm could attach | instruction to implementer: stays OIC-only; WP7b review asserts no `cboe` branch here |
| 6 | `src/booksmart/options/uoa/snapshot_adapter.py` (whole file) | pre-sprint GC/OIC degraded path — NOT CBOE code | KEEP untouched (GC byte-identity + surgical-changes rule); it simply never appears on an ES/NQ path |
| 7 | `docs/prompt-pack.md` :91,:102,:108,:111,:272,:342,:359,:445,:449,:458,§8-item-4 | "VOLUME_SPIKE only / dormant / no trade prints" capability claims | B.6.1 patches, dedicated docs commit BEFORE WP4 fork |
| 8 | `docs/es-calibration-plan.md:285-288,:406-411`; `docs/nq-calibration-plan.md:286-289,:293,:407-412` | snapshot-grade/dormant UOA stanza annotations + SPX/NDX-scale seeds | B.6.2 patches, same docs commit (before WP8 transcription) |
| 9 | `frontend-v2-*.{md,html}` (repo root, e.g. `frontend-v2-sprint-plan.md:461`) | "ES/NQ CBOE 10-min snapshots" as the sole options story | out of sprint scope (client is OUT); note only — no action |

**Placement:** items 4-6 belong in **WP7b** (slice ii + review checklist) — no dedicated WP is
warranted; items 7-8 are one dedicated **docs commit** (design-authority text, pre-authored above,
implementer transcribes) sequenced before WP4's scrub/fork commit.

---

## D. New WP7b `focus` string (paste into the workflow script)

```
WP7b — ES/NQ options, two sources. Slice i: CBOE index-chain adapter (CboeOptionsFeed) per plan WP7b for ANALYTICS ONLY — non-streaming polls, provides_greeks()=True vendor greeks, strike-band/DTE filter, additive basis translation to futures points, endpoint-agnostic via CBOE_BASE_URL/CBOE_API_KEY; corrected anchors: provider enum, factory:35, startup, interval main.py:2740-2745. Do NOT build the UOASnapshotAdapter arm or any trade-inference from CBOE snapshots — the main.py:1637 provider gate stays OIC-only and the cboe feed never receives uoa_adapter. Slice ii (spine §5.7): ES/NQ UOA comes from CME options-on-futures trade prints via the existing Rithmic bridge, reusing the GC UOA pipeline — add CboeIndexOptionsSpec.uoa_source (additive WP1c follow-up in products/base.py), construct a second engine-less NatsOptionsFeed from uoa_source with explicit kwargs (never the GC-hardwired RithmicOptionsConfig default factories), wire set_trade_callback → the shared UOADetector behind a features.uoa profile gate (GC wiring untouched); inject spec symbology into nats_options_feed.py + recorder/capture.py with GC defaults byte-identical; add OptionTrade.contract_multiplier (default 100) so premium math is spec-correct (ES 50/NQ 20); parse-gate _options_trade_row per the A.5 wildcard-capture rule. Never set a live endpoint, never enable a live CME options subscription, never launch a soak (OD-5 / hard stop 4). Gate: §2.2 + GC golden untouched + tap wiring unit tests. Mandatory Fable review.
```

---

## E. Operator decisions to flag (genuine — everything else is locked above)

1. **Rithmic ES/NQ options symbology probe (blocking for UOA enablement only).** ES/NQ CME option
   root families and Rithmic spaced-symbol grammar must be live-probed (GC precedent 2026-06-04)
   before `features.uoa` can flip true; includes confirming the shared Rithmic login's market-data
   entitlement covers CME equity-index options. Drafts ship `features.uoa: false`; the soak runs
   CBOE-analytics-first. → OPERATOR-TODO §A/§C addition; enabling during a live soak = hard stop 4.
2. **Ratify the re-seeded UOA values** (B.6.2): ES block ladder `$100K/$2M`, NQ `$150K/$3M`,
   per-strike ADV seeds ES 500 / NQ 50 — all confidence-L, observe-mode, soak-locked. The old
   SPX/NDX-scale values were derived for a dormant ladder and are wrong for CME print premiums.
3. **Ratify dimension-4 weights stay 45/35/20** for ES/NQ (recommended: the GEX-heavy split was
   justified by index-gamma structure, which is unchanged; CME UOA is real but sparse). Alternative:
   revert toward GC's 35/35/30 now that prints are genuine — post-soak call.
4. **Bridge load acknowledgement.** No C# change is needed (command-driven), but ES/NQ options
   discovery + template-105 chain subscriptions add symbols to the single shared bridge login —
   confirm Rithmic symbol-count/bandwidth headroom before the first live tap enablement.
5. **Prompt-pack + calibration-doc amendment authorization** (B.6 — pre-authored here; implementer
   transcribes as one docs commit before WP4). Without it, WP4 would bake the stale
   "VOLUME_SPIKE-only" doctrine into the ES/NQ skills verbatim.

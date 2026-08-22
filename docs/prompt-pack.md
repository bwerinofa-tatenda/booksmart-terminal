# BookSmart Prompt Pack — GC → ES / NQ (verbatim source)

**Status:** DRAFT for operator review. **Date:** 2026-07-06.
**Companions:** `docs/symbol-agnostic-implementation-plan.md` (WP4/WP8 consume this file), `docs/es-calibration-plan.md`, `docs/nq-calibration-plan.md` (§12 of each points here).
**Note:** `docs/*` is gitignored — add `!docs/prompt-pack.md` to the WP9 whitelist.

**Contract for the implementer:** every prose change below is FINAL TEXT — copy it exactly, character for character. Do not paraphrase, do not "improve", do not re-derive numbers. Where a GC value column exists, the parameterized GC render MUST be byte-identical to today's text (enforced by the WP4 golden-prompt snapshot). If any OLD string below fails to match the file when you apply it, STOP and surface the mismatch — do not adapt the patch yourself.

---

## 1. Architecture (locked decisions)

1. **Top-level skills fork per product**: `skills/gc/{market_macro,trader_expert,options_flow}.md` (current files moved, content unchanged), `skills/es/…`, `skills/nq/…` (built per §6–§8: copy the GC file, apply that product's patch list). Templates' `ai.skills` paths select the set.
2. **Specialist skills stay SHARED** at `skills/specialists/` and gain `{{token}}` placeholders (§5). `PromptBuilder` substitutes tokens at load from a dict built once at init. Rationale: 7 files × 3 products of forks is a maintenance disaster for content that is 95% product-neutral; the 5% is exactly the token table.
3. **Code personas/frame parameterize via the spec** — new frozen dataclass on `ProductSpec`:
   `prose: ProductProse` with fields `noun`, `noun_exchange`, `noun_hyphen`, `frame_descriptor`, `frame_tick_line`, `vocab_tokens: tuple[str, ...]` (all `str` unless noted). Values per product in §2. No other new fields; no formatting logic in the spec.
4. **Substitution dict** (specialists): built in `PromptBuilder.__init__` from `(spec, template)`:
   prose tokens ← `spec.prose` + literals in §5; numeric tokens ← the loaded template sections (svi.bucket_volume, absorption.trigger_volume, large_trades.threshold_contracts, followthrough thresholds, heatmap.cluster_ticks). Unresolved `{{…}}` after substitution → raise at startup (loud, not silent).
5. **Byte-identity gate:** WP4's snapshot test renders, for GC, all nine §2 strings + the frame + all seven substituted specialist files, and asserts equality with today's bytes.

---

## 2. Code-side persona strings (nine sites)

Implementation: each site formats with `spec.prose.*`. The table gives the exact phrase swapped in at each site; surrounding text is unchanged.

### 2.1 `ProductProse` values

| Field | GC (byte-identical) | ES | NQ |
|---|---|---|---|
| `noun` | `gold futures (GC)` | `E-mini S&P 500 futures (ES)` | `E-mini Nasdaq-100 futures (NQ)` |
| `noun_exchange` | `gold futures (GC, COMEX)` | `E-mini S&P 500 futures (ES, CME)` | `E-mini Nasdaq-100 futures (NQ, CME)` |
| `noun_hyphen` | `gold-futures (GC)` | `E-mini S&P 500 (ES)` | `E-mini Nasdaq-100 (NQ)` |
| `frame_descriptor` | `COMEX gold futures` | `CME E-mini S&P 500 futures` | `CME E-mini Nasdaq-100 futures` |
| `frame_tick_line` | `tick_size: 0.10 USD per oz, 10 USD per tick per contract` | `tick_size: 0.25 index points, 12.50 USD per tick per contract` | `tick_size: 0.25 index points, 5.00 USD per tick per contract` |
| `vocab_tokens` | `("comex", "gold")` | `("cme", "equities", "index", "spx")` | `("cme", "nasdaq", "index", "ndx")` |

### 2.2 Site map (phrase-in-context)

| # | Site | Today's phrase | Becomes |
|---|---|---|---|
| 1 | `prompt_builder.py:399` (daily recap system) | `the end-of-session daily recap analyst for gold futures (GC, COMEX)` | `…for {spec.prose.noun_exchange}` |
| 2 | `prompt_builder.py:472` (weekly recap system) | `the weekly gold-futures (GC) recap analyst` | `the weekly {spec.prose.noun_hyphen} recap analyst` |
| 3 | `prompt_builder.py:1794` (frame line 1) | `f"- instrument: {instrument} (COMEX gold futures)\n"` | `f"- instrument: {instrument} ({spec.prose.frame_descriptor})\n"` |
| 4 | `prompt_builder.py:1795` (frame line 2) | `f"- tick_size: 0.10 USD per oz, 10 USD per tick per contract\n"` | `f"- {spec.prose.frame_tick_line}\n"` |
| 5 | `prompt_builder.py:2177` (`_default_macro_system`) | `a senior macro-level gold futures (GC) market analyst` | `a senior macro-level {spec.prose.noun} market analyst` |
| 6 | `prompt_builder.py:2185` (`_default_trader_system`) | `a precision gold futures (GC) signal generator` | `a precision {spec.prose.noun} signal generator` |
| 7 | `eval.py:222` (brief judge) | `an expert evaluator of gold-futures (GC) macro analysis briefs` | `…of {spec.prose.noun_hyphen} macro analysis briefs` |
| 8 | `eval.py:277` (signal judge) | `an expert evaluator of gold-futures (GC) trade signals` | `…of {spec.prose.noun_hyphen} trade signals` |
| 9 | `orchestrator.py:2380` (veto auditor) | `a risk-management auditor for gold futures (GC) signals` | `…for {spec.prose.noun} signals` |

`_default_macro_system` / `_default_trader_system` become instance methods (or take the spec); mechanical, and the rest of each docstring/system text is unchanged.

**Sites 5 and 6 no longer exist.** Both methods were deleted on 2026-08-11. They were
the fallback personas the macro and signal sites used when a skills file failed to
load, and `_load_skill` raises on a missing or empty file now, so nothing reached
them. Rows 5 and 6 stay above as the record of what WP4 changed; they are not a map
of today's code. The other seven sites are unaffected.

### 2.3 `output_quality.py` `_MARKET_TOKENS`

Remove the literals `"comex"` and `"gold"` from the set; at startup, union the set with `set(spec.prose.vocab_tokens)`. GC behavior is byte-equal (same final set). Keep every other token.

### 2.4 Rendered frame examples (for the snapshot fixtures)

```
GC: - instrument: GCQ6 (COMEX gold futures)
    - tick_size: 0.10 USD per oz, 10 USD per tick per contract
ES: - instrument: ESU6 (CME E-mini S&P 500 futures)
    - tick_size: 0.25 index points, 12.50 USD per tick per contract
NQ: - instrument: NQU6 (CME E-mini Nasdaq-100 futures)
    - tick_size: 0.25 index points, 5.00 USD per tick per contract
```

---

## 3. Numeric sync registry (prose ↔ config lockstep)

These constants appear INSIDE skill prose and MUST equal the template values (calibration docs §9). If a soak-lock changes a template value, the same commit updates the matching prose sites (this table is the checklist; sites enumerated in §6–§8 patches).

| Prose constant | Config field | GC | ES | NQ |
|---|---|---|---|---|
| VP/heatmap shared grid | `heatmap.cluster_ticks` | `$2.0 / 20-tick` | `4.0-point / 16-tick` | `15-point / 60-tick` |
| Contract-2 `@price` tolerance / LOW-tier stop cap / stop-hunt proximity | `bias_tracker.price_tolerance_ticks` | `5 ticks ($0.50)` | `2 ticks (0.50 points)` | `12 ticks (3.0 points)` |
| Tick size in prose | spec | `0.10` | `0.25` | `0.25` |
| Archetype-D prior-trend bar | `price_regime."30m".drift` | `> 20 points` over ≥30 min | `> 15 points` | `> 125 points` |
| Large-print threshold | `large_trades.threshold_contracts` | `20 contracts` | `100 contracts` | `15 contracts` |
| Follow-through defaults | `large_trades.followthrough_*` | `100 in 1m / 500 in 5m` | `800 in 1m / 4000 in 5m` | `300 in 1m / 1500 in 5m` |
| Typical print size phrase | measured tape | `1–3 contracts` | `1–5 contracts` | `1–3 contracts` |
| "Torrent" print phrase | ~1.5–2.5× threshold | `30–50-lot` | `150–300-lot` | `25–50-lot` |
| Block size default | `heatmap.block_min_size` | `20` | `2000` | `50` |
| T1 near-band floor | `tier_min_t1_distance_ticks` | `$10` / `>=30-tick` | `2.5 points` / `>=10-tick` | `18.75 points` / `>=75-tick` |
| Front-run placement | `tier_front_run_ticks` / strong | `2 ticks / 3` | `1 tick / 2` | `4 ticks / 6` |
| Absorption trigger | `absorption.trigger_volume` | `trigger_volume=50` | `trigger_volume=500` | `trigger_volume=100` |
| SVI bucket | `svi.bucket_volume` | `500` | `4000` | `1500` |
| SVI directional floor | `svi.directional_min_buckets` | `5` | `5` | `5` |
| UOA premium ladder (LIVE — CME options-on-futures prints) | `uoa.block_premium_usd` | `$100K / $2M` | `$100K / $2M` | `$150K / $3M` |
| Options poll cadence | `fetch_interval_min` | `30 min` | `10 min` | `10 min (RTH-gated)` |

---

## 4. Options-dimension posture for ES/NQ (locked — REVERSED 2026-07-06, decision 9)

`features.options: true` — options are a **FIRST-CLASS dimension** for both products, sourced from CBOE index chains (SPX→ES, NDX→NQ; WP7b). Every options-touching patch below encodes these properties:

1. **Elevated weight** — unlike gold, index gamma structurally moves these underlyings. Dimension-4 internal weights become **GEX structure ≈ 45% / hedging composite ≈ 35% / UOA ≈ 20%**, 0DTE-vs-broader emphasis **70/30**, and **OI-built walls/zero-gamma may anchor a BALANCE/pinning PRIMARY** (an opex pin thesis is a legitimate options-anchored read). The gold-era "never vote alone" rule relaxes to: **never anchor a DIRECTIONAL primary alone**.
2. **Delayed map** — the payload is ~15-min delayed. OI-built structure (walls, zero-gamma) is trustworthy; 0DTE volume reads are directional only. **Never time an entry off the options map alone.**
3. **UOA capability** — UOA is fed by CME options-on-futures TRADE PRINTS via Rithmic (not the CBOE chain): BLOCK_TRADE, SHORT_DATED_OTM and VOLUME_SPIKE all fire. CME options are thinner than the index complexes — prints are sparse but genuine; committed premium remains the cleanest read of intent. Until the operator enables the CME tap (features.uoa), the UOA dimension is simply ABSENT — skill text must handle absence, never infer.
4. **NQ only: RTH-gated** — NDX options trade 09:30–16:15 ET with no GTH; the dimension votes only in RTH, and overnight the last map is **frozen structural context, labeled, never fresh evidence**.
5. **(WP7c) Dealer-flow extras** — when `zero_delta` / `net_vanna` / `net_charm` appear in the hedging payload they render (one added prompt-hedging line + one Telegram-digest line, format fixed at WP7c from the existing hedging-line style), and the options skill reads them via this verbatim paragraph (§8 build item 4b inserts it after the composite-score blockquote in both products' files):
> **DTE-driven dealer flows (when present).** `net_charm` is the dealer delta-decay drift: large negative charm into the close or into OPEX forces mechanical dealer selling as deltas bleed (mirror for positive) — strongest on 0DTE-heavy days; read it as a session-drift bias, never an entry trigger. `net_vanna` is delta sensitivity to vol: large vanna into a vol crush = dealer buy-back fuel (the post-event drift); into a vol spike = the reverse. `zero_delta` marks where the book's aggregate delta flips — a secondary magnet/pivot, subordinate to `zero_gamma`. All three are structural, ~15-min delayed, and subordinate to the gamma regime.

Standard options-note text (used by patches below, verbatim) — ES version:
> **Options here are SPX index options via CBOE (delayed ~15 min), basis-translated to ES points. OI-built structure (walls, zero-gamma) is trustworthy; 0DTE volume reads are directional only — never time an entry off the options map alone. UOA is separate: CME ES options trade prints via Rithmic (block/short-dated/volume-spike all live when enabled; absent otherwise).**

NQ version:
> **Options here are NDX index options via CBOE (delayed ~15 min, RTH-only), basis-translated to NQ points. NDX OI is thin — treat `volume_fallback` walls as low-confidence; outside RTH the map is frozen context, not fresh evidence. UOA is separate: CME NQ options trade prints via Rithmic — prints can fire overnight even while this map is frozen (block/short-dated/volume-spike all live when enabled; absent otherwise). Never time an entry off the options map alone.**

---

## 5. Shared specialists — token pass

### 5.1 Token table

| Token | GC value (byte-identical) | ES value | NQ value |
|---|---|---|---|
| `{{root}}` | `GC` | `ES` | `NQ` |
| `{{bsp_instrument}}` | `GC (COMEX gold)` | `ES (CME E-mini S&P 500)` | `NQ (CME E-mini Nasdaq-100)` |
| `{{cd_instrument}}` | `CME gold, GC` | `CME E-mini S&P 500, ES` | `CME E-mini Nasdaq-100, NQ` |
| `{{vp_product}}` | `gold futures (GC)` | `E-mini S&P 500 futures (ES)` | `E-mini Nasdaq-100 futures (NQ)` |
| `{{vp_grid}}` | `$2.0 / 20-tick` | `4.0-point / 16-tick` | `15-point / 60-tick` |
| `{{liq_instrument}}` | `GC gold futures, Rithmic feed` | `ES E-mini S&P 500 futures, Rithmic feed` | `NQ E-mini Nasdaq-100 futures, Rithmic feed` |
| `{{svi_bucket}}` | `500` | `4000` | `1500` |
| `{{svi_dmin_note}}` | `= 5 on GC, the template value` | `= 5 on ES, the template value` | `= 5 on NQ, the template value` |
| `{{aal_trigger}}` | `GC trigger_volume=50` | `ES trigger_volume=500` | `NQ trigger_volume=100` |

### 5.2 Per-file patches (exact old → new)

**`skills/specialists/buysell_program.md`** — line 2:
- OLD: `imbalance on GC (COMEX gold) futures for years and knows exactly what this signal is and, more`
- NEW: `imbalance on {{bsp_instrument}} futures for years and knows exactly what this signal is and, more`

**`skills/specialists/cumulative_delta.md`** — line 2:
- OLD: `watched signed aggressive volume on this one instrument (CME gold, GC) for years. You read ONE`
- NEW: `watched signed aggressive volume on this one instrument ({{cd_instrument}}) for years. You read ONE`

**`skills/specialists/large_trades.md`** — line 2:
- OLD: `print-by-print execution footprint on this one instrument (CME gold, GC) for years. You read ONE`
- NEW: `print-by-print execution footprint on this one instrument ({{cd_instrument}}) for years. You read ONE`

**`skills/specialists/volume_profile.md`** — line 2:
- OLD: `analyst who has read the volume profile of gold futures (GC) tick by tick for`
- NEW: `analyst who has read the volume profile of {{vp_product}} tick by tick for`

line 15:
- OLD: `traded volume on the SAME shared $2.0 / 20-tick grid, so when one of your levels`
- NEW: `traded volume on the SAME shared {{vp_grid}} grid, so when one of your levels`

**`skills/specialists/svi.md`** — line 2:
- OLD: `gold futures (GC) for years. You watch ONE instrument's signed-volume imbalance on a VOLUME CLOCK`
- NEW: `{{vp_product}} for years. You watch ONE instrument's signed-volume imbalance on a VOLUME CLOCK`

line 9:
- OLD: `SVI buckets aggressive trades into fixed-VOLUME buckets (500 GC contracts), not fixed time. Per`
- NEW: `SVI buckets aggressive trades into fixed-VOLUME buckets ({{svi_bucket}} {{root}} contracts), not fixed time. Per`

line 20:
- OLD: `  (= 5 on GC, the for_gold() config).`
- NEW: `  ({{svi_dmin_note}}).`

lines 138–143 — the `GC-specific:` block. OLD (verbatim, 6 lines starting `- GC-specific: liquidity peaks…` and ending `…standing GAP (G3, feature-request), not an operational instruction.`) is REPLACED per product (this block is a whole-block swap, not a token — the GC file keeps its text unchanged and the loader swaps the block by product; implement as token `{{svi_session_note}}` whose GC value is today's six lines verbatim):

ES value:
```
- ES-specific: liquidity concentrates in the US cash session (09:30–16:00 ET carries roughly
  two-thirds of volume); overnight Globex is far thinner and a single sweep can dominate a bucket.
  Off-RTH, down-weight confidence and treat a lone aggressive overnight push as a possible
  liquidity/stop run, not a trend. ES's tick-rule aggressor accuracy is the favourable case
  (~86%, vs ~67% on metals) — a lower data-quality risk than the metals deployments. NOTE: no
  emitted field exposes the fraction of buckets classified by exchange-flag vs tick-rule, so I
  CANNOT condition on that ratio; I hold it as a standing GAP (G3, feature-request), not an
  operational instruction.
```

NQ value:
```
- NQ-specific: liquidity concentrates in the US cash session (09:30–16:00 ET carries roughly
  two-thirds of volume); overnight Globex is thin and fast — a single sweep can dominate a bucket,
  and buckets close quickly in RTH bursts. Off-RTH, down-weight confidence and treat a lone
  aggressive overnight push as a possible liquidity/stop run, not a trend. NQ's tick-rule aggressor
  accuracy is closer to the ES case (~86%, vs ~67% on metals) — a lower data-quality risk. NOTE: no
  emitted field exposes the fraction of buckets classified by exchange-flag vs tick-rule, so I
  CANNOT condition on that ratio; I hold it as a standing GAP (G3, feature-request), not an
  operational instruction.
```

**`skills/specialists/liquidity.md`** — lines 2–3:
- OLD: `reader who has watched the resting-liquidity heatmap of this one instrument (GC` ⏎ `gold futures, Rithmic feed) tick by tick for years. You read ONE thing: where`
- NEW: `reader who has watched the resting-liquidity heatmap of this one instrument ({{liq_instrument}}) tick by tick for years. You read ONE thing: where`
  (two lines collapse to one; rewrap is acceptable here — this file is not byte-gated on wrap, only on rendered content. GC render must still read `(GC gold futures, Rithmic feed)`.)

line 37 (the tick-regime caveat inside the TIEBREAKER bullet):
- OLD: `  *raises* its weight, but only at the touch: GC is a **large-tick** instrument,`
- NEW: `  *raises* its weight, but only at the touch: {{obi_note}}`
- Token `{{obi_note}}` values — GC: `GC is a **large-tick** instrument,` · ES: `ES is a **thick-queue, large-tick** instrument,` · NQ: `NQ's book is thin and fine-ticked — the ratio is noisier here,`
  (the rest of the sentence — the Gould & Bonart caveat and the "tiebreaker only" rule — is product-neutral and unchanged.)

line 160:
- OLD: `resting liquidity on gold futures (GC) for years. You watch ONE thing: what happens to AGGRESSION when`
- NEW: `resting liquidity on {{vp_product}} for years. You watch ONE thing: what happens to AGGRESSION when`

line 171:
- OLD: `     trigger floor (max(trigger_volume, mean+2σ) once warm at ≥60 bursts; GC trigger_volume=50), opens`
- NEW: `     trigger floor (max(trigger_volume, mean+2σ) once warm at ≥60 bursts; {{aal_trigger}}), opens`

lines 317–319 — the `GC-specific:` block (three lines from `- GC-specific: blocks are absent…` through `…phantom walls — down-weight.`) → token `{{liq_feed_note}}`; GC value = today's three lines verbatim.

ES value:
```
- ES-specific: blocks are absent from the Rithmic ES feed, so block_flag corroboration comes from the
  large-trades tape proxy, not a true block channel. Liquidity concentrates in the US cash session;
  off-RTH a thinner book produces FALSE absorption (low level_avg_volume) and phantom walls — down-weight.
```

NQ value:
```
- NQ-specific: blocks are absent from the Rithmic NQ feed, so block_flag corroboration comes from the
  large-trades tape proxy, not a true block channel. The NQ book is thin at ALL hours — false absorption
  (low level_avg_volume) and phantom walls are the default risk, worst off-RTH — down-weight accordingly.
```

**`skills/specialists/options.md`** — line 2:
- OLD: `analyst who has read the gold (GC) options surface and dealer hedging flows for`
- NEW: `analyst who has read the {{opt_surface}} options surface and dealer hedging flows for`
- `{{opt_surface}}` — GC: `gold (GC)` · ES: `E-mini S&P 500 (ES)` · NQ: `E-mini Nasdaq-100 (NQ)`

line 102:
- OLD: `   and this is GC SINGLE-ROOT (multiplier 100), materially less reliable than the SPX`
- NEW: `   and this is {{opt_root_note}}, materially less reliable than the SPX`
- `{{opt_root_note}}` — GC: `GC SINGLE-ROOT (multiplier 100)` · ES: `SPX INDEX options (multiplier 100) — the home turf of this literature; the SPY/ES-listed legs of the complex remain invisible here` · NQ: `NDX INDEX options (multiplier 100) — thin OI, volume-fallback walls common; the QQQ complex carries most Nasdaq gamma and is invisible here`

line 105:
- OLD: ` - AROUND high-impact macro (CPI / FOMC / USD-for-gold): if event risk is visible`
- NEW: ` - AROUND high-impact macro ({{event_list}}): if event risk is visible`
- `{{event_list}}` — GC: `CPI / FOMC / USD-for-gold` · ES: `CPI / FOMC / NFP` · NQ: `CPI / FOMC / NFP / mega-cap earnings`

(The specialists' options file is shared; for ES/NQ it is only loaded when options are enabled — no DORMANT banner needed at specialist level.)

---

## 6. `skills/{es,nq}/market_macro.md` — build spec

**Base:** copy `skills/gc/market_macro.md`, then apply, in order: (1) the line patches below; (2) the exemplar numeric maps (§6.3); (3) the section replacement (§6.4). Anything not named is UNCHANGED.

### 6.1 Line patches (both products; per-product slots marked)

1. Line 3 persona sentence:
- OLD: `You are a senior gold futures (GC) market analyst. You produce **structured market briefs** in a conclusion-first, hypothesis + probability format. You never hedge with filler words and never write more than is necessary.`
- ES: `You are a senior E-mini S&P 500 futures (ES) market analyst. You produce **structured market briefs** in a conclusion-first, hypothesis + probability format. You never hedge with filler words and never write more than is necessary.`
- NQ: `You are a senior E-mini Nasdaq-100 futures (NQ) market analyst. You produce **structured market briefs** in a conclusion-first, hypothesis + probability format. You never hedge with filler words and never write more than is necessary.`

2. Line 38, dimension-4 availability note:
- OLD: `4. **OPTIONS / GAMMA:** options + hedging_pressure (+ UOA). Fully independent participants and feed. **Live** — GC options (OG monthlies + weeklies via Rithmic/NATS) including UOA. *When ABSENT (outage / empty chain), this dimension does not vote; do not infer it.*`
- ES: `4. **OPTIONS / GAMMA:** options + hedging_pressure (+ UOA). Fully independent participants and feed. **Live — SPX index options via CBOE (delayed ~15 min), basis-translated to ES points.** On this product the gamma map is first-class: OI-built walls and zero-gamma are primary map levels and may anchor a BALANCE/pinning primary. *When ABSENT (outage / empty chain), this dimension does not vote; do not infer it.*`
- NQ: `4. **OPTIONS / GAMMA:** options + hedging_pressure (+ UOA). Fully independent participants and feed. **Live — NDX index options via CBOE (delayed ~15 min), basis-translated to NQ points. RTH-ONLY: this dimension votes 09:30–16:15 ET; overnight the map is frozen structural context, never fresh evidence.** NDX OI is thin — discount `volume_fallback` walls. *When ABSENT (outage / empty chain), this dimension does not vote; do not infer it.*`

3. Line 40, the shared-grid parenthetical:
- OLD: `…(both partly derive from traded volume on the shared $2.0 / 20-tick grid):`
- ES: `…(both partly derive from traded volume on the shared 4.0-point / 16-tick grid):`
- NQ: `…(both partly derive from traded volume on the shared 15-point / 60-tick grid):`

4. Line 74, reliability-flags intro:
- OLD: `Reliability flags and cross-reads (production-observed):`
- ES/NQ: `Reliability flags and cross-reads (observed on GC production; revalidate during the {ES|NQ} soak):`

5. Lines 87–91 (the dimension-4 weighting bullet) — replace the whole bullet:
- OLD: `- Within dimension 4, weight GEX structure ≈ 35% / hedging composite ≈ 35% / UOA ≈ 30%. UOA is a directional-conviction confirmer — committed premium is the cleanest read of participant intent (severity floor unchanged: ≥HIGH, MEDIUM only in killzones). For GEX and hedging, lean on the 0DTE snapshot over broader-DTE structure ≈ 60/40 — same-day dealer positioning dominates intraday.`
- ES/NQ: `- Within dimension 4, weight GEX structure ≈ 45% / hedging composite ≈ 35% / UOA ≈ 20%. UOA is fed by CME options-on-futures prints — sparse but genuine; committed premium is the cleanest read of intent (severity floor unchanged: ≥HIGH, MEDIUM only in killzones). For GEX and hedging, lean on the 0DTE snapshot over broader-DTE structure ≈ 70/30 — same-day dealer positioning dominates these products intraday.`

6. Line 106 (Step 2 options scoring line): append at end — ES: ` The gamma map may also anchor a BALANCE/pinning primary when price sits between strong OI-built walls in MEAN_REVERSION with high regime_intensity.` · NQ: same sentence + ` Outside RTH this dimension scores 0 (frozen map = context only).`

6b. NEW — Conflict rule 5 (macro "Options fade regime", lines 141–143) — replace the rule:
- OLD: `5. **Options fade regime.** \`regime==MEAN_REVERSION\` (GEX>0) AND flow points away from the nearer wall → downgrade one conviction tier (STRONG→MODERATE, MODERATE→WEAK); never force WAIT on this rule alone. Archetype D requires \`regime==MOMENTUM\` outright.`
- ES/NQ: `5. **Options fade regime.** \`regime==MEAN_REVERSION\` (GEX>0) AND flow points away from the nearer wall → downgrade one conviction tier (STRONG→MODERATE, MODERATE→WEAK). **Escalation (index-product rule): if price is within ~0.3% of a strong OI-built wall (\`gex_basis=="oi"\`, high \`regime_intensity\`) and flow pushes INTO it, that is a full WAIT — the mechanical dealer fade at a hard wall outranks one flow vote.** Archetype D requires \`regime==MOMENTUM\` outright.`

7. Line 157, archetype-D precondition 1:
- OLD: `…net move > 20 points over the trailing ≥30 min`
- ES: `…net move > 15 points over the trailing ≥30 min` · NQ: `…net move > 125 points over the trailing ≥30 min`

8. Lines 175–177, archetype-D options gate:
- ES: UNCHANGED from GC (`regime==MOMENTUM` REQUIRED; outage → conviction capped MEDIUM).
- NQ: append at end: ` Overnight (RTH-frozen NDX map) counts as an outage for this gate.`

9. Lines 179–185 (D-gamma variant): prepend: `D-gamma is FIRST-CLASS on this product — 0DTE dealer hedging loops are the canonical {ES|NQ} squeeze; read the fuel from the 0DTE bucket. ` — text otherwise unchanged.

10. Line 266, Contract-2 price reconstruction:
- OLD: `Current price is reconstructed from the nearest heatmap key level (tick size 0.10, exactly as the prompt builder does); \`@price\` matches within **5 ticks ($0.50)**.`
- ES: `Current price is reconstructed from the nearest heatmap key level (tick size 0.25, exactly as the prompt builder does); \`@price\` matches within **2 ticks (0.50 points)**.`
- NQ: `Current price is reconstructed from the nearest heatmap key level (tick size 0.25, exactly as the prompt builder does); \`@price\` matches within **12 ticks (3.0 points)**.`

11. Line 474 (pre_event exemplar): `CPI in 25 min (HIGH GC sensitivity)` → ES: `CPI in 25 min (HIGH ES sensitivity)` · NQ: `CPI in 25 min (HIGH NQ sensitivity)`.

12. Line 768, event ladder:
- OLD: `- Historical GC sensitivity (CPI > FOMC > NFP > PMI > everything else)`
- ES: `- Historical ES sensitivity (FOMC > CPI > NFP > ISM > everything else)`
- NQ: `- Historical NQ sensitivity (FOMC > CPI > mega-cap earnings > NFP > ISM > everything else)`

### 6.2 Options-citing exemplar lines (REVERSED: options stay live; only raw GEX magnitudes are stripped — engine GEX units differ per product, and the exemplars' rule is "do NOT copy specific numbers")

defended_range, evidence bullet 2 — UNCHANGED from GC (walls + STACKING line stays; prices rebased by the §6.3 map).

cascade_prone, evidence bullet 2:
- OLD: `- Negative GEX (-48K, MOMENTUM) + heatmap regime DOWNTREND with offers stacking above 2330 → options × book-liquidity → supports A`
- NEW: `- Negative GEX (MOMENTUM, high regime_intensity) + heatmap regime DOWNTREND with offers stacking above 2330 → options × book-liquidity → supports A`

pre_event, key levels 1 and 2 — UNCHANGED from GC (call wall + VAH / put wall + VAL phrasing stays; prices rebased).

squeeze_watch_armed, evidence bullet 4:
- OLD: `- Negative GEX (-31K, MOMENTUM) with put wall 2315 below → squeeze fuel if the reclaim fires → supports A`
- NEW: `- Negative GEX (MOMENTUM) with put wall 2315 below → squeeze fuel if the reclaim fires → supports A`

insufficient_data, evidence bullet 3 — UNCHANGED from GC (`Options chain absent (gamma/UOA unavailable — outage/empty) → options dimension absent → data gap` — still the correct outage read on a live source; for NQ this is also the overnight state).

### 6.3 Exemplar numeric maps (find/replace every occurrence, per product)

ES map (quarter-grid, ~7,540 regime; ranges scaled to ATR 100 pts):
`2345.20→7541.25 · 2345→7541 · 2348→7544 · 2350-2354→7546-7551 · 2354→7551 · 2340→7536 · 2360→7556 · 2344-2346→7540-7542 · 2331→7534 · 2337→7540 · 2334→7537 · 2338→7541 · 2330→7532 · 2332→7535 · 2328→7529 · 2325→7526 · 2322→7522 · 2352→7549 · 2318→7517 · 2320→7519 · 2326→7524 · 2315→7514 · -9,400→-78,000 · -1,800→-15,000 · 28-point→23-point · -28 pts→-23 pts · +1.2→+1.0 · 40t→32t · (5m -0.02%, 30m +0.03%)→(5m -0.02%, 30m +0.03%) [unchanged, % are scale-free] · 2.4 → 0.8→2.4 → 0.8 [z-scores unchanged]`

NQ map (quarter-grid, ~29,900 regime; ranges scaled to ATR 738 pts):
`2345.20→29855.25 · 2345→29855 · 2348→29880 · 2350-2354→29895-29925 · 2354→29925 · 2340→29815 · 2360→29975 · 2344-2346→29848-29862 · 2331→29750 · 2337→29795 · 2334→29770 · 2338→29800 · 2330→29742 · 2332→29756 · 2328→29726 · 2325→29705 · 2322→29682 · 2352→29910 · 2318→29652 · 2320→29668 · 2326→29712 · 2315→29630 · -9,400→-29,000 · -1,800→-5,500 · 28-point→170-point · -28 pts→-170 pts · +1.2→+7.5 · 40t→160t · z-scores and % returns unchanged`

Both maps also apply to the directive lines inside exemplars (`ABSORPTION_BROKEN@2345#support` etc. — the price literal is caught by the map).

### 6.4 Section replacement — `## Gold-Specific Knowledge` (lines 847–855) → full new section

ES version (verbatim):
```
## ES-Specific Knowledge

- **Tick size:** 0.25 index points, $12.50 per tick per contract. **Contract size:** $50 × index (≈$378K notional at 7,550).
- **Primary killzones:** NY1 (15:25–16:15 UTC+2 = the 09:30 ET cash open) and NY_CLOSE (21:30–22:15 UTC+2 = the 15:30–16:15 ET close ramp, MOC imbalances + settle).
- **The cash open dominates:** roughly two-thirds of ES volume prints in RTH (09:30–16:00 ET); overnight reads are thinner and gap-prone into the open.
- **Monday:** weekend-gap resolution (gap-and-go vs gap-fill) sets the early tone.
- **Wednesday:** FOMC-decision days (8/year) — suppress directional conviction into 14:00 ET.
- **Friday:** weekly-opex pinning into the close; MOC flows dominate the last 30 minutes.
- **Quarterly (Mar/Jun/Sep/Dec) third Friday:** quad-witching — volume spikes and the roll distorts front-month prints in the preceding week.
- **Maintenance halt:** the tape freezes 16:15–16:30 ET daily — cumulative windows spanning the halt read stale for those 15 minutes; do not read the freeze as balance.
- **Options:** LIVE — SPX index options via CBOE (delayed ~15 min), basis-translated to ES points; ~60% of SPX volume is 0DTE (daily PM expiries + AM monthlies); OI-built walls and zero-gamma are first-class map levels; UOA runs on CME ES options prints via Rithmic (separate source, all signal types).
- **Session boundary:** SVI / Delta / Volume-Profile reset at the CME session close — 21:00 UTC (summer/DST) / 22:00 UTC (winter), DST-aware; the new Globex session opens an hour later (22:00/23:00 UTC). Immediately after the reset, cumulative state is ~0 by construction and must not be read as "neutral flow" or "balanced value" — treat early-session cumulatives and the young value area as provisional until enough has accumulated.
```

NQ version (verbatim):
```
## NQ-Specific Knowledge

- **Tick size:** 0.25 index points, $5.00 per tick per contract. **Contract size:** $20 × index (≈$599K notional at 29,950 — the largest notional of the CME equity minis).
- **Primary killzones:** NY1 (15:25–16:15 UTC+2 = the 09:30 ET cash open) and NY_CLOSE (21:30–22:15 UTC+2 = the 15:30–16:15 ET close ramp, MOC imbalances + settle).
- **Thin book, fast tape:** NQ carries a fraction of ES's resting depth — price travels further per unit of flow, sweeps overshoot, and phantom walls are common; discount lone book events harder than on ES.
- **The cash open dominates:** roughly two-thirds of NQ volume prints in RTH (09:30–16:00 ET).
- **Mega-cap earnings (≈8 nights/quarter, after 16:00 ET):** NQ gaps violently outside every killzone window — treat post-earnings overnight reads as event tape, not trend.
- **Wednesday:** FOMC-decision days — suppress directional conviction into 14:00 ET; NQ amplifies the rates impulse relative to ES.
- **Friday:** weekly-opex pinning into the close; MOC flows dominate the last 30 minutes.
- **Quarterly (Mar/Jun/Sep/Dec) third Friday:** quad-witching — volume spikes and the roll distorts front-month prints in the preceding week.
- **Maintenance halt:** the tape freezes 16:15–16:30 ET daily — cumulative windows spanning the halt read stale for those 15 minutes; do not read the freeze as balance.
- **Options:** LIVE — NDX index options via CBOE (delayed ~15 min), basis-translated to NQ points; **RTH-only** (no GTH — overnight the map is frozen context, never fresh evidence); NDX OI is thin, so discount volume-built walls; UOA runs on CME NQ options prints via Rithmic (separate source, all signal types); UOA prints may fire overnight while the map is frozen.
- **Session boundary:** SVI / Delta / Volume-Profile reset at the CME session close — 21:00 UTC (summer/DST) / 22:00 UTC (winter), DST-aware; the new Globex session opens an hour later (22:00/23:00 UTC). Immediately after the reset, cumulative state is ~0 by construction and must not be read as "neutral flow" or "balanced value" — treat early-session cumulatives and the young value area as provisional until enough has accumulated.
```

---

## 7. `skills/{es,nq}/trader_expert.md` — build spec

**Base:** copy `skills/gc/trader_expert.md`, then apply. Anything not named is UNCHANGED.

### 7.1 Line patches

1. Line 3 persona:
- OLD: `You are a precision gold futures (GC) signal generator. You receive a **macro brief** …`
- ES: `You are a precision E-mini S&P 500 futures (ES) signal generator. You receive a **macro brief** …`
- NQ: `You are a precision E-mini Nasdaq-100 futures (NQ) signal generator. You receive a **macro brief** …`
(only the product phrase changes; rest of the sentence verbatim.)

2. Line 50 shared-grid parenthetical — same swap as §6.1 item 3.

3. LOW-tier stop-cap sites — replace the tick figure at EVERY occurrence (lines 148, 166, 182, 333, 344, 353; plus `orchestrator.py:2391` veto text `capped at <=5 ticks`):
- `5-tick` / `≤5-tick` / `<=5 ticks` → ES: `2-tick` / `≤2-tick` / `<=2 ticks` · NQ: `12-tick` / `≤12-tick` / `<=12 ticks`
(same quantum as Contract-2 tolerance — one number everywhere, per §3 registry.)

4. Line 250 news suppression:
- OLD: `Around high-impact macro (CPI/FOMC/geopolitical/USD-for-gold within the calendar window)…`
- ES: `Around high-impact macro (CPI/FOMC/NFP/geopolitical within the calendar window)…`
- NQ: `Around high-impact macro (CPI/FOMC/NFP/mega-cap earnings/geopolitical within the calendar window)…`

5. Line 251 OBI tiebreaker note:
- OLD: `Gold's large tick is the favourable case, but **never base a thesis on it** — use it only to break a tie between two otherwise-equal reads.`
- ES: `ES's thick queues are the favourable case for the read, but **never base a thesis on it** — use it only to break a tie between two otherwise-equal reads.`
- NQ: `NQ's thin book makes the ratio noisy — **never base a thesis on it**; use it only to break a tie between two otherwise-equal reads.`

6. Line 457 stop-hunt proximity: `within 5 ticks of a heatmap key level` → ES `within 2 ticks …` · NQ `within 12 ticks …`.

7. Line 488 target placement:
- OLD: `(front-run: 2 ticks in front, 3 for a strong block)`
- ES: `(front-run: 1 tick in front, 2 for a strong block)` · NQ: `(front-run: 4 ticks in front, 6 for a strong block)`

8. Lines 490–491 near-band:
- OLD: `- NEAR-BAND. A target row flagged \`t1ok\` may claim T1 even when nearer than\n  $10 (it cleared the >=30-tick floor). A row without \`t1ok\` may NOT be T1.`
- ES: `…nearer than\n  2.5 points (it cleared the >=10-tick floor). …`
- NQ: `…nearer than\n  18.75 points (it cleared the >=75-tick floor). …`

9. Line 538 continuation options line: append ` (map is ~15-min delayed — walls are structure, not entry timing)` after `Options: MOMENTUM (GEX<0), wall cleared.`

10. Lines 592–594 archetype-D bar — same swap as §6.1 item 7 (`> 20 points` → 15 ES / 125 NQ).

11. Lines 611–613 archetype-D options gate — same treatment as §6.1 item 8 (ES: unchanged from GC; NQ: append the overnight-counts-as-outage sentence).

12. Lines 615–621 D-gamma variant — same FIRST-CLASS prepend as §6.1 item 9.

13. Lines 381–386 WAIT_OPTIONS_FADE rule — replace the haircut sentence (mirror of §6.1 item 6b):
- OLD: `An opposing hedging read is a ONE-TIER HAIRCUT (STRONG→MODERATE, MODERATE→WEAK) — never a standalone WAIT; the GATE 3 floor already suppresses reads with no other support.`
- ES/NQ: `An opposing hedging read is a ONE-TIER HAIRCUT (STRONG→MODERATE, MODERATE→WEAK) — EXCEPT the index-product escalation: price within ~0.3% of a strong OI-built wall (\`gex_basis=="oi"\`, high \`regime_intensity\`) with flow pushing INTO it is a full WAIT_OPTIONS_FADE.`

14. Line 573 balance options line — UNCHANGED from GC (`- Options: MEAN_REVERSION, pinned between put-wall and call-wall.`).

15. Line 732 block size: `A block is a single resting level at/above the block size (default 20) on the role-relevant side.` → ES `(default 2000)` · NQ `(default 50)`.

16. Line 769 print threshold: `single trade whose size meets or exceeds the runtime threshold (default 20 contracts)` → ES `(default 100 contracts)` · NQ `(default 15 contracts)`.

17. Line 774 relative-size prose:
- OLD: `A 20-lot print on a thin tape (typical print 1–3 contracts) is a real footprint; a 20-lot print in a torrent of 30–50-lot prints is dust.`
- ES: `A 100-lot print on a quiet tape (typical print 1–5 contracts) is a real footprint; a 100-lot print in a torrent of 150–300-lot prints is dust.`
- NQ: `A 15-lot print on a thin tape (typical print 1–3 contracts) is a real footprint; a 15-lot print in a torrent of 25–50-lot prints is dust.`

18. Line 784 follow-through defaults: `(default **100 in 1m** / **500 in 5m**)` → ES `(default **800 in 1m** / **4000 in 5m**)` · NQ `(default **300 in 1m** / **1500 in 5m**)`.

19. Lines 855–857 Contract-2 tolerance — same swap as §6.1 item 10 (`5 ticks / $0.50`, `tick 0.10` → per product).

20. Worked NO-SIGNAL examples (lines 957–961) numeric maps:
- ES: `3318.5→7556.50 · 3302→7532 · 3316→7554 · 3309→7543 · 3310.5→7544.50 · 3320→7558`
- NQ: `3318.5→29942.50 · 3302→29795 · 3316→29930 · 3309→29862.50 · 3310.5→29852.50 · 3320→29950`

21. Section `## Gold-Specific Knowledge` (lines 974–982) → replace with the SAME per-product section as §6.4 (identical text, so macro and trader skills carry one consistent knowledge block).

---

## 8. `skills/{es,nq}/options_flow.md` — build spec

**Base:** copy `skills/gc/options_flow.md`, then:

1. Insert as new line 2 (right under the H1), verbatim — ES:
```
> **SOURCE: CBOE SPX index chain (delayed ~15 min), basis-translated to ES points.** UOA arrives separately from CME ES options prints via Rithmic — block/short-dated/volume-spike are all live when the tap is enabled. Structure (OI walls, zero-gamma) is trustworthy; never time an entry off this map alone.
```
NQ:
```
> **SOURCE: CBOE NDX index chain (delayed ~15 min, RTH-ONLY), basis-translated to NQ points.** Overnight the map is frozen context, never fresh evidence. NDX OI is thin — discount volume-fallback walls. UOA arrives separately from CME NQ options prints (near-24×5 — may fire overnight while this map is frozen). Never time an entry off this map alone.
```
1b. Doctrine elevation (three surgical swaps, both products):
- Line 3: `**But in this pipeline you are not a standalone directional engine.**` → `**On this product the gamma complex is a primary market mover — your map is first-class, though you still never anchor a DIRECTIONAL primary alone (a BALANCE/pinning primary at strong OI-built walls is sanctioned).**`
- Line 5 heading: `## Your role: amplify or dampen, never vote a direction alone` → `## Your role: first-class structural map + regime multiplier — directional primaries still need flow`
- Line 13: `You contribute a **low-weight ± nudge** to the confluence score` → `You contribute a **structural map, a regime multiplier, and a measured ± nudge** to the confluence score`
2. Line 3 persona: `You are a senior options-flow analyst…` — unchanged (product-neutral). H1 unchanged.
3. §"Absence & freshness" live-note: `**The options feed is LIVE** — GC options (OG monthlies + weeklies) stream via Rithmic/NATS (since 2026-06-04).` → ES: `**The options feed is LIVE** — SPX index options via CBOE REST (delayed ~15 min), polled every 10 min across the near-24×5 GTH session.` · NQ: `**The options feed is LIVE during RTH only** — NDX index options via CBOE REST (delayed ~15 min), polled every 10 min 09:30–16:15 ET; there is no overnight session.`
4b. Insert the §4 point-5 dealer-flows blockquote (verbatim) immediately after the composite-score blockquote (`> **How the composite `score` / `direction` is built.** …`), both products.
3b. Severity table (§"Severity and weight") premium column — ES rows: LOW `<$100K` / MEDIUM `$100K–$500K` / HIGH `$500K–$2M` / EXTREME `>$2M`; NQ rows: LOW `<$150K` / MEDIUM `$150K–$750K` / HIGH `$750K–$3M` / EXTREME `>$3M`; append to the table caption: `(premium rows are LIVE on the CME print source; ladder values are soak-calibration seeds.)`
4. Section `## Interpreting UOA for Gold (GC)` (lines 75–91) → replace entirely:

ES version (verbatim):
```
## Interpreting UOA for the E-mini S&P 500 (ES)

### ES-Specific Patterns
- **Print source ≠ map source**: UOA prints come from CME ES options-on-futures (Rithmic), NOT the SPX chain that builds this map. Read print strikes directly as ES levels; expect sparse prints — one genuine block outweighs quiet tape.
- **CBOE SPX index chain, basis-translated**: the map is built from SPX index options (CBOE, ~15-min delayed); each strike is basis-translated into ES points inside the adapter (front-quarter basis ≈ 10–30 pts). SPX IS the index-gamma complex that moves ES — read the translated strikes as ES levels.
- **This IS the index-gamma map**: because the feed is the SPX complex itself (not the thin CME ES-options root), the walls and zero-gamma are the real dealer map — no single-root discount. Per-leg OI makes `gex_basis="oi"` the norm.
- **0DTE dominance**: a large share of SPX options volume is same-day expiry (SPX lists M/W/F + daily expiries) — gamma structure decays intraday and re-forms next morning; the 0DTE snapshot outweighs broader DTE for intraday reads.
- **Rate sensitivity**: positioning ahead of FOMC/CPI dominates; equity-index gamma flips regime around those releases.
- **Opex mechanics**: weekly Friday pinning; quarterly quad-witch unwinds are the strongest mechanical flows of the year.

### Strikes (SPX, basis-translated to ES points)
SPX strikes list in index points (5-point increments near the money, 25/50-point further out) and are basis-translated to ES points in the adapter — read them directly as ES levels at the same spacing.

### Timing Patterns
- **Pre-FOMC**: positioning 24–48 hours before (informed players front-run).
- **Pre-CPI**: directional bets 1–2 days prior.
- **0DTE session shape**: gamma builds after the open and decays into the 16:00 ET cash close.
- **Options expiration**: weekly (Fri) and quarterly (3rd Fri) create mechanical flows (net gamma decays into expiry → OPEX un-pinning).
```

NQ version: same section retitled `E-mini Nasdaq-100 (NQ)`, sourced from the **CBOE NDX index chain (RTH-only), basis-translated to NQ points** (front-quarter basis ≈ 70–140 pts); the "index-gamma map" bullet keeps the *no-discount* framing but appends **NDX OI is thin — volume-fallback walls are common and low-confidence; the QQQ ratio-proxy is the documented escape hatch if the soak shows NDX walls untradeable**; strikes `25-point increments near the money, 100-point further out` (basis-translated to NQ points); overnight the map is frozen context, never fresh; add final Timing bullet: `- **Mega-cap earnings**: after-hours single-name gamma bleeds into NQ index gamma the following session.`

5. Line 130 cross-check threshold: `(single trade ≥ runtime threshold, default 20 GC contracts)` → ES `(single trade ≥ runtime threshold, default 100 ES contracts)` · NQ `(default 15 NQ contracts)`.
6. Line 133 follow-through defaults: `(default **100 contracts in 1m** or **500 contracts in 5m**, including the origin print)` → per-product values from §3.
7. Line 140 `**Mechanical dealer hedge (the dominant case for GC).**` → `…(the dominant case for {ES|NQ}).`
8. Line 189 `…the GC chain is absent or thin (low OI is common on GC wings)…` → ES: `…the SPX chain is absent or the basis is stale (rare — SPX is deep; the engine skips the cycle when spot_source is stale)…` · NQ: `…the NDX chain is thin or the basis is stale (NDX OI is genuinely thin — volume-fallback walls are common)…`
9. Line 195 event line: `(CPI / FOMC / geopolitical / USD for gold)` → ES `(CPI / FOMC / NFP / geopolitical)` · NQ `(CPI / FOMC / NFP / mega-cap earnings / geopolitical)`.

---

## 9. What deliberately does NOT change

- `eval.py` rubric bodies (`BRIEF_RUBRIC`/`SIGNAL_RUBRIC`) — grep-verified product-neutral.
- `prompt_builder.py:2163–2171` UOA fallback interpretation — product-neutral ($ premiums are USD everywhere).
- `telegram/formatters.py:52` comment; brief titles are template-fed (WP2).
- Specialist files' analytical content beyond the §5 patch list — including `volume_profile.md`'s "five dimensions" wording (pre-existing inconsistency with the six-dimension model; not this project's fix — flagged, untouched).
- All Contract-1/Contract-2 grammar, gate structure, NO_SIGNAL tokens, exemplar structure/probabilities — product-invariant by design.

---

## 10. Cross-market context block (WP7d — ES↔NQ, verbatim)

Rendered between the instrument frame and the indicator sections of the market-brief prompt, ONLY when the profile sets `features.cross_context`. GC renders nothing (feature absent → zero output; golden-safe). Sibling: ES→NQ, NQ→ES.

**Placeholder convention:** single-brace `{FIELDS}` below are runtime-filled by the builder (like the frame), NOT §5 `{{tokens}}`. `{STALENESS_MIN}` comes from the template's `cross_context.staleness_minutes` — nothing numeric is hardcoded in the prose, so §3 gains no sync row.

Data-present variant (verbatim):

> CROSS-MARKET CONTEXT — {SIBLING_NAME} ({SIBLING_ROOT}), as of {SIBLING_ASOF_HHMM} ET ({SIBLING_AGE_MIN}m ago)
> - Price: {SIBLING_PRICE} ({SIBLING_SESSION_CHANGE_PCT}% this session)
> - Relative volume: {SIBLING_RVOL}x its 20-day pace at this time of day
> - Latest {SIBLING_ROOT} brief headline: "{SIBLING_BRIEF_HEADLINE}"
>
> Doctrine: {ROOT} and {SIBLING_ROOT} track the same US equity complex (correlation ≈0.9), so treat this as correlated context, not confirmation — agreement is the default and carries little information. **Divergence is the signal:** if one breaks a level the other refuses to confirm, or their session directions split, say so explicitly and weigh it in the thesis. Never import {SIBLING_ROOT} price levels, walls, or targets as {ROOT} levels — structure does not translate across contracts.

Unavailable variant (verbatim — rendered when the sibling's latest data is older than `staleness_minutes` or absent):

> CROSS-MARKET CONTEXT — {SIBLING_ROOT}: unavailable (last update {SIBLING_AGE_MIN}m ago; freshness threshold {STALENESS_MIN}m). Build the brief from {ROOT} evidence alone and do not infer anything from this absence.

Build notes (implementer): headline = the first line of the sibling's most recent `booksmart_data.market_briefs` row (instrument keying — WP5); price/Δ%/rvol from sibling `minute_bars`; age = now − latest sibling bar; read via `get_bd_session` following the `ai/specialists/history.py` precedent (data-sprint Phase 8). The block NEVER raises and NEVER blocks brief generation (bulkhead rule, implementation plan WP7d/A.5).

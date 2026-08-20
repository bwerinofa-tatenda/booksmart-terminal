# BookSmart — New-Symbol Calibration Guide

**Purpose:** the reusable recipe for calibrating BookSmart to a **new** futures product — one that is *not* GC, ES, or NQ. Those three are the worked references, not the subject: GC is the measured production anchor; `docs/es-calibration-plan.md` and `docs/nq-calibration-plan.md` are two complete calibrations you can imitate line-for-line. This document is the general method behind them, written for the symbol after them (SI, CL, RTY, HG, ZN, …).

**Status:** METHODOLOGY REFERENCE.
**Scope:** this guide is for the symbol *after* ES/NQ (SI, CL, RTY, …). It sits downstream of the **entire** symbol-agnostic refactor: it presumes that refactor has already landed, so the machinery it drives — the ProductSpec / AnalysisTemplate / SessionProfile triad, the golden config serializer, the template loader (implementation plan WP0–WP9) — already exists. A calibration produces one `config/templates/<symbol>-draft.yaml` and one `config/profiles/<symbol>-draft.yaml`: the general form of what WP8 did by hand for ES/NQ.
**Housekeeping:** `docs/*` is gitignored; whitelist `!docs/calibration-guide.md` if you want it tracked in git.

---

## 1. Why calibration exists

Every BookSmart tunable was set by *observation* against a live product. A GC large-trade threshold of `20` is not the number twenty — it is *"the 99.75th percentile of GC prints,"* which merely evaluates to 20. Copy `20` to a product whose prints run ten times larger and the large-trade detector goes silent; copy it to a thinner product and it screams on every tick.

> **A raw config value is a proportion of a market statistic wearing an absolute-number costume.**

Calibration strips the costume off — recovers the proportion — and re-dresses it in the *target's* statistics. Raw copying produces confidently-wrong signals; that is the failure mode this guide prevents.

---

## 2. The method

```
reference-config ÷ reference-stat  =  normalized quantity
normalized quantity × target-stat  =  target-config
```

Two ingredients per value: **which statistic** it is a proportion of (the *family*), and **what proportion** (measured off the reference product). The reference side is *measured, never estimated* — computed from the reference product's production database. The target side is *researched* at seed time and *re-measured* at lock time (§3).

### 2.1 Normalization families

| Family | Statistic it rides on | Typical fields |
|---|---|---|
| **ADV-fraction** | average daily volume (feed-observed, front month) | volume-clock buckets, session-cumulative volume gates |
| **RTH-rate** | per-minute volume during regular hours | burst gates (N contracts within seconds/minutes) |
| **ATR-fraction** | ATR(14), or the per-horizon \|move\| distribution | movement thresholds, level-reach distances |
| **Price-fraction** | % of price | structural bin widths (price/cluster buckets) |
| **Percentile-of-tape** | a measured CDF (prints, net delta, resting depth) | large-trade threshold, delta floors, depth walls |
| **Keep-as-is** | — (already scale-free) | z-scores, ratios, %, counts, durations |

### 2.2 How to pick the family (a decision list, in order)

1. Is it a **z-score, ratio, percentage, count, or a duration** (`*_seconds/_ms/_minutes`)? → **keep-as-is**. This is the largest bucket. Normalized internals and CME microstructure *time* transfer directly across products; do not touch them. (See §2.4.)
2. Is it a **volume gate measured over a session or a day**? → **ADV-fraction**.
3. Is it a **volume gate measured over seconds or a few minutes** (a burst)? → **RTH-rate**.
4. Is it a **price distance, movement threshold, or level-reach**? → **ATR-fraction**.
5. Is it a **structural bin width** (dollars per bucket)? → **price-fraction**.
6. Is it a **threshold on the tape or book distribution** — print size, net delta, resting depth? → **percentile-of-tape**. **This family must be soak-locked** (§3): you cannot know the target's CDF from public data, so its seed is a rough guess and its lock is a percentile query.

### 2.3 When two families disagree

They will. Percentage-volatility and dollar-volatility diverge whenever the target's ATR% differs from the reference's (on ES it is ~half of GC's, so ATR-fraction and price-fraction split ~2.2×). When a field is claimed by two families:

- Compute **both** candidate values and write them both into the derivation note.
- Pick by the indicator's **mechanism**, not by taste. Example: an absorption trigger counts volume *traded through* a level, so it rides on tape-*rate*, not resting-*depth* — even though "size at a level" superficially smells like depth.
- Apply any **microstructure temper** the mechanism demands (e.g. a coarser tick concentrates more volume per price level), then **band** the result (±one operator-grid step) and let the soak's alert-rate parity pick the final number.

### 2.4 Keep-as-is registry — why so much is untouched

Roughly two-thirds of fields need no arithmetic at all:

- **Z-scored / normalized internals** — change-point params, CUSUM/BOCPD, SVI regime thresholds, absorption `sd_multiplier`.
- **Ratios / percentages** — value-area %, one-sided/sweep ratios, confidence gates, fill %.
- **Counts** — window lengths in buckets, top-N, warm-up counts, alert limits.
- **Durations** — every cooldown, window, debounce, and grace timer. CME microstructure *time* is comparable across products; if a rate problem shows up in soak, fix it at the *trigger* first and the cooldown only as a last resort.
- **Whole-book sentinels** — e.g. `depth_levels`: a top-N-levels count, not a distance.

### 2.5 Conventions

- **Rounding:** derived values round to an operator-friendly grid (1 / 2.5 / 5 × 10ᵏ, or tick / 25-point grids). Always keep the raw derivation in the comment.
- **Regime-drift rule:** re-derive any ratio whose input statistic has moved **>20%** from its as-of value. Record the as-of date on every measured baseline.

---

## 3. Seed → soak → lock lifecycle

Calibration is not a single pass; it is a two-measurement process with a fixed wall-clock gap.

1. **Seed.** Derive interim values from *researched* target stats (public ADV, tick spec, ATR; §4 step 4). Flag each value's confidence **H / M / L**. `L` = a percentile-of-tape value you are guessing because the target CDF is unknown. Ship the draft `mode: observe`, `features.options: false`.
2. **Soak.** Run `mode: observe`. Day-1 bar backfill (vendor history) locks the ADV/session-shape and move-CDF measurements immediately — the remaining wall-clock exists to *validate the running pipeline* (alert-rate parity needs 5 consecutive in-band days) and to cover what has no history: book/depth CDFs, aggressor-inferred tape, and options snapshots (≥2 Fridays for pin behavior — snapshot sources have no backfillable past). **Floor: max(5 in-band days, 2 Fridays); ≥10 trading days is the comfortable default.** It broadcasts nothing; it accumulates the target's own tape into the database.
3. **Lock.** Re-measure the target's stats with the *same SQL that measured the reference* (§4 step 9). Replace every `L`/`M` seed with a measured percentile. Require **alert-rate parity** — each detector's alerts/day within **0.5×–2×** the reference's rate — for 5 consecutive days. Flip the template `status: draft → calibrated`, then go live.

The seed only exists to keep the soak's alert rates sane enough to interpret. The *truth* comes from the lock.

---

## 4. Step-by-step — and the tool each step actually needs

This is the answer to "it's multistep and switches models a lot — can it be automated?" Most steps are **deterministic code or SQL**; the model/human is needed at only three points (★).

| # | Step | Produces | Tool / who | Deterministic? |
|---|---|---|---|---|
| 0 | **Product facts** — author the ProductSpec (tick, contract calendar rule, hours, symbology) | `products/<sym>.py` (~50 lines) | ★ human, once | authoring |
| 1 | **Dump the reference baseline config** | normalized config dict | golden serializer (WP0) | ✅ script |
| 2 | **Measure the reference market stats** | ADV, ATR, price/delta/depth CDFs, alert rates | SQL harness (§4.1) | ✅ SQL |
| 3 | **Classify each config → family** | the family manifest | ★ authored once, then reused for *every* symbol | one-time |
| 4 | **Research the target's market stats** | ADV, price, ATR, options ADV, tick spec (H/M/L tagged) | ★ cheap model / data vendor — *or skip, see §6* | model/human |
| 5 | **Derive** each value (manifest × stats) | seed numbers + provenance | arithmetic | ✅ once manifest exists |
| 6 | **Bespoke dimensions** — killzone remap (§4.2) and options source (§5) | session windows, feed adapter | ★ human/LLM, once per product *family* | judgment |
| 7 | **Emit the draft template** | `<sym>-draft.yaml` with `# [family; anchor; conf]` notes | template render | ✅ script |
| 8 | **Observe soak** | target tape in the DB (day-1 backfill covers the bar-derived families; floor: 5 in-band days / 2 Fridays) | the running system | ⏳ wall-clock |
| 9 | **Lock** — re-measure target stats, replace L/M seeds | calibrated values | SQL harness (§4.1) | ✅ SQL |
| 10 | **Go-live gate** — parity check + sign-off | `status: calibrated`, live profile | ✅ check / ★ human decision | check ✅, decision human |

The "model-switching" is an artifact of doing steps 1–9 *by hand*. Automated, the models leave the hot path: steps 1, 2, 5, 7, 9 are pure code/SQL; the manifest (step 3) is authored *once* for all future symbols; only steps 4, 6, and the step-10 sign-off keep a model or a human in the loop.

### 4.1 The soak harness — six measurements (same SQL for reference and target)

Run identically against the shared DB — reference instrument for the baseline, `instrument LIKE '<ROOT>%'` for the lock. Measurements 1 and 3 (and 4, if vendor bars carry bid/ask volume splits) lock on day 1 from backfilled history; 2, 5, and 6 are live-only:

1. **ADV + session shape** — daily `sum(volume)` and per-ET-hour shares from `minute_bars`. *(feeds ADV-family + killzone refinement.)*
2. **Print CDF** — percentiles of `trades.volume`. **Locks the large-trade threshold := p99.75**; cross-check that prints ≥ threshold carry ~5% of volume.
3. **Move CDFs** — per-horizon \|close−close\| percentiles from `minute_bars`. **Locks price-regime and returns floors** at the reference's percentile anchors.
4. **\|Delta\| CDFs** — `delta_metrics` p95 per timeframe. **Locks the reward delta floors := p95.**
5. **Book stats** — spread and L1-size percentiles from `bbo_quotes`; resting-level CDFs from depth snapshots. **Re-derives the depth walls** (cluster / marker / block sizes) — the least transferable numbers.
6. **Alert-rate parity** — alerts/day per detector from the alert tables; must land within 0.5×–2× the reference.

> **Persistence gotcha:** confirm every input above actually persists for the soak. The reference stack's matrix was audited 2026-07-07 (all categories persist; marker events land in `liquidity_dynamics` — the legacy `liquidity_markers` table was dropped) — but a NEW product must re-verify on day 1 that its rows appear in each table, or measurements silently starve.

#### Canonical query shapes (the lock SQL)

Written for a no-designer execution: the **shapes are normative**; confirm exact column spellings once via `\d <table>` before first run (verified 2026-07-07: `trades`, `bbo_quotes`, and the alert tables use `ts`). `:root` = target root symbol. Windows per §2: distributions = last 30 trading days, daily aggregates = 95d.

```sql
-- 1  ADV + hourly session shape (day-1 backfillable)
SELECT date_trunc('day', ts) d, sum(volume) FROM minute_bars
WHERE instrument LIKE :root||'%' AND ts > now() - interval '95 days' GROUP BY 1 ORDER BY 1;
SELECT extract(hour FROM ts AT TIME ZONE 'America/New_York') h, sum(volume) FROM minute_bars
WHERE instrument LIKE :root||'%' AND ts > now() - interval '30 days' GROUP BY 1 ORDER BY 1;

-- 2  Print CDF → lock threshold_contracts := p99.75; cross-check ~5% volume share
SELECT percentile_cont(ARRAY[0.5,0.9,0.95,0.99,0.9975,0.999]) WITHIN GROUP (ORDER BY volume)
FROM trades WHERE instrument LIKE :root||'%' AND ts > now() - interval '30 days';
SELECT sum(volume) FILTER (WHERE volume >= :thr)::float / sum(volume)
FROM trades WHERE instrument LIKE :root||'%' AND ts > now() - interval '30 days';

-- 3  Move CDFs per horizon (repeat per :mins ∈ 30,60,240,480,720,1440) → price_regime + returns floors
WITH m AS (SELECT abs(close - lag(close, :mins) OVER (ORDER BY ts)) mv FROM minute_bars
           WHERE instrument LIKE :root||'%' AND ts > now() - interval '60 days')
SELECT percentile_cont(ARRAY[0.5,0.75,0.9,0.95,0.99]) WITHIN GROUP (ORDER BY mv) FROM m WHERE mv IS NOT NULL;

-- 4  |net delta| p95 per timeframe → lock reward delta floors
SELECT timeframe, percentile_cont(0.95) WITHIN GROUP (ORDER BY abs(delta))
FROM delta_metrics WHERE instrument LIKE :root||'%' AND ts > now() - interval '30 days' GROUP BY timeframe;

-- 5  Book stats → spread + L1-size CDFs (re-derive the depth trio from these + depth snapshots)
--    Corrected 2026-08-20 after running it: the columns are bid/ask, NOT bid_price/ask_price, and
--    `bid > 0 AND ask > 0` is load-bearing rather than defensive - see the two notes below.
SELECT avg(ask - bid) FROM bbo_quotes
WHERE instrument LIKE :root||'%' AND bid > 0 AND ask > 0 AND ts > now() - interval '30 days';
SELECT percentile_cont(ARRAY[0.5,0.75,0.9,0.99]) WITHIN GROUP (ORDER BY bid_size)
FROM bbo_quotes WHERE instrument LIKE :root||'%' AND ts > now() - interval '30 days';  -- repeat for ask_size

-- 6  Alert-rate parity (repeat per table: absorption_events, large_trade_alerts,
--    program_detections, svi_alerts, sweep_events) → alerts/day vs reference band 0.5×–2×
SELECT count(*)::float / greatest(count(DISTINCT date_trunc('day', ts)), 1) FROM absorption_events
WHERE instrument LIKE :root||'%' AND ts > now() - interval '30 days';
```

**Two things measurement 5 will get wrong, both found by running it on 2026-08-20.**

**The spread query needs `bid > 0 AND ask > 0`, and without it the mean is not merely noisy, it is meaningless.** `bbo_quotes` carries a small number of one-sided quotes where a side is zero rather than null, so `ask - bid` evaluates to plus or minus the whole price. Measured over six regular sessions on the three reference products: 96 such rows on the S&P out of 11.83M, 38 on the Nasdaq out of 19.28M, 9 on gold out of 2.57M, and each one contributes about 31,000 ticks of the wrong sign. They are roughly one row in 100,000, which is why they never show up as an obviously broken answer, and they are exactly what a bare `avg()` cannot survive. Crossed and locked books are a different question and there were none: `bid > 0 AND ask > 0 AND ask <= bid` returned zero on all three.

**Read the spread in ticks, not in price, and quote the contract you read it on.** A cross-product spread comparison in price units is not a comparison. And a spread figure carried forward across a roll is a figure about two different contracts: gold measured 4.16 ticks on `GCQ6` while it was front month and 3.26 ticks on `GCZ6` after, so the same product answered two different questions six weeks apart. This is the same trap as pooling bar history across a roll, one layer down.

### 4.2 Killzones are a remap, not a rescale

Killzone windows encode *where the product's liquidity concentrates* — for GC, gold-specific events (Shanghai fix, London metals windows). A new product concentrates around its *own* session structure. This is the one numeric section you **cannot** derive by proportion; it is a semantic re-mapping done by hand (once per product family), then refined from the soak's measured hourly volume shape. A mis-placed window costs broadcast *timeliness*, not correctness, so it is safe to seed by reasoning and tune in soak.

---

## 5. The options dimension — variable **source**, identical **calculation**

Options are the most variable part of onboarding, but the variability is entirely in the *source*, never in the config math.

**The source is bespoke (this is what changes per symbol):**

- *Which options market carries the gamma complex for your underlying?* For equity-index futures it is the listed **index options** (CBOE SPX for ES, NDX for NQ, RUT for RTY). For a physical-commodity future it may be the **options on the future itself** (if liquid enough) or a **liquid ETF proxy**. If your first-choice chain is thin, fall back to a more liquid proxy — the ES/NQ work does exactly this (NDX → QQQ escape hatch).
- *That choice drives a per-symbol feed adapter* (a `BaseOptionsFeed` implementation — never modify the interface) and, if the options underlying ≠ the futures underlying (index vs future), a **basis translation** into the future's price frame, with a mandatory basis audit before any live read leans on the walls. The CBOE/gflows path built for ES/NQ (implementation plan WP7b/WP7c) is the reference implementation to copy.

**The calculation is *not* bespoke — it is the same recipe as §2:**

Once a chain is in hand, every options *config* value is derived by the same six families against **options-market statistics**:

- `strike_band` → **price-fraction** (± % of forward; e.g. put walls sit 2–4% below spot → band ≈ ±4%).
- `options_adv_seed_per_strike`, block/premium thresholds → **ADV-fraction** of the options ADV.
- `max_days_to_expiry`, poll cadence, `is_weekly` rule → **keep-as-is** structural choices (0DTE structure at 30-min staleness is useless → cadence tightens, but by mechanism, not by rescale).
- UOA severity floors → **percentile-of-tape** on options volume, soak-locked exactly like the futures thresholds.

So: **pick the source and adapter by hand; derive the numbers by the standard procedure.** Do not let the novelty of the data source tempt you into hand-guessing the parameters — they calibrate like everything else.

---

## 6. What automates, and what does not

The method is a pure function, which is why most of it compiles. The honest split:

**① Deterministic core (~70–80% of fields).** ADV-/ATR-/price-fraction, RTH-rate, and the whole keep-as-is registry. Given two stat bundles and the family manifest, these are arithmetic — no model. (Evidence the method is already "compiler-shaped": the `# [family; anchor; conf]` provenance comments this guide requires in the draft YAML are exactly what such a tool would *emit*.)

**② Soak-locked percentiles.** The percentile-of-tape / depth values. Their *lock* is fully automatable — it is the §4.1 SQL — but gated on the soak floor (5 in-band days / 2 Fridays), not on compute; the bar-derived families escape even that via day-1 vendor-history backfill.

**③ Irreducible judgment (all one-time per product *family*).** Options source selection (§5), the killzone remap (§4.2), authoring the family manifest, and the go-live sign-off. The alert-rate parity *check* automates; the decision to broadcast does not.

### The "calibration compiler" (the automation path, if onboarding becomes a program)

A small tool would take three inputs — `baseline.json` (WP0's serializer output + measured reference stats), `manifest.yaml` (§2 families as a machine-readable map, authored **once**), and `target_stats.json` (same schema as the reference bundle) — and emit `<sym>-draft.yaml` with provenance. Run it **twice**: with *researched* stats (seed) and later with *soak-measured* stats (lock); the diff is the calibration delta. Its end state is **soak-first calibration** — skip the research entirely, boot observe-mode with reference placeholders, and let the target's own tape lock every percentile via SQL, leaving only source-selection, killzones, and sign-off for a human.

**Do not build it speculatively.** It sits downstream of the (currently unbuilt) refactor, and for the two symbols already done by hand the ROI is marginal. Build it when the *third or fourth* symbol is queued — at a program of symbols it pays for itself; for a one-off it does not.

---

## 7. Onboarding checklist

```
[ ]  0. Author products/<sym>.py — tick, tick_value, multiplier, calendar RULE, hours, symbology, reference_price.
[ ]  1. Confirm the reference (GC) baseline dump + measured stats are current (regime-drift rule: re-derive if any input moved >20%).
[ ]  2. Research target stats — ADV, price, ATR(14), tick spec, options ADV — tag each H/M/L.
[ ]  3. Classify every config by the §2.2 decision list (reuse the manifest if it exists).
[ ]  4. Derive seeds: ratio × target-stat; band the L-flagged percentile fields; round to grid, keep raw derivation in the comment.
[ ]  5. Remap killzones to the product's session structure (§4.2).
[ ]  6. Options: pick source + proxy, wire the feed adapter (+ basis translation if index≠future), then derive params by §5.
[ ]  7. Emit config/templates/<sym>-draft.yaml (mode-ready) + config/profiles/<sym>-draft.yaml (mode: observe, options off until adapter is proven).
[ ]  8. Synthetic smoke: FEED_MODE=synthetic BOOKSMART_PROFILE=config/profiles/<sym>-draft.yaml python -m booksmart.
[ ]  9. Bridge env only (no code): append the new root to the shared bridge's RITHMIC_INSTRUMENTS / RITHMIC_FRONT_MONTH_TRACK lists (additive — one bridge, one login).
[ ] 10. Shared-spine registration (implementation plan A.5): add the product service to the ONE compose stack (image + BOOKSMART_PROFILE + own bot token + resource limits); rows land instrument-keyed in the shared booksmart DB — no new DB, ports, or data root; create the product's briefs/signals topics (+ news-role and cross-context decisions per profile).
[ ] 11. Soak ≥10 trading days (mode: observe).
[ ] 12. Lock: run the §4.1 harness on the target DB; replace every L/M seed; require alert-rate parity 5 consecutive days.
[ ] 13. status: draft → calibrated; flip profile to live; per-chat rate limiter confirmed (implementation plan WP7).
```

---

## 8. References

- **Worked examples:** `docs/es-calibration-plan.md`, `docs/nq-calibration-plan.md` — two complete calibrations; imitate their §4 master tables and §9 annotated YAML.
- **Measured reference baseline:** the GC anchor stats (memory: `calibration-methodology.md`) — front-month ADV ≈ 115k, ATR(14) ≈ $120 (2.9%), print p99.75 = 20 (= large-trade threshold), \|net delta\| p95 = reward floors, alert-rate parity targets. Production DB on this machine at `D:/booksmart-data/pgdata`.
- **Refactor + deployment machinery:** `docs/symbol-agnostic-implementation-plan.md` (WP0 serializer, WP2 loader, WP8 seeding, §A.5 isolation), `docs/product-config-model-design.md` (the config triad).
- **Prompt surface:** `docs/prompt-pack.md` — persona/skill text is calibrated separately (verbatim), with a numeric-sync obligation to the template values.
- **Options source reference:** gflows (github.com/aaguiar10/gflows, MIT) — the CBOE index-options adapter, basis translation, and dealer-flow kernels the ES/NQ options path is ported from.

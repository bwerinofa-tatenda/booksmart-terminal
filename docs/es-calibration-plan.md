# BookSmart ES Edition — Calibration Plan (E-mini S&P 500)

**Status:** DRAFT — seed values for the observe soak; distribution-dependent values lock only after soak measurement.
**Date:** 2026-07-06 (all market stats as-of Jul 3–6, 2026)
**Companions:** `docs/symbol-agnostic-implementation-plan.md` (this doc feeds WP8's `es-draft.yaml`), `docs/product-config-model-design.md`
**Note:** `docs/*` is gitignored — add `!docs/es-calibration-plan.md` to the WP9 whitelist.

---

## 1. Method

Every GC tunable was set by observation against production GC behavior, so the GC value is ground truth *relative to a GC market statistic*. Calibration = express each config as a **normalized quantity** against the right statistic, then re-derive it from the same statistic on ES:

```
config ÷ GC-stat = normalized quantity  →  normalized quantity × ES-stat = ES config
```

The GC side is **measured, not estimated** — computed 2026-07-06 from the production TimescaleDB (`trades`, `bbo_quotes`, `minute_bars`, `delta_metrics`, alert tables; windows: last 30 trading days for distributions, 95d for daily aggregates). The ES side is web-researched (confidence-tagged) until the observe soak re-measures it with the exact same SQL (§8).

### Normalization families

| Family | Statistic | Applies to |
|---|---|---|
| **ADV-fraction** | avg daily volume (feed-observed, front month) | volume-clock buckets, session-cumulative volume gates |
| **RTH-rate** | per-minute volume during regular hours | burst-window gates (N contracts within seconds/minutes) |
| **ATR-fraction** | ATR(14) / per-horizon \|move\| distribution | movement thresholds, level-reach distances |
| **Price-fraction** | % of price | structural bin widths (price buckets) |
| **Percentile-of-tape** | measured CDF (prints, delta, depth) | large-trade threshold, delta floors, depth thresholds |
| **Keep-as-is** | — | z-scores, ratios, percentages, counts, durations |

Where two families disagree (they do on ES — ATR% is half of GC's), the choice per config is documented in §4 with both candidates shown.

### GC measured baseline (denominators)

| GC statistic | Value | Source |
|---|---|---|
| Front-month price (Jul 3 close) | **4,187.3** | DB `minute_bars` ≡ Investing.com settle |
| Feed-observed ADV (Apr–Jun, stable) | **~115,000** (Apr 121k / May 110k / Jun 118k) | DB `trades`/`minute_bars` |
| Official front-month ADV | ~140,000 | Investing.com, ~21 sessions |
| ATR(14) / avg daily range (30d) | **$120 / $117** (2.9% of price) | Barchart / DB |
| Print size p50/p90/p95/p99/**p99.75**/p99.9 | 1 / 3 / 5 / 10 / **20** / 30 (avg 1.63) | DB `trades`, 844k prints |
| Volume share of prints ≥20 | **5.3%** | DB `trades` |
| Top-of-book depth p50/p75/p90/p99 | 1 / 2 / 3 / 5 (avg 1.8/side) | DB `bbo_quotes`, 5.15M quotes |
| Avg spread | **5.2 ticks ($0.52)** | DB `bbo_quotes` |
| Per-minute volume avg/p50/p90 | 91 / 55 / 193 | DB `minute_bars` |
| Per-5-min volume avg/p50/p90 | 451 / 299 / 931 | DB `minute_bars` |
| RTH (09:30–16:00 ET) volume share | **46%** | DB hourly shape |
| \|net delta\| p95 per tf | 5m 221 · 10m 344 · 15m 431 · 30m 619 · 1h 866 · 4h 1554 · 8h 1839 | DB `delta_metrics` |
| Alert rates/day (parity targets) | absorption **20** · large trades **25** · svi **10** · sweeps **20** | DB alert tables, 30d |

**Regime-drift rule:** re-derive any ratio whose input has moved >20% from the as-of values above. The GC `trades` table only spans Jun 12–30 (raw-print persistence is recent) — re-run §8's GC baseline after another month of uptime to firm the percentiles.

### Seed → soak → lock lifecycle

1. **Seed** (this doc): every value below, flagged with confidence H/M/L.
2. **Soak**: run `mode: observe` — day-1 bar backfill locks the bar-derived measurements immediately; floor = max(5 in-band days, 2 Fridays), ≥10 trading days is the comfortable default (§8 note). Measure ES-side stats with §8 SQL.
3. **Lock**: replace L/M seeds with measured-percentile values; template `status: draft → calibrated`; alert rates must land in parity bands (§8).

Rounding convention: derived values round to operator-friendly numbers (1/2.5/5×10ᵏ grid, or tick/25-point grids); raw derivation shown alongside.

---

## 2. Product facts — GC → ES

| Fact | GC | ES | Notes |
|---|---|---|---|
| Root / exchange | GC / COMEX | **ES / CME** | |
| Tick size / value | 0.10 / $10 | **0.25 / $12.50** | CME spec (H) |
| Contract multiplier | 100 oz | **$50/pt** | notional = 50 × index |
| Price (Jul 3) | 4,187.3 | **~7,557** | ESU26 (H) |
| Notional/contract | $418.7k | **$377.9k** | nearly equal — notional-parity ≈ contract-parity |
| Ticks per 1% of price | 419 | **302** | ES tick is 1.39× coarser (price-relative) |
| ATR(14) | $120 = 2.87% | **100.3 pts = 1.33%** | ES vol% ≈ half of GC → ATR- and price-fraction diverge ~2.2× |
| **ATR ratio (native units)** | 1× | **0.836×** | ES movement thresholds in points are *smaller* than GC's in dollars |
| ADV front-month | ~140k | **~1.19M** | Barchart 20d (M) → **ratio 8.5×** |
| Feed-observed ADV (predicted) | 115k measured | **~975k** | 115k × 8.5 |
| RTH share | 46% | ~60–70% (L) | → **RTH-rate ratio ≈ 12×** |
| Avg print size | 1.63 | **unknown** (public gap) | soak day-1 measurement |
| Top-of-book/side | 1.8 avg | **~2,500** (M, CME liquidity-tool example) | 3 orders of magnitude — depth family scales hard |
| Spread | 5.2 ticks | **~1 tick** | fat touch, penny-true book |
| Sessions | 18:00–17:00 ET | same + **16:15–16:30 halt** | `extra_breaks=(("16:15","16:30"),)` |
| Contract months | G J M Q V Z (even) | **H M U Z**, expiry 3rd Friday | FND := expiry (cash-settled) |
| Options | OG + weeklies (live, Rithmic) | **LIVE via CBOE SPX chain** (§7) | SPX ADV ~3.9–5.4M, ~60% 0DTE — first-class dimension (decision 9) |

**ProductSpec values (WP8 `products/es.py`):** `tick_size=0.25, tick_value=12.50, contract_multiplier=50, price_decimals=2, unit_label="index points", reference_price=7550.0` (refresh at soak start), quarterly third-Friday calendar (2026: Sep 18, Dec 18), CME equity hours with the 16:15 to 16:30 halt. *Also flagged: GC's own `reference_price=3400` is 23% stale, so refresh to ~4185 in WP8 (synthetic mode + options spot fallback only).*

✅ **BOTH REFRESHES ARE NOW DONE, and the second one is the interesting one. D317, 2026-08-20, at soak start as this section booked it.** WP8 took GC to 4185.0. That value then went stale again, by 8.7% against a measured GCZ6 4584.40, and the parenthetical above understates what that costs: the synthetic base is indeed low stakes, but `_build_snapshot` (`nats_options_feed.py:1706`) **ships** the fallback spot labelled `"fallback"` rather than withholding it, so a dark chain prices every options analytic off it. The strike band is *not* exposed, because the retry loop refuses to seed a band from a fallback on purpose (`:1255-1258`). Measured from `public.minute_bars` at 19:23Z, `source='live'`: **ESU6 7674.00, GCZ6 4584.40, NQU6 29294.25**, so the three anchors are now **ES 7675.0, GC 4585.0, NQ 29300.0**. NQ moves **down** 2.2%, so this is not a drift-with-the-market sweep.

## 3. ES market stats used (with confidence)

| Stat | Value | Conf | Source |
|---|---|---|---|
| Price | ~7,557 | H | Yahoo/Investing, Jul 3 |
| ADV (E-mini only) | 1.19M (20d Barchart); CME Q1'26 said 2.2M incl. spreads | M | scope divergence noted — use 1.19M (print-volume, feed-comparable) |
| ATR(14) | 100.34 pts (1.33%) | H | Barchart |
| Touch depth | ~5,000 combined (~2,500/side) | M | CME liquidity article (illustrative) |
| Avg print size | not public | — | **gap → soak** |
| RTH share | 60–70% | L | non-primary |
| Options ADV | 1.3M | H | CME Jul 2 release |

---

## 4. Master calibration — per indicator

Legend: **family** → rule used; **conf** H/M/L; *soak* → what measurement locks it. GC values are the production values (template `gc-default.yaml` ≡ code).

### 4.1 SVI

| Field | GC | Family | Derivation | **ES seed** | Conf |
|---|---|---|---|---|---|
| bucket_volume | 500 | ADV-fraction | 500/115k = **0.43% of ADV** → 0.0043 × 975k = 4,240 | **4000** | M |
| short_window / long_window | 10 / 50 | keep | bucket counts — volume clock is self-normalizing | 10 / 50 | H |
| warm_up_buckets / directional_min_buckets | 20 / 5 | keep | counts | 20 / 5 | H |
| divergence_min_price_move | 0.10 (=1 tick) | tick-parity | minimum counter-move = 1 tick | **0.25** | H |
| regime/pressure/snr/chop thresholds | (defaults) | keep | normalized internals (calibrated near p95 on normalized series) | defaults | M |
| cooldown_seconds | 120 | keep | time | 120 | H |

*Equivalent-time check:* GC bucket ≈ 6.3 min of average tape; ES 4,000/975k ≈ 5.9 min — parity holds. Your dead `for_es()` preset said 5,000 (0.51% of ADV) — same order; 4,000 follows the measured GC ratio. *Soak:* bucket-close rate ≈ GC's (~230/day); svi_alerts/day in 5–20 band.

### 4.2 Absorption

| Field | GC | Family | Derivation | **ES seed** | Conf |
|---|---|---|---|---|---|
| trigger_volume | 50 | RTH-rate ⊕ level-coarseness | rate ×12 → 600; ADV ×8.5 → 425; ES levels 1.39× coarser (price-relative) concentrates more volume/level | **500** (band 250–750) | L→soak |
| confirmation_window_ms / cooldown_ms / accumulation_max_age_ms | 45000 / 30000 / 45000 | keep | time | unchanged | H |
| break_band_ticks | 5 (=$0.50 = 0.42% ATR) | ATR-fraction | 0.0042 × 100.3 = 0.42 pts = 1.7 ticks; floor for 1-tick-book noise | **3** | M |
| hold_band_ticks | 3 (=$0.30 = 0.25% ATR) | ATR-fraction | 0.25 pts = 1 tick; keep < break | **2** | M |
| min_one_sided_ratio / sweep_ratio_threshold | 0.60 / 0.70 | keep | ratios | unchanged | H |
| sd_multiplier / volume_history_warm | 2.0 / 60 | keep | z-score / count | unchanged | H |
| sweep_min_volume | 100 | RTH-rate | ×12 → 1,200; level-coarseness tempers; dead preset 250 (stale-low) | **750** (band 500–1250) | L→soak |
| measurement_windows_minutes | (5,10,15) | keep | time | unchanged | H |

*Why not touch-depth scaling:* trigger counts **traded-through** volume at one level, not resting size — depth ratio (1,400×) is the wrong stat; tape-rate is right. GC absorption events average 59 contracts (p50 51 — events fire just above trigger), so expect ES events ≈ 550–650 avg. *Soak:* absorption_events/day in **10–40** band (GC=20); sweep_events/day 10–40 (GC=20).

### 4.3 — (removed)

The buy/sell "programs" detector was retired from the project — no calibration, no soak parity target.

### 4.4 Concentration (3 construction sites keep per-site arg overrides)

| Field | GC | Family | Derivation | **ES seed** | Conf |
|---|---|---|---|---|---|
| price_tolerance_ticks | 2 (=$0.20 = 0.0048% price) | price-fraction ∧ tick-parity | 0.000048 × 7557 = 0.36 pts = 1.45 ticks — both families agree ≈2 | **2** | M |
| min_window_volume | 50 (≈11–17% of avg 5-min volume) | RTH-rate | ×8.5–12 → 425–600 | **400** (band 250–600) | L→soak |
| burst_timeout_seconds / window_seconds | 5.0 / 300.0 | keep | time | unchanged | H |
| price_anchor / close_on_opposite | "first" / true | keep | semantics | unchanged | H |

### 4.5 Large trades

| Field | GC | Family | Derivation | **ES seed** | Conf |
|---|---|---|---|---|---|
| threshold_contracts | 20 | **percentile-of-tape** | GC 20 = **p99.75 of prints, 5.3% of volume**. ES print CDF unknown (public gap). Notional-parity says 22; deep-book tape lore says 100–200 | **100** (band 50–150) | **L→soak day 1** |
| recent_alert_limit | 10 | keep | UI count | 10 | H |
| followthrough_1m_threshold | 100 (≈1.1× avg 1-min vol ≈ p99 \|delta\|₁ₘ) | RTH-rate | ES avg 1-min ≈ 707 × 1.1 | **800** | M |
| followthrough_5m_threshold | 500 (≈1.1× avg 5-min vol) | RTH-rate | ES avg 5-min ≈ 3,533 × 1.1 | ~~**4000**~~ → **1500** | M |

🔴 **CORRECTED 2026-08-31 (D475): the ES 5 m seed of 4000 is superseded by 1500, and the derivation in the row above is the root cause rather than an incidental detail.** It reads `1.1x avg 5-min VOLUME`, but the 5 m stage gates signed NET volume, in which opposing flow cancels. Net grows sub-linearly in window length (ES measured 1.17x from 60 s to 300 s), so a bar scaled off total volume is scaled off the wrong quantity, and 4000 came out at exactly 5x the 1 m bar. That made the stage unreachable rather than selective: it fired **once in ten days** against the 1 m stage's 67. GC and NQ had the same defect and were corrected by D130 and D132; ES was held back because its stored ticks were believed too holed to draw a replacement from, a premise refuted in D475 by a recall floor of 1.0083 across all 68 ground-truth windows and measured daily coverage of 84.9 to 99.0 per cent. **1500 is anchored on the 1m:5m FIRE RATIO (0.68, inside GC and NQ's 0.58 to 0.70), not on average volume.** Shipped in `fef9060c`.
| followthrough windows | 60 / 300 s | keep | time | unchanged | H |

*Lock rule (the user-stated method, exactly):* ~~threshold := ES print-size **p99.75**, cross-checked so prints ≥ threshold carry ~5% of volume and alerts/day land in **12–50** (GC=25, avg alert 39 = 2× threshold — expect ES avg alert ≈ 200).~~

**MEASURED WRONG — D162 / #143.** The p99.75 rule was never the rule that produced any shipped value. Measured over 10 days, print-size p99.75 is **ES 10 / GC 10 / NQ 6**; the shipped 100 / 20 / 15 are **notional-parity** values (GC 20 = $8.10M, NQ 15 = $8.24M) wearing a percentile label. ES was the one product derived from neither: 100 = **$36.86M**, 4.5× the other two, which is why it emitted **0.81 large trades/h against NQ's 8.42**. The cross-check compounded it rather than catching it — "alerts/day 12–50" was satisfied on paper by an ES value that produced ~19/day of a **different, rarer** event. ES is now **25** (= $9.21M, 1.12× NQ). The live rule is notional parity to GC, and `tests/test_es_nq_products.py::test_es_print_threshold_shares_nqs_notional_parity_family` pins the family so a re-derivation off the percentile label fails loudly.

### 4.6 Liquidity heatmap

| Field | GC | Family | Derivation | **ES seed** | Conf |
|---|---|---|---|---|---|
| depth_levels | 3000 | keep | top-N *book levels per side* — 3000 = whole-book sentinel, not a tick distance | **3000** | H |
| cluster_ticks | 20 (=$2 = 0.048% price) | **price-fraction** (your bucket rule) | 0.00048 × 7557 = 3.6 pts = 14.5 ticks (ATR-alt: 6.7) | **16** (=4.0 pts) | M |
| min_cluster_persistence_pct | 0.10 | keep | ratio | 0.10 | H |
| min_cluster_volume | 5 (≈ p99 of GC L1 = 2.8× avg touch) | depth-percentile | ~~ES touch ~2,500 → GC-ratio absurd if linear; walls ≈ 0.2 to 0.5× touch~~ — **estimate wrong by ~140×, D162**: measured RTH L1 touch is **ES 17.86** (p50 17, p90 31, p99 52) vs GC 1.96 and NQ 1.86, so the GC ratio is not absurd at all and was the right method. GC's 5 = 2.55× its RTH touch; the same multiple gives **ES ~45.6**. The ~2,500 guess is the whole reason 500 was picked (500 ≈ 0.2× 2,500, satisfying the wall rule against a touch that does not exist) | ~~**500** = 11.0× parity → **~45 PROPOSED, not applied**~~ → **45 SHIPPED, D168** (`config/templates/es-draft.yaml:55`) | **ruled and shipped; the touch-parity leg has since doubled and the per-level leg has not, and 45 survives that; see the third note below** |
| marker_threshold | 10 (≈5.5× avg touch pull/stack delta) | ~~depth-percentile~~ → **depth-ratio** (re-assigned, D149) | ~~ES pulls/stacks run 100s–1000s~~ — **measured wrong**: the #121 census found 406/406 ES accumulators suppressed, whole-window gross impact 239–951 against the threshold | ~~500~~ → **90** (NQ's 30 × the measured ~3× per-level impact; band floor of 250 was itself the error) | **census-refuted 500; 90 RULED, not measured — D149** |
| block_min_size | 20 (≈11× avg touch) | depth-percentile | resting single-level wall | **2000** | **L→soak** |
| top_n_per_side / hilo_* / frame/buffer | 8 / gold values / 100ms/60m | keep | counts/time | unchanged | H |
| naked_near_max_ticks | 200 (=$20 = 0.167 ATR) | ATR-fraction (reach) | 0.167 × 100.3 = 16.8 pts = 67 ticks | **70** (=17.5 pts) | M |
| near_max_ticks / medium_max_ticks | 100 / 300 (=0.083 / 0.25 ATR) | ATR-fraction | 8.3 / 25 pts | **32 / 100** | M |
| distance_clip_dollars | 200.0 (=1.67 ATR) | ATR-fraction | 1.67 × 100.3 ≈ 168 pts | **175.0** | M |
| verified_band_dollars | 50.0 (=0.42 ATR) | ATR-fraction | 42 pts | **40.0** | M |
| approach_ticks | 15 (=0.0125 ATR) | ATR-fraction | 1.25 pts | **5** | M |
| acceptance_min_volume | 150 | RTH-rate | ×8.5 ≈ 1,275 | **1250** | L→soak |
| acceptance_max_beyond_ticks | 30 (=0.025 ATR) | ATR-fraction | 2.5 pts | **10** | M |
| s1_flip_min_volume | 20 | RTH-rate | ×8.5 | **150** | L→soak |
| tier_min_t1_distance_ticks | 30 (=0.025 ATR) | ATR-fraction | 2.5 pts | **10** | M |
| tier_front_run_ticks / strong | 2 / 3 | microstructure | ES queue-jump granularity = 1 tick | **1 / 2** | M |
| regime_range_max_shift / breakout / trend | 2.0 / 5.0 / 3.0 | **verify units first** (open question §11) | if $/points: ×0.836 | **1.75 / 4.0 / 2.5** (provisional) | L |
| all state-machine timers (acceptance_window_s, wake debounce, test_decay, phantom, grace) | gold values | keep | time/counts | unchanged | H |

*Depth-family warning:* the three L-flagged size thresholds (cluster/marker/block) are the least transferable numbers in this doc — GC's book (1.8 at touch, $0.52 spread) and ES's (~~~2,500~~ **17.9** at touch, 1-tick spread) are different regimes, ~~and the public ES depth figure is order-of-magnitude~~. Expect to re-tune from soak book data (§8 harness measures resting-size CDFs from `bbo_quotes`/~~`mbp_snapshots`~~). Marker events persist to **`liquidity_dynamics`** (the legacy empty `liquidity_markers` table was dropped by the data sprint, 0017/AG-3) — measure marker parity from `liquidity_dynamics` rows.

**Two corrections to the sentence above — D162 / #143 / #145.** Both matter because every remaining L-flagged depth value is still waiting on this measurement.

1. **The ES touch figure was a guess, and it was wrong by ~140×.** Measured from `bbo_quotes` over the last 7 weekdays, full population (n = 20.0M ES RTH values), both sides pooled — **RTH** L1 touch mean / p50 / p90 / p99:

   | | mean | p50 | p90 | p99 | overnight mean |
   |---|---|---|---|---|---|
   | **ES** | **17.86** | 17 | 31 | 52 | 9.36 |
   | GC | 1.96 | 1 | 3 | 7 | 1.85 |
   | NQ | 1.86 | 2 | 3 | 5 | 1.61 |

   So the "order-of-magnitude public figure" caveat was the wrong worry — the number was not imprecise, it was invented, and the GC-ratio method this row talked itself out of was correct all along. Consequences: GC's `min_cluster_volume` 5 = **2.55×** its RTH touch, and that multiple gives **ES ~45.6** (shipped 500 = **11.0× parity**) and **NQ ~4.7** (shipped 15 = **3.2× parity**) — so NQ is loose too, by less, and any ES ruling has to say what happens to NQ. Cross-check on the multiple: at those values each product's threshold lands near its own RTH p99 (GC 5 = 0.71× p99, ES 45.6 = 0.88×, NQ 4.7 = 0.94×), which is the same shape across all three and is independent of the GC ratio that produced them. An earlier 2-weekday 2% Bernoulli sample agreed within 6% on every product (ES 16.85, GC 1.95, NQ 1.77), so this is not a window artefact.

2. **Measure RTH, not "recent".** ES touch is the most session-sensitive of the three: RTH 17.86 vs **9.36** outside it, a clean 1.9×, where GC (1.96/1.85) and NQ (1.86/1.61) barely move. An unqualified "newest N hours" window lands overnight — the first run of this measurement drew **22:34Z–04:34Z**, entirely outside RTH, and that is what suggested ES ~22 rather than ~45 for this row. The control is cheap and it changed the answer by 2×; run it.
3. **`mbp_snapshots` is not a source.** MBP recording is off (`RECORDER_MBP_ENABLED=false` — #138/D148), so that table carries nothing to measure from. `bbo_quotes` is the only live depth source, and it is L1 only. That is why `block_min_size` (a *resting single-level wall*, which L1 cannot observe) is the one depth value that **cannot** be derived from the data we hold today — it needs either the recorder switched on for a window or an in-process observable (#121/D156 method), and it is the reason the block leg is scoped separately from the cluster leg.

🔴 **D168's two-measurement convergence HAS COME APART, and the shipped 45 survives it because the leg that moved is not the leg the guard pins. Measured 2026-08-20, D315, from §8 measurement 5's L1 half.** D168 applied ES `min_cluster_volume` 500 → 45 on two methods that share no input and agreed to 1%: **NQ 15 × the ES/NQ median per-level ratio 3.012** (D149) = 45.2, and **GC 5 × the ES/GC RTH L1-touch factor 9.112** (D162) = 45.6. Re-measured over six clean RTH sessions, 2026-08-11 to 08-18, front month throughout:

| Leg | D168's input | Re-measured | Value it now implies |
|---|---:|---:|---:|
| ES/NQ median per-level (`liquidity_dynamics.volume_before`) | 3.012 | **3.06** | **45.9** |
| ES/GC RTH L1 touch (`bbo_quotes`) | 9.112 | **17.28** | **86.4** |

**So one leg has not moved and the other has nearly doubled**, because ES's RTH L1 touch went 19.64 → 38.20 on the same query while GC's went 1.96 → 2.21. The market-dynamics ledger records the move itself at 1.16 and rules out contract maturation as its cause at 1.18. ✅ **45 is not touched, and that is a decision rather than an omission.** The stable leg still lands on 45.9, `tests/test_es_nq_products.py::test_es_min_cluster_volume_shares_nqs_depth_ladder` pins **that** leg (the ES/NQ ratio, anchor 3.0, ceiling 4.5) precisely because D149 measured that GC cannot anchor a depth field here, and moving ES to 86 would put the ratio at 5.73 and redden a guard a ruled decision installed on purpose. ⚠️ **The lesson is about the method rather than the value: a lock taken on the touch-parity leg today would be a lock to a quantity that moved 95% in six weeks.** Two independent methods agreeing is strong evidence at the moment they agree; it says nothing about which of them is stationary, and this pair has now shown that one of them is not. Prefer the leg with the flatter series when they disagree, and say which one you used.

### 4.7 Volume profile — all keep (scale-free)

`value_area_pct 0.70, max_hvns 9, hvn_prominence_pct 0.25, lvn_max_pct 0.40, naked_poc_lookback_sessions 10, developing_*` — percentages/counts/time; profile bins ride on tick_size from the spec. **H**.

### 4.8 Price regime (dollars → points; thresholds are net displacement per window)

Measured GC anchors (60d): 5m p97.7/p99.7 · 10m p93.8/p99.2 · 15m p89.9/p98.4 · 30m p95.5/p98.7 · 1h p89.7/p95.7 · 4h p78.6/p91.2 · 8h p61.6/p86.3 · 12h p63.4/p87.2 · 24h p63.0/p85.5. Scale = native ATR ratio **0.836×**, ~~then soak re-anchors to the same percentiles~~.

🔴 **This table is a RECORD, not the lock rule, and has not been the lock rule since D118. Marked 2026-08-20, D289.** D118 replaced these empirical GC anchors with a smooth tapered schedule (drift p85@5m → p63@24h, trend p96@5m → p86.5@24h, log2-interpolated), precisely because a per-rung empirical anchor makes the rungs non-comparable; D140 then confirmed the p85 short end. The two agree at 24h and diverge to p97.7 against p85 at 5m. Read this table as what GC's distribution looked like before it was regularized, and lock §8 measurement 3 against D118.

Seeding rule: drift rows kept; trend = own drift × GC gap ratio (1.5× 30m–4h, 55/30 at 8h, 1.75× 12h/24h); ≤15m drift = half the 30m drift, trend = 2×.

| Horizon | GC drift/trend ($) | **ES seed (pts)** |
|---|---|---|
| 5m | 10 / 20 | **7.5 / 15** |
| 10m | 10 / 20 | **7.5 / 15** |
| 15m | 10 / 20 | **7.5 / 15** |
| 30m | 20 / 30 | **15 / 22.5** |
| 1h | 20 / 30 | **15 / 22.5** |
| 4h | 30 / 45 | **25 / 37.5** |
| 8h | 30 / 55 | **25 / 45** |
| 12h | 40 / 70 | **35 / 60** |
| 24h | 60 / 105 | **50 / 87.5** |

### 4.9 Reward floors (LLM gating — soak-review before any live briefs)

**Delta floors = p95 of |net delta| per timeframe** (GC's floors sit at p93–p96 across all seven horizons — one clean rule). Interim seed = ×8.5 ADV ratio; lock = measured ES p95 from `delta_metrics`.

| tf | GC delta (≈pctile) | **ES seed** | GC returns $ (≈pctile) | **ES seed pts** |
|---|---|---|---|---|
| 5m | 200 (p94) | **1750** | 5.0 (p84) | **4.0** |
| 10m | 400 (p96) | **3500** | 10.0 (p92) | **8.0** |
| 15m | 500 (p96) | **4250** | 12.5 (p93) | **10.0** |
| 30m | 600 (p95) | **5000** | 15.0 (p89) | **12.5** |
| 1h | 800 (p94) | **7000** | 20.0 (p87) | **17.5** |
| 4h | 1600 (p95) | **13500** | 40.0 (p83) | **35.0** |
| 8h | 1600 (p93) | **13500** | 40.0 (p70) | **35.0** |

`flow_absorption` mirrors the 5m/10m rungs by construction: `delta_threshold_5m: 1750, returns_floor_5m_points: 4.0, delta_threshold_10m: 3500, returns_floor_10m_points: 8.0, ft_returns_floor_points: 4.0`; fill/grace/cooldown fields unchanged.

### 4.10 Bias tracker

GC tolerance $0.50 = 5 ticks = **1× avg spread = 0.42% ATR**. ES: 0.0042 × 100.3 = 0.42 pts ≈ 2 ticks (spread-frame says 1). **Seed: `price_tolerance_ticks: 2`** (=0.50 pts). M.

✅ **THE ES SEED IS CONFIRMED BY MEASUREMENT AND THE FRAME DISAGREEMENT IT RECORDS WAS AN ARTEFACT OF A STALE GC SPREAD. 2026-08-20, D315, from §8 measurement 5.** The sentence above rests on GC's average spread being **5 ticks**, which is where its two frames were said to coincide; GC's measured RTH spread is **3.156 ticks**, so they never coincided and GC's shipped 5 is **1.584×** its own spread rather than 1×. Carry that multiple across instead of carrying "1× spread":

| | measured spread (ticks) | spread frame @1.584× | ATR frame (0.42%) | shipped `bias_tracker` |
|---|---:|---:|---:|---:|
| ES | 1.030 | 1.63 → **2** | 0.42 pts → **2** | **2** ✅ |
| NQ | 2.622 | 4.15 → **4** | 3.1 pts → **12** | **12** ⚠️ |

**So on ES the two frames agree at 2 once GC's own multiple is used, and the parenthetical "(spread-frame says 1)" is retired**: it came from reading GC's 5 ticks as one spread, which made ES's one-tick spread the answer directly. The seed stands and needs no change. ⚠️ **On NQ the two frames disagree by 3×, and that is a live shipped value (`nq-draft.yaml:153`) rather than a seed.** It is not touched here: this plan does not own NQ's ATR frame, only one of the two legs has been measured, and §4.6 above is the worked example of what acting on a single leg costs. Recorded for the NQ side to rule. `concentration.price_tolerance_ticks` (§4.x table, ES 2) is a **different field** on the tick-parity family and is unaffected.

### 4.11 COB ladder (`CobConfig` — gold-tuned dataclass defaults, no preset exists)

| Field | GC | Family | **ES seed** |
|---|---|---|---|
| bin_dollars | 2.0 (≡ cluster width) | couple to cluster_ticks | **4.0** (16 ticks) |
| ladder_window_dollars | 25.0 (12.5 bins) | bin-count parity | **50.0** |
| block_window_dollars | 100.0 (=0.83 ATR) | ATR-fraction | **80.0** |
| verified_band_dollars | 50.0 (=0.42 ATR) | ATR-fraction | **40.0** |
| block_min_size / max_blocks | 20 / 5 | tie to heatmap block family / keep | **2000** / 5 |

`TierConfig` mirrors: `block_min_size 2000, min_t1_distance_ticks 10, front_run 1/2, verified_band_dollars 40.0`; multipliers/ages keep.

### 4.12 Iceberg — all keep (structural: dt_ns, tranche counts, precision, chain caps). H.

---

## 5. Killzones (equity session remap)

GC's 14 windows encode **gold** liquidity (Shanghai bump, London fixes). ES volume concentrates around US cash equity events instead. Source timezone stays fixed UTC+2 (SAST, no DST — same convention/caveat as today: US DST shifts ET-anchored events ±1h in winter).

| Window | UTC+2 | ET anchor | Rationale |
|---|---|---|---|
| GLOBEX_OPEN | 00:00–00:30 | 18:00 Sun–Thu reopen | overnight positioning |
| ASIA1 | 02:00–02:40 | Tokyo cash open (09:00 JST) | Nikkei correlation flows |
| ASIA2 | 03:30–04:10 | China/HK open (09:30 CST) | Asia risk tone |
| EU1 | 09:00–09:45 | EU cash open (09:00 CET) | Eurostoxx lead |
| EU2 | 10:00–10:30 | post-open follow-through | |
| US_DATA | 14:25–15:00 | 08:30 ET data window | CPI/NFP/claims |
| NY1 | 15:25–16:15 | **09:30 cash open** + first 45m | the dominant ES window |
| NY2 | 16:25–17:00 | 10:00 data + first-hour close | ISM/sentiment |
| EU_CLOSE | 17:20–17:50 | EU cash close (17:30 CET) | rebalance flows |
| NY3 | 19:00–19:40 | 13:00 ET | Treasury auctions, lunch pivot |
| NY4 | 20:30–21:00 | 14:00–15:00 ET | FOMC minutes slot, afternoon trend |
| NY_CLOSE | 21:30–22:15 | **15:30–16:15 close ramp** | MOC imbalances, settle, halt at 16:15 |

Dropped from GC: ASIA3 (Shanghai gold session), LON3/LON4 (London metals/fix windows), NY6/NY7 (post-COMEX-settle gold flows). Killzones gate broadcast cadence (600s in / 1800s out) — a mis-window costs timeliness, not correctness; refine during soak from the hourly volume shape the harness produces.

## 6. Keep-as-is registry (why untouched)

- **Z-scored/normalized:** absorption sd_multiplier, SVI regime internals.
- **Ratios/percentages:** value-area 0.70, prominence, persistence pct, one-sided/sweep ratios, confidence gates, min_window_fill_pct.
- **Counts:** windows in buckets, top-N, max_hvns, alert limits, tranche/mode counts.
- **Durations:** every `*_seconds/_ms/_minutes` field (cooldowns, windows, debounces, grace) — CME microstructure time is comparable across products; the soak watches *alert rates*, and rate problems are fixed at triggers first, cooldowns second.
- **depth_levels 3000** — whole-book sentinel (top-N levels per side), not a distance.

## 7. Options dimension — LIVE via CBOE SPX chain (`features.options: true`)

**Source** (implementation plan decision 9 / WP7b): CBOE delayed-quotes JSON for `_SPX` — per-leg bid/ask/last/volume/**OI**/IV/delta/gamma/theta/vega, ~15-min delay — polled every 10 min and **basis-translated to ES points inside the adapter** (0/1-DTE ATM put-call parity at payload timestamp vs own ES price history; median over 5 fetches; carry-formula clamp; current basis ≈ 10–30 pts front-quarterly). Vendor greeks pass through (`provides_greeks()=True`, Black-76 recompute bypassed); per-leg OI makes `gex_basis="oi"` the norm — structurally better walls than GC's BBO-only path ever produced.

| Parameter | Value | Rationale / conf |
|---|---|---|
| underlying / endpoint | `_SPX` | SPX carries the index-gamma complex; near-24×5 GTH matches the Globex session (H) |
| strike band | ±4% of forward ≈ **±300 pts** | put walls sit 2–4% below spot; GC's $200 band was 4.8% of price (M) |
| max DTE | **45** | daily/weekly/monthly expiries carry the gamma; long wings add little (M) |
| poll cadence | **10 min** (`fetch_interval_min: 10`) | 0DTE structure at 30-min staleness defeats the purpose; GC stays 30 (H) |
| is_weekly rule | expiry ≠ 3rd-Friday AM monthly | drives weekly/monthly buckets (H) |
| UOA capability | BLOCK_TRADE / SHORT_DATED_OTM / VOLUME_SPIKE via CME options-on-futures prints (Rithmic tap); disabled until symbology probe (features.uoa) | Rithmic CME tap, GC UOA pipeline reused (§5.7 correction) |
| `uoa.futures_adv_seed` | 1200000 | unchanged (M) |
| `uoa.options_adv_seed_per_strike` | **500** | old 2500 was SPX-chain volume for the snapshot adapter; CME print stream far thinner; ADVFetcher 5-day baseline supersedes in soak (L) |
| `uoa.block_premium_usd` | min 100000 / extreme 2000000 | notional parity: ES option ≈ $378K/contract (7550×50) vs GC ≈ $418K; CME print premiums, not SPX-scale (L) |
| `options_policy.strike_band_dollars` | **300.0** | the ±4% band expressed in points (M) |
| WP7c enrichment | `zero_delta` + `net_vanna` + `net_charm` (per DTE bucket), tenor-matched FRED rates, profile grid 0.5–1.5× spot | gflows port (MIT — the operator-designated reference) (M) |

**Soak checks (adds to §8):** (a) basis audit — adapter basis vs carry formula, error ≤ low single-digit points; (b) pin-rate audit — Friday 16:00 ET closes vs distance-to-max-gamma-strike distribution; (c) `oi_coverage` ≥ ~0.8 and `gex_basis="oi"` share near 100%; (d) UOA volume-spike alert rate (SPX flow is ~60× GC options — expect to RAISE the severity floor rather than drown); (e) wall-behavior audit — cleared call walls in MOMENTUM continue per doctrine, MEAN_REVERSION fades at walls hold.

## 8. Observe-soak calibration harness

**Prereqs:** WP0–WP8 landed; profile `es-draft.yaml` (`mode: observe`, **options ON via CBOE**, WP7b); bridge env gains ES additively (`RITHMIC_INSTRUMENTS=GCQ6:COMEX,ESU6:CME,NQU6:CME` — one shared bridge, implementation plan decision 11); `OPTIONS_PROVIDER=cboe` + `CBOE_BASE_URL` set; ≥10 trading days default (hard floor: max(5 consecutive in-band days, 2 Fridays) — day-1 backfill note below).

**Start gate (added 2026-08-20, and it is a gate on the CLOCK, not on the work).** The soak clock does not start while live tick and depth persistence is dark, because three of the six measurements below are live-only and all three need exactly that data: 2 (print CDF off `trades.volume`), 5 (book stats off `bbo_quotes` and `mbp_snapshots`) and 6 (alert-rate parity, which is the output of detectors that need ticks to run). Acceptance additionally requires *rates in-band 5 consecutive days*, so a clock started against a dark feed spends its hard floor measuring nothing.

⚠️ **The trap is that `public.trades` looks healthy while the tape is dark, so the obvious check passes.** Measured 2026-08-20 02:40Z: `source='live'` ends at `2026-08-19 01:20:24Z` and `bbo_quotes` ends at `2026-08-19 01:20:25Z`, one second apart, while `source='backfill_vp'` has filled forward to `02:02:00Z` the next day, 20,666 rows over six hours across all three products. A bare `max(ts)` therefore reads about three minutes stale against a feed that has been dark for over a day. This is the same masking that contaminated the 2026-07-23 ES/NQ soak, where the tick feed was up 68 to 74 percent and backfill hid it.

**So the gate is one query, and it has no judgement in it:**

```sql
select max(ts) filter (where source = 'live') as live_trades,
       (select max(ts) from public.bbo_quotes) as book
from public.trades;
```

Both columns advancing in real time, on all three products, is the start condition. `bbo_quotes` is the honest half because no backfill path writes it. Record the date the clock actually starts, since the hard floor counts from there and not from when the soak was planned.

✅ **THE GATE PASSES. Run 2026-08-20 12:38:05Z, and the answer flips from the no recorded above.** Both columns advance on all three products, each within about two minutes of the clock: ESU6 `live_trades` 12:36:11.357Z / `book` 12:36:11.357Z, GCZ6 12:36:11.137Z / 12:36:11.244Z, NQU6 12:36:11.335Z / 12:36:11.336Z. `bbo_quotes` is moving, which is the half that cannot be faked by backfill, so this is not the masking failure the paragraph above warns about.

📅 **THE SOAK CLOCK STARTS 2026-08-20.** The hard floor of max(5 consecutive in-band days, 2 Fridays) counts from here, so the earliest possible close is **2026-08-28**, that being the second Friday after the start rather than the fifth day, which falls earlier. What unblocked it was the gateway rollback in **D305**: the tape had been dark from 2026-08-19 01:20:24Z and live prints resumed at 12:26:06Z today, 35.1 hours later.

⚠️ **Two things the clock starting does NOT resolve, both stated so the close is a binary check rather than a negotiation.** The acceptance criterion is the six rates in band on **5 consecutive days with the detectors running**, and the current reading is a snapshot rather than a streak, so day 1 is today and nothing before today counts. And the `mbp_snapshots` depth gap in measurement 5 is still an operator ruling, unaffected by the feed: the table holds 2,045 rows all stamped 2026-07-08, so a live feed does not repopulate it and `min_cluster_volume` and `marker_threshold` still have no source. **A clock that runs to 5 clean days closes measurements 2, 5-L1 and 6; it does not close 5-depth.**

📒 **SOAK-DAY LEDGER, added 2026-08-20, so the 08-28 close is a binary check rather than a reconstruction.** Nothing in the system records a per-day verdict, so a break in the middle of the streak becomes visible only on the last day, at which point the streak restarts and eight days are gone. Two commands per day, run after the day closes, and one row appended here. **Gate (are rows landing):** the start-gate query above, unchanged. **Rates (are the six in band):** counts per instrument per UTC day, off the same three alert tables measurement 6 reads.

```sql
with a as (select instrument, (timestamp at time zone 'UTC')::date d, 'absorption' k, count(*) n from public.absorption_events group by 1,2,3),
     s as (select instrument, (ts        at time zone 'UTC')::date d, 'svi'        k, count(*) n from public.svi_alerts        group by 1,2,3),
     w as (select instrument, (timestamp at time zone 'UTC')::date d, 'sweep'      k, count(*) n from public.sweep_events      group by 1,2,3)
select d, instrument, k, n
from (select * from a union all select * from s union all select * from w) x
where d >= date '2026-08-20'
order by d, instrument, k;
```

⚠️ **Read the band off GC's own rows in that output, never off the bracketed numbers in measurement 6.** Those brackets are a pre-computed instance of the 0.5x-to-2x rule against assumed GC rates, and they were already stale once in the direction that would have bought a threshold change for a product that was never out of band. The band for a detector on a day is 0.5x to 2x the GC count for that detector.

▶ **`scripts/soak_day.py` does the whole of the above for one day, and it exists because the two steps between those two queries fail silently (D314).** Run `python scripts/soak_day.py --date 2026-08-21 --day 1` from the repo root on the host once the UTC day closes: it runs the gate, runs the rates query, and prints the row to paste into the table below. It fills an absent detector with **zero**, which the rates query above cannot express because it is three grouped counts unioned together, and it computes each band from GC's own counts in that same output rather than from measurement 6's brackets. It is read-only and writes nothing. Running the two queries by hand stays correct; the script is the thing that does not forget the zero.

| Day | Date | ES abs/svi/swp | NQ abs/svi/swp | GC abs/svi/swp | Verdict |
|---|---|---|---|---|---|
| n/a | 2026-08-20 Thu | 5/0/6 | 1/1/2 | 6/7/2 | not countable, partial day |
| 1 | 2026-08-21 Fri | | | | |
| 2 | 2026-08-24 Mon | | | | |
| 3 | 2026-08-25 Tue | | | | |
| 4 | 2026-08-26 Wed | | | | |
| 5 | 2026-08-27 Thu | | | | |
| 6 | 2026-08-28 Fri | | | | |

⚠️ **2026-08-20 does not count, and the reason is the outage rather than the detectors.** The tape was dark until 12:26:06Z (D305), so roughly three and a half hours of session produced the counts in that first row; a low reading there measures the outage. ✅ **It costs nothing.** 2026-08-20 is a Thursday and the binding floor is two Fridays, 08-21 and 08-28, while five consecutive trading days starting 08-21 close on 08-27, which falls inside it. So the earliest close stays **2026-08-28** and the first countable day is **2026-08-21**.

⚠️ **The gate is one query on purpose, because the same reading has had two unrelated causes inside 26 hours and the soak does not care which.** From `2026-08-19 01:20Z` to `2026-08-20 02:02Z` the tape arrived and the writer was dead: `wait_for_postgres` lost a 60 s race after a crash-recovery restart, `postgres_ready` stuck false for the life of the process, and `batch_writer` was `None` behind about twenty-five silent guards (root cause in `docs/tape-persistence-outage-2026-08-19.md` §5). From `02:02Z` the watchdog restart rebuilt the writer and the fault moved upstream: the Rithmic market-data plant is refusing subscriptions and the wire carries no trade, bbo or mbo at all, while bars flow from a separate plant. **Do not gate on a cause. Gate on whether rows are landing**, which is what the query above asks and what the soak actually needs.

✅ **What was NOT gated is now DONE, 2026-08-20, D289.** Measurements 1 and 3 come off `minute_bars`, which is fed by a separate Rithmic plant and stayed healthy through both faults, and the next paragraph already establishes they need no wall-clock. Both were taken for ES and NQ; measurement 4 was already done (D262). **1 is applied-ready and 3 is measured but deliberately not applied**, because its instruction turned out to be superseded by D118 and the change it implies makes the system more active. So the live-only remainder is 2, 5 and 6, which is the shortest the soak can now be made. ✅ **The clock has since started, at 12:38:05Z the same day**, so this paragraph's closing clause is superseded by the gate result recorded two paragraphs up.

🔴 **THAT REMAINDER SHRANK AGAIN THE SAME DAY, AND THE SENTENCE ABOVE IS NOW WRONG IN THE USEFUL DIRECTION. Corrected 2026-08-20, D291.** Sweeping the other three measurements for the same defect that measurement 3 turned out to have found it in all three: **none of 2, 5 or 6 is live-only in the way this section assumed.** Measurement **2**'s data is stored trades, and its lock rule was retired by D162 in any case, so what was blocked is a descriptive statistic. Measurement **5** splits: its L1 half reads 211M stored `bbo_quotes` rows and is takeable now, while its `mbp_snapshots` half is not blocked by the feed at all but by a dead table. Measurement **6**'s current reading comes off the stored alert tables and is taken above; all six of those rates read in band. ▶ **So what the soak is actually still waiting for is exactly two things**, and neither is a measurement to run: the **5-consecutive-days acceptance clock** with detectors running, which is wall-clock by definition, and an operator ruling on the **depth gap** where `mbp_snapshots` should have been. This document's own sentence four paragraphs down, *"the soak is validation wall-clock, not data-collection wall-clock"*, was written as an aspiration and is now literally true. ⚠️ **The pattern is the lesson and it generalises past this document:** four of the six measurement instructions in this section had been superseded by later rulings (2 by D162, 3 by D118/D140, 5 by a dead table, 6 by a moved GC anchor) while reading as current, and following any of them would have moved a live threshold in the more-active direction. A measurement instruction written before the decisions that govern it is a stale record, not a plan.

**Day-1 backfill lock (Rithmic bar history, existing orchestrator):** measurements 1 and 3 need no wall-clock — the deep bar backfill at first boot measures ADV/session-shape and the move CDFs from months of history immediately, replacing the web-researched ADV/RTH-share seeds with feed-observed values (retiring the §11 ADV-scope and RTH-share questions). If the bridge's bar history carries bid/ask volume splits (implementer: verify the field), measurement 4's |delta| p95 floors join the day-1 set. Everything else is live-only by nature: the book CDFs (no vendor history for depth exists), alert-rate parity (outputs of the running stateful detectors, not market data), and the options-side audits (snapshot source — history accumulates only once our poller runs; no backfill exists, and pin-rate needs actual Fridays). **The soak is validation wall-clock, not data-collection wall-clock.**

**Measurements (same SQL as the GC baseline, `instrument LIKE 'ES%'` — canonical query shapes: `docs/calibration-guide.md` §4.1; shapes normative, verify column spellings once before first run):**
1. **ADV + session shape** — daily `sum(volume)` and ET-hour shares from `minute_bars` (killzone refinement input). ✅ **DONE 2026-08-20, D289.** ADV **1,283,496**/day over 36 full sessions (2026-06-15 to 08-20; days of 1,200+ bars, which drops Sunday 359-bar reopens and holiday half days), median 1,303,792, sd 268,937. The 1,200,000 seed is 6.5% low. Session shape: RTH 09–16 ET **85.7%**, peak hour 10 = 16.05%, close 15+16 = **20.7%**, overnight 18–23 = 4.1%. ⚠️ **The 95-day window in the canonical SQL is wrong for ES and NQ**: ESU6 only became front month mid-June (weekly volume 34,264 → 749,131 → 5,058,099 across 2026-06-01/08/15), so 95 days pools four months of single-digit-lot noise. Use 2026-06-15 forward. Note `uoa.futures_adv_seed` is dead config and cannot absorb this number, see D289.
2. **Print CDF**: percentiles of `trades.volume`; ~~**lock `threshold_contracts` := p99.75**, cross-check ~5% volume share~~. 🔴 **THE LOCK RULE IS SUPERSEDED AND FOLLOWING IT WOULD REVERT A RULED DECISION AND FAIL A PINNED TEST. Corrected 2026-08-20, D291, and this is the SAME defect measurement 3 carried.** §7 of this document already records it at the `threshold_contracts` row: D162/#143 measured that the p99.75 rule never produced any shipped value, that the shipped 100/20/15 were **notional-parity** figures wearing a percentile label, and that ES is now **25** (= $9.21M, 1.12x NQ). **The live rule is notional parity to GC**, and `tests/test_es_nq_products.py::test_es_print_threshold_shares_nqs_notional_parity_family` pins the family precisely so a re-derivation off the percentile label fails loudly. Measured live-only 2026-08-11..08-19, p99.75 is **ES 12, NQ 6, GC 9**, which independently reproduces D162's ES 10 / NQ 6 / GC 10; against shipped values of 25 and 15 the old instruction would **halve ES and cut NQ by 60%**, in the more-active direction, and redden `test_es_nq_products.py`. So the percentile is still worth taking as a **descriptive** statistic and as the volume-share cross-check, and it is no longer the lock. 🛑 **AND WHEN IT IS TAKEN IT MUST FILTER `source = 'live'`, AND POOLING THE TWO SOURCES CORRUPTS EXACTLY THE PERCENTILE THE THRESHOLD IS READ FROM. Measured 2026-08-20, D291.** `public.trades` carries two sources and only `live` holds prints: `backfill_vp` rows are per-interval AGGREGATES, averaging **77.39** contracts on ESU6 against a live print average of **1.36**, a factor of 57, with a maximum backfill row of **3,279** against a largest-ever live print of **1,000**. They are only 0.9% of ES rows but 34% of ES volume, so they land as a dense block in the upper tail. Over 2026-08-11..08-19, live-only against pooled: ES p99 6→7, **p99.75 12→18**, p99.9 **19→68**; NQ p99 3→7, **p99.75 6→17**, p99.9 10→25; GC p99 4→6, p99.75 9→11, p99.9 12→17. So a pooled read inflates the ES lock by 50% and the NQ lock by 183%. ⚠️ This is the SECOND defect on this one percentile: D162/#143 already records the p99.75 label being attached to values that were derived by notional parity. Treat any print-size percentile in this document that does not name its source filter as unverified. The same filter binds measurement 6's volume-share cross-check, which reads the same column.
3. **Move CDFs** — per-horizon |close-close| percentiles; ~~**lock price_regime** at GC's percentile anchors (§4.8 table)~~; returns floors at their §4.9 percentiles. 🔴 **THE §4.8 INSTRUCTION IS SUPERSEDED AND FOLLOWING IT WOULD REVERT A RULED DECISION. Corrected 2026-08-20, D289.** Lock against **D118's tapered schedule** instead: drift p85@5m → p63@24h, trend p96@5m → p86.5@24h, interpolated in log2(window seconds), each product re-seeded from its own CDF, with **D140** confirming the p85 short end stays. The two rules agree at 24h and disagree sharply at 5m (§4.8 says p97.7/p99.7, D118 says p85/p96), so §4.8 would move the short rungs in the direction D140 explicitly measured and rejected. §4.8 remains valid as the pre-D118 record of GC's empirical anchors; it is no longer the lock rule. ✅ **MEASURED 2026-08-20 under D118's taper, and NOT applied** (D289, operator decision, because lowering these rungs makes the system more active): the clean post-roll window gives ES 5m **4.0/7.8**, 10m **5.3/9.8**, 15m **6.0/11.3**, 30m **8.0/15.0**, 1h **10.5/20.5**, 4h **18.8/35.0**, 8h **26.0/46.8**, 12h **32.3/54.5**, 24h **45.8/82.8**, against a deployed ladder that is 14–25% higher at the short end and within 1% at 24h. D118's own 2026-03-30..07-28 window is mostly pre-roll for ESU6 (192/213/301 bars per day in Mar/Apr/May against ~1,020 in Jun/Jul), which inflates a bar-count-lag move CDF most at short horizons and is the likely cause of that shape.
4. **|Delta| CDFs** — `delta_metrics` p95 per tf; **lock delta floors := p95**. ✅ **DONE 2026-08-17, D262**: measured and applied, ES 5m/10m/15m/30m/1h/4h/8h := 684/953/1148/1589/2237/5365/5948. The shipped values had been 2.3x to 3.7x their own p95, and above ES's p99 in every bucket.
5. **Book stats**: spread, L1-size percentiles from `bbo_quotes`; ~~resting-level CDFs from `mbp_snapshots`~~; **re-derive min_cluster_volume / marker_threshold / block_min_size** from the measured wall distribution (target: top_n_per_side stays meaningfully filled, as on GC). 🔀 **THIS MEASUREMENT SPLITS IN TWO AND ONLY THE SECOND HALF IS LIVE-ONLY. Corrected 2026-08-20, D291.** ✅ **The L1 half is takeable off stored history right now**, exactly as measurements 1 and 3 turned out to be: `public.bbo_quotes` holds **210,968,889** rows spanning 2026-07-08 to the outage on 08-19, which is 8.5M ES and 13.4M NQ quotes inside RTH in a single six-day window. It was classified live-only on the reasoning that no vendor history exists for depth, and that reasoning is sound for depth and does not reach top-of-book, which this system has been recording all along. ⛔ **The `mbp_snapshots` half cannot be taken at all, and not because of the outage: the table is DEAD.** It holds **2,045 rows in total, every one of them stamped 2026-07-08**. A zero from it is not an absence of liquidity, it is an absence of a writer, and any resting-level CDF drawn from it would be computed on one day of a retired store. So the wall distribution that `min_cluster_volume` and `marker_threshold` are supposed to be re-derived from **has no source in the database today**. That is an open item rather than a measurement, and it is the operator's to rule: either stand up depth persistence, or re-derive those two from the L1 distribution and say so, or leave them on their seeds. `block_min_size` is unaffected, since it is a print-size quantity and belongs with measurement 2. ⚠️ **Measure RTH, per the §7 note two sections up**: this document already records a first run of a book measurement drawing 22:34Z-04:34Z and coming back 2x wrong. ✅ **THE L1 HALF IS NOW TAKEN, 2026-08-20, D315.** Six clean RTH sessions, 2026-08-11 to 08-18, 09:30-16:00 New York, front month, one-sided quotes excluded:

| | n quotes | spread mean (ticks) | p50 | p90 | p99 | L1 touch mean | p50 | p90 | p99 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ESU6 | 11,832,642 | **1.030** | 1 | 1 | 1 | **38.20** | 34 | 70 | 122 |
| NQU6 | 19,279,203 | **2.622** | 3 | 3 | 5 | **2.37** | 2 | 4 | 7 |
| GCZ6 | 2,568,475 | **3.156** | 3 | 4 | 5 | **2.21** | 2 | 4 | 7 |

🛑 **`bid > 0 AND ask > 0` is load-bearing and the canonical SQL did not have it.** One-sided quotes run about 1 row in 100,000 (96 / 38 / 9 rows out of the counts above) and each one contributes roughly ±31,000 ticks to the mean, so a bare `avg(ask - bid)` is wrong without ever looking wrong. The columns are also `bid` and `ask`, not `bid_price`/`ask_price` as `docs/calibration-guide.md` §4.1 had them; both defects are fixed there. ▶ **What this buys:** §4.9's `price_tolerance_ticks` derivation, confirmed below, and the ES/GC touch factor that D168 leaned on, retired as an anchor in §4.6. ⛔ **It buys nothing for `min_cluster_volume` or `marker_threshold`**, which need the resting-level distribution and therefore the dead `mbp_snapshots` table. That gap is unchanged and is still the operator's to rule.
6. **Alert-rate parity** (0.5×-2× GC/day): ~~absorption 10-40~~ **5.4-21.6** · ~~large trades 12-50~~ (**RETIRED 2026-08-17, D263**: the values stand on notional parity per D162; measured live rates are ES 88.4 and NQ 96.9 per day, and no threshold can satisfy the band because a qualifying print is not an alert, ES running about 4.5 prints per alert) · svi 5-20 · sweeps ~~10-40~~ **9.9-39.6**. Out-of-band → adjust the L-flagged trigger for that indicator only, re-observe 2-3 days. 🔴 **THE ABSOLUTE BANDS WERE STALE AND ONE OF THEM INVERTED AN ANSWER. Re-derived 2026-08-20, D291.** The band's DEFINITION is 0.5x to 2x GC/day, and the bracketed numbers were a pre-computed instance of it against the §7 baseline's assumed GC rates (absorption 20, svi 10, sweeps 20). Measured over 2026-08-13..08-19, GC actually runs **absorption 10.8, svi 10.0, sweeps 19.8** per day, so absorption's anchor has roughly HALVED and its band becomes **5.4-21.6** rather than 10-40. Sweeps and svi barely move. ⚠️ **This is not cosmetic: NQ absorption measures 9.8/day, which FAILS the stale band and PASSES the correct one**, and the plan's own remedy for out-of-band is to adjust that indicator's trigger, so the stale number would have bought a threshold change in the more-active direction to fix a product that was never out of band. Always recompute the band from the measured GC rate rather than reading the bracket. ✅ **CURRENT READING, and it is the whole of what this measurement can say before the clock runs:** ES absorption **17.3** / svi **6.7** / sweeps **23.0**; NQ absorption **9.8** / svi **12.7** / sweeps **19.2**. **All six are in band.** What remains is genuinely live-only and is wall-clock by definition, not data: acceptance needs the rates in band on 5 CONSECUTIVE days with the detectors running, which no stored history can supply.

**Acceptance to `status: calibrated`:** all six measurements taken; every L seed replaced by a measured value; rates in-band 5 consecutive days; killzone windows reviewed against measured hourly shape; ~~`reference_price` refreshed~~ ✅ **`reference_price` refreshed, D317, 2026-08-20** (ES 7550.0 → 7675.0; see §2).

## 9. Resulting `config/templates/es-draft.yaml`

**Assembly rule (no-Fable):** the final template file = the fenced YAML below **plus** the extended-fields / `cob` / `tier` paragraphs after it — all normative; merge into ONE file at WP8. The options sections below are LIVE (§7, decision 9) — treat any "deferred" remnant anywhere as stale and stop-and-surface.

🛑 **WP8 HAS SHIPPED, SO THAT ASSEMBLY RULE IS SPENT AND RE-RUNNING IT TODAY WOULD REVERT SEVEN RULED DECISIONS. Read this before touching anything below. Measured 2026-08-20 against `config/templates/es-draft.yaml`, D315.** This section is the **seed** the live file was transcribed from, and its own first two lines say so; it is not a mirror of it and has never been kept in step. **Forty-six numbers** below now disagree with the live file, every one of them because a later decision moved the live one:

| Where | §9 seed | Live `es-draft.yaml` | Moved by |
|---|---|---|---|
| `svi.regime_pressure_threshold` | absent | **0.065** | T9 (GC's 0.13 is past ES p99) |
| `large_trades.threshold_contracts` | 100 | **25** | D162/#143 (notional parity) |
| `heatmap.min_cluster_volume` | 500 | **45** | D168, and D315 above |
| `volume_profile.cluster_ticks` | absent | **4** | D268 (the profile's own width) |
| `volume_profile.min_occupied_bins` | absent | **20** | D272 (not scale-free) |
| `price_regime` | 7.5/15.0 → 50.0/87.5 | **5.0/10.0 → 46.0/84.0** | D118 taper + D140 (18 of 18) |
| `vol_regime` | 12.5/22.5 → 95.0/135.0 | **9.5/16.0 → 100.0/140.0** | D118 taper (16 of 18) |
| `reward_floors.delta` | 1750 → 13500 | **684 → 5948** | D262 (7 of 7, p95 rule) |

⚠️ **The two ladders are the dangerous rows, because they are the ones a re-assembly would revert WITHOUT the diff looking suspicious.** `price_regime` and `vol_regime` are full stanzas rather than single fields, so a merge overwrites thirty-four numbers in two pastes, and both directions look equally like a plan document being applied. §8 measurement 3 already carries the same warning from the other end. `killzones:` is absent from the live file on purpose (OD-1, no loader schema), so its presence here is not drift.

🔑 **`config/templates/es-draft.yaml` is the authority for every shipped value. This section is the authority for the DERIVATION and the confidence flags**, which is what the `[family; GC anchor; H/M/L]` comments are for and why it is worth keeping. Read a number here as "what WP8 was handed", never as "what ES runs". The same split applies to §4's per-indicator tables, which is why §4.6's rows carry their own corrections.

```yaml
meta: { id: es-draft, product: ES, status: draft, calibrated: null }
# Derivation key: [family; GC anchor; confidence H/M/L]. L = must re-measure in soak (§8).

absorption:
  trigger_volume: 500            # [RTH-rate x12 vs ADV x8.5; GC 50; L band 250-750]
  confirmation_window_ms: 45000  # [time; H]
  cooldown_ms: 30000             # [time; H]
  sweep_min_volume: 750          # [RTH-rate; GC 100; L band 500-1250]
  break_band_ticks: 3            # [ATR 0.42% -> 1.7t, noise floor; GC 5t; M]
  hold_band_ticks: 2             # [ATR 0.25%; GC 3t; M]

flow_absorption:
  delta_threshold_5m: 1750       # [p95 |delta| rule, interim ADV x8.5; GC 200; M]
  returns_floor_5m_points: 4.0   # [ATR x0.836; GC 5.0; M]
  delta_threshold_10m: 3500      # [GC 400; M]
  returns_floor_10m_points: 8.0  # [GC 10.0; M]
  ft_returns_floor_points: 4.0   # [GC 5.0; M]
  min_window_fill_pct: 0.5       # [ratio; H]
  ft_resolve_grace_s: 60.0       # [time; H]
  cooldown_5m_s: 300.0           # [time; H]
  cooldown_10m_s: 600.0          # [time; H]

concentration:
  burst_timeout_seconds: 5.0     # [time; H]
  price_tolerance_ticks: 2       # [price-fraction ~= tick-parity; GC 2; M]
  window_seconds: 300.0          # [time; H]
  min_window_volume: 400         # [RTH-rate; GC 50; L band 250-600]

svi:
  bucket_volume: 4000            # [0.43% of ADV, measured; GC 500; M]
  short_window: 10
  long_window: 50
  warm_up_buckets: 20
  directional_min_buckets: 5
  divergence_min_price_move: 0.25  # [1 tick; H]

large_trades:
  threshold_contracts: 100       # [p99.75-of-prints rule; GC 20=p99.75 @5.3% vol; L band 50-150 -> soak day 1]
  recent_alert_limit: 10
  followthrough_1m_threshold: 800    # [1.1x avg 1-min vol; GC 100; M]
  followthrough_5m_threshold: 4000   # [1.1x avg 5-min vol; GC 500; M]   <-- STALE since 2026-08-31: shipped value is 1500 (D475), and GC is 250 not 500 (D132)
  followthrough_1m_window_seconds: 60.0
  followthrough_5m_window_seconds: 300.0

heatmap:
  depth_levels: 3000             # [whole-book sentinel; H]
  cluster_ticks: 16              # [price-fraction 0.048% -> 4.0 pts; GC 20t=$2; M]
  min_cluster_persistence_pct: 0.10
  min_cluster_volume: 500        # [depth family; GC 5 vs touch 1.8; L band 200-1000]
  marker_threshold: 90           # [depth-ratio; GC 10; NQ 30 x3.0 per-level; D149]
  distance_clip_dollars: 175.0   # [1.67 ATR; GC $200; M]
  top_n_per_side: 8
  hilo_enabled: true
  naked_near_max_ticks: 70       # [0.167 ATR = 17.5 pts; GC 200t=$20; M]

volume_profile:                  # [all scale-free; H]
  value_area_pct: 0.70
  max_hvns: 9
  hvn_prominence_pct: 0.25
  lvn_max_pct: 0.40
  naked_poc_lookback_sessions: 10
  developing_va_enabled: false
  developing_window_minutes: 120
  developing_slice_minutes: 30
  developing_min_coverage_minutes: 30

uoa:                             # UOA via CME options-on-futures prints (Rithmic tap, §5.7 correction); CBOE = analytics only
  volume_adv_multipliers: { low: 2.0, medium: 5.0, high: 10.0, extreme: 20.0 }
  block_premium_usd: { min: 100000, extreme: 2000000 }   # [notional parity: ES option ≈ $378K/contract (7550×50) vs GC ≈ $418K; old $250K/$5M was SPX-scale for a dormant ladder (§7/B.6.2); L, soak-locked]
  short_dated: { max_dte: 2, max_delta: 0.30, min_contracts: 10 }
  futures_adv_seed: 1200000      # [official ES ADV; M]
  options_adv_seed_per_strike: 500   # [old 2500 was SPX-chain volume for the snapshot adapter; CME print stream far thinner (§7/B.6.2); ADVFetcher 5-day baseline supersedes in soak; L]

options_policy:                  # LIVE (§7 parameter table)
  strike_band_dollars: 300.0     # [±4% of forward (§7); M]
  max_days_to_expiry: 45         # [§7 — dailies/weeklies/monthlies carry the gamma]
  weekly_max_days_to_expiry: 14

options_engine:
  fetch_interval_min: 10         # [§7 poll cadence; GC omits → default 30 (WP7b wires OptionsEngineConfig)]

killzones:
  source_tz: "+02:00"
  windows:                       # §5 — equity remap
    GLOBEX_OPEN: ["00:00", "00:30"]
    ASIA1: ["02:00", "02:40"]
    ASIA2: ["03:30", "04:10"]
    EU1:   ["09:00", "09:45"]
    EU2:   ["10:00", "10:30"]
    US_DATA: ["14:25", "15:00"]
    NY1:   ["15:25", "16:15"]
    NY2:   ["16:25", "17:00"]
    EU_CLOSE: ["17:20", "17:50"]
    NY3:   ["19:00", "19:40"]
    NY4:   ["20:30", "21:00"]
    NY_CLOSE: ["21:30", "22:15"]

price_regime:                    # [ATR x0.836, percentile-anchored (soak re-anchors); M — 2026-07-11 rebalance]
  "5m":  { drift: 7.5, trend: 15.0 }
  "10m": { drift: 7.5, trend: 15.0 }
  "15m": { drift: 7.5, trend: 15.0 }
  "30m": { drift: 15.0, trend: 22.5 }
  "1h":  { drift: 15.0, trend: 22.5 }
  "4h":  { drift: 25.0, trend: 37.5 }
  "8h":  { drift: 25.0, trend: 45.0 }
  "12h": { drift: 35.0, trend: 60.0 }
  "24h": { drift: 50.0, trend: 87.5 }

vol_regime:                      # [matched-anchor GC ladder x0.836; soak re-anchors at GC percentiles; M — NEW 2026-07-11]
  "5m":  { elevated: 12.5, expanded: 22.5 }
  "10m": { elevated: 12.5, expanded: 22.5 }
  "15m": { elevated: 12.5, expanded: 22.5 }
  "30m": { elevated: 25.0, expanded: 37.5 }
  "1h":  { elevated: 25.0, expanded: 37.5 }
  "4h":  { elevated: 45.0, expanded: 57.5 }
  "8h":  { elevated: 45.0, expanded: 70.0 }
  "12h": { elevated: 62.5, expanded: 87.5 }
  "24h": { elevated: 95.0, expanded: 135.0 }

reward_floors:
  delta:          { 5m: 1750, 10m: 3500, 15m: 4250, 30m: 5000, 1h: 7000, 4h: 13500, 8h: 13500 }  # [p95 rule; M]
  returns_points: { 5m: 4.0, 10m: 8.0, 15m: 10.0, 30m: 12.5, 1h: 17.5, 4h: 35.0, 8h: 35.0 }      # [ATR x0.836; M]

bias_tracker:
  price_tolerance_ticks: 2       # [0.42% ATR ~= 1 spread; GC 5t=$0.50; M]

ai:
  skills:
    macro: skills/es/market_macro.md      # WP4 builds FULL content from prompt-pack §6–§8 (not stubs)
    trader: skills/es/trader_expert.md
    options: skills/es/options_flow.md
  brief_title: "S&P 500 MARKET BRIEF"
  daily_brief_title: "S&P 500 DAILY BRIEF"
```

**Template-schema deltas required (feed back into WP2):** this template sets fields the implementation plan's `gc-default.yaml` didn't carry because GC uses their dataclass defaults — but those defaults are *gold-tuned*, so ES must be able to override them: `absorption.{break_band_ticks, hold_band_ticks, sweep_min_volume}`, `svi.divergence_min_price_move`, heatmap `{block_min_size, near_max_ticks, medium_max_ticks, verified_band_dollars, approach_ticks, acceptance_*, s1_flip_min_volume, tier_*, regime_*}`, and new `cob`/`tier` sections (`CobConfig`/`TierConfig` construction sites take template values). WP2's loader should accept them; `gc-default.yaml` stays as-is (defaults already correct for GC).

Heatmap extended fields not in the YAML above (template-schema delta): `block_min_size: 2000, near_max_ticks: 32, medium_max_ticks: 100, verified_band_dollars: 40.0, approach_ticks: 5, acceptance_min_volume: 1250, acceptance_max_beyond_ticks: 10, s1_flip_min_volume: 150, tier_min_t1_distance_ticks: 10, tier_front_run_ticks: 1, tier_strong_front_run_ticks: 2` · `cob: { ladder_window_dollars: 50.0, bin_dollars: 4.0, block_min_size: 2000, block_window_dollars: 80.0, verified_band_dollars: 40.0 }` · `tier: { block_min_size: 2000, min_t1_distance_ticks: 10, front_run_ticks: 1, strong_front_run_ticks: 2, verified_band_dollars: 40.0 }` — the standalone `tier:` section feeding `TierConfig`, distinct from the `heatmap.tier_*` fields above (review finding: previously unwritten).

## 10. Profile + deployment

```yaml
# config/profiles/es-draft.yaml
meta: { id: es-draft, description: "ES observation soak - options first-class via CBOE, broadcasts suppressed" }
instances:
  - instance_id: es
    product: ES
    template: config/templates/es-draft.yaml
    mode: observe
    delivery:                      # slim map (implementation plan decision 13/A.6);
      chat_id: "0"                 # ids assigned when the operator's supergroup/topics exist
      tag_messages: true
      threads: { briefs: 0, signals: 0, news: 0 }
    features: { options: true, news: broadcast, cross_context: [NQ] }  # decisions 9/14/15
```
Bridge env (no code, additive — one shared bridge): `RITHMIC_INSTRUMENTS=GCQ6:COMEX,ESU6:CME,NQU6:CME`, `RITHMIC_FRONT_MONTH_TRACK=GC:COMEX,ES:CME,NQ:CME`. Options env: `OPTIONS_PROVIDER=cboe`, `CBOE_BASE_URL=https://cdn.cboe.com/api/global` (or paid same-shape endpoint; ToS acknowledgment is the operator's — implementation plan R6). Synthetic smoke first: `FEED_MODE=synthetic BOOKSMART_PROFILE=config/profiles/es-draft.yaml python -m booksmart`.

**Deployment — shared spine (implementation plan decision 11/A.5):** ES runs as a third process on the ONE existing stack — same DB (`booksmart`, instrument-keyed rows), same NATS (4222), same bridge (additive env above), own bot token, per-container resource limits. No new data root, DB, ports, or compose project — the earlier `booksmart_es` full-stack isolation is WITHDRAWN. ES news role: equity-news fetch + write to the DB news store (`booksmart_data.news_items`, WP5) + broadcast to the shared topic, insert-wins deduped against GC's overlapping macro items (decision 14); ES briefs carry the NQ sibling block (WP7d).

## 11. Risks & open questions

1. **Depth-family trio** (min_cluster_volume / marker_threshold / block_min_size) is the least-grounded set: public ES depth is order-of-magnitude; soak book data decides. Misset symptom: empty or spammed key-levels panel. **PARTLY RESOLVED, and the resolution indicts the other two (D149):** `marker_threshold` was measured by the #121 census and found wrong by ~5.5× *in the empty direction*: the predicted symptom, realised. It was on the wrong scaling family entirely, not merely mis-sized. `min_cluster_volume: 500` and `block_min_size: 2000` share that single "ES touch ~2,500" derivation and remain **unmeasured**; note `min_cluster_volume` gates `avg_total_volume` (resting depth, `clustering.py:448`) rather than a windowed net delta, so it is not automatically wrong at the same ratio; it needs its own measurement, not a copied correction. 🔀 **PARTLY RESOLVED AGAIN, and the shipped values have moved out from under this item. 2026-08-20, D315.** `min_cluster_volume` is **45** (D168), not 500, and its derivation was re-checked this day: the per-level leg holds and the touch leg has doubled, so 45 stands and §4.6's third note carries the working. `marker_threshold` is **90** (D149). ⛔ **What is still genuinely open is narrower than this item and is now the operator's:** both of those are supposed to re-derive from a resting-level distribution, and `mbp_snapshots` holds 2,045 rows all stamped 2026-07-08, so **that distribution has no source in the database**. `block_min_size` is a print-size quantity and belongs with risk 2 rather than here.
2. **Print-size gap**: threshold_contracts=100 could be 2× off in either direction; day-1 soak measurement, cheap to fix. ✅ **RESOLVED, and by a different rule than this item assumed. D162/#143, restated 2026-08-20.** It is **25**, on notional parity with GC and NQ rather than on a percentile; §8 measurement 2 records that the p99.75 label was never what produced any shipped value, and `tests/test_es_nq_products.py` pins the parity family. The percentile was measured anyway, live-only, at ES 12, and the gap this item feared ran the other way: the old 100 was 4× too high, which is why ES ran 0.81 alerts an hour against NQ's 8.42.
3. **heatmap regime_*_shift units unverified** — confirm in code (dollars vs ticks) before scaling; provisional ×0.836 values assume price units.
4. **RTH-share (60% to 70%) is low-confidence**: affects RTH-rate family by ±20%; harness measures it day 1. ✅ **RESOLVED and the seed was low by a quarter. §8 measurement 1, D289.** RTH 09:00 to 16:00 ET is **85.7%** of ES volume over 36 full sessions, with the peak hour at 16.05% and the close two hours at 20.7%. The RTH-rate family was seeded against a 60 to 70% share, so every value derived from it is conservative by roughly 1.3×, in the quiet direction.
5. **ES vol regime is half of GC's in %** — if equity vol regime shifts hard (ATR% doubles), ATR-anchored seeds drift; regime-drift rule applies.
6. **CME Q1 "2.2M" vs Barchart 1.19M ADV scope mismatch**: ratios use print-volume (1.19M); if the feed reports higher observed volume in soak, recompute the ADV-family seeds from measured data (they lock from soak anyway). ✅ **MEASURED, and the answer sits between the two figures this item could not choose from. §8 measurement 1, D289.** Feed-observed ADV is **1,283,496** contracts a day over the 36 full sessions since 2026-06-15, median 1,303,792, sd 268,937, so the 1,200,000 seed is 6.5% low and neither the 2.2M nor the 1.19M reading was the right scope. ⚠️ **Use 2026-06-15 forward and not the 95-day window in the canonical SQL**: ESU6 only became front month in mid-June, so 95 days pools four months of single-digit-lot noise. `uoa.futures_adv_seed` is dead config and cannot absorb the number.
7. **Killzone windows are hypotheses** — hourly-shape measurement refines; cost of error is broadcast cadence only.
8. **16:15–16:30 halt interaction** — time-windows (absorption confirmation, acceptance clocks) spanning the halt will behave like GC's 17:00 break; watch for stuck candidates around 16:15 in soak logs.

9. **Options vendor/licensing** — free CBOE endpoint ToS bars automation (operator acceptance or paid same-shape swap; adapter is endpoint-agnostic). Implementation plan R6.
10. **Basis estimator** — parity-leg failure degrades safely (`spot_source="stale"` → engine skips) but a silent bias would shift every wall; the soak's basis audit is mandatory before any live read leans on walls.
11. **15-min delayed map** — structure (OI walls, zero-gamma) is fine; 0DTE volume reads are directional only; skills carry the "never time entries off the options map alone" caveat verbatim.

## 12. Prompt pack (verbatim text source — do not author at implementation time)

All ES prompt-surface text is FINAL in **`docs/prompt-pack.md`** (ES columns): the nine persona strings + frame (§2), the shared-specialist token values (§5), the full build specs for `skills/es/{market_macro,trader_expert,options_flow}.md` (§6–§8, including rewritten exemplar numerics and the options-FIRST-CLASS posture per §4), and the cross-market context block (§10, WP7d — ES's sibling is NQ). The implementer copies exactly; any OLD-string mismatch is a stop-and-surface, never an improvised fix.

**Numeric-sync obligation (pack §3):** these prose constants live inside ES skill text and MUST equal this doc's template values — same-commit updates when a soak-lock changes them: grid `4.0-point / 16-tick` (cluster_ticks 16) · tolerance/stop quantum `2 ticks (0.50 points)` (bias tolerance) · archetype-D bar `> 15 points/30m` (price_regime 30m drift) · print threshold `100` + follow-through `800/1m, 4000/5m` · block default `2000` · T1 near-band `2.5 points / >=10-tick` · front-run `1/2` · `trigger_volume=500` · svi bucket `4000`.

# BookSmart NQ Edition — Calibration Plan (E-mini Nasdaq-100)

**Status:** DRAFT — seed values for the observe soak; distribution-dependent values lock only after soak measurement.
**Date:** 2026-07-06 (all market stats as-of Jul 3–6, 2026)
**Companions:** `docs/symbol-agnostic-implementation-plan.md` (this doc feeds WP8's `nq-draft.yaml`), `docs/es-calibration-plan.md` (shared method — this file is self-contained but diff-reads against it)
**Note:** `docs/*` is gitignored — add `!docs/nq-calibration-plan.md` to the WP9 whitelist.

---

## 1. Method

Every GC tunable was set by observation against production GC behavior, so the GC value is ground truth *relative to a GC market statistic*. Calibration = express each config as a **normalized quantity** against the right statistic, then re-derive it from the same statistic on NQ:

```
config ÷ GC-stat = normalized quantity  →  normalized quantity × NQ-stat = NQ config
```

The GC side is **measured, not estimated** — computed 2026-07-06 from the production TimescaleDB (`trades`, `bbo_quotes`, `minute_bars`, `delta_metrics`, alert tables; last 30 trading days for distributions, 95d for daily aggregates). The NQ side is web-researched (confidence-tagged) until the observe soak re-measures it with the exact same SQL (§8).

### Normalization families

| Family | Statistic | Applies to |
|---|---|---|
| **ADV-fraction** | avg daily volume (feed-observed, front month) | volume-clock buckets, session-cumulative volume gates |
| **RTH-rate** | per-minute volume during regular hours | burst-window gates (N contracts within seconds/minutes) |
| **ATR-fraction** | ATR(14) / per-horizon \|move\| distribution | movement thresholds, level-reach distances |
| **Price-fraction** | % of price | structural bin widths (price buckets) |
| **Percentile-of-tape** | measured CDF (prints, delta, depth) | large-trade threshold, delta floors, depth thresholds |
| **Keep-as-is** | — | z-scores, ratios, percentages, counts, durations |

**NQ convenience:** NQ's ATR% (2.5–2.9%) ≈ GC's (2.9%), so ATR-fraction and price-fraction give nearly the same answer on NQ (within ~20%) — the families rarely fight here, unlike on ES.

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

**Regime-drift rule:** re-derive any ratio whose input has moved >20% from the as-of values above. The GC `trades` table only spans Jun 12–30 — re-run §8's GC baseline after another month of uptime to firm the percentiles.

### Seed → soak → lock lifecycle

1. **Seed** (this doc): every value below, flagged with confidence H/M/L.
2. **Soak**: run `mode: observe` — day-1 bar backfill locks the bar-derived measurements immediately; floor = max(5 in-band days, 2 Fridays), ≥10 trading days is the comfortable default (§8 note). Measure NQ-side stats with §8 SQL.
3. **Lock**: replace L/M seeds with measured-percentile values; template `status: draft → calibrated`; alert rates must land in parity bands (§8).

Rounding convention: derived values round to operator-friendly numbers (1/2.5/5×10ᵏ grid, or tick/25-point grids); raw derivation shown alongside.

---

## 2. Product facts — GC → NQ

| Fact | GC | NQ | Notes |
|---|---|---|---|
| Root / exchange | GC / COMEX | **NQ / CME** | |
| Tick size / value | 0.10 / $10 | **0.25 / $5.00** | CME spec (H) |
| Contract multiplier | 100 oz | **$20/pt** | notional = 20 × index |
| Price (Jul 3) | 4,187.3 | **~29,950** | NQU26 (H) |
| Notional/contract | $418.7k | **$599k** | 1.43× GC — the "big" contract of the three |
| Ticks per 1% of price | 419 | **1,198** | NQ tick is **2.86× finer** (price-relative) — volume spreads across more levels |
| ATR(14) | $120 = 2.87% | **738 pts = 2.47%** (20d ADR 858 = 2.87%) | ATR% ≈ GC's → families agree |
| **ATR ratio (native units)** | 1× | **6.15×** | NQ movement thresholds ≈ GC's × 6.15 in points |
| ADV front-month | ~140k | **~435k** (410–460k) | triangulated (M) → **ratio 3.1×** |
| Feed-observed ADV (predicted) | 115k measured | **~355k** | 115k × 3.1 |
| RTH share | 46% | ~70% (L) | → **RTH-rate ratio ≈ 4.7×** |
| Avg print size | 1.63 | **1.54** (median 1; 2024 academic sample) | ≈ GC → percentile rules transfer nearly directly |
| Top-of-book/side | 1.8 avg | **~5–20** ("handful to low tens", qualitative) | thin book — depth family only 3–10× GC, unlike ES |
| Spread | 5.2 ticks | **1–2 ticks** | |
| Prints/day | ~65k | **~230k** (355k/1.54) | 3.5× event rate — watch alert spam + CPU |
| Sessions | 18:00–17:00 ET | same + **16:15–16:30 halt** | `extra_breaks=(("16:15","16:30"),)` |
| Contract months | G J M Q V Z (even) | **H M U Z**, expiry 3rd Friday | FND := expiry (cash-settled) |
| Options | OG + weeklies (live, Rithmic) | **LIVE via CBOE NDX chain, RTH-only** (§7) | thin vs SPX; votes only in RTH; QQQ escape hatch documented |

**ProductSpec values (WP8 `products/nq.py`):** `tick_size=0.25, tick_value=5.00, contract_multiplier=20, price_decimals=2, unit_label="index points", reference_price=29950.0` (refresh at soak start), quarterly third-Friday calendar (2026: Sep 18, Dec 18), CME equity hours with the 16:15 to 16:30 halt. *Also flagged: GC's own `reference_price=3400` is 23% stale, so refresh to ~4185 in WP8.*

✅ **BOTH REFRESHES ARE NOW DONE. D317, 2026-08-20, at soak start as this section booked it.** Measured from `public.minute_bars` at 19:23Z, `source='live'`: **NQU6 29294.25**, so the anchor is now **29300.0**, and GC's is **4585.0** after its 4185.0 went stale a second time. ⚠️ **NQ moves DOWN 2.2%**, which is the reason to read the number rather than assume a refresh raises it. The gold half is not the low-stakes item the parenthetical above implies: `_build_snapshot` (`nats_options_feed.py:1706`) **ships** the fallback spot labelled `"fallback"` instead of withholding it, so a dark chain prices every options analytic off it. The strike band is *not* exposed, because the retry loop refuses to seed a band from a fallback on purpose (`:1255-1258`).

## 3. NQ market stats used (with confidence)

| Stat | Value | Conf | Source |
|---|---|---|---|
| Price | ~29,950 | H | Yahoo/Barchart, Jul 3–6 |
| ADV (E-mini only) | 410–460k (5d/20d); secondary 500–600k | M | Barchart + CME notional cross-check — no clean 3-month print exists |
| ATR(14) | 737.6 pts (2.47%); 20d ADR 857.8 (2.87%) | M-H | Barchart |
| Avg print size | 1.54 (median 1) | M | arXiv LOB study — single day, Apr 2024 |
| Touch depth | "handful to low tens"/side | **L — numeric gap** | practitioner sources only; soak measures |
| RTH share | ~70% | L | generic equity-index claim |
| Options ADV | not found | — | gap; irrelevant until options enabled |

---

## 4. Master calibration — per indicator

Legend: **family** → rule used; **conf** H/M/L; *soak* → what measurement locks it.

### 4.1 SVI

| Field | GC | Family | Derivation | **NQ seed** | Conf |
|---|---|---|---|---|---|
| bucket_volume | 500 | ADV-fraction | 500/115k = **0.43% of ADV** → 0.0043 × 355k = 1,527 | **1500** | M |
| short_window / long_window | 10 / 50 | keep | bucket counts — volume clock self-normalizes | 10 / 50 | H |
| warm_up_buckets / directional_min_buckets | 20 / 5 | keep | counts | 20 / 5 | H |
| divergence_min_price_move | 0.10 (=1 tick) | tick-parity | minimum counter-move = 1 tick | **0.25** | H |
| regime/pressure/snr/chop thresholds | (defaults) | keep | normalized internals | defaults | M |
| cooldown_seconds | 120 | keep | time | 120 | H |

*Equivalent-time check:* GC bucket ≈ 6.3 min of average tape; NQ 1,500/355k ≈ 6.1 min — parity holds. Dead `for_nq()` preset said 3,000 (0.85% of ADV) — 2× the measured GC ratio; 1,500 follows the ratio. *Soak:* bucket-close rate ≈ GC's (~230/day); svi_alerts/day in 5–20 band.

### 4.2 Absorption

| Field | GC | Family | Derivation | **NQ seed** | Conf |
|---|---|---|---|---|---|
| trigger_volume | 50 | RTH-rate ⊖ level-fineness | rate ×4.7 → 235, but NQ's 2.86×-finer grid spreads volume across more levels → ÷2.86 → 82; geometric middle | **100** (band 75–250) | L→soak |
| confirmation_window_ms / cooldown_ms / accumulation_max_age_ms | 45000 / 30000 / 45000 | keep | time | unchanged | H |
| break_band_ticks | 5 (=$0.50 = 0.42% ATR) | ATR-fraction | 0.0042 × 738 = 3.1 pts = 12.4 ticks | **12** | M |
| hold_band_ticks | 3 (=$0.30 = 0.25% ATR) | ATR-fraction | 1.85 pts = 7.4 ticks | **8** | M |
| min_one_sided_ratio / sweep_ratio_threshold | 0.60 / 0.70 | keep | ratios | unchanged | H |
| sd_multiplier / volume_history_warm | 2.0 / 60 | keep | z-score / count | unchanged | H |
| sweep_min_volume | 100 | RTH-rate ⊖ fineness | 470 vs 164; dead preset 200 | **250** (band 150–450) | L→soak |
| measurement_windows_minutes | (5,10,15) | keep | time | unchanged | H |

*The level-fineness counterforce is NQ's defining trait:* 3.1× the volume spread across 2.86× the price levels means **per-level accumulation ≈ GC's** — which is why trigger seeds near GC's 50–100 despite 3× the tape. Your dead preset (200) is the upper band. GC events average 59 contracts (fire just above trigger); expect NQ ≈ 110–130 avg. *Soak:* absorption_events/day 10–40; sweep_events/day 10–40.

### 4.3 — (removed)

The buy/sell "programs" detector was retired from the project — no calibration, no soak parity target.

### 4.4 Concentration (3 construction sites keep per-site arg overrides)

| Field | GC | Family | Derivation | **NQ seed** | Conf |
|---|---|---|---|---|---|
| price_tolerance_ticks | 2 (=$0.20 = 0.0048% price) | price-fraction vs tick-parity | price-fraction → 1.44 pts = 5.75 ticks; tick-parity → 2. NQ's fast tape walks levels quickly — too tight misses the same meta-order | **4** (band 2–6) | L→soak |
| min_window_volume | 50 | RTH-rate ⊖ fineness | 235 vs 82 (zone widened to 4t partially compensates) | **150** (band 75–250) | L→soak |
| burst_timeout_seconds / window_seconds | 5.0 / 300.0 | keep | time | unchanged | H |
| price_anchor / close_on_opposite | "first" / true | keep | semantics | unchanged | H |

### 4.5 Large trades

| Field | GC | Family | Derivation | **NQ seed** | Conf |
|---|---|---|---|---|---|
| threshold_contracts | 20 | **percentile-of-tape** | GC 20 = **p99.75 of prints, 5.3% of volume**. NQ print CDF ≈ GC's (avg 1.54 vs 1.63) → p99.75 lands near 15–20; notional check: 15 × $599k = $9.0M ≈ GC 20 × $419k = $8.4M ✓ | **15** (band 10–25) | M→soak day 1 |
| recent_alert_limit | 10 | keep | UI count | 10 | H |
| followthrough_1m_threshold | 100 (≈1.1× avg 1-min vol) | RTH-rate | NQ avg 1-min ≈ 257 × 1.1 | **300** | M |
| followthrough_5m_threshold | 500 (≈1.1× avg 5-min vol) | RTH-rate | NQ avg 5-min ≈ 1,286 × 1.1 | **1500** | M |
| followthrough windows | 60 / 300 s | keep | time | unchanged | H |

*Lock rule:* ~~threshold := NQ print-size **p99.75**, cross-checked at ~5% volume share; alerts/day in **12–50** (GC=25; avg alert ≈ 2× threshold → expect ~30).~~

**SUPERSEDED 2026-08-17, D263. Both halves, and the second one cannot be met by any threshold.** The p99.75 half was already superseded by D162, which chose notional parity deliberately and says so in `nq-draft.yaml:44` ("NOT p99.75"); measured p99.75 is NQ 6 against the shipped 15. The **12-50 alerts/day band is now retired for large trades on ES and NQ**, measured rather than argued: the live rates are ES 88.4 and NQ 96.9 per day, out of band on both, while notional parity holds ($9.21M / $8.24M against GC's $8.10M) and rate parity between the two products holds. The reason no re-tune fixes it is that **a qualifying PRINT is not an ALERT** - ES runs about 4.5 prints per alert and NQ about 1.4 - so no print percentile maps to an alert rate on either product, and the three objectives cannot all hold at once. D162 spent the band to buy parity on its own record. Values unchanged; what is withdrawn is the band as an acceptance test for this indicator. Measurement: `docs/es-nq-calibration-measurements-2026-08-17.md`.

### 4.6 Liquidity heatmap

| Field | GC | Family | Derivation | **NQ seed** | Conf |
|---|---|---|---|---|---|
| depth_levels | 3000 | keep | whole-book sentinel (top-N levels per side) | **3000** | H |
| cluster_ticks | 20 (=$2 = 0.048% price) | **price-fraction** (your bucket rule) | 0.00048 × 29,950 = 14.4 pts = 57.5 ticks (ATR-alt: 49 — agrees) | **60** (=15 pts) | M |
| min_cluster_persistence_pct | 0.10 | keep | ratio | 0.10 | H |
| min_cluster_volume | 5 (≈2.8× avg touch) | depth-ratio | NQ touch ~3–10× GC's → 2.8 × ~5 | **15** (band 10–50) | **L→soak** |
| marker_threshold | 10 (≈5.5× avg touch) | depth-ratio | pulls/stacks scale with resting size | **30** (band 20–60; dead preset 60 = upper band) | **L→soak** |
| block_min_size | 20 (≈11× avg touch) | depth-ratio | single-level wall | **50** (band 30–100) | **L→soak** |
| top_n_per_side / hilo_* / frame/buffer | 8 / gold values / 100ms/60m | keep | counts/time | unchanged | H |
| naked_near_max_ticks | 200 (=$20 = 0.167 ATR) | ATR-fraction | 123 pts = 493 ticks | **500** (=125 pts) | M |
| near_max_ticks / medium_max_ticks | 100 / 300 (=0.083 / 0.25 ATR) | ATR-fraction | 61 / 185 pts | **250 / 750** | M |
| distance_clip_dollars | 200.0 (=1.67 ATR) | ATR-fraction | 1,233 pts | **1250.0** | M |
| verified_band_dollars | 50.0 (=0.42 ATR) | ATR-fraction | 310 pts | **300.0** | M |
| approach_ticks | 15 (=0.0125 ATR) | ATR-fraction | 9.2 pts | **40** | M |
| acceptance_min_volume | 150 | ADV-rate | ×3.1 ≈ 465 | **450** | L→soak |
| acceptance_max_beyond_ticks | 30 (=0.025 ATR) | ATR-fraction | 18.5 pts | **75** | M |
| s1_flip_min_volume | 20 | ADV-rate | ×3.1 | **60** | L→soak |
| tier_min_t1_distance_ticks | 30 (=0.025 ATR) | ATR-fraction | 18.5 pts | **75** | M |
| tier_front_run_ticks / strong | 2 / 3 | microstructure | fine ticks + fast tape → wider jump | **4 / 6** | M |
| regime_range_max_shift / breakout / trend | 2.0 / 5.0 / 3.0 | **verify units first** (§11) | if price units: ×6.15 | **12.5 / 30.0 / 17.5** (provisional) | L |
| all state-machine timers | gold values | keep | time/counts | unchanged | H |

*Depth-family note:* NQ's thin book means these thresholds stay within an order of magnitude of GC's (unlike ES) — but the NQ depth figure is **qualitative only** (no numeric public source exists). The soak's `bbo_quotes`/`mbp_snapshots` CDFs are the real source. Marker events persist to **`liquidity_dynamics`** (the legacy empty `liquidity_markers` table was dropped by the data sprint, 0017/AG-3) — measure marker parity from `liquidity_dynamics` rows.

### 4.7 Volume profile — all keep (scale-free)

`value_area_pct 0.70, max_hvns 9, hvn_prominence_pct 0.25, lvn_max_pct 0.40, naked_poc_lookback_sessions 10, developing_*` — percentages/counts/time; bins ride on spec tick_size. **H**.

### 4.8 Price regime (dollars → points; net displacement per window)

Measured GC anchors (60d): 5m p97.7/p99.7 · 10m p93.8/p99.2 · 15m p89.9/p98.4 · 30m p95.5/p98.7 · 1h p89.7/p95.7 · 4h p78.6/p91.2 · 8h p61.6/p86.3 · 12h p63.4/p87.2 · 24h p63.0/p85.5. Scale = native ATR ratio **6.15×**; soak re-anchors to the same percentiles. Closing check: NQ 24h trend = 655 pts ≈ 0.89× ATR — matches GC's rebalanced relationship ($105 trend ≈ 0.875× $120 ATR).

Seeding rule: drift rows kept; trend = own drift × GC gap ratio (1.5× 30m–4h, 55/30 at 8h, 1.75× 12h/24h); ≤15m drift = half the 30m drift, trend = 2×.

| Horizon | GC drift/trend ($) | **NQ seed (pts)** |
|---|---|---|
| 5m | 10 / 20 | **62.5 / 125** |
| 10m | 10 / 20 | **62.5 / 125** |
| 15m | 10 / 20 | **62.5 / 125** |
| 30m | 20 / 30 | **125 / 187.5** |
| 1h | 20 / 30 | **125 / 187.5** |
| 4h | 30 / 45 | **175 / 262.5** |
| 8h | 30 / 55 | **175 / 320** |
| 12h | 40 / 70 | **250 / 437.5** |
| 24h | 60 / 105 | **375 / 655** |

### 4.9 Reward floors (LLM gating — soak-review before any live briefs)

**Delta floors = p95 of |net delta| per timeframe** (GC's floors sit p93–p96 at every horizon). Interim seed = ×3.1 ADV ratio; lock = measured NQ p95 from `delta_metrics`. Returns floors ×6.15 ATR ratio.

| tf | GC delta (≈pctile) | **NQ seed** | GC returns $ (≈pctile) | **NQ seed pts** |
|---|---|---|---|---|
| 5m | 200 (p94) | **600** | 5.0 (p84) | **30** |
| 10m | 400 (p96) | **1250** | 10.0 (p92) | **60** |
| 15m | 500 (p96) | **1500** | 12.5 (p93) | **75** |
| 30m | 600 (p95) | **1750** | 15.0 (p89) | **90** |
| 1h | 800 (p94) | **2500** | 20.0 (p87) | **125** |
| 4h | 1600 (p95) | **5000** | 40.0 (p83) | **250** |
| 8h | 1600 (p93) | **5000** | 40.0 (p70) | **250** |

`flow_absorption` mirrors the 5m/10m rungs: `delta_threshold_5m: 600, returns_floor_5m_points: 30.0, delta_threshold_10m: 1250, returns_floor_10m_points: 60.0, ft_returns_floor_points: 30.0`; fill/grace/cooldown fields unchanged.

### 4.10 Bias tracker

GC tolerance $0.50 = 5 ticks = **0.42% ATR = 1× avg spread**. NQ ATR-frame: 0.0042 × 738 = 3.1 pts = 12.4 ticks. Spread-frame would say 1–2 ticks (NQ spread is tight) — but the tolerance matches *signal levels* to *absorption levels*, a volatility-relative question, not a queue question. **Seed: `price_tolerance_ticks: 12`** (=3.0 pts). M.

### 4.11 COB ladder (`CobConfig` — gold-tuned dataclass defaults, no preset exists)

| Field | GC | Family | **NQ seed** |
|---|---|---|---|
| bin_dollars | 2.0 (≡ cluster width) | couple to cluster_ticks | **15.0** (60 ticks) |
| ladder_window_dollars | 25.0 (12.5 bins) | bin-count parity | **200.0** (~13 bins) |
| block_window_dollars | 100.0 (=0.83 ATR) | ATR-fraction | **600.0** |
| verified_band_dollars | 50.0 (=0.42 ATR) | ATR-fraction | **300.0** |
| block_min_size / max_blocks | 20 / 5 | tie to heatmap block family / keep | **50** / 5 |

`TierConfig` mirrors: `block_min_size 50, min_t1_distance_ticks 75, front_run 4/6, verified_band_dollars 300.0`; multipliers/ages keep.

### 4.12 Iceberg — all keep (structural). H.

---

## 5. Killzones (equity session remap — identical to the ES map)

NQ trades the same equity-session rhythm as ES; one map serves both. Source timezone stays fixed UTC+2 (SAST, no DST — same convention/caveat as GC today: US DST shifts ET-anchored events ±1h in winter).

| Window | UTC+2 | ET anchor | Rationale |
|---|---|---|---|
| GLOBEX_OPEN | 00:00–00:30 | 18:00 reopen | overnight positioning |
| ASIA1 | 02:00–02:40 | Tokyo open (09:00 JST) | Nikkei/tech correlation |
| ASIA2 | 03:30–04:10 | China/HK open (09:30 CST) | Asia risk tone |
| EU1 | 09:00–09:45 | EU cash open (09:00 CET) | |
| EU2 | 10:00–10:30 | follow-through | |
| US_DATA | 14:25–15:00 | 08:30 ET data | CPI/NFP/claims |
| NY1 | 15:25–16:15 | **09:30 cash open** + first 45m | the dominant NQ window |
| NY2 | 16:25–17:00 | 10:00 data + first-hour close | |
| EU_CLOSE | 17:20–17:50 | EU cash close | rebalance flows |
| NY3 | 19:00–19:40 | 13:00 ET | auctions, lunch pivot |
| NY4 | 20:30–21:00 | 14:00–15:00 ET | FOMC slot, afternoon trend |
| NY_CLOSE | 21:30–22:15 | **15:30–16:15 close ramp** | MOC, settle, 16:15 halt |

Dropped from GC: ASIA3 (Shanghai gold), LON3/LON4 (London fixes), NY6/NY7 (post-COMEX-settle). Mis-windowing costs broadcast cadence only; refine from measured hourly shape. *NQ note:* mega-cap earnings (after 16:00 ET, ~8 nights/quarter) move NQ violently outside every window — consider a future `EARNINGS` window or accept off-cadence coverage.

## 6. Keep-as-is registry — identical classes to ES

Z-scored/normalized (sd_multiplier, SVI regime internals) · ratios/percentages (value-area, persistence, gates) · counts (windows, top-N, limits) · durations (all `*_seconds/_ms` — with the §11 caveat that NQ's 3.5× event rate may warrant cooldown raises if spam persists after trigger fixes) · `depth_levels 3000` sentinel.

## 7. Options dimension — LIVE via CBOE NDX chain, RTH-only (`features.options: true`)

**Source** (implementation plan decision 9 / WP7b): CBOE delayed-quotes JSON for `_NDX` — per-leg bid/ask/last/volume/**OI**/IV/greeks, ~15-min delay — polled every 10 min **during RTH only** (NDX options trade 09:30–16:15 ET; no GTH session exists) and **basis-translated to NQ points in the adapter** (0/1-DTE ATM parity at payload timestamp vs own NQ price history; basis ≈ **70–140 pts** mid-cycle — untranslated walls would be off by multiple strike widths). Vendor greeks pass through; per-leg OI feeds real `volume_oi_ratio`.

**The two NQ-specific constraints (baked into skills, pack §4):**
1. **RTH-only:** the options dimension VOTES only during RTH; overnight the last map is carried as *frozen structural context*, explicitly labeled, never fresh evidence.
2. **Thin OI:** NDX runs 1–2 orders of magnitude below SPX; expect `volume_fallback` walls and low `oi_coverage` more often — the engine's existing coverage machinery is load-bearing here, and the **QQQ `ratio`-proxy mode is the documented escape hatch** if the soak shows walls too noisy to trust (practitioners already prefer QQQ as the Nasdaq gamma proxy).

| Parameter | Value | Rationale / conf |
|---|---|---|
| underlying / endpoint | `_NDX` (CBOE NDX only — do NOT conflate with Nasdaq-listed NDXP) | operator direction; venue nuance flagged (M) |
| strike band | ±4% of forward ≈ **±1,200 pts** | mirrors GC/ES band logic (M) |
| max DTE | **45** | (M) |
| poll cadence | **10 min, RTH-gated ±15 min** | no data outside RTH anyway (H) |
| is_weekly rule | expiry ≠ 3rd-Friday AM monthly | M–F weeklies PM-settled since 2022 (H) |
| UOA capability | BLOCK_TRADE / SHORT_DATED_OTM / VOLUME_SPIKE via CME options-on-futures prints (Rithmic tap); disabled until symbology probe (features.uoa) | Rithmic CME tap, GC UOA pipeline reused (§5.7 correction) |
| `uoa.futures_adv_seed` | 435000 | (M) |
| `uoa.options_adv_seed_per_strike` | **50** | old 100 was NDX-chain volume for the snapshot adapter; CME print stream far thinner; ADVFetcher 5-day baseline supersedes in soak (L) |
| `uoa.block_premium_usd` | min 150000 / extreme 3000000 | NQ option ≈ $599K/contract (29950×20); CME print premiums, not NDX-scale (L) |
| `options_policy.strike_band_dollars` | **1200.0** | the ±4% band in points (M) |
| WP7c enrichment | `zero_delta` + `net_vanna` + `net_charm` (per DTE bucket), tenor-matched FRED rates, profile grid 0.5–1.5× spot | gflows port (MIT); RTH-frozen overnight like the rest of the map (M) |

**Soak checks (adds to §8):** (a) basis audit (error ≤ ~10 pts — NDX basis is big and decays fast into roll); (b) `oi_coverage` / `gex_basis` distribution — **if `volume_fallback` >50% of RTH snapshots, escalate the QQQ ratio-mode decision**; (c) pin-rate audit at Friday closes; (d) overnight-freeze behavior — confirm the frozen map renders labeled, not fresh; (e) UOA spike rate (expect LOW on thin NDX — the severity floor may need lowering, opposite of ES).

## 8. Observe-soak calibration harness

**Prereqs:** WP0–WP8 landed; profile `nq-draft.yaml` (`mode: observe`, **options ON via CBOE NDX**, WP7b); bridge env gains NQ additively (`RITHMIC_INSTRUMENTS=GCQ6:COMEX,ESU6:CME,NQU6:CME` — one shared bridge, implementation plan decision 11); `OPTIONS_PROVIDER=cboe` + `CBOE_BASE_URL` set; ≥10 trading days default (hard floor: max(5 consecutive in-band days, 2 Fridays) — day-1 backfill note below).

**Start gate (added 2026-08-20).** Identical to ES and stated in full at `docs/es-calibration-plan.md` section 8; it binds both products because they share the bridge and the same three live-only measurements. In short: the soak clock does not start while live tick and depth persistence is dark, `public.trades` looks healthy anyway because backfill fills it forward, and the honest check is `max(ts) filter (where source = 'live')` on `public.trades` together with `max(ts)` on `public.bbo_quotes`, which has no backfill path. Measured 2026-08-20 02:40Z, both were last written `2026-08-19 01:20:2xZ` while backfill had reached `02:02Z` the next day. ✅ Measurements 1 and 3 were not gated and are now **done, 2026-08-20, D289**, off `minute_bars`; 4 was already done (D262). 3 is measured but deliberately not applied, see below. The live-only remainder is 2, 5, and 6. ✅ **The gate PASSED at 2026-08-20 12:38:05Z and the clock started that day**, so this paragraph's old closing clause, that the clock had not started, is superseded. NQ's per-day counts are logged in the shared **soak-day ledger** in `docs/es-calibration-plan.md` section 8, which carries both daily commands, the earliest close of **2026-08-28**, and the reason 2026-08-20 itself is a partial day that does not count.

**Day-1 backfill lock (Rithmic bar history, existing orchestrator):** measurements 1 and 3 need no wall-clock — the deep bar backfill at first boot measures ADV/session-shape and the move CDFs from months of history immediately, replacing the triangulated ADV (410–460k, §11 risk 3) and the L-confidence RTH share with feed-observed values. If the bridge's bar history carries bid/ask volume splits (implementer: verify the field), measurement 4's |delta| p95 floors join the day-1 set. Everything else is live-only by nature: the book CDFs (no vendor history for depth exists — and NQ's depth trio is the least-grounded set in this doc), alert-rate parity (outputs of the running stateful detectors), and the options-side audits (snapshot source — history accumulates only once our poller runs; NDX pin/coverage checks need actual Fridays). **The soak is validation wall-clock, not data-collection wall-clock.**

**Measurements (same SQL as the GC baseline, `instrument LIKE 'NQ%'` — canonical query shapes: `docs/calibration-guide.md` §4.1; shapes normative, verify column spellings once before first run):**
1. **ADV + session shape** — daily `sum(volume)`, ET-hour shares (`minute_bars`) → confirms the 355k prediction, refines killzones + RTH-rate family. ✅ **DONE 2026-08-20, D289, and it CLOSES §11 risk 3.** ADV **532,806**/day over 36 full sessions (2026-06-15 to 08-20; days of 1,200+ bars, dropping Sunday 359-bar reopens and holiday half days), median 524,744, sd 99,668. The seed of 435,000 is **22.5% low**, and the measured value lands inside the *secondary* 500–600k band that §7 recorded and discounted rather than the triangulated 410–460k. Session shape: RTH 09–16 ET **79.3%**, peak hour 10 = 17.17%, close 15+16 = 14.2%, overnight 18–23 = **8.3%**. Against ES (85.7% RTH, 20.7% close, 4.1% overnight) NQ is materially more overnight-weighted and less close-weighted, which is a killzone input. ⚠️ **The 95-day window in the canonical SQL is wrong here**: NQU6 only became front month mid-June, so use 2026-06-15 forward. And `uoa.futures_adv_seed` is dead config that cannot absorb this number, see D289.
2. **Print CDF**: `trades.volume` percentiles; ~~**lock `threshold_contracts` := p99.75**, cross-check ~5% volume share~~. 🔴 **THE LOCK RULE IS SUPERSEDED, D291.** D162/#143 ruled the live rule to be **notional parity to GC**, not the percentile, and `tests/test_es_nq_products.py::test_es_print_threshold_shares_nqs_notional_parity_family` pins NQ at **15** so a re-derivation off the percentile label fails loudly. Measured live-only, NQ p99.75 is **6**, so the old instruction would cut the shipped value by 60% in the more-active direction and redden that test. Take the percentile as a descriptive statistic and for the volume-share cross-check; do not lock on it. Reasoning in full: `docs/es-calibration-plan.md` §8 measurement 2. 🛑 **AND FILTER `source = 'live'`. Measured 2026-08-20, D291**, and NQ is the product this hurts most. `backfill_vp` rows are per-interval aggregates, not prints: NQU6 averages **5.82** contracts per backfill row against **1.09** live, with a maximum of 710 against a live maximum of 475. Live-only against pooled over 2026-08-11..08-19: p99 3→7, **p99.75 6→17**, p99.9 10→25, so a pooled read inflates the NQ lock by **183%**, the largest distortion of the three products. Full table and the reason it recurs on this particular percentile: `docs/es-calibration-plan.md` §8 measurement 2 and D162/#143. The same filter binds measurement 6's volume-share cross-check.
3. **Move CDFs** — per-horizon |close-close| percentiles; ~~**lock price_regime** at GC's percentile anchors (§4.8)~~, returns floors at §4.9. 🔴 **THE §4.8 INSTRUCTION IS SUPERSEDED AND FOLLOWING IT WOULD REVERT A RULED DECISION. Corrected 2026-08-20, D289**, in full in `docs/es-calibration-plan.md` §8 measurement 3. Lock against **D118's tapered schedule** (drift p85@5m → p63@24h, trend p96@5m → p86.5@24h, log2-interpolated, each product off its own CDF), with **D140** confirming the p85 short end stays. ✅ **MEASURED 2026-08-20 under that taper and NOT applied** (D289, operator decision, because lowering these rungs makes the system more active): clean post-roll window gives NQ 5m **29.3/53.8**, 10m **37.8/68.8**, 15m **44.3/81.0**, 30m **58.3/106.8**, 1h **77.3/143.5**, 4h **138.8/253.5**, 8h **194.5/358.3**, 12h **250.1/416.5**, 24h **352.3/617.0**, against a deployed ladder 14–19% higher at the short end and 4–11% higher at the long end. D118's own 2026-03-30..07-28 window is mostly pre-roll for NQU6 (232/199/306 bars per day in Mar/Apr/May against ~1,020 in Jun/Jul), which inflates a bar-count-lag move CDF most at short horizons.
4. **|Delta| CDFs** — `delta_metrics` p95 per tf; **lock delta floors := p95**. ✅ **DONE 2026-08-17, D262**: measured and applied, NQ 5m/10m/15m/30m/1h/4h/8h := 324/469/583/812/1189/2203/2734. The shipped values had been 1.8x to 2.7x their own p95.
5. **Book stats**: spread + L1 CDFs (`bbo_quotes`), ~~resting-level CDFs (`mbp_snapshots`)~~; **re-derive min_cluster_volume / marker_threshold / block_min_size**: this is the only numeric source for NQ depth that will exist. 🔀 **SPLITS IN TWO, D291.** ✅ The **L1 half is takeable off stored history now**, not live-only: `public.bbo_quotes` carries **13.4M NQU6 quotes inside RTH** in a single six-day window and 211M rows overall back to 2026-07-08. ⛔ The **`mbp_snapshots` half cannot be taken at all**, because that table is dead: 2,045 rows in total, all stamped 2026-07-08. Since this line calls it "the only numeric source for NQ depth that will exist", that sentence is now false and the gap is real. Open item for the operator, reasoning in `docs/es-calibration-plan.md` §8 measurement 5. ⚠️ Measure RTH, not "recent".
6. **Alert-rate parity** (0.5×-2× GC/day): absorption 10-40 · ~~large trades 12-50~~ (**RETIRED 2026-08-17, D263**: see the §4.5 lock-rule note; the values stand on notional parity and no threshold can satisfy the band, because a qualifying print is not an alert) · svi 5-20 · sweeps 10-40. Out-of-band → adjust that indicator's L-flagged trigger, re-observe 2-3 days. NQ-specific: if multiple indicators run hot simultaneously, suspect the RTH-rate ratio (measured, not 4.7×) before touching individual triggers. 🔴 **THE ABSOLUTE BANDS ARE STALE AND THE ABSORPTION ONE MISREADS NQ. Re-derived 2026-08-20, D291.** The band's definition is 0.5x to 2x GC/day; measured over 2026-08-13..08-19 GC runs **absorption 10.8, svi 10.0, sweeps 19.8**, so the absorption band is **5.4-21.6**, not 10-40. ⚠️ **NQ absorption measures 9.8/day, which fails the stale bracket and passes the real band**, and this document's own remedy for out-of-band is to adjust that indicator's trigger, so reading the bracket would buy a more-active threshold change for a product that is in band. ✅ **CURRENT READING: NQ absorption 9.8 · svi 12.7 · sweeps 19.2, all three in band** (ES 17.3 / 6.7 / 23.0, also all in band). Acceptance still needs 5 consecutive days with detectors running, which is wall-clock and cannot come from stored history.

**Acceptance to `status: calibrated`:** all six measurements taken; every L seed replaced by a measured value; rates in-band 5 consecutive days; killzones reviewed; ~~`reference_price` refreshed~~ ✅ **`reference_price` refreshed, D317, 2026-08-20** (NQ 29950.0 → 29300.0; see §2).

## 9. Resulting `config/templates/nq-draft.yaml`

**Assembly rule (no-Fable):** the final template file = the fenced YAML below **plus** the extended-fields / `cob` / `tier` paragraphs after it — all normative; merge into ONE file at WP8. The options sections below are LIVE (§7, decision 9) — treat any "deferred" remnant anywhere as stale and stop-and-surface.

```yaml
meta: { id: nq-draft, product: NQ, status: draft, calibrated: null }
# Derivation key: [family; GC anchor; confidence H/M/L]. L = must re-measure in soak (§8).

absorption:
  trigger_volume: 100            # [RTH-rate x4.7 vs level-fineness /2.86; GC 50; L band 75-250]
  confirmation_window_ms: 45000  # [time; H]
  cooldown_ms: 30000             # [time; H]
  sweep_min_volume: 250          # [same forces; GC 100, dead preset 200; L band 150-450]
  break_band_ticks: 12           # [ATR 0.42% -> 3.1 pts; GC 5t=$0.50; M]
  hold_band_ticks: 8             # [ATR 0.25% -> 1.85 pts; GC 3t; M]

flow_absorption:
  delta_threshold_5m: 600        # [p95 |delta| rule, interim ADV x3.1; GC 200; M]
  returns_floor_5m_points: 30.0  # [ATR x6.15; GC 5.0; M]
  delta_threshold_10m: 1250      # [GC 400; M]
  returns_floor_10m_points: 60.0 # [GC 10.0; M]
  ft_returns_floor_points: 30.0  # [GC 5.0; M]
  min_window_fill_pct: 0.5       # [ratio; H]
  ft_resolve_grace_s: 60.0       # [time; H]
  cooldown_5m_s: 300.0           # [time; H]
  cooldown_10m_s: 600.0          # [time; H]

concentration:
  burst_timeout_seconds: 5.0     # [time; H]
  price_tolerance_ticks: 4       # [price-fraction 5.75t vs tick-parity 2t; GC 2; L band 2-6]
  window_seconds: 300.0          # [time; H]
  min_window_volume: 150         # [rate vs fineness; GC 50; L band 75-250]

svi:
  bucket_volume: 1500            # [0.43% of ADV, measured; GC 500, dead preset 3000; M]
  short_window: 10
  long_window: 50
  warm_up_buckets: 20
  directional_min_buckets: 5
  divergence_min_price_move: 0.25  # [1 tick; H]

large_trades:
  threshold_contracts: 15        # [p99.75-of-prints; NQ print CDF ~= GC's; notional ~$9M ~= GC $8.4M; M band 10-25]
  recent_alert_limit: 10
  followthrough_1m_threshold: 300    # [1.1x avg 1-min vol 257; GC 100; M]
  followthrough_5m_threshold: 1500   # [1.1x avg 5-min vol 1286; GC 500; M]
  followthrough_1m_window_seconds: 60.0
  followthrough_5m_window_seconds: 300.0

heatmap:
  depth_levels: 3000             # [whole-book sentinel; H]
  cluster_ticks: 60              # [price-fraction 0.048% -> 15 pts (ATR agrees: 49t); GC 20t=$2; M]
  min_cluster_persistence_pct: 0.10
  min_cluster_volume: 15         # [depth-ratio ~3x GC touch; L band 10-50; preset 150 stale-high]
  marker_threshold: 30           # [depth-ratio; GC 10; L band 20-60; preset 60 = upper band]
  distance_clip_dollars: 1250.0  # [1.67 ATR; GC $200; M]
  top_n_per_side: 8
  hilo_enabled: true
  naked_near_max_ticks: 500      # [0.167 ATR = 125 pts; GC 200t=$20; M]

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
  block_premium_usd: { min: 150000, extreme: 3000000 }   # [NQ option ≈ $599K/contract (29950×20); CME print premiums, not NDX-scale (§7/B.6.2); L, soak-locked]
  short_dated: { max_dte: 2, max_delta: 0.30, min_contracts: 10 }
  futures_adv_seed: 435000       # [triangulated (§7); M]
  options_adv_seed_per_strike: 50    # [old 100 was NDX-chain volume for the snapshot adapter; CME print stream far thinner (§7/B.6.2); ADVFetcher 5-day baseline supersedes in soak; L]

options_policy:                  # LIVE (§7 parameter table)
  strike_band_dollars: 1200.0    # [±4% of forward (§7); M]
  max_days_to_expiry: 45         # [§7]
  weekly_max_days_to_expiry: 14

options_engine:
  fetch_interval_min: 10         # [§7 — RTH-gated ±15min by the spec's rth_only; GC omits → default 30]

killzones:
  source_tz: "+02:00"
  windows:                       # §5 — equity remap (same as ES)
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

price_regime:                    # [ATR x6.15, percentile-anchored (soak re-anchors); M — 2026-07-11 rebalance]
  "5m":  { drift: 62.5, trend: 125.0 }
  "10m": { drift: 62.5, trend: 125.0 }
  "15m": { drift: 62.5, trend: 125.0 }
  "30m": { drift: 125.0, trend: 187.5 }
  "1h":  { drift: 125.0, trend: 187.5 }
  "4h":  { drift: 175.0, trend: 262.5 }
  "8h":  { drift: 175.0, trend: 320.0 }
  "12h": { drift: 250.0, trend: 437.5 }
  "24h": { drift: 375.0, trend: 655.0 }

vol_regime:                      # [matched-anchor GC ladder x6.15; soak re-anchors at GC percentiles; M — NEW 2026-07-11]
  "5m":  { elevated: 90.0, expanded: 170.0 }
  "10m": { elevated: 90.0, expanded: 170.0 }
  "15m": { elevated: 90.0, expanded: 170.0 }
  "30m": { elevated: 185.0, expanded: 275.0 }
  "1h":  { elevated: 185.0, expanded: 275.0 }
  "4h":  { elevated: 340.0, expanded: 430.0 }
  "8h":  { elevated: 340.0, expanded: 525.0 }
  "12h": { elevated: 460.0, expanded: 645.0 }
  "24h": { elevated: 705.0, expanded: 985.0 }

reward_floors:
  delta:          { 5m: 600, 10m: 1250, 15m: 1500, 30m: 1750, 1h: 2500, 4h: 5000, 8h: 5000 }   # [p95 rule; M]
  returns_points: { 5m: 30.0, 10m: 60.0, 15m: 75.0, 30m: 90.0, 1h: 125.0, 4h: 250.0, 8h: 250.0 } # [ATR x6.15; M]

bias_tracker:
  price_tolerance_ticks: 12      # [0.42% ATR = 3.1 pts; GC 5t=$0.50; M]

ai:
  skills:
    macro: skills/nq/market_macro.md      # WP4 builds FULL content from prompt-pack §6–§8 (not stubs)
    trader: skills/nq/trader_expert.md
    options: skills/nq/options_flow.md
  brief_title: "NASDAQ 100 MARKET BRIEF"
  daily_brief_title: "NASDAQ 100 DAILY BRIEF"
```

**Template-schema deltas required (same WP2 feedback as the ES doc):** `absorption.{break_band_ticks, hold_band_ticks, sweep_min_volume}`, `svi.divergence_min_price_move`, heatmap extended fields, and new `cob`/`tier` sections — the dataclass defaults for these are gold-tuned, so NQ must override them. Heatmap extended values: `block_min_size: 50, near_max_ticks: 250, medium_max_ticks: 750, verified_band_dollars: 300.0, approach_ticks: 40, acceptance_min_volume: 450, acceptance_max_beyond_ticks: 75, s1_flip_min_volume: 60, tier_min_t1_distance_ticks: 75, tier_front_run_ticks: 4, tier_strong_front_run_ticks: 6` · `cob: { ladder_window_dollars: 200.0, bin_dollars: 15.0, block_min_size: 50, block_window_dollars: 600.0, verified_band_dollars: 300.0 }` · `tier: { block_min_size: 50, min_t1_distance_ticks: 75, front_run_ticks: 4, strong_front_run_ticks: 6, verified_band_dollars: 300.0 }` — the standalone `tier:` section feeding `TierConfig`, distinct from the `heatmap.tier_*` fields above (review finding: previously unwritten).

## 10. Profile + deployment

```yaml
# config/profiles/nq-draft.yaml
meta: { id: nq-draft, description: "NQ observation soak - options first-class via CBOE NDX, broadcasts suppressed" }
instances:
  - instance_id: nq
    product: NQ
    template: config/templates/nq-draft.yaml
    mode: observe
    delivery:                      # slim map (implementation plan decision 13/A.6);
      chat_id: "0"                 # ids assigned when the operator's supergroup/topics exist
      tag_messages: true
      threads: { briefs: 0, signals: 0 }
    features: { options: true, news: "off", cross_context: [ES] }  # decisions 9/14/15 — no fetch; briefs read the DB news store (WP5); quote "off" (bare off = YAML False)
```
Bridge env (no code, additive — one shared bridge): `RITHMIC_INSTRUMENTS=GCQ6:COMEX,ESU6:CME,NQU6:CME`, `RITHMIC_FRONT_MONTH_TRACK=GC:COMEX,ES:CME,NQ:CME`. Options env: `OPTIONS_PROVIDER=cboe`, `CBOE_BASE_URL=https://cdn.cboe.com/api/global` (or paid same-shape endpoint; ToS acknowledgment is the operator's — implementation plan R6). Synthetic smoke first: `FEED_MODE=synthetic BOOKSMART_PROFILE=config/profiles/nq-draft.yaml python -m booksmart`.

**Deployment — shared spine (implementation plan decision 11/A.5):** NQ runs as a third process on the ONE existing stack — same DB (`booksmart`, instrument-keyed rows), same NATS (4222), same bridge (additive env above), own bot token, per-container resource limits. No new data root, DB, ports, or compose project — the earlier `booksmart_nq` full-stack isolation is WITHDRAWN. NQ news role: **"off"** — no fetch; NQ briefs read the DB news store (`booksmart_data.news_items`, WP5) populated by GC/ES, whose broadcasts are insert-wins arbitrated so the shared topic never duplicates (decision 14). NQ briefs carry the ES sibling block (WP7d).

## 11. Risks & open questions

1. **NQ depth has NO numeric public source** — the depth-family seeds (cluster/marker/block) rest on "handful to low tens"; the soak's book CDFs are the first real data. Symptom of misset: empty/spammed key-levels panel.
2. **3.5× event rate** (~230k prints/day) — CPU load and alert spam are NQ-specific risks; if spam persists after trigger fixes, cooldowns are the sanctioned second lever.
3. **ADV is triangulated** (410–460k; secondary sources say 500–600k) — a +30% true ADV shifts every ADV-family seed; harness measures it day 1.
4. **heatmap regime_*_shift units unverified** — confirm in code before trusting the ×6.15 provisional values.
5. **RTH share ~70% is low-confidence** — RTH-rate family ±20%.
6. **Fast-tape state machines** — NQ momentum bursts may expire absorption candidates (45s window) faster than GC's rhythm; watch candidate-expiry ratios in soak logs before touching window lengths.
7. **Killzones are hypotheses**; mega-cap earnings nights are un-windowed (see §5 note).
8. **16:15–16:30 halt interaction** — watch stuck candidates around 16:15, as on ES.
9. **Micro-migration** — MNQ volume dwarfs NQ in contract count; if institutional flow keeps shifting, print-size percentiles may drift regime-fast; re-run the print CDF monthly during early live.

10. **Options vendor/licensing** — free CBOE endpoint ToS bars automation (operator acceptance or paid same-shape swap). Implementation plan R6.
11. **NDX wall trust** — thin OI means volume-built walls will be common; the soak's coverage audit decides whether NDX walls are tradeable structure or the QQQ ratio-mode gets built.
12. **Basis estimator** — NDX basis is large (70–140 pts) and roll-sensitive; parity-leg failure degrades safely (engine skips) but the basis audit is mandatory before walls are trusted.
13. **15-min delayed, RTH-frozen map** — structure fine intraday; overnight the map is yesterday's; skills carry both caveats verbatim.

## 12. Prompt pack (verbatim text source — do not author at implementation time)

All NQ prompt-surface text is FINAL in **`docs/prompt-pack.md`** (NQ columns): the nine persona strings + frame (§2), the shared-specialist token values (§5), the full build specs for `skills/nq/{market_macro,trader_expert,options_flow}.md` (§6–§8, including rewritten exemplar numerics and the options-FIRST-CLASS posture per §4), and the cross-market context block (§10, WP7d — NQ's sibling is ES). The implementer copies exactly; any OLD-string mismatch is a stop-and-surface, never an improvised fix.

**Numeric-sync obligation (pack §3):** these prose constants live inside NQ skill text and MUST equal this doc's template values — same-commit updates when a soak-lock changes them: grid `15-point / 60-tick` (cluster_ticks 60) · tolerance/stop quantum `12 ticks (3.0 points)` (bias tolerance) · archetype-D bar `> 125 points/30m` (price_regime 30m drift) · print threshold `15` + follow-through `300/1m, 1500/5m` · block default `50` · T1 near-band `18.75 points / >=75-tick` · front-run `4/6` · `trigger_volume=100` · svi bucket `1500`.

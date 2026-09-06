# Leg A-specialists: is the shared specialist prose still true of the code?

**Leg:** A-specialists of `tasks/ai-prompt-refresh-2026-09-06.md`.
**Commit under review:** `76d6847e`. Every `file:line` below resolves with
`git show 76d6847e:<path>`.
**HEAD drift check:** `git diff --stat 76d6847e..HEAD -- skills/ src/booksmart/ai/
src/booksmart/indicators/ config/templates/ tests/ai/` returned **empty** (HEAD was `6acff58c`
when this leg ran), so every citation resolves identically in the working copy.
**Read-only.** This file is the only write.

**Subjects:** the six shared prompts under `skills/specialists/` (`wc -l`: `svi.md` 186,
`liquidity.md` 480, `large_trades.md` 163, `options.md` 165, `cumulative_delta.md` 120,
`volume_profile.md` 113 = 1,227 lines), judged against `src/booksmart/ai/specialists/`
(`adapters.py`, `fusion.py`, `registry.py`, `runtime.py`), `src/booksmart/ai/prompt_builder.py`,
`src/booksmart/ai/context_engine.py`, the indicator each file describes, and
`config/templates/{gc-default,es-draft,nq-draft}.yaml`.

**Counts:** 41 claims judged — **17 stale**, **22 true**, **2 unverifiable**.

**Where the gate sits, and why the prose still matters.**
`src/booksmart/config.py:241` is `specialist_enabled: bool = False  # env: AI_SPECIALIST_ENABLED`;
enforced at two call sites, `orchestrator.py:2503` and `orchestrator.py:2833`, both
`if not load_ai_config().specialist_enabled: return None`, with the 2026-07-30 operator ruling in
the comment at `orchestrator.py:2828-2830`; the startup probe is skipped at `main.py:3370-3372`.
So no specialist call fires today. Two things keep this leg live anyway. First, `skills/` is a live
bind mount read once at process start, so a token that fails to resolve raises
`ValueError` (`prompt_builder.py:320-323`) and a missing file raises `FileNotFoundError`
(`prompt_builder.py:345`) at the next restart, gate or no gate. Second, the whole point of the
refresh is to decide what the prose should say when the gate opens.

---

## 1. Token table

Machinery: `_SPECIALIST_PROSE_TOKENS` (`prompt_builder.py:165-215`) is a static per-root dict;
`_build_skill_tokens` (`prompt_builder.py:277-296`) copies it and then adds four **computed**
tokens off the resolved template. `_substitute_skill_tokens` (`prompt_builder.py:312-324`) raises
on any token left unresolved, so there is no half-filled prompt.

Established by
`grep -oEn "\{\{[a-z_]+\}\}" skills/specialists/*.md` (22 hits, 15 distinct tokens).

| file:line | token | source file:line | GC | ES | NQ |
|---|---|---|---|---|---|
| `large_trades.md:2`, `cumulative_delta.md:2` | `{{cd_instrument}}` | `prompt_builder.py:167,183,200` | `CME gold, GC` | `CME E-mini S&P 500, ES` | `CME E-mini Nasdaq-100, NQ` |
| `volume_profile.md:2`, `svi.md:2`, `liquidity.md:208` | `{{vp_product}}` | `prompt_builder.py:168,184,201` | `gold futures (GC)` | `E-mini S&P 500 futures (ES)` | `E-mini Nasdaq-100 futures (NQ)` |
| `volume_profile.md:16` | `{{vp_grid}}` | `prompt_builder.py:169-170,185-186,202-203` | bars `$1.00 / 10 ticks`, clusters `$2.00 / 20 ticks` | bars `1.00 point / 4 ticks`, clusters `4.0 points / 16 ticks` | bars `5.00 points / 20 ticks`, clusters `15.0 points / 60 ticks` |
| `liquidity.md:2` | `{{liq_instrument}}` | `prompt_builder.py:171,187,204` | `GC\ngold futures, Rithmic feed` | `ES E-mini S&P 500 futures, Rithmic feed` | `NQ E-mini Nasdaq-100 futures, Rithmic feed` |
| `liquidity.md:42` | `{{obi_note}}` | `prompt_builder.py:173,189,206` | `GC is a **large-tick** instrument,` | `ES is a **thick-queue, large-tick** instrument,` | `NQ's book is thin and fine-ticked — the ratio is noisier here,` |
| `svi.md:34` | `{{svi_dmin_note}}` | `prompt_builder.py:172,188,205` | `= 5 on GC, the template value` | `= 5 on ES, …` | `= 5 on NQ, …` |
| `svi.md:163` | `{{svi_session_note}}` | `prompt_builder.py:128-149` | `_GC_SVI_SESSION_NOTE` (6 lines) | `_ES_SVI_SESSION_NOTE` | `_NQ_SVI_SESSION_NOTE` |
| `liquidity.md:373` | `{{liq_feed_note}}` | `prompt_builder.py:152-160` | `_GC_LIQ_FEED_NOTE` (3 lines) | `_ES_LIQ_FEED_NOTE` | `_NQ_LIQ_FEED_NOTE` |
| `options.md:2` | `{{opt_surface}}` | `prompt_builder.py:174,190,207` | `gold (GC)` | `E-mini S&P 500 (ES)` | `E-mini Nasdaq-100 (NQ)` |
| `options.md:102` | `{{opt_root_note}}` | `prompt_builder.py:175-176,191-192,208-209` | `GC SINGLE-ROOT (multiplier 100)…` | `SPX INDEX options…` | `NDX INDEX options — thin OI…` |
| `options.md:102` | `{{opt_discount_note}}` | `prompt_builder.py:177,193-194,210` | `Carry a STANDING single-root discount;` | `No single-root discount applies…` | `Carry a STANDING thin-OI discount…` |
| `options.md:104` | `{{event_list}}` | `prompt_builder.py:178,195,211` | `CPI / FOMC / USD-for-gold` | `CPI / FOMC / NFP` | `CPI / FOMC / NFP / mega-cap earnings` |
| `svi.md:9,102` | `{{root}}` | `prompt_builder.py:285` (`spec.root_symbol`) | `GC` | `ES` | `NQ` |
| `svi.md:9` | `{{svi_bucket}}` | `prompt_builder.py:288-290` ← template `svi.bucket_volume` | **400** (`gc-default.yaml:33`) | **4000** (`es-draft.yaml:35`) | **1500** (`nq-draft.yaml:35`) |
| `svi.md:100,102,103` | `{{svi_gate}}` | `prompt_builder.py:291` ← `load_svi_config(template).regime_pressure_threshold` | **0.145** (`gc-default.yaml:38`) | **0.065** (`es-draft.yaml:41`) | **0.075** (`nq-draft.yaml:41`) |
| `liquidity.md:219` | `{{aal_trigger}}` | `prompt_builder.py:292-295` ← template `absorption.trigger_volume` | `GC trigger_volume=50` (`gc-default.yaml:9`) | `ES trigger_volume=500` (`es-draft.yaml:10`) | `NQ trigger_volume=100` (`nq-draft.yaml:10`) |

**Two notes on the machinery, both load-bearing for section 3.**

1. `{{svi_gate}}` is resolved through `load_svi_config(template)` and **not** off
   `template.svi.regime_pressure_threshold` directly (`prompt_builder.py:291`), so it carries the
   full env > template > dataclass-default precedence. `{{svi_bucket}}` and `{{aal_trigger}}` read
   the template field directly and are simply skipped when it is `None`
   (`prompt_builder.py:289,293`) — which would then raise at substitution, not degrade.
2. **Only three numbers in the whole specialist corpus are tokenised.** Every other calibrated
   constant the prose quotes is a bare literal that happens to be GC's. That is the single largest
   source of staleness in section 3: eight of the seventeen stale claims are a GC value written as
   if it were universal.

---

## 2. Payload map

**Mechanism, and it is why this section is long.** `runtime._own_payload`
(`specialists/runtime.py:620-633`) is

```python
payload_keys = OWN_PAYLOAD_KEYS.get(key) or (OWN_INPUT.get(key, key),)
return {field: ctx.get(field) for field in payload_keys}
```

— no filtering, no allow-list of inner keys. `_render_evolution_block` then renders each field as
`f'<field name="{field}">{value!r}</field>'`, i.e. the **raw repr of the whole owned dict**. So the
model sees every key the indicator's `get_summary()` / `get_state()` returns, including keys whose
value is `None`. `_freshness_stamp` (`runtime.py:719-737`) promotes only `freshness`, `warmup` and
`coverage_complete` to meta attributes; everything else arrives inside the repr.

`OWN_PAYLOAD_KEYS` is `registry.py:265-281`.

### 2.1 `svi` — own payload `("svi",)`

Source: `indicators/svi/tracker.py:590-659` (`get_current_state`, 27 keys; cold branch `:593-629`,
warm `:631-659`).

| key shown | adapter file:line | indicator source | explained in prose? |
|---|---|---|---|
| `flow_regime` | `SVIRegimeAdapter` `adapters.py:553-572` | `tracker.py:647` | yes, `svi.md:114-119` |
| `instant_regime` | `adapters.py:559` | `tracker.py:655` | yes, `svi.md:117` |
| `signed_pressure_short` | `adapters.py:565` | `tracker.py:637` | yes, `svi.md:138-144` |
| `signed_pressure_long` | — | `tracker.py:638` | yes, `svi.md:96-99` |
| `signed_imbalance` | — | `tracker.py:636` | partial — named nowhere by that exact name |
| `snr` | — | `tracker.py:653` | yes, `svi.md:101,108-112` |
| `persistence_lag1` | — | `tracker.py:641` | yes, `svi.md:127-129` |
| `persistence_lag_k` | — | `tracker.py:642` | **NO** |
| `run_length` | — | `tracker.py:643` | yes, `svi.md:128` |
| `sign_flip_rate` | — | `tracker.py:644` | **NO** (it is a CHOPPY input) |
| `imbalance_dispersion` | — | `tracker.py:645` | **NO** |
| `lead_corr_k` | — | `tracker.py:646` | yes, `svi.md:132` (`lead_corr`) |
| `pressure_price_divergence` | — | `tracker.py:646` | yes, `svi.md:132` (`divergence`) |
| `cum_signed_volume` | — | `tracker.py:640` | yes, `svi.md:130-137` |
| `signed_pressure_ema` | — | `tracker.py:639` | yes, `svi.md:133-137` |
| `composition_buy_pct` | — | `tracker.py:634` | **NO** |
| `buckets_completed` | — | `tracker.py:632` | yes, `svi.md:162` |
| `current_bucket_fill_pct` | — | `tracker.py:633` | **NO** |
| `bucket_duration_seconds` | — | `tracker.py:635` | yes, `svi.md:152-158` |
| `window_seconds`, `window_fill_pct` | — | `tracker.py:651-652` | **NO** |
| `regime_age_seconds` | — | `tracker.py:656` | **NO** |
| `signal_horizon` | — | `tracker.py:650` | **NO** |
| `bucket_volume`, `warm_up_buckets`, `instrument`, `last_update_timestamp` | — | `tracker.py:594-597,657` | `bucket_volume` yes via `{{svi_bucket}}`; rest **NO** |

### 2.2 `cumulative_delta` — own payload `("delta",)`

Source: `indicators/delta/tracker.py:356-484` (`_compute_state`) plus the in-flight bucket added by
`get_state` `:547-570`. Per-timeframe rows at `:401-417`; top level at `:471-484`.

| key shown | adapter file:line | indicator source | explained in prose? |
|---|---|---|---|
| `session_cvd` | `_cvd` `adapters.py:256-266` (prefers `session_cvd`) | `tracker.py:473` | yes, `cumulative_delta.md:4,82-84` |
| `full_session_cvd` | — | `tracker.py:474` | **NO** — see claim S14 |
| `timeframes[*].delta` | `FlowRewardAdapter` `adapters.py:209-253` | `tracker.py:402` | yes |
| `timeframes[*].imbalance` | — | `tracker.py:405` | yes, `cumulative_delta.md:31` |
| `timeframes[*].firmness` | — | `tracker.py:413-417`, recomputed `:566` | **NO** |
| `timeframes[*].delta_rate` | — | `tracker.py:406` | partial |
| `timeframes[*].returns_points` / `returns_pct` | `adapters.py:233-244` | `tracker.py:408-409` | `returns_points` yes; `returns_pct` **NO** |
| `timeframes[*].trade_count` | — | `tracker.py:407` | **NO** |
| `timeframes[*].window_fill_pct` / `window_seconds` | — | `tracker.py:410-411` | **NO** |
| `timeframes[*].signal_horizon` | — | `tracker.py:412` | **NO** |
| `price_regime` | — | `tracker.py:421` | **NO** |
| `range_points`, `vol_regime` | — | `tracker.py:433-434` | **NO** |
| `timeframes["12h"/"24h"]` (returns-only rows) | — | `tracker.py:442-470` | **NO** — these rows carry no delta at all |
| `last_price`, `instrument` | — | `tracker.py:472,476` | n/a |

### 2.3 `liquidity` — own payload is **nine** fields

`registry.py:273-280`: `heatmap_key_levels`, `heatmap_targets`, `heatmap_targets_ranked`,
`heatmap_dynamics`, `heatmap_removed_levels`, `cob_blocks`, `level_reaction`,
`absorption_sweeps`, `absorption_at_levels`.

| key shown | adapter file:line | indicator source | explained in prose? |
|---|---|---|---|
| `heatmap_key_levels[*].price/side/strength/…` | `LiquidityLevelAdapter` `adapters.py:494-537` | `heatmap.get_key_levels` `heatmap.py:468-` | yes, `liquidity.md:30-60` |
| `heatmap_key_levels[*].trend` | — | `liquidity/clustering.py:550` | yes, `liquidity.md:189` |
| `heatmap_targets_ranked[*].placement_price` | — | `liquidity/tiering.py:209` | yes, `liquidity.md:159-160` |
| `heatmap_dynamics.regime` + `regime_confidence` | `WallCoincidenceAdapter` `adapters.py:659-726` | `dynamics.get_summary` `dynamics.py:851-869` | yes, `liquidity.md:415-441` (COB block, `2006322e`) |
| `heatmap_dynamics.regime_shift_ticks` / `_basis` / `regime_dwell_seconds` / `signal_horizon` / `regime_window_seconds` / `active_stacking` / `active_pulling` | — | `dynamics.py:853-868` | partly — see claim S13 |
| `heatmap_removed_levels[*]` = `price/role/swept/age_s` only | — | `_recent_removed_levels_summary` `heatmap.py:452-466` | **wrong** — see S6 |
| `absorption_at_levels[*].level_outcome` | `AbsorptionAtLevelAdapter` `adapters.py:269-318` | `heatmap.py:663-669` | yes, `liquidity.md:210-235` |
| `absorption_at_levels[*].baseline_age_seconds` | — | `heatmap.py:683-686` | **denied by prose** — S4 |
| `absorption_at_levels[*].volume_per_order` | — | `heatmap.py:692` | **denied by prose** — S5 |
| `absorption_at_levels[*].defender_type` | — | `heatmap.py:655-661` | yes, `liquidity.md:327-331` |
| `level_reaction.test_count`, `.phantom_prices` | `_followthrough_for` `adapters.py:321-` | `liquidity/level_reaction.py:670,1164,1180` | yes, `liquidity.md:125-129` |
| `cob_blocks` | — | consumed by the COB block | yes, `liquidity.md:415-441` |
| `heatmap_regime` | `LiquidityLevelAdapter` reads `ctx["heatmap_regime"]` `adapters.py:~510` | `get_heatmap_summary` `heatmap.py:702-719` | **NOT in `OWN_PAYLOAD_KEYS`** — the adapter consumes it, the model never sees it |

### 2.4 `volume_profile` — own payload `("volume_profile",)`

Source: `indicators/volume_profile/tracker.py:331-391` (`get_state`, 21 keys).

| key shown | adapter file:line | indicator source | explained in prose? |
|---|---|---|---|
| `poc`, `vah`, `val`, `value_area_pct` | `VolumeProfileLevelAdapter` `adapters.py:540-550` | `tracker.py:340-346` | yes, `volume_profile.md:20-40` |
| `developing_poc/vah/val` | `WallCoincidenceAdapter` `adapters.py:696-704` | `tracker.py:440,527` | yes but **inverted** — S1 |
| `price_buckets` (full per-bin histogram) | — | `_price_buckets` `tracker.py:295-313` | **NO** — the largest unexplained object in the corpus |
| `prior_day` | — | `tracker.py:~370` | **NO** |
| `naked_prior_pocs` | — | `tracker.py:~375` | **NO** |
| `poc_delta` | — | `tracker.py:~355` | **NO** |
| `coverage_start` / `coverage_end` | — | `tracker.py:~380` | **NO** |
| `min_occupied_bins` gate result | — | `tracker.py:359-363` | partial, `volume_profile.md:44-52` |

### 2.5 `large_trades` — own payload `("large_trades",)`

Source: `indicators/large_trades/tracker.py:145-192` (`get_state`).

| key shown | adapter file:line | indicator source | explained in prose? |
|---|---|---|---|
| `recent_alerts[*]` | `LargePrintAtLevelAdapter` `adapters.py:359-462` | `_alert_to_dict` `tracker.py:267-281` | yes, `large_trades.md:20-40` |
| `recent_followthroughs[*].volume_total/opposite_volume_total/net_volume` | `adapters.py:~430` | `_followthrough_to_dict` `tracker.py:293-295` | yes, `large_trades.md:53` |
| `recent_followthroughs[*].contributing_trades/originating_trade_id/stage/threshold/window_seconds` | — | `tracker.py:296-300` | **NO** |
| `active_followthrough_windows[*]` incl. `fired` | — | `_window_to_dict` `tracker.py:303-319` | **NO** — see S15 |
| `threshold_contracts` | — | `tracker.py:~150` | yes but **stale as prose** — S8 |
| `trades_seen`, `alerts_fired`, `followthroughs_fired` | — | `tracker.py:~152-156` | **NO** |
| `last_alert_age_seconds`, `last_seen_trade_volume/side/price` | — | `tracker.py:~160-170` | partial |
| `signal_horizon` | — | `tracker.py:~180` | **NO** |

### 2.6 `options` — own payload is **three** fields

`registry.py:281`: `hedging_pressure`, `options`, `options_0dte`.

| key shown | adapter file:line | indicator source | explained in prose? |
|---|---|---|---|
| `hedging_pressure.score/direction/regime/regime_intensity` | `HedgingRegimeAdapter` `adapters.py:575-598` | `options/engine.py:921-946` | yes, `options.md:30-70` |
| `hedging_pressure.gex_regime_score/wall_gravity/zero_gamma_score/pc_trend_score/oi_shift_score` | — | `engine.py:925-935` | partial |
| `hedging_pressure.oi_coverage`, `gex_basis` | — | `engine.py:936-938` | yes, `options.md:~75` |
| `hedging_pressure.buckets` — five overlapping views, **each carrying its own full snapshot + hedging dict** | — | `engine.py:1238`, `_compute_buckets` `:995-1051` | structure yes (`options.md:108-110`), size **NO** — S16 |
| `options.gex_ladder` | — | `engine.py:543,586`, built `_build_gex_ladder:767` | **denied by prose** — S3 |
| `options.top_5_gex`, `total_gex_oi`, `zero_gamma_status` | — | `engine.py:568-601` | **NO** |
| `options_0dte` (ten flat keys) | — | `_build_options_0dte` `context_engine.py:487-514` | partial, `options.md:112-125` |

---

## 3. Claims judged

Ranked **stale first**, and within stale by how wrong the model's read would be.
Verdict key: **stale** / **true** / **unverifiable**.

### Stale

| # | file:line | claim (quoted) | verdict | evidence | what the specialist gets wrong |
|---|---|---|---|---|---|
| S1 | `volume_profile.md:71-82` | "The developing window is DISABLED by default (`developing_va_enabled=False`, and no environment override … is set in prod)" | **stale** | `grep -n "developing_va_enabled" config/templates/*.yaml` → `gc-default.yaml:66 true`, `es-draft.yaml:83 true`, `nq-draft.yaml:83 true`; dataclass default `volume_profile/config.py:46 developing_va_enabled: bool = True`; and `adapters.py:696-704` records "``developing_va_enabled`` was False everywhere until F8a turned it on in all three templates on 2026-08-21" | **The worst one.** The whole "PROD REALITY" block tells the VP specialist that its developing-VA fields are dead, so it should sit in WEAK-Balance / DEFER. Live, those fields are populated on all three products. The specialist would DEFER on the exact data it is being handed, and would read a real developing migration as an artefact. |
| S2 | `liquidity.md:222,227-228` | "final displacement ≤3 ticks … peak ≤5 ticks" / "mid displaced >5 ticks" | **stale** | `grep -n "hold_band_ticks\|break_band_ticks" config/templates/*.yaml` → hold GC 6 / ES 2 / NQ 13; break GC 40 / ES 18 / NQ 95. Defaults `absorption/config.py:24-25` are 40.0 / 6.0 | The HELD / BROKEN ladder is quoted with numbers that are wrong on **every** product. On NQ the prose calls BROKEN at 5 ticks where the code calls it at 95 — a 19x error. The specialist would report a break on almost every NQ absorption event the code scores HELD. |
| S3 | `options.md:26-28` | "The finer GEX ladder is computed and persisted but is NOT rendered to your prompt — GAP-8" | **stale** | Wrong in **both** halves. Rendered: `gex_ladder` is a key of the `options` snapshot dict (`engine.py:586`, built `:543`), and `options` is in `OWN_PAYLOAD_KEYS["options"]` (`registry.py:281`), repr'd whole by `runtime.py:_render_evolution_block`. Persisted: `hydrate_latest` docstring `engine.py:1121` says "``gex_ladder`` is persisted nowhere", and `_build_snapshot_data:311-340` contains no such key | The specialist is told to reason around an absence that is not an absence, so it will ignore the finest strike-level gamma structure it is actually shown. And it is told a persistence property that is exactly backwards, which poisons any reasoning about historical GEX continuity. |
| S4 | `liquidity.md:335` | "You are NOT given `baseline_age_seconds` — you INFER staleness ONLY from `level_outcome=UNKNOWN`" | **stale** | `heatmap.py:683-686` emits `"baseline_age_seconds"` in every `absorption_at_levels` row; no filter between there and the repr (`runtime.py:620-633`) | The specialist is explicitly instructed **not** to use a field it is holding. It substitutes a coarse proxy (`UNKNOWN`) for a number, so it cannot distinguish a 30-second-old baseline from a 30-minute-old one. |
| S5 | `liquidity.md:330-331` | "you receive `defender_type` and `order_count_at_level`, but NOT the raw `volume_per_order` — you cannot recompute the proxy yourself" | **stale** | `heatmap.py:692` emits `"volume_per_order"`; computed at `:655-661` alongside `defender_type` | Same shape as S4 and worse, because the prose at `:327-329` builds a whole argument about synthetic 1-order-per-bin books on the premise that the ratio is hidden. The specialist declines to sanity-check `defender_type` against the number that produced it. |
| S6 | `liquidity.md:116-117`, `:386` | "the `pulled` flag on `heatmap_removed_levels`" / "`heatmap_removed_levels` (`pulled` = vanished/phantom vs `swept` = consumed by prints)" | **stale** | `_recent_removed_levels_summary` `heatmap.py:452-466` emits exactly `price`, `role`, `swept`, `age_s`. The only origin of the word in the codebase is a **brief-renderer label**: `prompt_builder.py:1447` `status = "swept" if lv.get("swept") else "pulled"` | The specialist looks for a field that does not exist on its path. The information is recoverable (`swept=False` **is** pulled) but the prose names a key that will never appear, so a literal-minded model reports the dimension as unavailable. |
| S7 | `svi.md:96,147` | "`neutral_threshold` = 0.05" / "still ABOVE `neutral_threshold` (~0.05)" | **stale** on ES and NQ | `grep -n "neutral_threshold" config/templates/*.yaml` → GC **0.050**, ES **0.031**, NQ **0.036**, each with a D378 derivation comment | The CHOPPY-vs-directional dead-band is quoted 61% too wide on ES and 39% too wide on NQ. The specialist calls "neutral" on pressure the classifier has already called directional, and mis-reads the ABSORBING exit condition at `:147-150` by the same margin. Note the file **does** tokenise the neighbouring gate (`{{svi_gate}}`) three lines up, so this is an inconsistency inside one paragraph. |
| S8 | `large_trades.md:122` | "The 20-lot threshold is ABSOLUTE" | **stale** on ES and NQ | `grep -n "threshold_contracts" config/templates/*.yaml` → GC 20, ES 25, NQ 15, all with D162 notional-parity comments | The specialist reasons about print size against a number that is wrong on two of three products, and the word ABSOLUTE actively forbids it from reading `threshold_contracts` out of its own payload (`tracker.py:~150`), which is correct. |
| S9 | `liquidity.md:232` | "`sweep_min_volume=100`" | **stale** on ES and NQ | `grep -n "sweep_min_volume" config/templates/*.yaml` → `es-draft.yaml:13` **750**, `nq-draft.yaml:13` **250**; GC is absent from its template so takes the default `absorption/config.py:34 sweep_min_volume: int = 100` | The RATIO-sweep classification floor is quoted 7.5x low on ES. The specialist expects sweeps the code never classifies, and reads their absence as a quiet tape. |
| S10 | `large_trades.md:105-106` | "below the 50-contract in-window-volume floor" | **stale** on ES and NQ | `grep -n "min_window_volume" config/templates/*.yaml` → GC 50, ES **400**, NQ **150** | Same class as S9; the specialist mis-sizes what counts as a live concentration window by up to 8x. |
| S11 | `large_trades.md:22` | "within 5 SECONDS and 0.20 of price" | **stale** on ES and NQ | `price_tolerance_ticks`: GC 2 (`gc-default.yaml:28`) × $0.10 = **0.20**; ES 2 (`es-draft.yaml:30`) × 0.25 = **0.50**; NQ 4 (`nq-draft.yaml:30`) × 0.25 = **1.00**. `burst_timeout` 5.0s is GC's and is not re-stated per product | A GC price width written as a universal. On NQ the real clustering tolerance is 5x the quoted one, so the specialist under-counts meta-orders. |
| S12 | `liquidity.md:177` | "`is_thin`/Globex walls carry **both** higher …" | **stale** | `is_thin` is produced only inside `_freshness_meta` (`context_engine.py:641`, `"is_thin": regime_label in ("THIN","UNKNOWN")`) and `_freshness_stamp` (`runtime.py:719-737`) promotes only `freshness`, `warmup`, `coverage_complete`. Second, independent problem: `grep -n "THIN" src/booksmart/indicators/liquidity/dynamics.py` finds no producer — the regime vocabulary at `dynamics.py:5` is `RANGE / UPTREND / DOWNTREND / TRANSITIONAL / BREAKOUT_IMMINENT` | The specialist is told to key a confidence discount off a flag it never receives, from a regime label nothing emits. The discount silently never applies. |
| S13 | `liquidity.md:438-441` | "The other five are ABSENT instead" (of the `heatmap_dynamics` keys) | **stale** | `dynamics.get_summary` `dynamics.py:851-869` returns all seven keys unconditionally; the five in question arrive with value **`None`**, not absent. `get_dynamics_summary` (`heatmap.py:526-527`) is a bare passthrough and `_own_payload` (`runtime.py:620-633`) does no filtering | Absent and `None` are different signals to a model reading a repr. The COB block (added `2006322e`, 2026-09-04 — the newest prose in the corpus) teaches a distinction the renderer cannot express, so the specialist may treat a `None` as a populated-but-zero reading. |
| S14 | `cumulative_delta.md:4` | "a killzone running total" (describing the CVD it is shown) | **stale by omission** | The payload carries **two** totals: `session_cvd` (resets at each of four killzone boundaries) **and** `full_session_cvd` (day-anchored), `tracker.py:473-474` with the distinction spelled out in the code comment at `:475-481`; `reset_session_cvd` `:640-648` vs `reset_full_session_cvd` `:650-657` | The prose names one total; the model is shown two, adjacent, differing. It will read the day total as the killzone total roughly half the time — a direct, silent magnitude error on the single most-cited number in the delta panel. |
| S15 | `large_trades.md` (vote rule, `:53` and following) | a follow-through vote is earned only once follow-through has **fired** | **stale by omission** | `active_followthrough_windows` is in the payload (`get_state` `tracker.py:145-192`) and `_window_to_dict` `:303-319` carries a `fired` flag on each **unfired** window | The specialist sees in-flight windows that look identical in shape to completed ones and is never told they are pending. It can vote on a follow-through that has not happened. |
| S16 | `options.md:108-110` | the five expiry buckets, described as views | **stale by omission** | `hedging["buckets"] = buckets` (`engine.py:1238`) where `_compute_buckets:995-1051` builds five **overlapping** views, and each carries its own full snapshot plus its own hedging dict | The structure claim is true (see T7) but the prose never warns that the payload therefore contains roughly six copies of the gamma picture. A model summing across buckets double-counts the `all` bucket, which **is** the top-level pass (`engine.py:1005-1006`). |
| S17 | `svi.md:9` heading and body | SVI framed against a VPIN-shaped intuition in places | **stale, low impact** | `tracker.py:75-79` is `(buy - sell) / total`, **signed**; VPIN is `abs(buy - sell) / total`. `grep -rn "VPIN" skills/specialists/` returns **0**, so the corpus itself is clean; the residue is only in tone | Listed for completeness because the spec named it as known churn. The specialist prose does **not** call SVI VPIN anywhere, so this is a non-finding on this leg's files. No read is damaged. |

### True

| # | file:line | claim (quoted) | verdict | evidence |
|---|---|---|---|---|
| T1 | `svi.md:100-105` | "`regime_pressure_threshold` = {{svi_gate}} … This gate is per-product" | **true** | `prompt_builder.py:291` resolves through `load_svi_config(template)`; values GC 0.145 / ES 0.065 / NQ 0.075 match `config/templates/*.yaml:38,41,41` |
| T2 | `svi.md:101` | "`regime_snr_threshold` = 0.40" | **true** | `indicators/svi/config.py:87 regime_snr_threshold: float = 0.40`; no template overrides it |
| T3 | `svi.md:109` | "`snr_drift_threshold` (= 1.0)" | **true** | `svi/config.py:88 snr_drift_threshold: float = 1.0` |
| T4 | `svi.md:34` via `{{svi_dmin_note}}` | "= 5 on {root}, the template value" | **true** on all three | `grep -n "directional_min_buckets" config/templates/*.yaml` → 5, 5, 5 (`gc:37`, `es:39`, `nq:39`); default `svi/config.py:54` also 5 |
| T5 | `svi.md:162` | "Below `buckets_completed` 20 the runtime forces your finding to a degraded WARMING defer" | **true** | `svi/config.py:53 warm_up_buckets: int = 20`; all three templates set 20 (`gc:36`, `es:38`, `nq:38`) |
| T6 | `options.md:88-95` | 30-minute options cadence and the ≤30m / ≤60m / >60m freshness grading | **true** | `options/engine.py:45 PIPELINE_INTERVAL_SEC: int = 30 * 60`; `context_engine.py:531-542 _structural_freshness_label` (≤interval → "live", ≤2× → "{N}m", else "stale") |
| T7 | `options.md:108-110` | overlapping expiry buckets with `all` as the master view | **true** | `engine.py:1005-1006,1018-1024,1038-1039`; `_ZERO_GAMMA_BUCKETS = frozenset({"all","0dte"})` `:993` |
| T8 | `cumulative_delta.md:82-84` | killzone CVD resets while the long windows survive the CME reset | **true** | `main.py:5850` and `:5860` (killzone boundaries) vs `main.py:4512` (CME daily reset); `tracker.py:475-481` comment states the same split |
| T9 | `large_trades.md:85` | opposite-side flow does not close a follow-through window | **true** | `main.py:2506` constructs with `close_on_opposite=False`; default `large_trades/tracker.py:51` |
| T10 | `large_trades.md:24` | "last 10 alerts" | **true** | `recent_alert_limit: 10` in all three templates |
| T11 | `large_trades.md:58` | 300-second concentration window | **true** | `window_seconds: 300.0` in all three templates |
| T12 | `large_trades.md:53` | `volume_total` / `opposite_volume_total` / `net_volume` are present | **true** | `_followthrough_to_dict` `tracker.py:293-295` |
| T13 | `liquidity.md:125-129` | `test_count` and `phantom_prices` reach the payload | **true** | `liquidity/level_reaction.py:670,1164,1180`, surfaced through `level_reaction` in `OWN_PAYLOAD_KEYS` (`registry.py:279`) |
| T14 | `liquidity.md:159-160` | `placement_price` reaches the payload | **true** | `liquidity/tiering.py:209`, via `heatmap_targets_ranked` (`registry.py:275`) |
| T15 | `liquidity.md:189` | the `trend` field on key levels | **true** | `liquidity/clustering.py:550`, via `heatmap_key_levels` (`registry.py:273`) |
| T16 | `liquidity.md:219` via `{{aal_trigger}}` | absorption trigger volume is per-product and named | **true** | `prompt_builder.py:292-295` reads `template.absorption.trigger_volume`; GC 50 / ES 500 / NQ 100 (`config/templates/*.yaml:9,10,10`) |
| T17 | `volume_profile.md:16` via `{{vp_grid}}` | both grids, profile and book | **true** on all three | GC vp `cluster_ticks: 10` × $0.10 = $1.00, heatmap `cluster_ticks: 20` × $0.10 = $2.00 (`gc-default.yaml:83,51`); ES 4×0.25=1.00 / 16×0.25=4.0 (`es-draft.yaml:88,54`); NQ 20×0.25=5.00 / 60×0.25=15.0 (`nq-draft.yaml:88,54`) |
| T18 | all six files | the **four** votable dimensions, FLOW as ONE vote | **true** | `fusion._DIM_OF_KEY` `fusion.py:33-37` (liquidity / options / large_trades only, with the comment "volume_profile is deliberately NOT here (A4)"); `_FLOW_LEGS = ("svi","cumulative_delta")` `:28`; pinned by `tests/ai/test_skill_dimension_ledger.py:50,70,82,93,103` and by `:117` which fails any fork still teaching "six … dimension" |
| T19 | `svi.md:152-158` | freshness is the authoritative staleness channel, bucket duration is not | **true** | `runtime._freshness_stamp:719-737` promotes exactly `freshness`, `warmup`, `coverage_complete` to meta attributes; `bucket_duration_seconds` arrives inside the repr (`tracker.py:635`), as the prose says |
| T20 | `svi.md:133-136` | `signed_pressure_ema` is computed on every product since 2026-08-10 | **true** | emitted at `tracker.py:639`; no template disables it |
| T21 | `liquidity.md:415-441` | the COB liquidity-regime block's vocabulary | **true** except S13 | `dynamics.py:5` regime list matches `RANGE / UPTREND / DOWNTREND / TRANSITIONAL / BREAKOUT_IMMINENT`; block added `2006322e` 2026-09-04 |
| T22 | `options.md:102` via `{{opt_root_note}}` / `{{opt_discount_note}}` | GC single-root vs SPX/NDX index, with the right discount per product | **true** | `prompt_builder.py:175-177,191-194,208-210`; matches the two-provider split (GC = Rithmic, ES/NQ = CBOE) |

### Unverifiable

| # | file:line | claim | what was tried |
|---|---|---|---|
| U1 | `svi.md:96-99` | "Re-measured 2026-08-13 over 6,639 prod buckets it sits near p95 of \|signed_pressure_LONG\| but only around p65 to p85 of \|signed_pressure_short\|" | This is a measurement over production data, not a code property. `Grep` for `6,639` / `6639` across `docs/`, `tasks/` and `src/` returned no corroborating record this leg could reach without a DB read, which is outside a read-only prose audit. The **derivation** it supports is corroborated (`gc-default.yaml:39` D378 comment gives p57.71, a different anchor for a different question), so the claim is not contradicted — only unsettled. |
| U2 | `svi.md:138-144` | "an internal, faster `weighted_short` (an EMA of the latest bucket, alpha≈2/11) that you are NEVER shown" | The "never shown" half is **true** — no such key is in the 27 `get_current_state` returns (`tracker.py:590-659`). The `alpha≈2/11` half describes an internal the leg did not locate by identifier: `grep -n "weighted_short" src/booksmart/indicators/svi/tracker.py` was not conclusive against the classifier body at `:553-558`, and reading the full 700-line tracker was outside this leg's token budget. Marked unverifiable rather than guessed. |

---

## 4. Retired or dead

| item | status | command and result |
|---|---|---|
| `buysell_program` | **retired specialist key, fully unwired** | `grep -rn "buysell_program" src/` → **0 matches**. The only trace is a comment at `signals/repository.py:1032` mentioning "RETIRED keys". Not in `SPECIALISTS` (`registry.py:29`), not in `OWN_PAYLOAD_KEYS` (`:265-281`). No `skills/specialists/` file describes it. |
| `flow_analyst` | **retired, fully unwired** | `grep -rn "flow_analyst" src/` → **0 matches**. `_FLOW_LEGS` is down to `("svi","cumulative_delta")` (`fusion.py:28`). |
| `iceberg` | **suite deleted; survives only as prose** | `grep -rn "iceberg" src/` → doctrine text at `ai/mech_dimensions.py:441-442` and a word in a list at `ai/output_quality.py:33`. No `indicators/iceberg/` package. The living descendant is `indicators/liquidity/refill.py` (D358), whose module docstring at `refill.py:25` records it is "Log-first by design: episodes are published and persisted with no influence on…" — **so refill episodes reach no specialist payload at all**. Any specialist prose still promising iceberg or refill evidence is promising an empty channel. |
| `heatmap_regime` | **produced and consumed, but never shown** | `get_heatmap_summary` (`heatmap.py:702-719`) produces it; `LiquidityLevelAdapter` (`adapters.py:494-537`) reads `ctx["heatmap_regime"]`. It is **not** in `OWN_PAYLOAD_KEYS["liquidity"]` (`registry.py:273-280`), so the model sees the adapter's derived line but never the regime itself. Not a defect — recorded because `liquidity.md:177` (S12) reasons as though it were visible. |
| `_load_skill` name fallback | **dead branch** | `prompt_builder.py:326-347` falls back to `SKILLS_DIR / f"{name}.md"` when a template names no path. `ls skills/*.md` → no top-level skill files exist; all three products name explicit paths in their `ai.skills` block. The branch cannot be reached today, and if it ever were it raises `FileNotFoundError` at `:345` rather than degrading. |
| `AI_SPECIALIST_ENABLED` | **off, and the prose is still live code** | `config.py:241 specialist_enabled: bool = False`; enforced `orchestrator.py:2503` and `:2833`; startup probe skipped `main.py:3370-3372`. The six files are still **parsed and token-substituted at process start** regardless, so an unresolved token is a crash-loop hazard on a live bind mount whether or not a specialist ever runs. |

---

## 5. Could not settle

1. **U1 and U2 above** — one production measurement and one internal EMA constant. Both are noted
   inline with what was tried.
2. **Whether `signed_imbalance` is meant to be distinct from `signed_pressure_short` in the prose.**
   Both are emitted (`tracker.py:636-637`) and the prose discusses only the latter by name. Whether
   the omission is deliberate (the field is an intermediate) or an oversight is a **doctrine**
   question, not a code one, so it goes to the operator rather than being judged here.
3. **The size of the `hedging_pressure.buckets` repr in tokens.** S16 establishes the structure
   (five overlapping views, each with its own full snapshot). Measuring the actual rendered token
   cost needs a live `get_latest_snapshot()`, which is a runtime probe this read-only leg did not
   take. Flagged because if it is large it is a prompt-budget problem as well as a
   double-counting one.
4. **Whether any specialist prose still promises refill or iceberg evidence.** Section 4 establishes
   the channel is empty (`refill.py:25`, log-first). A line-by-line sweep of all six files for
   implied refill claims was not completed within budget; `grep -in "iceberg\|refill"
   skills/specialists/` is the one command that closes it and is recommended for the adjudication
   pass.

---

## Recommended reading order for adjudication

S1, S2 and S3 are the three that change a specialist's verdict rather than its precision. S4, S5,
S6 and S12 are one repeatable defect — the prose asserting what the model is and is not given,
written before the payload changed under it — and are best fixed as a set by regenerating those
paragraphs from `OWN_PAYLOAD_KEYS` rather than by editing four sentences. S7 through S11 are one
mechanical defect: a GC constant written as universal in a **shared** file, and each has an obvious
fix in the existing token machinery (`prompt_builder.py:284-296` already does exactly this for
three other numbers). S14 and S15 are omissions rather than errors and are the cheapest to close.

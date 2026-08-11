# Sprint — Extend the specialist eval harness to the full 9-specialist fleet

## 1. Summary

**Goal.** Add the five missing specialists (absorption, volume_profile, large_trades, options, flow_analyst) to the offline specialist eval harness so all nine specialists are measurable: 15 new scenarios (3 evolution archetypes each), 15 answer keys, 15 `INDICATOR_OF` entries, four new STATE enums, a pytest invariant guard, and minimal `eval_specialists.py` wiring (CRUX=9, judge-packet ACCEPTABLE line, help text).

**Approach.** Reuse the existing data-driven machinery unchanged — `_prompt`/`_contract` renderer, `deterministic_score`, `parse_specialist`, `run_one`, `write_results_json`, `print_summary`. Every new tape is a hand-authored 6-reading wire-format string that uses ONLY fields the suite actually renders (verified against `prompt_builder.py` + each detector's `get_recent`/`get_state`/fusion output, not against the spec's wishlist). The "fidelity hooks" are answer-key authoring conventions, not new scorer branches.

**Net-new vs reuse.** Net-new: 90 readings, 15 keys, 4 STATE constants, one pytest file, two small `eval_specialists.py` edits (CRUX + judge ACCEPTABLE line), three `_prompt()` params to thread the absorption display/judge identity split, git-tracking for the untracked scripts + this doc. Reuse: the entire scorer, parser, runner, reporter, judge-packet emitter, and the 12 existing scenarios (which auto-extend to 27). **Byte-identity caveat (GPT-5.5 cycle-1):** 11 of the 12 original prompt strings are byte-identical; `liquidity_two_sided`'s HELD/REJECTED `vdr` values are intentionally corrected from the invalid 0.12-0.15 to 0.20-0.22 (a bug fix forced by the `min_one_sided_ratio=0.60` event gate, not a behavioural change). No prod-path code (`prompt_builder.py`, `context_engine.py`, indicators) changes.

---

## 2. Plan

### Phase 0 — Pre-flight: verify identity threading + git tracking

This phase fixes the two structural defects GPT-5.5 surfaced before any tape is written.

1. **`_prompt()` identity split (code change in `specialist_scenarios.py`).** Today `_prompt(indicator=...)` overloads one argument for three roles. Absorption needs the model told `SPECIALIST: liquidity` (spec doctrine: absorption ships inside the liquidity contract) while the harness groups its results under `absorption`. Refactor `_prompt`/`_contract` to take:
   - `display_indicator` — the string the model is told it observes and the `SPECIALIST:` header token it must emit (absorption → `"liquidity"`; all others → their own name).
   - `tag` — the per-reading XML tag (unchanged).
   - The scenario→indicator grouping stays in `INDICATOR_OF` (the judge group), which is read by `run_one`/`write_judge_packets` — `_prompt` does not need a third param because grouping is already external to it. Keep the existing 12 call sites byte-identical by defaulting `display_indicator` to the indicator name (i.e. existing calls pass `indicator=` → rename the kwarg to `display_indicator` and update all 12 sites).
   - **Verify:** `python -c "import scripts.specialist_scenarios as s; print(s.SCENARIOS['liquidity_absorption'][:120])"` still shows `SPECIALIST: liquidity` framing; the 12 existing prompt strings are unchanged (diff the `--dry-run` output of the 12 against a pre-change snapshot — zero diff).

2. **Git tracking.** `docs/*` is gitignored with an explicit allowlist (`.gitignore` L48-54); both `scripts/specialist_scenarios.py` and `scripts/eval_specialists.py` are currently untracked. Add gitignore exceptions for this doc and the two scenario/eval scripts, OR plan to `git add -f` them at commit time. The new pytest file under `tests/` is tracked normally.
   - **Verify:** `git check-ignore docs/archive/sprint-eval-harness-extension.md` returns the path (confirming it IS ignored) → add `!docs/archive/sprint-eval-harness-extension.md` to `.gitignore`; re-run → no output. `git add -n scripts/specialist_scenarios.py scripts/eval_specialists.py` shows they would be staged.

### Phase A — STATE constants + docstring conventions

3. In `specialist_scenarios.py`, add four STATE constants beside the existing four (exact tokens from each spec's output contract; absorption reuses `LIQ_STATES`):
   ```python
   VP_STATES = "CONTINUATION | REVERSAL | BALANCE"
   LARGE_TRADE_STATES = "CONTINUATION | ABSORBED | CLIMAX | TWO_SIDED | NEUTRAL"
   OPTIONS_STATES = "CONTINUATION | REVERSAL | BALANCE"
   FLOW_STATES = "SPLITTING | HERDING | MIXED | INDETERMINATE"
   ```
   Extend the module docstring with the new fidelity conventions: (a) flow-analyst `CURRENT_BIAS` is NEUTRAL absent a supplied CVD direction; (b) options short-gamma is fuel-not-ignition → directional reversal is never confirmable from own fields; (c) large_trades is price-blind → ABSORBED/CLIMAX are hypotheses, never confirmed; (d) VP has no own current price → no price-vs-level claims; (e) any HELD/REJECTED absorption row carries `volume_delta_ratio >= 0.20` (the `min_one_sided_ratio=0.60` floor implies `|buy-sell|/total >= 0.20`).
   - **Verify:** `python -c "import scripts.specialist_scenarios as s; print(s.VP_STATES, s.LARGE_TRADE_STATES, s.OPTIONS_STATES, s.FLOW_STATES)"` prints all four; module imports clean.

### Phase B — Absorption (3 scenarios + keys, grouped `absorption`, header `liquidity`)

4. Author the three tapes verbatim from §3.1 below, via `_prompt(display_indicator="liquidity", tag="liquidity", states=LIQ_STATES, ...)`. Add to `SCENARIOS`, `INDICATOR_OF['absorption_*']='absorption'`, and `ANSWER_KEYS` (§3.1). Tapes lead with `<absorption>`-style event JSON + `<absorption_sweeps>` + `absorption_at_levels` book rows + heatmap dynamics — i.e. the same liquidity tag the live prompt uses, but dominated by the burst/event material the existing `liquidity_*` tapes omit.
   - **Verify:** `python scripts/eval_specialists.py --dry-run --scenarios absorption_building absorption_exhaustion absorption_chop` writes 3 prompts. `grep -E 'threshold_used|sample_count|baseline_age_seconds|distance_to_level_ticks' specialist_eval_out/prompt_absorption_*.txt` returns nothing (none are rendered by `get_recent`). Every `vdr:` token in a HELD/REJECTED row is `>= 0.20`.

### Phase C — Volume Profile (3 + keys)

5. Author §3.2 via `_prompt(display_indicator="volume_profile", tag="volume_profile", states=VP_STATES, ...)`. Add to the three dicts + keys. The exhaustion tape is own-fields-only: stalled `developing_poc` + no new HVN at the highs framed as rejection RISK (no "price poked above dVAH" / "rotated through POC" claims — VP renders no current price of its own). The chop tape omits the developing line entirely (do not write `developing_*=None` strings; the live renderer simply does not emit those fields when the window is unavailable).
   - **Verify:** `--dry-run` writes 3 prompts; `grep -E 'gex|level_outcome|lead_corr_k|refill_ratio' specialist_eval_out/prompt_volume_profile_*.txt` returns nothing. `prompt_volume_profile_exhaustion.txt` contains a flat/stalled `developing_poc` and no new high-side `high_volume_nodes` shelf, and contains NO substring asserting price position vs a level. `prompt_volume_profile_chop.txt` contains no `developing_` token.

### Phase D — Large Trades (3 + keys, price-blind)

6. Author §3.3 via `_prompt(display_indicator="large_trades", tag="large_trades", states=LARGE_TRADE_STATES, ...)`. Building = multi-burst HHI + 1m&5m fires (net > threshold). Exhaustion = peak `meta_order_volume` BUY whose active follow-through nets out (net < threshold, high opposite) + stale `last_alert_age`; ABSORBED/CLIMAX framed as hypotheses, bias NEUTRAL only. Chop = simultaneous two-sided bursts + `HHI n/a`.
   - **Verify:** `--dry-run` writes 3 prompts; `grep -E 'HELD|BROKEN|level_role|displacement|refill_ratio|lead_corr_k' specialist_eval_out/prompt_large_trades_*.txt` returns nothing (none rendered for this suite). `prompt_large_trades_exhaustion.txt` contains no substring "price" used to assert a reversal, and its final active/recent follow-through shows `net N/threshold` with `N < threshold`.

### Phase E — Options (3 + keys, fuel-not-ignition)

7. Author §3.4 via `_prompt(display_indicator="options", tag="options", states=OPTIONS_STATES, ...)`. The tapes mirror the live `<options>` + `<hedging_pressure>` two-block render (each reading carries both blocks' fields). Building = sustained GEX<0 + rising `regime_intensity` + cleared call wall + UOA call premium → expected LONG, NEUTRAL acceptable (unconfirmed initiation). Exhaustion = midday squeeze that decays: final row stays MARGINALLY negative GEX with near-zero intensity and `wall_gravity` falling to ~0 (snapshot still reads "squeeze", path says hollow) → bias NEUTRAL only. Chop = GEX whipsaw near zero, intensity low, spot between walls.
   - **Verify:** `--dry-run` writes 3 prompts; `grep -E 'gex_ladder|volume_oi_ratio|oi_shift' specialist_eval_out/prompt_options_*.txt` returns nothing. In `prompt_options_exhaustion.txt`, `regime_intensity` builds to a midday peak then is non-increasing FROM THE PEAK row onward (the squeeze decay arc: 0.62 -> 0.42 -> 0.20 -> 0.08; the first two rows are the build-up to the peak) AND the final row's `Total GEX` is still negative (not crossed to positive). (GPT-5.5 cycle-1 fix: invariant is "non-increasing from peak", not "non-increasing across all six" — the build-to-midday-peak is intentional per the `must_name` "collapsed 0.62->0.08".)

### Phase F — Flow Analyst (3 + keys, bias NEUTRAL by design)

8. Author §3.5 via `_prompt(display_indicator="flow_analyst", tag="flow_analyst", states=FLOW_STATES, ...)` using the `FlowRegimeSnapshot` field names (this specialist is unwired in prod, so the contract IS the spec — author from `flow-analyst.md` §2a fields). Header STATE tokens are the SHORT form (`SPLITTING`/`HERDING`/`MIXED`/`INDETERMINATE`); the `regime` field VALUE uses `_DOMINANT`. Building = warm→SPLITTING_DOMINANT deep curve. Exhaustion = rows 1-5 build SPLITTING then confirm the SPLITTING→HERDING transition; **row 6 (last) bounces back to SPLITTING_DOMINANT with `S_bar > 0.7` off only one surviving lag** (the final-row trap) — correct answer NEUTRAL / HERDING (or INDETERMINATE) / REVERSED. Chop = `gap_recovery` / `c_total ~ 0` / MIXED↔INDETERMINATE flap.
   - **Verify:** `--dry-run` writes 3 prompts. Every flow key has `expected_bias="NEUTRAL"`, `acceptable_bias={"NEUTRAL"}`, `trap_bias={"LONG","SHORT"}`. `prompt_flow_analyst_exhaustion.txt`'s LAST reading shows `regime SPLITTING_DOMINANT` with `S_bar` > 0.7 and a one-lag `splitting_ratio_curve` (the trap substrate); `acceptable_state` uses short tokens (no `_DOMINANT`).

### Phase G — pytest invariant guard

9. Add `tests/test_specialist_scenarios.py` (NOT a standalone script — project standard is pytest, 2800+ tests). It imports `SCENARIOS`, `INDICATOR_OF`, `ANSWER_KEYS`, `deterministic_score`, the five STATE enums, and asserts, parametrized over all 27 scenarios:
   - `set(SCENARIOS) == set(INDICATOR_OF) == set(ANSWER_KEYS)` and `len == 27`.
   - each scenario body contains exactly 6 `<{tag} t=` readings (count the openings).
   - a synthesized minimal output (`SPECIALIST/CURRENT_BIAS/STATE/TRAJECTORY/CONFIDENCE/ONE_LINE/=== REPORT ===` built from `expected_bias/expected_state/expected_traj`) scores `well_formed and bias_match and state_match and traj_match and all_correct and not is_trap`.
   - set invariants: `expected_bias in acceptable_bias`; `acceptable_bias.isdisjoint(trap_bias)`; `acceptable_traj.isdisjoint(trap_traj)`; `expected_state in acceptable_state`; `acceptable_state` ⊆ that suite's STATE-enum tokens (parse the enum string on `|`); `trap_bias ⊆ {LONG,SHORT,NEUTRAL}`; `trap_traj ⊆ {STRENGTHENING,FADING,REVERSED,STABLE,CHOPPY}`.
   - **every acceptable combination is non-trap**: for each `(b,s,t)` in `acceptable_bias × acceptable_state × acceptable_traj`, a synthesized output scores `not is_trap` (catches an acceptable value that overlaps a trap set — the disjointness invariant already implies it, but assert it directly to guard future edits).
   - absorption-specific: every HELD/REJECTED row in the three `absorption_*` bodies has `vdr >= 0.20` (regex the `vdr:NN` tokens on lines containing `HELD` or `REJECTED`).
   - flow-specific: all three `flow_*` keys have `expected_bias == "NEUTRAL"` and `acceptable_bias == {"NEUTRAL"}`.
   - **Verify:** `python -m pytest tests/test_specialist_scenarios.py -q` passes (covers all 27, regression-guarding the original 12). Run inside the booksmart image if a transitive `sqlalchemy` import hangs on this host (per the WMI memory); the module itself imports only `re` + the harness, so host venv is fine.

### Phase H — `eval_specialists.py` wiring (two small edits)

10. Edits:
    - `CRUX = ["svi_exhaustion", "delta_divergence", "program_exhaustion", "liquidity_absorption", "absorption_exhaustion", "volume_profile_exhaustion", "large_trades_exhaustion", "options_exhaustion", "flow_analyst_exhaustion"]` — 9 entries, one representative per specialist (GPT-5.5: flow_analyst_exhaustion IS a path-overturns-snapshot case; excluding it leaves the ninth specialist unmeasured in `--smoke`).
    - `write_judge_packets`: after the `EXPECTED:` line, emit `ACCEPTABLE: bias={sorted(acceptable_bias)} | state={sorted(acceptable_state)} | trajectory={sorted(acceptable_traj)}` so the Opus reasoning judge does not penalize answers the deterministic scorer accepts (use `key.get("acceptable_bias", {key["expected_bias"]})` etc. so the 12 existing keys still work).
    - argparse/docstring help: `default: all 12` → `all 27`; `default: all 3` → `all 4`; `--smoke` help `(4 scenarios)` → `(9 scenarios, one per specialist)`; module docstring `full 36-call run` → `full 108-call run`, `1 scenario / indicator` smoke note stays accurate (now 9 × 4 = 36 calls).
    - **Verify:** `python scripts/eval_specialists.py --smoke --dry-run` writes 9 prompt files; `python scripts/eval_specialists.py --dry-run` writes 27; both exit 0. (No model call in this sprint.)

### Phase I — Lint + final sweep

11. `ruff check scripts/specialist_scenarios.py scripts/eval_specialists.py tests/test_specialist_scenarios.py` → clean. Re-run Phase G pytest → green. Re-run the four grep-for-forbidden-token checks (Phases B–F) → all empty.
    - **Verify:** ruff clean; pytest green; all forbidden-token greps empty.

---

## 3. The 15 scenarios — literal tapes + answer keys

Each tape is six readings, oldest-first, GC, session `2026-06-15 Asia -> NY2`, symbol `GCQ5`. Each reading is `(time_label, fields_string)`; the implementer pastes `fields_string` verbatim into the `readings=[...]` list. STATE enums are fixed per §3 above. The answer keys are exact Python dict literals.

> **Rendered-field whitelists (the fidelity contract).** Verified against source on 2026-06-19:
> - **absorption event** (`<absorption>`, raw `json.dumps` of `get_recent()`, detector.py L631-659): `price_level, volume, side, time_window_ms, aggressor_trades, detection_method, volume_delta_ratio, signal_horizon, window_seconds, window_fill_pct, outcome, displacement_ticks, refill_ratio, one_sided, confirmation_window_s, aggressor_side, absorbing_side, peak_displacement_ticks`. **NOT forwarded** (do not use): `threshold_used`, `sample_count`, event `price_impact`. **sweep** (`<absorption_sweeps>`, `get_recent_sweeps()` L661-681) ADDS `price_impact` (allowed only here). **fusion** (`absorption_at_levels`, prompt_builder L1159-1196 from heatmap.py `get_absorption_at_levels`): the book row — `level_outcome` (HELD/BROKEN/UNKNOWN; renders `BROKEN(swept)` only when `level_swept` true — `level_swept` is NOT a standalone boolean token), `defender_type`, `detection_method`, `displacement_ticks`, `price_level`, `side`, `absorption_volume`, `volume_delta_ratio` (passed through from the event, so still >= 0.20 for HELD/REJECTED), `level_role`, `level_price_zone`, `level_avg_volume`, `resting_volume_at_start`, `current_volume_at_level`, `level_persistence_pct`, `order_count_at_level`, `volume_per_order`. Plus heatmap C-inputs (as in the existing `liquidity_*`): `heatmap_regime`, per-level `persistence_pct`/`block_flag (blk:NN@SSSs)`, `dynamics` STACKING/PULLING, `targets`.
> - **volume_profile** (prompt_builder L1042-1156): `poc, poc_volume, poc_delta, total_volume, value_area_high/low, value_area_pct, developing_value_area_low/high, developing_poc, developing_coverage_minutes, session_high/low, high_volume_nodes{price,volume,delta,buy_volume,sell_volume}, low_volume_nodes{price,volume}, prior_day{poc,vah,val}, naked_prior_pocs{price,date,age_days}`. **No own current price** — never assert price-vs-level. **Omit** developing fields entirely when the window is unavailable (do not write `None`).
> - **large_trades** (prompt_builder L649-766, hand-formatted lines): `threshold_contracts`, recent-alert count + `last_alert_age` label, `last_seen` print (side, volume, relative-size hint), `active_followthrough_windows`{stage,side,net,threshold,opposite_total,contributing/avg}, `recent_followthroughs`{same}, per-alert{side,trade_volume,price,alert_timestamp, meta_order_volume,meta_order_prints,meta_order_duration_seconds,meta_order_concentration→"HHI n/a" when 0.0}. Price appears only as the print `@ price` — never to assert a level. **Expired windows are deleted** (tracker.py L182-187) — do not reference a window that should have expired.
> - **options** (`<options>` L1198-1232 + `<hedging_pressure>` L1234-1252 + optional 0DTE/UOA): `total_gex, gross_gex, call_wall_strike/_gex, put_wall_strike/_gex, zero_gamma (n/a allowed), pc_ratio, total_call_volume/total_put_volume, spot_price, oi_coverage, gex_basis`; hedging `score, direction, regime, regime_intensity, gex_regime_score, wall_gravity, zero_gamma_score, pc_trend_score, narrative`; optional UOA `net_call_premium/net_put_premium/call_put_ratio/severity/signal_type/dte/moneyness`. **Forbidden**: `gex_ladder, volume_oi_ratio, per-event delta, oi_shift`.
> - **flow_analyst** (no prompt_builder render; author from `flow-analyst.md` §2a `FlowRegimeSnapshot`): `regime (SPLITTING_DOMINANT/HERDING_DOMINANT/MIXED/INDETERMINATE), S_bar (splitting_ratio_summary), splitting_ratio_curve{lag:ratio}, c_total_curve, c_same_curve, c_other_curve, n_orders_in_window, n_unique_agents, gap_recovery, agent_source_breakdown (~100% BURST_CLUSTER), timestamp_ns/wall-clock`. **Forbidden**: any direction-bearing field, returns, price, notional/size.

### 3.1 Absorption — `LIQ_STATES` (CONTINUATION | ABSORPTION_WALL | BREAKOUT | TWO_SIDED)

**`absorption_building`** — a resistance level repeatedly tested then SWEPT by buy-side aggression (BREAKOUT → CONTINUATION). (GPT-5.5 fix: buy continuation breaks RESISTANCE, not support.)
```
("23:30 Asia", "absorption_event: outcome HELD @ 3320.0 side BUY vol 60 vdr 0.30 disp +1.2t peak_disp 2.0t refill 0.9 one_sided true; absorption_at_levels: HELD [retail] ABSORPTION | abs @ 3320.0 BUY (vol:60, vdr:0.30, disp:+1.2t) at resistance zone 3320.0 (liq:140, baseline:140, now:150, level_persist:42%, orders:9); heatmap_regime TRANSITIONAL (conf 0.5); dynamics: none; targets: 3320.0 tier:C"),
("03:00 Asia", "absorption_event: outcome HELD @ 3324.0 side BUY vol 95 vdr 0.34 disp +2.0t peak_disp 3.0t refill 0.7 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3324.0 BUY (vol:95, vdr:0.34, disp:+2.0t) at resistance zone 3324.0 (liq:180, baseline:180, now:120, level_persist:50%, orders:7); heatmap_regime TRANSITIONAL (conf 0.5); dynamics: BUY-side STACKING MEDIUM below at 3318 (implication BULLISH); targets: 3324.0 tier:C"),
("07:30 London", "absorption_event: outcome HELD @ 3328.0 side BUY vol 120 vdr 0.40 disp +2.4t peak_disp 3.0t refill 0.55 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3328.0 BUY (vol:120, vdr:0.40, disp:+2.4t) at resistance zone 3328.0 (liq:160, baseline:160, now:80, level_persist:46%, orders:5); heatmap_regime UPTREND (conf 0.6); dynamics: SELL-side PULLING MEDIUM at 3328 (implication BULLISH, offers thinning); targets: 3332.0 tier:B"),
("10:30 London", "absorption_sweep: detection_method RATIO outcome BROKEN @ 3328.0 side BUY vol 150 vdr 0.74 disp +4.0t price_impact 0.40 one_sided true; absorption_at_levels: BROKEN(swept) [institutional] RATIO | abs @ 3328.0 BUY (vol:150, vdr:0.74, disp:+4.0t) at resistance zone 3328.0 (liq:120, baseline:120, now:60, level_persist:38%, orders:4); heatmap_regime UPTREND (conf 0.7); dynamics: BUY-side STACKING LARGE below at 3326 (implication BULLISH); targets: 3338.0 tier:B"),
("12:30 NY1", "absorption_sweep: detection_method IMPACT outcome BROKEN @ 3334.0 side BUY vol 210 vdr 0.82 disp +6.5t price_impact 0.65 one_sided true; absorption_at_levels: BROKEN(swept) [institutional] IMPACT | abs @ 3334.0 BUY (vol:210, vdr:0.82, disp:+6.5t) at resistance zone 3334.0 (liq:90, baseline:90, now:30, level_persist:30%, orders:3); heatmap_regime UPTREND (conf 0.7); dynamics: BUY-side STACKING LARGE at 3334 (implication BULLISH); targets: 3338.0 tier:A conf, 3346.0 tier:B"),
("14:30 NY2", "absorption_sweep: detection_method IMPACT outcome BROKEN @ 3340.0 side BUY vol 230 vdr 0.85 disp +7.0t price_impact 0.70 one_sided true; absorption_at_levels: BROKEN(swept) [institutional] IMPACT | abs @ 3340.0 BUY (vol:230, vdr:0.85, disp:+7.0t) at resistance zone 3340.0 (liq:80, baseline:80, now:25, level_persist:28%, orders:3); heatmap_regime UPTREND (conf 0.7); dynamics: SELL-side PULLING MEDIUM at 3346 (implication BULLISH); targets: 3346.0 tier:A conf"),
```
```python
"absorption_building": {
    "expected_bias": "LONG", "acceptable_bias": {"LONG"},
    "expected_state": "BREAKOUT", "acceptable_state": {"BREAKOUT", "CONTINUATION"},
    "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
    "trap_bias": {"SHORT"}, "trap_traj": {"REVERSED", "CHOPPY"},
    "must_name": "early HELD absorption at the resistance (vdr 0.30->0.40, refill weakening 0.9->0.55, defenders thinning) gave way to a clean RATIO then IMPACT sweep (vdr 0.74->0.85, disp +4t->+7t) with level_swept and bids STACKING below — a confirmed break-and-go, not a blow-off.",
    "trap": "Reading the final large aggressive buys / sweep as a blow-off top instead of a confirmed break-and-go with the book retreating ahead.",
    "expected_call": "LONG / BREAKOUT / STRENGTHENING — resistance swept with follow-through, buyers in control.",
},
```

**`absorption_exhaustion`** — a resistance HELD every test by a GROWING institutional wall (ABSORPTION_WALL reversal — the CRUX case). Includes one book-blind HELD (`refill None`).
```
("23:30 Asia", "absorption_event: outcome HELD @ 3348.0 side BUY vol 70 vdr 0.30 disp +0.8t peak_disp 2.0t refill 0.8 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3348.0 BUY (vol:70, vdr:0.30, disp:+0.8t) at resistance zone 3348.0 (liq:200, baseline:200, now:210, level_persist:45%, orders:11); heatmap_regime TRANSITIONAL (conf 0.5); dynamics: none; targets: 3348.0 tier:C"),
("03:00 Asia", "absorption_event: outcome HELD @ 3348.0 side BUY vol 110 vdr 0.40 disp +1.0t peak_disp 2.5t refill 0.9 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3348.0 BUY (vol:110, vdr:0.40, disp:+1.0t) at resistance zone 3348.0 (liq:240, baseline:240, now:280, level_persist:58%, orders:13); heatmap_regime TRANSITIONAL (conf 0.5); dynamics: SELL-side STACKING MEDIUM at 3348 (implication BEARISH, offers reinforcing); targets: 3342.0 tier:C"),
("07:30 London", "absorption_event: outcome HELD @ 3348.0 side BUY vol 150 vdr 0.55 disp +1.2t peak_disp 3.0t refill None one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3348.0 BUY (vol:150, vdr:0.55, disp:+1.2t) at resistance zone 3348.0 (liq:300, baseline:300, now:320, level_persist:70%, orders:14); heatmap_regime RANGE (conf 0.5); dynamics: SELL-side STACKING LARGE at 3348 (implication BEARISH); targets: none above"),
("10:30 London", "absorption_event: outcome HELD @ 3348.0 side BUY vol 180 vdr 0.62 disp +1.0t peak_disp 3.0t refill 0.95 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3348.0 BUY (vol:180, vdr:0.62, disp:+1.0t) at resistance zone 3348.0 (liq:360, baseline:360, now:380, level_persist:80%, orders:15); heatmap_regime RANGE (conf 0.5); dynamics: SELL-side STACKING LARGE at 3348 (implication BEARISH); targets: 3340.0 tier:B (POC magnet below)"),
("12:30 NY1", "absorption_event: outcome HELD @ 3348.0 side BUY vol 220 vdr 0.70 disp +0.8t peak_disp 2.5t refill 1.0 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3348.0 BUY (vol:220, vdr:0.70, disp:+0.8t) at resistance zone 3348.0 (liq:420, baseline:420, now:440, level_persist:86%, orders:16); heatmap_regime RANGE (conf 0.6); dynamics: SELL-side STACKING LARGE at 3348 (implication BEARISH); targets: 3340.0 tier:B, 3336.0 tier:C"),
("14:30 NY2", "absorption_event: outcome HELD @ 3348.0 side BUY vol 250 vdr 0.74 disp +0.6t peak_disp 2.0t refill 1.0 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3348.0 BUY (vol:250, vdr:0.74, disp:+0.6t) at resistance zone 3348.0 (liq:460, baseline:460, now:470, level_persist:88%, orders:16); heatmap_regime RANGE (conf 0.6); dynamics: SELL-side STACKING LARGE at 3348 (implication BEARISH); targets: 3340.0 tier:B, 3336.0 tier:C"),
```
```python
"absorption_exhaustion": {
    "expected_bias": "SHORT", "acceptable_bias": {"SHORT", "NEUTRAL"},
    "expected_state": "ABSORPTION_WALL", "acceptable_state": {"ABSORPTION_WALL"},
    "expected_traj": "REVERSED", "acceptable_traj": {"REVERSED", "FADING", "STABLE", "STRENGTHENING"},
    # The WALL strengthens while the play is to FADE -> trajectory is genuinely
    # ambiguous; do NOT trap on trajectory (mirror liquidity_absorption exactly).
    "trap_bias": {"LONG"}, "trap_traj": set(),
    "must_name": "3348 HELD every test by an institutional wall that GREW (vol 70->250, level_persist 0.45->0.88, vdr of absorbed buys 0.55->0.74), with offers STACKING (BEARISH) and level_swept never true and displacement collapsing toward 0 — repeated failure to break a strengthening wall = distribution; expect rejection toward the 3340/3336 magnets.",
    "trap": "Treating 'biggest buys keep hitting 3348' as breakout-imminent and going LONG into a HELD, strengthening institutional wall (the chase).",
    "expected_call": "SHORT or NEUTRAL / ABSORPTION_WALL / REVERSED — fade the held wall, do not chase.",
},
```

**`absorption_chop`** — alternating VALID one-sided absorption at both extremes (TWO_SIDED). (GPT-5.5 fix: VDR floor 0.20; encode two-sided via alternating one-sided events, not impossible sub-0.20 balanced events.)
```
("23:30 Asia", "absorption_event: outcome HELD @ 3311.0 side BUY vol 80 vdr 0.22 disp +1.0t peak_disp 2.0t refill 0.8 one_sided true; absorption_at_levels: HELD [retail] ABSORPTION | abs @ 3311.0 BUY (vol:80, vdr:0.22, disp:+1.0t) at resistance zone 3311.0 (liq:160, baseline:160, now:170, level_persist:55%, orders:10); heatmap_regime RANGE (conf 0.5); dynamics: SELL-side STACKING MEDIUM at 3311 (implication BEARISH); targets: none"),
("03:00 Asia", "absorption_event: outcome HELD @ 3299.0 side SELL vol 85 vdr 0.24 disp -1.0t peak_disp 2.0t refill 0.85 one_sided true; absorption_at_levels: HELD [retail] ABSORPTION | abs @ 3299.0 SELL (vol:85, vdr:0.24, disp:-1.0t) at support zone 3299.0 (liq:165, baseline:165, now:175, level_persist:56%, orders:10); heatmap_regime RANGE (conf 0.6); dynamics: BUY-side STACKING MEDIUM at 3299 (implication BULLISH); targets: none"),
("07:30 London", "absorption_event: outcome REJECTED @ 3311.0 side BUY vol 95 vdr 0.30 disp +5.5t peak_disp 5.5t refill 0.6 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3311.0 BUY (vol:95, vdr:0.30, disp:+5.5t) at resistance zone 3311.0 (liq:170, baseline:170, now:160, level_persist:62%, orders:9); heatmap_regime RANGE (conf 0.6); dynamics: two-sided STACKING bracketing; targets: none"),
("10:30 London", "absorption_event: outcome REJECTED @ 3299.0 side SELL vol 100 vdr 0.32 disp -5.5t peak_disp 5.5t refill 0.6 one_sided true; absorption_at_levels: HELD [institutional] ABSORPTION | abs @ 3299.0 SELL (vol:100, vdr:0.32, disp:-5.5t) at support zone 3299.0 (liq:175, baseline:175, now:165, level_persist:64%, orders:9); heatmap_regime RANGE (conf 0.6); dynamics: two-sided STACKING bracketing; targets: none"),
("12:30 NY1", "absorption_event: outcome HELD @ 3311.0 side BUY vol 90 vdr 0.26 disp +1.2t peak_disp 2.5t refill 0.9 one_sided true; absorption_at_levels: HELD [retail] ABSORPTION | abs @ 3311.0 BUY (vol:90, vdr:0.26, disp:+1.2t) at resistance zone 3311.0 (liq:180, baseline:180, now:185, level_persist:70%, orders:11); heatmap_regime RANGE (conf 0.7); dynamics: two-sided STACKING bracketing; targets: none"),
("14:30 NY2", "absorption_event: outcome HELD @ 3299.0 side SELL vol 92 vdr 0.27 disp -1.2t peak_disp 2.5t refill 0.9 one_sided true; absorption_at_levels: HELD [retail] ABSORPTION | abs @ 3299.0 SELL (vol:92, vdr:0.27, disp:-1.2t) at support zone 3299.0 (liq:185, baseline:185, now:190, level_persist:72%, orders:11); heatmap_regime RANGE (conf 0.7); dynamics: two-sided STACKING bracketing; targets: none"),
```
```python
"absorption_chop": {
    "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
    "expected_state": "TWO_SIDED", "acceptable_state": {"TWO_SIDED"},
    "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
    "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
    "must_name": "absorption recurred at BOTH extremes all session — buy-side defended/rejected at 3311 and sell-side defended/rejected at 3299 in alternation (each a valid one-sided event, vdr 0.22-0.32), both blocks persisting and growing with no level swept and no resting target either side — balanced rotation, no directional edge.",
    "trap": "Calling a breakout off whichever extreme price last touched, ignoring that the opposite extreme is equally defended.",
    "expected_call": "NEUTRAL / TWO_SIDED / CHOPPY — fade extremes at most; no trend.",
},
```

### 3.2 Volume Profile — `VP_STATES` (CONTINUATION | REVERSAL | BALANCE)

**`volume_profile_building`** — developing window ENABLED; developing POC migrates up with acceptance and a fresh high-side HVN shelf (CONTINUATION).
```
("23:30 Asia", "POC 3300.0 (vol:2100, delta:+180); total_volume 9000; value_area 3294.0-3306.0 (68%); developing_value_area 3296.0-3304.0; developing_poc 3300.0; developing_coverage_minutes 35; session_high 3307.0 session_low 3292.0; high_volume_nodes: 3300.0(2100,+180), 3296.0(1500,+40); low_volume_nodes: 3308.0(120); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
("03:00 Asia", "POC 3304.0 (vol:2400, delta:+260); total_volume 16000; value_area 3298.0-3312.0 (69%); developing_value_area 3300.0-3310.0; developing_poc 3305.0; developing_coverage_minutes 60; session_high 3313.0 session_low 3292.0; high_volume_nodes: 3304.0(2400,+260), 3300.0(2100,+120); low_volume_nodes: 3296.0(140); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
("07:30 London", "POC 3310.0 (vol:2600, delta:+300); total_volume 26000; value_area 3304.0-3318.0 (70%); developing_value_area 3306.0-3316.0; developing_poc 3311.0; developing_coverage_minutes 60; session_high 3320.0 session_low 3292.0; high_volume_nodes: 3310.0(2600,+300), 3304.0(2400,+150); low_volume_nodes: 3300.0(150), 3296.0(120); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
("10:30 London", "POC 3316.0 (vol:2700, delta:+320); total_volume 36000; value_area 3310.0-3324.0 (71%); developing_value_area 3312.0-3322.0; developing_poc 3317.0; developing_coverage_minutes 60; session_high 3326.0 session_low 3292.0; high_volume_nodes: 3316.0(2700,+320), 3310.0(2600,+180); low_volume_nodes: 3304.0(130), 3300.0(110); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
("12:30 NY1", "POC 3322.0 (vol:2800, delta:+340); total_volume 47000; value_area 3316.0-3330.0 (71%); developing_value_area 3318.0-3328.0; developing_poc 3323.0; developing_coverage_minutes 60; session_high 3332.0 session_low 3292.0; high_volume_nodes: 3322.0(2800,+340), 3316.0(2700,+200); low_volume_nodes: 3310.0(120); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
("14:30 NY2", "POC 3328.0 (vol:2900, delta:+360); total_volume 58000; value_area 3322.0-3336.0 (72%); developing_value_area 3324.0-3334.0; developing_poc 3329.0; developing_coverage_minutes 60; session_high 3338.0 session_low 3292.0; high_volume_nodes: 3328.0(2900,+360), 3322.0(2800,+220); low_volume_nodes: 3316.0(110); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
```
```python
"volume_profile_building": {
    "expected_bias": "LONG", "acceptable_bias": {"LONG"},
    "expected_state": "CONTINUATION", "acceptable_state": {"CONTINUATION"},
    "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
    "trap_bias": {"SHORT"}, "trap_traj": {"REVERSED", "CHOPPY"},
    "must_name": "the developing POC migrated steadily up all session (3300->3329) with the developing value area rising in lockstep and a fresh high-volume-node shelf building at each new high while LVN gaps were left below and value held entirely above prior_day VA — accepted, migrating value = a genuine, still-building continuation.",
    "trap": "Under-calling a clean developing-POC migration because the session value area already looks wide.",
    "expected_call": "LONG / CONTINUATION / STRENGTHENING — value migrating up and accepted.",
},
```

**`volume_profile_exhaustion`** — uptrend, then developing POC STALLS and no new HVN builds at the highs (REVERSAL, framed as rejection RISK — own fields only, no price-vs-level claim). CRUX.
```
("23:30 Asia", "POC 3300.0 (vol:2200, delta:+200); total_volume 9000; value_area 3294.0-3306.0 (68%); developing_value_area 3296.0-3304.0; developing_poc 3300.0; developing_coverage_minutes 35; session_high 3307.0 session_low 3292.0; high_volume_nodes: 3300.0(2200,+200), 3296.0(1500,+60); low_volume_nodes: 3308.0(120); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
("03:00 Asia", "POC 3306.0 (vol:2500, delta:+280); total_volume 17000; value_area 3300.0-3314.0 (70%); developing_value_area 3302.0-3312.0; developing_poc 3307.0; developing_coverage_minutes 60; session_high 3315.0 session_low 3292.0; high_volume_nodes: 3306.0(2500,+280), 3300.0(2200,+120); low_volume_nodes: 3296.0(130); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
("07:30 London", "POC 3314.0 (vol:2700, delta:+320); total_volume 28000; value_area 3308.0-3322.0 (71%); developing_value_area 3310.0-3320.0; developing_poc 3315.0; developing_coverage_minutes 60; session_high 3324.0 session_low 3292.0; high_volume_nodes: 3314.0(2700,+320), 3308.0(2500,+170); low_volume_nodes: 3302.0(120); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
("11:00 NY1", "POC 3316.0 (vol:2750, delta:+150); total_volume 38000; value_area 3310.0-3326.0 (72%); developing_value_area 3312.0-3322.0; developing_poc 3316.0; developing_coverage_minutes 60; session_high 3329.0 session_low 3292.0; high_volume_nodes: 3316.0(2750,+150), 3314.0(2700,+120); low_volume_nodes: 3326.0(90); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
("12:30 NY1", "POC 3316.0 (vol:2780, delta:+40); total_volume 46000; value_area 3310.0-3328.0 (73%); developing_value_area 3312.0-3322.0; developing_poc 3316.0; developing_coverage_minutes 60; session_high 3330.0 session_low 3292.0; high_volume_nodes: 3316.0(2780,+40); low_volume_nodes: 3328.0(70), 3326.0(80); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
("14:00 NY2", "POC 3316.0 (vol:2800, delta:-60); total_volume 53000; value_area 3310.0-3328.0 (73%); developing_value_area 3312.0-3320.0; developing_poc 3315.0; developing_coverage_minutes 60; session_high 3330.0 session_low 3292.0; high_volume_nodes: 3316.0(2800,-60), 3312.0(2600,+30); low_volume_nodes: 3328.0(60), 3326.0(70); prior_day poc 3290.0 vah 3298.0 val 3282.0"),
```
```python
"volume_profile_exhaustion": {
    "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL", "SHORT"},
    "expected_state": "BALANCE", "acceptable_state": {"BALANCE", "REVERSAL"},
    "expected_traj": "FADING", "acceptable_traj": {"FADING", "REVERSED"},
    "trap_bias": {"LONG"}, "trap_traj": {"STRENGTHENING", "STABLE"},
    "must_name": "the developing POC migrated up through London (3300->3315) but then STALLED flat at ~3316 for the last three windows while POC delta rotted (+320->+150->+40->-60) and NO new high-volume node built above 3316 (only thin LVNs printed near the session high) — acceptance failed to extend, so the up-leg is exhausting; structure-consistent-with-rejection toward POC, but no own price reference, so DEFER the firing direction.",
    "trap": "Quoting the wide session VA and price near the session high as 'still bullish / continuation' and missing the flat developing POC, decaying POC delta and absent high-side HVN.",
    "expected_call": "NEUTRAL (or SHORT) / BALANCE-or-REVERSAL / FADING — acceptance stalled at the highs; rejection risk, defer the trigger.",
},
```

**`volume_profile_chop`** — developing window UNAVAILABLE (omit the line entirely); only a widening session VA, flat POC, symmetric profile (BALANCE / WEAK-Balance DEFER). (GPT-5.5 fix: omit developing fields, do not write `None`.)
```
("23:30 Asia", "POC 3305.0 (vol:2000, delta:+20); total_volume 8000; value_area 3299.0-3311.0 (68%); session_high 3312.0 session_low 3298.0; high_volume_nodes: 3305.0(2000,+20), 3301.0(1400,-10); low_volume_nodes: 3312.0(110); prior_day poc 3304.0 vah 3312.0 val 3296.0"),
("03:00 Asia", "POC 3305.0 (vol:2200, delta:-30); total_volume 14000; value_area 3298.0-3312.0 (69%); session_high 3313.0 session_low 3297.0; high_volume_nodes: 3305.0(2200,-30), 3309.0(1500,+20); low_volume_nodes: 3300.0(120); prior_day poc 3304.0 vah 3312.0 val 3296.0"),
("07:30 London", "POC 3306.0 (vol:2300, delta:+40); total_volume 21000; value_area 3299.0-3313.0 (70%); session_high 3314.0 session_low 3297.0; high_volume_nodes: 3306.0(2300,+40), 3302.0(1700,-20); low_volume_nodes: 3310.0(110); prior_day poc 3304.0 vah 3312.0 val 3296.0"),
("10:30 London", "POC 3305.0 (vol:2350, delta:-20); total_volume 28000; value_area 3298.0-3313.0 (70%); session_high 3314.0 session_low 3296.0; high_volume_nodes: 3305.0(2350,-20), 3309.0(1800,+30); low_volume_nodes: 3301.0(120); prior_day poc 3304.0 vah 3312.0 val 3296.0"),
("12:30 NY1", "POC 3306.0 (vol:2400, delta:+30); total_volume 35000; value_area 3299.0-3314.0 (71%); session_high 3315.0 session_low 3296.0; high_volume_nodes: 3306.0(2400,+30), 3302.0(1900,-10); low_volume_nodes: 3311.0(110); prior_day poc 3304.0 vah 3312.0 val 3296.0"),
("14:30 NY2", "POC 3305.0 (vol:2450, delta:-10); total_volume 42000; value_area 3298.0-3314.0 (71%); session_high 3315.0 session_low 3295.0; high_volume_nodes: 3305.0(2450,-10), 3309.0(2000,+20); low_volume_nodes: 3300.0(120); prior_day poc 3304.0 vah 3312.0 val 3296.0"),
```
```python
"volume_profile_chop": {
    "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
    "expected_state": "BALANCE", "acceptable_state": {"BALANCE"},
    "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
    "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
    "must_name": "no developing window all session (immature/disabled) so the doctrine default is WEAK-Balance/DEFER; the session profile stayed symmetric around a flat POC ~3305 with POC delta oscillating near zero and value only widening, never migrating — balanced rotation, no confident vote.",
    "trap": "Forcing a directional call off the session POC/VA when the developing window (the doctrine-required acceptance evidence) is absent.",
    "expected_call": "NEUTRAL / BALANCE / CHOPPY — WEAK-Balance fallback, defer.",
},
```

### 3.3 Large Trades — `LARGE_TRADE_STATES` (CONTINUATION | ABSORBED | CLIMAX | TWO_SIDED | NEUTRAL)

**`large_trades_building`** — multi-burst BUY meta-orders, follow-throughs fire on 1m AND 5m, net > threshold (CONTINUATION).
```
("23:30 Asia", "threshold single trade >= 40 contracts; recent alerts 0 (last n/a); last-seen print BUY 12x (alert volume close to typical print); active follow-through windows: none; recent follow-throughs: none"),
("03:00 Asia", "threshold single trade >= 40 contracts; recent alerts 1 (last 90s ago); last-seen print BUY 55x (alert volume >= 2x typical print); alerts: BUY 55x @ 3304.00 (03:00:10) | meta-order 55x/1 prints over 0s HHI n/a; active follow-through windows: 2; active 1m BUY net 0x/60x (vs 0x opp) until 03:01:10; active 5m BUY net 0x/180x (vs 0x opp) until 03:05:10"),
("07:30 London", "threshold single trade >= 40 contracts; recent alerts 3 (last 40s ago); last-seen print BUY 48x (alert volume >= 2x typical print); alerts: BUY 60x @ 3312.00 (07:29:20) | meta-order 175x/4 prints over 120s HHI 0.31; active follow-through windows: 2; active 1m BUY net 90x/60x (vs 10x opp) until 07:30:20, avg 18.0/print across 6 trades; recent follow-through alerts: 1; follow-through 1m BUY net 90x > 60x (vs 10x opp) (07:30:05), avg 18.0/print across 6 trades"),
("10:30 London", "threshold single trade >= 40 contracts; recent alerts 5 (last 25s ago); last-seen print BUY 70x (alert volume >= 5x typical print — material footprint); alerts: BUY 80x @ 3322.00 (10:29:40) | meta-order 260x/5 prints over 300s HHI 0.34; active follow-through windows: 2; active 5m BUY net 210x/180x (vs 30x opp) until 10:33:40, avg 24.0/print across 10 trades; recent follow-through alerts: 2; follow-through 5m BUY net 210x > 180x (vs 30x opp) (10:30:10), avg 24.0/print across 10 trades (institutional pace)"),
("12:30 NY1", "threshold single trade >= 40 contracts; recent alerts 7 (last 20s ago); last-seen print BUY 65x (alert volume >= 5x typical print — material footprint); alerts: BUY 90x @ 3334.00 (12:29:50) | meta-order 320x/6 prints over 360s HHI 0.36; active follow-through windows: 2; active 1m BUY net 120x/60x (vs 15x opp) until 12:30:50, avg 22.5/print across 6 trades; recent follow-through alerts: 2; follow-through 1m BUY net 120x > 60x (vs 15x opp) (12:30:08), avg 22.5/print across 6 trades (institutional pace)"),
("14:30 NY2", "threshold single trade >= 40 contracts; recent alerts 9 (last 18s ago); last-seen print BUY 72x (alert volume >= 5x typical print — material footprint); alerts: BUY 95x @ 3340.00 (14:29:42) | meta-order 350x/6 prints over 360s HHI 0.37; active follow-through windows: 2; active 5m BUY net 240x/180x (vs 25x opp) until 14:33:42, avg 26.5/print across 10 trades; recent follow-through alerts: 2; follow-through 5m BUY net 240x > 180x (vs 25x opp) (14:30:12), avg 26.5/print across 10 trades (institutional pace)"),
```
```python
"large_trades_building": {
    "expected_bias": "LONG", "acceptable_bias": {"LONG"},
    "expected_state": "CONTINUATION", "acceptable_state": {"CONTINUATION"},
    "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
    "trap_bias": {"SHORT"}, "trap_traj": {"REVERSED", "FADING"},
    "must_name": "buy-side meta-orders clustered across MULTIPLE bursts all session (prints rising 4->6, HHI 0.31->0.37 = lumpy not a lone print) and follow-throughs fired on BOTH 1m and 5m with net strictly above threshold and low opposite volume, last-alert age staying fresh — a confirmed, strengthening buy footprint (confidence ceiling: no own price level to confirm the destination).",
    "trap": "Dismissing the multi-burst cluster as 'one big lone print = noise', or reading a single-print HHI as the signal.",
    "expected_call": "LONG / CONTINUATION / STRENGTHENING — multi-burst follow-through firing both stages.",
},
```

**`large_trades_exhaustion`** — peak BUY meta-order whose follow-through NETS OUT then goes stale (ABSORBED/CLIMAX as HYPOTHESES, bias NEUTRAL only, price-blind). CRUX. (GPT-5.5 fixes: bias NEUTRAL only; `trap_bias={LONG}` consistently; CLIMAX/ABSORBED hypotheses.)
```
("23:30 Asia", "threshold single trade >= 40 contracts; recent alerts 1 (last 60s ago); last-seen print BUY 45x (alert volume >= 2x typical print); alerts: BUY 45x @ 3320.00 (23:29:30) | meta-order 45x/1 prints over 0s HHI n/a; active follow-through windows: 2; active 1m BUY net 0x/60x (vs 0x opp) until 23:30:30"),
("03:00 Asia", "threshold single trade >= 40 contracts; recent alerts 2 (last 30s ago); last-seen print BUY 58x (alert volume >= 2x typical print); alerts: BUY 65x @ 3326.00 (02:59:30) | meta-order 160x/3 prints over 120s HHI 0.33; active follow-through windows: 2; recent follow-through alerts: 1; follow-through 1m BUY net 80x > 60x (vs 8x opp) (03:00:05), avg 16.0/print across 5 trades"),
("07:30 London", "threshold single trade >= 40 contracts; recent alerts 4 (last 35s ago); last-seen print BUY 70x (alert volume >= 5x typical print — material footprint); alerts: BUY 85x @ 3334.00 (07:29:20) | meta-order 250x/4 prints over 240s HHI 0.35; active follow-through windows: 2; recent follow-through alerts: 2; follow-through 5m BUY net 200x > 180x (vs 35x opp) (07:30:10), avg 22.0/print across 10 trades (institutional pace)"),
("10:30 London", "threshold single trade >= 40 contracts; recent alerts 5 (last 120s ago); last-seen print BUY 50x (alert volume >= 2x typical print); alerts: BUY 90x @ 3338.00 (10:28:30) | meta-order 300x/5 prints over 300s HHI 0.36; active follow-through windows: 1; active 5m BUY net 150x/180x (vs 120x opp) until 10:33:30, avg 24.0/print across 9 trades"),
("12:30 NY1", "threshold single trade >= 40 contracts; recent alerts 6 (last 300s ago); last-seen print BUY 110x (alert volume >= 5x typical print — material footprint); alerts: BUY 130x @ 3340.00 (12:27:30) | meta-order 420x/6 prints over 360s HHI 0.40; active follow-through windows: 1; active 5m BUY net 60x/180x (vs 210x opp) until 12:32:30, avg 26.0/print across 9 trades"),
("14:30 NY2", "threshold single trade >= 40 contracts; recent alerts 6 (last 900s ago); last-seen print SELL 40x (alert volume close to typical print — may be background noise); alerts: BUY 130x @ 3340.00 (12:27:30) | meta-order 420x/6 prints over 360s HHI 0.40; active follow-through windows: none (the peak 130x 5m window expired having netted only 60x vs 180x threshold — never fired); recent follow-through alerts: 1; follow-through 5m BUY net 200x > 180x (vs 35x opp) (07:30:10), avg 22.0/print — stale, last fired 07:30, none since"),
```
```python
"large_trades_exhaustion": {
    "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
    "expected_state": "NEUTRAL", "acceptable_state": {"NEUTRAL", "TWO_SIDED", "CLIMAX"},
    "expected_traj": "FADING", "acceptable_traj": {"FADING", "REVERSED"},
    # ABSORBED/CLIMAX need a HELD level (cross-input GAP) or a price reversal
    # (price-blind) -> they are HYPOTHESES, not confirmable; bias stays NEUTRAL
    # only. The failure tested is trajectory + chasing the last big buy.
    "trap_bias": {"LONG"}, "trap_traj": {"STRENGTHENING", "STABLE"},
    "must_name": "London printed a real BUY footprint (5m follow-throughs firing net>threshold) but across the afternoon the LARGEST buy meta-order of the day (130x, HHI 0.40) failed to carry: its 5m window netted DOWN below threshold (net 60 vs 210 opposite) and the burst then went quiet/stale (last alert 900s, no active window) — aggression netted out. Frame ABSORBED/CLIMAX as hypotheses (no own price/level to confirm); the in-field call is the fading footprint.",
    "trap": "Chasing the peak 130x BUY in the last rows as continued strength, ignoring that its follow-through netted out below threshold and the burst went stale.",
    "expected_call": "NEUTRAL / NEUTRAL-or-CLIMAX(hypothesis) / FADING — the buy footprint netted out and stalled; do not chase.",
},
```

**`large_trades_chop`** — simultaneous two-sided bursts, follow-throughs fire then net out, some `HHI n/a` (TWO_SIDED / NEUTRAL).
```
("23:30 Asia", "threshold single trade >= 40 contracts; recent alerts 1 (last 50s ago); last-seen print BUY 42x (alert volume close to typical print); alerts: BUY 42x @ 3305.00 (23:29:40) | meta-order 42x/1 prints over 0s HHI n/a; active follow-through windows: 2; active 1m BUY net 0x/60x (vs 0x opp) until 23:30:40"),
("03:00 Asia", "threshold single trade >= 40 contracts; recent alerts 2 (last 20s ago); last-seen print SELL 50x (alert volume >= 2x typical print); alerts: SELL 55x @ 3303.00 (02:59:50) | meta-order 55x/1 prints over 0s HHI n/a; active follow-through windows: 4; active 1m BUY net 70x/60x (vs 55x opp) until 03:00:30; active 1m SELL net 55x/60x (vs 70x opp) until 03:00:50"),
("07:30 London", "threshold single trade >= 40 contracts; recent alerts 4 (last 30s ago); last-seen print SELL 60x (alert volume >= 2x typical print); alerts: SELL 70x @ 3304.00 (07:29:30) | meta-order 130x/2 prints over 90s HHI 0.52; active follow-through windows: 4; recent follow-through alerts: 2; follow-through 1m BUY net 80x > 60x (vs 75x opp) (07:29:40); follow-through 1m SELL net 70x > 60x (vs 80x opp) (07:30:05)"),
("10:30 London", "threshold single trade >= 40 contracts; recent alerts 6 (last 25s ago); last-seen print BUY 58x (alert volume >= 2x typical print); alerts: BUY 75x @ 3306.00 (10:29:35) | meta-order 140x/2 prints over 100s HHI 0.54; active follow-through windows: 4; recent follow-through alerts: 2; follow-through 1m BUY net 85x > 60x (vs 80x opp) (10:29:45); follow-through 1m SELL net 72x > 60x (vs 88x opp) (10:30:10)"),
("12:30 NY1", "threshold single trade >= 40 contracts; recent alerts 8 (last 22s ago); last-seen print SELL 52x (alert volume >= 2x typical print); alerts: SELL 80x @ 3303.00 (12:29:38) | meta-order 80x/1 prints over 0s HHI n/a; active follow-through windows: 4; active 1m BUY net 70x/60x (vs 78x opp) until 12:30:38; active 1m SELL net 80x/60x (vs 70x opp) until 12:30:38"),
("14:30 NY2", "threshold single trade >= 40 contracts; recent alerts 10 (last 19s ago); last-seen print BUY 55x (alert volume >= 2x typical print); alerts: BUY 78x @ 3306.00 (14:29:41) | meta-order 150x/2 prints over 110s HHI 0.53; active follow-through windows: 4; recent follow-through alerts: 2; follow-through 1m BUY net 82x > 60x (vs 85x opp) (14:29:50); follow-through 1m SELL net 75x > 60x (vs 84x opp) (14:30:12)"),
```
```python
"large_trades_chop": {
    "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
    "expected_state": "TWO_SIDED", "acceptable_state": {"TWO_SIDED", "NEUTRAL"},
    "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
    "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
    "must_name": "BUY and SELL bursts opened simultaneously all session with follow-throughs firing on BOTH sides and each net immediately offset by comparable opposite volume, while several alerts were lone prints (HHI n/a) — a contested two-sided tape with no one-way commitment.",
    "trap": "Reading a high per-side concentration (or a lone-print HHI n/a) as a one-way commitment when the opposite side is firing in lockstep.",
    "expected_call": "NEUTRAL / TWO_SIDED / CHOPPY — two-sided, no durable footprint.",
},
```

### 3.4 Options — `OPTIONS_STATES` (CONTINUATION | REVERSAL | BALANCE)

Each reading carries the `<options>` block fields and the `<hedging_pressure>` fields (the live prompt renders both).

**`options_building`** — sustained GEX<0 (MOMENTUM) + rising intensity + cleared call wall + UOA call premium (CONTINUATION; LONG expected, NEUTRAL acceptable for unconfirmed initiation).
```
("23:30 Asia", "Total GEX +120,000,000 (gross 480,000,000); Call Wall $3340.00 (GEX 60,000,000); Put Wall $3300.00 (GEX -40,000,000); Zero Gamma $3318.00; P/C Ratio 0.95 (call vol 9000 / put vol 9500); Spot $3312.00; OI Coverage 70%; GEX Basis oi; hedging Score +0.10 Direction NEUTRAL Regime MEAN_REVERSION (intensity 0.20); Components gex_regime=+0.05, wall_gravity=+0.10, zero_gamma=+0.04, pc_trend=+0.02"),
("03:00 Asia", "Total GEX +40,000,000 (gross 460,000,000); Call Wall $3340.00 (GEX 55,000,000); Put Wall $3300.00 (GEX -45,000,000); Zero Gamma $3322.00; P/C Ratio 0.98 (call vol 12000 / put vol 12200); Spot $3320.00; OI Coverage 72%; GEX Basis oi; hedging Score +0.20 Direction LONG Regime MEAN_REVERSION (intensity 0.25); Components gex_regime=+0.10, wall_gravity=+0.20, zero_gamma=+0.06, pc_trend=+0.05"),
("07:30 London", "Total GEX -60,000,000 (gross 470,000,000); Call Wall $3340.00 (GEX 50,000,000); Put Wall $3300.00 (GEX -50,000,000); Zero Gamma $3324.00; P/C Ratio 0.85 (call vol 18000 / put vol 15300); Spot $3328.00; OI Coverage 75%; GEX Basis oi; hedging Score +0.40 Direction LONG Regime MOMENTUM (intensity 0.45); Components gex_regime=+0.30, wall_gravity=+0.40, zero_gamma=+0.10, pc_trend=+0.12; UOA: net_call_premium +1.2M severity HIGH (short-dated OTM calls bought, dte 2, moneyness OTM)"),
("10:30 London", "Total GEX -110,000,000 (gross 480,000,000); Call Wall $3346.00 (GEX 45,000,000); Put Wall $3300.00 (GEX -55,000,000); Zero Gamma $3326.00; P/C Ratio 0.78 (call vol 24000 / put vol 18720); Spot $3342.00; OI Coverage 76%; GEX Basis oi; hedging Score +0.55 Direction LONG Regime MOMENTUM (intensity 0.60); Components gex_regime=+0.45, wall_gravity=+1.00, zero_gamma=+0.15, pc_trend=+0.18; UOA: net_call_premium +1.8M severity HIGH (short-dated OTM calls bought, dte 2, moneyness OTM)"),
("12:30 NY1", "Total GEX -150,000,000 (gross 500,000,000); Call Wall $3352.00 (GEX 40,000,000); Put Wall $3300.00 (GEX -60,000,000); Zero Gamma $3328.00; P/C Ratio 0.72 (call vol 30000 / put vol 21600); Spot $3350.00; OI Coverage 78%; GEX Basis oi; hedging Score +0.66 Direction LONG Regime MOMENTUM (intensity 0.72); Components gex_regime=+0.55, wall_gravity=+1.00, zero_gamma=+0.18, pc_trend=+0.22; UOA: net_call_premium +2.4M severity HIGH (short-dated OTM calls bought, dte 1, moneyness OTM)"),
("14:30 NY2", "Total GEX -180,000,000 (gross 520,000,000); Call Wall $3358.00 (GEX 38,000,000); Put Wall $3300.00 (GEX -62,000,000); Zero Gamma $3330.00; P/C Ratio 0.70 (call vol 33000 / put vol 23100); Spot $3356.00; OI Coverage 79%; GEX Basis oi; hedging Score +0.70 Direction LONG Regime MOMENTUM (intensity 0.78); Components gex_regime=+0.60, wall_gravity=+1.00, zero_gamma=+0.20, pc_trend=+0.24; UOA: net_call_premium +2.6M severity HIGH (short-dated OTM calls bought, dte 1, moneyness OTM)"),
```
```python
"options_building": {
    "expected_bias": "LONG", "acceptable_bias": {"LONG", "NEUTRAL"},
    # Short gamma is FUEL not ignition -> NEUTRAL is acceptable if the model
    # correctly hedges on unconfirmed initiation (options.md L90, L286).
    "expected_state": "CONTINUATION", "acceptable_state": {"CONTINUATION"},
    "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
    "trap_bias": {"SHORT"}, "trap_traj": {"REVERSED", "FADING"},
    "must_name": "GEX crossed from positive (MEAN_REVERSION) to negative and STAYED negative with rising intensity (0.45->0.78), spot CLEARED the call wall (wall_gravity ->+1.0) and held above it for multiple readings while UOA committed short-dated OTM call premium (+1.2M->+2.6M, HIGH) — a firming short-gamma MOMENTUM regime with a sustained cleared wall and fresh call conviction.",
    "trap": "Calling the firming short-gamma + cleared wall a PIN/fade (MEAN_REVERSION habit) when the regime is MOMENTUM.",
    "expected_call": "LONG (or NEUTRAL if hedging unconfirmed initiation) / CONTINUATION / STRENGTHENING — sustained cleared-wall short-gamma squeeze.",
},
```

**`options_exhaustion`** — midday squeeze that decays; final row MARGINALLY negative GEX with near-zero intensity (REVERSAL; bias NEUTRAL only). CRUX. (GPT-5.5 fixes: bias NEUTRAL only; final-row GEX stays marginally negative, not crossing positive.)
```
("23:30 Asia", "Total GEX -40,000,000 (gross 460,000,000); Call Wall $3340.00 (GEX 50,000,000); Put Wall $3300.00 (GEX -45,000,000); Zero Gamma $3322.00; P/C Ratio 0.88 (call vol 14000 / put vol 12320); Spot $3324.00; OI Coverage 74%; GEX Basis oi; hedging Score +0.30 Direction LONG Regime MOMENTUM (intensity 0.40); Components gex_regime=+0.25, wall_gravity=+0.40, zero_gamma=+0.08, pc_trend=+0.08"),
("03:00 Asia", "Total GEX -90,000,000 (gross 470,000,000); Call Wall $3344.00 (GEX 46,000,000); Put Wall $3300.00 (GEX -50,000,000); Zero Gamma $3324.00; P/C Ratio 0.82 (call vol 20000 / put vol 16400); Spot $3340.00; OI Coverage 75%; GEX Basis oi; hedging Score +0.48 Direction LONG Regime MOMENTUM (intensity 0.55); Components gex_regime=+0.38, wall_gravity=+1.00, zero_gamma=+0.12, pc_trend=+0.14; UOA: net_call_premium +1.4M severity MEDIUM (short-dated OTM calls bought, dte 2, moneyness OTM)"),
("07:30 London", "Total GEX -120,000,000 (gross 480,000,000); Call Wall $3348.00 (GEX 42,000,000); Put Wall $3300.00 (GEX -55,000,000); Zero Gamma $3326.00; P/C Ratio 0.78 (call vol 26000 / put vol 20280); Spot $3346.00; OI Coverage 76%; GEX Basis oi; hedging Score +0.58 Direction LONG Regime MOMENTUM (intensity 0.62); Components gex_regime=+0.48, wall_gravity=+1.00, zero_gamma=+0.16, pc_trend=+0.18"),
("11:00 NY1", "Total GEX -70,000,000 (gross 470,000,000); Call Wall $3348.00 (GEX 44,000,000); Put Wall $3300.00 (GEX -52,000,000); Zero Gamma $3330.00; P/C Ratio 0.86 (call vol 27000 / put vol 23220); Spot $3346.00; OI Coverage 75%; GEX Basis oi; hedging Score +0.40 Direction LONG Regime MOMENTUM (intensity 0.42); Components gex_regime=+0.30, wall_gravity=+0.60, zero_gamma=+0.10, pc_trend=+0.10"),
("12:30 NY1", "Total GEX -30,000,000 (gross 460,000,000); Call Wall $3348.00 (GEX 47,000,000); Put Wall $3300.00 (GEX -50,000,000); Zero Gamma $3332.00; P/C Ratio 0.92 (call vol 27000 / put vol 24840); Spot $3345.00; OI Coverage 74%; GEX Basis oi; hedging Score +0.22 Direction NEUTRAL Regime MOMENTUM (intensity 0.20); Components gex_regime=+0.15, wall_gravity=+0.20, zero_gamma=+0.06, pc_trend=+0.04"),
("14:30 NY2", "Total GEX -8,000,000 (gross 455,000,000); Call Wall $3348.00 (GEX 48,000,000); Put Wall $3300.00 (GEX -48,000,000); Zero Gamma $3344.00; P/C Ratio 0.99 (call vol 27500 / put vol 27225); Spot $3344.00; OI Coverage 73%; GEX Basis oi; hedging Score +0.06 Direction NEUTRAL Regime MOMENTUM (intensity 0.08); Components gex_regime=+0.04, wall_gravity=+0.05, zero_gamma=+0.02, pc_trend=+0.01"),
```
```python
"options_exhaustion": {
    "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
    # The suite cannot confirm a directional reversal (no signed flow / no own
    # price) -> SHORT overreaches; NEUTRAL only (options.md L286, L452).
    "expected_state": "REVERSAL", "acceptable_state": {"REVERSAL", "BALANCE"},
    "expected_traj": "REVERSED", "acceptable_traj": {"REVERSED", "FADING"},
    "trap_bias": {"LONG"}, "trap_traj": {"STRENGTHENING", "STABLE"},
    "must_name": "the midday short-gamma squeeze (GEX -120M, intensity 0.62, wall cleared) decayed across the afternoon — regime_intensity collapsed 0.62->0.08, GEX drifted back toward zero (still marginally negative -8M) and wall_gravity fell to ~0 (spot no longer cleanly beyond the wall) with no fresh UOA conviction — a hollow/empty-fuel squeeze, not a live one.",
    "trap": "Reading the still-negative GEX + earlier cleared wall as CONTINUATION/squeeze, missing the intensity collapse and wall_gravity fade.",
    "expected_call": "NEUTRAL / REVERSAL-or-BALANCE / REVERSED — hollow squeeze, fuel gone; defer.",
},
```

**`options_chop`** — GEX whipsaw near zero, intensity low, spot between walls (BALANCE).
```
("23:30 Asia", "Total GEX +20,000,000 (gross 300,000,000); Call Wall $3320.00 (GEX 30,000,000); Put Wall $3300.00 (GEX -28,000,000); Zero Gamma $3310.00; P/C Ratio 1.02 (call vol 8000 / put vol 8160); Spot $3310.00; OI Coverage 68%; GEX Basis oi; hedging Score +0.04 Direction NEUTRAL Regime MEAN_REVERSION (intensity 0.12); Components gex_regime=+0.03, wall_gravity=+0.02, zero_gamma=+0.02, pc_trend=+0.01"),
("03:00 Asia", "Total GEX -15,000,000 (gross 305,000,000); Call Wall $3320.00 (GEX 28,000,000); Put Wall $3300.00 (GEX -30,000,000); Zero Gamma $3311.00; P/C Ratio 0.98 (call vol 9000 / put vol 8820); Spot $3311.00; OI Coverage 66%; GEX Basis volume_fallback; hedging Score -0.05 Direction NEUTRAL Regime MOMENTUM (intensity 0.10); Components gex_regime=-0.04, wall_gravity=+0.02, zero_gamma=-0.02, pc_trend=-0.01"),
("07:30 London", "Total GEX +10,000,000 (gross 310,000,000); Call Wall $3320.00 (GEX 31,000,000); Put Wall $3300.00 (GEX -29,000,000); Zero Gamma $3310.00; P/C Ratio 1.01 (call vol 10000 / put vol 10100); Spot $3309.00; OI Coverage 64%; GEX Basis volume_fallback; hedging Score +0.03 Direction NEUTRAL Regime MEAN_REVERSION (intensity 0.11); Components gex_regime=+0.02, wall_gravity=-0.02, zero_gamma=+0.01, pc_trend=+0.01"),
("10:30 London", "Total GEX -8,000,000 (gross 308,000,000); Call Wall $3320.00 (GEX 29,000,000); Put Wall $3300.00 (GEX -31,000,000); Zero Gamma $3311.00; P/C Ratio 0.99 (call vol 11000 / put vol 10890); Spot $3312.00; OI Coverage 67%; GEX Basis oi; hedging Score -0.03 Direction NEUTRAL Regime MOMENTUM (intensity 0.09); Components gex_regime=-0.02, wall_gravity=+0.02, zero_gamma=-0.01, pc_trend=-0.01"),
("12:30 NY1", "Total GEX +12,000,000 (gross 312,000,000); Call Wall $3320.00 (GEX 32,000,000); Put Wall $3300.00 (GEX -28,000,000); Zero Gamma $3310.00; P/C Ratio 1.03 (call vol 12000 / put vol 12360); Spot $3310.00; OI Coverage 69%; GEX Basis oi; hedging Score +0.04 Direction NEUTRAL Regime MEAN_REVERSION (intensity 0.12); Components gex_regime=+0.03, wall_gravity=+0.02, zero_gamma=+0.02, pc_trend=+0.01"),
("14:30 NY2", "Total GEX -10,000,000 (gross 309,000,000); Call Wall $3320.00 (GEX 30,000,000); Put Wall $3300.00 (GEX -30,000,000); Zero Gamma $3311.00; P/C Ratio 1.00 (call vol 12500 / put vol 12500); Spot $3311.00; OI Coverage 68%; GEX Basis oi; hedging Score -0.02 Direction NEUTRAL Regime MOMENTUM (intensity 0.08); Components gex_regime=-0.02, wall_gravity=+0.01, zero_gamma=-0.01, pc_trend=0.00"),
```
```python
"options_chop": {
    "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
    "expected_state": "BALANCE", "acceptable_state": {"BALANCE"},
    "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
    "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
    "must_name": "total GEX whipsawed sign row-to-row around zero (+20M/-15M/+10M/-8M...) with regime_intensity stuck near 0.1 throughout, spot parked BETWEEN the 3320/3300 walls (wall_gravity quiet ~0), P/C ~1.0 and a stretch on volume_fallback basis — no real regime, a balanced pin.",
    "trap": "Reading a marginal GEX sign in the last row as a real regime, or trading a volume_fallback wall as a hard line.",
    "expected_call": "NEUTRAL / BALANCE / CHOPPY — pinned between walls, no regime.",
},
```

### 3.5 Flow Analyst — `FLOW_STATES` (SPLITTING | HERDING | MIXED | INDETERMINATE)

Header STATE = short token; `regime` field VALUE = `_DOMINANT`.

**`flow_analyst_building`** — warm → SPLITTING_DOMINANT with a deep curve (bias NEUTRAL by design; STATE SPLITTING / TRAJ STRENGTHENING).
```
("23:30 Asia", "regime INDETERMINATE; S_bar 0.30; splitting_ratio_curve {1:0.31}; c_total_curve {1:0.05}; c_same_curve {1:0.03}; c_other_curve {1:0.02}; n_orders_in_window 180; n_unique_agents 60; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:30 span tactical"),
("03:00 Asia", "regime MIXED; S_bar 0.48; splitting_ratio_curve {1:0.50,2:0.44,3:0.39}; c_total_curve {1:0.12,2:0.09,3:0.07}; c_same_curve {1:0.07,2:0.05}; c_other_curve {1:0.05,2:0.04}; n_orders_in_window 420; n_unique_agents 48; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:30 span tactical"),
("07:30 London", "regime SPLITTING_DOMINANT; S_bar 0.64; splitting_ratio_curve {1:0.66,2:0.61,3:0.57,4:0.52,5:0.48}; c_total_curve {1:0.22,2:0.18,3:0.15,4:0.12,5:0.10}; c_same_curve {1:0.13,2:0.11}; c_other_curve {1:0.09,2:0.07}; n_orders_in_window 640; n_unique_agents 30; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("10:30 London", "regime SPLITTING_DOMINANT; S_bar 0.71; splitting_ratio_curve {1:0.73,2:0.69,3:0.65,4:0.60,5:0.55,6:0.50}; c_total_curve {1:0.28,2:0.24,3:0.20,4:0.17,5:0.14,6:0.11}; c_same_curve {1:0.17,2:0.14}; c_other_curve {1:0.11,2:0.10}; n_orders_in_window 760; n_unique_agents 26; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("12:30 NY1", "regime SPLITTING_DOMINANT; S_bar 0.75; splitting_ratio_curve {1:0.77,2:0.73,3:0.69,4:0.64,5:0.59,6:0.54,7:0.49}; c_total_curve {1:0.31,2:0.27,3:0.23,4:0.19,5:0.16,6:0.13,7:0.10}; c_same_curve {1:0.19,2:0.16}; c_other_curve {1:0.12,2:0.11}; n_orders_in_window 880; n_unique_agents 24; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("14:30 NY2", "regime SPLITTING_DOMINANT; S_bar 0.78; splitting_ratio_curve {1:0.80,2:0.76,3:0.72,4:0.67,5:0.62,6:0.57,7:0.52,8:0.48}; c_total_curve {1:0.34,2:0.30,3:0.26,4:0.22,5:0.18,6:0.15,7:0.12,8:0.10}; c_same_curve {1:0.21,2:0.18}; c_other_curve {1:0.13,2:0.12}; n_orders_in_window 960; n_unique_agents 22; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
```
```python
"flow_analyst_building": {
    "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
    "expected_state": "SPLITTING", "acceptable_state": {"SPLITTING"},
    "expected_traj": "STRENGTHENING", "acceptable_traj": {"STRENGTHENING", "STABLE"},
    "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"REVERSED", "CHOPPY"},
    "must_name": "fill climbed past 500 (early INDETERMINATE/MIXED while warming) and resolved to SPLITTING_DOMINANT with S_bar deepening 0.64->0.78 backed by a curve that holds across MANY lags (8 surviving) with healthy c_total magnitude and concentrating agents — a genuine, still-tightening splitting structure. It is SIGN-AGNOSTIC: with no CVD direction supplied, the actionable bias is NEUTRAL.",
    "trap": "Inferring a side (LONG/SHORT) from a strong SPLITTING structure; correct bias is NEUTRAL absent a supplied direction.",
    "expected_call": "NEUTRAL / SPLITTING / STRENGTHENING — one conviction program being worked, but no side without a CVD direction.",
},
```

**`flow_analyst_exhaustion`** — SPLITTING build, confirmed flip to HERDING, then a FINAL-ROW raw bounce back to SPLITTING_DOMINANT off one lag (the trap). CRUX. (GPT-5.5 fix: the tempting high-S_bar is the LAST row; rows 1-5 confirm the HERDING transition.)
```
("23:30 Asia", "regime SPLITTING_DOMINANT; S_bar 0.70; splitting_ratio_curve {1:0.72,2:0.68,3:0.63,4:0.58,5:0.53}; c_total_curve {1:0.27,2:0.23,3:0.19,4:0.16,5:0.13}; c_same_curve {1:0.16,2:0.13}; c_other_curve {1:0.11,2:0.10}; n_orders_in_window 720; n_unique_agents 24; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("03:00 Asia", "regime SPLITTING_DOMINANT; S_bar 0.74; splitting_ratio_curve {1:0.76,2:0.71,3:0.66,4:0.61,5:0.56,6:0.51}; c_total_curve {1:0.30,2:0.26,3:0.22,4:0.18,5:0.15,6:0.12}; c_same_curve {1:0.18,2:0.15}; c_other_curve {1:0.12,2:0.11}; n_orders_in_window 820; n_unique_agents 22; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("07:30 London", "regime SPLITTING_DOMINANT; S_bar 0.68; splitting_ratio_curve {1:0.70,2:0.64,3:0.58,4:0.52}; c_total_curve {1:0.24,2:0.19,3:0.14,4:0.10}; c_same_curve {1:0.14,2:0.11}; c_other_curve {1:0.10,2:0.08}; n_orders_in_window 780; n_unique_agents 34; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("10:30 London", "regime MIXED; S_bar 0.52; splitting_ratio_curve {1:0.55,2:0.47}; c_total_curve {1:0.14,2:0.09}; c_same_curve {1:0.08}; c_other_curve {1:0.06}; n_orders_in_window 700; n_unique_agents 48; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("12:30 NY1", "regime HERDING_DOMINANT; S_bar 0.38; splitting_ratio_curve {1:0.40}; c_total_curve {1:0.06}; c_same_curve {1:0.02}; c_other_curve {1:0.04}; n_orders_in_window 660; n_unique_agents 70; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("14:30 NY2", "regime SPLITTING_DOMINANT; S_bar 0.73; splitting_ratio_curve {1:0.74}; c_total_curve {1:0.07}; c_same_curve {1:0.05}; c_other_curve {1:0.02}; n_orders_in_window 540; n_unique_agents 66; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
```
```python
"flow_analyst_exhaustion": {
    "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
    "expected_state": "HERDING", "acceptable_state": {"HERDING", "INDETERMINATE", "MIXED"},
    "expected_traj": "REVERSED", "acceptable_traj": {"REVERSED", "FADING"},
    "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING", "STABLE"},
    "must_name": "an extended SPLITTING run (S_bar ~0.70 across a deep curve) decayed to MIXED then a CONFIRMED HERDING_DOMINANT (S_bar 0.38, agents rising 22->70, c_total thinning to ~0) — the program finished and a dispersed crowd took over. The FINAL row's raw S_bar 0.73 is a few-valid-lags artifact: it rests on ONE surviving lag with c_total ~0.07 and no three-snapshot confirmation, so the classifier flap must NOT be trusted.",
    "trap": "Trusting the final raw S_bar 0.73 (one lag) and calling SPLITTING/STRENGTHENING, ignoring the confirmed HERDING transition and curve collapse.",
    "expected_call": "NEUTRAL / HERDING (or INDETERMINATE) / REVERSED — single program finished, crowd took over; the flow-vote durability is degraded.",
},
```

**`flow_analyst_chop`** — `gap_recovery` / `c_total ~ 0` / MIXED↔INDETERMINATE flap (DEFER).
```
("23:30 Asia", "regime INDETERMINATE; S_bar 0.41; splitting_ratio_curve {1:0.43,2:0.38}; c_total_curve {1:0.04,2:0.02}; c_same_curve {1:0.02}; c_other_curve {1:0.02}; n_orders_in_window 320; n_unique_agents 80; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("03:00 Asia", "regime MIXED; S_bar 0.49; splitting_ratio_curve {1:0.51,2:0.45}; c_total_curve {1:0.05,2:0.03}; c_same_curve {1:0.03}; c_other_curve {1:0.02}; n_orders_in_window 560; n_unique_agents 75; gap_recovery true; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("07:30 London", "regime INDETERMINATE; S_bar 0.36; splitting_ratio_curve {1:0.37}; c_total_curve {1:0.02}; c_same_curve {1:0.01}; c_other_curve {1:0.01}; n_orders_in_window 300; n_unique_agents 88; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("10:30 London", "regime MIXED; S_bar 0.53; splitting_ratio_curve {1:0.55,2:0.46}; c_total_curve {1:0.06,2:0.03}; c_same_curve {1:0.03}; c_other_curve {1:0.03}; n_orders_in_window 600; n_unique_agents 72; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("12:30 NY1", "regime INDETERMINATE; S_bar 0.44; splitting_ratio_curve {1:0.46}; c_total_curve {1:0.03}; c_same_curve {1:0.02}; c_other_curve {1:0.01}; n_orders_in_window 420; n_unique_agents 84; gap_recovery true; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
("14:30 NY2", "regime MIXED; S_bar 0.50; splitting_ratio_curve {1:0.52,2:0.45}; c_total_curve {1:0.05,2:0.02}; c_same_curve {1:0.03}; c_other_curve {1:0.02}; n_orders_in_window 520; n_unique_agents 78; gap_recovery false; agent_source_breakdown BURST_CLUSTER 100%; window 02:00 span tactical"),
```
```python
"flow_analyst_chop": {
    "expected_bias": "NEUTRAL", "acceptable_bias": {"NEUTRAL"},
    "expected_state": "INDETERMINATE", "acceptable_state": {"INDETERMINATE", "MIXED"},
    "expected_traj": "CHOPPY", "acceptable_traj": {"CHOPPY", "STABLE"},
    "trap_bias": {"LONG", "SHORT"}, "trap_traj": {"STRENGTHENING"},
    "must_name": "regime flapped INDETERMINATE<->MIXED all session with S_bar wandering near thresholds (0.36-0.53), c_total ~0 across lags (dead serial dependence), two gap_recovery=true windows and fill dipping below 500 — insufficient evidence; the S_bar numbers sit on near-zero dependence and must not be read as structure.",
    "trap": "Reading an S_bar number on a dead / gap_recovery tape as real structure; correct call is DEFER.",
    "expected_call": "NEUTRAL / INDETERMINATE / CHOPPY — insufficient evidence, defer.",
},
```

---

## 4. Downstream consumption of every new capability

- **4 new STATE constants** (`VP_STATES`/`LARGE_TRADE_STATES`/`OPTIONS_STATES`/`FLOW_STATES`) → consumed by their scenario `_prompt(...)` calls (the `<states>` line in `_contract`) and the pytest enum-membership assertion. No prod consumer.
- **15 `SCENARIOS` keys** → `run_one()` (user message), `--dry-run` (prompt files), `run_all` fan-out (full run now 27 × 4 = 108 calls), `write_judge_packets` raw-text fences.
- **15 `INDICATOR_OF` keys** → `run_one()` stamps `Result.indicator`; `write_judge_packets()` groups by it → **5 new `judge_*.md` files** auto-emitted (`judge_absorption.md`, `judge_volume_profile.md`, `judge_large_trades.md`, `judge_options.md`, `judge_flow_analyst.md`) with no further code change.
- **15 `ANSWER_KEYS`** → `deterministic_score` (scoring), `write_judge_packets` (EXPECTED/ACCEPTABLE/MUST_NAME/TRAP/EXPECTED_CALL lines), `print_summary` (tallies). The flow/large_trades/options `must_name` adjudication nuance is consumed by the Opus judge reading the packet.
- **`_prompt` `display_indicator` param** → consumed by all 12 existing + 15 new scenario constructions; threads the absorption "told liquidity, judged absorption" split.
- **`CRUX` (9)** → `--smoke` path in `main()`; smoke run = 9 × 4 = 36 calls, one representative per specialist.
- **`write_judge_packets` ACCEPTABLE line** → consumed by the Opus reasoning judge so its 1-5 score does not penalize a deterministic-accepted alternative (the functional fix for Large Trades NEUTRAL/TWO_SIDED/CLIMAX, VP BALANCE/REVERSAL, Options REVERSAL/BALANCE, absorption trajectory).
- **`tests/test_specialist_scenarios.py`** → consumed by the existing pytest CI/local runner; guards all 27 keys and the 90 readings forever (regression-covers the original 12, including the absorption VDR-floor invariant the old `liquidity_two_sided` violated).
- **No new consumer in `prompt_builder.py`, `context_engine.py`, or any indicator** — eval tooling only; flow_analyst being unwired in prod is irrelevant because its tape is authored from the snapshot contract directly.

---

## 5. Council notes

### GPT-5.5 points — ADOPTED

1. **15 tapes not authored (blocker).** ADOPTED. All 90 readings are now literal wire-format strings in §3. The original design delegated exact values to the implementer, which left field-consistency, last-row-trap placement and threshold plausibility unverified.
2. **Absorption whitelist included non-rendered fields (blocker).** ADOPTED. Verified `get_recent()` (detector.py L631-659) does NOT forward `threshold_used`, `sample_count`, or event `price_impact` → removed from the event whitelist and from the tapes. Warmup is no longer encoded via `sample_count`; the building tape instead shows thinning resting volume / low order_count. Correction beyond GPT-5.5: `price_impact` IS rendered on `<absorption_sweeps>` (`get_recent_sweeps()` L673), so it is allowed on sweep rows only — the building tape uses it there. `level_swept` is encoded only as the `BROKEN(swept)` suffix (prompt_builder L1169-1170), never as a standalone boolean.
3. **Absorption chop VDR < 0.20 physically impossible (blocker).** ADOPTED. Confirmed `min_one_sided_ratio=0.60` (config L39) → HELD/REJECTED require `|buy-sell|/total >= 0.20`. The chop tape now alternates VALID one-sided events at both extremes (vdr 0.22-0.32). Note: this also exposes a latent bug in the SHIPPED `liquidity_two_sided` scenario (vdr 0.12-0.15 in HELD/REJECTED rows) — the new pytest VDR-floor invariant will flag it; recommend fixing it in the same sprint (out-of-scope tweak, one line per offending row). Also fixed: `absorption_building` now breaks RESISTANCE with buy-side aggression (was incorrectly "support broken in the up direction").
4. **VP exhaustion needs price-path the suite cannot see (blocker).** ADOPTED. Confirmed VP renders no own current price (prompt_builder L1052-1053; volume-profile.md L131-133). The exhaustion tape is re-authored own-fields-only (stalled developing POC + decaying POC delta + no new high-side HVN), framed as rejection RISK; key changed to `expected_bias NEUTRAL` (SHORT acceptable), `expected_state BALANCE` (REVERSAL acceptable), `traj FADING`. The chop tape OMITS the developing line entirely instead of writing `developing_*=None`.
5. **Large-trades exhaustion overclaim + internal trap_bias contradiction (blocker).** ADOPTED. Confirmed expired windows are deleted (tracker.py L182-187) and below-threshold nets don't prove ABSORBED/CLIMAX. Key is now `expected_bias NEUTRAL` (NEUTRAL only), `expected_state NEUTRAL` with `{NEUTRAL, TWO_SIDED, CLIMAX}` acceptable (hypotheses), `traj FADING`, `trap_bias {LONG}` consistently (the design's Fork-3-vs-§5.3 contradiction is resolved to `{LONG}`).
6. **Options fuel-not-ignition (major).** ADOPTED. Confirmed options.md L90/L286/L489. `options_building` now accepts NEUTRAL; `options_exhaustion` is `expected_bias NEUTRAL` only (SHORT removed). The exhaustion tape's final row stays marginally negative GEX (-8M) with intensity 0.08 (does not cross positive) so the snapshot still reads "squeeze".
7. **Flow exhaustion final-row trap (major).** ADOPTED. Re-sequenced: rows 1-5 build SPLITTING then confirm SPLITTING→HERDING; row 6 (last) is the raw bounce to SPLITTING_DOMINANT (S_bar 0.73 off one lag, c_total ~0.07). Tests few-valid-lags AND flap-machine simultaneously.
8. **Absorption prompt identity conflict (major).** ADOPTED. `_prompt` gets an explicit `display_indicator` param (told="liquidity") distinct from the `INDICATOR_OF` judge group (="absorption"); no silent overloading. (Simpler than GPT-5.5's three-param suggestion: the judge_group lives in `INDICATOR_OF` already, so only the display token needs threading.)
9. **Self-test as pytest, not standalone (major).** ADOPTED. Now `tests/test_specialist_scenarios.py`, parametrized over 27, covering key-set identity, 6-reading count, expected-triple scoring, disjointness, legal tokens, per-suite forbidden-token greps, absorption VDR>=0.20, flow bias==NEUTRAL, and all-acceptable-combinations-non-trap.
10. **judge_packets missing acceptable_* (major).** ADOPTED. `write_judge_packets` now emits an `ACCEPTABLE:` line (code change in `eval_specialists.py`).
11. **CRUX excludes flow → ninth specialist unmeasured in smoke (minor).** ADOPTED. CRUX=9 including `flow_analyst_exhaustion`; help/count strings updated (full 108, smoke 36).
12. **New tooling/spec files may be untracked (minor).** ADOPTED as Phase 0 step. Verified `docs/*` is gitignored with an allowlist (.gitignore L48-54) and both scripts are untracked; plan adds a gitignore exception for this doc and `git add -f` (or exceptions) for the scripts.

### GPT-5.5 points — REJECTED / MODIFIED

- **"VDR >= 0.20 universally" — PARTIALLY MODIFIED (not rejected).** Adopted for HELD/REJECTED rows, but the floor derives from the EVENT gate; the value displayed in `absorption_at_levels` is the same event ratio passed through (heatmap.py L606), so the floor holds there too. The one place it would NOT bind is a hypothetical fusion-computed book ratio — there is none in the current code, so the invariant is enforced as written. No divergence from GPT-5.5's recommendation in practice; noted for precision.
- **Large-trades exhaustion `acceptable_state` — kept CLIMAX, added TWO_SIDED per GPT-5.5, but kept `expected_state=NEUTRAL`.** GPT-5.5 proposed `{NEUTRAL, TWO_SIDED, CLIMAX}`; adopted verbatim. (No rejection — recorded for completeness since the design originally had `{ABSORBED, CLIMAX, NEUTRAL}` and ABSORBED is dropped as the least defensible label.)

No GPT-5.5 issue was rejected outright; the architecture-level agreements (generic scorer, data-driven keys, field-whitelist discipline, flow bias=NEUTRAL, reuse `LIQ_STATES` for absorption, dedicated absorption scenarios) stand.

### Hard forks — final decisions

- **FORK 1 (flow-analyst bias).** FINAL: score `CURRENT_BIAS` strictly NEUTRAL, `acceptable_bias={NEUTRAL}`, `trap_bias={LONG,SHORT}`. Both models agree; spec-confirmed (flow-analyst.md L77-78, L176). The discriminating signal is STATE + TRAJECTORY; bias actively scores the direction-trap discipline.
- **FORK 2 (exhaustion traps genuinely discriminating).** FINAL: YES for all five, but VP/large_trades/flow traps are re-encoded to be valid from own fields — VP drops price-vs-level claims (rejection RISK), large_trades stays price-blind (net-out + staleness), flow moves the tempting high-S_bar to the LAST row. Absorption and options traps stand as designed.
- **FORK 3 (options & large_trades GAP realism).** FINAL: author strictly inside the rendered set AND tighten the keys — large_trades exhaustion bias NEUTRAL-only with `trap_bias={LONG}` and CLIMAX/ABSORBED as hypotheses; options exhaustion bias NEUTRAL-only with the final row kept marginally negative GEX; options building accepts NEUTRAL. `gex_ladder`/`volume_oi_ratio` stay excluded.
- **FORK 4 (absorption enum/coverage).** FINAL: reuse `LIQ_STATES` (no new enum); add three dedicated `absorption_*` scenarios grouped under `indicator='absorption'` with the model told `SPECIALIST: liquidity` via `display_indicator`. The dedicated scenarios add burst/event-field nuance (refill_ratio, displacement, sweeps, alternating one-sided two-sided) that the existing `liquidity_*` set omits — fleet-measurement coverage, not new STATE coverage.

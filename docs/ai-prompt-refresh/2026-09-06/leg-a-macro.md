# Leg A-macro: is `market_macro.md` still true of the code?

**Scope.** The hourly market brief: `skills/gc/market_macro.md` (860 lines) diffed to the ES and NQ
forks, the brief prompt build path in `src/booksmart/ai/prompt_builder.py`, and the template side
(`config/templates/*.yaml`, the `ai.` block). Read-only. Nothing under `skills/`, `config/`, `src/`,
`tests/` was edited; this file is the leg's only write.

**Commit under review:** `76d6847e`. Every `file:line` below is cited against it. Another session is
editing `orchestrator.py` in this working tree, so resolve any citation there with
`git show 76d6847e:src/booksmart/ai/orchestrator.py`.

**Verdict counts:** 12 stale, 31 true, 4 unverifiable.

⚠️ **`docs/` is gitignored.** This report is invisible to git until `.gitignore` gains
`!docs/ai-prompt-refresh/2026-09-06/leg-a-macro.md` (or a directory negation of the
exclude-contents-then-negate shape). `.gitignore` is outside this leg's write scope, so it is flagged
here rather than done. The adjudicating session should add it with `findings.md`.

---

## 1. Rendered sections of the brief USER prompt

This is the **join key**. It is the complete list of what `build_brief_prompt`
(`prompt_builder.py:463-559`) puts in front of the model, in the order the user message renders them.
A prose claim about data that is not in this table, or that is in it under a different name or unit,
is stale.

`build_brief_prompt` composes the user message at `:542-558` from six formatters plus
`_format_context_sections` (`:1018-1898`), which is **shared with the signal prompt** — so every row
from `<dimensions>` down also appears in `build_signal_prompt`.

| # | tag / label | producer `file:line` | fields it carries | notes |
|---|---|---|---|---|
| 1 | `<frame>` | `prompt_builder.py:2003-2011` | instrument + `spec.prose.frame_descriptor`, the spec tick line, `session_now`, UTC timestamp, `day`, `previous_session` name, audience line | `session_now` is one of SYDNEY / ASIA / LONDON / NEW_YORK — `context_engine.py:251` calls `killzones/scheduler.py:130`. **Not** a killzone slot name. |
| 2 | cross-market sibling block | `build_brief_prompt:498`; produced at `orchestrator.py:2224-2239` | rendered by `CrossContext.render()` | ES/NQ only; empty on GC, so the GC render is byte-unchanged. |
| 3 | `## Previous Session Recap` (Markdown, **no XML tag**) | `prompt_builder.py:866-924` | Session CVD; SVI `flow_regime` + `buckets_completed` + `signed_pressure_short`/`_long` + `persistence_lag1`; hedging direction + score; absorption count + dominant side; key levels | `:920` hardcodes a `$` on every key level, so ES and NQ print `$7550.00` for an index point level. `:881` still maps `OFF_HOURS`, a session the four-session model no longer emits. |
| 4 | `<previous_session_daily note=...>` | `:756-761` | the prior daily brief text | only when `previous_daily` is passed. |
| 5 | `<decision_relevance>` | `:2221` (empty case) / `:2224` | ONE top-ranked actionable item, or `No standout item — assess holistically` | the skill cites it correctly at `market_macro.md:327`. |
| 6 | `<squeeze_watch armed="..." minutes="..."/>` | `:525-528` | armed direction and armed-minutes | omitted entirely when `NONE`. |
| 7 | `<detectors value_reject="ACTIVE"/>` | `:531-533` | a bare fact line, nothing else | rendered only when `value_reject_detector_active`; `main.py:3195` and `:3346` pass `ai_config.value_reject_enabled`. |
| 8 | UOA summary (Markdown) | `:535-540` | `UOASummaryGenerator.format_for_prompt` output | built at `orchestrator.py:2199-2208`, 480-minute window. |
| 9 | `<dimensions note="...">` + the four rows | `:939-957`; rows from `ai/dimension_ledger.py:20-27` | FLOW / BOOK-LIQUIDITY / OPTIONS-GAMMA / LARGE-PRINTS, plus the role trailer | suppressed when a specialist panel is present (`:506`). **Four** rows; six distinct `dimension="..."` attribute values exist below. |
| 10 | `<delta freshness source dimension="flow">` | `:1109-1124` | Session CVD; **Day CVD** (`:1102-1108`); per-TF returns in points and percent; **Price regime (displacement axis)** line (`:1077-1082`); **Vol regime (range axis)** line (`:1091-1097`); the full `Timeframes` JSON; the `reward_check` line (`:1117-1119`) | Vol regime and Day CVD are taught **nowhere** in `market_macro.md` (grep below). |
| 11 | `<svi freshness warmup bucket_duration_s dimension="flow">` | `:1126-1166` | `flow_regime`, `buckets_completed`, `instant_regime`, `snr`, `regime_age_seconds`, `signed_pressure_short`/`_long`/`_ema`, `persistence_lag1`, `run_length`, `sign_flip_rate`, `persistence_lag_k`, `imbalance_dispersion`, `lead_corr_k`, `cum_signed_volume`, `pressure_price_divergence`, `signed_imbalance`, `bucket_duration_seconds`, `current_bucket_fill_pct`, `window_fill_pct`, `window_seconds` | gated at `buckets_completed >= 5` (`:1127`). `instant_regime`, `snr`, `persistence_lag_k`, `imbalance_dispersion`, `window_fill_pct`, `signed_pressure_ema`, `regime_age_seconds` are taught nowhere in the macro skill. |
| 12 | `<absorption freshness source dimension="absorption">` | `:1180-1184` | last 5 window-confirmed HELD bursts, with `displacement_ticks` and `refill_ratio` (`:1171-1178`) | `dimension="absorption"` matches no row in the legend. `refill_ratio` is taught nowhere. |
| 13 | `<absorption_sweeps freshness source dimension="absorption">` | `:1196-1199` | sweeps with `detection_method` (IMPACT / RATIO) | same attribute problem. |
| 14 | `<large_trades freshness threshold="N" dimension="large-prints">` | `:1313-1318` | recent alerts, the HHI label (`:1299-1306`), follow-through windows | the `threshold` attribute carries the **live** per-product value, which is what makes the ES prose contradiction visible inside one prompt. |
| 15 | `<heatmap freshness regime regime_confidence is_thin dimension="book-liquidity">` | `:1454-1463` | key levels, removed levels (`swept`/`pulled` + age) | `is_thin` is a **separate boolean attribute**, not a regime value. |
| 16 | `<liquidity_targets freshness="live" dimension="book-liquidity">` | `:1504-1507` | tier-ranked or nearest-first targets | — |
| 17 | `<cob_blocks freshness="live" dimension="book-liquidity">` | `:1526-1529` | consolidated-order-book blocks | taught nowhere in `market_macro.md`. |
| 18 | `<liquidity_markers freshness="live" dimension="book-liquidity">` | `:1615-1618`; state suffix at `:1585` | STACKING / PULLING markers with `marker_state` and a `NNNtrd` traded-size suffix | the five states come from `indicators/liquidity/dynamics.py:46-50`. |
| 19 | `<volume_profile freshness source dimension="volume-profile-value">` | `:1731-1735` | POC, value area, HVN/LVN, prior-day, developing | the only `dimension` value the skill explicitly says does not vote. |
| 20 | `<absorption_at_levels freshness="live" dimension="absorption">` | `:1771-1774` | HELD / BROKEN verdicts per level | the legend note says this folds into BOOK-LIQUIDITY; the **attribute** says `absorption`. |
| 21 | `<level_reaction freshness="live" dimension="book-liquidity">` | `:1953-1956`, body `:1916-1951` | per level: price, role, tier, `state`, `scenario` + age, `confidence`, `test_count`; then `last_confirmation` with `scenario`, age, price, role, tier, confidence and `flow_regime` | **This is the only place a `VALUE_REJECT_CONFIRMED` terminal is observable, and `market_macro.md` never names the section.** |
| 22 | `<options freshness ... dimension="options">` | `:1805-1809` | chain / GEX / walls / zero-gamma / `gex_basis` | — |
| 23 | `<hedging_pressure freshness ... dimension="options">` | `:1841-1844` | direction + composite score | — |
| 24 | `<hedging_pressure_buckets note=... dimension="options">` | `:1863-1867` | overlapping DTE views | — |
| 25 | `<calendar freshness window_hours>` | `:1893-1895` | upcoming events | **carries no `dimension` attribute at all.** |
| 26 | `## Task` | `:550-557` | the directive field list, the output contract, target length, the probability rule | the field list at `:551` **omits `squeeze_watch`** — see claim 9. |

Panel-only (not on prod, `AI_SPECIALIST_ENABLED=false`): `<specialist_panel>` leads and the whole
block above is relabelled `<evidence_only note=...>` at `:1011-1016`, with `_PANEL_SYSTEM_ADDENDUM`
(`:971-988`) appended to the system prompt.

**Command for the attribute census:**

```
Grep 'dimension=' src/booksmart/ai/prompt_builder.py
-> flow x2, absorption x3, large-prints, book-liquidity x5, volume-profile-value, options x3
```

Six distinct values against four ledger rows (`ai/dimension_ledger.py:20-27`, `DIMENSION_COUNT = 4`).

---

## 2. Claims judged

Ranked stale-first, and within stale by how wrong the model's read would be. ES/NQ-only hunks are
separate rows and carry the fork in the location column.

| # | location | claim (quoted) | verdict | evidence | what the model would get wrong |
|---|---|---|---|---|---|
| 1 | `skills/gc/market_macro.md:219` (identical `es:219`, `nq:224`) | "`PULLING@` does NOT read `marker_state`. It fires on ANY pulling marker at that price" | **stale** | `bias_tracker.py:685` — `if kind == "PULLING" and ev.get("marker_state") != _PULL_MEANS_CANCELLED: continue`; `_PULL_MEANS_CANCELLED = "PULL_UNFILLED"` at `:657`. Landed in `c90ecfd6 fix(f16): narrow PULLING@ to the unfilled-pull state`. | The skill talks the model **out of** the trigger that is now precisely correct. It says arm `PULLING@` "only where all three would genuinely end the read, which is normally a balance or magnet alternative rather than a directional one" — exactly backwards: the token now matches `PULL_UNFILLED` only, which is the directional defence-stepping-aside read. Every directional invalidation that should be a `PULLING@` gets steered to `ABSORPTION_BROKEN@` or dropped. |
| 2 | `skills/gc/market_macro.md:276` | "Matched on the bucket and the price ONLY: `marker_state` is not part of the match, so `PULLING@` fires on `PULL_UNFILLED`, `ABSORPTION` and `INTEREST_FADING` alike, and `STACKING@` on `DEFENDED_LEVEL` and `MAGNET_TARGET` alike. No token selects a single state." | **stale** (half) | Same line, `bias_tracker.py:685`. The `STACKING@` half is still true — `bias_tracker.py:672-674` records that STACKING is deliberately **not** narrowed. | This is the Contract-2 grammar entry, so it is the definition the model builds triggers from. "No token selects a single state" is now false: `PULLING@` selects exactly one. |
| 3 | `skills/es/market_macro.md:851` (ES fork) | "Large trade alerts (single trade ≥ threshold, e.g. 100 contracts)" | **stale** | `config/templates/es-draft.yaml:45` → `threshold_contracts: 25 # [... was 100 = $36.86M -> 0.81 alerts/h vs NQ 8.42; D162/#143]` | 4x wrong, and it is contradicted **inside the same prompt**: `<large_trades threshold="25" ...>` renders at `prompt_builder.py:1313-1318`. The model is told a 25-lot print is below the alert floor when it is the alert. GC (`gc:846`, 20) and NQ (`nq:851`, 15) are both correct. |
| 4 | `skills/gc/market_macro.md:851` | "Follow-through alerts (default 100 contracts in 1m or **500** contracts in 5m, including the origin print)" | **stale** | `config/templates/gc-default.yaml:44-45` → `followthrough_1m_threshold: 100`, `followthrough_5m_threshold: 250  # [p99 alert-anchored 300s NET 239; was 500 = 5x the 1m bar, unreachable; D130]` | 2x. The 1m number is right. The model treats a fired 5m follow-through as twice the size evidence it is, and reads an unfired one as a stronger absence than it is. |
| 5 | `skills/es/market_macro.md:856` (ES fork) | "(default 800 contracts in 1m or **4000** contracts in 5m)" | **stale** | `es-draft.yaml:48` → `followthrough_5m_threshold: 1500  # [... was 4000, unreachable; D130, D475]` | 2.7x, same failure as row 4. |
| 6 | `skills/nq/market_macro.md:856` (NQ fork) | "(default 300 contracts in 1m or **1500** contracts in 5m)" | **stale** | `nq-draft.yaml:48` → `followthrough_5m_threshold: 550  # [p99 alert-anchored 300s NET 552; was 1500 = 5x the 1m bar, unreachable; D130]` | 2.7x, same failure as row 4. **All three forks are stale on the 5m and correct on the 1m**, which is the signature of D130 changing the templates and no fork following. |
| 7 | `skills/gc/market_macro.md:856` | "**Primary killzones:** LON2 (05:40–06:30 UTC) and NY2 (11:40–12:30 UTC)." | **stale** | `killzones/scheduler.py:1-7` — "the killzone-slot machinery (slot table, activation/next-slot lookups, pre-brief run planning) **has been removed**". What survives is `get_current_session()` (`:130-141`): SYDNEY 21:00–00:00, ASIA 00:00–07:00, LONDON 07:00–13:00, NEW_YORK 13:00–21:00 UTC, plus `_SESSION_GROUP_SPANS` (`:49-53`) for ASIA/LON/NY hi-lo windows. | LON2 and NY2 name nothing the runtime computes and nothing the model is shown. Worse, they now fall in the "wrong" buckets: 05:40–06:30 UTC is inside **ASIA**, and 11:40–12:30 UTC is inside **LONDON**. A model told "we are in the LON2 killzone" while `<frame>` says `session_now: ASIA` has no way to reconcile them. The ES and NQ forks name NY1 / NY_CLOSE and have the same problem. |
| 8 | `skills/gc/market_macro.md:604` | "Cross-reference **killzone CVD** from `<delta>`" | **stale** (naming) | The rendered label is `Session CVD` (`prompt_builder.py:1110`) off `session_cvd`. `killzone_cvd` exists at `indicators/delta/tracker.py:542` but is a **wire** field for the frontend and is not in any prompt. `Grep 'killzone_cvd' src/booksmart/ai/` returns nothing. | The model is told to find a field name that is not in the prompt. It will either substitute `Session CVD` silently (harmless) or report the data as missing (a fabricated blind spot). |
| 9 | `prompt_builder.py:551` (the Task line, USER message) | "emit FIRST the machine-readable `<brief_directive>` header (Contract 1 — regime, bias, conviction, primary_p, dimensions_aligned, invalidation, alternatives)" | **stale** | The Contract-1 block at `market_macro.md:232-244` has **eight** fields; `squeeze_watch` is the eighth (`:239`). Self-audit check (h) at `:368` says an omitted `squeeze_watch` "parses as NONE downstream and silently disarms the anticipatory watch". `bias_tracker.py:67` `SQUEEZE_WATCH_TTL_MINUTES = 180` is the carry-forward this disarms. | The user message is the last thing the model reads and it enumerates seven of eight fields. An armed archetype-D watch is silently dropped on the next refresh. This is a **prompt-builder** defect, not a skill one. |
| 10 | `skills/es/market_macro.md:791` and `skills/nq/market_macro.md:791` (ES + NQ forks) | "Options chain absent / stale beyond the **30-min** pipeline horizon" | **stale** | `es-draft.yaml:120` and `nq-draft.yaml:120` both set `options_engine.fetch_interval_min: 10`. GC's `gc-default.yaml:110` is 30, so `gc:786` is correct. | The forks inherited GC's number. A 12-minute-old ES chain is inside the model's taught horizon and outside the real one, so a stale chain is voted rather than flagged as the blind spot. |
| 11 | `skills/gc/market_macro.md:36` (identical in all three forks) | dimension 2 is "heatmap + liquidity_markers (STACKING/PULLING) + liquidity_targets + **absorption + absorption_sweeps** + absorption_at_levels" | **stale** | `ai/dimension_ledger.py:20-27` — row 2 is "heatmap + liquidity_markers + liquidity_targets + absorption_at_levels". No `absorption`, no `absorption_sweeps`, no `cob_blocks`, no `level_reaction`. The ledger docstring says editing it "must be matched by ... the prose tables in `skills/{es,gc,nq}/`". | Two rendered sections and their `dimension="absorption"` attribute belong to no ledger row, and two more rendered book-liquidity sections (`cob_blocks`, `level_reaction`) are named in neither the ledger nor the prose. Combined with `market_macro.md:33` ("treat that legend as authoritative and count exactly as it instructs"), a model that reads the attribute rather than the note can count `absorption` as a fifth dimension. The `<dimensions note>` at `prompt_builder.py:944-946` blocks that explicitly, so this is a latent trap rather than a live miscount. |
| 12 | `skills/gc/market_macro.md:791` | blind spot: "Heatmap regime UNKNOWN / **THIN**" | **stale** (minor) | `indicators/liquidity/dynamics.py:5` — the regimes are RANGE / UPTREND / DOWNTREND / TRANSITIONAL / BREAKOUT_IMMINENT, plus UNKNOWN at `:130`. Thinness is a **separate attribute**: `is_thin="{...}"` at `prompt_builder.py:1459`. | The model looks for `regime="THIN"`, never finds it, and misses `is_thin="True"` sitting two attributes away. |
| 13 | `skills/gc/market_macro.md:99` | "only if SVI is past WARMING_UP (`buckets_completed >= 20`; AI floor 5)" | **true** | `gc-default.yaml:36-37` `warm_up_buckets: 20`, `directional_min_buckets: 5`; the section renders at `buckets_completed >= 5` (`prompt_builder.py:1127`). Both 20 and 5 are identical in `es-draft.yaml:38-39` and `nq-draft.yaml:38-39`. | — |
| 14 | `:40` | "the profile bars are $1.00 / 10 ticks wide, book-liquidity's clusters $2.00 / 20 ticks" | **true** | `gc-default.yaml:83` `volume_profile.cluster_ticks: 10`, `:51` `heatmap.cluster_ticks: 20`, GC tick $0.10. ES fork (`es:40`) says 1.00 pt / 4 ticks and 4.0 pts / 16 ticks against `es-draft.yaml:88,54` — correct. NQ likewise (20 and 60 ticks). | — |
| 15 | `:264` | "tick size 0.10 ... `@price` matches within **5 ticks ($0.50)**" | **true** | `gc-default.yaml:140` `bias_tracker.price_tolerance_ticks: 5`. ES fork `es:269` says 2 ticks / 0.50 points against `es-draft.yaml:157: 2`; NQ fork `nq:269` says 12 ticks / 3.0 points against `nq-draft.yaml:165: 12`. All three correct and per-product. | — |
| 16 | `:260` | "The runtime also enforces carry-forward with a 180-minute TTL." | **true** | `signals/bias_tracker.py:67` `SQUEEZE_WATCH_TTL_MINUTES = 180`. | — |
| 17 | `:274` | VALUE_REJECT is "a fresh `VALUE_REJECT_CONFIRMED` level-reaction terminal ... AVAILABLE ONLY when the data carries `<detectors value_reject="ACTIVE"/>`" | **true** (mechanism) | `bias_tracker.py:74` maps `"VALUE_REJECT" -> "VALUE_REJECT_CONFIRMED"`; `:87` `_VALUE_REJECT_ROLE = {"ABOVE": "resistance", "BELOW": "support"}`, so the `@VAH/@VAL` alias really is matched on role, not price. The fact line renders at `prompt_builder.py:531-533` off `value_reject_detector_active`, passed from `ai_config.value_reject_enabled` at `main.py:3195`/`:3346`. | The mechanism is right. **But** the terminal it tells the model to look for only ever appears in `<level_reaction>` (`prompt_builder.py:1936-1951`), and the skill never names that section — see "Could not settle" and the gap note below. |
| 18 | `:101` | "`zero_gamma` is profile-based (the price where the book's aggregate gamma flips sign across a ±5% grid, nearest spot)" | **true** | `options/engine.py:72` `ZERO_GAMMA_GRID_RANGE: float = 0.05`. | — |
| 19 | `:101` | "a snapshot `gex_basis == \"volume_fallback\"` means the structural levels are flow-built on thin OI" | **true** | `options/engine.py:498` `gex_basis = "volume_fallback" if fallback else "oi"`. | — |
| 20 | `:100` | `DEFENDED_LEVEL` / `PULL_UNFILLED` / `ABSORPTION` / `MAGNET_TARGET` / `INTEREST_FADING`, with the last two carrying `implication: NEUTRAL` and scoring 0 | **true** | `indicators/liquidity/dynamics.py:46-50` defines all five; `_classify_marker_state` at `:301-317` returns `MAGNET_TARGET, "NEUTRAL"` (`:305`), `DEFENDED_LEVEL` BEARISH/BULLISH by `above_mid` (`:306`), `INTEREST_FADING, "NEUTRAL"` (`:309`), `ABSORPTION` BEARISH/BULLISH (`:314`), `PULL_UNFILLED` the **opposite** (`:317`). The skill's "votes the opposite way to `PULL_UNFILLED` at that same price" is exactly right. | — |
| 21 | `:100` | "graded by the traded size printed beside it as `412trd`" | **true** | `prompt_builder.py:1585` — `return f" {state} {traded}trd" if traded > 0 else f" {state}"`. | — |
| 22 | `:102` | HHI: "→1.0 = one dominant meta-order, low = many small actors, `n/a` = thin/below-floor sample (not diffuse)" | **true** | `prompt_builder.py:1299-1300` — `"HHI n/a" if concentration == 0.0 else f"HHI {concentration:.2f}"`. The `n/a`-is-not-zero warning is correct and non-obvious. | — |
| 23 | `:102` | follow-through "fires on **NET directional** continuation (same-side minus opposite-side volume, `net_volume`)" | **true** | `gc-default.yaml:45` comment: "p99 alert-anchored 300s **NET** 239". | — |
| 24 | `:617-628` | read the price regime from "the 'Price regime (displacement axis)' line in `<delta>` — present ONLY when the displacement classifier is live. Absent ⇒ skip" | **true** | `prompt_builder.py:1077-1082` renders `- Price regime (displacement axis; distinct from SVI flow_regime): ...` only when at least one window has a non-None `price_regime`, else `""`. The orthogonality warning matches the code comment at `:1069-1071`. | — |
| 25 | `:266-277` | every Contract-2 ctx path: `ctx['svi']['flow_regime']`, `['persistence_lag1']`, `['pressure_price_divergence']`, `ctx['delta']['timeframes'][*]['delta']`, `ctx['absorption_at_levels']`, `ctx['absorption_sweeps']`, `ctx['volume_profile']`, `ctx['heatmap_dynamics']`, `ctx['large_trades']['recent_alerts']` | **true** | `Grep` over `signals/bias_tracker.py`: `:494` `persistence_lag1`, `:501` `pressure_price_divergence`, `:557` `ctx.get("absorption_at_levels")`, `:585` `ctx.get("absorption_sweeps")`, `:678` `ctx.get("heatmap_dynamics")`, `:697` `lt.get("recent_alerts")`. All nine resolve. | — |
| 26 | `:145`, `:831` | liquidity `regime==RANGE`, `BREAKOUT_IMMINENT`, `TRANSITIONAL`, `UPTREND`, `DOWNTREND` | **true** | `indicators/liquidity/dynamics.py:5` and `:698-714`. | — |
| 27 | `:786` (GC only) | "Options chain absent / stale beyond the 30-min pipeline horizon" | **true for GC** | `gc-default.yaml:110` `options_engine.fetch_interval_min: 30`. See row 10 for the forks. | — |
| 28 | `:855` | "Tick size: $0.10 per oz, $10 per tick per contract. Contract size: 100 troy ounces." | **true** | GC spec tick $0.10; the ES fork (`es:865`, 0.25 / $12.50 / $50 × index) and NQ fork (`nq:860`, 0.25 / $5.00 / $20 × index) are each correct for their product. | — |
| 29 | `:860` | "Session boundary: ... reset at the CME session close — 21:00 UTC (summer/DST) / 22:00 UTC (winter), DST-aware; the new Globex session opens an hour later" | **true** | `products/gc.py:55-59` — `MarketHoursSpec(tz=America/New_York, open=time(18,0), close=time(17,0), daily_break=(17:00, 18:00))`. 17:00 ET is 21:00 UTC in EDT and 22:00 UTC in EST; `ZoneInfo` makes it DST-aware; 18:00 ET is the hour-later reopen. The ES and NQ forks carry the identical sentence and it is equally true (same CME clock). | — |
| 30 | `:37` (GC) | dimension 3 is "**Live** — GC options (OG monthlies + weeklies via Rithmic/NATS) including UOA" | **true** | ES fork `es:37` correctly says "SPX index options via CBOE (delayed ~15 min), basis-translated to ES points"; NQ fork `nq:37` correctly adds "**RTH-ONLY**: this dimension votes 09:30–16:15 ET; overnight the map is frozen structural context". That matches `nq.py` `rth_only=True` vs `es.py` `rth_only=False`. All three forks are right about their own feed. | — |
| 31 | `:33` | "If the data prompt carries a `<dimensions>` legend ... treat that legend as authoritative" | **true** | `prompt_builder.py:939-957` renders it, `:506` suppresses it only when a specialist panel is present, and `_PANEL_SYSTEM_ADDENDUM` (`:971-988`) restates the count in that case. The precedence chain is intact. | — |
| 32 | `:21`, `:35`, `:42`, `:307`, `:312`, `:364`, `:839` | the flow-duo collapse (SVI + delta = ONE vote) | **true** | `dimension_ledger.py:21` row 1 — "FLOW (collinear -> ONE vote): delta + svi", and `<delta>`/`<svi>` both render `dimension="flow"` (`prompt_builder.py:1122`, `:1164`). Seven separate statements of the rule in the skill and all seven agree with the ledger. | — |
| 33 | `:40`, `:103`, `:307` | "Volume Profile does not vote" | **true** | `dimension_ledger.py` has no volume-profile row; the section renders `dimension="volume-profile-value"` (`:1733`), a value deliberately outside the four; the legend note (`:946-948`) says "Volume Profile is NOT a votable dimension". `tests/ai/test_skill_dimension_ledger.py` pins it (spec premise, 24 passed 2026-09-06). | — |
| 34 | `:36` | absorption-at-level "is **not** a dimension of its own ... already inside this single vote" | **true** | `prompt_builder.py:944-946` says the same in the legend note; `dimension_ledger.py:23-24` folds it into row 2. | — |
| 35 | `:718-721` | "Measured 2026-08-13 over 6,639 production buckets, `\|signed_pressure_long\|` on a TRENDING_* row never exceeded 0.073 ... the '> 0.35' that stood here until that date was met by 0 of 27 such rows" | **unverifiable** | A historical measurement over production buckets, not a code fact. Nothing at `76d6847e` can confirm or refute it, and the DB is not reachable this session (see below). It is self-dating and self-refuting in the right direction, so it reads as a genuine record. | — |
| 36 | `:274` deployment half | whether `<detectors value_reject="ACTIVE"/>` is actually present in today's prompts | **unverifiable** | Code default is `value_reject_enabled: bool = False` (`config.py:297`, env `AI_VALUE_REJECT_ENABLED`). The runtime value needs the container: `docker inspect booksmart-booksmart-1 --format '{{range .Config.Env}}{{println .}}{{end}}' \| Select-String 'AI_VALUE_REJECT_ENABLED'` → **`failed to connect to the docker API ... dockerDesktopLinuxEngine: The system cannot find the file specified`**. The daemon is down. I did not read `.env.prod` and did not run `docker compose config`. | If the flag is OFF, the skill's guard is doing its job. If it is ON (a session memory says it is `true` in all three containers, and the spec's own premise table measured other env keys on this container earlier today), the guard is correct but the model still cannot see the terminal — row 17. |
| 37 | `:857-858` | "Tuesday: most common day for London-session reversals" / "Friday: often range-compressed (BALANCE)" | **unverifiable** | Market doctrine naming no system field; out of this leg's scope by the spec's own boundary. Not measured against the tape here. | — |
| 38 | `:70-72` | "on structural reads weight SVI ≈ 60% / Delta ≈ 40% ... elevate Delta to ≈ 55%" and `:83` "GEX structure ≈ 35% / hedging composite ≈ 35% / UOA ≈ 30%" | **unverifiable** | These are weights the **model** applies inside `<analysis>`; no code implements or checks them, so there is nothing to be stale against. Recorded so the adjudication does not spend a leg looking. | — |

### Data the model is SHOWN and the skill never teaches

The inverse of staleness, and the same join key finds it. `Grep` over `skills/gc/market_macro.md`
for `vol_regime|Vol regime|Day CVD|full_session_cvd|instant_regime|snr|signed_pressure_ema|persistence_lag_k|imbalance_dispersion|window_fill_pct|cob_blocks|level_reaction|refill|regime_age|displacement_ticks`
(case-insensitive) returns **No matches found**. Every one of those is rendered:

| rendered field | producer | why it matters |
|---|---|---|
| Vol regime (range axis) line | `prompt_builder.py:1091-1097` | The line carries its own doctrine in the prompt — "EXPANDED + BALANCED price = churn/coiling; EXPANDED + TRENDING = climax risk" — and framework 1b (`:617-647`) teaches only the price-regime axis. The model gets a third orthogonal axis with no place in the CRB mapping. |
| Day CVD (`full_session_cvd`) | `:1102-1108` | The skill teaches "session CVD" and "killzone CVD"; the prompt now renders **two** CVD lines with different anchors and explains the difference inline. The skill never says which one the doctrine means. |
| `<level_reaction>` | `:1953-1956` | The only observable for `VALUE_REJECT_CONFIRMED`, which the skill's Contract-2 entry (`:274`) depends on. |
| `<cob_blocks>` | `:1526-1529` | A book-liquidity section in neither the ledger nor the prose dimension list. |
| `instant_regime`, `snr`, `regime_age_seconds`, `persistence_lag_k`, `imbalance_dispersion`, `signed_pressure_ema`, `window_fill_pct` | `:1135-1158` | Seven SVI fields rendered with inline explanations and taught nowhere. `imbalance_dispersion` is the one nearest to VPIN, which is the metric the skill deliberately avoids naming. |
| `displacement_ticks`, `refill_ratio` | `:1173` | Named in the `<absorption>` note as what "quantifies the conviction"; `refill` is the surviving descendant of the deleted iceberg suite (`indicators/liquidity/refill.py`, D358) and the macro skill mentions neither. |

These are **gaps**, not stale claims, so they carry no verdict above. They belong in `findings.md`
beside leg B's ledger gaps, because they are the same shape: something true the model is not told.

### Known-churn items checked and found NOT relevant here

- **Heatmap band re-base** (`46520b6e`, `edbe16b3`). Both commits move `COLUMN_ROWS` to `BAND_ROWS`
  at 2048 in the heatmap **producer/frontend**. Neither touches `heatmap.cluster_ticks`, so the
  cluster-width prose at `:40` is unaffected. `git show --stat` on both.
- **Iceberg suite deleted.** `Grep 'iceberg' skills/*/market_macro.md` → no matches. The macro fork
  is clean; the surviving mentions are in `trader_expert.md:380`, `:788` and the specialist files,
  which are other legs' scope.
- **SVI is signed pressure, not VPIN.** `Grep 'VPIN|toxicity' skills/` → no matches anywhere. The
  macro skill consistently says "signed pressure" and `:1142` even renders the "short and long are
  LOOKBACKS, not sides" clarification. Nothing to fix.
- **`{{token}}` substitution.** `skills/gc/market_macro.md` carries **no** `{{...}}` placeholder
  (read whole). The per-product `{{svi_gate}}` hazard lives in `skills/specialists/*.md`, which is
  leg A-specialists' scope. The macro file cannot raise the unresolved-token `ValueError`
  (`prompt_builder.py:312-324`).
- **Mech directive authoring the directive fields.** In `mech` mode the skill is never loaded at all
  (section 3), so nothing in it can instruct anything. When the LLM returns, `:232-244` does still
  tell it to author `regime`/`bias`/`conviction`/`primary_p`/`alternatives` — which is correct if the
  LLM writes the directive and wrong if mech keeps it. That is the spec's OPEN 1 (what "back online"
  means) and is the operator's call, not a staleness finding.

---

## 3. OPEN 2 — are the product skills loaded at boot in `AI_BRIEF_MODE=mech`?

**No. Not at boot, and not at all on the mech brief path.** A bad edit to `skills/*/market_macro.md`
cannot crash-loop a `mech`-mode process. The trace, in order:

1. **`PromptBuilder` is constructed once at boot** — `main.py:3137`,
   `prompt_builder = PromptBuilder(spec=product_spec, template=analysis_template)`. The same instance
   is handed to all three orchestrators (`main.py:3163` prod, `:3223` signal-shadow, `:3309`
   specialist-shadow), so they share one `_skills_cache`.
2. **The constructor does not read any skill file.** `prompt_builder.py:244-266` builds
   `_skill_tokens` and `_skills_paths` from `(spec, template)` and stops. `Grep '_load_skill'` over
   `src/` returns exactly five call sites and **none is `__init__`**: `:384` and `:713`
   (`trader_expert`), `:429` (`options_flow`), `:489` (`market_macro`), and
   `specialists/registry.py:84` (`specialists/<key>`).
3. **`_load_skill` is lazy and cached** — `prompt_builder.py:326-353`, `self._skills_cache`. It
   raises `FileNotFoundError` on a missing path (`:345`) or empty content (`:351`), and
   `_substitute_skill_tokens` (`:312-324`) raises `ValueError` on an unresolved `{{token}}`. Both are
   loud, and both fire on **first use**, not at import or construction.
4. **`market_macro` is loaded only inside `build_brief_prompt`** — `:489`.
5. **The mech path returns before `build_brief_prompt`.** `orchestrator.py:2138-2195`: when
   `mech_override is not None`, the method builds `content` from
   `mech_override.digest_text + "\n\n" + mech_override.directive_block` (`:2166-2168`), parses it
   with the normal parser (`:2171`), and **returns** a `BriefGenerationResult(provider="mech", ...)`
   at `:2186-2195`. `build_brief_prompt` is at `:2241`, fifty lines further down and unreachable.
   The comment at `:2163-2165` states the intent: "skip ALL brain-path work and return here".
6. **`mech_override` is passed exactly when the mode is mech.** `orchestrator.py:2616-2621` builds
   `mech_override_kwargs` only when `self._brief_mode in {"mech", "mech_shadow"}` and the directive
   is non-None, then passes it at `:2622`.
7. **The signal path is skipped too.** `orchestrator.py:1380-1394`: when `mech_produced`, the
   candidate is built mechanically and `build_signal_prompt` (`:1396`, which loads `trader_expert`
   and `options_flow`) is in the `else` branch.
8. **The daily brief does not use a skill file.** `build_daily_brief_prompt`
   (`prompt_builder.py:561-584`) writes its system prompt as an inline f-string; `_load_skill` is
   not called. So the once-a-day path cannot load the macro skill either.
9. **The specialist registry is independently lazy.** `specialists/registry.py:55-58` — `_prompts()`
   is `@lru_cache(maxsize=1)`, deliberately built "on first USE rather than at import" (the comment
   at `:43-51` records that a module-level instance used to resolve a template at import time), and
   `load_specialist_prompt` (`:68-84`) is itself `@lru_cache`. With `AI_SPECIALIST_ENABLED=false`
   nothing calls it.

**Consequence for the operator, and it cuts both ways.**

- *Reassuring:* a broken `skills/` edit today is inert. `skills/` is a live bind mount, so the file
  is inside the container the instant `Edit` returns, but nothing reads it while `AI_BRIEF_MODE=mech`
  and `AI_SPECIALIST_ENABLED=false`. There is no crash-loop hazard of the 2026-08-14 shape from the
  **top-level product skills** in the current mode.
- *The real hazard is deferred, not absent, and that is the worse shape.* The failure fires on the
  **first brief after the mode is switched back**, not at the deploy that introduced it — and by then
  the edit and its consequence are in different sessions. This is the same delayed-action shape as
  the `.env.prod` trap in `AGENTS.md`. The fallback path makes it worse: if the mech directive is
  ever repaired or absent, `mech_override` is None (`orchestrator.py:2616-2621`) and the very next
  brief takes the brain path straight into `_load_skill`. So a broken skill file is a latent,
  mode-switch-triggered and fallback-triggered failure rather than an immediate one.
- **Do not conclude the same for `skills/specialists/`.** Those files carry the `{{token}}`
  placeholders and are loaded through a different call site (`registry.py:84`); whether anything
  reaches it in the current mode is leg A-specialists' measurement, not mine.

---

## 4. Fork drift worth knowing

Drift that is **not** a deliberate product parameter. Per-product numbers that differ correctly
(tick, tolerance, cluster widths, thresholds, feed) are listed in section 2 as true and are not
repeated here.

| # | drift | GC | ES | NQ | reading |
|---|---|---|---|---|---|
| F1 | 5-minute follow-through threshold | `:851` 500, real 250 | `:856` 4000, real 1500 | `:856` 1500, real 550 | **Stale identically in all three.** D130 re-derived all three templates and no fork followed. Each fork's own template carries a comment naming the old value it is still quoting. The single highest-yield fix in this leg: three lines, one D-number. |
| F2 | large-trade threshold in prose | `:846` 20 = correct | `:851` **100**, real 25 | `:851` 15 = correct | **Fixed in two forks, missed in one.** D162/#143 moved ES from 100 to 25 for notional parity; GC and NQ prose matches their templates and ES does not. This is the exact "a stale sentence fixed in one fork and not the others" shape the spec asked for. |
| F3 | options poll horizon in the blind-spot list | `:786` 30 = correct | `:791` **30**, real 10 | `:791` **30**, real 10 | **Correct in one fork, copied into two where it is wrong.** The inverse of F2: GC's number propagated rather than the forks deriving their own. |
| F4 | killzone naming | `:856` "LON2 (05:40–06:30 UTC) and NY2 (11:40–12:30 UTC)" | `:866` NY1 / NY_CLOSE with UTC+2 = UTC both given | `:861` NY1 / NY_CLOSE with UTC+2 = UTC both given | All three name removed slots (row 7). The ES and NQ forks keep the `UTC+2 = UTC` double annotation that the GC macro dropped, though `gc/trader_expert.md:1031` still has it. So GC's macro is the **least** legible of the three about a fact that is stale in all three. |
| F5 | dimension-2 membership | `:36` includes `absorption` + `absorption_sweeps` | `:36` identical | `:36` identical | Identical drift from `dimension_ledger.py` in all three (row 11). Fix once in the ledger's prose contract, apply three times. |
| F6 | options dimension text | `:37` Rithmic/NATS OG chain | `:37` CBOE SPX, basis-translated | `:37` CBOE NDX + **RTH-ONLY gate** | **Correct and genuinely per-product.** The NQ fork independently teaches the `rth_only=True` consequence ("overnight the map is frozen structural context") that GC and ES must not have. Listed as a positive control: the fork mechanism does work when someone uses it. |
| F7 | line-number offset | base | +5 from `:265` on | +5 from `:265` on, +9 from `:851` on | ES and NQ run 5 lines longer than GC through the middle of the file (the extra product-specific options text at `:37`), and NQ a further 4 in the Product-Specific Knowledge block. Cite by fork, never by GC's number. |

---

## 5. Could not settle

1. **Whether `<detectors value_reject="ACTIVE"/>` renders in production today.** Tried
   `docker inspect booksmart-booksmart-1 --format '{{range .Config.Env}}{{println .}}{{end}}' | Select-String 'AI_VALUE_REJECT_ENABLED|AI_BRIEF_MODE|AI_SPECIALIST_ENABLED'`
   → `failed to connect to the docker API at npipe:////./pipe/dockerDesktopLinuxEngine ... The system cannot find the file specified`.
   The Docker daemon is down this session. I did **not** open `.env.prod` and did **not** run
   `docker compose config`. Code default is `False` (`config.py:297`). The spec's premise table
   measured `AI_BRIEF_MODE=mech` and `AI_SPECIALIST_ENABLED=false` on this container earlier today,
   so the daemon was up; re-run the command above when it is back. **This does not change any verdict
   above** — row 17's mechanism is true either way, and the `<level_reaction>` gap (row 17's note) is
   independent of the flag.
2. **Whether the `<level_reaction>` gap has ever cost a real trigger.** Answering it needs
   `staging_mech_directives` / `signals` rows carrying a `VALUE_REJECT` token, which is a DB query
   and the DB is behind the same dead daemon. The gap itself is settled by code
   (`prompt_builder.py:1936-1951` renders it, `Grep 'level_reaction' skills/gc/market_macro.md`
   returns nothing); only its production cost is open.
3. **The `:718-721` 6,639-bucket measurement.** A dated production measurement, not a code fact.
   Same DB constraint. It is internally consistent and self-correcting, so I have no reason to doubt
   it; I simply cannot re-run it.
4. **Whether `_mech_candidate_enabled` is true in production.** It comes from
   `ai_config.mech_candidate_enabled` (`main.py:3199` → `orchestrator.py:553`). This decides whether
   step 7 of the OPEN 2 trace (the signal path skipping `build_signal_prompt`) actually holds today.
   It does **not** affect the OPEN 2 answer for the **brief**, which turns only on `mech_override`
   and is settled. Same daemon constraint.

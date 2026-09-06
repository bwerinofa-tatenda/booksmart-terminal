# Leg A-trader: is the signal prose still true?

Read-only staleness audit of `skills/{gc,es,nq}/trader_expert.md` and `skills/{gc,es,nq}/options_flow.md`
against the code that renders and consumes them.

**Commit under review:** `76d6847e`. Every file cited was checked with
`git diff 76d6847e --stat -- <path>`, which returned **0 lines of drift** for all nine subject files
(`skills/gc/trader_expert.md`, `skills/gc/options_flow.md`, `prompt_builder.py`, `orchestrator.py`,
`geometry.py`, `construction.py`, `bias_tracker.py`, `svi/tracker.py`, `gc-default.yaml`), so the
working-copy line numbers below **are** the `76d6847e` line numbers.

**Verdict counts:** 14 stale, 11 true, 3 unverifiable.

---

## 1. Rendered sections of the signal USER prompt

`PromptBuilder.build_signal_prompt` (`src/booksmart/ai/prompt_builder.py:355-461`) assembles the user
message as:

```
## Signal Analysis Request
{frame}{recap}{decision_rel}
{macro_section}{uoa_section}{data_sections}
## Task ...
```

`{data_sections}` is `_format_context_sections` (`:1018`). When a specialist panel is present the
whole raw render is wrapped by `_wrap_with_panel` (`:1003-1016`) and relabelled `<evidence_only>`,
and `_PANEL_SYSTEM_ADDENDUM` (`:971-988`) is appended to the SYSTEM prompt.

Tag list established with:
`grep -n "f'<\|f\"<\|'<[a-z_]*  *freshness" src/booksmart/ai/prompt_builder.py`

| tag / label | producer `file:line` | fields it carries | notes |
|---|---|---|---|
| `<dimensions ...>` | `prompt_builder.py:939-957`, emitted `:1037` | `DIMENSION_ROWS` from `ai.dimension_ledger`, plus the collinearity note and the role trailer | Shared with the brief prompt. Pinned against the prose by `tests/ai/test_skill_dimension_ledger.py`. |
| macro holiday alert (plain text, no tag) | `_format_macro_section`, `prompt_builder.py:735` | holiday / thin-liquidity warnings | Not XML; the prose never names it. |
| `<delta freshness= source="delta_tracker" dimension="flow">` | `:1121-1124` | `session_cvd`, `full_session_cvd` (day-anchored), `returns_points`/`returns_pct` per window, `price_regime` line, `vol_regime` line, `timeframes` JSON (horizon label stripped), reward check | `last_price` is in the payload (`bias_tracker.py:419`) but is not rendered as its own line. |
| `<svi freshness= warmup= bucket_duration_s= dimension="flow">` | `:1163-1166`, gated at `:1127` | `flow_regime`, `buckets_completed`, `instant_regime`, `snr`, `regime_age_seconds`, `signed_pressure_short/long`, `signed_pressure_ema`, `persistence_lag1`, `run_length`, `sign_flip_rate`, `persistence_lag_k`, `imbalance_dispersion`, `lead_corr_k`, `cum_signed_volume`, `pressure_price_divergence`, `signed_imbalance`, `bucket_duration_seconds`, `current_bucket_fill_pct`, `window_fill_pct`, `window_seconds` | **Gate is `buckets_completed >= 5`**, not 20. See claim #2. |
| `<absorption freshness= source="absorption_detector" dimension="absorption">` | `:1181-1184` | last 5 events, horizon label stripped: `displacement_ticks`, `refill_ratio`, outcome | Burst outcome, distinct from `absorption_at_levels`. |
| `<absorption_sweeps ... dimension="absorption">` | `:1197-1200` | last 5: IMPACT/RATIO class, `price_level`, `displacement_ticks`, `timestamp` | |
| `<large_trades ...>` | `:1314` | `threshold_contracts`, `recent_alerts`, `last_alert_age_seconds`, `last_seen_trade_volume`/`_side`/`_price`, `active_followthrough_windows`, `recent_followthroughs` | Threshold is rendered live at `:1216`, so the prose's hardcoded default is decorative but still read as doctrine. |
| `<heatmap freshness= ... dimension="book-liquidity">` | `:1457-1462` | key levels with `block_flag`, `largest_resting_level`, ages, `persistence_pct`; **`removed:` line** at `:1452` (`price role swept\|pulled age`); regime + confidence | The `removed:` line is the only rendering of level removal. The literal `LEVEL_REMOVED` appears nowhere in the file. See claim #7. |
| `<liquidity_targets freshness="live" dimension="book-liquidity">` | `:1504-1508` | up to 8 rows: `T{i} [R\|S] price (dir, Nt, trend)`, `src:`, `tier:`, `+strong`, `conf`, `blk:size@ages`, **`place:`** (`:1500`), **`t1ok`** (`:1502`) | All three fields the Task line at `:458` names are real. |
| `<cob_blocks freshness="live" dimension="book-liquidity">` | `:1526-1530` | `price side size lots age:Ns`, `unverified` flag, far-block note | **Never named as a tag anywhere in the trader prose** (`grep -c cob_blocks skills/gc/trader_expert.md` → 0); GATE 6 refers to "live COB block" as a concept only. |
| `<liquidity_markers ...>` | `:1616` | marker rows (`PULL_UNFILLED`, `ABSORPTION`, `INTEREST_FADING`, `MAGNET_TARGET`, `DEFENDED_LEVEL`) | Named at trader `:772`. |
| `<volume_profile ...>` | `:1732` | POC / VAH / VAL / HVN / LVN / naked levels, developing VA | |
| `<absorption_at_levels ...>` | `:1772` | per-level `level_outcome` HELD/BROKEN/REJECTED, `level_price_zone`, `level_role`, `side`, `volume_delta_ratio` | Owned by BOOK-LIQUIDITY, never its own dimension (`:944-946`). |
| `<options ...>` (+ 0DTE sub-block) | `:1806`, sub-block `_format_options_0dte_subblock` `:2063`, injected `:1802-1804` | gamma regime, call/put walls, `zero_gamma`, `gex_basis`; 0DTE sub-block suppressed when `freshness == "stale"` | `<options_0dte>` is never named in the trader prose. |
| `<hedging_pressure ...>` | `:1842` | `regime`, `call_wall_strike`, `put_wall_strike`, composite | |
| `<hedging_pressure_buckets note="overlapping views, not a ...">` | `:1864-1867` | per-DTE-bucket views | Never named in the trader prose. |
| `<calendar ...>` | `:1894` | `event_name`, `minutes_until`, `impact` | |
| `<level_reaction ...>` | `:1954` | S1-S6 touch classification per tracked level, most recent terminal confirmation | |
| `<frame>` | `_format_frame` `:1974`, emitted `:2004` | session / killzone framing | Never named in the trader prose. |
| `<decision_relevance>` | `_format_decision_relevance` `:2092`, emitted `:2221`/`:2224` | includes the `SQUEEZE_WATCH armed ...` line at `:2109-2114` | Never named in the trader prose. |
| `<macro_directive>` | `_format_macro_directive` `:2227`, emitted `:2259` | `bias`, `primary_p`, `conviction`, `regime`, `dimensions_aligned`, `malformed` | |
| `<bias_status squeeze_watch= armed_minutes=>` | `_format_bias_status` `:2269`, emitted `:2287` | `STATUS[:NEW_BIAS]`, `fired_trigger`, squeeze-watch attrs | |
| `<active_position ...>` | `_format_active_position` `:2293`, emitted `:2324` | the open signal being re-evaluated | Conditional. |
| `<macro_brief>` | `build_signal_prompt:420-422` | the upstream brief verbatim | |
| `<hunt_directive>` | caller-supplied, spliced at `:420` | P2 priming block | |
| `<specialist_panel id= generated_at=>` with `<flow_vote>`, `<flow_detail>`, `<leg>`, `<dim>`, **`<fusion>`** | `specialists/fusion.py:415-477` | `<fusion>` carries `dominant_dimensions_aligned`, `dominant_alignment_score`, `long_dimensions_aligned`, `short_dimensions_aligned`, `long_alignment_score`, `short_alignment_score`, `dominant_side` | Only when a panel exists. `<fusion>` and its attributes are taught by **code** (`prompt_builder.py:983-987`, `:400-406`) and by **no skill file**. See claim #12. |
| `<evidence_only note=...>` | `:1011-1016` | wraps the whole raw render above | Only when a panel exists. Named once in the trader prose (`:114`). |

### The options prompt is not separately built. It is a 3-anchor slice of `options_flow.md`.

There is no second builder for options. `build_signal_prompt:426-437` loads `options_flow.md` and passes
it through `_extract_uoa_interpretation` (`:2338-2385`), which captures only three anchors and stops at
the next `## ` heading:

| anchor captured | GC lines reaching the prompt |
|---|---|
| `### BULLISH Flow Patterns` | `options_flow.md:34-74` (bullish, bearish, noise-vs-signal, severity ladder) |
| `### When UOA Aligns with Microstructure` | `:105-127` (aligns + conflicts) |
| `## Principles` | `:197-209` |

Headings from `grep -n "^#\{1,3\} " skills/gc/options_flow.md`. **Everything else in the file never
reaches the signal user message**, including:

- `## Absence & freshness caveat` (`:185-196`) — the Black-76 recompute, the ~30-min GEX staleness, the
  "do not infer a pin from absent data" rule, and on NQ the **RTH-only / overnight-frozen map** warning.
  This is the most safety-relevant text in the file and the signal model never sees it.
- `## Futures Large-Trade Cross-Check` (`:128-153`) — where the follow-through defaults live.
- `## Interpreting UOA for Gold (GC)` (`:75-92`) — the direct-chain / no-GLD-proxy statement.

The UOA section is also plain Markdown, not XML: `## Real-Time Options Flow (UOA)` at `:432`.

---

## 2. Claims judged

Ranked stale first; within stale by how wrong the model's read would be.

| # | `file:line` | claim (quoted) | verdict | evidence | what the model gets wrong |
|---|---|---|---|---|---|
| 1 | `skills/gc/trader_expert.md:517-545` (GATE 6), `:951-956` (Output Format), `:191`/`:207`/`:224`/`:374`/`:384`/`:392` (LOW tier) — all three forks | "Stop Loss: [price] ([reason...])" and "T1: [price] (tier:...)" and "stop AT that reversal (max 5-tick, never wide/ATR)" | **stale** | `grep -n "stop_loss" src/booksmart/ai/orchestrator.py` → `:3641` *"``stop_loss`` and ``targets`` are NO LONGER read from the response. Mechanical geometry (``_apply_mechanical_geometry``) is their sole writer as of Phase 3; the LLM never again decides where risk sits."* Call sites `:1477`, `:1632`, `:3577`, `:3620`; parser sets `"stop_loss": None` at `:3497` and `:3591`. `geometry.py:49` `TARGET_R_MULTIPLES = (1.0, 2.0, 3.0)`; `geometry.py:9-11` records the LOW cap as "PREFERRED rather than enforced, being a level-proximity quantum and not a risk budget (D447)"; `orchestrator.py:3795-3803` records `stop_cap_exceeded` **without declining** | The model believes it authors risk. Worse, the prose makes it **refuse to emit**: GATE 6 says "If no Liquidity Targets / VP level / wall exists in the proposed direction: NO SIGNAL", and the LOW profile says a signal without a "tight (≤5-tick) stop" cannot be LOW. So dead geometry rules are suppressing live signals. The model also writes an R-ladder the runtime overwrites with `mechanical 1R/2R/3R` and `tier: None`. |
| 2 | `trader_expert.md:290` (all three forks) | "The code owns the threshold and forces the defer at `buckets_completed < 20` — do not substitute a lower number of your own." | **stale** | `svi/tracker.py:528` `if total < cfg.directional_min_buckets: return "WARMING_UP"`; `directional_min_buckets: 5` in all three templates (`grep -n directional_min_buckets config/templates/*.yaml`). `warm_up_buckets: 20` gates only CHOPPY/TRENDING eligibility (`tracker.py:531` `chop_trend_ok = total >= cfg.warm_up_buckets`). `mech_dimensions.py:232` defers only on `regime == "WARMING_UP"`. `prompt_builder.py:1127` renders `<svi>` at `>= 5` | Flow is suppressed for 15 extra buckets it is entitled to vote in — at GC's ~300 s bucket that is over an hour of every session. And the same file **contradicts itself**: `:81` says "Flow only votes at all if SVI is past `WARMING_UP` (5 or more buckets in this prompt)", which is correct. The model is given two numbers and told the larger one is code-owned. |
| 3 | `skills/es/trader_expert.md:789` | "A block is a single resting level at/above the block size (default 2000)" | **stale** | `grep -n "block_min_size" src/booksmart/signals/construction.py` → ES `:96` `"block_min_size": 300`. The ES template comment records why: "2000 sat above ES's own p99 resting size … 300 is 0.76x its median … (D455)" | 6.7x too high. The model concludes ES never has a block, so tier-A targets and the GATE 6 tier preference are unreachable on ES by reasoning alone, while the runtime is flagging blocks at 300. |
| 4 | `skills/es/trader_expert.md:826`, `skills/es/options_flow.md:136` | "the runtime threshold (default 100 contracts)" / "default 100 ES contracts" | **stale** | `config/templates/es-draft.yaml:45` `threshold_contracts: 25`, comment: "was 100 = $36.86M -> 0.81 alerts/h vs NQ 8.42; D162/#143" | 4x too high. The prose's own size-vs-tape test at `:830` tells the model to compare a print against "the typical print size"; anchored at 100 it dismisses genuine 25-99 lot alerts as noise and skips Step B. |
| 5 | `trader_expert.md:837` GC / `:841` ES / `:841` NQ; `options_flow.md:133` all three | "default **100 in 1m** / **500 in 5m**" (GC), "**800** / **4000**" (ES), "**300** / **1500**" (NQ) | **stale** (5m only; 1m is correct in all three) | `grep -n followthrough config/templates/*.yaml`: GC `250` ("was 500 = 5x the 1m bar, **unreachable**; D130"), ES `1500` ("was 4000, unreachable; D130, D475"), NQ `550` ("was 1500 = 5x the 1m bar, unreachable; D130") | Every fork carries the exact value its own template comment calls unreachable. The model treats a 5m follow-through as near-impossible and discounts one when it fires — 2.0x wrong on GC, 2.7x on both index products. |
| 6 | `trader_expert.md:542` (GC only) | "may claim T1 even when nearer than $10 (it cleared the >=30-tick floor)" | **stale** | `construction.py:77` GC `"min_t1_ticks": 30`; GC tick `$0.10`, so the floor is **$3.00**, not $10. ES `:544` "2.5 points (>=10-tick floor)" = 10 x 0.25 ✓; NQ `:544` "18.75 points (>=75-tick floor)" = 75 x 0.25 ✓ | Internally inconsistent in the GC fork alone: the `$10` is a leftover from `min_t1_ticks: 100`. The model over-trusts `t1ok` on rows between $3 and $10 and, reading the dollar figure rather than the tick floor, mis-sizes what "near band" means by 3.3x. |
| 7 | `trader_expert.md:501-502`, `:993`, `:1014` (all forks) | "no LEVEL_REMOVED", "sweep with no LEVEL_REMOVED / BROKEN" | **stale (renamed)** | `grep -n "LEVEL_REMOVED" src/booksmart/ai/prompt_builder.py` → **no hits**. The data renders inside `<heatmap>` as `lines.append("removed: " + ...)` at `:1452`, format `price R\|S swept\|pulled age` (`:1441-1450`). `LEVEL_REMOVED` exists as a code constant (`core/models.py:142`, `indicators/liquidity/heatmap.py:283`) but never in the prompt | The model looks for a token that is not in its context, finds nothing, and fires `WAIT_SWEEP_EMPTY` on a sweep the `removed:` line actually confirms. GATE 4b becomes a one-way suppressor. The `swept` vs `pulled` distinction it needs is rendered and never explained. |
| 8 | `trader_expert.md:833` (all forks) | "large relative to the displayed inside-quote size from the latest `<bbo>` snapshot" | **stale (phantom section)** | `grep -n "bbo" src/booksmart/ai/prompt_builder.py` → **no hits**. Tag census of the prose: `grep -o "<[a-z_]\+>" skills/gc/trader_expert.md \| sort \| uniq -c` lists `<bbo>` once; it is the only named tag with no producer | The sweep definition rests on data the model is never shown. It must either invent an inside-quote size or abandon the sweep read entirely. |
| 9 | `trader_expert.md:926` (all forks) | "Near-BBO imbalance inverts {below 0.5 \| above 2.0}" — tiebreaker | **stale (phantom field)** | `grep -n "imbalance" src/booksmart/ai/prompt_builder.py` → only `imbalance_dispersion` (`:1148`) and `signed_imbalance` (`:1154`), both SVI bucket statistics, neither a book ratio | An Invalidation-Vocabulary row keyed to a field that does not render. The prose already softens it ("pair with `[PULLING@{price}]`"), so the damage is bounded, but it teaches a nonexistent instrument. |
| 10 | `trader_expert.md:380` (all forks) | structural level qualifies on "persistence_pct >= 0.5, a HELD absorption price, or an iceberg location" | **stale** | Same file `:292` and `:788` both say `iceberg_flag` was **removed** as an MBP artefact. `grep -rn "iceberg" skills/` shows `:380` is the only surviving *affirmative* use. The suite is deleted; the descendant is `indicators/liquidity/refill.py` (D358) | Self-contradiction inside one file. The model can qualify a structural level on evidence the same file tells it twice does not exist. |
| 11 | `src/booksmart/ai/prompt_builder.py:2398` (`_default_trader_system`) | "...liquidity structure, dynamics, institutional flow, iceberg detection) to determine" | **stale** | `grep -n "iceberg" src/booksmart/ai/prompt_builder.py` → one hit, `:2398`. This is the fallback system prompt used when no trader skill resolves | Same deleted suite, in **code** rather than prose, so it is outside the skill-refresh change list unless flagged. Reachability is low (`_load_skill` raises on a missing path, `prompt_builder.py:361`), but it is a live string. |
| 12 | `trader_expert.md` (all forks) — absence | `<fusion>` and `long_dimensions_aligned` / `short_dimensions_aligned` / `dominant_side` | **stale (gap)** | `grep -rn "long_dimensions_aligned\|short_dimensions_aligned\|dominant_side\|<fusion" skills/` → **zero hits across all 15 skill files**. The prose teaches `dimensions_aligned` only (`trader_expert.md:14`, `:85`, `:101`, `:125`, `:772`). The runtime supplies the mechanism from code: `prompt_builder.py:400-406` (`confluence_task`) and `:983-987` (`_PANEL_SYSTEM_ADDENDUM`), both of which fire **only when a panel is present** | When specialists are on, the model is told by a code-injected paragraph to count from a tag its 1,049-line doctrine file has never mentioned, using field names the doctrine never uses, while the doctrine's own Conviction table keys on a differently-named count. The mechanism is not missing — it is taught in the one place the operator does not maintain. |
| 13 | `trader_expert.md:910-911` (all forks) | "current price is reconstructed from the nearest heatmap key level, tick 0.10" | **stale (demoted)** | `bias_tracker.py:404-428` `current_price_from_context` is a 3-tier chain: (1) `ctx["delta"]["last_price"]`, (2) `ctx["large_trades"]["last_seen_trade_price"]`, (3) the key-level reconstruction, "used only when neither traded price is available" (`:412-413`) | Minor. The model believes `@price` tolerance is measured against a reconstructed level when it is normally measured against the last traded price, which is tighter and more accurate. Tolerance values themselves are correct per fork (GC 5t/$0.50, ES 2t/0.50pt, NQ 12t/3.0pt — `bias_tracker.price_tolerance_ticks` in each template). |
| 14 | `trader_expert.md:905-935` (all forks) — absence | The Invalidation Vocabulary omits `VALUE_REJECT` | **stale (gap)** | `bias_tracker.py:71-74` `_LEVEL_REACTION_SCENARIOS` includes `"VALUE_REJECT": "VALUE_REJECT_CONFIRMED"`; `:87` `_VALUE_REJECT_ROLE = {"ABOVE": "resistance", "BELOW": "support"}`; evaluator dispatch `:524-525`. The vocabulary teaches `S1_REVERSAL`, `S3_TRAP`, `S2_BREAK` from that same map and stops | The one level-reaction trigger the leg brief flags as newly ON is the one the model is never taught to write. Token form is `[VALUE_REJECT:ABOVE@{price}]`. |
| 15 | `trader_expert.md:81` | "Flow only votes at all if SVI is past `WARMING_UP` (5 or more buckets in this prompt)" | **true** | `svi/tracker.py:528` + `directional_min_buckets: 5` in all three templates; `prompt_builder.py:1127` renders `<svi>` at `>= 5` | — (it is `:290` that is wrong, not this) |
| 16 | `trader_expert.md:33-51`, the four-dimension table | FLOW / BOOK-LIQUIDITY / OPTIONS-GAMMA / LARGE-PRINTS, VP does not vote | **true, and gated** | `tests/ai/test_skill_dimension_ledger.py:93-99` `test_trader_prose_table_lists_exactly_the_code_dimensions` asserts the prose table equals `_COLLINEARITY_LEGEND`; `:103-118` forbids any fork teaching a six-dimension ledger. Spec premise records 24 passed 2026-09-06 | — |
| 17 | `trader_expert.md:524-542` GATE 6 tier preference, `place:`, `t1ok` | tier A/B/C, `place:` front-run price, `t1ok` near-band flag | **true** | `prompt_builder.py:1486-1502` renders `tier:`, `+strong`, `conf`, `blk:`, `place:` and `t1ok` on each row; `:458` restates the rule in the Task line | — |
| 18 | `trader_expert.md:539` GC / `:541` ES / `:541` NQ | front-run "2 ticks in front, 3 for a strong block" (GC) / 1 and 2 (ES) / 4 and 6 (NQ) | **true** | `construction.py:78-79` GC 2/3, `:92-93` ES 1/2, `:108-109` NQ 4/6 | — |
| 19 | `trader_expert.md:785` GC / `:789` NQ | block size "default 20" (GC) / "default 50" (NQ) | **true** | `construction.py:80` GC 20, `:110` NQ 50 (only ES is wrong; see #3) | — |
| 20 | `trader_expert.md:822` GC / `:826` NQ | threshold "default 20 contracts" (GC) / "default 15" (NQ) | **true** | `gc-default.yaml:42` 20, `nq-draft.yaml:45` 15 (only ES is wrong; see #4) | — |
| 21 | `trader_expert.md:191`/`:207` NQ, `:544` NQ | LOW cap "max 12-tick", ">=75-tick floor" | **true** | `construction.py:102` NQ `low_risk_cap_ticks: 12`, `:107` `min_t1_ticks: 75` — but note the cap is **preferred, not enforced** (`geometry.py:9-11`, D447), which is claim #1's problem, not a per-fork numeric one | — |
| 22 | `trader_expert.md:49` (per fork) | VP bars vs book-liquidity clusters: GC $1.00/10t vs $2.00/20t; NQ 5.00pt/20t vs 15.0pt/60t | **true** | `gc-default.yaml:83` `volume_profile.cluster_ticks: 10`, `:51` `heatmap.cluster_ticks: 20`; NQ template VP 20 / heatmap 60 | — |
| 23 | `options_flow.md:71-74` GC/ES, `:73-76` NQ (severity ladder) | GC/ES: LOW <$100K, MEDIUM $100K-500K, HIGH $500K-$2M, EXTREME >$2M. NQ: $150K / $750K / $3M | **true, and derived** | `options/uoa/detector.py:445-451`: below `min_premium_usd` → not a block; `>= extreme_premium_usd` → EXTREME; `>= min_premium_usd * 5` → HIGH. Templates: GC/ES `{min: 100000, extreme: 2000000}`, NQ `{min: 150000, extreme: 3000000}`. 100000x5 = 500000 ✓, 150000x5 = 750000 ✓ | — (both ladders track their template exactly, including the un-configured HIGH rung) |
| 24 | `options_flow.md:190-191` (GC) | "The NATS path is BBO-only … Greeks are recomputed (zero-carry Black-76 …)"; "Full GEX recomputes only every ~30 min (`PIPELINE_INTERVAL_SEC`)" | **true** | `options/engine.py:45` `PIPELINE_INTERVAL_SEC: int = 30 * 60`; `gc-default.yaml:109-111` `options_engine.fetch_interval_min: 30` with the comment that omitting the key would flip GC to 20 | — but see section 1: this paragraph never reaches the signal prompt. |
| 25 | `trader_expert.md:1034` (GC) | "live GC options (OG monthlies + weeklies via Rithmic/NATS) — no GLD proxy" | **true** | `gc-default.yaml:104-107` `options_policy` carries both `max_days_to_expiry: 75` and `weekly_max_days_to_expiry: 14`, so weekly roots are discovered. Matches AGENTS.md's re-measurement (11 GC expiration roots, ~2,400 strikes, 2026-08-31) | — |
| 26 | `mech_inputs.py` key paths vs the prose's field vocabulary | `absorption_at_levels` / `level_outcome` / `level_price_zone` / `level_role`, `absorption_sweeps` / `price_level`, `hedging_pressure` / `regime` / `call_wall_strike` / `put_wall_strike`, `calendar` / `minutes_until` | **true** | `mech_inputs.py:25-46` KEYMAP evidence block, each entry citing the producing module and line | — |
| 27 | `trader_expert.md:292`, `:788` | `iceberg_flag`, `resilience`, `avg_order_count`, `volume_per_order` "were **removed**"; book is MBP-only | **true** | Confirms itself against `:380` failing (#10). No `iceberg_flag` producer in `prompt_builder.py` | — |
| 28 | whether the signal LLM path fires today | — | **unverifiable** | `grep -n "build_signal_prompt" src/booksmart/ai/orchestrator.py` → exactly one call site, `:1396`, and it is **not** gated by `brief_mode` (that validator, `config.py:335-365`, governs the brief). Whether `AI_ENABLED` / the signal interval are set live needs container env, which this leg did not probe | The prose is live whenever the signal LLM runs; the leg cannot say whether it runs now. |
| 29 | VALUE_REJECT live state | "VALUE_REJECT is ON in all three containers" (given in the leg brief) | **unverifiable here** | `config.py:297` `value_reject_enabled: bool = False  # env: AI_VALUE_REJECT_ENABLED` — the default is OFF and the ON claim depends on container env this leg did not read. Note `mech_inputs.py:99` hardcodes `"value_reject_active": "CONST False"` for the **mech** path with the note that the synthesizer never emits a VALUE_REJECT token | Only affects claim #14's priority, not its correctness: the token is evaluator-supported either way. |
| 30 | `trader_expert.md:168-181` "Reliability flags and cross-reads (production-observed)" and the dimension-3 weights (GC 35/35/30, NQ 45/35/20) | — | **unverifiable** | No code owns these weights: `grep` finds no `gex_structure`/`hedging_composite` weighting constant. They are prose-only guidance to the model, so there is nothing to be stale *against*. The NQ fork already says "revalidate during the NQ soak" | Flagged so the adjudication does not treat silence as agreement. |

---

## 3. Fork drift worth knowing

Whole-file drift, `wc`-level: `diff` differing lines gc-es / gc-nq / es-nq is 93 / 96 / 67 for
`trader_expert.md` and 62 / 85 / 61 for `options_flow.md` (spec §1).

### `options_flow.md`, the 85-line gc↔nq delta: mostly the real product split

**Deliberate product parameter, leave alone (roughly 60 of the 85 lines):**

- **Source and vendor.** GC is a direct Rithmic OG chain read as GC price levels
  (`options_flow.md:78`, `:85`); ES is CBOE SPX basis-translated (`es:2`, `:83-84`); NQ is CBOE NDX
  basis-translated **RTH-only** (`nq:2`, `:83-84`). This is the `OPTIONS_PROVIDER` split and it is
  correct.
- **Greeks provenance.** GC recomputes zero-carry Black-76 off a BBO-only NATS path (`gc:190`); the
  CBOE forks pass vendor greeks through (`es:196`, `nq:197`). Correct.
- **Refresh cadence.** GC ~30 min (`gc:191`, `PIPELINE_INTERVAL_SEC` = 1800 at `engine.py:45`);
  ES/NQ ~10 min on top of a ~15-min vendor delay (`es:197`, `nq:198`), matching
  `options_engine.fetch_interval_min: 10` in both index templates. Correct.
- **NQ's frozen-overnight map** (`nq:2`, `:83`, `:196`, `:198`, `:215`) tracks `nq.py:86` `rth_only=True`.
  Correct and load-bearing.
- **Role escalation.** GC is "amplify or dampen, never vote a direction alone" (`gc:5`); the index
  forks are "first-class structural map" that may anchor a BALANCE/pinning primary (`es:6`, `nq:6`).
  A doctrine choice, not drift.
- **Premium ladder.** GC/ES $100K/$500K/$2M vs NQ $150K/$750K/$3M — **not drift**, it is
  `block_premium_usd` per template rendered through `detector.py:445-451`. This one looks like drift
  and is not.
- **Print source ≠ map source** (`es:83`, `nq:83`) — a genuine ES/NQ-only fact with no GC analogue.
- **DTE-driven dealer flows** (`net_charm` / `net_vanna` / `zero_delta`, `es:18-19`) — present on both
  index forks, absent from GC.

**Genuine drift (roughly 25 of the 85 lines):**

- **Follow-through 5m in every fork** (`gc:133` 500, `es:139` 4000, `nq:140` 1500) against 250 / 1500 / 550.
  Claim #5. Not a product parameter — all three are the retired pre-D130 value, and the ES prose's 4000
  is now NQ's correct-looking 1500, which is how this reads as deliberate when it is not.
- **ES threshold "100 ES contracts"** (`es:136`) against 25. Claim #4. GC (20) and NQ (15) are right.
- **Punctuation drift with no meaning:** GC uses `$100K-$500K` (hyphen), ES/NQ use `$100K–$500K`
  (en dash) in the same table (`gc:71-72` vs `es:74-75`). The en dash is banned by `.vale.ini`
  (`BookSmart.EnDash`) and by the ruling of 2026-08-18; it survives here because `skills/` is
  ungoverned by Vale. Cosmetic, but it means the three forks are not diffable by eye.

### `trader_expert.md`, gc↔nq: almost entirely locked product parameters

Every numeric that differs traces to `LOCKED_PRODUCT_PARAMS` or the product template and is **correct
per fork**: LOW cap 5/2/12 ticks, front-run 2-3 / 1-2 / 4-6, T1 floor 30/10/75 ticks, key-level
proximity 5/2/12 ticks, `@price` tolerance 5/2/12 ticks, VP-vs-heatmap bin widths, tick and contract
size, killzones, session boundary. Three non-parameter differences worth noting:

1. **GC's `$10` near-band** (`gc:542`) is the one arithmetic error in the set — ES and NQ recomputed
   their dollar figure when the tick floor moved and GC did not. Claim #6.
2. **ES's block size 2000** (`es:789`) is the one locked-parameter value that was not re-synced after
   D455. Claim #3.
3. **NQ carries a real extra rule the other forks lack**: the index-product gamma escalation at
   `nq:428-431` (price within ~0.3% of a strong OI-built wall with flow pushing into it is a full
   `WAIT_OPTIONS_FADE`, rather than the one-tier haircut). Deliberate; it is the counterpart of the
   "first-class map" role change. It has no code enforcement, so it sits with claim #30.

All three forks are **identical** on every stale claim except #3, #4 and #6 — the stop/target contract,
the `< 20` warm-up, the `<bbo>` phantom, `LEVEL_REMOVED`, the iceberg line, the missing `<fusion>` and
the missing `VALUE_REJECT` token are byte-identical across gc/es/nq. A fix to one is a fix to three.

---

## 4. Could not settle

1. **Whether the signal LLM path is live today.** `build_signal_prompt` has exactly one call site
   (`orchestrator.py:1396`) and no `brief_mode` gate in front of it, so `AI_BRIEF_MODE=mech` does not
   by itself silence the trader prose. Deciding it needs the container env (`AI_ENABLED`,
   `AI_SIGNAL_INTERVAL_SECONDS`, `AI_SIGNAL_SHADOW_ENABLED`), which this leg did not probe — the leg
   is read-only over the repo and leg A-macro owns the runtime question (spec OPEN 2).
2. **`AI_VALUE_REJECT_ENABLED` in the three running containers.** `config.py:297` defaults it False.
   The leg brief states it is ON; this leg found no repo artifact that settles it. Tried:
   `grep -rn "VALUE_REJECT" src/booksmart --include=*.py` and the template files, neither of which
   carries an env value. It changes only how urgent claim #14 is.
3. **The dimension-3 sub-weights and the "production-observed" reliability flags**
   (`trader_expert.md:168-181`). Tried `grep` for any weighting constant tying GEX structure, the
   hedging composite and UOA to 35/35/30; there is none. They are prose-only, so this leg can say they
   are unenforced but cannot say whether they are still *right*. They need a measurement, not a grep,
   and belong with the ledger leg or a soak.
4. **What `_default_trader_system` (`prompt_builder.py:2387-2403`) is reachable from.** `_load_skill`
   raises rather than falling back when a template path is missing (`:361`, `:367`), so the default
   system prompt looks unreachable in production; but the fallback is constructed unconditionally and
   this leg did not trace every constructor. Claim #11 is recorded as a live string regardless, because
   correcting it costs one line.

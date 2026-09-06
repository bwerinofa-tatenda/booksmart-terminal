# AI prompt refresh: findings and proposed change list

Adjudication of the four leg reports in this directory (`leg-a-macro.md`, `leg-a-trader.md`,
`leg-a-specialists.md`, `leg-b-ledger-gaps.md`), per section 4 of
`tasks/ai-prompt-refresh-2026-09-06.md`. Every `file:line` is against **`76d6847e`**; resolve with
`git show 76d6847e:<path>`. Nothing under `skills/`, `config/` or `src/` was edited. Every item below
is a proposal until the operator says otherwise, because the prose is doctrine the trader reads
through the brief.

**Leg counts, as the legs reported them.** A-macro 12 stale / 31 true / 4 unverifiable. A-trader
14 / 11 / 3. A-specialists 17 / 22 / 2. B-ledger: 29 of 46 entries prompt-relevant; taught 5,
partly 8, gap 14, contradicted 2. After merging the items two legs found independently (the 5-minute
follow-through and the ES large-trade threshold), section 2 carries **34 distinct stale claims** and
section 3 **21 distinct gaps**.

---

## 1. Cross-leg adjudications

Where two legs disagreed, or one leg's finding changes the weight of another's.

| # | question | resolution | evidence |
|---|---|---|---|
| X1 | Are skill files loaded at boot in `mech` mode? A-macro says no (lazy, first use); A-specialists says the six specialist files are "parsed and token-substituted at process start". | **A-macro is right, for the specialists too.** `load_specialist_prompt` has two callers in `src/`, `runtime.py:426` (the call path) and `runtime.py:617` (the prompt hash on a run record). Both sit inside a specialist run. `_prompts()` is `@lru_cache` built on first use (`registry.py:55-58`), and the startup probe is skipped at `main.py:3370-3372`, which A-specialists itself cites. So a bad token or a missing file is a **deferred** hazard on every surface: it fires on the first brief after the mode switch, the first specialist call after the gate opens, or the first mech fallback, not at the deploy that introduced it. OPEN 2 of the spec is closed as **no**. | `grep -rn "load_specialist_prompt(" src/booksmart` → `runtime.py:426`, `:617`, `registry.py:69` (def). A-macro section 3 trace, steps 1 to 9. |
| X2 | Leg B sized contradiction C2 (developing versus session value area) on the prose claim that the developing VA is disabled in production, so "the prose's preferred instrument is the one that usually is not there". | **That cost note is stale.** A-specialists S1: `developing_va_enabled: true` in all three templates since F8a on 2026-08-21 (`gc-default.yaml:66`, `es-draft.yaml:83`, `nq-draft.yaml:83`; `adapters.py:696-704` records the date). So the developing VA **is** rendered on every prompt, the prose's preferred instrument is live, and C2 is a doctrinal conflict on every read rather than a fallback case. It gets more weight, not less. | S1 in `leg-a-specialists.md`; C2 in `leg-b-ledger-gaps.md`. |
| X3 | Is the signal LLM path live today? A-trader could not settle it (needs container env). | **Recorded as `AI_MECH_CANDIDATE_ENABLED=true` on the product containers two days ago**, `tasks/brief-directive-diagnosis-2026-09-04.md:482`, alongside `AI_BRIEF_MODE=mech`. With the flag on, `build_signal_prompt` runs only when the mech candidate does not produce (`orchestrator.py:1380-1396`). So `trader_expert.md` and the `options_flow.md` slice are a **fallback surface** today, not the main one. Not re-measured today; the Docker daemon is down (section 6). | A-macro trace step 7; the 09-04 diagnosis file. |
| X4 | Leg B's G1 (feed age) proposes a sentence naming a feed-age field. Does one render? | **No.** A-trader's rendered-section table (its section 1) carries no feed-age field, and `grep -rn "feed_age\|feed\.age\|bridge_age\|feed_late" src/booksmart/ai/` returns nothing. G1 is a **code item first** (render `bridge.feed_age_seconds` or a derived flag into the prompt, or gate emission on it in mech) and a prose item second. Ranked first among the gaps anyway, because it is the one that voids a read rather than shading it. | Command above, run 2026-09-06. Ledger 8.40. |
| X5 | Leg B's G7 and G8 propose target-placement doctrine (T1 at a real level; extend past T3). A-trader #1 shows the LLM no longer writes stops or targets. | **G7 and G8 are mech-geometry items, not prose.** `orchestrator.py:3641`: `_apply_mechanical_geometry` is the sole writer; `geometry.py:49` `TARGET_R_MULTIPLES = (1.0, 2.0, 3.0)`. A sentence telling the model where to put T1 changes nothing the runtime emits. The prose half that survives is only whether the model may **decline** a trigger whose nearest level is closer than the stop, and that is part of item C1 below. Routed to the signal-geometry work, not to this change list. | `leg-a-trader.md` claim 1; ledger 8.44, 8.45. |
| X6 | VALUE_REJECT live state. Both A legs could not read the container; a session memory says ON in all three. | **Unverified today.** Code default is False (`config.py:297`). It changes only the priority of the VALUE_REJECT items (2.19 and 3.5), not their correctness. Re-run `docker inspect booksmart-booksmart-1 --format '{{range .Config.Env}}{{println .}}{{end}}' \| Select-String AI_VALUE_REJECT_ENABLED` when the daemon is back. | A-macro row 36; A-trader claim 29. |
| X7 | The 5-minute follow-through and the ES threshold were found by A-macro and A-trader independently, with the same template evidence. | Merged into one item each (2.10 and 2.11). Two blind legs agreeing on the number and the D-number is the strongest evidence in this report. | A-macro rows 3 to 6 and F1/F2; A-trader claims 4 and 5. |

---

## 2. Stale claims, ranked

Ranked by how wrong the model's read would be if it believed the sentence. "Surface" says which LLM
call reads it: **brief** (`market_macro.md`, gated by `AI_BRIEF_MODE`), **signal**
(`trader_expert.md` and the `options_flow.md` slice, fallback while the mech candidate is on),
**specialists** (`skills/specialists/*.md`, gated by `AI_SPECIALIST_ENABLED=false`), or **code**
(a string in `prompt_builder.py`).

| # | surface | `file:line` | the claim | what is true | how wrong the read is | source |
|---|---|---|---|---|---|---|
| 2.1 | signal | `trader_expert.md:517-545` (GATE 6), `:951-956` (Output Format), `:191`, `:207`, `:224`, `:374`, `:384`, `:392` (LOW tier); all forks | The model authors `Stop Loss:` and `T1..T3`, must refuse (`NO SIGNAL`) when no target level exists in the direction, and a LOW signal needs a tight stop of at most 5 ticks | `orchestrator.py:3641`: stop and targets are no longer read from the response; `_apply_mechanical_geometry` is the sole writer (call sites `:1477`, `:1632`, `:3577`, `:3620`; parser sets `stop_loss: None` at `:3497`, `:3591`). Targets are `1R/2R/3R` (`geometry.py:49`). The LOW cap is preferred, not enforced (`geometry.py:9-11`, D447; `:3795-3803` records `stop_cap_exceeded` without declining) | A dead contract suppresses live signals: the model refuses to emit on geometry the runtime would have supplied, and writes an R-ladder the runtime discards. Whether to rewrite it hinges on what the LLM is brought back to author (section 5) | A-trader 1 |
| 2.2 | specialists | `volume_profile.md:71-82` | "The developing window is DISABLED by default ... no environment override is set in prod" | `developing_va_enabled: true` in all three templates since F8a, 2026-08-21 (`gc-default.yaml:66`, `es-draft.yaml:83`, `nq-draft.yaml:83`); dataclass default True (`volume_profile/config.py:46`) | The VP specialist is told its live developing-VA fields are dead, so it DEFERs on the data it is holding and reads a real value migration as an artefact. Inverts the specialist's verdict | A-spec S1 |
| 2.3 | brief | `market_macro.md:219` (`es:219`, `nq:224`) and `:276` (forks `:281`) | `PULLING@` "does NOT read `marker_state`" and fires on any pulling marker; "No token selects a single state" | `bias_tracker.py:685` skips any PULLING marker whose `marker_state` is not `PULL_UNFILLED` (`_PULL_MEANS_CANCELLED`, `:657`); `c90ecfd6`. `STACKING@` is deliberately not narrowed (`:672-674`) | The Contract-2 grammar talks the model out of the one directional invalidation token that is now precise, steering it to `ABSORPTION_BROKEN@` or to dropping the invalidation. Inverted guidance on the definition the model builds triggers from | A-macro 1, 2 |
| 2.4 | specialists | `liquidity.md:222`, `:227-228` | HELD is final displacement at most 3 ticks, peak at most 5; BROKEN is mid displaced more than 5 | `hold_band_ticks` GC 6 / ES 2 / NQ 13; `break_band_ticks` GC 40 / ES 18 / NQ 95 (templates); defaults 40 / 6 (`absorption/config.py:24-25`) | Wrong on every product. On NQ the prose calls BROKEN at 5 ticks where the code calls it at 95, so the specialist reports a break on almost every event the code scores HELD | A-spec S2 |
| 2.5 | signal | `trader_expert.md:290`, all forks | "The code ... forces the defer at `buckets_completed < 20`, do not substitute a lower number" | `svi/tracker.py:528` returns WARMING_UP below `directional_min_buckets`, which is 5 in all three templates; 20 gates only CHOPPY/TRENDING eligibility (`:531`); `<svi>` renders at 5 (`prompt_builder.py:1127`). The same file says 5 at `:81` | Flow is suppressed for 15 buckets it may vote in, over an hour of every GC session, and the file contradicts itself | A-trader 2 |
| 2.6 | signal | `trader_expert.md:501-502`, `:993`, `:1014`, all forks | GATE 4b keys on `LEVEL_REMOVED` | The token appears nowhere in `prompt_builder.py`. Level removal renders inside `<heatmap>` as a `removed:` line, `price R\|S swept\|pulled age` (`:1441-1452`) | The model looks for a token that is not in its context and fires `WAIT_SWEEP_EMPTY` on a sweep the `removed:` line confirms; GATE 4b is a one-way suppressor. The swept-versus-pulled distinction it needs is rendered and never explained | A-trader 7 |
| 2.7 | signal | `trader_expert.md:833`, all forks | A sweep is large "relative to the displayed inside-quote size from the latest `<bbo>` snapshot" | No `<bbo>` section exists (`grep -n bbo prompt_builder.py` → nothing); it is the only tag named in the prose with no producer | The sweep definition rests on data never shown; the model invents an inside-quote size or abandons the read | A-trader 8 |
| 2.8 | specialists | `options.md:26-28` | The finer GEX ladder "is computed and persisted but is NOT rendered to your prompt" | Both halves inverted: `gex_ladder` is a key of the `options` snapshot (`engine.py:543`, `:586`) and `options` is in `OWN_PAYLOAD_KEYS` (`registry.py:281`), repr'd whole; `engine.py:1121` says it is "persisted nowhere" | The specialist ignores the finest strike-level structure it is shown, and reasons about historical continuity that does not exist | A-spec S3 |
| 2.9 | code | `prompt_builder.py:551` (the brief Task line) | Contract 1 is "regime, bias, conviction, primary_p, dimensions_aligned, invalidation, alternatives" | The block at `market_macro.md:232-244` has eight fields; `squeeze_watch` is the eighth (`:239`), and the self-audit at `:368` says an omitted one "parses as NONE downstream and silently disarms the anticipatory watch" (`bias_tracker.py:67`, 180-minute TTL) | The last thing the model reads lists seven of eight fields; an armed archetype-D watch is dropped on the next refresh. A prompt-builder defect | A-macro 9 |
| 2.10 | brief + signal | nine sites: `gc/market_macro.md:851`, `es:856`, `nq:856`; `gc/trader_expert.md:837`, `es:841`, `nq:841`; `gc/options_flow.md:133`, `es:139`, `nq:140` | 5-minute follow-through "default 500" (GC), "4000" (ES), "1500" (NQ) | `followthrough_5m_threshold` 250 / 1500 / 550 (`gc-default.yaml:45`, `es-draft.yaml:48`, `nq-draft.yaml:48`), each template comment naming the old value as "unreachable"; D130, D475. The 1-minute numbers are right everywhere | 2.0x on GC and 2.7x on both index products, in every fork. The model treats a fired 5m follow-through as twice the evidence it is and reads an unfired one as a stronger absence | A-macro 4-6, F1; A-trader 5 |
| 2.11 | brief + signal | `es/market_macro.md:851`, `es/trader_expert.md:826`, `es/options_flow.md:136` | ES large-trade threshold "100 contracts" | `es-draft.yaml:45` `threshold_contracts: 25` (D162, #143). GC 20 and NQ 15 are correct in their forks | 4x, and contradicted inside the same prompt by `<large_trades threshold="25">` (`prompt_builder.py:1313-1318`). The model dismisses 25 to 99 lot alerts as noise | A-macro 3, F2; A-trader 4 |
| 2.12 | signal | `es/trader_expert.md:789` | "A block is a single resting level at/above the block size (default 2000)" | `construction.py:96` ES `block_min_size: 300` (D455) | 6.7x. The model concludes ES never has a block, so tier-A targets are unreachable by reasoning while the runtime flags them | A-trader 3 |
| 2.13 | brief | `gc/market_macro.md:856`; `es:866`; `nq:861` | "Primary killzones: LON2 (05:40 to 06:30 UTC) and NY2 (11:40 to 12:30 UTC)"; ES/NQ name NY1 / NY_CLOSE | `killzones/scheduler.py:1-7`: the slot machinery has been removed; what survives is `get_current_session()` (`:130-141`), SYDNEY / ASIA / LONDON / NEW_YORK. `<frame>` renders `session_now` from that set | The named slots exist nowhere the model can see, and fall in other buckets (05:40 UTC is ASIA, 11:40 UTC is LONDON), so "we are in LON2" cannot be reconciled with `session_now: ASIA` | A-macro 7, F4 |
| 2.14 | specialists | `liquidity.md:335` | "You are NOT given `baseline_age_seconds`" | `heatmap.py:683-686` emits it in every `absorption_at_levels` row; `_own_payload` filters nothing (`runtime.py:620-633`) | The specialist is told not to use a number it holds and falls back to the coarse `UNKNOWN` proxy | A-spec S4 |
| 2.15 | specialists | `liquidity.md:330-331` | "you receive `defender_type` ... but NOT the raw `volume_per_order`" | `heatmap.py:692` emits it, computed at `:655-661` beside `defender_type` | Same shape as 2.14 and worse: `:327-329` builds an argument on the ratio being hidden | A-spec S5 |
| 2.16 | specialists | `liquidity.md:116-117`, `:386` | a `pulled` flag on `heatmap_removed_levels` | `heatmap.py:452-466` emits `price`, `role`, `swept`, `age_s`. "pulled" is a brief-renderer label (`prompt_builder.py:1447`) | A literal-minded model reports the field as unavailable; `swept=False` is the pulled case | A-spec S6 |
| 2.17 | specialists | `liquidity.md:177` | key a confidence discount off `is_thin` / a THIN regime | `is_thin` is produced only in `_freshness_meta` (`context_engine.py:641`) and not promoted to the specialist (`runtime.py:719-737`); no producer emits a THIN regime (`dynamics.py:5`) | The discount silently never applies | A-spec S12 |
| 2.18 | specialists | `svi.md:96`, `:147`; `large_trades.md:122`, `:105-106`, `:22`; `liquidity.md:232` | GC constants written as universal in shared files: `neutral_threshold` 0.05; "the 20-lot threshold is ABSOLUTE"; 50-contract window floor; "0.20 of price"; `sweep_min_volume=100` | Per template: `neutral_threshold` 0.050 / 0.031 / 0.036 (D378); `threshold_contracts` 20 / 25 / 15 (D162); `min_window_volume` 50 / 400 / 150; price tolerance 0.20 / 0.50 / 1.00; `sweep_min_volume` 100 / 750 / 250 | Wrong on ES and NQ by 1.4x to 8x per constant. Only three numbers in the specialist corpus are tokenised (`{{svi_bucket}}`, `{{svi_gate}}`, `{{aal_trigger}}`); these five are the rest | A-spec S7-S11 |
| 2.19 | signal | `trader_expert.md:905-935`, all forks | The Invalidation Vocabulary teaches `S1_REVERSAL`, `S3_TRAP`, `S2_BREAK` from `_LEVEL_REACTION_SCENARIOS` and stops | `bias_tracker.py:71-74` also maps `VALUE_REJECT` → `VALUE_REJECT_CONFIRMED`, role-matched (`:87`), dispatched at `:524-525`; token form `[VALUE_REJECT:ABOVE@{price}]` | The one level-reaction trigger the record flags as newly ON is the one the model is never taught to write. Priority depends on X6 | A-trader 14 |
| 2.20 | brief | `{es,nq}/market_macro.md:791` | Options chain "stale beyond the 30-min pipeline horizon" | `options_engine.fetch_interval_min: 10` in both index templates (`:120`); GC's 30 is right (`gc:786`) | A 12-minute-old index chain is inside the taught horizon and outside the real one, so it is voted rather than flagged | A-macro 10, F3 |
| 2.21 | signal | `gc/trader_expert.md:542` | "may claim T1 even when nearer than $10 (it cleared the >=30-tick floor)" | `construction.py:77` GC `min_t1_ticks: 30` at $0.10 is **$3.00**; the ES and NQ forks recomputed theirs correctly | 3.3x on the near band, GC only; a leftover from `min_t1_ticks: 100` | A-trader 6 |
| 2.22 | signal | `trader_expert.md:380`, all forks | A structural level qualifies on "an iceberg location" | The same file says `iceberg_flag` was removed at `:292` and `:788`; the suite is deleted, descendant `indicators/liquidity/refill.py` (D358), which is log-first and reaches no payload | Self-contradiction inside one file; a level can qualify on evidence the file says twice does not exist | A-trader 10; A-spec §4 |
| 2.23 | brief | `market_macro.md:36`, all forks | Dimension 2 is "heatmap + liquidity_markers + liquidity_targets + absorption + absorption_sweeps + absorption_at_levels" | `dimension_ledger.py:20-27` row 2 is heatmap + liquidity_markers + liquidity_targets + absorption_at_levels. `<absorption>` and `<absorption_sweeps>` render `dimension="absorption"`, a value in no ledger row; `<cob_blocks>` and `<level_reaction>` are in neither list | Latent fifth-dimension miscount; blocked today only by the `<dimensions note>` at `prompt_builder.py:944-946` | A-macro 11, F5 |
| 2.24 | brief | `market_macro.md:604` | "Cross-reference killzone CVD from `<delta>`" | The rendered label is `Session CVD` (`prompt_builder.py:1110`); `killzone_cvd` is a wire field for the frontend, not in any prompt. `<delta>` now renders a second, day-anchored `Day CVD` line (`:1102-1108`) | The model looks for a label that is not there, and is never told which of the two rendered totals the doctrine means | A-macro 8; A-spec S14 |
| 2.25 | specialists | `cumulative_delta.md:4` | the CVD shown is "a killzone running total" | The payload carries `session_cvd` (killzone-reset) **and** `full_session_cvd` (day-anchored), `tracker.py:473-481` | The specialist reads the day total as the killzone total about half the time, a silent magnitude error on its most-cited number | A-spec S14 |
| 2.26 | signal | `trader_expert.md:926`, all forks | Invalidation row "Near-BBO imbalance inverts" | No book-imbalance field renders; the only `imbalance` fields are SVI bucket statistics (`prompt_builder.py:1148`, `:1154`) | Teaches a nonexistent instrument; damage bounded by the pairing rule in the same row | A-trader 9 |
| 2.27 | specialists | `liquidity.md:438-441` | Five `heatmap_dynamics` keys "are ABSENT instead" | `dynamics.get_summary` returns all seven unconditionally; the five arrive as `None` (`dynamics.py:851-869`) | Absent and `None` are different signals to a model reading a repr; the newest prose in the corpus (`2006322e`, 09-04) teaches a distinction the renderer cannot express | A-spec S13 |
| 2.28 | specialists | `large_trades.md:53` and the vote rule | a follow-through vote is earned once follow-through has fired | `active_followthrough_windows` is in the payload with a `fired` flag on each unfired window (`tracker.py:303-319`) | The specialist can vote on a follow-through that has not happened | A-spec S15 |
| 2.29 | specialists | `options.md:108-110` | five expiry buckets, described as views | Each of the five overlapping views carries its own full snapshot and hedging dict (`engine.py:995-1051`, `:1238`); `all` is the top-level pass | About six copies of the gamma picture in one payload; summing across buckets double-counts | A-spec S16 |
| 2.30 | signal | `trader_expert.md:910-911`, all forks | "current price is reconstructed from the nearest heatmap key level" | `bias_tracker.py:404-428`: last traded price first, last large-trade price second, reconstruction third | Minor; the tolerance is normally measured against a traded price, which is tighter | A-trader 13 |
| 2.31 | brief | `gc/market_macro.md:791` (forks `:796`) | Blind spot "Heatmap regime UNKNOWN / THIN" | Regimes are RANGE / UPTREND / DOWNTREND / TRANSITIONAL / BREAKOUT_IMMINENT plus UNKNOWN; thinness is the separate `is_thin` attribute (`prompt_builder.py:1459`) | The model looks for `regime="THIN"` and misses `is_thin="True"` two attributes away | A-macro 12 |
| 2.32 | code | `prompt_builder.py:2398` (`_default_trader_system`) | "... institutional flow, iceberg detection) to determine" | The suite is deleted (D358). Reachability is low (`_load_skill` raises rather than falling back, `:361`), but it is a live string | One word in a fallback prompt | A-trader 11 |
| 2.33 | code | `prompt_builder.py:920`, `:881` (previous-session recap) | `$` hardcoded on every key level; `OFF_HOURS` still mapped | ES and NQ print `$7550.00` for an index point level; the four-session model no longer emits `OFF_HOURS` | Cosmetic on the index forks; dead branch | A-macro §1 row 3 |
| 2.34 | signal | `es/options_flow.md:74-75`, `nq` same table | en dash in the premium ladder where GC uses a hyphen | `.vale.ini` `BookSmart.EnDash`; `skills/` is ungoverned by Vale | Meaning-free, but the three forks stop being diffable by eye | A-trader §3 |

**Fork drift worth naming once.** Every stale claim above is byte-identical across GC, ES and NQ
except 2.11, 2.12, 2.20 and 2.21, so a fix to one is a fix to three. The two shapes the spec asked
for both occurred: a template moved and no fork followed (2.10, nine sites), and a fork fixed in two
places and missed in one (2.11, ES only). The positive control is `market_macro.md:37`, where the NQ
fork correctly teaches its own RTH-only options gate that GC and ES must not have: the fork
mechanism works when someone uses it (A-macro F6).

---

## 3. Gaps, ranked

What the model is shown, or what the ledger measured, that no skill file teaches. Ranked by how
much it would change a read. Leg B's proposed sentences are in `leg-b-ledger-gaps.md` section 2 and
are not repeated; the row says where they go and what changed in adjudication.

| # | gap | what is missing | where it would go | ledger / evidence | adjudication note |
|---|---|---|---|---|---|
| 3.1 | Feed age | The prompt has no notion of feed age; `trader_expert.md:291` tells the model the code owns freshness and has applied it, while `feed.last_tick_age_seconds` read 0.1 to 0.5 s during a 3,451 s bridge lag | Code first (X4): render or gate on `bridge.feed_age_seconds`; then G1's sentence in `trader_expert.md:286-295` and `market_macro.md:99-103` | 8.40 | The one gap that voids a read rather than shading it. Ten of 45 signals went out inside such windows |
| 3.2 | Absorption base rate | Four in five flow-absorption events resolve to nothing in five minutes; no sweep or absorption class shows forward edge; the model only sees events that fired. The prose calls the axis "decisive for this one vote" (`market_macro.md:100`) and "the most valuable" (`trader_expert.md:740`) | `liquidity.md` near `:240`; `trader_expert.md` near `:740` | 8.4, 8.16, 8.19, 8.30 | G2 as drafted |
| 3.3 | Probabilities stated too high | The ladder orders outcomes correctly and states them about 15 points high; the stand-aside constant errs the other way on the index products | `market_macro.md:336-350` | 8.36, 8.37, bounded by 8.39 | G3 as drafted. Matters only if the LLM authors `primary_p` again (section 5) |
| 3.4 | The options freshness caveat never reaches the signal prompt | `_extract_uoa_interpretation` (`prompt_builder.py:2338-2385`) slices `options_flow.md` to three anchors; `## Absence & freshness caveat` (`:185-196`), with the Black-76 recompute, the 30-minute GEX staleness, "do not infer a pin from absent data" and NQ's RTH-frozen-map warning, is outside all three | Code: add the anchor; or prose: move the caveat under a captured heading | A-trader §1 | The most safety-relevant text in the file, and the signal model never sees it |
| 3.5 | `<level_reaction>` and the VALUE_REJECT token | `<level_reaction>` (`prompt_builder.py:1953-1956`) is the only place a `VALUE_REJECT_CONFIRMED` terminal is observable and `market_macro.md` never names the section; the token is absent from the signal Invalidation Vocabulary (2.19) | `market_macro.md` near `:274`; `trader_expert.md:905-935` | `bias_tracker.py:71-74`, `:87` | Priority depends on X6 |
| 3.6 | Two CVD totals | `Session CVD` and `Day CVD` render adjacent with different anchors (`:1102-1110`); no skill says which the doctrine means | `market_macro.md` near `:604`; `cumulative_delta.md:4` | 8.2 (taught) plus 2.24, 2.25 | Closing 2.24 and 2.25 closes this |
| 3.7 | Vol regime line | `<delta>` renders a "Vol regime (range axis)" line with inline doctrine (`:1091-1097`); framework 1b (`market_macro.md:617-647`) teaches only the price-regime axis | `market_macro.md` framework 1b | A-macro §2 | A third orthogonal axis with no place in the CRB mapping |
| 3.8 | `<fusion>` and the per-side counts | `long_dimensions_aligned`, `short_dimensions_aligned`, `dominant_side` (`fusion.py:415-477`) are taught only by code (`prompt_builder.py:400-406`, `:983-987`), and by no skill file | `trader_expert.md`, the Conviction table | A-trader 12 | Panel-only, so inert while specialists are off. Recommendation: leave code-taught, add one line naming the tag |
| 3.9 | Hour of day | Travel probability swings 0 to 100% between adjacent clock hours; the action window at `market_macro.md:304` ignores it | `market_macro.md` near `:304` | 8.21 | G4 as drafted |
| 3.10 | Reclaim is a coin flip | `STOP_RUN_RECLAIM` 5 promoted / 5 invalidated / 7 expired; the prose uses reclaim only as an arming precondition | `trader_expert.md` near `:652` | 8.29 | G5 as drafted |
| 3.11 | Quotes versus trades | About 9,000 quotes/s against 4 trades/s; off-RTH quotes stay dense while trades stop; `options_flow.md` never says which activity it means | `options_flow.md` near `:185-195`; `options.md:88-99` | 8.28 and the unnumbered entry | G6 as drafted. Note the target paragraph is the one 3.4 says the signal model never sees |
| 3.12 | Delta has no scale | Agreement with price starts at about 1.5x the product's median 30-minute delta (GC 128 / ES 278 / NQ 180) and saturates; ES needs 5x | `cumulative_delta.md:41-51`, via a new per-product `{{token}}` | 8.12, 8.14, 8.27 | G9 as drafted; needs a token, not a literal |
| 3.13 | Bias is not directional | The bias ledger's conviction score tracked volatility, not direction (gold 85.7% with and against; NQ inverts); `<bias_status>` is authoritative at `trader_expert.md:7`, `:1044` | `trader_expert.md:306-313` | 8.31 | G10 as drafted |
| 3.14 | The sweep label per product | ES sweeps are 19% one-sided (median delta ratio 0.10) against gold's 91% / 0.88 | `trader_expert.md:838-844`, per product | 8.15, 8.22 | G12 as drafted |
| 3.15 | REJECTED outranks HELD | The verdict vocabulary lives only in `liquidity.md`; the brief and signal prose have no word for the stronger case | `trader_expert.md:801-803` | 8.3 | G13 as drafted |
| 3.16 | Seven SVI fields | `instant_regime`, `snr`, `regime_age_seconds`, `persistence_lag_k`, `imbalance_dispersion`, `signed_pressure_ema`, `window_fill_pct` render with inline notes (`:1135-1158`) and are taught nowhere in the macro skill | `market_macro.md` SVI paragraph | A-macro §2 | Same set in the specialist payload (A-spec §2.1) |
| 3.17 | `<cob_blocks>`; `displacement_ticks` and `refill_ratio` | Rendered (`:1526-1529`; `:1173`), named by the `<absorption>` note as what "quantifies the conviction", and mentioned by no macro prose. `refill` is the surviving descendant of the iceberg suite (D358) | `market_macro.md` dimension-2 paragraph | A-macro §2 | Pairs with 2.23 |
| 3.18 | Calibration clauses | 8.6 "near" is about 30 minutes; 8.25 WARMING_UP on an index overnight is a half-day condition; 8.27 per-product conviction scale; 8.43 a repeated thesis is stronger, not staler | `liquidity.md:136-142`; `svi.md:28-39`, `:100-105`; `trader_expert.md:845-849` | 8.6, 8.25, 8.27, 8.43 | G14 as drafted |
| 3.19 | Specialist payload keys with no prose | `price_buckets` (the whole histogram), `prior_day`, `naked_prior_pocs`, `poc_delta`, `composition_buy_pct`, `firmness`, `trade_count`, `returns_pct`, the returns-only 12h/24h rows, `top_5_gex`, `total_gex_oi`, and the rest of A-spec §2 | the six specialist files | A-spec §2 | Volume matters here too: `_own_payload` reprs whole dicts, so the prompt cost is unmeasured (A-spec §5.3) |
| 3.20 | Vanna and charm | 8.10's surviving leg: dealer-flow enrichment exists only on the CBOE path, so GC never sees it; `grep -in "vanna\|charm" skills/` matches nothing on GC | `gc/options_flow.md` | 8.10 | The ES/NQ forks carry `net_charm`/`net_vanna` at `es:18-19` |
| 3.21 | House first-leg rate | 157 resolved pairs reach a target first 44.6% of the time | held | 8.35E | Leg B's own recommendation: the three record defects in 8.35E make it not yet a number for a prompt. Hold |

---

## 4. Contradictions between the ledger and the prose

| # | ledger | prose | adjudication |
|---|---|---|---|
| 4.1 | 8.9: the options regime call is the sign of one number; a mean-reversion regime fades continuation conviction and a momentum regime gets **no mirror** that adds conviction back | Five sites per fork amplify on MOMENTUM: `market_macro.md:101`, `:841`; `options_flow.md:9`, `:99`, `:200` | The largest doctrinal disagreement found, and widest on GC, whose `{{opt_root_note}}` already carries a reliability discount (`prompt_builder.py:175`) that the amplify rule then spends. Operator decision: drop the amplify half or revisit the ledger's asymmetry. My recommendation is to drop the amplify half, because the ledger entry is a ruling on a measurement and the prose sentence is a prior |
| 4.2 | 8.7: once a session is mature, the session-anchored profile matters more than the rolling 120-minute developing window | `trader_expert.md:120` and `volume_profile.md:62-69` say read bias off the DEVELOPING VA, never the session VA, which is "CONTEXT only" | Live on every prompt, per X2. Not reconcilable as written. Operator decision; my recommendation is the split 8.7 implies: the developing VA reads **migration**, the mature session VA reads **location**, and neither votes (8.8) |
| 4.3 | 8.10's premise: "the GC chain carries monthly expiries only" | `market_macro.md:37`, `:859`; `trader_expert.md:1034`; `options_flow.md:78`, `:187`: "OG monthlies + weeklies", and 8.28 measures 11 roots | Reverse direction: the prose is right and the ledger entry is stale. 8.10's conclusion survives on its vanna/charm leg (3.20). Proposed: a dated correction line under 8.10 pointing at 8.28 |

---

## 5. Proposed change list

Grouped by who can take the decision. Every prose item needs the byte-identity re-pin
(`tests/ai/test_wp4_prompt_byte_identity.py`; procedure `docs/prompt-hash-provenance.md`), and
`skills/` is a live bind mount read once and cached, so each edit goes live at the next process
start on each product.

### 5.0 The decision that orders everything else: what is "back online"

Three LLM surfaces, three gates, and the answer differs per surface.

| surface | gate today | prose it reads | what 8.46 / D515 says |
|---|---|---|---|
| hourly brief | `AI_BRIEF_MODE=mech` (measured 2026-09-06 before the daemon went down) | `market_macro.md` | The reference LLM's **directive** had no directional edge over mech (held-out skill mech -0.050, brain -0.119). Bringing the LLM back for the **narrative** is not contradicted; bringing it back to author `bias` / `primary_p` / `alternatives` is |
| signal | `AI_MECH_CANDIDATE_ENABLED=true` (recorded 2026-09-04, X3) | `trader_expert.md` and the `options_flow.md` slice | Fallback surface while the flag is on. Item 2.1 is only worth rewriting if this surface is meant to run |
| specialists | `AI_SPECIALIST_ENABLED=false` | `skills/specialists/*.md` | Not measured by 8.46. Ten of the 34 stale claims are here and three of them (2.2, 2.4, 2.8) flip a specialist's verdict |

If the answer is "narrative only, mech keeps the directive", the change list below shrinks: 2.1
becomes a rewrite of the signal prose to describe what the LLM owns (direction, trigger,
invalidation, a veto), 3.3 is moot, and the macro items that describe Contract-1 authoring
(`market_macro.md:232-244`) need their own decision. If the answer includes the directive, D515 is
the objection and it should be answered before the prose is touched.

### 5.1 Code-side, mine to apply on your word

Each changes rendered prompt text, so each is a pinned-hash change with a provenance row. None
changes doctrine.

| # | file | change | grounding |
|---|---|---|---|
| A1 | `prompt_builder.py:551` | add `squeeze_watch` to the Contract-1 field list in the Task line | 2.9; `market_macro.md:239`, `:368` |
| A2 | `prompt_builder.py:2338-2385` | add `## Absence & freshness caveat` as a fourth anchor in `_extract_uoa_interpretation`, so the caveat reaches the signal prompt | 3.4; NQ `rth_only=True`; `PIPELINE_INTERVAL_SEC` |
| A3 | `prompt_builder.py:284-296` and the shared specialist files | tokenise the six GC literals: `{{svi_neutral}}`, `{{lt_threshold}}`, `{{lt_window_floor}}`, `{{lt_price_tol}}`, `{{sweep_min_volume}}`, `{{hold_band}}` / `{{break_band}}`, read off the resolved template the way `{{aal_trigger}}` already is | 2.4, 2.18; 8.27 |
| A4 | `prompt_builder.py:2398` | drop "iceberg detection" from `_default_trader_system` | 2.32; D358 |
| A5 | `prompt_builder.py:920`, `:881` | format the recap's key levels with the product's price formatter; remove the `OFF_HOURS` mapping | 2.33 |
| A6 | context and mech path | render a feed-age field into the prompt, or gate emission on it | 3.1; 8.40. Larger than the rest; its own task |

### 5.2 Prose numerics, one word each

A value the template already holds, transcribed wrong. No doctrinal judgement, but it is prose.

| # | file | change | grounding |
|---|---|---|---|
| B1 | the nine sites in 2.10 | 5m follow-through 500 / 4000 / 1500 → **250 / 1500 / 550** | D130, D475 |
| B2 | `es/market_macro.md:851`, `es/trader_expert.md:826`, `es/options_flow.md:136` | 100 → **25** | D162, #143 |
| B3 | `es/trader_expert.md:789` | block size 2000 → **300** | D455 |
| B4 | `gc/trader_expert.md:542` | "$10" → **"$3.00"** | `construction.py:77` |
| B5 | `{es,nq}/market_macro.md:791` | 30-min → **10-min** horizon | templates `:120` |
| B6 | `trader_expert.md:290`, all forks | `< 20` → **`< 5`** (`directional_min_buckets`), matching `:81` | `svi/tracker.py:528` |
| B7 | `trader_expert.md:501-502`, `:993`, `:1014`, all forks | `LEVEL_REMOVED` → the `removed:` line in `<heatmap>`, with `swept` / `pulled` explained | `prompt_builder.py:1441-1452` |
| B8 | `trader_expert.md:926`, all forks | delete the Near-BBO imbalance row | 2.26 |
| B9 | `trader_expert.md:380`, all forks | delete "or an iceberg location" | 2.22; D358 |
| B10 | `trader_expert.md:910-911`, all forks | describe the three-tier price chain, last traded price first | `bias_tracker.py:404-428` |
| B11 | `gc/market_macro.md:604` | "killzone CVD" → "Session CVD", and name `Day CVD` as the day-anchored line | 2.24 |
| B12 | `gc/market_macro.md:791` (forks `:796`) | "THIN" → the `is_thin="True"` attribute | 2.31 |
| B13 | `market_macro.md:36`, all forks | dimension-2 membership → the `dimension_ledger.py:20-27` list, naming `cob_blocks` and `level_reaction` as rendered book-liquidity sections | 2.23 |
| B14 | `volume_profile.md:71-82` | rewrite the PROD REALITY block: developing VA **on** in all three templates since 2026-08-21 | 2.2; F8a |
| B15 | `options.md:26-28` | `gex_ladder` **is** in the payload and is **not** persisted | 2.8 |
| B16 | `liquidity.md:116-117`, `:177`, `:330-331`, `:335`, `:386`, `:438-441` | regenerate the "what you are and are not given" sentences from `OWN_PAYLOAD_KEYS` and the producers, rather than editing six sentences | 2.14 to 2.17, 2.27 |
| B17 | `cumulative_delta.md:4` | name both totals and which one the doctrine means | 2.25 |
| B18 | `large_trades.md:53` | `active_followthrough_windows` are pending; vote only on `recent_followthroughs` | 2.28 |
| B19 | `options.md:108-110` | the buckets overlap and `all` is the top-level pass; never sum across them | 2.29 |
| B20 | `es/options_flow.md:74-75`, `nq` same | en dash → hyphen | 2.34 |
| B21 | `trader_expert.md:905-935`, all forks; `market_macro.md` near `:274` | add the `[VALUE_REJECT:ABOVE\|BELOW@{price}]` token and name `<level_reaction>` as where the terminal appears | 2.19, 3.5 |

### 5.3 Doctrine, your decision

| # | item | options | my recommendation |
|---|---|---|---|
| C1 | 2.1, the stop/target contract | (a) rewrite GATE 6, Output Format and the LOW tier to what the LLM owns: direction, trigger, invalidation, and a veto on a trigger whose nearest level is closer than the mechanical stop; (b) leave it, if the signal surface is not coming back | (a) if the signal surface runs at all, because today the dead rule suppresses emissions. Hinges on 5.0 |
| C2 | 2.3, the `PULLING@` grammar | rewrite `:219` and `:276` to the narrowed rule: `PULLING@` matches `PULL_UNFILLED` only, so it **is** the directional defence-stepping-aside invalidation; `STACKING@` is unchanged | apply; the code change (`c90ecfd6`) was deliberate and the prose predates it |
| C3 | 2.13, the killzones | replace LON2 / NY2 / NY1 / NY_CLOSE with the four sessions and their UTC spans, or drop the killzone paragraph | replace; `<frame>` already renders `session_now` from that set |
| C4 | 4.1, options amplify | drop the amplify half at five sites per fork, or revisit 8.9 | drop it |
| C5 | 4.2, developing versus session VA | the migration-versus-location split, or keep "context only" and amend 8.7 | the split |
| C6 | 3.2, 3.3, 3.9 to 3.15, 3.18 | accept, edit or reject each of leg B's drafted sentences | accept 3.2, 3.13, 3.14 and 3.15 as drafted; 3.3 only if the LLM authors probabilities again; the rest as drafted |
| C7 | 3.7, 3.16, 3.17, 3.19 | teach the rendered-but-untaught fields, or strip them from the render | teach the vol-regime line and the two CVD anchors; measure the specialist payload size before deciding the rest |
| C8 | 4.3 | one dated correction line under ledger 8.10 | apply |
| C9 | 3.8 | teach `<fusion>` in prose, or keep it code-taught | keep it code-taught, add one line naming the tag when specialists return |

---

## 6. Outside the task, and it changes what you do next

**Docker Desktop was quit on this host at 12:28 local, actor unknown, and it will not come back on
its own.** Measured from this session 2026-09-06 about 19:13 local: `docker ps` fails on
`npipe:////./pipe/dockerDesktopLinuxEngine`, `com.docker.service` is `Stopped`, and no
`Docker Desktop` or `com.docker.backend` process exists. Leg A-macro hit the same failure
independently earlier in the evening. Peer session `ea`, asked whether it was deliberate, answered
with the discriminator this report needed: `com.docker.backend.exe.log` ends at
`2026-09-06T10:28:23Z` with "shutting down vital services", the root context cancelled and every
pipe closed in order after an analytics flush, and `Docker Desktop.exe.log` ends "backend process
exited" with no `[E]` line and no exit status, where the two prior exits in that log (09-04 with
`exit status 0x40010004`, 08-17 with `exit status 1`) were crashes. So a clean quit at 12:28:23
local, not a crash and not the Kernel-Power 41 event of the day before. Neither peer session ran
anything against Docker after 10:43 local. Docker Desktop's AutoStart setting is False, so it stays
down until someone starts it; the autoheal task is ticking (last run 19:19:43, result 0) but
short-circuits on a weekend and never starts Docker Desktop in any case. No `diskpart`, `dockerd`
or `vmmem` process exists, so nothing is compacting the VHDX. Globex reopens at 00:00 local; Monday
is Labor Day, so the tape will be thin by design either way. Nothing was started from this session
or from `ea`; one session should, on your word.

---

## 7. Not settled

1. `AI_VALUE_REJECT_ENABLED` and `AI_MECH_CANDIDATE_ENABLED` in the running containers today (X3,
   X6). Both need the daemon.
2. Whether the `<level_reaction>` gap has cost a real VALUE_REJECT trigger. Needs a DB query over
   `staging_mech_directives` and `signals` for the token.
3. The prose-only weights (`market_macro.md:70-72`, `:83`; `trader_expert.md:168-181`). No code
   owns them, so nothing is stale against them; whether they are still right is a measurement.
4. The token size of the specialist `hedging_pressure.buckets` repr (2.29). Needs a live snapshot.
5. Two dated production measurements quoted in the prose (`market_macro.md:718-721`,
   `svi.md:96-99`, both "6,639 buckets"). Consistent, self-dating, not re-run.

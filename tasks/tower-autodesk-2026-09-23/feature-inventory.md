# Feature inventory: every computed feature, live and planned

Leg 3 of the Tower two-desk research (`tasks/tower-autodesk-2026-09-23/briefs.md`, "Leg 3" plus the
"Re-dispatch 2" addendum). Base commit `cf56b9b4`; every `file:line` cites that revision. Labels:
**measured** (a command I ran, output in hand), **mechanism** (read in code), **observed** (read in a
document). Uncommitted by instruction.

## STATUS

- **STATUS:** in progress.
- **LAST UPDATED:** 2026-09-23T13:55:40.2036588Z
- **DONE:**
  - Read the brief, the addendum, `from-signal-diagnosis-session.md` and the fork file
    `forks/feature-inventory-planned-and-in-progress.md`.
  - Found that the fork file holds only its section 1 (D581 is live) on disk: its DONE list names
    the plans it read, but the planned-feature table and the "word-usage grep" section it refers to
    as "below" are not in the file. So planned features are NOT covered on disk; this leg covers them
    tersely itself (section 10).
  - The fork's NEXT, done: `tasks/panel-unblind-2026-09-22.md` deliverables sit at `:16-24` and its
    STATUS at `:73-88`; `tasks/candlestick-specialist-plan.md:1631` and `:1636` are test edits (the
    roster test goes from six keys to seven, and `tests/ai/test_specialist_contract.py` `_SAMPLE`
    gains `"candles": ("NEUTRAL", "CORRECTION_AGAINST_BUYERS", "STABLE")`, where `STABLE` is the
    TRAJECTORY slot, not a state).
  - Section 1, the two operator phrases, plus the regime-transition note (FADE is never sent to
    Telegram, `main.py:717-726`).
  - Section 2, order flow, and the "How to read" note above it.
  - Section 3, liquidity and the book, anchors re-checked against the tree.
  - Section 4, volume and value. Correction on the way: the developing value area IS computed and
    on in all three templates; what is unimplemented is the mech vp RULE.
  - Section 5, options.
  - Section 6, levels, structure and geometry.
  - Section 7, time, sessions, calendar and news. Correction on the way, applied to section 1: the
    killzone-slot machinery is removed entirely (`killzones/scheduler.py:1-7`); the three spans
    left only date the historical session highs and lows.
- **NEXT:** (3) pattern/candles (8: the six EP types with leg 4's `pattern_episodes` counts, runner
  subscriptions `episodes/runner.py:315-323`, D581 live, EP edge from leg 2 Part 2, planned candles
  rev 2), composite states/specialists (9). (4) Planned features (10). (5) Cross-cut lists (11 to
  13). (6) Summary, STATUS complete, SubagentHandback.
- **OPEN:** none yet.

## Read this with

- Leg 2, `signals-and-edge.md`: the pipeline as built (mech family and EP family), the gates, the
  outcome tables and every measured edge result. This inventory cites it rather than repeating it.
- `from-signal-diagnosis-session.md`: what has been screened per trigger idea (its section 2).
- `forks/feature-inventory-planned-and-in-progress.md`: D581 (BREAK_ACCEPT filing off) is live.

## 1. The operator's two phrases

### "Strengthening and fading states"

It is the **TRAJECTORY** field of the specialist contract, not a STATE (mechanism):

| What | Evidence | Label |
|---|---|---|
| Every shared specialist prompt ends its output block with `TRAJECTORY: <STRENGTHENING \| FADING \| REVERSED \| STABLE \| CHOPPY>` | `skills/specialists/svi.md:179`, `cumulative_delta.md:113`, `liquidity.md:469`, `volume_profile.md:103`, `large_trades.md:156`, `options.md:157` | mechanism |
| The parser accepts exactly those five words; STATE is a separate per-key enum | `ai/specialists/contract.py:28-30`, `STATE_ENUMS` at `:96-108` | mechanism |
| Stored and served: a `trajectory` column on specialist findings, written per finding, returned by the history API, parsed by the frontend | `core/booksmart_data_models.py:211`, `signals/repository.py:651`, `websocket/history_api.py:720`, `frontend/src/features/intel/specialists/specialistCycle.ts:158` | mechanism |
| **Nothing live produces it.** The LLM specialists are off; every mech finding sets `trajectory=None` ("stays unset because ctx carries no deterministic one") | `ai/mech_dimensions.py:86-94`, `:121` | mechanism |
| So every live KEY EVIDENCE line in the directive digest reads "steady", the default word for a missing trajectory | `ai/mech_directive.py:54-60`, `:162` | mechanism |
| No frontend component reads `.trajectory` past the parser | grep of `frontend/src/features` for `trajectory` | observed (a zero; searched under the code's own name) |

Not confirmed with a count: that post-switch rows in the findings table carry a null `trajectory`.
This leg has no database access; leg 4 can run it. The nearest live things to a strengthening or
fading read are all under other names: the liquidity marker `INTEREST_FADING`
(`indicators/liquidity/dynamics.py:48`, implication NEUTRAL, so it never votes), the book `trend`
(building or thinning) the liquidity prompt reads (`skills/specialists/liquidity.md:72`), SVI's
short-horizon against long-horizon pressure (`signed_pressure_short` and `signed_pressure_long`,
`indicators/svi/tracker.py:590-658`), and the price and volatility ladders per window (section 2).
"Fade" as a setup word (value-area fade, `fade_promoted_break_accept`) means trading against a move
and is unrelated (section 13).

**The one live, deterministic strengthening/fading read is the regime-transition stream**
(mechanism). `signals/regime_transitions.py:76-89` labels each confirmed change of the price-ladder
label ONSET, REVERSAL, ESCALATION (same direction, more intense), FADE (same direction, less intense,
or a trend back to BALANCED) or FLAP_RESOLVE (a drift back to BALANCED), and a volatility-ladder
change VOL_SHIFT, over 15m/30m/1h price windows and 30m/1h vol windows (`:28-39`). It is live (rows
for all three products in `booksmart_data.regime_transitions`, leg 4). What reaches the trader is
uneven: the Telegram send matrix sends ESCALATION only at 30m and 1h and **never sends FADE or
FLAP_RESOLVE** (`main.py:717-726`), so fading is visible only on the frontend ribbon
(`RegimeTransitionsRibbon.tsx`) and in the table; emission scores only aligned ONSET and REVERSAL
(TRANSITION_ALIGN, leg 2 §1.7). It describes the price trend, not a flow reading, so it is an
analogue of TRAJECTORY rather than the thing itself.

### "Our demand and supply approach"

It is the **demand/supply doctrine of 2026-06-11** (observed):

| What | Evidence | Label |
|---|---|---|
| The doctrine: "Price moves when a demand/supply imbalance meets insufficient opposing liquidity." Three questions: where participants enter, with what size, and were the aggressors rewarded (axis R, "the spine") | `docs/Resources for the instruction manual/indicator-weighting-plan.md:50-66` | observed |
| Role classes replace flat votes: **Trigger** (a demand/supply EVENT: absorption HELD, sweep BROKEN, failed sweep, value acceptance/rejection, SVI regime shift), **Validator** (axis R, hard block), **Confirmer** (one-tier haircut, never WAIT), **Map** (levels, walls, POC/VA), **Tiebreaker** (book imbalance). No trigger, no signal | same file `:68-82` | observed |
| Five setup archetypes: A CONTINUATION, B REVERSAL by absorption, C BALANCE fade the edges, D SQUEEZE (and D-gamma), E PROFIT-TAKING rotation | same file `:103-158` | observed |
| Its implementation plan, phases A to H (skills prose, `squeeze_watch`, the `reward_check` line, the `SQUEEZE_SETUP` token, two killzones) | `docs/Resources for the instruction manual/demand-supply-weighting-sprint-plan.md:13-48` | observed |
| Where it lives now in prompts: role classes and "Step 0, name the trigger anchor" in every product's brain prompt; DEMAND & SUPPLY as one of the five lenses in each specialist prompt | `skills/gc/market_macro.md:44-67`, `:91-94` (same lines in `es/`, `nq/`); `skills/gc/trader_expert.md:134`, `:350`; `skills/specialists/liquidity.md:52-55`, `volume_profile.md:35`, `options.md:45` | mechanism |
| Where it lives now in code: axis R (`axis_r_verdict`), `squeeze_watch` (armed by the mech directive), the `SQUEEZE_SETUP` annotation token, the `VALUE_ACCEPT` / `PRICE_CLOSE` invalidation strings | `indicators/delta/reward.py:91-130`; `ai/mech_directive.py:1007-1028`; `signals/trigger.py:50-92`; `_select_invalidation` and `_alt2_activation`, `ai/mech_directive.py:918-1004` | mechanism |
| The two killzones it added (ASIA3, LONCLOSE) are gone, and so is the whole killzone-slot machinery. What remains is a four-session clock and three session-group spans that only date the historical session highs and lows (section 7) | `killzones/scheduler.py:1-7`, `:49-53`, `:130-167` | mechanism |

**The gap that matters for the automated desk:** the doctrine's central rule, a named trigger event
before any signal, is enforced only in LLM prompts, and those are off. The live mech family emits
from the directive's bias and conviction; its `trigger` string is an annotation nothing reads
(`signals-and-edge.md` §1.8). The only live path where every signal names its trigger event is the
EP family (`episode_type`, `signals-and-edge.md` §1.11). The operator's CONTEXT / POSITIONING /
TRIGGER shape is this doctrine's Map, Confirmer and Trigger roles restated.

## How to read sections 2 to 9

Columns follow the brief, except that **coverage** has no column of its own: it is "all 3" unless
the Status cell says otherwise, because each product runs the
whole indicator pipeline in its own container on its own template, and leg 4's per-contract row
counts show GC, ES and NQ rows for every table cited here (mechanism plus observed). **Status**
cites the evidence that it runs. **Consumed by** uses the brief's vocabulary: panel vote, directive
(the live hourly brief is the mech digest, `AI_BRIEF_MODE=mech`, with no LLM), LLM brief (the daily
and weekly brain path only), EP, emission, frontend, Telegram. Every per-feature Telegram broadcast
is suppressed, because the profiles whitelist only briefs, signals, news and monitoring
(`config/profiles/gc.yaml:9-21`, same lines in `es-draft.yaml` and `nq-draft.yaml`) and
`telegram/bot.py:305-334` drops a send with no thread. "Degraded" counts are leg 4's, over 2,573 mech
findings per key from 2026-08-05 to 09-23. Edge figures are cited, not re-run; "T3" is the unit the
cited source uses.

## 2. Order flow

| Feature | Measures | Outputs / states | Anchor | Status (evidence) | Consumed by | Measured edge |
|---|---|---|---|---|---|---|
| SVI | signed buy-minus-sell share per volume bucket, windowed; not VPIN (section 13) | `flow_regime` WARMING_UP, ABSORBING, CHOPPY, TRENDING_LONG/SHORT, DRIFT_LONG/SHORT, NEUTRAL; pressure short/long/EMA, SNR, flip rate, persistence, dispersion, `pressure_price_divergence`; SVIAlert on a confirmed regime change | `indicators/svi/tracker.py:522-588`, `:590-659`; `core/types.py:912-937` | live; `svi_metrics` from 08-20 (leg 4); mech finding degraded 979 (leg 4), 212 of 426 panels (diagnosis §5) | flow-duo vote (`ai/specialists/fusion.py:28`); directive reversal gate (ABSORBING), R3 (ABSORBING or divergence), R6 (CHOPPY), `squeeze_watch` (`ai/mech_directive.py:462-638`, `:807-812`); EP runner (`episodes/runner.py:316`); Flow page SVI panels | DRIFT_LONG -0.22 and DRIFT_SHORT -0.15 against own side (D595); ABSORBING on 1 of 426 panels (diagnosis §2) |
| Cumulative delta, session CVD | signed aggressor volume per window and per session; firmness | per-window delta state, `full_session_cvd`, firmness; mech STATE TRENDING, DIVERGENT, UNREWARDED, BALANCED | `indicators/delta/tracker.py:184-202`, `:356-484`, `:486-545` | live; mech degraded 433 (leg 4); BALANCED on 369 of 426 panels from the prompt-budget filter (diagnosis §3) | flow-duo vote; directive reversal gate and R3 (DIVERGENT); Flow page DeltaModule, DeltaTable, SessionCvdModule; LLM brief (firmness, `full_session_cvd`) | UNREWARDED -0.18 against side (D595); GC BALANCED +0.112, z 1.01 (leg 2 Part 2); no rewarded-delta pass (diagnosis §2) |
| Axis R (reward check) | did aggressors get price for their volume, per window | REWARDED, UNREWARDED, DIVERGENT; None under 50% window fill | `indicators/delta/reward.py:91-130` | live; `window_fill_pct` not persisted (diagnosis §3) | the cumulative_delta state (one DIVERGENT window outranks any number of REWARDED; a tie resolves UNREWARDED, diagnosis §3); Flow page `axisR.ts` | REWARDED is momentum by construction (diagnosis §3); UNREWARDED fade +0.061 (leg 2 Part 2) |
| Price ladder | confirmed price-trend label per window | BALANCED, DRIFT_UP/DOWN, TRENDING_UP/DOWN at 15m, 30m, 1h | `indicators/delta/price_regime.py:21-61`; ladder `indicators/delta/tracker.py:572-595` | live | directive trend (`trend_1h`, else `trend_30m`), reversal gate, R6, R8 escape (`ai/mech_directive.py:473-482`, `:614-656`) and the BALANCE sentence (`:196-204`); regime transitions; Flow page RegimeModule | round two: plain momentum explains almost every discovery pass, 0 holdout passes (D597, DE-76) |
| Vol ladder | confirmed volatility label per window | QUIET, ELEVATED, EXPANDED at 30m, 1h | `indicators/delta/vol_regime.py:30-67` | live | directive regime selection (`vol_30m`, `ai/mech_directive.py:708-721`); VOL_SHIFT; Flow page | none found |
| Regime transitions | streak machine over the two ladders | ONSET, REVERSAL, ESCALATION, FADE, FLAP_RESOLVE; VOL_SHIFT; a conjunction `grade` | `signals/regime_transitions.py:28-39`, `:76-89`; `main.py:709-789`, `:5211-5228`, `:6629-6650` | live: GCZ6 4,726, ESU6 3,112, NQU6 2,880 rows (leg 4), although `config.py:278` defaults the loop off | Signals-thread advisory under the send matrix (ONSET/REVERSAL at grade ALIGNED or WATCH, ESCALATION at 30m/1h, VOL_SHIFT only to EXPANDED, FADE never; `main.py:717-726`, cap 4/h `config.py:281`); `regime_transitions` table; `RegimeTransitionsRibbon.tsx`; emission TRANSITION_ALIGN (leg 2 §1.7) | none found |
| Large trades, follow-through | prints above a size threshold, their meta-order context, and whether price followed | LargeTradeAlert (meta-order volume, prints, duration, concentration); LargeTradeFollowThroughAlert; mech STATE CONTINUATION, ABSORBED, CLIMAX (unreachable), TWO_SIDED, NEUTRAL | `indicators/large_trades/types.py:10`, `:26`; `tracker.py:40`, `:102`, `:145`; mech `ai/mech_dimensions.py:854-941` | live; mech degraded 458 (leg 4) | LARGE-PRINTS vote (`fusion.py:33-37`); directive reversal gate (ABSORBED), R7, `squeeze_watch`; flow-absorption input (`main.py:5230-5235`); tape LARGE_TRADE, LARGE_TRADE_FT; LLM meta-order line (`ai/prompt_builder.py:1296-1305`) | NEUTRAL: range z +4.3 at 15 min and +3.1 at 60 on ES and NQ, no side (D595); TWO_SIDED passed discovery, failed holdout (diagnosis §2) |
| Concentration (meta-order clusterer) | how concentrated same-side prints are, and whether they form one meta-order | `concentration_hhi`, `clip_profile`, `top_burst_share`; the active meta-order | `indicators/concentration/metrics.py:6`, `:20`, `:53`; `clusterer.py:59` | live, as a component only | large-trade alerts (`indicators/large_trades/tracker.py:65`, `:120-132`); LOADING episodes (`episodes/detectors/loading.py:53`, `:176`, `:268`); refill clip profile (`indicators/liquidity/refill.py:43`, `:464`) | not screened on its own |
| Absorption and sweeps (detector) | passive size absorbing aggression at one price; aggression clearing several prices | AbsorptionEvent, outcome HELD or BROKEN; SweepEvent | `indicators/absorption/detector.py:96`; `core/types.py:223`, `:262`; tables `core/models.py:44`, `:79` (schema `public`) | live: `absorption_events`, `sweep_events` rows per contract (leg 4) | sweeps: directive R2 "eaten" (900 s) and R7 (600 s) through `ctx['absorption_sweeps']` (`ai/mech_inputs.py:35-37`, `:110`) and the bias tracker; both: EP runner (`episodes/runner.py:317`, `:319`), tape ABSORPTION and SWEEP, the trigger annotation; the construction recipes carry the names (section 6) | untested as a trigger (diagnosis §2) |
| Flow absorption | heavy one-sided aggression that fails to move price, per timeframe | FlowAbsorptionEvent | `indicators/absorption/flow_absorption.py:64`; `core/types.py:285`; table `core/booksmart_data_models.py:588` | live: GCZ6 448 rows, others per contract (leg 4) | FLOW_ABSORPTION episodes (`episodes/detectors/flow_absorption.py:51`, `runner.py:323`); a frontend history domain that no feature fetches (`frontend/src/types/history.ts:25`) | see FLOW_ABSORPTION, section 8 |

## 3. Liquidity and the book

All of these reach the brief context through `ai/context_engine.py:152-221` (`heatmap_key_levels`,
`heatmap_dynamics`, `heatmap_removed_levels`, `absorption_at_levels`, `heatmap_targets_ranked`,
`level_reaction`). The mech liquidity classifier reads the first, second, fourth and sixth plus
sweeps, and publishes one STATE in precedence order: ABSORPTION_WALL (repeated absorption held a
level), CONTINUATION (a tracked level gave way), BREAKOUT (the book regime reads a break as imminent,
or defence is fading with stacking on the same side), TWO_SIDED (residual, and deliberately
non-degraded); it DEFERs only when no event fired and the regime is UNKNOWN
(`ai/mech_dimensions.py:571-666`). Degraded 562 (leg 4).

| Feature | Measures | Outputs / states | Anchor | Status (evidence) | Consumed by | Measured edge |
|---|---|---|---|---|---|---|
| Book dynamics: markers and regime | how resting size at each price changes (stacking, pulling, defended, absorbed) | markers MAGNET_TARGET, DEFENDED_LEVEL, INTEREST_FADING, PULL_UNFILLED, ABSORPTION, each with an implication; book regime RANGE, UPTREND, DOWNTREND, BREAKOUT_IMMINENT, else UNKNOWN | `indicators/liquidity/dynamics.py:46-50`, `:63`, `:694-718`; `core/types.py:452`; table `core/models.py:156` | live | mech liquidity BREAKOUT and its DEFER (`mech_dimensions.py:635-659`); EP runner (`episodes/runner.py:318`); tape LIQUIDITY_MARKER and chart `liquidity_markers`; trigger annotation STACKING_AT_LEVEL / PULLING_AT_LEVEL (`signals/trigger.py:238-244`); bias-tracker STACKING / PULLING triggers (`signals/bias_tracker.py:518-519`); LLM brief | not screened |
| Key levels (clusterer) | where resting liquidity, profile structure and historical extremes coincide | levels with role, score and `sources`; structure tags prior_poc, prior_vah, prior_val, prior and session high/low, naked_poc, historical hi/lo, hvn; `level_type` confluence when sourced twice; add and remove events | `indicators/liquidity/heatmap.py:468-476`; `clustering.py:220`, `:548-552`, `:740-790` | live | mech liquidity; the finding's level drives directive R2 and invalidation (`mech_directive.py:544-576`, `:769-779`); geometry (`structural_levels`, leg 2 §1.6); EP runner (`runner.py:315`); chart `liquidity_levels`; LLM brief | not screened as a feature |
| Removed levels | key levels that dropped out of the book after a hysteresis | recent removed levels | `heatmap.py:116`, `:320-323`; ctx `context_engine.py:156` | live | LLM brief only | none |
| Historical levels | prior session (ASIA, LON, NY), day, week and month highs and lows, off live and history bars | tags `sghi`/`sglo`, `dhi`/`dlo`, `whi`/`wlo`, `mhi`/`mlo` on clusterer candidates | `indicators/liquidity/historical_levels.py:41-55`, `:204` | live | key levels only, through tags (D584) | none |
| Targets, tiering, far stacks | which levels can serve as a target and how solid each is | ranked targets with a tier; far stacks admitted from stacking | `heatmap.py:478-486`; `clustering.py:341`; `tiering.py:89`, `:128`, `:147`; `grid.py:26`, `:147`; ctx `context_engine.py:181-201` | live | geometry targets (`orchestrator.py:4027`; leg 2 §1.6); construction magnets (section 6) | none of its own |
| COB (consolidated order book) | resting size in blocks around price | CobSnapshot blocks and rows | `indicators/liquidity/cob.py:95`, `:159`; `heatmap.py:488-524` | live | target tiering (`tiering.py:50`); frontend COB loop (`get_cob_snapshot`, D483); LLM brief (`get_cob_context`) | none |
| Absorption at levels | whether a known level held or broke while flow hit it | AbsorptionAtLevelEvent: side, level zone and role, outcome HELD or BROKEN, `defender_type`; `level_outcome` UNKNOWN when degraded | `heatmap.py:563-580`; `core/types.py:773`; ctx `context_engine.py:164-165` | live; degraded by design on this feed: baseline taken at first cross-reference, and order counts are synthetic on MBP, so `defender_type` is a proxy (`heatmap.py:566-580`) | mech liquidity ABSORPTION_WALL and CONTINUATION; directive R1 (HELD within 1,800 s, near price, against flow) and R2 "eaten" (BROKEN within 900 s) (`mech_directive.py:516-576`); bias-tracker ABSORPTION_HELD / ABSORPTION_BROKEN triggers (`signals/bias_tracker.py:506-507`, `:554`); trigger annotation (`signals/trigger.py:151-159`) | untested (diagnosis §2) |
| Level reactions | how price behaves at a tracked level, as a state machine | TRACKING, APPROACH, TEST, REVERSAL_WATCH, BREAK_TEST; terminal S1_CONFIRMED (rejection), S2 (break), S3 (trap), S4_BALANCE, S5_WATCH, S6_PHANTOM; NAKED_HOLD, NAKED_BREAK; value-edge VALUE_REJECT_CONFIRMED, VALUE_BREAK | `indicators/liquidity/level_reaction.py:41-60`, `:159`; `core/types.py:787`; terminal rows `signals/level_reactions.py:1-14` into `booksmart_data.level_reactions` | live (leg 4) | mech liquidity ABSORPTION_WALL (tracked reactions); construction recipes S1, S3, VP_EDGE (section 6); orchestrator subscription (`main.py:5230-5235`); trigger annotation S1_REVERSAL, S3_TRAP, S2_BREAK, VALUE_REJECT (`signals/trigger.py:26-31`) and the same tokens as bias-tracker triggers (`signals/bias_tracker.py:71-74`, `:704`); Structure page and chart `level_reactions`; tape LEVEL_REACTION; signal_lab calibration | reactions untested (diagnosis §2) |
| Refill | whether a level refills after being hit, per episode | LiquidityRefillEvent: phase, replenishment ratio, modal clip share, book oscillation; end reasons CONSUMED_THROUGH, PULLED, PRICE_LEFT, FADED | `indicators/liquidity/refill.py:48-51`, `:128`, `:403-460` | live: ESU6 57,992 rows, NQU6 30,646, GCZ6 5,172 (`data-and-references.md:141`) | persistence only: `main.py:1604-1609`, `:1740` is its one subscriber; no frontend feature (`tapeEvent.ts:178` is prose) | none |
| Heatmap columns and BBO divergence flag | the sampled book for the frontend heatmap, and whether the rebuilt book has drifted from the quote | columns; FLAG_DIVERGED | `heatmap/divergence.py:1-37`; `main.py:2069`; served by `websocket/server.py:1553` | live | frontend heatmap only; a data-integrity flag, not a market feature | n/a |

## 4. Volume and value

The mech `volume_profile` dimension never votes: `classify_volume_profile` has no non-DEFER path and
returns `developing_va_unimplemented` whenever the developing window is on, which it is in all three
templates (`ai/mech_dimensions.py:953-983`; `config/templates/gc-default.yaml:66`,
`es-draft.yaml:83`, `nq-draft.yaml:83`), so CONTINUATION, REVERSAL and BALANCE are unreachable and
2,573 of 2,573 findings are degraded (leg 4). The DEFER names a missing RULE, not a missing input;
the VP upgrade is the planned fix (section 10). The value area still reaches the directive through
R6 and R8.

| Feature | Measures | Outputs / states | Anchor | Status (evidence) | Consumed by | Measured edge |
|---|---|---|---|---|---|---|
| Session volume profile | where volume traded this session | POC, VAH/VAL at 70%, up to 9 HVNs, LVNs, session high/low, price buckets, prior day, naked prior POCs; derived fields withheld below 16 occupied bins | `indicators/volume_profile/tracker.py:331-391`, floor `:353-363`; `analytics.py:22`, `:38`, `:85`, `:137`, `:187`; `config.py:15-18`, `:72`; snapshots `core/models.py:438` | live | directive R6 (inside value within a quarter VA width of POC, no trend: `mech_directive.py:617-628`), R8 (more than one VA width beyond value: `:640-656`), invalidation (`:769-779`) and the digest's level lines; construction value-edge fade (`signals/construction.py:691-779`); clusterer tags prior_poc/vah/val, naked_poc, hvn; bias-tracker VALUE_ACCEPT (`signals/bias_tracker.py:601`); LLM brief; frontend `features/structure/detail/ProfileDetail.tsx:160-167` and chart | none of its own; the VA fade is not screenable (diagnosis `:29`) |
| Developing value area | the value area of the last 120 minutes, in 30-minute slices | developing POC, VAH, VAL, coverage minutes (None under 30 minutes of coverage) | `tracker.py:364`, `:374-377`, `:522`; `config.py:46-49`; on in all 3 templates (F8a) | live | construction level candidates (`construction.py:985-989`); LLM brief (`ai/prompt_builder.py:1679-1683`); mech vp reads it only to choose its DEFER reason | none |
| Value-area excursion (context) | whether price is outside the settled value area now, and how far it ran | `excursion_started_at`, `excursion_extreme`, `excursion_side`; no close or volume floor | `ai/context_engine.py:400-452` | live | the construction VALUE_EXCURSION_FADE candidate (`construction.py:741-779`), which the construction shadow records | untested (diagnosis `:29`) |
| Value-area acceptance (tracker) | consecutive minute closes outside one value edge | ValueAreaExcursionEvent STARTED and REJECTED; ValueAreaAcceptanceEvent at 2 closes and 150 contracts outside | `indicators/volume_profile/acceptance.py:30`, `:109-168`; floor `config.py:33-34`; `core/types.py:546`, `:586` | live; the floor was borrowed and never fitted (D582) | EP runner, and so BREAK_ACCEPT (`episodes/runner.py:321-322`; `episodes/detectors/break_accept.py:83`, `:142`) | see BREAK_ACCEPT, section 8 |
| Value-edge reactions | whether price rejected or broke VAH/VAL, as level reactions | VALUE_REJECT_CONFIRMED, VALUE_BREAK (value levels) beside NAKED_HOLD, NAKED_BREAK | `indicators/liquidity/level_reaction.py:56-64`, `:608`, `:726` | gated by `AI_VALUE_REJECT_ENABLED`, default False (`config.py:295-298`); `docs/work-inventory.md:682` recorded it unset and `:2139` queued the flip; the live value is not measured by this leg | construction VP_EDGE_REJECT_ROTATION (`construction.py:547-550`); trigger token VALUE_REJECT; the directive's `value_reject_active` is a constant False and never read (`ai/mech_inputs.py:114-119`) | not screened |

## 5. Options

Coverage differs by product, and every row below inherits it. GC runs on Rithmic options through
the bridge, real time, with greeks computed here. ES and NQ run on CBOE index chains (`_SPX`,
`_NDX`) translated into futures points: delayed, greeks supplied, and NQ is RTH only
(`products/es.py:89` `rth_only=False`, `products/nq.py:87` `rth_only=True`). That is why
`hedging_pressure` holds ES 2,151 and GC 2,268 rows but NQ 477 (`data-and-references.md:143-144`).
The engine runs its pipeline every 30 minutes and hydrates a restored payload up to 24 hours old
(`options/engine.py:53`, `:60`).

| Feature | Measures | Outputs / states | Anchor | Status (evidence) | Consumed by | Measured edge |
|---|---|---|---|---|---|---|
| Greeks | per-strike sensitivities | Black-76 gamma and the rest | `options/greeks.py:24`, `:50` | live on GC; ES and NQ take CBOE's | GEX, zero gamma, dealer flow | n/a |
| GEX, walls, zero gamma | dealer gamma by strike, the strikes with the most, and where net gamma flips sign | total and gross GEX, top-5 strikes, GEX ladder with DTE buckets, call wall, put wall, zero gamma, P/C ratio | `options/gex.py:11`; `engine.py:675`, `:706`, `:838`, `:1050-1125`; `options_snapshots` (`data-and-references.md:147-148`) | live | hedging pressure; directive R5 and the digest's wall lines (`mech_directive.py:594`, `:1107-1110`); construction wall annotations (`signals/construction.py:886`); frontend Options page, GEX ladder, 0DTE module, chart GEX overlay, header hedging strip (`frontend/src/features/options/`, `shell/HedgingStrip.tsx`) | not screened |
| Dealer flow (vanna, charm, zero delta) | how dealer delta changes with volatility and time | net vanna, net charm, zero-delta flip | `options/dealer_flow.py:80-102`, `:343`, `:366`, `:389`; `engine.py:691-693`, `:791` | ES and NQ only (the CBOE arm) | LLM brief only (`ai/prompt_builder.py:1829-1838`); no frontend reference | none |
| Hedging pressure | the directional tilt dealer hedging implies | score in [-1, 1]; direction STRONG_BULLISH, BULLISH, NEUTRAL, BEARISH, STRONG_BEARISH; regime MEAN_REVERSION (net GEX >= 0) or MOMENTUM; wall_gravity 35%, zero-gamma distance 25%, P/C trend 25%, OI shift 15% | `engine.py:869-1020`; `core/types.py:60-70`, `:369-386` | live (row counts above) | mech options classifier; directive R5 through `options_regime` (`ai/mech_inputs.py:111`, `:480`); LLM brief; frontend | see the next row |
| Mech options classifier | whether dealers are short gamma with spot through a wall | CONTINUATION if MOMENTUM and \|wall_gravity\| = 1.0, else BALANCE; REVERSAL unreachable; bias from direction; DEFER hedging_data_stale, hedging_regime_unavailable, unmapped_hedging_direction, wall_geometry_unavailable, wall_gravity_unavailable | `ai/mech_dimensions.py:706-794` | live; degraded 1,085 (leg 4); a restored payload up to 24 h old would vote on 48.3% of NQ recoveries against 6.9% ES and 3.4% GC, which the stale guard stops (`:711-712`) | fusion vote OPTIONS/GAMMA (`ai/fusion.py:33-37`) | candidate 13: +0.330 R in sample, then -0.267 R (`from-signal-diagnosis-session.md:28`) |
| 0DTE view | same-day dealer positioning | the 0DTE bucket of the ladder | `ai/context_engine.py:233-238`, `:487` | live where a 0DTE chain exists | LLM brief (`prompt_builder.py:1804-1806`); the frontend 0DTE module reads the ladder bucket directly (`features/options/modules/ZeroDteModule.tsx:48`) | none |
| Expiration ledger (CalendarFacts) | how much of the chain's volume and OI sits in the front expiry, and when it expires | front expiration, largest block, gamma per volume against its norm, dark-volume and OI-unavailable reasons | `options/expiration_ledger.py:145`, `:199`, `:321`, `:391` | live | directive CalendarFacts (`mech_directive.py:264-280`) and the digest line, labelled provisional (`:1171-1172`) | none |
| OI and OI shift | open interest per strike, day on day | `oi_daily` rows; near-spot OI shift score | `engine.py:356`, `:1020`, `:1125`; ES 166,026, GC 17,115, NQ 58,725 rows (`data-and-references.md:149`) | live, nightly | hedging pressure (15% weight) | none |
| UOA (unusual options activity) | option prints that are large, fast or odd for their strike | VOLUME_SPIKE, BLOCK_TRADE, SHORT_DATED_OTM, SKEW_SHIFT; severity LOW to EXTREME; summary bias BULLISH, BEARISH, NEUTRAL | `options/uoa/types.py:10-25`; `detector.py:91`; `signal_provider.py:37`, `:61`; `summary.py:22-46`; ES/NQ from a second, trade-only CME tap (`options/feeds/factory.py:189-274`), GC from its own feed | live; no SKEW_SHIFT row in `uoa_alerts` (`data-and-references.md:150-151`) | `uoa_bias` and `uoa_confidence` attached to signals as fields only (`ai/orchestrator.py:1764-1768`); emission UOA_CONFIRM scores 0.0 (`signals/emission.py:520`); LLM daily and weekly briefs; frontend UOA feed and bias split | alerts untested (`from-signal-diagnosis-session.md:28`) |

## 6. Levels, structure and geometry

The level sources themselves are in sections 3 and 4 (clusterer key levels, historical levels,
targets, level reactions, value area). What this section adds is the machinery that turns them into
a trade's shape. Leg 2 section 1.6 has the full stop and target rules; the rows here only place them.

| Feature | Measures | Outputs / states | Anchor | Status (evidence) | Consumed by | Measured edge |
|---|---|---|---|---|---|---|
| Construction menu | which named setup the current structure offers, per side | recipes S3_TRAP_REVERSAL, S1_DEFENDED_REVERSAL, S2_BREAK_ACCEPT_CONTINUATION, VP_EDGE_REJECT_ROTATION, ABSORPTION_HELD_REVERSAL, ABSORPTION_BROKEN_CONTINUATION, in that priority; scenarios S1/S2/S3_CONFIRMED, VALUE_REJECT_CONFIRMED, VALUE_EXCURSION_FADE; each candidate carries a `required_stop` | `signals/construction.py:27-55` | `archetype_construction: shadow` on all three (`config/profiles/gc.yaml:23`, `es-draft.yaml:26`, `nq-draft.yaml:26`): `selected_recipe_id` is recorded and does not choose the trade (leg 2 section 1.6) | the recipe stops DO reach live geometry, through `_recipe_stops` (`ai/orchestrator.py:3860-3881`); the assessment record | not screened |
| Structural levels | the canonical levels a stop can hide behind | a sorted price tuple | `signals/construction.py:1529` | live | geometry's structure stop | n/a |
| Trade geometry | where the stop and targets go | stop by strict priority recipe, then structure, then 1.5 ATR; targets 1R, 2R, 3R; only LOW is capped (GC 5, ES 2, NQ 12 ticks); a cap breach is recorded as `stop_cap_exceeded`, not declined | `signals/geometry.py:32-49`, `:387-544`, `plan_trade_geometry` `:462`; sole writer `_apply_mechanical_geometry` (`ai/orchestrator.py:3883-3990`, "recorded, not declined" `:3890-3893`, `:3976-3984`) | live on mech signals (mechanism); EP signals carry no geometry (leg 2 section 1.11) | every mech signal's stop and targets; the `signal_events` lifecycle; `placement_path` telemetry (`signals/path_metrics.py:1-45`) | stop median 0.49 of the 60-minute sigma, n 141 (leg 2 Part 2, `:314`) |
| ATR | 15-minute range, period 14 | `atr_points`, `atr_reason` | `signals/geometry.py:32-46`; `_atr_reading` `ai/orchestrator.py:3992` | live; with no ATR the volatility floor fails open (`ai/orchestrator.py:3971-3972`); 1,203 null `atr_points` of 3,659 attempts on 2026-09-06 (observed, AGENTS.md `diagnose` bullet) | geometry stop and viability floor; `signal_attempts` | n/a |
| Phantom levels | levels whose resting size is pulled as price approaches, `pull_on_approach_count >= phantom_pull_min_count` | the S6_PHANTOM price set | `indicators/liquidity/level_reaction.py:52`, `:439-445`, `:1193`; read by `ai/context_engine.py:385-398` | live (mechanism) | target ranking: a phantom price demotes a tier-A level to B (`indicators/liquidity/tiering.py:101`, `:116`) | none |

Two structure features sit elsewhere because their consumer decides their home: the price and
volatility trend labels are in section 2, and the directive's invalidation level is in section 9.

## 7. Time, sessions, calendar and news

The directive's calendar block was built by `tasks/mech-calendar-plan-2026-09-08.md`, whose STATUS
records steps 0 to 12 deployed on 2026-09-14 and the narrative layer shipped dark (observed, `:16`).

| Feature | Measures | Outputs / states | Anchor | Status (evidence) | Consumed by | Measured edge |
|---|---|---|---|---|---|---|
| Session clock | which trading session a moment falls in | SYDNEY 21:00-00:00, ASIA 00:00-07:00, LONDON 07:00-13:00, NEW_YORK 13:00-21:00 UTC; `session_start` | `killzones/scheduler.py:122-186` | live (mechanism). The killzone-slot machinery is removed; only the class name survives (`:1-7`) | directive `CalendarFacts.session` (`ai/mech_inputs.py:321`) and the GC Friday line; EP `session_bucket` (`episodes/base.py:124`) and the EP per-session emission count (`signals/episode_emission.py:147`, `:175`); brief session labels (`main.py:3735`, `:3904`, `:4032`); the session monitor (`main.py:5908-5918`); WebSocket session payload (`websocket/server.py:1622`) | used as a split in round two and the ledger (leg 2 Part 2), not tested itself |
| Session-group spans | the ASIA, LON and NY windows on the UTC+2 source schedule | three spans converted to UTC | `killzones/scheduler.py:45-84` | live | historical session highs and lows only (`indicators/liquidity/historical_levels.py:290-297`) | none |
| Previous-session snapshot | the last session's state, captured on each session change | a dict in ctx | `ai/context_engine.py:257-258`, `:381`; `main.py:5908-5918` | live | LLM brief only: `previous_session` appears in `ai/context_engine.py` and `ai/prompt_builder.py` and nowhere else (grep) | none |
| Market hours and phase | whether the product is open, and its phase | `is_open`, `get_closure_reason`, `market_phase`, `break_resumes_at`, `open_since`; the NYSE `cash_session` | `products/base.py:21-153`; `core/market_hours.py:44-82` | live | closed-market skips across the pipeline; the directive's cash-close fact (`products/base.py:42-43`); `scripts/tape_coverage.py` (AGENTS.md) | n/a |
| Holidays | CME closures and early closes | a holiday with name, type and close time; `holiday_semantics` full_closure, early_close, unknown, none_scheduled | `products/cme_holidays.py:12`, `:24`; `news/calendar.py:977-1040`; `news/store.py:500-506` | live, but market hours and the trading-date walk read the 2026 list only ("a multi-year run must extend it", `products/base.py:34-38`; `killzones/scheduler.py:87-95`); the calendar's own holiday set is computed per year (`news/calendar.py:977`) | ctx `macro.holiday` for the LLM brief (`ai/context_engine.py:465-481`); directive `holiday_semantics` (`ai/mech_directive.py:271-272`), which gates the GC Friday line; `recent_trading_dates` for historical levels | none |
| Economic calendar | scheduled high-impact releases (ForexFactory weekly XML, impact 3) | events with name, country, impact, forecast, actual; `calendar_next`, the nearest event inside the next 4 hours | `news/calendar.py:22-30`, `:319-330`, `:719-817`; store `news/store.py:167`, reader `:388-436`; ctx `ai/context_engine.py:240-244`, with a TODO that 4 hours may be too short (`:241`); `ai/mech_inputs.py:492-536` | live with a known fault: every stored time is late by the New York offset, 4 h in summer and 5 h in winter (D575, `docs/work-inventory.md:620`); `news_items` 73 rows (leg 4, `data-and-references.md:185-188`); all three products fetch and GC alone posts (`config/profiles/gc.yaml:21`, `es-draft.yaml:21`, `nq-draft.yaml:21`; `main.py:3084-3098`) | directive CAUTION line when the next event is at most 60 minutes away (`ai/mech_directive.py:1116-1129`), which D575 makes appear after the release; narrative, dark (`ai/narrative.py:66-68`; `config.py:332`); LLM brief; dashboard calendar (`main.py:4391-4395`); actual checks and the Telegram news topic (`news/calendar.py:487-563`) | none: no rule, gate or score reads the calendar (D575) |
| Breaking headlines | same-day market-moving stories | headline items with an impact hint | `news/calendar.py:1314-1403`; persisted `:435` | live; 5 headline rows (leg 4, `:186`) | Telegram news topic (GC); dashboard headlines (`main.py:4447`) | none |
| Calendar facts | expiry, the largest listed options block, the NYSE close, the GC Friday prior | the CALENDAR FACTS section of the directive | `ai/mech_inputs.py:267-342` (block facts from an earlier session date are dropped as stale, `:293-300`); `ai/mech_directive.py:263-295`, `:1137-1198` | live (deployed 2026-09-14, observed above); the gamma ratio and the GC Friday text are marked provisional (`:1137`, `:1172`) | directive digest text only; narrative, dark | the GC Friday prior rests on 17 Fridays (`ai/mech_directive.py:1138-1142`) |

The options half of calendar facts (expiry ledger, block share) is also the expiration row in
section 5.

## 8. Patterns and candles

The six episode detectors are the repo's only named-setup taxonomy that runs live (leg 2 §1.9 and
§1.11). Each resolves PROMOTED, INVALIDATED or EXPIRED; the ledger files PROMOTED at full weight for
the episode's side, INVALIDATED at half weight against it, and EXPIRED not at all
(`episodes/ledger.py:68-71`, `:543-558`). Counts are `pattern_episodes` rows as n
(promoted/invalidated/expired), summed over each product's contracts, and EP signals per type (leg
4, its `pattern_episodes` counts and item D4). Every verdict reaches the frontend orderflow tape as
an EPISODE event (`frontend/src/features/orderflow/useOrderflowHistory.ts:58`,
`tapeEvent.ts:258-284`); the chart shows no episodes, only EP emission marks (ledger 8.60). Edge is
PROMOTED rows against a +/-60-minute local control: ledger 8.60 (T3 hit-rate lift, 2026-09-11) and
8.61 (excursions in T3, 2026-09-12).

| Feature | Measures | Outputs / states (episode counts) | Anchor | Status (evidence) | Consumed by | Measured edge |
|---|---|---|---|---|---|---|
| STOP_RUN_RECLAIM | a tracked level breaks deep enough to take the stops, a completed minute bar closes back through it, and a bid or offer defends the reclaim | ES 7 (3/2/2), GC 46 (16/16/14), NQ 2 (1/1/0); 1 EP signal | `episodes/detectors/stop_run_reclaim.py:1-40`, `:80`, `:142-288` | live | ledger, weight .10 (`episodes/ledger.py:73`) | the one with-side cell in the log: at 15 min range +0.50 T3, MFE +0.39, z +2.2, n 16 (8.61); 60-min lift +9.6 points, n 14 (8.60) |
| BREAK_ACCEPT | a value-area excursion accepted by two minute closes and 150 contracts outside (section 4; a floor never fitted, D582) | ES 484 (291/192/1), GC 636 (351/285/0), NQ 491 (279/211/1); 42 EP signals | `episodes/detectors/break_accept.py:44`, `:69`, `:134`; inputs `episodes/runner.py:321-322` | live; **files nothing** since D581 went live on 2026-09-23 (`episodes/ledger.py:97-99`, `:551`; leg 2 §0). `fade_promoted_break_accept` (D565, `:94-95`, `:346-354`) is True and inert while filing is off | ledger, off | a fade on every product, regime and session: 60-min MFE -0.21, MAE +0.20 T3, n 586 (8.61); lift -7.2 points, n 585 (8.60). Filed as a fade (D565), it confirmed the best gate group: +0.41 T3, z +3.4, n 132, among the 301 emits D581 removed (leg 2 Part 2) |
| FLOW_ABSORPTION | the flow-absorption event (section 2), judged 300 s later: PROMOTED if price moved the floor against the aggressor, INVALIDATED if with him | ES 56 (13/5/38), GC 261 (30/21/210), NQ 79 (3/4/72); 3 EP signals | `episodes/detectors/flow_absorption.py:1-34`, `:51`, `:71-117`, verdict `:200-215` | live; most expire (GC 210 of 261). Filed on the aggressor's case (below) | ledger, weight .08 (`ledger.py:75`) | precedes quiet: 60-min range -0.61 T3, z -2.3, n 23 (8.61) |
| LOADING_AGGRESSIVE | a second same-side burst of large prints within an hour, out of a quiet confirmed regime (NEUTRAL or CHOPPY) | ES 2,143 (1,122/994/27), GC 320 (133/137/50), NQ 506 (247/214/45); 44 EP signals | `episodes/detectors/loading.py:1-46`, `:168-271` | live; on ES the "campaign" is one flurry split by the 5-second burst timeout (median promoted duration 36.5 s, 8.60) | ledger, weight .08 (`ledger.py:76`) | flat: lift -0.1 points, n 949 (8.60), no side at 60 min (8.61); as a confirmer, +0.20 T3, z +1.5, n 127, among the 301 D581 removed (leg 2 Part 2) |
| LOADING_PASSIVE | one side absorbing at the same level twice (a second HELD promotes); a sweep that BREAKS the level invalidates; no regime gate | ES 77 (18/3/56), GC 118 (7/2/109), NQ 63 (2/4/57); no EP signal (leg 4, D4) | `episodes/detectors/loading.py:272-364` (`:308-316`, `:334-353`) | live but starved: a single-slot tracker drops a HELD that arrives while a campaign is open elsewhere, so 64 of 93 ES candidates opened nothing (8.60) | ledger, weight .05 (`ledger.py:79`) | +0.25 / -0.20 T3 at 60 min on 13 rows, too few to read (8.61) |
| LEVEL_RESOLUTION | trend-side aggression arriving at a level; the level's answer is the result, and both answers are PROMOTED (`RESOLVED_BREAK` or `RESOLVED_HOLD` in the phase) | ES 25 (6/0/19), GC 3 (1/0/2), NQ 18 (5/0/13); 2 EP signals | `episodes/detectors/level_resolution.py:1-40`, `:83-206`, hold `:279-283` | live and rare by design: `flow_regime` was trending on about 1% of GCZ6 `svi_metrics` rows over 30 days (measured 2026-08-25, recorded at `:23-29`). A hold files for the trend side (below) | ledger, weight .08 (`ledger.py:80`) | lift -17.5 points, n 7 (8.60) |
| Bias ledger and EP signals | a decaying long case and short case per product; an emit needs conviction at the threshold plus a fresh confirming episode | 92 EP signals 08-28 to 09-23, none with a stop, targets or lifecycle events (leg 4, D3); `ledger_gate_decisions` per contract (leg 4) | `episodes/ledger.py:54-99`, `:243-283`, `:346-372`; `signals/episode_emission.py:91-118`, `:275-336` | live on all three: threshold GC .36, ES .40, NQ .32, at most 3 emits per session (leg 2 §0) | Telegram signals topic, then the WebSocket (`main.py:3554`); frontend signal board, which lists EP signals as a bias list with a conviction meter against the gate (`frontend/src/features/intel/SignalBoard.tsx:162-163`, `:358-359`); chart bias marks (`features/chart/overlays/pins.ts:303`) | at the gate, -0.01 T3 (z -0.1, n 530) as production ran to 2026-09-23; -0.30 T3 (z -3.0, n 288) for the arm now live (leg 2 §0) |
| Candles (planned) | closed 15m, 30m, 1h, 4h and daily candles from one-minute bars; STATE is the relation of the latest closed 4h and 30m candles | nine candle states, three flow states, nine relation states | `tasks/candlestick-specialist-plan.md:25`, `:30-31`, `:173`, `:234-242`; STATUS `:6-16` | HALTED by the operator, revision 2 frozen; step A1 (`92223a2b`, `historical_levels.py` only) sits on branch `candles-specialist`; nothing on `main` (grep of `src` for `"candles"`, `SELLERS_IN_CONTROL`, `BUYERS_IN_CONTROL` and `CORRECTION_AGAINST_BUYERS`: 0 matches) | would be the fourth `_DIM_OF_KEY` dimension (five votes, `DIMENSION_COUNT` 4 to 5; the vote is the 30m lean) and a new hard gate H12 in `signals/emission.py` that drops a LONG on a closed 15m `SELLERS_IN_CONTROL`, and the mirror | none yet; its replay (PC7) reports both effects before any deploy (`:43`, `:59`) |

**Filing direction: two types file for the side their own pattern argues against (mechanism; the
parent's to route).** `filing_side` flips only BREAK_ACCEPT (`episodes/ledger.py:346-354`), so every
other type files for `event.side`.

- FLOW_ABSORPTION's side is the aggressor's (`core/types.py:293`; `flow_absorption.py:48`, `:102`),
  and PROMOTED means price went the floor against him (`:200-212`). So a confirmed absorption of
  buyers adds +0.08 to the LONG case. The design's worked example credits "absorption HELD on
  retest" to the long case, that is, to the side that absorbed
  (`tasks/signal-redesign-workspace-plan-2026-08-21.md:1113-1115`).
- LEVEL_RESOLUTION files a RESOLVED_HOLD as PROMOTED for the trend side (`level_resolution.py:279-283`),
  which its own docstring reads as reversal risk (`:5-7`).

The tests pin the arithmetic on a generic LONG event, not the side
(`tests/episodes/test_ledger.py:74-80`, `:237-252`). A grep of `docs/work-inventory.md` for either
type beside side, aggressor or RESOLVED_HOLD finds two rows (`:436`, `:521`), neither about the
filing side. D565 made the same correction for BREAK_ACCEPT on measurement. The weight at stake is
small: 46 promoted FLOW_ABSORPTION and 12 promoted LEVEL_RESOLUTION rows, and 5 EP signals confirmed
by either (leg 4). The terminal phase rides on the event (`episodes/events.py:65`), so a fix can
tell a hold from a break. A fix changes live EP emission, so it needs a go in words; this leg edits
nothing outside its report. Refuting check: a plan line or D-row that rules the aggressor's case,
and the trend side for a hold, as the intended filing side.

The planned work beyond candles is section 10.

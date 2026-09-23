# Feature inventory: every computed feature, live and planned

Leg 3 of the Tower two-desk research (`tasks/tower-autodesk-2026-09-23/briefs.md`, "Leg 3" plus the
"Re-dispatch 2" and "Re-dispatch 3" addenda). Sections 1 to 8 cite `cf56b9b4`, later sections
`1f868eb3`; `git diff --name-only cf56b9b4 1f868eb3` names nine files, all under `tasks/`, so every
source anchor holds at both (measured 2026-09-23T18:08Z). Labels:
**measured** (a command I ran, output in hand), **mechanism** (read in code), **observed** (read in a
document). Uncommitted by instruction.

## STATUS

- **STATUS:** complete. Sections 1 to 13 and the summary are written; uncommitted by instruction.
  Re-dispatch 3 took over at 2026-09-23T18:08:52Z (the re-dispatch 2 agent stopped at the usage
  limit about 14:08Z) and followed its Leg 3 addendum: section 8, section 9, sections 11 to 13,
  section 10, then the summary.
- **LAST UPDATED:** 2026-09-23T19:34:53.5057272Z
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
  - Section 8, patterns and candles. The re-dispatch 2 agent wrote it at 14:07Z, after its last
    STATUS update; re-dispatch 3 checked its anchors against the tree and kept it: `episodes/ledger.py:55-99`,
    `:346-354`, `:356-382`, `:470-500`, `:543-558`; `episodes/detectors/flow_absorption.py:43-48`,
    `:99-117`, `:195-215`; `level_resolution.py:1-21`, `:279-283`; `episodes/events.py:40-66`;
    ledger 8.60 (`docs/market-dynamics-ledger.md:7637-7694`) and 8.61 (`:7696-7742`);
    `frontend/src/features/orderflow/useOrderflowHistory.ts:58`. Added the exact change and the
    pinning test to its filing-direction note, so that item is finished but unapplied.
  - Section 9, composite states, specialists and the signal path: 21 rows. Anchors read this
    session: `ai/specialists/contract.py`, `registry.py`, `fusion.py`; `ai/mech_directive.py`
    (`:730-802`, `:918-1134`); `signals/bias_tracker.py` (`:58-82`, `:142-186`, `:474-531`,
    `:759-811`, `:901-1091`); `signals/reemission.py`; `ai/orchestrator.py` (`:1004-1138`,
    `:1339-1475`, `:2283-2326`, `:3620-3740`); `main.py:805-922`; `config.py`; the three profiles;
    `websocket/history_api.py:775-785`; `core/booksmart_data_models.py:500-519`. Three findings are
    new here (mechanism): 11 of the tracker's 16 trigger types are never written by the mech
    directive; on a mech directive a fired invalidation always reads FLIPPED; with P5 off an
    opposing emit leaves the prior side live and nothing writes REVERSED.
  - Sections 11 (consumed by nothing: 11a read by nothing, 11b read only off or on fallback, 11c read
    by no decision), 12 (degraded, 26 rows) and 13 (names with more than one meaning, 21 rows),
    written after section 9 so that section 10 can follow them. One new finding (mechanism): the
    only three `SignalUpdated(` constructions in `src` write REVERSED (P5 only), STOP_HIT and
    TARGET_HIT (`ai/orchestrator.py:1244-1246`, `:4189-4191`, `:4218-4220`), so the CONFIRMATION
    and INVALIDATION update types and the INVALIDATION path terminal have no writer, and a stop hit
    sets status INVALIDATED under update STOP_HIT.
  - Four corrections to earlier sections. Section 7: the previous-session snapshot is read by the
    micro and the brain brief only (`ai/prompt_builder.py:389-390`, `:494-499`), both fallback,
    not by the daily or weekly brief. Section 9: `squeeze_watch` IS consumed live, as archetype D
    (`ai/orchestrator.py:2486-2490`; `ai/mech_directive.py:456-460`, `:666-682`). Section 5: the
    fusion anchor is `ai/specialists/fusion.py:33-37` (`ai/fusion.py` does not exist). Section 9's
    outcome row now points at 11a.
  - Section 10, planned features, appended after section 13: 25 rows in five groups (shipped this
    week; frozen, not built; written and waiting; halted, parked, pinned or held; measurements),
    from each plan's STATUS and CONTRACT only, plus pointer lines for what shipped, what is not a
    feature, what is outside the bound and the work-inventory rows. Measured this session:
    `d138f098`, `6bab4e30`, `0afe7886` and `f2cdba07` are ancestors of the 2026-09-23 deploy commit
    `7d3fe6ae`, and `0afe7886` is not in `4bff57c6`; `f2cdba07` put the ES and NQ pins at
    `docker-compose.yml:111` and `:172` on 2026-09-21; A3 is not in code
    (`websocket/serializers.py:604`); eight planned identifiers grep zero in `src`; three planned
    files are absent; no code path moved between `1f868eb3` and HEAD `6de980b9`, and none is
    uncommitted (19:31Z); ten older plans have no commit since 2026-09-01; 64 DE rows. Dropped for
    want of evidence: an earlier draft's "carries the D595 edge re-run" clause for the VP plan
    (grep zero in that plan).
  - The summary, below STATUS: 377 words (counted in PowerShell against the 400 cap).
- **NEXT:** none for this leg. The summary goes to the parent through SubagentHandback; the OPEN
  items go to the parent or the operator.
- **OPEN:**
  - The P5 consequence needs the database to confirm: run the refuting query in section 9's P5
    row (leg 4 or the parent; this leg has no database access). The same query refutes the
    lifecycle finding in 11a if it returns any CONFIRMATION or INVALIDATION row.
  - `AI_ARMED_SETUP_ENABLED`, `AI_HUNT_DIRECTIVE_ENABLED` and `AI_BROADCAST_LOW_SIGNALS` in the
    containers: not measured by any report this leg read (the 2026-09-11 probe was filtered to
    other names).
  - The filing-direction fix in section 8 needs a go in words; it is product code.
  - Four plan STATUS lines disagree with the tree or with a later ruling. Each file is outside this
    leg's edit permission, so each goes to the parent or the operator:
    - `ba-vote-off-2026-09-22.md:5-15` still holds the D581 deploy and recommends not shipping,
      while D581 is live (`d138f098` is in `7d3fe6ae`).
    - `platform-freeze-fix-plan-2026-09-18.md:54` reads "This plan is not applied", while phase A
      item 1, the ES and NQ pins, is live (`f2cdba07`).
    - `ai-prompt-refresh-2026-09-06.md:14` still awaits the decisions that the 2026-09-07 ruling
      took (`operator-rulings.md:4741-4744`).
    - `divergence-gate-2026-09-22.md:128-130` NEXT names the retired GLM and Cline route, where
      implementation now runs on DeepSeek V4.1 Flash through opencode Go.

## Summary

Leg 3 report: `tasks/tower-autodesk-2026-09-23/feature-inventory.md`, sections 1 to 13 plus this
summary, uncommitted by instruction.

**The two phrases** (section 1). "Strengthening and fading states" is the specialist contract's
TRAJECTORY slot, which nothing live produces: every mech finding sets `trajectory=None`, so the
digest's KEY EVIDENCE lines read "steady", and the one live analogue, the regime-transition stream,
never sends FADE to Telegram (mechanism). "Our demand and supply approach" is the demand/supply
doctrine of 2026-06-11 (observed). Its central rule, a named trigger before any signal, is enforced
only in the LLM prompts, which are off; only EP-family signals each name their trigger (mechanism).

**Headline findings** (mechanism unless marked). vp never votes: 1,075 of 1,075 findings since
2026-09-01 are degraded (observed). The mech family has no entry condition beyond a directional
directive; D517 scored first emits 25 of 77 (32.5%, worse than a coin, p=0.0028) and repeats 53 of
96 (55.2%, no edge, p=0.36) (observed). The directive writes 5 of the tracker's 16 trigger types,
so a fired invalidation always reads FLIPPED; CONFIRMATION and INVALIDATION updates have no writer;
with P5 off nothing writes REVERSED (section 9 carries the refuting query). `squeeze_watch` acts
only through archetype D. FLOW_ABSORPTION and LEVEL_RESOLUTION holds file for the side their own
pattern argues against; the fix is finished but unapplied (section 8). "Absorption" names seven
different outputs (section 13).

**Planned** (section 10, 25 rows). D581 is live although its own plan still recommends not
shipping. The divergence gate, panel unblind and plan-size floor are frozen and unbuilt. The
options packages, freeze fix, shutdown order, BBO sampling and range presets wait on the operator.
ES and NQ run on a hand pin (`f2cdba07`) that the freeze plan's STATUS doesn't record.

**One reference or three** (my recommendation; the operator decides): one feature inventory that
merges indicators and specialists, plus a separate data reference (leg 4), cross-linked by table
name. Each live specialist is a deterministic classifier over indicators (`ai/mech_dimensions.py`);
consumers, degradations and name collisions cross that line; and the LLM prompts that once kept the
two apart are off. Data is a different axis: tables, rows and retention.

**Open:** the P5 query needs the database; `AI_ARMED_SETUP_ENABLED`, `AI_HUNT_DIRECTIVE_ENABLED`
and `AI_BROADCAST_LOW_SIGNALS` are unmeasured in the containers; four plan STATUS lines disagree
with the tree or a later ruling (STATUS, OPEN).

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
| Mech options classifier | whether dealers are short gamma with spot through a wall | CONTINUATION if MOMENTUM and \|wall_gravity\| = 1.0, else BALANCE; REVERSAL unreachable; bias from direction; DEFER hedging_data_stale, hedging_regime_unavailable, unmapped_hedging_direction, wall_geometry_unavailable, wall_gravity_unavailable | `ai/mech_dimensions.py:706-794` | live; degraded 1,085 (leg 4); a restored payload up to 24 h old would vote on 48.3% of NQ recoveries against 6.9% ES and 3.4% GC, which the stale guard stops (`:711-712`) | fusion vote OPTIONS/GAMMA (`ai/specialists/fusion.py:33-37`) | candidate 13: +0.330 R in sample, then -0.267 R (`from-signal-diagnosis-session.md:28`) |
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
| Previous-session snapshot | the last session's state, captured on each session change | a dict in ctx | `ai/context_engine.py:257-258`, `:381`; `main.py:5908-5918` | live | the micro signal prompt and the brain market brief only (`ai/prompt_builder.py:389-390`, `:494-499`, its only reads), both fallback paths in mech mode; not the daily or weekly brief (corrected in section 11b) | none |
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

- **Exact change (finished, unapplied).** In `BiasLedger.filing_side` (`episodes/ledger.py:346-354`),
  return the opposite side for every FLOW_ABSORPTION verdict, and for a LEVEL_RESOLUTION whose last
  transition (`event.transitions[-1][0]`) is `RESOLVED_HOLD`. Filing (`observe`, `:361`) and
  confirmation (`_fresh_confirmation` reads the same case, `:470-500`) both go through that side, so
  the one method moves both. An INVALIDATED FLOW_ABSORPTION then takes half weight off the
  absorber's case, which is what "evidence against its own side" (`:68-71`) means once the side is
  the absorber's.
- **Pinning test.** In `tests/episodes/test_ledger.py`, through the public `score(side, at)`: a
  PROMOTED FLOW_ABSORPTION with side LONG raises the SHORT case by .08 and leaves LONG at 0; a
  PROMOTED LEVEL_RESOLUTION with side LONG ending `RESOLVED_HOLD` does the same, and one ending
  `RESOLVED_BREAK` still raises LONG. Deleting either new clause fails its arm.

The planned work beyond candles is section 10.

## 9. Composite states, specialists and the signal path

What each piece emits is in leg 2 Part 1 (§1.2 dimensions, §1.3 fusion, §1.4 directive, §1.5
candidate, §1.6 geometry, §1.7 emission, §1.8 trigger, §1.10 outcomes); these rows add status,
coverage and consumers. The flags they rest on were measured by other sessions, and this leg
re-probed none (all observed): in all three product containers `AI_BRIEF_MODE=mech`,
`AI_MECH_DIMENSIONS_ENABLED=true`, `AI_MECH_CANDIDATE_ENABLED=true`, `AI_SPECIALIST_ENABLED=false`,
`AI_SPECIALIST_HISTORY_ENABLED=true` and `AI_SIGNAL_SHADOW_ENABLED=false` at 2026-09-11T08:50Z
(`tasks/mech-calendar-step8-9-review-2026-09-11.md:171-173`); `AI_REVERSAL_SURFACING_ENABLED` unset
on 2026-09-05 (`docs/signal-review/2026-09-05/council-fable.md:11`); `AI_VALUE_REJECT_ENABLED=true`
on 2026-08-20 (`docs/implementation-order-2026-08-15.md:1243-1244`), which fills the "not measured by
this leg" cell of section 4's value-edge row; the brief model `deepseek-flash` at `high` since
2026-09-23T08:24Z (D596, `docs/work-inventory.md:599`). GC enforces the emission decision, ES and NQ
shadow it (leg 2 §1.1).

| Feature | Measures | Outputs / states | Anchor | Status (evidence) | Consumed by | Measured edge |
|---|---|---|---|---|---|---|
| Specialist roster and contract | the shared vocabulary of every panel finding, LLM or mech | six keys (absorption folded into liquidity); per finding BIAS, a per-key STATE enum, TRAJECTORY, CONFIDENCE, ONE_LINE, primary level and role, `degraded`; one DEFER_STATE per key | `ai/specialists/registry.py:8-10`, `:29-36`; `ai/specialists/contract.py:96-108`, DEFER_STATE `:113-120`, `Finding` `:123-145`; identity guard `:184-193`, because vp and options share CONTINUATION, REVERSAL and BALANCE | live as the mech panel's shape (`ai/mech_dimensions.py:86-94`) | every row below; `specialist_findings`; the Intel specialists panel | n/a |
| LLM specialist prompts and cross inputs | six prompts, each over its own inputs plus named cross inputs | `skills/specialists/<key>.md` with `{{token}}` substitution; `CROSS_INPUT_SPEC`, `OWN_INPUT`; a startup matrix check | `registry.py:68-84`, `:109`, `:139`, `:242`, `:317` (run non-fatally at startup, `main.py:3353-3363`); an unresolved token raises (`ai/prompt_builder.py:312-321`) | OFF: `specialist_enabled` False by the 2026-07-30 ruling (`config.py:239-242`), measured false; `generate_panel` runs only when it is true (`ai/orchestrator.py:2674-2684`; the shadow cycle returns at `:2985-2986`) | nothing live | n/a |
| TRAJECTORY | see section 1 | STRENGTHENING, FADING, REVERSED, STABLE, CHOPPY | `contract.py:28-30` | never produced: every mech finding sets None (`ai/mech_dimensions.py:86-94`, `:121`) | the digest's default word "steady" (`ai/mech_directive.py:54-60`, `:162`); stored and served, rendered by nothing | none |
| Six mech classifiers | one state per dimension from the indicators of sections 2 to 5 | leg 2 §1.2 | `ai/mech_dimensions.py:139-983`; fill `:1041-1067` | live: provider `mech`, model `mech-dimensions-v1` (`orchestrator.py:2682-2684`), persisted each cycle (`:2692-2698`); degraded of 2,573 per key: vp 2,573, options 1,085, svi 979, liquidity 562, large_trades 458, cumulative_delta 433 (leg 4) | fusion; directive; Intel specialists panel via the history API (`websocket/history_api.py:935`, `:943`, `:961`; `features/intel/specialists/useSpecialistCycles.ts:87`, `PanelNow.tsx:66-131`) | no state beats its local control (D595); per state in sections 2 to 5 |
| Fusion: flow vote and tally | whether the dimensions agree, and how many point one way | flow agreement COHERENT, INTERNAL_DISAGREE, WARMING, INCONCLUSIVE (EMERGING off, D435); long and short sums; `dimensions_aligned` 0 to 4 | `ai/specialists/fusion.py:28`, `:205-275`, `:379-390`; `DIMENSION_COUNT = 4` (`ai/dimension_ledger.py:25-35`); leg 2 §1.3 | live | directive (tally; R1, R4; +.05 p for COHERENT); emission E1; `FusionStrip.tsx:60`, `:92-95`; `CycleTimeline.tsx:48-58` | fusion side right 46.6%, n 367 (leg 2 Part 2) |
| Directive: regime, bias, conviction, p | the hourly synthesis of the panel with price trend and value | regime REVERSAL_TOP/BOTTOM, CONTINUATION_UP/DOWN, COILING, BALANCE; conviction STRONG, MODERATE, WEAK, WAIT; `primary_p` .30 to .75; rules R1 to R8 (leg 2 §1.4) | `ai/mech_directive.py:425-856`; conviction `:730-754`; p `:756-766`; `_select_regime` `:859-915` | live (`AI_BRIEF_MODE=mech`); a failed build falls back to the LLM brain (`ai-chat-and-procedures.md:78`) | mech candidate (leg 2 §1.5); bias tracker; emission E3; the hourly digest; `staging_mech_directives` (`core/booksmart_data_models.py:286-300`), served as the MECH timeline row, which carries the bias only, not conviction, p, invalidation or squeeze_watch (`websocket/history_api.py:775-785`) | emitted side right at 60 min 42%, n 122; emits fade the prior hour, right 29/39/53% by tercile, n 125 (leg 2 Part 2) |
| Directive invalidation and alternatives | what would prove the bias wrong, and what takes over | one token by regime: CONTINUATION `ABSORPTION_BROKEN@<level>`, else `PRICE_CLOSE` beyond VAL or VAH, else `DELTA_FLIP`; REVERSAL `PRICE_CLOSE` past the far level, else `SVI_REGIME:TRENDING_*`; BALANCE and COILING `VALUE_ACCEPT` in the lean. alt1 is the opposite side on the same token; alt2 is NEUTRAL on `SVI_REGIME:CHOPPY` (for a NEUTRAL primary, the other breakout); the alts split `0.95 - primary_p` 60/40 | `mech_directive.py:768-802`; `_select_invalidation` `:918-978`; `_alt2_activation` `:981-1004`; the one renderer `:1201-1222` | live | bias tracker; digest text | none |
| squeeze_watch | a possible squeeze against the prevailing trend | LONG when the trend is down and large_trades ABSORBED or CLIMAX or svi ABSORBING; SHORT the mirror; else the carried value, else NONE | `mech_directive.py:1007-1028`; TTL 180 min in the tracker (`signals/bias_tracker.py:67`, ingest `:1022`) | live | the next synthesis, as archetype D: the tracker's standing watch is passed in as `carry` (`orchestrator.py:2486-2490`), and a carry in the flow's direction with options MOMENTUM suspends the WAIT rules R2 and R4 (`mech_directive.py:456-460`, `:666-682`); `ctx["bias"]`, so the attempt payload (`orchestrator.py:1348-1354`); trigger token SQUEEZE_SETUP (leg 2 §1.8); `DirectionalWatch` (`bias_tracker.py:162-186`, `:1091`) for ARMED_SETUP and HuntDirective, both off (below) | not screened |
| Bias tracker | whether the standing directive still holds, cycle by cycle | HOLDS, FLIPPED (the highest-p activated directional alt), INVALIDATED_AMBIGUOUS; 16 trigger types | `signals/bias_tracker.py:142-159`; parser `:291`; `evaluate_trigger` `:474-531`; `_derive_status` `:789-811`; stateful `evaluate` `:901-952` | live. Latching tokens need 3 cycles (`config.py:263`); the four level-reaction types fire on the edge inside 660 s (`bias_tracker.py:58-82`). The mech directive writes only SVI_REGIME, DELTA_FLIP, ABSORPTION_BROKEN, PRICE_CLOSE and VALUE_ACCEPT (`mech_directive.py:918-1004`), so the other eleven types serve only an LLM-written directive. On a mech directive the invalidation and alt1 share a token (`mech_directive.py:798-799`), so a fired invalidation always reads FLIPPED, INVALIDATED_AMBIGUOUS comes only from a malformed brief, and alt2's `SVI_REGIME:CHOPPY` never changes the status (`bias_tracker.py:797-811`, `:934-949`) (mechanism) | MECH_BIAS_INVALID (leg 2 §1.5); emission E3 (`signals/emission.py:424-438`); a debounced brief refresh with Telegram muted (`orchestrator.py:1364-1368`; debounce 5 min, safety 45 min, `config.py:261-262`) | not screened |
| Mech candidate | turns a directional directive into a trade at the live price | leg 2 §1.5: MECH_NO_DIRECTIVE, MECH_BIAS_INVALID, MECH_WAIT, MECH_POSITION_OPEN, NO_MECHANICAL_STOP; tier from conviction | `ai/orchestrator.py:3620-3740`; same-side gate `:3699-3715`; an opposite-side emit goes out with a warning (`:3716-3719`) | live, measured on (above) | geometry (section 6); emission; Telegram signals topic (`main.py:921`); `signals`, `signal_attempts` | T1 first 36%, n 122; week 37 43% against a null of 44%, n 30 (leg 2 Part 2) |
| Emission score and tiers | a second, code-owned verdict on each candidate | leg 2 §1.7: gates H1 to H4 and B1; terms E1, E3, E4, P1, P2, TRANSITION_ALIGN; HIGH >= 6.5, MEDIUM >= 4.0, floor 2.5; FRESH_FLOW and UOA_CONFIRM fixed at 0.0 | `signals/emission.py:336-573` | GC `enforce`, ES and NQ `shadow` (`config/profiles/gc.yaml:22-23`, `es-draft.yaml:25-26`, `nq-draft.yaml:25-26`); construction gates H5 to H11 and penalties P3, P4 fold in only under `enforce` construction, which no product runs (leg 2 §1.7) | GC's emit or decline and tier; the EMISSION-DIVERGENCE log on ES and NQ, which emit anyway (leg 2 §1.1); `signal_attempts.decision_json` | none of its own; E1 and E3 both re-read the tally (leg 2 §1.7) |
| D517 first-loop suppression | whether a mech signal is the first one after its directive flipped | `reemission_class` first (within 660 s of the directive run start), repeat, unknown; `reemission_seconds_since_flip`; `reemission_suppressed` | `signals/reemission.py:7-26`; `main.py:822-847`, pings `:850-867`, withheld `:906-914`; `suppress_first_loop_delivery` True (`config.py:222`) | live by default; the signal is still persisted (`main.py:891-904`) | Telegram (withholds the send and its pings); the three fields reach the wire (`websocket/serializers.py:396-398`) and no `frontend/src` file names them (grep) | FIRST 25 of 77 = 32.5%, worse than a 1:1 coin (p=0.0028); REPEAT 53 of 96 = 55.2%, no edge (p=0.36) (`docs/work-inventory.md:545`) |
| LOW-tier broadcast gate | whether a LOW signal goes to Telegram | withheld when LOW and explicit, unless `reversal_against_position` | `main.py:805-819`, `:915-920`; `broadcast_low_signals` False (`config.py:221`) | default on; container value not measured by this leg; the P5 exemption cannot fire while P5 is off (below) | Telegram only; the signal is still persisted | none |
| Hourly mech digest brief | the directive rendered as text | PRIMARY and ALTERNATIVE HYPOTHESES; KEY EVIDENCE (up to five non-degraded dimensions plus a CONFLICT line per fired rule); KEY LEVELS & TRIGGERS (finding levels, VAH, POC, VAL, walls); CALENDAR FACTS; ACTION WINDOW with a CAUTION line inside 60 min of a named event; the `<brief_directive>` block | `_build_digest` `mech_directive.py:1031-1134`; chain in leg 5 row 1 (`ai-chat-and-procedures.md:78`); mech return `orchestrator.py:2242-2281` | live: every UTC hour plus session-open briefs at 22:00 and 23:00 UTC; no LLM (leg 5 row 1) | Telegram briefs topic (`main.py:3769`); `market_briefs`; `features/intel/BriefsReader.tsx`; the directive parse for the tracker and candidate | none of its own |
| LLM briefs | the model's written read of the session | daily and weekly briefs; the narrative over the mech brief; the brain market brief | leg 5 rows 2 to 5 (`ai-chat-and-procedures.md:79-82`); guards `ai/output_quality.py` (used at `briefs/repository.py:206`, `:243`, `:282`, `:312`; `orchestrator.py:298`, `:303`) | daily and weekly always LLM, on `deepseek-flash` at `high` (D596); narrative OFF (`config.py:332`; False on 2026-09-23, leg 5 row 2); brain market brief only as the mech fallback. The ES/NQ cross-context block (`ai/cross_context.py:1-20`; `config/profiles/es-draft.yaml:23-24`, `nq-draft.yaml:23-24`; GC has none) and the 480-minute UOA summary are read only on the brain path (`orchestrator.py:2285-2294`, `:2313-2326`), after the mech return, so they are dark in mech mode (mechanism) | Telegram briefs topic (daily `main.py:3916`, weekly `:4947`); `market_briefs`; BriefsReader | none. No guard against invented numbers in the daily and weekly briefs (F5); model, tokens and latency are not persisted (F6) (`ai-chat-and-procedures.md:401-402`) |
| LLM signal fallbacks and dead paths | the micro, veto and confirmation calls | leg 5 rows 6, 8, 9, 11 | micro `orchestrator.py:1425-1455`; veto `:3495`, retired for mech at `:1469-1475`; `check_confirmation` `:3578-3618`; `generate_market_brief` `main.py:3941-3994` | micro and veto run only when the directive was not produced by mech, that is on a brain-fallback cycle (`orchestrator.py:1401-1410`, `:1475`); `check_confirmation` and `generate_market_brief` have no caller; the on-demand WebSocket brief has no UI sender (`ai-chat-and-procedures.md:83-88`, `:93-97`) | micro: a candidate on a fallback cycle only; the rest nothing | n/a |
| Specialist history lane | prior-session findings for the LLM specialists | a history provider | `main.py:3386-3390`, passed only to `SpecialistRuntime` (`:3443-3450`) | inert: measured `true`, but the runtime runs only with `specialist_enabled` (mechanism) | nothing | n/a |
| Specialist GO/NO-GO digest | a daily summary of findings quality | one digest a day at 00:12 UTC | `main.py:4418-4436`; `monitoring/specialist_findings_digest.py:135-162` | runs, but posts only to the signals-staging thread, which is unset and whitelisted by no profile, so the bot drops the send (`telegram/bot.py:305-334`; AGENTS.md Conventions) (mechanism) | nothing | n/a |
| P5 reversal surfacing | whether an emit opposes a live position | the `<active_position>` block for the micro; `reversal_against_position`; invalidation of the prior side with a REVERSED update and `placement_path` terminal | `orchestrator.py:1137-1138`, `:1387-1397`, `:1799-1811`; `_invalidate_opposing_active_signals` `:1203`, REVERSED `:1240`, `:1246`, one caller `:1807` | OFF: unset on all three (above), so `_maybe_build_active_position` returns `("", None)`. Consequence (mechanism): an opposing mech emit leaves the prior side live and level-checked, nothing writes REVERSED, and the LOW-gate exemption never fires. Refuting query: `select update_type, count(*) from booksmart_data.signal_events where ts >= '2026-09-05' group by 1` returning REVERSED | nothing | n/a |
| ARMED_SETUP and HuntDirective | acting on an armed squeeze watch | ARMED_SETUP: a non-executable advisory to the briefs topic at `primary_p >= 0.55`; HuntDirective: a `<hunt_directive>` block for the micro | `orchestrator.py:1004-1068`, `:1071`, `:1356-1386`, `:1432`; broadcast `main.py:5867-5879`; `armed_setup_enabled`, `armed_setup_min_p`, `hunt_directive_enabled` (`config.py:287-288`, `:293`) | default off; container values not measured by this leg. HuntDirective reaches only the micro prompt, which a mech-produced cycle skips, so it is inert in mech mode whatever its flag (mechanism) | briefs topic (ARMED_SETUP, when on) | n/a |
| Signal outcome records | what happened after each emit | leg 2 §1.10: `signals` (no outcome column), `signal_events`, `placement_path`, `signal_attempts` | leg 2 §1.10 | live for mech signals; EP signals carry no live outcome (leg 2 §1.11); no REVERSED while P5 is off (row above); only TARGET_HIT and STOP_HIT are written (section 11a) | weekly review (D506); the diagnosis scorer re-scores from `minute_bars` instead (leg 2 §1.10); frontend signal board; Telegram lifecycle pings, less the withheld ones | the edge rows above |

Section 10 (planned features) follows section 13, in the order the addendum set.

## 11. Consumed by nothing

Three kinds, kept apart because each needs a different fix. "Fallback" means a cycle whose
directive mech did not produce: a failed mech build falls back to the LLM brain (section 9).

### 11a. Computed or declared, and read by nothing

| Feature | What exists | Why nothing reads it | Evidence | Label |
|---|---|---|---|---|
| TRAJECTORY | a contract field, a findings column, a history-API field, a frontend parse | nothing live produces it; no component reads the parsed field | section 1; `ai/mech_dimensions.py:94`, `:121`; `specialistCycle.ts:158` | mechanism; frontend half observed (grep zero) |
| Refill | LiquidityRefillEvent, ESU6 57,992 rows | its one subscriber is the persistence writer | section 3; `main.py:1604-1609`, `:1740` | mechanism |
| `value_reject_active` | a directive input | a constant False, never read | `ai/mech_inputs.py:114-119` | mechanism |
| FlowAbsorption history domain | a typed frontend domain | no feature fetches it | `frontend/src/types/history.ts:25` | observed (grep) |
| Mech `trigger` annotation | one string per mech signal, persisted and served (`ai/orchestrator.py:1844`; `signals/repository.py:58`, `:437`, `:472`) | no decision reads it (leg 2 §1.8); neither `telegram/formatters.py` nor `frontend/src` reads the field | grep of both trees | mechanism; reader half observed (grep zero) |
| Lifecycle words with no writer | update types CONFIRMATION and INVALIDATION (`core/types.py:53-57`; `signals/outcomes.py:29-35`; `telegram/formatters.py:1682`); path terminal INVALIDATION (`signals/path_metrics.py:40`, `:45`) | the only three `SignalUpdated(` constructions in `src/` write REVERSED (P5 only), STOP_HIT and TARGET_HIT (`ai/orchestrator.py:1244-1246`, `:4189-4191`, `:4218-4220`); `observe_terminal` has one caller, REVERSED (`:1240`) | grep of `src` for `SignalUpdated(`, `update_type=`, `observe_terminal` | mechanism (new) |
| Specialist GO/NO-GO digest | one digest a day | the send is dropped: no thread | section 9 | mechanism |
| alt2 on a mech directive | the NEUTRAL alternative on `SVI_REGIME:CHOPPY` | a non-directional alt never changes the status | `signals/bias_tracker.py:759`, `:797-811` | mechanism |
| Dead paths | `check_confirmation` and its prompt, `generate_market_brief`, the on-demand WebSocket brief | no caller; no UI sender | section 9 | mechanism |
| D517 wire fields | `reemission_class`, `reemission_seconds_since_flip`, `reemission_suppressed` | no `frontend/src` file names them | `websocket/serializers.py:396-398` | observed (grep) |
| `fade_promoted_break_accept` | a ledger switch, True | inert while BREAK_ACCEPT files nothing | `episodes/ledger.py:94-95`, `:346-354` | mechanism |
| FRESH_FLOW, UOA_CONFIRM | two emission terms | fixed at 0.0 | `signals/emission.py:520`; leg 2 §1.7 | mechanism |

### 11b. Read only by a path that is off, or runs only on fallback

| Feature | Its only readers | Why that path is dark | Evidence | Label |
|---|---|---|---|---|
| Previous-session snapshot | the micro signal prompt and the brain market brief | both fallback only; the daily and weekly briefs do not read it (corrects section 7) | `ai/prompt_builder.py:389-390`, `:494-499`, its only reads; `ai/orchestrator.py:1401-1410` | mechanism |
| `<specialist_panel>` block | the brain brief and the micro | fallback only; renders `trajectory="None"` for both flow legs | `ai/specialists/fusion.py:403-446`; `ai/orchestrator.py:2753`, `:2778-2785` | mechanism |
| 480-minute UOA summary; ES and NQ cross-context block | the brain market brief | read after the mech return | `ai/orchestrator.py:2285-2294`, `:2313-2326` | mechanism |
| Eleven tracker trigger types: SVI_PERSISTENCE, SVI_DIVERGENCE, ABSORPTION_HELD, SWEEP, STACKING, PULLING, LARGE_TRADE, S1_REVERSAL, S3_TRAP, S2_BREAK, VALUE_REJECT | an LLM-written directive | mech writes only the other five, so the "bias-tracker trigger" consumer cells in sections 2 to 4 hold on fallback only, bar ABSORPTION_BROKEN and VALUE_ACCEPT | section 9, bias tracker row | mechanism |
| LLM specialist prompts, `CROSS_INPUT_SPEC`, `OWN_INPUT`; specialist history lane | the LLM specialist runtime; a startup matrix check | `specialist_enabled` false | section 9 | mechanism; flag observed |
| HuntDirective | the micro prompt | the micro runs only on fallback, whatever the flag | section 9 | mechanism |
| ARMED_SETUP | the briefs topic | default off; container value not measured | section 9 | mechanism |
| P5: `<active_position>`, `reversal_against_position`, the REVERSED writer, the LOW-gate exemption | the micro; invalidation of the opposing side | `AI_REVERSAL_SURFACING_ENABLED` unset | section 9 | flag observed; mechanism |
| Micro and veto | a fallback cycle's candidate | mech cycles skip both | section 9 | mechanism |
| Narrative over the mech brief | the briefs topic | off (`config.py:332`) | sections 7 and 9 | mechanism; observed |

### 11c. Read, but by no decision (record, text or display only)

| Feature | Where it goes | What it does not reach | Evidence | Label |
|---|---|---|---|---|
| Construction `selected_recipe_id` | the assessment record | the trade choice (shadow on all three); the recipe stops DO reach geometry | section 6 | mechanism |
| Emission score on ES and NQ | `signal_attempts.decision_json`; the EMISSION-DIVERGENCE log | the emit: both emit anyway | section 9; leg 2 §1.1 | mechanism |
| `uoa_bias`, `uoa_confidence`; UOA alerts | signal fields; daily and weekly LLM text; frontend | any rule or score (UOA_CONFIRM is 0.0) | section 5 | mechanism |
| Regime transitions ESCALATION, FADE, FLAP_RESOLVE, VOL_SHIFT | Telegram for ESCALATION (30m, 1h) and VOL_SHIFT (to EXPANDED); FADE and FLAP_RESOLVE only the ribbon and the table | any score: TRANSITION_ALIGN reads aligned ONSET and REVERSAL only | sections 1 and 2; `main.py:717-726` | mechanism |
| INTEREST_FADING | tape and chart markers | a vote (implication NEUTRAL) | section 1; `indicators/liquidity/dynamics.py:48` | mechanism |
| BREAK_ACCEPT since D581 | `pattern_episodes`; the tape EPISODE event | the ledger and EP emission | section 8 | mechanism |
| Economic calendar; calendar facts | digest text (CALENDAR FACTS, the CAUTION line); Telegram news; LLM text | any rule, gate or score (D575) | section 7 | mechanism; observed |
| Removed levels; dealer flow | daily and weekly LLM brief text | any rule; the frontend | sections 3 and 5 | mechanism |

## 12. Degraded

Listed when a feature runs but part of its output is missing, unreachable, stale, wrong or
uncalibrated. Degraded counts are leg 4's, of 2,573 mech findings per key.

| Feature | Degradation | Evidence | Label | Effect |
|---|---|---|---|---|
| vp dimension | never votes; 2,573 of 2,573 degraded | section 4 | mechanism; count observed | value reaches the directive only through R6, R8 and invalidation |
| options dimension | 1,085 degraded; REVERSAL unreachable; NQ dark outside RTH, so `hedging_pressure` holds NQ 477 rows against ES 2,151 and GC 2,268 | section 5 | mechanism; observed | no OPTIONS vote on those cycles; none for NQ overnight |
| svi | 979 degraded; degraded on 212 of 426 panels; ABSORBING on 1 of 426 | section 2; diagnosis §2, §5 | observed | the flow duo, the reversal gate, R3, R6 and `squeeze_watch` read it |
| cumulative_delta | 433 degraded; BALANCED on 369 of 426 panels, from the prompt-budget filter | section 2; diagnosis §3 | observed | the flow duo |
| liquidity | 562 degraded | section 3 | observed | |
| large_trades | 458 degraded; CLIMAX unreachable | section 2 | mechanism; observed | `squeeze_watch` loses one of its three inputs |
| Mech findings, all six | TRAJECTORY, CONFIDENCE and the report are None; `raw` is empty | `ai/mech_dimensions.py:90-105`, `:117-127` | mechanism | the digest reads "steady" for every dimension; the `specialist.confidence.*` gauges are never set (`ai/orchestrator.py:2742-2746`) |
| Axis R | `window_fill_pct` not persisted | diagnosis §3 | observed | a None verdict cannot be audited afterwards |
| Absorption at levels | baseline taken at first cross-reference; MBP order counts are synthetic, so `defender_type` is a proxy | `indicators/liquidity/heatmap.py:566-580` | mechanism | ABSORPTION_WALL, ABSORBED, R1 and R2 inherit it |
| ATR | 1,203 null `atr_points` of 3,659 attempts (2026-09-06); the volatility floor fails open | section 6 | observed; mechanism | stops without the floor |
| Economic calendar | every stored time late by the New York offset (D575) | section 7 | observed | the CAUTION line appears after the release |
| Value-area acceptance | floor borrowed, never fitted (D582) | section 4 | observed | BREAK_ACCEPT inherits it |
| Holidays | market hours and the trading-date walk know 2026 only | section 7 | mechanism | from 2027-01-01 those paths miss closures |
| Calendar facts | gamma ratio and GC Friday line provisional; the prior rests on 17 Fridays | section 7 | mechanism | digest text only |
| UOA | no SKEW_SHIFT row | section 5 | observed | one of four alert types never seen |
| LOADING_PASSIVE | starved: a single-slot tracker drops a HELD that arrives during another campaign; 64 of 93 ES candidates opened nothing | section 8 (ledger 8.60) | observed | its .05 weight is rarely filed |
| LOADING_AGGRESSIVE on ES | one flurry split by the 5-second burst timeout reads as a campaign (median promoted 36.5 s) | section 8 | observed | ES holds 2,143 of the type's 2,969 episodes |
| FLOW_ABSORPTION; LEVEL_RESOLUTION holds | file for the side their own pattern argues against | section 8 | mechanism | fix finished but unapplied (section 8) |
| BREAK_ACCEPT | off in the ledger by decision (D581) | section 8 | mechanism | tape display only |
| EP signals | no stop, targets or lifecycle | section 8; leg 4 D3 | observed | no outcome row to score |
| Mech lifecycle | CONFIRMATION and INVALIDATION never written; REVERSED only under P5; a stop hit sets status INVALIDATED with update STOP_HIT | section 11a; `ai/orchestrator.py:4186-4191` | mechanism | `/signal_stats` (`signals/outcomes.py:48`) and any Tower count see TARGET_HIT and STOP_HIT only |
| P5 off | an opposing emit leaves both sides live | section 9 (refuting query there) | mechanism | two live signals on one product |
| `squeeze_watch` | arms only on large_trades ABSORBED (not counted), CLIMAX (unreachable) or svi ABSORBING (1 of 426 panels) against the trend; archetype D also needs options MOMENTUM and matching flow | sections 2 and 9 | mechanism; arming rate not measured | the R2 and R4 suspension is rare, by inference |
| Emission score | E1 and E3 both re-read the tally; FRESH_FLOW and UOA_CONFIRM are fixed at 0.0 | leg 2 §1.7; `signals/emission.py:520` | observed; mechanism | on GC, where the score decides, the tally counts twice and two terms add nothing |
| Daily and weekly LLM briefs | no guard against invented numbers (F5); model, tokens and latency not persisted (F6) | section 9 | observed | |
| Regime-transition ribbon | copy says the detector is dark until `AI_REGIME_TRANSITION_ENABLED`, while rows are live | `frontend/src/features/flow/RegimeTransitionsRibbon.tsx:22`, `:114`; leg 4 counts | mechanism; observed | the trader is told a live stream is off |

## 13. Names that mean different things

| Name | Meanings | Where it bites |
|---|---|---|
| fade, FADING, FADE, FADED | weakening: TRAJECTORY FADING (`ai/specialists/contract.py:28-30`, never produced), transition FADE (`signals/regime_transitions.py:76-89`), marker INTEREST_FADING (`indicators/liquidity/dynamics.py:48`), refill end FADED (`indicators/liquidity/refill.py:48-51`), "Defence is fading" (`ai/mech_dimensions.py:651`); trading against a move: archetype C (section 1), VALUE_EXCURSION_FADE (`signals/construction.py:741-779`), `fade_promoted_break_accept` (`episodes/ledger.py:94-95`); an outcome: "emits fade the prior hour" (leg 2 Part 2) | "fading" on a card reads as weakening to a trader and as a counter-trade in the research |
| SVI, VPIN | SVI is signed `(buy - sell) / total` per bucket, windowed (`indicators/svi/tracker.py:71-79`); VPIN is unsigned. `TELEGRAM_VPIN_THREAD_ID` survives as an unset alias; `docs/documentation/dm-11-vpin-calculator.md` documents a calculator that does not exist (AGENTS.md, observed) | alternating flow reads VPIN 1.0 and SVI 0, which SVI calls CHOPPY: stand aside |
| CONTINUATION, BALANCE(D), NEUTRAL, TWO_SIDED | CONTINUATION is a STATE of liquidity (a tracked level gave way, `ai/mech_dimensions.py:626-633`), large_trades (the largest print broke its level and followed through), options (dealers short gamma with spot through a wall, `:784-794`) and vp (never produced, section 4); also the directive regimes CONTINUATION_UP/DOWN (`ai/mech_directive.py:167-175`) and the recipes S2_BREAK_ACCEPT_CONTINUATION and ABSORPTION_BROKEN_CONTINUATION (`signals/construction.py:39-40`). BALANCE is a vp and options STATE and a directive regime; BALANCED is a cumulative_delta STATE and a price-ladder label. NEUTRAL is a bias, an svi and a large_trades STATE, a hedging direction (`ai/mech_dimensions.py:676`), a UOA summary bias (`options/uoa/summary.py:22-27`) and a marker implication. TWO_SIDED is liquidity's residual (`ai/mech_dimensions.py:661-666`) and large_trades' both-sides-no-follow-through. Enums `ai/specialists/contract.py:96-108`; identity guard `:184-193` | a STATE shown without its key is ambiguous |
| DEFER states | each key's DEFER state is also a real reading: svi NEUTRAL, cumulative_delta BALANCED, liquidity TWO_SIDED, vp BALANCE, large_trades NEUTRAL, options BALANCE (`contract.py:110-120`); only `degraded` separates them (`ai/mech_dimensions.py:100`, `:127`) | a reader of `state` alone counts a DEFER as a reading |
| steady, STABLE, STEADY | the digest renders STABLE and a missing trajectory both as "steady" (`ai/mech_directive.py:54-60`, `:162`); the frontend mock draws STEADY, not a contract word, and never REVERSED or CHOPPY (`frontend/src/services/mock/history.ts:607`) | every live "steady" means "no trajectory" |
| absorption | AbsorptionEvent, passive size absorbing aggression at one price (`indicators/absorption/detector.py:96`); AbsorptionAtLevelEvent, a known level holding under flow (`indicators/liquidity/heatmap.py:563-580`); FlowAbsorptionEvent and its episode, aggression that fails to move price (`indicators/absorption/flow_absorption.py:64`); svi ABSORBING, pressure diverging from price (`indicators/svi/tracker.py:540-549`); large_trades ABSORBED, the largest print stopped at an opposing level (`ai/mech_dimensions.py:913-919`); liquidity ABSORPTION_WALL; marker ABSORPTION; tracker tokens ABSORPTION_HELD and ABSORPTION_BROKEN, two recipes, and the liquidity key's absorption sub-stream, which is not a key of its own (`ai/specialists/registry.py:8-10`) | "absorption" on a card could be any of seven different outputs |
| HELD, HOLDS, HOLD | absorption outcome HELD; bias status HOLDS (`signals/bias_tracker.py:142-159`); level-reaction terminal NAKED_HOLD (`indicators/liquidity/level_reaction.py:56`); episode phase RESOLVED_HOLD, filed for the trend side (`episodes/detectors/level_resolution.py:279-283`) | "held" is a defender winning; "holds" is a directive nothing has disturbed |
| break | level-reaction state BREAK_TEST and terminals NAKED_BREAK and VALUE_BREAK (`indicators/liquidity/level_reaction.py:46`, `:57`, `:64`); tracker token S2_BREAK (`signals/bias_tracker.py:73`); recipe S2_BREAK_ACCEPT_CONTINUATION; episode phase RESOLVED_BREAK; episode type BREAK_ACCEPT; liquidity BREAKOUT against the book regime BREAKOUT_IMMINENT, one of its inputs (`ai/mech_dimensions.py:566`, `:635-655`); `break_resumes_at`, the scheduled daily market break (`products/base.py:134-143`) | a clock and a price event share the word |
| REVERSAL, REVERSED | TRAJECTORY REVERSED (never produced); vp and options REVERSAL (unreachable live); directive regimes REVERSAL_TOP/BOTTOM; transition REVERSAL; level-reaction state REVERSAL_WATCH; recipes S1_DEFENDED_REVERSAL, S3_TRAP_REVERSAL and ABSORPTION_HELD_REVERSAL (`signals/construction.py:35-38`) and tracker token S1_REVERSAL; update type and terminal REVERSED, P5 only (`ai/orchestrator.py:1240-1246`); the EMERGING-lean outcome REVERSED (`signals/repository.py:813-821`) | a Tower "reversed" count reads zero while P5 is off |
| invalidation, INVALIDATED | the directive token (`ai/mech_directive.py:768-802`); INVALIDATED_AMBIGUOUS, malformed brief only (`ai/orchestrator.py:1346`); gate MECH_BIAS_INVALID; signal status INVALIDATED, set by a stop hit (`:4186-4191`), by P5 (`:1233`) and by dead code (`:3612-3613`); update type and terminal INVALIDATION, never written (11a); episode verdict INVALIDATED, half weight against its side (`episodes/ledger.py:68-71`) | status INVALIDATED means stopped out, not that the directive's invalidation fired |
| confirmation, CONFIRMED | update type CONFIRMATION, never written; `check_confirmation`, no caller (`ai/orchestrator.py:3578`); the tracker's 3-cycle latch (`config.py:263`); the EP confirming episode (`episodes/ledger.py:470-500`); the level-reaction terminals S1, S2, S3 and VALUE_REJECT `_CONFIRMED` (`indicators/liquidity/level_reaction.py:47-49`, `:63`); the doctrine's Confirmer; UOA_CONFIRM (0.0) | "confirmed" is an emit gate on EP and a level outcome elsewhere |
| trigger | the doctrine's Trigger role (section 1); the mech `trigger` annotation, read by nothing (11a); the EP `trigger`, the confirming episode that decided the emit (`signals/episode_emission.py:104`); the tracker tokens that decide HOLDS or FLIPPED (`signals/bias_tracker.py:474-531`); ARMED_SETUP `source_trigger` (`telegram/formatters.py:1181-1193`); `brief_now.txt`; the screens' trigger ideas (`from-signal-diagnosis-session.md` §2) | one field is a decision input on EP and a label on mech |
| regime, trend | SVI `flow_regime`; book regime; price and volatility ladders; directive regime; hedging MEAN_REVERSION or MOMENTUM; regime transitions; EP `instant_regime` and `confirmed_regime` (`episodes/base.py:46-47`). Four trend words for four measurements: book UPTREND, price TRENDING_UP, svi TRENDING_LONG, cumulative_delta TRENDING | an unqualified "regime" could be any of these |
| session | the four-session clock (`killzones/scheduler.py:122-186`), which EP `session_bucket` (`episodes/base.py:124`) and the EP emit cap use; three session-group spans on the UTC+2 source schedule (`:45-84`), which only date historical highs and lows; NYSE `cash_session` (`core/market_hours.py:44-82`); the previous-session snapshot. The volume-profile and CVD reset was not read by this leg | a "session high" and an EP "session" are different windows |
| killzone | the slot machinery is removed (`killzones/scheduler.py:1-7`); the name now means the current session: `KillzoneScheduler`, the `killzone_ws_loop` broadcast (`main.py:5741-5760`), `source_killzone` on briefs and signals (`main.py:888`, `:946-957`, `:4031`), `pre_killzone_safety_rebuild_minutes`, the weekly-brief catch-up (`main.py:3613-3626`, `:5079-5082`) | a stored "killzone" holds a session name |
| side | the aggressor's (FlowAbsorptionEvent, `core/types.py:293`); the ledger's filing side (`episodes/ledger.py:346-354`); a pulling marker's book side, SELL meaning the ask (`ai/mech_dimensions.py:638-642`); `signal_type` and bias; `excursion_side` | FLOW_ABSORPTION files for the aggressor (section 8) |
| wall | options call and put walls and `wall_gravity`, which are the digest's walls (`ai/mech_directive.py:1107-1110`); liquidity ABSORPTION_WALL, a book level | "wall" could be dealer gamma or resting size |
| VALUE_REJECT | the reaction VALUE_REJECT_CONFIRMED behind `AI_VALUE_REJECT_ENABLED` (P4, `config.py:295-298`); the annotation and tracker token (fallback only, 11b); recipe VP_EDGE_REJECT_ROTATION; the directive's `value_reject_active`, constant False (`ai/mech_inputs.py:114-119`) | the directive field reads false whatever the tape does |
| P-numbers | anticipatory sprint P1 ARMED_SETUP, P2 HuntDirective, P4 VALUE_REJECT, P5 reversal surfacing (`config.py:284-310`); emission penalties P1 to P4 (`signals/emission.py:515-524`); signal-redesign phases, "P5's scorer" and P7.4a (`config.py:705-706`); Tower's P1 to P10 definitions and its phases P0 to P7 (`from-tower-session.md:27-31`); candles PC7 | "P5" names three unrelated things |
| brief | the hourly mech digest; the brain market brief (fallback); the daily and weekly LLM briefs; the narrative (off); the `<brief_directive>` block the tracker and candidate parse; the Briefs topic, `market_briefs`, `brief_now.txt` | "the brief" could be the digest or the daily |
| tier | signal tiers HIGH, MEDIUM, LOW (section 9); target tiers A and B, where a phantom demotes A to B (`indicators/liquidity/tiering.py:101`, `:116`) | two scales under one word |

## 10. Planned and in-progress features

From each plan's STATUS and CONTRACT only (re-dispatch 3 addendum), over the `tasks/` plans with a
commit since 2026-09-01; plan paths below are under `tasks/`. Code was checked on the working tree
at HEAD `6de980b9`, whose `src`, `frontend/src`, `scripts`, `tests`, `config`, `skills` and
`docker-compose.yml` match `1f868eb3` with nothing uncommitted (measured 2026-09-23T19:31Z). A grep
zero here agrees with the plan's own STATUS and is not proof on its own. A CONTRACT whose
`**FROZEN:**` line still reads `YYYY-MM-DD` is unfrozen. Leg 1 maps the Tower impact; this section
doesn't.

### 10a. Shipped this week

| Feature | Plan | Status (evidence) | What it adds | Live feature it changes |
|---|---|---|---|---|
| BREAK_ACCEPT stops filing (D581) | `ba-vote-off-2026-09-22.md` | Merged `d138f098`, an ancestor of the 2026-09-23 deploy commit `7d3fe6ae` (measured); live since the 09:48:25Z recreate (`vp-upgrade-implementation-2026-09-22.md:45-47`, observed). **Its own STATUS, last updated 2026-09-22, still holds the deploy for C1 and Q1 and recommends not shipping** (`:5-15`): the 301 emits it removes are the only group that beats its control (+0.30 T3, z +3.2), the 294 that survive score -0.32, and 127 of the removed are LOADING_AGGRESSIVE (`:239-245`) (observed) | `LedgerConfig.file_break_accept`, off by default, with a per-product template override; `BiasLedger._signed_weight` returns `None` for every BREAK_ACCEPT verdict, so the type adds neither conviction nor confirmation. The state and the tape stay | EP conviction and emission (section 8); D565's `fade_promoted_break_accept` (`0afe7886`, deployed in the same commit, measured) goes inert |
| ES and NQ pinned to December | `platform-freeze-fix-plan-2026-09-18.md`, phase A item 1 | Committed `f2cdba07` on 2026-09-21, an ancestor of `7d3fe6ae` (measured); "verified live after recreate" (its commit message, observed). The plan's STATUS still reads "not applied" (`:54`) | `RITHMIC_CONTRACT_OVERRIDE` `ESZ6:CME` and `NQZ6:CME` (`docker-compose.yml:111`, `:172`, measured), a stopgap after ESU6 and NQU6 expired and both tapes were dark for three days | Contract selection: all three products stay hand-rolled until a roll gate arms (commit message) |
| Brief model V4.1 Flash (D596) | `brief-model-flash-switch-2026-09-23.md` | Frozen and done; live 2026-09-23 08:24Z (observed) | `AI_BRIEF_MODEL=deepseek-flash` plus a reasoning-effort fix | The daily and weekly LLM briefs; the brain fallback |
| Narrative guidance (D598) | `narrative-guidance-2026-09-23.md` | Frozen and done; deployed from `7d3fe6ae`, 09:47Z to 09:50Z, with `AI_NARRATIVE_ENABLED` still false (observed) | Wall and side guidance in `narrative.SYSTEM_PROMPT`; `build_prompt` marks each level's side; `_NARRATIVE_MAX_TOKENS = 8192` | None while the narrative is off; its wording waits on the operator |
| GC strike band 120 (D590) | `feed-lag-2026-09-22.md` | Live in the GC process with 686 subscribed symbols (`:3`, `:16-19`, observed); `RITHMIC_STRIKE_BAND_DOLLARS: "120"` at `docker-compose.yml:29` (measured). Waits on the RTH-peak discriminator (STATUS as of 05:43Z) | A narrower GC options strike band, reversible by one compose line | GC options coverage (section 5); aimed at feed lag and "born-decided" signals (`from-signal-diagnosis-session.md` section 4) |

### 10b. Contract frozen, not built

| Feature | Plan | Status (evidence) | What it adds | Live feature it changes |
|---|---|---|---|---|
| Divergence gate | `divergence-gate-2026-09-22.md` | Frozen 2026-09-22; READY with nothing implemented and no worktree, and the go covered readiness only (`:109-111`, observed). Its NEXT still names the retired GLM and Cline route (`:128-130`) | `classify_cumulative_delta` calls `axis_r_verdict` instead of parsing the rendered prompt line (`_reward_verdicts`, `ai/mech_dimensions.py:246-256`). A timeframe below its delta floor may add a divergence and nothing else, read over 5m, 10m, 15m, 30m and 1h and published as its own input; the `state` enum keeps today's behaviour. A continuation that trips it still emits, one conviction step lower with a wider plan. Also measures the ESZ6 SVI `stale_clock` residual (38% of panels against NQ 13% and GC 10%). Done when the continuation panels that report a divergence move from 2 of 31 toward 16, with no fall in the continuation count | cumulative_delta (sections 2 and 9); directive conviction and plan width |
| Panel unblind | `panel-unblind-2026-09-22.md` | Frozen 2026-09-22; nothing built (observed). `_FLOW_DOCTRINE = 2` (`signals/repository.py:679`) and `degraded_by_failure_class` greps zero in `src` (measured) | `fuse_flow_vote` names STALE_CLOCK or WARMING as a void's cause, with vote and direction unchanged; `_FLOW_DOCTRINE` goes to 3; log lines for a stale clock and a delta tie; `degraded_by_failure_class` in the 24h digest. Anti-goals: no vote or tally change, no vp rule | The flow-agreement label; the GO/NO-GO digest, whose send is dropped (section 9) |
| Plan-size floor and H4 tolerance | `plan-geometry-2026-09-22.md` | Frozen 2026-09-22; plan complete at revision 4 and held (`from-signal-diagnosis-session.md` section 4, observed). `STOP_SOURCE_MIN_SIZE` and `_EPS_TICKS` grep zero in `src` (measured) | `floor_ticks = max(ATR_STOP_FLOOR_MULTIPLE * atr / tick, min_t1_ticks)`; a `min_size` stop candidate, added only beside another; H4 reads `risk < (min_t1_ticks - _EPS_TICKS) * tick` with `_EPS_TICKS = 1e-6`; the re-anchor is withdrawn. Anti-goal: the emission count doesn't fall | Geometry stops and the no-ATR floor (sections 6 and 12); emission gate H4 |
| VP specialist upgrade, research and design | `vp-specialist-upgrade-2026-09-21.md` | Frozen 2026-09-21. Every final pass is done, including the flag register (`908df105`); the image capture closed at 1,357 of 1,643 by ruling; implementation waits for a go in words (`:5-25`, `:375-389`, LAST UPDATED 2026-09-23T19:14:00Z, observed) | The corpus as text (1,271 posts, 1,643 images), a concept register (88 concepts, every rule labelled convention until our tape tests it), a GC, ES and NQ doctrine, a ranked gap analysis and an upgrade design for the operator. Anti-goal: no edit to `skills/`, `config/`, `src/` or `tests/` before a go. Its R3, R7 and R8 are its own screens, not the directive's R1 to R8 | None yet. Its target is the vp dimension, which never votes: all 1,075 findings since 2026-09-01 are degraded (`vp-handoff-from-signal-diagnosis-2026-09-23.md:29`, observed) |

### 10c. Written, waiting for a go or for the operator's read

| Feature | Plan | Status (evidence) | What it adds | Live feature it changes |
|---|---|---|---|---|
| VP upgrade, layers 1 and 2 | `vp-upgrade-implementation-2026-09-22.md` | Plan written, awaiting a go in words, CONTRACT unfrozen (`:9-10`, `:52`, observed) | S1: a count rule on the value-area acceptance tracker, defaulting to today's behaviour. S1b: `scripts/score_ledger_output.py` names the two overrides it forces. S2: the `beyond` count rule. Research modules `acceptance_replay`, `acceptance_scoring` and `repeat_calls` under `src/booksmart/research/`, a replay script, a repeat-call screen script and a `Dnnn` row. Anti-goals: no edit to `config/`, `skills/`, `main.py`, `core/`, `episodes/` or `products/`, and no deploy | None by design; layer 3 needs its own plan revision (`:37-38`) |
| Shutdown feed order (D592) | `plan-shutdown-feed-order-2026-09-22.md` | Planned, not started, CONTRACT unfrozen (`:3`, `:14`, observed); `_disconnect_feed_stack` and `_shutdown_market_feeds` grep zero in `src` (measured) | On shutdown, disconnect the options feed, then the UOA tap, then the futures feed (`main.py`); `tests/test_shutdown_feed_order.py`; no bridge change | Option subscriptions a stop leaves on the bridge: 342 out-of-band GC symbols still streamed 30 minutes after the 2026-09-22 recreate (`:57`, observed). Nothing a trader sees |
| BBO size sampling (D594) | `plan-bbo-sampling-2026-09-22.md` | Planned, not started, CONTRACT unfrozen (`:3`, `:13`, observed); `recorder_bbo_size_sample_ms` greps zero in `src` and `RECORDER_BBO_SIZE_SAMPLE_MS` in `docker-compose.yml` (measured) | `RECORDER_BBO_SIZE_SAMPLE_MS`, 0 by default and 1000 in the three products' compose environment after the image ships: every price-change row is kept, and at most the last size-only row per instrument per bucket. Target: at least 60% fewer rows (80.1% simulated). Prices, trades, options and MBP are never sampled | `public.bbo_quotes` density |
| Options fixes, package A | `options-fixes-a-2026-09-18.md` | Plan complete at revision 3, CONTRACT unfrozen until the operator reads it, and no implementation leg before that read (`:4-13`; `options-bugs-2026-09-18.md:5-12`, `:26-27`; observed). A3 isn't in code: `websocket/serializers.py:604` still maps `SHORT_DATED_OTM` to `"SPIKE"` (measured) | A1: GC option roots anchor to the product calendar, and a missing monthly root logs a WARNING and reports options degraded. A2: the `all` bucket's hedging carries the composite's `oi_shift_score`. A3: `SHORT_DATED_OTM` gets its own wire value, `"OTM"`. A4: the zero-gamma marker sits on the ladder's row axis. A5: `fmtTs` pins `Africa/Harare` | GC option subscription and options status; the `all` bucket on `OPTIONS_LADDER` and in `bucket_metrics`; UOA wire types; the options ladder; one time format |
| Options fixes, package B | `options-fixes-b-2026-09-19.md` | Plan complete, review round 1 applied, not started, CONTRACT unfrozen, and it lands after package A (`:5`, `:65`, `:128-129`, observed). `options/trading_dte.py` doesn't exist (measured) | B1: DTE in trading days on one definition, for the buckets, the UOA `dte`, the chips and the row labels. B2: P/C absent, not 1.00, at zero call volume. B3: 0DTE weighted by volume alone, and published unavailable with its reason when the bucket has no volume. B4: `SKEW_SHIFT` (wire `UNUSUAL_RATIO`) and `ACCUMULATION` deleted end to end. B5: `SHORT_DATED_OTM` severity on four premium levels. B6: the NET GEX change since the last snapshot. B7: a Rithmic subscription snapshot is no longer stored or emitted as a print (a new bridge flag). B8: vol/OI absent at zero OI, plus `session_volume` on the event (migration `0048`) | DTE buckets and chips; P/C; 0DTE FOCUS; UOA types, severity and ratio; `public.options_trades`; `public.uoa_events`; NET GEX; three `skills/*/options_flow.md` sentences |
| Platform-freeze fix | `platform-freeze-fix-plan-2026-09-18.md` | Plan complete, review closed at two rounds, CONTRACT unfrozen: "This plan is not applied. The operator decides." (`:4`, `:46-54`, observed). Phase A item 1 is in the tree anyway (10a). Item 2's test, `tests/test_compose_rollout_flags.py` (`:139`), greps zero for `RITHMIC_CONTRACT_OVERRIDE`; `push_disagreement` and `days_until_roll_for` grep zero in `src`; `scripts/ws_churn_sampler.ps1` is absent (measured) | A: the ES and NQ pins, a pin-format test and a recreate runbook. B: expiry made loud on all three products, with `contract.days_to_expiry` (CRITICAL) and `contract.push_disagreement` (WARNING) every monitoring cycle and a per-rule cooldown. C: `RollGate` also rolls on a calendar deadline, ES and NQ only, then a runbook removes their pins; GC keeps its pin. D: WebSocket disconnect logging, the browser's close code and `wasClean`, a `longtask` observer and `scripts/ws_churn_sampler.ps1` | Contract selection and roll; the Monitoring topic; WebSocket server logs and the browser worker |
| Range presets in market time | `range-presets-market-time-2026-09-21.md` | Plan written, not implemented, CONTRACT unfrozen; waits on the operator's D-RP1 to D-RP3 (`:5`, `:24-27`, `:36`, observed). No `tradingCalendar` file under `frontend/src` (measured) | HELLO carries `product.market_hours`; `RangePicker` reads it off `ProductContext`; 1D, 3D, 1W, 1M and 3M become 1, 3, 5, 21 and 63 sessions, with `end` clamped to the last close; with no calendar the presets are disabled. The DST straddle is implemented as elapsed time and stays open (`:28-32`) | Every date-range picker, which is one component, `RangePicker.tsx` (`options-bugs-2026-09-18.md:44-45`) |
| Placement path for mech signals | `placement-path-parse-plan.md` | Plan complete at revision 1, 2026-09-07 (observed). Not in code: `_init_placement_path` returns when no zone parses (`ai/orchestrator.py:4277-4279`, mechanism) | D1: a point zone from `signal["entry_price"]` as the fallback | `placement_path` telemetry, absent wherever the reply has no zone |
| AI prompt refresh | `ai-prompt-refresh-2026-09-06.md` | Taken as recommended on 2026-09-07 (`operator-rulings.md:4741-4744`, observed), but the file's STATUS, which the ruling names as a destination (`:4759-4762`), still reads "awaiting the operator's decisions" (`:14`). No `work-inventory.md` row names it (grep zero, measured), and the ruling writes that row "when the plan is written", so no implementation plan exists (inference) | A1 to A6 code-side, A6 (feed age) first as its own plan; B1 to B21 prompt numerics; C1 to C9 doctrine (`docs/ai-prompt-refresh/2026-09-06/findings.md` section 5) | Prompts and skills of the daily and weekly LLM briefs |

### 10d. Halted, parked, pinned or held

| Feature | Plan | Status (evidence) | What it adds | Live feature it changes |
|---|---|---|---|---|
| Candles specialist | `candlestick-specialist-plan.md` (research contract `candlestick-specialist-2026-09-21.md`, closed) | HALTED by the operator; revision 2 frozen 2026-09-22 (`:21`); step A1 committed as `92223a2b` on the held branch `candles-specialist`; nothing running (`:6`, `:12-15`, observed) | A seventh specialist, `candles`, on a new candle model under `indicators/candles/`. It votes: the fourth key in `fusion._DIM_OF_KEY`, whose bias is the lean of the latest closed 30m candle. It denies: a new hard gate H12 refuses a LONG whose latest closed 15m candle is `SELLERS_IN_CONTROL` and a SHORT whose is `BUYERS_IN_CONTROL` (`:25-31`) | The specialist roster, the fusion tally and the emission gates (section 9) |
| ATR heal-blackout fix (item 12) | `atr-null-daytime-2026-09-11.md` with `bar-source-label-flip-2026-09-10.md` | DIAGNOSED; PARKED 2026-09-14 with a trigger of the next weekend deploy window after the 2026-09-19/20 weekly review (`:13-16`); the same day's correction says item 12 "is not shown to end the blackouts", so the fix waits on the operator (`:9-10`, `:17-18`, observed) | `_persist_closed` stops stamping `history` on bars the live path delivered. Red test: an ATR that survives `seed_from_db_and_heal` | ATR and the volatility floor (sections 6 and 12): the flip blinds the live-only ATR for 3h45m after every bar heal, "which is about 40% of all signal attempts carrying no `atr_points`" (`bar-source-label-flip-2026-09-10.md:6-8`, observed) |
| Host-down page (D563's alerting half) | `d563-autoheal-alert-2026-09-13.md` | PINNED 2026-09-14 with no trigger (observed) | A Telegram page once per outage past a threshold, and a recovery notice | The Monitoring topic |
| Heatmap continuity: HC1b stage 3 and HC2 | `heatmap-continuity-2026-09-07.md` | Stages 1 and 2 (`f29cf000`, `14a5c624`) are ancestors of the deploy commits `4bff57c6` and `7d3fe6ae` (measured). Stage 3 and HC2 (accepted, unstarted) wait on the OPEN gates; LAST UPDATED 2026-09-09 (`:1-2`, observed) | Stage 3 chooses `f` from stage 2's distribution; HC2 is the pixel-interval rewrite (`todo.md:41`) | Greyed (diverged) heatmap columns |
| WSS compression (D591) | `feed-lag-2026-09-22.md` | Designed, not built; held until the RTH-peak discriminator has run (`:100`; `docs/work-inventory.md:604`; observed) | permessage-deflate on the bridge's Rithmic sockets behind an env flag that defaults off. Not measured: whether Rithmic's gateway negotiates it at all | Feed lag on every product |

### 10e. Measurements that decide features

| Feature | Plan | Status (evidence) | What it adds | Live feature it changes |
|---|---|---|---|---|
| Edge confirmation | `edge-confirmation-2026-09-23.md` | Frozen 2026-09-23 (`:21`). Its implementation leg waits for the Go quota, refused at 09:16:40Z and 09:50:30Z, and must land before the 2026-10-03 review (`:151-165`, observed) | Scores the 15 round-two candidates on sessions from 2026-09-24, at 16 and 32 sessions, against a Bonferroni bar `t.isf(0.05/30, sessions-1)` (`:3-8`, `:73-77`); a read-only `scripts/confirm_state_candidates.py` (`:25`) | None; the verdict goes to D597 and DE-76 (`:37`) |
| Edge screens, rounds one and two | `edge-screen-2026-09-22.md`, `edge-screen-round-two-2026-09-23.md` | Closed; round two red `44d3ed02`, green `f2afe831` (observed) | Round one: no state shows a wide split (D595). Round two: 15 discovery passes and 0 promoted, against a chance expectation of 1.05, so candidates only (`edge-screen-round-two-2026-09-23.md:166-167`) | None |

**Shipped since 2026-09-01 and described by the live sections** (observed unless marked): the mech
calendar, opex and DTE block (`mech-calendar-opex-2026-09-07.md`, image built 2026-09-14T15:53:45Z;
section 7); the Q1 and Q2 build (`signal-q1q2-plan-2026-09-06.md`, D519 and D520); D548, geometry
rejected when the min-T1 floor binds (deployed 2026-09-12); episode instrumentation (deployed
2026-09-01 at `5f29deb4`); the feed-latency regression fix (deployed 2026-09-14); the COB regime
badge and its follow-ups (deployed 2026-09-04); D557, heatmap price per row (deployed 2026-09-12);
heatmap range and colour (D521); heatmap zoom bins (`e7c7ec3f`); D555 candle casing and the tape
columns (their commits are ancestors of `4bff57c6`, measured; D555 option C stays open); the
follow-through star removal; D565 (`0afe7886`, in `7d3fe6ae` and not in `4bff57c6`, measured),
inert under D581; D573, the tracker crossing stops and targets on every print (merged
`6bab4e30`, an ancestor of `7d3fe6ae`, measured).

**Not features:** diagnoses, reviews, deploy records and process files, such as `absence-checks`
(awaiting the operator's read), `nq-options-poll-thin` (cause open), `resource-review` (applying),
`usage-close` (running), `work-convergence` (D564), `llm-compare`, `closed-market-filter-census`,
the weekly signal reviews and the mech-calendar step reviews. `intel-app-design-2026-09-01.md`
(mockup delivered, awaiting the operator's read) and `tower-design-2026-09-11.md` are Tower's own
design, which is leg 1's.

**Outside the bound:** ten open plans dated before 2026-09-01 have no commit since then (measured,
`git log --since=2026-09-01`), among them `resting-column-window-and-cap-plan.md` (planned),
`resting-column-display-floor-plan.md` (built, not deployed), `fix-b-bar-axis-rebase-2026-08-20.md`
(built, not deployed), `news-mark-plan.md` (deploy deferred 2026-08-31) and
`signal-redesign-implementation-plan-2026-08-22.md` (awaiting the operator, `:8466`). Their
STATUS lines may be stale.

**`docs/work-inventory.md` open rows:** 64 DE rows (`^\| \*\*DE-\d+`, measured) are deferred
evaluations with triggers, not plans. The EXECUTION ORDER at `:955` was set 2026-07-25 and its
phases predate the bound. D591, D592, D594 and D597 are covered through their plans above.

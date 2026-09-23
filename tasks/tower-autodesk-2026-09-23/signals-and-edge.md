# Automated desk: the signal pipeline, its measured edge, and the setup mapping

## STATUS

- **STATUS:** in progress. Research leg for the Tower automated-desk design. Read-only: no source,
  config or database edit, no commit. Re-dispatch 2 took over at 2026-09-23T13:08:49Z (the first
  agent died at the usage limit); it follows `briefs.md` "Re-dispatch 2" and the Leg 2 addendum.
- **LAST UPDATED:** 2026-09-23T13:52:24Z (pasted from `(Get-Date).ToUniversalTime().ToString('o')`).
- **BASE:** cite lines against `cf56b9b4`. `git diff --stat 799ac32b cf56b9b4` touches only `tasks/`,
  and `git status --short -- src config scripts skills` is empty, so the working copy of those trees
  is `cf56b9b4` (measured 2026-09-23T13:08Z).
- **DONE:**
  - Read in full or in the cited ranges: `src/booksmart/ai/mech_dimensions.py` (1067 lines),
    `src/booksmart/ai/specialists/fusion.py:1-430`, `src/booksmart/ai/mech_directive.py:290-924`,
    `src/booksmart/ai/orchestrator.py:1300-1890` and `:3600-4060`, `src/booksmart/signals/trigger.py`,
    `src/booksmart/signals/emission.py:20-573`, `src/booksmart/signals/episode_emission.py:1-210`,
    `src/booksmart/episodes/ledger.py:1-300`, `src/booksmart/signals/construction.py:1-70` and
    `:505-795`, `src/booksmart/indicators/delta/reward.py`, `indicators/delta/tracker.py:155-214`,
    `ai/prompt_builder.py:2016-2045`, `core/models.py:103-114`, the three `config/profiles/*.yaml`
    and the `reward_floors` and `episodes` blocks of the three templates,
    `tasks/plan-geometry-2026-09-22.md`, `tasks/operator-rulings.md:7336-8142`,
    `tasks/ba-vote-off-2026-09-22.md` (STATUS and OPEN), `docs/work-inventory.md` rows D581, D582, D589.
  - Probed the three running product containers for the effective ledger config (section 0).
  - Sections written: 0, Part 1 (1.1 to 1.9, geometry and outcomes still thin), Part 2 draft.
  - Re-dispatch 2 (2026-09-23T13:15Z): read `signals/geometry.py:355-546`, `signals/outcomes.py`,
    `core/booksmart_data_models.py:55-150` and `:380-560`, `orchestrator.py:505-524` and `:4125-4250`,
    `signals/path_metrics.py:1-140`, `signals/episode_emission.py` (whole), `signals/signal_code.py`
    (grep), `ai/mech_inputs.py:90-131` and `:410-541`, `options/uoa/signal_provider.py:1-260`,
    `options/uoa/detector.py:1-130`, `indicators/absorption/flow_absorption.py:1-140`,
    `episodes/detectors/loading.py:1-120`, `episodes/detectors/stop_run_reclaim.py:1-90`,
    `indicators/liquidity/level_reaction.py:1-92`, `indicators/delta/price_regime.py`, `main.py:1560-1700`.
    Filled 1.6 and 1.10, added 1.11 (two families and the label).
  - Re-dispatch 2, second context (to 2026-09-23T13:52Z): read the detector heads (`break_accept`,
    `flow_absorption`, `level_resolution`, `stop_run_reclaim`, `loading`, `clusterer`),
    `indicators/delta/vol_regime.py`, `signals/regime_transitions.py:76-89`, `signals/construction.py`
    (vocabulary, VALUE_REJECT recipe, value-edge collector), `signals/attempts.py`, the heads of the nine
    `scripts/score_*.py` and `signal_review_dossiers.py`, ledger 8.60 to 8.70 in
    `docs/market-dynamics-ledger.md`, and the Part 2 anchors in `tasks/signal-diagnosis-2026-09-20.md`,
    `docs/signal-review/2026-09-20/`, `tasks/dimension-edge-results.md`,
    `tasks/state-expectancy-results.md`, `tasks/edge-confirmation-2026-09-23.md`.
  - Ran read-only `psql` through the Leg 4 route (`docker compose --env-file .env.prod -p booksmart exec
    -T timescaledb psql ...`; the file is named, never opened): row counts, per-product coverage and
    latest row for every Part 3 table; the hypertable and compression catalog; the effective ledger
    half-life on `ledger_gate_decisions`; `cumulative_delta` state counts since 09-01. Every query was a
    `select`; nothing was written.
  - Decoded three `booksmart_data.signal_attempts.context_payload` rows (the latest GC and ES, and one
    early ES) with a read-only script in the session scratchpad (`decode_ctx.py`: base64, gunzip,
    print the key names and the 10m and 15m delta fields). Payloads came out through `psql -At`
    `select encode(context_payload, 'base64')` into scratchpad files. This went beyond a count; it is
    recorded here so the step is visible. No secret is in the payload.
  - `git log -S` on `excursion_started_at` (added `a7f86e24`, 2026-08-03) and `window_fill_pct`
    (present since the initial commit; `7b1215d5` of 07-28 made it a coverage measure, D108).
- **NEXT:** correct the 1.9 thresholds row; replace the Part 2 draft; write Part 3; mark complete.
- **DECIDED:** cite against `cf56b9b4` (supersedes the first agent's `799ac32b`; identical for `src/`).
  Setups are mapped onto what exists; nothing here proposes code.
- **OPEN:** section 0's production finding is the operator's (D589's C1 and Q1 were never answered).

## 0. Production finding, read first

**The D581 change that D589 held for an operator decision is live in all three products.** It shipped
inside the two deploys of 2026-09-23, which were built for other work.

| What | Evidence | Label |
|---|---|---|
| D589 held D581's deploy until the operator answered C1 and Q1 | `docs/work-inventory.md:606`, "C1 and Q1 are the operator's and the deploy is held" | observed |
| No later ruling answers C1 or Q1 | `grep "ba-vote\|BREAK_ACCEPT\|break-accept\|break-and-accept" tasks/operator-rulings.md` returns nothing after `:7403` (the 2026-09-22 ruling that started the task) | observed |
| The running images now carry the field, defaulting to False | `docker exec <c> python -c "...fields(LedgerConfig)..."` on `booksmart-booksmart-1`, `-es-1`, `-nq-1` (created 2026-09-23 09:48:25Z) prints `True False True False` (field present, `file_break_accept` False, fade True, class `emission_enabled` False) | measured, 2026-09-23 |
| The effective per-product config is the same | `load_episodes_config(load_template(<template>))` in each container: GC `True 0.36 True False 3`, ES `True 0.4 True False 3`, NQ `True 0.32 True False 3` (emission on, threshold, fade on, **filing off**, 3 per session) | measured, 2026-09-23 |
| On 2026-09-22 the images had no such field | `docs/work-inventory.md:606`, "all three images still read guard=False fade=True w=0.1" | observed |
| Why the deploy gates missed it | `git log --since="2026-09-22T11:36:47Z" -- src/booksmart/episodes` returns **nothing**. The change `76bbc7f6` is dated 11:34:26Z, two minutes before the 09-22 image, and reached `main` through the merge `d138f098` at 12:00:45Z. A `--since` filter on commit date cannot see a branch commit dated before the image and merged after it. The 08:20Z gate for D596 counted "8 commits ... none of them changes live behaviour except `12d05717` and `bb43882d`" (`tasks/brief-model-flash-switch-2026-09-23.md:49-51`) | measured (git), mechanism |

**What that arm does, as D589 measured it on 2026-09-22 (gate level, 60 minutes, with-side against the
local control):** arm (a), production before, scored -0.01 T3 (z -0.1) on 530 emits; arm (b), what now
runs, scored -0.30 T3 (z -3.0) on 288. The 301 emits (b) removes scored **+0.30 (z +3.2) on 270**, the
294 it keeps scored -0.32 (z -3.0). Gate emits fall GC 49 to 3, ES 459 to 311, NQ 87 to 10
(`docs/work-inventory.md:606`; observed, their measurement). So the one group in the platform that
beats its control at the gate is the one that stopped emitting today.

**The query that would refute this:** if the templates set `file_break_accept: true`, the effective
config would print True. `grep file_break_accept config/templates` returns nothing, and the
`load_episodes_config` probe above reads the templates as the running process does.

**Not decided here.** D589 frames it as the operator's call: (a) restore filing, (b) keep what now runs,
(c) the narrower guard. The restore is one default flip in `episodes/ledger.py:99` plus its inverted
guard test, or `file_break_accept: true` in the three `episodes:` blocks, which sit on the live `config/`
mount and take effect at the next process start. Either is a product change and needs a go in words.

## Part 1. The pipeline as built

Revision: `src/` at `799ac32b` (2026-09-23T12:23:58+02:00). `git diff --stat 028df6e5 799ac32b`
touches only two `tasks/` files, and later commits are `tasks/` only (measured).

### 1.1 One signal cycle, in order

| Step | Where | What happens | Label |
|---|---|---|---|
| Context | `ai/orchestrator.py:1300-1320` | The cycle context `ctx` is built | observed |
| Trigger string | `orchestrator.py:1320` | `extract_trigger(ctx, squeeze_watch)` builds an annotation. It never gates (1.8) | observed |
| Directive | `orchestrator.py:1401` | `mech_produced = self._mech_candidate_enabled and brief_producer == "mech"` | observed |
| Mech candidate | `orchestrator.py:1411-1424` | `_build_mech_candidate` turns the directive into a signal, provider `mech`, model `mech-directive-v1` | observed |
| LLM micro path | `orchestrator.py:1425-1455` | The else-branch, when the brief is not mech-produced | observed |
| Target clamp | `orchestrator.py:1460`, `:4012` | Targets at or inside a tier A or B block are pulled to its front-run price | observed |
| Veto | `orchestrator.py:1475` | The pre-trade veto is retired for mech candidates | observed |
| NO_SIGNAL | `orchestrator.py:1528-1542` | Recorded as an attempt | observed |
| Emission decision | `orchestrator.py:1544-1557`, `signals/emission.py:336` | `_decide_emission_safely` then `decide_emission`. Blocks only in `enforce` | observed |
| Enforce branch | `orchestrator.py:1628-1719` | Code owns the tier; a re-tier that moves the cap re-runs geometry and re-decides | observed |
| Shadow branch | `orchestrator.py:1720-1733` | Logs `EMISSION-DIVERGENCE` and emits anyway | observed |
| Store | `orchestrator.py:1738-1762` | Signal code, provenance, `status` ACTIVE | observed |
| UOA | `orchestrator.py:1764-1768` | `uoa_bias` and `uoa_confidence` from a 5-minute directional summary, attached as fields only | observed |
| Cooldown | `orchestrator.py:1770-1797` | Same-direction suppression, recorded as a suppressed EMITTED attempt | observed |
| Reversal label | `orchestrator.py:1802-1811` | Opposing a live position labels the signal and invalidates the prior side | observed |
| Publish and record | `orchestrator.py:1823-1863` | `SignalGenerated`, then `signal["trigger"] = signal_trigger` and the EMITTED attempt | observed |

**Modes in production (the `config/profiles` live mount):** GC runs `emission_decision: enforce`,
ES and NQ run `shadow`; all three run `archetype_construction: shadow`
(`config/profiles/gc.yaml:22-23`, `es-draft.yaml:25-26`, `nq-draft.yaml:25-26`; observed). So on ES and
NQ every mech candidate that survives its own gates and geometry is emitted, and the H1 to H4, B1 and
score floor are recorded but do not block. On GC they block.

### 1.2 The six dimension classifiers

`classify_panel_findings` always fills all six keys; a missing one becomes a DEFER with
`failure_class` `classifier_error` or `no_own_input` (`ai/mech_dimensions.py:1041-1067`). A DEFER is
bias NEUTRAL, `DEFER_STATE`, `degraded=True`.

| Dimension | Function | Directional states (bias) | Neutral states | DEFER classes | Label |
|---|---|---|---|---|---|
| svi | `mech_dimensions.py:139-234` | TRENDING_LONG/SHORT, DRIFT_LONG/SHORT (identity map of `flow_regime`) | ABSORBING, CHOPPY, NEUTRAL | `stale_clock`, `warmup`, `unmapped_regime` | observed |
| cumulative_delta | `:309-377` | TRENDING (rewarded > unrewarded), UNREWARDED; bias = majority delta sign of the driving timeframes | DIVERGENT (any timeframe), BALANCED (only below-floor rows) | `reward_check_unavailable` | observed |
| liquidity | `:571-666` | ABSORPTION_WALL (SUPPORT LONG, RESISTANCE SHORT), CONTINUATION (break direction), BREAKOUT (pull and stack agree) | BREAKOUT from `BREAKOUT_IMMINENT` (NEUTRAL), TWO_SIDED | `book_regime_unknown` | observed |
| options | `:738-794` | CONTINUATION when regime MOMENTUM and \|wall_gravity\| == 1.0; bias from `hedging_pressure.direction` | BALANCE; REVERSAL is unreachable | five, including `hedging_data_stale` | observed |
| large_trades | `:854-941` | CONTINUATION (latest print broke an opposing level and follow-through fired), ABSORBED (HELD, bias inverted) | NEUTRAL (no alerts), TWO_SIDED; CLIMAX is unreachable | four | observed |
| volume_profile | `:953-983` | none | none | always `developing_va_disabled` or `developing_va_unimplemented` | observed |

### 1.3 Fusion and the panel

| Piece | Where | Rule | Label |
|---|---|---|---|
| Flow duo | `ai/specialists/fusion.py:28` | `_FLOW_LEGS = ("svi","cumulative_delta")` cast ONE vote | observed |
| Dimension names | `fusion.py:33-37` | liquidity BOOK-LIQUIDITY, options OPTIONS/GAMMA, large_trades LARGE-PRINTS | observed |
| Weights | `fusion.py:368` | every dimension weight is 1.0 | observed |
| Tally | `fusion.py:379-390` | long and short sums; `dimensions_aligned = floor(max(long, short))`, at most 4 | observed |
| Counter-states | `fusion.py:75-78` | svi ABSORBING and cumulative_delta DIVERGENT | observed |
| Flow vote | `fusion.py:205-275` | degraded or missing SVI is WARMING (0); degraded CVD is INCONCLUSIVE; a healthy NEUTRAL leg abstains; COHERENT when every non-zero sign agrees and no counter-state; opposite signs INTERNAL_DISAGREE; EMERGING is off in production (D435) | observed |
| Shared level | `fusion.py:298-326` | observable only, no vote | observed |

The panel is therefore at most four votes: flow, book liquidity, options and large prints. Volume
profile never votes (1.2).

### 1.4 The directive: regime, bias, conviction

`synthesize_directive` in `ai/mech_directive.py`. Inputs are `SynthInputs` (`:298-335`): the tally,
flow agreement, findings, price, VAH, VAL, POC, `svi_pressure_price_divergence`, absorption and sweep
events, options regime and walls, calendar, `trend_1h`, `trend_30m`, `vol_30m`. `value_reject_active`
is a field that the function does not read in the range read (observed).

| Rule | Condition | Effect |
|---|---|---|
| R1 | COHERENT flow into a HELD absorption within 3 grid steps, age at most 1800 s | WAIT |
| R2 | An ABSORPTION_WALL finding near price that was not eaten (BROKEN or sweep within 900 s) | WAIT; suspended by archetype D |
| R3 | `svi_pressure_price_divergence`, or svi ABSORBING, or delta DIVERGENT | WAIT unless a reversal candidate |
| R4 | INTERNAL_DISAGREE and fewer than 2 dimensions | WAIT |
| R5 | options MEAN_REVERSION and flow pointing away from the nearer wall | conviction down one tier, p -0.05 |
| R6 | svi CHOPPY, or price within 0.25 of the VA width from POC inside value with no trend label | WAIT |
| R7 | a sweep within 600 s, large_trades in {NEUTRAL, TWO_SIDED, ABSORBED, None}, liquidity BREAKOUT | cap WEAK, block continuation |
| R8 | price beyond VA by more than one VA width | WAIT unless the trend carries it or a reversal candidate |

Reversal gate (`mech_directive.py:462-506`): `rev_count` counts svi ABSORBING, delta DIVERGENT, large
ABSORBED or CLIMAX and liquidity ABSORPTION_WALL; the prevailing trend `pt` is `trend_1h`, else
`trend_30m`. A reversal candidate needs a directional dominant side, `rev_count >= 1`, `pt` opposing,
and no lone leg carrying the dominant side.

Regime cascade (`_select_regime`, `:859-915`, first match): REVERSAL_TOP or REVERSAL_BOTTOM;
CONTINUATION_UP or DOWN (no R7, matching dominant side, COHERENT, svi TRENDING or DRIFT on the same
side, no raw R3, `pt` not opposing); COILING (vol_30m QUIET, inside VA, svi NEUTRAL or DRIFT);
BALANCE. Any WAIT-class rule forces BALANCE first. Bias is LONG for CONTINUATION_UP and
REVERSAL_BOTTOM, SHORT for CONTINUATION_DOWN and REVERSAL_TOP, else NEUTRAL.

Conviction: n is the dimensions on the bias side. WAIT if a WAIT-class rule fired or n = 0; STRONG
n >= 3; MODERATE n = 2; else WEAK; then R5 and R7. `base_p` is .65, .55, .40, .30 by conviction, +.05
for COHERENT, +.05 for n >= 4, -.05 for R5 or R7, clamped to [.30, .75].

### 1.5 The mech candidate and its gates

`_build_mech_candidate`, `orchestrator.py:3620-3740`. `_CONVICTION_TIER` maps STRONG HIGH, MODERATE
MEDIUM, WEAK LOW. Gates in order:

| Gate | Fires when | Label |
|---|---|---|
| MECH_NO_DIRECTIVE | brief malformed, or conviction outside the vocabulary | observed |
| MECH_BIAS_INVALID | `bias_status` is not HOLDS | observed |
| MECH_WAIT | bias not LONG or SHORT, or no tier | observed |
| MECH_POSITION_OPEN | a live position on the same side (the opposite side emits with a warning) | observed |
| NO_MECHANICAL_STOP | `_apply_mechanical_geometry` returns False | observed |

Entry is the live price, `bias_tracker.current_price_from_context(context)` (`:3732`). **There is no
entry condition beyond "the directive is directional right now".** A signal fires at market on the
cycle where the regime is CONTINUATION or REVERSAL and conviction is not WAIT (mechanism).

### 1.6 Geometry

`_apply_mechanical_geometry`, `orchestrator.py:3883-3990`, is the sole writer of stop and targets.
It calls `plan_trade_geometry` (`signals/geometry.py:462`) with the entry, the tier, locked params,
`structural_levels(ctx, params)`, `_recipe_stops` (the construction menu's `required_stop` for every
offered candidate on the SAME direction, `orchestrator.py:3860-3881`) and the ATR. Targets are 1R,
2R, 3R (`TARGET_R_MULTIPLES`, `geometry.py:49`); ATR stop multiple 1.5 and floor 0.5 on 15-minute
buckets, period 14 (`geometry.py:32-46`). A tier-cap breach is recorded as `stop_cap_exceeded`, not
declined (`orchestrator.py:3890-3893`, `:3976-3984`).

| Step | Rule | Where | Label |
|---|---|---|---|
| Stop ladder | strict priority: `recipe` (a menu candidate's `required_stop`, already buffered), then `structure` (nearest opposing canonical level pushed `stop_buffer_ticks` away), then `atr` (1.5 ATR from entry); nearest-to-entry first inside the first two | `geometry.py:387-438` | observed |
| Viability | a candidate under 1 tick of risk, or under the floor of 0.5 ATR, is dropped; no ATR means no floor (fails open) | `:498-519` | observed |
| Cap | only LOW is capped (`low_risk_cap_ticks`: GC 5, ES 2, NQ 12); a blank tier counts as LOW; MEDIUM and HIGH are uncapped | `:364-372`, `construction.py:67-112` | observed |
| Choice | two passes: the first viable candidate inside the cap, else the first viable one, flagged `cap_exceeded`. The cap never widens or tightens a stop (D447) | `:524-544` | observed |
| Targets | R-multiples of the chosen stop distance; T1 floored at `min_t1_ticks` (GC 30, ES 10, NQ 75 ticks) and each later target at least 1R past the previous | `:441-459` | observed |
| None | only when no stop source lands at least one tick beyond structure and clear of the floor | `:474-479`, `:521-522` | observed |

So a signal's stop is set by whichever structure sits nearest behind the entry, not by the setup that
fired it: the mech candidate carries no setup, so no setup-specific invalidation exists (mechanism).
The recipe stops come from the construction menu, whose recipes are already a named-setup taxonomy
(`construction.py:35-55`); `selected_recipe_id` is recorded in the assessment (`construction.py:300`,
`:327`, `:1648`) but, with `archetype_construction: shadow`, it does not choose the geometry (observed).

### 1.7 The emission decision

`decide_emission`, `signals/emission.py:336-573`.

| Part | Rule | Where |
|---|---|---|
| H1 | plan incomplete | `:366-371` |
| H2 | no live price, or stop already breached | `:382-393` |
| H3 | entry farther than `entry_distance_pts` from live | `:395-400` |
| H4 | direction order, risk under one tick, risk under `min_t1_ticks`, non-monotone targets | `:203-233`, `:402-409` |
| B1 | veto fired with at least 3 opposed and at most 1 aligned | `:411-421` |
| E1 | `w_dim` x (aligned - opposed) from the panel | `:342-346` |
| E3 | brief support: 2.0 x conviction multiplier (STRONG 1.0, MODERATE 0.75, WEAK 0.5) when the brief side matches | `:426-438` |
| E4 | declared tier 1.0, 0.5, 0.25 when explicit | `:440-444` |
| P1 | veto opposition, 0 when the veto did not fire (always, for mech) | `:446-454` |
| P2 | T1 risk-reward under 1.0 or 0.6 | `:456-466` |
| TRANSITION_ALIGN | +1 or -1 for an aligned price onset or reversal | `:468-476` |
| Reserved | `FRESH_FLOW` and `UOA_CONFIRM` are always 0.0 | `:517-520` |
| H5 to H11, P3, P4 | construction gates and penalties; fold in only under `enforce` construction, which no product runs | `:480-509` |
| Floor and tiers | emit when no gate fails and net >= 2.5; HIGH >= 6.5, MEDIUM >= 4.0; capped LOW at <= 1 aligned, MEDIUM at <= 3 | `:115-121`, `:530-542` |

**E1 and E3 both re-read the dimension count** (E3's multiplier is the conviction, which is the count),
so on GC the score is a second function of the same tally rather than independent evidence
(mechanism).

### 1.8 The trigger string is an annotation

`extract_trigger` (`signals/trigger.py:50-92`) returns up to 3 event tokens joined, else the top 2
extremes: `SVI_REGIME:TRENDING_*` or `ABSORBING`; `SVI_PRESSURE` at \|p\| >= 0.25;
`ABSORPTION_BROKEN` within 300 s and `ABSORPTION_HELD` by persistence; `S1_REVERSAL`, `S3_TRAP`,
`S2_BREAK`, `VALUE_REJECT` from a `*_CONFIRMED` within 300 s; `LARGE_TRADE:side:size`;
`STACKING_AT_LEVEL`, `PULLING_AT_LEVEL`; `SQUEEZE_SETUP`. It is used only as `trigger=` on attempt
records and as `signal["trigger"]` (`orchestrator.py:1539`, `1591`, `1658`, `1700`, `1782`, `1844`,
`1855`, `1887`; observed by grep). **Nothing reads it to decide.**

### 1.9 The second pipeline: episodes and the bias ledger (EP signals)

| Piece | Where | What | Label |
|---|---|---|---|
| Ledger | `episodes/ledger.py:1-19` | "a per-product long case and short case, each an evidence score that resolved episodes move and time decays" | observed |
| Episode types | `ledger.py:39-46` | STOP_RUN_RECLAIM, BREAK_ACCEPT, FLOW_ABSORPTION, LOADING_AGGRESSIVE, LOADING_PASSIVE, LEVEL_RESOLUTION | observed |
| Priors | `ledger.py:60-85` | code defaults: half-life 1800 s, fresh window 900 s, weights .10/.10/.08/.08/.05/.08, 3 emissions per session; all "stated priors, not measurements" (`:7-9`). **Production overrides the half-life to 3600 s** (next row) | observed |
| Emission rule | `ledger.py:243-283` | conviction at or above threshold AND a fresh, unspent confirming episode | observed |
| Thresholds | `config/templates/gc-default.yaml:152-155`, `es-draft.yaml:184-187`, `nq-draft.yaml:192-195` | armed on all three, threshold GC .36, ES .40, NQ .32 (p99 of each product's conviction, D464); each block sets `decay_half_life_s: 3600.0`, "was the 1800.0 default" | observed |
| Half-life in force | `public.ledger_gate_decisions` | every one of the 3,466 gate rows from 2026-09-01T23:01Z to 13:52Z today records `decay_half_life_s` 3600 and `freshness_window_s` 900 (`select decay_half_life_s, freshness_window_s, count(*) ... where at >= '2026-09-01' group by 1,2`) | measured, 2026-09-23 |
| EP payload | `signals/episode_emission.py:91-116` | side, LOW tier, `trigger` = confirming episode type, `episode_type`, level price; **no entry, stop or targets** (`:54-57`) | observed |

This pipeline already does what the automated desk asks for in one respect: every EP signal carries
its setup name (`episode_type`) and is scored per type (Part 2).

### 1.10 Where outcomes are recorded

Tables: `booksmart_data.signals` (`core/booksmart_data_models.py:60`), `signal_attempts` (`:101`),
`signal_events` (`:503`), `level_reactions` (`:391`), `uoa_alerts` (`:619`); `public.absorption_events`
(`core/models.py:45`), `sweep_events` (`:80`), `pattern_episodes` (`:279`), `large_trade_alerts` (`:616`),
`large_trade_followthroughs` (`:628`).

| Record | Columns that matter | Written by | Label |
|---|---|---|---|
| `booksmart_data.signals` | `instrument`, `signal_type`, `confidence`, `trigger` (Text), `signal_code`, `payload` (JSONB), `generated_at`. **No outcome column.** | `signals/repository.py:41-67` `save_signal` | observed |
| `booksmart_data.signal_events` | `ts`, `signal_id` (joins `signals.signal_code`), `update_type` (CONFIRMATION, INVALIDATION, TARGET_HIT, STOP_HIT, REVERSED), `target_index` (0-based: T1 = 0), `confidence` | `main.py:1687-1700` on every `SignalUpdated`; hits come from `check_signal_levels` (`orchestrator.py:4128-4240`) | observed |
| `signals.payload.placement_path` | activation price, MFE and MAE, first-cross time per target, one terminal reason (STOP_HIT, TARGET_LADDER_COMPLETE, INVALIDATION, REVERSED, HORIZON_60M, ENTRY_NOT_TOUCHED), 60-minute horizon | `signals/path_metrics.py:1-45`, active whenever construction is not `legacy` (`orchestrator.py:509-516`), so on all three | observed |
| `booksmart_data.signal_attempts` | `outcome`, `failed_gate`, `trigger`, `decision_json` (the emission score), `atr_points`, `atr_reason` | `signals/attempts.py` | observed |

Lifecycle rules (`orchestrator.py:4128-4240`): every trade print is checked; the stop is evaluated
first and wins a tie on the same print; each target publishes one TARGET_HIT; the signal CLOSES when
every target is hit. **The stop never moves after T1**, so a T1-then-stop signal records both events
(mechanism). The weekly review's "right" is TARGET_HIT with `target_index >= 1` (memory
`signals-mean-post-sprint-only`, consistent with `formatters.py:633` rendering `T{target_index + 1}`).
The diagnosis scorer ignores this live lifecycle and re-scores on `minute_bars` from the emission
minute (`from-signal-diagnosis-session.md` §2, design rule 2).

### 1.11 Two production signal families, and where a setup label can ride

| | Mech (code `DDMMYY` + session + sequence, no prefix) | EP (the same code prefixed `EP`, `signals/signal_code.py:24`, filtered out of real-signal readers by `not_episode_code_sql`, `:27-33`) |
|---|---|---|
| Trigger | the 10-minute slot loop, `signal_interval_seconds: 600` (`config.py:224`), re-reading the hourly directive at the live price (`main.py:5763-5902`) | event-driven: `EpisodeArmed` on the bus, subscribed by `EpisodeEmissionService.on_armed` (`signals/episode_emission.py:272-336`) |
| Decision | directive bias and conviction, then geometry and `decide_emission` (1.4 to 1.7) | ledger conviction at or above threshold plus a fresh confirming episode (`episodes/ledger.py:243-283`) |
| Geometry | entry, stop, three targets | **none**: side and `level_price` only (`episode_emission.py:54-57`) |
| Stored in | `booksmart_data.signals` via `save_signal`, after `SignalGenerated` (`orchestrator.py:1823-1863`, `main.py:870-919`) | the same table via the same `save_signal`, before any send (`episode_emission.py:302`) |
| `signals.trigger` | the `extract_trigger` annotation string (1.8) | the confirming episode type (`episode_emission.py:104`) |
| Setup label in `payload` | none | `episode_type`, `confirming_at` (the join key into `public.pattern_episodes`), `confirming_side`, `conviction` (`:105-114`) |
| Outcomes | `signal_events` lifecycle plus `placement_path` | **none live**: no `status` key, so `load_active_signals` never rehydrates it and no level check runs (`:94-97`); scored offline from `pattern_episodes` and `minute_bars` |
| Attempts | every cycle in `signal_attempts` | no attempt row |

(observed, all rows.) **A setup label needs no schema change.** `signals.trigger` is free Text and
`payload` is JSONB, and EP already uses both for exactly this (`trigger` = `episode_type` = the
setup). For the mech family the label would replace or sit beside the annotation in `trigger`, and
the natural key into `payload` is the precedent's own name, `episode_type`, or a sibling such as
`setup`. What a label cannot do by itself is carry the setup's trigger inputs: those must be written
into `payload` at emission, because several are persisted nowhere else (`window_fill_pct`, and `raw`
on the `cumulative_delta` findings; `from-signal-diagnosis-session.md` §3 and §5).

## Part 2. Measured edge (draft; line anchors are verified in the next pass)

| Test | Result | n | Source | Label |
|---|---|---|---|---|
| Round one: each directional dimension state against its local control, 15 and 60 min | no state beats its control | per state | D595, `docs/market-dynamics-ledger.md` 8.69 | observed |
| Round two: 66 eligible condition-rules, discovery then holdout | 15 discovery passes, 0 promoted; chance expects 1.05 | 66 rules | D597, ledger 8.70, `tasks/edge-screen-round-two-2026-09-23.md` | observed |
| Plain one-hour MOMENTUM | discovery +0.148 R (z0 4.62); holdout -0.038 | all bars | same | observed |
| Best holdout: cumulative_delta BALANCED on GC | +0.112 R (z0 1.01) | 129 | same | observed |
| cumulative_delta UNREWARDED | 60-min lean -0.18; FADE +0.061 (z0 0.45); WITH -0.092 | per round two | same | observed |
| Month of emitted signals: fusion side right | 46.6% | 367 | `tasks/signal-diagnosis-2026-09-20.md` | observed |
| Emitted side right at 60 min | 42% | 122 | same | observed |
| T1 first at k=1 | 36% | 122 | same | observed |
| Emits fade the prior hour's move | right 29% / 39% / 53% by prior-move tercile (with, flat, against) | 125 | same; ledger 8.63 | observed |
| Stop distance | median 0.49 of the 60-min sigma | 141 | same | observed |
| Born decided | 11 of 141 (feed lag) | 141 | `tasks/plan-geometry-2026-09-22.md` | observed |
| Week 37 | T1 first 43% against a null of 44% | 30 | weekly review, D506 | observed |
| Ledger: BREAK_ACCEPT follow-through | a uniform fade, d_mfe -0.21, d_mae +0.20 at 60 min, every product, regime and session | 586 | ledger 8.61 | observed |
| Ledger: gate emits, fade off | -0.41 with-side, z -5.1 | 453 | ledger 8.62 | observed |
| Ledger: gate emits as production ran until today (fade on, filing on) | -0.01 T3 (z -0.1) | 530 | D589 | observed |
| Ledger: the 301 emits D581 removes | **+0.30 T3 (z +3.2)**; BREAK_ACCEPT-confirmed +0.41 (z +3.4, n 132), LOADING_AGGRESSIVE +0.20 (z +1.5, n 127) | 270 scored | D589 | observed |

**Resolution at the current n:** round two can see about 0.25 R. The confirmation round
(`tasks/edge-confirmation-2026-09-23.md`) holds 15 candidates for two looks: 16 sessions on 2026-10-15,
reviewed 2026-10-17 (bar 3.484, detectable median 0.22 R), and 32 sessions on 2026-11-06, reviewed
2026-11-07 (bar 3.180, median 0.14 R). Its script is planned, not written, waiting on the Go quota, and
must land before 2026-10-03. DE-76 was reframed on 2026-09-23 from an 80% hit rate to maximised net
expectancy.

## Part 3. Mapping (pending)

To be written after the NEXT reads.

# Automated desk: the signal pipeline, its measured edge, and the setup mapping

## STATUS

- **STATUS:** complete. Research leg for the Tower automated-desk design. Read-only: no source,
  config or database edit, no commit. Re-dispatch 2 took over at 2026-09-23T13:08:49Z (the first
  agent died at the usage limit); it follows `briefs.md` "Re-dispatch 2" and the Leg 2 addendum.
  Re-dispatch 3 took over at 2026-09-23T18:06:55Z and follows the Re-dispatch 3 Leg 2 addendum:
  Part 3, then the 1.9 correction, then Part 2 final, then the summary.
- **LAST UPDATED:** 2026-09-23T19:11:12.9039819Z (pasted from `(Get-Date).ToUniversalTime().ToString('o')`).
- **BASE:** cite lines against `1f868eb3`. `git diff --stat cf56b9b4 1f868eb3` touches only `tasks/`,
  and `git status --short -- src config scripts skills` is empty, so `src/`, `config/`, `scripts/`
  and `skills/` anchors written against `cf56b9b4` or `799ac32b` hold unchanged at `1f868eb3`
  (measured 2026-09-23T18:06Z).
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
  - Re-dispatch 3, Part 3 (to 2026-09-23T18:43Z): the table and the seam are written. Every anchor
    was re-checked by Grep or a range Read at HEAD `768a7e3b`, where `git log 1f868eb3..HEAD -- src
    config scripts skills` and `git status --short` on the same paths are both empty (measured
    2026-09-23T18:43Z). Corrected: `_build_mech_candidate` is `orchestrator.py:3625-3741` (was
    `:3620-3740`, also fixed in Part 1); the emission rule is `emission_check` `ledger.py:428-468`
    (`:243-283` is `EmissionDecision`); `level_reaction.py:58-67`; `core/models.py:322-350`; the
    VALUE_REJECT route is `construction.py:547-551`. The 20-contract loading floor is one module
    constant for every product (`loading.py:58`, applied at `runner.py:551`), not an ES setting.
    Construction `enforce` is refused at profile load (`products/profiles.py:218-225`), so the seam
    no longer offers it as a switch. Ledger entries are cited by number with heading lines in the
    Part 2 sources.
  - Queried for Part 3 only what `data-and-references.md` lacks, all read-only: weekly row counts per
    product since 08-17 from `public.sweep_events` and, as the control, `public.absorption_events`
    (`date_trunc('week', timestamp)`); daily `sweep_events` counts with the one-sided count per
    product, 08-24 to 09-05; `booksmart_data.level_reactions` terminal `scenario` counts per product
    since 08-27 (all through the psql route, `select` only); and the effective flag in each product
    container, `docker compose --env-file .env.prod -p booksmart exec -T <service> python -c "from
    booksmart.config import AIConfig; print(AIConfig().value_reject_enabled)"` for `booksmart`,
    `booksmart-es` and `booksmart-nq` (a boolean only).
  - Re-dispatch 3, 1.9 correction (2026-09-23T18:45Z): the Thresholds row now separates GC and NQ
    (p99, D464, `a9214d83`) from ES (0.88 off one burst, cut to 0.40 by `61df6534` on 2026-09-01) and
    dates the half-life override to that commit; checked with `git show` on `a9214d83`, `ec9481f5`
    and `61df6534`, the three template blocks and `ledger.py:60`.
  - Re-dispatch 3, Part 2 final (2026-09-23T19:09Z): the draft is replaced; every figure re-read at
    its ledger or file anchor; the per-episode-type, other-streams and instruments tables added. All
    24 cited paths are tracked and unchanged since `1f868eb3` (`git log` and `git status --porcelain`
    over them empty at HEAD `4c63dff6`, whose one new commit touches three VP files cited nowhere
    here). Corrected on re-reading: the T1-first n (118), the alignment terciles, the stop n (125),
    8.63's "a stopped signal was more often wrong than early", the past-week label, the BREAK_ACCEPT
    "every session with 20 rows" (also in Part 3), the 8.17 wording (also in Part 3), and the Part 3
    CONTEXT and rewarded-delta sources.
  - Re-dispatch 3, summary (2026-09-23T19:11Z): `## Summary` below, 487 words with the table's
    separators stripped (`Measure-Object -Word`), returned to the parent.
- **NEXT:** none for this leg; the OPEN items are the operator's.
- **DECIDED:** cite against `1f868eb3`, the parent's base; `src/`, `config/`, `scripts/` and
  `skills/` are identical there to `cf56b9b4` and `799ac32b` (BASE). Setups are mapped onto what
  exists; nothing here proposes code.
- **OPEN:** all three are the operator's, and this leg is read-only.
  - Section 0's production finding: D581 is live while D589's C1 and Q1 were never answered.
  - The sweep channel has been near-dark on ES and NQ since the 2026-08-25 fix, which that fix's own
    soak rule calls a defect (Part 3 "Sweeps"); its cause is not measured here.
  - VALUE_REJECT is enabled in all three containers and has produced no VALUE_* reaction (Part 3
    "Value area fade").

## Summary

**Pipeline** (Part 1):
1. Mech: six classifiers vote hourly; fusion and `_select_regime` (`ai/mech_directive.py:859-915`)
   set the directive; `_build_mech_candidate` (`ai/orchestrator.py:3625-3741`) enters while it is directional.
2. Stop and targets come from the nearest structure; `decide_emission` gates; outcomes go to
   `signal_events`. Construction recipes run in shadow only (`enforce` is refused).
3. EP: detectors write `pattern_episodes`; the bias ledger (half-life 3600 s; GC 0.36, ES 0.40,
   NQ 0.32) arms through `emission_check`; `on_armed` saves a signal with no geometry and no live outcome.
4. D581 (BREAK_ACCEPT files nothing) went live on all three at 2026-09-23 09:48Z inside unrelated
   deploys, while D589 held it for the operator (section 0).
5. A setup label rides `signals.trigger` and `payload` with no schema change; `window_fill_pct` and
   the delta findings' `raw` are persisted nowhere.

**Edge verdict: nothing that takes a side has a measured edge** (Part 2).
- No dimension state beats its local control at 60 min (D595, n 3,613). Round two: 15 discovery
  passes, 0 held, 1.05 expected by chance (D597); plain momentum +0.148 R, then -0.038 R in holdout.
- Fusion side right 46.6% (n 367); emitted side 42% at 60 min (n 122); T1 before a 1-sigma stop 36%
  against 50% (z -3.1, n 118); the week from 09-14, 43% against 44% (n 30).
- Ledger gate emits: -0.01 T3 (z -0.1, n 530) before D581, -0.30 (z -3.0, n 288) now. The 301 emits
  D581 removed scored +0.30 (z +3.2, n 270), the one group that beat its control.
- Only with-side episode cell: STOP_RUN_RECLAIM, +0.50 T3 at 15 min (z +2.2, n 16).
- Next looks, 10-17 and 11-07: a coin-flip pass needs a true edge near 0.22 R, then 0.14 R
  (projection); the script must land by 10-03.

| Idea | Existing source | Status | Measured result |
|---|---|---|---|
| Context | directive, fusion | live | no edge (D595, D597) |
| Positioning | bias ledger | live, D581 on | conviction orders volatility (8.31); emits -0.30 T3 |
| Value-area fade | VALUE_* reactions, VP_EDGE_REJECT_ROTATION | flag on, zero VALUE_* rows | every construction null (C-087) |
| Breakout | BREAK_ACCEPT, liquidity BREAKOUT | live, BA not filed | BA fades (d_mfe -0.21, n 586); BREAKOUT did not hold |
| Loading | LOADING_AGGRESSIVE, LOADING_PASSIVE | live, passive starved | flat (n 977); ES flurry range +0.14, no side |
| Large-trade continuation | large-trade tracker | live | no edge at +15 min (n 346) |
| Large-trade reversal | ABSORBED, reversal gate | no weakening input | untested; holds rare (8.17) |
| UOA | `uoa_alerts`, `uoa_bias` | annotation only | right 0.495, p 0.851 (n 1,659) |
| Rewarded 10m/15m delta | `axis_r_verdict`: delta and return share a sign, return past the points floor, window at least 50% full | windows live, no trigger | correlation at most 0.066 (6.8); UNREWARDED fade +0.061 R |
| Absorption | absorption detector, FLOW_ABSORPTION | live | max \|z\| 2.31 against 2.87 (8.19) |
| Sweeps | `sweep_events`, STOP_RUN_RECLAIM | near-dark on ES, NQ since 08-25 | SRR +0.50 T3 (n 16) |
| Reactions | `level_reactions`, LEVEL_RESOLUTION | 96% S5_WATCH | census only |

Seam: a trigger in `_build_mech_candidate`, or an evaluator beside `on_armed`; screen each with
`score_population` first. Operator items: D581's C1 and Q1, the dark sweep channel, silent VALUE_REJECT.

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

`_build_mech_candidate`, `orchestrator.py:3625-3741`. `_CONVICTION_TIER` maps STRONG HIGH, MODERATE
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
| Emission rule | `ledger.py:428-468` (`emission_check`; the decision record `EmissionDecision` at `:243-283`) | conviction at or above threshold AND a fresh, unspent confirming episode | observed |
| Thresholds | `config/templates/gc-default.yaml:152-155`, `es-draft.yaml:184-187`, `nq-draft.yaml:192-195` | Armed on all three: GC before D464, ES and NQ by D465 (`ec9481f5`, 2026-08-28). GC .36 and NQ .32 are each product's p99 conviction (D464, `a9214d83`, `docs/work-inventory.md:493`). ES .40 is not a p99: D464 set 0.88 off one burst, and `61df6534` (2026-09-01) cut it to 0.40, "below the 0.445 and 0.448 both S&P sides reach once the outlier session is out" (its commit message); the ES comment still reads "p99 off one burst" (`es-draft.yaml:186`). The same commit added `decay_half_life_s: 3600.0` to all three blocks; before it every product ran the 1800.0 dataclass default (`episodes/ledger.py:60`) | observed (git, files) |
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
| Decision | directive bias and conviction, then geometry and `decide_emission` (1.4 to 1.7) | ledger conviction at or above threshold plus a fresh confirming episode (`episodes/ledger.py:428-468`) |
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

## Part 2. Measured edge

Every result is **measured** by the source cited, read here and not re-run. "Ledger n.nn" is an
entry of `docs/market-dynamics-ledger.md`; line anchors are at `1f868eb3`. All 24 cited paths are
tracked, and `git log --oneline 1f868eb3..HEAD` and `git status --porcelain` over them both return
nothing at HEAD `4c63dff6` (2026-09-23T19:07:34Z), so the anchors also hold on the working tree. T3
results are own minus the ±60-minute local control, in T3 distances; R results are after a 2-tick
round trip.

| Test | Result | n | Source | Label |
|---|---|---|---|---|
| Round one: every dimension state against its local control, 15 and 60 min, 09-01 to 09-23 | No directional state reaches an action bin at 60 min, pooled or per product; one 15-min cell (options CONTINUATION on GC, range +0.09 T3, z +2.0, n 44) is gone at 60 | 3,888 rows at 15 min, 3,613 at 60 | D595 (`docs/work-inventory.md:600`); ledger 8.69 (`:8058-8069`) | measured |
| Round two: condition-rules as bracket trades, discovery and holdout on interleaved sessions, 09-01 to 09-23 | 15 pass discovery, 0 promoted (none holds in the holdout), against 1.05 expected by chance | 66 rules with an eligible geometry | D597 (`docs/work-inventory.md:598`); ledger 8.70 (`:8113-8121`); `tasks/state-expectancy-results.md:18`, `:183` | measured |
| Plain one-hour MOMENTUM (stop 0.67 T3, 2 R, 60 min) | discovery +0.148 R (z0 4.62); holdout -0.038 R (z0 -0.58) | 393; 398 | `state-expectancy-results.md:96`, `:167` | measured |
| Best holdout: cumulative_delta BALANCED on GC, momentum | +0.112 R (z0 1.01) | 129 | `state-expectancy-results.md:176`, reading `:28` | measured |
| cumulative_delta UNREWARDED | 60-min favourable minus adverse excursion against control -0.18 T3 (round one); faded +0.061 R (z0 0.45), taken with it -0.092 R (z0 -0.70) (round two discovery) | 80; 45; 46 | ledger 8.69 (`:8071-8075`), `tasks/dimension-edge-results.md:163`; `state-expectancy-results.md:100-101` | measured |
| The fusion panel's dominant side against the 60-min close-to-close sign, 09-01 to 09-18 | 46.6% | 367 | ledger 8.63 (`:7811-7816`) | measured |
| The emitted side against the 60-min sign | 42%, and 38% at 240 min (8.63 reads 44.1% on 136, 40.9% at 240 min) | 122 | `docs/signal-review/2026-09-20/diagnosis.md:28`; 8.63 (`:7815-7816`) | measured |
| T1 first with the printed ladder replaced by a stop at 1 sigma60 | 36% against a 50% null, z -3.1 | 118 | `diagnosis.md:28`; `docs/signal-review/2026-09-20/edge-decomposition.md:155` | measured |
| T1 before the stop by the signal's alignment with the prior 60-min move | against the move 29% (z -2.63, n 41); middle 39% (n 41); with the move 53% (n 43) | 125 | ledger 8.63 (`:7818-7823`) | measured |
| Stop distance, and what follows a stop | median stop 0.49 of one hour's noise; after a stop the adverse mirror is reached 70% against T1 54% within 240 min, so a stopped signal was more often wrong than early | 125; 74 | `edge-decomposition.md:64`; 8.63 (`:7825-7828`) | measured |
| Born decided (plans already past T1 or the stop when emitted, feed lag) | 11 of 141; they reach T1 at 63.6% against 36.4% for the rest, worth 2.1 points of headline | 141 | `tasks/plan-geometry-2026-09-22.md:226`, `:333` | measured |
| Past week, from 2026-09-14T16:35Z | T1 before the stop 13 of 30, 43%, against a null of 44% (z -0.09) | 30 | `docs/signal-review/2026-09-20/past-week-diagnosis.md:29` | measured |
| Ledger: BREAK_ACCEPT follow-through, 08-25 to 09-12 | a uniform fade: d_mfe -0.21, d_mae +0.20 T3 at 60 min, on every product, every regime and every session with 20 rows | 586 | ledger 8.61 (`:7711-7717`) | measured |
| Ledger: gate emits with BREAK_ACCEPT filed for its own side (the scorer's `shipped` regime, which no image runs, 8.68 `:8023-8024`), 08-25 to 09-12 | with-side -0.41 T3 (z -5.1); the hour after carries less range than its neighbourhood, -0.11 (z -2.7) | 453 | ledger 8.62 (`:7759`, `:7768-7774`) | measured |
| The same to 09-22 (stability check, not out of sample) | `shipped` -0.42 (z -5.8, n 506); `ba_off` -0.30 (z -3.0, n 288). `ba_off` gives the post-D581 emit set (324, side included) but not its anchors | 506; 288 | ledger 8.67 (`:7949-7954`, `:7980-7988`, `:8008-8011`) | measured |
| Ledger: gate emits as configured until 2026-09-23 09:48Z (fade on, BREAK_ACCEPT files) | -0.01 T3 (z -0.1) | 530 | ledger 8.68 (`:8029`); D589 (`docs/work-inventory.md:606`) | measured |
| Ledger: gate emits as configured now (fade on, BREAK_ACCEPT files nothing, D581) | **-0.30 T3 (z -3.0)** | 288 | ledger 8.68 (`:8030`), D589 | measured |
| Ledger: the 301 emits D581 removes | **+0.30 T3 (z +3.2)**; BREAK_ACCEPT-confirmed +0.41 (z +3.4, n 132), LOADING_AGGRESSIVE-confirmed +0.20 (z +1.5, n 127); GC +0.29 (z +1.0, n 44), ES +0.38 (z +3.1, n 153), NQ +0.14 (z +1.0, n 73) | 270 scored | ledger 8.68 (`:8035-8044`), D589 | measured |
| Ledger: the 294 emits both configurations produce | -0.32 T3 (z -3.0) | 294 emits; scored n not given | ledger 8.68 (`:8035`) | measured |

**Resolution at the current n** (projections, so **mechanism**): at 8 sessions a half, a round-two
discovery pass needs about +0.25 R (`tasks/state-expectancy-results.md:49`, its premise 20). The
confirmation round (`tasks/edge-confirmation-2026-09-23.md`) holds the 15 candidates for two looks:
the 16th session on 2026-10-15, reviewed 2026-10-17 (bar 3.484; a pass is a coin flip at a true edge
of 0.15 to 0.40 R, median 0.22), and the 32nd on 2026-11-06, reviewed 2026-11-07 (bar 3.180; 0.10 to
0.26 R, median 0.14) (Premises rows 11 and 13, `:125`, `:127`; a dark day moves both later). Its
script is planned and frozen, waiting on the Go quota (`:151`), and has to land before the review of
2026-10-03 (`:165`). DE-76 was reframed on 2026-09-23 from an 80% hit rate to
which states carry a positive net expectancy (`tasks/signal-diagnosis-2026-09-20.md:274-280`).

### Per episode type

T3 units, PROMOTED rows, pooled over products unless the instrument column says otherwise. 8.60's
figure is the 60-minute T3 hit rate in points above its local control, and 8.60 reports no z.

| Type | Instrument | n | Result | z | Window | Source |
|---|---|---|---|---|---|---|
| LOADING_AGGRESSIVE | all | 949 | hit rate -0.1 at 60 min, +2.6 at 15 | - | 08-25 to 09-11 | 8.60 (`:7648`) |
| LOADING_AGGRESSIVE | all | 977 | 60-min range -0.00 | - | 08-25 to 09-12 | 8.61 (`:7705-7707`) |
| LOADING_AGGRESSIVE, open under 60 s | ES | 561 | 15-min range +0.14, no side (+0.05/+0.09) | +5.0 | 08-25 to 09-12 | 8.61 (`:7722-7723`) |
| LOADING_AGGRESSIVE, open 900 s or more | all | 93 | flat, no side, at 15 and 60 min | - | 08-25 to 09-12 | 8.61 (`:7720-7722`) |
| BREAK_ACCEPT | all | 585 | hit rate -7.2 (SHORT -6.5, LONG -8.3) | - | 08-25 to 09-11 | 8.60 (`:7649`, `:7655-7656`) |
| BREAK_ACCEPT | all | 586 | 60 min d_mfe -0.21, d_mae +0.20 | - | 08-25 to 09-12 | 8.61 (`:7711-7713`) |
| BREAK_ACCEPT | ES / GC / NQ | not given | -0.26/+0.22; -0.22/+0.19; -0.15/+0.19 | - | 08-25 to 09-12 | 8.61 (`:7713`) |
| STOP_RUN_RECLAIM | all | 14 | hit rate +9.6 (+21.3 at 15 min) | - | 08-25 to 09-11 | 8.60 (`:7650`) |
| STOP_RUN_RECLAIM | all | 16 | 15-min range +0.50, MFE +0.39, MAE +0.11 | +2.2 | 08-25 to 09-12 | 8.61 (`:7727-7729`) |
| LOADING_PASSIVE | all | 11 | hit rate +4.7 | - | 08-25 to 09-11 | 8.60 (`:7651`) |
| LOADING_PASSIVE | all | 13 | 60 min +0.25/-0.20 | - | 08-25 to 09-12 | 8.61 (`:7731-7732`) |
| FLOW_ABSORPTION | all | 22 | hit rate -1.7 | - | 08-25 to 09-11 | 8.60 (`:7652`) |
| FLOW_ABSORPTION | all | 23 | 60-min range -0.61, MFE -0.54 | -2.3 | 08-25 to 09-12 | 8.61 (`:7730-7731`) |
| LEVEL_RESOLUTION | all | 7 | hit rate -17.5 | - | 08-25 to 09-11 | 8.60 (`:7653`) |
| Gate emits confirmed by BREAK_ACCEPT, `shipped` | all | 106 | with-side -0.50 at 60 min | -3.4 | 08-25 to 09-12 | 8.62 (`:7759`) |
| Gate emits confirmed by LOADING_AGGRESSIVE, `shipped` | all | 332 | d_mfe -0.24, d_mae +0.11 at 60 min | - | 08-25 to 09-12 | 8.62 (`:7771-7772`) |
| Of the 301 D581 removes: BREAK_ACCEPT-confirmed | all | 132 | with-side +0.41 | +3.4 | 08-25 to 09-22 | 8.68 (`:8040-8041`) |
| Of the 301 D581 removes: LOADING_AGGRESSIVE-confirmed | all | 127 | with-side +0.20 | +1.5 | 08-25 to 09-22 | 8.68 (`:8041`) |
| The 30 emits only the post-D581 configuration produces, all LOADING_AGGRESSIVE-confirmed | all | 28 scored | with-side -0.12 | -0.4 | 08-25 to 09-22 | 8.68 (`:8036-8037`) |

### The other stored streams and triggers

| Test | Result | n | Window | Source |
|---|---|---|---|---|
| Sweeps and level absorption, direction at +1, +5 and +15 min, 24 cells | max \|z\| 2.31 against a Bonferroni bar of 2.87; GC one-sided sweeps 0.472 at 5 min, 0.494 at 15 | 1,742 sweeps, 1,292 absorptions; GC one-sided 792 | 06-08 to 08-25 | 8.19 (`:5527-5536`) |
| Unread streams in the 60-min T3 first-touch race (pre-deploy) | `liquidity_dynamics` 0.503 (run p 0.180); `uoa_alerts` `directional_bias` 0.495 (p 0.851); `absorbing_side` 0.512 (p 0.120); our own `signals` 0.352 (p 0.188). One pre-specified gate per stream, 16 tests, none survives; the two that lean: UOA `conviction_weight` above its median 0.589 on 141 (p 0.143), REJECTED absorption 0.561 on 57 (p 0.134) | 5,545; 1,659; 207; 71 decided | 08-25 to 09-01 | 8.35 (`:6435-6441`, `:6448-6453`, `:6467-6472`, `:6479-6490`) |
| Large trades NEUTRAL (rounds one and two) | range +0.13 T3 at 15 min (z +4.3) and +0.09 at 60 (z +3.1), on ES and NQ and not GC, with no side; as a momentum bracket +0.296 R (z0 1.65), not a discovery pass | 124; 110; 35 | 09-01 to 09-23 | 8.69 (`:8077-8080`, `:8086-8092`); `state-expectancy-results.md:102` |
| 10m and 15m delta against the next equal window's return | correlations ES 0.038 and 0.066, NQ 0.030 and 0.025, GCZ6 0.000 and 0.022; the shipped floor lifts only the 1h figure (to 0.394 to 0.579); one hour carries information, thirty minutes is marginal, and 5, 10 and 15 minutes are descriptive only | 5,235 to 13,411 joined minutes per instrument and horizon | dated 08-23, history bars | 6.8 (`:4297-4299`, `:4306-4313`, `:4321-4329`) |
| Net delta per 10m window | median \|delta\| GC 60, ES 150, NQ 97, against today's 10m floors of 400, 953 and 469 (Part 3) | 178,738 / 222,627 / 279,913 samples | 14 days to 08-24 | 8.12 (`:5168-5174`) |
| Bias-ledger conviction against forward outcome | orders volatility, not direction: GC's top band 85.7% with the side and 85.7% against; the S&P 71.4% with, 76.2% against | 1,451 gate evaluations | 08-25 to 09-01 | 8.31 (`:6115-6131`) |
| Level reactions, census | S5_WATCH 96.1%; no NAKED_* or VALUE_* terminal; 125 of 235 S2 breaks never passed the volume test | 7,162 | 81 days to 08-27 | 7.15 (`:4948-4949`, `:4955`, `:4961`, `:4970-4975`) |
| FLOW_ABSORPTION verdicts | 68 of 80 expire (85.0%; three readings, 85.0% to 87.9%), so 12 file anything into the ledger | 80 | 102 tape hours to 09-01 | 8.30 (`:6079-6089`, `:6099-6102`) |
| Holds against a large print in trend, gold | in the two trending windows stored, every in-band print but one resolved BROKEN, and the one hold candidate is ambiguous | one probe, not re-run | 2026-08-25 | 8.17 (`:5472-5480`) |
| Large buy with follow-through, gold, tradeable entry | 15 min: -0.62 against a control of +0.03, t -0.55 | 35 events, 58,037-minute control | 06-15 to 08-18 | 2.32 (`:2415-2416`, `:2424-2431`) |
| Large-trade follow-through, three products | +15 min ES +0.27 points (s.e. 0.64), GC -1.01 (0.93), NQ -13.41 (6.53) | 346 | 08-04 to 09-04 | 2.41 (`:2758-2760`, `:2766-2770`) |
| Value-area constructions (trader manual, C-087) | every construction null; the one open cell (fade a departure below prior value, held 2 h) runs +11.6 to -6.7 with the construction, s.e. about 6 | 127 sessions | findings of 2026-08-08 | `docs/trader-manual/findings/value-area-construction-2026-08-08.md:8-11`, `:169` |
| Sweep channel since the 2026-08-25 fix | 08-26 to 09-23: ES 7 rows, NQ 3, GC 64; ES and NQ none in the weeks of 09-07 and 09-14; `absorption_events` from the same detector kept flowing | weekly counts | 08-17 to 09-23 | measured 2026-09-23, Part 3 "Sweeps" |

### Instruments already in the tree

| Instrument | What it scores | Used by |
|---|---|---|
| `scripts/score_dimension_states.py` | each non-degraded finding's range, favourable and adverse excursion in T3 against the local control (`:1-7`) | round one, 8.69, D595 |
| `scripts/score_state_expectancy.py` (`score_population` `:423`) | each finding as a bracket over 16 geometries in R after costs, against the same trade at grid minutes within the hour; discovery and holdout on alternate session dates (`:1-7`) | round two, 8.70, D597; the confirmation round |
| `scripts/score_episode_outcomes.py` | T3 hit rate of episode rows by verdict, EXPIRED held out, against every minute scored on the same rule (`:1-19`) | 8.60, run with `--control-window-minutes 60` (`:7639`) |
| `scripts/score_episode_followthrough.py` | range, favourable and adverse excursion of promoted rows in T3 against the same local control (`:1-8`) | 8.61 (`:7698`) |
| `scripts/score_ledger_output.py` | one real `BiasLedger` per instrument on the shipped templates, its gate emits scored with-side under regimes (`:1-15`, `replay_regime` `:110`); its arguments are `--horizons`, `--control-window-minutes`, `--min-rows` and `--since`, with no `--until` (`:195-200`) | 8.62, 8.67, 8.68 |
| `scripts/replay_ledger.py` | a real `BiasLedger` replayed over `pattern_episodes`, conviction and the per-verdict race (EI-2, `:2-8`) | 8.35 (`:6435`) |
| `src/booksmart/research/episode_outcomes.py` | the per-product T3 scale (gold 9.00, the S&P 7.50, the Nasdaq 56.25 points) | 8.31 (`:6117-6118`) |
| `scripts/score_week_signals.py` | every signal of a week against `minute_bars`, entry at the printed price (`:1-7`) | the weekly review (D506, `docs/work-inventory.md:536`) |
| `scripts/signal_review_dossiers.py` | per-signal context dossiers; extraction only, no scoring (`:1-6`) | the weekly review |
| `tasks/signal-diagnosis-2026-09-20/component_accuracy.py`, `decompose.py` | each dimension's bias against the close-to-close sign; the emitted signals by alignment and stop | 8.63 (`:7811-7812`) |
| `scripts/de_population_census.py` | the resolved-episode census per detector and product (`:1-9`) | 8.30 (`:6079`) |

`from-signal-diagnosis-session.md` §2 gives the measurement design a setup screen should use; round
two's scorer already does most of it.

## Part 3. The setup ideas mapped onto what exists

Anchors are **observed** at `1f868eb3`, and hold on the working tree: `src/`, `config/`, `skills/`
and the seven `docs/` and `tasks/` files cited here with a line are unchanged since, committed or
not (`git log`, `git diff --name-only` and `git status --porcelain` over them are empty at HEAD
`4c63dff6`, 2026-09-23T19:07:34Z). A result is **measured** by the source cited (read here, not
re-run). Cells marked **measured 2026-09-23** are my own read-only queries; their commands are in
STATUS DONE. Stored counts come from `data-and-references.md` ("Working measurements", "Continuation
measurements") unless marked. An inference is marked **mechanism**.

| Idea | Producing module and anchor | Live, degraded or planned | Stored rows to screen it | Measured result | What is missing |
|---|---|---|---|---|---|
| CONTEXT (bias) | The hourly mech directive: six classifiers (`ai/mech_dimensions.py`, 1.2), the fusion tally (`ai/specialists/fusion.py:379-390`), `_select_regime` (`ai/mech_directive.py:859-915`) | Live. `volume_profile` always DEFERs; degraded findings since 08-05: options 1,085, svi 979, liquidity 562 of 2,573 per key | `staging_specialist_findings` 2,573 per key (08-05 to 09-23), `staging_fusion_panels`, `staging_mech_directives`; `raw` is null on every mech row | No panel state beats its control (D595); round two, 15 discovery passes and 0 held against 1.05 by chance (D597); the fusion panel's dominant side right 46.6% (n 367, 8.63 `:7815`) and the emitted side right at 60 min 42% (n 122, `docs/signal-review/2026-09-20/diagnosis.md:28`) | A context with any side edge; persisted classifier inputs |
| POSITIONING (bull case against bear case over a lookback) | The bias ledger: a long and a short case, each a decaying sum of resolved episodes (`episodes/ledger.py:1-19`, priors and weights `:54-99`), gated by `emission_check` (`:428-468`); half-life 3600 s in production (1.9) | Live, armed on all three. BREAK_ACCEPT filing off since 2026-09-23 09:48Z (section 0) | `pattern_episodes` ES 2,792, GC 1,384, NQ 1,159 (from 08-25); `ledger_gate_decisions` 3,443 rows: one per case that an episode was filed to in a runner cycle (`episodes/runner.py:706-777`), holding that case's `conviction`, `raw_conviction`, `threshold` and `fresh_type` (`core/models.py:322-350`); the other case at that instant is not stored | Conviction orders volatility, not direction: GC's top band is 85.7% with the side and 85.7% against (8.31). Gate emits, 60-min with-side against the local control: -0.41 T3, z -5.1 (n 453) with BREAK_ACCEPT filed for its own side (8.62); -0.01, z -0.1 (n 530) as configured until 09-23, the break filed as a fade; -0.30, z -3.0 (n 288) as configured now, the break filing nothing (8.68, D589) | Both cases at each decision (rebuildable offline by replaying the production `BiasLedger` over `pattern_episodes`, as 8.31 did); a trajectory field that nothing live produces (`feature-inventory.md` §1) |
| Value area fade | Value edges in the level-reaction machine, VALUE_REJECT_CONFIRMED and VALUE_BREAK (`indicators/liquidity/level_reaction.py:58-67`, `:608`, `:726`), gated by `AI_VALUE_REJECT_ENABLED` (`config.py:295-298`). One construction recipe, VP_EDGE_REJECT_ROTATION (`signals/construction.py:37`), entered two ways: a VALUE_REJECT_CONFIRMED reaction at a VAH or VAL tag with confidence 0.60 or more (`:547-551`), or a fresh excursion outside the value area, scenario VALUE_EXCURSION_FADE (`:735-779`, context from `ai/context_engine.py:400-452`), stopped at the excursion extreme; both shadow. Spec `docs/value-area-trigger-spec.md` | **Degraded: enabled and silent.** The flag reads True in all three containers (measured 2026-09-23), yet `level_reactions` holds no VALUE_* row to 08-27 (7.15) or from 08-27 to 09-23 (measured 2026-09-23), so the reaction route fired zero times (`docs/signal-lab-research-sprint.md:255`). The excursion route is live in the construction shadow and untested (`feature-inventory.md` §4); its firing count is not measured here. The panel's `volume_profile` dimension always DEFERs (1.2) | `research.value_areas`, `value_areas_x`, `va_defs`, `va_fade`, `va_fade_x` (the manual's harness); `minute_bars`; `volume_profile_snapshots`, one profile per date per contract, written nightly (`data-and-references.md` 1.1) | Screened on 127 sessions for the trader manual: every value-area construction returns a null, and the one cell C-087 leaves open (fade a departure below prior value, held 2 h) moves from +11.6 to -6.7 with the construction, against its own s.e. of about 6 (`docs/trader-manual/findings/value-area-construction-2026-08-08.md:8-11`). **Conflict:** the diagnosis session's "not screenable yet" (§2) holds for the panel state only | A value-edge path that fires; the VP upgrade (diagnosis §4); an edge on history |
| Breakout or breakdown | BREAK_ACCEPT episode (`episodes/detectors/break_accept.py:44`, promoted by `on_acceptance` `:134`); its acceptance is two minute closes outside a 70% value area with 150 contracts outside (`indicators/volume_profile/config.py:15`, `:33-34`, applied at `acceptance.py:162-164`), the same on every product because no template reaches those fields, and never fitted (8.60, `docs/market-dynamics-ledger.md:7661-7669`). Liquidity BREAKOUT state (`classify_liquidity`, `ai/mech_dimensions.py:571`). S2 reactions (Reactions row). Recipes S2_BREAK_ACCEPT_CONTINUATION and ABSORPTION_BROKEN_CONTINUATION (`signals/construction.py:39-40`) | Live. BREAK_ACCEPT is no longer filed into the ledger (D581, section 0), and its panel vote is queued to stop (`tasks/operator-rulings.md:7368`). The recipes are shadow | `pattern_episodes` BREAK_ACCEPT ES 484, GC 636, NQ 491; liquidity states in `staging_specialist_findings` | BREAK_ACCEPT fades: 60-min T3 hit rate 7.2 points under its local control (n 585, 8.60); d_mfe -0.21 and d_mae +0.20 T3 at 60 min on every product, every regime and every session with 20 rows (n 586, 8.61); filed as a fade it was the ledger's best confirmation: the 132 BREAK_ACCEPT-confirmed emits that exist only while it files scored +0.41, z +3.4 (8.68). Liquidity BREAKOUT: +0.200 and +0.231 R in discovery, -0.120 and +0.065 R in the holdout (candidates 10 and 11, now in the confirmation round) | An acceptance that is not a poke (3 to 5 closes cannot be replayed from stored rows, 8.60); geometry on EP |
| Loading or aggressive orders | In code "loading" is only the two episode types (a `src/` grep for `LOADING\|loading_` hits only `episodes/` and `products/templates.py`). LOADING_AGGRESSIVE (`episodes/detectors/loading.py:168`) opens on a burst of prints of 20 contracts or more, the same floor on every product (`LARGE_PRINT_MIN_CONTRACTS`, `:58`, applied at `episodes/runner.py:551`), out of a quiet regime (`:225-226`), and promotes on a second same-side burst inside an hour (`CAMPAIGN_WINDOW_S = 3600.0`, `:66`); a burst ends 5 s after its last print (`burst_timeout_seconds: 5.0` in all three templates). LOADING_PASSIVE is two same-side HELD absorptions within four ticks (`:73`, `:272`, `on_absorption` `:287`). Other aggressive flow exists as inputs, not setups: large prints (next rows), concentration bursts (`indicators/concentration/clusterer.py:59`), SVI signed pressure, book STACKING and PULLING markers (`feature-inventory.md` §2 and §3) | Live. LOADING_PASSIVE is starved by a single-slot tracker: 64 of 93 ES candidates opened nothing (8.60) | `pattern_episodes` LOADING_AGGRESSIVE ES 2,143, GC 320, NQ 506; LOADING_PASSIVE ES 77, GC 118, NQ 63 | LOADING_AGGRESSIVE: T3 hit rate 0.1 points under control (n 949, 8.60) and range flat at 60 min (n 977, 8.61). The ES flurry under 60 s leads range by +0.14 T3 at 15 min (z +5.0, n 561) with no side (8.61). As a ledger confirmation: LA-confirmed gate emits with the break filed for its own side ran d_mfe -0.24, d_mae +0.11 at 60 min (n 332, 8.62); the 127 LA-confirmed emits that exist only while a faded break files scored +0.20, z +1.5 (8.68). On ES the "campaign" is one flurry split by the 5 s timeout (8.60). LOADING_PASSIVE: d_mfe +0.25, d_mae -0.20 on 13 rows (8.61) | A side; a campaign definition that survives the burst boundary; a passive sample |
| Large trades as continuation | Large-print tracker and follow-through (`indicators/large_trades/tracker.py:40`, `:102`, `:145`); `large_trades` CONTINUATION, a print that broke an opposing level with follow-through (`ai/mech_dimensions.py:854-941`) | Live | `large_trade_alerts` and `large_trade_followthroughs`: ESU6 7,808 and 119, GCQ6 577 and 43, GCZ6 1,155 and 151, NQU6 5,001 and 142 | Follow-through has no edge: at +15 min ES +0.27 points (s.e. 0.64), GC -1.01 (0.93), NQ -13.41 (6.53), n 346 (2.41); gold buys t -0.55 at 15 min (n 35, 2.32). No directional `large_trades` state cleared discovery, with or against (round two). Measured from the print's own price and time instead of the trigger, the same events read +2.98 points at 15 min on GC, +1.90 on ES and +7.74 at 5 min on NQ: the follow-through's own volume counted as a forecast (2.41, `docs/market-dynamics-ledger.md:2778-2786`) | Nothing an edge rests on |
| Large trades as reversal on a weakening trend | `large_trades` ABSORBED (the print drove into a level that HELD, so its bias is inverted, `ai/mech_dimensions.py:802-804`, `:916-917`) counts toward the directive's reversal gate, which also needs the prior trend to oppose the dominant side (`ai/mech_directive.py:462-506`); CLIMAX is unreachable by design (`mech_dimensions.py:861-862`). The prior trend is `trend_1h`, else `trend_30m` (`SynthInputs`, `mech_directive.py:333-334`, read at `:473-476`): a direction, not a weakening. The nearest weakening measure is the regime-transition FADE, a price regime stepping down in intensity (TRENDING_UP to DRIFT_UP, or to BALANCED) on the 15m, 30m or 1h window (`signals/regime_transitions.py:28-38`, `price_kind` `:76-89`) | ABSORBED live; CLIMAX unreachable by design; the TRAJECTORY field is produced by nothing live (`feature-inventory.md` §1) | As above, plus `regime_transitions` ESU6 3,112, GCZ6 4,726, NQU6 2,880 | Untested as a combined condition. Holds against a large print in trend are rare: in the two gold trending windows the stored tape covers, every in-band print but one resolved BROKEN, and the one hold candidate is ambiguous (8.17, one probe, not re-run). No directional `large_trades` state cleared discovery taken against its bias (round two) | The weakening-trend input; a sample of holds |
| UOA | Detector over options prints, alert types BLOCK_TRADE, SHORT_DATED_OTM, VOLUME_SPIKE and SKEW_SHIFT (`options/uoa/types.py:10-25`, `detector.py:91`); `UOASignalProvider` (`options/uoa/signal_provider.py:61`), whose `get_directional_summary(minutes=5)` (`:387`) is attached to each mech signal as `uoa_bias` and `uoa_confidence` inside `generate_signal` (`ai/orchestrator.py:1766-1768`; the mech candidate is built at `:1411`); `UOA_CONFIRM` reserved at 0.0 (`signals/emission.py:517-520`) | Live as an annotation, never scored in a decision. GC options are Rithmic, real time; ES and NQ are CBOE, delayed, and NQ is RTH only (AGENTS.md, "TWO options paths") | `booksmart_data.uoa_alerts` BLOCK_TRADE, SHORT_DATED_OTM, VOLUME_SPIKE: ES 4,454, 37,833, 19,951; GC 3,835, 5,684, 573; NQ 603, 4,011, 5,574; no SKEW_SHIFT row | `directional_bias` right 0.495 on 1,659 decided rows, p 0.851; `conviction_weight` above its median 0.589 on 141, p 0.143; none of 16 tests survives (8.35, 2026-08-25 to 09-01, pre-deploy). The `options` panel states: +0.330 R in discovery, -0.267 R in the holdout (candidate 13). **Conflict:** the diagnosis session's "untested" (§2) is answered by 8.35 | `conviction_weight` is never wired (8.35); real-time chains for ES and NQ |
| "Rewarded" 10m or 15m delta | `axis_r_verdict` (`indicators/delta/reward.py:91-130`): None below 50% window fill or without returns or delta; FLAT at zero delta; REWARDED when delta and `returns_points` share a sign and \|returns\| reaches the timeframe's returns floor (`:125`); DIVERGENT on opposite signs; UNREWARDED otherwise. `below_floor` (\|delta\| under the delta floor) is carried, not withheld (`:114`). Floors as delta and points, 10m then 15m: GC 400 and 10, 500 and 12.5 (`config/templates/gc-default.yaml:137-139`); ES 953 and 8, 1,148 and 10 (`es-draft.yaml:152-154`); NQ 469 and 60, 583 and 75 (`nq-draft.yaml:160-162`), written into the module per product (`reward.py:16-20`). The panel's `classify_cumulative_delta` (`ai/mech_dimensions.py:309-377`) folds every timeframe into one state | Live. The 10m and 15m windows exist in the tracker and in `delta_metrics`; no single-timeframe trigger exists. The state reads BALANCED on 369 of 426 panels because the classifier parses the prompt line, which drops below-floor rows (diagnosis §3) | `public.delta_metrics`, 7 timeframes (5m to 8h): compressed to 09-16 (GC from 06-11, ES and NQ from 07-19), then about 2.69M heap rows from 09-17, kept 120 days (`data-and-references.md` 1.1); `window_fill_pct` is persisted nowhere | Correlation of 10m and 15m delta with the next equal window's return: ES 0.038 and 0.066, NQ 0.030 and 0.025, GCZ6 0.000 and 0.022; "the three shortest rungs are descriptive only"; one hour carries information and thirty minutes is marginal (6.8, `docs/market-dynamics-ledger.md:4306-4313`, `:4327-4329`). A 10m window's median \|delta\| is GC 60, ES 150, NQ 97 against floors of 400, 953 and 469 (8.12). TRENDING: no discovery pass; UNREWARDED faded +0.061 R, z0 0.45, n 45 (round two, `tasks/state-expectancy-results.md:100`) | REWARDED is momentum by construction, so it has to beat the momentum control (holdout -0.038 R, D597); the fill and the inputs are unpersisted |
| Absorption | Level absorption, HELD, REJECTED or BROKEN at a price (`indicators/absorption/detector.py:96`), into `public.absorption_events`; flow absorption (`indicators/absorption/flow_absorption.py:64`) and the FLOW_ABSORPTION episode; svi ABSORBING; liquidity ABSORPTION_WALL; directive rules R1 and R2 (1.4); recipes ABSORPTION_HELD_REVERSAL and ABSORPTION_BROKEN_CONTINUATION (shadow) | Live. `absorption_events` kept 7 to 97 rows a week per product in the weeks of 08-31 to 09-21 (measured 2026-09-23) | `absorption_events` ES 565, GC 1,063, NQ 398; `flow_absorption_events` ES 82, GC 491, NQ 148 | Direction: HELD and REJECTED sit inside 8.19's 24 cells, max \|z\| 2.31 against a Bonferroni bar of 2.87 (06-08 to 08-25). `absorbing_side` right 0.512 on 207, REJECTED 0.561 on 57, p 0.134 (8.35). FLOW_ABSORPTION precedes quiet: range -0.61 T3 at 60 min, z -2.3 (n 23, 8.61), and most expire: 68 of 80 on 09-01 (8.30), 320 of 396 in the stored counts to 09-23. svi ABSORBING on 1 of 426 panels. **Conflict:** "untested" (diagnosis §2) is answered for direction by 8.19 and 8.35; conditioned on level and regime it is open (8.19) | A conditioning context; FLOW_ABSORPTION verdicts |
| Sweeps | The absorption detector's one-sided BROKEN sweep (`indicators/absorption/detector.py:569-609`), into `public.sweep_events` (`main.py:1670`). Consumed by directive rules R2 and R7 (`ai/mech_inputs.py:110`, `:468-531`) and by the episode runner (`episodes/runner.py:317`, `:339-376`), which feeds STOP_RUN_RECLAIM (`episodes/detectors/stop_run_reclaim.py:142`), LEVEL_RESOLUTION and LOADING_PASSIVE. So a sweep setup is STOP_RUN_RECLAIM | **Degraded: near-dark since the 2026-08-25 absorption and sweep fix.** From 08-26 to 09-23: ES 7 rows, NQ 3, GC 64, against 74 and 41 (ES), 35 and 12 (NQ), 48 and 50 (GC) on 08-24 and 08-25; ES and NQ had none in the weeks of 09-07 and 09-14 (measured 2026-09-23). Control: `absorption_events` from the same detector kept flowing. The fix's own soak rule calls a drop far past its prediction (GC barely moves, ES loses about four fifths, NQ about a third) a defect, and fails a channel that is dark for 3 RTH days (`docs/work-inventory.md:3389-3390`, `:3400-3404`) | `sweep_events` ES 543, GC 971, NQ 390 over their ranges; `pattern_episodes` STOP_RUN_RECLAIM ES 7, GC 46, NQ 2 | Unconditioned sweeps: no class clears; GC one-sided 0.472 at 5 min and 0.494 at 15 min (n 792, 8.19). STOP_RUN_RECLAIM, the only with-side episode cell: range +0.50 T3, MFE +0.39, z +2.2 at 15 min (n 16, 8.61); 60-min T3 hit rate 9.6 points over control (n 14, 8.60) | A sample: a dark sweep channel caps STOP_RUN_RECLAIM on ES and NQ. Cause not measured here; the candidates are the one-sided gate and the break bands of 13, 40 and 95 ticks (`docs/work-inventory.md:3395-3398`) |
| Reactions | The level-reaction machine (`indicators/liquidity/level_reaction.py:41-67`): TRACKING, APPROACH, TEST, REVERSAL_WATCH, BREAK_TEST, then a terminal S1 to S6, NAKED_* or VALUE_*; terminals written by `main.py:5151-5155` to `booksmart_data.level_reactions`. The LEVEL_RESOLUTION episode (`episodes/detectors/level_resolution.py:160`). Recipes S1_DEFENDED_REVERSAL and S3_TRAP_REVERSAL; tokens S1_REVERSAL, S3_TRAP and S2_BREAK (annotation only, 1.8) | Live, but mostly the grind case. From 08-27 to 09-23, S5_WATCH is 4,079 of 4,258 rows; S2_CONFIRMED 163 (GC 120), S3 12, S1 3, S4 1, and no S6, NAKED_* or VALUE_* (measured 2026-09-23) | `level_reactions` ES 2,901, GC 6,443, NQ 1,769; `pattern_episodes` LEVEL_RESOLUTION ES 25, GC 3, NQ 18 | A census, not a score: 96.1% S5_WATCH over 81 days, and 125 of 235 S2 breaks never passed the volume test (7.15). LEVEL_RESOLUTION: 60-min T3 hit rate 17.5 points under control (n 7, 8.60). No forward score of an S1 or S3 terminal located: among the ledger's headings only 7.15 names reactions, and under `scripts/` only `etl_options_db.py` and `test_migrations_timescale.ps1` read `level_reactions` (observed, grep; a zero is not an absence) | A scored reaction trigger; S1 and S3 sample (15 rows in four weeks) |

**Where a setup-based design attaches.** No new store; one new decision point.

- **Mech family.** A setup has no place today: entry is "the directive is directional now" (1.5) and
  the stop is the nearest structure (1.6). The construction menu is already a named-setup layer with
  setup stops (`signals/construction.py:35-55`), assessed on every mech candidate in shadow with
  `selected_recipe_id` recorded (`:300`, `:327`). A setup is a trigger condition in
  `_build_mech_candidate` (`ai/orchestrator.py:3625-3741`) after `_select_regime`
  (`ai/mech_directive.py:859-915`) (mechanism). Recipe-chosen geometry is not available:
  `archetype_construction: enforce` is refused at profile load until the operator's §3.5 checkpoint
  (`products/profiles.py:218-225`), and every product runs construction in shadow
  (`config/profiles/gc.yaml:22-23`, `es-draft.yaml:25-26`, `nq-draft.yaml:25-26`) (observed). The
  trigger needs a go in words; the geometry needs that checkpoint too.
- **EP family.** Already event-driven and labelled: `EpisodeEmissionService.on_armed`
  (`signals/episode_emission.py:272-336`) emits when a ledger case clears its threshold (positioning)
  and a fresh episode confirms it (trigger). No context filter, no geometry, no live outcome. The
  smallest new layer is a setup evaluator on the same bus that reads the latest directive (context),
  the ledger (positioning) and a detector event (trigger), and writes through the same `save_signal`
  (mechanism).
- **The label.** `signals.trigger` is free text and `signals.payload` is JSONB; EP already writes its
  `episode_type` into both (1.11), so a setup name rides with no schema change. Its inputs must ride
  in `payload` too, because `window_fill_pct` and the `cumulative_delta` findings' `raw` are
  persisted nowhere.
- **Order.** Every row above is a condition over stored rows, so `score_population`
  (`scripts/score_state_expectancy.py:423`) screens it before any product change, and that code needs
  no go (AGENTS.md, ruling 2026-09-23). On the results above, expect most rows to fail.

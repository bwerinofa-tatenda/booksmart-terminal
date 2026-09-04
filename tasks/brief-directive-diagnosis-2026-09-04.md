# Brief directive diagnosis, 2026-09-04

Why the mech brief reads `BALANCE / stand aside / 0.30` three cycles in four, how the signal path
consumes that, and the two follow-ups that stop at the effort boundary.

## STATUS

**STATUS:** Item 1 CLOSED on the measurement branch of `diagnose`; nothing in `src/` changed. Items 2
and 3 PLANNED and STOPPED at the effort boundary: both need `src/` edits and red-first tests, this
session is Fable 5.1 at max, and the operator's instruction of 2026-09-04 was "if large code edits are
needed stop after planning for the effort/model change". Five doctrine questions are the operator's
(OPEN, §5).
**LAST UPDATED:** 2026-09-04
**DONE:**
- `docs/work-inventory.md`: D504 allocated for this diagnosis, `106aa3cb`.
- This file, `docs/market-dynamics-ledger.md` §8.36, `tasks/lessons.md` 2026-09-04 entry and the
  STATUS correction in `tasks/fix-plan-2026-08-20.md`: the commit that adds this file.
**NEXT:** the operator rules OPEN 1 to 5 in §5. Then a `high` session on Opus starts item 2 at §6
step 1. Item 3 (§7) waits on OPEN 1, because the resolving event is a doctrine choice and the script
scores whatever event is chosen.
**DECIDED:**
- Item 1 verdict: starvation, not a cascade defect. The BALANCE share is the arithmetic of the D378
  neutral quantile, the accepted ES clock stall (DE-1), and a cascade in which SVI is the only carrier
  of direction. §3.2.
- Item 2 scope: the emission DECISION is already persisted in `signal_attempts.decision_json`. Only
  the INPUTS snapshot is missing, on the emission side and on the directive side. §6.
- Item 3 harness: `src/booksmart/research/episode_outcomes.py` gains `first_touch_race`, and
  `scripts/score_directives.py` is the tracked entry point, sibling of
  `scripts/score_episode_outcomes.py`. §7.
- The F1 inconsistency (§3.5) is real and bounded at 2.5% of cycles. It is OPEN 2 rather than a fix,
  because the change is to a regime cascade whose product is prose a trader reads.
- No `src/` edit and no test in this session, per the model-routing rule.
**OPEN:** §5.

## 1. The question

Operator, 2026-09-03: the ES brief at about 17:00Z read `Directional evidence is unresolved and price
remains balanced; stand aside until VALUE_ACCEPT:ABOVE@VAH fires. Confidence: Stand-aside ·
Probability: 0.30` during a strong up-trend, and "it's inaccurate most of the time", on all three
products. The sequencing the operator accepted: (1) `diagnose` on `_select_regime`, since
`dimensions_aligned` and the tier clamp both hang off its output; (2) emission-component
persistence, plan only; (3) Brier scoring of the brief, plan only.

## 2. Phase 1: the probes, with the prediction stated before each

All against the production Timescale (`booksmart_data` and `public` schemas) through
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart`.
Regime probes: directives created at or after 2026-08-26 00:00Z, which is the first full day after
the D378 calibration went live, 553 rows (ES 185, GC 184, NQ 184). Race probe: 2026-08-21 onward, the
post-fix era. The SQL was throwaway in the session scratchpad; §10 records each probe as its tables,
join and grouping, and item 3 promotes the race to a tracked script, which is the durable fix.

| probe | prediction if the hypothesis holds | result | verdict |
|---|---|---|---|
| A: funnel each cycle's persisted inputs through the branches of `_select_regime` | if the cascade falls through wrongly, a material share of BALANCE rows carry what a directional branch needs | 69 of 70 directional regimes came through a healthy directional SVI finding; of the 121 cycles with one, 69 reached a directional regime and all 52 losses attribute to a named clause (§3.1) | refuted: the cascade does what it says |
| B (H1): `flow_regime` against `instant_regime` in `svi_metrics` | if the smoothed regime lags the instant one, its directional share sits well below it | directional share flow/instant: ES 37.2/38.7, GC 36.0/38.5, NQ 29.8/26.7... see note | refuted |
| C (H2): share of ES cycles whose `svi` dimension is degraded, by session | if the volume clock is the cause, degraded concentrates Asia > London > NY | ES 59/72 (81.9%), 18/57 (31.6%), 7/56 (12.5%), 84/185 overall (45.4%); GC 12.0% | confirmed, ES-dominant |
| D (H3): flow-vote `agreement` shares, then the F1 counterfactual | if COHERENT is its own bottleneck, most SVI-directional cycles with a same-side dominant fail it | COHERENT ES 20.0%, GC 34.8%, NQ 26.6% of all cycles; but same-side SVI-directional cycles reached COHERENT 18/20, 36/36, 34/34 | COHERENT is scarce because SVI findings are scarce, not a gate of its own |
| E (H4): R6 attribution, SVI-CHOPPY clause against the value-area clause | if R6's rise on ES after calibration is the CHOPPY label, the SVI clause dominates | ES R6 55 = 10 CHOPPY + 45 value-area; GC 43 = 14 + 29; NQ 67 = 23 + 44 | the value-area clause dominates and is independent of SVI |
| F: first-touch race at the T3 bar inside 60 min, every directive since 08-21 | WAIT's P(neither) well above the stated 0.30; alt1's realised rate below 0.40 | WAIT P(neither) ES 0.435, GC 0.267, NQ 0.515 (§3.4) | confirmed on ES and NQ, refuted on GC |

Note on probe B: the pairs are (flow, instant) with n 2,042 / 2,918 / 2,009 buckets; NQ reads 26.7
flow against 29.8 instant. On no product does the smoothed regime sit materially below the instant
one, and CHOPPY is 7.9 / 9.9 / 16.6%.

### 2.1 Premise (Phase 2)

- `AI_BRIEF_MODE=mech` since 2026-08-05. Every brief in the window is the directive engine, no LLM.
- D378 recommendation 1 IS applied: `aa45128a` (2026-08-24) sets `neutral_threshold` per product in
  the three templates, live from the 08-25/26 restarts (`config/` is a bind mount read once per
  process). Measured effect: ES `instant_regime` non-directional 86.1% → 56.2%, GC flat as the
  control. `tasks/fix-plan-2026-08-20.md` STATUS said "recommended and unapplied" and was corrected
  today.
- DE-1 (per-session bucket for the overnight clock) is CLOSED, ratified 2026-08-22, as accepted
  behaviour (`tasks/operator-rulings.md:1473-1480`). The ES stall is therefore a design consequence
  and not an open fix. Its brief-side consequence was never stated at closure; §3.2 item 2 states it.
- The emission decision is persisted. `signal_attempts.decision_json` carries
  `EmissionDecision.to_json()` (gates, components, net, tier, mode, construction fields) on every
  attempt that reached the decision: since 08-21 EMITTED 157/157, GATED 66/66, NO_SIGNAL 0/4,018,
  SKIPPED 0/36. An earlier statement in this session that the components are "persisted in no table"
  was wrong; it searched column names. `tasks/lessons.md` 2026-09-04.
- The brief text is the BALANCE template verbatim (`mech_directive.py:183-184`), so the renderer is
  not a suspect.

## 3. Findings

### 3.1 The funnel, post-calibration, 553 cycles

| product | cycles | SVI healthy and directional | dominant NONE | dominant opposite | TIE | dominant same side | of those COHERENT | reached a directional regime | any directional regime |
|---|---|---|---|---|---|---|---|---|---|
| ES | 185 | 29 | 4 | 2 | 3 | 20 | 18 | 17 | 17 (9.2%) |
| GC | 184 | 53 | 0 | 2 | 15 | 36 | 36 | 29 | 30 (16.3%) |
| NQ | 184 | 39 | 4 | 0 | 1 | 34 | 34 | 23 | 23 (12.5%) |

Regime shares over the 553: BALANCE 421 (76.1%), COILING 62 (11.2%), directional 70 (12.7%).

Reading. Sixty-nine of the 70 directional regimes came through the left-hand column. A healthy
directional SVI finding is a de-facto hard prerequisite for any directional read, and from there the
conversion is 57% (69/121). The 52 losses: TIE 19 (GC 15), the R6 value-area clause after a COHERENT
vote 18 (NQ 11, GC 6, ES 1), dominant NONE 8, dominant opposite 4, COHERENT missed 2, other 1. The
reversal branch produced one regime in 553 cycles.

### 3.2 Ranked causes, with sizes

1. **The neutral quantile, by construction.** D378 set `neutral_threshold` at GC's p57.71 and
   transposed it per product, so at most about 42% of buckets can be directional, and the measured
   `flow_regime` directional share is 37.2 / 36.0 / 26.7. Every directional regime needs one of those
   buckets at the cycle boundary. This is a recorded calibration and not a defect; it is the ceiling.
2. **The ES clock stall, accepted.** `_svi_stale_class` (`mech_dimensions.py:163-193`) returns
   `stale_clock` whenever the freshness meta is not `live`, the dimension DEFERs, and
   `fuse_flow_vote` (`fusion.py:230`) maps a degraded SVI to WARMING before any leg is counted. That
   is 45.4% of ES cycles, 81.9% in Asia. DE-1 ruled the slow overnight clock correct. What the ruling
   did not say: in Asia four ES briefs in five cannot be anything but BALANCE whatever price does,
   because the only carrier of direction has no finding.
3. **R6's value-area clause** (`mech_directive.py:554-565`): fires when `pt is None` and price sits
   inside value within 25% of the range from POC. It is independent of flow and fired on 118 of the
   553 cycles (ES 45, GC 29, NQ 44), which is why R6 rose on ES after the calibration lowered CHOPPY.
   R6 fired 165 times in all and R3 31; the two co-fire and were not separated.
4. **Losses inside the cascade**: TIE 19, dominant NONE or opposite 12, R6 after COHERENT 18. TIE is
   `dominant_side` returning `"TIE"` when long and short alignment scores are equal and positive
   (`fusion.py:189-193`), and the continuation branch requires `dominant` to be a side. GC pays most
   of it (15 of 53).
5. **The reversal branch is inert**: 1 regime in 553. Mechanism, not measured clause by clause: the
   states that feed the reversal count (DIVERGENT delta, ABSORBING SVI) are the states R3 fires on
   (`:516-520`), and R3 is WAIT-class, which forces `regime="BALANCE"` before the cascade's answer is
   used. Reversal setups are pre-empted into WAIT.
6. **The F1 inconsistency** (§3.5): at most 14 of 553 cycles (2.5%).
7. **Price trend is a veto and never a carrier.** `pt` opposed blocks continuation (`:832`) and
   `pt is None` enables R6's value clause, but no branch produces a directional regime from price
   alone. A strong price trend with balanced flow reads BALANCE, and the BALANCE prose then asserts
   "price remains balanced", which the fall-through never tested. That sentence is the operator's
   17:00Z complaint in one line: the claim is about price, the evidence was about flow.

### 3.3 The operator's day, ES 2026-09-03

| time (Z) | regime | conviction | p | SVI state | dominant | agreement | delta | rule fired | why |
|---|---|---|---|---|---|---|---|---|---|
| 13:00 | CONTINUATION_UP | WEAK | 0.45 | DRIFT_LONG | LONG | COHERENT | TRENDING | none | the one directional read of the day |
| 14:00 | BALANCE | WAIT | 0.35 | NEUTRAL, healthy | LONG | COHERENT | TRENDING | none | §3.5: fusion let SVI abstain, the cascade re-imposed it |
| 15:00 | BALANCE | WAIT | 0.30 | CHOPPY | | | | R6 | SVI clause |
| 16:00 | BALANCE | WAIT | 0.30 | | | | DIVERGENT | R3 | |
| 17:00 | BALANCE | WAIT | 0.30 | NEUTRAL | SHORT | COHERENT | UNREWARDED | none | the operator's example: no rule fired and no branch had a carrier |
| 18:00, 19:00 | BALANCE | WAIT | 0.30 | | | | DIVERGENT | R3 | |
| 20:00 | BALANCE | WAIT | 0.30 | NEUTRAL | LONG | INCONCLUSIVE | | R6 | value-area clause: `pt is None`, price near POC |
| 22:00 (x2) | BALANCE | WAIT | 0.30 | | | | | | warm-up |

Whether `pt` was set at 17:00 and what `trend_1h` read at 20:00 cannot be recovered: the directive's
`SynthInputs` are not persisted. That is the concrete justification for item 2's directive half.

### 3.4 Calibration of the stated probabilities (probe F)

Every directive since 2026-08-21, race to the research T3 bar (GC 9.00, ES 7.50, NQ 56.25 points)
inside 60 minutes from the last `minute_bars` close at or before the anchor. 762 rows in 18 cells.

| product | bias | conviction | alt1 | p | alt1 p | n | up first | down first | neither |
|---|---|---|---|---|---|---|---|---|---|
| ES | LONG | WEAK | SHORT | 0.45 | 0.30 | 9 | 4 | 4 | 1 |
| ES | NEUTRAL | WAIT | LONG | 0.30 | 0.40 | 174 | 45 | 45 | 84 |
| ES | NEUTRAL | WAIT | LONG | 0.35 | 0.35 | 13 | 4 | 8 | 1 |
| ES | NEUTRAL | WAIT | SHORT | 0.30 | 0.40 | 43 | 13 | 12 | 18 |
| ES | NEUTRAL | WAIT | SHORT | 0.35 | 0.35 | 9 | 6 | 2 | 1 |
| ES | SHORT | WEAK | LONG | 0.45 | 0.30 | 11 | 5 | 2 | 4 |
| GC | LONG | MODERATE | SHORT | 0.60 | 0.20 | 6 | 3 | 1 | 2 |
| GC | LONG | WEAK | SHORT | 0.45 | 0.30 | 6 | 1 | 3 | 2 |
| GC | NEUTRAL | WAIT | LONG | 0.30 | 0.40 | 149 | 63 | 48 | 38 |
| GC | NEUTRAL | WAIT | LONG | 0.35 | 0.35 | 18 | 6 | 8 | 4 |
| GC | NEUTRAL | WAIT | SHORT | 0.30 | 0.40 | 54 | 10 | 27 | 17 |
| GC | SHORT | WEAK | LONG | 0.40 | 0.35 | 13 | 7 | 4 | 2 |
| NQ | LONG | WEAK | SHORT | 0.45 | 0.30 | 12 | 2 | 3 | 7 |
| NQ | NEUTRAL | WAIT | LONG | 0.30 | 0.40 | 186 | 49 | 34 | 103 |
| NQ | NEUTRAL | WAIT | LONG | 0.35 | 0.35 | 21 | 8 | 7 | 6 |
| NQ | NEUTRAL | WAIT | SHORT | 0.30 | 0.40 | 21 | 6 | 6 | 9 |
| NQ | NEUTRAL | WAIT | SHORT | 0.35 | 0.35 | 9 | 3 | 2 | 4 |
| NQ | SHORT | WEAK | LONG | 0.45 | 0.30 | 8 | 1 | 2 | 5 |

Pooled WAIT cells: ES n=239, up 28.5% / down 28.0% / neither 43.5%; GC n=221, 35.7 / 37.6 / 26.7;
NQ n=237, 27.8 / 20.7 / 51.5. Stated "neither" is 0.30 to 0.35 on all three. Directional cells
pooled, n=65: named side's bar first 18 (27.7%), the opposite bar first 24 (36.9%), neither 23;
stated 0.40 to 0.60. Eighteen against twenty-four is p of about 0.44 two-sided.

Three things this table settles and one it cannot.
- The brief's probabilities are five constants: `base_p` per conviction, then
  `alt1_p = _round05(0.6 x (0.95 - primary_p))` and `alt2_p` the remainder (`mech_directive.py:731-733`).
  A Brier score of the brief is therefore a score of **cell assignment**, and the reliability term is
  the whole of it within a cell.
- GC's alternative ordering carries direction (alt LONG: up 42% against down 32%; alt SHORT: 19%
  against 50%). ES's and NQ's carry none. Reliability terms against each product's own base rate: GC
  0.008 and 0.014, ES 0.054, NQ 0.088.
- On ES and NQ the stand-aside constant is wrong in the dangerous direction: "0.30" reads as a 70%
  chance of a move the trader is not positioned for, when 44% to 52% of the time nothing reaches a bar.
- What it cannot settle: whether the NQ "neither" majority is a property of the brief or of a 56.25
  point bar that is wider in ATR terms than ES's 7.50. §7 scores an ATR-normalised bar alongside.

### 3.5 The F1 inconsistency

D435's F1 rule: a healthy NEUTRAL leg abstains, so `fuse_flow_vote` can return COHERENT on the other
legs. `_select_regime`'s continuation branch (`:824`, `:832`) then requires `svi_state` in
`{TRENDING_LONG, DRIFT_LONG}` (or the SHORT set) on top of `dominant` and `COHERENT`, which re-imposes
the SVI condition the fusion layer had just relaxed. Upper bound on cycles lost, counted as dominant
same-side and COHERENT and SVI healthy-NEUTRAL: ES 6 (delta UNREWARDED 5, TRENDING 1), GC 3, NQ 5, so
14 of 553. The 14:00Z row in §3.3 is the TRENDING one. Real, and small; the fix is one condition in
one branch, and it changes what the trader reads, so it is OPEN 2 rather than applied.

### 3.6 How emission consumes it

Signals emitted since 08-21 from a WAIT brief: 39, all LOW, no MEDIUM, no HIGH. From a directional
brief: 100 LOW, 28 MEDIUM, 0 HIGH. `_clamp_cap(aligned)` hard-caps the tier at LOW when
`brief_dimensions_aligned <= 1`, and a WAIT brief carries 0 or 1. So the BALANCE share is not only a
brief-quality problem: it is the ceiling on the tier of every signal, and it is why no HIGH tier has
been emitted in the post-fix era. The full consumption path was written up earlier in this session and
is not repeated here; the directive's `bias`, `conviction` and `dimensions_aligned` are the three
fields the adapter (`orchestrator.py:1935-1992`) reads.

## 4. The control

GC runs the same code, took the same calibration on the same day, and its clock is healthy (12.0%
degraded). It reaches a directional regime on 16.3% of cycles against ES 9.2% and NQ 12.5%, and its
WAIT constants are close to calibrated. So the cause alleged for ES alone, the stall, is absent on the
healthy product and present on the sick one, which is the shape a cause has to have; and the cause
alleged for all three, the quantile ceiling, is present on GC too, and GC still reads BALANCE on about
two cycles in three. Both survive the control. H1 and "COHERENT as its own gate" do not: the healthy
product has the same flow/instant relationship and the same COHERENT conversion.

## 5. OPEN: the operator's to rule

Each is a decision whose product is text a trader reads or a calibration recorded as doctrine.
Recommendations are mine and stay mine if taken.

1. **The resolving event and horizon for scoring the brief** (gates item 3). Recommended: the
   primary hypothesis's bar first within 60 minutes, at T3 and at 1 x hourly ATR, with stand-aside
   resolved as "neither bar". A different event changes the numbers, not the shape.
2. **Whether the cascade honours F1**: a delta-led COHERENT vote with SVI healthy-NEUTRAL becomes a
   CONTINUATION read instead of BALANCE. Effect at most 2.5% of cycles. Recommended: yes, for
   consistency with D435; the code is one condition and the emission consequence is bounded, because
   `dimensions_aligned` on those cycles is what it already is.
3. **The BALANCE sentence.** It claims "price remains balanced" on evidence about flow. Recommended
   now: render what was tested, for example "Flow is unresolved; price trend {trend_1h}; stand aside
   until ...". Whether price trend may also CARRY a regime (a `TREND_UP_UNCONFIRMED` read at WEAK) is
   a larger doctrine change and should wait for item 3's scores.
4. **The neutral quantile** (p57.71). It sets the ceiling at about 42% directional. Recommended: do
   not move it on this evidence. Lowering it trades coverage for false directional reads, and the
   directional cells already resolve the named side first only 28% of the time.
5. **The WAIT probability.** "0.30" has no defined event and is miscalibrated on two products under
   the natural reading. Options: (a) drop "Probability" from stand-aside briefs; (b) print the
   measured per-product base rate from the item 3 script, re-measured monthly; (c) keep the constant.
   Recommended (a) until (b) has a script behind it; (c) is the current state and is the one that
   misleads.

## 6. Item 2 plan: persist the inputs snapshot

**Scope, reduced from the sequencing.** The decision is already persisted (§2.1). What is missing is
the two INPUT snapshots, without which §3.3's `pt` question and the panel-versus-brief split of E1 are
unanswerable after the fact.

**Design.** Same pattern as the `construction` fields: a key that is present only when set, so the
legacy 7-key payload stays byte-identical.

1. `src/booksmart/signals/emission.py`: `EmissionDecision` (`:94-126`) gains
   `inputs: dict[str, object] | None = None`; `to_json()` adds `out["inputs"] = self.inputs` when it
   is not `None`, next to the construction block.
2. `src/booksmart/ai/orchestrator.py:1985`: `return replace(decision, mode=self._emission_mode,
   inputs=_emission_inputs_snapshot(inputs))`, where the snapshot is the JSON-scalar fields of
   `EmissionInputs`: `panel_aligned`, `panel_opposed`, `brief_bias`, `brief_conviction`,
   `brief_dimensions_aligned`, `brief_malformed`, `alt_biases`, `bias_status`, `flipped_to_bias`,
   `veto_reason`, `aligned_onset_direction`, `construction_mode`. Not the construction object, which
   the decision already carries. `dataclasses.asdict` filtered to scalars and lists is fewer lines
   than a hand-built dict.
3. Directive side: `staging_mech_directives` gains `inputs_json TEXT NULL` via
   `alembic/versions/0044_mech_directive_inputs.py` (latest is 0043); the ORM model (grep
   `staging_mech_directives` under `src/booksmart/`) gains the column; the writer in
   `src/booksmart/signals/repository.py` (near `:635`) takes `inputs_json: str | None = None`; the
   caller that builds `SynthInputs` (`mech_inputs.py:325-342`) passes
   `json.dumps(dataclasses.asdict(synth_inputs), default=str)`. About twenty scalar fields, small.

**Commits, in order, red first.**
1. Red: `tests/signals/test_emission_decision.py`, two arms: `to_json()` with `inputs=None` equals the
   existing 7-key payload (this arm exists at `:641`, `:738`, `:758`; do not duplicate it), and
   `to_json()` with `inputs` set carries them under `"inputs"`. Green: step 1 above.
2. Red: `tests/signals/test_emission_wiring.py`, through the seam the payload is written to: the fake
   repository's `record_attempt` receives `decision_json` whose `inputs.panel_aligned` equals the
   panel value the test fed. Assert on the persisted payload, never on the orchestrator's private
   state. Expect the legacy arm at `:180` to stay byte-identical (legacy mode records no decision at
   all) and any shadow/enforce arm that compares the whole payload to need the new key, which is an
   ASSERT edit caused by a behaviour change and not a change detector. Green: step 2.
3. Migration 0044 and the model column, alone.
4. Red: a repository test on `bd_session` (the `tests/conftest.py` fixture) that writes a directive
   with `inputs_json` and reads back `trend_1h`, `price` and `dominant_side`. Green: step 3's writer
   and caller.

**Mutations to run after green** (`pin-the-defect`): delete the `inputs` line in `to_json`; drop
`panel_aligned` from the snapshot; make the writer ignore its new kwarg; misspell the column in the
model. Each must be killed by the arm named for it.

**Deploy.** `src/` and `alembic/` both need the image; `deploy.ps1` migrates from the fresh image
before the recreate. No live mount is touched. Verification after deploy:
`select count(*) filter (where decision_json::jsonb ? 'inputs'), count(*) from
booksmart_data.signal_attempts where created_at > '<deploy time>' and decision_json is not null;` and
`select count(*) from booksmart_data.staging_mech_directives where inputs_json is not null and
created_at > '<deploy time>';`. Both non-zero within an hour.

**Effort.** `high` on Opus. Four commits plus the migration. No STOP condition is near it.

## 7. Item 3 plan: score the brief with Brier

**Gate.** OPEN 1. The script scores whichever event is ruled; the default below is the recommendation.

**Harness.** `first_touch_race(bars, ref_close, distance, horizon_minutes)` in
`src/booksmart/research/episode_outcomes.py`, next to `favourable_excursion` (`:110`), returning one
of `UP`, `DOWN`, `NEITHER`, `AMBIGUOUS` (both bars inside the same minute; report the count and
exclude from scoring, since minute resolution cannot order them). `scripts/score_directives.py`
reads `staging_mech_directives` and `public.minute_bars`, builds the forecast vector over
`{UP, DOWN, NEITHER}` from `bias → primary_p`, `alt1_bias → alt1_p`, `alt2_bias → alt2_p` with NEUTRAL
mapped to NEITHER, and scores the brief **as written**: the 0.05 unassigned mass is reported on its
own line and not renormalised. `docs/emission-threshold-recommendation-2026-09-01.md` §8 says the race
"is the only piece with no home yet"; this gives it one, and EI-2's replay shares it.

**Score.** Multiclass Brier per row, `sum_k (f_k - o_k)^2`. Because the forecasts are constants within
a cell, the cell (product x bias x conviction x alt1 order) is an exact forecast bin, so the Murphy
decomposition is exact: reliability, resolution and uncertainty per product, and the skill score
`1 - BS / UNC` against the product's own climatology. Report per product; split RTH against
overnight; run at T3 and at 1 x hourly ATR computed from `minute_bars` (self-contained; a join to
`signal_attempts.atr_points` is the alternative and needs a nearest-attempt match). If the two bars
disagree on the sign of the skill score, the result is bar-dependent and the report says so.

**Registered predictions**, from §3.4, so the first run is a verdict: ES and NQ WAIT cells have
negative skill against climatology; GC's WAIT cells near zero with positive resolution from the alt
ordering; directional cells resolve the named side first at about 28%.

**Tests, red first.** The race on synthetic bars: up first, down first, neither, same-minute
ambiguity. The score: a perfect forecast scores 0, a climatological forecast scores UNC, and the
decomposition identity holds on a small fixed table. The mapping: NEUTRAL bias to NEITHER.

**Effort.** `high` on Opus. Three commits: harness with tests, script, first report written to
`docs/brief-brier-<date>.md` with the `!docs/` un-ignore line.

## 8. Ruled out

- A wrong fall-through in `_select_regime` (probe A: every loss attributes to a clause that says what
  it does).
- `flow_regime` lagging `instant_regime` (probe B).
- COHERENT as an independent bottleneck (probe D, and the control).
- SVI CHOPPY as the driver of R6 (probe E: the value-area clause is three quarters of it).
- D378 recommendation 1 not live (premise: `aa45128a`, measured on `instant_regime`).
- Emission components not persisted (premise: `decision_json`).
- A renderer defect (the prose is the template).

## 9. Completion criteria

Item 1, met: the probe table with predictions stated before the run; ranked causes with sizes; the
control; the records written (this file, ledger §8.36, the lessons entry, the fix-plan correction,
D504). Verification: `git log --oneline -2 -- tasks/brief-directive-diagnosis-2026-09-04.md
docs/market-dynamics-ledger.md tasks/lessons.md tasks/fix-plan-2026-08-20.md docs/work-inventory.md`.

Items 2 and 3, for the `high` session: every red commit precedes its green in history; every mutation
in §6 and §7 killed and reported; `PYTHONPATH=src python -m pytest tests -q` and
`python -m ruff check --no-cache src scripts tests` shown; the two post-deploy queries in §6 non-zero.

## 10. Re-running the probes

Column names below are the ones read this session; confirm `staging_mech_directives` with `\d`
before re-running, because its columns were read through the probe output and not from the DDL.

- **A, D, E (funnel and rules):** `booksmart_data.staging_mech_directives` (created_at, instrument,
  regime, bias, conviction, rules fired, the SVI state) joined to the same-cycle
  `booksmart_data.staging_fusion_panels` (`flow_vote::jsonb ->> 'agreement'`, `->> 'direction'`,
  dominant side, per-dimension state and degraded flag), grouped by product and by the branch
  condition. Filter `created_at >= '2026-08-26'`.
- **B:** `booksmart_data.svi_metrics`, `flow_regime` against `instant_regime`, share in
  `{DRIFT_*, TRENDING_*}` per instrument over the same window.
- **C:** the `svi` dimension's degraded flag in the panel, bucketed by session on `created_at` in
  UTC: Asia 22:00 to 07:00, London 07:00 to 13:30, NY 13:30 to 22:00.
- **F:** for each directive, the last `public.minute_bars` row with `timestamp <= created_at` for
  the instrument gives the reference close; walk the next 60 rows and take the first whose `high >=
  ref + d` or `low <= ref - d`, d = 7.50 / 9.00 / 56.25. Group by product, bias, conviction,
  alt1 bias, primary p, alt1 p.

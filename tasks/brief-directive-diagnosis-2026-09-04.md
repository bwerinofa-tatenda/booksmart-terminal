# Brief directive diagnosis, 2026-09-04

Why the mech brief reads `BALANCE / stand aside / 0.30` three cycles in four, how the signal path
consumes that, and the two follow-ups that stop at the effort boundary.

## STATUS

**STATUS:** **CLOSED.** Item 1 closed on the measurement branch of `diagnose`. Rulings 3 and 5
APPLIED and committed; **ruling 2 DROPPED by the operator on a recommendation of mine (§5.8), so
nothing in this plan is now open.** Item 2 SHIPPED, all four steps plus one arm the mutation pass
found missing (§6.1). Item 3 COMPLETE: the driver, the report at `docs/brief-brier-2026-09-04.md`,
the DE-52 to DE-55 sweep, and two ledger entries (§7.2).
**Item 3 gained a fourth commit (§7.3) pricing the recalibration it recommended, and the price
WITHDREW that recommendation: 129 directional rows cannot support a specific subtraction, and the
change worth making is the stand-aside constant instead.** That same measurement is what decided
ruling 2 against itself.
**LAST UPDATED:** 2026-09-06, ninth pass. The plan stays CLOSED; this pass corrected two STATUS
fields that had gone stale against the file's own later edits (DEPLOY and OPEN, each marked in place)
and opened **DE-59** for the one finding this thread produced and never wrote down.
**DONE:**
- `docs/work-inventory.md`: D504 allocated for this diagnosis, `106aa3cb`.
- This file, `docs/market-dynamics-ledger.md` §8.36, `tasks/lessons.md` 2026-09-04 entry and the
  STATUS correction in `tasks/fix-plan-2026-08-20.md`: `eed28d5d`.
- The rulings folded into the plans (§5, §5.6, §7) and four deferred-evaluation rows opened,
  DE-52 to DE-55, all gated on item 3's first report: `aac9b29f`.
- Rulings 3 and 5, red `1a7eb547` then green `2190ce0b`. Baseline before the change and the suite
  after it both read 7470 passed, 1 skipped, 26 deselected; ruff `--no-cache` clean; six mutants
  applied and all six killed (§5.6).
- §3.6's WAIT-brief emission split refuted and corrected against `signal_attempts`, §5.7 written,
  D504 amended and the ruling register updated: `1019bc9b`, `677e5b8b`.
- Item 2 steps 1 and 2 (§6). `EmissionDecision.inputs` plus the present-only `to_json` key, red
  `00cf8337` green `8009f758`; the adapter stamping `snapshot_inputs(inputs)`, red `bda7f8bc` green
  `2d2a6fdb`. The twelve snapshot field names live in `emission.py` beside the dataclass they read,
  not in the orchestrator.
- Item 2 steps 3 and 4 (§6.1). Migration 0044 and the model column `103f0ba4`, its schema
  qualification fixed at `b287c3ae`; the repository writer and both orchestrator call sites, red
  `3e4028e0` green `2fc3f8ae`; the shadow cycle's own arm `b50ee805`, which closed the one mutant
  that survived. Full suite 7483 passed, 1 skipped, 26 deselected; ruff `--no-cache` clean; seven
  mutants applied, seven killed after the arm landed.
- Item 3 commit 1 of 3 (§7.1). `first_touch_race` and `RaceVerdict`, red `3e962f70` green
  `7647d909`. `tests/research tests/scripts` 317 passed; ruff `--no-cache` clean on the touched
  directories; eight mutants applied, eight killed. Two deviations from the plan, both recorded in
  §7.1: the signature follows `score_episode`'s window convention, and there is a fifth verdict
  UNSCORABLE, because an untouched open horizon is not a NEITHER.
- Item 3 commits 2 and 3 (§7.2). Prefactor `de8a41b0` moving `BAR`, `_window_complete` and
  `forward_window` into the library, which forced no test edit at all. Driver red `f5ce59aa`,
  tightened `a4cba512`, green `94cad346`. The holed-hour ATR defect, red `10339809` green
  `90212a65`, which deleted the hand-rolled bucketing for the shipped `atr_from_minute_bars`. The
  fill-floor boundary pair `970cd796`. The instrument-key join, red with a control arm `7c7de04a`
  green `ea0910bd`. Second prefactor `806bc54f` extracting `climatology`, again with no test edit.
  The sweep tables, red `7e0d742f` green `36e32762`.
- Item 3's outputs. Report and un-ignore line `8f4a551a`; the DE-52 to DE-55 sweep written into
  `docs/work-inventory.md` at `485e8b24`; ledger §8.37 and §8.38 at `7d0d1809`; four lessons at
  `38084bfe`. Full suite **7532 passed, 1 skipped, 26 deselected**; `ruff --no-cache src scripts
  tests` clean; **26 driver mutants applied and 26 killed**, plus the 8 on the race harness.
- Item 3 commit 4 (§7.3), the recalibration ceiling. Red `aaa17dd9`, green `e12f85b3`. Full suite
  **7541 passed, 1 skipped, 26 deselected**; `ruff --no-cache` clean; Vale clean. Measured ALL skill
  -0.022 against a ceiling of +0.023 and a leave-one-out of -0.002, matching the prediction written
  into this block before the run. Report §9, ledger 8.39, DE-52 amended and DE-54 strengthened.
- The held mutation pass, run once the peer confirmed its deploy build had finished (image Created
  `2026-09-04T17:47:43Z`, products started `17:48:38Z`). Driver extended to D25 to D32 over the four
  new guards, and the **whole** set re-run rather than only the additions, because a guard added in
  front of an existing one can revive its mutant. **34 applied, 34 killed, all 34 restored**, and
  the original 26 still kill. `scripts/` and `src/` verified clean afterwards.
**NEXT:** **Nothing is running or dispatched, and this plan stays closed. One thing is OFFERED and
unanswered:** scoring DE-59's 466 paired rows, which needs the operator's word rather than a gate,
because it is new work rather than the completion of anything here. It is the cheapest item in the
thread: extend `scripts/score_directives.py` to read the four `brain_*` columns, at `high` on Opus,
no spec, no schema change, no deploy.
Both items that stood here are resolved: the mutation pass ran (see DONE, 34 of 34), and ruling 2
was dropped (§5.8). Item 3 closed at `38084bfe`. The three things it opened, each already recorded
where it belongs rather than carried here: the directional
probabilities are about 15 points high and recalibrating them is emission-path work, so it is the
operator's (§7.2 and ledger 8.37); `trend_1h` wants persisting on the staging row to unblock DE-55,
which is one column on the write path item 2 built; and DE-54 wants a second run of
`scripts/score_directives.py` at least four weeks after 2026-09-04, with its decision rule already
written into the register row so that run is a verdict. **DE-52 now also carries ruling 2's reopen
trigger** (§5.8), because its subject is the directional arm's measured quality and that is the
whole of the objection; DE-54's four-week re-run is the vehicle that fires it, since one run of the
script answers both.
**The one thing worth doing next, and it is unstarted rather than open:** if emission volume is a
live concern, the number is `MECH_WAIT`'s 3,748 declines, not ruling 2's 14 cycles. A breakdown of
what those declines are made of is a measurement over `signal_attempts` and needs no ruling.
Standing note for any successor: `signal_attempts`
carries no `cycle_id`, so a signal still cannot be joined to the directive that produced it, and that
absence is what let §3.6's bad join stand. Item 2 did not close that; it made each side
self-describing instead.
**DEPLOY: SHIPPED 2026-09-04, and the sentence that stood here until 2026-09-06 was STALE.** It read
*"rulings 3 and 5 and all of item 2 are in `src/`, so they need the image and are not live"*, which
described the state at this file's first commit (`eed28d5d`, 09:52Z) and was never updated, even
though the DONE block above it cites the image that superseded it. Read it as history. The hold
("we'll hold the deployment until the other sessions are done", peer session `c1764a7a`, corrected
`66bc32bc` once 0044 existed) was LIFTED the same day, and the COB pre-deploy REJECT that was the
standing blocker cleared with it. Everything here is live: image Created `2026-09-04T17:47:43Z`,
products started `17:48:38Z`, which is the same build the held mutation pass waited on.

**§6's verification queries, run 2026-09-06, and they answer differently.** The DIRECTIVE half is
confirmed working: of the staging rows created after `17:53Z`, **9 of 9 carry `inputs_json`**, and the
first populated row is `17:49:29Z`, inside the deploy window itself. The EMISSION half is deployed
and **unexercised**: of 52 `signal_attempts` since `17:53Z`, **zero carry `decision_json` at all**, so
none of them carries the new `inputs` key either. That is not a refutation, it is §2.1's own rule
holding (`NO_SIGNAL` rows carry no decision payload, 0 of 4,018 in the earlier window) together with
§3.6's funnel: nothing has reached EMITTED or GATED in about 36 hours of tape. **So the emission
snapshot has had no production exercise, and its query stays unanswered until an attempt reaches a
decision.** Anyone re-running it should check the attempt count first, or a true zero reads as a
broken writer.
**DECIDED:**
- All five doctrine questions, §5, 2026-09-04, every one as I recommended: score the primary
  hypothesis's bar first over 60 minutes; the cascade honours F1; the BALANCE sentence reports what
  was tested while price trend stays a veto; the neutral quantile does not move; the constant
  probability comes off the stand-aside line.
- **Ruling 2 REVERSED and DROPPED, §5.8, 2026-09-04, on a recommendation of mine the operator took.**
  It was ratified in the list above and never written, and §7.3's scoring is what turned it: the
  cycles it would have converted are the ones where `fuse_flow_vote` and the cascade disagree about
  direction, and they would join an arm measuring negative held-out skill on every contract. It is
  2.5% of cycles, so it could not have relieved the starvation that motivated reconsidering it.
  Dropping it removes nothing, because the directional arm is untouched either way.
- Item 1 verdict: starvation, not a cascade defect. The BALANCE share is the arithmetic of the D378
  neutral quantile, the accepted ES clock stall (DE-1), and a cascade in which SVI is the only carrier
  of direction. §3.2.
- Item 2 scope: the emission DECISION is already persisted in `signal_attempts.decision_json`. Only
  the INPUTS snapshot is missing, on the emission side and on the directive side. §6.
- Item 3 harness: `src/booksmart/research/episode_outcomes.py` gains `first_touch_race`, and
  `scripts/score_directives.py` is the tracked entry point, sibling of
  `scripts/score_episode_outcomes.py`. §7.
- The F1 gap (§3.5) is real and bounded at 2.5% of cycles. It became ruling 2, and ruling 2 was
  first HELD (§5.7) and then DROPPED (§5.8). It was called an "inconsistency" here, which implied an
  accident; `git log -S` puts the
  conjunct in `4f960f1b`, the original synthesizer commit, and `928c83c8` pinned it on purpose as
  the Gate-2 fix. It is a design disagreement between two layers, not a slip.
- Rulings 3 and 5 are pure `_build_digest` prose and cannot reach emission, which is why they were
  taken alone. `primary_p` is untouched on the object and in `staging_mech_directives`, so item 3
  scores exactly what it would have scored.
**OPEN: nothing.** This field said *"ruling 2, and it is the only thing for the operator"* until
2026-09-06 and was stale from the moment §5.8 dropped that ruling; the STATUS line at the top of this
block already said so, so the two contradicted each other for two days. Five evaluations are deferred
and every one is a row rather than an open item here: **DE-52** the neutral quantile, which also
carries ruling 2's reopen trigger, **DE-53** the 0.05 of unassigned probability mass (CLOSED),
**DE-54** replacing the removed stand-aside probability with a measured rate, **DE-55** whether a
price trend may carry a regime instead of only vetoing one, and **DE-59**, opened 2026-09-06, which
is the one thing this thread learned and had not written down.

**DE-59 is the reason this file was reopened after it closed, and it is worth the paragraph.** The
DeepSeek reintroduction question that started this whole thread was gated on knowing mech's real
Brier, which item 3 then produced. What was never recorded is that the CONTROL for the follow-on
question already exists in the database: **466 rows carry both engines' directives off identical
inputs**, from the `mech_shadow` era of 2026-07-19 to 08-05, where the synthesizer was canonical and
one reference LLM call fired alongside it. Measured 2026-09-06, and all 466 have `minute_bars` inside
their 60-minute forward window, so item 3's machinery scores them with no new column and no deploy.
No later window can reproduce it: `mech` mode fires no reference call, 0 of 1,753 rows since 08-05.
The two limits are in the row, and both cut against flattering the LLM.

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

⚠️ **The first two sentences here were WRONG and are corrected in place, because ruling 2 turned on
them.** They read *"Signals emitted since 08-21 from a WAIT brief: 39, all LOW, no MEDIUM, no HIGH.
From a directional brief: 100 LOW, 28 MEDIUM, 0 HIGH."* No signal has been emitted from a WAIT brief
at all. `signal_attempts` has no `cycle_id`, so that split can only have come from a time-proximity
join attributing a signal to a neighbouring cycle's brief, and it over-counted as well as
mis-attributed: it totals 167 where the table holds 161.

**Measured 2026-09-04 off `signal_attempts`, which is the instrument that settles it.** By gate since
08-21: `MECH_WAIT` 3,748 NO_SIGNAL, `MECH_POSITION_OPEN` 254, `MECH_BIAS_INVALID` 105,
`SCORE_BELOW_FLOOR` 66 GATED, 161 EMITTED and 36 SKIPPED with no gate. **`MECH_WAIT` appears on zero
EMITTED rows**, which is the point: a WAIT directive is declined outright, so those cycles produce
nothing rather than producing something small. By `decision_json->>'final_tier'`, the 161 EMITTED are
**128 LOW and 33 MEDIUM**, and the 66 GATED are all LOW.

The tier ceiling claim survives that correction on its own evidence. `_clamp_cap(aligned)`
(`signals/emission.py:158`) hard-caps the tier at LOW when `brief_dimensions_aligned <= 1`, and no
HIGH tier has been emitted in the post-fix era: 0 of 161. The full consumption path was written up earlier in this session and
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

## 5. Ruled 2026-09-04, all five as recommended

The operator: *"ill go with your recommendations for the items that are mine to rule include them in
the plans"*, and in the same exchange, for ruling 4, *"add this in the records so that when item 3
scores we automatically bring it up again"*. **These five are decisions I recommended and the
operator ratified, so they stay mine**; a failure in any of them is an authoring failure, not a
ratification one. Recorded as D504. Rulings 3 and 5 bear code, and §5.6 orders it. Ruling 2 was
expected to as well and does not, having been dropped before it was written (§5.8).

**Ruling 1. The resolving event for scoring the brief is the primary hypothesis's bar first within
60 minutes**, at the research T3 distance and at 1 x hourly ATR, with a stand-aside brief resolved
as "neither bar reached". This unblocks item 3, and §7 is written to it. A different event would
change the numbers and not the shape, so this choice is not load-bearing on the diagnosis.

**Ruling 2. The cascade honours F1.** A delta-led COHERENT vote with a healthy NEUTRAL SVI becomes
a continuation read instead of BALANCE, which is what `fuse_flow_vote` already decided one layer
earlier. At most 2.5% of cycles (§3.5).

🔴 **REVERSED AND DROPPED 2026-09-04, §5.8, so this ruling bears no code and never did.** It was
ratified in this list, held once the true gate was measured, and then dropped once §7.3 scored the
arm it would have fed. Read the rest of this paragraph as the record of why it was held, which is
still the correct account of what it takes effect on.

⚠️ **HELD 2026-09-04, unapplied, and the sentence that used to close this paragraph was WRONG.** It
read *"so the emission consequence is bounded and `dimensions_aligned` on those cycles is
unchanged"*, which named the wrong gate and was never measured. `dimensions_aligned` does not decide
emission. `_MECH_WAIT_GATE` does, at `orchestrator.py:3526-3529`: `_CONVICTION_TIER` (`:3455`) maps
STRONG/MODERATE/WEAK and deliberately omits WAIT, so a WAIT directive resolves to `tier is None` and
the candidate is **declined outright** before it can be emitted. Every one of those cycles reads
BALANCE/WAIT today and therefore emits nothing at all. Ruling 2 turns them into
CONTINUATION_UP/WEAK, which is `tier == "LOW"`, which passes the gate. **So it is not a bounded
prose change, it is a change to what the live path emits**, and AGENTS.md puts the trading path at
high blast radius. The details are in §5.6.

**Ruling 3. The BALANCE sentence renders what was tested, and price trend stays a veto for now.**
The current sentence claims "price remains balanced" on evidence that was entirely about flow, which
is the operator's 2026-09-03 17:00Z complaint in one line. The prose is fixed now. Whether a
directional `trend_1h` may CARRY a regime, rather than only veto one, is a new hypothesis class a
trader would act on and waits for item 3's scores: **DE-55**.

**Ruling 4. The SVI neutral quantile does not move.** p57.71 caps directional buckets at about 42%
by construction, and that ceiling is most of why the brief reads BALANCE. Lowering it buys coverage
with false directional reads, and the directional cells already resolve their named side first only
28% of the time, so there is nothing yet to say the extra cycles would be worth having.
**This is not closed, it is deferred to the first scores: DE-52**, opened at the operator's explicit
instruction so that item 3 reopens the question by itself rather than depending on anyone
remembering. The row names what to look at: whether the directional cells show positive Brier
resolution at the current quantile, and what a counterfactual quantile does to §3.1's funnel.

**Ruling 5. The constant probability comes off the stand-aside line.** "Probability: 0.30" names no
resolving event and is miscalibrated by 14 to 22 points on ES and NQ under the natural reading. It
is removed rather than corrected, because a corrected constant is still a constant. Printing a
measured per-product rate instead is option (b) and is deferred until a script produces one:
**DE-54**. The 0.05 of probability mass the three hypotheses never assign is a separate question,
also deferred: **DE-53**.

### 5.6 The three code-bearing rulings, and what they touch

Anchors verified 2026-09-04. All three are in `src/`, so they need the image; none touches a live
mount, `BaseFeed`, or a Rithmic path, and no STOP condition is near them.

| ruling | site | change |
|---|---|---|
| 2 | `mech_directive.py:824` and `:832`, the continuation branch | **HELD, see §5.7.** drop the `svi_state in {...}` conjunct where the vote is already COHERENT and `dominant` is a side, so a healthy NEUTRAL SVI abstains at the cascade exactly as it does at the fusion layer |
| 3 | `_PRIMARY_SENTENCE["BALANCE"]`, `mech_directive.py:183-186` | **APPLIED**, `1a7eb547` red and `2190ce0b` green. the sentence reports the flow finding and the price-trend label separately, instead of asserting balance in price |
| 5 | `_build_digest`, `mech_directive.py:995-999` | **APPLIED**, same pair. the `· Probability: {primary_p:.2f}` suffix is omitted when `conviction == "WAIT"`; every other conviction is unchanged |

**Ruling 3 has one constraint that is easy to violate and expensive to undo.** `_build_digest`'s
docstring records the M3 invariant: every string the digest can emit is a module constant, because
splicing specialist prose into it is a defect this project already shipped once, and
`tests/ai/test_mech_evidence.py` keeps an ASCII-only guard as the leak detector for it. So the new
BALANCE sentence must not interpolate the raw `trend_1h` label. Map it through a module-level dict
of prose constants. The label set is closed and small: `classify_price_regime`
(`indicators/delta/price_regime.py:46`) returns exactly `BALANCED`, `DRIFT_UP`, `DRIFT_DOWN`,
`TRENDING_UP`, `TRENDING_DOWN`, and `trend_1h` is `None` when the ladder has no 1h entry, so six
cases and no default branch. Note that `pt` is set only for the four directional labels
(`:410-411`), which is why `BALANCED` and `None` both leave `pt is None` and enable R6's value
clause; the sentence should say which of the two it saw.

**Ruling 5 is parser-safe end to end, which was checked rather than assumed.** The Telegram brief
parser already treats the probability as optional: `_BRIEF_CONFIDENCE_PATTERN`
(`telegram/formatters.py:1029-1032`) wraps the whole `· Probability: ...` segment in `(?:...)?`, and
the consumer at `:1098-1104` skips the segment when the group is `None`. So the line renders as
`Confidence: Stand-aside` with nothing trailing, and no formatter change is needed.

**Commits, red first, one ruling per pair. Rulings 3 and 5 shipped as one pair, ruling 2 did not
ship.**
1. Ruling 2: **not written**. §5.7.
2. Red `1a7eb547`, green `2190ce0b`, both rulings. Four tests in `tests/ai/test_mech_directive.py`:
   the trending-up BALANCE brief does not say "remains balanced" and does name the trend; the five
   trend inputs produce five distinct sentences while the invalidation is held constant, which is the
   control that stops the distinctness passing for the wrong reason; a WAIT block carries no
   `Probability:` while `primary_p` stays 0.30 on the object; a directional brief still carries it,
   which is the positive control and passed before the change. `_TREND_CLAUSE` is the module dict the
   M3 invariant requires, keyed on `None` plus the four `_TREND_LABELS`, no default, so an unexpected
   label raises rather than leaking. `_build_digest` gained a `price_trend` keyword and the helper in
   `tests/ai/test_mech_evidence.py` follows it, which is arithmetic and not a change-detector signal.

**Mutations, six applied, six killed.** `M1` clause always `None`, `M2` two clauses made identical
(kills distinctness alone, not the trending-up arm), `M3` the old BALANCE constant restored, `M4`
probability always appended, `M5` probability never appended (kills the directional arm, which is why
that arm exists), `M6` the call site stops passing `pt`. All at the digest string the trader reads
rather than at the line a test names. Script and byte-identical restore:
`scratchpad/mutate_digest.py`. `M3` first reported a **skip on an anchor count of zero** because the
pattern was written with CRLF; the file is LF throughout, and a skip printed among five kills is the
shape a mutation pass gets wrong quietly, so re-run it rather than reading the summary line.

**Verification.** `PYTHONPATH=src python -m pytest tests -q` returned **7470 passed, 1 skipped, 26
deselected** on the same baseline as before the change, and `python -m ruff check --no-cache src
scripts tests` returned `All checks passed!`. After deploy, the first BALANCE brief in the Telegram
briefs topic carries no "Probability" on its confidence line and names a trend.

### 5.7 Ruling 2, finished but unapplied

**It is not written and it should not be written without the operator, for a reason my own §5 got
wrong.** The recommendation stands on the merits: `fuse_flow_vote` already decided that a healthy
NEUTRAL SVI abstains rather than contradicts (F1, D435), and the cascade then overrules that decision
one layer later. What was wrong is the blast radius I attached to it, and the error is D298-shaped:
I recommended an order without verifying what the item takes effect on.

**What it actually takes effect on.** `_CONVICTION_TIER` (`orchestrator.py:3455`) maps STRONG, MODERATE
and WEAK and omits WAIT on purpose, its comment saying WAIT "must resolve to NO_SIGNAL not a tier".
`:3526-3529` then sets `failed_gate = _MECH_WAIT_GATE` and returns whenever the bias is not LONG or
SHORT or the tier is `None`. So the at-most-14 cycles in question emit **nothing** today. Ruling 2
makes them CONTINUATION_UP at WEAK, tier LOW, which clears that gate. The change converts silence
into LOW-tier signals on the live path.

**Measured, not reasoned, because the code path only matters if it is the one running.** All three
product containers carry `AI_MECH_CANDIDATE_ENABLED=true` and `AI_BRIEF_MODE=mech`
(`docker inspect` on `booksmart-booksmart-1`, `-es-1`, `-nq-1`), so `_build_mech_candidate` is the
sole signal producer and the micro path is skipped. `signal_attempts` since 08-21 then reads
**`MECH_WAIT` 3,748 NO_SIGNAL against 161 EMITTED, and `MECH_WAIT` on zero EMITTED rows**. That is
the gate binding, with no exceptions in two weeks of tape. §3.6 carries the full table and the
correction of the claim that contradicted it.

**And the conjunct is not an accident.** §3.5 called it an inconsistency, which implies something
nobody chose. `git log -S` puts it in `4f960f1b`, the original synthesizer commit, and
`928c83c8` pinned it deliberately as the Gate-2 fix.
`tests/ai/test_mech_directive_flow_seam.py:185-204`,
`test_a_delta_carried_vote_cannot_reach_a_continuation_regime`, sets svi NEUTRAL/NEUTRAL,
`cumulative_delta` LONG/TRENDING and `trend_1h="TRENDING_UP"` and asserts `regime == "BALANCE"`,
with a comment recording that deleting the requirement passed the whole suite at the time. So
ruling 2 does not add a test, it **rewrites an existing assert**, which is the one edit
`pin-the-defect` treats as evidence rather than as arithmetic.

**The two readings, and only the operator picks.** Either F1's abstention is right and the cascade
should honour it, in which case the Gate-2 test encodes a decision that has since been superseded and
should be rewritten to assert the new behaviour; or the cascade's insistence on SVI as the carrier of
direction is right, in which case F1 and the cascade disagree by design and the fusion layer is the
looser of the two. `docs/standaside-f1-gate2-opus.md:825-849` is a **coverage** finding about that
guard, not an endorsement of it, so it settles nothing here either way.

**If it is taken, the shape is fixed and small.** Drop the `svi_state in {...}` conjunct on both
continuation arms (`mech_directive.py:824`, `:832`) where the vote is already COHERENT and `dominant`
is a side; rewrite `test_a_delta_carried_vote_cannot_reach_a_continuation_regime` to assert
`CONTINUATION_UP` and rename it; add the mirror short arm; and mutate by restoring the conjunct,
which must fail the rewritten test. Then measure the emission delta over the 553 post-calibration
cycles before deploying, because the ceiling of 14 is a count of cycles and not a count of signals.

### 5.8 Ruling 2 is DROPPED, 2026-09-04

**The operator went with a decision I recommended.** They opened with a concern, "if there is no
directional arm the signal generation pipeline will struggle", then said that if the arm is not
affected it can be dropped provided the motivation holds. It is not affected, and the motivation is
below. Attribution per D298: the recommendation is mine and stays mine.

**The premise correction that decides it, and it is the whole of the operator's concern.** Dropping
ruling 2 removes nothing. The directional arm exists, it is 129 of the 2,315 scored rows, and it is
untouched either way. Ruling 2 would have ADDED to it: at most 14 of 553 cycles (2.5%, §3.5) that
today reach `_MECH_WAIT_GATE` and emit nothing. So the choice was never "have a directional arm or
not". It was "add these 14 or leave them silent", and the pipeline is in the same shape afterwards.

**Why leave them silent.**

1. **This population is defined by the two layers disagreeing.** It is exactly the cycles where
   `fuse_flow_vote` returns COHERENT off cumulative delta while SVI, which the cascade treats as the
   carrier of direction, reads NEUTRAL. That is not a random slice of the directional arm; it is the
   slice where the machinery contradicts itself.
2. **The arm it would join has held-out skill below zero on every contract** (§7.3): ES -0.154,
   GCZ6 -0.149, NQ -0.067, GCQ6 -1.358, against ceilings that are positive but do not transfer. If
   an arm scores negative held out, the subset where its own inputs disagree is not where the
   positive part is likely to be.
3. **It cannot relieve starvation, which is what the concern was actually about.** 2.5% of cycles
   against `MECH_WAIT` declining 3,748 attempts since 08-21 (§3.6). Ruling 2 is a rounding error on
   the number the concern names.
4. **It rewrites a deliberate assert.** `928c83c8` pinned the conjunct as the Gate-2 fix and
   `test_a_delta_carried_vote_cannot_reach_a_continuation_regime` encodes it (§5.7). Overturning a
   pinned decision needs a reason stronger than wanting more signals, and points 1 to 3 are the
   reason running the other way.

**The caveat, stated because it is inference and not measurement.** Those 14 cycles have not been
scored on their own outcomes. The argument reasons from the arm they would join, not from them.
Scoring them directly would need `signal_attempts` to carry a `cycle_id`, which it does not.

**Reopen trigger, written into DE-52 rather than opened as a new row.** DE-52's subject is the
directional arm's measured quality, which is the whole of the objection, so the two turn on one
fact. If the four-week re-run (DE-54's vehicle, the same script) shows that arm with positive
held-out skill on a sample large enough to mean it, ruling 2 is reconsidered in the same pass.

**And the real lever, if emission volume is the worry.** It is the 3,748, not these 14. The decline
reasons are already in `signal_attempts` and a breakdown of what `MECH_WAIT` is made of is a
measurement, not an emission change, so it is available without a ruling.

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

### 6.1 Result, item 2 SHIPPED

| Step | Red | Green | Note |
|---|---|---|---|
| 1. `EmissionDecision.inputs` + present-only `to_json` key | `00cf8337` | `8009f758` | |
| 2. Adapter stamps `snapshot_inputs(inputs)` | `bda7f8bc` | `2d2a6fdb` | twelve field names live in `emission.py` |
| 3. Migration 0044 + model column | n/a | `103f0ba4`, fixed `b287c3ae` | |
| 4. Repository writer + both callers | `3e4028e0` | `2fc3f8ae` | |
| 4a. The shadow cycle's own arm | n/a, passes on arrival | `b50ee805` | the mutant is its evidence |

**Two corrections to the plan as written, both mine.**

The step 3 ALTER was written unqualified, copying 0042's `pattern_episodes`. That is the wrong
precedent: `pattern_episodes` is in `public` while `staging_mech_directives` is in `booksmart_data`
(0022 created it there, 0025 alters it there). Unqualified it resolves through `search_path` and
either fails or hits nothing, and `ADD COLUMN IF NOT EXISTS` would have swallowed a wrong-schema hit
silently. Fixed at `b287c3ae` before any run, and confirmed independently by the peer session against
the live catalog, which also reads `alembic_version` at 0043.

Step 4's "caller in `mech_inputs.py:325-342`" was a mis-cite. The caller is
`orchestrator.py::_build_mech_directive_safely`, whose construction block sits at those line numbers
in the file it delegates to. That method now returns `(directive, inputs_json)` rather than the
directive alone. The snapshot rides back with the directive rather than on `self`: one orchestrator
serves one product, but its cycles interleave across awaits, so instance state could pair a directive
with another cycle's inputs. Two test stubs move to `(None, None)`, an ARRANGE edit following a
signature and not change-detector evidence.

**Mutations, seven applied, seven killed, byte-identical restore verified on each.** M1 the
serializer always returns None; M2 `_persist_mech_directive_row` stops passing it on; M3 the writer
stops putting it on the row; M4 the writer defaults an absent snapshot to `"{}"` (killed by the
nullable-contract arm); M5 the emission snapshot drops every field; M6 `to_json` emits the key with
no snapshot.

**M7 SURVIVED on its first pass and is the finding worth keeping.** Stopping the SHADOW cycle's call
site passing the snapshot broke nothing across all 1,485 tests in the `ai` package, because the
wiring test only exercises `generate_specialist_live_bias` and there are two writers of a directive
row. In production that is a whole class of cycles storing NULL with every gate green. Closed by
`b50ee805`, after which the same mutant is killed. Found by counting arms by side of the boundary,
not by the mutation set the change suggested.

## 7. Item 3 plan: score the brief with Brier

**Gate: cleared.** Ruling 1 fixes the resolving event as the primary hypothesis's bar first within 60
minutes, stand-aside resolving as neither bar, scored at T3 and at 1 x hourly ATR. The rest of this
section is written to that.

**This script owes four answers, and they are the reason it is not merely a report.** DE-52 to DE-55
are all gated on its first run, so its report is not finished until it sweeps them: the directional
cells' reliability and resolution per product (DE-52, the neutral quantile, which the operator asked
be raised automatically at this point); what the unassigned 0.05 costs in Brier terms (DE-53);
whether the per-product WAIT base rate is stable enough to publish and on what cadence (DE-54); and
whether cycles carrying a directional `trend_1h` against a non-directional flow read resolve their
trend's side first at better than the product's base rate (DE-55). That last one needs
`trend_1h` per cycle, which is exactly what item 2's directive snapshot persists, so **run item 2
before item 3 or accept that DE-55 waits another cycle of tape.**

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

### 7.1 Result, commit 1 of 3: the race harness

`first_touch_race` and `RaceVerdict` are in `src/booksmart/research/episode_outcomes.py`, red
`3e962f70` (11 arms in `tests/research/test_episode_outcome_scorer.py`), green `7647d909`.
`tests/research tests/scripts` reads 317 passed; `ruff check --no-cache` clean on the touched
directories.

**Two deviations from the plan above, both taken as coding decisions.**

The signature is `first_touch_race(reference, distance, bars, *, window_complete=True)` rather than
the plan's `(bars, ref_close, distance, horizon_minutes)`. The caller slices the horizon out of the
bar list and says whether the slice ran past the end of the stored tape, which is exactly the
convention `score_episode` already uses in the same module. Passing `horizon_minutes` instead would
put a second, different way of expressing the same window in one file, and it would make the race
unable to say what `score_episode` can say, which is that an untouched *open* window is not a
measurement.

That is the second deviation: there is a fifth verdict, `UNSCORABLE`, beyond the plan's four. The
module's own docstring rules that UNSCORABLE is not MISS, and the race has the same asymmetry as the
excursion score. A touch stands whatever the missing tail holds; no touch with the horizon still open
is not a NEITHER. Pooling those two would drag every NEITHER rate up by however much of the window
sits past the end of the tape, and NEITHER is the class the whole stand-aside forecast lands in, so
that bias would fall directly on the cells this report exists to score.

**Mutation, eight applied and eight killed**, each restore verified byte-identical by SHA-256. Derived
from the behaviour rather than from the diff, per the rule the item 2 pass produced.

| # | Mutant | Result |
|---|---|---|
| R1 | `sorted(bars, key=...)` dropped, so list order wins over time | KILLED, 1 failed |
| R2 | up boundary strict, `high > up` | KILLED, 4 failed |
| R3 | down boundary strict, `low < down` | KILLED, 3 failed |
| R4 | a minute holding both returns UP instead of AMBIGUOUS | KILLED, 1 failed |
| R5 | `window_complete` dropped, so an open horizon reports NEITHER | KILLED, 1 failed |
| R6 | the empty-bars arm dropped, so no tape reports NEITHER | KILLED, 1 failed |
| R7 | the distance guard weakened to `< 0`, admitting zero | KILLED, 1 failed |
| R8 | up and down mirrored | KILLED, 8 failed |

R2 and R3 are the pair that matters: they are separate mutants because a single test asserting "the
boundary counts as touched" on one side only would leave the other side free, and the arm count
differs between them (4 against 3), which is what says the two sides are pinned by different arms
rather than by one shared one.

### 7.2 Result, commits 2 and 3: the driver, the numbers, and the sweep

**Full report: `docs/brief-brier-2026-09-04.md`.** What follows is the part a resume needs, not a
duplicate of it.

**Headline.** 2,309 of 2,421 rows scored on the T3 bar over a 60-minute horizon. Overall skill
**-0.021**, so the brief is worth slightly less than its own base rate. Negative on three contracts
of four: ESU6 -0.038, GCZ6 -0.011, NQU6 -0.047, GCQ6 +0.012.

**The finding that changes what to do next, and it is not the headline.** The 128 directional rows
resolve one to two orders of magnitude better than the 2,181 stand-aside rows on every contract, and
the conviction ladder orders outcomes correctly: WEAK realises 0.250 against a stated 0.409,
MODERATE 0.433 against 0.578. **So the brief discriminates and miscalibrates**, and subtracting
about 0.15 from the directional probabilities would move those cells to positive skill without
changing one direction it calls. That is emission-path work whose product is a number the trader
reads, so it comes back to the operator rather than being taken here.

**Registered predictions from §3.4, as a verdict.** ES and NQ WAIT cells negative: **CONFIRMED**.
Directional cells resolving the named side at about 28%: **CONFIRMED** at 29.7% over 128 rows. GC's
WAIT cells near zero with positive resolution: **MIXED**, and instructively so - GCQ6 has it
(+0.014, res > rel) and GCZ6 does not (-0.010, res < rel) on a sample 3.7 times larger. Treating GC
as one product hid a real contract split, which is the same split that makes DE-54's per-product
constant doubtful.

**Two deviations from the plan as written, both deliberate.**

1. **The plan said commits 2 and 3; there were seven**, because three defects turned up under the
   mutation pass and each took a red commit of its own. The holed-hour ATR (an hour represented by
   ten of its minutes is not empty, so no guard fired and the bucket carried a tenth of an hour's
   range; the fix deletes the hand-rolled bucketing for the shipped `atr_from_minute_bars`), the
   fill floor not being pinned on its boundary, and the instrument-key join. The join is the one to
   remember: `staging_mech_directives` stores `GCZ6:COMEX` and `minute_bars` keys on `GCZ6`, so all
   2,421 lookups missed and each miss took the absent-tape branch, which correctly returns
   UNSCORABLE. **A wrong join that lands on a legitimate verdict raises nothing**, so its red test
   is a pair with a control arm.
2. **The scorer gained three report sections the plan did not specify**, because sweeping DE-52 to
   DE-55 honestly needed numbers the original tables could not produce: a directional versus
   stand-aside split, a renormalised comparison for the residual, and P(NEITHER) per group.

**The sweep, in one line each.** DE-53 **CLOSED**, premise inverted: the unassigned 0.05 earns
0.0006 to 0.0014 of Brier rather than costing anything, because shrinkage helps a forecast this
over-confident. DE-52 **carried**, gate revised: its criterion is met but resolution over admitted
rows cannot bound the rows a lower quantile would admit, and the directional arm's problem is
calibration anyway. DE-54 **carried**, half answered: the rates exist (ES 0.365, GCQ6 0.334, GCZ6
0.249, NQ 0.409) and already disagree with the §3.4 probe by 7 to 11 points, so the gate now carries
a decision rule stated in advance. DE-55 **BLOCKED**: `staging_mech_directives` has no `trend_1h`
column, so the gate I wrote for it was unmeetable the moment it was written; recorded as my error in
the register row and in `tasks/lessons.md`.

**The ATR pass is not a second opinion.** It scores 766 of 2,424 rows and the 1,658 it drops are
selected by tape completeness, which correlates with session: ES scores 242 RTH rows against 12
overnight. Its sign agrees (-0.201 overall) and no per-product or per-session figure from it is
quotable. Ledger §8.38.

**Gates.** 34 arms, **26 driver mutants applied, and 26 killed**. No survivors, and no skips. Full
suite 7532 passed, 1 skipped, 26 deselected. `ruff --no-cache src scripts tests` clean. Vale leaves
four `Google.Headings` alerts on the `DE-nn` identifiers in the report, kept verbatim so a grep for
a row finds its section.

⚠️ **One mutation-runner fact worth carrying, because it went dark silently.** The second prefactor
renamed a local from `climatology` to `base`, and three mutants still anchored on the old name: two
reported `SKIPPED, anchor count=0` and one would have died on a `TypeError`, reporting KILLED for a
reason unconnected to the guard it tests. The decomposition's reliability, resolution and
uncertainty guards were unmeasured until the anchors were repaired. **A runner without an exact
anchor count reports false survivors after any rename.** `tasks/lessons.md`, 2026-09-04.

### 7.3 Result, commit 4: what recalibration would buy, and the correction it forces

§7.2 handed the operator "the directional probabilities are about 15 points high" and called it the
cheapest available improvement. **That is a finding with no price on it, so it could not be ruled
on**, and pricing it is measurement rather than emission-path work, which makes it mine.

Two numbers bound the question. **Perfect recalibration** replaces each cell's forecast with that
cell's own observed rate: reliability goes to zero and neither resolution nor uncertainty moves, so
the Brier falls to `UNC - RES` and the skill is exactly `RES / UNC`. Nothing of any shape beats that,
because recalibration changes the numbers on cells and never changes which rows share a cell. A
**leave-one-out** fit then says whether it transfers.

Red `aaa17dd9`, 8 arms on four missing attributes. Green `e12f85b3`, adding `mean_brier`,
`recalibrated` and `leave_one_out` plus a `group / n / skill / ceiling / loo` table. 42 passed on the
file, full suite **7541 passed, 1 skipped, 26 deselected**, `ruff --no-cache` clean, Vale clean.

**Predicted before running, and recorded in the STATUS block before the measurement: ALL near
+0.023. Measured +0.023.** As published -0.022, ceiling +0.023, leave-one-out **-0.002**.

**The correction, and it reverses which arm to touch.** The stand-aside recalibration transfers,
taking ES from -0.035 to -0.003 and NQ from -0.042 to -0.001 held out, over 2,186 of 2,315 rows. The
directional one does not: every group's held-out skill sits far below its ceiling and below zero.
That is thin evidence rather than a refutation, because leave-one-out is pessimistic by about
`(1-p)/(k-1)` and 12 of the 20 directional cells hold 5 rows or fewer, but the conclusion for the
operator is the same either way: **129 rows cannot support a specific subtraction, and shipping one
would fit the emission path to noise.** §7.2's recommendation is withdrawn as written.

The whole calibration question is worth four and a half points of Brier skill. Full working:
`docs/brief-brier-2026-09-04.md` §9; ledger 8.39; DE-52 amended and DE-54 strengthened.

⚠️ **A mutation pass is a BUILD hazard on this tree and this one was deliberately held.** It writes
a broken file to disk and reverts it, and `deploy.ps1` builds from the working tree, so a build
landing inside that window ships the mutant with every gate green either side. A peer session was
deploying, so `src/` and `scripts/` were held clean until it confirmed. `tasks/lessons.md`,
2026-09-04.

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

The three ruled changes and items 2 and 3, for the `high` session: every red commit precedes its
green in history; every mutation in §5.6, §6 and §7 killed and reported;
`PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`
shown; the two post-deploy queries in §6 non-zero; the first BALANCE brief after deploy carries no
"Probability" and names a trend; and item 3's report sweeps DE-52 to DE-55, striking each row with
its outcome or saying what still blocks it. **A report that scores the brief and leaves those four
rows untouched has not finished**, because the whole reason the quantile question was deferred rather
than closed is that this report reopens it.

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

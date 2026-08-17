# Stand-aside F1 final gate, Opus leg

```
STATUS: complete
LAST UPDATED: all five review questions answered; M3 and the six minors written; verdict set
LEGS: opus: blind review COMPLETE. B1 (blocker), M1/M2/M3 (majors), m1-m6 (minors),
        R1-R6 (refuted).
      fable (leg 2): dispatched by the caller in parallel, not visible to this leg.
        This file records leg 1 ONLY and is not a council verdict on its own.
CONFIRMED: B1, M1, M2, M3, m1, m2, m3, m4, m5, m6.
REFUTED: R1, R2, R3, R4, R5, R6.
CULL: 16 raw -> 10 verified, 6 refuted.
VERDICT (leg 1): NEEDS-FIXES. 1 blocker, 3 majors, 6 minors.
CARRIED FORWARD from the pre-kill run (evidence captured, do not re-run):
  - live config, read via load_ai_config inside booksmart-booksmart-1:
    flow_emerging_enabled=False, flow_emerging_counts_lone_leg=False,
    specialist_enabled=False, mech_dimensions_enabled=True, brief_mode=mech,
    mech_candidate_enabled=True
  - 192-combination old-vs-new matrix: at the LIVE flag setting 12 of 48 two-leg shapes
    change, ALL INCONCLUSIVE/0 -> COHERENT/+-1. WARMING, INTERNAL_DISAGREE, degraded-CVD
    and the all-flat panel are byte-identical.
  - with BOTH flags ON, F1 is a complete NO-OP: lone_leading_leg intercepts exactly the
    shapes whose COHERENT verdict moved.
```

DISPATCH SHAPE: model `claude-opus-5[1m]` (Opus 5, 1M context), thinking effort `max`, read-only.
This is leg 1 of a two-leg council; leg 2 is Fable 5 at max, dispatched in parallel by the caller on
the same scope. This file records leg 1 only. The caller consolidates.

SCOPE: commits `1b9e293` (red tests) and `694dda7` (implementation) on `main`. All line citations are
against those revisions unless stated otherwise. `src/booksmart/ai/specialists/fusion.py` in the
working tree is byte-identical to `694dda7` (`git diff 694dda7 -- <path>` is empty), so working-copy
line numbers resolve. Re-checked at the resume: `git diff --stat 694dda7 HEAD` is empty for
`fusion.py`, `mech_directive.py` and `emission.py`; HEAD has moved to `dd49994` on docs commits only.

---

## BLOCKERS

### B1. A `cumulative_delta` leg reading DIVERGENT is not an abstention, and F1 now treats it as one, which turns a WAIT into a directional signal candidate

`src/booksmart/ai/specialists/fusion.py:249-269`; `src/booksmart/ai/mech_dimensions.py:374-431`,
especially the docstring at `:386-396`; `src/booksmart/ai/mech_directive.py:437-458`, `:531-535`,
`:616-618`, `:814-818`.

**The problem.** `classify_cumulative_delta` publishes `state="DIVERGENT", bias="NEUTRAL"`
(`mech_dimensions.py:419-420`). `_bias_sign` reads only `bias` (`fusion.py:88-96`), so after F1 that
leg abstains and its sibling carries a counted COHERENT vote. But DIVERGENT is not "nothing to say".
The module's own comment calls it the strongest single statement the axis can make:

> 1. DIVERGENT dominates. It is the reversal-gate counter (`mech_directive.py:439`) and the
>    strongest single statement the axis can make - aggression met price moving the other way.
>    (`mech_dimensions.py:280-282`)

and the classifier docstring states, in terms, that it chose the NEUTRAL bias **because** fusion
would collapse the vote, and calls that collapse the honest outcome:

> The cost it DOES carry is that a present-NEUTRAL delta leg collapses the flow vote to
> INCONCLUSIVE (`fusion.py:238-257`) - which is the honest reading of "svi says trend, delta says
> the trend is not being paid".  (`mech_dimensions.py:393-396`)

F1 removes that collapse and does not touch the classifier, so a documented design decision in
another module is silently inverted and its stated rationale is now false.

**Why the symmetry argument does not cover this case.** F1's justification is that "Nothing about
the market differs between those two panels, only whether the quiet leg reported" (`694dda7` commit
body, restated at `fusion.py:200-204`). That is true for a BALANCED delta leg. It is demonstrably
false for a DIVERGENT one, and the code proves it: a DIVERGENT present leg raises `rev_count`
(`mech_directive.py:439-440`) and sets `r3_raw` (`:531-535`), while an ABSENT delta leg does
neither. The two panels differ in two inputs the directive reads. `_bias_sign` is the only place in
the system that cannot tell them apart, and F1 made that the deciding place.

**What it does end to end.** Run through the real `fuse_panel` and the real `synthesize_directive`,
pre-F1 fusion body versus shipped, with no other dimension present:

```
A. svi TRENDING_LONG + delta DIVERGENT(bias NEUTRAL), 1h TRENDING_DOWN
   OLD flow=INCONCLUSIVE/+0 dominant=NONE  dims=0 -> BALANCE         / NEUTRAL / WAIT / p=0.30 / tier None
   NEW flow=COHERENT/+1     dominant=LONG  dims=1 -> REVERSAL_BOTTOM / LONG    / WEAK / p=0.45 / tier LOW
   OLD rules: ['R3 price/delta or pressure divergence - WAIT, reversal risk']
   NEW rules: ['R3/R8 suspended (reversal candidate)']

F. svi TRENDING_SHORT + delta DIVERGENT, 1h TRENDING_UP   (mirror of A)
   OLD -> BALANCE / NEUTRAL / WAIT / 0.30      NEW -> REVERSAL_TOP / SHORT / WEAK / 0.45 / LOW

E. svi ABSORBING(bias NEUTRAL) + delta TRENDING LONG, 1h TRENDING_DOWN
   OLD -> BALANCE / NEUTRAL / WAIT / 0.30      NEW -> REVERSAL_BOTTOM / LONG / WEAK / 0.45 / LOW

B. as A but 1h TRENDING_UP            -> R3 still fires; BALANCE / WAIT both sides. Verdict unchanged.
C. svi TRENDING_LONG + delta BALANCED -> CONTINUATION_UP / LONG / WEAK   (the INTENDED fix)
D. svi DRIFT_LONG    + delta BALANCED -> CONTINUATION_UP / LONG / WEAK   (the INTENDED fix)
```

Two things in that table are outside the stated intent:

1. **R3, a WAIT-class safety rule, goes from FIRING to SUSPENDED.** `r3_raw and not
   reversal_candidate` sets `wait_class` (`mech_directive.py:616-618`), and `reversal_candidate`
   requires `dominant in {LONG, SHORT}` (`:456-458`). `dominant` is `fusion.dominant_side`, which is
   `NONE` while the flow vote is 0 and becomes LONG/SHORT the moment F1 makes the flow vote count
   (`fusion.py:163-169`, `:393-403`). So F1 supplies the exact input that switches R3 off. The
   change was described as touching the COHERENT arm of the flow vote; it also disables a WAIT rule.
2. **The regime that opens is a REVERSAL, not a continuation.** The operator's diagnosis was about
   continuation doors that never opened. Cases A, E and F open the *reversal* doors instead
   (`mech_directive.py:814-818`), in the one market state R3 exists to stand aside from: a divergent
   tape with the higher-timeframe trend opposing. The product is a LONG entry into a down 1h trend
   at `primary_p=0.45`, carried by ONE leg, while the other leg reports that the move is not being
   paid.

Case E is the same defect wearing the other leg: `_SVI_BIAS` maps `ABSORBING -> NEUTRAL`
(`mech_dimensions.py:170-178`), so an exhausted SVI now abstains, its sibling counts, `dominant`
turns directional, `rev_count` is already 1 from the ABSORBING state (`mech_directive.py:437-438`),
and R3 is suspended.

**Reach, measured after the resume. It bounds the blast radius; it does not clear the finding.** On
the bare two-leg panel the new candidate scores 2.25 against a 2.5 emission floor and declines with
`SCORE_BELOW_FLOOR` (arithmetic in M2). So case A alone does not put a signal on a phone. Add any one
further unit of evidence, a single agreeing non-flow dimension or an aligned onset, and the same panel
emits, at MEDIUM tier in the dimension case. So B1's product is not "every WAIT becomes a signal"; it
is "a WAIT becomes a candidate that one further agreement converts into a MEDIUM-tier live signal, in
the market state R3 exists to refuse". The measured row is in M2.

**Severity: BLOCKER.** It is on the live path (`brief_mode=mech`, `mech_candidate_enabled=true`, so
the mech directive IS the candidate producer), it creates a directional candidate class that did not
exist before, it does so by nullifying a documented decision in a module the change never opened, and
the market state it fires in is the one the surrounding rules are written to avoid. `REVERSAL_BOTTOM`
off a single leg with a divergent sibling was unreachable before this commit.

**Suggested fix.** The abstention test must be "this leg carries no directional statement", not
"`bias` is not LONG or SHORT". Minimal change, inside `fuse_flow_vote`, keeping the F1 doctrine for
the genuinely quiet case: a present healthy leg abstains only when its `state` is not one of the
counter-states the rest of the system already reads as a statement, so `cumulative_delta` DIVERGENT
and `svi` ABSORBING keep collapsing the vote exactly as they did before. That preserves cases C and
D, which are the fix the operator asked for, and restores A, E and F to WAIT. The alternative,
changing `classify_cumulative_delta` to publish a directional bias for DIVERGENT, is explicitly
argued against at `mech_dimensions.py:386-390` and should not be reopened here.

The doctrine half ("does a DIVERGENT leg abstain?") is text a human reads and belongs to the
operator. The coding half is not ambiguous: whichever way it is ruled, `mech_dimensions.py:393-396`
is now a false statement about the system and has to move with it.

---

## MAJORS

### M1. F1 makes `agreement=EMERGING` unreachable at the render-only flag setting, which is the exact configuration the Decision-8 A/B rollout depends on

`src/booksmart/ai/specialists/fusion.py:264-290`, `src/booksmart/config.py:349-365`,
`src/booksmart/signals/repository.py:719-798`.

**The problem.** After F1 the COHERENT arm at `fusion.py:267` claims every shape with
`len(non_zero) == 1`, unless `lone_leading_leg` diverts it, and `lone_leading_leg`
(`fusion.py:264-266`) requires **both** flags. The EMERGING branch at `fusion.py:287-290` is guarded
by `len(non_zero) == 1`. So the only shapes that branch can still see are the ones the COHERENT arm
gave up, and it only gives them up when both flags are on. `emerging_enabled=True,
emerging_counts_lone_leg=False` can therefore no longer emit a single EMERGING vote.

Measured over all 35 two-leg shapes, pre-F1 body versus shipped, at each flag setting:

```
flags(em=0,lone=0): OLD EMERGING shapes=0  NEW EMERGING shapes=0
flags(em=1,lone=0): OLD EMERGING shapes=4  NEW EMERGING shapes=0
flags(em=0,lone=1): OLD EMERGING shapes=0  NEW EMERGING shapes=0
flags(em=1,lone=1): OLD EMERGING shapes=6  NEW EMERGING shapes=6
    OLD produced EMERGING at (em=1,lone=0) on:
      svi=LONG/TRENDING_LONG,cvd=NEUTRAL     svi=SHORT/TRENDING_SHORT,cvd=NEUTRAL
      svi=NEUTRAL/NEUTRAL,cvd=LONG           svi=NEUTRAL/NEUTRAL,cvd=SHORT
    NEW produces EMERGING at (em=1,lone=0) on: NOTHING
```

**Why it is wrong.** `config.py:349-357` documents `flow_emerging_enabled` as doing exactly one
thing, and it is the thing F1 deleted:

> When one flow leg leads directionally while another PRESENT leg is NEUTRAL (none opposing) AND
> the lean is not exhausted (not SVI ABSORBING), fuse_flow_vote emits agreement="EMERGING" with
> vote=0, rendered advisory="true".

and `config.py:360-364` names the rollout order:

> gates the ONE counting change - demoting a LONE present directional leg (siblings ABSENT) from a
> counted COHERENT +1 to the vote-0 EMERGING lean. Requires flow_emerging_enabled (alone it is
> inert). Keep OFF to ship the advisory render dark-safe; flip ONLY after the Decision-8 A/B
> evidence (reconstruct_emerging_ab_outcomes) supports it.

Render-flag-on / count-flag-off is the evidence-gathering step, and the counting flag is the thing
the evidence gates. F1 deletes the evidence-gathering step. `reconstruct_emerging_ab_outcomes`
selects on `agreement == "EMERGING"` (`repository.py:766`), so with no EMERGING row ever written at
that setting it has nothing to reconstruct. The only setting that still writes EMERGING rows is
both-flags-on, which is the setting where the counting change the evidence was meant to gate is
**already live**. The gate is now downstream of the decision it gates. This is the same failure shape
already on this project's record as the mech-switch checkpoint that "starved, it didn't pass": a
decision deferred pending evidence the code can no longer produce.

Two further consequences, each independently checkable:

- `config.py:349-358` is now a false description of a live production flag. It ends "It does NOT
  change counted dimensions_aligned by itself", which is still true, but everything before that
  clause describes a shape the COHERENT arm now takes. After F1 the flag alone changes nothing at
  all.
- The `advisory="true"` render (`fusion.py:445`), the `is_advisory` persistence marker
  (`repository.py:657`) and the greppable EMERGING breadcrumb (`repository.py:700-710`) all become
  reachable only under both flags.

**Why the suite did not catch it, which is also part of the answer to review question 4.** The one
test that pinned the now-dead configuration was deleted in the same commit.
`test_present_neutral_sibling_renders_emerging_under_render_flag` asserted exactly
`fuse_flow_vote(findings, emerging_enabled=True).agreement == "EMERGING"` and was replaced by a NOTE
comment. Every surviving EMERGING assertion in `tests/ai/test_fusion_emerging_logging.py` had to gain
`emerging_counts_lone_leg=True` in this same commit, at five call sites, for exactly this reason.
After F1 no test anywhere exercises `em=True, lone=False` producing an EMERGING vote, because no such
shape exists.

**Suggested fix.** Either gate the new flat-sibling admission on `emerging_enabled` being off, so the
render flag alone still surfaces the lean (this reintroduces the asymmetry F1 exists to remove, so it
is probably the wrong answer); or accept that the render-only configuration is retired and say so
where it is recorded, by correcting `config.py:349-365` to state that EMERGING now requires both
flags, and recording a decision that the Decision-8 A/B evidence path is closed, with the reason. The
second is almost certainly right, but it removes a recorded decision's evidence gate, so it is the
operator's call rather than one to take here.

**Severity: MAJOR, not blocker.** Nothing live changes today: both flags are off in all three
containers, so no signal can be wrong because of this. It is a silent retirement of a documented
capability plus a false production-config comment, found only because the deleted test was the one
thing pinning it.

### M2. The change was sized in PANELS and never measured in SIGNALS, and at the emission layer one flow vote is worth 1.75 net points, not 1.0, because it is counted twice

`src/booksmart/signals/emission.py:381-523`; `src/booksmart/ai/orchestrator.py:2281`, `:2316`,
`:3967`, `:4094`; `src/booksmart/ai/mech_directive.py:671-679`; `src/booksmart/main.py:816-830`.

This is the answer to review question 3, "quantify what a single-leg COHERENT vote now unlocks end to
end, and say plainly whether that is safe". The plain answer has two halves that point opposite ways,
so both belong in it.

**The reassuring half, and it goes first because my pre-kill draft implied worse.** F1 on its own does
NOT emit a signal off one directional leg. Measured through the real `decide_emission`
(`emission.py:381`) on the bare two-leg panel, the new candidate scores **net 2.25 against a floor of
2.5** and declines with `SCORE_BELOW_FLOOR`. The arithmetic: `E1 = w_dim * (1 - 0) = 1.00`
(`emission.py:391`), `E3 = brief_support_main * conv_mult["WEAK"] = 2.0 * 0.5 = 1.00`
(`emission.py:467,471`), `E4 = declared_conf["LOW"] = 0.25` (`emission.py:485`). It is 0.25 short. So
the strongest version of the worry, that one specialist leg now trades alone, is false.

**The half that is not reassuring: one unit of any further evidence closes that gap, and the flow vote
itself is worth 1.75 rather than 1.0.** The flow vote enters the emission score by two independent
routes and nothing dedupes them:

- Route 1, directly. `fuse_panel` adds the counted vote to the side tally (`fusion.py:391-404`), so
  `dimensions_for_bias` (`fusion.py:171-178`) returns one more, which the orchestrator passes as
  `panel_aligned` (`orchestrator.py:2281`), which is E1 (`emission.py:391`).
- Route 2, through the conviction ladder. The same count sets the directive's conviction
  (`mech_directive.py:671-679`), which is E3's `conv_mult` (`emission.py:467`), and whose
  `_CONVICTION_TIER` mapping (`orchestrator.py:3967`) becomes `declared_confidence`
  (`orchestrator.py:2316`, with `confidence_explicit=True` set unconditionally at `:4094`), which is
  E4 (`emission.py:485`).

Measured on one panel, changing nothing but the flow vote, through real `fuse_panel`, real
`synthesize_directive` and real `decide_emission`, geometry identical in both arms and every hard
gate PASS:

```
panel: svi TRENDING_LONG + cumulative_delta DIVERGENT(bias NEUTRAL) + liquidity LONG, 1h DOWN

  OLD  flow=INCONCLUSIVE/+0  panel_aligned=1  REVERSAL_BOTTOM LONG WEAK      net=2.25 LOW     EMIT=False
  NEW  flow=COHERENT/+1      panel_aligned=2  REVERSAL_BOTTOM LONG MODERATE  net=4.00 MEDIUM  EMIT=True
```

Net moves by **+1.75**, not the +1.00 that "one more aligned dimension" suggests: E1 +1.00, E3 +0.50
(WEAK 0.5 to MODERATE 0.75, times 2.0), E4 +0.25 (LOW 0.25 to MEDIUM 0.50). The declared tier jumps a
whole level in the same step. The full ladder for this candidate class, all through the real
`decide_emission`:

```
  bare two-leg panel                    OLD MECH_WAIT (no candidate)   NEW net=2.25 LOW    EMIT=False
  + an aligned onset (transition +1.0)  OLD MECH_WAIT (no candidate)   NEW net=3.25 LOW    EMIT=True
  + one agreeing non-flow dimension     OLD MECH_WAIT, or net=2.25 no  NEW net=4.00 MEDIUM EMIT=True
  + two agreeing non-flow dimensions    OLD MECH_WAIT (no candidate)   NEW net=6.00 MEDIUM EMIT=True
```

So the emit threshold for the whole new candidate class is exactly **`dimensions_aligned >= 2`**,
absent a transition event or a veto. That is one checkable number, and it is the one the change
should have been sized on.

**Why this is a MAJOR rather than an observation.** The evidence presented for the change is a
fusion-layer count: 411 stored panels, COHERENT 1 to 40. Nothing in `1b9e293`, `694dda7` or
`tasks/standaside-fix-plan-2026-08-17.md` as of `6d28ceb` replays those panels through
`synthesize_directive` or `decide_emission`, so **how many new Telegram signals this produces, and at
what tier, is unknown**. On a live trading path, on three products, a change belongs sized in signals
rather than in panels. Two things widen the gap:

- `694dda7`'s own commit message says the replay **undercounts** the live rate: "it binds harder live
  than in replay: that window ran while svi was degraded on 57 percent of panels, and since the
  specialist sprint gold reads healthy on roughly seven cycles in eight". So 9.7% is a floor with no
  ceiling offered.
- The tier jump lands past the only broadcast gate. `_low_tier_broadcast_suppressed`
  (`main.py:816-830`) is the sole gate and it inspects LOW only, so MEDIUM broadcasts
  unconditionally. `AI_BROADCAST_LOW_SIGNALS=true` on all three containers, so LOW reaches Telegram
  as well. Nothing in the broadcast path filters any of this, and the LOW stop cap does not either:
  `low_risk_cap_ticks` is preferred and not enforced (`signals/geometry.py:19-38`), so a
  cap-exceeding plan is returned with `cap_exceeded=True` rather than declined.

**Fix.** Replay the same 411 panels through `synthesize_directive` and report two numbers before
deploy: the delta in directional (non-WAIT) directives, and how many of those carry
`dimensions_aligned >= 2`, which by the arithmetic above is the set that emits. If that second number
is small this closes as an observation. If it is not, the ruling was taken on a 40-panel figure that
is not the figure that matters. This is a measurement, not a design change, so it is cheap.

### M3. Nothing in the 5787-test suite can observe this change's directive-level consequence, in either direction, so the green suite is not evidence about the behaviour that was ruled

`tests/ai/test_mech_directive.py:192`; `tests/ai/test_mech_directive_wiring.py:53-56`, `:72-81`;
`git show --stat 694dda7`, `git show --stat 1b9e293`.

This is the answer to review question 5, and it is the structural reason B1 got through a red-first
commit, a green suite and a four-mutation pin-the-defect pass.

**The requirement lives two layers below the code that was tested.** The operator's ruling is stated
in directive and signal terms: the continuation doors never opened, the directive was BALANCE/WAIT on
23 of 24 cycles, and every signal attempt declined MECH_WAIT. Every test added or changed by
`1b9e293` and `694dda7` calls `fuse_flow_vote` or `fuse_panel` directly.
`git show --stat` for both commits touches exactly four files, three of them
`tests/ai/test_fusion_*.py`. Not one test in either commit reaches `synthesize_directive` or
`decide_emission`.

**And no pre-existing test covers the gap either.** Two files could have:

- `tests/ai/test_mech_directive.py` owns `synthesize_directive`, but it constructs `SynthInputs` with
  literal `flow_agreement` strings (`:192` is `flow_agreement="INCONCLUSIVE"`). It never runs
  `fuse_panel`, so no change to fusion can reach it by construction.
- `tests/ai/test_mech_directive_wiring.py` does compose the real `fuse_panel` into
  `build_synth_inputs` (`:98`, `:251`, `:624`, `:731`), but its fixture gives **every** specialist
  `bias="LONG"` (`:53-56`, `:72-81`). Both flow legs are directional and agreeing, which is precisely
  the shape F1 leaves byte-identical.

So the suite is green because nothing in it constructs a panel with one directional and one flat flow
leg and then asks what the directive says. It follows that the suite could not have distinguished the
intended outcome (cases C and D, `CONTINUATION_UP`) from the unintended one (cases A, E and F,
`REVERSAL_*` with R3 suspended). It still cannot, so a regression on either would also pass.

**Why this is a MAJOR and not a nice-to-have.** This project's own rules make it one. `pin-the-defect`
requires that changing the behaviour makes *this* test fail; the behaviour that was ruled is the
directive, and no test observes it. Red-before-green was honoured at the fusion layer, which is the
layer the author chose, not the layer the requirement is written in. The four mutations were all
inside `fuse_flow_vote`, so they inherit the same ceiling: they prove the fusion arms are load-bearing
and prove nothing about what those arms unlock. A single test of the form "panel with svi
TRENDING_LONG and cumulative_delta BALANCED yields `CONTINUATION_UP`; the same panel with
cumulative_delta DIVERGENT yields a WAIT-class directive" would have been red before this change, is
the operator's actual requirement, and would have caught B1 on the day it was written.

**Fix.** Add directive-level tests composed from the real `fuse_panel`, covering at minimum cases C
and D (must be `CONTINUATION_UP`) and cases A and F (must stay WAIT-class under whatever B1 is ruled).
Two smaller gaps in the same family, each a shape with new behaviour and no guard:

- No test asserts the exhausted-lean-with-flat-sibling shape at the live flag setting. `svi
  bias=LONG state=ABSORBING` beside a healthy flat `cumulative_delta` now returns COHERENT `+1` with
  `EXHAUSTION(svi_absorbing)` in `quality`, and that is B1 case E's fusion half.
  `test_svi_absorbing_flags_exhaustion_quality_without_changing_vote`
  (`test_fusion_flow_collapse.py:128-135`) uses an *agreeing* sibling, and
  `test_emerging_suppressed_when_svi_absorbing_exhaustion` (`:220-234`) now runs only with both flags
  on. Nothing covers the live setting.
- No test asserts that `dominant_side` flips from `NONE` to `LONG`/`SHORT` as a consequence of the
  flow vote counting. That single fact is what suspends R3, and it is currently only observable
  through `dimensions_aligned` arithmetic in `test_fusion_alignment.py`.

---

## MINORS

### m1. `fusion.py:6-13`, the module's headline contract, still states the pre-F1 doctrine

> The vote is non-zero ONLY if every PRESENT flow leg agrees on `CURRENT_BIAS`; opposing non-zero
> legs -> `vote=0, INTERNAL_DISAGREE`; flat/mixed-flat legs -> `vote=0, INCONCLUSIVE`

Both the first clause and the third are false after F1: a present NEUTRAL leg no longer has to agree,
and a flat leg beside a directional leg now yields `vote=+/-1, COHERENT`. This is the first thing a
reader of the file sees, and the commit updated the function-level comments beneath it without
updating it.

### m2. `fusion.py:260` asserts a byte-identity that this commit removed

> Count flag OFF => counted ledger byte-identical to pre-P3.

That was true before F1 and is false after it: with the count flag off, which is the live setting, 12
of 48 two-leg shapes now count where they did not (carried-forward matrix). The sentence sits inside
the comment block `694dda7` rewrote, so this is a missed line rather than distant staleness, and it is
the kind of claim a later agent would rely on rather than re-measure.

### m3. `fusion.py:104-110`, the `FlowVote` docstring, is wrong in two places, one of them pre-existing

The EMERGING definition ("EXACTLY ONE leading directional leg while at least one OTHER PRESENT leg is
NEUTRAL") is the shape F1 moved to COHERENT, so it now describes nothing. The following sentence, "A
LONE present directional leg whose siblings are ABSENT is COHERENT ..., never EMERGING, so flipping
the flag never changes what counts", was **already** false before F1 and is contradicted by
`test_lone_leg_demoted_when_both_flags_on` (`test_fusion_flow_collapse.py:316-325`) and by
`config.py:360-362`, which describe exactly that demotion. Flagging per the surgical-changes rule
rather than treating it as this commit's defect; it is worth fixing in the same pass as m1 and m2
since all three are the same file's contract.

### m4. The commit updated one of the two sibling EMERGING helpers and missed the other, in the file it edited five times

In `tests/ai/test_fusion_alignment.py` the `_emerging_flow_findings` docstring was correctly rewritten
for F1. Its counterpart `_emerging_findings` in `tests/ai/test_fusion_flow_collapse.py:150-156` was
not, and still reads "present_signs = [+1, 0] => not all-agree (COHERENT ruled out)", which is now the
opposite of what happens. Two section headers in the same file are stale for the same reason and were
also untouched:

- `:138-147`: "for a leg beside a PRESENT-NEUTRAL sibling the flag-off fall-through is already
  INCONCLUSIVE (vote 0) so the flag only relabels".
- `:298-303`: "The present-NEUTRAL-sibling case (which never counted anyway) is relabelled to the
  advisory EMERGING by the render flag alone."

Both are false after F1, and `:298-303` sits directly above the new F1 section that contradicts it.
These headers are how the doctrine is recorded in this repo, so a stale one is worse here than a stale
comment usually is.

### m5. `test_emerging_does_not_move_dimensions_aligned` now asserts the opposite of its own name

`tests/ai/test_fusion_alignment.py:365-386`. The body was rewritten to assert
`advisory.dimensions_aligned == 3` against `counted.dimensions_aligned == 4`, so on this panel the
flags **do** move `dimensions_aligned`. The assertions are stronger than what they replaced, which is
good; the name is now a false invariant that a future reader grepping for exactly this property will
find and trust. Rename it to what it tests, for example
`test_both_flags_demote_the_lone_leg_and_drop_one_counted_dimension`.

### m6. A stored `flow_vote.agreement` of COHERENT means two different things either side of this deploy, with no marker in the row

`src/booksmart/signals/repository.py:656-670`. The persisted blob carries `direction`, `vote`,
`agreement`, `quality` and nothing that records which doctrine produced it. `staging_fusion_panels`
rows written before and after the deploy are therefore not comparable on `agreement`, which matters
for two concrete readers: `reconstruct_emerging_ab_outcomes` resolves a pending lean against "the
earliest COHERENT row" (`:724-727`, `:778`), and the 411-panel replay methodology itself reads this
column. Inert today because the flags are off, and cheap to close: either stamp the doctrine version
into the blob, or record the deploy timestamp where the replay tooling can read it.

---

## REFUTED

Six raw findings did not survive their own controls. They are kept, per the standing rule, rather than
deleted.

### R1. "The EXHAUSTION guard was bypassed, so F1 quietly changed exhaustion doctrine" - REFUTED as stated

This was my own pre-kill draft line, promoted by the coordinator as the strongest candidate on the
board. It does not survive its control.

The draft said an exhausted lean (svi `bias=LONG, state=ABSORBING`, healthy) beside a flat healthy
sibling "is now COHERENT/+-1 where it was INCONCLUSIVE at every flag setting before". The first half
is true; the second half is the load-bearing half and it compares against the wrong control.
Measured, pre-F1 body versus shipped, exhausted svi lean, both sibling spellings:

```
         em=0 lone=0 sibling ABSENT         old=COHERENT    /+1  new=COHERENT    /+1
 CHANGED em=0 lone=0 sibling PRESENT+FLAT   old=INCONCLUSIVE/+0  new=COHERENT    /+1
         em=1 lone=0 sibling ABSENT         old=COHERENT    /+1  new=COHERENT    /+1
 CHANGED em=1 lone=0 sibling PRESENT+FLAT   old=INCONCLUSIVE/+0  new=COHERENT    /+1
         em=0 lone=1 sibling ABSENT         old=COHERENT    /+1  new=COHERENT    /+1
 CHANGED em=0 lone=1 sibling PRESENT+FLAT   old=INCONCLUSIVE/+0  new=COHERENT    /+1
         em=1 lone=1 sibling ABSENT         old=INCONCLUSIVE/+0  new=INCONCLUSIVE/+0
         em=1 lone=1 sibling PRESENT+FLAT   old=INCONCLUSIVE/+0  new=INCONCLUSIVE/+0
```

Read the `sibling ABSENT` rows. Under the **old** code, at the live flag setting, an exhausted lone
lean was already a counted `COHERENT +1`. Exhaustion has never blocked a counted vote in production.
The EXHAUSTION guard at `fusion.py:288` sits inside `if emerging_enabled:` (`fusion.py:287`), and
`flow_emerging_enabled` is False in all three containers, so that guard has never executed on the live
path at all.

The coordinator's framing was that "F1 reaches the shape ahead of the guard". That half is true, and
`fusion.py:218-221` says so itself. The inference does not follow: reaching a shape ahead of a guard
is a defect only if the guard would otherwise have caught it, and here the guard was unreachable and
the pre-F1 answer for the equivalent panel was already COHERENT. What F1 changed is how many panels
carry an exhausted counted lean, not whether one can, and it changed that by applying the ruled
doctrine to a shape whose absent-leg answer was already COHERENT. That is the ruling working.

Two things survive from the same code path and are stronger than the refuted claim: M1 (the guard is
not bypassed, it is stranded, along with the whole configuration it lives in), and case E of B1, where
an exhausted SVI's abstention does reach a live directional candidate, but through `rev_count` and R3
in `mech_directive` rather than through the fusion exhaustion guard. M3's second bullet records that
the shape now has no test.

### R2. "A signal can now emit off ONE directional specialist leg with the other flat" - REFUTED in its strong form, narrowed into M2

Measured net on the bare two-leg panel is 2.25 against a 2.5 floor, so it declines. The residue, that
one further unit of evidence clears it and does so at MEDIUM tier, is M2 and is real. The strong claim
is not.

### R3. "Something in the prompt surface tells the model COHERENT means every leg agrees, so the render now lies" - REFUTED

`grep -rn "COHERENT" skills/ config/` returns exactly one hit, in `skills/specialists/svi.md:107`,
about DRIFT, unrelated. `prompt_builder.py:1005-1035` and `_COLLINEARITY_LEGEND`
(`fusion.py:74-85`) define the flow duo as "ALREADY collapsed to ONE vote" and never define what
COHERENT means. Separately, `render_panel_block` emits each leg's raw `bias` and `state` verbatim
inside `<flow_detail>` (`fusion.py:453-460`), so a reader can always see that one leg is flat. The
render is honest and no prompt text is falsified.

### R4. "A frontend or websocket consumer assumes COHERENT implies both legs directional" - REFUTED

`src/booksmart/websocket/history_api.py:698,711` passes `flow_vote` through as an opaque JSON string
with no server-side parse. The only frontend reader of `agreement` is
`CycleTimeline.tsx:59-65`, which uses it for opacity (`coherent ? 1 : 0.5`) and marks `degraded` only
on INTERNAL_DISAGREE. `FusionStrip.tsx:51,79` renders `dimensionsAligned` as pips. Every other hit is
a test fixture or `services/mock/history.ts`. No consumer encodes the old invariant.

### R5. "INTERNAL_DISAGREE, WARMING or the degraded-leg path shifted as a side effect" - REFUTED

The 192-combination matrix has those three arms byte-identical between the pre-F1 body and the
shipped one at all four flag settings. Reading the code confirms why: the COHERENT arm is checked
first and requires `all(s == lead for s in non_zero)`, so a mixed-sign panel always falls through to
`any(s > 0) and any(s < 0)` (`fusion.py:271`), which reads `present_signs` and is unaffected by zeros;
the degraded and WARMING arms (`:230-247`) are untouched by the diff.

### R6. "A third flow leg returning would break the new reasoning" - REFUTED as a break, recorded as a doctrine change

Simulated over three legs. `all(s == lead for s in non_zero)` still requires unanimity among
directional legs, so a 2-1 split is INTERNAL_DISAGREE, and `len(non_zero) == 1` still guards EMERGING.
Nothing breaks. What does change is that "two same-direction legs plus one flat" moves from
INCONCLUSIVE to COHERENT `+1`; `fusion.py:278-282` describes that historical fall-through in the past
tense, which stays accurate as history. If `buysell_program` or any third leg is ever restored, that
shape is a doctrine question to re-ask, not a latent bug today.

---

## ANSWERS TO THE FIVE REVIEW QUESTIONS, in one place

1. **Does the new condition admit any panel it should not?** Yes, one class, and it is B1: any panel
   whose flat leg is flat *because it is stating a counter-position* rather than because it is quiet.
   Concretely `cumulative_delta` DIVERGENT and `svi` ABSORBING, both of which map to `bias=NEUTRAL`
   while the directive reads their `state` as evidence. Everything else in the 192-combination matrix
   moves exactly as the ruling intends or does not move at all. A third leg does not break the
   reasoning (R6).
2. **Downstream semantic break?** Not in the render, the prompt, the websocket, the frontend or the
   persistence schema (R3, R4, m6 is the only data-level residue and it is a comparability issue, not
   a break). The real downstream effect is arithmetic, not semantic, and it is M2: `dimensions_aligned`
   feeds both E1 and, through the conviction ladder, E3 and E4, so a counted flow vote is worth 1.75
   emission points and one tier level. Inside `mech_directive` the break is B1's: `dominant_side`
   turning directional suspends R3.
3. **Is the risk asymmetric in a way the operator would not accept?** Partly. The bare case does not
   emit (2.25 against 2.5). The class that does emit reaches MEDIUM tier, past the only broadcast
   gate, and its size was never measured. I would not deploy without the replay named in M2's fix,
   which costs one script.
4. **Are the six updated tests weaker?** Two are stronger (`test_emerging_does_not_move_dimensions_aligned`
   gained exact values; `test_all_present_legs_flat_is_inconclusive_with_no_flags` gained a direction
   assertion), three are equivalent with a flag added, and one deletion is a real loss:
   `test_present_neutral_sibling_renders_emerging_under_render_flag` was the only guard on the
   configuration M1 shows is now unreachable. The three new F1 tests cover the intended doctrine
   correctly, including the mirror case the old first-sign test could not express. The coverage that
   is missing is not at this layer at all, which is M3.
5. **What the mutation set did not reach.** All four mutants live inside `fuse_flow_vote`, so the set
   is bounded by that function. Beyond it: no mutant and no test observes the directive or the
   emission consequence (M3); the exhausted-lean-with-flat-sibling shape has no guard at the live flag
   setting (M3); and `dominant_side` flipping from NONE to directional, which is the single fact that
   suspends R3, is asserted nowhere directly.

---

## VERDICT (leg 1 of 2)

**NEEDS-FIXES.** 1 blocker, 3 majors, 6 minors. A PASS is defined as no blocker and no major, and this
leg finds both. This is one leg of a two-leg council and is not the council's verdict; the Fable leg
was dispatched in parallel by the caller and is not visible here.

The one-sentence version: the ruling itself is sound and cases C and D are exactly the fix that was
asked for, but the implementation cannot tell a leg that is quiet from a leg that is saying "no", it
was measured at the layer it edited rather than the layer the requirement is written in, and the one
test that would have shown the first problem does not exist while the one test that pinned a related
invariant was deleted in the same commit.

---

## WHAT I VERIFIED (running list)

- `git diff 694dda7 -- src/booksmart/ai/specialists/fusion.py` is empty: the working copy is the
  reviewed revision, so cited line numbers resolve against both. Re-checked at the resume against
  `HEAD=dd49994` for `fusion.py`, `mech_directive.py` and `emission.py`; all three unchanged.
- Live effective config read from inside `booksmart-booksmart-1` via `load_ai_config()`, not from a
  compose render and not from `.env.prod`: both emerging flags False, `specialist_enabled=False`,
  `mech_dimensions_enabled=True`, `brief_mode=mech`, `mech_candidate_enabled=True`.
- Exhaustive 192-combination old-vs-new matrix over `{svi} x {cumulative_delta} x {4 flag settings}`.
- EMERGING reachability probe over all 35 two-leg shapes at all four flag settings, plus a 3-leg
  simulation.
- End-to-end comparison through the real `fuse_panel` and the real `synthesize_directive`, six panel
  shapes, pre-F1 body versus shipped.
- End-to-end emission comparison through the real `decide_emission` with `EmissionParams()` defaults,
  six panel shapes, geometry held identical across arms, every hard gate reported. The four net values
  (2.25 / 3.25 / 4.00 / 6.00) reproduce the hand arithmetic from `emission.py:391-523` exactly, which
  cross-checks the harness against the source.
- Every probe reimplements the pre-F1 body verbatim from `git show 694dda7^` and runs it beside the
  imported production `fuse_flow_vote` / `fuse_panel`, so the comparison is against real code rather
  than against a description of it.
- Consumer sweep by grep, each negative confirmed by reading the file rather than by absence: `COHERENT`
  across `src/`, `skills/`, `config/` and `frontend/src`; `flow_vote` / `flow_agreement` across `src/`;
  `dimensions_aligned` across `frontend/src`; `synthesize_directive` and `fuse_panel` across `tests/`.
- Test-coverage claims checked by reading the fixtures, not by inference: `_fixed_panel` /
  `_finding` in `test_mech_directive_wiring.py:53-81`, `_emerging_findings` in
  `test_fusion_flow_collapse.py:150-162`, and `git show --stat` on both commits.

### What I could NOT check

- I did not re-run the full 5787-test suite. The implementer reported it green and I have no reason to
  doubt it; M3's claim is not that a test fails but that no test exists, which I established by reading
  the fixtures rather than by running anything.
- I did not mutate source to confirm M3 empirically. Two sessions share this working tree and this
  repo has already recorded a mutation-harness revert defect (`b51f716`), so a source mutation from a
  read-only reviewer is the wrong trade. The claim rests on the fixture reading instead, which is
  decisive for `test_mech_directive_wiring.py` (every specialist `bias="LONG"`) and for
  `test_mech_directive.py` (literal `flow_agreement` strings, no `fuse_panel` import).
- I did not replay the 411 stored panels myself. That is M2's recommended fix and it needs the stored
  panel rows; my measurements are over synthetic panels that reproduce the shapes exactly, which
  establishes the per-panel arithmetic but not the population count.
- `specialist_enabled=False` and its consequences were excluded by the coordinator, who measured that
  independently. Nothing in this report depends on it beyond the carried-forward config read.

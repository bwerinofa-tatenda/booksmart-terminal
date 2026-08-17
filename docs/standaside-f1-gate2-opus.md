# Stand-aside F1/B1/M1 - gate 2, OPUS leg

```
STATUS: complete
LAST UPDATED: all five axes, the refuted list, open questions, "what I verified"
              and the verdict are written. Suite and ruff run clean at HEAD.
LEGS: opus: blind review COMPLETE, written incrementally to this file
      fable: dispatched by the caller in parallel, NOT visible to this leg and NOT
      consolidated here; this file is ONE leg of two
      (one incidental exposure to two Fable heading lines is recorded in axis 5)
CONFIRMED: A1-5 BLOCKER; A1-1, A1-3, A1-4, A1-6, A2-1, A3-1 MAJOR;
           A1-2, A2-2, A2-3, A2-4, A3-2, A5-1, A5-2 MINOR
REFUTED: R-1 rollback hatch; R-2 skill-file drift; R-3 the MAJOR half of my own
         A1-2; R-4 my own first A1-6 emission numbers; R-5 the hard B1
         CORROBORATED_OPPOSITION gate; R-6 the M2 headline numbers
VERDICT: NEEDS-FIXES. 22 raw candidates -> 14 verified, 6 refuted.
         1 blocker, 6 majors, 7 minors. A PASS is no blocker and no major (D252).
OUTSTANDING: nothing in this leg. The consolidation of the two legs is the
             caller's step, not this file's.
```

Base commit under review: `34e409c`. Verified no in-scope drift: `git diff --stat 34e409c HEAD
-- src tests skills config` is empty, and `git status --porcelain -- src tests skills config`
is empty. Also verified the plan's own stated base is the same code: `git diff --stat 7c4a2b3
34e409c -- src tests skills config` is empty.

Council shape: this file is the OPUS leg only. A FABLE leg runs in parallel on the identical
scope and is written elsewhere. Neither leg saw the other. This is a two-leg council; if the
FABLE leg did not complete, the consolidated verdict must say so.

## Scope

- `src/booksmart/ai/specialists/fusion.py` (whole file)
- `tests/ai/test_fusion_flow_collapse.py`
- `tests/ai/test_mech_directive_flow_seam.py`
- `tests/ai/test_fusion_alignment.py`
- `src/booksmart/config.py:349-372`
- `src/booksmart/signals/repository.py` (`_FLOW_DOCTRINE`)
- `src/booksmart/ai/mech_directive.py`, `src/booksmart/ai/mech_inputs.py`
- `src/booksmart/ai/mech_dimensions.py`
- `docs/standaside-f1-m2-replay-2026-08-17.md`
- `docs/standaside-f1-skill-prose-draft.md`
- `docs/standaside-f1-gate-opus.md`, `docs/standaside-f1-gate-fable.md`
- `tasks/standaside-fix-plan-2026-08-17.md`

---

# AXIS 1 - is the two-clause counter-state rule correct AND complete?

## Method: enumerate, do not sample

The flow-leg space was enumerated exhaustively rather than by hand-traced cases. The script is
`scratchpad/enumerate_flow.py`; it builds every combination of

- svi: `{TRENDING_LONG, TRENDING_SHORT, DRIFT_LONG, DRIFT_SHORT, ABSORBING, CHOPPY, NEUTRAL}`
  x `{LONG, SHORT, NEUTRAL}`, plus DEGRADED, plus ABSENT = 23 specs
- cumulative_delta: `{TRENDING, DIVERGENT, UNREWARDED, BALANCED}` x `{LONG, SHORT, NEUTRAL}`,
  plus DEGRADED, plus ABSENT = 14 specs

= **322 cells**, and runs each through the real `fuse_flow_vote` in three git worktrees:
pre-F1 (`694dda7~1`), F1 (`694dda7`) and F1+B1 (`34e409c`). Production flag setting (both
`flow_emerging_*` False).

Result:

```
cells:            322
pre-F1 -> F1      112 cells changed
F1     -> F1+B1    42 cells changed
pre-F1 -> F1+B1    74 cells changed   (F1's surviving net delta)
```

`git worktree add`, `PYTHONPATH=src python enumerate_flow.py`, then a diff of the three
matrices. Files: `scratchpad/mat_preF1.txt`, `mat_F1.txt`, `mat_B1.txt`.

## Is the set COMPLETE for its own criterion? Yes.

The implemented criterion is "the state raises `rev_count` and sets `r3_raw`". Enumerated
against `mech_directive.py:437-444` and `:531-535`:

- svi states raising `rev_count`: `ABSORBING` only (`:437`). In the set.
- cumulative_delta states raising `rev_count`: `DIVERGENT` only (`:439`). In the set.
- svi states setting `r3_raw`: `ABSORBING` only. In the set.
- cumulative_delta states setting `r3_raw`: `DIVERGENT` only. In the set.

No flow-leg state is missing under that criterion. `_COUNTER_STATES` is complete as
implemented, and the two clauses of `_counter_state_blocks` do exactly what the ruling says
on the mech-reachable space. That much survives.

What does not survive is the criterion the comment *states*, and three consequences of the
gap between the two.

---

## [opus] [MAJOR] A1-1 `fusion.py:107-117`: the stated membership criterion is false, and the false half is the half a future reader will act on

The comment says:

> The membership test is not a judgement call: it is exactly the set of flow-leg states the
> DIRECTIVE layer already reads as evidence. [...] Deliberately NOT here: svi CHOPPY / NEUTRAL
> and cumulative_delta BALANCED. Nothing downstream reads those as evidence.

Both halves are wrong, in opposite directions.

- **svi CHOPPY IS read downstream as evidence, by a WAIT-class rule.**
  `mech_directive.py:568` `r6 = _fstate(svi) == "CHOPPY"`, and R6 sets `wait_class = True`
  (`:630-632`). It is also read at `:926` (`return "SVI_REGIME:CHOPPY"`) and carries a doctrine
  phrase at `:100`.
- **svi NEUTRAL IS read downstream as evidence.** `mech_directive.py:838-846`, the COILING gate:
  `svi_state in {"NEUTRAL", "DRIFT_LONG", "DRIFT_SHORT"}`.
- cumulative_delta `UNREWARDED`, which the comment does not mention at all, is read only as a
  doctrine phrase (`:112`). That one is genuinely inert, so the omission is harmless but the
  enumeration in the comment is not the enumeration in the code.

Why this is MAJOR rather than a wording nit: this comment is the *entire written justification*
for the membership of a gate that sits on the live emission path, and it is stated as
non-discretionary ("not a judgement call"). A future reader who applies the criterion as
written adds CHOPPY to `_COUNTER_STATES` and silently reverts a third of F1; a reader who
trusts "nothing downstream reads those" reasons wrongly about R6, which is exactly the mistake
A1-3 below shows the team has already made.

Fix: state the criterion that is actually implemented ("raises `rev_count` at `:437-440` AND
sets `r3_raw` at `:531-535`") and delete the "nothing downstream reads those" sentence. Say
instead that CHOPPY is excluded *because R6 already handles it as a WAIT*, which is true and is
the real reason.

---

## [opus] [MINOR, downgraded from MAJOR] A1-2 `fusion.py:336`: B1 is STRICTER than pre-F1 in 2 cells, so "exactly as it did before F1" is false

`fuse_flow_vote`'s docstring (`:332-338`) says a counter-state leg makes the panel

> collapse to INCONCLUSIVE exactly as it did before F1.

Enumeration says otherwise. Exactly two cells are COHERENT pre-F1 and INCONCLUSIVE after B1:

```
ABSORBING/LONG  | cumulative_delta ABSENT :: pre-F1 COHERENT/LONG/1   F1 COHERENT/LONG/1   F1+B1 INCONCLUSIVE/NEUTRAL/0
ABSORBING/SHORT | cumulative_delta ABSENT :: pre-F1 COHERENT/SHORT/-1 F1 COHERENT/SHORT/-1 F1+B1 INCONCLUSIVE/NEUTRAL/0
```

These are clause 2 of the ruling ("a counter-state leg does not CARRY a lone vote") doing
something the ruling's framing does not cover: pre-F1 a lone ABSORBING leg with an **absent**
sibling was a counted COHERENT vote, because the pre-F1 rule was "every PRESENT leg directional
and agreeing" and an absent leg was not present. B1 removes that vote. So B1 is not purely a
correction of F1's over-admission; it also revokes a vote production has been counting since
before F1 existed.

Reachability: LLM path only. On the mech path `_SVI_BIAS` (`mech_dimensions.py:170-178`) forces
ABSORBING to bias NEUTRAL, and `classify_panel_findings` fills every absent key with a typed
DEFER, so neither the directional-ABSORBING nor the absent-sibling half is mech-reachable.

Why MAJOR rather than MINOR: it is an unmeasured behaviour change on the emission path,
described in the code as a restoration when it is not. The M2 replay measured the mech era,
where this cell cannot occur, so nothing in the evidence pack covers it. Either the docstring
is corrected and the change is accepted knowingly, or clause 2 is narrowed to "lone vote beside
a PRESENT abstaining sibling", which is what the ruling was actually about.

---

### AMENDMENT, written after the finding: A1-2 is DOWNGRADED to MINOR. The MAJOR half is refuted.

I recorded "reachability: LLM path only" above and then went to check it rather than
asserting it. It does not hold. `cumulative_delta` ABSENT is unreachable in production on
BOTH construction paths, so the two cells this finding rests on can only be produced by a
unit test calling `fuse_flow_vote` directly.

There are exactly two `SpecialistPanel(...)` construction sites in `src/`:

```
$ grep -rn "SpecialistPanel(" src/ | grep -v "def \|class "
src/booksmart/ai/orchestrator.py:2816:        return SpecialistPanel(
src/booksmart/ai/specialists/runtime.py:499:        panel = SpecialistPanel(
```

- **Mech path** (`orchestrator.py:2816`): `findings = classify_panel_findings(ctx, ladder, now)`,
  which fills every missing key with a typed DEFER (`mech_dimensions.py:1288-1315`).
- **LLM path** (`runtime.py:499`): `findings` is built at `:488` as
  `{key: plans[key]["finding"] for key in SPECIALISTS}`, a comprehension over the FULL
  six-member tuple. Every site that can write that slot stores a real `Finding` and never
  `None`:

```
$ grep -n '\["finding"\]' src/booksmart/ai/specialists/runtime.py
477:                plans[key]["finding"] = _defer_finding(
483:            plans[key]["finding"] = finding
488:        findings = {key: plans[key]["finding"] for key in SPECIALISTS}
$ grep -n '"finding":' src/booksmart/ai/specialists/runtime.py
395:                    "finding": _defer_finding(
434:                plans[key] = {"finding": cached[1]}
```

  A key missing from `plans` raises `KeyError` at `:488` and produces **no panel at all**,
  which is a different failure, not an absent leg.

`fuse_panel` passes `panel.findings` through unfiltered (`fusion.py:470-472`), so nothing
between the two sites can re-create an absent leg.

**What survives, and it is still real:** the docstring at `fusion.py:336` states a
byte-identity ("exactly as it did before F1") that is false over two cells of the
function's own input space. A future reader who trusts it while extending
`_COUNTER_STATES`, or who moves the panel builders, inherits a silent behaviour change.
Correct the sentence to "collapses to INCONCLUSIVE, as it did before F1 whenever both legs
are present". MINOR.

This also kills, on the same evidence, the 14-cell ABSENT-sibling discrepancy I had noted
under the rollback hatch. That candidate was already refuted by its own control (pre-F1
with both flags on is identical to HEAD with both flags on across all 322 cells); this is
a second, independent reason it cannot matter.

---

## [opus] [MAJOR] A1-3 `orchestrator.py:2281-2282`: R6 does not contain a CHOPPY panel, because the emission score reads FUSION, not the directive

This is the consequence of A1-1's second error, and it is the one with teeth.

The natural defence of excluding CHOPPY from `_COUNTER_STATES` is "R6 fires on CHOPPY, so the
directive is BALANCE/WAIT anyway". Measured, that defence is true about the *directive* and
false about *emission*:

```
=== the CHOPPY seam test's own panel (svi NEUTRAL/CHOPPY + cvd SHORT/TRENDING) ===
agreement   COHERENT      <- fusion counts it
dominant    SHORT
regime      BALANCE
conviction  WAIT
dims        0             <- the DIRECTIVE reports zero
rules_fired ['R6 chop / rotation inside value -> BALANCE, WAIT']
```

but the emission module never reads the directive's `dimensions_aligned`:

```python
# orchestrator.py:2280-2282
if fusion_panel is not None:
    panel_aligned = int(fusion_panel.dimensions_for_bias(sig_type))
    panel_opposed = int(fusion_panel.dimensions_for_bias(opposite))
```

and `emission.py:387-391` prefers exactly that pair:

```python
if inputs.panel_aligned is not None and inputs.panel_opposed is not None:
    e1 = params.w_dim * (aligned - opposed)      # w_dim = 1.0
```

So on a CHOPPY panel that F1 newly makes COHERENT, `E1` gains **+1.00** on any signal in the
carried direction, while the directive that a human reads says WAIT with zero dimensions. The
`brief_dimensions_aligned` fallback at `:394` is dead whenever a fusion panel exists, so the
directive's 0 never reaches the score.

`emission.py:124-137` already knows the general shape of this hazard (its comment on why WAIT
is deliberately absent from `conv_mult`), which makes the gap here more surprising, not less.

Fix options, in preference order: (a) have the orchestrator pass `fusion_panel.dimensions_for_bias`
only when the directive is not WAIT-class, or (b) put CHOPPY in `_COUNTER_STATES` and accept the
loss of those 8 mech-reachable shapes, or (c) accept it and say so in writing with the measured
count, because right now nothing in the evidence pack records that F1 moves E1 on WAIT panels.

---

## [opus] [MAJOR] A1-4 `test_mech_directive_flow_seam.py:150-174` and M2 section 5: "a delta-carried COHERENT vote can never reach a directional regime" is false

Both the seam test's comment and the M2 replay's section 5 assert that `_select_regime`'s
SVI-state requirement bounds F1, because only a panel whose SVI leg is the directional one can
reach a directional regime. The test comment states it as a material bound on F1:

> This materially bounds F1: of the panels F1 newly makes COHERENT, only the ones where SVI is
> the directional leg can reach a directional regime at all.

`_select_regime` (`mech_directive.py:813-849`) has the SVI-state gate on the **continuation**
arms only. The **reversal** arms at `:814-818` carry no `svi_state` requirement and no `r3_raw`
guard. Counterexample, run against HEAD:

```
svi NEUTRAL/NEUTRAL + cumulative_delta SHORT/TRENDING + large_trades NEUTRAL/ABSORBED,
trend_1h TRENDING_UP:

flow      COHERENT/SHORT  dominant=SHORT  L0/S1
directive regime=REVERSAL_TOP bias=SHORT conviction=WEAK dims=1 p=0.45
rules     []
```

A directional, non-WAIT directive, carried entirely by the delta leg, with the SVI leg flat.
The bound the test claims does not exist.

Additional defect in the same test, independent of the above: the test *cannot* fail if the
`_select_regime` gate it names were deleted, because its own panel is `svi CHOPPY`, R6 fires,
and `mech_directive.py:645-646` short-circuits `regime = "BALANCE"` **without calling
`_select_regime` at all**. Proven by printing `rules_fired`: `['R6 chop / rotation inside value
-> BALANCE, WAIT']`, and only that. So `assert directive.regime == "BALANCE"` is pinned by R6,
not by the gate the comment credits. See also axis 3.

Fix: correct both prose claims, and if the `_select_regime` SVI gate is meant to be pinned,
pin it with a panel that does not fire a WAIT-class rule (svi `NEUTRAL/NEUTRAL` + a directional
delta leg reaches `_select_regime` with an empty `rules_fired`).

---

## [opus] [BLOCKER, pending the emission run] A1-5 `fusion.py:118-121` + `mech_directive.py:531-535`: F1 can still convert an R3 WAIT into a directional REVERSAL after B1, through the third source of `r3_raw`

This is the gate-1 blocker's exact shape, surviving B1.

`r3_raw` has **three** sources, not two (`mech_directive.py:531-535`):

```python
r3_raw = (
    inputs.svi_pressure_price_divergence          # <- an INPUT from ctx['svi'], not a leg state
    or _fstate(svi) == "ABSORBING"
    or _fstate(delta) == "DIVERGENT"
)
```

`_COUNTER_STATES` is a set of leg STATES, so it covers the second and third disjuncts and
cannot, by construction, cover the first. `svi_pressure_price_divergence` comes from
`ctx['svi']['pressure_price_divergence']` (`mech_inputs.py:262-264`), independent of both flow
findings.

Consequence, run against HEAD:

```
svi LONG/TRENDING_LONG + cumulative_delta NEUTRAL/BALANCED  (F1's ruled win: a genuinely quiet
sibling) + liquidity NEUTRAL/ABSORPTION_WALL, trend_1h TRENDING_DOWN,
ctx svi_pressure_price_divergence=True:

F1+B1:  flow COHERENT/LONG  dominant=LONG  L1/S0
        regime=REVERSAL_BOTTOM bias=LONG conviction=WEAK dims=1 p=0.45
        rules ['R3/R8 suspended (reversal candidate)']

pre-F1 (same panel, dominant NONE as pre-F1 produced):
        regime=BALANCE bias=NEUTRAL conviction=WAIT dims=0 p=0.30
        rules ['R3 price/delta or pressure divergence -> WAIT, reversal risk']
```

Neither leg is a counter state, so B1 does not touch this panel. F1 makes `dominant_side`
directional, `reversal_candidate` (`:456-458`) is newly satisfied, and R3 - the WAIT-class
safety rule that exists for precisely this divergence - is **SUSPENDED** at `:641-642` instead
of fired. That is verbatim the mechanism gate 1 called a blocker.

The reason this was not caught is a factual error in the evidence pack. `docs/standaside-f1-m2-replay-2026-08-17.md`
section 6 says:

> `r3_raw` is true on exactly the counter-state set: svi ABSORBING or delta DIVERGENT
> (`:531-535`)

It is a strict superset of the counter-state set, at the very lines cited. Section 4 of the
same document hedges correctly ("with no **state-leg** r3_raw on any of them"), so the document
contradicts itself and the wrong half is the one B1's sufficiency argument rests on.

Severity is BLOCKER if the resulting directive can cross the emission floor where pre-F1 it
could not. That run is the next thing outstanding.

---

## A1-5 CONFIRMED as a BLOCKER: it EMITS on the live mech path

Run through the real mech candidate binding (`orchestrator.py:4056-4094`: declared tier =
`_CONVICTION_TIER[conviction]`, `confidence_explicit=True`), then the real
`decide_emission`:

```
=== A1-5 CASE B through the mech candidate binding ===
PRE-F1  onset=None : MECH_WAIT decline (regime=BALANCE bias=NEUTRAL conv=WAIT) -> NO_SIGNAL,
                     emission never runs.       R3 FIRED.
F1+B1   onset=None : regime=REVERSAL_BOTTOM conv=WEAK tier=LOW net=2.25 EMIT=False
                     SCORE_BELOW_FLOOR          R3 SUSPENDED.
PRE-F1  onset=LONG : MECH_WAIT decline -> NO_SIGNAL.
F1+B1   onset=LONG : regime=REVERSAL_BOTTOM conv=WEAK tier=LOW net=3.25 EMIT=True  (no reason)
                     R3 SUSPENDED.
```

So with an aligned price onset armed (`aligned_onset_direction`, `emission.py:511-521`,
worth +1.00), the panel goes from **NO_SIGNAL** to an **EMITTED LOW LONG signal**, purely
because F1 made `dominant_side` directional. Without the onset it lands at 2.25 against a
2.50 floor, i.e. 0.25 short: one transition event, or one further aligned dimension, is the
whole margin.

The 2.25 figure also reconciles gate 1's "a counted flow vote is worth 1.75 net emission
points": E1 +1.00 and E3 +1.00 (`brief_support_main` 2.0 x `conv_mult` WEAK 0.5), with E4
0.25 unchanged by F1, so the F1-caused delta here is +2.00, not +1.75. Gate 1's number is
the delta for a panel that was already directional; this one also flips E3 from 0.

Reachability: this is the mech signal path (`AI_MECH_CANDIDATE_ENABLED`, present in
`.env.prod`; value not read, per the secrets rule). The M2 replay's own era split stamps the
panels from 2026-08-05 with `provider` mech, which is evidence the mech directive path is
live.

---

## [opus] [MAJOR] A1-3 revised: the CHOPPY emission flip is real but LLM-signal-path only

Correcting my own finding before reporting it. On the **mech** signal path a BALANCE/WAIT
directive never reaches `decide_emission` at all: `_build_mech_candidate` declines at
`orchestrator.py:4056-4059` with `MECH_WAIT`. So the CHOPPY flip is not reachable there.

It is reachable on the **LLM micro** path (`orchestrator.py:1676-1706`), which is still live
and is selected whenever `_mech_candidate_enabled` is False or the brief was not mech-produced.
There the micro authors the signal independently of the directive, so a BALANCE/WAIT directive
does not suppress it:

```
=== CHOPPY panel, LLM-authored SHORT, RR 2.0, declared HIGH ===
PRE-F1  onset=None  panel_aligned=0  net=1.00  EMIT=False SCORE_BELOW_FLOOR
F1+B1   onset=None  panel_aligned=1  net=2.00  EMIT=False SCORE_BELOW_FLOOR
PRE-F1  onset=SHORT panel_aligned=0  net=2.00  EMIT=False SCORE_BELOW_FLOOR
F1+B1   onset=SHORT panel_aligned=1  net=3.00  EMIT=True   <-- flip
   directive on all four rows: regime=BALANCE conviction=WAIT dimensions_aligned=0
```

A SHORT signal is emitted while the directive shipped beside it says BALANCE / WAIT / zero
dimensions, and the sole cause is the flow dimension F1 newly admits on a CHOPPY panel.

The general decoupling (emission reads fusion, the directive reads its own rules) is
pre-existing and out of scope. What is in scope is that **F1 newly admits the flow duo to the
emission score on WAIT-class CHOPPY panels**: pre-F1 a mech CHOPPY panel could never have a
counted flow vote at all, because `_SVI_BIAS` forces CHOPPY to bias NEUTRAL and the pre-F1 rule
required every present leg to be directional. Severity MAJOR: a real, unmeasured emission flip
caused by the change, on a path that is live in one of the two configurations.

Suggested fix, same as A1-3 above: gate `panel_aligned` on the directive not being WAIT-class,
which fixes A1-3 and shrinks A1-5's margin at the same time.

---

---

## [opus] [MAJOR] A1-6 `fusion.py:118-121`: `cumulative_delta` UNREWARDED now carries a LONE vote, and it is the one delta state the classifier explicitly refuses to call a trend

The two-clause rule is complete for the criterion its own comment names (see the section
above). This finding attacks the criterion instead of the set, on clause 2's own terms:
clause 2 exists so that a leg saying "the push is not working" cannot supply a directional
dimension by itself. `UNREWARDED` says exactly that and is not in the set.

**The state carries a direction, which is what makes it eligible to be a lone vote.**
`classify_cumulative_delta` (`mech_dimensions.py:419-431`):

```python
rewarded   = [tf for tf, kind in verdicts.items() if kind == "REWARDED"]
unrewarded = [tf for tf, kind in verdicts.items() if kind == "UNREWARDED"]
if len(rewarded) > len(unrewarded):
    state, driving = "TRENDING", rewarded
else:
    state, driving = "UNREWARDED", unrewarded
return _mech_finding("cumulative_delta", state, _majority_delta_bias(timeframes, driving))
```

Two things to read off that. The published bias is computed from the **unrewarded**
timeframes, so the direction the panel is handed is the direction of the aggression that is
**not** being paid. And a TIE resolves to UNREWARDED, deliberately: the classifier's own
test says so, `tests/ai/test_mech_dimensions_cumulative_delta.py:179`, "1 REWARDED vs 1
UNREWARDED must not be promoted to TRENDING." So the classifier refuses to call this a
trend, and F1 then lets it be a whole directional dimension on its own.

**24 of the 322 cells involve UNREWARDED and change between pre-F1 and F1+B1. Eight of
those are lone-leg promotions** (the SVI leg abstaining), which is clause 2's subject
matter:

```
CHOPPY/NEUTRAL   | UNREWARDED/LONG    pre=INCONCLUSIVE/NEUTRAL/0  F1+B1=COHERENT/LONG/1
CHOPPY/NEUTRAL   | UNREWARDED/SHORT   pre=INCONCLUSIVE/NEUTRAL/0  F1+B1=COHERENT/SHORT/-1
NEUTRAL/NEUTRAL  | UNREWARDED/LONG    pre=INCONCLUSIVE/NEUTRAL/0  F1+B1=COHERENT/LONG/1
NEUTRAL/NEUTRAL  | UNREWARDED/SHORT   pre=INCONCLUSIVE/NEUTRAL/0  F1+B1=COHERENT/SHORT/-1
CHOPPY/LONG      | UNREWARDED/NEUTRAL pre=INCONCLUSIVE/NEUTRAL/0  F1+B1=COHERENT/LONG/1
CHOPPY/SHORT     | UNREWARDED/NEUTRAL pre=INCONCLUSIVE/NEUTRAL/0  F1+B1=COHERENT/SHORT/-1
NEUTRAL/LONG     | UNREWARDED/NEUTRAL pre=INCONCLUSIVE/NEUTRAL/0  F1+B1=COHERENT/LONG/1
NEUTRAL/SHORT    | UNREWARDED/NEUTRAL pre=INCONCLUSIVE/NEUTRAL/0  F1+B1=COHERENT/SHORT/-1
```

All four SVI states above map to bias NEUTRAL under `_SVI_BIAS`
(`mech_dimensions.py:170-178`), so these are mech-reachable, not LLM-only.

**It emits, on the MECH path, and I ran it rather than argued it.** Composing the real
`fuse_panel` to `synthesize_directive` to the orchestrator's own `_build_mech_candidate`
gate (`:4056-4059`) to `decide_emission`, with svi NEUTRAL, `cumulative_delta`
UNREWARDED/LONG, liquidity ABSORPTION_WALL and `trend_1h=TRENDING_DOWN`:

```
PRE-F1   flow=INCONCLUSIVE/NEUTRAL dom=NONE regime=BALANCE         bias=NEUTRAL conv=WAIT :: MECH_WAIT decline -> NO SIGNAL
F1+B1    flow=COHERENT/LONG        dom=LONG regime=REVERSAL_BOTTOM bias=LONG    conv=WEAK :: MECH CANDIDATE -> net=3.00 tier=LOW EMIT=True
         rules=[]
```

**The control that narrows this finding, and I am reporting it because it cuts against
me.** The same panel with `cumulative_delta` TRENDING/LONG instead of UNREWARDED/LONG
gives the identical result (`REVERSAL_BOTTOM/LONG/WEAK`, `net=3.00`, `EMIT=True`, pre-F1
`MECH_WAIT`). So the emission ROUTE is F1's designed widening and is not
UNREWARDED-specific; that half belongs to A1-5 and is recorded there. What is
UNREWARDED-specific is which evidence is allowed to walk that route. A third control,
`cumulative_delta` BALANCED/NEUTRAL (genuine silence), stays at `MECH_WAIT` and does not
emit, which is the behaviour the ruling intends.

**Nobody has considered it.** `UNREWARDED` appears **zero** times across
`docs/standaside-f1-gate-opus.md`, `docs/standaside-f1-gate-fable.md`,
`docs/standaside-f1-m2-replay-2026-08-17.md`, `docs/standaside-f1-skill-prose-draft.md`
and `tasks/standaside-fix-plan-2026-08-17.md`. No test under `tests/ai/test_fusion_*.py`
constructs an UNREWARDED leg; the only tests naming it are the classifier's own
(`test_mech_dimensions_cumulative_delta.py`) and a renderer test.

**Why MAJOR and not BLOCKER.** It is a doctrine boundary, not a provable inversion:
UNREWARDED means the signs MATCH and the reward is below floor
(`prompt_builder.py:2084`), so it is a weak-but-aligned read rather than a contradiction
like DIVERGENT, and an operator could legitimately rule that it should carry a lone vote.
The defect is that no one chose, and that the shape is untested in the file that owns it.
The fix is one line either way, plus the decision: add `"UNREWARDED"` to
`_COUNTER_STATES["cumulative_delta"]`, or record a `Dnnn` saying a lone UNREWARDED leg is
a real vote and pin it with a test.

---

## A1-5 STRENGTHENED: the reversal route is not bounded by the flow legs AT ALL, so no addition to `_COUNTER_STATES` can close it

A1-5 named the residual route as the `svi_pressure_price_divergence` branch of `r3_raw`.
Working A1-6 turned up a wider one. `rev_count` has **four** sources
(`mech_directive.py:437-444`), and only two of them are flow legs:

```python
if _fstate(svi) == "ABSORBING":               rev_count += 1
if _fstate(delta) == "DIVERGENT":             rev_count += 1
if _fstate(large) in {"ABSORBED", "CLIMAX"}:  rev_count += 1
if _fstate(liq) == "ABSORPTION_WALL":         rev_count += 1
```

`reversal_candidate` needs `rev_count >= 1`, a directional `dominant_side`, and an opposing
prior trend (`:456-458`). F1 is what newly supplies the directional `dominant_side` from a
single flow leg. The A1-6 run above is the measurement: its only `rev_count` source is
`liquidity ABSORPTION_WALL`, no flow leg is in a counter state, `r3_raw` is false, no rule
fires, and it still goes from a pre-F1 `MECH_WAIT` decline to `REVERSAL_BOTTOM` with an
empty `rules_fired`, so the audit trail records nothing about why.

**Consequence for the fix, and this is the point of the finding.** `_COUNTER_STATES` is a
flow-leg-only mechanism. It cannot see `large_trades` or `liquidity`. Any fix that adds
states to that frozenset is treating the symptom; the reversal door stays open through two
sources it structurally cannot reach. The guard belongs at `reversal_candidate`
(`:456-458`) or at the reversal arms of `_select_regime` (`:814-818`), and the natural
shapes are: require `rev_count >= 2`; or require the dominant side to be carried by more
than the flow vote alone; or put an `r3_raw` guard on the reversal arms the way the
continuation arms already carry one at `:826` and `:833`.

---

## A1-1 STRENGTHENED: a third downstream reader of CHOPPY, NEUTRAL and BALANCED, and it is literally named `_EVIDENCE_SENTENCE`

A1-1 refuted the comment's claim that "nothing downstream reads those as evidence" using
R6 (`:568`) and the COILING gate (`:838-846`). There is a third, and it is the most direct
contradiction available, because the table's own name is the word the comment uses.
`mech_directive.py:89-117` is keyed on `(specialist_key, STATE)` and its header says it is
built "over the FULL contract enum, not over the states observed in production". It carries
entries for exactly the three states the comment excludes:

- `("svi", "CHOPPY")` at `:100`, "Signed volume imbalance is choppy with no coherent direction; bias reads {bias}."
- `("svi", "NEUTRAL")` at `:103`, "Signed volume imbalance is neutral, with weak and lagging pressure."
- `("cumulative_delta", "BALANCED")` at `:115`, "Cumulative delta is balanced, with no sustained aggressive flow on either side."

Those sentences render into the KEY EVIDENCE section of the digest a trader reads. The
comment is not merely imprecise about the decision path; it is false about the section of
the product named after the word it uses.

---

# AXIS 5 - was every gate-1 finding actually closed, or argued away?

**Method.** The finding LIST is enumerated from the two gate-1 documents, because that is
where the requests live. Every CLOSURE verdict is checked against the tree at `34e409c` by
running or reading the code. I did not accept the fix plan's own claim about any item.

## Opus gate-1 leg

| id | subject | verdict | evidence |
|----|---------|---------|----------|
| **B1** blocker | a DIVERGENT delta leg is not an abstention | **PARTIALLY CLOSED** | The named panel is closed: `TRENDING_LONG/LONG` beside `DIVERGENT/NEUTRAL` is INCONCLUSIVE at HEAD in the 322-cell enumeration. The CLASS is not closed: A1-5 shows the same WAIT-to-directional inversion surviving through `svi_pressure_price_divergence`, and the strengthening above shows it surviving through `liquidity ABSORPTION_WALL` with no flow counter-state at all. |
| **M1** major | render-only setting makes EMERGING unreachable, closing Decision 8's A/B path | **CLOSED, by retiring the capability** | Measured, not read: with `emerging_enabled=True, emerging_counts_lone_leg=False` the matrix differs from flags-off in **0 of 322 cells**, and the count flag alone also differs in 0. The arm is genuinely gone. The fix plan records at `tasks/standaside-fix-plan-2026-08-17.md:246-247` that this "closes Decision 8's A/B evidence path", and there is no `Dnnn` row for the retirement. See A5-2. |
| **M2** major | sized in panels, never in signals; one flow vote is worth 1.75 net points | **PARTIALLY CLOSED** | `docs/standaside-f1-m2-replay-2026-08-17.md` exists and carries the arithmetic. It still does not measure the change in SIGNALS: the funnel stops at panels. The signal-level runs this gate needed (A1-3, A1-5, A1-6) are not in it, and its central justification is false at its own cited lines (A1-5). Axis 2 below. |
| **M3** major | nothing in the suite can observe the directive-level consequence | **MOSTLY CLOSED** | `tests/ai/test_mech_directive_flow_seam.py` exists and composes the real `fuse_panel` into `synthesize_directive`. Three of its tests are load-bearing against B1 by execution (red state at `4879d20`: 3 failed, 24 passed). One of the six does not test what it claims and cannot fail if its stated guard is deleted (A1-4). |
| m1 | module headline states pre-F1 doctrine | CLOSED | `fusion.py:1-36` rewritten. It now repeats A1-1's false criterion at `:10-11`, which is a new defect inside a closed finding, not a reopening of the old one. |
| m2 | `fusion.py:260` asserts a removed byte-identity | CLOSED | `:258-263` is now the `fuse_flow_vote` signature and its keyword-only marker. The sentence is gone. |
| m3 | `FlowVote` docstring wrong in two places | CLOSED | rewritten at `:167-189`. |
| m4 | one of two sibling EMERGING helpers updated, the other missed | CLOSED | `_emerging_findings` docstring rewritten; both stale section headers carry the correction at `:143-144` and `:309`. |
| m5 | `test_emerging_does_not_move_dimensions_aligned` asserts the opposite of its name | CLOSED | that name no longer exists anywhere under `tests/`. |
| m6 | a stored COHERENT means two things across the deploy, with no marker | CLOSED | `signals/repository.py:627` `_FLOW_DOCTRINE = 2`, written into the row at `:684`. |

## Fable gate-1 leg

| id | subject | verdict | evidence |
|----|---------|---------|----------|
| **MAJOR-1** | all three `trader_expert.md` still teach the repealed contract | **NOT CLOSED** | `skills/{gc,es,nq}/trader_expert.md:51-72` is unchanged at `34e409c`. `:62` still says "neither disagreement nor coherence", `:65` "It is NON-COUNTING", `:66` "Alone it is a WAIT", `:68` "Exhaustion is already filtered out for you". The replacement prose is written and ruled but lives only in `docs/standaside-f1-skill-prose-draft.md`. Holding it back is the CORRECT sequencing given the live bind mount, so this is not a criticism of the ordering; it is a statement that the gate cannot pass on the code alone, because the deploy that lands F1 has to land the prose in the same operation. |
| MINOR-1 | `FlowVote` class docstring states the pre-F1 contract | CLOSED | same edit as opus m3. |
| MINOR-2 | an exhausted lone lean counts on the default path, and the shape is unpinned | CLOSED by B1 | enumeration: `ABSORBING/LONG` beside `BALANCED/NEUTRAL` is INCONCLUSIVE at HEAD, and `test_exhausted_lone_leg_does_not_carry_a_vote` was one of the three red tests at `4879d20`. |
| MINOR-3 | the render flag alone is inert | CLOSED | `config.py:349-372` rewritten, and the inertness is now measured rather than asserted (M1 row above). |

## [opus] [MINOR] A5-1 `docs/standaside-f1-skill-prose-draft.md:125-129`: the ruled half of the exhaustion statement is quarantined inside a section the same document tells the model to skip

The operator ruled that the SPLIT statement ships, and the reason recorded at `:69-72` is
that the second half is "the half that would otherwise be inferred wrongly: a two-leg
agreement carrying an ABSORBING leg still counts, and nothing else in the prompt says so."

That sentence is placed at `:125-129`, inside `### The EMERGING flow lean`. The section
opens at `:106-109` with "**You will not normally see this label.** ... Everything in this
section applies **only** when the panel actually carries `agreement="EMERGING"`; if it does
not, ignore the section." Under the production flag setting EMERGING is unreachable; the
same document says so at `:35-37`, and the M1 row above measures it at 0 of 322 cells. So
the model is instructed to ignore the only place the ruled sentence appears, and the
ruling's stated purpose is not achieved by the drafted text.

The collapse section at `:76-102`, which the model always reads, carries clause 1 at
`:86-90` (DIVERGENT and ABSORBING are not abstentions) and never states clause 2's
exception. Worse, `:89`'s "Either of those beside a directional sibling ⇒ Flow vote = 0 /
NEUTRAL" reads naturally as covering a directional ABSORBING leg that AGREES with a
directional sibling, which is the case the code deliberately leaves counting. So the
always-read section is not merely silent on the ruled point; it leans the wrong way on it.

Fix: move the exhaustion sentence into the collapse section as a sub-bullet under `:89`.
This is prose a human reads, so the wording is the operator's call and not mine. What is
mine is the observation that the draft as written does not deliver the ruling.

## [opus] [MINOR] A5-2 `docs/work-inventory.md`: the render-only retirement has no `Dnnn` row

M1 was closed by deleting a configuration, and the fix plan itself records that this
"closes Decision 8's A/B evidence path"
(`tasks/standaside-fix-plan-2026-08-17.md:246-247`). AGENTS.md's design principles permit
removing a flag that a decision deliberately put there only by "changing the decision
first". `grep -n "flow_emerging" docs/work-inventory.md` returns nothing, so the surviving
`flow_emerging_enabled` rollback hatch and the retired A/B arm are recorded in a task file
and in code comments but not in the decision log. One `Dnnn` row closes it.

## Process note: incidental exposure to the other council leg

While globbing `docs/standaside*gate*.md` to enumerate the gate-1 finding list, the glob
also matched `docs/standaside-f1-gate2-fable.md` and printed two of its heading lines (two
MINORs, one on the prose draft and one on an UNREWARDED test gap). I did not open the file
and have not read its body. Recording it because the value of a council is that the legs
are blind, and a reader should be able to see exactly how blind this one was. Nothing above
was derived from those headings: A1-6 and A5-1 were both already in hand when the glob ran,
A1-6 from the 322-cell enumeration and the `UNREWARDED` grep, A5-1 from reading the draft
end to end.

---

# AXIS 2 - does the M2 replay support the claims it is used to justify?

**Method.** I re-ran the measurement rather than reading it. Dumped the mech-era rows of
`booksmart_data.staging_specialist_findings` myself, re-fused every panel through the real
`fuse_flow_vote` in two worktrees (`wt-preF1` at `33bc3e3`, confirmed to be `694dda7^`, and
the main tree at `9f529de`, confirmed byte-identical to `34e409c` for `src tests skills
config`), and compared. I also verified the live flag premise from inside the containers
instead of taking the document's word for it.

## What the M2 document gets RIGHT, verified independently

**The era split's premise is true, and I checked all three products, not one.**

```
$ docker inspect booksmart-booksmart-1 --format '{{range .Config.Env}}{{println .}}{{end}}' | grep -E "^(AI_SPECIALIST_ENABLED|AI_MECH_...)"
AI_MECH_CANDIDATE_ENABLED=true
AI_SPECIALIST_ENABLED=false
AI_MECH_DIMENSIONS_ENABLED=true
```

Same three values on `booksmart-booksmart-es-1` and `booksmart-booksmart-nq-1`. Neither
`AI_FLOW_EMERGING_ENABLED` nor `AI_FLOW_EMERGING_COUNTS_LONE_LEG` is set in any of the
three, so both default False (`config.py:361`, `:372`). So "only the mech panels describe
the path F1 ships into" holds, and `AI_MECH_CANDIDATE_ENABLED=true` additionally confirms
that the mech candidate path this gate's blocker runs on is the live one.

**Section 2's table reproduces.** My re-fusion over 653 mech panels against the document's
639, a window that has grown by 14 panels since it was written:

| agreement | pre-F1 (mine) | F1+B1 (mine) | pre-F1 (doc) | F1+B1 (doc) |
| --- | --- | --- | --- | --- |
| COHERENT | 4 | 82 | 4 | 78 |
| INCONCLUSIVE | 319 | 241 | 309 | 235 |
| INTERNAL_DISAGREE | 3 | 3 | 3 | 3 |
| WARMING | 327 | 327 | 323 | 323 |

The row deltas sum to exactly +14 on both sides, which is the panel-count difference. The
core measurement is sound and I could not break it.

## [opus] [MAJOR] A2-1 `docs/standaside-f1-m2-replay-2026-08-17.md:72` and `:116-119`: the funnel measures the CONTINUATION route only, and section 5 states the exclusion as a general truth

Funnel step 3 is "and the SVI state admits CONTINUATION", which drops every panel whose
only route to a directional regime is `REVERSAL_*`. `_select_regime` checks reversal
**first** (`mech_directive.py:814-818`) and its two arms carry **no** `svi_state` gate and
no `r3_raw` guard, unlike the continuation arms at `:825` and `:832`. So step 3 is not a
neutral narrowing of the population; it removes one of the two routes entirely, and it
removes the one the gate-1 blocker was about.

Section 5 then states the exclusion without the scope, at `:118-119`: "a COHERENT vote
carried by the delta leg alone can **never reach a directional regime**." That sentence is
false, and it is the same error A1-4 found in the seam test. Measured, composing the real
`fuse_panel` into `synthesize_directive` with svi NEUTRAL (so nothing about SVI is
directional), `cumulative_delta` UNREWARDED/LONG, `liquidity` ABSORPTION_WALL/LONG and
`trend_1h=TRENDING_DOWN`, with `declared_confidence` bound from the conviction tier the way
`orchestrator.py:3967` binds it:

```
PRE-F1   regime=BALANCE         bias=NEUTRAL conv=WAIT     :: MECH_WAIT decline -> NO SIGNAL
F1+B1    regime=REVERSAL_BOTTOM bias=LONG    conv=MODERATE dims=2 declared=MEDIUM
         -> net=4.00 tier=MEDIUM EMIT=True   components={'E1': 2.0, 'E3': 1.5, 'E4': 0.5}
```

A MEDIUM-tier reversal signal where pre-F1 there was no signal at all, no onset needed, and
`rules_fired` empty. `dimensions_aligned = 2`, so it is inside step 4's threshold and
outside step 3's filter.

**The measured size, and it cuts against me, so it is stated here rather than buried.** Of
the 78 panels newly COHERENT under F1+B1 in the mech era, only **2** carry any `rev_count`
source at all, and both are `large_trades ABSORBED`; **zero** of the 8 whose SVI state
cannot reach continuation carry one. So on today's 13-day mech window the omitted route is
worth at most 2 panels of 653, before the `pt_opposes` test that the staging tables cannot
supply cuts it further. The defect is that the evidence pack presents a bound it did not
compute, on the route where the blocker lives, and section 6 of the same document argues
for shipping B1 precisely because `AI_SPECIALIST_ENABLED` may return to true, which is the
configuration where that distribution changes completely.

## [opus] [MINOR] A2-2 `:71` and `:82-83`: funnel step 2 filters on the PRE-F1 stored `rules_fired`, and F1 changes which rules fire in BOTH directions

Step 2 keeps a panel only if no WAIT-class rule fired on it, read off the directive the
system actually produced, which was produced with the pre-F1 `dominant_side`. Four of the
eight rules depend on that value:

- `R3` fires only `if r3_raw and not reversal_candidate` (`:616`)
- `R8` fires only `if r8_raw and not reversal_candidate` (`:637`)
- `:641-642` records the suspension explicitly as `R3/R8 suspended (reversal candidate)`
- `R4` reads `_dims_for_side(dominant) < 2`, which the document itself notes at its
  section 6
- `R1` reads `flow_direction` with `flow_agreement == "COHERENT"`

`reversal_candidate` needs a directional `dominant_side` (`:456-458`), which is exactly what
F1 newly supplies. So a panel that fired R3 under the old fusion can have R3 **suspended**
under the new one, and step 2 excluded it for a reason the change itself removes.

The document corrects for one direction only (rules that newly FIRE, the "upper bound"
paragraph) and not for rules that newly STOP firing. Measured size is small and I am
reporting it: of the 28 mech panels dropped at step 2, the document's own breakdown is R6
on 26, R8 on 1, R3 on 1, so exactly 2 are dropped on suspendable rules, and R6 reads only
svi CHOPPY and price-inside-value (`:568-578`) and cannot be affected by the flow vote.
MINOR on today's data; recorded because the two panels it misses are the two closest to the
blocker.

## [opus] [MINOR] A2-3 `:93-99`: the "18 is an upper bound" justification misdescribes two of the three rules it names

The paragraph says "making a panel COHERENT can newly fire a WAIT-class rule ... R1
(flow-vs-absorption), R5 (options fade) and R7 all read `flow_direction`".

- `R1` is WAIT-class (`:605-607`). Correct.
- `R5` is **not** WAIT-class (`:627-628`): it appends to `fired` and is a one-tier
  downgrade. It removes no panel from the count.
- `R7` is **not** WAIT-class either (`:634-635`). It blocks `CONTINUATION_*` inside
  `_select_regime` via `if not r7` at `:821`, which does bound the continuation count, but
  it leaves the `REVERSAL_*` arms open, so describing it as a WAIT-class rule overstates it
  and hides that it is route-specific.

The conclusion survives for R1 and R7; the mechanism given for it is wrong for R5 and R7,
which matters because the same misreading is what makes the reversal route invisible in
step 3.

## [opus] [MINOR] A2-4 `:50` and `:73`: "`dimensions_aligned >= 2` ... is the emit threshold for the class F1 creates" is false

`TRANSITION_ALIGN` contributes +1.0 when `aligned_onset_direction == sig_type`
(`emission.py:511-521`), and that input is live, fed at `orchestrator.py:2331` from
`_current_aligned_onset_direction`. Measured on the A1-6 panel at
`dimensions_aligned = 1`:

```
no onset    net=2.25  EMIT=False (SCORE_BELOW_FLOOR)   E1 1.0 + E3 1.0 + E4 0.25
onset LONG  net=3.25  EMIT=True                        + TRANSITION_ALIGN 1.0
```

So the funnel's step 4 excludes a population that can emit, and both the panel counts in
section 2's second table and the 18 are understated by whatever share of `dims == 1` panels
coincide with an aligned regime onset. Not sized here, because the onset history is not in
the staging tables.

## Correction to my own A1-6 run, made before consolidation rather than after

My first A1-6 emission probe passed `declared_confidence="HIGH"` freely and reported
`net=3.00 EMIT=True` with no onset. That is wrong for the mech path: `_build_mech_candidate`
sets the tier from `_CONVICTION_TIER = {"STRONG": "HIGH", "MODERATE": "MEDIUM", "WEAK":
"LOW"}` (`orchestrator.py:3967`, `:4056`) and `:1721-1722` copies it into
`declared_confidence`, so a WEAK directive is always LOW. Re-run with the binding
respected, the one-aligned-dimension case is `net=2.25 EMIT=False` and needs an aligned
onset to reach 3.25. The version that emits without an onset is the two-aligned-dimension
case in A2-1 above, at MEDIUM. The finding stands; the arithmetic in its first run did not,
and the corrected numbers are the ones to act on.

## A note on A1-6's live frequency, from the same replay

Of the 78 newly-COHERENT mech panels, **5** carry `cumulative_delta UNREWARDED` and 70
carry `BALANCED`. So A1-6's shape is present in the live window at about 6% of the class F1
creates, and section 4's "every one of the 18 is `svi DRIFT_* + cumulative_delta BALANCED`"
is consistent with that: the UNREWARDED ones exist but did not clear step 4 in this window.
The full newly-COHERENT distribution, which is not in the document:

```
svi   DRIFT_SHORT 35   DRIFT_LONG 34   CHOPPY 5   NEUTRAL 3   TRENDING_LONG 1
delta BALANCED    70   UNREWARDED  5   TRENDING 3
```

The 8 CHOPPY/NEUTRAL rows are the lone-delta-carried votes, which are the ones section 5
says can never reach a directional regime.

---

# AXIS 3 - are the tests load-bearing, or do they only agree with the implementation?

**Method.** Mutation, in a throwaway worktree at `9f529de` (`wt-mut2`, detached, removed
after). Baseline for the four in-scope files: **62 passed**, matching the figure recorded at
gate 1. Every mutant was applied, run, and reverted with `git checkout --`, and the
worktree was confirmed clean between runs. Positive controls were run FIRST so that a
surviving mutant cannot be a broken harness.

| # | mutation | scope run | result |
| --- | --- | --- | --- |
| 3 (control) | drop `"ABSORBING"` from `_COUNTER_STATES["svi"]` | `tests/ai` | **KILLED**, 3 failed |
| 4 (control) | drop `"DIVERGENT"` from `_COUNTER_STATES["cumulative_delta"]` | `tests/ai` | **KILLED**, 4 failed |
| 5 | remove B1 clause 1 (a counter-state leg may ABSTAIN again) | `tests/ai` | **KILLED**, 6 failed |
| 6 | remove B1 clause 2 (a counter-state leg may CARRY a lone vote again) | `tests/ai` | **KILLED**, 1 failed |
| 1 | remove the `svi_state in {TRENDING_*, DRIFT_*}` guard from BOTH continuation arms of `_select_regime` | `tests/ai`, then the FULL suite | **SURVIVES**, 5799 passed / 27 skipped |
| 2 | remove `and not r3_raw` from BOTH continuation arms of `_select_regime` | `tests/ai` + every test file outside it that names `mech_directive` / `synthesize_directive` / `_select_regime` | **SURVIVES**, 1401 + 289 passed |

**The good news first, because it is real.** B1's two clauses are both pinned, and the
controls confirm the harness kills what it should. Clause 1 is pinned by six tests. Clause
2 is pinned by exactly one, `tests/ai/test_fusion_flow_collapse.py::test_exhausted_lone_leg_
does_not_carry_a_vote`, identified by reading the failure rather than by inspection.

## [opus] [MAJOR] A3-1 `mech_directive.py:825` and `:832`: the SVI-state guard on both continuation arms is completely untested, and it is the guard three separate claims rest on

Deleting it passes the entire suite:

```
$ python -m pytest tests -q -p no:randomly        # with MUTANT 1 applied
5799 passed, 27 skipped, 11922 warnings in 494.00s (0:08:14)
```

That guard is load-bearing for three things:

1. `tests/ai/test_mech_directive_flow_seam.py:150-174`, whose name is
   `test_choppy_svi_abstains_but_cannot_reach_a_continuation_regime` and whose comment
   says "This materially bounds F1". A1-4 argued from reading that the test cannot fail if
   the guard is deleted, because R6 short-circuits at `:645` before `_select_regime` is
   called at all. This measures it: the test is green with the guard gone.
2. `docs/standaside-f1-m2-replay-2026-08-17.md:116-119`, whose section-5 structural claim
   is that claim.
3. Funnel step 3 of the same document, which is what turns it into the number 18.

So the one code fact that bounds F1's continuation route is asserted in a test name, in a
comment, in an evidence document and in a funnel, and pinned nowhere. A test that pins it
has to route around R6: use `svi NEUTRAL` rather than `svi CHOPPY`, so no WAIT-class rule
fires and `_select_regime` is actually reached, with a delta-carried COHERENT vote and
`dominant_side` LONG, and assert the regime is not `CONTINUATION_UP`.

## [opus] [MINOR] A3-2 `mech_directive.py:826` and `:833`: the `not r3_raw` guard on the continuation arms is untested too

Same function, same mutation shape, survives everything that could plausibly kill it.
This one matters because `docs/standaside-f1-m2-replay-2026-08-17.md:139-142` uses it as
the whole argument for "B1 is redundant at the CONTINUATION seam": "`_select_regime`
already requires `not r3_raw` for both continuation arms". A safety argument for the change
rests on a guard that no test holds in place. MINOR rather than MAJOR because the argument
it supports is a redundancy claim rather than a correctness one, and because A1-5 already
shows that claim's other half is false for an unrelated reason.

---

# AXIS 4 - the rest of the emission path

**Method.** Rather than another worked example, I enumerated the emission input space:
`panel_aligned` 0 to 5, `panel_opposed` 0 to 5 constrained to 5 dimensions total,
conviction in {WAIT, WEAK, MODERATE, STRONG}, declared in {LOW, MEDIUM, HIGH}, onset in
{None, aligned, opposed}, veto fired or not, and asked what F1's `+1` to `panel_aligned`
does at every point.

Parameters read off `EmissionParams` at HEAD, for the record:

```
floor=2.5  w_dim=1.0  brief_support_main=2.0
conv_mult={'STRONG': 1.0, 'MODERATE': 0.75, 'WEAK': 0.5}
declared_conf={'HIGH': 1.0, 'MEDIUM': 0.5, 'LOW': 0.25}
b1_min_opposed=3  b1_max_aligned=1  clamp_low_max_aligned=1
veto_base=-1.5  veto_corrob_mult={0: 0.33, 1: 1.0, 2: 2.0}
```

## Result 1: F1's `+1` flips EMIT from False to True in 170 of the enumerated combinations, and `conviction=WAIT` is among them at every aligned level

This is A1-3 characterised exhaustively instead of by one example. `E1 = w_dim * (aligned -
opposed)` (`emission.py:391`) reads the FUSION counts, and nothing downstream re-checks
them against the directive, so a panel whose directive says WAIT still contributes its full
`+1.00`. The flip appears at `aligned 0 -> 1, opposed 0, conviction WAIT` and at every
higher aligned level. Those rows are LLM-signal-path only, because `_build_mech_candidate`
declines a WAIT directive at `:4056-4059` before emission is reached; that limit is
recorded in A1-3 and is unchanged.

## Result 2: the minimum emitting shape for the class F1 creates, which settles A2-4

For a WEAK mech directive (so `declared_confidence` is bound to LOW):

```
aligned=1 onset=None   net=2.25  EMIT=False
aligned=2 onset=None   net=3.25  EMIT=True
aligned=1 onset=LONG   net=3.25  EMIT=True     <- one dimension, aligned onset
aligned=3 onset=SHORT  net=3.25  EMIT=True     <- an OPPOSED onset costs exactly 2 dims
```

So `dimensions_aligned >= 2` is the threshold only when no regime onset is in force. With
one, a single dimension emits. The M2 funnel's step 4 uses the `>= 2` form.

## REFUTED, and I had expected this one to land: "F1 can disable the hard B1 CORROBORATED_OPPOSITION gate"

The gate at `emission.py:454-464` fires only when `veto_fired and panel_present and opposed
>= 3 and aligned <= 1`, so F1 taking `aligned` from 1 to 2 does switch it off. It does so in
**72** of the enumerated combinations. In **zero** of them does the signal then emit: every
one is caught by `SCORE_BELOW_FLOOR`, because `E1 = aligned - opposed` is at best `2 - 3 =
-1` and the veto penalty is `-1.5 * 2.0 = -3.0` at that opposition level. The gate weakening
is real and fully masked across the entire input space. Recorded as refuted rather than
dropped, because a future change to `floor`, `veto_base` or `b1_min_opposed` un-masks it and
nothing in the code marks the dependency.

## Nothing else on the emission path is moved by F1

`E3` reads `brief_bias` and `brief_conviction`, both from the directive, so it is not a
fusion-fed route. `E4` reads the declared tier. `P1` reads `opposed`, which F1 can raise as
well as lower, and `E1` is a difference rather than a sum, so F1 is symmetric at the score:
a flow vote against the signal direction costs exactly what a flow vote for it gains. That
symmetry is worth stating because it is the strongest single argument that F1 is not a
one-directional loosening at the emission layer; the asymmetry is upstream, in which panels
become COHERENT at all.

---

# WHAT I CONSIDERED AND REFUTED

Six candidates died. Two of them were mine and one of those was already written into this
file before it was killed, which is why the amendment sits in place above rather than being
quietly deleted.

**R-1. "The both-flags-on setting is described as a rollback hatch but does not roll
back."** The `_COUNTER_STATES` collapse is unconditional, so I expected the hatch to differ
from pre-F1. Killed by its own control: pre-F1 with both flags on and HEAD with both flags
on are identical across all **322** cells. The 14 cells where the vote differs from
flags-off are a property of the flags and are present pre-F1 too.

**R-2. "The three `skills/*/trader_expert.md` may have drifted, so the ruled prose cannot
land as one decision in three files."** Killed by hash: lines 53-69 of the gc, es and nq
copies have identical sha256.

**R-3. My own A1-2, the MAJOR half.** I recorded that B1 is stricter than pre-F1 in two
cells and marked it MAJOR on the emission path. Killed by checking reachability instead of
asserting it: both `SpecialistPanel` construction sites fill all six finding keys, so
`cumulative_delta` ABSENT cannot occur in production on either path. Downgraded to MINOR,
in place, with the evidence.

**R-4. My own first A1-6 emission arithmetic.** I reported `net=3.00 EMIT=True` with no
onset. Killed by the tier binding: `_CONVICTION_TIER` forces a WEAK directive to declared
LOW (`orchestrator.py:3967`, `:4056`, `:1721-1722`), so the correct figure is `net=2.25
EMIT=False`, and the case that emits without an onset is the two-dimension one at MEDIUM.
Corrected in place.

**R-5. "F1 can disable the hard `B1_CORROBORATED_OPPOSITION` gate."** It genuinely does, in
72 of the enumerated emission combinations, by taking `aligned` past `b1_max_aligned=1`.
Killed on consequence: in **zero** of those 72 does the signal emit, because
`SCORE_BELOW_FLOOR` catches every one. Kept in the report as a latent dependency rather
than a finding.

**R-6. "The M2 replay's headline numbers are wrong."** I re-ran it from the database rather
than reading it. Section 2's table reproduces, with every row delta accounted for by the 14
panels the window has grown since. The live flag premise reproduces too, on all three
products rather than the one the document names. The measurement is sound; what fails is
the funnel's scope and two of its justifications.

Partial self-corrections that are recorded above rather than listed here: A1-6's live
frequency is 5 of 78 newly-COHERENT mech panels and none of them is on a reversal route,
and A2-1's omitted route is worth at most 2 panels of 653 in the current window. Both cut
against the findings they belong to and both are stated inside them.

---

# OPEN QUESTIONS

Neither confirmed nor refuted. None of these changes the verdict; they change what a fix
should be measured against.

1. **How large is the reversal route when `AI_SPECIALIST_ENABLED` returns to true?** M2
   section 6 argues that is the reason to ship B1 now, and its LLM-era figure (150 panels
   where the lone directional leg is the counter-state leg, 65 changed by B1) measures the
   counter-state bootstrap, not the liquidity-sourced or large-trades-sourced reversal
   route that A1-5's strengthening describes. Nobody has counted that route in either era.
2. **Do the 2 mech panels carrying a `rev_count` source also satisfy `pt_opposes`?**
   `trend_1h` and `trend_30m` are not in `staging_specialist_findings` or
   `staging_mech_directives`, so the replay cannot answer it. This is the difference
   between "at most 2" and the true number, which may be 0.
3. **How often does an aligned regime onset coincide with a `dimensions_aligned == 1`
   panel?** That is the size of A2-4. The onset history is not in the staging tables.
4. **How often is the LLM micro path actually taken?** A1-3's flip and the 170 WAIT-row
   flips in axis 4 are reachable only there. `orchestrator.py:3028-3030` makes it the
   designed behaviour of every failed mech build, but I did not measure the mech build
   failure rate, so I cannot say whether A1-3 is a rare path or a common one.

---

# WHAT I VERIFIED

Commands run and their results. Everything asserted in this report traces to one of these.

**Repository state.** `git diff --stat 34e409c HEAD -- src tests skills config` empty;
`git status --porcelain -- src tests skills config` empty; HEAD `9f529de`. So the tree I
reviewed is byte-identical to the commit I was given for every in-scope file.

**Exhaustive fusion enumeration.** 322 cells (svi: absent, degraded, 7 states x 3 biases;
cumulative_delta: absent, degraded, 4 states x 3 biases), run in three worktrees:
`wt-preF1` at `33bc3e3` (confirmed `= 694dda7^`), `wt-F1` at `694dda7`, and the main tree.
Plus a both-flags-on pass in the first and last. Cell counts asserted at 322 per file.

**Stored-panel replay.** 3,918 rows dumped from
`booksmart_data.staging_specialist_findings WHERE provider='mech'`, 653 panels, re-fused
through the real `fuse_flow_vote` in `wt-preF1` and in the main tree and diffed. Reproduces
the M2 document's section-2 table.

**Live configuration**, from inside all three containers with a filtered
`docker inspect`, never a bare render: `AI_SPECIALIST_ENABLED=false`,
`AI_MECH_DIMENSIONS_ENABLED=true`, `AI_MECH_CANDIDATE_ENABLED=true` on
`booksmart-booksmart-1`, `-es-1` and `-nq-1`. Neither flow-emerging env var is set in any
of the three.

**End-to-end signal-path runs**, composing the real `fuse_panel` into the real
`synthesize_directive` into the orchestrator's own `_build_mech_candidate` gate into the
real `decide_emission`, with `declared_confidence` bound the way the orchestrator binds it.
Used for A1-5, A1-6 and A2-1, with the pre-F1 arm and two controls (`TRENDING`, `BALANCED`)
on each.

**Mutation.** Six mutants in a throwaway worktree, two of them positive controls run first.
Full-suite run on the surviving one. Baseline for the four in-scope files 62 passed.

**Exhaustive emission enumeration.** `panel_aligned` x `panel_opposed` x conviction x
declared x onset x veto, constrained to 5 dimensions, comparing every point against the
same point with `aligned + 1`.

**Suite and lint at HEAD, unmutated.**

```
$ PYTHONPATH=src python -m pytest tests -q -p no:randomly
5799 passed, 27 skipped, 11922 warnings in 465.99s (0:07:45)

$ PYTHONPATH=src python -m ruff check src scripts tests
All checks passed!
```

The clean run and the MUTANT 1 run return the identical `5799 passed, 27 skipped`, which is
what makes the survival airtight: the mutation changed nothing any test observes.

**Byte-identity** of `skills/{gc,es,nq}/trader_expert.md` lines 53-69, by sha256.

## What I could NOT check

- **The Fable leg.** Not visible to this leg by design. This report is one leg of two; the
  consolidation is the caller's third step, not mine.
- **Production signal history.** I ran the code paths that produce a signal; I did not
  measure how often the live stream has taken them. The four open questions above are all
  of this shape.
- **`pt_opposes` and onset history**, which the staging tables do not carry.
- **Whether the deploy lands the skill prose with the code.** That is an operator action
  and the sequencing is correct as planned; I can only report that the prose is not in the
  tree yet.

---

# VERDICT

**NEEDS-FIXES.** A PASS is defined as no blocker and no major (D252). This leg found
**1 blocker and 6 majors**, so it fails on either count alone.

**Council shape: this is ONE leg of a two-leg council.** A Fable leg was dispatched by the
caller in parallel on identical scope and is not visible to me. This report is a blind
independent review, written incrementally to disk as it was produced, and it is not a
consolidated verdict.

**Raw candidates 22 -> 14 verified, 6 refuted, 2 partially self-corrected inside the
findings they belong to.**

| severity | id | one line |
| --- | --- | --- |
| BLOCKER | A1-5 | F1 still converts an R3 WAIT into a directional REVERSAL after B1, proven end to end on the live mech path, and `_COUNTER_STATES` cannot close the route by construction |
| MAJOR | A1-1 | the `_COUNTER_STATES` membership criterion stated in the code is false, and three downstream readers contradict it |
| MAJOR | A1-3 | emission reads `panel_aligned` from FUSION, never from the directive, so F1 adds `+1.00` to signals whose directive says WAIT |
| MAJOR | A1-4 | the seam test does not test what its name claims and cannot fail if its stated guard is deleted |
| MAJOR | A1-6 | `cumulative_delta` UNREWARDED now carries a lone vote, and it is the one delta state the classifier explicitly refuses to call a trend |
| MAJOR | A2-1 | the M2 funnel measures the CONTINUATION route only, and section 5 states the exclusion as a general truth that is false |
| MAJOR | A3-1 | the SVI-state guard on both continuation arms survives the full 5,799-test suite, and three separate claims rest on it |
| MINOR | A1-2 | `fuse_flow_vote`'s "exactly as it did before F1" is false over two cells, both unreachable in production |
| MINOR | A2-2 | funnel step 2 filters on PRE-F1 `rules_fired`, and F1 changes which rules fire in both directions |
| MINOR | A2-3 | the "18 is an upper bound" justification misdescribes two of the three rules it names |
| MINOR | A2-4 | "`dimensions_aligned >= 2` is the emit threshold" is false when an aligned regime onset is in force |
| MINOR | A3-2 | the `not r3_raw` guard on the continuation arms is untested, and a safety argument rests on it |
| MINOR | A5-1 | the ruled half of the exhaustion statement sits inside a section the same draft tells the model to skip |
| MINOR | A5-2 | the render-only retirement has no `Dnnn` row |

**The one thing to fix first, if only one thing is fixed.** A1-5, and not by extending
`_COUNTER_STATES`. The reversal route takes its `rev_count` from four sources, two of which
are not flow legs at all, so a flow-leg-only frozenset cannot bound it. The guard belongs
at `reversal_candidate` or on `_select_regime`'s reversal arms. A fix that adds states to
the frozenset will pass its own tests and leave the blocker open.

**Gate-1 closure, in one line.** Nine of the thirteen gate-1 findings are genuinely closed
and I could not break any of them. What is not closed: the blocker's CLASS (B1), the
model-facing prose (Fable MAJOR-1, correctly held for the deploy), and the two majors whose
closure artifacts carry new defects of their own (M2 and M3).

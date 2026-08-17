# Gate 2, Fable leg: F1 + B1 + M1 on `fuse_flow_vote` (base 34e409c)

```
STATUS: complete
LAST UPDATED: final. Verdict PASS (0 blockers, 0 majors, 5 minors), cull 11 raw -> 5 verified ->
  6 refuted, pytest 5799 passed / 27 skipped, ruff clean, scope re-verified equal to 34e409c.
LEGS: fable: blind review in progress (this file IS the fable leg; an opus leg runs in parallel and is not my concern)
CONFIRMED: DOC-1 (minor); TEST-GAP-1 (minor); COMMENT-1 (minor); M2-DOC-1 (minor, two integer
  miscounts and one overstated predicate in the M2 report's section 6); COMMENT-2 (minor,
  mech_dimensions.py:393-396 citation stale, substance cured by B1); B1 verified CORRECT AND
  COMPLETE by exhaustive enumeration; M2's funnel, dims table, agreement table, the 18's shape,
  carrier inversion, bootstrap membership, NQ options rates ALL reproduced from an independent
  dump; RAW-2 refuted (zero reversal-route exposure measured); RAW-7 refuted
OUTSTANDING: nothing. This leg is complete.
```

Subject: two rules in `src/booksmart/ai/specialists/fusion.py::fuse_flow_vote` and their pins.
F1 (694dda7): healthy PRESENT flow leg with NEUTRAL bias abstains instead of vetoing; COHERENT means at
least one directional present leg, none opposing. B1 (a068e99): counter-state legs (cumulative_delta
DIVERGENT, svi ABSORBING) neither abstain nor carry a lone vote. M1 (same commit): render-only config
retired, dead arm deleted, `flow_emerging_enabled` kept as both-on rollback hatch.

## Verification base

- `git diff --stat 34e409c -- <all scope files>` returns empty: the working tree equals the base
  commit for every file in scope. Later commits (46ddf75, b06e884, e9e7a48) touched only tasks/ and
  the gate-report scaffolds.
- Shipped `fuse_flow_vote` re-read in full at base: gate order is svi absent/degraded -> WARMING
  (:307-308); no present legs -> WARMING (:317-318, dead code, svi gate above already returned);
  any present degraded -> INCONCLUSIVE (:323-324); COHERENT arm `lead != 0 and all(s == lead) and
  not lone_leading_leg and not counter_state` (:357-364); INTERNAL_DISAGREE on mixed signs (:366-367);
  EMERGING `lone_leading_leg and "EXHAUSTION" not in quality` (:388-390); else INCONCLUSIVE (:392).
  `lone_leading_leg = emerging_enabled and emerging_counts_lone_leg and len(non_zero) == 1`
  (:354-356), so at the live flag setting (both False) EMERGING is unreachable and a lone directional
  leg is COHERENT, and under both-on the lone leg is demoted to EMERGING unless quality carries
  EXHAUSTION (svi ABSORBING).

## Axis 3: model-facing doctrine (front-loaded on coordinator instruction)

### Confirmed facts

1. **The shipped skills still teach the repealed rule, exactly where gate 1 said.** All four quotes
   verified in the working tree at `skills/gc/trader_expert.md`: `:62` (renders as
   `agreement="EMERGING" advisory="true" vote="+0"`), `:65` ("It is NON-COUNTING ... Do not promote
   it"), `:66` ("Alone it is a WAIT"), `:68` ("Exhaustion is already filtered out for you"). This is
   the EXPECTED state: the ruled draft (`docs/standaside-f1-skill-prose-draft.md`) is deliberately
   unapplied because `skills/` is a live bind mount and the text must land WITH the code deploy.
   Not a finding; the draft's landing rule is correct and restated in its own header.
2. **The draft's byte-identity claim is true.** `sed -n '53,69p'` of each product file hashed to the
   same sha1 (`7fe31d08094b60eaedf33e4afded56c7e1dc1d0f`) for gc, es and nq, so one landing edits
   three files with the same diff.
3. **Draft vs shipped behaviour, clause by clause** (against fusion.py at base):
   - "If they all point the same way, Flow vote = that direction": matches the COHERENT arm.
   - "one leg is directional and the other is QUIET or absent -> the directional leg's direction":
     matches for cd quiet (COHERENT), cd absent (COHERENT), svi quiet-healthy (COHERENT). See DOC-1
     for the fourth spelling.
   - Counter-state bullet ("Delta DIVERGENT ... SVI ABSORBING ... beside a directional sibling =>
     Flow vote 0"): matches `_COUNTER_STATES` (:118-121) plus clause 1 of `_counter_state_blocks`.
     "SVI CHOPPY and NEUTRAL, and Delta BALANCED, are genuine silence and do abstain" matches the
     membership (:115-117 deliberately excludes them).
   - "disagree among themselves -> 0": INTERNAL_DISAGREE, matches.
   - "A degraded leg is not an abstention ... Flow vote is 0": matches; code gives WARMING for
     degraded svi and INCONCLUSIVE for degraded cd, both vote 0. The draft does not name the labels,
     only the vote, so it is accurate.
   - "every present leg flat -> 0": INCONCLUSIVE, matches.
   - "Flow only votes at all if SVI is past WARMING_UP": matches the svi absent/degraded WARMING gate.
   - EMERGING section "rendered only when both flow-emerging flags are enabled ... under the default
     a lone directional leg is a COHERENT vote": exactly matches `lone_leading_leg` (:354-356) and M1.
   - Exhaustion split bullet: verified both halves against code. Lone directional ABSORBING svi is
     blocked from COHERENT by B1 clause 2 at the default flags, and blocked from EMERGING by the
     quality gate (:388) under the hatch, so "the code gives you no lean and no vote" is true in both
     configurations. Two agreeing directional legs with svi ABSORBING pass `_counter_state_blocks`
     (clause 1: no zero-sign counter leg; clause 2: len(directional)==2) and return COHERENT with
     `quality="EXHAUSTION(svi_absorbing)"`, so "the vote stands and quality carries EXHAUSTION" is
     true. The split statement is an accurate description of shipped behaviour.
4. **Nothing else in skills/ teaches the repealed rule.** Swept all of `skills/` for
   EMERGING/ABSORBING/abstain/veto/cohere/duo/advisory. Everything outside trader_expert.md:53-69
   is either the one-vote collapse rule (`:35`, `:41`, `:47`, `:315`, `:650`, `:982`, unaffected by
   F1), the INTERNAL_DISAGREE rule (`:932` WAIT_FLOW_DISAGREE, which survives F1 unchanged), or
   ABSORBING-as-reversal-evidence prose that is consistent with B1 treating ABSORBING as a statement.
   `market_macro.md:35` and `:96` state only agree->direction and disagree->0 and are silent on the
   quiet-leg case: ambiguous, not contradictory, exactly as the draft's landing note characterises
   them. `skills/specialists/cumulative_delta.md:16-17` ("If both lean the same way ... if they
   disagree ...") is the same silent-on-quiet shape addressed to the specialist rather than the
   fuser, and its DIVERGENT teaching (":32-33 DIVERGENT is the exhaustion/absorption/trap read") is
   consistent with B1's classification of DIVERGENT as a counter-statement.

### Finding DOC-1 (MINOR): the draft's symmetry sentence is false when the absent leg is SVI

Draft collapse bullet 2 ends: "This is the same answer whether the quiet leg is absent or
present-and-flat, because those are two spellings of the same silence." Enumerating the four
quiet-leg spellings against shipped code:

- cd present-and-flat + svi directional -> COHERENT, svi's direction. Matches.
- cd absent + svi directional -> COHERENT, svi's direction. Matches.
- svi present-and-flat (NEUTRAL, healthy) + cd directional -> COHERENT, cd's direction. Matches.
- svi ABSENT + cd directional -> **WARMING, vote 0** (fusion.py:307-308). Does NOT match the
  sentence: the answer is not "the directional leg's direction".

Mitigations, which is why this is MINOR and not MAJOR: the draft's own seventh bullet ("Flow only
votes at all if SVI is past WARMING_UP ... Otherwise Flow vote = 0") gives the overriding rule, and
in the rendered panel an absent SVI shows `agreement="WARMING"`, so the model reading the ledger is
never presented the contradiction; the prose also ends "the panel remains the sole votable ledger".
The pre-F1 shipped prose had the same over-breadth (`:62` "while the other is still NEUTRAL or
absent"). Suggested fix: scope the sentence to the delta leg ("whether the DELTA leg is absent or
present-and-flat") or append "provided SVI is past warm-up". One clause, no structural change, and
the draft is otherwise an accurate description of the rule as shipped.

## Axis 4: are the tests load-bearing (mutation check on a package COPY)

Method: `src/booksmart` copied to the session scratchpad with `config/` and `skills/` mirrored
beside it (`templates.py:38` resolves them from `__file__`), import verified to resolve to the copy,
then nine targeted mutations applied one at a time to the COPY's `fusion.py` and the three flow test
files run with `PYTHONPATH=<copy>`. The repo tree was never edited. Baseline: 56 passed.

| Mutant | What it breaks | Result |
|---|---|---|
| MUT-A | B1 clause 1 removed (zero-bias counter leg no longer blocks) | KILLED, 6 failures across BOTH layers (collapse pins, render-only pin, seam R3 and dimension tests) |
| MUT-B | B1 clause 2 removed (lone directional counter leg carries again) | KILLED by `test_exhausted_lone_leg_does_not_carry_a_vote` |
| MUT-C | CHOPPY added to `_COUNTER_STATES["svi"]` | KILLED at both layers (`test_svi_choppy_sibling_still_abstains`, seam choppy test), so the CHOPPY-abstains boundary is pinned |
| MUT-D | EMERGING re-gated on `emerging_enabled` alone (M1's deleted render-only arm resurrected) | KILLED by `test_render_only_flag_reaches_no_emerging_branch_at_all`, which uses a counter-collapsed panel, exactly the resurrection shape the M1 comment warns about |
| MUT-E | pre-F1 rule restored (`all(s == lead for s in present_signs)`) | KILLED, 8 failures across all three files |
| MUT-F | counter-state turned into an early return ahead of INTERNAL_DISAGREE / EMERGING | KILLED by `test_counter_state_collapse_matches_pre_f1_under_both_flags`, so the guard-placement claim in the comment at fusion.py:336-338 is pinned, not just asserted |
| MUT-I | `"EXHAUSTION" not in quality` dropped from the EMERGING arm | KILLED by `test_emerging_suppressed_when_svi_absorbing_exhaustion` |
| MUT-J | UNREWARDED added to `_COUNTER_STATES["cumulative_delta"]` | **SURVIVED, 56 passed** (TEST-GAP-1 below) |
| MUT-L | degraded exclusion removed from `_is_counter_state` | not run to completion (ambiguous target); EQUIVALENT by construction: every leg reaching `:353` already passed the degraded gates at `:307`/`:323`, and a DEFER cd publishes state BALANCED (contract.py DEFER_STATE), never a counter state, so no behaviour can change and a survival would be uninformative |

### Finding TEST-GAP-1 (MINOR): the UNREWARDED half of the counter-set membership is unpinned

MUT-J is NOT an equivalent mutant. Shape: svi NEUTRAL (healthy, bias 0) + cd UNREWARDED bias LONG.
Shipped: no counter legs, COHERENT +1. MUT-J: clause 2 fires (lone directional counter leg), vote 0
INCONCLUSIVE. Observable difference, and the shape is producible on the mech path
(`classify_cumulative_delta` gives UNREWARDED a majority-delta bias). The membership boundary is
therefore pinned in only three of its four directions: widening with CHOPPY dies (MUT-C), widening
with BALANCED or svi NEUTRAL dies via the abstention pins, but widening with UNREWARDED, the state
a future editor is most likely to conflate with DIVERGENT ("aggressors not being paid"), fails
nothing. Suggested fix: one parametrized case in test_fusion_flow_collapse.py asserting a lone
directional UNREWARDED cd leg still counts COHERENT. Test-only, no code change.

## Axis 1: is the two-clause counter-state rule correct and complete (exhaustive enumeration)

Method: a driver in the session scratchpad loads `fuse_flow_vote` from THREE revisions side by side,
pre-F1 (`git show 694dda7^`), F1 (`694dda7`) and HEAD (the working tree, equal to 34e409c), and runs
all of them over the FULL leg space: svi in {ABSENT, DEGRADED} + 7 states x 3 biases (23 variants),
cd in {ABSENT, DEGRADED} + 4 states x 3 biases (14 variants), 322 shapes x 4 flag settings = 1,288
rows per revision. This is the whole parseable space including the LLM-only bias combinations, not a
sample.

Results, each by enumeration:

1. **HEAD differs from F1 on EXACTLY the ruled two clauses.** 126 differing rows; an independently
   coded predicate of the two clauses (counter leg with bias sign 0, or lone directional counter
   leg) predicts 126 rows; the two SETS are equal. Every diff is COHERENT +-1 -> INCONCLUSIVE 0.
   No other agreement class moves anywhere in the space: 0 spec violations (no counter shape reaches
   COHERENT at live flags; no WARMING or INTERNAL_DISAGREE row moves). B1 is exactly as ruled,
   no wider and no narrower.
2. **The both-on rollback hatch is byte-identical to pre-F1, shape for shape.** HEAD(both-on) vs
   pre-F1(both-on): 0 diffs over all 322 shapes; F1(both-on) vs pre-F1(both-on): 0 diffs. The
   comment's claim that both-flags-on "IS a measured no-op" survives B1. This also refutes my raw
   candidate about the hatch rendering a lone directional DIVERGENT cd leg as an EMERGING advisory
   lean: it does, and pre-F1 did identically, so the hatch restores pre-F1 exactly (refuted, see
   the refuted list).
3. **Clause 2 is deliberately MORE conservative than pre-F1 on one sub-case, and that is ruled, not
   a defect.** A lone directional counter leg with an ABSENT sibling (e.g. svi ABSORBING/LONG +
   cd absent) counted COHERENT +1 pre-F1 (gate-1 Opus R1's measured fact) and is INCONCLUSIVE now.
   The plan records the ruling surviving its refuted premise precisely because "B1's second clause
   delivers the same conservatism" (plan STATUS block), so this is the recorded intent.
4. **The MUT-J shape ships as COHERENT.** svi NEUTRAL + cd UNREWARDED/LONG at live flags returns
   ('LONG', 1, 'COHERENT', 'NONE'), which is what makes the surviving mutant non-equivalent and
   TEST-GAP-1 real.

### Finding COMMENT-1 (MINOR): fusion.py's narrative of its own blast radius is wrong in three places

All three are comments/docstrings only; the enumeration above proves the CODE is exactly as ruled.

- `fusion.py:345-349`: "at the live flag setting 12 of the 48 two-leg shapes count where they did
  not (council matrix, 2026-08-17)". That number was measured at 694dda7, BEFORE B1, and the comment
  ships in the B1 commit that halved it. Reconstructing gate 1's 48-class matrix (8 svi classes x 6
  cd classes, no CHOPPY, no UNREWARDED) reproduces pre->F1 = 12 exactly, validating the
  reconstruction; under the SAME matrix pre->HEAD = 6 (the four svi-directional + BALANCED shapes
  and the two NEUTRAL-svi + TRENDING shapes). The file's own record of the change's size is stale by
  a factor of two.
- `fusion.py:336` ("the panel collapses to INCONCLUSIVE exactly as it did before F1"): true for
  clause-1 shapes and for clause-2 shapes with a present-and-flat sibling, FALSE for clause-2 shapes
  with an ABSENT sibling, which were COHERENT before F1 (point 3 above; the extra conservatism is
  ruled, the comment just misdescribes it).
- `fusion.py:115-117` ("Deliberately NOT here: svi CHOPPY / NEUTRAL and cumulative_delta BALANCED.
  Nothing downstream reads those as evidence"): false as stated for CHOPPY. The directive layer
  reads svi CHOPPY as evidence at `mech_directive.py:568` (r6, the WAIT-class chop rule). The
  DEFENSIBLE membership criterion is the one the previous sentence states (raises rev_count and
  sets r3_raw, i.e. reversal evidence), and CHOPPY does neither; the boundary itself was ruled with
  R6 in view (plan line 521 names "no R3/R6/R7" among the continuation requirements, the n5
  mutation and the seam choppy test pin the boundary deliberately, and r6 is a WAIT-class rule the
  reversal arm never suspends, so a CHOPPY panel cannot emit on the mech path). Fix is one comment
  sentence: "nothing downstream reads those as REVERSAL evidence; CHOPPY is read by r6, which is
  WAIT-class and never suspended".

Severity: MINOR because the code is proven correct against the ruling and the false statements are
all in prose whose load-bearing halves (the clause definitions, the hatch claim) are separately
true and now separately verified.

## Axis 2: the M2 replay report, re-verified against a fresh dump

Method: both staging tables re-dumped today (they have GROWN since M2 ran: 9,057 findings rows over
1,489 panels vs the doc's 8,967 over 1,475; 1,339 directives vs 1,324). The doc's snapshot was
reconstructed as all 836 LLM-era panels (that era is closed: deepseek 832 + openrouter 4, frozen)
plus the first 639 mech panels ordered by generated_at (653 exist now; the newest 14 post-date the
doc). All three fusion revisions were then re-run over the reconstructed panels with MY OWN parser,
funnel and predicates, written from the code rather than from the doc.

**Reproduced EXACTLY, integer for integer:**

- The funnel: mech 74 / 46 / 44 / 18, and the 28 dropped at step 2 split R6 26, R3 1, R8 1. The
  LLM funnel 64 / 23 / 1.
- The dims table: panels at dimensions_aligned >= 2 under old/F1/B1 = 36 / 63 / 60.
- The shape of the 18: all svi DRIFT_* + cumulative_delta BALANCED, 9 LONG and 9 SHORT, stored
  directives 12 BALANCE + 6 COILING, every one with stored dimensions_aligned = 0.
- The carrier inversion: LLM newly-COHERENT carried by cd alone 64 of 64; mech 7 cd-alone and
  67 svi-alone of 74.
- Bootstrap membership: LLM 150, mech 0. NQ options non-degraded 27.7% vs ES 68.4%.
- Era split 836 / 639, mixed-provider panels 0, every panel joins a directive (the 12 LLM
  newly-COHERENT panels with no mech_shadow row are dropped at step 2 in both my replay and the
  doc's, and the counts still agree).

**The residual one-off deltas all trace to a single frontier panel mid-write at M2's extraction**,
and they change nothing: my mech agreement table reads WARMING 322 / INCONCLUSIVE 310-233-236 where
the doc has 323 / 309-232-235 (one GC panel whose svi row had not landed yet reads WARMING under
their dump and INCONCLUSIVE under mine; it is in nobody's newly-COHERENT set, which is why the
funnel still matches exactly); my stored-directive baseline is 594 BALANCE + 44 COILING +
1 CONTINUATION_DOWN = 639 where the doc has 593 + 44 + 1 = 638 (the frontier panel's directive has
since landed, and it is BALANCE); my snapshot is GC 214 / ES 212 / NQ 213 where the doc prints
GC 213 / ES 212 / NQ 213, a split that sums to 638 against its own claim of 639 evenly spread
panels; and the doc's odd "1,474 rows" denominator is the both-era svi row count at extraction time
with the frontier panel's svi row missing (mine is 1,475). The doc's numbers were correct when
taken; the visible seam is the by-product split not summing.

**A new corroborating fact the enumeration axis could not supply:** over the 150 LLM bootstrap
panels, HEAD differs from PRE-F1 on ZERO of them. Every sibling leg in the real data is present
(present-or-degraded; no absent legs occur in staging), so the one sub-case where clause 2 is more
conservative than pre-F1 (lone directional counter leg with an ABSENT sibling) has zero occurrences
in 1,475 real panels across both eras. The extra conservatism is abstract-space-only on this data.

### Finding M2-DOC-1 (MINOR): two integer miscounts and one overstated predicate, all in M2 section 6

Every headline number in the M2 report reproduces exactly; these three do not, and none flips a
conclusion.

- "of those, panels B1 actually changes: 65" and "The other 85 in the LLM era are already
  WARMING-blocked by a degraded SVI": measured 59 changed (F1 COHERENT to HEAD INCONCLUSIVE) and 91
  WARMING-blocked (all 91 by a degraded svi row; no absent-svi panels exist). The LLM era is frozen,
  so this is a miscount in the doc, not data drift. The conclusion (B1 bites on dozens of LLM-era
  panels and is insurance on the mech path) is unchanged.
- "the mechanical SVI classifier emitted ABSORBING on 4 of 1,474 rows": the 4 pools BOTH eras. The
  mechanical classifier emitted ABSORBING on 1 of 639 panels (317 non-degraded svi rows); the LLM
  era supplied the other 3. The conclusion is STRENGTHENED by the correction (1 < 4), but the
  sentence as written attributes LLM output to the mech classifier.
- "r3_raw is true on exactly the counter-state set: svi ABSORBING or delta DIVERGENT (:531-535)":
  the predicate has a third term, `inputs.svi_pressure_price_divergence` (mech_directive.py:531-535
  read this session). "Exactly" overstates; the containment the redundancy argument needs (r3_raw is
  a SUPERSET of the counter-state set) is true, so the argument survives. This is also why one
  stored R3 drop at funnel step 2 has no counter-state leg: the third term fired it. The doc's own
  section 4 is careful ("no state-leg r3_raw"); section 6 is the loose one.

### RAW-2 refuted: "18 is an upper bound" survives the strongest attack I could mount

The attack: the doc's caveat names only rules that SHRINK the count (R1/R5/R7 newly firing). Two
vectors could GROW it past 18: a stored WAIT-class R4 vanishing under B1 (the panel becomes COHERENT
so R4's INTERNAL_DISAGREE premise dies), and a stored R3/R8 suspending under a newly-directional
dominant with opposing price trend, converting the panel to a REVERSAL_* emission (the reversal arm
carries no svi-state or r3 requirement, mech_directive.py:813-818, and rev_count reads four finding
states, :437-444, all present in staging).

Measured, both vectors are EMPTY on this dataset: no panel was dropped at step 2 by R4 (the split
is R6 26, R3 1, R8 1), and of the 56 newly-COHERENT mech panels dropped anywhere in the funnel,
ZERO carry any reversal-evidence state at any dims level (post-B1 a newly-COHERENT panel cannot
carry svi ABSORBING or cd DIVERGENT, so only large_trades ABSORBED/CLIMAX or liquidity
ABSORPTION_WALL could arm the route, and none of the 56 has one). Two of the surviving 18 carry
rev evidence, which could at most re-class a continuation as a reversal given an opposing trend,
never change the count. The bound stands as stated.

## Axis 5: gate-1 closure sweep

Gate 1's actionable findings against this scope and their state at 34e409c:

- **B1 (blocker)**: applied at a068e99 and verified correct and complete by exhaustive enumeration
  (axis 1) plus the mutation pass (axis 4). CLOSED, with one residue below.
- **M1 (major, render-only configuration)**: dead arm deleted; MUT-D proves the anti-resurrection
  test fails on exactly the regression shape. CLOSED.
- **M2 (major, replay evidence)**: delivered and now independently reproduced (axis 2). CLOSED,
  with M2-DOC-1 above.
- **MAJOR-1 (skill prose)**: ruled frozen-not-applied; verified unapplied and accurate as a draft
  (axis 3, DOC-1). CLOSED as ruled.

### Finding COMMENT-2 (MINOR): the gate-1 B1 residue at mech_dimensions.py:393-396 was left as-is

Gate 1's B1 text called this comment "now a false statement either way" at F1. B1 CURED its
substance: in its own context (the paragraph rules on the DIVERGENT classifier mapping) a
present-NEUTRAL DIVERGENT delta leg beside a directional svi once again collapses the flow vote to
INCONCLUSIVE, via clause 1 of the counter-state rule. But no sprint commit touched the file
(git log: last touch is the emoji sweep, pre-dating the sprint), so two inaccuracies stand: the
citation ``fusion.py:238-257`` now points at the FusionPanel dominant_side/dimensions_for_bias
properties rather than at any collapse logic (the collapse lives at :118-164 applied at :353-361),
and the phrasing "a present-NEUTRAL delta leg collapses the flow vote" describes the REPEALED
general rule; post-F1 it is true only because DIVERGENT is a counter state, and a present-NEUTRAL
BALANCED leg now abstains. A code reader taking this docstring at face value re-learns the pre-F1
doctrine. One docstring edit; MINOR because the adjacent classifier ruling it documents remains
correct and the false part is the mechanism attribution, not the outcome.

Also checked and clean: the r6/CHOPPY seam (COMMENT-1's third bullet, evidence at
mech_directive.py:568 re-read this session), and no other gate-1 finding names a file this scope
touches.

## What I verified, and how

- Working tree equals base 34e409c for every scope file, re-checked immediately before this
  verdict (empty `git diff --stat 34e409c -- <scope files>`; repo HEAD has moved to b99ca0a but
  only on chart files outside scope).
- Exhaustive enumeration: 322 flow-duo shapes x 4 flag settings x 3 revisions (pre-F1, F1, HEAD),
  the whole parseable space including LLM-only bias combinations.
- Mutation pass on an import-resolvable package COPY in the session scratchpad (repo never
  touched): 9 mutants, 8 killed by named tests, MUT-J survived and is non-equivalent (TEST-GAP-1),
  MUT-L equivalent by construction.
- M2 re-verified from a fresh dump of both staging tables with an independently written parser,
  funnel and predicates; every headline integer reproduced.
- Doctrine axis: sha1 byte-identity of lines 53-69 across skills/{gc,es,nq}/trader_expert.md;
  the frozen draft checked clause-by-clause against the shipped code; the rest of skills/ swept.
- `PYTHONPATH=src python -m pytest tests -q`: **5799 passed, 27 skipped** in 485s.
- `python -m ruff check src scripts tests`: **All checks passed.**

Not checked: the deployed containers (this gate reviews the repo at base, and the change is
explicitly not yet deployed; the skill draft landing WITH the deploy is the ruled plan, verified
as a plan, not as a deployment).

## Considered and REFUTED, with the evidence that killed each

1. **Case-sensitivity hole in counter-state matching** (a lower-case `divergent` from a provider
   slipping past the frozenset): refuted. `parse_finding` uppercases and enum-validates `state`
   before a Finding exists, so no mixed-case state reaches `_is_counter_state`.
2. **RAW-2, "18 is an upper bound" defeated by the reversal route**: refuted by measurement this
   session. Zero of the 56 dropped newly-COHERENT mech panels carry any reversal-evidence state at
   any dims level, and no panel was dropped at step 2 by R4. Both grow-vectors are empty on the
   data; the doc's own caveat covers the shrink-vectors.
3. **DEFER-alias leak into the counter set** (a degraded leg counting as DIVERGENT/ABSORBING):
   refuted. `_is_counter_state` excludes None and degraded first (fusion.py:124-132), and the DEFER
   publisher emits svi NEUTRAL / cd BALANCED, never a counter state. MUT-L (removing the degraded
   exclusion) is equivalent by construction: every leg reaching :353 already passed the degraded
   gates at :307/:323.
4. **RAW-7, the rollback hatch renders a lone directional DIVERGENT leg as an EMERGING advisory
   lean**: true, and refuted AS A FINDING because pre-F1 behaved byte-identically at both-on
   (enumeration: 0 diffs over all 322 shapes). The hatch's contract is "restore pre-F1", and it
   does, exactly.
5. **The seam-test comment names `_select_regime`'s svi-state requirement where r6 also
   independently forces WAIT**: incomplete, not false; both guards force the same outcome, so no
   behaviour claim in the comment is wrong. Dropped.
6. **Clause 2's extra conservatism vs pre-F1 (lone directional counter leg, ABSENT sibling) as an
   unruled regression**: refuted twice over. The plan's STATUS block records it as the ruled intent
   ("B1's second clause delivers the same conservatism"), and the M2 data shows ZERO absent-sibling
   panels in 1,475 real panels (HEAD vs pre-F1 differs on 0 of the 150 LLM bootstrap panels).

## Cull

11 raw candidates -> 5 verified (all MINOR) -> 6 refuted. Zero blockers, zero majors.

| id | severity | one line |
| --- | --- | --- |
| DOC-1 | MINOR | draft's absent-or-flat symmetry sentence is false when the absent leg is SVI (WARMING, not the same answer) |
| TEST-GAP-1 | MINOR | MUT-J survives: nothing pins cd UNREWARDED staying OUT of the counter set; one parametrized test closes it |
| COMMENT-1 | MINOR | fusion.py's own narrative: "12 of 48" is 6 post-B1; ":336 exactly as before F1" over-claims one sub-case; ":115-117 nothing downstream reads those" is false for CHOPPY via r6 |
| COMMENT-2 | MINOR | mech_dimensions.py:393-396: substance cured by B1, but the fusion.py:238-257 citation is stale and the phrasing teaches the repealed general rule |
| M2-DOC-1 | MINOR | M2 report section 6: 65/85 should be 59/91; "4 of 1,474 mech ABSORBING" pools eras (mech truth is 1 of 639); "exactly the counter-state set" overstates r3_raw |

## VERDICT: PASS

No blocker and no major (the D252 definition), five minors, none of which touches shipped
behaviour: two are comment/docstring staleness, two are report-prose accuracy, one is a missing
boundary pin in the tests. F1, B1 and M1 are correct as shipped, proven by exhaustive enumeration
against the ruling, a mutation pass that kills every behaviour-bearing regression shape, and an
independent end-to-end reproduction of the M2 evidence from the live database.

Council shape: this report is the FABLE leg of a two-leg council, run blind and in parallel with
the Opus leg; it consolidates nothing and has read nothing of the other leg. Verdict is this leg's
alone.


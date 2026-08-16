# Book persistence plan, gate 11, Fable leg (blind)

Subject: `tasks/book-persistence-plan.md` revision 12 at `a351dc3`.
This is ONE leg of a two-model council. Written blind; the other leg's output has not been seen.

```
STATUS: complete
LAST UPDATED: verdict written. All four axes done: (a) all ten gate 10 findings verified cleared
  per site; (b) composition verified intact; (c) A3-A7 verified releasable on their own terms;
  (d) four new findings, all minor. Cull: 10 raw candidates -> 4 verified -> 6 refuted or
  verified-true. VERDICT: PASS (0 blockers, 0 majors, 4 minors), which releases A3-A7 per A-D33.
LEGS: fable: blind review COMPLETE (this file). Other leg: dispatched by caller, never seen by me.
CONFIRMED: C10-1..C10-10 cleared per site; composition intact; F1, F2, F3, F4 (all minor).
OUTSTANDING: none.
```

## VERDICT: PASS. 0 blockers, 0 majors, 4 minors. A3-A7 are RELEASED by this leg's verdict.

The plain sentence the operator is waiting for: **the contested half is releasable on its own
terms.** A3 through A7 are implementable as written; every step carries a verify; the red tests
precede their code structurally, not just by convention (schedule rows 7h before 7m before 7g put
the harness assertion ahead of migration 0035, and every red-test step is its own commit); the
Blocked-by column binds every contested row to "the releasing gate (A-D33)" directly or through a
predecessor; the 7w/C3 mutex is scoped to the measured two-file collision set with the C2-failure
vacancy stated; and the design facts I could re-check against today's repo all still hold (0034 is
the alembic head, no 0035 exists, `tests/monitoring/` still absent as step 4 claims,
`tests/heatmap/` present as A1/A2 left it).

All four findings are log-field self-description defects in the new structural narration. None
touches a binding instruction, a release condition, a design step or a verify. Under the settled
discriminator (stale fact in binding text = blocker; in a log field = major or minor, majors
reserved for release-path misdirection) they are minors, cleared in the next revision without
re-gating.

## FRAME (verified)

- HEAD at review start: `d296e9f`. Plan's last commit: **`a351dc3`** ("docs(book): write rev 12
  clearing all ten gate 10 findings"). Between the gate 10 pin `ca4964b` and `a351dc3` sit
  `28e1fc7` (logs A0 step 2 outcome into NEXT) and the rev 12 commit itself.
- Delta `ca4964b..a351dc3 -- tasks/book-persistence-plan.md`: 475 insertions, 328 deletions.
- Rev 12 blob is 4,648 lines (ca4964b blob 4,501).
- Previous gate: `docs/book-persistence-plan-gate-10-review.md`, FIX-FIRST, 0 blockers, 2 majors
  (C10-1 nine sites, C10-2), 8 minors (C10-3..C10-10). Anchors against `ca4964b`.
- Blob map of a351dc3: header blocks :1-380; STATUS :385; RELEASE :451; NEXT :480; GATE :739;
  LAST UPDATED :933; DONE :1127; DECIDED :1201; OPEN :1273; O1-O3 :1346-1694; Part C :2679;
  Part A :2967; A3 :3566; A4 :3802; A5 :4210; A6 :4285; A7 :4331; risks :4365; ordering :4485;
  schedule :4599.

## AXIS (a): per-site clearance of gate 10. ALL TEN CLEARED.

Method: every gate 10 site re-anchored from ca4964b into the a351dc3 blob, the fix read at the new
site, and the retired strings swept multiline over the whole blob.

- **C10-1 (major, nine sites): CLEARED.** The `rg -U` sweep for the seven retired strings
  (`no gate can`, `fails identically`, `NO runnable instrument`, `2026-08-19`, `Not a council`,
  `quota-exhausted`, `daemon is down`) over the a351dc3 blob returns **zero live hits**; the eight
  matching sites (:37-40, :402, :546-547, :642, :705-706, :951-955, :3149, :4078) are all
  quotational, each naming the old text as old. All nine sites individually verified at their new
  anchors, including site 8 in A4 (:4078-4082, the "Docker daemon is down" clause struck and
  marked measured-false) and site 9 in the effort-routing bullet (:4378-4381, shape now resolved
  from the STATUS block at dispatch time).
- **C10-2 (major): CLEARED.** A-D33 now points at "THE DISPATCH SPEC IN THE STATUS BLOCK'S NEXT
  FIELD, AS IT STANDS AT THE MOMENT OF DISPATCH"; the frozen three-axis "Its scope is unchanged"
  sentence is gone.
- **C10-3: CLEARED** (narration deleted, fact preserved once at :990-991; residue zero).
- **C10-4: CLEARED** (tally gone everywhere; enumeration once, in carry-item 2; rev 9 header block
  says "no tally is kept anywhere").
- **C10-5: CLEARED** (paraphrase at :778-781; "exactly as the plan states" zero hits).
- **C10-6: CLEARED** (`<N>` parameterisation at :570-572, :655-658).
- **C10-7: CLEARED at both sites** (spec :557-565; `docs/work-inventory.md:296` amended: "Gate 10
  has since run the composition check and found the composition untouched").
- **C10-8: CLEARED** (:999-1006). **C10-9: CLEARED** (:587-598). **C10-10: CLEARED** (header :3-7
  corrected; REVISION 11 and 12 blocks exist).

## AXIS (b): the structural collapse deleted narration only. VERIFIED.

- A-D decision rows 7 = 7; schedule digit rows 21 = 21 plus the struck O1 row; whole-document
  `^| [0-9]` rows 57 = 57.
- The blob tail (last 250 lines: A7 tail, risks tail, ordering, mutexes, schedule) is
  byte-identical between ca4964b and a351dc3. The diff hunks touch ONLY: header blocks, the
  STATUS-block fields, the "Open, needs a ruling" intro, the A-D33 row, A4 step 2's G9-3 note, and
  the effort-routing bullet. Part C, the Part A design prose, A3's steps, A5-A7 and the schedule
  are byte-identical with what gate 10 reviewed.
- Pointer resolution: STATUS's pointers to GATE/NEXT/OPEN resolve; `tasks/lessons.md` carries the
  Codex-liveness lesson NEXT points at; `tasks/book-persistence-a0-step2-2026-08-16.md` exists;
  the gate 10 report exists. One pointer fails to resolve: finding F1.
- Every sha in DONE and NEXT resolves as a commit with a matching message; the red-first ordering
  claims are true in history (3544740 < bcf88f5, 8ce2ea8 < 7986f67, 798c2ed < c219afa); row 6b's
  no-commit claim is true; the landing probe `git log --oneline ac7017a..HEAD` shows what NEXT
  says it shows.

## AXIS (c): releasability of A3-A7. VERIFIED SOUND.

- **A3** (:3566-3801): nine steps, red-code-green. Steps 1-4 are pytest red steps, each with named
  mutations; step 5 is the harness half in the A-D34 option-1 form (`$revertTo = '0021'`,
  `Assert-HeadRevision` computed from `ScriptDirectory`, `Assert-0035Applied` on the head-side leg
  (G6-9), the reverted and re-upgrade legs, the comment repair with the rev 9 boundary correction);
  steps 6-8 code (three settings atomic; model plus every registry, with the two known red-suite
  traps pre-repaired in-commit; migration 0035 fully defined with `compress_orderby` explicit and
  the `-1`-vs-A-D34 distinction spelled out); step 9 greens the harness. The release banner points
  at the releasing gate (A-D33), effort xhigh.
- **A4** (:3802-4208): the construction block with all four names initialised ahead of the
  condition; the sampler construction moved to :5783-5789 where its dependencies are in scope
  (G6-3); the five lifecycle sites enumerated with anchors; four red tests pinning B3, B6, the
  bound (G8-1's redesign, RUN both arms 2026-08-15: un-mutated 5.02 s PASSED, mutated 15.00 s
  FAILED on elapsed time) and the sampler done-callback; deterministic fixture spec for the racy
  mutation (F9); compose plumbing default-off; deploy in deploy.ps1's own order; activation gated
  on C2 per A-D30; the weekend test with the fixed-window rationale.
- **A5-A7** (:4210-4363): the tier-pinned cursor with its negative control (blocker 4's pin), the
  byte-identity test against A1's golden fixture, clamps, the closed-at-top range asserted from
  both sides, the A6 texSubImage2D withdrawal preserved, A7's STOP with O1 closed as A-D31.
- **Ordering and schedule** (:4485-4648): no implementation hold; released rows (1, 2-historical,
  3, 3p, 4, 5, 6a, 6b, 8) startable now; contested rows 7, 7w, 7h, 9, 10, 11, 12 each carry "the
  releasing gate (A-D33)" in Blocked-by and 7m, 7g, 9a, 9b, 9w inherit it through predecessors
  exactly as row 7h's note states. **Row 7m (migration 0035) is blocked by row 7h (the harness
  assertion that pins it), and 7g by 7m**, so red-before-green is enforced by the table, not by
  discipline. The mutex ("A3 steps 6 and 7 and C3's Python steps do not run concurrently") is
  scoped to the measured `{main.py, config.py}` set, with row 7w carrying it and the C2-failure
  vacancy stated. Row 9a requires C2 PASSING plus row 8's harvest. The three-shared-counters risk
  (alembic 0035 rename hazard) is stated with the re-grep instruction.
- **Repo spot-checks today**: `alembic/versions/` ends at `0034_svi_composition_buy_pct.py` and no
  0035 exists, so `down_revision = "0034"` holds; `tests/monitoring/` does not exist (step 4's
  claim holds); `tests/heatmap/` exists.

## AXIS (d): findings. 4 verified, all MINOR. Refutations attempted on each.

**F1 (minor). The C1 gate's verdict has no home under the new rule, and NEXT's pointer sentence is
false for it.** NEXT :484-487: "THREE RUNS WERE DISPATCHED IN PARALLEL... THE VERDICTS AND THEIR
COUNTS ARE IN THE GATE FIELD, once each." False for the C1 close-out gate: its verdict (FIX-FIRST,
two test-adequacy majors) is stated only at NEXT :495; the GATE field has no C1 entry (read whole,
:739-931); and its report path `docs/book-persistence-c1-gate-1.md`, which exists and is committed
(`14e1d26`), appears nowhere in the plan (grep zero). Refutation tried: if GATE is scoped to
plan-gates only, :484-487 is wrong about the three runs; if it holds all returned gates, the entry
is missing. Either way one fresh sentence is wrong. Log field, self-correcting nine lines down:
minor.

**F2 (minor). The one-home rule is asserted in a strong form the document itself falsifies; the
weak form (:15-16, rule-or-history-plus-pointer) is what the document actually implements.** Four
fresh rev 12 sentences overclaim: GATE intro :739-741 ("THIS FIELD IS THE ONLY HOME... Nothing
outside this field states a verdict, its counts, its shape or its report path"), STATUS :444-445
("This field does not repeat them"), header :32 ("The revision header blocks carry a headline
only"), LAST UPDATED intro :933-935 ("they do not repeat what is below"). Falsified at a351dc3 by
the REVISION 12/10/9/8/7 header blocks (each carrying a full verdict + counts + report-path
package, e.g. :3-7, :110-113, :148-151), STATUS :385-386, NEXT :490 and :495. ":444-445 does not
repeat them" is falsified 59 lines up by the same field's own head. Refutation tried: a
home-vs-mention reading saves ":29 exactly one home" and ":528 no verdict has two", but not
"nothing outside this field STATES", "headline only" or "does not repeat", which are claims about
statements. Misdirects no implementer, all copies consistent, same class as C10-10: minor.

**F3 (minor). "Six of C10-1's nine stale sites were inside them" is false; the measured count is
ONE.** NEXT :525-529 justifies the structural deletion: the four per-gate narrations plus the gate
6 dispatch record were deleted, and "Six of C10-1's nine stale sites were inside them, which is
the argument for the deletion rather than a rewrite." Measured at ca4964b: the deleted structures
end at :585 and the dispatch spec begins at :586, so exactly one of the nine sites (:529-533) was
inside them. Sites :591-595, :652-654, :660-663, :673-677 sit inside the KEPT-and-rewritten
dispatch spec (rev 12's own C10-7 fix edits the :591 paragraph), and :1137-1143 in kept OPEN;
:3008, :3936, :4228-4234 are in binding sections. The sentence's own argument collapses: the spec
sites got exactly the rewrite the sentence says was not the chosen repair. Refutation tried: no
reading of "them" spanning only deleted text reaches six; even counting the two separately-deleted
dispatch records changes nothing, since all other sites are at or past :591. Wrong count in a
log-field justification of a change I verified independently safe (axis b); gate 10 §3 precedent
grades wrong counts in narrative uniformly minor.

**F4 (minor). A-D33's cell says "Gate 10 then ran none of the three axes as written", contradicting
the report it cites.** :3149. Gate 10's report says "Two of the cell's three axes are not what the
releasing gate ran" and gate 10 did run the third (the sweep/composition axis, its axis (b), plus a
composition re-measure). Fresh wrong count inside A-D33's history clause; the operative pointer in
the same cell is correct and is C10-2's fix. Same adjudication as the quota clause (explanatory,
not prescriptive): minor. Worst case is wasted re-verification, not wrong release.

**Refuted or verified-true (6):** ":28 about 160 lines" (~122 for the narrations plus gate 6
record; ~161 only when the two separately-deleted dispatch records are included; ambiguous, not
false; observation only). OPEN :1275 "authorisation the operator has not given" (perishable prose
but carries no verdict- or date-falsifiable fact; no rule violated). A0 step 2's row-7h gloss in
NEXT (consistent with A3 step 5's "red for the right reason" verify; not a contradiction). The
dispatch-spec probe's "21 rows" claim (verified true: 21 digit rows plus the struck row). The
schedule/mutex composition (verified byte-identical, not drifted). The DONE/NEXT sha and red-first
ordering claims (all verified true in history).

## CULL

Fable leg: **10 raw candidates -> 4 verified findings (F1-F4, all minor) -> 6 refuted or
verified-true.** Zero blockers, zero majors.

## WHAT I VERIFIED (commands)

`git show` blob dumps of a351dc3, ca4964b, 812e3f2 read numbered; `git diff ca4964b..a351dc3` read
whole (945 lines); multiline `rg -U` sweeps for the seven retired strings plus per-finding residue
greps; `git cat-file`/`git log` resolution of every sha cited in DONE/NEXT; parent-order checks for
the three red-first claims; row counts (`^| [0-9]`, A-D rows) at both pins; byte-identity of the
tail 250 lines; repo spot-checks (`alembic/versions/` listing, `tests/` listing,
`docs/book-persistence-c1-gate-1.md` existence, `docs/work-inventory.md:296`,
`tasks/lessons.md` liveness lesson, `tasks/book-persistence-a0-step2-2026-08-16.md`). Not checked:
nothing material; the other leg's output was never opened.

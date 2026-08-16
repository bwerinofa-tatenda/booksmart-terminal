# Gate 10 on tasks/book-persistence-plan.md rev 11 - FABLE leg (blind)

```
STATUS: complete
LAST UPDATED: full leg written; verdict FIX-FIRST; 25 raw -> 6 confirmed (2 major, 4 minor) -> 17 refuted -> 2 declassified
LEGS: <fable: this file, blind review COMPLETE> <other leg: running in parallel elsewhere, not visible to me, not consulted>
CONFIRMED: F1 (major), F2 (major), F3, F4, F5, F6 (minors)
OUTSTANDING: nothing; consolidation is the caller's third agent, not this leg
```

## FRAME

- **Pinned sha:** `ca4964b` (`git rev-parse --short HEAD` as my first action). Every working-file line
  number below cites `ca4964b:tasks/book-persistence-plan.md`. HEAD moved during the review (the
  parallel implementation workflow committed a3944f8, 4afddfc, 3544740, bcf88f5, 005b81e); I verified
  `git diff ca4964b HEAD -- tasks/book-persistence-plan.md` is **empty** at each check, so the FROZEN
  promise held for the subject file and the pin is sound. A0's baseline went to its own new file
  (`tasks/book-persistence-a0-step2-2026-08-16.md`), not into the plan.
- **Subject:** rev 11 of the plan, 4,501 lines. **Delta under review:** `ce829c6..ca4964b` for this
  file = commits 04dd84a (rev 10), 812e3f2 (rev 11), ca4964b (dispatch log): 526 changed lines,
  +431/-95, read in full from the diff and re-read in place in the working file.
- **Blob anchor map used throughout** (all four gates' citation defects were anchor defects, so I
  resolved every anchor per blob, never against the working copy unless the claim is about the
  working copy): rev 8 = `149a364`, rev 9 = `ce829c6`, rev 10 = `04dd84a`, rev 11 = `812e3f2`,
  dispatch = `ca4964b`. Working file at `ca4964b` is byte-identical to `812e3f2`'s plan except the
  STATUS/NEXT head edits made by `ca4964b` itself.
- **Shape:** I am ONE leg of the two-model council (Fable 5, max effort, blind by construction; the
  Opus leg runs in parallel and I have not seen one line of it). Verdict semantics per A-D33 as
  amended by D252: a pass = **no blocker and no major**; minors are cleared in the following revision
  and do not re-gate. My verdict feeds the consolidator; a pass would release Part A steps A3-A7
  (A3 step 8 = migration 0035 against the live Timescale volume; irreversible-operation gate).
- **Scope as dispatched:** (a) the rev 10 + rev 11 delta, every line, with the A4 step 2 bound-test
  half already discharged by D253 (not re-run; its record checked for faithfulness); (b) the sweep
  axis re-run with a genuinely multiline tool; (c) applied-or-annotated for each of gate 8's seven
  findings, per site; (d) A-D33 as amended: decidable, bar not lowered, no falsifiable
  instrument/gate-number predictions left in binding cells. Composition in scope only as a
  falsification target.

## CULL

**25 raw findings entertained -> 6 confirmed (2 major, 4 minor) -> 17 refuted -> 2 declassified to
observations.** The refuted list is itemised at the bottom, because on this plan the refutations are
half the work: four consecutive gates were themselves defeated by unverified claims.

## FINDINGS

### F1 [major] tasks/book-persistence-plan.md:529-534, :594-596, :652, :675-676, :1137-1143 (and :3936): the D-H discharge was applied at STATUS only; five live sites still assert "no gate can run", and the spec's own instrument field is falsified by the gate now running

- **Problem.** Commit `ca4964b` (the dispatch commit, the last edit before the freeze) records at
  :323-333 that D-H is ANSWERED and gate 10 is RUNNING as a two-model council (opus + fable legs in
  parallel), and says of the paragraph it replaces "neither is true now". But the discharge was
  edited into the STATUS head only. Still standing, present tense, at `ca4964b`:
  - :529-534 (NEXT): "NO GATE CAN RUN AT ALL RIGHT NOW ... a re-dispatch fails identically";
  - :594-596 (the reusable dispatch spec): "Re-running this spec fails identically, so do not";
  - :652 (spec AGENT field): "IT STANDS FOR THE NEXT GATE TOO: A SINGLE STRONG LEG" - the next gate
    is gate 10, and it is running as a TWO-leg council, so this binding-adjacent prediction about
    the very gate reading it is false while it runs;
  - :675-676 (spec): the instrument "currently resolves to NO runnable instrument at all";
  - :1137-1143 (OPEN): "ONE OPERATOR ITEM ... No gate can be run", presenting the operator a live
    choice menu that includes "releasing A3 to A7 on the evidence in hand" - an option whose premise
    (no gate possible) is dead, sitting in the field the operator reads to decide;
  - :3936 (A4 step 2 annotation): "the Docker daemon is down", falsified the same morning (the same
    NEXT block dispatches schedule row 3 "now that the daemon answers").
- **Why it's wrong.** This is the G6-2 annotate-don't-apply shape, sixth recurrence, committed in the
  newest commit: the correction exists (STATUS), and the sentences it corrects were left standing in
  live fields. The OPEN-field instance is the exact site class of gate 8's G8-5 (a stale claim in
  OPEN with correct, fresher sibling fields), which graded **major** there; the same grade applies
  for the same reason, and two of the sites (:652, :1137-1143) are load-bearing for how the next
  reader runs or adjudicates this very gate. `ca4964b` edited NEXT's head in the same commit, so the
  freeze did not prevent these edits; they were simply not made.
- **Suggested fix.** One pass over the five sites (+ :3936): mark each with the 2026-08-16 discharge
  at the claim (per rev 10's own "fix at the claim" rule), converting present-tense state to dated
  history; re-cut OPEN's operator item to the live decision (councils run again; the release-on-
  evidence-in-hand option is moot).

### F2 [major] tasks/book-persistence-plan.md:3008: A-D33's binding cell still prescribes the gate-5-era scope for the releasing gate ("Its scope is unchanged: (a) every section rev 5 and rev 6 changed, (b) the composition axis, and (c) whether the sweep itself is complete"), which the operative dispatch contradicts

- **Problem.** Rev 10 amended A-D33 (instrument + verdict definition, per G8-6/D252) and in the very
  same sentence re-asserted, fresh, the scope list written for gate 5. The gate actually dispatched
  to satisfy A-D33 (this one) runs a different scope: the rev 10 + rev 11 delta rather than "every
  section rev 5 and rev 6 changed", composition demoted from an axis to a falsification target, plus
  a new applied-or-annotated axis. The narrowing and its defence ("gate 7 ran the full three-axis
  scope and the two axes ... came back CLEAN") live only in the NEXT-field spec (:619-643), a log
  field, while the stale prescription sits in the binding cell that defines the release.
- **Why it's wrong.** This is G8-6's own logic, one clause over: a formal mismatch between the
  release rule and the gate that would discharge it "stops being moot on the first gate that would
  otherwise pass", and gate 10 is that gate. A pass here would be contestable on its face: the cell
  releasing A3-A7 (migration against the live volume) prescribes a scope the releasing gate did not
  run. The dispatch spec itself treats the cell's scope as the reference it narrows from, which
  confirms the cell reads as the prescription. This is also squarely my axis (d)'s genus: a frozen
  scope list in a binding cell is a falsifiable prediction about the releasing gate's dispatch, and
  the actual dispatch falsifies it. Gate 8 reviewed this sentence and demanded the instrument and
  verdict fixes, both applied; it did not adjudicate the scope clause, so no prior gate has blessed
  it.
- **Suggested fix.** One sentence in the A-D33 cell: replace the frozen list with a pointer ("its
  scope is the dispatch spec in NEXT current at dispatch time: the delta since the last completed
  gate, the sweep axis re-run, applied-or-annotated per site, with composition as a standing
  falsification target"), or restate the list to match what gates 8-10 actually run. Pointer form
  preferred; it is the plan's own doctrine for exactly this defect class.

### F3 [minor] tasks/book-persistence-plan.md:507: the gate 9 record quotes its STATUS block saying D252 is verified "exactly as the plan states it"; the quoted phrase exists nowhere in the partial

- **Problem.** :507 attributes the quoted words "exactly as the plan states it" to the gate 9
  partial's STATUS block. The partial (`docs/book-persistence-plan-gate-9-review.md`, 69 lines, read
  whole) says "D252 verified at work-inventory.md:295" and contains no such phrase; a repo-wide grep
  finds the phrase only in the plan itself.
- **Why it's wrong.** A quotation mark around words the source does not contain is a fabricated
  attribution, the same defect class as gate 7's F1 (quote marks around a paraphrase). The substance
  (gate 9 did verify D252 against the inventory row) is true; the quoting is not.
- **Suggested fix.** Drop the quotation marks and paraphrase: "its STATUS block records D252 verified
  at work-inventory.md:295, consistent with the plan's statement of it."

### F4 [minor] tasks/book-persistence-plan.md:699-700 vs :632-633: "returned positive THREE TIMES, on three different mechanisms" contradicts "FOUR consecutive gates ... four distinct mechanisms" in the same spec

- **Problem.** Carry item 2 (:699-700) says the sweep axis "returned positive THREE TIMES, on three
  different mechanisms". The same spec's scope item (b) (:632-633) says the sweep-completeness claim
  fell to "FOUR consecutive gates on four distinct mechanisms" (alias, status-not-mechanism,
  line-straddle, verb-outside-pattern-list). Four is correct: gates 5, 6, 7, 8 each found a distinct
  sweep-escape mechanism (my own re-derivation from the four gate reports agrees).
- **Why it's wrong.** An internal count contradiction inside the very spec whose axis (b) exists
  because counts kept being wrong. Same class as G8-2 ("third major" for fourth).
- **Suggested fix.** :699-700 -> "FOUR TIMES, on four different mechanisms", or the pointer form
  ("as many times as there have been full gates; see scope item (b)").

### F5 [minor] tasks/book-persistence-plan.md:604, :678: the reusable un-numbered dispatch spec still names the gate 9 report path, whose file now exists, so the spec's absent-file liveness probe is permanently spent and a literal re-run would overwrite the preserved partial

- **Problem.** The spec is explicitly designed to be un-numbered and reusable for "the next gate".
  Its REPORT PATH (:604) and its "one command that reveals whether it got far enough" ls probe
  (:678) both still name `docs/book-persistence-plan-gate-9-review.md`. That file exists (the
  preserved partial, committed 7094089): the ls probe now answers "alive/left something" forever
  regardless of any future gate's fate, and a literal resumer pointed at that path would overwrite
  the partial the plan elsewhere insists is preserved evidence.
- **Why it's wrong.** The spec's own design premise (un-numbered, reusable, probe-tells-you-if-it-
  died) is defeated by its two hard-coded gate-9 artifacts. Gate 10's actual dispatch (per :423-461)
  correctly used fresh `-gate-10-{opus,fable}-leg.md` paths, so the defect is in the reusable spec's
  text, not in the dispatch that worked around it.
- **Suggested fix.** Parameterise both fields ("docs/book-persistence-plan-gate-<n>-review.md for
  the next unused <n>; the ls probe targets that same path"), which restores the probe's meaning.

### F6 [minor] tasks/book-persistence-plan.md:482: the G8-7 clearance record says the annotated sentence "survived into rev 11 as `:3370`. Measured on both blobs, not inferred"; `:3370` matches neither blob

- **Problem.** The NEXT-field gate 8 record states the G8-7 second-site sentence stood at
  `:3140@ce829c6` (true; verified) and "survived into rev 11 as `:3370`. Measured on both blobs, not
  inferred". Measured on the blobs: the sentence sits at `:3270@04dd84a` (rev 10), `:3393@812e3f2`
  (rev 11), and :3433 in the working file at `ca4964b`. `:3370` holds unrelated text in both rev 10
  (a gate 7 minor's `:219` discussion) and rev 11 (POC D10's render rule). `:3370` is the right
  neighbourhood for neither and exactly matches nothing.
- **Why it's wrong.** This is G9-1's anchor-decay loop reproduced inside the sentence that records
  the loop, under an explicit "measured, not inferred" claim that the measurement refutes. It is the
  fifth consecutive revision to mint a wrong anchor while correcting one.
- **Suggested fix.** ":3393@812e3f2" (blob-qualified, per the plan's own convention), and drop or
  soften the "measured on both blobs" boast unless it is re-measured at edit time.

## VERDICT

**FIX-FIRST. Not a pass under A-D33 as amended by D252 (a pass = no blocker and no major; this leg
confirms 0 blockers, 2 majors, 4 minors). A3 to A7 are NOT RELEASED and stay CONTESTED.**

This is one blind leg of the two-model council; the consolidator adjudicates against the Opus leg.
Both majors are sentence-level repairs (a dated-discharge pass over five sites, and one scope
sentence in A-D33's cell converted to pointer form); neither touches a schedule row, a dependency, a
mutex, or the deliverable content. Nothing in this verdict contests the redesigned A4 step 2 bound
test, which is correct, measured, and faithfully recorded.

## WHAT I VERIFIED (per axis)

**Axis (a), the delta, every line.** All countable, citable, or attributable claims in the +431/-95
delta were measured, not read:

- **A4 step 2 / D253 faithfulness (the discharged half, not re-run):** plan text at :3902-3986
  matches D253's inventory row verbatim on the load-bearing facts: un-mutated **5.02 s PASSED**,
  mutated **15.00 s FAILED on the elapsed-time assertion**, real constants, both arms, do-not-patch-
  the-5.0 warning. I independently verified the asyncio mechanism the redesign rests on (CPython:
  `Task.cancel()` delegates to `_fut_waiter.cancel()`, so the outer `wait_for` cancel cascades into
  the awaited task; a swallow-site makes the outer `wait_for` RETURN rather than raise on both 3.12
  timeout-based and 3.11 legacy `return fut.result()` paths, which is G9-3's point, correctly
  fixed at :3936-3952; catch-once-then-park is the only double where the honest arm passes and the
  mutant fails; elapsed-time assertion is the only sound pin given no pytest-timeout in the suite,
  which I confirmed against pyproject.toml). The done-callback test's dropped structural half is
  recorded, not hidden.
- **Anchor corrections in the delta:** ":3007@149a364" correct (rev 8 :3007 carries "deliberately
  nowhere else"; :3022 is A3 step 1's mutation line); rev 9 anchor list :82/:22/:637/:652 all
  correct; `scripts/test_migrations_timescale.ps1` :24 (image `timescale/timescaledb:2.26.1-pg16`)
  and :56 (`docker exec ... psql -U postgres`) both correct; "G6-7 is the FOURTH major" correct
  against the gate 6 report (majors at :173, :205, :228, :248); gate 8 cull restated faithfully
  (the 15-vs-14 arithmetic gap is the gate 8 report's own, absorbed by its bundled refutations, not
  a plan defect); `ac7017a` in the DID-IT-LAND probe exists and is an ancestor (correct workaround
  for the sha-pin recursion); all three gate-10 `!docs/` lines present in `.gitignore` at
  `ca4964b:167-169`.
- **Composition (falsification target):** the schedule table (:4463-4483) is unchanged in the delta;
  released rows 1/2/3/3p/4/5/6a/6b intact with correct Blocked-by cells (row 6b = A2 blocked by
  "steps 3p, 4"); contested rows 7/9/11/12 all carry the pointer form "the releasing gate (A-D33)";
  the 7/7w mutex untouched. The two workflows dispatched at :423-461 respect every Blocked-by cell
  (row 1 = C0+A0, row 3 = C1, row 3p = A1, row 4 = C3 steps 8-9). Nothing moved.

**Axis (b), the sweep, re-run independently with a multiline tool.** Grep `multiline: true`
(= `rg -U --multiline-dotall`) with dotall-gap patterns (`[^.]{0,90}`) after establishing that a
blockquote `> ` prefix defeats even multiline `\s+` patterns (the rev 8 :3003-3004 straddle is
invisible to `gate 5\s+passes`). Swept: release-verbs x gate-numbers both directions, "wait on",
"after/until/once gate N", the alias classes ("council gate", "suppress", "6206"), and the four
known escape mechanisms. Every hit classifies as quoted history, prohibition, negation, narrative,
or pointer form. **Zero live instances. The sweep axis is CLEAN, and both of the plan's sweep
claims are true.**

**Axis (c), applied-or-annotated for all seven gate 8 findings, per site.** All seven APPLIED:
G8-1 both sites (the redesigned bound test :3905-3952 implements gate 8's recommended shape exactly
and was RUN per D253; A-D32's cell :3007 says "bounded against a cancellable task"); G8-2 ("fourth
major"); G8-3 both sites (":3007@149a364"); G8-4 (":2586" gone, zero hits); G8-5 (OPEN's release
condition in pointer form; the old text survives only as dated quoted history); G8-6 both sites
(A-D33 cell + effort routing, instrument amended conditionally, verdict defined, D252 cited); G8-7
both sites (:51 and the A3 banner :3433, both carrying gate 8's corrected form "committed inside an
annotation about a gate blocker"; exactly two occurrences, no third site). Rev 11's claim to have
cleared the seventh finding is TRUE; F6 above is a defect in the record of that fix, not in the fix.

**Axis (d), A-D33 as amended.** Decidable: pass defined (no blocker and no major), instrument
conditional-but-determinate, and the completed-gate requirement is recorded (D253's row plus three
plan statements), so a partial cannot discharge it. Bar not lowered: the plan's claim that gates
5-8 all fail the new definition is TRUE, verified against the gate reports (gate 5: 2 blockers /
9 majors / 8 minors per gate 7's :309; gate 6: 3/4/5 per its :20; gate 7: 1/0/6 per its :23;
gate 8: 0/3/4). No gate NUMBER survives in a binding cell (full sweep, above); the two instrument
mentions in binding cells are D252's conditional rule, which a verdict cannot falsify. The two
falsifiable predictions that DO survive in or beside binding text are exactly F2 (frozen scope list
in A-D33's cell) and F1's :652 (single-leg prediction in the spec's AGENT field), both confirmed
against the gate actually running.

**Could not check:** nothing material to the verdict. The Opus leg (by design). The gate 9 partial's
internal claims beyond what it wrote to disk (its process died; only its artifact speaks).

## REFUTED (17) - each entertained as a finding, then killed against the evidence

1. `ac7017a` fabricated/unusable: it exists ("tooling(council): swap the second leg to fable") and
   is an ancestor; the probe is a correct workaround for the sha-pin recursion.
2. `.gitignore` missing the gate-10 leg paths: all three `!docs/` lines present at `ca4964b:167-169`.
3. Rev 11 self-dated 2026-08-15 vs commits authored 08-16: session spanning midnight; event-dating
   vs commit-dating, unfalsifiable and immaterial.
4. Plan's restatement of gate 8's cull internally inconsistent: the plan quotes the report's own
   numbers faithfully; the 15-vs-14 gap is the report's own bookkeeping, absorbed by its bundled
   refuted items.
5. A-D33 pass-rule undecidable for partial gates: D253's row and three plan statements record the
   completed-gate reading; "the next gate that passes" requires a returned verdict.
6. "A shutdown that can hang forever passes both arms above" as a surviving overstatement: in
   context it is a true claim about B6's arms in the absence of this test; gate 8's requested fixes
   were applied at both its named sites.
7. G8-1's asyncio mechanism claims wrong: my independent CPython analysis agrees with every claim
   (see axis (a)).
8. Schedule rows misnamed in the NEXT workflows: all row/step pairings correct, sequencing respects
   every Blocked-by cell.
9. `test_migrations_timescale.ps1` anchors wrong: :24 and :56 verified correct.
10. Gate-number-in-binding-cell survivors: none (full multiline sweep).
11. "6206" live anchor survivors: all 11 hits are quotes, prohibitions, or history.
12. "G6-7 is the fourth major" wrong: fourth confirmed against the gate 6 report.
13. ":3007@149a364" correction itself wrong: verified against the rev 8 blob.
14. Rev 9 anchor list (:82/:22/:637/:652) wrong: all four verified against the rev 9 blob.
15. "Gates 5, 6, 7 and 8 all fail the new definition" false: all four verified failing against the
    gate reports.
16. Composition moved by rev 10/11: no schedule hunk in the delta; pointers and mutex intact.
17. A third G8-7 site: "committed inside" occurs exactly twice, both in corrected form.

**Declassified to observations (2), not defects:** a stray unpaired `**` after "three majors.**" in
A-D33's cell (cosmetic markdown residue, no semantic effect); D253's inventory row forward-claims
that rev 11's GATE block still names the sweep and applied-or-annotated axes as unrun, while rev 11
ran both (that row lives in `docs/work-inventory.md`, outside this gate's subject; noted for the
consolidator, not graded).

## DISAGREEMENTS

Structurally none to report: this is a blind leg; adjudication against the Opus leg is the
consolidator's step, not mine.

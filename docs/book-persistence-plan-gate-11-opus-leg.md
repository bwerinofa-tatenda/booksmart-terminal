# Gate 11, Opus leg: `tasks/book-persistence-plan.md` revision 12

```
STATUS: complete
LAST UPDATED: all four axes run. Axis (a) 10/10 cleared per site. Axis (b) clean.
              Axis (c) SOUND, stated plainly below. Axis (d) produced one major
              and one minor after refutation. Verdict written. This is the final
              edit of the run.
LEGS: opus (this file): blind review COMPLETE. Written without reading any other
              leg's output at any point.
      second leg: dispatched in parallel by the caller. NOT read by this leg.
              Consolidation is the caller's third call, not this file's job.
SHAPE: this file is ONE LEG of a two-model council, not a council verdict.
SUBJECT: tasks/book-persistence-plan.md at a351dc3, blob 0b8b6399, 4,648 lines.
HEAD AT START: 0f5209c. Working copy BYTE-IDENTICAL to a351dc3 for both
              tasks/book-persistence-plan.md and docs/work-inventory.md, so the
              in-place `Read` citations below resolve at a351dc3.
CONFIRMED: G11-1 [MAJOR]  the "one authoritative site per fact" rule, asserted
                          four times including in binding cell A-D33, is
                          falsified by the document at four sites.
           G11-2 [MINOR]  two live present-perfect "instrument that has not
                          existed since gate 7" claims.
           axis (a) - C10-1 all NINE sites cleared; C10-2 .. C10-10 all cleared.
           axis (b) - schedule table byte-identical, 7 A-D rows intact, all 7
                          contested Blocked-by cells intact, every pointer
                          resolves.
           axis (c) - A3 to A7 implementable as written; 0035 ordered correctly.
OUTSTANDING: nothing. 14 raw candidates -> 2 verified -> 12 refuted.
VERDICT: FIX-FIRST. 0 blockers, 1 major, 1 minor. A3 to A7 NOT released.
```

## Verdict

**FIX-FIRST. 0 blockers, 1 major, 1 minor. A3 to A7 are NOT released by this leg.**

Under A-D33 as amended (D252), a pass is no blocker and no major. One major stands, so this leg
does not release the phase whose step 8 runs migration 0035 against the live Timescale volume.

**The one sentence the operator is waiting for, and it is the good news: the design is sound.**
A3 to A7 are implementable exactly as written. Every step carries a verify, every dependency and
every mutex is named, the red tests are stated with their mutations, and migration 0035 is ordered
correctly behind the harness assertion that pins it. **Neither finding below contests the design.**
Both are bookkeeping, both live in the STATUS block and its binding pointer, and both are fixed by
deleting sentences rather than by writing new ones.

---

## Frame, measured

**Blob map** (`git rev-parse <sha>:tasks/book-persistence-plan.md`, `wc -l`):

| sha | rev | blob | lines |
|---|---|---|---|
| `149a364` | rev 8 | `9cab7fa1` | 3994 |
| `ce829c6` | rev 9 | `614b8d4b` | 4165 |
| `04dd84a` | rev 10 | `9451d8a9` | 4328 |
| `812e3f2` | rev 11 | `7410267f` | 4461 |
| `ca4964b` | rev 11 + dispatch | `9e235c3c` | 4501 |
| `c219afa` | gate 10's HEAD | `9e235c3c` | 4501 |
| `509189d` | rev 12's parent | `bf23eb70` | 4546 |
| `a351dc3` | **rev 12** | `0b8b6399` | **4648** |

⚠️ **Gate 10's anchors are against `ca4964b`, and `28e1fc7` added 45 lines to the plan between
`ca4964b` and `509189d`.** Every per-site check below is done against the **text**, never against a
carried line number.

**Delta:** `509189d..a351dc3` = 455 insertions, 353 deletions, 31 hunks. Only 3 hunks below line
3000: A-D33 (`+3145`), A4 step 2's annotation (`+4072`), the effort-routing bullet (`+4374`).

---

## Axis (b): the structural change deleted narration, not design. VERIFIED CLEAN.

- **Schedule table BYTE-IDENTICAL.** rev 11 `:4461-4486` vs rev 12 `:4608-4633`, 26 lines each,
  compared element-wise in Python: `IDENTICAL`. Header `:4608`, rows `:4610-4630`.
- **`A-Dnn` rows: 7 at `812e3f2`, 7 at `ca4964b`, 7 at `a351dc3`.** None lost.
- **All seven contested rows keep the pointer.** `the releasing gate (A-D33)` in the binding
  `Blocked by` cells of rows 7, 7w, 7h, 9, 10, 11, 12 at `:4618`, `:4619`, `:4620`, `:4624`,
  `:4628`, `:4629`, `:4630`.
- **Every pointer the collapse introduced resolves.** Checked individually: `:487` and `:486` ->
  GATE (`:739`); `:530-535`'s five "it survives where it belongs" claims -> the AGENT field
  (`:645-654`), `tasks/lessons.md`, the REVISION 10 header block (`:78-86`), A4 step 2, A-D33,
  DECIDED rev 8 (`:1201`), A-D32's cell (`:3148`), carry-item 4 (`:713`), the spec's READING field
  (`:576`). `:1350-1352` -> STATUS's OPEN. `:686` "Every other mention of this axis points here"
  -> carry-item 2 (`:680`). **No pointer resolves to nothing.**
- **All 20 cited shas exist.**
- **Only one hunk touches a binding cell, A-D33's**, and it removes a stale clause and a frozen
  list. The instrument rule, the verdict definition (D252) and the release condition are
  word-for-word what rev 10 ruled.

The one thing the collapse deleted that was not narration is the C1 gate's record. That is
**G11-1's second limb**, below, and it is a bookkeeping loss rather than a design loss, because the
content survives in `docs/implementation-order-2026-08-15.md:23`.

---

## Axis (a): gate 10's ten findings, checked PER SITE. TEN OF TEN CLEARED.

Counts given as `rev11 (ca4964b) -> rev12 (a351dc3)`, from multiline and string sweeps over the
blobs.

**C10-1 [MAJOR], nine sites. ALL NINE CLEARED.**

| # | Retired text | Where it stood at rev 11 | rev 12 |
|---|---|---|---|
| 1 | "NO GATE CAN RUN AT ALL RIGHT NOW" | NEXT | deleted with its narration; survives only as a quotation at `:950` in LAST UPDATED |
| 2 | "Re-running this spec fails identically, so do not" | dispatch spec | replaced by the live next action at `:543-549`; the retired sentence is quoted, past tense, with its falsification |
| 3 | "A SINGLE STRONG LEG ... **Not a council**" | AGENT field | replaced at `:632-644` by the conditional rule plus "RESOLVE THE CONDITION AT DISPATCH TIME, FROM THE STATUS BLOCK" |
| 4 | "quota-exhausted until 2026-08-19" | NEXT | gone; `2026-08-19` now occurs twice, both quotational (`:706`, A-D33 `:3149`) |
| 5 | "NO runnable instrument at all" | NEXT | `runnable instrument` = **0 hits** at rev 12 |
| 6 | "No gate can be run" | OPEN | OPEN rewritten (`:1273-1303`) and carries no fact a verdict can falsify; string survives once, quoted at `:950` |
| 7 | A-D33's quota clause | binding cell | deleted; the cell now says "RESOLVE IT AT DISPATCH TIME FROM THE STATUS BLOCK, NEVER FROM THIS CELL" and quotes the retired clause |
| 8 | "and the Docker daemon is down" | A4 step 2 | struck at `:4078-4080`, corrected against `docker info` = server 29.6.1 |
| 9 | "which is the state this machine has been in since gate 7" | effort routing | retired at `:4378-4381` |

**C10-2 [MAJOR] CLEARED.** A-D33 at `:3149` now reads *"**THE SCOPE IS THE DISPATCH SPEC IN THE
STATUS BLOCK'S NEXT FIELD, AS IT STANDS AT THE MOMENT OF DISPATCH**"*. `Its scope is unchanged` = 0
hits. The frozen (a)/(b)/(c) list is gone from the cell. Exactly the pointer form gate 10 prescribed.

**C10-3 [MINOR] CLEARED.** `Measured\s+on\s+both\s+blobs` (multiline): rev 11 = 1 (at `:482`,
straddling a line break), rev 12 = **0**. The `:3370` anchor survives only inside `:960`, the LAST
UPDATED record of the fix, quoting it.

**C10-4 [MINOR] CLEARED, by deleting the tally rather than correcting it.** `three different
mechanisms` 1 -> 0; `fourth consecutive gate` 1 -> 0; `FOUR consecutive` 1 -> 0. `THREE TIMES`
survives once, at `:684`, quoted inside the record of the fix. `:682-686` says the mechanisms are
enumerated in exactly one place (carry-item 2) and every other mention points there; five mechanisms
listed, gate 10's added as the fifth (`:703-709`). This is a **better** fix than the one gate 10
suggested, because a list counts itself and a tally does not.

**C10-5 [MINOR] CLEARED.** `exactly as the plan states it` 1 -> **0**. `:777-782` now paraphrases
and names the reason.

**C10-6 [MINOR] CLEARED, both sites.** REPORT PATH at `:570-572` is
`docs/book-persistence-plan-gate-<N>-review.md` with `<N>` the next unused number; the
leave-anything-behind probe at `:655-658` is `ls -la docs/book-persistence-plan-gate-<N>-*.md` with
the substitution instruction and its reason. `gate-9-review` 3 -> 1, the survivor being the gate 9
GATE entry naming where the partial is committed, which is correct.

**C10-7 [MINOR] CLEARED, both files.** `:557-565` now reads "SCOPE ITEMS (a), (b) AND (c) ARE ALL
DISCHARGED FOR THE GATE-9 SCOPE ... What is genuinely unrun from that scope is the rest of (d), the
gate 7 and gate 6 report cross-checks, and the composition falsification check", matching
`:525-528@ca4964b`'s honest-remainder list exactly. `docs/work-inventory.md:296` carries the
matching amendment, ending "⏹ **D-H discharged 2026-08-16**".

**C10-8 [MINOR] CLEARED.** `:999-1001` now reads "which is quotational, on the same
narrative-instance reasoning A-D33 applies to gate numbers", verbatim the fix gate 10 suggested.

**C10-9 [MINOR] CLEARED and independently re-measured.** `:587-598` carries three gates of
cumulative ground with their measurements and ends **"No revision from rev 9 to rev 12 has changed a
schedule row, a dependency or a mutex."** I verified the rev 11 -> rev 12 half myself: the table is
byte-identical.

**C10-10 [MINOR] CLEARED, both halves.** `:71-73` now reads "**Rev 10 applies six of the seven and
claimed all seven; rev 11 applies the seventh**, G8-7, at the second of the two sites it cited." A
REVISION 11 block exists at `:64-67` and a REVISION 12 block at `:3-60`.

**PLUS two in-class sites gate 10 did not cite, fixed and annotated as such at `:972-977`.** That is
the honest-annotation behaviour this axis rewards, and it is the opposite of this project's recorded
"annotate, do not apply" defect.

**Axis (a) result: ten of ten cleared, per site, with no finding claimed cleared that is not.**

---

## Axis (c): IS THE PLAN RELEASABLE ON ITS OWN TERMS? The design is SOUND.

This is the axis that decides the verdict, and on the design it decides in the plan's favour.

**Migration 0035 is ordered correctly against the assertion that pins it.** Schedule row **7m**
(`A3 step 8, migration 0035`) carries `Blocked by: step 7h`. Row **7h** is **A3 step 5**, `:3621`,
*"**Red: the harness.** `scripts/test_migrations_timescale.ps1`, committed alone"*, which is what
adds `Assert-0035Applied`. So the assertion is written and committed **red**, alone, at step 5, and
migration 0035 at step 8 is what turns it green, with step 9 greening the harness end to end. That
is red-before-green in the schedule and not only in the prose, which is the strongest form available
here.

**Every A3 step carries a verify.** 9 steps, 9 `→ verify:` lines (`:3585`, `:3591`, `:3595`,
`:3612`, `:3621`, `:3693`, `:3709`, `:3746`, `:3793`). A4: 7 steps, 8 verify lines. A5: 3 steps, 3
verify lines.

**A6 and A7 carry 2 and 3 steps against 1 verify line each, and I tried to make that a finding and
could not.** Read in full at `:4285-4364`: each red step carries its complete assertion list, A6
step 1 carries an explicit **Mutation:** clause at `:4312-4313`, and the `→ verify:` command sits on
the step that actually greens it. Unchanged across rev 8, 10, 11 and 12, and gate 7 ran full scope
over it without raising it. **Refuted.**

**The mutex is stated and enforced.** `:4574` names it; the file collision set at `:4557-4577` gives
`{src/booksmart/main.py, src/booksmart/config.py}` as the shared surface; schedule row 7w carries
it as a binding cell. A3 steps 6 and 7 and C3's Python steps cannot be scheduled concurrently by the
table as written.

**Dependencies are named at every contested row.** All seven contested rows cite `the releasing gate
(A-D33)` rather than a gate number, which is the repair rev 8 made and which has held through four
revisions.

**Conclusion, stated plainly: A3 to A7 are implementable as written.** Nothing on this axis blocks
release. What blocks release is G11-1, which is bookkeeping in the STATUS block and in A-D33's
descriptive tail.

---

## Findings

### G11-1 [MAJOR] `tasks/book-persistence-plan.md:389-397`, `:444-445`, `:486-487`, `:3149` (binding): revision 12's headline rule is asserted four times, once in a binding cell, and the document falsifies it four times

**The rule, as rev 12 states it.** Four assertion sites, all new in rev 12:

- `:389-392` STATUS: *"🔧 ONE AUTHORITATIVE SITE PER FACT. NEW IN REV 12 AND IT IS THE ONLY
  STRUCTURAL RULE THIS BLOCK HAS. ... GATE carries every gate that has RETURNED, one entry each, and
  **is the only home for a verdict**"*
- `:444-445` STATUS: *"EVERY GATE THAT HAS RETURNED IS RECORDED ONCE, IN THE GATE FIELD BELOW, with
  its verdict, counts, shape, scope and report path. **This field does not repeat them (rev 12).**"*
- `:486-487` NEXT: *"THE VERDICTS AND THEIR COUNTS ARE IN THE GATE FIELD, **once each**; this field
  carries only what to do next (rev 12)."*
- `:3149` **A-D33, a BINDING cell**: *"... and **every returned gate's verdict against it is recorded
  once, in the STATUS block's GATE field.**"*

**What the document does.** Four falsifications, three of them inside the STATUS block itself:

1. `:385-386`, **the STATUS field**, 59 lines above its own "This field does not repeat them":
   *"Gate 10 RAN IN FULL, as a two-model council, and returned **FIX-FIRST: 0 blockers, 2 majors, 8
   minors**."* That is the verdict, the counts and the shape, in the field that says it does not
   carry them.
2. `:490`, **the NEXT field**, three lines below its own "once each": *"**Gate 10 returned FIX-FIRST
   on 2 majors and 8 minors**"*, and again at `:492-493` *"gate 10 returned two"*.
3. `:495`, **the NEXT field again**: *"THE NEXT ACTION ON C1: **its own gate returned FIX-FIRST on
   two test-adequacy majors**"*. This falsifies the rule in **both directions at once**: the field
   that must not carry a verdict carries a third one, and the GATE field declared its only home
   carries **no C1 entry at all**. Measured over the GATE field `:739-932`: zero C1 records.
4. Gate 10's verdict and counts also stand at `:3-4`, `:6` (REVISION 12 header) and `:1138` (LAST
   UPDATED). Five live sites for one verdict; the base blob had **one** occurrence of the string
   "0 blockers, 2 majors, 8 minors" and rev 12 has **three**, plus variants. Rev 12 **increased**
   the repetition of the exact fact whose single-siting it announces.

**The steelman, tested and survived.** Rev 12 scopes its outside-the-block rule at `:393-395` to
*present-tense* statements, and `:15-17` explicitly permits HISTORY. Grant that fully: it exempts
the REVISION 12 header and LAST UPDATED. It does **not** exempt items 1, 2 and 3, because those are
falsified by the block's own per-field sentences, which are unconditional and carry no history
exemption. The claim is false twice inside the STATUS block and once by omission from GATE.

**Why this is a major and not a minor.** The claim sits in a **binding cell**, it was **false on the
day it was written** rather than gone stale, and it is the revision's **headline deliverable**. This
is the exact class gate 10 graded C10-2 a major for: a fresh assertion in A-D33 that the document's
own behaviour contradicts. Passing it would certify as delivered a structural fix that is not
delivered, at the sixth consecutive gate to find this defect family.

**Why it is not a blocker.** It misdirects no implementer of A3 to A7. The release condition itself
(no blocker, no major) is correct and consistently stated at all five of its sites. Per the settled
discriminator, a wrong *binding instruction* is a blocker; this is a wrong *binding description*.

**The one behavioural consequence, and it is real.** `:495-496` instructs *"C1's tests are repaired
before C1 step 4 is considered at all"*, and rev 12 deleted the plan's only route to what needs
repairing. Measured over the whole rev 12 blob: `docs/book-persistence-c1-gate-1.md` = **0
occurrences**; `211/0/0` = **0**; `green at 215` = **0**; the two majors are described nowhere
beyond the words "two test-adequacy majors". All 20 `C1` mentions checked, and C1's own section at
`:2776` carries none of it. The content does survive at
`docs/implementation-order-2026-08-15.md:23`, so nothing is lost repo-wide, **but the plan's only
pointer to that file, `:481-482`, tells the reader it is "the dispatch record only"**, which sends
them away from the one place the findings now live.

**Suggested fix, and it is a SUBTRACTION, so it cannot feed the revision loop.** Delete the four
exclusivity clauses: the "is the only home for a verdict" clause at `:392`, "This field does not
repeat them (rev 12)" at `:445`, "once each" at `:486-487`, and the trailing "and every returned
gate's verdict against it is recorded once, in the STATUS block's GATE field" from A-D33 at `:3149`.
The restatements are useful and should stay; the claim that they do not exist is what is wrong. Then
add the one thing genuinely missing: a **GATE entry for the C1 gate** carrying its report path
`docs/book-persistence-c1-gate-1.md` and its two majors, which is the only addition needed and the
only one with a behavioural payoff.

### G11-2 [MINOR] `tasks/book-persistence-plan.md:87` and `:802-803`: two live present-perfect claims that an instrument "has not existed since gate 7"

`:87-88`, REVISION 10 header block: *"🛑 **A-D33 prescribed an instrument that has not existed since
gate 7, and rev 10 rules it as D252**"*. `:802-803`, GATE field, gate 8 entry: *"G8-6, A-D33
prescribed an instrument that has not existed since gate 7, now ruled as D252."*

Both are false today: gate 10 ran as a two-model council on 2026-08-16, which `:398-400` records.
Both were present at rev 11 and neither is on gate 10's nine-site C10-1 list, so this is a survivor
of the same sweep, on the same string shape rev 12 retired at `:4378-4381` in this very revision.

They also weakly falsify `:398`'s *"✅ INSTRUMENTS, AND THIS IS THE ONLY SITE IN THE DOCUMENT THAT
STATES THEM"*, which makes this G11-1's family rather than an independent defect.

**Minor, not major, and I argued the other way before settling.** Both sites are historical
narration of gate 8's finding, and both are immediately contextualised in the past tense at
`:88-91` (*"while Codex was dead and the Opus subagent path was on its weekly limit"*). `:802` sits
inside the GATE field's gate 8 record, which is a history field by construction. Nothing is
misdirected, because A-D33 at `:3149` instructs the reader to resolve instrument availability at
dispatch time from the STATUS block, and `:398-406` states it correctly and singly. Per the settled
discriminator, a stale fact in a log field is a minor.

**Suggested fix.** Change both to the past tense: *"prescribed an instrument that did not exist
between gate 7 and gate 10"*, or simply *"that did not exist when gate 8 ran"*.

---

## Refuted, with reasons. 14 raw -> 2 verified -> 12 refuted.

| # | Candidate | Why it did not survive |
|---|---|---|
| R1 | The C1 gate's record was **lost** by rev 12's deletion | Refuted as content loss. The report path, `0 blockers / 2 majors / 5 minors`, the red `3544740` / green `bcf88f5` shas, `211/0/0` and `green at 215` all survive at `docs/implementation-order-2026-08-15.md:23`, and `docs/book-persistence-c1-gate-1.md:16` confirms the plan's `:495` substance is accurate. Downgraded to G11-1's bookkeeping limb. |
| R2 | D253's *"No route remains ... operator item (D-H)"* is stale in `docs/work-inventory.md` | Refuted. It is dated context in a decision-log row, and rev 12 appended *"⏹ **D-H discharged 2026-08-16**"* to the end of that same cell at `:296`. |
| R3 | A-D33's *"the definition gates 5, 6, 7 and 8 **were all measured against**"* is a false provenance claim, since D252 postdates all four | Refuted. The reading "the definition against which gates 5 to 8 were measured" is defensible for a retrospective measurement, rev 10 performed exactly that measurement, and gate 10 verified the substance. Ambiguous phrasing is not a finding. |
| R4 | A6 step 1 and A7 step 1 carry no `→ verify:` where A3 / A4 / A5 red steps do | Refuted. See axis (c). Full assertion lists plus a mutation clause; verify command on the greening step; unchanged for five revisions; gate 7 ran full scope over it. |
| R5 | `.gitignore` carries no `!docs/...` line for the gate 11 report paths, against the dispatch spec's own instruction at `:573-575` | Refuted as a plan defect. It is a dispatch-process fact, not a defect in the document under review, and the gate 11 report paths are tracked regardless. |
| R6 | A-D33 carries an unpaired `**` | Refuted. Cosmetic, and declassified by gate 10. |
| R7 | `:485` *"THREE RUNS WERE DISPATCHED, NOT TWO"* is a miscount | Refuted. Three is correct: gate 10, the released-half implementation run, and row 3 as `wf_3da8a903-3ef`. |
| R8 | One or more of gate 10's ten findings is claimed cleared and is not | Refuted, exhaustively, per site. This was the axis most likely to produce a major given the project's recorded failure mode, and it came back clean at 10/10 across all nine C10-1 sites. |
| R9 | The rev 12 collapse deleted design, not narration | Refuted. Schedule table byte-identical, 7 `A-Dnn` rows, 7 contested `Blocked by` cells, all 20 cited shas resolve. |
| R10 | A pointer introduced by the collapse resolves to nothing | Refuted. Every pointer resolved individually; none dangles. |
| R11 | Migration 0035 is ordered ahead of the harness assertion that pins it | Refuted. Row 7m `Blocked by: step 7h`; 7h is A3 step 5, the red harness commit. |
| R12 | The mutex on `main.py` / `config.py` was lost in the collapse | Refuted. Stated at `:4574`, collision set at `:4557-4577`, enforced by schedule row 7w. |

---

## Open questions

None. Every candidate raised in this leg was either verified against the blob or refuted against it.

---

## What I verified, and how

- `git rev-parse --short HEAD` = `0f5209c` at start; subject pinned at **`a351dc3`**, blob
  `0b8b6399`, 4,648 lines. Working copy proved byte-identical to `a351dc3` for
  `tasks/book-persistence-plan.md` and `docs/work-inventory.md`, which is what licenses the in-place
  `Read` citations above.
- `git diff --stat 509189d..a351dc3` and full hunk-by-hunk read of all 31 hunks.
- Element-wise Python comparison of the rev 11 and rev 12 schedule tables: `IDENTICAL`.
- Multiline (`re.S`) and single-line string sweeps over both blobs for every retired string on gate
  10's list, counted `rev11 -> rev12`, written to scratch files in UTF-8 and read back with `Read`
  because the Windows console decodes as cp1252 and this document carries emoji and en dashes.
- `docs/book-persistence-plan-gate-10-review.md` read in full, 537 lines, as the source of the ten
  findings and of the severity precedent applied here.
- `docs/implementation-order-2026-08-15.md:23` and `docs/book-persistence-c1-gate-1.md:16` opened
  directly, which is what refuted R1.
- A3 (`:3566-3801`), A5 (`:4210-4284`), A6 and A7 (`:4285-4364`) read in full for axis (c);
  dependencies and collision set (`:4528-4598`); schedule (`:4608-4633`).
- Whole-blob enumeration of all 20 `C1` mentions and of the GATE field `:739-932`, which is what
  established G11-1's behavioural limb.

**What I could not check.** Nothing on the four axes. This leg reviewed a planning document, so
there is no build or test suite that bears on its correctness; the mechanical gates available here
are blob diffs and string sweeps, and both were run rather than reasoned about.

**Shape statement, required by A-D33.** This file is **one leg** of a two-model council, written
blind, without reading any other leg's output at any point. It is not a council verdict. The
consolidation is the caller's third call.

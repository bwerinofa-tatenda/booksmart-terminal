# Gate 10, OPUS leg (blind) - `tasks/book-persistence-plan.md` rev 11

```
STATUS: complete
LAST UPDATED: full leg written - FRAME, CULL, FINDINGS (9) and VERDICT all on disk
LEGS: opus (this file): blind review COMPLETE, written before any sight of the second leg.
      fable: dispatched in parallel by the caller; NOT read, NOT looked for, not consolidated here.
      Consolidation is a separate third call and is not this file's job.
CONFIRMED: G10-1 (blocker), G10-2, G10-3 (majors), G10-4 .. G10-9 (minors)
OUTSTANDING: nothing in this leg. Consolidation against the Fable leg is the caller's step.
```

---

## FRAME

**SHA pinned: `ca4964b`** (HEAD at dispatch, the first action of this review).

⚠️ **HEAD moved during the review, to `922885b`, and the plan blob did not.** Six commits landed
(`a3944f8`, `4afddfc`, `3544740`, `bcf88f5`, `005b81e`, `922885b`) and none of them touched the
subject. `git rev-parse ca4964b:tasks/book-persistence-plan.md` and
`git rev-parse 922885b:tasks/book-persistence-plan.md` both return **`9e235c3c3a8f88917babccd3ab4bcec7bea034c9`**,
and `git diff ca4964b..922885b -- tasks/book-persistence-plan.md` is empty. **Every line anchor in
this report therefore resolves identically at `ca4964b` and at HEAD**, and the working tree is clean
for that path (`git status --porcelain -- tasks/book-persistence-plan.md` returns nothing). The
"frozen" premise of the dispatch held.

- **Delta reviewed:** `git diff ce829c6..HEAD -- tasks/book-persistence-plan.md` = **431 insertions,
  95 deletions**, one file. Identical stat at `ca4964b` and `922885b`.
- **File size:** 4501 lines.
- **Model / effort:** Opus 5 (1M context), effort `max`.
- **Council shape:** TWO parallel legs composed by the caller (Opus + Fable, both `max`). This file
  is **leg 1 of 2**, written blind. The Fable leg's report exists on disk and was deliberately not
  opened. Under A-D33 as amended (D252) this is the *preferred* two-model shape, not the fallback
  single-leg shape, so the instrument objection G8-6 raised does not apply to gate 10.
- **What I read:** the whole subject at `ca4964b`; the full `ce829c6..HEAD` diff; the intermediate
  blobs `ce829c6`, `04dd84a`, `71cdcae`, `812e3f2`, `ca4964b`, `149a364`, `531d03b` of the plan;
  `docs/book-persistence-plan-gate-8-review.md` in full (325 lines); `docs/work-inventory.md:295`
  (D252) and `:296` (D253); `.gitignore`; `src/booksmart/main.py` at the A-D32 anchors; the alembic
  versions directory and `src/booksmart/heatmap/`.
- **What I ran:** an independent both-arms re-run of A4 step 2's redesigned bound test at the real
  constants; multiline sweeps with the `Grep` tool at `multiline: true` (not `rg -U`, which alone
  does not make `.` match a newline); blob-level line measurement rather than offset arithmetic for
  every anchor claim.

**Release premise re-checked, and it holds.** No `alembic/versions/0035_*` exists, no
`src/booksmart/heatmap/` exists, and the six commits that landed mid-review touched only
`docs/implementation-order-2026-08-15.md`, two new `tasks/book-persistence-*` baseline records and
unrelated `services/rithmic-bridge` work. **A3 and A4 have not started**, so nothing irreversible has
run ahead of this gate.

---

## CULL

**14 raw candidates -> 9 verified -> 5 refuted.**

| # | Candidate | Outcome |
|---|---|---|
| 1 | D-H reversal applied at one site, contradicted live at seven | **VERIFIED** (G10-1, blocker) |
| 2 | `:4` "Rev 10 applies all seven" false and known-false | **VERIFIED** (G10-2, major) |
| 3 | A-D33 `:3008` "Its scope is unchanged" vs the gate actually run | **VERIFIED** (G10-3, major) |
| 4 | `:482` anchor `:3370` wrong | **VERIFIED** (G10-4, minor) |
| 5 | `:700` "THREE TIMES" vs `:101`/`:632` "FOUR" | **VERIFIED** (G10-5, minor) |
| 6 | `:599` "(b) and (c) ... are UNRUN" vs `:522` "(b) AND (c) WERE RUN HERE TOO" | **VERIFIED** (G10-6, minor) |
| 7 | `:896` "which A-D33 declares exempt" over-attributes | **VERIFIED** (G10-7, minor) |
| 8 | `docs/work-inventory.md:296` (D253) describes rev 11's unrun list wrongly | **VERIFIED** (G10-8, minor) |
| 9 | `:624` narrowing justification one revision behind its own scope | **VERIFIED** (G10-9, minor) |
| 10 | "a shutdown that can hang forever is green" survives at `:68-69` | **REFUTED** |
| 11 | Preamble "the fifth is what gate 7 added" vs item 5 "ADDED AT GATE 8" | **REFUTED** |
| 12 | Gate 8's `:3621-3623` is a fourth wrong anchor | **REFUTED** |
| 13 | "the first clean sweep in five gates" is an off-by-one | **REFUTED** |
| 14 | LAST UPDATED dated 2026-08-15 while `ca4964b` landed 2026-08-16 | **REFUTED** |

### The five refutations, and why each died

**R1. `:68-69` "a shutdown that can hang forever is green".** This is the exact string gate 8's G8-1
attacked, and it is still in the file. It dies as a finding on **position**: it sits inside the dated
**REVISION 9** header block (`:41` onward), which is a historical record of what rev 9 believed at the
time, not a live instruction. Gate 8's own refutation #2 already covers this class. The *live*
instance, at A4 step 2, was found and fixed by rev 10 and I re-verified the fix. Historical-by-
position is not the annotate-do-not-apply defect.

**R2. The "fifth / gate 8" mismatch in the carry list.** `:681-683` reads "the fourth is what gate 6
added and gate 7 proved out, the fifth is what gate 7 added, and the sixth is what gate 8 forced",
while item 5 itself is headed "ADDED AT GATE 8". These are consistent under the
motivated-by-gate-N / new-at-dispatch-N reading, and item 6 uses the same idiom and confirms it. Not
a defect.

**R3. Gate 8's `:3621-3623` as a fourth wrong anchor.** I tried hard to make this a fourth, because
three of gate 8's anchors were wrong and a fourth would have been material. It does not hold:
`ce829c6:3622-3623` reads *"...so a shutdown that can hang / forever passes both arms above"*, which
is precisely the sentence gate 8 discussed. Only gate 8's *quotation* is inexact, and harmlessly so.
The plan's claim at `:755-756` that **three** of gate 8's anchors were wrong is correct as written.

**R4. "the first clean sweep in five gates".** I checked this against the counting idiom gate 9
explicitly refuted a finding against, and it is the same idiom used consistently. Not an off-by-one.

**R5. LAST UPDATED dated 2026-08-15 against a 2026-08-16 commit.** The field is a revision log keyed
to the revision, not a file mtime. Rev 11 is dated 2026-08-15 and that is what the field records.

---

## FINDINGS

### G10-1 [BLOCKER] `tasks/book-persistence-plan.md:529, :591, :645-659, :673-677, :1137-1143, :3008, :4233` - the D-H reversal was applied at ONE site and left live and contradicted at SEVEN, two of them inside BINDING text

**Problem.** `ca4964b` rewrote the STATUS block's lead paragraph to record that D-H is answered, the
account limits reset, Fable is available and gate 10 is running (`:323-332`). It changed nothing
else. Seven other passages still assert the opposite, in the present tense, as live fact:

| Line | Live text at HEAD | Status |
|---|---|---|
| `:529-533` | "🛑 NO GATE CAN RUN AT ALL RIGHT NOW, AND THAT IS AN OPERATOR ITEM ... a re-dispatch fails identically." | false |
| `:591-594` | "🛑 IT IS NOT THE NEXT ACTION ANY MORE ... **Re-running this spec fails identically, so do not.**" | false, and actively misdirecting |
| `:652-659` | "✅ RESOLVED 2026-08-15, AND IT STANDS FOR THE NEXT GATE TOO: A SINGLE STRONG LEG AT `max` ... **Not a council**, and it is reported as a single leg in its own verdict." | false of gate 10 |
| `:660-663` | "THE OPUS SUBAGENT PATH IS EXHAUSTED UNTIL 2026-08-19 ... This is a QUOTA fact, so spending more cannot lift it" | falsified by this leg existing |
| `:673-677` | "AND SINCE 2026-08-15 THE FABLE ROUTE FAILS TOO ... this field currently resolves to **NO runnable instrument at all**" | falsified by the Fable leg existing |
| `:1137-1143` | OPEN field: "ONE OPERATOR ITEM ... **No gate can be run** ... the releasing gate is unavailable, a re-dispatch fails identically" | false |
| `:3008` (**A-D33, binding**) | "the Opus subagent path is **quota-exhausted until 2026-08-19**" | false |
| `:4233-4234` (**binding effort routing**) | "what rev 10 adds is what happens when the instrument it names does not exist, **which is the state this machine has been in since gate 7**" | false |

**Why it is wrong.** Three separate reasons, and each on its own is enough.

1. **It is verbatim G6-2, the annotate-do-not-apply shape, at the fifth consecutive gate and on a
   fifth distinct mechanism.** The commit message for `ca4964b` says it replaced "The STATUS
   **paragraph**", singular, and `:325-326` says "**The paragraph** this replaces said 'no gate can
   run at all' and 'a re-dispatch fails identically, so do not try one'". The document therefore
   *asserts its own repair in the singular* while six other copies of the two retired sentences stand
   untouched. That is the exact structure gate 7 graded a blocker and gate 6 named G6-2. The
   annotated site was fixed; the sentences were not retired. **The sweep axis is positive again**,
   which is now five gates in a row on five mechanisms: alias, status-not-mechanism, line-straddle,
   verb-outside-the-pattern-list, and now **replace-one-instance-of-a-repeated-claim**.

2. **`:591-594` instructs a reader not to do the only thing that releases the irreversible phase.**
   "**Re-running this spec fails identically, so do not.**" is bolded, imperative, present tense, and
   sits inside the dispatch spec for the releasing gate. A cold reader arriving at the plan's own
   dispatch section is told not to dispatch. On a plan whose A3 step 8 is migration 0035 against the
   live Timescale volume, an instruction not to run the release gate is a live hazard, not a stale
   note. `:604` and `:678` compound it by still naming `docs/book-persistence-plan-gate-9-review.md`
   as the report path and the did-it-land check, inside a spec that `:634-640` says is deliberately
   un-numbered so it does not go stale.

3. **`:1137-1143` re-broke the OPEN field one revision after G8-5 fixed it, and the repair claim is
   eleven lines below the break.** `:1147-1154` reads: *"This field is where the release condition
   kept going stale, and rev 10 is the revision that stops it by construction (gate 8 major G8-5) ...
   It is this field no longer carrying a fact that can go stale."* Directly above it, the same field
   carries "**No gate can be run**", "the releasing gate is unavailable" and "a re-dispatch fails
   identically" - three facts that a verdict falsifies, in the field the document says by
   construction cannot carry one. G8-5's fix removed a stale *release condition* and rev 11 put a
   stale *instrument availability* fact in its place. The construction claim is false.

Axis (d) asked whether **any binding cell still names an instrument that a verdict can falsify**. The
answer is **yes, and A-D33 itself is one of them** (`:3008`, "quota-exhausted until 2026-08-19"),
with the effort-routing bullet at `:4233-4234` the second. Gate 8 raised G8-6 precisely because a
binding cell naming an unavailable instrument makes a pass contestable on the irreversible phase.
D252 fixed the *rule* and left the *fact* in the same cell, so the same contestability survives with
the sign reversed.

**Suggested fix.** One pass, per site, retiring the sentence rather than annotating it. Concretely:
delete or past-tense `:529-536`; replace `:591-595` with the gate 10 dispatch and update `:604` and
`:678` to `docs/book-persistence-plan-gate-10-review.md`; rewrite `:652-677` to record that both
account limits lifted on 2026-08-16, that Fable is reachable only as a subagent, and that gate 10
therefore runs as a caller-composed two-leg council; strike the "No gate can be run" sentences from
`:1137-1143`; delete "and the Opus subagent path is quota-exhausted until 2026-08-19" from A-D33's
cell at `:3008`, leaving only the instrument *rule*; and change `:4233-4234` from "which is the state
this machine has been in since gate 7" to a dated past-tense clause. Then re-run the multiline sweep
for `no gate can`, `fails identically`, `NO runnable instrument`, `single strong leg`, `2026-08-19`
and `Not a council` and confirm zero live hits.

---

### G10-2 [MAJOR] `tasks/book-persistence-plan.md:4-5` - the document's headline says "Rev 10 applies all seven" and the document knows that is false

**Problem.** `:3-7` is the newest revision header block in the file and reads: *"**Rev 10 applies all
seven**, each one verified against source first."* The plan contradicts this at three separate
places, all written by rev 11: `:318-319` ("rev 10 cleared six of gate 8's seven findings **and
claimed all seven**, leaving G8-7 standing at the second of the two sites it cited"), `:479-485`, and
`:904-905`.

**Why it is wrong.** Two aggravations turn this from a stale line into a major.

- **Rev 11 corrected this claim in three fields and left it in the position with the highest read
  rate.** A reader opening the file sees `:3-7` before anything else. A correction that reaches the
  STATUS block, the GATE block and LAST UPDATED but not the headline leaves the false number as the
  document's first assertion. That is the same failure mode as G10-1 - the annotation exists, the
  claim was not edited - applied to a count rather than to a condition.
- **There is no REVISION 11 header block at all.** Header blocks exist at `:3` (rev 10), `:41` (9),
  `:79` (8), `:134` (7), `:184` (6), `:255` (5) and `:281` (4). Rev 11 broke a seven-revision
  convention and wrote none, so the newest thing a reader sees is rev 10's headline, containing rev
  10's known-false claim about itself. Retro-editing an earlier header **is** this document's
  convention: rev 10 retro-edited both rev 9's and rev 8's blocks, so there is no house rule against
  fixing it in place.

**Suggested fix.** Edit `:4-5` to "Rev 10 applies six of the seven and claimed all seven; rev 11
applies the seventh (G8-7, second site)." Then add a **REVISION 11** header block above it recording
what rev 11 did, so the file's first screen describes the current revision rather than the previous
one.

---

### G10-3 [MAJOR] `tasks/book-persistence-plan.md:3008` - A-D33 says "Its scope is unchanged" and re-affirms a three-axis scope that the releasing gate does not run

**Problem.** A-D33's rev 10 amendment opens: *"**REV 10 AMENDS THE INSTRUMENT AND DEFINES THE
VERDICT** ... **Its scope is unchanged: (a) every section rev 5 and rev 6 changed, (b) the
composition axis, and (c) whether the sweep itself is complete.**"* The gate that this cell releases
on was dispatched with a deliberately narrowed scope: the rev 10 and rev 11 delta, the sweep axis,
applied-or-annotated over gate 8's seven findings, and A-D33 itself - with **composition explicitly
demoted to a falsification target only** (`:641-643`), and with "every section rev 5 and rev 6
changed" not run at all.

**Why it is wrong.** This is G8-6's argument applied to the scope half of the same cell, and it has
the same consequence. G8-6 said: a binding cell that names an instrument the gate did not use makes
the pass contestable on the phase whose step 8 is an irreversible migration. D252 fixed the
instrument clause and the verdict clause and, in the same sentence, **explicitly re-affirmed a scope
clause the actual gate does not satisfy**. So a gate 10 PASS would discharge a cell whose stated
scope it did not run, and the release of A3 to A7 - and with it migration 0035 against the live
volume - would rest on that mismatch. The narrowing is defensible on its merits (gate 7 ran the full
three-axis scope clean over all 21 schedule rows, and no revision since has moved a row), but the
defence lives in the STATUS block, which is a log, while the binding cell says something different.
A binding cell and the gate it binds must agree; that is the whole lesson of A-D33's own forward-
reference amendment.

The word "unchanged" is what makes this a major rather than a minor. Had the cell been silent on
scope, the narrowing would inherit from the operator's rev 2 ruling and the STATUS block. By
re-asserting the three axes at the moment of amendment, rev 10 converted an inherited default into a
fresh, live, binding claim that gate 10 falsifies.

**Suggested fix.** One clause in `:3008`: replace "Its scope is unchanged: (a) ... (b) ... (c) ..."
with "**Its scope is whatever the STATUS block's dispatch spec sets for the gate in question**, and
that spec records why anything is narrowed" - the same forward-reference move that fixed the gate
number, applied to the scope. Alternatively, if the three axes are genuinely binding, say so and the
narrowing becomes itself a blocker.

---

### G10-4 [MINOR] `tasks/book-persistence-plan.md:482` - the anchor `:3370` is wrong, inside a sentence that says "Measured on both blobs, not inferred"

**Problem.** `:479-485` reads: *"G8-7 CITED TWO SITES AND REV 10 FIXED ONE ... left `:3140@ce829c6`
standing, where the sentence survived into rev 11 as `:3370`. **Measured on both blobs, not
inferred.**"*

**Why it is wrong.** Measured on the blobs: the sentence ("✅ No step of A3 is gated on an operator
ruling any more...") is at `ce829c6:3140`, `04dd84a:3270`, **`812e3f2:3393`** and `ca4964b:3433`.
`812e3f2:3370` is an unrelated A2 red-test line about `mid_tick` and coarse frames. The claimed
measurement was not performed; the number looks derived by offset arithmetic, which is exactly what
the sentence disclaims. This is the **fourth consecutive gate** at which a bad line anchor appears
inside a correction of a bad line anchor (gate 8's three; gate 9's G9-1 on rev 10's `:652`; and now
this).

**Suggested fix.** `:3370` -> `:3393`. And since this class has now recurred four times, apply the
rule rev 10 adopted in D252's second lever: an anchor in fresh commentary is measured with
`git show <sha>:<path> | nl` at write time, or it is not written.

---

### G10-5 [MINOR] `tasks/book-persistence-plan.md:700` - "THREE TIMES, on three different mechanisms" contradicts `:101` and `:632`, which both say four

**Problem.** `:700` reads "now returned positive **THREE TIMES**, on three different mechanisms".
`:101` and `:632` both say **four**, and the enumeration itself (alias, status-not-mechanism,
line-straddle, verb-outside-the-pattern-list) has four members.

**Why it is wrong.** Rev 10 updated the count at two of three sites and missed the third - the same
one-of-N shape as G10-1 and G10-2. Four is correct at `ce829c6`; this leg makes it five.

**Suggested fix.** `:700` -> "FIVE TIMES, on five different mechanisms", adding
replace-one-instance-of-a-repeated-claim (G10-1) to the enumeration at `:101`, `:632` and `:700`
together.

---

### G10-6 [MINOR] `tasks/book-persistence-plan.md:599` vs `:522` - rev 11 says in one place that axes (b) and (c) are UNRUN and in another that it ran them

**Problem.** `:599`: "Items **(b) and (c) and the rest of (d) are UNRUN**." `:522-524`: "✅ **SCOPE
(b) AND (c) WERE RUN HERE TOO**, and (c) paid immediately. The MULTILINE sweep is CLEAN on both
claims the document makes."

**Why it is wrong.** Both sentences were written by rev 11 (`812e3f2`) and both survive at HEAD, so
this is not a stale-vs-fresh mismatch but a self-contradiction inside one revision's own fresh
commentary. It matters because `:596-599` is what a resuming gate reads to decide what is left to
do: a leg that trusts `:599` re-runs two axes rev 11 already ran, and a leg that trusts `:522` skips
verifying a sweep claim that this leg has just falsified (G10-1).

**Suggested fix.** Make `:596-599` read "(b) and (c) were run in rev 11's place (see the LAST UPDATED
entry); the rest of (d), the gate 7 and gate 6 cross-checks and the composition falsification check
are unrun."

---

### G10-7 [MINOR] `tasks/book-persistence-plan.md:895-896` - "which A-D33 declares exempt" over-attributes an exemption A-D33 does not grant

**Problem.** The sweep-clean claim at `:891-898` justifies leaving a `6206-6220` occurrence standing
on the ground that it is "a quoted string, **which A-D33 declares exempt**".

**Why it is wrong.** A-D33's exemption (`:3008`) is scoped to *gate-number* instances in narrative
and quotation: "narrative and quoted instances are exempt and there are several by design, since a
document that explains why the number was removed has to be able to print the number." A-D33 never
mentions the `6206-6220` source-anchor pattern, which is a different sweep on a different subject.
The conclusion happens to be right - the surviving instance is genuinely quotational - but the
authority cited for it does not say so, and a later sweep that trusts the citation will apply an
exemption A-D33 did not grant to anchors A-D33 never considered.

**Suggested fix.** Replace "which A-D33 declares exempt" with "which is quotational, on the same
narrative-instance reasoning A-D33 applies to gate numbers".

---

### G10-8 [MINOR] `docs/work-inventory.md:296` (D253) - the decision record describes rev 11's unrun list as including two axes rev 11 states it ran

**Problem.** D253's last cell reads: *"Rev 11's GATE block names exactly what of gate 9's scope is
still unrun - **the multiline sweep axis, the applied-or-annotated pass over gate 8's findings**, the
gate 7 and 6 cross-checks, and the composition falsification check."* The plan at `:522-524` says
rev 11 ran the multiline sweep and the applied-or-annotated pass, and that the latter "paid
immediately" - it is what produced the G8-7 second-site correction at `:479-485`.

**Why it is wrong.** D253 is the durable record; the plan is the log. A decision cell describing a
predecessor's residue wrongly is how the release condition kept going stale in the first place. This
is the same defect as G10-6, propagated one file outward, and it is the copy that outlives the plan.

**Suggested fix.** Amend D253's last cell to name only the genuinely unrun axes: the gate 7 and gate
6 cross-checks and the composition falsification check. Note that this is a decision-log edit and
falls under the normal `docs/work-inventory.md` append/amend convention.

---

### G10-9 [MINOR] `tasks/book-persistence-plan.md:624` - the justification for narrowing the gate's scope is one revision behind the scope it narrows

**Problem.** `:624` reads "**Neither rev 9 nor rev 10 changed a schedule row**, a dependency [or a
mutex]", and that sentence is what licenses demoting composition to a falsification target.

**Why it is wrong.** The gate being narrowed reads rev 11 plus the `ca4964b` dispatch commit, neither
of which the sentence covers. The narrowing argument does not reach the revisions in scope.

**Verified independently, and the conclusion survives:** the last hunk of `ce829c6..HEAD` is
`@@ -3893,9 +4225,13 @@`, and the schedule table runs `:4461-4484`, far below it. The table is
untouched by the entire delta, every binding `Blocked by` cell still carries "**the releasing gate
(A-D33)**", and no cell names a gate number. So composition **is** clean; the sentence asserting it
is simply scoped one revision short.

**Suggested fix.** "Neither rev 9, rev 10 nor rev 11 changed a schedule row, a dependency or a mutex;
the delta's last hunk ends at `+4225` and the schedule table begins at `:4461`."

---

## WHAT I VERIFIED CLEAN (negatives worth recording)

These were checked, held, and are not findings. They are listed because a later reader needs to know
they were tested rather than skipped.

- **Composition is untouched.** Last delta hunk `@@ -3893,9 +4225,13 @@`; schedule table `:4461-4484`
  unmodified; all 21 rows intact; every binding `Blocked by` cell carries the A-D33 pointer; no
  binding cell names a gate NUMBER. Axis (d)'s gate-number question: **clean**. (The instrument
  question is not - see G10-1.)
- **A4 step 2's redesigned bound test is correct and the plan's record of it is faithful.** I wrote
  and ran both arms independently at the real constants (5.0 site bound, 15.0 outer bound, `< 10.0`
  pin, sampler double that catches `CancelledError` once then parks forever), Python 3.12.10:
  un-mutated **5.02 s PASSED**, mutated **15.00 s FAILED on the elapsed-time assertion**. Identical to
  D253's recorded measurement. The guard is load-bearing; rev 10's redesign of G8-1 holds. The
  mechanism generalises and the plan states it correctly at `:12-14`: an outer `wait_for` around code
  that catches `CancelledError` is **not** a bound, because the outer cancel is delivered into the
  awaited task, the site swallows it, shutdown completes normally and `wait_for` returns.
- **All A-D32 source anchors hold and `src/booksmart/main.py` is unchanged** across `3d39d23..HEAD`:
  `1850 batch_writer = None`, `1900 order_book = OrderBook()`, `5697 if task.cancelled():`,
  `5698 return`, `5702 logger.error(`, `5783 batch_writer_task = (`, `6196 feed_task.cancel()`,
  `6220 options_stream_task.cancel()`, `6221 await ws_server.stop()`,
  `6223 await capture_recorder.disconnect()`, `6226 if batch_writer:`.
- **Gate 8's three corrected anchors are right.** `:82`, `:22` and `:637` all resolve in the
  `ce829c6` blob to the sentences claimed, and gate 9's `:652 -> :637` correction (G9-1) measures
  correct. The plan's "three of gate 8's own line anchors were wrong" (`:755-756`) is accurate.
- **Gate 8's seven findings, checked PER SITE.** G8-1 (`:3612-3623` + A-D32's "bounded"): both sites
  applied, and the fix independently re-run. G8-2 (`:75`): applied. G8-3 (`:31` **and** `:345`): both
  applied. G8-4 (`:61`): applied. G8-5 (`:852-861`): applied, **but the field re-broke on a different
  fact - see G10-1**. G8-6 (`:2715` **and** `:3896`): both applied. G8-7 (`:12-13` **and** `:3140`):
  first site applied at rev 10, **second site applied at rev 11** - the plan's own claim is now
  correct, and the surviving sentence reads "...the first one committed inside an annotation about a
  gate blocker (gate 8 minor **G8-7**; the only cell that documents G6-2 is A-D32's, and this banner
  documented G6-1 at the time of the commit)". Only the *anchor* for that fix is wrong (G10-4), not
  the fix.
- **A-D33's "the bar is not lowered" claim is TRUE**, checked against the record rather than taken on
  its word: gate 5 (2 blockers), gate 6 (3 blockers), gate 7 (1 blocker) and gate 8 (3 majors) all
  fail "no blocker and no major". D252 is not fitted to pass anything that has run.
- **The "headline carried a COUNT until rev 11" claim is TRUE**: `149a364` "four", `ce829c6` "FIVE",
  `04dd84a` "SIX", `812e3f2` "AT EVERY GATE SO FAR".
- **D252 and D253 exist** at `docs/work-inventory.md:295-296`, and D252's text is faithful to A-D33.
- **The `.gitignore` claim at `:428-430` is true**: `git check-ignore -v` confirms all three gate 10
  report paths are un-ignored.
- **No live `6206` anchor survives** anywhere outside the quotational instance discussed in G10-7.
- **A3 and A4 have not started.** No `0035_*` migration, no `src/booksmart/heatmap/`.

---

## OPEN QUESTIONS

1. **Is the release EFFECTIVE on the verdict, or on the revision that clears the verdict's minors?**
   A-D33 says a gate passes on no-blocker-and-no-major and that "minors are recorded and cleared in
   the revision that follows, and do not re-gate". Nothing sequences implementation after that
   clearing revision. On this plan the minors have all been bookkeeping (counts, ordinals, anchors,
   attributions), so the hazard is theoretical today - but three of the last two gates' minors were
   **wrong line anchors**, and A3 step 8 is an irreversible migration whose implementer follows line
   anchors. I could neither confirm nor refute that this is intended, because the cell does not say.
   Worth one clause either way.
2. **Does A-D33's "two models are available" test have a decider?** The cell now branches on
   availability, which is a fact about the world at dispatch time rather than about the document.
   Gate 10 resolved it by operator statement. That is fine, but the cell does not say who decides or
   what evidence counts, and the field at `:660-677` shows how badly this class of fact ages.
3. **The severity scale that D252's pass condition rests on is nowhere defined in this plan.** Every
   gate has graded by its own judgment. That is normal for review, and I raise it only because the
   release now turns on the blocker/major/minor line specifically - including on my own grading of
   G10-1 as a blocker rather than a major, which does not change the verdict here (both fail) but
   would in a closer case.

---

## VERDICT

# FIX-FIRST

**A3 to A7 are NOT RELEASED. They stay CONTESTED.**

Against A-D33 as amended by D252, a gate passes when it returns **no blocker and no major**. This leg
returns **one blocker and two majors**, so the pass condition is not met.

**Council shape, stated as A-D33 requires:** gate 10 ran as the **preferred two-model council** -
two parallel blind legs composed by the caller, Opus at `max` (this file) and Fable at `max` - not as
the single-leg fallback. This report is **the Opus leg only**, written blind, with no sight of the
Fable leg. It is not a verdict for the gate; the gate's verdict is the consolidation of both legs and
is a separate step. Should the Fable leg return clean and consolidation stand this leg's findings
down, that is the consolidator's call to make and to justify - but G10-1's seven sites and G10-2's
headline are matters of record in the file at `9e235c3c`, not matters of reading, and G10-3 is a
plain mismatch between a binding cell and the gate that binds to it.

**The one sentence to carry forward.** The defect that has now been positive at five consecutive
gates changed shape again: it is no longer "the correction was annotated instead of applied", it is
"**the correction was applied at one instance of a claim the document repeats seven times**". The
sweep that catches it is not a better pattern list - `no gate can`, `fails identically` and
`2026-08-19` would each have caught it - it is the discipline of grepping for the **retired string**
after every correction and requiring zero live hits, which is what `:522-524` claims rev 11 did and
what this leg falsifies.

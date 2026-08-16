# Gate 10 consolidated review - `tasks/book-persistence-plan.md` rev 11

```
STATUS: complete
LAST UPDATED: consolidation written; verdict FIX-FIRST; 0 blockers, 2 majors, 8 minors
COUNCIL SHAPE: TWO LEGS, parallel and blind, composed by the caller.
      leg 1: Opus 5 (1M) at `max`  -> docs/book-persistence-plan-gate-10-opus-leg.md
      leg 2: Fable 5 at `max`      -> docs/book-persistence-plan-gate-10-fable-leg.md
      consolidation: Opus 5 (1M) at `max`, adversarial, this file.
      BOTH LEG FILES WERE PRESENT AND WERE READ IN FULL. This is NOT a single-model review.
CONFIRMED: C10-1, C10-2 (majors); C10-3 .. C10-10 (minors)
RELEASED: NO. A3 to A7 stay CONTESTED.
```

---

## COUNCIL SHAPE, stated first so no later reader mistakes this for one leg

Gate 10 ran as the **preferred two-model shape** under A-D33 as amended by D252, not as the
single-leg fallback. Two legs were dispatched in parallel and each wrote its report before seeing
the other; neither leg's file was opened by the other. Both files were on disk at consolidation and
both were read in full (439 lines and 269 lines respectively). The consolidation is a third,
separate Opus `max` call whose job is to merge, dedupe, **try to refute every surviving finding from
both legs including its own model's**, adjudicate the disagreements, and re-measure every line
anchor.

The instrument objection gate 8 raised as G8-6 therefore does not apply to gate 10: the releasing
gate ran as a council, which is the shape A-D33 names as preferred and which the operator's rev 2
ruling named originally.

---

## FRAME

- **Subject pinned at `ca4964b`** by both legs. **HEAD is now `c219afa`.**
  `git rev-parse ca4964b:tasks/book-persistence-plan.md` and
  `git rev-parse c219afa:tasks/book-persistence-plan.md` both return
  **`9e235c3c3a8f88917babccd3ab4bcec7bea034c9`**, and
  `git status --porcelain -- tasks/book-persistence-plan.md` is empty. **Every anchor in this report
  resolves identically at `ca4964b`, at HEAD and in the working copy.** The FROZEN premise held for
  the subject file across the whole review, including the eight commits that landed during it.
- **Delta:** `ce829c6..ca4964b -- tasks/book-persistence-plan.md` = **431 insertions, 95 deletions**,
  one file, three commits (`04dd84a` rev 10, `812e3f2` rev 11, `ca4964b` the dispatch log).
- **File size:** 4,501 lines.
- **Blob map used for every anchor:** rev 8 `149a364`, rev 9 `ce829c6`, rev 10 `04dd84a`,
  rev 11 `812e3f2`, dispatch `ca4964b`.
- **Verdict rule (A-D33 as amended, D252):** a gate PASSES when it returns **no blocker and no
  major**. Minors are cleared in the following revision and do not re-gate.

**Release premise re-measured at HEAD `c219afa`, and it holds.** No `alembic/versions/0035_*`. No
`sampler.py`, no `ColumnSampler` anywhere in `src/`, and `heatmap_columns` appears zero times in
`src/booksmart/config.py`. **A3 and A4 have not started**, so nothing irreversible has run ahead of
this gate. ⚠️ **One correction to the Opus leg's frame:** it recorded "no `src/booksmart/heatmap/`
exists", which was true at `ca4964b` and is **false at HEAD** - `src/booksmart/heatmap/column.py`
landed in `7986f67`. That is **A1, the codec, schedule row 3p, which is RELEASED**, so the premise
the note supports survives; only the note is stale.

---

## CULL

| Leg | Raw | Survived | Refuted | Declassified |
|---|---|---|---|---|
| **Opus `max`** | 14 | **9** | 5 | 0 |
| **Fable `max`** | 25 | **6** | 17 | 2 |
| **Both legs, raw total** | **39** | 15 carried into consolidation | 22 | 2 |
| **CONSOLIDATED** | **15 in** | **10 distinct survive** | **0 refuted here** | 5 removed by dedupe |

**Consolidation arithmetic, stated so it can be checked:** 15 findings arrived (Opus 9 + Fable 6).
Four are the same finding found twice and merge to four (C10-1, C10-2, C10-3, C10-4). Opus's G10-6
and G10-8 are one false claim written into two files and merge to one (C10-7), which is also where
Fable's second declassified observation lands. 15 - 4 - 1 = **10 distinct findings**.

**Nothing was refuted at consolidation.** Every one of the fifteen held on substance when attacked
against the blobs. What changed was **two severity grades and four citations**, all recorded below
under ADJUDICATIONS.

---

## FINDINGS

### C10-1 [MAJOR] the D-H reversal was applied at ONE site and is contradicted, live and in the present tense, at NINE

**Attribution: BOTH** (Opus G10-1, graded blocker; Fable F1, graded major). **Adjudicated MAJOR** -
see ADJUDICATIONS §1.

**Problem.** `ca4964b` rewrote the STATUS block's lead paragraph to record that D-H is answered, the
account limits reset, Fable is available and gate 10 is running as a two-model council
(`:323-335`). It changed nothing else. **The consolidated sweep finds nine live sites still
asserting the opposite**, which is more than either leg found alone - Opus found seven, Fable found
six, and the union is nine.

| Line | Live text at HEAD | Raised by | Status |
|---|---|---|---|
| `:529-533` | "🛑 NO GATE CAN RUN AT ALL RIGHT NOW ... a re-dispatch fails identically." | both | false |
| `:591-595` | "🛑 IT IS NOT THE NEXT ACTION ANY MORE ... **Re-running this spec fails identically, so do not.**" | both | false, and misdirecting |
| `:652-654` | "✅ RESOLVED ... AND IT STANDS FOR THE NEXT GATE TOO: A SINGLE STRONG LEG AT `max` ... **Not a council**" | both | false of gate 10 |
| `:660-663` | "THE OPUS SUBAGENT PATH IS EXHAUSTED UNTIL 2026-08-19 ... a QUOTA fact, so spending more cannot lift it" | opus | falsified by the Opus leg existing |
| `:673-677` | "AND SINCE 2026-08-15 THE FABLE ROUTE FAILS TOO ... this field currently resolves to **NO runnable instrument at all**" | both | falsified by the Fable leg existing |
| `:1137-1143` | OPEN: "**No gate can be run** ... the releasing gate is unavailable, a re-dispatch fails identically" | both | false |
| `:3008` | A-D33, binding cell: "the Opus subagent path is **quota-exhausted until 2026-08-19**" | opus | false; explanatory, not prescriptive (§2) |
| `:3936` | A4 step 2 annotation: "this host carries 3.13 and 3.12 only ... **and the Docker daemon is down**" | fable | **measured false**: `docker info` returns server **29.6.1** |
| `:4228-4234` | effort routing: "what rev 10 adds is what happens when the instrument it names does not exist, **which is the state this machine has been in since gate 7**" | opus | false |

**Why it is wrong.** Three reasons, and the first is the one that recurs.

1. **It is G6-2's annotate-do-not-apply shape at the fifth consecutive gate, on a fifth distinct
   mechanism.** `ca4964b`'s own text at `:325-326` says "**The paragraph** this replaces said 'no
   gate can run at all' and 'a re-dispatch fails identically, so do not try one'" - singular. The
   document asserts its own repair in the singular while eight further copies of the retired
   sentences stand untouched. The four mechanisms this axis has already produced are alias,
   status-not-mechanism, line-straddle and verb-outside-the-pattern-list; the fifth is
   **replace-one-instance-of-a-claim-the-document-repeats**.
2. **`:591-595` instructs a cold reader not to run the only thing that releases the irreversible
   phase.** "**Re-running this spec fails identically, so do not.**" is bolded, imperative and
   present tense, inside the dispatch spec for the releasing gate, on a plan whose A3 step 8 is
   migration 0035 against the live Timescale volume.
3. **`:1137-1143` re-broke the OPEN field one revision after G8-5 fixed it, and the repair claim is
   eleven lines below the break.** `:1147-1154` reads *"This field is where the release condition
   kept going stale, and rev 10 is the revision that stops it by construction (gate 8 major
   G8-5) ... It is this field no longer carrying a fact that can go stale."* Directly above it the
   same field carries three facts a verdict falsifies. **Verified precisely:** G8-5's own subject,
   the stale *release condition*, was fixed and the fix held (`:1144-1146` correctly carries the
   pointer form). Rev 11 put a *different* stale fact, instrument availability, into the same field.
   So the "by construction" claim is over-broad rather than false about its own subject.

**Suggested fix.** One pass, per site, retiring the sentence rather than annotating it: past-tense
or delete `:529-536`; replace `:591-595` with the gate 10 dispatch; rewrite `:652-677` to record
that both account limits lifted on 2026-08-16 and that gate 10 ran as a caller-composed two-leg
council; strike the "No gate can be run" sentences from `:1137-1143`; delete the quota clause from
A-D33's cell at `:3008`, leaving the instrument *rule*; date `:3936`'s Docker sentence and note the
daemon now answers; change `:4233-4234` to a dated past-tense clause. Then re-run the multiline
sweep for `no gate can`, `fails identically`, `NO runnable instrument`, `2026-08-19`, `Not a
council`, `quota-exhausted` and `daemon is down`, and require zero live hits.

---

### C10-2 [MAJOR] `tasks/book-persistence-plan.md:3008` - A-D33 says "Its scope is unchanged" and re-asserts a three-axis scope the releasing gate does not run

**Attribution: BOTH** (Opus G10-3, Fable F2). Both legs graded it major independently and blind.
**Confirmed MAJOR.**

**Problem.** A-D33's rev 10 amendment reads, verbatim at `:3008`:

> 🛑 **REV 10 AMENDS THE INSTRUMENT AND DEFINES THE VERDICT ...** (gate 8 major **G8-6** ... recorded
> as **D252**). Its scope is unchanged: (a) every section rev 5 and rev 6 changed, (b) the
> composition axis, and (c) whether the sweep itself is complete.

The gate this cell releases on was dispatched with a deliberately narrowed scope (`:619-643`): the
rev 10 and rev 11 delta, the sweep axis, applied-or-annotated over gate 8's seven findings, and
A-D33 itself, with **composition explicitly demoted to a falsification target** and "every section
rev 5 and rev 6 changed" not run at all. Two of the cell's three axes are not what the releasing
gate ran.

**New measurement neither leg had, and it strengthens the finding.** Both legs asserted that rev 10
re-asserted the scope list *fresh, in the sentence it was amending*. Measured across the blobs, that
is exactly right and it is stronger than either leg put it. The clause was **rewritten by rev 10**:

- `149a364:2582` and `ce829c6:2715` (rev 8, rev 9): "⚠️ Its scope is unchanged **and is still the
  two-model council over** (a) ... (b) ... and (c) one axis the earlier gates did not have: whether
  the sweep itself is complete."
- `04dd84a:2845` and `812e3f2:2968` (rev 10, rev 11): "🛑 **REV 10 AMENDS THE INSTRUMENT AND DEFINES
  THE VERDICT** ... Its scope is unchanged: (a) ... (b) ... and (c) whether the sweep itself is
  complete."

So gate 8's G8-6 attacked this one sentence, rev 10 split the instrument clause out of it and fixed
that half, and **left the scope half inside the rewritten sentence**. That is C10-1's own shape
operating at sentence scale, landing on the cell that defines the release.

**Why it is a major.** This is G8-6's argument applied to the scope half of the same cell, and it
carries the same consequence: a gate 10 PASS would discharge a binding cell whose stated scope it
did not run, and the release of A3 to A7 - with migration 0035 against the live volume - would rest
on that mismatch. The narrowing is defensible on its merits (gate 7 ran the full three-axis scope
clean over all 21 rows and no revision since has moved a row), but the defence lives in the NEXT
field, which the document itself declares is a log, while the binding cell says something else. The
word **"unchanged"** is what makes it major rather than minor: had the cell been silent, the
narrowing would inherit from the operator's rev 2 ruling; by re-asserting the three axes at the
moment of amendment, rev 10 converted an inherited default into a fresh binding claim.

**Suggested fix.** Replace the frozen list with the pointer form this document already uses for
exactly this defect class: "**its scope is the dispatch spec in NEXT current at dispatch time**, and
that spec records why anything is narrowed". If the three axes are genuinely binding, say so, and
the narrowing becomes a blocker in its own right.

---

### C10-3 [MINOR] `:482` - the anchor `:3370` is wrong, inside a sentence that says "Measured on both blobs, not inferred"

**Attribution: BOTH** (Opus G10-4, Fable F6). **Confirmed.**

`:479-485` reads: *"G8-7 CITED TWO SITES AND REV 10 FIXED ONE ... left `:3140@ce829c6` standing,
where the sentence survived into rev 11 as `:3370`. **Measured on both blobs, not inferred.**"*

**Measured here, on the blobs.** The sentence ("✅ **No step of A3 is gated on an operator ruling
any more.**") sits at `ce829c6:3140`, `04dd84a:3270`, **`812e3f2:3393`** and `ca4964b:3433`.
`:3370` matches nothing: `812e3f2:3370` is A2's red-test list ("set `row_count = 0` on UNSEEDED per
POC D10's render rule") and `04dd84a:3370` is a gate 7 minor's `:219` discussion. This is the
**fourth consecutive gate** at which a bad anchor appears inside a correction of a bad anchor.

**Fix.** `:3370` -> `:3393@812e3f2`, blob-qualified per this document's own convention, and drop the
"measured on both blobs" boast unless it is re-measured at edit time.

---

### C10-4 [MINOR] `:700` - "THREE TIMES, on three different mechanisms" contradicts `:101` and `:632-633`, which both say FOUR

**Attribution: BOTH** (Opus G10-5, Fable F4). **Confirmed.**

`:700` reads "now returned positive **THREE TIMES**, on three different mechanisms". `:101` reads
"positive for a **fourth** consecutive gate on a fourth distinct mechanism" and `:632-633` reads
"positive at **FOUR** consecutive gates on four distinct mechanisms (alias, status-not-mechanism,
line-straddle, verb-outside-the-pattern)". The enumeration has four members and four is correct at
`ce829c6`. Rev 10 updated two of the three sites.

**Fix.** `:700` -> "**FIVE TIMES**, on five different mechanisms", adding C10-1's
replace-one-instance mechanism to the enumeration at `:101`, `:632` and `:700` in the same edit.

---

### C10-5 [MINOR] `:507` - a quotation attributed to the gate 9 partial's STATUS block that the partial does not contain

**Attribution: FABLE only (F3). Confirmed, and independently re-measured.**

`:504-507` reads "WHAT IT FINISHED, from its own in-progress STATUS block: ... D252 verified at
docs/work-inventory.md:295, **"exactly as the plan states it"**".

`docs/book-persistence-plan-gate-9-review.md` was read whole (70 lines). Its STATUS block says
"D252 verified at work-inventory.md:295" and nothing more. A repo-wide grep for the quoted phrase
returns exactly two files: `tasks/book-persistence-plan.md:507` and the Fable leg report that raises
it. The substance is true; the quotation marks are around words the source does not contain.

**Fix.** Drop the quotation marks and paraphrase.

---

### C10-6 [MINOR] `:604` and `:678` - the reusable un-numbered dispatch spec hard-codes gate 9's artifacts, so its liveness probe is permanently spent and a literal re-run overwrites the preserved partial

**Attribution: FABLE standalone (F5); Opus folded the same two sites into its top finding.
Confirmed and kept separate, because the mechanism is different.**

The spec is explicitly designed to be un-numbered and reusable (`:586-590`: "It is deliberately NOT
titled with a gate number ... a spec that names one attempt is a spec that looks spent once that
attempt fails"). Its REPORT PATH (`:604`) and its did-it-leave-anything-behind probe (`:678`) both
still name `docs/book-persistence-plan-gate-9-review.md`. **That file exists** - it is the preserved
partial, committed at `7094089`. So the probe answers "it left something behind" forever regardless
of any future gate's fate, and a resumer following the spec literally would **overwrite preserved
evidence**. Gate 10's actual dispatch worked around it with fresh `-gate-10-{opus,fable}-leg.md`
paths (`:428-429`), so the defect is in the reusable text, not in the dispatch.

**Fix.** Parameterise both fields on the next unused gate number, which restores the probe's meaning.

---

### C10-7 [MINOR] `:596-599` and `docs/work-inventory.md:296` - rev 11 records axes (b) and (c) as UNRUN in two places after stating in a third that it ran them

**Attribution: OPUS (G10-6 and G10-8, raised separately); Fable declassified the second half to an
observation as out-of-subject. Merged here: it is one false claim written into two files.**

- `:596-599`: "✅ SCOPE ITEM (a) IS DONE, **SO A RESUMER STARTS AT (b)** ... Items **(b) and (c) and
  the rest of (d) are UNRUN**."
- `:522-524`: "✅ **SCOPE (b) AND (c) WERE RUN HERE TOO**, and (c) paid immediately. The MULTILINE
  sweep is CLEAN on both claims the document makes."
- `:525-528`, the plan's own honest-remainder list, agrees with `:522` and **excludes** (b) and (c):
  "the gate 7 and gate 6 report cross-checks, the composition falsification check, and an
  INDEPENDENT pass over the rev 10 and rev 11 delta."
- `docs/work-inventory.md:296` (D253), last cell: "Rev 11's GATE block names exactly what of gate 9's
  scope is still unrun - **the multiline sweep axis, the applied-or-annotated pass over gate 8's
  findings**, the gate 7 and 6 cross-checks, and the composition falsification check."

Both sentences were written by rev 11 and both survive at HEAD, so this is a self-contradiction
inside one revision's fresh commentary, not a stale-vs-fresh mismatch. It matters because `:596-599`
is what a resuming gate reads to decide what is left, and D253 is the durable copy that outlives the
plan.

**Fix.** `:596-599` -> "(b) and (c) were run in rev 11's place; the rest of (d), the gate 7 and gate
6 cross-checks and the composition falsification check are unrun." Amend D253's last cell to name
only the genuinely unrun axes.

---

### C10-8 [MINOR] `:895-896` - "which A-D33 declares exempt" over-attributes an exemption A-D33 does not grant

**Attribution: OPUS only (G10-7). Confirmed.**

`:891-898` says the multiline sweep was run over **both** claims the document makes - no binding cell
naming a gate number, and no live `6206-6220` anchor - and justifies the survivors as "past-tense
narrative or a deliberately quoted retired string, **which A-D33 declares exempt**".

A-D33's exemption at `:3008` is scoped to gate-*number* instances only: "narrative and quoted
instances are exempt and there are several by design, since a document that explains why the number
was removed has to be able to print the number." It says nothing about the `6206-6220` source-anchor
sweep. The conclusion is right - the survivors genuinely are quotational - but the authority cited
does not cover half of what it is cited for.

**Fix.** "which is quotational, on the same narrative-instance reasoning A-D33 applies to gate
numbers".

---

### C10-9 [MINOR] `:624` - the justification for narrowing the gate's scope is one revision behind the scope it narrows

**Attribution: OPUS only (G10-9). Confirmed, and the conclusion it defends is independently
verified.**

`:624` reads "**Neither rev 9 nor rev 10 changed a schedule row**, a dependency or a mutex", and that
sentence licenses demoting composition to a falsification target. The gate it narrows reads rev 11
plus the `ca4964b` dispatch commit, neither of which the sentence covers.

**Composition re-measured here and it is clean**, so the narrowing is sound and only its stated
ground is short: the last hunk of the whole delta is `@@ -3896,3 +4228,7 @@`, and the schedule table
header is at `:4461` with rows `:4463-4483` - 229 lines below the last modified line. All 21 rows
intact, every contested row's `Blocked by` cell carries "**the releasing gate (A-D33)**" (rows 7,
7w, 7h, 9, 10, 11, 12 checked line by line), and no binding cell names a gate number.

**Fix.** Extend the sentence to rev 11 and cite the measurement.

---

### C10-10 [MINOR] `:4-5` - the document's first assertion is "Rev 10 applies all seven", which rev 11 corrected in three other fields and not here

**Attribution: OPUS (G10-2), graded major. Adjudicated MINOR - see ADJUDICATIONS §3. The finding
itself is confirmed.**

`:3-7` is the newest revision header block in the file: *"**Rev 10 applies all seven**, each one
verified against source first."* Rev 11 contradicts it at `:318-319` ("rev 10 cleared six of gate
8's seven findings **and claimed all seven**"), at `:479-485` and at `:904-905`.

**The obvious refutation was tested and it fails.** One could argue a revision header block is a
frozen historical record of what that revision believed - which is precisely the reasoning the Opus
leg used to refute its own candidate about `:68-69`. Measured across the blobs, **this document's
convention is to retro-edit header blocks**: rev 10 edited the REVISION 9 block in two places
(`apply shape ... committed inside an annotation about a gate blocker`; `:3022` -> `:3007@149a364`)
and the REVISION 8 block in two more (adding the G8-5 falsification; "third major" -> "**fourth**
major"). So there is no house rule protecting the line. Rev 11, by contrast, retro-edited **neither
block** - both are byte-identical between `04dd84a` and `812e3f2` - and wrote no REVISION 11 block of
its own, breaking a seven-revision convention (blocks exist at `:3`, `:41`, `:79`, `:134`, `:184`,
`:255`, `:281`). The newest thing a reader sees is therefore rev 10's headline carrying rev 10's
known-false claim about itself.

**Fix.** Edit `:4-5` to "Rev 10 applies six of the seven and claimed all seven; rev 11 applies the
seventh (G8-7, second site)", and add a REVISION 11 block above it.

---

## ADJUDICATIONS

The two legs disagreed on two gradings and covered four sites asymmetrically. Each is decided
explicitly below, against this document's own severity precedent rather than by splitting the
difference.

### §1. C10-1: Opus says BLOCKER, Fable says MAJOR. **Ruled MAJOR.**

This document has graded the annotate-do-not-apply class four times and the line through those
gradings is consistent: **a stale fact in binding or implementer-facing normative text is a blocker;
a stale fact in a log field is a major.**

- G6-1, a stale gate number in the binding `Blocked by` column across 12 of 21 rows: **blocker**.
- G6-2, A-D32's shutdown site corrected in a note and left wrong in the normative design cell:
  **blocker**.
- Gate 7's blocker, the A3 release banner saying "It ships after gate 5 passes it": **blocker**.
- G8-5, the OPEN field still naming a completed gate as the live blocker: **major**.

Every one of C10-1's nine sites is either in a log field (`:529`, `:591`, `:652`, `:660`, `:675`,
`:1137`) or is an explanatory clause attached to a rule that is itself sound (`:3008`, `:3936`,
`:4229`). **No site puts a false prescription in a binding cell.** The two sites that read as
instructions - `:594` "so do not" and `:652-654` "IT STANDS FOR THE NEXT GATE TOO" - are in the NEXT
field, which A-D33 itself declares "is a log and is expected to move" (`:400-401`).

Opus's strongest argument, that `:594` tells a cold reader not to dispatch the releasing gate, is
real but bounded by position: the ✅ discharge at `:323-335` sits ahead of all nine sites in reading
order and names gate 10 as running. Gate 7's blocker had the opposite geometry - the false claim came
first and the repair note four lines under it.

**The grade does not change the verdict.** A pass requires no blocker **and** no major, so
FIX-FIRST either way. Opus's blocker grading is recorded as a reasoned dissent, not an error.

### §2. `:3008` as an aggravator: Opus counts A-D33's binding cell among the falsified instrument sites; Fable's axis (d) explicitly clears it. **Split: the site stands, the aggravator does not.**

Fable checked axis (d) and concluded "the two instrument mentions in binding cells are D252's
conditional rule, which a verdict cannot falsify". Read in place, both are right about different
clauses of one sentence. The **rule** is conditional ("a two-model council when two models are
available, and a SINGLE strong leg at `max` when they are not") and no verdict falsifies it - and
gate 10 satisfies its preferred branch by running as a council. The **justification** attached to it
("Gates 7 and 8 both ran single-leg, because Codex is dead on this machine and the Opus subagent path
is quota-exhausted until 2026-08-19") is present tense and is false today.

So: the sentence is stale and belongs on C10-1's site list, and Opus's stronger claim - that A-D33
itself makes a gate 10 pass contestable on the instrument - **does not hold**, because the
prescription is conditional and is met. The release-contesting defect in that cell is the **scope**
clause, C10-2, which both legs found.

### §3. C10-10: Opus says MAJOR. **Ruled MINOR.**

The finding is confirmed and the historical-record refutation was measured and killed (see C10-10).
The grade comes down instead: this document's precedent for a wrong count, ordinal or attribution in
narrative commentary is uniformly **minor** - G8-2 ("third major" for fourth), G9-2 ("two consecutive
gates" enumerating three), gate 7's "48%" wearing the refuted share's label. No binding cell, no
schedule row and no implementer-facing instruction is affected, and no reader is misled about the
state of the plan, only about which revision reached it: all seven of gate 8's findings **are**
applied at HEAD. The position argument is genuine and is why this is a finding at all, but position
alone does not move an attribution error into the class that blocks a release.

### §4. Coverage asymmetries, resolved by union rather than by preference.

- `:3936` ("the Docker daemon is down"): **Fable only.** Measured here - `docker info` returns server
  **29.6.1**, and the plan's own `:449-453` says the daemon was down *at dispatch* and Docker Desktop
  was started in the same turn. Fable's site is correct and Opus missed it. **Carried.**
- `:4228-4234` ("the state this machine has been in since gate 7"): **Opus only.** Fable examined
  this site for G8-6 application and correctly found G8-6 applied; it was answering a different
  question and did not read the trailing clause. Opus's site is correct. **Carried.**
- `:507` (fabricated quotation): **Fable only.** Verified against the partial read whole.
  **Carried.**
- `:599` / `:896` / `:624`: **Opus only.** All three verified against the file. **Carried.**

This is the council doing what it exists to do: the union of the two legs' site lists for C10-1 is
**nine**, where the better-covered single leg found seven.

---

## CITATION CORRECTIONS CARRIED FROM THE LEGS

Every anchor in this report was re-resolved with `git show <sha>:tasks/book-persistence-plan.md`
before being carried forward. Four leg citations needed correcting. In each case the **finding
survives and only the citation moves**, which is this document's own repeated lesson.

| Leg | As written | Measured | Effect |
|---|---|---|---|
| Opus | `812e3f2:3370` is "an A2 red-test line about `mid_tick` and coarse frames" | `:3370` is the POC D10 render-rule line; the `mid_tick` clause is `:3368` | same bullet block; Fable's description is the accurate one |
| Opus | schedule table at `:4461-4484` | header `:4461-4462`, rows `:4463-4483` | Fable's `:4463-4483` is the precise row range |
| Opus | "no `src/booksmart/heatmap/` exists" | `column.py` exists at HEAD (`7986f67`) | frame note stale; it is A1, released row 3p, so the premise holds |
| Fable | F1 cites `:594-596` and `:675-676` | the sentences run `:591-595` and `:673-677` | one-line framing difference, no substantive change |

---

## WHAT BOTH LEGS VERIFIED CLEAN, AND WHAT I RE-CHECKED

Recorded so a later reader knows these were tested rather than skipped. Where both legs checked the
same thing independently and agreed, that is noted, because agreement between two blind legs is the
strongest evidence this gate produces.

- **Composition is untouched. [both legs, re-measured here]** Last delta hunk `@@ -3896,3 +4228,7 @@`;
  schedule rows `:4463-4483` unmodified; all 21 rows intact; every contested row's `Blocked by` cell
  carries "the releasing gate (A-D33)"; the 7/7w mutex intact; no binding cell names a gate NUMBER.
- **A4 step 2's redesigned bound test is correct and the plan's record of it is faithful. [both
  legs]** The Opus leg wrote and ran both arms independently at the real constants on Python 3.12.10:
  un-mutated **5.02 s PASSED**, mutated **15.00 s FAILED on the elapsed-time assertion**, identical to
  D253. The Fable leg reached the same conclusion by independent CPython analysis of
  `Task.cancel()` -> `_fut_waiter.cancel()` on both the 3.12 timeout path and the 3.11
  `return fut.result()` tail, and confirmed `pyproject.toml` carries no `pytest-timeout`. **Two
  models, two methods, one answer: the guard is load-bearing and rev 10's redesign holds.** Nothing
  in this verdict contests it.
- **Gate 8's seven findings are ALL applied, per site. [both legs, agreeing site by site]** G8-1 both
  sites; G8-2; G8-3 both sites; G8-4; G8-5 (applied - but the field re-broke on a *different* fact,
  C10-1); G8-6 both sites; G8-7 both sites, the second applied at rev 11. Rev 11's claim to have
  cleared the seventh is **TRUE**; C10-3 is a defect in the record of that fix, not in the fix.
  Verified here that "committed inside an annotation about a gate blocker" occurs **exactly twice**
  in `812e3f2` (`:51` and `:3393`), both in gate 8's corrected form, so there is no third site.
- **The sweep axis is CLEAN this time. [Fable ran it multiline and independently; Opus concurs]**
  Fable swept release-verbs against gate-numbers in both directions, "wait on", "after/until/once
  gate N", the alias classes and all four known escape mechanisms, after first establishing that a
  blockquote `> ` prefix defeats even multiline `\s+` patterns. Every hit classifies as quoted
  history, prohibition, negation, narrative or pointer form. **Both of the document's sweep claims
  are true.** Note the shape of the result: the sweep the document *claims* is clean, and the sweep
  it did not think to run - for its own retired D-H sentences - is C10-1.
- **A-D33's "the bar is not lowered" claim is TRUE. [both legs, checked against the gate reports]**
  Gate 5 (2 blockers), gate 6 (3 blockers), gate 7 (1 blocker) and gate 8 (3 majors) all fail
  no-blocker-and-no-major. D252 is not fitted to pass anything that has run.
- **D252 and D253 exist and D252 is faithful to A-D33.** `docs/work-inventory.md:295-296`.
- **`.gitignore` un-ignores all three gate 10 paths**, `:167-169`, verified.
- **`ac7017a` in the DID-IT-LAND probe exists and is an ancestor.** [Fable]
- **The "SIX gates running" idiom is not a miscount** [gate 9's own refutation, re-confirmed by both
  legs] and the carry-list ordinals at `:681-683` are consistent: the preamble dates each item to the
  gate that *motivated* it and each item header to the gate it was *added at* (item 4 "ADDED AT GATE
  7" against "the fourth is what gate 6 added"; item 5 "ADDED AT GATE 8" against "the fifth is what
  gate 7 added"; item 6 "NEW AT GATE 9" against "the sixth is what gate 8 forced"). The offset is
  uniform across all three. **Refuted as a finding.**
- **`:68-69` and `:3948-3952` "a shutdown that can hang forever" both survive legitimately.** [both
  legs refuted this independently] `:68-69` sits inside the dated REVISION 9 header block; `:3952` is
  a true conditional ("Without it ... so a shutdown that can hang forever passes both arms above").
- **A3 and A4 have not started.** No `0035_*` migration, no `sampler.py`, no `ColumnSampler` in
  `src/`, `heatmap_columns` absent from `config.py`. The only heatmap code at HEAD is A1's codec.

**Observations, not findings** (both legs agreed these do not grade): a stray unpaired `**` after
"three majors.**" in A-D33's cell, cosmetic; and the fifteen-versus-fourteen arithmetic gap in gate
8's own cull, which is that report's bookkeeping faithfully quoted, not a plan defect.

---

## OPEN QUESTIONS

Carried from the Opus leg, unresolved by consolidation, and none of them changes this verdict.

1. **Is the release effective on the verdict, or on the revision that clears the verdict's minors?**
   A-D33 says minors "are recorded and cleared in the revision that follows, and do not re-gate", and
   nothing sequences implementation against that clearing revision. On this plan the minors have all
   been bookkeeping, so the hazard is theoretical - but four of this gate's ten findings are wrong or
   contradictory **citations**, and A3 step 8's implementer follows citations. Worth one clause
   either way.
2. **Does A-D33's "two models are available" test have a decider?** The cell branches on a fact about
   the world at dispatch time. Gate 10 resolved it by operator statement, which is fine, but the cell
   names neither who decides nor what evidence counts - and C10-1 is nine sites of evidence for how
   badly that class of fact ages in this file.
3. **The blocker/major/minor scale is nowhere defined in this plan.** Every gate has graded by its own
   judgment. That was harmless while "passes" was undefined; since D252 it is what the release turns
   on, and §1 and §3 above are two live examples of the same finding grading differently between two
   competent legs.

---

## VERDICT

# FIX-FIRST

**0 blockers. 2 majors. 8 minors.**

**A3 to A7 are NOT RELEASED. They stay CONTESTED.**

Under A-D33 as amended by D252, a gate passes when it returns **no blocker and no major**. This gate
returns two majors, so the pass condition is not met, and migration 0035 against the live Timescale
volume is not authorised by this verdict.

**Both legs reached FIX-FIRST independently and blind, and both reached it on the same two
mechanisms**: a correction applied at one site and left standing at the others (C10-1), and a binding
cell prescribing a scope the releasing gate does not run (C10-2). The consolidation did not have to
adjudicate the verdict - only its severities.

**The two sentences to carry into rev 12.**

1. The defect that has now been positive at five consecutive gates changed shape again. It is no
   longer "the correction was annotated instead of applied"; it is "**the correction was applied at
   one instance of a claim the document repeats nine times**". The sweep that catches it is not a
   better pattern list - `no gate can`, `fails identically`, `2026-08-19` and `daemon is down` would
   each have caught it - it is the discipline of grepping for the **retired string** after every
   correction and requiring zero live hits, which is exactly what `:522-524` claims rev 11 did.
2. Both majors are sentence-level repairs. Neither touches a schedule row, a dependency, a mutex, a
   red test or any deliverable content. **The design is not what failed here; the document's
   bookkeeping about its own state is, for the sixth gate running.**

# Gate 11, consolidated council verdict: `tasks/book-persistence-plan.md` revision 12

```
STATUS: complete
LAST UPDATED: everything below is written. All six leg findings re-derived
              against a351dc3, all anchors re-resolved, severity adjudicated,
              design axis independently re-measured, gate 10's prescribed sweep
              re-run. This status flip is the final edit of the run.
SHAPE: FULL TWO-MODEL COUNCIL. Opus max and Fable max, dispatched in PARALLEL
       and therefore blind by construction in both directions, then this
       adversarial Opus max consolidation. Both legs ran to completion. Neither
       failed, neither was re-run, neither was partial. This is NOT a
       single-leg gate and must not be cited as one.
LEGS: opus  (max): docs/book-persistence-plan-gate-11-opus-leg.md, 349 lines,
              read in full BEFORE any verification. Returned FIX-FIRST, 0B/1M/1m.
      fable (max): docs/book-persistence-plan-gate-11-fable-leg.md, 194 lines,
              read in full BEFORE any verification. Returned PASS, 0B/0M/4m.
      No scratch path: both legs wrote directly to the paths above, and neither
      was edited by this consolidation.
      ⚠️ ARTIFACT AT RISK, RAISED AS AN INCIDENT AND NOT AS A SCHEDULE ITEM:
      what is COMMITTED at both leg paths is only each leg's SKELETON ("STATUS:
      in progress ... nothing investigated yet"). Both FINISHED reviews - 344
      and 189 net inserted lines - exist ONLY IN THE WORKING TREE, as ` M`.
      A `git checkout`, a `git clean` or a stash on this shared tree reverts a
      whole model leg to an empty scaffold, and two sessions share this tree.
      COMMIT BOTH LEG FILES AND THIS REPORT BEFORE ACTING ON ANY FINDING.
SUBJECT: tasks/book-persistence-plan.md at a351dc3, blob 0b8b6399, 4,648 lines.
         Working copy proved BYTE-IDENTICAL to a351dc3 (`git diff --quiet`), so
         every citation below resolves both in place and via
         `git show a351dc3:tasks/book-persistence-plan.md`.
CONFIRMED: G11-A [MAJOR], G11-B, G11-C, G11-D [MINOR].
OUTSTANDING: nothing.
VERDICT: FIX-FIRST. 0 blockers, 1 major, 3 minors. A3 to A7 NOT released.
```

## The operator's question, answered first and in one sentence

**The design is sound; this is the seventh consecutive gate to find bookkeeping defects and no
design defect, and I re-measured the design myself rather than inheriting either leg's word for it.**

Independently verified at `a351dc3`, not carried from a leg: the implementation schedule table is
**byte-identical** to rev 11 (24 table lines, `:4608-4631` against `:4461-4484`); migration 0035
(row **7m**, the irreversible operation against the live Timescale volume) is `Blocked by: step 7h`,
and row **7h** is A3 step 5, the red harness commit that adds `Assert-0035Applied`, so red-before-green
is enforced by the table and not by prose; row **7g** is `Blocked by: step 7m`; all seven contested
rows (7, 7w, 7h, 9, 10, 11, 12) carry **the releasing gate (A-D33)** and no binding cell names a gate
number; the 7w mutex still carries the measured collision set `{src/booksmart/main.py,
src/booksmart/config.py}` with the C2-failure vacancy stated. Against the repo today: `alembic/versions/`
ends at `0034_svi_composition_buy_pct.py` with no 0035, so `down_revision = "0034"` holds;
`tests/monitoring/` is absent and `tests/heatmap/` is present, as A3 step 4 and A1/A2 claim.

Both legs reached that conclusion by different routes and so did I. **A3 to A7 are implementable as
written.** What fails is, again, the document's description of itself.

---

## VERDICT

# FIX-FIRST. 0 blockers, 1 major, 3 minors.

**A3 to A7 are NOT released.** Under A-D33 as amended by D252, a pass is no blocker **and** no major.
One major stands, so this gate does not release the phase whose step 8 runs migration 0035 against
the live volume.

**Both council legs ran.** Opus `max` and Fable `max`, parallel and blind, both complete. The legs
**disagreed on the verdict** (Opus FIX-FIRST, Fable PASS) and the disagreement reduces to a single
severity call on one finding, adjudicated in full below.

---

## CULL, with the arithmetic

| Stage | Count |
|---|---|
| Opus leg, raw candidates | 14 |
| Opus leg, survived its own cull | **2** (12 refuted in-leg) |
| Fable leg, raw candidates | 10 |
| Fable leg, survived its own cull | **4** (6 refuted or verified-true in-leg) |
| **Arriving at consolidation** | **6** |
| Removed by dedupe | **2** (Fable F1 and F2 are two limbs of Opus G11-1) |
| **Distinct** | **4** |
| Refuted at consolidation | **0** |
| **Verified** | **4** (1 major, 3 minors) |

**24 raw across both legs → 6 into consolidation → 4 distinct → 4 verified, 0 refuted.**

**Nothing was refuted at consolidation, and that needs saying plainly rather than glossed.** Both legs
culled hard on their own (24 down to 6), so what reached me was pre-filtered. I attacked all six
against the blob and all six survived on substance. What I did find:

- **One sub-claim inside the major is wrong and is corrected below** (Opus's "sends them away from the
  one place the findings live" - the file it points at is exactly where the pointer lives).
- **One site set is wider than either leg measured**, found only at consolidation: GATE is missing
  **four** returned gates, not one.
- **One item Fable refuted is genuinely marginal** and goes to open questions with my measurement,
  rather than into the verified list.

**Coverage union.** Opus alone found G11-B and the A-D33 assertion site. Fable alone found G11-C,
G11-D, and three of the seven assertion sites in the major (`:739-741`, `:933-935`, `:32`).
Consolidation added the GATE-incompleteness limb. **No single leg had the whole of any finding, and
the major's site list is 7 where the better-covered leg found 4.**

---

## FINDINGS

### G11-A [both] [MAJOR] `:389-393`, `:444-445`, `:486-487`, `:739-741`, `:933-935`, `:32`, `:3149` - revision 12's headline rule is asserted at seven sites in an exclusivity form the document falsifies at eight, and the field it declares the single home is missing four returned gates

**Attribution: BOTH.** Opus G11-1, graded **major**. Fable F1 + F2, graded **minor** each.
**Adjudicated MAJOR** - see ADJUDICATIONS §1. Fable's minor is recorded as reasoned dissent.

**The seven assertion sites, all re-derived at `a351dc3` and quoted verbatim.** Six are new in rev 12.

| Site | Text | Found by |
|---|---|---|
| `:389-392` STATUS | "🔧 ONE AUTHORITATIVE SITE PER FACT ... GATE carries every gate that has RETURNED, one entry each, and **is the only home for a verdict**" | opus |
| `:444-445` STATUS | "EVERY GATE THAT HAS RETURNED IS RECORDED ONCE, IN THE GATE FIELD BELOW, with its verdict, counts, shape, scope and report path. **This field does not repeat them (rev 12).**" | both |
| `:486-487` NEXT | "THE VERDICTS AND THEIR COUNTS ARE IN THE GATE FIELD, **once each**; this field carries only what to do next (rev 12)." | opus |
| `:739-741` GATE intro | "THIS FIELD IS THE ONLY HOME FOR A RETURNED GATE'S VERDICT (rev 12) ... **Nothing outside this field states a verdict, its counts, its shape or its report path.**" | fable |
| `:933-935` LAST UPDATED intro | "THIS FIELD IS THE ONLY HOME FOR THE PER-REVISION CHANGE LIST (rev 12). The header blocks ... **they do not repeat what is below.**" | fable |
| `:32` header | "**The revision header blocks carry a headline only**, because the per-revision change list has one home in `LAST UPDATED`." | fable |
| `:3149` **A-D33, a binding cell** | "... and **every returned gate's verdict against it is recorded once, in the STATUS block's GATE field.**" | opus |

**The eight falsifications, each re-derived.**

1. **`:385-386`, the STATUS field, 59 lines above its own "This field does not repeat them" at `:445`:**
   *"Gate 10 RAN IN FULL, as a two-model council, and returned FIX-FIRST: 0 blockers, 2 majors, 8
   minors."* That is the verdict, the counts and the shape, in the field that says it does not carry
   them.
2. **`:490` and `:493`, the NEXT field, three lines below its own "once each" at `:487`:** *"Gate 10
   returned FIX-FIRST on 2 majors and 8 minors"*, and *"gate 10 returned two"*.
3. **`:495`, the NEXT field, a third verdict:** *"THE NEXT ACTION ON C1: its own gate returned
   FIX-FIRST on two test-adequacy majors"*.
4. **`:459-464`, the RELEASE field - inside the STATUS block, and found only at consolidation:**
   *"Gate 4 rejected the contested scope on three blockers ... Gate 5 then ran and returned FIX-FIRST
   on this half; gate 6 ran over the rev 7 delta and returned FIX-FIRST again, on three blockers."*
   **Three more verdicts, one of them (gate 6) belonging to a gate that DOES have a GATE entry at
   `:832`, so that verdict has exactly two homes.**
5. **The revision header blocks each carry a full verdict package including the report path**, which
   is precisely what `:739-741` says nothing outside GATE does: `:3-7` (gate 10, "FIX-FIRST ... 2
   majors and 8 minors and no blocker ... `docs/book-persistence-plan-gate-10-review.md`"), `:71-75`
   (gate 8), `:110-113` (gate 7).
6. **`:1138`, LAST UPDATED:** *"FIX-FIRST, 0 blockers, 2 majors, 8 minors."*
7. **`:32` is falsified by the block it sits inside.** The REVISION 12 block runs `:3-60`, 58 lines,
   and `:35-57` is a per-revision change list ("The major that took nine edits rather than one",
   "C10-2 ...", "Eight minors, all bookkeeping ..."). `:933-935`'s "they do not repeat what is below"
   fails the same way: `:9-34` and `:939-946` are the same content twice. Only the REVISION 11 block
   at `:64-67` actually obeys the rule.
8. **GATE is not complete, and this is the limb neither leg measured.** The field `:739-932` holds
   **five** entries - gates 10 (`:742`), 9 (`:772`), 8 (`:794`), 7 (`:818`), 6 (`:832`). It has **no
   entry for gate 3, gate 4, gate 5, or the C1 gate**, all of which have returned and three of which
   have their verdicts stated in the RELEASE field instead. So "GATE carries every gate that has
   RETURNED, one entry each" (`:392`, restated at `:941`) is false by four, and `:29`'s "so a verdict
   now has exactly one home" is false for all four.

**The C1 limb, which is the one with a reader-facing consequence.** Measured over the whole blob:
`docs/book-persistence-c1-gate-1.md` occurs **zero** times in the plan. The GATE field has no C1
entry. Meanwhile `:495-496` instructs *"C1's tests are repaired before C1 step 4 is considered at
all"*. So a reader given that instruction has no in-plan route to what needs repairing.

⚠️ **Opus's reasoning for this limb overreaches and is corrected here.** Opus wrote that the plan's
pointer at `:481-482` ("the dispatch table in `docs/implementation-order-2026-08-15.md` is the
dispatch record only") *"sends them away from the one place the findings now live"*. Measured:
`docs/implementation-order-2026-08-15.md:23` carries the report **path** and the counts verbatim -
*"`docs/book-persistence-c1-gate-1.md` ... ✅ REPORTED. FIX-FIRST, 0 blockers / 2 majors / 5 minors.
Red `3544740`, green `bcf88f5`. C# baseline reproduced at 211/0/0 before any edit; suite green at
215."* So the file the plan points at is exactly where the pointer lives, and the route works if
followed. The characterisation understates that file; it does not create a dead end. **The finding
survives; the "sends them away" reasoning does not.** The plan's `:495` description of the C1 verdict
is itself accurate: `docs/book-persistence-c1-gate-1.md` confirms *"FIX-FIRST. No blocker. Two
majors, both test-adequacy on the live market-data path."*

**The steelman, tested and survived.** Rev 12 scopes its outside-the-block rule to the **present
tense** (`:393-395`) and `:15-17` explicitly licenses HISTORY plus a pointer. Grant that in full: it
exempts the revision headers and LAST UPDATED from the *general* rule. It does **not** rescue any of
the seven sentences above, because each is unconditional and each is a claim about **statements**,
not about state - "nothing outside this field **states**", "**does not repeat**", "**headline only**",
"**once each**". Fable tested a home-versus-mention reading and reached the same place: it saves
`:29` and `:528`, and it cannot save those four. The weak form of the rule is what the document
implements and it is sound; the strong form is what it asserts and it is false.

**Why it is a MAJOR and not a minor** - the full argument is in ADJUDICATIONS §1.

**Why it is not a BLOCKER.** It misdirects no implementer of A3 to A7. The release condition itself
is correct and **consistent at all seven of its sites** (`:92`, `:420`, `:492`, `:537`, `:567`,
`:1148`, `:3149`, all reading "no blocker and no major"). Every copy of gate 10's verdict agrees with
every other. Per the settled discriminator, a wrong binding *instruction* is a blocker; this is a
wrong binding *description*, and gate 10's own §2 ruled exactly this shape non-release-contesting.

**Suggested fix, and the bulk of it is subtraction, so it cannot feed the revision loop.**
Delete the exclusivity clauses at `:392` ("is the only home for a verdict"), `:445` ("This field does
not repeat them"), `:486-487` ("once each"), `:740-741` ("Nothing outside this field states ..."),
`:934-935` ("they do not repeat what is below"), `:32` ("carry a headline only"), and the trailing
clause of A-D33 at `:3149`. The restatements themselves are useful and should stay; the claim that
they do not exist is what is wrong. If a rule is wanted, state the weak form the document actually
implements, which `:15-17` already words correctly. **Then make two additions, and only two:** a GATE
entry for the C1 gate carrying `docs/book-persistence-c1-gate-1.md` and its two majors, and either
GATE entries for gates 3, 4 and 5 or an explicit sentence at `:739` scoping the field to gate 6
onward.

---

### G11-B [opus] [MINOR] `:87-88` and `:802-803` - two live present-perfect claims that an instrument "has not existed since gate 7"

`:87-88`, REVISION 10 header block: *"🛑 **A-D33 prescribed an instrument that has not existed since
gate 7, and rev 10 rules it as D252**"*. `:802-803`, GATE field, gate 8 entry: *"G8-6, A-D33
prescribed an instrument that has not existed since gate 7, now ruled as D252."*

**False today.** The instrument A-D33 prescribed is the two-model council, and gate 10 ran as one on
2026-08-16, which `:398-400` records. Both sentences are assertions, not quotations.

**Measured provenance:** the string occurs **twice at rev 11 and twice at rev 12** - unchanged. Neither
site is on gate 10's nine-site C10-1 list, so these are survivors of that sweep, on the same string
shape rev 12 retired at `:4378-4381` in this very revision. They also falsify `:398`'s *"✅
INSTRUMENTS, AND THIS IS THE ONLY SITE IN THE DOCUMENT THAT STATES THEM"*, which makes this G11-A's
family rather than an independent defect.

**Minor, and I tested the case for major.** The C10-1 precedent would pull this up, but the
discriminator holds: C10-1's sites were claims about **today**, in fields a dispatcher reads to decide
whether to dispatch, two of them imperative. These two are reports of **what gate 8 found**, in a
revision header block and in the GATE field's gate 8 record, both history by construction, and `:87`
is immediately contextualised in the past tense at `:88-91` ("while Codex was dead and the Opus
subagent path was on its weekly limit"). Nobody resolves today's instruments from either site, and
A-D33 at `:3149` instructs the reader in capitals to resolve them from the STATUS block instead.

**Suggested fix.** Past tense at both sites: *"an instrument that did not exist when gate 8 ran"*.

---

### G11-C [fable] [MINOR] `:528-529` - "Six of C10-1's nine stale sites were inside them" is false; the measured count is ONE

`:525-529` justifies the structural deletion: the four per-gate "HAS RETURNED" narrations plus the
closed gate 6 dispatch record are deleted, and *"Six of C10-1's nine stale sites were inside them,
which is the argument for the deletion rather than a rewrite."*

**Independently re-measured against the `ca4964b` blob, which is what gate 10 read.** Gate 10's nine
sites are `:529-533`, `:591-595`, `:652-654`, `:660-663`, `:673-677`, `:1137-1143`, `:3008`, `:3936`,
`:4228-4234`. The deleted structures end at `:585` and **`--- THE DISPATCH SPEC FOR THE RELEASING
GATE ---` begins at `:586`**. I read `:644-680` at rev 11 directly: `:652-654`, `:660-663` and
`:673-677` are the **AGENT field of that dispatch spec**, which rev 12 KEPT and rewrote. `:591-595`
is in the same kept spec. `:1137-1143` is in the kept OPEN field. `:3008`, `:3936` and `:4228-4234`
are in binding or design sections. **At most one site - `:529-533`, and only on the generous reading
that it belongs to the gate 9 narration - was inside the deleted structures.**

**The sentence defeats its own argument.** Four of the nine sites got exactly the rewrite it says was
not the chosen repair, and rev 12 says so itself sixty lines earlier at `:546-549`: *"The paragraph
this replaces said 'Re-running this spec fails identically, so do not'"*.

**Minor:** a wrong count in a log-field justification of a change I verified independently safe. This
document's precedent for a wrong count in narrative commentary is uniformly minor (gate 10 §3, citing
G8-2, G9-2 and gate 7's "48%").

**Suggested fix.** *"One of C10-1's nine stale sites was inside them; the rest sat in the dispatch
spec, in OPEN and in binding cells, and were repaired at the claim."*

---

### G11-D [fable] [MINOR] `:3149` - A-D33 says "Gate 10 then ran none of the three axes as written", contradicting the report it cites

The cell's three axes were (a) every section rev 5 and rev 6 changed, (b) the composition axis, (c)
whether the sweep itself is complete. **Gate 10 ran (c).** Its own GATE entry at `:742-744` records
the scope as *"the rev 10 and rev 11 delta then **the sweep axis** then applied-or-annotated over gate
8's seven then A-D33 as amended, with composition demoted to a falsification target"*, and C10-1 is
that sweep's product. The report the cell cites says it in terms:
`docs/book-persistence-plan-gate-10-review.md:152-153` reads *"**Two** of the cell's three axes are
not what the releasing gate ran."*

So "none" is wrong and "two" is right, in fresh rev 12 text, inside the binding cell, misdescribing
the gate report it names.

**Minor.** It is an explanatory clause in the cell's history tail, not the operative pointer; the
operative pointer ("THE SCOPE IS THE DISPATCH SPEC IN THE STATUS BLOCK'S NEXT FIELD, AS IT STANDS AT
THE MOMENT OF DISPATCH") is C10-2's fix and is correct. Gate 10's own §2 precedent puts an
explanatory clause attached to a sound rule outside the release-contesting class, and §3 puts a wrong
count in narrative uniformly at minor. Worst case is one wasted re-verification.

**Suggested fix.** *"Gate 10 then ran one of the three axes as written."*

---

## ADJUDICATIONS

### §1. G11-A: Opus says MAJOR, Fable says MINOR (twice, as F1 and F2). **Ruled MAJOR.**

This is the whole of the verdict disagreement. Fable's PASS and Opus's FIX-FIRST differ on nothing
else, and it is decided on this document's own precedent rather than by splitting the difference.

**The precedent line, as gate 10 stated it and as four gates before it applied it:** a stale fact in
**binding or implementer-facing normative text** is a blocker; a stale fact in a **log field** is a
major; a wrong **count, ordinal or attribution in narrative commentary** is uniformly a minor.
Worked instances: G6-1 (stale gate number in the binding `Blocked by` column) blocker; G6-2 (A-D32's
normative design cell) blocker; gate 7's A3 release banner blocker; **G8-5 (the OPEN field naming a
completed gate as the live blocker) major**; **C10-1 (nine present-tense sites in log fields) major**;
C10-10 (a wrong attribution about which revision applied what) minor.

**Fable's case for minor, stated at its strongest:** it misdirects no implementer, every copy of every
verdict is mutually consistent, no binding instruction is affected, and the defect is the document
describing itself - which is C10-10's class, and C10-10 was ruled minor.

**Why that fails, and it turns on one discriminator.** C10-10's error was about **history** - which
revision applied a fix. Gate 10 ruled it minor in those exact words: *"no reader is misled about the
state of the plan, only about which revision reached it."* G11-A's error is about **the present
structure of the document**, and specifically about whether the structural change that is the entire
declared purpose of revision 12 was delivered. Rev 12's own header calls it *"THE STRUCTURAL CHANGE,
AND IT IS WHY THIS IS A REVISION RATHER THAN A TWELFTH SWEEP"*. The STATUS block certifies that change
as achieved. It is achieved in substance and overclaimed in description, and the overclaim is what a
future maintainer would act on: someone who trusts "GATE is the only home for a verdict" updates GATE
and leaves five other sites stale, which is exactly the failure mode - *one fact, ten sites, stale in
nine* - the rule was written to stop.

**Three aggravators, each measured rather than argued.**

1. **It was false on the day it was written, not stale.** Every prior finding in this family was a fact
   that went stale as the world moved. This one was never true at any commit. Staleness is a
   maintenance failure; a false-on-arrival structural claim about one's own change is a verification
   failure by the author, and this document has now been burned six times by fresh text.
2. **Rev 12 increased the repetition of the exact fact whose single-siting it announces.** Measured:
   the string "0 blockers, 2 majors, 8 minors" occurs **once** at `509189d` (rev 12's parent) and
   **zero** times at `ca4964b` (the blob gate 10 read); at `a351dc3` it occurs **three** times
   (`:386`, `:745`, `:1138`), plus prose variants at `:3-4`, `:490`, `:493` and `:495`.
3. **It is C10-2's shape one gate later.** Gate 10 graded C10-2 a major on the reasoning that *"by
   re-asserting the three axes at the moment of amendment, rev 10 converted an inherited default into
   a fresh binding claim."* Rev 12 converted an aspiration into a fresh asserted rule that is false at
   seven sites.

**Why not a blocker, which is where Opus's parallel to C10-2 breaks.** Opus argued the A-D33 site makes
this C10-2's class. It does not, and gate 10's own ADJUDICATIONS §2 - decided on this same cell - is
why: C10-2 was release-contesting because the false clause **was the scope of the releasing gate**, so
a pass would have discharged a cell whose stated scope the gate did not run. G11-A's A-D33 clause is
bookkeeping description; a gate 11 pass would rest on "no blocker and no major", which is correct and
consistently stated at seven sites. The site stands, the aggravator does not. **No site puts a false
prescription in a binding cell.** That is what keeps this off the blocker line.

**Fable's minor is recorded as reasoned dissent, not as an error.** It is a defensible reading of
C10-10 and its two component findings were both correct and both independently verified.

### §2. Dedupe: Fable's F1 and F2 are limbs of Opus's G11-1, not separate findings.

F2 (the exclusivity overclaim) and F1 (C1 has no home) are the same false rule seen from two ends:
F2 is the rule being false, F1 is the field being incomplete. Opus's G11-1 carries both. Merging is
the honest call - reporting them separately would inflate the count of a single defect with a single
fix, which is the pattern this document keeps getting punished for. **The merge does not lose Fable's
coverage:** three of the seven assertion sites (`:739-741`, `:933-935`, `:32`) are Fable's alone and
are carried in full.

### §3. Coverage asymmetries, resolved by union.

- `:389-392`, `:486-487`, `:3149` (assertion sites): **Opus only.** All three re-derived and carried.
- `:739-741`, `:933-935`, `:32` (assertion sites): **Fable only.** All three re-derived and carried.
  `:739-741` is the strongest single site in the finding and Opus missed it.
- `:87-88` / `:802-803` (G11-B): **Opus only.** Carried.
- `:528-529` (G11-C) and `:3149`'s axis count (G11-D): **Fable only.** Both carried, G11-C
  independently re-measured against the `ca4964b` blob.
- `:459-464` (RELEASE field states three gates' verdicts) and the four missing GATE entries:
  **neither leg.** Found at consolidation, carried into G11-A.

---

## OPEN QUESTIONS

**`:27-28`'s "about 160 lines" for the deleted narrations.** The parenthetical scopes the figure to
"gates 6, 7, 8 and 9 ... with the closed gate 6 dispatch record". Measured at `ca4964b`: the gate 7
narration begins `:462`, gate 8 `:475`, gate 6 `:539`, the gate 6 dispatch record `:563`, and the
kept dispatch spec begins `:586`, so that set spans roughly `:462-585` **less** the ~10 kept lines at
`:529-538`, which is **~114 to 124 lines**, not ~160. Fable reached ~122 by its own route, and
declined to raise it as "ambiguous, not false", because LAST UPDATED at `:943-946` enumerates a
broader deletion set (adding the two spent dispatch records) under which ~161 is right.
**I side with Fable's refutation and record the measurement rather than the finding**: the sentence
has a defensible reading under which it is correct, and adding a fourth minor on a hedged size figure
would be the count-inflation this plan keeps being punished for. If the fixer is in that bullet
anyway for G11-C, correcting the figure to the narrow set costs one word.

Nothing else. Every other candidate from either leg was either verified or refuted against the blob.

---

## WHAT I VERIFIED, AND HOW

Mechanical gates were run and trusted over reasoning wherever one existed.

- **Subject pinned.** `git rev-parse a351dc3:tasks/book-persistence-plan.md` = `0b8b6399`, 4,648
  lines. `git diff --quiet a351dc3 -- tasks/book-persistence-plan.md` returns clean, so the working
  copy is byte-identical and citations resolve both ways. HEAD at consolidation was `d296e9f`.
- **Every anchor in both legs re-resolved** against the blob, dumped to a UTF-8 scratch file and read
  with `Read` (the Windows console decodes as cp1252 and this document carries emoji and en dashes;
  one Python probe crashed on exactly that and was rewritten to write UTF-8 and read back).
  **All 14 anchors carried forward resolved exactly as cited.** Gate 10 carried four wrong citations
  from its legs; gate 11 carried none. The two legs' minor range imprecisions (GATE ends `:932`, not
  `:931`) are immaterial and are not findings.
- **Gate 10's own prescribed sweep, re-run by me**, multiline and whitespace-collapsed, for all seven
  retired strings. Counts rev 11 → rev 12: `no gate can` 3→5, `fails identically` 4→5, `NO runnable
  instrument` 1→**0**, `2026-08-19` 6→2, `Not a council` 2→3, `quota-exhausted` 2→1, `daemon is down`
  1→3. **All 16 surviving hits read individually and every one is quotational**, each naming the
  retired text as retired: `:37`, `:40`, `:402`, `:547`, `:642`, `:706`, `:950`, `:952`, `:953`,
  `:955`, `:3149`, `:4078`. **Zero live hits.** ⚠️ Note for the next gate: several raw counts went
  **up**, because the document now quotes the retired text while recording the fix. A naive
  count-based sweep would misread that as a regression.
- **Axis (a) independently confirmed at 10/10.** Both legs cleared all ten of gate 10's findings per
  site by different methods, and my sweep reproduces the load-bearing one (C10-1, nine sites).
- **Schedule byte-identity** proved element-wise in Python between the rev 11 and rev 12 tail tables:
  `True`, 24 lines each.
- **Design axis re-measured from the blob, not inherited:** rows 7m/7h/7g read in full; all seven
  contested `Blocked by` cells read; the 7w mutex and collision set read.
- **Repo checks today:** `alembic/versions/` ends at `0034_svi_composition_buy_pct.py`, no 0035;
  `tests/monitoring/` absent, `tests/heatmap/` present.
- **Red-before-green commit ordering verified independently** by committer timestamp and ancestry, all
  three pairs Fable claimed: `3544740`→`bcf88f5`, `8ce2ea8`→`7986f67`, `798c2ed`→`c219afa`, and
  `3544740` confirmed an ancestor of `bcf88f5`.
- **Cross-document checks:** `docs/book-persistence-plan-gate-10-review.md` read for the severity
  precedent (§§1-4) and for the C10-1 site table and C10-2 reasoning;
  `docs/implementation-order-2026-08-15.md:23` read whole, which is what corrected Opus's C1 sub-claim;
  `docs/book-persistence-c1-gate-1.md` opened and its verdict confirmed against the plan's `:495`.

**What I could not check.** Nothing bearing on the verdict. The subject is a planning document, so
there is no build or suite whose result is evidence about it; the mechanical gates available are blob
diffs, byte-identity and string sweeps, and all three were run rather than reasoned about. I did not
re-run the A4 step 2 bound test (both arms, 5.02 s / 15.00 s) - it was run at D253 and independently
reproduced by both gate 10 legs, and rev 12 does not touch it.

---

## SHAPE STATEMENT, required by A-D33

This gate ran as a **full two-model council**: Opus `max` and Fable `max` as parallel blind legs,
followed by this adversarial Opus `max` consolidation which read both legs whole and attacked every
finding in both. **Both legs completed. Neither failed, neither was partial, neither was re-run.**
This is the second council in this plan's history after gate 10, and the legs are preserved unedited
at `docs/book-persistence-plan-gate-11-{opus,fable}-leg.md`.

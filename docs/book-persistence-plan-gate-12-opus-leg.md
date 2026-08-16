# Gate 12 - Opus leg (blind)

Subject: `tasks/book-persistence-plan.md` revision 13, at `d2304d2`, blob `44bf55be`, 4,872 lines.
Working copy proved BYTE-IDENTICAL to `d2304d2` (`git diff --quiet d2304d2 -- tasks/book-persistence-plan.md`
returns clean), so every citation resolves both in place and via `git show d2304d2:...`.

Role: ONE LEG of a two-model council. A Fable leg reviews the same revision in parallel.
This file is the Opus leg's raw output. Consolidation is a separate step, not this file's job.

```
STATUS: complete
LAST UPDATED: everything below is written. All four axes run, all sixteen candidates adjudicated,
              cull stated, verdict written. This status flip is the final edit of the run.
SHAPE: ONE LEG of a two-model council. Opus at max. A Fable leg ran in parallel and was never
       looked at; this leg is blind by construction. NOT a consolidated gate verdict.
LEGS: opus: this file, complete. fable: dispatched by the caller in parallel, not visible here.
CONFIRMED: F1 [MAJOR], F2 [MAJOR], F3 [MINOR], F4 [MINOR].
REFUTED: twelve, each with the measurement, in the REFUTED section.
OUTSTANDING: nothing.
VERDICT: FIX-FIRST. 0 blockers, 2 majors, 2 minors. A3 to A7 NOT released by this leg.
```

---

## The operator's question, answered first and in one sentence

**The design is sound and A3 to A7 are implementable exactly as written; I re-measured that against
the repository rather than inheriting it from any earlier gate, and every anchor those phases rest on
resolves exactly as the plan states it.** This is the eighth consecutive gate to find no design
defect. What fails, again, is the document's description of itself - but this time one of the two
findings is not inert bookkeeping: it is a false structural rule that governs the single action that
follows a passing gate.

---

## VERDICT

# FIX-FIRST. 0 blockers, 2 majors, 2 minors.

Under A-D33 as amended by D252, a pass is no blocker **and** no major. Two majors stand.

**This is one leg of a council, not a council verdict.** A Fable leg ran in parallel on the same
revision and this leg never saw it. Do not cite this file as a gate verdict.

## CULL

**16 raw candidates -> 4 verified, 12 refuted.**

That ratio is the point of the run. Twelve candidates died against a command, including three that
looked like findings until the document's own reconciliation was read, and one where **the previous
gate was wrong and revision 13 was right**.

---

## AXIS (a): did rev 13 clear every gate 11 finding, PER SITE? YES - 4/4 findings, 9/9 sites.

### G11-A [MAJOR] - seven assertion sites, each checked independently

Multiline sweep (`re.finditer`, `re.S`, UTF-8, whole file) over every retired exclusivity string,
counts rev 12 -> rev 13, **every rev 13 hit opened and classified** rather than counted:

| Retired string | rev 12 | rev 13 | rev 13 hits |
|---|---|---|---|
| `only home for a verdict` | 2 | 5 | `:12`, `:70`, `:446`, `:828`, `:1103` - all quotational |
| `does not repeat them` | 1 | 4 | `:13`, `:447`, `:504`, `:1103` - all quotational |
| `once each` | 1 | 4 | `:13`, `:447`, `:545`, `:1104` - all quotational |
| `Nothing outside this field states` | 1 | 4 | `:13`, `:447`, `:828`, `:1105` - all quotational |
| `do not repeat what is below` | 1 | 4 | `:14`, `:448`, `:1095`, `:1106` - all quotational |
| `carry a headline only` | 1 | 3 | `:14`, `:448`, `:1107` - all quotational |
| `recorded once, in the STATUS` | 1 | **0** | gone |
| `ONLY SITE IN THE DOCUMENT THAT STATES` | 1 | **0** | gone |

**Zero live hits.** Every survivor names the string as retired. The raw counts rising is exactly the
reading trap rev 13 itself added as carry-item 2's gate 11 lesson at `:789-796`, and it is correct:
a count-based sweep would misread this as a regression.

The seven replacement sites, read in place:

1. `:440` STATUS structural rule - exclusivity clause gone.
2. `:502-505` STATUS - "Take a verdict from there rather than from this field", annotated.
3. `:545-547` NEXT - "TAKE A VERDICT FROM THE GATE FIELD RATHER THAN FROM THIS ONE".
4. `:826-833` GATE intro - "this is the field a verdict is CORRECTED in ... Several still do and that
   is allowed, because those are history and history is quotable."
5. `:1092-1098` LAST UPDATED intro - "The overlap is deliberate and is kept; the claim that there is
   none is what is deleted."
6. REVISION 12 header block - the sentence **deleted**, confirmed in the diff.
7. A-D33 - `once, ` removed, proved mechanically below.

**Both GATE additions present**: gate 11 at `:834-883`, the C1 gate at `:884-900`.

### Rev 13's REFUTATION of the consolidation's eighth limb - VERIFIED CORRECT

Gate 11 claimed GATE "has no entry for gate 3, gate 4, gate 5, or the C1 gate", false by four.

```
$ git show a351dc3:tasks/book-persistence-plan.md | grep -n "Council gate"
849:  Council gate 5 ...   862:  Council gate 1 ...   864:  Council gate 2 ...
870:  Council gate 3 ...   916:  Council gate 4 ...
```

GATE spanned `:739-932` at rev 12, so all five sit inside it; the field held **ten** entries.
**Rev 13 is right and gate 11 was wrong by three.** The refutation is recorded at `:874-882`, inside
the gate 11 entry, where a reader of the finding meets it. Correct site, correctly reasoned.

### G11-B [MINOR] - cleared at BOTH sites
`:134` and `:961`, both now "an instrument that **did not exist when gate 8 ran**". The second is the
line-break straddler. Remaining old-string hits at `:39`, `:858` are quotational; `:3289` is
unrelated design prose about the weekend book freeze.

### G11-C [MINOR] - cleared at the claim
`:588-591`: "**One** of C10-1's nine stale sites was inside them; the rest sat in the dispatch spec,
in OPEN and in binding cells, and were repaired at the claim."

### G11-D [MINOR] - cleared at the claim
`:3373`, inside A-D33: "Gate 10 then ran **one** of the three axes as written."

---

## AXIS (b): did the structural change break anything? NO.

**The rev 13 diff touches nothing below `:3149` except the A-D33 cell.** Hunk ranges from
`git diff -U0 a351dc3..d2304d2`: every hunk lies in the header blocks (`:2-134`) or the STATUS block
(`:385-1358` in rev 12 coordinates), plus one at `:3149`. The entire phase-specification region -
C0 to C3, A0 to A7, Risks, Ordering, the schedule - is byte-untouched.

**Schedule table byte-identical three ways**, extracted programmatically:
```
rev11 24 table lines | rev12 24 | rev13 24
rev11 vs rev12: True   rev12 vs rev13: True   rev11 vs rev13: True
```

**All 54 decision rows survive; exactly one changed.**
```
rev12 decision rows 54 distinct 54    rev13 decision rows 54 distinct 54
missing in rev13: []    added in rev13: []    changed rows: ['A-D33']
```
A-D1..A-D34, C-D1..C-D13, BL1..BL7 all present. A-D33's change, by `difflib.SequenceMatcher` over the
5,766 / 5,759 character cells:
```
delete | OLD: 'n'      -> "none of the three axes" becomes "one of the three axes"
delete | OLD: 'once, ' -> "recorded once, in the STATUS block's GATE field" becomes "recorded in ..."
```
The document's claim at `:1148-1149` is *"One binding cell was edited, A-D33's, at two words"*.
**That self-claim is exactly and mechanically true**, which is worth saying because self-claims are
what this document keeps getting wrong.

**Pointers resolve; none points at nothing.** `:524-527` (RELEASE -> GATE) resolves to Council gate 5
at `:1008` and Gate 6 at `:991`. `:543-547` (NEXT -> GATE) resolves to gate 10 `:901`, gate 11 `:834`,
C1 `:884`. `:555-556` resolves to `:884`.

**No live release condition names a gate number.** Four multiline patterns
(`(ships|passes|released)[^.]{0,60}gate \d`, `gate \d[^.]{0,40}(passes|releases) (it|them|this)`,
`after gate \d`, `waits on gate \d`); every hit opened; all quotational, each naming the retired
phrasing as history. The G6-1 and gate 7 blocker class is dead.

---

## AXIS (c): IS THE PLAN RELEASABLE ON ITS OWN TERMS? The design, yes.

**Every step of every contested phase carries a verify**, counted with correct section boundaries:

```
A3  9 steps  9 verify  5 red  4 mutation blocks
A4  7 steps  8 verify  1 red  5
A5  3 steps  3 verify  1 red  1
A6  2 steps  1 verify  1 red  1   <- see F4
A7  3 steps  1 verify  1 red  0   <- see F4
```

**Migration 0035 is ordered correctly against the harness assertion that pins it.** Row `7m` is
`| 7m | **A3 step 8**, migration 0035 ... | CONTESTED | xhigh | step 7h |`, and row `7h` is A3 step 5,
the harness commit that adds `Assert-0035Applied`. **Red-before-green is enforced by the table, not by
prose.** Row `7g` (A3 step 9, the harness run) is blocked by `7m`. Seven contested rows carry
"**the releasing gate (A-D33)**"; `7m`, `7g`, `9a`, `9b`, `9w` inherit it through their predecessors.

**Dependencies and mutex are named.** Four binding links at `:4754-4777`; the file collision set
`{src/booksmart/main.py, src/booksmart/config.py}` at `:4787`; the mutex in one sentence at `:4798`
("A3 steps 6 and 7 and C3's Python steps do not run concurrently"); schedule semantics at `:4747`
("`Blocked by` binds, `Order` is display").

**Every repository anchor A3's red tests rest on, verified exact.** This is the check that decides
whether those tests go red for the stated reason:

| Plan's claim | Measured |
|---|---|
| `down_revision = "0034"`, 0034 is head | `alembic/versions/` ends at `0034_svi_composition_buy_pct.py`; no 0035 |
| A3 step 4 "the directory does not exist and this step creates it" | `tests/monitoring` absent |
| `tests/heatmap` exists (A1/A2) | present |
| `_retention_policy_targets` "returns twelve" | `main.py:1086-1106` returns **exactly 12**, and the twelve names match the plan's enumeration one for one |
| `_HYPERTABLE_SIZE_TABLES` "holds exactly eight" at `:271-280` | `monitoring/service.py:271-280`, **8** entries |
| `tests/test_monitoring.py:1242` asserts the count | `:1238 size_keys = [` / `:1242 assert len(size_keys) == 8` |
| "the other eleven `retention_*_days` fields at `:535` and `:541-550`" | `config.py:535` + `:541-550` = **11** |
| `_TABLES` at `batch_writer.py:76` | present |
| `MbpSnapshotModel` at `core/models.py:389-396` | `:389` |
| `PREEXISTING_MIGRATION_TABLES` at `test_core_postgres_migration.py:11-30` | `:11` |

**Ten for ten.** A plan whose anchors survive this at the eighth gate is implementable.

---

## FINDINGS

### F1 [opus] [MAJOR] `:826` and `:502-503` - the C3 gate has returned and has no GATE entry, so the completeness claim rev 13 rewrote to fix G11-A is false by one on the day it was written

**The claim, at two sites, both fresh rev 13 text.**

- `:826-827` GATE intro: *"**EVERY GATE THAT HAS RETURNED HAS ONE ENTRY HERE**, and this is the field
  a verdict is CORRECTED in."*
- `:502-503` STATUS: *"**EVERY GATE THAT HAS RETURNED HAS ONE ENTRY IN THE GATE FIELD BELOW**, with
  its verdict, counts, shape, scope and report path."*

**The falsification, by enumeration rather than by reading the field.** GATE holds twelve entries:

```
:834 Gate 11   :884 C1 gate 1   :901 Gate 10   :931 Gate 9    :953 Gate 8   :977 Gate 7
:991 Gate 6    :1008 Council gate 5   :1021 Council gate 1   :1023 Council gate 2
:1029 Council gate 3   :1075 Council gate 4
```

The thirteenth returned gate is `docs/book-persistence-c3-gate-1.md`, and the plan does not mention
it anywhere:

```
$ grep -n "c3-gate\|C3 gate" tasks/book-persistence-plan.md      (no output)
$ grep -n "c1-gate" tasks/book-persistence-plan.md               555, 886, 1112
$ git ls-files | grep book-persistence                           ... c3-gate-1.md is TRACKED
```

It is a gate **on this plan**, by its own header: *"# Book persistence, C3 steps 8 and 9 (schedule
row 4) - final gate 1"* and *"**Spec.** `tasks/book-persistence-plan.md`, `### C3. Python side, live
rollout`, steps 8 and 9, with C-D7, C-D8 and C's success criterion 5"*. It has **returned**:
*"**FIX-FIRST.** One major, nine minors, no blocker"*, *"Cull: 16 raw -> 10 verified, 6 refuted"*,
`CONFIRMED: C3-1 ... C3-10`, five refutations tabulated, fifteen mutations applied and reverted, and
`OUTSTANDING: nothing. Verdict below is final for this leg.`

**Why the scope objection fails, and I raised it against myself first.** The obvious defence is that
GATE means plan-level review gates and not phase gates. **Rev 13 is what closes that door**: rev 13
itself put the C1 gate into GATE at `:884-900`, and the C1 gate is a phase gate on schedule row 3.
Having admitted phase gates to the field, the field's completeness claim ranges over them. The C3
gate is the same kind of object, one schedule row later.

**This is not a re-raise of G11-A's C1 limb; it is the check G11-A prescribed and rev 13 did not run.**
Rev 13 wrote the method down, at `:27-30`:

> "➕ **The finding's second limb is an ABSENCE, and absences are what a sweep cannot find.** ...
> **A completeness claim about a field is checked by enumerating what SHOULD be in it, never by
> reading what is.**"

That sentence is right. It was applied to the one gate gate 11 named and to nothing else.

**The reader-facing consequence, and it is larger than C1's.** Row 4 is `C3 steps 8 and 9`, RELEASED,
and it has landed (`:581-583` lists `798c2ed` red, `c219afa`, `7f00e30`, `b5c9be3`). Schedule row 6b
is `| 6b | **A2**, the sampler and the rollup | **RELEASED**, amended | high | steps 3p, 4 |`, so
**A2 is blocked by row 4**, and `:4756-4758` states it in prose: *"A2 depends on C3 steps 8 and 9.
The sampler reads `OrderBook.seed_state()` ... This is the only hard code dependency between the
parts."* The gate over row 4 returned FIX-FIRST on a major, C3-1, whose subject is that three of the
five implemented triggers have no test. The C3 report's own last line closes the circuit: *"The
`_seeded` flag has no production reader yet in either part ... That arrives at step 11 and in A2."*
So A2 is the first consumer of exactly what that gate found untested.

The plan records row 4 as landed red-first and records nothing else, while carrying an explicit
instruction for the C1 gate's majors at `:554-556`. **The asymmetry reads as row 4 being clean.**

**And unlike the C1 limb, there is no route outside the plan either.** Gate 11 softened its C1 limb
because `docs/implementation-order-2026-08-15.md:23` carried the C1 report path and counts. For C3
there is no such row: `:22` covers rows 1, 3p, 4 and 6b as one entry and records only *"3p reviewed
in `docs/heatmap-column-codec-review.md`"*. **The C3 gate's verdict exists on disk and in no index.**

**Root cause, recorded because it is a mechanism and not carelessness.** The commit that saved the
file says the file is empty. `0f5209c`, *"docs(gates): save three reports their agents died holding"*:
*"All three agents were killed by the monthly spend limit mid-review and all three files are
scaffolds ... **None investigated anything.**"* True of the two gate 11 leg files (15 and 19 lines),
false of the C3 report (379 lines, full verdict). Its own status block agrees with the commit
message: it still reads `STATUS: in progress` at its line 4, because flipping that to complete is the
last edit of a run and this agent never made it, even though line 15 reads `OUTSTANDING: nothing.
Verdict below is final for this leg.` **A finished report was committed under a message declaring it
empty, and its own header corroborates the message.** That is why nobody has looked at it.

**Severity: MAJOR, with the dissent recorded.** Not a blocker: it misdirects no implementer of A3 to
A7 and the release condition is untouched. Major rather than minor on this document's own precedent -
gate 11 carried the identical C1 absence inside a major; it is **false on the day written**, not
stale, which is the aggravator gate 11's ADJUDICATIONS §1 used against Fable's minor; and it is a
false claim about the present structure of the field the revision edited to fix the previous major.
**The honest counter-argument, which a consolidation should weigh:** the hidden verdict is against the
*released* half, so a pass on A3 to A7 discharges nothing the C3 gate contests, and on that reading it
is a minor. I hold major because of where the false sentence sits and when it was written, not
because of the size of what it hides.

**Suggested fix.** Add a GATE entry for the C3 gate: `docs/book-persistence-c3-gate-1.md`, FIX-FIRST,
0 blockers / 1 major / 9 minors, a single Opus leg at `max` (its own report says in terms it is not a
council), scope C3 steps 8 and 9 at `798c2ed` / `c219afa` with `7f00e30` and `b5c9be3`, C3-1 named,
and the note that the report is complete despite its own `STATUS: in progress` and despite `0f5209c`'s
message. Add the one line NEXT lacks: whether row 4's major is repaired before row 6b (A2) starts.
That second item is a decision, not a restatement.

---

### F2 [opus] [MAJOR] `:441-443`, re-endorsed at `:450-451` - the present-tense rule rev 13 kept and certified as "the rule the document actually implements" is false on its release-state limb at 29 sites, and it is the rule that governs the first action after a passing gate

**The rule, kept verbatim from rev 12 and freshly certified by rev 13.**

`:441-443`, STATUS block:
> "**No section outside this block states, in the present tense, which gate is running, which
> instruments exist, whether a phase is released, or what the next action is.** Everywhere one used
> to, the narration is DELETED and replaced by a pointer here."

`:450-451`, new in rev 13:
> "Rev 13 deletes the exclusivity and keeps the rule above, which is scoped to the PRESENT TENSE and
> **is the rule the document actually implements**."

**Gate 11 blessed this rule and never tested this limb.** Its steelman reads: *"Rev 12 scopes its
outside-the-block rule to the present tense ... The weak form of the rule is what the document
implements and it is sound."* Gate 11 tested the rule against **verdicts** and against the change
list. It did not test it against *"whether a phase is released"*. That limb is false.

**The 29 falsifying sites, all outside the fenced STATUS block (`:431-1528`), all present tense.**

Nine phase release banners:
```
:2905 RELEASE STATE: RELEASED FOR IMPLEMENTATION (rev 4)   (Part C)
:3596 RELEASED (A0)   :3645 RELEASED, AS AMENDED (A1)   :3694 RELEASED, AS AMENDED (A2)
:3792 RELEASE STATE: CONTESTED (rev 4). Do not start this phase.   (A3)
:4028 CONTESTED. Do not start this phase.  (A4)      :4436 ... (A5)
:4511 ... (A6)                                       :4557 ... (A7)
```
Twelve schedule `Release` column cells reading `CONTESTED` - `:4842`, `:4843`, `:4844`, `:4845`,
`:4846`, `:4848`, `:4849`, `:4850`, `:4851`, `:4852`, `:4853`, `:4854` - in a column the plan itself
declares binding at `:4825`: *"Rev 4 adds a `Release` column, and **it binds exactly as hard as
`Blocked by`**."*

Eight rows of the `## Release state, rev 4` table at `:1539-1546`, whose middle column is literally
headed `State` and carries `RELEASED` / `CONTESTED` per phase.

**The document contradicts the rule 85 lines later, inside the same block, by design.** `:526-527`,
RELEASE field: *"**Every affected section repeats its own state at its head**, so a reader who opens
this file at A5 does not have to scroll up to learn it."* That is a deliberate, recorded decision
that the sections DO restate release state. It is the right decision. The rule at `:441-443` asserts
the opposite of it.

**Why this is not inert, and it is the part that separates F2 from ordinary bookkeeping.** The rule
governs the edit that immediately follows a passing gate. The plan's entire on-pass instruction is one
sentence, `:598-599`:
> "IF IT PASSES (no blocker, no major), A3 TO A7 ARE RELEASED and the plan is startable."

There is no site list anywhere - I searched for one (`IF IT PASSES`, `CONTESTED to RELEASED`,
`when a gate passes`, `flip`; the only hit is that sentence). So a fixer acting on a pass is told
(i) A3 to A7 are released, and (ii) by the structural rule, that release state is not stated outside
the STATUS block. **Both cannot be true.** A pass must flip 21 CONTESTED sites: 5 banners, 12 binding
schedule cells, 4 release-state rows. A fixer who trusts the rule flips one, and then an implementer
opening A3 reads, in bold, **"Do not start this phase."**

**This is the plan's own worst failure mode, stated in the plan.** `:444`: *"Gate 10's C10-1 is why:
one fact, ten sites, stale in nine."* The release state is one fact at 29 sites, and the rule that is
supposed to prevent the C10-1 shape is the thing that would cause it here.

**Why NOT a blocker, and I tested for one.** Nothing is stale today: all 29 sites currently agree with
the STATUS block, so no binding cell is presently wrong, and gate 11's line holds - *"no site puts a
false prescription in a binding cell."* The failure also breaks in the **safe** direction first: the
stale copy after a pass is the conservative one ("do not start"), which stops work rather than
authorising the irreversible migration. G6-1 was a blocker because its cells were wrong *when read*;
these are right when read, and the rule about them is wrong.

**Why NOT a minor.** It is a false structural rule, not a stale fact, sitting in the STATUS block and
freshly certified by rev 13 in a sentence that did not exist before. That is G11-A's class exactly -
an over-broad self-claim about the document's own structure, false on the day written - and G11-A was
adjudicated major. Grading this one lower would be inconsistent with the precedent the same revision
was written to satisfy.

**Suggested fix, and it is subtraction plus one clause.** Delete `whether a phase is released` from
the list at `:442`, leaving the three limbs that are true. Then, because the fact really does live at
29 sites, give `:598-599` the site list it lacks: on a pass, flip the five CONTESTED phase banners,
the twelve CONTESTED cells in the schedule's `Release` column, and the four CONTESTED rows of the
`## Release state, rev 4` table. That is the one place in this document where an enumeration earns
its maintenance cost, because it is executed exactly once and its omission is what stops the plan on
the day it is finally released.

---

### F3 [opus] [MINOR] `:41` - the REVISION 13 header compresses G11-D's correction into a count that contradicts the fix applied for it

`:38-42`: *"and A-D33 saying gate 10 "ran none of the three axes" **where the report it cites says
two of three** (G11-D)."*

The same fact, stated correctly 820 lines later at `:861-862`: *"where the report it cites says **two
of the three are not what the releasing gate ran**."* And the fix actually applied, at `:3373`:
*"Gate 10 then ran **one** of the three axes as written."*

Read naturally, `:41` says the report has gate 10 running two of three axes. The applied fix says one.
Both cannot be right, and the applied fix is the right one -
`docs/book-persistence-plan-gate-10-review.md:152-153` reads *"Two of the cell's three axes are not
what the releasing gate ran."*

**Minor**, on the uniform precedent for a wrong count in narrative commentary (gate 10 §3; G8-2,
G9-2, gate 7's "48%"). Worth one line anyway, because it is this document's carry-item 6 reproducing
itself: *"do not write a new sentence that restates a count, an ordinal, a line number or an
attribution"*, and `:41` is a new sentence restating a count.

**Suggested fix.** *"...where the report it cites says two of the three are not what it ran."*

---

### F4 [opus] [MINOR] `:4516` and `:4561` - A6 and A7 are the only contested phases whose red step states no verify, and A7's red step states no mutation at all

Counted with correct section boundaries, red steps carry an explicit `→ verify:` in every contested
phase except two: A3 steps 1-5 (`"→ verify: red on ImportError"`, `"red on KeyError"`, and so on) and
A5 step 1 (`"→ verify: red, unknown action."`). A6 step 1 (`:4516`, "Red vitest, committed alone") and
A7 step 1 (`:4561`, "Red vitest, committed alone") have none. A6 step 1 does carry a `**Mutation:**`;
**A7 step 1 carries neither**, and it is the only red step in Part A with no mutation.

That matters a little more than a formatting gap, because `pin-the-defect` binds on this repo and its
bar is that every guard gets a mutation, applied and killed. A7's five assertions - including the
paging one that is the client half of gate 3's blocker 4 - are the ones the mutation would pin.

**Pre-existing, and I checked rather than assumed**: the A6 + A7 region is byte-identical between
rev 11 and rev 13 (6,359 characters each). So this is not rev 13's doing; it is a gap eleven gates
have passed over, and it is in scope only because axis (c) asks whether every step has a verify.

**Minor.** It misdirects nobody - the verify for a red step committed alone is that it is red - and it
changes no deliverable.

**Suggested fix.** Two lines: `→ verify: red, module does not exist` under A6 step 1 and A7 step 1,
and one mutation for A7 step 1 (omit the `tier` from the outgoing paged request; only
`test_paging_holds_one_tier_across_both_pages`'s client half fails).

---

## REFUTED - twelve, each against a command

1. **"all 21 rows" (`:659`) versus "24 table lines" (`:865`) versus the 28-row figure in
   `tasks/book-persistence-rev12-duplication-measurement-2026-08-16.md`.** Not a contradiction.
   The table is 24 lines: header + separator + 21 live rows + 1 struck-through `~~any~~` row
   (`:4832-4855`). Both figures are right and count different things.
2. **`:1497` "NO OPERATOR ITEM IS OPEN AGAINST THIS PLAN" against `:557` "C1 STEP 4 ... REMAINS
   UNAUTHORISED"** and against `docs/implementation-order-2026-08-15.md:111`, which calls C1 step 4
   "a fourth [operator item] ... not yet lettered". **The OPEN field reconciles it explicitly** at
   `:1499-1501`: *"C1 step 4 is an authorisation the operator has not given and it is carried in
   NEXT, not here, because it is a step of the released half rather than a question this plan is
   waiting on."* A coherent, stated distinction. Refuted.
3. **`:1574` "What is open against this plan on any given day is in the STATUS block's OPEN field and
   nowhere else"** - same reconciliation. Hair-splitting on the word "against this plan". Refuted.
4. **DONE's "three restatements deleted rather than reworded" (`:1344-1345`) against the five
   semicolon-separated items in LAST UPDATED's ⏹ bullet (`:1115-1124`).** A coherent reading gives
   exactly three restatements - the gate 5 verdict, the gate 6 verdict, and the spent three-run
   dispatch record - with the other two items being false claims and a stale figure rather than
   restatements. Not false. Refuted, and deliberately: raising it would be the count-inflation this
   plan keeps being punished for.
5. **Rev 13 names DONE (`:16`, `:449`) where gate 11 named LAST UPDATED as falsification 6.** I
   expected a mis-attribution and found the reverse. At rev 12, DONE opens at `:1127-1128`, so gate
   11's cited `:1138` ("FIX-FIRST, 0 blockers, 2 majors, 8 minors") is **inside DONE**, not LAST
   UPDATED. Verified by reading the rev 12 blob at `:1128-1141`. **Gate 11 mis-labelled the field and
   rev 13 silently corrected it.** Refuted, in rev 13's favour.
6. **A decision row might have been dropped by the deletion-heavy change.** 54 of 54 present in both
   revisions, only A-D33 changed. Refuted.
7. **A-D33's edit might be wider than the two words claimed.** `difflib` over the two cells returns
   exactly two deletions, `'n'` and `'once, '`. Refuted.
8. **The schedule table might have moved.** Byte-identical rev 11 = rev 12 = rev 13. Refuted.
9. **A pointer might resolve to nothing.** All three pointer targets opened and present. Refuted.
10. **A live release condition might still name a gate number** (the G6-1 / gate 7 blocker class).
    Four multiline patterns, every hit opened, all quotational. Refuted.
11. **One of the seven G11-A assertion sites might survive live.** Eight-string multiline sweep, every
    hit opened; zero live. Refuted.
12. **Rev 13's refutation of the consolidation's "missing four" limb might itself be wrong** - the
    most important one to check, because a false refutation would leave a verified finding closed
    without a fix. Measured against the a351dc3 blob: gates 3, 4 and 5 are present under the prefix
    "Council gate" at `:870`, `:916`, `:849`. **Rev 13 is right.** Refuted.

---

## OPEN QUESTIONS

**Whether the C3 gate counts as formally "returned".** Its verdict, cull, findings, refutations and
mutation table are all written and it says `OUTSTANDING: nothing. Verdict below is final for this
leg.` - but its own status block still reads `STATUS: in progress`, and the commit that saved it says
it investigated nothing. I treat it as returned, because a final verdict with nothing outstanding is
what returning means and the status line is a scaffold field the agent never flipped. A reader who
takes the opposite view still has to explain why a 379-line FIX-FIRST with a major against a landed
schedule row is indexed nowhere. Either way something needs writing down; only the wording changes.

Nothing else. Every other candidate was verified or refuted against the file.

---

## WHAT I VERIFIED, AND HOW

- **Subject pinned first.** `git rev-parse --short HEAD` = `d2304d2`; `git diff --quiet d2304d2 --
  tasks/book-persistence-plan.md` clean, so citations resolve both ways.
- **All Python probes written to emit UTF-8** (`PYTHONIOENCODING=utf-8`); one crashed on
  `'charmap' codec can't encode '\U0001f6d1'` and was re-run, which is this repo's known cp1252 trap.
- **Mechanical gates run and trusted over reasoning**: schedule byte-identity (three-way), decision-row
  set equality (54/54), `difflib` on the one changed cell, the eight-string multiline sweep with every
  hit opened, the four gate-number patterns, GATE-entry enumeration, and the diff hunk ranges proving
  nothing below `:3149` moved.
- **Ten repository anchors opened at source**, not inferred: `alembic/versions/`, `tests/monitoring`,
  `tests/heatmap`, `main.py:1086-1106` (counted to 12), `monitoring/service.py:271-280` (counted to 8),
  `tests/test_monitoring.py:1238-1242`, `config.py:535,541-550` (counted to 11),
  `recorder/batch_writer.py:76`, `core/models.py:389`, `tests/test_core_postgres_migration.py:11`.
- **Cross-document**: `docs/book-persistence-plan-gate-11-review.md` read whole;
  `docs/book-persistence-c3-gate-1.md` read at its header, its refutation table and its verification
  section; `docs/implementation-order-2026-08-15.md` rows 21-23, 30, 42, 111-112; `0f5209c` and
  `a351dc3` commit messages and stats; the `a351dc3` and `ca4964b` blobs.

**What I could not check.** The subject is a planning document, so no build or suite is evidence about
it; the available mechanical gates are blob diffs, byte-identity and string sweeps, and all three were
run rather than reasoned about. I did not re-run the A4 step 2 bound test (5.02 s / 15.00 s): it was
run at D253, reproduced by both gate 10 legs, and rev 13 does not touch that text. I did not verify
the C3 gate's own findings against the C# and Python source; I verified only that the report exists,
is complete, is about this plan, and is indexed nowhere.

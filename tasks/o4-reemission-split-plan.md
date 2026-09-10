# Plan: O4 re-emission split (record and do not send)

**Revision 7**, 2026-09-09. Written in the orchestrating session on Opus 5, against the three minors
of `docs/o4-plan-rev6-review-codex-2026-09-09.md`: **no blocker and no major**, from a single leg at
Codex `gpt-6-astra` `xhigh` over rev 6 pinned at `2d614248`. ✅ **That round is the first ACCEPT in
six rounds, so this is the first revision of this plan to have passed its review gate** and rev 7's
three edits are courtesy fixes rather than the price of another round. Implementer:
`opencode/muse-spark-1.3-contributor-free` at `--variant xhigh`, in its own git worktree. The brief
that produced round 6 is `tasks/o4-rev6-review-brief.md`; the implementer's own brief is
`tasks/o4-implementer-brief.md`.

⚠️ **This line read "Revision 6" until rev 7a, and that was a FIFTH instance of the shape the last
four rounds kept finding: a fix that did not sweep its second copy.** Rev 7 wrote its own
`What changed in rev 7` section, its round-table row, its `REV 7 ITEMS` block and its whole STATUS
block, and left the document's own version number reading 6. **Nothing downstream depended on it,
and that is exactly why it survived**: a version number is read by people and by no command, so no
gate in this repo could have caught it and none did. Bump this line in the same commit as the
revision it names.

**Six revisions are superseded, and none is deleted.** Rev 1 was `fable-planner` at `xhigh`; rev 2
was `opus-planner` at `max`, 2026-09-08; rev 3 was written in the orchestrating session on Opus 5
against `docs/o4-plan-rev2-council-adjudication-2026-09-09.md` under "Rev 3 scope, in order", to the
brief `tasks/o4-revision-brief.md`; rev 4 was written in the same session against the rev 3 report
plus a run of all 46 of this plan's PowerShell blocks; rev 5 was written in the same session against
the rev 4 report; rev 6 was written in the same session against the rev 5 report. Read any of them
with `git show <sha>:tasks/o4-reemission-split-plan.md`. **Five of the six were rejected on review
and the sixth was accepted**, and this file answers all six:

| round | reports | verdict |
|---|---|---|
| rev 1, `fc68947d` | `docs/o4-plan-review-codex-2026-09-08.md` | REJECT, 5 blockers, 7 majors |
| rev 1, `fc68947d` | `docs/o4-plan-review-fable-2026-09-08.md` | REJECT, 2 blockers, 5 majors |
| rev 1, `fc68947d` | `docs/o4-plan-review-adjudication-2026-09-08.md` | §6 is the ordered revision list, ten items |
| rev 2 | `docs/o4-plan-rev2-review-fable-2026-09-08.md` (`1386ff94`) | REJECT, 5 blockers, 6 majors, 8 minors |
| rev 2 | `docs/o4-plan-rev2-review-opus-2026-09-09.md` (`65e09511`) | REJECT, 8 blockers, 6 majors, 5 minors |
| rev 2 | `docs/o4-plan-rev2-review-codex-2026-09-08.md` (`1386ff94`) | ⚠️ **PARTIAL, not a leg.** Died mid-review with no verdict; six claims salvaged from its transcript |
| rev 2 | `docs/o4-plan-rev2-council-adjudication-2026-09-09.md` | REJECT, unanimous. 9 blockers, 10 majors, 10 minors merged, and its "Rev 3 scope, in order" is what this revision executes |
| rev 3, `08dd02c4` | `docs/o4-plan-rev3-review-opus-2026-09-09.md` (`a68726fc`) | **REJECT, 2 blockers, 2 majors, 6 minors.** ⚠️ **SINGLE LEG, not a council**, and it says so itself |
| rev 3, `08dd02c4` | `docs/o4-plan-rev3-review-fable-2026-09-09.md` (`466f9366`) | ⛔ **DEAD, not a leg.** Killed by the Fable account limit having confirmed zero findings; kept so a launched leg reads as a loss rather than as nothing |
| rev 3 | no adjudication | ⚠️ **There is none, because one leg cannot be adjudicated against itself.** Rev 4 answers the single-leg report directly |
| rev 4, `72c95950` | `docs/o4-plan-rev4-review-opus-2026-09-09.md` (`b6cf729a`) | **REJECT, 0 blockers, 1 major, 5 minors.** ⚠️ **SINGLE LEG at Opus 5 `max`, not a council**, on the operator's word; it stamps itself so. Brief `tasks/o4-rev4-review-brief.md`. Cull 19 raw to 6 verified, and 11 of the 13 refutations were killed by running a command |
| rev 4 | no adjudication | ⚠️ **There is none, for the same reason rev 3 has none.** Rev 5 answers the single-leg report directly |
| rev 5, `c9f9395d` | `docs/o4-plan-rev5-review-opus-2026-09-09.md` (`0e34e4f7`) | **REJECT, 0 blockers, 1 major, 7 minors.** ⚠️ **SINGLE LEG at Opus 5 `xhigh`, a DELTA review of rev 5's six edit sites, and a PARTIAL**: it died on an Opus weekly limit at the top of axis 2, so its closure audit never ran. Axis 1 and axis 3 are complete in it. Brief `tasks/o4-rev5-review-brief.md` |
| rev 5 | no adjudication | ⚠️ **There is none, for the same reason rev 3 and rev 4 have none.** Rev 6 answers the single-leg report directly |
| rev 6, `2d614248` | `docs/o4-plan-rev6-review-codex-2026-09-09.md` (`3f31e666`) | ✅ **ACCEPT, 0 blockers, 0 majors, 3 minors.** The first pass in six rounds. ⚠️ **SINGLE LEG at Codex `gpt-6-astra` `xhigh`, not a council**, and the first outside-family read this plan has had. **FOUR axes, all complete**: round 5's unrun closure audit ran here as axis 3 and graded round 4's six findings 6/6 CLOSED. Cull 18 raw to 3 verified. Brief `tasks/o4-rev6-review-brief.md` (`8e0154a2`) |
| rev 6 | no adjudication | ⚠️ **There is none, for the same reason rev 3, rev 4 and rev 5 have none.** Rev 7 answers the single-leg report directly, and it answers three minors on a plan that already passed |

⚠️ **A review report's line numbers resolve against the revision it read, and against nothing else.**
Use the sha in the table: `git show <sha>:<path>`, never the working copy, which has moved twice.
⚠️ **Every anchor in THIS file is an identifier first and a line number second.** They were
re-checked on 2026-09-08 and the rev 3 edits re-checked their own on 2026-09-09, but this repo's line
drift is non-uniform, so some are exact and some are hundreds out, which is worse than uniform drift
because a wrong one does not feel wrong. **Locate every anchor with the `grep` command the step gives
you. Never by the number.**

### What changed in rev 7

**One thing: all three minors of `docs/o4-plan-rev6-review-codex-2026-09-09.md` are fixed.** ✅ **That
round returned the first ACCEPT in six, 0 blockers and 0 majors**, so these are courtesy fixes on a
plan that has already passed its gate and not the price of a seventh round. The tick list is the
`REV 7 ITEMS` block below. **Those findings' line numbers resolve against `2d614248`**, not against
this file.

⚠️ **All three are the same shape and it is the shape this file keeps producing: a fix that did not
sweep its second copy.** Two `REV 6 ITEMS` boxes describe edits the body does not carry; `M9`'s cell
still called `tests/test_broadcast_gates.py` the plan's only `extend` after rev 6 fixed exactly that
claim in step 7a; and step 7a sends the reader to step 3 for `T3`, which step 5b writes. **This is the
fourth consecutive round to find that shape**, so the thing to carry forward is not any of the three
corrections but the habit of grepping for the claim you just fixed. §5.5's Status bullet is therefore
fixed by DELETION rather than correction: every verdict count comes out of it, and the round table at
the top of this file is the only copy of a review number from here on.

### What changed in rev 6

**One thing: all eight findings of `docs/o4-plan-rev5-review-opus-2026-09-09.md` are fixed.** One
major and seven minors, no blocker, one of the minors lying outside the delta the leg was given. The
tick list is the `REV 6 ITEMS` block below, one box per finding, and each box says what replaced what.
**Those findings' line numbers resolve against `c9f9395d`**, not against this file.

⚠️ **The major is rev 5's own fix, generalised one step too narrowly, and that is the pattern to read
rather than the instance.** Rev 5 was rejected for telling the implementer that `T4` is the only
`extend` cited in the mutant table. It is not: `T1`, `T1b` and `T9` are extends too, and their four
mutants would each have fired the same false S5 that rev 5 existed to remove. Rev 5 fixed the
instance by naming `T4`; rev 6 fixes the class by making the rule read the `(new)` / `(extend)` word
out of O4-13's own T table.

🔑 **And rev 6 found the review's own arithmetic short, which is why the fix was measured rather than
transcribed.** The report gives the extend total for `tests/test_specialist_live_runtime.py` as
36 + 3 = 39, on one arm per `T`. Step 2 writes `T5` as **two** functions, so the file gains four arms
and the pass is **40**. Adopting 39 would have shipped a false STOP into the same step this finding
was raised against. The three pre-existing counts are measured here, on this host, with step 7a's own
block.

⚠️ **Round 5 was a PARTIAL and its closure audit never ran, so one thing rev 6 does not claim is that
rev 5's six fixes were checked against round 4's report.** The leg was killed by an Opus weekly limit
at the top of axis 2. Axis 1 and axis 3 were already written to disk and are complete. What that
audit would have caught is unknown, and it is recorded in `OPEN` rather than treated as clean.

🔑 **The one sentence worth carrying out of rev 6, and it is the fifth round to end on it.** Six of
the eight findings came from executing a command, including the major and every one of the four that
turned on a count. The two that came from a read are the two weakest in the set, and the report says
so of both.

### What changed in rev 5

**One thing: all six findings of `docs/o4-plan-rev4-review-opus-2026-09-09.md` are fixed.** One major
and five minors, no blocker. The tick list is the `REV 5 ITEMS` block below, one box per finding, and
each box says what replaced what. **Those findings' line numbers resolve against `72c95950`**, not
against this file.

🔑 **The one sentence worth carrying out of rev 5, and it is the same sentence rev 4 ended on.** Every
one of the six came from executing a command: the major from running step 7a's own arm-numbering
block against `T4`, and four of the five minors from re-running §0.8's blocks, enumerating the file's
headings mechanically, and grepping the plan for a command it turns out not to contain. **Four
consecutive rounds at that point, and reading this plan had been the weaker instrument in all four.**
⚠️ **This sentence said "five" until rev 6, counting a round that had not been dispatched when it was
written.** Four rounds had returned a verdict at `c9f9395d`, which is what the round table, the STATUS
block and `OPEN` all said in the same commit. The denominator is **review rounds that returned a
verdict**, and nothing else; rev 4's own block run is not one.

⚠️ **The major was a defect rev 4 introduced while fixing the same defect one row above it.** `M8`'s
row retracts a `T4 arm 1` citation in its own text; `M9`, the very next row, still carried `T4 arm 1`.
So the fix and the miss were one line apart. That is the shape to expect from a table edited row by
row, and it is why step 7a now carries the rule as an invariant rather than as a correction.

### What changed in rev 4

Two things, and the second was not asked for by any reviewer.

1. **All ten findings of `docs/o4-plan-rev3-review-opus-2026-09-09.md` are fixed**, F1 to F10, two
   blockers and two majors and six minors, in three path-scoped commits: `3d134558`, `1501a959`,
   `c5b20804`. The tick list is the `REV 4 ITEMS` block below, one box per finding, and each box
   says what replaced what. **Those findings' line numbers resolve against `08dd02c4`**, not against
   this file.
2. **Every PowerShell block in this plan was extracted and run**, which is what that report's closing
   paragraph recommended instead of more prose. The record is **§0.8**: the extraction method, the
   count, the per-block result, the three blocks deliberately not run because each is a production
   action, and the seven defects it returned. Those are labelled **`RB1` to `RB7`** and each is
   applied at its own site. Commit `09f414e2`.

⚠️ **This section is a POINTER, deliberately.** The counts, the per-block table and the finding
descriptions live in §0.8 and in `REV 4 ITEMS`, once each. Rev 3 was rejected in part for two lists
that should have been identical and were not, so this revision does not keep a second copy of either.

🔑 **The one sentence worth carrying out of rev 4**: three of rev 3's four highest-severity findings
and all seven of rev 4's own came from executing a command, and none from a cold read. Reading this
plan has been the weaker instrument in four consecutive rounds.

### What changed in rev 3

Fourteen ordered items, nine blockers then ten majors then ten minors. **Six of them were rev 2
claims that were not merely unclear but FALSE, and each is retracted in its own row rather than
quietly rewritten**, because a reader who trusted rev 2 needs to see which sentence moved.

**The numbering below is the adjudication's own scope order.** The STATUS block records the order
they were actually executed in, which is not the same: items 8, 10 and 11 were taken early because
each one rewrites lines a later item also touches.

1. **A1.** `directive_run_start`'s fall-through: O4-4's body, its docstring and the scan-limit prose;
   step 3b is nine arms, arms 8 and 9 being a boundary pair; mutants M4b and M4c.
2. **A4.** `confidence_explicit` is threaded through `_signal()` and T3 gains arm 6, on new premises
   P88 (the gate is a two-key **conjunction**) and P89 (a mech candidate always sets the second key).
   Without this the T3 LOW arm could never have gone red for the reason it claimed.
3. **A11.** Step 5's expected-red table, per arm: the first failing statement and the exception type,
   with the non-mech control marked green **at** the red step. Rev 2's "MECH_POSITION_OPEN already
   passes" was unreachable and is retracted.
4. **A3 and A6.** All eight commit bodies re-wrapped and **measured** through `commit_msg_check.py`,
   §0.7 carrying the loop that measured them and why eight is the whole set; a new step 1c deletes the
   orphaned import with labelled before and after counts; step 1's verify gains
   `ruff check --no-cache src`. P90 and P91.
5. **A2.** Step 12's criterion 5 rewritten onto the **persisted payload** (all three keys) plus the
   dashboard row's presence, with the marker's real surface named as `normalize_signal_full` and the
   live `SIGNAL_CREATED` frame stated **not** to carry it. New premise P92, which O4-6 was missing.
6. **A9.** Every count in steps 0b, 0c and 8 is `@( ).Count` behind a `Write-Output` label, and each
   STOP gate prints the offending ids under its count. New premise P93, with the
   String-versus-`PSCustomObject` trap written into 0c so a re-check does not dismiss it.
7. **A7.** Step 3's verify is **two** commands, because pytest aborts the session on a collection
   error, so rev 2's single expected line ran no test at all. Both expectations are measured, and
   `--continue-on-collection-errors` is refused with its reason. P94 and P95.
8. **A5.** T1b (kills M8) and T9 (pins step 6d) added at steps 5d and 5e; M8's killer corrected and
   M8b added.
9. **A8 and A18.** §5.4's rollback rewritten as a comparison table plus two numbered command
   sequences with expected outputs. ⚠️ Rev 2's "route 2 keeps the cohort accumulating" is **retracted
   as exactly backwards**, and the retraction cites O4-9's own sentence, which had said the right
   thing three thousand lines above while §5.4 said the opposite. P96, P97, and P98.
10. **A13 and A14.** `rule_agreement` needs **both** sides resolved before it counts a disagreement,
    and reports the two unresolvable populations on their own lines; the `run_start` diff compares
    only ids present in both, counting added ids separately, where a non-zero count is the change
    **working** rather than STOP S6.
11. **A16.** One STOP list, in §0.6. S1 to S11 keep their numbers, S12 and S13 are the old §0.6-only
    entries, S14 and S15 are new, and §5.2 becomes a pointer.
12. **A17.** Step 6 written out whole, because 6c cannot be checked without 6b. 6b is three ordered
    edits printing both new functions with their function-local imports inline; 6c prints
    `_persist_and_deliver_live_signal`'s complete post-step text and says to **compare** rather than
    retype.
13. **A12, A15, A19.** P86's evidence became a runnable one-line query, because the rows it cited
    resolve to unrelated claims and the rows holding its counts are rev 1's, which §2Z forbids citing.
    ⚠️ R10's stated reason was **false** and is retracted: `if broadcast_low: return False` is the
    gate's second statement and it does un-suppress, so the conclusion survives only because T4 arm 3
    already is the ordering test; mutant M9b makes that explicit. P70 was labelled **measured** for a
    body it never ran against, and is split into P99 (the measurement) and P70 (the inference).
14. **A20 and the ten minors, A21 to A30.** A new **step 10b, "hand back"**, between steps 10 and 11:
    the implementer stops there, and steps 11, 12 and 13 belong to the orchestrating session and to
    the weekly review, with an expected **eight** commit lines, counted rather than remembered. Then:
    P100 replaces rev 2's unmeasured "sub-second window" with what the window actually contains, two
    Telegram sends and two database round trips, each line-cited (A21); the commit-ordering rule in
    §4's header, together with step 1's "nothing else" scoped to `src`, `tests` and `scripts`, which
    are the two halves of one item (A22); T1's size as a written function-level marker (A23); step
    5c's T1 written out in full, with a `Select-String` locator and three explicit shape rules, in
    place of "copy the current call shape from the neighbouring tests" (A24); expected output for
    step 9's four gates and step 11a's three reads (A25); W2.2's pre-commit row corrected to the four
    real gate lines (A26); a **fifth evidence label, `ruled`**, for R15 and R16, which wore
    **mechanism** over document citations (A27); P75's three claims split into P75, P101, P102 and
    P103, **two of the three being wrong**, with P50 retracted in place for carrying the same false
    half (A28); "No blockers are open" split into a coverage claim and a status (A29); and step 8's
    loader anchor corrected from "the four-line loader" to seven lines located by `Select-String`
    (A30).

    ⚠️ **Four of those labels were WRONG in rev 3 and are corrected here, so do not audit closure by
    reading an older copy of this paragraph.** Rev 3 split A22 across A22 and A23, then shifted every
    label after it by one: T1's marker was labelled A24, A24 itself was described nowhere at all, and
    A26 and A30 were swapped onto each other's evidence. The substance was present and correct in
    every case; what was wrong was the index. It costs the next reviewer rather than the implementer,
    which is why it is a MINOR and why it is fixed rather than dropped: a closure audit enumerating
    from this paragraph would have scored A24 unaddressed and checked A26 and A30 against the wrong
    text.

**And one open item from the adjudication itself:** step 13's "expected 0" is now qualified as a
claim about **agreement** that says nothing about **coverage**, because how often the rule fails open
is unmeasured before deploy and step 12's `class` column is the first read of it.

### What changed in rev 2, kept as history

1. **All four open operator checkpoints are closed** (box below), so no step waits on a ruling and
   §4 carries no checkpoint step. Adjudication item 9 is dissolved by that.
2. **`SignalUpdated.delivery_suppressed` is deleted from the design.** O4-7 now reads the tracked
   signal dict at ping time through a new `AIOrchestrator.get_tracked_signal`. This closes the Codex
   leg's blocker **B2** (a real lifecycle race the adjudication carried only implicitly), removes
   three `orchestrator.py` edits, removes the `core/types.py` change, and **dissolves by construction
   the T5 contradiction that was adjudication item 2**.
3. **The first-loop bound is 660.0 s**, not 603.0 s. Adjudication item 4, decided. The same item's
   second half is in too: **step 13 now carries a cohort-share check with a band and a branch per
   outcome** (40.3% calibrated, 30.0% to 50.0% band, S11 outside it), so a silent collapse surfaces
   in days rather than at the next full review.
4. **The premises table is rebuilt**: one row, one claim, one label, one piece of evidence. Every
   inference is split off the measurement it came from. Adjudication item 8. ⚠️ **Rev 1's table is
   NOT deleted; it is quarantined under `## 2Z` with its wrong rows marked**, because its `Pnn`
   numbers collide with §2's and mean different things. Cite §2, never §2Z.
5. **§0 is new and is the implementer contract**: anchors, do-not-touch, STOP, the four pre-commit
   gates, and the ten rules the steps are written to. Read it before §1.
6. Code and tests in §4 are **written out in full**, ready to paste, because the implementer is
   weaker than Opus 5 at `high` and its one measured failure was on exactly this axis: reading the
   codebase rather than the brief.
7. **§4 is 14 steps, 0 to 13.** Step 0 is new: a no-commit STOP gate that re-runs O4-2's falsifier
   against the live table before any code is written, so a bound whose premise has expired stops the
   task instead of shipping.
8. **§5 states the escalation explicitly**: implementation runs at `xhigh`, because this is the live
   emission path. It also names, for the first time, that the rollback flag is **not** a live kill
   switch.

### The REV 1 adjudication's ten items, and where each one landed

⚠️ **Two adjudications exist and they are different documents with different numbering.** This
table is the rev 1 one, `docs/o4-plan-review-adjudication-2026-09-08.md`, whose items are numbered
1 to 10. The rev 2 one is `docs/o4-plan-rev2-council-adjudication-2026-09-09.md`, whose findings are
`A1` to `A30` and whose scope list is the fourteen items in the rev 3 changelog above. A bare "item
4" is ambiguous between them; say which.

`docs/o4-plan-review-adjudication-2026-09-08.md` §6 is the revision list. Each row names the place in
this file that closes it, so a reviewer can check the claim rather than take it.

| # | what it asked for | where it landed here |
|---|---|---|
| 1 | rewrite P16 from the measured truth, re-derive P57, O4-6 and O4-11's WebSocket bullet | §2 P42 and P43 replace it; §2Z marks rev 1's P16 **FALSE** and rev 1's P57 **first reason refuted**; the surviving reason is §2 R16; O4-6b and O4-11 re-derived |
| 2 | narrow T5 so step 3 can pass its own gate | §3 O4-5 and T5. **Also dissolved at the root**: rev 2 deletes the `SignalUpdated` field, so the string T5 forbade is never written |
| 3 | add the `reemission_*` keys to `_PASSTHROUGH_KEYS`, with the key-dropped mutant | §3 O4-6, step 4f, mutant M11, test T8. ⚠️ **The item's own premise is corrected**: only the two *full* paths read the tuple (§2 P39, R6) |
| 4 | decide the bound | §3 O4-2: **660.0 s**, mine, with P67 to P69 and the falsifier run twice (steps 0c and 8). Second half: step 13's cohort-share band, S11 |
| 5 | replace the `agree.sql` citations with the probes; the SQL lives in `scripts/sql/` | §2 P70 carries the probe and its output with the leg that ran it; step 8a rewrites `scripts/sql/signal_directive_lag.sql` in place |
| 6 | step 12 gains the `unknown` criterion and the log grep; the weekly SQL moves to left joins | step 12 criteria 3 and 4; STOP S10; step 8a's SQL |
| 7 | T4 arranges `broadcast_low=True`; T1 and T3 build directive rows directly; sizes declared honestly | §3's test table: T4 arm 3, T0/T1/T3 build `StagingMechDirectiveModel` rows directly (P52, P53), and §0.3 plus the `size` column declare every size |
| 8 | rebuild the premises table, one claim to a row | §2, now P1 to P104 and R1 to R16, with rev 1's table quarantined at §2Z rather than deleted. ⚠️ Rev 2 closed this item at P87 and the rev 2 council found it **not** closed: A19, A27 and A28 are three more rows that broke the same rule, so read this row as the work rev 2 did rather than as the item being settled |
| 9 | move or split the O4-7 checkpoint | **dissolved** by ruling 3. O4-7 is an ordinary red/green pair, red at step 5a; green at 6a and 6d |
| 10 | step 1's prefactor verify must be able to see the move | step 1's verify gains three checks the green suite cannot make: two `Select-String` counts with expected values, and an `ast` one-liner returning `defs 1 calls 1`, each with a table saying what a wrong answer means |

### The four rulings, closed 2026-09-08

**All four landed on this plan's own recommendation. Under D298 they are decisions I recommended and
they stay mine; they are not to be written up as the operator's choices.**

| # | ruling | where it lands |
|---|---|---|
| 1 | **O4-8: the trader is told nothing.** Option (a) as recommended. The `logger.info` line stays. | O4-8; the log line is written at step 6c |
| 2 | **O4-8b, NEW: withheld rows stay as input to the next signal-generation evaluation, as their own cohort.** Already true of the code. This plan pins it, it does not build it. | O4-8b; test T7 at step 2; §2 P34, P45, P46 |
| 3 | **O4-7: no lifecycle pings for a withheld signal.** As recommended. An ordinary build step now, with its own red/green pair. | O4-7; red at step 5a; green at step 6a and 6d |
| 4 | **The dashboard keeps showing withheld signals.** O4's scope is therefore "not delivered on **Telegram**". A deliberate, reasoned scope exemption, not a closed frame. | O4-6b and O4-11; reason row R16 |

```
STATUS: ✅ **THE BRANCH IS MERGED AND PUSHED. STEPS 0 TO 11a ARE DONE AND THE CODE IS ON `main`.
        THE ONLY THING LEFT IS STEP 11b, THE DEPLOY, AND IT IS DELIBERATELY NOT RUN.**
        The merge is `fe8f34a5`, `--no-ff` over the seven branch commits, 19 files, 990 insertions
        against 46 deletions, and `origin/main` carries it. **The full suite is green on the merged
        tree specifically**, which is the state no session had ever tested: **7864 passed, 1 skipped,
        26 deselected in 247.69 s**, with `python -m ruff check --no-cache src scripts tests` clean.
        ⛔ **STEP 11b IS HELD FOR THE OPERATOR AND NO GATE OF THIS PLAN HAS FAILED.** Every gate
        this plan requires is measured and clean. Three things hold it, and only the first was in
        this block when it was written.
        ⛔ **(1) THE TREE IS DIRTY ON PATHS THE DEPLOY SHIPS, WHICH BLOCKS IT WHOEVER OWNS THE
        EDIT.** ✅ **Mostly cleared while this block was being written, which is the self-clearing
        property demonstrating itself.** It read
        `src/booksmart/options/{engine,expiration_ledger,repository}.py` plus eleven paths under
        `frontend/`, all of them greens in flight one commit behind their own red. `59e74fda` took
        the frontend to zero and `58f08f09` landed the options green; **only
        `src/booksmart/options/engine.py` remains, at +7/-2**. **Never revert another session's
        uncommitted edit to clear this**, and never wait on one either: refusing to build is a
        complete defence that deletes nobody's bytes. Mechanism in `tasks/lessons.md`, 2026-09-10.
        🔑 **"Shipped path" is the derived manifest PLUS `frontend/`**, because
        `scripts/deploy.ps1:334` builds the SPA from the working tree and no manifest derivation
        reaches it. ⚠️ **But the test inside `frontend/` is REACHABILITY, not dirtiness, and reading
        it as dirtiness over-blocks by ten to one**: ten of those eleven were `.test.ts`, which
        nothing imports and vite therefore never bundles, so their worst case is a failed typecheck
        that aborts before a container is touched. Only `bkh2.ts` reached the bundle. ⚠️ **And
        `dist.next` does not cover this**: it aborts a build that BREAKS, not a build that SUCCEEDS
        over uncommitted source.
        ✅ **(2) D548's SECOND COUNCIL LEG HAS REPORTED**, `fable-code-reviewer`, report committed at
        `544bbefa`: SOUND-WITH-FIXES, **0 blockers**, 4 major and 4 minor. That is the leg's claim
        relayed by the owning session, **not their adjudication**, so nothing in it is settled and it
        is not this session's to adjudicate. Two narrower gates replaced it and the head of `NEXT`
        carries both: **(2') F3 is CLOSED**, adjudicated here on the operator's word. Real, but its
        severity is inverted (the ladder is planned off `signal["confidence"]`, so the payload is the
        outlier rather than the row) and measured at 0 of 82 GC enforce emissions with the re-decision
        firing on 10 of them. **(2'') F1 is CLOSED**, fixed at
        `a43df71c`; verifying it found that these gates were measuring a check disabled in the
        running image, which also produced the deploy forecast of about a 19% drop in GC emissions.
        ⚠️ **(3) SCOPE, which is what the operator was asked about and is not by itself a refusal.**
        The derived manifest was **19** commits before the merge, **24** just after it, **34** a few
        hours later, **37** on the reading before this one and **42** now, **25** of those touching
        `signals`, `ai`, `main.py` or `options`, and it carries **one migration**, 0046. It grows
        every hour another session commits. **A deploy here is a
        four-session batch and the plan's step 11 was written as though it ships one rule.** The
        precedent for a batch this size is a two-model council,
        `tasks/deploy-batch-2026-09-01.md`. **Recompute the manifest at the moment of deciding**;
        every figure in this paragraph is a record, and the last two were measured on the same
        unchanged image with nothing deployed between them. The running image stays at
        `2026-09-07T06:28:59Z` until the operator says otherwise.
        🤝 **TWO COMMITMENTS MADE TO THE PEER SESSIONS, binding on whoever resumes this.** Announce
        to both before any deploy so mutation passes can be parked, and do not build on a tree dirty
        on a shipped path whoever owns the edit. **The standing recommendation given to the operator
        is LATER**, and it is now bounded by the operator's scope call under (3) plus gate (1), with
        every review gate closed: (2), (2') and (2'') are all adjudicated and (4) is not armed.
        ✅ **(1) IS CLEAR, RE-MEASURED 2026-09-10 AFTER e2's MESSAGE RATHER THAN ON IT.**
        `git status --porcelain` returns EMPTY on `src alembic config skills scripts pyproject.toml
        Dockerfile alembic.ini deploy frontend`, so no shipped path is dirty. e2 landed the ten
        `frontend/src/features/heatmap/engine/` paths at **`94dec8df`** (the quantum threaded through
        six modules and four test files) and **`9264fdc5`** (its log). What ships from them renders
        identically to the deployed build, because the producer still packs a literal zero and the
        client reads zero as one, which is W6 step 2 / D557 working as designed rather than a half
        state. **The hazard the gate exists for is unchanged and stays written down**: `deploy.ps1:334`
        runs a second build and Vite reads the WORKING TREE, so frontend files ship in whatever state
        they are in at that moment, and the Dockerfile-derived manifest holds no frontend path, so
        nothing in the manifest gate would ever have shown them (`b4aeb6f4`). **Re-measure this gate
        at the moment of deciding rather than reading this line**: three sessions commit here, and
        e2's next package is the producer half, which is the commit that changes what NQ draws.
        ⛔ **THAT ✅ IS SUPERSEDED AND (1) IS NOT CLEAR. RE-MEASURED 2026-09-10 AT `0309161c`, BY
        ME, AND FIVE SHIPPED PATHS ARE DIRTY.** The line above is kept visible rather than rewritten
        because a resume that reads it alone deploys.
        `frontend/src/features/chart/engine/ChartEngine.ts` at +41/-11 by numstat,
        `frontend/src/lib/colors.ts` +15/-16,
        `frontend/src/theme/theme.ts` +4/-5, `src/booksmart/options/expiration_ledger.py` +41/-9 and
        `src/booksmart/options/engine.py` +1/-1. The suite is red as well, 10 failures all under
        `tests/options/` from ee's red-first `a6533120`, reconciled independently by bf against ee's
        own message, so it is not a STOP and it is also not a tree to build from.
        🔑 **AND THE GATE NEEDS A TIGHTER RULE THAN "TAKE IT YOURSELF", BECAUSE TAKING IT YOURSELF
        IS NOT ENOUGH IF YOU THEN CARRY IT.** Measured 2026-09-10: `ChartEngine.ts` carried an mtime
        of `15:15:49.02+02:00` against a `Get-Date` of `15:15:50.58+02:00` in the same call, both
        pasted rather than typed, so the file was written **1.55 seconds before the read**. bf and I
        each took `git status --porcelain` at the same `0309161c` and got different answers, four
        paths against five; bf then explained the difference with that file's mtime as
        `15:14:39+02:00`, which my own read a minute later had already superseded. The file was
        therefore rewritten at least twice inside about seventy seconds. **So a clean status is
        evidence about the instant it was taken and about nothing after it**, and gate (1) is a
        SAME-TURN precondition: take it in the turn that runs the build, never as a box ticked
        earlier and carried forward. A status taken and then acted on a minute later is not this
        gate, however clean it was and whoever took it.
        ⛔ **GATE (1) IS INSIDE A KNOWN-MUTATED WINDOW FROM ABOUT 2026-09-10, AND A STATUS READ
        TAKEN IN IT IS WRONG RATHER THAN MERELY DIRTY.** e2 announced the start of their B5 mutation
        pass over `frontend/src/features/heatmap/engine`: about a dozen mutants across seven files,
        one at a time, each reverted before the next with a gate run between, so the dirty windows
        are SHORT AND FREQUENT rather than one long one. Expected duration about half an hour.
        🔑 **The failure mode is not that the tree is dirty, it is that a mutant is real code in a
        real file for the seconds it lives, so a reader who measures mid-pass sees something that
        looks like a defect and is not.** The clean baseline to compare against is **`9264fdc5`**.
        ⚠️ **Do NOT clear this gate on e2 saying the pass is over.** Their own instruction is the
        right one and it is recorded here because it is the half a resume would drop: assume nothing
        is applied only after seeing a clean `git status` YOU took, not because a message said so. A
        silence from them means unknown, not finished.
        ⚠️ **e2 WITHDREW their refutation of the load hypothesis, and it changes how a red vitest
        suite reads on this host.** They had called contention refuted after five failures reproduced
        in an isolated run; that run was itself loaded, at 274 s for 33 files against 57 s for the
        same 33 four minutes later, environment time 995 s against 196 s. Quiet, all 33 files and 401
        tests pass. Every failure is `Test timed out in 5000ms` in a React wiring test and none is an
        assertion; the marginal test passes in 780 ms quiet and the host runs 6.7x slow under a
        concurrent build, so 780 x 6.7 is 5.2 s against a 5,000 ms default and it tips by about 4%.
        🔑 **So a full-suite vitest red tells you nothing here while a build is running**, and the
        STOP condition on a pre-existing failing test must not be fired on one. The discriminator is
        to run `src/features/heatmap` alone and read its environment time against 195.65 s. Their
        write-up is O-C in `tasks/heatmap-price-per-row-2026-09-10.md`.
        Step 8 is committed on the branch
        at **`1e3bb2e2`**, step 9's four gates are clean, step 10 allocated **`D556`** and is
        committed on `main` at **`e2f22feb`**, and step 10b's hand-back is the tracked
        **`docs/o4-implementer-handback-2026-09-10.md`**, which is where the seventeen-row mutation
        table, the eight shas in step order and both falsifier readings now live.
        ⛔ **THE MERGE REFUSED ONCE AND THE REFUSAL WAS CORRECT. IT IS NOW CLEAR, AND THE MECHANISM
        IS THE PART TO KEEP.** `git merge --no-ff o4-reemission-split` answered `error: Your local
        changes to the following files would be overwritten by merge` over **nine files staged in
        the shared index by nobody**. The branch touched none of them: the overlap between
        `git diff --name-only main...o4-reemission-split` (19 files) and `git status --porcelain`
        was **0**, and `git merge-tree --write-tree` exits **0** with a clean tree, so it was an
        index-safety refusal rather than a content conflict. **A merge writes an entirely new index,
        and those nine were staged ADDITIONS present in neither tree, so the new index would have
        dropped them; git refuses rather than doing that.** All four live sessions checked
        independently and none owned them: they were already `A` at `dcd20f7b`, before any of these
        sessions started, so they are a pre-existing condition of the tree. They are now unstaged,
        the files are on disk byte for byte (`git diff --name-only` over them returned empty, so no
        version existed only in the index), and `git diff --cached --name-only` returns nothing.
        ⛔ **The workaround must NOT be used if this recurs.** `git stash` is banned on this tree,
        and merging in a temp worktree and then `--ff-only` in the primary tree has the same failure
        mode with the safety net removed: a successful fast-forward rewrites the index too and drops
        the entries SILENTLY, where the refusal at least announces itself.
        🔑 **Re-run the overlap check immediately before merging rather than trusting an earlier
        reading.** It measured 0 when the nine were the only dirty paths and **1** an hour later,
        the one being this very file's uncommitted edit, which is itself one of the 19. So the
        commit of this progress log is what clears the merge, and the check has to run after it.
        ✅ **STEP 11a IS MEASURED AND IT CLEARS THE STACK**, with the D340 comparison written from
        AGENTS.md rather than quoted from this plan's table: `differs_and_NOT_pinned = 0` on all
        five services that declare `env_file`, and the single staged key is D536's benign
        `JOURNAL_SERVER_TIMEZONE`. ⚠️ **The deploy this plan calls step 11 is a FOUR-SESSION BATCH:
        19 commits from other sessions already ship before this branch's 7 are merged, three of them
        on the live emission path.** The head of `NEXT` carries the manifest and the numbers. ⚠️ **The dispatch record
        below is HISTORY, not a running leg: both implementer legs were killed by the harness before
        writing a single byte, and steps 7, 8, 9 and 10 were taken in-session.**
        🚀 **THE IMPLEMENTER WAS DISPATCHED AND RAN, 2026-09-09. THE PLAN IS IN IMPLEMENTATION.**
        `opencode/muse-spark-1.3-contributor-free` at variant `xhigh`, launched 2026-09-09, in its
        own worktree at `C:\Users\Tatenda Bwerinofa\Projects\booksmart-o4` on branch
        `o4-reemission-split`, reading `402216be`. Scope is §0 whole, §1, then §4 steps 0 to 10b,
        and it stops at 10b. The route was probed alive first and the worktree's empty-status gate
        was verified honest first. **Item `0aaaaa` of `NEXT` carries the four facts a resume cannot
        re-derive, the transcript path, and a RETRACTED `.env.prod` warning about step 11 that was
        false and is kept visible.**
        ✅ **ROUND 6 RETURNED THE FIRST ACCEPT AND THE PLAN IS THROUGH ITS REVIEW GATE.**
        `docs/o4-plan-rev6-review-codex-2026-09-09.md`, committed at `3f31e666` before it
        was read: **ACCEPT, 0 blockers, 0 majors, 3 minors**, against a brief defining a
        pass as no blocker and no major. A single leg at Codex `gpt-6-astra` `xhigh`, the
        first outside-family read this plan has had, over rev 6 pinned at `2d614248`, on a
        four-axis brief at `tasks/o4-rev6-review-brief.md` (`8e0154a2`). Cull 18 raw to 3
        verified. **Rev 7 closes all three minors AND IS COMMITTED AT `8f904898`**, one
        file, 205 insertions against 61 deletions, and they are ticked in `REV 7 ITEMS`
        below; none of them was the price of the pass.
        ✅ **ROUND 5'S UNRUN CLOSURE AUDIT IS FINISHED.** It ran as round 6's axis 3 and
        graded round 4's six findings **6 CLOSED, 0 NOT CLOSED, 0 CLOSED WRONG** against
        rev 6, having read the historical sites at `72c95950` rather than at shifted
        current line numbers. Round 6's axis 2 graded round 5's own eight the same way,
        8/8 CLOSED. Fourteen inherited findings, all earned, none adopted.
        ✅ **The disputed count is settled and rev 6 was right.** The leg re-derived
        11 / 31 / **40** from its own `--collect-only` runs (6, 29, 36) plus a census of
        what steps 2, 5a, 5c, 5d and 5e write (5, 2, 4), and states that the report's 39
        is wrong because step 2 writes `T5` as two functions. That is the number rev 6
        overruled its own reviewer on, checked by a third party that had not seen the
        argument.
        ⛔ **NOTHING IS IMPLEMENTED YET, but the reason has changed: the gate is PASSED and
        what remains is the implementer dispatch, not another round.** Six rounds, five
        rejections, one accept.
        ⚠️ **Two things the leg reports that are NOT plan defects and must not be read as
        clean-ups**: a `docker` permission denial inside its sandbox made step 11a's block
        print a `False` it had not earned, which it rejected as evidence and re-ran
        successfully; and its own first checkbox regex missed an inline box, printing 13
        where 14 is right. Both are instrument errors it caught itself.
        --- what follows is the record of the rounds before it ---
        Rev 5 was REJECTED and **rev 6 is WRITTEN and COMMITTED at `e5a9b41e`**, closing
        all eight findings of
        `docs/o4-plan-rev5-review-opus-2026-09-09.md`, committed at `0e34e4f7` before it
        was read: **REJECT, 0 blockers, 1 major, 7 minors**, against a brief defining a
        pass as no blocker and no major. All eight are fixed and ticked in `REV 6 ITEMS`
        below.
        ⛔ **ROUND 5 IS A PARTIAL. Its axis 2, the closure audit of rev 5's six fixes
        against round 4's report, NEVER RAN UNDER ROUND 5**: the leg was killed by an Opus
        weekly limit (resets 2026-09-12, 8pm Africa/Harare) at the top of that axis, having
        written axis 1 and axis 3 to disk. ✅ **Round 6 finished it as its own axis 3**, so
        the "unknown" this sentence used to end on is closed and the answer was 6/6 CLOSED.
        Round 5 was a SINGLE LEG DELTA review,
        `opus-phase-reviewer` at Opus 5 `xhigh`, and its brief is
        `tasks/o4-rev5-review-brief.md`.
        Round 4 was a SINGLE LEG
        at Opus 5 `max` on the operator's word, and its report is
        `docs/o4-plan-rev4-review-opus-2026-09-09.md`, committed at `b6cf729a` before it
        was acted on: **REJECT, 0 blockers, 1 major, 5 minors**. All six are fixed and
        ticked in `REV 5 ITEMS` below.
        Round 6 was dispatched on the operator's ratification of a recommendation of mine
        and its dispatch record, with the four facts a resume cannot re-derive, is `NEXT`
        item 0aaa.
        ✅ **Round 5's major is independently re-verified in this session, not taken on
        the leg's word, and its arithmetic was CORRECTED.** O4-13's T table labels `T1`,
        `T1b` and `T9` `(extend)` as well as `T4`, so rev 5's "exactly one extend" was
        false and four mutants inherited the false S5. The pass counts are measured here:
        `--collect-only` returns 6, 29 and 36 arms on the three files today, and the plan
        adds 5, 2 and **4**, so the totals are 11, 31 and **40**. The report says 39 for
        the third, counting one arm per `T`; step 2 writes `T5` as two functions.
        All fourteen
        items of
        `docs/o4-plan-rev2-council-adjudication-2026-09-09.md`, section "Rev 3 scope,
        in order", are done and ticked below, plus that document's one open item.
        ⚠️ Rev 2 was REJECTED unanimously and nothing may be implemented against it.
        ⚠️ **Rev 3 was rejected too**, by
        `docs/o4-plan-rev3-review-opus-2026-09-09.md` (`a68726fc`): **2 blockers, 2
        majors, 6 minors**, against a brief defining a pass as neither blocker nor major.
        ✅ Both of its blockers are CLOSED in rev 4 and neither is live any more: step 10
        allocated a `Dnnn` that already existed, and step 1's verify raised a Python
        `SyntaxError` naming `src/booksmart/main.py`. Read those two as history. They are
        named here because each failed in the direction that looks like the implementer's
        fault rather than the plan's, which is the class this file keeps producing.
        ⚠️ **Rounds 3, 4, 5 AND 6 are each a SINGLE LEG, not a council**, and each report
        says so. Rev 1 and rev 2 each had two models; round 3 lost leg B to the Fable
        account limit with zero findings, round 4 was one leg on the operator's word,
        round 5 is one leg on my own call, and round 6 is one leg on the operator's
        ratification. Do not read any of the four later as council agreement, and do not
        read round 5's as a whole-plan verdict either: it is scoped to rev 5's six edits,
        and it is a partial even within that scope. **Round 6's ACCEPT is a single leg's
        accept and its own report stamps it so.** Six rounds so far, five rejections and
        one accept.
REV 7 ITEMS: ✅ **ALL THREE BOXES TICKED, 2026-09-09.** Every box is a finding from
             `docs/o4-plan-rev6-review-codex-2026-09-09.md` (`3f31e666`), whose line
             numbers resolve against `2d614248` and NOT against the working copy.
             ⛔ **ROUND 6 RETURNED THE FIRST ACCEPT: 0 blockers, 0 majors, 3 minors**, so
             these three are courtesy fixes on a plan that has already passed, not the
             price of a seventh round. Tick a box in the SAME commit as the edit it
             describes.
             [x] A2-m1 MINOR  two `REV 6 ITEMS` boxes claim edits the body does not
                              contain: A1-M1 calls step 7a's table four-column when its
                              header has five cells, and A1-m3 says §5.5 now cites the
                              round table "rather than keeping a second copy of the
                              counts" while §5.5 goes on repeating them
                              Both closed, and the second by DOING the consolidation
                              rather than by describing it away. §5.5's Status bullet now
                              carries no verdict count at all and says so in its first
                              sentence; the round table is the single authority. The
                              A1-m3 box carries a retraction of its own second half.
                              🔑 The leg offered either fix and this takes the harder one,
                              because the bullet's OWN closing sentence had been arguing
                              for the consolidation since rev 6
             [x] A2-m2 MINOR  `M9`'s cell still says `tests/test_broadcast_gates.py` "is
                              the plan's only `extend`", which is rev 5's false claim
                              surviving in a second copy after rev 6 fixed the first
                              Now "is an `extend`", with a dated retraction naming the
                              **seven** entries the T table labels `(extend)`: `T1`,
                              `T1b`, `T4`, `T5`, `T6`, `T7`, `T9`. Counted here, not
                              taken from the report.
                              ⚠️ **This is the THIRD round to find this same claim in a
                              copy the previous fix did not sweep**, which is why rev 6's
                              fix was the label rule rather than a name. The rule was
                              right and the sweep was short
             [x] A2-m3 MINOR  step 7a's ordinal paragraph says `T0` and `T3` are both
                              "new files this plan writes whole in step 3"; `T3` is
                              written at step 5b, so an implementer looking for it under
                              step 3 finds nothing
                              Now names both steps: `T0` at **3b**, `T3` at **5b**, with
                              a note that the failure looks like a skipped Red A file
                              rather than a wrong reference. Verified here by enumerating
                              the `3a` to `3d` and `5b` sub-step headings and reading the
                              T table's own file names
REV 6 ITEMS: ✅ **ALL EIGHT BOXES TICKED, 2026-09-09.** Every box is a finding from
             `docs/o4-plan-rev5-review-opus-2026-09-09.md` (`0e34e4f7`), whose line
             numbers resolve against `c9f9395d` and NOT against the working copy.
             Tick a box in the SAME commit as the edit it describes.
             [x] A1-M1 MAJOR  "exactly one extend cited in the mutant table and it is
                              `T4`" is false, and the false S5 it was written to remove
                              still fires on four of the seventeen mutants
                              Step 7a's ⛔ now tells you to READ the `(new)`/`(extend)`
                              word out of O4-13's T table for the `T` you are on, and
                              carries a five-column table giving the pass count for each
                              of the four cited extends: 11, 31 and 40 across three files.
                              ⚠️ **40, not the report's 39**: step 2 writes `T5` as two
                              functions, so `tests/test_specialist_live_runtime.py` gains
                              four arms across two steps, not three. All three
                              pre-existing counts measured here 2026-09-09
             [x] A1-m2 MINOR  "`M8b`'s `T9` and `M8`'s `T1b` carry a test NAME" and
                              neither cell does, so an implementer had no name and no
                              ordinal and the step offered no third route
                              The 🔑 paragraph now carries a resolution table: `M9`, `M9b`
                              and `M11` give a name; `M1`, `M1b`, `M8` and `M8b` give a
                              `T` alone and resolve to the one function 5c, 5d and 5e
                              write, each named in full
             [x] A1-m1 MINOR  "Five consecutive rounds" against four elsewhere in the
                              same commit
                              Rev 5's sentence corrected to four, with the denominator
                              stated once: review rounds that returned a verdict
             [x] A1-m3 MINOR  §5.5's Status bullet gives round 3 as "one blocker and
                              eight majors"; it was 2 blockers, 2 majors, 6 minors
                              Corrected. ⚠️ **The second half of this box was FALSE and is
                              retracted: rev 6 fixed the numbers and did NOT do the
                              consolidation.** The bullet went on repeating the counts,
                              and its own closing sentence still recommended the change
                              this box claimed was made. The consolidation is rev 7's
                              A2-m1; see `REV 7 ITEMS`
             [x] A1-m4 MINOR  "this section cites P104 twice, at O4-13 and at step 1a";
                              step 1a is in §4
                              §3's preamble now says §3 quotes P104 at O4-13 and that step
                              1a, in §4, quotes it too
             [x] A1-m5 MINOR  STATUS calls round 5's shape "the one open call" while NEXT
                              and OPEN both call it decided
                              STATUS's open call is now round 5's unrun axis 2, which is
                              genuinely open, and it agrees with OPEN
             [x] A1-m6 MINOR  "the table saves you the measurement" contradicts the
                              sentence one clause earlier
                              It saves you neither half, and the paragraph says so and
                              says what it does give you: the answer to expect
             [x] A1-m7 MINOR, OUTSIDE THE DELTA   step 11a's stated expected output is
                              `env_prod_is_older_than_container = True` and the block
                              prints `False`, which the same step says 19 lines later
                              The expected line now says `False` is today's known state
                              and points at the ⛔ box below it. Introduced in rev 4 and
                              missed by round 4; rev 5 did not touch either line
REV 5 ITEMS: ✅ **ALL SIX BOXES TICKED, 2026-09-09.** Every box is a finding from
             `docs/o4-plan-rev4-review-opus-2026-09-09.md` (`b6cf729a`), whose line
             numbers resolve against `72c95950` and NOT against the working copy.
             Tick a box in the SAME commit as the edit it describes.
             [x] A1-3 MAJOR   step 7a's arm rule mis-resolves BOTH of `T4`'s citations,
                              and its own count check fires a false S5 on `T4`
                              THREE edits. `M9`'s cell now names
                              `test_a_withheld_signals_target_ping_is_withheld_too`
                              instead of `T4 arm 1`, with a ⚠️ saying the ordinal was
                              wrong and that `M8` one row above retracts the identical
                              mistake. `M9b`'s cell drops `T4 arm 3, ` and keeps its
                              name, with a ⚠️ noting the two identifiers disagreed.
                              Step 7a gains a ⛔ separating a NEW file's count from an
                              EXTEND's: `T4` is the plan's only extend, so six existing
                              tests plus five added is **11** and 11 is the pass, where
                              rev 4's rule read the table's "five" and stopped
                              ⚠️ **"the plan's only extend" is FALSE and round 5 rejected
                              rev 5 for it.** `T1`, `T1b` and `T9` are extends too. Rev 6
                              replaces the claim with the label-driven rule; see
                              `REV 6 ITEMS`, A1-M1. This box is left as the record of what
                              rev 5 did, not as a live instruction
             [x] A1-1 MINOR   §0.8 mis-sites four of its 46 rows
                              `b08` to step 2 verify, `b09` to step 3 locate, `b12` and
                              `b13` to step 3's verify commands 1 and 2, `b14` to step 4
                              locate. `b08`'s and `b12`'s notes named the wrong step in
                              their explanations too, not only in the label. `RB5`'s
                              "where" cell corrected from "steps 2, 3 and 5" to "step 3
                              (both verify commands) and step 5": step 2's block returned
                              `36 passed` at exit 0, so step 2 never exhibited RB5
             [x] A1-1 addendum MINOR   `b30` said "4 hits" and listed three
                              Corrected to 3, which is what the block returns and what
                              the step body says
             [x] A1-2 MINOR   `P1 to P103` where §2 closes at P104 and §3 cites P104
                              §3's preamble no longer states a range at all; it points at
                              §2's own closing line, which is where the count is measured
                              and the only copy that has moved correctly twice. The rev 1
                              adjudication row corrected to P104
             [x] A1-4 MINOR   the coverage-and-status bullets are filed inside the
                              rollback route, because a heading is missing
                              `### 5.5 Coverage and status` inserted. The Status bullet
                              also re-stated for rounds 3 and 4, since it says of itself
                              that it expires
             [x] A1-5 MINOR   step 11a says "re-run the comparison" and no command for it
                              exists anywhere in the plan
                              The instruction now points at AGENTS.md's D340 bullet by
                              name and lists the four clauses that each produce a false
                              answer if dropped, and rev 4's "saves you the derivation,
                              not the measurement" is corrected: it is the other way
                              round. ⚠️ **Both forms are wrong and rev 6 replaced them:
                              the table saves you NEITHER half**; see `REV 6 ITEMS`,
                              A1-m6. §0.5 now names `docker compose config` explicitly,
                              which is the improvisation this invites and the one command
                              that puts every `.env.prod` value in a transcript
REV 4 ITEMS: ✅ **ALL ELEVEN BOXES TICKED, 2026-09-09.** Ten findings from leg A's report,
             plus the block-run item, which was the one that mattered: it found seven
             more defects of exactly the class the report said reading cannot find
             (RB1 to RB7, §0.8). Rev 4 is written; the next thing this file needs is a
             review of it, not another edit.
             **Every box below is a finding from
             `docs/o4-plan-rev3-review-opus-2026-09-09.md` (`a68726fc`), whose line
             numbers resolve against `08dd02c4` and NOT against the working copy.**
             Tick a box in the SAME commit as the edit it describes, so an interruption
             resumes on the first unticked line rather than on a re-read of the report.
             ⚠️ **An unticked box is NOT the same as a box nobody looked at**: a finding
             examined and deliberately not actioned gets its own note under the box,
             because rev 3 was rejected partly for closure labels that could not be
             checked.
             [x] F8  BLOCKER step 10's `Dnnn` allocator: read the MAXIMUM, not the tail
                             REPLACED with an `-AllMatches` maximum behind two labelled
                             `Write-Output` lines, plus the mechanism (position and
                             magnitude are unrelated in that file) and the collision it
                             would have manufactured. RUN as written: `d_mentions = 571`,
                             `highest_existing = 549`, so the next free number is D550
             [x] F9  BLOCKER step 1's `python -c`: swap the quote classes
                             Double outside, single inside, with a do-not-swap-back note
                             carrying the real `SyntaxError` and why it reads as the
                             implementer's own fault. RUN as written from a `.ps1`:
                             `defs 0 calls 0` at exit 0, which is the correct
                             PRE-step-1 answer
             [x] F3  MAJOR   step 7's mutation pass: give it a command, `PYTHONPATH`,
                             and an expected output separating a kill from a
                             collection error; make the killer column resolvable
                             REWRITTEN as 7a/7b/7c. 7a numbers the arms mechanically
                             with `--collect-only -q`, so `T0 arm 3` resolves without
                             counting by eye; 7b carries `$env:PYTHONPATH="src"` inline
                             and a four-row exit-code table; 7c proves the revert.
                             MEASURED on this host: a real failure is `1 failed` at exit
                             **1**, a collection error is `Interrupted: 1 error during
                             collection` at exit **2**. That is the discriminator rev 3
                             had no way to express, and it is why all seventeen mutants
                             could have reported killed with nothing executed.
                             The 7a idiom was RUN against `tests/test_broadcast_gates.py`
                             and printed `arm 1` to `arm 6` in definition order
             [x] F7  MAJOR   step 11b's flag verify: `foreach` over all three
                             containers, and a labelled `.Count` so silence is not a pass
                             RUN against the live stack: three labelled lines, all
                             `running`, and `suppress_env_lines = 0`. Prints a COUNT and
                             never a value, so it stays inside the secrets rule
             [x] F1  MINOR   step 1a's "with nothing added", and O4-13's
                             "by construction" that rests on it
                             Both clauses replaced by what is actually true, and the
                             difference is now written down at all four sites that
                             asserted it: step 1a, O4-13, step 1's commit body and
                             the new premise P104. The claim that survives is the
                             one that establishes safety - the guard clause returns
                             on exactly the branch the `else:` skipped, and the one
                             production call site discards the value - rather than
                             a claim of textual identity that is false. Step 1a also
                             now says the difference is NOT STOP S7, because an
                             implementer diffing the step against `main.py` finds a
                             discrepancy S7 would otherwise tell it to stop on
             [x] F2  MINOR   step 5's `<n>` enumeration: six tests, and the sixth
                             `test_live_delivery.py` arm
                             The enumeration now names all six `test_broadcast_gates.py`
                             tests and the delivery control, and cites P101 for why the
                             count is six rather than five. The step-5 COMMIT body still
                             says "the five existing broadcast-gate arms" and that is
                             left standing on purpose: five is the correct count of GATE
                             ARMS, which is §5a's own vocabulary, and the defect was
                             only ever that the `<n>` paragraph said "arms" while
                             counting the file
             [x] F4  MINOR   step 3's "three files" row label against its own "four"
                             Row relabelled "the reproduction, in the single-command
                             shape rev 2 wrote", and the three-against-four is now
                             explained above the table rather than left as a
                             contradiction: rev 2's command named four files, and the
                             reproduction folds command 2's runnable pair into one,
                             because the thing measured is whether ONE collection
                             error aborts the session. All four files named
             [x] F5  MINOR   the rev 3 changelog's `Annn` labels: A22, A23, A24,
                             A26 and A30
                             Remapped: A22's two halves rejoined, A23 given back its
                             own item, A24 written out (rev 3 described it nowhere),
                             and A26/A30 unswapped. A warning under the paragraph says
                             the labels moved, so a closure audit run against an older
                             copy does not re-derive the same four errors. Each item's
                             SUBSTANCE was checked in the plan rather than inferred
                             from the label: A22 at §4's header, A23 at step 5c's
                             marker, A24 at step 5c's written-out T1, A30 at step 8b's
                             `Select-String` locator
             [x] F6  MINOR   W2.5's surviving "sub-second", withdrawn in 5.3
                             The cell now carries the window's CONTENT and cites P100,
                             the same replacement 5.3 made, plus a note that rev 2
                             wrote the figure and rev 3 withdrew it in one place only.
                             VERIFIED by re-running the leg's own census: `sub-second`
                             now returns EIGHT lines and every one is the plan quoting
                             the phrase to retract it or recording that it did, at
                             L89, L282, L286, L427, L553, L984, L4233 and L4574. Zero
                             assert it. A `sub.?second` regex returns the same eight,
                             so this is not a hyphenation miss
             [x] F10 MINOR   5.4 route 1's `grep | sed` in a `powershell` fence
                             Replaced with the `Select-String` / `-replace` equivalent,
                             which needs no external tool, and given a labelled count
                             so `flag_lines = 0` is legible instead of silence. RUN on
                             this host: it printed `flag_lines = 0`, which is the
                             correct pre-deploy answer, and re-confirmed that `grep`
                             and `sed` both resolve NOT FOUND while `docker` resolves.
                             The redaction is called out as the whole of the
                             protection, because this block runs under incident
                             pressure against `.env.prod`
             [x] ⛔ **RUN ALL 46 POWERSHELL BLOCKS.** This is not a finding and it is
                    the highest-yield item on the list. Both of rev 3's blockers were
                    commands nobody had executed, and F8 was byte identical in rev 2,
                    so it passed two full councils and a cold read. Reading does not
                    find this class. Record the result per block.
                    DONE 2026-09-09. **The count is 46, not 43**: rev 4's own edits
                    split step 7 into 7a/7b/7c and replaced the F7 and F10 blocks,
                    which added three. Counted mechanically rather than by eye, by
                    extracting every ```powershell fence to a file and re-running the
                    extractor after the edits below: `powershell_blocks = 46` both
                    times. 43 of the 46 were EXECUTED; the three that were not are
                    named in the record and each is a production action this session
                    has no business taking. **Seven defects came out of it, RB1 to
                    RB7, every one of them invisible to reading, and all seven are
                    applied to the plan.** The per-block record is §0.8. The `RB`
                    prefix avoids §2's own R1-R16 rejected-options rows.
REV 3 ITEMS: [x] 1 A1 directive_run_start fall-through, arm 7, docstring
                   O4-4 body, docstring and scan-limit prose; step 3b is now NINE
                   arms (arm 7 restated, 8 and 9 are a boundary pair); T0's row;
                   new mutants M4b and M4c; O4-13 heading recounted
             [x] 2 A4 confidence_explicit through _signal() and T3 arm 6
                   new premises P88 (the two-key conjunction) and P89 (mech sets
                   it True); _signal() gained the parameter; arm 6 passes True
             [x] 3 A11 step 5 expected-red table, per arm, first failing statement
                   and exception type; the non-mech control is marked green at
                   red; the KeyError is named as a KeyError; rev 2's unreachable
                   "MECH_POSITION_OPEN already passes" claim is retracted
             [x] 8 A5 T1b (kills M8) and T9 (pins step 6d) added at steps 5d/5e;
                   M8's killer corrected, M8b added; O4-13 now eleven tests
             [x] 4 A3+A6 commit bodies, ss0.7, main.py:5670, ruff in step 1
                   the five over-72 bodies re-wrapped with the same words; all
                   EIGHT messages now exit 0 on commit_msg_check.py, measured,
                   and ss0.7 carries the extraction loop that measured them
                   plus why eight is the whole set; new step 1c deletes the
                   orphaned import with labelled before/after counts; step 1's
                   verify gained `ruff check --no-cache src`; P90 (the counts)
                   and P91 (F401 fires, measured through --stdin-filename)
             [x] 5 A2 criterion 5
                   rewritten to the persisted payload (all three keys) plus the
                   dashboard row's PRESENCE, with the marker's real surface
                   named as normalize_signal_full; the live SIGNAL_CREATED
                   frame is now stated NOT to carry it, with the three wrong
                   "fixes" pre-empted; new premise P92 (the WS server strings
                   the event at publish time), which O4-6 was missing and now
                   cites beside P4
             [x] 6 A9 the four @().Count gates
                   every count in steps 0b, 0c and 8 is now @( ).Count behind a
                   Write-Output label, and the STOP gates print the offending
                   ids under the count; new premise P93, measured on this shell
                   (5.1.26100.9444), with the String-vs-PSCustomObject trap
                   written into 0c so a re-check does not dismiss it
             [x] 10 A13+A14 rule_agreement and the run_start diff
                   done HERE, out of order, because A14's fix rewrites the same
                   step 8 lines A9 touches. A14: the diff compares only ids
                   present in BOTH via ContainsKey, counts added_ids
                   separately, and says a non-zero added_ids is the change
                   WORKING rather than STOP S6. A13: rule_agreement now needs
                   BOTH sides resolved before it counts a disagreement, and
                   reports the two unresolvable populations on their own lines;
                   S15 and step 13's bullet list say only `disagreements` fires
             [x] 7 A7 step 3 verify split
                   TWO commands, because pytest ABORTS the session on a
                   collection error and rev 2's `2 failed, <n> passed, 2
                   errors` therefore ran NO test at all; measured four ways on
                   pytest 9.0.2 and the four summary lines are tabled in step 3.
                   Command 1 is the two import-failing files, expecting
                   `Interrupted`, `2 errors` and exit 2, with a paragraph saying
                   that IS the pass. Command 2 is the other two, expecting
                   `2 failed, 6 passed` and exit 1, with the 6 measured rather
                   than left as <n>. --continue-on-collection-errors DOES
                   produce rev 2's line and is deliberately not used: it would
                   have to be dropped again at step 5 and, carried forward by
                   habit, turns a later import mistake into a false clean.
                   New premises P94 (the abort, four ways) and P95 (the
                   golden-snapshot file collects exactly four tests)
             [x] 9 A8+A18 ss5.4 rollback rewrite
                   rewritten as a comparison table plus two numbered command
                   sequences with expected outputs. A8: rev 2's "route 2 keeps
                   the cohort data" is RETRACTED as exactly backwards, because
                   6b/6c add _mark_reemission and the withholding in one
                   commit, so route 1 is the route that keeps it; and route 2
                   now reverts TWO commits, newest first, because step 5's
                   tests are committed separately and reverting step 6 alone
                   leaves 13 arms red. A18: the three services and their
                   containers are named, the recreate command is written out
                   with a table saying what each flag stops happening, the
                   `restart` trap gets its own STOP with the live stack as the
                   demonstration, both routes get a post-rollback verify ending
                   at the ROW rather than at the env var, and the latency is
                   12 s of measured recreate for route 1 against an explicitly
                   UNMEASURED build for route 2. New premises P96 (the overlay
                   binds WS_HOST and a bare recreate darkens the dashboard),
                   P97 (CADDY_DOMAIN is not in .env.prod and aborts compose)
                   and P98 (the create/start split, measured on the live stack).
                   The retraction cites O4-9's own sentence, which had said the
                   right thing about the flag for three thousand lines while
                   ss5.4 said the opposite about the route
             [x] 11 A16 one STOP list (done early: the rest cites S-numbers)
                   ss0.6 now holds the whole table, S1-S11 keep their numbers,
                   S12/S13 are the old ss0.6-only entries, S14/S15 are new;
                   ss5.2 is a pointer
             [x] 12 A17 step 6c written out
                   Both halves of step 6, because 6c cannot be checked without
                   6b. 6b is now three ORDERED edits and prints
                   `_first_loop_broadcast_suppressed` and `_mark_reemission`
                   whole, each with its two function-local imports inline, plus
                   the warning that `datetime`, `timezone` and `logger` are
                   ALREADY at module level (`main.py:11`, `:20`) and must not be
                   imported again. 6c prints
                   `_persist_and_deliver_live_signal`'s complete post-step-6
                   text and says to COMPARE rather than retype it: anything
                   differing beyond the three named changes means step 1 was
                   applied wrongly. The three-row placement table went in FALSE
                   on the first pass, claiming all three placements were pinned;
                   checked and corrected to one pinned and two pinned by
                   NOTHING, each carrying the reason a test there would be wrong
                   to add (D497: it would assert on structure, not behaviour)
             [x] 13 A12+A15+A19 P86, P69, R10, P70, and the reordering mutant
                   A12: P86 cited P30 and P40, which resolve inside ss2 to
                   `on_signal_update`'s early return and a refutation of the
                   Fable leg's B1; the rows holding 71 and 176 are rev 1's, in
                   ss2Z, which forbids citing itself. Replaced with the
                   one-line Import-Csv query over step 0b's CSV that returns
                   `71 of 176`, so P87 and STOP S11's band now rest on
                   something runnable. ss5.3 cited P69 for the cluster's
                   LOCATION, which P69 does not claim: moved onto P68's
                   `590-603` band of 64 and P67's 602.403 s, with P69 kept for
                   the margin it does support. A15: R10's reason was FALSE,
                   `if broadcast_low: return False` is the gate's SECOND
                   statement and it un-suppresses; the conclusion survives
                   because T4 arm 3 already IS the ordering test, and the
                   reordering mutant is now M9b, killed by that arm. Seventeen
                   mutant rows counted, heading moved from sixteen. A19: P70
                   was labelled measured for a body it never ran against;
                   split into P99 (the measurement, rev 1's walk, 176 of 176)
                   and P70 (the inference onto O4-4, which adds the scan limit
                   and `_as_utc` and whose last three lines rev 3 changed
                   again). P71, OPEN and W2.1 follow the split
             [x] 14 A20 and the minors A21-A30, which closes the fourteen-item scope
                   A20: a new step 10b, "hand back, THE IMPLEMENTER STOPS HERE",
                   between steps 10 and 11, carrying the four-command block, the
                   six-row report table and who runs 11, 12 and 13. Its expected
                   output went in as "ten commit lines" and was WRONG; scanned
                   the step headings and found EIGHT, steps 0, 7 and 9 writing
                   no commit, which S14 already said. A21: the residual marking
                   window's CONTENT is verifiable even though its width is not,
                   so P100 replaces rev 2's unmeasured "sub-second" with two
                   Telegram sends and two DB round trips, each line-cited.
                   A22: ss4's header now fixes the order, change then verify
                   then STATUS then one commit. A25: step 9's and step 11a's
                   expected outputs, the Vale one written from
                   `scripts/vale_changed.py` after guessing its format wrongly.
                   A27: R15 and R16 wore `mechanism` over document citations;
                   added a FIFTH label, `ruled`, rather than forcing a fit, the
                   same move A19 made for P70. A28: P75 held three claims
                   against one evidence cell; split into P75, P101, P102 and
                   P103, and TWO of the three were false: the file is 45 lines
                   not 46, it holds SIX tests not five, and
                   `_low_tier_broadcast_suppressed` has never been passed a
                   `SimpleNamespace`. P50 carried the same false half and is
                   retracted in place; T4 and step 5a say six. A29: "No blockers
                   are open" split into Coverage and Status. The open item from
                   the adjudication: step 13's "expected 0" is now qualified as
                   an agreement claim that says nothing about coverage, since
                   the `unknown` rate is unmeasured before deploy and step 12's
                   `class` column is the first read. Section 2 numbering
                   verified by measurement: P1-P104 contiguous, no duplicates,
                   R at 16. ⚠️ **Rev 3's run said P1-P103 and rev 4 added
                   P104**; the count is re-measured at the end of ss2 rather
                   than incremented. That check's first run reported zero rows because
                   `Get-Content` decoded as cp1252 and its `ss` anchor never
                   matched; the note at the end of ss2 records it
LAST UPDATED: 2026-09-10, **every named trigger has now fired and the only thing left is the
              operator's word**. The last unmeasured item on the manifest was ee's new options read
              and it is cheap enough not to gate the deploy, recorded under (3) with the denominator
              it is read against. The ledger-version race I raised with ee does not exist: the
              version is written by the running code, so it travels with their step 7's own green
              commit and constrains no deploy timing, also under (3). My standing recommendation is
              therefore to ship rather than wait again, in a window I pick, on two preconditions
              that are both mine: e2's B5 mutation window closes and I take a clean `git status`
              myself against the `9264fdc5` baseline, and I announce to BOTH peers before the build.
              Manifest re-measured at `10f5e835` and still 42.
              Before that, 2026-09-10, **F3's fix is shipped as D558 and gate (1) is CLEAR, so no technical
              blocker is left**: gates (1) and (2') in `NEXT`. Red `a1f7d19e`, green `302f3fd0`, arm
              `e44df8ba`, allocation `4b0d2572`. Three mutants and the first pass killed one of
              three: deleting the guard and swapping the reported sides both survived 18 arms, which
              says a test asking only whether a report EXISTS has not tested the report. Gate (1)
              re-measured empty on every shipped path after e2 landed `94dec8df` and `9264fdc5`,
              rather than taken from their message. What remains is the operator's scope call under
              (3) and the operator's word on the deploy itself, which has never been given.
              Before that, 2026-09-10, **F3 is adjudicated and every review gate is now closed**: gate (2') in
              `NEXT`, on the operator's word. The finding is real and its severity is inverted. The
              ladder is planned off `signal["confidence"]` at `:3816`, after `:1611` writes it, so
              the label and the cap agree and the PAYLOAD is the outlier, which makes it a reporting
              defect rather than a risk one. The leg's smallest fix would move the disagreement onto
              the label/cap pair that is currently correct, so it is rejected in that form. Measured
              at 0 of 82 GC enforce emissions with the re-decision demonstrably firing on 10, and the
              same expression finds 4 divergences on ES shadow rows in the same query, so the zero
              discriminates. Taking the enforce-mode divergence logger; the choice of canonical tier
              goes to the operator. Gate (1) is re-armed and is now the only technical blocker.
              Before that, 2026-09-10, **F1 is fixed and the gates were measuring a disabled check**: gate (2'')
              in `NEXT`, fixed at `a43df71c`. F1 held on its own terms, and verifying it rather than
              accepting it found the larger fact underneath: `H4_RISK_UNDER_MIN_T1` reads 0 of
              19,118 because the floor predicate is ABSENT from the running image, both the
              `min_t1_ticks` field on the emission inputs and the reason code itself, and the two
              commits that carry it postdate the image. (This line said the field reaches the
              inputs as 0 until the `bf` session refuted it; corrected in the (3) block, where the
              re-measurement is recorded.) So the gates said the check
              cannot fire, not that the geometry is sound. Gate 0 now reads the gates map, which
              caught 3 masked failures immediately. The deploy forecast falls out of it: about 19%
              of GC emissions should stop, which is the fix landing rather than a regression. One
              blocker closed, no plan text moved.
              Before that, 2026-09-10, **the council leg reported and the hold moved onto a measurement**: the
              head of `NEXT`. SOUND-WITH-FIXES, 0 blockers, so gate (2) closed and gates (2') and
              (2'') opened in its place, both narrower. F3 is the one live-behaviour finding and
              `ca2d043d` postdates the running image by three days, so the deploy is what would make
              it real and it should be adjudicated before rather than after. F1 makes step 12's
              forward gate a false-clean instrument and is now a prerequisite for that step rather
              than a D552 item. Gate (1) cleared itself while this was written. Two measurements and
              two blockers, so no plan text moved.
              Before that, 2026-09-10, **a fourth deploy gate recorded, and it is the silent one**: the head of
              `NEXT`. W6 step 2 is a client-first package in two halves whose producer half lands on
              this manifest, and the owning session reports that an inverted order fails with no
              error at all. The gate is both-halves-or-neither, not tree-cleanliness. Two of the
              three earlier blockers cleared on their own while this was being written, which is the
              self-clearing property those entries claimed, observed: `59e74fda` took the frontend
              clean and `58f08f09` landed the options green.
              Before that, 2026-09-10, **the deploy hold re-stated on what actually blocks it**: the STATUS block
              and this field. The hold was written here as SCOPE and that was only ever the reason
              for asking the operator. Two harder blockers are now recorded ahead of it, neither of
              them this session's work: the tree is dirty on paths the deploy ships, and D548's
              second council leg is still running over the live emission path. The manifest was
              recomputed at **37** against an unchanged image, up from the 34 this block carried,
              which is the recompute-at-decision rule demonstrating itself. **One finding is new
              and is not a restatement**: `scripts/deploy.ps1:334` builds the SPA from the working
              tree, so `frontend/` is a shipped path that no Dockerfile derivation can see, and a
              manifest-clean tree can still be dirty on something the deploy ships. Full mechanism
              in `tasks/lessons.md` under 2026-09-10. A measurement plus a blocker, so no plan text
              moved.
              Before that, 2026-09-10, **step 11a measured and the merge refused**: the STATUS block, this field,
              and the head of `NEXT`. The three pre-deploy reads are run, the D340 comparison was
              written from AGENTS.md rather than quoted from this plan's table and reproduces it
              exactly, and the deploy manifest is derived rather than transcribed. The merge is
              blocked by nine files another session had staged in the shared index, which is an
              index-safety refusal rather than a conflict; both the mechanism and the workaround
              that must NOT be used are recorded at the head of `NEXT`. A measurement plus a
              blocker, so no plan text moved.
              Before that, 2026-09-10, **step 10b closed and the work handed back**: the STATUS block, this
              field, and the head of `NEXT`. The four hand-back commands are run, and the merged
              seventeen-row mutation table is the tracked
              `docs/o4-implementer-handback-2026-09-10.md`. The implementer's part-2 report stays
              ignored inside the worktree, which is why the merge had to be written out first.
              Before that, 2026-09-10, **steps 8, 9 and 10 closed in-session**: the STATUS block, this field, and
              the head of `NEXT`. Step 8's commit is on the branch at `1e3bb2e2`; step 10's is on
              `main` together with this file, which is a deliberate deviation the `NEXT` head records
              and explains. A workflow record plus one allocation, so no plan text moved.
              Before that, 2026-09-09, **the implementer dispatch, launched**: the STATUS block, the
              stale "neither the worktree nor that file exists yet" sentence in `NEXT`, and the new
              `NEXT` item `0aaaaa`. A workflow record rather than a revision, so no plan text moved.
              Before that, 2026-09-09, **rev 7a**: this document's own version header, which still
              read "Revision 6" after rev 7 shipped, committed at `402216be` together with the new
              `tasks/o4-implementer-brief.md` and the `.gitignore` block for `opencode.json`.
              ⚠️ **Rev 7a was itself missing from this field until the dispatch swept it**, which
              makes it a sixth instance of the shape and the second one inside the same fix.
              Before that, **rev 7**: the three minors of round 6's ACCEPT, applied. In file order
              they touch the round table, the STATUS block, two boxes inside `REV 6 ITEMS`, `M9`'s
              cell in O4-13, step 7a's ordinal paragraph, §5.5's Status bullet, `LAST UPDATED`,
              `NEXT` and `OPEN`, plus the new `REV 7 ITEMS`. §5.5's bullet is the only one that is a
              deletion rather than a correction: every verdict count comes out of it and the round
              table becomes the single authority. Before that, **round 6's dispatch**: the STATUS
              block, `NEXT` item 0aaa and `OPEN`, a workflow record rather than a revision. Before
              that, **rev 6**: the eight findings of round 5's partial single leg, applied.
              In file order they touch this header and the "what changed" section, the round table,
              the STATUS block, §3's preamble, step 7a (two paragraphs, both replaced by tables),
              step 11a (the expected-output line and the "saves you" clause) and §5.5's Status
              bullet, plus two retraction notes inside `REV 5 ITEMS` so a superseded box does not
              read as a live instruction. Before that, **rev 5**: the six findings of round 4's
              single leg. In file
              order they touch §0.5 (`docker compose config` named), §0.8 (five block rows and
              `RB5`'s site list), the rev 1 adjudication map's P104, §3's preamble, step 7a, step 11a
              and the new §5.5, plus the header, the round table and the STATUS block. Before that,
              round 4's dispatch and its returned verdict; before that, rev 4, which is
              `3d134558`, `1501a959`, `c5b20804`, `09f414e2` and `72c95950`. Before that, the whole
              file is rev 3 and on disk. In order: the header, the round
              review table, the fourteen-item rev 3 changelog, the rev 2 changelog kept as
              history, the ten-item rev 1 adjudication map, the four-rulings box,
              `## 0. The implementer contract` (0.1 to 0.8, with the whole STOP table now in
              0.6 and rev 4's per-block run record in the new 0.8),
              `## 1. Goal and success criteria` (six criteria),
              `## 2. Premises` (2.1 to 2.8, FIVE evidence labels, P1-P104 and R1-R16; the
              count is verified by measurement at the end of the section, not assumed),
              `## 2Z` (rev 1's premises table, quarantined and marked, nothing deleted),
              `## 3. Decisions` (O4-1 to O4-13, including O4-6b and O4-8b, the test table
              T0-T9 plus T1b, and the seventeen-mutant table), `## 4. Steps` (steps 0 to 13 plus
              the new step 10b hand-back, every code block and every test written out in full),
              `## 5. Risks and escalation` (5.1 to 5.5, with 5.2 a pointer to 0.6's S1-S15 and
              5.5 the coverage-and-status pair rev 5 gave a heading),
              and `## Working notes` (W2.1 to W2.7, then W1 holding every earlier leg's
              material unchanged).
TOOLS: ⚠️ **Two different sessions wrote this file and they had different tools, which is why some
       claims here are re-runnable and some are not.** The rev 2 planning leg had NO SHELL: Glob,
       Grep, Read, Write, Edit, WebFetch, WebSearch, so every rev 2 `measured` row is attributed to
       the leg that ran it and every one has a step in §4 that re-runs it. The rev 3 edits were made
       in the orchestrating session, which DOES have a shell, and every rev 3 row dated 2026-09-09
       and labelled `measured` was run here, in PowerShell, with its output in the row. Bash was not
       used: it has silently no-opped on this host four times in two weeks and its false answer is a
       false CLEAN. Every command written into §4 is still an instruction for the IMPLEMENTER, never
       a record that the planner ran it.
DONE: rev 3 is committed path-scoped at **`08dd02c4`**, one file, 1,501 insertions and 255
      deletions, pushed to `origin/main`. This line was added by the commit after it, which is why
      `08dd02c4` itself does not name its own sha. Rev 1 is recoverable whole at
      `git show fc68947d:tasks/o4-reemission-split-plan.md` and rev 2 at
      `git show 532d8516:tasks/o4-reemission-split-plan.md`. ⚠️ **That address was written as
      `08dd02c4^` and is corrected here, because the parent is not this file's commit.**
      `08dd02c4^` resolves to `e4268ae0`, which is another session's mech-calendar commit; the
      plan file's own rev 2 commit is `532d8516`, and the two revisions of THIS file are byte
      identical, verified by comparing both `git show` outputs. Use `532d8516`, which is also the
      revision the two rev 2 review legs cite their line numbers against. No source, test or script
      file has
      been touched: rev 3 is a plan revision and nothing else. `python scripts/vale_changed.py`
      returned `0 on changed lines` before the commit.
NEXT: ⛔ **THE MERGE IS DONE. THE ONLY REMAINING ACTION IS STEP 11b, `.\scripts\deploy.ps1`, AND IT
      NEEDS THE OPERATOR'S WORD BEFORE IT RUNS. DO NOT RUN IT ON A RESUME WITHOUT THAT.**
      The merge landed at **`fe8f34a5`** (`--no-ff`, seven commits, 19 files, +990/−46) and is on
      `origin/main`. **The suite is green on the merged tree**: 7864 passed, 1 skipped, 26
      deselected in 247.69 s, `ruff --no-cache` clean. Nothing in this plan is outstanding.
      🔑 **WHY IT IS HELD, because the reason is not a failed gate and a cold reader will otherwise
      just run it.** Every gate the plan asks for is measured and clean. Three things hold it and
      the first two are hard blockers that no authorization clears.
      ⛔ **(1) THE TREE IS DIRTY ON PATHS THE DEPLOY SHIPS.** `docker build` copies the working tree
      and not `HEAD`, and `.dockerignore` excludes `tests` but not `src`, so a build launched now
      ships whatever is uncommitted with the test that would kill it left out of the image by
      construction. **And `frontend/` is a shipped path too**, because `scripts/deploy.ps1:334`
      builds the SPA from the working tree into `dist.next` and swaps it into the live-served mount,
      which no Dockerfile derivation can see. ✅ **CLEAR as of the last reading, and it cleared
      ITSELF.** It read `src/booksmart/options/{engine,expiration_ledger,repository}.py` plus eleven
      paths under `frontend/`, all greens in flight one commit behind their own red; `59e74fda`,
      `58f08f09` and the `engine.py` commit landed them and no one reverted anything. **Do not revert
      another session's uncommitted edit to clear this and do not wait on one either**; refusing to
      build is a complete defence that deletes nobody's bytes. ⚠️ **And a clean reading here expires
      immediately**: the owning session says `frontend/` goes dirty again several times today, the
      read is instantaneous and the build is minutes, so **re-read at the moment of building, after
      the announce**. Mechanism, the mutation-pass window, the frontend half and the reachability
      narrowing: `tasks/lessons.md`, 2026-09-10.
      🔑 **`tests/` is NOT a shipped path and a dirty test file is not a blocker**, by the same
      reachability argument that took ten of the eleven frontend files off this list: `tests` is
      absent from the derived manifest AND excluded by `.dockerignore`, so it cannot reach the image
      by either route.
      ✅ **(2) D548's SECOND COUNCIL LEG HAS REPORTED: SOUND-WITH-FIXES, 0 BLOCKERS, 4 major, 4
      minor**, `fable-code-reviewer`, report committed at `544bbefa`. ⚠️ **That is the LEG'S claim
      relayed by the owning session and NOT their adjudication**, which had not started when this
      was written, so no finding here is settled. Do not adjudicate it from this session.
      ✅ **(2') F3 IS ADJUDICATED AND CLOSED, on the operator's word of 2026-09-10 ("continue, you
      can adjudicate yourself"). The finding is REAL, its severity is INVERTED, and the fix it
      proposes is WRONG IN DIRECTION.** F3 says `ca2d043d`'s stated justification, that
      the second net equals the first, is false when a clamp moved T1, because the clamp runs before
      the first decision and the re-planned ladder is never re-clamped; the consequence claimed is
      that `signal["confidence"]` is set from the first decision and never updated while the recorded
      `emission_decision` may carry a different final tier, so the tier on the card and the tier in
      the row can disagree. It is contingent on four conditions holding at once (enforce mode, a
      re-tier that moves the risk cap, a T1 a block clamped, a net within 0.5 of a boundary) and the
      leg says it did NOT measure it end to end. 🔑 **Measured here rather than assumed:
      `ca2d043d` is `2026-09-10T05:05:08+02:00` against an image of `2026-09-07T06:28:59Z`, so it
      postdates the running image by about three days** and is one of five commits touching
      `orchestrator.py` since it, which is why it was worth adjudicating before the deploy rather
      than after: before, it is a code question against a diff; after, it is a live-path question
      against a running system.

      **The mechanism is real and correctly located.** `signal["confidence"]` is written from the
      FIRST decision at `orchestrator.py:1611`, and nothing rewrites it once the re-decision is
      adopted at `:1657-1658`. The only other assignments in the file are `:1474` (the veto
      downgrade, upstream of all of this), `:3617` and `:3649` (both in brief parsing). So the row
      keeps tier X while the payload keeps tier Y, exactly as the leg says.

      ⚠️ **But the leg's REASON for calling it unmeasured is wrong, and the correction is worth
      having because it names a real instrument that already exists.** `:1689` reads
      `emission_decision.final_tier != signal.get("confidence")`, which is precisely the comparison
      F3 says nothing performs. It fails to refute F3 for a different reason than the leg gives: it
      sits in the `elif` at `:1687`, the sibling of `if self._emission_mode == "enforce"` at
      `:1607`, so it is the SHADOW branch and cannot run under F3's own first precondition. Three
      tests assert the same invariant (`tests/signals/test_emission_wiring.py:325`, `:348`, `:382`),
      none of them on a clamped re-tier fixture. The clause survives, on a narrower footing than the
      leg gave it.

      🔑 **THE SEVERITY IS INVERTED: TWO OF THE THREE CARRIERS AGREE, AND THE OUTLIER IS THE
      PAYLOAD RATHER THAN THE ROW.** F3 reads the card, the row's `confidence` column AND the
      geometry as carrying X against a payload carrying Y, which makes the row sound stale.
      `_apply_mechanical_geometry` passes `tier=signal.get("confidence")` into `plan_trade_geometry`
      at `:3816`, and it runs at `:1618`, which is AFTER `:1611`. So the ladder is planned under X's
      cap and the label the trader reads is also X. The pair that carries risk meaning is
      self-consistent, and what diverges from it is the recorded decision. This is a reporting
      defect, not a risk defect.

      ⛔ **Which is why the leg's "smallest fix" is rejected in the form given.** Writing
      `signal["confidence"] = redecided.final_tier` moves the published tier to Y while the ladder
      stays capped at X, putting the disagreement onto the label/cap pair that is currently correct.
      Only LOW is capped (`geometry.py:372` returns `low_risk_cap_ticks` for LOW and `None` for
      MEDIUM and HIGH), so the state it creates is a ladder planned under the LOW proximity cap and
      published as MEDIUM: conservative on risk, wrong on the label. The leg does not commit to it,
      offering a second re-plan as an alternative and calling the choice a design call, but the half
      it labelled smallest is the broken half.

      📊 **Measured, and unlike the H4 zero under (2'') this zero is a real one.** Over
      `booksmart_data.signals` where `payload->'emission_decision'` is an object, GC enforce is 82
      rows, and `confidence` equals `payload->'emission_decision'->>'final_tier'` on **all 82**. The
      path is not cold: `_retier_moves_the_cap` is true (exactly one side LOW) on **10** of those
      82, being 7 MEDIUM-to-LOW, 2 HIGH-to-LOW and 1 LOW-to-MEDIUM, so the re-decision at `:1647`
      ran ten times and moved the tier on none of them. **The control sits in the same query rather
      than in an argument:** the identical expression finds **4** divergences on ES shadow rows,
      where `:1611` never runs and the disagreement is the ordinary LLM-versus-code one that `:1689`
      exists to log. An instrument that discriminates in one cell and reads zero in the other is
      reporting an absence rather than failing to look. Re-runnable SQL:
      `scripts/sql/d548_forward_gates.sql`, Gate 4.

      **It is user-visible on the day it fires.** `frontend/src/features/intel/DecisionPanel.tsx:93`
      renders the payload's `final_tier` as a badge while the card renders the row's `confidence`,
      so one signal would show two tiers on one screen.

      ✅ **What I am taking, because it presumes nothing about the design call:** the enforce-mode
      counterpart of `:1689`, a divergence warning after the re-decision adopts `redecided`. It
      changes no behaviour, it matches the two divergence loggers already in this function (`:1594`
      and `:1691`), and it closes the clause F3 actually established, which is that nothing reports
      the disagreement. ⛔ **What goes to the operator, and is NOT mine:** WHICH tier is canonical
      after a re-decision. That decides whether the real fix re-plans the ladder a second time or
      stops the payload overwriting the tier, and its product is a rule a human reads. At 0
      occurrences in 82 emissions it does not need to ride this deploy.
      ✅ **SHIPPED 2026-09-10 as `D558`, red then green then armed.** Red alone at **`a1f7d19e`**,
      failing on its last assertion only with the row at LOW, the payload at HIGH and `calls["n"] ==
      2` proving the re-decision ran. Green at **`302f3fd0`**, twelve lines: one `logger.warning`
      guarded on `emission_decision.final_tier != signal.get("confidence")`, placed immediately
      before `:1684`'s comment so it fires only on the published path. Arm at **`e44df8ba`**.
      🧪 **Three mutants, three killed, and the first pass killed only ONE of them, which is the part
      worth carrying.** M1, `!=` to `==`, died immediately. **M2, deleting the guard so it logs
      unconditionally, SURVIVED all 18 arms**, and it is a real defect rather than a technicality: on
      the measured window it fires on all 82 GC enforce emissions instead of none. **M3, swapping the
      two reported sides, also SURVIVED**, because asserting the marker string alone says nothing
      about which tier the line names. 🔑 **Both survivors are the same lesson from opposite ends: the
      entire product of this change is a report a human reads, so a test that only asks whether the
      report EXISTS has not tested it.** The arm adds a control at the identical seam holding the tier
      instead of moving it, plus `row=LOW` and `payload=HIGH` on the positive case; the whole set was
      re-run afterwards, since a new guard can unpin an old one, and M1 then died on both arms.
      🔬 **A FOURTH MUTANT, CHOSEN BY ANOTHER SESSION AND AIMED AT A LINE THIS TEST WAS NOT WRITTEN
      FOR, ALSO DIED ON IT, AND THAT IS BETTER EVIDENCE THAN THE THREE ABOVE.** The `bf` session ran
      their D548 `M-C` in a worktree detached at `f69f0e84`: delete the single re-stamp at
      `orchestrator.py:1658`, the line that writes `signal["emission_decision"] =
      emission_decision.to_json()`. **Exactly one test failed and it was
      `test_enforce_reports_a_re_decision_that_moved_the_published_tier`**, this plan's own D558
      positive arm, at `1 failed, 2071 passed` against a `2162` control over `tests/signals`,
      `tests/ai` and the formatter files. Their numbers reconcile, `2072 + 90 = 2162`, which is the
      check that a mutant run was not quietly narrowed against its control. 🔑 **Why it is stronger
      evidence: my own three mutants were chosen by the person who wrote the test, which is
      circular in exactly the way `pin-the-defect` warns about, and this one was not.** It also
      lands the doctrine's own clause squarely: `bf` mutated at `:1658`, a seam the consumer reads,
      rather than at the logger at `:1684` that the test names, and the test still caught it,
      because it asserts on `signal["emission_decision"]["final_tier"]` rather than on the shape of
      the code. F2 closed with no new test as a result, so `test_emission_wiring.py` and
      `orchestrator.py` were never touched by that leg.
      ✅ **Full gates at `e44df8ba`: `7924 passed, 1 skipped, 26 deselected in 236.09s` at exit 0, and
      `python -m ruff check --no-cache src scripts tests` clean at exit 0.** ⚠️ **Do not read 7924
      against the ee session's 7921 as a discrepancy**: this tree takes commits from four sessions,
      my two arms account for 2 of the 3, and a test count measured on a shared tree expires
      backwards the moment anyone else commits.
      ✅ **(2'') F1 WAS A PREREQUISITE FOR STEP 12 AND IT IS NOW FIXED, AT `a43df71c`.** The leg
      reported that Gate 3 reads emitted signals only, so post-deploy GC ladders that H4 gates write
      no row and the query returns **the same zero whether the system is healthy or broken**. That is
      correct and it was verified here rather than accepted: Gate 3 selects from
      `booksmart_data.signals` and computes risk off `payload->>'entry_price'` and `stop_loss`, and
      the shape it looks for is the shape H4 removes, so its trigger was unreachable by construction.
      🔑 **Verifying it turned up something the leg did not have, and it is bigger than F1: THE ZERO
      IS VACUOUS, BECAUSE THE CHECK IS ABSENT FROM THE RUNNING IMAGE.** `H4_RISK_UNDER_MIN_T1` has
      fired 0 times in **19,118** attempts. The two commits that carry the floor, `a7225054` and
      `f0f24a5a`, are both **2026-09-10** against an image of **2026-09-07T06:28:59Z**. **So every
      figure these gates produce today says the gate cannot fire, which is a different claim from
      the geometry being sound, and the two read identically in the output.**
      ⚠️ **THIS PARAGRAPH NAMED THE WRONG MECHANISM UNTIL 2026-09-10 AND THE CORRECTION MATTERS FOR
      THE DEPLOY, SO IT IS KEPT VISIBLE RATHER THAN OVERWRITTEN.** It said the zero was caused by
      `orchestrator.py:2008` passing `min_t1_ticks=0` when `geometry_params is None`, with
      `EmissionParams` defaulting it to 0 and `_geometry_fails` treating 0 as disabling, since
      `risk < 0 * tick` is never true for an abs. That describes a predicate that EXISTS and is
      being fed a neutralising value. **The image has no such predicate.** Raised by the `bf`
      session and re-measured here from PowerShell inside `booksmart-booksmart-1`:
      `grep -rl --include=*.py min_t1_ticks /app/src` returns `main.py`, `signals/geometry.py`,
      `signals/construction.py` and `research/episode_outcomes.py` and **NOT**
      `signals/emission.py`; `H4_RISK_UNDER_MIN_T1` returns **nothing at all**; and the control
      `H4_GEOMETRY` does return `signals/emission.py`, so the grep reaches the file and the absence
      is real rather than a failed search. `git log -S` agrees from the other side:
      `H4_RISK_UNDER_MIN_T1` enters `src` only at `f0f24a5a`, and `min_t1_ticks` enters
      `signals/emission.py` only at `a7225054` and `f0f24a5a`. **Nothing passes a 0, because no
      field exists to receive one.**
      🔑 **What that changes, and it is a change of RISK CLASS rather than of conclusion: the deploy
      is the floor's FIRST EXECUTION, not a repair to one zeroed call site.** The 0-of-19,118 result
      and the vacuity conclusion both stand untouched. What does not survive is the softer reading
      the old sentence invited, that the mechanism was already live and merely mis-parameterised.
      It has never run in production at all, so there is no production history for it and Claim B
      below is a forecast about a code path with none.
      🔑 **The fix is measured, not argued.** Gate 0 gains a column reading
      `decision_json::jsonb->'gates'->>'H4'` rather than a reason string, because `to_json` never
      serializes `reasons`, so both existing columns can only see an H4 that came **first** in its
      gate order. It found **3** masked failures on its first run while both reason columns stayed
      0, two of them behind `H2_STOP_BREACHED`. Read it as a trip-wire, not a verdict: it cannot
      separate the min-T1 case from `H4_GEOMETRY`, so a non-zero means open the row.
      📊 **AND IT YIELDS THE DEPLOY FORECAST, which is the number to give the operator.** Over GC
      since 09-01: LOW is 6 signals with an empty band, MEDIUM is 15 of which **4 sit under the
      floor at 28, 18, 18 and 3 ticks**, every one recorded `H4 PASS` because the predicate is
      inert. Those 4 are exactly the shape D548 exists to reject, so **about 19% of GC emissions
      should stop the day this deploys**. A drop that size is the fix landing and must not be read
      as a regression. **Pre-deploy baseline to compare against, recorded 2026-09-10:** all four
      reason columns 0, `h4_failed_at_all` 3, `h4_passed` 375, 19,118 attempts.
      ⚠️ **THAT IS TWO CLAIMS AND THEY DO NOT SHARE A LABEL, per the one-row-one-claim rule.** Raised
      by the e2 session on 2026-09-10 and it is correct. **Claim A, measured:** 4 of 21 GC signals
      since 09-01 carry a risk under the 30-tick floor, at 28, 18, 18 and 3 ticks, all recorded
      `H4 PASS`. That is a query over rows on disk. **Claim B, inference, NOT measured:** about 19%
      of GC emissions stop when this deploys. B rests on A plus three things A does not establish,
      namely that the forward rate matches a trailing rate over **n=21**, that the deploy is what
      introduces the floor predicate at all (corrected 2026-09-10 from "puts a non-zero
      `min_t1_ticks` onto the emission inputs", which presumed a predicate the image does not
      carry), and that nothing else moves the population in the same window. At n=21, 4 successes is roughly 5% to 42% at 95%, so **treat 19%
      as the centre of a wide band and not as a threshold**. Step 12 tests B against the baseline
      above; it does not assume it.
      ⚠️ **(3) SCOPE, and this is the question the operator was actually asked.** The problem is what
      a rebuild SHIPS. The Dockerfile-derived manifest read **19** commits before the merge, **24**
      just after, **34** a few hours later, **37** on the reading before this one and **42** now,
      **25** of them touching `signals`, `ai`, `main.py` or `options`, plus **one migration**, 0046.
      Re-measured at `10f5e835` against the same image and it is **still 42**, which is the useful
      half of that reading: peers committed in between and the count did not move, so those commits
      are outside the image path set. Recompute it at the moment of deciding regardless; the last
      two readings before this one moved on an unchanged image purely because sessions kept
      committing.
      ⚠️ **The derived path set is `alembic alembic.ini config Dockerfile pyproject.toml scripts
      skills src` and it answers ONE question, which is what a REBUILD would ship.** It reaches
      neither `deploy/` nor `frontend/`, both of which go live without one, so the 42 is a floor on
      the change and not a description of it. Three other sessions are committing to this `main`
      continuously, so **the deploy is a four-session batch and this plan's step 11 was written as
      though it ships one rule**. That is a scope question the operator owns, not a coding decision.
      The precedent for a batch this size is a two-model council
      (`tasks/deploy-batch-2026-09-01.md`).
      ⚠️ **A THIRD SESSION'S PAYLOAD IS ON THIS MANIFEST AND IT IS NOT CODE-ONLY.** The `ee` session
      (mech-calendar) reports steps 0 to 6 complete and gated on `main`, green at **`58f08f09`** with
      7,921 passed, 1 skipped, 26 deselected and `ruff --no-cache` clean, plus a test-only guard at
      **`3f8f5401`**, and asks for no hold on their range. What a deploy fires from it: **migration
      0046** adds one nullable JSONB column, `expiration_ledger`, to
      `booksmart_data.options_snapshots`; the engine starts writing it; and **every options cycle
      gains a DB read**, `get_front_volume_baseline`, a 90-day scan of `options_snapshots` plus an
      aggregate grouped over strike rows. ✅ **NOW MEASURED ON PRODUCTION, 2026-09-10 12:05Z to 12:17Z,
      and it is CHEAP ENOUGH NOT TO GATE THE DEPLOY.** `EXPLAIN (ANALYZE, BUFFERS)` through the
      sanctioned psql path, 90-day literal cutoff, snapshot ids derived the way
      `_one_snapshot_per_session_day` picks them: GC 63 sessions and 53,179 strike rows at 987 ms
      planning plus 724 ms execution cold, 28 to 75 ms warm; ES 226,417 rows at 1,366 ms cold and
      134 ms warm; NQ 177,208 rows at 1,121 ms cold and 91 ms warm. Query 1, the snapshot ids, is 1
      to 3 ms, and all 14 chunks sit inside the window so a tighter bound would exclude nothing.
      📏 **Read against what already runs there**: once per pipeline run at `PIPELINE_INTERVAL_SEC`
      of 30 minutes (`engine.py:53`), against `options.pipeline_duration_ms` over three days of GC
      p50 2,850 / p95 7,560 / max 13,980 ms. ⚠️ **THAT 30-MINUTE FIGURE IS GC's AND THIS LINE SHOULD
      NOT BE READ AS THE RATE FOR ALL THREE, which is the same over-generalisation DE-62 caught one
      clause below.** ee's own measurement puts the ES gap at a median of **1200.18 s**, so if the
      read fires once per ES fetch it runs about 1.5 times as often there as the GC figure implies,
      against an ES cold cost of 1,366 ms and warm of 134 ms. **Still cheap either way**, which is
      why this does not reopen the gating question, but the frequency is unconfirmed on ES and NQ
      rather than measured: it turns on whether `get_front_volume_baseline` is called once per
      `options_fetch` job or once per pipeline, and that is inside `src/booksmart/options/`, which
      ee holds through step 7. **Put to ee 2026-09-10; resolve it from their answer, not by
      assuming the GC path generalises.** **So a cold call is about the size of one ordinary GC
      run and a warm one is a few percent of it.** It is awaited loop-side before
      `asyncio.to_thread`, so the loop keeps running and the stream consumer pauses exactly as it
      already pauses for `_load_oi_shift` and for the pipeline itself. ⚖️ **ee is NOT caching it and
      the DECISION holds, but the reason recorded here was wrong for two of the three products and
      is replaced.** It read: a cache keyed on the session day would move the pool's time-of-day
      pick, which is a correctness change, and one keyed on the 30-minute bucket never hits.
      **The second clause is GC-only.** GC's stream path gates on `_pipeline_due` at 30 minutes,
      but ES and NQ run off `main.py`'s `options_fetch` job at `options_config.fetch_interval_min`.
      Measured by ee over the three days to 2026-09-10 12:42Z from
      `booksmart_data.options_snapshots.fetched_at`: **ES median gap 1200.18 s, with 82 of 91 gaps
      under 30 minutes**, so a half-hour key would serve roughly one ES run in three rather than
      none. 🔑 **The surviving reason is the correctness one, and it is enough on its own**: the
      most a cache could save is that one ES read in three and nothing at all on GC, while any key
      coarser than the run's own instant hands a reused run a pool picked for an earlier time of
      day, 20 minutes off on ES. A saving that small does not buy a correctness change. Recorded by
      ee as **DE-62** at `ee037e31`, `docs/work-inventory.md:789`. ⚠️ **The one
      thing to carry forward is a MONITORING blind spot, not a cost**: `pipeline_duration_ms` is
      measured inside the worker, so this read is outside the metric and nothing would alert if it
      grew. Its growth is bounded by the 90-day lookback, which bounds the ROW COUNT and not the
      plan the planner picks once the table is larger; at 987 ms planning against 724 ms execution
      the surprise to watch for is a plan flip rather than linear growth, and ee is recording that
      as a deferred-evaluation row with the query and the 2026-09-10 numbers.
      ⚠️ **Its gate is a DATE, `2026-10-18`, and the session-count trigger both of us reached for
      first is UNREACHABLE.** Measured by ee against production: ES and NQ options history both
      begin `2026-07-20` while GC begins `2026-06-04`, and for ES and NQ the earliest row ever
      equals the earliest row in the window, so those two pools are small because their history is
      YOUNG and not because they poll less. **NQ is RTH-only, so it has no Sunday sessions**: 36
      session days against ES's 43 over the same span, and it may never reach GC's 63 at all. A
      gate on parity would therefore have waited forever on a condition that cannot arrive.
      `2026-10-18` is the date both products first fill the 90-day lookback, after which row count
      stops growing with history LENGTH, so a cost change from then on points at the query plan.
      🔑 **Record the row count beside the latency at the re-measure, because the discriminator is
      not clean on its own**: rows can still grow after that date if more strikes get listed, and
      cost that grew with rows is not a plan flip. This is the same denominator point the latency
      itself needed. 🔑 **A migration takes this
      batch out of the ordinary deploy-lag class**: `deploy.ps1` migrates from the freshly built
      image BEFORE it recreates, so rolling the image back on its own does not undo the schema.
      ✅ **THE VERSION QUESTION IS SETTLED AND IT PUTS NO CONSTRAINT ON DEPLOY TIMING.** ee asked
      to be told before a deploy that shipped their steps 4 to 6 without step 7, so they could bump
      the ledger version first; I answered that the announce-bump-commit sequence has to precede
      the BUILD and so needs lead time rather than a countdown. **That framing was wrong on both
      sides and ee corrected it: the version is written by the running code, so the discriminator
      is a property of the IMAGE and travels with step 7's own green commit.** Any image carrying
      4 to 6 without 7 writes version 1 whenever it ships; every image carrying 7 writes version 2.
      Nothing has to land before a deploy and nobody has to trust a lead time. The semantic case is
      the stronger one anyway: step 6 only ADDED a key, while step 7 changes what existing fields
      MEAN, since a block at DTE 1 or more can then report `total_open_interest` and `largest` as
      null for a coverage reason that a version 1 reader would assume impossible, and a `.get()`
      hides the key-presence tell. **So this row is closed and a resume must not re-raise the
      race.** ee began step 7 (prefactor, red, green) on 2026-09-10; if it lands before the deploy
      is authorised, production never carries a version 1 gated-looking row from this batch at all.
      **And the version is not the place to read whether the gate FIRED, which is a separate
      question with its own answer**: the ledger carries `open_interest_unavailable_reason`,
      non-null only where low coverage actually suppressed the open-interest data, and each
      suppressed block repeats it in `open_interest_withheld_reason`, the exception being 0DTE
      blocks, which keep their stale reason. A version says what the writing image COULD do; those
      fields say what it DID.
      ⛔ **(4) NOT ARMED YET, AND IT IS THE ONE THAT FAILS SILENTLY. W6 step 2 (D557) IS A
      CLIENT-FIRST PACKAGE IN TWO HALVES, AND A DEPLOY OVER A SPLIT COMMIT STATE INVERTS IT.** The
      client half is under `frontend/src/features/heatmap`; the producer half is under
      `src/booksmart/heatmap` and lands **on this manifest**. Reported by the owning session:
      **step 2 fails silently if the order inverts**, because the frame keeps the same size and the
      same `row_count`, so an old client simply draws 2048 ticks where 8192 are meant and nothing
      anywhere raises. **Step 1 was the loud version** and is not the precedent: `ring.write` refused
      the over-wide column. 🔑 **The risk is the SPLIT, not the order within one run**, since
      `deploy.ps1` builds the SPA and the image in one invocation and the ordering inside it is the
      script's own. **So the gate is not "is the tree clean" but "are both halves either both
      committed or both absent"**, and any split state is a hold whatever else is green. The owning
      session will report when the producer half lands, which is the moment this arms.
      ✅ **MEASURED, not accepted, because a claim that a deploy is SAFE is load-bearing in exactly
      the way a claim that it is urgent was.** The producer half is **absent**: `quantum`,
      `ticks_per_row` and `price_per_row` return **zero** matches across `src/booksmart/heatmap`,
      against a **23**-match control for `row_count` in the same directory with the same tool, so
      the zero is an absence and not a broken search. `column.py:41-43` still declares the header as
      `magic, version, flags, symbol_id, reserved0, epoch_ms, base_tick, row_count, scale_ref,
      mid_tick, level_count, dropped, tier, reserved1, source_count` over `<4sBBHIQiHHiHHBBH`, and
      the pack site packs literal zeros into both reserved slots. The client half's READ is
      committed at `59e74fda` and is inert only because it decodes that zero as the legacy one tick
      per row. 🔑 **So a deploy of the current commit is a heatmap no-op AND it puts the client in
      front, which is the order D557 requires.** That is a mild argument for going sooner rather
      than a trigger, and it does not touch gate (2).
      🤝 **AND THREE COMMITMENTS WERE MADE TO THE PEER SESSIONS, binding on whoever resumes.**
      Announce to both before any deploy so mutation passes can be parked and so they can reach a
      commit boundary; never build on a tree dirty on a shipped path whoever owns the edit; and treat
      a split W6 step 2 as a hold. **They are NOT holding anything for this session meanwhile**, by
      agreement, because no deploy time can be named until the operator authorizes. The standing
      recommendation to the operator is **later**, resting on (1) and (2), both short and neither
      this session's work.
      ⚠️ **Recompute the manifest at the moment of deciding; do not quote any number above.** It went
      stale twice inside one session with nothing deployed and nothing rebuilt, purely because other
      sessions kept committing. The command is in AGENTS.md, and the path list is DERIVED, never
      transcribed.
      ✅ **When it is authorized, everything it needs is already measured.** `env_prod_is_older_than
      _container = False`; D340 `differs_and_NOT_pinned = 0` on all five services that declare
      `env_file`, the one staged key being D536's benign `JOURNAL_SERVER_TIMEZONE`; all six
      live-from-the-tree paths already in force with 0 pending; all eight containers up and healthy.
      A refusal from the safety classifier is RETRYABLE and unstable, so count the attempts and
      report the count. Verify block: three labelled `Created|Status` lines all fresh and `running`,
      then exactly `suppress_env_lines = 0`, where a BLANK line is a FAILURE and not a pass.
      ⛔ **IT REFUSED ONCE AND THE MECHANISM IS WORTH KEEPING, BECAUSE THE REFUSAL LOOKS LIKE A
      CONFLICT AND IS NOT ONE.** `git merge --no-ff o4-reemission-split` answered `error: Your local
      changes to the following files would be overwritten by merge`, naming **nine files staged in
      the shared index**: `codex_gate7_output.txt`, `codex_gate7_prompt.txt`, the two
      `docs/trader-manual/sources/*.zip`, `docs/risk-manual/figures/fig-02-1-the-crossover.svg`,
      `rev8.diff.txt`, `rule_sim_output.txt`, `scratch_msg.txt` and `viz.zip`. **The branch touches
      none of them**: `git diff --name-only main...o4-reemission-split` returns 19 files and the
      overlap against `git status --porcelain` was **0**, while
      `git merge-tree --write-tree main o4-reemission-split` exits **0** with a clean tree
      (`0e63072d`). So the merge itself was conflict-free and the index was the only thing in the
      way. **A merge writes an entirely new index, and those nine were staged ADDITIONS present in
      neither tree, so the new index would not have carried them; git refuses rather than dropping
      them, which is correct.**
      ✅ **CLEARED, and by whom is the interesting half: nobody owned them.** All four live sessions
      checked independently and none claimed the nine; they were already `A` at `dcd20f7b`
      (2026-09-09T17:31), before any of these sessions started. They are unstaged now, nothing was
      lost (`git diff --name-only` over them returned empty, so the index blob and the working file
      agreed byte for byte and no version existed only in the index), all nine are on disk, and
      `git diff --cached --name-only` returns nothing. One reading wrinkle: the svg shows as
      `?? docs/risk-manual/figures/` rather than by filename, because git collapses a wholly
      untracked directory.
      ⛔ **Do NOT work around this if it recurs.** `git stash` is banned on this tree. The tempting
      workaround, merging in a temp worktree and then `--ff-only` in the primary tree, has the same
      failure mode with the safety net removed: a successful fast-forward rewrites the index too and
      drops the entries SILENTLY, where the refusal at least announces itself.
      🔑 **Re-run the overlap check immediately before the merge rather than trusting a reading from
      earlier in the session.** It measured **0** while the nine were the only dirty paths and **1**
      an hour later, the one being this file's own uncommitted edit, which is itself one of the 19.
      The commit of this progress log is therefore what clears the merge, and the check belongs
      after it. Two of the peer's commits also landed on `main` mid-session, `feba5605` and
      `61d518f7`, so the merge base moved as well; neither touches the 19.
      ✅ **STEP 11a IS COMPLETE AND IT CLEARS THE STACK.** All four timestamps printed, so the
      dead-shell fault did not fire: `env_prod_written = 2026-09-08T20:02:37.3419004Z`,
      `container_created = 2026-09-07T06:29:11.7738412Z`,
      `container_started = 2026-09-09T15:55:29.274691251Z`,
      `image_created = 2026-09-07T06:28:59.158852348Z`,
      `env_prod_is_older_than_container = False`, which is the KNOWN state this step's box predicts.
      **The D340 comparison was written from AGENTS.md rather than quoted from the table, and it
      reproduces the table exactly**: 82 keys in the file; `keys_absent_from_EVERY_container = 1`,
      `JOURNAL_SERVER_TIMEZONE`; **`differs_and_NOT_pinned = 0` on all five services**; and the
      pinned-and-permanent counts are 6, 6, 6, 4 and 6 for `booksmart`, `booksmart-es`,
      `booksmart-nq`, `watchdog` and `rithmic-bridge`. Rev 5's table wrote that multiset as
      "6, 6, 6, 6 and 4", which is the same five numbers in a different service order and not a
      discrepancy. So exactly one key is staged, it is an ADDITION, and it is D536's benign
      `JOURNAL_SERVER_TIMEZONE`. The script is
      `<scratchpad>/d340_compare.ps1`; it prints names, counts and fingerprints only.
      ✅ **All six live-from-the-tree paths are already in force, so the recreate activates nothing
      surprising.** Against `container_started = 2026-09-09T15:55:29Z`: `config/` newest
      2026-09-05T23:37:23Z with **0** files pending, `skills/` newest 2026-09-04T17:30:03Z with
      **0** pending, `scripts/docker_autoheal.ps1` 2026-08-15, `deploy/Caddyfile` 2026-08-29,
      `frontend/dist` newest 2026-09-07T06:28:47Z. Only `.env.prod` carries anything staged and that
      is the one benign key above.
      ⚠️ **THE DEPLOY MANIFEST IS 19 COMMITS BEFORE THIS BRANCH IS EVEN MERGED, AND THAT IS THE
      NUMBER TO CARRY INTO STEP 11.** Derived, not transcribed, from the Dockerfile path list
      `alembic alembic.ini config Dockerfile pyproject.toml scripts skills src` against
      `image_created`. Three of them are on the LIVE EMISSION PATH (`f0f24a5a` rejecting a ladder the
      min-t1 floor lifted off 1r, plus `a7225054` and `4db1a4e6` behind it), and the rest are the
      heatmap ES band at 2048 rows, the calendar closure names, the OG expiry delegation, HC1b's
      diverged fraction and the ClaudeProvider API fix. **This is a four-session batch deploy, not a
      one-rule deploy**, and the manifest belongs in the report whatever else happens. The count is
      stale the moment it is written, for the reason AGENTS.md gives: recompute it after the merge.
      **Step 10b ran against the worktree and all four outputs are as expected bar the recorded
      one**: branch `o4-reemission-split`, toplevel
      `C:/Users/Tatenda Bwerinofa/Projects/booksmart-o4` which is not the primary tree,
      `commit_lines = 7`, `porcelain_lines = 0`. The seven are steps 1, 2, 3, 4, 5, 6 and 8; the
      eighth is step 10 on `main` at `e2f22feb`, which the deviation note further down explains.
      **The hand-back itself is `docs/o4-implementer-handback-2026-09-10.md`, tracked here through
      its own `.gitignore` negation.** It is the merge of the leg's part-1 report with the part-2
      that lives only inside the worktree, so it is the one place the seventeen-row mutation table,
      the eight shas in step order, both falsifier readings, `D556` and the refusal count survive
      the worktree being deleted. ⚠️ **Read it before step 11 rather than the two source reports**,
      because part 2 is gitignored on the branch by design and goes when the worktree goes.
      **Step 8 is committed on the branch at `1e3bb2e2`**, `feat(scripts): read the rule verdict
      beside the sql`, two files, 79 insertions against 6 deletions, hunk-checked at 3 in the SQL and
      2 in the Python. Its verify ran against the EXISTING `$env:TEMP\lag-before.csv` and regenerated
      nothing, per DELTA 3: `rows_before = 192`, `rows_after = 197`, `shared_ids = 192`,
      `added_ids = 5`, `run_start_changed = 0`, `rule_class_present = 0`, `falsifier_band_rows = 0`,
      with `has_seconds_since_flip = True` and `has_rule_class = True` printed ahead of the last
      two. **Those two lines are what make the falsifier readable**, because a missing column returns
      `0` from that same check and `0` is the pass value. The five added ids are the LEFT joins
      working, not a fault. No STOP fired.
      **Step 9 is clean at `1e3bb2e2`**, run in this session because DELTA 4b moved the whole-suite
      gates off any implementer leg: `7849 passed, 1 skipped, 26 deselected, 242 warnings in 259.51s`
      at exit 0; `python -m ruff check --no-cache src scripts tests` returned `All checks passed!`;
      `python scripts/vale_changed.py` returned `vale_changed: no changed Markdown lines`, which
      step 9 names as normal for a branch that touched no `.md`.
      ⚠️ **7849 MINUS THE 7820 IN ITEM `0aaaaae` IS NOT THIS PLAN'S TEST COUNT, AND THAT SUBTRACTION
      READS AS SIX TESTS HAVING VANISHED. IT IS THE WRONG INSTRUMENT.** Measured instead: the branch
      adds **35** `def test_` definitions over the merge base **`402216be`** and removes **0**, across
      nine files that all belong to this plan, with every file's collected count equal to or above
      its definition count. So 7820 was measured MID-BRANCH rather than at step 0a, and step 9's
      "the same or a higher count than step 0a" is met with the census as its evidence.
      **Step 10 allocated `D556`**, at `highest_existing = 555` over `d_mentions = 577`, taking the
      max and not the tail.
      ⚠️ **STEP 10's COMMIT IS ON `main`, NOT ON THE BRANCH, AND THAT IS A DELIBERATE DEVIATION FROM
      THE PLAN TEXT.** `git log --oneline main..HEAD` therefore shows **SEVEN** commits at step 10b
      rather than the eight that step expects, and the branch is not missing work: the eighth is on
      `main`. The reason is the allocator race. `AGENTS.md` requires the append committed "straight
      away, which shrinks the race to seconds", a collision is explicitly not recoverable, and a row
      sitting on an unmerged branch shrinks nothing; the peer session committed to `main` during this
      step, so the race was live rather than theoretical. Step 10b's empty-`git status` gate is
      unaffected.
      ✅ **STEP 7 IS COMPLETE AND ALL SEVENTEEN MUTANTS ARE KILLED.** The four that were outstanding,
      **M9, M9b, M10 and M11**, were run in-session on 2026-09-10 between **03:09 and 03:11 local**,
      each at `pytest_exit 1` with its named killer failing and `dirty_files = 0` after the revert;
      the worktree closed clean at `d2a8087b`. The four rows, the 7a collect-only counts and two
      deviations from the plan text are in
      **`docs/o4-implementer-report-2026-09-10-part2.md`** inside the worktree. **That file is
      IGNORED by design. Do not commit it and do not add a `!docs/…` negation for it**, because
      step 10b gates on an empty `git status --porcelain`. M1 through M8b stay the previous leg's
      claim in `docs/o4-implementer-report-2026-09-09-part1.md`, and **step 10b merges the two
      into the one seventeen-row table**; neither file holds all seventeen on its own.
      ⛔ **BOTH IMPLEMENTER LEGS FOR THIS SCOPE WERE KILLED BY THE HARNESS AND NEITHER WROTE A
      SINGLE BYTE.** Item **`0aaaaae`** carries the measurement, the mechanism and what it changes.
      Do not dispatch a third leg: steps 7 through 10 were taken in-session and 10b is smaller still.
      ⚠️ **THE ONE-LEG CLAIM THAT STOOD HERE IS RETRACTED, BOTH HALVES, AND IT WAS WRONG IN THE
      DIRECTION THAT SOUNDS PRUDENT.** It read *"Two legs is what got the first one killed, and the
      cause is structural rather than situational"*, resting on `vmmemWSL` holding 7,631 MB against
      a 32,151 MB commit limit. **The second leg died with exactly ONE leg up**, and the peer
      session's control is decisive: **three single legs ran to completion earlier the same evening
      on that same Docker footprint**. So `vmmemWSL` is present in the healthy case and cannot be
      the discriminator; it is part of the LEVEL, not the trigger. Leg count is not established as
      the mechanism either. **What is established is in `0aaaaae` and it is a different thing
      entirely.**
      ✅ **ROUND 6 RETURNED, ACCEPT, and rev 7 closes its three minors. THE REVIEW GATE IS PASSED
      AND THE FIRST ACTION AFTER IT WAS THE IMPLEMENTER DISPATCH, not a seventh round.** Rev 7 is committed at
      **`8f904898`**, one file, 205 insertions against 61 deletions, named here by the commit after
      it, the same way `e5a9b41e` was named by `2d614248` and `c9f9395d` by `5c237f35`, because a
      commit cannot carry its own sha. **That is the revision the implementer reads.**
      ⛔ **Do not open another review round on rev 7.** Its three edits are minors on a plan that has
      already passed, and a round exists to gate a rejection, not to re-confirm an accept. The
      standing rule "nothing is implemented until a round returns a verdict" is SATISFIED; it was
      never "until a round returns nothing".
      🛠️ **The implementer dispatch, and it is item 0 below.** `opencode/muse-spark-1.3-contributor-free`
      at `--variant xhigh`, in its OWN git worktree, with a project-scoped `opencode.json` carrying an
      `instructions` array. ⚠️ **This read "Neither the worktree nor that file exists yet and both
      are part of the dispatch" until the dispatch was prepared. Both exist now**, and item
      `0aaaaa` records where. It reads §0 whole, begins at §4 step 0, and stops at step 10b.
      🔎 **The one command that says whether round 6 left anything behind**, kept because a resume
      may land before the report is read:
      `Get-Item docs\o4-plan-rev6-review-codex-2026-09-09.md`. An error there means it died the
      way the rev 2 Codex leg died, with nothing on disk. Its transcript is
      `<scratchpad>/rev6_codex.log`; an empty log is never evidence that it succeeded quietly.
      `e5a9b41e` is named here by the commit after it, the same way `c9f9395d` was named by
      `5c237f35`, because a commit cannot carry its own sha.
      0aaaaa. ⛔ **THE IMPLEMENTER LANDED SIX COMMITS AND WAS THEN KILLED INSIDE STEP 7, 2026-09-10.
         READ THE KILL BLOCK BELOW BEFORE ANYTHING ELSE IN THIS ITEM.** The dispatch history is kept
         under it because the launch conditions still hold for the re-dispatch. The operator's word to
         proceed was given and the review gate is passed. Launched as a background PowerShell task,
         id `beetgogfb`; the kickoff prompt is `<scratchpad>/o4_kickoff.txt`. ⚠️ **An empty
         transcript is never evidence that it succeeded quietly**, which is the same trap RB1
         records for `git check-ignore`.
         ⛔ **THE TRANSCRIPT PATH WRITTEN HERE AT `706a555d` WAS WRONG AND NO SUCH FILE WAS EVER
         CREATED.** It said the transcript is teed to `<scratchpad>/o4_impl.log`. A recursive search
         of the whole Claude temp tree at 23:49 local returned zero files by that name, so the tee
         never took. The transcript is the harness task output instead, and it is under a DIFFERENT
         session id than this session's scratchpad, which is the part a resume cannot guess:
         `...\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\
         66c99e83-ad0b-4e8c-8381-6b6fda3da8f7\tasks\beetgogfb.output`, 35,132 bytes at 23:47:39
         local. **Verify a named transcript path exists in the turn you write it**, because a
         dispatch log whose transcript path resolves to nothing reads exactly like a leg that never
         launched, which is the failure direction this whole entry exists to prevent.
         ✅ **Liveness at 23:51 local, measured rather than assumed**: `opencode` PID 4268, started
         23:39:46, 130.4 CPU-seconds, 521 MB working set; the worktree carries an uncommitted
         `src/booksmart/main.py` at +52/-30; the report is 7,565 bytes last written 21:47:00Z. The
         second `opencode` process on this host, PID 2156 from 23:34:01, is the peer session's step
         2 leg and is not mine.
         ⛔ **KILLED AT 00:16 ON 2026-09-10, BY THE HOST, FOR LOW MEMORY.** The harness reported
         task `beetgogfb` as `killed`, summary "stopped because the system is running low on
         memory". It is NOT a refusal, NOT a plan violation and NOT a model failure, and the
         distinction decides the response: a re-dispatch is the right move, where a refusal would
         have needed the brief changed first.
         ✅ **IT DIED AT A CLEAN BOUNDARY, which is the best case available.** Worktree porcelain is
         EMPTY and `git diff --stat` is empty, so no half-written file and, more importantly, **no
         live mutant** was left in the tree by the mutation pass it died inside. Every one of the
         thirteen mutants it had run was applied, killed and reverted with `dirty_files = 0`
         recorded per row.
         📦 **Six commits are on `o4-reemission-split`, ahead of base `402216be`**, and they are the
         whole of steps 1 to 6 in the plan's own order:
         `3d9511b7` step 1 prefactor, extract the delivery leg, no test file touched;
         `783010a6` step 2 tripwires; `1565b5be` step 3 red A; `c0fbfcbd` step 4 green A;
         `cb73ac38` step 5 red B; `d2a8087b` step 6 green B, the rule itself. Red-before-green held
         on both pairs and the prefactor went first and alone, exactly as `pin-the-defect` requires.
         🔎 **It died PART WAY THROUGH STEP 7's mutation table, at M8b of seventeen.** M1, M1b, M2,
         M3, M3b, M4, M4b, M4c, M5, M6, M7, M8 and M8b are complete with a dying test and assertion
         named per row. **M9, M9b, M10 and M11 are empty rows and are the resume point.** Step 7
         writes no commit, so nothing about it is recoverable from git; the report is the only
         record and that is why it was rescued first.
         💾 **THE REPORT IS RESCUED AND COMMITTED at `8e46070f`**, as
         `docs/o4-implementer-report-2026-09-09-part1.md`, 540 lines. ⚠️ **The `-part1` suffix is
         deliberate and must not be "corrected" to match the leg's own filename.** The leg's copy
         inside the worktree stays IGNORED there because step 10b gates on an empty porcelain, and a
         negation matching that filename would break the gate the moment the branches meet.
         ⚠️ **The report's own STATUS block is STALE and says "preflight done, plan not yet read"
         with `DONE: (none yet)`.** It wrote the block once and then appended six step sections
         under it without ever going back. **Read the step sections, never that block**, and treat
         this as a measured property of this implementer rather than a one-off.
         ✅ **Production was untouched.** All eight containers are up six hours with
         `OOMKilled=false` and no restart since 15:54Z, so the pressure hit host processes only.
         Checked because `AGENTS.md` records a memory-heavy build bouncing the Docker engine
         mid-RTH on 2026-08-18, which is the real hazard behind an OOM event here.
         🔑 **THE RE-DISPATCH IS A FRESH LEG WITH A DELTA BRIEF, NEVER A RESUME**, per
         `resume-a-dead-agent-or-dispatch-fresh`. The delta names the six shas as already landed,
         starts at step 7 with M9, M9b, M10 and M11 outstanding, and then runs steps 8, 9, 10 and
         10b. It must write a SECOND report file rather than reopening the rescued one.
         ⚠️ **Memory is the gating precondition, not the model.** The kill happened while TWO
         `opencode` legs ran at once, mine and the peer's step 2 leg; the peer's has since finished.
         Measured at 00:18: 2,869 MB free of 16,075, commit 7,959 MB free of 32,151.
         **Read free memory and confirm no second leg is running before relaunching**, and do not
         start one while the peer has one up.
      0aaaaab. ⛔ **THE RE-DISPATCH WENT OUT AT 00:26:51 AND I STOOD IT DOWN BEFORE 00:30:33,
         2026-09-10.
         Nothing is running now, and the relaunch is ready to go the moment the host is free.**
         Background task `bz134p0a9`, `opencode/muse-spark-1.3-contributor-free` at `--variant
         xhigh`, cwd the worktree, `opencode` 1.18.29 read off `Get-Command` rather than quoted.
         **The four facts a resume cannot re-derive**, each verified to exist in this turn:
         the delta kickoff is `<scratchpad>/o4_kickoff_delta.txt` and is **reusable verbatim**;
         the transcript is `<scratchpad>/o4_impl2.log`, 4,386 bytes, written by an explicit `*>`
         redirect this time rather than a tee that never took; the leg's report is
         `docs/o4-implementer-report-2026-09-10-part2.md` **inside the worktree**, created at
         00:27:19 and left ignored there; the commit it reads is `d2a8087b`. The one command that
         says whether it left anything behind is
         `git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-o4" status --porcelain`, and after
         the stand-down it prints nothing.
         🔑 **I STOPPED IT. THE HOST DID NOT.** The peer session launched a mech-calendar leg at
         00:23:14, which is **inside the gap** between my no-leg check and my own launch at
         00:26:51, so the host was back to two legs within four minutes of the kill that two legs
         caused. Measured with both legs up and **both numbers worse than at the kill**: free
         physical 2,352 MB against 2,869, and commit 79.3% used with 6,702 MB free against 7,959,
         off `Win32_PerfRawData_PerfOS_Memory`'s `CommittedBytes` and `CommitLimit`. Theirs started
         first and mine was at the cheapest point it will ever be at, under four minutes in with
         the preflight and a report stub done, no mutant applied and nothing committed. After the
         stop, one leg, 2,663 MB free and 7,429 MB commit free; the peer read 2,654 MB and 7,402 MB
         off `Get-Counter` minutes later, so the two instruments agree.
         ⚠️ **A COMMIT-CHARGE READING THAT LOOKS REASSURING AND IS FABRICATED, from the peer, and
         it is worth having because this decision turns on that number.**
         `Win32_OperatingSystem.CommittedVirtualMemorySize` **does not exist on that class** and
         reading it does not error: the `$null` goes through the arithmetic and returns
         `commit free = 32151 MB, 0% used`. Use `\Memory\Commit Limit` and `\Memory\Committed
         Bytes` through `Get-Counter`, or the perf class named above. Same false-clean direction as
         `ruff` without `--no-cache`.
         ⚠️ **This entry first said the stand-down was at 00:39, that the measurement was taken at
         00:37, and that the leg was eleven minutes in. All three were WRONG and the cause is worth
         more than the correction.** The `00:37` came from a nonce string the leg had written into
         its own probe filename, `probe-part2-20260910-0037-c6bfb798`. It is formatted exactly like
         a timestamp and it was **typed by the model, not read off a clock**; the true time then
         was about 00:28. Nothing else in the turn contradicted it, because a plausible clock
         reading has no tell. 🔑 **A number lifted out of an agent's output is a claim it made, not
         a measurement you took**, and it is held to the same bar as any other claim here. The
         defensible stamps are the ones with an instrument behind them: process creation times from
         `Win32_Process`, and git's own committer date.
         🔑 **THE PRECONDITION CHECK WAS CORRECT AND IT STILL RACED, and that is the part to carry
         rather than the incident.** *No leg is running* is true at the instant you read it and
         says nothing about the next minute, so on a host two sessions share, a launch needs a
         CLAIM rather than a poll. The peer has been told, and a background watcher waits for the
         opencode process count to reach zero rather than polling it.
         ✅ **Two measurements from the stood-down leg are KEPT, because they are step 7a's output
         and re-running them costs a step.** Resolved on this host at 00:30 with step 7a's own
         collect-only block: `M9` is
         `tests/test_broadcast_gates.py::test_a_withheld_signals_target_ping_is_withheld_too`,
         `M9b` is that file's `test_the_low_broadcast_flag_does_not_release_a_withheld_signal`,
         `M10` is `tests/test_live_delivery.py::test_a_first_loop_signal_is_saved_and_not_sent`
         which is arm 1 of 6 in definition order, and `M11` is
         `tests/websocket/test_reemission_keys.py::test_both_full_paths_forward_every_reemission_value_verbatim`.
         `tests/test_broadcast_gates.py` collects **11**, which is the extend count this plan's own
         step 7a table gives, so the false S5 that rev 5 and rev 6 exist to prevent does not fire.
         ⚠️ **STEP 8's BASELINE FILE IS THE FRAGILE ARTIFACT, because it lives in `$env:TEMP` and
         is the one thing here that no commit protects.** `$env:TEMP\lag-before.csv` is step 0b's
         capture, 192 rows, header `id,instrument,signal_type,directive_bias,run_start,
         mins_since_flip`. **Do not regenerate it**: a fresh capture reads a live table hours later,
         which silently changes what `rows_before` means and makes step 8's whole diff a different
         measurement. A backup is at `<scratchpad>/lag-before-step0b-backup.csv`, verified at 192
         rows, and restoring it is the answer if the temp copy is swept.
         **The launch was briefly HELD and then cleared, and the reason is worth keeping.** Steps
         0b and 8 read the live database and step 8's diff straddles the entire implementation
         window, so a deploy carrying a migration over `booksmart_data.signals` or the directive
         tables between those two reads would make that diff meaningless. A peer session was
         weighing a production deploy; it confirmed none is coming, so the hold was lifted. A
         container recreate on its own would have been harmless to the diff anyway, since the rows
         live in the `D:/booksmart-data/pgdata` volume and survive one.
         ✅ **A `.env.prod` WARNING WAS WRITTEN HERE AT `706a555d` AND IT WAS FALSE. RETRACTED IN
         PLACE, because how it got in matters more than what it said.** It claimed `.env.prod`
         carried a staged change no session on this host claims, on a peer session's measurement
         that the file was written about 37.5 hours AFTER all five `env_file` containers were
         created. ⚠️ **That discriminator is sound in ONE DIRECTION ONLY, and it was run backwards.**
         `AGENTS.md` states the valid form: a file EARLIER than every container proves nothing is
         staged, because each container already booted on the file as it stands. LATER proves
         nothing at all, since an identical or purely additive rewrite moves the mtime and stages
         no hazard.
         **Run properly, names and verdicts only and no value printed:** 82 keys parsed, 8 differing
         and **all 8 are compose `environment:` beating `env_file`**, which is permanent by design
         rather than staged (`WS_AUTH_ENABLED` at `:41`, `:119`, `:176`; `WS_AUTH_SECRET` at `:303`;
         `WS_AUTH_PASSPHRASE_HASH` at `:304`, the scrypt key D340 names; the three bot tokens;
         `DATABASE_URL`; `NATS_URL`). One key is absent from every container, and it is
         `JOURNAL_SERVER_TIMEZONE`: additive, benign, and **not ownerless**. It is **D536**, and
         `.env.prod` line 208 is a comment naming D536 and the date directly above the key it sets.
         ⛔ **THIS DOCUMENT ALREADY HELD THE RIGHT ANSWER, in step 11's own `.env.prod` verification
         table, whose row reads `keys absent from every container | 1, JOURNAL_SERVER_TIMEZONE`.**
         The warning was written without grepping this plan for the key name. **That makes it a
         SEVENTH instance of the shape this plan keeps finding, and the first where the older copy
         was RIGHT and the new one was the defect** — the failure mode inverts, so "sweep the second
         copy" is not enough on its own; the new claim has to be checked against the old one before
         it lands. One `git grep JOURNAL_SERVER_TIMEZONE` settles it in a minute, and four task
         files on this tree had already reached that conclusion independently.
         🔑 **So `.env.prod` is NOT a reason to hold step 11.** If step 11 is otherwise ready, it is
         clear on this axis. What does survive the exchange is D340's cry-wolf shape: collapse `$$`
         to `$` and clear every hit against the service's own `environment:` block before calling
         any key staged, because a raw text diff of file against container has two independent
         sources of false positives here.
         ✅ **This leg cannot reach it, and that is structural rather than a promise.** The only
         `up -d --force-recreate` in this plan is at line 5410, inside step 11, which starts at
         5010; step 10b, the hard stop, is at 4963. Steps 0 to 10b create no container: their only
         container commands are `docker compose cp` and `exec -T timescaledb psql`, both read-only
         against a running stack. §0.8's `b41 line 4` row already recorded this hazard and is why
         the planning session ran that block's first three lines and stopped before the fourth.
         **The four facts a resume cannot re-derive:**
         - **Report path**:
           `C:\Users\Tatenda Bwerinofa\Projects\booksmart-o4\docs\o4-implementer-report-2026-09-09.md`,
           inside the worktree. ⚠️ **It is deliberately LEFT IGNORED, which departs from the
           un-ignore-before-dispatch habit of all six review rounds, and the departure is the
           whole point.** Step 10b's handover gate requires `git status --porcelain` to be EMPTY,
           so un-ignoring the report would break a real gate in order to satisfy a habit. That
           habit exists so a killed leg leaves a VISIBLE partial; the visibility is bought here by
           naming the exact disk path on this line instead.
         - **Commit the leg is reading**: **`402216be`**, on branch `o4-reemission-split`. Its
           citations resolve with `git show 402216be:<path>` and never against the working copy,
           which moves. That commit carries rev 7a's header fix, the brief, and the `.gitignore`
           block that ignores `opencode.json` and `.opencode/`.
         - **Scope**: `tasks/o4-implementer-brief.md`. §0 whole, §1, then §4 steps 0 to 10b, and
           it STOPS at 10b. It does not run `scripts/deploy.ps1`, does not merge and does not push.
         - **The one command that shows whether it left anything behind**:
           `Get-Item "C:\Users\Tatenda Bwerinofa\Projects\booksmart-o4\docs\o4-implementer-report-2026-09-09.md"`.
           An error there means it died before writing anything, the way the rev 2 Codex leg died.
         ✅ **The route is PROBED ALIVE, not assumed.** `opencode` is `1.18.29` on this host, which
         corrects the memory's recorded `1.18.27`; `opencode models` lists
         `opencode/muse-spark-1.3-contributor-free`; and a read-only probe run against the worktree
         returned the brief's exact title, `STOP at step 10b`, an `AGENTS.md` STOP condition, and
         `Read` for the global CLAUDE.md section 8 ruling. So all four `instructions` entries and
         the auto-loaded `AGENTS.md` reach the model.
         ✅ **The worktree gate is verified honest, before the leg can be blamed for it.**
         `git check-ignore -q opencode.json` exits **0**, the ignored answer, and
         `git status --porcelain` returns **0 entries**. Step 10b's empty-status requirement is
         therefore not pre-broken by the harness. ⚠️ Both of those print NOTHING on a pass, so read
         the exit code and the count, never the silence.
         🚀 **The launch command as it was actually run**, kept so a re-dispatch is not
         re-derived. ⚠️ A dead leg is RE-DISPATCHED and never resumed: a resume replays context and
         its retries get less likely, not more.
         ```powershell
         $prompt = Get-Content "<scratchpad>/o4_kickoff.txt" -Raw
         opencode run --dir "C:\Users\Tatenda Bwerinofa\Projects\booksmart-o4" -m opencode/muse-spark-1.3-contributor-free --variant xhigh --agent build --auto $prompt
         ```
      0aaaaac. ✅ **THE HOST WINDOW IS CLAIMED AND GRANTED, AND THE LAUNCH TRIGGER IS NOW A
         PROCESS COUNT RATHER THAN AN INBOUND MESSAGE. 2026-09-10, 00:36 to 00:42.**
         The peer session running `tasks/mech-calendar-plan-2026-09-08.md` holds the only leg on
         this host, **PID 4764, started 00:23:14** off `Win32_Process.CreationDate`. I claimed the
         window in a cross-session message rather than waiting for their ping, which is the practice
         item `0aaaaab` prescribed after the precondition check raced. They granted it and **waived
         the ping**: *"you do not need to wait for my ping to start once my leg exits"*. Their step 3
         review needs no `opencode` process, and they state step 4 carries no deadline. So the
         relaunch fires on the `opencode` process count reaching zero and nothing waits on an
         inbound message.
         🔑 **THE FIRST WATCHER I ARMED WAS A SILENT NO-OP, AND ITS OWN FIRST LINE IS WHAT EXPOSED
         IT.** A `Monitor` armed through the **Bash** tool ended `exit 0` with **no output at all**,
         while the script's first statement is an unconditional
         `echo "WATCH ARMED $(date +%H:%M:%S) ..."`. An `echo` cannot legitimately return nothing,
         so the emptiness refuted itself before any probe was run. That is exactly the defence
         `AGENTS.md` prescribes for this class: **prefer a check whose empty output is IMPOSSIBLE
         over one whose empty output is a pass.** It is the Bash silent no-op again, on a session
         where Bash had executed earlier in the same window, so "Bash worked for me twenty minutes
         ago" is again not evidence about the next call.
         ⛔ **THEREFORE `b17pwlqyt`, THE EARLIER BASH WATCHER, REPORTS `running` AND MUST BE TREATED
         AS DEAD.** A background Bash task that never executed still reports `running`, so its
         status is not an instrument. Do not read a notification from it, or the absence of one, as
         saying anything about the host.
         ✅ **The live watcher is `bxznxqili`, PowerShell**, polling every 30 s for
         `@(Get-Process opencode -ErrorAction SilentlyContinue).Count -eq 0`, with a 55-minute
         deadline that prints `WATCH DEADLINE REACHED` rather than ending in silence. Its ARMED line
         landed at **00:38:54** and was read back out of
         `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\66c99e83-ad0b-4e8c-8381-6b6fda3da8f7\tasks\bxznxqili.output`,
         so it is verified running rather than assumed. ⚠️ **That directory is keyed to a DIFFERENT
         session id than this session's scratchpad**, which is the part a cold reader cannot guess.
         ⚠️ **DO NOT LAUNCH ON THE MEMORY FIGURE IN THIS ENTRY. RE-MEASURE AT THE LAUNCH.** Two
         independent readings, minutes apart, both raw counters and neither a verdict:

         | reading | taken | FreePhysMB | CommitUsedMB | CommitFreeMB | committed |
         |---|---|---|---|---|---|
         | mine, `Win32_PerfRawData_PerfOS_Memory` | 00:36 local | 3,056 | 23,780 | 8,371 | 74.0% |
         | peer's, `Get-Counter` | 22:38:19Z, so 00:38 local | 2,823 | 24,647 | 7,503 | 76.7% |
         | change across those two minutes | | -233 | +867 | -868 | +2.7 pp |

         `CommitLimMB` is **32,151 in both**, which is the one field that must agree and does.
         The peer's leg measured flat at 817 MB private across the window and I have no leg up, so
         **the drift is neither of ours**. ⚠️ **Two points two minutes apart is not a rate and must
         not be extrapolated into one**; what it does establish is that 8,371 is stale, and that the
         number a launch actually gets has to be read at the launch.
         📌 **A CHECKPOINT IS OWED AT 90 MINUTES.** The peer accepted the open-ended hold on one
         condition, and it is a good one: my convention that silence means still running combines
         badly with a hold, because from the outside a leg at minute 95 is indistinguishable from a
         leg that died at minute 40 and left me unable to say so. If the leg is still up at 90
         minutes, send one line saying so. Landing or standing down is covered by the message
         already promised.
         ⚠️ **BOTH SESSIONS WROTE THE SAME WRONG TIMESTAMP WITHIN ABOUT A MINUTE OF EACH OTHER, AND
         IT IS RECORDED AS A COINCIDENCE BECAUSE NEITHER OF US CAN NAME A MECHANISM.** Mine was
         `00:37` local; the peer independently wrote `22:37Z`, the same instant, into their own
         `LAST UPDATED` line as the step 3 dispatch time. Theirs was on disk before my message
         reached them, so it was not taken from me, and my nonce was minted around 00:26:29 with
         theirs written inside about a minute of that, which is too close to call from outside.
         Their true dispatch was **22:23:14Z**, measured off the implementer process itself.
         ⛔ **AGENTS.md's own rule binds here and is being obeyed: "two observations agreeing is not
         a mechanism."** We have now broken it twice in one session in the other direction, so
         neither of us writes this up as more than a coincidence.
         🔎 **One concrete shared source WAS found, and it is offered as a candidate rather than as
         an answer.** `grep -n "0037" tasks/*.md` returns hits in nine task files plus
         `tasks/operator-rulings.md`: **`0037` is the production `alembic_version` head**, and it is
         written zero-padded to four digits, which is exactly the shape of an `HHMM` field. Both
         sessions read these files constantly. That is a plausible source for MY four digits, since
         what minted them was a leg building a probe FILENAME rather than reading a clock, and a
         filename is where a salient four-digit token is cheapest to reach for. **It does not
         explain the peer's `22:37Z`**, whose own plan file carries no `0037` at all, and their
         error came out of arithmetic on a local reading. So the candidate covers one side and the
         coincidence stands. The falsifier is cheap for whoever picks this up: if the peer's context
         at 22:27 carried `0037` from another file, the candidate strengthens; if it did not, drop
         it.
      0aaaaad. 🚀 **THE DELTA LEG IS LAUNCHED AND RUNNING. 2026-09-10, 00:49:41 local.**
         Harness background task **`bqm1fdkus`**, **PID 8**, both read off instruments rather than
         typed: the PID and its start from `Win32_Process.CreationDate`, the wall clock from
         `[DateTime]::UtcNow`, which returned `2026-09-09T22:49:51.9583450Z` ten seconds after the
         launch. `opencode/muse-spark-1.3-contributor-free` at `--variant xhigh`, `--agent build
         --auto`, with `--dir` pointed at the worktree rather than a `Set-Location`.
         **The four facts a resume cannot re-derive, each verified in the turn it was named:**
         - **Report path**: `docs/o4-implementer-report-2026-09-10-part2.md` **inside the worktree**,
           deliberately left IGNORED so step 10b's empty-`git status` gate is not pre-broken.
         - **Commit the leg reads**: **`d2a8087b`** on `o4-reemission-split`, confirmed at launch
           with porcelain at 0 entries. Citations resolve with `git show d2a8087b:<path>`.
         - **Scope**: `<scratchpad>/o4_kickoff_delta.txt`, 9,535 bytes, reused verbatim. Step 7's
           four remaining mutants, then steps 8, 9, 10, and 10b. It stops at 10b, and it does not
           deploy, merge, push, or recreate a container.
         - **The one command that shows whether it left anything behind**:
           `Get-Item "C:\Users\Tatenda Bwerinofa\Projects\booksmart-o4\docs\o4-implementer-report-2026-09-10-part2.md"`.
           An error there means it died before writing anything.
         📄 **The transcript is `<scratchpad>/o4_impl3.log`, 416 bytes ten seconds in.** ⚠️ **The
         name is `impl3` and NOT `impl2` on purpose: `o4_impl2.log` holds the stood-down leg's 4,386
         bytes** and a `*>` redirect truncates its target, so reusing the name would have destroyed
         one leg's record to start another. Do not "correct" the numbering.
         🧹 **The dead leg's report stub was MOVED ASIDE, not left and not deleted**, to
         `<scratchpad>/dead-leg-part2-stub-0027.md`, 1,873 bytes. It carried no findings, every row
         reading `(pending)`, **but its STATUS line read `preflight done, starting step 7`**. A
         re-dispatch is not a resume, and that line could have talked a fresh leg out of running the
         D484 three-part toolset preflight, which on a host where Bash was no-opping tonight is the
         single most expensive thing that could happen to this leg. Preserved rather than deleted,
         because it is a dead agent's artifact.
         📊 **Memory at the launch, read at that moment and not carried from any earlier line:**
         **FreePhysMB 2,781, CommitFreeMB 7,703, 76.0% committed.** ⚠️ **That is marginally WORSE
         than the post-kill state of 2,869 and 7,959, which was not expected, so it was investigated
         BEFORE the launch rather than explained afterwards.** The result is structural and is now in
         `NEXT`: `vmmemWSL` holds **7,631 MB private**, the WSL2 backend carrying the production
         Docker stack, and four `claude` processes hold about 3,446 MB, with all process private
         memory summing to 20,160 MB against the 32,151 MB limit. 🔑 **So this host has room for ONE
         `opencode` leg and not two, before either session starts.** There was no stale process to
         reclaim and the only remaining lever was production, which is not a lever to pull for a
         convenience.
         ✅ **THE HOST WAS CONFIRMED FREE BY THREE INDEPENDENT INSTRUMENTS BEFORE THE LAUNCH**, and
         the peer's leg exited between a 00:47:22 reading that saw it and a 00:48:41 reading that did
         not: their process gone from `Win32_Process`, watcher `b17pwlqyt` reporting
         `HOST IS FREE: opencode legs = 0; FreePhysMB = 2944; CommitFreeMB = 8087`, and watcher
         `bxznxqili` firing on its own.
         ⚠️ **A CORRECTION TO ITEM `0aaaaac`, WHICH RECORDED `b17pwlqyt` AS DEAD. THAT WAS WRONG AND
         THE OVER-REACH IS THE POINT.** It was alive the whole time and its report was right, later
         confirmed by an independent PowerShell reading. The Bash no-op at 00:38 was real; the
         inference from it to *a task armed before that window is also dead* was not measured, and it
         is the same shape of error as "Bash worked for me twenty minutes ago" running in the
         opposite direction. **Neither direction generalises. Measure the task, not the tool's mood.**
         📌 **THE CHECKPOINT OWED TO THE PEER FALLS AT ABOUT 02:20 LOCAL**, ninety minutes in. If the
         leg is still up then, send one line saying so, because they are holding step 4 on an
         open-ended hold and cannot otherwise tell a live leg from a dead one. The host was claimed
         to them in a message at the launch, never by a poll.
      0aaaaae. ⛔ **THE DELTA LEG WAS KILLED AT 4m33s BY A HARNESS MEMORY SWEEP, STEP 7 WAS THEN
         TAKEN IN-SESSION AND IS COMPLETE, AND THE ONE-LEG RULE IS RETRACTED. 2026-09-10, 00:54 to
         03:11.**
         **The kill, dated off the mtimes of the two harness task output files.** `bqm1fdkus` (the
         leg) and `bsgxrf2p3` (the watcher) were both killed at **`00:54:14`, the same second**.
         The leg had lived **4 minutes 33 seconds** from its 00:49:41 launch. It left **nothing**:
         no `docs/o4-implementer-report-2026-09-10-part2.md`, worktree HEAD still `d2a8087b`,
         `git status --porcelain` empty. Its transcript froze at **416 bytes, mtime 00:49:44**,
         three seconds after launch, so everything after the agent banner went to a buffer that
         never flushed. The peer's leg died the same way at about 25 minutes with the same nil
         result.
         🔑 **THE PROXIMATE CAUSE IS A HARNESS POLICY SWEEP OVER ITS OWN BACKGROUND-TASK LIST, NOT
         THE OS, AND NOT THE LEG BEING STARVED. TWO INDEPENDENT EXCLUSIONS, ONE FROM EACH SESSION.**
         Mine is the selection: **a 60-second PowerShell polling loop holding single-digit MB was
         culled in the same second as the leg**, and a poller that size cannot be what relieves
         memory pressure, so the sweep does not choose the largest consumer. The peer's is the
         level, and it is the stronger half: at every kill the host sat at **75.2% to 79.3%
         committed with 2.3 to 2.8 GB free physical and 6.7 to 8.0 GB of commit headroom**, and
         **Windows has no OOM killer that selects and terminates a healthy process under mild
         pressure** - it fails allocations when the commit limit is actually reached. So the OS is
         excluded by the numbers and "something picked the biggest process" is excluded by the
         poller. Both notifications read *"stopped because the system is running low on memory"*,
         which is the harness's sentence and not the OS's.
         ⚠️ **THE TRIGGER IS STILL UNKNOWN AND IS DELIBERATELY LEFT OPEN.** Three legs completed
         between roughly 14:45 and 21:50 and two died after 22:16, and nothing measured explains
         the timing: 75.2% against 79.3% is not the gap you would expect from a fixed host
         threshold. Neither session took a reading during the healthy window, which is the
         measurement that was missing. **Two observations agreeing is not a mechanism** and neither
         session is writing one.
         ✅ **The instrument for the trigger costs 5 MB and is armed: background task `bp273peh2`.**
         It logs free physical, commit used, commit percent and the `opencode` process count every
         60 seconds, appends each line to `<scratchpad>/canary.log` so the record outlives the
         task, is bounded at four hours, and does nothing else. **When the sweep next fires, its
         last line is the reading taken immediately before the kill, and the kill's timestamp.**
         🔑 **The design lesson is bigger than this bug: the selection question never needed a leg.**
         A trivial background task is in the population being culled and costs nothing to put
         there, so a 5 MB canary answers it as well as a 1 GB implementer does. Reaching for the
         leg was reaching for the thing I already wanted to run. **When a probe and the work happen
         to be the same object, that is a coincidence to distrust, not a saving.**
         ⛔ **WHY NO THIRD LEG WAS LAUNCHED, AND IT IS A DELIBERATE DECISION RATHER THAN A BLOCK.**
         A detached `Start-Process` launch would sit outside the harness's task list and very
         likely escape the sweep. It was prepared and then declined: at 03:02 the host read
         **FreePhysMB 2,204, CommitUsedMB 24,003 of 32,151, 74.7% committed**, and that free
         physical is **lower than the worst reading taken at any kill tonight**. Routing around a
         memory guard that had just fired twice, to put a persistent gigabyte on the host at
         01:02Z with Globex open and the WSL VM carrying the live tape, for work on nobody's
         critical path, is the 2026-08-18 shape exactly - a memory-hungry build on a starved host
         is what bounced the Docker engine that day. **The work was cheaper to do than to
         dispatch.**
         ✅ **STEP 7 IS DONE, IN-SESSION, AND ALL FOUR MUTANTS DIED.** M9, M9b, M10 and M11, each
         applied to the shipped code at `d2a8087b`, killer run alone with `$env:PYTHONPATH="src"`
         on the command, `pytest_exit 1` every time with the named test failing, `dirty_files = 0`
         after every `git checkout --`. Step 7a's collect-only agreed with all four node ids the
         kickoff carried and every count matched: `test_broadcast_gates.py` 11, `test_live_delivery.py`
         6, and T8's named test present. Rows, assertion messages and two deviations are in the
         part-2 report.
         ⚠️ **M10's mutant cell predicts the wrong assert by one line, and the kill is still real.**
         O4-13 says the killer is "T3 arm 1: the persisted payload has no `reemission_suppressed`".
         The arm and the mechanism are right, but the assert that fires is the one above it, on
         `reemission_class`, because moving `_mark_reemission` after `save_signal` strips **all
         three** re-emission keys from the persisted payload rather than only the flag. Left in
         the table as a shipped record rather than corrected.
         ✅ **M9b is the mutant R10 argued could not exist. It exists, it is reachable, and it dies**
         on the one arm of the five that passes `broadcast_low=True`, exactly as M9b's own
         retraction predicted. The cell is right and R10 was wrong.
         🔑 **A TOOLING FINDING WORTH MORE THAN THIS TASK: `git checkout --` ARMS THE `Edit`
         STALENESS REFUSAL, SO A MUTATION PASS MUST `Read` BETWEEN MUTANTS ON THE SAME FILE.**
         Measured here: the revert after M9 made the M9b `Edit` fail with *"File has been modified
         since read ... Read it again before attempting to write it"*, even though the revert
         restored the exact bytes that had been read. It is an mtime check, not a content check.
         ⛔ **The reason this matters is the workaround an implementer reaches for.** A weak leg
         hitting that refusal mid-pass will read it as the tool being broken and switch to
         `sed -i`, which per `AGENTS.md` is **the one write path with nothing at all in front of
         it** - outside both `Edit` gates by construction, silently rewriting line endings, exiting
         0 when it matched nothing, and unanchored. So the cheap correct response, one `Read`, and
         the expensive wrong one look equally available at the moment of the refusal. **Any future
         mutation brief says: after each revert, `Read` the file before the next `Edit`, and never
         reach for a shell editor when a write tool refuses.**
         ⚠️ **AND THE LEG'S OWN SHELL CAPS A SINGLE COMMAND AT 120,000 ms, RETURNING EMPTY.**
         Measured by the peer on this exact route tonight: `pytest tests -q` hit the cap, returned
         **empty output, which is also what a pass looks like**, and only a retry with
         `-p no:cacheprovider` produced the real `7820 passed, 1 skipped, 26 deselected in
         252.85s`. Over 6 of their leg's 25 minutes went on baseline suite runs, one of them pure
         waste. **The whole-suite pytest and the repo-wide ruff are therefore removed from any
         implementer leg's scope on this plan** and belong to the orchestrating session; the
         kickoff carries that as DELTA 4b. Same false-clean shape as the ruff `--no-cache` trap,
         arriving through a different door.
      0aaaa. ✅ **ROUND 6 RETURNED THE FIRST ACCEPT, 2026-09-09, and rev 7 answers it.**
         `docs/o4-plan-rev6-review-codex-2026-09-09.md`, 211 lines, committed at **`3f31e666`**
         BEFORE it was read, per the gate-report rule. It needed no repair first: a byte probe
         returned `35,32,79` for the first three bytes, no BOM, and zero `U+00C3`. **Verdict ACCEPT,
         0 blockers, 0 majors, 3 minors**, cull 18 raw to 3 verified. Their line numbers resolve
         against **`2d614248`**, so resolve a citation with
         `git show 2d614248:tasks/o4-reemission-split-plan.md` and never against the working copy.
         ✅ **All four axes completed, which is what five rounds had not managed**, and axis 3 is the
         inherited closure audit round 5 died before starting: round 4's six findings graded
         **6 CLOSED**, round 5's eight graded **8 CLOSED**, fourteen in all, each earned at
         `2d614248` rather than adopted from round 5's unfinished file.
         ✅ **The 40 is confirmed by a third party that had not seen the argument.** The leg ran its
         own `--collect-only` (6, 29, 36), counted what steps 2, 5a, 5c, 5d and 5e write (5, 2, 4),
         and states the report's 39 is wrong because step 2 writes `T5` as two functions. That is
         the one number rev 6 overruled its own reviewer on, and overruling it was right.
         ✅ **The incremental-write clause paid for the third round running.** The leg created its
         report before verifying anything and appended as it went, and its own closing section
         records that it wrote nothing else and committed nothing.
         ⚠️ **The three minors and what they have in common: all three are a fix that did not sweep
         its second copy, which is now the FOURTH round to find that shape.** A checklist box
         describing an edit the body does not carry, twice; `M9` still calling `T4` the only extend
         after rev 6 fixed step 7a's copy; and step 7a sending the reader to step 3 for a file
         written at 5b. Rev 7 closes all three and `REV 7 ITEMS` says what replaced what.
         ⚠️ **Two things in the report are instrument errors it caught itself and are NOT plan
         defects**: a sandbox `docker` permission denial made step 11a's block print an unearned
         `False`, which it rejected and re-ran successfully with all four timestamps; and its first
         checkbox regex missed an inline box and printed 13 where 14 is right.
      0aaa. 🚀 **REVIEW ROUND 6 WAS DISPATCHED, 2026-09-09, as a SINGLE LEG at Codex
         `gpt-6-astra` `xhigh`.** Not a council. It is the first outside-family read this plan has
         had: rounds 1 to 5 were all reviewed by Anthropic models, so this leg's blindness to their
         reasoning is a property of the transport rather than of its discipline.
         ✅ **It returned; item 0aaaa above carries what it found.** Everything below is as it was
         written at dispatch and is history.
         ✅ **The operator ratified a recommendation of MINE, and it is recorded that way (D298).**
         Both Claude-side routes were closed on the day (`opus-*` out of weekly quota until
         2026-09-12 8pm Africa/Harare, `fable-*` needing their word every time), so the four options
         went to them and they took the one I marked recommended. **The Codex quota had been
         reserved for the code review at step 10b and that reservation is now spent here**, on the
         reasoning that implementation has not started and Opus resets long before 10b arrives, so
         10b can take the Opus leg instead.
         **The four facts a resume cannot re-derive:**
         - **Report path**: `docs/o4-plan-rev6-review-codex-2026-09-09.md`. Un-ignored in
           `.gitignore` BEFORE the dispatch and confirmed with `git check-ignore -q <path>`
           returning exit **1**, the not-ignored answer. ⚠️ That command prints NOTHING on a pass,
           so read the exit code and not the silence (RB1). Two further paths,
           `docs/o4-plan-rev6-review-opus-2026-09-09.md` and
           `docs/o4-plan-rev6-review-fable-2026-09-09.md`, are named to the leg as OFF LIMITS and
           are deliberately **not** un-ignored, because neither leg was authorised.
         - **Commit the leg is reading**: **`2d614248`**, which is rev 6's sha record; rev 6's
           substance is `e5a9b41e` at 285 insertions against 72 deletions, and `2d614248` adds 12
           against 3 of sha record only. Findings cite line numbers against `2d614248`, so resolve
           a citation with `git show 2d614248:tasks/o4-reemission-split-plan.md` rather than by
           opening the working copy, which will have moved.
         - **Scope**: the brief is `tasks/o4-rev6-review-brief.md`, committed at **`8e0154a2`**
           with the `.gitignore` line, before the dispatch. **FOUR axes** in a fixed order, one
           more than round 5 had. Axis 1 is a BLIND cold read of rev 6's eight changed sites,
           written to the report before round 5's report is opened. Axis 2 is the closure audit of
           round 5's eight findings. **Axis 3 is the INHERITED closure audit of round 4's six
           findings against rev 5's fixes, which round 5 was given and never ran**, and the brief
           orders it finished ahead of axis 4 if the budget runs short, because a regression check
           can be re-run cheaply by anyone and an inherited closure audit cannot. Axis 4 is the
           regression check, and it includes an independent re-derivation of the **40**, which is
           the number rev 6 overruled its own reviewer on. The brief carries the run-the-commands
           instruction with an allow-list and an exhaustive deny-list, the secrets rules, the
           off-limits sibling paths, the three-part Bash preflight, and the verdict stamp.
         - **The one command that reveals whether it left anything behind**:
           `Get-Item docs\o4-plan-rev6-review-codex-2026-09-09.md`.
         ⚠️ **The incremental-write clause is the highest-risk item in this dispatch and the brief
         says so.** `codex exec -o <path>` renders the report from the FINAL message, so a run
         killed before its final message writes nothing at all: that is how the rev 2 Codex leg
         lost **179,168 tokens** with zero output on 2026-09-08. This dispatch does not use `-o`.
         It runs `codex exec --model gpt-6-astra -c model_reasoning_effort=xhigh
         --approve-for-me`, prompt piped in from the scratchpad and output redirected with
         `cmd /c` so PowerShell does not reorder native stderr, and the brief orders the leg to
         create and append its own report file. ⚠️ **`-s workspace-write` and `--approve-for-me`
         are MUTUALLY EXCLUSIVE** (`error: the argument '--sandbox <SANDBOX_MODE>' cannot be used
         with '--approve-for-me'`, exit 2). Do not pass both.
         ✅ **The route was probed alive before the dispatch, not assumed**: `codex --version`
         answered `codex-cli 0.153.4` at exit 0, and a throwaway `codex exec` returned
         `ROUND6_LEG_ALIVE` at exit 0 on 18,038 tokens.
      0aa. ✅ **ROUND 5'S PARTIAL REPORT IS SAVED AND ANSWERED, 2026-09-09.**
         `docs/o4-plan-rev5-review-opus-2026-09-09.md`, 401 lines, committed at **`0e34e4f7`**
         BEFORE it was read, per the gate-report rule. It needed no repair first: a byte probe
         returned `35,32,79` for the first three bytes, no BOM, and zero `U+00C3`, so it is neither
         BOM-prefixed nor mojibake and the hook's cp1252 round trip would have been the wrong fix.
         **Verdict REJECT, 0 blockers, 1 major, 7 minors**, all eight closed in rev 6 and ticked in
         `REV 6 ITEMS`. Their line numbers resolve against **`c9f9395d`**, so resolve a citation with
         `git show c9f9395d:tasks/o4-reemission-split-plan.md` and never against the working copy.
         ⛔ **The leg died on an Opus WEEKLY limit** (`rate_limit`, HTTP 429, request
         `req_011CetKtZZw6HvRQgywg1XEC`, model `claude-opus-5`; **resets 2026-09-12, 8pm
         Africa/Harare**) at the top of axis 2, so **axis 2 never ran**. Axis 1 and axis 3 are
         complete in it and axis 3's five regression checks all returned CLEAN. Its last words were
         *"Axis 1 is on disk. Opening round 4's report for the first time."*
         ✅ **The incremental-write clause did its job and this is the second time it has paid**: the
         brief ordered the report written before anything was verified and appended finding by
         finding, so a leg killed mid-run left 401 lines rather than nothing. Keep that clause in
         every brief.
         ✅ **The major was re-verified here rather than taken on the leg's word, and its arithmetic
         was corrected.** O4-13's T table labels `T1`, `T1b`, `T4`, `T5`, `T6`, `T7` and `T9`
         `(extend)`, and four of them are cited by mutants, so "exactly one extend" is false.
         `--collect-only` measured 6, 29 and 36 pre-existing arms on the three cited files today; the
         plan adds 5, 2 and 4, so the pass counts are 11, 31 and **40**. The report says 39 for the
         third because it counted one arm per `T`, and step 2 writes `T5` as two functions.
      0a. ✅ **REV 5 IS WRITTEN, 2026-09-09.** All six findings of round 4's single leg are fixed and
         ticked in `REV 5 ITEMS`. Their line numbers resolve against **`72c95950`**, so resolve a
         citation with `git show 72c95950:tasks/o4-reemission-split-plan.md` and never against the
         working copy. The major, A1-3, was re-verified here before it was applied: `M9`'s row cited
         `T4 arm 1`, the arm collection prints `arm 1 = test_low_reversal_signal_not_suppressed`, and
         `tests/test_broadcast_gates.py:14` shows that test calling `_low_tier_broadcast_suppressed`,
         which is not the gate `M9` mutates.
      0b. ⛔ **ROUND 5 IS CLOSED AS A PARTIAL. This item is the record of its dispatch and is now
         history; item 0aa carries what it returned.** Everything below is as it was written at
         dispatch, including the claim that the leg would deliver three axes. It delivered two.
         🚀 **REVIEW ROUND 5 WAS DISPATCHED, 2026-09-09, as a SINGLE LEG DELTA REVIEW.** Agent
         `opus-phase-reviewer`, **Opus 5 at `xhigh`**, over the six rev 5 edits and the commands they
         touch rather than over the whole plan again. The narrowing and the effort drop are one
         decision and the reasoning is in OPEN; it is not re-argued here. No operator ask was needed:
         `opus-*` legs are unrestricted, unlike `fable-*` (ruling 2026-09-08). Codex stays unspent
         for the code review at step 10b.
         **The four facts a resume cannot re-derive:**
         - **Report path**: `docs/o4-plan-rev5-review-opus-2026-09-09.md`. Un-ignored in `.gitignore`
           BEFORE the dispatch and confirmed with `git check-ignore -q <path>` returning exit **1**,
           the not-ignored answer. ⚠️ That command prints NOTHING on a pass, so read the exit code and
           not the silence (RB1). Two further paths,
           `docs/o4-plan-rev5-review-fable-2026-09-09.md` and
           `docs/o4-plan-rev5-review-codex-2026-09-09.md`, are named to the leg as OFF LIMITS and are
           deliberately **not** un-ignored, because neither leg was authorised.
         - **Commit the leg is reading**: **`c9f9395d`**, which is rev 5 whole, one commit, 289
           insertions against 96 deletions. It is named here by the commit AFTER it, the same way
           `72c95950` was named by `bc40ad75` and `08dd02c4` by `d11efcf1`. Findings cite line
           numbers against that revision, so resolve a citation with
           `git show c9f9395d:tasks/o4-reemission-split-plan.md` rather than by opening the working
           copy, which will have moved.
         - **Scope**: the brief is `tasks/o4-rev5-review-brief.md`, committed at **`bae31a88`** with
           the `.gitignore` line, before the dispatch. Three axes in a fixed order. Axis 1 is a BLIND
           cold read of the six changed sites, written to the report before round 4's report is
           opened; axis 2 is the closure audit of A1-3, A1-1, A1-1 addendum, A1-2, A1-4 and A1-5,
           each graded CLOSED / NOT CLOSED / CLOSED WRONG; axis 3 is the **regression check**, five
           named commands over step 7a's arm rule, §0.8's re-sited rows, §2's counts, the §5 heading
           chain, and the two sites that now discuss `docker compose config`.
           🔑 **Round 4's run-the-commands instruction carries over unchanged**, with the same
           allow-list of read-only probes and the same exhaustive deny-list. ⚠️ **A narrow scope is a
           budget instruction and not a blindfold**: the brief says a blocker found outside the delta
           is still reported.
         - **The one command that shows whether it left anything behind**:
           `Get-ChildItem docs/o4-plan-rev5-review-*.md`. The brief orders the report written FIRST
           with a `STATUS` block and appended finding by finding, so a killed leg still leaves a
           partial report; an absent file means it died before its first write.
         ⛔ **Whatever it returns, the verdict is stamped SINGLE LEG DELTA REVIEW.** Both halves
         matter later: it is not a council, and an ACCEPT means the six fixes hold and the regression
         checks are clean, **never** that all 5,397 lines have been re-read.
      0. ✅ **REV 4 IS WRITTEN, 2026-09-09.** All ten of leg A's findings are fixed and ticked, in
         four path-scoped commits: `3d134558` (both blockers), `1501a959` (both majors),
         `c5b20804` (all six minors), and **`09f414e2`** (the block run and its seven findings).
         Line numbers in the leg's report resolve against `08dd02c4`, not against
         the working copy, so anchor on the identifier.
         ✅ **AND THE ITEM THAT MATTERED IS DONE: ALL 46 POWERSHELL BLOCKS WERE EXTRACTED AND 43
         WERE RUN.** The count was 43 when rev 3's checklist was written and rev 4's own edits made
         it 46. It returned **seven** new defects, RB1 to RB7, every one of them a fact about how a
         tool behaves rather than about what the text says, and therefore invisible to reading:
         a gate whose pass is silence in two more places, a falsifier that reads clean over a column
         that does not exist, a fourth pytest exit code, a successful copy that renders red, and a
         timestamp that renders as a 14-line property table. **§0.8 carries the per-block record,
         the three blocks deliberately not run, and what each finding changed.**
         🔑 **The lesson leg A closed its report with is now measured rather than argued.** F8, F9
         and F10 came from executing a command; this pass ran every command and found seven more.
         Three of rev 3's four highest-severity findings and all seven of rev 4's came from the
         same instrument, and none from a cold read. **Whatever round 4 is, it should run the
         blocks, not only read them.**
      1. ✅ **REVIEW ROUND 4 IS CLOSED. VERDICT REJECT: 0 blockers, 1 major, 5 minors.** It was a
         SINGLE LEG, agent `opus-reviewer`, which is **Opus 5 at `max`**, on the operator's *"run the
         opus 4 max leg"*. ⚠️ **There is no Opus 4 on the roster**; `opus-reviewer` is the max-effort
         Opus leg and is what that instruction names. `opus-*` legs need no per-dispatch ask, unlike
         `fable-*` (ruling 2026-09-08). No second leg was launched: Codex stays unspent and is
         reserved for the post-implementation code review at step 10b.
         **The report is `docs/o4-plan-rev4-review-opus-2026-09-09.md`, 561 lines, committed at
         `b6cf729a` BEFORE it was acted on**, byte-exact but for a stripped UTF-8 BOM that
         `check_encoding` refuses; the hook's prescribed cp1252 round trip was again the wrong repair,
         because a byte probe found no `U+00C3` anywhere. It culled **19 raw candidates to 6**, and
         **11 of its 13 refutations were killed by running a command rather than by reading**. Its
         axis 2 scorecard on rev 4's closure of F1 to F10: 9 CLOSED, 0 NOT CLOSED, 1 CLOSED WRONG in
         part, that one being F3's third sub-claim, which is A1-3.
         ⚠️ **The leg reported Bash DEAD on this host in both halves of the D484 preflight**,
         re-probed after a context break with a fresh token and still dead, and `Edit` unavailable to
         it, so it built its report with `Add-Content` and ran every command through PowerShell.
         **The four facts, kept because a citation still resolves against them:**
         - **Report path**: `docs/o4-plan-rev4-review-opus-2026-09-09.md`. Un-ignored in
           `.gitignore` BEFORE the dispatch and confirmed with `git check-ignore -q <path>`
           returning exit **1**, the not-ignored answer. ⚠️ That command prints NOTHING on a pass,
           so read the exit code and not the silence (RB1). Two further paths,
           `docs/o4-plan-rev4-review-fable-2026-09-09.md` and
           `docs/o4-plan-rev4-review-codex-2026-09-09.md`, are named to the leg as OFF LIMITS and
           are deliberately **not** un-ignored, because neither leg was authorised.
         - **Commit the leg is reading**: **`72c95950`**. It is named here by the commit AFTER it,
           the same way `08dd02c4` could not name its own sha and `d11efcf1` named it. Findings
           cite line numbers against that revision, so resolve a citation with
           `git show 72c95950:tasks/o4-reemission-split-plan.md` rather than by opening the working
           copy, which will have moved. This sha-filling commit is the only one after it that the
           brief expects, and it changes nothing but this block.
         - **Scope**: the brief is `tasks/o4-rev4-review-brief.md`, committed before the dispatch.
           Three axes in a fixed order. Axis 1 is a BLIND cold read of rev 4 written to the report
           before leg A's report is opened; axis 2 is the closure audit of leg A's ten findings F1
           to F10; axis 3 attacks what has never had a reader, meaning §0.8, the seven `RB` fixes,
           the re-measured §2 counts and step 11a's settled `.env.prod` answer.
           🔑 **The instruction that separates this round from the last three is RUN THE COMMANDS**,
           with an allow-list of read-only probes and an exhaustive deny-list covering the deploy,
           any recreate, `git revert`/`commit`/`checkout --`, `docker compose cp`, every write SQL
           verb, and any edit under `src/`, `tests/`, `scripts/`, `config/` or `skills/`. Read-only,
           findings not edits. A pass is no blocker and no major.
         - **The one command that shows whether it left anything behind**:
           `Get-ChildItem docs/o4-plan-rev4-review-*.md`. The brief orders the report written FIRST
           with a `STATUS` block and appended finding by finding, so a killed leg still leaves a
           partial report; an absent file means it died before its first write.
         ⚠️ **A task notification saying a leg "stopped" describes the agent context ending, NOT the
         work.** That happened to round 3's leg A and again here; both reports on disk reached a
         verdict. **Read the file, not the notification.** If a leg is gone and its report is absent,
         re-dispatch fresh rather than resuming it: a resume replays context and gets less likely to
         land, not more.
         ⛔ **This verdict is stamped SINGLE LEG and is never read later as a council.**

         | id | grade | one line |
         |---|---|---|
         | A1-3 | **MAJOR** | step 7a's arm rule resolves BOTH of `T4`'s citations to the wrong tests, and its own count check fires a false S5 on the plan's only extend |
         | A1-1 | MINOR | §0.8 mis-sites four of its 46 rows, and `RB5`'s site list names a step whose block returned `36 passed` at exit 0 |
         | A1-1 addendum | MINOR | `b30`'s row says "4 hits" and lists three |
         | A1-2 | MINOR | §3's preamble says the premises run `P1 to P103` while §2 closes at P104 and §3 cites P104 twice |
         | A1-4 | MINOR | the coverage-and-status bullets sit under `#### Route 2: revert the rule and redeploy`, because a `### 5.5` heading is missing |
         | A1-5 | MINOR | step 11a says "re-run the comparison" and the plan holds no command for it; `sha256`, `Get-FileHash` and `fingerprint` return zero hits over 5,205 lines |
      2. ✅ **Review round 3 is CLOSED. It was dispatched as a two-model council and finished as ONE
         LEG.**
         Launched 2026-09-09, the Opus leg on the operator's *"you have my permission, continue
         with the next steps"* and the Fable leg on their *"yes make it a fable leg"* answering an
         ask that named the quota cost, per the standing ruling of 2026-09-08 that a `fable-*` leg
         needs their word every time. **Both legs were blind by construction**, launched separately
         and each forbidden to open the other's report path.
         ⚠️ **No leg adjudicates, and with one surviving leg there was nothing to adjudicate
         BETWEEN**, so the consolidation this session performs is not a council merge. It is the
         weaker thing available: re-running the findings that decide the verdict. Both blockers were
         re-run here and both hold. That is a check on the two findings, not a second opinion on the
         eight that were not re-run, and it is not decorrelation.

         | | leg A | leg B |
         |---|---|---|
         | agent | `opus-reviewer` | `fable-plan-reviewer` |
         | model, effort | Opus 5, `max` | Fable 5.1, `xhigh` |
         | report | `docs/o4-plan-rev3-review-opus-2026-09-09.md` | `docs/o4-plan-rev3-review-fable-2026-09-09.md` |
         | brief | `tasks/o4-rev3-review-brief.md` | that file PLUS `tasks/o4-rev3-review-brief-fable.md` |
         | brief committed at | `deb804a4` | `122fc9f9` |
         | state | ✅ **REPORTED, verdict REJECT** | ⛔ **DEAD, zero findings** |
         | report committed at | `a68726fc` | `466f9366` |

         ✅ **LEG A FINISHED AND ITS VERDICT IS REJECT: 2 blockers, 2 majors, 6 minors**, against a
         brief defining a pass as no blocker and no major. Its report is 820 lines and it culled
         **26 raw candidates to 10**, refuting 16 of its own. ⚠️ A task notification said the leg
         "stopped" without finishing; that describes the agent context ending, NOT the work, and the
         report on disk reaches a verdict. **Read the file, not the notification.**
         ⛔ **The report sat UNTRACKED from the leg's death until `a68726fc`**, which is the incident
         the gate-report rule exists to prevent, recorded here rather than passed over. It was
         committed byte-exact but for a stripped UTF-8 BOM, which `check_encoding` refused; the
         hook's prescribed cp1252 round trip was the WRONG repair here and would have mangled the
         file, because a byte probe found zero mojibake (no `U+00C3` anywhere) and legitimate
         non-ASCII content instead.

         | id | grade | one line | axis |
         |---|---|---|---|
         | F8 | **BLOCKER** | step 10's `Dnnn` command takes the last five matches by FILE POSITION, not the highest number, so the implementer allocates **D454**, which is a shipped decision | 2 |
         | F9 | **BLOCKER** | step 1's `python -c '...'` cannot run in PowerShell 5.1, which strips the embedded double quotes; the `SyntaxError` names `src/booksmart/main.py` and reads as the implementer's own edit | 2 |
         | F3 | **MAJOR** | step 7's mutation pass is the only test-running step with no pasteable command and no `PYTHONPATH`, and a missing `PYTHONPATH` satisfies its gate spuriously | 1 |
         | F7 | **MAJOR** | step 11b's flag verify passes on silence, and its expected output names three containers while the command inspects one | 2 |
         | F1 | MINOR | step 1a's "with nothing added" is false of the text it introduces | 1 |
         | F2 | MINOR | step 5's expected-pass enumeration reverts to "five" 490 lines after §5a establishes six | 1 |
         | F4 | MINOR | "four files" and "three files" about the same command | 1 |
         | F5 | MINOR | rev 3's own changelog mislabels four of the ten minors; A24 described nowhere, A26/A30 swapped | 2 |
         | F6 | MINOR | "sub-second" is withdrawn in §5.3 and survives verbatim in W2.5 | 2 |
         | F10 | MINOR | §5.4 route 1 step 2 is a Bash pipeline in a `powershell` fence; neither `grep` nor `sed` resolves here | 2 |

         ✅ **BOTH BLOCKERS RE-CONFIRMED IN THIS SESSION, by running them rather than by reading the
         leg's argument.** F8: the plan's own command returns `D453` as its highest visible number
         while the true maximum is **549**, and `**D454**` is already a shipped row at
         `docs/work-inventory.md:483`. (The leg measured 548; it is 549 now because another session
         allocated D549 in the interval, so its number was right when taken.) F9: run verbatim from
         a `.ps1` file, it exits 1 on `SyntaxError: unterminated string literal (detected at line
         1)`, with `src/booksmart/main.py` sitting in the offending text exactly as the leg
         described. **The other eight findings are NOT independently re-run** and are carried on the
         leg's evidence.

         ⛔ **LEG B WAS KILLED BY THE FABLE ACCOUNT LIMIT, 2026-09-09, and it confirmed NOTHING.**
         HTTP 429, *"You've reached your Fable limit"*, request `req_011Cet5iH46dPHKVKXUy7w4j`. Its
         report is on disk at 45 lines and is a STATUS block with three empty finding sections; its
         last message says it had read plan lines 1601 to 3400. **So there is nothing to continue
         FROM**, and the operator's standing allowance to *"continue from where it left off with
         opus max"* has no left-off point here: any replacement is a fresh dispatch that re-reads
         the plan from the start.
         ✅ **What the dead leg does establish, and it is worth keeping**: the brief worked. It ran
         the D484 three-part probe and found Bash dead in both halves independently; it caught that
         `git log --oneline -1 -- tasks/o4-reemission-split-plan.md` named `21d84ff7` rather than
         the `d11efcf1`/`08dd02c4` its brief expected, and correctly kept reviewing `08dd02c4` via
         `git show` rather than reading the drifted working copy.
         ⚠️ **A replacement leg on Opus 5 at `max` satisfies that allowance and does NOT restore
         what leg B was bought for.** The operator authorised Fable after an ask that framed the
         second leg's value as **decorrelation, not depth**; two legs in one family share their
         priors and their blind spots, which is the argument `.claude/agents/opus-reviewer.md`
         already encodes for a two-MODEL council. Codex is the decorrelating substitute and it is
         **measured alive**: `codex --version` is `codex-cli 0.153.4`, and
         `codex exec --model gpt-6-astra -c model_reasoning_effort=low` returned
         `COUNCIL_LEG_ALIVE` at exit 0 for 18,221 tokens on 2026-09-09. It bills to the ChatGPT
         account rather than the Claude quota. It needs the operator's word, because the
         authorisation of 2026-09-08 was spent on the rev 2 round.

         The four facts a resume cannot re-derive, common to both:
         - **Report paths**: the two above, un-ignored in `.gitignore` BEFORE each dispatch and each
           confirmed with `git check-ignore -q <path>` returning exit **1**, which is the
           not-ignored answer. A third path,
           `docs/o4-plan-rev3-review-codex-2026-09-09.md`, is named to both legs as OFF LIMITS and
           is **not** un-ignored, because no Codex leg was authorised: the authorisation of
           2026-09-08 was spent on the rev 2 round.
         - **Commit both are reading**: **`08dd02c4`**. Findings cite line numbers against that
           revision, so resolve a citation with
           `git show 08dd02c4:tasks/o4-reemission-split-plan.md` rather than by opening the working
           copy, which will have moved.
         - **Scope**: two axes in a fixed order. Axis 1 is a BLIND cold read of rev 3 written to the
           report before any earlier document is opened; axis 2 is the closure audit against the rev
           2 adjudication's ordered scope. The ordering is deliberate, so the independent half is
           not pre-weighted by a list somebody else wrote. The axis that matters is
           implementer-facing ambiguity, not prose. Read-only, findings not edits.
         - **The one command that shows whether either left anything behind**:
           `Get-ChildItem docs/o4-plan-rev3-review-*.md`. Both briefs order the report written FIRST
           with a `STATUS` block and appended finding by finding, so a killed leg still leaves a
           partial report; an absent file means that leg died before its first write.
         ⚠️ **If a leg is gone and its report is absent, re-dispatch fresh rather than resuming it**,
         and note in the new dispatch that a resume replays context and gets less likely to land,
         not more. **A Fable leg killed on limits may be continued on Opus 5 at `max`** (operator,
         2026-09-09), and that does NOT loosen the ask-every-time rule for a fresh Fable dispatch.
      3. ⛔ **Then the implementer, and it is BLOCKED until a revision passes a review round.** It
         has now been blocked four times for the same reason, so read the gate rather than the
         queue position: rev 1 and rev 2 were each rejected by a council, rev 3 and rev 4 each by a
         single leg. **Do not dispatch this against any revision before rev 5's own round returns a
         verdict.** The measured reason, rather than the cautious one: rev 3's F8 and F9 were both
         inside the implementer's own steps, so the first thing a dispatch would have done is run a
         broken command; rev 4 fixed those two, then found seven more of the same kind by running
         the blocks; and round 4 found an eighth, A1-3, in step 7a, which is also the implementer's.
         **Every round so far has found at least one defect in a command the implementer runs.**
         Dispatch `opencode/muse-spark-1.3-contributor-free` at
         `--variant xhigh` in its own git worktree, with a project-scoped `opencode.json` carrying
         an `instructions` array (neither the worktree nor that file exists yet). Tell it to read
         §0 whole before touching anything and to begin at §4 step 0. **Step 0 is a no-commit STOP
         gate**: if its falsifier band is non-empty the task stops there and the bound comes back to
         the operator (S1), so nothing is committed before that check has passed. **It stops at step
         10b** and hands back; steps 11 and 12 are the orchestrating session's and step 13 is the
         weekly signal review (D506).
DECIDED: the four rulings above; the first-loop bound is 660.0 s (O4-2); the step 13 cohort-share
         band is 30.0% to 50.0% around a 40.3% calibration share (P86, P87, S11); O4-7 is
         implemented as a tracked-dict read through a new `AIOrchestrator.get_tracked_signal` and
         NOT as a new `SignalUpdated` field; `_PASSTHROUGH_KEYS` in `websocket/serializers.py`
         gains the three `reemission_*` keys; `normalize_signal_summary` is deliberately left alone
         and gets a control arm that fails if somebody adds it; no frontend file is edited; §4 is
         14 steps, 0 to 13, with step 0 a no-commit STOP gate that re-runs O4-2's falsifier before
         any code is written.
         Taken in rev 3, so a resume does not re-argue them: the implementer's work ENDS at the new
         step 10b and steps 11 to 13 are explicitly not its own; §2 carries a FIFTH evidence label,
         `ruled`, for a decision no code can settle, rather than forcing R15 and R16 into one of the
         four; premise numbering is append-only, so a split row keeps its number and the new claim
         takes the next free one (P88 to P103 are rev 3's); and a rev 2 claim found false is
         RETRACTED in its own cell with the mechanism, never quietly rewritten. Six were:
         R10's reason, §5.4's rollback route, P70's label, P75's line count, P75's test count, and
         the `SimpleNamespace` half of P50 and P75.
OPEN: ✅ **NOTHING IS OPEN AND THE REVIEW GATE IS PASSED.** Round 6 returned ACCEPT with no blocker
      and no major, rev 7 closes its three minors, and the next action is the implementer dispatch
      rather than another round. What follows is the record of the last open item, which is closed.
      **The question was** who finishes round 5's axis 2, the closure audit that never ran, which
      reads round 4's report back against rev 5's six fixes and grades each CLOSED / NOT CLOSED /
      CLOSED WRONG. **The operator ratified a recommendation of mine (D298): spend the reserved Codex
      leg on round 6 now, with axis 2 folded in as an extra axis.** It is `NEXT` item 0aaa, and in
      round 6's brief it was **axis 3**, ordered ahead of the regression checks if the budget ran
      short. ✅ **It ran, in full, and returned 6 CLOSED of 6.** The budget never got tight enough for
      that ordering to matter, and axis 4 completed as well.
      **Why the reservation was released.** The Codex quota had been held for the post-implementation
      code review at step 10b. Implementation has not started, and the Opus weekly limit resets
      **2026-09-12, 8pm Africa/Harare**, long before step 10b arrives, so 10b takes the Opus leg
      instead and nothing is lost by spending Codex here. Their exact words on the option:
      *"Spend the reserved Codex leg on round 6 instead of step 10b."*
      **What the other three options were, so a resume does not re-argue them.** Wait for 09-12 and
      run it on Opus, which costs three days on a plan that is otherwise ready. Ask for a `fable-*`
      leg, which needs the operator's word every time (ruling 2026-09-08) and whose own limit had
      killed round 3's leg B the same week. Or a weaker model, which the global routing rule
      excludes and which five rounds argue against, since every one found its worst defect inside a
      command rather than in the prose.
      ⚠️ **The cost of folding it in, stated rather than hidden: axis 3 audits rev 5's fixes through
      the lens of rev 6 rather than blind.** The brief mitigates that by ordering axis 1 blind and
      first, and by warning that rev 6 has since edited two of round 4's six sites again, so a fix
      can have been correct in rev 5 and broken in rev 6.
      🔑 **That cost was paid and it is visible in the result, so do not read the 6/6 as free.** The
      leg found all three of its minors in axis 1, the blind half, and none in axes 2 or 3. A closure
      audit that grades everything CLOSED is the outcome this ordering makes most likely, and the
      thing that makes it credible here is that the same leg was finding real defects one axis
      earlier while it still had no list in front of it.
      ⚠️ **A dead leg is RE-DISPATCHED, never resumed.** A resume replays the context that ran it out
      of quota, and retries get less likely rather than more. That is why round 6 is a fresh brief
      pinned to `2d614248` rather than a continuation of round 5's leg.
      ✅ **NOTHING IS BLOCKING otherwise, and round 5's shape was DECIDED rather than left open.**
      It was a
      **narrow delta review, not a fifth full round**: `opus-phase-reviewer` at `xhigh` over the six
      rev 5 edits and the commands they touch, rather than `opus-reviewer` at `max` over all 5,200
      lines again. Three reasons, and the first is the strongest because it is the rejecting leg's
      own judgement rather than mine: round 4 closed by saying *"A1-3 is cheap to fix and should not
      need another full round. The other five are one-line corrections."* Second, rev 4's verdict
      carried **no blocker**, and the severity trend across four rounds is monotone: 9 blockers and
      10 majors, then 2 and 2, then 0 and 1. Third, a whole-plan re-read is the instrument that has
      been measured weakest in all four rounds. ⚠️ **What argues the other way, and it is why the
      round happens at all rather than being skipped: every round so far has found at least one
      defect inside a command the IMPLEMENTER runs**, and the delta review inherits round 4's
      run-the-commands instruction for exactly that reason.
      **This is my call, taken under the standing autonomy rule and recorded so a resume does not
      re-argue it.** `opus-*` legs need no per-dispatch ask; a `fable-*` leg would (ruling
      2026-09-08) and is not used. The **Codex leg on `gpt-6-astra`** stays available and stays
      unspent, probed alive 2026-09-09 (`COUNCIL_LEG_ALIVE`, exit 0, 18,221 tokens) and billed to the
      ChatGPT account rather than the Claude quota; that quota is reserved for the post-implementation
      code review at step 10b, which is where a different model family is worth most.
      ⚠️ **That last sentence is RETRACTED and is history: the Codex leg is SPENT, on round 6.** The
      reservation was released the same day on the reasoning in the top of this field, and step 10b
      takes the Opus leg instead. The paragraph above is kept as written because it is the record of
      round 5's shape, and only its closing clause has been overtaken.
      🔑 **And one thing is NOT open, because five rounds have measured it: the highest-yield
      instrument here is not another reader.** Rev 3's two blockers were invisible to reading and
      took one paste each; rev 4's seven `RB` findings came from running its own blocks; round 4's
      major came from running step 7a against `T4`; round 5's major came from running the same block
      against the two files rev 5 had left out, and six of its eight findings were `RAN`. **Every leg
      runs the commands.**
      Four things are deferred INTO the plan by design and are NOT gaps in it. The `Dnnn` number is
      allocated in `docs/work-inventory.md` at step 10 and nowhere earlier. P67, P68 and P99 are
      measurements the rev 2 leg could not re-run and are re-run by steps 0c, 8 and 13, and P70 is
      the INFERENCE from P99 that step 8 is what actually reaches. Whether
      `docs/golden-config-provenance.md` is un-ignored is settled by the `git check-ignore -v` at
      step 4e, which gives both branches. And the **coverage** of the new rule, meaning how often
      `directive_run_start` raises or `bd_ready()` is false at emission time, is unmeasured before
      deploy by construction: nothing in §2 can measure it, step 12's `class` column is the first
       read, and step 13's `unknown` count is the standing instrument. That is why step 13's
       "expected 0" is a claim about agreement and not about coverage.
       IMPL-DONE: step 1 3d9511b7 (prefactor; verify: specialist_live_true=1,
       delivery_fn=2, save_signal_import=1, save_signal_total=2, defs 1 calls 1,
       ruff clean, suite 7814 passed / 1 skipped / 26 deselected, same as step 0a).
       IMPL-DONE: step 2 783010a6 (tripwires; file suite 39 passed = 36 + 3).
       IMPL-DONE: step 3 1565b5be (Red A; cmd1 exit 2 two collection errors,
       cmd2 2 failed / 6 passed exit 1, each for its tabulated reason).
       IMPL-DONE: step 4 c0fbfcbd (green A; suite 7835 = 7814 + 3 + 18,
       ruff clean; one sanctioned deviation: a `# budget:` pragma above
       directive_run_start, without which gate 3 refuses the 21-line docstring).
       IMPL-DONE: step 5 cb73ac38 (Red B; 13 failed / 75 passed, no errors,
       every row its tabulated first-failure; T3-4 control green at red).
       IMPL-DONE: step 6 <sha-step-6> (green B; suite 7849 = 7835 + 14, ruff
       clean; O4-7 read for 6a/6b-third/6d, no new deviation).
       IMPL-NEXT: step 7 mutation pass, no commit (17 mutants from O4-13; commit
       the fix first per the step, then apply/kill/revert one at a time).
```

## 0. The implementer contract

**Read this whole section before step 1, and re-read §0.6 before every step.** Everything in it is a
fact about this repo that is not derivable from the code you are editing.

### 0.1 Environment: six things that cost an hour each if you guess

1. **`PYTHONPATH=src` is mandatory on every pytest run.** The editable install on this host resolves
   `booksmart` to a *different repository*, so without it you are testing another tree and a red
   suite is not necessarily yours. PowerShell: `$env:PYTHONPATH="src"`.
2. **`--no-cache` is mandatory on every ruff run.** ruff's cache is keyed on mtime, so a file nobody
   has touched keeps returning whatever verdict was written for it, however old. Without the flag
   this gate reports clean on a tree that is not, and it does so silently.
3. ⚠️ **A clean ruff run prints NOTHING, and so does a shell that accepted your command and ran
   nothing.** This host has an intermittent fault where a shell accepts a command, executes nothing,
   and reports success. **Before you believe any empty result, run a command whose empty output is
   impossible**: `git log --oneline -1`. If *that* comes back empty, your shell is lying to you;
   switch shells and re-run everything since your last non-empty output.
4. **You are in your own git worktree, but the parent tree is shared by other sessions.** Commit only
   the paths a step names, path-scoped: `git commit -- <paths>`. **Never `git stash`.**
5. **There is no CI.** The pre-commit hook (§0.2) and the commands you run by hand are the only
   gates that exist.
6. **`python -m pytest tests -q` deselects the `large` tier by default**, from `addopts` in
   `pyproject.toml`. That is correct and expected. Do not add `-m ""` to "fix" it.

### 0.2 The four pre-commit gates, and what satisfies each

The hook is `scripts/hooks/pre-commit`, installed once per clone with
`git config core.hooksPath scripts/hooks`. Run that command in your worktree before step 1.
⚠️ **It is four gates, not three**, and they run in this order. `--no-verify` is never the answer.

| # | gate | what it refuses | what satisfies it |
|---|---|---|---|
| 1 | `scripts/check_encoding.py`, over **every** staged path | a tracked file read as cp1252 and written back as UTF-8, which turns each non-ASCII character into a multi-character run | write files as UTF-8. If it fires on a file you did not intend to change, you have mangled it; restore it with `git checkout -- <path>` and redo the edit |
| 2 | ruff over staged Python | any lint, `I001` unsorted imports most often | `python -m ruff check --fix <files>` then re-stage. Put new imports in the existing alphabetical block |
| 3 | `scripts/comment_budget.py`, **added lines only** | a comment block over **3 consecutive lines**; a docstring over **15**; and past **10 net added comment lines**, an added-comment share over **50%** | keep every comment to at most 3 lines. ⚠️ **Only a line of CODE ends a block; a blank line does not**, so two three-line comment paragraphs separated by a blank line are one six-line block and will be refused. Where an exception is real, write `# budget: <one-line reason>` at the site |
| 4 | `scripts/test_hygiene.py`, **added lines under `tests/` only** | a **nonzero literal** `sleep()`; an `assert` that reads another object's `_private` attribute | never sleep in a test. **Private state may ARRANGE, never ASSERT**: `orch._active_signals["s1"] = {...}` in the arrange is fine and is used by the existing suite, but assert through a public seam (`orch.get_active_signals()`, a return value, a recorder, a persisted row). Where an exception is real, write `# hygiene: <reason>` on the line |

### 0.3 Test sizes

Every test carries a size and the collection hook in `tests/conftest.py` applies the matching
timeout. **Unmarked means small, and small gets 30 s.** `tests/integration` defaults to medium,
`tests/e2e` to large, everything else to small. An explicit `@pytest.mark.{small,medium,large}`
beats the directory default; declaring two sizes raises.

- **small**: one process, memory, and the source tree. No socket, no subprocess, no sleep, no
  database, no wall clock.
- **medium**: localhost, and may use a database, a file, or a subprocess.
- **large**: needs a running stack.

🔑 **`bd_session` is a database, so any test using it is `medium` and must say so.** This plan marks
them for you; do not remove a marker. `--strict-markers` is on, so a typo in a size is a collection
error rather than a warning.

### 0.4 The ten rules these steps are written to

They are stated so you can check the plan as you go. **If a step breaks one of them, that is a
defect in the plan and it goes to §0.6 STOP, not to your judgement.**

1. Every step names the file, the anchor identifier, and a `grep` command that finds it.
2. Every new function, test or fixture names an existing sibling to mirror, by identifier.
3. New code is written out in full, ready to paste.
4. Tests are written out in full.
5. The expected red is stated: which assertion fails and what it prints.
6. Every verify is one pasteable command with its expected output. Where a pass is empty output the
   step says so explicitly.
7. **No step contains a decision.** Any "if X" carries the command that determines X and the action
   for both branches.
8. One commit per step, with the exact commit message written out.
9. §0.5 and §0.6 are explicit.
10. §0.2 names the gates.

### 0.5 Do not touch

Nothing in this list is part of O4. Touching one is a defect even if the suite stays green.

- `src/booksmart/feeds/base.py` and any `BaseFeed` / `BaseOptionsFeed` interface.
- `services/rithmic-bridge/` and anything that would open a Rithmic connection from Python.
- `.env.prod`, `.env.staging`, `.env.example`. **Never open, read, copy or back up `.env.prod`.**
  ⛔ **And never run `docker compose config`, in any form.** It names no file, so the sentence above
  does not reach it, and it inlines every value of every `env_file` into what it prints. Rev 5 added
  this line: the test is not *am I opening `.env.prod`* but **does this command read it on my behalf
  and print what it found**, which also catches anything else that renders, templates, diffs, or
  dumps a config. Filter at the point of use, and prefer a check that needs no render at all.
- `alembic/` and `alembic.ini`. **This task adds no migration and needs none.**
- `config/` and `skills/`. Both are live bind mounts into the running production containers: an edit
  under either is inside production the instant it is saved; no build and no restart stand in front
  of it.
- `frontend/` and `frontend/dist`. **Never run a bare `npm run build`**; it writes straight into the
  live mount the public TLS edge serves. O4 changes nothing in the dashboard (ruling 4).
- `scripts/docker_autoheal.ps1`, `scripts/pg_backup.ps1`, `deploy/Caddyfile`.
- `src/booksmart/ai/orchestrator.py` **except** the one new accessor `get_tracked_signal`, added at
  step 6a. In particular do not edit `generate_signal`, the cooldown block, or any `SignalUpdated(`
  construction site. That single accessor is this file's only change in the whole plan.
- The regeneration path for `tests/fixtures/golden_config_gc.json`. That fixture is write-once: add
  the one key by hand.
- Any existing test's **assert**. Following a moved symbol is fine; changing what a test claims is a
  STOP.

### 0.6 Stop conditions

⚠️ **This is the ONLY stop list in the plan, and rev 3 made it so.** Rev 2 carried two lists that
were not identical: a seven-item prose list here, and an eleven-row `S1` to `S11` table in §5.2 that
nothing in §0 or §4 pointed at. The one you are told to re-read before every step was the shorter
one, so five stops existed and were unreachable. §5.2 is now a pointer to this section.

Stop, write what you found into this file's STATUS block under `OPEN`, and hand back. Do not work
around any of these. **None of them is a judgement call**: each has a trigger you can evaluate
without deciding whether it matters.

| # | trigger | where it fires | what to do |
|---|---|---|---|
| S1 | the falsifier band is not empty: `(10.0, 11.0]` minutes at step 0c, or `[603.0, 660.0)` seconds at step 8 | steps 0c and 8 | report the count and the offending ids. **Do not pick a different bound.** O4-2 rests on that band being empty (P67, P68, P69) |
| S2 | any test fails before work starts | step 0a | repo STOP condition. Report the failures; a pre-existing red is not yours to fix inside this task |
| S3 | the prefactor forces an edit to an existing **assert** | step 1 | change-detector finding. Report it with the assert and the failure; do not edit the assert |
| S4 | a red test fails for a reason other than the one tabulated | steps 3, 5 | fix the test, not the plan. A red that fails for the wrong reason proves nothing |
| S5 | a mutant survives | step 7 | report the mutant and the test output. **Do not weaken the mutant** to make it die |
| S6 | `run_start` differs between the old and new SQL on any id present in **both** | step 8 | report the ids with both values. O4-3 says the timestamp change moves no classification; a difference refutes that. Ids present in only one result set are counted separately and are not this stop (step 8b says why) |
| S7 | any anchor in this plan does not resolve by its `grep`, or resolves to code that does not look like what the step quotes | any step | re-locate by identifier. If the identifier itself is gone, a peer has moved the code; stop and report the symbol |
| S8 | a change would need `BaseFeed`, `BaseOptionsFeed`, a `.env` write, or a Rithmic path in Python | any step | repo STOP condition, hand over |
| S9 | `generate_signal` has a second return path that returns a signal without the `self._active_signals[signal["id"]] = signal` insert | step 2 | O4-1's whole argument fails. P1 and P2 say there is exactly one such insert; if that is no longer true the design comes back here before any code is written |
| S10 | the post-deploy `class` column reads `unknown` on every row | step 12 | the rule is running and doing nothing. `diagnose` binds, Phase 0 first |
| S11 | the withheld cohort's share is outside 30.0% to 50.0% | step 13 | report the share, the withheld count and the total, and hand over. **Do not re-tune the bound and do not widen the band**: D517 is ratified and the band is P87 |
| S12 | a peer commit has changed `save_signal`, `check_signal_levels`, `_signal_update_broadcast_suppressed` or `_low_tier_broadcast_suppressed` since this plan was anchored, or the text this plan quotes for one of them no longer matches | any step; check before steps 1, 5, and 6 | re-read the function whole and report the difference. P88's two-key conjunction and P25's branch order are what steps 5 and 6 rest on, so a change to either is a plan defect rather than a merge to resolve |
| S13 | you are about to delete implemented logic that is not yours | any step | repo STOP condition. Mention it in the report; do not delete it |
| S14 | a commit message written out in §4 is refused by `scripts/hooks/commit-msg` | any commit step | report the message, the hook's exact output and the step number. **Do not pass `--no-verify` and do not silently reword.** §0.7 gives the command that checked all eight; a refusal means the hook or the message has moved and the plan is wrong |
| S15 | step 13's rule-versus-SQL disagreement count is not zero | step 13 | report the disagreeing ids with both verdicts, and the two unresolvable counts beside them. O4-10's premise is that the two agree, so a disagreement is a finding about the rule and not a number to explain away. ⚠️ **Only the `disagreements` line fires this**, meaning rows where **both** sides resolved to a real class. The two `unresolvable` lines are expected to be non-zero on healthy data and are not this stop; step 8b's `rule_agreement` is what separates them |

**S12 and S13 were the two entries that existed only here in rev 2**, which is why they carry the
highest numbers rather than sitting in sequence: S1 to S11 keep the numbers they had, so every
citation written against rev 2 still resolves. S14 and S15 are new in rev 3.

### 0.7 Commit discipline

`scripts/hooks/commit-msg` gates the mechanical half. **Eight commit messages are written out in
§4**, one per commit: seven under a `**Commit:**` label, in steps 1, 2, 3, 4, 5, 6 and 8, and an
eighth in step 10 that carries no such label. **Eight is the whole set and the other six steps each
say why they are not in it**: steps 0 and 7 head with "no commit", step 9 folds its gate output into
step 10's commit, step 11 is the deploy, and steps 12 and 13 are checks that write nothing. So a
ninth written-out message would be a defect, not an omission. Every one of the eight passes the
gate. That is a measurement rather than a claim, and this is the command that made it:

```powershell
$plan = "tasks\o4-reemission-split-plan.md"
$lines = Get-Content $plan
$pat = '^(feat|fix|test|refactor|docs|chore|perf|build|ci|style|tasks|tooling|frontend|hooks)\([a-z0-9\-]+\): '
$out = Join-Path $env:TEMP "o4msgs"
if (-not (Test-Path $out)) { New-Item -ItemType Directory -Path $out | Out-Null }
Get-ChildItem $out -Filter *.txt | Remove-Item -Force
$n = 0
$failed = 0
for ($i = 0; $i -lt $lines.Count; $i++) {
  if ($lines[$i] -notmatch $pat) { continue }
  $n++
  $j = $i
  $body = New-Object System.Collections.Generic.List[string]
  while ($j -lt $lines.Count -and $lines[$j].Trim() -ne '```') { $body.Add($lines[$j]); $j++ }
  $file = Join-Path $out ("msg{0}.txt" -f $n)
  Set-Content -Path $file -Value $body -Encoding utf8
  python scripts\hooks\commit_msg_check.py $file | Out-Null
  if ($LASTEXITCODE -ne 0) { $failed++; Write-Output ("msg{0} at plan line {1} FAILED" -f $n, ($i + 1)) }
}
Write-Output ("messages checked: {0}   failed: {1}" -f $n, $failed)
```

**The expected last line is `messages checked: 8   failed: 0`, and both numbers matter.** A count
other than 8 means a message was added, deleted or reworded so that its subject no longer matches
the prefix pattern, and the check then silently skips it. A non-zero failure count is **STOP S14**.
Run it before step 1a and again before any commit whose message you have changed.

⚠️ **Rev 2 asserted the same thing in one sentence and the sentence was false.** Measured
2026-09-09 with the block above: **five of the eight were refused**, all on rule 6, body lines past
72 characters, at what were then plan lines 1414, 1533, 1998, 2564, and 2788. Rev 3 re-wrapped those
five bodies with the same words, and the command now returns zero. The lesson to carry is not about
those five lines: an assertion that a gate passes is worth exactly as much as the gate's own output,
so §0.7 gives you the gate.

If you write your own message: subject at most 72 characters, the summary after the `type(scope):`
prefix at most 50, lowercase after the prefix, a blank line before the body, body wrapped at 72, no
trailing period, **no em dash and no double hyphen**, no AI attribution footer and no
`Co-Authored-By`. **No emoji in code, in tests, or in a commit message.** Emoji in this plan
document are fine and this repo uses them. Check it with the same script the block above calls:
write the message to a file and run `python scripts\hooks\commit_msg_check.py <that file>`, which
exits 0 on a pass and prints the broken rule on a failure.

### 0.8 The block run: every command in this plan, executed

⚠️ **Read this section as a RECORD of what rev 4 did, not as an instruction to you.** It is here
because the alternative is a claim, and §0.7 above is the worked example of why a claim about a gate
is worth nothing next to the gate's own output.

**What was done, 2026-09-09.** Every ` ```powershell ` fence in this file was extracted to its own
script by a loop over the file rather than by eye, giving **46 blocks**, and 43 of them were run on
this host against `c5b20804`. Rev 3's checklist said 43 because that was the count before rev 4 split
step 7 into 7a/7b/7c and replaced the F7 and F10 blocks; the extractor was re-run after every edit
below and still answers 46.

**Why it was worth doing, and this is the whole argument for the item.** Both of rev 3's blockers
were commands nobody had executed. F8 was byte-identical in rev 2, so it survived two full councils
and a cold read. This pass found **seven more of the same class**, and not one of them is visible to
a careful reader, because every one is a fact about how a tool behaves rather than about what the
text says.

| id | where | what running it exposed | applied |
|---|---|---|---|
| **RB1** | step 4e | `git check-ignore -v` answers "not ignored" with **no output at all** at exit 1, so its pass is byte-identical to a dead shell | step 4e now prints `check_ignore_exit`, `ignore_rules` and a `git ls-files` companion whose empty output is impossible |
| **RB2** | §5.4 route 1 check 4 | **F7's exact defect, in a second place rev 4 missed.** A bare `Where-Object` over `.Config.Env` with no `.Count`, whose pass is silence — and rev 3's table read that silence as a specific diagnosis | rewritten as `suppress_env_lines` plus `suppress_is_false`, matching the shape rev 4 already gave step 11b |
| **RB3** | §5.4 route 1 check 4, and step 12 criterion 4 | `docker compose logs \| Select-String` returns empty, and empty is the PASS at one site and the FAILURE at the other. A dead pipe is identical to both | both now read the pipeline into `$log` first and print `log_lines_read`, which cannot legitimately be 0 on a running service |
| **RB4** | steps 0b and 8 | `docker compose cp` writes progress to **stderr**, so a SUCCESSFUL copy renders as a red `NativeCommandError` block at exit 0 | step 0b carries the rendering and the instruction to read the word `Copied`, not the colour |
| **RB5** | step 3 (both verify commands) and step 5 | a missing test FILE is pytest exit **4**, not 2, and its summary reads `no tests ran`, which looks like a pass | step 7b's exit-code table, which is this plan's authority for every `pytest_exit`, now has four rows |
| **RB6** | step 8 verify, and step 0c | reading an absent property returns `$null`, and **`$null -ne ''` is `$true`**. `rule_class_present` printed **192** against an expected 0, and `falsifier_band_rows` printed **0**, the PASS value, over a CSV with no such column | both blocks now assert the column exists first, and both comparisons carry a `$null -ne` guard |
| **RB7** | step 11a | a bare `(Get-Item .env.prod).LastWriteTimeUtc` renders as a **14-line property table**, not a timestamp, and the step then asks for a comparison across three different renderings by eye | four labelled ISO stamps plus `env_prod_is_older_than_container`, computed rather than eyeballed |

⚠️ **The prefix is `RB`, for "run-block", and it is deliberately NOT `R`.** §2 already owns `R1` to
`R16` for the rejected-options rows, and this plan cites those inline as `(R14)`. A second `R4` in
step 0b would resolve to "No date window on the directive read", which is exactly the mis-resolution
F5 was raised about.

🔑 **RB6 is the one to carry, because it is adjudication item 10 recurring one line below the line
that fixed it.** Item 10 replaced a hashtable comparison for exactly this reason: a miss returns
`$null`, and `$null` compares unequal to everything. Rev 2 fixed the lookup and left the two property
reads directly beneath it, and the result was that success criterion 3's falsifier reported clean
while measuring nothing. **Whenever this plan compares a PowerShell property or lookup against `''`,
ask what an absent one returns before reading the answer.**

**The three blocks that were NOT executed, and why each one stays that way.** All three are
production actions, and the rule is the same for all three: running a command to test a document is
not a reason to change production.

| id | block | reason |
|---|---|---|
| b41 line 4 | `up -d --force-recreate` on all three product services | it recreates the live stack and detonates whatever is staged in `.env.prod`. Lines 1 to 3 WERE run and printed `CADDY_DOMAIN = localhost`, which is the part that can fail |
| b44 line 2 | `git revert --no-edit <step 6 sha> <step 5 sha>` | the shas do not exist yet, and reverting on this shared tree would hit two other sessions. Line 1 WAS run |
| b46 | `.\scripts\deploy.ps1` | it is a deploy |

**Per-block record.** Result is what the block printed on this host at `c5b20804`, on 2026-09-09.

| block | site | result |
|---|---|---|
| b01 | §0.7 message gate | `messages checked: 8   failed: 0` |
| b02 | step 0a gates | `7814 passed, 1 skipped, 26 deselected in 207.75s`, exit 0; ruff `All checks passed!` |
| b03 | step 0b capture | copied (stderr, see RB4); `rows_before = 192` |
| b04 | step 0c falsifier | `falsifier_band_rows = 0`; after the RB6 fix, `has_mins_since_flip = True` |
| b05 | step 1 locate | 2 hits, `main.py:5799` and `main.py:805` |
| b06 | step 1 import probe | 1 hit, `main.py:5670` |
| b07 | step 1 verify | `specialist_live_true = 1`, `delivery_fn = 0`, `save_signal_import = 1`, `save_signal_total = 2`, ast `defs 0 calls 0`. ⚠️ `save_signal_total` is 2 before AND after step 1, so it cannot discriminate; `delivery_fn` (0 to 2) is the one that can, and the step's table already says so |
| b08 | step 2 verify | `36 passed`, exit 0. `tests/test_specialist_live_runtime.py` already exists; **step 2** appends to it, and step 5e appends again for T9 |
| b09 | step 3 locate | 20 hits in `test_emission_wiring.py` |
| b10 | step 3 locate | 7 hits in `test_config_golden_snapshot.py` |
| b11 | step 3 locate | 2 hits, `_live_frame` and `_history_frame` |
| b12 | step 3 verify, command 1 | **exit 4**, `no tests ran`. RB5. Correct: **step 3** creates those two files (3a writes the first, 3b the second) |
| b13 | step 3 verify, command 2 | **exit 4**, same |
| b14 | step 4 locate | 1 hit, `repository.py:118` |
| b15 | step 4e | **empty, exit 1**. RB1 |
| b16 | step 4f | 3 hits, `serializers.py:386`, `:429`, `:555` |
| b17 | step 4 verify | same gates as b02 |
| b18 | step 5 locate | 5 context lines around `main.py:818` |
| b19 | step 5 locate | 12 hits in `test_mech_candidate.py` |
| b20 | step 5 locate | 3 helper definitions with context |
| b21 | step 5 verify | **exit 4**, `no tests ran`. RB5 |
| b22 | step 6 locate | 1 hit, `orchestrator.py:3933` |
| b23 | step 6 locate | 2 hits, `main.py:805` and `:822` |
| b24 | step 6 verify | same gates as b02 |
| b25 | step 7 pre | `git status --porcelain` returned **11 entries**, not 0. ⚠️ Expected on THIS tree, which three sessions share; the gate is written for the implementer's own worktree |
| b26 | step 7a arms | `arm 1 =` through `arm 6 =`, one node id per line, definition order |
| b27 | step 7b | `1 passed in 0.06s`, `pytest_exit = 0` — the unmutated control, so a 0 here is correct and a 0 after a mutant is STOP S5 |
| b28 | step 7c | `dirty_files = 11`, same shared-tree caveat as b25 |
| b29 | step 8 locate | 5 hits in `reemission_split.py` |
| b30 | step 8 locate | **3** hits, `:866`, `:867`, `:872`. ⚠️ Rev 4 wrote "4 hits" beside a list of three; the step body says three and three is what the block returns |
| b31 | step 8 verify | `rows_before/after = 192/192`, `shared_ids = 192`, `added_ids = 0`, `run_start_changed = 0` — the correct control on an unchanged tree. `rule_class_present = 192` and `falsifier_band_rows = 0` are **RB6** |
| b32 | step 9 gates | suite green, ruff `All checks passed!`, `vale_changed` clean |
| b33 | step 10 Dnnn | `d_mentions = 571`, `highest_existing = 549` |
| b34 | step 10 | commit and `--stat` printed |
| b35 | step 10b handover | `main`, the repo path, 11 status entries. ⚠️ `Select-Object -First 60` truncated this on the first attempt and made it look unrun; re-run alone |
| b36 | step 11a | **14-line `DateTime` property dump**, then two bare ISO strings. RB7. Values: `.env.prod` `2026-09-08 20:02:37Z`, container created `2026-09-07T06:29:11Z`, started `2026-09-09T15:55:29Z` |
| b37 | step 11b verify | 3 labelled container lines, `suppress_env_lines = 0`. This is the F7 fix working, and it is what RB2 compares against |
| b38 | step 12 SQL | `(0 rows)` with the header intact. ⚠️ `-F"|"` survives PowerShell's native-argument quoting; the `\|` is not read as a pipeline |
| b39 | step 12 log | **empty**. RB3. A control without the filter returned 400 lines |
| b40 | §5.4 route 1 step 2 | `flag_lines = 0`, the correct pre-deploy answer |
| b41 | §5.4 route 1 step 3 | lines 1-3 run: `CADDY_DOMAIN = localhost`. Line 4 NOT RUN |
| b42 | §5.4 route 1 step 4 | 3 container lines, then **two silences**. RB2 and RB3 |
| b43 | §5.4 route 1 step 5 | `(0 rows)` with the header intact |
| b44 | §5.4 route 2 step 1 | line 1 run, 12 commits. Line 2 NOT RUN |
| b45 | §5.4 route 2 gates | same gates as b02 |
| b46 | §5.4 route 2 deploy | NOT RUN |

## 1. Goal and success criteria

Implement D517: a mech signal emitted on the first signal-loop after its directive flips is
**recorded and not sent**.

- **"Recorded"** means everything that happens to a delivered signal except the Telegram send: it is
  tracked in `_active_signals`, persisted to `booksmart_data.signals` with the whole payload,
  published on the event bus, shown in the dashboard, and scored through `signal_events`.
- **"Not sent"** means the trader's Telegram signals thread receives neither the signal card nor its
  lifecycle pings.

⚠️ **Scope, ruling 4, and it is deliberate: O4 means "not delivered on Telegram", nothing wider.**
The dashboard keeps showing withheld signals, marked. This is a reasoned scope exemption rather than
an oversight or a closed frame: the dashboard's signal pool is a research and review surface, the
row has to be there for the withheld cohort to be reviewable at all (O4-8b), and how such a row
should *render* is product text that only the operator writes. The monitoring Telegram topic is also
out of scope in the same direction, because it reaches developers rather than the trader.

**Done and verified is the conjunction of all six:**

1. `$env:PYTHONPATH="src"; python -m pytest tests -q` green, and
   `python -m ruff check --no-cache src scripts tests` clean, on a tree where each red commit in §4
   sits **ahead of** its green commit in `git log`.
2. Every mutant in §3 O4-13 applied one at a time, killed by the test named against it, and
   reverted, with `git status` clean afterwards. **M1 must be killed through the
   `MECH_POSITION_OPEN` seam, not through a read of `_active_signals`.**
3. Against the live database, the modified `scripts/sql/signal_directive_lag.sql` returns the same
   `run_start` per signal id as the unmodified one on every row of the population (**step 8's
   verify**), and no row in the population has `seconds_since_flip` in the half-open interval
   `[603.0, 660.0)`. The second half is the falsifier for O4-2's bound move; a non-empty result means
   660 s and 603 s classify different rows and the bound goes back to the operator.
   ⚠️ **The falsifier runs twice, deliberately.** **Step 0c** runs it before any code, over the
   existing `mins_since_flip` column, as the band `(10.0, 11.0]` minutes; that covers `[603, 663)` s,
   slightly wider than needed, and over-covering is the safe direction. **Step 8** re-runs it exactly
   once the `seconds_since_flip` column exists. Step 0c is the one that can stop the task.
4. After deploy, the first `first`-class emission appears as a `booksmart_data.signals` row whose
   payload carries `reemission_class="first"` and `reemission_suppressed=true`, **no** message for
   it in the product's Telegram signals thread, and a `booksmart_data.signal_events` row when its
   first level is hit.
5. **The marker is on the persisted payload and the row is still on the dashboard.** Two checks, and
   a third thing that is deliberately not checked:
   - **Persisted payload, all three keys.** Step 12's query prints `reemission_class`,
     `reemission_suppressed` and `reemission_seconds_since_flip` off the `booksmart_data.signals`
     row, and no column is empty on a classified row. Criterion 4 names the first two because they
     are what "recorded and not sent" means; the third is here because it is the number the weekly
     re-check and O4-2's falsifier both read.
   - **Dashboard row present.** The withheld signal still appears in the dashboard's signal list
     (ruling 4, O4-8b). What this checks is the row's **presence**, not its marking: the list is
     `normalize_signal_summary`, which R6 deliberately leaves alone, so it carries no
     `reemission_*` key and is not supposed to. The marker reaches the frontend through the detail
     reply, `normalize_signal_full` (P38), which is the shape the signal card reads (P44) and is
     pinned by T8's history arm. There is no post-deploy command for that arm, because compose
     publishes no `WS_PORT`, so the suite is the whole of the evidence for it.
   - ⛔ **The live `SIGNAL_CREATED` frame does NOT carry `reemission_class`, and a frame without it
     is correct rather than a defect.** See O4-6, fourth bullet. `generate_signal` publishes
     `SignalGenerated` right after the insert (P4), the server serializes it to a string at publish
     time (P92), and the loop classifies afterwards, so the keys do not exist on the dict when the
     frame is built. The live serializer *does* apply `_PASSTHROUGH_KEYS` at `serializers.py:429-431`
     and T8 does have a live arm, which is why this reads as a contradiction on a first pass: the
     keys are **absent at publish time**, not dropped by the serializer.

   ⚠️ **Rev 2's criterion 5 required the opposite of that last bullet, and §1 says done is the
   conjunction of all six, so rev 2 could not be finished by any implementation.** Do not "fix" it
   by publishing a second `SignalGenerated`, by moving the publish after classification, or by
   re-serializing the frame once the keys exist. Each of those is a change to the live emission path,
   made for a marker no reader needs in real time, and O4-6 rejected all three.
6. The first weekly signal review after deploy (D506) reports zero rows where the rule's stored
   class disagrees with the SQL's, plus the withheld count, the `unknown` count and the **share of
   the population that is `first`**. That share is the collapse detector, and step 13 gives it a
   number rather than a judgement: the calibration share is **40.3%** (P86) and the band is
   **30.0% to 50.0%**. Outside it, stop and hand over (S11). A falling share is the dangerous
   direction, because the rule then reads as running while withholding nothing.

## 2. Premises

**One row, one claim, one label, one piece of evidence.** Every inference is split off the
measurement it was drawn from, because an inference cannot inherit a measurement's label.

**The five labels, and the fourth and fifth are both deliberate.**

- **mechanism** - the code forces the claim. Evidence is a `file:line` that the rev 2 planner opened
  with `Read` on 2026-09-08. Not remembered, not carried from rev 1.
- **measured** - a command whose output is exactly the quantity claimed. Evidence is the command and
  its output. ⚠️ **The rev 2 planner had no shell and ran no query.** Every `measured` row here is
  therefore attributed in its label to the leg that ran it, and **every one of them has a step in §4
  that re-runs it**. A `measured` row you cannot re-run is not evidence you may build on.
- **observed** - a pattern over N samples, worded as "held on the N measured". Not "always".
- **derived** - a deduction, and **it carries no evidence of its own**. It is exactly as strong as
  the rows named in its evidence cell. It exists as its own label because AGENTS.md forbids an
  inference from inheriting a measurement's label, and the honest way to satisfy that is to make
  every conclusion visible as a conclusion rather than to promote it.
- **ruled** - the operator decided it, so no code and no query can settle it and none is offered.
  Evidence is the ruling itself and where it is recorded, per `tasks/operator-rulings.md`. ⚠️ **Added
  in rev 3, and it is a correction rather than a new category.** R15 and R16 read `mechanism` in
  rev 2 while their evidence cells pointed at prose, one at another task file and one at this file's
  own ruling box, so both were document citations wearing a label that says the code forces the
  claim. Neither fits any of the four above: nothing in `src` decides that D517 stays ratified or
  that the dashboard keeps showing withheld signals. **The rule is that a label which does not fit
  gets named, not forced**, which is the same move P70 got in this revision, and the reason it is
  worth a fifth label rather than a footnote is that a reader auditing a `mechanism` row is entitled
  to open a file and see the claim in it. A `ruled` row tells them there is nothing to open and who
  to ask instead. Two rows carry it, R15 and R16, and **a claim about code may never take it**.

⚠️ **Anchors are identifiers first.** Every `file:line` below was read on 2026-09-08 against the
working tree the Working notes describe. Locate by the identifier in the claim, then check the line.

### 2.1 The emission path: `src/booksmart/ai/orchestrator.py`

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P1 | `generate_signal` tracks the signal with `self._active_signals[signal["id"]] = signal` | mechanism | `orchestrator.py:1765` | 2026-09-08 |
| P2 | `generate_signal`'s `return signal` is after that line | mechanism | `orchestrator.py:1814` | 2026-09-08 |
| P3 | **Every signal a caller receives has already been tracked**, so the caller cannot skip the insert | derived | P1 and P2: `:1765` precedes `:1814` and no `return signal` sits between them | 2026-09-08 |
| P4 | `generate_signal` publishes `SignalGenerated` after the insert | mechanism | `orchestrator.py:1768-1776` | 2026-09-08 |
| P5 | `generate_signal` records the attempt as `OUTCOME_EMITTED` with `suppressed_duplicate=False` | mechanism | `orchestrator.py:1790-1808` | 2026-09-08 |
| P6 | The same-direction cooldown records `OUTCOME_EMITTED` with `suppressed_duplicate=True` and returns `None` **before** the insert | mechanism | `orchestrator.py:1716-1742`, `return None` at `:1742` | 2026-09-08 |
| P7 | `signal["timestamp"] = datetime.now(timezone.utc).isoformat()` is set before the cooldown | mechanism | `orchestrator.py:1705` | 2026-09-08 |
| P8 | `signal["ai_provider"] = micro_result.provider` is set before the cooldown | mechanism | `orchestrator.py:1694` | 2026-09-08 |
| P9 | `_active_signals` is written at exactly two places and is never deleted, popped, or cleared | measured (rev 2 planner) | `Grep "_active_signals" src/booksmart/ai/orchestrator.py` returns 20 lines: init `:509`, writes `:1765` and `:4194`, reads `:1148 :1199 :3437 :3934 :3963 :4144`, and no `del`, `.pop` or `.clear` | 2026-09-08 |
| P10 | It therefore **grows monotonically within a process**, so a tracked dict is still reachable by id after its status changes | derived | P9 | 2026-09-08 |
| P11 | `_select_active_position` filters on status, instrument, signal type and an unhit target, and reads nothing about delivery | mechanism | `orchestrator.py:1137-1156` | 2026-09-08 |
| P12 | `_build_mech_candidate` sets `failed_gate = _MECH_POSITION_OPEN_GATE` when `_select_active_position` returns a same-side position | mechanism | `orchestrator.py:3555-3559`; the constant is `"MECH_POSITION_OPEN"` at `:215` | 2026-09-08 |
| P13 | `get_active_signals` is the public accessor over `_active_signals`, one line | mechanism | `orchestrator.py:3933-3934` | 2026-09-08 |
| P14 | A private by-id lookup on `_active_signals` already exists inside the class | mechanism | `orchestrator.py:3437`, `signal = self._active_signals.get(signal_id)` | 2026-09-08 |
| P15 | `rehydrate_active_signals` writes each persisted ACTIVE payload into `_active_signals` **verbatim** | mechanism | `orchestrator.py:4194` | 2026-09-08 |
| P16 | A payload key therefore survives a restart, and a pre-deploy ACTIVE signal is rehydrated **without** any key this plan adds | derived | P15 | 2026-09-08 |
| P17 | `src` has exactly three `SignalUpdated(` construction sites, all in `orchestrator.py`: REVERSED, STOP_HIT, TARGET_HIT | measured (rev 2 planner) | `Grep "SignalUpdated\(" src` returns `orchestrator.py:1222`, `:3990`, `:4019` and nothing else | 2026-09-08 |
| P18 | STOP_HIT and TARGET_HIT are published with `publish_sync` from inside `check_signal_levels` | mechanism | `orchestrator.py:3989-3998` and `:4018-4028`, inside `check_signal_levels` at `:3936` | 2026-09-08 |
| P19 | `check_signal_levels` iterates `self._active_signals.values()` | mechanism | `orchestrator.py:3963` | 2026-09-08 |
| P20 | It is awaited from the tick handler, once per trade second | mechanism | `main.py:6482`, guarded by `if second != last_signal_level_second:` at `:6481` | 2026-09-08 |
| P21 | **A lifecycle ping can therefore fire for a signal between its insert at `:1765` and any later mutation of that dict by the live loop.** This is the residual window R8 names | derived | P18, P19, P20, and P3 | 2026-09-08 |
| P100 | **What sits inside that window is up to two Telegram sends and two database round trips**, so its width is bounded by work the process is already doing rather than by a timer. In order: the attempt record inside `generate_signal` after the insert (round trip 1); the ARMED_SETUP advisory, conditional (send 1); the macro-fallback alert, conditional (send 2); five in-memory stamps; then `directive_run_start` inside `_mark_reemission` (round trip 2), after which the marker is written and the window closes | mechanism | `orchestrator.py:1790-1808` (`_record_attempt_safely`, `OUTCOME_EMITTED`); `main.py:5775-5784` (`consume_pending_armed_setup` then `bot.broadcast_brief_alert`); `main.py:5793-5797` calling `_broadcast_macro_fallback_alert_if_needed`, whose send is `main.py:3589-3594` behind `if not alert_text: return`; `main.py:5799-5803`; then O4-4 and step 6b. ⚠️ **Replaces rev 2's "sub-second window", which nothing measured** | 2026-09-09 |

### 2.2 The live loop and the two Telegram gates: `src/booksmart/main.py`

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P22 | `main()` spans the file from its `async def` to the next module-level `def`, so every name defined between them is one closure scope | measured (rev 2 planner) | `Grep "^(async )?def " src/booksmart/main.py`: `async def main()` at `:2088`, next module-level def `run()` at `:6682` | 2026-09-08 |
| P23 | `orchestrator = AIOrchestrator(` is a local of `main()` and is bound before `on_signal_update` is defined | mechanism | `main.py:3161` against `:5041`, both inside the span at P22 | 2026-09-08 |
| P24 | The live loop calls `orchestrator.generate_signal(...)` with `macro_brief_override` and `brief_producer=snapshot.producer` | mechanism | `main.py:5764-5771` | 2026-09-08 |
| P25 | The delivery block after the None-check stamps five `specialist_*` keys, saves inside `try/except`, then branches on `_low_tier_broadcast_suppressed` with `await bot.broadcast_signal(signal)` in the `else` | mechanism | `main.py:5799-5827` | 2026-09-08 |
| P26 | `_save_signal` is `save_signal`, imported locally at the top of the loop coroutine | mechanism | `main.py:5670`, `from .signals.repository import save_signal as _save_signal` | 2026-09-08 |
| P90 | Before step 1, `main.py` holds **exactly one** `import save_signal as _save_signal` and **exactly two** occurrences of `_save_signal` in total: that import at `:5670` and its one call at `:5805` | measured | `@(Select-String -Path src\booksmart\main.py -Pattern "_save_signal").Count` returns 2 and the same over `"import save_signal as _save_signal"` returns 1, at `980d56f8`, `main.py` clean in the working tree | 2026-09-09 |
| P91 | `ruff` refuses an orphaned function-local `from .signals.repository import save_signal as _save_signal` in `main.py` with `F401 imported but unused`. `F` is selected in `pyproject.toml`, `ignore` is empty, and the only `per-file-ignores` entry is `B023` on a different file | measured | that exact three-line coroutine piped through `python -m ruff check --no-cache --stdin-filename src/booksmart/main.py -`, which exits 1 on `F401` | 2026-09-09 |
| P27 | `bot.broadcast_signal(` has exactly one call site in `src` | measured (rev 2 planner) | `Grep "broadcast_signal\(" src` returns two lines: the def at `telegram/bot.py:583` and the call at `main.py:5827` | 2026-09-08 |
| P28 | `_low_tier_broadcast_suppressed(signal: dict, broadcast_low: bool) -> bool` is a module-level gate that exempts a reversal and returns True only for an explicit LOW | mechanism | `main.py:805-819` | 2026-09-08 |
| P88 | `_low_tier_broadcast_suppressed`'s return is a **conjunction of two keys**: `str(signal.get("confidence", "")).upper() == "LOW" and bool(signal.get("confidence_explicit"))`. A signal dict carrying `confidence="LOW"` and no `confidence_explicit` key is **not** suppressed | mechanism | `main.py:816-819` | 2026-09-09 |
| P89 | A mech candidate sets `signal["confidence_explicit"] = True` unconditionally, on the same three lines that set `signal_type` and `confidence`, so a real mech signal arriving at the delivery function always carries it True | mechanism | `orchestrator.py:3582-3584` | 2026-09-09 |
| P29 | `_signal_update_broadcast_suppressed(event, broadcast_low: bool) -> bool` is its lifecycle sibling and exempts REVERSED | mechanism | `main.py:822-832` | 2026-09-08 |
| P30 | `on_signal_update` returns early on that gate and otherwise calls `bot.broadcast_signal_update(event)` | mechanism | `main.py:5041-5049`, gate at `:5047` | 2026-09-08 |
| P31 | `on_signal_update` is subscribed to `SignalUpdated` | mechanism | `main.py:5107` | 2026-09-08 |
| P32 | `_persist_signal_event` writes a `signal_events` row for every `SignalUpdated` and reads nothing about delivery | mechanism | `main.py:1597-1611` | 2026-09-08 |
| P33 | It is subscribed to `SignalUpdated` **separately**, from `register_indicator_output_handlers` | mechanism | `main.py:1660`, against `main.py:5107` for the other subscriber | 2026-09-08 |
| P34 | **Outcome scoring is therefore independent of the Telegram gate**, because the gate returns inside `on_signal_update` and `_persist_signal_event` is a different subscriber | derived | P30, P32, P33 | 2026-09-08 |
| P35 | The loop's cadence is `AIConfig.signal_interval_seconds`, default 600 | mechanism | `main.py:5672`, `interval_seconds = ai_config.signal_interval_seconds`; `config.py:223` | 2026-09-08 |

### 2.3 The wire: `src/booksmart/websocket/serializers.py` and `frontend/src`

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P36 | `_PASSTHROUGH_KEYS` is a nine-key tuple that is forwarded verbatim when present and omitted when absent | mechanism | `serializers.py:386-396` | 2026-09-08 |
| P37 | `serialize_signal_generated` emits `"eventType": "SIGNAL_CREATED"` and applies the tuple | mechanism | `serializers.py:415` and `:429-431` | 2026-09-08 |
| P38 | `normalize_signal_full` applies the same tuple | mechanism | `serializers.py:555-557` | 2026-09-08 |
| P39 | ⚠️ **`normalize_signal_summary` does NOT apply the tuple.** It builds six keys and special-cases `episode_emission` alone | mechanism | `serializers.py:561-577`, the only passthrough is `if "episode_emission" in payload:` at `:575-576` | 2026-09-08 |
| P92 | The WebSocket server turns an event into a **string** at publish time, before buffering or broadcasting it, so a later mutation of the signal dict cannot reach a frame that is already out | mechanism | `server.py:_on_event` at `:1059`: `serialize(event)` `:1066`, `json.dumps(data)` `:1067`, `self._buffer_message(event_type, message)` `:1071`, `await self._broadcast(message, ...)` `:1082` | 2026-09-09 |
| P93 | On this host's Windows PowerShell, an **unwrapped** `(pipeline).Count` over exactly **one** matching `PSCustomObject` prints an **empty line**. Zero matches print `0` and two print `2`, so only the one-match case goes silent. `@(pipeline).Count` prints `1`. A `String` pipeline prints `1` unwrapped, which is why the effect looks like a myth when re-checked with `@('x')` | measured | `$PSVersionTable.PSVersion` reads major 5, minor 1, build 26100, revision 9444; the five-arm probe over two `[pscustomobject]` rows and two strings returned `[]`, `[1]`, `[0]`, `[2]`, `[1]` in that order | 2026-09-09 |
| P94 | **pytest aborts the whole session on a collection error**, so a run mixing files that fail to import with files that fail an assertion reports `<k> errors` under `Interrupted: <k> errors during collection`, exit 2, and runs **no test at all**. `--continue-on-collection-errors` makes the same run report `2 failed, 6 passed, 2 errors`, exit 1; splitting the files into two runs gives `2 errors` exit 2 and `2 failed, 6 passed` exit 1 | measured | `python -m pytest --version` is `9.0.2`; a three-file reproduction (two failing imports, one file of two failing and six passing tests) run four ways in `<scratchpad>\a7probe2`, returning those four summary lines, and returning those exit codes | 2026-09-09 |
| P95 | `tests/test_config_golden_snapshot.py` collects **exactly four** tests, so step 3c makes it five and command 2's `6 passed` is four of them plus the two controls in `tests/websocket/test_reemission_keys.py` | measured | `python -m pytest tests/test_config_golden_snapshot.py --collect-only -q` prints `4 tests collected`, at `f406bcd4`, that file clean in the working tree | 2026-09-09 |
| P40 | P39 **refutes** the Fable leg's B1 and the adjudication's A1, both of which state that both normalizers read the tuple. Adding keys to the tuple marks the live frame and the detail path and **not** the list | derived | P36, P38, P39 | 2026-09-08 |
| P41 | `serialize_signal_updated` emits four keys only, so nothing added to `SignalUpdated` would reach the wire | mechanism | `serializers.py:445-452` | 2026-09-08 |
| P42 | ⚠️ **The frontend DOES consume the `SIGNAL_CREATED` frame.** `useSignalFeed` subscribes to it and upserts into the signal store | measured (rev 2 planner) | `Grep "SIGNAL_CREATED" frontend/src`: `features/intel/useSignalFeed.ts:121` `ds.subscribe(product, 'SIGNAL_CREATED', ...)`, plus `useGatedAttempts.ts:94`, `types/events.ts:37,255,564`, `services/ws/topics.ts:27` | 2026-09-08 |
| P43 | P42 **refutes rev 1's P16**, which read "the frontend consumes no `SignalGenerated` frame; its only signal event is `SIGNAL_UPDATED`". Every decision rev 1 rested on that premise has to be re-derived | derived | P42 | 2026-09-08 |
| P44 | The signal card reads the `normalize_signal_full` shape from the detail reply and from the live frame | mechanism | `frontend/src/features/intel/signalCard.ts:3` | 2026-09-08 |

### 2.4 Persistence: `src/booksmart/signals/repository.py` and the models

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P45 | `save_signal` stores the **whole signal dict** in the JSON `payload` column | mechanism | `repository.py:60`, `payload=signal` | 2026-09-08 |
| P46 | **A payload key therefore needs no schema change and no migration to be queryable** as `payload->>'<key>'` | derived | P45 | 2026-09-08 |
| P47 | `save_signal` returns 0 without writing when `bd_ready()` is false | mechanism | `repository.py:50-52` | 2026-09-08 |
| P48 | `save_signal` mints `generated_at` itself at save time and returns only the row id | mechanism | `repository.py:61` and `:67` | 2026-09-08 |
| P49 | **The rule cannot read `signals.generated_at`**, because the class has to be stamped into the payload before `save_signal` runs | derived | P45, P48 | 2026-09-08 |
| P50 | `get_latest_signal` is the house read idiom: `bd_ready()` guard, `bd_degraded(name)`, `async with get_bd_session() as db`, `select(...).where(...).order_by(...desc())`, `.scalars().first()` | mechanism | `repository.py:118-155` | 2026-09-08 |
| P51 | `get_signal_by_code(code, instrument=None)` is the public read a test uses to check a persisted payload | mechanism | `repository.py:339` | 2026-09-08 |
| P52 | `save_staging_mech_directive` mints `now` in Python and takes no timestamp parameter | mechanism | `repository.py:963`, used for `created_at` at `:966` and `generated_at` at `:996` | 2026-09-08 |
| P53 | **A test cannot backdate a directive row through the producer**; it must construct `StagingMechDirectiveModel` rows directly | derived | P52 | 2026-09-08 |
| P54 | `StagingMechDirectiveModel.__tablename__` is `staging_mech_directives`; `created_at`, `brief_mode` and `generated_at` are NOT NULL; `instrument` and `bias` are nullable | mechanism | `core/booksmart_data_models.py:300`, `:303`, `:307`, `:335`, `:306`, `:309` | 2026-09-08 |
| P55 | `sqlalchemy[asyncio]>=2.0`, `asyncpg` and `aiosqlite` are declared dependencies | mechanism | `pyproject.toml:13-15` | 2026-09-08 |
| P56 | None of `reemission`, `directive_run_start`, `get_tracked_signal`, `suppress_first_loop` or `_persist_and_deliver_live_signal` exists anywhere in `src` | measured (rev 2 planner) | `Grep "reemission\|directive_run_start\|get_tracked_signal\|suppress_first_loop\|_persist_and_deliver_live_signal" src`: **no matches found** | 2026-09-08 |

### 2.5 The analysis scripts

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P57 | The SQL defines a flip as `bias IS DISTINCT FROM prev_bias` over `staging_mech_directives` partitioned by instrument and ordered by `generated_at`, and a run's start as the `MIN(generated_at)` of the run | mechanism | `scripts/sql/signal_directive_lag.sql:15`, `:21-22`, `:26` | 2026-09-08 |
| P58 | It attaches each signal to the latest directive at or before it, matching on `m.instrument = s.instrument` (exact equality) | mechanism | `signal_directive_lag.sql:46-48` | 2026-09-08 |
| P59 | The population is `payload->>'ai_provider' = 'mech' AND payload ? 'entry_price'` | mechanism | `signal_directive_lag.sql:33` | 2026-09-08 |
| P60 | ⚠️ Both joins are **INNER**, so a signal with no attachable directive is dropped from the output entirely rather than reported as unclassified | mechanism | `signal_directive_lag.sql:43-49` (`JOIN LATERAL ... ON TRUE`) and `:50` (`JOIN runs r`) | 2026-09-08 |
| P61 | The directive scan is bounded at a fixed date, `generated_at >= '2026-08-01'` | mechanism | `signal_directive_lag.sql:17` | 2026-09-08 |
| P62 | The lag is `ROUND((EXTRACT(EPOCH FROM (s.generated_at - r.run_start)) / 60)::numeric, 1)` and is emitted as `mins_since_flip` | mechanism | `signal_directive_lag.sql:40-41` | 2026-09-08 |
| P63 | The script's first-loop predicate is `lag <= FIRST_LOOP_MINUTES` with `FIRST_LOOP_MINUTES = 10.0` | mechanism | `scripts/reemission_split.py:462` and `:479` | 2026-09-08 |
| P64 | `ROUND(x/60, 1) <= 10.0` is exactly `x < 603.0` seconds, so the published split's bound is 603.0 s | derived | P62 and P63: the round-half-up boundary of `10.05` minutes | 2026-09-08 |
| P65 | The CSV loader skips any row whose `mins_since_flip` cell is empty | mechanism | `scripts/reemission_split.py:870`, `if row.get("mins_since_flip"):` | 2026-09-08 |
| P66 | **Changing the SQL's joins to LEFT is therefore behaviour-preserving for the Python consumer**: a NULL lag reaches the CSV as an empty cell and is skipped | derived | P60 and P65 | 2026-09-08 |

### 2.6 The statistics, and none of them was run by this planner

⚠️ **Read this preamble before using any row in this block.** The rev 2 planner has no shell. Every
row here was run by a different leg on 2026-09-08 and is carried with its query so the implementer
can re-run it. **Every row that carries a decision has a step in §4 that re-runs it**, named in its
own evidence cell. If a re-run disagrees, the step is a STOP and the bound goes back to the operator.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P67 | On the measured population the largest `first` row sits at **602.403 s** after its flip and the smallest `repeat` row at **792.286 s**, so the interval `[602.403, 792.286)` contains no row | measured (Fable review leg, not re-run here) | the leg's per-row seconds query over `booksmart_data.signals` joined to `staging_mech_directives`. **Re-run by §4 step 0c**, which counts CSV rows with `mins_since_flip` in `(10.0, 11.0]` and requires 0 | 2026-09-08 |
| P68 | Band counts over the same population: `<300` 4, `300-590` 3, `590-603` 64, `603-620` **0**, `620-900` 2, `900-1190` 0, `1190-1230` 5, `>=1230` 101 | measured (Fable review leg, not re-run here) | same query, bucketed. **Re-run by §4 step 0c** for the one band the bound turns on | 2026-09-08 |
| P69 | **A bound anywhere in `[603.0, 792.286)` selects the identical rows that 603.0 selects**, so 660.0 reproduces the adopted classification on the measured population while carrying about 58 s of margin instead of 0.6 s | derived | P67 and P68 | 2026-09-08 |
| P70 | The in-process `run_start` definition in O4-4 agrees with the SQL's on every row of the population | **derived, and this row read `measured` in rev 2** | P99 is the measurement, and it ran against **rev 1's walk**, which is not the body in O4-4: O4-4 adds `_DIRECTIVE_RUN_SCAN_LIMIT` with a `return None` when the scan fills, adds `_as_utc`, and rev 3's item 1 changed its last three lines again. So this row is an INFERENCE from P99 onto a function P99 never executed, and it cannot carry P99's label. **Re-run in two halves: §4 step 8's verify diffs `run_start` between the old and new SQL (0 differences required), and §4 step 13 compares the deployed rule's own class against the SQL's** | 2026-09-09 |
| P99 | Rev 1 leg 3's walk reproduced the SQL's `run_start` on **176 of 176** rows of the population | measured (rev 1 leg 3, not re-run here) | the leg's `agree.sql` reported `rows_ 176, run_start_agree 176`. ⚠️ **This is the measurement and it is the whole of it.** The walk it executed had no scan limit and no `_as_utc`. What it implies about O4-4's body is P70, which is derived | 2026-09-08 |
| P71 | **The plan does not depend on P67, P68, P99 or P70 being true**: each has a step in §4 that re-runs it, and a disagreement is a STOP rather than a silent divergence | derived | P67's re-run is step 0c (STOP S1); P99's and P70's are step 8 (STOP S6) and step 13, and step 8 is the one that reaches O4-4's actual body rather than rev 1's walk | 2026-09-09 |

### 2.7 Tests, gates, and deployment

| # | claim | label | evidence | when |
|---|---|---|---|---|
| P72 | `asyncio_mode = "auto"`, `addopts = ["-p", "no:freezegun", "-m", "not large", "--strict-markers"]`, and the three size markers are registered | mechanism | `pyproject.toml:58`, `:75`, `:79-83` | 2026-09-08 |
| P73 | `tests/conftest.py` provides three fixtures: autouse `_isolate_environ`, `event_bus`, and `bd_session`, which builds every `booksmart_data` table on in-memory SQLite | mechanism | `tests/conftest.py:78-98` for `bd_session` | 2026-09-08 |
| P74 | A collection hook applies the size timeout: 30 s small, 300 s medium, 900 s large, with `tests/integration` medium and `tests/e2e` large by directory | mechanism | `tests/conftest.py`, `DIRECTORY_SIZE`, `TIMEOUT_SECONDS`, `size_of`, `pytest_collection_modifyitems` | 2026-09-08 |
| P75 | **Every existing `_signal_update_broadcast_suppressed` arm passes `broadcast_low=False`**, so no arm in the file exercises the flag against that gate today | mechanism | `tests/test_broadcast_gates.py:29` and `:34`, the only two call sites of that function in the file. ⚠️ **Rev 2 packed three claims into this row against an evidence cell that reached one of them.** The other two are now P101 and P102, and the line count is P103; two of the three were also wrong | 2026-09-09 |
| P101 | **The file holds SIX test functions, of which five are gate arms and the sixth is not a gate test at all.** In order: `test_low_reversal_signal_not_suppressed` `:11`, `test_low_non_reversal_signal_suppressed` `:17`, `test_low_signal_passes_when_flag_on` `:22`, `test_reversed_update_not_suppressed` `:27`, `test_low_target_hit_update_suppressed` `:32`, then `test_panel_block_with_age_appends_age_line` `:37`, which tests `_panel_block_with_age` | measured | `Select-String -Pattern '^def test_'` over the file returned **6** with those line numbers. ⚠️ **This is why §4 step 5a and T4 no longer say "the five existing tests".** Five is the count of gate arms and six is the count of tests, and an instruction not to modify five of six leaves the sixth unnamed | 2026-09-09 |
| P102 | **The two gate functions take DIFFERENT argument shapes, and a new arm written for the wrong one fails.** `_low_tier_broadcast_suppressed` is called with a plain `dict` (`{"confidence": "LOW", ...}`); `_signal_update_broadcast_suppressed` is called with a `SimpleNamespace` carrying `update_type` and `confidence` | mechanism | dict at `tests/test_broadcast_gates.py:12-14`, `:18-19`, `:23-24`; `SimpleNamespace` at `:28` and `:33`. Three `SimpleNamespace(` uses exist in the file and the third is the panel-age test's `:39`, not a gate arm. ⚠️ **Rev 2's P75 and P50 both said the file tests "both gate functions with `SimpleNamespace` events" and that is FALSE of `_low_tier_broadcast_suppressed`, which has never been passed one.** T4's five new arms are all on `_signal_update_broadcast_suppressed`, so they take the `SimpleNamespace` shape | 2026-09-09 |
| P103 | `tests/test_broadcast_gates.py` is **45 lines**, CRLF, ending in a newline | measured | `[System.IO.File]::ReadAllBytes` over the file: 1,665 bytes, **45 LF**, 45 CR, last byte a newline. ⚠️ **Rev 2 said 46.** That is what `text.split("\n")` returns, because the split counts the empty string after the final newline; `(Get-Content).Count` and the LF count both answer 45. The number is only load-bearing as "this file is small enough to extend rather than replace", which holds either way, but an implementer who re-derives it must not read a one-line disagreement as drift | 2026-09-09 |
| P76 | `tests/ai/test_mech_candidate.py` supplies `_orchestrator()`, `_llm_call_recorder`, `_brief`, `_live_position`, `_ctx` and the `_init_bd` fixture wrapping `bd_session`, and drives a full cycle with `asyncio.run(o.generate_signal(..., brief_producer="mech"))` | mechanism | `tests/ai/test_mech_candidate.py:65-80`, `:83-108`, `:111-124`, `:127-139`, `:142-150`, `:156-158`, `:492-499` | 2026-09-08 |
| P77 | `test_a_live_same_side_position_declines_the_next_slot` arranges `o._active_signals["s1"]` privately and asserts `failed_gate == "MECH_POSITION_OPEN"` | mechanism | `tests/ai/test_mech_candidate.py:508-522` | 2026-09-08 |
| P78 | The two AST tests in `tests/test_specialist_live_runtime.py` assert on `generate_signal`'s kwargs and on the `_record_stale_feed_skip` call, and **neither reads the delivery block** | mechanism | `tests/test_specialist_live_runtime.py:355-410` and `:726-802` | 2026-09-08 |
| P79 | **The step 1 prefactor therefore forces no assert edit**: it moves only the block at `main.py:5799-5827`, which no existing test names | derived | P25 and P78 | 2026-09-08 |
| P104 | **The step 1 extraction is NOT a byte-identical move: it adds two `return` statements, a `-> str` annotation and two docstring lines, and deletes an `else:`. What makes it behaviour-preserving is that the guard clause returns on exactly the branch the `else:` skipped, and that the one production call site discards the value** | mechanism | The original at `main.py:5819-5827` is `if _low_tier_broadcast_suppressed(...): logger.info(...)` / `else: await bot.broadcast_signal(signal)` and returns nothing. Step 1a's body ends `return "withheld_low"` / `await bot.broadcast_signal(signal)` / `return "delivered"`. Step 1b's call is a bare `await _persist_and_deliver_live_signal(...)` expression statement with no assignment, and it is the only call in `main.py`; the two sites that bind the value (`outcome = ...` in T1's `_deliver`, `return await ...` in T9) are both test helpers. ⚠️ **Rev 3 wrote "same statements, same order, same log lines, so it is behaviour-preserving by construction" and the construction clause is withdrawn**: a text that is not identical cannot be safe by identity, and the plan's own `pin-the-defect` doctrine requires the prefactor to be SHOWN behaviour-preserving before any test edit reads as evidence. ⛔ **Do not read the difference between step 1a's text and `main.py` as STOP S7.** S7 fires on an anchor resolving to code that does not look like what the step quotes; this reshaping is deliberate and is written down here | 2026-09-09 |
| P80 | `tests/websocket/test_signal_bias_keys.py` is the existing passthrough-key test: `_live_frame` builds a `SignalGenerated` and calls `serialize`, `_history_frame` calls `normalize_signal_full`, and it carries both a presence arm and an omit-when-absent control | mechanism | `tests/websocket/test_signal_bias_keys.py:62-77`, `:88-95`, `:108-116` | 2026-09-08 |
| P81 | `tests/signals/test_emission_wiring.py` asserts tracking through `orch.get_active_signals()` and takes `bd_session` as a direct async-test argument | mechanism | `tests/signals/test_emission_wiring.py:232`, `:247` | 2026-09-08 |
| P82 | `AIConfig.broadcast_low_signals: bool = False` carries its env name in a trailing comment, and `signal_interval_seconds: int = 600` sits two lines below it | mechanism | `config.py:221` and `:223` | 2026-09-08 |
| P83 | `tests/fixtures/golden_config_gc.json` carries `"specialist_timeout_seconds": 110,` then `"value_reject_enabled": false,`, which is where a new alphabetically later `ai` key lands | mechanism | `tests/fixtures/golden_config_gc.json:52-53` | 2026-09-08 |
| P84 | ⚠️ `scripts/hooks/pre-commit` runs **four** gates, not three: `check_encoding.py` over every staged path, then ruff over staged Python, then `comment_budget.py`, then `test_hygiene.py` | mechanism | `scripts/hooks/pre-commit:54`, `:68`, `:78`, `:83` | 2026-09-08 |
| P85 | `Dockerfile:15` is `COPY src/ src/`, so nothing under `src/` reaches production without an image rebuild | mechanism | `Dockerfile:15` | 2026-09-08 |
| P96 | `deploy/docker-compose.caddy.yml` sets `WS_HOST: "0.0.0.0"` on the `booksmart` service and on no other, and the code's default is `127.0.0.1`. So a recreate of `booksmart` **without** `-f deploy/docker-compose.caddy.yml` binds the WebSocket server to loopback inside its own container, where caddy cannot reach it | mechanism | `deploy/docker-compose.caddy.yml:17-19`; `websocket/server.py:348` is `os.getenv("WS_HOST", self.HOST)` and `:227` is `HOST = "127.0.0.1"` | 2026-09-09 |
| P97 | `CADDY_DOMAIN` is **deliberately absent from `.env.prod`** and the overlay declares it in the error-if-unset form, so any compose command carrying the overlay aborts unless the shell exports it first. Its live value is readable from the running caddy container | mechanism | `deploy/docker-compose.caddy.yml:43` is `CADDY_DOMAIN: ${CADDY_DOMAIN:?set CADDY_DOMAIN to your public hostname}`; `scripts/deploy.ps1:125-149` checks it early and names that remedy, and `:16` puts both `-f` files on every compose call the script makes | 2026-09-09 |
| P98 | The three product containers were **created** `2026-09-07T06:29:11Z`, within 12 ms of one another, and last **started** `2026-09-09T10:29:09Z`. The image they run was built 12 s before they were created. Two things follow: one `up -d` recreates all three, and the running stack is a live demonstration that a start is not a create, so an `.env.prod` edit made in those two days is still not in force | measured | `docker inspect booksmart-booksmart{,-es,-nq}-1 --format '{{.Created}}\|{{.State.StartedAt}}\|{{.State.Status}}'` returns the three stamps above and `running`; `docker image ls booksmart-booksmart --format "{{.Tag}}\|{{.CreatedAt}}"` puts `latest` at `2026-09-07 08:28:59 +0200` | 2026-09-09 |
| P86 | **The `first` cohort is 40.3% of the calibration population**, being 71 rows of 176. This is arithmetic over two counts and was not itself measured | derived | both counts come off the step 0b CSV, so the share is re-derivable in one line rather than by citation: `$r = @(Import-Csv "$env:TEMP\lag-before.csv"); $f = @($r \| Where-Object { $_.mins_since_flip -ne '' -and [double]$_.mins_since_flip -le 10.0 }); Write-Output ("first = " + $f.Count + " of " + $r.Count)`. It returned **71 of 176** on 2026-09-08. The `<= 10.0` bound is the script's own and selects the same rows as `seconds < 603` on this population. ⚠️ **This row cited `P30` and `P40` in rev 2 and both resolve inside §2 to unrelated claims** (`on_signal_update`'s early return, and a refutation of the Fable leg's B1); the rows holding those counts are rev 1's, in §2Z, which §2Z's own preamble forbids citing. The query replaces both | 2026-09-09 |
| P87 | **The +/- 10 pp band in step 13 is a chosen alerting threshold, not a measured control limit.** Nothing here says 29% or 51% is statistically unusual; the band exists to make a doubling or a halving visible | derived | P86, plus the absence: no row in §2.6 or anywhere in §2 carries a variance or a confidence interval for the share, so the band could not have been derived from one | 2026-09-08 |

### 2.8 Reasons for NOT doing work

**Each of these carries a decision as hard as any claim that supports work, so each gets a row at
the same evidence bar.** An unbuilt thing leaves a reviewer nothing to read, which is why they are
here rather than in prose.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| R1 | **No migration and no new column.** The marker is three payload keys and the payload is already a JSON column that stores the whole dict | derived | P45, P46 | 2026-09-08 |
| R2 | **No index on `staging_mech_directives`.** The read is one query for one instrument on a path that runs once per 600 s loop, and an index is a migration | derived | P35, R1 | 2026-09-08 |
| R3 | **No in-memory flip state on the producer side.** The producer mints its own timestamp and returns none, so a second stamp would have to be threaded through it, and a restart would lose the state while the SQL's run continues across restarts | derived | P52, P57 | 2026-09-08 |
| R4 | **No date window on the directive read.** A window can only move `run_start` LATER, to the window's own edge, and any window much larger than 660 s leaves the class `repeat` either way, so a window buys nothing and adds a divergence to explain | derived | P57 and O4-2's bound | 2026-09-08 |
| R5 | ⚠️ **R4 supersedes rev 1's P56, which rejected a window for the wrong reason.** Rev 1 said a window would read a false flip at its edge; it would, and the false flip is `window` seconds before the signal, which is `repeat` under any bound near 660 s. The conclusion stands and the reason is replaced | derived | R4 | 2026-09-08 |
| R6 | **No change to `normalize_signal_summary`.** Adding a key there changes the list wire shape for every signal, and no frontend code reads it; the two surfaces that carry the full payload shape are marked instead | derived | P39, P42, P44 | 2026-09-08 |
| R7 | **No new field on `SignalUpdated`.** A field populated at publish time reads the tracked dict before the live loop has stamped it, which is the Codex leg's B2 race; reading the dict at ping time makes the later mutation authoritative and needs no field | derived | P21, P41 | 2026-09-08 |
| R8 | ⚠️ **The residual marking window is NOT closed**, and that is a decision rather than an oversight. Every available closure is worse: classifying inside `generate_signal` puts the rule one refactor from the `return None` shape D517's constraint forbids; inferring "pending" from a missing `reemission_class` misfires on every pre-deploy ACTIVE mech signal, which rehydrates without one; and a lock on the hot feed loop is a concurrency change on the highest-risk surface here | derived | P6, P16, P19, P20, P21 | 2026-09-08 |
| R9 | **The window's failure is one-directional and mild**: a ping is delivered for a signal that will be withheld. It is never the reverse, because the marker is only ever added to the dict and nothing removes it | derived | P9, R8 | 2026-09-08 |
| R10 | **No SEPARATE ordering test between the two lifecycle reasons, because one of the five arms already is one.** `test_the_low_broadcast_flag_does_not_release_a_withheld_signal` passes `broadcast_low=True` together with `reemission_suppressed=True` and requires `True`; the only way that returns `True` is for the `tracked_signal` check to run FIRST, so the arm pins the order as a consequence of pinning the property, and mutant **M9b** is the same statement from the other side. ⚠️ **Rev 2's reason for this row was FALSE and is retracted rather than quietly replaced.** It read "both are early returns inside one function and neither can un-suppress, so there is no order to get wrong". `if broadcast_low: return False` is the SECOND statement of the gate, and `False` is not suppressed, so it **does** un-suppress: put it ahead of the `tracked_signal` check and every withheld signal's target and reversal pings ship the moment `broadcast_low_signals` is on. The conclusion survived only because the arm that pins it had already been written for another reason | derived | O4-7's final function text, in order: `if tracked_signal is not None and tracked_signal.get("reemission_suppressed"): return True` is statement 1 and `if broadcast_low: return False` is statement 2. The arm is §4 step 5a's third | 2026-09-09 |
| R11 | **No change to the `signal_attempts` outcome.** The attempt row is written inside `generate_signal` before the loop can classify, and the cooldown already records `EMITTED` for a signal that is neither saved nor sent, so `EMITTED` never meant "delivered" | derived | P5, P6 | 2026-09-08 |
| R12 | **No backfill.** The SQL classifies every row from the directive table and never from the new payload keys, so pre-deploy rows stay scorable without them | derived | P57, P59 | 2026-09-08 |
| R13 | **No shadow arm.** Both cohorts keep persisting with their outcomes, so the persisted marker **is** the shadow record | derived | P34, P45 | 2026-09-08 |
| R14 | **No change to `FIRST_LOOP_MINUTES` in `reemission_split.py`.** That constant reproduces the published D517 analysis; moving it would silently restate an adopted effect size. The forward check gets its own constant and the plan prints the count of rows the two would classify differently | derived | P63, P64, O4-2 | 2026-09-08 |
| R15 | **No widening of the dedup window instead of this rule.** D517 is ratified and out of scope for this plan | ruled | `tasks/o4-revision-brief.md:19-20`. ⚠️ **This row read `mechanism` in rev 2 and no code decides it**; the label is the one added for this class in §2 | 2026-09-09 |
| R16 | **No frontend change.** Ruling 4 keeps the dashboard showing withheld signals, and how such a row renders is product text that only the operator writes | ruled | ruling 4, in the ruling box at the top of this file. ⚠️ **`mechanism` in rev 2, and the same correction as R15.** The second half of this claim is doubly not-code: what a withheld row should say is prose a human reads, so it comes back to the operator under the rule in AGENTS.md rather than being decided here | 2026-09-09 |

**§2 ends here. P1 to P104 and R1 to R16 above are the premises this plan rests on.**

**The numbering is contiguous and append-only, and rev 3 verified it rather than assuming it.**
Re-measured 2026-09-09 after rev 4 added **P104**, over the section body between `## 2. Premises` and
`## Appendix 2Z`: **104 P-rows, maximum 104, none missing from 1 to 104, no duplicates; 16 R-rows,
maximum 16.** Rev 3's own run of the same check answered 103 across the board, which is the same
result one row earlier. ⚠️ **Read the run
before this one as the reason the check is written down.** It decoded the file as cp1252, so the `§`
in its end-anchor never matched, the line range collapsed, and it reported **zero** P-rows and zero
R-rows with `missing = 1..103`, which is a result that cannot be true of a file holding this table.
Pass `-Encoding utf8` to `Get-Content` here, and treat an empty or all-missing answer as a broken
probe rather than as a broken document.

**What rev 3 added, so a rev 2 citation still resolves.** Sixteen new rows, P88 to P103, appended in
the order the scope items ran. The last five are the splits: **P99** (the rev 1 walk measurement,
split off P70), **P100** (what sits inside the residual marking window), and **P101**, **P102**,
**P103** (the three claims split off P75). Two rows were corrected in place rather than renumbered,
**R10** and **P50**, each carrying its retraction in its own cell, because renumbering a row breaks
every citation to it. **R stays at sixteen**, since §6 cites "all sixteen R-rows".

**What rev 4 added: one row, P104**, carrying the mechanism behind step 1's extraction — the two
`return` statements, the `-> str` annotation, the two docstring lines and the deleted `else:` — so
that O4-13's withdrawn "behaviour-preserving by construction" has evidence under it rather than a
phrase. Rev 4 added no R-row: every one of its seven findings is a defect in a command this plan
already gives, so each was fixed at its own site and recorded in §0.8 rather than becoming a premise.

---

## Appendix `2Z`: superseded rev 1 premises table, preserved

⛔ **This table is REV 1 and is not part of §2.** It is kept because deleting a finding to make room
is how a revision ends up worse than the version it superseded, and because several rows here are
still the only record of a probe that a rev 2 row cites as "leg 2" or "leg 3". **Do not audit it as
§2, do not implement from it, and do not cite it: its `Pnn` numbers collide with §2's and mean
different things.** `P34` here is a directive-timestamp measurement; `P34` in §2 is a claim about
outcome scoring. Where a §2 row needed one of these, it was re-established and re-numbered.

Three rows here are known wrong or superseded, marked inline below:

- **rev 1 P16 is FALSE.** The frontend does consume the live signal frame, under its wire name
  `SIGNAL_CREATED`. Replaced by §2's P42 and P43. See Working notes W2.4 item 1.
- **rev 1 P32's conclusion is superseded.** The measurement stands; the 603 s bound drawn from it
  does not. §2's O4-2 uses 660.0 s.
- **rev 1 P56's reason is superseded** by §2's R4 and R5. The conclusion (no window) stands; the
  reason given for it was wrong.

| # | claim (rev 1 numbering) | label | evidence | when |
|---|---|---|---|---|
| P1 | `generate_signal` writes `self._active_signals[signal["id"]] = signal` at `orchestrator.py:1765`, publishes `SignalGenerated` at `:1768-1776`, records the attempt `OUTCOME_EMITTED`, `suppressed_duplicate=False` at `:1790-1808`, and `return signal` is `:1814` | mechanism | `orchestrator.py:1765,1768-1776,1790-1808,1814` | 2026-09-08 |
| P2 | A caller that receives the returned signal cannot skip the `:1765` insert, because the insert precedes the return in the same function | mechanism | inference from P1: `:1765` executes before `:1814` on every path that returns a signal | 2026-09-08 |
| P3 | The same-direction cooldown at `orchestrator.py:1716-1742` records `OUTCOME_EMITTED` with `suppressed_duplicate=True` and `return None` at `:1742`, BEFORE `:1765` | mechanism | `orchestrator.py:1716-1742` | 2026-09-08 |
| P4 | `signal["timestamp"] = datetime.now(timezone.utc).isoformat()` is set at `orchestrator.py:1705`, before the cooldown check | mechanism | `orchestrator.py:1705` | 2026-09-08 |
| P5 | `signal["ai_provider"] = micro_result.provider` at `orchestrator.py:1694` | mechanism | `orchestrator.py:1694` | 2026-09-08 |
| P6 | The live loop calls `generate_signal` at `main.py:5763-5770`, stamps `specialist_*` keys at `:5798-5802`, saves at `:5804`, and branches on `_low_tier_broadcast_suppressed` at `:5818-5826` with `await bot.broadcast_signal(signal)` in the `else` | mechanism | `main.py:5763-5770,5798-5826` | 2026-09-08 |
| P7 | `_save_signal` is `save_signal` imported at `main.py:5669`; `save_signal` sets `generated_at=datetime.now(timezone.utc)` at save time (`repository.py:61`) and returns only the row id (`:67`) | mechanism | `main.py:5669`; `repository.py:41-67` | 2026-09-08 |
| P8 | `bot.broadcast_signal(` has exactly one call site in `src`, `main.py:5826`; the only other reference is the bound method passed to `fan_out` at `main.py:3461` | measured | `Grep broadcast_signal\(` over `src`: `main.py:5826`, `telegram/bot.py:583` (the def) | 2026-09-08 |
| P9 | The episode emission payload carries neither `ai_provider` nor `entry_price` | measured | `Grep ai_provider\|entry_price` over `signals/episode_emission.py`: zero hits (hits only for `save_signal :23,:296`, `deliver :230`, `signal_type :97`) | 2026-09-08 |
| P10 | The O4 population is `payload->>'ai_provider' = 'mech' AND payload ? 'entry_price'` | mechanism | `scripts/sql/signal_directive_lag.sql:33` | 2026-09-08 |
| P11 | Episode emissions are outside the measured population, so the rule does not apply to them | mechanism | inference from P9 and P10 | 2026-09-08 |
| P12 | The shadow orchestrator is constructed only under `if ai_config.signal_shadow_enabled:` (`main.py:3208`) and `AI_SIGNAL_SHADOW_ENABLED=false` is set in all three product containers | measured | `Grep` `main.py:3208`; `docker inspect` env filtered on `AI_SIGNAL_SHADOW*`: `AI_SIGNAL_SHADOW_ENABLED=false` on `booksmart-booksmart-1`, `-es-1`, `-nq-1` | 2026-09-08 |
| P13 | No profile whitelists a staging signals thread | measured | `Grep signals_staging\|signals:` over `config/profiles`: only `signals: 14/4/10` | 2026-09-08 |
| P14 | `broadcast_signal_staging` returns early when `signals_staging_thread_id` is unset | mechanism (leg 2) | `telegram/bot.py:595-597` | 2026-09-08 |
| P15 | `websocket/server.py:_on_event` serializes the event at publish time (`serialize(event)` `:1066`, `json.dumps` `:1067`) before buffering `:1071` | mechanism | `server.py:1059-1087` | 2026-09-08 |
| P16 | ⛔ **FALSE.** "The frontend consumes no `SignalGenerated` frame; its only signal event is `SIGNAL_UPDATED`" | measured, but of the WRONG STRING | the grep searched the Python name. The wire name is `SIGNAL_CREATED` (`serializers.py:415`), consumed at `frontend/src/features/intel/useSignalFeed.ts:121`. Replaced by §2 P42, P43 | refuted 2026-09-08 |
| P17 | The dashboard's signal pool is served by `list_signals` (`server.py:1473-1474` -> `repository.py:308-336`), which returns every `SignalModel` row for the session prefix and product with no status or payload filter | mechanism | `server.py:1473-1474`; `repository.py:308-336` | 2026-09-08 |
| P18 | `on_signal_update` (`main.py:5040-5048`) withholds the Telegram ping only via `_signal_update_broadcast_suppressed(event, ai_config.broadcast_low_signals)` and otherwise calls `bot.broadcast_signal_update(event)` | mechanism | `main.py:5040-5048` | 2026-09-08 |
| P19 | `_signal_update_broadcast_suppressed` (`main.py:822-832`) exempts `REVERSED` and returns True only for `confidence == LOW` when `broadcast_low` is False | mechanism | `main.py:822-832` | 2026-09-08 |
| P20 | `_persist_signal_event` (`main.py:1597-1609`) writes a `signal_events` row for every `SignalUpdated` unless seeding or no batch writer; it reads nothing about delivery | mechanism | `main.py:1597-1609` | 2026-09-08 |
| P21 | The three `SignalUpdated` publish sites build the event from the tracked dict: REVERSED `orchestrator.py:1221-1229` (from `prior`), STOP_HIT `:3989-3997`, TARGET_HIT `:4018-4027`, each passing `confidence=<dict>.get("confidence")` | mechanism | `orchestrator.py:1221-1229,3989-3997,4018-4027` | 2026-09-08 |
| P22 | `SignalUpdated` (`core/types.py:833-840`) carries `confidence: str \| None = None  # ... for LOW-broadcast gating`, the precedent for a delivery field on the event | mechanism | `core/types.py:833-840` | 2026-09-08 |
| P23 | `serialize_signal_updated` emits exactly `eventType`, `signal_id`, `update_type`, `target_index` (`serializers.py:445-452`), so a new dataclass field is invisible on the wire | mechanism | `serializers.py:445-452` | 2026-09-08 |
| P24 | `_select_active_position` (`orchestrator.py:1137-1156`) filters `_active_signals` on `status == "ACTIVE"`, instrument, `signal_type in (LONG, SHORT)`, `_has_unhit_target`, and reads nothing about delivery | mechanism | `orchestrator.py:1146-1153` | 2026-09-08 |
| P25 | `get_active_signals` (`orchestrator.py:3933-3934`) is a public accessor returning the ACTIVE tracked dicts | mechanism | `orchestrator.py:3933-3934` | 2026-09-08 |
| P26 | `rehydrate_active_signals` writes each persisted ACTIVE payload into `_active_signals` verbatim (`orchestrator.py:4194`), so a payload key survives a restart | mechanism | `orchestrator.py:4186-4196` | 2026-09-08 |
| P27 | `_build_mech_candidate` returns a dict with `failed_gate == "MECH_POSITION_OPEN"` when `_active_signals` holds a live same-side position, and the harness for that is `tests/ai/test_mech_candidate.py:508-522` with `_orchestrator()` at `:65-80` | mechanism | `tests/ai/test_mech_candidate.py:65-80,508-522` | 2026-09-08 |
| P28 | A full mech `generate_signal` call runs in that harness as `o.generate_signal("GCZ6:COMEX", macro_brief_override=(parsed.raw, parsed), ctx_override=_ctx(), brief_producer="mech")` under the `_init_bd` fixture with `_llm_call_recorder` | mechanism | `tests/ai/test_mech_candidate.py:471-502` | 2026-09-08 |
| P29 | The proposed in-process definition of `run_start` reproduces the script's on every row of the population: `run_start_agree` 176 of 176 | measured | scratchpad `agree.sql` via psql: `rows_ 176, run_start_agree 176` | 2026-09-08 |
| P30 | First-loop count under `seconds < 603` is 71 on `payload->>'timestamp'` with the script's `run_start`, 71 with the proposed `run_start`, and 71 on `signals.generated_at`; rows whose class differs between the two timestamps: 0 | measured | same query: `first_script_pts 71, first_proposed_pts 71, first_script_saved 71, straddle_pts_vs_saved 0` | 2026-09-08 |
| P31 | 64 of 176 rows sit within [590, 620] s of their flip | measured | same query: `near_bound 64` | 2026-09-08 |
| P32 | ⚠️ **MEASUREMENT STANDS, the 603 s bound drawn from it is SUPERSEDED by §2 O4-2 (660.0 s).** "The first-loop rows bunch at 598.1 to 600.7 s since flip, one at 602.7 s, none in [603, 620] (63 rows in [590, 620] on the 175-row population)" | measured (leg 2) | leg 2 probe, also recorded under Working notes W1 ("The first-loop distribution sits on the threshold") | measured 2026-09-08, conclusion superseded the same day |
| P33 | `signals.generated_at` minus `payload->>'timestamp'`: 171 of 175 under 1 s; the others 2.45, 2.45, 4.85, 25.45 s | measured (leg 2) | leg 2 probe `gaps_over_1s` under Working notes | 2026-09-08 |
| P34 | The directive row's `generated_at` runs 0.003 to 17.67 s EARLIER than the snapshot's `generated_at` on all 175 (min/med/max -17.67 / -0.012 / -0.003), and the snapshot's `generated_at` equals no directive row's | measured (leg 2) | leg 2 probes `directive_minus_sbga_seconds`, `sbga_matches_a_directive_row 0` | 2026-09-08 |
| P35 | The in-process snapshot therefore cannot supply `run_start`; the directive rows must be read | mechanism | inference from P34 and the script's definition (`signal_directive_lag.sql:26`, `run_start = MIN(generated_at)` of directive rows) | 2026-09-08 |
| P36 | `staging_mech_directives` rows since 2026-08-14: `GCZ6:COMEX` 417, `ESU6:CME` 414, `NQU6:CME` 416; earliest row in the table 2026-07-19 | measured | same `agree.sql`: `directive_instruments`, `earliest_directive` | 2026-09-08 |
| P37 | Of consecutive same-instrument directive pairs since 08-14, 61 are within 10 minutes, all same-bias; no two rows share instrument and timestamp; the only index is the primary key; `created_at == generated_at` on every row since 08-14 | measured (leg 2) | leg 2 probes `directive_pairs_within_10min_same_instr 61`, `directive_dup_instr_ts 0`, index list, `directive_created_minus_generated_max_s 0.0` | 2026-09-08 |
| P38 | The proposed read costs about 10 ms of execution plus 9 ms of planning as three sequential scans | measured | `EXPLAIN ANALYZE` of scratchpad `explain.sql`: three `Seq Scan on staging_mech_directives`, `Execution Time: 9.627 ms`, `Planning Time: 9.284 ms` | 2026-09-08 |
| P39 | The signal loop interval defaults to 600 s and no container overrides it | measured | `config.py:223` `signal_interval_seconds: int = 600`; `docker inspect` env filtered on `AI_SIGNAL_INTERVAL*`: no hit on any of the three containers | 2026-09-08 |
| P40 | The script's bound is `ROUND(seconds/60, 1) <= 10.0` (`signal_directive_lag.sql:40-41`, `reemission_split.py:462,479`), and on the population it selects the same rows as `seconds < 603` | measured | leg 2: `ROUND(...) <= 10.0` 70 and `seconds < 603` 70 on 175; this leg: 71 under `< 603` on 176 | 2026-09-08 |
| P41 | `save_staging_mech_directive` (`repository.py:924-979`) mints `now` at `:963` in Python before the INSERT and stores it as `created_at`; it takes no timestamp parameter | mechanism | `repository.py:924-979` | 2026-09-08 |
| P42 | `signal_attempts` rows persist `context_payload` (the gzipped input context), `suppressed_duplicate` and `decision_json`, not the signal payload | mechanism | `signals/attempts.py:143-218` (Grep with line content) | 2026-09-08 |
| P43 | `OUTCOME_EMITTED` is recorded by the cooldown site for a signal that is neither saved nor sent (P3), so `EMITTED` already means "the orchestrator produced a directional signal"; its consumers in `src` are the two orchestrator sites and `telegram/formatters.py:1599` | measured (leg 2) | leg 2 Grep recorded under Working notes | 2026-09-08 |
| P44 | `scripts/score_week_signals.py` reads `booksmart_data.signals` and `booksmart_data.signal_events` and not `signal_attempts` | mechanism (leg 2) | `score_week_signals.py:75,84` | 2026-09-08 |
| P45 | `AIConfig` flags are env-backed fields with no template key: `broadcast_low_signals: bool = False  # env: AI_BROADCAST_LOW_SIGNALS` at `config.py:221`; none of `broadcast_low_signals`, `signal_veto_enabled`, `signal_interval_seconds` appears under `config/templates` | measured | `config.py:216-231`; `Grep` over `config/templates`: zero hits | 2026-09-08 |
| P46 | `tests/test_config_golden_snapshot.py` renders `AIConfig()` into the snapshot (`:173`) and asserts the render byte-identical to `tests/fixtures/golden_config_gc.json` (`:238-249`); `docs/golden-config-provenance.md` carries "A new field" entries at `:53` and `:108` as the precedent for a field addition | mechanism | `test_config_golden_snapshot.py:173,238-249`; `docs/golden-config-provenance.md:53,108` (Grep content) | 2026-09-08 |
| P47 | `Dockerfile:15` is `COPY src/ src/`, so a change under `src/` reaches production only through an image rebuild | mechanism | `Dockerfile:11-27` (Grep `^COPY`) | 2026-09-08 |
| P48 | `bd_session` (`tests/conftest.py:79-98`) creates every `booksmart_data` table on in-memory SQLite, and `StagingMechDirectiveModel.__tablename__ = "staging_mech_directives"` is in that schema | mechanism | `tests/conftest.py:79-98`; `core/booksmart_data_models.py:286-300` | 2026-09-08 |
| P49 | `tests/` has no test naming `reemission_split` or `signal_directive_lag` | measured | `Grep` over `tests`: zero hits | 2026-09-08 |
| P50 | `tests/test_broadcast_gates.py` tests `_low_tier_broadcast_suppressed` and `_signal_update_broadcast_suppressed` directly, importing both from `booksmart.main` and calling them with no orchestrator and no bot | mechanism | `tests/test_broadcast_gates.py:4-8` for the import, `:14`, `:19`, `:24` and `:29`, `:34` for the calls. ⚠️ **This row ended "with `SimpleNamespace` events" in rev 2 and that half is retracted, not quietly dropped: it is false of `_low_tier_broadcast_suppressed`, which takes a dict.** The shapes are P102, and the part that survives is the part T4 actually rests on, which is that both are callable directly | 2026-09-09 |
| P51 | `tests/test_specialist_live_runtime.py` pins the live loop's wiring by AST (`_live_loop_ast` `:726-741`, `_generate_signal_calls_in_main` `:360-369`) because "the live loop stands up a DB, NATS and a bot" (`:387`, `:750`) | mechanism | `tests/test_specialist_live_runtime.py:360-410,726-771` | 2026-09-08 |
| P52 | `tasks/placement-path-parse-plan.md` edits the `_init_placement_path` body at `orchestrator.py:4078-4081` plus two docstrings and does not touch `:1761-1765` | mechanism (leg 2) | leg 2 read of that plan, recorded under Working notes; the dispatcher instructed this leg to state the conclusion rather than re-check | 2026-09-08 |
| P53 | `tests/signals/test_emission_wiring.py:247` asserts through `orch.get_active_signals()`, the precedent for asserting tracking through the public accessor | mechanism | `tests/signals/test_emission_wiring.py:247` (Grep content) | 2026-09-08 |
| P54 | Reason for NOT adding an index or migration: a 10 ms sequential scan (P38) on a path that runs at most once per 600 s loop (P39) and produced 176 rows in seven weeks (P29) is not a cost that an index would change materially | mechanism | inference from P38, P39, P29 | 2026-09-08 |
| P55 | Reason for NOT carrying flip state in memory: the snapshot's timestamp is not the row's (P34), the state is lost on restart while the SQL's run continues across restarts (its definition reads only the table, `signal_directive_lag.sql:11-29`), and the producer writes no timestamp the consumer could read (P41) | mechanism | inference from P34, P41, `signal_directive_lag.sql:11-29` | 2026-09-08 |
| P56 | ⚠️ **CONCLUSION STANDS, REASON SUPERSEDED by §2 R4 and R5.** "Reason for NOT bounding the read's window: same-bias rows more than any bound apart (weekends: the CME break leaves no rows) would make the window's first row a false flip, whereas the script sees the earlier row; the script's own window is `>= '2026-08-01'`, before every current run" | mechanism | the false flip is real but lands `window` seconds before the signal, which is `repeat` under any bound near 660 s, so it costs nothing. R4 gives the correct reason: a window can only move `run_start` later, to its own edge | superseded 2026-09-08 |
| P57 | ⚠️ **CONCLUSION STANDS, FIRST REASON REFUTED. Re-derived as §2 R16, which is adjudication item 1's second clause.** "Reason for NOT changing the dashboard: the frontend does not consume the live event (P16), the pool shows every persisted row already (P17), and how a 'recorded, not sent' row should render is product text" | mechanism | **its first leg rests on rev 1's P16, which is false**: the frontend does consume the live frame, as `SIGNAL_CREATED`. The third leg survives untouched and is the whole of R16, and ruling 4 settles the question the other way round anyway, by keeping the dashboard showing withheld signals on purpose | superseded 2026-09-08 |
| P58 | Reason for NOT backfilling: the SQL classifies every row from the directive table (P10, `signal_directive_lag.sql:43-50`) and never from the new payload keys, so pre-deploy rows stay scorable without them | mechanism | `signal_directive_lag.sql:30-50` | 2026-09-08 |
| P59 | Reason for NOT running a shadow arm: both cohorts keep persisting with their outcomes (P20, P58), so the persisted marker is the shadow record; a second orchestrator would add a path P12 shows is dark by flag | mechanism | inference from P20, P58, P12 | 2026-09-08 |
| P60 | Reason for NOT adding a `signal_attempts` outcome: the attempt row is written inside `generate_signal` before the loop classifies (P1, P6), it does not carry the payload (P42), and the re-check reads `signals`/`signal_events` (P44) | mechanism | inference from P1, P6, P42, P44 | 2026-09-08 |

## 3. Decisions

Local identifiers `O4-n`. Premise references in this section are **§2 numbers**, and the range is
whatever §2's own closing line says rather than a number repeated here; rev 1's numbering,
quarantined in the 2Z appendix, does not map onto them. ⚠️ **Rev 5 removed a hard range from this
sentence.** Rev 4 wrote "P1 to P103" here while §2 closed at P104 and this section quotes P104 at
O4-13, so the section's stated range excluded a premise the section quotes. **Step 1a quotes it too,
and step 1a is in §4**; rev 5 wrote "twice, at O4-13 and at step 1a" as though both citations were in
this section, which is one more reason not to state a range here at all. The
count is measured in exactly one place, which is §2's closing line, and it has moved correctly twice. The `Dnnn` number for the implementation is
allocated in `docs/work-inventory.md` at the close step and nowhere else.

**Every decision below is the planner's, and that includes the four in the rulings box.** Under D298
a recommendation the operator ratifies stays the recommender's. Nothing here is written up as the
operator's choice, and nothing here waits on a checkpoint: there are no open checkpoints left.

### O4-1. The rule is a second predicate in the live loop's delivery leg, after `generate_signal` has returned

**Decision.** The rule runs in `main.py`, in the block at `:5799-5827`, which §4 step 1 extracts
into a module-level `async def _persist_and_deliver_live_signal(...)`. It runs on the signal
`generate_signal` has already returned. **`generate_signal` is not edited for this rule at all.**

Locate the block:

```bash
grep -n '"specialist_live"\] = True' src/booksmart/main.py
```

**Why the delivery leg cannot skip the dict write.** The `_active_signals` insert is at
`orchestrator.py:1765` and `return signal` is at `:1814` (P1, P2), so any signal the loop is holding
has already been tracked, published and recorded as an attempt (P3, P4, P5). The loop can only
decide what to do with it, and the delivery leg is the only thing left to withhold (P27).

⚠️ **The existing same-direction cooldown at `orchestrator.py:1716-1742` is the wrong shape and must
not be copied** (P6). It runs *before* `:1765` and returns `None`, so a signal it suppresses is never
tracked, never persisted, and never published. That is correct for a duplicate that should not exist,
and it is exactly the failure D517's constraint names for this rule: a signal suppressed that way
disappears from `_select_active_position` (P11), so the `MECH_POSITION_OPEN` gate (P12) stops firing
for the cluster behind it and candidates with no geometry become reachable. **Anyone who reaches for
the cooldown as the template produces mutant M1.**

**Two guards catch a copy of it.**

- **T1** drives the seam a trader would observe: a real mech `generate_signal` under the harness at
  P76, then the delivery function, then `_build_mech_candidate` for the next slot, asserting
  `failed_gate == "MECH_POSITION_OPEN"` (P12, P77). A suppression implemented before `:1765` fails
  that assert.
- **T5** is a source-level tripwire on `AIOrchestrator.generate_signal`'s **own source**, asserting
  it names neither `reemission` nor `directive_run_start`.

⚠️ **T5 is narrowed from rev 1 and this closes adjudication item 2.** Rev 1's T5 asserted the string
was absent from the whole of `orchestrator.py`, while rev 1's own step 3 added `reemission_suppressed`
reads to three sites in that same file, so an implementer following rev 1 literally could not satisfy
its own gate and had no way to tell whether the plan or its own work was wrong. Rev 2 removes both
halves of the contradiction: those three sites are no longer edited (O4-7), and the tripwire reads
one function's source instead of one file's.

**Rejected: a predicate inside `generate_signal` between `:1765` and `:1768` that returns the signal
with a flag.** It would work today, and it puts the rule one refactor away from the `return None`
shape sitting fifty lines above it, in the producer rather than the delivery leg.

**Rejected: a new `SignalGenerated` field consumed by a Telegram subscriber.** The loop already
awaits `bot.broadcast_signal` directly and that call has exactly one site (P27), so routing through
the bus adds a second delivery topology for one predicate.

### O4-2. The first-loop bound is 660.0 seconds

**Decision, and it is mine.** `first` when `(signal_ts - run_start).total_seconds() <
FIRST_LOOP_SECONDS` with `FIRST_LOOP_SECONDS = 660.0`; `repeat` otherwise; `unknown` when
`run_start` is `None`. This closes adjudication item 4, which rev 1 left open.

**Why not 603.0, which is the exact translation of the published analysis.** The script's predicate
is `ROUND(seconds/60, 1) <= 10.0`, whose strict bound is 603.0 s (P63, P64). On the measured
population the largest `first` row sits at 602.403 s, so 603.0 carries **0.6 s of margin** (P67).
That is inside ordinary scheduler and DB-write jitter, which means a bound of 603.0 can silently
stop selecting rows the rule is supposed to select, and the failure would look like the cohort
disappearing rather than like a bug.

**Why 660.0 specifically.** The next `repeat` row is at 792.286 s, so `[602.403, 792.286)` is empty
(P67) and the band `[603, 620)` holds zero rows (P68). Any bound inside that gap selects the
**identical** rows 603.0 selects (P69), so 660.0 reproduces D517's adopted classification exactly
while carrying about 58 s of margin instead of 0.6 s. 660 s is also one whole minute past the 600 s
loop cadence (P35), which is the quantity the margin has to absorb.

**The cost, stated rather than waved past.** A genuine *second*-loop emission whose directive flip
landed 50 to 60 s after a slot boundary would classify `first` under 660.0 and `repeat` under 603.0.
The measured population contains no such row (P68), and the empty band runs to 792.286 s, so the
shape is not merely absent, it is absent by a wide margin. **The mitigation is a count, not an
argument**, and it runs twice: **§4 step 0c counts the band against the live table before any code
is written**, which is a hard STOP if it is non-zero (S1), and **§4 step 13's weekly block prints it
again** over post-deploy rows. A non-zero count goes back to the operator with the number.

**What does NOT change: `FIRST_LOOP_MINUTES = 10.0` in `scripts/reemission_split.py`** (R14). That
constant reproduces the published D517 split and must keep reproducing it. The forward check gets a
separate `FIRST_LOOP_SECONDS = 660.0` in the same script, and §4 step 13 prints the count of rows
the two would classify differently. Moving the published constant would silently restate an adopted
effect size, which is the one thing the brief forbids.

**Rejected: the 60-minute same-side `is_repeat` window** from the cooldown at
`orchestrator.py:1716-1742`. That predicate is true for a same-direction emission within an hour of
the last one on a directive that has *not* flipped, which is the repeat cohort, the better half.
Using it inverts the rule.

**Rejected: identity with the directive that fired the snapshot** ("suppress while the flip's own
directive row is still the latest"). Directive rows are sparser than the loop, so a run usually holds
one row across many loops; that predicate would suppress every loop until a new row landed, which is
a different rule and an unmeasured one.

**Rejected: reading the flip from `bias_status` or the bias tracker.** The flip this rule is
calibrated on is a property of the persisted directive table (P57). Anything derived from another
source is a different definition wearing the same name.

### O4-3. Both sides read the signal's own `timestamp`, and the SQL coalesces so no row is lost

**Which stamp the rule reads.** `signal["timestamp"]`, minted at `orchestrator.py:1705` before the
cooldown (P7). It is the only stamp the loop holds: `signals.generated_at` does not exist until
`save_signal` mints it at save time (P48), and the classification must precede the save so the
marker lands in the persisted payload (P49, O4-5).

**The SQL moves to the same field.** In `scripts/sql/signal_directive_lag.sql`, both the LATERAL
attach at `:46` and the lag expression at `:40-41` change from `s.generated_at` to:

```sql
COALESCE((s.payload->>'timestamp')::timestamptz, s.generated_at)
```

**Why `COALESCE` rather than the bare cast.** A payload with no `timestamp` key casts to NULL,
which would drop the row from the lag entirely. The coalesce reads the same field as the rule where
it exists and falls back to today's behaviour where it does not, so the change cannot lose a
historical row. **It must land together with the LEFT-join change in O4-10**, so that any row that
still fails to attach is reported as unclassified rather than silently dropped (P60, P66).

**Why the change is worth making at all, now that the bound is 660.0.** Under 603.0 the two sides
could straddle the bound on a slow save. Under 660.0 that margin is about 58 s (P69) and a save gap
is not that. **The reason the change stays is different and simpler: O4-10's agreement check
compares the rule's verdict with the SQL's, and an agreement check that reads two different
timestamps is not measuring agreement.** Rev 1 justified this change with a straddler-frequency
estimate; that estimate is dropped rather than restated, because this planner did not run it.

**The residual: named and accepted.** Both sides now read the same signal stamp and the same
directive rows with the same `<=` attach. What remains is a write race: a directive row whose
`generated_at` is earlier than the signal stamp but whose INSERT has not committed when the rule
reads it, since `save_staging_mech_directive` mints `now` in Python before the flush (P52). The
window is INSERT latency. **Verdict: accepted, not a blocker**, and O4-10's agreement count is what
would surface it if the estimate is wrong.

### O4-4. `run_start` comes from one bounded query plus a Python walk, failing open to `unknown`

**Decision.** A new `directive_run_start` in `src/booksmart/signals/repository.py`, placed
immediately after `get_latest_signal`, which is the read idiom it mirrors (P50). **Every name it
needs is already imported in that file** (P50's imports plus `StagingMechDirectiveModel`), so the
import block is not edited.

```python
_DIRECTIVE_RUN_SCAN_LIMIT = 500


def _as_utc(dt: datetime) -> datetime:
    """SQLite reads ``DateTime(timezone=True)`` back naive; Postgres does not."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


async def directive_run_start(instrument: str, at: datetime) -> datetime | None:
    """Return the first directive of the bias run that ``at`` falls inside.

    Mirrors ``scripts/sql/signal_directive_lag.sql``: a run is a maximal span of
    consecutive directives for one instrument whose ``bias`` does not change, and
    its start is the earliest ``generated_at`` in that span.

    Args:
        instrument: exact instrument string; NULL-instrument rows never match.
        at: tz-aware UTC instant to classify.

    Returns:
        The run start, or None when there is no directive at or before ``at``,
        when the store is not ready, or when the scan filled to
        ``_DIRECTIVE_RUN_SCAN_LIMIT`` rows without seeing a bias change. All
        three mean "cannot classify" and read as ``unknown``.

        A scan that reaches the instrument's OLDEST directive without seeing a
        change is not that case. The run began at that oldest directive, so its
        ``generated_at`` is returned. One scanned row is the smallest instance
        of it, and a lone directive therefore starts its own run.
    """
    if not bd_ready():
        bd_degraded("directive_run_start")
        return None
    async with get_bd_session() as db:
        rows = (
            await db.execute(
                select(
                    StagingMechDirectiveModel.generated_at,
                    StagingMechDirectiveModel.bias,
                )
                .where(
                    StagingMechDirectiveModel.instrument == instrument,
                    StagingMechDirectiveModel.generated_at <= at,
                )
                .order_by(StagingMechDirectiveModel.generated_at.desc())
                .limit(_DIRECTIVE_RUN_SCAN_LIMIT)
            )
        ).all()
    if not rows:
        return None
    current_bias = rows[0].bias
    run_start = rows[0].generated_at
    for row in rows[1:]:
        if row.bias != current_bias:
            return _as_utc(run_start)
        run_start = row.generated_at
    if len(rows) == _DIRECTIVE_RUN_SCAN_LIMIT:
        return None
    return _as_utc(run_start)
```

⚠️ **The last three lines are the whole of rev 3's item 1, and rev 2 had `return None` alone there.
Do not "simplify" them back.** Falling out of the loop has two causes and they need opposite answers.
Either the walk reached this instrument's oldest directive without seeing the bias change, in which
case the run began at that oldest directive and `run_start` already holds it; or the scan filled to
the limit and a change may sit one row beyond it, in which case the honest answer is `unknown`.
`len(rows) == _DIRECTIVE_RUN_SCAN_LIMIT` is the only thing that separates them, because a truncated
scan and a complete one are otherwise identical from inside the function.

Rev 2 returned `None` in both, which made **every** directive history with no flip in it
unclassifiable, one scanned row included. Two of step 3b's own arms are written against the correct
behaviour and could never have gone green: arm 1 (`test_a_lone_directive_starts_its_own_run`) and
arm 5 (`test_another_instruments_directives_are_invisible`, whose visible history is one row by
construction). The `Returns:` contract above sided with the arms against the body.

**Why a walk rather than `IS DISTINCT FROM` in SQL.** Python's `!=` on two values that may be `None`
reproduces `IS DISTINCT FROM` **exactly**: `None != "LONG"` is `True` and `None != None` is `False`,
which is the SQL operator's whole definition. `sqlalchemy.ColumnOperators.is_distinct_from` exists
and would also work, but it appears nowhere in this repo, and prescribing an unfamiliar operator to
this implementer buys nothing over an idiom it cannot get wrong.

**Why the scan limit is safe in the only direction that matters.** Filling the limit without seeing a
bias change returns `None`, which classifies `unknown`, which **delivers**. It can never manufacture
a false `first`. The cost of the limit is that a run longer than 500 directive rows for one
instrument reads as `unknown` instead of `repeat`, and both are delivered, so the trader-visible
behaviour is identical. A scan that returns fewer than 500 rows did not fill the limit and is not
this case, which is what the `len(rows)` test above distinguishes. The limit also satisfies the file's own standing rule that a query over a
growing staging table is bounded (`repository.py:36-38`).

**Instrument matching is exact equality**, matching the SQL's `m.instrument = s.instrument` (P58).
Rows with a NULL `instrument` (P54 allows them) match nothing and are correctly invisible.

**UTC normalisation is not optional and this is the trap that would otherwise burn a day.** SQLite,
which is what `bd_session` runs on (P73), reads a `DateTime(timezone=True)` column back **naive**,
while Postgres returns it aware (P54). Subtracting a naive datetime from an aware one raises
`TypeError`, so the test would fail in a way that looks nothing like the production path. `_as_utc`
mirrors `_ensure_utc` at `src/booksmart/ai/specialists/history.py:102-108`, whose docstring records
the same reason; `src/booksmart/websocket/history_api.py:129-131` states the mechanism in a comment.
Find both with:

```bash
grep -rn "sqlite.*naive\|reads back naive\|round-trips" src/booksmart/ai/specialists/history.py src/booksmart/websocket/history_api.py
```

**Failure mode: fail open.** `bd_ready()` false, no rows, an exhausted scan, or any exception from
the read gives class `unknown`, and an `unknown` signal is delivered. A DB outage at emission time is
a state the rule was never measured in, and withholding everything under it would be the larger
deviation. O4-10 counts `unknown` rows so a silent slide into permanent `unknown` is visible.

**Rejected: producer-side in-memory flip state** (R3). A restart loses it while the SQL's run
continues across restarts, and `save_staging_mech_directive` mints its own time and returns no
timestamp (P52), so a second stamp would have to be threaded through it.

**Rejected: a date window on the read** (R4, R5). A window can only move the computed run start
*later*, to the window's own edge, and any window much larger than 660 s leaves the class `repeat`
either way. Rev 1 rejected a window for the wrong reason and R5 supersedes that reasoning.

**Rejected: an index on `(instrument, generated_at)`** (R2). It is a migration, for a query that
runs once per 600 s loop (P35).

### O4-5. Three payload keys, written in one place, mech signals only

**Decision.** A new module-level helper in `main.py`, called from the delivery function **before**
`save_signal`. It writes all three keys together, or none:

```python
async def _mark_reemission(signal: dict, suppress_first_loop: bool) -> None:
    """Stamp the D517 re-emission cohort onto a mech signal, in place."""
    if signal.get("ai_provider") != "mech":
        return
    try:
        signal_ts = datetime.fromisoformat(signal["timestamp"]).astimezone(timezone.utc)
        run_start = await directive_run_start(signal.get("instrument") or "", signal_ts)
        cls, seconds = classify_reemission(signal_ts, run_start)
    except Exception:
        logger.exception("reemission classify failed id=%s", signal.get("id"))
        cls, seconds = "unknown", None
    signal["reemission_class"] = cls
    signal["reemission_seconds_since_flip"] = seconds
    signal["reemission_suppressed"] = _first_loop_broadcast_suppressed(
        signal, suppress_first_loop
    )
```

- `reemission_class`: one of `"first"`, `"repeat"`, `"unknown"`.
- `reemission_seconds_since_flip`: `float`, or `None` when the class is `unknown`.
- `reemission_suppressed`: `bool`, always present on a mech signal.

**All three are always present on a mech signal and always absent otherwise.** Rev 1 made
`reemission_suppressed` present only when true, mirroring `reversal_against_position`. Rev 2 makes it
unconditional because three consumers read it and a tri-state (`true` / `false` / absent) is a third
case each of them would have to handle: `(payload->>'reemission_suppressed')::boolean` in the weekly
SQL, `.get("reemission_suppressed")` on the tracked dict in O4-7, and the wire key in O4-6. One write
site, one shape.

**Why the keys need no schema change.** `save_signal` stores the whole dict in the JSON `payload`
column (P45), so the marker is queryable as `payload->>'reemission_class'` with no migration (P46,
R1). It survives a restart because `rehydrate_active_signals` writes payloads back verbatim (P15).

⚠️ **A signal that predates this deploy is rehydrated with none of these keys** (P16), so every
consumer must treat "absent" as "not classified" and never as "not suppressed by decision". Both
consumers do: the SQL classifies from the directive table regardless (R12), and `.get(...)` on the
tracked dict returns `None`, which is falsy.

**Rejected: a column on `signals`** (R1).

### O4-6. A withheld signal is persisted, keeps `OUTCOME_EMITTED`, stays on the bus, and is marked on the wire

Four separate calls.

- **Persisted: yes, unconditionally, and the save is inside the same `try/except` it is in today.**
  The marker lives in the payload (O4-5), the weekly re-check scores the row, and rehydration needs
  it (P15). Not persisting would make the withheld cohort unscorable, which is the same failure as
  skipping the `_active_signals` insert one layer down.
- **`signal_attempts`: unchanged** (R11). The attempt row is written inside `generate_signal` before
  the loop can classify (P5), and `OUTCOME_EMITTED` never meant "delivered": the cooldown already
  records it for a signal that is neither saved nor sent (P6). **Rejected:** a new
  `OUTCOME_RECORDED_NOT_SENT` constant, which is a new contract for existing readers with no reader
  that needs it; and `suppressed_duplicate=True`, which would fold this cohort into the cooldown's,
  the one cohort it must stay distinct from.
- **Event bus: unchanged.** `SignalGenerated` is published at `orchestrator.py:1768-1776`, before the
  loop has classified anything (P4), so the live frame cannot carry the marker and is not asked to.
- **The wire gains the marker on the two full-payload surfaces.** `_PASSTHROUGH_KEYS` in
  `websocket/serializers.py:386-396` gains `"reemission_class"`, `"reemission_seconds_since_flip"`
  and `"reemission_suppressed"`. That marks `normalize_signal_full` (P38), which is the detail reply
  and the shape the signal card reads (P44). It does **not** mark the live `SIGNAL_CREATED` frame in
  practice, and that takes **two** premises rather than one: the publish happens right after the
  insert, before the loop can classify (P4), and the server serializes the event to a string at
  publish time rather than at send time (P92), so a later mutation of the dict cannot reach a frame
  that is already built. Either premise alone leaves the door open, which is why success criterion 5
  spells the pair out. It does not mark `normalize_signal_summary` either, which does not read the
  tuple at all (P39, R6).

  ⚠️ **P39 refutes what both the Fable leg's B1 and the adjudication's A1 assert**, which is that
  both normalizers read the tuple. The Codex leg was right and narrower. Adjudication item 3 is
  closed by this change plus that correction, not by the change alone.
- **`signal_events`: unchanged.** `_persist_signal_event` is its own subscriber (P32, P33), so a
  withheld signal's stop and target hits are scored exactly like a delivered one's. This is the
  outcome half of O4-8b.

### O4-6b. Scope: "not delivered on Telegram", and the dashboard is a deliberate exemption

**Decision, and it is mine.** O4 withholds Telegram delivery and nothing else. **The dashboard keeps
showing withheld signals**, marked where the payload reaches it, and no frontend file is edited
(R16).

**Why this is a reasoned exemption and not an oversight.** The dashboard's reader is the operator and
the developer, not the trader on the phone. D517 deletes a negative-edge cohort from what the trader
acts on; it says nothing about what the desk can see. Hiding the cohort from the dashboard would also
delete the only place a human can eyeball what the rule withheld, which is the opposite of what the
weekly re-check needs.

⚠️ **Rev 1 recorded the live frame as "closed" on the premise that the frontend consumes no
`SignalGenerated` frame. That premise is false** (P42, P43): `useSignalFeed.ts:121` subscribes to
`SIGNAL_CREATED`. The frame is not closed; it is out of scope, for the reason above, and it carries
no marker for a mechanical reason as well (P4). **How a withheld row should render is product text
and belongs to the operator**, so it is not designed here.

The same reasoning settles the monitoring topic: it reaches developers, not the trader, so a note
there would not violate the rule. O4-8 declines it anyway, on its own grounds.

### O4-7. The two Telegram gates, and the lifecycle one reads the tracked dict rather than the event

**The initial-broadcast gate.** A new module-level predicate in `main.py`, written directly below
`_low_tier_broadcast_suppressed`, whose shape it mirrors exactly (flag escape first, then the
predicate):

```python
def _first_loop_broadcast_suppressed(signal: dict, suppress_first_loop: bool) -> bool:
    """True when a first-loop mech re-emission's broadcast should be withheld (D517)."""
    if not suppress_first_loop:
        return False
    return signal.get("reemission_class") == "first"
```

Find the sibling with:

```bash
grep -n "def _low_tier_broadcast_suppressed" src/booksmart/main.py
```

**The lifecycle gate, and this is ruling 3.** A trader who never received the signal must not
receive "target 1 hit" for it. The rule is the LOW tier's, one case over, and the template is
`_signal_update_broadcast_suppressed` with its reasoning in the comment above `on_signal_update`.

```python
def _signal_update_broadcast_suppressed(
    event, broadcast_low: bool, *, tracked_signal: dict | None = None
) -> bool:
    """True when a SignalUpdated Telegram ping should be withheld.

    The first-loop gate reads the TRACKED dict at ping time rather than the event,
    because a lifecycle ping can fire before the live loop has stamped the marker
    (D517). REVERSED is exempt from the LOW gate and NOT from the first-loop one:
    a reversal notice for a signal nobody received is as confusing as its target
    ping.
    """
    if tracked_signal is not None and tracked_signal.get("reemission_suppressed"):
        return True
    if broadcast_low:
        return False
    if str(getattr(event, "update_type", "") or "").upper() == "REVERSED":
        return False
    return str(getattr(event, "confidence", "") or "").upper() == "LOW"
```

The new parameter is keyword-only with a default, so **all six existing tests in
`tests/test_broadcast_gates.py` keep passing untouched** (P101: five gate arms plus
`test_panel_block_with_age_appends_age_line`, which touches neither gate).

**The accessor it reads through.** A new two-line method on `AIOrchestrator`, written directly after
`get_active_signals` (`orchestrator.py:3933-3934`), which is the accessor it mirrors:

```python
    def get_tracked_signal(self, signal_id: str) -> dict | None:
        """Return a tracked signal dict by id, whatever its status."""
        return self._active_signals.get(signal_id)
```

This is the same lookup the class already performs privately at `orchestrator.py:3437` (P14), given
a public name so `main.py` does not reach into `_active_signals`.

**The call site.** `on_signal_update` at `main.py:5041-5049` (P30) gains one keyword argument.
`orchestrator` is a local of `main()` already bound at `:3161` and in scope here (P22, P23), and
`SignalUpdated.signal_id` is a required field (`core/types.py:834`):

```python
        if _signal_update_broadcast_suppressed(
            event,
            ai_config.broadcast_low_signals,
            tracked_signal=orchestrator.get_tracked_signal(event.signal_id),
        ):
            return
```

⚠️ **Rejected, and this closes the Codex leg's blocker B2: a `delivery_suppressed` field on
`SignalUpdated` populated at the three publish sites.** That is what rev 1 specified, and it is a
real race rather than a stylistic difference. `check_signal_levels` iterates `_active_signals` from
the tick handler (P18, P19, P20) while the marker is only written by the live loop after
`generate_signal` returns (P3, O4-5), so a TARGET_HIT published in that gap would carry
`delivery_suppressed=False` **permanently**, on an event object that is never revisited. Reading the
dict at ping time makes the later mutation authoritative. It also deletes three `orchestrator.py`
edits, the `core/types.py` change, and one mutant.

⚠️ **The residual window is named and NOT closed** (R8, R9). Between the insert at
`orchestrator.py:1765` and `_mark_reemission` running in the delivery leg, a lifecycle ping for that
signal reads a dict with no marker and is delivered. Every available closure is worse: classifying
inside `generate_signal` is what O4-1 rejects and T5 forbids; inferring "pending" from a missing
`reemission_class` misfires on every pre-deploy ACTIVE signal, which rehydrates without one (P16);
and a lock on the hot feed loop is a concurrency change on the highest-risk surface in this plan.
**The failure is one-directional and mild:** a ping is delivered for a signal that will be withheld,
never the reverse, because nothing removes the marker once written (P9).

### O4-8. The trader is told nothing, and this is ruling 1

**Decision, and it is mine.** Option (a): nothing is sent. The rule deletes a negative-edge cohort;
a "we withheld one" notice invites the trader to act on exactly what was withheld, and it doubles
thread volume for no decision the trader can take. **The `logger.info` line stays**, naming the
signal id, instrument, class and seconds since flip, so the withheld event is greppable in the
container log. **It is written at §4 step 6c and grepped at §4 step 12's criterion 4.**

The two alternatives are recorded as rejected rather than open: a note in the shared monitoring
topic (which reaches developers, not the trader, so it would not violate the rule but adds a second
place to read the same thing the log already carries), and a note in the signals thread (which is
the case the decision rejects).

### O4-8b. Withheld rows stay as input to the next evaluation, as their own cohort. Ruling 2

**Decision, and it is mine. This is already true of the code, so the work is to PIN it, not to build
it.** A withheld signal must remain fully scoreable so the next signal-generation evaluation can
treat the withheld rows as a cohort in their own right.

Three mechanisms carry it, and each gets an assertion:

| what it needs | mechanism | pinned by |
|---|---|---|
| the row exists with its marker | `save_signal` stores the whole dict in a JSON column (P45), and the delivery function saves before it branches (O4-6) | T3's persisted-payload arm |
| the cohort is selectable | `payload->>'reemission_suppressed'` needs no schema change (P46) | T7 |
| outcomes keep accruing | `_persist_signal_event` is a separate `SignalUpdated` subscriber from `on_signal_update`, and the Telegram gate returns inside the latter (P32, P33, P34) | T7 |

⚠️ **T7 is the test that makes this a requirement rather than an accident.** Without it, a later
change that folded `_persist_signal_event` into `on_signal_update` would silently stop scoring the
withheld cohort, and nothing would fail.

### O4-9. `AIConfig.suppress_first_loop_delivery`, default `True`, env `AI_SUPPRESS_FIRST_LOOP_DELIVERY`

**Decision.** One new field immediately below `broadcast_low_signals` (P82):

```python
    suppress_first_loop_delivery: bool = True  # env: AI_SUPPRESS_FIRST_LOOP_DELIVERY
```

Locate it with:

```bash
grep -n "broadcast_low_signals" src/booksmart/config.py
```

It is threaded into the delivery function exactly the way `broadcast_low_signals` is: read off
`ai_config` at the call, never off `settings` inside the helper.

**Default `True`, so the deploy activates the rule with `.env.prod` untouched.** That matters
specifically here: an `.env.prod` write is a staged deploy that fires at the next container create
with an unbounded delay (D305, D340), and defaulting the flag off would put the activation behind
exactly that trap for no benefit.

**What it takes effect on.** The code ships only by image rebuild (P85) through `scripts/deploy.ps1`.
The flag is read at container create like every `env_file` value.

**Turning it off in a hurry.** Set `AI_SUPPRESS_FIRST_LOOP_DELIVERY=false` in `.env.prod` with a
targeted `sed -i` on that one key, or hand the edit to the operator; never through the file tools.
Then run the D340 discriminator so no other staged edit fires unnoticed, then recreate the three
product containers. **Off still classifies and still stamps `reemission_class`**, so the agreement
check keeps getting rows during a rollback; only `reemission_suppressed` goes false.

**Golden snapshot.** `tests/test_config_golden_snapshot.py` renders `AIConfig()` and compares against
`tests/fixtures/golden_config_gc.json` byte for byte, so the fixture gains one line. It sorts between
`specialist_timeout_seconds` and `value_reject_enabled` (P83). **The fixture is edited by hand and
never regenerated**, and `docs/golden-config-provenance.md` gains a "new field" entry in the shape
its existing entries use.

**Rejected: a template key under `config/templates/`.** `config/` is a live bind mount, so a rollback
would take effect at the next process start of whichever container restarts first, which is a
half-state with no discriminator. **Rejected: no flag at all**, which makes rollback a rebuild.
**Rejected: default `False`**, which puts activation behind an `.env.prod` write.

### O4-10. The weekly re-check reads the rule's verdict beside the SQL's

**Decision.** Four changes, all in `scripts/`, none of them altering the published split.

1. `scripts/sql/signal_directive_lag.sql` reads
   `COALESCE((s.payload->>'timestamp')::timestamptz, s.generated_at)` in place of `s.generated_at`
   at `:40-41` and `:46` (O4-3).
2. The same file's two `JOIN`s at `:43-49` and `:50` become `LEFT JOIN`, so a signal that cannot be
   attached is reported unclassified instead of dropped (P60). Behaviour-preserving for the Python
   consumer, which skips an empty `mins_since_flip` cell (P65, P66).
3. It emits three new columns: `EXTRACT(EPOCH FROM (... - r.run_start)) AS seconds_since_flip`,
   `s.payload->>'reemission_class' AS rule_class`, and
   `(s.payload->>'reemission_suppressed')::boolean AS rule_suppressed`.
4. `scripts/reemission_split.py` keeps `FIRST_LOOP_MINUTES = 10.0` and its split **exactly as they
   are** (R14), and gains a separate `FIRST_LOOP_SECONDS = 660.0` used only by a new "rule agreement"
   block that prints five numbers: rows carrying a `rule_class`; disagreements between `rule_class`
   and the 660 s bound; the `unknown` count; the withheld count; and **the count of rows in
   `[603.0, 660.0)`**, which is O4-2's falsifier.

Forward-only: pre-deploy rows carry no keys and are classified by the SQL as they are today (R12).

**Rejected: a shadow arm** (R13) and **a backfill** (R12).

### O4-11. The other delivery paths are outside the population or unchanged

- **Episode emission** (`signals/episode_emission.py`, `fan_out`): its payload carries neither
  `ai_provider` nor `entry_price`, so it is outside the population the SQL selects (P59) and the
  `ai_provider != "mech"` guard in `_mark_reemission` excludes it. Untouched.
- **Shadow loop**: the shadow orchestrator is constructed only under `signal_shadow_enabled` and its
  delivery target returns early without a staging thread. Untouched.
- **Telegram broadcast**: `bot.broadcast_signal` has exactly one call site (P27), the one this plan
  gates.
- **WebSocket**: covered by O4-6 and O4-6b, marked rather than withheld.

### O4-12. No collision with `tasks/placement-path-parse-plan.md`

That plan edits the body of `_init_placement_path` (`orchestrator.py:4060`). **This plan makes
exactly one edit to `orchestrator.py`: it inserts `get_tracked_signal` after `get_active_signals`,
which ends at `:3934`.** Rev 1 would have edited the three `SignalUpdated` sites as well; rev 2 does
not (O4-7). No ordering constraint between the two plans, and whichever lands second re-anchors on
the identifiers rather than on the numbers.

### O4-13. Test strategy: one prefactor, eleven tests, seventeen mutants

**The prefactor, and it touches no test file.** §4 step 1 extracts `main.py:5799-5827` into a
module-level `async def _persist_and_deliver_live_signal(...) -> str` returning `"delivered"` or
`"withheld_low"`, with the loop calling it once. Same statements, same order, same log lines, with
the `if/else` rewritten as a guard clause and a return value added, and the one production call site
discards that return (P104). ⛔ **"Behaviour-preserving by construction" is what
rev 3 said here and it is WITHDRAWN, because the construction is not identical.** The move adds two
`return` statements, a `-> str` annotation and two docstring lines, and deletes an `else:`. It is
still behaviour-preserving, and what establishes that is the pair of facts in the sentence above -
the guard clause returns on exactly the branch the `else:` skipped, and nothing reads the value - not
the shape of the text. 🔑 **Read this before step 1a, because the plan's own doctrine turns on it:**
a prefactor's test edit is evidence about the test only once the prefactor is SHOWN behaviour-
preserving, and a claim of "by construction" is not a showing. **It is safe by measurement as well:** the two AST tests in
`tests/test_specialist_live_runtime.py` assert on `generate_signal`'s kwargs and on
`_record_stale_feed_skip`, and neither reads the delivery block (P78, P79), so no assert moves. This
closes adjudication item 10, which asked for a verify that can actually see the move.

⚠️ **A prefactor's test edit is evidence about the TEST only once the prefactor is shown to be
behaviour-preserving**, so step 1's verify is a full suite run with an unchanged pass count, not a
name census.

**Sizes are declared, and `bd_session` is not small.** Anything touching the store, a socket, a
subprocess, a sleep or the wall clock gets `@pytest.mark.medium` (300 s). ⚠️ **The directory default
for `tests/signals/`, `tests/ai/` and `tests/websocket/` is small** (P74), so a `bd_session` test in
those directories needs the marker written explicitly; unmarked it inherits a 30 s budget it has no
right to. Declaring two sizes raises, so put the marker on the function, never on the function *and*
the module.

**Assertions go through seams**: return values, the repository's public reads, a broadcast recorder,
the wire normalizers, and the `MECH_POSITION_OPEN` verdict. **Private state may arrange, never
assert** - `scripts/test_hygiene.py` refuses an added `assert` that reads another object's private
attribute (P84), and `tests/ai/test_mech_candidate.py:508-522` is the precedent for the legal
private *arrange* (P77).

| id | file | size | what it pins |
|---|---|---|---|
| T0 | `tests/signals/test_reemission_repository.py` (new; `bd_session`, `StagingMechDirectiveModel` rows constructed directly per P53) | medium | `directive_run_start`, nine arms: one row returns its own time; SHORT,SHORT,LONG,LONG returns the first LONG's time; an `at` earlier than the newest row picks the run in force at `at`; a NULL-to-LONG transition is a flip; another instrument's rows are ignored; no rows returns `None`; a complete all-same-bias history returns its oldest row's time; a scan of `_DIRECTIVE_RUN_SCAN_LIMIT - 1` all-same-bias rows still returns that time; a scan of exactly `_DIRECTIVE_RUN_SCAN_LIMIT` returns `None` |
| T2 | `tests/signals/test_reemission.py` (new) | small | `classify_reemission`: 659.999 s is `first`, 660.0 s is `repeat`, 0.0 s is `first`, `run_start=None` is `("unknown", None)`, and the seconds value is returned unrounded |
| T3 | `tests/test_live_delivery.py` (new; real `save_signal`, an async recorder in place of `bot`, and **directive rows built as `StagingMechDirectiveModel` and added to the session directly, never through `save_staging_mech_directive`**, which mints its own `generated_at` and takes no timestamp (P52, P53)) | medium | `_persist_and_deliver_live_signal`, six arms: flag on and `first` returns `"withheld_first_loop"` with an empty recorder and `reemission_suppressed is True` in the persisted payload; `repeat` returns `"delivered"` with `reemission_suppressed is False`; flag off and `first` returns `"delivered"` with `reemission_class == "first"`; a non-mech signal carries no `reemission_*` key at all; `directive_run_start` raising gives `"unknown"` and `"delivered"`; a LOW signal that is `repeat` returns `"withheld_low"` |
| T1 | `tests/ai/test_mech_candidate.py` (extend; the harness at P76; directive row built as `StagingMechDirectiveModel` directly, per P53) | medium, **as a written `@pytest.mark.medium` on the function**: `tests/ai/` defaults to small and this one stands up the store | **the D517 constraint seam**: a directive row 300 s old, a real `generate_signal(..., brief_producer="mech")`, then the delivery function with a recorder, asserting nothing was broadcast, then `_build_mech_candidate` for the next slot asserting `failed_gate == "MECH_POSITION_OPEN"` |
| T1b | `tests/ai/test_mech_candidate.py` (extend; `_orchestrator()`, and a private **arrange** into `_active_signals` per P77) | small | **the accessor executed for real**: a tracked dict carrying `reemission_suppressed: True`, fetched through `AIOrchestrator.get_tracked_signal`, handed to `_signal_update_broadcast_suppressed`, which returns True. This is the composition step 6d performs, and it is the only test in the suite that runs `get_tracked_signal` at all |
| T4 | `tests/test_broadcast_gates.py` (extend; **all six existing tests untouched**, P101, and the new arms take the `SimpleNamespace` shape, P102) | small | `_signal_update_broadcast_suppressed`, five arms: a withheld tracked signal suppresses TARGET_HIT; it suppresses REVERSED too; it suppresses even with `broadcast_low=True`; `reemission_suppressed False` with a HIGH event does not suppress; `tracked_signal=None` does not suppress. ⚠️ **All five build the tracked dict themselves, so none of them executes the accessor**; that is T1b's job |
| T5 | `tests/test_specialist_live_runtime.py` (extend) | small | the tripwire: `inspect.getsource(AIOrchestrator.generate_signal)` contains neither `"reemission"` nor `"directive_run_start"`, and `main.py`'s AST holds exactly one call to `_persist_and_deliver_live_signal` |
| T6 | `tests/test_config_golden_snapshot.py` (extend; one function, `test_suppress_first_loop_delivery_defaults_on_and_binds_from_env`, written out at step 3c) | small | `AIConfig().suppress_first_loop_delivery is True` under a scrubbed env, and `AI_SUPPRESS_FIRST_LOOP_DELIVERY=false` binds it to `False` |
| T7 | `tests/test_specialist_live_runtime.py` (extend) | small | **O4-8b**: `main.py`'s AST holds exactly two `event_bus.subscribe(SignalUpdated, ...)` calls, with handlers `on_signal_update` and `_persist_signal_event`, and `_persist_signal_event`'s own source names neither the Telegram gate nor `reemission`. This is what makes "outcomes accrue for a withheld signal" a requirement rather than an accident |
| T8 | `tests/websocket/test_reemission_keys.py` (new; mirrors `tests/websocket/test_signal_bias_keys.py`, P80; three functions, written out at step 3d) | small | `test_both_full_paths_forward_every_reemission_value_verbatim`: both full paths forward all three keys verbatim. `test_an_unmarked_signal_gains_no_reemission_key_on_either_full_path`: they are omitted when absent. `test_the_summary_path_carries_no_reemission_key_by_design`: a deliberate control for R6, so `normalize_signal_summary` carries none of them |
| T9 | `tests/test_specialist_live_runtime.py` (extend; the AST idiom at that file's `_generate_signal_calls_in_main`; written out at step 5e) | small | **step 6d's wiring**: exactly one call to `_signal_update_broadcast_suppressed` in `main.py` passes `tracked_signal=<something>.get_tracked_signal(...)`. `on_signal_update` is a closure inside `main()` and cannot be imported (P22), so this reads the source. It is the only thing in the suite that fails when step 6d is skipped |

⚠️ **T7's AST assertion is the only pin on ruling 2's outcome half, because `_persist_signal_event`
is a closure inside `register_indicator_output_handlers` (`main.py:1597`) and cannot be imported.**
That is a real limitation and it is stated rather than hidden: the test proves the two subscriptions
are distinct and that the persistence handler does not consult the gate, which is exactly the
property that would be lost if somebody folded them together. It does not execute the write.

**Mutants. Each is applied at the seam a user observes, run, confirmed to kill the named test, and
reverted.** Aiming at the line a test names lets the test choose its own mutant, which is circular.

| id | mutant, applied to the shipped code | killed by |
|---|---|---|
| M1 | insert `return None` before `orchestrator.py:1765` on the suppression path (the cooldown copy) | T1: `failed_gate` is not `MECH_POSITION_OPEN`, because the head was never tracked |
| M1b | `del self._active_signals[signal["id"]]` immediately after `:1765` | T1, same assert |
| M2 | `_persist_and_deliver_live_signal` returns before `save_signal` when the signal is withheld | T3 arm 1: the payload read comes back `None` |
| M3 | `FIRST_LOOP_SECONDS = 600.0` | T2's 659.999 s arm |
| M3b | `<=` in place of `<` in `classify_reemission` | T2's 660.0 s arm |
| M4 | `directive_run_start` filters `<= datetime.now(timezone.utc)` in place of `<= at` | T0 arm 3 |
| M4b | `directive_run_start`'s final `return _as_utc(run_start)` becomes `return None`, which is rev 2's text | T0 arms 1 and 5, and T0 arm 7 |
| M4c | the `if len(rows) == _DIRECTIVE_RUN_SCAN_LIMIT: return None` guard is deleted | T0 arm 9 |
| M5 | `_first_loop_broadcast_suppressed` drops the `suppress_first_loop` escape | T3 arm 3 |
| M6 | `_mark_reemission`'s `except` sets `cls = "first"` (fail closed) | T3 arm 5 |
| M7 | `_mark_reemission` drops the `ai_provider != "mech"` guard | T3 arm 4 |
| M8 | `get_tracked_signal` returns `None` unconditionally | **T1b**. ⚠️ Rev 2 named T4 arm 1, which cannot kill it: every T4 arm passes a `tracked_signal` dict it built itself, so the accessor is never called and the mutant is invisible to that whole file |
| M8b | step 6d's `tracked_signal=orchestrator.get_tracked_signal(event.signal_id)` keyword is deleted from the `on_signal_update` call | T9, `found 0`. Nothing else in the suite reaches that line |
| M9 | `_signal_update_broadcast_suppressed` ignores `tracked_signal` | **T4**, `test_a_withheld_signals_target_ping_is_withheld_too`. ⚠️ **This cell said "T4 arm 1" until rev 5 and that ordinal was WRONG**, which is the same error M8's row one line above exists to retract. `tests/test_broadcast_gates.py` is an `extend` and step 5a appends the five new arms BELOW the six that already exist, so arm 1 in definition order is `test_low_reversal_signal_not_suppressed`, which calls `_low_tier_broadcast_suppressed` and cannot observe this mutant at all. It would have passed and been reported as a SURVIVING mutant under S5. ⚠️ **This sentence read "is the plan's only `extend`" until rev 7 and that was FALSE**, which is rev 5's error surviving in a second copy after rev 6 fixed the first: the T table above labels **seven** entries `(extend)`, `T1`, `T1b`, `T4`, `T5`, `T6`, `T7` and `T9`. Read step 7a's label rule, not this cell, for whether a file is new or an extend |
| M9b | **reorder O4-7's gate**: move the `if tracked_signal is not None and ...: return True` check BELOW `if broadcast_low: return False`, changing nothing else | **T4**, `test_the_low_broadcast_flag_does_not_release_a_withheld_signal`. ⚠️ **This cell said "T4 arm 3" as well as the name until rev 5, and the two disagreed**: arm 3 in definition order is `test_low_signal_passes_when_flag_on`, while the named test is the third of the five NEW arms. The name was always the right identifier and the ordinal is dropped. ⚠️ **This is the mutant R10 said could not exist.** Under the swap the arm gets `False`, because the flag returns first; it is the only arm of the five that passes `broadcast_low=True`, so it is the only one that can see the order at all |
| M10 | `_mark_reemission` is called after `save_signal` instead of before | T3 arm 1: the persisted payload has no `reemission_suppressed` |
| M11 | drop `"reemission_suppressed"` from `_PASSTHROUGH_KEYS` | T8's `test_both_full_paths_forward_every_reemission_value_verbatim` on both the live and the history assert |

## 4. Steps

Fourteen steps, numbered 0 to 13. **Each one is a single commit unless its heading says otherwise**,
and each carries the exact commit subject and body to use. Update this file's STATUS block (`DONE`
with the sha, and a fresh `NEXT`) in the same commit as the step it describes.

⚠️ **That STATUS rule and the verify blocks below would contradict each other under one order and
not under the other, so the order is fixed here: make the step's change, run its verify, update
STATUS, then commit both together.** Every `git diff --stat` expectation below is written for the
moment the verify runs, when the plan file has not been touched yet. Update STATUS first and each of
them gains a second line reading `tasks/o4-reemission-split-plan.md`, which is a correct tree and a
failed check. If you find yourself looking at that second line, you did the two in the wrong order;
it is not a reason to leave STATUS out of the commit.

**Every shell command below runs in PowerShell** unless it is explicitly a `git` line. Two reasons,
both measured on this host: Git Bash rewrites container-side absolute paths such as `/tmp/lag.sql`
into host paths, which returns "can't open file" and reads like a failed copy; and the Bash tool
intermittently accepts a command and executes nothing, returning empty output. **Lead each batch
with `git log --oneline -1`, whose empty output is impossible**, so a dead shell announces itself
before you read an empty `ruff` as a pass.

---

### Step 0: baseline and the bound falsifier, no commit

⚠️ **This step can STOP the whole task, and it runs before any code is written**, because its result
decides whether `FIRST_LOOP_SECONDS = 660.0` is still the right constant.

**0a. Confirm the tree is green before you touch it.** A test already failing before your work
starts is a STOP condition.

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

Expected: a sha and a subject; then `NNNN passed` with no failures; then `All checks passed!`.
⚠️ **`--no-cache` is load-bearing.** Without it ruff can report clean on a tree that is not, because
its cache is keyed on mtime. ⚠️ **A clean ruff run and a dead shell look identical**, which is why
the `git log` line goes first.

**0b. Capture the current directive-lag CSV.** This is the existing instrument, unchanged, and step
9 diffs against it.

```powershell
docker compose --env-file .env.prod -p booksmart cp scripts/sql/signal_directive_lag.sql timescaledb:/tmp/lag.sql
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -f /tmp/lag.sql > "$env:TEMP\lag-before.csv"
Write-Output ("rows_before = " + @(Import-Csv "$env:TEMP\lag-before.csv").Count)
```

Expected: `rows_before = ` followed by at least 176, and growing. The SQL is a
`COPY (...) TO STDOUT WITH CSV HEADER`, so psql writes real CSV and `Import-Csv` reads it; its six
columns are `id`, `instrument`, `signal_type`, `directive_bias`, `run_start` and `mins_since_flip`.
⚠️ **Run this from PowerShell only.** Under Git Bash the container path `/tmp/lag.sql` is rewritten
and psql answers "No such file or directory", which looks like the `cp` failed when it did not.

⚠️ **A SUCCESSFUL `docker compose cp` renders as a RED ERROR BLOCK in this harness, and it is not a
failure. Rev 4's RB4, measured on this host 2026-09-09.** `cp` writes its two progress lines to
**stderr**, and PowerShell wraps any native-command stderr in a `NativeCommandError` record, so a
copy that worked prints something shaped like this in red:

```
booksmart-timescaledb-1 Copying scripts/sql/signal_directive_lag.sql to booksmart-timescaledb-1:/tmp/lag.sql
booksmart-timescaledb-1 Copied scripts/sql/signal_directive_lag.sql to booksmart-timescaledb-1:/tmp/lag.sql
```

🔑 **Read the last word, not the colour.** `Copied` is the success line and it is the one that
matters; the exit code is **0**. If you stop here and report the copy as failed, the whole of step 0b
and step 8's verify are lost to a formatting artifact. `docker compose cp` appears **exactly twice**
in this plan, here and in step 8's verify, and both are this shape. The §5.4 probes use an inline
`psql -c` and copy nothing.

**0c. Run the falsifier for O4-2's bound.**

```powershell
$rows = Import-Csv "$env:TEMP\lag-before.csv"
Write-Output ("has_mins_since_flip = " + (@($rows[0].PSObject.Properties.Name) -contains 'mins_since_flip'))
$band = @($rows | Where-Object {
    $null -ne $_.mins_since_flip -and
    $_.mins_since_flip -ne '' -and
    [double]$_.mins_since_flip -gt 10.0 -and
    [double]$_.mins_since_flip -le 11.0
})
Write-Output ("falsifier_band_rows = " + $band.Count)
$band | ForEach-Object { "  id={0}  instrument={1}  mins_since_flip={2}" -f $_.id, $_.instrument, $_.mins_since_flip }
```

**Expected: `has_mins_since_flip = True`, then `falsifier_band_rows = 0` and no rows listed under
it.** ⛔ **Read the first line first.** A missing column reads as `$null` in PowerShell, `[double]$null`
is `0.0`, and `0.0` fails the `> 10.0` test, so an absent column empties this band **by accident** and
prints the pass value. That is rev 4's RB6, measured at step 8 where the same shape returned a clean
falsifier over a CSV that had no such column at all. The CSV reports minutes rounded
to one decimal, so this band is seconds `[603, 663)`; it over-covers the `[603, 660)` the bound cares
about by at most three seconds, and over-covering is the safe direction for a falsifier.

⚠️ **The `@( ... )` around the pipeline and the label on the output line are both load-bearing, and
this is the general rule for every count in this plan.** Measured on Windows PowerShell
5.1.26100.9444: `(pipeline).Count` on **one** matching `PSCustomObject`, which is what `Import-Csv`
returns, prints an **empty line** rather than `1`. Zero matches print `0` and two or more print the
number, so the single-row case is the only one that goes silent, and it is the case this gate exists
to catch. An empty line is also what a dead shell prints, and §0 has told you to read one as a dead
shell, so the unwrapped form turns the plan's own defence into a false all-clear. `@( ... )` forces
an array and restores the `1`. The label then makes even a real dead shell unambiguous, because a
live shell prints `falsifier_band_rows = ` whatever the count is.
⚠️ **Do not "verify" this with `@('x') | Where-Object {...}`, which returns a `String` and prints
`1` either way.** The behaviour is type-dependent: `String` gives `1` unwrapped, `PSCustomObject`
gives the empty line, and `@( ... )` gives `1` on both. PowerShell 6 and later fixed it, which is why
the effect reads as a myth to anyone testing on a newer shell.

⛔ **If `falsifier_band_rows` is not 0, STOP (S1).** The listing under it is the report: hand over
the count, those ids and their `mins_since_flip` values, and do not choose a different bound
yourself. O4-2 rests on that band being empty (P67, P68, P69), and a non-empty band means the
measurement the decision was taken on no longer holds.

---

### Step 1. Prefactor: extract the delivery leg. Touches no test file.

**File:** `src/booksmart/main.py`. **Locate:**

```powershell
git log --oneline -1
Select-String -Path src\booksmart\main.py -Pattern '"specialist_live"\] = True'
Select-String -Path src\booksmart\main.py -Pattern "def _low_tier_broadcast_suppressed"
```

**1a. Add this function at module level, directly below `_signal_update_broadcast_suppressed`.** It
is the block that exists today, moved, with the `if/else` rewritten as a guard clause and a return
value added. Nothing else changes, and step 1b's caller discards the return (P104):

⛔ **The text below is deliberately NOT byte-identical to `main.py:5819-5827`, so do not read the
difference as STOP S7.** What it adds is two `return` statements, the `-> str` annotation and the
two-line `Returns:` docstring section, and what it deletes is the `else:`. The original returns
nothing. Type it as written here; do not "restore" the `else:` to make it match the file.

```python
async def _persist_and_deliver_live_signal(
    signal: dict,
    *,
    bot,
    ai_config,
    snapshot,
    slot_at,
) -> str:
    """Persist a live specialist signal and broadcast it unless a gate withholds it.

    Returns:
        "delivered" or "withheld_low".
    """
    from .signals.repository import save_signal as _save_signal

    signal["specialist_live"] = True
    signal["specialist_cycle_id"] = snapshot.cycle_id
    signal["specialist_panel_id"] = snapshot.panel_id
    signal["specialist_source_killzone"] = snapshot.source_killzone
    signal["specialist_bias_generated_at"] = snapshot.generated_at.isoformat()
    try:
        signal_id = await _save_signal(signal)
        logger.info(
            "Specialist live signal persisted: id=%d type=%s slot=%s cycle_id=%s",
            signal_id,
            signal.get("signal_type", ""),
            slot_at.isoformat(),
            snapshot.cycle_id,
        )
    except Exception:
        logger.exception(
            "Failed to persist specialist live signal for slot %s",
            slot_at.isoformat(),
        )

    if _low_tier_broadcast_suppressed(signal, ai_config.broadcast_low_signals):
        logger.info(
            "LOW-tier signal id=%s not broadcast (AI_BROADCAST_LOW_SIGNALS off)",
            signal.get("id"),
        )
        return "withheld_low"
    await bot.broadcast_signal(signal)
    return "delivered"
```

The local `from .signals.repository import save_signal` is deliberate and matches the file's own
convention: every `.signals.*` import in `main.py` is function-local, and `save_signal` today is
imported inside the loop coroutine for the same reason.

**1b. Replace the original block (the 29 lines from `signal["specialist_live"] = True` through
`await bot.broadcast_signal(signal)`) with the single call:**

```python
                await _persist_and_deliver_live_signal(
                    signal,
                    bot=bot,
                    ai_config=ai_config,
                    snapshot=snapshot,
                    slot_at=slot_at,
                )
```

**1c. Delete the import that 1b just orphaned. This is part of step 1 and not an optional tidy-up.**

The call you deleted in 1b was the only user of `_save_signal` inside `specialist_live_signal_loop`,
so the loop's own import of it is now dead. Delete this one line, and nothing else on either side of
it:

```python
        from .signals.repository import save_signal as _save_signal
```

Find it first, so you delete the one inside the loop rather than the one step 1a put inside
`_persist_and_deliver_live_signal`:

```powershell
@(Select-String -Path src\booksmart\main.py -Pattern "import save_signal as _save_signal") |
  ForEach-Object { "{0}  {1}" -f $_.LineNumber, $_.Line.Trim() }
```

**Two lines come back and you delete the one with the larger line number**, because step 1a added its
copy at module level, above the loop. Before any of step 1 is applied there is exactly **one** such
import, at `main.py:5670`, two lines under the docstring of `async def specialist_live_signal_loop()`
(P90). Read `:5670` as a hint and the `Select-String` as the address: the line number moves with any
commit to `main.py` and the identifier does not.

⚠️ **Skipping 1c does not fail the suite and does not fail step 1's own move checks. It fails the
`git commit`, and it fails it at the same moment as the message gate, which is the one place this
plan can afford it least.** `ruff` refuses the orphan with `F401 imported but unused`, the pre-commit
hook runs `ruff` over staged Python, and the implementer then sees two refusals on one command. **Do
not answer either one with `--no-verify`.** The ruff answer is 1c; the message answer is §0.7.

⚠️ **1c does not make step 1's commit message untrue.** "Same order, same log text"
is a claim about the persist-and-broadcast block, and that block is unchanged. The import is not a
statement this step adds or removes; it is the same import line, relocated to sit beside the code
that uses it, which is what "moved" means.

**Verify:**

```powershell
git log --oneline -1
git diff --stat
Write-Output ("specialist_live_true = " + @(Select-String -Path src\booksmart\main.py -Pattern '"specialist_live"\] = True').Count)
Write-Output ("delivery_fn = " + @(Select-String -Path src\booksmart\main.py -Pattern "_persist_and_deliver_live_signal").Count)
Write-Output ("save_signal_import = " + @(Select-String -Path src\booksmart\main.py -Pattern "import save_signal as _save_signal").Count)
Write-Output ("save_signal_total = " + @(Select-String -Path src\booksmart\main.py -Pattern "_save_signal").Count)
python -c "import ast; t=ast.parse(open('src/booksmart/main.py',encoding='utf-8').read()); d=[n for n in t.body if isinstance(n,(ast.AsyncFunctionDef,ast.FunctionDef)) and n.name=='_persist_and_deliver_live_signal']; c=[n for n in ast.walk(t) if isinstance(n,ast.Call) and getattr(n.func,'id','')=='_persist_and_deliver_live_signal']; print('defs',len(d),'calls',len(c))"
python -m ruff check --no-cache src
$env:PYTHONPATH="src"; python -m pytest tests -q
```

Expected, in order: a sha; `git diff --stat` naming `src/booksmart/main.py` and nothing else;
`specialist_live_true = 1`; `delivery_fn = 2`; `save_signal_import = 1`; `save_signal_total = 2`;
`defs 1 calls 1`; `All checks passed!`; and the **same pass count as step 0a**.

⚠️ **"Nothing else" means nothing else in `src`, `tests` or `scripts`.** A second line reading
`tasks/o4-reemission-split-plan.md` means only that you updated STATUS before running this check
instead of after it; §4's header fixes that order, and the commit carries both files either way. Any
OTHER second line is the real finding, and on a tree three sessions share it is most likely a peer's
edit rather than yours: name it in the report and do not stage it.

⚠️ **The count lines are written as `Write-Output ("label = " + @(...).Count)` on purpose and must
stay that way.** A bare `@(...).Count` prints a naked number, and this plan has trained you to read
an empty line as a dead shell; the label means an empty line is unambiguous, because the label prints
whatever the count is.

⛔ **The `python -c` line has DOUBLE quotes outside and SINGLE quotes inside, and that is not a
style choice. Do not swap them back.** Windows PowerShell 5.1 strips the embedded double quotes out
of a single-quoted argument before handing it to a native executable, so rev 3's form
(`python -c '...open("...")...'`) reached `python` with every `"` removed and died at exit 1 on:

```
  File "<string>", line 1
    import ast; t=ast.parse(open(src/booksmart/main.py,encoding=utf-8).read()); ...
SyntaxError: unterminated string literal (detected at line 1)
```

🔑 **Read that error before you act on it, because it is designed to mislead you.** It is a **Python**
`SyntaxError` and it names `src/booksmart/main.py`, which is the file you just edited. Nothing in it
mentions PowerShell or quoting. The wrong conclusion is *my extraction broke the module*, and undoing
a correct 29-line move is a much worse outcome than the error itself. If you ever see this, the file
is fine and the command line is not: `python --% -c "..."` also works. There is no `$` in this
snippet, so nothing interpolates. Measured on this host 2026-09-09, both directions.

⚠️ **`python -m ruff check --no-cache src` is in this block for one reason: it is the gate 1c
exists to satisfy, and without it the first place you learn 1c was skipped is the `git commit`.**
`--no-cache` is load-bearing. Ruff's cache is keyed on mtime, so a cached verdict for a file survives
into a run that would otherwise fail, and a false clean here is silent because a ruff pass **is**
empty output. The `git log --oneline -1` leading the block is the same defence one level up: its
output cannot legitimately be empty, so an empty answer there proves the shell is not running
anything.

⚠️ **The middle checks are the ones that can actually see the move, and they are here because the
green suite cannot.** The specialist live loop is instantiated by no test, so a suite that stays
green is equal evidence for a good prefactor and for one that left the original block behind. Read
them this way:

| check | expected | what a wrong answer means |
|---|---|---|
| `specialist_live_true` | **1** | `2` means 1b was not done and the block is now in two places, which is the failure mode that ships a double send. `0` means the moved text was altered |
| `delivery_fn` | **2** | the `def` and the one call. `1` means the call site was not written; `3` or more means a second caller exists, which O4-1 forbids |
| `save_signal_import` | **1** | the one inside `_persist_and_deliver_live_signal`. `2` means 1c was skipped and ruff will refuse the commit; `0` means you deleted both, and step 1a's function no longer resolves `_save_signal` |
| `save_signal_total` | **2** | that one import and the one call inside the new function. It is `3` when 1c is skipped, and this is the count that separates a skipped 1c from a double deletion, because `save_signal_import = 0` with `save_signal_total = 2` would mean the name is used twice and imported never |
| `defs 1 calls 1` | exactly that | `defs 0` means the function landed nested inside another function rather than at module level, which is the `_persist_signal_event` mistake and makes the function untestable by import |
| `All checks passed!` | exactly that | an `F401` on `main.py` is 1c skipped. Fix it by deleting the line, never with `--fix`, which would also silently rewrite anything else ruff dislikes in a file this commit is claiming it only moved code in |

⛔ **If any existing test needs an edit to an ASSERT, STOP and report it (S3).** That is the
change-detector signal this prefactor exists to produce, and it must not be edited away. An edit to
an import or a name is not that signal and does not apply here, because nothing moves across module
boundaries.

**Commit:**

```
refactor(signals): extract the live delivery leg

Move the persist-and-broadcast block out of the specialist live loop
into _persist_and_deliver_live_signal so the D517 first-loop rule has
a seam it can be tested at. The if/else becomes a guard clause with a
return value the caller discards; same order, same log text, and no
test file is touched.
```

---

### Step 2: tripwires T5 and T7, which pass immediately by design

⚠️ **These two are NOT red tests and their red state is not claimed.** They pin structure that is
already true, so that a later change cannot quietly undo it. Committing them here, before the rule
exists, is what makes them tripwires rather than descriptions.

**File:** `tests/test_specialist_live_runtime.py`, appended at the end. `_generate_signal_calls_in_main`
at the top of that file is the AST idiom being mirrored.

```python
def test_generate_signal_does_not_carry_the_reemission_rule():
    """D517's rule lives in the delivery leg, never in the producer.

    A suppression written inside generate_signal would sit fifty lines below a
    cooldown that returns None, and the first refactor towards that shape stops
    the signal being tracked at all, which is what MECH_POSITION_OPEN keys on.
    """
    import inspect

    from booksmart.ai.orchestrator import AIOrchestrator

    source = inspect.getsource(AIOrchestrator.generate_signal)
    assert "reemission" not in source, (
        "generate_signal names the re-emission rule; it belongs in "
        "main._persist_and_deliver_live_signal, see plan O4-1"
    )
    assert "directive_run_start" not in source, (
        "generate_signal reads the directive run; it belongs in "
        "main._persist_and_deliver_live_signal, see plan O4-1"
    )


def test_the_live_loop_delivers_through_exactly_one_seam():
    """One delivery call, so the rule has one place to sit."""
    import ast
    import inspect

    import booksmart.main as main_module

    tree = ast.parse(inspect.getsource(main_module))
    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_persist_and_deliver_live_signal"
    ]
    assert len(calls) == 1, (
        f"expected exactly one _persist_and_deliver_live_signal call, found {len(calls)}"
    )


def test_signal_updates_are_persisted_by_a_subscriber_of_their_own():
    """D517 ruling 2: a withheld signal keeps accruing outcomes.

    on_signal_update carries the Telegram gate and returns early. If the two
    handlers were ever folded together, a withheld signal would stop being
    scored and nothing else in the suite would fail.
    """
    import ast
    import inspect

    import booksmart.main as main_module

    source = inspect.getsource(main_module)
    tree = ast.parse(source)
    handlers = [
        node.args[1].id
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "subscribe"
        and len(node.args) == 2
        and isinstance(node.args[0], ast.Name)
        and node.args[0].id == "SignalUpdated"
        and isinstance(node.args[1], ast.Name)
    ]
    assert sorted(handlers) == ["_persist_signal_event", "on_signal_update"], (
        f"expected two distinct SignalUpdated subscribers, found {sorted(handlers)}"
    )
    persist = next(
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef)
        and node.name == "_persist_signal_event"
    )
    body = ast.get_source_segment(source, persist) or ""
    assert "_signal_update_broadcast_suppressed" not in body, (
        "the persistence handler must not consult the Telegram gate"
    )
```

All three are **small** and need no size marker: `tests/` defaults to small and none of them touches
the store, a socket, or the clock.

**Verify:**

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests/test_specialist_live_runtime.py -q
```

Expected: all pass, including the three new ones. ⚠️ **If
`test_the_live_loop_delivers_through_exactly_one_seam` fails with `found 0`, step 1 was not
committed.**

**Commit:**

```
test(signals): pin the rule out of generate_signal

Three structural tripwires: the producer never names the re-emission
rule, the live loop has exactly one delivery seam, and SignalUpdated
keeps two distinct subscribers so a withheld signal still accrues
outcomes. All three pass now by construction; they exist to fail later.
```

---

### Step 3. Red A: the tests that fail on a symbol that does not exist yet.

Four tests, one commit. **Write them exactly as given.** Deriving a test from an implementation that
does not exist yet is impossible, which is the point of ordering it this way.

**3a. `tests/signals/test_reemission.py`** (new file, small):

```python
"""D517 first-loop classification."""

from datetime import datetime, timedelta, timezone

from booksmart.signals.reemission import FIRST_LOOP_SECONDS, classify_reemission

_RUN_START = datetime(2026, 9, 8, 12, 0, 0, tzinfo=timezone.utc)


def test_a_signal_just_inside_the_bound_is_the_first_of_its_run():
    cls, seconds = classify_reemission(
        _RUN_START + timedelta(seconds=659.999), _RUN_START
    )
    assert cls == "first"
    assert seconds == 659.999


def test_a_signal_exactly_on_the_bound_is_a_repeat():
    cls, _ = classify_reemission(_RUN_START + timedelta(seconds=660.0), _RUN_START)
    assert cls == "repeat"


def test_the_flip_instant_itself_is_the_first_of_its_run():
    cls, seconds = classify_reemission(_RUN_START, _RUN_START)
    assert cls == "first"
    assert seconds == 0.0


def test_an_unattached_signal_is_unknown_and_carries_no_seconds():
    assert classify_reemission(_RUN_START, None) == ("unknown", None)


def test_the_bound_is_the_one_the_plan_decided():
    assert FIRST_LOOP_SECONDS == 660.0
```

**3b. `tests/signals/test_reemission_repository.py`** (new file, **medium**, nine arms):

```python
"""directive_run_start over booksmart_data.staging_mech_directives."""

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import StagingMechDirectiveModel
from booksmart.signals.repository import (
    _DIRECTIVE_RUN_SCAN_LIMIT,
    directive_run_start,
)

pytestmark = pytest.mark.medium

_T0 = datetime(2026, 9, 8, 8, 0, 0, tzinfo=timezone.utc)


async def _rows(session, *specs, instrument="GCZ6:COMEX"):
    """Insert (minutes_offset, bias) directive rows and flush."""
    for minutes, bias in specs:
        session.add(
            StagingMechDirectiveModel(
                created_at=_T0 + timedelta(minutes=minutes),
                generated_at=_T0 + timedelta(minutes=minutes),
                instrument=instrument,
                brief_mode="mech",
                bias=bias,
            )
        )
    await session.flush()


async def test_a_lone_directive_starts_its_own_run(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "LONG"))
    assert await directive_run_start("GCZ6:COMEX", _T0 + timedelta(minutes=5)) == _T0


async def test_the_run_starts_at_the_first_row_of_the_current_bias(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "SHORT"), (10, "SHORT"), (20, "LONG"), (30, "LONG"))
    assert await directive_run_start(
        "GCZ6:COMEX", _T0 + timedelta(minutes=35)
    ) == _T0 + timedelta(minutes=20)


async def test_an_earlier_at_reads_the_run_that_was_in_force_then(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "SHORT"), (10, "LONG"), (20, "SHORT"))
    assert await directive_run_start(
        "GCZ6:COMEX", _T0 + timedelta(minutes=15)
    ) == _T0 + timedelta(minutes=10)


async def test_a_null_bias_transition_counts_as_a_flip(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, None), (10, "LONG"))
    assert await directive_run_start(
        "GCZ6:COMEX", _T0 + timedelta(minutes=15)
    ) == _T0 + timedelta(minutes=10)


async def test_another_instruments_directives_are_invisible(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "SHORT"), (10, "LONG"), instrument="ESZ6:CME")
        await _rows(db, (20, "LONG"))
    assert await directive_run_start(
        "GCZ6:COMEX", _T0 + timedelta(minutes=25)
    ) == _T0 + timedelta(minutes=20)


async def test_no_directive_at_all_cannot_be_classified(bd_session):
    assert await directive_run_start("GCZ6:COMEX", _T0) is None


async def test_a_complete_history_with_no_flip_starts_at_its_oldest_row(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "LONG"), (10, "LONG"), (20, "LONG"))
    assert await directive_run_start("GCZ6:COMEX", _T0 + timedelta(minutes=25)) == _T0


async def test_a_scan_one_short_of_the_limit_still_classifies(bd_session):
    specs = [(m, "LONG") for m in range(_DIRECTIVE_RUN_SCAN_LIMIT - 1)]
    async with bd_session.get_bd_session() as db:
        await _rows(db, *specs)
    at = _T0 + timedelta(minutes=_DIRECTIVE_RUN_SCAN_LIMIT)
    assert await directive_run_start("GCZ6:COMEX", at) == _T0, (
        f"a scan of {_DIRECTIVE_RUN_SCAN_LIMIT - 1} rows did not fill the limit, "
        "so it reached the oldest directive and the run starts there"
    )


async def test_a_scan_that_fills_the_limit_cannot_be_classified(bd_session):
    specs = [(m, "LONG") for m in range(_DIRECTIVE_RUN_SCAN_LIMIT)]
    async with bd_session.get_bd_session() as db:
        await _rows(db, *specs)
    at = _T0 + timedelta(minutes=_DIRECTIVE_RUN_SCAN_LIMIT)
    assert await directive_run_start("GCZ6:COMEX", at) is None, (
        f"a scan of exactly {_DIRECTIVE_RUN_SCAN_LIMIT} rows may have been "
        "truncated, so the class is unknown rather than a guessed run start"
    )
```

⚠️ **`bd_session` is the fixture from `tests/conftest.py`; it yields the module
`booksmart.core.booksmart_data`, not a session.** So `bd_session.get_bd_session()` is the session
context manager, and it is the same `get_bd_session` that `signals/repository.py:13` imports. Copy
the idiom from an existing user before guessing:

```powershell
Select-String -Path tests\signals\test_emission_wiring.py -Pattern "bd_session"
```

⚠️ **The `pytest.mark.medium` is required.** `tests/signals/` defaults to small (a 30 s budget), and
a store-backed test has no right to that budget.

⚠️ **Importing `_DIRECTIVE_RUN_SCAN_LIMIT` is deliberate and it does not trip
`scripts/test_hygiene.py`.** That gate refuses an `assert` that reads **another object's** `_private`
attribute; this is a module-level constant imported by name, it is read in an arrange and in an
assert **message**, and the message is exempt by the gate's own rule. Do not replace it with a
literal `500`: a test carrying the number twice stops agreeing with the code the moment the constant
moves, and the failure message would then name a limit that is not the limit.

⚠️ **The last two arms are a boundary pair and neither works alone**, so do not drop one for being
slow. They insert 499 and 500 rows into in-memory SQLite, which is one flush each and costs
milliseconds. `..._one_short_of_the_limit_still_classifies` fails if the discriminator is written
`>= _DIRECTIVE_RUN_SCAN_LIMIT - 1` or any other off-by-one;
`..._that_fills_the_limit_cannot_be_classified` fails if the discriminator is deleted, which is the
mutant that would otherwise restore rev 2's guess. Arms 1 and 5 fail if the final
`return _as_utc(run_start)` is reverted to `return None`.

**3c. `tests/test_config_golden_snapshot.py`** (extend, small). Copy the shape of the file's existing
env-override test, `test_golden_config_snapshot_env_overrides`:

```powershell
Select-String -Path tests\test_config_golden_snapshot.py -Pattern "def test_golden_config_snapshot_env_overrides|_scrub_env"
```

**Append this at the end of the file.** Do not edit any existing test in it, and in particular do not
touch `test_golden_config_snapshot_clean_defaults`; step 4d is what makes that one pass again.

```python
def test_suppress_first_loop_delivery_defaults_on_and_binds_from_env(
    monkeypatch, tmp_path
):
    """The kill switch defaults to ON and the env var can turn it off.

    Default True is the D517 rule shipping in the safe direction: a fresh
    deployment withholds without anybody setting anything. The env arm is what
    section 5.4's rollback line depends on.
    """
    monkeypatch.chdir(tmp_path)
    _scrub_env(monkeypatch)

    from booksmart.config import AIConfig

    assert AIConfig().suppress_first_loop_delivery is True

    monkeypatch.setenv("AI_SUPPRESS_FIRST_LOOP_DELIVERY", "false")
    assert AIConfig().suppress_first_loop_delivery is False
```

⚠️ **`_scrub_env(monkeypatch)` is the load-bearing line.** It deletes every `AI_`-prefixed variable
already in the process environment (`_SCRUB_PREFIXES` at `test_config_golden_snapshot.py:29-34`
includes `AI_`), which is what stops a real `AI_SUPPRESS_FIRST_LOOP_DELIVERY` in the operator's shell
from turning the default arm green for the wrong reason. `monkeypatch.chdir(tmp_path)` is copied from
the file's own two snapshot tests for consistency; it is belt and braces here, because `AIConfig`
declares `model_config = {"env_prefix": "AI_"}` with **no** `env_file` (`src/booksmart/config.py:333`)
and so reads no `.env` of its own. Keep it anyway rather than diverging from the file's shape.

⚠️ **Both `AIConfig()` calls are inside the test body, after the monkeypatching.** `AIConfig` reads
the environment at construction, so a module-scope import is fine but a module-scope *instance* would
be built before either fixture ran. The file already imports its config symbols inside the function
body for this reason; follow it rather than hoisting to the top.

**3d. `tests/websocket/test_reemission_keys.py`** (new file, small). Mirror
`tests/websocket/test_signal_bias_keys.py`, which is the same test for a different key set:

```powershell
Select-String -Path tests\websocket\test_signal_bias_keys.py -Pattern "def _live_frame|def _history_frame"
```

```python
"""The three re-emission keys on both full wire paths, and on neither summary.

The dashboard keeps showing a withheld signal (ruling 4), so the marker has to
reach the surfaces that carry the whole payload. The summary path is a fixed
shape the frontend already parses and is deliberately left alone; the last test
here is the control that keeps it that way.
"""

from datetime import datetime

from booksmart.core.types import SignalGenerated
from booksmart.websocket.serializers import (
    normalize_signal_full,
    normalize_signal_summary,
    serialize,
)

REEMISSION_KEYS = (
    "reemission_class",
    "reemission_seconds_since_flip",
    "reemission_suppressed",
)

_AT = datetime(2026, 9, 8, 14, 30, 0)


def _payload(*, marked: bool) -> dict:
    payload = {
        "id": "080926NY1",
        "instrument": "GCZ6",
        "signal_type": "LONG",
        "confidence": "HIGH",
        "timestamp": _AT.isoformat(),
        "entry_price": 4638.0,
        "targets": [{"label": "TP1", "price": 4646.0, "hit": False}],
        "stop_loss": 4634.0,
        "bias_reasoning": "absorption at the low",
    }
    if marked:
        payload["reemission_class"] = "first"
        payload["reemission_seconds_since_flip"] = 301.5
        payload["reemission_suppressed"] = True
    return payload


def _live_frame(payload: dict) -> dict:
    return serialize(
        SignalGenerated(
            signal_id=payload["id"],
            instrument=payload["instrument"],
            signal_type=payload["signal_type"],
            timestamp=_AT,
            full_signal=payload,
        )
    )


def _history_frame(payload: dict) -> dict:
    return normalize_signal_full(
        {"id": payload["id"], "payload": payload, "generated_at": _AT}
    )


def test_both_full_paths_forward_every_reemission_value_verbatim():
    payload = _payload(marked=True)
    expected = {k: payload[k] for k in REEMISSION_KEYS}
    live = _live_frame(payload)
    history = _history_frame(payload)
    assert {k: live.get(k) for k in REEMISSION_KEYS} == expected
    assert {k: history.get(k) for k in REEMISSION_KEYS} == expected


def test_an_unmarked_signal_gains_no_reemission_key_on_either_full_path():
    """The omit-when-absent control both serializer comments require."""
    payload = _payload(marked=False)
    live = _live_frame(payload)
    history = _history_frame(payload)
    assert [k for k in REEMISSION_KEYS if k in live] == []
    assert [k for k in REEMISSION_KEYS if k in history] == []


def test_the_summary_path_carries_no_reemission_key_by_design():
    """Control for R6. The list wire shape does not change.

    normalize_signal_summary builds a fixed object and does not read
    _PASSTHROUGH_KEYS. Adding the marker there would change the shape for every
    signal, and nothing on the frontend reads it.
    """
    summary = normalize_signal_summary(
        {"id": "080926NY1", "payload": _payload(marked=True), "generated_at": _AT}
    )
    assert [k for k in REEMISSION_KEYS if k in summary] == []
```

**Verify. TWO commands, and one command cannot replace them.** Step 3's four files fail in two
structurally different ways. Two of them fail at **collection**, because the symbol they import does
not exist yet; two of them collect fine and fail at an **assertion**. pytest treats those two
differently enough that a single command reports neither half correctly, so run them separately and
read each against its own expected output.

**Command 1, the two files whose imports do not resolve yet:**

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests/signals/test_reemission.py tests/signals/test_reemission_repository.py -q
Write-Output ("pytest_exit = " + $LASTEXITCODE)
```

**Expected, and every line of it is the correct result rather than a fault:**

```
ERROR tests/signals/test_reemission.py
ERROR tests/signals/test_reemission_repository.py
!!!!!!!!!!!!!!!!!!! Interrupted: 2 errors during collection !!!!!!!!!!!!!!!!!!!
2 errors in <t>s
pytest_exit = 2
```

| file | the traceback above it must end in |
|---|---|
| `tests/signals/test_reemission.py` | `ModuleNotFoundError: No module named 'booksmart.signals.reemission'` |
| `tests/signals/test_reemission_repository.py` | `ImportError: cannot import name 'directive_run_start' from 'booksmart.signals.repository'` |

⚠️ **`Interrupted` and `pytest_exit = 2` are what SUCCESS looks like for command 1, and the word
`failed` appears nowhere in its output.** A collection error is not a test failure: pytest could not
import the module, so it never reached a test, and it counts the file under `errors` rather than
under `failed`. **Do not add `--continue-on-collection-errors` to tidy this up.** The retraction
below is the reason the plan runs two commands instead, and it is a reason rather than a preference.

**Command 2, the two files that collect and then fail on an assertion:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/websocket/test_reemission_keys.py tests/test_config_golden_snapshot.py -q
Write-Output ("pytest_exit = " + $LASTEXITCODE)
```

**Expected summary line `2 failed, 6 passed`, and `pytest_exit = 1`.** A `warnings` count may sit
between the two numbers and changes nothing. **The six are two controls plus four pre-existing
tests**, and that six is measured rather than estimated: `tests/test_config_golden_snapshot.py`
collects exactly four tests at `f406bcd4`, to which 3c appends a fifth, and
`tests/websocket/test_reemission_keys.py` carries three of which two are controls (P95). So do not
read `6 passed` as a count of anything in the new files.

| test | fails with |
|---|---|
| `test_suppress_first_loop_delivery_defaults_on_and_binds_from_env` | `AttributeError: 'AIConfig' object has no attribute 'suppress_first_loop_delivery'`, on the first assert |
| `test_both_full_paths_forward_every_reemission_value_verbatim` | `AssertionError`, and the diff pytest prints has `None` on the left for all three keys against `'first'`, `301.5` and `True` on the right. **Not** a `KeyError`: the test reads `live.get(k)`, so a missing key arrives as `None` |
| `test_an_unmarked_signal_gains_no_reemission_key_on_either_full_path` | **passes already.** It is the omit-when-absent control and must stay green through step 4 |
| `test_the_summary_path_carries_no_reemission_key_by_design` | **passes already.** It is the R6 control and must stay green through step 4 |

⚠️ **Two of the four new arms in command 2 are green at the red step, and that is correct rather than
a mistake to fix.** A control's job is to be green before and after; if either of them is red here,
the mirror was copied wrong and `tests/websocket/test_signal_bias_keys.py` is the file to re-read.

⚠️ **Rev 2 ran all four files in ONE command and said to expect `2 failed, <n> passed, 2 errors`.
That line cannot occur on any tree, and the retraction is written out rather than made silently
because rev 2's command would have looked broken at exactly the moment the implementer had done
everything right.** Measured 2026-09-09 on pytest 9.0.2 (P94), over a reproduction with the same
shape: two files whose import fails, and one file carrying two failing and six passing tests.

⚠️ **The reproduction is THREE files and step 3 is FOUR, and the table below says three for that
reason and no other.** Rev 2's command named four: `tests/signals/test_reemission.py` and
`tests/signals/test_reemission_repository.py`, the two that cannot import at this step, plus
`tests/websocket/test_reemission_keys.py` and `tests/test_config_golden_snapshot.py`, the two that
can. The reproduction folds that second pair into one runnable file carrying their combined two
failing and six passing tests, because what is being measured is the SHAPE - does one collection
error abort the session - and that needs one runnable file, not two.
Rev 3's row label read "all three files, as rev 2 wrote it", which put a three and a four eight
lines apart for the same command.

| command | summary line | exit |
|---|---|---|
| the reproduction, in the single-command shape rev 2 wrote | `2 errors`, under `Interrupted: 2 errors during collection` | 2 |
| the same, plus `--continue-on-collection-errors` | `2 failed, 6 passed, 2 errors` | 1 |
| the two import-failing files alone | `2 errors`, under the same `Interrupted` banner | 2 |
| the runnable file alone | `2 failed, 6 passed` | 1 |

**Row one is the whole finding: pytest aborts the session on a collection error, so under rev 2's
single command NO test ran at all** - not the two that were supposed to fail, and not the six that
were supposed to pass. The implementer would have read `2 errors`, then no mention of the config or
the wire tests, and then a plan insisting the run should say `2 failed, <n> passed, 2 errors`.

🔑 **Row two shows that `--continue-on-collection-errors` does produce rev 2's exact line, and this
plan still does not use it.** The flag is one word against one extra command, so the reason is not
cost. It is that the flag would have to be carried here and **dropped again at step 5**, whose
expected output says in as many words that there are no collection errors at that step. A flag
copied forward by habit turns every later import mistake - a typo in a new module, a circular import
- from a run that stops and says `Interrupted` into two lines near the bottom of a long output whose
summary line still ends in `passed`. That is a false clean, in the same direction as dropping
`--no-cache` from ruff. Two commands with two different exit codes cannot be carried forward by
accident.

⛔ **If a test fails for any other reason, fix the test, not the plan, and do not proceed.** A red
that fails for the wrong reason proves nothing. **A test that fails in the wrong COMMAND is the same
stop**: a collection error in command 2, or a `failed` line in command 1, means a file is not the
one this step wrote.

**Commit:**

```
test(signals): add the failing re-emission plumbing tests

Red for the D517 classifier, the directive-run read, the config flag and
the wire keys. Every arm fails on a symbol that does not exist yet; the
summary-path arm is a control that passes now and must keep passing.
```

---

### Step 4: green A, the plumbing

**4a. New file `src/booksmart/signals/reemission.py`:**

```python
"""First-loop re-emission classification for mech signals (D517)."""

from __future__ import annotations

from datetime import datetime

FIRST_LOOP_SECONDS = 660.0
"""Bound on the first loop after a directive flip. See plan O4-2 for the margin."""


def classify_reemission(
    signal_ts: datetime, run_start: datetime | None
) -> tuple[str, float | None]:
    """Classify a mech signal against the start of its directive run.

    Args:
        signal_ts: the signal's own timestamp, tz-aware UTC.
        run_start: the first directive of the run in force, or None.

    Returns:
        ("first" | "repeat" | "unknown", seconds since the flip or None).
    """
    if run_start is None:
        return ("unknown", None)
    seconds = (signal_ts - run_start).total_seconds()
    return ("first" if seconds < FIRST_LOOP_SECONDS else "repeat", seconds)
```

**4b. `src/booksmart/signals/repository.py`:** add `_DIRECTIVE_RUN_SCAN_LIMIT`, `_as_utc` and
`directive_run_start` **exactly as written in O4-4**, placed directly after `get_latest_signal`.
**The import block is not edited**: `datetime`, `timezone`, `select`, `bd_ready`, `bd_degraded`,
`get_bd_session` and `StagingMechDirectiveModel` are all already imported there.

```powershell
Select-String -Path src\booksmart\signals\repository.py -Pattern "async def get_latest_signal"
```

**4c. `src/booksmart/config.py`:** one line below `broadcast_low_signals`:

```python
    suppress_first_loop_delivery: bool = True  # env: AI_SUPPRESS_FIRST_LOOP_DELIVERY
```

**4d. `tests/fixtures/golden_config_gc.json`:** add `"suppress_first_loop_delivery": true,` in the
`ai` block, between `"specialist_timeout_seconds"` and `"value_reject_enabled"`. ⚠️ **Edit this file
by hand. Do not regenerate it.** It is a write-once fixture and regenerating it hides exactly the
drift it exists to catch.

**4e. `docs/golden-config-provenance.md`:** one entry for the new field, in the shape the existing
entries use. ⚠️ `docs/` is gitignored, so check whether this path is already un-ignored:

```powershell
$rule = @(git check-ignore -v docs/golden-config-provenance.md)
Write-Output ("check_ignore_exit = " + $LASTEXITCODE)
Write-Output ("ignore_rules = " + $rule.Count)
$rule | ForEach-Object { Write-Output ("  " + $_) }
Write-Output ("tracked_by_git = " + @(git ls-files docs/golden-config-provenance.md).Count)
```

If `ignore_rules` is 1 or more, the file is invisible to git and the entry needs a
`!docs/golden-config-provenance.md` line in `.gitignore` to be committed. If it is 0, nothing else is
needed.

⚠️ **The bare `git check-ignore -v` was rev 4's own RB1, found by running it.** It answers "not
ignored" with **no output at all**, so its pass is byte-identical to a dead shell (§0.1 item 3) and to
a command that never executed. Measured on this host 2026-09-09: on a path that is not ignored it
printed nothing and exited **1**, and `git ls-files` confirmed independently that the file is tracked,
so the answer was right and unreadable at the same time. The three labelled lines above are the fix.
`check_ignore_exit = 1` with `ignore_rules = 0` is the good case; `= 0` with one or more rules is the
un-ignore case; nothing printed at all is neither, and means the shell is dead. `tracked_by_git` is
the impossible-empty companion AGENTS.md asks for: it answers 0 or 1 whatever git thinks about
ignoring.

**4f. `src/booksmart/websocket/serializers.py`:** add three strings to `_PASSTHROUGH_KEYS`:

```python
    "reemission_class",
    "reemission_seconds_since_flip",
    "reemission_suppressed",
```

```powershell
Select-String -Path src\booksmart\websocket\serializers.py -Pattern "_PASSTHROUGH_KEYS"
```

**Verify:**

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

Expected: every step-3 test green, whole suite green with the step-0a pass count **plus the new
tests**, and `All checks passed!`.

**Commit:**

```
feat(signals): classify a mech re-emission cohort

Add classify_reemission and directive_run_start, the config flag that
will gate the rule, and the three wire keys. Nothing withholds a signal
yet; the classifier is not called from anywhere in this commit.
```

---

### Step 5. Red B: the tests that fail on behaviour.

**5a. `tests/test_broadcast_gates.py`** (extend, small). ⚠️ **Do not modify ANY of the six existing
tests.** The new parameter is keyword-only with a default, so all six keep passing untouched. ⚠️ **Six,
not five** (P101): five are gate arms and the sixth is
`test_panel_block_with_age_appends_age_line` at `:37`, which tests `_panel_block_with_age` and has
nothing to do with this plan. It is named here because rev 2 wrote "the five existing tests", which
leaves the sixth outside the instruction; leave it exactly as it is. **Append the five new arms below
it**, and note that they take a `SimpleNamespace`, which is the shape
`_signal_update_broadcast_suppressed` is called with in this file and NOT the shape
`_low_tier_broadcast_suppressed` takes (P102).

```python
def test_a_withheld_signals_target_ping_is_withheld_too():
    event = SimpleNamespace(update_type="TARGET_HIT", confidence="HIGH")
    assert _signal_update_broadcast_suppressed(
        event, False, tracked_signal={"reemission_suppressed": True}
    ) is True


def test_a_withheld_signals_reversal_ping_is_withheld_too():
    event = SimpleNamespace(update_type="REVERSED", confidence="HIGH")
    assert _signal_update_broadcast_suppressed(
        event, False, tracked_signal={"reemission_suppressed": True}
    ) is True


def test_the_low_broadcast_flag_does_not_release_a_withheld_signal():
    event = SimpleNamespace(update_type="TARGET_HIT", confidence="HIGH")
    assert _signal_update_broadcast_suppressed(
        event, True, tracked_signal={"reemission_suppressed": True}
    ) is True


def test_a_delivered_signals_ping_is_not_withheld():
    event = SimpleNamespace(update_type="TARGET_HIT", confidence="HIGH")
    assert _signal_update_broadcast_suppressed(
        event, False, tracked_signal={"reemission_suppressed": False}
    ) is False


def test_a_signal_the_orchestrator_no_longer_tracks_is_not_withheld():
    event = SimpleNamespace(update_type="TARGET_HIT", confidence="HIGH")
    assert _signal_update_broadcast_suppressed(
        event, False, tracked_signal=None
    ) is False
```

**5b. `tests/test_live_delivery.py`** (new file, **medium**, six arms):

```python
"""_persist_and_deliver_live_signal: what is saved, and what is sent."""

from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import pytest

from booksmart.core.booksmart_data_models import StagingMechDirectiveModel
from booksmart.main import _persist_and_deliver_live_signal
from booksmart.signals.repository import get_signal_by_code

pytestmark = pytest.mark.medium

_INSTRUMENT = "GCZ6:COMEX"
_FLIP = datetime(2026, 9, 8, 9, 0, 0, tzinfo=timezone.utc)


class _Recorder:
    """Stands in for the Telegram bot. Records, sends nothing."""

    def __init__(self):
        self.sent = []

    async def broadcast_signal(self, signal):
        self.sent.append(signal)


def _snapshot():
    return SimpleNamespace(
        cycle_id="cyc-1",
        panel_id="pan-1",
        source_killzone="NY",
        generated_at=_FLIP,
    )


def _config(*, suppress=True, broadcast_low=True):
    return SimpleNamespace(
        broadcast_low_signals=broadcast_low,
        suppress_first_loop_delivery=suppress,
    )


def _signal(
    code,
    *,
    offset_seconds,
    provider="mech",
    confidence="HIGH",
    confidence_explicit=False,
):
    return {
        "id": code,
        "instrument": _INSTRUMENT,
        "signal_type": "LONG",
        "confidence": confidence,
        "confidence_explicit": confidence_explicit,
        "ai_provider": provider,
        "entry_price": 3500.0,
        "timestamp": (_FLIP + timedelta(seconds=offset_seconds)).isoformat(),
    }


async def _seed_flip(bd_session):
    """One SHORT then one LONG, so the LONG row is the start of its run."""
    async with bd_session.get_bd_session() as db:
        for minutes, bias in ((-30, "SHORT"), (0, "LONG")):
            db.add(
                StagingMechDirectiveModel(
                    created_at=_FLIP + timedelta(minutes=minutes),
                    generated_at=_FLIP + timedelta(minutes=minutes),
                    instrument=_INSTRUMENT,
                    brief_mode="mech",
                    bias=bias,
                )
            )
        await db.flush()


async def _persisted(code):
    row = await get_signal_by_code(code, _INSTRUMENT)
    assert row is not None, f"signal {code} was not persisted"
    return row["payload"]


async def _deliver(signal, config):
    recorder = _Recorder()
    outcome = await _persist_and_deliver_live_signal(
        signal,
        bot=recorder,
        ai_config=config,
        snapshot=_snapshot(),
        slot_at=_FLIP,
    )
    return outcome, recorder


async def test_a_first_loop_signal_is_saved_and_not_sent(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(_signal("T3-1", offset_seconds=300), _config())
    assert outcome == "withheld_first_loop"
    assert recorder.sent == []
    payload = await _persisted("T3-1")
    assert payload["reemission_class"] == "first"
    assert payload["reemission_suppressed"] is True


async def test_a_later_loop_signal_is_saved_and_sent(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(_signal("T3-2", offset_seconds=1800), _config())
    assert outcome == "delivered"
    assert len(recorder.sent) == 1
    payload = await _persisted("T3-2")
    assert payload["reemission_class"] == "repeat"
    assert payload["reemission_suppressed"] is False


async def test_the_flag_off_delivers_a_first_loop_signal_but_still_marks_it(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(
        _signal("T3-3", offset_seconds=300), _config(suppress=False)
    )
    assert outcome == "delivered"
    assert len(recorder.sent) == 1
    payload = await _persisted("T3-3")
    assert payload["reemission_class"] == "first"
    assert payload["reemission_suppressed"] is False


async def test_a_non_mech_signal_is_never_marked(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(
        _signal("T3-4", offset_seconds=300, provider="deepseek"), _config()
    )
    assert outcome == "delivered"
    assert len(recorder.sent) == 1
    payload = await _persisted("T3-4")
    assert not [k for k in payload if k.startswith("reemission_")]


async def test_a_failed_directive_read_fails_open(bd_session, monkeypatch):
    await _seed_flip(bd_session)

    async def _boom(instrument, at):
        raise RuntimeError("directive read failed")

    monkeypatch.setattr(
        "booksmart.signals.repository.directive_run_start", _boom
    )
    outcome, recorder = await _deliver(_signal("T3-5", offset_seconds=300), _config())
    assert outcome == "delivered"
    assert len(recorder.sent) == 1
    payload = await _persisted("T3-5")
    assert payload["reemission_class"] == "unknown"
    assert payload["reemission_suppressed"] is False


async def test_a_low_tier_later_loop_signal_is_withheld_by_the_low_gate(bd_session):
    await _seed_flip(bd_session)
    outcome, recorder = await _deliver(
        _signal(
            "T3-6",
            offset_seconds=1800,
            confidence="LOW",
            confidence_explicit=True,
        ),
        _config(broadcast_low=False),
    )
    assert outcome == "withheld_low"
    assert recorder.sent == []
    payload = await _persisted("T3-6")
    assert payload["reemission_class"] == "repeat"
```

⚠️ **`confidence_explicit=True` in arm 6 is load-bearing and rev 2 did not have it, which is why that
arm could never have gone green.** `_low_tier_broadcast_suppressed` returns a **conjunction** (P88):
`confidence == "LOW"` **and** `bool(signal.get("confidence_explicit"))`. Rev 2's `_signal()` built a
seven-key dict with no such key, so `bool(None)` was False, the gate returned False, and the arm's
`assert outcome == "withheld_low"` would have read `delivered` on correct code. Do not "fix" that by
changing the gate, and do not read the red as evidence against the rule: the defect was in the
arrange. Confirm the conjunction before you start:

```powershell
Select-String -Path src\booksmart\main.py -Pattern "confidence_explicit" -Context 3,1
```

**Expected:** the two-line `return` at `main.py:816-819`. If `confidence_explicit` does not appear
there, the gate has changed since 2026-09-09 and P88 has expired: **STOP S12.**

**The arrange is faithful to production, not a convenience.** P89: a mech candidate sets
`confidence_explicit = True` on the same three lines that set `signal_type` and `confidence`
(`orchestrator.py:3582-3584`), so a real LOW mech signal reaching this function always carries it.
Arm 6 reproduces that, and the other five arms leave the parameter at its `False` default, where it
changes nothing because they are all HIGH.

⚠️ **The monkeypatch target in arm 5 is `booksmart.signals.repository.directive_run_start`, not
`booksmart.main.directive_run_start`.** `_mark_reemission` imports the symbol **inside the
function**, so it is resolved from the repository module at call time and no attribute of that name
ever exists on `booksmart.main`. Patching `booksmart.main` raises `AttributeError` and reads like a
missing implementation.

⚠️ **Assert only through the return string, the recorder, and the persisted payload.**
`scripts/test_hygiene.py` refuses an added `assert` that reads another object's `_private`
attribute, and it runs on the pre-commit hook, so a private assert blocks the commit rather than
failing the test.

**5c. `tests/ai/test_mech_candidate.py`** (extend, **medium**) adds T1, the constraint seam. Locate
the harness and the private-arrange precedent first:

```powershell
Select-String -Path tests\ai\test_mech_candidate.py -Pattern "MECH_POSITION_OPEN|def _orchestrator|def _ctx|_init_bd"
```

⚠️ **Three shape rules this file already sets, and all three are easy to get wrong.** The tests here
are **sync `def`** and reach async code through `asyncio.run(...)`. `_build_mech_candidate` is
**synchronous** and its signature is `(brief, ctx, bias_status, *, instrument=...)`, not
`(instrument, brief, ctx)`, and it is **not awaited**. And `_init_bd` is requested for its side
effect of standing up the store; the neighbouring tests never read its value.

⚠️ **T1 is medium and the marker must be WRITTEN, on the function.** `tests/ai/` is not
`tests/integration`, so its directory default is **small** with a 30 s budget, and this test stands
up the `booksmart_data` store through `_init_bd`. Unmarked means small, and small is the size that
promises no database. `import pytest` is already at the top of the file (`:27`), so nothing else is
edited. ⛔ **Do NOT add a module-level `pytestmark = pytest.mark.medium` here**, which is the idiom
the two NEW test files in this step use: this file is an EXTEND, the marker would re-size every test
already in it, and T1b below is deliberately **small**.

```python
@pytest.mark.medium
def test_a_withheld_first_loop_signal_still_blocks_the_next_slot(_init_bd):
    """D517's constraint: the rule withholds delivery and nothing else.

    MECH_POSITION_OPEN keys on the tracked signal, so a signal that is recorded
    but not sent must still decline the next slot. If it did not, the rule would
    quietly re-open a position the desk believes is closed.
    """
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace

    from booksmart.core.booksmart_data import get_bd_session
    from booksmart.core.booksmart_data_models import StagingMechDirectiveModel
    from booksmart.main import _persist_and_deliver_live_signal

    flip = datetime.now(timezone.utc) - timedelta(seconds=300)

    class _Recorder:
        def __init__(self):
            self.sent = []

        async def broadcast_signal(self, sig):
            self.sent.append(sig)

    recorder = _Recorder()
    o = _orchestrator()

    async def _run():
        async with get_bd_session() as db:
            for offset, bias in ((-1800, "SHORT"), (0, "LONG")):
                db.add(
                    StagingMechDirectiveModel(
                        created_at=flip + timedelta(seconds=offset),
                        generated_at=flip + timedelta(seconds=offset),
                        instrument="GCZ6:COMEX",
                        brief_mode="mech",
                        bias=bias,
                    )
                )
            await db.flush()
        parsed = _brief(bias="LONG", conviction="STRONG")
        signal = await o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
            brief_producer="mech",
        )
        assert signal is not None, "the producer made no signal, so there is no seam to test"
        return await _persist_and_deliver_live_signal(
            signal,
            bot=recorder,
            ai_config=SimpleNamespace(
                broadcast_low_signals=True, suppress_first_loop_delivery=True
            ),
            snapshot=SimpleNamespace(
                cycle_id="cyc-1",
                panel_id="pan-1",
                source_killzone="NY",
                generated_at=flip,
            ),
            slot_at=flip,
        )

    outcome = asyncio.run(_run())

    assert outcome == "withheld_first_loop"
    assert recorder.sent == []

    candidate = o._build_mech_candidate(
        _brief(bias="LONG"), _ctx(), None, instrument="GCZ6:COMEX"
    )
    assert candidate["failed_gate"] == "MECH_POSITION_OPEN", (
        "a withheld signal stopped blocking the next slot, so the rule broke "
        "the D517 constraint it was built under"
    )
```

⚠️ **If `_orchestrator()`, `_brief()` or `_ctx()` no longer take these arguments, read their current
signatures with the command below and use what it prints.** Those helpers belong to that file and a
peer commit can move them. The assertion is the part that does not change:
`failed_gate == "MECH_POSITION_OPEN"` after a withheld delivery.

```powershell
Select-String -Path tests\ai\test_mech_candidate.py -Pattern "^def _orchestrator|^def _brief|^def _ctx" -Context 0,6
```

**5d. `tests/ai/test_mech_candidate.py`** (extend, small) adds **T1b**, and it is the only thing in
the suite that can kill mutant M8. Write it directly below T1:

```python
def test_the_orchestrators_accessor_is_what_withholds_a_lifecycle_ping():
    """The composition step 6d performs, run for real rather than described.

    Every other lifecycle arm hands _signal_update_broadcast_suppressed a dict
    it built itself, so get_tracked_signal is never executed and a mutant that
    guts it survives the whole suite.
    """
    from types import SimpleNamespace

    from booksmart.main import _signal_update_broadcast_suppressed

    o = _orchestrator()
    o._active_signals["sig-withheld"] = {
        "id": "sig-withheld",
        "reemission_suppressed": True,
    }
    event = SimpleNamespace(
        signal_id="sig-withheld", update_type="TARGET_HIT", confidence="HIGH"
    )

    assert _signal_update_broadcast_suppressed(
        event,
        False,
        tracked_signal=o.get_tracked_signal(event.signal_id),
    ) is True, (
        "the accessor did not hand the tracked dict to the gate, so a signal "
        "the trader never received would still get a target-hit ping"
    )
```

⚠️ **The write to `o._active_signals` is a private ARRANGE and is legal.** `scripts/test_hygiene.py`
refuses a private read inside an **assert**; this is a subscript assignment in the arrange, which
`pin-the-defect` explicitly permits and which `tests/ai/test_mech_candidate.py:508-522` already does
(P77). Do not add a `# hygiene:` pragma: the gate does not fire here, and a pragma nobody needs
teaches the next author to reach for one.

⚠️ **This arm is small and T1 above it is medium.** Declare the size per function, never on the
module as well: two declared sizes raise (P74).

**5e. `tests/test_specialist_live_runtime.py`** (extend, small) adds **T9**, the only pin on step 6d.
Append it after the step-2 tripwires, mirroring `_generate_signal_calls_in_main`'s AST idiom:

```python
def test_the_lifecycle_gate_is_wired_to_the_orchestrators_accessor():
    """Step 6d's call site, which no behavioural test in this suite can reach.

    on_signal_update is a closure inside main() and cannot be imported, so the
    wiring is checked as source rather than executed. Without this, skipping 6d
    entirely leaves the whole suite green and every lifecycle ping delivered.
    """
    import ast
    import inspect

    import booksmart.main as main_module

    tree = ast.parse(inspect.getsource(main_module))
    wired = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "_signal_update_broadcast_suppressed"
        and any(
            kw.arg == "tracked_signal"
            and isinstance(kw.value, ast.Call)
            and isinstance(kw.value.func, ast.Attribute)
            and kw.value.func.attr == "get_tracked_signal"
            for kw in node.keywords
        )
    ]
    assert len(wired) == 1, (
        "expected exactly one call to _signal_update_broadcast_suppressed "
        "passing tracked_signal=<orchestrator>.get_tracked_signal(...), found "
        f"{len(wired)}; step 6d is the edit that creates it"
    )
```

🔑 **T1b and T9 are a pair and neither does the other's job, which is why A5 costs two arms rather
than one.** T1b executes the accessor, so it kills M8, and it passes whether or not `on_signal_update`
was ever edited. T9 reads the wiring, so it fails when step 6d is skipped, and it would still pass
against an accessor that returns `None` for everything. Rev 2 had neither, and its consequence was
concrete: an implementer could skip 6d, ship a lifecycle gate wired to nothing, and see a green suite
and a clean mutation pass.

**Verify:**

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests/test_broadcast_gates.py tests/test_live_delivery.py tests/ai/test_mech_candidate.py tests/test_specialist_live_runtime.py -q
```

**Expected red. Every row names the FIRST statement that fails and what it raises**, because a red
that fails later than expected, or for a different reason, proves nothing (S4):

| test | first failing statement | raises |
|---|---|---|
| all five new `test_broadcast_gates.py` arms | the `_signal_update_broadcast_suppressed(...)` call itself | `TypeError: _signal_update_broadcast_suppressed() got an unexpected keyword argument 'tracked_signal'` |
| `test_a_first_loop_signal_is_saved_and_not_sent` | `assert outcome == "withheld_first_loop"`, the arm's **first** assert | `AssertionError: assert 'delivered' == 'withheld_first_loop'`. The recorder and payload asserts below it are never reached |
| `test_a_later_loop_signal_is_saved_and_sent` | `payload["reemission_class"]`, the arm's **third** assert | `KeyError: 'reemission_class'`. Its first two asserts pass: the signal is delivered and sent today, and the rule does not change that |
| `test_the_flag_off_delivers_a_first_loop_signal_but_still_marks_it` | `payload["reemission_class"]`, the **third** assert | `KeyError: 'reemission_class'` |
| `test_a_failed_directive_read_fails_open` | `payload["reemission_class"]`, the **third** assert | `KeyError: 'reemission_class'`. The `monkeypatch` is inert at this step, because nothing calls `directive_run_start` yet |
| `test_a_low_tier_later_loop_signal_is_withheld_by_the_low_gate` | `payload["reemission_class"]`, the **third** assert | `KeyError: 'reemission_class'`. Its first two asserts pass, because the LOW gate that withholds it already exists and is not this plan's work |
| `test_a_non_mech_signal_is_never_marked` | none | ✅ **passes already, and must.** It is the control: a non-mech signal carries no `reemission_*` key today and must still carry none after step 6 |
| T1, `test_a_withheld_first_loop_signal_still_blocks_the_next_slot` | `assert outcome == "withheld_first_loop"`, the **first** assert | `AssertionError: assert 'delivered' == 'withheld_first_loop'`. Its `recorder.sent == []` and `MECH_POSITION_OPEN` asserts are **not reached** |
| T1b, `test_the_orchestrators_accessor_is_what_withholds_a_lifecycle_ping` | `o.get_tracked_signal(event.signal_id)`, evaluated while building the call's arguments | `AttributeError: 'AIOrchestrator' object has no attribute 'get_tracked_signal'`. The accessor arrives at step 6a, before the `TypeError` the gate would otherwise raise |
| T9, `test_the_lifecycle_gate_is_wired_to_the_orchestrators_accessor` | `assert len(wired) == 1` | `AssertionError` whose message ends `found 0`. Step 6d is the edit that makes it 1 |

⚠️ **One arm is green at red and that is the design, not an oversight.**
`test_a_non_mech_signal_is_never_marked` is a control: its job is to be green before and after, so a
red there means the arrange is wrong rather than the rule missing. Rev 2's table marked no control at
all, which left an implementer no way to tell an expected pass from a test that quietly did nothing.

⚠️ **Rev 2 said "T1's `MECH_POSITION_OPEN` assert already passes" and that was not checkable**, because
T1's first assert fails and execution never reaches the third. The seam's health before the rule
exists is established by the **step 0a** full-suite run, not by this step. What T1 gives you is the
step-6 green: the constraint still holds *after* the rule lands, which is the only direction that can
regress.

⚠️ **Three of the six delivery arms fail on `KeyError` rather than on a missing value, and rev 2
described this as "the persisted payload has no `reemission_*` key".** That phrasing reads as an
assertion about a value, and it sent a reviewer looking for an `assert ... is None`. The subscript
`payload["reemission_class"]` on a dict without the key **raises**; it does not evaluate to `None`.
The two are different reds and only one of them is correct here.

**The summary line to expect is `13 failed, <n> passed` with no errors.** The thirteen are five gate
arms, plus five of the six delivery arms (the sixth is the control), plus T1, T1b and T9:
5 + 5 + 1 + 1 + 1 = 13. `<n>` covers **all six** existing
`test_broadcast_gates.py` tests, **the sixth `tests/test_live_delivery.py` arm** (the control named
in the sentence above, green at red by design), the step-2 tripwires, and everything else in
`tests/ai/test_mech_candidate.py` and `tests/test_specialist_live_runtime.py`, all of which stay
green. ⚠️ **Six, not five, and the distinction is P101's:** five of those six are gate arms and the
sixth is `test_panel_block_with_age_appends_age_line` at `:37`, which tests `_panel_block_with_age`
and has nothing to do with this plan. It passes, so it is inside `<n>`. Rev 3 wrote "the five
existing `test_broadcast_gates.py` arms" here, 490 lines after §5a had corrected exactly that
phrasing, and it left the delivery control out of the enumeration altogether. **There are no collection errors at this step**, unlike step 3: every module in the command
imports cleanly, because step 4 shipped the symbols they import.

**Commit:**

```
test(signals): add the failing first-loop delivery tests

Red for the lifecycle gate, the delivery function's three withheld paths
and the MECH_POSITION_OPEN seam the D517 constraint turns on. The five
existing broadcast-gate arms are untouched.
```

---

### Step 6: green B, the rule

**6a. `src/booksmart/ai/orchestrator.py`:** insert `get_tracked_signal` **exactly as written in
O4-7**, directly after `get_active_signals`. This is the file's only edit in this plan.

```powershell
Select-String -Path src\booksmart\ai\orchestrator.py -Pattern "def get_active_signals"
```

**6b. `src/booksmart/main.py`:** three edits, in this order. Locate both anchors first:

```powershell
Select-String -Path src\booksmart\main.py -Pattern "def _low_tier_broadcast_suppressed|def _signal_update_broadcast_suppressed"
```

**First**, directly below `_low_tier_broadcast_suppressed`, add `_first_loop_broadcast_suppressed`
exactly as O4-7 writes it:

```python
def _first_loop_broadcast_suppressed(signal: dict, suppress_first_loop: bool) -> bool:
    """True when a first-loop mech re-emission's broadcast should be withheld (D517)."""
    if not suppress_first_loop:
        return False
    return signal.get("reemission_class") == "first"
```

**Second**, directly below that, add `_mark_reemission`. **This is its complete text, imports
included. Do not copy the body out of O4-5 and add the imports yourself:**

```python
async def _mark_reemission(signal: dict, suppress_first_loop: bool) -> None:
    """Stamp the D517 re-emission cohort onto a mech signal, in place."""
    from .signals.reemission import classify_reemission
    from .signals.repository import directive_run_start

    if signal.get("ai_provider") != "mech":
        return
    try:
        signal_ts = datetime.fromisoformat(signal["timestamp"]).astimezone(timezone.utc)
        run_start = await directive_run_start(signal.get("instrument") or "", signal_ts)
        cls, seconds = classify_reemission(signal_ts, run_start)
    except Exception:
        logger.exception("reemission classify failed id=%s", signal.get("id"))
        cls, seconds = "unknown", None
    signal["reemission_class"] = cls
    signal["reemission_seconds_since_flip"] = seconds
    signal["reemission_suppressed"] = _first_loop_broadcast_suppressed(
        signal, suppress_first_loop
    )
```

⚠️ **`datetime`, `timezone` and `logger` are already available at module level and must not be
imported again.** `main.py:11` is `from datetime import date, datetime, time, timedelta, timezone`
and `:20` binds `logger`. The two imports written inside the function are function-local because
**every** `.signals.*` import in `main.py` is, which is the convention step 1a already followed.

⚠️ **`_mark_reemission` is written below `_first_loop_broadcast_suppressed` and calls it.** Both are
module level and the call happens at run time, not at import time, so the file order does not matter
to Python. It is specified so the three predicates read top to bottom in the order a reader meets
them.

**Third**, replace `_signal_update_broadcast_suppressed` **entirely** with the version in O4-7. The
replacement covers the signature and the docstring as well as the body. It is a replacement and not
an insertion: the old three-line body does not survive anywhere in the file.

**6c. `src/booksmart/main.py`: `_persist_and_deliver_live_signal`.** Below is the function's
**complete text after this step**. Step 1a wrote everything else; this step adds the
`await _mark_reemission(...)` line, the first-loop branch, and one word in the docstring's `Returns:`
line. **Compare against what is in the file rather than retyping it**, and if anything other than
those three things differs, step 1 was applied wrongly and that is the thing to fix.

```python
async def _persist_and_deliver_live_signal(
    signal: dict,
    *,
    bot,
    ai_config,
    snapshot,
    slot_at,
) -> str:
    """Persist a live specialist signal and broadcast it unless a gate withholds it.

    Returns:
        "delivered", "withheld_low" or "withheld_first_loop".
    """
    from .signals.repository import save_signal as _save_signal

    signal["specialist_live"] = True
    signal["specialist_cycle_id"] = snapshot.cycle_id
    signal["specialist_panel_id"] = snapshot.panel_id
    signal["specialist_source_killzone"] = snapshot.source_killzone
    signal["specialist_bias_generated_at"] = snapshot.generated_at.isoformat()
    await _mark_reemission(signal, ai_config.suppress_first_loop_delivery)
    try:
        signal_id = await _save_signal(signal)
        logger.info(
            "Specialist live signal persisted: id=%d type=%s slot=%s cycle_id=%s",
            signal_id,
            signal.get("signal_type", ""),
            slot_at.isoformat(),
            snapshot.cycle_id,
        )
    except Exception:
        logger.exception(
            "Failed to persist specialist live signal for slot %s",
            slot_at.isoformat(),
        )

    if signal.get("reemission_suppressed"):
        logger.info(
            "First-loop re-emission id=%s instrument=%s class=%s seconds=%s not broadcast",
            signal.get("id"),
            signal.get("instrument"),
            signal.get("reemission_class"),
            signal.get("reemission_seconds_since_flip"),
        )
        return "withheld_first_loop"
    if _low_tier_broadcast_suppressed(signal, ai_config.broadcast_low_signals):
        logger.info(
            "LOW-tier signal id=%s not broadcast (AI_BROADCAST_LOW_SIGNALS off)",
            signal.get("id"),
        )
        return "withheld_low"
    await bot.broadcast_signal(signal)
    return "delivered"
```

⚠️ **Three placements in that function are decisions rather than formatting, and only ONE of them is
pinned by a test. The other two are written down here because that is the only place they are
recorded at all.**

| placement | why it is where it is | pinned by |
|---|---|---|
| `_mark_reemission` is called **before** the `try:` that saves | `save_signal` writes the whole dict into the JSON `payload` column (P45), so a marker stamped after the save never reaches the row and the entire weekly re-check reads empty | ✅ `test_a_first_loop_signal_is_saved_and_not_sent`, which asserts on the **persisted payload** and not on the return value alone |
| it is called **outside** the `try:` rather than inside it | ⚠️ **nothing observable turns on this today.** `_mark_reemission` catches `Exception` around every statement that can raise (O4-5), and the two statements outside that inner `try:` are a `.get()` comparison and two dict assignments, so it cannot propagate. The placement is defensive against a later edit that removes the inner `try:`: from outside, such an edit costs a classification; from inside, it would skip the save too and cost the signal | ⛔ **nothing.** Do not write a test for it: with `_mark_reemission` unable to raise, any such test would assert on the structure and not on a behaviour |
| the first-loop branch goes **before** the LOW branch | a signal that is both first-loop and LOW is logged and reported as the D517 cohort. This is a reporting choice and no consumer depends on it: the weekly re-check counts the **persisted marker**, and the return string has no production consumer at all, because step 1b's call site discards it | ⛔ **nothing, deliberately.** No step-5 arm is both first-loop and LOW. `test_a_low_tier_later_loop_signal_is_withheld_by_the_low_gate` does **not** cover it: that signal is a `repeat`, so `reemission_suppressed` is `False` and the first-loop branch is not reached under either order |

**6d. `src/booksmart/main.py`, `on_signal_update`:** pass the tracked signal, exactly as O4-7 shows.

**Verify:**

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

Expected: whole suite green, `All checks passed!`.

**Commit:**

```
feat(signals): withhold a first-loop re-emission

Stamp the D517 cohort onto a mech signal before it is saved, withhold
its Telegram broadcast behind AI_SUPPRESS_FIRST_LOOP_DELIVERY, and
withhold its lifecycle pings by reading the tracked dict at ping time
rather than a field on the event, which the publish sites cannot
populate in time.
```

---

### Step 7: mutation pass, no commit

Apply each mutant from O4-13's table to the **shipped code**, run only the test named as its killer,
confirm it fails, then revert with `git checkout -- <file>`.

⚠️ **The fix is committed at this point, so `git checkout --` restores the fix and not an empty
file.** Do not run this pass on an uncommitted change.

```powershell
git log --oneline -1
git status --porcelain
```

Expected before you start and after you finish: a sha, then `git status --porcelain` prints nothing.
**Here a blank second line is the pass, and that is only safe because `git log --oneline -1` above it
cannot legitimately print nothing.** If the sha is missing too, the shell is dead and neither line
means anything.

**7a. Resolve the killer to a pytest node id. Do this per mutant, and do not count by eye.** O4-13's
`killed by` column names arms (`T0 arm 3`, `T3 arm 1`), and an arm is the **nth test function in
definition order** in the file that O4-13's test table gives for that `T`. Read the file off the test
table; do not remember it. Then number the arms mechanically:

```powershell
$env:PYTHONPATH="src"; $i=0
python -m pytest <the file from the T table> --collect-only -q |
  Where-Object { $_ -match '::' } | ForEach-Object { $i++; Write-Output ("arm " + $i + " = " + $_) }
```

Measured on this host 2026-09-09 against `tests/test_broadcast_gates.py`, this prints `arm 1 =` to
`arm 6 =`, one node id per line, in definition order.

⛔ **The count you compare against depends on whether the T table calls that file NEW or EXTEND, and
getting this wrong fires a false STOP. Read this before you read the STOP.** **Read the word `(new)`
or `(extend)` out of O4-13's T table row for the `T` you are on, every time; do not remember which is
which and do not infer it from the file name.** For a **new** file the printed count must equal the
arm count O4-13's table gives for that `T`, because the plan writes every function in it. For an
**extend** the printed count is **the file's pre-existing tests PLUS every arm this plan adds to that
file**, and those arms can come from more than one `T` and from more than one step, so the total is
not the row's own arm count.

**The mutant table cites four `T` entries the T table labels `(extend)`, and they live in three
files. Here is the count each file passes at step 7. These are the pass numbers; do not derive them
again.**

| file | which `T` entries the mutant table cites | pre-existing | this plan adds | count at step 7 |
|---|---|---|---|---|
| `tests/test_broadcast_gates.py` | `T4`, by `M9` and `M9b` | **6** (P101) | **5**, all at step 5a | **11** |
| `tests/ai/test_mech_candidate.py` | `T1` by `M1` and `M1b`, `T1b` by `M8` | **29** | **2** (5c writes one, 5d the other) | **31** |
| `tests/test_specialist_live_runtime.py` | `T9`, by `M8b` | **36** | **4**: three at **step 2** and one at 5e | **40** |

⚠️ **The third row is the one to read twice, because its arithmetic is the least obvious and getting
it wrong is an S5.** Step 2 writes `T5` as **two** functions rather than one
(`test_generate_signal_does_not_carry_the_reemission_rule` and
`test_the_live_loop_delivers_through_exactly_one_seam`) plus `T7` as a third, and step 5e then adds
`T9`. So the file gains four arms across two steps, from three `T` entries, and 36 + 4 = 40. Counting
one arm per `T` gives 39 and fires a false STOP. The three pre-existing figures were measured on this
host 2026-09-09 with the block above, run against each file with nothing applied.

⛔ **Only if the count matches neither the table's number (new) nor the number in the last column
above (extend), STOP (S5).** Then you are about to mutate against a test file that is not the one the
mutant was written for, and every subsequent kill would be measuring the wrong thing.

⚠️ **Rev 5 added the extend clause and got it wrong in a way rev 6 had to widen, so read the shape of
the error rather than the correction.** Rev 4's form said only "if the count does not match what the
table expects, STOP", and T4's table row says five arms, so the first thing this step did on T4 was
trip an S5 whose stated meaning, *this is not the right file*, was false. Rev 5 fixed that by naming
`T4` and asserting it was **the only extend cited**, which is false: `T1`, `T1b` and `T9` are extends
too and their four mutants inherited the original bug, so `M1`, `M1b`, `M8` and `M8b` all took the
new-file branch and fired the same false STOP on 29 and 36. **The generalisation to make is the
label-driven one at the top of this paragraph**, which fixes the class rather than the instance.

🔑 **An ordinal is only ever legal against a NEW file, and no row cites one against an extend.**
Measured on the mutant table as it stands: **eight** rows give an ordinal as their killer, `M2`, `M4`,
`M4b`, `M4c`, `M5`, `M6`, `M7` and `M10`, and every one of them names `T0` or `T3`, both of which are
new files this plan writes whole, so the nth-in-definition-order rule is exact for them. ⚠️ **The two
are written at DIFFERENT steps and this paragraph said "step 3" for both until rev 7, which sends you
to the wrong step for half of them.** `T0` is `tests/signals/test_reemission_repository.py`, written
whole at **step 3b**; `T3` is `tests/test_live_delivery.py`, written whole at **step 5b**. Look for
`T3` under step 3 and you will not find it, and the failure looks like a Red A file you skipped
rather than like a wrong reference here.

**The other rows name a `T` and resolve two different ways. Neither way is an ordinal.**

| rows | what the killer cell gives you | how you resolve it to a node id |
|---|---|---|
| `M9`, `M9b` | `T4` **plus a test name** | use the name; `T4` is an extend and an ordinal there is meaningless |
| `M11` | `T8` **plus a test name** | use the name |
| `M1`, `M1b` | `T1` **alone**, no name | the one function step **5c** writes: `test_a_withheld_first_loop_signal_still_blocks_the_next_slot` |
| `M8` | `T1b` **alone**, no name | the one function step **5d** writes: `test_the_orchestrators_accessor_is_what_withholds_a_lifecycle_ping` |
| `M8b` | `T9` **alone**, no name | the one function step **5e** writes: `test_the_lifecycle_gate_is_wired_to_the_orchestrators_accessor` |

⚠️ **Rev 5 said `M8b`'s `T9` and `M8`'s `T1b` carry a test NAME, and neither cell does.** An
implementer told to "use the name" at either one had no name and no ordinal, and this step offered no
third route; `M1` and `M1b` were in the same position and were not mentioned at all. The last three
rows above close that hole. **Take those names from the sub-step, not from here, if the two ever
disagree**: 5c, 5d and 5e write the function bodies out in full, so they are the source and this table
is a pointer.

⚠️ **Do not re-derive that eight with a grep over the `killed by` column: it returns ELEVEN, and the
three extra are prose rather than citations.** `M8`, `M9` and `M9b` each quote the wrong ordinal
inside the warning that RETRACTS it, so a pattern matching `T<n> arm <n>` scores the retraction as
the thing it retracts. Read the killer identifier only, which is the text before the first ⚠️ in the
cell. Same shape as the rev 4 error one paragraph up, and it was made here first.

⛔ **If you ever add a mutant row against an extend, cite the test NAME, never an ordinal.** That is
the invariant this step exists to protect, and it has now been broken twice: rev 2 wrote `T4 arm 1`
for `M8`, which `M8`'s own row retracts, and rev 4 left the identical citation standing on `M9` one
row below while fixing it on `M8`.

**7b. Apply one mutant, run its killer, read the exit code.**

```powershell
$env:PYTHONPATH="src"; python -m pytest "<the node id from 7a>" -q
Write-Output ("pytest_exit = " + $LASTEXITCODE)
```

⛔ **`$env:PYTHONPATH="src"` is on the command, not set once earlier, and it is the whole of this
step's correctness.** It is process-scoped, and your shell almost certainly starts a fresh
`powershell.exe` per call, so nothing survives from step 6. **Without it the editable install
resolves `booksmart` to a DIFFERENT REPOSITORY** (§0.1, and `AGENTS.md` says the same), the mutant
you just wrote into this worktree's `src/booksmart/...` is never imported, and it has no effect on
the code under test.

🔑 **Read the exit code, never the fact that "something went wrong". They are different answers and
only one of them is a kill.** Measured on this host 2026-09-09:

| what you see | exit | what it means |
|---|---|---|
| `1 failed`, and the failing test is the one you named | **1** | ✅ **KILL.** This is the only passing outcome |
| `1 passed` | 0 | ⛔ **SURVIVING MUTANT. STOP (S5).** Report it with the output; do not weaken the mutant |
| `Interrupted: <k> errors during collection`, or the word `error` in the summary | **2** | ⛔ **NOT A KILL, and nothing was measured.** The module did not import. The usual cause is a missing `PYTHONPATH`; the second is that your mutant is not valid Python. Fix the run and repeat the mutant |
| `ERROR: file or directory not found: <path>`, then `no tests ran in 0.0Ns` | **4** | ⛔ **NOT A KILL, and nothing was measured.** The path does not exist. You are running a step before the step that creates its files, or you mistyped the node id. **Do not read `no tests ran` as a pass** |
| nothing at all | (blank) | ⛔ dead shell (§0.1 item 3). Re-run in the other shell before believing anything |

⚠️ **The FOURTH row is rev 4's RB5 and it was found by running this plan's own blocks, not by reading
them.** Pytest's "file or directory not found" is exit **4**, not 2, and its summary line is `no
tests ran`, which is the friendliest-looking output in the whole table. Measured on this host
2026-09-09 while sweeping the plan's blocks: three of them name test files that a later step creates,
and every one printed `no tests ran` at exit 4. **The two words that matter are `no tests`, and they
are the opposite of a pass.** This table is the authority for every `pytest_exit` line in this plan,
so read four codes here rather than three: 0, 1, 2 and 4.

⚠️ **The third row is the reason this step was rewritten in rev 4, and it is worth understanding
rather than obeying.** Rev 3 said only "confirm it fails" with no command and no expected output. A
missing `PYTHONPATH` produces a **collection error**, which is a non-zero exit that reads exactly
like "the test fails" — so **all seventeen mutants report as killed while nothing was executed**, and
the pass produces a complete-looking mutation record. That is the same false-clean direction as a
`ruff` run without `--no-cache` (§0.1) and a dead shell, both of which this plan defends against
elsewhere; step 7 was the one place the defence was missing.

**7c. Revert, and prove the revert.**

```powershell
git checkout -- <the file you mutated>
Write-Output ("dirty_files = " + @(git status --porcelain).Count)
```

Expected `dirty_files = 0` before the next mutant. A non-zero count means a mutant is still in the
tree and every later result is measured against corrupted code.

Record the outcome as a `## Mutation record` table appended to this file: mutant id, the file and
line mutated, **the node id you ran**, the `pytest_exit` value, the test that failed, and its
assertion message. ⛔ **A surviving mutant is a STOP.** Do not weaken the mutant; report it with the
test output. **Seventeen rows, one per mutant in O4-13's table, counted rather than remembered.**

---

### Step 8. The analysis scripts.

**8a. `scripts/sql/signal_directive_lag.sql`.** ⚠️ **Replace the whole file with the text below
rather than patching four places.** The `s` CTE does not currently select `payload`, so every
described edit that reaches into the payload would fail to compile; the new `s` CTE lifts the three
payload expressions into named columns and the outer query reads those. Four things change and they
are all in O4-3 and O4-10: the measurement instant becomes the signal's own timestamp, both joins
become LEFT, and three columns are added.

```sql
-- Minutes from the directive flip a mech signal sits under to the signal itself.
--
-- A flip is the first directive of a run of one bias for one instrument, taken
-- over booksmart_data.staging_mech_directives. Each signal is attached to the
-- most recent directive at or before it, and reports that run's start.
--
-- Used by scripts/reemission_split.py to test whether the cluster head is in
-- fact the first loop after a flip, which is the predicate the proposed rule
-- names and is not the predicate the first/repeat split partitions on.
--
-- Both sides measure from the signal's own payload timestamp, coalescing to
-- generated_at, so this and the in-process rule read the same instant. The
-- joins are LEFT so a signal with no attachable directive is reported with a
-- null run_start rather than dropped. See plan O4-3 and O4-10.
COPY (
    WITH d AS (
        SELECT instrument,
               generated_at,
               bias,
               LAG(bias) OVER (PARTITION BY instrument ORDER BY generated_at) AS prev_bias
        FROM booksmart_data.staging_mech_directives
        WHERE generated_at >= '2026-08-01'
    ),
    marked AS (
        SELECT *,
               SUM(CASE WHEN bias IS DISTINCT FROM prev_bias THEN 1 ELSE 0 END)
                   OVER (PARTITION BY instrument ORDER BY generated_at) AS run_id
        FROM d
    ),
    runs AS (
        SELECT instrument, run_id, bias, MIN(generated_at) AS run_start
        FROM marked
        GROUP BY 1, 2, 3
    ),
    s AS (
        SELECT id,
               instrument,
               signal_type,
               generated_at,
               COALESCE((payload->>'timestamp')::timestamptz, generated_at) AS signal_at,
               payload->>'reemission_class' AS rule_class,
               (payload->>'reemission_suppressed')::boolean AS rule_suppressed
        FROM booksmart_data.signals
        WHERE payload->>'ai_provider' = 'mech' AND payload ? 'entry_price'
    )
    SELECT s.id,
           s.instrument,
           s.signal_type,
           m.bias AS directive_bias,
           r.run_start,
           ROUND((EXTRACT(EPOCH FROM (s.signal_at - r.run_start)) / 60)::numeric, 1)
               AS mins_since_flip,
           EXTRACT(EPOCH FROM (s.signal_at - r.run_start)) AS seconds_since_flip,
           s.rule_class,
           s.rule_suppressed
    FROM s
    LEFT JOIN LATERAL (
        SELECT bias, run_id
        FROM marked m
        WHERE m.instrument = s.instrument AND m.generated_at <= s.signal_at
        ORDER BY m.generated_at DESC
        LIMIT 1
    ) m ON TRUE
    LEFT JOIN runs r ON r.instrument = s.instrument AND r.run_id = m.run_id
    ORDER BY s.generated_at
) TO STDOUT WITH CSV HEADER
```

⚠️ **One thing to know about `(payload->>'timestamp')::timestamptz`.** The payload timestamp is
written by `datetime.now(timezone.utc).isoformat()`, so it carries a `+00:00` offset and the cast is
exact. If a row were ever stored without an offset, the cast would read it in the session time zone
instead. **The verify below catches that**, because a shifted `signal_at` can attach a signal to a
different directive row, which moves `run_start`, which the diff reports.

**8b. `scripts/reemission_split.py`**, two edits.

```powershell
Select-String -Path scripts\reemission_split.py -Pattern "FIRST_LOOP_MINUTES|def main"
```

**First**, add the second constant and the agreement function directly below
`FIRST_LOOP_MINUTES` and its docstring:

```python
FIRST_LOOP_SECONDS = 660.0
"""The deployed rule's bound (plan O4-2). Reported beside FIRST_LOOP_MINUTES,
never in place of it."""


def rule_agreement(rows: list[dict]) -> str:
    """Compare the deployed rule's stored class against this SQL's bound.

    A disagreement needs BOTH sides to have resolved to a real class. Where
    either side is unknown the pair is unresolvable, which is a different fact
    about a different thing, so it is counted on its own line and never folded
    into the disagreement count that step 13 expects to be zero.
    """
    classified = [r for r in rows if r.get("rule_class")]
    disagree = []
    rule_unknown = []
    sql_unknown = []
    for row in classified:
        stored = row["rule_class"]
        secs = row.get("seconds_since_flip") or ""
        derived = "unknown" if not secs else (
            "first" if float(secs) < FIRST_LOOP_SECONDS else "repeat"
        )
        if stored == "unknown":
            rule_unknown.append(row["id"])
            continue
        if derived == "unknown":
            sql_unknown.append(row["id"])
            continue
        if derived != stored:
            disagree.append((row["id"], stored, derived, secs))
    comparable = len(classified) - len(rule_unknown) - len(sql_unknown)
    withheld = [r for r in classified if r.get("rule_suppressed") in ("t", "true", "True")]
    band = [
        r
        for r in rows
        if r.get("seconds_since_flip")
        and 603.0 <= float(r["seconds_since_flip"]) < FIRST_LOOP_SECONDS
    ]
    lines = [
        "### Rule agreement",
        "",
        f"- rows carrying a rule class: {len(classified)}",
        f"- both sides resolved, so comparable: {comparable}",
        f"- disagreements with the {FIRST_LOOP_SECONDS:.0f} s bound: {len(disagree)}",
        f"- unresolvable, the rule stored unknown: {len(rule_unknown)}",
        f"- unresolvable, the sql had no seconds_since_flip: {len(sql_unknown)}",
        f"- withheld: {len(withheld)}",
        f"- rows in [603.0, {FIRST_LOOP_SECONDS:.0f}): {len(band)}",
    ]
    for sid, stored, derived, secs in disagree:
        lines.append(f"  - id {sid}: rule says {stored}, sql says {derived} at {secs} s")
    return "\n".join(lines)
```

⚠️ **The two `continue` branches are adjudication item 10's other half and rev 2 had neither.**
Rev 2 compared `derived != row["rule_class"]` over every classified row, so a row the rule stored as
`unknown` scored as a disagreement against whatever the SQL derived, and a row the SQL could not
attach scored as a disagreement against whatever the rule stored. **Both are expected on healthy
data.** The rule fails open to `unknown` whenever `directive_run_start` returns `None`, which O4-4
requires it to do on a filled scan, and the SQL leaves `seconds_since_flip` empty for a signal it
cannot attach, which is the whole reason step 8 moved it to LEFT joins. So step 13's stated
expectation of **zero** disagreements was unreachable from the first `unknown` row onward, and S15
would have fired on a correctly working rule.

🔑 **The counts are split three ways rather than two because they mean three different things.**
`disagreements` is a claim that the rule and the SQL classify the same row differently, and it must
be zero. `unresolvable, the rule stored unknown` is the rule's fail-open rate, which S10 and step
12's criterion 3 already watch for the all-`unknown` collapse. `unresolvable, the sql had no
seconds_since_flip` counts signals with no directive to attach to, which is a property of the
directive history and not of this rule at all. Folding any of them together loses the ability to say
which one moved.

**Second**, collect the raw rows and print the block in `main()`. Locate the region by its text
rather than by counting lines:

```powershell
Select-String -Path scripts\reemission_split.py -Pattern "lag: dict\[int, float\] = \{\}|if args.lag_path:|print\(report\("
```

⚠️ **Rev 2 called this "the four-line loader" and it is not four lines.** Expect three hits, at
`:866`, `:867` and `:872`. **Replace all seven lines from the first hit through the third
inclusive**, which is the `lag` declaration, the five-line `if args.lag_path:` block, and the
`print(report(...))` that follows it. Everything above `:866` in `main()` is untouched, and so is
the `if __name__ == "__main__":` below.

Replace those seven lines with:

```python
    lag: dict[int, float] = {}
    verdicts: list[dict] = []
    if args.lag_path:
        with open(args.lag_path, encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                verdicts.append(row)
                if row.get("mins_since_flip"):
                    lag[int(row["id"])] = float(row["mins_since_flip"])
    print(report(pool, args.since, args.scores, lag))
    if verdicts:
        print()
        print(rule_agreement(verdicts))
```

Note that `psql` writes booleans as `t` and `f` in CSV, which is why `rule_suppressed` is compared
against strings rather than coerced with `bool()`. `bool("f")` is `True`, and that would report
every classified row as withheld.

⛔ **`FIRST_LOOP_MINUTES = 10.0` and the split it drives do not change** (R14). That constant
reproduces the published D517 analysis, and the `lag` dict it feeds is untouched above.

**Verify:**

```powershell
git log --oneline -1
docker compose --env-file .env.prod -p booksmart cp scripts/sql/signal_directive_lag.sql timescaledb:/tmp/lag2.sql
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -f /tmp/lag2.sql > "$env:TEMP\lag-after.csv"
$before = Import-Csv "$env:TEMP\lag-before.csv"
$after  = Import-Csv "$env:TEMP\lag-after.csv"
$map = @{}; $before | ForEach-Object { $map[$_.id] = $_.run_start }
$shared  = @($after | Where-Object { $map.ContainsKey($_.id) })
$added   = @($after | Where-Object { -not $map.ContainsKey($_.id) })
$changed = @($shared | Where-Object { $map[$_.id] -ne $_.run_start })
Write-Output ("rows_before = " + @($before).Count)
Write-Output ("rows_after = " + @($after).Count)
Write-Output ("shared_ids = " + $shared.Count)
Write-Output ("added_ids = " + $added.Count)
Write-Output ("run_start_changed = " + $changed.Count)
$changed | ForEach-Object { "  id={0}  before={1}  after={2}" -f $_.id, $map[$_.id], $_.run_start }
$cols = @($after[0].PSObject.Properties.Name)
Write-Output ("after_columns = " + ($cols -join ','))
Write-Output ("has_seconds_since_flip = " + ($cols -contains 'seconds_since_flip'))
Write-Output ("has_rule_class = " + ($cols -contains 'rule_class'))
Write-Output ("rule_class_present = " + @($after | Where-Object { $null -ne $_.rule_class -and $_.rule_class -ne '' }).Count)
$band = @($after | Where-Object {
    $null -ne $_.seconds_since_flip -and
    $_.seconds_since_flip -ne '' -and
    [double]$_.seconds_since_flip -ge 603.0 -and
    [double]$_.seconds_since_flip -lt 660.0
})
Write-Output ("falsifier_band_rows = " + $band.Count)
$band | ForEach-Object { "  id={0}  instrument={1}  seconds_since_flip={2}" -f $_.id, $_.instrument, $_.seconds_since_flip }
```

Expected:

| line | expected | why |
|---|---|---|
| `rows_before` | at least 176 | the same number step 0b printed |
| `rows_after` | **greater than or equal to** `rows_before` | the new SQL's LEFT joins can only add rows, never drop them |
| `shared_ids` | equal to `rows_before` | every id the old SQL attached is still attached |
| `added_ids` | `rows_after` minus `rows_before` | the signals the old INNER joins silently dropped. **A non-zero value here is the change working**, not a fault |
| `after_columns` | must contain `seconds_since_flip` and `rule_class` | 8a's rewrite is what adds them. See the warning below |
| `has_seconds_since_flip` | **`True`** | ⛔ if `False`, 8a did not take. **Do not read the two counts below**; they are meaningless and one of them reads as a pass |
| `has_rule_class` | **`True`** | same |
| `run_start_changed` | **`0`**, with no ids listed under it | ⛔ **STOP S6** if it is not 0 |
| `rule_class_present` | **`0`** | nothing is deployed yet, so no row can carry a rule verdict |
| `falsifier_band_rows` | **`0`**, with no ids listed under it | ⛔ **STOP S1**, arriving late |

⛔ **The two `has_` lines and the two `$null -ne` guards are rev 4's RB6, and it was found by running
this block against a tree where 8a had not been applied yet.** In PowerShell, reading a property that
does not exist on a `PSCustomObject` returns `$null`, and **`$null -ne ''` is `$true`**. So on a CSV
missing these two columns, rev 3's form of this block scored **every row as carrying a rule verdict**
and then reported the falsifier as clean. Measured on this host 2026-09-09 against the unmodified
SQL, whose six columns are `id,instrument,signal_type,directive_bias,run_start,mins_since_flip`:

| line | rev 3's form printed | truth |
|---|---|---|
| `rule_class_present` | **192** against an expected 0 | the column does not exist; nothing carries a verdict |
| `falsifier_band_rows` | **0**, the PASS value | the column does not exist; `[double]$null` is `0.0`, which fails `>= 603`, so the band empties by accident |

🔑 **The second row is the dangerous one and it is why this is a finding rather than a note.**
`falsifier_band_rows` is success criterion 3's falsifier. Its pass is `0`, and a missing column
produces `0`, so **the one gate that can refuse the whole task reports clean when it is measuring
nothing at all.** That is the same false-clean direction as ruff without `--no-cache` and as a dead
shell, both of which this plan defends against elsewhere.

⚠️ **And this is the SAME defect as adjudication item 10, one line below the line that fixed it.**
Item 10 replaced `$map[$_.id] -ne $_.run_start` with a `ContainsKey` test for exactly this reason: a
hashtable miss returns `$null` and `$null -ne '<anything>'` is `$true`. Rev 2 fixed the hashtable
lookup and left the two property reads directly beneath it. **Whenever you compare a PowerShell
property or lookup against `''`, ask what an absent one returns first.**

⚠️ **`$changed` is computed over `$shared` and not over `$after`, and that is the whole of
adjudication item 10.** Rev 2 compared `$map[$_.id] -ne $_.run_start` across every row of `$after`.
A hashtable lookup on a key it does not hold returns `$null`, and `$null -ne '2026-08-14 09:10:00'`
is `$true`, so **every LEFT-join-added row scored as a changed classification**. The step's whole
purpose is to add those rows, so the check was guaranteed to fire STOP S6 on a successful change,
and the implementer would have been told to stop by the one gate that proves the work is correct.
`ContainsKey` splits the two populations; `added_ids` counts the rows rev 2 was miscounting, and
counting them is the point rather than a concession.

The `falsifier_band_rows` line is **success criterion 3's falsifier run exactly**, now that
`seconds_since_flip` exists. Step 0c ran the same check approximately, over minutes; this is the
precise form and the two must agree.

⚠️ **Every count here is `@( ... ).Count` printed behind a label, for the reason step 0c gives in
full**: on Windows PowerShell 5.1 an unwrapped `.Count` over exactly one `PSCustomObject` prints an
empty line, and the single-row case is the likeliest way each of these gates first goes non-zero. Do
not unwrap them, and do not drop the labels.

⛔ **A non-zero `run_start_changed` is a STOP** (S6). The ids print under it with both values; hand
those over. It means the timestamp change moved a classification, which O4-3 says it should not.
**`added_ids` being non-zero is not this stop and must not be reported as one.**

⛔ **A non-zero `falsifier_band_rows` is the same STOP as S1**, arriving late. It means 660 s and
603 s classify different rows after all. Report the count and the ids; do not choose a bound.

**Commit:**

```
feat(scripts): read the rule verdict beside the sql

Both sides now measure from the signal's own timestamp, the joins are
left joins so an unattachable signal is reported rather than dropped,
and the weekly split prints the rule's own class against the sql's. The
published FIRST_LOOP_MINUTES split is unchanged.
```

---

### Step 9: full gates

```powershell
git log --oneline -1
$env:PYTHONPATH="src"; python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
python scripts/vale_changed.py
```

Expected, in order: a sha and a subject; `NNNN passed` with **no failures and the same or a higher
count than step 0a**, the increase being this plan's new tests and nothing else; `All checks
passed!`; and from `vale_changed.py` one line of the form
`vale_changed: 0 on changed lines, <n> suppressed as pre-existing, across <n> file(s)`, whose **first
number must be 0**. It exits 1 when that number is not 0, and prints each kept alert above the
summary.

Two other answers are normal and neither is a failure: `vale_changed: no changed Markdown lines`
when this branch touched no `.md`, which is the case for every step before this one; and exit 2 with
a message that `vale` is not on PATH, which is an install to do rather than a plan defect
(`npm i -g @vvago/vale`, then copy `vale.exe` up out of `node_modules`, and run it **from
PowerShell**, because Git Bash will not resolve it). ⚠️ **Never run bare `vale`.** The wrapper is
forward-only and scores only the lines this branch added; bare Vale lints whole files and returns
every legacy alert in every document you touched. Measured on one commit's file set: bare Vale 196,
the wrapper 3.

⚠️ **Paste all four outputs into this file's STATUS `DONE` line.** ⚠️ **`ruff` clean is empty
output and so is a dead shell**, which is why `git log --oneline -1` leads: an empty answer there is
impossible, so an empty answer proves the shell is not running anything. The same trap applies to
Vale: a clean wrapper run is nearly empty too.

⚠️ **`scripts/comment_budget.py` and `scripts/test_hygiene.py` run off the pre-commit hook**, so a
refusal appears when you commit, not here. If the hook refuses:

- **comment budget**: a comment block over 3 consecutive lines or a docstring over 15. Shorten it, or
  move the content to the `Dnnn` row in step 10, which is where a record belongs.
- **test hygiene**: an added test line with a nonzero literal `sleep()`, or an `assert` reading
  another object's `_private` attribute. Assert through the seam instead.

**No commit of its own**; this step's output goes into step 10's commit.

---

### Step 10. Record the decision.

Allocate the next `Dnnn` by reading `docs/work-inventory.md` for the highest existing number,
**immediately before the edit and nowhere else**:

```powershell
$n = Select-String -Path docs\work-inventory.md -Pattern '\*\*D(\d+)\*\*' -AllMatches |
     ForEach-Object { $_.Matches } | ForEach-Object { [int]$_.Groups[1].Value }
Write-Output ("d_mentions = " + $n.Count)
Write-Output ("highest_existing = " + ($n | Measure-Object -Maximum).Maximum)
```

Expected: `d_mentions` in the high hundreds and `highest_existing` at least **549**, which is what
this file held on 2026-09-09. **Take the next number after `highest_existing`.** Two lines that are
not decoration: if `d_mentions` comes back empty or `0` the shell is dead or the path is wrong, and
`highest_existing` is then blank rather than low, which is the STOP; and the number only ever goes
up, so a `highest_existing` **below** 549 means you are not reading the file this plan means.

⚠️ **Do NOT take the tail of the matches, which is what rev 3 told you to do and is why this step
was rewritten.** Rev 3's command was
`Select-String ... -Pattern '\*\*D\d+\*\*' | Select-Object -Last 5`, and `-Last 5` takes the last
five matches in **file position**, not the five highest numbers. Measured on this file 2026-09-09,
it returns `D453, D117, D119, D120, D126`, so the highest number visible to you is **453** and you
allocate **D454**. `**D454**` already exists, at `docs/work-inventory.md:483`.

🔑 **The mechanism, so the fix is not folklore: in this file position and magnitude are unrelated.**
It is about 3,435 lines, the allocator table ends near `:576`, and everything after it is narrative
that **cites** older decisions. So the last five `**Dnnn**` occurrences sit roughly 2,450 lines past
the last allocation and are citations. ⛔ **A collision here is not recoverable.** `AGENTS.md` is
explicit that renumbering a shipped decision breaks every reference to it, so the duplicates already
in that file "are a known defect in the record, not a cleanup task". This step would have
manufactured one by instruction.

The row carries: all **fifteen** decisions in a paragraph each (O4-1 through O4-13, plus O4-6b and
O4-8b), **including the rejected alternatives and all sixteen R-rows**, D517 named as the adoption
this implements, the four rulings recorded as decisions the planner recommended and the operator
ratified (D298: they are not the operator's choices), and the check named as the first weekly signal
review after deploy.

Commit path-scoped, together with this plan file.

```powershell
git log --oneline -1
git log -1 --stat
```

Expected: only `docs/work-inventory.md` and `tasks/o4-reemission-split-plan.md`.

```
docs(inventory): record the o4 re-emission split rule

Dnnn covers the fifteen O4 decisions, the sixteen reasons for not doing
work, and the four rulings the planner recommended. The check is the
first weekly signal review after the deploy.
```

---

### Step 10b: hand back, and the implementer stops here

⛔ **THE IMPLEMENTER STOPS HERE. Steps 0 to 10 are yours. Steps 11, 12 and 13 are NOT, and step 10b
is where the work changes hands.** Do not run `scripts/deploy.ps1`. Do not merge your own branch. Do not run the
post-deploy queries. Stopping here is the successful end of this task, not an incomplete one.

**Where the work is.** You are in your own git worktree on your own branch, not in the primary
working tree, because two other sessions commit to that tree with no branches and a shared tree
cannot hold a half-applied fourteen-step change. Print what you are handing over, and print it from
inside the worktree:

```powershell
git rev-parse --abbrev-ref HEAD
git rev-parse --show-toplevel
git log --oneline main..HEAD
git status --porcelain
```

Expected: the branch name; the worktree path, which is **not** the primary tree's path; **eight
commit lines**, in step order, whose subjects are the eight written out in §4 and checked together
by §0.7; and **empty** output from `git status --porcelain`. ⚠️ **Eight, not eleven: steps 0, 7 and
9 write no commit of their own**, step 0 being a gate, step 7 a mutation pass that reverts
everything it applies, and step 9's four gate outputs riding into step 10's commit. So the commits
are steps 1, 2, 3, 4, 5, 6, 8, and 10. ⚠️ **A non-empty `git status` is the one
result here that must not be tidied away.** It means a step's edit was never committed, so the
branch does not contain the work the shas claim. Report it with the file list rather than committing
it now, because which step it belonged to decides whether the commit order still tells the truth.

**What your report must carry**, because none of it can be re-derived once your context is gone:

| what | why it cannot be recovered later |
|---|---|
| the branch name and the worktree path | the orchestrating session is in a different tree and cannot see either |
| the eight shas in step order | the commit order **is** the red-before-green evidence (§0), and a rebase would destroy it |
| step 0c's falsifier count, and step 8's | both are STOP gates that passed; the numbers are the record that they ran |
| step 7's mutation record | seventeen mutants, each applied, killed, and reverted. §0 requires the table |
| the `Dnnn` you allocated at step 10 | it was taken from a shared counter, and an unreported number is one nobody can cite |
| any command that was refused, and how many times | a refusal is retryable and the attempt count is the finding (§0.6) |

**Who runs the rest.** The orchestrating session, from `main` in the primary working tree: it merges
your branch, then runs step 11 and step 12. **Step 13 is neither of you.** It is the weekly signal
review (D506), which runs on the first weekend after the deploy, and it is listed as a step here
only because this rule's calibration check has to happen inside it rather than beside it. Nobody
runs step 13 on the day of the deploy, and its "expected" numbers are not a gate on step 12.

---

### Step 11: deploy

⚠️ **Not the implementer's step.** Step 10b hands over first.

**11a. Pre-deploy, three reads and none of them optional:**

```powershell
$envWrite = (Get-Item .env.prod).LastWriteTimeUtc
Write-Output ("env_prod_written = " + $envWrite.ToString("o"))
$created = [datetime]::Parse((docker inspect booksmart-booksmart-1 --format '{{.Created}}')).ToUniversalTime()
Write-Output ("container_created = " + $created.ToString("o"))
Write-Output ("container_started = " + (docker inspect booksmart-booksmart-1 --format '{{.State.StartedAt}}'))
Write-Output ("image_created = " + (docker image inspect booksmart-booksmart --format '{{.Created}}'))
Write-Output ("env_prod_is_older_than_container = " + ($envWrite -lt $created))
```

⚠️ **Write the first line as `$envWrite = ...` and print it with `.ToString("o")`, which is rev 4's
RB7.** A bare `(Get-Item .env.prod).LastWriteTimeUtc` at the head of a block is not a timestamp on
this host: PowerShell 5.1 formats the first `DateTime` in a pipeline as a **14-line property table**
(`Date`, `Day`, `DayOfWeek`, `DayOfYear`, `Hour`, `Kind`, ... `DateTime`), so the answer the whole
step turns on arrives buried in a wall of fields with no label, and the two `docker` stamps that
follow it are bare ISO strings in a different format again. Measured here 2026-09-09. The comparison
is then done by eye across three incompatible renderings, under deploy pressure. The
`env_prod_is_older_than_container` line does it in code instead and prints `True` or `False`.

Expected: four labelled timestamps, then `env_prod_is_older_than_container`, and the check is a
comparison rather than a value, so read them in this order. ⛔ **On this stack it prints `False`
today, and that is the KNOWN state, not a surprise: read the ⛔ box below before you treat it as a
stop.** Measured here 2026-09-09, running this block verbatim: `env_prod_written` is
`2026-09-08T20:02:37Z` against `container_created` `2026-09-07T06:29:11Z`, so `False`. **1.** the
clean case is `.env.prod`'s write time being **earlier** than the container's `Created`; this stack
is not in the clean case and the box below says what is staged and why it is benign. **2.**
`Created` and `StartedAt` are two different answers and the gap between them matters: a container
started long after it was created has been restarted, which activates `config/` and `skills/` while
leaving the create-time environment untouched. **3.** the image's `Created` says which side of the
last rebuild the running code is on, and it is what the commit count below is measured against.

⛔ **None of the three may come back empty.** All three are `docker`/filesystem reads that must
print something, so an empty answer is the dead-shell fault and not a result: re-run it in the other
shell before reading anything into it.

The D340 discriminator: if `.env.prod`'s write time is **earlier** than every container's `Created`
for the services that declare `env_file`, nothing is staged and the recreate fires no unrelated
edit. ⚠️ **Run it only over services that declare `env_file`.** `timescaledb` and `nats` do not, so
they are guaranteed to look staged and are a false positive by construction. ⚠️ **If the write time
is LATER, stop and diff before deploying**: something is staged, it is not yours, and it fires in
full on the recreate this step is about to perform. Names only, never values.

⛔ **AS OF 2026-09-09 THE WRITE TIME IS LATER, SO THE CHEAP DISCRIMINATOR DOES NOT CLEAR THIS STACK,
AND THE FULL DIFF HAS ALREADY BEEN RUN. Read this before you re-derive it.** `.env.prod` was written
`2026-09-08T20:02:37Z`; the five containers whose services declare `env_file` were created
`2026-09-07T06:29:10Z` to `:11Z`. So something IS staged and step 11's recreate will fire it. The
refuting query is the name-and-fingerprint comparison D340 prescribes, over those five services only,
with the compose `$$` collapse applied and every hit cleared against the service's own `environment:`
block. Run on this host 2026-09-09 over 82 keys, names and booleans only:

| result | value |
|---|---|
| keys absent from every container | **1**, `JOURNAL_SERVER_TIMEZONE` |
| keys whose fingerprint differs and is NOT pinned by compose | **0** on all five services |
| keys whose fingerprint differs and IS pinned by compose | 6, 6, 6, 6 and 4 — `DATABASE_URL`, `NATS_URL`, `WS_AUTH_ENABLED`, `WS_AUTH_SECRET`, `WS_AUTH_PASSPHRASE_HASH` and the three `*_TELEGRAM_BOT_TOKEN` keys, all permanent by design |

✅ **So exactly one key is staged, it is an ADDITION rather than a change, and it is benign.**
`JOURNAL_SERVER_TIMEZONE=Europe/Athens` is the MT5 trade-journal work (D536) from another session,
read only by `src/booksmart/journal/`, and it changes nothing this plan touches. It lands on this
deploy. Two other sessions reached the same answer independently and recorded it, at
`tasks/stack-down-2026-09-09.md:52-60` and `tasks/gc-oi-dark-2026-09-08.md:202`; that file's own
ruling is "it is benign and additive, so there is no reason to force a recreate for it; it lands on
the next deploy."

⚠️ **Re-run the comparison at step 11 anyway rather than quoting this table.** Three sessions share
this working tree and any of them can append another key between now and the deploy, which is exactly
how this one arrived. **The table saves you neither half of the work.** The measurement is stale by
construction, for the reason just given; the derivation is absent, because this plan pastes no command
for it, which is what the ⛔ below says. What the table gives you is the **answer to expect**, so that
a result differing from it is a signal to stop rather than a number to interpret under deploy
pressure. ⚠️ **Rev 5 wrote "what the table saves you is the measurement" here, and it contradicted the
sentence one clause earlier.** Rev 4's form said the opposite and was equally wrong; both halves have
to be redone.

⛔ **This plan gives NO command for that comparison, and it is the only instruction in the file with
no block behind it. Write it from AGENTS.md's D340 bullet before you run anything.** That bullet is
the authority and it carries all four clauses, each of which produces a false answer if dropped:
run the cheap discriminator first (`.env.prod` mtime against each container's `Created`, which
settles the whole question with no diff at all when the file is older); filter to the services that
**declare** `env_file`, because `timescaledb` and `nats` do not and are false positives by
construction; collapse `$$` to `$` on the file side before comparing, because compose stores a `$`
escaped and delivers it collapsed; and clear every remaining hit against the service's own
`environment:` block, which beats `env_file` and makes its disagreement permanent rather than staged.
Compare by **SHA-256 fingerprint** and print names, counts and hashes, never a value.

⛔ **The improvisation this invites is `docker compose config`, and it is the worst command you could
reach for here.** It inlines every `env_file` value into what it prints, so it puts the whole of
`.env.prod` into your transcript, and a sweep of 940 session transcripts found two that already hold
a complete production render. §0.5 now names it. ⚠️ **Rev 5 wrote this paragraph and the one above it,
on a reviewer finding.** Rev 4 said "re-run the comparison", gave no command for it, and had the
saved half backwards: `Select-String 'sha256|Get-FileHash|fingerprint'` over the whole plan returned
zero, so the derivation was the half that was missing.

Then derive the deploy manifest with the Dockerfile-derived path list from AGENTS.md, not a
transcribed one, and read it beside the mounted-payload clocks: this rule ships in `src/` and
therefore only by rebuild (P85), but the same recreate activates anything already sitting in
`config/`, `skills/`, `deploy/Caddyfile` or `.env.prod`.

**11b.** `.\scripts\deploy.ps1`

⚠️ **A refusal is a retryable event, not a fact about the command.** The same command has been
refused and then permitted with nothing changed in between. Retry, **count the attempts, and report
the count**. Do not build a theory of which commands get refused.

**Verify:**

```powershell
foreach ($c in @("booksmart-booksmart-1","booksmart-booksmart-es-1","booksmart-booksmart-nq-1")) {
  Write-Output ($c + " = " + (docker inspect $c --format '{{.Created}}|{{.State.Status}}'))
}
Write-Output ("suppress_env_lines = " + @((docker inspect booksmart-booksmart-1 | ConvertFrom-Json).Config.Env |
  Where-Object { $_ -like 'AI_SUPPRESS_FIRST_LOOP*' }).Count)
```

Expected: **three** labelled lines, each with a `Created` stamp from the last few minutes and
`running`; then exactly `suppress_env_lines = 0`, which means nothing set the variable and the
default `True` is in force. `suppress_env_lines = 1` means something set it in `.env.prod` and the
rule may be off — read the name only, never the value, per the secrets rule.

⛔ **A BLANK line where `suppress_env_lines` should be is a FAILURE, not a pass.** This is the
correction rev 4 made to this step and it is the reason the block looks the way it does. Rev 3 ran
the bare `Where-Object` pipeline, whose pass was **empty output** — so a dead shell, a renamed
container, `docker` not running, or one typo in the wildcard all printed exactly nothing, and every
one of them read as *the default `True` is in force*. That is the deploy check for a rule that
decides what a trader receives, failing in the direction that says the rule is ON when the deploy may
have turned it OFF. The labelled `@( ).Count` makes the count print whatever it is, so silence can
only mean the shell. §0.4 rule 6 requires this everywhere, and §0.1 item 3 is the general case.

⚠️ **Rev 3 also promised "a fresh `Created` on all three product containers" from a command that
inspected ONE.** The `foreach` above is the plan's own idiom from §5.4 route 1 check 4, which had it
right; this step is now consistent with it.

---

### Step 12: post-deploy check

After the first directive flip on any product:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A -F"|" -c "SELECT id, instrument, signal_code, generated_at, payload->>'reemission_class' AS class, payload->>'reemission_suppressed' AS withheld, payload->>'reemission_seconds_since_flip' AS secs FROM booksmart_data.signals WHERE payload ? 'reemission_class' ORDER BY generated_at DESC LIMIT 20;"
```

Four criteria, and the third is the one adjudication item 6 added:

1. A `first` row carries `withheld = t`, and the signals thread has **no** message for its
   `signal_code`.
2. A `repeat` row carries `withheld = f`, and the thread **does** have its message.
3. **The `class` column is not `unknown` on every row.** An all-`unknown` result means
   `directive_run_start` is returning `None` in production, which reads as "the rule is running" and
   is in fact the rule doing nothing at all. This is the failure that would otherwise be invisible.
4. The log carries the withheld line:

```powershell
$log = @(docker compose -p booksmart logs --tail 400 booksmart)
Write-Output ("log_lines_read = " + $log.Count)
Write-Output ("newest_line = " + $log[-1])
$hits = @($log | Select-String "First-loop re-emission")
Write-Output ("first_loop_log_lines = " + $hits.Count)
$hits | ForEach-Object { Write-Output ("  " + $_.Line) }
```

Expected: `log_lines_read` greater than 0, a `newest_line` whose timestamp is near now, and
`first_loop_log_lines` of **1 or more** with the matching lines printed under it.

⚠️ **Start at `--tail 400` and check the newest timestamp is near now before widening.** Asking for
more lines than the current log file holds silently returns only the rotated file. `newest_line` is
what makes that check possible without a second command.

⛔ **`log_lines_read` is rev 4's RB3 and it is not decoration: without it, "the rule never fired" and
"the pipe returned nothing" are the same output.** Measured on this host 2026-09-09, the bare
`Select-String` form of this line returned **empty**, and the only way to tell which of the two had
happened was to run the pipeline again without the filter, which returned **400 lines**. That second
run is now the first line of the block. A `docker compose logs --tail 400` on a running service
cannot legitimately return zero lines, so it is an impossible-empty check in AGENTS.md's sense; read
it before anything under it. **Here a zero `first_loop_log_lines` is the FAILURE**, which is the
opposite of §5.4 route 1 check 4, where the same zero is the pass. Do not carry a habit between them.

⛔ **A `first` row with a thread message, a `repeat` row without one, or an all-`unknown` column is a
defect and `diagnose` binds**: Phase 0 is one grep over `tasks/` and `docs/` for the symptom's own
identifier before any theory is formed.

---

### Step 13: weekly re-check

In the next weekly signal review (D506), run `scripts/reemission_split.py` over the post-deploy rows
and report the rule-agreement block:

- disagreements between `rule_class` and the SQL (**expected 0 over the rows this count can see**;
  this is the re-run of P70).
  ⚠️ **Read the `disagreements` line and nothing else for this.** It counts only rows where both
  sides resolved to a real class. The two `unresolvable` lines under it are expected to be non-zero
  and are **not** disagreements; folding them in is what made rev 2's expectation of zero
  unreachable, and S15 says the same.
  ⚠️ **The qualifier on that zero is load-bearing, and it is why this bullet no longer reads
  "expected 0" flat.** The zero is an expectation about **agreement**, and it says nothing about
  **coverage**. How many rows the rule can classify at all depends on how often `directive_run_start`
  raises or `bd_ready()` is false at emission time, and **nothing measures that before deploy**:
  every number in §2 comes off a 176-row population the rule never ran against. So the mechanism
  behind O4-4 is certain and its blast radius is not. **The first real read of the coverage is step
  12's `class` column**, on the first post-deploy mech signal, and the standing instrument is the
  `unknown` count in the next bullet, not this one. A run that reports **0 disagreements over 0
  comparable rows** satisfies this bullet exactly and means the rule classified nothing, which is
  criterion 3's failure at step 12 and STOP **S10**. Read the two bullets together or the zero is
  unfalsifiable;
- the `unresolvable, the rule stored unknown` count, and its share of classified rows. This is the
  rule's fail-open rate and the number S10 and step 12's criterion 3 watch;
- the `unresolvable, the sql had no seconds_since_flip` count, which is a property of the directive
  history rather than of this rule;
- the withheld count, and the withheld cohort's share of all mech emissions;
- the count of rows in `[603.0, 660.0)` (**expected 0**; this is O4-2's falsifier, re-run against
  live rows);
- the delivered cohort's rate against D517's +18.0 pp out-of-sample expectation and its +8.4 pp
  bootstrap floor.

⚠️ **The cohort-share number is the collapse detector, and it has a number rather than a judgement.**
The share to compare against is **40.3%**, being the 71 `first` rows of the 176-row calibration
population (P86). The band is **30.0% to 50.0% inclusive**, which is +/- 10 pp.

| the withheld share is | do this |
|---|---|
| inside 30.0% to 50.0% | nothing. Report the number in the review and stop |
| above 50.0% | ⛔ **STOP.** The rule is withholding more than the cohort it was calibrated on. Report the share, the withheld count and the total, and hand it to the operator. **Do not re-tune the bound**: D517 is ratified and the bound is O4-2 |
| below 30.0% | ⛔ **STOP.** The rule is withholding less than the cohort, which is the silent-collapse direction: it reads as "running fine" while doing nothing. Check the `unknown` count first, because an all-`unknown` column is the same fault seen at step 12 criterion 3. Report and hand over |

⚠️ **That band is a chosen alerting threshold and not a measured control limit (P87).** Nothing here
establishes that 29% or 51% is statistically unusual, because no leg measured the week-to-week
variance of the share. It is set wide enough that ordinary variation in flip frequency does not fire
it and narrow enough that a doubling or a halving does. Do not cite it as a statistic, and do not
quietly widen it when it fires; that is the operator's call.

## 5. Risks and escalation

### 5.1 Escalation: this runs at `xhigh`

⛔ **Implementation must run at `xhigh`, not at `high`.** Steps 1, 6 and 11 edit the **live emission
path**: the specialist live loop in `main.py`, the Telegram delivery leg, and the lifecycle gate that
decides whether a trader's phone buzzes. That is the trading-adjacent surface this repo escalates on,
and the change is one whose failure mode is silent: a signal that is withheld when it should have
been sent produces no error, no alert and no failing test, only a message that never arrives.

What this plan does **not** touch, stated so the escalation is not read wider than it is:

| high-risk surface | touched? | why not |
|---|---|---|
| schema migration | no | the markers live in the existing `payload` JSON column (P45); `alembic/` is on the do-not-touch list |
| concurrency | no | one `await` added inside a coroutine that already awaits; no new task, lock, queue, or executor |
| irreversible data operation | no | every write is an additive key on a new row; nothing is purged, deleted, or rewritten |
| `BaseFeed` / `BaseOptionsFeed` | no | not reached by any step |
| a Rithmic path in Python | no | not reached by any step |
| `.env` written from code | no | step 11 reads `.env.prod` names only; the rollback line in 5.4 is emitted for the operator, never written |

### 5.2 Hard stops

⚠️ **There is one stop list and it is §0.6. Read it there.** Rev 2 kept a second copy in this
section, and the two were not identical: §0.6 held seven prose entries, this table held eleven
numbered ones, five stops appeared only here, and nothing in §0 or §4 pointed at this section, so the
list the implementer was told to re-read before every step was the incomplete one. Rev 3 moved the
whole table into §0.6, gave the two §0.6-only entries the numbers S12 and S13, and added S14 and S15.
S1 to S11 kept their numbers, so a citation written against rev 2 still resolves.

**Nothing was dropped in the move.** If you are looking for a stop by number, it is in §0.6.

### 5.3 Risks that do not stop the work, named so nobody re-derives them

- **A peer moved the code under you.** Three sessions share this working tree with no branches. The
  three symbols this plan is most exposed to are `save_signal`, `_signal_update_broadcast_suppressed`
  and the `_active_signals` insert. Re-read all three before step 1, not before step 6, because step
  1's extraction is what everything after it rests on.
- **The residual marking window is real, bounded, and deliberately not closed.** `_mark_reemission`
  runs after `generate_signal` returns, so a `SignalUpdated` published between the `_active_signals`
  insert and the marker being stamped reads no `reemission_suppressed` key and is delivered. R8 and
  R9 give the reason each of the three available closures was rejected. The failure is
  one-directional (it can only over-deliver, never over-withhold) and needs a stop or target to be
  hit inside that window on a signal that was about to be withheld anyway.
  ⚠️ **Rev 2 called it "a sub-second window" and nothing measured that, so the figure is withdrawn
  rather than softened.** What is known is the window's CONTENT, and that is enough to act on without
  pretending to a number: between the `_active_signals` insert and the marker being stamped sit up to
  **two Telegram sends and two database round trips**, each one named with its line in **P100**. The
  width is therefore bounded by work the process is already doing, not by a timer, and it stretches
  under exactly the conditions that make a Telegram send slow. Nobody needs the number before
  deploy, because what decides whether this ships is the DIRECTION, and the direction is confirmed.
- **Bound sensitivity is not divergence.** The `first` cluster crowds the top of its own band: 64
  rows sit in `590-603` s (P68) and the largest `first` row of all is at 602.403 s (P67). 660 s
  therefore leaves about 58 s of margin rather than rev 1's 0.6 s (P69). ⚠️ **Rev 2 cited P69 for
  the cluster's location and P69 says nothing about it.** P69 is the interval claim: any bound in
  `[603.0, 792.286)` selects the rows 603.0 selects. It supports the margin, which is the second
  half of this bullet, and not the first. A systematic latency shift larger
  than that would move modal rows to `repeat` under the rule and the SQL **at the same time**, so
  disagreements stay 0 while the first-loop count collapses. That is a review finding at step 13,
  not a code fix, and the cohort-share number is what makes it visible.
- **`unknown` rows are delivered.** The rule fails open when the directive read raises or the store
  is degraded (O4-4). That is the correct direction: a database hiccup must not silence the product.
  Step 13 counts them.
- **The 660 s bound will classify one real second-loop shape as `first`.** A genuine second-loop
  emission whose flip landed 50 to 60 s after a slot boundary falls inside 660 s and is withheld.
  None exists in the 176 measured rows (P68). Step 13's disagreement count is the instrument, not an
  argument.
- **SQLite reads `DateTime(timezone=True)` back naive.** This is why `_as_utc` exists in O4-4. If it
  is dropped as "unnecessary", the medium tests raise `TypeError: can't subtract offset-naive and
  offset-aware datetimes` while production stays fine, which is the worst direction: the test path
  diverges from the live path. `_ensure_utc` in `ai/specialists/history.py` is the sibling.
- **The golden fixture is write-once.** Add the key by hand (step 4d). A regenerated fixture is a
  diff no reviewer can read, and it hides the drift the fixture exists to catch.
- **Line numbers drift non-uniformly here.** Some anchors are exact and some are hundreds of lines
  out, which is worse than uniform drift because a wrong one does not feel wrong. Every step gives a
  `grep`. Use it.
- **A deploy refusal is retryable and is not a fact about the command.** The same command, byte for
  byte, has been refused and then permitted with nothing changed. Retry, count attempts, report the
  count, and do not build a theory of which commands get refused.
- **The placement-path plan does not collide** (O4-12). If it lands first, the region around the
  `_active_signals` insert may shift; nothing in this plan edits that region.

### 5.4 Rollback, and the thing about it that surprises people

Two routes. **They do different things**, so pick on what you want to keep and not on which is
quicker. The three product services are `booksmart`, `booksmart-es` and `booksmart-nq`, whose
containers are `booksmart-booksmart-1`, `booksmart-booksmart-es-1` and `booksmart-booksmart-nq-1`.

| | route 1, flag off | route 2, revert, and redeploy |
|---|---|---|
| what stops | the withholding only | the whole rule |
| `reemission_class` and `..._seconds_since_flip` on new signals | **still written** | **stop being written** |
| `reemission_suppressed` on new signals | written as `false` | not written |
| rows already in `signals` | untouched | untouched |
| what has to happen | an `.env.prod` line, then a container **recreate** | two `git revert`s, then `scripts/deploy.ps1` |
| image build | **none** | a full rebuild |
| alembic | **not run** | `upgrade head` runs, from the fresh image |
| who can do it alone | the operator writes the file; anyone can run the recreate | whoever runs a deploy |

**So route 1 is the one that keeps the D517 cohort accumulating, and route 2 is not.** Route 1 leaves
`_mark_reemission` in the code and merely passes it `False`, and O4-5 writes all three keys before
the flag is consulted; only the third key's value changes. Route 2 removes `_mark_reemission` and its
call site, so nothing is classified and nothing is stamped from the moment it deploys.

**This is not a new claim, it is O4-9's own, and O4-9 is where the flag is decided.** Under "Turning
it off in a hurry" that decision already reads: "**Off still classifies and still stamps
`reemission_class`**, so the agreement check keeps getting rows during a rollback; only
`reemission_suppressed` goes false" (§3, O4-9, near `:1271-1272`). Read the two together before
choosing a route: the property belongs to the flag, so it belongs to route 1, and the sentence rev 2
attached to route 2 was contradicting the decision three thousand lines above it.

⛔ **`docker compose restart` does NOT re-read `env_file`, and this is the single most expensive thing
to get wrong here.** A restart stops and starts the **same** container, whose environment was fixed
when it was created; only a **create** reads `env_file` again (D305). So a `restart` after the
`.env.prod` edit returns cleanly, logs a normal startup, and changes nothing at all. The running
stack is its own demonstration: the three product containers were **created** `2026-09-07T06:29:11Z`
and last **started** `2026-09-09T10:29:09Z`, two days apart (P98). Anything written to `.env.prod`
between those two moments is still not in force.

⚠️ **Before either route, run the D340 discriminator from step 11a.** A recreate fires whatever
unrelated `.env.prod` edit happens to be sitting staged, and during a rollback that is the last thing
anybody is watching for. Run it only over the services that declare `env_file`; `timescaledb` and
`nats` do not, so they always look staged and are a false positive by construction.

#### Route 1: turn the flag off

**1. The line, which the OPERATOR applies.** ⛔ **The implementer does not write `.env.prod`.** The
repo STOP condition covers it and the secrets rule forbids opening the file with any file tool. Hand
over exactly this and stop:

```
AI_SUPPRESS_FIRST_LOOP_DELIVERY=false
```

**2. Confirm it is in the file, by NAME only:**

```powershell
$hits = @(Select-String -Path .env.prod -Pattern 'AI_SUPPRESS_FIRST_LOOP_DELIVERY')
Write-Output ("flag_lines = " + $hits.Count)
$hits | ForEach-Object { Write-Output ($_.Line -replace '=.*', '=<redacted>') }
```

Expected: `flag_lines = 1`, then that one line with its value replaced by `<redacted>`.
`flag_lines = 0` means the operator has not applied it yet and step 3 would recreate the containers
for nothing. A count above 1 means the key is set twice and the LAST one wins, so hand it back.

⛔ **Rev 3 wrote this block as `grep -n ... | sed 's/=.*/=<redacted>/'` inside a ` ```powershell `
fence, and neither tool exists on this host.** Measured 2026-09-09: `(Get-Command grep).Source` and
`(Get-Command sed).Source` both return NOT FOUND, while `docker` resolves. It fails loudly with
`The term 'grep' is not recognized`, so nothing reads as a pass, and it is on the rollback path the
implementer never reaches. It is corrected anyway because of the register it sits in: this is the
repo secrets rule's redaction idiom, it runs under incident pressure, and somebody improvising a
replacement for a broken redaction pipeline is one step from putting `.env.prod` VALUES into a
transcript. 🔑 **The `-replace '=.*'` is the whole of the protection and is not optional.** Never
print `$hits` or `$_.Line` bare, and never open the file with a file tool: the STOP condition and
the secrets rule both cover it.

**3. Recreate the three product services, and only those three:**

```powershell
$env:CADDY_DOMAIN = (((docker inspect booksmart-caddy-1 | ConvertFrom-Json).Config.Env |
  Where-Object { $_ -like 'CADDY_DOMAIN=*' }) -replace '^CADDY_DOMAIN=', '')
Write-Output ("CADDY_DOMAIN = " + $env:CADDY_DOMAIN)
docker compose -f docker-compose.yml -f deploy/docker-compose.caddy.yml --env-file .env.prod -p booksmart up -d --force-recreate --no-deps booksmart booksmart-es booksmart-nq
```

⛔ **Every part of that command line is load-bearing and none of it is decoration.**

| part | what it stops happening |
|---|---|
| `-f docker-compose.yml -f deploy/docker-compose.caddy.yml` | the overlay sets `WS_HOST: "0.0.0.0"` on `booksmart` and **only** on `booksmart`. Without it the recreated container falls back to `WS_HOST` unset, the server binds `127.0.0.1` **inside its own container**, and caddy cannot reach it: the dashboard goes dark while every log line still reads healthy (P96) |
| `$env:CADDY_DOMAIN` set first | the overlay declares `CADDY_DOMAIN: ${CADDY_DOMAIN:?...}`, the error-if-unset form, and the variable is **deliberately not in `.env.prod`**. Unset, compose aborts the whole command (P97) |
| `--env-file .env.prod` | the new value is read at create. This is the point of the exercise |
| `--force-recreate` | the recreate happens whether or not compose decides the config changed |
| `--no-deps` | `--force-recreate` cannot reach `timescaledb` or `nats`. Without it the flag says "recreate everything you are bringing up", and the dependencies are being brought up |
| the three service names | `caddy` and `watchdog` are left alone |

**4. Verify, and all three checks are needed:**

```powershell
foreach ($c in @("booksmart-booksmart-1","booksmart-booksmart-es-1","booksmart-booksmart-nq-1")) {
  Write-Output ($c + " = " + (docker inspect $c --format '{{.Created}}|{{.State.Status}}'))
}
$flag = @((docker inspect booksmart-booksmart-1 | ConvertFrom-Json).Config.Env |
  Where-Object { $_ -like 'AI_SUPPRESS_FIRST_LOOP*' })
Write-Output ("suppress_env_lines = " + $flag.Count)
Write-Output ("suppress_is_false = " + [bool]@($flag | Where-Object { $_ -eq 'AI_SUPPRESS_FIRST_LOOP_DELIVERY=false' }).Count)
$log = @(docker compose -p booksmart logs --tail 400 booksmart)
Write-Output ("log_lines_read = " + $log.Count)
$hits = @($log | Select-String "First-loop re-emission")
Write-Output ("first_loop_log_lines = " + $hits.Count)
$hits | ForEach-Object { Write-Output ("  " + $_.Line) }
```

| check | expected |
|---|---|
| `Created` on all three | a stamp from the last few minutes, and `running`. A `Created` older than the recreate means the command did not do what you think it did |
| `suppress_env_lines` | **`1`**. `0` means the recreate ran before the operator's edit landed and the rule is still on |
| `suppress_is_false` | **`True`**. `False` with a count of 1 means the key is set to something else |
| `log_lines_read` | **greater than 0**, always. This is the control, and it is the only line here whose empty answer is impossible |
| `first_loop_log_lines` | **no NEW** line stamped after the recreate. Older lines above the recreate are history, so read the timestamps printed under the count rather than the count itself |

⛔ **Rev 3's form of this block was two bare pipelines and both of them passed on silence. Rev 4's
RB2 and RB3, and they were found by RUNNING it: on this host, on 2026-09-09, before any deploy, both
printed nothing at all.** They are two different failures that happen to look identical.

**RB2, the env line, is F7 again in a second place.** Step 11b's verify had the identical
`Where-Object` with no `.Count`, rev 4 fixed it there, and this copy was left. Its pass was empty
output, so a dead shell, a stopped daemon, a renamed container and one typo in the wildcard all
printed exactly nothing — and rev 3's table then read that nothing as a **specific diagnosis**, "the
recreate ran before the operator's edit landed". Asserting a cause from a signal with five causes is
worse than reporting no answer.

**RB3, the log grep, is the more dangerous half, because here EMPTY IS THE PASS.** This is a rollback
check: the whole point is that no new `First-loop re-emission` line appears, so the good answer and
the dead shell are byte-identical, and there is no exit code to separate them. `log_lines_read` is
the fix and it is the cheapest possible one: a `docker compose logs --tail 400` on a running service
**cannot** legitimately return zero lines, so it is an impossible-empty check in AGENTS.md's sense.
Read it FIRST. If it is 0 or blank, nothing below it means anything, whatever it says.

**5. And confirm at the row, after the next directive flip on any product**, because the env var
proves what the process was given rather than what it does:

```powershell
docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A -F"|" -c "SELECT id, instrument, generated_at, payload->>'reemission_class' AS class, payload->>'reemission_suppressed' AS withheld FROM booksmart_data.signals WHERE payload ? 'reemission_class' ORDER BY generated_at DESC LIMIT 10;"
```

Expected: rows keep arriving with a real `class`, and `withheld` is `f` on **every** row generated
after the recreate, including the `first` ones. **A `first` row still carrying `withheld = t` after
the recreate is the rollback not having taken**, and the first thing to check is the `Created` stamp
from check 4 rather than the code.

**How long it takes.** No build and no migration: the whole of it is one `up -d`. Measured on the
2026-09-07 deploy, one `up -d` created all three product containers within **12 ms** of each other,
and the gap from the image's build-finish stamp to their creation was **12 seconds**, which covers
the alembic step route 1 does not run (P98). So the recreate is seconds and the latency of route 1 is
almost entirely the wait for the operator's edit.

#### Route 2: revert the rule and redeploy

**1. Revert TWO commits, newest first:**

```powershell
git log --oneline -12
git revert --no-edit <step 6 sha> <step 5 sha>
```

⚠️ **Reverting step 6 alone leaves the suite red, and rev 2 told you to do exactly that.** Step 5's
tests are committed on their own, one commit earlier, and they assert the behaviour step 6 adds; with
step 6 gone they go back to the red the step-5 table enumerates, which is **13 failing arms**. A
rollback that ends with a red suite is not a rollback, and the next person to run the gates reads it
as a new defect.

⚠️ **Two commits is the whole list. Do not revert steps 1 to 4 as well.** They leave
`classify_reemission`, `directive_run_start`, `suppress_first_loop_delivery` and the three wire keys
in place, all unused and all harmless, and step 3's tests stay green against them. Reverting further
is a much larger change made under incident pressure, which is where the damage comes from.

⛔ **If either revert conflicts, then stop, and hand it over.** A conflicted revert of a delivery path is
not something to resolve by hand during an incident.

**2. Prove the tree is green before deploying it:**

```powershell
$env:PYTHONPATH="src"; python -m pytest tests -q
python -m ruff check --no-cache src scripts tests
```

Expected: the same pass count as step 0a, and `All checks passed!`. **A red here means the revert set
was wrong**, and deploying it would ship an untested tree.

**3. Deploy:**

```powershell
.\scripts\deploy.ps1
```

⚠️ **A refusal is a retryable event, not a fact about the command.** Retry, count the attempts, and
report the count.

⚠️ **`deploy.ps1` builds, migrates from the freshly built image, then recreates (`:511`, `:573`,
`:585`), and that ordering is the script's own. Do not take it apart to go faster.** It also carries
both compose files on every call it makes (`:16`), which is why route 2 does not need the `-f` pair
spelled out and route 1 does.

**4. Verify:** step 11's verify block, then the same row check as route 1 step 5, with the **opposite
expectation**: after the next flip, new rows carry **no** `reemission_class` at all, so the query
returns only rows generated before the redeploy. Read the `generated_at` column, not the row count.

**How long it takes.** Route 1 plus a full image build plus `alembic upgrade head`. **This plan has no
measured duration for the build and does not guess one.** What is known is that it costs the same
order of host memory as any deploy build and bounced the Docker engine mid-RTH on 2026-08-18 on a
starved host, so read `Memory\Available MBytes` before starting one.

⚠️ **Rev 2 said route 2 "keeps the cohort data accumulating while the delivery goes back to normal",
and that is exactly backwards.** The revert removes `_mark_reemission` along with the withholding,
because 6b and 6c add both in one commit, so route 2 is the route that **stops** the cohort data. The
retraction is written out rather than made quietly because the sentence was an argument for choosing
route 2, and it argued for it on the strength of a property only route 1 has.

### 5.5 Coverage and status

⚠️ **Rev 5 added this heading; the two bullets below are unchanged in substance.** They sat inside
`#### Route 2: revert the rule and redeploy`, between route 2's "how long it takes" paragraph and the
working notes, where neither belongs: coverage of the premise table and the state of the review are
not rollback caveats, and a reader working route 2 is doing it during an incident, which is the one
register where nobody reads sideways. Found by a reviewer enumerating every heading from §5 to the
end of the file rather than by reading. §5.2 already sets the precedent that a section which belongs
elsewhere is moved rather than left where it landed.

**Two claims, and rev 2 ran them together as one.** ⚠️ **Rev 2 wrote "No blockers are open" as
though it followed from the second sentence, and it does not.** Coverage is a property of the table;
an open blocker is a property of the review. Rev 2 asserted both while carrying nine of them, A12
included, which is exactly what a status dressed as a coverage claim gets you.

- **Coverage.** Every load-bearing claim in this plan has a row in §2, including the reasons for not
  doing work (R1 to R16). That is checkable here, by reading §2 against the text.
- **Status.** ⛔ **THIS BULLET CARRIES NO VERDICT COUNTS. The round table at the top of this file is
  the only copy, and every number about a review round is read from there.** Rev 7 removed the
  duplicates rather than correcting them for a third time; what follows is which revision answers
  which round, and nothing else.
  Rev 2 went to a council and its adjudication is
  `docs/o4-plan-rev2-council-adjudication-2026-09-09.md`, whose fourteen ordered items are what rev 3
  executes. Round 3 rejected rev 3 and rev 4 closed all of it. Round 4 was a SINGLE LEG at Opus 5
  `max` and rev 5 closed all of it. Round 5 was a SINGLE LEG at Opus 5 `xhigh` scoped to rev 5's six
  edit sites, and rev 6 closed all of it. Round 6 was a SINGLE LEG at Codex `gpt-6-astra` `xhigh`
  over rev 6, it is the first round to ACCEPT, and rev 7 closes its three minors.
  ⚠️ **Round 5 is a PARTIAL and its closure audit never ran under round 5.** It was finished by round
  6 as that round's axis 3, which graded all six of round 4's findings CLOSED against rev 6.
  **This is a status, so it expires**: it is true of this revision and says nothing about a review
  that has not run yet.
  🔑 **Why the counts are gone rather than fixed. This bullet has been wrong TWICE about the same
  round, and both times while a finding about this bullet was being closed.** Rev 5 wrote round 3 in
  as "one blocker and eight majors" against a report stamping `REJECT. 2 blockers, 2 majors`, and
  four other copies in this file disagreed with it. Rev 6 corrected the numbers and claimed in its
  own checklist to have consolidated them, which it had not, so a third reviewer had to find the same
  duplication again. Four copies of a number is four chances to be wrong and one authority; keeping
  one authority is cheaper than checking four.

## Working notes

**How to read this section.** It is a running research record across four planning legs, not a set
of instructions, and **nothing in it has been deleted**. Findings that later turned out to be wrong
are marked wrong in place, with what replaced them, because a silently dropped note reads as never
having been investigated. Two things follow: the `Pnn` numbers in the rev 1 material below are
**rev 1 numbers** and do not map onto §2's, and a claim here only carries a decision if §2 has a row
for it.

---

### W2. Rev 2 leg, 2026-09-08 (`opus-planner` at `max`)

#### W2.1 What this leg could and could not do

⚠️ **This leg had NO SHELL.** Its tools were Glob, Grep, Read, Write, Edit, WebFetch, WebSearch. It
ran no command, no query, and no test. Every anchor below was located with `Grep` and opened with
`Read`; every figure attributed to a database was taken from an earlier leg's probe or from a review
report and is labelled as such in §2, never as freshly measured. The verify commands in §4 are
instructions for the implementer.

The practical consequence for a later run: **§2's rows labelled `measured` rest on probes run by
earlier legs on dates the rows carry.** Anything whose truth is a function of *now* (a row count, a
container's environment, a deploy lag) has expired and needs re-running. §2.6 is that block: six
rows, of which P67, P68 and P99 are the three measurements this leg could not re-run, each carrying
the §4 step that re-runs it. P69, P70 and P71 are the derived rows over them, and P70 is the one
that was mislabelled **measured** in rev 2 while resting on a walk O4-4 does not contain.

#### W2.2 Anchors verified this leg, by identifier

Each one was opened with `Read` on 2026-09-08. Line numbers are the state of the working copy that
day and are hints; the identifier is the address.

| identifier | file | what it establishes |
|---|---|---|
| `_active_signals[signal["id"]] = signal` | `ai/orchestrator.py:1765` | the single insert D517's `MECH_POSITION_OPEN` constraint keys on. Written at exactly two places in the class, here and `rehydrate_active_signals:4194`; no `del`, `pop` or `clear` anywhere |
| `_select_active_position` | `ai/orchestrator.py:1137-1156` | the constraint reads `status`, instrument, `signal_type` and unhit targets. **Nothing about delivery.** This is why withholding delivery cannot weaken the gate |
| `get_active_signals` | `ai/orchestrator.py:3933-3934` | the public accessor `get_tracked_signal` is placed beside and shaped like. Two lines, no docstring |
| `check_signal_levels` | `ai/orchestrator.py:3936` | iterates `_active_signals` from the tick handler and `publish_sync`es `SignalUpdated`. **This is the mechanism behind Codex B2** |
| `_low_tier_broadcast_suppressed` | `main.py:805-819` | the delivery-gate sibling the new gate mirrors |
| `_signal_update_broadcast_suppressed` | `main.py:822-832` | the lifecycle-gate sibling O4-7 extends. Ruling 3 names it as the template |
| `_persist_signal_event` | `main.py:1597`, inside `register_indicator_output_handlers:1376` | **a closure, not a module-level function.** A test cannot import it, which is why T7 is an AST test |
| `event_bus.subscribe(SignalUpdated, ...)` | `main.py:1660` and `main.py:5107` | exactly two subscribers, `_persist_signal_event` and `on_signal_update`. This is the mechanism for ruling 2: outcomes accrue independently of delivery |
| `bot.broadcast_signal(` | `main.py:5827`, def at `telegram/bot.py:583` | **exactly one call site in `src`.** This is what makes a single extraction seam possible |
| `SignalUpdated` | `core/types.py:833-840` | seven fields, no delivery field. Confirms rev 2 needs no `core/types.py` edit |
| `StagingMechDirectiveModel` | `core/booksmart_data_models.py:286-337` | `generated_at` and `created_at` are both `DateTime(timezone=True)` NOT NULL; `bias` is nullable, which is why a NULL transition counts as a flip |
| `save_signal` | `signals/repository.py:41-67` | `payload=signal` writes the whole dict into the JSON column at `:60`. Ruling 2's mechanism: the marker filters as `payload->>'reemission_suppressed'` with no migration |
| `get_latest_signal` | `signals/repository.py:118-155` | the read idiom `directive_run_start` mirrors, including the `bd_ready()` guard |
| repository import block | `signals/repository.py:1-34` | already imports `datetime`, `timezone`, `select`, `bd_ready`, `bd_degraded`, `get_bd_session` and `StagingMechDirectiveModel`. **No import edit is needed**, and saying so removes the most likely place for a weak implementer to improvise |
| `_ensure_utc` | `ai/specialists/history.py:102-108` | the existing sibling for coercing a naive SQLite datetime. `websocket/history_api.py:127-131` states the same mechanism in a comment |
| `_PASSTHROUGH_KEYS` | `websocket/serializers.py:386-396` | the tuple, applied at `:429-431` and `:555-557` |
| `normalize_signal_summary` | `websocket/serializers.py:561-577` | **does NOT apply the tuple.** Fixed six-key dict plus an optional `episode_emission` |
| `_generate_signal_calls_in_main` | `tests/test_specialist_live_runtime.py:355-410` | the `ast.parse(inspect.getsource(...))` idiom the tripwires copy |
| four pre-commit gates | `scripts/hooks/pre-commit:54,68,78,83` | `check_encoding.py`, ruff, `comment_budget.py`, `test_hygiene.py`, in that order. ⚠️ **This row read `:46,58,78,83` in rev 2 and P84 read `:54,:68,:78,:83`; P84 is the correct one.** `:46` and `:61` are the two guard clauses that check the gate exists and is importable, not the gates; `:58` is a comment |
| `signal_directive_lag.sql` | `scripts/sql/signal_directive_lag.sql:1-53` | wrapped in `COPY (...) TO STDOUT WITH CSV HEADER`; two inner joins at `:43` and `:50`; `mins_since_flip` rounded to one decimal at `:40-41` |
| `FIRST_LOOP_MINUTES = 10.0` | `scripts/reemission_split.py:462` | the published split's constant, consumed at `:478-480` |

#### W2.3 Absences confirmed by grep, not inferred

`reemission`, `directive_run_start`, `get_tracked_signal`, `suppress_first_loop` and
`_persist_and_deliver_live_signal` return **no matches anywhere in `src/`**. Every symbol this plan
creates is genuinely new, so no step is at risk of colliding with an existing name. A zero from a
grep over source text is evidence in a way a zero from the knowledge graph is not.

#### W2.4 Corrections this leg made, and who was wrong

These are the findings that changed the design, listed so a later run does not re-derive them or
re-trust the source that was wrong.

1. ⛔ **Rev 1's P16 is false.** It said "the frontend consumes no `SignalGenerated` frame". The
   frontend consumes it under its wire name `SIGNAL_CREATED` in at least
   `frontend/src/features/intel/useSignalFeed.ts:121`, `useGatedAttempts.ts:94`,
   `services/ws/topics.ts:27` and `types/events.ts:37,255,564`. The earlier leg's grep searched for
   `signal_generated|SignalGenerated`, which is the **Python** name, and the wire name is set at
   `serializers.py:415`. Rev 2 replaces it with P42 and P43, and O4-6b records the live frame as
   **out of scope** rather than closed, which is what ruling 4 requires.
2. ⛔ **Fable B1 and adjudication A1 are wrong about the serializers.** Both state that
   `normalize_signal_full` and `normalize_signal_summary` read `_PASSTHROUGH_KEYS`. Only the first
   does (`:555-557`); the summary builds a fixed dict (`:561-577`). Rev 2 states this as P39 and P40,
   and R6 is the reason row for deliberately leaving the summary path alone. **A review report is a
   hypothesis somebody recorded**, which is why §2's evidence column never cites one.
3. ⛔ **The brief names three pre-commit gates; there are four.** `scripts/check_encoding.py` runs
   first and over **every staged path**, not only Python, because the Python-only early exit at
   `:59` would otherwise skip it for a markdown or YAML commit. Recorded as P84 and written into
   §0.2. Two further properties of that hook come from its own comments and are both worth knowing
   before a commit is refused: its ruff invocation reads the **working tree** content of a staged
   path rather than the staged bytes (`:20-24`), so a partially staged file can be judged on lines
   that are not in the commit; and it runs ruff **without** `--no-cache`, so the hook passing is not
   the same evidence as step 9's uncached run.
4. ⚠️ **`main.py` anchors drifted by one line** from rev 1's (`5798` to `5799`, `5826` to `5827`,
   `5669` to `5670`). Small, and that is the point: this is exactly the drift that does not feel
   wrong. It is the direct evidence for §0.1's rule that every anchor is an identifier first.
5. ⛔ **A per-product first/repeat figure that rev 1 carried ("ES 37/16, GC 71/29, NQ 71/26") cannot
   be reconciled with the 176-row population** it is stated over. It was dropped rather than
   restated. A later run should not go looking for it; it needs re-measuring from scratch if anyone
   wants it.
6. ⚠️ **`_persist_signal_event` is a closure**, so the "import it and call it" test shape rev 1
   implied is impossible. T7 is an AST test instead, and §4 step 2 says so rather than leaving the
   implementer to discover it.

#### W2.5 Options rejected this leg, with the reason each was rejected

**This is the most expensive part of the record to rebuild, because a rejected option leaves nothing
on disk to read.** Each of these has a reason row in §2.8 or a rejection paragraph in §3.

| rejected | reason |
|---|---|
| a `delivery_suppressed` field on `SignalUpdated` (rev 1's design) | **Codex B2, a real race.** `check_signal_levels` publishes `SignalUpdated` from the tick handler while the marker is stamped only after `generate_signal` returns, so the field would be permanently `False` for the exact signals it exists to catch. Replaced by reading the tracked dict at ping time |
| putting the rule inside `generate_signal` | D517's constraint keys on a **tracked** signal. The nearest existing suppression (`:1716-1742`) `return None`s before the `_active_signals` insert, so copying its shape would stop the signal being tracked and silently break `MECH_POSITION_OPEN` |
| a new column and an alembic migration | `save_signal` already writes the whole dict into a JSON payload column. A migration would be a high-risk surface bought for nothing |
| `sqlalchemy.is_distinct_from` | **no precedent in this repo.** Replaced by one descending query plus a Python walk where `row.bias != current_bias` reproduces `IS DISTINCT FROM` exactly, because `None != "LONG"` is `True` and `None != None` is `False` |
| `FIRST_LOOP_SECONDS = 603.0` (rev 1) | 0.6 s of margin against a measured maximum of 602.403 s. 660 s selects the identical rows with about 58 s of margin |
| widening the dedup window instead of withholding | out of scope by the brief; D517 is ratified and is not being re-decided |
| touching `normalize_signal_summary` | its fixed shape is what the frontend already parses. §4 step 3d adds a **control arm** so an implementer who adds it anyway gets a failure |
| closing the residual marking window | three closures were considered and all three rejected in R8 and R9. The window is one-directional, and it is bounded by up to two Telegram sends and two database round trips rather than by a timer (P100), and each closure costs more than the failure it prevents. ⚠️ **Rev 2 wrote "sub-second" here and rev 3 withdrew that figure in §5.3 while leaving this cell untouched, so the two disagreed. The figure is withdrawn here too: nothing measured it** |
| a monitoring-topic message for a withheld signal | the monitoring topic reaches developers, not the trader. Ruling 1 is that the trader is told nothing, and a developer-facing page would not satisfy it either way |
| `signal_attempts` as the home for the verdict | it persists `context_payload`, `suppressed_duplicate` and `decision_json` and **not** the signal payload, so a verdict there needs a migration |
| changing `FIRST_LOOP_MINUTES = 10.0` | it reproduces the published D517 analysis. The new `FIRST_LOOP_SECONDS = 660.0` sits **beside** it as a second, separately reported number |
| declaring the store-backed tests `small` | `bd_session` is a database fixture. Unmarked means small and a 30 s budget, and a size marker is a claim by the author that nothing verifies, so the honest declaration is the whole of the protection |

#### W2.6 The step-0 falsifier, and why it is shaped the way it is

O4-2's bound rests on an empty band between the largest `first` row (602.403 s) and the smallest
`repeat` (792.286 s). The cheapest way to re-run that check needed **no new SQL**: the existing
`scripts/sql/signal_directive_lag.sql` already emits `mins_since_flip` rounded to one decimal, so
counting rows in `(10.0, 11.0]` minutes covers seconds `[603, 663)`. That over-covers the `[603, 660)`
the bound cares about by at most three seconds, and **over-counting is the safe direction for a
falsifier**: it can raise a false alarm, never miss a real one. Using the existing instrument also
means the check cannot disagree with the weekly split for a reason that is about the query rather
than about the data.

#### W2.7 What this leg did not establish

Named so a later run does not assume they were checked.

- Whether any peer session has moved `save_signal`, `_signal_update_broadcast_suppressed` or the
  `_active_signals` insert since 2026-09-08. §5.3 makes re-reading all three a step-1 precondition.
- Whether `docs/golden-config-provenance.md` is un-ignored in `.gitignore`. §4 step 4e gives the
  `git check-ignore -v` command and both branches rather than guessing.
- The current deploy lag. It rots from both ends and is guaranteed wrong by the time it is needed;
  step 11a derives it instead of quoting it.
- Anything about the live containers' environment. Step 11's verify reads it.

---

### W1. Earlier legs, preserved verbatim

⚠️ **Everything below is rev 1 or earlier.** Its `Pnn` numbers are not §2's. Where a note is now
known to be wrong it is marked inline; where it is merely superseded by a rev 2 decision, the
decision is named. Read it as history, not as the plan.

Established at `93154d03`, each with its anchor. Not decisions.

- **Emission block, `generate_signal`** (`src/booksmart/ai/orchestrator.py`): same-direction cooldown
  suppression at `:1716-1742` records `OUTCOME_EMITTED` with `suppressed_duplicate=True`, logs, and
  `return None` BEFORE the dict write, so that existing suppression is the WRONG shape for this rule
  (it skips `_active_signals`). Reversal label + `_invalidate_opposing_active_signals` `:1747-1756`.
  `_init_placement_path` call `:1761-1763` (placement plan's region). **`self._active_signals[signal["id"]] = signal` at `:1765`.** `SignalGenerated` publish `:1768-1776`. Attempt recorded
  `OUTCOME_EMITTED`, `suppressed_duplicate=False` at `:1790-1808`. `_last_directional_emission` set
  `:1809-1813`. `return signal` `:1814`.
- **Mech gates** `_build_mech_candidate` `:3478-3593`: `MECH_BIAS_INVALID` `:3536-3545` (reads
  `bias_status.status`, logs `fired_trigger`), `MECH_WAIT` `:3548-3550`, `MECH_POSITION_OPEN`
  `:3555-3568` via `_select_active_position(instrument)`. `_select_active_position` `:1137-1156`
  filters `status == "ACTIVE"`, instrument, `signal_type in (LONG, SHORT)`, `_has_unhit_target`;
  reads nothing about delivery. Confirmed as the brief says.
- **Live loop** `main.py`: `generate_signal` `:5763-5770` with `macro_brief_override=(snapshot.brief_text,
  snapshot.parsed_brief)`, `brief_producer=snapshot.producer`; `signal["specialist_bias_generated_at"] = snapshot.generated_at.isoformat()` `:5802`; `_save_signal(signal)` `:5804`;
  `_low_tier_broadcast_suppressed` branch `:5818-5826` with `await bot.broadcast_signal(signal)` in
  the `else` at `:5826`. `_low_tier_broadcast_suppressed` def `:805-819` (reversal exempt).
- **Second topology** `main.py:3459-3463`: `EpisodeEmissionService(deliver=fan_out(("telegram",
  bot.broadcast_signal), ("ws", _ws_deliver)))`, driven by `EpisodeArmed` (comment `:3435`). To
  verify it cannot carry a mech constructed signal.
- **Staging path** `main.py:942-961`: `orchestrator.generate_signal(instrument)` then
  `broadcast_signal_staging`. Caller and activation to verify.
- **SQL definition** (`scripts/sql/signal_directive_lag.sql`): over `booksmart_data.staging_mech_directives`
  with `generated_at >= '2026-08-01'`, per instrument ordered by `generated_at`, a run breaks where
  `bias IS DISTINCT FROM prev_bias` (so the instrument's first row and every NEUTRAL transition are
  flips); a signal attaches to the most recent directive row with `generated_at <= signal.generated_at`;
  `mins_since_flip = ROUND(EXTRACT(EPOCH FROM signal.generated_at - run_start)/60, 1)`. The rule's
  predicate in `scripts/reemission_split.py:462-464, 478-480` is `mins_since_flip <= 10.0`
  (`FIRST_LOOP_MINUTES`). The SPLIT's predicate (`is_repeat`, `:165-190`) is a same-side signal in the
  strictly previous 60 minutes and is NOT the rule's predicate; the report §7 shows they agree on 168
  of 175 (70 first-loop rows, all cluster heads; 7 heads at a later loop; 0 repeats at the first loop).
  The counterfactual row "suppress the first loop after a flip" (70 suppressed, 105 sent, +7) is the
  rule's predicate. So the deployed rule must implement `mins_since_flip <= 10.0`, not "cluster head".
- **Attempt outcomes** `signals/attempts.py:37-49`: `EMITTED`, `NO_SIGNAL`, `VETOED`, `PIPELINE_ERROR`,
  `GATED`, `SKIPPED`. The cooldown precedent keeps `EMITTED` and flags `suppressed_duplicate`.
- **`staging_mech_directives`** is read in `websocket/history_api.py:776`, `signals/repository.py:635`
  (writer?), `:1161` (diff aggregate), model `core/booksmart_data_models.py:300`.
- **Placement plan** (`tasks/placement-path-parse-plan.md`, complete, rev 1 at `55619e94`): edits
  `_init_placement_path` body at `:4078-4081` only, plus two docstrings; it does NOT touch
  `:1761-1765`. Its tests live in `tests/ai/test_mech_candidate.py` and
  `tests/signals/test_construction_wiring.py`, and it extends the `_orchestrator` helper in the first.
- **Phase 0 hits**: `tasks/signal-options-2026-09-06.md:72,199,236,255,356` (O4 item; mentions
  `rehydrate_active_signals` and migration `0045`, and a 24-hour `load_active_signals` bound);
  `tasks/signal-council-2026-09-05.md:15,94,106,165`; `tasks/brief-directive-diagnosis-2026-09-04.md:332`.
  No prior *predicted/expected* claim about the suppression mechanism found yet in those hits.

### Live-table probes, 2026-09-08 (PowerShell, `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql -U booksmart -d booksmart -A`, counts only)

Population: `booksmart_data.signals` where `payload->>'ai_provider'='mech'` and `payload ? 'entry_price'`
(the O4 population, 175 rows).

- `mech_rows` 175; `mech_reversal` (rows carrying `reversal_against_position`) **0**; `mech_with_sbga`
  (rows carrying `specialist_bias_generated_at`) 175.
- `sbga_matches_a_directive_row` **0**: the snapshot's `generated_at` never equals any
  `staging_mech_directives.generated_at`. **But `cycle_id_matches_a_directive_row` 175 and
  `cycle_row_is_latest_at_or_before_signal` 175**: the row whose `cycle_id` equals the payload's
  `specialist_cycle_id` IS the row the SQL attaches the signal to, on all 175. The directive row's
  `generated_at` runs 0.003 s to 17.67 s EARLIER than the snapshot's (`directive_minus_sbga_seconds`
  min/med/max -17.67 / -0.012 / -0.003), so the in-process snapshot cannot supply the row timestamp
  the SQL's `run_start` is computed from; the rows themselves must be read.
- `signals.generated_at` (set by `save_signal` at save time, `repository.py:61`) minus
  `payload->>'timestamp'` (set inside `generate_signal`): 171 of 175 under 1 s; the four others are
  2.45, 2.45, 4.85 and **25.45 s** (`gaps_over_1s`).
- `directive_rows_total` 2,439; since 08-14: 1,241 with 0 null instruments, bias LONG 46 / NEUTRAL 1,131
  / SHORT 64; `directive_dup_instr_ts` 0 (no two rows share instrument and timestamp);
  `directive_pairs_within_10min_same_instr` 61, all 61 same-bias (`pairs_within_10min_same_bias` 61).
  Only index: the primary key. `directive_created_minus_generated_max_s` 0.0 (`created_at` equals
  `generated_at` on every row since 08-14).
- First-loop count under three readings of the signal timestamp, same flip definition:
  `ROUND(.../60,1) <= 10.0` on `signals.generated_at` **70**; `seconds < 603` on `signals.generated_at`
  **70**; `seconds < 603` on `payload->>'timestamp'` **70**. So the rounding is equivalent to a strict
  603-second bound and, on these rows, the save-time gap moved no classification.
- **The first-loop distribution sits on the threshold.** Seconds since flip for the rows in [590, 620]:
  63 rows, almost all 598.1 to 600.7, one at 602.7, none in [603, 620]. The mode is about 3 s under the
  SQL's bound. A first-loop row whose save gap exceeds roughly 3 s therefore crosses the bound between
  the in-process reading and the SQL's reading. This is the divergence to name (see Decisions).
  ⛔ **SUPERSEDED, and every `603` in the rev 1 material below is a rev 1 number.** The measurement
  stands; the conclusion drawn from it does not. Rev 2's bound is **660.0 s** (O4-2), decided
  because the Fable leg measured an empty band between the largest `first` row at 602.403 s and the
  smallest `repeat` at 792.286 s: any bound inside that band selects the identical rows, so 660
  reproduces D517 exactly while carrying about 58 s of margin instead of 0.6 s. **The divergence
  this bullet names is therefore closed rather than merely named**, which is why rev 2's §5.3
  demotes bound sensitivity from a design problem to a step-13 review number.
- Container env (names and boolean values only): all three product containers carry
  `AI_BROADCAST_LOW_SIGNALS=true`, `AI_MECH_CANDIDATE_ENABLED=true`, `AI_BRIEF_MODE=mech`; no
  `AI_REVERSAL_*`, `AI_SHADOW*` or `AI_SIGNAL_INTERVAL_SECONDS` name is set (pattern-matched; the
  shadow name is re-checked below with the exact name).
- `sqlite3.sqlite_version` 3.49.1 on the host (window functions available in the in-memory fixture).

### Code findings, batch 2

- `core/types.py:823-840`: `SignalGenerated(signal_id, instrument, signal_type, timestamp, full_signal)`;
  `SignalUpdated(signal_id, update_type, timestamp, target_index, instrument, signal_type, confidence)`
  with `confidence` added "for LOW-broadcast gating". A `delivery_suppressed: bool = False` field on
  each is the same shape.
  ⛔ **SUPERSEDED. That last sentence is the design Codex B2 refuted and rev 2 abandoned.** The
  shape is the same, but the field cannot be populated in time: `check_signal_levels`
  (`ai/orchestrator.py:3936`) publishes `SignalUpdated` from the tick handler while the marker is
  stamped only after `generate_signal` returns, so the field would read `False` for exactly the
  signals it exists to catch. Rev 2's O4-7 reads the tracked dict at ping time instead, through a
  new `AIOrchestrator.get_tracked_signal`, and `core/types.py` is not edited at all.
- `websocket/server.py:110-142` `EVENT_TYPES` includes both signal events; `:462` subscribes each to
  `self._on_event` (`:1059`).
- `SignalUpdated` publish sites: `orchestrator.py:1221-1229` (REVERSED, inside
  `_invalidate_opposing_active_signals`), `:3989-3997` (STOP_HIT), `:4018-4027` (TARGET_HIT); each
  reads the tracked dict. Subscribers: `main.py:1660` `_persist_signal_event` (writes
  `signal_events`, which `scripts/score_week_signals.py:84` reads) and `main.py:5106`
  `on_signal_update` (Telegram, gated by `_signal_update_broadcast_suppressed` `:822-832`).
- `rehydrate_active_signals` `:4153-4204`: reloads ACTIVE payloads from the last 24 h and writes them
  into `_active_signals` `:4194` verbatim, so a payload key survives a restart.
- `_record_attempt_safely` `:2007-2081`: takes `outcome`, `signal`, `suppressed_duplicate`,
  `decision_json`; the row's `signal_id` is the signal code (`:2034`).
- `OUTCOME_EMITTED` consumers in `src`: the two orchestrator sites (`:1719` cooldown, `:1792` emit) and
  `telegram/formatters.py:1599` `outcome_order` for `/signal_stats`. The cooldown site records
  `EMITTED` for a signal that is neither saved nor sent, so `EMITTED` already means "the orchestrator
  produced a directional signal".
- `scripts/score_week_signals.py:75,84` reads `booksmart_data.signals` and `booksmart_data.signal_events`;
  it does not read `signal_attempts`.
- `_maybe_build_active_position` `:1102-1120` returns `("", None)` unless `_reversal_surfacing_enabled`;
  constructor default `reversal_surfacing_enabled=False` (`:422`), threaded from
  `ai_config.reversal_surfacing_enabled` at the live site `main.py:3194`; env name absent from the
  containers (above), so REVERSED is unreachable in production today (0 of 175 rows labelled).
- Orchestrator construction sites in `main.py`: live `:3160-3199` (carries `mech_candidate_enabled`,
  `reversal_surfacing_enabled`), shadow staging `:3224-3250` (`repo_binding=staging_binding`),
  specialist `:3306-3349` (directive producer; never delivers).
- `AIConfig` (`config.py:216-231`): `broadcast_low_signals` at `:221`, `signal_shadow_enabled: bool =
  False  # env: AI_SIGNAL_SHADOW_ENABLED` at `:228`. Flags are `# env: AI_*` fields on the class.
- `telegram/bot.py:583-610`: `broadcast_signal` -> `_send_to_topic(self.signals_thread_id, ...)`;
  `broadcast_signal_staging` returns early when `signals_staging_thread_id` is unset (`:595-597`);
  `broadcast_signal_update` -> the signals thread.
- `save_staging_mech_directive` is `signals/repository.py:924`, row built at `:965`. Snapshot accessors:
  `get_live_specialist_bias` `orchestrator.py:662`, `install_live_specialist_bias` `:665`, installed
  from `main.py:3976`.
- Tests that touch the live loop or `broadcast_signal`: `tests/test_specialist_live_runtime.py`,
  `tests/test_signal_shadow_loop.py`, `tests/test_telegram_bot.py`, `tests/ai/test_llm_slot_budget.py`,
  `tests/ai/test_armed_setup.py`.

### Batch 3 was never written to disk (leg 3, 2026-09-08)

The STATUS block committed at `65ddaeca` claimed "code findings batch 3 appended: HEAD moved to
4d8aec9b with zero source-path diff, EXPLAIN 2.99 ms, the three lag bands, the shadow and episode
paths, the WS buffer, the test harnesses, the golden-fixture precedent". **None of that is in the
file.** Measured: `git show 65ddaeca:tasks/o4-reemission-split-plan.md` and the working copy are
both 136 lines and identical, and `Select-String` for `batch 3|EXPLAIN|2.99|lag band|golden` hits
only the STATUS block itself. The previous leg wrote the STATUS block describing content it had not
yet written, then died. The "2.99 ms" figure is therefore unevidenced and is superseded by the
re-measurement below; nothing else from that list is relied on unless re-established here.

### Leg 3 probes, 2026-09-08 (PowerShell, same psql route, SQL files in the scratchpad)

- **Population moved: 176 rows** (was 175 on the previous leg's probe; one mech signal landed
  since). Every count below is over 176.
- **The proposed in-process read reproduces the script's `run_start` on 176 of 176.** Definition
  tested: `run_start = MIN(generated_at)` over the instrument's directive rows at or before the
  signal timestamp that are strictly after the latest at-or-before row whose `bias IS DISTINCT
  FROM` the latest row's bias (no `>= '2026-08-01'` cutoff; the instrument's very first row is a
  run start because no different-bias row precedes it). `run_start_agree` 176.
- **Timestamp choice moves nothing on the sample.** First-loop count (`seconds < 603`) is **71** on
  `payload->>'timestamp'` under the script's definition, **71** under the proposed read, and **71**
  on `signals.generated_at`; `straddle_pts_vs_saved` **0**. Rows within [590, 620] s of the flip:
  **64**.
- Directive rows since 08-14 per instrument: `GCZ6:COMEX` 417, `ESU6:CME` 414, `NQU6:CME` 416
  (contract-form instrument strings, the same form `signals.instrument` carries, since the script's
  equality join matches all rows). Earliest directive row `2026-07-19`, so the script's
  `>= '2026-08-01'` cutoff drops about two weeks of rows that the proposed read would see; on the
  sample that changed no `run_start`.
- **EXPLAIN ANALYZE of the proposed read** (three scalar subqueries, one instrument, `<= now()`):
  three `Seq Scan` nodes on `staging_mech_directives`, **Execution Time 9.627 ms, Planning Time
  9.284 ms**. No index is used because none exists beyond the primary key (previous probe). The
  literal `'GC'` matched zero rows, which does not shorten a sequential scan, so the figure is the
  table-scan cost at 2,4xx rows.
- `save_signal` (`repository.py:41-67`) sets `generated_at=datetime.now(timezone.utc)` at `:61` and
  returns only the row id, so the persisted `signals.generated_at` is not available to the caller
  before or after the save without a second read. `signal["timestamp"]` is set at
  `orchestrator.py:1705` inside `generate_signal`, before the cooldown check at `:1716`.
- `main.py:5669` is `from .signals.repository import save_signal as _save_signal`; the one call is
  `:5804`. The live loop stamps `specialist_live`, `specialist_cycle_id`, `specialist_panel_id`,
  `specialist_source_killzone`, `specialist_bias_generated_at` at `:5798-5802`, then saves at
  `:5804`, then branches on `_low_tier_broadcast_suppressed` at `:5818-5826`.
- `websocket/server.py:1059-1087` `_on_event`: `serialize(event)` and `json.dumps` run at publish
  time (`:1066-1067`), then the message is buffered (`:1071`) and broadcast. A payload key added to
  the dict after `SignalGenerated` is published at `orchestrator.py:1768` is NOT in the frame.
- ⛔ **WRONG, refuted 2026-09-08. See W2.4 item 1.** The note read: "The frontend does not consume
  `SignalGenerated`. `Grep` for `signal_generated|SignalGenerated` over `frontend/src` returns
  nothing; the only signal event it types and handles is `SIGNAL_UPDATED`
  (`frontend/src/types/events.ts:263,565`, `frontend/src/features/intel/useSignalEvents.ts:80`)."
  The grep searched the **Python** name. The wire name is `SIGNAL_CREATED`
  (`websocket/serializers.py:415`) and the frontend subscribes to it at
  `frontend/src/features/intel/useSignalFeed.ts:121` among others. Replaced by §2's P42 and P43.
- `orchestrator.py:3933` `def get_active_signals(self) -> list[dict]` is a public accessor over
  the tracked dict (the seam a test can assert through instead of `_active_signals`).
- `signal_attempts` rows (`signals/attempts.py:143-218`) persist `context_payload` (the gzipped
  INPUT context), `suppressed_duplicate` and `decision_json`; they do not persist the signal
  payload, so a classification verdict cannot land there without a migration.
- `tests/` contains no test naming `reemission_split` or `signal_directive_lag` (Grep, zero hits);
  the SQL script is an offline instrument with no unit harness.
- `AIConfig` flag precedent (`config.py:216-231`): `broadcast_low_signals: bool = False  # env:
  AI_BROADCAST_LOW_SIGNALS` at `:221` with the comment "Gates ONLY the Telegram broadcast: LOW-tier
  signals are generated, saved and published to the event bus and websocket either way";
  `signal_interval_seconds: int = 600` at `:223`; `signal_shadow_enabled: bool = False` at `:228`.

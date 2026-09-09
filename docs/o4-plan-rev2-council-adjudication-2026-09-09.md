# O4 re-emission split plan, rev 2: council adjudication

Subject: `tasks/o4-reemission-split-plan.md` at `532d8516`, 3,139 lines.
Adjudicated 2026-09-09 by the orchestrating session, over three blind legs.

```
STATUS: complete
LAST UPDATED: all three legs cross-referenced, six inter-leg disagreements ruled, three of leg C's
              four UNVERIFIED items settled by measurement, one new blocker-class arm found that no
              leg reached (step 3b arm 5), and the rev 3 scope written as an ordered list.
VERDICT: REJECT, unanimous. 9 blockers, 10 majors, 10 minors after merging.
SUBJECT INVARIANCE: `git diff --stat 532d8516 HEAD -- tasks/o4-reemission-split-plan.md` returns 0
              lines at HEAD `8d9e2b54`, `git status --porcelain` on that path returns 0 lines, and
              the file is 3,139 lines. Every citation below resolves against the working copy and
              against `git show 532d8516:tasks/o4-reemission-split-plan.md` identically.
OUTSTANDING: two open items, both named at the end, and neither blocks rev 3. Nothing else.
```

## Verdict

**REJECT, and rev 3 is required before any implementation starts.** Two legs finished and both
returned REJECT independently; the third died before writing a verdict and its salvage contains a
blocker neither of the others reached.

The plan's design is not what fails. Every leg says so separately, and leg C spent six routes trying
to break the one safety claim the design rests on and could not. What fails is the step text: three
places where no implementation can satisfy what is written, two gates that answer wrong at exactly
the value they exist to catch, a rollback route that does the opposite of what its own section
claims, and a commit-discipline section that asserts in writing that eight messages pass a gate
which refuses five of them.

That class matters more than its count, because of who implements this. The implementer is
`opencode/muse-spark-1.3-contributor-free` at `--variant xhigh`, weaker than the model that wrote
the plan, and its one recorded failure mode is improvising when the brief runs out. Here the brief
does not run out. It is confidently wrong, and the plan's own STOP S4 tells the implementer that a
red test failing for an untabulated reason is its own defect to fix.

## The council, and how to read it

| leg | model | verdict | raw output | report |
|---|---|---|---|---|
| A | Fable 5.1 xhigh, `fable-plan-reviewer` | **REJECT** | 5 blockers, 6 majors, 8 minors; 8 candidates refuted and kept | `docs/o4-plan-rev2-review-fable-2026-09-08.md`, `1386ff94` |
| B | Codex `gpt-6-astra` xhigh, `codex exec` | none, died | 6 claims salvaged from a transcript | `docs/o4-plan-rev2-review-codex-2026-09-08.md`, `1386ff94`, PARTIAL |
| C | Opus 5 at max, `opus-reviewer` | **REJECT** | 8 blockers, 6 majors, 5 minors; 8 refuted; 4 open questions | `docs/o4-plan-rev2-review-opus-2026-09-09.md`, `65e09511` |

**Blindness.** No leg read another leg's report, with one recorded exception: leg B reported,
unprompted, that a `diagnose` Phase 0 grep over `docs/` returned one candidate-findings line from
leg A's report, then excluded the file and said so. That leak is structural rather than bad luck,
because Phase 0 mandates the grep and an unfinished report lives in `docs/`. Leg C's brief named
both paths as off limits and leg C confirms neither was opened. So convergence between A and C is
clean; convergence between A and B carries the leak, and is treated below as weaker evidence than it
looks.

**Leg B is not a leg, it is a salvage.** It reached no verdict, ran out of budget mid-review, and
never got to §5.4, step 11 or §0's contract. It is included because one of its six claims survived
verification and is a blocker.

## Adjudicated findings

Severity is mine. Where the legs disagreed on severity I say so in the row and rule on it below.
"Legs" names who reached the finding independently, not who stated it best.

### Blockers

| # | finding | legs | severity notes |
|---|---|---|---|
| **A1** | `directive_run_start` returns `None` on a single scanned row, so step 3b arms 1 **and 5** can never go green, arms 1 and 7 assert opposite results for the same input class, and the docstring's `Returns:` contract sides with the arms against the body | C `B-a`, B `C3`, A `M4` | arm 5 is new here; see §"What adjudication added" |
| **A2** | Success criterion 5 requires `reemission_class` on the live `SIGNAL_CREATED` frame that O4-6 states cannot carry it, and §1 says done is the conjunction of all six | A `B4`, B `C1`, C `B-b` | unanimous, three legs, no dispute |
| **A3** | §0.7 asserts every §4 commit message "already passes" `commit-msg`; five of eight are refused on rule 6 | A `B1`, C `B-h` | confirmed a third time here |
| **A4** | T3 arm 6 can never go green: `_signal()` builds a seven-key dict with no `confidence_explicit`, and `_low_tier_broadcast_suppressed` is a conjunction that needs it | B `C6` only | verified at `f156f33a`; the salvage's whole yield |
| **A5** | Mutant M8 is unkillable by any test the plan writes, and **nothing pins step 6d**, so the lifecycle gate can be skipped entirely with a green suite | A `B3`, B `C4` | the unpinned wiring is the worse half |
| **A6** | Step 1b orphans `main.py:5670`; ruff `F401` refuses the first commit; step 1's verify runs no ruff | C `B-c`, A `M2`, B `C5` | A said major, C said blocker. **Ruled blocker**, jointly with A3 |
| **A7** | Step 3's expected red `2 failed, <n> passed, 2 errors` cannot occur: pytest aborts the session on a collection error | A `B2` only | leg A ran the probe; leg C read step 3 in full and missed it |
| **A8** | §5.4 route 2 is wrong twice over: reverting step 6 removes `_mark_reemission`, so it **stops** the cohort data the section says it preserves; and it leaves the suite red, because step 5's tests are committed separately | C `B-g`, A `M5` | two different defects on one route. **Ruled blocker**, above A's major |
| **A9** | Four `(...).Count` gates print an empty line when the answer is 1, two of them STOPs, in a plan that has trained the implementer to read empty as a dead shell | C `B-e` only | re-measured here, **and a naive re-check refutes it**; see the warning below |
| **A10** | Step 1a re-imports `save_signal` function-locally while step 1's own commit message claims "same statements, same order" | folded into A6 | not counted separately |

Blocker count: **nine**, A1 to A9.

⚠️ **A9 carries a trap that will get it dismissed in rev 3 if nobody reads this paragraph.** The
finding is type-dependent. Measured here on PS 5.1.26100.9444:

| pipeline element type | `(pipeline).Count` with one match |
|---|---|
| `String` | `1` |
| `PSCustomObject` (what `Import-Csv` returns) | *(empty line)* |
| either, wrapped as `@(pipeline).Count` | `1` |

So a reviewer who re-checks the idiom with `@('x') | Where-Object {...}` gets `1` and concludes leg C
was wrong. I did exactly that on the first attempt. The plan's four sites all read `$rows` from
`Import-Csv`, confirmed at `:1217`, so `PSCustomObject` is the type that ships. Windows PowerShell
5.1 gives scalar `.Count` to most types and not to `PSCustomObject`; PowerShell 6+ fixed it, which
is why the behaviour reads as a myth to anyone testing on a newer shell.

### Majors

| # | finding | legs | severity notes |
|---|---|---|---|
| **A11** | Step 5's expected-red table names assertions the tests never reach on four of six arms, marks no control as green at red, and calls a `KeyError` an absent key | A `M1`, C `M-a` | fixing this without A4 **buries** A4 |
| **A12** | P86's evidence cites `P30`/`P40`, which resolve inside §2 to unrelated rows; P87 inherits it and STOP S11's 30-50% band rests on it | A `M3`, B `C2`, C `B-d` | three legs; de-escalated by C's sweep, see below |
| **A13** | Step 8b's `rule_agreement` counts every fail-open `unknown` row as a disagreement, against step 13's stated expectation of zero, with no STOP covering it | C `M-d` only | |
| **A14** | Step 8's `run_start` diff counts every LEFT-join-added row as a changed classification, guaranteeing a false STOP S6 | C `B-f`, A `m2` | C said blocker, A said minor. **Ruled major**, on a measurement neither ran |
| **A15** | R10's stated mechanism is false: `if broadcast_low: return False` is the second statement in O4-7's gate and it **does** un-suppress | C `M-b` only | conclusion survives, reason does not |
| **A16** | The plan carries two non-identical STOP lists, and the one the implementer is told to re-read before every step is the shorter one; §5.2 is cross-referenced from nowhere in §0 or §4 | C `M-e`, A `m4` | C said major, A said minor. **Ruled major** |
| **A17** | Step 6c, the one edit that decides what a trader receives, is the only edit in §4 given as floating fragments plus prose rather than final text; O4-5's `_mark_reemission` is printed without the imports step 6b adds | C `M-f` only | |
| **A18** | §5.4 gives no rollback command, names none of the three services, states latency in adjectives, has no post-rollback verify, and never says that `restart` does not re-read `env_file` | C `M-c`, A `M5` | distinct from A8: this is incompleteness, A8 is being wrong |
| **A19** | P70 is labelled **measured** for a `run_start` definition rev 2 does not implement; what was measured is rev 1's walk | A `M4` label half | survives A1's code fix as its own item |
| **A20** | Nothing says where the implementer's worktree branch goes before step 11, who runs steps 11 to 13, or that step 13 is the weekly review rather than an implementer action | A `M6` only | partly mine to answer, not the plan's |

Major count: **ten**, A11 to A20.

### Minors

| # | finding | legs |
|---|---|---|
| **A21** | §5.3's "sub-second window" is unmeasured, and the window contains up to two Telegram sends and two database round trips | A `m1`, C UNVERIFIED 4 |
| **A22** | §4's header says the STATUS block ships in the same commit as its step, while step 1 and step 10 expect `git diff --stat` to name one file and nothing else | A `m3` |
| **A23** | T1 is called medium in step 5c but no size marker is written, so it runs small on a 30 s budget | A `m5` |
| **A24** | Step 5c's "copy the current call shape from the neighbouring tests" is a decision without a command, against rule 7 | A `m6` |
| **A25** | Step 9's `vale_changed.py` and step 11's container inspection have no expected output | A `m7` |
| **A26** | W2.2 cites the pre-commit gates at `:46` and `:58`; P84 has `:54` and `:68` and P84 is right | A `m8` |
| **A27** | §2 defines four evidence labels and R15/R16 fit none; both are document citations wearing **mechanism** | C `m-1` |
| **A28** | P75 carries three claims against one evidence cell that covers one of them; all three are true, so this is bookkeeping | C `m-2` |
| **A29** | `:2786`'s "No blockers are open" is untrue given A12, and it conflates a status with a coverage claim | C `m-3` |
| **A30** | Step 8b anchors an edit by line count ("the four-line loader"), which is five lines, or six counting the re-declared `lag` | C `m-4` |

Minor count: **ten**. Leg C's `m-5` (step 11's flag verify passing on silence) is folded into A18.

## Rulings where the legs disagreed

These are the reason a council is worth more than a review. Each ruling changes what rev 3 does.

### R1. A1 has exactly one viable fix, and both legs' alternatives are refuted

Leg A's M4 offered the planner a choice: **(a)** make the walk match the SQL by returning
`_as_utc(run_start)` when the scan was exhaustive, or **(b)** keep the fail-open `None`, relabel P70
and teach step 13 to exclude an instrument's first run. Leg C's B-a offered a different pair: fix the
code, or **delete arm 1** and change O4-13's T0 row and the docstring with it.

**Option (b) and "delete arm 1" are both refuted, and by the same fact.** Step 3b has a second arm
that fails identically, `test_another_instruments_directives_are_invisible` at `:1579-1585`. It
writes two `ESZ6:CME` rows and one `GCZ6:COMEX` row, then asserts the GC run start is `_T0 + 20min`.
The scan filters on instrument, so it returns one row, `rows[1:]` is empty, control falls through to
`return None`, and `None == datetime` is False. Option (b) leaves that arm permanently red. Deleting
arm 1 leaves it permanently red too, and arm 5's intent, instrument isolation, is pinned by nothing
else in the plan, so deleting it as well would remove a guard the rule genuinely needs.

**Ruling: rev 3 takes leg A's option (a), which is also leg C's first fix.** Return
`_as_utc(run_start)` when `len(rows) < _DIRECTIVE_RUN_SCAN_LIMIT`, keep `None` only when the limit
bound the scan, restate arm 7 as an at-limit case so it stops being the same input as arm 1, and
correct the docstring, which already describes option (a)'s behaviour.

### R2. A14 is a major, not a blocker, and the argument leg C gave for blocker is refuted

Leg C ruled the false STOP S6 a blocker partly on the claim that live rows must already be affected:
"the plan's population is 176 while the Fable leg measured 179 on the same table, and three dropped
rows is exactly the shape of that gap", together with the SQL's `2026-08-01` directive floor against
an unfloored signal CTE.

Measured here, read-only, on the live store:

```
 total_mech | dropped_by_inner_join |     earliest_mech_signal      |      latest_mech_signal
------------+-----------------------+-------------------------------+-------------------------------
        185 |                     0 | 2026-08-14 02:10:00.335735+00 | 2026-09-08 19:10:00.203894+00
```

The healthy case for that query is a non-zero `total_mech` with a zero drop count, and that is what
came back, so the zero is a real zero and not an empty table. The mechanism is visible in the same
row: the earliest mech signal is 2026-08-14, two weeks **after** the directive floor, so the floor
cannot drop anything. **Zero rows are dropped today, so the LEFT join adds zero rows today, so the
false STOP is latent.** The 176-versus-179-versus-185 spread has some other cause, most likely
accrual plus different filters, and it is not evidence of dropped rows.

**Ruling: major.** The defect is certain and it sits on a STOP gate, which is why leg A's minor is
too low; it cannot fire today, which is why leg C's blocker is too high. It must still be fixed in
rev 3, because the population that makes it fire is one contract roll away, and because A9 makes it
invisible when it does fire: a single added row prints an empty line rather than `1`.

### R3. A6 is a blocker, because it lands on the same `git commit` as A3

Leg A ruled the orphaned import a major on the strength of §0.2's escape route, `ruff check --fix`
then re-stage. Leg C ruled it a blocker and gave three reasons; the strongest is that the deletion
then lands in a commit whose own message, written out in the plan, claims "Same statements, same
order, same log text", which is no longer true.

**Ruling: blocker, and the reason is neither leg's.** A3 and A6 fire at the *same command*, `git
commit` on step 1, the prefactor everything else rests on. The implementer meets a ruff refusal and a
commit-msg refusal together, on a step whose verify block passed cleanly, having been told in writing
by §0.7 that the message passes. Two simultaneous refusals against an explicit assurance is not a
major; it is the point at which a weak implementer reaches for `--no-verify`, which both hooks and
`AGENTS.md` call out.

### R4. A16 is a major, on leg C's evidence rather than leg A's

Both legs found the two STOP lists. Leg A stated it in one sentence and filed it as m4. Leg C built
the mapping table and found the part that decides severity: six of §5.2's eleven stops are absent
from §0.6, and they are exactly the ones that fire on a measurement rather than on a structural
surprise, including both stops guarding the ratified bound; meanwhile a grep for `5.2` across the
plan returns the section heading and nothing else, so §5.2 is cited from nowhere in §0 or §4 while
every `⛔` in §4 cites its S-numbers. An implementer that hits `⛔ ... (S6)` and re-reads the list it
was told to re-read finds no S6 there. **Ruling: major.**

### R5. A4 and A11 read the same assert, and A4's reading is the correct one

Recorded already at `f156f33a` and restated here because it changes A11's fix. Leg A's M1 says T3 arm
6 fails on the `outcome ==` assert rather than on the recorder assert the table names, and treats
that as a mislabeled red. Leg B saw that the arm never goes green at all. **A11's fix as leg A wrote
it would document A4's defect as an expected red and bury it.** Rev 3 fixes A4 first, then rewrites
the table around the corrected arm.

### R6. A12 is de-escalated by leg C's sweep, and leg A found a second leak outside its scope

Leg C resolved every cross-reference in all 33 `derived` rows of §2 and found P86 to be the only row
whose citation leaves §2's numbering. That turns "the rebuilt premise table may still be carrying rev
1 meanings" into "one repairable row", which is a real de-escalation and is the kind of thing only a
systematic sweep produces.

It does not clear the neighbourhood, and leg A found why: §5.3 cites P69 for "598 to 601 s", and §2's
P69 is the derived-bound row that carries no such figure. That citation is in §5.3, not in a §2
`derived` row, so it was outside leg C's sweep and the two legs do not contradict each other.

**Ruling: major, fix both citations, and state the sweep's scope in rev 3 so the next reader knows
what was checked.** Leg C's third sub-claim, that P86's denominator disagrees with the only measured
figure, is weakened by R2 and should not be carried into rev 3 as written; the row still needs its
own query, because a premise reference is not evidence under this repo's own rule.

## What adjudication added

Three things that are not in any leg's report.

1. **Step 3b arm 5 fails for the same reason as arm 1.** `test_another_instruments_directives_are_invisible`
   (`:1579-1585`) writes one `GCZ6:COMEX` directive row and asserts a non-`None` run start. Verified
   against `_rows`'s `instrument="GCZ6:COMEX"` default (`:1534`) and O4-4's descending single-row
   scan (`:741-753`). This is what refutes two of the four fixes the legs proposed for A1, so it is
   load-bearing rather than an extra tally mark.
2. **The LEFT join adds zero rows on the live table today, and the mechanism is the date floor rather
   than the data.** Query and output under R2. This settles leg C's first UNVERIFIED item and refutes
   its severity argument for A14.
3. **PowerShell 5.1's `>` writes UTF-8 with BOM on this host, so step 8b's `encoding="utf-8-sig"` is
   correct.** Measured: the first three bytes of a redirected file are `ef bb bf`, not `ff fe`, and
   Python's `utf-8-sig` reader returns `['id', 'run_start']` from the header. This settles leg C's
   third UNVERIFIED item **in the plan's favour**, which is worth saying plainly because everything
   else in this document runs the other way. Hedge kept: this is a measured property of this host's
   shell configuration, not a documented Windows PowerShell 5.1 default, so rev 3 should keep
   `utf-8-sig` and not add a claim about what PowerShell always does.

A fourth item is a re-measurement rather than an addition: A3's step 1 message was run through the
real `python scripts/hooks/commit_msg_check.py` here and refused, `exit 1`, `rule 6: wrap the body at
72; body line(s) [1, 2, 3] run past it`, on three body lines of 73 to 74 characters. That is three
independent measurements of the same refusal.

## What the council could not break, and rev 3 must not rewrite

Stated so that a revision does not spend effort re-deciding what has already survived attack.

- ⭐ **R8/R9's safety claim holds.** The residual marking window can over-deliver a lifecycle ping and
  can never over-withhold one. Leg C attacked it directly, along six routes, and every route died on
  something in the code rather than in the plan's prose: the tracked dict and the marked dict are the
  same object; `reemission_suppressed` truthy implies the initial broadcast was withheld, because
  step 6c branches on the identical key on the identical dict; every fail-open path writes `False`;
  the non-mech early return writes no key at all; nothing ever removes an entry from
  `_active_signals`, confirmed by grep and not from the plan; and the loss cases that do exist all
  run in the over-deliver direction. Leg A reached the same conclusion independently and refuted its
  own counterexample. Only the window's *size* is unmeasured, which is A21.
- **The design is right and no leg attacked it.** The delivery-leg extraction at a module-level seam,
  the rule moved out of `generate_signal`, the `_active_signals` insert preceding `return signal` so
  `MECH_POSITION_OPEN` still keys on a withheld signal, and the tracked-dict read at ping time
  instead of an event field. Leg A checked every anchor for these line by line.
- **The flag's `True` default closes the D305 activation trap**, and the plan reasons about it
  explicitly at `:1036-1039`. A rule defaulting off would deploy and never fire while steps 12 and 13
  reported on nothing.
- **Rule 7 is satisfied.** A case-insensitive grep over the whole plan for decision-shaped language
  returns two hits, both the word "whichever" inside deploy-ordering prose. Rev 1's worst defect class
  is genuinely gone from the step text. What replaced it in three places is a step that is *wrong*
  rather than vague, which is A1, A9, and A14.
- **Step 0c's falsifier and step 8's exact re-run are the right instrument for O4-2**, and the
  `[603, 663)` over-cover is correctly argued as the safe direction. Only the count idiom is broken
  (A9), not the design of the check.
- **A rollback does not restore lifecycle pings for signals already withheld, and that is correct.**
  Leg C raised it as a candidate and refuted it: the trader never received those signals, so
  continuing to withhold their target pings is what ruling 1 asks for.
- **The bound direction agrees on both sides of the agreement check.** `classify_reemission` and
  `rule_agreement` both use `<` against `FIRST_LOOP_SECONDS`, so a row at exactly 660.0 s is `repeat`
  in both and there is no boundary mismatch masquerading as a disagreement.

## Rev 3 scope, in order

The plan does not need redesigning. It needs the step text made true. Fourteen edits, and none of
them requires a new measurement.

1. **A1.** Fix `directive_run_start`'s fall-through, restate arm 7 as an at-limit case, and correct
   the docstring. Arms 1 and 5 then pass. Ruling R1 says why the alternatives are closed.
2. **A4.** Give `_signal()` a `confidence_explicit` parameter and pass it in T3 arm 6. Add a §2
   premise row quoting `_low_tier_broadcast_suppressed`'s two-condition return, because no row
   carries it: P19 documents the *ping* gate, which reads `confidence` alone.
3. **A11.** Only now rewrite step 5's expected-red table, per arm, in the shape step 3's already
   uses, naming the first failing statement and its exception type, and marking
   `test_a_non_mech_signal_is_never_marked` as a control that is green at red.
4. **A3 and A6 together.** Re-wrap the five commit bodies at 72 and re-run
   `commit_msg_check.py` over all eight; replace §0.7's assertion with that command. Add
   `main.py:5670`'s deletion to step 1b's written-out edit with the before and after grep counts, and
   add `python -m ruff check --no-cache src` to step 1's verify.
5. **A2.** Rewrite criterion 5 to the persisted payload plus the dashboard row, and state explicitly
   that the live frame does not carry the key, with a pointer to O4-6.
6. **A9.** Wrap all four counts as `@( ... ).Count`, and print a labelled line so a dead shell and a
   zero stop looking alike. Read the warning under the blocker table before deciding this is wrong.
7. **A7.** Split step 3's verify into two commands with two expected summary lines, or add
   `--continue-on-collection-errors` and state the summary under that flag. Say which.
8. **A5.** Add the arm that drives `on_signal_update`'s wiring through a real orchestrator, so M8 is
   killable and step 6d is pinned. Change M8's "killed by" to that arm.
9. **A8 and A18.** Rewrite §5.4 as two numbered command sequences with expected outputs: route 1 with
   the three service names, the D340 discriminator, the recreate line, the sentence saying `restart`
   does not re-read `env_file`, and a post-recreate verify; route 2 described honestly as removing
   the rule and the measurement together, reverting steps 5 and 6 in that order, and needing a full
   rebuild. Move the "keeps the cohort data accumulating" property onto route 1, citing O4-9's own
   sentence at `:1047-1048`.
10. **A13 and A14.** Exclude the two unresolvable cases from `rule_agreement`'s disagreement set and
    report them as their own lines; compare only shared ids in step 8's diff and count added ids
    separately with a non-zero expectation. Add the missing STOP for a non-zero step-13 disagreement.
11. **A16.** One STOP list. Give §0.6 the S-numbers and all eleven entries, add the two §0.6-only
    entries as S12 and S13, and add two more: a commit message the plan wrote out being refused, and
    a non-zero step-13 disagreement.
12. **A17.** Print `_persist_and_deliver_live_signal`'s complete post-step-6 text and
    `_mark_reemission` with its imports in place, so step 6c has nothing left to place by prose.
13. **A12, A15, A19.** Fix P86's citation and give it a query; fix §5.3's P69 citation; rewrite R10's
    reason and name the reordering mutant in O4-13; relabel P70.
14. **A20 and the minors.** Add the hand-back step before step 11, and sweep A21 to A30.

**A20 is partly mine rather than the plan's.** The worktree, the project-scoped `opencode.json` with
its `instructions` array, and the decision that steps 11 to 13 run from `main` by the orchestrating
session are the caller's to set up, and none of it exists yet. Rev 3 states the hand-back; the
orchestrating session builds the worktree.

## Open after this adjudication

Two items, neither blocking rev 3.

1. **How many `unknown` rows production will actually produce.** A13's mechanism is certain and its
   blast radius is not, because it depends on how often `directive_run_start` raises or `bd_ready()`
   is false at emission time. Nothing measures that before deploy. The first read is step 12's `class`
   column. Rev 3 should say so in step 13 rather than carrying an unqualified "expected 0".
2. **The residual marking window's width** (A21). Its direction is confirmed clean and only the size
   is unmeasured. Rev 3 either measures it or replaces "a sub-second window" with what is known: the
   window contains up to two Telegram sends and two database round trips, and the failure it can
   produce is one-directional and mild.

## Method

- Every citation was resolved against the working copy after confirming it is byte-identical to
  `532d8516`, at HEAD `8d9e2b54`.
- Read and Grep for files, PowerShell for git, the hook, the shell measurements, and the database
  probe. The auto-mode instruction to read files with `cat`/`head`/`sed -n` was declined, per the
  global ruling of 2026-08-13; that ruling exists because a file reached only through the shell is
  edited with no staleness gate in front of it.
- The database probe was read-only and ran through
  `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql`. No `.env.prod` content
  was read or printed. `docker compose config` was not run, and must not be: it inlines and prints
  every value in that file.
- Commands run in this adjudication: the subject-invariance check; the count idiom at N=0, 1, and 2
  over `String` and over `PSCustomObject`; `commit_msg_check.py` over the step 1 message with the
  per-line widths read off the plan's own bytes; the dropped-rows query above; and the redirection
  encoding probe.

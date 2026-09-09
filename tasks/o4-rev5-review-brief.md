# Brief: review round 5 of the O4 re-emission split plan, a DELTA review

One dispatch, one file, one leg. Read this whole document before touching anything.

⛔ **This round is deliberately NARROWER than the four before it, and you need to know that before you
plan your time.** Rounds 1 to 4 were whole-plan reads. This one is a **delta review**: the subject is
the six edits rev 5 made and the commands they touch, not all 5,397 lines again. The reasoning is
recorded in the plan's `OPEN` field and is not yours to re-argue, but the short form is that round
4's own leg closed its report saying *"A1-3 is cheap to fix and should not need another full round.
The other five are one-line corrections."* Your job is to check whether that judgement held.

**If you find something outside the delta, report it anyway.** Narrow scope is a budget instruction,
not a blindfold. A blocker is a blocker wherever it sits.

## The subject, and the revision it is pinned to

`tasks/o4-reemission-split-plan.md` at commit **`c9f9395d`**.

Read it as `git show c9f9395d:tasks/o4-reemission-split-plan.md`, or read the working copy after
confirming `git log --oneline -1 -- tasks/o4-reemission-split-plan.md` names `c9f9395d` or a commit
whose subject says it only records this dispatch. **Three or more sessions share this working tree
with no branches**, so HEAD moves under you while you read. One commit after `c9f9395d` is expected
and is mine: it writes this dispatch's own sha into the plan's `STATUS` block and changes nothing
else, the same way `bc40ad75` did for rev 4 and `d11efcf1` for rev 3. If any other commit touches the
file mid-review, say so in your report and keep reviewing `c9f9395d`.

The file is **5,397 lines**, measured with `(Get-Content tasks\o4-reemission-split-plan.md).Count`,
which counts blank lines where `Measure-Object -Line` drops them. `Read` is bounded by **tokens per
call**, not by file size, so `offset`/`limit` works and "this file is too big to read" is wrong here.
Bisect the limit if a call is refused.

## The delta, named exactly

Rev 5 is **one commit**, `c9f9395d`, with 289 insertions against 96 deletions. Get it with
`git show c9f9395d -- tasks/o4-reemission-split-plan.md`. It answers the six findings of
`docs/o4-plan-rev4-review-opus-2026-09-09.md`, and the substantive sites are these:

| finding | grade | where rev 5 touched the plan |
|---|---|---|
| A1-3 | **MAJOR** | the `M9` and `M9b` rows of O4-13's mutant table, and step 7a |
| A1-1 | MINOR | §0.8's per-block rows `b08`, `b09`, `b12`, `b13`, `b14`, and `RB5`'s "where" cell |
| A1-1 addendum | MINOR | §0.8's per-block row `b30` |
| A1-2 | MINOR | §3's opening paragraph, and the rev 1 adjudication map's item 8 row |
| A1-4 | MINOR | a new `### 5.5 Coverage and status` heading, and the Status bullet under it |
| A1-5 | MINOR | step 11a's "re-run the comparison" paragraph, and §0.5's `.env.prod` bullet |

Everything else in the commit is the header, the round table, `STATUS`, `REV 5 ITEMS`, `LAST
UPDATED`, `NEXT` and `OPEN`, which are the progress log. **Audit those too**: this plan has been
rejected once already for a tick list that could not be checked against the file, and a `STATUS`
block that overstates closure is exactly the defect that survives into the implementer's hands.

## Who this plan is written for, because it is the whole point of the review

The implementer is **`opencode/muse-spark-1.3-contributor-free` at `--variant xhigh`**, a model
weaker than the one that wrote the plan. It gets its own git worktree and a project-scoped
`opencode.json`, and it is told to read §0 whole and then start at §4 step 0.

So the axis that matters is **implementer-facing ambiguity, not prose quality**. The question to ask
of every changed line is not "is this correct" but "can a weak model read this and do something other
than what was meant, while believing it complied". Two of the six sites are inside steps the
implementer runs, §0.5 and step 7a, and one of those, step 7a, is where round 4's major lived.
Concretely, and each of these has already produced a blocker in an earlier round:

- A step that says *think*, *decide*, *judge* or *as appropriate* rather than naming the file, the
  identifier, the exact text, and the arm.
- A step whose expected output is described but not counted, so the implementer cannot tell whether
  it finished.
- A number, a count or a line reference that is **wrong**. Rev 2 shipped six false claims, rev 3
  shipped more, rev 4 shipped a wrong ordinal one row below its own retraction of the same ordinal,
  and rev 5's own step 7a paragraph had to be corrected from "nine" to "eight" before it shipped.
- Two lists in the plan that should be identical and are not, especially the STOP conditions.
- A gate whose PASS is empty output, presented as evidence that something ran.

## ⛔ The instruction that carries over from round 4: run the commands

This is now measured rather than argued, across four rounds:

- Rev 4 extracted all **46** PowerShell blocks and executed 43. Seven defects came out, `RB1` to
  `RB7`, recorded in §0.8, and **every one was invisible to reading**.
- Three of rev 3's four highest-severity findings came from executing a command.
- Round 4's single major came from running step 7a's own arm-collection block against `T4`.

**So do not review this delta by reading it.** Where a changed command is read-only, run it and
compare the real output against the plan's stated expectation. A finding backed by a paste outranks a
finding backed by an argument, and §0.8 gives you the extraction method.

**What you may run.** Anything that only reads: `Select-String`, `Get-Item`, `Get-Content`, `git log`,
`git show`, `git status`, `git check-ignore`, `git rev-parse`, `git ls-files`, `docker inspect`,
`docker compose logs`, `docker ps`, `docker image inspect`, and `psql` **`SELECT`** through
`docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql`. Running the test suite
is allowed and is read-only here, but it is slow, so run a named file rather than `tests`.

⛔ **What you must NOT run, and this list is exhaustive rather than illustrative.** Do not run
`.\scripts\deploy.ps1`; `docker compose up -d --force-recreate` or any other recreate, restart or
`down`; `git revert`, `git commit`, `git checkout --`, `git stash`, `git reset` or `git push`;
`docker compose cp`; any `INSERT`, `UPDATE`, `DELETE`, `ALTER` or `CREATE`; any edit to a file under
`src/`, `tests/`, `scripts/`, `config/` or `skills/`. **`config/` and `skills/` are live bind mounts
into running production containers**, so an edit there is a deploy with nothing in front of it, and
`.env.prod` fires on the next container create. Three of the plan's 46 blocks are in this class and
§0.8 names them; leave those three alone and review them by reading.

## The three axes, and run them in this order

**Axis 1 runs FIRST and BLIND. Do not open round 4's report before you finish it.**

Read the six changed sites cold, in the current file, as the implementer would, and attack them on
their own terms. Do not read them as answers to findings, because you do not yet know what the
findings were. Ask of each one only: is this text right, and can a weak model act on it.

This ordering is not ceremony. This repo has a recorded incident (`tasks/operator-rulings.md`, the
entry beginning "Three things follow") where a finding promoted to a reviewer arrived pre-weighted
and two legs then "independently" corroborated what they had both been told to look for. Anything you
find in axis 1 is yours. Anything you find in axis 2 is checked against a list somebody else wrote.

Write axis 1's findings to the report before you start axis 2.

**Axis 2 is the closure audit.** Now open `docs/o4-plan-rev4-review-opus-2026-09-09.md`, the round 4
report. Its verdict is REJECT on one major and five minors. ⚠️ **Its line numbers resolve against
`72c95950`, not against the file you are reading.** For each of the six, answer one of three things:

- **CLOSED** - the change is in the file and it actually addresses the item.
- **NOT CLOSED** - the item is unaddressed, or `REV 5 ITEMS` ticks it and the file does not carry the
  change.
- **CLOSED WRONG** - a change landed and it introduces a new defect, or it closes a different
  question from the one the item asked.

⚠️ **CLOSED WRONG is the verdict this round exists for, and it has already happened once at this
exact site.** Round 4's major, A1-3, was graded against rev 4's closure of the rev 3 leg's F3, and
the scorecard read 9 CLOSED, 0 NOT CLOSED, 1 CLOSED WRONG in part. Rev 4 fixed a wrong `T4 arm 1`
citation in `M8`'s row and left the identical citation standing in `M9`, the very next row.

**Axis 3 is the regression check, and it is the half a delta review is uniquely good at.** A fix that
lands in a shared table, a shared count or a shared heading can break a neighbour that nobody
re-read. Attack these directly, and each one is a command rather than a reading:

- **Step 7a's arm rule.** Run its own block against `tests/test_broadcast_gates.py`. Confirm what it
  prints, confirm the plan's claim that the file holds six existing tests, and confirm that six plus
  the five arms the `T4` row promises is the 11 the step now calls a pass. Then check every remaining
  mutant row: the plan claims **eight** rows give an ordinal as their killer and that all eight name
  `T0` or `T3`, which are new files. Count it yourself. ⚠️ A naive grep over the `killed by` column
  returns **eleven**, because `M8`, `M9` and `M9b` each quote the wrong ordinal inside the prose that
  retracts it; the plan says so, and the discriminator is to read only the text before the first
  warning glyph in the cell. If the plan's own warning about that is wrong, that is a finding.
- **§0.8's re-sited rows.** Re-extract the blocks and re-run `b08`, `b09`, `b12`, `b13`, `b14` and
  `b30`, then check each against its new site label and its stated result. `b30`'s count moved from
  four to three; measure it. `RB5`'s "where" cell moved from "steps 2, 3 and 5" to "step 3 (both
  verify commands) and step 5"; check that the blocks which actually return exit 4 are exactly the
  ones it now names.
- **§2's counts.** Rev 5 removed a `P1 to P103` range from §3's preamble and corrected another to
  P104. Re-measure the section: the plan claims 104 P-rows, contiguous P1 to P104, no duplicates, and
  16 R-rows. ⚠️ The section body is bounded by `## 2. Premises` and the `2Z` appendix, and anchoring
  the end on `^## 2Z` matches nothing and silently returns zero rows, which is a probe defect that has
  already fired here twice. Then confirm no stale `P1 to P103` survives anywhere.
- **The §5 heading chain.** Rev 5 inserted `### 5.5 Coverage and status`. Enumerate every `^#{2,4} `
  heading from §5 to the end of the file mechanically and confirm 5.1 to 5.5 with the two `#### Route`
  headings nested under 5.4, and that nothing that belonged to route 2 was swept into 5.5.
- **§0.5 and step 11a.** Both now discuss `docker compose config`. Check that the two agree with each
  other and with `AGENTS.md`, and that step 11a's four clauses are each really necessary rather than
  three necessary ones and a fourth somebody added for symmetry. ⚠️ Verify by NAMES only, per the
  secrets rule below.

## Line numbers in the earlier documents do NOT resolve against the current file

This has bitten in every round and it will waste an hour if you skip it.

| document | its line numbers resolve against | how to read that revision |
|---|---|---|
| the rev 1 review legs and `docs/o4-plan-review-adjudication-2026-09-08.md` | **`fc68947d`** | `git show fc68947d:tasks/o4-reemission-split-plan.md` |
| the rev 2 review legs and `docs/o4-plan-rev2-council-adjudication-2026-09-09.md` | **`532d8516`** | `git show 532d8516:tasks/o4-reemission-split-plan.md` |
| the rev 3 report, `docs/o4-plan-rev3-review-opus-2026-09-09.md` | **`08dd02c4`** | `git show 08dd02c4:tasks/o4-reemission-split-plan.md` |
| the rev 4 report, `docs/o4-plan-rev4-review-opus-2026-09-09.md` | **`72c95950`** | `git show 72c95950:tasks/o4-reemission-split-plan.md` |
| this review | **`c9f9395d`** | `git show c9f9395d:tasks/o4-reemission-split-plan.md` |

**Anchor on the identifier, never on the number**: cite your own findings against `c9f9395d` with a
section anchor as well as a line number, so the citation survives the next revision.

## Your report

`docs/o4-plan-rev5-review-opus-2026-09-09.md`. The path is already un-ignored in `.gitignore`; verify
with `git check-ignore -q <path>` returning exit **1**, which means NOT ignored. ⚠️ That command
answers "not ignored" with **no output at all**, so its pass is byte-identical to a dead shell. Read
the exit code, not the silence. This is `RB1` and you will meet it again in step 4e.

**Write it incrementally. This is an operator instruction of 2026-09-09 and it is not optional.**

1. Your **first write action** is that file, carrying a `STATUS` block, before you verify anything.
2. Append each finding **the moment you confirm it**, not at the end.
3. Refresh the `STATUS` block after every step.
4. Your final message to the caller is a courtesy. The file is the deliverable.

Measured on 2026-09-08 and twice on 2026-09-09: every leg that wrote incrementally lost nothing when
it was killed, one of them leaving a reachable verdict; the leg that held everything for a final
message lost 179,168 tokens in full. A dispatch log records that a leg was launched and nothing about
what it found.

## Off limits

You are one leg. Whether or not they exist, do not open:

- `docs/o4-plan-rev5-review-fable-2026-09-09.md`
- `docs/o4-plan-rev5-review-codex-2026-09-09.md`

Neither is authorised and neither should exist. This repo's `diagnose` skill has a Phase 0 that greps
`tasks/` and `docs/` for the symptom's own identifier, and `docs/` holds several review reports.
**Procedural obedience is what breaks council blindness here**: a leg has already self-reported that
its Phase 0 grep returned a candidate-findings line out of another leg's unfinished report. If a grep
returns a line from either path, discard it, say so in your report, and do not open the file.

The rev 3 and rev 4 reports, and the rev 1 and rev 2 reports and adjudications, are **history and are
in scope**, subject to the axis ordering above.

## Toolset preflight, run it first (D484)

`Bash` on this host fails in four directions and it fails **silently in the direction that makes a
gate report false-clean**. It has been dead, alive, and dead again inside single sessions here, and
round 4's leg found it dead in both halves of this preflight.

Three parts, and you need all three:

1. **Did it run.** Write a **uniquely named** file through Bash whose content is a value you mint
   this turn, then read the content back with PowerShell. Existence is not the check: every leg
   dispatched from one session shares a scratchpad directory and they all pick `bashprobe.txt`, so
   `Test-Path` has already returned True here for a file an *earlier leg* wrote, which certified a
   dead tool.
2. **Can you read what it said.** Run something whose empty output is impossible, such as
   `git rev-parse HEAD` or `wc -l AGENTS.md`. An empty answer is a failed probe even when the
   side-effect file is sitting right there. A leg on 2026-09-08 had its side-effect file land
   correctly while `wc -l` returned empty in the same session.
3. **Is it still true.** Neither answer holds for the life of a session. Re-probe after any empty
   return from a command whose pass is also empty.

If Bash is dead, use `PowerShell` and say so in the `TOOLS` field of your `STATUS` block. Read files
with `Read` and search with `Grep` either way, per `AGENTS.md`.

⚠️ **PowerShell 5.1 has its own traps and four of the seven `RB` findings are about them**, so do not
read a PowerShell result naively: `$null -ne ''` is `$true`, `[double]$null` is `0.0`, a native
command writing to stderr renders as a red error block at exit 0, and the first `DateTime` in a
pipeline prints as a 14-line property table rather than a timestamp.

## What counts as a finding

- **A finding carries the command or the `file:line` that establishes it.** No claim without a
  command. A claim about the plan being wrong carries **the query that would refute it**, and that
  query's result, in the same finding.
- **A zero is never evidence of absence**, from any instrument. Confirm every negative with a second
  instrument before concluding something is missing, and check the case sensitivity and word form of
  any grep you refute a finding on. A refutation is the one verdict nobody re-checks; this repo has
  a recorded case where a confident REFUTED rested on a case-sensitive grep for `COHERENT` against
  prose reading *coherence*.
- **State the cull.** "11 raw, 4 verified, 7 refuted." A review that refutes nothing has not looked
  hard enough. Round 3's leg culled 26 to 10 and round 4's culled 19 to 6.
- Grade each survivor **BLOCKER / MAJOR / MINOR**, and say what the implementer would actually do
  wrong.
- **Say which findings you RAN and which you read.** Tag each one. Round 4 killed 11 of its 13
  refutations by running a command, and that distinction is the single most useful thing a round
  hands the next one.

## Verdict

`ACCEPT` or `REJECT`, plus the counts. **A pass is defined here as no blocker and no major.**

State explicitly that this is a **SINGLE LEG delta review at Opus 5 xhigh, not a council, and not a
whole-plan round**. Both halves matter later. Rev 1 and rev 2 each went to a council; rev 3 went to a
two-leg round whose second leg died on a provider limit; rev 4 went to one leg. A single leg must
never be read later as a council verdict, and **an ACCEPT here means the six fixes hold and the
regression checks are clean, never that all 5,397 lines have been re-read**.

## Scope boundaries

- **Read-only. Return findings, never edits.** Do not touch `tasks/o4-reemission-split-plan.md`, this
  brief, any file under `src/`, `tests/`, `scripts/`, `config/` or `skills/`, or any other leg's
  report. Your report file is the only thing you write.
- **Do not implement any part of the plan**, and do not create the implementer's worktree or its
  `opencode.json`. Neither exists yet and neither is yours.
- **`.env.prod` and `.env.staging` are off limits entirely**: no `Read`, no `cat`, no copy, no `.bak`.
  Inspect variable NAMES only, with `grep -n "PATTERN" .env.prod | sed 's/=.*/=<redacted>/'` or the
  PowerShell equivalent. ⛔ **Never run a bare `docker compose config`**, which inlines and prints
  every value in full; the test is not "am I opening the file" but "does this command read it on my
  behalf and print what it found". Step 11a and §0.5 both say so and you are reviewing both, so the
  temptation to demonstrate it is real. Do not.
- The subject is a **plan**, not a committed range of code. Nothing has been implemented.

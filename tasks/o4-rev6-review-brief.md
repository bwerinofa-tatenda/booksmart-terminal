# Brief: review round 6 of the O4 re-emission split plan

One dispatch, one file, one leg. Read this whole document before touching anything.

⛔ **This round carries an EXTRA axis that the round before it did not finish, so read the axis list
before you plan your time.** Round 5 was a narrow delta review at Opus 5 `xhigh`. It completed its
blind read and its regression checks and then died on a provider weekly limit at the top of its
closure audit, which therefore never ran. That audit is **axis 3 here**, unchanged in substance, and
it is the reason this round is four axes rather than three.

**If you find something outside a named axis, report it anyway.** A scope is a budget instruction,
not a blindfold. A blocker is a blocker wherever it sits.

## Who you are and why you were chosen

You are **Codex `gpt-6-astra` at `model_reasoning_effort=xhigh`**, and you are the only leg. Every
round of this plan so far has been reviewed by an Anthropic model; you are a different family, so
your blindness to the four earlier legs' reasoning is a property of the transport rather than of
your discipline. That is the whole value of this dispatch and it is why the axis ordering below is
not negotiable.

⚠️ **You were reserved for the post-implementation code review at step 10b and are being spent here
instead.** That reallocation is recorded in the plan and is not yours to re-argue. It does mean this
is the only outside-family read this plan will get before it reaches an implementer.

## The subject, and the revision it is pinned to

`tasks/o4-reemission-split-plan.md` at commit **`2d614248`**.

Read it as `git show 2d614248:tasks/o4-reemission-split-plan.md`, or read the working copy after
confirming `git log --oneline -1 -- tasks/o4-reemission-split-plan.md` names `2d614248` or a commit
whose subject says it only records this dispatch. **Three or more sessions share this working tree
with no branches**, so HEAD moves under you while you read. One commit after `2d614248` is expected
and is mine: it writes this dispatch into the plan's `STATUS` and `NEXT` fields and changes nothing
else. If any other commit touches the file mid-review, say so in your report and keep reviewing
`2d614248`.

The file is **5,649 lines**, measured with `(Get-Content tasks\o4-reemission-split-plan.md).Count`,
which counts blank lines where `Measure-Object -Line` drops them.

**Rev 6 is two commits and only the first has substance:**

| commit | what it is | size |
|---|---|---|
| `e5a9b41e` | rev 6 itself, answering all eight findings of round 5 | 285 insertions, 72 deletions |
| `2d614248` | the sha record only: it writes `e5a9b41e` into `STATUS` and `NEXT` and changes nothing else | 12 insertions, 3 deletions |

Get the substantive diff with `git show e5a9b41e -- tasks/o4-reemission-split-plan.md`.

## The delta, named exactly

Rev 6 answers the eight findings of `docs/o4-plan-rev5-review-opus-2026-09-09.md`. The substantive
sites are these:

| finding | grade | where rev 6 touched the plan |
|---|---|---|
| A1-M1 | **MAJOR** | step 7a's `⛔` count paragraph, replaced by a rule plus a four-column table of pass counts |
| A1-m2 | MINOR | step 7a's `🔑` ordinal paragraph, replaced by a five-row resolution table |
| A1-m1 | MINOR | the "What changed in rev 5" sentence at the top of the file |
| A1-m3 | MINOR | §5.5's Status bullet |
| A1-m4 | MINOR | §3's opening paragraph |
| A1-m5 | MINOR | the `STATUS` block's open-call sentence |
| A1-m6 | MINOR | step 11a's "re-run the comparison" paragraph |
| A1-m7 | MINOR | step 11a's expected-output line, the one immediately under the four-read block |

Everything else in `e5a9b41e` is the header, the round table, `STATUS`, the new `REV 6 ITEMS`,
`LAST UPDATED`, `NEXT`, `OPEN`, and two retraction notes added inside `REV 5 ITEMS` so a superseded
box does not read as a live instruction. **Audit those too**: this plan has been rejected once
already for a tick list that could not be checked against the file, and a `STATUS` block that
overstates closure is exactly the defect that survives into the implementer's hands.

## ⛔ The one thing to attack first, because I changed a number the reviewer gave me

Round 5's major said step 7a's extend arithmetic was wrong. I agreed and fixed it. **I also
disagreed with the report's own arithmetic and shipped my number instead of its number**, and if I
am wrong then rev 6 has put a false STOP into the exact step the finding was raised against.

The report says `tests/test_specialist_live_runtime.py` passes at **36 + 3 = 39**, counting one arm
per `T` entry. I say **36 + 4 = 40**, because step 2 writes `T5` as two functions rather than one.
The plan now states 40 as a pass condition.

**Settle it with the command, not by reading either of us.** Count what step 2 and step 5e actually
append to that file, count what the T table says, run step 7a's own arm block against the file as it
stands today, and say which number is right. Do the same for the other two rows of that table, 11
and 31. A wrong number here is a **blocker**, not a minor: the implementer stops on it, the S5 text
tells them they have the wrong file, and they have no way to tell that the plan is what is wrong.

## Who this plan is written for, because it is the whole point of the review

The implementer is **`opencode/muse-spark-1.3-contributor-free` at `--variant xhigh`**, a model
weaker than the one that wrote the plan. It gets its own git worktree and a project-scoped
`opencode.json`, and it is told to read §0 whole and then start at §4 step 0.

So the axis that matters is **implementer-facing ambiguity, not prose quality**. The question to ask
of every changed line is not "is this correct" but "can a weak model read this and do something
other than what was meant, while believing it complied". Concretely, and each of these has already
produced a blocker in an earlier round:

- A step that says *think*, *decide*, *judge* or *as appropriate* rather than naming the file, the
  identifier, the exact text, and the arm.
- A step whose expected output is described but not counted, so the implementer cannot tell whether
  it finished.
- A number, a count or a line reference that is **wrong**. Rev 2 shipped six false claims; rev 4
  shipped a wrong ordinal one row below its own retraction of the same ordinal; rev 5 shipped a
  false "exactly one extend" while fixing that very ordinal; and rev 6 has now overruled its own
  reviewer on a count.
- Two lists in the plan that should be identical and are not, especially the STOP conditions.
- A gate whose PASS is empty output, presented as evidence that something ran.

## ⛔ The instruction that carries over from every round: run the commands

This is measured rather than argued, across five rounds:

- Rev 4 extracted all **46** PowerShell blocks and executed 43. Seven defects came out, `RB1` to
  `RB7`, recorded in §0.8, and **every one was invisible to reading**.
- Three of rev 3's four highest-severity findings came from executing a command.
- Round 4's single major came from running step 7a's own arm-collection block against `T4`.
- Six of round 5's eight findings are tagged `RAN`, including its major; the two tagged `READ` are
  the two the report itself calls its weakest.

**So do not review this delta by reading it.** Where a changed command is read-only, run it and
compare the real output against the plan's stated expectation. A finding backed by a paste outranks
a finding backed by an argument, and §0.8 gives you the extraction method.

**What you may run.** Anything that only reads: `Select-String`, `Get-Item`, `Get-Content`,
`git log`, `git show`, `git status`, `git check-ignore`, `git rev-parse`, `git ls-files`,
`docker inspect`, `docker compose logs`, `docker ps`, `docker image inspect`, and `psql`
**`SELECT`** through `docker compose --env-file .env.prod -p booksmart exec -T timescaledb psql`.
Running the test suite is allowed and is read-only here, but it is slow, so run a named file rather
than `tests`. `python -m pytest <file> --collect-only -q` is the workhorse for this round and costs
almost nothing.

⛔ **What you must NOT run, and this list is exhaustive rather than illustrative.** Do not run
`.\scripts\deploy.ps1`; `docker compose up -d --force-recreate` or any other recreate, restart or
`down`; `git revert`, `git commit`, `git checkout --`, `git stash`, `git reset` or `git push`;
`docker compose cp`; any `INSERT`, `UPDATE`, `DELETE`, `ALTER` or `CREATE`; any edit to a file under
`src/`, `tests/`, `scripts/`, `config/` or `skills/`. **`config/` and `skills/` are live bind mounts
into running production containers**, so an edit there is a deploy with nothing in front of it, and
`.env.prod` fires on the next container create. Three of the plan's 46 blocks are in this class and
§0.8 names them; leave those three alone and review them by reading.

## The four axes, and run them in this order

**Axis 1 runs FIRST and BLIND. Do not open round 5's or round 4's report before you finish it.**

Read the eight changed sites cold, in the current file, as the implementer would, and attack them on
their own terms. Do not read them as answers to findings, because you do not yet know what the
findings were. Ask of each one only: is this text right, and can a weak model act on it.

This ordering is not ceremony. This repo has a recorded incident (`tasks/operator-rulings.md`, the
entry beginning "Three things follow") where a finding promoted to a reviewer arrived pre-weighted
and two legs then "independently" corroborated what they had both been told to look for. Anything
you find in axis 1 is yours. Anything you find in axes 2 and 3 is checked against a list somebody
else wrote.

Write axis 1's findings to the report before you start axis 2.

**Axis 2 is the closure audit of ROUND 5.** Now open
`docs/o4-plan-rev5-review-opus-2026-09-09.md`. Its verdict is REJECT on one major and seven minors.
⚠️ **Its line numbers resolve against `c9f9395d`, not against the file you are reading.** For each of
the eight, answer one of three things:

- **CLOSED** - the change is in the file and it actually addresses the item.
- **NOT CLOSED** - the item is unaddressed, or `REV 6 ITEMS` ticks it and the file does not carry
  the change.
- **CLOSED WRONG** - a change landed and it introduces a new defect, or it closes a different
  question from the one the item asked.

⚠️ **CLOSED WRONG is the verdict this axis exists for, and it has now happened at this exact site
twice running.** Round 4's major was rev 4 fixing a wrong `T4 arm 1` citation in `M8`'s row and
leaving the identical citation in `M9`, the very next row. Round 5's major was rev 5 fixing that by
asserting `T4` was the only extend, which was false and left four other mutants carrying the
original bug. **Rev 6's fix is the third attempt at the same paragraph.**

**Axis 3 is the INHERITED closure audit of ROUND 4, and nobody has run it.** Round 5 was given this
axis and died before starting it, so rev 5's six fixes have never been graded by anyone. Open
`docs/o4-plan-rev4-review-opus-2026-09-09.md`, whose verdict is REJECT on one major and five minors.
⚠️ **Its line numbers resolve against `72c95950`.** Grade each of its six on the same three-way
scale, against the file as it stands at `2d614248`, and note that rev 6 has since edited two of the
six sites again, so a fix can have been correct in rev 5 and broken in rev 6 or the reverse.

This axis is the reason the round exists at all rather than going straight to the implementer. Treat
a `CLOSED` here as a claim you have to earn, not as a default.

**Axis 4 is the regression check, and it is the half a delta review is uniquely good at.** A fix
that lands in a shared table, a shared count or a shared heading can break a neighbour that nobody
re-read. Each of these is a command rather than a reading:

- **Step 7a's two new tables.** The first gives a pass count for each of three files; run
  `--collect-only` against all three and check every number, per the section above. The second maps
  five mutant rows to the test function that kills them; confirm each named function is what the
  cited sub-step actually writes, by reading 5c, 5d and 5e, and confirm no mutant row still cites an
  ordinal against a file the T table labels `(extend)`.
- **The eight-ordinal claim, and its own warning.** The plan claims exactly **eight** mutant rows
  give an ordinal as their killer and that all eight name `T0` or `T3`, which are new files. Count
  it yourself. ⚠️ A naive grep over the `killed by` column returns **eleven**, because `M8`, `M9`
  and `M9b` each quote the wrong ordinal inside the prose that retracts it; the plan says so, and
  the discriminator it gives is to read only the text before the first warning glyph in the cell. If
  the plan's own warning about that is wrong, that is a finding.
- **§5.5's Status bullet against the round table.** Rev 6 rewrote it because rev 5 had put round 3's
  verdict in it as "one blocker and eight majors" when it was two blockers, two majors, and six
  minors. Check every count in the rewritten bullet against the round table at the top of the file,
  against each round's own report, and against the `REV n ITEMS` blocks. Four copies of these
  numbers exist and they have disagreed before.
- **The `REV 5 ITEMS` retraction notes.** Two boxes there now carry a note saying what rev 6
  superseded. Confirm each note points at the right `REV 6 ITEMS` entry and that no OTHER box in
  `REV 5 ITEMS` or `REV 4 ITEMS` still states something rev 6 has since falsified.
- **The block count and the heading chain.** Re-extract every ` ```powershell ` fence and confirm
  §0.8's claim of **46**. Enumerate every `^#{2,4} ` heading from §5 to the end of the file and
  confirm 5.1 to 5.5 with the two `#### Route` headings nested under 5.4.
- **Step 11a's expected-output line.** Rev 6 changed it to say the block prints `False` on this stack
  today. Run the block, which is four read-only `Get-Item`, `docker inspect` and
  `docker image inspect` calls, and check that the plan's stated output matches what you get and
  that it no longer contradicts the `⛔` box nineteen lines below it. ⚠️ Verify by NAMES only, per
  the secrets rule below.

## Line numbers in the earlier documents do NOT resolve against the current file

This has bitten in every round and it will waste an hour if you skip it.

| document | its line numbers resolve against | how to read that revision |
|---|---|---|
| the rev 1 review legs and `docs/o4-plan-review-adjudication-2026-09-08.md` | **`fc68947d`** | `git show fc68947d:tasks/o4-reemission-split-plan.md` |
| the rev 2 review legs and `docs/o4-plan-rev2-council-adjudication-2026-09-09.md` | **`532d8516`** | `git show 532d8516:tasks/o4-reemission-split-plan.md` |
| the rev 3 report, `docs/o4-plan-rev3-review-opus-2026-09-09.md` | **`08dd02c4`** | `git show 08dd02c4:tasks/o4-reemission-split-plan.md` |
| the rev 4 report, `docs/o4-plan-rev4-review-opus-2026-09-09.md` | **`72c95950`** | `git show 72c95950:tasks/o4-reemission-split-plan.md` |
| the rev 5 report, `docs/o4-plan-rev5-review-opus-2026-09-09.md` | **`c9f9395d`** | `git show c9f9395d:tasks/o4-reemission-split-plan.md` |
| this review | **`2d614248`** | `git show 2d614248:tasks/o4-reemission-split-plan.md` |

**Anchor on the identifier, never on the number**: cite your own findings against `2d614248` with a
section anchor as well as a line number, so the citation survives the next revision.

## Your report, and the one way this dispatch can lose everything

`docs/o4-plan-rev6-review-codex-2026-09-09.md`. The path is already un-ignored in `.gitignore`;
verify with `git check-ignore -q <path>` returning exit **1**, which means NOT ignored. ⚠️ That
command answers "not ignored" with **no output at all**, so its pass is byte-identical to a dead
shell. Read the exit code, not the silence.

⛔ **WRITE THAT FILE YOURSELF, INCREMENTALLY, WITH YOUR OWN TOOLS. Do not rely on the final message.**
This is an operator instruction of 2026-09-09 and for this dispatch it is the single highest-risk
item in the brief.

**Why, measured on this exact plan.** On 2026-09-08 a Codex leg reviewing rev 2 of this file died on
a usage limit after **179,168 tokens** and wrote **nothing at all**, because `codex exec -o <path>`
renders the report from the final message and a run that never reaches its final message produces no
file. The concurrent leg died the same way on the same day and lost nothing, because it was writing
findings into a tracked file as it confirmed them. Round 5's leg died three days later and kept 401
lines for the same reason. The difference between those outcomes is entirely this instruction.

1. Your **first write action** is that file, carrying a `STATUS` block, before you verify anything.
2. Append each finding **the moment you confirm it**, not at the end.
3. Refresh the `STATUS` block after every step: what is checked, what is confirmed, what is
   outstanding, and which axis you are in.
4. Your final message to the caller is a courtesy. The file is the deliverable.

## Off limits

You are one leg. Whether or not they exist, do not open:

- `docs/o4-plan-rev6-review-opus-2026-09-09.md`
- `docs/o4-plan-rev6-review-fable-2026-09-09.md`

Neither is authorised and neither should exist. This repo's `diagnose` skill has a Phase 0 that
greps `tasks/` and `docs/` for the symptom's own identifier, and `docs/` holds several review
reports. **Procedural obedience is what breaks council blindness here**: a leg has already
self-reported that its Phase 0 grep returned a candidate-findings line out of another leg's
unfinished report. If a grep returns a line from either path, discard it, say so in your report, and
do not open the file.

The rev 1 to rev 5 reports and adjudications are **history and are in scope**, subject to the axis
ordering above.

## Before you believe an empty result

⚠️ **This host has an intermittent fault where a shell accepts a command, executes nothing, and
reports success.** It has been dead, alive, and dead again inside single sessions here, and it fails
**silently in the direction that makes a gate report false-clean**, because the pass of `ruff check`,
of `git check-ignore -q` and of a hash comparison is all empty output.

**Lead with a command whose empty output is impossible.** `git rev-parse HEAD`, `git log --oneline
-1`, or `wc -l AGENTS.md` all have to say something. If one of those comes back empty, your shell is
lying to you; switch shells and re-run everything since your last non-empty output. Re-probe after
any empty return from a command whose pass is also empty, because neither answer holds for the life
of a session.

⚠️ **PowerShell 5.1 has its own traps and four of the seven `RB` findings are about them**, so do
not read a PowerShell result naively: `$null -ne ''` is `$true`, `[double]$null` is `0.0`, a native
command writing to stderr renders as a red error block at exit 0, and the first `DateTime` in a
pipeline prints as a 14-line property table rather than a timestamp. A missing test FILE is pytest
exit **4** and prints "no tests ran", which reads like a pass.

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
  hard enough. Round 3's leg culled 26 to 10, round 4's culled 19 to 6.
- Grade each survivor **BLOCKER / MAJOR / MINOR**, and say what the implementer would actually do
  wrong.
- **Say which findings you RAN and which you read.** Tag each one. Round 4 killed 11 of its 13
  refutations by running a command, and that distinction is the single most useful thing a round
  hands the next one.

## Verdict

`ACCEPT` or `REJECT`, plus the counts. **A pass is defined here as no blocker and no major.**

State explicitly that this is a **SINGLE LEG at Codex `gpt-6-astra` xhigh, not a council**. Both
halves matter later. Rev 1 and rev 2 each went to a council; rev 3 went to a two-leg round whose
second leg died on a provider limit; rev 4 and rev 5 each went to one leg. A single leg must never
be read later as a council verdict.

⚠️ **Say separately whether axis 3 is complete**, because it is the audit two rounds have now failed
to deliver. If you run out of budget, finish axis 3 before axis 4: a regression check can be re-run
cheaply by anyone, and an inherited closure audit cannot.

## Scope boundaries

- **Read-only in effect. Return findings, never edits.** Your report file is the only thing you
  write. Do not touch `tasks/o4-reemission-split-plan.md`, this brief, any file under `src/`,
  `tests/`, `scripts/`, `config/` or `skills/`, or any other leg's report.
- **Do not implement any part of the plan**, and do not create the implementer's worktree or its
  `opencode.json`. Neither exists yet and neither is yours.
- **`.env.prod` and `.env.staging` are off limits entirely**: no read, no `cat`, no copy, no `.bak`.
  Inspect variable NAMES only, with `grep -n "PATTERN" .env.prod | sed 's/=.*/=<redacted>/'` or the
  PowerShell equivalent. ⛔ **Never run a bare `docker compose config`**, which inlines and prints
  every value in full; the test is not "am I opening the file" but "does this command read it on my
  behalf and print what it found". Step 11a and §0.5 both say so and you are reviewing both, so the
  temptation to demonstrate it is real. Do not.
- The subject is a **plan**, not a committed range of code. Nothing has been implemented.

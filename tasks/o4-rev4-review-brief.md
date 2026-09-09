# Brief: review round 4 of the O4 re-emission split plan

One dispatch, one file, one leg. Read this whole document before touching anything.

## The subject, and the revision it is pinned to

`tasks/o4-reemission-split-plan.md` at commit **`72c95950`**.

Read it as `git show 72c95950:tasks/o4-reemission-split-plan.md`, or read the working copy after
confirming `git log --oneline -1 -- tasks/o4-reemission-split-plan.md` names `72c95950` or a commit
whose subject says it only records this dispatch. **Three or more sessions share this working tree
with no branches**, so HEAD moves under you while you read. One commit after `72c95950` is expected
and is mine: it writes this dispatch's own sha into the plan's `STATUS` block and changes nothing
else, the same way `d11efcf1` did for rev 3. If any other commit touches the file mid-review, say so
in your report and keep reviewing `72c95950`.

⚠️ **`09f414e2` is the commit that carried rev 4's block run**, and it is the parent of your subject
rather than your subject. Rev 4 is the sum of `3d134558`, `1501a959`, `c5b20804`, `09f414e2` and
`72c95950`.

The file is **5,204 lines**, measured on the working copy at this dispatch with
`(Get-Content tasks\o4-reemission-split-plan.md).Count`, which counts blank lines where
`Measure-Object -Line` drops them. `Read` is bounded by **tokens per call**, not by file size, so
`offset`/`limit` works fine and "this file is too big to read" is wrong here. Bisect the limit if a
call is refused.

## Who this plan is written for, because it is the whole point of the review

The implementer is **`opencode/muse-spark-1.3-contributor-free` at `--variant xhigh`**, a model
weaker than the one that wrote the plan. It gets its own git worktree and a project-scoped
`opencode.json`, and it is told to read §0 whole and then start at §4 step 0.

So the axis that matters is **implementer-facing ambiguity, not prose quality**. The question to ask
of every step is not "is this correct" but "can a weak model read this and do something other than
what was meant, while believing it complied". Concretely, and each of these has already produced a
blocker in an earlier round:

- A step that says *think*, *decide*, *judge* or *as appropriate* rather than naming the file, the
  identifier, the exact text, and the arm.
- A step whose expected output is described but not counted, so the implementer cannot tell whether
  it finished.
- A number, a count or a line reference in the plan that is **wrong**. Rev 2 shipped six false
  claims and rev 3 shipped more; rev 4 re-measured §2 and asserts 104 P-rows and 16 R-rows. Check it.
- Two lists in the plan that should be identical and are not, especially the STOP conditions.
- A gate whose PASS is empty output, presented as evidence that something ran.
- An instruction that names "the five existing tests" or any other count the file does not have.

## ⛔ The instruction that separates this round from the last three: run the commands

Leg A closed its rev 3 report with this, and it is the reason rev 4 exists in the shape it does:

> the cheapest fix for rev 4 is not more prose: it is to run every command the plan tells the
> implementer to run, before shipping it.

That is now **measured rather than argued**. Rev 4 extracted all **46** PowerShell blocks in the plan
and executed 43 of them. Seven defects came out, `RB1` to `RB7`, recorded in §0.8, and **every one of
them was invisible to reading**. Three of rev 3's own four highest-severity findings came the same
way. Reading this plan has now been the weaker instrument four rounds running.

**So do not review this document by reading it.** Where a command in the plan is read-only, run it
and compare the real output against the plan's expected output. A finding backed by a paste outranks
a finding backed by an argument, and the plan's §0.8 gives you the extraction method.

**What you may run.** Anything that only reads: `Select-String`, `Get-Item`, `git log`, `git show`,
`git status`, `git check-ignore`, `git rev-parse`, `git ls-files`, `docker inspect`,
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
§0.8 names them; leave those three alone and review them by reading, as I did.

## The three axes, and run them in this order

**Axis 1 runs FIRST and BLIND. Do not open leg A's report or the earlier adjudications before you
finish it.**

Read rev 4 cold, as the implementer would, and attack it on its own terms. This ordering is not
ceremony: this repo has a recorded incident (`tasks/operator-rulings.md`, the entry beginning "Three
things follow") where a finding promoted to a reviewer arrived pre-weighted and two legs then
"independently" corroborated what they had both been told to look for. Anything you find in axis 1
is yours. Anything you find in axis 2 is checked against a list somebody else wrote.

Write axis 1's findings to the report before you start axis 2.

**Axis 2 is the closure audit.** Now open `docs/o4-plan-rev3-review-opus-2026-09-09.md`, which is the
rev 3 review leg's own 820-line report, verdict REJECT. It carries ten findings, `F1` to `F10`: two
blockers, two majors, six minors. Rev 4 claims all ten are fixed. For each, answer one of three
things:

- **CLOSED** - the change is in the file and it actually addresses the item.
- **NOT CLOSED** - the item is unaddressed, or the `STATUS` block ticks it and the file does not
  carry the change.
- **CLOSED WRONG** - a change landed and it introduces a new defect, or it closes a different
  question from the one the item asked.

The rev 2 round's ordered scope is in `docs/o4-plan-rev2-council-adjudication-2026-09-09.md`, and it
is history rather than your list. Use it only where an `Annn` item bears on something you found.

**Axis 3 is new, and it exists because rev 4's own additions have had no reader at all.** §0.8 and
the seven `RB` fixes were written after leg A finished, so nothing has ever reviewed them. Attack
them directly:

- The seven `RB` fixes are **edits to commands the implementer runs**. A wrong fix here is worse than
  the defect it replaced, because it now carries the authority of having been measured. Run each
  fixed block.
- §0.8's per-block record claims 46 blocks, 43 executed, three deliberately skipped. Re-extract and
  re-count rather than trusting the table.
- §2's closing note claims 104 P-rows, contiguous P1 to P104, no duplicates, and 16 R-rows. Measure
  it. ⚠️ The section body is bounded by `## 2. Premises` and `## Appendix `2Z``, and anchoring the
  end on `^## 2Z` matches nothing and silently returns zero rows, which is a probe defect that has
  already fired here once.
- Step 11a now carries a settled answer about `.env.prod` staging: one absent key,
  `JOURNAL_SERVER_TIMEZONE`, additive, and benign. **Verify that by NAMES only** per the secrets rule
  below, and note that the plan itself instructs the deployer to re-run the comparison rather than
  quote the table.

## Line numbers in the earlier documents do NOT resolve against the current file

This has bitten in every round and it will waste an hour if you skip it.

| document | its line numbers resolve against | how to read that revision |
|---|---|---|
| the rev 1 review legs and `docs/o4-plan-review-adjudication-2026-09-08.md` | **`fc68947d`** | `git show fc68947d:tasks/o4-reemission-split-plan.md` |
| the rev 2 review legs and `docs/o4-plan-rev2-council-adjudication-2026-09-09.md` | **`532d8516`** | `git show 532d8516:tasks/o4-reemission-split-plan.md` |
| leg A's rev 3 report, `docs/o4-plan-rev3-review-opus-2026-09-09.md` | **`08dd02c4`** | `git show 08dd02c4:tasks/o4-reemission-split-plan.md` |
| this review | **`72c95950`** | `git show 72c95950:tasks/o4-reemission-split-plan.md` |

Rev 4 added roughly 350 lines to a file rev 3 had already grown by 1,500, so a citation from any
earlier document lands well away from where it means. **Anchor on the identifier, never on the
number**: cite your own findings against `72c95950` with a section anchor as well as a line number,
so the citation survives the next revision.

## Your report

`docs/o4-plan-rev4-review-opus-2026-09-09.md`. The path is already un-ignored in `.gitignore`;
verify with `git check-ignore -q <path>` returning exit **1**, which means NOT ignored. ⚠️ That
command answers "not ignored" with **no output at all**, so its pass is byte-identical to a dead
shell. Read the exit code, not the silence. This is `RB1` and you will meet it again in step 4e.

**Write it incrementally. This is an operator instruction of 2026-09-09 and it is not optional.**

1. Your **first write action** is that file, carrying a `STATUS` block, before you verify anything.
2. Append each finding **the moment you confirm it**, not at the end.
3. Refresh the `STATUS` block after every step.
4. Your final message to the caller is a courtesy. The file is the deliverable.

Measured on 2026-09-08 and again on 2026-09-09: the two legs that wrote incrementally were both
killed by provider limits and both lost nothing, one of them leaving a reachable verdict; the leg
that held everything for a final message lost 179,168 tokens in full. A dispatch log records that a
leg was launched and nothing about what it found.

## Off limits

You are one leg. Whether or not they exist, do not open:

- `docs/o4-plan-rev4-review-fable-2026-09-09.md`
- `docs/o4-plan-rev4-review-codex-2026-09-09.md`

Neither is authorised and neither should exist. This repo's `diagnose` skill has a Phase 0 that greps
`tasks/` and `docs/` for the symptom's own identifier, and `docs/` holds several review reports.
**Procedural obedience is what breaks council blindness here**: a leg has already self-reported that
its Phase 0 grep returned a candidate-findings line out of another leg's unfinished report. If a grep
returns a line from either path, discard it, say so in your report, and do not open the file.

Leg A's rev 3 report and the rev 1 and rev 2 reports and adjudications are **history and are in
scope**, subject to the axis ordering above.

## Toolset preflight, run it first (D484)

`Bash` on this host fails in four directions and it fails **silently in the direction that makes a
gate report false-clean**. It has been dead, alive, and dead again inside single sessions here.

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
- **State the cull.** "17 raw, 12 verified, 5 refuted." A review that refutes nothing has not looked
  hard enough. Leg A culled 26 to 10.
- Grade each survivor **BLOCKER / MAJOR / MINOR**, and say what the implementer would actually do
  wrong.
- **Say which findings you RAN and which you read.** Tag each one. That distinction is the single
  most useful thing this round can hand the next one.

## Verdict

`ACCEPT` or `REJECT`, plus the counts. **A pass is defined here as no blocker and no major.**

State explicitly that this is a **SINGLE LEG review at Opus 5 max, not a council**. Rev 1 and rev 2
each went to a council and each was rejected; rev 3 went to a two-leg round whose second leg died on
a provider limit. A single leg must never be read later as a council verdict, and leg A's own report
volunteers the reason: it refuted 16 of its own 26 candidates, a rate high enough that a second model
would likely move findings in both directions.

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
  behalf and print what it found".
- The subject is a **plan**, not a committed range of code. Nothing has been implemented.

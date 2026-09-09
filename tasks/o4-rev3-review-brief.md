# Brief: review round 3 of the O4 re-emission split plan

One dispatch, one file. Read this whole document before touching anything.

## The subject, and the revision it is pinned to

`tasks/o4-reemission-split-plan.md` at commit **`08dd02c4`**.

Read it as `git show 08dd02c4:tasks/o4-reemission-split-plan.md`, or read the working copy after
confirming `git log --oneline -1 -- tasks/o4-reemission-split-plan.md` still names `d11efcf1` or
`08dd02c4`. **Three or more sessions share this working tree with no branches**, so HEAD moves under
you and the plan file can gain a commit while you read. It gained one already: `d11efcf1` records
rev 3's own sha inside the STATUS block and changes nothing else. If any other commit touches the
file mid-review, say so in your report and keep reviewing `08dd02c4`.

The file is about 4,385 lines. `Read` is bounded by **tokens per call**, not by file size, so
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
- A number, a count or a line reference in the plan that is **wrong**. Rev 2 shipped six claims that
  were false rather than merely unclear. Check the ones rev 3 asserts.
- Two lists in the plan that should be identical and are not, especially the STOP conditions.
- A gate whose PASS is empty output, presented as evidence that something ran.
- An instruction that names "the five existing tests" or any other count the file does not have.

## The two axes, and run them in this order

**Axis 1 runs FIRST and BLIND. Do not open the earlier adjudications before you finish it.**

Read rev 3 cold, as the implementer would, and attack it on its own terms. This ordering is not
ceremony: this repo has a recorded incident (`tasks/operator-rulings.md`, the entry beginning "Three
things follow") where a finding promoted to a reviewer arrived pre-weighted and two legs then
"independently" corroborated what they had both been told to look for. Anything you find in axis 1
is yours. Anything you find in axis 2 is checked against a list somebody else wrote.

Write axis 1's findings to the report before you start axis 2.

**Axis 2 is the closure audit.** Now open
`docs/o4-plan-rev2-council-adjudication-2026-09-09.md`. Its §"Rev 3 scope, in order" (around line
287) is the ordered list rev 3 was written against: 9 blockers, 10 majors, and 10 minors after
merging, numbered in the `Annn` namespace. For each item, answer one of three things:

- **CLOSED** - the change is in the file and it actually addresses the item.
- **NOT CLOSED** - the item is unaddressed, or the STATUS block ticks it and the file does not
  carry the change.
- **CLOSED WRONG** - a change landed and it introduces a new defect, or it closes a different
  question from the one the item asked.

Rev 3's own "### What changed in rev 3" section maps the fourteen execution items onto those
`Annn` numbers. **Do not trust that mapping; verify it.** Its first draft had the middle items
mapped wrongly and was rewritten.

## Line numbers in the earlier documents do NOT resolve against the current file

This has bitten already and it will waste an hour if you skip it.

| document | its line numbers resolve against | how to read that revision |
|---|---|---|
| the rev 1 review legs and `docs/o4-plan-review-adjudication-2026-09-08.md` | **`fc68947d`** | `git show fc68947d:tasks/o4-reemission-split-plan.md` |
| the rev 2 review legs and `docs/o4-plan-rev2-council-adjudication-2026-09-09.md` | **`532d8516`** | `git show 532d8516:tasks/o4-reemission-split-plan.md` |
| this review | **`08dd02c4`** | `git show 08dd02c4:tasks/o4-reemission-split-plan.md` |

Rev 3 added roughly 1,500 lines and removed 255, so a rev 2 citation lands hundreds of lines away
from where it means. Cite your own findings against `08dd02c4` with a section anchor as well as a
line number, so the citation survives the next revision.

## Your report

`docs/o4-plan-rev3-review-opus-2026-09-09.md`. The path is already un-ignored in `.gitignore`;
verify with `git check-ignore -q <path>` returning exit **1**, which means NOT ignored.

**Write it incrementally. This is an operator instruction of 2026-09-09 and it is not optional.**

1. Your **first write action** is that file, carrying a `STATUS` block, before you verify anything.
2. Append each finding **the moment you confirm it**, not at the end.
3. Refresh the `STATUS` block after every step.
4. Your final message to the caller is a courtesy. The file is the deliverable.

Measured on 2026-09-08: the leg that wrote incrementally was killed by a provider limit and lost
nothing; the leg that held everything for a final message lost 179,168 tokens in full. A dispatch log
records that a leg was launched and nothing about what it found.

## Off limits

You are one leg. Whether or not they exist, do not open:

- `docs/o4-plan-rev3-review-fable-2026-09-09.md`
- `docs/o4-plan-rev3-review-codex-2026-09-09.md`

This repo's `diagnose` skill has a Phase 0 that greps `tasks/` and `docs/` for the symptom's own
identifier, and a half-written concurrent report sits in `docs/`. **Procedural obedience is what
breaks council blindness here**: a leg has already self-reported that its Phase 0 grep returned a
candidate-findings line out of the other leg's unfinished report. If a grep returns a line from
either path, discard it, say so in your report, and do not open the file.

The rev 1 and rev 2 reports and adjudications are **history and are in scope**, subject to the axis
ordering above.

## Toolset preflight, run it first (D484)

`Bash` on this host fails in three directions and it fails **silently in the direction that makes a
gate report false-clean**. It was dead in the dispatching session at the moment of this dispatch: a
`git log --oneline -1 <sha>` returned empty, which is impossible output for that command.

Three parts, and you need all three:

1. **Did it run.** Write a **uniquely named** file through Bash whose content is a value you mint
   this turn, then read the content back with PowerShell. Existence is not the check: every leg
   dispatched from one session shares a scratchpad directory and they all pick `bashprobe.txt`, so
   `Test-Path` has already returned True for a file an *earlier leg* wrote.
2. **Can you read what it said.** Run something whose empty output is impossible, such as
   `git rev-parse HEAD` or `wc -l AGENTS.md`. An empty answer is a failed probe even when the
   side-effect file is sitting right there.
3. **Is it still true.** Neither answer holds for the life of a session. Re-probe after any empty
   return from a command whose pass is also empty.

If Bash is dead, use `PowerShell` and say so in the `TOOLS` field of your `STATUS` block. Read files
with `Read` and search with `Grep` either way, per `AGENTS.md`.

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
  hard enough.
- Grade each survivor **BLOCKER / MAJOR / MINOR**, and say what the implementer would actually do
  wrong.

## Verdict

`ACCEPT` or `REJECT`, plus the counts. **A pass is defined here as no blocker and no major.**

State explicitly that this is a **single-leg review at Opus 5 max, not a council**. Rev 1 and rev 2
each went to a council and each was rejected; a single leg must never be read later as a council
verdict.

## Scope boundaries

- **Read-only. Return findings, never edits.** Do not touch `tasks/o4-reemission-split-plan.md`, any
  file under `src/`, `tests/` or `scripts/`, or any other leg's report. Your report file is the only
  thing you write.
- **Do not implement any part of the plan**, and do not create the implementer's worktree or its
  `opencode.json`. Neither exists yet and neither is yours.
- **`.env.prod` and `.env.staging` are off limits entirely**: no `Read`, no `cat`, no copy, and never
  a bare `docker compose config`, which inlines and prints every value in full. If a check seems to
  need their contents, it does not.
- The subject is a **plan**, not a committed range of code. Nothing has been implemented.

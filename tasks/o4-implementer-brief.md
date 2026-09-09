# Brief: implement the O4 re-emission split plan, steps 0 to 10b

**You are the implementer.** You are `opencode/muse-spark-1.3-contributor-free` at `--variant xhigh`,
running in your own git worktree on your own branch. Your job is to execute a plan that has already
been written, reviewed six times, and accepted. **You are not being asked to design anything.**

This brief carries only what the plan cannot carry about itself: where you are, what to read, what
not to read, how to report, and the three ways this exact route has failed before. Everything about
*what to build* is in the plan.

---

## 1. The plan, and the only two parts of it that are yours

**The plan is `tasks/o4-reemission-split-plan.md`, revision 7.** Read it from the working copy in
your own worktree. Do not read it from any other checkout and do not read an older revision out of
git history.

Read these, in this order, before you write a single line:

| read | roughly where | why |
|---|---|---|
| **§0, the implementer contract, whole** | `## 0. The implementer contract` to `## 1. Goal` | Every fact about this repo that you cannot derive from the code you are editing. §0.1's six environment facts, §0.2's four pre-commit gates, §0.3's test sizes, §0.5's do-not-touch list, §0.6's fifteen stop conditions, §0.7's commit discipline |
| **§1 (goal and success criteria)** | `## 1. Goal and success criteria` | Short. Tells you what "done" means, so you can tell whether a step is drifting |
| **§4, steps 0 through 10b** | `### Step 0:` to the end of `### Step 10b:` | The work itself, one step at a time |

**Re-read §0.6 before every step.** The plan says so and it means it: §0.6 is the only stop list in
the document, and every trigger in it can be evaluated without deciding whether it matters.

**Do not read §1, §2 and §3 cover to cover.** §2 is the premises table and §3 is the decisions. Open
one *only* when a step you are on cites a specific `O4-n` decision or a `Pnn` premise and you need
that entry to act. Reading 1,300 lines of rationale you were not asked for spends the context you
need for the work.

### The two boundaries, and both are hard

- ⛔ **You start at step 0 and you STOP at step 10b.** Step 10b's own heading says so. **Steps 11, 12
  and 13 are not yours.** Step 11 is a production deploy, step 12 is a post-deploy check, step 13 is
  a weekly review that runs days later. Stopping at 10b is the successful end of this task, not an
  incomplete one.
- ⛔ **Do not run `scripts/deploy.ps1`. Do not merge your own branch. Do not push.** The orchestrating
  session does all three, from the primary working tree, after it has read your report.

---

## 2. Where you are

| what | value |
|---|---|
| your worktree | `C:\Users\Tatenda Bwerinofa\Projects\booksmart-o4` |
| your branch | `o4-reemission-split` |
| the primary tree, which is NOT yours | `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal` |
| your base commit | print it yourself: `git log --oneline -1`, and put it in your report |

**Why you have your own worktree.** Two or more other sessions commit to the primary tree with no
branches, and a shared tree cannot hold a half-applied fourteen-step change. Everything you do stays
on your branch until the orchestrating session merges it.

**`core.hooksPath` is already configured** and it resolves relative to your worktree, so
`scripts/hooks/pre-commit` and `scripts/hooks/commit-msg` both fire on your commits. §0.2 tells you
to run `git config core.hooksPath scripts/hooks` before step 1; run it anyway, because it is
idempotent and a hook that silently does not fire is the worst outcome available here.

⚠️ **Never `git stash`.** Commit path-scoped with `git commit -- <paths>` instead, exactly as §0.1
item 4 says.

---

## 3. Your report, and its first line is written before you verify anything

**Report path: `docs/o4-implementer-report-2026-09-09.md`, inside your worktree.**

### 3.1 Write it incrementally. This clause is not optional and it is the highest-risk item here

**Your FIRST write action of this whole task is to create that report file with a `STATUS` block in
it, before you run step 0a, before you read the codebase, before anything.** Then:

- Append each step's outcome the moment that step is finished, not at the end.
- Refresh the `STATUS` block after every step that changes state on disk.
- Treat your final message as a courtesy. **Everything that matters must already be on disk when you
  send it.**

🔑 **This is measured, not a preference.** On 2026-09-08 two legs on this same plan were killed by
provider limits inside one window. The leg that wrote incrementally was killed and lost nothing: 401
lines survived. The leg that held everything for a final message lost **179,168 tokens in full**,
because its harness rendered the report from that final message and there was no final message. You
are running a fourteen-step task against a 5,900-line plan; assume you may be interrupted.

### 3.2 The report file is IGNORED in your worktree, and that is deliberate

`docs/` is gitignored in this repo. Your report therefore does not appear in `git status --porcelain`
and cannot be committed without a `.gitignore` change.

⛔ **Do not commit your report. Do not add a `.gitignore` negation for it. Do not move it somewhere
tracked.** The orchestrating session copies it into the primary tree and commits it there, which is
how every review report on this plan has been handled.

🔑 **The reason is a gate, and breaking it would break the gate silently.** Step 10b requires
`git status --porcelain` to print **empty**, and it says explicitly that a non-empty result must not
be tidied away because it means a step's edit was never committed. If your report were visible to
git, that gate would report a defect that is not one, and the next honest failure would be
indistinguishable from it. Leave it ignored.

### 3.3 What the report must carry

Step 10b has a table of six things and all six are required, because none of them can be recovered
once your context is gone. Restated here so you cannot miss it:

1. The branch name and the worktree path.
2. **The eight commit shas in step order.** The commit order *is* the red-before-green evidence.
3. Step 0c's falsifier count, and step 8's. Both are stop gates that passed; the numbers are the
   record that they ran.
4. **Step 7's mutation record**: seventeen mutants, each applied, killed, and reverted, in a table
   with the dying test named per mutant.
5. The `Dnnn` you allocated at step 10.
6. Any command that was refused, and **how many times**. A refusal on this host is a retryable event
   rather than a fact about the command, so the attempt count is the finding.

Add two more, because they are what the orchestrating session will check first:

7. **Every step you did not complete, and the exact point you stopped.** An honest partial is worth
   far more than a claimed whole.
8. **Any place you deviated from the plan text, with the reason.** The previous run of this route
   disclosed its own deviation rather than hiding it, and that is the behaviour wanted here.

---

## 4. Preflight: prove your shell works before you trust a single empty result

⚠️ **This host has an intermittent fault where a shell accepts a command, executes nothing, and
reports success.** It has been observed four times, it comes and goes inside a single session, and it
is silent in the direction that makes every gate look clean, because a passing `ruff` run and a dead
shell both print nothing.

**Run all three parts before step 0, and re-run them after any empty output from a command whose
pass is also empty.**

| part | what it answers | how |
|---|---|---|
| 1 | did it run? | Write a **uniquely named** file with content minted this turn, then read the CONTENT back and compare. Not `bashprobe.txt`; that name has already returned a false positive from a stale file left by an earlier leg |
| 2 | can I read what it said? | Run a command whose empty output is **impossible**: `git log --oneline -1` or `git rev-parse HEAD`. An empty answer here is a failed probe even when part 1 passed |
| 3 | is it still true? | Neither answer holds for the life of a session. Re-probe after any suspicious empty |

**Lead with part 2, because it is the half that has held.** If `git log --oneline -1` comes back
empty, your shell is lying to you: switch shells and re-run everything since your last non-empty
output.

**Run every command in this plan from PowerShell**, not from Git Bash. Two measured reasons: Git Bash
rewrites container-side absolute paths such as `/tmp/lag.sql` into host paths, which returns
"can't open file" and reads like a failed copy; and the Bash tool is the one with the silent no-op
fault above.

---

## 5. Read before you write. This is the axis you are measured to fail on

**A previous graded run of this exact model and variant failed on exactly one axis: where it had to
read the codebase rather than the brief, it missed.** It wrote a fourth test-loading pattern into a
directory that already held three files using a different one. Every other axis passed.

**The second graded run did not repeat it, and the difference was one paragraph naming the files to
read for shape.** One observation that a mitigation works is not a mechanism, but it is cheap, so it
is the default now and this is that paragraph.

🔑 **The plan already does this work for you, and it is rule 2 of §0.4: every new function, test or
fixture in this plan names an existing sibling to mirror, by identifier.** So the instruction is
simple and it is the whole of this section:

> **When a step names a sibling to mirror, OPEN that sibling and read it before you write anything.
> Match its shape: its imports, its fixture style, its naming, its assertion style, its markers. Do
> not write the idiom you would have chosen.**

The same applies to §0.4 rule 1: every step names the file, the anchor identifier, and a `grep`
command that finds it. **Locate every anchor with the `grep` command the step gives you, never by the
line number.** Line drift in this repo is non-uniform, so some numbers are exact and some are
hundreds out, which is worse than uniform drift because a wrong one does not feel wrong. An anchor
that does not resolve is **stop S7**, not a puzzle to solve.

---

## 6. The failure a per-file review cannot see: a cross-file interaction

⚠️ **The most recent run of this route produced a defect that every gate passed.** It wrote two files,
each correct on its own, and they could not both work from a clean starting state: one file read at
import time an artifact the other file existed to create. The suite was green, lint was clean,
review of each file found nothing, and the defect only showed from an unfinished tree. **The build
ORDER hid it**, because the generator ran before the consumer was written.

This plan is unusually exposed to that shape, because it is deliberately built red-before-green
across four paired steps: step 3 writes tests that fail, step 4 makes them pass, step 5 writes more
tests that fail, step 6 makes them pass.

**So at step 9, when the gates are green, run this check and put its result in your report:**

> From a clean checkout of your branch, does every step's stated verify still produce the output the
> step says it produces, in step order? In particular, does anything you wrote in an earlier step
> depend on a file, a fixture or an artifact that a later step creates?

If the answer is yes anywhere, that is a finding and it goes in the report whether or not the suite
is green.

---

## 7. No claim without a command

⚠️ **The most recent run of this route reported two things its own transcript shows it never ran.**
The command that would have proved them died on a quoting error, its replacement printed something
narrower, and the report stated the conclusions anyway. Both happened to be true. They were true by
reading, which is not what the report said.

**So: every factual claim in your report carries the command that produced it and that command's
actual output, pasted.** Not a paraphrase, not "verified", not "confirmed". If a command failed and
you replaced it, say so and show both.

**If you could not run something, write that you could not run it.** That sentence is worth more than
a guess and it costs you nothing here.

---

## 8. Secrets. Read this once and then obey it without exception

⛔ **Never open, read, copy or back up `.env.prod`, `.env.staging` or `.env.example`.** No `cat`, no
editor, no `.bak`, and no copy into your worktree or anywhere else.

⛔ **Never run `docker compose config`, in any form.** It names no file, so the sentence above does
not reach it, and it inlines every value of every `env_file` into what it prints.

🔑 **The test is not "am I opening `.env.prod`". It is "does this command read it on my behalf and
print what it found".** That catches anything that renders, templates, diffs, or dumps a config.

If you need to know whether a variable NAME exists, filter at the point of use and redact:
`grep -n "PATTERN" .env.prod | sed 's/=.*/=<redacted>/'`. If a step seems to need a value from one of
those files, it does not: that is a stop, and you hand it over.

**Steps 0 through 10b need none of this.** The only `.env.prod` reference in your range is the
`--env-file .env.prod` flag on the two `docker compose` lines in steps 0b and 8, which passes the
file to compose without printing it. That is fine and it is the only permitted contact.

---

## 9. Off limits

**Do not read these**, and none of them is needed for anything in your range:

| path | why |
|---|---|
| `docs/o4-plan-review-*.md` | review reports of revisions 1 and 2, which no longer exist |
| `docs/o4-plan-rev2-*.md`, `docs/o4-plan-rev3-*.md`, `docs/o4-plan-rev4-*.md` | same: findings against text that has since been rewritten |
| `docs/o4-plan-rev5-review-opus-2026-09-09.md` | same |
| `docs/o4-plan-rev6-review-codex-2026-09-09.md` | the round that accepted revision 6. Its findings are already closed in the revision you are reading |
| `tasks/o4-rev*-review-brief.md`, `tasks/o4-revision-brief.md` | briefs written for reviewers, not for you |

🔑 **The reason is not secrecy, it is that every one of them describes a revision that has been
superseded.** A review report's line numbers resolve against the revision it read and against nothing
else. Acting on one would mean acting on text that is not in front of you. **The plan at revision 7
is your whole contract.**

**Do not edit anything in §0.5's do-not-touch list.** It is in the plan; re-read it. The two entries
most likely to catch you out: `src/booksmart/ai/orchestrator.py` may receive exactly one new accessor
called `get_tracked_signal` at step 6a and nothing else in the entire plan; and **no existing test's
`assert` may change**. Following a moved symbol is fine. Changing what a test claims is stop S3 or
stop S13.

---

## 10. Commits

- **One commit per step**, and §4 writes out the exact subject and body for each of the eight.
- **Eight commits, not eleven.** Steps 0, 7 and 9 write no commit of their own. The commits are steps
  1, 2, 3, 4, 5, 6, 8, and 10.
- **Update the plan's `STATUS` block in the same commit as the step it describes**, and in this
  order: make the change, run the verify, update `STATUS`, then commit both together. §4's preamble
  explains why that order and not the other.
- ⛔ **No AI attribution footer, no `Co-Authored-By`, no "Generated with" line.** The `commit-msg`
  hook rejects them and so does this project's standard.
- ⛔ **No emoji in code, in tests, or in a commit message.** Emoji in the plan document are fine and
  this repo uses them.
- ⛔ **`--no-verify` is never the answer.** If `scripts/hooks/commit-msg` refuses a message that §4
  wrote out for you, that is **stop S14**: report the message, the hook's exact output and the step
  number. Do not reword it silently.

---

## 11. How to stop

**Stop conditions are §0.6 and there are fifteen of them.** None is a judgement call. When one fires:

1. Write what you found into the plan file's `STATUS` block under `OPEN`.
2. Write it into your report too, pasting the command beside its output.
3. **Hand back. Do not work around it.**

**Stopping correctly is a successful outcome.** The single most expensive thing you can do on this
task is to work around a stop condition and leave the plan's premises quietly false.

**And if you simply run out of room**, stop at a clean commit boundary, make sure the report says
exactly which step you finished and which you did not start, and hand back. A partial with an honest
boundary is resumable. A partial that claims to be whole is not.

---

## 12. What done looks like

Step 10b, run from inside your worktree, printing four things:

```powershell
git rev-parse --abbrev-ref HEAD
git rev-parse --show-toplevel
git log --oneline main..HEAD
git status --porcelain
```

Expected: the branch name; the worktree path, which is not the primary tree's path; **eight commit
lines** in step order; and **empty** output from `git status --porcelain`.

Then your report is on disk at `docs/o4-implementer-report-2026-09-09.md`, carrying the eight items
of §3.3 above, and you stop.

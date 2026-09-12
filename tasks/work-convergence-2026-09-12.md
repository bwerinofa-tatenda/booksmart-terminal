# Why work here does not converge

OWNER: session 01
**STATUS:** DIAGNOSED, awaiting an operator ruling on the fix. No code written.
**LAST UPDATED:** 2026-09-12
**NEXT:** the operator rules on the options in "The fix, as options" below. Nothing is
built until then, because the product is process doctrine and that comes back to the
operator. A ruling gets a `Dnnn` and edits `AGENTS.md`.
**DECIDED:** the cause is structural, not a discipline failure. See "Root cause".
**OPEN:** which option is taken; whether the 106-file graveyard sweep is authorised.

The operator's report, 2026-09-12: *"the changes from the last review took an entire
week to implement. There is something inefficient about how we implement changes in
this project. The work seems continual and doesn't end, like with every completed task
there are new tasks that extend the sprint."*

## Premises

| Claim | Label | Evidence | Date |
|---|---|---|---|
| 1,476 commits landed in the 14 days to 2026-09-12, with zero idle days except 09-03 | measured | `git log --since=2026-08-29 --format='%cI'` bucketed by day | 2026-09-12 |
| 63% of those commits are `tasks` (624) or `docs` (305); 13% are `fix` (121) or `feat` (77) | measured | same range, subject prefix grouped | 2026-09-12 |
| `tasks/` was touched 949 times against `src/` 172, a 5.5:1 ratio | measured | `git log --name-only` grouped by top-level directory | 2026-09-12 |
| 215 new task/doc files were created in the window against 7 new `src` files, 31:1 | measured | `git log --diff-filter=A --name-only` | 2026-09-12 |
| The four mandated ledgers alone are 322 commits, 22% of everything | measured | per-file commit counts: work-inventory 142, operator-rulings 77, lessons 61, market-dynamics 42 | 2026-09-12 |
| A task file that closes has a median of 3 commits and 242 lines; one that has not closed has 6 and 338 | measured | STATUS parsed from the head of every `tasks/*.md`, n=34 closed, n=81 open | 2026-09-12 |
| The tail is a different regime, not a longer version of the same one: 8,608 lines / 180 commits, 7,885 / 147, 7,021 / 62 | measured | same census, sorted by line count | 2026-09-12 |
| Four of eight active plans carry zero completion criteria, `o4-reemission-split-plan.md` (7,021 lines) among them | measured | grep for `completion criteri\|definition of done\|DONE WHEN\|acceptance criteri\|CLOSES WHEN` | 2026-09-12 |
| 106 not-closed task files have been untouched for 7+ days, the oldest since 2026-07-10; only 41 are active | measured | last commit date per file against a 7-day cut | 2026-09-12 |
| One plan went six review rounds: `o4-rev3` through `o4-rev6` exist as separate brief files | observed | `tasks/o4-rev{3,4,5,6}-review-brief.md` on disk | 2026-09-12 |
| `AGENTS.md` already requires a committed completion checklist, and nothing enforces it | mechanism | "Finish it, don't hand it back": *"State the completion criteria and the verification command before starting... a narrative close always grows a tail"* | 2026-09-12 |
| `scripts/hooks/pre-commit` exists, is tracked, is staged-scoped and already refuses commits | measured | 4,172 bytes, runs the encoding gate then ruff over staged Python | 2026-09-12 |

## The hypothesis that was refuted

**Work is blocked and serialised, so the week is spent waiting.** This was the leading
candidate, because `src/` carries an orphaned hold and several items are stalled behind
it. It is wrong. There are no idle days in the window and 1,476 commits landed, so the
week is spent working. Recorded here so nobody re-opens it: throughput is not the
problem and adding capacity will not help.

## Root cause

**A plan file here is four documents wearing one hat, and three of the four are
append-only by rule.** It is at once the spec, the progress log (`AGENTS.md` STATUS
block ruling), the review-findings register (the gate-report ruling), and the correction
record (the lessons and rulings durability rules).

So the container that holds the spec can never close, and the spec has no visible
boundary inside it. There is no line in any of these files that says *these N
deliverables and no more*. Every finding, correction and cross-reference lands in the
same document and reads as in scope. That is what the operator is describing as *no,
one more thing*, and it is structural rather than a lapse of discipline.

The size census is the proof. A task that ends is three commits. A task whose spec never
froze reaches 180. Those are not the same distribution stretched.

**Why this stayed invisible: every individual rule is correct and each one closed a real,
measured failure.** The gate-report rule exists because two reviews were lost to a
compaction. The STATUS rule exists because resumes were re-deriving committed work. The
premises table exists because four earlier rules failed to stop unevidenced claims. None
of them is wrong. The cost only appears in aggregate, and no single commit is where it
shows up.

## The fix, as options

The recommendation is **option 1**, with option 3 as a number rather than a system.
Options 2 and 4 are consequences, not separate programs.

**Option 1, freeze the contract.** Every plan opens with a `## CONTRACT` block written
before implementation starts: the numbered deliverables, the one verification command,
and the anti-goals. Once that plan's first implementation commit lands, those lines are
immutable, enforced by a gate in `scripts/hooks/pre-commit` shaped like the existing
ones. Everything learned afterwards goes below the block or into a new file and cannot
change what done means. Breaking a freeze stays possible, but only as an explicit
operator ruling with a `Dnnn`, so it is visible and rare instead of silent and constant.
This is the option that answers the operator's actual request, because it makes the close
a binary check rather than a judgement.

**Option 2, findings cannot extend the plan they reviewed.** A finding becomes either a
fix inside the existing contract or a row in one backlog file with a trigger. Never a new
section, never an automatically spawned plan. Largely falls out of option 1, since a
frozen contract leaves a finding nowhere else to go.

**Option 3, cap review rounds at two.** Round three onward, non-blocking findings go to
the backlog by default. Blockers still block. The evidence is the six-round `o4` series
and the operator's own week.

**Option 4, declare the graveyard.** One sweep over the 106 stale files: each becomes
CLOSED, SUPERSEDED, or one backlog row. A one-time cost that retires 106 latent
resurfacing items. Not started, because 106 files is exactly the kind of sprawl that
should not begin unasked.

## The risk in this proposal, stated plainly

A new process rule to cure process overhead is itself process overhead, and that is the
way this fix fails. The test it has to pass: it must net remove commits, not add a
ceremony on top of the existing ones. Option 1 adds one block per plan and one gate
script, and removes the open-ended append. If a later measurement shows the record share
above 63% rather than below it, the fix did not work and should be withdrawn rather than
extended.

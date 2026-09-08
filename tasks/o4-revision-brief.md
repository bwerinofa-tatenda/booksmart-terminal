# O4 plan revision brief

Dispatch brief for `opus-planner` (Opus 5 at `max`), operator instruction 2026-09-08:
*"yes muse spark will implement, revise the plan to suite, keep in mind that this is an even weaker
model than opus 5 high, so your detail in the plan must reflect that. implementation must be very
straight forward and error proof. you can use opus planner"*.

## Scope, and the hard limits

Revise `tasks/o4-reemission-split-plan.md` **in place**. That is the whole deliverable.

- **Write no source, test, config, or migration file.** Nothing under `src/`, `tests/`, `config/`,
  `skills/`, `alembic/`, `scripts/`, `frontend/`.
- **Commit nothing.** Three sessions share this working tree; the orchestrating session commits.
- **You have no shell.** Your tools are Glob, Grep, Read, Write, Edit, WebFetch, WebSearch. Verify
  every anchor with `Grep` and `Read`. Do not write that you ran a command, and do not present a
  figure as freshly measured when you took it from a report. Verify commands you put in the plan are
  instructions for the implementer to run; you are not running them.
- **Do not re-decide the rule.** D517 is ratified. Do not re-run the statistics, re-argue the effect,
  or propose widening the dedup window instead.

## Inputs, in reading order

| Path | Sha | What it is |
|---|---|---|
| `tasks/o4-reemission-split-plan.md` | `fc68947d` | The plan you are revising |
| `docs/o4-plan-review-adjudication-2026-09-08.md` | `112b9c9e` | **Start here.** My adjudication of both legs. Section 6 is the ordered revision list |
| `docs/o4-plan-review-codex-2026-09-08.md` | `3d4d6e90` | Codex leg, REJECT, 5 blockers |
| `docs/o4-plan-review-fable-2026-09-08.md` | `18b1a76c` | Fable leg, REJECT, 2 blockers, and the two best single-leg findings |
| `tasks/operator-rulings.md` | tail section, 2026-09-08 | The four rulings below, with their verbatim source |
| `docs/work-inventory.md` | D517 | The ratified rule |

Both legs cite line numbers against `fc68947d`. The working copy has not moved yet, so those resolve
directly; once you start editing, resolve an old citation with `git show fc68947d:<path>` rather than
against the file in front of you. State in the revised plan that its own anchors are identifiers
first and line numbers second.

## The four operator rulings, all closed 2026-09-08

These replace the three OPEN checkpoints the plan currently carries. **Every one landed on the
plan's own recommendation, so under D298 all four are decisions I recommended and they stay mine.
Do not write them up as the operator's choices.**

1. **O4-8: nothing is sent to the trader.** Option (a) as written. Keep the `logger.info` line.
2. **O4-8b, NEW and not in the plan: the withheld rows are kept as input to the next
   signal-generation evaluation, as their own cohort.** This was an incidental property of the
   architecture and is now a stated requirement, so it earns its own premise row and its own test.
   It is already satisfied by the code and your job is to pin it, not to build it:
   `save_signal` writes `payload=signal`, the whole dict, into a JSON column
   (`signals/repository.py`, `save_signal`), so the marker filters as
   `payload->>'reemission_suppressed'` with no schema change; and outcomes are independent of
   delivery, because `_persist_signal_event` in `main.py` subscribes to `SignalUpdated` separately
   from `on_signal_update`, with the Telegram gate returning inside the latter.
3. **O4-7: no lifecycle pings for a withheld signal.** As the plan recommends. This **dissolves**
   adjudication item 9, which existed only to sequence an operator checkpoint that no longer exists.
   O4-7 becomes an ordinary build step with its own red/green pair. Note that the identical rule for
   the LOW tier already exists at `_signal_update_broadcast_suppressed` in `main.py`, with its
   reasoning in the comment above `on_signal_update`; the revised plan must point the implementer at
   it as the template.
4. **The dashboard keeps showing withheld signals**, so O4's scope is "not delivered on Telegram".
   Record that as a deliberate, reasoned scope exemption in the plan body. Do not record the live
   frame as closed, which is what the plan says now and is false. Related premise, also settled: the
   monitoring topic reaches developers, not the trader.

## The revision list

Adjudication section 6, ten items, ordered by what blocks an implementer. Two changes to it:

- **Item 4 is decided, and it is a coding decision I am taking rather than passing on: use 660 s.**
  Fable measured the largest `first` row at 602.403 s and the smallest `repeat` at 792.286 s, an
  empty band between. Any bound in that band selects the identical 71 rows, so 660 reproduces D517
  exactly while carrying about 58 s of margin instead of 0.6 s. Record the reasoning and the
  measurement in the plan, and record the decision as mine. Also add the cohort-share check to step
  13 that Fable asks for, so a silent collapse surfaces in days rather than at the next review.
- **Item 9 is dissolved** by ruling 3 above.

Everything else in section 6 stands as written. Item 2 is the one that most directly blocks this
implementer: T5 currently forbids a substring that step 3 requires, so an implementer following the
plan literally cannot satisfy its own gate, and has no way to tell that the plan is wrong rather
than itself.

## The implementer, and what it means for how you write

**The implementer is `opencode/muse-spark-1.3-contributor-free` at `--variant xhigh`, running in its
own git worktree. It is weaker than Opus 5 at high. Write for it.**

One graded run exists, 2026-09-04, on a greenfield two-file Python task with a complete written spec.
What it did well is not the problem: two commits red-first with the red commit verified test-only,
7,483 passed, ruff clean uncached, a working CLI, a 10-mutant table naming the dying test per mutant,
and it disclosed its own deviation from the brief instead of hiding it.

🔑 **The one axis it failed is the one this task lives on.** Where it had to read the codebase rather
than the brief, it missed: `tests/scripts/` already held three script tests using an
`importlib.util.spec_from_file_location` loader, and it wrote a fourth pattern with a module-scope
`sys.path.insert`. The recorded conclusion was that the evidence supports it on well-specified
greenfield work and **does not yet reach work inside existing code, async, or anything needing domain
reasoning about the tape**. O4 is all three at once, and it is on the live emission path.

**So the plan carries the codebase knowledge that the implementer will not go and find.** Ten rules,
and they are checkable rather than advisory:

1. **Every step names the file, the anchor identifier, and a `grep` command that locates it.** Never
   a bare line number. `grep -n "def _signal_update_broadcast_suppressed" src/booksmart/main.py`,
   not `main.py:822`. This repo's line drift is non-uniform and some anchors are exact while others
   are hundreds of lines out, which is worse than uniform drift because a wrong one does not feel
   wrong.
2. **Every new function, test or fixture names an existing sibling to mirror, by identifier.** This
   is the direct countermeasure to the one measured failure. Where the plan says "add a gate", it
   must say which function already does that job for the neighbouring case and that the new one is
   shaped like it.
3. **Write the code out.** Not "add a check for `delivery_suppressed`" but the complete final text of
   the function, ready to paste, with the surrounding lines that locate it.
4. **Write the tests out in full.** Red-before-green is binding here, and a described test invites
   the implementer to derive it from the implementation, which is exactly how two green reviewed
   tests in this repo came to encode the bug they guarded.
5. **State the expected red.** The red step names the assertion that fails and the message it prints,
   so the implementer can tell a correct red from a broken test.
6. **Every verify is one pasteable command with its expected output stated.** Give counts where you
   can. ⚠️ **Where a pass is empty output, say so explicitly in the plan**, because an empty return
   is also what a silently failed command looks like: `ruff` clean is empty, and this host has an
   intermittent fault where a shell accepts a command and runs nothing. Prefer a check whose empty
   output is impossible where one exists.
7. **No step may contain a decision.** Any "if X then Y" must also carry the command that determines
   X and the action for each branch, or it becomes a STOP. Delete every "the implementer decides",
   "the implementer adds by hand" and "the implementer runs them as the check" in the current plan
   and replace each with the resolved instruction.
8. **One commit per step, with the exact commit message written out**, passing the `commit-msg` hook:
   subject at most 72 characters, the summary after the `type(scope):` prefix at most 50, lowercase
   after the prefix, blank line before the body, body wrapped at 72, no trailing period, no em dash,
   no AI attribution footer.
9. **A "do not touch" list and a STOP list, both explicit.** The STOP list includes at minimum: any
   anchor that does not resolve, any test failing before work starts, and anything that would need a
   change to `BaseFeed`, `BaseOptionsFeed`, `.env`, or a Rithmic path in Python.
10. **Name the three pre-commit gates that will block this work, with what satisfies each**, because
    a weak implementer that hits one of these mid-task will thrash: `scripts/hooks/pre-commit` runs
    ruff over staged Python; `scripts/comment_budget.py` caps a comment block at 3 consecutive lines
    and a docstring at 15, and caps the added-comment share at 50% past 10 net added comment lines;
    `scripts/test_hygiene.py` refuses added test lines carrying a nonzero literal `sleep()` or an
    `assert` on another object's private attribute. Tell the implementer to arrange through private
    state if it needs to, and to assert only through the seam.

    ⚠️ **CORRECTION, 2026-09-08: there are FOUR, and I miscounted the one thing this rule exists to
    stop the implementer tripping over.** The wrong number is left above so the error is legible.
    `scripts/hooks/pre-commit` runs `check_encoding.py` **first and over every staged path**, not
    only Python, then ruff, then `comment_budget.py`, then `test_hygiene.py` (`:54`, `:68`, `:78`,
    `:83`); the hook's own header says "Four gates, in that order, and the order is load-bearing."
    The one I missed is the one most likely to fire here, because a markdown or YAML commit takes
    the Python-only early exit at `:59` and still gets encoding-checked. The rev 2 planner caught
    it and I confirmed it at the line. Carried into the plan as premise P84 and written into its
    §0.2.

## Also required of the revised plan

- **The premises table is rebuilt: one row, one claim, one label, one piece of evidence.** Codex B4
  is adopted wholesale, with Fable N3 to N6 folded in as rows. Split every inference off the
  measurement it was drawn from; an inference is almost never **measured**, because what was measured
  is the observation. Evidence is a command or a `file:line`, never a citation to another document,
  since a diagnosis written in a register is a hypothesis somebody recorded. A reason for **not**
  doing something is a load-bearing claim too and gets a row.
- **Test sizes are declared honestly.** Anything touching `bd_session`, a socket, a subprocess, a
  sleep or the wall clock is not small. Unmarked means small and the collection hook applies a 30 s
  budget.
- **Each guard gets a mutation, and the mutation is applied at the seam the user observes rather than
  at the line the test names.** Aiming at the named line lets the test choose its own mutant.
- **Keep the plan's `STATUS` block** and its six fields, and write `NEXT` so a cold reader can act on
  it.
- **No emoji anywhere in code, tests, or commit messages.** Emoji in the plan document itself are
  fine and this repo uses them.
- **Prose standard** is `docs/style-guide.md` over the Google developer documentation style guide.
  Em dashes are allowed conservatively and unspaced; en dashes and the prose double hyphen are
  banned outright.

## Deliverable

The revised `tasks/o4-reemission-split-plan.md`, carrying a short revision header at the top: that it
is rev 2, what changed, that the four operator rulings are closed, and that review-report citations
resolve against `fc68947d`. Then return a summary of what you changed and anything you found that the
adjudication missed.

# Coverage review brief: instruction trim of 2026-09-24

You are reviewing whether a trim of this project's instruction files lost or weakened any operative
rule. This is not a style review and not a code review. Read-only apart from your report.

## Your report, first

Create `docs/agents-md-trim-2026-09-24-review.md` before you read anything else, holding only this
block, and add each section with `Edit` as soon as it is finished:

```
STATUS: in progress
LAST UPDATED: <pasted UTC stamp> <what you just finished>
TOOLS: <which shell answered>
RANGE: 659f7a1f..83bea73a plus the three out-of-repo files below
DONE: <sections written>
NEXT: <what you are about to read>
```

`STATUS: complete` is the last edit of the run. The path is un-ignored by `.gitignore:225`
(`!docs/*-review.md`).

Your first command is `git rev-parse HEAD`; it must print a 40-character sha. Empty means that
shell can't be trusted, so use the other one (`Bash` and `PowerShell` are separate tools). Re-run
it after any empty return from a command whose pass is also empty.

Read files with `Read`, never `cat`/`head`/`sed -n`. The archive's lines are very long: `Read` is
capped at 25,000 tokens per call, so read it in chunks of about 20 to 40 lines and halve the
`limit` if a call is refused. Never open `.env.prod` or `.env.staging`.

## What to compare

| # | before | after |
|---|---|---|
| A | `docs/archive/agents-md-2026-09-24.md` at `27bb0365` (verbatim copy of `e5001b50:AGENTS.md`, 1,063 lines) | `AGENTS.md` at `83bea73a` (273 lines) |
| B | `C:\Users\Tatenda Bwerinofa\.claude\CLAUDE.md.bak-2026-09-24` (SHA256 `A079861DC48EC06F3A72CBC99DDC1BF2A77A180F25AD1FE6F5D5BB65B68749EF`) | `C:\Users\Tatenda Bwerinofa\.claude\CLAUDE.md` (SHA256 `108F0CF6A77A99A627638FCFDCD6AC51A5AB944DDFF370ED6558544177C0087C`) |
| C | `git show 659f7a1f:.claude/agents/<file>` for `opus-planner.md`, `opus-code-reviewer.md`, `opus-plan-reviewer.md`, `fable-planner.md`, `fable-designer.md` | the same files at `83bea73a`, plus the new `opus-planner-xhigh.md` and `opus-designer.md` |
| D | `~/.claude/skills/pin-the-defect/SKILL.md`, before: line 67 read `Applies to every test that guards something that matters, and to every regression test.` | the file now (SHA256 `13D87ACAE2C7D2FEEF2381846C34B7492538C1878E98C3D1021DAF8242FBE2A1`): that line, and one sentence added under "Completion criterion" |
| E | `~/.claude/projects/C--Users-Tatenda-Bwerinofa-Projects-booksmart/memory/feedback_audit_report_first.md`, before: item 2 of "Procedural discipline" read `Reread files immediately after each meaningful patch`, and "How to apply" read `After every non-trivial Edit call, reread the affected region before making the next edit.` | the file now |

For B, confirm the SHA256 of the file you read matches the one above before you trust your reading;
if it does not, say so at the top of the report and review what you found.

## The question

For every **operative rule** in each "before" file (an instruction that changes what an agent
does: a must, a never, a command, a path, a gate, a trap, a STOP condition, a threshold, an order of
steps), find where it lives in the "after" file, and classify it:

- **kept**: same instruction, same force. Don't list these individually; give a count per section.
- **weakened**: still present, but a condition, a number, a command, a path, a scope or its force
  changed. Quote both.
- **lost**: absent from the "after" file and not one of the intended changes below.
- **altered fact**: a command, path, number, file name or line reference that differs between the
  two and is not an intended change. These matter most: a trimmed sentence that now states a wrong
  fact is worse than a missing one.

Work section by section under the archive's own headings. For each weakened, lost or altered
finding give: the before text with its line, the after text with its line (or "absent"), why it is
operative, and the exact text you would restore and where. Label each claim **measured** (a command
you ran), **mechanism** (a `file:line` you opened) or **analytic** (reasoned from reading).

Also check the reverse direction once: anything in an "after" file that states a rule the "before"
file and the intended changes don't support.

## Intended changes, which are not findings

These were ruled by the operator on 2026-09-24 (`tasks/operator-rulings.md`, heading "cut the
instruction and review overhead without lowering quality") or taken as my recommendations under
that ruling:

1. Planning in two tiers on Opus 5.5: `opus-planner` at high for one to three phases,
   `opus-planner-xhigh` at xhigh for four or more or an unknown count. `fable-planner` is not routed
   to.
2. The signal-evaluation council is one `opus-designer` leg on Opus 5.5 at xhigh, with a
   counter-case pass.
3. The STATUS block is updated at each commit and each dispatch, replacing "after every step that
   changes state on disk". The four dispatch facts stay.
4. A `Dnnn` row only for a decision that changes system behaviour; a fact written once, in the
   document that owns it.
5. Reviewers write their report per section rather than per finding; the toolset probe is one
   `git rev-parse HEAD` check, replacing the three-part side-effect probe.
6. The full mutation routine applies to tests guarding the signal and emission path, risk and
   position sizing, and data integrity; elsewhere the committed red-then-green pair is the bar.
7. `tasks/lessons.md` is grepped for the subject before work on it, instead of reviewed whole at
   session start.
8. The global file loses dated narrative (how a rule came to be, what it reversed) and keeps every
   rule. One stale fact was corrected on purpose: §8 said an `Edit` with no prior `Read` is not
   blocked; it now says both cases are refused, per the 2026-08-26 re-measurement in `AGENTS.md`.
9. The audit memory loses its routine reread after every edit.

Narrative moved to the archive on purpose, and not a finding when absent from `AGENTS.md`: the
expired Labor Day 2026-09-07 note; the history of `RITHMIC_ROOT_SYMBOL` being "false on arrival";
graph node, edge and community counts and the string-coverage tables; the 5,928-entry manifest
story; the iceberg directory history; the detail of the superseded GLM and Muse routes (the two
Cline facts are kept); dated incident narratives and the "this bullet used to say" corrections,
where the corrected rule itself is kept. If one of these carries an operative rule that exists
nowhere else, that rule is a finding; the story around it is not.

## Scope limits

Only the files above. Don't review product code, other agent definitions, or the prose quality of
the "after" files. Vale has run on the tier C files; don't re-lint.

## Report shape

The status block, then one section per comparison (A to E), each opening with the kept count and
then the findings. Then the reverse-direction check. Then a summary table: finding, class
(lost / weakened / altered fact), severity (blocker: an agent would now act wrongly; minor: the rule
is recoverable from nearby text), and the restore text. Return the table in your answer as well.

# Contract freeze (D564): phase review, round 2 of 2

```
STATUS: complete
LAST UPDATED: cleanup done and pasted under Cleanup (15 cfr2b-probe-* branches deleted, <sp>\cfr2-wt removed, 20 cfr2*/cfr2b* scratch paths deleted, Get-ChildItem count 0); verdict Pass, blockers 0
TOOLS: FIRST REVIEWER: Bash DEAD (a Bash write of <sp>\cfr2-probe-x4w8zt.txt left no file: PowerShell Test-Path printed ABSENT; Bash `git rev-parse HEAD` returned empty). PowerShell WORKS (`git rev-parse HEAD` printed 1684fdbbb26bd1b93cec00325ba60ee7b32fb3d4 in the main tree, before a peer's 7c9bdc9f landed). The Edit tool is DISABLED in this session ("No such tool available: Edit"), so this file is updated by whole-file Write, each write carrying the full text. markdown-it-py 4.0.0 and mistune 3.2.0 import. git 2.43.0.windows.1. Every command in this review ran through PowerShell. SECOND REVIEWER (2026-09-13): Bash DEAD again: a Bash write of <sp>\cfr2b-probe-q7k2m9.txt holding `probe-q7k2m9` left no file (PowerShell printed ABSENT) and Bash `git rev-parse HEAD` returned empty. PowerShell WORKS: `git rev-parse HEAD` printed 7037ddb4bfbc684c1b859f0c4ffa619ac36eca03 in the main tree (peers have committed past f28aaa7a), and 9d464c0d0ae21bc5b681513aad7bd653c07f5417 at cleanup. No Edit tool; whole-file Write only. Every second-reviewer command runs through PowerShell. Vale resolves on PATH as C:\Users\Tatenda Bwerinofa\AppData\Roaming\npm\vale.exe; the review worktree has no .vale/styles/Google (gitignored package), so Vale ran from the main tree, whose four F5 files are unmodified (`git status --porcelain` over them printed nothing).
CHECKED: blob ids: e937ff01 carries gate 6275ad9f + tests ba1b0cc5 (the red tree), 850f3cd6 and 1684fdbb carry gate b4918bf0 + tests ba1b0cc5, hook 1d868a5e unchanged, accept.txt 27cbc4a8; 850f3cd6 touches only the gate (13+/10-), e937ff01 only the test file (54+/4-). Red state in history: at e937ff01 the test file prints the four FAILED lines step Cb names and `4 failed, 42 passed in 3.95s`; at 1684fdbb `46 passed in 4.39s`. F1 and F2 arms are pure in-memory calls through cf.verdict with literal plans, no private state asserted. Review worktree <sp>\cfr2-wt re-checked by the second reviewer: `status --porcelain` empty, HEAD 1684fdbb, reused. Subject files unchanged on main since 850f3cd6 (`git log 850f3cd6..HEAD` over the gate, test, hook, AGENTS.md, both planners and the style guide printed nothing; control `git log -1 -- scripts/contract_freeze.py` printed 850f3cd6). Commit order is 37d60bee, 344e25b0, e937ff01, 850f3cd6 (all three ancestors of 850f3cd6). (1) CENSUS CLEAN: 760 tracked .md blobs at 920f5267; round 1 and fixed gates read fences differently in 4 files at 985 line positions, CommonMark sides with the fixed gate at all 985; neither of the 2 files carrying a `## CONTRACT` heading is among the 4, and contract_block is identical under both gates in all 760. (2) R2 SHAPES: trailing-whitespace closer 0, closer longer than opener 0, space-separated info string inside an open fence 0; S1-S3 mutants change fence state at 0 positions in 0 files; git grep cross-check agrees (0 and 0, against a positive control of 1,776 attached-info markers; all 14 markers of 4+ characters are equal-length pairs). (3) VALE CLEAN: `vale_changed.py --base 37d60bee~1` over the four F5/F6 Markdown files printed `0 on changed lines, 11 suppressed as pre-existing, across 4 file(s)`; bare Vale's 11 alerts sit on none of the changed lines and their line numbers match source (D530 does not bite these files); the 9 added lines linted alone raise 0 alerts while a planted en dash in the same file raises BookSmart.EnDash. Caller's Step F checker (`True` x5) and Google.Headings:'CONTRACT' count (`0`) at 7c9bdc9f cited, not re-run; nothing seen contradicts them. F6 heading probe re-run independently with accept.txt 27cbc4a8: only `The Frozen CONTRACT Block Is Here` and the capitalized control raise. (4) ROUTE PROBE: a plain `git commit`, `git cherry-pick --continue` after a conflict and `git merge --continue` after a conflict run pre-commit and are refused; `git cherry-pick` (plain and `-e`), `git rebase` (merge backend, `--apply`, and `--continue` after a conflict) and `git revert` (`--no-edit` and `--edit`) run no hook and land the edit (R3); an automatic `git merge` runs commit-msg only and lands the edit, as F5 says. (5) CLEANUP: branches, worktree and scratch removed; output under Cleanup.
CONFIRMED: R1 (non-blocking), R2 (non-blocking), R3 (non-blocking). Blockers: 0.
OUTSTANDING: none. The report is not committed, per the brief.
SCRATCH: none
```

Subject: commits `e937ff01`, `850f3cd6`, `37d60bee`, `344e25b0`, reviewed against `tasks/work-convergence-2026-09-12.md` at `1684fdbb` (CONTRACT lines 102-154, Round 1 fixes lines 500-1359) and round 1's `docs/contract-freeze-phase-review.md`.

Round 2 was finished by a second reviewer from `f28aaa7a`, after the first reviewer stopped on a usage limit. R1, R2, the Refuted S4 entry and the first reviewer's CHECKED line stand as written and were not re-derived.

The `<sp>\cfr2-*` and `<sp>\cfr2b-*` scripts named below were deleted at cleanup, as the brief requires, so the commands are recorded with their output but cannot be re-run from these paths.

## Verdict

**Pass. Blockers: 0.** Three non-blocking findings (R1, R2, R3), each with a trigger, go to `docs/work-inventory.md` rows under the two-round rule.

Against round 1 and the `### Triage` table:

- **F1 and F2** are resolved as described: the red commit fails the four named arms and the fixed tree passes all 46 (first reviewer). R2 records three fence-close clauses the harness still does not pin. None of the three shapes occurs in tracked Markdown today.
- **F3** is resolved in the direction triage asked for, since an edited earlier AMENDED line now licenses nothing. R1 records that the new refusal path prints a reason that is false for that commit.
- **F4** is resolved. The fixed fence rule changes what the gate sees in 4 of 760 tracked Markdown files, and at all 985 changed positions it moves from disagreeing with CommonMark to agreeing with it. No live `## CONTRACT` block reads differently.
- **F5** is narrowed but not closed. The overstatement "refuses anything else" is gone, but the two exceptions `344e25b0` names are not the whole set: cherry-pick, rebase and revert also land an edit to a frozen block with no hook run (R3). The wording comes back to the operator.
- **F6** is resolved. `vale_changed.py` and a planted-alert control find nothing on the F5/F6 lines, and an independent re-run of the heading probe reproduces the style guide sentence.

No CONTRACT check is made false and the gate passes no commit the contract says it refuses: the contract's refusal check is a `git commit --only`, and the positive control shows a plain `git commit` refused. Not escalated to `opus-reviewer`: nothing here touches an irreversible operation or the live trading path, and the scope is the four round 1 fix commits rather than a whole-plan close.

**Cull.** First reviewer: 4 mutant survivors plus the F3 message check, giving R1 and R2 verified and S4 refuted. Second reviewer: 6 raw, 1 verified (R3), 5 refuted (listed under Refuted).

## Findings

### R1 [non-blocking] scripts/contract_freeze.py:33,87-89@850f3cd6: the F3 fix added a refusal path whose message is false. A commit that adds a new AMENDED line but edits an old one is told it "adds no AMENDED line", and the advice tells the author to add one.

- **Problem.** Before `850f3cd6`, `CHANGED` was returned only when the commit added no new AMENDED line, so `"changes the frozen ## CONTRACT block and adds no AMENDED line"` was always true. The F3 fix (`amendments(old) <= amendments(new) and amendments(new) - amendments(old)`) returns the same `CHANGED` when the commit does add one and also edits or drops an earlier one. `main()` prints that reason verbatim (`:130`, `:147`), and the advice lines at `:149-153` say to "rule the change and add `**AMENDED:** Dnnn <reason>` inside it", which the author has already done. Nothing in the output names the edited earlier line, so the obvious response is to add another AMENDED line, which is refused the same way. A second shape reaches the same message: an old AMENDED line whose reason wraps onto a second line is rewrapped in a commit that also adds a ruled change. The words comparison treats a rewrap as "not an edit" (`words` docstring, `:72`), but `amendments()` keeps only the first physical line, so the rewrap reads as an edited amendment. The round 1 gate licensed that commit.
- **Command** (`python <sp>\cfr2-seam.py <sp>\cfr2-wt`, gates loaded from blobs `b4918bf0` and `6275ad9f`), output:
  ```
  F3 shape: verdict = 'changes the frozen ## CONTRACT block and adds no AMENDED line'
  F3 shape: AMENDED lines added by the commit = ['**AMENDED:** D1000 ruled again', '**AMENDED:** D999 the operator ruled it in.']
  F3 shape: AMENDED lines dropped by the commit = ['**AMENDED:** D999 the operator ruled it in']
  rewrapped old AMENDED + new AMENDED: fixed gate = 'changes the frozen ## CONTRACT block and adds no AMENDED line'  round1 gate = None
  rewrap alone: fixed gate = None
  ```
- **Why it matters.** The refusal direction is right (F3 wanted exactly this commit refused), so the gate passes nothing it should refuse and no CONTRACT check turns false. But a refusal message that contradicts the staged text is the fastest route to `--no-verify`, which the same output says is not the answer. D497 holds that the failure message is part of the gate. `test_editing_an_old_amended_line_licenses_nothing` asserts `== cf.CHANGED`, so it pins the misleading string.
- **Fix.** Give the new path its own reason, for example `EDITED = "edits or drops an earlier AMENDED line; amendments are appended, never edited"`, returned when `not amendments(old) <= amendments(new)`, ahead of the added-line test; point the two parametrized arms at it. Whether a rewrapped amendment should count as edited is a coding call: comparing each amendment by its words to the next blank or marker line would license it, and leaving it refused is defensible once the message says why.
- **Trigger.** The first real commit refused with this message while it carries a new AMENDED line, or the next commit to `scripts/contract_freeze.py`, whichever comes first.

### R2 [non-blocking] tests/scripts/test_contract_freeze.py:38-44,129-139@e937ff01: three clauses of the new fence-close rule are unpinned, and two of them switch a freeze off silently when broken.

- **Problem.** The CommonMark close rule at `scripts/contract_freeze.py:26,51` has four parts: same character, at least as long, nothing but whitespace after, and an info string that may be space-separated. The harness pins the first two halves (M21, M22) and the bare-closer half (M23). Three further mutants of the same line survive all 46 tests:
  - S1 `and not marker.group(2).strip()` to `and not marker.group(2)`: a closer with trailing whitespace no longer closes.
  - S2 `marker.group(1).startswith(fence)` to `marker.group(1) == fence`: a closer longer than its opener no longer closes.
  - S3 `(.*)` to `(\S*)` in `FENCE`: an info string after a space (`` ``` sh ``) now closes a fence.
- **Command** (`python <sp>\cfr2-mutants.py <sp>\cfr2-wt`, mutants written to the review worktree's gate and restored byte-identical), output:
  ```
  BASELINE exit=0 46 passed in 3.79s
  S1 closer may not carry trailing whitespace: SURVIVED exit=0 46 passed in 3.49s
  S2 closer must be exactly as long as the opener: SURVIVED exit=0 46 passed in 3.73s
  S3 a space-separated info string closes a fence: SURVIVED exit=0 46 passed in 3.45s
  S4 AMENDED lines compared unstripped: SURVIVED exit=0 46 passed in 3.54s
  RESTORED exit=0 46 passed in 3.52s identical=True
  ```
  Seam effect, in memory (`<sp>\cfr2-seam.py`), each case an edit inside a frozen block:
  ```
  S1 trailing-space closer above block: fixed gate='changes the frozen ## CONTRACT block and adds no AMENDED line' mutant=None round1 gate='changes the frozen ## CONTRACT block and adds no AMENDED line'
  S2 longer closer above block: fixed gate='changes the frozen ## CONTRACT block and adds no AMENDED line' mutant=None round1 gate='changes the frozen ## CONTRACT block and adds no AMENDED line'
  S3 spaced info string inside block: fixed gate='changes the frozen ## CONTRACT block and adds no AMENDED line' mutant=None round1 gate=None
  ```
- **Why it matters.** The gate is correct today, so this is a sensitivity gap and not a shipped defect, the same class as round 1's F1 and F2. S1 and S2 are the dangerous direction: a fence above the block that never closes hides the `## CONTRACT` heading, so the gate returns `None` for an edit to a frozen block, with no message. S3 is the F4 defect's own shape with a space added, and the fixed gate is right on it where the round 1 gate was wrong. S4 is recorded under Refuted, not here.
- **Weight (second reviewer, OUTSTANDING item 2).** None of the three shapes occurs anywhere in tracked Markdown today: 0 trailing-whitespace closers, 0 closers longer than their opener, 0 space-separated info strings inside an open fence, over 760 files (output under Checked clean). So R2 guards a shape an author has not yet written here, which keeps it non-blocking; it does not reopen it.
- **Fix.** Add three entries to `FENCED` (a closer carrying a trailing space, a closer one character longer than its opener, and `` ```md `` holding `` ``` sh ``), so both parametrized arms run over them, and add S1 to S3 to `cf-mutants.py` as M28 to M30.
- **Trigger.** The next commit to `scripts/contract_freeze.py` or `tests/scripts/test_contract_freeze.py`, which is also DE-64's trigger for F7.

### R3 [non-blocking] AGENTS.md:26, .claude/agents/opus-planner.md:83 and .claude/agents/fable-planner.md:88 @344e25b0: the F5 fix names two routes the freeze does not refuse, and cherry-pick, rebase and revert are three more. Each lands a commit that edits a frozen block, with no hook run and nothing printed.

- **Problem.** Round 1's F5 was that "refuses anything else" overstates. `344e25b0` replaced the claim with two named exceptions. `AGENTS.md` now reads "The gate does not score a plan file that is deleted or re-created, and a merge that git commits on its own runs no pre-commit hook, so neither is refused", and both planners read "The hook does not score a deleted or re-created plan file, and a merge that git commits on its own never runs it". The sentence before, in `AGENTS.md`, says the gate "refuses a commit that changes the block's words or removes it", so a reader takes the two exceptions as the complete set. They are not. Measured on git 2.43.0.windows.1, a plain `git cherry-pick`, `git cherry-pick -e`, `git rebase` on either backend, `git rebase --continue` after a resolved conflict, and `git revert` with `--no-edit` or `--edit` all commit through git's sequencer without running `pre-commit`, and each lands a commit that the gate, run by hand over that commit, refuses. The revert case needs no branch at all: `git revert <dating commit>` removes the FROZEN date from a frozen block and lands. Two conflict routes do run the hook and are refused: `git cherry-pick --continue` and `git merge --continue`.
- **Command.** In the review worktree `<sp>\cfr2-wt` at `1684fdbb`, `git -C <sp>\cfr2-wt config core.hooksPath` printed `scripts/hooks`. `python <sp>\cfr2b-routes.py <sp>\cfr2-wt <sp>` built four probe commits through the real hooks, each of which passed because the block was not yet frozen or the file was new. Base `ca486c94` adds `tasks/cfr2b-probe-plan.md` with a `## CONTRACT` block whose FROZEN line is the placeholder. From base, edit `ff29b518` changes deliverable eight, conflict `7771bd1f` changes the placeholder line and deliverable eight, and frozen `851be71b` dates the FROZEN line. The script then ran each route on its own `cfr2b-probe-<route>` branch with `GIT_EDITOR=true` and `GIT_TRACE` written to a file, and ran `python scripts/contract_freeze.py --range HEAD~1..HEAD` over each commit that landed. Condensed output (13.9 s, exit 0):

  | Route | Exit | Commit landed | Hooks in `GIT_TRACE` | Gate by hand over `HEAD~1..HEAD` |
  |---|---|---|---|---|
  | control: edit staged, `git commit -m ...` | 1 | no | `scripts/hooks/pre-commit` | refused by the hook itself |
  | `git cherry-pick ff29b518` | 0 | `eefad939` | NONE | exit 1, `changes the frozen ## CONTRACT block and adds no AMENDED line` |
  | `git cherry-pick -e ff29b518` | 0 | `c62e3c7d` | NONE | exit 1, same line |
  | `git cherry-pick 7771bd1f`, resolve, `git cherry-pick --continue` | 1 | no | `scripts/hooks/pre-commit` | refused by the hook itself |
  | `git rebase 851be71b` (from the edit branch) | 0 | `d36fd580` | NONE | exit 1, same line |
  | `git rebase --apply 851be71b` | 0 | `d36fd580` | NONE | exit 1, same line |
  | `git rebase 851be71b` (from the conflict branch), resolve, `git rebase --continue` | 0 | `ca1561fa` | NONE | exit 1, same line |
  | `git revert --no-edit HEAD` (HEAD is the dating commit) | 0 | `bfbb0bfa` | NONE | exit 1, same line |
  | `git revert --edit HEAD` | 0 | `40b25294` | NONE | exit 1, same line |
  | `git merge --no-ff --no-edit ff29b518` (the case F5 names) | 0 | `e5d18193` | `scripts/hooks/commit-msg` only | exit 1, same line |
  | `git merge --no-edit 7771bd1f`, resolve, `git merge --continue` | 1 | no | `scripts/hooks/pre-commit` | refused by the hook itself |

  Verbatim excerpts:
  ```
  ROUTE cp
    $ git cherry-pick ff29b518c14f6d9f80a52547ad96eb3b9ed124d9  -> exit 0
      | [cfr2b-probe-cp eefad939] tasks(probe): edit deliverable eight
    HEAD 851be71b -> eefad939  subject='tasks(probe): edit deliverable eight'  staged-or-conflicted=False
    hooks invoked (GIT_TRACE): NONE
    gate --range HEAD~1..HEAD (851be71b..eefad939): (1, ['contract_freeze: tasks/cfr2b-probe-plan.md: changes the frozen ## CONTRACT block and adds no AMENDED line'])
  ROUTE rbc
    $ git rebase --continue  -> exit 0
      | [detached HEAD ca1561fa] tasks(probe): edit the placeholder line
      | Successfully rebased and updated refs/heads/cfr2b-probe-rbc.
    hooks invoked (GIT_TRACE): NONE
    gate --range HEAD~1..HEAD (851be71b..ca1561fa): (1, ['contract_freeze: tasks/cfr2b-probe-plan.md: changes the frozen ## CONTRACT block and adds no AMENDED line'])
  ROUTE rv
    $ git revert --no-edit HEAD  -> exit 0
      | [cfr2b-probe-rv bfbb0bfa] Revert "tasks(probe): freeze the probe plan"
    hooks invoked (GIT_TRACE): NONE
    gate --range HEAD~1..HEAD (851be71b..bfbb0bfa): (1, ['contract_freeze: tasks/cfr2b-probe-plan.md: changes the frozen ## CONTRACT block and adds no AMENDED line'])
  ROUTE cpc
    $ git cherry-pick --continue  -> exit 1
      | contract_freeze: refusing the commit.
      | contract_freeze: tasks/cfr2b-probe-plan.md: changes the frozen ## CONTRACT block and adds no AMENDED line
    hooks invoked (GIT_TRACE): ["run_command: GIT_EDITOR=: GIT_INDEX_FILE='C:/Users/Tatenda Bwerinofa/Projects/booksmart-terminal/.git/worktrees/cfr2-wt/index' scripts/hooks/pre-commit"]
  ```
- **Refutation attempted.** (a) *"A merge that git commits on its own" already covers these, because cherry-pick, rebase and revert use git's merge machinery.* This reading fails. `git cherry-pick --continue` runs the hook while `git rebase --continue` does not, so no reading of "merge" draws the line where git draws it, and a reader of doctrine means `git merge` by the word. (b) *`GIT_TRACE` missed a hook run.* The control and both refused conflict routes show `scripts/hooks/pre-commit` in the trace, and the automatic merge shows `commit-msg`, so the trace captures hook runs. Independently, every unrefused commit is refused when the gate is run by hand over it, so a hook that had run would have refused it. (c) *The routes are unlikely here.* That goes to weight, not truth. DE-66 records that legs land by path checkout, and a revert of a dating commit needs no branch at all.
- **Why it matters.** The D564 bullet and the planner definitions are the only place an author learns which routes the freeze does not guard. DE-66 says of merges that "the doctrine is true as it stands", and that holds for merges only. No CONTRACT check turns false, because the contract's refusal check is a `git commit --only` and the control shows that refused, and no deliverable or anti-goal names these routes. So this is wording a human reads, and it comes back to the operator. No replacement prose is drafted here.
- **What the operator's decision needs.** The exact routes are in the table above. In the record, DE-66's option (b), a plan's close running `python scripts/contract_freeze.py --range <dating-sha>..HEAD`, is the only candidate that sees every route. Its option (a), a `pre-merge-commit` hook, closes only `git merge`, and DE-66 already says it misses a rebase.
- **Trigger.** DE-66 opening under either arm, or the next edit to the D564 bullet in `AGENTS.md` or to either planner's Contract line, whichever comes first.

## Refuted

- **S4, `amendments()` compares lines unstripped, SURVIVED.** Not a finding. Its only seam effect is an over-refusal (`S4 re-indented old AMENDED plus a new one: fixed gate=None mutant='changes the frozen ## CONTRACT block and adds no AMENDED line'`), in the safe direction, for an amendment re-indented in the same commit that adds another. An arm for it would pin whitespace handling nobody relies on.
- **Second reviewer, candidate 1: the CommonMark close rule reads some tracked file worse than the round 1 rule did.** Refuted by the census and the per-position arbiter (item 1): 985 changed positions, CommonMark agrees with the fixed gate at all 985, and no real block changes.
- **Candidate 2: the R2 closer shapes occur in tracked Markdown, which would make R2 weightier.** Refuted (item 2): 0 of each shape over 760 files, cross-checked with `git grep -P` against a positive control.
- **Candidate 3: a Vale alert on an F5/F6 line was dropped by D530's line-number drift.** Refuted (item 3): the reported line numbers match source in these files, and the added lines linted alone raise nothing while a planted en dash fires.
- **Candidate 4: the F6 style guide sentence does not reproduce.** Refuted: with `accept.txt` blob `27cbc4a8`, the heading probe raises only `The Frozen CONTRACT Block Is Here` and the capitalized control (output under Checked clean).
- **Candidate 5: F5's merge clause is itself wrong.** Refuted (item 4): an automatic `git merge` runs `commit-msg` and not `pre-commit` and lands the edit, as the sentence says. A conflicted merge finished with `git merge --continue` runs `pre-commit` and is refused, which is consistent with "on its own".

## Checked clean (second reviewer)

### Item 1: the fixed fence rule against the round 1 rule, over every tracked Markdown file

`python <sp>\cfr2b-census.py <sp>\cfr2-wt 920f5267` loads both gates from their blobs (`6275ad9f`, `b4918bf0`) and the S1-S3 mutants from `b4918bf0` by string replacement, reads every tracked `.md` blob at main `920f52677d96074729c37563dc4f7859fb3db653` through `git cat-file --batch`, and computes the fence state before every line under each rule. It inserts a probe `## CONTRACT` at 1,793 sampled positions and calls each gate's real `contract_block` to check the instrumented state; there were no mismatches. It then parses each divergence with markdown-it-py's `commonmark` preset. Output (exit 0, 5.8 s):

```
REV 920f52677d96074729c37563dc4f7859fb3db653
tracked .md blobs scanned: 760
with a fence marker line: 444
files where round1 and fixed fence state differ: 4
line positions where they differ: 985
of those, level-1/2 heading lines (END): 9
instrumented-state validation: {'probes': 1793}
files carrying a col-0 '## CONTRACT' line: 2
   tasks/d563-autoheal-alert-2026-09-13.md  block_seen=True  frozen=False
   tasks/work-convergence-2026-09-12.md  block_seen=True  frozen=True
real contract_block differs round1 vs fixed: 0
divergence triggers (path, line index, trigger line, round1 sees heading, fixed sees, CommonMark sees): 5
   arbiter tally: {'fixed==CM': 5, 'round1!=CM': 5}
    ('docs/o4-plan-rev3-review-opus-2026-09-09.md', 703, '```powershell', True, False, False)
    ('docs/prompt-audit-2026-09-07.md', 358, ' ```bash', True, False, False)
    ('tasks/d548-fable-leg-brief-2026-09-10.md', 57, '```', True, False, False)
    ('tasks/uoa-source-blocks.md', 128, '```python', True, False, False)
    ('tasks/uoa-source-blocks.md', 551, '```python', True, False, False)
R2 shape prevalence (occurrences, files):
   T1 trailing-whitespace closer: 0 in 0 files
   T2 closer longer than opener: 0 in 0 files
   T3 space-separated info string inside an open fence: 0 in 0 files
   T4 attached info string inside an open fence (F4 shape): 6 in 2 files
mutant S1: real contract_block differs from fixed in 0 files; fence state differs at 0 positions in 0 files
mutant S2: real contract_block differs from fixed in 0 files; fence state differs at 0 positions in 0 files
mutant S3: real contract_block differs from fixed in 0 files; fence state differs at 0 positions in 0 files
```

The census arbitrates only where a divergence starts, so a second script checked every position inside the four files instead. `python <sp>\cfr2b-arbiter.py <sp>\cfr2-wt 920f5267 <the four files>` inserts a probe heading before every line, calls both real `contract_block` functions, and parses each disagreement with CommonMark. It is independent of the instrumented state machines and lands on the same 985 positions. Output (exit 0, 20.8 s):

```
docs/o4-plan-rev3-review-opus-2026-09-09.md 820 lines: {'positions': 2, 'fixed==CM': 2, 'round1!=CM': 2}
docs/prompt-audit-2026-09-07.md 449 lines: {'positions': 18, 'fixed==CM': 18, 'round1!=CM': 18}
tasks/d548-fable-leg-brief-2026-09-10.md 193 lines: {'positions': 15, 'fixed==CM': 15, 'round1!=CM': 15}
tasks/uoa-source-blocks.md 1433 lines: {'positions': 950, 'fixed==CM': 950, 'round1!=CM': 950}
TOTAL {'positions': 985, 'fixed==CM': 985, 'round1!=CM': 985}
```

**Reading.** The fixed rule changes what the gate sees in 4 of 760 tracked Markdown files, and at every one of the 985 changed positions it moves from disagreeing with CommonMark to agreeing with it. The triggers are the F4 shape (an attached info string inside an open fence: ```` ```powershell ````, ```` ```python ````, ```` ```bash ````) and one bare ```` ``` ```` inside a longer fence, which the round 1 rule closed early. No position moved the other way. Only 2 files carry a `## CONTRACT` heading (the one frozen block is `tasks/work-convergence-2026-09-12.md`), neither is among the 4, and `contract_block` returns the same block under both gates in all 760 files. So the fix changes no live freeze. It only corrects files that could gain a block later.

### Item 2: the R2 closer shapes in tracked Markdown

These come from the same census run: 0 trailing-whitespace closers, 0 closers longer than their opener, 0 space-separated info strings inside an open fence, and 0 openers with a space-separated info string. Each of S1, S2 and S3 changes the fence state at 0 positions in 0 files and the real block in 0 files. R2's weight is recorded in R2 above.

Because a zero from one script is not evidence of absence, `git grep -P` at the same revision cross-checked it (PowerShell, over `*.md` and `*.MD`):

```
control (attached info string markers):
1776
space-separated info string markers:
trailing-whitespace markers:
markers of 4+ chars:
14
```

The two middle patterns (`^ {0,3}(`{3,}|~{3,})[ \t]+\S` and `^ {0,3}(`{3,}|~{3,})[ \t]+\r?$`) print no match, against 1,776 for the control pattern. The 14 markers of four or more characters are seven equal-length opener and closer pairs (`~~~~` at 42/88 and 489/533, ```` ```` ```` at 702/706, `~~~~` at 388/393, and three ```` ````text ```` / ```` ```` ```` pairs at 37/115, 133/147, 159/174), so no closer is longer than its opener.

### Item 3: Vale over the F5 and F6 lines

`git log --oneline 37d60bee~1..1684fdbb` over the F5/F6 paths lists only `344e25b0` and `37d60bee`, and `git log 1684fdbb..HEAD -- .vale.ini .vale scripts/vale_changed.py` prints nothing, so a `--base 37d60bee~1` diff scores exactly the F5 and F6 added lines. From the main tree, in PowerShell:

```
> python scripts/vale_changed.py --base 37d60bee~1 -- AGENTS.md .claude/agents/opus-planner.md .claude/agents/fable-planner.md docs/style-guide.md
vale_changed: 0 on changed lines, 11 suppressed as pre-existing, across 4 file(s)
exit=0
```

The added lines (`git diff --unified=0 37d60bee~1 344e25b0`) are `fable-planner.md:88`, `opus-planner.md:83`, `AGENTS.md:26` and `style-guide.md:353-358`. Bare `vale --output=line` over the same four files returns 11 alerts (exit 1): eight in `AGENTS.md` at 1, 216, 226, 709, 766, 876, 1023 and 1041, three in `opus-planner.md` at 20, 57 and 80, and none in the other two files. None of them is on a changed line. D530 records that Vale's line numbers can drift from source lines, so the filter could have dropped a real alert. It did not here: `Grep -n` puts the quoted text of three `AGENTS.md` alerts at exactly 216, 709 and 876, and `opus-planner.md:80` is the "same labels and same evidence bar" line that the diff context shows sitting three lines above the changed line 83.

A positive control rules out a Vale that lints nothing. `python <sp>\cfr2b-vale-control.py` writes the 9 added lines alone into `<sp>\cfr2b-vale-control.md`, plants an en dash on the last line, and lints the file with the repo's `.vale.ini`. The same `[*.md]` section governs all four source files. Output:

```
added lines: 9 control file lines: 13
...\cfr2b-vale-control.md:13:35:BookSmart.EnDash:Don't use an en dash or a prose double hyphen ('–'). Use a hyphen, the word 'to', or rewrite the sentence.
vale exit 1
```

The planted line fires and the 9 F5/F6 lines raise nothing. The caller's Step F checker (`True` on each of the five files) and the CONTRACT's Vale control (`Google.Headings:'CONTRACT'` count `0`), both run at `7c9bdc9f`, are cited rather than re-run. Nothing here contradicts them.

**F6 heading probe, re-run independently.** `git status --porcelain -- .vale .vale.ini` printed nothing in the main tree, and `git rev-parse HEAD:.vale/styles/config/vocabularies/BookSmart/accept.txt` printed `27cbc4a87a92f9ed789b633389cd0848505fe9d0`. `<sp>\cfr2b-vale-headings.md` holds `## CONTRACT`, `## Contract roll handling`, `## The front-month contract`, `## The Frozen CONTRACT Block Is Here` and `## A Heading That Is Wrongly Capitalized Everywhere`. `vale --output=line --config .vale.ini` over it printed exactly two alerts, so the style guide sentence holds:

```
...\cfr2b-vale-headings.md:15:4:Google.Headings:'The Frozen CONTRACT Block Is Here' should use sentence-style capitalization.
...\cfr2b-vale-headings.md:19:4:Google.Headings:'A Heading That Is Wrongly Capitalized Everywhere' should use sentence-style capitalization.
```

### Item 4: history-rewriting routes against the F5 sentence

Recorded in full under R3, because three of the routes skip the hook. The part that came back clean: a plain `git commit` of the edit is refused by the hook, as is a conflicted cherry-pick finished with `git cherry-pick --continue` and a conflicted merge finished with `git merge --continue`. The automatic `git merge` runs `commit-msg` only and lands the edit, which is exactly what F5's merge clause says. The script left the worktree at `1684fdbb` with `reset --hard` after aborting any in-progress sequence.

## Cleanup

Run in PowerShell from the main tree. First, the branches and the worktree (`git -C <sp>\cfr2-wt status --porcelain` printed nothing before the delete, and HEAD was `1684fdbb`):

```
1684fdbbb26bd1b93cec00325ba60ee7b32fb3d4
branches: 15
Deleted branch cfr2b-probe-base (was ca486c94).
Deleted branch cfr2b-probe-conflict (was 7771bd1f).
Deleted branch cfr2b-probe-cp (was eefad939).
Deleted branch cfr2b-probe-cpc (was 851be71b).
Deleted branch cfr2b-probe-cpe (was c62e3c7d).
Deleted branch cfr2b-probe-direct (was 851be71b).
Deleted branch cfr2b-probe-edit (was ff29b518).
Deleted branch cfr2b-probe-frozen (was 851be71b).
Deleted branch cfr2b-probe-mg (was e5d18193).
Deleted branch cfr2b-probe-mgc (was 851be71b).
Deleted branch cfr2b-probe-rb (was d36fd580).
Deleted branch cfr2b-probe-rba (was d36fd580).
Deleted branch cfr2b-probe-rbc (was ca1561fa).
Deleted branch cfr2b-probe-rv (was bfbb0bfa).
Deleted branch cfr2b-probe-rve (was 40b25294).
worktree remove exit=0
```

Then the scratch paths, the recount, and the checks that nothing else was left:

```
before: 20
cfr2-census.py
cfr2-mutants.py
cfr2-seam.py
cfr2b-arbiter.py
cfr2b-census.py
cfr2b-routes.py
cfr2b-trace-cp.txt
cfr2b-trace-cpc.txt
cfr2b-trace-cpe.txt
cfr2b-trace-direct.txt
cfr2b-trace-mg.txt
cfr2b-trace-mgc.txt
cfr2b-trace-rb.txt
cfr2b-trace-rba.txt
cfr2b-trace-rbc.txt
cfr2b-trace-rv.txt
cfr2b-trace-rve.txt
cfr2b-vale-control.md
cfr2b-vale-control.py
cfr2b-vale-headings.md
after: 0
branches: 0
```

`git worktree list` no longer shows `cfr2-wt`. The worktrees it still lists (`pf12`, `wt-step10`, `cf-verify-fix`, `booksmart-ba-fade`, `booksmart-contract-freeze-fix`, `booksmart-hc1b`, `booksmart-o4`, `booksmart-oc`, `booksmart-terminal-regime`) belong to other sessions and were not touched. In the main tree, `git status --porcelain -- docs/contract-freeze-round-2-review.md tasks/cfr2b-probe-plan.md` printed only ` M docs/contract-freeze-round-2-review.md`, so the probe plan never reached main. Main HEAD at cleanup was `9d464c0d0ae21bc5b681513aad7bd653c07f5417`. The report is not committed.

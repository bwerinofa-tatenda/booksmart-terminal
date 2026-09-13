# Contract freeze (D564): phase review, round 2 of 2

```
STATUS: in progress
LAST UPDATED: R1 and R2 written after the red-state check, four own seam mutants and an in-memory seam script
TOOLS: Bash DEAD (a Bash write of <sp>\cfr2-probe-x4w8zt.txt left no file: PowerShell Test-Path printed ABSENT; Bash `git rev-parse HEAD` returned empty). PowerShell WORKS (`git rev-parse HEAD` printed 1684fdbbb26bd1b93cec00325ba60ee7b32fb3d4 in the main tree, before a peer's 7c9bdc9f landed). The Edit tool is DISABLED in this session ("No such tool available: Edit"), so this file is updated by whole-file Write, each write carrying the full text. markdown-it-py 4.0.0 and mistune 3.2.0 import. git 2.43.0.windows.1. Every command in this review ran through PowerShell.
CHECKED: blob ids: e937ff01 carries gate 6275ad9f + tests ba1b0cc5 (the red tree), 850f3cd6 and 1684fdbb carry gate b4918bf0 + tests ba1b0cc5, hook 1d868a5e unchanged, accept.txt 27cbc4a8; 850f3cd6 touches only the gate (13+/10-), e937ff01 only the test file (54+/4-). Red state in history: at e937ff01 the test file prints the four FAILED lines step Cb names and `4 failed, 42 passed in 3.95s`; at 1684fdbb `46 passed in 4.39s`. F1 and F2 arms are pure in-memory calls through cf.verdict with literal plans, no private state asserted.
CONFIRMED: R1 (non-blocking), R2 (non-blocking)
OUTSTANDING: CommonMark census of the fixed fence rule over tracked Markdown; prevalence of the R2 closer shapes; the fix= text check; Vale on the F5/F6 text and the deliverable 3 check; a live cherry-pick/rebase/revert probe against the new F5 sentences
SCRATCH: <sp>\cfr2-wt (detached worktree at 1684fdbb, status `## HEAD (no branch)` after the mutant pass), <sp>\cfr2-mutants.py, <sp>\cfr2-seam.py, <sp>\cfr2-census.py
```

Subject: commits `e937ff01`, `850f3cd6`, `37d60bee`, `344e25b0`, reviewed against `tasks/work-convergence-2026-09-12.md` at `1684fdbb` (CONTRACT lines 102-154, Round 1 fixes lines 500-1359) and round 1's `docs/contract-freeze-phase-review.md`.

## Verdict

Pending.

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
- **Fix.** Add three entries to `FENCED` (a closer carrying a trailing space, a closer one character longer than its opener, and `` ```md `` holding `` ``` sh ``), so both parametrized arms run over them, and add S1 to S3 to `cf-mutants.py` as M28 to M30.
- **Trigger.** The next commit to `scripts/contract_freeze.py` or `tests/scripts/test_contract_freeze.py`, which is also DE-64's trigger for F7.

## Refuted

- **S4, `amendments()` compares lines unstripped, SURVIVED.** Not a finding. Its only seam effect is an over-refusal (`S4 re-indented old AMENDED plus a new one: fixed gate=None mutant='changes the frozen ## CONTRACT block and adds no AMENDED line'`), in the safe direction, for an amendment re-indented in the same commit that adds another. An arm for it would pin whitespace handling nobody relies on.

# Brief: bias backtest, two more cases, Steps 1 to 4 (D651)

Work in the worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal-wt-bias-cases2`,
branch `bias-cases2`, cut from `main` at the commit that adds this brief. Do not touch the main
working tree.

Carry out Steps 1 to 4 of `tasks/bias-backtest-cases2-plan-2026-10-20.md`, in order, one commit
per step, exactly as the plan's `## Steps` section says. Read its CONTRACT, Decisions and Risks
first. The CONTRACT is frozen: don't edit it.

- Files: `scripts/bias_backtest.py` and `tests/scripts/test_bias_backtest.py` only.
- Red commits change only the test file, and their new tests must fail for the reason the step
  names. Show the failing output in your report.
- After every step run the plan's implementer gates (file-scoped pytest with the step's expected
  count, `ruff --no-cache` on the two files, and the plan's fingerprint command at every step). Paste
  each output in your report.
- If an expected value in a test disagrees with the engine after a green step, or the fingerprint
  changes, or a live run takes over 10 minutes: stop and report. Don't edit the test to match.
- Commit messages: conventional prefix (`test(bias):`, `feat(bias):`, `refactor(bias):`), summary
  after the prefix at most 50 characters, no em dash, no AI attribution or Co-Authored-By line.
- Don't merge, push, deploy, or run the full suite; the caller does that.

Report: write `tasks/bias-backtest-cases2-impl-report-2026-10-20.md` in the worktree and commit it
last. Per step: the sha, the gate outputs, and anything you decided that the plan didn't.

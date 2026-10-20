# Brief: bar-pattern measurement, Steps 0 to 4

Work in the worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal-wt-bar-patterns`,
branch `bar-patterns`, cut from `main` at the commit that adds this brief. Do not touch the main
working tree.

Carry out Steps 0 to 4 of `tasks/bar-patterns-plan-2026-10-20.md`, in order, one commit per red or
green step, exactly as the plan's `## Steps` section says. Read its CONTRACT, Premises, Decisions
and Risks first. The CONTRACT is frozen: don't edit it. Step 5 (the run) is the caller's.

- Files: `scripts/bar_patterns.py` and `tests/scripts/test_bar_patterns.py` only. Import from
  `scripts/bias_backtest.py` and the candles model; never edit them.
- Red commits change only the test file, and their new tests must fail for the reason the step
  names. Show the failing output in your report.
- After every step run the plan's implementer gates (file-scoped pytest with the step's expected
  count, `ruff --no-cache` on the two files). Paste each output in your report.
- Run the three mutations of Step 4 after the green commit; for each, paste the killing failure and
  confirm the revert with `git diff --stat` empty.
- No database access from the worktree (it has no `.env.prod`). If a step seems to need one, stop
  and report.
- If an expected value in a test disagrees with the code after a green step: stop and report. Don't
  edit the test to match.
- Commit messages: conventional prefix (`test(patterns):`, `feat(patterns):`), summary after the
  prefix at most 50 characters, no em dash, no AI attribution or Co-Authored-By line.
- Don't merge, push, deploy, or run the full suite; the caller does that.

Report: write `tasks/bar-patterns-impl-report-2026-10-20.md` in the worktree and commit it last. Per
step: the sha, the gate outputs, and anything you decided that the plan didn't.

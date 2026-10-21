# Brief: bias backtest cases C1 to C5 and the replay arguments, Steps 1.1 to 3.3

Work in the worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal-wt-bias-cases3`,
branch `bias-cases3`, cut from `main` at the commit that adds this brief. Do not touch the main
working tree.

Carry out Steps 1.1 to 3.3 of `tasks/bias-backtest-cases3-plan-2026-10-21.md`, in order, one commit
per step, exactly as the plan's `## Steps` section says. Read its CONTRACT, Decisions and Risks
first. The CONTRACT is frozen: don't edit it. Skip the "Caller steps" section; those are mine.

- Files: `scripts/bias_backtest.py`, `scripts/bias_replay.py`, `tests/scripts/test_bias_backtest.py`
  and `tests/scripts/test_bias_replay.py` only.
- Baselines at the cut: engine tests 83 passed, replay tests 21 passed.
- Prefactor commits (1.1, 3.1) touch no test file. Red commits change only a test file, and their
  new tests must fail with the message the step names. Show the failing output in your report.
- After every step run the step's gates: the file-scoped pytest with the expected count, `ruff
  --no-cache` on the four files, and, on the engine steps, the fingerprint command with the step's
  `N`. Paste each output in your report.
- Stop and report, don't work around: a fingerprint difference, an expected test value that
  disagrees with the code after a green step, an existing test that fails or needs an assert edit,
  or a single command running over 10 minutes. Don't edit a test to match the code.
- Write the report after every step, not at the end: a step not written down has to be redone.
- Commit messages: conventional prefix (`test(bias):`, `feat(bias):`, `refactor(bias):`), summary
  after the prefix at most 50 characters, no em dash, no AI attribution or Co-Authored-By line.
- Don't merge, push, deploy, launch the replay, or run the full suite; the caller does that.

Report: `tasks/bias-backtest-cases3-impl-report-2026-10-21.md` in the worktree, committed with each
step. Per step: the sha, the gate outputs, and anything you decided that the plan didn't.

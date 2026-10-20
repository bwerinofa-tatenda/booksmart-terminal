# Brief: follow-through measurement, Steps 0 to 4

Work in the worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal-wt-follow-through`,
branch `follow-through`, cut from `main` at the commit that adds this brief. Do not touch the main
working tree.

Carry out Steps 0 to 4 of `tasks/follow-through-plan-2026-10-20.md`, in order, one commit per red or
green step, exactly as the plan's `## Steps` section says. Read its CONTRACT, Premises, Decisions
D1 to D13 and Risks first. The CONTRACT is frozen: don't edit it. Step 5 (the run) is the caller's.

- Files: `scripts/follow_through.py` and `tests/scripts/test_follow_through.py` only. Import from
  `scripts/bar_patterns.py`, `scripts/bias_backtest.py` and `booksmart.indicators.candles.model`;
  never edit them, and copy nothing out of them.
- Red commits: Step 1 commits the skeleton and the test file; Step 3 commits the test file alone.
  Their new tests must fail as the step says (every failure an `AssertionError`). Show the failing
  output in your report.
- After every step run the plan's gates: the file-scoped pytest with the step's expected count,
  Step 0's baseline command (`124 passed`), and `python -m ruff check --no-cache` on the two files.
  Use `PYTHONPATH=src`. Paste each output in your report.
- Run the four mutations of Step 4 after the green commit; for each, paste the killing failure and
  confirm the revert with `git status --short scripts/follow_through.py` empty.
- No database access from the worktree (it has no `.env.prod`, and none is copied). `load()` is
  written but not run. If a step seems to need the database, stop and report.
- If an expected value in a test disagrees with the code after a green step: stop and report. Don't
  edit the test to match. The plan's hand values are the contract.
- Commit messages: conventional prefix (`test(follow-through):`, `feat(follow-through):`), summary
  after the prefix at most 50 characters, no em dash, no AI attribution or Co-Authored-By line.
- Don't merge, push, deploy, or run the full suite; the caller does that.

Report: write `tasks/follow-through-impl-report-2026-10-21.md` in the worktree and commit it last.
Per step: the sha, the gate outputs, and anything you decided that the plan didn't.

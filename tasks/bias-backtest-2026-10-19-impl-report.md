# Implementation report: bias backtest (2026-10-19)

**STATUS:** red committed, implementation next
**LAST UPDATED:** 2026-10-19

**DONE:**
- Shell check: `git rev-parse HEAD` first printed `a9d5b72c...` (the worktree was created 25
  commits behind the brief's base). Fast-forwarded with `git merge --ff-only e6f5100e`; HEAD is now
  `e6f5100ea1ffe162f5e0bcff140bf3b12480b735`, which is the base the brief names.
- Red commit: tests plus a stub `scripts/bias_backtest.py` whose functions raise
  `NotImplementedError` (sha in the final report once committed).

**NEXT:** implement `scripts/bias_backtest.py` (green commit), then mutation pinning.

**DECIDED:**
- Re-arm blocks are not counted as skipped signals (the pattern isn't a signal until re-armed).
- The re-arm requirement is tied to the permission episode (a run of constant permission, a new
  episode at every change) in which the exiting trade was filled; a flip exit therefore doesn't
  leave the new side re-arm-blocked.
- Exit-reason counts are per contract (two per trade).
- Profit factor and drawdown are in R everywhere.

**OPEN:** none yet.

## Red run

```
tests/scripts/test_bias_backtest.py ... 40 failed in 0.80s
(every failure is NotImplementedError from the stub)
```

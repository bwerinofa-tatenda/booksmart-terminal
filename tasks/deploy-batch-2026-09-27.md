# Deploy batch 2026-09-27: priority rows 1, 2 and 7

```
STATUS: in review. Rows 1, 2 and 7 are merged into the batch; the review is dispatched while the session runs the batch gates
LAST UPDATED: 2026-09-27T00:03:26Z, at the review dispatch
DONE: branch `batch-0927` in worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-batch`, cut from main at `0000d48b`. `ded7854c` merges `feed-lag` at `2d7b580a` (row 2: D592 and D594, 6 files). `52b81eb1` merges `panel-unblind` at `78142d29` (row 7, 9 files). `ede1fbe4` merges `ledger-filing` at `34057ebe` (row 1's P1 and P2, 9 files). The three file sets are disjoint; the batch diff against `0000d48b` is 24 files, 568 insertions and 83 deletions
NEXT: one `opus-code-reviewer` run, dispatched 2026-09-27T00:03:26Z. Report: `docs/deploy-batch-2026-09-27-review.md` in the main tree (`.gitignore`'s `!docs/*-review.md` already un-ignores it); it reads the batch worktree at `ede1fbe4`, so its citations resolve with `git show ede1fbe4:<path>`. Scope: the range `0000d48b..ede1fbe4` (24 files) against the four plans, plus direct callers and callees; read-only, no mutation, no whole suite, no build. Check: `Test-Path docs\deploy-batch-2026-09-27-review.md` and the report's own STATUS line. Meanwhile the session runs the batch gates in the batch worktree: `npm ci --prefer-offline --no-audit --no-fund` in its own `frontend/` (started 00:02Z, log `scratchpad\batch-npmci.log`; never a junction, because `tsBuildInfoFile` lives under `node_modules/.tmp/` and a junction would share it with main), then `npx tsc -b` there, `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`. Then one fix brief from the review's findings; then merge `batch-0927` into main and deploy with `scripts/deploy.ps1`
DECIDED: one integration branch, so the review reads one range and main takes product code only after the review (reviews at critical points, 2026-09-23). After the deploy: D594 step 5 (`RECORDER_BBO_SIZE_SAMPLE_MS: "1000"` in the compose `environment:` of the three products, then the recreate its plan gives) and D592 step 5 (the census in each product, then one recreate and the bridge log check for `unsubscribe_options_symbols`). Row 1's P3 joins only if Step 1.5's replay prints `P3 GATE: IN`
OPEN: (1) The deploy needs the stack, and the stack has been down since 2026-09-26T19:40:08Z (`docker ps` empty at 23:29:26Z); starting it is the operator's call. (2) Row 1's P3 needs the database for its replay, so it waits on (1) too
```

## What each row brings

| Row | Plan | Branch at merge | Takes effect on |
|---|---|---|---|
| 1 | `tasks/ledger-filing-2026-09-26.md` (D602) | `ledger-filing` at `34057ebe` | A rebuild |
| 2 | `tasks/plan-shutdown-feed-order-2026-09-22.md` (D592), `tasks/plan-bbo-sampling-2026-09-22.md` (D594) | `feed-lag` at `2d7b580a` | D592: a rebuild. D594: a rebuild, then the compose value and a recreate |
| 7 | `tasks/panel-unblind-2026-09-22.md` | `panel-unblind` at `78142d29` | A rebuild |

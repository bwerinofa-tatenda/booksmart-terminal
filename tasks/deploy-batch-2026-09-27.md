# Deploy batch 2026-09-27: priority rows 1, 2 and 7

```
STATUS: assembling. Rows 1, 2 and 7 are merged into the batch; the batch gates come next, then the review
LAST UPDATED: 2026-09-26T23:57:05Z, at row 1's merge
DONE: branch `batch-0927` in worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-batch`, cut from main at `0000d48b`. `ded7854c` merges `feed-lag` at `2d7b580a` (row 2: D592 and D594, 6 files). `52b81eb1` merges `panel-unblind` at `78142d29` (row 7, 9 files). `ede1fbe4` merges `ledger-filing` at `34057ebe` (row 1's P1 and P2, 9 files). The three file sets are disjoint; the batch diff against `0000d48b` is 24 files, 568 insertions and 83 deletions
NEXT: on `batch-0927` at `ede1fbe4`: free memory first, then row 7's step 7 (`npm ci --prefer-offline --no-audit --no-fund` in the batch worktree's own `frontend/`, then `npx tsc -b` there; never a junction, because `tsBuildInfoFile` lives under `node_modules/.tmp/` and a junction would share it with main), `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`; then one `opus-code-reviewer` run over the three rows, its report written to `docs/deploy-batch-2026-09-27-review.md` (`.gitignore`'s `!docs/*-review.md` already un-ignores it); then one fix brief; then merge `batch-0927` into main and deploy with `scripts/deploy.ps1`
DECIDED: one integration branch, so the review reads one range and main takes product code only after the review (reviews at critical points, 2026-09-23). After the deploy: D594 step 5 (`RECORDER_BBO_SIZE_SAMPLE_MS: "1000"` in the compose `environment:` of the three products, then the recreate its plan gives) and D592 step 5 (the census in each product, then one recreate and the bridge log check for `unsubscribe_options_symbols`). Row 1's P3 joins only if Step 1.5's replay prints `P3 GATE: IN`
OPEN: (1) The deploy needs the stack, and the stack has been down since 2026-09-26T19:40:08Z (`docker ps` empty at 23:29:26Z); starting it is the operator's call. (2) Row 1's P3 needs the database for its replay, so it waits on (1) too
```

## What each row brings

| Row | Plan | Branch at merge | Takes effect on |
|---|---|---|---|
| 1 | `tasks/ledger-filing-2026-09-26.md` (D602) | `ledger-filing` at `34057ebe` | A rebuild |
| 2 | `tasks/plan-shutdown-feed-order-2026-09-22.md` (D592), `tasks/plan-bbo-sampling-2026-09-22.md` (D594) | `feed-lag` at `2d7b580a` | D592: a rebuild. D594: a rebuild, then the compose value and a recreate |
| 7 | `tasks/panel-unblind-2026-09-22.md` | `panel-unblind` at `78142d29` | A rebuild |

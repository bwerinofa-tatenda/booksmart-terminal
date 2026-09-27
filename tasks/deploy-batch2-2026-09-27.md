# Deploy batch 2, 2026-09-27: priority rows 1 (P3), 3, 4, 5 and 6

```
STATUS: merged on the integration branch; the gates are running. The review follows the gates, and the deploy waits for the operator's go in words
LAST UPDATED: 2026-09-27T10:22:20Z, at the gates' launch
DONE: branch `batch-0927b` in worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-batch2`, cut from main at `ee22c0a5`. `512172c8` merges `feed-age` at `ec64d21c` (row 3, 4 files). `1ab199e5` merges `options-fixes` at `3a42646f` (rows 4 and 5, 70 files, migration 0048). `1f1fa83c` merges `geometry-floor` at `39d3f2b9` (row 6, 10 files). `7afe1380` merges `ledger-filing` at `d9aed39a` (row 1's P3, 8 files). The four file sets share no file (`git diff --name-only main...<branch>` for each, grouped), every merge was clean, and the batch diff against `ee22c0a5` is 92 files, 2,401 insertions and 458 deletions. The alembic chain has one head, 0048 on 0047
NEXT: RUNNING since 2026-09-27T10:22:20Z, the gates at `7afe1380`: `<scratchpad>\b2\b2_gates.cmd` into `<scratchpad>\b2\gates.log` (full suite with `PYTHONPATH=src`, ruff, then in `frontend/` `npm ci`, `npx tsc -b`, `npx vitest run` and `npm run check:no-legacy-client`). What it left: the `EXIT_*` lines in that log. Then the review by `opus-code-reviewer`, scoped to the batch range `ee22c0a5..7afe1380` against the five plans below, its report written to `docs/deploy-batch2-2026-09-27-review.md` before the next action
DECIDED: one integration branch, as batch 1, so the review reads one range and main takes product code only after it. The review scope is the batch's own files and their direct callers and callees (reviews at critical points, 2026-09-23). Each row was verified on its own branch, so the gates here check the merge, not the rows
OPEN: (1) The deploy needs the operator's go in words (ruling 2026-09-22). It carries migration 0048 and a frontend build, so it goes through `scripts/deploy.ps1`, whose build, migrate and recreate order is its own
```

## What each row brings

| Row | Plan | Branch at merge | Takes effect on |
|---|---|---|---|
| 1 (P3) | `tasks/ledger-filing-2026-09-26.md` (D608) | `ledger-filing` at `d9aed39a` | A rebuild |
| 3 | `tasks/feed-age-gate-2026-09-26.md` | `feed-age` at `ec64d21c` | A rebuild |
| 4 | `tasks/options-fixes-a-2026-09-18.md` | `options-fixes` at `3a42646f` | A deploy (image and frontend) |
| 5 | `tasks/options-fixes-b-2026-09-19.md` | `options-fixes` at `3a42646f` | A deploy with migration 0048 |
| 6 | `tasks/plan-geometry-2026-09-22.md` (D603) | `geometry-floor` at `39d3f2b9` | A rebuild |

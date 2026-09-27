# Deploy batch 3, 2026-09-27: priority rows 8, 9, 10 and 11

```
STATUS: integrated on branch `batch-0927c`; gates and review running
LAST UPDATED: 2026-09-27T17:19Z, at the integration and the review's dispatch
DONE: branch `batch-0927c` in worktree `C:\Users\Tatenda Bwerinofa\Projects\bs-batch3`, cut from batch 2's `batch-0927b` at `bb08f13e`, so batch 3 ships with batch 2 or after it and never ahead of it. `727adb9f` merges `divergence-gate` at `d3c3eae5` (row 8), `fab29e8c` merges `placement-path` at `a132126d` (row 9), `4f70039b` merges `range-presets` at `974e9868` (row 10), `db67d85d` merges `resting-cob` at `a1a309e7` (row 11). Every merge was clean. The rows' own ranges touch 7, 4, 14 and 3 files and share none with each other; four files are shared with batch 2 (`src/booksmart/ai/orchestrator.py` with row 9; `frontend/src/services/mock/fixtures/events.ts`, `frontend/src/types/guards.ts` and `guards.test.ts` with row 10), and git merged each without a conflict. No file under `alembic/` changed after `bb08f13e`. `frontend/node_modules` in the worktree is a junction to `booksmart-presets\frontend\node_modules` (the package files are identical); remove it with `cmd /c rmdir`, never `Remove-Item`
NEXT: RUNNING: (1) the full suite and ruff at `db67d85d`, output `<scratchpad>\b3-verify.log`, ending with `pytest rc=` and `ruff rc=` lines; then `npx tsc -b --force`, `npx vitest run` and `npm run check:no-legacy-client` in `frontend/`. (2) `opus-code-reviewer` over the four ranges below and the merge, reading `batch-0927c` at `db67d85d` in `bs-batch3`, report `docs/deploy-batch3-2026-09-27-review.md` (check with `ls docs/deploy-batch3-2026-09-27-review.md`), scope each row's files plus their direct callers and callees and the four shared files as merged. Then the findings go into one fix brief, and the deploy question goes to the operator with batch 2's
DECIDED: one integration branch, as batches 1 and 2, cut from batch 2's head so one image can carry both. One review covers the four rows and the merge, at this critical point (a merge of product code toward main and the step before a deploy, ruling 2026-09-23). Each row was verified on its own branch, so the gates here check the merge
OPEN: (1) The deploy needs the operator's go in words, and it carries a frontend build, so it goes through `scripts/deploy.ps1`. (2) Row 8's emission floor count (1 of 36) and the R3b note's wording go to the operator with it
```

## What each row brings

| Row | Plan | Range reviewed | Record | Takes effect on |
|---|---|---|---|---|
| 8 | `tasks/divergence-gate-2026-09-22.md` | `592bb0c4..d3c3eae5` | D610 | A rebuild |
| 9 | `tasks/placement-path-parse-plan.md` | `ad6fca2a..a132126d` | D611 | A rebuild |
| 10 | `tasks/range-presets-market-time-2026-09-21.md` | `65cf4bda..974e9868` | D613 | A deploy (image for HELLO, frontend) |
| 11 | `tasks/resting-column-window-and-cap-plan.md` | `4aadebb3..a1a309e7` | D612 | A rebuild |

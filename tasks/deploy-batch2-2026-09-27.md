# Deploy batch 2, 2026-09-27: priority rows 1 (P3), 3, 4, 5 and 6

```
STATUS: merged on the integration branch and every gate passed; the review returned SHIP AFTER FIXES (no blocker), report committed at `26bb45a2`. A leg is fixing findings 1, 2 and 4. The deploy waits for those fixes and for the operator's go in words
LAST UPDATED: 2026-09-27T16:10Z, at the fix leg's dispatch
DONE: branch `batch-0927b` in worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-batch2`, cut from main at `ee22c0a5`. `512172c8` merges `feed-age` at `ec64d21c` (row 3, 4 files). `1ab199e5` merges `options-fixes` at `3a42646f` (rows 4 and 5, 70 files, migration 0048). `1f1fa83c` merges `geometry-floor` at `39d3f2b9` (row 6, 10 files). `7afe1380` merges `ledger-filing` at `d9aed39a` (row 1's P3, 8 files). The four file sets share no file (`git diff --name-only main...<branch>` for each, grouped), every merge was clean, and the batch diff against `ee22c0a5` is 92 files, 2,401 insertions and 458 deletions. The alembic chain has one head, 0048 on 0047. The gates at `7afe1380`, 10:22:48Z to 10:31:26Z: full suite with `PYTHONPATH=src` 8,653 passed, 1 skipped, 26 deselected, 0 failed (`EXIT_PYTEST=0`); ruff `All checks passed!`; in `frontend/` `npm ci`, `npx tsc -b`, `npx vitest run` (200 files passed) and `npm run check:no-legacy-client` all exit 0
NEXT: RUNNING since 2026-09-27T16:10Z, one Space Bunny leg (`opencode/space-bunny-free --variant max`) in worktree `booksmart-batch2` at `7afe1380`, on `batch2-fixes-brief.md` in the worktree root (untracked, with its commit messages `b2-msg-1.txt` to `b2-msg-4.txt`). Scope: the review's findings 1, 2 and 4 (`docs/deploy-batch2-2026-09-27-review.md`), four commits: an xUnit theory pinning `IsSnapshot` at wire index 26 (test only), a red caplog test and the recorder's skip log, and two arms on the short-dated premium bump (test only). Output `<scratchpad>\b2-fix-leg.log`, exit code `<scratchpad>\b2-fix-leg.rc`, report `batch2-fixes-report.md` in the worktree. What it left: `git -C <worktree> log --oneline 7afe1380..HEAD`, four commits when done. Then this session: the red check on commit 2, the mutants (delete `MessageRouter.cs:230` in the `mcr.microsoft.com/dotnet/sdk:8.0` container after a host-memory check, `capture.py`'s new log line removed, `detector.py:557` to `pass`), the full suite and ruff, the D603 record correction (finding 3, mine to word per the review); finding 5 stays DE-79. Then the deploy to the operator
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

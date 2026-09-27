# Deploy batch 2, 2026-09-27: priority rows 1 (P3), 3, 4, 5 and 6

```
STATUS: review findings 1, 2 and 4 fixed and pinned on the branch, finding 3 corrected at `ad6fca2a`, every gate green at `bb08f13e`. Ready to deploy; waits only for the operator's go in words
LAST UPDATED: 2026-09-27T16:09Z, after the fix gates
DONE: branch `batch-0927b` in worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-batch2`, cut from main at `ee22c0a5`. `512172c8` merges `feed-age` at `ec64d21c` (row 3, 4 files). `1ab199e5` merges `options-fixes` at `3a42646f` (rows 4 and 5, 70 files, migration 0048). `1f1fa83c` merges `geometry-floor` at `39d3f2b9` (row 6, 10 files). `7afe1380` merges `ledger-filing` at `d9aed39a` (row 1's P3, 8 files). The four file sets share no file (`git diff --name-only main...<branch>` for each, grouped), every merge was clean, and the batch diff against `ee22c0a5` is 92 files, 2,401 insertions and 458 deletions. The alembic chain has one head, 0048 on 0047. The gates at `7afe1380`, 10:22:48Z to 10:31:26Z: full suite with `PYTHONPATH=src` 8,653 passed, 1 skipped, 26 deselected, 0 failed (`EXIT_PYTEST=0`); ruff `All checks passed!`; in `frontend/` `npm ci`, `npx tsc -b`, `npx vitest run` (200 files passed) and `npm run check:no-legacy-client` all exit 0. Review fixes (Space Bunny leg, findings 1, 2 and 4 of `docs/deploy-batch2-2026-09-27-review.md`): `48233dd0` xUnit theory pins `IsSnapshot` at wire key 26; `78825fb4` red recorder test, `e2ffd2dc` the recorder logs a skipped snapshot row at n in (1, 100) and every 1000th; `bb08f13e` two arms pin the short-dated premium bump at exactly 5x and just under. Bridge suite 278 passed; deleting `MessageRouter.cs:230` fails `Route_Trade_CarriesTheSnapshotFlagAtKey26(isSnapshot: True)`. Four Python mutants each killed by a named test (log line removed, log on every row, `detector.py:557` to `pass`, `>= 5` to `> 5`), tree clean after restore (`<scratchpad>\b2-mutants.log`). Full suite at `bb08f13e`, 16:04:29Z to 16:08:53Z: 8,656 passed, 1 skipped, 26 deselected, `EXIT_PYTEST=0`; ruff `All checks passed!`. Finding 3's D603 correction is `ad6fca2a` on main; finding 5 stays DE-79
NEXT: the operator's go in words, then from main after merging `batch-0927b`: `scripts/deploy.ps1` (migration 0048 and a frontend build), with the cheap staged-`.env.prod` discriminator and a host-memory read first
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

STATUS: done
LAST UPDATED: 2026-10-05T02:21:15Z
DONE: fix 1 e68bf68d12ab8ebbc58c603ab12622d0e528b0db (1 file); fix 2 a06026e0ccf61193b548aba8294e85abee7bacf2 (1 file); fix 3 e5975cd9aac742c8a390224914243cce926f7c29 (3 files)
NEXT: the dispatching session runs tsc -b, the whole suite, eslint and knip on e5975cd9
OPEN: none. Not run, by the brief: tsc -b, whole vitest, eslint, knip. Only HistoryParams consumer is getMockHistory (history.ts:768), so dropping its index signature has no other caller.

## First command
git rev-parse HEAD printed 82e4dbb71945fce24eec7959120c6e536849462c

## Fix 1 (e68bf68d, test(store): pin a current blob with stale gear keys)
Run with the seed(...) statement commented out, failing as the brief required:

    FAIL  src/store/overlaySettings.test.ts > overlaySettings persistence reachability (D461) > installs a current-version blob that still carries the signal and bias keys
    AssertionError: expected true to be false // Object.is equality
     src/store/overlaySettings.test.ts:358:36
       358|     expect(gc.pinsGear.absorption).toBe(false);
    Tests  1 failed | 42 passed (43)

After restoring the four lines: Tests 43 passed (43).

## Fix 2 (a06026e0, test(chart): drop the canvas spy's unread clip model)
- Pre-check `git grep -E "\.(fillClips|strokeClips|rectArgs|depth)\b"` printed nothing (exit 1). Before the edit: 99 passed.
- Edits 2a to 2j applied, all quoted text found.
- Post-check `git grep -E "fillClips|strokeClips|rectArgs|clipStack|clipRect|depth|\bRect\b"` printed nothing (exit 1).
- `npx vitest run src/features/chart/overlays/draw.test.ts`: 99 passed (99).
- Commit: 1 file changed, 3 insertions, 35 deletions.

## Fix 3 (e5975cd9, refactor(mock): drop the unread history filter bag)
- Pre-check `git grep -E "params\.[a-zA-Z_]+" -- src/services/mock/history.ts` printed three lines: params.before (772), params.since (773), params.limit (774).
- Edits 3a, 3b, 3c applied.
- `git grep -n domainFilters -- src` printed nothing (exit 1).
- `npx vitest run MockDataSource.test.ts contract.test.ts`: contract 70 passed, MockDataSource 14 passed (84 total).
- Commit: 3 files changed, 1 insertion, 10 deletions.

## Commits
- e68bf68d12ab8ebbc58c603ab12622d0e528b0db test(store): pin a current blob with stale gear keys
- a06026e0ccf61193b548aba8294e85abee7bacf2 test(chart): drop the canvas spy's unread clip model
- e5975cd9aac742c8a390224914243cce926f7c29 refactor(mock): drop the unread history filter bag

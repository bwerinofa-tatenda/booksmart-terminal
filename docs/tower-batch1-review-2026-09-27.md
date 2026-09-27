# Tower landing batch 1 review (U01 to U06)

- STATUS: complete
- LAST UPDATED: 2026-09-27T06:22:22Z
- TOOLS: PowerShell live (`git rev-parse HEAD` printed `790c68bed25305b54c21602044d562db1eefd014`, re-run at 06:22:22Z with the same result). The Bash tool failed on its first call with `ENAMETOOLONG: name too long, uv_spawn` and was not used again. Every claim below says whether it was executed or reasoned (analytic).
- RANGE: `c57a6ab6..790c68be` (23 commits) in `C:\Users\Tatenda Bwerinofa\Projects\booksmart-tower`, branch `tower/integration`. Citations are `path:line` at `790c68be` unless another sha is named. Date of review: 2026-09-27.
- DONE: U01 prefactors; U02/U03 config and move audit; U04/U05 Tower app; U06 hosting; eslint boundary plants; five applied mutants on the dist-swap tests; record-keeping check
- NEXT: none. The orchestrator adds the full pytest result below (see "Owed by the orchestrator").

**VERDICT: MERGE.** No blocker and no major. The one owed item (F1) is a record row in the main tree, not a code change, and it's overdue now rather than at merge. The merge depends on one result this review couldn't produce: `tests/integration/test_edge_routes.py` must show **6 passed, not skipped** in the full pytest run.

## Findings

| # | Severity | Axis | Where | What goes wrong | Fix |
|---|---|---|---|---|---|
| F1 | minor | 6, missing | `tasks/tower-plan.md:1583-1586`; copy commit `95e01d2c` | The plan says TD4's stopgap row is written "when U04's copy commit lands on `tower/integration`". It has landed and there's no row. Grep of `docs/work-inventory.md` for `95e01d2c`, `apps/tower/src/case`, `copied Intel` and `TD4` returns nothing (executed 06:22Z). The cost: the Intel code now exists twice (`frontend/src/features/intel/` and `frontend/apps/tower/src/case/`, 48 files), and no removal trigger or owner is recorded anywhere a later session greps. If P3 slips, nobody is holding the duplicate. | Allocate the next `Dnnn` in the main tree's `docs/work-inventory.md` and append the row: Intel code in two places from P1 to P3, owner `tasks/tower-plan.md`, removal trigger "operator confirms Tower live at P2's exit", copy sha `95e01d2c` (cherry-picked with `-x`, so cite the `tower/integration` sha). Commit it path-scoped. |
| F2 | minor, taste | 2, test gap | `scripts/deploy.ps1:313-361` (`Build-Spa`) | No committed test calls `Build-Spa`. Its post-build loop that requires each app's `dist.next/index.html` is the guard that stops a half-built pair from reaching `Swap-SpaDist`, and only the orchestrator's manual gate 6 exercises it. Analytic: a mutant that drops `build:tower` from `$Spas` is caught by the swap tests (M3 below), but a mutant that skips the `index.html` check inside `Build-Spa` survives every committed test. The runtime backstop is `Swap-SpaDist`'s own pre-check at `:369-374`, which catches a missing `dist.next` but not an empty one. | Optional: one medium test in `tests/scripts/test_deploy_spa.py` that stubs `npm` on `PATH` to create one `dist.next` without `index.html` and asserts `Build-Spa` exits 1. I'd take it only if `Build-Spa` changes again. |
| F3 | minor, taste | 7 | `deploy/Caddyfile:87` | `redir /tower /tower/ 308` drops any query string on a bare `/tower?x=1` (analytic, from Caddy's `redir` semantics: the target is literal). Tower reads one query parameter, `?live=0` at `frontend/apps/tower/src/app/providers.tsx:52` (Grep executed), and only inside the `VITE_USE_MOCK === 'true'` branch, which the production build doesn't take. So at the edge nothing breaks. | None needed. If Tower ever reads a query in production, make the redirect keep it and pin that in `test_bare_tower_redirects_to_its_slash`. |

## Owed by the orchestrator

- **The full pytest result**, and specifically `tests/integration/test_edge_routes.py`. It is the only executable proof that the Caddyfile block at `deploy/Caddyfile:85-93` does what TD5 says, and it **skips** without a running Docker engine or without the pinned caddy image (`:79-83`). A skip reads as green in the summary line. Confirm `6 passed` for that file by name (`-rs` lists skips). I didn't run it because it starts a container and the brief forbade touching containers.
- **The TD10 passes are outside this range.** `tasks/tower-plan.md:1586-1588` puts the `improve-ui` and `fixing-accessibility` passes after U05 and before the batch review, with their fixes joining the batch as one brief. At 06:22Z that pass was still running as a background agent, so none of its fixes are in `c57a6ab6..790c68be`. The fix brief lands on `tower/integration` after this review and hasn't been seen by anybody. It touches the copied Intel files, which is low risk, but it goes to main unreviewed unless a need check says otherwise.

## Applied mutants on the dist swap (executed)

The dist swap is data integrity for the edge, so the mutants were applied. Nothing in either tree was edited. For each mutant, `scripts/deploy.ps1`, `tests/scripts/test_deploy_spa.py` and `tests/scripts/deploy_function.ps1` were copied into a scratch tree shaped like the repo, the copy of `deploy.ps1` was mutated, and pytest ran the copied test file (which resolves `deploy.ps1` relative to itself, `test_deploy_spa.py:24`). `git status --short -- scripts tests` in the worktree was empty afterwards. Script: `scratchpad\tower-mutants-7f3a\run.ps1` in the session scratchpad.

| Mutant | Edit to `deploy.ps1` | Result | Killed by |
|---|---|---|---|
| M0 control | none | 6 passed | (harness runs clean) |
| M1 | delete the pre-check loop `:369-374` | 2 failed, 4 passed | `test_a_missing_build_stops_the_swap_before_any_app_moves[terminal]` and `[tower]`. The `[tower]` failure shows the terminal swapped before Tower failed: `('terminal new', None, 'terminal live')`. |
| M2 | `continue` to `return` at `:408` | 1 failed | `test_restore_still_restores_the_other_app_when_one_has_no_last_build[terminal]` |
| M3 | delete the Tower row from `$Spas` at `:27` | 6 failed | every case |
| M4 | never remove the live `dist` before restoring (`:410`) | 3 failed | both restore tests |
| M5 | delete the live `dist` instead of moving it to `dist.rollback` (`:386`) | 1 failed | `test_the_swap_puts_every_new_build_live_and_keeps_the_last` |

The tests assert the on-disk layout per app `(dist, dist.next, dist.rollback)` and name the app, the function and the script output in the failure message (`test_deploy_spa.py:55-61`). That is the seam an operator sees, not the script's internals, so a restructure of `Swap-SpaDist` that keeps the layout doesn't move them.

## U01 (inversions A, B, C): clean

- `5cddee32`: `Compare-Object` of `c57a6ab6:frontend/src/services/ws/topics.ts` against `5cddee32:frontend/src/app/sectionTopics.ts` (executed) differs only in the three import lines and the `dedupeTopics` function that stays behind. A pure move.
- `22eaf561`, `e6f99825`: type-only changes (`section: string | undefined`; `UiScalePct` defined in `store/ui.ts` and re-exported from `types/settings.ts`). No runtime effect.

## U02/U03 (config, kit move L0 to L5): moves plus import paths, as claimed

- `git show -M --name-status` per layer commit (executed): L0 `R=29 M=179 A=1` (the `A` is `tsconfig.kit.json`), L1 `R=36 M=156`, L2 `R=16 M=108`, L3 `R=9 M=66`, L4 `R=11 M=70`, L5 `R=9 M=10`, `a11521b4` `M=1` (DESIGN.md).
- Every added or removed line in `git diff -M -U0 426115f9 062bd646` that is not an `import ... from '<path>'` line (executed; 79 lines, all read): relative-path fixes in two test fixtures, `vi.mock('../../x')` rewritten to `vi.mock('@booksmart/kit/x')` (ARRANGE edits following a moved module), the CSS sweep in `frontend/src/theme/uiScale.cssContract.test.ts` extended to `packages/kit/src/` (keeps the coverage the moved stylesheets had), `tsconfig.kit.json`, and the `setupFiles` path. No assert was edited, so the move carries no change-detector evidence.
- The vitest projects drop no test file: 200 test files at `c57a6ab6`, none outside `frontend/src/`; 224 at `790c68be`, none outside the three project roots (executed). 224 matches the caller's vitest file count.
- The ESLint boundaries fire in every forbidden direction (executed through `eslint --stdin --stdin-filename`, no file written): kit to terminal, kit to Tower, terminal to Tower, terminal to kit by path, Tower to terminal, and Tower to kit by path each exit 1 with the rule's own message. The control, Tower importing `@booksmart/kit/shell/AuthGate`, exits 0. Known blind spot (analytic): `no-restricted-imports` doesn't see a dynamic `import()` or a `vi.mock` path string. Nothing in the range uses either across a boundary (Grep, executed).
- Nothing under `frontend/src` or `frontend/packages` changes after `a11521b4` except the sweep test (`git diff --stat a11521b4 790c68be -- frontend/src frontend/packages`, executed), so P1's "terminal unchanged" holds. U06 changes nothing under `frontend/`.

## U04/U05 (Tower app): no defect found

- The 48 files in `frontend/apps/tower/src/case/` differ from `frontend/src/features/intel/` in five files only (executed): the labels, the tab routes, the unknown-product redirect to `/gc/case`, and the 20 font sizes moved to `var(--fs6)`. No terminal route is left in the copy (Grep for `to=`, `href=`, `Navigate`, `/chart`, `/intel`, executed: only `/gc/case` and the two tab links). The shell's TERMINAL link `href={`/${active}/chart`}` is deliberate and leaves the `/tower` basename.
- `TOWER_TOPICS` (`frontend/apps/tower/src/app/TowerProductProvider.tsx:13`) covers every live topic that the copied pages and the kit hooks they use subscribe to (Grep of `.subscribe(`, executed).
- `frontend/apps/tower/src/app/TowerApp.test.tsx:73` ("the active product's connection state, not GC's") is sensitive to the mutant `byProduct[active]` to `byProduct['gc']` (**analytic, not applied**): `MockDataSource` marks a product connected only on `subscribe` or `replaceTopics`, and on `/es/case` Tower subscribes ES only, so GC stays idle and the mutant renders `IDLE`.
- The shell and page tests assert through roles, `href` and `aria-current`, never private state or a whole rendered string.

## U06 (hosting): no defect found

- The Caddy block (`deploy/Caddyfile:85-93`) sits after the three `/ws/*` handles and before the catch-all, so `/ws/*` still wins. The security headers and the CSP are site-level (`:59-65`) and apply to `/tower/*` too. `strip_prefix` plus `root * /srv/tower-ui` inside the handle means a Tower deep link falls back to Tower's `index.html`, not the terminal's. Proof of that runtime behaviour is `test_edge_routes.py`, which is owed above.
- The compose mount (`deploy/docker-compose.caddy.yml:56`) is read-only and sits beside the terminal's. Tower's `dist` is gitignored (`frontend/.gitignore:11`, `git check-ignore` executed), and `.gitignore` adds `dist.next/` and `dist.rollback/`.
- The advisory smoke `Test-TowerEdge` (`scripts/deploy.ps1:428-447`) is called after the caddy check at `:747`, and its failures warn without failing the deploy. It matches Tower's title in the body rather than a status code. I first read the missing status check as a gap and then refuted it: only Tower's `index.html` carries that title, so a 404 or the terminal's page can't pass.

## Refuted suspicions

- **The Tower Vite config is missing `__APP_VERSION__`.** Nothing in the kit or Tower reads it (`git grep`, executed), and `apps/tower/src/vite-env.d.ts` doesn't declare it, so a future use fails `tsc` rather than throwing at runtime.
- **Tower's Vite root is `apps/tower`, so it misses `frontend/.env*`.** No `frontend/.env*` file exists (listing by name, executed). `VITE_USE_MOCK` reaches both builds through the process environment.
- **`frontend/public` served twice.** It holds only `favicon.svg`, and Tower's `publicDir` points at it on purpose.
- **Before the first deploy, the new compose mount breaks caddy.** A caddy recreate in that window mounts an empty or absent Tower `dist`, so `/tower/` answers 404 and the terminal is untouched (analytic, from Docker's bind-mount behaviour: a missing source directory is created empty).
- **The first Tower deploy's auto-rollback strands Tower.** Tower has no `dist.rollback` yet, so `Restore-SpaDist` warns and continues, and restores the terminal (M2 shows the `continue` is pinned). Tower stays on its new build, which is harmless because nothing depended on it before.
- **A mid-swap failure on the second app leaves a mixed pair live.** `Swap-SpaDist` exits 1 before `up -d`, the same class as the pre-existing single-app path, and `-Rollback` restores both (M4 and the restore tests pin that).
- **`$Spas.Name -join` on PowerShell 5.1.** Member enumeration over an array of hashtables works on 5.1 (executed: printed `terminal and tower`).
- **The lockfile or the image changed.** `git diff --stat c57a6ab6 790c68be -- frontend/package-lock.json Dockerfile` is empty (executed, exit 0), and the `Dockerfile` copies nothing from `frontend/`, so no image rebuild is implied by this batch.

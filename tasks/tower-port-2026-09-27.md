# Tower port: U01 to U16 from the scratch repo, then U17

## STATUS

- **STATUS:** STARTED 2026-09-27 on the operator's go in words (`tasks/operator-rulings.md`,
  "Tower keeps the planner's scratch builds and implements through U17"). Tower pauses after U17.
- **LAST UPDATED:** 2026-09-27T09:03Z (pasted), session 338c365c: U17 returned green (red
  `fdb986f6`, green `2c995d57`) and was sent back to the same agent for two defects in my brief (its
  OPEN 1 and 2, below). Before that, 06:36Z: U17 dispatched to `opus-implementer-high`, which the
  restart loaded; the batch 1 review and the P1 UI passes committed (`f35bb84e`), the review's F1 row
  is D606 (`494dcb8a`), U17's brief and the agent definition committed (`b7c7577d`), and the
  operator went with my three P1 recommendations. (The 06:40Z to 07:05Z stamps of earlier updates
  were typed and ran ahead of the clock.)
- **DONE:**
  - Batch 1 (U01 to U06) on `tower/integration` in the worktree
    `C:\Users\Tatenda Bwerinofa\Projects\booksmart-tower`, cut at `c57a6ab6`: 23 commits
    `5cddee32..790c68be`, no conflict. Its `frontend/` differs from scratch `14dac96` in main's one
    `history.ts` line only. Checks at `790c68be`: tsc 0; vitest `224 passed` files, `2927 passed`
    tests; eslint 12 errors (P0's 8 plus the 4 copied Intel ones U05 expects); knip equal to P0;
    headless Tower `passed=43 failed=0 console-errors=0`; pytest `8593 passed, 1 skipped, 26
    deselected` (446 s, scratchpad `port-b1-pytest.txt`).
  - Batch 2 (U07 to U16) on branch `tower/batch2` in a second worktree
    `C:\Users\Tatenda Bwerinofa\Projects\booksmart-tower-b2`, cut at `790c68be`, so the batch 1
    agents read an unchanged tree: 24 commits `0476bc47..da0b1d88`. One conflict, in the mock's
    `history.ts` at U09's `321cb00`: main's panel-unblind added `STALE_CLOCK` to
    `FLOW_AGREEMENTS` where U09 inserts `MECH_ACTIVATIONS`; kept both. The diff from scratch
    `3af8896` to `da0b1d88` equals main's own `a04532e9..c57a6ab6` file for file (numstat), plus
    that line at the kit path.
  - Batch 2's checks at `da0b1d88`: vitest `202 passed` files, `2717 passed` tests (the terminal
    and kit projects; tower's ran in batch 1's run); eslint the 8-error set, equal file for file to
    scratch U16's; knip equal to scratch U16's bar PowerShell's stderr wrapper; headless Tower
    `passed=85 failed=0 console-errors=0`; ruff clean; pytest `1 failed, 8648 passed, 1 skipped,
    26 deselected` (481 s). 8649 run = batch 1's 8593 plus the 56 the units add (PD123's table).
    The one failure is `test_one_timeout_defers_and_other_six_succeed`, D348's known intermittent
    (a 50 ms wall-clock timeout, run while two agents and vitest loaded the host): it passed 3 of 3
    alone, and batch 2 changes nothing under `src/booksmart/ai` or `tests/ai`.
- **NEXT:** wait for U17's follow-up, then fast-forward `tower/integration` to `tower/u17`'s tip:
  - U17's first pass returned at about 09:00Z: red `fdb986f6` (44 tower and 1 kit test failing
    for the stated reasons), green `2c995d57` (tower 274 passed, kit services 190, headless Tower
    `passed=92 failed=0`, tsc 0, eslint and knip equal to base), 22 files, all under `frontend/`.
    Its report: `tasks/tower-plan/U17-report.md` in the worktree.
  - The follow-up, sent to the same agent at 09:03Z, reading `2c995d57`, scope: (1) the Components
    table polls every 30 s in both modes, since brief item 10 says it's always "now" and its
    "In LIVE" line was my error; (2) the Recorder row asks for `limit: 2` and judges a rise between
    the two newest readings, as `service.py`'s `delta_gt` rule does, instead of `no line`. Red
    `test(tower):` then green `fix(tower):`, the gates re-run, the report updated. Check:
    `git -C ../booksmart-tower-u17 log --oneline 2c995d57..`.
  - U17, `opus-implementer-high`, dispatched at about 06:35Z in the background, in a third worktree
    `C:\Users\Tatenda Bwerinofa\Projects\booksmart-tower-u17`, branch `tower/u17` cut at
    `da0b1d88` with `npm ci` run. Brief: `tasks/tower-plan/U17-monitor-page.md` (main tree).
    Scope: the MONITOR page, the mock's `instrument` branch and `SLOW_EVENTS` entry, the
    MONITORING_ALERT topic in Tower, and `headless-tower.mjs`; only `frontend/`. Report:
    `tasks/tower-plan/U17-report.md` in that worktree, untracked.
  - What shows whether it left anything: `ls ../booksmart-tower-u17/tasks/tower-plan/U17-report.md`
    and `git -C ../booksmart-tower-u17 log --oneline da0b1d88..`.
  - After U17: the full vitest, eslint, knip, headless Tower and pytest on its tip, then the batch
    2 review over `790c68be..<U17's green>` and the P6 UI passes, then ONE fix brief carrying the
    P1 and P6 passes' coding fixes (below), a need check on it, then the pause.
- **Batch 1 review and P1 passes, both at `790c68be`:**
  - The review (`docs/tower-batch1-review-2026-09-27.md`) returns MERGE. F1, TD4's stopgap row, is
    D606. F2 (no test runs `Build-Spa`) and F3 (`redir /tower` drops the query string, which only
    the mock reads) need nothing now. Its one open condition, `tests/integration/test_edge_routes.py`
    showing 6 passed and not skipped, holds: `6 passed in 3.93s` at `790c68be`, run 2026-09-27.
  - The P1 passes (`docs/tower-p1-ui-passes-2026-09-27.md`): accessibility rows 1 to 8 and 10 to 16
    are coding fixes and mine; they wait to join P6's in the one brief after U17, since TD10 batches
    both passes' fixes. The three operator items went with my recommendations (ruling "Tower's P1
    UI items go with my recommendations"), and they join the same brief: improve-ui finding 1,
    SPECS in RANGE mode shows the badge's idle style with `NEWEST` (row 2's name follows it); row 9,
    degraded cards lose `opacity: 0.55` and dim through `--bg1` and a dashed border; and the kit's
    `--ink-low` contrast stays as it is.
- **DECIDED (mine, D298):**
  - The unit commits are cherry-picked one by one, so each red and green commit keeps its own
    history; the scratch-only commits are left out (list below).
  - Nothing merges into `main` until the operator's word on the deploy. Main is what the priority
    session builds its deploys from today, so a merge would ship Tower in someone else's deploy.
  - TO13's batches stand: an `opus-code-reviewer` review at high over U01 to U06, and one over U07
    to U17, both on `tower/integration`.
  - U08's freeze check reads batch 1's tip on `tower/integration` in place of batch 1 on `main`
    (the plan's departure 16 assumed batch 1 had landed).
  - The deploy-time gates of each brief (the image import checks, U13's row check) run at the
    deploy, not in the port.
  - U12's migration is renumbered at Tower's landing, not now. Options fixes B (priority row 5,
    branch `options-fixes`) carries `0048_uoa_events_session_volume.py`, U12 carries
    `0048_monitoring_alerts.py`, and row 5 lands first; U12's brief already re-globs the chain
    before landing. Renumbering now would chain on a revision `main` doesn't have yet.
- **OPEN:** none.

## Source

- Scratch repo: `C:\Users\TATEND~1\AppData\Local\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\338c365c-1e28-4faf-81b6-8627f94d7006\scratchpad\towerdry`
  (`<towerdry>` above), branch `run3-u16` at `3af8896`.
- Its `frontend/` at the base `4d88e9b` is tree `8d833c5f`, equal to `main` at `a04532e9`; its
  `src/`, `tests/`, `alembic/`, `deploy/`, `config/` and `skills/` at `3a80ccd` equal `a04532e9`'s
  tree for tree (measured 2026-09-27 with `git rev-parse <commit>:<path>` in both repos). So every
  unit was built on `a04532e9`.
- Main changed 35 files under the product paths from `a04532e9` to `28a8ae34`. The units touch 514
  files, and 4 of them are in both sets: `frontend/src/services/mock/history.ts` (a rename in the
  units), `src/booksmart/episodes/ledger.py`, `src/booksmart/main.py` and
  `tests/episodes/test_episode_runner.py`. These are where conflicts can occur.

## Commits

Left out (scratch only): `4d88e9b` base, `e779816` heatmap fixtures, `8514802`, `aea0ee5`,
`0c905fd`, `fe01372`, `859bfa0` plan tools and brief drafts, and `a0386aa`, `3a80ccd` (the
imports of `a04532e9`).

Batch 1, U01 to U06, in order: `85ab051 888d615 20211c0 75beb1e` (U01, U02), `b63ffcf b251a06
7cb1eaf 3685294 c8019d9 b1b52d3 dcae094` (U03), `a075eba ffd05a5 454841c d53f009 61fd7f6` (U04),
`8759a0a 6d196a2 fb594e3 321ccd7 be3a108` (U05), `7d2d09d 14dac96` (U06).

Batch 2, U07 to U16: `8a37d67 abc7f3f` (U07), `705c8b1 24ee3d7 908da3b` (U08), `6822e5a 321cb00`
(U09), `bdeb93c f86a7f9` (U10), `a6315b8 0f599fd 56fd822` (U11), `bc7776f 0e99fde` (U12),
`956c1f8 a2d005e c30bc86` (U13), `b1c1922 5d920c4` (U14), `d118979 e69f727 d53e099` (U15),
`2da447e 3af8896` (U16). Then U17, built in the worktree.

## Checks, per batch

- `$env:PYTHONPATH="src"; python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`.
- In `frontend/`: `npx tsc -b` and `npx vitest run`. Never a bare `npm run build`.
- Each brief's file-scoped gates where main's changes could reach them (the four files above).

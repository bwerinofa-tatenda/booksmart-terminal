# Tower port: U01 to U16 from the scratch repo, then U17

## STATUS

- **STATUS:** PAUSED 2026-09-28T06:04:41Z on the operator's word, for the week (weekly usage at
  85% with five days to its reset; "yes stop the planner, commit all its done until now", and "the
  new week has started lets close weekend work out"; `tasks/operator-rulings.md`, 2026-09-28). The
  U18 planner was stopped part way: its working notes are committed in
  `tasks/tower-plan/U18-ui-and-review-fixes.md`, and no step is written. Every Tower worktree is
  clean at `fd70f529` bar U17's own untracked run captures in `booksmart-tower-u17`. Before that:
  RESUMED 2026-09-28 at 05:16:46Z by the priority session, now that rows 14, 16 and 17
  wait on the operator or on a running planner rather than on this session: the U18 brief is being
  written (NEXT). UNPAUSED 2026-09-27 at about 17:38Z (`tasks/operator-rulings.md`, "Tower is unpaused
  and done last"): the priority session resumes from NEXT once rows 14, 16 and 17 of
  `tasks/priority-order-2026-09-25.md` are done, and "then the pause" in NEXT no longer applies.
  Before that: PAUSED 2026-09-27T10:41Z on the operator's word ("if you have gone past dont discard
  the work, just commit it and pause"). U17 is built, reviewed and checked; nothing of U18 is
  written, applied or dispatched, and every Tower worktree is clean at `fd70f529` bar U17's own
  untracked run captures in `booksmart-tower-u17`. STARTED 2026-09-27 on the operator's go in words
  (`tasks/operator-rulings.md`, "Tower keeps the planner's scratch builds and implements through
  U17").
- **LAST UPDATED:** 2026-09-28T06:04:41Z (pasted), the priority session, at the pause. Before
  that, 05:16:46Z, at the U18 brief's dispatch, and before that, 2026-09-27T10:41Z (pasted), session 338c365c: paused before the U18 brief was
  written; its source text was read at `fd70f529` and nothing is on disk. At 09:47Z both agents returned, both
  reports are committed, the review's findings are adjudicated (DECIDED), and the one fix brief is
  next. At 09:20Z: U17's follow-up returned green
  at `fd70f529`, the full checks passed there, `tower/integration` is fast-forwarded to it, and the
  batch 2 review and the P6 UI passes are dispatched (NEXT). At 09:03Z U17 returned green (red
  `fdb986f6`, green `2c995d57`) and went back to the same agent for two defects in my brief. At 06:36Z: U17 dispatched to `opus-implementer-high`, which the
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
  - Batch 2's checks at `da0b1d88`: vitest `202 passed` files, `2717 passed` tests (all three
    projects: terminal 144 files, kit 34, tower 24, counted from `port-b2-vitest.txt`; an earlier
    line here said tower was left out, which was wrong); eslint the 8-error set, equal file for file to
    scratch U16's; knip equal to scratch U16's bar PowerShell's stderr wrapper; headless Tower
    `passed=85 failed=0 console-errors=0`; ruff clean; pytest `1 failed, 8648 passed, 1 skipped,
    26 deselected` (481 s). 8649 run = batch 1's 8593 plus the 56 the units add (PD123's table).
    The one failure is `test_one_timeout_defers_and_other_six_succeed`, D348's known intermittent
    (a 50 ms wall-clock timeout, run while two agents and vitest loaded the host): it passed 3 of 3
    alone, and batch 2 changes nothing under `src/booksmart/ai` or `tests/ai`.
  - U17 by `opus-implementer-high` on branch `tower/u17` in the third worktree
    `C:\Users\Tatenda Bwerinofa\Projects\booksmart-tower-u17`, cut at `da0b1d88`: red `fdb986f6`,
    green `2c995d57`, then a follow-up for two defects in my brief (the Components table polls
    every 30 s in both modes; the Recorder row asks `limit: 2` and judges a rise, as `service.py`'s
    `delta_gt` does): red `f2a7b279`, green `fd70f529`. All under `frontend/`. Its report is
    `tasks/tower-plan/U17-report.md`, committed in the main tree (`e3879146`); its Base cell said
    25 tower files where it was 24, corrected in place.
  - Checks at `fd70f529`: tsc 0; vitest `206 passed` files, `2771 passed` tests (202 plus U17's 4
    files, 2717 plus its 54 tests; scratchpad `u17-tip-vitest.txt`); eslint the same 8 lines as at
    `da0b1d88`, knip equal, headless Tower `passed=92 failed=0 console-errors=0` (U17's own runs,
    `U17-fix-*.txt` in its worktree); ruff clean; pytest `8649 passed, 1 skipped, 26 deselected`
    (302.85 s, `u17-tip-pytest.txt`), the expected count with no failure;
    `tests/integration/test_edge_routes.py -rs` `10 passed`, none skipped.
  - `tower/integration` fast-forwarded `790c68be..fd70f529` (28 commits) at about 09:18Z.
  - The P6 UI passes returned: `docs/tower-p6-ui-passes-2026-09-27.md`, three improve-ui findings
    and seven accessibility rows at `fd70f529`, committed with its `.gitignore` line.
  - The batch 2 review returned MERGE AFTER FIXES: `docs/tower-batch2-review-2026-09-27.md`,
    committed `57e5613a`. 46 mutants applied, 44 killed (A8 and D4 survived). Seven findings, F1 to
    F7; the adjudication is under DECIDED.
- **NEXT (2026-09-28T06:04:41Z):** on the operator's word to resume, re-dispatch `opus-planner`
  (Opus 5.5 at high) to continue `tasks/tower-plan/U18-ui-and-review-fixes.md` from its working
  notes, with the scope below plus P6 accessibility row 7's clamp removal (ruled 2026-09-28, my
  recommendation taken). It re-measures the baselines, which the stopped run held only in its
  context. Main has moved since `0910fa7a`; give the planner the main commit at dispatch. The rest
  of this line then holds: dry run in `booksmart-tower-u17`, need check, Space Bunny. The stopped
  run's dispatch, for the record: RUNNING from this line's commit: `opus-planner` (Opus 5.5 at
  high), dispatched by the priority session, writes the one fix brief below. Report path:
  `tasks/tower-plan/U18-ui-and-review-fixes.md` in the main tree, uncommitted (the session commits
  it). It reads the main tree at `0910fa7a` for the sources and `booksmart-tower-u17` at `fd70f529`
  for the code (cite with `git -C ..\booksmart-tower-u17 show fd70f529:<path>`). Scope: the list
  in the earlier text below, less the items that wait on the operator (P6 accessibility row 7's
  clamp, P6's three held-back improve-ui items, and OPEN's Pinned contracts and Feed lag rows);
  any user-visible string no source doc fixes goes in a "Wording for the operator" section of the
  brief. It edits no source. Shows what it left: `ls tasks/tower-plan/U18-ui-and-review-fixes.md`
  and that file's STATUS. Then the session dry-runs it on a throwaway branch in
  `booksmart-tower-u17`, records the need check in DECIDED, and dispatches Space Bunny (opencode
  Zen, max; the implementer for this list since 2026-09-26, not Cline) on a fresh branch cut at
  `fd70f529`. Earlier text of this line: on the operator's go to resume, write ONE fix brief, `tasks/tower-plan/U18-ui-and-review-fixes.md` in the main tree, in
  U00's format (find and replace blocks, Expect lines, a red commit then a green one, CSS-only
  steps exempt from red). It carries the P1 rows below, the P6 rows, the review's F1, F2, F3, F5,
  F6 and F7, the unitless-value fix (the alerts table shows `5.0` for a count and `0.0` or `1.0`
  for a flag; a count or flag should read as a whole number, and `format.test.ts:18` changes to
  `'2'`), and the soft-refetch rule. Dry-run it on a throwaway branch in the idle
  `booksmart-tower-u17` worktree to measure every Expect line, then a need check in DECIDED, then
  the Cline leg on a fresh branch cut at `fd70f529`, then the pause. The P1 rows' `file:line` still
  hold at `fd70f529`: batch 2 and U17 change nothing in `apps/tower/src/case/`, `TowerShell.tsx`
  or `tower.css`.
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
  - The batch 2 review's findings, all coding decisions, all into the one brief:
    - F1: RANGE pages each product serially the way SPECS' `pageRange` does (`before` is the
      oldest row's `at`, until an empty page or no new row, a page cap, `truncated` at the cap),
      with a red test where a short reply is followed by an older non-empty page.
    - F2: a named constant for the products whose options feed writes `options.connected` (GC only;
      ES and NQ run CBOE), which filters both the hook's asks and the Options row's roots; the row's
      note says so, and the kit mock serves the metric for GC only.
    - F3: add `db.pgdata_growth_gb_per_day` and `db.hypertable_size.heatmap_columns` to
      `isSharedRule`, with a collapse test.
    - F4: measured, no code change. 2026-09-27 about 09:44Z on `public.system_metrics`: ES
      `options.connected` 1,058 ms execution (1,045 ms of it a backward index scan on the
      uncompressed current chunk), GC's 0.025 ms. An absent or stale series costs about 1 s and a
      present one is fast. Over 2 hours every metric exists for all three products except
      `options.connected` (GC only) and `bridge.feed_age_seconds` (no row since 2026-09-26 08:30Z;
      the service writes it only when the bridge reports one). F2 removes two of the slow asks, and
      the rest are well under the 15 s timeout, so the asks stay parallel.
    - F5: the test records one reconnect more than 30 minutes before the two, so the lifetime and
      window counts differ.
    - F6: an index reader in `episodes/ddl_reader.py` and one assert, since verified means fixed.
    - F7: `_load_rows` re-raises for `monitoring_alerts` and `system_metrics` after its warning, so
      a database outage reaches MONITOR as an error rather than "no alerts stored"; a red test in
      each history test file.
    - Soft refetch: both MONITOR hooks keep the last good data when a soft run fails, as SPECS'
      `useSpecialistCycles` does.
    - Bridge feed age reads stale over a weekend, as U17's brief item 10 asks ("reports the
      reading"). No change.
    - The kit's pre-existing P1 rows (ModuleCard `h2`, the collapse button's name, EmptyState `h3`,
      SummaryStrip, accent contrast) change the terminal too, so they stay out of this brief and
      are listed in it as out of scope.
- **OPEN:** one operator question, blocking nothing: whether U18 takes P6's three held-back
  improve-ui items (`docs/tower-p6-ui-passes-2026-09-27.md`, "Held back by the three-finding cap":
  the weekday line on the day labels, zero totals at `--ink-low`, mono header cells). My
  recommendation, first offered 2026-09-28: take all three, since each passed the pass's three
  proofs and each brings MONITOR back to the mockup. Closed 2026-09-28 by my recommendations,
  taken: MONITOR gains no Pinned contracts or Feed lag rows (`docs/tower-mockup.html:1282,1285`),
  since Pinned contracts would hardcode symbols that go stale at each roll and the Bridge row
  already shows feed age; and P6 accessibility row 7's clamp is dropped for the mockup's own
  `.t .sub`, so a keyboard user can read a whole message.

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

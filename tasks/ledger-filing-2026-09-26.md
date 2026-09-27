# Ledger filing: `file_break_accept` back on (D581 C1 (a)) and the filing-direction fix

```
STATUS: P1 and P2 are done, merged, and deployed with batch 1 (`tasks/deploy-batch-2026-09-27.md`). Step 1.5 ran: check 6 PASS and `P3 GATE: IN`, so P3 runs; P3's four commits are in and Steps 3.4 and 5.1 to 5.6 passed; P3 is merged into batch 2 and waits for its review and deploy
LAST UPDATED: 2026-09-27T10:45Z, recording Step 5.6. Before that, 10:20:04Z, at Step 5.5, 10:14:30Z, at Step 5.1's launch, 10:08:37Z, at leg 4's dispatch, 10:02:51Z, at leg 3's dispatch, 09:52:53Z, at the replay's start, and 2026-09-26T23:57:05Z, at the merge into the batch
TOOLS: PowerShell answered `git rev-parse HEAD` = 3b522d13552bf5dc61d9a198da695df41abb5af1 at 2026-09-26T19:40Z and 19:51Z, and ed356e52695f001fb49f7d56448eb5487185e045 at 20:34Z
DONE: plan `10d6968b`. P0.1 (the nine-file diff against 3b522d13 printed nothing), P0.2 (worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-ledger-filing`, branch `ledger-filing` at `10d6968b`), P0.3 (RUN 119, REST 201), P0.4 (N0 = 8408 passed, 1 skipped, 26 deselected, 0 failed, 319 s, ended 23:27:43Z). `D<A>` = D602, row allocated at `0000d48b`. The P1/P2 leg (dispatched 23:27:59Z, log `scratchpad\lf-leg.log`) ended 23:41:53Z, exit 0, every count as planned: 1.1 `04c2b68e`, 1.2 `cfdc3e34`, 1.3 `80928a9b`, 2.1 `0a52f8a6`, 2.2 `74e1d575`, 2.3 `34057ebe`, tree clean. Steps 1.4 and 2.4 (session, `scratchpad\lf_session_checks.py`, ended 23:46:51Z): the diff read, 9 files, 151 insertions and 42 deletions, exactly check 8's nine; SET6 `324 passed` at `34057ebe`; M1 to M4 and M11 all KILLED by their named tests, each file restored by sha, tree clean (M3 failed 27 and M4 14, against the table's 26 and 15, which were measured on the staged tree with P3). Check 1: `04c2b68e` SET2 `4 failed, 30 passed`, exactly the four Step 1.1 names; `0a52f8a6` RUN `1 failed, 118 passed` and REST `2 failed, 203 passed`, exactly the three Step 2.1 names. Check 2 at `34057ebe` (started 23:47:15Z, ended 23:52:31Z): `8412 passed, 1 skipped, 26 deselected, 242 warnings in 307.99s`, which is N0 + 4 with 0 failed. Check 3: `All checks passed!`. Merged into `batch-0927` at `ede1fbe4`. Step 1.5 (2026-09-27, 09:52:53Z to 09:53:14Z, `scratchpad\lf\lf-replay.out`, captures `lf-base.txt` and `lf-wt.txt` beside it): base `10d6968b` and branch `34057ebe` each 6,356 episodes, 0 unknown verdicts, `PARITY: PASS` (check 6), `P3 GATE: IN (fix +0.01 vs a +0.01)` (check 5), EXIT_CHECK=0; the numbers are in DECIDED. The scratch base worktree `bs-lfbase` is removed. `D<F>` = D608, row allocated at `e0208980`. Leg 3's brief `ledger-filing-brief-p3-leg3.md`, leg 4's `ledger-filing-brief-p3-leg4.md` and the messages `lf-msg-3.1.txt` to `lf-msg-3.3.txt` are untracked in the worktree root, D608 written in. Leg 3 (10:03:28Z to about 10:07Z, exit 0, log `scratchpad\lf-leg3.log`): 3.1 `c3c01ba5` (RUN 119, REST 204, ruff clean), 3.2 `c152a49b`, tree clean. The red, checked by the session at `c152a49b`: RUN `119 passed`, REST `14 failed, 198 passed`, exactly the fourteen of Step 3.2; `test_a_reported_contribution_is_not_listed_twice` fails on `'NoneType' object has no attribute 'count'` because `changelog("LONG", T0)` is None while the source files the SHORT absorption as SHORT, which is the defect under test. Leg 4 (10:08:37Z to about 10:10Z, exit 0, log `scratchpad\lf-leg4.log`): 3.3 as `795f1a59`, RUN 119, REST 212, ruff clean, tree clean; the diff read found `filing_side`'s body over-indented to 12 spaces (valid Python, ruff silent), so the session re-indented it to 8 and amended the unpushed commit to `d9aed39a` (RUN 119, REST 212, ruff clean again; 19 insertions, 2 deletions). Step 3.4 (`scratchpad\lf_p3_checks.py`, 10:12Z): SET6 `331 passed` at `d9aed39a`; M5, M6, M7, M8, M9 and M11 all KILLED by their named tests (11, 3, 4, 3, 4 and 1 failed), each file restored by sha, tree clean. Bridge (check 7, `scratchpad\lf\lf-bridge.out`, 10:14:09Z to 10:14:18Z): pre-P3 `d581_a_fix` and post-P3 `d581_a` both `+0.01 T3 (z +0.1) on 714`, episodes 6,356 on each side, `BRIDGE: PASS`. Step 5.1 and 5.2 (`scratchpad\lf\full-p3.log`, 10:14:35Z to 10:18:18Z at `d9aed39a`): `8419 passed, 1 skipped, 26 deselected, 242 warnings in 216.68s`, which is N0 + 11 with 0 failed (check 2), and `All checks passed!` (check 3). 5.3: `git diff --stat main...ledger-filing` names 8 files, all within check 8's nine (`test_ledger_config.py` is P1/P2's and already on main). 5.4: `vale_changed.py --base 10d6968b` over this plan, 0 alerts and 0 suppressed; bare vale over the whole file also 0, and a positive control with an en dash raised 3 alerts, so the linter ran. 5.5: D602 and D608 rows carry the replay figures and shas, and D589's row records C5 closed by `80928a9b`, committed with this STATUS. 5.6: `ledger-filing` at `d9aed39a` merged clean into `batch-0927b` as `7afe1380`, with rows 3 to 6, and the batch gates passed there (`tasks/deploy-batch2-2026-09-27.md`)
NEXT: batch 2's review and deploy, as the NEXT of `tasks/deploy-batch2-2026-09-27.md` states it. Nothing runs for this task alone
DECIDED: brief: D581/D589 C1 (a), Q1 no; the filing fix ships only if one replay scores the pair at or above (a) alone; the replay is REGIMES arms crossed with D581's; C5 lands with P1. Plan: decisions 1 to 20 (transitions loaded in replay_ledger; arms d581_a/_a_fix/_b/_b_fix; pooled 60-min with-side mean decides, ties to P3; P3 in the ledger's filing_side, not the detectors; `_fix` arms deleted first in P3; worktree booksmart-ledger-filing on branch ledger-filing; legs P1, P2, P3 red, P3 green, so 4 with P3 and 2 without; two test commands per leg). Review need check: needed (P2 and P3 change what the gate emits), covered by the batch review with rows 2 and 7 before the deploy. Session, 2026-09-26: the implementer is Space Bunny through opencode Zen at max effort by operator ruling (`tasks/operator-rulings.md`, `4d058712`), so a leg's commands may run 120 s; P1 and P2 go as ONE leg, not two (decision 15), because P3 can't follow them before the replay whatever the split, and P3 keeps its two legs; each step's message is a file in the worktree root (`lf-msg-1.1.txt` to `lf-msg-2.3.txt`) carrying the plan's text, except that 2.2's body drops "ruled by the operator", since (a) was my recommendation, which the operator took (D298); rows 1, 2 and 7 meet on the integration branch `batch-0927` for one review and one deploy. Step 1.5, stamped 2026-09-27T09:53:14Z: the `gate` output at 60 minutes, with-side, is `d581_a` +0.01 T3 (z +0.1) on 705 of 781 emits and `d581_a_fix` +0.01 T3 (z +0.1) on 714 of 792; `d581_b` -0.25 (z -2.8) on 410 of 458 and `d581_b_fix` -0.31 (z -3.5) on 414 of 461. `P3 GATE: IN (fix +0.01 vs a +0.01)`: a tie as printed, which decision 4 sends to P3. Per product, reported and not deciding: GC +0.11 on 62 to +0.55 (z +2.1) on 56, ES -0.00 on 546 to -0.06 (z -0.8) on 557, NQ +0.01 on 97 to +0.07 on 101. The parity base was `10d6968b`, not main, because main carries P1 and P2 since `464fc1bb` and check 6 would have compared P1 with itself. P3 keeps its two legs (decision 15), both on Space Bunny, dispatched one after the other; P3 joins batch 2 (rows 3 to 6), not a batch of its own
OPEN: (1) Closed 2026-09-27: the operator brought the stack up at about 05:15Z, and the replay ran. (2) Closed 2026-09-27: P3 runs, and `D<F>` is D608
```

## CONTRACT

**FROZEN:** 2026-09-26

Size: S. Three phases (P1 the replay arm and C5, P2 option (a), P3 the filing-direction fix), P3
conditional on the replay. Row 1 of `tasks/priority-order-2026-09-25.md`.

Deliverables:

1. `scripts/replay_ledger.py` loads each stored episode's `transitions`, so a replayed
   LEVEL_RESOLUTION carries its RESOLVED_HOLD or RESOLVED_BREAK phase (P1).
2. `scripts/score_ledger_output.py` gains four regimes, `d581_a`, `d581_a_fix`, `d581_b` and
   `d581_b_fix` (D581's options (a) and (b), each with and without the filing-direction fix), a
   with-side line per product under each pooled line, and D589's C5: the header print names both
   forced overrides, and `shipped_configs` says in a docstring that it is not the live config
   (P1).
3. The replay is run by the session over `--since 2026-08-25`, its output is kept, and the
   decision it drives is written into this file's STATUS with the numbers (between P1 and P3).
4. `LedgerConfig.file_break_accept` defaults to `True` again, and the runner test that pinned the
   old default is inverted to pin the new one (P2).
5. Only if check 5 passes: `BiasLedger.filing_side` files a FLOW_ABSORPTION (every verdict) and a
   LEVEL_RESOLUTION whose last transition is `RESOLVED_HOLD` against the opposite case, and
   `replay_ledger.py`'s race header says so. The `_fix_filing` transform, the two `_fix` regimes
   and their test are deleted first, because on the fixed ledger they would flip the two types
   back (P3).
6. Two decision rows in `docs/work-inventory.md`, allocated by the session (`D<A>` for P2, `D<F>`
   for P3), and D589's C5 gate marked closed by P1's commit.

Checks that decide done (each is yes or no):

1. Each red commit, run alone, fails exactly the tests its step lists and no others; each green
   commit passes the phase's file set with the count its step names.
2. The session's `PYTHONPATH=src python -m pytest tests -q` in the worktree at the branch head
   ends with `0 failed` and a passed count equal to the P0 baseline plus the tests this plan adds
   (11 with P3, 4 without; Steps list them).
3. `python -m ruff check --no-cache src scripts tests` in the worktree prints `All checks passed!`.
4. Every mutant in the mutation table is killed by the test the table names, and the tree is
   clean after each revert.
5. **The P3 gate:** in the replay of deliverable 3, the `d581_a_fix` line
   `with-side, all emits` at horizon 60 min has a mean (the first number, in T3) greater than or
   equal to the `d581_a` line's, compared as printed to two decimals. Yes: P3 runs. No: P3 does
   not run, deliverable 5 goes back to the operator with the table, and the task closes on P1
   and P2.
6. P1 is behaviour-preserving for the old regimes: in the two back-to-back runs of Step 1.5, the
   eight pre-existing regimes print identical `anchors`, `conviction met` and `emit` counts and
   identical `with-side, all emits` lines at both horizons.
7. Only if P3 ran: the worktree scorer after P3 prints, for `d581_a` at 60 min, the same
   `with-side, all emits` line that `d581_a_fix` printed in the deliverable-3 run, to the digit,
   and the episode count on stderr is the same in both runs.
8. `git diff --stat main...ledger-filing` names only these files: `scripts/replay_ledger.py`,
   `scripts/score_ledger_output.py`, `src/booksmart/episodes/ledger.py`,
   `tests/scripts/test_replay_ledger.py`, `tests/scripts/test_score_ledger_output.py`,
   `tests/episodes/test_ledger.py`, `tests/episodes/test_ledger_config.py`,
   `tests/episodes/test_episode_runner.py`, `tests/signals/test_episode_emission.py`.

Anti-goals:

- No edit under `config/`, `skills/`, `alembic/`, `frontend/`, `deploy/` or any compose file.
  P2 is the dataclass default; no template sets the key and none is made to.
- No new config flag for the filing direction. It is a correction to what the two episode types
  mean, not an option.
- No change to the detectors, to `EpisodeEvent`, to `_describe`, or to
  `signals/episode_emission.py`. The episode keeps its own side; only the case it files into moves.
- The D565 fade stays, `fade_promoted_break_accept` stays, and D585's forcing line in
  `shipped_configs()` stays.
- No (c) arm, no weight change, no threshold change, no timing slices of the replay.
- The implementer does not merge, push, deploy, run the full suite, or allocate a `Dnnn`.

## Premises

Line citations resolve against `3b522d13`. "Scratch" is a `git archive 3b522d13 src tests scripts
config pyproject.toml` extraction under this run's scratchpad, with the source edits of
P2 (Step 2.2) and P3 (Step 3.3) applied but none of the test edits; it lacks `frontend/`, `docs/` and some fixtures, so
its collection errors are artifacts of the extraction.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 1 | `LedgerConfig.file_break_accept` defaults to `False` | mechanism | `src/booksmart/episodes/ledger.py:99` | 2026-09-26 |
| 2 | With it off, a BREAK_ACCEPT files nothing: no positive contribution and no negative one | mechanism | `ledger.py:551-552` returns `None`; `observe` returns on `None` at `:358-360` | 2026-09-26 |
| 3 | No file under `config/` sets `file_break_accept` | measured | `Grep file_break_accept` over the repo: non-test hits are `ledger.py:99,145,551`, `products/templates.py:257`, `scripts/score_ledger_output.py:100`, and docs only | 2026-09-26 |
| 4 | A template that omits the key gets the `LedgerConfig` default | mechanism | `products/templates.py:257` `file_break_accept: bool \| None = None`; `test_ledger_config.py:211-216` pins the omitted case | 2026-09-26 |
| 5 | `filing_side` flips only a PROMOTED BREAK_ACCEPT, and only with the fade on | mechanism | `ledger.py:346-354` | 2026-09-26 |
| 6 | A FLOW_ABSORPTION's `side` is the aggressor's, and PROMOTED means price then moved against the aggressor | mechanism | `episodes/detectors/flow_absorption.py:48` `_SIDE_BY_AGGRESSOR`, used at `:102`; verdict at `:200-215` | 2026-09-26 |
| 7 | A LEVEL_RESOLUTION's `side` is the trend's, and a hold resolves PROMOTED with `RESOLVED_HOLD` as its last transition | mechanism | `detectors/level_resolution.py:62`, `:137`, `:282-283`; `episodes/base.py:139-167` `resolve` copies `candidate.transitions` and adds none | 2026-09-26 |
| 8 | A break resolves PROMOTED with `RESOLVED_BREAK` last, so it is told apart from a hold only by `transitions` | mechanism | `level_resolution.py:175-176` | 2026-09-26 |
| 9 | The replay builds every event with `transitions=()` because it never selects the column | mechanism | `scripts/replay_ledger.py:45-54` (no `transitions` in the SELECT), `:106-119` (no `transitions=` argument) | 2026-09-26 |
| 10 | The stored column is nullable JSONB holding `[[phase, iso], ...]` | mechanism | `src/booksmart/core/models.py:840`; `alembic/versions/0040_pattern_episodes.py:66` `transitions JSONB,` | 2026-09-26 |
| 11 | Python 3.12's `datetime.fromisoformat` parses psql's `+00` offset, and `json.loads` parses the stored list | measured | scratchpad `lf/probe_iso.py`: `datetime(2026, 9, 1, 12, 0, tzinfo=timezone.utc)` and `[['CONTESTED', '2026-09-01T11:55:00+00:00']]` | 2026-09-26 |
| 12 | The scorer run from a worktree fails, because `query` runs compose with `--env-file .env.prod` in `cwd=ROOT` and ROOT is the script's own checkout | mechanism | `scripts/replay_ledger.py:30`, `:40-43`, `:72-80` | 2026-09-26 |
| 13 | `scripts` imports as a namespace package and `R.ROOT` is read at call time, so patching it redirects the compose call and nothing else | measured | main tree, `$env:PYTHONPATH="src;."; python -c "import scripts.replay_ledger as R; print(R.ROOT); import scripts.score_ledger_output as S; print(S.ROOT_DIR, S.load_events.__module__)"` printed the repo path twice and `scripts.replay_ledger` | 2026-09-26 |
| 14 | The stack is down, so the replay cannot run at planning time | measured | `docker ps --format ...` printed nothing at 19:51:12Z; `booksmart-timescaledb-1` FinishedAt 2026-09-26T19:40:08Z, exit 0 | 2026-09-26 |
| 15 | ~~P2's source edit alone fails 8 tests over "the ten ledger-touching test files", `8 failed, 367 passed`~~ **Superseded by rows 23 and 24**: the file set behind that count was not recorded, so it is not reproducible. Withdrawn, not load-bearing. | measured | the replacement is measured on the named six-file set | 2026-09-26 |
| 16 | ~~P2 plus P3's source edits fail 20 tests, `20 failed, 355 passed`~~ **Superseded by row 23**, same reason. Withdrawn, not load-bearing. | measured | see row 23 | 2026-09-26 |
| 23 | P2 and P3's source edits break exactly 20 tests in the whole suite, all in `test_ledger.py`, `test_ledger_config.py`, `test_episode_runner.py` and `test_replay_ledger.py`; no test elsewhere depends on the old default or the old direction | measured | two full runs over scratch extractions, `--continue-on-collection-errors -rfE`: pristine `3b522d13` `293 failed, 7994 passed, 6 errors` (300 FAILED/ERROR ids, all extraction artifacts), and P2+P3 source `313 failed, 7974 passed, 6 errors` (320 ids). The ids only in the second run are 20, listed in `lf/full-p2p3.log`; none is only in the first | 2026-09-26 |
| 24 | Each step's red and green count on the six-file set (`SET6` in Steps) is as Steps states | measured | a throwaway git repo (`lf/stage`) of `3b522d13` with every step applied in order and committed through `scripts/hooks`: base `320 passed`; P1 red on the two script files `4 failed, 30 passed`, green `34 passed`; P2 red `3 failed, 321 passed`, green `324 passed`; P3 red and cleanup together `14 failed, 317 passed` (the stage ran red first, then the cleanup); P3 green `331 passed` | 2026-09-26 |
| 24a | (Superseded by row 33, which measured it.) The cleanup alone, on the P2 tree, leaves `323 passed` | mechanism | it deletes one passing test and no code any other test reads: `_fix_filing` and the `_fix` keys are referenced only by that test (`Grep _fix_filing\|d581_a_fix\|d581_b_fix` over the stage tree) | 2026-09-26 |
| 25 | SET6 runs in 10 to 14 s wall in a checkout, and a commit through `scripts/hooks` takes 1.5 to 2.2 s | measured | the stage runs of row 24: 9.1 to 10.5 s pytest time, 11.8 to 13.8 s wall; `git commit` wall 1.5 s (scripts), 1.6 s and 2.2 s (tests) | 2026-09-26 |
| 26 | Every mutant in the Step 4 table is killed by the tests it names | measured | `lf/lf_mutants.py` over the staged final tree, each mutant applied, SET6 run, file restored: M1 to M9 and M11 all report FAILED lines (Step 4 lists them); `git status` clean on the mutated files afterwards | 2026-09-26 |
| 27 | The scorer's full `main` runs with the P1 arms and per-product lines, the eight old regimes print identically at base and after P1, and after P3 `d581_a` reproduces the pre-P3 `d581_a_fix` line to the digit | measured | `lf/lf_synthetic_run.py` (1,800 synthetic episodes, three instruments, loaders stubbed, no database) at base, P1 and P3 trees, read by `lf/lf_replay_check.py`: `PARITY: PASS`; `BRIDGE: PASS` (`+0.04 T3 (z +0.5) on 387` both). The numbers are noise and decide nothing; the run proves the plumbing and the bridge check | 2026-09-26 |
| 28 | The stack is still down | measured | `docker ps` printed no container at 2026-09-26T20:18:12Z and again at 20:34:11Z; `booksmart-timescaledb-1` `exited`, FinishedAt 19:40:08Z | 2026-09-26 |
| 29 | `main` moved to `ed356e52` after `3b522d13` without touching any of the nine files | measured | `git diff --stat 3b522d13 HEAD -- <the nine files>` printed nothing; the ten commits in between are `tasks(...)` and `docs(d601)` | 2026-09-26 |
| 31 | The replay runner of Step 1.5 run from a checkout with no `.env.prod` reaches the main tree's compose project | measured | `python lf/lf_replay_run.py <stage-p1> <out>` ended `psql failed (1): service "timescaledb" is not running`, which is compose answering from the main tree's project; an unpatched ROOT would fail on the missing env file first | 2026-09-26 |
| 30 | After P3 the old `_fix` test fails, because the transform flips back what the ledger now flips | measured | stage, P3 green applied before the cleanup: `1 failed, 331 passed`, the failure `test_the_fix_arm_files_absorption_and_a_held_level_against_their_side` | 2026-09-26 |
| 32 | All six test files in one pytest command come within 1.3 s of Cline's 30 s kill under the current host load, and the split `RUN` / `REST` commands stay under 20 s. This supersedes row 25's SET6 timing for leg purposes; row 25 was measured at lower load | measured | detached checkout at `a67b5a2` plus the cleanup: SET6 `323 passed in 21.13s`, wall 26.0 s; with the red on top `14 failed, 317 passed in 24.10s`, wall 28.7 s. At 42% CPU and 3,032 MB free, `RUN` took 11.1 to 14.9 s wall and `REST` 15.0 to 19.0 s across `3e2ce35`, `61366eb`, `b21ce75`, `a67b5a2`+cleanup+red and `bd24f2c` | 2026-09-26 |
| 33 | The split counts at each stage: base `RUN` 119 / `REST` 201; after P1 119 / 205; P2 red `1 failed, 118 passed` / `2 failed, 203 passed`; cleanup first 119 / 204 (SET6 323); cleanup then red 119 / `14 failed, 198 passed`; P3 green 119 / 212. This replaces row 24a's mechanism with a measurement, in the planned order (cleanup before red) | measured | the same runs as row 32, on `stage-base` (3e2ce35), `stage-p1` (61366eb), `stage-p2red` (b21ce75), `stage-clean` (a67b5a2 with `git diff 38869db a2fc7c8` applied, then `git diff a67b5a2 38869db` applied) and `stage` (bd24f2c) | 2026-09-26 |
| 34 | Every find and replace text in Steps matches the staged commits, and the find texts in `test_ledger.py` that repeat are anchored on a unique line | measured | `git diff` of each staged step (`3e2ce35..b8fcd74`, `b8fcd74..61366eb`, `61366eb..b21ce75`, `b21ce75..a67b5a2`, `a67b5a2..38869db`, `38869db..a2fc7c8`, `a2fc7c8..bd24f2c`) read against the Steps text; multiline `Grep` on main's `test_ledger.py`: the listed-twice anchor matches once (:290), the contradiction `_event(` block once (:506), the `BiasLedger("GCZ6")` + `observe(_event("LONG", episode_type=episode_type))` pair twice (:995, :1054), hence item 9's function-name anchor | 2026-09-26 |
| 17 | Every positive contribution can confirm, whatever its type, and LOADING_AGGRESSIVE weighs what FLOW_ABSORPTION weighs | mechanism | `ledger.py:499-510`; `ledger.py:75-76` both 0.08 | 2026-09-26 |
| 18 | The emission already renders a contribution filed on the other side, so P3 needs no emitter change | mechanism | `signals/episode_emission.py:82-84` (reasoning) and `:197-199` (`confirming_side=fresh.side`); `ledger.py:512-520` (`_describe`) | 2026-09-26 |
| 19 | D585's forcing line still has a job after P2: a template can set filing off per product, and the scorer's regimes are defined with it on | mechanism | `products/templates.py:257` makes the key template-settable; `score_ledger_output.py:92-103` forces it so every regime keeps the definition it was scored under | 2026-09-26 |
| 20 | The P1 file set runs in about 3 s and the P2/P3 file set in about 10 s, both inside Cline's 30 s cap | measured | main tree at `3b522d13`: `tests/scripts/test_score_ledger_output.py tests/scripts/test_replay_ledger.py` `30 passed in 0.85s`, 3.0 s wall; the six-file set of Step 2 `320 passed in 7.57s`, 10.2 s wall | 2026-09-26 |
| 21 | `ruff check --no-cache` on the eight touched files takes 0.1 s and is clean at the base | measured | main tree, 0.1 s, `All checks passed!` | 2026-09-26 |
| 22 | Host memory is tight for the full suite | measured | `Win32_OperatingSystem`: 3,763 MB free of 16,075 at 19:48Z, 4,019 MB at 19:52Z | 2026-09-26 |

## Decisions

Settled by the brief and not re-argued: D581/D589 C1 (a) and Q1 no; the fix ships with (a) only
if one replay scores the pair at or above (a) alone; the replay is REGIMES arms crossed with
D581's; C5 lands with it.

1. **P1 loads `transitions` in `scripts/replay_ledger.py`, not in the scorer.** Without it the
   replay cannot tell a hold from a break (premises 8 and 9), so no transform in the scorer can
   express the fix, and after P3 both replays would misfile every hold as a break. Loading it is
   behaviour-preserving before P3 because the ledger reads no transition until P3 (premise 5).
   Rejected: a second query for hold ids inside the scorer, which duplicates `load_events` and
   leaves `replay_ledger.py` wrong once P3 lands.
2. **Four arms, named for the option, not for production:** `d581_a` (fade on, filing on),
   `d581_a_fix`, `d581_b` (fade on, filing off) and `d581_b_fix`. "(a) alone" is `d581_a`.
   `shipped_configs()` already forces filing on, so `d581_a` overrides only the fade. Rejected:
   crossing (c), which was never a runnable config, was measured as a strict subset of (a)
   scoring worse, and is closed by C1; and naming an arm `production`, which is the misreading C5
   exists to stop.
3. **`_fix_filing` flips FLOW_ABSORPTION on every verdict and LEVEL_RESOLUTION only when the last
   transition is `RESOLVED_HOLD`.** That is row 19's reading of both detectors (premises 6 and 7):
   an INVALIDATED absorption files against the absorbed side's case, so it moves with the
   promoted one. An EXPIRED one files nothing either way.
4. **The decision statistic is the pooled 60-minute `with-side, all emits` mean, as printed.**
   Pooled across products because C1 was decided on the pooled figure; the per-product lines
   are reported beside it and do not decide. Ties go to P3 ("at or above").
5. **The per-product lines get no test.** They are report output built from `with_side`, which
   is unchanged, and a test would either stub the database loaders and assert on a printed
   sentence or reach into `main`; the pooled statistic that decides is covered through
   `replay_regime`. Recorded here because it is a reason for not doing work.
6. **C5 is two copy edits in P1's green-side commit, with no test**: the header print names both
   overrides, and `shipped_configs` gets a one-line docstring saying it is not the live config.
   That is D589's gate text (Working notes). Rejected: renaming `shipped`, which the council
   costed as the dearer option and which breaks every recorded table's regime name.
7. **D585's forcing line stays.** After P2 it forces what the default already is, but a template
   may still set filing off per product (premise 19), and every regime must keep the definition it
   was scored under. Only one of its reasons went away and nothing supersedes it.
8. **P2 keeps the explicit `file_break_accept=True` arguments in the tests that file a
   BREAK_ACCEPT.** They state what the test depends on and survive a per-product template turning
   it off. The four guard tests gain an explicit `file_break_accept=False` and lose their
   `_by_default` names, so they still pin the guard now that the default no longer exercises it.
   The C4 runner test inverts in P2's red commit, which lands immediately before the default flip:
   that is how "C4's test inverts" and red-before-green both hold.
9. **P3 is a module function beside `filing_side`; it is neither a flag nor a detector change.** The
   detectors' `side` is recorded in `public.pattern_episodes` and read by the episode scorers, so
   changing it there would rewrite what every stored row means. The ledger decides which case an
   episode argues for, which is exactly what `filing_side` already does for the fade.
10. **Fixture choice for the tests P3 breaks.** In `tests/episodes/test_ledger.py` every
    FLOW_ABSORPTION that was filed for LONG becomes side `"SHORT"`, which is section 5.3's
    "absorption HELD" read correctly (absorbed sellers argue long), so those tests become
    direction pins and two changelog literals gain `(SHORT, counted for LONG)`. In the runner and
    replay tests, where the type is incidental, FLOW_ABSORPTION becomes LOADING_AGGRESSIVE, same
    weight and a positive confirmation either way (premise 17), so they stay direction-neutral.
    Rejected: row 19's estimate of two fixture edits, which the scratch run refutes (premise 23;
    this line first cited premise 16, since withdrawn).
11. **The `_fix` arms are deleted in their own commit.** On a fixed ledger the transform would
    flip back to the old direction under a name that says the opposite. The transitions loading
    stays. Every other regime then scores the fixed direction, so the tables recorded before P3
    no longer reproduce; check 7 is the bridge between the two. *Revised during staging:* the
    earlier text put this commit after P3's green. It now goes FIRST in P3, before the red,
    because P3's green commit would otherwise leave the `_fix` test failing (premise 30), and a
    green commit has to be green.
12. **The replay runs from the worktree with `R.ROOT` patched to the main tree** (premises 12 and
    13), so the code measured is the code under review and no file is copied. Rejected: merging P1
    into main first, which puts half a task on main ahead of the batch review; and any copy of
    `.env.prod`, which is forbidden.
13. **The timing ruling does not apply.** It binds edge investigations; this is one config
    comparison over one stream, decided on a statistic the brief fixed, and for flag tasks the
    ruling makes timing an integration parameter and never a verdict (`AGENTS.md`, "Edge
    measurements carry a timing component").
14. **One new worktree**, `C:\Users\Tatenda Bwerinofa\Projects\booksmart-ledger-filing` on branch
    `ledger-filing`, cut from `main` at this plan's commit. Rejected: reusing
    `booksmart-ba-vote` (branch `ba-vote-off` at `74bc6e3f`, already merged), which would need a
    hard reset of a branch another record cites.
15. **Legs.** One Cline leg for P1, one for P2, and two for P3 (leg 3 the cleanup and the red,
    leg 4 the green), because P3's red commit is sixteen edits across four files and a leg
    reads by line range. Four legs with P3, two without. The session allocates `D<A>` and
    `D<F>` and substitutes them into the briefs before dispatch. *Revised during staging:* the
    earlier text had leg 3 as the red alone and leg 4 as green plus cleanup (decision 11).
16. **Review need check: needed, and covered by the batch review before the deploy.** P2 and P3
    change what the gate emits, which is the signal path and reaches the trader.
17. **P3 adds one line to `replay_ledger.py`'s race header.** `bet_side` reads `filing_side`
    (`scripts/replay_ledger.py:343-348`), so after P3 the race already bets the fixed direction,
    but the header lists only INVALIDATED and the BREAK_ACCEPT fade and would describe the old
    one. A copy line with no test, like C5. Rejected: leaving it, which is a known-wrong
    sentence in a report somebody reads.
18. **No test for the per-step changelog text beyond what the fixtures already assert.** P3's
    direction change reaches the changelog through `_describe`, which already prints
    `(SIDE, counted for CASE)`; two existing literals pin it once their fixture side flips
    (decision 10). A new changelog test would pin the same seam twice.
19. **Who owns what the trader receives.** P2 and P3 both change the gate's emissions. The
    operator ruled both on 2026-09-26: (a) outright, and the fix only if the replay scores the
    pair at or above (a). This plan executes that ruling; if the replay says no, the fix is
    the operator's again (check 5).
20. **A leg runs the six test files as two commands, `RUN` (the runner file) and `REST` (the
    other five).** One command reached 28.7 s wall under load (premise 32), inside 1.3 s of
    Cline's kill, and a kill prints no summary line, so the leg would read a timeout as a
    result. The two halves measured 11 to 15 s and 15 to 19 s wall under the same load.
    Rejected: dropping the runner file from the legs, because P2's red and its C4 inversion
    live there and the leg has to see that red itself.

## Steps

Every step below was applied, run and committed in order in a scratch repo before it was written
here (premises 24 to 27, 32 to 34); the counts are the ones that run printed. `WT` is
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-ledger-filing`. The six test files are run as two
commands, never one, because one run of all six took 26 to 29 s wall under load, against
Cline's 30 s kill (premise 32):

- `RUN` is `tests/episodes/test_episode_runner.py` (11 to 15 s wall measured).
- `REST` is these five, in this order (15 to 19 s wall measured):

  ```
  tests/episodes/test_ledger.py tests/episodes/test_ledger_config.py tests/scripts/test_replay_ledger.py tests/scripts/test_score_ledger_output.py tests/signals/test_episode_emission.py
  ```

`SET6` in a count means both commands, `RUN` first; a step states each command's count. `SET2`
is `tests/scripts/test_replay_ledger.py tests/scripts/test_score_ledger_output.py`, a subset of
`REST`. The session, which has no cap, may run all six in one command.

The test command, run from `WT`, in either shell, needing no environment variable (the `-o`
puts `src` first on the path, which is what `PYTHONPATH=src` does):

```
python -m pytest -o "pythonpath=src ." <files> -q -p no:cacheprovider
```

### Rules for every Cline leg (copy into each brief)

1. Work only in `WT`. Touch only the files your leg names. Read a file with the Read tool
   before you edit it, and edit with the Edit tool; never `sed`, never a script that rewrites
   a file.
2. Each find text below is unique in its file unless the step says otherwise. If a find text
   is not found, or is found twice, stop and report; do not guess.
3. Run only the commands your leg lists, one test command at a time; each finished in under
   20 s wall when measured. Never put `RUN` and `REST` in one pytest command. Never run
   `python -m pytest tests` (the whole suite), a build, `docker`, or `git push`, `merge`,
   `rebase`, `stash` or `reset`.
4. Commit with `git add <the exact paths the step names>` and then
   `git commit -m "<subject>" -m "<body>"`. Never `git add .` or `-A`, never `--no-verify`.
   The pre-commit hook runs ruff and three gates in about 2 s. If it refuses, stop and report
   its output.
5. If a count differs from the one the step states, stop and report the full output. Never
   edit a test to make a count match.
6. Do not add comments, docstrings, or tests beyond the text given. Do not reformat lines you
   were not told to change.

### P0 (session, before any leg)

- 0.1 `git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal" diff --stat 3b522d13 main -- scripts/replay_ledger.py scripts/score_ledger_output.py src/booksmart/episodes/ledger.py tests/scripts/test_replay_ledger.py tests/scripts/test_score_ledger_output.py tests/episodes/test_ledger.py tests/episodes/test_ledger_config.py tests/episodes/test_episode_runner.py tests/signals/test_episode_emission.py`
  -> verify: prints nothing. Anything printed means a find text may have moved; re-plan the
  affected step before dispatch.
- 0.2 `git -C "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal" worktree add -b ledger-filing "C:\Users\Tatenda Bwerinofa\Projects\booksmart-ledger-filing" <this plan's commit>`
  -> verify: `git -C WT log --oneline -1` shows the plan commit.
- 0.3 In `WT`: the test command on `RUN`, then on `REST` -> verify: `119 passed`, then
  `201 passed` (320 in all).
- 0.4 Free memory, `[math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1KB)`,
  at least 3,000 MB (premise 22 ran two full suites at 3,763 MB free); then the full suite in
  `WT` in the background, `PYTHONPATH=src python -m pytest tests -q`, waiting for it before
  leg 1 is dispatched (premise 32: load moves a leg's timings), and record its passed
  count as `N0` in STATUS. -> verify: `0 failed`. A failure here is pre-existing and is a STOP
  condition; report it before any leg.

### P1: replay arms and the C5 copy (Cline leg 1)

**Step 1.1 (red).** Edit `tests/scripts/test_replay_ledger.py`. Find the last lines of the file:

```python
def test_the_race_bets_the_side_the_ledger_files_for(episode_type, verdict, fade, expected):
    ledger = BiasLedger(GC, LedgerConfig(fade_promoted_break_accept=fade))
    assert R.bet_side(ledger, _event(episode_type, "LONG", verdict, T0)) == expected
```

Replace with the same three lines followed by:

```python


def _stored_row(transitions: str) -> dict[str, str]:
    """One ``pattern_episodes`` row as ``query`` returns it: every value a CSV string."""
    return {
        "episode_type": "LEVEL_RESOLUTION",
        "instrument": GC,
        "side": "LONG",
        "verdict": "PROMOTED",
        "level_price": "3400.0",
        "opened_at": "2026-09-01 11:55:00+00",
        "resolved_at": "2026-09-01 12:00:00+00",
        "session_bucket": "RTH",
        "instant_regime": "BALANCED",
        "confirmed_regime": "BALANCED",
        "transitions": transitions,
    }


def _serve(monkeypatch, row):
    def query(sql):
        selected = sql.split("FROM", 1)[0]
        assert "transitions" in selected, "EPISODES_SQL does not select transitions"
        return [row]

    monkeypatch.setattr(R, "query", query)


def test_a_stored_hold_reaches_the_ledger_with_its_phases(monkeypatch):
    stored = (
        '[["CONTESTED", "2026-09-01T11:55:00+00:00"], '
        '["RESOLVED_HOLD", "2026-09-01T12:00:00+00:00"]]'
    )
    _serve(monkeypatch, _stored_row(stored))
    (event,) = R.load_events()
    assert event.transitions == (
        ("CONTESTED", T0 - timedelta(minutes=5)),
        ("RESOLVED_HOLD", T0),
    )


def test_an_episode_stored_without_transitions_loads_with_none(monkeypatch):
    _serve(monkeypatch, _stored_row(""))
    (event,) = R.load_events()
    assert event.transitions == ()
```

Edit `tests/scripts/test_score_ledger_output.py`. Find:

```python
import sys
from datetime import datetime, timedelta, timezone
```

Replace with:

```python
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
```

Then append at the end of the file, after `assert got == flipped_got`:

```python


def _replay(name, events):
    transform, overrides = S.REGIMES[name]
    return S.replay_regime(events, transform, S.overridden(S.shipped_configs(), overrides))


def test_the_d581_arms_fade_a_promoted_break_accept_with_filing_on_and_off():
    events = [_event("BREAK_ACCEPT", "LONG", EpisodeVerdict.PROMOTED, T0)]
    weight = S.shipped_configs()["GC"].weight_for("BREAK_ACCEPT")
    (a,) = _replay("d581_a", events)
    (b,) = _replay("d581_b", events)
    assert (a.side, a.conviction) == ("SHORT", pytest.approx(weight)), "(a) files the fade"
    assert (b.side, b.conviction) == ("SHORT", 0.0), "(b) evaluates the fade, files nothing"


def test_the_fix_arm_files_absorption_and_a_held_level_against_their_side():
    minute = timedelta(seconds=60)
    held = replace(
        _event("LEVEL_RESOLUTION", "LONG", EpisodeVerdict.PROMOTED, T0 + minute),
        transitions=(("CONTESTED", T0), ("DEFENDED_ONCE", T0), ("RESOLVED_HOLD", T0 + minute)),
    )
    broken = replace(
        _event("LEVEL_RESOLUTION", "SHORT", EpisodeVerdict.PROMOTED, T0 + 2 * minute),
        transitions=(("CONTESTED", T0), ("RESOLVED_BREAK", T0 + 2 * minute)),
    )
    events = [
        _event("FLOW_ABSORPTION", "SHORT", EpisodeVerdict.PROMOTED, T0),
        held,
        broken,
        _event("FLOW_ABSORPTION", "LONG", EpisodeVerdict.INVALIDATED, T0 + 3 * minute),
    ]
    assert [a.side for a in _replay("d581_a", events)] == ["SHORT", "LONG", "SHORT", "LONG"]
    assert [a.side for a in _replay("d581_a_fix", events)] == ["LONG", "SHORT", "SHORT", "SHORT"]
```

-> verify: the test command on `SET2` prints `4 failed, 30 passed`, the four failing being
`test_a_stored_hold_reaches_the_ledger_with_its_phases`,
`test_an_episode_stored_without_transitions_loads_with_none`,
`test_the_d581_arms_fade_a_promoted_break_accept_with_filing_on_and_off` and
`test_the_fix_arm_files_absorption_and_a_held_level_against_their_side`.
Commit both files: subject `test(scripts): pin the d581 replay arms`, body
`The replay drops each episode's transitions, so a hold reads as a break.` and
`Pins the load and D581's arms (a) and (b) with and without the fix.`

**Step 1.2 (green).** Edit `scripts/replay_ledger.py`, four edits.

1. Find `import io` + newline + `import subprocess`. Replace with `import io`, `import json`,
   `import subprocess` on three lines.
2. Find (two lines):

   ```
              confirmed_regime
       FROM public.pattern_episodes
   ```

   Replace the first line with `           confirmed_regime, transitions` (same eleven-space
   indent); the `FROM` line stays.
3. Find:

   ```python
   def parse_stamp(raw: str) -> datetime:
       return datetime.fromisoformat(raw.replace(" ", "T"))
   ```

   Replace with:

   ```python
   def parse_stamp(raw: str) -> datetime:
       return datetime.fromisoformat(raw.replace(" ", "T"))


   def parse_transitions(raw: str) -> tuple[tuple[str, datetime], ...]:
       """The stored ``[[phase, iso], ...]``; a NULL column arrives as ``""``."""
       return tuple((phase, parse_stamp(at)) for phase, at in json.loads(raw)) if raw else ()
   ```
4. Find `                confirmed_regime=row["confirmed_regime"] or "",` (16 spaces). Replace
   with that line followed by `                transitions=parse_transitions(row["transitions"]),`
   (16 spaces).

Edit `scripts/score_ledger_output.py`, four edits.

1. Find:

   ```
   only its PROMOTED rows), ``la_half`` halves LOADING_AGGRESSIVE's weight. Run
   from the host:
   ```

   Replace with:

   ```
   only its PROMOTED rows), ``la_half`` halves LOADING_AGGRESSIVE's weight.
   ``d581_a`` and ``d581_b`` are D581's options (a) and (b), the fade on with
   BREAK_ACCEPT filing on and off; a ``_fix`` suffix also files FLOW_ABSORPTION
   and a held LEVEL_RESOLUTION on the opposite side. Run from the host:
   ```
2. Find:

   ```python
       return None if event.episode_type == "LOADING_AGGRESSIVE" else _flip_break_accept(event)


   LA_HALF = {"weight_loading_aggressive": 0.04}
   ```

   Replace with:

   ```python
       return None if event.episode_type == "LOADING_AGGRESSIVE" else _flip_break_accept(event)


   def _fix_filing(event: EpisodeEvent) -> EpisodeEvent:
       held = bool(event.transitions) and event.transitions[-1][0] == "RESOLVED_HOLD"
       if event.episode_type == "FLOW_ABSORPTION" or (
           event.episode_type == "LEVEL_RESOLUTION" and held
       ):
           return _flip(event)
       return event


   LA_HALF = {"weight_loading_aggressive": 0.04}
   FADE_ON = {"fade_promoted_break_accept": True}
   FADE_ON_FILING_OFF = {**FADE_ON, "file_break_accept": False}
   ```
3. Find `    "ba_flip_la_half": (_flip_break_accept, LA_HALF),` + newline + `}`. Replace with:

   ```python
       "ba_flip_la_half": (_flip_break_accept, LA_HALF),
       "d581_a": (lambda event: event, FADE_ON),
       "d581_a_fix": (_fix_filing, FADE_ON),
       "d581_b": (lambda event: event, FADE_ON_FILING_OFF),
       "d581_b_fix": (_fix_filing, FADE_ON_FILING_OFF),
   }
   ```
4. Find `            print(f"with-side, all emits: {with_side(scored)}")` (12 spaces). Replace
   with that line followed by:

   ```python
               for product in sorted({product_of(s.episode.instrument) for s in scored}):
                   subset = [s for s in scored if product_of(s.episode.instrument) == product]
                   print(f"with-side, {product}: {with_side(subset)}")
   ```

-> verify: the test command on `SET2` prints `34 passed`; then
`python -m ruff check --no-cache scripts/replay_ledger.py scripts/score_ledger_output.py tests/scripts`
prints `All checks passed!`. Commit the two scripts: subject
`feat(scripts): replay d581's arms with the filing fix`, body
`Loads transitions so a replayed hold is told from a break, adds D581's` and
`options (a) and (b) with and without the filing fix, and prints each` and
`with-side figure per product under the pooled one.`

**Step 1.3 (copy, C5).** Edit `scripts/score_ledger_output.py`, two edits.

1. Find `    print("the D565 fade is off in every regime; ba_flip_promoted reproduces it")`. Replace
   with the two lines:

   ```python
       print("each regime runs the D565 fade off and BREAK_ACCEPT filing on (D585) unless it")
       print("overrides one; the d581_* arms set both, and ba_flip_promoted reproduces the fade")
   ```
2. Find `def shipped_configs() -> dict[str, LedgerConfig]:`. Replace with that line followed by
   `    """Each profile's template with the fade off and filing on: not the live config (D585)."""`

-> verify: `SET2` `34 passed`; ruff as in 1.2 `All checks passed!`. Commit the script: subject
`docs(scripts): name both forced overrides in the scorer`, body
`D589's C5: the header named only the fade, so a reader took shipped for` and
`the live config.`

**Step 1.4 (session).** Read the leg's diff (`git -C WT log --stat main..`), rerun `SET2`
(`34 passed`), and log the leg in STATUS.

**Step 1.5 (session, the replay; needs `timescaledb` up, see OPEN).** Put these three scratch
files in the session scratchpad, not in any tree. They are the ones premises 27 and 31 ran.

`lf_replay_run.py`:

```python
"""Run TREE's score_ledger_output against the main tree's database. argv: TREE OUT."""

import contextlib
import sys
from pathlib import Path

MAIN = Path(r"C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal")
TREE, OUT = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
sys.path[:0] = [str(TREE / "src"), str(TREE)]
import scripts.replay_ledger as R  # noqa: E402

assert Path(R.__file__).resolve().parent.parent == TREE, R.__file__
R.ROOT = MAIN
import scripts.score_ledger_output as S  # noqa: E402

sys.argv = ["score_ledger_output.py", "--since", "2026-08-25", "--horizons", "15,60"]
with open(OUT, "w", encoding="utf-8") as out:
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        S.main()
```

`lf_replay_check.py`:

```python
"""Compare two score_ledger_output.py captures. Modes: parity MAIN WT, gate WT, p3 WT WT_P3."""

import re
import sys
from pathlib import Path

OLD = ["shipped", "ba_off", "ba_flip", "ba_flip_promoted", "la_off", "la_half",
       "ba_flip_la_off", "ba_flip_la_half"]


def parse(path):
    counts, lines, regime = {}, {}, None
    for raw in Path(path).read_text(encoding="utf-8", errors="replace").splitlines():
        if raw.startswith("episodes "):
            counts["_episodes"] = raw
            continue
        m = re.match(r"^(\S+)\s+anchors (\d+), conviction met (\d+), emit (\d+)$", raw)
        if m:
            counts[m[1]] = raw.split(None, 1)[1]
            continue
        m = re.match(r"^# (\S+), horizon (\d+) min:", raw)
        if m:
            regime = (m[1], int(m[2]))
            continue
        m = re.match(r"^with-side, (all emits|GC|ES|NQ): (.*)$", raw)
        if m and regime:
            lines[(*regime, m[1])] = m[2]
    return counts, lines


def mean(text):
    return float(text.split(" T3")[0])


mode = sys.argv[1]
if mode == "parity":
    (c1, l1), (c2, l2) = parse(sys.argv[2]), parse(sys.argv[3])
    bad = [n for n in [*OLD, "_episodes"] if c1.get(n) != c2.get(n)]
    bad += [k for k in l1 if k[0] in OLD and k[2] == "all emits" and l1[k] != l2.get(k)]
    print(f"{c1.get('_episodes')} | {c2.get('_episodes')}")
    print("PARITY: PASS" if not bad and all(n in c1 for n in OLD) else f"PARITY: FAIL {bad}")
elif mode == "gate":
    counts, lines = parse(sys.argv[2])
    for name in ("d581_a", "d581_a_fix", "d581_b", "d581_b_fix"):
        print(f"{name:12} {counts.get(name)}")
        for scope in ("all emits", "GC", "ES", "NQ"):
            print(f"    60 min {scope:9} {lines.get((name, 60, scope))}")
    a, fix = lines[("d581_a", 60, "all emits")], lines[("d581_a_fix", 60, "all emits")]
    print(f"P3 GATE: {'IN' if mean(fix) >= mean(a) else 'OUT'} (fix {mean(fix):+.2f} vs a {mean(a):+.2f})")
elif mode == "p3":
    (c1, before), (c2, after) = parse(sys.argv[2]), parse(sys.argv[3])
    want, got = before[("d581_a_fix", 60, "all emits")], after.get(("d581_a", 60, "all emits"))
    print(f"pre-P3 d581_a_fix: {want}\npost-P3 d581_a:    {got}")
    print(f"{c1.get('_episodes')} | {c2.get('_episodes')}")
    same = want == got and c1.get("_episodes") == c2.get("_episodes")
    print("BRIDGE: PASS" if same else "BRIDGE: FAIL")
```

Then, with the market closed (no episode lands between the runs; the `episodes` line checks it):

```
python <scratch>\lf_replay_run.py "C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal" <scratch>\lf-main.txt
python <scratch>\lf_replay_run.py "C:\Users\Tatenda Bwerinofa\Projects\booksmart-ledger-filing" <scratch>\lf-wt.txt
python <scratch>\lf_replay_check.py parity <scratch>\lf-main.txt <scratch>\lf-wt.txt
python <scratch>\lf_replay_check.py gate <scratch>\lf-wt.txt
```

-> verify: `PARITY: PASS` (check 6; a FAIL whose only difference is the `episodes` line means
an episode landed between runs, so rerun both back to back); the `gate` mode prints the four
arms' counts, the pooled and per-product 60-minute lines, and `P3 GATE: IN` or `OUT` (check 5).
Copy the `gate` output and the `P3 GATE` line into STATUS DECIDED with the stamp, keep both
captures, and commit the plan. `d581_a`'s 60-minute pooled line should land near D589's
`-0.01 T3 (z -0.1) on 530`; it will not match to the digit (Working notes).

### P2: `file_break_accept` on by default (Cline leg 2)

Before dispatch the session allocates `D<A>` in `docs/work-inventory.md` and writes the number
into the brief in place of `D<A>`.

**Step 2.1 (red).** Edit `tests/episodes/test_ledger.py`, seven edits. Four renames, each also
setting the config:

| find | replace with |
|---|---|
| `def test_break_accept_files_nothing_by_default():` and, three lines below it, `    ledger = BiasLedger("GCZ6")` | `def test_break_accept_files_nothing_when_filing_is_off():` and `    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))` (the two docstring lines between stay) |
| `def test_break_accept_cannot_confirm_an_emission_by_default():` + newline + `    ledger = BiasLedger("GCZ6")` | `def test_break_accept_cannot_confirm_an_emission_when_filing_is_off():` + newline + `    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))` |
| `def test_an_invalidated_break_accept_files_nothing_by_default():` + newline + `    ledger = BiasLedger("GCZ6")` | `def test_an_invalidated_break_accept_files_nothing_when_filing_is_off():` + newline + `    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))` |
| `def test_an_invalidated_break_accept_no_longer_vetoes_by_default():` | `def test_an_invalidated_break_accept_does_not_veto_when_filing_is_off():` |

Three config-only edits:

| find | replace with |
|---|---|
| `def test_no_other_episode_type_is_silenced(episode_type):` + newline + `    ledger = BiasLedger("GCZ6")` | same first line + newline + `    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))` |
| `    minute, so conviction would fail for a reason that is not the veto."""` + newline + `    ledger = BiasLedger("GCZ6")` | same first line + newline + `    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))` |
| `    seam; the score is not.` + newline + `    """` + newline + `    ledger = BiasLedger("GCZ6")` | the same two lines + newline + `    ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))` |

Edit `tests/episodes/test_ledger_config.py`. Find the three functions
`test_break_accept_filing_defaults_off`, `test_the_template_can_turn_break_accept_filing_on` and
`test_a_template_that_omits_the_filing_key_keeps_filing_off` (they are consecutive) and replace
them with:

```python
def test_break_accept_filing_defaults_on():
    assert load_episodes_config(None).file_break_accept is True


def test_the_template_can_turn_break_accept_filing_off(tmp_path):
    path = tmp_path / "filing-off.yaml"
    path.write_text(
        "episodes:\n  file_break_accept: false\n  conviction_threshold: 0.75\n",
        encoding="utf-8",
    )
    config = load_episodes_config(load_template(path))
    assert config.file_break_accept is False
    assert config.conviction_threshold == 0.75


def test_a_template_that_omits_the_filing_key_keeps_filing_on(tmp_path):
    path = tmp_path / "filing-unset.yaml"
    path.write_text("episodes:\n  conviction_threshold: 0.75\n", encoding="utf-8")
    config = load_episodes_config(load_template(path))
    assert config.file_break_accept is True
    assert config.conviction_threshold == 0.75
```

Edit `tests/episodes/test_episode_runner.py`, two edits in
`test_a_promoted_break_accept_is_silenced_on_the_shipped_default`.

1. Find:

   ```python
   async def test_a_promoted_break_accept_is_silenced_on_the_shipped_default():
       """The runner seam on the config production actually runs, which no other arm reaches.

       The ledger is built inline rather than through ``_arming_runner`` because
       that helper forces filing on, so the flag has to be visible at the call site
       to be read as the shipped default at all.
       """
   ```

   Replace with:

   ```python
   async def test_a_promoted_break_accept_arms_the_faded_case_on_the_shipped_default():
       """The runner seam on the config production runs, which no other arm reaches.

       The ledger is built inline rather than through ``_arming_runner`` because
       that helper passes filing explicitly, so the shipped default has to reach
       the call site untouched to be what this reads.
       """
   ```
2. Find:

   ```python
       assert spy.seen == [], (
           "the episode filed nothing, so there was no conviction to arm on; "
           f"armed {[a.decision.side for a in spy.seen]!r}"
       )
   ```

   Replace with:

   ```python
       assert [a.decision.side for a in spy.seen] == ["SHORT"], (
           "a LONG promotion files its 0.10 into the SHORT case on the shipped default, "
           f"over the 0.04 threshold, so SHORT arms; armed {[a.decision.side for a in spy.seen]!r}"
       )
   ```

-> verify: `RUN` prints `1 failed, 118 passed` and `REST` prints `2 failed, 203 passed`, the three being
`test_ledger_config.py::test_break_accept_filing_defaults_on`,
`test_ledger_config.py::test_a_template_that_omits_the_filing_key_keeps_filing_on` and
`test_episode_runner.py::test_a_promoted_break_accept_arms_the_faded_case_on_the_shipped_default`.
Commit the three test files: subject `test(episodes): pin break-accept filing on by default`,
body `D581 (a): the default goes back on. The guard tests now set filing off` and
`explicitly, so they keep pinning the guard the default no longer reaches.`

**Step 2.2 (green).** Edit `src/booksmart/episodes/ledger.py`. Find:

```python
    # BREAK_ACCEPT files nothing while this is off (D581): no conviction and no
    # confirmation. R6 turns it back on per product if its screen passes (D582).
    file_break_accept: bool = False
```

Replace with:

```python
    # BREAK_ACCEPT files nothing while this is off (D581): no conviction and no
    # confirmation. On by default again (D<A>); a template may turn it off (D582).
    file_break_accept: bool = True
```

-> verify: `RUN` `119 passed`, `REST` `205 passed`; `python -m ruff check --no-cache src/booksmart/episodes/ledger.py`
`All checks passed!`. Commit the one file: subject
`feat(episodes): file break-accept in the ledger again`, body
`D581 option (a), ruled by the operator on 2026-09-26 (D<A>): a promoted` and
`BREAK_ACCEPT files its weight into the faded case and can confirm it again.`

**Step 2.3 (copy).** Four comment edits that describe the old default.

1. `tests/episodes/test_episode_runner.py`, in `_arming_runner`'s docstring. Find:

   ```
       ``file_break_accept`` is forced ON here and production has it OFF (D581), so
       every BREAK_ACCEPT arm reached through this helper describes the R6 override
       rather than the shipped default. The default is covered separately, by
       ``test_a_promoted_break_accept_is_silenced_on_the_shipped_default``.
   ```

   Replace with:

   ```
       ``file_break_accept`` is passed explicitly so the BREAK_ACCEPT arms reached
       through this helper keep filing if a template turns it off (D582). The
       shipped default is covered separately, by
       ``test_a_promoted_break_accept_arms_the_faded_case_on_the_shipped_default``.
   ```
2. `tests/scripts/test_replay_ledger.py`. Find:

   ```
       Files BREAK_ACCEPT, which the shipped default no longer does (D581), because
       the SHORT figure below is the D565 fade: a LONG promotion carrying its weight
       to the opposite case. Left on the default this pins 0.05 and stops covering
       the fade at all.
   ```

   Replace with:

   ```
       Files BREAK_ACCEPT explicitly, because the SHORT figure below is the D565
       fade: a LONG promotion carrying its weight to the opposite case. Under a
       template that turns filing off (D582) this would pin 0.05 and stop covering
       the fade at all.
   ```
3. `tests/signals/test_episode_emission.py`. Find:

   ```
       # Files BREAK_ACCEPT, off by default since D581. The fade is the subject
       # here: the LONG promotion below has to reach the SHORT case to confirm it.
   ```

   Replace with:

   ```
       # Files BREAK_ACCEPT explicitly, in case a template turns it off (D582). The
       # fade is the subject: the LONG promotion below has to reach the SHORT case.
   ```
4. `tests/scripts/test_score_ledger_output.py`. Find:

   ```
       # Filing is forced on because the subject IS a filed BREAK_ACCEPT. On the
       # shipped default (D581) the type files nothing and both routes go empty.
   ```

   Replace with:

   ```
       # Filing is passed explicitly because the subject IS a filed BREAK_ACCEPT;
       # with it off (D581) the type files nothing and both routes go empty.
   ```

-> verify: `RUN` `119 passed`, `REST` `205 passed`. Commit the four files: subject
`docs(episodes): restate the break-accept default in tests`, body
`Four comments described filing as off by default.`

**Step 2.4 (session).** Diff read, `SET6` `324 passed` (119 and 205), mutants M1 to M4 of Step 4, STATUS.

### P3: the filing-direction fix (Cline legs 3 and 4; only on `P3 GATE: IN`)

Before dispatch the session allocates `D<F>` and writes it into both briefs.

**Step 3.1 (cleanup, leg 3).** Edit `scripts/score_ledger_output.py`, three edits: delete the
`_fix_filing` function with the two blank lines after it; delete the two lines
`    "d581_a_fix": (_fix_filing, FADE_ON),` and `    "d581_b_fix": (_fix_filing, FADE_ON_FILING_OFF),`;
and in the module docstring find

```
BREAK_ACCEPT filing on and off; a ``_fix`` suffix also files FLOW_ABSORPTION
and a held LEVEL_RESOLUTION on the opposite side. Run from the host:
```

and replace it with `BREAK_ACCEPT filing on and off. Run from the host:`. Edit
`tests/scripts/test_score_ledger_output.py`: delete the whole function
`test_the_fix_arm_files_absorption_and_a_held_level_against_their_side` with the two blank
lines before it, and delete the line `from dataclasses import replace`, which nothing else
uses. -> verify: `RUN` `119 passed`, `REST` `204 passed`; `python -m ruff check --no-cache scripts/score_ledger_output.py tests/scripts`
`All checks passed!`. Commit both: subject `refactor(scripts): drop the filing-fix replay arms`,
body `The ledger files both types this way from the next commit, so the` and
`transform would flip them back.`

**Step 3.2 (red, leg 3).** Edit `tests/episodes/test_ledger.py`.

1. Find `from __future__ import annotations` + blank line + `from datetime import datetime, timedelta, timezone`.
   Replace with the same, with `from dataclasses import replace` inserted as its own line
   directly above the `from datetime` line.
2. In `test_contributions_accumulate_additively`, find

   ```python
       ledger.observe(_event(episode_type="FLOW_ABSORPTION"))  # +0.08
       ledger.observe(  # -0.04, half of FLOW_ABSORPTION's 0.08
           _event(episode_type="FLOW_ABSORPTION", verdict=EpisodeVerdict.INVALIDATED)
       )
   ```

   Replace with:

   ```python
       ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION"))  # +0.08
       ledger.observe(  # -0.04, half of FLOW_ABSORPTION's 0.08
           _event("SHORT", episode_type="FLOW_ABSORPTION", verdict=EpisodeVerdict.INVALIDATED)
       )
   ```
3. Find (end of `_reach_048` and the whole worked-example test):

   ```python
       ledger.observe(_event(episode_type="FLOW_ABSORPTION"))


   def test_the_changelog_reproduces_the_worked_examples_arithmetic():
       ledger = BiasLedger("GCZ6")
       _reach_048(ledger)
       assert ledger.changelog("LONG", T0).startswith("long case 0.48, up from 0.00: ")

       ledger.observe(_event(episode_type="STOP_RUN_RECLAIM"))
       ledger.observe(_event(episode_type="FLOW_ABSORPTION"))
       ledger.observe(
           _event(episode_type="FLOW_ABSORPTION", verdict=EpisodeVerdict.INVALIDATED)
       )
       assert ledger.changelog("LONG", T0) == (
           "long case 0.62, up from 0.48: "
           "STOP_RUN_RECLAIM PROMOTED at 3400 (+0.10), "
           "FLOW_ABSORPTION PROMOTED at 3400 (+0.08), "
           "FLOW_ABSORPTION INVALIDATED at 3400 (-0.04)"
       )
   ```

   Replace with:

   ```python
       ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION"))


   def test_the_changelog_reproduces_the_worked_examples_arithmetic():
       ledger = BiasLedger("GCZ6")
       _reach_048(ledger)
       assert ledger.changelog("LONG", T0).startswith("long case 0.48, up from 0.00: ")

       ledger.observe(_event(episode_type="STOP_RUN_RECLAIM"))
       ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION"))
       ledger.observe(
           _event("SHORT", episode_type="FLOW_ABSORPTION", verdict=EpisodeVerdict.INVALIDATED)
       )
       assert ledger.changelog("LONG", T0) == (
           "long case 0.62, up from 0.48: "
           "STOP_RUN_RECLAIM PROMOTED at 3400 (+0.10), "
           "FLOW_ABSORPTION PROMOTED (SHORT, counted for LONG) at 3400 (+0.08), "
           "FLOW_ABSORPTION INVALIDATED (SHORT, counted for LONG) at 3400 (-0.04)"
       )
   ```
4. In `test_a_reported_contribution_is_not_listed_twice`, find
   `    ledger.observe(_event(episode_type="FLOW_ABSORPTION"))` + newline +
   `    line = ledger.changelog("LONG", T0)`. Replace the first line with
   `    ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION"))`.
5. In `test_a_contradiction_from_the_future_still_blocks_a_confirmation`, find
   `        _event(` + newline + `            episode_type="FLOW_ABSORPTION",` + newline +
   `            verdict=EpisodeVerdict.INVALIDATED,`. Insert the line `            "SHORT",` between
   `        _event(` and the `episode_type` line.
6. Find `    _stack(ledger, 7)  # STOP_RUN_RECLAIM x7, all at T0` + newline +
   `    later = T0 + timedelta(seconds=60)` + newline +
   `    ledger.observe(_event(episode_type="FLOW_ABSORPTION", resolved_at=later))`. Replace the
   third line with
   `    ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION", resolved_at=later))`.
7. Find:

   ```python
       later = T0 + HALF_LIFE
       ledger.observe(_event(episode_type="FLOW_ABSORPTION", resolved_at=later))
       line = ledger.changelog("LONG", later)

       assert "FLOW_ABSORPTION PROMOTED at 3400 (+0.08)" in line
   ```

   Replace with:

   ```python
       later = T0 + HALF_LIFE
       ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION", resolved_at=later))
       line = ledger.changelog("LONG", later)

       assert "FLOW_ABSORPTION PROMOTED (SHORT, counted for LONG) at 3400 (+0.08)" in line
   ```
8. Find the parametrize list and name of `test_no_other_promoted_episode_is_faded`:

   ```python
   @pytest.mark.parametrize(
       "episode_type",
       [
           "FLOW_ABSORPTION",
           "LOADING_AGGRESSIVE",
           "LOADING_PASSIVE",
           "LEVEL_RESOLUTION",
           "STOP_RUN_RECLAIM",
       ],
   )
   def test_no_other_promoted_episode_is_faded(episode_type):
   ```

   Replace with the same list without the `"FLOW_ABSORPTION",` line, and the name
   `def test_the_other_promoted_types_file_on_their_own_side(episode_type):`. The body stays.
   (A second identical parametrize list sits above `test_no_other_episode_type_is_silenced`;
   anchor on the function name that follows.)
9. Find (the function name makes it unique; the three body lines also occur in the test
   of item 8):

   ```python
   def test_no_other_episode_type_is_silenced(episode_type):
       ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))
       ledger.observe(_event("LONG", episode_type=episode_type))
       assert ledger.score("LONG", T0) == pytest.approx(ledger.config.weight_for(episode_type))
       assert ledger.score("SHORT", T0) == 0.0
   ```

   Replace with:

   ```python
   def test_no_other_episode_type_is_silenced(episode_type):
       ledger = BiasLedger("GCZ6", LedgerConfig(file_break_accept=False))
       ledger.observe(_event("LONG", episode_type=episode_type))
       filed = ledger.score("LONG", T0) + ledger.score("SHORT", T0)
       assert filed == pytest.approx(ledger.config.weight_for(episode_type))
   ```
10. Append at the end of the file, after
    `    assert "BREAK_ACCEPT" not in line, f"a silenced episode reached the log: {line!r}"`:

    ```python


    # --- D<F>: absorption and a held level file for the side they argue for ---


    def _level(side: str, last_phase: str, *, resolved_at: datetime = T0) -> EpisodeEvent:
        """A LEVEL_RESOLUTION whose phase history ends in ``last_phase``."""
        return replace(
            _event(side, episode_type="LEVEL_RESOLUTION", resolved_at=resolved_at),
            transitions=(
                ("CONTESTED", resolved_at - timedelta(minutes=5)),
                ("DEFENDED_ONCE", resolved_at - timedelta(minutes=2)),
                (last_phase, resolved_at),
            ),
        )


    @pytest.mark.parametrize(("side", "opposite"), [("LONG", "SHORT"), ("SHORT", "LONG")])
    def test_a_promoted_absorption_files_for_the_side_the_aggressor_ran_into(side, opposite):
        ledger = BiasLedger("GCZ6")
        ledger.observe(_event(side, episode_type="FLOW_ABSORPTION"))
        assert ledger.score(opposite, T0) == pytest.approx(0.08), (
            f"a {side} aggressor absorbed is evidence for {opposite}"
        )
        assert ledger.score(side, T0) == 0.0


    def test_an_invalidated_absorption_counts_against_the_absorbed_side():
        ledger = BiasLedger("GCZ6")
        ledger.observe(_event("SHORT"))
        ledger.observe(
            _event("LONG", episode_type="FLOW_ABSORPTION", verdict=EpisodeVerdict.INVALIDATED)
        )
        assert ledger.score("SHORT", T0) == pytest.approx(0.06), (
            "a LONG aggressor that was not absorbed takes 0.04 off the SHORT case"
        )
        assert ledger.score("LONG", T0) == 0.0


    @pytest.mark.parametrize(("side", "opposite"), [("LONG", "SHORT"), ("SHORT", "LONG")])
    def test_a_held_level_files_against_the_trend_it_held_against(side, opposite):
        ledger = BiasLedger("GCZ6")
        ledger.observe(_level(side, "RESOLVED_HOLD"))
        assert ledger.score(opposite, T0) == pytest.approx(0.08), (
            f"a level that held against a {side} trend is evidence for {opposite}"
        )
        assert ledger.score(side, T0) == 0.0


    def test_a_broken_level_still_files_with_the_trend():
        """A CONTROL: it passes before and after the fix, and guards the hold test
        against a fix that flips every LEVEL_RESOLUTION."""
        ledger = BiasLedger("GCZ6")
        ledger.observe(_level("LONG", "RESOLVED_BREAK"))
        assert ledger.score("LONG", T0) == pytest.approx(0.08)
        assert ledger.score("SHORT", T0) == 0.0


    def test_a_held_level_confirms_the_case_it_files_into():
        """Six at 0.10 decay to 0.586 over the minute; the hold's 0.08 lifts it to 0.666."""
        ledger = BiasLedger("GCZ6")
        _stack(ledger, 6, side="SHORT")
        later = T0 + timedelta(seconds=60)
        ledger.observe(_level("LONG", "RESOLVED_HOLD", resolved_at=later))
        decision = ledger.emission_check("SHORT", later, enabled=True)
        assert decision.emit, f"a held LONG-trend level should confirm SHORT: {decision.reason}"
        assert decision.fresh_confirmation.episode_type == "LEVEL_RESOLUTION"
        assert decision.fresh_confirmation.side == "LONG"
    ```

Edit `tests/episodes/test_episode_runner.py`, two edits, type only:
find `                _episode_at("FLOW_ABSORPTION", EpisodeVerdict.PROMOTED, late),` and replace
`FLOW_ABSORPTION` with `LOADING_AGGRESSIVE`; find
`                _episode_at("FLOW_ABSORPTION", EpisodeVerdict.PROMOTED, at, side="SHORT"),` and
replace `FLOW_ABSORPTION` with `LOADING_AGGRESSIVE`.

Edit `tests/scripts/test_replay_ledger.py`, two edits: find
`        _event("FLOW_ABSORPTION", "LONG", EpisodeVerdict.PROMOTED, T0),` and replace
`FLOW_ABSORPTION` with `LOADING_AGGRESSIVE`; find
`        ("FLOW_ABSORPTION", EpisodeVerdict.PROMOTED, True, "LONG"),` and replace it with the
two lines `        ("FLOW_ABSORPTION", EpisodeVerdict.PROMOTED, True, "SHORT"),` and
`        ("LOADING_AGGRESSIVE", EpisodeVerdict.PROMOTED, True, "LONG"),`.

Edit `tests/signals/test_episode_emission.py`: append at the end of the file, after
`    assert payload["confirming_side"] == "LONG"` (the last line of
`test_the_payload_names_the_side_that_confirmed`):

```python


def test_a_promoted_absorption_arms_the_side_the_aggressor_ran_into():
    """Six at 0.10 decay to 0.586 over the minute; the absorption's 0.08 lifts it to 0.666."""
    ledger = BiasLedger("GCZ6")
    for _ in range(6):
        ledger.observe(_event("LONG", resolved_at=T0))
    later = T0 + timedelta(seconds=60)
    ledger.observe(_event("SHORT", episode_type="FLOW_ABSORPTION", resolved_at=later))
    decision = ledger.emission_check("LONG", later, enabled=True)
    assert decision.emit, f"a SHORT aggressor absorbed should confirm LONG: {decision.reason}"
    payload = EpisodeEmitter("GCZ6").build(decision).to_signal()
    assert payload["signal_type"] == "LONG"
    assert payload["confirming_side"] == "SHORT"
```

-> verify: `RUN` prints `119 passed` and `REST` prints `14 failed, 198 passed`, the fourteen
being, in `test_ledger.py`:
`test_contributions_accumulate_additively`,
`test_the_changelog_reproduces_the_worked_examples_arithmetic`,
`test_a_reported_contribution_is_not_listed_twice`,
`test_a_contradiction_from_the_future_still_blocks_a_confirmation`,
`test_the_confirmation_named_is_the_freshest_one`,
`test_the_changelog_names_the_decay_that_moved_the_case`,
`test_a_promoted_absorption_files_for_the_side_the_aggressor_ran_into[LONG-SHORT]` and
`[SHORT-LONG]`, `test_an_invalidated_absorption_counts_against_the_absorbed_side`,
`test_a_held_level_files_against_the_trend_it_held_against[LONG-SHORT]` and `[SHORT-LONG]`,
`test_a_held_level_confirms_the_case_it_files_into`; in `test_replay_ledger.py`
`test_the_race_bets_the_side_the_ledger_files_for[FLOW_ABSORPTION-PROMOTED-True-SHORT]`; in
`test_episode_emission.py` `test_a_promoted_absorption_arms_the_side_the_aggressor_ran_into`.
`test_a_broken_level_still_files_with_the_trend` passes here: it is the declared control.
Commit the four test files: subject `test(episodes): pin the absorption and hold filing side`,
body `An absorbed aggressor and a level that held argue for the other side;` and
`the ledger files both on the side they record (tower-autodesk 2.11 row 19).`

**Step 3.3 (green, leg 4).** Edit `src/booksmart/episodes/ledger.py`, two edits.

1. Find:

   ```python
   _FUTURE_TOLERANCE_S = 2.0


   @dataclass(frozen=True)
   ```

   Replace with:

   ```python
   _FUTURE_TOLERANCE_S = 2.0


   def _argues_for_the_other_side(event: EpisodeEvent) -> bool:
       """Absorption and a held level argue against the side they record (D<F>).

       FLOW_ABSORPTION records the aggressor, and a LEVEL_RESOLUTION that held
       records the trend it held against.
       """
       if event.episode_type == "FLOW_ABSORPTION":
           return True
       return (
           event.episode_type == "LEVEL_RESOLUTION"
           and bool(event.transitions)
           and event.transitions[-1][0] == "RESOLVED_HOLD"
       )


   @dataclass(frozen=True)
   ```
2. Find:

   ```python
           """The case ``observe`` files this episode against."""
           if (
               self.config.fade_promoted_break_accept
               and event.episode_type == "BREAK_ACCEPT"
               and event.verdict is EpisodeVerdict.PROMOTED
           ):
               return {"LONG": "SHORT", "SHORT": "LONG"}.get(event.side, event.side)
           return event.side
   ```

   Replace with:

   ```python
           """The case ``observe`` files this episode against."""
           faded_break = (
               self.config.fade_promoted_break_accept
               and event.episode_type == "BREAK_ACCEPT"
               and event.verdict is EpisodeVerdict.PROMOTED
           )
           if faded_break or _argues_for_the_other_side(event):
               return {"LONG": "SHORT", "SHORT": "LONG"}.get(event.side, event.side)
           return event.side
   ```

Edit `scripts/replay_ledger.py`. Find:

```python
        print("PROMOTED BREAK_ACCEPT is raced on the OPPOSITE side too, where it files")
```

Replace with that line followed by, at four spaces (outside the `if`):

```python
    print("FLOW_ABSORPTION and a held LEVEL_RESOLUTION file on the OPPOSITE side too (D<F>)")
```

-> verify: `RUN` `119 passed`, `REST` `212 passed`; `python -m ruff check --no-cache src/booksmart/episodes/ledger.py scripts/replay_ledger.py`
`All checks passed!`. Commit the two files: subject
`fix(episodes): file absorption and holds for their side`, body
`A FLOW_ABSORPTION records the aggressor that was absorbed and a held` and
`LEVEL_RESOLUTION the trend it stopped, so both now file into the other` and
`case (D<F>). The episode keeps its side; only the case moves.`

**Step 3.4 (session).** Diff read; `SET6` `331 passed` (119 and 212); mutants M5 to M9 and M11; then the
bridge (check 7):

```
python <scratch>\lf_replay_run.py "C:\Users\Tatenda Bwerinofa\Projects\booksmart-ledger-filing" <scratch>\lf-wt-p3.txt
python <scratch>\lf_replay_check.py p3 <scratch>\lf-wt.txt <scratch>\lf-wt-p3.txt
```

-> verify: `BRIDGE: PASS`.

### Step 4: mutation table (session, after the green commits, on a clean tree)

For each row: make the change by hand in `WT`, run `SET6`, confirm every named test is among the
FAILED lines, then `git -C WT checkout -- <file>` and confirm `git -C WT status --short` is
empty. Each row was run on the staged tree (premise 26), and these are the tests that failed
there. The trader seam is the armed side and the emitted payload, so every row that touches
direction names a runner or emission test where one exists.

| # | file | change | killed by (among others) |
|---|---|---|---|
| M1 | `ledger.py` | `file_break_accept: bool = True` back to `False` | `test_a_promoted_break_accept_arms_the_faded_case_on_the_shipped_default`, `test_break_accept_filing_defaults_on`, `test_a_template_that_omits_the_filing_key_keeps_filing_on` |
| M2 | `ledger.py` | `_signed_weight`'s `if event.episode_type == "BREAK_ACCEPT" and not self.config.file_break_accept:` becomes `if False:` | the four `_when_filing_is_off` tests, `test_a_silenced_break_accept_never_reaches_the_changelog`, `test_the_d581_arms_fade_a_promoted_break_accept_with_filing_on_and_off` |
| M3 | `ledger.py` | the same guard with `not` removed | 26 tests, among them `test_a_promoted_break_accept_arms_the_faded_case_on_the_shipped_default` and `test_the_payload_names_the_side_that_confirmed` |
| M4 | `ledger.py` | `fade_promoted_break_accept: bool = True` to `False` | 15 tests, among them `test_a_promoted_break_accept_arms_the_faded_case_on_the_shipped_default` and `test_the_payload_names_the_side_that_confirmed` |
| M5 | `ledger.py` | delete `if event.episode_type == "FLOW_ABSORPTION":` and its `return True` | `test_a_promoted_absorption_arms_the_side_the_aggressor_ran_into` (emission), both `..._aggressor_ran_into` params, the race `[FLOW_ABSORPTION-PROMOTED-True-SHORT]` |
| M6 | `ledger.py` | `and event.transitions[-1][0] == "RESOLVED_HOLD"` becomes `and False` | both `test_a_held_level_files_against_the_trend_it_held_against` params, `test_a_held_level_confirms_the_case_it_files_into` |
| M7 | `ledger.py` | delete the `bool(event.transitions)` and `RESOLVED_HOLD` lines, so every LEVEL_RESOLUTION flips | `test_a_broken_level_still_files_with_the_trend`, `test_the_other_promoted_types_file_on_their_own_side[LEVEL_RESOLUTION]` |
| M8 | `ledger.py` | `transitions[-1]` becomes `transitions[0]` | both hold params, `test_a_held_level_confirms_the_case_it_files_into` |
| M9 | `ledger.py` | the absorption `return True` becomes `return event.verdict is EpisodeVerdict.PROMOTED` | `test_an_invalidated_absorption_counts_against_the_absorbed_side`, `test_contributions_accumulate_additively` |
| M11 | `replay_ledger.py` | delete the `transitions=parse_transitions(row["transitions"]),` line | `test_a_stored_hold_reaches_the_ledger_with_its_phases` |

M5 to M9 exist only after P3; M11 exists from P1. Without P3, the rows to run are M1 to M4 plus M11. (M10, a
`_fix_filing` without its hold clause, was dropped: it mutates research code that P3 deletes.)

### Step 5: final gates (session)

- 5.1 Memory check as in 0.4, then `PYTHONPATH=src python -m pytest tests -q` in `WT`
  -> verify: `0 failed`, passed = `N0 + 11` with P3 or `N0 + 4` without (check 2).
- 5.2 `python -m ruff check --no-cache src scripts tests` in `WT` -> `All checks passed!`.
- 5.3 `git -C WT diff --stat main...ledger-filing` names only the nine files of check 8.
- 5.4 `python scripts/vale_changed.py` over this plan's changes (tier C) -> no new alerts.
- 5.5 Record: `D<A>` and `D<F>` rows in `docs/work-inventory.md`, each with the replay figures
  from STATUS and the ruled-out causes (for `D<F>`: row 19's two-fixture estimate, refuted by
  premise 23; flipping in the detectors, rejected in decision 9); and one line on D589's row
  that C5 closed with P1's `docs(scripts)` commit sha. Commit path-scoped.
- 5.6 Hand the branch to the batch review with rows 2 and 7 (decision 16).

## Risks and escalation

- **High-risk surface: the signal and emission path.** P2 and P3 change which case an episode
  files into and so which side the gate arms and emits. Steps 2.4, 3.4 and 4 carry the
  mutation routine for that reason, and the batch review is required (decision 16).
- **P2 makes the system more active.** D589 recorded option (a) at 595 gate emits over
  2026-08-25 to 09-22 against 324 shipped, 60 minutes with-side `-0.01 T3 (z -0.1)`. That is
  a recorded figure, not re-measured here, and Step 1.5's `d581_a` line is its re-measurement.
  The operator ruled (a) on 2026-09-26 knowing this; the per-session cap downstream still
  bounds what reaches Telegram.
- **The replay cannot run while the stack is down** (premise 28), so P3 cannot be decided.
  P1 and P2 do not depend on it. If the stack is not up in time, the branch goes to review and
  deploy with P1 and P2 only, and P3 waits for the next replay; that is check 5's "no" path in
  effect, and it goes back to the operator with the reason.
- **The implementer may be unavailable.** `tasks/plan-bbo-sampling-2026-09-22.md:10` records a
  leg stopped at 20:10Z on 2026-09-26 by Cline's daily free limit for DeepSeek V4.1 Flash,
  "Try again in 22h 6m", about 18:17Z on 2026-09-27. Not re-measured by this run. If it holds,
  four legs, the session checks, a review and a deploy have to fit between about 18:17Z and the
  22:00Z reopen. No fallback route is ruled (`AGENTS.md`); a refused leg waits or goes back to
  the operator, and the decision to implement in-session instead is the operator's.
- **Two sessions and three worktrees.** Rows 2 and 7 run in their own worktrees in parallel.
  Premise 29 shows `main` untouched on the nine files as of `ed356e52`; Step 0.1 re-checks at
  dispatch. A merge conflict on any of the nine files is a stop.
- **What takes effect when.** Everything here is image code: `src/` and `scripts/` ship on the
  next rebuild and nothing changes before it. No `config/` or `skills/` edit, so nothing goes
  live on a mount.
- **Memory.** The full suite needs about 5.5 minutes and ran at 3,763 MB free (premise 22).
  Step 0.4's check comes first; below 3,000 MB, wait rather than start it beside another
  suite.
- **Cline's 30 s cap.** All six test files in one command reached 28.7 s wall under load
  (premise 32), so the legs run `RUN` and `REST` separately, 11 to 19 s each; the hook is about
  2 s. If host load rises further (a full suite or a build running beside a leg), `REST` can
  approach the cap too. The session doesn't start a full suite while a leg runs, and a leg that
  reports a timeout on a named command is re-run once the host is quiet, not split further by
  the leg.

## Working notes

Line citations resolve against `3b522d13`.

- `LedgerConfig.file_break_accept: bool = False` at `src/booksmart/episodes/ledger.py:99`, comment
  at `:97-98`; `fade_promoted_break_accept: bool = True` at `:95`. The guard is
  `_signed_weight` `:551-552`. `filing_side` is `:346-354`, read by `observe` at `:361` and by
  both replays (`scripts/replay_ledger.py:186`, `scripts/score_ledger_output.py:131`).
- `shipped_configs()` at `scripts/score_ledger_output.py:92-103` forces fade OFF and filing ON
  (D585). The C5 print is `:213`. `REGIMES` is `:80-89`, typed `dict[str, tuple[Transform,
  dict[str, float]]]`; `overridden` at `:106-107` is `replace(config, **overrides)`, so a bool
  override works at runtime.
- 🔑 **`scripts/replay_ledger.py:45-54` selects no `transitions` column and `load_events`
  (`:95-121`) builds every `EpisodeEvent` with `transitions=()`.** A replay therefore cannot tell a
  RESOLVED_HOLD from a RESOLVED_BREAK. The live row stores it: `transitions` is JSONB
  `[[phase, iso], ...]` (`src/booksmart/core/models.py:840`). The detector records the hold as
  the LAST transition before `resolve` (`episodes/detectors/level_resolution.py:282-283`;
  `resolve` adds no transition, `episodes/base.py:139-167`). So P1 must load `transitions`, and
  after P3 the replay would misfile every hold as a break without it.
- FLOW_ABSORPTION's `side` is the aggressor's (`detectors/flow_absorption.py:48`, `:102`);
  PROMOTED is price moving against the aggressor by the floor (`:209-212`). A roll files
  INVALIDATED too (`:162-167`).
- **The stack was stopped at 2026-09-26T19:40:08Z** (`docker inspect booksmart-timescaledb-1`
  FinishedAt, exit 0; every booksmart container Exited, `docker info` 0 running, checked
  19:42:49Z). Not by this run. The replay needs `timescaledb` up, and starting it is not a
  read-only action, so the planning-time replay cannot run while it is down. Re-checked
  19:51:12Z: `docker ps` lists nothing.
- LEVEL_RESOLUTION's phases are `CONTESTED` (open, `level_resolution.py:140`), `DEFENDED_ONCE`
  (`:285`), `RESOLVED_HOLD` (`:282`) and `RESOLVED_BREAK` (`:175`); both terminal phases close
  PROMOTED (`:176`, `:283`). `EpisodeEvent.transitions` is `tuple[tuple[str, datetime], ...]`,
  default `()` (`episodes/events.py:65`).
- Every positive contribution can confirm, whatever its type (`ledger.py:499-510`), and
  `weight_loading_aggressive` = `weight_flow_absorption` = 0.08 (`ledger.py:75-76`). So swapping
  a direction-neutral FLOW_ABSORPTION fixture for LOADING_AGGRESSIVE keeps every conviction and
  every confirmation it produced.
- The trader-observed seam downstream of the ledger: `EpisodeEmitter.build` copies
  `decision.side` into `signal_type` and `fresh.side` into `confirming_side`
  (`signals/episode_emission.py:186-203`, `:98-116`), and `reasoning` prints
  "(SHORT, counted for LONG)" whenever the two differ (`:82-84`). No code change is needed there
  for P3; it already renders a faded contribution.
- No template under `config/` sets `file_break_accept` (grep, 2026-09-26: the only non-test hits
  are `ledger.py:99`, `:145`, `:551`, `templates.py:257` and the scorer's `:100`).
  `EpisodesTemplate.file_break_accept` is `bool | None = None` (`templates.py:257`), so the
  LedgerConfig default is what every product runs. P2 is a one-line default change and touches
  no mount.
- D589's C5 gate text (`docs/work-inventory.md:608`): "the print line names the forced filing as
  well as the fade, and `shipped_configs` gets the docstring saying it is not the live config".
  So C5 is two copy edits, the print and a docstring, not the print alone.
- D589's own measurement of (a), fade on and filing on, over 2026-08-25 to 09-22: gate emits 595,
  60 min with-side **-0.01 T3 (z -0.1) on 530**; (b) -0.30 (z -3.0) on 288. That is the figure
  `d581_a` should land near; it will not reproduce to the digit because the window has no upper
  bound and four more days of episodes were stored before the stack stopped.
- The scorer cannot run from a worktree as written: `replay_ledger.query` runs `docker compose
  --env-file .env.prod` with `cwd=ROOT` (`scripts/replay_ledger.py:40-43`, `:72-80`), and ROOT is
  the script's own repo, which in a worktree has no `.env.prod`. Measured 2026-09-26 from the
  main tree: `$env:PYTHONPATH="src;."; python -c "import scripts.replay_ledger as R; ..."`
  prints `ROOT` and `scripts.replay_ledger`, so `scripts` imports as a namespace package and
  `R.ROOT` is a module global read at call time. Patching it to the main tree before `main()`
  runs the worktree's code against the main tree's compose project, and no file is copied.
- Runner fixture failures under P3, read off the code: `:3148` puts FLOW_ABSORPTION LONG at `late`,
  which after P3 moves SHORT, so two sides are evaluated and `(check,) =` unpacks two;
  `:3205` puts FLOW_ABSORPTION SHORT beside a LONG STOP_RUN_RECLAIM, which after P3 files LONG,
  so only one side is evaluated.

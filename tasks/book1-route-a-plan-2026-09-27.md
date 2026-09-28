# BOOK-1 route A: the FAILED_AUCTION episode type (implementation plan)

```
STATUS: DEPLOYED 2026-09-28, live on GC, ES and NQ. Review fixes F1, F3 and F4 landed with the UOA snapshot fix (D618); F2 and F5 are deferred under the usage ruling. GO 2026-09-28 at about 06:23Z ("run items 1-5 from whats waiting on me", `tasks/operator-rulings.md`); CONTRACT frozen 2026-09-28; the decision row is D616
LAST UPDATED: 2026-09-28T07:56:13Z, at the deploy's verification. Before that, 07:38:01Z, at the fix leg's dispatch. Before that, 07:23:29Z, at the gate and review dispatch, and before that, 06:45:04Z, session, at the leg's dispatch (the two stamps below were typed; they are corrected to the commits that recorded them). Before that, 06:43:11Z, at the go, the freeze and D616. Before that, 2026-09-28T05:22:43Z, W51 closed with the last simulation (over this file's Steps as they stand, `ALL OK` at 05:21:25Z) and the worktree's removal; Premise 1 re-checked at `f9dc92d9`. The file holds the CONTRACT (unfrozen), Premises (63 rows), Decisions (D1 to D34, D4 superseded by D22), Steps (twelve commits, 55 mutants), Operator questions (Q1 to Q3), Risks and escalation, and working notes W1 to W51. `python scripts/vale_changed.py` on this file printed 0 alerts on changed lines at 05:22:20Z. Nothing is committed; the caller commits this file
TOOLS: fourth run, last check: PowerShell answered git rev-parse HEAD = f9dc92d95aa99925d1f454759c1e034985711a1d at 2026-09-28T05:19:11Z, and `git diff --stat f00c64b5 HEAD -- src scripts tests config skills` printed nothing before `diff-exit=0` (f9dc92d9 is another session's tasks commit). Before that in the fourth run: PowerShell answered git rev-parse HEAD = 8b789578f607147057d7f4c95a8494d37f00bf5c at 2026-09-28T05:04:18Z, and `git diff --stat f00c64b5 HEAD -- src scripts tests config skills` printed nothing before its sentinel (8b789578 is another session's tasks commit). Earlier in this run: HEAD 5c595c3fa2174c2bb78ab950909a841aa5534279 at 2026-09-28T04:45:09Z, and `git diff --stat f00c64b5 HEAD -- src scripts tests config skills` printed nothing (the two commits since touch this plan only). Third run: PowerShell answered git rev-parse HEAD = f00c64b54b29abae60726f391f44ebebd87f318d at 2026-09-27T21:35:24Z with an empty code diff from f00c64b5; also at 21:31:13Z; `git diff --stat 14434223 HEAD -- src scripts tests config skills` printed nothing before its sentinel at 21:23:23Z (earlier in this run: HEAD 14434223 at 21:12:15Z and 65d2e375 at 21:00:40Z, each with an empty code diff). Third run start: HEAD 003bfdb6fb83428d9c384972c1dd3527ace59b57 at 2026-09-27T20:27:42Z (xhigh); `git diff --stat 003bfdb6 HEAD -- src scripts tests config skills` printed nothing before its sentinel. Second run: HEAD c018b6b09dbea982070fa9d055e4b1e45326e643 at 2026-09-27T19:09:26Z. `git diff --stat 4a288320 HEAD -- src scripts tests config skills` printed nothing before its sentinel; the one new commit, c018b6b0, touches tasks/ only. Every code line cited here holds at 56cfc7aa through c018b6b0. (First run: HEAD 4a288320 at 18:32:32Z, `git diff --stat 78562918 HEAD` empty.)
DONE: the leg (Space Bunny) exited 0 with the twelve commits `5323f00c..2fe96006` in the plan's order, C1 to C6 and C9 to C11 as its report prints them, and all 55 mutants killed or equivalent where the plan says so (`FA-REPORT.md`, untracked in the worktree root). `c2a95d19` merges main at `cc17e1f6` into the branch: one conflict, `src/booksmart/main.py`, three hunks where the session monitor gained both the install and candles' `_refresh_candles`; each keeps both sides, install first. After it, `tests/test_main_candles_refresh.py`, `test_main_failed_auction_install.py`, `test_delta_feed_gap.py` and `test_main_snapshot_scheduling.py` print `68 passed`, and ruff on `main.py` passes
DONE (gates and review): C7 and C8 at `c2a95d19`, 07:23:24Z to 07:28:28Z (`<scratchpad>\fa-gate.log`): `9015 passed, 1 skipped, 26 deselected`, ruff `All checks passed!`. The review (`docs/book1-route-a-code-review-2026-09-28.md`, `d4b95a64`) says ship after fixes: F1 major (an empty bar read installs an empty reference set and marks the phase done), F2 to F5 minor. `c15c53a9` merges `main` at `9b04facf` into the branch (docs, tasks and one docstring).
DONE (fixes and deploy): the Gemini leg committed `1506eda0`/`4938ca64` (F1), `c465417c`/`19ae916d` (F3, F4) and `139b6f93`/`05782454` (D618), each red failing as stated (`FA-FIX-REPORT.md`). Full suite and ruff at `05782454`: `9019 passed, 1 skipped, 26 deselected`, `All checks passed!` (`<scratchpad>\fa-gate2.log`, end 07:48:45Z). `92f43d33` merges `main` (tasks only); `main` fast-forwarded to it and `deploy.ps1 -Force` exited 0 at 07:53:24Z: image Created `2026-09-28T07:50:30.351034506Z`, alembic `0048`, RestartCount 0 everywhere. Each product logged one `failed_auction.installed phase=(2026-09-28, False) references=6` (NQ 07:51:42Z, ES 07:51:57Z, GC 07:51:58Z), 0 `install_failed`, 0 errors
NEXT (2026-09-28T07:56:13Z): nothing runs. The next observable is the cash-open install (D17) at 13:30Z: each product should log a second `failed_auction.installed` line and no `failed_auction.install_failed`, read with `cmd /c "docker logs <c> --since 2026-09-28T13:29:00Z > file 2>&1"` and a count of both keys. F2 (the Friday 18:00 install loses the session's last minute: a mislabelled research row a few times a year, no card) and F5 (no test on `_close_at or at` in `runner.py`) are deferred under the operator's usage ruling of 2026-09-28. The worktree `..\booksmart-failed-auction` can be removed once the 13:30Z install is seen. Earlier text of this line (07:38:01Z): RUNNING from the commit of this line: the fix leg on Gemini 3.8 Flash through Cline (`--thinking high`), launched by `<scratchpad>\run_fafix_leg.ps1` on `BRIEF-FA-FIX.md` (untracked, worktree root; its six messages in the untracked `.fafix\`), reading `c15c53a9`. Scope: six commits, red then green for F1 (`session_references` returns None on an empty read), F3 and F4 (the install holds its own guard and logs `failed_auction.installed`), and the post-deploy checks' row 5 B7 failure (the wildcard options tap hands snapshot frames to UOA, `tasks/deploy-2026-09-28-postchecks.md`); file-scoped tests and ruff only. Output `<scratchpad>\fafix-leg.log`, exit code `<scratchpad>\fafix-leg.rc`, report `FA-FIX-REPORT.md` (untracked). Shows what it left: `git -C ..\booksmart-failed-auction log --oneline c15c53a9..failed-auction` (six commits when done). F2 and F5 are deferred under the operator's usage ruling of 2026-09-28 ("dedicate our remaining efforts to whats essential"); F2 costs a mislabelled research row a few times a year and no card, and F5 is a missing test on the abandon stamp. Then the caller: the full suite and ruff on the branch, `main` fast-forwards, `deploy.ps1`. Earlier text of this line (07:23:29Z): RUNNING, two things. (1) The caller's C7 and C8 at `c2a95d19` in the worktree, `<scratchpad>\run_fa_gate.ps1`, output `<scratchpad>\fa-gate.log`, which ends in `end=` when done. (2) An `opus-code-reviewer` over `137879f3..c2a95d19`, the merge's resolution included, scoped to the changed files and their direct callers and callees; it reads the worktree at `c2a95d19` and writes `docs/book1-route-a-code-review-2026-09-28.md` in the main tree; `ls docs/book1-route-a-code-review-2026-09-28.md` shows whether it left one. Then fixes on Gemini 3.8 Flash through Cline (`--thinking high`), `main` fast-forwards to the branch, and `deploy.ps1`. Earlier text of this line (06:45:04Z; first typed as 06:55Z): RUNNING from the push of this line: the implementer leg on Space Bunny (opencode Zen, max), launched by `<scratchpad>\run_fauction_leg.ps1` on `BRIEF-FA.md` (untracked, root of `..\booksmart-failed-auction`), reading `137879f3` on branch `failed-auction`. Scope: Commits 1 to 12 and "After commit 12", file-scoped commands and the mutant tables only; no suite, whole-tree ruff, Vale, docker or database. Report `FA-REPORT.md`, untracked in the worktree root (the branch carries only the twelve commits). Output `<scratchpad>\fauction-leg.log` (first line holds the start stamp), exit code `<scratchpad>\fauction-leg.rc`. Shows what it left: `git -C ..\booksmart-failed-auction log --oneline 137879f3..failed-auction` (twelve commits when done). Then the caller's C7, C8 and C12, a code review, fixes, and route A's own deploy. Earlier text of this line (06:43:11Z): cut `..\booksmart-failed-auction` on branch `failed-auction` off `main` at the commit that records this go, write the brief (untracked, worktree root) and dispatch the Space Bunny leg on Commits 1 to 12 and "After commit 12", logging its four facts here. Then the caller's gates C7, C8 and C12, a code review (needed: it reaches the live emission path), fixes, and its own deploy; route A ships live, per the ruling that nothing ships in shadow. Earlier text of this line: the operator answers Q1 to Q3 (each has a default the Steps build) and gives the go in words. Then the caller dates the FROZEN line in CONTRACT, allocates the Dnnn row in `docs/work-inventory.md`, creates branch `failed-auction` off `main` in its own worktree, and dispatches the implementer leg on the Steps (Route, in Steps: Space Bunny for this list). Nothing runs outside the tree: the simulation over this file's Steps ended `ALL OK` at 05:21:25Z, the full suite at the simulated head printed `8744 passed, 1 skipped, 26 deselected` (W51), and the scratch worktree `bs-book1-sim` is removed (`git worktree list` no longer shows it)
DECIDED: D1 to D34 and D1b, D7b, D8b, in the Decisions section (D4 superseded by D22). Q1, Q2 and Q3 are each answered A, the default the Steps build: the operator went with my recommendations on 2026-09-28 by 05:58:57Z (`tasks/operator-rulings.md`; D298, mine)
OPEN: nothing (the go came 2026-09-28; Q1 to Q3 answered the same day, DECIDED)
```

## CONTRACT

**FROZEN:** 2026-09-28

The caller adds the frozen line (the word FROZEN in bold, a colon, and the date of the operator's go) to this block before the first implementation commit; until then nothing below is binding on the implementer.

### Deliverables

1. `expected_open_minutes` lives in `src/booksmart/products/base.py`, and `scripts/tape_coverage.py` imports it from there (step P1a).
2. `src/booksmart/indicators/liquidity/session_references.py` holds the census's reference computation. `scripts/failed_auction_census.py` imports it and imports neither `tape_coverage` nor `booksmart.research.signal_capture` (step P1b).
3. FAILED_AUCTION has a ledger weight of 0.10 through `LedgerConfig.weight_failed_auction` and `_WEIGHT_FIELDS`, and `EpisodesTemplate` declares `weight_failed_auction` (step P2).
4. `src/booksmart/episodes/detectors/failed_auction.py` defines `ClosedBar` and `FailedAuctionDetector` as decided in D1, D1b, D6, D8, D8b and D16 (step P3).
5. `EpisodeRunner` builds each minute's open, high, low and close, feeds `FailedAuctionDetector.on_bar` at every minute close, lists the detector in `_detectors`, and exposes `set_references(refs, *, at) -> bool` (step P4).
6. `session_references.py` gains `LOAD_DAYS`, `READY_FALLBACK_S`, `reference_phase`, `phase_boundary`, `last_open_minute_before` and `live_references`, and `HistoricalLevelProvider` gains `session_references(phase, now)` (step P5).
7. `src/booksmart/main.py` builds the provider whenever `bar_repo` exists, installs the references once per phase from `session_monitor` through `_install_session_references`, and forgets the installed phase on a roll (step P6).
8. Five new test files and two edits to `tests/episodes/test_ledger_config.py`, committed red before green, as listed in Steps.

### Checks that decide done

Every count is `PYTHONPATH=src python -m pytest <file> -q` on the branch head.

- C1. `tests/episodes/test_failed_auction.py` prints `82 passed`.
- C2. `tests/episodes/test_failed_auction_runner.py` prints `7 passed`.
- C3. `tests/test_session_references.py` prints `15 passed`.
- C4. `tests/test_main_failed_auction_install.py` prints `8 passed`.
- C5. `tests/episodes/test_ledger_config.py` prints `51 passed`.
- C6. These print their baseline unchanged: `tests/scripts/test_failed_auction_census.py` 66, `tests/scripts/test_tape_coverage.py` 7, `tests/test_historical_levels.py` 23, `tests/feeds/bars/test_bar_repository_sources.py` 15, `tests/episodes/test_episode_runner.py` 119, `tests/test_main_snapshot_scheduling.py` 47, `tests/episodes/test_stop_run_reclaim.py` 51, `tests/test_roll_broadcast.py` 6.
- C7. The caller's `PYTHONPATH=src python -m pytest tests -q` shows no failure that was not in the caller's own run at the branch point.
- C8. `python -m ruff check --no-cache src scripts tests` prints `All checks passed!`.
- C9. The branch carries exactly the twelve commits of Steps, in order. Each red commit touches only files under `tests/`, and its named test fails at that commit for the stated reason. Each prefactor commit touches no file under `tests/`.
- C10. `git grep -n -e signal_capture -e tape_coverage -- scripts/failed_auction_census.py` prints nothing.
- C11. `git diff --stat main...failed-auction -- config skills alembic frontend deploy docker-compose.yml docker-compose.dev.yml docker-compose.staging.yml Dockerfile` prints nothing.
- C12. Every mutant named in the Steps tables fails the test the table names, and the table in the implementer's report says so mutant by mutant, with the equivalent survivors named as equivalent.

### Anti-goals

- No `config/` edit and no template key (D19). The weight reaches all three products through the dataclass default.
- No change to the card, the formatter, `EpisodeEmission` or `to_signal`. The card header is operator question Q1.
- No stop or target geometry. That is operator question Q2.
- No change to any scorer or research script beyond the census imports (D11).
- No migration and no new table or column.
- No change to what `HistoricalLevelProvider.candidates()`, `refresh()` or `compute()` return, so the heatmap grid does not move.
- No seeding of the detector's buffer from the database and no restore of detector or ledger state across a restart (D6).
- No edit to `tests/episodes/test_episode_runner.py` (D13).
- No import of `booksmart.research` from any module under `src/booksmart` outside `research/` (D2).
- `probe_events` stays in the census, importable by path.
- No Python Rithmic path and no change to `BaseFeed` or `BaseOptionsFeed`.

## Premises

Every row was checked on 2026-09-27, except rows 1, 42, 44 and 53 to 63, which the fourth run checked, re-checked or added on 2026-09-28 (row 60 adds a first-run measurement to the table and keeps its date). Line numbers are against `f00c64b5`, and row 1 shows the code is the same at `f9dc92d9`. A row marked *(run 1)* was measured by the first planner run of this plan on the same date; the dispatcher ruled those settled rather than re-measured, and the working note named in the row holds the command and its output. "Payload" means the file text given in full under Steps.

| # | claim | label | evidence | when |
|---|---|---|---|---|
| 1 | No file under `src`, `scripts`, `tests`, `config` or `skills` changed between the revisions the working notes cite and `f9dc92d9`. | measured | `git rev-parse HEAD` printed `f9dc92d95aa99925d1f454759c1e034985711a1d` at 2026-09-28T05:19:11Z, and `git diff --stat f00c64b5 HEAD -- src scripts tests config skills` printed nothing before `diff-exit=0`; the earlier empty diffs back to `56cfc7aa` are in TOOLS | 2026-09-28 |
| 2 | The runner keeps only each minute's close; it holds no open, high or low. | mechanism | `src/booksmart/episodes/runner.py:193-195` (the three minute fields), `:543-544` (`_close_at`, `_close_price` set per print) | 2026-09-27 |
| 3 | Closed minutes reach the detectors only through `_close_minute`, which stamps `closed_at = (open_minute + 1) * 60`. | mechanism | `runner.py:583-609` | 2026-09-27 |
| 4 | A print out of order inside the open minute returns before the close moves. | mechanism | `runner.py:536-542` | 2026-09-27 |
| 5 | While `runtime_flags.SEEDING_ACTIVE` is set, `on_trade` returns at once and `_record` drops every event. | mechanism | `runner.py:523-524`, `:646-647` | 2026-09-27 |
| 6 | A `_record` call that is not nested in another ledger cycle is one ledger evaluation, so an undecorated method calling `_record` once per stamp gets one evaluation per stamp. | mechanism | `runner.py:648` (`with self._ledger_cycle()`), `:680-691` (flush when the depth returns to 0), `:94-108` (`_one_ledger_cycle` nests the handlers) | 2026-09-27 |
| 7 | `reset` and `drain` call `reset` on every member of `_detectors`, so a detector listed there is resolved on a roll and at shutdown. | mechanism | `runner.py:208-209`, `:298-299` | 2026-09-27 |
| 8 | `LedgerConfig.weight_for` raises for a type missing from `_WEIGHT_FIELDS`. | mechanism | `src/booksmart/episodes/ledger.py:187-199` | 2026-09-27 |
| 9 | `load_episodes_config` fills every `LedgerConfig` field through `_pick`, so a field with no template key takes its dataclass default. | mechanism | `src/booksmart/config.py:716-723` | 2026-09-27 |
| 10 | `_section` rejects an unknown key under `episodes:`, so a template key written before the image that declares it crash-loops the product. | mechanism | `src/booksmart/products/templates.py:235-239`; pinned by `tests/episodes/test_ledger_config.py:448-452` | 2026-09-27 |
| 11 | `test_ledger_config.py` derives the episode types by walking `episodes/detectors/`, pins their count at 6, and pins every weight as a literal. | mechanism | `tests/episodes/test_ledger_config.py:40-78`, `:313`, `:347-354` | 2026-09-27 |
| 12 | `EpisodeEmission` carries no entry, no stop and no target. | mechanism | `src/booksmart/signals/episode_emission.py:50-54` | 2026-09-27 |
| 13 | Episode emission is armed on all three product templates. | mechanism | `config/templates/gc-default.yaml:153`, `es-draft.yaml:185`, `nq-draft.yaml:193` (`emission_enabled: true`) | 2026-09-27 |
| 14 | `hilo_enabled` is true on all three templates. | mechanism | `gc-default.yaml:57`, `es-draft.yaml:60`, `nq-draft.yaml:60` | 2026-09-27 |
| 15 | With `hilo_enabled` false, `compute()` returns `[], {}`, so a provider built regardless of the flag leaves the heatmap's historical candidates empty, as today. | mechanism | `src/booksmart/indicators/liquidity/historical_levels.py:269-270`; `src/booksmart/main.py:2698-2699` | 2026-09-27 |
| 16 | Today the provider is built only when `bar_repo` exists and `hilo_enabled` is true. | mechanism | `main.py:2668-2672` | 2026-09-27 |
| 17 | `repoint` rebinds `_instrument` and leaves `_root` (pre-existing, not touched here); the new method reads `_instrument` only. | mechanism | `historical_levels.py:220`, `:239-243`; payload of step P5 green | 2026-09-27 |
| 18 | `_bar_key_bounds(start, end)` returns `(epoch(start), epoch(end) - 60)`, the newest bar wholly inside `[start, end)`. | mechanism | `historical_levels.py:177-187` | 2026-09-27 |
| 19 | `BarRepository.load_range` is inclusive at both ends on SQLite: an exact-bound read returned 1 row, and a two-minute span returned epoch deltas `[0, 60]`. | measured | scratchpad `probe_inclusive.py` *(run 1)*, W50; step P5 red pins it again against the real repository | 2026-09-27 |
| 20 | No live component may import `booksmart.research`. | mechanism | `src/booksmart/research/__init__.py:1` | 2026-09-27 |
| 21 | The census takes `expected_open_minutes` from the script `tape_coverage` and the cash-session extremes from `booksmart.research.signal_capture`. | mechanism | `scripts/failed_auction_census.py:25-28`, `:41-47` | 2026-09-27 |
| 22 | `prior_cash_session_extremes` computes the same high, low and date as the census's `prior_window_extremes(bars, at, CASH_OPEN, CASH_CLOSE)`. | mechanism | `src/booksmart/research/signal_capture.py:316-332` and `:347-356` against census `:239-258`; `CASH_OPEN = time(9, 30)` and `CASH_CLOSE = time(16, 0)` at `signal_capture.py:34-35` | 2026-09-27 |
| 23 | After the move the census still uses `MinuteRow`, `Ref`, `_et`, `trading_day`, `day_bounds`, `in_window`, `group_by_day`, `expected_minutes`, `references`, `CASH_OPEN`, `CASH_CLOSE`, `SESSION_START` and `COVERAGE_MIN`, and reads `PIT_WINDOW` only through `globals()`. | mechanism | census `:366`, `:378`, `:695`, `:703`, `:808` (MinuteRow); `:119`, `:367`, `:783` (Ref); `:823`, `:1298` (`_et`); `:1266`; `:820`, `:1267`, `:1299`; `:811`; `:822`; `:825-826`, `:833`; `:823`, `:1287-1288`; `:430`, `:444-445`, `:1298`; `:789`, `:982`; `:1308-1312` (PIT_WINDOW) | 2026-09-27 |
| 24 | `scripts/tape_coverage.py` uses `MarketHoursSpec` only in `expected_open_minutes`'s signature. | mechanism | `tape_coverage.py:23`, `:45`; the sim's ruff run over the P1a tree | 2026-09-27 |
| 25 | The stop-run gate is `max(1.0, near_max_ticks * 0.05)`: GC 5.0 (default 100), ES 1.6 (32), NQ 12.5 (250), equal to the census's `GATE_TICKS`. | mechanism | `src/booksmart/episodes/detectors/stop_run_reclaim.py:91`, `:138`; `src/booksmart/indicators/liquidity/config.py:37`; `es-draft.yaml:66`, `nq-draft.yaml:66`; census `:52` | 2026-09-27 |
| 26 | A minute bar is first stored about 120 s after the minute starts. | measured | W9 *(run 1)*: `created_at - timestamp` over recent `public.minute_bars` rows | 2026-09-27 |
| 27 | `minute_bars` exists only in `public`, with sources `history` 420695 rows and `live` 59326. | measured | W41 *(run 1)* | 2026-09-27 |
| 28 | Over the last 90 days, inside each contract's own span, no trading day had bars for the root and none for that contract: ESU6, ESZ6, GCQ6, GCZ6, NQU6 and NQZ6 all returned 0. | measured | scratchpad `holes.sql` through `docker compose ... exec -T timescaledb psql`, re-run at 21:39:21Z; column `root_days_without_this_contract` 0 on all 6 rows | 2026-09-27 |
| 29 | So a read of one contract's bars finds the same prior trading day as the census's read of the whole root, on every day inside that contract's span. | mechanism | row 28 plus `prior = max(d for d, rows in rows_by_day.items() if d < day and rows)` in `references()` (census `:342`, payload of step P1b) | 2026-09-27 |
| 30 | An install that lags its boundary by 180 s, without replay, loses these first failed events: ES overnight 9 of 65, GC overnight 12 of 89, NQ overnight 14 of 60. | measured | W24 *(run 1)*, from `tasks/book1-census-events.csv` | 2026-09-27 |
| 31 | 359 of 938 first failed events sit in 159 groups that share day, kind and price; none of the groups includes overnight. | measured | W50 *(run 1)*, same CSV | 2026-09-27 |
| 32 | `references()` over 15 synthetic days of every open minute takes 0.046 s on ES and 0.062 s on GC, plus 0.022 s and 0.029 s for `group_by_day`. | measured | W50 *(run 1)*, scratchpad `time_refs.py` | 2026-09-27 |
| 33 | Each product files about 2.2 to 2.7 INVALIDATED rows a session for this type. | measured | W25 *(run 1)* | 2026-09-27 |
| 34 | Process starts inside a trading session run at about 1.2 a session (GC: 24 of 32 starts in 28 days). | measured | W42 *(run 1)*, `seed.replay_rows` changes in `public.system_metrics` | 2026-09-27 |
| 35 | Nothing restores ledger or detector state after a restart. | measured | W42 *(run 1)*: a grep for `restore\|rehydrate\|load_recent` under `src/booksmart/episodes` found no such path, where the healthy case would name a loader | 2026-09-27 |
| 36 | The startup seeder and `reseed_svi` (after the daily session reset near 18:00 ET) set `SEEDING_ACTIVE`. | mechanism | `src/booksmart/backfill/seeder.py:138`, `:204`, `:397`, `:418` (W39) | 2026-09-27 |
| 37 | Emission reads `decision.at` and never compares it with the wall clock, so a replayed confirmation can still arm and emit. | mechanism | `episode_emission.py:152-203`, `:275-336` (W40) | 2026-09-27 |
| 38 | `session_monitor` has no guard around one iteration; an exception that escapes ends the loop. | mechanism | `main.py:5950-5981` | 2026-09-27 |
| 39 | `main` is `async def main()`, and `_on_instrument_change` and `session_monitor` are async functions nested in it. | mechanism | `main.py:2213`, `:2734`, `:5939` | 2026-09-27 |
| 40 | `tests/test_roll_broadcast.py` slices `_on_instrument_change`'s source and asserts where `_broadcast_roll_hello` sits in it; it passes 6 at HEAD. | measured | `tests/test_roll_broadcast.py:116-145`; `PYTHONPATH=src python -m pytest tests/test_roll_broadcast.py -q` printed `6 passed` this run | 2026-09-27 |
| 41 | Baselines at HEAD: `test_ledger_config.py` 48, `test_stop_run_reclaim.py` 51, `test_failed_auction_census.py` 66, `test_tape_coverage.py` 7, `test_historical_levels.py` 23, `test_bar_repository_sources.py` 15, `test_episode_runner.py` 119, `test_main_snapshot_scheduling.py` 47. | measured | this run, `PYTHONPATH=src python -m pytest <file> -q -p no:cacheprovider` in the pristine scratch copy, each `N passed` (W33) | 2026-09-27 |
| 42 | A first cold run of one test file in a fresh tree took 14 to 27 s in the third run; in the fourth run's simulation the first run took 2.2 s and every file-scoped command 0.1 to 5.7 s, so the cold cost is not stable across runs. | measured | W33 (third run); `scratchpad/sim4/sim_log.txt`, commit 1's first Verify line `OK 2.2s`, and W51 | 2026-09-28 |
| 43 | The detector prototype and the census's `probe_events` agree on 120 of 120 checks (20 seeds, 3 install points, 2 references). | measured | scratchpad `proto/parity_check.py`, this run | 2026-09-27 |
| 44 | On the real files, applied commit by commit, 53 of the 55 mutants in the Steps failed every test they name, and the two marked Equivalent (M30b, M42b) left every test passing; each mutant was restored with `git diff --exit-code` clean. | measured | `scratchpad/sim4/sim_log.txt`, one `Mxx OK` line per mutant, final line `ALL OK` (W51); the prototypes' earlier 24 of 24 and 13 of 15 were the third run's (`proto/mutate.py`, `proto/mutate_provider.py`) | 2026-09-28 |
| 45 | M30b (`LOAD_DAYS = 11`) changes nothing a trade can reach: only a Saturday or Sunday trading day needs more than 11 days back, and the market is shut for all of both. | mechanism | `src/booksmart/products/base.py:61-68` (`is_open` false all Saturday, on Friday from the close, on Sunday before the open); `monday = day - timedelta(days=day.weekday() + 7)` in `references()` (Friday: 11 days) | 2026-09-27 |
| 46 | M42b (loading one minute past the boundary) changes no reference: every window the references read is half-open at its end. | mechanism | payload of step P1b: `in_window` (`start <= row.at < end`) and `prior_window_extremes` (`bar.at < at`) | 2026-09-27 |
| 47 | No migration is needed: `episode_type` is a Text column with no check constraint. | mechanism | `src/booksmart/core/models.py:266-307` (W11) | 2026-09-27 |
| 48 | No scorer needs a change: the scorers group by the `episode_type` string, and the only type-aware seam is `weight_for`. | mechanism | W12 *(run 1)* file list: `scripts/score_episode_outcomes.py`, `score_episode_followthrough.py`, `score_ledger_output.py`, `replay_ledger.py`, `de_population_census.py`, `research/episode_population.py` | 2026-09-27 |
| 49 | No frontend change is needed: `episode_type` is typed as a string and the tape badge is generic. | mechanism | `frontend/src/types/events.ts:501` (W13) | 2026-09-27 |
| 50 | With no card code change, the card header reads `EPISODE FAILED AUCTION`. | mechanism | `src/booksmart/telegram/formatters.py:533-609` (W5) | 2026-09-27 |
| 51 | The runner's minutes and the stored bars come from two different writers, so a buffer seeded from the database could hold a minute the runner would have built differently. | mechanism | `runner.py:520-544` (built from trades) against `src/booksmart/feeds/bars/feed.py:133-240` (built by the bar feed) (W21) | 2026-09-27 |
| 52 | Batch 0927's hunks sit in regions route A doesn't edit. | mechanism | scratchpad diffs a and b, hunk headers *(run 1)*, W27 | 2026-09-27 |
| 53 | Neither the ledger contribution nor the emission carries the reference's name, so today the name reaches only the episode row's `observed.reference`. | mechanism | `src/booksmart/episodes/ledger.py:206-224` (`EvidenceContribution`: at, weight, episode_type, side, verdict, level_price); `src/booksmart/signals/episode_emission.py:51-71` (`EpisodeEmission` fields), `:98-116` (`to_signal` keys); payload of step P3 green, `_open` (`observed={"reference": ...}`) | 2026-09-28 |
| 54 | A card sent for a replayed confirmation shows the replayed stamps, not the install lag: its Time is `decision.at` and its "Ns old" is `decision.at - fresh.at`. | mechanism | `episode_emission.py:189` (`at=decision.at`), `:200` (`confirming_age_s`), `:87` (the "s old" text), `:102` (`timestamp`); `src/booksmart/telegram/formatters.py:584` (Time from `signal["timestamp"]`) | 2026-09-28 |
| 55 | With ruff 0.15.10, a direct `from booksmart.episodes.detectors.failed_auction import ...` of the module that doesn't exist yet is sorted into the third-party block, so I001 fires; a direct import of a detector module that exists is not. | measured | `python -m ruff check --no-cache --select I --diff --stdin-filename tests/episodes/test_probe_sort.py -` fed a minimal header at 05:07:50Z: the direct form printed a diff moving the line up beside `import pytest`, `Would fix 1 error`, exit 1; the same header naming `stop_run_reclaim` exited 0 | 2026-09-28 |
| 56 | The package form, `from booksmart.episodes.detectors import failed_auction as fa`, passes ruff's import check both before the module exists and after. | measured | the same stdin check with the package form exited 0 at 05:07:50Z (module absent); in the simulation the pre-commit hook passed commit 5 (red) and `ruff check --no-cache` on the test file printed `All checks passed!` at commit 6 (green) (W51) | 2026-09-28 |
| 57 | Applied to a scratch worktree off `5c595c3f`, the Steps' twelve commits each passed their Verify block and the hooks, each red commit touched only `tests/` and each other commit none, and at the head C1 to C6 print their counts and the whole-tree ruff prints `All checks passed!`. | measured | `scratchpad/sim4/sim_log.txt`, the last run, over this file's Steps as they stand, ending `ALL OK` at 05:21:25Z; the per-file counts and `python -m ruff check --no-cache src scripts tests` at the head at 05:05:22Z (W51) | 2026-09-28 |
| 58 | The detector's episode row names the reference and stores `penetration_ticks`; it does not store the probe bar's extreme, which a stop beyond the extreme would need. | mechanism | payload of step P3 green, `failed_auction.py` `_open`: `observed={"reference": ref.name, "penetration_ticks": ...}` | 2026-09-28 |
| 59 | `to_signal` leaves out a `status` key on purpose, which keeps an emission out of the stop and target lifecycle. | mechanism | `episode_emission.py:94-96` (the docstring), `:98-116` (the keys) | 2026-09-28 |
| 60 | Besides the overnight counts of row 30, these first failed events reclaim within 180 s of their reference going live: ES 3 of 146, GC 24 of 430, NQ 6 of 148 on the other references. | measured | W24 *(run 1)*, from `tasks/book1-census-events.csv` | 2026-09-27 |
| 61 | A side's conviction is the decayed sum of its contributions, clamped to 0 to 1, and a card needs it at or above the product's threshold as well as a fresh confirmation. | mechanism | `src/booksmart/episodes/ledger.py:447-459` (`emission_check`), `:532-541` (`_raw_score`) | 2026-09-28 |
| 62 | The thresholds are GC 0.36, ES 0.40 and NQ 0.32. | mechanism | `config/templates/gc-default.yaml:154`, `es-draft.yaml:186`, `nq-draft.yaml:194` (`conviction_threshold`) | 2026-09-28 |
| 63 | So one FAILED_AUCTION, at 0.10, can't send a card by itself; a card needs other evidence on the same side inside the decay. | mechanism | rows 61 and 62, and the 0.10 of step P2 | 2026-09-28 |

## Decisions

These numbers are local to this plan. They are not `Dnnn` rows in `docs/work-inventory.md`, and code comments cite them with the plan's path (D31). Every one is a coding decision taken by the planner; the operator's questions are in their own section below.

- **D1. One episode per probe, the first failure retires the reference.** A candidate opens on each probe of a live reference: side is the fade side (SHORT for a high, LONG for a low), `level_price` is the reference price, `opened_at` is the probe bar's start. It promotes at the close of the first bar that closes strictly back inside, if that bar is the probe bar or one of the next two and closes at most 600 s after the probe bar started. The first PROMOTED retires that reference for its trading day. Why: it is the census's event exactly (W10, W14), and the census validated first events only. Rejected: every failed probe promoting, which stacks ledger weight on a chop around one level.
- **D1b. A probe that doesn't reclaim resolves INVALIDATED.** It files `-0.10 * 0.5 = -0.05` on the fade side, about 2.2 to 2.7 rows a session (Premise 33). Why: the stop-run detector resolves no-reclaim the same way (W26). Rejected: EXPIRED, which files nothing and would label a probe that held outside as a timeout.
- **D2. The reference computation moves to `src/booksmart/indicators/liquidity/session_references.py`, self-contained.** It carries its own `prior_window_extremes`, which computes the same pair as `research.signal_capture.prior_cash_session_extremes` (Premise 22), and the census imports it back. Why: the live path must read the references the census counted, and no live module may import `booksmart.research` (Premise 20). Rejected: importing `research.signal_capture` from the live module (W29, withdrawn by W34), and a second copy in each place, which drifts.
- **D3. `expected_open_minutes` moves verbatim to `src/booksmart/products/base.py`, after `MarketHoursSpec`.** `scripts/tape_coverage.py` imports it from there. Why: `src` can't import a script, and the function is about `MarketHoursSpec` alone. Rejected: a copy inside `session_references.py`.
- **D4. Superseded by D22.** An earlier run of this plan used D4 for how the provider reads its bars. The first run's wording isn't on disk; D22 is the decision that stands.
- **D5. Readiness and trigger.** The phase is `(trading_day(now), now >= 09:30 ET on that day)`. Its boundary is the cash open when the phase says cash has opened, else 18:00 ET of the day before. A phase's references are computed once the store holds the live contract's last open minute before the boundary, or unconditionally once `now >= boundary + 600 s` (`READY_FALLBACK_S`, W36). The 30 s `session_monitor` tick retries until then. Why: a minute is stored about 120 s after it starts (Premise 26), so a read at the boundary would miss the window's last minutes; the fallback stops a hole in the store from holding a phase back all day. Rejected: a timer at the boundary, and a read with no readiness check.
- **D6. A late install replays the detector's own buffer.** The detector keeps the runner's closed minutes (up to 1440) and replays them into each newly installed reference. Why: an install lags its boundary by 2 to 3 minutes, and without replay 9 of 65 ES overnight first events are lost (Premise 30). Rejected: the overnight window built from the runner's own minutes (covers one family of four), install without replay, seeding the buffer from the database (two writers, Premise 51), and restoring detector state across a restart (Premise 35: no other type restores either; the gap is a Risk).
- **D7. The runner builds each minute's open, high, low and close.** The open is the first print that opened the minute; the high and low take every print in the open minute, out-of-order ones included; the close stays the last print by stamp. Why: FAILED_AUCTION needs the minute's reach, and the runner holds only its close (Premise 2). Rejected: feeding the detector stored bars, which arrive about 120 s late.
- **D7b. Replayed events are recorded one stamp at a time.** `EpisodeRunner.set_references` sorts the replayed events by `resolved_at` and calls `_record` once per distinct stamp, so each stamp is one ledger evaluation, as the live path would have filed it bar by bar (Premise 6). Rejected: one `_record` for the whole replay, which evaluates the gate once at the newest stamp.
- **D8. A reference is identified by `(name, live_from)`.** A reference whose price or span changed, or that went away, is abandoned INVALIDATED, stamped `max(min(at, deadline), last_transition_at)`. The retired set keeps only keys still installed. Why: a new trading day brings the same names with a new `live_from`, and must be tracked afresh. Rejected: identity by name alone, which keeps tomorrow's reference retired.
- **D8b. Deadline and state rules** (W44). The deadline is `min(opened_at + 600 s, live_until)`. Each closed bar first resolves an overdue probe INVALIDATED at its deadline, with a strict `>` so a reclaim closing exactly at 600 s still promotes (W23); a bar starting at or after `live_until` is then ignored; a bar before `live_from` only sets the inside state. The inside state before the first live bar is the last close before `live_from`, else the first live bar's open.
- **D9. A roll invalidates what is in flight and forgets the day.** `runner.reset(new)` reaches `FailedAuctionDetector.reset`, which resolves every probe INVALIDATED under the retired contract and clears the references, the retired set and the buffer. Why: the new contract's prices are a different series. Rejected: basis adjustment (a second price model) and backfilling the new contract's history (a write path) (W16).
- **D10. The weight is 0.10**, through `LedgerConfig.weight_failed_auction`, `_WEIGHT_FIELDS["FAILED_AUCTION"]` and `EpisodesTemplate.weight_failed_auction`. Why: a stated prior like the other six, equal to STOP_RUN_RECLAIM, whose gate it reuses, and P5's scorer fits it like the rest. Rejected: an unstated weight, which `weight_for` refuses (Premise 8).
- **D11. No scorer or research script changes** beyond the census's imports (Premise 48).
- **D12. Eight references a product.** Prior RTH high and low (the pit window's on GC, W35), overnight high and low, prior day high and low, prior week high and low. The (day, False) phase carries six, because the overnight isn't closed yet.
- **D13. Branch `failed-auction`, new test files only.** No edit to `tests/episodes/test_episode_runner.py`, which batch 0927 edits (W27).
- **D14. The provider is built whenever `bar_repo` exists** (`main.py`). `hilo_enabled` keeps gating the heatmap candidates inside `compute()` (Premise 15). Why: FAILED_AUCTION is an episode type, not a heatmap overlay. Rejected: a second provider object for the references.
- **D15. A module-level `_install_session_references(provider, runner, installed, now)` in `main.py`**, called from `session_monitor` inside `try`/`except Exception`. Why: module level lets a test reach it without building `main()`, and the guard keeps an error from ending the loop (Premise 38).
- **D16. References that coincide on kind, price and span merge into one**, named `a+b`, so one probe files one episode. Why: 359 of 938 first events sit on a shared price (Premise 31), and the stop-run detector makes the same call for coinciding pools. Rejected: one episode per reference, which stacks 0.20 to 0.40 of weight on one price.
- **D17. The pure computation runs in `asyncio.to_thread`.** Why: it costs 0.05 to 0.09 s (Premise 32) and lands at the cash open, on the loop that carries the trade path.
- **D18. A roll clears the installed phase** (`failed_auction_phase = None` in `_on_instrument_change`), so the next tick computes the new contract's references.
- **D19. No template key ships.** The weight reaches all three products through the dataclass default (Premise 9), so the deploy needs no `config/` edit. A key is added later only for a product that needs a different weight, and only after the image that declares the field (Premise 10).
- **D20. The load ends at the boundary**: `_bar_key_bounds(start, boundary)`, so the newest bar read is the one keyed a minute before the boundary. Why: the (day, False) phase must not see the day's own overnight, which hasn't closed. Rejected: loading to `now` (mutant M42).
- **D21. `HistoricalLevelProvider.session_references(phase, now) -> list[Ref] | None`.** None means the store isn't ready. The method reads `self._instrument` once on entry, so a roll during the read can't mix two contracts.
- **D22. The provider reads the live contract's own bars with `load_range`, from 14 trading days back** (`LOAD_DAYS`). Why: the census computes every reference from one contract's bars, and that read picks the census's prior day (Premises 28 and 29); Friday's prior-week Monday is 11 days back and a Sunday trading day's is 13. Rejected: `load_front_month_range` (a volume race across the root, which the census doesn't do), and 10 days (mutant M30).
- **D23. The census imports the moved names in one parenthesised import**, with `# noqa: F401` on `PIT_WINDOW`, which it reads only through `globals()` (Premise 23).
- **D24. The provider tests use an in-memory fake repository with a contract test.** One medium test runs the same assertions against the fake and against the real `BarRepository` on in-memory SQLite (global CLAUDE.md §12: a fake needs a contract test). It asserts differences between epochs, never an epoch, because SQLite reads a stored stamp back shifted by the host's offset.
- **D25. The probe test in `_step` checks `tracked.inside` alone.** Inside means no probe is in flight, so a separate `probe is None` check is dead code.
- **D26. The main helper reads `runner.instrument` before the provider call** and discards the result if it changed, so references read before a roll are never installed after it.
- **D27. No intermediate phase and no change to `reset`'s field list.** `reset` sets `open_minute = None`, and the next print re-initialises the open, high and low.
- **D28. A runner test pins the minute's low** (`test_the_minute_low_reaches_a_low_reference`), because the high arm alone lets a wrong low through (mutant M46).
- **D29. An AST test pins D14**: the provider's construction in `main()` doesn't read `hilo_enabled` (mutant M49).
- **D30. An install failure logs `failed_auction.install_failed` at warning with `exc_info`**, as its neighbour `hilo.recompute_failed` does.
- **D31. Plan-local decision numbers are cited in code with the plan path**, for example `(tasks/book1-route-a-plan-2026-09-27.md, D7b)`, because a bare `D16` reads as a global row.
- **D32. A confirmation replayed at install time may still arm and emit**, 2 to 3 minutes after its reclaim (Premise 37, W40). Why: dropping it needs a wall-clock check the emission path has nowhere today, and the replay is exactly what the census counted. It is reversible and listed for the operator under Q3.
- **D33. `runner.py` imports `Ref` at runtime.** `indicators/__init__.py` and `indicators/liquidity/__init__.py` import nothing, so no cycle forms.
- **D34. `tests/episodes/test_failed_auction.py` imports the detector through its package**, as `from booksmart.episodes.detectors import failed_auction as fa`, and names `fa.FailedAuctionDetector` and `fa.ClosedBar`. Why: at the red commit the module doesn't exist, and ruff's import sorter then files a direct `from booksmart.episodes.detectors.failed_auction import ...` with the third-party imports, so the pre-commit hook refuses the red commit (Premise 55); a line sorted to pass at red would be out of order at green. The package import sorts the same at both (Premise 56). The red error becomes `ImportError: cannot import name 'failed_auction' from 'booksmart.episodes.detectors'`. Rejected: `# noqa: I001` on the import, a suppression that outlives the one commit it is for; a ruff `known-first-party` setting in `pyproject.toml`, a config change outside this task's scope.

## Steps

Twelve commits on a branch `failed-auction`, in six phases: P1 is two prefactors, and each of P2 to P6 is a red commit followed by its green commit. The steps below were applied, commit by commit, to a scratch worktree at `5c595c3f` by a script that read this section, with the repository's hooks active; every "Find" matched once, every "Verify" printed what it says, every commit passed the pre-commit and commit-msg hooks, every mutant failed the tests it names, and the two marked Equivalent left every test passing (W51).

**How to run a step.**

- Work in the worktree the caller made for branch `failed-auction`. Run every command from the worktree root.
- The commands are written for Bash. In PowerShell, write the `PYTHONPATH=src ` prefix as `$env:PYTHONPATH="src"; ` at the start of the same command line; where a command ends in `; echo "exit=$?"`, end it in `; "exit=$LASTEXITCODE"` instead.
- Each file-scoped command took 0.1 to 5.7 s in the simulation (W51). An earlier run of this plan saw a first test run in a fresh tree take 14 to 27 s (Premise 42), so if a command is killed at 30 s, run it once more; don't run anything wider than the file named.
- **Edits.** "Find (once)" is whole lines that occur exactly once in the file; replace them with the "Replace with" lines, character for character, indentation included. An empty "Replace with" block means delete the Find lines. Blank lines at the end of a Find block belong to it. If the Find text doesn't occur exactly once, stop and report it. Don't adapt the text. The files check out with CRLF line endings, and the text here is shown with LF; that difference is expected, so match ignoring line endings.
- **Creates.** Write the file with exactly the content shown.
- **Verify.** A line starting `$ ` is a command; each `> ` line under it is text its output must contain. Any other result is a stop: report the command and its whole output.
- **Commits.** Stage only the files the step names, write the message shown to a file outside the worktree, and run `git commit -F <that file>`. Among its checks, the pre-commit hook runs ruff, the comment budget, and the test-hygiene gate; a refusal is a stop, reported with the hook's output. Never pass `--no-verify`, never `git stash`, never amend.
- **Red commits** are committed while their test fails. The Verify block says which failure is expected; any other failure is a stop.
- **Mutants** run only after the green commit above them is made. For each one: apply the edit, run the test command given for the step, and confirm that every test named after "Must fail" is among the `FAILED` lines. Then run `git restore -- <file>` (the committed green code comes back) and confirm `git diff --exit-code; echo "exit=$?"` prints `exit=0`. A mutant is never committed. A mutant marked "Equivalent" must leave every test passing. Report each mutant as one row: mutant, the tests that failed, restored.
- **Route.** Space Bunny through opencode Zen at max effort, the operator's implementer for the priority list since 2026-09-26 (`tasks/priority-order-2026-09-25.md`): `opencode run --dir <worktree> -m opencode/space-bunny-free --variant max --auto "<one line pointing at the brief file>"`, with the brief copied into the worktree as an untracked file. Every command here is file-scoped and was measured under 30 s, so the Steps also fit Cline's 30 s kill if the route changes back; the full suite, the whole-tree ruff and Vale belong to the caller.

### Commit 1 (prefactor, P1a): `expected_open_minutes` moves into `products/base.py`

Decision D3. No test file changes; both test files keep their baselines.

#### 1.1 Edit `src/booksmart/products/base.py`

Find (once):

````python
        if not candidates:
            return None
        return max(candidates).astimezone(timezone.utc)


class GCOptionSymbology:
````

Replace with:

````python
        if not candidates:
            return None
        return max(candidates).astimezone(timezone.utc)


def expected_open_minutes(
    hours: MarketHoursSpec, start: datetime, end: datetime, now: datetime | None = None
) -> int:
    """Count minutes in ``[start, end)`` the exchange is open, per the product's own spec.

    ``now`` truncates the window: a minute that has not elapsed cannot hold a
    bar, and counting it reports a closed market as an outage.
    """
    if now is not None:
        end = min(end, now)
    minutes = 0
    cursor = start
    while cursor < end:
        if hours.is_open(cursor):
            minutes += 1
        cursor += timedelta(minutes=1)
    return minutes


class GCOptionSymbology:
````

#### 1.2 Edit `scripts/tape_coverage.py`

Find (once):

````python
from booksmart.products.base import MarketHoursSpec
````

Replace with:

````python
from booksmart.products.base import expected_open_minutes
````

#### 1.3 Edit `scripts/tape_coverage.py`

Find (once):

````python
"""


def expected_open_minutes(
    hours: MarketHoursSpec, start: datetime, end: datetime, now: datetime | None = None
) -> int:
    """Count minutes in ``[start, end)`` the exchange is open, per the product's own spec.

    ``now`` truncates the window: a minute that has not elapsed cannot hold a
    bar, and counting it reports a closed market as an outage.
    """
    if now is not None:
        end = min(end, now)
    minutes = 0
    cursor = start
    while cursor < end:
        if hours.is_open(cursor):
            minutes += 1
        cursor += timedelta(minutes=1)
    return minutes


def _query_actual(since: datetime, until: datetime) -> dict[tuple[str, str], tuple[int, int]]:
````

Replace with:

````python
"""


def _query_actual(since: datetime, until: datetime) -> dict[tuple[str, str], tuple[int, int]]:
````

Verify:

````text
$ PYTHONPATH=src python -m pytest tests/scripts/test_tape_coverage.py -q
> 7 passed
$ PYTHONPATH=src python -m pytest tests/scripts/test_failed_auction_census.py -q
> 66 passed
$ python -m ruff check --no-cache src/booksmart/products/base.py scripts/tape_coverage.py
> All checks passed!
````

Stage: `git add src/booksmart/products/base.py scripts/tape_coverage.py`

Commit message:

````text
refactor(products): move expected_open_minutes into products.base

The census and the live reference module that follows both count the
open minutes in a window, and src cannot import a script. The function
moves verbatim next to MarketHoursSpec, and tape_coverage imports it
back, so the script's output does not change.
````

### Commit 2 (prefactor, P1b): the reference computation moves into `session_references.py`

Decision D2. The census imports the moved names back and stops importing `tape_coverage` and `booksmart.research.signal_capture`. No test file changes; the census tests keep their 66.

#### 2.1 Create `src/booksmart/indicators/liquidity/session_references.py`

````python
"""Session reference prices for FAILED_AUCTION, shared by the live path and the census.

Moved from ``scripts/failed_auction_census.py`` so the live detector reads the
references the census counted (tasks/book1-route-a-plan-2026-09-27.md, D2). No
live module imports ``booksmart.research``, so the prior-window extremes are
computed here rather than taken from ``research.signal_capture``.
"""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone

from ...core.market_hours import ET_TZ
from ...products.base import MarketHoursSpec, expected_open_minutes

CASH_OPEN = time(9, 30)
CASH_CLOSE = time(16, 0)
PIT_WINDOW = (time(8, 20), time(13, 30))           # GC only
COVERAGE_MIN = 0.95
SESSION_START = time(18, 0)
SESSION_END = time(17, 0)
LOOKBACK_DAYS = 10
UTC = timezone.utc


@dataclass(frozen=True)
class MinuteRow:
    """One row of ``public.minute_bars``; ``at`` is the bar's start in UTC."""

    at: datetime
    instrument: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    bid_volume: float | None
    ask_volume: float | None


@dataclass(frozen=True)
class Ref:
    """One reference price and the span in which a probe of it counts."""

    name: str
    price: float
    kind: str
    live_from: datetime
    live_until: datetime

    @property
    def fade_side(self) -> str:
        return "SHORT" if self.kind == "high" else "LONG"


@dataclass(frozen=True)
class Extremes:
    """The high and low of one named window."""

    high: float
    low: float
    session_date: date


def _et(day: date, at: time) -> datetime:
    return datetime.combine(day, at, tzinfo=ET_TZ).astimezone(UTC)


def trading_day(at: datetime) -> date:
    """The trading day a bar belongs to: 18:00 ET opens the next day."""
    return (at.astimezone(ET_TZ) + timedelta(hours=6)).date()


def day_bounds(day: date) -> tuple[datetime, datetime]:
    """``[18:00 ET on day - 1, 17:00 ET on day)`` in UTC."""
    return _et(day - timedelta(days=1), SESSION_START), _et(day, SESSION_END)


def in_window(rows: Sequence[MinuteRow], start: datetime, end: datetime) -> list[MinuteRow]:
    return [row for row in rows if start <= row.at < end]


def group_by_day(rows: Sequence[MinuteRow]) -> dict[date, list[MinuteRow]]:
    grouped: dict[date, list[MinuteRow]] = defaultdict(list)
    for row in sorted(rows, key=lambda r: (r.at, r.instrument)):
        grouped[trading_day(row.at)].append(row)
    return dict(grouped)


def expected_minutes(hours: MarketHoursSpec, start: datetime, end: datetime) -> int:
    return expected_open_minutes(hours, start, end)


def _covered(rows: Sequence[MinuteRow], hours: MarketHoursSpec, start: datetime,
             end: datetime) -> bool:
    expected = expected_minutes(hours, start, end)
    return expected > 0 and len(in_window(rows, start, end)) / expected >= COVERAGE_MIN


def prior_window_extremes(
    bars: Sequence[MinuteRow], at: datetime, open_: time, close: time
) -> Extremes | None:
    """The most recent ``[open_, close)`` New York window that had closed by ``at``."""
    inside = [
        bar
        for bar in bars
        if bar.at < at
        and open_ <= bar.at.astimezone(ET_TZ).time() < close
        and datetime.combine(bar.at.astimezone(ET_TZ).date(), close, tzinfo=ET_TZ) <= at
    ]
    if not inside:
        return None
    day = max(bar.at.astimezone(ET_TZ).date() for bar in inside)
    members = [bar for bar in inside if bar.at.astimezone(ET_TZ).date() == day]
    return Extremes(
        high=max(bar.high for bar in members),
        low=min(bar.low for bar in members),
        session_date=day,
    )


def _prior_cash_date(day: date, hours: MarketHoursSpec) -> date | None:
    for back in range(1, LOOKBACK_DAYS + 1):
        candidate = day - timedelta(days=back)
        if expected_minutes(hours, _et(candidate, CASH_OPEN), _et(candidate, CASH_CLOSE)):
            return candidate
    return None


def _pair(
    name: str, high: float | None, low: float | None, live_from: datetime, live_until: datetime
) -> dict[str, Ref | None]:
    return {
        f"{name}_high": None if high is None else Ref(f"{name}_high", high, "high",
                                                      live_from, live_until),
        f"{name}_low": None if low is None else Ref(f"{name}_low", low, "low",
                                                    live_from, live_until),
    }


def _session_pair(
    name: str,
    extremes: Extremes | None,
    session: date | None,
    window: tuple[time, time],
    rows: Sequence[MinuteRow],
    hours: MarketHoursSpec,
    live: tuple[datetime, datetime],
) -> dict[str, Ref | None]:
    # A whole missing session makes the helper return an older one; that is
    # a stale level, not a reference, so the date must be the calendar's.
    if extremes is None or session is None or extremes.session_date != session:
        return _pair(name, None, None, *live)
    if not _covered(rows, hours, _et(session, window[0]), _et(session, window[1])):
        return _pair(name, None, None, *live)
    return _pair(name, extremes.high, extremes.low, *live)


def _rows_pair(
    name: str, rows: Sequence[MinuteRow], covered: bool, live: tuple[datetime, datetime]
) -> dict[str, Ref | None]:
    if not covered or not rows:
        return _pair(name, None, None, *live)
    return _pair(name, max(r.high for r in rows), min(r.low for r in rows), *live)


def references(
    day: date,
    contract: str,
    rows_by_day: Mapping[date, Sequence[MinuteRow]],
    hours: MarketHoursSpec,
    *,
    pit: bool,
) -> dict[str, Ref | None]:
    """Every reference for ``day``, read from ``contract``'s bars only."""
    start, end = day_bounds(day)
    live = (start, end)

    def own(d: date) -> list[MinuteRow]:
        return [r for r in rows_by_day.get(d, ()) if r.instrument == contract]

    history = [
        r for back in range(LOOKBACK_DAYS, 0, -1) for r in own(day - timedelta(days=back))
    ]
    session = _prior_cash_date(day, hours)
    refs = _session_pair(
        "prior_rth", prior_window_extremes(history, start, CASH_OPEN, CASH_CLOSE), session,
        (CASH_OPEN, CASH_CLOSE), history, hours, live,
    )
    if pit:
        refs |= _session_pair(
            "pit", prior_window_extremes(history, start, *PIT_WINDOW), session,
            PIT_WINDOW, history, hours, live,
        )

    cash_open = _et(day, CASH_OPEN)
    overnight = in_window(own(day), start, cash_open)
    refs |= _rows_pair(
        "overnight", overnight, _covered(overnight, hours, start, cash_open), (cash_open, end)
    )

    prior = max((d for d, rows in rows_by_day.items() if d < day and rows), default=None)
    if prior is None:
        refs |= _pair("prior_day", None, None, *live)
    else:
        lo, hi = day_bounds(prior)
        rows = in_window(own(prior), lo, hi)
        refs |= _rows_pair("prior_day", rows, _covered(rows, hours, lo, hi), live)

    monday = day - timedelta(days=day.weekday() + 7)
    week = [monday + timedelta(days=k) for k in range(5)]
    rows, expected = [], 0
    for d in week:
        lo, hi = day_bounds(d)
        rows += in_window(own(d), lo, hi)
        expected += expected_minutes(hours, lo, hi)
    week_covered = expected > 0 and len(rows) / expected >= COVERAGE_MIN
    refs |= _rows_pair("prior_week", rows, week_covered, live)
    return refs
````

#### 2.2 Edit `scripts/failed_auction_census.py`

Find (once):

````python
sys.path.insert(0, "src")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tape_coverage import expected_open_minutes  # noqa: E402

from booksmart.episodes.detectors.stop_run_reclaim import (  # noqa: E402
    StopRunReclaimDetector,
)
from booksmart.products.base import MarketHoursSpec  # noqa: E402
````

Replace with:

````python
sys.path.insert(0, "src")

from booksmart.episodes.detectors.stop_run_reclaim import (  # noqa: E402
    StopRunReclaimDetector,
)
from booksmart.indicators.liquidity.session_references import (  # noqa: E402
    CASH_CLOSE,
    CASH_OPEN,
    COVERAGE_MIN,
    PIT_WINDOW,  # noqa: F401
    SESSION_START,
    MinuteRow,
    Ref,
    _et,
    day_bounds,
    expected_minutes,
    group_by_day,
    in_window,
    references,
    trading_day,
)
from booksmart.products.base import MarketHoursSpec  # noqa: E402
````

`PIT_WINDOW` is read only through `globals()` in `main()`, which ruff can't see (D23).

#### 2.3 Edit `scripts/failed_auction_census.py`

Find (once):

````python
    t3_distance,
)
from booksmart.research.signal_capture import (  # noqa: E402
    CASH_CLOSE,
    CASH_OPEN,
    ET_TZ,
    Extremes,
    prior_cash_session_extremes,
)

PRODUCTS = ("ES", "NQ", "GC")
````

Replace with:

````python
    t3_distance,
)

PRODUCTS = ("ES", "NQ", "GC")
````

#### 2.4 Edit `scripts/failed_auction_census.py`

Find (once):

````python
SCAN_BARS = 30                                     # how far bars_to_reclaim is followed
PIT_WINDOW = (time(8, 20), time(13, 30))           # GC only
COVERAGE_MIN = 0.95
FIRST_MIN_N = 10                                   # bucket rule and slot test
````

Replace with:

````python
SCAN_BARS = 30                                     # how far bars_to_reclaim is followed
FIRST_MIN_N = 10                                   # bucket rule and slot test
````

#### 2.5 Edit `scripts/failed_auction_census.py`

Find (once):

````python
UTC = timezone.utc
EPS = 1e-9
SESSION_START = time(18, 0)
SESSION_END = time(17, 0)
LOOKBACK_DAYS = 10

PSQL = ["docker", "compose", "--env-file", ".env.prod", "-p", "booksmart", "exec", "-T",
````

Replace with:

````python
UTC = timezone.utc
EPS = 1e-9

PSQL = ["docker", "compose", "--env-file", ".env.prod", "-p", "booksmart", "exec", "-T",
````

Edits 2.6 to 2.15 only delete: each Find is replaced with nothing, and each ends in the blank lines that follow the code it removes. They take out the classes, helpers and the reference computation that now live in `session_references.py`.

#### 2.6 Edit `scripts/failed_auction_census.py`

Delete `MinuteRow`. Find (once):

````python
@dataclass(frozen=True)
class MinuteRow:
    """One row of ``public.minute_bars``; ``at`` is the bar's start in UTC."""

    at: datetime
    instrument: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    bid_volume: float | None
    ask_volume: float | None

    def bar(self) -> Bar:
        return Bar(at=self.at, high=self.high, low=self.low, close=self.close)


````

Replace with:

````python
````

#### 2.7 Edit `scripts/failed_auction_census.py`

Delete `Ref`. Find (once):

````python
@dataclass(frozen=True)
class Ref:
    """One reference price and the span in which a probe of it counts."""

    name: str
    price: float
    kind: str
    live_from: datetime
    live_until: datetime

    @property
    def fade_side(self) -> str:
        return "SHORT" if self.kind == "high" else "LONG"


````

Replace with:

````python
````

#### 2.8 Edit `scripts/failed_auction_census.py`

Delete `_et`, `trading_day` and `day_bounds`. Find (once):

````python
def _et(day: date, at: time) -> datetime:
    return datetime.combine(day, at, tzinfo=ET_TZ).astimezone(UTC)


def trading_day(at: datetime) -> date:
    """The trading day a bar belongs to: 18:00 ET opens the next day."""
    return (at.astimezone(ET_TZ) + timedelta(hours=6)).date()


def day_bounds(day: date) -> tuple[datetime, datetime]:
    """``[18:00 ET on day - 1, 17:00 ET on day)`` in UTC."""
    return _et(day - timedelta(days=1), SESSION_START), _et(day, SESSION_END)


````

Replace with:

````python
````

#### 2.9 Edit `scripts/failed_auction_census.py`

Delete `in_window` and `group_by_day`; `contract_for` below them stays. Find (once):

````python
def in_window(rows: Sequence[MinuteRow], start: datetime, end: datetime) -> list[MinuteRow]:
    return [row for row in rows if start <= row.at < end]


def group_by_day(rows: Sequence[MinuteRow]) -> dict[date, list[MinuteRow]]:
    grouped: dict[date, list[MinuteRow]] = defaultdict(list)
    for row in sorted(rows, key=lambda r: (r.at, r.instrument)):
        grouped[trading_day(row.at)].append(row)
    return dict(grouped)


````

Replace with:

````python
````

#### 2.10 Edit `scripts/failed_auction_census.py`

Delete `expected_minutes`, `_covered` and the `references` section header. Find (once):

````python
def expected_minutes(hours: MarketHoursSpec, start: datetime, end: datetime) -> int:
    return expected_open_minutes(hours, start, end)


def _covered(rows: Sequence[MinuteRow], hours: MarketHoursSpec, start: datetime,
             end: datetime) -> bool:
    expected = expected_minutes(hours, start, end)
    return expected > 0 and len(in_window(rows, start, end)) / expected >= COVERAGE_MIN


# ---------------------------------------------------------------- references


````

Replace with:

````python
````

#### 2.11 Edit `scripts/failed_auction_census.py`

Delete `prior_window_extremes`. Find (once):

````python
def prior_window_extremes(
    bars: Sequence[Bar], at: datetime, open_: time, close: time
) -> Extremes | None:
    """The most recent ``[open_, close)`` New York window that had closed by ``at``."""
    inside = [
        bar
        for bar in bars
        if bar.at < at
        and open_ <= bar.at.astimezone(ET_TZ).time() < close
        and datetime.combine(bar.at.astimezone(ET_TZ).date(), close, tzinfo=ET_TZ) <= at
    ]
    if not inside:
        return None
    day = max(bar.at.astimezone(ET_TZ).date() for bar in inside)
    members = [bar for bar in inside if bar.at.astimezone(ET_TZ).date() == day]
    return Extremes(
        high=max(bar.high for bar in members),
        low=min(bar.low for bar in members),
        session_date=day,
    )


````

Replace with:

````python
````

#### 2.12 Edit `scripts/failed_auction_census.py`

Delete `_prior_cash_date` and `_pair`. Find (once):

````python
def _prior_cash_date(day: date, hours: MarketHoursSpec) -> date | None:
    for back in range(1, LOOKBACK_DAYS + 1):
        candidate = day - timedelta(days=back)
        if expected_minutes(hours, _et(candidate, CASH_OPEN), _et(candidate, CASH_CLOSE)):
            return candidate
    return None


def _pair(
    name: str, high: float | None, low: float | None, live_from: datetime, live_until: datetime
) -> dict[str, Ref | None]:
    return {
        f"{name}_high": None if high is None else Ref(f"{name}_high", high, "high",
                                                      live_from, live_until),
        f"{name}_low": None if low is None else Ref(f"{name}_low", low, "low",
                                                    live_from, live_until),
    }


````

Replace with:

````python
````

#### 2.13 Edit `scripts/failed_auction_census.py`

Delete `_session_pair` and `_rows_pair`. Find (once):

````python
def _session_pair(
    name: str,
    extremes: Extremes | None,
    session: date | None,
    window: tuple[time, time],
    rows: Sequence[MinuteRow],
    hours: MarketHoursSpec,
    live: tuple[datetime, datetime],
) -> dict[str, Ref | None]:
    # A whole missing session makes the helper return an older one; that is
    # a stale level, not a reference, so the date must be the calendar's.
    if extremes is None or session is None or extremes.session_date != session:
        return _pair(name, None, None, *live)
    if not _covered(rows, hours, _et(session, window[0]), _et(session, window[1])):
        return _pair(name, None, None, *live)
    return _pair(name, extremes.high, extremes.low, *live)


def _rows_pair(
    name: str, rows: Sequence[MinuteRow], covered: bool, live: tuple[datetime, datetime]
) -> dict[str, Ref | None]:
    if not covered or not rows:
        return _pair(name, None, None, *live)
    return _pair(name, max(r.high for r in rows), min(r.low for r in rows), *live)


````

Replace with:

````python
````

#### 2.14 Edit `scripts/failed_auction_census.py`

Delete the first half of `references`. The file doesn't compile again until 2.15 has deleted the second half. Find (once):

````python
def references(
    day: date,
    contract: str,
    rows_by_day: Mapping[date, Sequence[MinuteRow]],
    hours: MarketHoursSpec,
    *,
    pit: bool,
) -> dict[str, Ref | None]:
    """Every reference for ``day``, read from ``contract``'s bars only."""
    start, end = day_bounds(day)
    live = (start, end)

    def own(d: date) -> list[MinuteRow]:
        return [r for r in rows_by_day.get(d, ()) if r.instrument == contract]

    history = [
        r for back in range(LOOKBACK_DAYS, 0, -1) for r in own(day - timedelta(days=back))
    ]
    history_bars = [r.bar() for r in history]
    session = _prior_cash_date(day, hours)
    refs = _session_pair(
        "prior_rth", prior_cash_session_extremes(history_bars, start), session,
        (CASH_OPEN, CASH_CLOSE), history, hours, live,
    )
    if pit:
        refs |= _session_pair(
            "pit", prior_window_extremes(history_bars, start, *PIT_WINDOW), session,
            PIT_WINDOW, history, hours, live,
        )

````

Replace with:

````python
````

#### 2.15 Edit `scripts/failed_auction_census.py`

Delete the second half of `references`. After it, the `# ---...--- events` header follows `contract_for` with two blank lines between. Find (once):

````python
    cash_open = _et(day, CASH_OPEN)
    overnight = in_window(own(day), start, cash_open)
    refs |= _rows_pair(
        "overnight", overnight, _covered(overnight, hours, start, cash_open), (cash_open, end)
    )

    prior = max((d for d, rows in rows_by_day.items() if d < day and rows), default=None)
    if prior is None:
        refs |= _pair("prior_day", None, None, *live)
    else:
        lo, hi = day_bounds(prior)
        rows = in_window(own(prior), lo, hi)
        refs |= _rows_pair("prior_day", rows, _covered(rows, hours, lo, hi), live)

    monday = day - timedelta(days=day.weekday() + 7)
    week = [monday + timedelta(days=k) for k in range(5)]
    rows, expected = [], 0
    for d in week:
        lo, hi = day_bounds(d)
        rows += in_window(own(d), lo, hi)
        expected += expected_minutes(hours, lo, hi)
    week_covered = expected > 0 and len(rows) / expected >= COVERAGE_MIN
    refs |= _rows_pair("prior_week", rows, week_covered, live)
    return refs


````

Replace with:

````python
````

#### 2.16 Edit `scripts/failed_auction_census.py`

Find (once):

````python
        series[row.instrument].append(row.bar())
````

Replace with:

````python
        series[row.instrument].append(Bar(at=row.at, high=row.high, low=row.low, close=row.close))
````

Verify:

````text
$ PYTHONPATH=src python -m pytest tests/scripts/test_failed_auction_census.py -q
> 66 passed
$ python -m ruff check --no-cache scripts/failed_auction_census.py src/booksmart/indicators/liquidity/session_references.py
> All checks passed!
$ git grep -n -e signal_capture -e tape_coverage -- scripts/failed_auction_census.py; echo "exit=$?"
> exit=1
````

Stage: `git add src/booksmart/indicators/liquidity/session_references.py scripts/failed_auction_census.py`

Commit message:

````text
refactor(census): move session references into src

The live FAILED_AUCTION path has to read the references the census
counted, and no live module may import booksmart.research. The
reference computation moves to indicators/liquidity/session_references
with its own prior-window extremes, and the census imports it back.
````

### Commit 3 (red, P2): FAILED_AUCTION's weight

#### 3.1 Edit `tests/episodes/test_ledger_config.py`

Find (once):

````python
    p.write_text("episodes:\n  not_a_field: 1\n", encoding="utf-8")
    with pytest.raises(TemplateError, match="unknown key"):
        load_template(p)


def test_main_builds_the_ledger_from_the_product_template():
````

Replace with:

````python
    p.write_text("episodes:\n  not_a_field: 1\n", encoding="utf-8")
    with pytest.raises(TemplateError, match="unknown key"):
        load_template(p)


def test_failed_auction_carries_its_own_weight():
    assert LedgerConfig().weight_for("FAILED_AUCTION") == 0.10


def test_the_template_can_move_the_failed_auction_weight(tmp_path):
    p = tmp_path / "fa.yaml"
    p.write_text("episodes:\n  weight_failed_auction: 0.25\n", encoding="utf-8")
    assert load_episodes_config(load_template(p)).weight_for("FAILED_AUCTION") == 0.25


def test_main_builds_the_ledger_from_the_product_template():
````

Verify (red: `weight_for` raises `KeyError` for the unknown type, and the template refuses the unknown key):

````text
$ PYTHONPATH=src python -m pytest tests/episodes/test_ledger_config.py -q
> 2 failed, 48 passed
> FAILED tests/episodes/test_ledger_config.py::test_failed_auction_carries_its_own_weight
> FAILED tests/episodes/test_ledger_config.py::test_the_template_can_move_the_failed_auction_weight
> KeyError: "no ledger weight for episode type 'FAILED_AUCTION'
> TemplateError: unknown key(s) ['weight_failed_auction'] in template section 'episodes'
````

Stage: `git add tests/episodes/test_ledger_config.py`

Commit message:

````text
test(ledger): pin the failed auction weight

Red. FAILED_AUCTION has no weight yet, so weight_for raises, and the
template refuses weight_failed_auction as an unknown key.
````

### Commit 4 (green, P2): the weight

#### 4.1 Edit `src/booksmart/episodes/ledger.py`

Find (once):

````python
    "LEVEL_RESOLUTION": "weight_level_resolution",
}
````

Replace with:

````python
    "LEVEL_RESOLUTION": "weight_level_resolution",
    "FAILED_AUCTION": "weight_failed_auction",
}
````

#### 4.2 Edit `src/booksmart/episodes/ledger.py`

Find (once):

````python
    weight_level_resolution: float = 0.08
````

Replace with:

````python
    weight_level_resolution: float = 0.08
    # STOP_RUN_RECLAIM's weight, whose penetration gate it reuses. Not measured.
    weight_failed_auction: float = 0.10
````

#### 4.3 Edit `src/booksmart/products/templates.py`

Find (once):

````python
    weight_level_resolution: float | None = None
````

Replace with:

````python
    weight_level_resolution: float | None = None
    weight_failed_auction: float | None = None
````

Verify:

````text
$ PYTHONPATH=src python -m pytest tests/episodes/test_ledger_config.py -q
> 50 passed
$ python -m ruff check --no-cache src/booksmart/episodes/ledger.py src/booksmart/products/templates.py
> All checks passed!
````

Stage: `git add src/booksmart/episodes/ledger.py src/booksmart/products/templates.py`

Commit message:

````text
feat(ledger): weigh failed auction at 0.10

The same stated prior as STOP_RUN_RECLAIM, whose penetration gate the
new type reuses. No template key ships: the dataclass default reaches
all three products, so the deploy needs no config edit.
````

#### 4.4 Mutants

Test command for every mutant here: `PYTHONPATH=src python -m pytest tests/episodes/test_ledger_config.py -q`

##### M1 the type is missing from `_WEIGHT_FIELDS`

File `src/booksmart/episodes/ledger.py`. Find (once):

````python
    "FAILED_AUCTION": "weight_failed_auction",
````

Replace with:

````python
````

Must fail: `test_failed_auction_carries_its_own_weight`, `test_the_template_can_move_the_failed_auction_weight`

##### M2 the default is 0.08

File `src/booksmart/episodes/ledger.py`. Find (once):

````python
    weight_failed_auction: float = 0.10
````

Replace with:

````python
    weight_failed_auction: float = 0.08
````

Must fail: `test_failed_auction_carries_its_own_weight`

##### M3 the template doesn't declare the key

File `src/booksmart/products/templates.py`. Find (once):

````python
    weight_failed_auction: float | None = None
````

Replace with:

````python
````

Must fail: `test_the_template_can_move_the_failed_auction_weight`

##### M4 the type reads STOP_RUN_RECLAIM's field

File `src/booksmart/episodes/ledger.py`. Find (once):

````python
    "FAILED_AUCTION": "weight_failed_auction",
````

Replace with:

````python
    "FAILED_AUCTION": "weight_stop_run_reclaim",
````

Must fail: `test_the_template_can_move_the_failed_auction_weight`

### Commit 5 (red, P3): the detector

#### 5.1 Create `tests/episodes/test_failed_auction.py`

````python
"""FAILED_AUCTION, the detector alone: the census's probe rule restated bar by bar.

The parity arm runs ``probe_events`` from ``scripts/failed_auction_census.py``
and this detector over the same bars and requires the same first events, so the
live type counts what the census counted (tasks/book1-route-a-plan-2026-09-27.md).
"""

from __future__ import annotations

import importlib.util
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.episodes.detectors import failed_auction as fa
from booksmart.episodes.events import EpisodeVerdict
from booksmart.indicators.liquidity.session_references import Ref

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "failed_auction_census.py"
_spec = importlib.util.spec_from_file_location("failed_auction_census_parity", _SCRIPT)
assert _spec and _spec.loader
C = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = C
_spec.loader.exec_module(C)

_UTC = timezone.utc
_T0 = datetime(2026, 9, 21, 14, 0, tzinfo=_UTC)
_FROM = _T0 + timedelta(minutes=30)
_UNTIL = _FROM + timedelta(hours=6)
_MINUTE = timedelta(minutes=1)
_HIGH = Ref("prior_day_high", 100.5, "high", _FROM, _UNTIL)
_LOW = Ref("prior_day_low", 99.5, "low", _FROM, _UNTIL)
# Five ticks through 100.5, then a close back inside: the hammer.
_HAMMER = (100.2, 101.0, 100.1, 100.3)
# Five ticks through 100.5 and a close outside: a probe left in flight.
_PROBE_OUT = (100.2, 101.0, 100.1, 100.6)
_BACK_IN = (100.6, 100.6, 100.3, 100.4)
_STAY_OUT = (100.6, 100.7, 100.6, 100.6)


def _detector() -> fa.FailedAuctionDetector:
    return fa.FailedAuctionDetector(instrument="GCZ6", tick_size=0.10, min_penetration_ticks=5.0)


def _bar(at: datetime, o: float, h: float, lo: float, c: float) -> fa.ClosedBar:
    return fa.ClosedBar(
        at=at, open=o, high=h, low=lo, close=c,
        instant_regime="BALANCED", confirmed_regime="TRENDING",
    )


def _feed(detector: fa.FailedAuctionDetector, bars: list[fa.ClosedBar]) -> list:
    events = []
    for bar in bars:
        events += detector.on_bar(bar)
    return events


def _installed(*refs: Ref) -> fa.FailedAuctionDetector:
    detector = _detector()
    assert detector.set_references(list(refs), at=_T0) == []
    return detector


def _verdicts(events: list) -> list[tuple]:
    return [(e.verdict, e.opened_at, e.resolved_at) for e in events]


def test_a_hammer_promotes_at_its_own_close_on_the_fade_side():
    events = _feed(_installed(_HIGH), [_bar(_FROM, *_HAMMER)])
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + _MINUTE)]
    event = events[0]
    assert (event.episode_type, event.side, event.level_price) == ("FAILED_AUCTION", "SHORT", 100.5)
    assert event.observed == {"reference": "prior_day_high", "penetration_ticks": pytest.approx(5.0)}
    assert (event.instant_regime, event.confirmed_regime) == ("BALANCED", "TRENDING")


def test_a_low_is_the_mirror_and_fades_long():
    events = _feed(_installed(_LOW), [_bar(_FROM, 99.8, 99.9, 99.0, 99.7)])
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + _MINUTE)]
    assert events[0].side == "LONG"


def test_a_close_on_the_level_is_not_back_inside():
    events = _feed(_installed(_HIGH), [
        _bar(_FROM, 100.2, 101.0, 100.1, 100.5),
        _bar(_FROM + _MINUTE, 100.5, 100.6, 100.5, 100.5),
        _bar(_FROM + 2 * _MINUTE, 100.5, 100.6, 100.5, 100.5),
    ])
    assert _verdicts(events) == [(EpisodeVerdict.INVALIDATED, _FROM, _FROM + 3 * _MINUTE)]


def test_the_reclaim_window_is_three_bars_counting_the_probe_bar():
    third = _feed(_installed(_HIGH), [
        _bar(_FROM, *_PROBE_OUT),
        _bar(_FROM + _MINUTE, *_STAY_OUT),
        _bar(_FROM + 2 * _MINUTE, *_BACK_IN),
    ])
    fourth = _feed(_installed(_HIGH), [
        _bar(_FROM, *_PROBE_OUT),
        _bar(_FROM + _MINUTE, *_STAY_OUT),
        _bar(_FROM + 2 * _MINUTE, *_STAY_OUT),
        _bar(_FROM + 3 * _MINUTE, *_BACK_IN),
    ])
    assert _verdicts(third) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + 3 * _MINUTE)]
    assert _verdicts(fourth) == [(EpisodeVerdict.INVALIDATED, _FROM, _FROM + 3 * _MINUTE)]


def test_a_reclaim_closing_exactly_600_s_after_the_probe_promotes():
    events = _feed(_installed(_HIGH), [
        _bar(_FROM, *_PROBE_OUT),
        _bar(_FROM + 9 * _MINUTE, *_BACK_IN),
    ])
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + 10 * _MINUTE)]


def test_a_reclaim_past_600_s_is_invalidated_at_the_deadline():
    events = _feed(_installed(_HIGH), [
        _bar(_FROM, *_PROBE_OUT),
        _bar(_FROM + 10 * _MINUTE, *_BACK_IN),
    ])
    assert _verdicts(events) == [(EpisodeVerdict.INVALIDATED, _FROM, _FROM + 10 * _MINUTE)]


def test_the_deadline_stops_at_the_end_of_the_span():
    events = _feed(_installed(_HIGH), [
        _bar(_UNTIL - 2 * _MINUTE, *_PROBE_OUT),
        _bar(_UNTIL, *_BACK_IN),
    ])
    assert _verdicts(events) == [(EpisodeVerdict.INVALIDATED, _UNTIL - 2 * _MINUTE, _UNTIL)]


def test_a_bar_starting_at_the_end_of_the_span_opens_nothing():
    assert _feed(_installed(_HIGH), [_bar(_UNTIL, *_HAMMER)]) == []


def test_a_bar_before_the_span_opens_nothing():
    events = _feed(_installed(_HIGH), [
        _bar(_FROM - _MINUTE, *_HAMMER),
        _bar(_FROM, 100.3, 100.4, 100.2, 100.3),
    ])
    assert events == []


def test_the_state_carries_the_last_close_before_the_span():
    events = _feed(_installed(_HIGH), [
        _bar(_FROM - _MINUTE, 100.4, 100.8, 100.4, 100.7),
        _bar(_FROM, *_HAMMER),
    ])
    assert events == []


def test_with_no_bar_before_the_span_the_first_open_sets_the_state():
    assert _feed(_installed(_HIGH), [_bar(_FROM, 100.7, 101.0, 100.3, 100.4)]) == []


def test_a_probe_needs_the_close_before_it_inside():
    deep_outside = (100.7, 101.0, 100.6, 100.7)
    events = _feed(
        _installed(_HIGH),
        [_bar(_FROM, 100.3, 101.0, 100.3, 100.7)]
        + [_bar(_FROM + n * _MINUTE, *deep_outside) for n in range(1, 6)],
    )
    assert _verdicts(events) == [(EpisodeVerdict.INVALIDATED, _FROM, _FROM + 3 * _MINUTE)]


def test_a_probe_on_the_gate_counts_despite_float_error():
    # (4096.4 - 4095.9) / 0.10 is 4.9999999999954525 in floats.
    ref = Ref("prior_day_high", 4095.9, "high", _FROM, _UNTIL)
    events = _feed(_installed(ref), [_bar(_FROM, 4095.6, 4096.4, 4095.5, 4095.7)])
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + _MINUTE)]


def test_the_first_promotion_retires_the_reference_for_its_day():
    detector = _installed(_HIGH)
    first = _feed(detector, [_bar(_FROM, *_HAMMER)])
    later = _feed(detector, [_bar(_FROM + 5 * _MINUTE, *_HAMMER)])
    resent = detector.set_references([_HIGH], at=_FROM + 6 * _MINUTE)
    assert _verdicts(first) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + _MINUTE)]
    assert (later, resent) == ([], [])


def test_a_reference_retired_on_one_day_is_tracked_on_the_next():
    day = timedelta(days=1)
    detector = _installed(_HIGH)
    _feed(detector, [_bar(_FROM, *_HAMMER)])
    tomorrow = Ref("prior_day_high", 100.5, "high", _FROM + day, _UNTIL + day)
    assert detector.set_references([tomorrow], at=_FROM + day - _MINUTE) == []
    events = _feed(detector, [_bar(_FROM + day, *_HAMMER)])
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM + day, _FROM + day + _MINUTE)]


def test_a_late_install_replays_the_minutes_it_missed():
    detector = _detector()
    _feed(detector, [_bar(_FROM, *_HAMMER), _bar(_FROM + _MINUTE, 100.3, 100.4, 100.2, 100.3)])
    events = detector.set_references([_HIGH], at=_FROM + 2 * _MINUTE)
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + _MINUTE)]


def test_references_at_one_price_file_one_episode():
    rth = Ref("prior_rth_high", 100.5, "high", _FROM, _UNTIL)
    events = _feed(_installed(_HIGH, rth), [_bar(_FROM, *_HAMMER)])
    assert [e.observed["reference"] for e in events] == ["prior_day_high+prior_rth_high"]


def test_a_changed_reference_abandons_its_probe():
    detector = _installed(_HIGH)
    _feed(detector, [_bar(_FROM, *_PROBE_OUT)])
    moved = Ref("prior_day_high", 100.8, "high", _FROM, _UNTIL)
    events = detector.set_references([moved], at=_FROM + 2 * _MINUTE)
    assert [(e.verdict, e.level_price, e.resolved_at) for e in events] == [
        (EpisodeVerdict.INVALIDATED, 100.5, _FROM + 2 * _MINUTE)
    ]


def test_a_removed_reference_abandons_its_probe():
    detector = _installed(_HIGH)
    _feed(detector, [_bar(_FROM, *_PROBE_OUT)])
    events = detector.set_references([], at=_FROM + 2 * _MINUTE)
    assert _verdicts(events) == [(EpisodeVerdict.INVALIDATED, _FROM, _FROM + 2 * _MINUTE)]


def test_an_abandon_after_the_deadline_is_stamped_at_the_deadline():
    detector = _installed(_HIGH)
    _feed(detector, [_bar(_FROM, *_PROBE_OUT)])
    events = detector.set_references([], at=_FROM + 30 * _MINUTE)
    assert _verdicts(events) == [(EpisodeVerdict.INVALIDATED, _FROM, _FROM + 10 * _MINUTE)]


def test_an_unchanged_reference_keeps_its_probe():
    detector = _installed(_HIGH)
    _feed(detector, [_bar(_FROM, *_PROBE_OUT)])
    assert detector.set_references([_HIGH], at=_FROM + _MINUTE) == []
    events = _feed(detector, [_bar(_FROM + _MINUTE, *_BACK_IN)])
    assert _verdicts(events) == [(EpisodeVerdict.PROMOTED, _FROM, _FROM + 2 * _MINUTE)]


def test_a_roll_invalidates_what_is_in_flight_and_forgets_the_day():
    detector = _installed(_HIGH)
    _feed(detector, [_bar(_FROM, *_PROBE_OUT)])
    rolled = detector.reset(at=_FROM + 2 * _MINUTE, new_instrument="GCG7")
    assert [(e.verdict, e.instrument, e.resolved_at) for e in rolled] == [
        (EpisodeVerdict.INVALIDATED, "GCZ6", _FROM + 2 * _MINUTE)
    ]
    assert detector.instrument == "GCG7"
    assert detector.set_references([_HIGH], at=_FROM + 2 * _MINUTE) == []
    assert _feed(detector, [_bar(_FROM + 2 * _MINUTE, *_BACK_IN)]) == []


_STEPS = (-0.4, -0.2, -0.1, 0.0, 0.1, 0.2, 0.4)
_WICKS = (0.0, 0.1, 0.3, 0.6)
# Minutes between bars; 9 and 11 put a reclaim either side of the 600 s bound.
_GAPS = (1, 1, 1, 1, 1, 2, 9, 11)


def _walk(seed: int) -> list:
    """400 bars wandering around 100.0, both references in reach."""
    rng = random.Random(seed)
    at, close, rows = _T0, 100.0, []
    for _ in range(400):
        open_ = close
        drift = -0.1 if close > 100.8 else (0.1 if close < 99.2 else 0.0)
        close = round(open_ + drift + rng.choice(_STEPS), 1)
        high = round(max(open_, close) + rng.choice(_WICKS), 1)
        low = round(min(open_, close) - rng.choice(_WICKS), 1)
        rows.append(C.MinuteRow(at, "GCZ6", open_, high, low, close, 1.0, 1.0, 1.0))
        at += timedelta(minutes=rng.choice(_GAPS))
    return rows


def _installed_at(rows: list, install: str) -> list:
    bars = [_bar(r.at, r.open, r.high, r.low, r.close) for r in rows]
    split = {
        "before": 0,
        "midway": next(i for i, r in enumerate(rows) if r.at >= _FROM + timedelta(hours=2)),
        "after": len(bars),
    }[install]
    detector = _detector()
    events = _feed(detector, bars[:split])
    events += detector.set_references([_HIGH, _LOW], at=rows[split - 1].at if split else _T0)
    return events + _feed(detector, bars[split:])


@pytest.mark.parametrize("install", ["before", "midway", "after"])
@pytest.mark.parametrize("seed", range(20))
def test_the_detector_counts_what_the_census_counted(seed, install):
    rows = _walk(seed)
    events = _installed_at(rows, install)
    for ref in (_HIGH, _LOW):
        probes = C.probe_events(
            rows, ref, tick=0.10, penetration_ticks=5.0, window_bars=3,
            window_s=600.0, scan_bars=30,
        )
        first = next((i for i, p in enumerate(probes) if p.failed), len(probes) - 1)
        census = [
            (p.probe_at, p.failed, p.reclaim_at + _MINUTE if p.failed else None)
            for p in probes[: first + 1]
        ]
        mine = [
            (e.opened_at, e.verdict is EpisodeVerdict.PROMOTED,
             e.resolved_at if e.verdict is EpisodeVerdict.PROMOTED else None)
            for e in events
            if e.observed["reference"] == ref.name
        ]
        assert mine == census, f"seed {seed}, install {install}, {ref.name}"
````

#### 5.2 Edit `tests/episodes/test_ledger_config.py`

Find (once):

````python
    assert len(declared) == 6
````

Replace with:

````python
    assert len(declared) == 7
````

#### 5.3 Edit `tests/episodes/test_ledger_config.py`

Find (once):

````python
        "BREAK_ACCEPT": 0.10,
        "FLOW_ABSORPTION": 0.08,
````

Replace with:

````python
        "BREAK_ACCEPT": 0.10,
        "FAILED_AUCTION": 0.10,
        "FLOW_ABSORPTION": 0.08,
````

The count moving from 6 to 7 is the expected edit for a new type, not a change detector (W20). The new test file imports the detector through its package, as `failed_auction as fa`, so its import block sorts the same at this red commit and at the green one (D34); that is why the red error names the package.

Verify (red: the detector module doesn't exist, and the detector walk still finds six types):

````text
$ PYTHONPATH=src python -m pytest tests/episodes/test_failed_auction.py -q
> 1 error
> ImportError: cannot import name 'failed_auction' from 'booksmart.episodes.detectors'
$ PYTHONPATH=src python -m pytest tests/episodes/test_ledger_config.py -q
> 2 failed, 48 passed
> FAILED tests/episodes/test_ledger_config.py::test_the_walk_finds_the_types_declared_below_the_top_level
> FAILED tests/episodes/test_ledger_config.py::test_the_shipped_weights_are_the_ones_written_down
````

Stage: `git add tests/episodes/test_failed_auction.py tests/episodes/test_ledger_config.py`

Commit message:

````text
test(episodes): pin the failed auction detector

Red: the detector module does not exist yet. Besides the unit arms, a
parity arm runs the census's probe_events and the detector over the
same random walks and requires the same first events. The ledger pins
move to seven types and carry FAILED_AUCTION's weight as a literal.
````

### Commit 6 (green, P3): the detector

#### 6.1 Create `src/booksmart/episodes/detectors/failed_auction.py`

````python
"""FAILED_AUCTION: price probes through a named session reference and closes
back inside it within the reclaim window (BOOK-1 route A).

The event is the one ``scripts/failed_auction_census.py`` counted, restated bar
by bar: ``probe_events`` there and ``on_bar`` here agree on the same bars
(tasks/book1-route-a-plan-2026-09-27.md, D1 and D8b). The first failed probe of
a reference retires it for its trading day, as the census kept first events.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import datetime, timedelta

from ...indicators.liquidity.session_references import Ref
from ..base import EpisodeCandidate, EpisodeDetector
from ..events import EpisodeEvent, EpisodeVerdict
from .stop_run_reclaim import StopRunReclaimDetector

# The census's tolerance: 4096.4 - 4095.9 is 4.9999999999954525 ticks in floats.
_EPS = 1e-9
_MINUTE = timedelta(minutes=1)


@dataclass(frozen=True)
class ClosedBar:
    """One closed minute from the runner; ``at`` is the minute's start."""

    at: datetime
    open: float
    high: float
    low: float
    close: float
    instant_regime: str
    confirmed_regime: str


@dataclass
class _Probe:
    candidate: EpisodeCandidate
    deadline: datetime
    bars_left: int


@dataclass
class _Tracked:
    ref: Ref
    inside: bool | None = None
    probe: _Probe | None = None


def _merged(refs: Iterable[Ref]) -> list[Ref]:
    """References at one price and span file one episode, so one probe weighs once."""
    groups: dict[tuple[str, float, datetime, datetime], list[Ref]] = {}
    for ref in refs:
        groups.setdefault((ref.kind, ref.price, ref.live_from, ref.live_until), []).append(ref)
    return [
        replace(group[0], name="+".join(sorted(ref.name for ref in group)))
        for group in groups.values()
    ]


class FailedAuctionDetector(EpisodeDetector):
    """One candidate per probe of a live reference, resolved on minute closes."""

    episode_type = "FAILED_AUCTION"

    RECLAIM_WINDOW_BARS = StopRunReclaimDetector.RECLAIM_WINDOW_BARS
    RECLAIM_WINDOW_S = StopRunReclaimDetector.RECLAIM_WINDOW_S
    BUFFER_BARS = 1440

    def __init__(
        self, *, instrument: str, tick_size: float, min_penetration_ticks: float
    ) -> None:
        self.instrument = instrument
        self.tick_size = tick_size
        self.min_penetration_ticks = min_penetration_ticks
        self._tracked: dict[tuple[str, datetime], _Tracked] = {}
        self._retired: set[tuple[str, datetime]] = set()
        self._bars: deque[ClosedBar] = deque(maxlen=self.BUFFER_BARS)

    def on_bar(self, bar: ClosedBar) -> list[EpisodeEvent]:
        """Feed one closed minute to every tracked reference, and keep it for replay."""
        self._bars.append(bar)
        resolved: list[EpisodeEvent] = []
        for key in list(self._tracked):
            resolved.extend(self._step(key, bar))
        return resolved

    def set_references(self, refs: Iterable[Ref], *, at: datetime) -> list[EpisodeEvent]:
        """Track ``refs`` from now on, replaying the kept minutes into each new one.

        A reference that changed or went away is abandoned INVALIDATED; one that
        is unchanged keeps its state; a retired one stays retired.
        """
        incoming = {(ref.name, ref.live_from): ref for ref in _merged(refs)}
        resolved: list[EpisodeEvent] = []
        for key in list(self._tracked):
            if incoming.get(key) != self._tracked[key].ref:
                resolved.extend(self._abandon(key, at))
        self._retired &= set(incoming)
        for key, ref in incoming.items():
            if key in self._tracked or key in self._retired:
                continue
            self._tracked[key] = _Tracked(ref)
            for bar in self._bars:
                if key not in self._tracked:
                    break
                resolved.extend(self._step(key, bar))
        return resolved

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        """Abandon everything in flight and forget the day: a roll or a shutdown."""
        resolved = [event for key in list(self._tracked) for event in self._abandon(key, at)]
        self._retired.clear()
        self._bars.clear()
        if new_instrument is not None:
            self.instrument = new_instrument
        return resolved

    def _step(self, key: tuple[str, datetime], bar: ClosedBar) -> list[EpisodeEvent]:
        tracked = self._tracked[key]
        ref = tracked.ref
        closed_at = bar.at + _MINUTE
        resolved: list[EpisodeEvent] = []
        probe = tracked.probe
        if probe is not None and closed_at > probe.deadline:
            resolved.append(
                self.resolve(probe.candidate, EpisodeVerdict.INVALIDATED, at=probe.deadline)
            )
            tracked.probe = probe = None
        if bar.at >= ref.live_until:
            return resolved
        if bar.at >= ref.live_from:
            if tracked.inside is None:
                tracked.inside = self._inside(ref, bar.open)
            # Inside means no probe is in flight: its bar closed outside, and a
            # close back inside since then would have promoted it.
            if tracked.inside and self._depth(ref, bar) >= self.min_penetration_ticks - _EPS:
                probe = tracked.probe = self._open(ref, bar)
            if probe is not None:
                if self._inside(ref, bar.close):
                    resolved.append(
                        self.resolve(probe.candidate, EpisodeVerdict.PROMOTED, at=closed_at)
                    )
                    del self._tracked[key]
                    self._retired.add(key)
                    return resolved
                probe.bars_left -= 1
                if probe.bars_left == 0:
                    resolved.append(
                        self.resolve(probe.candidate, EpisodeVerdict.INVALIDATED, at=closed_at)
                    )
                    tracked.probe = None
        tracked.inside = self._inside(ref, bar.close)
        return resolved

    def _open(self, ref: Ref, bar: ClosedBar) -> _Probe:
        candidate = self.open_candidate(
            instrument=self.instrument,
            side=ref.fade_side,
            level_price=ref.price,
            at=bar.at,
            phase="PROBED",
            instant_regime=bar.instant_regime,
            confirmed_regime=bar.confirmed_regime,
            priors={
                "min_penetration_ticks": self.min_penetration_ticks,
                "reclaim_window_bars": self.RECLAIM_WINDOW_BARS,
                "reclaim_window_s": self.RECLAIM_WINDOW_S,
            },
            observed={"reference": ref.name, "penetration_ticks": self._depth(ref, bar)},
        )
        deadline = min(bar.at + timedelta(seconds=self.RECLAIM_WINDOW_S), ref.live_until)
        return _Probe(candidate, deadline, self.RECLAIM_WINDOW_BARS)

    def _abandon(self, key: tuple[str, datetime], at: datetime) -> list[EpisodeEvent]:
        probe = self._tracked[key].probe
        resolved = []
        if probe is not None:
            stamp = max(min(at, probe.deadline), probe.candidate.last_transition_at)
            resolved.append(self.resolve(probe.candidate, EpisodeVerdict.INVALIDATED, at=stamp))
        del self._tracked[key]
        return resolved

    @staticmethod
    def _inside(ref: Ref, price: float) -> bool:
        return price < ref.price if ref.kind == "high" else price > ref.price

    def _depth(self, ref: Ref, bar: ClosedBar) -> float:
        reach = bar.high - ref.price if ref.kind == "high" else ref.price - bar.low
        return reach / self.tick_size
````

Verify:

````text
$ PYTHONPATH=src python -m pytest tests/episodes/test_failed_auction.py -q
> 82 passed
$ PYTHONPATH=src python -m pytest tests/episodes/test_ledger_config.py -q
> 51 passed
$ PYTHONPATH=src python -m pytest tests/episodes/test_stop_run_reclaim.py -q
> 51 passed
$ python -m ruff check --no-cache src/booksmart/episodes/detectors/failed_auction.py tests/episodes/test_failed_auction.py
> All checks passed!
````

Stage: `git add src/booksmart/episodes/detectors/failed_auction.py`

Commit message:

````text
feat(episodes): add the failed auction detector

One candidate per probe of a live session reference, promoted when a
bar closes back inside within three bars and 600 s, invalidated
otherwise. The first promotion retires the reference for its trading
day, and a late install replays the kept minutes, as the census did.
````

#### 6.2 Mutants

Test command for every mutant here: `PYTHONPATH=src python -m pytest tests/episodes/test_failed_auction.py -q`. Every mutant is in `src/booksmart/episodes/detectors/failed_auction.py`.

##### M5 the float tolerance on the gate is gone

Find (once):

````python
            if tracked.inside and self._depth(ref, bar) >= self.min_penetration_ticks - _EPS:
````

Replace with:

````python
            if tracked.inside and self._depth(ref, bar) >= self.min_penetration_ticks:
````

Must fail: `test_a_probe_on_the_gate_counts_despite_float_error`

##### M6 a close on the level counts as inside

Find (once):

````python
        return price < ref.price if ref.kind == "high" else price > ref.price
````

Replace with:

````python
        return price <= ref.price if ref.kind == "high" else price > ref.price
````

Must fail: `test_a_close_on_the_level_is_not_back_inside`

##### M7 the window is four bars

Find (once):

````python
        return _Probe(candidate, deadline, self.RECLAIM_WINDOW_BARS)
````

Replace with:

````python
        return _Probe(candidate, deadline, self.RECLAIM_WINDOW_BARS + 1)
````

Must fail: `test_the_reclaim_window_is_three_bars_counting_the_probe_bar`

##### M8 no deadline

Find (once):

````python
        if probe is not None and closed_at > probe.deadline:
````

Replace with:

````python
        if False:
````

Must fail: `test_a_reclaim_past_600_s_is_invalidated_at_the_deadline`

##### M9 the deadline is inclusive

Find (once):

````python
        if probe is not None and closed_at > probe.deadline:
````

Replace with:

````python
        if probe is not None and closed_at >= probe.deadline:
````

Must fail: `test_a_reclaim_closing_exactly_600_s_after_the_probe_promotes`

##### M10 the deadline ignores the end of the span

Find (once):

````python
        deadline = min(bar.at + timedelta(seconds=self.RECLAIM_WINDOW_S), ref.live_until)
````

Replace with:

````python
        deadline = bar.at + timedelta(seconds=self.RECLAIM_WINDOW_S)
````

Must fail: `test_the_deadline_stops_at_the_end_of_the_span`

##### M11a a promotion doesn't retire the reference

Find (once):

````python
                    self._retired.add(key)
````

Replace with:

````python
````

Must fail: `test_the_first_promotion_retires_the_reference_for_its_day`

##### M11b a promotion keeps tracking the reference

Find (once):

````python
                    del self._tracked[key]
                    self._retired.add(key)
                    return resolved
````

Replace with:

````python
                    tracked.probe = probe = None
````

Must fail: `test_the_first_promotion_retires_the_reference_for_its_day`

##### M12 a probe opens whatever the previous close was

Find (once):

````python
            if tracked.inside and self._depth(ref, bar) >= self.min_penetration_ticks - _EPS:
````

Replace with:

````python
            if self._depth(ref, bar) >= self.min_penetration_ticks - _EPS:
````

Must fail: `test_a_probe_needs_the_close_before_it_inside`

##### M13 the first state comes from the first live close

Find (once):

````python
                tracked.inside = self._inside(ref, bar.open)
````

Replace with:

````python
                tracked.inside = self._inside(ref, bar.close)
````

Must fail: `test_with_no_bar_before_the_span_the_first_open_sets_the_state`

##### M14 no replay

Find (once):

````python
            for bar in self._bars:
````

Replace with:

````python
            for bar in ():
````

Must fail: `test_a_late_install_replays_the_minutes_it_missed`

##### M15 coinciding references don't merge

Find (once):

````python
        incoming = {(ref.name, ref.live_from): ref for ref in _merged(refs)}
````

Replace with:

````python
        incoming = {(ref.name, ref.live_from): ref for ref in refs}
````

Must fail: `test_references_at_one_price_file_one_episode`

##### M16 a changed reference keeps its probe

Find (once):

````python
            if incoming.get(key) != self._tracked[key].ref:
````

Replace with:

````python
            if key not in incoming:
````

Must fail: `test_a_changed_reference_abandons_its_probe`

##### M17 a roll resolves nothing

Find (once):

````python
        resolved = [event for key in list(self._tracked) for event in self._abandon(key, at)]
````

Replace with:

````python
        resolved = []
````

Must fail: `test_a_roll_invalidates_what_is_in_flight_and_forgets_the_day`

##### M18 a reference is identified by name alone

Find (once):

````python
        incoming = {(ref.name, ref.live_from): ref for ref in _merged(refs)}
````

Replace with:

````python
        incoming = {(ref.name, None): ref for ref in _merged(refs)}
````

Must fail: `test_a_reference_retired_on_one_day_is_tracked_on_the_next`

##### M19 the side is inverted

Find (once):

````python
            side=ref.fade_side,
````

Replace with:

````python
            side="LONG" if ref.fade_side == "SHORT" else "SHORT",
````

Must fail: `test_a_hammer_promotes_at_its_own_close_on_the_fade_side`

##### M20 a bar before the span can open a probe

Find (once):

````python
        if bar.at >= ref.live_from:
````

Replace with:

````python
        if True:
````

Must fail: `test_a_bar_before_the_span_opens_nothing`

##### M21 a bar after the span can open a probe

Find (once):

````python
        if bar.at >= ref.live_until:
            return resolved
````

Replace with:

````python
````

Must fail: `test_a_bar_starting_at_the_end_of_the_span_opens_nothing`

##### M37 every reference is abandoned on an install

Find (once):

````python
            if incoming.get(key) != self._tracked[key].ref:
````

Replace with:

````python
            if True:
````

Must fail: `test_an_unchanged_reference_keeps_its_probe`

##### M38 a roll keeps the minutes

Find (once):

````python
        self._bars.clear()
````

Replace with:

````python
````

Must fail: `test_a_roll_invalidates_what_is_in_flight_and_forgets_the_day`

##### M39 the state is kept only inside the span

Find (once):

````python
                    tracked.probe = None
        tracked.inside = self._inside(ref, bar.close)
````

Replace with:

````python
                    tracked.probe = None
            tracked.inside = self._inside(ref, bar.close)
````

Must fail: `test_the_state_carries_the_last_close_before_the_span`

##### M40 a removed reference keeps its probe

Find (once):

````python
            if incoming.get(key) != self._tracked[key].ref:
````

Replace with:

````python
            if key in incoming and incoming[key] != self._tracked[key].ref:
````

Must fail: `test_a_removed_reference_abandons_its_probe`

##### M41 an abandon is stamped at the install, past the deadline

Find (once):

````python
            stamp = max(min(at, probe.deadline), probe.candidate.last_transition_at)
````

Replace with:

````python
            stamp = max(at, probe.candidate.last_transition_at)
````

Must fail: `test_an_abandon_after_the_deadline_is_stamped_at_the_deadline`

### Commit 7 (red, P4): the runner feeds the detector

#### 7.1 Create `tests/episodes/test_failed_auction_runner.py`

````python
"""FAILED_AUCTION through the runner: the minute's OHLC, the roll, and the install.

The detector's own arms are in ``test_failed_auction.py``; these pin what the
runner hands it and what reaches the row and the gate
(tasks/book1-route-a-plan-2026-09-27.md, D7 and D7b).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.config import load_concentration_config
from booksmart.core import runtime_flags
from booksmart.core.types import Side, TradeEvent
from booksmart.episodes.ledger import BiasLedger
from booksmart.episodes.runner import EpisodeRunner
from booksmart.indicators.liquidity.session_references import Ref

_UTC = timezone.utc
_T0 = datetime(2026, 9, 21, 14, 30, tzinfo=_UTC)
_MINUTE = timedelta(minutes=1)
_SECOND = timedelta(seconds=1)
_HIGH = Ref("prior_day_high", 100.5, "high", _T0, _T0 + timedelta(hours=6))


class _SpyWriter:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict]] = []

    def add(self, table_key: str, row: dict) -> None:
        self.calls.append((table_key, row))


def _rows(writer: _SpyWriter, key: str) -> list[dict]:
    return [row for table_key, row in writer.calls if table_key == key]


def _runner(ledger: BiasLedger | None = None) -> tuple[EpisodeRunner, _SpyWriter]:
    writer = _SpyWriter()
    runner = EpisodeRunner(
        instrument="GCZ6",
        tick_size=0.10,
        near_max_ticks=100,
        concentration_config=load_concentration_config(
            None, price_anchor="last", close_on_opposite=False, tick_size=0.10
        ),
        batch_writer=writer,
        ledger=ledger,
    )
    return runner, writer


def _trade(at: datetime, price: float) -> TradeEvent:
    return TradeEvent(
        instrument="GCZ6", exchange_timestamp=at, price=price, volume=1, side=Side.BUY
    )


def _minute(runner: EpisodeRunner, start: datetime, *prices: float) -> None:
    """One print per second from ``start``, in tape order."""
    for n, price in enumerate(prices):
        runner.on_trade(_trade(start + n * _SECOND, price))


def _episodes(writer: _SpyWriter) -> list[tuple]:
    return [
        (row["episode_type"], row["side"], row["level_price"], row["verdict"],
         row["opened_at"], row["resolved_at"])
        for row in _rows(writer, "pattern_episodes")
    ]


def test_a_hammer_minute_from_the_tape_promotes_at_the_reference():
    runner, writer = _runner()
    assert runner.set_references([_HIGH], at=_T0)
    _minute(runner, _T0, 100.2, 101.0, 100.1, 100.3)
    _minute(runner, _T0 + _MINUTE, 100.3)
    assert _episodes(writer) == [
        ("FAILED_AUCTION", "SHORT", 100.5, "PROMOTED", _T0, _T0 + _MINUTE)
    ]


def test_a_print_out_of_order_inside_the_minute_still_counts_toward_the_high():
    runner, writer = _runner()
    assert runner.set_references([_HIGH], at=_T0)
    for offset, price in ((0, 100.2), (1, 100.1), (3, 100.3), (2, 101.0)):
        runner.on_trade(_trade(_T0 + offset * _SECOND, price))
    _minute(runner, _T0 + _MINUTE, 100.3)
    assert _episodes(writer) == [
        ("FAILED_AUCTION", "SHORT", 100.5, "PROMOTED", _T0, _T0 + _MINUTE)
    ]


def test_a_new_minute_starts_its_high_and_low_afresh():
    runner, writer = _runner()
    assert runner.set_references([_HIGH], at=_T0)
    _minute(runner, _T0 - _MINUTE, 100.2, 101.2, 100.3)
    _minute(runner, _T0, 100.3, 100.4, 100.3)
    _minute(runner, _T0 + _MINUTE, 100.3)
    assert _episodes(writer) == []


def test_a_roll_resolves_a_probe_in_flight_on_the_retired_contract():
    runner, writer = _runner()
    assert runner.set_references([_HIGH], at=_T0)
    _minute(runner, _T0, 100.2, 101.0, 100.6)
    _minute(runner, _T0 + _MINUTE, 100.6)
    runner.reset("GCG7", at=_T0 + 90 * _SECOND)
    rows = _rows(writer, "pattern_episodes")
    assert [(row["instrument"], row["verdict"], row["resolved_at"]) for row in rows] == [
        ("GCZ6", "INVALIDATED", _T0 + 90 * _SECOND)
    ]


def test_a_late_install_files_each_replayed_stamp_as_its_own_gate_evaluation():
    runner, writer = _runner(ledger=BiasLedger("GCZ6"))
    second = Ref("overnight_high", 101.5, "high", _T0, _T0 + timedelta(hours=6))
    _minute(runner, _T0, 100.2, 101.0, 100.1, 100.3)
    _minute(runner, _T0 + _MINUTE, 100.3)
    _minute(runner, _T0 + 2 * _MINUTE, 101.2, 102.0, 101.1, 101.3)
    _minute(runner, _T0 + 3 * _MINUTE, 101.3)
    assert runner.set_references([_HIGH, second], at=_T0 + 3 * _MINUTE + _SECOND)
    gates = [(row["side"], row["at"]) for row in _rows(writer, "ledger_gate_decisions")]
    assert gates == [("SHORT", _T0 + _MINUTE), ("SHORT", _T0 + 3 * _MINUTE)]


def test_an_install_during_seeding_is_refused_and_takes_effect_after_it():
    runner, writer = _runner()
    runtime_flags.set_seeding_active(True)
    try:
        refused = runner.set_references([_HIGH], at=_T0)
    finally:
        runtime_flags.set_seeding_active(False)
    _minute(runner, _T0, 100.2, 101.0, 100.1, 100.3)
    _minute(runner, _T0 + _MINUTE, 100.3)
    before = _episodes(writer)
    accepted = runner.set_references([_HIGH], at=_T0 + _MINUTE + _SECOND)
    assert (refused, before, accepted) == (False, [], True)
    assert _episodes(writer) == [
        ("FAILED_AUCTION", "SHORT", 100.5, "PROMOTED", _T0, _T0 + _MINUTE)
    ]


def test_the_minute_low_reaches_a_low_reference():
    low = Ref("prior_day_low", 99.5, "low", _T0, _T0 + timedelta(hours=6))
    runner, writer = _runner()
    assert runner.set_references([low], at=_T0)
    _minute(runner, _T0, 99.8, 99.0, 99.9, 99.7)
    _minute(runner, _T0 + _MINUTE, 99.7)
    assert _episodes(writer) == [
        ("FAILED_AUCTION", "LONG", 99.5, "PROMOTED", _T0, _T0 + _MINUTE)
    ]
````

Verify (red: the runner has no `set_references`):

````text
$ PYTHONPATH=src python -m pytest tests/episodes/test_failed_auction_runner.py -q
> 7 failed
> AttributeError: 'EpisodeRunner' object has no attribute 'set_references'
````

Stage: `git add tests/episodes/test_failed_auction_runner.py`

Commit message:

````text
test(episodes): pin failed auction through the runner

Red: the runner neither builds a minute's high and low nor takes
references. The arms pin the minute's reach from the tape, out-of-order
prints, the roll, one gate evaluation per replayed stamp, and the
refusal while seeding.
````

### Commit 8 (green, P4): the runner

#### 8.1 Edit `src/booksmart/episodes/runner.py`

Find (once):

````python
from booksmart.indicators.concentration import ConcentrationConfig

from .detectors.break_accept import BreakAcceptDetector
````

Replace with:

````python
from booksmart.indicators.concentration import ConcentrationConfig
from booksmart.indicators.liquidity.session_references import Ref

from .detectors.break_accept import BreakAcceptDetector
from .detectors.failed_auction import ClosedBar, FailedAuctionDetector
````

#### 8.2 Edit `src/booksmart/episodes/runner.py`

Find (once):

````python
        self.flow_absorption = FlowAbsorptionEpisodeDetector(instrument=instrument)
````

Replace with:

````python
        self.flow_absorption = FlowAbsorptionEpisodeDetector(instrument=instrument)
        # The stop-run gate, so a probe here is the probe the census counted.
        self.failed_auction = FailedAuctionDetector(
            instrument=instrument,
            tick_size=tick_size,
            min_penetration_ticks=self.stop_run_reclaim.min_penetration_ticks,
        )
````

#### 8.3 Edit `src/booksmart/episodes/runner.py`

Find (once):

````python
            self.level_resolution,
            self.flow_absorption,
        )
````

Replace with:

````python
            self.level_resolution,
            self.flow_absorption,
            self.failed_auction,
        )
````

#### 8.4 Edit `src/booksmart/episodes/runner.py`

Find (once):

````python
        self.open_minute: int | None = None
        self._close_price: float = 0.0
````

Replace with:

````python
        self.open_minute: int | None = None
        self._open_price: float = 0.0
        self._high_price: float = 0.0
        self._low_price: float = 0.0
        self._close_price: float = 0.0
````

#### 8.5 Edit `src/booksmart/episodes/runner.py`

Find (once):

````python
        if self.open_minute is None:
            self.open_minute = minute
        elif minute > self.open_minute:
            self._close_minute()
            self.open_minute = minute
        elif minute < self.open_minute:
            # A late or replayed print from a minute already judged. Counting it
            # would move a close the detector has acted on.
            return
        if self._close_at is not None and at < self._close_at:
````

Replace with:

````python
        if self.open_minute is None:
            self.open_minute = minute
            self._open_price = self._high_price = self._low_price = event.price
        elif minute > self.open_minute:
            self._close_minute()
            self.open_minute = minute
            self._open_price = self._high_price = self._low_price = event.price
        elif minute < self.open_minute:
            # A late or replayed print from a minute already judged. Counting it
            # would move a close the detector has acted on.
            return
        # An out-of-order print inside the open minute still traded in it, so it
        # moves the high and low; only the close is the last print by stamp.
        self._high_price = max(self._high_price, event.price)
        self._low_price = min(self._low_price, event.price)
        if self._close_at is not None and at < self._close_at:
````

#### 8.6 Edit `src/booksmart/episodes/runner.py`

Find (once):

````python
        self._record(
            self.flow_absorption.on_bar(closed_at=closed_at, close=self._close_price)
        )
````

Replace with:

````python
        self._record(
            self.flow_absorption.on_bar(closed_at=closed_at, close=self._close_price)
        )
        self._record(
            self.failed_auction.on_bar(
                ClosedBar(
                    at=datetime.fromtimestamp(
                        self.open_minute * _SECONDS_PER_MINUTE, tz=timezone.utc
                    ),
                    open=self._open_price,
                    high=self._high_price,
                    low=self._low_price,
                    close=self._close_price,
                    instant_regime=self.instant_regime,
                    confirmed_regime=self.confirmed_regime,
                )
            )
        )
````

#### 8.7 Edit `src/booksmart/episodes/runner.py`

Find (once):

````python
        drained_at = at or datetime.now(timezone.utc)
        for detector in self._detectors:
            self._record(detector.reset(at=drained_at))
````

Replace with:

````python
        drained_at = at or datetime.now(timezone.utc)
        for detector in self._detectors:
            self._record(detector.reset(at=drained_at))

    def set_references(self, refs: list[Ref], *, at: datetime) -> bool:
        """Install FAILED_AUCTION's references; False while seeding, so main retries.

        Each replayed stamp is its own ledger cycle, as the live path would
        have filed it bar by bar (tasks/book1-route-a-plan-2026-09-27.md, D7b).
        """
        if runtime_flags.SEEDING_ACTIVE:
            return False
        events = self.failed_auction.set_references(refs, at=self._close_at or at)
        for stamp in sorted({event.resolved_at for event in events}):
            self._record([event for event in events if event.resolved_at == stamp])
        return True
````

Verify:

````text
$ PYTHONPATH=src python -m pytest tests/episodes/test_failed_auction_runner.py -q
> 7 passed
$ PYTHONPATH=src python -m pytest tests/episodes/test_episode_runner.py -q
> 119 passed
$ PYTHONPATH=src python -m pytest tests/episodes/test_failed_auction.py -q
> 82 passed
$ python -m ruff check --no-cache src/booksmart/episodes/runner.py tests/episodes/test_failed_auction_runner.py
> All checks passed!
````

Stage: `git add src/booksmart/episodes/runner.py`

Commit message:

````text
feat(episodes): feed failed auction from runner minutes

The runner now keeps each minute's open, high and low beside its close
and hands the closed minute to the detector. set_references installs a
phase's references and records each replayed stamp as its own ledger
cycle; it refuses while the seeder runs, so main retries.
````

#### 8.8 Mutants

Test command for every mutant here: `PYTHONPATH=src python -m pytest tests/episodes/test_failed_auction_runner.py -q`. Every mutant is in `src/booksmart/episodes/runner.py`.

##### M22 the detector is left out of the lifecycle list

Find (once):

````python
            self.flow_absorption,
            self.failed_auction,
        )
````

Replace with:

````python
            self.flow_absorption,
        )
````

Must fail: `test_a_roll_resolves_a_probe_in_flight_on_the_retired_contract`

##### M23 an out-of-order print doesn't move the high and low

Find (once):

````python
        self._high_price = max(self._high_price, event.price)
        self._low_price = min(self._low_price, event.price)
        if self._close_at is not None and at < self._close_at:
````

Replace with:

````python
        if self._close_at is not None and at < self._close_at:
````

and then Find (once):

````python
        self._close_at = at
        self._close_price = event.price
````

Replace with:

````python
        self._close_at = at
        self._close_price = event.price
        self._high_price = max(self._high_price, event.price)
        self._low_price = min(self._low_price, event.price)
````

Must fail: `test_a_print_out_of_order_inside_the_minute_still_counts_toward_the_high`

##### M24 a new minute keeps the last minute's high and low

Find (once):

````python
            self._close_minute()
            self.open_minute = minute
            self._open_price = self._high_price = self._low_price = event.price
````

Replace with:

````python
            self._close_minute()
            self.open_minute = minute
````

Must fail: `test_a_new_minute_starts_its_high_and_low_afresh`

##### M25 the replay is recorded as one ledger cycle

Find (once):

````python
        for stamp in sorted({event.resolved_at for event in events}):
            self._record([event for event in events if event.resolved_at == stamp])
````

Replace with:

````python
        self._record(events)
````

Must fail: `test_a_late_install_files_each_replayed_stamp_as_its_own_gate_evaluation`

##### M26 the install runs while seeding

Find (once):

````python
        if runtime_flags.SEEDING_ACTIVE:
            return False
````

Replace with:

````python
````

Must fail: `test_an_install_during_seeding_is_refused_and_takes_effect_after_it`

##### M45 the bar's high is the close

Find (once):

````python
                    high=self._high_price,
````

Replace with:

````python
                    high=self._close_price,
````

Must fail: `test_a_hammer_minute_from_the_tape_promotes_at_the_reference`

##### M46 the bar's low is the close

Find (once):

````python
                    low=self._low_price,
````

Replace with:

````python
                    low=self._close_price,
````

Must fail: `test_the_minute_low_reaches_a_low_reference`

### Commit 9 (red, P5): the references per phase

#### 9.1 Create `tests/test_session_references.py`

````python
"""FAILED_AUCTION's references: the phase, the readiness check, and the provider read.

The census computed each reference from one contract's stored bars, so the
provider reads the live contract's own bars up to the phase boundary
(tasks/book1-route-a-plan-2026-09-27.md, D5, D20 and D22).
"""

from __future__ import annotations

from datetime import date, datetime, time, timedelta, timezone

import pytest
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from booksmart.core.market_hours import ET_TZ
from booksmart.feeds.bars.repository import BarRepository, MinuteBarModel
from booksmart.feeds.bars.series import SOURCE_HISTORY, Bar
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.liquidity.historical_levels import HistoricalLevelProvider
from booksmart.indicators.liquidity.session_references import (
    last_open_minute_before,
    phase_boundary,
    reference_phase,
    trading_day,
)
from booksmart.products.registry import get_product

_UTC = timezone.utc
_FRIDAY = date(2026, 9, 25)


def _et(day: date, hh: int, mm: int, ss: int = 0) -> datetime:
    return datetime.combine(day, time(hh, mm, ss), tzinfo=ET_TZ).astimezone(_UTC)


def _tape(product: str, start: datetime, end: datetime) -> list[Bar]:
    """One bar per open minute in [start, end); each trading day trades at its own price."""
    hours = get_product(product).market_hours
    bars, cursor = [], start
    while cursor < end:
        if hours.is_open(cursor):
            base = 1000.0 + (trading_day(cursor) - date(2026, 9, 1)).days
            bars.append(Bar(
                epoch=int(cursor.timestamp()), open=base, high=base + 0.5, low=base - 0.5,
                close=base, volume=10, bid_volume=5, ask_volume=5, num_trades=1,
                source=SOURCE_HISTORY,
            ))
        cursor += timedelta(minutes=1)
    return bars


class _TapeRepo:
    """The two ``BarRepository`` reads the provider makes, over a list in memory."""

    def __init__(self, bars_by_instrument: dict[str, list[Bar]]) -> None:
        self._bars = bars_by_instrument
        self.loaded: list[str] = []

    async def load_range(self, instrument, start_epoch, end_epoch, *, sources):
        self.loaded.append(instrument)
        return [b for b in self._bars.get(instrument, []) if start_epoch <= b.epoch <= end_epoch]

    async def latest_epoch(self, instrument, *, sources):
        bars = self._bars.get(instrument, [])
        return max((b.epoch for b in bars), default=None)


_TAPE_START = _et(date(2026, 9, 10), 18, 0)
_GC_TO_0929 = _tape("GC", _TAPE_START, _et(_FRIDAY, 9, 30))
_GC_TO_0928 = [b for b in _GC_TO_0929 if b.epoch < int(_et(_FRIDAY, 9, 29).timestamp())]


def _provider(repo, instrument: str = "GCZ6") -> HistoricalLevelProvider:
    return HistoricalLevelProvider(repo, instrument, HeatmapConfig())


def _names(refs) -> dict[str, float]:
    return {r.name: r.price for r in refs}


def test_the_cash_open_starts_the_second_phase_of_a_day():
    assert reference_phase(_et(_FRIDAY, 9, 29, 59)) == (_FRIDAY, False)
    assert reference_phase(_et(_FRIDAY, 9, 30)) == (_FRIDAY, True)


def test_the_session_start_opens_the_next_day():
    assert reference_phase(_et(date(2026, 9, 21), 18, 0)) == (date(2026, 9, 22), False)


def test_each_phase_goes_live_at_its_own_boundary():
    assert phase_boundary((_FRIDAY, True)) == _et(_FRIDAY, 9, 30)
    assert phase_boundary((_FRIDAY, False)) == _et(date(2026, 9, 24), 18, 0)


def test_the_last_open_minute_skips_the_daily_break_and_the_weekend():
    hours = get_product("GC").market_hours
    assert last_open_minute_before(hours, _et(date(2026, 9, 22), 18, 0)) == _et(date(2026, 9, 22), 16, 59)
    assert last_open_minute_before(hours, _et(date(2026, 9, 27), 18, 0)) == _et(date(2026, 9, 25), 16, 59)


async def test_gold_trades_the_pit_in_place_of_the_cash_session():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0929}))
    names = _names(await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 31, 30)))
    assert {"pit_high", "pit_low"} <= set(names)
    assert not {"prior_rth_high", "prior_rth_low"} & set(names)


async def test_the_equity_index_keeps_the_cash_session_and_has_no_pit():
    bars = _tape("ES", _TAPE_START, _et(_FRIDAY, 9, 30))
    provider = _provider(_TapeRepo({"ESZ6": bars}), "ESZ6")
    names = _names(await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 31, 30)))
    assert {"prior_rth_high", "prior_rth_low"} <= set(names)
    assert not {"pit_high", "pit_low"} & set(names)


async def test_the_cash_open_phase_carries_eight_references_and_the_overnight():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0929}))
    names = _names(await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 31, 30)))
    friday = 1000.0 + (_FRIDAY - date(2026, 9, 1)).days
    assert len(names) == 8
    assert names["overnight_high"] == friday + 0.5
    assert names["prior_day_high"] == friday - 1 + 0.5
    # The prior week is Monday 09-14 to Friday 09-18; its high is that Friday's.
    assert names["prior_week_high"] == 1000.0 + 17 + 0.5


async def test_the_session_start_phase_never_carries_the_overnight():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0929}))
    refs = await provider.session_references((_FRIDAY, False), _et(_FRIDAY, 9, 29, 30))
    assert refs is not None
    assert not {"overnight_high", "overnight_low"} & set(_names(refs))
    assert len(refs) == 6


async def test_the_store_is_ready_once_it_holds_the_last_minute_before_the_boundary():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0929}))
    assert await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 31, 30)) is not None


async def test_a_store_one_minute_short_is_not_ready():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0928}))
    assert await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 39, 59)) is None


async def test_ten_minutes_past_the_boundary_the_references_come_from_what_is_stored():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0928}))
    refs = await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 40))
    assert "overnight_high" in _names(refs)


async def test_a_friday_reads_back_far_enough_for_the_prior_week():
    provider = _provider(_TapeRepo({"GCZ6": _GC_TO_0929}))
    names = _names(await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 31, 30)))
    assert "prior_week_high" in names


async def test_one_computation_reads_one_contract_through_a_roll():
    class _RollingRepo(_TapeRepo):
        async def latest_epoch(self, instrument, *, sources):
            provider.repoint("GCG7")
            return await super().latest_epoch(instrument, sources=sources)

    repo = _RollingRepo({"GCZ6": _GC_TO_0929})
    provider = _provider(repo)
    refs = await provider.session_references((_FRIDAY, True), _et(_FRIDAY, 9, 31, 30))
    assert repo.loaded == ["GCZ6"]
    assert len(refs) == 8


# ---- the fake above against the real repository, on what the provider relies on

_E0 = 1_758_000_000
_CONTRACT_BARS = {
    "GCZ6": (_E0, _E0 + 60, _E0 + 120),
    "GCG7": (_E0 + 180,),
}


def _bar(epoch: int) -> Bar:
    return Bar(
        epoch=epoch, open=1.0, high=1.5, low=0.5, close=1.0, volume=10, bid_volume=5,
        ask_volume=5, num_trades=1, source=SOURCE_HISTORY,
    )


@pytest.fixture
async def sqlite_repo():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", poolclass=StaticPool)
    async with engine.begin() as conn:
        await conn.run_sync(MinuteBarModel.__table__.create)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    async with maker() as session:
        session.add_all([
            MinuteBarModel(
                timestamp=datetime.fromtimestamp(epoch, tz=_UTC), instrument=instrument,
                exchange="COMEX", open=1.0, high=1.5, low=0.5, close=1.0, volume=10,
                bid_volume=5, ask_volume=5, num_trades=1, source=SOURCE_HISTORY,
            )
            for instrument, epochs in _CONTRACT_BARS.items()
            for epoch in epochs
        ])
        await session.commit()
    try:
        yield BarRepository(session_factory=maker)
    finally:
        await engine.dispose()


@pytest.fixture(params=["fake", "sqlite"])
def contract_repo(request):
    if request.param == "fake":
        return _TapeRepo({k: [_bar(e) for e in v] for k, v in _CONTRACT_BARS.items()})
    return request.getfixturevalue("sqlite_repo")


# SQLite reads a stored stamp back shifted by the host's UTC offset, so these
# assert differences between epochs read through one path, never an epoch.
@pytest.mark.medium
async def test_the_fake_repository_reads_as_the_real_one_does(contract_repo):
    sources = (SOURCE_HISTORY,)
    span = await contract_repo.load_range("GCZ6", _E0 + 60, _E0 + 120, sources=sources)
    exact = await contract_repo.load_range("GCZ6", _E0 + 60, _E0 + 60, sources=sources)
    everything = await contract_repo.load_range("GCZ6", _E0, _E0 + 120, sources=sources)
    latest = await contract_repo.latest_epoch("GCZ6", sources=sources)
    assert [b.epoch - span[0].epoch for b in span] == [0, 60]
    assert len(exact) == 1
    assert (latest - everything[0].epoch, latest) == (120, everything[-1].epoch)
    assert await contract_repo.latest_epoch("GCH7", sources=sources) is None
````

Verify (red: the phase functions and the provider method don't exist):

````text
$ PYTHONPATH=src python -m pytest tests/test_session_references.py -q
> 1 error
> ImportError: cannot import name 'last_open_minute_before' from 'booksmart.indicators.liquidity.session_references'
````

Stage: `git add tests/test_session_references.py`

Commit message:

````text
test(levels): pin failed auction's session references

Red. The arms pin the phase and its boundary, the readiness check and
its ten-minute fallback, the pit window in place of RTH on gold, a read
of one contract through a roll, and a fake repository held to the real
one by a contract test on SQLite.
````

### Commit 10 (green, P5): the provider reads the references

#### 10.1 Edit `src/booksmart/indicators/liquidity/session_references.py`

Find (once):

````python
LOOKBACK_DAYS = 10
UTC = timezone.utc
````

Replace with:

````python
LOOKBACK_DAYS = 10
# A Sunday trading day's prior-week Monday is 13 days back; 14 keeps a day spare.
LOAD_DAYS = 14
# A hole in the last stored minutes must not hold a phase's references back
# (tasks/book1-route-a-plan-2026-09-27.md, W36).
READY_FALLBACK_S = 600.0
UTC = timezone.utc
````

#### 10.2 Edit `src/booksmart/indicators/liquidity/session_references.py`

Find (once):

````python
    refs |= _rows_pair("prior_week", rows, week_covered, live)
    return refs
````

Replace with:

````python
    refs |= _rows_pair("prior_week", rows, week_covered, live)
    return refs


def reference_phase(now: datetime) -> tuple[date, bool]:
    """The trading day ``now`` falls in, and whether that day's cash session has opened."""
    day = trading_day(now)
    return day, now >= _et(day, CASH_OPEN)


def phase_boundary(phase: tuple[date, bool]) -> datetime:
    """When a phase's references go live: the cash open, else the session start."""
    day, cash_opened = phase
    return _et(day, CASH_OPEN) if cash_opened else day_bounds(day)[0]


def last_open_minute_before(hours: MarketHoursSpec, at: datetime) -> datetime | None:
    """The start of the last whole minute before ``at`` in which the market was open."""
    cursor = at.replace(second=0, microsecond=0) - timedelta(minutes=1)
    floor = at - timedelta(days=LOOKBACK_DAYS)
    while cursor >= floor:
        if hours.is_open(cursor):
            return cursor
        cursor -= timedelta(minutes=1)
    return None


def live_references(
    day: date, contract: str, rows: Sequence[MinuteRow], hours: MarketHoursSpec, *, pit: bool
) -> list[Ref]:
    """The references ``day`` carries for ``contract``; on GC the pit window replaces RTH."""
    refs = references(day, contract, group_by_day(rows), hours, pit=pit)
    if pit:
        del refs["prior_rth_high"], refs["prior_rth_low"]
    return [ref for ref in refs.values() if ref is not None]
````

#### 10.3 Edit `src/booksmart/indicators/liquidity/historical_levels.py`

Find (once):

````python
import logging
from datetime import date, datetime, timedelta, timezone
````

Replace with:

````python
import asyncio
import logging
from datetime import date, datetime, timedelta, timezone
````

#### 10.4 Edit `src/booksmart/indicators/liquidity/historical_levels.py`

Find (once):

````python
from ...products.registry import get_active_product, get_product_for_symbol

if TYPE_CHECKING:
````

Replace with:

````python
from ...products.registry import get_active_product, get_product_for_symbol
from .session_references import (
    LOAD_DAYS,
    READY_FALLBACK_S,
    MinuteRow,
    Ref,
    day_bounds,
    last_open_minute_before,
    live_references,
    phase_boundary,
)

if TYPE_CHECKING:
````

#### 10.5 Edit `src/booksmart/indicators/liquidity/historical_levels.py`

Find (once):

````python
    async def refresh(self, mid: float) -> list[tuple[str, float]]:
````

Replace with:

````python
    async def session_references(
        self, phase: tuple[date, bool], now: datetime
    ) -> list[Ref] | None:
        """FAILED_AUCTION's references for ``phase``, or None until the store is ready.

        The contract is read once on entry, so a roll during the awaits can't mix
        two contracts' bars (tasks/book1-route-a-plan-2026-09-27.md, D21 and D22).
        """
        instrument = self._instrument
        day, _ = phase
        boundary = phase_boundary(phase)
        hours = get_product_for_symbol(instrument).market_hours
        if now < boundary + timedelta(seconds=READY_FALLBACK_S):
            last = last_open_minute_before(hours, boundary)
            if last is not None:
                latest = await self._repo.latest_epoch(instrument, sources=_LEVEL_TAPES)
                if latest is None or latest < _epoch(last):
                    return None
        start_epoch, end_epoch = _bar_key_bounds(
            day_bounds(day - timedelta(days=LOAD_DAYS))[0], boundary
        )
        bars = await self._repo.load_range(
            instrument, start_epoch, end_epoch, sources=_LEVEL_TAPES
        )
        rows = [
            MinuteRow(
                at=datetime.fromtimestamp(bar.epoch, tz=timezone.utc),
                instrument=instrument,
                open=bar.open,
                high=bar.high,
                low=bar.low,
                close=bar.close,
                volume=bar.volume,
                bid_volume=bar.bid_volume,
                ask_volume=bar.ask_volume,
            )
            for bar in bars
        ]
        return await asyncio.to_thread(
            live_references, day, instrument, rows, hours,
            pit=_product_root(instrument) == "GC",
        )

    async def refresh(self, mid: float) -> list[tuple[str, float]]:
````

Verify:

````text
$ PYTHONPATH=src python -m pytest tests/test_session_references.py -q
> 15 passed
$ PYTHONPATH=src python -m pytest tests/test_historical_levels.py -q
> 23 passed
$ PYTHONPATH=src python -m pytest tests/scripts/test_failed_auction_census.py -q
> 66 passed
$ PYTHONPATH=src python -m pytest tests/feeds/bars/test_bar_repository_sources.py -q
> 15 passed
$ python -m ruff check --no-cache src/booksmart/indicators/liquidity/session_references.py src/booksmart/indicators/liquidity/historical_levels.py tests/test_session_references.py
> All checks passed!
````

Stage: `git add src/booksmart/indicators/liquidity/session_references.py src/booksmart/indicators/liquidity/historical_levels.py`

Commit message:

````text
feat(levels): read failed auction references per phase

A phase is a trading day before or after its cash open. The provider
computes a phase's references from the live contract's own bars once
the store holds the last minute before the boundary, or ten minutes
after it regardless, and runs the pure computation off the loop.
````

#### 10.6 Mutants

Test command for every mutant here: `PYTHONPATH=src python -m pytest tests/test_session_references.py -q`.

##### M27 the cash open itself is still the first phase

File `src/booksmart/indicators/liquidity/session_references.py`. Find (once):

````python
    return day, now >= _et(day, CASH_OPEN)
````

Replace with:

````python
    return day, now > _et(day, CASH_OPEN)
````

Must fail: `test_the_cash_open_starts_the_second_phase_of_a_day`

##### M28 the readiness check wants a minute more

File `src/booksmart/indicators/liquidity/historical_levels.py`. Find (once):

````python
                if latest is None or latest < _epoch(last):
````

Replace with:

````python
                if latest is None or latest <= _epoch(last):
````

Must fail: `test_the_store_is_ready_once_it_holds_the_last_minute_before_the_boundary`

##### M29 no fallback

File `src/booksmart/indicators/liquidity/historical_levels.py`. Find (once):

````python
        if now < boundary + timedelta(seconds=READY_FALLBACK_S):
````

Replace with:

````python
        if True:
````

Must fail: `test_ten_minutes_past_the_boundary_the_references_come_from_what_is_stored`

##### M29b the fallback starts a moment late

File `src/booksmart/indicators/liquidity/historical_levels.py`. Find (once):

````python
        if now < boundary + timedelta(seconds=READY_FALLBACK_S):
````

Replace with:

````python
        if now <= boundary + timedelta(seconds=READY_FALLBACK_S):
````

Must fail: `test_ten_minutes_past_the_boundary_the_references_come_from_what_is_stored`

##### M30 the load reaches back ten days

File `src/booksmart/indicators/liquidity/session_references.py`. Find (once):

````python
LOAD_DAYS = 14
````

Replace with:

````python
LOAD_DAYS = 10
````

Must fail: `test_a_friday_reads_back_far_enough_for_the_prior_week`

##### M30b the load reaches back eleven days (equivalent)

File `src/booksmart/indicators/liquidity/session_references.py`. Find (once):

````python
LOAD_DAYS = 14
````

Replace with:

````python
LOAD_DAYS = 11
````

Equivalent: every test passes. Only a Saturday or Sunday trading day needs more than 11 days back, and the market is shut on both (Premise 45).

##### M31 gold keeps the RTH pair

File `src/booksmart/indicators/liquidity/session_references.py`. Find (once):

````python
        del refs["prior_rth_high"], refs["prior_rth_low"]
````

Replace with:

````python
        pass
````

Must fail: `test_gold_trades_the_pit_in_place_of_the_cash_session`

##### M31b gold gets no pit window

File `src/booksmart/indicators/liquidity/historical_levels.py`. Find (once):

````python
            pit=_product_root(instrument) == "GC",
````

Replace with:

````python
            pit=False,
````

Must fail: `test_gold_trades_the_pit_in_place_of_the_cash_session`

##### M32 the load reads the contract after the awaits

File `src/booksmart/indicators/liquidity/historical_levels.py`. Find (once):

````python
            instrument, start_epoch, end_epoch, sources=_LEVEL_TAPES
````

Replace with:

````python
            self._instrument, start_epoch, end_epoch, sources=_LEVEL_TAPES
````

Must fail: `test_one_computation_reads_one_contract_through_a_roll`

##### M42 the load runs to now

File `src/booksmart/indicators/liquidity/historical_levels.py`. Find (once):

````python
            day_bounds(day - timedelta(days=LOAD_DAYS))[0], boundary
````

Replace with:

````python
            day_bounds(day - timedelta(days=LOAD_DAYS))[0], now
````

Must fail: `test_the_session_start_phase_never_carries_the_overnight`

##### M42b the load takes one minute past the boundary (equivalent)

File `src/booksmart/indicators/liquidity/historical_levels.py`. Find (once):

````python
            day_bounds(day - timedelta(days=LOAD_DAYS))[0], boundary
````

Replace with:

````python
            day_bounds(day - timedelta(days=LOAD_DAYS))[0], boundary + timedelta(minutes=1)
````

Equivalent: every test passes. Every window the references read is half-open at its end, so the boundary minute is read and never counted (Premise 46).

##### M43 the readiness check looks one minute early

File `src/booksmart/indicators/liquidity/session_references.py`. Find (once):

````python
    cursor = at.replace(second=0, microsecond=0) - timedelta(minutes=1)
````

Replace with:

````python
    cursor = at.replace(second=0, microsecond=0) - timedelta(minutes=2)
````

Must fail: `test_a_store_one_minute_short_is_not_ready`

##### M44 every phase goes live at the session start

File `src/booksmart/indicators/liquidity/session_references.py`. Find (once):

````python
    return _et(day, CASH_OPEN) if cash_opened else day_bounds(day)[0]
````

Replace with:

````python
    return day_bounds(day)[0]
````

Must fail: `test_each_phase_goes_live_at_its_own_boundary`

### Commit 11 (red, P6): `main` installs the references

#### 11.1 Create `tests/test_main_failed_auction_install.py`

````python
"""FAILED_AUCTION's install from ``main``: once per phase, never across a roll.

``_install_session_references`` is module level so these reach it without
building ``main()``; the AST arms pin the call site, the roll reset and the
provider's construction inside ``main()``
(tasks/book1-route-a-plan-2026-09-27.md, D14, D15 and D18).
"""

from __future__ import annotations

import ast
from datetime import date, datetime, timezone
from pathlib import Path

from booksmart import main
from booksmart.main import _install_session_references

_NOW = datetime(2026, 9, 25, 13, 31, 30, tzinfo=timezone.utc)
_PHASE = (date(2026, 9, 25), True)
_REFS = ["a reference"]


class _Provider:
    def __init__(self, refs, on_call=None) -> None:
        self._refs = refs
        self._on_call = on_call
        self.phases: list[tuple[date, bool]] = []

    async def session_references(self, phase, now):
        self.phases.append(phase)
        if self._on_call is not None:
            self._on_call()
        return self._refs


class _Runner:
    def __init__(self, accepts: bool = True) -> None:
        self.instrument = "GCZ6"
        self._accepts = accepts
        self.installed: list[list] = []

    def set_references(self, refs, *, at):
        self.installed.append(refs)
        return self._accepts


async def test_a_new_phase_is_installed_and_returned():
    provider, runner = _Provider(_REFS), _Runner()
    assert await _install_session_references(provider, runner, None, _NOW) == _PHASE
    assert (provider.phases, runner.installed) == ([_PHASE], [_REFS])


async def test_an_installed_phase_is_not_read_again():
    provider, runner = _Provider(_REFS), _Runner()
    assert await _install_session_references(provider, runner, _PHASE, _NOW) == _PHASE
    assert (provider.phases, runner.installed) == ([], [])


async def test_a_store_not_ready_leaves_the_phase_to_the_next_tick():
    provider, runner = _Provider(None), _Runner()
    assert await _install_session_references(provider, runner, None, _NOW) is None
    assert runner.installed == []


async def test_a_refused_install_leaves_the_phase_to_the_next_tick():
    provider, runner = _Provider(_REFS), _Runner(accepts=False)
    assert await _install_session_references(provider, runner, None, _NOW) is None
    assert runner.installed == [_REFS]


async def test_references_read_before_a_roll_are_not_installed_after_it():
    runner = _Runner()

    def roll() -> None:
        runner.instrument = "GCG7"

    provider = _Provider(_REFS, on_call=roll)
    assert await _install_session_references(provider, runner, None, _NOW) is None
    assert runner.installed == []


def _function(name: str) -> ast.AsyncFunctionDef:
    tree = ast.parse(Path(main.__file__).read_text(encoding="utf-8"))
    return next(
        node for node in ast.walk(tree)
        if isinstance(node, ast.AsyncFunctionDef) and node.name == name
    )


def _nonlocals(node: ast.AST) -> set[str]:
    return {name for n in ast.walk(node) if isinstance(n, ast.Nonlocal) for name in n.names}


def test_a_roll_forgets_the_installed_phase():
    roll = _function("_on_instrument_change")
    cleared = [
        n for n in ast.walk(roll)
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "failed_auction_phase" for t in n.targets)
        and isinstance(n.value, ast.Constant) and n.value.value is None
    ]
    assert cleared, "_on_instrument_change never sets failed_auction_phase = None"
    assert "failed_auction_phase" in _nonlocals(roll)


def test_the_session_monitor_installs_and_keeps_the_phase():
    monitor = _function("session_monitor")
    called = {
        n.func.id for n in ast.walk(monitor)
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
    }
    assert "_install_session_references" in called
    assert "failed_auction_phase" in _nonlocals(monitor)


def test_the_provider_is_built_without_the_heatmap_flag():
    built = next(
        n for n in ast.walk(_function("main"))
        if isinstance(n, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "historical_level_provider" for t in n.targets)
    )
    assert not any(
        isinstance(n, ast.Attribute) and n.attr == "hilo_enabled" for n in ast.walk(built.value)
    )
````

Verify (red: `main` has no `_install_session_references`):

````text
$ PYTHONPATH=src python -m pytest tests/test_main_failed_auction_install.py -q
> 1 error
> ImportError: cannot import name '_install_session_references' from 'booksmart.main'
````

Stage: `git add tests/test_main_failed_auction_install.py`

Commit message:

````text
test(main): pin the failed auction install

Red. The arms pin one install per phase, a retry while the store is
not ready or seeding refuses, no install across a roll, and, in main()
itself, the session monitor's call, the roll reset and a provider that
no longer waits on the heatmap flag.
````

### Commit 12 (green, P6): `main` installs the references

#### 12.1 Edit `src/booksmart/main.py`

Find (once):

````python
    if last is None or session_changed:
        return True
    return (now - last).total_seconds() >= _HILO_FALLBACK_RECOMPUTE_SECONDS


async def _unseed_then_roll(
````

Replace with:

````python
    if last is None or session_changed:
        return True
    return (now - last).total_seconds() >= _HILO_FALLBACK_RECOMPUTE_SECONDS


async def _install_session_references(provider, runner, installed, now):
    """Install FAILED_AUCTION's references once per phase; returns the phase installed.

    ``installed`` comes back unchanged while the store is not ready, while
    seeding refuses the install, or when a roll lands during the read.
    """
    from .indicators.liquidity.session_references import reference_phase

    phase = reference_phase(now)
    if phase == installed:
        return installed
    instrument = runner.instrument
    refs = await provider.session_references(phase, now)
    if refs is None or runner.instrument != instrument:
        return installed
    return phase if runner.set_references(refs, at=now) else installed


async def _unseed_then_roll(
````

#### 12.2 Edit `src/booksmart/main.py`

Find (once):

````python
    # Rolls up persisted minute bars off the hot path, so it needs both bar
    # persistence and the feature flag. Otherwise None, and the heatmap candidate
    # cache stays empty.
    historical_level_provider = (
        HistoricalLevelProvider(bar_repo, active_symbol, heatmap_config)
        if (bar_repo is not None and heatmap_config.hilo_enabled)
        else None
    )
    last_hilo_recompute: datetime | None = None
````

Replace with:

````python
    # Rolls up persisted minute bars off the hot path, so it needs bar persistence.
    # FAILED_AUCTION reads its references here too, so hilo_enabled gates only the
    # heatmap candidates, inside compute().
    historical_level_provider = (
        HistoricalLevelProvider(bar_repo, active_symbol, heatmap_config)
        if bar_repo is not None
        else None
    )
    last_hilo_recompute: datetime | None = None
    failed_auction_phase: tuple[date, bool] | None = None
````

#### 12.3 Edit `src/booksmart/main.py`

Find (once):

````python
        nonlocal active_instrument, active_symbol, last_hilo_recompute
````

Replace with:

````python
        nonlocal active_instrument, active_symbol, last_hilo_recompute, failed_auction_phase
````

#### 12.4 Edit `src/booksmart/main.py`

Find (once):

````python
            episode_runner.reset(new_sym)
````

Replace with:

````python
            episode_runner.reset(new_sym)
            failed_auction_phase = None
````

#### 12.5 Edit `src/booksmart/main.py`

Find (once). The two lines together are unique; `nonlocal last_hilo_recompute` alone occurs three times:

````python
        nonlocal last_hilo_recompute
        tracked_session: str | None = None
````

Replace with:

````python
        nonlocal last_hilo_recompute, failed_auction_phase
        tracked_session: str | None = None
````

#### 12.6 Edit `src/booksmart/main.py`

Find (once):

````python
                except Exception:
                    logger.warning("hilo.recompute_failed", exc_info=True)
````

Replace with:

````python
                except Exception:
                    logger.warning("hilo.recompute_failed", exc_info=True)

            # FAILED_AUCTION's references, once per phase. Guarded because an
            # exception escaping this loop would end it.
            if historical_level_provider is not None:
                try:
                    failed_auction_phase = await _install_session_references(
                        historical_level_provider, episode_runner, failed_auction_phase, now
                    )
                except Exception:
                    logger.warning("failed_auction.install_failed", exc_info=True)
````

Verify:

````text
$ PYTHONPATH=src python -m pytest tests/test_main_failed_auction_install.py -q
> 8 passed
$ PYTHONPATH=src python -m pytest tests/test_main_snapshot_scheduling.py -q
> 47 passed
$ PYTHONPATH=src python -m pytest tests/test_roll_broadcast.py -q
> 6 passed
$ python -m ruff check --no-cache src/booksmart/main.py tests/test_main_failed_auction_install.py
> All checks passed!
````

Stage: `git add src/booksmart/main.py`

Commit message:

````text
feat(main): install failed auction references per phase

The session monitor installs each phase's references once, retrying on
its 30 s tick until the store is ready and seeding is over, and a roll
forgets the installed phase. The provider is now built whenever bars
persist; hilo_enabled still gates the heatmap candidates in compute().
````

#### 12.7 Mutants

Test command for every mutant here: `PYTHONPATH=src python -m pytest tests/test_main_failed_auction_install.py -q`. Every mutant is in `src/booksmart/main.py`.

##### M33 a refused install is marked installed

Find (once):

````python
    return phase if runner.set_references(refs, at=now) else installed
````

Replace with:

````python
    runner.set_references(refs, at=now)
    return phase
````

Must fail: `test_a_refused_install_leaves_the_phase_to_the_next_tick`

##### M34 references read before a roll are installed after it

Find (once):

````python
    if refs is None or runner.instrument != instrument:
````

Replace with:

````python
    if refs is None:
````

Must fail: `test_references_read_before_a_roll_are_not_installed_after_it`

##### M35 a roll keeps the installed phase

Find (once):

````python
            episode_runner.reset(new_sym)
            failed_auction_phase = None
````

Replace with:

````python
            episode_runner.reset(new_sym)
````

Must fail: `test_a_roll_forgets_the_installed_phase`

##### M36 the session monitor doesn't declare the phase nonlocal

Find (once):

````python
        nonlocal last_hilo_recompute, failed_auction_phase
        tracked_session: str | None = None
````

Replace with:

````python
        nonlocal last_hilo_recompute
        tracked_session: str | None = None
````

Must fail: `test_the_session_monitor_installs_and_keeps_the_phase`

##### M36b the session monitor never installs

Find (once):

````python
                try:
                    failed_auction_phase = await _install_session_references(
                        historical_level_provider, episode_runner, failed_auction_phase, now
                    )
                except Exception:
````

Replace with:

````python
                try:
                    pass
                except Exception:
````

Must fail: `test_the_session_monitor_installs_and_keeps_the_phase`

##### M47 an installed phase is read again

Find (once):

````python
    if phase == installed:
        return installed
````

Replace with:

````python
````

Must fail: `test_an_installed_phase_is_not_read_again`

##### M48 a store that isn't ready installs nothing, and says it did

Find (once):

````python
    if refs is None or runner.instrument != instrument:
````

Replace with:

````python
    if runner.instrument != instrument:
````

Must fail: `test_a_store_not_ready_leaves_the_phase_to_the_next_tick`

##### M49 the provider waits on the heatmap flag again

Find (once):

````python
        if bar_repo is not None
        else None
````

Replace with:

````python
        if bar_repo is not None and heatmap_config.hilo_enabled
        else None
````

Must fail: `test_the_provider_is_built_without_the_heatmap_flag`

### After commit 12

Verify, and put the whole output in the report:

````text
$ git log --oneline main..failed-auction
> feat(main): install failed auction references per phase
> test(main): pin the failed auction install
> feat(levels): read failed auction references per phase
> test(levels): pin failed auction's session references
> feat(episodes): feed failed auction from runner minutes
> test(episodes): pin failed auction through the runner
> feat(episodes): add the failed auction detector
> test(episodes): pin the failed auction detector
> feat(ledger): weigh failed auction at 0.10
> test(ledger): pin the failed auction weight
> refactor(census): move session references into src
> refactor(products): move expected_open_minutes into products.base
$ git diff --stat main...failed-auction -- config skills alembic frontend deploy docker-compose.yml docker-compose.dev.yml docker-compose.staging.yml Dockerfile; echo "exit=$?"
> exit=0
$ git grep -n -e signal_capture -e tape_coverage -- scripts/failed_auction_census.py; echo "exit=$?"
> exit=1
````

The log must list exactly these twelve subjects, in this order (newest first), and nothing else. The diff command must print nothing before `exit=0`, and the grep nothing before `exit=1`.

**The caller's gates**, which don't fit a 30 s leg and are not the implementer's: `PYTHONPATH=src python -m pytest tests -q` (C7), `python -m ruff check --no-cache src scripts tests` (C8), and `python scripts/vale_changed.py` over this plan. The caller also re-runs the mutant tables above on the branch head if the implementer's report is missing a row (C12).

## Operator questions

Three questions whose answer is what the trader reads or trades, so each is the operator's. The Steps build the default for each, so none of them blocks the work; an answer other than the default is a follow-up task, not an edit to these twelve commits. Separately, the go in words for the whole plan is the operator's (AGENTS.md: a written plan ends the work).

### Q1. What the card says about the level

**Default, built by the Steps:** no card change (anti-goal). A card confirmed by this type reads `EPISODE FAILED AUCTION <code> - SHORT <instrument>` for a high (LONG for a low), then `Gate score`, `Time`, `Level` with the reference's price, the NEWLY LIVE rider ("a bias reading, not a trade instruction. No entry, stop or target is computed for it"), and the reasoning line `Confirmed by FAILED_AUCTION PROMOTED at <price>, <N>s old.` (Premise 50; `formatters.py:533-590`; `episode_emission.py:85-88`). The card doesn't say which reference failed: overnight high, prior week high and the rest all read the same.

| option | what the trader sees | what it takes |
|---|---|---|
| A. No change | the card above | nothing |
| B. Name on the Level line | `Level: 4,210.5 (overnight high)` | the name carried through `EvidenceContribution`, `EpisodeEmission`, `to_signal` and the formatter, which carry no name today (Premise 53), and a wording rule for coinciding references merged as `a+b` (D16) |
| C. Name in the header | `EPISODE FAILED AUCTION OVERNIGHT HIGH <code> - SHORT <instrument>` | the same plumbing as B plus a header rule; the header is what the thread list previews (`formatters.py:556-557`), so only C shows the name before the card is opened |

None of the three changes what fires or when. **Recommendation: A for this task.** If the trader needs the name, B as its own task afterwards: it keeps the header the same shape as every other episode type's, and the price is already on the Level line.

### Q2. Stop and target geometry

**Default, built by the Steps:** none, as for every episode emission today. `EpisodeEmission` carries no entry, stop or target (Premise 12), `to_signal` leaves out `status` on purpose so an emission never enters the stop and target lifecycle (Premise 59), and the rider tells the trader so. No ruling fixes geometry either way (W30).

| option | what it means | what it takes |
|---|---|---|
| A. None | the card stays a bias reading | nothing |
| B. B1's geometry | entry at the open of the minute after the reclaim, stop beyond the probe's extreme and never tighter than two thirds of a T3, target 2 R, four-hour limit (`docs/strategy-library/B1.md:57-61`) | geometry fields on the emission (Premise 12); the probe's extreme, which the episode row doesn't store (Premise 58); a stop buffer, which no source gives (`B1.md:80`); a lifecycle for an emission with a status (Premise 59); card rows |
| C. DIR-4's target, the other side of balance | fade to the far edge of the balance area | a bar definition of balance, which doesn't exist yet and belongs to VP R6 (`B1.md:78`) |
| D. OPS-2's exit | leave when price loses the reclaimed level again | a model of an open position, which no emission has (Premise 59) |

B1 records whether fading a failed auction pays after costs as not measured (`B1.md:123`), and the Tower replay that would score it is queued to run after this work (W50). **Recommendation: A.** B becomes a separate plan once the Tower replay has scored the failed auction net of costs; C and D wait on a balance definition and a position model respectively.

### Q3. Late cards from a replayed confirmation

**Default, built by the Steps (D32):** a reference installed 2 to 3 minutes after its boundary replays the minutes it missed (D6), and a confirmation found in that replay can arm and send a card then, 2 to 3 minutes after its reclaim closed (Premises 26 and 37). The events in reach are the first failed events that reclaim within 180 s of their reference going live: ES 9 of 65 overnight and 3 of 146 on the other references, GC 12 of 89 and 24 of 430, NQ 14 of 60 and 6 of 148 (Premises 30 and 60). That is an upper bound on late cards: one FAILED_AUCTION, at 0.10, can't reach any product's threshold alone (Premise 63), so a late card also needs other evidence on the same side.

On such a card, `Time` is the reclaim's close, so the trader can see the delay only by comparing it with the clock; the reasoning's "N s old" counts from the replayed stamp and reads near zero (Premise 54).

| option | effect | what it takes |
|---|---|---|
| A. Keep | the late card is sent, with its true reclaim time | nothing |
| B. A staleness hold at emission | a decision stamped more than N seconds before the wall clock is held, not sent | a wall-clock check in `EpisodeEmissionService.on_armed` (`episode_emission.py:275-336`), which reaches every episode type, so its own task with its own N; batch 0927's `feed_age_hold` holds on the bridge feed's age and doesn't cover this (W40) |
| C. Replay state only | the replay sets each reference's state but files nothing that resolved before the install | a change to D6 and D7b; those events never reach the ledger or `pattern_episodes`, so the live rows fall short of what the census counted |

**Recommendation: A**, with the caveat above stated to the trader: a FAILED_AUCTION card whose Time is two or three minutes behind the clock is a replayed confirmation, not a delayed feed.

## Risks and escalation

**High-risk surface: yes. This plan changes the live signal and emission path.** A new episode type files ledger rows on all three products, and episode emission is armed on all three (Premise 13), so after the deploy a FAILED_AUCTION can be the confirmation that sends a card to the trader. It also writes a new `episode_type` into `pattern_episodes` (no migration, Premise 47). What follows from that:

- **The full mutation routine is in the Steps** (C12): 55 mutants at the seams a user observes (the returned episodes, the recorded rows, the installed references), each already run once by the simulation (Premise 44). The implementer re-runs every one and reports it row by row.
- **A code review is needed before the merge to `main`.** Need check: the change reaches the running system and a trader's phone, so it qualifies. Route: `opus-code-reviewer` over `main..failed-auction`, scoped to the fifteen changed files and their direct callers and callees (`runner.py`'s ledger cycle, `ledger.py`'s `weight_for`, `episode_emission.py`, and `main.py`'s `session_monitor` and `_on_instrument_change`).
- **The deploy is an image rebuild and nothing else**: no `config/`, `skills/` or `.env.prod` edit (D19, C11), so nothing on a live mount moves ahead of the image. It goes through `scripts/deploy.ps1`, which is the caller's.
- **The go in words is the operator's**, and so are the answers to Q1 to Q3. The caller dates FROZEN before the first implementation commit, and at the merge allocates a `Dnnn` row in `docs/work-inventory.md`, because a new type that can send a card changes system behaviour.
- **No STOP condition fires on the plan as written**: no Python Rithmic path, no change to `BaseFeed` or `BaseOptionsFeed`, no `.env` write, and the census lines that go are moved into `session_references.py`, not deleted (Deliverable 2). If any Find doesn't match exactly once, or a red commit fails for a reason other than the one its Verify names, that is a stop for the implementer, not something to adapt.

**Restarts.** A process start empties the detector's buffer and its retired set, and nothing restores ledger or detector state (Premise 35). Starts inside a session run at about 1.2 a session (Premise 34). So after a start the phase is installed from the store at the next 30 s tick with nothing to replay: a probe in flight at the restart is lost, and a reference that already promoted that day can promote a second time. Every episode type has the same gap today (W42). The caller files a `docs/work-inventory.md` follow-up at the merge, triggered when the D506 weekly review finds two FAILED_AUCTION promotions at one reference on one trading day.

**Seeding windows.** While `SEEDING_ACTIVE` is set, no minute closes and no row is recorded (Premises 5 and 36), so a probe inside the startup seed or the `reseed_svi` pass near 18:00 ET is missed, as for every type. `set_references` refuses during seeding and the next tick installs (W39); `reseed_svi` runs next to the session-start install, so that install is the one most likely to wait a tick or two.

**Late cards from a replayed confirmation.** Q3. The default sends them; the trader should know how to recognise one.

**The references' database read.** Each install reads 14 days of one contract's minutes, about 14,000 rows per product (W50), twice a trading day per product, and while a phase isn't ready, for at most its 600 s fallback, each 30 s tick costs one `latest_epoch` query. The computation runs in `asyncio.to_thread` (D17), but the read's time on the live database was not measured. A slow read only delays the install, which the replay covers (D6); a failed one logs `failed_auction.install_failed` and the next tick retries (D30).

**Branch overlap with batch 0927.** Its hunks sit in regions route A doesn't edit (Premise 52, W27). Whichever branch merges second re-runs the C1 to C6 file counts and the whole-tree ruff before its merge.

**Implementer timing.** The simulation's slowest command took 5.7 s (Premise 57), but an earlier run saw a first cold test run take 14 to 27 s (Premise 42). If Cline kills a command at 30 s, the step says to run it once more; a second kill is a stop, reported with the command.

**The full suite is the caller's.** At the simulated head it printed `8744 passed, 1 skipped, 26 deselected` in 272 s (W51), which is too long for a Cline leg by a factor of nine; C7 is the caller's own run on the real branch.

**Structural tests in `tests/test_main_failed_auction_install.py`.** Five of its eight tests call `_install_session_references` and assert on what it returns and what it installs. The other three parse `main.py` and check the wiring inside `main()`, which is too large to build in a test: the provider built without `hilo_enabled`, the helper called from `session_monitor`, and `failed_auction_phase = None` in `_on_instrument_change`. They will need an edit if `main()` is restructured; that is accepted as the only way to pin wiring that lives inside a nested function (Premise 39).

**A template key later.** None ships now (D19). Anyone adding `weight_failed_auction` to a template must deploy the image that declares it first, or the product crash-loops on start (Premise 10).

**What to watch after the deploy.** The D506 weekly review is where FAILED_AUCTION's first live weeks are read: its PROMOTED rows per session against the census's 2.85 on ES, 2.81 on NQ and 4.25 on GC (W25), its INVALIDATED count at about 2.2 to 2.7 a session (Premise 33), and any duplicate promotion from a restart.

## Working notes

Citations are against `c6a2f8d2` (source identical to `56cfc7aa`).

- **W1 Episode framework.** `src/booksmart/episodes/base.py`: `EpisodeDetector.open_candidate` raises on a naive stamp and stamps the session bucket; `advance` and `resolve` call `_require_open` and `_require_forward`; `resolve` returns an `EpisodeEvent`. Every verdict (PROMOTED, INVALIDATED, EXPIRED) is a row.
- **W2 Runner.** `src/booksmart/episodes/runner.py`: detectors built in the constructor (148-183); `reset` 198-225; `reset_daily` 228-273; `drain` 276-299; `on_trade` 521-581 (minute guard 527-535, out-of-order guard 536-542, then `self._close_at = at; self._close_price = event.price`); `_close_minute` 583-609 with `closed_at = (open_minute + 1) * 60`. The runner tracks only the minute's close today; FAILED_AUCTION needs the minute's high and low too.
- **W3 Ledger.** `src/booksmart/episodes/ledger.py`: `_WEIGHT_FIELDS` 39-46 (six entries); `LedgerConfig` weights 73-80; `weight_for` 187 raises for an unknown type with the message "a new detector adds its weight to LedgerConfig and to EpisodesTemplate together"; `filing_side` 346; `_fresh_confirmation` 470; `_signed_weight` 543. INVALIDATED files `-w * 0.5`, EXPIRED files nothing. Emission needs conviction at or above threshold and the newest positive contribution within 900 s with no newer negative.
- **W4 Template.** `src/booksmart/products/templates.py:232-257` `EpisodesTemplate`; `_section` rejects unknown keys (the crash-loop hazard). `src/booksmart/config.py:576` `_pick` uses `getattr(section, name, None)`, so a `LedgerConfig` field with no matching template field falls back to the dataclass default and doesn't crash; `load_episodes_config` at 704.
- **W5 Emission and card.** `src/booksmart/signals/episode_emission.py`: `EpisodeEmission` carries no geometry; `to_signal` sets `trigger` and `episode_type` to `confirming_type`; the level is `fresh.level_price`. `src/booksmart/telegram/formatters.py:533-609`: the header is `EPISODE {episode_type.replace('_',' ')}` plus ` FADE` when the confirming side differs from the signal side, and `EPISODE_NEWLY_LIVE_RIDER` is appended. With no code change the header reads `EPISODE FAILED AUCTION`.
- **W6 Provider.** `src/booksmart/indicators/liquidity/historical_levels.py` (511 lines): four families (session, daily, weekly, monthly), `candidates()`, `repoint()`, `refresh(mid)`. Built in `src/booksmart/main.py:2668-2673` only when `bar_repo` exists and `hilo_enabled` is true (true on all three templates). Refreshed by `_recompute_historical_levels` (2684-2701) at startup, on a session-group change, or on the 6 h fallback (`_HILO_FALLBACK_RECOMPUTE_SECONDS`, 252; `_hilo_recompute_due`, 255) inside the 30 s session_monitor loop (5939-5981).
- **W7 Roll path.** `src/booksmart/main.py:2734-2763` `_on_instrument_change`: `episode_runner.reset(new_sym)`, `heatmap.set_historical_candidates([])`, `provider.repoint(new_sym)`, `last_hilo_recompute = None`.
- **W8 Bars.** `src/booksmart/feeds/bars/repository.py`: `load_range` inclusive, degrades to `[]`; `load_front_month_range` does a volume race; `latest_epoch(instrument, *, sources)`; `_source_filter` raises on empty sources. `src/booksmart/feeds/bars/feed.py:133-240`: `_on_bar` upserts, `_persist_closed(newest_epoch)` writes bars strictly between `_persisted_through` and newest. `config.py` there: `persist` default True, `lookback_hours` 16.
- **W9 Persistence lag (measured 2026-09-27).** A bar that starts at minute M is first inserted about 120 s after M (`created_at - timestamp`; `created_at` is outside `_UPSERT_COLUMNS`, so it is the first insert). The 16:59 ET bar lands about 18:01 ET; the 09:29 ET bar about 09:31 ET. Every recent row carries `source='history'` because upsert overwrites `source` (a first query filtered on `source='live'` and returned 0 rows; that zero was the filter, not the data).
- **W10 Census semantics** (`scripts/failed_auction_census.py`, 1329 lines; `references()` 306-359, `probe_events()` 365-416, `run_product` 808-856). `inside` is strict. A probe is a bar whose depth past the level is at least `gate - EPS` while the previous close was inside; the initial state is the last close before `live_from`, else the first live bar's open. It fails when a bar k+1 within 3 closes back inside and `(reclaim bar end - probe bar start) <= 600 s`. **Corrected 2026-09-27T17:46Z:** the probe bar itself is `follow[0]` (k=0), so a failed probe reclaims on the probe bar or on either of the next two bars; "k+1 <= 3" counts the probe bar as the first of the three. First is keyed `(level, day, ref.name)`. `trading_day = (ET + 6 h).date()`; `day_bounds = [18:00 ET of day-1, 17:00 ET of day)`. Coverage gate 0.95 through `expected_open_minutes`. Overnight is live from 09:30 ET; the other references from 18:00 ET. Imports: `expected_open_minutes` from `scripts/tape_coverage.py:44` (a script; `src` can't import it), and `prior_cash_session_extremes`, `CASH_OPEN`, `CASH_CLOSE`, `ET_TZ`, `Extremes` from `src/booksmart/research/signal_capture.py` (34-35, 105, 316).
- **W11 Store.** `EpisodeLogModel` (`src/booksmart/core/models.py:266-307`): `episode_type` is Text, `priors` and `observed` JSONB, with no check constraint on the type. `episode_event_to_row_dict` 815-843. No migration is needed.
- **W12 Scorers.** `scripts/score_episode_outcomes.py`, `score_episode_followthrough.py`, `score_ledger_output.py`, `replay_ledger.py`, `de_population_census.py`, `src/booksmart/research/episode_population.py` and `research/episode_outcomes.cell_key` group by the `episode_type` string. The only type-aware seam is `LedgerConfig.weight_for` (used by `replay_ledger.py`), which the new weight covers.
- **W13 Frontend.** `frontend/src/types/events.ts:501` types `episode_type` as a string; the tape badge is generic. `frontend/src/services/mock/fixtures/events.ts:994` comment says "all six shipped episode_type values"; informational, no change.
- **W14 Episode unit, decided (ii).** Each probe of a live reference opens a candidate: side is the fade side (SHORT for a high, LONG for a low), `level_price` is the reference price, `opened_at` is the probe bar's start. PROMOTED at the reclaim bar's close when the reclaim falls within 3 bars (probe bar inclusive: the probe bar, or either of the next two; **corrected 2026-09-27T17:46Z**, the earlier "bars k+1..k+3" read the index as excluding the probe bar) and `closed_at - opened_at <= 600 s`; INVALIDATED otherwise. The first PROMOTED retires that reference for the trading day. Rejected (i), every failed probe promoting, because a chop around one level would stack ledger weight and the census validated first events only.
- **W15 Stop-run model.** `src/booksmart/episodes/detectors/stop_run_reclaim.py`: `RECLAIM_WINDOW_BARS = 3`, `RECLAIM_WINDOW_S = 600.0`, `_close` resolves then removes, `reset(*, at, new_instrument=None)` resolves everything in flight INVALIDATED with the stamp clamped forward, `_expire` stamps at the deadline. The new detector copies this shape.
- **W16 Roll.** References are computed from the live contract's own bars behind the 0.95 coverage gate, so on the roll day each is None and the next day prior day and prior week are None. `repoint` clears them and `runner.reset` invalidates in-flight candidates. Rejected: basis adjustment (a second price model) and a history backfill of the new contract (a write path).
- **W17 Census timing table** (`tasks/book1-census-events.csv`): ES overnight loses 11 of 65 first events (17%) if the reference arrives only after its last bar is persisted (about 09:31 ET) with no replay. A late-installed reference must replay the bars it missed. **Superseded 2026-09-27T17:46Z by W24**: the 11 of 65 counted on the probe stamp; the quantity that matters is whether the RECLAIM close falls inside the install lag, which W24 re-measures (ES overnight 9 of 65). The conclusion (replay is needed) stands.
- **W18 Late-reference design (open, being decided).** Candidates: (a) the detector keeps its own closed-minute buffer since the trading-day start and replays from `live_from` when a reference is installed late; (b) the overnight window computed from the runner's own minutes; (c) install only once the window's last bar is in the DB.
- **W19 Emission armed** on all three templates (`config/templates/*.yaml` `episodes.emission_enabled: true`; thresholds GC 0.36, ES 0.40, NQ 0.32). Read only.
- **W20 Ledger test pins.** `tests/episodes/test_ledger_config.py:313` `assert len(declared) == 6` becomes 7 (an assert edit, expected for a new type, not change-detector evidence); the weights literal at 347-354 gains `"FAILED_AUCTION": 0.10`.
- **W21 W18 decided: replay from the detector's own buffer.** The detector keeps the runner's closed minutes (OHLC, maxlen 1440) for the current trading day and replays from each newly installed reference's `live_from`. Rejected (b), the overnight window from the runner's own minutes, because it computes only one of four families and a restart mid-session leaves it empty exactly like (a); rejected (c), install-without-replay, because W24 measures 9 of 65 ES overnight first events lost. A restart empties the buffer; that divergence is recorded under Risks. Seeding the buffer from the database was rejected: DB bars are `minute_bars` rows written by the bar feed (**corrected 2026-09-27T18:08Z**: the table is `public.minute_bars`, not `booksmart_data.minute_bars`; see W41), while the runner's minutes are built from trades inside `on_trade`, two sources whose OHLC can differ at a boundary.
- **W22 Readiness and trigger.** Phase is `(trading_day(now), now >= 09:30 ET)`. The boundary for the phase is 09:30 ET when the phase says cash has opened, else `day_bounds(day)[0]` (18:00 ET of the day before). References for a phase are computed once the store holds the live contract's last open minute before the boundary: `latest_epoch(instrument, sources=_LEVEL_TAPES) >= epoch(last_open_minute_before(hours, boundary))`. The cheap `latest_epoch` check runs first; the 30 s `session_monitor` tick retries until ready; a roll clears the installed phase.
- **W23 Expiry boundary.** The census counts a reclaim with `reclaim end - probe start <= 600` (inclusive). The stop-run detector's `_expire` uses `at >= lapsed`, which would expire a candidate whose reclaim bar closes exactly at 600 s before the bar is seen. The new detector processes the bar first and expires with a strict `>`: a bar closing at `opened_at + 600` can still promote.
- **W24 Early-event table (measured 2026-09-27 from `tasks/book1-census-events.csv`).** First failed events whose reclaim close falls within 180 s of the reference's `live_from`, which is what an install lagging the boundary by the W9 persistence delay plus one 30 s tick would miss without replay: ES overnight 9 of 65, other references 3 of 146; GC overnight 12 of 89, other 24 of 430; NQ overnight 14 of 60, other 6 of 148.
- **W25 Live-opened probe volume (measured 2026-09-27, same CSV).** Gate probes up to and including the first failed per (day, reference): ES 74 sessions, 211 promoted and 168 invalidated (2.85 and 2.27 per session); GC 122 sessions, 519 and 333 (4.25 and 2.73); NQ 74 sessions, 208 and 159 (2.81 and 2.15). So each session files about 2.2 to 2.7 INVALIDATED rows at `-0.10 * 0.5 = -0.05` on the fade side.
- **W26 D1b INVALIDATED is kept as the no-reclaim verdict.** EXPIRED would mislabel a probe that held outside (the stop-run precedent resolves no-reclaim as INVALIDATED at `stop_run_reclaim.py` 276-286 and 408-410). The -0.05 filing can veto a same-side confirmation through `_fresh_confirmation`; that is the ledger working as designed for every other type.
- **W27 Branch overlap.** Batch 0927 (unmerged, scratchpad diffs a and b): `ledger.py` gains `_argues_for_the_other_side` after `_FUTURE_TOLERANCE_S` and rewrites `filing_side`; `products/base.py` gains a hunk near 304 in `GCOptionSymbology`; `main.py` gains hunks near 684, 3597-3621 and 5884; `tests/episodes/test_episode_runner.py` edits 3145 and 3202. Route A touches `ledger.py` at `_WEIGHT_FIELDS` and the `LedgerConfig` weights (different lines), `products/base.py` after `MarketHoursSpec` (line 196, a separate region), `main.py` in `_on_instrument_change` and `session_monitor` (2734-2763, 5939-5981; batch 0927's 5884 hunk is inside the specialist loop, not session_monitor), and adds new test files rather than editing `test_episode_runner.py`. Textual conflicts are not expected; a merge resolves by keeping both sides.
- **W28 Census names still used after the move** (grep over `scripts/failed_auction_census.py`): MinuteRow, Ref, `_et`, trading_day, day_bounds, in_window, group_by_day, expected_minutes, references, PIT_WINDOW (1310), COVERAGE_MIN (789, 982, 1311), SESSION_START (430, 444, 445, 1298). Not needed back: LOOKBACK_DAYS, SESSION_END, ET_TZ, Extremes, prior_cash_session_extremes and the private helpers. `contract_for` (218-223) and `probe_events` (365-416) stay in the census. `tests/scripts/test_failed_auction_census.py` loads the census by path and reaches MinuteRow, Ref, group_by_day, in_window, references, trading_day, contract_for, probe_events and census-only names, monkeypatching only `get_product` and `query`.
- **W29 Import cycle (superseded by W34 as a design input; the cycle finding itself stands).** `src/booksmart/research/signal_capture.py` imports only `core.market_hours`, `research.episode_outcomes` and `research.signal_outcomes`; none of them imports `indicators.liquidity`, so `indicators/liquidity/session_references.py` importing `research.signal_capture` creates no cycle.
- **W30 Rulings correction.** `tasks/operator-rulings.md` entry of 2026-09-27 (about line 9414) records "confirm the edge first, then optimise stops and targets" as thinking aloud that rules nothing. No ruling freezes geometry; "322a866a" is not a ruling and must not be cited. Stop and target geometry is simply the operator's call.
- **W31 Coordination.** Row 16 (`bs-vp-upgrade`) and CON-5 will read the same provider method; route A adds `session_references` and leaves `candidates()` unchanged, so the heatmap grid does not move. The Tower replay (`tasks/tower-autodesk-2026-09-23.md:292`, paused) imports `probe_events` from the census by path; it stays importable and unchanged.
- **W32 Revision.** HEAD moved to `78562918` at 2026-09-27T17:57Z; `git diff --name-only 587a5f23 HEAD -- src scripts tests config skills` printed nothing before its sentinel, and the five new commits touch `tasks/` only. Every code citation here holds at `78562918`.
- **W33 Baseline counts (measured 2026-09-27, file-scoped, warm):** `tests/episodes/test_ledger_config.py` 48 passed; `tests/episodes/test_stop_run_reclaim.py` 51; `tests/scripts/test_failed_auction_census.py` 66; `tests/scripts/test_tape_coverage.py` 7; `tests/test_historical_levels.py` 23; `tests/feeds/bars/test_bar_repository_sources.py` 15; `tests/episodes/test_episode_runner.py` 119; `tests/test_main_snapshot_scheduling.py` 47. Warm runs take 4 to 5 s; the first cold run in a fresh tree took 14 to 27 s, close to the 30 s cap.
- **W34 W29 is WRONG as a design input (2026-09-27).** The cycle check in W29 is correct, but `src/booksmart/research/__init__.py` says "Offline measurement over stored history. No live component imports this." A live module importing `research.signal_capture` breaks that boundary. Replaced by D2: `session_references.py` is self-contained and carries its own `prior_window_extremes(rows, at, CASH_OPEN, CASH_CLOSE)`, which the census already defines and which computes the same pair as `prior_cash_session_extremes` (the latter keeps the last ET date whose 16:00 close is at or before `at`, and takes the extremes of that date's 09:30 to 16:00 bars; the census helper does the same over MinuteRow). The census then stops importing `ET_TZ`, `Extremes` and `prior_cash_session_extremes`.
- **W35 GC pit.** The census computes `prior_rth` for every product and adds `pit` for GC only (census `references()`, the `if pit:` branch near 340). Route A's ruling says the pit window replaces RTH on GC, so the provider drops the two `prior_rth_*` keys when the root is GC. GC then carries eight references (pit high and low in place of prior RTH), like ES and NQ.
- **W36 Readiness fallback.** The census computes references from what is stored, so a hole in the last minutes before the boundary would hold the readiness check false for the whole phase. The provider installs anyway once `now >= boundary + 600 s`, computing from what is stored, which is exactly what the census would have seen.
- **W37 tape_coverage F401.** After `expected_open_minutes` moves to `products/base.py`, `scripts/tape_coverage.py:23` must import it from there and no longer import `MarketHoursSpec`, which nothing else in that script uses (ruff F is selected, `pyproject.toml:95`). `timedelta` stays used.
- **W38 Census `row.bar()`.** `MinuteRow.bar()` returns a research `Bar`; the census calls it once, at 814 in `run_product`, and `references()` called it for the history list. The moved MinuteRow drops `bar()` (the live module must not import research), `references()` passes the rows straight to `prior_window_extremes`, and census 814 builds the `Bar` itself.
- **W39 Seeding.** `runtime_flags.SEEDING_ACTIVE` is set by the startup seed (`backfill/seeder.py:138`, cleared 204) and by `reseed_svi` (397, cleared 418), which runs after the daily session reset near 18:00 ET, about when the (D, False) phase installs. `runner.on_trade` returns early while it is set (runner 523), so no minute closes during seeding, and `runner._record` drops every row while it is set (646). A replay run during seeding would open and resolve candidates whose rows are dropped and would retire a reference with no row. Decided: `set_references` returns `False` without touching any state while seeding is active, and main marks the phase installed only on `True`, so the 30 s tick installs it after seeding ends.
- **W40 Late cards.** `EpisodeEmissionService.on_armed` and `EpisodeEmitter.build` read `decision.at` and never compare it with the wall clock (`signals/episode_emission.py` 152-203 and 275-336), so a confirmation replayed at install time can arm and emit about 2 to 3 minutes after its reclaim. Batch 0927 adds a `feed_age_hold` to `on_armed` (scratchpad diff a), which holds on the BRIDGE feed's age, not on the decision's age; it does not change this. Kept, recorded under the operator section as a decided and reversible coding choice.
- **W41 Schema and sources (measured 2026-09-27).** `information_schema.tables` returns `minute_bars` in `public` only. `select source, count(*) from public.minute_bars group by 1` returned two sources, `history` 420695 and `live` 59326, so a load filtered on `_LEVEL_TAPES` (history and live) reads every row the census reads (the census `load_bars` has no source filter).
- **W42 Restarts (measured 2026-09-27).** Changes of the `seed.replay_rows` gauge in `public.system_metrics` over 28 days, an upper bound on process starts: ES 31, GC 32, NQ 32. The GC list printed in ET shows 8 of the 32 inside the weekend or daily close (Sat 09-05 three times, Sun 08-30 14:06, Sat 09-12, Sat 09-19, Sun 09-20, Sun 09-27), so about 24 starts fell inside a trading session, about 1.2 per session. A start empties the detector buffer and its retired set, so a reference that already promoted that day can promote again. The ledger has no restore path either (grep for `restore|rehydrate|load_recent` under `src/booksmart` finds nothing in `episodes/`), so every episode type already starts from an empty ledger after a restart; the new type inherits that property rather than adding a new one. Recorded under Risks with a work-inventory follow-up.
- **W43 D7b Install replay groups by stamp.** `set_references` sorts the replayed events by `resolved_at` and calls `_record` once per distinct stamp, so each stamp is one ledger cycle, exactly as the live path would have filed it bar by bar. One `_record` call for all replayed events would evaluate the ledger once at the newest stamp and lose the intermediate evaluations.
- **W44 D8b Deadline and state rules.** A candidate's deadline is `min(opened_at + 600 s, ref.live_until)`. On each closed bar: a candidate whose deadline is earlier than the bar's close resolves INVALIDATED at the deadline first; otherwise a close strictly inside the level promotes at the bar's close; the third bar (probe bar included) without an inside close resolves INVALIDATED at that bar's close. The inside state after each bar is `inside(close)`. A bar starting before `live_from` only sets the state; a bar starting at or after `live_until` is ignored for that reference. This is the census rule restated in the detector's terms, and the parity test in Steps runs both over the same bars.
- **W45 D14 Provider decoupled from `hilo_enabled`.** The provider is built whenever `bar_repo` exists. `hilo_enabled` keeps gating `refresh` and `candidates` (the heatmap feature); `session_references` does not read it, because FAILED_AUCTION is an episode type and not a heatmap overlay.
- **W46 D15 main helper.** A module-level `async def _install_session_references(provider, runner, installed, now)` in `main.py` does the phase check, the provider call and the runner call, and returns the phase now installed (or `installed` unchanged). Module level so `tests/test_main_snapshot_scheduling.py`'s pattern (`from booksmart.main import ...`) tests it without building `main()`. The `session_monitor` call site wraps it in `try`/`except Exception` and logs `failed_auction.install_failed`, because `session_monitor` has no per-iteration guard and an escape would end the loop.
- **W47 Leg order forced by the detector walk.** `tests/episodes/test_ledger_config.py` discovers episode types by walking `episodes/detectors/`, and `test_every_detector_type_has_a_weight` fails for a detector without a weight. So the weight leg lands before the detector module exists, and the count pin `len(declared) == 6` moves to 7 in the detector leg, the leg that adds the seventh detector.
- **W48 Card options for the operator.** A: no change; the header reads `EPISODE FAILED AUCTION` (recommended). B: the reference name (`overnight_high`) on the Level line; needs plumbing through `EvidenceContribution`, `EpisodeEmission`, `to_signal` and the formatter, so a follow-up task. C: the reference name in the header; same plumbing plus a header rule. None of the three changes what fires.
- **W49 Refinements taken 2026-09-27T18:19Z (coding decisions, restated in Decisions).**
  - D14 narrowed: only the construction condition in `main.py` changes, to `bar_repo is not None`. `HistoricalLevelProvider.compute()` already returns `[], {}` when `hilo_enabled` is false (`historical_levels.py:269`), so the heatmap behaviour with hilo off is unchanged.
  - Census imports: the census drops its `booksmart.research.signal_capture` import entirely and takes `CASH_OPEN` and `CASH_CLOSE` from `booksmart.indicators.liquidity.session_references` along with the moved names. It keeps its own `UTC` and `EPS`.
  - `last_open_minute_before(hours, at)`: step back one minute at a time from `floor_minute(at) - 1 min`, bounded by `LOOKBACK_DAYS`, and return the first minute start where `hours.is_open` is true, else None.
  - `reference_phase(now) = (trading_day(now), now >= _et(trading_day(now), CASH_OPEN))`. The boundary is `_et(day, CASH_OPEN)` when the phase says cash has opened, else `day_bounds(day)[0]`. A weekend phase installs references that nothing trades against; harmless.
  - Detector shape (`src/booksmart/episodes/detectors/failed_auction.py`, `FailedAuctionDetector`): a frozen `ClosedBar`, a `_Probe` (candidate, deadline, bars_left) and a `_Tracked` (ref, inside, probe); state `_refs`, `_retired` keyed `(name, live_from)`, and a `deque(maxlen=1440)` buffer. `set_references` abandons a changed or removed reference, intersects `_retired` with the new keys, adds new non-retired references and replays the buffer into each. The abandon stamp is `max(min(at, deadline), last_transition_at)`.
  - Runner: `set_references(refs) -> bool`, not decorated with `_one_ledger_cycle`, returns False while seeding and otherwise records the replayed events grouped by stamp (W43).
- **W50 Measurements and decisions taken 2026-09-27T18:19Z to 18:32Z.**
  - Coinciding references (from `tasks/book1-census-events.csv`, first failed gate events): 359 of 938 sit in 159 groups that share (day, kind, price); 0 of those groups include overnight; the commonest group is prior_day+prior_rth (40 low, 38 high). Decided D16: the detector merges references that coincide on (kind, price, live_from, live_until) into one tracked reference named `a+b`, so one probe files one episode. The stop-run detector's `_already_tracked` makes the same call for coinciding pools. Rejected: one episode per reference, which stacks 0.20 to 0.40 of ledger weight on one price.
  - Store depth (read-only query over 14 days of `public.minute_bars`): ES 14224 rows over 2 contracts, GC 13797 over 1, NQ 14075 over 2.
  - Inclusive bounds on SQLite (scratchpad `probe_inclusive.py`): an exact-bound `load_range` returned 1 row, and a two-minute span returned deltas [0, 60].
  - `references()` cost (scratchpad `time_refs.py`, 15 synthetic days of every open minute): ES 0.046 s plus 0.022 s for `group_by_day`; GC 0.062 s plus 0.029 s. Decided D17: the provider runs the pure computation in `asyncio.to_thread`, because it lands at the 09:30 cash open and on the event loop that also carries the trade path.
  - D18 Roll: `runner.reset` clears the detector (references, retired set, buffer) and main sets `failed_auction_phase = None`, so the next 30 s tick recomputes for the new contract, which returns no references until the coverage gate passes (W16).
  - D19 No template key ships: the weight 0.10 reaches all three products through the `LedgerConfig` default (`_pick` falls back, W4), so the deploy needs no `config/` edit. A template key is added later only if a product needs a different weight, and only after the image that knows the field (D565 order).
  - Tower replay (`tasks/tower-autodesk-2026-09-23.md:292`) was unpaused by an operator ruling at about 17:38Z but runs last, after rows 14, 16 and 17; `probe_events` stays in the census and importable, so the order doesn't matter to it.
- **W51 The simulation of Steps (fourth run, 2026-09-28).** A script (`scratchpad/sim4/sim.py`) read the Steps section as written, reset a detached scratch worktree (`C:\Users\Tatenda Bwerinofa\Projects\bs-book1-sim`) to `5c595c3f`, and for each commit applied every Find and Replace (refusing a Find that didn't occur exactly once), ran every Verify command and checked each `> ` line against its output, staged and committed with the repository's hooks active (`core.hooksPath` is shared by worktrees), checked that a red commit touched only `tests/` and any other commit nothing under it, then applied, ran, and restored each mutant. Its log is `scratchpad/sim4/sim_log.txt`; the third run of the script ended `ALL OK` at about 05:03Z. Code is unchanged from `5c595c3f` to `f9dc92d9` (Premise 1), so the result holds for the current `main`.
  - Commit 1 (prefactor P1a): `test_tape_coverage.py` 7 passed, census 66 passed, ruff clean. Commit 2 (prefactor P1b): census 66 passed, ruff clean, the `git grep` printed `exit=1`.
  - Commit 3 (red P2): `2 failed, 48 passed`, the two new tests, `KeyError: "no ledger weight for episode type 'FAILED_AUCTION'` and `TemplateError: unknown key(s) ['weight_failed_auction']`. Commit 4 (green): 50 passed.
  - Commit 5 (red P3): `test_failed_auction.py` `1 error`, the `ImportError` of D34; `test_ledger_config.py` `2 failed, 48 passed` (the walk count and the literal weights). Commit 6 (green): 82 passed, `test_ledger_config.py` 51 (the parametrized walk gains the seventh type), `test_stop_run_reclaim.py` 51, ruff clean.
  - Commit 7 (red P4): `7 failed` (no `set_references` on the runner). Commit 8 (green): 7 passed, `test_episode_runner.py` 119, `test_failed_auction.py` 82, ruff clean.
  - Commit 9 (red P5): `1 error` (the phase functions don't exist). Commit 10 (green): 15 passed, `test_historical_levels.py` 23, census 66, `test_bar_repository_sources.py` 15, ruff clean.
  - Commit 11 (red P6): `1 error` (no `_install_session_references`). Commit 12 (green): 8 passed, `test_main_snapshot_scheduling.py` 47, `test_roll_broadcast.py` 6, ruff clean.
  - Every commit passed the pre-commit and commit-msg hooks, and the tree was clean after each. The files per commit matched the red, green, and prefactor shapes of C9.
  - Mutants, 55 in all, each `restored=True`. Commit 4: M1 (2 failed), M2, M3, M4 (1 each). Commit 6: M5 1, M6 28, M7 9, M8 11, M9 1, M10 1, M11a 1, M11b 64, M12 54, M13 12, M14 36, M15 1, M16 1, M17 1, M18 1, M19 2, M20 38, M21 40, M37 1, M38 1, M39 1, M40 2, M41 1. Commit 8: M22 to M26 1 each, M45 5, M46 1. Commit 10: M27 1, M28 6, M29 1, M29b 1, M30 4, M30b equivalent (15 passed), M31 4, M31b 1, M32 1, M42 1, M42b equivalent (15 passed), M43 1, M44 5. Commit 12: M33, M34, M35, M36, M36b, M47, M48, M49, 1 each. In every killed row the tests the Steps name were among those that failed.
  - Every command took 0.1 to 5.7 s; none came near the 30 s cap, and the first test run in the fresh worktree took 2.2 s.
  - After commit 12, in the scratch worktree at 05:05Z: `git log --oneline 5c595c3f..HEAD` listed the twelve subjects in order; the C11 diff printed nothing before `exit=0`; the C10 grep printed nothing before `exit=1`; the thirteen files of C1 to C6 printed 82, 7, 15, 8, 51, 66, 7, 23, 15, 119, 47, 51 and 6 passed; `python -m ruff check --no-cache src scripts tests` printed `All checks passed!`.
  - The full suite at the simulated head (`PYTHONPATH=src python -m pytest tests -q -p no:cacheprovider` in the scratch worktree, 05:05:30Z to 05:10:10Z) printed `8744 passed, 1 skipped, 26 deselected, 242 warnings in 272.04s` and exited 0 (`scratchpad/sim4/full_head.txt`). This is evidence for C7, not a substitute for the caller's run on the real branch.
  - Corrections the simulation forced, all now in Steps: (1) commit 3's expected output, because `pytest -q` drops the ` - KeyError...` reason from a long FAILED line, so the expectation is the bare FAILED lines plus the exception text from the traceback; (2) commit 5's import and expected error (D34), because the hook refused the red commit with I001 (Premise 55); (3) the census deletions split from one Find of 137 lines into ten edits, 2.6 to 2.15, so no before-and-after text is one long unbroken block; (4) the Route bullet names the Cline CLI and its 30 s kill; (5) the block after commit 12 lists all twelve subjects as Verify lines, and the timing bullet quotes this run. The script's own first attempt failed at setup on leftover staged changes in the scratch worktree; it now resets that worktree (never the main tree, which it refuses by path) before it starts. (6) The Steps headings were rewritten by a script (`scratchpad/sim4/fix_headings.py`, guarded by the file's SHA-256 and refusing any change outside Steps or inside a fence) into `### Commit N (kind, Pn): title` and `#### N.M Edit|Create|Mutants`, because Vale's `Google.Headings` rule flagged the 65 earlier headings; 65 lines changed, and after it and four Oxford commas `python scripts/vale_changed.py tasks/book1-route-a-plan-2026-09-27.md` printed 0 alerts on changed lines.
  - The script was then run against this plan file itself rather than against a copy of Steps. Over the text before the heading rewrite it ended `ALL OK` at about 05:16Z, final block included; the log is `scratchpad/sim4/sim_log.plan1.txt`. The last run, over the rewritten headings (plan SHA-256 starting `3a2e0c48` when it started at 05:16:30Z), parsed 12 commits, 48 edits, 55 mutants and the 17 lines of the final block, and ended `ALL OK` at 05:21:25Z with exit 0 (`scratchpad/sim4/sim_log.txt`). Every Verify command matched its expected lines; the reds exited 1 or 2 as the Steps say (commit 3 rc=1, commit 5 rc=2 and rc=1, commit 7 rc=1, commits 9 and 11 rc=2); every commit passed both hooks with the shape C9 asks for; 55 of 55 mutant rows were OK and `restored=True` (53 killed with the named tests among the failures, M30b and M42b equivalent with 15 passed); the three final checks were OK. Every command took 0.1 to 4.6 s. The edits after that run (Premise 1's HEAD, this note, and STATUS) are outside Steps. The scratch worktree was then removed with `git worktree remove --force` (exit 0), and `git worktree list` no longer shows `bs-book1-sim`; its twelve simulated commits were never on a branch.

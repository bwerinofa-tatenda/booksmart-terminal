# Two fixes to the weekly scoring scripts: schedule-aware completeness and dated titles

The 09-13 signal review found two defects in its own instruments (`tasks/signal-review-2026-09-13.md`
DECIDED and §7). `forward_window` counts wall-clock minutes, so every window that crosses a scheduled
closure reads incomplete (D567). And the three `score_week_*` pages carry `2026-09-05` in their
title whatever week they score (D568). Both are fixed here so the 09-19/20 review runs on honest
instruments.

## STATUS

**STATUS:** CLOSED. Landed and pushed, origin/main at `81f79d43`, and every CONTRACT check is met;
check 5 by operator ruling D569. This was a FINISH item under the usage close-out
(`tasks/usage-close-2026-09-14.md`).
**LAST UPDATED:** 2026-09-14 15:04:32Z, pasted from `Get-Date`. Check 5 ruled met, and the plan
closed. Earlier: 10:51:55Z (suite on main passed; landing pushed; worktree removed); 10:42:32Z (fix leg verified; branch landed
locally); 10:24:22Z (phase review's report saved); 10:13:54Z (dead first leg; second dispatch);
06:45:31Z (check 3 re-run).
**DONE:**
- Premises measured 2026-09-14 (§Premises); D567 and D568 allocated in `docs/work-inventory.md`
  in the commit that carries this plan (`b06c1204`).
- Worktree `..\booksmart-script-fixes`, branch `script-fixes-2026-09-14`, created at `b06c1204`.
- Step 1, red: `9ee45f6b` on the branch (`test(scoring): pin schedule-aware completeness and dated
  titles`). The four files ran 16 failed, 27 passed, each failure for its §3 reason: 8 `TypeError`
  on `hours`, 3 `TypeError` on `run_date`, and 5 windows reading incomplete. The signals-test arms
  are module-level functions rather than the class §3 names; nothing else differs.
- Step 2, green: `c7ad4ae6` on the branch (`fix(scoring): read product hours and date the weekly
  pages`): 5 files, with 87 insertions and 23 deletions. Written by a Muse Spark 1.3 leg through
  opencode (task `blwg8h98p`), because Cline refused GLM at 06:16:40Z on its daily limit. No
  deviation from §4.
- Step 3, checks 1 to 3 met on `c7ad4ae6`: full suite `8142 passed, 1 skipped, 26 deselected,
  242 warnings in 246.82s`, exit 0; `ruff check --no-cache src scripts tests` All checks passed;
  `git diff 9ee45f6b..c7ad4ae6 --stat` lists exactly the five §3 files, so both episode test files
  pass unedited.
- Step 4, mutation: every §5.1 mutant applied, killed by its named arm and reverted; M13
  equivalent, re-derived. §5.3. Check 4 met.
- Step 4, live run: predictions 1 and 2 met; prediction 3 is refuted as worded by its instrument,
  while a direct probe explains every false row. §5.4.
- Caveat copy fix: `9b6c590a` on the branch (`fix(scoring): stop the weekly pages blaming the daily
  break`), 3 files, 12 insertions and 13 deletions, exactly the §5.5 brief. Muse Spark 1.3 through
  opencode, task `bnk3i2oo6`, because GLM stays refused until about 09:26Z. The leg's own runs:
  signals tests 7 passed, capture and reversal tests 27 passed, ruff clean on the three files.
- Check 3 re-run on `9b6c590a` (task `b55rck1a2`, 06:38:06Z to 06:42:28Z): pytest exit 0 with
  `8142 passed, 1 skipped, 26 deselected, 242 warnings in 253.10s`; `ruff check --no-cache src
  scripts tests` exit 0, All checks passed.
- Step 5, phase review. Leg 1 (`opus-phase-reviewer`, agent `a1da4cf52fafa1a14`, dispatched
  06:38:28Z) died on the session limit (HTTP 429) and its checkpoint is in `63084198`. Leg 2 (agent
  `a8d806ad24fb3648a`, dispatched 10:07:30Z, narrowed to C1 to C3 plus three mutants) returned at
  about 10:20Z: **SHIP**. It found no blocker and no major. Its report,
  `docs/signal-review-script-fixes-phase-review.md` (last written 10:20:20Z), is committed with this
  block. Four minors, all verified against `9b6c590a`: F1, the caveat's "never counts against it"
  is false for a window with no open minute; F2, §5.4 states an unmeasured inference as a result;
  F3, reversal `main`'s `run_date` is unpinned (mutant MA survived) and §5.1's reason for that is
  false; F4, DECIDED 5's lookup order is unpinned (mutant MB survived). C3 refuted; mutant MC killed.
  The four file-scoped test files pass at `9b6c590a` (9, 2, 25 and 7).
- Review fixes. The GLM leg (task `bsnjrf61l`, dispatched 10:32:54Z; §5.6 has its scope and the
  freezegun reason) committed `7dc9d828` and `cba46ac4` on the branch by 10:37Z. This
  session re-ran the four test files (47 passed) and ruff on the eight landing files, and all eight
  mutants were killed by the arm each targets and restored (§5.6). F2 is corrected in §5.4 and F3 in §5.1.
- Landed on local main, path-scoped, in branch order: `61ecb9fb` red, `71212a7f` green, `b65771ff`
  copy, `8aef2cbf` tests, `3aff7d72` copy. The eight paths are identical to `cba46ac4`. 9d was told
  at 10:37Z that the landing is on time. ~~Not pushed yet.~~ Pushed, next bullet.
- Check 3 on main at `3aff7d72` (task `b1fp1d3eo`, 10:41:08Z to 10:45:53Z): `8146 passed, 1 skipped,
  26 deselected, 242 warnings in 278.44s`, pytest exit 0; `ruff check --no-cache src scripts tests`
  exit 0, All checks passed. Pushed, `e1c87282..81f79d43`, which carries the five landing commits
  and the task-file commit `81f79d43`. Check 7 met.
- Between 10:48:04Z and 10:50:38Z: 9d was sent the pushed sha, so it lands second and runs the
  combined suite, and c5 was told the host is free. D567 and D568 carry the shas, the suite result
  and a corrected revert line, and `tasks/signal-review-2026-09-13.md` NEXT points at this plan's
  close (both in the commit that carries this block). The worktree is removed, with its git-ignored
  brief. The branch `script-fixes-2026-09-14` stays at `cba46ac4`, because §5 and the review cite
  its shas.
- Check 5: the operator accepted the containment probe in §5.4 as meeting it, on my
  recommendation. D569 records it, `tasks/operator-rulings.md` holds the ruling, and the CONTRACT
  carries `**AMENDED:** D569`, all in the commit that carries this block.
**NEXT:** none. The plan is closed.
**DECIDED:** §2. Every call there is a coding decision and is mine.
**OPEN:**
- ~~Check 5 is not met as worded on prediction 3 (§5.4). Whether the containment probe satisfies it
  changes what done means, so it takes a ruling and an `**AMENDED:**` line, not a call of mine. It
  goes to the operator at close.~~ Ruled met, D569.
- Not blocking: the new caveat wording is text a human reads, and it stands as shipped in
  `3aff7d72` unless the operator rewords it. It states the rule and nothing else, including that a
  window with no open minute is incomplete (F1).

## CONTRACT

**FROZEN:** 2026-09-14

**AMENDED:** D569 check 5 is met by the containment probe in §5.4, by operator ruling; prediction 3 named the wrong instrument.

**Deliverables**

1. `forward_window` in `src/booksmart/research/episode_outcomes.py` takes a keyword-only
   `hours: MarketHoursSpec | None = None`. With `hours`, the window is complete when every minute
   in `(at, at + horizon]` that `hours.is_open` calls open holds a bar, and the interval holds at
   least one such minute. Without it, the result is exactly today's.
2. `scripts/score_week_signals.py`, `scripts/score_week_capture.py` and
   `scripts/score_week_reversal.py` pass each row's product hours to every `forward_window` call.
3. The same three scripts title their page with the UTC date of the run, passed to `render` as a
   keyword-only `run_date` from `main`.
4. Red tests committed before the code: `tests/research/test_forward_window_schedule.py` (new),
   `tests/scripts/test_score_week_capture.py` (new), and new arms in
   `tests/test_score_week_signals.py` and `tests/scripts/test_score_week_reversal.py` (§3 step 1).
5. `docs/work-inventory.md` rows D567 and D568. Red and green shas are appended at close.

**Checks that decide done**

1. The four test files in deliverable 4 pass, and failed at the red commit for the reasons §3
   step 1 names.
2. `tests/scripts/test_score_episode_outcomes.py` and `tests/research/test_episode_outcome_scorer.py`
   pass with no edit to either file.
3. `PYTHONPATH=src python -m pytest tests -q` and `python -m ruff check --no-cache src scripts tests`
   pass on the branch, output shown.
4. Every mutant in §5 is applied, killed by the arm it names, and reverted; M13 is recorded as
   equivalent with its reason.
5. A live run of `scripts/score_week_signals.py --since 2026-09-07T06:28:59Z` meets the predictions
   in §5.2.
6. One `opus-phase-reviewer` leg over the red-to-green range returns no unresolved blocker.
7. Red and green land on `main` as separate commits, pushed.

**Anti-goals**

- No change to `_window_complete`, its docstring, or `control_window`.
- No `hours` passed from `score_episode_outcomes.py`, `score_episode_followthrough.py`,
  `replay_episode_dedup.py`, `score_directives.py` or `score_ledger_output.py`. D567 carries the
  trigger.
- No bar is dropped from a window. Only the `complete` flag changes; scoring reads the same bars.
- No new CLI flag, and no change under `signal_outcomes.py`, `signal_capture.py` or
  `signal_reversal.py`.
- No page under `docs/signal-review/` is regenerated. The 09-13 review is stopped by ruling.
- No test file edited beyond the arms in deliverable 4 and the one `render` call in
  `tests/scripts/test_score_week_reversal.py` that the new keyword forces.

## Premises

| # | claim | label | evidence | date |
| --- | --- | --- | --- | --- |
| 1 | ES bars on every open minute of `(20:00:30Z, 21:00:30Z]` on 2026-09-09, 44 bars, read `complete = False` from `forward_window` today | measured | `scratchpad/probe_fix_premises.py`: `window bars 44 legacy complete False` | 2026-09-14 |
| 2 | ES `is_open` on 2026-09-09: 20:14Z True, 20:15Z False, 20:29Z False, 20:30Z True, 20:59Z True, 21:00Z False, 21:59Z False, 22:00Z True | measured | same probe | 2026-09-14 |
| 3 | `get_product_for_symbol` resolves `GCZ6:COMEX`, `ESZ6:CME` and `NQZ6:CME` to GC, ES and NQ, and each carries a non-None `market_hours` | measured | same probe | 2026-09-14 |
| 4 | `score_week_capture.measure` on the tape in row 1 returns `complete False` today | measured | same probe: `capture measure complete False` | 2026-09-14 |
| 5 | All three `render` functions run on empty input and title the page `2026-09-05` | measured | same probe, first line of each | 2026-09-14 |
| 6 | So a new title arm calling `render(..., run_date=...)` fails today on `TypeError` for `run_date`, not on some other crash | mechanism | follows from row 5 and the three signatures at `score_week_signals.py:773`, `score_week_capture.py:598`, `score_week_reversal.py:403` | 2026-09-14 |
| 7 | The titles are hardcoded at `score_week_signals.py:785`, `score_week_capture.py:611` and `score_week_reversal.py:408-409` | measured | `Grep "2026-09-05" scripts/score_week_*.py` | 2026-09-14 |
| 8 | `forward_window` has 8 script callers: the weekly three (`score_week_signals.py:280`, `:325`; `score_week_capture.py:268`; `score_week_reversal.py:216`, `:233`, `:240`) and five others (`replay_episode_dedup.py:318`, `score_episode_outcomes.py:175`, `score_episode_followthrough.py:138`, `score_directives.py:551`, `score_ledger_output.py:160`) | measured | `Grep "forward_window\(" --glob *.py` | 2026-09-14 |
| 9 | `_window_complete` is also called directly on control windows, at `score_episode_outcomes.py:257` and `score_episode_followthrough.py:92` | measured | same grep | 2026-09-14 |
| 10 | `tasks/episodes-followthrough-2026-09-12.md` is active: LAST UPDATED 2026-09-14 | measured | `Grep "LAST UPDATED" tasks/episodes-followthrough*` | 2026-09-14 |
| 11 | So changing the shared default would move the numbers of an active measurement owned by another session, which is the reason the five other callers are not wired | mechanism | rows 8 to 10 | 2026-09-14 |
| 12 | `complete` changes a verdict only for a race nothing touched: a touch returns before the flag is read | mechanism | `src/booksmart/research/signal_outcomes.py:122-133` | 2026-09-14 |
| 13 | No module under `src/booksmart/` outside `research/` imports `booksmart.research`, and the scripts are not in any import path of the product services | measured | `Grep "from \.\.research\|booksmart\.research\|from \.research" src/booksmart`: no file; inside `research/` the three `signal_*` modules import `.episode_outcomes` | 2026-09-14 |
| 14 | So nothing in this change reaches a running container, and it needs no deploy | mechanism | row 13 | 2026-09-14 |
| 15 | Importing `..products.base` from `research.episode_outcomes` makes no import cycle: nothing under `products/` imports `research`, and its one `signals` import is inside a function | measured | `Grep "research\|from \.\.signals\|booksmart\.signals" src/booksmart/products`: only `templates.py:540`, a function-local `from ..signals import bias_tracker`; `scratchpad/probe_fix_cost.py` imports both modules, exit 0 | 2026-09-14 |
| 16 | The cost is negligible: 87,000 `is_open` calls, 50 rows at 60+240+1440 minutes, take 0.22 s | measured | `scratchpad/probe_fix_cost.py` | 2026-09-14 |
| 17 | 2026-09-07 is in `CME_HOLIDAYS_2026`, so `is_open` calls that whole ET date closed | measured | `src/booksmart/products/cme_holidays.py:19` | 2026-09-14 |
| 18 | In the 09-13 run, EP 512 (generated 09-09 20:01Z) has its 60-minute race UNSCORABLE and its 240-minute race UP | measured | `docs/signal-review/2026-09-13/scores.md:79` | 2026-09-14 |
| 19 | No test file exists for `score_week_capture.py`, and the only `render` call under `tests/` in a `score_week` test is `tests/scripts/test_score_week_reversal.py:282` | measured | `Glob tests/**/test_score_week*.py`; `Grep "render\(" tests --glob *score_week*` | 2026-09-14 |
| 20 | `_score_emission_row` scores `EMISSION_HORIZONS` (60, 240) whatever `horizons` it is given, and `score_all` keys the tape on `bar_key`, so `ESZ6` for `ESZ6:CME` | measured | `scripts/score_week_signals.py:264-273`, `:323-328` | 2026-09-14 |
| 21 | A stopped LONG re-enters on the first bar whose high reaches the entry | measured | `src/booksmart/research/signal_reversal.py:106-120` | 2026-09-14 |
| 22 | The tape carried 389 bars per product on UTC 2026-09-07, Labor Day, where the schedule expects 240 | measured | `tape_coverage.py` output recorded 2026-09-13 in `tasks/signal-review-2026-09-13.md` OPEN | 2026-09-13 |
| 23 | So the 240 are the Sunday-evening minutes 00:00 to 04:00Z, and the market traded on the holiday itself while `is_open` calls it closed | mechanism | rows 17 and 22: the ET date 09-07 starts at 04:00Z, and 240 minutes is exactly 00:00 to 04:00Z | 2026-09-14 |
| 24 | So on a holiday that trades, the new rule does not ask for the traded minutes and cannot see a hole among them; no window in the 09-07 to 09-12 run touches 09-07 | mechanism | row 23; the run's `--since` is 2026-09-07T06:28:59Z and no signal falls on 09-07 (row 22's source) | 2026-09-14 |
| 25 | The next date in `CME_HOLIDAYS_2026` after Labor Day is Thanksgiving, 2026-11-26 | measured | `src/booksmart/products/cme_holidays.py:19-20` | 2026-09-14 |

## 2. Decisions

1. **The rule is containment, not a count.** Complete means every open minute has a bar. A bar
   stamped in a closed minute is allowed: it cannot hide a missing open minute, so refusing it
   would turn a stray print into an UNSCORABLE race without making the measurement more honest.
   Whether the tape ever prints one is not measured here and nothing turns on it.
2. **An interval with no open minute is incomplete.** A race that ran entirely inside a closure
   measured nothing, so UNSCORABLE is the honest verdict, and it is what the wall-clock rule
   returns there today.
3. **`hours` is keyword-only with a `None` default, and `None` keeps the wall-clock rule.** This
   leaves two rules alive, which is the accumulation the design principles warn against, so it is a
   recorded stopgap: D567 names the owner and the removal trigger (Premises rows 8 to 11).
4. **The new rule is a separate private helper, `_open_minutes_covered`, chosen in
   `forward_window`.** `_window_complete` stays byte-identical, so its docstring stays true and the
   two direct control-window callers (row 9) are untouched.
5. **The scripts resolve hours with `get_product_for_symbol(row.instrument).market_hours`.** It
   raises on an unknown product rather than falling back. In `_score_emission_row` the lookup goes
   after the existing `t3_distance` guard, so an unrecognised product still reads as one.
6. **Reversal's original window gets `hours` too, although no output reads its flag (M13).** One
   rule per script is easier to read than a script that mixes two.
7. **The title date is the UTC date `main` runs on, passed to `render` as a required keyword-only
   `run_date: str`.** `render` stays free of the clock. No flag, because nothing asked to re-title
   an old week.
8. **No plan review before implementation.** The change is two research scripts' completeness flag
   and three titles, nothing deploys (row 13), and the phase review at close (check 6) reads the
   code this plan produces. Recorded here so a resume doesn't re-open it.
9. **The holiday limit in Premises rows 22 to 24 is accepted and recorded, not fixed here.**
   `MarketHoursSpec` and `cme_holidays` serve the live path, a holiday session's real hours are
   data nobody has measured, and the next CME holiday is Thanksgiving. D567 carries it as a gate
   with that trigger.
10. **Landing keeps red and green as separate commits on `main`.** Each is applied as a patch and
   committed path-scoped with `git commit --only`, so the pre-commit gates run on `main` too. No cherry-pick,
   because two sessions share the tree and a cherry-pick commits whatever the index holds.
11. **The caveat prose that green made false is fixed in this task, as copy, with no red test.**
   Added 2026-09-14 after the live run (§5.5). The prose is output of the three scripts this
   contract changes, and the change is what made it false, so it is inside the contract. No test
   reads it (`Grep "61-minute|contiguous|complete on nothing" tests`: no match in any `score_week`
   test), red-first exempts copy, and an arm on the rendered sentence would both assert on a
   rendered string and break the anti-goal on test files. The new text states the rule and claims
   no cause for any incomplete window.
12. **Prediction 3's result is recorded in two parts rather than as met or refuted** (§5.4). The
   wording of check 5 is frozen, so it is not edited to fit the result.

## 3. Steps

Each step names its verification. The worktree is
`C:\Users\Tatenda Bwerinofa\Projects\booksmart-script-fixes`, on branch `script-fixes-2026-09-14`.

### Step 1: red tests (this session)

Write the tests below, run them, confirm each fails for the stated reason, and commit them alone.

`tests/research/test_forward_window_schedule.py`, new. ES on Wednesday 2026-09-09, EDT: the halt is
20:15 to 20:30Z and the break 21:00 to 22:00Z. Every fixture carries a bar at or before `at`, or
`forward_window` returns early and the arm passes for the wrong reason.

| class | arm | at, horizon | tape | expected | red reason |
| --- | --- | --- | --- | --- | --- |
| `TestAcrossTheEquityHalt` | `test_complete_when_every_open_minute_has_a_bar` | 20:00:30Z, 60 | 20:00 to 20:14, 20:30 to 20:59 | True | `TypeError` on `hours` |
| | `test_incomplete_when_an_open_minute_is_missing` | same | less 20:40 | False | `TypeError` |
| | `test_incomplete_when_the_minute_the_halt_ends_is_missing` | same | less 20:30 | False | `TypeError` |
| | `test_incomplete_when_the_first_minute_after_the_signal_is_missing` | same | less 20:01 | False | `TypeError` |
| | `test_a_bar_stamped_inside_the_halt_is_allowed` | same | plus 20:20 | True | `TypeError` |
| | `test_without_hours_the_wall_clock_count_still_decides` | same, no `hours` | as the first arm | False | passes at red, a guard |
| `TestTheIntervalEdges` | `test_complete_when_the_horizon_minute_has_a_bar` | 19:00:00Z, 60 | 19:00 to 20:00 | True | `TypeError` |
| | `test_incomplete_when_the_horizon_minute_is_missing` | same | less 20:00 | False | `TypeError` |
| | `test_an_interval_with_no_open_minute_is_incomplete` | 21:00:00Z, 59 | 20:59 and 21:30 | False | `TypeError` |

`tests/test_score_week_signals.py`, new class `TestCompletenessReadsTheProductsHours`, instrument
`ESZ6:CME`, `generated_at` 20:00:30Z, tape `{"ESZ6": bars}` with bars at 20:00 to 20:14 and 20:30
to 20:59, high 5001, low 4999, close 5000. `render` joins the existing import line.

- `test_a_constructed_window_across_the_halt_is_complete`: `SignalRow` LONG, code `090926LON1`,
  tier `LOW`, entry 5000, stop 4990, targets 5010/5020/5030, `target_hit` three `False`, `status`
  and `level_price` `None`; `score_all([row], tape, [60])` returns `(constructed, emissions)`, and
  `constructed[0].complete[60] is True`. Red: `False`.
- `test_an_emission_race_across_the_halt_is_complete`: code `EP-1`, SHORT, entry, stop and
  `level_price` `None`, no targets; `emissions[0].complete[60] is True`. Only 60 is asserted: the
  240-minute window runs past the tape's end. Red: `False`.
- `test_the_title_carries_the_run_date`: `render([], [], {}, [], [60], "S", {},
  run_date="2026-09-19")`, first line ends `, 2026-09-19`. Red: `TypeError`.

`tests/scripts/test_score_week_capture.py`, new, loads the script by path the way
`tests/scripts/test_score_week_reversal.py:25-30` does.

- `test_a_window_across_the_halt_is_complete`: the `CaptureRow` from the premise probe (ES, LONG,
  entry 5000, stop 4990, targets 5010/5020/5030, no clamps, `atr_points=None`, empty
  `macro_brief` and `trigger`) on the tape above, horizon 60; `measure(...).complete is True`.
  Red: `False`.
- `test_the_title_carries_the_run_date`: `render([], "S", 60, run_date="2026-09-19")`. Red:
  `TypeError`.

`tests/scripts/test_score_week_reversal.py`, new class `TestCompletenessReadsTheProductsHours`:
`_row(instrument="ESZ6:CME", generated_at=20:10:00Z, entry=5000.0, stop=4990.0,
targets=(5010.0, 5020.0, 5030.0))`, horizon 30. Bars as `(minute, high, low, close)`: 20:10
(5000.5, 4999.5, 5000), 20:11 (5001, 4995, 4996), 20:12 (4996, 4989, 4990, the stop), 20:13 (4992,
4986, 4988), 20:14 (4993, 4987, 4989), 20:30 (4998, 4990, 4997), 20:31 (5002, 4997, 5001, back
through the entry), then 20:32 to 20:59 at (5003, 4999, 5001). No bar from 20:15 to 20:29 or from
21:00.

- `test_the_opposite_trades_window_across_the_halt_is_complete`: every play except `S.RE_ENTRY` has
  `.complete is True`. Their window is `(20:12, 20:42]`. Red: `False`.
- `test_the_re_entry_window_across_the_break_is_complete`: `hypotheticals[S.RE_ENTRY].complete is
  True`, and its `entered_at` is 20:31Z, which shows the re-entry filled rather than falling back to
  the arming flag (Premises row 21: 20:30's high of 4998 is short of the entry, 20:31's 5002
  reaches it). Its window is `(20:31, 21:01]`, whose open minutes are 20:32 to 20:59. Red:
  `False`.
- `test_the_title_carries_the_run_date`: `S.render([], "S", HORIZON, run_date="2026-09-19")`. Red:
  `TypeError`.

Verification: `$env:PYTHONPATH='src'; python -m pytest <the four files> -q` fails exactly on the
arms above with those reasons, and every pre-existing arm in the two existing files passes. Commit
path-scoped on the branch: `test(scoring): pin schedule-aware completeness and dated titles`.

### Step 2: implementation (§4)

Dispatched from this session in the worktree. Verification is the leg's own file-scoped runs, then
step 3.

### Step 3: gates (this session)

On the branch, with the leg's commit in place: checks 1 to 3. Then read the diff against §4 and the
anti-goals: `git diff <red>..HEAD --stat` lists exactly `src/booksmart/research/episode_outcomes.py`,
the three scripts, and `tests/scripts/test_score_week_reversal.py`.

### Step 4: mutation pass and live run (this session)

§5. Record each mutant, the arm that killed it, and the revert, in this file.

### Step 5: phase review (this session dispatches)

One `opus-phase-reviewer` leg at xhigh over `<base>..<green>` against this plan. Report
`docs/signal-review-script-fixes-phase-review.md`, un-ignored in `.gitignore` in the same commit
that saves it. Blockers are fixed on the branch through one batched Cline brief; round three turns a
non-blocker into a D567 or D568 follow-up line.

### Step 6: land (this session)

On `main`: check for another process's `.git` operation state, then apply the red diff and commit
it with `git commit --only` on its paths, then the same for green. Push. Append both shas to D567
and D568 and to STATUS DONE, and point `tasks/signal-review-2026-09-13.md` NEXT at the close.
Remove the worktree.

## 4. Implementation brief

For `cline -c C:\Users\Tatenda Bwerinofa\Projects\booksmart-script-fixes --thinking xhigh
--auto-approve true "<prompt>"`. The prompt tells the leg to implement this section exactly, and no
command it runs may take longer than 30 seconds. If Cline refuses GLM on its daily free limit, the
leg goes to Muse Spark 1.3 through opencode (AGENTS.md, rulings of 2026-09-14; the Cline Muse route
this paragraph first named was moved to opencode by `f00ed9e3`). If neither route runs, the leg
waits for the limit to reset.

Line numbers below are against `b06c1204`. The red commit moved the reversal test's `render` call
from `:282` to `:325`. The dispatched brief (STATUS NEXT) carries the exact find text for every
edit, so it is anchored on text rather than on these numbers.

**Rules.** Work only in the worktree. Change only the files named here. Keep each import block in
the order ruff's isort wants; `python -m ruff check --fix` on the named files is allowed. Don't
edit any test file except the one call in item 5. Don't run the full suite, docker, or git push. Use
`$env:PYTHONPATH='src'` for every Python command. Commit once at the end on the branch, message
`fix(scoring): read product hours and date the weekly pages`, no attribution footer, no em dash.

1. **`src/booksmart/research/episode_outcomes.py`.**
   - Add `from ..products.base import MarketHoursSpec` after the two existing relative imports.
   - Add this function directly after `_window_complete` and before `forward_window`, verbatim:

     ```python
     def _open_minutes_covered(
         window: list[Bar], at: datetime, horizon: timedelta, hours: MarketHoursSpec
     ) -> bool:
         """Whether ``window`` holds a bar for every open minute in ``(at, at + horizon]``.

         ``_window_complete`` counts wall-clock minutes, so a window crossing a
         scheduled halt reads incomplete (D567). A bar in a closed minute is
         allowed; an interval with no open minute measured nothing and is not.
         """
         held = {bar.at for bar in window}
         minute = at.replace(second=0, microsecond=0) + BAR
         end = at + horizon
         any_open = False
         while minute <= end:
             if hours.is_open(minute):
                 if minute not in held:
                     return False
                 any_open = True
             minute += BAR
         return any_open
     ```

   - Change `forward_window`'s signature to add `*, hours: MarketHoursSpec | None = None` after
     `horizon`, one parameter per line. Append one paragraph to its docstring, before the closing
     quotes: `With ``hours``, completeness counts the product's open minutes instead
     (``_open_minutes_covered``).` wrapped at 88 columns. Replace its last line with:

     ```python
         if hours is None:
             complete = _window_complete(window, at, horizon)
         else:
             complete = _open_minutes_covered(window, at, horizon, hours)
         return series[prior].close, window, complete
     ```

   - Nothing else in the file changes.
2. **`scripts/score_week_signals.py`.**
   - Import `get_product_for_symbol` from `booksmart.products.registry` and `MarketHoursSpec` from
     `booksmart.products.base`, each with `# noqa: E402` like its neighbours. Add `timezone` to the
     `datetime` import.
   - `_windows` gains a fifth parameter `hours: MarketHoursSpec | None` and passes `hours=hours` to
     `forward_window`.
   - `_score_constructed_row`: after the three guards, before `windows = ...`, add
     `hours = get_product_for_symbol(row.instrument).market_hours` and pass it to `_windows`.
   - `_score_emission_row`: after the `try/except KeyError` block, add the same `hours = ...` line,
     and pass `hours=hours` to its `forward_window` call.
   - `render` gains `*, run_date: str` after `tape_end`, one parameter per line; the title becomes
     `f"# Weekly signal scores, {run_date}",`.
   - `main` passes `run_date=datetime.now(timezone.utc).date().isoformat()` to `render`.
3. **`scripts/score_week_capture.py`.**
   - Same imports as item 2 (without `MarketHoursSpec`, which this file doesn't need), and
     `timezone`.
   - `measure`: first line `hours = get_product_for_symbol(row.instrument).market_hours`, and pass
     `hours=hours` to `forward_window`.
   - `render(items, since, horizon, *, run_date: str)`; the title becomes
     `f"# What the week's signals captured, {run_date}",`.
   - `main` computes `run_date` as in item 2 and passes it to `render`.
4. **`scripts/score_week_reversal.py`.**
   - Same imports as item 2, including `MarketHoursSpec`, and `timezone`.
   - `_re_entry` gains a last parameter `hours: MarketHoursSpec` and passes `hours=hours` to its
     `forward_window`.
   - `measure`: after `span = ...`, add `hours = get_product_for_symbol(row.instrument).market_hours`;
     pass `hours=hours` to both `forward_window` calls, and `hours` as the last argument of
     `_re_entry`.
   - `render(items, since, horizon, *, run_date: str)`; the title's second string literal
     `"2026-09-05",` becomes `f"{run_date}",`.
   - `main` computes `run_date` as in item 2 and passes it to `render`.
5. **`tests/scripts/test_score_week_reversal.py:282`**, the only test edit: add
   `run_date="2026-09-05"` to the existing `S.render(items, "2026-09-01T21:15:03Z", HORIZON)` call.

**Verification the leg runs**, each under 30 seconds:

- `python -m pytest tests/research/test_forward_window_schedule.py -q`
- `python -m pytest tests/test_score_week_signals.py -q`
- `python -m pytest tests/scripts/test_score_week_capture.py tests/scripts/test_score_week_reversal.py -q`
- `python -m pytest tests/scripts/test_score_episode_outcomes.py tests/research/test_episode_outcome_scorer.py -q`
- `python -m ruff check --no-cache src/booksmart/research/episode_outcomes.py scripts/score_week_signals.py scripts/score_week_capture.py scripts/score_week_reversal.py tests/scripts/test_score_week_reversal.py`

All pass. If any fails, report the output and stop rather than editing a test.

## 5. Mutation pass and live run

### 5.1 Mutants

Each is applied in the worktree against the green tree, run against the file that holds its arm,
and reverted from bytes held in memory.

| id | mutant | killed by |
| --- | --- | --- |
| M1 | `while minute <= end` to `<` | `test_incomplete_when_the_horizon_minute_is_missing` |
| M2 | drop `+ BAR` from the first minute | `test_complete_when_the_horizon_minute_has_a_bar` |
| M3 | drop the `hours.is_open(minute)` test, expect every minute | `test_complete_when_every_open_minute_has_a_bar` |
| M4 | `return any_open` to `return True` | `test_an_interval_with_no_open_minute_is_incomplete` |
| M5 | containment to equality: also `return False` on a held minute that is closed | `test_a_bar_stamped_inside_the_halt_is_allowed` |
| M6 | `forward_window` ignores `hours` | `test_complete_when_every_open_minute_has_a_bar` |
| M7 | the `hours is None` branch calls `_open_minutes_covered` | `test_without_hours_the_wall_clock_count_still_decides` |
| M8 | `_windows` drops `hours=hours` | `test_a_constructed_window_across_the_halt_is_complete` |
| M9 | `_score_emission_row` drops `hours=hours` | `test_an_emission_race_across_the_halt_is_complete` |
| M10 | capture `measure` drops `hours=hours` | capture `test_a_window_across_the_halt_is_complete` |
| M11 | reversal `after` window drops `hours=hours` | `test_the_opposite_trades_window_across_the_halt_is_complete` |
| M12 | `_re_entry` drops `hours=hours` | `test_the_re_entry_window_across_the_break_is_complete` |
| M13 | reversal original window drops `hours=hours` | EQUIVALENT: `measure` reads only `stop_hit_at` and `targets[0]` from that score, and a touch returns before the flag is read (Premises row 12); an untouched stop returns early. Re-derive before recording. |
| M14 | each title back to the literal `2026-09-05`, one script at a time | that script's `test_the_title_carries_the_run_date` |

~~`main`'s `run_date` line is pinned by no arm, because `main` is the database door. Check 5's live
run reads it.~~ **Corrected 2026-09-14, phase review F3:** the reason was false. `main` calls its
loaders by module name, so a test can replace them, as reversal's byte-order-mark arm already did.
Each script's `main` is now pinned by `test_main_titles_the_page_with_the_utc_run_date`, and §5.6
records the mutants that arm kills.

### 5.2 Live run predictions

Stated before the run. `python scripts/score_week_signals.py --since 2026-09-07T06:28:59Z --json
<scratchpad>/scores-fixed.json`, stdout to the scratchpad, never into `docs/`.

1. The page's first line ends with the run's UTC date.
2. EP 512's 60-minute race is no longer UNSCORABLE. Its window runs to about 21:01Z, and the open
   minutes in it are 20:02 to 20:14Z and 20:30 to 20:59Z; `tasks/signal-review-2026-09-13.md`
   §7.1 measured the week's tape at 99.9% to 100.1% per product per trading day. Its 240-minute
   race stays UP, because a touch never reads the flag (Premises row 12).
3. The 1440-minute `window_complete` is true on most of the 34 constructed rows. Every row where it
   is false has a window that overlaps a day `scripts/tape_coverage.py` reports under 100% for that
   product. A false row with no such day refutes the fix.

### 5.3 Mutation results

Run 2026-09-14 in the worktree at `c7ad4ae6` by `<scratchpad>/mutate_script_fixes.py`. Every
mutant reported `applied=True restored=True`, and `git status --short` was clean afterwards.

| id | result | failing arms |
| --- | --- | --- |
| M1 | killed | `test_incomplete_when_the_horizon_minute_is_missing` only |
| M2 | killed | the named arm, `test_complete_when_every_open_minute_has_a_bar` and `test_a_bar_stamped_inside_the_halt_is_allowed` |
| M3 | killed | the named arm and `test_a_bar_stamped_inside_the_halt_is_allowed` |
| M4 | killed | `test_an_interval_with_no_open_minute_is_incomplete` only |
| M5 | killed | `test_a_bar_stamped_inside_the_halt_is_allowed` only |
| M6 | killed | the named arm and `test_a_bar_stamped_inside_the_halt_is_allowed` |
| M7 | killed by a crash, not an assertion | the named arm, on `AttributeError: 'NoneType' object has no attribute 'is_open'` |
| M7b | killed on the assertion | `complete = True` in the `None` branch, added because M7's kill was a crash; the named arm fails on its value |
| M8 to M12 | killed | each by the arm §5.1 names |
| M13 | survived, 25 passed | equivalent, re-derived from `signal_outcomes.py`: `_race_target` returns on a touch inside its loop and reads the flag only after it, and `stop_hit_at` comes from `_first_touch`, which takes no flag. `measure` reads only `stop_hit_at` and `targets[0]` from that score |
| M14a to M14c | killed | each by its own script's `test_the_title_carries_the_run_date` |

The first pass of M1 to M5 matched its find text 0 times and applied nothing, because the find text
carried the brief's markdown indentation rather than the file's 4, 8, and 12 spaces. That was a
harness defect, not a survivor; the corrected strings were re-run alone.

### 5.4 Live run results

Run 2026-09-14 from the main tree, since compose needs `.env.prod` by path, through
`<scratchpad>/run_worktree_script.py`, which pins every `booksmart.*` import to the worktree and
printed so. Output at `<scratchpad>/scores-fixed.md` and `scores-fixed.json`.

1. **Met.** The first line is `# Weekly signal scores, 2026-09-14`.
2. **Met.** EP 512's 60-minute race moved from UNSCORABLE to NEITHER, and its 240-minute race is
   still UP.
3. **Refuted as worded, by its instrument; the fix is confirmed by a direct probe.** The run holds
   35 constructed rows, not 34, because GC 539 was written after the plan counted. The 1440-minute
   flag is true on 26 of 35. `<scratchpad>/probe_false_windows.py` lists, for each false flag, the
   open minutes in its window with no bar:

   | rows | open minute with no bar | `tape_coverage.py` for that product and day |
   | --- | --- | --- |
   | ES 494, 495, 496, 502 | 09-08 23:17Z | 1125 of 1125, 100.0% |
   | ES 503, 504, 505 | 09-09 23:34Z | 1365 of 1365, 100.0% |
   | GC 522 | 09-10 23:28Z | 1379 of 1380, 99.9% |
   | GC 539 | none; the window runs past the tape's end at 09-14 06:25Z | 09-14, 99.5% |

   Over the whole tape, ES misses 2 open minutes, GC 1, and NQ 0. On the emissions, EP 512's
   240-minute window is false on the same ES 09-09 23:34Z, and EPs 510 and 511 are now complete at
   240 where they were not before.

   The two ES days read 100.0% because `tape_coverage.py` compares a day's row count with the
   schedule's open-minute count. ~~On each of those days one open minute has no bar and one bar is
   stamped in a closed minute, so the count nets to 100.0%.~~ **Corrected 2026-09-14, phase review
   F2:** on each of those days one open minute has no bar while the day's row count still equals the
   schedule's open-minute count, so that day also holds a row that is not one of its open minutes: a
   bar stamped in a closed minute, or one stamped off the minute. Which of the two is not measured,
   and nothing here turns on it. `tape_coverage.py` measures a count, not containment,
   and the prediction named the wrong instrument. Every false row is a real missing open minute or
   the tape's end, which is what deliverable 1 asks the flag to report. Check 5 as worded is still
   not met on this prediction; STATUS OPEN.

   **Ruled 2026-09-14, D569:** the operator accepted this probe as meeting check 5.

### 5.5 Defect found in the live run: caveats green made false

The three pages print a standing explanation of the old wall-clock rule:
`score_week_signals.py` `_measured` ("the longest horizon is complete on nothing, and that is the
CME break"), the capture conventions ("no window of that length is contiguous") and the reversal
conventions ("the cause is the daily break, not the end of the stored tape"). After `c7ad4ae6` each
is false, and the signals page prints its sentence beside `1440 min 26 of 35`.

The fix replaces each causal claim with the rule: a window is complete when every minute its
product's schedule calls open holds a bar, so a scheduled closure never counts against it. The
sentences that remain true stay: a touch decides a verdict whatever the flag says, and the counts.
String literals only (DECIDED 11).

**Corrected by the phase review's F1, §5.6:** "never counts against it" was false for a window
lying wholly inside a closure, which has no open minute and reads incomplete.

### 5.6 What the phase review's minors changed

**The leg.** Cline with `-m z-ai/glm-5.3-flash --thinking xhigh`, task `bsnjrf61l`, dispatched
10:32:54Z on `9b6c590a`, brief `docs/fix-brief-2026-09-14-f1-f3-f4.md` in the worktree. Two branch
commits, with no deviation reported: `7dc9d828` (`test(scoring): pin the two guards the phase
review found open`) and `cba46ac4` (`fix(scoring): say a window with no open minute is
incomplete`). The leg's own runs: 26, 3 and 9 passed after the first commit, then 29 and 9 after
the second, with ruff clean.

**Scope.** F3 was widened from reversal alone to all three `main`s, because deliverable 3 names all
three and the same arm drives each; the three arms were dry-run against the worktree at 10:31Z and
all titled `2026-09-19`. The arms replace the script module's `datetime` with a subclass whose `now`
honours `tz`. freezegun 1.5.5 adds `tz_offset` to `now(timezone.utc)` as well
(`freezegun/api.py:404`), so it can't model a local clock ahead of UTC.

**Re-run in this session at `cba46ac4`.** The four test files in deliverable 4: `47 passed in
0.31s`. `ruff check --no-cache` over the eight landing files: exit 0, All checks passed.

**Mutants**, by `<scratchpad>/leg2/mutants_fix.py`, each applied, run against the file holding its
arm, and restored from bytes held in memory. All eight reported `applied=True restored=True`, and
the worktree was clean at `cba46ac4` afterwards.

| id | mutant | result | failing arm, and what it saw |
| --- | --- | --- | --- |
| MA-reversal, MA-capture, MA-signals | `main` passes the literal `"2026-09-05"` | killed | that script's `test_main_titles_the_page_with_the_utc_run_date` only; the title ends `2026-09-05` |
| ML-reversal, ML-capture, ML-signals | `main` reads the local clock, `datetime.now()` | killed | the same arm only; the title ends `2026-09-20` |
| MB | the emission's hours lookup moved above the `t3_distance` guard (DECIDED 5) | killed | `test_an_emission_on_an_unrecognised_product_reads_as_one` only, on `KeyError: No registered product root prefixes symbol 'CLZ6:NYMEX'`. A crash is the right kill here: raising out of `score_all` is the defect DECIDED 5 guards |
| MC | capture `measure` takes GC's schedule whatever the row | killed | capture `test_a_window_across_the_halt_is_complete` only, as in the review |

MA-reversal and MB are the two mutants that survived the review. ML is new: the review's clock
could not tell a UTC date from a local one, and `_ClockAt2330Z` can.

**F1** is fixed in `cba46ac4`; the wording stays open to the operator (STATUS OPEN). **F2** is
corrected in §5.4 and **F3** in §5.1, both with the wrong sentence kept visible.

**Landing on main**, each branch commit applied with `git checkout <sha> -- <its paths>` and
`git commit --only -C <sha> -- <its paths>`, in branch order: `61ecb9fb` red, `71212a7f` green,
`b65771ff` copy, `8aef2cbf` tests, `3aff7d72` copy. Before it `.git` held no operation state, main
had no commit on the eight paths since `b06c1204`, and none of them was dirty. After it
`git diff --quiet cba46ac4 HEAD` over the eight paths exited 0.

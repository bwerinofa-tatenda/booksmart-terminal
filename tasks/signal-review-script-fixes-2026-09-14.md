# Two fixes to the weekly scoring scripts: schedule-aware completeness and dated titles

The 09-13 signal review found two defects in its own instruments (`tasks/signal-review-2026-09-13.md`
DECIDED and §7). `forward_window` counts wall-clock minutes, so every window that crosses a scheduled
closure reads incomplete (D567). And the three `score_week_*` pages carry `2026-09-05` in their
title whatever week they score (D568). Both are fixed here so the 09-19/20 review runs on honest
instruments.

## STATUS

**STATUS:** IN PROGRESS. Step 1 (red) is committed on the branch; step 2's implementation leg is
running.
**LAST UPDATED:** 2026-09-14 06:22Z. Leg dispatched.
**DONE:**
- Premises measured 2026-09-14 (§Premises); D567 and D568 allocated in `docs/work-inventory.md`
  in the commit that carries this plan (`b06c1204`).
- Worktree `..\booksmart-script-fixes`, branch `script-fixes-2026-09-14`, created at `b06c1204`.
- Step 1, red: `9ee45f6b` on the branch (`test(scoring): pin schedule-aware completeness and dated
  titles`). The four files ran 16 failed, 27 passed, each failure for its §3 reason: 8 `TypeError`
  on `hours`, 3 `TypeError` on `run_date`, and 5 windows reading incomplete. The signals-test arms
  are module-level functions rather than the class §3 names; nothing else differs.
**NEXT:** wait for the step 2 leg, then step 3's gates on the branch.
- **Leg running.** Muse Spark 1.3 through opencode, because Cline refused GLM at 06:16:40Z with
  `Daily free model limit reached ... Try again in 3h 9m` (ruling of 2026-09-14, `f00ed9e3`).
  Command: `opencode run "<message>" --dir <worktree> -m opencode/muse-spark-1.3-contributor-free
  --variant xhigh --agent build --auto -f <scratchpad>/leg-brief-script-fixes.md`, background task
  `blwg8h98p`, launched 06:22Z.
- **Brief:** §4 rewritten at the fuller level that route needs. It gives the exact find and replace
  text for every edit, the per-command baseline and expected counts, and a stop-on-mismatch rule. It lives at
  `<scratchpad>/leg-brief-script-fixes.md`, where `<scratchpad>` is this session's
  `%LOCALAPPDATA%\Temp\claude\C--Users-Tatenda-Bwerinofa-Projects-booksmart-terminal\1900b413-e464-400b-85b8-151c4e6399ec\scratchpad`.
  If it is lost, §4 regenerates it.
- **Reading:** the leg works on `9ee45f6b`. **Scope:** the five files in §4, one commit
  `fix(scoring): read product hours and date the weekly pages`.
- **Liveness:** `git -C ..\booksmart-script-fixes log --oneline -2` shows a commit above `9ee45f6b`
  when it finished; `git -C ..\booksmart-script-fixes status --short` shows edits while it works.
  The harness capture is `<scratchpad>\..\tasks\blwg8h98p.output`.
**DECIDED:** §2. Every call there is a coding decision and is mine.
**OPEN:** nothing.

## CONTRACT

**FROZEN:** 2026-09-14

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

`main`'s `run_date` line is pinned by no arm, because `main` is the database door. Check 5's live
run reads it.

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

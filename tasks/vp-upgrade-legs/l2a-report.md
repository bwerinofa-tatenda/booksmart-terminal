# Leg L2a report: the replay's pure half

Worktree `bs-vp-upgrade`, branch `vp-upgrade`, started at `70df26a2`. Plan: `tasks/vp-upgrade-implementation-2026-09-22.md`.

## 1. The shell check

First command run, per the brief:

```
PS C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade> $PSVersionTable.PSVersion.Major
5
```

The shell is PowerShell 5, so the leg ran. The second precondition also held: `git rev-parse --short HEAD`
printed `70df26a2`, and `git status --short` listed only the briefs and the message files, all untracked.

## 2. The commits

| sha | subject |
| --- | --- |
| `abed7c7f` | `test(vp): pin the acceptance replay's pure half` |
| `9bd8b111` | `feat(vp): add the acceptance replay's pure half` |

Full shas: `abed7c7fc762a4bf2fef4c687701f976e0271888`, `9bd8b111d0b479278ab5597a1b742261b4cae285`.

No mutant survived, so no third commit was written and the `test(vp): kill the ... mutant` form was
not used.

## 3. Verify output

Every command was run from the worktree root in the brief's form, with `PYTHONPATH` unset:
`python -m pytest -o "pythonpath=src ." tests/research/test_acceptance_replay.py -q -p no:cacheprovider`,
and `python -m ruff check --no-cache src/booksmart/research/acceptance_replay.py tests/research/test_acceptance_replay.py`.

### Red, before `abed7c7f`

The plan's test table has 23 rows and the file collected 23 tests, one per row.

```
FFFFFFFFFFFFFFFFFFFFFFF                                                  [100%]
23 failed in 1.71s
```

Every failure is `NotImplementedError` and none is an import error. The 23 names:

```
FAILED tests/research/test_acceptance_replay.py::test_cme_day_is_the_rollover_in_summer_time
FAILED tests/research/test_acceptance_replay.py::test_cme_day_is_the_rollover_in_winter_time
FAILED tests/research/test_acceptance_replay.py::test_counted_volume_follows_the_rule_and_refuses_an_unknown_one
FAILED tests/research/test_acceptance_replay.py::test_a_close_back_inside_ends_the_run_at_that_minute
FAILED tests/research/test_acceptance_replay.py::test_the_other_side_is_a_new_run_and_not_a_continuation
FAILED tests/research/test_acceptance_replay.py::test_a_value_area_that_goes_away_ends_the_run_and_starts_nothing
FAILED tests/research/test_acceptance_replay.py::test_a_run_still_open_at_a_session_end_resets_and_the_last_session_stays_open
FAILED tests/research/test_acceptance_replay.py::test_a_close_exactly_on_the_edge_is_inside
FAILED tests/research/test_acceptance_replay.py::test_each_close_carries_the_edge_of_its_own_minute
FAILED tests/research/test_acceptance_replay.py::test_volume_past_the_edge_is_measured_from_the_anchored_edge
FAILED tests/research/test_acceptance_replay.py::test_a_run_that_meets_both_gates_is_accepted_and_never_rejected
FAILED tests/research/test_acceptance_replay.py::test_a_rejection_at_a_flip_publishes_before_the_run_it_killed
FAILED tests/research/test_acceptance_replay.py::test_a_start_and_its_own_acceptance_publish_in_that_order
FAILED tests/research/test_acceptance_replay.py::test_a_reset_is_not_a_verdict_and_publishes_no_rejection
FAILED tests/research/test_acceptance_replay.py::test_an_acceptance_carries_the_edge_of_the_minute_that_accepted_it
FAILED tests/research/test_acceptance_replay.py::test_accepted_at_takes_the_close_that_reaches_the_floor
FAILED tests/research/test_acceptance_replay.py::test_accepted_at_is_none_when_the_run_never_carries_enough_closes
FAILED tests/research/test_acceptance_replay.py::test_accepted_at_reads_the_floor_of_each_close
FAILED tests/research/test_acceptance_replay.py::test_a_bar_with_no_remainder_spreads_evenly
FAILED tests/research/test_acceptance_replay.py::test_a_remainder_lands_on_the_prices_nearest_the_close
FAILED tests/research/test_acceptance_replay.py::test_a_tie_in_distance_lands_on_the_lower_price
FAILED tests/research/test_acceptance_replay.py::test_prices_left_at_zero_are_omitted
FAILED tests/research/test_acceptance_replay.py::test_a_bar_of_one_price_keeps_all_of_its_volume
```

Each traceback ends at the stub it called, which is the whole of the red module's behaviour:

```
    def cme_day(ts: datetime) -> date:
        """The CME trading day a UTC timestamp falls in."""
>       raise NotImplementedError
E       NotImplementedError

src\booksmart\research\acceptance_replay.py:115: NotImplementedError
```

`test_counted_volume_follows_the_rule_and_refuses_an_unknown_one` also failed on
`NotImplementedError` rather than passing: its `pytest.raises(ValueError, match="count rule")` block never
reached the `raises`, because the call inside it raised first.

```
PS> python -m ruff check --no-cache src/booksmart/research/acceptance_replay.py tests/research/test_acceptance_replay.py
All checks passed!
```

### Green, before `9bd8b111`

```
.......................                                                  [100%]
23 passed in 0.20s
```

```
PS> python -m ruff check --no-cache src/booksmart/research/acceptance_replay.py tests/research/test_acceptance_replay.py
All checks passed!
```

### After the mutation pass, on the restored tree

```
.......................                                                  [100%]
23 passed in 0.26s
```

```
PS> python -m ruff check --no-cache src/booksmart/research/acceptance_replay.py tests/research/test_acceptance_replay.py
All checks passed!
```

## 4. The mutation pass

Run after `9bd8b111` was committed, all ten mutants from the plan's lines 652 to 657, each applied with one
`Edit` to the committed module, each followed by the file-scoped pytest, then restored with
`git checkout HEAD -- src/booksmart/research/acceptance_replay.py`. `git diff --stat` printed nothing after
every restore, and `git status --porcelain -- src tests` printed nothing after the last one.

| Mutant | Change | Tests that failed | Verdict |
| --- | --- | --- | --- |
| M1 | `cme_day` adds `timedelta(hours=6)` | `test_cme_day_is_the_rollover_in_summer_time`, `test_cme_day_is_the_rollover_in_winter_time` (2 failed, 21 passed) | killed, and by more than the plan predicted |
| M2 | the `beyond` above branch's `p.price > edge` becomes `>=` | `test_counted_volume_follows_the_rule_and_refuses_an_unknown_one` (1 failed, 22 passed) | killed, as predicted |
| M3 | the loop reads `session` instead of `session[:-1]`, so each session's last minute is judged | six tests (6 failed, 17 passed), listed below | killed, but not by the test the plan names |
| M4 | the above test's `minute.close > vah` becomes `>=` | `test_a_close_exactly_on_the_edge_is_inside` (1 failed, 22 passed) | killed, as predicted |
| M5 | the run continues on a flip: `if op is None or op.side != side` becomes `if op is None` | `test_the_other_side_is_a_new_run_and_not_a_continuation`, `test_a_rejection_at_a_flip_publishes_before_the_run_it_killed` (2 failed, 21 passed) | killed, and by more than the plan predicted |
| M6 | the `ACCEPTED` event carries `run.edge` instead of `accepted.edge_now` | `test_an_acceptance_carries_the_edge_of_the_minute_that_accepted_it` (1 failed, 22 passed) | killed, as predicted |
| M7 | `_SAME_MINUTE_ORDER` sorts `STARTED` before `REJECTED` | `test_a_rejection_at_a_flip_publishes_before_the_run_it_killed` (1 failed, 22 passed) | killed, as predicted |
| M8 | the remainder's tie goes to the higher price: the sort key's `p` becomes `-p` | `test_a_tie_in_distance_lands_on_the_lower_price` (1 failed, 22 passed) | killed, as predicted |
| M9 | `accepted_at`'s floor test `>=` becomes `>` | `test_an_acceptance_carries_the_edge_of_the_minute_that_accepted_it`, `test_accepted_at_takes_the_close_that_reaches_the_floor`, `test_accepted_at_reads_the_floor_of_each_close` (3 failed, 20 passed) | killed, and by more than the plan predicted |
| M10 | a value area that has gone is skipped, so the run is not ended | `test_a_value_area_that_goes_away_ends_the_run_and_starts_nothing` (1 failed, 22 passed) | killed, as predicted |

**No mutant survived.** No test was changed or weakened to kill one, and no test was added.

### M3's six failures, and the plan's prediction

```
FAILED tests/research/test_acceptance_replay.py::test_a_value_area_that_goes_away_ends_the_run_and_starts_nothing
FAILED tests/research/test_acceptance_replay.py::test_a_run_still_open_at_a_session_end_resets_and_the_last_session_stays_open
FAILED tests/research/test_acceptance_replay.py::test_each_close_carries_the_edge_of_its_own_minute
FAILED tests/research/test_acceptance_replay.py::test_volume_past_the_edge_is_measured_from_the_anchored_edge
FAILED tests/research/test_acceptance_replay.py::test_a_reset_is_not_a_verdict_and_publishes_no_rejection
FAILED tests/research/test_acceptance_replay.py::test_accepted_at_is_none_when_the_run_never_carries_enough_closes
```

The plan names `test_a_close_back_inside_ends_the_run_at_that_minute` as the killer, and that test
survives the mutant. Its session's two last minutes both close at 3300, which is inside either way, so
judging the final minute files nothing and starts nothing: the run is already closed and the result is
identical. The prediction was wrong on that row, and the mutant is still killed, by
`test_a_value_area_that_goes_away_ends_the_run_and_starts_nothing` among others, whose last minute closes
at 3316 and would open a second run.

M1, M5 and M9 each killed more than the plan named. In every case the named test did fail; the extra
failures are the other tests that read the same behaviour, which is the same shape of finding L1 recorded
for M5.

## 5. Deviations from the plan and the brief

Points of record, no behaviour deviates from the plan:

- **The red module's imports.** The stub imports only what its signatures, decorators and constants use,
  because the pre-commit hook runs ruff on the staged files and `F401` would refuse a commit carrying
  `timedelta`, `field`, `replace` or `COUNT_RULES` while every body raised. Those three names and the
  `from ..indicators.volume_profile.acceptance import COUNT_RULES` line arrive with the implementation
  in the green commit. `COUNT_RULES` is imported rather than restated, as the plan's I4 requires, and the
  import resolves under the brief's `pythonpath=src .` form.
- **`expected_events` composes `accepted_at`.** The plan describes the gate in both functions.
  `expected_events` finds its accepting close by calling `accepted_at(run, min_closes, lambda _close:
  min_volume)`, so there is one copy of the rule rather than two.
- **`with_level` has no test.** The plan's test table has no row for it, and the brief asks for one test
  per row, so it is the one public function this leg ships unpinned. Its behaviour is the plan's: `val` and
  `vah` both set to `level`, both `None` when `level` is `None`. Its first caller is L2b's driver, which
  builds the fixed-level arms, so the leg that uses it is where a test for it belongs.
- **Two test helpers beyond the plan's `_j`.** `_at(minute)` names a minute's timestamp, and
  `_run_totalling_100_then_150()` builds the run whose cumulative volume is 100 at one close and 150 at the
  next. The three `accepted at` rows need those totals and no row's session produces them, so one named
  builder serves all three rather than three copies of the same tape.
- **The surface's field comments became docstring prose.** The plan writes them as trailing comments
  (`volume: int  # always > 0`, `end: str  # "inside", "flip", ...`). They are information a reader needs
  and not a record of how the code was written, so they went into the class docstrings, which keeps the
  comment budget free.
- **`_file` is the plan's `_end_run`.** The tracker's method takes an instrument and two prices because it
  publishes; the replay files a value, so it takes the list to append to, the open run, the end name and
  the minute.

## 6. The tree at the end

Taken after the mutation pass and before this report was committed, which is the only state at which the
report's own commit does not appear in the log.

```
PS> git log --oneline 70df26a2..HEAD
9bd8b111 feat(vp): add the acceptance replay's pure half
abed7c7f test(vp): pin the acceptance replay's pure half
```

```
PS> git status --short
?? BRIEF-L1.md
?? BRIEF-L2a.md
?? l1-msg-1.txt
?? l1-msg-2.txt
?? l1-msg-3.txt
?? l1-msg-4.txt
?? l2a-msg-1.txt
?? l2a-msg-2.txt
```

The untracked files are the two briefs and the six message files, which arrived with the dispatch and were
never mine to commit. Nothing under `src` or `tests` is outstanding.

Both new files are stored as LF in the index, which is what `core.autocrlf = true` normalizes them to. In
the working copy the module reads 305 CRLF and 0 bare LF, because `git checkout` rewrote it during the
mutation pass, and the test file reads 0 CRLF and 338 bare LF, because it was never checked out. The two
working copies differ and the index does not, which is why `git status` is clean for both.

## What the dispatching session still owes

The full suite. This leg ran only the one test file the brief named, never the whole tree, and never
anything that reads the database.

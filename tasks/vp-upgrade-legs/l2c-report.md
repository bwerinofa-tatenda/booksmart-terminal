# Leg L2c report: the acceptance scoring

Worktree `bs-vp-l2c`, branch `vp-upgrade-l2c`, started at `bcff6b26`. Plan:
`tasks/vp-upgrade-implementation-2026-09-22.md`, lines 767 to 858.

## 1. The shell check

First command run, per the brief:

```
PS C:\Users\Tatenda Bwerinofa\Projects\bs-vp-l2c> $PSVersionTable.PSVersion.Major
5
```

The shell is PowerShell 5, so the leg ran. The second precondition also held: `git rev-parse --short
HEAD` printed `bcff6b26`, and `git status --short` listed only `?? BRIEF-L2c.md`, which arrived with the
dispatch and is not mine to commit.

## 2. The commits

| sha | subject |
| --- | --- |
| `09846b6d` | `test(vp): pin the acceptance scoring` |
| `f9bd33f3` | `feat(vp): add the acceptance scoring` |

Full shas: `09846b6d039e3b32583a0c10d17af377fc1168f0`, `f9bd33f3b7fbddb2d3c84f0a1fb02055dbc58dda`.

No mutant survived, so no third commit was written and the `test(vp): kill the ... mutant` form was not
used. No existing assert was changed or weakened at any point.

## 3. Verify output

Every command was run from the worktree root in the brief's form, with `PYTHONPATH` unset:
`python -m pytest -o pythonpath=src tests/research/test_acceptance_scoring.py -q -p no:cacheprovider`,
and `python -m ruff check --no-cache src/booksmart/research/acceptance_scoring.py
tests/research/test_acceptance_scoring.py`.

### Red, before `09846b6d`

The file collects 27 tests. The plan's list at lines 846 to 854 is 12 rows, which became 15 tests
because the tie-break row and the reclaim row each split in two, and 12 more cover surface the list
does not name. Section 5 names all of them.

```
26 failed, 1 passed in 1.27s
```

Every failure is `NotImplementedError` and none is an import error: the run reports 26 `E
NotImplementedError` lines and 26 failures, and pytest collected and ran all 27 tests, which a bad
import would have stopped. Each traceback ends at the stub it called:

```
    def direction(side: str) -> str:
        """The race direction a run's side is scored in."""
>       raise NotImplementedError
E       NotImplementedError

src\booksmart\research\acceptance_scoring.py:60: NotImplementedError
```

The one test that passed in red is
`test_a_tally_has_no_rate_before_anything_is_decided`. The plan allows the dataclasses and
`Tally.rate` to be real in the red module, so that test had nothing to wait for. Every other test
calls a stub.

Ruff was not run by hand on the red tree, because the brief asks for it at green. The pre-commit
hook ran it on both staged files as part of the commit and printed:

```
All checks passed!
```

The commit-msg hook refused the first attempt at the red commit's message, on rule 6, a body line
past 72. The message was rewrapped and the commit went through on the second attempt. Both attempts
ran the same gates; the first made no commit.

### Green, before `f9bd33f3`

```
...........................                                              [100%]
27 passed in 0.25s
```

```
PS> python -m ruff check --no-cache src/booksmart/research/acceptance_scoring.py tests/research/test_acceptance_scoring.py
All checks passed!
```

No import sorting fix was needed, so the test file was not touched by the green commit. The green
commit is the module alone, 154 insertions and 20 deletions.

### After the mutation pass, on the restored tree

```
...........................                                              [100%]
27 passed in 1.98s
```

```
PS> python -m ruff check --no-cache src/booksmart/research/acceptance_scoring.py tests/research/test_acceptance_scoring.py
All checks passed!
```

## 4. The mutation pass

Run after `f9bd33f3` was committed, all six mutants from the plan's lines 855 and 856, each applied
with one `Edit` to the committed module, each followed by the file-scoped pytest with `--tb=no -rf`,
then restored with `git checkout HEAD -- src/booksmart/research/acceptance_scoring.py`.
`git diff --stat` printed nothing after every restore, and `git status --porcelain -- src tests`
printed nothing after the last one.

| Mutant | Change | Tests that failed | Verdict |
| --- | --- | --- | --- |
| M1 | the tie-break reversed: `rank` returns `-cell.min_closes, -gate` | `test_a_tie_in_the_rate_gap_goes_to_the_fewer_closes`, `test_a_tie_on_closes_goes_to_the_smaller_absolute_floor`, `test_a_tie_on_closes_goes_to_the_smaller_share` (3 failed, 24 passed) | killed |
| M2 | `product_verdict`'s base test `acc.rate > base` becomes `>=` | `test_a_rate_equal_to_the_base_rate_does_not_pass` (1 failed, 26 passed) | killed, as predicted |
| M3 | `best_cell`'s gate `min(acc.decided, rej.decided) >= min_decided` becomes `>` | the three M1 tests and `test_a_cell_below_the_minimum_decided_is_not_a_candidate` (4 failed, 23 passed) | killed, and by more than the plan predicted |
| M4 | `base_rate` adds a DOWN event's up-share instead of its complement | `test_a_down_event_is_worth_the_remainder_of_its_hour` (1 failed, 26 passed) | killed, as predicted |
| M5 | `reclaims` tests `armed is not None` instead of `armed == run.session` | `test_a_reclaim_does_not_cross_a_session` (1 failed, 26 passed) | killed, as predicted |
| M6 | `scored_runs` counts `"gone"` as a rejection | `test_scored_runs_ignores_a_gone_a_reset_and_a_toward_side_run` (1 failed, 26 passed) | killed, as predicted |

**No mutant survived.** No test was changed to kill one and none was added.

### M3's four failures, and where the plan's boundary sits

The plan names one killer for M3, "a cell with 29 decided excluded". That test is the boundary case
and it does fail. The other three are the tie-break tests, and they fail for a second reason: every
one of their cells has exactly 30 decided, which is the `min_decided` default, so `>` leaves the
candidate list empty and `best_cell` returns `None` where a cell was expected. The mutant cannot
survive anywhere a cell sits exactly on the bar, which is why four tests read it.

The plan's row therefore undercounts the killers, and the leg is stronger for it: the same
`min_decided` default appears in `product_verdict` at 20, where three tests use exactly 20 decided.
An equivalent `>` change there would return `insufficient` from
`test_a_product_passes_when_both_comparisons_clear`,
`test_a_rate_equal_to_the_base_rate_does_not_pass` and
`test_a_rejected_rate_matching_the_accepted_rate_does_not_pass`. That variant was not run, because
the brief asks for the six named mutants, and it is recorded here as the reading of the code rather
than as a measurement.

M1 and M3 kill more than the plan names, which is the same shape of finding L2a recorded for M1, M5
and M9. In both cases the named test did fail.

## 5. Deviations from the plan and the brief

Points of record. No behaviour deviates from the plan.

- **The red module's imports.** The stub imports only what its signatures, decorators and constants
  use, because the pre-commit hook runs ruff on the staged files and `F401` would refuse a commit
  carrying `AWAY`, `KINDS`, `accepted_at`, `first_touch_race`, `forward_window`, `math`, `statistics`
  or `ZoneInfo` while every body raised. All eight arrive with the implementation in the green
  commit. `Close`, `Judged`, `Run` and `RaceVerdict` are in the stub because their uses are
  annotations, which pyflakes counts.
- **`NEW_YORK` is defined in this module, not imported from `acceptance_replay`.** The brief's import
  list is `accepted_at`, `Run`, `Judged`, `Close`, `AWAY` and `KINDS`, and `NEW_YORK` is not on it, so
  the module takes its own `ZoneInfo("America/New_York")`. The string is the same one
  `acceptance_replay` holds, so the exchange clock now has two definitions in the layer. If the
  dispatching session wants one, the change is a single import line in the green commit and nothing
  else moves.
- **`KINDS` is read by a kind check, which the plan does not describe.** The plan's L2c surface does
  not list `KINDS` and no behaviour line mentions it, but the brief's import list does, and the only
  use that keeps `F401` honest is the guard. `_away_side` raises `ValueError` naming the five kinds
  for anything else, and returns the away side, or `None` for `"session"`, which has none. Both
  `scored_runs` and `reclaims` route through it, so a wrong kind fails there once rather than as a
  `KeyError` from `AWAY` in one of them. No test covers the raise: it is behaviour the plan does not
  ask for, and the brief says to cover the plan's cases.
- **`reclaims` on the `"session"` kind returns nothing.** `"session"` has no away side, so nothing
  ever arms and the list is empty. The plan's sentence is written for a fixed kind, and this is what
  the shared helper does with the one kind that is not fixed. Recorded because it is a behaviour the
  plan does not spell out.
- **`hourly_up_rate` and `base_rate` read `minute.hour` with no conversion.** The plan says "per UTC
  hour" and "its UTC hour", and a replay minute is a UTC minute start, so the field is the hour as it
  reads on the tape. `ny_minute_of_day` converts, because there the plan asks for New York. A minute
  handed to either function in another zone would be read in that zone, which is the one case the
  plan's wording does not cover.
- **Four signatures keep the plan's unannotated parameters.** `race_table(series, stamps, minutes,
  distance, hours)`, `base_rate(events, hourly)`, `share_floor_at(q, by_minute_of_day, overall)` and
  `scored_runs(runs, kind, min_closes, floor_at)` are written as the plan writes them. The return
  types are annotated, and adding parameter types would have meant importing `Bar` and
  `MarketHoursSpec` for pass-through arguments that `forward_window` already types.
- **`scored_runs`' signature is wrapped over three lines**, and `best_cell`'s `eligible` list
  comprehension over four, where the plan writes them as one line. Both exceed the repo's 100
  column setting. `E501` is not in the ruff selection, so this is a convention, not a gate.
- **Twelve tests beyond the plan's list.** The plan asks for "at least these" 12 rows, which become
  15 tests, and the file has 27. The extras cover four surface members the list does not name
  (`hourly_up_rate`, `minute_volume_medians`, `Tally.rate`, `ny_minute_of_day`), the three
  `product_verdict` outcomes the list does not name, the `"share"` arm of the tie-break, the
  `"session"` both-sides arm of `scored_runs`, the reclaim gate, and the "only the first" rule. Each
  is one clause of the plan's own behaviour text, and each of the six mutants is killed by a test the
  plan's list alone would not have had.
- **Test helpers.** Five, none of them the plan's: `_at(minute)` names a minute, `_c` and `_r` build
  a `Close` and a `Run` by hand rather than by replaying a tape through `segment_runs`, `_j` builds
  a `Judged` carrying the volumes a minute median is taken over, and `_cell` builds a `Cell` so the
  tie-break rows differ in one field. `_flat` is the fixed 150 floor, standing in for the fitted
  floor that only L2b has. Hand-built runs are the point of the plan's "hand-built races and runs",
  and a run produced by `segment_runs` would have made a scoring failure indistinguishable from a
  segmentation failure.
- **`race_table` is exercised with `hours=None`,** so completeness is `_window_complete`'s
  wall-clock count. Four bars cannot cover a 60 minute horizon, which is why the last two minutes of
  the test are UNSCORABLE rather than NEITHER, and the test says so by asserting the whole table.
  The `hours` path is `forward_window`'s own and is not this leg's to test.
- **`direction` reads a dict rather than branching,** so an unrecognised side raises `KeyError` at
  the lookup. The plan describes four inputs and no behaviour for a fifth, so no fifth is invented and
  no test asserts one.

## 6. `episode_outcomes`, checked against the plan

The brief asked for the differences to be recorded. There is no behavioural difference, and two
naming ones:

- `forward_window(series, stamps, at, horizon, *, hours=None)` takes the minute as `at` where the
  plan's `race_table` line says `minute`, and `hours` is keyword-only. The plan's own call,
  `forward_window(series, stamps, minute, HORIZON, hours=hours)`, is valid as written.
- It returns the three-tuple `(reference, window, complete)`, which the plan's `race_table`
  description unpacks exactly: `UNSCORABLE` when the reference is `None`, else
  `first_touch_race(reference, distance, window, window_complete=complete)`.
- `first_touch_race(reference, distance, bars, *, window_complete=True)` matches the plan's call
  with no change.

## 7. The tree at the end

Taken after the mutation pass and before this report was committed, which is the only state at which
the report's own commit does not appear in the log.

```
PS> git log --oneline bcff6b26..HEAD
f9bd33f3 feat(vp): add the acceptance scoring
09846b6d test(vp): pin the acceptance scoring
```

```
PS> git status --short
?? BRIEF-L2c.md
?? tasks/vp-upgrade-legs/l2c-report.md
```

The untracked files are the brief, which arrived with the dispatch, and this report, which this
commit carries. The two message files that held the commit messages were deleted as the brief asks,
each after its commit. Nothing under `src` or `tests` is outstanding.

Both new files are stored as LF in the index, which is what `core.autocrlf = true` normalizes them
to. `git` warned that the working copies will be rewritten to CRLF the next time it touches them, and
the mutation pass rewrote the module through `git checkout`, so the two working copies now differ
from each other and the index does not. `git status` is clean for both paths.

## What the dispatching session still owes

The full suite. This leg ran only the one test file the brief named, never the whole tree, and never
anything that reads the database.

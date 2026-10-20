# Implementation report: follow-through Steps 0 to 4 (2026-10-21)

```
STATUS: Steps 0 to 4 done; Step 5 (smoke, full run, records) is the caller's
LAST UPDATED: 2026-10-21
DONE: Step 0 baseline 124 passed
      Step 1 red   52f01e47 test(follow-through): pair, flow and reading tests, red
      Step 2 green 223b6d91 feat(follow-through): score pairs, flow and readings
      Step 3 red   02ca0371 test(follow-through): slope, family and timing tests, red
      Step 4 green 14e7c166 feat(follow-through): statistics, families, timing, report
      four mutations run, each killed and reverted (table below)
      this report: the last commit on the branch
NEXT: caller rebases, fast-forwards main, runs Step 5 from the main tree (the worktree has no
      .env.prod; load() is written and has never run against the database)
OPEN: none that blocks. Items the plan was silent on are under "Decided" below.
```

Base: `9f47c91db06511e54405b37d5bd2890092ea4091`, confirmed by `git rev-parse HEAD` in the worktree
before any other step. Both shells were not needed; PowerShell answered with the full sha.

## Step 0: baseline

`PYTHONPATH=src python -m pytest tests/scripts/test_bar_patterns.py tests/scripts/test_bias_backtest.py -q`

```
124 passed in 8.40s
```

## Step 1: red, 52f01e47

Files: `scripts/follow_through.py` (skeleton) and `tests/scripts/test_follow_through.py` only.

`PYTHONPATH=src python -m pytest tests/scripts/test_follow_through.py -q`

```
FAILED tests/scripts/test_follow_through.py::test_follow_through_is_signed_by_push
FAILED tests/scripts/test_follow_through.py::test_past_open_needs_close_beyond_first_open
FAILED tests/scripts/test_follow_through.py::test_cap_limits_f_for_the_slope
FAILED tests/scripts/test_follow_through.py::test_flow_reads_missing_below_coverage_floor
FAILED tests/scripts/test_follow_through.py::test_strong_push_needs_control_and_unit
FAILED tests/scripts/test_follow_through.py::test_continuation_needs_flow_with
FAILED tests/scripts/test_follow_through.py::test_pause_needs_small_answer
FAILED tests/scripts/test_follow_through.py::test_reversal_after_weak_push_needs_answer_flow
FAILED tests/scripts/test_follow_through.py::test_strong_push_answered_strongly_splits_on_flow
FAILED tests/scripts/test_follow_through.py::test_answer_must_close_past_first_open
FAILED tests/scripts/test_follow_through.py::test_mirror_gives_same_reading[continuation]
FAILED tests/scripts/test_follow_through.py::test_mirror_gives_same_reading[pause]
FAILED tests/scripts/test_follow_through.py::test_mirror_gives_same_reading[weak]
FAILED tests/scripts/test_follow_through.py::test_mirror_gives_same_reading[strong]
FAILED tests/scripts/test_follow_through.py::test_mirror_gives_same_reading[failed]
FAILED tests/scripts/test_follow_through.py::test_contrast_rows_flag_against_then_with
FAILED tests/scripts/test_follow_through.py::test_measure_pairs_counts_doji_and_missing_forward
FAILED tests/scripts/test_follow_through.py::test_pair_outcome_is_excess_signed_by_push
18 failed in 1.46s
```

Exception types over the run (`--tb=short`, lines starting `E   <Type>`): `AssertionError: 17`, and the
18th failure is a bare `assert` (also an AssertionError). No ImportError, AttributeError, KeyError,
TypeError or StopIteration. Baseline of Step 0 still `124 passed`; ruff on both files
`All checks passed!`.

## Step 2: green, 223b6d91

```
tests/scripts/test_follow_through.py            18 passed in 0.86s
test_bar_patterns.py + test_bias_backtest.py    124 passed in 1.72s
ruff check --no-cache (both files)              All checks passed!
```

All hand values of the plan matched on the first run (F 0.4, -0.1; y -1/3; raw[4] -0.9; counts
doji 1, pairs 4, no_forward 2, no_unit 40).

## Step 3: red, 02ca0371

Test file alone (`git show --stat HEAD`: one file, 151 insertions).

```
10 failed, 18 passed in 1.51s
FAILED ...::test_clustered_slope_hand_computed
FAILED ...::test_slope_on_indicator_is_mean_difference
FAILED ...::test_slope_contributions_average_to_slope
FAILED ...::test_member_gates
FAILED ...::test_stage_one_is_two_sided
FAILED ...::test_confirmation_needs_same_sign_in_holdout
FAILED ...::test_stage_two_line_scales_with_candidate_count
FAILED ...::test_expected_candidates_is_two_sided
FAILED ...::test_bucket_line_is_two_sided
FAILED ...::test_timing_values_by_kind
```

Exception types: `AssertionError: 10`, nothing else. Ruff clean.

## Step 4: green, 14e7c166

```
tests/scripts/test_follow_through.py            28 passed in 1.33s
test_bar_patterns.py + test_bias_backtest.py    124 passed in 3.99s
all three files together                        152 passed in 3.22s
ruff check --no-cache (both files)              All checks passed!
```

The plan's hand values for the slope, the D9 fixture (`t` 2.0 on the holdout rows of M) and the
bucket line all matched without a test edit. `git diff 9f47c91d --stat -- src config skills
alembic frontend scripts/bias_backtest.py scripts/bar_patterns.py` is empty.

### Mutations

Each mutant was applied with an edit, `git diff --stat` showed it present, the file-scoped tests
ran, then `git checkout -- scripts/follow_through.py` and `git status --short
scripts/follow_through.py` printed nothing.

| # | mutation | killed by | failure |
|---|---|---|---|
| 1 | `reading_of`: `past_open(b1, b2)` dropped from `answer` | `test_answer_must_close_past_first_open` | `assert 'FAILED_PUSH' is None` for b2 (108.5, 109, 99, 100.5) |
| 2 | `measure_pairs`: side from `b2.close > b2.open` instead of `d1` | `test_pair_outcome_is_excess_signed_by_push` | `y should be -1/3, got 0.33333333333333326` |
| 3 | `clustered_slope`: `g / (g - 1)` dropped from `var` | `test_clustered_slope_hand_computed` | `slope 1.0, t 2.0, got (1.0, 2.82842712474619)`; also `test_stage_two_line_scales_with_candidate_count` through its arrange assert (`t` 2.108) |
| 4 | `judge_family`: stage 1 `d_t >= EDGE_T` without `abs` | `test_stage_one_is_two_sided` | `a negative slope should be a candidate`; also `test_confirmation_needs_same_sign_in_holdout` |

Every mutant failed only tests that name its guard; 4 of 4 killed, no survivor. One harness note:
the first attempt at mutant 2 was refused by the edit tool (the file had changed on disk after the
revert of mutant 1) and no mutant was applied, so that run showed `28 passed`. I re-read the file,
re-applied the mutation, confirmed the diff, and the run above is the real one.

## Smoke check on synthetic data (not committed)

The loader can't run here, so I ran `analyse` and `render` on seeded random-walk minute bars for
every contract window (scratch script under the scratchpad, not in the branch), `n_perm=50`:
analyse 11.8 s, 235 report lines, no exception. The primary table had 3 rows, the secondary 6, the
flow 3, the readings 36, the scope pair table 9 rows, the F-bin table 15 rows, and both timing
tables one row per tested timed member. 30m pair counts came out at GC 6,338, ES 3,812, NQ 3,812
against the Premises sizing of 6,436, 3,852 and 3,937 (synthetic data, so the closeness only shows
the pair accounting is wired the same way). The detail-block path was exercised by forcing one
stage-1 candidate, one pass and one slot-clearing member onto a copy of the study; it printed the
bucket, slot and ISO-week tables. This says nothing about real data.

## Decided (the plan was silent or left a choice)

1. **Skeleton imports.** Step 1's skeleton imports only the names its stubs use; the rest of D1's
   imports arrived with the code that uses them, so no `noqa: F401` was needed and the pre-commit
   ruff gate passed on every commit. The final import set is D1's plus `argparse`, `ALPHA`,
   `CONTRACTS`, `FIRST_BAR`, `LAST_BAR`, `MIN_*`, `PERMUTATIONS`, `PRODUCTS`, `SLOT_MIN_ROWS`,
   `WEEKDAYS`, `WINDOW_ORDER`, `WINDOWS`, `window_of`, `runs_z` (all from `bar_patterns` or
   `bias_backtest`, none copied).
2. **Step 1 stubs.** `analyse`, `render`, `load` raise `NotImplementedError`; every other function
   returns a neutral value as the plan says.
3. **Non-consecutive pairs.** In `measure_pairs`, a pair whose candles don't touch
   (`b1.end_epoch != b2.start_epoch`, a thin candle dropped by `build_candles`) is skipped without a
   counter; D3 names no counter for it. The order is: no unit (counts the session's candles),
   non-consecutive, doji, no forward.
4. **Loader.** `FLOW_BARS_SQL` selects the columns D2 lists. NULL or empty volume cells are read as
   0 in Python (`row[...] or 0`) rather than with a SQL `COALESCE`. `minutes[contract][epoch]` adds
   `bid + ask` across rows of one minute, so a duplicated minute stays consistent with the candle
   volume, which sums the same rows. `load()` returns `(bars, minutes)`; `analyse(bars, minutes,
   n_perm)` takes both and `measure_pairs` gets the flat `minutes` keyed by contract.
5. **Sxx guard.** `clustered_slope` and `slope_contributions` treat `Sxx <= 1e-18` as no spread
   (the plan says `Sxx == 0`); the two agree on the fixtures and the guard survives float noise.
6. **`confirmed(v, line)`** is a public helper used by `judge_family` and by the report's
   "confirmed" count.
7. **Detail blocks.** Besides the three reasons in D10 (stage-1 candidate, pass, timing candidate)
   a member whose slot test clears the slot-family line also gets a block, because D10 says its
   slots are read when its p clears and the block is where the slot table prints. A flow contrast
   gets only the ISO-week table (it is never timed).
8. **Report shape.** One table builder serves the primary, secondary, flow and readings tables
   (`_core_cells`: n, sessions, estimate, t, discovery, discovery t, holdout, holdout t,
   consistent bar, stage 1, holdout direction x t, PASS). An untested row shows n, sessions and
   `thin`. The family summary is one table of the four families plus the bucket, slot and runs
   lines and the D2 sentence. The raw[1] and raw[4] slopes use the capped F and are printed on the
   primary and secondary rows.
9. **Done-when diff check.** The plan's `git diff a802d5d8 --stat -- src ...` was run against the
   branch base `9f47c91d` instead; both main commits are ancestors of the branch and the output is
   empty either way.

## Not run, by rule

The full suite, `ruff check --no-cache src scripts tests`, `python scripts/vale_changed.py`, the
database load, and Step 5 (smoke against the database, the full 10,000-permutation run, the results
file, the ledger entry) belong to the caller.

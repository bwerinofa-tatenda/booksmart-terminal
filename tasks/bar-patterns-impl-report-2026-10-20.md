# Bar-pattern implementation report, Steps 0 to 4

```
STATUS: done (Steps 0 to 4); Step 5 is the caller's
LAST UPDATED: 2026-10-20 (after the mutation runs)
DONE: Step 0 baseline 83 passed; Step 1 red 5dfc97e4; Step 2 green 963e9e07;
      Step 3 red 93dc7bac; Step 4 green 125b5c8d; three mutations run, killed, reverted
NEXT: caller merges, runs the smoke and the full run (plan Step 5), then the full gates
OPEN: one mutant outside the plan's three survives at the measure() seam (see Mutations)
```

Worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal-wt-bar-patterns`, branch
`bar-patterns`, base `dab425563f774f3a7ea4094de2aa55ff7ce78615` (matches the brief's base,
checked with `git rev-parse HEAD` in Bash).

## Step 0

`PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` -> `83 passed in 1.15s`.

## Step 1 (red), `5dfc97e4`

`test(patterns): red tests for detection and pipeline`. Files: `scripts/bar_patterns.py` (skeleton,
stubs return neutral values; `render`, `load`, `main` raise `NotImplementedError`) and
`tests/scripts/test_bar_patterns.py` (34 tests).

Red run: `34 failed in 2.63s`, no `error` in the summary. The failure lines were all
`AssertionError`, for example `outside bar closing at 0.97 of range not found`,
`ES: 1440 minutes disagree with general_bucket, first at 1791936000`,
`expected one GCZ6 session on 2026-08-03`, `sixth session unit is None`,
`discovery baseline {}`, `a window crossed the weekend`. A grep of the `E  ... Error` lines found
no `ImportError`, `KeyError` or `TypeError`.

Gates: bias baseline `83 passed in 0.86s`; `ruff --no-cache` on the two files `All checks passed!`.

## Step 2 (green), `963e9e07`

`feat(patterns): detect, sessions, units and forward moves`. File: `scripts/bar_patterns.py`.

- `PYTHONPATH=src python -m pytest tests/scripts/test_bar_patterns.py -q` -> `34 passed in 0.85s`
- `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` -> `83 passed in 0.90s`
- `python -m ruff check --no-cache scripts/bar_patterns.py tests/scripts/test_bar_patterns.py` ->
  `All checks passed!`

No expected value disagreed with the code.

## Step 3 (red), `93dc7bac`

`test(patterns): red tests for verdicts and families`. File: `tests/scripts/test_bar_patterns.py`
only (seven tests appended).

Red run: `7 failed, 34 passed in 1.37s`. Each failure an assertion, for example
`a cell of 30 events over 20 sessions not tested`, `positive discovery cell with t 27 not a
candidate`, `assert None == 1.645`, `a lone candidate at holdout t 2.0 did not pass`,
`expected 3 tested cells, got 0`, `assert 0.0 < 0`. The arrange assertion of
`test_stage_two_line_scales_with_candidate_count` (holdout clustered t is 2.0) passed against the
stub, so the fixture is right before the code exists.

Gates: bias baseline `83 passed`; ruff on both files `All checks passed!`.

## Step 4 (green), `125b5c8d`

`feat(patterns): verdicts, families, slots and report`. File: `scripts/bar_patterns.py`.

- `PYTHONPATH=src python -m pytest tests/scripts/test_bar_patterns.py -q` -> `41 passed in 1.01s`
- `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` -> `83 passed in 0.99s`
- both files together after the mutation runs: `124 passed in 1.71s`
- `python -m ruff check --no-cache scripts/bar_patterns.py tests/scripts/test_bar_patterns.py` ->
  `All checks passed!`
- `git diff 2c558834 --stat -- src config skills alembic frontend scripts/bias_backtest.py` -> empty.

No expected value disagreed with the code.

Smoke on synthetic data (not committed, scratchpad script): random-walk 1m bars over every D3
window, `analyse(bars, 50)` then `render`. It took 5.9 s, found 23,706 events, and the verdict
table had exactly 240 rows of 20 columns (129 tested, 111 thin). The family summary, timing tables
and detail blocks all rendered. This exercised `analyse`, `slot_pass`, `bucket_family`, `render`;
`load` and `main` need the database and were not run (no database from the worktree). The SQL of
`load` was printed and read.

## Mutations (on commit `125b5c8d`)

Each mutant was applied, the diff was seen, the file-scoped tests run, and the file restored with
`git checkout -- scripts/bar_patterns.py`; `git diff --stat` was then empty.

| mutation | killing test | failure |
|---|---|---|
| `judge` uses `EDGE_T` (2.0) instead of `stage_two_line(k)` | `test_stage_two_line_scales_with_candidate_count` | `three candidates at t 2.0 should miss z* 2.128: [True, True, True]`; `1 failed, 40 passed` |
| `signed_excess` returns `side * fwd_long` (ignores `baseline`) | `test_signed_excess_subtracts_baseline` | `assert 0.5 == 0.3 +- 3.0e-07`; `1 failed, 40 passed` |
| `_outside` drops `_range(b2) >= FLOOR * u` | `test_size_floor_drops_small_outside_bar` | `range 15 at unit 20 should drop`; `1 failed, 40 passed` |

One attempt of the third mutation did not apply (the multi-line match failed on CRLF line endings
after the first `git checkout`); the check of the diff showed nothing, the run was discarded, and
the mutant was re-applied as a single-line change.

**Survivor outside the plan's three.** Probing the seam the report reads, I replaced
`baseline[half]` with `0.0` in the `signed_excess(...)` call inside `measure`. All 41 tests still
pass. `test_measure_baseline_is_per_half` pins the baseline `measure` computes, but no test asserts
that an `Event.excess` has the baseline subtracted, because the fixture of that test yields no
events (checked: 0 events, 20 candles with no unit). The unit test of `signed_excess` pins the
function and not its use. A 42nd test would close it: two weekly sessions of rising candles with
one outside bar that has a forward window, asserting the event's `excess` equals its raw move minus
the half's baseline. I did not add it: the frozen CONTRACT names 41 tests and 124 passing. The
caller decides.

## Decisions the plan did not make

- Step 1 commit holds the skeleton and the tests together, as the plan's Step 1 says ("Commit the
  two files alone"). The brief says red commits change only the test file; the test file can't
  import without the skeleton, so the plan's reading was taken.
- `Measured.no_unit` counts candles in sessions that have no unit (fewer than five earlier
  sessions). The plan says "events dropped for no unit", but an event can't be detected without a
  unit (the floor needs one), so a candle count is the only measurable thing. The report column is
  headed "candles with no unit".
- A candle's window for the floor-effect shares is the window of its end epoch, the same moment the
  event time uses.
- `Cell` carries a `key` property (product, timeframe, pattern, side), used by the families.
- The Step 1 `judge` stub returns a neutral `CellVerdict` per cell, so Step 3's tests fail on an
  assertion and not on a `KeyError`.
- Added beyond the plan's list, all in `scripts/bar_patterns.py`: a `Study` dataclass and
  `analyse(bars, n_perm)` that build every cell and verdict (so `render` takes a `Study` and a
  source string), `slot_pass` (one `bias_backtest.slot_test` per tested cell), `_confirmed` (the
  stage-two test shared by `judge` and the report), and the report helpers. `render(study, source)`
  is the final signature.
- `CellVerdict.holdout_t` is set for every tested cell, not only candidates, so the verdict table
  can print it; `passed` still needs a stage-one candidate.
- `load()` returns `{product: {contract: [Bar]}}`; bars carry volume 0 and the stored `source`.
- The weekday of an event is `session.strftime("%a")`, as `bias_backtest` does.
- The working tree files became CRLF after `git checkout` (autocrlf); this doesn't touch the
  committed content.

## Not run

Full suite, `ruff` over `src scripts tests`, `npx` anything, the smoke and full runs of Step 5,
`load` and `main` against Postgres: the caller's.

# BOOK-1 census: implementation report

## STATUS

- **STATUS:** in progress. Brief `tasks/book1-census-brief.md`, base `7b1ade8a`, branch
  `book1-census`, worktree `C:\Users\Tatenda Bwerinofa\Projects\bs-book1-census`.
- **LAST UPDATED:** 2026-09-25
- **DONE:**
  - `e4a5cd43` the report file.
  - `1ee2c641` red: the test file and the script with every public function stubbed.
  - (this commit) green: the implementation of `scripts/failed_auction_census.py`.
- **NEXT:** the mutation pass of brief section 12, one mutant at a time on
  `scripts/failed_auction_census.py`, each run with
  `$env:PYTHONPATH="src"; python -m pytest tests/scripts/test_failed_auction_census.py -q`,
  then reverted with `git checkout -- scripts/failed_auction_census.py` (safe: the green
  implementation is committed). Table goes in "Mutation table" below.
- **DECIDED:**
  - The continuation run checked the red set against brief section 11: all 23 items have at
    least one test, so no test was added.
  - A `main` smoke run on synthetic bars with the loaders faked (scratchpad only, not committed)
    rendered all fourteen sections and the CSV, exit 0, in about 5 s for three products over 14
    days.
- **OPEN:** see "Open items" below.

## Red run

`PYTHONPATH=src python -m pytest tests/scripts/test_failed_auction_census.py -q --tb=line`, the
error lines tallied:

```
     64 NotImplementedError
64 failed in 1.58s
```

`python -m ruff check --no-cache scripts/failed_auction_census.py tests/scripts/test_failed_auction_census.py`:
`All checks passed!`

## Green run

`$env:PYTHONPATH="src"; python -m pytest tests/scripts/test_failed_auction_census.py -q`:

```
................................................................         [100%]
64 passed in 1.18s
```

`python -m ruff check --no-cache scripts/failed_auction_census.py tests/scripts/test_failed_auction_census.py`:
`All checks passed!`

## Open items

Line numbers are against the green commit.

1. **State between probes** (`scripts/failed_auction_census.py:415`). Brief section 5 names two
   transitions (an unreclaimed probe leaves OUTSIDE; a close strictly inside turns INSIDE) and
   defines the start state by the last close. It is silent on a bar that closes at or beyond the
   reference without reaching the penetration. I read the state after every bar as "its close is
   strictly inside", which makes both named transitions consequences and matches the start rule.
   The other reading (only an unreclaimed probe leaves INSIDE) would count a push that starts from
   a close already beyond the level as a probe from inside.
2. **Prior RTH and pit are checked against the calendar's session** (`:291`). The brief says to
   take `prior_cash_session_extremes` and check coverage over "that ET date". When a whole cash
   session is missing, that helper returns an older session with full coverage, so the reference
   would be a stale level passing the gate. The script requires the returned date to equal the
   latest prior ET date with open cash minutes (`_prior_cash_date`), and otherwise gives `None`,
   which lists the day under the references' None days.
3. **"Which references ship" is per reference name** (`:1070`), `prior_rth_high` and
   `prior_rth_low` separately, following the brief's names. The build is per window, so the
   caller may want the pair summed; the per-name counts in the table allow either reading.
4. **Outcome series** (`:853`): the forward window reads the day's contract's own bars, so a
   window never mixes contracts across a roll.
5. **17:00 to 18:00 ET buckets as `after_close`** (`:438`). Brief section 6 ends `after_close` at
   17:00 and starts `overnight` at 18:00; the hour between is the daily break and holds no bar.
6. **`slot_test` statistic with fewer than two tested slots** (`:625`) is `None`, like `p`: the
   variance of one mean carries nothing.

## Mutation table

(Pending, see NEXT.)

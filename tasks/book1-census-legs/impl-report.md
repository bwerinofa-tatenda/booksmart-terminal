# BOOK-1 census: implementation report

## STATUS

- **STATUS:** in progress. Brief `tasks/book1-census-brief.md`, base `7b1ade8a`, branch
  `book1-census`, worktree `C:\Users\Tatenda Bwerinofa\Projects\bs-book1-census`.
- **LAST UPDATED:** 2026-09-25
- **DONE:**
  - `e4a5cd43` the report file.
  - (this commit) red: the test file and the script with every public function stubbed.
- **NEXT:** green commit: implement `scripts/failed_auction_census.py` until
  `$env:PYTHONPATH="src"; python -m pytest tests/scripts/test_failed_auction_census.py -q` passes.
- **OPEN:** none yet.

## Red run

`PYTHONPATH=src python -m pytest tests/scripts/test_failed_auction_census.py -q --tb=line`, the
error lines tallied:

```
     64 NotImplementedError
64 failed in 1.58s
```

`python -m ruff check --no-cache scripts/failed_auction_census.py tests/scripts/test_failed_auction_census.py`:
`All checks passed!`

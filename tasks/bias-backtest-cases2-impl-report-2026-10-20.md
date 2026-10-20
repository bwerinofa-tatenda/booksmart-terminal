# Bias backtest cases2: implementation report

```
STATUS: complete, all four steps committed, awaiting the caller's gates
LAST UPDATED: 2026-10-20
DONE: step 1 725c2571, step 2 67bd9165, step 3 2333655a (+ ad74a5c8 test-helper fix), step 4 4a468410
NEXT: caller: full suite, repo-wide ruff, vale_changed.py, live run, export, Dnnn row and parent AMENDED line
OPEN: none blocking; see Decided
```

Worktree `C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal-wt-bias-cases2`, branch `bias-cases2`, base
`51f08aa97390974d94d67ed170898a2ad347a612` (confirmed with `git rev-parse HEAD` before any change).
Plan: `tasks/bias-backtest-cases2-plan-2026-10-20.md`. Files touched: `scripts/bias_backtest.py`,
`tests/scripts/test_bias_backtest.py`, and this report. `git diff 51f08aa9 --numstat` on the tests:
`105 0` (additions only; no baseline assert edited; zero removed lines).

Fingerprint P2 lines (base, variant, hold, adds, day_limit, touches) were byte-identical to the plan at
all four steps (and again on the final tree).

## Step 1, red: 725c2571 `test(bias): pin the day limit on top`

pytest: `3 failed, 76 passed in 1.75s`. Failures, as the plan names:
- `test_the_account_limit_can_keep_the_per_product_limit_on`: `TypeError: simulate_account() got an unexpected keyword argument 'daily_limit'`
- `test_the_account_limit_on_top_still_flattens_and_resumes_next_session`: same TypeError
- `test_analyse_carries_the_day_limit_on_top_case`: `AttributeError: 'Analysis' object has no attribute 'daylimit_on_top'`

ruff: `All checks passed!`. Fingerprint: P2 lines equal; `daylimit_on_top: absent`, `adds_tight: absent`.

## Step 2, green: 67bd9165 `feat(bias): add the day limit on top case`

pytest: `79 passed in 0.75s`. ruff: `All checks passed!`. Fingerprint:

```
base: trades 353, total R 27.10, total $ 3327, sha256 3924fb7e5bf9b59884b6110af20dc22eab42dbb6fcd20ba0855203416618461c
variant: trades 337, total R -12.68, total $ -831, sha256 8a4319a482bac6bc386ceb8a4384748f604e92e32b82807c251460dd17969a31
hold: trades 347, total R 11.02, total $ 605, sha256 8c80612afa64c19f5975a1845e1a578d2ce62daafeba46d922c23945bc0d043f
adds: trades 306, total R 9.40, total $ 3091, sha256 fc38459f313c39baf98ac94f54a892a7bf34a1fb9717d51bf77641ccf5af5538
day_limit: trades 428, total R -46.41, total $ -3875, sha256 a5c1656c242f311024273ea1b05e660229b1e9c921811045785acbf073573dbe
daylimit_on_top: trades 287, total R -8.68, total $ 10, sha256 a5599e894791ee8db51f716c039e2ef9d3f998a803f6e0f62a86e0ad4257ec94
adds_tight: absent
touches: 16 sessions, sha256 f35864b420a25a64e7878f59e1825a7807e10ead01d00e05b875991743be4f2b
touches_on_top: 7 sessions, sha256 02407295e3eb3a8252bd80dc95cb163bfe9509d2ec7757382c0e15c6d6f4e742
```

New result (not checked against anything): case A on the pickled input = 287 trades, -8.68R, $10;
the $400 limit touches 7 sessions with the per-product limit on.

## Step 3, red: 2333655a `test(bias): pin add-on stops that never loosen`

pytest: `4 failed, 79 passed in 1.40s`. Failures:
- three tests: `TypeError: simulate() got an unexpected keyword argument 'never_loosen'`
- `test_analyse_carries_the_never_loosen_add_on_case`: `AttributeError: 'Analysis' object has no attribute 'adds_tight'`

ruff clean; fingerprint P2 lines equal (new case lines absent).

### Extra commit ad74a5c8 `test(bias): read the first trade of the add-on tapes`

First draft of the red helper `_tight` unpacked `(trade,) = ...trades`; tape A yields two trades (the
existing add-on test unpacks `first, second`), so after green the third test failed with
`ValueError: too many values to unpack (expected 1)`. That is a harness defect in my own just-written
test, not an expected value disagreeing with the engine. I fixed the helper to return `.trades[0]`
(the plan says "trade 0" for tape A) in its own test-only commit before the green commit, so red stays
before green. No asserted value was changed.

## Step 4, green: 4a468410 `feat(bias): add add-on stops that never loosen`

pytest: `83 passed in 1.01s`. ruff: `All checks passed!`. Fingerprint:

```
base: trades 353, total R 27.10, total $ 3327, sha256 3924fb7e5bf9b59884b6110af20dc22eab42dbb6fcd20ba0855203416618461c
variant: trades 337, total R -12.68, total $ -831, sha256 8a4319a482bac6bc386ceb8a4384748f604e92e32b82807c251460dd17969a31
hold: trades 347, total R 11.02, total $ 605, sha256 8c80612afa64c19f5975a1845e1a578d2ce62daafeba46d922c23945bc0d043f
adds: trades 306, total R 9.40, total $ 3091, sha256 fc38459f313c39baf98ac94f54a892a7bf34a1fb9717d51bf77641ccf5af5538
day_limit: trades 428, total R -46.41, total $ -3875, sha256 a5c1656c242f311024273ea1b05e660229b1e9c921811045785acbf073573dbe
daylimit_on_top: trades 287, total R -8.68, total $ 10, sha256 a5599e894791ee8db51f716c039e2ef9d3f998a803f6e0f62a86e0ad4257ec94
adds_tight: trades 306, total R 8.27, total $ 3001, sha256 d4d2958a3a3cceb4c01a9ae022a6fdb7e19052de8f7f4bd405a83811bc492063
touches: 16 sessions, sha256 f35864b420a25a64e7878f59e1825a7807e10ead01d00e05b875991743be4f2b
touches_on_top: 7 sessions, sha256 02407295e3eb3a8252bd80dc95cb163bfe9509d2ec7757382c0e15c6d6f4e742
```

New result: case B on the pickled input = 306 trades, 8.27R, $3001 (adds case: 9.40R, $3091). All four
hand-derived values of step 3 matched the engine on the first green run.

## Decided (not in the plan)

- Fixed-point runtime was not an issue: fingerprint runs finished in well under the 10-minute limit.
- `render`: the plan's E5 text gives the touched-sessions line and its blank for case A, then the case B
  section and add table. I closed the list with a final `""` so the report ends with a newline, as before.
- `_Entry` stop fields default to `stop=0.0, stop_reason="stop"`; they are written only when
  `never_loosen` is on (the legacy path ignores them, so the fingerprint is unchanged).
- A tie (entry price equal to stop) takes the breakeven reason, per E4 "at least as tight".
- Not run (caller's): full suite, repo-wide ruff, `vale_changed.py`, the live run.

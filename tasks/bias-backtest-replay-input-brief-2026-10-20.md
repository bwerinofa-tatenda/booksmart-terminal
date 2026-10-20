# Brief: the bias backtest reads the replay file (2026-10-20, D649)

Operator, 2026-10-20: "lets run the backtest on the data we have now". The engine
`scripts/bias_backtest.py` (plan `tasks/bias-backtest-2026-10-19.md`, CONTRACT amended D649) reads
the stored runs from `booksmart_data.outlook_runs`. It must also read the on-mark replay file
`D:/booksmart-data/research/bias_replay_2026-10-19.jsonl`. Research script only; nothing under
`src/`, no database write.

## The replay file (measured 2026-10-20)

One JSON object per line, 2,852 lines, every one `status: "answered"`. Keys used here:
`instrument` (`"GC"`, `"ES"`, `"NQ"`), `generated_at` and `as_of` as ISO-8601 strings with an
offset (`"2026-10-18T22:32:00+00:00"`), `status`, `permission` (`"LONG"`, `"SHORT"`, `"NONE"`).
Other keys (`facts`, `answer`, `usage`, ...) are ignored. `close_at` spans 2026-09-20 22:30Z to
2026-10-19 21:00Z. The replay keeps adding older marks on later nights.

## Changes, all in `scripts/bias_backtest.py`

1. **`--runs PATH`.** A new function reads the file into the same `dict[str, list[Run]]` that
   `load()` builds from `RUNS_SQL`: `generated_at` and `as_of` parsed into epoch seconds, `status`
   and `permission` (empty or missing permission becomes None, as in `load()`), each product's
   list sorted by `generated_at`. A run whose `generated_at` is before `BARS_FROM` is dropped
   (it predates the one-contract tape below), and the report says how many were dropped. When
   `--runs` is given, `load()` uses this instead of `RUNS_SQL`; bars and events still come from
   Postgres as now. Without `--runs`, behaviour is unchanged.
2. **`BARS_FROM` becomes `"2026-09-20 22:00:00+00"`.** Measured 2026-10-20: from that moment
   `minute_bars` holds exactly one contract per product (ESZ6 29,180 bars, GCZ6 29,465, NQZ6
   29,179). Keep the existing more-than-one-contract guard. Express `BARS_FROM` so the drop in
   item 1 compares against the same moment (one source, not two literals).
3. **Halves follow the input.** Stored runs keep discovery = sessions to 2026-10-13. Replay runs:
   discovery = sessions 2026-09-21 to 2026-10-02, holdout = 2026-10-05 onward. Add a constant for
   the replay boundary (`date(2026, 10, 2)`), and make the boundary a keyword parameter that
   reaches every `half_of` call (lines 650, 885, 889, 943 at `5f8d7799`) through `render`,
   default the existing `DISCOVERY_LAST`. No module global is reassigned at run time.
4. **The report's first paragraph** names its input (the stored runs, or the file path with the
   number of runs read and dropped) and the two halves it actually used, instead of the fixed
   "Discovery sessions 2026-10-07 to 10-13, holdout 10-14 to 10-19" text.

No other rule changes: entry, exits, stops, costs, news, daily limits, Part A, timing, the edge
bar and the permutations stay exactly as they are.

## Red, then green (two commits, test first)

In `tests/scripts/test_bias_backtest.py` (small: write a two- or three-line JSONL to `tmp_path`):
- The reader returns Runs per product with `generated_at` and `as_of` equal to the epoch of the
  ISO strings, sorted, and drops a run before `BARS_FROM`. Assert on the returned values.
- With the replay boundary, a 2026-10-02 session is discovery and a 2026-10-05 session is
  holdout; with the default, 2026-10-13 is discovery and 2026-10-14 holdout. Assert through
  `half_of` or `edge_verdict`'s return value, not the rendered text.

Commit the red alone, showing it fail for the stated reason (missing function or parameter), then
the fix. No mutation routine needed (research script, not the signal path); the red is the bar.

## Verification (file-scoped)

- `PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` (baseline at
  `5f8d7799`: run it first and record the count).
- `python -m ruff check --no-cache scripts/bias_backtest.py tests/scripts/test_bias_backtest.py`

Don't run the script against the database; the dispatching session does that.

## Anti-goals

No change to any trading rule or parameter, no per-session contract handling for data before
2026-09-20 22:00Z (later work), no new dependency, no other file, no deploy. Comments only where
the why isn't obvious; the D649 row holds the record.

## Hand-back

Work in your own worktree on a branch from `main` at the commit that adds this brief. Commit
path-scoped with a conventional prefix (`test(bias):`, `feat(bias):`), no AI attribution lines.
Report to `tasks/bias-backtest-replay-input-report-2026-10-20.md`: commits, red and green output,
ruff output.

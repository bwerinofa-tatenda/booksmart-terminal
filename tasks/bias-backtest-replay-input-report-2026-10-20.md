STATUS: done
LAST UPDATED: 2026-10-20
DONE: 24fa9b50 test(bias): pin the replay reader and the movable halves (red); 198b7d50 feat(bias): read the replay file and move the halves (green)
NEXT: the dispatching session runs `python scripts/bias_backtest.py --runs D:/booksmart-data/research/bias_replay_2026-10-19.jsonl --out <path>` against the database
OPEN: see the list at the end

# Report: bias backtest reads the replay file

Brief: `tasks/bias-backtest-replay-input-brief-2026-10-20.md`. Base: `edd2585d`.
Branch: `worktree-agent-a9eae8836fd77a69c`.

## Setup note

The worktree started at `a9d5b72c`, an ancestor of the brief's base. It carried no commits of its own, so I ran `git merge --ff-only edd2585d` before starting.

## Baseline

`PYTHONPATH=src python -m pytest tests/scripts/test_bias_backtest.py -q` at `edd2585d`: 54 passed.

## Red (24fa9b50)

```
FAILED test_replay_boundary_moves_the_halves_and_the_default_keeps_them
FAILED test_read_runs_parses_epochs_sorts_per_product_and_drops_runs_before_bars_from
FAILED test_render_names_its_input_and_accepts_the_replay_boundary
3 failed, 54 passed in 1.03s
```

Stated reason, from the output: `AttributeError: module 'bias_backtest' has no attribute 'read_runs'` and `... 'REPLAY_DISCOVERY_LAST'`. The halves test also needs the `discovery_last` parameter on `edge_verdict`.

## Green (198b7d50)

```
57 passed in 0.50s
python -m ruff check --no-cache scripts/bias_backtest.py tests/scripts/test_bias_backtest.py
All checks passed!
```

## What changed, all in `scripts/bias_backtest.py`

- `BARS_FROM = "2026-09-20 22:00:00+00"`; `BARS_FROM_EPOCH` is derived from it, so the SQL and the drop share one source. The more-than-one-contract guard is unchanged.
- `read_runs(path)` returns `(runs per product sorted by generated_at, count dropped before BARS_FROM)`. Empty or missing permission becomes None.
- `load(runs=None)` uses the given runs instead of `RUNS_SQL`; bars and events still come from Postgres.
- `--runs PATH` in `main`; builds the source text (runs read, runs dropped) and passes `REPLAY_DISCOVERY_LAST = date(2026, 10, 2)`.
- `half_of` and `edge_verdict` take `discovery_last` (default `DISCOVERY_LAST`). `render(..., discovery_last=, source=)` passes it through `_part_a` and `_part_b_case` to all four `half_of` call sites and both `edge_verdict` calls. No global is reassigned.
- The report's first paragraph now reads `Input: <source>. Discovery sessions A to B, holdout C to D.`, with the spans taken from the sessions in the outcomes.

## Check against the real file (read only, no database)

`read_runs('D:/booksmart-data/research/bias_replay_2026-10-19.jsonl')`: ES 944, NQ 944, GC 964 (2,852 total), 0 dropped, every list sorted. The script itself was not run against Postgres.

## OPEN

1. `_verdict_line` still says "With 9 sessions this is a smoke test, not proof." That text is fixed and is wrong for the replay input (about 20 sessions). The brief says no other changes, so I left it; the dispatching session should decide the wording.
2. `read_runs` skips a product outside GC, ES and NQ without counting it as read or dropped, as `load()` does; the file holds none, so "runs read" equals kept plus dropped.
3. The replay file has no run before 2026-09-20 22:00Z yet (0 dropped); the drop counter will matter once the replay adds older marks.

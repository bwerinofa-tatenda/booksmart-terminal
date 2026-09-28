# Candlestick review fixes F6, F8, F3, F4, F5

Worktree `candles-specialist`, started at `96cfdf12`. Every step ran through
`.csfix/bin/apply-edits.mjs`; no file was edited by hand.

## Before anything

- `$PSVersionTable.PSVersion.Major` printed `5`.
- `git rev-parse --short HEAD` printed `96cfdf12`, and `git status --short` listed only the
  untracked `BRIEF-*.md` files and `.csfix/`.
- `node --version` printed `v25.4.0`.

## Commits

```
$ git log --oneline 96cfdf12..HEAD
91cd0a25 fix(candles): replay the vote at the panel the signal used
a58ddf40 test(candles): pin how the replay reads the vote and the clamp
fec6b357 fix(candles): guard the timeframes lookup in both readers
a6dfb8db test(candles): read a malformed timeframes value as no state
5893a278 test(candles): pin the 15m state's staleness edge
```

## S1. F6: pin the 15m state's staleness edge

Tool: `APPLY S1 CHECK ok ops=1 files-written=1 (nothing written)`, then
`APPLY S1 ok ops=1 files-written=1 moved=0 deleted=0` (`OP S1.1 CREATE
tests/ai/test_orchestrator_candles_state.py`).

| verify | result |
| --- | --- |
| `pytest -o pythonpath=src tests/ai/test_orchestrator_candles_state.py -q -p no:cacheprovider` | pass, `2 passed in 2.64s` |
| `ruff check --no-cache tests/ai/test_orchestrator_candles_state.py` | pass, `All checks passed!` |

## S2. F8, red: a malformed timeframes value

Tool: `APPLY S2 CHECK ok ops=2 files-written=2 (nothing written)`, then
`APPLY S2 ok ops=2 files-written=2 moved=0 deleted=0` (S2.1 and S2.2).

| verify | result |
| --- | --- |
| `pytest -o pythonpath=src tests/ai/test_orchestrator_candles_state.py -q -p no:cacheprovider` | red as expected, `1 failed, 2 passed in 3.53s` |
| `pytest -o pythonpath=src tests/ai/test_mech_candles.py -q -p no:cacheprovider` | red as expected, `1 failed, 36 passed in 3.10s` |
| `ruff check --no-cache tests/ai/test_orchestrator_candles_state.py tests/ai/test_mech_candles.py` | pass, `All checks passed!` |

The error line the table names, in both runs:

```
E       AttributeError: 'list' object has no attribute 'get'
```

`src\booksmart\ai\orchestrator.py:321` for the first and
`src\booksmart\ai\mech_dimensions.py:1065` for the second, on the two `find` lines the brief names.

## S3. F8, green: guard the timeframes lookup in both readers

Tool: `APPLY S3 CHECK ok ops=2 files-written=2 (nothing written)`, then
`APPLY S3 ok ops=2 files-written=2 moved=0 deleted=0` (S3.1 and S3.2).

| verify | result |
| --- | --- |
| `pytest -o pythonpath=src tests/ai/test_orchestrator_candles_state.py tests/ai/test_mech_candles.py -q -p no:cacheprovider` | pass, `40 passed in 2.76s` |
| `ruff check --no-cache src/booksmart/ai/orchestrator.py src/booksmart/ai/mech_dimensions.py` | pass, `All checks passed!` |

## S4. F3 and F4, red: how the replay reads the vote and the clamp

Tool: `APPLY S4 CHECK ok ops=2 files-written=1 (nothing written)`, then
`APPLY S4 ok ops=2 files-written=1 moved=0 deleted=0` (S4.1 and S4.2, both in
`tests/test_candle_replay.py`).

| verify | result |
| --- | --- |
| `pytest -o pythonpath=src tests/test_candle_replay.py -q -p no:cacheprovider` | red as expected, `1 error in 2.79s` |
| `ruff check --no-cache tests/test_candle_replay.py` | pass, `All checks passed!` |

The error line the table names:

```
E   ImportError: cannot import name 'cap_move' from 'scripts.candle_replay' (C:\Users\Tatenda Bwerinofa\Projects\booksmart-candles\scripts\candle_replay.py)
```

## S5. F3, F4 and F5, green: replay the vote at the panel the signal used

Tool: `APPLY S5 CHECK ok ops=17 files-written=1 (nothing written)`, then
`APPLY S5 ok ops=17 files-written=1 moved=0 deleted=0` (S5.1 through S5.17, all in
`scripts/candle_replay.py`).

| verify | result |
| --- | --- |
| `pytest -o pythonpath=src tests/test_candle_replay.py -q -p no:cacheprovider` | pass, `14 passed in 2.20s` |
| `ruff check --no-cache scripts/candle_replay.py tests/test_candle_replay.py` | pass, `All checks passed!` |

## Anything that differed from the brief

Nothing. Every check line, every count, both red failures and every tool last line matched the
tables. `git status --short` listed only the untracked briefs and `.csfix/` after each commit.

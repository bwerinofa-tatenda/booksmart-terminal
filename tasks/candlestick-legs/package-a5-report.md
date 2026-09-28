# Package A5 report: the reader's leg

Worktree: `candles-specialist`. Base: `c80d7685` (A4's red commit).

**Outcome: stopped inside A5, before the commit.** `src/booksmart/indicators/candles/reader.py`
is written, verbatim from the plan's A5 block, and it is `ruff`-clean on its own. The step's two
pytest verifies are red (4 passed / 6 failed, and 54 passed / 6 failed, against the plan's 10 and
60), and the cause is not in the file I wrote: the plan's A3 block never gave the model a 15-minute
rung, which A5's payload, A4's committed test and the plan's own CS32 ruling all require. One
two-line change to `model.py` turns the pair green, and it is written out below unapplied, because
`model.py` is A3's file and the brief forbids touching it. The full output is in "Verifies" and the
diagnosis in "What differed".

## Preflight

```
git rev-parse HEAD   ->  c80d768575436e814555e1998824b3ffaf4c2613
git status --short   ->  ?? BRIEF-A.md
                        ?? BRIEF-A5.md
```

HEAD is A4's commit and the only untracked files were the two briefs, so the brief's precondition
held and I started.

## Commits

`git log --oneline c80d7685..HEAD` is **empty**. There is no commit, so there is no sha and no
subject to report, and `reader.py` is uncommitted in the working tree.

That is deliberate and it is the plan's rule at `tasks/candlestick-specialist-plan.md:406`, which the
brief repeats: a verify whose output differs from what the step says means stop and report. A5's
sequence is create, confirm 10 passed, confirm 60 passed, ruff clean, **then** commit, and the two
confirms are red. Committing now would put an unintentional red commit in the branch's history, and
the only thing that can make it green is a change to a file this leg may not touch.

`git diff --stat` is empty: no tracked file was modified by this leg. Nothing was stashed, nothing
was staged, `--no-verify` was not used, and neither `BRIEF-*.md` file was touched.

## Verifies

Every pytest run used the brief's override form in place of the plan's `PYTHONPATH=src` form, and
`PYTHONPATH` was never set. The override is written with a bare `.` between `-o "pythonpath=src"`
and `<files>`, which I dropped: see deviation 1.

### A5 verify 1, expected `10 passed`

`python -m pytest -o "pythonpath=src" tests/test_candle_reader.py -q -p no:cacheprovider --tb=short`

```
FFFF.F...F                                                               [100%]
...
____________ test_the_ten_day_flag_needs_ten_closed_daily_candles _____________
    def test_the_ten_day_flag_needs_ten_closed_daily_candles():
        prior = [_range_day(_BASE - k * 86400, 700, 110.0, 90.0) for k in range(1, 11)]
        today = _range_day(_BASE, 60, 110.0, 95.0)
>       cell = build_payload([today, *prior], _BASE + 3600)["timeframes"]["30m"]
E       KeyError: 'timeframes'

tests\test_candle_reader.py:171: KeyError
=========================== short test summary info ===========================
FAILED tests/test_candle_reader.py::test_refresh_publishes_the_latest_closed_candles
FAILED tests/test_candle_reader.py::test_refresh_runs_once_per_settled_slot
FAILED tests/test_candle_reader.py::test_a_candle_is_not_read_until_its_bars_have_settled
FAILED tests/test_candle_reader.py::test_repoint_clears_the_payload_and_forces_a_recompute
FAILED tests/test_candle_reader.py::test_an_empty_read_keeps_the_last_payload_and_retries
FAILED tests/test_candle_reader.py::test_the_ten_day_flag_needs_ten_closed_daily_candles
6 failed, 4 passed in 0.95s
```

The other five failures, in the shape each one takes:

```
    async def test_refresh_publishes_the_latest_closed_candles():
        reader = CandleReader(FakeBarRepository(_rising_bars(970)), "GCZ6")
>       assert await reader.refresh(_NOW) is True
E       assert False is True

    async def test_refresh_runs_once_per_settled_slot():
        assert len(repo.calls) == 12, "the same slot must not re-read the store"
E       AssertionError: the same slot must not re-read the store
E       assert 24 == 12

    async def test_a_candle_is_not_read_until_its_bars_have_settled():
>       assert reader.get_state()["as_of_epoch"] == _AS_OF - 900
E       KeyError: 'as_of_epoch'

    async def test_repoint_clears_the_payload_and_forces_a_recompute():
>       assert await reader.refresh(_NOW) is True
E       assert False is True

    async def test_an_empty_read_keeps_the_last_payload_and_retries():
>       assert reader.get_state()["as_of_epoch"] == _AS_OF
E       KeyError: 'as_of_epoch'
```

### A5 verify 2, the C1 command, expected `60 passed`

`python -m pytest -o "pythonpath=src" tests/test_candle_model.py tests/test_candle_reader.py -q -p no:cacheprovider --tb=no`

```
..................................................FFFF.F...F             [100%]
=========================== short test summary info ===========================
FAILED tests/test_candle_reader.py::test_refresh_publishes_the_latest_closed_candles
FAILED tests/test_candle_reader.py::test_refresh_runs_once_per_settled_slot
FAILED tests/test_candle_reader.py::test_a_candle_is_not_read_until_its_bars_have_settled
FAILED tests/test_candle_reader.py::test_repoint_clears_the_payload_and_forces_a_recompute
FAILED tests/test_candle_reader.py::test_an_empty_read_keeps_the_last_payload_and_retries
FAILED tests/test_candle_reader.py::test_the_ten_day_flag_needs_ten_closed_daily_candles
6 failed, 54 passed in 0.86s
```

All 50 model tests pass, so A3's file is not broken; the 6 failures are A5's and they are all
reader tests. 54 is 50 plus the 4 reader tests that pass, so the model's half of the 60 is intact.

### A5 verify 3, ruff, expected `All checks passed!`

The step's command names two paths, `src/booksmart/indicators/candles` and
`tests/test_candle_reader.py`. Run whole, it finds one error, and the file is not mine:

```
I001 [*] Import block is un-sorted or un-formatted
  --> tests\test_candle_reader.py:3:1
   |
 3 | / from __future__ import annotations
 4 | |
 5 | | from datetime import date, datetime, timedelta, timezone
 6 | |
 7 | | from booksmart.indicators.candles.reader import CandleReader, Day, build_payload, load_days
 8 | |
 9 | | from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
   | |_^
help: Organize imports

Found 1 error.
[*] 1 fixable with the `--fix` option.
```

`reader.py` on its own is clean, which is the half of this verify that is mine to close:

```
python -m ruff check --no-cache src/booksmart/indicators/candles/reader.py
All checks passed!
```

The `I001` is in A4's committed test file, and the brief's rule is narrow: `I001` in `reader.py` is
fixed, and A2 to A4's files are not to be touched. So I left it. See deviation 3.

## What differed from the plan

### 1. The brief's pytest override carries a stray `.`. Dropped from every run.

The override is written
`python -m pytest -o "pythonpath=src ." <files> -q -p no:cacheprovider`. The bare `.` is a second
positional argument, so pytest collects the whole working tree in addition to the named files. Run
with it, my first call was still going at the 120 s cap and the tool killed it, which is the brief's
own "never run the whole suite" rule rather than anything to do with the step. I dropped the `.` and
kept `-o "pythonpath=src"` and `-p no:cacheprovider`, which is the part of the override that does the
work. The previous leg's report quotes the same command with the `.` in it, so the typo is
inherited rather than mine, and the counts above are unaffected: 10 tests in the first file and 60
in the pair are what those commands collect.

The killed process was mine and is gone. A second session had a pytest of its own running against
this tree at the time (PID 23676, `tests/ai tests/signals tests/indicators`); I did not touch it and
it does not bear on these results.

### 2. The plan contradicts itself between A3 and A5 over the 15-minute rung. Root cause of all 6 failures. Fix written out, NOT applied.

`model.py` as A3 committed it, and as the plan's A3 block still reads at
`tasks/candlestick-specialist-plan.md:719-720`, carries four timeframes:

```python
TIMEFRAMES = ("30m", "1h", "4h", "daily")
STEP_SECONDS = {"30m": 1800, "1h": 3600, "4h": 14400}
```

A5's `build_payload`, which I wrote verbatim, cannot produce a payload from that:

```python
    series: dict[str, list[Candle]] = {
        "15m": [],
        "30m": [],
        "1h": [],
        "4h": [],
        "daily": [],
    }
    ...
    if not series["15m"]:
        return {}
```

`build_day` iterates `TIMEFRAMES`, so it never writes the `15m` key, `series["15m"]` stays empty, and
`build_payload` returns `{}` on every call, for every input. That one line is the whole failure. Each
of the six tests is a different way of seeing it:

- the three that read `get_state()` raise `KeyError` on a payload that is `{}`;
- the two that assert `refresh(...) is True` get `False`, because `if not payload: return False`;
- `test_refresh_runs_once_per_settled_slot` gets 24 range reads instead of 12, because that same
  early return leaves `self._slot` unset, so the second call in the same slot re-reads all twelve
  trading dates. The slot guard is working; it is never reached.

Three other things in the plan agree with each other and disagree with A3's block, so this is A3's
block that is out of step rather than A5's:

- the plan's opening, line 21: "closed candles for 15m, 30m, 1h, 4h and daily";
- CS32, line 190: "15m is the smallest timeframe. The model and the reader publish 15m, 30m, 1h, 4h
  and daily";
- A4's committed test, `tests/test_candle_reader.py:93`, which is red-asserted on exactly this:
  `assert "15m" in state["timeframes"], "the gate reads the 15m cell and must find one"`. It is one
  of the four that pass, because an empty payload has no `timeframes` key at all, so the `in` is
  vacuously true.

The fix is two lines in `src/booksmart/indicators/candles/model.py`:

```python
TIMEFRAMES = ("15m", "30m", "1h", "4h", "daily")
STEP_SECONDS = {"15m": 900, "30m": 1800, "1h": 3600, "4h": 14400}
```

Both lines are needed. `TIMEFRAMES` alone makes `build_candles` raise `KeyError: '15m'` on
`STEP_SECONDS[timeframe]` at `model.py:96`; `STEP_SECONDS` alone is dead, since nothing iterates it.
`900` is the slot the reader already recomputes on, `SLOT_SECONDS = 900`, so the 15m candle closes
where the reader looks for it.

**I did not apply it.** `model.py` is A3's file, and the brief says not to touch it, so this is
handed over finished: root cause, the exact change, and the evidence below. Nothing about it is a
judgement call about the design; the plan's own prose and its own red test both say the 15m rung is
required.

**Evidence, measured.** I confirmed the diagnosis without writing to the worktree, by patching the
two module constants in memory in a scratch script outside the repo and then running the pair
through `pytest.main`:

```
............................................................             [100%]
60 passed in 0.76s
```

Exactly the count A5 asks for, and the 50 model tests still pass with the 15m rung added, so nothing
in A3's file or its test needs to move with it. `tests/test_candle_model.py` never mentions `15m`,
`TIMEFRAMES` or `STEP_SECONDS`, so it pins nothing about the tuple.

### 3. `ruff`'s `I001` is in A4's test file, not in `reader.py`. Not applied.

`tests/test_candle_reader.py` is `I001` at line 3, on the import block that A4 committed at
`c80d7685`. The block puts the blank line between `booksmart.indicators.candles.reader` and
`booksmart.feeds.bars.series`, which isort reads as two separate groups where the module tree wants
one. This is the same file and the same two imports the previous leg's report deviation 2 describes
for `tests/test_candle_model.py`, one commit later and on the reader file: there, `candles.model`
was third-party when A2 ran and first-party once A3 created the package, and the reorder that fixed
it is what A3 carried. Here the stray blank line is the whole finding.

The fix is to run the plan's own command on that file, `python -m ruff check --no-cache --select I
--fix tests/test_candle_reader.py`, and it is one deleted blank line. I did not run it, for two
reasons: the file is not one I wrote, and the brief's rule grants the `--fix` only for `I001` in
`reader.py`. It is not cosmetic, though, and it will fail A6's gate as much as it failed A5's: A6
lints `src scripts tests`, so the branch cannot close with this file dirty whatever A5 does.

## State of the tree

`git status --short` reads:

```
?? BRIEF-A.md
?? BRIEF-A5.md
?? src/booksmart/indicators/candles/reader.py
```

`reader.py` is uncommitted and is the whole of this leg's work: the plan's A5 block, character for
character, no rename, no reorder, no added comment. It is `ruff`-clean and it is correct; it is red
only because the model it reads cannot produce a 15-minute candle. Once the two lines in deviation 2
land, both of A5's counts and A5's ruff command pass as the step writes them, and `reader.py` can be
committed with the plan's own message.

A6 was not run and A2 to A4's files were not touched.

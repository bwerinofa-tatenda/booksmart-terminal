# Brief, leg L2g: leave the queue overflow spans out of parity

Decision D626 (`docs/work-inventory.md`). Plan: `tasks/vp-upgrade-implementation-2026-09-22.md`.
The reason for the change is `tasks/vp-acceptance-replay/nq-parity-diagnosis.md`, section 5. You
don't need to read either to do this brief; everything you need is below.

## Where you work

| | |
| --- | --- |
| Worktree | `C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade` |
| Branch | `vp-upgrade` |
| Base, which your first command must print | `05924ddebf442cf3a2bc361fe308e9a140e17591` |
| Files you edit | `scripts/replay_value_area_acceptance.py` and `tests/scripts/test_replay_value_area_acceptance.py` |
| File you create | the report, `tasks/vp-upgrade-legs/l2g-report.md` |
| Commit message files | `l2g-msg-1.txt` to `l2g-msg-4.txt` at the worktree root, untracked, never committed |

This brief lives in the main tree. Don't copy it into the worktree, and write nothing in the main
tree.

## What the change is

The parity phase compares the BREAK_ACCEPT episodes the live system stored with the ones the replay
produces from stored tape. When the live feed's queue overflowed, the live volume profile missed
trades that the tape still holds, so the two sides were fed different tape. Parity must leave out
every episode key whose minute lies in such a span, on both sides. The pass mark stays 0.90, and no
product is treated differently.

## Rules for this leg

- No database query, no `docker` command, and no run of any phase of the script. `--help` is the
  only way you run the script.
- Don't edit, create or delete anything under `tasks/vp-acceptance-replay/`.
- Don't touch any file under `src/`.
- Four commits, in this order: prefactor, red, green, report. Each is path-scoped:
  `git commit --only -F <message file> -- <paths>`.
- Commit subjects: `refactor(replay): ...`, `test(replay): ...`, `feat(replay): ...`,
  `docs(vp): ...`. Summary after the prefix at most 50 characters, lowercase, no trailing period.
  Body lines at most 72 columns. No em dash, no double hyphen in prose, no attribution line.
- A docstring is at most 15 lines and a comment block at most 3. No emoji.

## The three commands you verify with

Run each from the worktree, in PowerShell.

```powershell
$env:PYTHONPATH="src"; python -m pytest tests/scripts/test_replay_value_area_acceptance.py -q
```

```powershell
python -m ruff check --no-cache scripts/replay_value_area_acceptance.py tests/scripts/test_replay_value_area_acceptance.py
```

```powershell
$env:PYTHONPATH="src"; python scripts/replay_value_area_acceptance.py --help
```

Measured at the base on 2026-10-05: the first prints `14 passed`, the second `All checks passed!`.

## Commit 1, the prefactor. No test file changes

Move the arithmetic of `_parity_product` into a pure function, with no change in behaviour.

Add this dataclass and function directly above the `# ---- windows` divider comment, after
`precision_eligible`:

```python
@dataclass(frozen=True)
class ParityScore:
    """The stored keys set against the replayed ones, as counts and two rates."""

    inside: int
    outside: int
    replayed: int
    eligible: int
    matched: int
    recall: float | None
    precision: float | None
    unmatched_stored: tuple[EpisodeKey, ...]
    unmatched_replayed: tuple[EpisodeKey, ...]

    @property
    def passed(self) -> bool:
        return (
            self.recall is not None
            and self.precision is not None
            and self.recall >= PARITY_MARK
            and self.precision >= PARITY_MARK
        )
```

```python
def parity_score(
    stored: Sequence[EpisodeKey],
    replayed: Sequence[EpisodeKey],
    sessions: Sequence[Session],
    stored_spans: dict[str, tuple[datetime, datetime]],
) -> ParityScore:
    """Recall over the stored keys the replay reached, precision over the eligible replayed."""
    inside, outside = parity_universe(list(stored), list(sessions))
    matched, unmatched_stored, unmatched_replayed = match_parity(inside, replayed)
    eligible, precision = _parity_precision(
        replayed, unmatched_replayed, stored_spans, _live_minutes(sessions)
    )
    return ParityScore(
        inside=len(inside),
        outside=len(outside),
        replayed=len(replayed),
        eligible=len(eligible),
        matched=matched,
        recall=matched / len(inside) if inside else None,
        precision=precision,
        unmatched_stored=tuple(unmatched_stored),
        unmatched_replayed=tuple(unmatched_replayed),
    )
```

`_spans`, `_live_minutes` and `_parity_precision` are defined further down the file. That's fine:
they are module-level functions, resolved when `parity_score` is called.

Then make `_parity_product` call it. Its first lines become:

```python
    sessions, result = await _replay(product, window, None)
    _guard_cross_check(product, result)
    replayed = _replayed_keys(result)
    mine = [key for key in stored if product_of(key.instrument) == product]
    score = parity_score(mine, replayed, sessions, _spans(mine))
```

and every later use in that function reads the score: `score.recall`, `score.precision`,
`score.inside`, `score.outside`, `score.replayed`, `score.eligible`, `score.matched`,
`score.unmatched_stored`, `score.unmatched_replayed`, and `score.passed` for the returned flag. The
printed line and the report's text stay exactly as they are.

Verify: `14 passed`, ruff clean, and
`@(git diff --name-only HEAD -- tests).Count` prints 0 before you commit.

## Commit 2, the red

In the script, add three stubs directly below `parity_score`. Each body is its docstring and
`raise NotImplementedError`:

```python
def overflow_spans(rows: Sequence[dict[str, str]]) -> list[tuple[datetime, datetime]]:
    """The spans in which the live profile had lost trades to a full queue."""
    raise NotImplementedError


def outside_spans(
    keys: Sequence[EpisodeKey], spans: Sequence[tuple[datetime, datetime]]
) -> list[EpisodeKey]:
    """The keys whose minute lies in no span, in their input order."""
    raise NotImplementedError


def judged_parity(
    stored: Sequence[EpisodeKey],
    replayed: Sequence[EpisodeKey],
    sessions: Sequence[Session],
    overflow: Sequence[tuple[datetime, datetime]],
) -> tuple[ParityScore, ParityScore]:
    """Parity on every key, then on the keys outside the overflow spans (D626)."""
    raise NotImplementedError
```

In the test file, add `import pytest` to the imports, add `TapeMinute` to the names imported from
`booksmart.research.acceptance_replay`, and add `judged_parity`, `outside_spans` and
`overflow_spans` to the names imported from `scripts.replay_value_area_acceptance`. Add these two
helpers below `_sessions`:

```python
def _utc(*parts: int) -> datetime:
    return datetime(*parts, tzinfo=timezone.utc)


def _drop_row(prev_time: str, time: str, prev: str, value: str) -> dict[str, str]:
    return {"prev_time": prev_time, "time": time, "prev": prev, "value": value}
```

Add these three tests at the end of the file, as written. The row strings are the shape `psql`
returns for this table (measured 2026-10-05).

```python
def test_overflow_spans_run_from_a_rise_to_a_process_start_or_the_cme_day_end():
    rows = [
        _drop_row("2026-09-22 14:02:31.355697+00", "2026-09-22 14:03:10.27201+00", "0.0000", "812.0000"),
        _drop_row("2026-09-22 14:03:10.27201+00", "2026-09-22 14:03:52.773865+00", "812.0000", "900.0000"),
        _drop_row("2026-09-22 16:00:02.5+00", "2026-09-22 16:00:40+00", "900.0000", "0.0000"),
        _drop_row("2026-09-22 19:10:05.1+00", "2026-09-22 19:10:44.2+00", "0.0000", "40.0000"),
        _drop_row("2026-09-23 13:30:05.3+00", "2026-09-23 13:30:47.4+00", "5000.0000", "120.0000"),
    ]

    assert overflow_spans(rows) == [
        (_utc(2026, 9, 22, 14, 2), _utc(2026, 9, 22, 16, 0, 40)),
        (_utc(2026, 9, 22, 19, 10), _utc(2026, 9, 22, 21, 0)),
        (_utc(2026, 9, 23, 13, 30), _utc(2026, 9, 23, 21, 0)),
    ]
```

```python
def test_outside_spans_drops_a_key_from_the_span_start_up_to_its_end():
    span = (_utc(2026, 9, 22, 14, 2), _utc(2026, 9, 22, 16, 0, 40))
    before = EpisodeKey("NQZ6", "LONG", "PROMOTED", _utc(2026, 9, 22, 14, 1))
    at_start = EpisodeKey("NQZ6", "LONG", "PROMOTED", _utc(2026, 9, 22, 14, 2))
    inside = EpisodeKey("NQZ6", "LONG", "PROMOTED", _utc(2026, 9, 22, 15, 0))
    last_minute = EpisodeKey("NQZ6", "LONG", "PROMOTED", _utc(2026, 9, 22, 16, 0))
    after = EpisodeKey("NQZ6", "SHORT", "INVALIDATED", _utc(2026, 9, 22, 16, 1))

    kept = outside_spans([before, at_start, inside, last_minute, after], [span])

    assert kept == [before, after]
```

```python
def test_judged_parity_drops_overflow_keys_from_stored_and_replayed():
    span = (_utc(2026, 9, 22, 14, 2), _utc(2026, 9, 22, 16, 0, 40))
    good = EpisodeKey("NQZ6", "LONG", "PROMOTED", _utc(2026, 9, 22, 13, 0))
    stray_replayed = EpisodeKey("NQZ6", "SHORT", "PROMOTED", _utc(2026, 9, 22, 13, 30))
    lost_replayed = EpisodeKey("NQZ6", "SHORT", "INVALIDATED", _utc(2026, 9, 22, 15, 0))
    lost_stored = EpisodeKey("NQZ6", "LONG", "INVALIDATED", _utc(2026, 9, 22, 15, 30))
    minutes = tuple(
        TapeMinute(key.minute, 20000.0, True, ())
        for key in (good, stray_replayed, lost_replayed, lost_stored)
    )
    sessions = [Session("NQZ6", date(2026, 9, 22), minutes)]

    raw, judged = judged_parity(
        [good, lost_stored], [good, stray_replayed, lost_replayed], sessions, [span]
    )

    assert (raw.inside, raw.matched, raw.eligible) == (2, 1, 3), (
        "before the exclusion every stored and replayed key is counted"
    )
    assert raw.recall == 0.5
    assert raw.precision == pytest.approx(1 / 3)
    assert (judged.inside, judged.matched, judged.eligible) == (1, 1, 2), (
        "the stored key and the replayed key inside the span both leave, and the "
        "replayed key outside it stays eligible on the unfiltered stored span"
    )
    assert judged.recall == 1.0
    assert judged.precision == 0.5
```

Verify: `3 failed, 14 passed`, and each of the three failures is `NotImplementedError`. Paste that
output into the report. Ruff clean. Commit the two files together.

## Commit 3, the green

### The three functions

`overflow_spans` reads the rows in order. Each row is one change of the counter: `prev_time` and
`prev` are the sample before the change, `time` and `value` the sample after it. Parse the stamps
with `parse_stamp` and the numbers with `float`.

- A row where `value` is above `prev` is a rise. If no span is open, one opens at `prev_time`
  floored to its minute (`_floored`).
- A row where `value` is below `prev` is a process start. An open span closes at this row's `time`,
  not floored. If `value` is above zero, a new span opens at `prev_time` floored to its minute.
- No span runs past the end of the CME day it opened in. That end is
  `_day_start(cme_day(opened) + timedelta(days=1))`. Before handling a row, close an open span at
  its day end when the row's `time` is at or after that end. A span still open after the last row
  closes at its day end.
- Return the spans in the order they opened, each as `(start, end)`.

`outside_spans` keeps a key when no span has `start <= key.minute < end`.

`judged_parity` is exactly this. The stored span is read off the unfiltered stored keys on purpose:
it says when the live code ran for an instrument, and an overflow doesn't change that.

```python
    spans = _spans(stored)
    raw = parity_score(stored, replayed, sessions, spans)
    judged = parity_score(
        outside_spans(stored, overflow), outside_spans(replayed, overflow), sessions, spans
    )
    return raw, judged
```

Keep the one-line docstrings from the red, or extend them within the 15-line cap.

### The query

Add this constant directly below `PRINTS_SQL`:

```python
OVERFLOW_SQL = """
COPY (SELECT prev_time, time, prev, value FROM (
        SELECT time, value,
               lag(value) OVER (ORDER BY time) AS prev,
               lag(time) OVER (ORDER BY time) AS prev_time
        FROM public.system_metrics
        WHERE component = 'feed' AND metric_name = 'queue_overflow_drops'
          AND instrument = '{product}' AND time >= '{start}' AND time < '{end}') AS s
      WHERE prev IS NOT NULL AND value <> prev ORDER BY time) TO STDOUT WITH CSV HEADER
"""
```

Add this loader below `_bar_rows`:

```python
def _overflow_rows(product: str, window: tuple[datetime, datetime]) -> list[dict[str, str]]:
    filled = {"product": product, "start": _stamp(window[0]), "end": _stamp(window[1])}
    return query(OVERFLOW_SQL.format(**filled))
```

### The wiring in `_parity_product`

Replace the `score = parity_score(...)` line of commit 1 with:

```python
    overflow = overflow_spans(_overflow_rows(product, window))
    raw, score = judged_parity(mine, replayed, sessions, overflow)
```

So everything the function already reports (the two tables, the per-day unmatched list, and the
returned pass flag) now reads the judged score. Then:

1. The printed line becomes
   `{product}: recall R, precision P (every key: R0, P0)`. The judged pair comes first and the raw
   pair goes in the brackets. All four go through `_pct`.
2. Directly under the `## {product}` heading and its blank line, before the first table, add two
   lines and a blank line after each:
   - `Overflow exclusion (D626): N spans; A of B live minutes, S stored keys, and T replayed keys excluded; universe kept K of U (X).`
     where N is `len(overflow)`, B is the size of `_live_minutes(sessions)`, A is how many of those
     minutes lie in a span, S is `len(mine)` minus the stored keys left by `outside_spans`, T is the
     same for `replayed`, K is `score.inside`, U is `raw.inside`, and X is K over U through `_pct`
     (`n/a` when U is 0).
   - `On every key, before the exclusion: recall R0, precision P0 (M0 matched of U stored in the universe, E0 eligible).`
     from `raw`.

In `_phase_parity`, directly after the `_header(...)` call's lines and before the first product,
add this paragraph and a blank line:

```text
Parity is judged on the episodes outside the live feed's queue overflow spans (D626). A span opens at the minute of the last sample before `feed.queue_overflow_drops` rises, and runs to the next process start or the end of the CME day. Keys inside a span leave both sides. The mark is 0.900 for every product.
```

Write it as one string per sentence if the line length needs it; the report line itself is one
paragraph.

Verify: `17 passed`, ruff clean, and `--help` exits 0. Commit the script alone.

## Commit 4, the report

`tasks/vp-upgrade-legs/l2g-report.md`, created before you write any code and updated at each
commit, with a `STATUS` block at its top (`STATUS`, `LAST UPDATED`, `DONE` with each sha, `NEXT`,
`OPEN`). It carries the red run's output, the green run's output, the ruff output, and anything
you had to decide that this brief didn't. Take `LAST UPDATED` from
`(Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")`; never type a time.

## What you return

The four commits (sha and subject), the three test counts (14, then 3 failed and 14 passed, then
17), and every `OPEN` item.

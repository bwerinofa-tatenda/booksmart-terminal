# Brief, leg L2i: fix what the R8 overlap report counts as standing

Plan: `tasks/vp-upgrade-implementation-2026-09-22.md` (decision I20, premise 12). You don't need to
read the plan to do this brief; everything you need is below.

## Where you work

| | |
| --- | --- |
| Worktree | `C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade` |
| Branch | `vp-upgrade` |
| Base, which your first command must print | `1ad151fd9c3c049c20b1d767646f4c4515873475` |
| Files you edit | `scripts/replay_value_area_acceptance.py` and `tests/scripts/test_replay_value_area_acceptance.py` |
| File you create | the report, `tasks/vp-upgrade-legs/l2i-report.md` |
| Commit message files | `l2i-msg-1.txt` to `l2i-msg-6.txt` at the worktree root, untracked, never committed |

This brief lives in the main tree. Don't copy it into the worktree, and write nothing in the main
tree.

## Why

The `r8` phase ran for the first time on 2026-10-05 at 05:20Z and exited 0, but its report is
wrong. The phase asks, for each WAIT the directive engine issued, which accepted runs were standing
at that moment. Three defects:

- **E.** `_standing` lets a run with no end stamp stand forever. A run still open when its session
  ends is filed with `ended_at=None`, and the test `run.ended_at is None or run.ended_at > wait`
  then holds at every later WAIT. The report listed, at gold's one WAIT of 2026-09-24T01:00Z,
  session acceptances of 2026-09-08, 2026-09-16, and 2026-09-22. It listed acceptances at an ES
  WAIT of 2026-10-05T04:00Z, which is after the end of the replayed window. Three smaller faults
  sit in the same function: it lists a run only at the first WAIT it stands at, where the plan asks
  for each WAIT's standing runs; it doesn't say when a WAIT's contract or day wasn't replayed, so a
  zero there reads as "nothing stood"; and it compares minute starts with the WAIT, though a
  minute's close is known only when the minute ends, and every WAIT is stamped within seconds of
  the top of an hour.
- **F.** `SIGNALS_SQL` joins `signal_events` with an inner join, so a signal with no outcome row
  never reaches the report. That is 159 of the 362 signals since 2026-09-01. The report's signals
  table also doesn't say how many signals it compared, so an empty table can't be read.
- **G.** The plan's check for this phase says the report lists 15 WAITs "or states the count it
  found and why it differs". The report states neither a total nor a reason.

## Rules for this leg

- No database query, no `docker` command, and no run of any phase of the script. `--help` is the
  only way you run the script.
- Don't edit, create, or delete anything under `tasks/vp-acceptance-replay/` or under `src/`.
- Six commits, in the order below. Each is path-scoped:
  `git commit --only -F <message file> -- <paths>`. Never `git stash`, never `--no-verify`.
- Use the subjects given. Add a short body that says why. Body lines at most 72 columns. No em
  dash, no double hyphen in prose, no attribution line, no emoji.
- A docstring is at most 15 lines and a comment block at most 3. Code lines at most 100 columns.
- Type the test code as written. If a test doesn't fail, or doesn't pass, the way this brief says,
  don't change its expected values: stop, keep the commits you have, and say so in the report.
- The line numbers below are hints against the base. Find each site by its text.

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

Measured at the base on 2026-10-05T05:31:59Z: the first prints `23 passed`, the second
`All checks passed!`.

## Commit 1, red for E

Subject: `test(vp): pin what stands at each wait`. The script gets one stub and the test file three
tests.

### 1.1 The stub, in the script

Add this function directly above `async def _phase_r8` (line 1301). Leave `_standing` as it is.

```python
def _wait_rows(
    waits: Sequence[tuple[datetime, str]], sessions: Sequence[Session], judged: dict
) -> tuple[list[tuple[str, ...]], list[tuple[str, ...]]]:
    """One summary row per WAIT, and one detail row per acceptance standing at it."""
    raise NotImplementedError
```

### 1.2 Two helpers, in the test file

Add both below `_pooling_result`.

```python
def _wait(offset: int) -> datetime:
    """Half a second into a minute, which is where a directive cycle stamps a WAIT."""
    return _minute_at(offset) + timedelta(seconds=0.5)
```

```python
def _two_day_result() -> ReplayResult:
    """A first session that never closes back inside its value area, then a quiet one."""
    first = [
        Judged(_minute_at(offset), 112.0, 95.0, 105.0, (Print(112.0, 100),))
        for offset in range(4)
    ]
    second = [
        Judged(_NEXT_MINUTE + timedelta(minutes=offset), 100.0, 95.0, 105.0, (Print(100.0, 100),))
        for offset in range(4)
    ]
    judged = {kind: [first, second] for kind in acceptance.KINDS}
    return ReplayResult(judged=judged, events={}, episodes=[], levels=[], profile_only=0)
```

### 1.3 Three tests, at the end of the test file

A summary row is `(wait, contract, replayed, session/minute, session/beyond, prior_va/minute,
prior_va/beyond, prior_extremes/minute, prior_extremes/beyond)`. A detail row is
`(wait, arm, side, edge, accepted at)`.

```python
def test_an_acceptance_stands_from_its_accepting_close_to_the_close_that_ends_it():
    sessions = [Session("GCZ6", _DAY, ())]
    waits = [(_wait(2), "GCZ6"), (_wait(3), "GCZ6"), (_wait(4), "GCZ6")]

    summary, detail = acceptance._wait_rows(waits, sessions, _pooling_result().judged)

    assert [row[3] for row in summary] == ["0", "1", "0"], (
        "the session run is accepted on the close of minute 2, known when minute 3 opens, and "
        "ended by the close of minute 3, known when minute 4 opens, so it stands only at the "
        "WAIT inside minute 3"
    )
    assert [row[1:4] for row in detail if row[1] == "session/minute"] == [
        ("session/minute", "above", "105.00")
    ], "the standing run is the one above the session value area high"
```

```python
def test_a_run_left_open_at_its_session_end_stands_only_inside_that_session():
    sessions = [Session("GCZ6", _DAY, ()), Session("GCZ6", _NEXT_DAY, ())]
    next_day_wait = _NEXT_MINUTE + timedelta(minutes=1, seconds=0.5)
    waits = [(_wait(3), "GCZ6"), (next_day_wait, "GCZ6")]

    summary, _ = acceptance._wait_rows(waits, sessions, _two_day_result().judged)

    assert [row[2:4] for row in summary] == [("yes", "1"), ("yes", "0")], (
        "the first session's run has no end stamp, so it stands to the end of that session; "
        "a 1 on the second row is that run counted at a WAIT of the next session"
    )
```

```python
def test_a_wait_whose_contract_day_was_not_replayed_counts_nothing():
    sessions = [Session("GCZ6", _DAY, ())]
    waits = [(_wait(3), "GCV6:COMEX"), (_NEXT_MINUTE, "GCZ6:COMEX"), (_wait(3), "GCZ6:COMEX")]

    summary, detail = acceptance._wait_rows(waits, sessions, _pooling_result().judged)

    assert [row[1:4] for row in summary] == [
        ("GCV6", "no", "n/a"),
        ("GCZ6", "no", "n/a"),
        ("GCZ6", "yes", "1"),
    ], "a WAIT on another contract, or on a day with no session, is not replayed"
    assert len(detail) == 4, (
        "only the replayed WAIT lists acceptances: one for the session and one for the prior "
        "value area, each under both count rules"
    )
```

Verify: `3 failed, 23 passed`, each failure on `NotImplementedError`. Ruff clean.

## Commit 2, green for E

Subject: `fix(vp): bound a standing acceptance to its session`. Script only.

### 2.1 One constant

Add below `SIGNAL_WINDOW = timedelta(minutes=30)` (line 104):

```python
MINUTE = timedelta(minutes=1)
```

### 2.2 Replace `_standing` (line 1274) with these three functions

Delete the old `_standing` whole, docstring included. Put these in its place, in this order.

```python
def _bare(instrument: str) -> str:
    """A contract without its exchange, which the directives carry and the tape doesn't."""
    return instrument.partition(":")[0]
```

```python
def _wait_session(wait: datetime, contract: str, sessions: Sequence[Session]) -> int | None:
    """The replayed session a WAIT fell in, or None when its contract's day wasn't replayed."""
    day = cme_day(wait)
    for index, session in enumerate(sessions):
        if session.day == day and _bare(session.instrument) == _bare(contract):
            return index
    return None
```

```python
def _standing(session: int, wait: datetime, runs: Sequence[Run]) -> list[tuple[Run, datetime]]:
    """The acceptances of one session still open at a WAIT, on the arm gates.

    A close is known when its minute ends, so both stamps are read one minute
    on. A run that reset at its session end carries no end stamp, and it
    stands to the end of that session and never into a later one (I20).
    """
    standing = []
    for run in runs:
        if run.session != session:
            continue
        hit = accepted_at(run, ARM_CLOSES, lambda close: float(ARM_FLOOR))
        if hit is None or hit.at + MINUTE > wait:
            continue
        if run.ended_at is None or run.ended_at + MINUTE > wait:
            standing.append((run, hit.at))
    return standing
```

### 2.3 The body of `_wait_rows`

Keep the signature and the docstring from commit 1. The body becomes:

```python
    arms = [(kind, rule) for kind in VERDICT_KINDS for rule in COUNT_RULES]
    runs = {arm: _kind_runs(judged, *arm) for arm in arms}
    summary, detail = [], []
    for wait, contract in waits:
        session = _wait_session(wait, contract, sessions)
        if session is None:
            summary.append((wait.isoformat(), _bare(contract), "no", *("n/a" for _ in arms)))
            continue
        counts = []
        for kind, rule in arms:
            standing = _standing(session, wait, runs[kind, rule])
            counts.append(str(len(standing)))
            detail += [
                (wait.isoformat(), f"{kind}/{rule}", run.side, f"{run.edge:.2f}", at.isoformat())
                for run, at in standing
            ]
        summary.append((wait.isoformat(), _bare(contract), "yes", *counts))
    return summary, detail
```

### 2.4 `_phase_r8`, the part that reads the WAITs

Find:

```python
    waits: dict[str, list[datetime]] = defaultdict(list)
    for row in query(WAITS_SQL):
        waits[product_of(row["instrument"])].append(parse_stamp(row["generated_at"]))
```

Replace with:

```python
    waits: dict[str, list[tuple[datetime, str]]] = defaultdict(list)
    for row in query(WAITS_SQL):
        waits[product_of(row["instrument"])].append(
            (parse_stamp(row["generated_at"]), row["instrument"])
        )
```

### 2.5 `_phase_r8`, the paragraph under the header

The list added to `_header("R8 overlap", products, window)` holds one string and an empty string.
Replace that one string (it starts `"Report-only. An acceptance stands at a WAIT when it was`) with:

```python
        "Report-only. An acceptance stands at a WAIT when its accepting minute "
        "had closed by the WAIT and the minute that ended its run had not. A "
        "run left open at its session end stands to the end of that session. "
        "The accepted-at column is the start of the accepting minute. A WAIT "
        "reads `no` under replayed when no session was replayed for its "
        "contract on its CME day, and then nothing is counted for it. WAITs "
        "and signals are grouped by product root, since both tables may name "
        "a contract with or without its exchange.",
```

### 2.6 `_phase_r8`, the loop over products

Add this line directly above `for product in products:`:

```python
    arms = [f"{kind}/{rule}" for kind in VERDICT_KINDS for rule in COUNT_RULES]
```

Inside the loop, find everything from `roots = [product_of(session.instrument) ...` down to the end
of the `for kind in VERDICT_KINDS:` block (the block that ends with the `lines += [...]` holding
`standing[:20]`). Replace all of it with:

```python
        summary, detail = _wait_rows(mine, sessions, result.judged)
        lines += [
            f"## {product}",
            "",
            f"{len(mine)} WAITs",
            "",
            *_table(("wait", "contract", "replayed", *arms), summary),
            "",
            "### acceptances standing at a WAIT",
            "",
            *_table(("wait", "arm", "side", "edge", "accepted at"), detail),
            "",
        ]
```

The two lines above it stay: `sessions, result = await _replay(product, window, None)` and
`_guard_cross_check(product, result)`.

### 2.7 `_phase_r8`, the signals rows

`mine` now holds pairs, so in the `rows = [...]` comprehension `for wait in mine` becomes
`for wait, _contract in mine`. Nothing else in that comprehension changes.

Verify: `26 passed`, ruff clean, `--help` exits 0. Then check that nothing still calls the old
shape: `_standing(` must appear in the script exactly twice, once at its `def` and once inside
`_wait_rows`.

## Commit 3, red for F

Subject: `test(vp): pin signals with no outcome row`. Test file only. Add both tests at the end.

```python
def test_the_signals_query_keeps_a_signal_that_has_no_outcome_row():
    assert "LEFT JOIN booksmart_data.signal_events" in acceptance.SIGNALS_SQL, (
        "an inner join drops every signal with no outcome row before the report can list it "
        "beside a WAIT"
    )
```

```python
def test_a_signal_with_no_outcome_row_is_read_with_no_first_target_verdict():
    row = {
        "id": "7",
        "signal_code": "GC-0007",
        "instrument": "GCZ6:COMEX",
        "signal_type": "LONG",
        "generated_at": _STAMP,
        "entry": "3400.0",
        "stop": "3395.0",
        "target1": "3410.0",
        "ts": "",
        "update_type": "",
        "target_index": "",
    }

    expected = acceptance._Signal("GC-0007", _MINUTE, None)

    signals = acceptance._signals_by_product([row])

    assert signals == {"GC": [expected]}, (
        "a left join hands back one row with empty outcome columns, and that signal is kept "
        "with no verdict"
    )
```

Verify: `1 failed, 27 passed`. The failure is the first test's own assertion. The second test
passes already: it pins the row shape the left join will produce.

## Commit 4, green for F

Subject: `fix(vp): keep signals that have no outcome row`. Script only.

In `SIGNALS_SQL` (line 156), `JOIN booksmart_data.signal_events e` becomes
`LEFT JOIN booksmart_data.signal_events e`. Nothing else in the query changes.

In `_phase_r8`, the signals heading must say how many signals it compared. Add this line directly
above the `rows = [` comprehension:

```python
        read = signals.get(product, ())
```

In the comprehension, `for signal in signals.get(product, ())` becomes `for signal in read`. The
heading line becomes:

```python
            f"### signals within {int(SIGNAL_WINDOW.total_seconds() // 60)} minutes either side, "
            f"of {len(read)} read",
```

Verify: `28 passed`, ruff clean, `--help` exits 0.

## Commit 5, the count against the premise

Subject: `fix(vp): reconcile the wait count with the plan`. Script only. This is defect G. It has
no test: it is two constants and one printed sentence, and the phase's next run is its check.

Add below `MINUTE = timedelta(minutes=1)`:

```python
# The plan's premise 12: the WAIT count, and when it was measured.
R8_PREMISE_AT = datetime(2026, 9, 22, 22, 8, tzinfo=timezone.utc)
R8_PREMISE_WAITS = 15
```

In `_phase_r8`, directly above the `arms = [...]` line that commit 2 added, add:

```python
    stamps = [wait for found in waits.values() for wait, _contract in found]
    early = sum(1 for wait in stamps if wait <= R8_PREMISE_AT)
    lines += [
        f"{len(stamps)} WAITs since 2026-09-01 on all products. The plan's premise 12 counted "
        f"{R8_PREMISE_WAITS} at {_stamp(R8_PREMISE_AT)}: {early} of these had fired by then "
        f"and {len(stamps) - early} fired after it.",
        "",
    ]
```

Verify: `28 passed`, ruff clean, `--help` exits 0.

## Commit 6, the report

Subject: `tasks(vp): report leg L2i`.

`tasks/vp-upgrade-legs/l2i-report.md`, created before you write any code and updated at each
commit, with a `STATUS` block at its top (`STATUS`, `LAST UPDATED`, `DONE` with each sha, `NEXT`,
`OPEN`). It carries the two red runs' output, the final green run's output, the ruff output, and
anything you had to decide that this brief didn't. Take `LAST UPDATED` from
`(Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")`; never type a time.

## What you return

The six commits (sha and subject), the test counts at each commit (3 failed and 23 passed, 26,
1 failed and 27 passed, 28, 28), and every `OPEN` item.

# Brief, leg L2h: fix the scoring wiring of the fit, holdout, r8, and bar phases

Plan: `tasks/vp-upgrade-implementation-2026-09-22.md` (decisions I13, I14, and I21). You don't need
to read the plan to do this brief; everything you need is below.

## Where you work

| | |
| --- | --- |
| Worktree | `C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade` |
| Branch | `vp-upgrade` |
| Base, which your first command must print | `4fbc3627c3d072160b9cc6979958925a0d1785d1` |
| Files you edit | `scripts/replay_value_area_acceptance.py` and `tests/scripts/test_replay_value_area_acceptance.py` |
| File you create | the report, `tasks/vp-upgrade-legs/l2h-report.md` |
| Commit message files | `l2h-msg-1.txt` to `l2h-msg-9.txt` at the worktree root, untracked, never committed |

This brief lives in the main tree. Don't copy it into the worktree, and write nothing in the main
tree.

## Why

The script's `fit`, `holdout`, `r8`, and `bar` phases had never run. The first fit run stopped with
`KeyError: 'prior_va'` in `_score_grid`. Reading the four phases found four defects:

- **A.** The replay judges five kinds (`KINDS`: `session`, `pvah`, `pval`, `pdh`, `pdl`), and
  `ReplayResult.judged` is keyed by those five. The verdicts are over three kinds (`VERDICT_KINDS`:
  `session`, `prior_va` = `pvah` and `pval`, `prior_extremes` = `pdh` and `pdl`). The script indexes
  `judged` with a verdict kind and hands a verdict kind to `scored_runs` and `reclaims`, which know
  only the five. A verdict kind must pool its member levels, each scored on its own away side.
- **D.** A share cell's floor is `q` times the fit window's median volume for that New York minute
  (I14). The holdout and the bar re-score recompute the medians from their own window, and nothing
  reads the medians `fit.json` stores.
- **C.** The bar tier's re-score replays the trades table, not the bars, so before September it
  scores synthetic backfill prints or nothing. It also scores every cell on the runs of both count
  rules, so half its rows carry the wrong rule's label.
- **B.** The holdout report prints each kind's heading twice.

## Rules for this leg

- No database query, no `docker` command, and no run of any phase of the script. `--help` is the
  only way you run the script.
- Don't edit, create, or delete anything under `tasks/vp-acceptance-replay/` or under `src/`.
- Nine commits, in the order below. Each is path-scoped:
  `git commit --only -F <message file> -- <paths>`. Never `git stash`, never `--no-verify`.
- Use the subjects given. Add a short body that says why. Body lines at most 72 columns. No em
  dash, no double hyphen in prose, no attribution line, no emoji.
- A docstring is at most 15 lines and a comment block at most 3.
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

Measured at the base on 2026-10-05T01:08:43Z: the first prints `17 passed`, the second
`All checks passed!`.

## Commit 1, red for A

Subject: `test(vp): pin verdict kinds pooling their levels`. Test file only.

Change the imports at the top of the test file to these three lines (the first replaces the
existing `acceptance_replay` import; the other two are new and go directly below it):

```python
from booksmart.research.acceptance_replay import (
    EpisodeKey,
    Judged,
    Print,
    ReplayResult,
    Session,
    TapeMinute,
)
from booksmart.research.acceptance_scoring import Cell, Tally
from booksmart.research.episode_outcomes import RaceVerdict
```

Add these two helpers below `_drop_row`:

```python
def _minute_at(offset: int) -> datetime:
    return _MINUTE + timedelta(minutes=offset)
```

```python
def _pooling_result() -> ReplayResult:
    """One session of nine closes against a session value area and four fixed levels.

    The prior value area high, 110, is closed above twice from minute 1 and once
    at minute 6. The prior value area low, 90, is closed below twice from minute
    4. Every other run sits on a level's inward side, which no fixed kind scores.
    """
    closes = (100.0, 112.0, 113.0, 100.0, 88.0, 87.0, 111.0, 100.0, 100.0)
    areas = {
        "session": (95.0, 105.0),
        "pvah": (110.0, 110.0),
        "pval": (90.0, 90.0),
        "pdh": (120.0, 120.0),
        "pdl": (80.0, 80.0),
    }
    judged = {
        kind: [
            [
                Judged(_minute_at(offset), close, val, vah, (Print(close, 100),))
                for offset, close in enumerate(closes)
            ]
        ]
        for kind, (val, vah) in areas.items()
    }
    return ReplayResult(judged=judged, events={}, episodes=[], levels=[], profile_only=0)
```

Add these two tests at the end of the file:

```python
def test_a_verdict_kind_pools_its_member_levels_each_on_its_away_side():
    races = {
        _minute_at(1): RaceVerdict.UP,
        _minute_at(2): RaceVerdict.UP,
        _minute_at(4): RaceVerdict.DOWN,
        _minute_at(5): RaceVerdict.UP,
        _minute_at(7): RaceVerdict.DOWN,
    }
    arm = Cell("minute", "absolute", 2, 0.0, 150)

    scored = acceptance._score_grid(_pooling_result(), races, 100.0, {})

    pooled = scored[("prior_va", "minute", "absolute")][arm]
    assert pooled == (Tally(2, 1), Tally(1, 0)), (
        "prior_va accepts the high's run at minute 2 and the low's at minute 5, and rejects "
        "the high's one-close run at minute 7; an inward-side run would add minutes 1 and 4"
    )
    assert scored[("prior_extremes", "minute", "absolute")][arm] == (Tally(0, 0), Tally(0, 0))
```

```python
def test_a_verdict_kind_keys_only_the_runs_it_scores():
    keys = acceptance._run_keys(_pooling_result())

    assert {key for key in keys if key[:2] == ("prior_va", "minute")} == {
        ("prior_va", "minute", "above", _minute_at(1)),
        ("prior_va", "minute", "above", _minute_at(6)),
        ("prior_va", "minute", "below", _minute_at(4)),
    }, "a fixed level keys its away-side runs only"
```

Verify: `2 failed, 17 passed`, and both failures are `KeyError: 'prior_va'`. Paste that output into
the report. Ruff clean.

## Commit 2, green for A

Subject: `fix(vp): pool member levels into each verdict kind`. Script only.

### 2.1 Imports

In the `from booksmart.research.acceptance_replay import (` block, add `AWAY`, `KINDS`, and `Run`.
The block's names, in order, become: `AWAY`, `KINDS`, `NEW_YORK`, `VERDICT_KINDS`, `EpisodeKey`,
`Print`, `ReplayMismatch`, `ReplayResult`, `Run`, `Session`, `TapeMinute`, `accepted_at`, `cme_day`,
`cross_check`, `match_parity`, `near_matches`, `prints_from_bar`, `replay`, `segment_runs`.

### 2.2 `_scored` (line 652)

Replace the whole of `_scored` with these four functions:

```python
def _member_runs(judged: dict, kind: str, rule: str) -> list[tuple[str, list[Run]]]:
    """A verdict kind's runs, each list under the level it was judged against.

    A verdict kind pools its member levels (I13), and each member is scored on
    its own away side, so the member's name travels with its runs.
    """
    return [(member, segment_runs(judged[member], rule)) for member in VERDICT_KINDS[kind]]
```

```python
def _kind_runs(judged: dict, kind: str, rule: str) -> list[Run]:
    """The runs a verdict kind scores: a fixed level's away side, both sides of the session."""
    return [
        run
        for member, runs in _member_runs(judged, kind, rule)
        for run in runs
        if AWAY.get(member, run.side) == run.side
    ]
```

```python
def _scored(members, cell: Cell, races, by_slot, overall):
    """A cell's accepted and rejected events over a kind's members, and their tallies."""
    floor_at = _floor_at(cell, by_slot, overall)
    accepted, rejected = [], []
    for member, runs in members:
        hits, misses = scored_runs(runs, member, cell.min_closes, floor_at)
        accepted += hits
        rejected += misses
    return accepted, rejected, tally(accepted, races), tally(rejected, races)
```

```python
def _reclaimed(members) -> list:
    """Every member's reclaims, pooled the way its acceptances are."""
    return [event for member, runs in members for event in reclaims(runs, member)]
```

### 2.3 `_score_grid` (line 658)

- `runs = segment_runs(result.judged[kind], rule)` becomes
  `members = _member_runs(result.judged, kind, rule)`.
- `_scored(runs, kind, cell, races, by_slot, overall)` becomes
  `_scored(members, cell, races, by_slot, overall)`.

### 2.4 `_replacement_rows` (line 962)

- The parameter `runs_by_rule: dict` becomes `members_by_rule: dict`.
- `runs = runs_by_rule[rule]` becomes `members = members_by_rule[rule]`.
- `minute = runs_by_rule["minute"]` and `beyond = runs_by_rule["beyond"]` read `members_by_rule`.
- Each of the six `_scored(...)` calls loses its `kind` argument, and the three that pass `runs`
  pass `members`. For example
  `_scored(runs, kind, _arm_cell(rule), races, by_slot, overall)` becomes
  `_scored(members, _arm_cell(rule), races, by_slot, overall)`, and
  `_scored(minute, kind, minute_fit, races, by_slot, overall)` becomes
  `_scored(minute, minute_fit, races, by_slot, overall)`.
- The function keeps its own `kind` parameter; `_fitted_cell` still reads it.

### 2.5 `_holdout_kind` (line 1040)

- The parameter `runs_by_rule: dict` becomes `members_by_rule: dict`.
- Both `runs = runs_by_rule[...]` lines become `members = members_by_rule[...]`.
- Both `_scored(runs, kind, beyond, ...)` calls become `_scored(members, beyond, ...)`. The second
  one passes `sensitive` where the first passes `races`; keep that.
- `_tally_text(tally(reclaims(runs, kind), races)) if kind != "session" else "n/a"` becomes
  `_tally_text(tally(_reclaimed(members), races)) if kind != "session" else "n/a"`.
- The call `_replacement_rows(kind, product, runs_by_rule, ...)` passes `members_by_rule`.

### 2.6 `_holdout_product` (line 1112)

- In the `windowed = {...}` comprehension, `for kind in VERDICT_KINDS` becomes `for kind in KINDS`.
- `runs_by_rule = {rule: segment_runs(windowed[kind], rule) for rule in COUNT_RULES}` becomes
  `members_by_rule = {rule: _member_runs(windowed, kind, rule) for rule in COUNT_RULES}`, and the
  `_holdout_kind(...)` call below it passes `members_by_rule`.
- The outer `for kind in VERDICT_KINDS:` loop stays.

### 2.7 `_phase_r8` (line 1275), `_run_keys` (line 1309), `_rescore` (line 1331)

- In `_phase_r8`: `_standing(roots, mine, segment_runs(result.judged[kind], rule))` becomes
  `_standing(roots, mine, _kind_runs(result.judged, kind, rule))`.
- In `_run_keys`: `for run in segment_runs(result.judged[kind], rule):` becomes
  `for run in _kind_runs(result.judged, kind, rule):`.
- In `_rescore`: `runs = segment_runs(result.judged[kind], rule)` becomes
  `members = _member_runs(result.judged, kind, rule)`, and
  `_scored(runs, kind, cell, races, by_slot, overall)` becomes
  `_scored(members, cell, races, by_slot, overall)`.

After this commit, `grep -n "judged\[kind\]" scripts/replay_value_area_acceptance.py` finds only
the line inside the `windowed` comprehension, and no `_scored(` call passes `kind`.

Verify: `19 passed`, ruff clean, `--help` exits 0.

## Commit 3, red for D

Subject: `test(vp): pin the fit medians read back from json`. Both files.

In the script, add this stub directly below `_held_cell`:

```python
def _fit_medians(fitted: dict, product: str) -> tuple[float, dict[int, float]]:
    """The fit window's median minute volume and its per-slot medians (I14)."""
    raise NotImplementedError
```

In the test file, add at the end:

```python
def test_fit_medians_read_the_slots_back_as_new_york_minutes():
    fitted = {
        "GC": {"median_minute_volume": 212.5, "by_new_york_minute": {"570": 340.0, "0": 12.0}}
    }

    medians = acceptance._fit_medians(fitted, "GC")

    assert medians == (212.5, {570: 340.0, 0: 12.0})
```

```python
def test_fit_medians_refuse_a_product_the_fit_does_not_carry():
    with pytest.raises(KeyError):
        acceptance._fit_medians({}, "GC")
```

Verify: `2 failed, 19 passed`, both on `NotImplementedError`. Paste the output into the report.

## Commit 4, green for D

Subject: `fix(vp): score held-out share floors on fit medians`. Script only.

### 4.1 The function

```python
def _fit_medians(fitted: dict, product: str) -> tuple[float, dict[int, float]]:
    """The fit window's median minute volume and its per-slot medians (I14).

    JSON wrote the slot keys as strings, and a share floor looks a slot up by
    its integer minute, so an unconverted key would send every slot to the
    overall median without a sound.
    """
    entry = fitted[product]
    slots = {int(slot): value for slot, value in entry["by_new_york_minute"].items()}
    return entry["median_minute_volume"], slots
```

### 4.2 `_holdout_product`

`overall, by_slot = minute_volume_medians(minutes)` becomes
`overall, by_slot = _fit_medians(fitted, product)`. The `minutes` list stays; `starts` reads it.

### 4.3 `_rescore` and its caller

- The signature becomes

  ```python
  async def _rescore(
      product: str,
      window: tuple[datetime, datetime],
      cells: Sequence[Cell],
      overall: float,
      by_slot: dict[int, float],
  ) -> list[str]:
  ```

- Delete its line `overall, by_slot = minute_volume_medians(minutes)`. Its `minutes` list stays;
  `_races` reads it.
- In `_phase_bar`, these two lines

  ```python
          lines += [f"Re-score from {BAR_FIRST_DAY.isoformat()}, report-only", ""]
          lines += await _rescore(product, wide_window, cells) + [""]
  ```

  become

  ```python
          # Without a fit there is no share cell, and an absolute cell reads no median.
          overall, by_slot = _fit_medians(fitted, product) if product in fitted else (0.0, {})
          lines += [f"Re-score from {BAR_FIRST_DAY.isoformat()}, report-only", ""]
          lines += await _rescore(product, wide_window, cells, overall, by_slot) + [""]
  ```

`minute_volume_medians` stays imported: `_fit_product` still calls it.

Verify: `21 passed`, ruff clean, `--help` exits 0.

## Commit 5, the prefactor for C. No test file changes

Subject: `refactor(vp): name the replay the bar tier runs`. Script only.

Add this directly below `_replay`:

```python
async def _bar_replay(product: str, window: tuple[datetime, datetime]) -> ReplayResult:
    """One product's window replayed from its bars alone, which is the bar tier."""
    sessions = assemble_bar_sessions(_bar_rows(product, window), get_product(product).tick_size)
    return await replay(sessions, live_profile_factory(product))
```

In `_phase_bar`, the statement that starts `from_bars = await replay(` and runs for six lines
becomes one line: `from_bars = await _bar_replay(product, exact_window)`.

Verify: `21 passed`, ruff clean, and `@(git diff --name-only HEAD -- tests).Count` prints 0 before
you commit.

## Commit 6, red for C

Subject: `test(vp): pin the bar re-score to the bar table`. Test file only.

Add this helper below `_pooling_result`:

```python
def _rescored(monkeypatch, cells) -> tuple[list[str], list[str]]:
    """The bar re-score over two stored minutes, and every query it sent."""
    stamps = (_STAMP, _SECOND_STAMP)
    tapes = {
        "sum(volume)": [_print_row("GCZ6", stamp, 3400.0, 5) for stamp in stamps],
        "array_agg": [_close_row("GCZ6", stamp, 3400.0) for stamp in stamps],
        "minute_bars": [_bar_row("GCZ6", stamp, 3400.2, 3400.0, 3400.1, 6) for stamp in stamps],
    }
    sent: list[str] = []

    def fake_query(sql: str) -> list[dict[str, str]]:
        sent.append(sql)
        return next(rows for marker, rows in tapes.items() if marker in sql)

    monkeypatch.setattr(acceptance, "query", fake_query)
    monkeypatch.setattr(acceptance, "load_bars", lambda since=None: {})
    window = (
        datetime(2026, 9, 9, 21, 0, tzinfo=timezone.utc),
        datetime(2026, 9, 10, 21, 0, tzinfo=timezone.utc),
    )
    lines = asyncio.run(acceptance._rescore("GC", window, cells, 0.0, {}))
    return lines, sent
```

Add these two tests at the end of the file:

```python
def test_the_bar_rescore_never_reads_the_trades_table(monkeypatch):
    _, sent = _rescored(monkeypatch, [Cell("minute", "absolute", 2, 0.0, 150)])

    assert [sql for sql in sent if "public.trades" in sql] == [], (
        "the bar tier's re-score read public.trades; before September that table holds "
        "synthetic backfill prints or nothing"
    )
```

```python
def test_the_bar_rescore_scores_a_cell_only_on_its_own_count_rule(monkeypatch):
    lines, _ = _rescored(monkeypatch, [Cell("minute", "absolute", 2, 0.0, 150)])

    kinds = [line.split("|")[1].strip() for line in lines[2:]]
    assert kinds == ["session", "prior_va", "prior_extremes"], (
        "one minute cell gives one row per verdict kind; a second row per kind is that "
        "cell scored on the runs the beyond rule counted"
    )
```

Verify: `2 failed, 21 passed`. The first fails on its own assertion, with two `public.trades`
queries listed. The second fails with six kinds where it expects three. Paste the output into the
report. If either fails any other way (an exception inside `_rescore`, for example), stop. Report
it and don't work around it.

## Commit 7, green for C

Subject: `fix(vp): re-score the bar tier from its bars`. Script only.

In `_rescore`:

- `_unused, result = await _replay(product, window, None)` becomes
  `result = await _bar_replay(product, window)`.
- Add a one-line docstring as the first line of the body:
  `"""The bar tier's score of each cell, on the runs counted under that cell's own rule."""`
- Directly inside `for cell in cells:`, before the `_scored` call, add:

  ```python
                  if cell.rule != rule:
                      continue
  ```

Verify: `23 passed`, ruff clean, `--help` exits 0.

## Commit 8, one heading per kind

Subject: `fix(vp): print one heading per kind in the holdout`. Script only. This is defect B.

In `_holdout_product`, `lines += [f"### {kind}", ""] + rows` becomes `lines += rows`.
`_holdout_kind` already opens its lines with `### {kind}: beyond verdict ...`.

Verify: `23 passed`, ruff clean.

## Commit 9, the report

Subject: `tasks(vp): report leg L2h`.

`tasks/vp-upgrade-legs/l2h-report.md`, created before you write any code and updated at each
commit, with a `STATUS` block at its top (`STATUS`, `LAST UPDATED`, `DONE` with each sha, `NEXT`,
`OPEN`). It carries the three red runs' output, the final green run's output, the ruff output, and
anything you had to decide that this brief didn't. Take `LAST UPDATED` from
`(Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")`; never type a time.

## What you return

The nine commits (sha and subject), the test counts at each commit (2 failed and 17 passed, 19,
2 failed and 19 passed, 21, 21, 2 failed and 21 passed, 23, 23), and every `OPEN` item.

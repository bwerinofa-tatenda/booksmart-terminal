# Brief, legs L2j to L2l: the fixes from the layer 2 review and trace

Plan: `tasks/vp-upgrade-implementation-2026-09-22.md`. The two reports this brief answers are
`docs/vp-upgrade-l2-review.md` and `docs/vp-upgrade-l2-trace-review.md`, both round one on the range
`102db4a3..3b514c8d`. You don't need to read the plan or the reports; everything you need is below.

This file has three parts, and each part is one leg. **Your dispatch line names your part and your
base. Do that part only.**

| Part | Leg | What it changes | Commits |
| --- | --- | --- | --- |
| A | L2j | The holdout's labels, three report lines the plan asked for, and where `--out` is read | 5 |
| B | L2k | The bar tier's agreement, coverage, and re-score, and a cut in the R8 signals table | 9 |
| C | L2l | Tests only: nine mutants the review found alive | 4 |

## Where you work

| | |
| --- | --- |
| Worktree | `C:\Users\Tatenda Bwerinofa\Projects\bs-vp-upgrade` |
| Branch | `vp-upgrade` |
| Base, which your first command must print | Part A: `3b514c8d9cc6f6c4f5b6fcc43af611aa3762e580`. Parts B and C: the sha in your dispatch line |
| Files you edit | `scripts/replay_value_area_acceptance.py` and `tests/scripts/test_replay_value_area_acceptance.py`. Part C also edits `tests/test_value_area_acceptance.py` |
| File you create | Your report: `tasks/vp-upgrade-legs/l2j-report.md`, `l2k-report.md`, or `l2l-report.md` |
| Commit message files | `l2j-msg-N.txt`, `l2k-msg-N.txt`, or `l2l-msg-N.txt` at the worktree root, untracked, never committed |

This brief lives in the main tree. Don't copy it into the worktree, and write nothing in the main
tree. The worktree root holds untracked `BRIEF-*.md` and `*-msg-*.txt` files from earlier legs; leave
them alone and never commit one.

## Rules for every part

- No database query, no `docker` command, and no run of any phase of the script. `--help` is the
  only way you run the script. The dispatching session runs every phase, and it runs them from
  another worktree while you work, so expect nothing under `tasks/vp-acceptance-replay/` to change.
- Don't edit, create, or delete anything under `tasks/vp-acceptance-replay/`. Don't edit anything
  under `src/`. Part C applies mutants under `src/` and reverts each one; it commits none.
- Commits in the order given. Each is path-scoped:
  `git commit --only -F <message file> -- <paths>`. Never `git stash`, never `--no-verify`. Don't
  push.
- Use the subjects given. Add a short body that says why. Body lines at most 72 columns. No em
  dash, no double hyphen in prose, no attribution line, no emoji.
- A docstring is at most 15 lines and a comment block at most 3. Code lines at most 100 columns. A
  comment says why. It doesn't say what changed or when.
- **Type the test code as written.** If a test doesn't fail, or doesn't pass, the way this brief
  says, don't change its expected values: stop, keep the commits you have, and say so in the
  report.
- **You write the implementation.** For a green commit this brief names the symbol, its signature,
  and the behaviour it must have. It doesn't give the code.
- Nothing in this brief changes a verdict, a fitted cell, a window, a distance, a floor, or the
  grid. Stop and say so if a change you are about to make would move a number in `fit.json`, in a
  tally, or in a product verdict.
- Line numbers are hints against `3b514c8d`. Find each site by its text.
- Read a file with `Read` and search with `Grep`. Don't `cat`, `head`, `tail`, or `sed` a file into
  view.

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

Measured at `3b514c8d`: the first prints `28 passed`, the second `All checks passed!`. Part C adds
`tests/test_value_area_acceptance.py` to the first two commands.

## Your report

`tasks/vp-upgrade-legs/<leg>-report.md`, created before you write any code and updated at each
commit, with a `STATUS` block at its top (`STATUS`, `LAST UPDATED`, `DONE` with each sha, `NEXT`,
`OPEN`). It carries each red run's output, the final green run's output, the ruff output, and
anything you had to decide that this brief didn't. Take `LAST UPDATED` from
`(Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")`; never type a time. It is the last
commit of your part, subject `tasks(vp): report leg L2j` (or `L2k`, `L2l`).

Return the commits (sha and subject), the test counts at each commit, and every `OPEN` item.

---

# Part A, leg L2j: the holdout's labels and the lines each report lacks

## Why

The holdout ran and every verdict is read. Nothing here changes one. Four things are wrong with
what the reports say:

- **The holdout prints a fallback as a fitted cell.** Where the fit chose no cell for a key,
  `_held_cell` reads the row at the live gates (2 closes and 150 contracts). The table's column is
  headed "fitted beyond cell" all the same, and the kind table gives no sign. Decision I15 names no
  verdict for a product with no fitted cell, so the kind table has to show both readings: the
  verdict as read, and the verdict with such a product counted as insufficient.
- **The replacement table doesn't compute what I15 says.** I15: "A fitted cell replaces 2 and 150
  for a product only when its holdout spread beats both arm 0's and the same kind's `beyond` spread
  at 2 and 150." Arm 0 is the `minute` rule at 2 and 150. The table compares a fitted cell with its
  own rule's spread only, and prints "replaces", which reads as a decision. A tie prints "beyond
  wins". There is no row for `minute` against `beyond` at their fitted cells.
- **A kind can pass on one product.** `--product GC` builds the kind table from the products that
  ran, so one passing product prints a kind verdict of pass.
- **Three lines the plan asked for aren't printed**: that the cross-check found no mismatch, the
  unmatched replayed episodes per CME day in the parity report, and each product's fit window and
  contract in the fit report. And `--out`, when relative, is read against the working directory by
  the code that writes a report and against the repository root by the code that asks git about
  `fit.json`.

## Commit A1, red for the labels

Subject: `test(vp): pin the holdout's labels and replacement test`. The script gets three stubs and
the test file its helpers and tests.

### A1.1 Three stubs, in the script

Add them directly above `def _replacement_rows` (line 1016). Each has its final signature and
docstring and a body of `raise NotImplementedError`.

| Stub | Signature | Docstring |
| --- | --- | --- |
| `_cell_source` | `(fitted: dict, product: str, kind: str, rule: str) -> str` | Whether the fit chose the absolute cell a holdout row is read at. |
| `_kind_rows` | `(verdicts: dict[str, dict[str, str]], fitted: dict) -> list[tuple[str, ...]]` | One row per verdict kind: each product's verdict, then the kind's two readings. |
| `_winner` | `(first: float \| None, second: float \| None, names: tuple[str, str]) -> str` | Which of two spreads is the larger, or that they tie, or that one isn't measured. |

### A1.2 Helpers, in the test file

Add these below `_two_day_result`.

```python
def _cell_entry(rule: str, form: str, min_closes: int, q: float, floor: int | None) -> dict:
    """One cell as ``fit.json`` holds it."""
    return {"cell": {"rule": rule, "form": form, "min_closes": min_closes, "q": q, "floor": floor}}


def _fit_without(*missing: tuple[str, str]) -> dict:
    """A fit that chose a beyond absolute cell for every product and kind but the named pairs."""
    chosen = _cell_entry("beyond", "absolute", 3, 0.5, 200)
    return {
        product: {
            "cells": {
                f"{kind}|beyond|absolute": None if (product, kind) in missing else chosen
                for kind in acceptance.VERDICT_KINDS
            }
        }
        for product in acceptance.PRODUCTS
    }
```

```python
_MINUTE_ARM = Cell("minute", "absolute", 2, 0.0, 150)
_BEYOND_ARM = Cell("beyond", "absolute", 2, 0.0, 150)
_MINUTE_FIT = Cell("minute", "absolute", 3, 0.5, 200)
_BEYOND_FIT = Cell("beyond", "absolute", 4, 1.0, 300)


def _replacement_outcomes(
    monkeypatch, cells: dict, spreads: dict[Cell, int], label: str
) -> list[str]:
    """The outcome of every replacement row whose label starts as given.

    ``cells`` is the fit's choice per key, as ``fit.json`` holds it, and
    ``spreads`` is each cell's holdout spread in hundredths.
    """

    def canned(members, cell, races, by_slot, overall):
        return [], [], Tally(100, 50 + spreads[cell]), Tally(100, 50)

    monkeypatch.setattr(acceptance, "_scored", canned)
    members = {rule: [] for rule in acceptance.COUNT_RULES}
    fitted = {"GC": {"cells": cells}}
    rows = acceptance._replacement_rows("session", "GC", members, {}, fitted, 0.0, {})
    return [row[3] for row in rows if row[0].startswith(label)]
```

### A1.3 Three tests on the kind table, at the end of the test file

```python
def test_a_holdout_cell_says_whether_the_fit_chose_it():
    fitted = _fit_without(("ES", "prior_va"))

    assert acceptance._cell_source(fitted, "ES", "session", "beyond") == "fitted"
    assert acceptance._cell_source(fitted, "ES", "prior_va", "beyond") == "2/150, no fitted cell", (
        "the fit wrote null for this key, so the holdout reads the row at 2 closes and 150 "
        "contracts, and the row has to say so"
    )
    assert acceptance._cell_source(fitted, "ES", "session", "minute") == "2/150, no fitted cell", (
        "a key the fit never wrote is read the same way as a null"
    )
```

```python
def test_the_kind_table_marks_a_verdict_read_without_a_fitted_cell():
    verdicts = {
        "GC": {"session": "fail", "prior_va": "fail", "prior_extremes": "fail"},
        "ES": {"session": "fail", "prior_va": "pass", "prior_extremes": "pass"},
        "NQ": {"session": "fail", "prior_va": "pass", "prior_extremes": "insufficient"},
    }
    fitted = _fit_without(
        ("ES", "prior_va"),
        ("GC", "prior_extremes"),
        ("ES", "prior_extremes"),
        ("NQ", "prior_extremes"),
    )

    rows = acceptance._kind_rows(verdicts, fitted)

    assert rows == [
        ("session", "fail", "fail", "fail", "fail", "fail"),
        ("prior_va", "fail", "pass (2/150)", "pass", "fail", "fail"),
        (
            "prior_extremes",
            "fail (2/150)",
            "pass (2/150)",
            "insufficient (2/150)",
            "fail",
            "insufficient",
        ),
    ], (
        "a row is the kind, the three products in the order GC, ES, NQ, the kind verdict as "
        "read, and the kind verdict with every unfitted product counted as insufficient"
    )
```

```python
def test_a_kind_cannot_pass_on_the_products_a_run_left_out():
    verdicts = {"GC": dict.fromkeys(acceptance.VERDICT_KINDS, "pass")}

    rows = acceptance._kind_rows(verdicts, _fit_without())

    assert [row[1:] for row in rows] == [
        ("pass", "not run", "not run", "insufficient", "insufficient")
    ] * 3, "a kind passes only when all three products pass, and two of them did not run"
```

### A1.4 Five tests on the replacement table, at the end of the test file

```python
@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        (0.2, 0.1, "minute wins"),
        (0.1, 0.2, "beyond wins"),
        (0.1, 0.1, "tie"),
        (None, 0.1, "not measured"),
        (0.1, None, "not measured"),
    ],
)
def test_a_comparison_of_two_spreads_names_a_tie_and_an_unmeasured_side(first, second, expected):
    assert acceptance._winner(first, second, ("minute", "beyond")) == expected
```

```python
@pytest.mark.parametrize(
    ("fitted_spread", "expected"), [(20, "does not beat both"), (40, "beats both")]
)
def test_a_fitted_cell_must_beat_both_spreads_at_the_live_gates(
    monkeypatch, fitted_spread, expected
):
    cells = {"session|minute|absolute": _cell_entry("minute", "absolute", 3, 0.5, 200)}
    spreads = {_MINUTE_ARM: 10, _BEYOND_ARM: 30, _MINUTE_FIT: fitted_spread}

    outcomes = _replacement_outcomes(monkeypatch, cells, spreads, "minute: fitted absolute")

    assert outcomes == [expected], (
        f"the fitted minute cell spreads 0.{fitted_spread}, against 0.10 for the minute rule and "
        "0.30 for the beyond rule at 2 closes and 150 contracts; I15 asks it to beat both"
    )
```

```python
def test_a_rule_with_nothing_fitted_says_so_in_its_replacement_rows(monkeypatch):
    spreads = {_MINUTE_ARM: 10, _BEYOND_ARM: 30}

    fitted_rows = _replacement_outcomes(monkeypatch, {}, spreads, "beyond: fitted absolute")
    share_rows = _replacement_outcomes(monkeypatch, {}, spreads, "beyond: share vs absolute")

    assert fitted_rows == ["no fitted cell"], (
        "with no fitted cell there is nothing to test against the live gates"
    )
    assert share_rows == ["no fitted share cell"]
```

```python
def test_minute_is_compared_with_beyond_at_their_fitted_cells(monkeypatch):
    cells = {
        "session|minute|absolute": _cell_entry("minute", "absolute", 3, 0.5, 200),
        "session|beyond|absolute": _cell_entry("beyond", "absolute", 4, 1.0, 300),
    }
    spreads = {_MINUTE_ARM: 10, _BEYOND_ARM: 30, _MINUTE_FIT: 20, _BEYOND_FIT: 15}

    outcomes = _replacement_outcomes(
        monkeypatch, cells, spreads, "minute: fitted vs beyond: fitted"
    )

    assert outcomes == ["minute wins"], (
        "at their fitted cells the minute rule spreads 0.20 and the beyond rule 0.15; against "
        "the beyond rule at 2 closes and 150 contracts, 0.30, the minute rule loses, so this "
        "row can't be read off the row beside it"
    )
```

```python
def test_two_equal_spreads_at_the_live_gates_read_as_a_tie(monkeypatch):
    spreads = {_MINUTE_ARM: 30, _BEYOND_ARM: 30}

    outcomes = _replacement_outcomes(
        monkeypatch, {}, spreads, "minute at 2/150 vs beyond at 2/150"
    )

    assert outcomes == ["tie"], "both rules spread 0.30, and the row read `beyond wins`"
```

### A1.5 The red you must see

`13 failed, 28 passed`. Six fail on the three stubs. The other seven are the replacement tests, and
each fails on an assertion against today's rows: `['replaces']` twice, `['keeps arm 0']`, `[]`, and
`['beyond wins']`. Ruff clean. Put the output in the report.

## Commit A2, green for the labels

Subject: `fix(vp): mark the holdout verdicts read without a fit`. Script only. Verify: `41 passed`,
ruff clean, `--help` exits 0.

### A2.1 `_cell_source`

Returns `"fitted"` when `_fitted_cell(fitted, product, kind, rule, "absolute")` is a cell, and
`"2/150, no fitted cell"` otherwise.

### A2.2 `_winner`

Returns `"not measured"` when either spread is `None`, `"tie"` when they are equal, and otherwise
the larger one's name followed by ` wins`.

### A2.3 `_kind_rows`

One row per kind, in the order of `VERDICT_KINDS`. A row is the kind, one cell per product in the
order of `PRODUCTS`, then two kind verdicts.

- A product cell is that product's verdict for the kind. A product missing from `verdicts` reads
  `not run`. A product that ran, and whose `_cell_source` for the kind under the `beyond` rule is
  not `"fitted"`, gets ` (2/150)` after its verdict.
- The first kind verdict is `kind_verdict` over the three plain verdicts, with `not run` passed in
  as the value it is.
- The second is `kind_verdict` over the same three, except that a product marked ` (2/150)` counts
  as `insufficient`.

### A2.4 `_replacement_rows`

It returns seven rows, each `(label, spread, against, outcome)`, in this order. "The fitted cell"
is the rule's fitted absolute cell. "At 2/150" is `_arm_cell(rule)`.

| Label | Spread | Against | Outcome |
| --- | --- | --- | --- |
| `minute: fitted absolute vs minute and beyond at 2/150` | the fitted cell's, or `n/a` with no fitted cell | the minute rule's spread at 2/150, the word `and`, the beyond rule's spread at 2/150 | `no fitted cell`; else `beats both` when `_beats` holds against both spreads; else `does not beat both` |
| `minute: share vs absolute` | the fitted share cell's, or `n/a` with none | the fitted cell's, or the 2/150 spread with no fitted cell | `no fitted share cell`; else `_winner` with the names `share` and `absolute` |
| `beyond: fitted absolute vs minute and beyond at 2/150` | as the first row, for the beyond rule | as the first row | as the first row |
| `beyond: share vs absolute` | as the second row, for the beyond rule | as the second row | as the second row |
| `minute: fitted vs beyond at 2/150` | the minute rule at its fitted cell, or at 2/150 with none | the beyond rule at 2/150 | `_winner` with the names `minute` and `beyond` |
| `minute: fitted vs beyond: fitted` | as the row above | the beyond rule at its fitted cell, or at 2/150 with none | `_winner`, the same names |
| `minute at 2/150 vs beyond at 2/150` | the minute rule at 2/150 | the beyond rule at 2/150 | `_winner`, the same names |

The words `replaces`, `keeps arm 0`, and `keeps absolute` go. Rewrite the function's docstring to
say what it now computes. Split it into helpers if that keeps it readable; the row order and the
labels are fixed.

### A2.5 `_holdout_kind`

- The column `fitted beyond cell` becomes two columns, `cell` and `cell source`. The source is
  `_cell_source` for the row's rule.
- The heading stays `### {kind}: beyond verdict {verdict}`, and gains `, read at 2/150 with no
  fitted cell` when the `beyond` rule's source is not `"fitted"`.
- It still returns `(lines, verdicts["beyond"])`. The verdict logic, `_held_cell`, the base rate,
  the reclaims column, and the NQ sensitivity line don't change.

### A2.6 `_phase_holdout`

- The kind table's rows come from `_kind_rows(verdicts, fitted)`. Its headers are `kind`, the three
  names in `PRODUCTS`, `kind verdict`, and `kind verdict, unfitted read as insufficient`.
- Directly under the table, this paragraph, wrapped as you like:
  "A verdict marked (2/150) was read at the live gates, 2 closes and 150 contracts, because the fit
  chose no cell for that kind under the `beyond` rule. Decision I15 names no verdict for that case.
  The first kind verdict counts such a product as read. The second counts it as insufficient."
- The line that builds `across` goes. It is also the one line of the script over 100 columns.

## Commit A3, red for the report lines

Subject: `test(vp): pin the report's missing lines and its out path`. One stub and three tests.

### A3.1 The stub, in the script

Add it directly above `async def _parity_product` (line 808), with a body of
`raise NotImplementedError`.

| Stub | Signature | Docstring |
| --- | --- | --- |
| `_per_day` | `(keys: Sequence[EpisodeKey]) -> list[tuple[date, int]]` | How many episode keys fall on each CME day, in day order. |

### A3.2 Three tests, at the end of the test file

```python
def test_the_cross_check_guard_hands_back_the_line_a_report_prints(monkeypatch):
    monkeypatch.setattr(acceptance, "cross_check", lambda result: None)

    line = acceptance._guard_cross_check("GC", _pooling_result())

    assert line == "cross-check: zero mismatches for every kind and rule", (
        "contract check 6 asks the report to say the cross-check found no mismatch; the guard "
        "exits before a report is written when it finds one, so reaching this line is the proof"
    )
```

```python
def test_unmatched_episodes_are_counted_per_cme_day():
    keys = [
        EpisodeKey("GCZ6", "LONG", "PROMOTED", _NEXT_MINUTE),
        EpisodeKey("GCZ6", "LONG", "PROMOTED", _MINUTE),
        EpisodeKey("GCZ6", "SHORT", "INVALIDATED", _minute_at(1)),
    ]

    assert acceptance._per_day(keys) == [(_DAY, 2), (_NEXT_DAY, 1)], (
        "two keys fall on the CME day of 2026-09-10 and one on the next, listed in day order"
    )
    assert acceptance._per_day([]) == []
```

```python
def test_a_relative_out_is_read_against_the_repository_root(monkeypatch, tmp_path):
    seen = {}

    async def capture(args, out):
        seen["out"] = out
        return 0

    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    monkeypatch.setattr(acceptance, "ROOT_DIR", tmp_path / "repo")
    monkeypatch.setattr(acceptance, "_dispatch", capture)

    assert main(["--phase", "fit", "--out", "reports"]) == 0
    assert seen["out"] == tmp_path / "repo" / "reports", (
        "the holdout asks git about fit.json from the repository root, so a relative --out read "
        "against the working directory writes one file and checks another"
    )
```

### A3.3 The red you must see

`3 failed, 41 passed`: the guard returns `None`, the stub raises, and the out path is `reports`.

## Commit A4, green for the report lines

Subject: `fix(vp): print the lines the plan asked each report for`. Script only. Verify:
`44 passed`, ruff clean, `--help` exits 0.

### A4.1 The cross-check line

`_guard_cross_check` returns `"cross-check: zero mismatches for every kind and rule"` when
`cross_check` raises nothing. It still prints and exits 1 on a mismatch. Every caller prints the
line as its own paragraph:

| Phase | Where the line goes |
| --- | --- |
| parity | directly under the `## {product}` heading in `_parity_product` |
| fit | directly under the `## {product}` heading in `_fit_lines`. `_fit_product` carries it in its returned entry under a key that starts with `_` |
| holdout | directly under the `## {product}` heading in `_holdout_product` |
| r8 | directly under the `## {product}` heading in `_phase_r8` |
| bar | under the `### {product}` heading of the agreement section, two paragraphs: `trades: ` then the line, and `bars: ` then the line. The re-score's guard prints its line under the `Re-score from` paragraph |

**`fit.json` must not change by a byte.** `_phase_fit` writes every key of a product's entry that
doesn't start with `_`, so anything new in that entry starts with `_`.

### A4.2 `_per_day` and the parity report

`_per_day` counts keys by `cme_day(key.minute)` and returns `(day, count)` pairs in day order.
`_parity_product` builds its "Unmatched stored episodes per CME day:" list from it, printing
exactly what it prints today. Directly after that list it prints a second one, in the same format,
headed "Unmatched replayed episodes per CME day:", from `score.unmatched_replayed`. An empty list
prints `- none`, as today.

### A4.3 The fit report

- Under each `## {product}` heading, a line that gives that product's own fit window and contract:
  the window's start and end as `_stamp` prints them, the words "the end exclusive", and the
  contract from `FIT_CONTRACT`, or the words `every contract` when it is `None`. Carry the window
  into `_fit_lines` the same way as the cross-check line.
- The heading `### arm 0 at {ARM_CLOSES} closes and {ARM_FLOOR} contracts` becomes
  `### the live gates, {ARM_CLOSES} closes and {ARM_FLOOR} contracts, under each count rule`.
  "Arm 0" is the plan's name for the `minute` rule alone, and that table has both rules.

### A4.4 `main`

A relative `--out` is read against `ROOT_DIR`. An absolute one is used as given.

## Commit A5, the report of this leg

Subject: `tasks(vp): report leg L2j`. See "Your report". Return the five commits and the counts
(13 failed and 28 passed, 41, 3 failed and 41 passed, 44).

---

# Part B, leg L2k: the bar tier and the signals table

## Why

Decision I21: "The bar tier reports its coverage first, then its agreement with the exact tier at 2
and 150. Only a product with agreement of 0.9 or more is re-scored since 2026-07-01, and that
re-score is report-only." The phase has run once, on gold, and four things in it are wrong:

- **The agreement counts every run.** `_run_keys` keys every run that has a close, accepted or
  not, where I21 asks for the runs at 2 closes and 150 contracts. Gold read 0.727 on 2,350 runs
  that way.
- **The agreement is measured one way.** It is the share of the trade tier's runs that the bar
  tier also has. A bar tier that invents runs keeps a high figure. The gate now reads the smaller
  of the two shares; that reading of I21 is the dispatching session's, and it is the stricter one.
- **The coverage double counts.** `_coverage` counts every bar row of a CME day, so a day with two
  contracts listed counts its minutes twice. The replay uses one contract per day.
- **The re-score races a session against every contract's bars.** `_races` is called with no
  contract, and the wide window crosses two rolls. Each session has to be raced on its own
  contract. The re-score also scores every kind at every kind's fitted cells.

`_race_series` and `_races` don't change: the fit and the holdout have been read through them.

Separately, the R8 report cuts its signals table at 200 rows without saying so, and nobody asked
for a cut.

Part A left the script test file at `44 passed`.

## Commit B1, red for the bar tier's two figures

Subject: `test(vp): pin the bar tier to runs at the live gates`. One stub, one test replaced, one
helper, and four tests.

### B1.1 The stub, in the script

Add it directly above `def _coverage` (line 1415), with a body of `raise NotImplementedError`.

| Stub | Signature | Docstring |
| --- | --- | --- |
| `_agreement` | `(exact: set, bars: set) -> tuple[int, float \| None, float \| None, float \| None]` | The shared keys, the share of each tier they are, and the smaller share. |

### B1.2 Replace one test

Replace the whole of `test_a_verdict_kind_keys_only_the_runs_it_scores` (line 424) with this.

```python
def test_the_bar_tier_keys_only_the_runs_accepted_at_the_live_gates():
    keys = acceptance._run_keys(_pooling_result())

    assert {key for key in keys if key[:2] == ("prior_va", "minute")} == {
        ("prior_va", "minute", "above", _minute_at(1)),
        ("prior_va", "minute", "below", _minute_at(4)),
    }, (
        "the high's one-close run at minute 6 never reaches 2 closes and 150 contracts, so it "
        "is not a run at the live gates; a fixed level still keys its away side only"
    )
```

### B1.3 One helper, below `_pooling_result`

```python
def _split_volume_result() -> ReplayResult:
    """Two closes above a level of 110, with most of each minute's volume inside it.

    Each minute prints 100 contracts at 100 and 60 at 112, so the run holds 320
    contracts counted by the minute and 120 counted beyond the edge.
    """
    closes = (112.0, 112.0, 100.0, 100.0)
    session = [
        Judged(_minute_at(offset), close, 110.0, 110.0, (Print(100.0, 100), Print(112.0, 60)))
        for offset, close in enumerate(closes)
    ]
    judged = {kind: [session] for kind in acceptance.KINDS}
    return ReplayResult(judged=judged, events={}, episodes=[], levels=[], profile_only=0)
```

### B1.4 Four tests, at the end of the test file

```python
def test_a_run_short_of_the_floor_under_one_count_rule_is_keyed_only_under_the_other():
    keys = acceptance._run_keys(_split_volume_result())

    assert {key for key in keys if key[0] == "prior_va"} == {
        ("prior_va", "minute", "above", _minute_at(0)),
    }, (
        "the run holds 320 contracts counted by the minute and 120 counted beyond the edge, "
        "so it reaches 150 under `minute` only"
    )
```

```python
def test_bar_agreement_is_the_smaller_share_of_the_two_tiers():
    exact = {("session", "minute", "above", _minute_at(n)) for n in range(4)}
    bars = {("session", "minute", "above", _minute_at(n)) for n in range(2, 12)}

    assert acceptance._agreement(exact, bars) == (2, 0.5, 0.2, 0.2), (
        "2 of the 4 runs from trades are in the bar tier and 2 of the bar tier's 10 are in the "
        "trade tier; the smaller share is the agreement"
    )
```

```python
def test_bar_agreement_is_unmeasured_when_a_tier_has_no_run():
    one = {("session", "minute", "above", _minute_at(0))}

    assert acceptance._agreement(set(), one) == (0, None, None, None)
    assert acceptance._agreement(one, set()) == (0, None, None, None)
```

```python
def test_bar_coverage_counts_only_the_contract_a_day_is_replayed_on():
    rows = [
        _bar_row("GCQ6", _STAMP, 3400.2, 3400.0, 3400.1, 5),
        _bar_row("GCZ6", _STAMP, 3400.2, 3400.0, 3400.1, 60),
        _bar_row("GCZ6", _SECOND_STAMP, 3400.2, 3400.0, 3400.1, 60),
    ]

    assert acceptance._coverage(rows) == [("2026-09-10", "GCZ6", "2")], (
        "the day is replayed on GCZ6, which traded the most, so its 2 bar minutes are the "
        "day's coverage; counting GCQ6's minute as well gives 3 for 2 minutes of clock"
    )
```

### B1.5 The red you must see

`5 failed, 43 passed`. The replaced test fails because the key at minute 6 is still there. The
split-volume test fails on four keys where one is expected. The two agreement tests fail on the
stub. The coverage test fails on `[('2026-09-10', '3')]`.

## Commit B2, green for the bar tier's two figures

Subject: `fix(vp): gate the bar tier's runs and its agreement`. Script only. Verify: `48 passed`,
ruff clean, `--help` exits 0.

- **`_run_keys`** keeps a run only when `accepted_at(run, ARM_CLOSES, ...)` finds an accepting
  close at a floor of `ARM_FLOOR`, which is the test `_standing` already makes. The key stays
  `(kind, rule, side, first-close minute)`. Fix its docstring to say so.
- **`_agreement`** returns the count of shared keys, that count as a share of `exact`, as a share
  of `bars`, and the smaller of the two shares. When either set is empty, the three shares are
  `None`.
- **`_coverage`** returns one row per CME day: the day, the contract that day is replayed on, and
  the count of that contract's bar minutes on that day. The contract is the one
  `assemble_bar_sessions` keeps for the day. Reach it through `_busiest_by_day`; don't write a
  second selection rule.
- **`_phase_bar`**: the coverage table's headers become `CME day`, `contract`, `bar minutes`. The
  agreement paragraph says "runs accepted at" where it said "runs at". It gives the two counts and the
  shared count as today, then both shares, and names the smaller as the agreement. The 0.9 gate
  reads the smaller share.

## Commit B3, prefactor for the re-score's cells

Subject: `refactor(vp): hand the bar re-score its cells by kind`. Behaviour doesn't change.
Verify: `48 passed`, ruff clean.

- `_rescore`'s `cells` parameter becomes `dict[str, Sequence[Cell]]`, keyed by verdict kind, and a
  kind is scored at its own list. The rule filter stays.
- `_phase_bar` builds the same flat list as today and passes it under every kind, so the output is
  what it was.
- In the test file, one line of the helper `_rescored` follows the signature: it passes its `cells`
  list under every kind of `acceptance.VERDICT_KINDS`. No test and no assert changes.

## Commit B4, red for the re-score

Subject: `test(vp): pin the bar re-score to its own contract`. Two stubs, one import, and two
tests.

### B4.1 Two stubs, in the script

Add them directly above `async def _rescore`, each with a body of `raise NotImplementedError`.

| Stub | Signature | Docstring |
| --- | --- | --- |
| `_session_races` | `(bars: dict[str, list[Bar]], product: str, sessions: Sequence[Session], judged: Sequence[Sequence], distance: float) -> dict` | Every judged minute's race, each session on the bars of its own contract. |
| `_kind_cells` | `(fitted: dict, product: str, kind: str) -> list[Cell]` | The cells one kind is re-scored at: the live gates, then the kind's own fitted cells. |

### B4.2 The import, in the test file

`from booksmart.research.episode_outcomes import RaceVerdict` becomes
`from booksmart.research.episode_outcomes import Bar, RaceVerdict`.

### B4.3 Two tests, at the end of the test file

```python
def test_a_session_is_raced_on_the_bars_of_its_own_contract():
    bars = {
        "GCZ6": [
            Bar(_MINUTE, 3400.5, 3399.5, 3400.0),
            Bar(_minute_at(2), 3412.0, 3400.0, 3411.0),
        ],
        "GCQ6": [
            Bar(_MINUTE, 3440.5, 3439.5, 3440.0),
            Bar(_minute_at(1), 3381.0, 3380.0, 3380.5),
        ],
    }
    sessions = [Session("GCZ6", _DAY, ())]
    judged = [[Judged(_MINUTE, 3400.0, 3390.0, 3395.0, ())]]

    races = acceptance._session_races(bars, "GC", sessions, judged, 10.0)

    assert races == {_MINUTE: RaceVerdict.UP}, (
        "GCZ6 closes the minute at 3400 and reaches 3412 two minutes on, which is up by 10; "
        "pooled with GCQ6, the first bar after the minute is GCQ6's at 3380, and the race reads "
        "DOWN"
    )
```

```python
def test_a_kind_is_rescored_at_the_live_gates_and_its_own_fitted_cells():
    fitted = {
        "GC": {
            "cells": {
                "session|minute|absolute": _cell_entry("minute", "absolute", 3, 0.5, 200),
                "session|beyond|share": _cell_entry("beyond", "share", 2, 0.25, None),
                "prior_va|minute|absolute": _cell_entry("minute", "absolute", 4, 1.0, 400),
                "prior_va|beyond|absolute": None,
            }
        }
    }

    assert acceptance._kind_cells(fitted, "GC", "session") == [
        Cell("minute", "absolute", 2, 0.0, 150),
        Cell("beyond", "absolute", 2, 0.0, 150),
        Cell("minute", "absolute", 3, 0.5, 200),
        Cell("beyond", "share", 2, 0.25, None),
    ], "the prior value area's fitted cell at 4 closes is not a cell the session kind is read at"
    assert acceptance._kind_cells({}, "GC", "session") == [
        Cell("minute", "absolute", 2, 0.0, 150),
        Cell("beyond", "absolute", 2, 0.0, 150),
    ], "with no fit there are only the live gates"
```

### B4.4 The red you must see

`2 failed, 48 passed`, both on the stubs.

## Commit B5, green for the re-score

Subject: `fix(vp): race each bar session on its own contract`. Script only. Verify: `50 passed`,
ruff clean, `--help` exits 0.

- **`_session_races`**: `sessions` and `judged` are paired in order, one list of judged minutes per
  session. Each session's minute starts are raced on the bars of the instrument whose name matches
  the session's once `_bare` has been applied to both, over that instrument's whole series, so the
  look-ahead still crosses a day boundary. It uses `race_table`, the given distance, and
  `get_product(product).market_hours`. Call `race_table` once per instrument, not once per session.
  An instrument with no bars gives its minutes whatever `race_table` gives an empty series.
- **`_kind_cells`**: `_arm_cell(rule)` for each rule in `COUNT_RULES`, then every fitted cell of
  that kind, in the order of `COUNT_RULES` and then `FORMS`, leaving out a key with no cell.
- **`_bar_replay`** returns `(sessions, result)`, the way `_replay` does. Both callers follow.
- **`_rescore`** takes its races from `_session_races`, with `load_bars(_stamp(window[0]))`, the
  bar replay's sessions, and `result.judged["session"]`. It no longer calls `_races`.
- **`_phase_bar`** passes `_kind_cells(fitted, product, kind)` for each kind. The flat list goes.

## Commit B6, prefactor for the signals rows

Subject: `refactor(vp): build the signal rows in one helper`. Script only, no test file. Verify:
`50 passed`, ruff clean.

Move the building of the signals table's rows out of `_phase_r8` into
`_signal_rows(waits, signals) -> list[tuple[str, str, str]]`, where `waits` is the sorted list of
`(wait, contract)` pairs and `signals` is the product's `_Signal` list. The cut at 200 rows moves
into the helper with the rest, so the report is what it was.

## Commit B7, red for the cut

Subject: `test(vp): pin that every signal near a WAIT is listed`. One test, at the end of the test
file.

```python
def test_every_signal_near_a_wait_is_listed():
    wait = _wait(3)
    signals = [
        acceptance._Signal(f"GC-{number:04d}", wait + timedelta(seconds=number), None)
        for number in range(201)
    ]

    rows = acceptance._signal_rows([(wait, "GCZ6")], signals)

    assert len(rows) == 201, (
        "201 signals fired within 30 minutes of the WAIT and each one is a row; 200 rows is "
        "the cut the report used to make without saying so"
    )
```

The red you must see: `1 failed, 50 passed`, on `200 == 201`.

## Commit B8, green for the cut

Subject: `fix(vp): list every signal near a WAIT`. Script only: the cut goes. Verify: `51 passed`,
ruff clean, `--help` exits 0.

## Commit B9, the report of this leg

Subject: `tasks(vp): report leg L2k`. Return the nine commits and the counts (5 failed and 43
passed, 48, 48, 2 failed and 48 passed, 50, 50, 1 failed and 50 passed, 51).

---

# Part C, leg L2l: pin the mutants the review found alive

## Why

The review applied these nine mutants and every test passed. There is no red state to commit,
because the code is right; the proof of each test is that it kills its mutant. For every mutant:
apply it, run the test file, confirm that the new test fails and name it, then revert with
`git checkout -- <the mutated file>` and confirm `git status --short` shows that file clean. Do one
mutant at a time. Your report carries a table: the mutant, the test that failed, and the count.

A test that passes under its mutant is a wrong test. Fix the test, never the mutant. If you can't
kill one, stop and say so.

Part B left the script test file at `51 passed`. Measure `tests/test_value_area_acceptance.py`
before you start and record its count.

## Commit C1, the tracker's count rule

Subject: `test(vp): pin the tracker's default count rule`. Edits `tests/test_value_area_acceptance.py`
only.

`_Harness` passes `count_rule` on every construction, so no test builds the tracker the way
`main.py` does, with no `count_rule` argument. Add both tests after
`test_beyond_counts_below_the_low_edge`.

```python
async def test_the_default_count_rule_counts_the_whole_minute():
    h = _Harness()
    h.tracker = ValueAreaAcceptanceTracker(_config(), h.bus, value_area=h._value_area)
    await h.feed(
        _trade(0, _INSIDE, 100),
        _trade(0, _ABOVE, 50),
        _trade(1, _INSIDE, 100),
        _trade(1, 3316.0, 60),
        _trade(2, 3317.0, 40),
        _trade(3, 3318.0, 1),
    )
    assert [(e.consecutive_closes, e.volume_outside) for e in h.events] == [(2, 310)], (
        "built with no count rule, the tracker counts every contract of a minute that closes "
        "outside: 150 then 160; counting only past the edge gives 3 closes and 150"
    )
```

```python
async def test_beyond_excludes_a_print_at_the_low_edge():
    h = _Harness(count_rule="beyond")
    await h.feed(
        _trade(0, _VAL, 200),
        _trade(0, _BELOW, 50),
        _trade(1, _BELOW, 60),
        _trade(2, _BELOW, 1),
    )
    assert [e.volume_outside for e in h.excursions if e.kind == "STARTED"] == [50], (
        "a print at the low edge itself is not below it"
    )
    assert h.events == []
```

| Mutant | File | The change | Test that must fail |
| --- | --- | --- | --- |
| A1 | `src/booksmart/indicators/volume_profile/acceptance.py`, the constructor | the default `count_rule: str = "minute"` becomes `"beyond"` | the first |
| A3 | the same file, `_counted_volume` | `if p < edge` becomes `if p <= edge` | the second |

## Commit C2: the two refusals and the settled fit

Subject: `test(vp): pin the fit and holdout refusals`. Edits the script test file only. Add at the
end.

```python
def _git_result(returncode: int, stdout: str = "") -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess(["git"], returncode, stdout=stdout, stderr="")


async def _no_replay(*args, **kwargs):
    raise AssertionError("the phase replayed where it had to refuse")
```

```python
@pytest.mark.parametrize(
    ("logged", "diff_code", "expected"),
    [("abc123\n", 0, "abc123"), ("abc123\n", 1, None), ("", 0, None)],
)
def test_the_fit_is_settled_only_when_committed_and_unchanged(
    monkeypatch, tmp_path, logged, diff_code, expected
):
    def fake_git(*arguments):
        return _git_result(0, logged) if arguments[0] == "log" else _git_result(diff_code)

    monkeypatch.setattr(acceptance, "_git", fake_git)

    assert acceptance._fit_commit(tmp_path) == expected, (
        "a fit.json that git has never logged, or that differs from HEAD, is not a settled fit"
    )
```

```python
def test_the_holdout_refuses_and_replays_nothing_without_a_settled_fit(monkeypatch, tmp_path):
    monkeypatch.setattr(acceptance, "_fit_commit", lambda out: None)
    monkeypatch.setattr(acceptance, "_replay", _no_replay)
    args = acceptance._parser().parse_args(["--phase", "holdout"])

    assert asyncio.run(acceptance._phase_holdout(args, tmp_path)) == 2
    assert not (tmp_path / "holdout.md").exists()
```

```python
@pytest.mark.parametrize("parity", [None, "# Parity\n\nPARITY: FAIL\n"])
def test_the_fit_refuses_and_replays_nothing_unless_parity_passed(monkeypatch, tmp_path, parity):
    if parity is not None:
        (tmp_path / "parity.md").write_text(parity, encoding="utf-8")
    monkeypatch.setattr(acceptance, "_replay", _no_replay)
    args = acceptance._parser().parse_args(["--phase", "fit"])

    assert asyncio.run(acceptance._phase_fit(args, tmp_path)) == 2
    assert not (tmp_path / "fit.json").exists()
```

| Mutant | Site in the script | The change | Test that must fail |
| --- | --- | --- | --- |
| S1 | `_fit_commit`, its last line | it returns `logged` without the `git diff --quiet` check | the first, on its second case |
| S19 | `_phase_holdout` | `if commit is None:` becomes `if False:` | the second |
| S2 | `_phase_fit` | `if not verdict.endswith("PARITY: PASS"):` becomes `if False:` | the third, both cases |

With no mutant applied, the script's test file reads `57 passed` at this commit.

## Commit C3, prefactor: the held-out filter gets a name

Subject: `refactor(vp): name the holdout's held-out filter`. Script only, no test file. Verify: the
count doesn't move.

`_holdout_product` builds `windowed` with a comprehension that keeps, in every session of every
kind, the minutes whose CME day is on or after `HOLDOUT_FIRST_DAY`. Move that comprehension, as it
is, into `_held_out(judged: dict) -> dict`, and have `_holdout_product` call it with
`result.judged`. It must read `HOLDOUT_FIRST_DAY` when it is called. It keeps a session that
loses every minute as an empty list, because a run carries its session's index.

## Commit C4, the holdout's wiring, the contract filter, and the target rule

Subject: `test(vp): pin the holdout wiring and contract filter`. Edits the script test file only.
Add at the end.

```python
def test_the_holdout_scores_only_minutes_from_the_first_held_out_day(monkeypatch):
    monkeypatch.setattr(acceptance, "HOLDOUT_FIRST_DAY", _NEXT_DAY)

    held = acceptance._held_out(_two_day_result().judged)

    assert [len(session) for session in held["session"]] == [0, 4], (
        "the session before the first held-out day is replayed for its priors and scores "
        "nothing; it stays in the list so a run's session index still names its own day"
    )
    assert set(held) == set(acceptance.KINDS)
```

```python
def test_the_holdout_verdict_is_read_at_the_absolute_cell(monkeypatch):
    absolute = Cell("beyond", "absolute", 3, 0.5, 200)
    cells = {
        "session|beyond|absolute": _cell_entry("beyond", "absolute", 3, 0.5, 200),
        "session|beyond|share": _cell_entry("beyond", "share", 3, 0.5, None),
    }

    def canned(members, cell, races, by_slot, overall):
        if cell == absolute:
            return [], [], Tally(40, 30), Tally(40, 10)
        return [], [], Tally(40, 10), Tally(40, 30)

    monkeypatch.setattr(acceptance, "_scored", canned)
    monkeypatch.setattr(acceptance, "base_rate", lambda accepted, hourly: (0.5, 0))
    members = {rule: [] for rule in acceptance.COUNT_RULES}
    fitted = {"GC": {"cells": cells}}

    _, verdict = acceptance._holdout_kind("session", "GC", members, {}, {}, fitted, 0.0, {}, {})

    assert verdict == "pass", (
        "the absolute cell continues 30 of 40 against 10 of 40 and a base rate of 0.5, which "
        "passes; every other cell is canned to fail, so `fail` means another cell was read"
    )
```

```python
def test_the_race_series_holds_only_the_named_contract():
    bars = {
        "ESU6": [Bar(_MINUTE, 5001.0, 4999.0, 5000.0)],
        "ESZ6": [Bar(_MINUTE, 5051.0, 5049.0, 5050.0)],
        "NQU6": [Bar(_MINUTE, 18001.0, 17999.0, 18000.0)],
    }

    series, stamps = acceptance._race_series(bars, "ES", "U6")

    assert series == bars["ESU6"], "the fit of ES names U6, and ESZ6 trades 50 points away"
    assert stamps == [_MINUTE]
```

```python
def test_replay_on_a_named_contract_drops_the_other_contract_tape(monkeypatch):
    tapes = {
        "sum(volume)": [
            _print_row("ESU6", _STAMP, 5000.0, 50),
            _print_row("ESZ6", _STAMP, 5050.0, 5),
        ],
        "array_agg": [_close_row("ESU6", _STAMP, 5000.0), _close_row("ESZ6", _STAMP, 5050.0)],
        "minute_bars": [],
    }

    def fake_query(sql: str) -> list[dict[str, str]]:
        return next(rows for marker, rows in tapes.items() if marker in sql)

    monkeypatch.setattr(acceptance, "query", fake_query)
    window = (
        datetime(2026, 9, 9, 21, 0, tzinfo=timezone.utc),
        datetime(2026, 9, 10, 21, 0, tzinfo=timezone.utc),
    )

    sessions, _ = asyncio.run(acceptance._replay("ES", window, "Z6"))

    assert [session.instrument for session in sessions] == ["ESZ6"], (
        "ESU6 traded ten times as much that day, so without the contract filter the day is "
        "replayed on ESU6"
    )
```

```python
def test_a_target_stamped_with_the_stop_is_not_a_first_target():
    rows = [
        {"ts": _STAMP, "update_type": "TARGET_HIT", "target_index": "0"},
        {"ts": _STAMP, "update_type": "STOP_HIT", "target_index": ""},
    ]

    assert acceptance._target_one(rows) is False, (
        "a target is first only when it is stamped strictly before the stop"
    )
```

| Mutant | Site in the script | The change | Test that must fail |
| --- | --- | --- | --- |
| S9 | `_held_out` | the `if cme_day(...) >= HOLDOUT_FIRST_DAY` filter is removed | the first |
| S10 | `_holdout_kind`, inside the loop over rules | `_held_cell(..., "absolute")` becomes `_held_cell(..., "share")` | the second |
| S8 | `_on_contract` | it returns `True` always | the third and the fourth |
| S11 | `_target_one` | `min(targets) < min(stops)` becomes `min(targets) <= min(stops)` | the fifth |

With no mutant applied, the script's test file reads `62 passed` at this commit.

## Commit C5, the report of this leg

Subject: `tasks(vp): report leg L2l`. It carries the mutant table: nine rows, each with the test
that failed under it and the pass count once it was reverted. Return the commits, the counts, and
the table.

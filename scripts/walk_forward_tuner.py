"""Walk-forward tuning of the first screen's four arms on GC's discovery sessions. Reads only.

Every rule is the CONTRACT in ``tasks/walk-forward-tuner-2026-09-26.md``. Run once, from the host,
on ``main``, after the ledger row is committed:

    python scripts/walk_forward_tuner.py
"""

from __future__ import annotations

import csv
import io
import sys
from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date, datetime
from math import sqrt
from pathlib import Path
from statistics import fmean
from zoneinfo import ZoneInfo

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

from booksmart.products.registry import get_product  # noqa: E402
from booksmart.signals.construction import LOCKED_PRODUCT_PARAMS  # noqa: E402
from scripts import first_screen as fs  # noqa: E402
from scripts.first_screen_arms import (  # noqa: E402
    F1_K,
    GIVE_BACK_PARTS,
    LEVEL_REACH_T3,
    ArmParams,
)
from scripts.first_screen_data import (  # noqa: E402
    DATA_AS_OF,
    MinuteBar,
    admitted_sessions,
    check_admitted,
    parse_bars,
    pull_sql,
    run_psql,
    session_start,
)
from scripts.first_screen_scoring import (  # noqa: E402
    STOP_FLOOR_T3,
    TARGET_R,
    Trade,
    build_pool,
    take_non_overlapping,
    tapes_of,
    with_controls,
)
from scripts.score_episode_outcomes import table  # noqa: E402
from scripts.score_state_expectancy import MIN_ROWS, MIN_SESSIONS  # noqa: E402

PRODUCT = "GC"
HALF = "discovery"
TRAIN = 20
STEP = 5
MIN_TRAIN_TRADES = 10
SHRINK = 30
TIE = 1e-12
FROZEN_UPPER = 90
FROZEN_CELL = (1, 1)
FROZEN = ArmParams(F1_K, LEVEL_REACH_T3, GIVE_BACK_PARTS, STOP_FLOOR_T3, TARGET_R)
AXES = {
    "F1": (("f1_k", (2.5, F1_K, 3.5)), ("stop_floor_t3", (0.5, STOP_FLOOR_T3, 1.0))),
    "F4": (("upper", (80, FROZEN_UPPER, 95)), ("give_back_parts", (4, GIVE_BACK_PARTS, 2))),
    "A4": (("level_reach_t3", (0.125, LEVEL_REACH_T3, 0.5)), ("target_r", (1.5, TARGET_R, 3.0))),
    "A5": (("level_reach_t3", (0.125, LEVEL_REACH_T3, 0.5)), ("target_r", (1.5, TARGET_R, 3.0))),
}
FAMILY = len(AXES) * (len(fs.CELLS) + 2)
RESULTS = "tasks/walk-forward-tuner-results.md"
TRADES_CSV = "tasks/walk-forward-tuner-trades.csv"
CODE = (*fs.CODE, "scripts/walk_forward_tuner.py")
TRADE_FIELDS = (
    "arm", "series", "fold", "day", "entry_at", "minute", "side", "point", "kind", "net", "control",
)
DIFF_HEADERS = ["arm", "n tuned", "n fixed", "G", "E tuned", "E fixed", "diff", "t", "bar", "pass"]
FOLD_HEADERS = ["fold", "train", "test", "point", "smoothed J", "train n"]

Cell = tuple[int, int]


@dataclass(frozen=True)
class Variant:
    arm: str
    cell: Cell
    upper: int
    params: ArmParams


@dataclass(frozen=True)
class Fold:
    train: tuple[date, ...]
    test: tuple[date, ...]


@dataclass(frozen=True)
class Choice:
    fold: Fold
    cell: Cell
    smoothed: float | None
    trades: int


@dataclass(frozen=True)
class Difference:
    arm: str
    n_tuned: int
    n_fixed: int
    sessions: int
    e_tuned: float | None
    e_fixed: float | None
    diff: float
    t: float
    bar: float | None
    passed: bool


@dataclass(frozen=True)
class ArmResult:
    arm: str
    tuned: list[Trade]
    fixed: list[Trade]
    choices: list[Choice]


@dataclass(frozen=True)
class TunerRun:
    days: tuple[date, ...]
    plan: list[Fold]
    arms: dict[str, ArmResult]


def variants(arm: str) -> list[Variant]:
    """The arm's nine grid points in (i, j) order; (1, 1) is the first screen's frozen point."""
    (name_a, values_a), (name_b, values_b) = AXES[arm]
    grid = []
    for i, a in enumerate(values_a):
        for j, b in enumerate(values_b):
            chosen = {name_a: a, name_b: b}
            upper = chosen.pop("upper", FROZEN_UPPER)
            grid.append(Variant(arm, (i, j), upper, replace(FROZEN, **chosen)))
    return grid


def point_label(arm: str, cell: Cell) -> str:
    (name_a, values_a), (name_b, values_b) = AXES[arm]
    return f"{name_a} {values_a[cell[0]]:.3g}, {name_b} {values_b[cell[1]]:.3g}"


def folds(days: tuple[date, ...]) -> list[Fold]:
    """Anchored: each fold trains on every session before it and tests the next STEP."""
    return [
        Fold(days[:start], days[start : start + STEP]) for start in range(TRAIN, len(days), STEP)
    ]


def objective(trades: list[Trade]) -> float | None:
    """Shrunk mean net R, ``sum / (n + 30)``; None under 10 trades."""
    if len(trades) < MIN_TRAIN_TRADES:
        return None
    return sum(t.net for t in trades) / (len(trades) + SHRINK)


def neighbours(cell: Cell) -> list[Cell]:
    i, j = cell
    steps = ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1))
    return [(a, b) for a, b in steps if 0 <= a < 3 and 0 <= b < 3]


def smoothed(scores: dict[Cell, float | None]) -> dict[Cell, float]:
    """Each point's objective averaged with its grid neighbours', a missing one counting 0."""
    def value(cell: Cell) -> float:
        score = scores.get(cell)
        return 0.0 if score is None else score

    return {cell: fmean([value(n) for n in (cell, *neighbours(cell))]) for cell in scores}


def choose(scores: dict[Cell, float | None]) -> Cell:
    """The eligible point with the highest smoothed objective; ties go nearest the frozen one."""
    live = [cell for cell, score in scores.items() if score is not None]
    if not live:
        return FROZEN_CELL
    smooth = smoothed(scores)
    best = max(smooth[cell] for cell in live)
    tied = [cell for cell in live if smooth[cell] >= best - TIE]
    return min(tied, key=lambda c: (abs(c[0] - 1) + abs(c[1] - 1), c))


def training_trades(raw: list[Trade], fold: Fold, cutoff: datetime) -> list[Trade]:
    """P10 over the fold's training sessions, without any trade still open at ``cutoff``.

    Exits are first touches, so a trade kept here read no bar at or after ``cutoff``.
    """
    train = set(fold.train)
    return take_non_overlapping([t for t in raw if t.day in train and t.exit_at < cutoff])


def walk_forward(
    raw: dict[Cell, list[Trade]], plan: list[Fold], tz: ZoneInfo
) -> tuple[list[Trade], list[Choice]]:
    """Each fold's test sessions traded at the point its training chose, P10 over the whole run."""
    chosen: list[Trade] = []
    choices = []
    for fold in plan:
        cutoff = session_start(fold.test[0], tz)
        train = {cell: training_trades(trades, fold, cutoff) for cell, trades in raw.items()}
        scores = {cell: objective(trades) for cell, trades in train.items()}
        cell = choose(scores)
        score = smoothed(scores)[cell] if scores[cell] is not None else None
        choices.append(Choice(fold, cell, score, len(train[cell])))
        test = set(fold.test)
        chosen += [t for t in raw[cell] if t.day in test]
    return take_non_overlapping(chosen), choices


def fixed_series(raw: dict[Cell, list[Trade]], plan: list[Fold]) -> list[Trade]:
    """The frozen point's trades on the out-of-sample sessions, P10 over them."""
    tested = {day for fold in plan for day in fold.test}
    return take_non_overlapping([t for t in raw[FROZEN_CELL] if t.day in tested])


def difference(arm: str, tuned: list[Trade], fixed: list[Trade]) -> Difference:
    """Tuned minus fixed mean net R; its SE clustered by session date by the delta method."""
    g = len({t.day for t in tuned} | {t.day for t in fixed})
    e_tuned = fmean(t.net for t in tuned) if tuned else None
    e_fixed = fmean(t.net for t in fixed) if fixed else None
    diff = t_stat = 0.0
    if e_tuned is not None and e_fixed is not None and g > 1:
        residual: dict[date, float] = defaultdict(float)
        for t in tuned:
            residual[t.day] += (t.net - e_tuned) / len(tuned)
        for t in fixed:
            residual[t.day] -= (t.net - e_fixed) / len(fixed)
        se = sqrt(g / (g - 1) * sum(r * r for r in residual.values()))
        diff = e_tuned - e_fixed
        t_stat = diff / se if se > 1e-12 else 0.0
    enough = all(
        len(series) >= MIN_ROWS and len({t.day for t in series}) >= MIN_SESSIONS
        for series in (tuned, fixed)
    )
    bar = fs.pass_bar(g, FAMILY) if enough else None
    passed = bar is not None and diff > 0 and t_stat >= bar
    return Difference(arm, len(tuned), len(fixed), g, e_tuned, e_fixed, diff, t_stat, bar, passed)


def tune(bars: list[MinuteBar], admitted: list[tuple[date, str]]) -> TunerRun:
    """Every arm walked forward over the discovery sessions, both series with their controls."""
    hours = get_product(PRODUCT).market_hours
    tick = LOCKED_PRODUCT_PARAMS[PRODUCT]["tick"]
    bars = fs.half_tape(PRODUCT, bars, admitted, HALF)
    uppers = sorted({v.upper for arm in AXES for v in variants(arm)})
    contexts = {upper: fs.half_contexts(PRODUCT, bars, admitted, HALF, upper) for upper in uppers}
    days = tuple(ctx.session.day for ctx in contexts[FROZEN_UPPER])
    plan = folds(days)
    tested = {day for fold in plan for day in fold.test}
    tapes = tapes_of(bars)
    pool = build_pool([c for c in contexts[FROZEN_UPPER] if c.session.day in tested], tapes)
    results = {}
    for arm in AXES:
        raw = {}
        for variant in variants(arm):
            tuned_contexts = [replace(c, params=variant.params) for c in contexts[variant.upper]]
            raw[variant.cell], _ = fs.scored_trades(arm, tuned_contexts, tapes, hours, PRODUCT)
        tuned, choices = walk_forward(raw, plan, hours.tz)
        tuned, _ = with_controls(tuned, pool, tapes, hours, tick)
        fixed, _ = with_controls(fixed_series(raw, plan), pool, tapes, hours, tick)
        results[arm] = ArmResult(arm, tuned, fixed, choices)
    return TunerRun(days, plan, results)


def c1_results(run: TunerRun) -> tuple[list[fs.CellResult], list[fs.SlotTest]]:
    """The tuned series against its control: the first screen's ten cells and slot test."""
    tested = sum(len(fold.test) for fold in run.plan)
    tuned = {arm: result.tuned for arm, result in run.arms.items()}
    product_run = fs.ProductRun(PRODUCT, tested, tuned, {})
    cells = fs.product_cells(product_run, FAMILY)
    tests = [
        fs.slot_test(r.arm, PRODUCT, tuned[r.arm], FAMILY)
        for r in cells
        if r.cell == "ALL" and r.stats is not None and fs.eligible(r.stats)
    ]
    return cells, tests


def stability(choices: list[Choice]) -> str:
    """How often the chosen point moved, how often it was the frozen one, and the reading."""
    cells = [c.cell for c in choices]
    refits = len(cells) - 1
    moves = sum(a != b for a, b in zip(cells, cells[1:], strict=False))
    frozen = sum(cell == FROZEN_CELL for cell in cells)
    distinct = (len({cell[0] for cell in cells}), len({cell[1] for cell in cells}))
    reading = "unstable: no single parameter set is supported" if moves * 2 > refits else "stable"
    return (
        f"moved at {moves} of {refits} refits; frozen point chosen in {frozen} of {len(cells)} "
        f"folds; distinct values {distinct[0]} and {distinct[1]}; {reading}"
    )


def refusal(done: bool, dirty: list[str]) -> str | None:
    """Why the tuner may not run now, or None."""
    if done:
        return "tuner spent"
    if dirty:
        return "code uncommitted"
    return None


def _span(days: tuple[date, ...]) -> str:
    return f"{days[0].isoformat()} to {days[-1].isoformat()} ({len(days)})"


def _diff_row(d: Difference) -> list[str]:
    numbers = (d.e_tuned, d.e_fixed, d.diff)
    return [
        d.arm, str(d.n_tuned), str(d.n_fixed), str(d.sessions), *(fs._num(v) for v in numbers),
        fs._num(d.t, 2), fs._num(d.bar, 2), fs._yes(d.passed),
    ]


def _fold_rows(arm: str, choices: list[Choice]) -> list[list[str]]:
    return [
        [str(k), _span(c.fold.train), _span(c.fold.test), point_label(arm, c.cell),
         fs._num(c.smoothed, 4), str(c.trades)]
        for k, c in enumerate(choices, 1)
    ]


def report(run: TunerRun, head: str) -> str:
    """The results file (deliverable 5)."""
    cells, tests = c1_results(run)
    diffs = [difference(arm, r.tuned, r.fixed) for arm, r in run.arms.items()]
    eligible_cells = sum(r.stats is not None and fs.eligible(r.stats) for r in cells)
    diffs_run = sum(d.bar is not None for d in diffs)
    expected = fs.chance_expectation(eligible_cells + diffs_run, len(tests), FAMILY)
    passed = sum(x.passed for x in [*cells, *tests, *diffs])
    tested = tuple(day for fold in run.plan for day in fold.test)
    test_rows = [[t.arm, t.product, str(t.n), f"{t.p:.5f}", fs._yes(t.passed)] for t in tests]
    lines = [
        "# Walk-forward tuner results",
        "",
        "Written by `scripts/walk_forward_tuner.py`; every rule is the CONTRACT in "
        "`tasks/walk-forward-tuner-2026-09-26.md`.",
        "",
        f"Code at `{head}`, bars written by {DATA_AS_OF.isoformat()}, {PRODUCT} discovery "
        f"sessions {_span(run.days)}, {len(run.plan)} folds, out-of-sample sessions "
        f"{_span(tested)}. Family {FAMILY}, level {fs.ALPHA / FAMILY:.6f}. Eligible cells "
        f"{eligible_cells}, permutation tests {len(tests)}, difference tests {diffs_run}, tests "
        f"passed {passed}, false passes expected by chance {expected:.3f}.",
        "",
        "## Tuned against its control",
        "",
        table([fs._cell_row(r) for r in cells], fs.CELL_HEADERS),
        "",
        table(test_rows, fs.TEST_HEADERS),
    ]
    for test in tests:
        if test.passed:
            slots = table(fs.slot_rows(test.trades), fs.SLOT_HEADERS)
            lines += ["", f"Slots of {test.arm}:", "", slots]
    runs_rows = [fs._runs_row(PRODUCT, arm, r.tuned) for arm, r in run.arms.items()]
    lines += ["", table(runs_rows, fs.RUNS_HEADERS), "", "## Tuned against fixed", ""]
    lines += [table([_diff_row(d) for d in diffs], DIFF_HEADERS), "", "## Parameter stability"]
    for arm, result in run.arms.items():
        lines += ["", f"{arm}: {stability(result.choices)}.", ""]
        lines.append(table(_fold_rows(arm, result.choices), FOLD_HEADERS))
    return "\n".join(lines) + "\n"


def trades_csv(run: TunerRun) -> str:
    """One row per out-of-sample trade of both series, with its fold and grid point."""
    fold_of = {day: k for k, fold in enumerate(run.plan, 1) for day in fold.test}
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(TRADE_FIELDS)
    for arm, result in run.arms.items():
        for series, trades in (("tuned", result.tuned), ("fixed", result.fixed)):
            for t in trades:
                fold = fold_of[t.day]
                cell = result.choices[fold - 1].cell if series == "tuned" else FROZEN_CELL
                when = (t.day.isoformat(), t.entry_at.isoformat(), t.minute, t.side)
                numbers = (fs._num(t.net, 6), fs._num(t.control, 6))
                point = point_label(arm, cell)
                writer.writerow([arm, series, fold, *when, point, t.kind, *numbers])
    return out.getvalue()


def main() -> None:
    done = any((ROOT_DIR / path).exists() for path in (RESULTS, TRADES_CSV))
    reason = refusal(done, fs.git_lines("status", "--porcelain", "--", *CODE))
    if reason is not None:
        raise SystemExit(f"refused: {reason}")
    bars = parse_bars(run_psql(pull_sql(PRODUCT)))
    admitted = admitted_sessions(bars, PRODUCT)
    check_admitted(PRODUCT, admitted)
    run = tune(bars, admitted)
    text = report(run, fs.git_lines("rev-parse", "HEAD")[0])
    (ROOT_DIR / TRADES_CSV).write_text(trades_csv(run), encoding="utf-8", newline="\n")
    (ROOT_DIR / RESULTS).write_text(text, encoding="utf-8", newline="\n")
    print(text)


if __name__ == "__main__":
    main()

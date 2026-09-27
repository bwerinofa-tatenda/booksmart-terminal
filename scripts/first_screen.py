"""The first edge screen: score F1, F4, A4 and A5 on one half and write the results. Reads only.

Every rule is the CONTRACT in ``tasks/first-screen-2026-09-25.md``. Run from the host, on
``main``, the discovery half first; the holdout refuses until the discovery outputs are committed:

    python scripts/first_screen.py --half discovery
    python scripts/first_screen.py --half holdout
"""

from __future__ import annotations

import argparse
import csv
import io
import re
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date
from math import sqrt
from pathlib import Path
from statistics import fmean

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

import numpy as np  # noqa: E402
from scipy.stats import t as student_t  # noqa: E402

from booksmart.products.base import MarketHoursSpec  # noqa: E402
from booksmart.products.registry import get_product  # noqa: E402
from booksmart.research.episode_outcomes import t3_distance  # noqa: E402
from booksmart.signals.construction import LOCKED_PRODUCT_PARAMS  # noqa: E402
from scripts.first_screen_arms import DETECTORS, Context  # noqa: E402
from scripts.first_screen_data import (  # noqa: E402
    DATA_AS_OF,
    PRODUCTS,
    MinuteBar,
    admitted_sessions,
    check_admitted,
    half_days,
    parse_bars,
    pull_sql,
    run_psql,
    session_bars,
    session_start,
    split_sessions,
)
from scripts.first_screen_features import (  # noqa: E402
    SLOTS,
    build_session,
    cash_open_minute,
    features_of,
    norms_for,
    prior_window,
    slot_values,
)
from scripts.first_screen_scoring import (  # noqa: E402
    Tape,
    Trade,
    build_pool,
    score_firing,
    take_non_overlapping,
    tapes_of,
    with_controls,
)
from scripts.score_episode_outcomes import table  # noqa: E402
from scripts.score_state_expectancy import CellRow, CellStats, cell_stats, eligible  # noqa: E402

ARMS = tuple(DETECTORS)
BUCKETS = ("overnight", "cash_open", "midday", "close")
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri")
CELLS = ("ALL", *BUCKETS, *WEEKDAYS)
CASH_OPEN = 930
MIDDAY_START = 990
CLOSE_START = 1260
FAMILY = len(ARMS) * len(PRODUCTS) * (len(CELLS) + 1)
ALPHA = 0.05
PERMUTATIONS = 19_999
SEED = 20260925
MIN_SLOT_ROWS = 30
HALVES = ("discovery", "holdout")
RESULTS = "tasks/first-screen-results.md"
CELLS_CSV = {half: f"tasks/first-screen-cells-{half}.csv" for half in HALVES}
CODE = (
    *(f"scripts/first_screen{name}.py" for name in ("", "_data", "_features", "_arms", "_scoring")),
    "scripts/score_state_expectancy.py",
    "scripts/replay_ledger.py",
    "src/booksmart/research/signal_outcomes.py",
    "src/booksmart/research/episode_outcomes.py",
    "src/booksmart/signals/construction.py",
    "src/booksmart/products",
)
RAN_AT = re.compile(r"^Code at `([0-9a-f]{40})`", re.MULTILINE)
P7 = {"GC": (0.1, 9.0), "ES": (0.25, 7.5), "NQ": (0.25, 56.25)}
CSV_FIELDS = (
    "half", "arm", "product", "cell", "n", "sessions", "win_rate", "e_gross", "e_net", "e_ctrl",
    "t0", "tc", "bar", "eligible", "passed",
)
CELL_HEADERS = [
    "arm", "product", "cell", "n", "G", "win", "E gross", "E net", "E ctrl", "t0", "tc", "bar",
    "pass",
]
TEST_HEADERS = ["arm", "product", "n", "p", "pass"]
SLOT_HEADERS = ["slot", "n", "G", "E net", "t0", "read"]
RUNS_HEADERS = ["arm", "product", "sessions", "wins", "runs", "longest win", "longest loss", "z"]
TITLE = (
    "# First edge screen results\n\n"
    "Written by `scripts/first_screen.py`; every rule is the CONTRACT in "
    "`tasks/first-screen-2026-09-25.md`.\n\n"
)

CellKey = tuple[str, str, str]


@dataclass(frozen=True)
class ProductRun:
    product: str
    sessions: int
    trades: dict[str, list[Trade]]
    drops: dict[str, Counter[str]]


@dataclass(frozen=True)
class CellResult:
    arm: str
    product: str
    cell: str
    stats: CellStats | None
    t0: float
    tc: float
    bar: float | None
    passed: bool


@dataclass(frozen=True)
class SlotTest:
    arm: str
    product: str
    n: int
    p: float
    passed: bool
    trades: list[Trade]


@dataclass(frozen=True)
class Runs:
    sessions: int
    wins: int
    runs: int
    longest_win: int
    longest_loss: int
    z: float | None


def check_p7(product: str) -> tuple[float, float]:
    """The live tick and T3, or a stop when either differs from P7's (P15 E)."""
    live = (LOCKED_PRODUCT_PARAMS[product]["tick"], t3_distance(product))
    if live != P7[product]:
        raise SystemExit(f"{product}: tick and T3 {live} differ from P7's {P7[product]}")
    return live


def half_tape(
    product: str, bars: list[MinuteBar], admitted: list[tuple[date, str]], half: str
) -> list[MinuteBar]:
    """The bars a half may read: discovery's stop where the holdout's first session starts."""
    if half != "discovery":
        return bars
    split = split_sessions([day for day, _ in admitted])
    cut = session_start(split.holdout[0], get_product(product).market_hours.tz)
    return [bar for bar in bars if bar.at < cut]


def half_contexts(
    product: str,
    bars: list[MinuteBar],
    admitted: list[tuple[date, str]],
    half: str,
    upper: int = 90,
) -> list[Context]:
    """One Context per session of the half, its norms from the 20 sessions before it (P6)."""
    tick, t3 = check_p7(product)
    hours = get_product(product).market_hours
    days = set(half_days(split_sessions([day for day, _ in admitted]), half))
    grouped = session_bars(bars, admitted, hours.tz)
    sessions = [build_session(day, name, grouped[(day, name)], hours.tz) for day, name in admitted]
    features = [features_of(session) for session in sessions]
    history = [slot_values(feats) for feats in features]
    return [
        Context(
            sessions[k],
            features[k],
            norms_for(prior_window(history, k), upper),
            sessions[k - 1],
            cash_open_minute(hours),
            tick,
            t3,
        )
        for k in range(len(sessions))
        if sessions[k].day in days
    ]


def scored_trades(
    arm: str,
    contexts: list[Context],
    tapes: dict[str, Tape],
    hours: MarketHoursSpec,
    product: str,
) -> tuple[list[Trade], Counter[str]]:
    """Every firing of ``arm`` scored by P8, before P10, and the reasons for the drops."""
    dropped: Counter[str] = Counter()
    scored = []
    for ctx in contexts:
        for firing in DETECTORS[arm](ctx):
            result = score_firing(firing, ctx, tapes, hours, product)
            if isinstance(result, str):
                dropped[result] += 1
            else:
                scored.append(result)
    return scored, dropped


def score_sessions(
    product: str, bars: list[MinuteBar], admitted: list[tuple[date, str]], half: str
) -> ProductRun:
    """Every arm's trades on one half of ``admitted``, each with its control (P6 to P10)."""
    hours = get_product(product).market_hours
    bars = half_tape(product, bars, admitted, half)
    contexts = half_contexts(product, bars, admitted, half)
    tick = LOCKED_PRODUCT_PARAMS[product]["tick"]
    tapes = tapes_of(bars)
    pool = build_pool(contexts, tapes)
    trades: dict[str, list[Trade]] = {}
    drops: dict[str, Counter[str]] = {}
    for arm in DETECTORS:
        scored, dropped = scored_trades(arm, contexts, tapes, hours, product)
        taken = take_non_overlapping(scored)
        dropped["overlap"] = len(scored) - len(taken)
        trades[arm], dropped["no control"] = with_controls(taken, pool, tapes, hours, tick)
        drops[arm] = dropped
    return ProductRun(product, len(contexts), trades, drops)


def bucket(minute: int) -> str:
    """P11's clock bucket of an entry minute."""
    if minute < CASH_OPEN:
        return "overnight"
    if minute < MIDDAY_START:
        return "cash_open"
    if minute < CLOSE_START:
        return "midday"
    return "close"


def cells_of(trade: Trade) -> tuple[str, str, str]:
    return ("ALL", bucket(trade.minute), WEEKDAYS[trade.day.weekday()])


def family_of(only: set[CellKey] | None) -> int:
    """The Bonferroni family: 132 in discovery, the passed cells' count in the holdout (P14)."""
    return FAMILY if only is None else len(only)


def cr1(z: float, sessions: int) -> float:
    """Round two's clustered z with its SE scaled by ``sqrt(G / (G - 1))`` (P11)."""
    return z * sqrt((sessions - 1) / sessions)


def pass_bar(sessions: int, family: int) -> float:
    """The one-sided Bonferroni bar ``t.isf(0.05 / family, G - 1)`` (P11, P14)."""
    return float(student_t.isf(ALPHA / family, sessions - 1))


def passes(stats: CellStats, t0: float, tc: float, bar: float) -> bool:
    """P11's pass rule."""
    return (
        eligible(stats)
        and stats.e_net > 0
        and stats.e_net > stats.e_ctrl
        and t0 >= bar
        and tc >= bar
    )


def _rows(trades: list[Trade]) -> list[CellRow]:
    return [CellRow(t.day, t.kind, t.gross, t.net, t.control) for t in trades]


def cell_result(
    arm: str, product: str, cell: str, trades: list[Trade], family: int
) -> CellResult:
    if not trades:
        return CellResult(arm, product, cell, None, 0.0, 0.0, None, False)
    stats = cell_stats(_rows(trades))
    t0, tc = cr1(stats.z0, stats.sessions), cr1(stats.zc, stats.sessions)
    if not eligible(stats):
        return CellResult(arm, product, cell, stats, t0, tc, None, False)
    bar = pass_bar(stats.sessions, family)
    return CellResult(arm, product, cell, stats, t0, tc, bar, passes(stats, t0, tc, bar))


def product_cells(
    run: ProductRun, family: int, only: set[CellKey] | None = None
) -> list[CellResult]:
    """Each arm's ten cells (P11), or in the holdout only the cells in ``only`` (P14)."""
    results = []
    for arm in ARMS:
        grouped: dict[str, list[Trade]] = defaultdict(list)
        for trade in run.trades[arm]:
            for cell in cells_of(trade):
                grouped[cell].append(trade)
        for cell in CELLS:
            if only is None or (arm, run.product, cell) in only:
                results.append(cell_result(arm, run.product, cell, grouped[cell], family))
    return results


def slot_statistic(values: np.ndarray, slots: np.ndarray) -> float:
    """``sum over slots of n_s * (mean_s - mean) ** 2`` (P12)."""
    counts = np.bincount(slots, minlength=SLOTS)
    sums = np.bincount(slots, weights=values, minlength=SLOTS)
    held = counts > 0
    means = sums[held] / counts[held]
    return float(np.sum(counts[held] * (means - values.mean()) ** 2))


def permutation_p(values: np.ndarray, slots: np.ndarray, sessions: np.ndarray) -> float:
    """P12's p: net R shuffled within each session date, 19,999 times, from a fresh generator."""
    order = np.argsort(sessions, kind="stable")
    values, slots, sessions = values[order], slots[order], sessions[order]
    observed = slot_statistic(values, slots)
    rng = np.random.default_rng(SEED)
    reached = 0
    for _ in range(PERMUTATIONS):
        shuffled = values[np.lexsort((rng.random(len(values)), sessions))]
        if slot_statistic(shuffled, slots) >= observed - 1e-12:
            reached += 1
    return (1 + reached) / (PERMUTATIONS + 1)


def slot_test(arm: str, product: str, trades: list[Trade], family: int) -> SlotTest:
    values = np.array([t.net for t in trades])
    slots = np.array([t.slot for t in trades])
    sessions = np.array([t.day.toordinal() for t in trades])
    p = permutation_p(values, slots, sessions)
    return SlotTest(arm, product, len(trades), p, p <= ALPHA / family, trades)


def slot_rows(trades: list[Trade]) -> list[list[str]]:
    """After a pass, each slot: its count, and G, mean net R and t0 from 30 trades up (P12)."""
    grouped: dict[int, list[Trade]] = defaultdict(list)
    for trade in trades:
        grouped[trade.slot].append(trade)
    rows = []
    for slot, members in sorted(grouped.items()):
        if len(members) < MIN_SLOT_ROWS:
            rows.append([str(slot), str(len(members)), "-", "-", "-", "not tested"])
            continue
        stats = cell_stats(_rows(members))
        t0 = cr1(stats.z0, stats.sessions)
        rows.append(
            [str(slot), str(stats.n), str(stats.sessions), _num(stats.e_net), _num(t0, 2), "candidate"]
        )
    return rows


def session_wins(trades: list[Trade]) -> list[bool]:
    """Each session with trades, in date order: True when its mean net R is above zero (P13)."""
    by_day: dict[date, list[float]] = defaultdict(list)
    for trade in trades:
        by_day[trade.day].append(trade.net)
    return [fmean(by_day[day]) > 0 for day in sorted(by_day)]


def runs_summary(wins: list[bool]) -> Runs:
    """Wald-Wolfowitz runs of a win and loss sequence; ``z`` is None when its variance is zero."""
    n, n1 = len(wins), sum(wins)
    n2 = n - n1
    runs = longest_win = longest_loss = streak = 0
    for i, win in enumerate(wins):
        streak = streak + 1 if i and win == wins[i - 1] else 1
        if streak == 1:
            runs += 1
        if win:
            longest_win = max(longest_win, streak)
        else:
            longest_loss = max(longest_loss, streak)
    variance = 2 * n1 * n2 * (2 * n1 * n2 - n) / (n * n * (n - 1)) if n1 and n2 else 0.0
    z = (runs - 2 * n1 * n2 / n - 1) / sqrt(variance) if variance > 0 else None
    return Runs(n, n1, runs, longest_win, longest_loss, z)


def chance_expectation(eligible_cells: int, tests_run: int, family: int) -> float:
    """False passes expected by chance alone at the Bonferroni level (P11)."""
    return (eligible_cells + tests_run) * ALPHA / family


def discovery_refusal(discovery_done: bool, dirty: list[str]) -> str | None:
    """Why the discovery half may not be scored now, or None."""
    if discovery_done:
        return "discovery spent"
    if dirty:
        return "code uncommitted"
    return None


def holdout_refusal(
    committed: bool, changed: list[str], holdout_done: bool, passed: set[CellKey]
) -> str | None:
    """Why the holdout may not be scored now, or None (P14)."""
    if not committed:
        return "discovery uncommitted"
    if changed:
        return "code changed"
    if holdout_done:
        return "holdout spent"
    if not passed:
        return "nothing passed"
    return None


def _num(value: float | None, places: int = 3) -> str:
    return "-" if value is None else f"{value:.{places}f}"


def _yes(flag: bool) -> str:
    return "yes" if flag else "no"


def cells_csv(half: str, results: list[CellResult]) -> str:
    """One row per cell, with every number the pass rule read."""
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(CSV_FIELDS)
    for r in results:
        s = r.stats
        numbers = [None] * 6 if s is None else [s.win_rate, s.e_gross, s.e_net, s.e_ctrl, r.t0, r.tc]
        writer.writerow(
            [half, r.arm, r.product, r.cell, 0 if s is None else s.n, 0 if s is None else s.sessions]
            + [_num(value, 6) for value in numbers]
            + [_num(r.bar, 6), _yes(s is not None and eligible(s)), _yes(r.passed)]
        )
    return out.getvalue()


def passed_cells(text: str) -> set[CellKey]:
    return {
        (row["arm"], row["product"], row["cell"])
        for row in csv.DictReader(io.StringIO(text))
        if row["passed"] == "yes"
    }


def _cell_row(r: CellResult) -> list[str]:
    s = r.stats
    if s is None:
        return [r.arm, r.product, r.cell, "0", "0", *["-"] * 7, "no"]
    return [
        r.arm,
        r.product,
        r.cell,
        str(s.n),
        str(s.sessions),
        _num(s.win_rate, 2),
        _num(s.e_gross),
        _num(s.e_net),
        _num(s.e_ctrl),
        _num(r.t0, 2),
        _num(r.tc, 2),
        _num(r.bar, 2),
        _yes(r.passed),
    ]


def _drops(counter: Counter[str]) -> str:
    return ", ".join(f"{why} {count}" for why, count in sorted(counter.items()) if count) or "none"


def _runs_row(product: str, arm: str, trades: list[Trade]) -> list[str]:
    r = runs_summary(session_wins(trades))
    counts = (r.sessions, r.wins, r.runs, r.longest_win, r.longest_loss)
    return [arm, product, *(str(count) for count in counts), _num(r.z, 2)]


def render_section(
    half: str,
    head: str,
    family: int,
    runs: list[ProductRun],
    results: list[CellResult],
    tests: list[SlotTest],
) -> str:
    """The results file's section for one half (deliverables 7 and 8)."""
    eligible_cells = sum(r.stats is not None and eligible(r.stats) for r in results)
    passed = sum(r.passed for r in results)
    expected = chance_expectation(eligible_cells, len(tests), family)
    trades = [
        [run.product, str(run.sessions), arm, str(len(run.trades[arm])), _drops(run.drops[arm])]
        for run in runs
        for arm in ARMS
    ]
    lines = [
        f"## {half.capitalize()}",
        "",
        f"Code at `{head}`, bars written by {DATA_AS_OF.isoformat()}, family {family}, level "
        f"{ALPHA / family:.6f}. Eligible cells {eligible_cells}, permutation tests {len(tests)}, "
        f"cells passed {passed}, false passes expected by chance {expected:.3f}.",
        "",
        table(trades, ["product", "sessions", "arm", "trades", "dropped"]),
        "",
        table([_cell_row(r) for r in results], CELL_HEADERS),
    ]
    if half == "discovery":
        test_rows = [[t.arm, t.product, str(t.n), f"{t.p:.5f}", _yes(t.passed)] for t in tests]
        lines += ["", table(test_rows, TEST_HEADERS)]
        for test in tests:
            if test.passed:
                slots = table(slot_rows(test.trades), SLOT_HEADERS)
                lines += ["", f"Slots of {test.arm} on {test.product}:", "", slots]
        runs_rows = [_runs_row(run.product, arm, run.trades[arm]) for run in runs for arm in ARMS]
        lines += ["", table(runs_rows, RUNS_HEADERS)]
        if not passed:
            lines += ["", "No cell passed discovery, so the holdout stays unspent (P14)."]
    return "\n".join(lines) + "\n"


def screen(
    half: str, runs: list[ProductRun], only: set[CellKey] | None, head: str
) -> tuple[str, str]:
    """The results section and the cell CSV of one half."""
    family = family_of(only)
    results = [result for run in runs for result in product_cells(run, family, only)]
    tests = []
    if half == "discovery":
        by_product = {run.product: run for run in runs}
        tests = [
            slot_test(r.arm, r.product, by_product[r.product].trades[r.arm], family)
            for r in results
            if r.cell == "ALL" and r.stats is not None and eligible(r.stats)
        ]
    return render_section(half, head, family, runs, results, tests), cells_csv(half, results)


def git_lines(*args: str) -> list[str]:
    """The output lines of one read-only git command."""
    result = subprocess.run(
        ["git", *args],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=True,
    )
    return result.stdout.splitlines()


def holdout_gate() -> tuple[str | None, set[CellKey]]:
    """The holdout's refusal: code changed since the head the discovery ran at, from git (P14)."""
    outputs = [RESULTS, CELLS_CSV["discovery"]]
    tracked = git_lines("ls-files", "--", *outputs)
    committed = len(tracked) == len(outputs) and not git_lines("status", "--porcelain", "--", *outputs)
    changed = git_lines("status", "--porcelain", "--", *CODE)
    passed: set[CellKey] = set()
    if committed:
        ran_at = RAN_AT.search((ROOT_DIR / RESULTS).read_text(encoding="utf-8"))[1]
        changed += git_lines("diff", "--name-only", ran_at, "HEAD", "--", *CODE)
        passed = passed_cells((ROOT_DIR / CELLS_CSV["discovery"]).read_text(encoding="utf-8"))
    holdout_done = (ROOT_DIR / CELLS_CSV["holdout"]).exists()
    return holdout_refusal(committed, changed, holdout_done, passed), passed


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Score the first edge screen on one half.")
    parser.add_argument("--half", choices=HALVES, required=True)
    half = parser.parse_args(argv).half
    only: set[CellKey] | None = None
    if half == "discovery":
        done = (ROOT_DIR / CELLS_CSV["discovery"]).exists()
        refusal = discovery_refusal(done, git_lines("status", "--porcelain", "--", *CODE))
    else:
        refusal, only = holdout_gate()
    if refusal is not None:
        raise SystemExit(f"refused: {refusal} (P14)")
    runs = []
    for product in PRODUCTS:
        bars = parse_bars(run_psql(pull_sql(product)))
        admitted = admitted_sessions(bars, product)
        check_admitted(product, admitted)
        runs.append(score_sessions(product, bars, admitted, half))
    section, cells = screen(half, runs, only, git_lines("rev-parse", "HEAD")[0])
    results = ROOT_DIR / RESULTS
    section = "\n" + section if results.exists() else TITLE + section
    with results.open("a", encoding="utf-8", newline="\n") as out:
        out.write(section)
    (ROOT_DIR / CELLS_CSV[half]).write_text(cells, encoding="utf-8", newline="\n")
    print(section)


if __name__ == "__main__":
    main()

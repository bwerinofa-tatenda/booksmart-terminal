"""Does the lean of the large prints predict the next hour of price?

Read-only, and it reads no database: two CSV dumps go in and a report comes out.

    prints: ts, instrument, threshold_contracts, trade_volume, side, price, trade_id
    bars:   instrument, timestamp, high, low, close

The rules M1 to M10 are in ``tasks/large-trades-study-2026-10-07.md``.
"""

from __future__ import annotations

import argparse
import csv
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from math import sqrt
from pathlib import Path
from statistics import fmean

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

import numpy as np  # noqa: E402

from booksmart.ai.mech_dimensions import classify_large_trades  # noqa: E402
from booksmart.core.active_instrument import contract_symbol  # noqa: E402
from booksmart.core.types import Side  # noqa: E402
from booksmart.indicators.concentration import ConcentrationConfig  # noqa: E402
from booksmart.indicators.large_trades.study import build_study, read_study  # noqa: E402
from booksmart.indicators.large_trades.types import LargeTradeAlert  # noqa: E402
from booksmart.indicators.liquidity.session_references import (  # noqa: E402
    day_bounds,
    trading_day,
)
from booksmart.products.base import MarketHoursSpec  # noqa: E402
from booksmart.products.registry import get_product  # noqa: E402
from booksmart.research.episode_outcomes import Bar, forward_window, t3_distance  # noqa: E402
from scripts.failed_auction_census import bucket, slot  # noqa: E402
from scripts.first_screen import cr1, pass_bar, permutation_p  # noqa: E402
from scripts.replay_ledger import parse_stamp, product_of  # noqa: E402
from scripts.score_episode_outcomes import table  # noqa: E402
from scripts.score_state_expectancy import (  # noqa: E402
    HOLDOUT_MIN_Z,
    MIN_ROWS,
    MIN_SESSIONS,
    assign_halves,
    is_excluded,
    session_date,
    z_stat,
)

FLOORS = {"ES": 25, "NQ": 15, "GC": 20}
GRID_MINUTES = 30
HORIZON = timedelta(minutes=60)
SHORT_HORIZONS = (15, 30)
RETENTION = timedelta(hours=24)
MIN_PRINTS = (2, 3, 5)
LEAN_SHARES = (0.20, 0.33, 0.50)
FALLBACK = (3, 0.33)
BUCKETS = ("overnight", "cash_open", "midday", "cash_close", "after_close")
WEEKDAYS = ("Mon", "Tue", "Wed", "Thu", "Fri")
TIMING_FAMILY = len(BUCKETS) + len(WEEKDAYS)
SLOT_MIN_ROWS = 20
SLOT_ALPHA = 0.05
COMPARISONS = 24
SIGN = {"LONG": 1, "SHORT": -1, "BUY": 1, "SELL": -1}
HALF_NAME = {"D": "discovery", "H": "holdout"}

Cell = tuple[int, float]


@dataclass(frozen=True)
class Read:
    """One read time of one contract: the study as built there and the price after it."""

    instrument: str
    product: str
    at: datetime
    session: date
    study: dict
    change: float
    short_changes: tuple[float | None, ...]


@dataclass(frozen=True)
class Scored:
    """One read under one pair of thresholds."""

    read: Read
    state: str
    sign: int
    votes: bool
    out_of_profit: bool
    outcome: float


@dataclass(frozen=True)
class Stats:
    n: int
    sessions: int
    mean: float
    win_rate: float
    z: float


# ---------------------------------------------------------------- loading


def prints_from(
    rows: Iterable[dict[str, str]],
) -> tuple[dict[str, list[LargeTradeAlert]], Counter[str]]:
    """Prints at the product's current floor, by contract, oldest first."""
    prints: dict[str, list[LargeTradeAlert]] = defaultdict(list)
    dropped: Counter[str] = Counter()
    for row in rows:
        instrument = contract_symbol(row["instrument"])
        floor = FLOORS.get(product_of(instrument))
        if floor is None:
            dropped["unknown product"] += 1
        elif int(row["threshold_contracts"]) != floor:
            dropped["another floor"] += 1
        else:
            prints[instrument].append(
                LargeTradeAlert(
                    instrument=instrument,
                    alert_timestamp=parse_stamp(row["ts"]),
                    threshold_contracts=floor,
                    trade_volume=int(row["trade_volume"]),
                    side=Side(row["side"]),
                    price=float(row["price"]),
                    trade_id=row["trade_id"],
                )
            )
    for series in prints.values():
        series.sort(key=lambda p: p.alert_timestamp)
    return dict(prints), dropped


def bars_from(rows: Iterable[dict[str, str]]) -> dict[str, list[Bar]]:
    bars: dict[str, list[Bar]] = defaultdict(list)
    for row in rows:
        bars[contract_symbol(row["instrument"])].append(
            Bar(
                at=parse_stamp(row["timestamp"]),
                high=float(row["high"]),
                low=float(row["low"]),
                close=float(row["close"]),
            )
        )
    for series in bars.values():
        series.sort(key=lambda bar: bar.at)
    return dict(bars)


# ---------------------------------------------------------------- reads


def read_times(first: datetime, last: datetime) -> list[datetime]:
    """The half hours from the first print to the last, both ends inside.

    The exchange clock is a whole number of hours from UTC, so its half hours
    are UTC's.
    """
    step = timedelta(minutes=GRID_MINUTES)
    start = first.astimezone(timezone.utc).replace(second=0, microsecond=0)
    start -= timedelta(minutes=start.minute % GRID_MINUTES)
    if start < first:
        start += step
    times = []
    while start <= last:
        times.append(start)
        start += step
    return times


def _change_by(window: Sequence[Bar], until: datetime, reference: float) -> float | None:
    held = [bar for bar in window if bar.at <= until]
    return held[-1].close - reference if held else None


def reads_for(
    instrument: str,
    prints: Sequence[LargeTradeAlert],
    series: list[Bar],
    hours: MarketHoursSpec,
    *,
    burst_gap_seconds: float,
) -> tuple[list[Read], Counter[str]]:
    """M1 and M2's input: a study and a 60-minute change at each usable read time."""
    product = product_of(instrument)
    stamps = [bar.at for bar in series]
    print_stamps = [p.alert_timestamp for p in prints]
    reads: list[Read] = []
    dropped: Counter[str] = Counter()
    for at in read_times(print_stamps[0], print_stamps[-1]):
        if is_excluded(instrument, at):
            dropped["dying contract"] += 1
            continue
        prior = bisect_right(stamps, at) - 1
        if prior < 0 or stamps[prior] != at:
            open_now = hours.is_open(at)
            dropped["market open, no bar" if open_now else "market closed, no bar"] += 1
            continue
        reference, window, complete = forward_window(series, stamps, at, HORIZON, hours=hours)
        if reference is None or not complete or not window:
            dropped["forward hour not covered"] += 1
            continue
        held = prints[bisect_right(print_stamps, at - RETENTION) : bisect_right(print_stamps, at)]
        study = build_study(
            held,
            now=at,
            session_start=day_bounds(trading_day(at))[0],
            last_price=reference,
            floor=FLOORS[product],
            min_prints=FALLBACK[0],
            lean_share=FALLBACK[1],
            burst_gap_seconds=burst_gap_seconds,
        )
        reads.append(
            Read(
                instrument=instrument,
                product=product,
                at=at,
                session=session_date(at),
                study=study,
                change=window[-1].close - reference,
                short_changes=tuple(
                    _change_by(window, at + timedelta(minutes=m), reference)
                    for m in SHORT_HORIZONS
                ),
            )
        )
    return reads, dropped


# ---------------------------------------------------------------- scoring


def drift_of(reads: Sequence[Read], halves: dict[date, str]) -> dict[tuple[str, str], float]:
    """M3's drift: the mean 60-minute change of every read of a product in a half."""
    changes: dict[tuple[str, str], list[float]] = defaultdict(list)
    for read in reads:
        changes[(read.product, halves[read.session])].append(read.change)
    return {key: fmean(values) for key, values in changes.items()}


def score(
    reads: Sequence[Read],
    halves: dict[date, str],
    drift: dict[tuple[str, str], float],
    cell: Cell,
) -> list[Scored]:
    """Every read that leans under ``cell``, scored on the lean's side (M2, M3, M8)."""
    min_prints, lean_share = cell
    scored: list[Scored] = []
    for read in reads:
        study = {**read.study, "min_prints": min_prints, "lean_share": lean_share}
        finding = classify_large_trades({"large_trades": {"study": study}}, None, read.at)
        lean = read_study(study)
        if lean.side is None:
            continue
        sign = SIGN[lean.side]
        votes = finding.bias in ("LONG", "SHORT")
        if votes and SIGN[finding.bias] != sign:
            raise SystemExit(f"the vote and the lean disagree at {read.instrument} {read.at}")
        moved = read.change - drift[(read.product, halves[read.session])]
        scored.append(
            Scored(
                read=read,
                state=finding.state,
                sign=sign,
                votes=votes,
                out_of_profit=lean.enough and lean.in_profit is False,
                outcome=sign * moved / t3_distance(read.product),
            )
        )
    return scored


def stats_of(rows: Sequence[Scored]) -> Stats | None:
    if not rows:
        return None
    values = [row.outcome for row in rows]
    sessions = [row.read.session for row in rows]
    return Stats(
        n=len(rows),
        sessions=len(set(sessions)),
        mean=fmean(values),
        win_rate=sum(1 for v in values if v > 0) / len(values),
        z=z_stat(values, sessions),
    )


def eligible(stats: Stats | None) -> bool:
    return stats is not None and stats.n >= MIN_ROWS and stats.sessions >= MIN_SESSIONS


def select(discovery: dict[Cell, Stats | None]) -> Cell | None:
    """M6: the eligible cell with the highest clustered z in the discovery half."""
    held = [(stats.z, cell) for cell, stats in discovery.items() if eligible(stats)]
    return max(held)[1] if held else None


def verdict(stats: Stats | None) -> str:
    """M7's reading of the selected cell's holdout."""
    if stats is None or not eligible(stats):
        return "not testable"
    if stats.z <= -HOLDOUT_MIN_Z:
        return "wrong way"
    if stats.mean > 0 and stats.z >= HOLDOUT_MIN_Z:
        return "pass"
    return "no edge"


def runs_test(signs: Sequence[int]) -> tuple[int, float, float] | None:
    """Wald-Wolfowitz: the runs seen, the runs expected, and z. None with one sign only."""
    signs = [s for s in signs if s != 0]
    up = sum(1 for s in signs if s > 0)
    down = len(signs) - up
    if not up or not down:
        return None
    total = up + down
    runs = 1 + sum(1 for a, b in zip(signs, signs[1:], strict=False) if a != b)
    expected = 2 * up * down / total + 1
    variance = 2 * up * down * (2 * up * down - total) / (total * total * (total - 1))
    return runs, expected, (runs - expected) / sqrt(variance) if variance > 0 else 0.0


def session_means(rows: Sequence[Scored]) -> list[tuple[date, float, int]]:
    grouped: dict[date, list[float]] = defaultdict(list)
    for row in rows:
        grouped[row.read.session].append(row.outcome)
    return [(day, fmean(values), len(values)) for day, values in sorted(grouped.items())]


# ---------------------------------------------------------------- report


def _num(value: float | None, places: int = 3) -> str:
    return "-" if value is None else f"{value:+.{places}f}"


def _stats_cells(stats: Stats | None) -> list[str]:
    if stats is None:
        return ["0", "0", "-", "-", "-"]
    return [
        str(stats.n),
        str(stats.sessions),
        _num(stats.mean),
        f"{stats.win_rate:.1%}",
        _num(stats.z, 2),
    ]


STAT_HEADERS = ["n", "sessions", "mean (T3)", "wins", "z"]


def _timing_rows(rows: Sequence[Scored], hours: dict[str, MarketHoursSpec]) -> list[list[str]]:
    grouped: dict[str, list[Scored]] = defaultdict(list)
    for row in rows:
        grouped[bucket(row.read.at, hours[row.read.product])].append(row)
        grouped[WEEKDAYS[row.read.session.weekday()]].append(row)
    out = []
    for name in (*BUCKETS, *WEEKDAYS):
        stats = stats_of(grouped.get(name, []))
        if not eligible(stats):
            out.append([name, *_stats_cells(stats), "-", "-", "not tested"])
            continue
        t = cr1(stats.z, stats.sessions)
        bar = pass_bar(stats.sessions, TIMING_FAMILY)
        reading = "candidate" if stats.mean > 0 and t >= bar else "no"
        out.append([name, *_stats_cells(stats), _num(t, 2), f"{bar:.2f}", reading])
    return out


def _slot_section(rows: Sequence[Scored], hours: dict[str, MarketHoursSpec]) -> list[str]:
    if len({row.read.session for row in rows}) < 2:
        return ["Slot test: not run, fewer than two sessions."]
    slots = np.array([slot(row.read.at, hours[row.read.product].tz) for row in rows])
    values = np.array([row.outcome for row in rows])
    sessions = np.array([row.read.session.toordinal() for row in rows])
    p = permutation_p(values, slots, sessions)
    lines = [f"Slot test, the 46 half hours as one question: p = {p:.4f} over {len(rows)} rows."]
    counts = Counter(int(s) for s in slots)
    if p >= SLOT_ALPHA:
        lines.append(
            "It doesn't pass, so no single slot is read. "
            f"Slots with at least {SLOT_MIN_ROWS} rows: "
            f"{sum(1 for n in counts.values() if n >= SLOT_MIN_ROWS)} of {len(counts)}."
        )
        return lines
    body = []
    for index in sorted(counts):
        members = [row for row, s in zip(rows, slots, strict=True) if s == index]
        tested = len(members) >= SLOT_MIN_ROWS
        cells = _stats_cells(stats_of(members)) if tested else [str(len(members)), "-", "-", "-", "-"]
        body.append([str(index), *cells, "read" if tested else "not tested"])
    lines.append(table(body, ["slot", *STAT_HEADERS, "reading"]))
    return lines


def report(
    reads: Sequence[Read],
    dropped: Counter[str],
    hours: dict[str, MarketHoursSpec],
) -> tuple[str, Cell, str]:
    """The report, the pair the defaults take, and M7's verdict."""
    halves = assign_halves(read.session for read in reads)
    drift = drift_of(reads, halves)
    cells = [(m, s) for m in MIN_PRINTS for s in LEAN_SHARES]
    scored = {cell: score(reads, halves, drift, cell) for cell in cells}

    def half_of(cell: Cell, half: str, *, voting: bool = True) -> list[Scored]:
        return [
            row
            for row in scored[cell]
            if halves[row.read.session] == half
            and (row.votes if voting else row.out_of_profit)
        ]

    discovery = {cell: stats_of(half_of(cell, "D")) for cell in cells}
    selected = select(discovery)
    holdout = stats_of(half_of(selected, "H")) if selected else None
    reading = verdict(holdout) if selected else "not testable"
    defaults = selected if reading == "pass" and selected else FALLBACK
    subject = selected or FALLBACK

    out = ["### Rows", ""]
    by_product = Counter(read.product for read in reads)
    by_half = Counter(halves[read.session] for read in reads)
    out.append(
        f"{len(reads)} reads ("
        + ", ".join(f"{product} {by_product[product]}" for product in sorted(by_product))
        + f") over {len(halves)} session dates, from {min(r.at for r in reads):%Y-%m-%d} to "
        f"{max(r.at for r in reads):%Y-%m-%d}; discovery {by_half['D']}, holdout {by_half['H']}."
    )
    out.append(
        "Dropped: " + (", ".join(f"{why} {n}" for why, n in sorted(dropped.items())) or "none") + "."
    )
    out.append(
        "Drift (mean 60-minute change in points): "
        + ", ".join(
            f"{product} {HALF_NAME[half]} {value:+.3f}"
            for (product, half), value in sorted(drift.items())
        )
        + "."
    )

    out += ["", "### The nine cells, voting rows, discovery half (M4, M6)", ""]
    out.append(
        table(
            [
                [
                    str(cell[0]),
                    f"{cell[1]:.2f}",
                    *_stats_cells(discovery[cell]),
                    "yes" if eligible(discovery[cell]) else "no",
                    "selected" if cell == selected else "",
                ]
                for cell in cells
            ],
            ["min prints", "lean share", *STAT_HEADERS, "eligible", ""],
        )
    )

    out += ["", "### The holdout (M6, M7)", ""]
    if selected is None:
        out.append("No cell is eligible in the discovery half, so there is nothing to hold out.")
    else:
        out.append(
            table(
                [[str(selected[0]), f"{selected[1]:.2f}", *_stats_cells(holdout), reading]],
                ["min prints", "lean share", *STAT_HEADERS, "verdict"],
            )
        )
    if reading == "pass":
        out.append(f"The selected cell passes. The defaults are {defaults[0]} and {defaults[1]}.")
    elif reading == "wrong way":
        out.append("The vote points the wrong way in the holdout. The branch isn't merged (M7).")
    else:
        out.append(
            "The vote has no measured edge. "
            f"The defaults are the pair named beforehand, {FALLBACK[0]} and {FALLBACK[1]}."
        )

    out += ["", f"### The other horizons for {subject[0]} and {subject[1]}, reported only (M3)", ""]
    horizon_rows = []
    for half in ("D", "H"):
        rows = half_of(subject, half)
        for index, minutes in enumerate(SHORT_HORIZONS):
            moves = [
                row.sign * row.read.short_changes[index] / t3_distance(row.read.product)
                for row in rows
                if row.read.short_changes[index] is not None
            ]
            horizon_rows.append(
                [
                    HALF_NAME[half],
                    f"{minutes} min",
                    str(len(moves)),
                    _num(fmean(moves)) if moves else "-",
                    f"{sum(1 for m in moves if m > 0) / len(moves):.1%}" if moves else "-",
                ]
            )
    out.append(table(horizon_rows, ["half", "horizon", "n", "mean (T3, no drift)", "wins"]))

    out += ["", f"### The profit gate for {subject[0]} and {subject[1]} (M8)", ""]
    out.append(
        table(
            [
                [HALF_NAME[half], arm, *_stats_cells(stats_of(half_of(subject, half, voting=voting)))]
                for half in ("D", "H")
                for arm, voting in (("in profit, votes", True), ("out of profit, no vote", False))
            ],
            ["half", "arm", *STAT_HEADERS],
        )
    )

    voting = [row for row in scored[subject] if row.votes]
    out += ["", f"### Timing for {subject[0]} and {subject[1]}, voting rows of both halves (M9)", ""]
    out.append(table(_timing_rows(voting, hours), ["cell", *STAT_HEADERS, "t", "bar", "reading"]))
    out.append("")
    out += _slot_section(voting, hours) if voting else ["Slot test: no voting rows."]
    means = session_means(voting)
    runs = runs_test([1 if mean > 0 else -1 if mean < 0 else 0 for _, mean, _ in means])
    out.append("")
    out.append(
        "Per-session mean in date order: "
        + (" ".join(f"{mean:+.2f}" for _, mean, _ in means) or "none")
        + "."
    )
    out.append(
        "Runs test on its sign: one sign only, not run."
        if runs is None
        else f"Runs test on its sign: {runs[0]} runs against {runs[1]:.1f} expected, z = {runs[2]:+.2f}."
    )

    out += ["", "### Comparisons (M10)", ""]
    out.append(
        f"{COMPARISONS} comparisons. At 0.05 each, about {COMPARISONS * 0.05:.1f} of them pass by "
        "chance alone."
    )
    return "\n".join(out), defaults, reading


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--prints", type=Path, required=True)
    parser.add_argument("--bars", type=Path, required=True)
    args = parser.parse_args()

    prints, dropped = prints_from(_rows(args.prints))
    bars = bars_from(_rows(args.bars))
    hours = {product: get_product(product).market_hours for product in FLOORS}
    gap = ConcentrationConfig().burst_timeout_seconds
    reads: list[Read] = []
    for instrument, series in sorted(prints.items()):
        if instrument not in bars:
            dropped[f"no bars for {instrument}"] += len(series)
            continue
        found, lost = reads_for(
            instrument, series, bars[instrument], hours[product_of(instrument)], burst_gap_seconds=gap
        )
        reads += found
        dropped += lost
    if not reads:
        raise SystemExit("no usable read time")
    text, defaults, reading = report(reads, dropped, hours)
    print(text)
    print(f"\ndefaults: study_min_prints={defaults[0]} study_lean_share={defaults[1]} ({reading})")


if __name__ == "__main__":
    main()

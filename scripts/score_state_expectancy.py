"""Score what a bracket trade on each specialist state earns, in R after costs. Reads only.

Every non-degraded finding becomes a bracket over 16 stop, target and horizon
geometries, scored against the same trade at the five-minute grid minutes within
an hour of it. Alternate session dates form a discovery half and a holdout half.
The definitions and the promotion rule are the CONTRACT in
``tasks/edge-screen-round-two-2026-09-23.md``. Run from the host, on ``main``:

    python scripts/score_state_expectancy.py
    python scripts/score_state_expectancy.py --csv tasks/state-expectancy-cells.csv
"""

from __future__ import annotations

import argparse
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import date, datetime, timedelta, timezone
from math import sqrt
from pathlib import Path
from statistics import fmean
from typing import NamedTuple

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

from scipy.stats import t as student_t  # noqa: E402

from booksmart.products.base import MarketHoursSpec  # noqa: E402
from booksmart.products.registry import get_product_for_symbol  # noqa: E402
from booksmart.research.episode_outcomes import Bar, forward_window, t3_distance  # noqa: E402
from booksmart.research.signal_outcomes import TargetVerdict, score_constructed  # noqa: E402
from booksmart.signals.construction import LOCKED_PRODUCT_PARAMS  # noqa: E402
from scripts.replay_ledger import load_bars, parse_stamp, product_of, query  # noqa: E402
from scripts.score_dimension_states import (  # noqa: E402
    FINDINGS_SQL,
    StateObservation,
    observations_from,
)
from scripts.score_episode_outcomes import table  # noqa: E402

S_GRID = (0.33, 0.67)
K_GRID = (0.5, 1.0, 2.0, 3.0)
H_GRID = (60, 240)
COST_TICKS = 2
MIN_ROWS = 30
MIN_SESSIONS = 5
DISCOVERY_MIN_E = 0.10
DISCOVERY_MIN_Z = 2.0
HOLDOUT_MIN_Z = 1.65
EXCLUDED_KEYS = ("ESU6", "NQU6")
EXCLUDED_FROM = datetime(2026, 9, 14, tzinfo=timezone.utc)
NEIGHBOURHOOD = timedelta(minutes=60)
GRID_STEP_MIN = 5
MOMENTUM_LOOKBACK = timedelta(minutes=60)
MOMENTUM_MAX_AGE = timedelta(minutes=120)
SESSION_SHIFT = timedelta(hours=2)
# The earliest grid minute's momentum reaches back 60 + 120 minutes.
BAR_LEAD = timedelta(hours=3)
DIRECTIONAL_RULES = ("WITH", "FADE")
NEUTRAL_RULES = ("MOMENTUM", "REVERSION")
SIDES = ("LONG", "SHORT")
OPPOSITE = {"LONG": "SHORT", "SHORT": "LONG"}
POOLED = "*"
ALL = "ALL"


@dataclass(frozen=True, order=True)
class Geometry:
    stop_t3: float
    k: float
    horizon_min: int


GEOMETRIES = tuple(Geometry(s, k, h) for s in S_GRID for k in K_GRID for h in H_GRID)


class Outcome(NamedTuple):
    kind: str
    gross_r: float


class TradeResult(NamedTuple):
    kind: str
    gross_r: float
    net_r: float


@dataclass(frozen=True)
class CellRow:
    session: date
    kind: str
    gross_r: float
    net_r: float
    control_r: float


@dataclass(frozen=True)
class CellStats:
    n: int
    sessions: int
    win_rate: float
    avg_win: float | None
    avg_loss: float | None
    e_gross: float
    e_net: float
    e_ctrl: float
    z0: float
    zc: float
    ambiguous: int


Condition = tuple[str, str, str, str]
CellKey = tuple[str, Condition, str, Geometry]


@dataclass(frozen=True)
class Scored:
    specialist: str
    state: str
    bias_class: str
    product: str
    rule: str
    geometry: Geometry
    row: CellRow


@dataclass(frozen=True)
class Choice:
    condition: Condition
    rule: str
    geometry: Geometry
    stats: CellStats
    passed: bool


_KIND = {
    TargetVerdict.HIT_BEFORE_STOP: "TARGET",
    TargetVerdict.STOP_FIRST: "STOP",
    TargetVerdict.AMBIGUOUS: "AMBIGUOUS",
    TargetVerdict.NEITHER: "TIMEOUT",
}


def bracket_outcome(
    side: str,
    entry: float,
    stop_points: float,
    k: float,
    window: list[Bar],
    complete: bool,
) -> Outcome | None:
    """Race a ``k``-to-1 bracket over ``window``; ``None`` when it is unscorable."""
    sign = 1.0 if side == "LONG" else -1.0
    stop = entry - sign * stop_points
    target = entry + sign * k * stop_points
    verdict = score_constructed(
        side, entry, stop, [target], window, window_complete=complete
    ).targets[0]
    if verdict is TargetVerdict.UNSCORABLE:
        return None
    kind = _KIND[verdict]
    if kind == "TARGET":
        return Outcome(kind, float(k))
    if kind == "TIMEOUT":
        last = max(window, key=lambda bar: bar.at)
        return Outcome(kind, sign * (last.close - entry) / stop_points)
    return Outcome(kind, -1.0)


def cost_r(product: str, stop_t3: float) -> float:
    """Round-trip cost in R of a stop ``stop_t3`` T3 distances wide."""
    tick = LOCKED_PRODUCT_PARAMS[product]["tick"]
    return COST_TICKS * tick / (stop_t3 * t3_distance(product))


def trade_net(
    product: str,
    side: str,
    entry: float,
    window: list[Bar],
    complete: bool,
    geometry: Geometry,
) -> TradeResult | None:
    stop_points = geometry.stop_t3 * t3_distance(product)
    outcome = bracket_outcome(side, entry, stop_points, geometry.k, window, complete)
    if outcome is None:
        return None
    net = outcome.gross_r - cost_r(product, geometry.stop_t3)
    return TradeResult(outcome.kind, outcome.gross_r, net)


def momentum_side(series: list[Bar], stamps: list[datetime], at: datetime) -> str | None:
    """The sign of the close at ``at`` minus the close an hour before it.

    ``None`` when either close is missing or the earlier bar is over two hours old.
    """
    ref = bisect_right(stamps, at) - 1
    back = bisect_right(stamps, at - MOMENTUM_LOOKBACK) - 1
    if ref < 0 or back < 0 or stamps[back] < at - MOMENTUM_MAX_AGE:
        return None
    move = series[ref].close - series[back].close
    if move > 0:
        return "LONG"
    if move < 0:
        return "SHORT"
    return "FLAT"


def rule_side(rule: str, bias: str, momentum: str | None) -> str:
    if rule in DIRECTIONAL_RULES:
        if bias not in SIDES:
            raise ValueError(f"{rule} needs a LONG or SHORT bias, got {bias!r}")
        return bias if rule == "WITH" else OPPOSITE[bias]
    if rule in NEUTRAL_RULES:
        if momentum not in SIDES:
            raise ValueError(f"{rule} needs a LONG or SHORT momentum, got {momentum!r}")
        return momentum if rule == "MOMENTUM" else OPPOSITE[momentum]
    raise ValueError(f"unknown side rule {rule!r}")


def session_date(at: datetime) -> date:
    """The CME session a stamp belongs to: 22:00 UTC opens the next date."""
    return (at.astimezone(timezone.utc) + SESSION_SHIFT).date()


def assign_halves(dates: Iterable[date]) -> dict[date, str]:
    """Sorted session dates alternate: discovery ``D`` first, then holdout ``H``."""
    return {d: "D" if i % 2 == 0 else "H" for i, d in enumerate(sorted(set(dates)))}


def is_excluded(key: str, at: datetime) -> bool:
    return key in EXCLUDED_KEYS and at >= EXCLUDED_FROM


def findings_from(
    rows: Iterable[dict[str, str]],
) -> tuple[list[StateObservation], Counter[str]]:
    observations, dropped = observations_from(rows)
    kept: list[StateObservation] = []
    for observation in observations:
        if is_excluded(observation.instrument, observation.resolved_at):
            dropped["dying contract"] += 1
        else:
            kept.append(observation)
    return kept, dropped


def control_minutes(stamps: list[datetime], at: datetime) -> list[datetime]:
    """Stamps on the five-minute grid within an hour either side of ``at``."""
    lo = bisect_left(stamps, at - NEIGHBOURHOOD)
    hi = bisect_right(stamps, at + NEIGHBOURHOOD)
    return [stamp for stamp in stamps[lo:hi] if stamp.minute % GRID_STEP_MIN == 0]


def clustered_se(values: list[float], clusters: list[object]) -> float:
    mean = fmean(values)
    sums: dict[object, float] = defaultdict(float)
    for value, cluster in zip(values, clusters, strict=True):
        sums[cluster] += value - mean
    return sqrt(sum(s * s for s in sums.values())) / len(values)


def z_stat(values: list[float], clusters: list[object]) -> float:
    se = clustered_se(values, clusters)
    return fmean(values) / se if se > 1e-12 else 0.0


def cell_stats(rows: list[CellRow]) -> CellStats:
    gross = [r.gross_r for r in rows]
    net = [r.net_r for r in rows]
    sessions: list[object] = [r.session for r in rows]
    wins = [g for g in gross if g > 0]
    losses = [g for g in gross if g <= 0]
    return CellStats(
        n=len(rows),
        sessions=len(set(sessions)),
        win_rate=len(wins) / len(rows),
        avg_win=fmean(wins) if wins else None,
        avg_loss=fmean(losses) if losses else None,
        e_gross=fmean(gross),
        e_net=fmean(net),
        e_ctrl=fmean(r.control_r for r in rows),
        z0=z_stat(net, sessions),
        zc=z_stat([r.net_r - r.control_r for r in rows], sessions),
        ambiguous=sum(r.kind == "AMBIGUOUS" for r in rows),
    )


def eligible(stats: CellStats) -> bool:
    return stats.n >= MIN_ROWS and stats.sessions >= MIN_SESSIONS


def discovery_pass(stats: CellStats, *, baseline: bool = False) -> bool:
    return (
        eligible(stats)
        and stats.e_net >= DISCOVERY_MIN_E
        and stats.z0 >= DISCOVERY_MIN_Z
        and (baseline or stats.zc >= DISCOVERY_MIN_Z)
    )


def holdout_pass(stats: CellStats, *, baseline: bool = False) -> bool:
    return (
        eligible(stats)
        and stats.e_net > 0
        and (baseline or stats.e_net - stats.e_ctrl > 0)
        and stats.z0 >= HOLDOUT_MIN_Z
    )


def rank_key(geometry: Geometry, stats: CellStats, baseline: bool) -> tuple[float, ...]:
    lead = stats.z0 if baseline else stats.zc
    return (lead, stats.e_net, -geometry.k, -geometry.stop_t3, -geometry.horizon_min)


def select_geometry(
    cells: dict[Geometry, CellStats], *, baseline: bool = False
) -> Geometry | None:
    """The discovery-passing geometry that ranks first, or ``None``."""
    passing = [g for g, s in cells.items() if discovery_pass(s, baseline=baseline)]
    return max(passing, key=lambda g: rank_key(g, cells[g], baseline), default=None)


def best_eligible(
    cells: dict[Geometry, CellStats], *, baseline: bool = False
) -> Geometry | None:
    candidates = [g for g, s in cells.items() if eligible(s)]
    return max(candidates, key=lambda g: rank_key(g, cells[g], baseline), default=None)


def chance_expectation(stats: Iterable[CellStats | None]) -> float:
    """Expected holdout passes by chance, over the eligible selected cells."""
    return float(
        sum(
            student_t.sf(HOLDOUT_MIN_Z, s.sessions - 1)
            for s in stats
            if s is not None and eligible(s)
        )
    )


class Scorer:
    """Caches the windows, trades and momentum that grid minutes share."""

    def __init__(self, bars: dict[str, list[Bar]]) -> None:
        self.bars = bars
        self.stamps = {key: [bar.at for bar in series] for key, series in bars.items()}
        self._hours: dict[str, MarketHoursSpec] = {}
        self._windows: dict[tuple[str, datetime, int], tuple[float | None, list[Bar], bool]] = {}
        self._trades: dict[tuple[str, datetime, str, Geometry], TradeResult | None] = {}
        self._momentum: dict[tuple[str, datetime], str | None] = {}

    def window(
        self, key: str, at: datetime, horizon_min: int
    ) -> tuple[float | None, list[Bar], bool]:
        cache = (key, at, horizon_min)
        if cache not in self._windows:
            if key not in self._hours:
                self._hours[key] = get_product_for_symbol(key).market_hours
            self._windows[cache] = forward_window(
                self.bars[key],
                self.stamps[key],
                at,
                timedelta(minutes=horizon_min),
                hours=self._hours[key],
            )
        return self._windows[cache]

    def momentum(self, key: str, at: datetime) -> str | None:
        cache = (key, at)
        if cache not in self._momentum:
            self._momentum[cache] = momentum_side(self.bars[key], self.stamps[key], at)
        return self._momentum[cache]

    def trade(self, key: str, at: datetime, side: str, geometry: Geometry) -> TradeResult | None:
        cache = (key, at, side, geometry)
        if cache not in self._trades:
            entry, window, complete = self.window(key, at, geometry.horizon_min)
            self._trades[cache] = (
                None
                if entry is None
                else trade_net(product_of(key), side, entry, window, complete, geometry)
            )
        return self._trades[cache]

    def control(
        self, key: str, at: datetime, rule: str, side: str, geometry: Geometry
    ) -> float | None:
        """Mean net outcome of the same trade at the row's grid minutes."""
        values: list[float] = []
        for minute in control_minutes(self.stamps[key], at):
            grid_side = side
            if rule in NEUTRAL_RULES:
                momentum = self.momentum(key, minute)
                if momentum not in SIDES:
                    continue
                grid_side = rule_side(rule, "NEUTRAL", momentum)
            result = self.trade(key, minute, grid_side, geometry)
            if result is not None:
                values.append(result.net_r)
        return fmean(values) if values else None


def population_rows(findings: list[StateObservation]) -> list[tuple[StateObservation, str]]:
    """Each finding with its bias class, then one ALL row per (bar key, minute)."""
    rows = [(f, "directional" if f.directional else "neutral") for f in findings]
    panels: dict[tuple[str, datetime], StateObservation] = {}
    for f in findings:
        minute = f.resolved_at.replace(second=0, microsecond=0)
        panels.setdefault(
            (f.instrument, minute),
            replace(f, resolved_at=minute, specialist_key=ALL, state=ALL, directional=False),
        )
    return rows + [(panel, ALL) for panel in panels.values()]


def score_population(
    findings: list[StateObservation], bars: dict[str, list[Bar]]
) -> tuple[list[Scored], Counter[str]]:
    scorer = Scorer(bars)
    scored: list[Scored] = []
    dropped: Counter[str] = Counter()
    for row, bias_class in population_rows(findings):
        key, at = row.instrument, row.resolved_at
        if key not in bars:
            dropped["no bar series"] += 1
            continue
        momentum: str | None = None
        if bias_class == "directional":
            rules, bias = DIRECTIONAL_RULES, row.side
        else:
            momentum = scorer.momentum(key, at)
            if momentum is None:
                dropped["no momentum reference"] += 1
                continue
            if momentum == "FLAT":
                dropped["zero momentum"] += 1
                continue
            rules, bias = NEUTRAL_RULES, "NEUTRAL"
        session = session_date(at)
        for rule in rules:
            side = rule_side(rule, bias, momentum)
            for geometry in GEOMETRIES:
                trade = scorer.trade(key, at, side, geometry)
                if trade is None:
                    dropped["incomplete window"] += 1
                    continue
                control = scorer.control(key, at, rule, side, geometry)
                if control is None:
                    dropped["no control"] += 1
                    continue
                cell_row = CellRow(session, trade.kind, trade.gross_r, trade.net_r, control)
                scored.append(
                    Scored(
                        row.specialist_key,
                        row.state,
                        bias_class,
                        row.product,
                        rule,
                        geometry,
                        cell_row,
                    )
                )
    return scored, dropped


def cells_from(
    scored: list[Scored], halves: dict[date, str]
) -> dict[CellKey, list[CellRow]]:
    cells: dict[CellKey, list[CellRow]] = defaultdict(list)
    for s in scored:
        half = halves[s.row.session]
        for product in (POOLED, s.product):
            condition = (s.specialist, s.state, s.bias_class, product)
            cells[(half, condition, s.rule, s.geometry)].append(s.row)
    return cells


def is_baseline(condition: Condition) -> bool:
    return condition[2] == ALL


def grouped(
    stats: dict[CellKey, CellStats], half: str
) -> dict[tuple[Condition, str], dict[Geometry, CellStats]]:
    groups: dict[tuple[Condition, str], dict[Geometry, CellStats]] = defaultdict(dict)
    for (h, condition, rule, geometry), s in stats.items():
        if h == half:
            groups[(condition, rule)][geometry] = s
    return groups


def discovery_choices(
    groups: dict[tuple[Condition, str], dict[Geometry, CellStats]],
) -> list[Choice]:
    """The selected geometry per condition and rule, else its best eligible one."""
    choices: list[Choice] = []
    for (condition, rule), cells in groups.items():
        baseline = is_baseline(condition)
        geometry = select_geometry(cells, baseline=baseline)
        passed = geometry is not None
        if geometry is None:
            geometry = best_eligible(cells, baseline=baseline)
        if geometry is not None:
            choices.append(Choice(condition, rule, geometry, cells[geometry], passed))
    return sorted(choices, key=lambda c: (c.condition[3] != POOLED, c.condition, c.rule))


STAT_HEADERS = ["n", "sess", "win", "avg_win", "avg_loss", "E_gross", "E_net", "E_ctrl", "z0", "zc", "amb"]
COND_HEADERS = ["specialist", "state", "bias", "product", "rule", "s", "k", "H"]


def _num(value: float | None, digits: int = 2) -> str:
    return "-" if value is None else f"{value:.{digits}f}"


def _stat_cells(stats: CellStats | None) -> list[str]:
    if stats is None:
        return ["0", "0", *["-"] * 9]
    return [
        str(stats.n),
        str(stats.sessions),
        f"{stats.win_rate:.0%}",
        _num(stats.avg_win),
        _num(stats.avg_loss),
        _num(stats.e_gross, 3),
        _num(stats.e_net, 3),
        _num(stats.e_ctrl, 3),
        _num(stats.z0),
        _num(stats.zc),
        str(stats.ambiguous),
    ]


def _cond_cells(condition: Condition, rule: str, geometry: Geometry) -> list[str]:
    return [
        *condition,
        rule,
        f"{geometry.stop_t3:g}",
        f"{geometry.k:g}",
        str(geometry.horizon_min),
    ]


def write_csv(
    path: Path,
    stats: dict[CellKey, CellStats],
    selected: set[tuple[Condition, str, Geometry]],
) -> None:
    def cell(value: float | None) -> str:
        return "" if value is None else f"{value:.6f}"

    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(
            [
                "half",
                *COND_HEADERS,
                "n",
                "sessions",
                "win_rate",
                "avg_win",
                "avg_loss",
                "e_gross",
                "e_net",
                "e_ctrl",
                "z0",
                "zc",
                "ambiguous",
                "eligible",
                "passes",
                "selected",
            ]
        )
        for (half, condition, rule, geometry), s in sorted(stats.items(), key=lambda kv: kv[0]):
            baseline = is_baseline(condition)
            if half == "D":
                passes = discovery_pass(s, baseline=baseline)
            else:
                passes = holdout_pass(s, baseline=baseline)
            writer.writerow(
                [
                    half,
                    *_cond_cells(condition, rule, geometry),
                    s.n,
                    s.sessions,
                    cell(s.win_rate),
                    cell(s.avg_win),
                    cell(s.avg_loss),
                    cell(s.e_gross),
                    cell(s.e_net),
                    cell(s.e_ctrl),
                    cell(s.z0),
                    cell(s.zc),
                    s.ambiguous,
                    eligible(s),
                    passes,
                    (condition, rule, geometry) in selected,
                ]
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--since", default="2026-09-01T00:00:00+00:00")
    parser.add_argument("--csv", type=Path, default=None)
    args = parser.parse_args()

    rows = query(FINDINGS_SQL.format(since=args.since))
    findings, dropped = findings_from(rows)
    bars = load_bars((parse_stamp(args.since) - BAR_LEAD).isoformat())
    halves = assign_halves(session_date(f.resolved_at) for f in findings)
    print(f"findings since {args.since}: {len(rows)} read, {len(findings)} kept")
    for reason, count in sorted(dropped.items()):
        print(f"dropped before scoring, {reason}: {count}")
    for half, label in (("D", "discovery"), ("H", "holdout")):
        dates = sorted(d for d, h in halves.items() if h == half)
        print(f"{label} sessions ({len(dates)}): " + ", ".join(d.isoformat() for d in dates))

    scored, not_scored = score_population(findings, bars)
    print(f"scored trades: {len(scored)}")
    for reason, count in sorted(not_scored.items()):
        print(f"not scored, {reason}: {count}")
    print("units are R after costs; win is a gross outcome above zero")

    stats = {key: cell_stats(cell) for key, cell in cells_from(scored, halves).items()}
    discovery, holdout = grouped(stats, "D"), grouped(stats, "H")
    choices = discovery_choices(discovery)
    print(
        f"\n## discovery: {len(choices)} condition-rules with an eligible geometry, "
        f"{len(discovery) - len(choices)} with none\n"
    )
    print(
        table(
            [
                [*_cond_cells(c.condition, c.rule, c.geometry), *_stat_cells(c.stats),
                 "PASS" if c.passed else "no"]
                for c in choices
            ],
            [*COND_HEADERS, *STAT_HEADERS, "pass"],
        )
    )

    passing = [c for c in choices if c.passed]
    holdout_rows, holdout_stats, promoted = [], [], 0
    for c in passing:
        h = holdout.get((c.condition, c.rule), {}).get(c.geometry)
        holdout_stats.append(h)
        if h is not None and holdout_pass(h, baseline=is_baseline(c.condition)):
            promoted += 1
            verdict = "PROMOTED"
        elif h is None or not eligible(h):
            verdict = "candidate, ineligible"
        else:
            verdict = "candidate"
        holdout_rows.append(
            [
                *_cond_cells(c.condition, c.rule, c.geometry),
                _num(c.stats.e_net, 3),
                _num(c.stats.zc),
                *_stat_cells(h),
                verdict,
            ]
        )
    print(f"\n## holdout: {len(passing)} selected geometries\n")
    print(table(holdout_rows, [*COND_HEADERS, "D_E_net", "D_zc", *STAT_HEADERS, "verdict"]))

    chance = chance_expectation(holdout_stats)
    print(
        f"\nsummary: {len(choices)} eligible condition-rules, {len(passing)} pass discovery, "
        f"{promoted} promoted, chance expectation {chance:.2f}"
    )
    if args.csv is not None:
        selected = {(c.condition, c.rule, c.geometry) for c in passing}
        write_csv(args.csv, stats, selected)
        print(f"cells written to {args.csv}")


if __name__ == "__main__":
    main()

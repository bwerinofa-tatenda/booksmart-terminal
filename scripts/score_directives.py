"""Score the mech brief against the tape with a multiclass Brier (D504 item 3).

Reads ``booksmart_data.staging_mech_directives`` and ``public.minute_bars``,
prints the tables the report is built from, and writes nothing.

Three properties the output cannot state about itself, reasoned in D504 and
section 7 of ``tasks/brief-directive-diagnosis-2026-09-04.md``: the published
mass sums to 0.95 and is not renormalised; AMBIGUOUS and UNSCORABLE races are
excluded and counted, never folded into NEITHER; and a cell is an exact
forecast bin, so the Murphy decomposition is the quantity and not an estimate.

Run from the host: ``docker compose exec`` is the only route to Postgres here,
because the caddy overlay clears its host port.
"""

from __future__ import annotations

import argparse
import csv
import io
import subprocess
import sys
from bisect import bisect_left
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta

sys.path.insert(0, "src")

from booksmart.killzones.scheduler import KillzoneScheduler  # noqa: E402
from booksmart.research.episode_outcomes import (  # noqa: E402
    Bar,
    RaceVerdict,
    first_touch_race,
    forward_window,
    t3_distance,
)
from booksmart.signals.geometry import (  # noqa: E402
    ATR_BUCKET_MINUTES,
    ATR_MIN_BUCKET_BARS,
    ATR_PERIOD,
    atr_from_minute_bars,
)

PSQL = [
    "docker",
    "compose",
    "--env-file",
    ".env.prod",
    "-p",
    "booksmart",
    "exec",
    "-T",
    "timescaledb",
    "psql",
    "-U",
    "booksmart",
    "-d",
    "booksmart",
]

DIRECTIVES_SQL = """
COPY (
    SELECT id, created_at, instrument, brief_mode, regime, bias, conviction,
           primary_p, alt1_bias, alt1_p, alt2_bias, alt2_p,
           brain_bias, brain_conviction, brain_primary_p, brain_malformed
    FROM booksmart_data.staging_mech_directives
    WHERE bias IS NOT NULL AND primary_p IS NOT NULL
    ORDER BY created_at
) TO STDOUT WITH CSV HEADER
"""

BARS_SQL = """
COPY (
    SELECT instrument, timestamp, high, low, close
    FROM public.minute_bars
    WHERE timestamp BETWEEN '{lo}' AND '{hi}'
    ORDER BY instrument, timestamp
) TO STDOUT WITH CSV HEADER
"""

CLASSES = ("UP", "DOWN", "NEITHER")

_CLASS_OF_BIAS = {"LONG": "UP", "SHORT": "DOWN", "NEUTRAL": "NEITHER"}

_SCHEDULER = KillzoneScheduler()

RTH_SESSION = "NEW_YORK"
"""The shipped session bucket standing in for RTH, 13:00-21:00 UTC.

Borrowed from ``KillzoneScheduler`` rather than defined here, on the same rule
``t3_distance`` follows: a measurement does not introduce a new prior. It is the
COMEX core and it contains the equity cash session.
"""

HOUR = timedelta(hours=1)

BUCKET_MINUTES = 60

MIN_BUCKET_BARS = round(BUCKET_MINUTES * ATR_MIN_BUCKET_BARS / ATR_BUCKET_MINUTES)
"""Minutes an hour must carry to be a bucket, at the shipped fill ratio.

Derived rather than chosen, so widening the bucket cannot quietly relax the
rule. This tape has permanent RTH holes, and an hour represented by a handful
of its minutes carries a handful of minutes of range.
"""


@dataclass(frozen=True)
class _EpochBar:
    """A ``Bar`` in the shape ``signals.geometry`` reads."""

    epoch: int
    high: float
    low: float
    close: float


@dataclass(frozen=True)
class Directive:
    id: int
    created_at: datetime
    instrument: str
    brief_mode: str
    regime: str | None
    bias: str
    conviction: str | None
    primary_p: float
    alt1_bias: str | None
    alt1_p: float | None
    alt2_bias: str | None
    alt2_p: float | None
    brain_bias: str | None = None
    brain_conviction: str | None = None
    brain_primary_p: float | None = None
    brain_malformed: bool = False


@dataclass(frozen=True)
class ScoredRow:
    cell: tuple | str
    forecast: dict[str, float]
    observed: dict[str, float]


@dataclass(frozen=True)
class Decomposition:
    n: int
    brier: float
    reliability: float
    resolution: float
    uncertainty: float

    @property
    def skill(self) -> float | None:
        return skill_score(self.brier, self.uncertainty)


def forecast_vector(
    bias: str,
    primary_p: float,
    alt1_bias: str | None,
    alt1_p: float | None,
    alt2_bias: str | None,
    alt2_p: float | None,
) -> dict[str, float]:
    """The three named outcomes as probability mass over UP / DOWN / NEITHER.

    Args:
        bias: the primary side, one of LONG, SHORT, NEUTRAL.
        primary_p: its probability, as published.
        alt1_bias, alt1_p, alt2_bias, alt2_p: the alternatives; a missing
            probability contributes nothing rather than defaulting.

    Returns:
        Mass per class, summing to whatever the brief assigned, which is 0.95
        on every shipped row. It is deliberately not renormalised.

    Raises:
        ValueError: on a bias outside the three the synthesizer emits.
    """
    vector = dict.fromkeys(CLASSES, 0.0)
    for side, p in ((bias, primary_p), (alt1_bias, alt1_p), (alt2_bias, alt2_p)):
        if side is None or p is None:
            continue
        if side not in _CLASS_OF_BIAS:
            raise ValueError(f"unrecognised bias {side!r}")
        # Added, not assigned: two slots naming one side would otherwise lose
        # mass and report a better score than the brief earned.
        vector[_CLASS_OF_BIAS[side]] += p
    return vector


BRAIN_RULES = ("equal", "neither")

PUBLISHED_TOTAL = 0.95
"""The mass the synthesizer assigns, given to the brain arm as well (DE-59).

Matching it means the unassigned residual DE-53 measures is identical on both
arms and cannot contaminate the difference between them.
"""


def brain_forecast_vector(
    bias: str, primary_p: float, rule: str, total: float = PUBLISHED_TOTAL
) -> dict[str, float]:
    """The brain's headline call completed to three classes (DE-59).

    Args:
        bias: the brain's side, one of LONG, SHORT, NEUTRAL.
        primary_p: its probability, the only one it publishes.
        rule: ``equal`` splits the remainder over the two unnamed classes;
            ``neither`` gives it to NEITHER, or splits evenly on NEUTRAL.
        total: the mass to assign, matched to the synthesizer's.

    Returns:
        Mass per class, summing to ``total``.

    Raises:
        ValueError: on a bad bias, rule, or a probability above ``total``.
    """
    if bias not in _CLASS_OF_BIAS:
        raise ValueError(f"unrecognised bias {bias!r}")
    if rule not in BRAIN_RULES:
        raise ValueError(f"unrecognised completion rule {rule!r}")
    if primary_p > total:
        raise ValueError(f"probability {primary_p} above the published {total}")

    named = _CLASS_OF_BIAS[bias]
    vector = dict.fromkeys(CLASSES, 0.0)
    vector[named] = primary_p
    rest = total - primary_p
    if rule == "neither" and named != "NEITHER":
        vector["NEITHER"] += rest
    else:
        for name in CLASSES:
            if name != named:
                vector[name] += rest / 2
    return vector


def brain_cell_of(directive: Directive) -> tuple[str, str, str, str]:
    """Product, brain side, brain conviction and probability: one bin (DE-59)."""
    return (
        directive.instrument,
        directive.brain_bias or "UNKNOWN",
        directive.brain_conviction or "UNKNOWN",
        f"p={directive.brain_primary_p:.2f}",
    )


def brain_paired(
    raced: list[tuple[Directive, RaceVerdict, str]],
) -> list[tuple[Directive, RaceVerdict, str]]:
    """The rows both engines can be scored on: one corpus or neither (DE-59)."""
    return [
        row
        for row in raced
        if observed_vector(row[1]) is not None
        and row[0].brain_bias is not None
        and row[0].brain_primary_p is not None
    ]


def observed_vector(verdict: RaceVerdict) -> dict[str, float] | None:
    """The outcome as a one-hot vector, or None when there is no observation."""
    if verdict.value not in CLASSES:
        return None
    return {name: 1.0 if name == verdict.value else 0.0 for name in CLASSES}


def brier(forecast: dict[str, float], observed: dict[str, float]) -> float:
    """Multiclass Brier, ``sum_k (f_k - o_k)^2`` over all three classes."""
    return sum(
        (forecast.get(name, 0.0) - observed.get(name, 0.0)) ** 2 for name in CLASSES
    )


def renormalised(forecast: dict[str, float]) -> dict[str, float]:
    """The same forecast scaled to sum to one, for the DE-53 comparison only.

    An all-zero vector is returned unchanged rather than dividing by nothing:
    one malformed directive should not take the whole report down.
    """
    total = sum(forecast.values())
    if total <= 0:
        return dict(forecast)
    return {name: value / total for name, value in forecast.items()}


def is_directional(cell: tuple[str, ...]) -> bool:
    """Whether a cell's primary side names a direction rather than standing aside."""
    return cell[1] in ("LONG", "SHORT")


def climatology(rows: list[ScoredRow]) -> dict[str, float]:
    """The observed base rate per class over ``rows``, the no-skill forecast."""
    n = len(rows)
    return {name: sum(r.observed[name] for r in rows) / n for name in CLASSES}


def mean_brier(rows: list[ScoredRow]) -> float:
    """The average score over ``rows``, which is what skill compares."""
    return sum(brier(r.forecast, r.observed) for r in rows) / len(rows)


def _by_cell(rows: list[ScoredRow]) -> dict[object, list[ScoredRow]]:
    grouped: dict[object, list[ScoredRow]] = defaultdict(list)
    for row in rows:
        grouped[row.cell].append(row)
    return grouped


def recalibrated(rows: list[ScoredRow]) -> list[ScoredRow]:
    """Every forecast replaced by its own cell's observed rate.

    The perfectly reliable version of the same brief. Cells and outcomes are
    untouched, so resolution and uncertainty do not move, the Brier falls to
    ``UNC - RES`` and the skill this scores is the ceiling recalibration can
    reach. It is fitted on the rows it scores, so it is a bound rather than a
    forecast anybody could have published.
    """
    rates = {cell: climatology(members) for cell, members in _by_cell(rows).items()}
    return [ScoredRow(r.cell, rates[r.cell], r.observed) for r in rows]


def leave_one_out(rows: list[ScoredRow]) -> list[ScoredRow]:
    """Every forecast replaced by its cell's rate computed without that row.

    Whether the ceiling transfers. A cell holding one row falls back to the
    pooled rate computed without that row, and a sample of one has no held-out
    estimate at all, so it returns nothing rather than a prior nobody measured.
    """
    if len(rows) < 2:
        return []
    pooled = {name: sum(r.observed[name] for r in rows) for name in CLASSES}
    by_cell = _by_cell(rows)
    totals = {
        cell: {name: sum(r.observed[name] for r in members) for name in CLASSES}
        for cell, members in by_cell.items()
    }
    out = []
    for row in rows:
        kept = len(by_cell[row.cell]) - 1
        source, n = (totals[row.cell], kept) if kept else (pooled, len(rows) - 1)
        out.append(
            ScoredRow(
                row.cell,
                {name: (source[name] - row.observed[name]) / n for name in CLASSES},
                row.observed,
            )
        )
    return out


def decompose(rows: list[ScoredRow]) -> Decomposition | None:
    """Murphy's reliability, resolution and uncertainty, exactly.

    Args:
        rows: scored rows. Each cell is a forecast bin, so no binning
            approximation enters and the identity holds to floating point.

    Returns:
        The decomposition, or None on an empty table. Zero would read as a
        perfect forecast on a cell nobody traded.

    Raises:
        ValueError: on a cell holding more than one forecast (D513).
    """
    if not rows:
        return None
    n = len(rows)
    base = climatology(rows)
    by_cell: dict[object, list[ScoredRow]] = defaultdict(list)
    for row in rows:
        by_cell[row.cell].append(row)

    reliability = resolution = 0.0
    for cell, members in by_cell.items():
        weight = len(members) / n
        rate = {
            name: sum(r.observed[name] for r in members) / len(members)
            for name in CLASSES
        }
        forecast = members[0].forecast
        if any(m.forecast != forecast for m in members):
            raise ValueError(f"cell {cell!r} holds more than one forecast")
        reliability += weight * sum(
            (forecast.get(name, 0.0) - rate[name]) ** 2 for name in CLASSES
        )
        resolution += weight * sum(
            (rate[name] - base[name]) ** 2 for name in CLASSES
        )
    uncertainty = sum(p * (1 - p) for p in base.values())
    score = sum(brier(r.forecast, r.observed) for r in rows) / n
    return Decomposition(n, score, reliability, resolution, uncertainty)


def skill_score(score: float, uncertainty: float) -> float | None:
    """``1 - BS / UNC``, or None when the tape produced one outcome only.

    Not floored at zero: a negative skill is the registered prediction for the
    WAIT cells, so clamping would erase the result this script exists to find.
    """
    if uncertainty <= 0:
        return None
    return 1 - score / uncertainty


def hourly_atr(
    series: list[Bar], stamps: list[datetime], at: datetime
) -> float | None:
    """One hourly ATR in points from the tape strictly before ``at``.

    Args:
        series: the instrument's minute bars, ordered by time.
        stamps: their timestamps, for the bisect.
        at: the moment the directive was written.

    Returns:
        The mean true range over ``ATR_PERIOD`` whole hours ending at ``at``, or
        None when the tape does not hold that many contiguous well-filled hours.
        ``now_epoch`` is ``at``, so no closed bucket can contain a bar the race
        has yet to see.
    """
    window = _slice(series, stamps, at - (ATR_PERIOD + 2) * HOUR, at)
    return atr_from_minute_bars(
        [_EpochBar(int(b.at.timestamp()), b.high, b.low, b.close) for b in window],
        now_epoch=int(at.timestamp()),
        period=ATR_PERIOD,
        bucket_minutes=BUCKET_MINUTES,
        min_bucket_bars=MIN_BUCKET_BARS,
    )


def _slice(
    series: list[Bar], stamps: list[datetime], lo: datetime, hi: datetime
) -> list[Bar]:
    """Bars in the half-open interval ``[lo, hi)``."""
    return series[bisect_left(stamps, lo) : bisect_left(stamps, hi)]


def bar_key(instrument: str) -> str:
    """``GCZ6:COMEX`` to ``GCZ6``, which is how ``minute_bars`` keys the tape."""
    return instrument.split(":", 1)[0]


def session_of(at: datetime) -> str:
    """The shipped four-session bucket the moment falls in."""
    return _SCHEDULER.get_current_session(at)


def is_rth(session: str) -> bool:
    """Whether the bucket is the one standing in for RTH."""
    return session == RTH_SESSION


def query(sql: str) -> list[dict[str, str]]:
    """Run one query through the container and parse its CSV.

    Nothing from ``.env.prod`` reaches this output: ``exec`` resolves the file
    to build the environment and never renders it, unlike ``compose config``.
    """
    result = subprocess.run(
        [*PSQL, "-c", sql],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(f"psql failed ({result.returncode}):\n{result.stderr}")
    return list(csv.DictReader(io.StringIO(result.stdout)))


def _float(value: str) -> float | None:
    return float(value) if value else None


def load() -> tuple[list[Directive], dict[str, list[Bar]]]:
    directives = [
        Directive(
            id=int(row["id"]),
            created_at=datetime.fromisoformat(row["created_at"]),
            instrument=row["instrument"],
            brief_mode=row["brief_mode"],
            regime=row["regime"] or None,
            bias=row["bias"],
            conviction=row["conviction"] or None,
            primary_p=float(row["primary_p"]),
            alt1_bias=row["alt1_bias"] or None,
            alt1_p=_float(row["alt1_p"]),
            alt2_bias=row["alt2_bias"] or None,
            alt2_p=_float(row["alt2_p"]),
            brain_bias=row["brain_bias"] or None,
            brain_conviction=row["brain_conviction"] or None,
            brain_primary_p=_float(row["brain_primary_p"]),
            brain_malformed=row["brain_malformed"] == "t",
        )
        for row in query(DIRECTIVES_SQL)
        if row["instrument"]
    ]
    if not directives:
        raise SystemExit("no directives with a bias and a probability")

    lo = min(d.created_at for d in directives) - (ATR_PERIOD + 2) * HOUR
    hi = max(d.created_at for d in directives) + timedelta(hours=4)
    bars: dict[str, list[Bar]] = defaultdict(list)
    for row in query(BARS_SQL.format(lo=lo.isoformat(), hi=hi.isoformat())):
        bars[row["instrument"]].append(
            Bar(
                at=datetime.fromisoformat(row["timestamp"]),
                high=float(row["high"]),
                low=float(row["low"]),
                close=float(row["close"]),
            )
        )
    return directives, dict(bars)


def cell_of(directive: Directive) -> tuple[str, str, str, str, str]:
    """Product, bias, conviction, alt ordering and probability: one bin (D513)."""
    return (
        directive.instrument,
        directive.bias,
        directive.conviction or "UNKNOWN",
        directive.alt1_bias or "UNKNOWN",
        f"p={directive.primary_p:.2f}",
    )


def race_all(
    directives: list[Directive],
    bars: dict[str, list[Bar]],
    horizon: timedelta,
    distance_mode: str,
) -> list[tuple[Directive, RaceVerdict, str]]:
    """Run every directive's race, returning its verdict and session bucket."""
    stamps = {inst: [b.at for b in series] for inst, series in bars.items()}
    out = []
    for directive in directives:
        key = bar_key(directive.instrument)
        series = bars.get(key, [])
        if not series:
            out.append(
                (directive, RaceVerdict.UNSCORABLE, session_of(directive.created_at))
            )
            continue
        marks = stamps[key]
        reference, window, complete = forward_window(
            series, marks, directive.created_at, horizon
        )
        distance = _distance(directive, series, marks, distance_mode)
        if reference is None or distance is None:
            verdict = RaceVerdict.UNSCORABLE
        else:
            verdict = first_touch_race(
                reference, distance, window, window_complete=complete
            )
        out.append((directive, verdict, session_of(directive.created_at)))
    return out


def _distance(
    directive: Directive, series: list[Bar], stamps: list[datetime], mode: str
) -> float | None:
    if mode == "atr":
        return hourly_atr(series, stamps, directive.created_at)
    try:
        return t3_distance(directive.instrument)
    except KeyError:
        return None


def table(rows: list[list[str]], headers: list[str]) -> str:
    widths = [
        max(len(str(row[i])) for row in [headers, *rows]) for i in range(len(headers))
    ]
    line = "  ".join(h.ljust(w) for h, w in zip(headers, widths, strict=False))
    rule = "  ".join("-" * w for w in widths)
    body = [
        "  ".join(str(c).ljust(w) for c, w in zip(row, widths, strict=False))
        for row in rows
    ]
    return "\n".join([line, rule, *body])


def _fmt(value: float | None, places: int = 4) -> str:
    return "n/a" if value is None else f"{value:.{places}f}"


def report(
    raced: list[tuple[Directive, RaceVerdict, str]], label: str
) -> None:
    excluded = defaultdict(int)
    scored: list[tuple[Directive, ScoredRow, str]] = []
    for directive, verdict, session in raced:
        observed = observed_vector(verdict)
        if observed is None:
            excluded[verdict.value] += 1
            continue
        forecast = forecast_vector(
            directive.bias,
            directive.primary_p,
            directive.alt1_bias,
            directive.alt1_p,
            directive.alt2_bias,
            directive.alt2_p,
        )
        scored.append(
            (directive, ScoredRow(cell_of(directive), forecast, observed), session)
        )

    print(f"\n=== {label} ===")
    print(
        f"scored {len(scored)}, excluded "
        + ", ".join(f"{k} {v}" for k, v in sorted(excluded.items()))
    )

    groups: dict[str, list[ScoredRow]] = defaultdict(list)
    for directive, row, session in scored:
        product = directive.instrument
        groups[product].append(row)
        groups[f"{product} {'RTH' if is_rth(session) else 'OVERNIGHT'}"].append(row)
    groups["ALL"] = [row for _, row, _ in scored]

    body = []
    for name in sorted(groups):
        d = decompose(groups[name])
        if d is None:
            continue
        body.append(
            [
                name,
                str(d.n),
                _fmt(d.brier),
                _fmt(d.reliability),
                _fmt(d.resolution),
                _fmt(d.uncertainty),
                _fmt(d.skill, 3),
            ]
        )
    print(
        table(body, ["group", "n", "brier", "rel", "res", "unc", "skill"])
    )

    split: dict[str, list[ScoredRow]] = defaultdict(list)
    for directive, row, _s in scored:
        arm = "DIRECTIONAL" if is_directional(row.cell) else "STAND-ASIDE"
        split[f"{directive.instrument} {arm}"].append(row)
    split_body = []
    for name in sorted(split):
        d = decompose(split[name])
        base = climatology(split[name])
        split_body.append(
            [name, str(d.n), _fmt(d.reliability), _fmt(d.resolution),
             _fmt(d.skill, 3), _fmt(base["NEITHER"], 3)]
        )
    print()
    print(
        table(
            split_body,
            ["group", "n", "rel", "res", "skill", "P(NEITHER)"],
        )
    )

    ceiling_body = []
    for name, members in sorted({**groups, **split}.items()):
        d = decompose(members)
        if d is None:
            continue
        held = leave_one_out(members)
        ceiling_body.append(
            [
                name,
                str(d.n),
                _fmt(d.skill, 3),
                _fmt(decompose(recalibrated(members)).skill, 3),
                _fmt(skill_score(mean_brier(held), d.uncertainty) if held else None, 3),
            ]
        )
    print()
    print(table(ceiling_body, ["group", "n", "skill", "ceiling", "loo"]))

    published = sum(brier(r.forecast, r.observed) for _, r, _ in scored)
    scaled = sum(
        brier(renormalised(r.forecast), r.observed) for _, r, _ in scored
    )
    n = len(scored) or 1
    print(
        f"\nDE-53 residual: brier as published {published / n:.4f}, "
        f"renormalised to 1.0 {scaled / n:.4f}, "
        f"cost of the unassigned mass {(published - scaled) / n:.4f}"
    )

    cells: dict[tuple, list[ScoredRow]] = defaultdict(list)
    for _, row, _s in scored:
        cells[row.cell].append(row)
    cell_body = []
    for cell in sorted(cells, key=lambda c: (-len(cells[c]), c)):
        members = cells[cell]
        d = decompose(members)
        rate = sum(r.observed[_CLASS_OF_BIAS[cell[1]]] for r in members) / len(members)
        cell_body.append(
            [
                " ".join(cell),
                str(len(members)),
                _fmt(members[0].forecast[_CLASS_OF_BIAS[cell[1]]], 2),
                _fmt(rate, 3),
                _fmt(d.brier),
            ]
        )
    print()
    print(table(cell_body, ["cell", "n", "forecast", "observed", "brier"]))


def _arm_rows(
    paired: list[tuple[Directive, RaceVerdict, str]], arm: str
) -> list[tuple[str, ScoredRow]]:
    out = []
    for directive, verdict, _session in paired:
        observed = observed_vector(verdict)
        if arm == "MECH":
            cell = cell_of(directive)
            forecast = forecast_vector(
                directive.bias,
                directive.primary_p,
                directive.alt1_bias,
                directive.alt1_p,
                directive.alt2_bias,
                directive.alt2_p,
            )
        else:
            cell = brain_cell_of(directive)
            forecast = brain_forecast_vector(
                directive.brain_bias, directive.brain_primary_p, arm
            )
        out.append((directive.instrument, ScoredRow(cell, forecast, observed)))
    return out


def compare(raced: list[tuple[Directive, RaceVerdict, str]], label: str) -> None:
    """Both engines over the rows each of them can be scored on (DE-59).

    Args:
        raced: every directive with its verdict, as ``report`` receives it.
        label: the distance and horizon this run used.
    """
    paired = brain_paired(raced)
    with_brain = [
        r for r in raced if r[0].brain_bias and r[0].brain_primary_p is not None
    ]
    print(f"\n=== DE-59 brain against mech, {label} ===")
    print(
        f"paired {len(paired)} of {len(raced)} raced: "
        f"{len(raced) - len(with_brain)} carry no brain forecast, "
        f"{len(with_brain) - len(paired)} of the rest have no scorable tape"
    )
    print(
        f"of the paired rows, {sum(1 for d, _v, _s in paired if d.brain_malformed)} "
        "are flagged brain_malformed"
    )

    body = []
    for arm in ("MECH", *BRAIN_RULES):
        rows = _arm_rows(paired, arm)
        groups: dict[str, list[ScoredRow]] = defaultdict(list)
        for product, row in rows:
            groups[product].append(row)
        groups["ALL"] = [row for _p, row in rows]
        for name in sorted(groups):
            members = groups[name]
            d = decompose(members)
            if d is None:
                continue
            held = leave_one_out(members)
            body.append(
                [
                    arm,
                    name,
                    str(d.n),
                    str(len({row.cell for row in members})),
                    _fmt(d.brier),
                    _fmt(d.reliability),
                    _fmt(d.resolution),
                    _fmt(d.skill, 3),
                    _fmt(decompose(recalibrated(members)).skill, 3),
                    _fmt(skill_score(mean_brier(held), d.uncertainty) if held else None, 3),
                ]
            )
    print()
    print(
        table(
            body,
            ["arm", "group", "n", "cells", "brier", "rel", "res", "skill",
             "ceiling", "loo"],
        )
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizon-minutes", type=int, default=60)
    parser.add_argument(
        "--distance",
        choices=("t3", "atr", "both"),
        default="both",
        help="the half-width of the race",
    )
    parser.add_argument(
        "--compare-brain",
        action="store_true",
        help="also score the reference LLM against the synthesizer (DE-59)",
    )
    args = parser.parse_args()

    horizon = timedelta(minutes=args.horizon_minutes)
    directives, bars = load()
    modes = ("t3", "atr") if args.distance == "both" else (args.distance,)
    for mode in modes:
        raced = race_all(directives, bars, horizon, mode)
        label = f"{mode.upper()} distance, {args.horizon_minutes}-minute horizon"
        report(raced, label)
        if args.compare_brain:
            compare(raced, label)


if __name__ == "__main__":
    main()

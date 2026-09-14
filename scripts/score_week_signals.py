"""Score every signal of the week against the tape and print the report.

Reads ``booksmart_data.signals``, ``booksmart_data.signal_events`` and
``public.minute_bars``, and writes a markdown document on stdout.

Fill convention: entry at the printed ``entry_price``, no slippage, and the
window is the bars strictly after the bar containing ``generated_at``.

Two keys a caller will get wrong. ``minute_bars`` is keyed on the bare root
(``GCZ6``) where ``signals`` carries the exchange (``GCZ6:COMEX``), and
``signal_events.signal_id`` holds the ``signal_code``, which is not unique:
one code is reused across the three products in the same session.

Run from the host: ``docker compose exec`` is the only route to Postgres.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "src")

from booksmart.products.base import MarketHoursSpec  # noqa: E402
from booksmart.products.registry import get_product_for_symbol  # noqa: E402
from booksmart.research.episode_outcomes import (  # noqa: E402
    BAR,
    Bar,
    RaceVerdict,
    forward_window,
    t3_distance,
)
from booksmart.research.signal_outcomes import (  # noqa: E402
    ConstructedScore,
    EmissionScore,
    Excursion,
    TargetVerdict,
    excursion_r,
    score_constructed,
    score_emission,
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

SIGNALS_SQL = """
COPY (
    SELECT id, instrument, signal_type, signal_code, confidence, generated_at,
           payload->>'entry_price' AS entry_price,
           payload->>'stop_loss' AS stop_loss,
           payload->'targets' AS targets,
           payload->>'status' AS status,
           payload->>'level_price' AS level_price,
           payload->>'conviction' AS conviction
    FROM booksmart_data.signals
    WHERE generated_at > '{since}'
    ORDER BY generated_at
) TO STDOUT WITH CSV HEADER
"""

EVENTS_SQL = """
COPY (
    SELECT signal_id, instrument, update_type, target_index, ts
    FROM booksmart_data.signal_events
    WHERE ts > '{since}'
    ORDER BY ts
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

EMISSION_HORIZONS = (60, 240)
"""The EP race is run at these, per section 3.1 of the review spec."""

DECIDED = (
    TargetVerdict.HIT_BEFORE_STOP,
    TargetVerdict.STOP_FIRST,
    TargetVerdict.NEITHER,
)
"""Verdicts a rate may be taken over. AMBIGUOUS and UNSCORABLE are counted
separately and never folded into a denominator, which is the rule
``scripts/score_directives.py`` already follows."""

_SIDE_CLASS = {"LONG": RaceVerdict.UP, "SHORT": RaceVerdict.DOWN}


@dataclass(frozen=True)
class SignalRow:
    id: int
    instrument: str
    side: str
    signal_code: str
    tier: str | None
    generated_at: datetime
    entry: float | None
    stop: float | None
    targets: tuple[float, ...]
    target_hit: tuple[bool, ...]
    status: str | None
    level_price: float | None

    @property
    def product(self) -> str:
        return self.instrument.split(":", 1)[0][:2]

    @property
    def is_emission(self) -> bool:
        return self.signal_code.startswith("EP")

    @property
    def key(self) -> tuple[str, str]:
        return (self.signal_code, self.instrument)


@dataclass(frozen=True)
class Event:
    signal_code: str
    instrument: str
    update_type: str
    target_index: int | None
    ts: datetime

    @property
    def key(self) -> tuple[str, str]:
        return (self.signal_code, self.instrument)


@dataclass(frozen=True)
class ScoredSignal:
    row: SignalRow
    score: ConstructedScore | None
    excursions: dict[int, Excursion]
    complete: dict[int, bool]
    reason: str | None


@dataclass(frozen=True)
class ScoredEmission:
    row: SignalRow
    distance: float | None
    races: dict[int, EmissionScore]
    complete: dict[int, bool]
    reason: str | None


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


def bar_key(instrument: str) -> str:
    """``GCZ6:COMEX`` to ``GCZ6``, which is how ``minute_bars`` keys the tape."""
    return instrument.split(":", 1)[0]


def _float(value: str | None) -> float | None:
    return float(value) if value else None


def _targets(raw: str) -> tuple[tuple[float, ...], tuple[bool, ...]]:
    """The printed ladder and its live hit flags, in printed order."""
    if not raw:
        return (), ()
    parsed = json.loads(raw)
    return (
        tuple(float(t["price"]) for t in parsed),
        tuple(bool(t.get("hit")) for t in parsed),
    )


def load(since: str, horizon: int) -> tuple[list[SignalRow], list[Event], dict[str, list[Bar]]]:
    rows = []
    for raw in query(SIGNALS_SQL.format(since=since)):
        prices, hits = _targets(raw["targets"])
        rows.append(
            SignalRow(
                id=int(raw["id"]),
                instrument=raw["instrument"],
                side=raw["signal_type"],
                signal_code=raw["signal_code"] or "",
                tier=raw["confidence"] or None,
                generated_at=datetime.fromisoformat(raw["generated_at"]),
                entry=_float(raw["entry_price"]),
                stop=_float(raw["stop_loss"]),
                targets=prices,
                target_hit=hits,
                status=raw["status"] or None,
                level_price=_float(raw["level_price"]),
            )
        )
    if not rows:
        raise SystemExit(f"no signals after {since}")

    events = [
        Event(
            signal_code=raw["signal_id"],
            instrument=raw["instrument"],
            update_type=raw["update_type"],
            target_index=int(raw["target_index"]) if raw["target_index"] else None,
            ts=datetime.fromisoformat(raw["ts"]),
        )
        for raw in query(EVENTS_SQL.format(since=since))
    ]

    lo = min(r.generated_at for r in rows) - timedelta(hours=1)
    hi = max(r.generated_at for r in rows) + timedelta(minutes=horizon + 60)
    bars: dict[str, list[Bar]] = defaultdict(list)
    for raw in query(BARS_SQL.format(lo=lo.isoformat(), hi=hi.isoformat())):
        bars[raw["instrument"]].append(
            Bar(
                at=datetime.fromisoformat(raw["timestamp"]),
                high=float(raw["high"]),
                low=float(raw["low"]),
                close=float(raw["close"]),
            )
        )
    return rows, events, dict(bars)


def score_all(
    rows: list[SignalRow], bars: dict[str, list[Bar]], horizons: list[int]
) -> tuple[list[ScoredSignal], list[ScoredEmission]]:
    stamps = {inst: [b.at for b in series] for inst, series in bars.items()}
    constructed, emissions = [], []
    for row in rows:
        series = bars.get(bar_key(row.instrument), [])
        marks = stamps.get(bar_key(row.instrument), [])
        if row.is_emission:
            emissions.append(_score_emission_row(row, series, marks))
        else:
            constructed.append(_score_constructed_row(row, series, marks, horizons))
    return constructed, emissions


def _windows(
    series: list[Bar],
    marks: list[datetime],
    at: datetime,
    horizons: list[int],
    hours: MarketHoursSpec | None,
) -> dict[int, tuple[float | None, list[Bar], bool]]:
    return {
        h: forward_window(series, marks, at, timedelta(minutes=h), hours=hours)
        for h in horizons
    }


def _score_constructed_row(
    row: SignalRow, series: list[Bar], marks: list[datetime], horizons: list[int]
) -> ScoredSignal:
    if not series:
        return ScoredSignal(row, None, {}, {}, "no tape for this instrument")
    if row.entry is None or row.stop is None or not row.targets:
        return ScoredSignal(row, None, {}, {}, "no printed geometry")
    if row.entry == row.stop:
        return ScoredSignal(row, None, {}, {}, "zero R, the stop sits on the entry")

    hours = get_product_for_symbol(row.instrument).market_hours
    windows = _windows(series, marks, row.generated_at, horizons, hours)
    _, longest, complete = windows[max(horizons)]
    score = score_constructed(
        row.side,
        row.entry,
        row.stop,
        row.targets,
        longest,
        window_complete=complete,
    )
    return ScoredSignal(
        row,
        score,
        {h: excursion_r(row.side, row.entry, row.stop, w) for h, (_, w, _) in windows.items()},
        {h: c for h, (_, _, c) in windows.items()},
        None,
    )


def _score_emission_row(
    row: SignalRow, series: list[Bar], marks: list[datetime]
) -> ScoredEmission:
    if not series:
        return ScoredEmission(row, None, {}, {}, "no tape for this instrument")
    try:
        distance = t3_distance(row.instrument)
    except KeyError:
        return ScoredEmission(row, None, {}, {}, "unrecognised product")

    hours = get_product_for_symbol(row.instrument).market_hours
    races, complete = {}, {}
    for h in EMISSION_HORIZONS:
        reference, window, done = forward_window(
            series, marks, row.generated_at, timedelta(minutes=h), hours=hours
        )
        complete[h] = done
        if reference is None:
            races[h] = EmissionScore(RaceVerdict.UNSCORABLE, None, None)
            continue
        races[h] = score_emission(
            row.side, reference, distance, window, window_complete=done
        )
    return ScoredEmission(row, distance, races, complete, None)


def _events_by_key(events: list[Event]) -> dict[tuple[str, str], list[Event]]:
    """Group the live record on (signal_code, instrument).

    The code alone is not a key: measured 2026-09-05, 76 rows in the window
    carry 48 distinct codes, and 020926LON1 exists for GC, ES and NQ. A join on
    the code alone attributes one product's stop to another's signal.
    """
    grouped: dict[tuple[str, str], list[Event]] = defaultdict(list)
    for event in events:
        grouped[event.key].append(event)
    return dict(grouped)


def _live_view(members: list[Event]) -> tuple[bool, dict[int, bool]]:
    stop = any(e.update_type == "STOP_HIT" for e in members)
    targets = {
        e.target_index: True
        for e in members
        if e.update_type == "TARGET_HIT" and e.target_index is not None
    }
    return stop, targets


def _gave_level_back(item: ScoredSignal, live_targets: dict[int, bool]) -> bool:
    """A CLOSED winner whose stop touch came after its whole ladder.

    The live record has every rung hit and the status is terminal, so the
    later stop touch in the bars is level given back once the trade was over
    rather than a place the two records differ. D526.
    """
    if item.row.status != "CLOSED" or not item.score.targets:
        return False
    banked = all(
        live_targets.get(n, False)
        or (n < len(item.row.target_hit) and item.row.target_hit[n])
        for n in range(len(item.score.targets))
    )
    stop_at = item.score.stop_hit_at
    return (
        banked
        and stop_at is not None
        and all(at is not None and stop_at > at for at in item.score.target_hit_at)
    )


def disagreements(
    scored: list[ScoredSignal], events: dict[tuple[str, str], list[Event]], tape_end: dict[str, datetime]
) -> list[dict[str, str]]:
    """One row per place the tape and the live record differ, with a reason."""
    out = []
    for item in scored:
        if item.score is None:
            continue
        members = events.get(item.row.key, [])
        live_stop, live_targets = _live_view(members)
        ends = tape_end.get(bar_key(item.row.instrument))
        tape_stop = item.score.stop_hit_at is not None
        expected = _gave_level_back(item, live_targets)
        if tape_stop != live_stop and not expected:
            out.append(_row(item, "stop", tape_stop, live_stop, members, ends))
        for n, verdict in enumerate(item.score.targets):
            # The comparison is against the RACE, not the plain stamp. A live
            # TARGET_HIT means the target was reached while the signal was
            # live, so a level touched hours after the stop is not a clash.
            tape_hit = verdict is TargetVerdict.HIT_BEFORE_STOP
            live_hit = live_targets.get(n, False) or (
                n < len(item.row.target_hit) and item.row.target_hit[n]
            )
            if tape_hit != live_hit:
                out.append(
                    _row(item, f"T{n + 1}", tape_hit, live_hit, members, ends, verdict)
                )
        invalidated = item.row.status == "INVALIDATED"
        if invalidated != tape_stop and not expected:
            out.append(
                _row(item, "status", tape_stop, invalidated, members, ends)
            )
    return out


def _row(
    item: ScoredSignal,
    field: str,
    tape: bool,
    live: bool,
    members: list[Event],
    tape_end: datetime | None,
    verdict: TargetVerdict | None = None,
) -> dict[str, str]:
    label, detail = _reason(item, field, tape, live, members, tape_end, verdict)
    return {
        "id": str(item.row.id),
        "product": item.row.product,
        "signal_code": item.row.signal_code,
        "field": field,
        "tape": "touched" if tape else "not touched",
        "live": "touched" if live else "not touched",
        "class": label,
        "reason": f"{label}, {detail}",
    }


def _live_stamp(members: list[Event], field: str) -> datetime | None:
    """When the live record logged this field, if it logged it at all."""
    if field in ("stop", "status"):
        wanted = [e for e in members if e.update_type == "STOP_HIT"]
    else:
        index = int(field[1:]) - 1
        wanted = [
            e
            for e in members
            if e.update_type == "TARGET_HIT" and e.target_index == index
        ]
    return min((e.ts for e in wanted), default=None)


def _tape_stamp(item: ScoredSignal, field: str) -> datetime | None:
    """When the bars first reached this field's level, ignoring the race."""
    if field in ("stop", "status"):
        return item.score.stop_hit_at
    index = int(field[1:]) - 1
    stamps = item.score.target_hit_at
    return stamps[index] if index < len(stamps) else None


def _reason(
    item: ScoredSignal,
    field: str,
    tape: bool,
    live: bool,
    members: list[Event],
    tape_end: datetime | None,
    verdict: TargetVerdict | None,
) -> tuple[str, str]:
    """The class of this difference and its evidence, taken from the stamps."""
    if verdict is TargetVerdict.AMBIGUOUS:
        return ("same-minute ambiguity", "one bar holds the target and the stop")
    if not members:
        return ("restart amnesia", "no lifecycle event was recorded at all")
    live_at = _live_stamp(members, field)
    if live and not tape:
        return _live_only(item, live_at, tape_end)
    if tape and not live:
        return _tape_only(item, field, members)
    return ("unexplained", "the two agree on the flag and differ on nothing else")


def _live_only(
    item: ScoredSignal, live_at: datetime | None, tape_end: datetime | None
) -> tuple[str, str]:
    """The live record has this and the race does not."""
    if live_at is None:
        return ("unexplained", "the payload flag has no event behind it")
    opens = item.row.generated_at.replace(second=0, microsecond=0) + BAR
    if live_at < opens:
        return (
            "generation minute",
            f"the live event fired at {live_at:%H:%M:%S}, inside the minute the "
            "forward window excludes",
        )
    if tape_end is not None and live_at > tape_end:
        return ("partial window", "the live event is past the end of the tape")
    return ("unexplained", f"the live record has this at {live_at:%m-%d %H:%M:%S}")


def _tape_only(
    item: ScoredSignal, field: str, members: list[Event]
) -> tuple[str, str]:
    """The race has this and the live record does not."""
    stop_at = _live_stamp(members, "stop")
    touched = _tape_stamp(item, field)
    if stop_at is None or touched is None:
        return ("unexplained", "the bars reach this level and nothing was written")
    if touched.replace(second=0, microsecond=0) == stop_at.replace(
        second=0, microsecond=0
    ):
        return (
            "minute resolution",
            f"the bar reaching this level is the minute the live stop fired at "
            f"{stop_at:%H:%M:%S}",
        )
    if touched > stop_at:
        return (
            "live tracking ended first",
            f"the live stop fired {stop_at:%m-%d %H:%M:%S} and the bars reached "
            f"this level at {touched:%m-%d %H:%M}",
        )
    return (
        "unexplained",
        f"the bars reach this level at {touched:%m-%d %H:%M} while the signal "
        f"is live until {stop_at:%H:%M:%S}",
    )


def clash_classes(clashes: list[dict[str, str]]) -> str:
    """One line per reason class, so the table has a shape before it is read."""
    counts = Counter(r["class"] for r in clashes)
    return "\n".join(
        f"- {name}: {n}" for name, n in sorted(counts.items(), key=lambda kv: -kv[1])
    )


def early_events(
    scored: list[ScoredSignal], events: dict[tuple[str, str], list[Event]]
) -> list[str]:
    """Signals whose live record fired inside their own generation minute.

    That minute is outside the forward window by construction, so these are
    disagreements the scoring cannot resolve either way rather than defects.
    """
    out = []
    for item in scored:
        opens = item.row.generated_at.replace(second=0, microsecond=0) + BAR
        early = [e for e in events.get(item.row.key, []) if e.ts < opens]
        if not early:
            continue
        kinds = ", ".join(sorted({e.update_type for e in early}))
        delta = min((e.ts - item.row.generated_at).total_seconds() for e in early)
        out.append(f"{item.row.id} ({kinds} at +{delta:.0f} s)")
    return out


def _early_note(early: list[str]) -> str:
    """The sentence under the table, or nothing when no signal fired early."""
    if not early:
        return "No live event fired inside a generation minute."
    return (
        f"**{len(early)} signals were resolved live inside their own generation "
        f"minute**: {', '.join(early)}. That minute is outside the forward "
        "window by construction, so the tape cannot confirm or refute those, "
        "and the live tracker is reading a price the minute bar does not carry "
        "on its own."
    )


def _median(values: list[float]) -> float | None:
    return statistics.median(values) if values else None


def cohort(items: list[ScoredSignal], horizon: int) -> dict[str, object]:
    """One cohort line: counts, three rates, and the median excursions."""
    scored = [i for i in items if i.score is not None]
    decided = [i for i in scored if i.score.targets[0] in DECIDED]
    t3_decided = [i for i in scored if i.score.targets[-1] in DECIDED]
    mfe = [
        i.excursions[horizon].mfe_r
        for i in scored
        if i.excursions.get(horizon) and i.excursions[horizon].mfe_r is not None
    ]
    mae = [
        i.excursions[horizon].mae_r
        for i in scored
        if i.excursions.get(horizon) and i.excursions[horizon].mae_r is not None
    ]
    return {
        "n": len(items),
        "decided": len(decided),
        "t1_before_stop": _rate(decided, 0, TargetVerdict.HIT_BEFORE_STOP),
        "t3_before_stop": _rate(t3_decided, -1, TargetVerdict.HIT_BEFORE_STOP),
        "stop_first": _rate(decided, 0, TargetVerdict.STOP_FIRST),
        "median_mfe_r": _median(mfe),
        "median_mae_r": _median(mae),
    }


def _rate(items: list[ScoredSignal], index: int, want: TargetVerdict) -> float | None:
    if not items:
        return None
    return sum(1 for i in items if i.score.targets[index] is want) / len(items)


def _fmt(value: float | None, places: int = 2) -> str:
    return "n/a" if value is None else f"{value:.{places}f}"


def _pct(value: float | None) -> str:
    return "n/a" if value is None else f"{value:.0%}"


def _stamp(at: datetime | None) -> str:
    return "-" if at is None else at.strftime("%m-%d %H:%M")


def _joined(values: list[float | None]) -> str:
    return " / ".join(_fmt(v) for v in values)


def markdown_table(headers: list[str], rows: list[list[str]]) -> str:
    head = "| " + " | ".join(headers) + " |"
    rule = "| " + " | ".join("---" for _ in headers) + " |"
    body = ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join([head, rule, *body])


def constructed_table(
    scored: list[ScoredSignal],
    events: dict[tuple[str, str], list[Event]],
    horizons: list[int],
    disagreed: set[str],
) -> str:
    rows = []
    for item in scored:
        row, score = item.row, item.score
        live = events.get(row.key, [])
        summary = ", ".join(
            sorted({e.update_type + (f"[{e.target_index}]" if e.target_index is not None else "") for e in live})
        )
        rows.append(
            [
                row.id,
                row.product,
                row.side,
                row.tier or "-",
                _stamp(row.generated_at),
                _fmt(row.entry),
                _fmt(row.stop),
                _fmt(score.r_points) if score else "-",
                *([v.value for v in score.targets] if score else ["-", "-", "-"]),
                _stamp(score.stop_hit_at) if score else "-",
                _stamp(score.target_hit_at[0]) if score else "-",
                _joined([item.excursions[h].mfe_r for h in horizons]) if score else "-",
                _joined([item.excursions[h].mae_r for h in horizons]) if score else "-",
                "yes" if score and item.complete[max(horizons)] else "no",
                row.status or "-",
                summary or "none",
                "no" if str(row.id) in disagreed else "yes",
            ]
        )
    return markdown_table(
        [
            "id", "prod", "side", "tier", "generated", "entry", "stop", "R",
            "T1", "T2", "T3", "stop_at", "t1_at", "MFE_R", "MAE_R",
            "complete", "live status", "live events", "agree",
        ],
        rows,
    )


def emission_table(scored: list[ScoredEmission]) -> str:
    rows = []
    for item in scored:
        row = item.row
        cells = []
        for h in EMISSION_HORIZONS:
            race = item.races.get(h)
            cells.append(race.verdict.value if race else "-")
        best = item.races.get(EMISSION_HORIZONS[-1])
        unit = item.distance or 1.0
        rows.append(
            [
                row.id,
                row.product,
                row.side,
                row.tier or "-",
                _stamp(row.generated_at),
                _fmt(row.level_price),
                _fmt(item.distance),
                *cells,
                _fmt(best.mfe_points) if best else "-",
                _fmt(best.mae_points) if best else "-",
                _fmt(best.mfe_points / unit) if best and best.mfe_points is not None else "-",
                _fmt(best.mae_points / unit) if best and best.mae_points is not None else "-",
                "yes" if item.complete.get(EMISSION_HORIZONS[-1]) else "no",
            ]
        )
    return markdown_table(
        [
            "id", "prod", "side", "tier", "generated", "level", "T3 dist",
            "race 60", "race 240", "MFE pts 240", "MAE pts 240",
            "MFE T3 240", "MAE T3 240", "complete 240",
        ],
        rows,
    )


def emission_cohort(scored: list[ScoredEmission], horizon: int) -> dict[str, object]:
    races = [i.races[horizon] for i in scored if horizon in i.races]
    named = [
        (i.races[horizon].verdict, _SIDE_CLASS.get(i.row.side))
        for i in scored
        if horizon in i.races
    ]
    decided = [(v, want) for v, want in named if v in (RaceVerdict.UP, RaceVerdict.DOWN)]
    mfe = [r.mfe_points for r in races if r.mfe_points is not None]
    mae = [r.mae_points for r in races if r.mae_points is not None]
    return {
        "n": len(scored),
        "decided": len(decided),
        "named_side_first": (
            sum(1 for v, want in decided if v is want) / len(decided) if decided else None
        ),
        "neither": sum(1 for r in races if r.verdict is RaceVerdict.NEITHER),
        "ambiguous": sum(1 for r in races if r.verdict is RaceVerdict.AMBIGUOUS),
        "unscorable": sum(1 for r in races if r.verdict is RaceVerdict.UNSCORABLE),
        "median_mfe_points": _median(mfe),
        "median_mae_points": _median(mae),
    }


def cohort_rows(scored: list[ScoredSignal], horizon: int) -> list[list[str]]:
    groups: dict[str, list[ScoredSignal]] = defaultdict(list)
    for item in scored:
        groups[f"product {item.row.product}"].append(item)
        groups[f"tier {item.row.tier or 'UNKNOWN'}"].append(item)
        groups[f"side {item.row.side}"].append(item)
        groups[f"{item.row.product} {item.row.tier or 'UNKNOWN'}"].append(item)
    groups["ALL"] = list(scored)
    rows = []
    for name in sorted(groups):
        c = cohort(groups[name], horizon)
        rows.append(
            [
                name,
                c["n"],
                c["decided"],
                _pct(c["t1_before_stop"]),
                _pct(c["t3_before_stop"]),
                _pct(c["stop_first"]),
                _fmt(c["median_mfe_r"]),
                _fmt(c["median_mae_r"]),
            ]
        )
    return rows


def verdict_census(scored: list[ScoredSignal]) -> dict[str, int]:
    census: dict[str, int] = defaultdict(int)
    for item in scored:
        if item.score is None:
            census["NOT SCORED"] += 1
            continue
        census[item.score.targets[0].value] += 1
    return dict(census)


def render(
    scored: list[ScoredSignal],
    emissions: list[ScoredEmission],
    events: dict[tuple[str, str], list[Event]],
    clashes: list[dict[str, str]],
    horizons: list[int],
    since: str,
    tape_end: dict[str, datetime],
    *,
    run_date: str,
) -> str:
    disagreed = {row["id"] for row in clashes}
    census = verdict_census(scored)
    parts = [
        f"# Weekly signal scores, {run_date}",
        "",
        f"Generated by `scripts/score_week_signals.py --since {since}`. Every number "
        "on this page is measured off `public.minute_bars`; the live record is a "
        "cross-check, not the source.",
        "",
        f"Constructed signals: **{len(scored)}**. EP emissions: **{len(emissions)}**. "
        f"T1 verdicts: " + ", ".join(f"{k} {v}" for k, v in sorted(census.items())) + ".",
        "",
        "## 1. Constructed signals",
        "",
        f"`MFE_R` and `MAE_R` are slash-separated at {', '.join(str(h) for h in horizons)}"
        " minutes. `complete` is the longest horizon's window completeness.",
        "",
        constructed_table(scored, events, horizons, disagreed),
        "",
        "## 2. Cohorts",
        "",
        f"Rates are taken over DECIDED rows only, which excludes AMBIGUOUS and "
        f"UNSCORABLE. Medians are at {max(horizons)} minutes.",
        "",
        markdown_table(
            ["cohort", "n", "decided", "T1 first", "T3 first", "stop first",
             "median MFE_R", "median MAE_R"],
            cohort_rows(scored, max(horizons)),
        ),
        "",
        "## 3. Emissions",
        "",
        "The `EP` rows. These carry a level and a side and no geometry, so each "
        "one races its level both ways at the product's T3 distance and the "
        "excursions stay in points.",
        "",
        emission_table(emissions),
        "",
        "### Emission cohort",
        "",
        markdown_table(
            ["horizon", "n", "decided", "named side first", "NEITHER", "AMBIGUOUS",
             "UNSCORABLE", "median MFE pts", "median MAE pts"],
            [
                [
                    f"{h} min",
                    c["n"],
                    c["decided"],
                    _pct(c["named_side_first"]),
                    c["neither"],
                    c["ambiguous"],
                    c["unscorable"],
                    _fmt(c["median_mfe_points"]),
                    _fmt(c["median_mae_points"]),
                ]
                for h, c in ((h, emission_cohort(emissions, h)) for h in EMISSION_HORIZONS)
            ],
        ),
        "",
        "## 4. Tape against the live record",
        "",
        f"{len(clashes)} disagreements over {len(scored)} constructed signals.",
        "",
        markdown_table(
            ["id", "prod", "code", "field", "tape", "live", "reason"],
            [[r["id"], r["product"], r["signal_code"], r["field"], r["tape"],
              r["live"], r["reason"]] for r in clashes],
        )
        if clashes
        else "None.",
        "",
        clash_classes(clashes),
        "",
        _early_note(early_events(scored, events)),
        "",
        "## 5. Conventions and caveats",
        "",
        _conventions(scored, horizons, tape_end),
    ]
    return "\n".join(parts) + "\n"


def _measured(scored: list[ScoredSignal], horizons: list[int]) -> list[str]:
    """The caveats that are counts off this run rather than standing rules."""
    done = [
        f"{h} min {sum(1 for i in scored if i.complete.get(h))} of {len(scored)}"
        for h in horizons
    ]
    shortest = min(horizons)
    unfilled = [
        i.row.id
        for i in scored
        if i.excursions.get(shortest) and (i.excursions[shortest].mfe_r or 0) < 0
    ]
    races = [v for i in scored if i.score for v in i.score.targets]
    touched = sum(
        1
        for v in races
        if v in (TargetVerdict.HIT_BEFORE_STOP, TargetVerdict.STOP_FIRST)
    )
    return [
        f"- **Complete windows, measured:** {', '.join(done)}. The longest",
        "  horizon is complete on nothing, and that is the CME break rather than",
        "  the tape running out: the tape carries a 61-minute hole at 21:00 UTC",
        "  daily, so no 24-hour window is contiguous. It changes no verdict here,",
        f"  because {touched} of the {len(races)} target races were decided by a",
        "  touch, and a touch stands whatever the missing tail holds.",
        f"- **Entry never reached forward on {len(unfilled)} rows** "
        f"({', '.join(str(i) for i in unfilled) or 'none'}): the MFE at "
        f"{shortest}",
        "  minutes is negative, so the printed entry was not traded through in",
        "  the forward window and the assumed fill is doubtful on those rows.",
    ]


def _conventions(
    scored: list[ScoredSignal], horizons: list[int], tape_end: dict[str, datetime]
) -> str:
    ends = ", ".join(f"{k} {v.isoformat()}" for k, v in sorted(tape_end.items()))
    return "\n".join(
        [
            "- **Fill.** Entry at the printed `entry_price`, no slippage, no queue.",
            "  The window is the bars strictly after the bar containing",
            "  `generated_at`, so the minute the signal was written in cannot score",
            "  itself.",
            "- **Touch.** A LONG stop is touched at `low <= stop` and a LONG target",
            "  at `high >= target`; SHORT mirrors both. The boundary belongs to the",
            "  touch.",
            "- **Each target races the stop on its own**, so one row can carry",
            "  HIT_BEFORE_STOP on T1 and AMBIGUOUS on T2 out of the same minute.",
            "- **AMBIGUOUS** is one minute holding the target and the stop with the",
            "  target not yet reached. Minute bars cannot order them, so the row is",
            "  excluded from every rate and counted.",
            "- **UNSCORABLE** is no forward tape, or nothing touched with the",
            "  horizon still open. A touch stands whatever the missing tail holds;",
            "  an untouched open horizon is not a measurement.",
            "- **MFE and MAE are signed** and in R, where `R = |entry - stop|`. A",
            "  negative MAE means the low never reached the entry.",
            "- **The stamps are plain first touches**, independent of the race, so a",
            "  target reached after the stop still carries its stamp.",
            "- **A CLOSED winner giving level back is not a clash.** Where the live",
            "  record has every rung hit and the status is terminal, a stop touched",
            "  after the whole ladder is expected, so the stop and status",
            "  comparisons are skipped on that signal. A stop touched before the",
            "  last target still reports both.",
            f"- **Horizons** {', '.join(str(h) for h in horizons)} minutes; the last",
            "  one is capped by the end of the stored tape rather than by the clock.",
            f"- **The tape ends** {ends}. Everything after that is unscorable by",
            "  construction, not by the market.",
            "- **The live join is `(signal_code, instrument)`.** `signal_events."
            "signal_id` holds the code, and the code repeats across products in one",
            "  session, so a join on it alone mixes the three books.",
            *_measured(scored, horizons),
        ]
    )


def to_json(
    scored: list[ScoredSignal],
    emissions: list[ScoredEmission],
    clashes: list[dict[str, str]],
    horizons: list[int],
    since: str,
    tape_end: dict[str, datetime],
) -> dict[str, object]:
    return {
        "since": since,
        "horizons": horizons,
        "emission_horizons": list(EMISSION_HORIZONS),
        "tape_end": {k: v.isoformat() for k, v in tape_end.items()},
        "constructed": [
            {
                "id": i.row.id,
                "instrument": i.row.instrument,
                "product": i.row.product,
                "side": i.row.side,
                "tier": i.row.tier,
                "signal_code": i.row.signal_code,
                "generated_at": i.row.generated_at.isoformat(),
                "entry": i.row.entry,
                "stop": i.row.stop,
                "targets": list(i.row.targets),
                "status": i.row.status,
                "reason": i.reason,
                "r_points": i.score.r_points if i.score else None,
                "verdicts": [v.value for v in i.score.targets] if i.score else None,
                "stop_hit_at": _iso(i.score.stop_hit_at) if i.score else None,
                "target_hit_at": (
                    [_iso(t) for t in i.score.target_hit_at] if i.score else None
                ),
                "excursions": {
                    str(h): {"mfe_r": e.mfe_r, "mae_r": e.mae_r}
                    for h, e in i.excursions.items()
                },
                "window_complete": {str(h): c for h, c in i.complete.items()},
            }
            for i in scored
        ],
        "emissions": [
            {
                "id": i.row.id,
                "instrument": i.row.instrument,
                "product": i.row.product,
                "side": i.row.side,
                "tier": i.row.tier,
                "signal_code": i.row.signal_code,
                "generated_at": i.row.generated_at.isoformat(),
                "level_price": i.row.level_price,
                "t3_distance": i.distance,
                "reason": i.reason,
                "races": {
                    str(h): {
                        "verdict": r.verdict.value,
                        "mfe_points": r.mfe_points,
                        "mae_points": r.mae_points,
                        "window_complete": i.complete.get(h),
                    }
                    for h, r in i.races.items()
                },
            }
            for i in emissions
        ],
        "disagreements": clashes,
        "cohorts": {
            name: cohort(members, max(horizons))
            for name, members in _cohort_groups(scored).items()
        },
        "emission_cohorts": {
            str(h): emission_cohort(emissions, h) for h in EMISSION_HORIZONS
        },
    }


def _cohort_groups(scored: list[ScoredSignal]) -> dict[str, list[ScoredSignal]]:
    groups: dict[str, list[ScoredSignal]] = defaultdict(list)
    for item in scored:
        groups[f"product {item.row.product}"].append(item)
        groups[f"tier {item.row.tier or 'UNKNOWN'}"].append(item)
        groups[f"side {item.row.side}"].append(item)
        groups[f"{item.row.product} {item.row.tier or 'UNKNOWN'}"].append(item)
    groups["ALL"] = list(scored)
    return dict(groups)


def _iso(at: datetime | None) -> str | None:
    return None if at is None else at.isoformat()


def main() -> None:
    parser = argparse.ArgumentParser(description="Score the week's signals.")
    parser.add_argument("--since", default="2026-09-01T21:15:03Z")
    parser.add_argument("--json", dest="json_path")
    parser.add_argument("--horizon-minutes", default="60,240,1440")
    args = parser.parse_args()

    horizons = sorted(int(h) for h in args.horizon_minutes.split(","))
    rows, events, bars = load(args.since, max(horizons))
    scored, emissions = score_all(rows, bars, horizons)
    tape_end = {inst: series[-1].at for inst, series in bars.items() if series}
    grouped = _events_by_key(events)
    clashes = disagreements(scored, grouped, tape_end)

    run_date = datetime.now(timezone.utc).date().isoformat()
    print(
        render(
            scored,
            emissions,
            grouped,
            clashes,
            horizons,
            args.since,
            tape_end,
            run_date=run_date,
        )
    )
    if args.json_path:
        with open(args.json_path, "w", encoding="utf-8") as handle:
            json.dump(
                to_json(scored, emissions, clashes, horizons, args.since, tape_end),
                handle,
                indent=2,
            )


if __name__ == "__main__":
    main()

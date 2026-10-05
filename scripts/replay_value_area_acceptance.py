#!/usr/bin/env python3
"""Replay the value-area acceptance tracker over stored tape. READ-ONLY.

Layer 2, leg L2e of ``tasks/vp-upgrade-implementation-2026-09-22.md``. The
measurement lives in two modules this script only drives: ``acceptance_replay``
segments and runs the real tracker over ``Session`` objects, and
``acceptance_scoring`` scores the runs against the tape that followed. Nothing
here reimplements either half, and no phase writes to the database.

The phases run in order because each one's verdict is the next one's
precondition: ``parity`` says the live code and the replay agree at all, ``fit``
may not start until parity passed, and ``holdout`` may not start until the fit
is committed and unchanged. Those two refusals are I16 and I17, not politeness.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import math
import os
import subprocess
import sys
from collections import defaultdict
from collections.abc import Callable, Iterable, Sequence
from dataclasses import asdict, dataclass
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

from booksmart.config import load_heatmap_config, load_volume_profile_config  # noqa: E402
from booksmart.indicators.volume_profile.acceptance import COUNT_RULES  # noqa: E402
from booksmart.indicators.volume_profile.tracker import VolumeProfileTracker  # noqa: E402
from booksmart.products import get_product  # noqa: E402
from booksmart.products.templates import load_template, template_path_by_product  # noqa: E402
from booksmart.research.acceptance_replay import (  # noqa: E402
    AWAY,
    KINDS,
    NEW_YORK,
    VERDICT_KINDS,
    EpisodeKey,
    Print,
    ReplayMismatch,
    ReplayResult,
    Run,
    Session,
    TapeMinute,
    accepted_at,
    cme_day,
    cross_check,
    match_parity,
    near_matches,
    prints_from_bar,
    replay,
    segment_runs,
)
from booksmart.research.acceptance_scoring import (  # noqa: E402
    DISTANCE,
    GRID_CLOSES,
    GRID_Q,
    NQ_SENSITIVITY,
    Cell,
    Tally,
    absolute_floors,
    base_rate,
    best_cell,
    hourly_up_rate,
    kind_verdict,
    minute_volume_medians,
    product_verdict,
    race_table,
    reclaims,
    scored_runs,
    share_floor_at,
    tally,
)
from booksmart.research.episode_outcomes import Bar  # noqa: E402
from scripts.replay_ledger import load_bars, parse_stamp, product_of, query  # noqa: E402

PHASES = ("parity", "fit", "holdout", "r8", "bar")
PRODUCTS = ("GC", "ES", "NQ")
FORMS = ("absolute", "share")
DEFAULT_OUT = "tasks/vp-acceptance-replay"

PARITY_FIRST_DAY = date(2026, 9, 2)
BAR_FIRST_DAY = date(2026, 7, 1)
HOLDOUT_FIRST_DAY = date(2026, 9, 18)
FIT_DAYS = {
    "GC": (date(2026, 9, 2), date(2026, 9, 17)),
    "ES": (date(2026, 9, 2), date(2026, 9, 11)),
    "NQ": (date(2026, 9, 2), date(2026, 9, 11)),
}
FIT_CONTRACT = {"GC": None, "ES": "U6", "NQ": "U6"}
HOLDOUT_CONTRACT = {"GC": None, "ES": "Z6", "NQ": "Z6"}
ARM_CLOSES = 2
ARM_FLOOR = 150
MIN_DECIDED = 30
PARITY_MARK = 0.90
AGREEMENT_MARK = 0.90
SIGNAL_WINDOW = timedelta(minutes=30)
MINUTE = timedelta(minutes=1)
# The plan's premise 12: the WAIT count, and when it was measured.
R8_PREMISE_AT = datetime(2026, 9, 22, 22, 8, tzinfo=timezone.utc)
R8_PREMISE_WAITS = 15
TOP_CELLS = 5
CROSS_CHECK_LINE = "cross-check: zero mismatches for every kind and rule"

PRINTS_SQL = """
COPY (SELECT instrument, date_trunc('minute', ts) AS minute, price, sum(volume) AS volume
      FROM public.trades
      WHERE ts >= '{start}' AND ts < '{end}' AND volume > 0 AND left(instrument, 2) = '{root}'
      GROUP BY 1, 2, 3 ORDER BY 1, 2, 3) TO STDOUT WITH CSV HEADER
"""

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

CLOSES_SQL = """
COPY (SELECT instrument, date_trunc('minute', ts) AS minute,
             (array_agg(price ORDER BY ts DESC,
                CASE WHEN trade_id ~ '^[A-Z0-9]+:[0-9]+:[0-9]+$'
                     THEN split_part(trade_id, ':', 3)::bigint END DESC NULLS LAST))[1] AS close
      FROM public.trades
      WHERE source = 'live' AND ts >= '{start}' AND ts < '{end}'
        AND left(instrument, 2) = '{root}'
      GROUP BY 1, 2 ORDER BY 1, 2) TO STDOUT WITH CSV HEADER
"""

BARS_SQL = """
COPY (SELECT instrument, timestamp AS minute, high, low, close, volume
      FROM public.minute_bars
      WHERE timestamp >= '{start}' AND timestamp < '{end}' AND left(instrument, 2) = '{root}'
      ORDER BY 1, 2) TO STDOUT WITH CSV HEADER
"""

STORED_EPISODES_SQL = """
COPY (SELECT instrument, side, verdict, opened_at FROM public.pattern_episodes
      WHERE episode_type = 'BREAK_ACCEPT' AND opened_at >= '2026-09-02T00:00Z'
      ORDER BY opened_at) TO STDOUT WITH CSV HEADER
"""

WAITS_SQL = """
COPY (SELECT instrument, generated_at FROM booksmart_data.staging_mech_directives
      WHERE generated_at >= '2026-09-01T00:00Z'
        AND rules_fired LIKE '%overextension from value%'
      ORDER BY generated_at) TO STDOUT WITH CSV HEADER
"""

SIGNALS_SQL = """
COPY (SELECT s.id, s.signal_code, s.instrument, s.signal_type, s.generated_at,
             s.payload->>'entry_price' AS entry, s.payload->>'stop_loss' AS stop,
             s.payload->'targets'->0->>'price' AS target1,
             e.ts, e.update_type, e.target_index
      FROM booksmart_data.signals s
      LEFT JOIN booksmart_data.signal_events e
        ON e.signal_id = s.signal_code AND e.instrument = s.instrument
      WHERE s.generated_at >= '2026-09-01T00:00Z'
      ORDER BY s.id, e.ts) TO STDOUT WITH CSV HEADER
"""


def assemble_sessions(
    print_rows: list[dict[str, str]],
    close_rows: list[dict[str, str]],
    bar_rows: list[dict[str, str]],
) -> list[Session]:
    """One CME day per kept instrument, with every minute of its tape.

    A minute's close is the live one where there is one and the bar's
    otherwise, so a minute with no live trade is still judged, and a minute with
    neither is profile-only.
    """
    printed: dict[tuple[str, datetime], list[Print]] = defaultdict(list)
    for row in print_rows:
        printed[(row["instrument"], parse_stamp(row["minute"]))].append(
            Print(float(row["price"]), int(row["volume"]))
        )
    closes: dict[tuple[str, datetime], tuple[float, bool]] = {}
    for row in bar_rows:
        closes[(row["instrument"], parse_stamp(row["minute"]))] = (float(row["close"]), False)
    for row in close_rows:
        closes[(row["instrument"], parse_stamp(row["minute"]))] = (float(row["close"]), True)

    groups: dict[tuple[date, str], dict[datetime, TapeMinute]] = defaultdict(dict)
    for key in set(printed) | set(closes):
        instrument, start = key
        close, live = closes.get(key, (None, False))
        groups[(cme_day(start), instrument)][start] = TapeMinute(
            start, close, live, tuple(printed.get(key, ()))
        )
    sessions, dropped = _busiest_by_day(groups)
    _report_dropped(sessions, dropped)
    return sessions


def assemble_bar_sessions(bar_rows: list[dict[str, str]], tick: float) -> list[Session]:
    """The same sessions, with each bar's volume spread over its own tick grid.

    Every minute is ``live=False``, so the bar tier judges bars and never claims
    a live trade it cannot see.
    """
    groups: dict[tuple[date, str], dict[datetime, TapeMinute]] = defaultdict(dict)
    for row in bar_rows:
        start, close = parse_stamp(row["minute"]), float(row["close"])
        groups[(cme_day(start), row["instrument"])][start] = TapeMinute(
            start,
            close,
            False,
            prints_from_bar(float(row["low"]), float(row["high"]), int(row["volume"]), close, tick),
        )
    sessions, dropped = _busiest_by_day(groups)
    _report_dropped(sessions, dropped)
    return sessions


def _minute_volume(minutes: dict[datetime, TapeMinute]) -> int:
    return sum(printed.volume for minute in minutes.values() for printed in minute.prints)


def _busiest_by_day(
    groups: dict[tuple[date, str], dict[datetime, TapeMinute]],
) -> tuple[list[Session], int]:
    """One session per CME day, on the instrument that traded the most that day.

    ``max`` over ``(volume, instrument)`` is what sends a tie to the name that
    sorts last, so two contracts of one day can never both be replayed. Bar
    minutes carry their own volume into the prints, so the same total is the
    bar tier's rule.
    """
    by_day: dict[date, list[tuple[int, str]]] = defaultdict(list)
    for (day, instrument), minutes in groups.items():
        by_day[day].append((_minute_volume(minutes), instrument))
    sessions, dropped = [], 0
    for day in sorted(by_day):
        _, instrument = max(by_day[day])
        dropped += len(by_day[day]) - 1
        minutes = groups[(day, instrument)]
        ordered = tuple(minutes[start] for start in sorted(minutes))
        sessions.append(Session(instrument, day, ordered))
    return sessions, dropped


def _report_dropped(sessions: list[Session], dropped: int) -> None:
    print(
        f"{len(sessions)} sessions kept, {dropped} instrument-days dropped for volume",
        file=sys.stderr,
    )


def current_cme_day_start(now: datetime) -> datetime:
    """The last 17:00 New York at or before ``now``, in UTC.

    A phase ends its window there, so a run reads only CME days that closed
    before it started and never scores a session still in progress.
    """
    local = now.astimezone(NEW_YORK)
    start = datetime.combine(local.date(), time(17, 0), tzinfo=NEW_YORK)
    if start > now:
        start -= timedelta(days=1)
    return start.astimezone(timezone.utc)


def live_profile_factory(product_id: str) -> Callable[[], VolumeProfileTracker]:
    """A tracker built exactly as the product's own service builds one.

    ``main.py`` reads the template off the profile, loads the heatmap with the
    product's tick, and hands the profile config to the tracker. The parity
    phase is only a control while that build is the shipped one.
    """
    spec = get_product(product_id)
    template = load_template(template_path_by_product()[product_id])
    heatmap = load_heatmap_config(template, tick_size=spec.tick_size)
    profile = load_volume_profile_config(template)

    def build() -> VolumeProfileTracker:
        return VolumeProfileTracker.from_heatmap_config(heatmap, vp_config=profile, event_bus=None)

    return build


def parity_universe(
    stored: list[EpisodeKey], sessions: list[Session]
) -> tuple[list[EpisodeKey], list[EpisodeKey]]:
    """The stored rows the replay reached, and the rest.

    Reached means the episode's own CME day was replayed on its own
    instrument; a row on a day the replay never reached cannot be a miss.
    """
    reached = {(session.instrument, session.day) for session in sessions}
    inside: list[EpisodeKey] = []
    outside: list[EpisodeKey] = []
    for key in stored:
        hit = (key.instrument, cme_day(key.minute)) in reached
        (inside if hit else outside).append(key)
    return inside, outside


def precision_eligible(
    key: EpisodeKey,
    spans: dict[str, tuple[datetime, datetime]],
    live_minutes: set[tuple[str, datetime]],
) -> bool:
    """Whether a replayed episode is inside the instrument's stored span.

    Both halves are needed: outside the span the live code was not running for
    that instrument, and a minute with no live trade is one it never judged.
    """
    span = spans.get(key.instrument)
    if span is None or not span[0] <= key.minute <= span[1]:
        return False
    return (key.instrument, key.minute) in live_minutes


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


def overflow_spans(rows: Sequence[dict[str, str]]) -> list[tuple[datetime, datetime]]:
    """The spans in which the live profile had lost trades to a full queue.

    Each row is one change of the drop counter. A rise opens a span at the
    minute of the sample before it; a fall is a process start, which closes
    the span and, if the counter restarted above zero, opens the next. No span
    outlives the CME day it opened in.
    """
    spans: list[tuple[datetime, datetime]] = []
    opened: datetime | None = None

    def day_end(start: datetime) -> datetime:
        return _day_start(cme_day(start) + timedelta(days=1))

    for row in rows:
        before, now = parse_stamp(row["prev_time"]), parse_stamp(row["time"])
        prev, value = float(row["prev"]), float(row["value"])
        if opened is not None and now >= day_end(opened):
            spans.append((opened, day_end(opened)))
            opened = None
        if value > prev and opened is None:
            opened = _floored(before)
        elif value < prev:
            if opened is not None:
                spans.append((opened, now))
                opened = None
            if value > 0:
                opened = _floored(before)
    if opened is not None:
        spans.append((opened, day_end(opened)))
    return spans


def outside_spans(
    keys: Sequence[EpisodeKey], spans: Sequence[tuple[datetime, datetime]]
) -> list[EpisodeKey]:
    """The keys whose minute lies in no span, in their input order."""
    return [
        key for key in keys if not any(start <= key.minute < end for start, end in spans)
    ]


def judged_parity(
    stored: Sequence[EpisodeKey],
    replayed: Sequence[EpisodeKey],
    sessions: Sequence[Session],
    overflow: Sequence[tuple[datetime, datetime]],
) -> tuple[ParityScore, ParityScore]:
    """Parity on every key, then on the keys outside the overflow spans (D626).

    The stored span is read off the unfiltered stored keys on purpose: it says
    when the live code ran for an instrument, and an overflow doesn't change that.
    """
    spans = _spans(stored)
    raw = parity_score(stored, replayed, sessions, spans)
    judged = parity_score(
        outside_spans(stored, overflow), outside_spans(replayed, overflow), sessions, spans
    )
    return raw, judged


# ------------------------------------------------------------------ windows


def _day_start(day: date) -> datetime:
    """The UTC instant a CME day opens, which is 17:00 New York the day before."""
    local = datetime.combine(day - timedelta(days=1), time(17, 0), tzinfo=NEW_YORK)
    return local.astimezone(timezone.utc)


def _window(first: date, last: date) -> tuple[datetime, datetime]:
    return _day_start(first), _day_start(last + timedelta(days=1))


def _stamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def _floored(moment: datetime) -> datetime:
    return moment.replace(second=0, microsecond=0)


def _on_contract(instrument: str, contract: str | None) -> bool:
    return contract is None or instrument.endswith(contract)


def _for_contract(rows: list[dict[str, str]], contract: str | None) -> list[dict[str, str]]:
    """The rows on the one contract a window is scoped to, or all of them."""
    return rows if contract is None else [row for row in rows if _on_contract(row["instrument"], contract)]


def _selected(args: argparse.Namespace) -> list[str]:
    return list(PRODUCTS) if args.product == "all" else [args.product]


# ------------------------------------------------------------------ loading


def _tape(product: str, window: tuple[datetime, datetime]) -> tuple[list, list, list]:
    filled = {
        "root": product,
        "start": _stamp(window[0]),
        "end": _stamp(window[1]),
    }
    return (
        query(PRINTS_SQL.format(**filled)),
        query(CLOSES_SQL.format(**filled)),
        query(BARS_SQL.format(**filled)),
    )


def _bar_rows(product: str, window: tuple[datetime, datetime]) -> list[dict[str, str]]:
    filled = {
        "root": product,
        "start": _stamp(window[0]),
        "end": _stamp(window[1]),
    }
    return query(BARS_SQL.format(**filled))


def _overflow_rows(product: str, window: tuple[datetime, datetime]) -> list[dict[str, str]]:
    filled = {"product": product, "start": _stamp(window[0]), "end": _stamp(window[1])}
    return query(OVERFLOW_SQL.format(**filled))


async def _replay(
    product: str, window: tuple[datetime, datetime], contract: str | None
) -> tuple[list[Session], ReplayResult]:
    """One product's sessions over one window, driven through the real tracker."""
    prints, closes, bars = _tape(product, window)
    sessions = assemble_sessions(
        _for_contract(prints, contract),
        _for_contract(closes, contract),
        _for_contract(bars, contract),
    )
    return sessions, await replay(sessions, live_profile_factory(product))


async def _bar_replay(
    product: str, window: tuple[datetime, datetime]
) -> tuple[list[Session], ReplayResult]:
    """One product's window replayed from its bars alone, which is the bar tier."""
    sessions = assemble_bar_sessions(_bar_rows(product, window), get_product(product).tick_size)
    return sessions, await replay(sessions, live_profile_factory(product))


def _guard_cross_check(product: str, result: ReplayResult) -> str:
    """Exit 1, naming the arm whose published events disagree with its minutes.

    Returns the line a report prints to say the cross-check found no mismatch.
    """
    try:
        cross_check(result)
    except ReplayMismatch as mismatch:
        print(f"{product}: cross-check failed, {mismatch}")
        raise SystemExit(1) from mismatch
    return CROSS_CHECK_LINE


def _race_series(
    bars: dict[str, list[Bar]], product: str, contract: str | None
) -> tuple[list[Bar], list[datetime]]:
    series = [
        bar
        for instrument, rows in bars.items()
        if product_of(instrument) == product and _on_contract(instrument, contract)
        for bar in rows
    ]
    series.sort(key=lambda bar: bar.at)
    return series, [bar.at for bar in series]


def _races(
    product: str,
    window: tuple[datetime, datetime],
    minutes: Sequence,
    distance: float,
    contract: str | None,
) -> dict:
    """Every judged minute's race, on this product's own distance and hours."""
    series, stamps = _race_series(load_bars(_stamp(window[0])), product, contract)
    return race_table(
        series,
        stamps,
        [minute.start for minute in minutes],
        distance,
        get_product(product).market_hours,
    )


# ------------------------------------------------------------------- report


def _git(*arguments: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["git", *arguments],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def _profile_config(product: str) -> str:
    spec = get_product(product)
    template = load_template(template_path_by_product()[product])
    return json.dumps(
        {
            "tick_size": spec.tick_size,
            "heatmap": asdict(load_heatmap_config(template, tick_size=spec.tick_size)),
            "volume_profile": asdict(load_volume_profile_config(template)),
        },
        indent=2,
        sort_keys=True,
    )


def _header(title: str, products: Sequence[str], window: tuple[datetime, datetime]) -> list[str]:
    lines = [
        f"# {title}",
        "",
        f"- run at: {datetime.now(timezone.utc).isoformat()}",
        f"- commit: {_git('rev-parse', 'HEAD').stdout.strip() or 'unknown'}",
        f"- window: {window[0].isoformat()} to {window[1].isoformat()}, the end exclusive",
        "",
        "## Loaded profile config per product",
        "",
    ]
    for product in products:
        lines += [f"### {product}", "", "```json", _profile_config(product), "```", ""]
    return lines


def _table(headers: Sequence[str], rows: Iterable[Sequence[str]]) -> list[str]:
    lines = ["| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return lines or ["", "_no rows_", ""]


def _pct(rate: float | None) -> str:
    return "n/a" if rate is None else f"{rate:.3f}"


def _tally_text(tallied: Tally) -> str:
    return f"{tallied.cont}/{tallied.decided} = {_pct(tallied.rate)}"


def _spread(acc: Tally, rej: Tally) -> float | None:
    return None if acc.rate is None or rej.rate is None else acc.rate - rej.rate


def _spread_text(acc: Tally, rej: Tally) -> str:
    gap = _spread(acc, rej)
    return "n/a" if gap is None else f"{gap:.3f}"


def _cell_text(cell: Cell) -> str:
    gate = cell.floor if cell.form == "absolute" else f"q={cell.q}"
    return f"{cell.rule}/{cell.form}/{cell.min_closes} closes/{gate}"


def _write(path: Path, lines: Sequence[str]) -> None:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {path}")


# -------------------------------------------------------------------- cells


def _arm_cell(rule: str) -> Cell:
    """The gates the live tracker runs under: two closes and 150 contracts.

    ``q`` is 0.0 because an absolute cell is ranked on its floor, and ``Cell``
    has no way to say "this floor did not come off a q".
    """
    return Cell(rule, "absolute", ARM_CLOSES, 0.0, ARM_FLOOR)


def _grid(rule: str, overall: float) -> list[Cell]:
    """Every cell of I14's grid, both forms, for one count rule."""
    cells = []
    for min_closes in GRID_CLOSES:
        for floor in absolute_floors(overall):
            q = next((q for q in GRID_Q if math.floor(q * overall + 0.5) == floor), 0.0)
            cells.append(Cell(rule, "absolute", min_closes, q, floor))
        cells += [Cell(rule, "share", min_closes, q, None) for q in GRID_Q]
    return cells


def _floor_at(cell: Cell, by_slot: dict[int, float], overall: float) -> Callable:
    if cell.form == "absolute":
        return lambda close: float(cell.floor)
    return share_floor_at(cell.q, by_slot, overall)


def _member_runs(judged: dict, kind: str, rule: str) -> list[tuple[str, list[Run]]]:
    """A verdict kind's runs, each list under the level it was judged against.

    A verdict kind pools its member levels (I13), and each member is scored on
    its own away side, so the member's name travels with its runs.
    """
    return [(member, segment_runs(judged[member], rule)) for member in VERDICT_KINDS[kind]]


def _kind_runs(judged: dict, kind: str, rule: str) -> list[Run]:
    """The runs a verdict kind scores: a fixed level's away side, both sides of the session."""
    return [
        run
        for member, runs in _member_runs(judged, kind, rule)
        for run in runs
        if AWAY.get(member, run.side) == run.side
    ]


def _scored(members, cell: Cell, races, by_slot, overall):
    """A cell's accepted and rejected events over a kind's members, and their tallies."""
    floor_at = _floor_at(cell, by_slot, overall)
    accepted, rejected = [], []
    for member, runs in members:
        hits, misses = scored_runs(runs, member, cell.min_closes, floor_at)
        accepted += hits
        rejected += misses
    return accepted, rejected, tally(accepted, races), tally(rejected, races)


def _reclaimed(members) -> list:
    """Every member's reclaims, pooled the way its acceptances are."""
    return [event for member, runs in members for event in reclaims(runs, member)]


def _score_grid(result: ReplayResult, races, overall: float, by_slot) -> dict:
    """Every kind, rule and form scored over the whole grid."""
    scored = {}
    for kind in VERDICT_KINDS:
        for rule in COUNT_RULES:
            members = _member_runs(result.judged, kind, rule)
            for form in FORMS:
                table = {}
                for cell in _grid(rule, overall):
                    if cell.form == form:
                        _, _, acc, rej = _scored(members, cell, races, by_slot, overall)
                        table[cell] = (acc, rej)
                scored[(kind, rule, form)] = table
    return scored


def _cell_payload(cell: Cell, pair: tuple[Tally, Tally]) -> dict:
    acc, rej = pair
    return {
        "cell": asdict(cell),
        "fit": {
            "accepted": {"decided": acc.decided, "cont": acc.cont, "rate": acc.rate},
            "rejected": {"decided": rej.decided, "cont": rej.cont, "rate": rej.rate},
        },
    }


def _fitted_cell(fitted: dict, product: str, kind: str, rule: str, form: str) -> Cell | None:
    """The cell the fit chose, or None when it chose none for that key."""
    raw = fitted.get(product, {}).get("cells", {}).get(f"{kind}|{rule}|{form}")
    return None if raw is None else Cell(**raw["cell"])


def _held_cell(fitted: dict, product: str, kind: str, rule: str, form: str) -> Cell:
    """The fitted cell, falling back to the live tracker's own gates."""
    return _fitted_cell(fitted, product, kind, rule, form) or _arm_cell(rule)


def _fit_medians(fitted: dict, product: str) -> tuple[float, dict[int, float]]:
    """The fit window's median minute volume and its per-slot medians (I14).

    JSON wrote the slot keys as strings, and a share floor looks a slot up by
    its integer minute, so an unconverted key would send every slot to the
    overall median without a sound.
    """
    entry = fitted[product]
    slots = {int(slot): value for slot, value in entry["by_new_york_minute"].items()}
    return entry["median_minute_volume"], slots


def _ranked_cells(tables: Sequence[dict]) -> list[tuple[float, Cell, Tally, Tally]]:
    """The eligible cells of several tables, widest spread first."""
    rows = []
    for table in tables:
        for cell, (acc, rej) in table.items():
            gap = _spread(acc, rej)
            if gap is None or min(acc.decided, rej.decided) < MIN_DECIDED:
                continue
            rows.append((gap, cell, acc, rej))
    rows.sort(key=lambda row: (-row[0], row[1].min_closes, row[1].form, str(row[1].q)))
    return rows


# ------------------------------------------------------------------- parity


def _stored_keys() -> list[EpisodeKey]:
    return [
        EpisodeKey(
            row["instrument"], row["side"], row["verdict"], _floored(parse_stamp(row["opened_at"]))
        )
        for row in query(STORED_EPISODES_SQL)
    ]


def _replayed_keys(result: ReplayResult) -> list[EpisodeKey]:
    return [
        EpisodeKey(event.instrument, event.side, event.verdict.value, _floored(event.opened_at))
        for event in result.episodes
    ]


def _spans(stored: Sequence[EpisodeKey]) -> dict[str, tuple[datetime, datetime]]:
    bounds: dict[str, list[datetime]] = {}
    for key in stored:
        held = bounds.setdefault(key.instrument, [key.minute, key.minute])
        held[0], held[1] = min(held[0], key.minute), max(held[1], key.minute)
    return {instrument: (held[0], held[1]) for instrument, held in bounds.items()}


def _live_minutes(sessions: Sequence[Session]) -> set[tuple[str, datetime]]:
    return {
        (session.instrument, minute.start)
        for session in sessions
        for minute in session.minutes
        if minute.live
    }


def _parity_precision(
    replayed: Sequence[EpisodeKey], unmatched: Sequence[EpisodeKey], spans, live
) -> tuple[list[EpisodeKey], float | None]:
    eligible = [key for key in replayed if precision_eligible(key, spans, live)]
    missed = set(unmatched)
    wrong = [key for key in eligible if key in missed]
    return eligible, 1.0 - len(wrong) / len(eligible) if eligible else None


def _per_day(keys: Sequence[EpisodeKey]) -> list[tuple[date, int]]:
    """How many episode keys fall on each CME day, in day order."""
    counts: dict[date, int] = defaultdict(int)
    for key in keys:
        counts[cme_day(key.minute)] += 1
    return sorted(counts.items())


def _per_day_lines(keys: Sequence[EpisodeKey]) -> list[str]:
    return [f"- {day.isoformat()}: {count}" for day, count in _per_day(keys)] or ["- none"]


async def _parity_product(
    product: str, window: tuple[datetime, datetime], stored: list[EpisodeKey]
) -> tuple[list[str], bool]:
    sessions, result = await _replay(product, window, None)
    checked = _guard_cross_check(product, result)
    replayed = _replayed_keys(result)
    mine = [key for key in stored if product_of(key.instrument) == product]
    overflow = overflow_spans(_overflow_rows(product, window))
    raw, score = judged_parity(mine, replayed, sessions, overflow)
    live = _live_minutes(sessions)
    lost_minutes = sum(
        1 for _, minute in live if any(start <= minute < end for start, end in overflow)
    )
    kept = _pct(score.inside / raw.inside) if raw.inside else "n/a"

    print(
        f"{product}: recall {_pct(score.recall)}, precision {_pct(score.precision)} "
        f"(every key: {_pct(raw.recall)}, {_pct(raw.precision)})"
    )
    lines = [
        f"## {product}",
        "",
        checked,
        "",
        f"Overflow exclusion (D626): {len(overflow)} spans; {lost_minutes} of {len(live)} live "
        f"minutes, {len(mine) - len(outside_spans(mine, overflow))} stored keys, and "
        f"{len(replayed) - len(outside_spans(replayed, overflow))} replayed keys excluded; "
        f"universe kept {score.inside} of {raw.inside} ({kept}).",
        "",
        f"On every key, before the exclusion: recall {_pct(raw.recall)}, precision "
        f"{_pct(raw.precision)} ({raw.matched} matched of {raw.inside} stored in the universe, "
        f"{raw.eligible} eligible).",
        "",
        *_table(
            ("stored in universe", "stored out", "replayed", "eligible", "matched"),
            [
                (
                    str(score.inside),
                    str(score.outside),
                    str(score.replayed),
                    str(score.eligible),
                    str(score.matched),
                )
            ],
        ),
        "",
        *_table(
            ("recall", "precision", "near matches", "unmatched replayed", "profile-only minutes"),
            [
                (
                    _pct(score.recall),
                    _pct(score.precision),
                    str(near_matches(score.unmatched_stored, score.unmatched_replayed)),
                    str(len(score.unmatched_replayed)),
                    str(result.profile_only),
                )
            ],
        ),
        "",
        "Unmatched stored episodes per CME day:",
        "",
        *_per_day_lines(score.unmatched_stored),
        "",
        "Unmatched replayed episodes per CME day:",
        "",
        *_per_day_lines(score.unmatched_replayed),
        "",
    ]
    return lines, score.passed


async def _phase_parity(args: argparse.Namespace, out: Path) -> int:
    now = datetime.now(timezone.utc)
    window = (_day_start(PARITY_FIRST_DAY), current_cme_day_start(now))
    products = _selected(args)
    stored = _stored_keys()
    lines, passed = _header("Parity", products, window), True
    lines += [
        "Parity is judged on the episodes outside the live feed's queue overflow spans (D626). "
        "A span opens at the minute of the last sample before `feed.queue_overflow_drops` rises, "
        "and runs to the next process start or the end of the CME day. Keys inside a span leave "
        f"both sides. The mark is {PARITY_MARK:.3f} for every product.",
        "",
    ]
    for product in products:
        rows, ok = await _parity_product(product, window, stored)
        lines, passed = lines + rows, passed and ok
    lines += [f"PARITY: {'PASS' if passed else 'FAIL'}", ""]
    _write(out / "parity.md", lines)
    return 0 if passed else 1


# ---------------------------------------------------------------------- fit


async def _fit_product(product: str, window: tuple[datetime, datetime]) -> dict:
    _unused, result = await _replay(product, window, FIT_CONTRACT[product])
    checked = _guard_cross_check(product, result)
    minutes = [minute for session in result.judged["session"] for minute in session]
    races = _races(product, window, minutes, DISTANCE[product], FIT_CONTRACT[product])
    overall, by_slot = minute_volume_medians(minutes)
    scored = _score_grid(result, races, overall, by_slot)
    chosen, tables = {}, {}
    for kind in VERDICT_KINDS:
        for rule in COUNT_RULES:
            for form in FORMS:
                table = scored[(kind, rule, form)]
                tables[(kind, rule, form)] = table
                cell = best_cell(table)
                chosen[f"{kind}|{rule}|{form}"] = (
                    None if cell is None else _cell_payload(cell, table[cell])
                )
    kinds = [
        (
            kind,
            _ranked_cells([tables[(kind, rule, form)] for rule in COUNT_RULES for form in FORMS]),
        )
        for kind in VERDICT_KINDS
    ]
    return {
        "median_minute_volume": overall,
        "by_new_york_minute": {str(slot): value for slot, value in by_slot.items()},
        "cells": chosen,
        "_tables": tables,
        "_kinds": kinds,
        "_cross_check": checked,
        "_window": window,
    }


def _fit_lines(fitted: dict[str, dict], products: Sequence[str]) -> list[str]:
    lines = [f"# The top {TOP_CELLS} cells per kind, and the gates the live tracker runs under", ""]
    for product in products:
        entry = fitted[product]
        slots = len(entry["by_new_york_minute"])
        start, end = entry["_window"]
        contract = FIT_CONTRACT[product] or "every contract"
        lines += [
            f"## {product}",
            "",
            entry["_cross_check"],
            "",
            f"fit window {_stamp(start)} to {_stamp(end)}, the end exclusive, contract {contract}",
            "",
            f"median judged-minute volume {entry['median_minute_volume']:.1f}, over "
            f"{slots} New York minutes of day",
            "",
        ]
        for kind, ranked in entry["_kinds"]:
            lines += [f"### {kind}", ""]
            lines += _table(
                ("cell", "accepted", "rejected", "spread"),
                [
                    (_cell_text(cell), _tally_text(acc), _tally_text(rej), f"{gap:.3f}")
                    for gap, cell, acc, rej in ranked[:TOP_CELLS]
                ],
            )
            lines += [""]
        lines += [
            f"### the live gates, {ARM_CLOSES} closes and {ARM_FLOOR} contracts, under each "
            "count rule",
            "",
        ]
        rows = []
        for kind in VERDICT_KINDS:
            for rule in COUNT_RULES:
                acc, rej = entry["_tables"][(kind, rule, "absolute")].get(
                    _arm_cell(rule), (Tally(0, 0), Tally(0, 0))
                )
                rows.append((kind, rule, _tally_text(acc), _tally_text(rej), _spread_text(acc, rej)))
        lines += _table(("kind", "rule", "accepted", "rejected", "spread"), rows)
        lines += [""]
    return lines


async def _phase_fit(args: argparse.Namespace, out: Path) -> int:
    parity = out / "parity.md"
    verdict = parity.read_text(encoding="utf-8").rstrip() if parity.exists() else ""
    if not verdict.endswith("PARITY: PASS"):
        print(f"refusing to fit: {parity} does not end PARITY: PASS")
        return 2
    products = _selected(args)
    fitted, windows = {}, {}
    for product in products:
        windows[product] = _window(*FIT_DAYS[product])
        fitted[product] = await _fit_product(product, windows[product])
    path = out / "fit.json"
    path.write_text(
        json.dumps(
            {
                product: {key: value for key, value in entry.items() if not key.startswith("_")}
                for product, entry in fitted.items()
            },
            indent=2,
            sort_keys=True,
        )
        + "\n",
        encoding="utf-8",
    )
    print(f"wrote {path}")
    span = (min(w[0] for w in windows.values()), max(w[1] for w in windows.values()))
    _write(out / "fit.md", _header("Fit", products, span) + _fit_lines(fitted, products))
    return 0


# ------------------------------------------------------------------ holdout


def _fit_commit(out: Path) -> str | None:
    """The sha ``fit.json`` is committed at, or None when it is not settled."""
    relative = (out / "fit.json").as_posix()
    logged = _git("log", "-1", "--format=%H", "--", relative).stdout.strip()
    if not logged:
        return None
    return logged if _git("diff", "--quiet", "HEAD", "--", relative).returncode == 0 else None


def _beats(gap: float | None, others: Sequence[float | None]) -> bool:
    """Whether a spread is measured and beats every one it is measured against."""
    return gap is not None and all(other is not None and gap > other for other in others)


def _cell_source(fitted: dict, product: str, kind: str, rule: str) -> str:
    """Whether the fit chose the absolute cell a holdout row is read at."""
    if _fitted_cell(fitted, product, kind, rule, "absolute") is not None:
        return "fitted"
    return f"{ARM_CLOSES}/{ARM_FLOOR}, no fitted cell"


def _kind_rows(verdicts: dict[str, dict[str, str]], fitted: dict) -> list[tuple[str, ...]]:
    """One row per verdict kind: each product's verdict, then the kind's two readings."""
    rows = []
    for kind in VERDICT_KINDS:
        cells, as_read, strict = [], {}, {}
        for product in PRODUCTS:
            if product not in verdicts:
                cells.append("not run")
                as_read[product] = strict[product] = "not run"
                continue
            verdict = verdicts[product][kind]
            unfitted = _cell_source(fitted, product, kind, "beyond") != "fitted"
            cells.append(f"{verdict} ({ARM_CLOSES}/{ARM_FLOOR})" if unfitted else verdict)
            as_read[product] = verdict
            strict[product] = "insufficient" if unfitted else verdict
        rows.append((kind, *cells, kind_verdict(as_read), kind_verdict(strict)))
    return rows


def _winner(first: float | None, second: float | None, names: tuple[str, str]) -> str:
    """Which of two spreads is the larger, or that they tie, or that one isn't measured."""
    if first is None or second is None:
        return "not measured"
    if first == second:
        return "tie"
    return f"{names[0] if first > second else names[1]} wins"


def _replacement_rows(
    kind: str,
    product: str,
    members_by_rule: dict,
    races,
    fitted: dict,
    overall: float,
    by_slot: dict,
) -> list[tuple[str, ...]]:
    """I15's replacement tests, and the minute rule against the beyond rule, report-only.

    A fitted cell replaces 2/150 only when it beats both rules' spreads at 2/150.
    A rule with no fitted cell is read at 2/150 in the rows that compare rules.
    """

    def pair(rule: str, cell: Cell) -> tuple[Tally, Tally]:
        _, _, acc, rej = _scored(members_by_rule[rule], cell, races, by_slot, overall)
        return acc, rej

    arm = {rule: pair(rule, _arm_cell(rule)) for rule in COUNT_RULES}
    live = f"{_spread_text(*arm['minute'])} and {_spread_text(*arm['beyond'])}"
    live_gaps = [_spread(*arm[rule]) for rule in COUNT_RULES]
    gates = f"{ARM_CLOSES}/{ARM_FLOOR}"
    rows, held = [], {}
    for rule in COUNT_RULES:
        chosen = _fitted_cell(fitted, product, kind, rule, "absolute")
        share = _fitted_cell(fitted, product, kind, rule, "share")
        fit_pair = None if chosen is None else pair(rule, chosen)
        held[rule] = arm[rule] if fit_pair is None else fit_pair
        if fit_pair is None:
            outcome = "no fitted cell"
        elif _beats(_spread(*fit_pair), live_gaps):
            outcome = "beats both"
        else:
            outcome = "does not beat both"
        rows.append(
            (
                f"{rule}: fitted absolute vs minute and beyond at {gates}",
                "n/a" if fit_pair is None else _spread_text(*fit_pair),
                live,
                outcome,
            )
        )
        share_pair = None if share is None else pair(rule, share)
        rows.append(
            (
                f"{rule}: share vs absolute",
                "n/a" if share_pair is None else _spread_text(*share_pair),
                _spread_text(*held[rule]),
                "no fitted share cell"
                if share_pair is None
                else _winner(_spread(*share_pair), _spread(*held[rule]), ("share", "absolute")),
            )
        )
    names = ("minute", "beyond")
    for label, first, second in (
        (f"minute: fitted vs beyond at {gates}", held["minute"], arm["beyond"]),
        ("minute: fitted vs beyond: fitted", held["minute"], held["beyond"]),
        (f"minute at {gates} vs beyond at {gates}", arm["minute"], arm["beyond"]),
    ):
        rows.append(
            (
                label,
                _spread_text(*first),
                _spread_text(*second),
                _winner(_spread(*first), _spread(*second), names),
            )
        )
    return rows


def _holdout_kind(
    kind: str,
    product: str,
    members_by_rule: dict,
    races,
    sensitive: dict,
    fitted: dict,
    overall: float,
    by_slot: dict,
    hourly: dict,
) -> tuple[list[str], str]:
    """One kind's holdout tables, and the verdict the three products combine to."""
    rows, verdicts = [], {}
    for rule in COUNT_RULES:
        members = members_by_rule[rule]
        beyond = _held_cell(fitted, product, kind, rule, "absolute")
        accepted, _, acc, rej = _scored(members, beyond, races, by_slot, overall)
        base, skipped = base_rate(accepted, hourly)
        verdicts[rule] = product_verdict(acc, rej, base)
        rows.append(
            (
                rule,
                _cell_text(beyond),
                _cell_source(fitted, product, kind, rule),
                _tally_text(acc),
                _tally_text(rej),
                _spread_text(acc, rej),
                _pct(base),
                str(skipped),
                verdicts[rule],
                _tally_text(tally(_reclaimed(members), races)) if kind != "session" else "n/a",
            )
        )
    unfitted = _cell_source(fitted, product, kind, "beyond") != "fitted"
    lines = [
        f"### {kind}: beyond verdict {verdicts['beyond']}"
        + (f", read at {ARM_CLOSES}/{ARM_FLOOR} with no fitted cell" if unfitted else ""),
        "",
        *_table(
            (
                "rule",
                "cell",
                "cell source",
                "accepted",
                "rejected",
                "spread",
                "base rate",
                "events the base left out",
                "product verdict",
                "reclaims at 2/150",
            ),
            rows,
        ),
        "",
        "I15's replacement tests, report-only:",
        "",
        *_table(
            ("comparison", "spread", "against", "outcome"),
            _replacement_rows(kind, product, members_by_rule, races, fitted, overall, by_slot),
        ),
        "",
    ]
    if sensitive:
        members = members_by_rule["beyond"]
        beyond = _held_cell(fitted, product, kind, "beyond", "absolute")
        accepted, _, acc, rej = _scored(members, beyond, sensitive, by_slot, overall)
        base, skipped = base_rate(accepted, hourly)
        lines += [
            f"NQ sensitivity at {NQ_SENSITIVITY} instead of {DISTANCE['NQ']}: accepted "
            f"{_tally_text(acc)}, rejected {_tally_text(rej)}, verdict "
            f"{product_verdict(acc, rej, base)}, base {_pct(base)} over {skipped} events",
            "",
        ]
    return lines, verdicts["beyond"]


def _held_out(judged: dict) -> dict:
    """Keep each session's minutes from the first held-out day, and the empty sessions too."""
    return {
        kind: [
            [minute for minute in session if cme_day(minute.start) >= HOLDOUT_FIRST_DAY]
            for session in judged[kind]
        ]
        for kind in KINDS
    }


async def _holdout_product(
    product: str, window: tuple[datetime, datetime], fitted: dict
) -> tuple[list[str], dict[str, str]]:
    contract = HOLDOUT_CONTRACT[product]
    _unused, result = await _replay(product, window, contract)
    checked = _guard_cross_check(product, result)
    windowed = _held_out(result.judged)
    minutes = [minute for session in windowed["session"] for minute in session]
    series, stamps = _race_series(load_bars(_stamp(window[0])), product, contract)
    starts = [minute.start for minute in minutes]
    hours = get_product(product).market_hours
    races = race_table(series, stamps, starts, DISTANCE[product], hours)
    sensitive = race_table(series, stamps, starts, NQ_SENSITIVITY, hours) if product == "NQ" else {}
    overall, by_slot = _fit_medians(fitted, product)
    hourly = hourly_up_rate(races)

    lines, verdicts = [f"## {product}", "", checked, ""], {}
    for kind in VERDICT_KINDS:
        members_by_rule = {rule: _member_runs(windowed, kind, rule) for rule in COUNT_RULES}
        rows, verdict = _holdout_kind(
            kind, product, members_by_rule, races, sensitive, fitted, overall, by_slot, hourly
        )
        lines += rows
        verdicts[kind] = verdict
    return lines, verdicts


async def _phase_holdout(args: argparse.Namespace, out: Path) -> int:
    commit = _fit_commit(out)
    if commit is None:
        print(f"refusing the holdout: {out / 'fit.json'} is not committed and unchanged")
        return 2
    now = datetime.now(timezone.utc)
    window = (_day_start(HOLDOUT_FIRST_DAY - timedelta(days=1)), current_cme_day_start(now))
    products = _selected(args)
    fitted = json.loads((out / "fit.json").read_text(encoding="utf-8"))
    lines = _header("Holdout", products, window) + [
        f"fit.json commit: {commit}",
        "",
        f"Scored on CME days from {HOLDOUT_FIRST_DAY.isoformat()}, replayed from the "
        "session before it so the first day has its priors.",
        "",
    ]
    verdicts: dict[str, dict[str, str]] = {}
    for product in products:
        rows, verdicts[product] = await _holdout_product(product, window, fitted)
        lines += rows
    lines += [
        "## Kind verdicts",
        "",
        *_table(
            (
                "kind",
                *PRODUCTS,
                "kind verdict",
                "kind verdict, unfitted read as insufficient",
            ),
            _kind_rows(verdicts, fitted),
        ),
        "",
        f"A verdict marked ({ARM_CLOSES}/{ARM_FLOOR}) was read at the live gates, {ARM_CLOSES} "
        f"closes and {ARM_FLOOR} contracts, because the fit chose no cell for that kind under "
        "the `beyond` rule. Decision I15 names no verdict for that case. The first kind "
        "verdict counts such a product as read. The second counts it as insufficient.",
        "",
    ]
    _write(out / "holdout.md", lines)
    return 0


# ----------------------------------------------------------------------- r8


@dataclass(frozen=True)
class _Signal:
    """One stored signal and whether its first target came before its stop."""

    code: str
    at: datetime
    t1: bool | None


def _target_one(rows: list[dict[str, str]]) -> bool | None:
    stops = [parse_stamp(row["ts"]) for row in rows if row["update_type"] == "STOP_HIT"]
    targets = [
        parse_stamp(row["ts"])
        for row in rows
        if row["update_type"] == "TARGET_HIT" and row["target_index"] == "0"
    ]
    if targets and (not stops or min(targets) < min(stops)):
        return True
    return False if stops else None


def _signals_by_product(rows: list[dict[str, str]]) -> dict[str, list[_Signal]]:
    """One entry per signal, with the outcome rows of that signal folded in."""
    grouped: dict[str, dict[str, list[dict[str, str]]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        grouped[product_of(row["instrument"])][row["id"]].append(row)
    return {
        product: [
            _Signal(
                events[0]["signal_code"],
                parse_stamp(events[0]["generated_at"]),
                _target_one(events),
            )
            for events in signals.values()
        ]
        for product, signals in grouped.items()
    }


def _bare(instrument: str) -> str:
    """A contract without its exchange, which the directives carry and the tape doesn't."""
    return instrument.partition(":")[0]


def _wait_session(wait: datetime, contract: str, sessions: Sequence[Session]) -> int | None:
    """The replayed session a WAIT fell in, or None when its contract's day wasn't replayed."""
    day = cme_day(wait)
    for index, session in enumerate(sessions):
        if session.day == day and _bare(session.instrument) == _bare(contract):
            return index
    return None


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


def _wait_rows(
    waits: Sequence[tuple[datetime, str]], sessions: Sequence[Session], judged: dict
) -> tuple[list[tuple[str, ...]], list[tuple[str, ...]]]:
    """One summary row per WAIT, and one detail row per acceptance standing at it."""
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


def _signal_rows(
    waits: Sequence[tuple[datetime, str]], signals: Sequence[_Signal]
) -> list[tuple[str, str, str]]:
    """One row per signal within the window of a WAIT, in WAIT order."""
    return [
        (wait.isoformat(), signal.code, str(signal.t1))
        for wait, _contract in waits
        for signal in signals
        if abs((signal.at - wait).total_seconds()) <= SIGNAL_WINDOW.total_seconds()
    ]


async def _phase_r8(args: argparse.Namespace, out: Path) -> int:
    now = datetime.now(timezone.utc)
    window = (_day_start(PARITY_FIRST_DAY), current_cme_day_start(now))
    products = _selected(args)
    waits: dict[str, list[tuple[datetime, str]]] = defaultdict(list)
    for row in query(WAITS_SQL):
        waits[product_of(row["instrument"])].append(
            (parse_stamp(row["generated_at"]), row["instrument"])
        )
    signals = _signals_by_product(query(SIGNALS_SQL))

    lines = _header("R8 overlap", products, window) + [
        "Report-only. An acceptance stands at a WAIT when its accepting minute "
        "had closed by the WAIT and the minute that ended its run had not. A "
        "run left open at its session end stands to the end of that session. "
        "The accepted-at column is the start of the accepting minute. A WAIT "
        "reads `no` under replayed when no session was replayed for its "
        "contract on its CME day, and then nothing is counted for it. WAITs "
        "and signals are grouped by product root, since both tables may name "
        "a contract with or without its exchange.",
        "",
    ]
    stamps = [wait for found in waits.values() for wait, _contract in found]
    early = sum(1 for wait in stamps if wait <= R8_PREMISE_AT)
    lines += [
        f"{len(stamps)} WAITs since 2026-09-01 on all products. The plan's premise 12 counted "
        f"{R8_PREMISE_WAITS} at {_stamp(R8_PREMISE_AT)}: {early} of these had fired by then "
        f"and {len(stamps) - early} fired after it.",
        "",
    ]
    arms = [f"{kind}/{rule}" for kind in VERDICT_KINDS for rule in COUNT_RULES]
    for product in products:
        mine = sorted(waits.get(product, ()))
        sessions, result = await _replay(product, window, None)
        checked = _guard_cross_check(product, result)
        summary, detail = _wait_rows(mine, sessions, result.judged)
        lines += [
            f"## {product}",
            "",
            checked,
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
        read = signals.get(product, ())
        rows = _signal_rows(mine, read)
        lines += [
            f"### signals within {int(SIGNAL_WINDOW.total_seconds() // 60)} minutes either side, "
            f"of {len(read)} read",
            "",
            *_table(("wait", "signal", "t1"), rows),
            "",
        ]
    _write(out / "r8-overlap.md", lines)
    return 0


# ---------------------------------------------------------------------- bar


def _run_keys(result: ReplayResult) -> set[tuple[str, str, str, datetime]]:
    """Every run accepted at the arm gates, keyed on what a bar tier can reproduce."""
    keys = set()
    for kind in VERDICT_KINDS:
        for rule in COUNT_RULES:
            for run in _kind_runs(result.judged, kind, rule):
                if accepted_at(run, ARM_CLOSES, lambda close: float(ARM_FLOOR)) is not None:
                    keys.add((kind, rule, run.side, run.closes[0].at))
    return keys


def _agreement(
    exact: set, bars: set
) -> tuple[int, float | None, float | None, float | None]:
    """The shared keys, the share of each tier they are, and the smaller share."""
    shared = len(exact & bars)
    if not exact or not bars:
        return shared, None, None, None
    of_exact, of_bars = shared / len(exact), shared / len(bars)
    return shared, of_exact, of_bars, min(of_exact, of_bars)


def _coverage(bars: list[dict[str, str]]) -> list[tuple[str, str, str]]:
    """Each CME day, the contract it is replayed on, and that contract's bar minutes."""
    groups: dict[tuple[date, str], dict[datetime, TapeMinute]] = defaultdict(dict)
    for row in bars:
        start = parse_stamp(row["minute"])
        printed = (Print(float(row["close"]), int(row["volume"])),)
        groups[(cme_day(start), row["instrument"])][start] = TapeMinute(
            start, float(row["close"]), False, printed
        )
    sessions, _dropped = _busiest_by_day(groups)
    return [
        (session.day.isoformat(), session.instrument, str(len(session.minutes)))
        for session in sessions
    ]


def _session_races(
    bars: dict[str, list[Bar]],
    product: str,
    sessions: Sequence[Session],
    judged: Sequence[Sequence],
    distance: float,
) -> dict:
    """Every judged minute's race, each session on the bars of its own contract."""
    starts: dict[str, list[datetime]] = defaultdict(list)
    for session, minutes in zip(sessions, judged, strict=True):
        starts[_bare(session.instrument)] += [minute.start for minute in minutes]
    hours = get_product(product).market_hours
    races: dict = {}
    for contract, minute_starts in starts.items():
        series = sorted(
            (bar for name, rows in bars.items() if _bare(name) == contract for bar in rows),
            key=lambda bar: bar.at,
        )
        races |= race_table(series, [bar.at for bar in series], minute_starts, distance, hours)
    return races


def _kind_cells(fitted: dict, product: str, kind: str) -> list[Cell]:
    """The cells one kind is re-scored at: the live gates, then the kind's own fitted cells."""
    cells = [_arm_cell(rule) for rule in COUNT_RULES]
    for rule in COUNT_RULES:
        for form in FORMS:
            fitted_cell = _fitted_cell(fitted, product, kind, rule, form)
            if fitted_cell is not None:
                cells.append(fitted_cell)
    return cells


async def _rescore(
    product: str,
    window: tuple[datetime, datetime],
    cells: dict[str, Sequence[Cell]],
    overall: float,
    by_slot: dict[int, float],
) -> list[str]:
    """The bar tier's score of each cell, on the runs counted under that cell's own rule."""
    sessions, result = await _bar_replay(product, window)
    _guard_cross_check(product, result)
    races = _session_races(
        load_bars(_stamp(window[0])), product, sessions, result.judged["session"], DISTANCE[product]
    )
    rows = []
    for kind in VERDICT_KINDS:
        for rule in COUNT_RULES:
            members = _member_runs(result.judged, kind, rule)
            for cell in cells[kind]:
                if cell.rule != rule:
                    continue
                _, _, acc, rej = _scored(members, cell, races, by_slot, overall)
                rows.append(
                    (kind, _cell_text(cell), _tally_text(acc), _tally_text(rej), _spread_text(acc, rej))
                )
    return _table(("kind", "cell", "accepted", "rejected", "spread"), rows)


async def _phase_bar(args: argparse.Namespace, out: Path) -> int:
    now = datetime.now(timezone.utc)
    end = current_cme_day_start(now)
    exact_window = (_day_start(PARITY_FIRST_DAY), end)
    wide_window = (_day_start(BAR_FIRST_DAY), end)
    products = _selected(args)
    path = out / "fit.json"
    fitted = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    lines = _header("Bar tier", products, wide_window) + ["## Bar minute coverage per CME day", ""]
    for product in products:
        lines += [f"### {product}", ""]
        lines += _table(
            ("CME day", "contract", "bar minutes"), _coverage(_bar_rows(product, wide_window))
        )
        lines += [""]

    lines += [
        "## Agreement with the exact tier over the exact window",
        "",
        f"window {_stamp(exact_window[0])} to {_stamp(exact_window[1])}, the end exclusive",
        "",
    ]
    for product in products:
        _unused, exact = await _replay(product, exact_window, None)
        trades_checked = _guard_cross_check(product, exact)
        _unused, from_bars = await _bar_replay(product, exact_window)
        bars_checked = _guard_cross_check(product, from_bars)
        exact_keys, bar_keys = _run_keys(exact), _run_keys(from_bars)
        shared, of_exact, of_bars, agreement = _agreement(exact_keys, bar_keys)
        lines += [
            f"### {product}",
            "",
            f"trades: {trades_checked}",
            "",
            f"bars: {bars_checked}",
            "",
            f"runs accepted at {ARM_CLOSES} closes and {ARM_FLOOR} contracts, matched on "
            f"(kind, rule, side, first-close minute): {len(exact_keys)} from trades, "
            f"{len(bar_keys)} from bars, {shared} shared. The shared runs are {_pct(of_exact)} "
            f"of the trade tier's and {_pct(of_bars)} of the bar tier's; the smaller is the "
            f"agreement, {_pct(agreement)}",
            "",
        ]
        if agreement is None or agreement < AGREEMENT_MARK:
            lines += [f"Below {_pct(AGREEMENT_MARK)}, so no re-score. Report-only.", ""]
            continue
        by_kind = {kind: _kind_cells(fitted, product, kind) for kind in VERDICT_KINDS}
        # Without a fit there is no share cell, and an absolute cell reads no median.
        overall, by_slot = _fit_medians(fitted, product) if product in fitted else (0.0, {})
        table = await _rescore(product, wide_window, by_kind, overall, by_slot)
        # _rescore exits on a mismatch, so a table that came back is a clean cross-check.
        lines += [f"Re-score from {BAR_FIRST_DAY.isoformat()}, report-only", ""]
        lines += [CROSS_CHECK_LINE, ""] + table + [""]

    _write(out / "bar-tier.md", lines)
    return 0


# --------------------------------------------------------------------- main


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Replay the value-area acceptance tracker over stored tape. READ-ONLY."
    )
    parser.add_argument("--phase", required=True, choices=PHASES)
    parser.add_argument("--product", default="all", choices=(*PRODUCTS, "all"))
    parser.add_argument("--out", default=DEFAULT_OUT)
    return parser


def _refuses() -> list[str]:
    """The ``VOLUME_PROFILE_`` names in the environment, which must be empty.

    ``load_volume_profile_config`` reads the settings class, which reads the
    environment and ``.env``, so a host variable would silently re-tier the
    product the report claims to have measured.
    """
    return sorted(name for name in os.environ if name.startswith("VOLUME_PROFILE_"))


async def _dispatch(args: argparse.Namespace, out: Path) -> int:
    if args.phase == "parity":
        return await _phase_parity(args, out)
    if args.phase == "fit":
        return await _phase_fit(args, out)
    if args.phase == "holdout":
        return await _phase_holdout(args, out)
    if args.phase == "r8":
        return await _phase_r8(args, out)
    return await _phase_bar(args, out)


def main(argv: list[str] | None = None) -> int:
    """Run one phase, refusing outright while the environment is not clean."""
    args = _parser().parse_args(argv)
    refusing = _refuses()
    if refusing:
        print("refusing to run: " + ", ".join(refusing) + " is set (I22)")
        return 2
    out = ROOT_DIR / args.out  # an absolute --out replaces the root in the join
    out.mkdir(parents=True, exist_ok=True)
    return asyncio.run(_dispatch(args, out))


if __name__ == "__main__":
    raise SystemExit(main())

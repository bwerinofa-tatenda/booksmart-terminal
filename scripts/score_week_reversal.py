"""Measure what the opposite trade and a re-entry would have done after a stop.

Two hypothetical trades per stopped signal. The opposite is the reversed side
entered at the stop price on the bar that paid it. The re-entry is the original
plan taken again, once price trades back through the original entry.

Reads the same rows ``scripts/score_week_signals.py`` reads and reuses its
loaders, so the legs of the review cannot disagree about which signals are in
the window. The bar window reaches further forward than the other two legs,
because a hypothetical trade starts where the original one ended.

Run from the host: ``docker compose exec`` is the only route to Postgres.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

sys.path.insert(0, "src")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from score_week_signals import (  # noqa: E402
    BARS_SQL,
    bar_key,
    markdown_table,
    query,
)

from booksmart.products.base import MarketHoursSpec  # noqa: E402
from booksmart.products.registry import get_product_for_symbol  # noqa: E402
from booksmart.research.episode_outcomes import Bar, forward_window  # noqa: E402
from booksmart.research.signal_capture import ladder_score  # noqa: E402
from booksmart.research.signal_outcomes import (  # noqa: E402
    TargetVerdict,
    score_constructed,
)
from booksmart.research.signal_reversal import (  # noqa: E402
    NOT_ENTERED,
    STOPPED,
    UNDECIDED,
    Geometry,
    StopRule,
    first_return,
    outcome_label,
    reverse_geometry,
)

REVERSAL_SQL = """
COPY (
    SELECT id, instrument, signal_type, signal_code, confidence, generated_at,
           payload->>'entry_price' AS entry_price,
           payload->>'stop_loss' AS stop_loss,
           payload->'targets' AS targets
    FROM booksmart_data.signals
    WHERE generated_at > '{since}'
      AND signal_code NOT LIKE 'EP%'
    ORDER BY generated_at
) TO STDOUT WITH CSV HEADER
"""

OPPOSITE_MIRRORED = "opposite, risk mirrored"
OPPOSITE_AT_ENTRY = "opposite, stop at entry"
RE_ENTRY = "re-entry"
VARIANTS = (OPPOSITE_MIRRORED, OPPOSITE_AT_ENTRY, RE_ENTRY)

OPPOSITE_RULES = {
    OPPOSITE_MIRRORED: StopRule.MIRROR_RISK,
    OPPOSITE_AT_ENTRY: StopRule.ORIGINAL_ENTRY,
}

RUNGS = ("T1", "T2", "T3")

VARIANT_HEADERS = [
    "variant", "n", *RUNGS, "stop", "undecided", "not entered", "scored",
    "sum R", "median R",
]

SIGNAL_HEADERS = [
    "code", "id", "prod", "side", "stop at", "opposite", "opposite R",
    "re-entry", "entered at", "re-entry R", "pop A",
]


@dataclass(frozen=True)
class ReversalRow:
    """One constructed signal, with the geometry the reversal is built from."""

    id: int
    instrument: str
    side: str
    signal_code: str
    tier: str | None
    generated_at: datetime
    entry: float
    stop: float
    targets: tuple[float, ...]

    @property
    def product(self) -> str:
        return self.instrument.split(":", 1)[0][:2]

    @property
    def risk(self) -> float:
        return abs(self.entry - self.stop)


@dataclass(frozen=True)
class Hypothetical:
    """One hypothetical trade, scored the way a real one would be."""

    outcome: str
    r: float | None
    entered_at: datetime | None
    complete: bool


@dataclass(frozen=True)
class Reversal:
    """One signal's stop, and the trades that could have followed it."""

    row: ReversalRow
    stop_at: datetime | None
    stop_first: bool
    hypotheticals: dict[str, Hypothetical]


def _float(value: str | None) -> float | None:
    return float(value) if value else None


def load_rows(since: str) -> list[ReversalRow]:
    rows = []
    for raw in query(REVERSAL_SQL.format(since=since)):
        entry, stop = _float(raw["entry_price"]), _float(raw["stop_loss"])
        targets = tuple(
            float(t["price"]) for t in json.loads(raw["targets"] or "[]")
        )
        if entry is None or stop is None or entry == stop or not targets:
            continue
        rows.append(
            ReversalRow(
                id=int(raw["id"]),
                instrument=raw["instrument"],
                side=raw["signal_type"],
                signal_code=raw["signal_code"] or "",
                tier=raw["confidence"] or None,
                generated_at=datetime.fromisoformat(raw["generated_at"]),
                entry=entry,
                stop=stop,
                targets=targets,
            )
        )
    if not rows:
        raise SystemExit(f"no constructed signals after {since}")
    return rows


def load_bars(rows: list[ReversalRow], horizon: int) -> dict[str, list[Bar]]:
    """The tape, reaching two horizons past the last signal.

    A stop can land at the far end of the original window and the trade that
    replaces it runs its own horizon from there, so one horizon of tape is
    half of what this leg needs.
    """
    lo = min(r.generated_at for r in rows) - timedelta(minutes=60)
    hi = max(r.generated_at for r in rows) + timedelta(minutes=2 * horizon + 60)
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
    return dict(bars)


def _play(
    geometry: Geometry, bars: list[Bar], complete: bool, entered_at: datetime
) -> Hypothetical:
    scored = ladder_score(
        geometry.side,
        geometry.entry,
        geometry.stop,
        geometry.targets,
        bars,
        window_complete=complete,
    )
    return Hypothetical(outcome_label(scored), scored.r, entered_at, complete)


def _re_entry(
    row: ReversalRow,
    series: list[Bar],
    stamps: list[datetime],
    arming: list[Bar],
    armed_fully: bool,
    span: timedelta,
    hours: MarketHoursSpec,
) -> Hypothetical:
    """The original plan taken again, if price came back inside the window.

    A row that never came back is NOT ENTERED and carries no R. Whether the
    arming window was complete rides along, because a truncated one cannot
    establish that price would not have come back.
    """
    filled = first_return(row.side, row.entry, arming)
    if filled is None:
        return Hypothetical(NOT_ENTERED, None, None, armed_fully)
    _, window, done = forward_window(series, stamps, filled.at, span, hours=hours)
    scored = ladder_score(
        row.side, row.entry, row.stop, row.targets, window, window_complete=done
    )
    return Hypothetical(outcome_label(scored), scored.r, filled.at, done)


def measure(
    row: ReversalRow, series: list[Bar], stamps: list[datetime], horizon: int
) -> Reversal:
    """Score the original, then the two trades that could follow its stop.

    Both hypotheticals open at the stop bar and are scored from the bar after
    it, so the minute that ended the original trade cannot also score the one
    replacing it.
    """
    span = timedelta(minutes=horizon)
    hours = get_product_for_symbol(row.instrument).market_hours
    _, window, done = forward_window(
        series, stamps, row.generated_at, span, hours=hours
    )
    original = score_constructed(
        row.side, row.entry, row.stop, row.targets, window, window_complete=done
    )
    stop_at = original.stop_hit_at
    if stop_at is None:
        return Reversal(row, None, False, {})
    _, after, after_done = forward_window(series, stamps, stop_at, span, hours=hours)
    plays = {
        name: _play(
            reverse_geometry(row.side, row.entry, row.stop, rule),
            after,
            after_done,
            stop_at,
        )
        for name, rule in OPPOSITE_RULES.items()
    }
    plays[RE_ENTRY] = _re_entry(row, series, stamps, after, after_done, span, hours)
    return Reversal(
        row=row,
        stop_at=stop_at,
        stop_first=original.targets[0] is TargetVerdict.STOP_FIRST,
        hypotheticals=plays,
    )


def stopped(items: list[Reversal]) -> list[Reversal]:
    """Every row whose stop the tape touched at all."""
    return [i for i in items if i.stop_at is not None]


def stopped_first(items: list[Reversal]) -> list[Reversal]:
    """Rows whose stop was touched before any target, which is T1 losing it."""
    return [i for i in items if i.stop_first]


def _median(values: list[float]) -> float | None:
    return statistics.median(values) if values else None


def _fmt(value: float | None, places: int = 2) -> str:
    return "n/a" if value is None else f"{value:.{places}f}"


def _stamp(at: datetime | None) -> str:
    return "-" if at is None else at.strftime("%m-%d %H:%M")


def _tally(items: list[Reversal], variant: str) -> list[str]:
    plays = [i.hypotheticals[variant] for i in items]
    counts = Counter(p.outcome for p in plays)
    scored = [p.r for p in plays if p.r is not None]
    return [
        str(len(plays)),
        *[str(counts.get(rung, 0)) for rung in RUNGS],
        str(counts.get(STOPPED, 0)),
        str(counts.get(UNDECIDED, 0)),
        str(counts.get(NOT_ENTERED, 0)),
        str(len(scored)),
        _fmt(sum(scored)) if scored else "n/a",
        _fmt(_median(scored)),
    ]


def variant_table(items: list[Reversal]) -> str:
    if not items:
        return "None."
    return markdown_table(
        VARIANT_HEADERS, [[name, *_tally(items, name)] for name in VARIANTS]
    )


def cohort_table(items: list[Reversal], field: str) -> str:
    """The variant table again, split by one attribute of the ORIGINAL signal."""
    if not items:
        return "None."
    groups: dict[str, list[Reversal]] = defaultdict(list)
    for item in items:
        groups[getattr(item.row, field)].append(item)
    rows = [
        [name, variant, *_tally(members, variant)]
        for name, members in sorted(groups.items())
        for variant in VARIANTS
    ]
    return markdown_table([field, *VARIANT_HEADERS], rows)


def signal_table(items: list[Reversal]) -> str:
    if not items:
        return "None."
    rows = []
    for item in items:
        opposite = item.hypotheticals[OPPOSITE_MIRRORED]
        again = item.hypotheticals[RE_ENTRY]
        rows.append(
            [
                item.row.signal_code,
                str(item.row.id),
                item.row.product,
                item.row.side,
                _stamp(item.stop_at),
                opposite.outcome,
                _fmt(opposite.r),
                again.outcome,
                _stamp(again.entered_at),
                _fmt(again.r),
                "yes" if item.stop_first else "no",
            ]
        )
    return markdown_table(SIGNAL_HEADERS, rows)


def _variants_disagree(item: Reversal) -> bool:
    mirrored = item.hypotheticals[OPPOSITE_MIRRORED]
    at_entry = item.hypotheticals[OPPOSITE_AT_ENTRY]
    return (mirrored.outcome, mirrored.r) != (at_entry.outcome, at_entry.r)


def _conventions(items: list[Reversal], horizon: int) -> str:
    plays = [p for i in items for p in i.hypotheticals.values()]
    short = sum(1 for p in plays if not p.complete)
    open_at_horizon = sum(1 for p in plays if p.outcome == UNDECIDED)
    disagreed = [i.row.id for i in items if _variants_disagree(i)]
    never_back = sum(
        1 for i in items if i.hypotheticals[RE_ENTRY].outcome == NOT_ENTERED
    )
    return "\n".join(
        [
            "- **The two stop rules name one price, and that is arithmetic.** "
            "The opposite trade is entered at the stop the original just paid, "
            "so mirroring the original risk puts its stop back on the original "
            "entry. Both are measured anyway and both are reported: "
            f"**{len(disagreed)}** of the {len(items)} rows disagree "
            f"({', '.join(str(i) for i in disagreed) or 'none'}).",
            "- **The stop bar is excluded from both hypothetical windows.** "
            "The opposite trade is entered on it and the re-entry is armed "
            "after it, so the minute that ended the original trade cannot also "
            "score the trade replacing it.",
            f"- **Each hypothetical gets its own {horizon}-minute window** from "
            "its own entry bar, rather than sharing what is left of the "
            "original one. A stop late in the original window would otherwise "
            "leave the reversal a few minutes to work in.",
            "- **The reversal ladder is plain 1R, 2R, and 3R** off the reversed "
            "risk. The shipped ladder floors T1 at the product's minimum "
            "distance, which is a live-emission concern that a hypothetical "
            "trade has no reason to inherit.",
            f"- **{never_back} rows never traded back through the entry**, so "
            "their re-entry is NOT ENTERED. It is counted, and it is never "
            "scored as a loss.",
            f"- **{short} of the {len(plays)} hypothetical windows do not "
            "cover their full horizon.** A window is complete when every minute "
            "its product's schedule calls open holds a bar, so a scheduled "
            "closure inside it does not count against it; a window with no open "
            "minute at all measured nothing and is incomplete. The flag moves no "
            "number on this page: a touch stands whatever the missing minutes "
            "hold, and a window that touched nothing scores no R whether it "
            "was complete or not. It is reported because the coverage is real, "
            "not because it changed an answer.",
            "- **UNDECIDED is a trade still open at the horizon**, and "
            f"{open_at_horizon} of the {len(plays)} hypotheticals ended that "
            "way. Neither the ladder nor the stop was touched, so there is no "
            "R to credit and the row is counted rather than folded into a "
            "rate.",
            "- **Fills are exact and free.** Entry at the stop price for the "
            "opposite trade and at the original entry for the re-entry, with "
            "no slippage and no commission on either.",
        ]
    )


def render(items: list[Reversal], since: str, horizon: int, *, run_date: str) -> str:
    wide = stopped(items)
    narrow = stopped_first(items)
    return "\n".join(
        [
            "# What the opposite trade and the re-entry would have done, "
            f"{run_date}",
            "",
            f"Generated by `scripts/score_week_reversal.py --since {since}`. "
            "Every number is measured off `public.minute_bars`. For each signal "
            "whose stop the tape touched, two hypothetical trades are scored: "
            "the **opposite** trade, reversed in direction and entered at the "
            "stop price on the bar that paid it, and a **re-entry**, the "
            "original plan taken again when price next trades back through the "
            "original entry. Both race their stop through `ladder_score`, the "
            "same function the capture leg uses, so the pages resolve a minute "
            "the same way.",
            "",
            f"Constructed signals measured: **{len(items)}**. Stop touched at "
            f"all: **{len(wide)}**. Stop touched before any target: "
            f"**{len(narrow)}**.",
            "",
            "**What these numbers cannot say.** They are geometry rather than "
            "trades. Nothing here says the system would have produced the "
            "opposite signal, or that a trader would have taken it: both "
            "trades are constructed after the fact, on rows selected after the "
            "fact for having lost. The fills are exact and free, and a stop "
            "that pays in fast tape does not fill at its own price. A minute "
            "holding both a hypothetical target and its stop is given to the "
            "stop, so a reversal that runs and fails inside one bar is scored "
            "as a loss. And these are small populations off one week of one "
            "tape, so read the direction and the named rows rather than the "
            "rate.",
            "",
            "## 1. Population A: the stop was touched before any target",
            "",
            f"The {len(narrow)} rows the scoring leg counted as T1 losing to "
            "the stop. These are the rows where the reversal question is "
            "sharpest, because the original plan reached nothing at all.",
            "",
            "### Population A, per variant",
            "",
            variant_table(narrow),
            "",
            "### Population A, per product",
            "",
            cohort_table(narrow, "product"),
            "",
            "### Population A, per side",
            "",
            "The side is the **original** signal's side, so a LONG row's "
            "opposite trade is a short.",
            "",
            cohort_table(narrow, "side"),
            "",
            "## 2. Population B: every row whose stop was touched",
            "",
            f"The {len(wide)} rows whose stop the tape reached at any point in "
            "the window, including the rows that reached a target first and "
            "were stopped afterwards. A reversal on one of those is a trade "
            "against a plan that had already worked.",
            "",
            "### Population B, per variant",
            "",
            variant_table(wide),
            "",
            "### Population B, per product",
            "",
            cohort_table(wide, "product"),
            "",
            "### Population B, per side",
            "",
            cohort_table(wide, "side"),
            "",
            "## 3. Per signal",
            "",
            "Every row in population B. `opposite` is the risk-mirrored "
            "variant, which the conventions below show is the same trade as "
            "the stop-at-entry one. `pop A` marks the rows that reached no "
            "target before the stop.",
            "",
            signal_table(wide),
            "",
            "## 4. Conventions",
            "",
            _conventions(wide, horizon),
        ]
    ) + "\n"


def to_json(items: list[Reversal], since: str, horizon: int) -> dict[str, object]:
    return {
        "since": since,
        "horizon_minutes": horizon,
        "signals": [
            {
                "id": i.row.id,
                "signal_code": i.row.signal_code,
                "instrument": i.row.instrument,
                "product": i.row.product,
                "side": i.row.side,
                "tier": i.row.tier,
                "generated_at": i.row.generated_at.isoformat(),
                "entry": i.row.entry,
                "stop": i.row.stop,
                "r_points": i.row.risk,
                "targets": list(i.row.targets),
                "stop_at": i.stop_at.isoformat() if i.stop_at else None,
                "stop_before_any_target": i.stop_first,
                "hypotheticals": {
                    name: {
                        "outcome": p.outcome,
                        "r": p.r,
                        "entered_at": (
                            p.entered_at.isoformat() if p.entered_at else None
                        ),
                        "window_complete": p.complete,
                    }
                    for name, p in i.hypotheticals.items()
                },
            }
            for i in items
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Measure the opposite trade and the re-entry after a stop."
    )
    parser.add_argument("--since", default="2026-09-01T21:15:03Z")
    parser.add_argument("--json", dest="json_path")
    parser.add_argument("--out", dest="out_path")
    parser.add_argument("--horizon-minutes", type=int, default=1440)
    args = parser.parse_args()

    rows = load_rows(args.since)
    bars = load_bars(rows, args.horizon_minutes)
    stamps = {inst: [b.at for b in series] for inst, series in bars.items()}
    items = [
        measure(
            row,
            bars.get(bar_key(row.instrument), []),
            stamps.get(bar_key(row.instrument), []),
            args.horizon_minutes,
        )
        for row in rows
        if bars.get(bar_key(row.instrument))
    ]
    run_date = datetime.now(timezone.utc).date().isoformat()
    page = render(items, args.since, args.horizon_minutes, run_date=run_date)
    if args.out_path:
        # Written here rather than redirected: PowerShell's `>` adds a UTF-8 BOM
        # on this host and the pre-commit encoding gate refuses the file.
        with open(args.out_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(page)
    else:
        print(page)
    if args.json_path:
        with open(args.json_path, "w", encoding="utf-8") as handle:
            json.dump(
                to_json(stopped(items), args.since, args.horizon_minutes),
                handle,
                indent=2,
            )


if __name__ == "__main__":
    main()

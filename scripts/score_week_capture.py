"""Measure what the week's signals captured past their last target.

Two questions, one pass. How much of the move ran on after the last target was
reached and before the stop ended it, and which of the prices already on the
screen when the signal was written would have been reached first.

Reads the same rows ``scripts/score_week_signals.py`` reads and reuses its
loaders, so the two legs of the review cannot disagree about which signals are
in the window. The bar window is wider here, because the prior day and the
prior cash session are candidate sources and both sit before the signal.

Run from the host: ``docker compose exec`` is the only route to Postgres.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
from collections import defaultdict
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

from booksmart.products.registry import get_product_for_symbol  # noqa: E402
from booksmart.research.episode_outcomes import Bar, forward_window  # noqa: E402
from booksmart.research.signal_capture import (  # noqa: E402
    ATR_MULTIPLES,
    Candidate,
    CandidateRace,
    CappedExcursion,
    LadderScore,
    atr_candidates,
    candidate_races,
    ladder_score,
    mfe_before_stop,
    parse_key_levels,
    parse_trigger_levels,
    prior_cash_session_extremes,
    prior_day_extremes,
)
from booksmart.research.signal_outcomes import (  # noqa: E402
    TargetVerdict,
    excursion_r,
)

CAPTURE_SQL = """
COPY (
    SELECT id, instrument, signal_type, signal_code, confidence, generated_at,
           trigger,
           payload->>'entry_price' AS entry_price,
           payload->>'stop_loss' AS stop_loss,
           payload->'targets' AS targets,
           payload->>'atr_points' AS atr_points,
           payload->>'macro_brief' AS macro_brief
    FROM booksmart_data.signals
    WHERE generated_at > '{since}'
      AND signal_code NOT LIKE 'EP%'
    ORDER BY generated_at
) TO STDOUT WITH CSV HEADER
"""

ATR_LADDER = (1.0, 2.0, 3.0)
"""The ATR ladder the brief asks to be scored, narrower than the candidate set."""

BUCKETS = ((0.0, "< 0"), (0.5, "0 to 0.5"), (1.0, "0.5 to 1"), (2.0, "1 to 2"),
           (3.0, "2 to 3"))

LADDERS = ("mechanical", "key levels", "mechanical + key", "ATR")


@dataclass(frozen=True)
class Clamp:
    """A target the pipeline computed, then pulled back toward the entry."""

    label: str
    raw_price: float
    price: float


@dataclass(frozen=True)
class CaptureRow:
    """One constructed signal with everything the capture question needs."""

    id: int
    instrument: str
    side: str
    signal_code: str
    tier: str | None
    generated_at: datetime
    entry: float
    stop: float
    targets: tuple[float, ...]
    clamps: tuple[Clamp, ...]
    atr_points: float | None
    macro_brief: str
    trigger: str

    @property
    def product(self) -> str:
        return self.instrument.split(":", 1)[0][:2]

    @property
    def risk(self) -> float:
        return abs(self.entry - self.stop)


@dataclass(frozen=True)
class Capture:
    """The measurement for one signal."""

    row: CaptureRow
    capped: CappedExcursion
    whole_day_mfe_r: float | None
    last_target_r: float | None
    last_target_index: int
    beyond_r: float | None
    beyond_day_r: float | None
    races: tuple[CandidateRace, ...]
    clamp_races: tuple[CandidateRace, ...]
    ladders: dict[str, LadderScore]
    fell_back: tuple[str, ...]
    unparsed: tuple[str, ...]
    complete: bool


def _float(value: str | None) -> float | None:
    return float(value) if value else None


def load_rows(since: str) -> list[CaptureRow]:
    rows = []
    for raw in query(CAPTURE_SQL.format(since=since)):
        entry, stop = _float(raw["entry_price"]), _float(raw["stop_loss"])
        printed = json.loads(raw["targets"] or "[]")
        targets = tuple(float(t["price"]) for t in printed)
        clamps = tuple(
            Clamp(t.get("label") or f"T{n}", float(t["raw_price"]), float(t["price"]))
            for n, t in enumerate(printed, start=1)
            if t.get("clamped") and t.get("raw_price") is not None
        )
        if entry is None or stop is None or entry == stop or not targets:
            continue
        rows.append(
            CaptureRow(
                id=int(raw["id"]),
                instrument=raw["instrument"],
                side=raw["signal_type"],
                signal_code=raw["signal_code"] or "",
                tier=raw["confidence"] or None,
                generated_at=datetime.fromisoformat(raw["generated_at"]),
                entry=entry,
                stop=stop,
                targets=targets,
                clamps=clamps,
                atr_points=_float(raw["atr_points"]),
                macro_brief=raw["macro_brief"] or "",
                trigger=raw["trigger"] or "",
            )
        )
    if not rows:
        raise SystemExit(f"no constructed signals after {since}")
    return rows


def load_bars(
    rows: list[CaptureRow], horizon: int, lookback_days: int
) -> dict[str, list[Bar]]:
    """The tape, widened backwards past every candidate source.

    ``score_week_signals`` loads one hour of history because it only measures
    forwards. The prior day and the prior cash session are behind the signal,
    so this reaches back far enough to hold a whole weekend as well.
    """
    lo = min(r.generated_at for r in rows) - timedelta(days=lookback_days)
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
    return dict(bars)


def gather_candidates(
    row: CaptureRow, history: list[Bar]
) -> tuple[tuple[Candidate, ...], tuple[str, ...]]:
    """Every price that was on the screen when the signal was written."""
    parsed = parse_key_levels(row.macro_brief)
    found: list[Candidate] = [*parsed.levels, *parse_trigger_levels(row.trigger)]
    found.extend(atr_candidates(row.side, row.entry, row.atr_points, ATR_MULTIPLES))
    prior_day = prior_day_extremes(history, row.generated_at)
    if prior_day is not None:
        found.append(Candidate(prior_day.high, "prior day high", "prior_day"))
        found.append(Candidate(prior_day.low, "prior day low", "prior_day"))
    prior_cash = prior_cash_session_extremes(history, row.generated_at)
    if prior_cash is not None:
        found.append(Candidate(prior_cash.high, "prior cash high", "prior_cash"))
        found.append(Candidate(prior_cash.low, "prior cash low", "prior_cash"))
    return tuple(found), parsed.unparsed


def _nearest_beyond(
    side: str, reference: float, candidates: tuple[Candidate, ...], limit: int
) -> tuple[float, ...]:
    """The ``limit`` candidates closest to ``reference`` on the trade side."""
    beyond = [
        c.price
        for c in candidates
        if (c.price > reference if side == "LONG" else c.price < reference)
    ]
    ordered = sorted(set(beyond), reverse=side == "SHORT")
    return tuple(ordered[:limit])


def build_ladders(
    row: CaptureRow, candidates: tuple[Candidate, ...], window: list[Bar], done: bool
) -> tuple[dict[str, LadderScore], tuple[str, ...]]:
    """Score the four ladders, falling back to the mechanical one when empty.

    A ladder with no rung is not a zero: the signal would have shipped the
    mechanical ladder on that row, so it scores what the mechanical one scored
    and the fallback is counted rather than hidden.
    """
    def score(rungs) -> LadderScore:
        return ladder_score(
            row.side, row.entry, row.stop, rungs, window, window_complete=done
        )

    keys = tuple(c for c in candidates if c.family == "key_level")
    mechanical = score(row.targets)
    out = {"mechanical": mechanical}
    fell_back: list[str] = []
    proposals = {
        "key levels": _nearest_beyond(row.side, row.entry, keys, 3),
        "mechanical + key": row.targets
        + _nearest_beyond(row.side, row.targets[-1], keys, 1),
        "ATR": tuple(
            c.price
            for c in atr_candidates(row.side, row.entry, row.atr_points, ATR_LADDER)
        ),
    }
    for name, rungs in proposals.items():
        if not rungs:
            out[name] = mechanical
            fell_back.append(name)
            continue
        out[name] = score(rungs)
    return out, tuple(fell_back)


def measure(row: CaptureRow, series: list[Bar], marks: list[datetime], horizon: int) -> Capture:
    hours = get_product_for_symbol(row.instrument).market_hours
    _, window, done = forward_window(
        series, marks, row.generated_at, timedelta(minutes=horizon), hours=hours
    )
    history = [b for b in series if b.at < row.generated_at]
    candidates, unparsed = gather_candidates(row, history)
    ladders, fell_back = build_ladders(row, candidates, window, done)
    mechanical = ladders["mechanical"]
    capped = mfe_before_stop(row.side, row.entry, row.stop, window)
    day = excursion_r(row.side, row.entry, row.stop, window).mfe_r
    beyond = _difference(capped.mfe_r, mechanical.r)
    return Capture(
        row=row,
        capped=capped,
        whole_day_mfe_r=day,
        last_target_r=mechanical.r,
        last_target_index=mechanical.last_index,
        beyond_r=beyond,
        beyond_day_r=_difference(day, mechanical.r),
        races=candidate_races(
            row.side,
            row.entry,
            row.stop,
            row.targets[-1],
            candidates,
            window,
            window_complete=done,
        ),
        clamp_races=candidate_races(
            row.side,
            row.entry,
            row.stop,
            row.targets[-1],
            [Candidate(c.raw_price, c.label, "clamp") for c in row.clamps],
            window,
            window_complete=done,
        ),
        ladders=ladders,
        fell_back=fell_back,
        unparsed=unparsed,
        complete=done,
    )


def _difference(reached: float | None, target: float | None) -> float | None:
    if reached is None or target is None:
        return None
    return reached - target


def _atr_units(points: float | None, atr: float | None) -> float | None:
    if points is None or not atr or atr <= 0:
        return None
    return points / atr


def beyond_points(item: Capture) -> float | None:
    """``beyond_r`` back in points, which is what the ATR unit divides."""
    return None if item.beyond_r is None else item.beyond_r * item.row.risk


def _median(values: list[float]) -> float | None:
    return statistics.median(values) if values else None


def _fmt(value: float | None, places: int = 2) -> str:
    return "n/a" if value is None else f"{value:.{places}f}"


def _stamp(at: datetime | None) -> str:
    return "-" if at is None else at.strftime("%m-%d %H:%M")


def distribution(values: list[float]) -> str:
    """The spread of ``beyond_r`` as counts per band, not as a percentile."""
    counts = [0] * (len(BUCKETS) + 1)
    for value in values:
        placed = False
        for index, (edge, _) in enumerate(BUCKETS):
            if value < edge:
                counts[index] += 1
                placed = True
                break
        if not placed:
            counts[-1] += 1
    names = [name for _, name in BUCKETS] + ["3 or more"]
    return "; ".join(f"{c} in {n}" for n, c in zip(names, counts, strict=True) if c)


def cohort_row(name: str, items: list[Capture], field: str) -> list[str]:
    values = [getattr(i, field) for i in items if getattr(i, field) is not None]
    atr = [
        _atr_units(v * i.row.risk, i.row.atr_points)
        for i, v in ((i, getattr(i, field)) for i in items)
        if v is not None
    ]
    atr = [a for a in atr if a is not None]
    return [
        name,
        str(len(items)),
        str(len(values)),
        _fmt(sum(values)) if values else "n/a",
        _fmt(_median(values)),
        _fmt(sum(atr)) if atr else "n/a",
        _fmt(_median(atr)),
        distribution(values) or "-",
    ]


def cohort_table(items: list[Capture], field: str) -> str:
    groups: dict[str, list[Capture]] = defaultdict(list)
    for item in items:
        groups[f"side {item.row.side}"].append(item)
        groups[f"product {item.row.product}"].append(item)
    rows = [cohort_row("ALL", items, field)]
    rows.extend(cohort_row(name, groups[name], field) for name in sorted(groups))
    return markdown_table(
        ["cohort", "n", "measured", "sum R", "median R", "sum ATR", "median ATR",
         "distribution of R"],
        rows,
    )


def ladder_table(items: list[Capture]) -> str:
    rows = []
    for name in LADDERS:
        scores = [i.ladders[name] for i in items]
        hits = [0, 0, 0, 0]
        for score in scores:
            for index, verdict in enumerate(score.verdicts):
                if verdict is TargetVerdict.HIT_BEFORE_STOP and index < 4:
                    hits[index] += 1
        total = sum(s.r for s in scores if s.r is not None)
        undecided = sum(1 for s in scores if s.r is None)
        fell = sum(1 for i in items if name in i.fell_back)
        rows.append(
            [
                name,
                str(len(scores)),
                *[str(h) for h in hits],
                _fmt(total),
                _fmt(total / len(scores)) if scores else "n/a",
                str(undecided),
                str(fell),
            ]
        )
    return markdown_table(
        ["ladder", "n", "rung 1", "rung 2", "rung 3", "rung 4", "total R",
         "R per signal", "undecided", "fell back"],
        rows,
    )


def ladder_by_side(items: list[Capture]) -> str:
    rows = []
    for side in ("LONG", "SHORT"):
        members = [i for i in items if i.row.side == side]
        if not members:
            continue
        for name in LADDERS:
            scores = [i.ladders[name] for i in members]
            total = sum(s.r for s in scores if s.r is not None)
            rows.append(
                [
                    side,
                    name,
                    str(len(members)),
                    _fmt(total),
                    _fmt(total / len(members)),
                    str(sum(1 for i in members if name in i.fell_back)),
                ]
            )
    return markdown_table(
        ["side", "ladder", "n", "total R", "R per signal", "fell back"], rows
    )


def signal_table(items: list[Capture]) -> str:
    rows = []
    for item in items:
        row = item.row
        rows.append(
            [
                str(row.id),
                row.product,
                row.side,
                _stamp(row.generated_at),
                _fmt(row.risk),
                f"T{item.last_target_index + 1}" if item.last_target_index >= 0 else "-",
                _fmt(item.last_target_r),
                _fmt(item.capped.mfe_r),
                _stamp(item.capped.at),
                _fmt(item.beyond_r),
                _fmt(_atr_units(beyond_points(item), row.atr_points)),
                _fmt(item.whole_day_mfe_r),
                _fmt(item.beyond_day_r),
                "yes" if item.capped.stopped else "no",
                str(len(item.races)),
                str(sum(1 for r in item.races if r.beyond_t3)),
                str(
                    sum(
                        1
                        for r in item.races
                        if r.beyond_t3 and r.verdict is TargetVerdict.HIT_BEFORE_STOP
                    )
                ),
            ]
        )
    return markdown_table(
        ["id", "prod", "side", "generated", "R pts", "last T", "last T R",
         "MFE_R to stop", "MFE at", "beyond R", "beyond ATR", "MFE_R day",
         "beyond day R", "stopped", "cands", "past T3", "past T3 hit"],
        rows,
    )


def reachable_table(items: list[Capture]) -> str:
    """Every candidate past mechanical T3 that the tape actually reached."""
    rows = []
    for item in items:
        for race in item.races:
            if not race.beyond_t3 or race.verdict is not TargetVerdict.HIT_BEFORE_STOP:
                continue
            rows.append(
                [
                    str(item.row.id),
                    item.row.product,
                    item.row.side,
                    race.family,
                    race.name,
                    _fmt(race.price),
                    _fmt(race.distance_r),
                    _fmt(item.last_target_r),
                    _stamp(race.first_touch_at),
                ]
            )
    if not rows:
        return "None."
    return markdown_table(
        ["id", "prod", "side", "family", "name", "price", "distance R",
         "last T R", "first touch"],
        rows,
    )


def family_table(items: list[Capture]) -> str:
    """How each candidate source performed, over every candidate it offered."""
    stats: dict[str, dict[str, int]] = defaultdict(
        lambda: {"n": 0, "hit": 0, "stop": 0, "other": 0, "past_t3": 0, "past_hit": 0}
    )
    for item in items:
        for race in item.races:
            entry = stats[race.family]
            entry["n"] += 1
            if race.verdict is TargetVerdict.HIT_BEFORE_STOP:
                entry["hit"] += 1
            elif race.verdict is TargetVerdict.STOP_FIRST:
                entry["stop"] += 1
            else:
                entry["other"] += 1
            if race.beyond_t3:
                entry["past_t3"] += 1
                if race.verdict is TargetVerdict.HIT_BEFORE_STOP:
                    entry["past_hit"] += 1
    rows = [
        [
            family,
            str(s["n"]),
            str(s["hit"]),
            str(s["stop"]),
            str(s["other"]),
            f"{s['hit'] / s['n']:.0%}" if s["n"] else "n/a",
            str(s["past_t3"]),
            str(s["past_hit"]),
        ]
        for family, s in sorted(stats.items())
    ]
    return markdown_table(
        ["family", "candidates", "hit first", "stop first", "undecided",
         "hit rate", "past T3", "past T3 hit"],
        rows,
    )


def clamp_table(items: list[Capture]) -> str:
    """Every target the pipeline pulled back, against what the tape then did."""
    rows = []
    for item in items:
        by_price = {r.price: r for r in item.clamp_races}
        for clamp in item.row.clamps:
            race = by_price.get(clamp.raw_price)
            risk = item.row.risk
            rows.append(
                [
                    str(item.row.id),
                    item.row.product,
                    item.row.side,
                    clamp.label,
                    _fmt(clamp.raw_price),
                    _fmt(clamp.price),
                    _fmt(abs(clamp.raw_price - item.row.entry) / risk),
                    _fmt(abs(clamp.price - item.row.entry) / risk),
                    race.verdict.value if race else "-",
                    _stamp(race.first_touch_at) if race else "-",
                ]
            )
    if not rows:
        return "None."
    return markdown_table(
        ["id", "prod", "side", "rung", "raw price", "clamped to", "raw R",
         "clamped R", "raw race", "raw first touch"],
        rows,
    )


def _reached_past_t3(
    items: list[Capture], family: str | None = None
) -> list[Capture]:
    """Signals offering a candidate past T3 that the tape reached before the stop."""
    return [
        i
        for i in items
        if any(
            r.beyond_t3
            and r.verdict is TargetVerdict.HIT_BEFORE_STOP
            and (family is None or r.family == family)
            for r in i.races
        )
    ]


def render(items: list[Capture], since: str, horizon: int, *, run_date: str) -> str:
    t3_hit = [
        i
        for i in items
        if i.ladders["mechanical"].verdicts
        and i.ladders["mechanical"].verdicts[-1] is TargetVerdict.HIT_BEFORE_STOP
    ]
    reachable = _reached_past_t3(items)
    key_reachable = _reached_past_t3(items, family="key_level")
    unmeasured = [i.row.id for i in items if i.capped.mfe_r is None]
    unparsed = sum(len(i.unparsed) for i in items)
    return "\n".join(
        [
            f"# What the week's signals captured, {run_date}",
            "",
            f"Generated by `scripts/score_week_capture.py --since {since}`. Every "
            "number is measured off `public.minute_bars`. The target races come "
            "from `score_constructed`, the same function the scoring leg uses, so "
            "the two pages resolve a minute the same way.",
            "",
            f"Constructed signals: **{len(items)}**. Reached mechanical T3 before "
            f"the stop: **{len(t3_hit)}**. Carried at least one candidate past T3 "
            f"that the tape reached before the stop: **{len(reachable)}**, of "
            f"which **{len(key_reachable)}** had a named key level past T3 that "
            f"the tape reached. Unparsed level lines: **{unparsed}**. Rows with "
            f"no bar before the stop, so no capped excursion: "
            f"**{len(unmeasured)}** "
            f"({', '.join(str(i) for i in unmeasured) or 'none'}).",
            "",
            "## 1. Per signal",
            "",
            "`MFE_R to stop` is the best excursion before the first bar touching "
            "the stop; `MFE_R day` is the unconditional excursion over the whole "
            f"{horizon}-minute window and is **not** conditional on the stop. "
            "`beyond R` is the first minus the R of the last target reached.",
            "",
            signal_table(items),
            "",
            "## 2. Left on the table, conditional on the stop",
            "",
            "`beyond_r` over all constructed signals, by side then by product. "
            "ATR columns cover only the rows carrying an `atr_points`.",
            "",
            cohort_table(items, "beyond_r"),
            "",
            f"### The {len(t3_hit)} that reached T3 before the stop",
            "",
            cohort_table(t3_hit, "beyond_r"),
            "",
            "## 3. Left on the table, whole day",
            "",
            "The same figure against the unconditional excursion. This is not "
            "conditional on the stop, so a row whose stop was hit still counts "
            "the move that followed it. Read it as the ceiling, not the result.",
            "",
            cohort_table(items, "beyond_day_r"),
            "",
            f"### The {len(t3_hit)} that reached T3 before the stop",
            "",
            cohort_table(t3_hit, "beyond_day_r"),
            "",
            "## 4. Ladders",
            "",
            "Each ladder is scored exactly as the mechanical one is: every rung "
            "races the stop on its own, and the R credited is that of the "
            "furthest rung reached first. A ladder with no candidate on a row "
            "scores what the mechanical ladder scored there, counted as "
            "`fell back`.",
            "",
            ladder_table(items),
            "",
            "### By side",
            "",
            ladder_by_side(items),
            "",
            "## 5. Candidates by family",
            "",
            family_table(items),
            "",
            "## 6. Reachable targets past mechanical T3",
            "",
            reachable_table(items),
            "",
            "## 7. Targets the pipeline moved itself",
            "",
            "`_clamp_targets_to_blocks` at `src/booksmart/ai/orchestrator.py:3822` "
            "already places a target on a structural price: a rung landing on or "
            "inside a Tier-A or Tier-B heatmap block is pulled to that block's "
            "front-run price. It is one-directional by rule at `:3897`, never "
            "moved away from the entry, and the payload keeps the price it "
            "replaced. `raw race` is that discarded price run against the stop, "
            "so a `HIT_BEFORE_STOP` there is R the clamp gave up.",
            "",
            clamp_table(items),
            "",
            "## 8. Conventions",
            "",
            _conventions(items, horizon),
        ]
    ) + "\n"


def _off_nominal(row: CaptureRow) -> int:
    """Return the 1-based index of the first rung off its nominal R, else 0."""
    if row.risk <= 0:
        return 0
    for n, price in enumerate(row.targets, start=1):
        if abs(abs(price - row.entry) / row.risk - n) > 0.01:
            return n
    return 0


def _conventions(items: list[Capture], horizon: int) -> str:
    undecided = sum(
        1 for i in items for r in i.races
        if r.verdict not in (TargetVerdict.HIT_BEFORE_STOP, TargetVerdict.STOP_FIRST)
    )
    races = sum(len(i.races) for i in items)
    no_atr = sum(1 for i in items if not i.row.atr_points)
    duplicated = sum(
        len(i.races) - len({r.price for r in i.races}) for i in items
    )
    off_nominal = sum(1 for i in items if _off_nominal(i.row))
    t1_off = sum(1 for i in items if _off_nominal(i.row) == 1)
    clamped = sum(1 for i in items if i.row.clamps)
    return "\n".join(
        [
            "- **The stop bar is excluded whatever it holds.** A minute reaching "
            "both the stop and the high of the move cannot be ordered inside "
            "itself, and a plan with a resting stop does not get the better half.",
            f"- **A rung's R is read off its price, not its index.** On "
            f"{off_nominal} of the {len(items)} rows at least one rung sits at a "
            "distance that is not its nominal multiple of the printed stop. Two "
            "mechanisms produce that, both measured: `_target_prices` floors T1 "
            f"at the product's minimum-T1 distance, which moves T1 on {t1_off} "
            f"rows, and `_clamp_targets_to_blocks` pulls a rung back onto a "
            f"heatmap block on {clamped} rows. A ladder scored off the index "
            "would credit those rows with R the printed plan never offered.",
            "- **A candidate at or behind the entry is dropped, not raced.** It is "
            "not a target, and racing it would credit the plan for a price it "
            "started on. `beyond T3` is strict too, so a level exactly on T3 is "
            "not past it.",
            "- **`beyond_r` is negative when the stop ended the move before the "
            "last target held.** A row whose T1 lost to the stop scores its last "
            "target at -1R, so a small positive excursion still reads positive.",
            f"- **{races} candidate races, {undecided} of them undecided.** An "
            "undecided race is AMBIGUOUS or UNSCORABLE and is counted, never "
            "folded into a rate.",
            f"- **{duplicated} candidates share a price with another candidate on "
            "the same signal**, most often a call wall and a put wall printed at "
            "one level. Both are kept, because the family counts answer which "
            "source offered a reachable price and each source did offer it.",
            f"- **{no_atr} rows carry no `atr_points`**, so they have no ATR "
            "column and no ATR ladder; those rows fall back to the mechanical "
            "score rather than scoring zero.",
            f"- **The forward window is {horizon} minutes**, and it is complete "
            "when every minute its product's schedule calls open holds a bar, so "
            "a scheduled closure inside it does not count against it; a window with "
            "no open minute at all measured nothing and is incomplete. Completeness changes no "
            "verdict reached by a touch.",
            "- **Prior day** is the most recent New York calendar day before the "
            "one the signal was written on, excluded whole rather than truncated. "
            "**Prior cash session** is the most recent 09:30 to 16:00 New York "
            "session that had already closed when the signal was written.",
        ]
    )


def to_json(items: list[Capture], since: str, horizon: int) -> dict[str, object]:
    return {
        "since": since,
        "horizon_minutes": horizon,
        "signals": [
            {
                "id": i.row.id,
                "instrument": i.row.instrument,
                "product": i.row.product,
                "side": i.row.side,
                "tier": i.row.tier,
                "generated_at": i.row.generated_at.isoformat(),
                "entry": i.row.entry,
                "stop": i.row.stop,
                "r_points": i.row.risk,
                "targets": list(i.row.targets),
                "atr_points": i.row.atr_points,
                "window_complete": i.complete,
                "mfe_before_stop_points": i.capped.mfe_points,
                "mfe_before_stop_r": i.capped.mfe_r,
                "mfe_before_stop_atr": _atr_units(
                    i.capped.mfe_points, i.row.atr_points
                ),
                "mfe_before_stop_at": (
                    i.capped.at.isoformat() if i.capped.at else None
                ),
                "stopped": i.capped.stopped,
                "bars_before_stop": i.capped.bars_used,
                "whole_day_mfe_r": i.whole_day_mfe_r,
                "last_target_index": i.last_target_index,
                "last_target_r": i.last_target_r,
                "beyond_r": i.beyond_r,
                "beyond_points": beyond_points(i),
                "beyond_atr": _atr_units(beyond_points(i), i.row.atr_points),
                "beyond_day_r": i.beyond_day_r,
                "unparsed_level_lines": list(i.unparsed),
                "clamps": [
                    {
                        "label": c.label,
                        "raw_price": c.raw_price,
                        "price": c.price,
                        "raw_verdict": next(
                            (
                                r.verdict.value
                                for r in i.clamp_races
                                if r.price == c.raw_price
                            ),
                            None,
                        ),
                    }
                    for c in i.row.clamps
                ],
                "ladders": {
                    name: {
                        "r": s.r,
                        "rungs": list(s.rungs),
                        "verdicts": [v.value for v in s.verdicts],
                        "last_index": s.last_index,
                        "fell_back": name in i.fell_back,
                    }
                    for name, s in i.ladders.items()
                },
                "candidates": [
                    {
                        "price": r.price,
                        "name": r.name,
                        "family": r.family,
                        "distance_r": r.distance_r,
                        "beyond_t3": r.beyond_t3,
                        "verdict": r.verdict.value,
                        "first_touch_at": (
                            r.first_touch_at.isoformat() if r.first_touch_at else None
                        ),
                    }
                    for r in i.races
                ],
            }
            for i in items
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Measure capture past the last target.")
    parser.add_argument("--since", default="2026-09-01T21:15:03Z")
    parser.add_argument("--json", dest="json_path")
    parser.add_argument("--out", dest="out_path")
    parser.add_argument("--horizon-minutes", type=int, default=1440)
    parser.add_argument("--lookback-days", type=int, default=5)
    args = parser.parse_args()

    rows = load_rows(args.since)
    bars = load_bars(rows, args.horizon_minutes, args.lookback_days)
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
            json.dump(to_json(items, args.since, args.horizon_minutes), handle, indent=2)


if __name__ == "__main__":
    main()

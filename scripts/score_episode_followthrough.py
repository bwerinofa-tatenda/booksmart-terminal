"""Score whether a promoted episode precedes ACTION, not only a direction.

``score_episode_outcomes.py`` asks whether T3 was hit. This asks, over the same
forward horizon and against the same local control, three things in T3 units:
the realised range (direction-agnostic), the favourable excursion in the
episode's side, and the adverse excursion against it. A type that raises the
range but not the favourable excursion precedes a move it has the wrong sign
on; a type that raises neither precedes nothing. Reads only. Run from the host:

    python scripts/score_episode_followthrough.py
    python scripts/score_episode_followthrough.py --horizons 15,30,60 --min-rows 30
"""

from __future__ import annotations

import argparse
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from statistics import fmean, pstdev

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

from booksmart.research.episode_outcomes import (  # noqa: E402
    Bar,
    _window_complete,
    favourable_excursion,
    forward_window,
    t3_distance,
)
from scripts.score_episode_outcomes import (  # noqa: E402
    Episode,
    control_window,
    load,
    query,
    table,
)

DURATION_SQL = """
COPY (SELECT id, duration_seconds FROM public.pattern_episodes) TO STDOUT WITH CSV HEADER
"""

DURATION_EDGES_S = (60, 300, 900)


def duration_bucket(seconds: float | None) -> str:
    if seconds is None:
        return "UNKNOWN"
    for edge in DURATION_EDGES_S:
        if seconds < edge:
            return f"<{edge}s"
    return f">={DURATION_EDGES_S[-1]}s"


@dataclass(frozen=True)
class Excursions:
    """Range, favourable and adverse excursion over one window, in T3 units."""

    range_: float
    mfe: float
    mae: float


def excursions(side: str, reference: float, bars: list[Bar], t3: float) -> Excursions:
    against = "SHORT" if side == "LONG" else "LONG"
    mfe = favourable_excursion(side, reference, bars)
    mae = favourable_excursion(against, reference, bars)
    assert mfe is not None and mae is not None
    span = max(b.high for b in bars) - min(b.low for b in bars)
    return Excursions(span / t3, mfe / t3, mae / t3)


Control = dict[tuple[str, str], tuple[list[datetime], list[Excursions]]]


def control_samples(bars: dict[str, list[Bar]], horizon: timedelta) -> Control:
    """Every complete minute of tape, long and short, scored as if an episode."""
    out: Control = {}
    for instrument, series in bars.items():
        stamps = [b.at for b in series]
        t3 = t3_distance(instrument)
        for side in ("LONG", "SHORT"):
            ats: list[datetime] = []
            rows: list[Excursions] = []
            for index, bar in enumerate(series):
                window = control_window(series, stamps, index, horizon)
                if not _window_complete(window, bar.at, horizon):
                    continue
                ats.append(bar.at)
                rows.append(excursions(side, bar.close, window, t3))
            out[(instrument, side)] = (ats, rows)
    return out


def local_mean(
    control: Control, episode: Episode, neighbourhood: timedelta
) -> Excursions | None:
    ats, rows = control.get((episode.instrument, episode.side), ([], []))
    lo = bisect_left(ats, episode.resolved_at - neighbourhood)
    hi = bisect_right(ats, episode.resolved_at + neighbourhood)
    inside = rows[lo:hi]
    if not inside:
        return None
    return Excursions(
        fmean(r.range_ for r in inside),
        fmean(r.mfe for r in inside),
        fmean(r.mae for r in inside),
    )


@dataclass(frozen=True)
class Scored:
    episode: Episode
    own: Excursions
    local: Excursions


def score_one(
    subject,
    bars: dict[str, list[Bar]],
    stamps: dict[str, list[datetime]],
    control: Control,
    horizon: timedelta,
    neighbourhood: timedelta,
) -> Scored | None:
    """Score one subject reading only instrument, side and resolved_at."""
    series = bars.get(subject.instrument)
    if not series:
        return None
    reference, window, complete = forward_window(
        series, stamps[subject.instrument], subject.resolved_at, horizon
    )
    if reference is None or not complete:
        return None
    local = local_mean(control, subject, neighbourhood)
    if local is None:
        return None
    own = excursions(subject.side, reference, window, t3_distance(subject.instrument))
    return Scored(subject, own, local)


def score_all(
    episodes: list[Episode],
    bars: dict[str, list[Bar]],
    horizon: timedelta,
    neighbourhood: timedelta,
) -> list[Scored]:
    control = control_samples(bars, horizon)
    stamps = {inst: [b.at for b in series] for inst, series in bars.items()}
    scored: list[Scored] = []
    for episode in episodes:
        if episode.verdict != "PROMOTED":
            continue
        one = score_one(episode, bars, stamps, control, horizon, neighbourhood)
        if one is not None:
            scored.append(one)
    return scored


def z_score(deltas: list[float]) -> float:
    if len(deltas) < 2:
        return 0.0
    sd = pstdev(deltas)
    return fmean(deltas) / (sd / len(deltas) ** 0.5) if sd else 0.0


def verdict(d_range: float, z_range: float, d_mfe: float, d_mae: float) -> str:
    """Which of the four bins a cell lands in. Thresholds are in T3 units."""
    if d_range < 0.05 or z_range < 2.0:
        return "flat"
    if d_mfe - d_mae > 0.05:
        return "action, with side"
    if d_mae - d_mfe > 0.05:
        return "action, AGAINST side"
    return "action, no side"


def summarise(rows: list[Scored]) -> list[str]:
    d_range = [s.own.range_ - s.local.range_ for s in rows]
    d_mfe = [s.own.mfe - s.local.mfe for s in rows]
    d_mae = [s.own.mae - s.local.mae for s in rows]
    beat = sum(d > 0 for d in d_range) / len(rows)
    dr, dm, da = fmean(d_range), fmean(d_mfe), fmean(d_mae)
    z = z_score(d_range)
    return [
        str(len(rows)),
        f"{fmean(s.own.range_ for s in rows):.2f}",
        f"{fmean(s.local.range_ for s in rows):.2f}",
        f"{dr:+.2f}",
        f"{z:+.1f}",
        f"{100 * beat:.0f}%",
        f"{dm:+.2f}",
        f"{da:+.2f}",
        verdict(dr, z, dm, da),
    ]


HEADERS = ["n", "range", "ctl", "d_range", "z", "beat", "d_mfe", "d_mae", "bin"]


def emit(title: str, scored: list[Scored], key, labels: list[str], min_rows: int) -> None:
    groups: dict[tuple[str, ...], list[Scored]] = defaultdict(list)
    for s in scored:
        groups[key(s.episode)].append(s)
    rows = [
        [*k, *summarise(v)]
        for k, v in sorted(groups.items(), key=lambda kv: -len(kv[1]))
        if len(v) >= min_rows
    ]
    print(f"\n{title}\n")
    print(table(rows, [*labels, *HEADERS]))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizons", default="15,60")
    parser.add_argument("--control-window-minutes", type=int, default=60)
    parser.add_argument("--min-rows", type=int, default=10)
    args = parser.parse_args()
    neighbourhood = timedelta(minutes=args.control_window_minutes)

    episodes, bars = load()
    durations = {
        int(r["id"]): float(r["duration_seconds"]) if r["duration_seconds"] else None
        for r in query(DURATION_SQL)
    }
    print(f"episodes: {len(episodes)}, PROMOTED only are scored; units are T3 distances")
    print("targets:  " + ", ".join(f"{i} T3={t3_distance(i):g}" for i in sorted(bars)))
    print(
        "columns:  range/ctl = mean realised range, own vs local control;"
        " d_* = own minus local; z on d_range; beat = share of rows above their control"
    )

    for minutes in (int(m) for m in args.horizons.split(",")):
        horizon = timedelta(minutes=minutes)
        scored = score_all(episodes, bars, horizon, neighbourhood)
        print(f"\n# horizon {minutes} min: {len(scored)} rows scored")
        emit("## by type", scored, lambda e: (e.episode_type,), ["type"], args.min_rows)
        emit(
            "## by type and instrument",
            scored,
            lambda e: (e.episode_type, e.instrument),
            ["type", "instrument"],
            args.min_rows,
        )
        emit(
            "## by type and confirmed regime",
            scored,
            lambda e: (e.episode_type, e.confirmed_regime or "UNKNOWN"),
            ["type", "regime"],
            max(args.min_rows, 20),
        )
        emit(
            "## by type and session",
            scored,
            lambda e: (e.episode_type, e.session_bucket),
            ["type", "session"],
            max(args.min_rows, 20),
        )
        emit(
            "## by type and open-to-promote duration",
            scored,
            lambda e: (e.episode_type, duration_bucket(durations.get(e.id))),
            ["type", "duration"],
            max(args.min_rows, 20),
        )


if __name__ == "__main__":
    main()

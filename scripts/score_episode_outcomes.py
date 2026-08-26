"""Score the episode log against a T3-scale target, with its control (P5, 5.5).

Reads ``public.pattern_episodes`` and ``public.minute_bars`` and prints the
tables that seed the calibration matrix. It writes nothing and changes nothing.

**The control runs first, and it is not decoration.** It scores every minute of
the same window on the same rule, long and short, as if an episode had resolved
there. That is the hit rate of no information at all. If an episode type carries
nothing, its hit rate equals the baseline's; without the baseline printed beside
it, any hit rate at all reads as a result. This is DE-9's method, and it is the
reason that phase's forward numbers survived.

Run from the host. Postgres publishes no host port here (the caddy overlay
clears it), so every query goes through ``docker compose exec``.

    python scripts/score_episode_outcomes.py
    python scripts/score_episode_outcomes.py --horizon-minutes 30
"""

from __future__ import annotations

import argparse
import csv
import io
import subprocess
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta

sys.path.insert(0, "src")

from booksmart.research.episode_outcomes import (  # noqa: E402
    Bar,
    OutcomeVerdict,
    cell_key,
    local_rate,
    score_episode,
    t3_distance,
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

EPISODES_SQL = """
COPY (
    SELECT id, episode_type, instrument, side, verdict, resolved_at,
           session_bucket, confirmed_regime
    FROM public.pattern_episodes
    ORDER BY resolved_at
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


@dataclass(frozen=True)
class Episode:
    id: int
    episode_type: str
    instrument: str
    side: str
    verdict: str
    resolved_at: datetime
    session_bucket: str
    confirmed_regime: str | None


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


def load() -> tuple[list[Episode], dict[str, list[Bar]]]:
    episodes = [
        Episode(
            id=int(row["id"]),
            episode_type=row["episode_type"],
            instrument=row["instrument"],
            side=row["side"],
            verdict=row["verdict"],
            resolved_at=datetime.fromisoformat(row["resolved_at"]),
            session_bucket=row["session_bucket"],
            confirmed_regime=row["confirmed_regime"] or None,
        )
        for row in query(EPISODES_SQL)
    ]
    if not episodes:
        raise SystemExit("no episodes in the log")

    lo = min(e.resolved_at for e in episodes) - timedelta(hours=2)
    hi = max(e.resolved_at for e in episodes) + timedelta(hours=4)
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
    return episodes, dict(bars)


def forward_window(
    series: list[Bar], stamps: list[datetime], at: datetime, horizon: timedelta
) -> tuple[float | None, list[Bar], bool]:
    """The reference price, the bars ahead of it, and whether they run out.

    The reference is the close of the bar containing ``at``. The window is
    strictly after it, so the bar the episode resolved inside cannot be scored
    as its own outcome.
    """
    prior = bisect_right(stamps, at) - 1
    if prior < 0:
        return None, [], False
    start = bisect_right(stamps, at)
    end = bisect_left(stamps, at + horizon)
    complete = bool(stamps) and stamps[-1] >= at + horizon
    return series[prior].close, series[start:end], complete


def score_all(
    episodes: list[Episode], bars: dict[str, list[Bar]], horizon: timedelta
) -> list[tuple[Episode, object]]:
    scored = []
    stamps = {inst: [b.at for b in series] for inst, series in bars.items()}
    for episode in episodes:
        series = bars.get(episode.instrument, [])
        if not series:
            scored.append((episode, None))
            continue
        reference, window, complete = forward_window(
            series, stamps[episode.instrument], episode.resolved_at, horizon
        )
        if reference is None:
            scored.append((episode, None))
            continue
        scored.append(
            (
                episode,
                score_episode(
                    episode.instrument,
                    episode.side,
                    reference,
                    window,
                    window_complete=complete,
                ),
            )
        )
    return scored


def control_samples(
    bars: dict[str, list[Bar]],
    horizon: timedelta,
    lo: datetime,
    hi: datetime,
) -> dict[tuple[str, str], list[tuple[datetime, bool]]]:
    """One entry per minute of the window: would an episode here have hit?

    This is the hit rate of no information, kept per minute rather than
    collapsed to one number, so ``local_rate`` can read the neighbourhood an
    episode actually stood in.
    """
    out: dict[tuple[str, str], list[tuple[datetime, bool]]] = {}
    for instrument, series in bars.items():
        stamps = [b.at for b in series]
        t3 = t3_distance(instrument)
        for side in ("LONG", "SHORT"):
            samples: list[tuple[datetime, bool]] = []
            for index, bar in enumerate(series):
                if not (lo <= bar.at <= hi):
                    continue
                end = bisect_left(stamps, bar.at + horizon)
                window = series[index + 1 : end]
                if not window or stamps[-1] < bar.at + horizon:
                    continue
                if side == "LONG":
                    excursion = max(b.high for b in window) - bar.close
                else:
                    excursion = bar.close - min(b.low for b in window)
                samples.append((bar.at, excursion >= t3))
            out[(instrument, side)] = samples
    return out


def rate(hits: int, scored: int) -> str:
    return f"{100.0 * hits / scored:.1f}%" if scored else "n/a"


def table(rows: list[list[str]], headers: list[str]) -> str:
    widths = [
        max(len(headers[i]), *(len(r[i]) for r in rows)) if rows else len(headers[i])
        for i in range(len(headers))
    ]
    line = "| " + " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)) + " |"
    rule = "|" + "|".join("-" * (w + 2) for w in widths) + "|"
    body = [
        "| " + " | ".join(c.ljust(widths[i]) for i, c in enumerate(r)) + " |"
        for r in rows
    ]
    return "\n".join([line, rule, *body])


def tally(
    scored: list[tuple[Episode, object]],
    key,
    samples: dict[tuple[str, str], list[tuple[datetime, bool]]],
    control_window: timedelta,
) -> dict[object, tuple[int, int, int, float]]:
    """Hits, misses, unscorables and EXPECTED hits per key.

    The expected count is the sum of each episode's own control rate, taken for
    its instrument, its side, and the minutes around the time it resolved. Two
    confounds make that necessary rather than fussy. The three products
    baseline between 23% and 42% here, so a pooled rate against one baseline
    would report whichever product filled the bucket; and episodes cluster in
    time with volatility, so a session-wide baseline hands every cluster that
    landed in a move a lift it did not earn.

    An episode with no control minutes near it is counted UNSCORABLE rather
    than scored against nothing.
    """
    out: dict[object, list[float]] = defaultdict(lambda: [0, 0, 0, 0.0])
    for episode, score in scored:
        bucket = out[key(episode)]
        expected = (
            None
            if score is None
            else local_rate(
                samples.get((episode.instrument, episode.side), []),
                episode.resolved_at,
                control_window,
            )
        )
        if score is None or expected is None or score.outcome is OutcomeVerdict.UNSCORABLE:
            bucket[2] += 1
            continue
        bucket[3] += expected
        if score.outcome is OutcomeVerdict.HIT:
            bucket[0] += 1
        else:
            bucket[1] += 1
    return {k: (int(v[0]), int(v[1]), int(v[2]), v[3]) for k, v in out.items()}


def lift(hits: int, scored_n: int, expected: float) -> str:
    """Observed minus expected, in points of hit rate. The whole result."""
    if not scored_n:
        return "n/a"
    return f"{100.0 * (hits - expected) / scored_n:+.1f}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--horizon-minutes", type=int, default=60)
    parser.add_argument("--control-window-minutes", type=int, default=60)
    args = parser.parse_args()
    horizon = timedelta(minutes=args.horizon_minutes)
    control_window = timedelta(minutes=args.control_window_minutes)

    episodes, bars = load()
    lo = min(e.resolved_at for e in episodes)
    hi = max(e.resolved_at for e in episodes)

    print(f"episodes: {len(episodes)}")
    print(f"window:   {lo.isoformat()} to {hi.isoformat()}")
    print(f"horizon:  {args.horizon_minutes} min")
    print("targets:  " + ", ".join(f"{i} T3={t3_distance(i):g}" for i in sorted(bars)))

    print("\n## Control: the hit rate of no information\n")
    samples = control_samples(bars, horizon, lo, hi)
    rows = [
        [inst, side, str(len(s)), str(sum(h for _, h in s)), rate(sum(h for _, h in s), len(s))]
        for (inst, side), s in sorted(samples.items())
    ]
    print(table(rows, ["instrument", "side", "minutes", "hits", "rate"]))
    print(
        "\nSession-wide, shown for context only. Every lift below is against"
        f" the +/-{args.control_window_minutes} min neighbourhood of the episode instead."
    )

    scored = score_all(episodes, bars, horizon)

    def emit(title: str, key, headers: list[str], cells):
        """One table, biggest bucket first, with its lift over the control."""
        counted = tally(scored, key, samples, control_window)
        ranked = sorted(
            counted.items(), key=lambda kv: (-(kv[1][0] + kv[1][1]), cells(kv[0]))
        )
        rows = [
            [*cells(k), str(h + m), str(h), str(u), rate(h, h + m), lift(h, h + m, x)]
            for k, (h, m, u, x) in ranked
        ]
        print(f"\n{title}\n")
        print(table(rows, [*headers, "scored", "hit", "unscorable", "rate", "lift"]))
        return counted

    emit(
        "## By instrument",
        lambda e: (e.instrument, e.side),
        ["instrument", "side"],
        lambda k: k,
    )
    emit(
        "## By episode type",
        lambda e: e.episode_type,
        ["episode type"],
        lambda k: (k,),
    )
    emit(
        "## By type and side",
        lambda e: (e.episode_type, e.side),
        ["episode type", "side"],
        lambda k: k,
    )
    matrix = emit(
        "## The 5.5 matrix",
        lambda e: cell_key(
            episode_type=e.episode_type,
            confirmed_regime=e.confirmed_regime,
            session_bucket=e.session_bucket,
            value_position=None,
        ),
        ["type", "regime", "session", "value"],
        lambda k: (k.episode_type, k.regime, k.session, k.value_position),
    )
    populated = sum(1 for v in matrix.values() if v[0] + v[1])
    print(f"\ncells: {len(matrix)}, of which scored: {populated}")
    print("lift is observed minus baseline-expected, in points of hit rate.")


if __name__ == "__main__":
    main()

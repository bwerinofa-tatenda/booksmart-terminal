#!/usr/bin/env python3
"""Replay the episode bias ledger over stored episodes (EI-2). READ-ONLY.

Reconstructs events from ``public.pattern_episodes`` and drives a real
``BiasLedger`` through them. Nothing here reimplements the ledger's arithmetic,
which is the point: the instrument cannot disagree with ``ledger.py``. Not
``replay_emission_decision.py``, which replays the SIGNAL gate.

Cycle boundary, the one place this is not the runner: the runner evaluates a
side once per processing cycle at the latest ``resolved_at`` it saw, so a cycle
can batch stamps, while this evaluates at every distinct ``resolved_at``.
Conviction agrees wherever the stamps coincide, because ``score`` reads only
what was filed by then, so the extra anchors do not join.
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime, timedelta
from math import comb
from pathlib import Path
from typing import Iterable, Sequence

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from booksmart.config import load_episodes_config  # noqa: E402
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict  # noqa: E402
from booksmart.episodes.ledger import BiasLedger, LedgerConfig  # noqa: E402
from booksmart.killzones.scheduler import KillzoneScheduler  # noqa: E402
from booksmart.products.templates import load_template, template_path_by_product  # noqa: E402
from booksmart.research.episode_outcomes import Bar, t3_distance  # noqa: E402

PSQL = [
    "docker", "compose", "--env-file", ".env.prod", "-p", "booksmart",
    "exec", "-T", "timescaledb", "psql", "-U", "booksmart", "-d", "booksmart",
]

EPISODES_SQL = """
COPY (
    SELECT episode_type, instrument, side, verdict, level_price,
           opened_at, resolved_at, session_bucket, instant_regime,
           confirmed_regime, transitions
    FROM public.pattern_episodes
    WHERE resolved_at IS NOT NULL {since}
    ORDER BY resolved_at
) TO STDOUT WITH CSV HEADER
"""

BARS_SQL = """
COPY (
    SELECT instrument, timestamp, high, low, close
    FROM public.minute_bars
    WHERE timestamp IS NOT NULL {since}
    ORDER BY instrument, timestamp
) TO STDOUT WITH CSV HEADER
"""


def query(sql: str) -> list[dict[str, str]]:
    """Run one query through the container and parse its CSV.

    Nothing from ``.env.prod`` reaches this output: ``exec`` resolves the file
    to build the environment and never renders it, unlike ``compose config``.
    """
    result = subprocess.run(
        [*PSQL, "-c", sql],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(f"psql failed ({result.returncode}):\n{result.stderr}")
    return list(csv.DictReader(io.StringIO(result.stdout)))


def parse_stamp(raw: str) -> datetime:
    return datetime.fromisoformat(raw.replace(" ", "T"))


def parse_transitions(raw: str) -> tuple[tuple[str, datetime], ...]:
    """The stored ``[[phase, iso], ...]``; a NULL column arrives as ``""``."""
    return tuple((phase, parse_stamp(at)) for phase, at in json.loads(raw)) if raw else ()


def product_of(instrument: str) -> str:
    """``GCZ6`` to ``GC``, for report grouping only."""
    return instrument.split(":", 1)[0].strip().upper()[:2]


def load_events(since: str | None = None) -> list[EpisodeEvent]:
    """Every resolved episode, oldest first. Rows with an unknown verdict are
    dropped and counted rather than coerced."""
    clause = f"AND resolved_at >= '{since}'" if since else ""
    events, skipped = [], 0
    for row in query(EPISODES_SQL.format(since=clause)):
        try:
            verdict = EpisodeVerdict(row["verdict"])
        except ValueError:
            skipped += 1
            continue
        events.append(
            EpisodeEvent(
                episode_type=row["episode_type"],
                instrument=row["instrument"],
                side=row["side"],
                level_price=float(row["level_price"]),
                verdict=verdict,
                opened_at=parse_stamp(row["opened_at"]),
                resolved_at=parse_stamp(row["resolved_at"]),
                session_bucket=row["session_bucket"] or "",
                instant_regime=row["instant_regime"] or "",
                confirmed_regime=row["confirmed_regime"] or "",
                transitions=parse_transitions(row["transitions"]),
            )
        )
    print(f"episodes {len(events)}, unknown verdict {skipped}", file=sys.stderr)
    return events


def load_bars(since: str | None = None) -> dict[str, list[Bar]]:
    clause = f"AND timestamp >= '{since}'" if since else ""
    bars: dict[str, list[Bar]] = defaultdict(list)
    for row in query(BARS_SQL.format(since=clause)):
        bars[row["instrument"]].append(
            Bar(at=parse_stamp(row["timestamp"]), high=float(row["high"]),
                low=float(row["low"]), close=float(row["close"]))
        )
    for series in bars.values():
        series.sort(key=lambda bar: bar.at)
    return dict(bars)


def cycles(
    events: Sequence[EpisodeEvent],
) -> list[tuple[str, datetime, list[EpisodeEvent]]]:
    """One entry per (instrument, resolved_at), in time order."""
    grouped: dict[tuple[str, datetime], list[EpisodeEvent]] = defaultdict(list)
    for event in events:
        grouped[(event.instrument, event.resolved_at)].append(event)
    return [
        (instrument, at, grouped[(instrument, at)])
        for instrument, at in sorted(grouped, key=lambda key: (key[1], key[0]))
    ]


@dataclass(frozen=True)
class Anchor:
    """One gate evaluation, carrying the numbers the live log line carries."""

    instrument: str
    side: str
    at: datetime
    conviction: float
    raw_conviction: float
    emit: bool
    conviction_met: bool
    fresh_type: str | None


def replay(
    events: Sequence[EpisodeEvent],
    config: LedgerConfig | None = None,
    *,
    enabled: bool = True,
) -> list[Anchor]:
    """Drive a real ledger per instrument and record every gate evaluation.

    The side evaluated is the one ``filing_side`` names, whenever an episode
    resolves, EXPIRED included: ``observe`` files nothing for one, but the
    runner marks that side pending regardless, so the evaluation happens
    either way.
    """
    ledgers: dict[str, BiasLedger] = {}
    anchors: list[Anchor] = []
    for instrument, at, group in cycles(events):
        ledger = ledgers.get(instrument)
        if ledger is None:
            ledger = ledgers[instrument] = BiasLedger(instrument, config)
        touched: list[str] = []
        for event in group:
            ledger.observe(event)
            side = ledger.filing_side(event)
            if side not in touched:
                touched.append(side)
        for side in touched:
            decision = ledger.emission_check(side, at, enabled=enabled)
            fresh = decision.fresh_confirmation
            anchors.append(
                Anchor(
                    instrument=instrument,
                    side=side,
                    at=at,
                    conviction=decision.conviction,
                    raw_conviction=decision.raw_conviction,
                    emit=decision.emit,
                    conviction_met=decision.conviction_met,
                    fresh_type=fresh.episode_type if fresh is not None else None,
                )
            )
    return anchors


def race(
    instrument: str,
    side: str,
    at: datetime,
    bars: dict[str, list[Bar]],
    distance: float,
    horizon_min: int = 60,
) -> str | None:
    """WIN, LOSS, AMBIG or NEITHER: which side of the target is touched first.

    ``None`` when the tape cannot answer, which is no reference bar or a
    horizon running past the end of the series. AMBIG is one bar touching both
    bounds: a minute bar cannot order two touches inside itself, and calling it
    either way would decide the result by a coin flip.
    """
    series = bars.get(instrument) or bars.get(instrument.split(":")[0])
    if not series:
        return None
    before = [bar for bar in series if bar.at <= at]
    if not before:
        return None
    end = at + timedelta(minutes=horizon_min)
    if series[-1].at < end:
        return None
    reference = before[-1].close
    up, down = reference + distance, reference - distance
    for bar in series:
        if not (at < bar.at <= end):
            continue
        touched_up, touched_down = bar.high >= up, bar.low <= down
        if touched_up and touched_down:
            return "AMBIG"
        if touched_up:
            return "WIN" if side == "LONG" else "LOSS"
        if touched_down:
            return "LOSS" if side == "LONG" else "WIN"
    return "NEITHER"


def clusters(
    stamps: Iterable[datetime], gap_min: int = 30
) -> list[list[datetime]]:
    """Split stamps into runs, a new run starting after ``gap_min`` of silence.

    Anchors minutes apart share nearly the same forward window, so they are not
    independent trials. This is what run-level testing collapses.
    """
    ordered = sorted(stamps)
    if not ordered:
        return []
    runs, current = [], [ordered[0]]
    for stamp in ordered[1:]:
        if (stamp - current[-1]).total_seconds() > gap_min * 60:
            runs.append(current)
            current = [stamp]
        else:
            current.append(stamp)
    runs.append(current)
    return runs


def binom_p(hits: int, trials: int, probability: float = 0.5) -> float:
    """Two-sided exact binomial p-value. NaN on an empty sample."""
    if trials == 0:
        return float("nan")
    masses = [
        comb(trials, i) * probability**i * (1 - probability) ** (trials - i)
        for i in range(trials + 1)
    ]
    return sum(mass for mass in masses if mass <= masses[hits] * 1.0000001)


def run_level(
    scored: Sequence[tuple[datetime, str]], gap_min: int = 30
) -> tuple[int, int, float]:
    """Collapse each run to its majority verdict. Ties contribute nothing."""
    if not scored:
        return 0, 0, float("nan")
    runs = clusters([stamp for stamp, _ in scored], gap_min)
    by_run: dict[int, list[str]] = defaultdict(list)
    for stamp, verdict in scored:
        for index, run in enumerate(runs):
            if run[0] <= stamp <= run[-1]:
                by_run[index].append(verdict)
                break
    wins = sum(1 for v in by_run.values() if v.count("WIN") > v.count("LOSS"))
    losses = sum(1 for v in by_run.values() if v.count("LOSS") > v.count("WIN"))
    return wins, losses, binom_p(wins, wins + losses)


def pct(values: Sequence[float], percentile: float) -> float:
    if not values:
        return float("nan")
    ordered = sorted(values)
    index = min(len(ordered) - 1,
                int(round(percentile / 100 * (len(ordered) - 1))))
    return ordered[index]


def _report_distribution(anchors: Sequence[Anchor]) -> None:
    print("\n=== conviction distribution per product-side ===")
    by_side: dict[tuple[str, str], list[float]] = defaultdict(list)
    for anchor in anchors:
        by_side[(product_of(anchor.instrument), anchor.side)].append(
            anchor.conviction
        )
    print(f"{'product-side':<13} {'n':>5} {'p50':>7} {'p90':>7} {'p95':>7} "
          f"{'p99':>7} {'max':>7}")
    for key in sorted(by_side):
        values = by_side[key]
        print(f"{key[0] + ' ' + key[1]:<13} {len(values):>5} "
              f"{pct(values, 50):>7.3f} {pct(values, 90):>7.3f} "
              f"{pct(values, 95):>7.3f} {pct(values, 99):>7.3f} "
              f"{max(values):>7.3f}")


def _report_session_reach(
    anchors: Sequence[Anchor], thresholds: dict[str, float]
) -> None:
    print("\n=== session reach: peak conviction per product-killzone ===")
    scheduler = KillzoneScheduler()
    peaks: dict[tuple[str, str], float] = defaultdict(float)
    for anchor in anchors:
        key = (product_of(anchor.instrument),
               scheduler.session_start(anchor.at).isoformat())
        peaks[key] = max(peaks[key], anchor.conviction)
    for product in sorted({key[0] for key in peaks}):
        values = [v for key, v in peaks.items() if key[0] == product]
        threshold = thresholds.get(product, float("nan"))
        reached = sum(1 for value in values if value >= threshold)
        print(f"{product:<4} {len(values):>4} sessions, peak median "
              f"{pct(values, 50):>6.3f}, max {max(values):>6.3f}, "
              f"reaches {threshold:.2f} in {reached} "
              f"({reached / len(values):.0%})")


def bet_side(ledger: BiasLedger, event: EpisodeEvent) -> str:
    """The side the ledger's contribution for this episode argues for."""
    side = ledger.filing_side(event)
    if event.verdict is EpisodeVerdict.INVALIDATED:
        return {"LONG": "SHORT", "SHORT": "LONG"}[side]
    return side


def _report_verdict_races(
    events: Sequence[EpisodeEvent],
    bars: dict[str, list[Bar]],
    config: LedgerConfig,
    horizon_min: int,
    gap_min: int,
) -> None:
    print("\n=== first-touch race per verdict class, on the ledger's bet side ===")
    print("INVALIDATED is raced on the OPPOSITE side, which is what the ledger bets")
    if config.fade_promoted_break_accept:
        print("PROMOTED BREAK_ACCEPT is raced on the OPPOSITE side too, where it files")
    print("FLOW_ABSORPTION and a held LEVEL_RESOLUTION file on the OPPOSITE side too (D608)")
    ledger = BiasLedger("verdict-races", config)
    for product in sorted({product_of(e.instrument) for e in events}):
        distance = t3_distance(product)
        for label, verdict in (("INVALIDATED", EpisodeVerdict.INVALIDATED),
                               ("PROMOTED", EpisodeVerdict.PROMOTED),
                               ("EXPIRED", EpisodeVerdict.EXPIRED)):
            subset = [e for e in events
                      if product_of(e.instrument) == product
                      and e.verdict is verdict]
            scored = []
            for event in subset:
                side = bet_side(ledger, event)
                result = race(event.instrument, side, event.resolved_at, bars,
                              distance, horizon_min)
                if result in ("WIN", "LOSS"):
                    scored.append((event.resolved_at, result))
            if not scored:
                print(f"{product} {label:<12} n={len(subset):<4} nothing scorable")
                continue
            wins = sum(1 for _, result in scored if result == "WIN")
            run_w, run_l, run_p = run_level(scored, gap_min)
            print(f"{product} {label:<12} n={len(subset):<4} "
                  f"anchors {wins:>3}/{len(scored):<3} "
                  f"{wins / len(scored):>4.0%} p={binom_p(wins, len(scored)):.4f}"
                  f"   runs {run_w:>2}W/{run_l:>2}L p={run_p:.4f}")


def _parse_thresholds(raw: str | None) -> dict[str, float]:
    out = {
        product: load_episodes_config(load_template(path)).conviction_threshold
        for product, path in template_path_by_product().items()
    }
    if not raw:
        return out
    for pair in raw.split(","):
        product, _, value = pair.partition("=")
        out[product.strip().upper()] = float(value)
    return out


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--since",
        help="ISO stamp bounding episodes and bars. The ledger starts cold at "
             "it, so the first decay horizon after it under-counts, exactly as "
             "the live ledger does after a restart",
    )
    parser.add_argument("--half-life", type=float,
                        help="override decay_half_life_s")
    parser.add_argument("--freshness", type=float,
                        help="override freshness_window_s")
    parser.add_argument("--invalidated-fraction", type=float,
                        help="override invalidated_fraction")
    parser.add_argument("--thresholds",
                        help="per-product overrides, e.g. GC=0.30,ES=0.40")
    parser.add_argument("--horizon-min", type=int, default=60,
                        help="forward window for the race, minutes")
    parser.add_argument("--gap-min", type=int, default=30,
                        help="silence that starts a new run, minutes")
    args = parser.parse_args(argv)

    overrides = {
        name: value
        for name, value in (
            ("decay_half_life_s", args.half_life),
            ("freshness_window_s", args.freshness),
            ("invalidated_fraction", args.invalidated_fraction),
        )
        if value is not None
    }
    config = LedgerConfig(**overrides)
    thresholds = _parse_thresholds(args.thresholds)

    events = load_events(args.since)
    bars = load_bars(args.since)
    anchors = replay(events, config)
    hours = len({a.at.replace(minute=0, second=0, microsecond=0)
                 for a in anchors})
    print(f"anchors {len(anchors)} over {hours} active hours, "
          f"half-life {config.decay_half_life_s:.0f}s, "
          f"freshness {config.freshness_window_s:.0f}s, "
          f"invalidated fraction {config.invalidated_fraction}, "
          f"fade promoted BREAK_ACCEPT {config.fade_promoted_break_accept}")

    _report_distribution(anchors)
    _report_session_reach(anchors, thresholds)
    _report_verdict_races(events, bars, config, args.horizon_min, args.gap_min)
    return 0


if __name__ == "__main__":
    sys.exit(main())

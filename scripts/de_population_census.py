"""Census the resolved-episode log for the deferred-evaluation rows (P8 item 1).

Answers one question per detector: is there enough population to fit it yet,
and is the outcome variable varying. Prints a per-detector roll-up and the
per-product split the DE-8 row requires, plus the occupied-hour denominator.

Read-only. It touches ``public.pattern_episodes`` and nothing else, and it
resolves through ``exec`` rather than ``compose config``, so no value from
``.env.prod`` reaches the output.

    python scripts/de_population_census.py
    python scripts/de_population_census.py --since 2026-08-28
"""

from __future__ import annotations

import argparse
import csv
import io
import subprocess
import sys
from datetime import datetime

sys.path.insert(0, "src")

from booksmart.episodes.events import EpisodeVerdict  # noqa: E402
from booksmart.research.episode_population import (  # noqa: E402
    EpisodeRow,
    active_hours,
    roll_up,
    tally,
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
    SELECT episode_type, instrument, verdict, resolved_at
    FROM public.pattern_episodes
    WHERE resolved_at IS NOT NULL AND resolved_at >= '{since}'
    ORDER BY resolved_at
) TO STDOUT WITH CSV HEADER
"""


def query(sql: str) -> list[dict[str, str]]:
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


def load(since: str) -> tuple[list[EpisodeRow], int]:
    rows: list[EpisodeRow] = []
    unknown = 0
    for raw in query(EPISODES_SQL.format(since=since)):
        try:
            verdict = EpisodeVerdict(raw["verdict"])
        except ValueError:
            unknown += 1
            continue
        rows.append(
            EpisodeRow(
                episode_type=raw["episode_type"],
                instrument=raw["instrument"],
                verdict=verdict,
                resolved_at=datetime.fromisoformat(raw["resolved_at"]),
            )
        )
    return rows, unknown


def report(rows: list[EpisodeRow], unknown: int) -> None:
    cells = tally(rows)
    totals = roll_up(cells)
    hours = active_hours(r.resolved_at for r in rows)
    span = max(r.resolved_at for r in rows) - min(r.resolved_at for r in rows)

    print(f"rows {len(rows)}  active hours {hours}  wall span {span}")
    if unknown:
        print(f"skipped {unknown} rows carrying a verdict outside the enum")
    print()
    print(f"{'detector':22s} {'tot':>5s} {'con':>5s} {'prom':>5s} "
          f"{'inv':>5s} {'exp':>5s} {'exp%':>6s}")
    for name in sorted(totals, key=lambda n: -totals[n].total):
        cell = totals[name]
        print(f"{name:22s} {cell.total:5d} {cell.contributing:5d} "
              f"{cell.promoted:5d} {cell.invalidated:5d} {cell.expired:5d} "
              f"{cell.expiry_rate:6.1%}")
        products = sorted(
            ((k[1], c) for k, c in cells.items() if k[0] == name),
            key=lambda kv: -kv[1].total,
        )
        for instrument, cell in products:
            print(f"  {instrument:20s} {cell.total:5d} {cell.contributing:5d} "
                  f"{cell.promoted:5d} {cell.invalidated:5d} {cell.expired:5d} "
                  f"{cell.expiry_rate:6.1%}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--since",
        default="2000-01-01",
        help="lower bound on resolved_at, for comparing against a baseline",
    )
    args = parser.parse_args()

    rows, unknown = load(args.since)
    if not rows:
        raise SystemExit("no resolved episodes in the window")
    report(rows, unknown)


if __name__ == "__main__":
    main()

"""Print expected bar minutes beside actual, so an absence can be read.

An absent bar means nothing on its own: a shut market and a dead feed produce
the identical query result. This prints the denominator the schedule implies,
and a write-lag column that separates a bar recorded live from one backfilled
later, which the ``source`` column cannot do because a heal rewrites it (D377).

Usage, from the repo root with PYTHONPATH=src:

    python scripts/tape_coverage.py --days 7
    python scripts/tape_coverage.py --since 2026-08-28 --until 2026-09-05

Reasoning and the calibration: tasks/absence-checks-2026-09-06.md.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
from datetime import datetime, timedelta, timezone

from booksmart.products.base import MarketHoursSpec
from booksmart.products.registry import get_product

PRODUCTS = ("GC", "ES", "NQ")

# A bar written within this of the minute it covers was recorded off the live
# tape: no backfill can reach back three minutes.
LIVE_WRITE_LAG = timedelta(minutes=3)

_SQL = """
select to_char(date_trunc('day', timestamp), 'YYYY-MM-DD') as day,
       instrument,
       count(*) as bars,
       count(*) filter (where created_at - timestamp < interval '{lag}') as live_written
from public.minute_bars
where timestamp >= '{since}' and timestamp < '{until}'
group by 1, 2
order by 1, 2
"""


def expected_open_minutes(
    hours: MarketHoursSpec, start: datetime, end: datetime, now: datetime | None = None
) -> int:
    """Count minutes in ``[start, end)`` the exchange is open, per the product's own spec.

    ``now`` truncates the window: a minute that has not elapsed cannot hold a
    bar, and counting it reports a closed market as an outage.
    """
    if now is not None:
        end = min(end, now)
    minutes = 0
    cursor = start
    while cursor < end:
        if hours.is_open(cursor):
            minutes += 1
        cursor += timedelta(minutes=1)
    return minutes


def _query_actual(since: datetime, until: datetime) -> dict[tuple[str, str], tuple[int, int]]:
    sql = _SQL.format(
        since=since.strftime("%Y-%m-%d %H:%M:%S+00"),
        until=until.strftime("%Y-%m-%d %H:%M:%S+00"),
        lag=f"{int(LIVE_WRITE_LAG.total_seconds())} seconds",
    )
    # The documented read path. `exec` does not render or print .env.prod;
    # `docker compose config` would, so never reach for that here.
    proc = subprocess.run(
        [
            "docker", "compose", "--env-file", ".env.prod", "-p", "booksmart",
            "exec", "-T", "timescaledb",
            "psql", "-U", "booksmart", "-d", "booksmart", "-At", "-F", "|", "-c", sql,
        ],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        print(f"psql failed ({proc.returncode}): {proc.stderr.strip()}", file=sys.stderr)
        raise SystemExit(1)

    actual: dict[tuple[str, str], tuple[int, int]] = {}
    for line in proc.stdout.splitlines():
        if line.count("|") != 3:
            continue
        day, instrument, bars, live = line.split("|")
        actual[(day, instrument)] = (int(bars), int(live))
    return actual


def _product_of(instrument: str) -> str | None:
    for product_id in PRODUCTS:
        if instrument.upper().startswith(product_id):
            return product_id
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--days", type=int, default=7, help="days back from today (default 7)")
    parser.add_argument("--since", help="UTC date YYYY-MM-DD, overrides --days")
    parser.add_argument("--until", help="UTC date YYYY-MM-DD, exclusive")
    args = parser.parse_args(argv)

    now = datetime.now(timezone.utc)
    today = now.replace(hour=0, minute=0, second=0, microsecond=0)
    until = datetime.strptime(args.until, "%Y-%m-%d").replace(tzinfo=timezone.utc) if args.until else today + timedelta(days=1)
    since = datetime.strptime(args.since, "%Y-%m-%d").replace(tzinfo=timezone.utc) if args.since else until - timedelta(days=args.days)

    actual = _query_actual(since, until)
    instruments = sorted({instrument for _day, instrument in actual})

    print(f"{'day':<12}{'instrument':<10}{'expected':>9}{'actual':>8}{'cover':>9}{'live-written':>16}")
    day = since
    while day < until:
        key = day.strftime("%Y-%m-%d")
        for instrument in instruments:
            product_id = _product_of(instrument)
            if product_id is None:
                continue
            hours = get_product(product_id).market_hours
            expected = expected_open_minutes(
                hours, day, min(day + timedelta(days=1), until), now=now
            )
            bars, live = actual.get((key, instrument), (0, 0))
            cover = f"{bars / expected:.1%}" if expected else ("-" if not bars else "SURPLUS")
            live_pct = f"{live}/{bars} {live / bars:.0%}" if bars else "-"
            print(f"{key:<12}{instrument:<10}{expected:>9}{bars:>8}{cover:>9}{live_pct:>16}")
        day += timedelta(days=1)

    print(
        "\nexpected 0 with actual 0 is a closed market, not an outage."
        "\nlive-written counts rows written within"
        f" {int(LIVE_WRITE_LAG.total_seconds() // 60)} minutes of the minute they cover."
        " It reads the row's timing, not its source label, which a heal rewrites."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

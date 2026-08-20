#!/usr/bin/env python3
"""Read one soak day and print its ledger row.

The ES/NQ observe soak accepts on six alert rates being in band for five consecutive
days with the detectors running. Nothing in the system records a per-day verdict, so a
break in the middle of the streak becomes visible only on the last day, at which point
the streak restarts and eight days are gone. Section 8 of docs/es-calibration-plan.md
carries the ledger this fills.

It is a read-only reporting tool: it writes nothing anywhere, and the row it prints is
pasted into that document by whoever runs it.

Two things about the daily reading fail silently and are the reason this exists rather
than a pair of commands in a runbook.

The rates query cannot return a zero. It is three grouped counts unioned together, so a
detector that fired nothing on a day has no row at all. Measured 2026-08-20 the output
carried eight rows with ES svi absent, and the correct reading of that absence is 0. A
reader keyed straight off the output either raises or drops the detector, and a dropped
detector reads as a day with nothing wrong.

The band is 0.5x to 2x GC's own count for that detector on that day, computed from the
same output. The plan's own warning is never to read it off the pre-computed brackets
in measurement 6: those were stale once already, in the direction that would have
bought a threshold change for a product that was never out of band.

Usage:
    python scripts/soak_day.py --date 2026-08-21 --day 1

Run it from the repo root on the host after the UTC day closes. It reaches the database
through the documented compose route, which loads .env.prod for variable interpolation
and never renders it.
"""

from __future__ import annotations

import argparse
import subprocess
from datetime import date, datetime

# Row order in the ledger table, and the order out-of-band findings are reported in.
PRODUCTS: tuple[str, ...] = ("ES", "NQ", "GC")

# Count order inside one cell: abs/svi/swp, matching the ledger's column heading.
DETECTORS: tuple[str, ...] = ("absorption", "svi", "sweep")

# GC is the reference the band is computed from, so it is never scored against itself.
REFERENCE = "GC"

_BAND_LOW = 0.5
_BAND_HIGH = 2.0

# Is the tape landing. bbo_quotes is the honest half because no backfill path writes
# it, and public.trades is filtered to source='live' because backfill_vp fills forward
# and makes a bare max(ts) read fresh against a feed that has been dark for a day.
_GATE_SQL = """
select 'now' src, '-' instrument, now() ts
union all
select 'trades', instrument, max(ts) from public.trades
  where source = 'live' and ts > now() - interval '2 days' group by 2
union all
select 'book', instrument, max(ts) from public.bbo_quotes
  where ts > now() - interval '2 days' group by 2
order by 1, 2
"""

# Counts per instrument per UTC day, off the same three alert tables measurement 6
# reads. Column spellings verified against information_schema on 2026-08-20: svi_alerts
# stamps with ts, the other two with timestamp.
_RATES_SQL = """
with a as (select instrument, (timestamp at time zone 'UTC')::date d, 'absorption' k,
             count(*) n from public.absorption_events group by 1,2,3),
     s as (select instrument, (ts at time zone 'UTC')::date d, 'svi' k,
             count(*) n from public.svi_alerts group by 1,2,3),
     w as (select instrument, (timestamp at time zone 'UTC')::date d, 'sweep' k,
             count(*) n from public.sweep_events group by 1,2,3)
select d, instrument, k, n
from (select * from a union all select * from s union all select * from w) x
where d = date '{day}'
order by d, instrument, k
"""


def _empty_day() -> dict[str, dict[str, int]]:
    """Every product and detector at zero, so an absent row reads as it should."""
    return {product: dict.fromkeys(DETECTORS, 0) for product in PRODUCTS}


def parse_rates(text: str) -> dict[str, dict[str, dict[str, int]]]:
    """Turn `psql -At -F '|'` output into {day: {product: {detector: count}}}.

    Instruments are keyed by their two-character product prefix rather than by the
    contract, because contracts roll and keying on the exact string would report zeros
    for every detector from the roll onward.
    """
    rates: dict[str, dict[str, dict[str, int]]] = {}
    for line in text.splitlines():
        parts = [part.strip() for part in line.split("|")]
        if len(parts) != 4:
            continue
        day, instrument, detector, count = parts
        product = instrument[:2]
        if product not in PRODUCTS or detector not in DETECTORS:
            continue
        rates.setdefault(day, _empty_day())[product][detector] = int(count)
    return rates


def band(gc_count: int) -> tuple[float, float] | None:
    """The acceptable range for one detector on one day, or None if GC did not fire.

    Half to double of nothing is nothing. A GC count of zero means the reference did
    not measure, which says nothing at all about ES or NQ.
    """
    if gc_count <= 0:
        return None
    return (_BAND_LOW * gc_count, _BAND_HIGH * gc_count)


def classify(count: int, gc_count: int) -> str:
    """One of in, low, high, undefined. Both endpoints of the band are inclusive."""
    limits = band(gc_count)
    if limits is None:
        return "undefined"
    low, high = limits
    if count < low:
        return "low"
    if count > high:
        return "high"
    return "in"


def out_of_band(day: dict[str, dict[str, int]]) -> list[str]:
    """Every ES and NQ detector that is not in band, naming the direction."""
    findings: list[str] = []
    for product in PRODUCTS:
        if product == REFERENCE:
            continue
        for detector in DETECTORS:
            state = classify(day[product][detector], day[REFERENCE][detector])
            if state != "in":
                findings.append(f"{product} {detector} {state}")
    return findings


def verdict(day: dict[str, dict[str, int]]) -> str:
    """The ledger's last cell.

    A day carrying an undefined detector is not countable rather than out: the gap is
    in the reference, and calling it out would blame ES and NQ for a GC outage.
    """
    findings = out_of_band(day)
    if not findings:
        return "in band"
    if any(finding.endswith(" undefined") for finding in findings):
        return "not countable: " + ", ".join(findings)
    return "OUT: " + ", ".join(findings)


def ledger_row(label: str, iso_date: str, day: dict[str, dict[str, int]]) -> str:
    """One markdown row for section 8's soak-day ledger."""
    weekday = datetime.strptime(iso_date, "%Y-%m-%d").strftime("%a")
    cells = [
        "/".join(str(day[product][detector]) for detector in DETECTORS)
        for product in PRODUCTS
    ]
    return f"| {label} | {iso_date} {weekday} | " + " | ".join(cells) + (
        f" | {verdict(day)} |"
    )


def _psql(sql: str) -> str:
    """Run one query through the documented compose route and return its rows.

    The --env-file is what compose needs to interpolate the service definitions. It is
    never rendered or echoed, which is the distinction the secrets rule turns on.
    """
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
        raise SystemExit(f"psql failed ({proc.returncode}): {proc.stderr.strip()}")
    return proc.stdout


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--date",
        default=date.today().isoformat(),
        help="the UTC day to read, YYYY-MM-DD (default: today)",
    )
    parser.add_argument(
        "--day", default="?", help="the ledger's Day column label, 1 to 6"
    )
    args = parser.parse_args(argv)

    # Parsed before it reaches the SQL, and it is also what the weekday comes from.
    datetime.strptime(args.date, "%Y-%m-%d")

    print("GATE, are rows landing")
    print(_psql(_GATE_SQL).rstrip())
    print()

    rates = parse_rates(_psql(_RATES_SQL.format(day=args.date)))
    day = rates.get(args.date)
    if day is None:
        print(f"no alert rows at all on {args.date}, so there is no row to append")
        return 1

    print("LEDGER ROW, for section 8 of docs/es-calibration-plan.md")
    print(ledger_row(args.day, args.date, day))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

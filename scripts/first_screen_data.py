"""Pull one product's minute bars and fix the sessions the first edge screen scores. Reads only.

The rules are P2, P4, P5 and P6 of the CONTRACT in ``tasks/first-screen-2026-09-25.md``.
The only statement sent to the database is a ``COPY (SELECT ...)``.
"""

from __future__ import annotations

import csv
import statistics
import subprocess
import sys
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT_DIR / "src"))
sys.path.insert(0, str(ROOT_DIR))

from booksmart.products.base import MarketHoursSpec  # noqa: E402
from booksmart.products.registry import get_product  # noqa: E402
from scripts.replay_ledger import PSQL, parse_stamp  # noqa: E402

PRODUCTS = ("GC", "ES", "NQ")
WINDOW_START = {"GC": date(2026, 4, 1), "ES": date(2026, 6, 1), "NQ": date(2026, 6, 1)}
END_DATE = date(2026, 9, 24)
PULL_END = datetime(2026, 9, 25, 1, 0, tzinfo=timezone.utc)
DATA_AS_OF = datetime(2026, 9, 25, 16, 0, tzinfo=timezone.utc)
MAX_HOLE = 15
MIN_VOLUME_SHARE = 0.50
EXPIRY_WEEK = {
    "ES": (date(2026, 9, 14), date(2026, 9, 18)),
    "NQ": (date(2026, 9, 14), date(2026, 9, 18)),
}
WARMUP = 20
SESSION_MINUTES = 1380
SESSION_OPEN = 18 * 60
SESSION_SHIFT = timedelta(hours=6)

FROZEN_ADMITTED = {
    "GC": """
        0401:M6 0402:M6 0406:M6 0407:M6 0408:M6 0409:M6 0410:M6 0413:M6 0414:M6 0415:M6
        0416:M6 0420:M6 0421:M6 0422:M6 0423:M6 0424:M6 0427:M6 0428:M6 0429:M6 0430:M6
        0501:M6 0504:M6 0505:M6 0506:M6 0507:M6 0508:M6 0511:M6 0512:M6 0513:M6 0514:M6
        0515:M6 0518:M6 0519:M6 0520:M6 0521:M6 0522:M6 0526:M6 0527:Q6 0528:Q6 0529:Q6
        0601:Q6 0602:Q6 0603:Q6 0604:Q6 0605:Q6 0608:Q6 0609:Q6 0610:Q6 0611:Q6 0612:Q6
        0615:Q6 0616:Q6 0617:Q6 0618:Q6 0622:Q6 0623:Q6 0624:Q6 0625:Q6 0626:Q6 0629:Q6
        0630:Q6 0701:Q6 0702:Q6 0706:Q6 0707:Q6 0708:Q6 0709:Q6 0710:Q6 0715:Q6 0716:Q6
        0717:Q6 0720:Q6 0721:Q6 0722:Q6 0723:Q6 0724:Q6 0727:Q6 0728:Q6 0803:Z6 0804:Z6
        0805:Z6 0806:Z6 0807:Z6 0810:Z6 0811:Z6 0812:Z6 0813:Z6 0814:Z6 0817:Z6 0818:Z6
        0819:Z6 0820:Z6 0821:Z6 0824:Z6 0825:Z6 0826:Z6 0827:Z6 0828:Z6 0831:Z6 0901:Z6
        0902:Z6 0903:Z6 0904:Z6 0909:Z6 0910:Z6 0911:Z6 0914:Z6 0915:Z6 0916:Z6 0917:Z6
        0918:Z6 0921:Z6 0922:Z6 0923:Z6 0924:Z6
    """,
    "ES": """
        0615:U6 0616:U6 0617:U6 0618:U6 0622:U6 0623:U6 0624:U6 0625:U6 0626:U6 0629:U6
        0630:U6 0701:U6 0702:U6 0706:U6 0707:U6 0708:U6 0709:U6 0710:U6 0713:U6 0714:U6
        0720:U6 0721:U6 0722:U6 0723:U6 0724:U6 0727:U6 0728:U6 0729:U6 0730:U6 0803:U6
        0804:U6 0805:U6 0806:U6 0807:U6 0810:U6 0811:U6 0812:U6 0813:U6 0814:U6 0817:U6
        0818:U6 0819:U6 0820:U6 0821:U6 0824:U6 0825:U6 0826:U6 0827:U6 0828:U6 0831:U6
        0901:U6 0902:U6 0903:U6 0904:U6 0909:U6 0910:U6 0911:U6 0921:Z6 0922:Z6 0923:Z6
        0924:Z6
    """,
    "NQ": """
        0615:U6 0616:U6 0617:U6 0618:U6 0622:U6 0623:U6 0624:U6 0625:U6 0626:U6 0629:U6
        0630:U6 0701:U6 0702:U6 0706:U6 0707:U6 0708:U6 0709:U6 0710:U6 0713:U6 0714:U6
        0720:U6 0721:U6 0722:U6 0723:U6 0724:U6 0727:U6 0728:U6 0729:U6 0730:U6 0731:U6
        0803:U6 0804:U6 0805:U6 0806:U6 0807:U6 0810:U6 0811:U6 0812:U6 0813:U6 0814:U6
        0817:U6 0818:U6 0819:U6 0820:U6 0821:U6 0824:U6 0825:U6 0826:U6 0827:U6 0828:U6
        0831:U6 0901:U6 0902:U6 0903:U6 0904:U6 0909:U6 0910:U6 0911:U6 0921:Z6 0922:Z6
        0923:Z6 0924:Z6
    """,
}


@dataclass(frozen=True, slots=True)
class MinuteBar:
    """One stored minute, start-labelled. ``delta`` is bid volume minus ask volume."""

    at: datetime
    instrument: str
    open: float
    high: float
    low: float
    close: float
    volume: float
    delta: float


@dataclass(frozen=True)
class Split:
    warmup: tuple[date, ...]
    discovery: tuple[date, ...]
    holdout: tuple[date, ...]


def clock_minute(clock: time) -> int:
    """The session minute of a New York wall-clock time: 18:00 is 0, 16:59 is 1379."""
    return (clock.hour * 60 + clock.minute - SESSION_OPEN) % 1440


def session_minute(at: datetime, tz: ZoneInfo) -> int:
    return clock_minute(at.astimezone(tz).time())


def trading_date(at: datetime, tz: ZoneInfo) -> date:
    """New York wall time plus six hours, as a date."""
    return (at.astimezone(tz) + SESSION_SHIFT).date()


def session_start(day: date, tz: ZoneInfo) -> datetime:
    """18:00 New York time on the calendar day before ``day``, in UTC."""
    opened = datetime.combine(day - timedelta(days=1), time(18, 0), tzinfo=tz)
    return opened.astimezone(timezone.utc)


def pull_sql(product: str) -> str:
    start = session_start(WINDOW_START[product], get_product(product).market_hours.tz)
    return (
        "COPY (SELECT timestamp, instrument, open, high, low, close, volume, bid_volume, "
        "ask_volume FROM public.minute_bars "
        f"WHERE left(instrument, 2) = '{product}' "
        f"AND timestamp >= '{start.isoformat()}' "
        f"AND timestamp < '{PULL_END.isoformat()}' "
        f"AND created_at <= '{DATA_AS_OF.isoformat()}' "
        "ORDER BY instrument, timestamp) TO STDOUT WITH CSV"
    )


def run_psql(sql: str) -> str:
    """Run one statement through the database container and return its standard output."""
    result = subprocess.run(
        [*PSQL, "-c", sql],
        cwd=ROOT_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        raise SystemExit(f"psql failed ({result.returncode}):\n{result.stderr}")
    return result.stdout


def parse_bars(text: str) -> list[MinuteBar]:
    """The pull's CSV rows: stamp, instrument, open, high, low, close, volume, bid, ask."""
    bars = []
    for at, instrument, first, high, low, close, volume, bid, ask in csv.reader(
        text.splitlines()
    ):
        bars.append(
            MinuteBar(
                parse_stamp(at),
                instrument,
                float(first),
                float(high),
                float(low),
                float(close),
                float(volume),
                float(bid) - float(ask),
            )
        )
    return bars


def grid_minutes(hours: MarketHoursSpec) -> list[int]:
    """Session minutes 0 to 1379 less the product's extra breaks (P4)."""
    skipped: set[int] = set()
    for start, end in hours.extra_breaks:
        skipped.update(range(clock_minute(start), clock_minute(end)))
    return [minute for minute in range(SESSION_MINUTES) if minute not in skipped]


def longest_hole(present: set[int], grid: list[int]) -> int:
    """The longest run of consecutive grid minutes with no bar."""
    longest = run = 0
    for minute in grid:
        run = 0 if minute in present else run + 1
        longest = max(longest, run)
    return longest


def front_by_date(bars: list[MinuteBar], tz: ZoneInfo) -> dict[date, tuple[str, float]]:
    """Each trading date's contract with the most volume; a tie goes to the later name."""
    volume: dict[tuple[date, str], float] = defaultdict(float)
    for bar in bars:
        volume[(trading_date(bar.at, tz), bar.instrument)] += bar.volume
    front: dict[date, tuple[str, float]] = {}
    for (day, instrument), total in sorted(volume.items()):
        if day not in front or total >= front[day][1]:
            front[day] = (instrument, total)
    return front


def admitted_sessions(bars: list[MinuteBar], product: str) -> list[tuple[date, str]]:
    """The trading dates P4 admits, each with its front contract, in date order."""
    hours = get_product(product).market_hours
    front = {
        day: pick
        for day, pick in front_by_date(bars, hours.tz).items()
        if WINDOW_START[product] <= day <= END_DATE
    }
    median = statistics.median(total for _, total in front.values())
    present: dict[date, set[int]] = defaultdict(set)
    for bar in bars:
        day = trading_date(bar.at, hours.tz)
        if day in front and bar.instrument == front[day][0]:
            present[day].add(session_minute(bar.at, hours.tz))
    grid = grid_minutes(hours)
    week = EXPIRY_WEEK.get(product)
    admitted = []
    for day, (instrument, total) in sorted(front.items()):
        if week is not None and week[0] <= day <= week[1]:
            continue
        if total < MIN_VOLUME_SHARE * median:
            continue
        if longest_hole(present[day], grid) > MAX_HOLE:
            continue
        admitted.append((day, instrument))
    return admitted


def frozen_admitted(product: str) -> list[tuple[date, str]]:
    """The P5 list of ``product``, as (trading date, contract) pairs."""
    admitted = []
    for item in FROZEN_ADMITTED[product].split():
        month_day, suffix = item.split(":")
        day = date(2026, int(month_day[:2]), int(month_day[2:]))
        admitted.append((day, product + suffix))
    return admitted


def check_admitted(product: str, computed: list[tuple[date, str]]) -> None:
    """Stop the run when the recomputed sessions differ from P5 by one date or one contract."""
    frozen = frozen_admitted(product)
    if computed == frozen:
        return
    added = [f"{day.isoformat()}:{name}" for day, name in sorted(set(computed) - set(frozen))]
    lost = [f"{day.isoformat()}:{name}" for day, name in sorted(set(frozen) - set(computed))]
    raise SystemExit(f"{product}: admitted sessions differ from P5; not in P5 {added}, missing {lost}")


def split_sessions(days: list[date]) -> Split:
    """The first 20 days warm up; of the rest, the last third is the holdout (P6)."""
    scored = days[WARMUP:]
    cut = len(scored) - len(scored) // 3
    return Split(tuple(days[:WARMUP]), tuple(scored[:cut]), tuple(scored[cut:]))


def half_days(split: Split, half: str) -> tuple[date, ...]:
    if half == "discovery":
        return split.discovery
    if half == "holdout":
        return split.holdout
    raise ValueError(f"half must be discovery or holdout, got {half!r}")


def session_bars(
    bars: list[MinuteBar], admitted: list[tuple[date, str]], tz: ZoneInfo
) -> dict[tuple[date, str], list[MinuteBar]]:
    """The bars of each admitted session: its front contract, on its trading date."""
    wanted = set(admitted)
    grouped: dict[tuple[date, str], list[MinuteBar]] = {key: [] for key in admitted}
    for bar in bars:
        key = (trading_date(bar.at, tz), bar.instrument)
        if key in wanted:
            grouped[key].append(bar)
    return grouped

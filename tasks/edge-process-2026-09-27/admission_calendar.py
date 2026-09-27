"""Read-only: the first screen's whole-window rule with the expiry week taken from the calendar.

Same as first_screen_data.admitted_sessions, except the ES and NQ expiry week is the Monday to
Friday week holding the front contract's calendar expiry_date, instead of EXPIRY_WEEK. Compared
to P5 for every product. Also prints each ES and NQ date from 09-10 to 09-21 with its front and
whether the calendar week drops it. Nothing is written but stdout.
"""

import statistics
import sys
import time
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(r"C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal")
sys.path[:0] = [str(ROOT / "src"), str(ROOT)]

from booksmart.products.registry import get_product  # noqa: E402
from scripts import first_screen_data as fd  # noqa: E402


def in_expiry_week(product, instrument, day):
    expiry = get_product(product).calendar.contract_for_symbol(instrument, as_of=day).expiry_date
    monday = day - timedelta(days=day.weekday())
    return monday <= expiry <= monday + timedelta(days=4)


def calendar_rule(bars, product):
    hours = get_product(product).market_hours
    front = {
        d: p
        for d, p in fd.front_by_date(bars, hours.tz).items()
        if fd.WINDOW_START[product] <= d <= fd.END_DATE
    }
    median = statistics.median(total for _, total in front.values())
    present = defaultdict(set)
    for bar in bars:
        day = fd.trading_date(bar.at, hours.tz)
        if day in front and bar.instrument == front[day][0]:
            present[day].add(fd.session_minute(bar.at, hours.tz))
    grid = fd.grid_minutes(hours)
    admitted = []
    for day, (instrument, total) in sorted(front.items()):
        if product in ("ES", "NQ") and in_expiry_week(product, instrument, day):
            continue
        if total < fd.MIN_VOLUME_SHARE * median:
            continue
        if fd.longest_hole(present[day], grid) > fd.MAX_HOLE:
            continue
        admitted.append((day, instrument))
    return admitted, front


def main():
    start = time.time()
    for product in fd.PRODUCTS:
        bars = fd.parse_bars(fd.run_psql(fd.pull_sql(product)))
        mine, front = calendar_rule(bars, product)
        frozen = fd.frozen_admitted(product)
        print(f"{product}: P5 {len(frozen)}, calendar-week rule {len(mine)}, identical {mine == frozen}")
        if product in ("ES", "NQ"):
            for day in sorted(d for d in front if date(2026, 9, 10) <= d <= date(2026, 9, 21)):
                name = front[day][0]
                print(f"   {day} front {name}, calendar week drops it {in_expiry_week(product, name, day)}")
    print(f"elapsed {time.time() - start:.1f} s")


if __name__ == "__main__":
    main()

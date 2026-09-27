"""Read-only: does a causal admission rule reproduce P5, and does the whole-window rule move?

(a) Causal rule: a date's front volume is checked against the median front volume of the up to 20
    trading dates before it in the pull (a date with none passes); holes as P4; the ES and NQ
    expiry week is the week holding the front contract's calendar expiry_date. Compared to P5.
(b) The first screen's whole-window rule (admitted_sessions) run with the end date cut back to
    each month end: how many earlier dates flip against the full run.
Nothing is written but stdout. Run from the main tree: PYTHONPATH=src python <this file>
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


def week_of(day):
    monday = day - timedelta(days=day.weekday())
    return monday, monday + timedelta(days=4)


def causal(bars, product, start, end):
    hours = get_product(product).market_hours
    calendar = get_product(product).calendar
    front = {d: p for d, p in fd.front_by_date(bars, hours.tz).items() if start <= d <= end}
    present = defaultdict(set)
    for bar in bars:
        day = fd.trading_date(bar.at, hours.tz)
        if day in front and bar.instrument == front[day][0]:
            present[day].add(fd.session_minute(bar.at, hours.tz))
    grid = fd.grid_minutes(hours)
    days = sorted(front)
    admitted = []
    for k, day in enumerate(days):
        instrument, total = front[day]
        if product in ("ES", "NQ"):
            expiry = calendar.contract_for_symbol(instrument, as_of=day).expiry_date
            lo, hi = week_of(day)
            if lo <= expiry <= hi:
                continue
        prior = [front[d][1] for d in days[max(0, k - 20):k]]
        if prior and total < fd.MIN_VOLUME_SHARE * statistics.median(prior):
            continue
        if fd.longest_hole(present[day], grid) > fd.MAX_HOLE:
            continue
        admitted.append((day, instrument))
    return admitted


def whole_window(bars, product, end):
    saved = fd.END_DATE
    fd.END_DATE = end
    try:
        return fd.admitted_sessions(bars, product)
    finally:
        fd.END_DATE = saved


def main():
    t0 = time.time()
    for product in fd.PRODUCTS:
        bars = fd.parse_bars(fd.run_psql(fd.pull_sql(product)))
        frozen = fd.frozen_admitted(product)
        mine = causal(bars, product, fd.WINDOW_START[product], fd.END_DATE)
        added = sorted(set(mine) - set(frozen))
        lost = sorted(set(frozen) - set(mine))
        print(f"{product}: P5 {len(frozen)}, causal {len(mine)}, added {added}, lost {lost}")
        full = set(whole_window(bars, product, fd.END_DATE))
        for cut in (date(2026, 6, 30), date(2026, 7, 31), date(2026, 8, 31)):
            if cut < fd.WINDOW_START[product]:
                continue
            part = set(whole_window(bars, product, cut))
            earlier = {x for x in full if x[0] <= cut}
            flips = sorted((part - earlier) | (earlier - part))
            print(f"   whole-window rule cut at {cut}: {len(part)} admitted, flips vs full {flips}")
    print(f"elapsed {time.time() - t0:.1f} s")


if __name__ == "__main__":
    main()

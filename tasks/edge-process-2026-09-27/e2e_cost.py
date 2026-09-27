"""Read-only timing: the cost of one synthetic GC pass the e2e test would make. Writes nothing."""

import sys
import time
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(r"C:\Users\Tatenda Bwerinofa\Projects\booksmart-terminal")
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from booksmart.products.registry import get_product  # noqa: E402
from scripts import first_screen as fs  # noqa: E402
from scripts.first_screen_arms import Firing  # noqa: E402
from scripts.first_screen_data import admitted_sessions, parse_bars, session_start  # noqa: E402

TZ = get_product("GC").market_hours.tz
HOURS = get_product("GC").market_hours


def weekdays(start, end):
    out, day = [], start
    while day <= end:
        if day.weekday() < 5:
            out.append(day)
        day += timedelta(days=1)
    return out


DAYS = weekdays(date(2026, 8, 27), date(2026, 9, 24))
t0 = time.perf_counter()
lines = []
for day in DAYS:
    start = session_start(day, TZ)
    for m in range(1380):
        at = start + timedelta(minutes=m)
        lines.append(f"{at.isoformat()},GCZ6,100.0,100.0,100.0,100.0,10,5,5\n")
text = "".join(lines)
t1 = time.perf_counter()
bars = sorted(parse_bars(text), key=lambda b: (b.instrument, b.at))
t2 = time.perf_counter()
admitted = admitted_sessions(bars, "GC")
t3 = time.perf_counter()
ctxs = fs.half_contexts("GC", bars, admitted, "discovery")
t4 = time.perf_counter()


def fire(ctx):
    return [Firing("T1", "LONG", 910, 90.0, None, 895)]


fs.DETECTORS["T1"] = fire
tapes = fs.tapes_of(bars)
trades, dropped = fs.scored_trades("T1", ctxs, tapes, HOURS, "GC")
t5 = time.perf_counter()
print("days", len(DAYS), "admitted", len(admitted), "contexts", len(ctxs), "trades", len(trades), dict(dropped))
print(f"text {t1 - t0:.2f}s parse+sort {t2 - t1:.2f}s admitted {t3 - t2:.2f}s contexts {t4 - t3:.2f}s score {t5 - t4:.2f}s")

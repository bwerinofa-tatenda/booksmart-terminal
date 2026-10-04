"""Difference consecutive large_trade.pipeline_observability lines into rates.

Usage: python rates.py <log> <start-iso> <end-iso> [bucket_minutes]
Prints one row per bucket (default: every line pair).
"""
import json
import sys
from datetime import datetime

path, start, end = sys.argv[1], sys.argv[2], sys.argv[3]
bucket = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


t0, t1 = ts(start), ts(end)
rows = []
with open(path, encoding="utf-8", errors="replace") as fh:
    for line in fh:
        if "large_trade.pipeline_observability" not in line:
            continue
        i = line.find("{")
        try:
            d = json.loads(line[i:])
        except Exception:
            continue
        t = ts(d["timestamp"])
        if t < t0 or t > t1:
            continue
        ov = d.get("queue_overflow_drops_by_type") or {}
        ev = d.get("dropped_from_queue_by_type") or {}
        rows.append(
            {
                "t": t,
                "seen": d.get("tracker_trades_seen", 0),
                "alerts": d.get("tracker_alerts_fired", 0),
                "drops": d.get("queue_overflow_drops", 0),
                "ov_mbp": ov.get("mbp", 0),
                "ov_bbo": ov.get("bbo", 0),
                "ov_trade": ov.get("trade", 0),
                "ev_mbp": ev.get("mbp", 0),
                "ev_bbo": ev.get("bbo", 0),
                "ev_trade": ev.get("trade", 0),
            }
        )

hdr = (
    "time      dt_s  seen/s evT/s  arrT/s  f_evict  evMBP/s evBBO/s shedBBO/s "
    "arrMBP/s arrBBO/s  arr/s  consumed/s  drops/s"
)
print(hdr)
prev = None
acc = None
for r in rows:
    if prev is None:
        prev = r
        continue
    if r["seen"] < prev["seen"]:  # process restart resets the counters
        print(f"{r['t']:%H:%M:%S}  -- counter reset --")
        prev = r
        continue
    dt = (r["t"] - prev["t"]).total_seconds()
    if bucket and dt < bucket * 60 - 1:
        continue
    d = {k: r[k] - prev[k] for k in r if k != "t"}
    seen, evt = d["seen"] / dt, d["ev_trade"] / dt
    arr_t = seen + evt
    f = evt / arr_t if arr_t else 0.0
    ev_mbp, ev_bbo = d["ev_mbp"] / dt, d["ev_bbo"] / dt
    shed = d["ov_bbo"] / dt
    # Overflow by incoming type is a direct count of MBP and trade arrivals that met a
    # full queue; the head-eviction fraction f scales evictions back to enqueued events.
    if f > 0.02:
        arr_mbp = ev_mbp / f
        arr_bbo = ev_bbo / f + shed
        consumed = seen + (ev_mbp / f - ev_mbp) + (ev_bbo / f - ev_bbo)
        arr = arr_t + arr_mbp + arr_bbo
        print(
            f"{r['t']:%H:%M:%S} {dt:5.0f} {seen:7.1f} {evt:6.1f} {arr_t:7.1f} {f:7.3f} "
            f"{ev_mbp:8.1f} {ev_bbo:7.1f} {shed:8.1f} {arr_mbp:8.0f} {arr_bbo:8.0f} "
            f"{arr:7.0f} {consumed:9.0f} {d['drops'] / dt:8.1f}"
        )
    else:
        print(
            f"{r['t']:%H:%M:%S} {dt:5.0f} {seen:7.1f} {evt:6.1f} {arr_t:7.1f} {f:7.3f} "
            f"{ev_mbp:8.1f} {ev_bbo:7.1f} {shed:8.1f}        -        -       -         - "
            f"{d['drops'] / dt:8.1f}"
        )
    prev = r

"""Replay stored ticks through three level-check cadences and compare signal outcomes (D573).

every:    every print is checked (the reference, and main.py after D573).
throttle: only the first print of each exchange second (main.py before D573).
extreme:  the first print of each second plus any print that sets a new high or low for that
          second (the gate considered and not built; see the D573 plan).
Stop is checked first on a print; a signal ends at its stop or when every target is hit.
Prints with ts before generated_at are never judged. Exchange time is taken as arrival time.

Run inside a product container, from PowerShell (it needs the database and ``booksmart``):
    docker compose -p booksmart cp tasks/tracker-intra-second-sim.py booksmart:/tmp/sim.py
    docker compose -p booksmart exec -T booksmart python /tmp/sim.py
"""
import asyncio
import json
from datetime import timedelta

from sqlalchemy import text

from booksmart.config import Settings
from booksmart.core.booksmart_data import get_bd_session, init_booksmart_data

CHUNK = timedelta(minutes=30)
HORIZON = timedelta(hours=12)


class Tracker:
    def __init__(self, is_long, stop, targets):
        self.is_long, self.stop, self.targets = is_long, stop, targets
        self.hit = [None] * len(targets)
        self.stop_at = None
        self.events = []

    @property
    def done(self):
        return self.stop_at is not None or all(h is not None for h in self.hit)

    def check(self, ts, price):
        if self.done:
            return
        if (price <= self.stop) if self.is_long else (price >= self.stop):
            self.stop_at = ts
            self.events.append("STOP")
            return
        for i, t in enumerate(self.targets):
            if self.hit[i] is None and ((price >= t) if self.is_long else (price <= t)):
                self.hit[i] = ts
                self.events.append(f"T{i + 1}")

    def outcome(self):
        return ">".join(self.events) or "open"


async def main() -> None:
    await init_booksmart_data(Settings().database_url)
    rows = []
    async with get_bd_session() as db:
        sigs = (await db.execute(text(
            "select id, instrument, signal_code, signal_type, generated_at, payload "
            "from booksmart_data.signals where generated_at >= '2026-09-01' "
            "and signal_type in ('LONG','SHORT') order by generated_at"
        ))).mappings().all()
        for s in sigs:
            p = s["payload"] if isinstance(s["payload"], dict) else json.loads(s["payload"])
            if p.get("stop_loss") is None or not p.get("targets"):
                continue
            stop = float(p["stop_loss"])
            targets = [float(t["price"]) for t in p["targets"]]
            is_long = s["signal_type"] == "LONG"
            sym = s["instrument"].split(":")[0]
            t0 = s["generated_at"]
            cad = {k: Tracker(is_long, stop, targets) for k in ("every", "throttle", "extreme")}
            last_sec, hi, lo, n = None, None, None, 0
            start = t0.replace(microsecond=0)
            while start < t0 + HORIZON and not all(t.done for t in cad.values()):
                end = start + CHUNK
                prints = (await db.execute(text(
                    "select ts, price from public.trades where instrument = :s "
                    "and ts >= :a and ts < :b order by ts, trade_id"
                ), {"s": sym, "a": start, "b": end})).all()
                for ts, price in prints:
                    price = float(price)
                    sec = int(ts.timestamp())
                    first = sec != last_sec
                    if first:
                        last_sec, hi, lo = sec, price, price
                        new_ext = True
                    elif price > hi:
                        hi, new_ext = price, True
                    elif price < lo:
                        lo, new_ext = price, True
                    else:
                        new_ext = False
                    if ts < t0:
                        continue
                    n += 1
                    cad["every"].check(ts, price)
                    if first:
                        cad["throttle"].check(ts, price)
                    if new_ext:
                        cad["extreme"].check(ts, price)
                start = end
            rows.append({
                "id": s["id"], "instrument": s["instrument"], "code": s["signal_code"],
                "type": s["signal_type"], "generated_at": t0.isoformat(), "prints": n,
                "every": cad["every"].outcome(), "throttle": cad["throttle"].outcome(),
                "extreme": cad["extreme"].outcome(),
                "every_stop": cad["every"].stop_at.isoformat() if cad["every"].stop_at else None,
                "throttle_stop": (cad["throttle"].stop_at.isoformat()
                                  if cad["throttle"].stop_at else None),
            })
    judged = [r for r in rows if r["prints"]]
    differ = [r for r in judged if r["every"] != r["throttle"]]
    ext_differ = [r for r in judged if r["every"] != r["extreme"]]
    print(json.dumps({
        "signals": len(rows), "with_prints": len(judged),
        "throttle_differs": len(differ), "extreme_differs": len(ext_differ),
    }))
    for r in differ + ext_differ:
        print(json.dumps(r))


asyncio.run(main())

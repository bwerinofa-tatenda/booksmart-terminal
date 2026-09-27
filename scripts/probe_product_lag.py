"""Futures feed lag per product, every subject timed by one NATS subscriber on one clock.

Because one subscriber on one clock measures everything, a per-product difference
here is upstream of the product containers and cannot be per-product Python work.
Lag is receive time minus the exchange stamp.

Usage: python probe_product_lag.py [window_s] [SYMBOL ...]   (defaults 30, GCZ6 ESZ6 NQZ6)
Runs inside the compose network:
    docker compose -p booksmart cp scripts/probe_product_lag.py booksmart:/tmp/
    docker compose -p booksmart exec -T booksmart python /tmp/probe_product_lag.py 30
Used by the band-120 discriminator in tasks/feed-lag-2026-09-22.md (D591).
"""
import asyncio
import collections
import os
import statistics
import sys
import time

import msgpack
import nats

WINDOW = int(sys.argv[1]) if len(sys.argv) > 1 else 30
SYMBOLS = sys.argv[2:] or ["GCZ6", "ESZ6", "NQZ6"]
KINDS = ["bbo", "mbp", "trade"]
SUBJECTS = ["rithmic.%s.%s" % (k, s) for s in SYMBOLS for k in KINDS]


def stamp(payload):
    """Exchange stamp as epoch seconds, or None.

    MessagePack with integer keys (protobuf field numbers): 3 = ssboe, 4 = usecs,
    the same read as nats_rate_probe.py.
    """
    if isinstance(payload, list):
        ssboe = payload[3] if len(payload) > 3 else 0
        usecs = payload[4] if len(payload) > 4 else 0
    else:
        ssboe = payload.get(3, 0)
        usecs = payload.get(4, 0)
    if not ssboe:
        return None
    return float(ssboe) + float(usecs or 0) / 1e6


def quantile(v, p):
    return v[min(len(v) - 1, int(len(v) * p))]


async def main() -> None:
    nc = await nats.connect(os.environ.get("NATS_URL", "nats://nats:4222"))
    lags = collections.defaultdict(list)
    counts: collections.Counter = collections.Counter()
    nostamp: collections.Counter = collections.Counter()

    async def cb(msg):
        now = time.time()
        # Wire form is rithmic.{kind}.{SYMBOL}.{EXCHANGE}; drop the exchange to match SUBJECTS.
        parts = msg.subject.split(".")
        if len(parts) < 4:
            return
        subject = "rithmic.%s.%s" % (parts[1], parts[2])
        if subject not in SUBJECTS:
            return
        counts[subject] += 1
        try:
            payload = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
        except Exception:
            nostamp[subject] += 1
            return
        s = stamp(payload)
        if s is None:
            nostamp[subject] += 1
            return
        lags[subject].append(now - s)

    for kind in KINDS:
        await nc.subscribe("rithmic.%s.>" % kind, cb=cb)

    await asyncio.sleep(WINDOW)
    await nc.drain()

    print("window=%ds  measured at NATS inside the booksmart (GC) container" % WINDOW)
    print("%-22s %8s %9s %9s %9s %9s %8s"
          % ("SUBJECT", "MSG/S", "p50", "p90", "p99", "MAX", "NOSTAMP"))
    for s in SUBJECTS:
        v = sorted(lags[s])
        if not v:
            print("%-22s %8.1f %9s %9s %9s %9s %8d"
                  % (s, counts[s] / WINDOW, "-", "-", "-", "-", nostamp[s]))
            continue
        print("%-22s %8.1f %8.2fs %8.2fs %8.2fs %8.2fs %8d"
              % (s, counts[s] / WINDOW, statistics.median(v), quantile(v, 0.90),
                 quantile(v, 0.99), v[-1], nostamp[s]))

    print()
    for sym in SYMBOLS:
        subs = ["rithmic.%s.%s" % (k, sym) for k in KINDS]
        allv = sorted(x for s in subs for x in lags[s])
        rate = sum(counts[s] for s in subs) / WINDOW
        if allv:
            print("%-6s combined %7.1f msg/s   p50=%.2fs  p99=%.2fs  max=%.2fs  n=%d"
                  % (sym, rate, statistics.median(allv), quantile(allv, 0.99),
                     allv[-1], len(allv)))
        else:
            print("%-6s combined %7.1f msg/s   NO STAMPED MESSAGES" % (sym, rate))


asyncio.run(main())

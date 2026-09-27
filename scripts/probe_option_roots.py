"""Option BBO traffic on the wire, per expiration root: msg/s, share, KiB/s and strikes.

Usage: python probe_option_roots.py [window_s]   (default 20)
Runs inside the compose network:
    docker compose -p booksmart cp scripts/probe_option_roots.py booksmart:/tmp/
    docker compose -p booksmart exec -T booksmart python /tmp/probe_option_roots.py 20
Used by the band-120 discriminator in tasks/feed-lag-2026-09-22.md (D591).
"""
import asyncio
import collections
import os
import sys

import nats

WINDOW = int(sys.argv[1]) if len(sys.argv) > 1 else 20


async def main() -> None:
    nc = await nats.connect(os.environ.get("NATS_URL", "nats://nats:4222"))
    msgs: collections.Counter = collections.Counter()
    byte_count: collections.Counter = collections.Counter()
    strikes = collections.defaultdict(set)

    async def cb(msg):
        # rithmic.options.bbo.<SYMBOL>.<EXCHANGE>, symbol like G4MU6_P4475
        parts = msg.subject.split(".")
        if len(parts) < 5:
            return
        symbol = parts[3]
        root = symbol.split("_")[0]
        msgs[root] += 1
        byte_count[root] += len(msg.data)
        strikes[root].add(symbol)

    await nc.subscribe("rithmic.options.bbo.>", cb=cb)
    await asyncio.sleep(WINDOW)
    await nc.drain()

    total = sum(msgs.values())
    total_strikes = sum(len(v) for v in strikes.values())
    print("window=%ds  option BBO total=%d (%d/s)  distinct strikes=%d"
          % (WINDOW, total, total / WINDOW, total_strikes))
    print("%-10s %9s %7s %11s %8s" % ("ROOT", "MSG/S", "SHARE", "KiB/s", "STRIKES"))
    cum = 0.0
    for root, n in msgs.most_common():
        share = 100.0 * n / total if total else 0.0
        cum += share
        print("%-10s %9.1f %6.1f%% %10.1f %8d   cum %5.1f%%"
              % (root, n / WINDOW, share, byte_count[root] / WINDOW / 1024,
                 len(strikes[root]), cum))


asyncio.run(main())

"""List the option symbols quoting BBO on one exchange; optionally unsubscribe them.

Collect-only by default. With --apply it sends unsubscribe_options_symbols on
rithmic.command in batches, which drops those strikes from the bridge registry
so a socket reconnect does not replay them. A product container restart or a
bridge container restart re-subscribes whatever Python still wants.

Runs inside the compose network only, exec from PowerShell:
    docker compose --env-file .env.prod -p booksmart cp scripts/option_bbo_unsubscribe.py booksmart:/tmp/
    docker compose --env-file .env.prod -p booksmart exec -T booksmart python /tmp/option_bbo_unsubscribe.py CME 10
    docker compose --env-file .env.prod -p booksmart exec -T booksmart python /tmp/option_bbo_unsubscribe.py CME 10 --apply
Runbook: tasks/feed-latency-runbook.md.
"""

import asyncio
import json
import os
import sys
import time
from collections import Counter

import msgpack
import nats

ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
EXCHANGE = ARGS[0] if ARGS else "CME"
SECONDS = int(ARGS[1]) if len(ARGS) > 1 else 10
APPLY = "--apply" in sys.argv
NATS_URL = os.environ.get("NATS_URL", "nats://nats:4222")
BATCH = 500


async def main() -> None:
    nc = await nats.connect(NATS_URL)
    symbols: set[str] = set()
    n = 0

    async def cb(msg) -> None:
        nonlocal n
        n += 1
        d = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
        sym = d[1] if isinstance(d, list) else d.get(1, "")
        if sym:
            symbols.add(sym)

    sub = await nc.subscribe(f"rithmic.options.bbo.*.{EXCHANGE}", cb=cb)
    await asyncio.sleep(SECONDS)
    await sub.unsubscribe()
    roots = Counter(s.split(" ")[0] for s in symbols)
    print(f"{n} BBO msgs in {SECONDS}s on {EXCHANGE}; {len(symbols)} symbols; {len(roots)} roots")
    for root, count in roots.most_common(15):
        print(f"  {root}: {count}")
    if APPLY and symbols:
        ordered = sorted(symbols)
        for i in range(0, len(ordered), BATCH):
            cmd = {
                "action": "unsubscribe_options_symbols",
                "symbols": ordered[i : i + BATCH],
                "exchange": EXCHANGE,
            }
            await nc.publish("rithmic.command", json.dumps(cmd).encode())
            await nc.flush()
            stamp = time.strftime("%H:%M:%S", time.gmtime())
            print(f"sent unsubscribe for {len(cmd['symbols'])} symbols at {stamp}Z")
            await asyncio.sleep(1.0)
    await nc.drain()


asyncio.run(main())

"""Count rithmic.* NATS messages by subject class for N seconds, with tick lag.

Lag is now minus the exchange timestamp on a sample of futures ticks, so it
reads lateness at the sender queue that feed.last_tick_age cannot see.

Runs inside the compose network only (NATS publishes no host port):
    docker compose --env-file .env.prod -p booksmart cp scripts/nats_rate_probe.py booksmart:/tmp/
    docker compose --env-file .env.prod -p booksmart exec -T booksmart python /tmp/nats_rate_probe.py 12
Run the exec from PowerShell; the Bash tool rewrites /tmp. Runbook:
tasks/feed-latency-runbook.md.
"""

import asyncio
import os
import sys
import time
from collections import defaultdict

import msgpack
import nats

SECONDS = int(sys.argv[1]) if len(sys.argv) > 1 else 12
NATS_URL = os.environ.get("NATS_URL", "nats://nats:4222")
FUTURES = ("trade", "bbo", "mbp", "mbo")


async def main() -> None:
    nc = await nats.connect(NATS_URL)
    counts: dict[str, int] = defaultdict(int)
    sizes: dict[str, int] = defaultdict(int)
    lag: dict[str, list[float]] = defaultdict(list)

    async def cb(msg) -> None:
        parts = msg.subject.split(".")
        key = ".".join(parts[:2])
        if parts[1] == "options" and len(parts) >= 5:
            key = f"{parts[0]}.{parts[1]}.{parts[2]}.{parts[4]}"
        elif len(parts) >= 4 and parts[1] in FUTURES:
            key = f"{parts[0]}.{parts[1]}.{parts[2]}"
        counts[key] += 1
        sizes[key] += len(msg.data)
        if parts[1] in FUTURES and counts[key] % 50 == 1:
            try:
                d = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
                ssboe = d[3] if isinstance(d, list) else d.get(3, 0)
                usecs = d[4] if isinstance(d, list) else d.get(4, 0)
                if ssboe:
                    lag[key].append(time.time() - (ssboe + usecs / 1e6))
            except Exception:
                pass

    await nc.subscribe("rithmic.>", cb=cb)
    await asyncio.sleep(SECONDS)
    await nc.drain()
    total = sum(counts.values())
    print(
        f"window={SECONDS}s total={total} msgs ({total / SECONDS:.0f}/s) "
        f"{sum(sizes.values()) / SECONDS / 1024:.0f} KiB/s"
    )
    for k, n in sorted(counts.items(), key=lambda kv: -kv[1])[:25]:
        share = 100.0 * n / total if total else 0.0
        lg = sorted(lag.get(k, []))
        lag_s = f" lag p50={lg[len(lg) // 2]:.1f}s max={lg[-1]:.1f}s" if lg else ""
        print(f"{n / SECONDS:9.0f}/s {share:5.1f}% {sizes[k] / SECONDS / 1024:7.1f} KiB/s  {k}{lag_s}")


asyncio.run(main())

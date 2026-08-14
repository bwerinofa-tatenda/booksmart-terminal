"""Passive MBP message-rate counter.

Counts rithmic.mbp.> messages per instrument over a fixed window and sizes the
JSON payload, so the cost of persisting the full delta stream is a measured
number rather than an estimate. Subscribes only; publishes nothing.
"""

import asyncio
import json
import os
import sys
from collections import defaultdict

import nats


async def main() -> None:
    seconds = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    url = os.environ.get("NATS_URL", "nats://nats:4222")
    nc = await nats.connect(url)

    counts: dict[str, int] = defaultdict(int)
    payload_bytes: dict[str, int] = defaultdict(int)
    levels: dict[str, int] = defaultdict(int)

    async def handler(msg) -> None:
        subject_parts = msg.subject.split(".")
        instrument = subject_parts[2] if len(subject_parts) > 2 else "?"
        counts[instrument] += 1
        payload_bytes[instrument] += len(msg.data)
        try:
            tick = json.loads(msg.data)
        except Exception:
            return
        if isinstance(tick, dict):
            for key in ("mbp_bid_prices", "mbp_ask_prices", "bid_prices", "ask_prices"):
                value = tick.get(key)
                if isinstance(value, list):
                    levels[instrument] += len(value)

    await nc.subscribe("rithmic.mbp.>", cb=handler)
    print(f"counting rithmic.mbp.> for {seconds}s ...", flush=True)
    await asyncio.sleep(seconds)
    await nc.drain()

    print(f"\n{'instrument':<14}{'msgs':>9}{'msg/s':>9}{'bytes/msg':>11}{'levels/msg':>12}")
    for instrument in sorted(counts, key=lambda k: -counts[k]):
        n = counts[instrument]
        print(
            f"{instrument:<14}{n:>9}{n / seconds:>9.1f}"
            f"{payload_bytes[instrument] / n:>11.1f}{levels[instrument] / n:>12.2f}"
        )
    if not counts:
        print("(no MBP messages seen)")


asyncio.run(main())

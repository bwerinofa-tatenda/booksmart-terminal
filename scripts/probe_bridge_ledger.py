"""One-shot read of the bridge's `rithmic.status`: the whole trade ledger at one instant.

Why this exists rather than a log grep. The Python `large_trade.pipeline_observability`
event omits `options_trade_count` and `options_subscribed_count`, so the eight-way
identity that `docs/deploy-notes.md` asks you to close CANNOT be closed from it. Both
log-side instruments are also unreliable on this host: `docker compose logs --since`
returned 0 lines total, and `--tail` above roughly 200 crosses a rotation boundary on
the high-volume `booksmart` service and silently drops the newest lines.

Read the result with the T1 correction in mind (`docs/work-inventory.md`, D169):
`HandleTrade` counts every `LastTrade` frame, futures and options alike, and the split
happens later in `PublishTrade`. The GC option chain is re-subscribed every ~5 minutes
and each never-traded strike returns price 0 and size 0, so it lands in
`flagged_no_data`. That was 66.5 percent of all frames when this was measured. A large
`flagged_*` is therefore not evidence of lost tape on its own; check whether it moves as
a rate. Run from the host:

    docker compose -p booksmart exec -T booksmart python - < scripts/probe_bridge_ledger.py
"""

import asyncio
import json
import os

import nats


def find(payload, *names):
    """Fetch a field by name, tolerant of the C# JSON naming policy."""
    flat = {k.lower().replace("_", ""): v for k, v in payload.items()}
    for name in names:
        hit = flat.get(name.lower().replace("_", ""))
        if hit is not None:
            return hit
    return 0


async def main():
    nc = await nats.connect(os.environ.get("NATS_URL", "nats://nats:4222"))
    try:
        sub = await nc.subscribe("rithmic.status")
        payload = json.loads((await sub.next_msg(timeout=20)).data)
    finally:
        await nc.close()

    print("==== rithmic.status, all fields ====")
    for key in sorted(payload):
        print(f"  {key} = {payload[key]}")

    frames = find(payload, "TradeFramesReceived")
    exits = {
        "dropped_presence": find(payload, "TradeDroppedPresence"),
        "unflagged_no_data": find(payload, "TradeDroppedUnflaggedNoData"),
        "unflagged_partial": find(payload, "TradeDroppedUnflaggedPartial"),
        "flagged_no_price": find(payload, "TradeDroppedFlaggedNoPrice"),
        "flagged_no_size": find(payload, "TradeDroppedFlaggedNoSize"),
        "flagged_no_data": find(payload, "TradeDroppedFlaggedNoData"),
        "trade_count (futures)": find(payload, "TradeCount"),
        "options_trade_count": find(payload, "OptionsTradeCount"),
    }

    print("\n==== the eight-way identity ====")
    print(f"  frames_received      {frames:>12,}")
    print(f"  sum of the 8 exits   {sum(exits.values()):>12,}")
    print(f"  RESIDUAL             {frames - sum(exits.values()):>12,}   (must be 0)")

    print("\n==== shares of frames_received ====")
    for name, value in exits.items():
        share = (100.0 * value / frames) if frames else 0.0
        print(f"  {name:<24} {value:>12,}  {share:6.2f}%")

    subscribed = find(payload, "OptionsSubscribedCount")
    print(
        f"\n  options_subscribed_count = {subscribed}"
        "  (chain subscriptions, each covering hundreds of strikes,"
        " NOT a count of instruments)"
    )


asyncio.run(main())

"""Confirm Rithmic discovery with a specific expiration_date (two-step flow).

Background: the bridge's startup discovery with empty expiration echoed a
list of 28 valid dates in YYYYMMDD format (e.g. 20260427 matches the
27-Apr-26 RTrader Pro tab). Template 104 is named
`ResponseGetInstrumentByUnderlyingKeys` — it returns the *available
expiration keys*, not per-instrument records. We therefore need a second
request per expiration to pull the actual 103 instrument rows.

Run:
    docker exec booksmart-booksmart-1 python /app/scripts/test_discovery_dateformats.py
"""

import asyncio
import json

import nats


# Real expirations echoed back by Rithmic for underlying GCM6 / exchange COMEX.
# Pick a handful (earliest monthly + a couple of weeklies) and confirm each.
EXPIRATIONS: list[str] = [
    "20260427",  # 27-Apr-26 — OG monthly first tab
    "20260501",  # 01-May-26 — OG1 weekly Friday
    "20260504",  # 04-May-26 — G1M weekly Monday
    "20260526",  # 26-May-26 — OG monthly second tab
]


async def main() -> None:
    nc = await nats.connect("nats://nats:4222")
    sub = await nc.subscribe("rithmic.options.discovered.>")
    try:
        underlying = "GCM6"
        exchange = "COMEX"

        for exp in EXPIRATIONS:
            cmd = {
                "action": "list_options",
                "underlying": underlying,
                "exchange": exchange,
                "expiration_dates": [exp],
            }
            await nc.publish("rithmic.command", json.dumps(cmd).encode())
            print(f"[{underlying} / {exchange} / {exp}] -> sending...")

            try:
                msg = await sub.next_msg(timeout=30)
                data = json.loads(msg.data.decode())
                instruments = data.get("instruments", [])
                print(f"    -> {len(instruments)} instruments")
                for i in instruments[:5]:
                    print(
                        f"       {i.get('symbol')} product={i.get('product_code')!r} "
                        f"strike={i.get('strike_price')} type={i.get('put_call_indicator')} "
                        f"exp={i.get('expiration')!r}"
                    )
            except Exception as exc:
                print(f"    -> timeout/error: {exc}")
    finally:
        await nc.close()


if __name__ == "__main__":
    asyncio.run(main())

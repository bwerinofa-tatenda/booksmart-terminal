"""One-shot test of RequestGetInstrumentByUnderlying via the NATS bridge.

Runs inside the booksmart container. Publishes list_options for the GCM6
contract with a variety of expiration_date formats and reports how many
instruments Rithmic returns for each.

Run:
    docker exec booksmart-booksmart-1 python /app/scripts/test_discovery.py
"""

import asyncio
import json

import nats


async def main() -> None:
    nc = await nats.connect("nats://nats:4222")
    sub = await nc.subscribe("rithmic.options.discovered.>")
    try:
        # Try many underlying/exchange/expiration combinations to find which
        # one Rithmic's Paper Trading ticker plant actually accepts.
        combos = [
            # Weekly Friday option products
            ("OG1",    "COMEX",   ""),
            ("OG2",    "COMEX",   ""),
            ("OG3",    "COMEX",   ""),
            ("OG4",    "COMEX",   ""),
            # Daily weekly option products (Mon-Thu week 1)
            ("G1M",    "COMEX",   ""),
            ("G1T",    "COMEX",   ""),
            ("G1W",    "COMEX",   ""),
            ("G1R",    "COMEX",   ""),
            # Weekly products with futures-month suffix
            ("OG1M6",  "COMEX",   ""),
            ("G1MM6",  "COMEX",   ""),
            # Event contracts
            ("KYG10M6","COMEX",   ""),
            ("ECG10",  "COMEX",   ""),
            # Micro Gold options product
            ("OMG",    "COMEX",   ""),
            ("OMGM6",  "COMEX",   ""),
            # With YYYYMMDD from screenshot tabs
            ("OG1",    "COMEX",   "20260501"),
            ("GCM6",   "COMEX",   "20260501"),
            # Maybe underlying has to be the option symbol itself
            ("OGM6 C4500", "COMEX", ""),
        ]
        for underlying, exchange, exp in combos:
            cmd = {
                "action": "list_options",
                "underlying": underlying,
                "exchange": exchange,
                "expiration_dates": [exp],
            }
            await nc.publish("rithmic.command", json.dumps(cmd).encode())
            print(f"Sent: underlying={underlying!r} exchange={exchange!r} expiration={exp!r}")

            try:
                msg = await sub.next_msg(timeout=40)
                data = json.loads(msg.data.decode())
                instruments = data.get("instruments", [])
                print(f"  -> {len(instruments)} instruments")
                for i in instruments[:5]:
                    print(
                        f"     {i.get('symbol')} product={i.get('product_code')!r} "
                        f"strike={i.get('strike_price')} type={i.get('put_call_indicator')} "
                        f"exp={i.get('expiration')!r}"
                    )
            except Exception as exc:
                print(f"  -> timeout/error: {exc}")
    finally:
        await nc.close()


if __name__ == "__main__":
    asyncio.run(main())

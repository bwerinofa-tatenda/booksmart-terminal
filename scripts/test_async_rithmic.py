#!/usr/bin/env python3
"""Test Rithmic connection using async_rithmic library directly.

Includes heartbeat handling and proper async message processing.
"""

from __future__ import annotations

import asyncio
import os
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv()

print("=== Rithmic MBO Test (async_rithmic) ===\n")

# Config from env
USER = os.getenv("RITHMIC_USER", "")
PASSWORD = os.getenv("RITHMIC_PASSWORD", "")
SYSTEM = os.getenv("RITHMIC_SYSTEM", "Rithmic Test")
GATEWAY_URL = "wss://rituz00100.rithmic.com:443"
INSTRUMENT = os.getenv("RITHMIC_INSTRUMENTS", "GCM5:COMEX").split(",")[0].strip()

print(f"User: {USER}")
print(f"System: {SYSTEM}")
print(f"Gateway: {GATEWAY_URL}")
print(f"Instrument: {INSTRUMENT}")
print(f"Time (UTC): {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}")
print()


async def test_connection():
    from async_rithmic import RithmicClient, SysInfraType, DataType, ReconnectionSettings

    # Track received messages
    msg_counts = {"tick": 0, "bbo": 0, "depth": 0, "order_book": 0, "heartbeat": 0}
    sample_msgs = []
    # Create client with reconnection settings for reliability
    reconnect_settings = ReconnectionSettings(
        max_retries=10,
        interval=5.0,
        max_delay=60.0,
    )

    client = RithmicClient(
        user=USER,
        password=PASSWORD,
        system_name=SYSTEM,
        app_name="booksmart",
        app_version="1.0.0",
        url=GATEWAY_URL,
        reconnection_settings=reconnect_settings,
    )

    # Define callback handlers
    def handle_tick(tick):
        msg_counts["tick"] += 1
        if len(sample_msgs) < 5:
            price = getattr(tick, "trade_price", None)
            size = getattr(tick, "trade_size", None)
            sample_msgs.append(f"TICK: price={price}, size={size}")
            print(f"  [TICK #{msg_counts['tick']}] price={price}, size={size}")

    def handle_depth(depth):
        msg_counts["depth"] += 1
        if len(sample_msgs) < 10:
            # Check for MBO indicators
            has_order_id = hasattr(depth, "exchange_order_id") and depth.exchange_order_id
            tid = getattr(depth, "template_id", "?")
            sample_msgs.append(f"DEPTH: tid={tid}, has_order_id={has_order_id}")
            if msg_counts["depth"] <= 3:
                print(
                    f"  [DEPTH #{msg_counts['depth']}] template_id={tid}, has_order_id={has_order_id}"
                )

    def handle_order_book(book):
        msg_counts["order_book"] += 1
        if len(sample_msgs) < 10:
            tid = getattr(book, "template_id", "?")
            sample_msgs.append(f"ORDER_BOOK: tid={tid}")
            if msg_counts["order_book"] <= 3:
                print(f"  [ORDER_BOOK #{msg_counts['order_book']}] template_id={tid}")

    # Register callbacks using += operator
    client.on_tick += handle_tick
    client.on_market_depth += handle_depth
    client.on_order_book += handle_order_book

    print("Connecting to ticker plant...")
    try:
        await client.connect(infra_type=SysInfraType.TICKER_PLANT)
        print("[OK] Connected to ticker plant!")

        # Wait a moment for connection to stabilize
        await asyncio.sleep(1)

    except Exception as e:
        print(f"[FAIL] Connection failed: {e}")
        import traceback

        traceback.print_exc()
        return

    try:
        # Get the front month Gold contract
        exchange = "COMEX"
        print(f"\nGetting front month Gold contract on {exchange}...")

        try:
            front_month = await client.get_front_month_contract("GC", exchange)
            if front_month and hasattr(front_month, "symbol") and front_month.symbol:
                symbol = front_month.symbol
            elif front_month:
                symbol = str(front_month) if str(front_month) != "None" else None
            else:
                symbol = None
            print(f"Front month result: {front_month}")
            print(f"Extracted symbol: {symbol}")
        except Exception as e:
            print(f"Could not get front month: {e}")
            symbol = None

        # Use fallback if needed - GCJ6 (April 2026) is likely front month in March 2026
        if not symbol or symbol == "None":
            symbol = "GCJ6"  # April 2026 Gold
            print(f"Using fallback symbol: {symbol}")

        print(f"\nSubscribing to {symbol} on {exchange}...")

        # Subscribe to last trade
        await client.subscribe_to_market_data(symbol, exchange, DataType.LAST_TRADE)
        print("[OK] Subscribed to LAST_TRADE")

        # Subscribe to BBO
        await client.subscribe_to_market_data(symbol, exchange, DataType.BBO)
        print("[OK] Subscribed to BBO")

        # Subscribe to order book (aggregated levels - MBP)
        await client.subscribe_to_market_data(symbol, exchange, DataType.ORDER_BOOK)
        print("[OK] Subscribed to ORDER_BOOK")

        print("\nListening for 60 seconds (heartbeats handled internally)...")
        print("Waiting for market data...\n")

        # Use smaller sleep intervals to allow event loop to process callbacks
        for i in range(60):
            await asyncio.sleep(1)
            # Print progress every 10 seconds
            if (i + 1) % 10 == 0:
                total = msg_counts["tick"] + msg_counts["depth"] + msg_counts["order_book"]
                print(
                    f"  [{i + 1}s] Total msgs: {total} (ticks={msg_counts['tick']}, depth={msg_counts['depth']}, book={msg_counts['order_book']})"
                )

        print("\n=== Results ===")
        print(f"Ticks received: {msg_counts['tick']}")
        print(f"Depth updates: {msg_counts['depth']}")
        print(f"Order book updates: {msg_counts['order_book']}")

        if sample_msgs:
            print("\nSample messages:")
            for msg in sample_msgs[:10]:
                print(f"  {msg}")

        # Analysis
        print("\n=== Analysis ===")
        if msg_counts["tick"] > 0:
            print("[OK] Receiving trade ticks")
        else:
            print("[WARN] No trade ticks - market may be in low-volume period")

        if msg_counts["depth"] > 0:
            if any("tid=160" in m for m in sample_msgs):
                print("[OK] MBO DATA CONFIRMED (template_id=160)!")
            else:
                print("[INFO] Receiving depth data - checking for MBO...")

        if msg_counts["order_book"] > 0:
            if any("tid=156" in m for m in sample_msgs):
                print("[INFO] Receiving MBP data (template_id=156) - aggregated levels only")
            else:
                print("[INFO] Receiving order book data")

        if msg_counts["tick"] == 0 and msg_counts["depth"] == 0 and msg_counts["order_book"] == 0:
            print("[WARN] No market data received!")
            print("       - Check if market is open (COMEX Gold: Sun 23:00 - Fri 22:00 UTC)")
            print("       - Check if subscription was successful")
            print("       - The symbol might need different format")

    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback

        traceback.print_exc()
    finally:
        print("\nDisconnecting...")
        await client.disconnect()
        print("Done.")


if __name__ == "__main__":
    asyncio.run(test_connection())

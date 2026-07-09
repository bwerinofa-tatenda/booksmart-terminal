#!/usr/bin/env python3
"""Test if MBO (DepthByOrder) subscription is possible via the API.

This script attempts to subscribe to MBO data using RequestDepthByOrderUpdates
(template_id 117) and checks if DepthByOrder messages (template_id 160) are received.
"""

from __future__ import annotations

import asyncio
import os
from datetime import datetime, timezone

from dotenv import load_dotenv

load_dotenv()

print("=== Rithmic MBO Subscription Test ===\n")

USER = os.getenv("RITHMIC_USER", "")
PASSWORD = os.getenv("RITHMIC_PASSWORD", "")
SYSTEM = os.getenv("RITHMIC_SYSTEM", "Rithmic Test")
GATEWAY_URL = "wss://rituz00100.rithmic.com:443"

print(f"User: {USER}")
print(f"System: {SYSTEM}")
print(f"Time (UTC): {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')}")
print()


async def test_mbo_subscription():
    from async_rithmic import RithmicClient, SysInfraType, DataType, ReconnectionSettings
    from async_rithmic import protocol_buffers as pb

    # Track messages
    msg_counts = {"mbo": 0, "mbp": 0, "tick": 0, "other": 0}
    mbo_samples = []

    reconnect_settings = ReconnectionSettings(max_retries=3, interval=5.0, max_delay=30.0)

    client = RithmicClient(
        user=USER,
        password=PASSWORD,
        system_name=SYSTEM,
        app_name="booksmart",
        app_version="1.0.0",
        url=GATEWAY_URL,
        reconnection_settings=reconnect_settings,
    )

    # Track all depth messages
    def handle_depth(depth):
        tid = getattr(depth, "template_id", None)
        if tid == 160:
            msg_counts["mbo"] += 1
            if len(mbo_samples) < 3:
                order_id = getattr(depth, "exchange_order_id", [])
                mbo_samples.append(
                    f"MBO: order_id={list(order_id)[:2]}, price={list(getattr(depth, 'depth_price', []))[:2]}"
                )
                print(f"  [MBO] template_id=160, exchange_order_id={list(order_id)[:2]}")
        else:
            msg_counts["other"] += 1

    def handle_order_book(book):
        tid = getattr(book, "template_id", None)
        if tid == 156:
            msg_counts["mbp"] += 1
        else:
            msg_counts["other"] += 1

    def handle_tick(tick):
        msg_counts["tick"] += 1

    client.on_tick += handle_tick
    client.on_market_depth += handle_depth
    client.on_order_book += handle_order_book

    print("Connecting to ticker plant...")
    try:
        await client.connect(infra_type=SysInfraType.TICKER_PLANT)
        print("[OK] Connected!\n")
    except Exception as e:
        print(f"[FAIL] Connection failed: {e}")
        return

    try:
        symbol = "GCJ6"
        exchange = "COMEX"

        # Method 1: Try subscribe_to_market_depth (library method)
        print("=== Method 1: subscribe_to_market_depth ===")
        print(f"Subscribing to market depth for {symbol}:{exchange}...")
        try:
            # The depth_price parameter specifies how deep to subscribe
            await client.subscribe_to_market_depth(symbol, exchange, depth_price=0.0)
            print("[OK] subscribe_to_market_depth sent")
        except Exception as e:
            print(f"[FAIL] subscribe_to_market_depth: {e}")

        # Method 2: Try request_market_depth (one-time request)
        print("\n=== Method 2: request_market_depth ===")
        try:
            depth = await client.request_market_depth(symbol, exchange)
            print(f"[OK] request_market_depth response: {type(depth).__name__}")
            if depth:
                print(f"     template_id: {getattr(depth, 'template_id', 'N/A')}")
        except Exception as e:
            print(f"[FAIL] request_market_depth: {e}")

        # Method 3: Try sending raw RequestDepthByOrderUpdates
        print("\n=== Method 3: Raw RequestDepthByOrderUpdates (template_id=117) ===")
        try:
            # Access the ticker plant directly
            ticker_plant = client.plants.get(SysInfraType.TICKER_PLANT)
            if ticker_plant and hasattr(ticker_plant, "_ws") and ticker_plant._ws:
                # Build RequestDepthByOrderUpdates message
                req = pb.request_depth_by_order_updates_pb2.RequestDepthByOrderUpdates()
                req.template_id = 117
                req.request = 1  # SUBSCRIBE
                req.symbol = symbol
                req.exchange = exchange
                req.depth_price = 0.0  # All price levels

                print("Sending RequestDepthByOrderUpdates...")
                await ticker_plant._ws.send(req.SerializeToString())
                print("[OK] Raw MBO subscription request sent")
            else:
                print("[SKIP] Could not access ticker plant WebSocket")
        except Exception as e:
            print(f"[FAIL] Raw subscription: {e}")

        # Also subscribe to standard data for comparison
        print("\n=== Standard subscriptions ===")
        await client.subscribe_to_market_data(symbol, exchange, DataType.LAST_TRADE)
        await client.subscribe_to_market_data(symbol, exchange, DataType.ORDER_BOOK)
        print("[OK] Subscribed to LAST_TRADE and ORDER_BOOK")

        print("\nListening for 30 seconds...")
        for i in range(30):
            await asyncio.sleep(1)
            if (i + 1) % 10 == 0:
                print(
                    f"  [{i + 1}s] MBO={msg_counts['mbo']}, MBP={msg_counts['mbp']}, ticks={msg_counts['tick']}"
                )

        print("\n=== Results ===")
        print(f"MBO messages (template_id=160): {msg_counts['mbo']}")
        print(f"MBP messages (template_id=156): {msg_counts['mbp']}")
        print(f"Trade ticks: {msg_counts['tick']}")
        print(f"Other: {msg_counts['other']}")

        if mbo_samples:
            print("\nMBO Samples:")
            for s in mbo_samples:
                print(f"  {s}")

        print("\n=== Conclusion ===")
        if msg_counts["mbo"] > 0:
            print("[SUCCESS] MBO data IS available via the API!")
            print("          Your account has DepthByOrder (MBO) access.")
        else:
            print("[INFO] No MBO data received.")
            if msg_counts["mbp"] > 0:
                print("       MBP data is available, but MBO requires additional entitlements.")
                print("       Contact Rithmic support to request MBO access.")
            else:
                print("       No depth data at all - check subscription or market hours.")

    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback

        traceback.print_exc()
    finally:
        print("\nDisconnecting...")
        await client.disconnect()
        print("Done.")


if __name__ == "__main__":
    asyncio.run(test_mbo_subscription())

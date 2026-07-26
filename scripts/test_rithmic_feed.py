#!/usr/bin/env python3
"""Test the updated RithmicFeed with MBO subscription."""

from __future__ import annotations

import asyncio
import logging
import os
import sys

# Enable logging
logging.basicConfig(level=logging.INFO, format="%(name)s - %(levelname)s - %(message)s")

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from dotenv import load_dotenv  # noqa: E402

load_dotenv()

print("=== RithmicFeed MBO Integration Test ===\n")


async def test_feed():
    from booksmart.feeds.rithmic.client import RithmicFeed

    from booksmart.core.event_bus import EventBus

    # Build config manually to avoid pydantic parsing issues
    class ManualConfig:
        user = os.getenv("RITHMIC_USER", "")
        password = os.getenv("RITHMIC_PASSWORD", "")
        system = os.getenv("RITHMIC_SYSTEM", "Rithmic Test")
        gateway = os.getenv("RITHMIC_GATEWAY", "orangeburg")
        app_name = "booksmart"
        app_version = "1.0.0"
        instruments = ["GCJ6:COMEX"]
        fcm_id = "Rithmic"
        ib_id = "Rithmic"
        connect_timeout = 10.0
        login_timeout = 15.0
        reconnect_base_delay = 1.0
        reconnect_max_delay = 60.0
        warm_up_seconds = 60.0
        heartbeat_expected_interval = 30.0
        silence_timeout = 90.0
        latency_warning_threshold = 5.0

        @property
        def gateway_uri(self):
            return "wss://rituz00100.rithmic.com:443"

    config = ManualConfig()
    event_bus = EventBus()

    print("Config:")
    print(f"  User: {config.user}")
    print(f"  System: {config.system}")
    print(f"  Gateway: {config.gateway_uri}")
    print(f"  Instruments: {config.instruments}")
    print()

    # Create feed
    feed = RithmicFeed(config, event_bus)

    print("Connecting...")
    try:
        await feed.connect()
        print("[OK] Connected!\n")
    except Exception as e:
        print(f"[FAIL] Connection failed: {e}")
        import traceback

        traceback.print_exc()
        return

    try:
        # Subscribe to instruments (this will subscribe to MBO via market_depth)
        print("Subscribing to instruments with MBO...")
        await feed.subscribe(config.instruments)
        print("[OK] Subscribed!\n")

        # Stream events for 30 seconds
        print("Streaming events for 30 seconds...")
        event_counts = {"trade": 0, "mbo": 0, "bbo": 0}
        sample_events = []

        async def collect_events():
            async for event in feed.stream():
                event_type = type(event).__name__
                if "Trade" in event_type:
                    event_counts["trade"] += 1
                    if len(sample_events) < 3:
                        sample_events.append(f"TRADE: price={event.price}, size={event.volume}")
                elif "OrderBook" in event_type:
                    event_counts["mbo"] += 1
                    if len(sample_events) < 5:
                        sample_events.append(
                            f"MBO: order_id={event.order_id}, action={event.action}"
                        )
                elif "BBO" in event_type:
                    event_counts["bbo"] += 1

        try:
            await asyncio.wait_for(collect_events(), timeout=30.0)
        except asyncio.TimeoutError:
            pass

        print("\n=== Results ===")
        print(f"Trades: {event_counts['trade']}")
        print(f"MBO events: {event_counts['mbo']}")
        print(f"BBO events: {event_counts['bbo']}")

        if sample_events:
            print("\nSample events:")
            for e in sample_events:
                print(f"  {e}")

        # Get status
        status = feed.get_status()
        print("\nFeed status:")
        print(f"  State: {status['state']}")
        print(f"  MBO messages: {status.get('mbo_messages', 'N/A')}")
        print(f"  Trade messages: {status.get('trade_messages', 'N/A')}")

        if event_counts["mbo"] > 0:
            print("\n[OK] MBO data is flowing through RithmicFeed!")
        else:
            print("\n[WARN] No MBO events received - check callbacks")

    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback

        traceback.print_exc()
    finally:
        print("\nDisconnecting...")
        await feed.disconnect()
        print("Done.")


if __name__ == "__main__":
    asyncio.run(test_feed())

#!/usr/bin/env python3
"""Test Rithmic connection and check for MBO data availability."""

from __future__ import annotations

import asyncio
import os
import sys
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

print("=== Rithmic MBO Data Test ===\n")

# Check env vars
print("Environment:")
print(f"  FEED_MODE: {os.getenv('FEED_MODE')}")
print(f"  RITHMIC_GATEWAY: {os.getenv('RITHMIC_GATEWAY')}")
print(f"  RITHMIC_SYSTEM: {os.getenv('RITHMIC_SYSTEM')}")
print(f"  RITHMIC_USER: {os.getenv('RITHMIC_USER')}")
print(f"  RITHMIC_INSTRUMENTS: {os.getenv('RITHMIC_INSTRUMENTS')}")
print()

# Build config manually from env vars to avoid pydantic parsing issues


@dataclass
class ManualConfig:
    user: str = os.getenv("RITHMIC_USER", "")
    password: str = os.getenv("RITHMIC_PASSWORD", "")
    system: str = os.getenv("RITHMIC_SYSTEM", "Rithmic Test")
    gateway: str = os.getenv("RITHMIC_GATEWAY", "orangeburg")
    app_name: str = os.getenv("RITHMIC_APP_NAME", "booksmart")
    app_version: str = os.getenv("RITHMIC_APP_VERSION", "1.0.0")
    instruments: list = None
    fcm_id: str = os.getenv("RITHMIC_FCM_ID", "Rithmic")
    ib_id: str = os.getenv("RITHMIC_IB_ID", "Rithmic")
    connect_timeout: float = 10.0
    login_timeout: float = 15.0
    reconnect_base_delay: float = 1.0
    reconnect_max_delay: float = 60.0
    warm_up_seconds: float = 60.0
    heartbeat_expected_interval: float = 30.0
    silence_timeout: float = 90.0
    latency_warning_threshold: float = 5.0

    def __post_init__(self):
        inst_str = os.getenv("RITHMIC_INSTRUMENTS", "GCM5:COMEX")
        self.instruments = [i.strip() for i in inst_str.split(",") if i.strip()]

    @property
    def gateway_host(self) -> str:
        return "rituz00100.rithmic.com"

    @property
    def gateway_port(self) -> int:
        return 443

    @property
    def gateway_uri(self) -> str:
        return f"wss://{self.gateway_host}/"


config = ManualConfig()
print("Config (manual):")
print(f"  gateway: {config.gateway} -> {config.gateway_uri}")
print(f"  system: {config.system}")
print(f"  user: {config.user}")
print(f"  instruments: {config.instruments}")
print()

try:
    from booksmart.feeds.rithmic.config import get_market_status

    status = get_market_status()
    print("Market status:")
    for k, v in status.items():
        print(f"  {k}: {v}")
    print()
except Exception as e:
    print(f"Market status check failed: {e}\n")

# Try connection
print("Attempting Rithmic connection...")
print("(This will test if MBO data is available)\n")


async def test_connection():
    from booksmart.feeds.rithmic.client import RithmicFeed

    from booksmart.core.event_bus import EventBus
    from booksmart.feeds.rithmic.order_book import OrderBook

    event_bus = EventBus()
    order_book = OrderBook()
    feed = RithmicFeed(config, event_bus, order_book)

    try:
        print("Connecting...")
        await feed.connect()
        print(f"Connected! State: {feed.connection.state}")

        print("Subscribing to instruments...")
        await feed.subscribe(config.instruments)

        print("Listening for data (30 seconds)...")
        print("Looking for template_id 160 (MBO) vs 156 (MBP)...\n")

        template_counts = {}
        event_count = 0

        async def collect_events():
            nonlocal event_count
            async for event in feed.stream():
                event_count += 1
                event_type = type(event).__name__
                template_counts[event_type] = template_counts.get(event_type, 0) + 1

                if event_count <= 5:
                    print(f"  Event {event_count}: {event_type}")
                elif event_count == 6:
                    print("  ...")

        try:
            await asyncio.wait_for(collect_events(), timeout=30.0)
        except asyncio.TimeoutError:
            pass

        print(f"\nTotal events received: {event_count}")
        print("\nEvent type counts:")
        for event_type, count in sorted(template_counts.items(), key=lambda x: -x[1]):
            print(f"  {event_type}: {count}")

        # Check MBO handler stats
        print("\nMBO Handler stats:")
        print(f"  events_received: {feed.mbo_handler.events_received}")
        print(f"  events_yielded: {feed.mbo_handler.events_yielded}")
        print(f"  events_dropped_stale: {feed.mbo_handler.events_dropped_stale}")
        print(f"  events_dropped_invalid: {feed.mbo_handler.events_dropped_invalid}")

        print("\nTrade Handler stats:")
        print(f"  events_received: {feed.trade_handler.events_received}")
        print(f"  events_yielded: {feed.trade_handler.events_yielded}")

        if feed.mbo_handler.events_yielded > 0:
            print("\n[OK] MBO DATA CONFIRMED - receiving individual order events!")
        elif feed.trade_handler.events_yielded > 0:
            print("\n[WARN] Only receiving trade data, no MBO events yet")
        else:
            print("\n[FAIL] No market data received - check connection/market hours")

    except Exception as e:
        print(f"Connection error: {e}")
        import traceback

        traceback.print_exc()
    finally:
        await feed.disconnect()


if __name__ == "__main__":
    asyncio.run(test_connection())

#!/usr/bin/env python3
"""Smoke test script for E2E WebSocket connectivity.

Connect to WebSocket, collect events for 30 seconds, print event type counts.
Exit 0 if events received, exit 1 if none.
"""

from __future__ import annotations

import asyncio
import json
import sys
from collections import Counter

import websockets


async def main() -> int:
    """Run smoke test."""
    url = "ws://localhost:8765"
    collect_duration = 30.0
    events: list[dict] = []

    print(f"Connecting to {url}...")

    try:
        async with websockets.connect(url) as ws:
            print(f"Connected. Collecting events for {collect_duration}s...")

            async def receive_events() -> None:
                try:
                    async for message in ws:
                        try:
                            event = json.loads(message)
                            events.append(event)
                        except json.JSONDecodeError:
                            pass
                except websockets.exceptions.ConnectionClosed:
                    pass

            receive_task = asyncio.create_task(receive_events())

            await asyncio.sleep(collect_duration)

            receive_task.cancel()
            try:
                await receive_task
            except asyncio.CancelledError:
                pass

    except Exception as e:
        print(f"Connection failed: {e}")
        return 1

    print(f"\nTotal events received: {len(events)}")

    if len(events) == 0:
        print("FAIL: No events received")
        return 1

    event_types = Counter(e.get("eventType", "UNKNOWN") for e in events)
    print("\nEvent type counts:")
    print("-" * 40)
    for event_type, count in sorted(event_types.items(), key=lambda x: -x[1]):
        print(f"  {event_type}: {count}")
    print("-" * 40)

    print("\nSUCCESS: Events received")
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))

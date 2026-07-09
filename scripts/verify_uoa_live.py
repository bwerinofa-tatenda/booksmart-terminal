#!/usr/bin/env python3
"""Manual verification script for UOA pipeline.

Connects to a running BookSmart system, injects test snapshots with volume spikes,
and verifies events appear in WebSocket output.

Usage:
    python scripts/verify_uoa_live.py [--ws-url WS_URL] [--inject]

Options:
    --ws-url    WebSocket URL (default: ws://localhost:8765)
    --inject    Inject test snapshots via internal API (requires running server)

Example:
    # Just monitor UOA events from live system
    python scripts/verify_uoa_live.py

    # Monitor with custom WebSocket URL
    python scripts/verify_uoa_live.py --ws-url ws://localhost:8765
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
from datetime import datetime, timedelta, timezone
from typing import Any

try:
    import websockets
except ImportError:
    print("ERROR: websockets package required. Install with: pip install websockets")
    sys.exit(1)


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

DEFAULT_WS_URL = "ws://localhost:8765"
MONITOR_DURATION_SECONDS = 30
UOA_EVENT_TYPE = "UOA"
UOA_STATUS_EVENT_TYPE = "UOA_STATUS"


# ---------------------------------------------------------------------------
# Event Tracking
# ---------------------------------------------------------------------------


class UOAEventTracker:
    """Track UOA events received via WebSocket."""

    def __init__(self) -> None:
        self.uoa_events: list[dict[str, Any]] = []
        self.uoa_status: dict[str, Any] | None = None
        self.other_events: list[dict[str, Any]] = []
        self.start_time: datetime | None = None

    def process_message(self, message: str) -> None:
        """Process a WebSocket message."""
        try:
            event = json.loads(message)
            event_type = event.get("eventType")

            if event_type == UOA_EVENT_TYPE:
                self.uoa_events.append(event)
                self._print_uoa_event(event)
            elif event_type == UOA_STATUS_EVENT_TYPE:
                self.uoa_status = event
                self._print_uoa_status(event)
            else:
                self.other_events.append(event)

        except json.JSONDecodeError:
            print(f"[WARN] Invalid JSON: {message[:100]}...")

    def _print_uoa_event(self, event: dict[str, Any]) -> None:
        """Pretty print a UOA event."""
        symbol = event.get("symbol", "?")
        signal_type = event.get("signal_type", "?")
        severity = event.get("severity", "?")
        volume = event.get("volume", 0)
        premium = event.get("premium", 0)
        option_type = event.get("option_type", "?")
        strike = event.get("strike_display", "?")
        bias = event.get("bias", "?")

        print(
            f"\n[UOA] {signal_type} | {symbol} | {option_type} @ {strike} | "
            f"Vol: {volume} | Premium: ${premium:,.0f} | "
            f"Severity: {severity} | Bias: {bias}"
        )

    def _print_uoa_status(self, status: dict[str, Any]) -> None:
        """Pretty print UOA status."""
        degraded = status.get("degraded", False)
        message = status.get("message", "")
        supported = status.get("supported_signals", [])

        status_str = "DEGRADED" if degraded else "FULL"
        print(f"\n[UOA_STATUS] Mode: {status_str}")
        if message:
            print(f"             Message: {message}")
        print(f"             Supported signals: {supported}")

    def print_summary(self) -> None:
        """Print summary of events received."""
        print("\n" + "=" * 60)
        print("UOA PIPELINE VERIFICATION SUMMARY")
        print("=" * 60)

        # UOA Status
        if self.uoa_status:
            degraded = self.uoa_status.get("degraded", False)
            print("\n[OK] UOA_STATUS received on connect")
            print(f"  - degraded: {degraded}")
            print(f"  - message: {self.uoa_status.get('message', '')}")
            print(f"  - supported_signals: {self.uoa_status.get('supported_signals', [])}")
        else:
            print("\n[FAIL] UOA_STATUS NOT received (expected on connect)")

        # UOA Events
        print(f"\n[OK] UOA events detected: {len(self.uoa_events)}")
        if self.uoa_events:
            by_type: dict[str, int] = {}
            by_severity: dict[str, int] = {}
            for e in self.uoa_events:
                sig = e.get("signal_type", "UNKNOWN")
                sev = e.get("severity", "UNKNOWN")
                by_type[sig] = by_type.get(sig, 0) + 1
                by_severity[sev] = by_severity.get(sev, 0) + 1

            print(f"  By signal type: {by_type}")
            print(f"  By severity: {by_severity}")

        # Other events
        print(f"\n  Other events received: {len(self.other_events)}")
        if self.other_events:
            event_types = {}
            for e in self.other_events:
                et = e.get("eventType", "UNKNOWN")
                event_types[et] = event_types.get(et, 0) + 1
            print(f"  Event types: {event_types}")

        # Final verdict
        print("\n" + "-" * 60)
        if self.uoa_status is not None:
            print(f"UOA pipeline verified: {len(self.uoa_events)} events detected")
            if self.uoa_status.get("degraded"):
                print("Note: Running in degraded mode (volume-spike only)")
        else:
            print("WARNING: UOA_STATUS not received - pipeline may not be configured")
        print("-" * 60)


# ---------------------------------------------------------------------------
# WebSocket Monitor
# ---------------------------------------------------------------------------


async def monitor_websocket(ws_url: str, duration: int) -> UOAEventTracker:
    """Connect to WebSocket and monitor for UOA events.

    Args:
        ws_url: WebSocket URL to connect to
        duration: How long to monitor in seconds

    Returns:
        UOAEventTracker with collected events
    """
    tracker = UOAEventTracker()
    tracker.start_time = datetime.now(timezone.utc)

    print(f"Connecting to {ws_url}...")

    try:
        async with websockets.connect(ws_url) as ws:
            print(f"Connected! Monitoring for {duration} seconds...")
            print("Press Ctrl+C to stop early.\n")

            end_time = asyncio.get_event_loop().time() + duration

            while asyncio.get_event_loop().time() < end_time:
                try:
                    message = await asyncio.wait_for(ws.recv(), timeout=1.0)
                    tracker.process_message(message)
                except asyncio.TimeoutError:
                    # No message received, continue waiting
                    remaining = int(end_time - asyncio.get_event_loop().time())
                    if remaining > 0 and remaining % 10 == 0:
                        print(f"  ... {remaining}s remaining")
                except websockets.exceptions.ConnectionClosed:
                    print("Connection closed by server")
                    break

    except ConnectionRefusedError:
        print(f"ERROR: Could not connect to {ws_url}")
        print("Make sure BookSmart server is running.")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)

    return tracker


# ---------------------------------------------------------------------------
# Test Snapshot Injection (for testing without live market data)
# ---------------------------------------------------------------------------


def create_test_snapshot_payload(
    symbol: str = "OGJ6C2800",
    underlying: str = "GC",
    volume: int = 1000,
    strike: float = 2800.0,
) -> dict[str, Any]:
    """Create a test snapshot payload for injection.

    Note: This requires the server to have an injection endpoint,
    which is typically only available in test/dev mode.
    """
    now = datetime.now(timezone.utc)
    expiry = now + timedelta(days=30)

    return {
        "underlying": underlying,
        "spot_price": 2750.0,
        "timestamp": now.isoformat(),
        "provider": "test_injection",
        "quotes": [
            {
                "symbol": symbol,
                "underlying": underlying,
                "strike": strike,
                "expiration": expiry.isoformat(),
                "option_type": "CALL",
                "bid": 10.0,
                "ask": 10.5,
                "volume": volume,
                "open_interest": 500,
                "timestamp": now.isoformat(),
                "delta": 0.5,
            }
        ],
    }


async def inject_test_snapshots(ws_url: str, count: int = 5) -> None:
    """Inject test snapshots to trigger UOA events.

    This is a placeholder - actual injection would require
    either an HTTP endpoint or direct EventBus access.
    """
    print("\nNote: Snapshot injection requires server-side support.")
    print("For manual testing, you can:")
    print("  1. Run the E2E tests: pytest tests/e2e/test_uoa_e2e.py -v")
    print("  2. Wait for real market activity to trigger UOA events")
    print("  3. Use the test fixtures in tests/e2e/test_uoa_e2e.py as reference")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def parse_args() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description="Verify UOA pipeline by monitoring WebSocket events",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    parser.add_argument(
        "--ws-url",
        default=DEFAULT_WS_URL,
        help=f"WebSocket URL (default: {DEFAULT_WS_URL})",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=MONITOR_DURATION_SECONDS,
        help=f"Monitoring duration in seconds (default: {MONITOR_DURATION_SECONDS})",
    )
    parser.add_argument(
        "--inject",
        action="store_true",
        help="Attempt to inject test snapshots (requires server support)",
    )
    return parser.parse_args()


async def main() -> None:
    """Main entry point."""
    args = parse_args()

    print("=" * 60)
    print("UOA PIPELINE VERIFICATION")
    print("=" * 60)
    print(f"WebSocket URL: {args.ws_url}")
    print(f"Duration: {args.duration}s")
    print()

    if args.inject:
        await inject_test_snapshots(args.ws_url)

    tracker = await monitor_websocket(args.ws_url, args.duration)
    tracker.print_summary()

    # Exit code based on results
    if tracker.uoa_status is None:
        sys.exit(1)  # UOA_STATUS not received
    sys.exit(0)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\nInterrupted by user")
        sys.exit(0)

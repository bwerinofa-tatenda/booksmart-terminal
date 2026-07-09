#!/usr/bin/env python3
"""Multi-client WebSocket stress test.

Connects N clients simultaneously and collects events for a specified duration.
Reports total events, events per client, and any disconnects.

Usage:
    python scripts/stress_test_websocket.py --clients 20 --duration 300
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import sys
import time
from dataclasses import dataclass, field

import websockets
from websockets.asyncio.client import ClientConnection

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


@dataclass
class ClientStats:
    """Statistics for a single WebSocket client."""

    client_id: int
    events_received: int = 0
    disconnects: int = 0
    reconnects: int = 0
    first_event_time: float | None = None
    last_event_time: float | None = None
    errors: list[str] = field(default_factory=list)


@dataclass
class StressTestResult:
    """Aggregate results from stress test."""

    total_clients: int
    duration_seconds: float
    total_events: int
    events_per_second: float
    total_disconnects: int
    total_reconnects: int
    client_stats: list[ClientStats]
    connection_uptime_pct: float

    def print_report(self) -> None:
        """Print formatted test report."""
        print("\n" + "=" * 60)
        print("STRESS TEST RESULTS")
        print("=" * 60)
        print(f"Clients:            {self.total_clients}")
        print(f"Duration:           {self.duration_seconds:.1f}s")
        print(f"Total Events:       {self.total_events:,}")
        print(f"Events/second:      {self.events_per_second:.2f}")
        print(f"Disconnects:        {self.total_disconnects}")
        print(f"Reconnects:         {self.total_reconnects}")
        print(f"Connection Uptime:  {self.connection_uptime_pct:.1f}%")
        print("-" * 60)
        print("PER-CLIENT BREAKDOWN:")
        print(f"{'ID':>4} | {'Events':>8} | {'Disconnects':>11} | {'Errors':>6}")
        print("-" * 60)
        for stats in self.client_stats:
            print(
                f"{stats.client_id:>4} | {stats.events_received:>8,} | "
                f"{stats.disconnects:>11} | {len(stats.errors):>6}"
            )
        print("=" * 60)


class StressTestClient:
    """WebSocket client for stress testing with auto-reconnect."""

    def __init__(
        self,
        client_id: int,
        url: str,
        stats: ClientStats,
    ) -> None:
        self.client_id = client_id
        self.url = url
        self.stats = stats
        self._ws: ClientConnection | None = None
        self._running = False
        self._connected = False
        self._connection_start: float | None = None
        self._total_connected_time: float = 0.0

    async def run(self, duration: float) -> None:
        """Run the client for specified duration with auto-reconnect."""
        self._running = True
        end_time = time.monotonic() + duration

        while self._running and time.monotonic() < end_time:
            try:
                await self._connect_and_receive(end_time)
            except asyncio.CancelledError:
                break
            except Exception as e:
                self.stats.errors.append(str(e))
                logger.debug("Client %d error: %s", self.client_id, e)
                await asyncio.sleep(1.0)

        self._running = False
        await self._close()

    async def _connect_and_receive(self, end_time: float) -> None:
        """Connect and receive messages until disconnected or time expires."""
        try:
            self._ws = await asyncio.wait_for(
                websockets.connect(self.url),
                timeout=10.0,
            )
            self._connected = True
            self._connection_start = time.monotonic()

            if self.stats.disconnects > 0:
                self.stats.reconnects += 1
                logger.info("Client %d reconnected", self.client_id)

            while self._running and time.monotonic() < end_time:
                try:
                    message = await asyncio.wait_for(
                        self._ws.recv(),
                        timeout=1.0,
                    )
                    self._on_message(message)
                except asyncio.TimeoutError:
                    continue

        except websockets.exceptions.ConnectionClosed:
            self._on_disconnect()
        except Exception as e:
            self._on_disconnect()
            raise e
        finally:
            self._record_connection_time()

    def _on_message(self, message: str) -> None:
        """Handle received message."""
        try:
            json.loads(message)
            now = time.monotonic()
            if self.stats.first_event_time is None:
                self.stats.first_event_time = now
            self.stats.last_event_time = now
            self.stats.events_received += 1
        except json.JSONDecodeError:
            pass

    def _on_disconnect(self) -> None:
        """Handle disconnection."""
        self._connected = False
        self.stats.disconnects += 1
        self._record_connection_time()
        logger.debug("Client %d disconnected", self.client_id)

    def _record_connection_time(self) -> None:
        """Record time spent connected."""
        if self._connection_start is not None:
            self._total_connected_time += time.monotonic() - self._connection_start
            self._connection_start = None

    async def _close(self) -> None:
        """Close the WebSocket connection."""
        if self._ws is not None:
            try:
                await self._ws.close()
            except Exception:
                pass
            self._ws = None

    def get_uptime_pct(self, total_duration: float) -> float:
        """Calculate connection uptime percentage."""
        if total_duration <= 0:
            return 0.0
        return (self._total_connected_time / total_duration) * 100


async def run_stress_test(
    num_clients: int,
    duration: float,
    ws_url: str,
) -> StressTestResult:
    """Run stress test with N clients for specified duration.

    Args:
        num_clients: Number of concurrent WebSocket clients
        duration: Test duration in seconds
        ws_url: WebSocket server URL

    Returns:
        StressTestResult with aggregated metrics
    """
    logger.info(
        "Starting stress test: %d clients, %ds duration, URL: %s",
        num_clients,
        duration,
        ws_url,
    )

    client_stats = [ClientStats(client_id=i) for i in range(num_clients)]
    clients = [StressTestClient(i, ws_url, client_stats[i]) for i in range(num_clients)]

    start_time = time.monotonic()

    async with asyncio.TaskGroup() as tg:
        for client in clients:
            tg.create_task(client.run(duration))

    actual_duration = time.monotonic() - start_time

    total_events = sum(s.events_received for s in client_stats)
    total_disconnects = sum(s.disconnects for s in client_stats)
    total_reconnects = sum(s.reconnects for s in client_stats)

    uptime_pcts = [c.get_uptime_pct(actual_duration) for c in clients]
    avg_uptime = sum(uptime_pcts) / len(uptime_pcts) if uptime_pcts else 0.0

    return StressTestResult(
        total_clients=num_clients,
        duration_seconds=actual_duration,
        total_events=total_events,
        events_per_second=total_events / actual_duration if actual_duration > 0 else 0,
        total_disconnects=total_disconnects,
        total_reconnects=total_reconnects,
        client_stats=client_stats,
        connection_uptime_pct=avg_uptime,
    )


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Multi-client WebSocket stress test",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--clients",
        type=int,
        default=20,
        help="Number of concurrent WebSocket clients",
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=60,
        help="Test duration in seconds",
    )
    parser.add_argument(
        "--ws-url",
        type=str,
        default="ws://localhost:8765",
        help="WebSocket server URL",
    )
    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Enable verbose logging",
    )

    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    try:
        result = asyncio.run(
            run_stress_test(
                num_clients=args.clients,
                duration=args.duration,
                ws_url=args.ws_url,
            )
        )
        result.print_report()

        if result.total_events == 0:
            logger.error("No events received - is the backend running?")
            return 1

        return 0

    except KeyboardInterrupt:
        logger.info("Test interrupted by user")
        return 130
    except Exception as e:
        logger.exception("Stress test failed: %s", e)
        return 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""WebSocket reconnection test.

Verifies that the WebSocket client can reconnect after backend restart
and resume receiving events within the expected timeframe.

Usage:
    python scripts/test_reconnection.py
    python scripts/test_reconnection.py --auto-restart  # Uses subprocess to restart backend
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import signal
import subprocess
import sys
import time
from dataclasses import dataclass
from typing import Any

import websockets
from websockets.asyncio.client import ClientConnection

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)

BASE_DELAY_MS = 1000
MAX_DELAY_MS = 30000
MAX_RECONNECT_TIME_SEC = 10


@dataclass
class ReconnectionResult:
    """Result of reconnection test."""

    initial_connection_ok: bool
    events_before_restart: int
    disconnect_detected: bool
    reconnect_time_sec: float | None
    reconnect_within_limit: bool
    events_after_reconnect: int
    events_resumed: bool

    def print_report(self) -> None:
        """Print formatted test report."""
        print("\n" + "=" * 60)
        print("RECONNECTION TEST RESULTS")
        print("=" * 60)
        print(f"Initial Connection:     {'PASS' if self.initial_connection_ok else 'FAIL'}")
        print(f"Events Before Restart:  {self.events_before_restart}")
        print(f"Disconnect Detected:    {'YES' if self.disconnect_detected else 'NO'}")
        if self.reconnect_time_sec is not None:
            print(f"Reconnection Time:      {self.reconnect_time_sec:.2f}s")
        else:
            print("Reconnection Time:      N/A (did not reconnect)")
        print(f"Reconnect Within 10s:   {'PASS' if self.reconnect_within_limit else 'FAIL'}")
        print(f"Events After Reconnect: {self.events_after_reconnect}")
        print(f"Events Resumed:         {'PASS' if self.events_resumed else 'FAIL'}")
        print("=" * 60)

        all_passed = (
            self.initial_connection_ok
            and self.disconnect_detected
            and self.reconnect_within_limit
            and self.events_resumed
        )
        print(f"\nOVERALL: {'PASS' if all_passed else 'FAIL'}")


class ReconnectingClient:
    """WebSocket client with exponential backoff reconnection."""

    def __init__(self, url: str) -> None:
        self.url = url
        self._ws: ClientConnection | None = None
        self._events: list[dict[str, Any]] = []
        self._receive_task: asyncio.Task[None] | None = None
        self._reconnect_task: asyncio.Task[None] | None = None
        self._connected = asyncio.Event()
        self._disconnected = asyncio.Event()
        self._reconnect_attempts = 0
        self._running = False
        self._disconnect_time: float | None = None
        self._reconnect_time: float | None = None

    async def start(self) -> None:
        """Start the client with auto-reconnect."""
        self._running = True
        self._reconnect_task = asyncio.create_task(self._connection_loop())
        await self._connected.wait()

    async def _connection_loop(self) -> None:
        """Main connection loop with exponential backoff."""
        while self._running:
            try:
                await self._connect()
                self._reconnect_attempts = 0
                self._connected.set()
                self._disconnected.clear()

                if self._disconnect_time is not None:
                    self._reconnect_time = time.monotonic() - self._disconnect_time
                    logger.info("Reconnected in %.2fs", self._reconnect_time)

                await self._receive_loop()

            except websockets.exceptions.ConnectionClosed:
                self._on_disconnect()
            except (OSError, ConnectionRefusedError):
                self._on_disconnect()
            except asyncio.CancelledError:
                break

            if self._running:
                delay = self._calculate_backoff()
                logger.info(
                    "Reconnecting in %.1fs (attempt %d)",
                    delay / 1000,
                    self._reconnect_attempts + 1,
                )
                await asyncio.sleep(delay / 1000)
                self._reconnect_attempts += 1

    async def _connect(self) -> None:
        """Establish WebSocket connection."""
        self._ws = await asyncio.wait_for(
            websockets.connect(self.url),
            timeout=10.0,
        )
        logger.info("Connected to %s", self.url)

    async def _receive_loop(self) -> None:
        """Receive messages until disconnected."""
        if self._ws is None:
            return
        async for message in self._ws:
            try:
                event = json.loads(message)
                self._events.append(event)
            except json.JSONDecodeError:
                pass

    def _on_disconnect(self) -> None:
        """Handle disconnection."""
        if self._connected.is_set():
            self._disconnect_time = time.monotonic()
            self._connected.clear()
            self._disconnected.set()
            logger.info("Disconnected from server")

    def _calculate_backoff(self) -> float:
        """Calculate backoff delay in milliseconds."""
        delay = min(MAX_DELAY_MS, BASE_DELAY_MS * (2**self._reconnect_attempts))
        jitter = hash(time.monotonic()) % 1000
        return delay + jitter

    async def wait_for_disconnect(self, timeout: float = 60.0) -> bool:
        """Wait for disconnection event."""
        try:
            await asyncio.wait_for(self._disconnected.wait(), timeout=timeout)
            return True
        except asyncio.TimeoutError:
            return False

    async def wait_for_reconnect(self, timeout: float = 10.0) -> bool:
        """Wait for reconnection after disconnect."""
        try:
            await asyncio.wait_for(self._connected.wait(), timeout=timeout)
            return True
        except asyncio.TimeoutError:
            return False

    async def stop(self) -> None:
        """Stop the client."""
        self._running = False
        if self._reconnect_task is not None:
            self._reconnect_task.cancel()
            try:
                await self._reconnect_task
            except asyncio.CancelledError:
                pass
        if self._ws is not None:
            try:
                await self._ws.close()
            except Exception:
                pass

    @property
    def is_connected(self) -> bool:
        """Check if connected."""
        return self._connected.is_set()

    @property
    def events(self) -> list[dict[str, Any]]:
        """Get all received events."""
        return self._events.copy()

    @property
    def reconnect_time_sec(self) -> float | None:
        """Get time taken to reconnect in seconds."""
        return self._reconnect_time

    def clear_events(self) -> None:
        """Clear collected events."""
        self._events.clear()


async def find_backend_process() -> int | None:
    """Find the PID of the running backend process."""
    try:
        if sys.platform == "win32":
            result = subprocess.run(
                ["netstat", "-ano"],
                capture_output=True,
                text=True,
            )
            for line in result.stdout.splitlines():
                if ":8765" in line and "LISTENING" in line:
                    parts = line.split()
                    if parts:
                        return int(parts[-1])
        else:
            result = subprocess.run(
                ["lsof", "-i", ":8765", "-t"],
                capture_output=True,
                text=True,
            )
            if result.stdout.strip():
                return int(result.stdout.strip().split()[0])
    except Exception as e:
        logger.debug("Could not find backend process: %s", e)
    return None


async def kill_backend_process(pid: int) -> bool:
    """Kill the backend process."""
    try:
        if sys.platform == "win32":
            subprocess.run(["taskkill", "/F", "/PID", str(pid)], check=True)
        else:
            import os

            os.kill(pid, signal.SIGTERM)
        logger.info("Killed backend process (PID %d)", pid)
        return True
    except Exception as e:
        logger.error("Failed to kill backend: %s", e)
        return False


async def start_backend_process() -> subprocess.Popen[str] | None:
    """Start the backend process."""
    import os as _os

    try:
        env = _os.environ.copy()
        env.setdefault("FEED_MODE", "synthetic")
        env.setdefault("OPTIONS_OIC_EMAIL", "test@test.com")
        env.setdefault("OPTIONS_OIC_PASSWORD", "test")

        proc = subprocess.Popen(
            [sys.executable, "-m", "booksmart"],
            cwd=".",
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
        )
        logger.info("Started backend process (PID %d)", proc.pid)
        await asyncio.sleep(5.0)
        return proc
    except Exception as e:
        logger.error("Failed to start backend: %s", e)
        return None


async def run_reconnection_test(
    ws_url: str,
    auto_restart: bool = False,
) -> ReconnectionResult:
    """Run the reconnection test.

    Args:
        ws_url: WebSocket server URL
        auto_restart: If True, automatically kill and restart backend

    Returns:
        ReconnectionResult with test metrics
    """
    client = ReconnectingClient(ws_url)
    backend_proc: subprocess.Popen[str] | None = None

    try:
        logger.info("Phase 1: Establishing initial connection...")
        try:
            await asyncio.wait_for(client.start(), timeout=10.0)
        except asyncio.TimeoutError:
            logger.error("Failed to establish initial connection")
            return ReconnectionResult(
                initial_connection_ok=False,
                events_before_restart=0,
                disconnect_detected=False,
                reconnect_time_sec=None,
                reconnect_within_limit=False,
                events_after_reconnect=0,
                events_resumed=False,
            )

        logger.info("Phase 2: Collecting events for 5 seconds...")
        await asyncio.sleep(5.0)
        events_before = len(client.events)
        logger.info("Received %d events before restart", events_before)

        logger.info("Phase 3: Triggering backend restart...")
        if auto_restart:
            pid = await find_backend_process()
            if pid:
                await kill_backend_process(pid)
            else:
                logger.warning("Could not find backend process - waiting for manual restart")
                auto_restart = False

        if not auto_restart:
            print("\n" + "=" * 60)
            print("ACTION REQUIRED: Restart the backend now")
            print("Press Enter after restarting, or Ctrl+C to abort")
            print("=" * 60)
            await asyncio.get_event_loop().run_in_executor(None, input)

        logger.info("Phase 4: Waiting for disconnect detection...")
        disconnect_detected = await client.wait_for_disconnect(timeout=30.0)

        if not disconnect_detected:
            logger.warning("Disconnect was not detected")

        if auto_restart:
            logger.info("Starting backend process...")
            backend_proc = await start_backend_process()

        logger.info("Phase 5: Waiting for reconnection (max %ds)...", MAX_RECONNECT_TIME_SEC)
        client.clear_events()
        reconnect_start = time.monotonic()
        reconnected = await client.wait_for_reconnect(timeout=MAX_RECONNECT_TIME_SEC)
        reconnect_time = time.monotonic() - reconnect_start if reconnected else None

        if not reconnected:
            logger.error("Failed to reconnect within %ds", MAX_RECONNECT_TIME_SEC)
            return ReconnectionResult(
                initial_connection_ok=True,
                events_before_restart=events_before,
                disconnect_detected=disconnect_detected,
                reconnect_time_sec=None,
                reconnect_within_limit=False,
                events_after_reconnect=0,
                events_resumed=False,
            )

        logger.info("Phase 6: Verifying events resume after reconnect...")
        await asyncio.sleep(5.0)
        events_after = len(client.events)
        logger.info("Received %d events after reconnect", events_after)

        return ReconnectionResult(
            initial_connection_ok=True,
            events_before_restart=events_before,
            disconnect_detected=disconnect_detected,
            reconnect_time_sec=reconnect_time,
            reconnect_within_limit=reconnect_time is not None
            and reconnect_time <= MAX_RECONNECT_TIME_SEC,
            events_after_reconnect=events_after,
            events_resumed=events_after > 0,
        )

    finally:
        await client.stop()
        if backend_proc is not None:
            backend_proc.terminate()


def main() -> int:
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="WebSocket reconnection test",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument(
        "--ws-url",
        type=str,
        default="ws://localhost:8765",
        help="WebSocket server URL",
    )
    parser.add_argument(
        "--auto-restart",
        action="store_true",
        help="Automatically kill and restart backend (requires backend to be running)",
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
            run_reconnection_test(
                ws_url=args.ws_url,
                auto_restart=args.auto_restart,
            )
        )
        result.print_report()

        all_passed = (
            result.initial_connection_ok
            and result.disconnect_detected
            and result.reconnect_within_limit
            and result.events_resumed
        )
        return 0 if all_passed else 1

    except KeyboardInterrupt:
        logger.info("Test interrupted by user")
        return 130
    except Exception as e:
        logger.exception("Reconnection test failed: %s", e)
        return 1


if __name__ == "__main__":
    sys.exit(main())

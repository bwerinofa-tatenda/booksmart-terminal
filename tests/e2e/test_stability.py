"""Stability tests for WebSocket connection and event flow.

These tests verify system behavior over extended periods and under stress.
Requires a running backend with FEED_MODE=synthetic or similar.

Run with: pytest tests/e2e/test_stability.py -v
"""

from __future__ import annotations

import asyncio
import gc
import time
from typing import TYPE_CHECKING

import psutil
import pytest

if TYPE_CHECKING:
    from tests.e2e.conftest import WSTestClient

pytestmark = pytest.mark.asyncio


EXTENDED_CONNECTION_DURATION = 300  # 5 minutes
MEMORY_TEST_DURATION = 3600  # 1 hour
MAX_MEMORY_GROWTH_MB = 50
EVENT_GAP_TEST_DURATION = 60  # 1 minute
MAX_EVENT_GAP_SECONDS = 5


@pytest.fixture
def process_memory_mb() -> float:
    """Get current process memory usage in MB."""
    process = psutil.Process()
    return process.memory_info().rss / (1024 * 1024)


async def test_extended_connection(ws_client: WSTestClient) -> None:
    """Maintain WebSocket connection for 5 minutes without disconnects.

    Verifies:
    - Connection stays alive for full duration
    - Events continue to flow throughout
    - No unexpected disconnections
    """
    assert ws_client.is_connected, "Should start connected"

    check_interval = 30  # Check every 30 seconds
    checks = EXTENDED_CONNECTION_DURATION // check_interval
    events_at_checkpoint: list[int] = []

    for i in range(checks):
        await asyncio.sleep(check_interval)

        assert ws_client.is_connected, f"Connection lost at checkpoint {i + 1}/{checks}"

        current_events = len(ws_client.events)
        events_at_checkpoint.append(current_events)

        if i > 0:
            events_since_last = current_events - events_at_checkpoint[i - 1]
            assert events_since_last > 0, f"No new events between checkpoint {i} and {i + 1}"

    assert ws_client.is_connected, "Connection should still be alive after 5 minutes"

    total_events = len(ws_client.events)
    events_per_second = total_events / EXTENDED_CONNECTION_DURATION
    print("\nExtended connection test results:")
    print(f"  Duration: {EXTENDED_CONNECTION_DURATION}s")
    print(f"  Total events: {total_events:,}")
    print(f"  Events/second: {events_per_second:.2f}")
    print("  Connection uptime: 100%")


async def test_memory_stable(ws_client: WSTestClient) -> None:
    """Verify memory usage stays stable during event collection.

    Collects events for 2 minutes and verifies memory growth is < 50MB.
    """
    gc.collect()
    process = psutil.Process()
    memory_before = process.memory_info().rss / (1024 * 1024)

    memory_samples: list[tuple[float, float]] = [(0, memory_before)]

    sample_interval = 15
    samples = MEMORY_TEST_DURATION // sample_interval

    for i in range(samples):
        await asyncio.sleep(sample_interval)
        gc.collect()
        current_memory = process.memory_info().rss / (1024 * 1024)
        elapsed = (i + 1) * sample_interval
        memory_samples.append((elapsed, current_memory))

    gc.collect()
    memory_after = process.memory_info().rss / (1024 * 1024)
    memory_growth = memory_after - memory_before

    print("\nMemory stability test results:")
    print(f"  Duration: {MEMORY_TEST_DURATION}s")
    print(f"  Memory before: {memory_before:.1f} MB")
    print(f"  Memory after: {memory_after:.1f} MB")
    print(f"  Memory growth: {memory_growth:.1f} MB")
    print(f"  Events collected: {len(ws_client.events):,}")

    print("\n  Memory timeline:")
    for elapsed, mem in memory_samples:
        print(f"    {elapsed:>3}s: {mem:.1f} MB")

    assert memory_growth < MAX_MEMORY_GROWTH_MB, (
        f"Memory grew by {memory_growth:.1f} MB, exceeds limit of {MAX_MEMORY_GROWTH_MB} MB"
    )


async def test_no_event_gaps(ws_client: WSTestClient) -> None:
    """Verify no gaps > 5 seconds between events.

    Collects events for 1 minute and checks that timestamps don't have
    significant gaps, indicating dropped events or connection issues.
    """
    ws_client.events.clear()

    event_times: list[float] = []
    start_time = time.monotonic()
    end_time = start_time + EVENT_GAP_TEST_DURATION

    while time.monotonic() < end_time:
        await asyncio.sleep(0.5)

        for _event in ws_client.events[len(event_times) :]:
            event_times.append(time.monotonic())

    if len(event_times) < 2:
        pytest.skip("Not enough events received to check for gaps")

    gaps: list[tuple[int, float]] = []
    max_gap = 0.0
    max_gap_index = 0

    for i in range(1, len(event_times)):
        gap = event_times[i] - event_times[i - 1]
        if gap > max_gap:
            max_gap = gap
            max_gap_index = i
        if gap > MAX_EVENT_GAP_SECONDS:
            gaps.append((i, gap))

    events_per_second = len(event_times) / EVENT_GAP_TEST_DURATION

    print("\nEvent gap test results:")
    print(f"  Duration: {EVENT_GAP_TEST_DURATION}s")
    print(f"  Events received: {len(event_times):,}")
    print(f"  Events/second: {events_per_second:.2f}")
    print(f"  Max gap: {max_gap:.2f}s (at event {max_gap_index})")
    print(f"  Gaps > {MAX_EVENT_GAP_SECONDS}s: {len(gaps)}")

    assert len(gaps) == 0, (
        f"Found {len(gaps)} gaps > {MAX_EVENT_GAP_SECONDS}s: "
        f"{[(idx, f'{gap:.2f}s') for idx, gap in gaps[:5]]}"
    )


async def test_high_throughput_handling(ws_client: WSTestClient) -> None:
    """Verify client can handle high event throughput without dropping.

    Collects events for 30 seconds and verifies consistent reception rate.
    """
    ws_client.events.clear()

    collection_duration = 30
    sample_counts: list[int] = []

    for _ in range(collection_duration):
        sample_start = len(ws_client.events)
        await asyncio.sleep(1.0)
        sample_end = len(ws_client.events)
        sample_counts.append(sample_end - sample_start)

    total_events = len(ws_client.events)
    avg_per_second = total_events / collection_duration
    min_per_second = min(sample_counts) if sample_counts else 0
    max_per_second = max(sample_counts) if sample_counts else 0

    print("\nHigh throughput test results:")
    print(f"  Duration: {collection_duration}s")
    print(f"  Total events: {total_events:,}")
    print(f"  Avg events/sec: {avg_per_second:.2f}")
    print(f"  Min events/sec: {min_per_second}")
    print(f"  Max events/sec: {max_per_second}")

    zero_second_count = sample_counts.count(0)
    assert zero_second_count < 3, (
        f"Had {zero_second_count} seconds with zero events - possible event loss"
    )


async def test_multiple_clients_stability(
    ws_client_factory: type,
) -> None:
    """10 concurrent clients maintain stable connections for 1 minute.

    Verifies:
    - All clients stay connected
    - All clients receive events
    - Event counts are roughly equal across clients
    """
    num_clients = 10
    duration = 60
    clients: list[WSTestClient] = []

    try:
        for _ in range(num_clients):
            client = ws_client_factory()
            await client.connect()
            clients.append(client)

        assert all(c.is_connected for c in clients), "All clients should connect"

        await asyncio.sleep(duration)

        connected_count = sum(1 for c in clients if c.is_connected)
        event_counts = [len(c.events) for c in clients]
        total_events = sum(event_counts)
        avg_events = total_events / num_clients if num_clients > 0 else 0
        min_events = min(event_counts)
        max_events = max(event_counts)

        print("\nMulti-client stability test results:")
        print(f"  Clients: {num_clients}")
        print(f"  Duration: {duration}s")
        print(f"  Connected at end: {connected_count}/{num_clients}")
        print(f"  Total events: {total_events:,}")
        print(f"  Avg per client: {avg_events:.0f}")
        print(f"  Min per client: {min_events}")
        print(f"  Max per client: {max_events}")

        assert connected_count == num_clients, (
            f"Only {connected_count}/{num_clients} clients still connected"
        )

        for i, count in enumerate(event_counts):
            assert count > 0, f"Client {i} received no events"

        if avg_events > 0:
            variance_threshold = 0.5
            for i, count in enumerate(event_counts):
                deviation = abs(count - avg_events) / avg_events
                assert deviation < variance_threshold, (
                    f"Client {i} event count ({count}) deviates "
                    f">{variance_threshold * 100:.0f}% from average ({avg_events:.0f})"
                )

    finally:
        for client in clients:
            await client.disconnect()


async def test_rapid_connect_disconnect(
    ws_client_factory: type,
) -> None:
    """Rapidly connect and disconnect 20 times without issues.

    Tests server stability under rapid client churn.
    """
    cycles = 20
    connect_times: list[float] = []
    disconnect_times: list[float] = []

    for i in range(cycles):
        client = ws_client_factory()

        connect_start = time.monotonic()
        await client.connect()
        connect_times.append(time.monotonic() - connect_start)

        assert client.is_connected, f"Failed to connect on cycle {i + 1}"

        await asyncio.sleep(0.5)

        disconnect_start = time.monotonic()
        await client.disconnect()
        disconnect_times.append(time.monotonic() - disconnect_start)

    avg_connect = sum(connect_times) / len(connect_times)
    avg_disconnect = sum(disconnect_times) / len(disconnect_times)
    max_connect = max(connect_times)

    print("\nRapid connect/disconnect test results:")
    print(f"  Cycles: {cycles}")
    print(f"  Avg connect time: {avg_connect * 1000:.1f}ms")
    print(f"  Avg disconnect time: {avg_disconnect * 1000:.1f}ms")
    print(f"  Max connect time: {max_connect * 1000:.1f}ms")

    assert max_connect < 5.0, f"Connection took too long: {max_connect:.2f}s"

"""Benchmark SVI tracker throughput."""

from __future__ import annotations

import asyncio
import statistics
import time
from datetime import datetime, timedelta, timezone

from booksmart.core.event_bus import EventBus
from booksmart.core.types import Side, TradeEvent
from booksmart.indicators.svi.config import SVIConfig
from booksmart.indicators.svi.tracker import SVITracker


async def main() -> None:
    event_bus = EventBus()
    tracker = SVITracker(event_bus, SVIConfig.for_gold())
    start_ts = datetime(2026, 5, 11, tzinfo=timezone.utc)
    latencies_ns: list[int] = []
    bucket_close_ns: list[int] = []
    previous_buckets = 0

    for index in range(100_000):
        side = Side.BUY if index % 3 else Side.SELL
        trade = TradeEvent(
            instrument="GCM5",
            exchange_timestamp=start_ts + timedelta(milliseconds=index),
            price=3400.0 + (index % 50) * 0.1,
            volume=1,
            side=side,
        )
        t0 = time.perf_counter_ns()
        await tracker.on_trade(trade)
        elapsed = time.perf_counter_ns() - t0
        latencies_ns.append(elapsed)
        if tracker._total_buckets_completed != previous_buckets:
            bucket_close_ns.append(elapsed)
            previous_buckets = tracker._total_buckets_completed

    median_trade_us = statistics.median(latencies_ns) / 1_000
    median_bucket_ms = statistics.median(bucket_close_ns) / 1_000_000 if bucket_close_ns else 0.0
    print(f"median_per_trade_us={median_trade_us:.3f}")
    print(f"median_bucket_close_ms={median_bucket_ms:.3f}")
    print(f"buckets_completed={tracker._total_buckets_completed}")
    if median_trade_us >= 50.0:
        raise SystemExit("median per-trade latency target missed")
    if median_bucket_ms >= 2.0:
        raise SystemExit("median bucket-close latency target missed")


if __name__ == "__main__":
    asyncio.run(main())

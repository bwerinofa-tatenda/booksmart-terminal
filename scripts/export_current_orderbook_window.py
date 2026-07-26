import argparse
import asyncio
import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")
sys.path.insert(0, str(ROOT / "src"))

from booksmart.core.active_instrument import ActiveInstrumentProvider  # noqa: E402
from booksmart.core.types import (  # noqa: E402
    BBOEvent,
    OrderBookEvent,
    OrderBookSnapshot,
    TradeEvent,
)
from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig  # noqa: E402
from booksmart.feeds.rithmic.order_book import OrderBook  # noqa: E402

_MBP_SNAPSHOT_IMAGE = 3
_MBP_SOLO = 7
_SETTLED_MBP_UPDATE_TYPES = {_MBP_SNAPSHOT_IMAGE, _MBP_SOLO}
_DEFAULT_BUCKET_SIZE_DOLLARS = 2.0


def _resolve_instrument() -> str:
    provider = ActiveInstrumentProvider.from_env()
    return provider.get_active_instrument()


def _get_price_reference(order_book: OrderBook, last_trade: TradeEvent | None) -> tuple[float | None, str]:
    depth = order_book.get_depth(n_levels=1)
    bids = depth.get("bids", [])
    asks = depth.get("asks", [])
    bbo = order_book.get_bbo()

    if bbo and bbo.bid > 0 and bbo.ask > 0:
        return (bbo.bid + bbo.ask) / 2.0, "bbo_mid"
    if last_trade and last_trade.price > 0:
        return last_trade.price, "last_trade"
    if bids and asks:
        return (bids[0].price + asks[0].price) / 2.0, "book_mid"
    if bids:
        return bids[0].price, "best_bid"
    if asks:
        return asks[0].price, "best_ask"
    return None, "unavailable"


def _bucket_levels_to_dollar(
    levels: list,
    bucket_size: float = _DEFAULT_BUCKET_SIZE_DOLLARS,
) -> list[dict[str, float | int]]:
    buckets: dict[float, int] = {}
    for level in levels:
        bucket_price = float(math.floor(level.price / bucket_size) * bucket_size)
        buckets[bucket_price] = buckets.get(bucket_price, 0) + int(level.total_size)
    return [{"price": price, "size": size} for price, size in sorted(buckets.items())]


def _append_history_entry(history_path: Path, instrument: str, orders: list[dict[str, float | int]]) -> None:
    history_path.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "instrument": instrument,
        "orders": orders,
    }
    with history_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry) + "\n")


def _aggregate_recent_history(
    history_path: Path,
    instrument: str,
    lookback_hours: float,
    bucket_size: float = _DEFAULT_BUCKET_SIZE_DOLLARS,
) -> tuple[list[dict[str, float | int]], int]:
    if lookback_hours <= 0:
        return [], 0

    if not history_path.exists():
        return [], 0

    cutoff = datetime.now(timezone.utc) - timedelta(hours=lookback_hours)
    bucket_totals: dict[float, int] = {}
    rows_used = 0

    with history_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            raw = line.strip()
            if not raw:
                continue

            try:
                payload = json.loads(raw)
            except json.JSONDecodeError:
                continue

            if payload.get("instrument") != instrument:
                continue

            timestamp_raw = payload.get("timestamp")
            if not isinstance(timestamp_raw, str):
                continue
            try:
                ts = datetime.fromisoformat(timestamp_raw)
            except ValueError:
                continue
            if ts.tzinfo is None:
                ts = ts.replace(tzinfo=timezone.utc)

            if ts < cutoff:
                continue

            orders = payload.get("orders")
            if not isinstance(orders, list):
                continue

            for order in orders:
                if not isinstance(order, dict):
                    continue
                price = order.get("price")
                size = order.get("size")
                if not isinstance(price, (int, float)) or not isinstance(size, (int, float)):
                    continue

                bucket_price = float(math.floor(float(price) / bucket_size) * bucket_size)
                bucket_totals[bucket_price] = bucket_totals.get(bucket_price, 0) + int(size)

            rows_used += 1

    aggregated = [{"price": price, "size": size} for price, size in sorted(bucket_totals.items())]
    return aggregated, rows_used


def _build_snapshot(
    instrument: str,
    window: float,
    bucket_size: float,
    order_book: OrderBook,
    last_trade: TradeEvent | None,
    event_counts: dict[str, int],
    provider_status: dict,
    mbp_update_type: int,
) -> dict:
    depth = order_book.get_depth(n_levels=2000)
    reference_price, reference_source = _get_price_reference(order_book, last_trade)
    if reference_price is None:
        raise RuntimeError("No live price reference available")

    lower_bound = reference_price - window
    upper_bound = reference_price + window
    bids = [level for level in depth.get("bids", []) if lower_bound <= level.price <= upper_bound]
    asks = [level for level in depth.get("asks", []) if lower_bound <= level.price <= upper_bound]
    bucketed_orders = _bucket_levels_to_dollar([*bids, *asks], bucket_size=bucket_size)

    return {
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "instrument": instrument,
        "mbp_update_type": mbp_update_type,
        "is_settled_mbp": mbp_update_type in _SETTLED_MBP_UPDATE_TYPES,
        "price_reference": {
            "source": reference_source,
            "value": reference_price,
            "last_trade": last_trade.price if last_trade else None,
        },
        "window": {
            "dollars": window,
            "lower_bound": lower_bound,
            "upper_bound": upper_bound,
        },
        "orders": bucketed_orders,
        "depth_counts": {
            "bids": len(bids),
            "asks": len(asks),
            "bucketed_orders": len(bucketed_orders),
        },
        "stats": {
            "event_counts": event_counts,
            "visible_level_count": order_book.level_count(),
            "tracked_order_count": order_book.order_count(),
            "provider_status": provider_status,
        },
    }


def _is_snapshot_complete(snapshot: dict, min_buckets: int) -> bool:
    counts = snapshot["depth_counts"]
    return counts["bids"] > 0 and counts["asks"] > 0 and counts["bucketed_orders"] >= min_buckets


async def _collect_snapshot(
    window: float,
    timeout_seconds: float,
    min_buckets: int,
    bucket_size: float,
) -> dict:
    instrument = _resolve_instrument()
    order_book = OrderBook()
    feed = NatsFeed(NatsFeedConfig(), order_book=order_book)
    last_trade: TradeEvent | None = None
    event_counts = {"trade": 0, "bbo": 0, "mbo": 0, "mbp": 0}
    last_snapshot: dict | None = None
    ready_unsettled_snapshot: dict | None = None
    last_mbp_update_type = 0

    await feed.connect()
    await feed.subscribe([instrument])

    try:
        try:
            async with asyncio.timeout(timeout_seconds):
                async for event in feed.stream():
                    if isinstance(event, TradeEvent):
                        last_trade = event
                        event_counts["trade"] += 1
                    elif isinstance(event, BBOEvent):
                        order_book.update_bbo(event)
                        event_counts["bbo"] += 1
                    elif isinstance(event, OrderBookEvent):
                        order_book.process_mbo_event(event)
                        event_counts["mbo"] += 1
                    elif isinstance(event, OrderBookSnapshot):
                        order_book.replace_mbp_levels(
                            event.bids,
                            event.asks,
                            update_type=event.update_type,
                        )
                        event_counts["mbp"] += 1
                        last_mbp_update_type = event.update_type

                    reference_price, _ = _get_price_reference(order_book, last_trade)
                    if reference_price is None:
                        continue

                    snapshot = _build_snapshot(
                        instrument=instrument,
                        window=window,
                        bucket_size=bucket_size,
                        order_book=order_book,
                        last_trade=last_trade,
                        event_counts=event_counts.copy(),
                        provider_status=feed.get_status(),
                        mbp_update_type=last_mbp_update_type,
                    )
                    last_snapshot = snapshot

                    if not _is_snapshot_complete(snapshot, min_buckets=min_buckets):
                        continue

                    if snapshot["is_settled_mbp"]:
                        return snapshot

                    ready_unsettled_snapshot = snapshot
        except TimeoutError:
            pass

        if ready_unsettled_snapshot is not None:
            return ready_unsettled_snapshot

        if last_snapshot is not None:
            counts = last_snapshot["depth_counts"]
            raise RuntimeError(
                "Timed out before receiving complete MBP window depth "
                f"for {instrument}. Required both sides and >= {min_buckets} buckets. "
                f"Latest counts: bids={counts['bids']}, asks={counts['asks']}, "
                f"bucketed_orders={counts['bucketed_orders']}. Event counts: {event_counts}"
            )

        raise RuntimeError(
            "Timed out before receiving usable depth data "
            f"for {instrument}. Event counts: {event_counts}"
        )
    finally:
        await feed.unsubscribe([instrument])
        await feed.disconnect()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--window", type=float, default=100.0)
    parser.add_argument("--timeout", type=float, default=15.0)
    parser.add_argument("--min-buckets", type=int, default=5)
    parser.add_argument("--bucket-size", type=float, default=_DEFAULT_BUCKET_SIZE_DOLLARS)
    parser.add_argument("--history-hours", type=float, default=12.0)
    parser.add_argument(
        "--history-file",
        type=Path,
        default=ROOT / "docs" / "current_orderbook_window.history.jsonl",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=ROOT / "docs" / "current_orderbook_window.json",
    )
    args = parser.parse_args()

    if args.min_buckets < 1:
        raise ValueError("--min-buckets must be >= 1")
    if args.bucket_size <= 0:
        raise ValueError("--bucket-size must be > 0")
    if args.history_hours < 0:
        raise ValueError("--history-hours must be >= 0")

    snapshot = asyncio.run(
        _collect_snapshot(
            window=args.window,
            timeout_seconds=args.timeout,
            min_buckets=args.min_buckets,
            bucket_size=args.bucket_size,
        )
    )
    current_orders = snapshot["orders"]
    instrument = snapshot["instrument"]

    history_path = args.history_file.resolve()
    _append_history_entry(history_path, instrument=instrument, orders=current_orders)
    orders, history_rows = _aggregate_recent_history(
        history_path,
        instrument=instrument,
        lookback_hours=args.history_hours,
        bucket_size=args.bucket_size,
    )
    if not orders:
        orders = current_orders

    output_path = args.output.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(orders, indent=2), encoding="utf-8")

    print(
        json.dumps(
            {
                "output": str(output_path),
                "bucketed_orders": len(orders),
                "history_hours": args.history_hours,
                "history_rows_used": history_rows,
                "history_file": str(history_path),
                "bids_in_window": snapshot["depth_counts"]["bids"],
                "asks_in_window": snapshot["depth_counts"]["asks"],
                "is_settled_mbp": snapshot["is_settled_mbp"],
                "mbp_update_type": snapshot["mbp_update_type"],
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

from datetime import datetime, timedelta, timezone

from booksmart.core.types import Side, TradeEvent
from booksmart.indicators.large_trades import LargeTradeConfig, LargeTradeTracker

_BASE = datetime(2026, 5, 15, 9, 0, tzinfo=timezone.utc)


def _trade(
    volume: int,
    *,
    offset_seconds: float = 0.0,
    side: Side = Side.BUY,
    price: float = 3350.5,
    trade_id: str = "t",
) -> TradeEvent:
    return TradeEvent(
        instrument="GCM6",
        exchange_timestamp=_BASE + timedelta(seconds=offset_seconds),
        price=price,
        volume=volume,
        side=side,
        trade_id=trade_id,
    )


def test_large_print_in_clustered_meta_order_carries_volume_and_hhi():
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20))

    # Same-side, same-price prints inside the burst timeout build one meta-order.
    for i in range(5):
        assert (
            tracker.on_trade(
                _trade(10, offset_seconds=i * 1.0, trade_id=f"pre{i}")
            )
            is None
        )

    # The qualifying large print is part of that same open burst.
    alert = tracker.on_trade(_trade(30, offset_seconds=5.0, trade_id="big"))

    assert alert is not None
    assert alert.trade_volume == 30
    # Meta-order volume aggregates the whole same-side burst, including the big print.
    assert alert.meta_order_volume == 5 * 10 + 30
    assert alert.meta_order_volume > alert.trade_volume
    assert alert.meta_order_prints == 6
    assert alert.meta_order_duration_seconds == 5.0
    # A single dominant burst concentrates the HHI near 1.0.
    assert 0.0 < alert.meta_order_concentration <= 1.0
    assert alert.meta_order_concentration > 0.5


def test_large_print_among_diffuse_crowd_has_lower_hhi():
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20))

    # Many independent same-side bursts separated by timeouts -> diffuse crowd.
    offset = 0.0
    for i in range(6):
        tracker.on_trade(_trade(10, offset_seconds=offset, trade_id=f"a{i}"))
        offset += 30.0  # exceeds burst_timeout_seconds -> closes each burst

    alert = tracker.on_trade(_trade(30, offset_seconds=offset, trade_id="big"))

    assert alert is not None
    # The qualifying print opens its own fresh burst, so it is not aggregated
    # with the earlier ones; the windowed HHI stays well below the clustered case.
    assert alert.meta_order_volume == 30
    assert alert.meta_order_concentration < 0.5


def test_meta_order_survives_interleaved_opposite_chatter_via_tracker():
    # WS-A end-to-end: the tracker opts the clusterer into price_anchor="last" +
    # close_on_opposite=False. A same-side accumulation interleaved with small
    # opposite prints stays ONE concentrated meta-order, so the qualifying print
    # carries the full footprint (meta_order_volume >> trade_volume, HHI > 0.5).
    tracker = LargeTradeTracker(LargeTradeConfig(threshold_contracts=20))

    offset = 0.0
    for i in range(8):
        tracker.on_trade(
            _trade(15, offset_seconds=offset, side=Side.BUY, trade_id=f"buy{i}")
        )
        offset += 0.5
        # A 1-lot opposite SELL would close the BUY burst under default config.
        tracker.on_trade(
            _trade(1, offset_seconds=offset, side=Side.SELL, trade_id=f"sell{i}")
        )
        offset += 0.5

    alert = tracker.on_trade(
        _trade(30, offset_seconds=offset, side=Side.BUY, trade_id="big")
    )

    assert alert is not None
    assert alert.trade_volume == 30
    # 8 * 15 same-side accumulation + the 30 trigger, undisturbed by the SELLs.
    assert alert.meta_order_volume == 8 * 15 + 30
    assert alert.meta_order_volume > alert.trade_volume
    assert alert.meta_order_concentration > 0.5

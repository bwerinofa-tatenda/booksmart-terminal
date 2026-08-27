"""Unit tests for websocket serializers.

Verifies each serializer produces correct field names, types, and eventType values
matching the frontend contracts in client/src/types/events.ts.
"""

import copy
from datetime import datetime

import pytest

from booksmart.core.types import (
    AbsorptionEvent,
    BBOEvent,
    CalendarEvent,
    DeltaUpdate,
    HedgingDirection,
    HedgingPressureUpdate,
    HedgingRegime,
    LiquidityKeyLevelEvent,
    LiquidityMarkerEvent,
    MarketBriefEvent,
    MarketHolidayEvent,
    Side,
    SignalGenerated,
    SignalUpdated,
    SVIAlert,
    SVIUpdate,
    TradeEvent,
)
from booksmart.options.uoa.types import (
    Moneyness,
    OptionSide,
    Severity,
    TradeSide,
    UOAEvent,
    UOASignalType,
)
from booksmart.websocket.serializers import serialize, serialize_price_tick


class TestTradeEventSerializer:
    def test_serialize_trade_event(self):
        event = TradeEvent(
            instrument="GCM5",
            exchange_timestamp=datetime(2025, 3, 30, 10, 15, 30),
            price=3050.50,
            volume=10,
            side=Side.BUY,
            trade_id="trade-123",
        )
        result = serialize(event)

        assert result["eventType"] == "TRADE"
        assert result["instrument"] == "GCM5"
        assert result["exchange_timestamp"] == "2025-03-30T10:15:30"
        assert result["price"] == 3050.50
        assert result["volume"] == 10
        assert result["side"] == "BUY"
        assert result["trade_id"] == "trade-123"

    def test_trade_event_field_types(self):
        event = TradeEvent(
            instrument="ESM5",
            exchange_timestamp=datetime(2025, 3, 30, 12, 0, 0),
            price=5500.25,
            volume=5,
            side=Side.SELL,
            trade_id="abc",
        )
        result = serialize(event)

        assert isinstance(result["eventType"], str)
        assert isinstance(result["instrument"], str)
        assert isinstance(result["exchange_timestamp"], str)
        assert isinstance(result["price"], float)
        assert isinstance(result["volume"], int)
        assert isinstance(result["side"], str)
        assert isinstance(result["trade_id"], str)


class TestPriceTickSerializer:
    def test_serialize_price_tick(self):
        trade = TradeEvent(
            instrument="GCM5",
            exchange_timestamp=datetime(2025, 3, 30, 10, 15, 30),
            price=3050.50,
            volume=10,
            side=Side.BUY,
            trade_id="trade-123",
        )
        result = serialize_price_tick(trade)

        assert result["eventType"] == "PRICE_TICK"
        assert result["price"] == 3050.50
        assert result["timestamp"] == "2025-03-30T10:15:30"
        assert len(result) == 3  # Only eventType, price, timestamp

    def test_price_tick_field_types(self):
        trade = TradeEvent(
            instrument="ESM5",
            exchange_timestamp=datetime(2025, 3, 30, 12, 0, 0),
            price=5500.25,
            volume=5,
            side=Side.SELL,
            trade_id="abc",
        )
        result = serialize_price_tick(trade)

        assert isinstance(result["eventType"], str)
        assert isinstance(result["price"], float)
        assert isinstance(result["timestamp"], str)


class TestDeltaUpdateSerializer:
    def test_serialize_delta_update(self):
        event = DeltaUpdate(
            instrument="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            timeframes={
                "5m": {"delta": 100, "buy_volume": 500, "sell_volume": 400},
                "10m": {"delta": 200, "buy_volume": 1000, "sell_volume": 800},
            },
            session_cvd=5000,
        )
        result = serialize(event)

        assert result["eventType"] == "DELTA"
        assert result["instrument"] == "GCM5"
        assert result["timestamp"] == "2025-03-30T10:15:30"
        assert result["timeframes"]["5m"]["delta"] == 100
        assert result["session_cvd"] == 5000

    def test_every_timeframe_carries_the_axis_r_verdict(self):
        """The terminal renders the backend's verdict, it does not recompute it.

        Before this, ``frontend/src/features/flow/axisR.ts`` ran a second copy
        of the predicate on an uncalibrated product-blind floor table and
        disagreed with the prompt on live data. The wire is what removes the
        second copy, so the field has to be here for every timeframe.
        """
        event = DeltaUpdate(
            instrument="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            timeframes={
                # Clears GC's 5m floors (200 delta, 5.0 points), signs agree.
                "5m": {"delta": 500, "returns_points": 8.0,
                       "window_fill_pct": 1.0},
                # Same reading, under the delta floor: still a verdict, flagged.
                "10m": {"delta": 100, "returns_points": 12.0,
                        "window_fill_pct": 1.0},
                # Each row is classified on ITS OWN floors. 300 points of delta
                # and 8.0 points of return clear GC's 5m bar (200 / 5.0) and
                # miss its 30m one (600 / 15.0), so a serializer that passed a
                # fixed timeframe name would call this REWARDED and unflagged.
                "30m": {"delta": 300, "returns_points": 8.0,
                        "window_fill_pct": 1.0},
                # Half-filled window: unevaluable, not neutral.
                "15m": {"delta": 900, "returns_points": 20.0,
                        "window_fill_pct": 0.2},
            },
            session_cvd=5000,
        )
        result = serialize(event)
        tfs = result["timeframes"]

        assert tfs["5m"]["axis_r"] == {
            "verdict": "REWARDED", "side": "BUY", "below_floor": False,
        }
        assert tfs["10m"]["axis_r"]["below_floor"] is True
        assert tfs["30m"]["axis_r"] == {
            "verdict": "UNREWARDED", "side": "BUY", "below_floor": True,
        }
        assert tfs["15m"]["axis_r"] is None

    def test_the_thirty_minute_row_carries_the_badge_state(self):
        """The header badge's comparison belongs here, not in the browser.

        ``DeltaModule.tsx`` compared the 30m delta against a hardcoded,
        product-blind +/-300 whose cited D15 does not resolve to anything. The
        real floor is per-product and calibrated, so only the process that
        loaded the template can apply it. D386.
        """
        event = DeltaUpdate(
            instrument="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            timeframes={
                "5m": {"delta": 5000, "returns_points": 8.0,
                       "window_fill_pct": 1.0},
                # 250 clears GC's directional floor of 200.
                "30m": {"delta": 250, "returns_points": 8.0,
                        "window_fill_pct": 1.0},
            },
            session_cvd=5000,
        )
        tfs = serialize(event)["timeframes"]

        assert tfs["30m"]["delta_state"] == "BUYERS_PAYING"
        # 30m ONLY (D-B4). The floor is calibrated on 30m and the badge reads
        # 30m; emitting it on all seven with six nulls would make null mean
        # both "not this timeframe" and "cannot judge". 5m carries a delta
        # twenty times the floor, so an unscoped serializer fails right here.
        assert "delta_state" not in tfs["5m"]

    def test_an_underfilled_thirty_minute_row_ships_a_null_badge_state(self):
        """Null is "cannot judge", which the header renders as WARMING UP.

        The key is still PRESENT, which is what lets the browser tell an
        under-filled window from a server too old to send the field.
        """
        event = DeltaUpdate(
            instrument="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            timeframes={
                "30m": {"delta": 5000, "returns_points": 8.0,
                        "window_fill_pct": 0.2},
            },
            session_cvd=5000,
        )
        tfs = serialize(event)["timeframes"]
        assert "delta_state" in tfs["30m"]
        assert tfs["30m"]["delta_state"] is None

    def test_serializing_does_not_mutate_the_event(self):
        """The event is shared; the wire dict is the serializer's alone.

        ``serialize_delta`` already rebuilds each row to strip
        ``signal_horizon``. Attaching the verdict must not quietly turn that
        copy into a write-through onto the tracker's own state.

        The 30m row is here because the badge state is written onto that row
        alone, so a 5m-only fixture would leave that second write uncovered.
        """
        rows = {
            "5m": {"delta": 500, "returns_points": 8.0, "window_fill_pct": 1.0},
            "30m": {"delta": 900, "returns_points": 20.0, "window_fill_pct": 1.0},
        }
        event = DeltaUpdate(
            instrument="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            timeframes=rows,
            session_cvd=5000,
        )
        before = copy.deepcopy(rows)
        serialize(event)
        assert event.timeframes == before
        assert "axis_r" not in event.timeframes["5m"]
        assert "delta_state" not in event.timeframes["30m"]


class TestSVIUpdateSerializer:
    def test_serialize_svi_update(self):
        event = SVIUpdate(
            instrument="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            bucket_volume=500,
            buckets_completed=100,
            bucket_duration_seconds=45.5,
            signed_imbalance=0.15,
            signed_pressure_short=0.30,
            signed_pressure_long=0.20,
            signed_pressure_ema=None,
            cum_signed_volume=1500,
            persistence_lag1=0.25,
            persistence_lag_k=[0.25, 0.10],
            run_length=4,
            sign_flip_rate=0.10,
            imbalance_dispersion=0.20,
            lead_corr_k=0.33,
            pressure_price_divergence=False,
            flow_regime="DRIFT_LONG",
        )
        result = serialize(event)

        assert result["eventType"] == "SVI"
        assert result["instrument"] == "GCM5"
        assert result["bucket_volume"] == 500
        assert result["signed_imbalance"] == 0.15
        assert result["signed_pressure_short"] == 0.30
        assert result["signed_pressure_long"] == 0.20
        assert result["flow_regime"] == "DRIFT_LONG"
        assert result["bucket_duration_seconds"] == 45.5
        assert result["buckets_completed"] == 100


class TestSVIAlertSerializer:
    def test_serialize_svi_alert(self):
        event = SVIAlert(
            instrument="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            flow_regime="TRENDING_LONG",
            previous_regime="DRIFT_LONG",
            signed_pressure_short=0.42,
            persistence_lag1=0.31,
            message="SVI regime changed",
        )
        result = serialize(event)

        assert result["eventType"] == "SVI_ALERT"
        assert result["instrument"] == "GCM5"
        assert result["flow_regime"] == "TRENDING_LONG"
        assert result["previous_regime"] == "DRIFT_LONG"
        assert result["signed_pressure_short"] == 0.42
        assert result["persistence_lag1"] == 0.31
        assert result["message"] == "SVI regime changed"


class TestAbsorptionEventSerializer:
    def test_serialize_absorption_event(self):
        event = AbsorptionEvent(
            instrument="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            price_level=3050.0,
            volume=500,
            side=Side.BUY,
            time_window_ms=5000,
            aggressor_trades=25,
            first_trade_time=datetime(2025, 3, 30, 10, 15, 25),
            last_trade_time=datetime(2025, 3, 30, 10, 15, 30),
            detection_method="AUTO",
            threshold_used=400,
            price_impact=0.10,
        )
        result = serialize(event)

        assert result["eventType"] == "ABSORPTION"
        assert result["price_level"] == 3050.0
        assert result["volume"] == 500
        assert result["side"] == "BUY"
        assert result["timestamp"] == "2025-03-30T10:15:30"
        assert result["time_window_ms"] == 5000
        assert result["aggressor_trades"] == 25
        assert result["detection_method"] == "AUTO"
        assert result["threshold_used"] == 400
        assert result["price_impact"] == 0.10

    def test_serialize_absorption_carries_the_episode_close(self):
        # `timestamp` is when the detector finalised the candidate, not when the tape
        # made it, so the chart cannot anchor a square without this field (D456).
        event = AbsorptionEvent(
            instrument="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 19, 30),
            price_level=3050.0,
            volume=500,
            side=Side.BUY,
            time_window_ms=5000,
            aggressor_trades=25,
            first_trade_time=datetime(2025, 3, 30, 10, 15, 25),
            last_trade_time=datetime(2025, 3, 30, 10, 15, 50),
            detection_method="AUTO",
        )
        result = serialize(event)

        assert result["last_trade_time"] == "2025-03-30T10:15:50"
        assert result["timestamp"] == "2025-03-30T10:19:30"


class TestLiquidityMarkerEventSerializer:
    def test_serialize_liquidity_marker_event(self):
        event = LiquidityMarkerEvent(
            instrument="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            price_level=3050.0,
            event_type="STACKING",
            side="BUY",
            volume_delta=100,
            volume_before=500,
            volume_after=600,
            at_key_level=True,
            order_count=5,
            stacking_count=3,
            pulling_count=2,
            dominant="STACKING",
            bucket_start=3049.0,
            bucket_end=3051.0,
        )
        result = serialize(event)

        assert result["eventType"] == "LIQUIDITY_MARKER"
        assert result["price_level"] == 3050.0
        assert result["volume_delta"] == 100
        assert result["event_type"] == "STACKING"
        assert result["volume_before"] == 500
        assert result["volume_after"] == 600
        assert result["at_key_level"] is True
        assert result["order_count"] == 5
        assert result["stacking_count"] == 3
        assert result["pulling_count"] == 2
        assert result["dominant"] == "STACKING"
        assert result["bucket_start"] == 3049.0
        assert result["bucket_end"] == 3051.0


class TestLiquidityKeyLevelEventSerializer:
    def test_serialize_liquidity_key_level_event(self):
        event = LiquidityKeyLevelEvent(
            instrument="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            price_zone=3050.0,
            zone_width_ticks=5,
            avg_volume=1000,
            role="support",
            event_type="NEW_LEVEL",
            persistence_pct=0.85,
            distance_ticks=10,
        )
        result = serialize(event)

        assert result["eventType"] == "LIQUIDITY_KEY_LEVEL"
        assert result["price_zone"] == 3050.0
        assert result["zone_width_ticks"] == 5
        assert result["avg_volume"] == 1000
        assert result["role"] == "support"
        assert result["event_type"] == "NEW_LEVEL"
        assert result["persistence_pct"] == 0.85
        assert result["distance_ticks"] == 10
        assert "bucket_start" not in result
        assert "bucket_end" not in result

    def test_serialize_key_level_with_bucket_bounds(self):
        event = LiquidityKeyLevelEvent(
            instrument="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            price_zone=3050.0,
            zone_width_ticks=25,
            avg_volume=1000,
            role="resistance",
            event_type="NEW_LEVEL",
            persistence_pct=0.85,
            distance_ticks=10,
            bucket_start=3048.75,
            bucket_end=3051.25,
        )
        result = serialize(event)
        assert result["bucket_start"] == 3048.75
        assert result["bucket_end"] == 3051.25


class TestCalendarEventSerializer:
    def test_serialize_calendar_event_with_time(self):
        # Naive datetime is treated as UTC and converted to CAT (UTC+2)
        event = CalendarEvent(
            event_name="FOMC Minutes",
            country="US",
            impact=3,
            event_time=datetime(2025, 3, 30, 14, 0, 0),
            minutes_until=60,
        )
        result = serialize(event)

        assert result["eventType"] == "ECONOMIC_CALENDAR"
        assert result["event_date"] == "2025-03-30"
        assert result["event_time"] == "16:00"  # 14:00 UTC → 16:00 CAT (UTC+2)
        assert result["country"] == "US"
        assert result["event_name"] == "FOMC Minutes"
        assert result["impact"] == 3
        assert result["actual"] is None
        assert result["forecast"] is None
        assert result["previous"] is None

    def test_serialize_calendar_event_without_time(self):
        event = CalendarEvent(
            event_name="Holiday",
            country="UK",
            impact=1,
            event_time=None,
        )
        result = serialize(event)

        assert result["eventType"] == "ECONOMIC_CALENDAR"
        assert result["event_date"] == ""
        assert result["event_time"] == ""
        assert result["country"] == "UK"
        assert result["event_name"] == "Holiday"
        assert result["impact"] == 1

    def test_calendar_event_impact_types(self):
        for impact in [1, 2, 3]:
            event = CalendarEvent(
                event_name="Test",
                country="US",
                impact=impact,
                event_time=datetime(2025, 3, 30, 10, 0, 0),
            )
            result = serialize(event)
            assert result["impact"] == impact
            assert isinstance(result["impact"], int)


class TestHedgingPressureUpdateSerializer:
    def test_serialize_hedging_pressure_bullish(self):
        event = HedgingPressureUpdate(
            symbol="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            score=0.75,
            direction=HedgingDirection.BULLISH,
            regime=HedgingRegime.MOMENTUM,
            regime_intensity=0.8,
            call_wall_strike=3100.0,
            put_wall_strike=2950.0,
            narrative="Strong call buying pressure",
        )
        result = serialize(event)

        assert result["eventType"] == "HEDGING_PRESSURE"
        assert result["score"] == 0.75
        assert result["direction"] == "BULLISH"
        assert result["regime"] == "MOMENTUM"
        assert result["regime_intensity"] == 0.8
        assert result["call_wall_strike"] == 3100.0
        assert result["put_wall_strike"] == 2950.0
        assert result["narrative"] == "Strong call buying pressure"
        assert result["timestamp"] == "2025-03-30T10:15:30"

    def test_serialize_hedging_pressure_strong_bullish_maps_to_bullish(self):
        event = HedgingPressureUpdate(
            symbol="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            score=0.95,
            direction=HedgingDirection.STRONG_BULLISH,
            regime=HedgingRegime.MOMENTUM,
        )
        result = serialize(event)

        assert result["direction"] == "BULLISH"

    def test_serialize_hedging_pressure_strong_bearish_maps_to_bearish(self):
        event = HedgingPressureUpdate(
            symbol="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            score=-0.95,
            direction=HedgingDirection.STRONG_BEARISH,
            regime=HedgingRegime.MEAN_REVERSION,
        )
        result = serialize(event)

        assert result["direction"] == "BEARISH"

    def test_serialize_hedging_pressure_neutral(self):
        event = HedgingPressureUpdate(
            symbol="GCM5",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            score=0.0,
            direction=HedgingDirection.NEUTRAL,
            regime=HedgingRegime.MEAN_REVERSION,
        )
        result = serialize(event)

        assert result["direction"] == "NEUTRAL"


class TestSignalGeneratedSerializer:
    def test_serialize_signal_generated(self):
        event = SignalGenerated(
            signal_id=42,
            instrument="GCM5",
            signal_type="LONG",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
        )
        result = serialize(event)

        assert result["eventType"] == "SIGNAL_CREATED"
        assert result["signal_id"] == "42"
        assert result["instrument"] == "GCM5"
        assert result["signal_type"] == "LONG"
        assert result["timestamp"] == "2025-03-30T10:15:30"

    def test_signal_generated_signal_id_is_string(self):
        event = SignalGenerated(
            signal_id=123,
            instrument="ESM5",
            signal_type="SHORT",
            timestamp=datetime(2025, 3, 30, 12, 0, 0),
        )
        result = serialize(event)

        assert isinstance(result["signal_id"], str)


class TestSignalUpdatedSerializer:
    def test_serialize_signal_updated(self):
        event = SignalUpdated(
            signal_id=42,
            update_type="TARGET_HIT",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            target_index=1,
        )
        result = serialize(event)

        assert result["eventType"] == "SIGNAL_UPDATED"
        assert result["signal_id"] == "42"
        assert result["update_type"] == "TARGET_HIT"
        assert result["target_index"] == 1

    def test_serialize_signal_updated_without_target_index(self):
        event = SignalUpdated(
            signal_id=42,
            update_type="INVALIDATION",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            target_index=None,
        )
        result = serialize(event)

        assert result["eventType"] == "SIGNAL_UPDATED"
        assert result["target_index"] is None


class TestMarketBriefEventSerializer:
    def test_serialize_market_brief_event(self):
        event = MarketBriefEvent(
            content="Gold rallying on safe-haven demand amid geopolitical tensions.",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
        )
        result = serialize(event)

        assert result["eventType"] == "MARKET_BRIEF"
        assert result["content"] == "Gold rallying on safe-haven demand amid geopolitical tensions."
        assert result["timestamp"] == "2025-03-30T10:15:30"


class TestMarketHolidayEventSerializer:
    def test_serialize_market_holiday_event(self):
        event = MarketHolidayEvent(
            date="2025-04-18",
            name="Good Friday",
            type="CLOSED",
            reason="US markets closed for Good Friday",
            exchange="NYSE",
        )
        result = serialize(event)

        assert result["eventType"] == "MARKET_HOLIDAY"
        assert result["date"] == "2025-04-18"
        assert result["name"] == "Good Friday"
        assert result["type"] == "CLOSED"
        assert result["reason"] == "US markets closed for Good Friday"
        assert result["exchange"] == "NYSE"

    def test_serialize_market_holiday_without_exchange(self):
        event = MarketHolidayEvent(
            date="2025-12-25",
            name="Christmas Day",
            type="CLOSED",
            reason="US markets closed for Christmas Day",
        )
        result = serialize(event)

        assert result["eventType"] == "MARKET_HOLIDAY"
        assert result["date"] == "2025-12-25"
        assert result["name"] == "Christmas Day"
        assert result["type"] == "CLOSED"
        assert result["reason"] == "US markets closed for Christmas Day"
        assert result["exchange"] == ""  # Default empty string


class TestSignalGeneratedFullSerializer:
    def test_serialize_signal_generated_with_full_signal(self):
        """Test that SignalGenerated with full_signal emits complete SignalModel."""
        full_signal = {
            "id": 42,
            "instrument": "GCM5",
            "signal_type": "LONG",
            "timestamp": "2025-03-30T10:15:30",
            "entry_price": 3050.5,
            "targets": [
                {"label": "TP1", "price": 3060.0, "hit": False},
                {"label": "TP2", "price": 3070.0, "hit": False},
            ],
            "stop_loss": 3040.0,
            "status": "ACTIVE",
            "bias_reasoning": "Strong bullish momentum with absorption at support",
            "ai_provider": "deepseek",
            "ai_model": "deepseek-v4-pro",
        }
        event = SignalGenerated(
            signal_id=42,
            instrument="GCM5",
            signal_type="LONG",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            full_signal=full_signal,
        )
        result = serialize(event)

        # Should emit complete SignalModel
        assert result["eventType"] == "SIGNAL_CREATED"
        assert result["signal_id"] == "42"
        assert result["instrument"] == "GCM5"
        assert result["signal_type"] == "LONG"
        assert result["entry_price"] == 3050.5
        assert result["stop_loss"] == 3040.0
        assert result["status"] == "ACTIVE"
        assert result["bias_reasoning"] == "Strong bullish momentum with absorption at support"
        assert result["ai_provider"] == "deepseek"
        assert result["ai_model"] == "deepseek-v4-pro"
        assert len(result["targets"]) == 2
        assert result["targets"][0]["label"] == "TP1"
        assert result["targets"][0]["price"] == 3060.0

    def test_serialize_signal_generated_fallback_without_full_signal(self):
        """Test fallback minimal payload when full_signal is None."""
        event = SignalGenerated(
            signal_id=42,
            instrument="GCM5",
            signal_type="LONG",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            full_signal=None,
        )
        result = serialize(event)

        # Should emit minimal fallback payload
        assert result["eventType"] == "SIGNAL_CREATED"
        assert result["signal_id"] == "42"
        assert result["instrument"] == "GCM5"
        assert result["signal_type"] == "LONG"
        assert result["timestamp"] == "2025-03-30T10:15:30"
        # These should not be present in fallback mode
        assert "entry_price" not in result

    def test_serialize_signal_generated_with_null_fields_in_full_signal(self):
        """Test that null values in full_signal don't break serialization.

        The orchestrator's _parse_signal_response can produce entry_price=None
        and stop_loss=None. The serializer must handle these safely.
        """
        full_signal = {
            "id": 7,
            "instrument": "GCM5",
            "signal_type": "SHORT",
            "timestamp": "2025-03-30T10:15:30+00:00",
            "entry_price": None,
            "targets": [],
            "stop_loss": None,
            "status": None,
            "bias_reasoning": "Strong bearish divergence",
            "ai_provider": None,
            "ai_model": None,
        }
        event = SignalGenerated(
            signal_id=7,
            instrument="GCM5",
            signal_type="SHORT",
            timestamp=datetime(2025, 3, 30, 10, 15, 30),
            full_signal=full_signal,
        )
        result = serialize(event)

        assert result["eventType"] == "SIGNAL_CREATED"
        assert result["signal_id"] == "7"
        assert result["entry_price"] is None  # Passed through as None
        assert result["stop_loss"] is None
        # None coerced to safe defaults via `or` pattern
        assert result["status"] == "ACTIVE"
        assert result["ai_provider"] == ""
        assert result["ai_model"] == ""
        # Timestamp should have +00:00 stripped
        assert result["timestamp"] == "2025-03-30T10:15:30"


class TestMarketHolidayPayloadRegression:
    """Regression: MARKET_HOLIDAY payloads must match frontend HolidayLines.tsx contract."""

    def test_holiday_payload_shape_matches_frontend(self):
        """Every MARKET_HOLIDAY payload must have exactly the fields the frontend expects."""
        event = MarketHolidayEvent(
            date="2026-01-01",
            name="New Year's Day",
            type="CLOSED",
            reason="US markets closed for New Year's Day",
            exchange="COMEX",
        )
        result = serialize(event)

        expected_keys = {"eventType", "date", "name", "type", "reason", "exchange"}
        assert set(result.keys()) == expected_keys

    def test_holiday_type_values_match_frontend_union(self):
        """Holiday type must be one of the values the frontend handles."""
        valid_types = {"CLOSED", "EARLY_CLOSE", "LOW_LIQUIDITY", ""}

        for htype in valid_types:
            event = MarketHolidayEvent(
                date="2026-12-25",
                name="Test",
                type=htype,
                reason="reason",
            )
            result = serialize(event)
            assert result["type"] in valid_types

    def test_holiday_exchange_defaults_to_empty_string(self):
        """Frontend expects exchange to be a string, never None."""
        event = MarketHolidayEvent(
            date="2026-04-03",
            name="Good Friday",
            type="CLOSED",
            reason="Closed",
            exchange=None,
        )
        result = serialize(event)
        assert result["exchange"] == ""
        assert isinstance(result["exchange"], str)


class TestSignalCreatedPayloadRegression:
    """Regression: SIGNAL_CREATED payloads must match frontend AISignals.tsx contract."""

    REQUIRED_FULL_SIGNAL_KEYS = {
        "eventType",
        "signal_id",
        "instrument",
        "signal_type",
        "timestamp",
        "entry_price",
        "targets",
        "stop_loss",
        "status",
        "bias_reasoning",
        "ai_provider",
        "ai_model",
        "confidence",
    }

    def test_full_signal_payload_has_all_card_fields(self):
        """Full-signal path must emit every field the AI signals card renders.

        The ``killzone`` in the input is deliberate: the orchestrator payload may
        still carry it, but it is NOT part of the wire contract (the v2 card reads
        no such field — frontend/src/features/intel/signalCard.ts), so the exact
        key-set assertion below doubles as a pin that it is dropped, not forwarded.
        """
        full_signal = {
            "id": 99,
            "instrument": "GCM6",
            "signal_type": "SHORT",
            "timestamp": "2026-03-30T10:00:00",
            "entry_price": 2800.0,
            "targets": [{"label": "TP1", "price": 2780.0, "hit": False}],
            "stop_loss": 2820.0,
            "status": "ACTIVE",
            "bias_reasoning": "Bearish divergence",
            "killzone": "NY2",
            "ai_provider": "claude",
            "ai_model": "claude-sonnet-4-20250514",
            "confidence": 72,
        }
        event = SignalGenerated(
            signal_id=99,
            instrument="GCM6",
            signal_type="SHORT",
            timestamp=datetime(2026, 3, 30, 10, 0, 0),
            full_signal=full_signal,
        )
        result = serialize(event)

        assert set(result.keys()) == self.REQUIRED_FULL_SIGNAL_KEYS

    def test_fallback_signal_never_includes_entry_price(self):
        """Minimal fallback payload must NOT include entry_price (avoids NaN on card)."""
        event = SignalGenerated(
            signal_id=1,
            instrument="GCM6",
            signal_type="LONG",
            timestamp=datetime(2026, 3, 30, 10, 0, 0),
            full_signal=None,
        )
        result = serialize(event)
        assert "entry_price" not in result
        assert "stop_loss" not in result

    def test_null_status_coerced_to_active(self):
        """Orchestrator may produce status=None; serializer must coerce to 'ACTIVE'."""
        full_signal = {
            "id": 1,
            "instrument": "GCM6",
            "signal_type": "LONG",
            "timestamp": "2026-03-30T10:00:00",
            "entry_price": None,
            "targets": [],
            "stop_loss": None,
            "status": None,
            "bias_reasoning": "",
            "ai_provider": None,
            "ai_model": None,
        }
        event = SignalGenerated(
            signal_id=1,
            instrument="GCM6",
            signal_type="LONG",
            timestamp=datetime(2026, 3, 30, 10, 0, 0),
            full_signal=full_signal,
        )
        result = serialize(event)
        assert result["status"] == "ACTIVE"
        assert isinstance(result["ai_provider"], str)
        assert isinstance(result["ai_model"], str)

    def test_timezone_suffix_stripped_from_timestamp(self):
        """Timestamps with +00:00 must have that suffix removed for frontend."""
        full_signal = {
            "id": 1,
            "instrument": "GCM6",
            "signal_type": "LONG",
            "timestamp": "2026-03-30T10:00:00+00:00",
            "entry_price": 2800.0,
            "targets": [],
            "stop_loss": 2790.0,
            "status": "ACTIVE",
            "bias_reasoning": "",
            "ai_provider": "claude",
            "ai_model": "x",
        }
        event = SignalGenerated(
            signal_id=1,
            instrument="GCM6",
            signal_type="LONG",
            timestamp=datetime(2026, 3, 30, 10, 0, 0),
            full_signal=full_signal,
        )
        result = serialize(event)
        assert not result["timestamp"].endswith("+00:00")


class TestCalendarTimezoneRegression:
    """Regression: Calendar events display time in CAT (UTC+2), not UTC."""

    def test_utc_time_converted_to_cat(self):
        event = CalendarEvent(
            event_name="NFP",
            country="US",
            impact=3,
            event_time=datetime(2026, 4, 3, 12, 30, 0),  # 12:30 UTC
        )
        result = serialize(event)
        # 12:30 UTC -> 14:30 CAT
        assert result["event_time"] == "14:30"
        assert result["event_date"] == "2026-04-03"

    def test_none_event_time_produces_empty_strings(self):
        event = CalendarEvent(
            event_name="Holiday",
            country="UK",
            impact=1,
            event_time=None,
        )
        result = serialize(event)
        assert result["event_time"] == ""
        assert result["event_date"] == ""


class TestSerializerRegistry:
    def test_unregistered_type_raises_value_error(self):
        class UnknownEvent:
            pass

        with pytest.raises(ValueError, match="No serializer registered"):
            serialize(UnknownEvent())

    def test_all_event_types_have_correct_event_type_string(self):
        """Verify all eventType strings match frontend EventType enum values."""
        expected_event_types = {
            "TRADE",
            "DELTA",
            "SVI",
            "SVI_ALERT",
            "ABSORPTION",
            "LIQUIDITY_MARKER",
            "LIQUIDITY_KEY_LEVEL",
            "ECONOMIC_CALENDAR",
            "HEDGING_PRESSURE",
            "SIGNAL_CREATED",
            "SIGNAL_UPDATED",
            "MARKET_BRIEF",
            "MARKET_HOLIDAY",
            "UOA",
        }

        events = [
            TradeEvent("GCM5", datetime.now(), 3000.0, 1, Side.BUY, "id"),
            DeltaUpdate("GCM5", datetime.now()),
            SVIUpdate(
                "GCM5",
                datetime.now(),
                500,
                10,
                30.0,
                0.1,
                0.2,
                0.15,
                None,
                100,
                0.25,
                [0.25, 0.1],
                3,
                0.1,
                0.2,
                0.3,
                False,
                "DRIFT_LONG",
            ),
            SVIAlert("GCM5", datetime.now(), "TRENDING_LONG", "DRIFT_LONG", 0.4, 0.3, "msg"),
            AbsorptionEvent(
                "GCM5",
                datetime.now(),
                3000.0,
                100,
                Side.BUY,
                5000,
                10,
                datetime.now(),
                datetime.now(),
                "AUTO",
            ),
            LiquidityMarkerEvent(
                "GCM5", datetime.now(), 3000.0, "STACKING", "BUY", 100, 500, 600, True
            ),
            LiquidityKeyLevelEvent(
                "GCM5", datetime.now(), 3000.0, 5, 1000, "support", "NEW_LEVEL", 0.8, 10
            ),
            CalendarEvent("Test", "US", 2),
            HedgingPressureUpdate(
                "GCM5", datetime.now(), 0.5, HedgingDirection.BULLISH, HedgingRegime.MOMENTUM
            ),
            SignalGenerated(1, "GCM5", "LONG", datetime.now()),
            SignalUpdated(1, "CONFIRMATION", datetime.now()),
            MarketBriefEvent("Brief content", datetime.now()),
            MarketHolidayEvent(
                "2025-04-18", "Good Friday", "CLOSED", "US markets closed for Good Friday"
            ),
            UOAEvent(
                timestamp=datetime.now(),
                symbol="OGJ6C2800",
                underlying="GC",
                strike=2800.0,
                expiry=datetime(2026, 6, 25),
                option_type=OptionSide.CALL,
                signal_type=UOASignalType.VOLUME_SPIKE,
                volume=500,
                open_interest=100,
                volume_oi_ratio=5.0,
                volume_vs_adv=3.0,
                delta=0.45,
                premium=25000.0,
                trade_side=TradeSide.BUY,
                dte=30,
                moneyness=Moneyness.ATM,
                severity=Severity.HIGH,
            ),
        ]

        serialized_event_types = {serialize(e)["eventType"] for e in events}

        assert serialized_event_types == expected_event_types


# ── Sprint 1 Phase 5: BBO Midpoint & PRICE_TICK Contract Regressions ─────────


class TestBBOMidpointSerialization:
    """Sprint 1 Phase 1 regression: BBOEvent must emit PRICE_TICK with midpoint price.

    The frontend PriceChart drives its chart line from PRICE_TICK events.
    When BBO data is available, the price field must be the midpoint (bid+ask)/2
    so the chart line reflects the true market mid rather than last-trade price.
    """

    def _make_bbo(self, bid: float, ask: float) -> BBOEvent:
        return BBOEvent(
            instrument="GCM5",
            timestamp=datetime(2026, 4, 15, 10, 0, 0),
            bid=bid,
            bid_size=10,
            ask=ask,
            ask_size=10,
        )

    def test_bbo_emits_price_tick_event_type(self):
        result = serialize(self._make_bbo(3300.0, 3300.2))
        assert result["eventType"] == "PRICE_TICK"

    def test_bbo_midpoint_is_bid_ask_average(self):
        """Core Sprint 1 contract: price must be (bid + ask) / 2."""
        result = serialize(self._make_bbo(3300.0, 3300.2))
        assert result["price"] == pytest.approx(3300.1)

    def test_bbo_midpoint_with_wide_spread(self):
        result = serialize(self._make_bbo(3000.0, 3010.0))
        assert result["price"] == pytest.approx(3005.0)

    def test_bbo_fallback_to_bid_when_ask_zero(self):
        """If ask is 0 (crossed/invalid), fall back to bid price."""
        result = serialize(self._make_bbo(3300.0, 0.0))
        assert result["price"] == pytest.approx(3300.0)

    def test_bbo_fallback_to_ask_when_bid_zero(self):
        """If bid is 0 (crossed/invalid), fall back to ask price."""
        result = serialize(self._make_bbo(0.0, 3300.2))
        assert result["price"] == pytest.approx(3300.2)

    def test_bbo_has_timestamp_field(self):
        result = serialize(self._make_bbo(3300.0, 3300.2))
        assert result["timestamp"] == "2026-04-15T10:00:00"

    def test_bbo_includes_full_quote_fields(self):
        """Frontend may use bid/ask/sizes for spread display."""
        result = serialize(self._make_bbo(3300.0, 3300.2))
        assert result["bid"] == 3300.0
        assert result["ask"] == 3300.2
        assert result["bid_size"] == 10
        assert result["ask_size"] == 10

    def test_bbo_price_is_float(self):
        result = serialize(self._make_bbo(3300.0, 3300.2))
        assert isinstance(result["price"], float)


class TestPriceTickContractRegression:
    """Sprint 1 Phase 1 regression: serialize_price_tick must produce minimal contract.

    PRICE_TICK from TradeEvent (fallback when no BBO) must have exactly
    {eventType, price, timestamp} — no extra fields to prevent frontend breakage.
    """

    def test_price_tick_from_trade_has_correct_event_type(self):
        trade = TradeEvent(
            instrument="GCM5",
            exchange_timestamp=datetime(2026, 4, 15, 10, 0, 0),
            price=3300.5,
            volume=5,
            side=Side.BUY,
            trade_id="t1",
        )
        result = serialize_price_tick(trade)
        assert result["eventType"] == "PRICE_TICK"

    def test_price_tick_from_trade_price_matches_trade(self):
        trade = TradeEvent(
            instrument="GCM5",
            exchange_timestamp=datetime(2026, 4, 15, 10, 0, 0),
            price=3300.5,
            volume=5,
            side=Side.BUY,
            trade_id="t1",
        )
        result = serialize_price_tick(trade)
        assert result["price"] == 3300.5

    def test_price_tick_has_exactly_three_fields(self):
        """Frontend reads only eventType, price, timestamp — nothing else."""
        trade = TradeEvent(
            instrument="GCM5",
            exchange_timestamp=datetime(2026, 4, 15, 10, 0, 0),
            price=3300.5,
            volume=5,
            side=Side.BUY,
            trade_id="t1",
        )
        result = serialize_price_tick(trade)
        assert set(result.keys()) == {"eventType", "price", "timestamp"}

    def test_price_tick_timestamp_is_iso_string(self):
        trade = TradeEvent(
            instrument="GCM5",
            exchange_timestamp=datetime(2026, 4, 15, 10, 0, 0),
            price=3300.5,
            volume=5,
            side=Side.BUY,
            trade_id="t1",
        )
        result = serialize_price_tick(trade)
        assert result["timestamp"] == "2026-04-15T10:00:00"
        assert isinstance(result["timestamp"], str)

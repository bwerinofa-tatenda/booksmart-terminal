from __future__ import annotations

import asyncio
import json
from datetime import datetime, timedelta, timezone

import pytest

import booksmart.core.runtime_flags as runtime_flags
from booksmart.core.event_bus import EventBus
from booksmart.core.types import (
    AbsorptionEvent,
    DeltaUpdate,
    FlowAbsorptionEvent,
    HedgingDirection,
    HedgingPressureUpdate,
    HedgingRegime,
    LiquidityKeyLevelEvent,
    LiquidityMarkerEvent,
    LiquidityRegimeEvent,
    Side,
    SignalHorizon,
    SignalUpdated,
    SVIAlert,
    SVIUpdate,
    SweepEvent,
)
from booksmart.indicators.large_trades import (
    LargeTradeAlert,
    LargeTradeFollowThroughAlert,
)
from booksmart.indicators.liquidity.clustering import LiquidityClusterer
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.main import register_indicator_output_handlers
from booksmart.options.uoa import (
    ADVFetcher,
    Moneyness,
    OptionSide,
    Severity,
    TradeSide,
    UOAEvent,
    UOASignalProvider,
    UOASignalType,
)

_BASE_TS = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)


@pytest.fixture(autouse=True)
def _reset_seeding_flag():
    runtime_flags.set_seeding_active(False)
    yield
    runtime_flags.set_seeding_active(False)


class _FakeBatchWriter:
    def __init__(self) -> None:
        self.rows: list[tuple[str, dict]] = []

    def add(self, table_key: str, row: dict) -> None:
        self.rows.append((table_key, row))


class _FakeBot:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    async def broadcast_svi_alert(self, text: str) -> None:
        self.calls.append(("broadcast_svi_alert", text))

    async def broadcast_large_trade(self, text: str) -> None:
        self.calls.append(("broadcast_large_trade", text))

    async def broadcast_liquidity_marker(self, text: str) -> None:
        self.calls.append(("broadcast_liquidity_marker", text))

    async def broadcast_absorption(self, text: str) -> None:
        self.calls.append(("broadcast_absorption", text))

    async def broadcast_sweep(self, text: str) -> None:
        self.calls.append(("broadcast_sweep", text))

    async def broadcast_uoa(self, text: str) -> None:
        self.calls.append(("broadcast_uoa", text))


class _FakeLevelReactionMonitor:
    def on_marker(self, event) -> None:
        pass

    def on_absorption(self, event) -> None:
        pass

    def on_sweep(self, event) -> None:
        pass


def _marker_event() -> LiquidityMarkerEvent:
    return LiquidityMarkerEvent(
        instrument="GCM6",
        timestamp=_BASE_TS + timedelta(seconds=1),
        price_level=3349.5,
        event_type="STACKING",
        side="BUY",
        # Above price_level, so the stored mid re-derives the stored side:
        # `side = "SELL" if price > mid else "BUY"` (dynamics.py:276).
        mid_price=3350.0,
        volume_delta=70,
        volume_before=120,
        volume_after=190,
        at_key_level=True,
        order_count=5,
        stacking_count=4,
        pulling_count=1,
        dominant="STACKING",
        implication="BULLISH",
        bucket_start=3349.4,
        bucket_end=3349.6,
        mbo_add_count=3,
        mbo_delete_count=1,
        mbo_modify_count=2,
        # Values chosen not to collide with any other number in this fixture, so
        # a mapping wired to the wrong attribute fails rather than coincides.
        trade_count=6,
        traded_volume=52,
        # F16's five states. DEFENDED_LEVEL is the reading that matches the rest
        # of this fixture: a STACKING marker 5 ticks below the mid, so near, and
        # BULLISH because it is below.
        marker_state="DEFENDED_LEVEL",
        distance_ticks=5,
        # The cut the distance above was tested against. 5 < 37 is what makes
        # this marker near, so the two numbers have to travel together; 37 is off
        # every real product value (ES 32, GC 100, NQ 250) so a mapping wired to
        # config rather than to the event fails here instead of coinciding.
        near_max_ticks=37,
        size_bucket="LARGE",
        signal_horizon=SignalHorizon.SESSION,
        window_seconds=60.0,
    )


def _key_level_event() -> LiquidityKeyLevelEvent:
    return LiquidityKeyLevelEvent(
        instrument="GCM6",
        timestamp=_BASE_TS + timedelta(seconds=2),
        price_zone=3352.0,
        zone_width_ticks=3,
        avg_volume=420,
        role="resistance",
        event_type="NEW_LEVEL",
        persistence_pct=0.77,
        distance_ticks=8,
        bucket_start=3351.9,
        bucket_end=3352.1,
        signal_horizon=SignalHorizon.STRUCTURAL,
        window_seconds=3600.0,
        sample_count=180,
    )


def _regime_event() -> LiquidityRegimeEvent:
    return LiquidityRegimeEvent(
        instrument="GCM6",
        timestamp=_BASE_TS + timedelta(seconds=3),
        regime="UPTREND",
        previous_regime="RANGE",
        bid_imbalance_ratio=1.44,
        near_imbalance_ratio=1.18,
        confidence=0.84,
        signal_horizon=SignalHorizon.STRUCTURAL,
        window_seconds=2400.0,
        sample_count=100,
        window_fill_pct=0.88,
    )


def _hedging_event() -> HedgingPressureUpdate:
    return HedgingPressureUpdate(
        symbol="GC",
        timestamp=_BASE_TS + timedelta(seconds=4),
        score=0.7321,
        direction=HedgingDirection.BULLISH,
        regime=HedgingRegime.MOMENTUM,
        regime_intensity=0.61,
        call_wall_strike=3360.0,
        put_wall_strike=3320.0,
        narrative="Call wall overhead, gamma supportive",
        gex_regime_score=0.51,
        wall_gravity=0.32,
        zero_gamma_score=0.11,
        pc_trend_score=0.22,
        oi_shift_score=0.18,
    )


def _uoa_event() -> UOAEvent:
    return UOAEvent(
        timestamp=_BASE_TS + timedelta(seconds=5),
        symbol="OGQ6C3400",
        underlying="GC",
        strike=3400.0,
        expiry=datetime(2026, 8, 27, 14, 30, tzinfo=timezone.utc),
        option_type=OptionSide.CALL,
        signal_type=UOASignalType.BLOCK_TRADE,
        volume=250,
        # The ratio divides the session volume, not this print: 400 / 160 = 2.5.
        # 400 is off the print so a row wired to `volume` fails here.
        session_volume=400,
        open_interest=160,
        volume_oi_ratio=2.5,
        volume_vs_adv=4.2,
        delta=0.35,
        premium=150_000.0,
        trade_side=TradeSide.BUY,
        dte=74,
        moneyness=Moneyness.OTM,
        severity=Severity.HIGH,
    )


def _large_trade_alert() -> LargeTradeAlert:
    return LargeTradeAlert(
        instrument="GCM6",
        alert_timestamp=_BASE_TS + timedelta(seconds=6),
        threshold_contracts=75,
        trade_volume=120,
        side=Side.BUY,
        price=3351.4,
        trade_id="trade-1",
        signal_horizon=SignalHorizon.SESSION,
        meta_order_volume=200,
        meta_order_prints=3,
        meta_order_duration_seconds=8.0,
        meta_order_concentration=0.6,
    )


def _large_trade_followthrough() -> LargeTradeFollowThroughAlert:
    return LargeTradeFollowThroughAlert(
        instrument="GCM6",
        side=Side.SELL,
        stage="CONFIRMED",
        window_start=_BASE_TS + timedelta(seconds=7),
        window_end=_BASE_TS + timedelta(seconds=67),
        triggered_at=_BASE_TS + timedelta(seconds=67),
        threshold=100,
        volume_total=250,
        opposite_volume_total=40,
        net_volume=210,
        contributing_trades=4,
        originating_trade_id="trade-1",
        signal_horizon=SignalHorizon.SESSION,
        window_seconds=60.0,
    )


def _svi_alert() -> SVIAlert:
    return SVIAlert(
        instrument="GCM6",
        timestamp=_BASE_TS + timedelta(seconds=8),
        flow_regime="TRENDING_LONG",
        previous_regime="BALANCED",
        signed_pressure_short=0.42,
        persistence_lag1=0.33,
        message="Confirmed long pressure",
        signal_horizon=SignalHorizon.SESSION,
        window_seconds=240.0,
        regime_age_seconds=180.0,
    )


def _absorption_event() -> AbsorptionEvent:
    return AbsorptionEvent(
        instrument="GCM6",
        timestamp=_BASE_TS + timedelta(seconds=9),
        price_level=3350.5,
        volume=120,
        side=Side.BUY,
        time_window_ms=45000,
        aggressor_trades=8,
        first_trade_time=_BASE_TS + timedelta(seconds=9),
        last_trade_time=_BASE_TS + timedelta(seconds=9),
        detection_method="ABSORPTION",
        threshold_used=50,
        price_impact=0.2,
        signal_horizon=SignalHorizon.SESSION,
        window_seconds=45.0,
        sample_count=8,
        age_seconds=45.0,
        window_fill_pct=1.0,
        volume_delta_ratio=0.7321,
        measurement_windows_minutes=(1, 5, 15),
        outcome="HELD",
        displacement_ticks=2.0,
        confirmation_window_s=45.0,
        one_sided=True,
        refill_ratio=1.25,
        aggressor_side=Side.BUY,
        absorbing_side=Side.SELL,
        peak_displacement_ticks=3.5,
        prior_fizzles_at_level=6,
    )


def _sweep_event() -> SweepEvent:
    return SweepEvent(
        instrument="GCM6",
        timestamp=_BASE_TS + timedelta(seconds=10),
        price_level=3351.0,
        volume=150,
        side=Side.SELL,
        time_window_ms=45000,
        aggressor_trades=3,
        first_trade_time=_BASE_TS + timedelta(seconds=10),
        last_trade_time=_BASE_TS + timedelta(seconds=10),
        detection_method="IMPACT",
        price_impact=0.6,
        volume_delta_ratio=0.85,
        threshold_used=100,
        displacement_ticks=6.0,
        outcome="BROKEN",
        one_sided=True,
        confirmation_window_s=45.0,
    )


def _delta_update() -> DeltaUpdate:
    return DeltaUpdate(
        instrument="GCM6",
        timestamp=_BASE_TS + timedelta(seconds=11),
        timeframes={
            "5m": {
                "delta": 42,
                "buy_volume": 120,
                "sell_volume": 78,
                "imbalance": 0.2143,
                "delta_rate": 8.4,
                "trade_count": 11,
            }
        },
        session_cvd=640,
    )


def _svi_update() -> SVIUpdate:
    return SVIUpdate(
        instrument="GCM6",
        timestamp=_BASE_TS + timedelta(seconds=12),
        bucket_volume=500,
        buckets_completed=4,
        bucket_duration_seconds=31.5,
        signed_imbalance=0.12,
        signed_pressure_short=0.22,
        signed_pressure_long=0.31,
        signed_pressure_ema=0.18,
        cum_signed_volume=220,
        persistence_lag1=0.27,
        persistence_lag_k=[0.2, 0.1],
        run_length=3,
        sign_flip_rate=0.15,
        imbalance_dispersion=0.08,
        lead_corr_k=0.04,
        pressure_price_divergence=False,
        flow_regime="BALANCED",
        signal_horizon=SignalHorizon.SESSION,
        window_seconds=180.0,
        sample_count=4,
        window_fill_pct=1.0,
        snr=1.9,
        instant_regime="BALANCED",
        regime_age_seconds=120.0,
        # Deliberately not the default None: a None expectation below would pass
        # against a row dict that hardcoded None, so it would not prove the value
        # is carried. The digits are unique among this event's numbers.
        composition_buy_pct=0.5675,
    )


def _flow_absorption_event() -> FlowAbsorptionEvent:
    return FlowAbsorptionEvent(
        instrument="GCM6",
        timestamp=_BASE_TS + timedelta(seconds=13),
        detection_method="FLOW_DELTA",
        timeframe="5m",
        window_seconds=300,
        side=Side.BUY,
        returns_points=0.2,
        directional_return_points=0.1,
        returns_floor_points=0.4,
        delta=180,
        delta_threshold=150,
        ft_volume_total=None,
        originating_trade_id=None,
        signal_horizon=SignalHorizon.SESSION,
    )


def _signal_updated() -> SignalUpdated:
    return SignalUpdated(
        signal_id="140626NY0001",
        update_type="TARGET_HIT",
        timestamp=_BASE_TS + timedelta(seconds=20),
        target_index=0,
        instrument="GCM6",
        signal_type="LONG",
        confidence="HIGH",
    )


def _build_harness(*, market_data_allowed=True):
    event_bus = EventBus()
    writer = _FakeBatchWriter()
    bot = _FakeBot()
    uoa_signal_provider = UOASignalProvider(event_bus)
    register_indicator_output_handlers(
        event_bus,
        batch_writer=writer,
        bot=bot,
        market_data_allowed=lambda *_args, **_kwargs: market_data_allowed,
        level_reaction_monitor=_FakeLevelReactionMonitor(),
        uoa_signal_provider=uoa_signal_provider,
    )
    uoa_signal_provider.start()
    return event_bus, writer, bot, uoa_signal_provider


async def _drain_tasks() -> None:
    await asyncio.sleep(0)
    await asyncio.sleep(0)


@pytest.mark.asyncio
async def test_indicator_event_persistence_uses_single_batch_writer_path():
    event_bus, writer, bot, uoa_signal_provider = _build_harness()
    try:
        expected = [
            (
                _marker_event(),
                [
                    (
                        "liquidity_dynamics",
                        {
                            "timestamp": _BASE_TS + timedelta(seconds=1),
                            "instrument": "GCM6",
                            "event_type": "STACKING",
                            "price_level": 3349.5,
                            "side": "BUY",
                            "mid_price": 3350.0,
                            "volume_delta": 70,
                            "volume_before": 120,
                            "volume_after": 190,
                            "at_key_level": True,
                            "order_count": 5,
                            "stacking_count": 4,
                            "pulling_count": 1,
                            "dominant": "STACKING",
                            "implication": "BULLISH",
                            "bucket_start": 3349.4,
                            "bucket_end": 3349.6,
                            "mbo_add_count": 3,
                            "mbo_delete_count": 1,
                            "mbo_modify_count": 2,
                            "trade_count": 6,
                            "traded_volume": 52,
                            "marker_state": "DEFENDED_LEVEL",
                            "distance_ticks": 5,
                            "near_max_ticks": 37,
                            "size_bucket": "LARGE",
                            "signal_horizon": "SESSION",
                            # No sample_count key: the column is left NULL so a
                            # query can tell this scheme from the MBO tally.
                            "window_seconds": 60.0,
                        },
                    )
                ],
            ),
            (
                _key_level_event(),
                [
                    (
                        "liquidity_key_levels",
                        {
                            "timestamp": _BASE_TS + timedelta(seconds=2),
                            "instrument": "GCM6",
                            "price_zone": 3352.0,
                            "zone_width_ticks": 3,
                            "avg_volume": 420,
                            "role": "resistance",
                            "event_type": "NEW_LEVEL",
                            "persistence_pct": 0.77,
                            "distance_ticks": 8,
                            "bucket_start": 3351.9,
                            "bucket_end": 3352.1,
                            "signal_horizon": "STRUCTURAL",
                            "window_seconds": 3600.0,
                            "sample_count": 180,
                        },
                    )
                ],
            ),
            (
                _regime_event(),
                [
                    (
                        "liquidity_regimes",
                        {
                            "timestamp": _BASE_TS + timedelta(seconds=3),
                            "instrument": "GCM6",
                            "regime": "UPTREND",
                            "previous_regime": "RANGE",
                            "bid_imbalance_ratio": 1.44,
                            "near_imbalance_ratio": 1.18,
                            "confidence": 0.84,
                            "signal_horizon": "STRUCTURAL",
                            "window_seconds": 2400.0,
                            "sample_count": 100,
                            "window_fill_pct": 0.88,
                        },
                    )
                ],
            ),
            (
                _hedging_event(),
                [
                    (
                        "hedging_pressure",
                        {
                            "timestamp": _BASE_TS + timedelta(seconds=4),
                            "symbol": "GC",
                            "score": 0.7321,
                            "direction": "BULLISH",
                            "regime": "MOMENTUM",
                            "regime_intensity": 0.61,
                            "gex_regime_score": 0.51,
                            "wall_gravity": 0.32,
                            "zero_gamma_score": 0.11,
                            "pc_trend_score": 0.22,
                            "oi_shift_score": 0.18,
                            "call_wall_strike": 3360.0,
                            "put_wall_strike": 3320.0,
                            "narrative": "Call wall overhead, gamma supportive",
                        },
                    )
                ],
            ),
            (
                _uoa_event(),
                [
                    (
                        "uoa_events",
                        {
                            "ts": _BASE_TS + timedelta(seconds=5),
                            "symbol": "OGQ6C3400",
                            "underlying": "GC",
                            "strike": 3400.0,
                            "expiry": datetime(2026, 8, 27, 14, 30, tzinfo=timezone.utc),
                            "option_type": "CALL",
                            "signal_type": "BLOCK_TRADE",
                            "severity": "HIGH",
                            "volume": 250,
                            "session_volume": 400,
                            "open_interest": 160,
                            "volume_oi_ratio": 2.5,
                            "volume_vs_adv": 4.2,
                            "delta": 0.35,
                            "premium": 150_000.0,
                            "trade_side": "BUY",
                            "dte": 74,
                            "moneyness": "OTM",
                            "source_trade_id": None,
                            "event_seq": 0,
                        },
                    )
                ],
            ),
            (
                _large_trade_alert(),
                [
                    (
                        "large_trade_alerts",
                        {
                            "ts": _BASE_TS + timedelta(seconds=6),
                            "instrument": "GCM6",
                            "threshold_contracts": 75,
                            "trade_volume": 120,
                            "side": "BUY",
                            "price": 3351.4,
                            "trade_id": "trade-1",
                        },
                    )
                ],
            ),
            (
                _large_trade_followthrough(),
                [
                    (
                        "large_trade_followthroughs",
                        {
                            "triggered_at": _BASE_TS + timedelta(seconds=67),
                            "instrument": "GCM6",
                            "side": "SELL",
                            "stage": "CONFIRMED",
                            "window_start": _BASE_TS + timedelta(seconds=7),
                            "window_end": _BASE_TS + timedelta(seconds=67),
                            "threshold": 100,
                            "volume_total": 250,
                            "opposite_volume_total": 40,
                            "net_volume": 210,
                            "contributing_trades": 4,
                            "originating_trade_id": "trade-1",
                        },
                    )
                ],
            ),
            (
                _svi_alert(),
                [
                    (
                        "svi_alerts",
                        {
                            "ts": _BASE_TS + timedelta(seconds=8),
                            "instrument": "GCM6",
                            "flow_regime": "TRENDING_LONG",
                            "previous_regime": "BALANCED",
                            "signed_pressure_short": 0.42,
                            "persistence_lag1": 0.33,
                            "message": "Confirmed long pressure",
                        },
                    )
                ],
            ),
            (
                _absorption_event(),
                [
                    (
                        "absorption_events",
                        {
                            "instrument": "GCM6",
                            "timestamp": _BASE_TS + timedelta(seconds=9),
                            "price_level": 3350.5,
                            "volume": 120,
                            "side": "BUY",
                            "time_window_ms": 45000,
                            "aggressor_trades": 8,
                            "first_trade_time": _BASE_TS + timedelta(seconds=9),
                            "last_trade_time": _BASE_TS + timedelta(seconds=9),
                            "detection_method": "ABSORPTION",
                            "threshold_used": 50,
                            "price_impact": 0.2,
                            "volume_delta_ratio": 0.7321,
                            "signal_horizon": "SESSION",
                            "window_seconds": 45.0,
                            "sample_count": 8,
                            "age_seconds": 45.0,
                            "window_fill_pct": 1.0,
                            "measurement_windows_minutes": [1, 5, 15],
                            "outcome": "HELD",
                            "displacement_ticks": 2.0,
                            "refill_ratio": 1.25,
                            "one_sided": True,
                            "confirmation_window_s": 45.0,
                            "aggressor_side": "BUY",
                            "absorbing_side": "SELL",
                            "peak_displacement_ticks": 3.5,
                            "prior_fizzles_at_level": 6,
                        },
                    )
                ],
            ),
            (
                _sweep_event(),
                [
                    (
                        "sweep_events",
                        {
                            "instrument": "GCM6",
                            "timestamp": _BASE_TS + timedelta(seconds=10),
                            "price_level": 3351.0,
                            "volume": 150,
                            "side": "SELL",
                            "time_window_ms": 45000,
                            "aggressor_trades": 3,
                            "first_trade_time": _BASE_TS + timedelta(seconds=10),
                            "last_trade_time": _BASE_TS + timedelta(seconds=10),
                            "detection_method": "IMPACT",
                            "price_impact": 0.6,
                            "volume_delta_ratio": 0.85,
                            "displacement_ticks": 6.0,
                            "outcome": "BROKEN",
                            "one_sided": True,
                            "confirmation_window_s": 45.0,
                            "threshold_used": 100,
                        },
                    )
                ],
            ),
            (
                _delta_update(),
                [
                    (
                        "delta_metrics",
                        {
                            "timestamp": _BASE_TS + timedelta(seconds=11),
                            "instrument": "GCM6",
                            "timeframe": "5m",
                            "delta": 42,
                            "buy_volume": 120,
                            "sell_volume": 78,
                            "imbalance": 0.2143,
                            "delta_rate": 8.4,
                            "trade_count": 11,
                        },
                    ),
                    (
                        "session_cvd",
                        {
                            "timestamp": _BASE_TS + timedelta(seconds=11),
                            "instrument": "GCM6",
                            "window_cvd": 640,
                            "session_buy_volume": None,
                            "session_sell_volume": None,
                        },
                    ),
                ],
            ),
            (
                _svi_update(),
                [
                    (
                        "svi_metrics",
                        {
                            "timestamp": _BASE_TS + timedelta(seconds=12),
                            "instrument": "GCM6",
                            "bucket_volume": 500,
                            "buckets_completed": 4,
                            "bucket_duration_seconds": 31.5,
                            "signed_imbalance": 0.12,
                            "signed_pressure_short": 0.22,
                            "signed_pressure_long": 0.31,
                            "signed_pressure_ema": 0.18,
                            "cum_signed_volume": 220,
                            "persistence_lag1": 0.27,
                            "persistence_lag_k": [0.2, 0.1],
                            "run_length": 3,
                            "sign_flip_rate": 0.15,
                            "imbalance_dispersion": 0.08,
                            "lead_corr_k": 0.04,
                            "pressure_price_divergence": False,
                            "flow_regime": "BALANCED",
                            "snr": 1.9,
                            "instant_regime": "BALANCED",
                            "regime_age_seconds": 120.0,
                            "composition_buy_pct": 0.5675,
                        },
                    )
                ],
            ),
        ]

        for event, expected_rows in expected:
            before = len(writer.rows)
            await event_bus.publish(event)
            await _drain_tasks()
            # The single emitted UOA alert persists a uoa_alerts row alongside the
            # deterministic per-event persist; assert it separately below.
            deterministic = [r for r in writer.rows[before:] if r[0] != "uoa_alerts"]
            assert deterministic == expected_rows

        before_calls = len(bot.calls)
        before_flow = len(writer.rows)
        await event_bus.publish(_flow_absorption_event())
        await _drain_tasks()
        # Flow-absorption now persists a booksmart_data row in addition to broadcasting.
        assert writer.rows[before_flow:] == [
            (
                "flow_absorption_events",
                {
                    "ts": _BASE_TS + timedelta(seconds=13),
                    "instrument": "GCM6",
                    "detection_method": "FLOW_DELTA",
                    "timeframe": "5m",
                    "window_seconds": 300,
                    "side": "BUY",
                    "returns_points": 0.2,
                    "directional_return_points": 0.1,
                    "returns_floor_points": 0.4,
                    "delta": 180,
                    "delta_threshold": 150,
                    "ft_volume_total": None,
                    "originating_trade_id": None,
                    "signal_horizon": "SESSION",
                },
            )
        ]
        assert [name for name, _text in bot.calls[before_calls:]] == ["broadcast_absorption"]

        # The one emitted UOA alert was persisted (provider-derived content —
        # assert the identity fields the row carries).
        uoa_alert_rows = [row for name, row in writer.rows if name == "uoa_alerts"]
        assert len(uoa_alert_rows) == 1
        assert uoa_alert_rows[0]["symbol"] == "OGQ6C3400"
        assert uoa_alert_rows[0]["underlying"] == "GC"
        assert uoa_alert_rows[0]["signal_type"] == "BLOCK_TRADE"
        assert uoa_alert_rows[0]["severity"] == "HIGH"
        assert uoa_alert_rows[0]["ts"] == _BASE_TS + timedelta(seconds=5)

        # Total = deterministic persist rows + one uoa_alerts + one flow_absorption.
        assert len(writer.rows) == sum(len(rows) for _event, rows in expected) + 2

        assert [name for name, _text in bot.calls] == [
            "broadcast_liquidity_marker",
            "broadcast_uoa",
            "broadcast_large_trade",
            "broadcast_large_trade",
            "broadcast_svi_alert",
            "broadcast_absorption",
            "broadcast_sweep",
            "broadcast_absorption",
        ]
    finally:
        uoa_signal_provider.stop()


@pytest.mark.asyncio
async def test_seeding_flag_suppresses_persistence_and_broadcasts():
    event_bus, writer, bot, uoa_signal_provider = _build_harness()
    runtime_flags.set_seeding_active(True)
    try:
        for event in (
            _marker_event(),
            _key_level_event(),
            _regime_event(),
            _hedging_event(),
            _uoa_event(),
            _large_trade_alert(),
            _large_trade_followthrough(),
            _svi_alert(),
            _absorption_event(),
            _sweep_event(),
            _delta_update(),
            _svi_update(),
            _flow_absorption_event(),
        ):
            await event_bus.publish(event)
        await _drain_tasks()

        assert writer.rows == []
        assert bot.calls == []
    finally:
        uoa_signal_provider.stop()


@pytest.mark.asyncio
async def test_signal_event_persisted_on_signal_updated():
    event_bus, writer, bot, uoa_signal_provider = _build_harness()
    try:
        await event_bus.publish(_signal_updated())
        await _drain_tasks()
        assert writer.rows == [
            (
                "signal_events",
                {
                    "ts": _BASE_TS + timedelta(seconds=20),
                    "signal_id": "140626NY0001",
                    "update_type": "TARGET_HIT",
                    "target_index": 0,
                    "instrument": "GCM6",
                    "signal_type": "LONG",
                    "confidence": "HIGH",
                },
            )
        ]
    finally:
        uoa_signal_provider.stop()


@pytest.mark.asyncio
async def test_signal_event_not_persisted_during_seeding():
    event_bus, writer, bot, uoa_signal_provider = _build_harness()
    runtime_flags.set_seeding_active(True)
    try:
        await event_bus.publish(_signal_updated())
        await _drain_tasks()
        assert writer.rows == []
    finally:
        uoa_signal_provider.stop()


@pytest.mark.asyncio
async def test_flow_absorption_event_persisted():
    event_bus, writer, bot, uoa_signal_provider = _build_harness()
    try:
        await event_bus.publish(_flow_absorption_event())
        await _drain_tasks()
        rows = [r for r in writer.rows if r[0] == "flow_absorption_events"]
        assert len(rows) == 1
        _table, row = rows[0]
        assert row["instrument"] == "GCM6"
        assert row["side"] == "BUY"
        assert row["detection_method"] == "FLOW_DELTA"
        assert row["signal_horizon"] == "SESSION"
        assert row["window_seconds"] == 300
        # Broadcast still fires alongside the new persistence.
        assert [name for name, _t in bot.calls] == ["broadcast_absorption"]
    finally:
        uoa_signal_provider.stop()


@pytest.mark.asyncio
async def test_uoa_alert_persisted():
    event_bus, writer, bot, uoa_signal_provider = _build_harness()
    try:
        await event_bus.publish(_uoa_event())
        await _drain_tasks()
        alert_rows = [row for name, row in writer.rows if name == "uoa_alerts"]
        assert len(alert_rows) == 1
        assert alert_rows[0]["symbol"] == "OGQ6C3400"
        assert alert_rows[0]["underlying"] == "GC"
        assert alert_rows[0]["signal_type"] == "BLOCK_TRADE"
        assert alert_rows[0]["severity"] == "HIGH"
        assert alert_rows[0]["ts"] == _BASE_TS + timedelta(seconds=5)
        assert [name for name, _t in bot.calls] == ["broadcast_uoa"]
    finally:
        uoa_signal_provider.stop()


@pytest.mark.asyncio
async def test_uoa_alert_suppressed_outside_market_hours():
    """`market_data_allowed()` is the ONLY temporal gate left on UOA alerts.

    UOASignalProvider used to block MEDIUM severities outside a killzone; that
    gate is gone (signal_provider.py:164) and every MEDIUM+ event now reaches
    `on_uoa_alert`. The single surviving suppression is market hours, applied at
    delivery — and it must suppress the DB write as well as the broadcast, or a
    closed-market alert would be persisted for the frontend to replay.
    """
    event_bus, writer, bot, uoa_signal_provider = _build_harness(market_data_allowed=False)
    try:
        await event_bus.publish(_uoa_event())
        await _drain_tasks()
        assert [row for name, row in writer.rows if name == "uoa_alerts"] == []
        assert bot.calls == []
    finally:
        uoa_signal_provider.stop()


def test_adv_fetcher_export_restore_round_trip():
    trade_date = _BASE_TS.date()
    fetcher = ADVFetcher()
    fetcher.record_session_volumes(
        {"OGQ6C3400": 250, "OGQ6P3200": 125},
        trade_date=trade_date,
        session_premiums={"OGQ6C3400": 150_000.0, "OGQ6P3200": 75_500.0},
    )
    fetcher.record_session_volumes(
        {"OGQ6C3400": 300},
        trade_date=trade_date - timedelta(days=1),
        session_premiums={"OGQ6C3400": 90_000.0},
    )

    rows = fetcher.export_state()

    restored = ADVFetcher()
    restored.restore_state(rows)

    assert restored.export_state() == rows


def test_clusterer_checkpoints_are_json_serializable():
    clusterer = LiquidityClusterer(HeatmapConfig())
    clusterer._hourly_checkpoints.extend([{3348.5, 3349.0}, {3350.0}])

    payload = clusterer.get_checkpoints_serializable()

    assert payload == [
        {"qualified_bins": [3348.5, 3349.0]},
        {"qualified_bins": [3350.0]},
    ]
    json.dumps(payload)

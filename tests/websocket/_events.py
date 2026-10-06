"""Shared event fixtures for the frontend v2 WS data-plane tests.

Minimal constructors for every event/serializer under test — one place so the
contract, new-event, and subscription tests build identical shapes.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.core.types import (
    AbsorptionEvent,
    BBOEvent,
    CalendarEvent,
    DeltaUpdate,
    HedgingDirection,
    HedgingPressureUpdate,
    HedgingRegime,
    LevelReactionEvent,
    LiquidityKeyLevelEvent,
    LiquidityMarkerEvent,
    MarketBriefEvent,
    MarketHolidayEvent,
    OutlookRunCompleted,
    RegimeTransition,
    Side,
    SignalGenerated,
    SignalUpdated,
    SpecialistCycleStored,
    SVIAlert,
    SVIUpdate,
    SweepEvent,
    TradeEvent,
)
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
from booksmart.indicators.large_trades import (
    LargeTradeAlert,
    LargeTradeFollowThroughAlert,
)
from booksmart.options.uoa.types import (
    Moneyness,
    OptionSide,
    Severity,
    TradeSide,
    UOAEvent,
    UOASignalType,
)
from booksmart.websocket.serializers import KillzoneUpdate

TS = datetime(2026, 6, 20, 12, 0, 0, tzinfo=timezone.utc)


def make_trade() -> TradeEvent:
    return TradeEvent(
        instrument="GCQ6",
        exchange_timestamp=TS,
        price=2350.5,
        volume=3,
        side=Side.BUY,
        trade_id="t-1",
    )


def make_bbo() -> BBOEvent:
    return BBOEvent(instrument="GCQ6", timestamp=TS, bid=2350.4, bid_size=5, ask=2350.6, ask_size=7)


def make_delta() -> DeltaUpdate:
    return DeltaUpdate(
        instrument="GCQ6",
        timestamp=TS,
        timeframes={
            "5m": {
                "delta": 120,
                "buy_volume": 300,
                "sell_volume": 180,
                "imbalance": 0.25,
                "delta_rate": 4.0,
                "trade_count": 40,
                "returns_points": 1.5,
                "returns_pct": 0.0006,
                "window_fill_pct": 0.9,
            }
        },
        # killzone (= legacy session_cvd) and full-session diverge: the
        # full-session total survives killzone boundaries (frontend v2 §4.3).
        session_cvd=555,
        killzone_cvd=555,
        full_session_cvd=1200,
    )


def make_svi() -> SVIUpdate:
    return SVIUpdate(
        instrument="GCQ6",
        timestamp=TS,
        bucket_volume=500,
        buckets_completed=15,
        bucket_duration_seconds=30.0,
        signed_imbalance=0.10,
        signed_pressure_short=0.25,
        signed_pressure_long=0.20,
        signed_pressure_ema=None,
        cum_signed_volume=750,
        persistence_lag1=0.15,
        persistence_lag_k=[0.15, 0.05],
        run_length=3,
        sign_flip_rate=0.10,
        imbalance_dispersion=0.20,
        lead_corr_k=0.30,
        pressure_price_divergence=False,
        flow_regime="DRIFT_LONG",
    )


def make_svi_alert() -> SVIAlert:
    return SVIAlert(
        instrument="GCQ6",
        timestamp=TS,
        flow_regime="TRENDING_LONG",
        previous_regime="DRIFT_LONG",
        signed_pressure_short=0.4,
        persistence_lag1=0.2,
        message="regime shift",
        window_seconds=300.0,
    )


def make_absorption() -> AbsorptionEvent:
    return AbsorptionEvent(
        instrument="GCQ6",
        timestamp=TS,
        price_level=2350.0,
        volume=200,
        side=Side.SELL,
        time_window_ms=1500,
        aggressor_trades=12,
        first_trade_time=TS,
        last_trade_time=TS,
        detection_method="volume_delta",
        threshold_used=150,
        price_impact=0.4,
        volume_delta_ratio=0.6,
        measurement_windows_minutes=(1, 5),
    )


def make_sweep() -> SweepEvent:
    return SweepEvent(
        instrument="GCQ6",
        timestamp=TS,
        price_level=2351.0,
        volume=180,
        side=Side.BUY,
        time_window_ms=800,
        aggressor_trades=9,
        first_trade_time=TS,
        last_trade_time=TS,
        detection_method="sweep",
        price_impact=0.5,
        volume_delta_ratio=0.7,
        threshold_used=120,
    )


def make_liquidity_marker() -> LiquidityMarkerEvent:
    return LiquidityMarkerEvent(
        instrument="GCQ6",
        timestamp=TS,
        price_level=2349.0,
        event_type="STACKING",
        side="BID",
        volume_delta=40,
        volume_before=100,
        volume_after=140,
        at_key_level=True,
    )


def make_key_level() -> LiquidityKeyLevelEvent:
    return LiquidityKeyLevelEvent(
        instrument="GCQ6",
        timestamp=TS,
        price_zone=2348.0,
        zone_width_ticks=4,
        avg_volume=500,
        role="support",
        event_type="NEW_LEVEL",
        persistence_pct=0.8,
        distance_ticks=12,
    )


def make_calendar() -> CalendarEvent:
    return CalendarEvent(
        event_name="CPI",
        country="US",
        impact=3,
        event_time=TS,
    )


def make_hedging() -> HedgingPressureUpdate:
    return HedgingPressureUpdate(
        symbol="GC",
        timestamp=TS,
        score=0.65,
        direction=HedgingDirection.BULLISH,
        regime=HedgingRegime.MOMENTUM,
    )


def make_signal_created() -> SignalGenerated:
    return SignalGenerated(
        signal_id="sig-1",
        instrument="GCQ6",
        signal_type="LONG",
        timestamp=TS,
    )


def make_signal_updated() -> SignalUpdated:
    return SignalUpdated(
        signal_id="sig-1",
        update_type="TARGET_HIT",
        timestamp=TS,
        target_index=0,
    )


def make_market_brief() -> MarketBriefEvent:
    return MarketBriefEvent(content="brief body", timestamp=TS, brief_id=7, is_weekly=False)


def make_market_holiday() -> MarketHolidayEvent:
    return MarketHolidayEvent(
        date="2026-07-03",
        name="Independence Day (observed)",
        type="CLOSED",
        reason="US markets closed",
        exchange="COMEX",
    )


def make_uoa() -> UOAEvent:
    return UOAEvent(
        timestamp=TS,
        symbol="OGQ6C2400",
        underlying="GC",
        strike=2400.0,
        expiry=TS,
        option_type=OptionSide.CALL,
        signal_type=UOASignalType.BLOCK_TRADE,
        volume=500,
        open_interest=100,
        volume_oi_ratio=5.0,
        volume_vs_adv=3.2,
        delta=0.55,
        premium=1234.5,
        trade_side=TradeSide.BUY,
        dte=7,
        moneyness=Moneyness.OTM,
        severity=Severity.HIGH,
    )


def make_large_trade() -> LargeTradeAlert:
    return LargeTradeAlert(
        instrument="GCQ6",
        alert_timestamp=TS,
        threshold_contracts=20,
        trade_volume=48,
        side=Side.SELL,
        price=2352.25,
        trade_id="lt-1",
    )


def make_large_trade_ft() -> LargeTradeFollowThroughAlert:
    return LargeTradeFollowThroughAlert(
        instrument="GCQ6",
        side=Side.BUY,
        stage="1m",
        window_start=TS,
        window_end=TS,
        triggered_at=TS,
        threshold=60,
        volume_total=140,
        opposite_volume_total=20,
        net_volume=120,
        contributing_trades=8,
        originating_trade_id="lt-1",
    )


def make_level_reaction(*, naked: bool = False, scenario: str | None = "S1_CONFIRMED") -> LevelReactionEvent:
    return LevelReactionEvent(
        instrument="GCQ6",
        timestamp=TS,
        price=2348.0,
        role="support",
        state="S1_CONFIRMED",
        previous_state="TEST",
        tier="A",
        scenario=scenario,
        evidence={"path": "naked"} if naked else {"path": "eaten"},
    )


def make_killzone_update(
    *,
    name: str = "NEW_YORK",
    phase: str = "open",
    resumes_at: datetime | None = None,
) -> KillzoneUpdate:
    return KillzoneUpdate(name=name, timestamp=TS, phase=phase, resumes_at=resumes_at)


def make_outlook_run_completed(*, run_id: int | None = 7) -> OutlookRunCompleted:
    return OutlookRunCompleted(
        id=run_id, frame="30m", trigger="scheduled", status="answered", timestamp=TS
    )


def make_specialist_cycle_stored() -> SpecialistCycleStored:
    return SpecialistCycleStored(cycle_id="c-1", cycle_mode="half_hour", timestamp=TS)


def make_regime_transition(
    *,
    axis: str = "PRICE",
    window: str = "15m",
    previous_label: str = "BALANCED",
    new_label: str = "DRIFT_UP",
    kind: str = "ONSET",
    magnitude: float | None = 3.5,
    vol_regime: str | None = "ELEVATED",
    conjunction: dict | None = None,
) -> RegimeTransition:
    """A representative ONSET RegimeTransition with the REAL conjunction shape
    (``_compute_conjunction`` keys C1_VOL/C3_FLOW/C4_BRIEF + grade)."""
    if conjunction is None and kind in ("ONSET", "REVERSAL") and axis == "PRICE":
        conjunction = {"C1_VOL": True, "C3_FLOW": True, "C4_BRIEF": False, "grade": "WATCH"}
    return RegimeTransition(
        instrument="GCQ6",
        timestamp=TS,
        axis=axis,
        window=window,
        previous_label=previous_label,
        new_label=new_label,
        magnitude=magnitude,
        vol_regime=vol_regime,
        window_fill_pct=0.9,
        confirmed_minutes=3,
        kind=kind,
        direction="LONG" if new_label.endswith("_UP") else "SHORT" if new_label.endswith("_DOWN") else None,
        conjunction=conjunction,
        message=f"{axis} {window} {previous_label} -> {new_label} ({kind})",
    )


EPISODE_OPENED_AT = TS - timedelta(seconds=180)


def make_episode(
    *,
    episode_type: str = "STOP_RUN_RECLAIM",
    side: str = "LONG",
    verdict: EpisodeVerdict = EpisodeVerdict.PROMOTED,
) -> EpisodeEvent:
    """A representative resolved episode (P6).

    Two shapes here are deliberate rather than filler. ``opened_at`` is 180 s
    before TS so ``duration_seconds`` is a number a test can name instead of a
    zero that would pass against an unset field; and ``transitions`` carries two
    phases so the pair-with-a-datetime shape is exercised, which is the half of
    the wire that cannot go through ``json.dumps`` unconverted.
    """
    return EpisodeEvent(
        episode_type=episode_type,
        instrument="GCQ6",
        side=side,
        level_price=2348.0,
        verdict=verdict,
        opened_at=EPISODE_OPENED_AT,
        resolved_at=TS,
        session_bucket="NEW_YORK",
        instant_regime="TRENDING_LONG",
        confirmed_regime="DRIFT_LONG",
        transitions=(("SWEPT", EPISODE_OPENED_AT), ("RECLAIMED", TS)),
        priors={"reclaim_window_minutes": 5},
    )

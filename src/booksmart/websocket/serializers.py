"""Event serializers for converting Python dataclasses to JSON-ready dicts.

Each serializer converts a Python event to a dict matching the frontend contract
defined in client/src/types/events.ts. All output dicts include an 'eventType'
field matching the EventType enum in client/src/services/data-source/DataSource.ts.
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum

from booksmart.core.timezone import to_local
from typing import Any, Callable, TypeVar

from booksmart.core.types import (
    AbsorptionEvent,
    BBOEvent,
    CalendarEvent,
    DeltaUpdate,
    HedgingDirection,
    HedgingPressureUpdate,
    LiquidityKeyLevelEvent,
    LiquidityMarkerEvent,
    MarketBriefEvent,
    MarketHolidayEvent,
    ProgramDetectionEvent,
    SignalGenerated,
    SignalUpdated,
    SVIAlert,
    SVIUpdate,
    SweepEvent,
    TradeEvent,
)
from booksmart.options.uoa.types import UOAEvent

T = TypeVar("T")

SERIALIZERS: dict[type, Callable[[Any], dict]] = {}


def register(event_type: type) -> Callable[[Callable[[T], dict]], Callable[[T], dict]]:
    """Decorator to register a serializer function for an event type."""

    def decorator(fn: Callable[[T], dict]) -> Callable[[T], dict]:
        SERIALIZERS[event_type] = fn
        return fn

    return decorator


def serialize(event: Any) -> dict:
    """Serialize any registered event to a JSON-ready dict with 'eventType' key.

    Raises:
        ValueError: If no serializer is registered for the event type.
    """
    event_type = type(event)
    if event_type not in SERIALIZERS:
        raise ValueError(f"No serializer registered for {event_type.__name__}")
    return SERIALIZERS[event_type](event)


def _serialize_enum(value: Enum | str | None) -> str | None:
    """Convert enum to string value, or return string as-is."""
    if value is None:
        return None
    if isinstance(value, Enum):
        return value.value
    return value


def _serialize_datetime(dt: datetime | None) -> str | None:
    """Convert datetime to ISO 8601 string."""
    if dt is None:
        return None
    return dt.isoformat()


# ── Trade Events ─────────────────────────────────────────────────────────────


@register(TradeEvent)
def serialize_trade(event: TradeEvent) -> dict:
    """Serialize TradeEvent to frontend TradeEvent interface."""
    return {
        "eventType": "TRADE",
        "instrument": event.instrument,
        "exchange_timestamp": _serialize_datetime(event.exchange_timestamp),
        "price": event.price,
        "volume": event.volume,
        "side": _serialize_enum(event.side),
        "trade_id": event.trade_id,
    }


def serialize_price_tick(trade: TradeEvent) -> dict:
    """Extract price tick from TradeEvent (price + timestamp only)."""
    return {
        "eventType": "PRICE_TICK",
        "price": trade.price,
        "timestamp": _serialize_datetime(trade.exchange_timestamp),
    }


@register(BBOEvent)
def serialize_bbo(event: BBOEvent) -> dict:
    """Serialize BBOEvent to frontend — also used as PRICE_TICK fallback."""
    return {
        "eventType": "PRICE_TICK",
        "price": (event.bid + event.ask) / 2
        if event.bid > 0 and event.ask > 0
        else event.bid or event.ask,
        "timestamp": _serialize_datetime(event.timestamp),
        "bid": event.bid,
        "bid_size": event.bid_size,
        "ask": event.ask,
        "ask_size": event.ask_size,
    }


# ── Delta Events ─────────────────────────────────────────────────────────────


@register(DeltaUpdate)
def serialize_delta(event: DeltaUpdate) -> dict:
    """Serialize DeltaUpdate to frontend DeltaUpdate interface."""
    timeframes = {
        name: {k: v for k, v in tf.items() if k != "signal_horizon"}
        for name, tf in event.timeframes.items()
    }
    return {
        "eventType": "DELTA",
        "instrument": event.instrument,
        "timestamp": _serialize_datetime(event.timestamp),
        "timeframes": timeframes,
        "session_cvd": event.session_cvd,
    }


# ── SVI Events ───────────────────────────────────────────────────────────────


@register(SVIUpdate)
def serialize_svi(event: SVIUpdate) -> dict:
    """Serialize SVIUpdate to frontend SVIUpdate interface."""
    return {
        "eventType": "SVI",
        "instrument": event.instrument,
        "timestamp": _serialize_datetime(event.timestamp),
        "bucket_volume": event.bucket_volume,
        "buckets_completed": event.buckets_completed,
        "bucket_duration_seconds": event.bucket_duration_seconds,
        "signed_imbalance": event.signed_imbalance,
        "signed_pressure_short": event.signed_pressure_short,
        "signed_pressure_long": event.signed_pressure_long,
        "signed_pressure_ema": event.signed_pressure_ema,
        "cum_signed_volume": event.cum_signed_volume,
        "persistence_lag1": event.persistence_lag1,
        "persistence_lag_k": event.persistence_lag_k,
        "run_length": event.run_length,
        "sign_flip_rate": event.sign_flip_rate,
        "imbalance_dispersion": event.imbalance_dispersion,
        "lead_corr_k": event.lead_corr_k,
        "pressure_price_divergence": event.pressure_price_divergence,
        "flow_regime": event.flow_regime,
        "window_seconds": event.window_seconds,
        "sample_count": event.sample_count,
        "window_fill_pct": event.window_fill_pct,
    }


@register(SVIAlert)
def serialize_svi_alert(event: SVIAlert) -> dict:
    """Serialize SVIAlert to frontend SVIAlert interface."""
    return {
        "eventType": "SVI_ALERT",
        "instrument": event.instrument,
        "timestamp": _serialize_datetime(event.timestamp),
        "flow_regime": event.flow_regime,
        "previous_regime": event.previous_regime,
        "signed_pressure_short": event.signed_pressure_short,
        "persistence_lag1": event.persistence_lag1,
        "message": event.message,
        "window_seconds": event.window_seconds,
    }


# ── Absorption Events ────────────────────────────────────────────────────────


@register(AbsorptionEvent)
def serialize_absorption(event: AbsorptionEvent) -> dict:
    """Serialize AbsorptionEvent to frontend AbsorptionEvent interface."""
    return {
        "eventType": "ABSORPTION",
        "price_level": event.price_level,
        "volume": event.volume,
        "side": _serialize_enum(event.side),
        "timestamp": _serialize_datetime(event.timestamp),
        "time_window_ms": event.time_window_ms,
        "aggressor_trades": event.aggressor_trades,
        "detection_method": event.detection_method,
        "threshold_used": event.threshold_used,
        "price_impact": event.price_impact,
        "volume_delta_ratio": event.volume_delta_ratio,
        "measurement_windows_minutes": list(event.measurement_windows_minutes),
    }


@register(SweepEvent)
def serialize_sweep(event: SweepEvent) -> dict:
    """Serialize SweepEvent to frontend SweepEvent interface."""
    return {
        "eventType": "SWEEP",
        "price_level": event.price_level,
        "volume": event.volume,
        "side": _serialize_enum(event.side),
        "timestamp": _serialize_datetime(event.timestamp),
        "time_window_ms": event.time_window_ms,
        "aggressor_trades": event.aggressor_trades,
        "detection_method": event.detection_method,
        "threshold_used": event.threshold_used,
        "price_impact": event.price_impact,
        "volume_delta_ratio": event.volume_delta_ratio,
    }


# ── Liquidity Events ─────────────────────────────────────────────────────────


@register(LiquidityMarkerEvent)
def serialize_liquidity_marker(event: LiquidityMarkerEvent) -> dict:
    return {
        "eventType": "LIQUIDITY_MARKER",
        "event_type": event.event_type,
        "side": event.side,
        "price_level": event.price_level,
        "timestamp": _serialize_datetime(event.timestamp),
        "volume_delta": event.volume_delta,
        "volume_before": event.volume_before,
        "volume_after": event.volume_after,
        "at_key_level": event.at_key_level,
        "bucket_start": event.bucket_start,
        "bucket_end": event.bucket_end,
        "order_count": event.order_count,
        "stacking_count": event.stacking_count,
        "pulling_count": event.pulling_count,
        "dominant": event.dominant,
        "implication": event.implication,
        "mbo_add_count": event.mbo_add_count,
        "mbo_delete_count": event.mbo_delete_count,
        "mbo_modify_count": event.mbo_modify_count,
        "size_bucket": event.size_bucket,
        "window_seconds": event.window_seconds,
        "sample_count": event.sample_count,
    }


@register(LiquidityKeyLevelEvent)
def serialize_liquidity_key_level(event: LiquidityKeyLevelEvent) -> dict:
    d = {
        "eventType": "LIQUIDITY_KEY_LEVEL",
        "price_zone": event.price_zone,
        "zone_width_ticks": event.zone_width_ticks,
        "avg_volume": event.avg_volume,
        "role": event.role,
        "event_type": event.event_type,
        "persistence_pct": event.persistence_pct,
        "distance_ticks": event.distance_ticks,
    }
    if event.bucket_start is not None:
        d["bucket_start"] = event.bucket_start
        d["bucket_end"] = event.bucket_end
    return d


# ── Economic Calendar ────────────────────────────────────────────────────────


@register(CalendarEvent)
def serialize_calendar(event: CalendarEvent) -> dict:
    """Serialize CalendarEvent to frontend EconomicCalendarEvent interface.

    Maps backend CalendarEvent fields to frontend contract:
    - event_date: derived from event_time.strftime('%Y-%m-%d')
    - event_time: derived from event_time.strftime('%H:%M')
    - actual, forecast, previous: None (backend doesn't have these yet)
    """
    event_date = ""
    event_time = ""
    if event.event_time is not None:
        local_dt = to_local(event.event_time)
        event_date = local_dt.strftime("%Y-%m-%d")
        event_time = local_dt.strftime("%H:%M")

    return {
        "eventType": "ECONOMIC_CALENDAR",
        "event_date": event_date,
        "event_time": event_time,
        "country": event.country,
        "event_name": event.event_name,
        "impact": event.impact,
        "actual": None,
        "forecast": None,
        "previous": None,
    }


# ── Hedging Pressure ─────────────────────────────────────────────────────────


def _map_hedging_direction(direction: HedgingDirection) -> str:
    """Map HedgingDirection to frontend values (STRONG_* → simple direction)."""
    mapping = {
        HedgingDirection.STRONG_BULLISH: "BULLISH",
        HedgingDirection.BULLISH: "BULLISH",
        HedgingDirection.NEUTRAL: "NEUTRAL",
        HedgingDirection.BEARISH: "BEARISH",
        HedgingDirection.STRONG_BEARISH: "BEARISH",
    }
    return mapping.get(direction, "NEUTRAL")


@register(HedgingPressureUpdate)
def serialize_hedging_pressure(event: HedgingPressureUpdate) -> dict:
    """Serialize HedgingPressureUpdate to frontend HedgingPressureUpdate interface."""
    return {
        "eventType": "HEDGING_PRESSURE",
        "score": event.score,
        "direction": _map_hedging_direction(event.direction),
        "regime": _serialize_enum(event.regime),
        "regime_intensity": event.regime_intensity,
        "call_wall_strike": event.call_wall_strike,
        "put_wall_strike": event.put_wall_strike,
        "narrative": event.narrative,
        "timestamp": _serialize_datetime(event.timestamp),
    }


# ── Program Detection ────────────────────────────────────────────────────────


@register(ProgramDetectionEvent)
def serialize_program_detection(event: ProgramDetectionEvent) -> dict:
    """Serialize ProgramDetectionEvent to frontend ProgramDetectionEvent interface."""
    return {
        "eventType": "PROGRAM_DETECTION",
        "regime": _serialize_enum(event.regime),
        "confidence": event.confidence,
        "ofi_zscore": event.ofi_zscore,
        "method": event.method,
        "cumulative_volume": event.cumulative_volume,
        "duration_seconds": event.duration_seconds,
        "previous_regime": _serialize_enum(event.previous_regime),
    }


# ── Signal Events ────────────────────────────────────────────────────────────


@register(SignalGenerated)
def serialize_signal_generated(event: SignalGenerated) -> dict:
    """Serialize SignalGenerated to frontend SignalModel interface.

    If the event includes full_signal data (from orchestrator), emit the complete
    SignalModel payload. Otherwise, fall back to minimal payload for backward
    compatibility.
    """
    # If we have full signal data, emit complete SignalModel
    if event.full_signal:
        signal = event.full_signal
        # Normalize timestamp: strip timezone suffix for consistent format
        ts = signal.get("timestamp") or _serialize_datetime(event.timestamp)
        if isinstance(ts, str) and ts.endswith("+00:00"):
            ts = ts[:-6]
        return {
            "eventType": "SIGNAL_CREATED",
            "signal_id": str(signal.get("id", event.signal_id)),
            "instrument": signal.get("instrument", event.instrument),
            "signal_type": signal.get("signal_type", event.signal_type),
            "confidence": signal.get("confidence"),
            "timestamp": ts,
            "entry_price": signal.get("entry_price"),
            "targets": signal.get("targets", []),
            "stop_loss": signal.get("stop_loss"),
            "status": signal.get("status") or "ACTIVE",
            "bias_reasoning": signal.get("bias_reasoning") or "",
            "ai_provider": signal.get("ai_provider") or "",
            "ai_model": signal.get("ai_model") or "",
        }

    # Fallback: minimal payload for backward compatibility
    return {
        "eventType": "SIGNAL_CREATED",
        "signal_id": str(event.signal_id),
        "instrument": event.instrument,
        "signal_type": event.signal_type,
        "timestamp": _serialize_datetime(event.timestamp),
    }


@register(SignalUpdated)
def serialize_signal_updated(event: SignalUpdated) -> dict:
    """Serialize SignalUpdated to frontend SignalUpdated interface."""
    return {
        "eventType": "SIGNAL_UPDATED",
        "signal_id": str(event.signal_id),
        "update_type": event.update_type,
        "target_index": event.target_index,
    }


# ── Market Brief ─────────────────────────────────────────────────────────────


@register(MarketBriefEvent)
def serialize_market_brief(event: MarketBriefEvent) -> dict:
    """Serialize MarketBriefEvent to frontend MarketBrief interface."""
    return {
        "eventType": "MARKET_BRIEF",
        "content": event.content,
        "timestamp": _serialize_datetime(event.timestamp),
        "briefId": event.brief_id,
        "isWeekly": event.is_weekly,
    }


# ── History normalizers (request/reply payloads) ─────────────────────────────
# Brief/signal HISTORY is served over the WS request/reply channel. These map
# repository row dicts into the SAME field shapes the live MARKET_BRIEF /
# SIGNAL_CREATED frames use, so the client consumes history and live with one
# model.


def normalize_bar(bar) -> dict:
    """Map a stored minute bar to the chart-history wire shape."""
    return {
        "time": int(bar.epoch),
        "open": float(bar.open),
        "high": float(bar.high),
        "low": float(bar.low),
        "close": float(bar.close),
        "volume": int(bar.volume),
        "bidVolume": int(bar.bid_volume),
        "askVolume": int(bar.ask_volume),
    }


def normalize_large_trade(row: dict) -> dict:
    """Map a persisted large-trade alert row to the live trade wire shape."""
    return {
        "trade_id": str(row["trade_id"]),
        "instrument": str(row["instrument"]),
        "exchange_timestamp": _serialize_datetime(row.get("ts")),
        "price": float(row["price"]),
        "volume": int(row["trade_volume"]),
        "side": _serialize_enum(row["side"]),
    }


def normalize_brief_history(row: dict) -> dict:
    """Map a ``briefs.repository`` row dict to the wire brief shape."""
    generated_at = row.get("generated_at")
    return {
        "briefId": row.get("id"),
        "content": row.get("content"),
        "session": row.get("session"),
        "timestamp": _serialize_datetime(generated_at) if generated_at is not None else None,
        "isWeekly": bool(row.get("is_weekly")),
    }


def _history_signal_timestamp(payload: dict, generated_at: object) -> str | None:
    ts = payload.get("timestamp")
    if not ts and generated_at is not None:
        ts = _serialize_datetime(generated_at)
    if isinstance(ts, str) and ts.endswith("+00:00"):
        ts = ts[:-6]
    return ts or None


def normalize_signal_full(row: dict) -> dict:
    """Map a ``signals.repository`` row dict to the full wire signal shape
    (mirrors ``serialize_signal_generated``'s full branch)."""
    payload = row.get("payload") or {}
    return {
        "signal_id": str(payload.get("id") or row.get("id")),
        "instrument": payload.get("instrument") or row.get("instrument"),
        "signal_type": payload.get("signal_type") or row.get("signal_type"),
        "confidence": payload.get("confidence") or row.get("confidence"),
        "timestamp": _history_signal_timestamp(payload, row.get("generated_at")),
        "entry_price": payload.get("entry_price"),
        "targets": payload.get("targets", []),
        "stop_loss": payload.get("stop_loss"),
        "status": payload.get("status") or "ACTIVE",
        "bias_reasoning": payload.get("bias_reasoning") or "",
        "ai_provider": payload.get("ai_provider") or "",
        "ai_model": payload.get("ai_model") or "",
    }


def normalize_signal_summary(row: dict) -> dict:
    """Lightweight signal shape for list views. Status comes from the payload
    (the authoritative lifecycle state), not the row ``signal_type``."""
    payload = row.get("payload") or {}
    return {
        "signal_id": str(payload.get("id") or row.get("id")),
        "signal_code": payload.get("id") or row.get("id"),
        "signal_type": payload.get("signal_type") or row.get("signal_type"),
        "status": payload.get("status") or "ACTIVE",
        "confidence": payload.get("confidence") or row.get("confidence"),
        "timestamp": _history_signal_timestamp(payload, row.get("generated_at")),
    }


@register(MarketHolidayEvent)
def serialize_market_holiday(event: MarketHolidayEvent) -> dict:
    """Serialize MarketHolidayEvent to frontend MarketHolidayEvent interface."""
    return {
        "eventType": "MARKET_HOLIDAY",
        "date": event.date,
        "name": event.name,
        "type": event.type,
        "reason": event.reason,
        "exchange": event.exchange or "",
    }


# ── UOA Events ───────────────────────────────────────────────────────────────

# Map backend UOASignalType enum values → frontend UOASignalType union values.
# Backend: VOLUME_SPIKE | BLOCK_TRADE | SHORT_DATED_OTM | SKEW_SHIFT
# Frontend: BLOCK | SPIKE | UNUSUAL_RATIO | ACCUMULATION
_UOA_SIGNAL_TYPE_MAP: dict[str, str] = {
    "VOLUME_SPIKE": "SPIKE",
    "BLOCK_TRADE": "BLOCK",
    "SHORT_DATED_OTM": "SPIKE",
    "SKEW_SHIFT": "UNUSUAL_RATIO",
}

# Monotonic counter for event_id uniqueness (same symbol + timestamp edge case)
_uoa_event_counter: int = 0


@register(UOAEvent)
def serialize_uoa_event(event: UOAEvent) -> dict:
    """Serialize UOAEvent to frontend UOAEvent interface.

    Maps backend UOAEvent fields to frontend contract defined in
    client/src/types/events.ts.
    """
    global _uoa_event_counter
    _uoa_event_counter += 1

    # Generate unique event_id with counter to prevent collisions
    event_id = f"{event.symbol}_{event.timestamp.timestamp()}_{_uoa_event_counter}"

    # Map backend signal_type to frontend contract values
    frontend_signal_type = _UOA_SIGNAL_TYPE_MAP.get(
        event.signal_type.value, event.signal_type.value
    )

    # Format strike for display (e.g., "2800" or "2800.5")
    strike_display = (
        f"{event.strike:.0f}" if event.strike == int(event.strike) else f"{event.strike:.1f}"
    )

    # Build details string
    details_parts = [
        f"{event.option_type.value} @ {strike_display}",
        f"DTE: {event.dte}",
        f"Moneyness: {event.moneyness.value}",
    ]
    details = " | ".join(details_parts)

    # Infer bias from option type and trade side
    bias = "NEUTRAL"
    if event.trade_side.value == "BUY":
        bias = "BULLISH" if event.option_type.value == "CALL" else "BEARISH"
    elif event.trade_side.value == "SELL":
        bias = "BEARISH" if event.option_type.value == "CALL" else "BULLISH"

    return {
        "eventType": "UOA",
        "event_id": event_id,
        "timestamp": _serialize_datetime(event.timestamp),
        "symbol": event.symbol,
        "underlying": event.underlying,
        "strike": event.strike,
        "strike_display": strike_display,
        "expiry": event.expiry.isoformat() if event.expiry else None,
        "option_type": event.option_type.value,
        "signal_type": frontend_signal_type,
        "volume": event.volume,
        "open_interest": event.open_interest,
        "volume_oi_ratio": round(event.volume_oi_ratio, 2),
        "adv_multiple": round(event.volume_vs_adv, 1),
        "delta": round(event.delta, 2),
        "premium": round(event.premium, 2),
        "trade_side": event.trade_side.value,
        "dte": event.dte,
        "moneyness": event.moneyness.value,
        "severity": event.severity.value,
        "bias": bias,
        "details": details,
    }

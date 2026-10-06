"""Event serializers for converting Python dataclasses to JSON-ready dicts.

Each serializer converts a Python event to a dict matching the frontend contract
defined in frontend/src/types/events.ts. All output dicts include an 'eventType'
field matching the ContractEventType union in frontend/src/types/events.ts.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime
from enum import Enum
from typing import Any, Callable, TypeVar

from booksmart.core.timezone import to_local
from booksmart.core.types import (
    AbsorptionEvent,
    BBOEvent,
    CalendarEvent,
    DeltaUpdate,
    HedgingDirection,
    HedgingPressureUpdate,
    LevelReactionEvent,
    LiquidityKeyLevelEvent,
    LiquidityMarkerEvent,
    MarketBriefEvent,
    MarketHolidayEvent,
    OutlookRunCompleted,
    RegimeTransition,
    SignalGenerated,
    SignalUpdated,
    SpecialistCycleStored,
    SVIAlert,
    SVIUpdate,
    SweepEvent,
    TradeEvent,
)
from booksmart.episodes.events import EpisodeEvent
from booksmart.indicators.delta.reward import axis_r_verdict, delta_state
from booksmart.indicators.large_trades import (
    LargeTradeAlert,
    LargeTradeFollowThroughAlert,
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
    """Serialize DeltaUpdate to frontend DeltaUpdate interface.

    Each timeframe carries ``axis_r``, the reward verdict from
    ``indicators.delta.reward``, or ``None`` when the row cannot be read. The
    terminal renders it and does not recompute it: the predicate reads the
    per-product floors that ``products.templates.configure_reward_floors``
    installs into this process, and a browser has no way to know them.

    The 30m row additionally carries ``delta_state``, the header badge's
    BUYERS_PAYING / SELLERS_PAYING / BALANCED read, or ``None`` when the
    window is too thin to judge. Same reason it is computed here: its floor is
    per-product and calibrated (D386), and the browser has no way to know it.
    It rides the 30m row ALONE because that is the row the badge reads and the
    row the floor was measured on; emitting it on all seven with six nulls
    would make ``None`` mean both "not this timeframe" and "cannot judge".

    The comprehension below already copies each row to strip
    ``signal_horizon``; both fields go onto that copy, never onto
    ``event.timeframes``, which the tracker still owns.
    """
    timeframes = {
        name: {k: v for k, v in tf.items() if k != "signal_horizon"}
        for name, tf in event.timeframes.items()
    }
    for name, row in timeframes.items():
        verdict = axis_r_verdict(name, row)
        row["axis_r"] = None if verdict is None else asdict(verdict)
    if "30m" in timeframes:
        timeframes["30m"]["delta_state"] = delta_state(timeframes["30m"])
    return {
        "eventType": "DELTA",
        "instrument": event.instrument,
        "timestamp": _serialize_datetime(event.timestamp),
        "timeframes": timeframes,
        "session_cvd": event.session_cvd,
        # Frontend v2 explicit CVD fields (§4.3, additive). The legacy
        # ``session_cvd`` wire field above stays byte-identical for the old
        # client; the v2 frontend reads ONLY the two explicit fields.
        "killzone_cvd": event.killzone_cvd,
        "full_session_cvd": event.full_session_cvd,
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
        "composition_buy_pct": event.composition_buy_pct,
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
        # The chart anchors the square here, not on `timestamp`, which is when the
        # detector's scan finalised the candidate rather than when the tape made it (D456).
        "last_trade_time": _serialize_datetime(event.last_trade_time),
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
        "marker_state": event.marker_state,
        "distance_ticks": event.distance_ticks,
        "mbo_add_count": event.mbo_add_count,
        "mbo_delete_count": event.mbo_delete_count,
        "mbo_modify_count": event.mbo_modify_count,
        "size_bucket": event.size_bucket,
        "window_seconds": event.window_seconds,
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


# ── Signal Events ────────────────────────────────────────────────────────────

# P13-0 / P15 / P7 passthrough: forwarded VERBATIM when present and OMITTED when
# absent, so a signal predating a key keeps its wire shape byte-identical. ONE
# tuple for both normalizers; their drift is F4 in the bias-surface plan.
_PASSTHROUGH_KEYS = (
    "emission_decision",
    "declared_confidence",
    "placement_path",
    "episode_emission",
    "episode_type",
    "confirming_at",
    "level_price",
    "conviction",
    "conviction_threshold",
    "reemission_class",
    "reemission_seconds_since_flip",
    "reemission_suppressed",
)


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
        out = {
            "eventType": "SIGNAL_CREATED",
            "signal_id": str(signal.get("id", event.signal_id)),
            "instrument": signal.get("instrument", event.instrument),
            "signal_type": signal.get("signal_type", event.signal_type),
            "confidence": signal.get("confidence"),
            "timestamp": ts,
            "entry_price": signal.get("entry_price"),
            "targets": signal.get("targets", []),
            "stop_loss": signal.get("stop_loss"),
            "status": _signal_status(signal),
            "bias_reasoning": signal.get("bias_reasoning") or "",
            "ai_provider": signal.get("ai_provider") or "",
            "ai_model": signal.get("ai_model") or "",
        }
        for _key in _PASSTHROUGH_KEYS:
            if _key in signal:
                out[_key] = signal[_key]
        return out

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


def _signal_status(payload: dict) -> str:
    """The lifecycle status, or EMISSION for a row that has no lifecycle.

    An episode emission carries no ``status`` on purpose and nothing ever
    resolves one, so the bare ACTIVE fallback reported it as a live signal for
    ever. A real pre-lifecycle signal still falls back to ACTIVE (D460). Shared
    with the LIVE serializer, which carried the same bare fallback and so the
    same bug (F4 in the bias-surface plan).
    """
    status = payload.get("status")
    if status:
        return str(status)
    return "EMISSION" if payload.get("episode_emission") else "ACTIVE"


def normalize_signal_full(row: dict) -> dict:
    """Map a ``signals.repository`` row dict to the full wire signal shape
    (mirrors ``serialize_signal_generated``'s full branch)."""
    payload = row.get("payload") or {}
    out = {
        "signal_id": str(payload.get("id") or row.get("id")),
        "instrument": payload.get("instrument") or row.get("instrument"),
        "signal_type": payload.get("signal_type") or row.get("signal_type"),
        "confidence": payload.get("confidence") or row.get("confidence"),
        "timestamp": _history_signal_timestamp(payload, row.get("generated_at")),
        "entry_price": payload.get("entry_price"),
        "targets": payload.get("targets", []),
        "stop_loss": payload.get("stop_loss"),
        "status": _signal_status(payload),
        "bias_reasoning": payload.get("bias_reasoning") or "",
        "ai_provider": payload.get("ai_provider") or "",
        "ai_model": payload.get("ai_model") or "",
    }
    for _key in _PASSTHROUGH_KEYS:
        if _key in payload:
            out[_key] = payload[_key]
    return out


def normalize_signal_summary(row: dict) -> dict:
    """Lightweight signal shape for list views. Status comes from the payload
    (the authoritative lifecycle state), not the row ``signal_type``."""
    payload = row.get("payload") or {}
    out = {
        "signal_id": str(payload.get("id") or row.get("id")),
        "signal_code": payload.get("id") or row.get("id"),
        "signal_type": payload.get("signal_type") or row.get("signal_type"),
        "status": _signal_status(payload),
        "confidence": payload.get("confidence") or row.get("confidence"),
        "timestamp": _history_signal_timestamp(payload, row.get("generated_at")),
    }
    # Omitted rather than null-filled when absent, so an AI signal's summary
    # shape stays byte-identical to what the frontend already parses.
    if "episode_emission" in payload:
        out["episode_emission"] = payload["episode_emission"]
    return out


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
# Backend: VOLUME_SPIKE | BLOCK_TRADE | SHORT_DATED_OTM
# Frontend: SPIKE | BLOCK | OTM
_UOA_SIGNAL_TYPE_MAP: dict[str, str] = {
    "VOLUME_SPIKE": "SPIKE",
    "BLOCK_TRADE": "BLOCK",
    "SHORT_DATED_OTM": "OTM",
}

# Monotonic counter for event_id uniqueness (same symbol + timestamp edge case)
_uoa_event_counter: int = 0


@register(UOAEvent)
def serialize_uoa_event(event: UOAEvent) -> dict:
    """Serialize UOAEvent to frontend UOAEvent interface.

    Maps backend UOAEvent fields to frontend contract defined in
    frontend/src/types/events.ts.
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
        "session_volume": event.session_volume,
        "open_interest": event.open_interest,
        "volume_oi_ratio": (
            None if event.volume_oi_ratio is None else round(event.volume_oi_ratio, 2)
        ),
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


# ── Frontend v2 data plane (plan §4.3) ───────────────────────────────────────
# New broadcast events. Field names below ARE the contract
# (frontend/contract/ws_contract.json); pure addition — nothing above changed.


@register(LargeTradeAlert)
def serialize_large_trade_alert(event: LargeTradeAlert) -> dict:
    """Serialize LargeTradeAlert to the LARGE_TRADE wire shape."""
    return {
        "eventType": "LARGE_TRADE",
        "ts": _serialize_datetime(event.alert_timestamp),
        "instrument": event.instrument,
        "price": event.price,
        "volume": event.trade_volume,
        "side": _serialize_enum(event.side),
        "threshold": event.threshold_contracts,
        "trade_id": event.trade_id,
    }


@register(LargeTradeFollowThroughAlert)
def serialize_large_trade_followthrough_alert(
    event: LargeTradeFollowThroughAlert,
) -> dict:
    """Serialize LargeTradeFollowThroughAlert to the LARGE_TRADE_FT wire shape."""
    return {
        "eventType": "LARGE_TRADE_FT",
        "ts": _serialize_datetime(event.triggered_at),
        "instrument": event.instrument,
        "side": _serialize_enum(event.side),
        "stage": event.stage,
        "volume_total": event.volume_total,
        "threshold": event.threshold,
        "contributing_trades": event.contributing_trades,
        "originating_trade_id": event.originating_trade_id,
        "window_start": _serialize_datetime(event.window_start),
        "window_end": _serialize_datetime(event.window_end),
    }


def level_reaction_naked(evidence: object) -> bool:
    """True when a level-reaction event ran the monitor's naked (no-block) path.

    The monitor stamps ``evidence["path"] = "naked"`` on every naked-level
    transition (``_naked_test_step`` / the naked guard in ``_break_step``); the
    event itself carries no dedicated flag. Shared by the live serializer and
    the ``level_reactions`` history normalizer so both derive identically.
    """
    return bool(isinstance(evidence, dict) and evidence.get("path") == "naked")


@register(LevelReactionEvent)
def serialize_level_reaction(event: LevelReactionEvent) -> dict:
    """Serialize LevelReactionEvent to the LEVEL_REACTION wire shape.

    ``outcome`` carries the terminal S* scenario and is null on non-terminal
    transitions (APPROACH/TEST/...), matching the event's ``scenario`` field.
    """
    return {
        "eventType": "LEVEL_REACTION",
        "ts": _serialize_datetime(event.timestamp),
        "instrument": event.instrument,
        "level_price": event.price,
        "tier": event.tier,
        "kind": event.role,
        "state": event.state,
        "prev_state": event.previous_state,
        "outcome": event.scenario,
        "naked": level_reaction_naked(event.evidence),
    }


def serialize_volume_profile_state(state: dict, *, timestamp: datetime) -> dict:
    """Build the VOLUME_PROFILE payload from ``VolumeProfileTracker.get_state()``."""
    prior = state.get("prior_day")
    return {
        "eventType": "VOLUME_PROFILE",
        "ts": _serialize_datetime(timestamp),
        "instrument": state.get("instrument", ""),
        "poc": state.get("poc"),
        "poc_volume": state.get("poc_volume"),
        "poc_delta": state.get("poc_delta"),
        "vah": state.get("value_area_high"),
        "val": state.get("value_area_low"),
        "value_area_pct": state.get("value_area_pct"),
        "session_high": state.get("session_high"),
        "session_low": state.get("session_low"),
        "hvns": [
            {
                "price": node.get("price"),
                "volume": node.get("volume"),
                "delta": node.get("delta"),
            }
            for node in (state.get("high_volume_nodes") or [])
        ],
        # The per-bin distribution, passed through in the shape snapshot() and
        # history_api already ship, so the frontend needs one parser rather than
        # two (VD8). Widest profile ever recorded on any product is 84 buckets
        # at 6,207 bytes, against a 240 KB page budget.
        "price_buckets": state.get("price_buckets") or [],
        "prior_day": (
            {
                "date": prior.get("date"),
                "poc": prior.get("poc"),
                "vah": prior.get("value_area_high"),
                "val": prior.get("value_area_low"),
            }
            if prior
            else None
        ),
    }


# COB ladder bins are hard-capped on the wire (payload discipline, D27). The
# default CobConfig yields ~25 bins; the cap only guards pathological books.
_COB_MAX_BINS = 120


def serialize_cob_snapshot(
    snapshot, dynamics: dict, *, instrument: str, timestamp: datetime
) -> dict:
    """Build the COB_SNAPSHOT payload from a ``CobSnapshot`` + marker summary.

    ``dynamics`` is ``LiquidityMarker.get_summary()`` (via
    ``heatmap.get_dynamics_summary``) — the source of the book-balance totals
    and the liquidity regime axes. Undefined balance (empty book) is null,
    never a fabricated 0.5.
    """
    bid_total = dynamics.get("bid_total") or 0
    ask_total = dynamics.get("ask_total") or 0
    near_bid = dynamics.get("near_bid") or 0
    near_ask = dynamics.get("near_ask") or 0
    return {
        "eventType": "COB_SNAPSHOT",
        "ts": _serialize_datetime(timestamp),
        "instrument": instrument,
        "mid": snapshot.mid,
        "bins": [
            {"price": row.bin_price, "bid": row.bid, "ask": row.ask}
            for row in snapshot.rows[:_COB_MAX_BINS]
        ],
        "blocks": [
            {"price": block.price, "size": block.size, "side": block.side, "age_s": block.age_s}
            for block in snapshot.blocks
        ],
        # The gate the blocks above were filtered by. The display path floors at 1
        # (D483), so the chart's MIN BLOCK SIZE gear is the only working floor and
        # this is what tells it so. Snapshot-sourced, never ``CobConfig()``.
        "block_min_size": snapshot.block_min_size,
        # The product's signal floor, which the key-level flags count from (D619).
        "signal_block_min_size": snapshot.signal_block_min_size,
        "balance": {
            "bid_pct": (
                round(bid_total / (bid_total + ask_total), 4)
                if (bid_total + ask_total) > 0
                else None
            ),
            "near_bid_pct": (
                round(near_bid / (near_bid + near_ask), 4)
                if (near_bid + near_ask) > 0
                else None
            ),
        },
        "regime": {
            "state": dynamics.get("regime"),
            "confidence": dynamics.get("regime_confidence"),
            "shift_ticks": dynamics.get("regime_shift_ticks"),
            "shift_basis": dynamics.get("regime_shift_basis"),
            # A duration, not an epoch: both operands are on the feed clock, so
            # the browser's own clock never enters the reading. The animation
            # clause this carried was refuted in D501 (D499 council F4, D501).
            "dwell_s": dynamics.get("regime_dwell_seconds"),
        },
    }


# The 9 fixed Regime Monitor rungs (frontend-v2 plan §4.3 / data-contracts
# RegimeUpdate). 12h/24h are returns-only context rows on the tracker.
_REGIME_TIMEFRAMES = ("5m", "10m", "15m", "30m", "1h", "4h", "8h", "12h", "24h")


def serialize_regime_update(
    state: dict,
    *,
    timestamp: datetime,
    anchors: list[dict] | None = None,
) -> dict:
    """Build the REGIME_UPDATE payload from ``DeltaTracker.get_state()``.

    Field names match the tracker rows exactly (no remapping). A missing row
    or axis surfaces as ``null`` — window unfilled / off-ladder / axis dark —
    and is NEVER coerced to 0 or to BALANCED/QUIET.

    ``anchors`` (#109) carries ``RegimeTransitionDetector.confirmed_anchors()``
    verbatim: per monitored (axis, window) pair, the detector's CONFIRMED label
    and when it began. It is a sibling of ``timeframes`` rather than a field on
    each rung on purpose — the detector watches five pairs (PRICE 15m/30m/1h,
    VOL 30m/1h) out of the ladder's many rungs, and folding it in would imply
    every rung has a confirmed label. It also travels beside the ladder, not
    inside it, because the two answer different questions: the ladder says what
    the label is NOW, the anchor says which label the detector has confirmed
    and since when, and during a pending streak those legitimately differ.

    Absent detector -> ``[]``, which reads as "nothing confirmed yet" and makes
    a consumer render the hold as unknown. Never omit the key: a consumer that
    distinguishes missing-from-empty would then treat an old frame and a quiet
    detector as the same thing.
    """
    timeframes = state.get("timeframes") or {}
    out: dict[str, dict] = {}
    for name in _REGIME_TIMEFRAMES:
        row = timeframes.get(name) or {}
        out[name] = {
            "price_regime": row.get("price_regime"),
            "vol_regime": row.get("vol_regime"),
            "returns_points": row.get("returns_points"),
            "range_points": row.get("range_points"),
        }
    return {
        "eventType": "REGIME_UPDATE",
        "ts": _serialize_datetime(timestamp),
        "instrument": state.get("instrument", ""),
        "timeframes": out,
        "anchors": list(anchors or []),
    }


# OPTIONS_LADDER — per-bucket keys surfaced at the bucket level (everything
# else in the engine's hedging dict passes through as opaque ``components``,
# so revived/new component scores — e.g. oi_shift_score, future dealer-flow
# fields — reach the frontend without a serializer change).
_HEDGING_NON_COMPONENT_KEYS = frozenset(
    {
        "score",
        "direction",
        "regime",
        "regime_intensity",
        "narrative",
        "call_wall_strike",
        "put_wall_strike",
        "oi_coverage",
        "gex_basis",
        "buckets",
    }
)

# Ladder rows per side, by |net GEX| (contract cap; the engine currently
# produces up to 5/side — see run report).
_LADDER_MAX_PER_SIDE = 12


def _ladder_wall(strike, gex) -> dict | None:
    """A wall dict, or null when the engine found no wall (strike 0/absent)."""
    if strike is None or strike <= 0:
        return None
    return {"strike": strike, "gex": gex}


def _ladder_rows(gex_ladder: dict | None) -> list[dict]:
    rows: list[dict] = []
    for side in ("above", "below"):
        for entry in ((gex_ladder or {}).get(side) or [])[:_LADDER_MAX_PER_SIDE]:
            rows.append({"strike": entry.get("strike"), "gex": entry.get("net_gex")})
    return rows


def _ladder_bucket_hedging(hedging: dict) -> dict:
    return {
        "score": hedging.get("score"),
        "direction": hedging.get("direction"),
        "regime": hedging.get("regime"),
        "regime_intensity": hedging.get("regime_intensity"),
        "components": {
            key: value
            for key, value in hedging.items()
            if key not in _HEDGING_NON_COMPONENT_KEYS
        },
    }


def serialize_options_ladder(
    *, hedging: dict, snapshot: dict, symbol: str, timestamp: datetime
) -> dict:
    """Build the OPTIONS_LADDER payload from the engine's latest cycle output.

    ``hedging`` is ``OptionsEngine.get_latest_hedging_pressure()`` (carries
    ``buckets``); ``snapshot`` is ``get_latest_snapshot()`` (top-level spot /
    coverage). Serialization rules (plan §4.3): engine-omitted buckets stay
    ABSENT; a null ``zero_gamma`` is qualified by ``zero_gamma_status``, which
    separates a one-sided book from a view that never ran the profile; each
    bucket's hedging components dict is an opaque pass-through. ``basis`` (CBOE
    index→futures snapshot basis) is not surfaced by the engine today — null,
    rendered "—" (degradation contract).
    """
    buckets_out: dict[str, dict] = {}
    for name, bucket in (hedging.get("buckets") or {}).items():
        bucket_snapshot = bucket.get("snapshot") or {}
        buckets_out[name] = {
            "net_gex": bucket_snapshot.get("total_gex"),
            "gross_gex": bucket_snapshot.get("gross_gex"),
            "call_wall": _ladder_wall(
                bucket_snapshot.get("call_wall_strike"),
                bucket_snapshot.get("call_wall_gex"),
            ),
            "put_wall": _ladder_wall(
                bucket_snapshot.get("put_wall_strike"),
                bucket_snapshot.get("put_wall_gex"),
            ),
            "zero_gamma": bucket_snapshot.get("zero_gamma"),
            "zero_gamma_status": bucket_snapshot.get("zero_gamma_status"),
            "pc_ratio": bucket_snapshot.get("pc_ratio"),
            "ladder": _ladder_rows(bucket_snapshot.get("gex_ladder")),
            "hedging": _ladder_bucket_hedging(bucket.get("hedging") or {}),
            "unavailable_reason": bucket.get("unavailable_reason"),
        }
    return {
        "eventType": "OPTIONS_LADDER",
        "ts": _serialize_datetime(timestamp),
        "instrument": symbol,
        "spot": snapshot.get("spot_price"),
        "basis": None,
        "oi_coverage": snapshot.get("oi_coverage"),
        "gex_basis": snapshot.get("gex_basis"),
        "buckets": buckets_out,
    }


# KILLZONE_UPDATE — the current trading session (frontend v2 §4.3 / P3-0). The
# scheduler models four continuous 24h sessions (SYDNEY/ASIA/LONDON/NEW_YORK),
# always current — there is no multiplier/active/window field (the killzone-slot
# machinery was removed). The static session windows ship in HELLO's ``sessions``
# array, so the event carries only ``ts`` + ``name``.
@dataclass(frozen=True)
class KillzoneUpdate:
    """WS-plane message: the current trading session and emission time.

    ``name`` is ``KillzoneScheduler.get_current_session()`` verbatim (a bare
    session string); published on the EventBus by the ``main.py`` killzone loop
    and picked up by the WS server like the other broadcast events.

    ``phase`` is the market tristate (#112, D123): ``"open"`` or ``"break"``. There
    is no ``"closed"`` frame — an extended closure publishes nothing at all, which
    is the behaviour the client already reads as closed. ``resumes_at`` is the end
    of the CURRENT scheduled break in UTC, set only when ``phase == "break"``, so
    the client can say how long the halt has left without owning a second copy of
    the exchange calendar.
    """

    name: str
    timestamp: datetime
    phase: str = "open"
    resumes_at: datetime | None = None


@register(KillzoneUpdate)
def serialize_killzone_update(event: KillzoneUpdate) -> dict:
    """Serialize KillzoneUpdate to the KILLZONE_UPDATE wire shape."""
    return {
        "eventType": "KILLZONE_UPDATE",
        "ts": _serialize_datetime(event.timestamp),
        "name": event.name,
        "phase": event.phase,
        "resumesAt": _serialize_datetime(event.resumes_at) if event.resumes_at else None,
    }


@register(OutlookRunCompleted)
def serialize_outlook_run_completed(event: OutlookRunCompleted) -> dict:
    """Serialize OutlookRunCompleted to the OUTLOOK wire shape: a trigger, not the run."""
    return {
        "eventType": "OUTLOOK",
        "ts": _serialize_datetime(event.timestamp),
        "id": event.id,
        "frame": event.frame,
        "trigger": event.trigger,
        "status": event.status,
    }


@register(SpecialistCycleStored)
def serialize_specialist_cycle_stored(event: SpecialistCycleStored) -> dict:
    """Serialize SpecialistCycleStored to the SPECIALIST_CYCLE wire shape: a trigger."""
    return {
        "eventType": "SPECIALIST_CYCLE",
        "ts": _serialize_datetime(event.timestamp),
        "cycleId": event.cycle_id,
        "cycleMode": event.cycle_mode,
    }


# REGIME_TRANSITION — additive live broadcast (frontend v2 §5W2 P14-0). Mirrors the
# durable ``regime_transitions`` ROW SUBSET (core/models.regime_transition_to_row_dict)
# so a client consumes the live frame and the ``regime_transitions`` history domain with
# ONE model: ``grade`` is lifted out of the conjunction record and ``conjunction_json`` is
# its JSON exactly as the writer persists them. ``direction`` is deliberately NOT on the
# wire (reconstructible from ``new_label`` client-side, per the model). ``advisory_sent``
# is False on the live frame: the send decision is made by the combined advisory/persist
# handler (main.py) at INSERT time — downstream of and independent from this read-only WS
# bridge, so a live frame cannot carry it; the ✉ tick surfaces on history reload. Dark
# until the detector enables (AI_REGIME_TRANSITION_ENABLED) — no event fires when off.
@register(RegimeTransition)
def serialize_regime_transition(event: RegimeTransition) -> dict:
    """Serialize RegimeTransition to the REGIME_TRANSITION wire shape."""
    conjunction = event.conjunction
    return {
        "eventType": "REGIME_TRANSITION",
        "created_at": _serialize_datetime(event.timestamp),
        "axis": event.axis,
        "window": event.window,
        "previous_label": event.previous_label,
        "new_label": event.new_label,
        "kind": event.kind,
        "magnitude": event.magnitude,
        "vol_regime": event.vol_regime,
        "window_fill_pct": event.window_fill_pct,
        "confirmed_minutes": event.confirmed_minutes,
        "held_minutes": event.held_minutes,
        "grade": conjunction.get("grade") if conjunction else None,
        "conjunction_json": json.dumps(conjunction) if conjunction else None,
        "advisory_sent": False,
    }


# EPISODE - the pattern-episode tape (P6). Mirrors the durable ``pattern_episodes``
# ROW SUBSET (core/models.episode_event_to_row_dict) so the live frame and the
# ``pattern_episodes`` history domain feed ONE client model, which is the rule
# REGIME_TRANSITION set above. Three departures from the row, each load-bearing:
#
# ``ts`` carries ``resolved_at``. The NAME is not cosmetic. protocol.ts coerces ISO
# to epoch seconds for exactly two top-level names, ``ts`` and ``timestamp``, and the
# tape reads the stamp through a finite-number guard that SKIPS a row whose stamp came
# back null. A frame naming this field ``resolved_at`` would be dropped one row at a
# time with no error at either end. ``large_trade_fts`` ships ``triggered_at`` under
# ``ts`` for the same reason.
#
# ``verdict`` ships as ``.value``. It is a str-Enum, which stringifies to
# ``EpisodeVerdict.PROMOTED`` through some paths and ``PROMOTED`` through others.
#
# ``priors`` is deliberately NOT on the wire: a detector-parameter dump the tape has
# nowhere to put, and the field DE-33 records as incomplete.
#
# Dark unless the episode log enables. ``EpisodeRunner.subscribe`` is what captures the
# bus, and main.py calls it only under ``episodes.log_enabled``, so an unsubscribed
# runner publishes nothing and no frame reaches a client.
@register(EpisodeEvent)
def serialize_episode(event: EpisodeEvent) -> dict:
    """Serialize EpisodeEvent to the EPISODE wire shape."""
    return {
        "eventType": "EPISODE",
        "ts": _serialize_datetime(event.resolved_at),
        "instrument": event.instrument,
        "episode_type": event.episode_type,
        "side": event.side,
        "level_price": event.level_price,
        "verdict": event.verdict.value,
        "opened_at": _serialize_datetime(event.opened_at),
        "duration_seconds": event.duration_seconds,
        "session_bucket": event.session_bucket,
        "instant_regime": event.instant_regime,
        "confirmed_regime": event.confirmed_regime,
        "transitions": [[phase, at.isoformat()] for phase, at in event.transitions],
    }

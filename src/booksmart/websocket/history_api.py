"""Generic ranged-history dispatcher + user-settings actions (frontend v2 P1c).

ONE ``get_history`` dispatcher over a per-domain registry (plan §4.4), on the
count-based ``before``/``since`` paging contract locked as D-H2 in
``docs/frontend-spec/historical-backfill-plan.md``.

Two properties callers get wrong. An EMPTY page means end-of-history and a SHORT
page does not, because the byte-budget guard below can return fewer than
``limit`` rows. And instrument keying is server-side per data family (D-H3), so
an options domain keyed on a futures contract code matches nothing.

Rows carry the SAME field names as the live event serializers, so one client
model serves both. Reads are tolerant: PostgreSQL down → empty rows, never an
exception (mirrors ``BarRepository``).
"""

from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import Any, Callable

from sqlalchemy import select

from booksmart.core.booksmart_data_models import (
    BdRegimeTransitionModel,
    FlowAbsorptionEventModel,
    LevelReactionModel,
    MarketBriefModel,
    OptionsSnapshotModel,
    OptionsStrikeDataModel,
    OutlookRunModel,
    SignalAttemptModel,
    SignalEventModel,
    StagingFusionPanelModel,
    StagingMarketBriefModel,
    StagingMechDirectiveModel,
    StagingSpecialistFindingModel,
    UserSettingModel,
)
from booksmart.core.market_hours import ET_TZ
from booksmart.core.models import (
    AbsorptionEventModel,
    DailyBarModel,
    DataCoverageModel,
    DeltaMetricModel,
    EpisodeLogModel,
    HedgingPressureModel,
    LargeTradeAlertModel,
    LargeTradeFollowThroughModel,
    LiquidityDynamicsModel,
    LiquidityKeyLevelModel,
    LiquidityRegimeModel,
    SessionCVDModel,
    SVIAlertModel,
    SVIMetricModel,
    SweepEventModel,
    TradeModel,
    UOAEventModel,
    VolumeProfileSnapshotModel,
)
from booksmart.core.specialist_cadence import CADENCES, read_cadence, write_cadence
from booksmart.feeds.bars.repository import MinuteBarModel
from booksmart.feeds.bars.series import SOURCE_HISTORY, SOURCE_LIVE
from booksmart.options.trading_dte import trading_dte
from booksmart.websocket.serializers import (
    _UOA_SIGNAL_TYPE_MAP,
    level_reaction_naked,
)

logger = logging.getLogger(__name__)


class BadRequestError(Exception):
    """Client-facing request error; ``str(e)`` becomes the reply's error code."""


# ── Paging constants ─────────────────────────────────────────────────────────

DEFAULT_LIMIT = 1000
MAX_LIMIT = 5000
# Per-strike pages are DTE/band-scoped and capped tighter (plan §4.4).
OPTIONS_STRIKES_CAP = 2500
OPTIONS_STRIKES_BAND_PCT_DEFAULT = 0.05
# Volume-profile snapshots carry full per-bin distributions (price_buckets);
# a handful of days already saturates the byte budget, so the domain cap is
# small (the client browses day-by-day).
VOLUME_PROFILE_CAP = 10
# Row-payload byte budget per reply page (D27: every reply < 256 KiB, well inside
# the 2 MiB frame bound). Trimming drops the OLDEST rows only, which leaves
# count-based paging intact because only an EMPTY page signals end-of-history.
PAGE_BYTE_BUDGET = 240 * 1024
# Front-month resolution window when the request has no ``since`` (matches the
# client's HISTORY_MAX_LOOKBACK_HOURS = 168h fetch ceiling).
_RESOLVE_WINDOW_SECONDS = 168 * 3600

_SETTINGS_VALUE_MAX_BYTES = 64 * 1024


# ── Value coercion helpers (Numeric → float, datetime → ISO) ─────────────────


def _f(value: Any) -> float | None:
    return float(value) if value is not None else None


def _i(value: Any) -> int | None:
    return int(value) if value is not None else None


def _iso(value: datetime | None) -> str | None:
    return value.isoformat() if value is not None else None


def _date_epoch(value: date | None) -> int | None:
    """Midnight-UTC epoch for a Date-keyed row (the chart's bar time axis)."""
    if value is None:
        return None
    return int(datetime(value.year, value.month, value.day, tzinfo=timezone.utc).timestamp())


def _session_trade_date(ts: datetime) -> date:
    """CME/COMEX trade date of a bar's UTC timestamp — the house 18:00 ET session
    convention. MIRRORS ``ai/specialists/runtime.py`` ``_session_date`` (source of
    truth): the session for trade date ``d`` opens 18:00 ET the prior calendar day, so
    an 18:00-or-later ET bar belongs to the NEXT calendar day's session. Computed in
    Python (zoneinfo ET) rather than SQL because DST-correct session bucketing is not
    portably expressible across the sqlite test harness (no tz database) and Postgres."""
    if ts.tzinfo is None:
        # sqlite (test harness) round-trips DateTime(timezone=True) as naive UTC; treat
        # naive as UTC (as runtime._session_date does) so astimezone never assumes local.
        ts = ts.replace(tzinfo=timezone.utc)
    et = ts.astimezone(ET_TZ)
    if et.hour >= 18:
        return et.date() + timedelta(days=1)
    return et.date()


# Minute-scan lookback (in days) when aggregating minute_bars into the daily fallback:
# enough calendar days to yield ``limit`` COMPLETE trade dates (weekend-padded) so the
# returned page is never a partial oldest session.
_DAILY_AGG_LOOKBACK_MULT = 2
_DAILY_AGG_LOOKBACK_PAD_DAYS = 7
# The daily fallback folds the whole minute tape in Python (ET-DST trade-date bucketing
# is not portably expressible in SQL across sqlite and Postgres), so each 1D page
# re-scans it. A completed trade date's minutes are immutable, so memoizing cannot stale.
_DAILY_AGG_CACHE_TTL_S = 60.0
_DAILY_AGG_CACHE_MAX = 16


# ── History row normalizers (shape parity with the live serializers) ─────────


def normalize_absorption_history(row: AbsorptionEventModel) -> dict:
    """Persisted absorption row → the live ABSORPTION field names."""
    return {
        "timestamp": _iso(row.timestamp),
        # The chart's anchor (D456). Nullable in the schema, so the client falls back to
        # `timestamp`; measured null in 0 of 1,448 rows, so the fallback guards the type.
        "last_trade_time": _iso(row.last_trade_time),
        "price_level": _f(row.price_level),
        "volume": _i(row.volume),
        "side": row.side,
        "time_window_ms": row.time_window_ms,
        "aggressor_trades": row.aggressor_trades,
        "detection_method": row.detection_method,
        "threshold_used": row.threshold_used,
        "price_impact": _f(row.price_impact),
        "volume_delta_ratio": _f(row.volume_delta_ratio),
        "measurement_windows_minutes": row.measurement_windows_minutes or [],
    }


def normalize_sweep_history(row: SweepEventModel) -> dict:
    """Persisted sweep row → the live SWEEP field names."""
    return {
        "timestamp": _iso(row.timestamp),
        "price_level": _f(row.price_level),
        "volume": _i(row.volume),
        "side": row.side,
        "time_window_ms": row.time_window_ms,
        "aggressor_trades": row.aggressor_trades,
        "detection_method": row.detection_method,
        "threshold_used": row.threshold_used,
        "price_impact": _f(row.price_impact),
        "volume_delta_ratio": _f(row.volume_delta_ratio),
    }


def normalize_delta_history(row: DeltaMetricModel) -> dict:
    """delta_metrics row → the live per-timeframe DELTA field names.

    Persisted-subset parity: the live warmth fields (bucket_count /
    elapsed_seconds / window_fill_pct) and the bar-derived returns are not
    persisted and are therefore absent (backfill plan §1).
    """
    return {
        "timestamp": _iso(row.timestamp),
        "instrument": row.instrument,
        "timeframe": row.timeframe,
        "delta": _i(row.delta),
        "buy_volume": _i(row.buy_volume),
        "sell_volume": _i(row.sell_volume),
        "imbalance": _f(row.imbalance),
        "delta_rate": _f(row.delta_rate),
        "trade_count": row.trade_count,
    }


def normalize_session_cvd_history(row: SessionCVDModel) -> dict:
    """session_cvd row → its table shape (no live event twin; the value is the
    killzone-window CVD — the column was renamed ``window_cvd`` in 0016)."""
    return {
        "timestamp": _iso(row.timestamp),
        "instrument": row.instrument,
        "window_cvd": _i(row.window_cvd),
    }


def normalize_daily_bar_history(row: DailyBarModel) -> dict:
    """daily_bars row → the ``normalize_bar`` wire shape (feeds the 1D chart)."""
    return {
        "time": _date_epoch(row.trade_date),
        "open": _f(row.open),
        "high": _f(row.high),
        "low": _f(row.low),
        "close": _f(row.close),
        "volume": _i(row.volume) or 0,
        "bidVolume": _i(row.bid_volume) or 0,
        "askVolume": _i(row.ask_volume) or 0,
    }


def normalize_svi_history(row: SVIMetricModel) -> dict:
    """svi_metrics row → the live SVI field names (persisted subset: the live
    warmth fields window_seconds/sample_count/window_fill_pct are absent)."""
    return {
        "timestamp": _iso(row.timestamp),
        "instrument": row.instrument,
        "bucket_volume": row.bucket_volume,
        "buckets_completed": row.buckets_completed,
        "bucket_duration_seconds": _f(row.bucket_duration_seconds),
        "signed_imbalance": _f(row.signed_imbalance),
        "signed_pressure_short": _f(row.signed_pressure_short),
        "signed_pressure_long": _f(row.signed_pressure_long),
        "signed_pressure_ema": _f(row.signed_pressure_ema),
        "composition_buy_pct": _f(row.composition_buy_pct),
        "cum_signed_volume": _i(row.cum_signed_volume),
        "persistence_lag1": _f(row.persistence_lag1),
        "persistence_lag_k": row.persistence_lag_k,
        "run_length": row.run_length,
        "sign_flip_rate": _f(row.sign_flip_rate),
        "imbalance_dispersion": _f(row.imbalance_dispersion),
        "lead_corr_k": _f(row.lead_corr_k),
        "pressure_price_divergence": row.pressure_price_divergence,
        "flow_regime": row.flow_regime,
    }


def normalize_svi_alert_history(row: SVIAlertModel) -> dict:
    """svi_alerts row → the live SVI_ALERT field names (window_seconds is
    live-only and absent)."""
    return {
        "timestamp": _iso(row.ts),
        "instrument": row.instrument,
        "flow_regime": row.flow_regime,
        "previous_regime": row.previous_regime,
        "signed_pressure_short": _f(row.signed_pressure_short),
        "persistence_lag1": _f(row.persistence_lag1),
        "message": row.message,
    }


def normalize_flow_absorption_history(row: FlowAbsorptionEventModel) -> dict:
    """flow_absorption_events row → its table shape (no live WS event twin)."""
    return {
        "ts": _iso(row.ts),
        "instrument": row.instrument,
        "detection_method": row.detection_method,
        "timeframe": row.timeframe,
        "window_seconds": _f(row.window_seconds),
        "side": row.side,
        "returns_points": _f(row.returns_points),
        "directional_return_points": _f(row.directional_return_points),
        "returns_floor_points": _f(row.returns_floor_points),
        "delta": _f(row.delta),
        "delta_threshold": _f(row.delta_threshold),
        "ft_volume_total": _f(row.ft_volume_total),
        "originating_trade_id": row.originating_trade_id,
        "signal_horizon": row.signal_horizon,
    }


def normalize_large_trade_history(row: LargeTradeAlertModel) -> dict:
    """large_trade_alerts row → the live LARGE_TRADE field names (§4.3)."""
    return {
        "ts": _iso(row.ts),
        "instrument": row.instrument,
        "price": _f(row.price),
        "volume": _i(row.trade_volume),
        "side": row.side,
        "threshold": row.threshold_contracts,
        "trade_id": row.trade_id,
    }


# public.trades stores Rithmic's aggressor code, large_trade_alerts the Side enum value,
# and the client reads side with a /sell/i test, so an untranslated integer renders as a
# BUY. Only 1 and 2 occur (trades-display-floor.md); anything else yields None.
_TRADE_SIDE_WIRE = {1: "BUY", 2: "SELL"}


def normalize_trade_history(row: TradeModel) -> dict:
    """trades row -> the LARGE_TRADE field names, minus threshold (D383).

    There is no threshold on a trades row: the drawing floor is the request's
    ``params.min_volume``. Emitting it under that name would hand the frontend's
    overlay-floor store a number that is not a backend floor.
    """
    return {
        "ts": _iso(row.ts),
        "instrument": row.instrument,
        "price": _f(row.price),
        "volume": _i(row.volume),
        "side": _TRADE_SIDE_WIRE.get(row.side),
        "trade_id": row.trade_id,
    }


def normalize_large_trade_ft_history(row: LargeTradeFollowThroughModel) -> dict:
    """large_trade_followthroughs row → the live LARGE_TRADE_FT field names."""
    return {
        "ts": _iso(row.triggered_at),
        "instrument": row.instrument,
        "side": row.side,
        "stage": row.stage,
        "volume_total": _i(row.volume_total),
        "threshold": row.threshold,
        "contributing_trades": row.contributing_trades,
        "originating_trade_id": row.originating_trade_id,
        "window_start": _iso(row.window_start),
        "window_end": _iso(row.window_end),
    }


def normalize_key_level_history(row: LiquidityKeyLevelModel) -> dict:
    """liquidity_key_levels row → the live LIQUIDITY_KEY_LEVEL field names,
    plus ``timestamp`` (paging identity — additive on the history side only;
    the live serializer stays byte-identical per the P1 rule)."""
    normalized = {
        "timestamp": _iso(row.timestamp),
        "price_zone": _f(row.price_zone),
        "zone_width_ticks": row.zone_width_ticks,
        "avg_volume": row.avg_volume,
        "role": row.role,
        "event_type": row.event_type,
        "persistence_pct": _f(row.persistence_pct),
        "distance_ticks": row.distance_ticks,
    }
    if row.bucket_start is not None:
        normalized["bucket_start"] = _f(row.bucket_start)
        normalized["bucket_end"] = _f(row.bucket_end)
    return normalized


def normalize_liquidity_marker_history(row: LiquidityDynamicsModel) -> dict:
    """liquidity_dynamics row → the live LIQUIDITY_MARKER field names."""
    return {
        "timestamp": _iso(row.timestamp),
        "event_type": row.event_type,
        "side": row.side,
        "price_level": _f(row.price_level),
        "volume_delta": row.volume_delta,
        "volume_before": row.volume_before,
        "volume_after": row.volume_after,
        "at_key_level": row.at_key_level,
        "bucket_start": _f(row.bucket_start),
        "bucket_end": _f(row.bucket_end),
        "order_count": row.order_count,
        "stacking_count": row.stacking_count,
        "pulling_count": row.pulling_count,
        "dominant": row.dominant,
        "implication": row.implication,
        # NULL marker_state marks a row written by the four-way sign flip, which
        # labelled the same event differently. Served rather than defaulted, so
        # a client can split on the scheme instead of pooling opposite labels.
        "marker_state": row.marker_state,
        "distance_ticks": row.distance_ticks,
        "mbo_add_count": row.mbo_add_count,
        "mbo_delete_count": row.mbo_delete_count,
        "mbo_modify_count": row.mbo_modify_count,
        "size_bucket": row.size_bucket,
        "window_seconds": _f(row.window_seconds),
        "sample_count": row.sample_count,
    }


def normalize_liquidity_regime_history(row: LiquidityRegimeModel) -> dict:
    """liquidity_regimes row → its table shape (no live WS event twin)."""
    return {
        "timestamp": _iso(row.timestamp),
        "instrument": row.instrument,
        "regime": row.regime,
        "previous_regime": row.previous_regime,
        "bid_imbalance_ratio": _f(row.bid_imbalance_ratio),
        "near_imbalance_ratio": _f(row.near_imbalance_ratio),
        "confidence": _f(row.confidence),
    }


def normalize_level_reaction_history(row: LevelReactionModel) -> dict:
    """level_reactions row → the live LEVEL_REACTION field names.

    Persisted-subset parity: ``prev_state`` is not persisted and is therefore
    absent; ``naked`` derives from the persisted evidence exactly as the live
    serializer derives it from the event's evidence.
    """
    return {
        "ts": _iso(row.created_at),
        "instrument": row.instrument,
        "level_price": _f(row.price),
        "tier": row.tier,
        "kind": row.role,
        "state": row.state,
        "outcome": row.scenario,
        "naked": level_reaction_naked(row.evidence_json),
    }


def normalize_volume_profile_history(row: VolumeProfileSnapshotModel) -> dict:
    """volume_profile_snapshots row → the persisted-subset VOLUME_PROFILE shape
    (full snapshot incl. per-bin ``price_buckets`` — backfill A4)."""
    return {
        "ts": row.date.isoformat() if row.date is not None else None,
        "instrument": row.instrument,
        "poc": _f(row.poc_price),
        "vah": _f(row.value_area_high),
        "val": _f(row.value_area_low),
        "session_high": _f(row.session_high),
        "session_low": _f(row.session_low),
        "total_volume": _i(row.total_volume),
        "price_buckets": row.price_buckets or [],
    }


_HEDGING_DIRECTION_HISTORY_MAP = {
    "STRONG_BULLISH": "BULLISH",
    "STRONG_BEARISH": "BEARISH",
}


def normalize_hedging_history(row: HedgingPressureModel) -> dict:
    """hedging_pressure row → the live HEDGING_PRESSURE field names (the
    STRONG_* → simple direction mapping matches the live serializer)."""
    direction = row.direction
    return {
        "timestamp": _iso(row.timestamp),
        "score": _f(row.score),
        "direction": _HEDGING_DIRECTION_HISTORY_MAP.get(direction, direction),
        "regime": row.regime,
        "regime_intensity": _f(row.regime_intensity),
        "call_wall_strike": _f(row.call_wall_strike),
        "put_wall_strike": _f(row.put_wall_strike),
        "narrative": row.narrative,
    }


def normalize_options_snapshot_history(row: OptionsSnapshotModel) -> dict:
    """options_snapshots row → its table shape (no live WS event twin).

    ``bucket_metrics`` is deliberately excluded — the full per-bucket JSON
    would blow the page byte budget; per-strike detail is served by the
    ``options_strikes`` domain.
    """
    return {
        "ts": _iso(row.fetched_at),
        "id": row.id,
        "symbol": row.symbol,
        "provider": row.provider,
        "spot_price": _f(row.spot_price),
        "spot_source": row.spot_source,
        "total_gex_oi": _f(row.total_gex_oi),
        "total_gex_weighted": _f(row.total_gex_weighted),
        "gross_gex": _f(row.gross_gex),
        "gex_basis": row.gex_basis,
        "oi_coverage": _f(row.oi_coverage),
        "zero_gamma": _f(row.zero_gamma_strike),
        "call_wall_strike": _f(row.call_wall_strike),
        "call_wall_gex": _f(row.call_wall_gex),
        "put_wall_strike": _f(row.put_wall_strike),
        "put_wall_gex": _f(row.put_wall_gex),
        "pc_ratio": _f(row.pc_ratio),
        "top_5_gex": row.top_5_gex or [],
    }


def normalize_options_strike_history(row: OptionsStrikeDataModel) -> dict:
    """options_strike_data row → its table shape (per-strike GEX detail)."""
    return {
        "ts": _iso(row.fetched_at),
        "snapshot_id": row.snapshot_id,
        "strike": _f(row.strike),
        "expiration": row.expiration,
        "option_type": row.option_type,
        "bid": _f(row.bid),
        "ask": _f(row.ask),
        "volume": row.volume,
        "open_interest": row.open_interest,
        "delta": _f(row.delta),
        "gamma": _f(row.gamma),
        "iv": _f(row.iv),
        "gex_oi": _f(row.gex_oi),
        "gex_vol": _f(row.gex_vol),
        "oi_change_1d": _f(row.oi_change_1d),
        "vol_change_20m": _f(row.vol_change_20m),
    }


def normalize_uoa_history(row: UOAEventModel) -> dict:
    """uoa_events row → the live UOA field names.

    Display fields (strike_display / bias / details) and the signal-type map
    are derived exactly as the live serializer derives them. ``event_id`` is
    PK-derived (symbol + ts + event_seq); the LIVE serializer still uses its
    process-local counter (kept byte-identical per the P1 rule), so history
    ids cannot match live/replay-buffer ids — see the run report (D-H9).
    """
    strike = _f(row.strike) or 0.0
    strike_display = f"{strike:.0f}" if strike == int(strike) else f"{strike:.1f}"
    option_type = row.option_type or ""
    trade_side = row.trade_side or ""
    bias = "NEUTRAL"
    if trade_side == "BUY":
        bias = "BULLISH" if option_type == "CALL" else "BEARISH"
    elif trade_side == "SELL":
        bias = "BEARISH" if option_type == "CALL" else "BULLISH"
    details = " | ".join(
        [
            f"{option_type} @ {strike_display}",
            f"DTE: {row.dte}",
            f"Moneyness: {row.moneyness}",
        ]
    )
    ts_epoch = row.ts.timestamp() if row.ts is not None else 0.0
    return {
        "event_id": f"{row.symbol}_{ts_epoch}_{row.event_seq}",
        "timestamp": _iso(row.ts),
        "symbol": row.symbol,
        "underlying": row.underlying,
        "strike": strike,
        "strike_display": strike_display,
        "expiry": _iso(row.expiry),
        "option_type": option_type,
        "signal_type": _UOA_SIGNAL_TYPE_MAP.get(row.signal_type, row.signal_type),
        "volume": row.volume,
        "session_volume": _i(row.session_volume),
        "open_interest": row.open_interest,
        # A row written before B8 stores 0 where open interest was 0, which meant
        # undefined rather than zero; read it back as absent (D-B8d).
        "volume_oi_ratio": (
            None
            if not row.open_interest or row.volume_oi_ratio is None
            else round(_f(row.volume_oi_ratio), 2)
        ),
        "adv_multiple": round(_f(row.volume_vs_adv) or 0.0, 1),
        "delta": round(_f(row.delta) or 0.0, 2),
        "premium": round(_f(row.premium) or 0.0, 2),
        "trade_side": trade_side,
        "dte": row.dte,
        "moneyness": row.moneyness,
        "severity": row.severity,
        "bias": bias,
        "details": details,
    }


def normalize_signal_event_history(row: SignalEventModel) -> dict:
    """signal_events row → the live SIGNAL_UPDATED field names plus the
    persisted context columns (instrument / signal_type / confidence)."""
    return {
        "timestamp": _iso(row.ts),
        "signal_id": row.signal_id,
        "update_type": row.update_type,
        "target_index": row.target_index,
        "instrument": row.instrument,
        "signal_type": row.signal_type,
        "confidence": row.confidence,
    }


def normalize_signal_attempt_history(row: SignalAttemptModel) -> dict:
    """signal_attempts row → the P13 blocked-attempts wire shape (plan §5W2 P13-0).

    LEAN subset (plan 626): the emission-decision surface needs only the outcome +
    identity + the primary blocked reason + the raw serialized decision. ``confidence``
    is the Text TIER label (HIGH/MEDIUM/LOW) — NOT numeric — passed through as-is.
    ``decision_json`` is the serialized ``EmissionDecision.to_json()`` STRING passed
    through VERBATIM (no server-side parse; the client parses behind runtime guards); it
    is None for pre-shadow-mode attempts. The heavier attempt columns (context_payload,
    latency_ms, providers/models, error_class, trigger, macro_brief_failed, …) are NOT
    serialized (audit-only, page byte budget).
    """
    return {
        "created_at": _iso(row.created_at),
        "outcome": row.outcome,
        "signal_id": row.signal_id,
        "signal_type": row.signal_type,
        "confidence": row.confidence,
        "failed_gate": row.failed_gate,
        "veto_reason": row.veto_reason,
        "bias_status": row.bias_status,
        "suppressed_duplicate": row.suppressed_duplicate,
        "decision_json": row.decision_json,
    }


def normalize_regime_transition_history(row: BdRegimeTransitionModel) -> dict:
    """regime_transitions row → the P14 ribbon wire shape (plan §5W2 P14-0).

    Mirrors the durable ROW SUBSET the writer persists (``regime_transition_to_row_dict``)
    so the live REGIME_TRANSITION frame and this domain share ONE client model.

    ``conjunction_json`` is the persisted JSON STRING, passed through verbatim for the
    client to parse. ``direction`` is not a column and not on the wire: it is
    reconstructible from ``new_label`` (mirroring ``_price_direction``).

    ``held_minutes`` is how long ``previous_label`` was held, and is NULL before
    migration 0027 and on any transition out of a seeded label. The client must render
    those as "—": the cooldown mutes publications without stopping the label from
    moving, so a fallback derived from neighbouring rows would invent a hold time that
    spans suppressed transitions.
    """
    return {
        "created_at": _iso(row.created_at),
        "axis": row.axis,
        "window": row.window,
        "previous_label": row.previous_label,
        "new_label": row.new_label,
        "kind": row.kind,
        "magnitude": _f(row.magnitude),
        "vol_regime": row.vol_regime,
        "window_fill_pct": _f(row.window_fill_pct),
        "confirmed_minutes": row.confirmed_minutes,
        "held_minutes": _f(row.held_minutes),
        "grade": row.grade,
        "conjunction_json": row.conjunction_json,
        "advisory_sent": row.advisory_sent,
    }


def normalize_pattern_episode_history(row: EpisodeLogModel) -> dict:
    """pattern_episodes row -> the EPISODE tape wire shape (P6 step 3).

    Field-identical to ``serialize_episode`` minus ``eventType``, so the tape consumes a
    replayed episode and a live one through ONE model.

    The stamp ships as ``ts`` and carries ``resolved_at``. ``ts`` is one of two names
    ``frontend/src/lib/historyRow.ts`` coerces from ISO to epoch unconditionally; under
    its own column name it is coerced only while the client's ``cursorField`` matches,
    and a mismatch is SILENT both sides (the string reads null, the tape skips the row).
    ``large_trade_fts`` does the same with ``triggered_at``.

    ``resolved_at`` is the cursor rather than the indexed ``opened_at`` because the tape
    is a stream of RESOLUTIONS. ``priors`` is absent: nothing on the dashboard consumes
    it and it is the one unbounded column, so ``_WIRE_COLUMNS`` keeps it out of SELECT.
    """
    return {
        "ts": _iso(row.resolved_at),
        "instrument": row.instrument,
        "episode_type": row.episode_type,
        "side": row.side,
        "level_price": _f(row.level_price),
        "verdict": row.verdict,
        "opened_at": _iso(row.opened_at),
        "duration_seconds": _f(row.duration_seconds),
        "session_bucket": row.session_bucket,
        "instant_regime": row.instant_regime,
        "confirmed_regime": row.confirmed_regime,
        "transitions": row.transitions,
    }


def normalize_market_brief_summary(row: MarketBriefModel) -> dict:
    """market_briefs summary row (plan §4.4): id/created_at/brief_type/killzone.

    ``created_at`` maps from ``generated_at`` and ``killzone`` from the
    ``session`` column (the 4 sessions ARE the killzones here); content is
    fetched via the existing ``get_brief`` action.
    """
    return {
        "id": row.id,
        "created_at": _iso(row.generated_at),
        "brief_type": row.brief_type,
        "killzone": row.session,
    }


def normalize_coverage_history(row: DataCoverageModel) -> dict:
    """data_coverage row → honest RangePicker bounds per (data_type, source)."""
    return {
        "data_type": row.data_type,
        "instrument": row.instrument,
        "start_ts": _iso(row.start_ts),
        "end_ts": _iso(row.end_ts),
        "source": row.source,
    }


# ── P12-0 specialist-runtime domains (plan §5W2 P12-0) ───────────────────────
# Three additive per-cycle domains on booksmart_data staging_* tables, keyed on
# ``generated_at``, passing JSON/free-text columns through for the client to parse.


def normalize_specialist_finding_history(row: StagingSpecialistFindingModel) -> dict:
    """staging_specialist_findings row → the per-specialist Finding wire shape.

    The table's ``report`` / ``missing_cross_inputs`` / ``raw`` columns are NOT
    serialized (audit-only, byte-budget); the UI consumes the parsed field set.
    """
    return {
        "generated_at": _iso(row.generated_at),
        "cycle_id": row.cycle_id,
        "panel_id": row.panel_id,
        "specialist_key": row.specialist_key,
        "bias": row.bias,
        "state": row.state,
        "trajectory": row.trajectory,
        "confidence": _f(row.confidence),
        "one_line": row.one_line,
        "primary_level": _f(row.primary_level),
        "primary_level_role": row.primary_level_role,
        "degraded": row.degraded,
        "failure_class": row.failure_class,
        "retry_count": row.retry_count,
        "latency_ms": row.latency_ms,
        "provider": row.provider,
        "model": row.model,
        "cells": row.cells,
    }


def normalize_fusion_panel_history(row: StagingFusionPanelModel) -> dict:
    """staging_fusion_panels row → the fused-panel votable-ledger wire shape.

    ``flow_vote`` is a JSON STRING passed through VERBATIM (no server-side parse);
    the client parses it behind runtime guards.
    """
    return {
        "generated_at": _iso(row.generated_at),
        "cycle_id": row.cycle_id,
        "panel_id": row.panel_id,
        "alignment_score": _f(row.alignment_score),
        "dimensions_aligned": row.dimensions_aligned,
        "long_alignment_score": _f(row.long_alignment_score),
        "short_alignment_score": _f(row.short_alignment_score),
        "dominant_side": row.dominant_side,
        "shared_level_weight": _f(row.shared_level_weight),
        "flow_vote": row.flow_vote,
        "cycle_mode": row.cycle_mode,
        "cycle_complete": row.cycle_complete,
    }


def normalize_outlook_run_history(row: OutlookRunModel) -> dict:
    """outlook_runs row to the lean wire shape: the verdict, never the answer or the facts."""
    return {
        "id": row.id,
        "generated_at": _iso(row.generated_at),
        "as_of": _iso(row.as_of),
        "frame": row.frame,
        "close_at": _iso(row.close_at),
        "trigger": row.trigger,
        "status": row.status,
        "permission": row.permission,
        "confidence": row.confidence,
        "model": row.model,
    }


def normalize_outlook_run_full(row: OutlookRunModel) -> dict:
    """One outlook_runs row with its answer and its facts. The attempts stay in the store."""
    return {
        **normalize_outlook_run_history(row),
        "contract": row.contract,
        "answer": row.answer,
        "facts": row.facts,
        "error": row.error,
    }


def normalize_staging_market_brief_history(row: StagingMarketBriefModel) -> dict:
    """staging_market_briefs row → the per-cycle canonical-brief wire shape.

    ``content`` is the full markdown (carries the ``<brief_directive>`` block);
    the client extracts the directive bias behind tolerant fallbacks.
    """
    return {
        "generated_at": _iso(row.generated_at),
        "cycle_id": row.cycle_id,
        "panel_id": row.panel_id,
        "session": row.session,
        "dimensions_aligned": row.dimensions_aligned,
        "code_dimensions_aligned": row.code_dimensions_aligned,
        "directive_ok": row.directive_ok,
        "directive_repaired": row.directive_repaired,
        "content": row.content,
    }


def normalize_mech_directive_history(row: StagingMechDirectiveModel) -> dict:
    """staging_mech_directives row → the per-cycle MECH timeline-row wire shape.

    LEAN subset (plan §5W2 P12): the timeline row is a heatmap cell + tooltip, so
    only the mech ``bias``, the brain-diff ``brain_bias``, and the ``match_bias``
    flag are serialized (plus ``brief_mode`` for the tooltip). The heavy text
    columns (rules_fired / digest_text / brain_text / invalidation / squeeze_watch)
    and the alt/conviction/primary_p fields are excluded for the page byte budget.
    ``match_bias`` is None whenever the brain reference is absent (mech mode / a
    mech_shadow reference failure) — the row renders the mech bias regardless.
    """
    return {
        "generated_at": _iso(row.generated_at),
        "cycle_id": row.cycle_id,
        "panel_id": row.panel_id,
        "brief_mode": row.brief_mode,
        "bias": row.bias,
        "brain_bias": row.brain_bias,
        "match_bias": row.match_bias,
    }


# ── Domain registry ──────────────────────────────────────────────────────────

# ``keying`` picks the instrument filter (``_resolve_key``). "futures"/"symbol"/
# "underlying" split per data family, and the wrong one matches ZERO rows (backfill D-H3).


@dataclass(frozen=True)
class _DomainSpec:
    model: type
    ts_attr: str
    store: str  # "pg" | "bd"
    normalize: Callable[[Any], dict]
    keying: str = "futures"
    key_attr: str | None = "instrument"
    cap: int = DEFAULT_LIMIT
    date_keyed: bool = False  # ts column is a Date (before/since become dates)
    # ``optional``-keyed domains whose ``instrument`` the writer stamps with a contract
    # (``GCQ6:COMEX`` or bare ``GCQ6``). With no explicit instrument, match the process's
    # own root as a PREFIX (``GC%``): spans a roll, never bleeds a sibling product on bd.
    product_stamped: bool = False


DOMAINS: dict[str, _DomainSpec] = {
    "delta": _DomainSpec(DeltaMetricModel, "timestamp", "pg", normalize_delta_history),
    "session_cvd": _DomainSpec(
        SessionCVDModel, "timestamp", "pg", normalize_session_cvd_history
    ),
    "daily_bars": _DomainSpec(
        DailyBarModel,
        "trade_date",
        "pg",
        normalize_daily_bar_history,
        cap=MAX_LIMIT,
        date_keyed=True,
    ),
    "svi": _DomainSpec(SVIMetricModel, "timestamp", "pg", normalize_svi_history),
    "svi_alerts": _DomainSpec(SVIAlertModel, "ts", "pg", normalize_svi_alert_history),
    "absorption": _DomainSpec(
        AbsorptionEventModel, "timestamp", "pg", normalize_absorption_history
    ),
    "sweeps": _DomainSpec(SweepEventModel, "timestamp", "pg", normalize_sweep_history),
    "flow_absorption": _DomainSpec(
        FlowAbsorptionEventModel, "ts", "bd", normalize_flow_absorption_history
    ),
    "large_trades": _DomainSpec(
        LargeTradeAlertModel, "ts", "pg", normalize_large_trade_history
    ),
    # The raw tape at a caller-chosen drawing floor (D383). Unlike large_trades this
    # domain is not gated by threshold_contracts, so both params.min_volume and since
    # are required rather than defaulted; get_history rejects a request missing either.
    "trades": _DomainSpec(TradeModel, "ts", "pg", normalize_trade_history, cap=MAX_LIMIT),
    "large_trade_fts": _DomainSpec(
        LargeTradeFollowThroughModel,
        "triggered_at",
        "pg",
        normalize_large_trade_ft_history,
    ),
    "liquidity_levels": _DomainSpec(
        LiquidityKeyLevelModel, "timestamp", "pg", normalize_key_level_history
    ),
    "liquidity_markers": _DomainSpec(
        LiquidityDynamicsModel, "timestamp", "pg", normalize_liquidity_marker_history
    ),
    "liquidity_regimes": _DomainSpec(
        LiquidityRegimeModel, "timestamp", "pg", normalize_liquidity_regime_history
    ),
    "level_reactions": _DomainSpec(
        LevelReactionModel, "created_at", "bd", normalize_level_reaction_history
    ),
    "volume_profile": _DomainSpec(
        VolumeProfileSnapshotModel,
        "date",
        "pg",
        normalize_volume_profile_history,
        cap=VOLUME_PROFILE_CAP,
        date_keyed=True,
    ),
    "hedging": _DomainSpec(
        HedgingPressureModel,
        "timestamp",
        "pg",
        normalize_hedging_history,
        keying="symbol",
        key_attr="symbol",
    ),
    "options_snapshots": _DomainSpec(
        OptionsSnapshotModel,
        "fetched_at",
        "bd",
        normalize_options_snapshot_history,
        keying="symbol",
        key_attr="symbol",
    ),
    # options_strikes is dispatched through a dedicated loader (mandatory DTE
    # bucket + strike band, snapshot-grouped paging); the spec entry carries
    # its cap and store for the shared clamps.
    "options_strikes": _DomainSpec(
        OptionsStrikeDataModel,
        "fetched_at",
        "bd",
        normalize_options_strike_history,
        keying="symbol",
        key_attr=None,
        cap=OPTIONS_STRIKES_CAP,
    ),
    "uoa": _DomainSpec(
        UOAEventModel,
        "ts",
        "pg",
        normalize_uoa_history,
        keying="underlying",
        key_attr="underlying",
    ),
    "signal_events": _DomainSpec(
        SignalEventModel,
        "ts",
        "bd",
        normalize_signal_event_history,
        keying="optional",
        product_stamped=True,
    ),
    "market_briefs": _DomainSpec(
        MarketBriefModel,
        "generated_at",
        "bd",
        normalize_market_brief_summary,
        keying="product",
    ),
    "coverage": _DomainSpec(
        DataCoverageModel,
        "end_ts",
        "pg",
        normalize_coverage_history,
        keying="optional",
    ),
    # Product-stamped since S12 (migration 0025 added the column, 0026 backfilled the
    # pre-relaunch era to ~91%). A NULL ``instrument`` is served to NO product, because
    # 0025 ruled a wrong product label worse than an absent one. cycle_id filter: §5W2.
    "specialist_findings": _DomainSpec(
        StagingSpecialistFindingModel,
        "generated_at",
        "bd",
        normalize_specialist_finding_history,
        keying="optional",
        product_stamped=True,
    ),
    "fusion_panels": _DomainSpec(
        StagingFusionPanelModel,
        "generated_at",
        "bd",
        normalize_fusion_panel_history,
        keying="optional",
        product_stamped=True,
    ),
    "staging_market_briefs": _DomainSpec(
        StagingMarketBriefModel,
        "generated_at",
        "bd",
        normalize_staging_market_brief_history,
        keying="optional",
        product_stamped=True,
    ),
    # P12-1 Plan-3 mech-directive domain. Same generated_at cursor and bd store as the
    # P12-0 trio; repository.save_staging_mech_directive stamps ``instrument``.
    "mech_directives": _DomainSpec(
        StagingMechDirectiveModel,
        "generated_at",
        "bd",
        normalize_mech_directive_history,
        keying="optional",
        product_stamped=True,
    ),
    # P13-0 emission-decision domain (plan §5W2 P13-0): booksmart_data.signal_attempts,
    # cursored on ``created_at``, ``instrument`` Text NOT NULL at the sole write site.
    # Optional ``params.outcome`` exact match (e.g. "GATED"), mirroring params.cycle_id.
    "signal_attempts": _DomainSpec(
        SignalAttemptModel,
        "created_at",
        "bd",
        normalize_signal_attempt_history,
        keying="optional",
        product_stamped=True,
    ),
    # P14-0 regime-transitions domain (plan §5W2 P14-0), cursored on ``created_at``.
    # The detector stamps the BARE contract ("GCQ6", not the "GCQ6:COMEX" form the
    # domains above use), which the ``GC%`` root prefix matches either way.
    "regime_transitions": _DomainSpec(
        BdRegimeTransitionModel,
        "created_at",
        "bd",
        normalize_regime_transition_history,
        keying="optional",
        product_stamped=True,
    ),
    # P6 step 3 pattern-episode domain (plan §5.5): the P3 episode log, a core.models
    # table, so the ``pg`` store, and the bare-contract stamp regime_transitions uses.
    # keying="futures" would resolve to "GCQ6:COMEX" and match ZERO rows.
    "pattern_episodes": _DomainSpec(
        EpisodeLogModel,
        "resolved_at",
        "pg",
        normalize_pattern_episode_history,
        keying="optional",
        product_stamped=True,
    ),
    "outlook_runs": _DomainSpec(
        OutlookRunModel,
        "generated_at",
        "bd",
        normalize_outlook_run_history,
        keying="optional",
        product_stamped=True,
    ),
}

# Domains whose SELECT projects only the wire-serialized columns. Every name listed
# MUST cover every attribute the domain's normalizer reads, guarded by
# tests/websocket/test_history_specialists.py. Ultra-review 2026-07-20.
_WIRE_COLUMNS: dict[str, tuple[str, ...]] = {
    "specialist_findings": (
        "generated_at",
        "cycle_id",
        "panel_id",
        "specialist_key",
        "bias",
        "state",
        "trajectory",
        "confidence",
        "one_line",
        "primary_level",
        "primary_level_role",
        "degraded",
        "failure_class",
        "retry_count",
        "latency_ms",
        "provider",
        "model",
        "cells",
    ),
    # trades is narrow already, but it is the highest-row-count domain here and the
    # projection keeps aggressor_raw and source off every page.
    "trades": ("ts", "instrument", "price", "volume", "side", "trade_id"),
    # pattern_episodes excludes priors, the per-episode calibration record P5 reads out
    # of the database directly. It is the one unbounded column on the row and nothing on
    # the dashboard consumes it, so it is neither selected nor serialized.
    "pattern_episodes": (
        "resolved_at",
        "instrument",
        "episode_type",
        "side",
        "level_price",
        "verdict",
        "opened_at",
        "duration_seconds",
        "session_bucket",
        "instant_regime",
        "confirmed_regime",
        "transitions",
    ),
    "outlook_runs": (
        "id",
        "generated_at",
        "as_of",
        "frame",
        "close_at",
        "trigger",
        "status",
        "permission",
        "confidence",
        "model",
    ),
}


def _apply_byte_budget(pairs: list[tuple[Any, dict]]) -> list[dict]:
    """Trim the OLDEST rows so the page payload stays under the byte budget.

    ``pairs`` is ``(ts_value, normalized_row)`` ascending. Always keeps at
    least the newest row; if the cut would split a same-timestamp group the
    whole group is kept (a single oversized group may exceed the budget — the
    non-split/non-empty guarantees win).
    """
    if not pairs:
        return []
    sizes = [len(json.dumps(row, default=str)) + 1 for _, row in pairs]
    total = 0
    cut = len(pairs)
    for index in range(len(pairs) - 1, -1, -1):
        if cut < len(pairs) and total + sizes[index] > PAGE_BYTE_BUDGET:
            break
        total += sizes[index]
        cut = index
    if cut > 0 and pairs[cut - 1][0] == pairs[cut][0]:
        boundary = pairs[cut][0]
        while cut > 0 and pairs[cut - 1][0] == boundary:
            cut -= 1
    return [row for _, row in pairs[cut:]]


def _trades_min_volume(msg: dict[str, Any]) -> int | None:
    """The ``trades`` drawing floor, or None when the request carries no usable one.

    A non-numeric, non-positive or missing value is all treated the same way, as
    absent, so ``get_history`` has a single rejection code to return. Both the
    rejection and the SQL filter call this, which is the point of it being a
    function: if the two disagreed about what counts as a floor, ``get_history``
    would accept a value that ``_load_rows`` then silently ignored.
    """
    raw = (msg.get("params") or {}).get("min_volume")
    if isinstance(raw, bool) or not isinstance(raw, (int, float, str)):
        return None
    try:
        value = int(raw)
    except (TypeError, ValueError):
        return None
    return value if value > 0 else None


class HistoryApi:
    """The ``get_history`` / ``get_settings`` / ``set_settings`` backend.

    ``pg_session_factory`` / ``bd_session_factory`` are async-context-manager
    factories (production: ``core.database.get_pg_session`` /
    ``core.booksmart_data.get_bd_session``); ``bar_repo`` provides per-window
    front-month resolution for the futures-tape domains (D-H3).
    """

    def __init__(
        self,
        *,
        pg_session_factory=None,
        bd_session_factory=None,
        bar_repo=None,
    ) -> None:
        self._pg = pg_session_factory
        self._bd = bd_session_factory
        self._bar_repo = bar_repo
        # daily-fallback memo (finding: uncached full-tape scan per 1D request).
        self._daily_agg_cache: dict[tuple, tuple[float, list]] = {}

    async def get_history(self, msg: dict[str, Any]) -> dict:
        domain_name = str(msg.get("domain") or "")
        spec = DOMAINS.get(domain_name)
        if spec is None:
            raise BadRequestError("unknown_domain")

        before_epoch = int(msg.get("before") or time.time())
        since_raw = msg.get("since")
        since_epoch = int(since_raw) if since_raw is not None else None
        limit = max(1, min(int(msg.get("limit") or min(DEFAULT_LIMIT, spec.cap)), spec.cap))

        if domain_name == "trades":
            # Both bounds are mandatory and neither is defaulted (D383): a defaulted
            # floor answers a different question than the caller asked, and unbounded
            # is a 1,433 ms scan against 52.8 ms bounded to 36 hours.
            if since_epoch is None:
                raise BadRequestError("since_required")
            if _trades_min_volume(msg) is None:
                raise BadRequestError("min_volume_required")

        if domain_name == "options_strikes":
            return await self._load_options_strikes(msg, before_epoch, since_epoch, limit)

        key = await self._resolve_key(spec, msg, before_epoch, since_epoch)
        if spec.keying in ("futures", "symbol", "underlying", "product") and key is None:
            # No resolvable instrument (no bars in window / PG down) — honest
            # empty page, same degradation as get_bars.
            return {"instrument": "", "rows": []}

        rows = await self._load_rows(
            domain_name, spec, key, before_epoch, since_epoch, limit, msg
        )
        if domain_name == "daily_bars" and not rows:
            # Rithmic daily replay returned nothing (quarterly-history ceiling), so
            # synthesize dailies from the minute tape. Paging and wire shape are
            # identical to the real table, so the client cannot tell which it got.
            agg_pairs = await self._aggregate_daily_from_minutes(
                key, before_epoch, since_epoch, limit
            )
            if agg_pairs:
                logger.info(
                    "history.daily_bars_aggregated_from_minutes rows=%d", len(agg_pairs)
                )
            return {
                "instrument": (key or "").rstrip("%"),
                "rows": _apply_byte_budget(agg_pairs),
            }
        pairs = [(getattr(row, spec.ts_attr), spec.normalize(row)) for row in rows]
        if spec.date_keyed and spec.keying == "futures":
            pairs = self._dedup_date_rows(pairs, rows)
        return {"instrument": (key or "").rstrip("%"), "rows": _apply_byte_budget(pairs)}

    async def _aggregate_daily_from_minutes(
        self,
        key: str | None,
        before_epoch: int,
        since_epoch: int | None,
        limit: int,
    ) -> list[tuple[date, dict]]:
        """Aggregate ``minute_bars`` into trade-date dailies (daily_bars fallback).

        Buckets each minute bar by its house trade date (``_session_trade_date`` — the
        18:00 ET session convention) and folds OHLCV: first open, max high, min low, last
        close, summed volume/bid/ask. Count-based paging mirrors the real daily domain —
        the ``limit`` newest trade dates STRICTLY BEFORE ``before`` (optionally at/after
        ``since``), returned ascending. Reads are tolerant (PG down → empty page).
        """
        if self._pg is None or not key:
            return []
        before_dt = datetime.fromtimestamp(before_epoch, tz=timezone.utc)
        before_date = before_dt.date()
        since_dt = (
            datetime.fromtimestamp(since_epoch, tz=timezone.utc)
            if since_epoch is not None
            else None
        )
        since_date = since_dt.date() if since_dt is not None else None

        # Memo hit: the returned complete-trade-date set depends only on before_DATE (the
        # time-of-day of `before` never changes which whole sessions clear the strictly-before
        # cut), so repeated 1D hydrates in a day reuse one tape scan.
        cache_key = (key, before_date, since_date, limit)
        now_mono = time.monotonic()
        cached = self._daily_agg_cache.get(cache_key)
        if cached is not None and cached[0] > now_mono:
            return cached[1]

        # Bound the scan: `since` when given, else far enough back to cover `limit`
        # COMPLETE trade dates (weekend-padded). Scan one day EARLIER than `since`,
        # because trade date D's session opens 18:00 ET on D-1.
        lower_dt = (
            since_dt - timedelta(days=1)
            if since_dt is not None
            else before_dt
            - timedelta(days=_DAILY_AGG_LOOKBACK_MULT * limit + _DAILY_AGG_LOOKBACK_PAD_DAYS)
        )
        model = MinuteBarModel
        stmt = (
            select(
                model.timestamp,
                model.instrument,
                model.open,
                model.high,
                model.low,
                model.close,
                model.volume,
                model.bid_volume,
                model.ask_volume,
            )
            .where(
                model.instrument.like(key),
                model.timestamp < before_dt,
                model.timestamp >= lower_dt,
                # Both tapes (#153): the 1D chart describes sessions that already
                # happened, and a session the live feed missed exists here only as
                # replayed history, so a live-only fold would drop it entirely.
                model.source.in_((SOURCE_LIVE, SOURCE_HISTORY)),
            )
            .order_by(model.timestamp)  # ascending → first-seen = open, last = close
        )
        try:
            async with self._pg() as session:
                minute_rows = (await session.execute(stmt)).all()
        except Exception:
            logger.warning("history.daily_bars_minute_aggregate_failed", exc_info=True)
            return []

        # Fold per (trade_date, CONTRACT): a "GC%" prefix spans rolls, so two contracts
        # can trade one date at different price levels. Keep the higher-volume contract
        # per date (mirroring ``_dedup_date_rows``) so no bar blends two price ladders.
        per_contract: dict[tuple[date, str], dict] = {}
        for ts, instrument, open_, high, low, close, volume, bid_volume, ask_volume in minute_rows:
            trade_date = _session_trade_date(ts)
            if trade_date >= before_date:  # strictly-before paging (mirrors trade_date < before)
                continue
            if since_date is not None and trade_date < since_date:
                continue
            o, h, low_f, c = float(open_), float(high), float(low), float(close)
            vol, bidv, askv = int(volume or 0), int(bid_volume or 0), int(ask_volume or 0)
            bar_key = (trade_date, instrument)
            existing = per_contract.get(bar_key)
            if existing is None:
                per_contract[bar_key] = {
                    "open": o, "high": h, "low": low_f, "close": c,
                    "volume": vol, "bid": bidv, "ask": askv,
                }
            else:
                if h > existing["high"]:
                    existing["high"] = h
                if low_f < existing["low"]:
                    existing["low"] = low_f
                existing["close"] = c  # rows are ascending → last wins
                existing["volume"] += vol
                existing["bid"] += bidv
                existing["ask"] += askv

        # Collapse to one bar per trade date: the higher-volume contract wins (ties keep the
        # first-seen contract, as ``_dedup_date_rows`` does).
        buckets: dict[date, dict] = {}
        for (trade_date, _instrument), bar in per_contract.items():
            winner = buckets.get(trade_date)
            if winner is None or bar["volume"] > winner["volume"]:
                buckets[trade_date] = bar

        ordered = sorted(buckets)  # ascending trade dates
        if len(ordered) > limit:
            ordered = ordered[-limit:]  # newest `limit`, ascending
        result = [
            (
                trade_date,
                {
                    "time": _date_epoch(trade_date),
                    "open": buckets[trade_date]["open"],
                    "high": buckets[trade_date]["high"],
                    "low": buckets[trade_date]["low"],
                    "close": buckets[trade_date]["close"],
                    "volume": buckets[trade_date]["volume"],
                    "bidVolume": buckets[trade_date]["bid"],
                    "askVolume": buckets[trade_date]["ask"],
                },
            )
            for trade_date in ordered
        ]
        self._store_daily_agg_cache(cache_key, now_mono, result)
        return result

    def _store_daily_agg_cache(
        self, cache_key: tuple, now_mono: float, result: list
    ) -> None:
        """Memoize a daily-fallback result with a TTL, pruning expired/oldest entries so the
        cache stays bounded (paging visits a handful of before-dates per session)."""
        cache = self._daily_agg_cache
        cache[cache_key] = (now_mono + _DAILY_AGG_CACHE_TTL_S, result)
        if len(cache) > _DAILY_AGG_CACHE_MAX:
            for stale in [k for k, (exp, _) in cache.items() if exp <= now_mono]:
                cache.pop(stale, None)
            while len(cache) > _DAILY_AGG_CACHE_MAX:
                cache.pop(next(iter(cache)), None)  # drop oldest inserted

    async def _resolve_key(
        self,
        spec: _DomainSpec,
        msg: dict[str, Any],
        before_epoch: int,
        since_epoch: int | None,
    ) -> str | None:
        explicit = msg.get("instrument")
        if spec.keying == "none":
            return None
        if spec.keying == "optional":
            if spec.product_stamped:
                # Root-PREFIX match, reusing the date-keyed futures ``key.endswith("%")``
                # LIKE path, so all of a root's contracts match across a roll and no
                # sibling does. Rationale on ``_DomainSpec.product_stamped``.
                return f"{explicit or self._active_root()}%"
            return str(explicit) if explicit else None
        if spec.keying == "symbol":
            return str(msg.get("symbol") or explicit or self._active_root())
        if spec.keying == "underlying":
            return str(msg.get("underlying") or explicit or self._active_root())
        if spec.keying == "product":
            return str(explicit or self._active_root())
        # futures keying: explicit contract wins; else resolve the front month
        # for the requested window from the root (D-H3).
        if explicit:
            return str(explicit)
        root = str(msg.get("root") or self._active_root())
        if spec.date_keyed:
            # Date-keyed tables span contract rolls; match the root prefix and
            # dedup per date instead of pinning one contract (see run report).
            return f"{root}%"
        if self._bar_repo is None:
            return None
        start = since_epoch if since_epoch is not None else before_epoch - _RESOLVE_WINDOW_SECONDS
        return await self._bar_repo.resolve_front_month_instrument(
            # Both tapes: this only names which contract was liquid over a past
            # window, and a window deep enough to be mostly backfilled would
            # resolve to nothing on the live tape alone.
            root,
            start,
            before_epoch,
            sources=(SOURCE_LIVE, SOURCE_HISTORY),
        )

    @staticmethod
    def _active_root() -> str:
        from booksmart.core.active_instrument import get_active_instrument_provider

        return get_active_instrument_provider().root_symbol

    def _factory(self, spec: _DomainSpec):
        return self._pg if spec.store == "pg" else self._bd

    @staticmethod
    def _before_since_values(
        spec: _DomainSpec, before_epoch: int, since_epoch: int | None
    ) -> tuple[Any, Any]:
        if spec.date_keyed:
            before_value: Any = datetime.fromtimestamp(before_epoch, tz=timezone.utc).date()
            since_value: Any = (
                datetime.fromtimestamp(since_epoch, tz=timezone.utc).date()
                if since_epoch is not None
                else None
            )
        else:
            before_value = datetime.fromtimestamp(before_epoch, tz=timezone.utc)
            since_value = (
                datetime.fromtimestamp(since_epoch, tz=timezone.utc)
                if since_epoch is not None
                else None
            )
        return before_value, since_value

    async def _load_rows(
        self,
        domain_name: str,
        spec: _DomainSpec,
        key: str | None,
        before_epoch: int,
        since_epoch: int | None,
        limit: int,
        msg: dict[str, Any],
    ) -> list:
        factory = self._factory(spec)
        if factory is None:
            return []
        model = spec.model
        ts_col = getattr(model, spec.ts_attr)
        before_value, since_value = self._before_since_values(spec, before_epoch, since_epoch)

        filters = [ts_col < before_value]
        if since_value is not None:
            filters.append(ts_col >= since_value)
        if key is not None and spec.key_attr is not None:
            key_col = getattr(model, spec.key_attr)
            if key.endswith("%"):
                filters.append(key_col.like(key))
            else:
                filters.append(key_col == key)
        params = msg.get("params") or {}
        if domain_name == "delta":
            timeframes = params.get("timeframes")
            if isinstance(timeframes, list) and timeframes:
                filters.append(model.timeframe.in_([str(tf) for tf in timeframes]))
        if domain_name == "coverage":
            data_type = params.get("data_type")
            if data_type:
                filters.append(model.data_type == str(data_type))
        if domain_name == "specialist_findings":
            cycle_id = params.get("cycle_id")
            if cycle_id:
                filters.append(model.cycle_id == str(cycle_id))
        if domain_name == "signal_attempts":
            outcome = params.get("outcome")
            if outcome:
                filters.append(model.outcome == str(outcome))
        if domain_name == "trades":
            # `source` is not a parameter (D383): backfill_vp rows are MINUTE AGGREGATES,
            # 74.0% of the tail at ten lots, and one drawn as a print is a lie to the
            # trader. The seeder and the coverage orchestrator are right to include them.
            filters.append(model.volume >= _trades_min_volume(msg))
            filters.append(model.source == "live")

        # Wire-column projection: _WIRE_COLUMNS domains select only what their normalizer
        # serializes, instead of dragging unbounded audit columns out of the database and
        # discarding them. SQLAlchemy Rows are attribute-compatible with the normalizers.
        wire_cols = _WIRE_COLUMNS.get(domain_name)
        if wire_cols is not None:
            selectable = select(*[getattr(model, c) for c in wire_cols])
            _extract = lambda result: list(result.all())  # noqa: E731
        else:
            selectable = select(model)
            _extract = lambda result: list(result.scalars().all())  # noqa: E731

        stmt = selectable.where(*filters).order_by(ts_col.desc()).limit(limit)
        try:
            async with factory() as session:
                rows = _extract(await session.execute(stmt))
                if len(rows) == limit and rows:
                    # Never split a same-timestamp group (D-H2): replace the
                    # partial boundary group with the complete group.
                    boundary = getattr(rows[-1], spec.ts_attr)
                    group_stmt = selectable.where(*filters, ts_col == boundary)
                    group_rows = _extract(await session.execute(group_stmt))
                    rows = [
                        row for row in rows if getattr(row, spec.ts_attr) != boundary
                    ] + group_rows
        except Exception:
            logger.warning("history.%s_load_failed", domain_name, exc_info=True)
            return []
        rows.sort(key=lambda row: getattr(row, spec.ts_attr))
        return rows

    @staticmethod
    def _dedup_date_rows(
        pairs: list[tuple[Any, dict]], rows: list
    ) -> list[tuple[Any, dict]]:
        """Root-prefix matches on date-keyed tables can yield two contracts on
        one date (roll overlap); keep the higher-volume row per date."""
        by_date: dict[Any, tuple[Any, dict, int]] = {}
        # ``pairs`` is a 1:1 comprehension over ``rows`` at the call site, so
        # strict costs nothing and pins the pairing this dedup depends on.
        for (ts_value, normalized), row in zip(pairs, rows, strict=True):
            volume = int(getattr(row, "volume", None) or getattr(row, "total_volume", None) or 0)
            existing = by_date.get(ts_value)
            if existing is None or volume > existing[2]:
                by_date[ts_value] = (ts_value, normalized, volume)
        return [
            (ts_value, normalized)
            for ts_value, normalized, _ in sorted(by_date.values(), key=lambda x: x[0])
        ]

    async def _load_options_strikes(
        self,
        msg: dict[str, Any],
        before_epoch: int,
        since_epoch: int | None,
        limit: int,
    ) -> dict:
        """Per-strike pages: DTE bucket mandatory, strike band around the parent
        snapshot's spot, paged per SNAPSHOT (fetched_at is the ts-group — a
        snapshot's strikes are never split across pages)."""
        params = msg.get("params") or {}
        if params.get("dte") is None:
            raise BadRequestError("dte_required")
        dte = int(params["dte"])
        band_pct = float(params.get("band_pct") or OPTIONS_STRIKES_BAND_PCT_DEFAULT)
        symbol = str(msg.get("symbol") or msg.get("instrument") or self._active_root())
        cap = min(limit, OPTIONS_STRIKES_CAP)
        if self._bd is None:
            return {"instrument": symbol, "rows": []}

        before_dt = datetime.fromtimestamp(before_epoch, tz=timezone.utc)
        snap_filters = [
            OptionsSnapshotModel.symbol == symbol,
            OptionsSnapshotModel.fetched_at < before_dt,
        ]
        if since_epoch is not None:
            snap_filters.append(
                OptionsSnapshotModel.fetched_at
                >= datetime.fromtimestamp(since_epoch, tz=timezone.utc)
            )
        snap_stmt = (
            select(OptionsSnapshotModel)
            .where(*snap_filters)
            .order_by(OptionsSnapshotModel.fetched_at.desc())
            .limit(50)
        )
        collected: list[tuple[Any, dict]] = []
        try:
            async with self._bd() as session:
                snapshots = list((await session.execute(snap_stmt)).scalars().all())
                for snapshot in snapshots:  # newest → oldest
                    strike_stmt = select(OptionsStrikeDataModel).where(
                        OptionsStrikeDataModel.snapshot_id == snapshot.id
                    )
                    strikes = list(
                        (await session.execute(strike_stmt)).scalars().all()
                    )
                    spot = float(snapshot.spot_price or 0.0)
                    band = band_pct * spot
                    matched = [
                        strike_row
                        for strike_row in strikes
                        if self._strike_dte(strike_row.expiration, snapshot.fetched_at) == dte
                        and (spot <= 0 or abs(float(strike_row.strike) - spot) <= band)
                    ]
                    if collected and len(collected) + len(matched) > cap:
                        break
                    collected.extend(
                        (snapshot.fetched_at, normalize_options_strike_history(row))
                        for row in matched
                    )
                    if len(collected) >= cap:
                        break
        except Exception:
            logger.warning("history.options_strikes_load_failed", exc_info=True)
            return {"instrument": symbol, "rows": []}
        collected.sort(key=lambda pair: pair[0])
        return {"instrument": symbol, "rows": _apply_byte_budget(collected)}

    @staticmethod
    def _strike_dte(expiration: str | None, fetched_at: datetime | None) -> int | None:
        """Trading-day DTE of a persisted strike row (mirrors ``_bucket_dte``)."""
        if not expiration or fetched_at is None:
            return None
        try:
            expiry = datetime.fromisoformat(str(expiration))
        except ValueError:
            return None
        return trading_dte(expiry, fetched_at)

    # ── user settings (plan §4.6) ────────────────────────────────────────────

    async def get_settings(self, msg: dict[str, Any]) -> dict:
        keys = msg.get("keys")
        if self._bd is None:
            return {"entries": {}}
        stmt = select(UserSettingModel)
        if isinstance(keys, list) and keys:
            stmt = stmt.where(UserSettingModel.key.in_([str(key) for key in keys]))
        try:
            async with self._bd() as session:
                rows = (await session.execute(stmt)).scalars().all()
        except Exception:
            logger.warning("settings.load_failed", exc_info=True)
            return {"entries": {}}
        return {"entries": {row.key: row.value for row in rows}}

    async def get_outlook_run(self, msg: dict[str, Any]) -> dict:
        """One stored outlook run by id, whatever its instrument, or a null run."""
        run_id = msg.get("id")
        if not isinstance(run_id, int) or isinstance(run_id, bool):
            raise BadRequestError("bad_id")
        if self._bd is None:
            return {"run": None}
        try:
            async with self._bd() as session:
                row = await session.get(OutlookRunModel, run_id)
                run = normalize_outlook_run_full(row) if row is not None else None
        except Exception:
            logger.warning("outlook.load_failed", exc_info=True)
            return {"run": None}
        return {"run": run}

    async def get_specialist_cadence(self, msg: dict[str, Any]) -> dict:
        return {"cadence": await read_cadence(self._active_root())}

    async def set_specialist_cadence(self, msg: dict[str, Any]) -> dict:
        cadence = msg.get("cadence")
        if not isinstance(cadence, str) or cadence not in CADENCES:
            raise BadRequestError("bad_cadence")
        if not await write_cadence(self._active_root(), cadence):
            raise BadRequestError("cadence_not_saved")
        return {"cadence": cadence}

    async def set_settings(self, msg: dict[str, Any]) -> dict:
        entries = msg.get("entries")
        if not isinstance(entries, dict) or not entries:
            raise BadRequestError("entries_required")
        for value in entries.values():
            if len(json.dumps(value).encode("utf-8")) > _SETTINGS_VALUE_MAX_BYTES:
                raise BadRequestError("value_too_large")
        if self._bd is None:
            raise BadRequestError("settings_unavailable")
        try:
            async with self._bd() as session:
                now = datetime.now(timezone.utc)
                for key, value in entries.items():
                    await session.merge(
                        UserSettingModel(key=str(key), value=value, updated_at=now)
                    )
        except Exception:
            logger.exception("settings.save_failed")
            raise BadRequestError("settings_unavailable") from None
        return {"saved": len(entries)}

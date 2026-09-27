"""SQLAlchemy models for all PostgreSQL / TimescaleDB tables."""

from __future__ import annotations

import json
from datetime import datetime, timezone

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    Integer,
    LargeBinary,
    Numeric,
    SmallInteger,
    Text,
)
from sqlalchemy.dialects.postgresql import DOUBLE_PRECISION, JSONB

from ..episodes.events import EpisodeEvent
from ..episodes.ledger import EmissionDecision
from ..indicators.large_trades.types import (
    LargeTradeAlert,
    LargeTradeFollowThroughAlert,
)
from ..options.uoa.types import UOAEvent
from .database import Base
from .types import (
    AbsorptionEvent,
    DeltaUpdate,
    HedgingPressureUpdate,
    LiquidityKeyLevelEvent,
    LiquidityMarkerEvent,
    LiquidityRefillEvent,
    LiquidityRegimeEvent,
    SVIAlert,
    SVIUpdate,
    SweepEvent,
)


class AbsorptionEventModel(Base):
    __tablename__ = "absorption_events"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    instrument = Column(Text, nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    price_level = Column(Numeric(12, 4), nullable=False)
    volume = Column(Integer, nullable=False)
    side = Column(Text, nullable=False)
    time_window_ms = Column(Integer, nullable=False)
    aggressor_trades = Column(Integer)
    first_trade_time = Column(DateTime(timezone=True))
    last_trade_time = Column(DateTime(timezone=True))
    detection_method = Column(Text, nullable=False)
    threshold_used = Column(Integer)
    price_impact = Column(Numeric(12, 4))
    volume_delta_ratio = Column(Numeric(6, 4))
    signal_horizon = Column(Text)
    window_seconds = Column(Numeric(8, 2))
    sample_count = Column(Integer)
    age_seconds = Column(Numeric(8, 2))
    window_fill_pct = Column(Numeric(5, 4))
    measurement_windows_minutes = Column(JSONB)
    outcome = Column(Text)
    displacement_ticks = Column(Numeric(8, 2))
    refill_ratio = Column(Numeric(8, 4))
    one_sided = Column(Boolean)
    confirmation_window_s = Column(Numeric(8, 2))
    aggressor_side = Column(Text)
    absorbing_side = Column(Text)
    peak_displacement_ticks = Column(Numeric(8, 2))
    prior_fizzles_at_level = Column(Integer)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class SweepEventModel(Base):
    __tablename__ = "sweep_events"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    instrument = Column(Text, nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    price_level = Column(Numeric(12, 4), nullable=False)
    volume = Column(Integer, nullable=False)
    side = Column(Text, nullable=False)
    time_window_ms = Column(Integer, nullable=False)
    aggressor_trades = Column(Integer)
    first_trade_time = Column(DateTime(timezone=True))
    last_trade_time = Column(DateTime(timezone=True))
    detection_method = Column(Text, nullable=False)
    price_impact = Column(Numeric(12, 4))
    volume_delta_ratio = Column(Numeric(6, 4))
    displacement_ticks = Column(Numeric(8, 2))
    outcome = Column(Text)
    one_sided = Column(Boolean)
    confirmation_window_s = Column(Numeric(8, 2))
    threshold_used = Column(Integer)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class DeltaMetricModel(Base):
    __tablename__ = "delta_metrics"

    timestamp = Column(DateTime(timezone=True), primary_key=True)
    instrument = Column(Text, primary_key=True)
    timeframe = Column(Text, primary_key=True)
    delta = Column(BigInteger, nullable=False)
    buy_volume = Column(BigInteger, nullable=False)
    sell_volume = Column(BigInteger, nullable=False)
    imbalance = Column(Numeric(5, 4))
    delta_rate = Column(Numeric(10, 2))
    trade_count = Column(Integer)


class SessionCVDModel(Base):
    __tablename__ = "session_cvd"

    timestamp = Column(DateTime(timezone=True), primary_key=True)
    instrument = Column(Text, primary_key=True)
    # Value column renamed from ``session_cvd`` (0016, schema-honesty 17A): it
    # holds the active intraday-window CVD, not a whole-session cumulative delta.
    window_cvd = Column(BigInteger, nullable=False)
    # Buy/sell volume columns are no longer populated (writer writes NULL);
    # the CVD value carries the buy-minus-sell already. (schema-honesty 17A)
    session_buy_volume = Column(BigInteger, nullable=True)
    session_sell_volume = Column(BigInteger, nullable=True)


class LiquidityKeyLevelModel(Base):
    __tablename__ = "liquidity_key_levels"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    instrument = Column(Text, nullable=False)
    price_zone = Column(Numeric(12, 4), nullable=False)
    zone_width_ticks = Column(Integer, nullable=False)
    avg_volume = Column(Integer, nullable=False)
    max_volume = Column(Integer)
    role = Column(Text, nullable=False)  # support / resistance / unknown
    event_type = Column(Text, nullable=False)  # NEW_LEVEL / LEVEL_REMOVED
    persistence_pct = Column(Numeric(4, 3))
    distance_ticks = Column(Integer)
    score = Column(Numeric(10, 2))
    trend = Column(Text)  # stable / building / thinning
    bucket_start = Column(Numeric(12, 4))
    bucket_end = Column(Numeric(12, 4))
    signal_horizon = Column(Text)
    window_seconds = Column(Numeric(8, 2))
    sample_count = Column(Integer)
    snapshot_ts = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class LiquidityDynamicsModel(Base):
    __tablename__ = "liquidity_dynamics"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    instrument = Column(Text, nullable=False)
    event_type = Column(Text, nullable=False)
    price_level = Column(Numeric(12, 4), nullable=False)
    side = Column(Text, nullable=True)
    # The mid that `side` was derived from. Nullable and never backfilled:
    # see migration 0030 for why a minute_bars join cannot recover it.
    mid_price = Column(Numeric(12, 4), nullable=True)
    volume_delta = Column(Integer)
    volume_before = Column(Integer)
    volume_after = Column(Integer)
    at_key_level = Column(Boolean, default=False)
    order_count = Column(Integer, default=0)
    stacking_count = Column(Integer, default=0)
    pulling_count = Column(Integer, default=0)
    dominant = Column(Text, nullable=True)
    implication = Column(Text, nullable=True)
    bucket_start = Column(Numeric(12, 4), nullable=True)
    bucket_end = Column(Numeric(12, 4), nullable=True)
    mbo_add_count = Column(Integer)
    mbo_delete_count = Column(Integer)
    mbo_modify_count = Column(Integer)
    # Prints at this price inside the window. F16 splits PULLING-near on the
    # count: consumed versus cancelled, which carry opposite directions.
    # Nullable and not backfilled, because rows written before the tape reached
    # this producer have no reading, and 0 here means "none traded".
    trade_count = Column(Integer, nullable=True)
    traded_volume = Column(Integer, nullable=True)
    # F16's five-state reading and its near/far input. Nullable: a NULL
    # `marker_state` is how a row written under the four-way sign flip is told
    # from one written under the five states, which is what makes the
    # discontinuity readable in a query. See migration 0032.
    marker_state = Column(Text, nullable=True)
    distance_ticks = Column(Integer, nullable=True)
    # The other side of the comparison that produced `marker_state`, so the pair
    # makes a row re-labelable. Not a constant: per-product config (ES 32, NQ
    # 250, GC 100) on a bind mount, so it differs across products in one query
    # and moves on a restart. See migration 0033.
    near_max_ticks = Column(Integer, nullable=True)
    size_bucket = Column(Text)
    signal_horizon = Column(Text)
    window_seconds = Column(Numeric(8, 2))
    # Retired, and left in place because old rows carry readings. It held
    # mbo_add + mbo_delete + mbo_modify for the window until F14 stopped
    # delivering MBO to this book, at which point it could only read zero.
    # A NULL here marks a row written after that, which is what lets a query
    # split the two schemes; the writer stopped supplying the key rather than
    # sending a second copy of order_count. Same device as marker_state.
    sample_count = Column(Integer)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class LiquidityRefillEpisodeModel(Base):
    """A level that kept absorbing without going anywhere (D358).

    Not a `liquidity_dynamics` row type. That table's writer is fed by a flush
    that gates on net book change, and a refilling level nets to about zero by
    construction, so no refill window has ever reached it. These rows are
    therefore the ONLY source the ratio, duration and ending distributions can
    be calibrated from, which is why all three phases are stored rather than
    just the close: the shape of an episode over time is the measurement.

    Plain table with a timestamp index, mirroring `liquidity_dynamics` rather
    than the high-rate repository tables. It is not a hypertable, and the rate
    is the reason: one row per qualifying window per level, not per tick.
    """

    __tablename__ = "refill_episodes"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    instrument = Column(Text, nullable=False)
    price_level = Column(Numeric(12, 4), nullable=False)
    side = Column(Text, nullable=False)
    phase = Column(Text, nullable=False)  # OPEN / EXTEND / END
    refill_windows = Column(Integer)
    consumed_total = Column(Integer)
    consumed_window = Column(Integer)
    display_size = Column(Integer)
    replenishment_ratio = Column(Numeric(10, 4))
    max_replenishment_ratio = Column(Numeric(10, 4))
    # Confidence, never a gate. A refill faster than the sub-comparison cadence
    # restores the size between two samples and shows no oscillation at all, so
    # FALSE here does not mean the level held still.
    book_oscillation = Column(Boolean, default=False)
    stacking_count = Column(Integer, default=0)
    pulling_count = Column(Integer, default=0)
    # Read off the trade stream, independent of the book measurement beside it,
    # so the two corroborate rather than restate each other.
    modal_clip_share = Column(Numeric(6, 4))
    mode_size = Column(Integer)
    distinct_sizes = Column(Integer)
    distance_ticks = Column(Integer)
    # The other side of the near/far comparison, same reasoning as
    # `liquidity_dynamics.near_max_ticks`: it is per-product config on a bind
    # mount, so it differs across products in one query and moves on a restart.
    near_max_ticks = Column(Integer)
    at_key_level = Column(Boolean, default=False)
    mid_price = Column(Numeric(12, 4), nullable=True)
    duration_seconds = Column(Numeric(10, 2))
    # Empty on OPEN and EXTEND. CONSUMED_THROUGH / PULLED / PRICE_LEFT / FADED.
    end_reason = Column(Text, nullable=True)
    window_seconds = Column(Numeric(8, 2))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class EpisodeLogModel(Base):
    """One row per resolved episode, whatever the verdict (locked decision 3).

    Every fit named in a DE row must be computable from this log alone, and a
    base rate is a ratio, so the two failing verdicts are the denominator rather
    than discards. `verdict` is therefore a column, not something implied by a
    row existing.

    Named `pattern_episodes` and not `episodes` because `refill_episodes` already
    uses the word for a narrower and unrelated thing. `episode_type` is what this
    table is keyed by in practice.
    """

    __tablename__ = "pattern_episodes"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    episode_type = Column(Text, nullable=False)
    instrument = Column(Text, nullable=False)
    side = Column(Text, nullable=False)
    level_price = Column(Numeric(12, 4), nullable=False)
    verdict = Column(Text, nullable=False)  # PROMOTED / INVALIDATED / EXPIRED
    opened_at = Column(DateTime(timezone=True), nullable=False, index=True)
    resolved_at = Column(DateTime(timezone=True), nullable=False)
    duration_seconds = Column(Numeric(10, 2))
    # Stamped from `opened_at`, never from the wall clock, so a replayed fixture
    # carries the tape's session rather than the session of the replay.
    session_bucket = Column(Text, nullable=False)
    # SVI.2: instant stamps the episode, confirmed is what the ledger reads.
    instant_regime = Column(Text)
    confirmed_regime = Column(Text)
    # The phase history. JSONB rather than columns because phase names belong to
    # the pattern and no two patterns share a vocabulary; the fields every
    # pattern has in common are the named columns above.
    transitions = Column(JSONB)
    # The prior parameters in force, logged per episode so the later calibration
    # has something to move away from (locked decision 6).
    priors = Column(JSONB)
    # What the tape supplied where `priors` says what was demanded. A gate with
    # no measurement beside it can only show that every logged episode passed
    # it, which is a study rather than a query (DE-2, DE-7).
    observed = Column(JSONB)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class GateDecisionLogModel(Base):
    """One row per emission-gate evaluation, whatever it decided (EI-5b).

    The shadow record every threshold fit is computed from. It existed only as
    an `episodes.emission_check` log line, which rotates, so a fit older than a
    rotation could not be re-run.

    Named columns rather than a JSON blob because every field here is queried:
    the three limbs of `emit` are what a fit decomposes, and the two priors are
    what makes rows either side of a re-tune poolable or not.
    """

    __tablename__ = "ledger_gate_decisions"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    # The exchange stamp the decision was computed at, not the wall clock the
    # row is written at. `created_at` is that, and the two disagree by the batch
    # flush interval, which is what a join back to the episode row turns on.
    at = Column(DateTime(timezone=True), nullable=False, index=True)
    instrument = Column(Text, nullable=False)
    side = Column(Text, nullable=False)
    emit = Column(Boolean, nullable=False)
    enabled = Column(Boolean, nullable=False)
    conviction = Column(DOUBLE_PRECISION, nullable=False)
    # The sum before the clamp, so the size of the saturation dead zone stays
    # measurable from the record rather than only arguable from the code.
    raw_conviction = Column(DOUBLE_PRECISION, nullable=False)
    threshold = Column(DOUBLE_PRECISION, nullable=False)
    # The three limbs of `emit`, separately. `reason` says which one refused in
    # prose; these say it in SQL.
    conviction_met = Column(Boolean, nullable=False)
    confirmation_is_new = Column(Boolean, nullable=False)
    fresh_type = Column(Text)
    # What the tape gave where `freshness_window_s` says what was demanded, the
    # same split `pattern_episodes.observed` makes. NULL means nothing
    # confirmed, which a zero would misread as a same-tick confirmation.
    fresh_age_s = Column(DOUBLE_PRECISION)
    decay_half_life_s = Column(DOUBLE_PRECISION, nullable=False)
    freshness_window_s = Column(DOUBLE_PRECISION, nullable=False)
    reason = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class LiquidityRegimeModel(Base):
    __tablename__ = "liquidity_regimes"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    instrument = Column(Text, nullable=False)
    regime = Column(Text, nullable=False)  # RANGE / UPTREND / DOWNTREND / BREAKOUT_IMMINENT
    previous_regime = Column(Text)
    bid_imbalance_ratio = Column(Numeric(6, 4))
    near_imbalance_ratio = Column(Numeric(6, 4))
    confidence = Column(Numeric(4, 3))
    signal_horizon = Column(Text)
    window_seconds = Column(Numeric(8, 2))
    sample_count = Column(Integer)
    window_fill_pct = Column(Numeric(5, 4))
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class HedgingPressureModel(Base):
    __tablename__ = "hedging_pressure"

    id = Column(Integer, primary_key=True, autoincrement=True)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    symbol = Column(Text, nullable=False)
    score = Column(Numeric(5, 4), nullable=False)
    direction = Column(Text, nullable=False)
    regime = Column(Text, nullable=False)
    regime_intensity = Column(Numeric(4, 3))
    gex_regime_score = Column(Numeric(5, 4))
    wall_gravity = Column(Numeric(5, 4))
    zero_gamma_score = Column(Numeric(5, 4))
    pc_trend_score = Column(Numeric(5, 4))
    oi_shift_score = Column(Numeric(5, 4))
    call_wall_strike = Column(Numeric(10, 2))
    put_wall_strike = Column(Numeric(10, 2))
    narrative = Column(Text)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class SystemMetricModel(Base):
    __tablename__ = "system_metrics"

    time = Column(DateTime(timezone=True), primary_key=True)
    component = Column(Text, primary_key=True)
    metric_name = Column(Text, primary_key=True)
    # Shared-spine keying (WP5 / migration 0020): each product's heartbeat is
    # distinct so the per-product watchdog filters only its own.
    instrument = Column(Text, primary_key=True, nullable=False)
    # numeric(20,4), not (14,4): `db.pgdata_bytes` crossed 10 GB on 2026-07-24
    # and overflowed the 10-digit integer part, which failed the whole metric
    # batch and silently froze every write — including the heartbeat the
    # watchdog reads. See migration 0024.
    value = Column(Numeric(20, 4), nullable=False)
    labels = Column(JSONB, default=dict)


class SVIMetricModel(Base):
    __tablename__ = "svi_metrics"

    timestamp = Column(DateTime(timezone=True), primary_key=True)
    instrument = Column(Text, primary_key=True)
    bucket_volume = Column(Integer, nullable=False)
    buckets_completed = Column(Integer, primary_key=True)
    bucket_duration_seconds = Column(Numeric(8, 2), nullable=False)
    signed_imbalance = Column(Numeric(6, 5), nullable=False)
    signed_pressure_short = Column(Numeric(6, 5), nullable=False)
    signed_pressure_long = Column(Numeric(6, 5), nullable=False)
    signed_pressure_ema = Column(Numeric(6, 5), nullable=True)
    cum_signed_volume = Column(BigInteger, nullable=False)
    persistence_lag1 = Column(Numeric(6, 5), nullable=False)
    persistence_lag_k = Column(JSONB, nullable=False)
    run_length = Column(Integer, nullable=False)
    sign_flip_rate = Column(Numeric(5, 4), nullable=False)
    imbalance_dispersion = Column(Numeric(6, 5), nullable=False)
    lead_corr_k = Column(Numeric(6, 5), nullable=False)
    pressure_price_divergence = Column(Boolean, nullable=False)
    flow_regime = Column(Text, nullable=False)
    snr = Column(Numeric(8, 4), nullable=True)
    instant_regime = Column(Text, nullable=True)
    regime_age_seconds = Column(Numeric(10, 2), nullable=True)
    # Nullable because rows written before migration 0034 have no value, and
    # because the tracker itself reports None until a bucket has closed.
    composition_buy_pct = Column(Numeric(5, 4), nullable=True)


class VolumeProfileSnapshotModel(Base):
    __tablename__ = "volume_profile_snapshots"

    date = Column(Date, primary_key=True)
    instrument = Column(Text, primary_key=True)
    poc_price = Column(Numeric(12, 4))
    value_area_high = Column(Numeric(12, 4))
    value_area_low = Column(Numeric(12, 4))
    session_high = Column(Numeric(12, 4))
    session_low = Column(Numeric(12, 4))
    total_volume = Column(BigInteger)
    price_buckets = Column(JSONB)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


# ── Event → row mappers ─────────────────────────────────────────────────────


def absorption_event_to_row(event: AbsorptionEvent) -> AbsorptionEventModel:
    """Map an ``AbsorptionEvent`` to its persistence row (enums via ``.value``)."""
    return AbsorptionEventModel(
        instrument=event.instrument,
        timestamp=event.timestamp,
        price_level=event.price_level,
        volume=event.volume,
        side=event.side.value,
        time_window_ms=event.time_window_ms,
        aggressor_trades=event.aggressor_trades,
        first_trade_time=event.first_trade_time,
        last_trade_time=event.last_trade_time,
        detection_method=event.detection_method,
        threshold_used=event.threshold_used,
        price_impact=event.price_impact,
        volume_delta_ratio=event.volume_delta_ratio,
        signal_horizon=event.signal_horizon.value,
        window_seconds=event.window_seconds,
        sample_count=event.sample_count,
        age_seconds=event.age_seconds,
        window_fill_pct=event.window_fill_pct,
        measurement_windows_minutes=list(event.measurement_windows_minutes),
        outcome=event.outcome,
        displacement_ticks=event.displacement_ticks,
        refill_ratio=event.refill_ratio,
        one_sided=event.one_sided,
        confirmation_window_s=event.confirmation_window_s,
        aggressor_side=event.aggressor_side.value,
        absorbing_side=(
            event.absorbing_side.value if event.absorbing_side is not None else None
        ),
        peak_displacement_ticks=event.peak_displacement_ticks,
        prior_fizzles_at_level=event.prior_fizzles_at_level,
    )


def sweep_event_to_row(event: SweepEvent) -> SweepEventModel:
    """Map a ``SweepEvent`` to its persistence row (enums via ``.value``)."""
    return SweepEventModel(
        instrument=event.instrument,
        timestamp=event.timestamp,
        price_level=event.price_level,
        volume=event.volume,
        side=event.side.value,
        time_window_ms=event.time_window_ms,
        aggressor_trades=event.aggressor_trades,
        first_trade_time=event.first_trade_time,
        last_trade_time=event.last_trade_time,
        detection_method=event.detection_method,
        price_impact=event.price_impact,
        volume_delta_ratio=event.volume_delta_ratio,
        displacement_ticks=event.displacement_ticks,
        outcome=event.outcome,
        one_sided=event.one_sided,
        confirmation_window_s=event.confirmation_window_s,
        threshold_used=event.threshold_used,
    )


# ── Master data repository (migration 0013) ─────────────────────────────────


class TradeModel(Base):
    __tablename__ = "trades"

    ts = Column(DateTime(timezone=True), primary_key=True)
    instrument = Column(Text, primary_key=True)
    price = Column(DOUBLE_PRECISION, nullable=False)
    volume = Column(Integer, nullable=False)
    side = Column(SmallInteger, nullable=False)
    aggressor_raw = Column(SmallInteger)
    trade_id = Column(Text, primary_key=True)
    source = Column(Text, nullable=False)


class BboQuoteModel(Base):
    __tablename__ = "bbo_quotes"

    ts = Column(DateTime(timezone=True), primary_key=True)
    instrument = Column(Text, primary_key=True)
    bid = Column(DOUBLE_PRECISION)
    ask = Column(DOUBLE_PRECISION)
    bid_size = Column(Integer)
    ask_size = Column(Integer)


class MbpSnapshotModel(Base):
    __tablename__ = "mbp_snapshots"

    ts = Column(DateTime(timezone=True), primary_key=True)
    instrument = Column(Text, primary_key=True)
    bids = Column(JSONB)
    asks = Column(JSONB)
    update_type = Column(SmallInteger)


class HeatmapColumnModel(Base):
    """One encoded heatmap frame per (bucket close, instrument, tier).

    `ts` is the epoch of the bucket CLOSE (A-D26), so a row covers the
    half-open span (ts - tier_period, ts]. The composite key matches
    MbpSnapshotModel's shape: no surrogate id, because the tuple is the
    identity and a second row for it would be a duplicate frame.
    """

    __tablename__ = "heatmap_columns"

    ts = Column(DateTime(timezone=True), primary_key=True)
    instrument = Column(Text, primary_key=True)
    tier = Column(SmallInteger, primary_key=True)
    band_ticks = Column(Integer)
    level_count = Column(Integer)
    dropped = Column(Integer)
    frame = Column(LargeBinary)


class OptionsTradeModel(Base):
    __tablename__ = "options_trades"

    ts = Column(DateTime(timezone=True), primary_key=True)
    symbol = Column(Text, primary_key=True)
    underlying = Column(Text)
    exchange = Column(Text)
    price = Column(DOUBLE_PRECISION, nullable=False)
    volume = Column(Integer, nullable=False)
    aggressor = Column(SmallInteger)
    trade_id = Column(Text, primary_key=True)


class DailyBarModel(Base):
    __tablename__ = "daily_bars"

    trade_date = Column(Date, primary_key=True)
    instrument = Column(Text, primary_key=True)
    open = Column(DOUBLE_PRECISION)
    high = Column(DOUBLE_PRECISION)
    low = Column(DOUBLE_PRECISION)
    close = Column(DOUBLE_PRECISION)
    settlement_price = Column(DOUBLE_PRECISION)
    volume = Column(BigInteger)
    num_trades = Column(BigInteger)
    bid_volume = Column(BigInteger)
    ask_volume = Column(BigInteger)
    source = Column(Text)


class DataCoverageModel(Base):
    __tablename__ = "data_coverage"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    data_type = Column(Text, nullable=False)
    instrument = Column(Text, nullable=False)
    start_ts = Column(DateTime(timezone=True), nullable=False)
    end_ts = Column(DateTime(timezone=True), nullable=False)
    source = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))


class LargeTradeAlertModel(Base):
    __tablename__ = "large_trade_alerts"

    ts = Column(DateTime(timezone=True), primary_key=True)
    instrument = Column(Text, primary_key=True)
    threshold_contracts = Column(Integer)
    trade_volume = Column(Integer)
    side = Column(Text)
    price = Column(Numeric(12, 4))
    trade_id = Column(Text, primary_key=True)


class LargeTradeFollowThroughModel(Base):
    __tablename__ = "large_trade_followthroughs"

    triggered_at = Column(DateTime(timezone=True), primary_key=True)
    instrument = Column(Text, primary_key=True)
    side = Column(Text)
    stage = Column(Text, primary_key=True)
    window_start = Column(DateTime(timezone=True))
    window_end = Column(DateTime(timezone=True))
    threshold = Column(Integer)
    volume_total = Column(BigInteger)
    opposite_volume_total = Column(BigInteger)
    net_volume = Column(BigInteger)
    contributing_trades = Column(Integer)
    originating_trade_id = Column(Text, primary_key=True)


class SVIAlertModel(Base):
    __tablename__ = "svi_alerts"

    ts = Column(DateTime(timezone=True), primary_key=True)
    instrument = Column(Text, primary_key=True)
    flow_regime = Column(Text)
    previous_regime = Column(Text)
    signed_pressure_short = Column(Numeric(6, 5))
    persistence_lag1 = Column(Numeric(6, 5))
    message = Column(Text)


class UOAEventModel(Base):
    __tablename__ = "uoa_events"

    ts = Column(DateTime(timezone=True), primary_key=True)
    symbol = Column(Text, primary_key=True)
    underlying = Column(Text)
    strike = Column(Numeric(10, 2))
    expiry = Column(DateTime(timezone=True))
    option_type = Column(Text)
    signal_type = Column(Text, primary_key=True)
    severity = Column(Text)
    volume = Column(Integer)
    session_volume = Column(Integer)
    open_interest = Column(Integer)
    volume_oi_ratio = Column(Numeric(12, 4))
    volume_vs_adv = Column(Numeric(12, 4))
    delta = Column(Numeric(6, 4))
    premium = Column(Numeric(16, 2))
    trade_side = Column(Text)
    dte = Column(Integer)
    moneyness = Column(Text)
    source_trade_id = Column(Text)
    event_seq = Column(Integer, primary_key=True, nullable=False, server_default="0")


class ClustererCheckpointModel(Base):
    __tablename__ = "clusterer_checkpoints"

    ts = Column(DateTime(timezone=True), primary_key=True)
    instrument = Column(Text, primary_key=True)
    checkpoints = Column(JSONB)


class UOAAdvStateModel(Base):
    __tablename__ = "uoa_adv_state"

    symbol = Column(Text, primary_key=True)
    trade_date = Column(Date, primary_key=True)
    session_volume = Column(BigInteger)
    session_premium = Column(DOUBLE_PRECISION)


class ActiveContractModel(Base):
    """The confirmed front-month contract per product root, one row each.

    Server-written only (D6). The roll gate writes it and boot reads it; nothing
    client-facing can reach it, which is why this is a dedicated table rather
    than a key in the client-writable settings store.

    ``root_symbol`` is the primary key on purpose: this table answers "which
    contract is current", not "which contracts have been current". A second row
    per root would turn every read into a query with an ordering, and an
    ordering is a thing that can be got wrong at the one moment it matters.
    The roll history lives in the log.

    ``instrument`` carries the exchange (``"GCZ6:COMEX"``, D7) because that is
    the form the bridge subscription takes; re-deriving it per read would be a
    second place for a product to acquire a COMEX default it never asked for.
    """

    __tablename__ = "active_contract"

    root_symbol = Column(Text, primary_key=True)
    instrument = Column(Text, nullable=False)
    source = Column(Text, nullable=False)
    confirmed_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )


def _row_model_to_dict(row, *, exclude: set[str] | None = None) -> dict:
    excluded = exclude or set()
    return {
        column.name: getattr(row, column.name)
        for column in row.__table__.columns
        if column.name not in excluded
    }


def absorption_event_to_row_dict(event: AbsorptionEvent) -> dict:
    return _row_model_to_dict(
        absorption_event_to_row(event),
        exclude={"id", "created_at"},
    )


def sweep_event_to_row_dict(event: SweepEvent) -> dict:
    return _row_model_to_dict(
        sweep_event_to_row(event),
        exclude={"id", "created_at"},
    )


def liquidity_marker_event_to_row_dict(event: LiquidityMarkerEvent) -> dict:
    return {
        "timestamp": event.timestamp,
        "instrument": event.instrument,
        "event_type": event.event_type,
        "price_level": event.price_level,
        "side": event.side,
        "mid_price": event.mid_price,
        "volume_delta": event.volume_delta,
        "volume_before": event.volume_before,
        "volume_after": event.volume_after,
        "at_key_level": event.at_key_level,
        "order_count": event.order_count,
        "stacking_count": event.stacking_count,
        "pulling_count": event.pulling_count,
        "dominant": event.dominant,
        "implication": event.implication,
        "bucket_start": event.bucket_start,
        "bucket_end": event.bucket_end,
        "mbo_add_count": event.mbo_add_count,
        "mbo_delete_count": event.mbo_delete_count,
        "mbo_modify_count": event.mbo_modify_count,
        "trade_count": event.trade_count,
        "traded_volume": event.traded_volume,
        "marker_state": event.marker_state,
        "distance_ticks": event.distance_ticks,
        "near_max_ticks": event.near_max_ticks,
        "size_bucket": event.size_bucket,
        "signal_horizon": event.signal_horizon.value,
        "window_seconds": event.window_seconds,
        # sample_count is deliberately absent, so the column reads NULL on
        # every row this writes. See LiquidityDynamicsModel.sample_count for
        # what the NULL means.
    }


def liquidity_refill_event_to_row_dict(event: LiquidityRefillEvent) -> dict:
    return {
        "timestamp": event.timestamp,
        "instrument": event.instrument,
        "price_level": event.price_level,
        "side": event.side,
        "phase": event.phase,
        "refill_windows": event.refill_windows,
        "consumed_total": event.consumed_total,
        "consumed_window": event.consumed_window,
        "display_size": event.display_size,
        "replenishment_ratio": event.replenishment_ratio,
        "max_replenishment_ratio": event.max_replenishment_ratio,
        "book_oscillation": event.book_oscillation,
        "stacking_count": event.stacking_count,
        "pulling_count": event.pulling_count,
        "modal_clip_share": event.modal_clip_share,
        "mode_size": event.mode_size,
        "distinct_sizes": event.distinct_sizes,
        "distance_ticks": event.distance_ticks,
        "near_max_ticks": event.near_max_ticks,
        "at_key_level": event.at_key_level,
        "mid_price": event.mid_price,
        "duration_seconds": event.duration_seconds,
        "end_reason": event.end_reason,
        "window_seconds": event.window_seconds,
    }


def episode_event_to_row_dict(event: EpisodeEvent) -> dict:
    """Flatten a resolved episode into a `pattern_episodes` row.

    Two conversions here are load-bearing rather than cosmetic, and both fail in
    the same invisible way if skipped: the exception surfaces inside the batch
    flush, where it is caught and logged as `recorder.batch_write_failed`, so the
    whole batch vanishes with no traceback anywhere near the cause.

    `verdict` is a `str`-Enum, which stringifies to `EpisodeVerdict.PROMOTED`
    through some paths and `PROMOTED` through others; the column is TEXT, so
    `.value` pins which one lands. And `transitions` carries datetimes, which
    JSONB cannot serialize, so the stamps go in as ISO strings.
    """
    return {
        "episode_type": event.episode_type,
        "instrument": event.instrument,
        "side": event.side,
        "level_price": event.level_price,
        "verdict": event.verdict.value,
        "opened_at": event.opened_at,
        "resolved_at": event.resolved_at,
        "duration_seconds": event.duration_seconds,
        "session_bucket": event.session_bucket,
        "instant_regime": event.instant_regime,
        "confirmed_regime": event.confirmed_regime,
        "transitions": [[phase, at.isoformat()] for phase, at in event.transitions],
        "priors": dict(event.priors),
        "observed": dict(event.observed),
    }


def gate_decision_to_row_dict(
    decision: EmissionDecision, *, instrument: str, decay_half_life_s: float
) -> dict:
    """Flatten one gate evaluation into a `ledger_gate_decisions` row.

    Args:
        decision: The gate's answer, with the numbers that produced it.
        instrument: The LEDGER's instrument, not the runner's. A row naming a
            retired contract is how a failed rebind becomes visible, so this is
            passed rather than derived here.
        decay_half_life_s: The ledger setting the conviction was decayed under.
            It is not on the decision and it is expected to move, so without it
            rows either side of a re-tune pool silently.
    """
    fresh = decision.fresh_confirmation
    return {
        "at": decision.at,
        "instrument": instrument,
        "side": decision.side,
        "emit": decision.emit,
        "enabled": decision.enabled,
        "conviction": decision.conviction,
        "raw_conviction": decision.raw_conviction,
        "threshold": decision.threshold,
        "conviction_met": decision.conviction_met,
        "confirmation_is_new": decision.confirmation_is_new,
        "fresh_type": None if fresh is None else fresh.episode_type,
        "fresh_age_s": (
            None if fresh is None else (decision.at - fresh.at).total_seconds()
        ),
        "decay_half_life_s": decay_half_life_s,
        "freshness_window_s": decision.freshness_window_s,
        "reason": decision.reason,
    }


def liquidity_key_level_event_to_row_dict(event: LiquidityKeyLevelEvent) -> dict:
    return {
        "timestamp": event.timestamp,
        "instrument": event.instrument,
        "price_zone": event.price_zone,
        "zone_width_ticks": event.zone_width_ticks,
        "avg_volume": event.avg_volume,
        "role": event.role,
        "event_type": event.event_type,
        "persistence_pct": event.persistence_pct,
        "distance_ticks": event.distance_ticks,
        "bucket_start": event.bucket_start,
        "bucket_end": event.bucket_end,
        "signal_horizon": event.signal_horizon.value,
        "window_seconds": event.window_seconds,
        "sample_count": event.sample_count,
    }


def liquidity_key_level_snapshot_to_row_dict(
    *,
    instrument: str,
    snapshot_ts: datetime,
    level: dict,
) -> dict:
    return {
        "timestamp": snapshot_ts,
        "instrument": instrument,
        "price_zone": level["price_zone"],
        "zone_width_ticks": level["zone_width_ticks"],
        "avg_volume": level["avg_volume"],
        "max_volume": level.get("max_volume"),
        "role": level["role"],
        "event_type": "SNAPSHOT",
        "persistence_pct": level.get("persistence_pct"),
        "distance_ticks": level.get("distance_ticks"),
        "score": level.get("score"),
        "trend": level.get("trend"),
        "bucket_start": level.get("bucket_start"),
        "bucket_end": level.get("bucket_end"),
        "snapshot_ts": snapshot_ts,
    }


def liquidity_regime_event_to_row_dict(event: LiquidityRegimeEvent) -> dict:
    return {
        "timestamp": event.timestamp,
        "instrument": event.instrument,
        "regime": event.regime,
        "previous_regime": event.previous_regime,
        "bid_imbalance_ratio": event.bid_imbalance_ratio,
        "near_imbalance_ratio": event.near_imbalance_ratio,
        "confidence": event.confidence,
        "signal_horizon": event.signal_horizon.value,
        "window_seconds": event.window_seconds,
        "sample_count": event.sample_count,
        "window_fill_pct": event.window_fill_pct,
    }


def hedging_pressure_update_to_row_dict(event: HedgingPressureUpdate) -> dict:
    return {
        "timestamp": event.timestamp,
        "symbol": event.symbol,
        "score": event.score,
        "direction": event.direction.value,
        "regime": event.regime.value,
        "regime_intensity": event.regime_intensity,
        "gex_regime_score": event.gex_regime_score,
        "wall_gravity": event.wall_gravity,
        "zero_gamma_score": event.zero_gamma_score,
        "pc_trend_score": event.pc_trend_score,
        "oi_shift_score": event.oi_shift_score,
        "call_wall_strike": event.call_wall_strike,
        "put_wall_strike": event.put_wall_strike,
        "narrative": event.narrative,
    }


def svi_update_to_row_dict(event: SVIUpdate) -> dict:
    return {
        "timestamp": event.timestamp,
        "instrument": event.instrument,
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
        "snr": event.snr,
        "instant_regime": event.instant_regime,
        "regime_age_seconds": event.regime_age_seconds,
        "composition_buy_pct": event.composition_buy_pct,
    }


def svi_alert_to_row_dict(event: SVIAlert) -> dict:
    return {
        "ts": event.timestamp,
        "instrument": event.instrument,
        "flow_regime": event.flow_regime,
        "previous_regime": event.previous_regime,
        "signed_pressure_short": event.signed_pressure_short,
        "persistence_lag1": event.persistence_lag1,
        "message": event.message,
    }


def regime_transition_to_row_dict(event, advisory_sent: bool) -> dict:
    """RegimeTransition -> regime_transitions row (Plan 2 §1.8).

    ``direction``/``message`` are deliberately not columns; ``grade`` is
    lifted out of the conjunction record for direct filtering.
    """
    conjunction = event.conjunction
    return {
        "created_at": event.timestamp,
        "instrument": event.instrument,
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
        "advisory_sent": advisory_sent,
    }


def delta_update_to_metric_rows(event: DeltaUpdate) -> list[dict]:
    rows: list[dict] = []
    for timeframe, frame in event.timeframes.items():
        rows.append(
            {
                "timestamp": event.timestamp,
                "instrument": event.instrument,
                "timeframe": timeframe,
                "delta": int(frame.get("delta", 0) or 0),
                "buy_volume": int(frame.get("buy_volume", 0) or 0),
                "sell_volume": int(frame.get("sell_volume", 0) or 0),
                "imbalance": float(frame.get("imbalance", 0.0) or 0.0),
                "delta_rate": float(frame.get("delta_rate", 0.0) or 0.0),
                "trade_count": int(frame.get("trade_count", 0) or 0),
            }
        )
    return rows


def delta_update_to_session_cvd_row_dict(event: DeltaUpdate) -> dict:
    return {
        "timestamp": event.timestamp,
        "instrument": event.instrument,
        "window_cvd": int(event.session_cvd),
        # Buy/sell volumes are not tracked on the emitted event; write NULL
        # instead of a fabricated 0 (schema-honesty 17A).
        "session_buy_volume": None,
        "session_sell_volume": None,
    }


def large_trade_alert_to_row_dict(event: LargeTradeAlert) -> dict:
    return {
        "ts": event.alert_timestamp,
        "instrument": event.instrument,
        "threshold_contracts": event.threshold_contracts,
        "trade_volume": event.trade_volume,
        "side": event.side.value,
        "price": event.price,
        "trade_id": event.trade_id,
    }


def large_trade_followthrough_to_row_dict(event: LargeTradeFollowThroughAlert) -> dict:
    return {
        "triggered_at": event.triggered_at,
        "instrument": event.instrument,
        "side": event.side.value,
        "stage": event.stage,
        "window_start": event.window_start,
        "window_end": event.window_end,
        "threshold": event.threshold,
        "volume_total": event.volume_total,
        "opposite_volume_total": event.opposite_volume_total,
        "net_volume": event.net_volume,
        "contributing_trades": event.contributing_trades,
        "originating_trade_id": event.originating_trade_id,
    }


def uoa_event_to_row_dict(event: UOAEvent) -> dict:
    return {
        "ts": event.timestamp,
        "symbol": event.symbol,
        "underlying": event.underlying,
        "strike": event.strike,
        "expiry": event.expiry,
        "option_type": event.option_type.value,
        "signal_type": event.signal_type.value,
        "severity": event.severity.value,
        "volume": event.volume,
        "session_volume": event.session_volume,
        "open_interest": event.open_interest,
        "volume_oi_ratio": event.volume_oi_ratio,
        "volume_vs_adv": event.volume_vs_adv,
        "delta": event.delta,
        "premium": event.premium,
        "trade_side": event.trade_side.value,
        "dte": event.dte,
        "moneyness": event.moneyness.value,
        "source_trade_id": event.source_trade_id,
        "event_seq": event.event_seq,
    }

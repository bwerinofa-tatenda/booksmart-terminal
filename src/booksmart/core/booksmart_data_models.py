"""SQLAlchemy models for the ``booksmart_data`` Postgres schema.

These tables retire the former SQLite ``options.db`` app-state store: the
signal/brief/attempt/level-reaction/options repositories move onto the shared
core :class:`~booksmart.core.database.Base` under the dedicated
``booksmart_data`` schema (same TimescaleDB database, same Alembic chain).

Columns are carried verbatim by name from the original SQLite models
(``signals/repository.py``, ``signals/attempts.py``, ``signals/level_reactions.py``,
``signals/brief_failures.py``, ``briefs/repository.py``, ``options/models.py``).
Type mapping: ``Integer`` id PK -> ``BigInteger`` + ``Identity``; SQLite
``DateTime``/TEXT-timestamps -> ``TIMESTAMPTZ``; JSON-as-TEXT -> ``JSONB``; gzip
``LargeBinary`` -> ``BYTEA``; numerics keep their SQLite model types. New event
tables (signal_events, oi_daily, flow_absorption_events, uoa_alerts,
ingest_loss_events) follow the normative spec in the sprint plan (§DDL).
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Identity,
    Index,
    Integer,
    LargeBinary,
    Numeric,
    PrimaryKeyConstraint,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import DOUBLE_PRECISION, JSONB

from .database import Base

_SCHEMA = {"schema": "booksmart_data"}


# ── Migrated app-state tables (source of column truth = the cited SQLite model) ──


class BdSignalModel(Base):
    """Persisted AI signals (from ``signals/repository.py`` ``SignalModel``).

    Named ``BdSignalModel`` (not ``SignalModel``) to avoid a class-name
    collision with the legacy core ``SignalModel`` on the shared declarative
    registry: core string-relationships resolve ``"SignalModel"`` by class name,
    so two classes under that name break every core ORM query until the legacy
    model is retired (Phase 11). Table/column names stay verbatim per §1.2.
    """

    __tablename__ = "signals"

    id = Column(BigInteger, Identity(), primary_key=True)
    instrument = Column(Text, nullable=False)
    signal_type = Column(Text, nullable=False)
    confidence = Column(Text, nullable=True)
    trigger = Column(Text, nullable=True)
    signal_code = Column(Text, nullable=True)
    payload = Column(JSONB, nullable=False)
    generated_at = Column(DateTime(timezone=True), nullable=False)

    __table_args__ = (
        Index("ix_bd_signals_generated_at", "generated_at"),
        Index("ix_bd_signals_signal_code", "signal_code"),
        _SCHEMA,
    )


class StagingSignalModel(Base):
    """Shadow-pipeline signals (from ``StagingSignalModel``)."""

    __tablename__ = "staging_signals"

    id = Column(BigInteger, Identity(), primary_key=True)
    instrument = Column(Text, nullable=False)
    signal_type = Column(Text, nullable=False)
    confidence = Column(Text, nullable=True)
    trigger = Column(Text, nullable=True)
    signal_code = Column(Text, nullable=True)
    payload = Column(JSONB, nullable=False)
    generated_at = Column(DateTime(timezone=True), nullable=False)
    cycle_id = Column(Text, nullable=True)
    panel_id = Column(Text, nullable=True)
    signal_stream = Column(Text, nullable=True)

    __table_args__ = (_SCHEMA,)


class SignalAttemptModel(Base):
    """One AI signal-pipeline attempt (from ``signals/attempts.py``)."""

    __tablename__ = "signal_attempts"

    id = Column(BigInteger, Identity(), primary_key=True)
    created_at = Column(DateTime(timezone=True), nullable=False)
    instrument = Column(Text, nullable=False)
    outcome = Column(Text, nullable=False)
    signal_id = Column(Text, nullable=True)
    signal_type = Column(Text, nullable=True)
    confidence = Column(Text, nullable=True)
    failed_gate = Column(Text, nullable=True)
    bias_status = Column(Text, nullable=True)
    bias_fired_trigger = Column(Text, nullable=True)
    veto_reason = Column(Text, nullable=True)
    error_class = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    macro_provider = Column(Text, nullable=True)
    macro_model = Column(Text, nullable=True)
    micro_provider = Column(Text, nullable=True)
    micro_model = Column(Text, nullable=True)
    latency_ms = Column(Integer, nullable=True)
    context_payload = Column(LargeBinary, nullable=True)
    context_payload_size_bytes = Column(Integer, nullable=True)
    trigger = Column(Text, nullable=True)
    macro_brief_failed = Column(Boolean, nullable=True)
    macro_brief_failure_reason = Column(Text, nullable=True)
    suppressed_duplicate = Column(Boolean, nullable=True)
    # Plan 1: serialized EmissionDecision.to_json() (nullable — populated only
    # when the emission decision ran in shadow/enforce mode).
    decision_json = Column(Text, nullable=True)
    # D377(1): averaged true range in points at the moment of the attempt, or
    # NULL when it was unavailable. NULL is the measurement rather than a value
    # to fill in, and 0.0 is a legal reading, so there is no server default.
    atr_points = Column(Float, nullable=True)
    # D520: which of the nine reasons in signals.geometry made atr_points NULL.
    # Unvalidated on purpose, so an unknown reason reaches the column.
    atr_reason = Column(Text, nullable=True)

    __table_args__ = (
        Index("ix_signal_attempts_created_at", "created_at"),
        Index("ix_signal_attempts_outcome", "outcome"),
        Index("ix_signal_attempts_failed_gate", "failed_gate"),
        _SCHEMA,
    )


class StagingSignalAttemptModel(Base):
    """One shadow-pipeline attempt (from ``StagingSignalAttemptModel``)."""

    __tablename__ = "staging_signal_attempts"

    id = Column(BigInteger, Identity(), primary_key=True)
    created_at = Column(DateTime(timezone=True), nullable=False)
    instrument = Column(Text, nullable=False)
    outcome = Column(Text, nullable=False)
    signal_id = Column(Text, nullable=True)
    signal_type = Column(Text, nullable=True)
    confidence = Column(Text, nullable=True)
    failed_gate = Column(Text, nullable=True)
    bias_status = Column(Text, nullable=True)
    bias_fired_trigger = Column(Text, nullable=True)
    veto_reason = Column(Text, nullable=True)
    error_class = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    macro_provider = Column(Text, nullable=True)
    macro_model = Column(Text, nullable=True)
    micro_provider = Column(Text, nullable=True)
    micro_model = Column(Text, nullable=True)
    latency_ms = Column(Integer, nullable=True)
    context_payload = Column(LargeBinary, nullable=True)
    context_payload_size_bytes = Column(Integer, nullable=True)
    trigger = Column(Text, nullable=True)
    macro_brief_failed = Column(Boolean, nullable=True)
    macro_brief_failure_reason = Column(Text, nullable=True)
    suppressed_duplicate = Column(Boolean, nullable=True)
    # Plan 1: serialized EmissionDecision.to_json() (nullable — populated only
    # when the emission decision ran in shadow/enforce mode).
    decision_json = Column(Text, nullable=True)
    cycle_id = Column(Text, nullable=True)
    panel_id = Column(Text, nullable=True)
    signal_stream = Column(Text, nullable=True)
    # D377(1), mirroring the prod table. The shadow orchestrator writes through
    # the same _record_attempt_safely choke point, so the value arrives here
    # either way; storing it keeps a prod-versus-shadow parity read on this
    # column honest instead of reporting the shadow never had an ATR.
    atr_points = Column(Float, nullable=True)
    # D520, mirroring the prod table for the same parity reason.
    atr_reason = Column(Text, nullable=True)

    __table_args__ = (
        Index("ix_staging_signal_attempts_created_at", "created_at"),
        Index("ix_staging_signal_attempts_outcome", "outcome"),
        Index("ix_staging_signal_attempts_failed_gate", "failed_gate"),
        _SCHEMA,
    )


class StagingSpecialistFindingModel(Base):
    """One specialist's parsed Finding (from ``StagingSpecialistFindingModel``)."""

    __tablename__ = "staging_specialist_findings"

    id = Column(BigInteger, Identity(), primary_key=True)
    panel_id = Column(Text, nullable=False)
    cycle_id = Column(Text, nullable=True)
    # Product scope (S12). Nullable: backfilled from staging_mech_directives
    # via panel_id where recoverable; NULL means 'not recoverable', not 'unknown'.
    instrument = Column(Text, nullable=True)
    specialist_key = Column(Text, nullable=False)
    bias = Column(Text, nullable=True)
    state = Column(Text, nullable=True)
    trajectory = Column(Text, nullable=True)
    confidence = Column(Float, nullable=True)
    one_line = Column(Text, nullable=True)
    report = Column(Text, nullable=True)
    primary_level = Column(Float, nullable=True)
    primary_level_role = Column(Text, nullable=True)
    degraded = Column(Boolean, nullable=True)
    failure_class = Column(Text, nullable=True)
    retry_count = Column(Integer, nullable=True)
    missing_cross_inputs = Column(Text, nullable=True)
    latency_ms = Column(Integer, nullable=True)
    provider = Column(Text, nullable=True)
    model = Column(Text, nullable=True)
    generated_at = Column(DateTime(timezone=True), nullable=False)
    raw = Column(JSONB, nullable=True)
    cells = Column(JSONB(none_as_null=True), nullable=True)

    __table_args__ = (_SCHEMA,)


class StagingFusionPanelModel(Base):
    """One fused panel's votable-ledger summary (from ``StagingFusionPanelModel``)."""

    __tablename__ = "staging_fusion_panels"

    id = Column(BigInteger, Identity(), primary_key=True)
    panel_id = Column(Text, nullable=False)
    cycle_id = Column(Text, nullable=True)
    # Product scope (S12). Nullable: backfilled from staging_mech_directives
    # via panel_id where recoverable; NULL means 'not recoverable', not 'unknown'.
    instrument = Column(Text, nullable=True)
    alignment_score = Column(Float, nullable=True)
    dimensions_aligned = Column(Integer, nullable=True)
    long_alignment_score = Column(Float, nullable=True)
    short_alignment_score = Column(Float, nullable=True)
    dominant_side = Column(Text, nullable=True)
    shared_level_weight = Column(Float, nullable=True)
    flow_vote = Column(Text, nullable=True)
    cycle_mode = Column(Text, nullable=True)
    cycle_complete = Column(Boolean, nullable=True)
    # LLM-vs-mechanical findings parity (migration 0028, council F9). NULL = not
    # measured (no LLM panel to compare against, or the switch is off) — which is
    # NOT the same as 0, "measured, agreed on nothing". ``findings_in_force``
    # separates the modes where the mechanical findings produced this fusion from
    # the ones where they were only scored against it; ``cycle_mode`` cannot, it
    # carries the cycle type (live_bias / shadow_compare), not the brief mode.
    findings_agree = Column(Integer, nullable=True)
    findings_parity = Column(Text, nullable=True)
    findings_in_force = Column(Boolean, nullable=True)
    generated_at = Column(DateTime(timezone=True), nullable=False)

    __table_args__ = (_SCHEMA,)


class StagingMarketBriefModel(Base):
    """One fused specialist canonical brief (from ``StagingMarketBriefModel``)."""

    __tablename__ = "staging_market_briefs"

    id = Column(BigInteger, Identity(), primary_key=True)
    panel_id = Column(Text, nullable=True)
    cycle_id = Column(Text, nullable=True)
    # Product scope (S12). Nullable: backfilled from staging_mech_directives
    # via panel_id where recoverable; NULL means 'not recoverable', not 'unknown'.
    instrument = Column(Text, nullable=True)
    content = Column(Text, nullable=False)
    session = Column(Text, nullable=True)
    dimensions_aligned = Column(Integer, nullable=True)
    code_dimensions_aligned = Column(Integer, nullable=True)
    directive_ok = Column(Boolean, nullable=True)
    directive_repaired = Column(Boolean, nullable=True)
    generated_at = Column(DateTime(timezone=True), nullable=False)

    __table_args__ = (_SCHEMA,)


class StagingMechDirectiveModel(Base):
    """One mechanical-synthesizer directive diffed against the brain (Plan 3 B.3).

    Written every non-``llm`` bias cycle: the synthesizer's ``<brief_directive>``
    fields + ``rules_fired``/``digest_text``, alongside the brain directive it is
    diffed against. ``brief_mode`` is the EFFECTIVE mode this row was written under
    (``shadow`` | ``mech_shadow`` | ``mech``) — it disambiguates a mech_shadow
    reference-failure row (NULL ``brain_*``) from a ``mech``-mode row (NULL
    ``brain_*`` by design), so the C.1 diff scopes reference-health correctly.
    In ``shadow`` the ``brain_*`` come from the same cycle's canonical brain brief;
    ``brain_text`` stays NULL (that brief is already stored in
    ``staging_market_briefs``).
    """

    __tablename__ = "staging_mech_directives"

    id = Column(BigInteger, Identity(), primary_key=True)
    created_at = Column(DateTime(timezone=True), nullable=False)
    cycle_id = Column(Text, nullable=True)
    panel_id = Column(Text, nullable=True)
    instrument = Column(Text, nullable=True)
    brief_mode = Column(Text, nullable=False)
    regime = Column(Text, nullable=True)
    bias = Column(Text, nullable=True)
    conviction = Column(Text, nullable=True)
    primary_p = Column(Float, nullable=True)
    dimensions_aligned = Column(Integer, nullable=True)
    invalidation = Column(Text, nullable=True)
    squeeze_watch = Column(Text, nullable=True)
    alt1_bias = Column(Text, nullable=True)
    alt1_p = Column(Float, nullable=True)
    alt1_activation = Column(Text, nullable=True)
    alt2_bias = Column(Text, nullable=True)
    alt2_p = Column(Float, nullable=True)
    alt2_activation = Column(Text, nullable=True)
    rules_fired = Column(Text, nullable=True)  # JSON list of fired-rule strings
    digest_text = Column(Text, nullable=True)
    # JSON SynthInputs the directive was built from (D504 item 2). NULL on every
    # row written before migration 0044, which is why nothing may require it.
    inputs_json = Column(Text, nullable=True)
    # Narrative shadow envelope (mech-calendar plan step 12). NULL on every row
    # written before migration 0047 and on any cycle with the narrative off, which
    # is why nothing may require it.
    narrative_envelope = Column(JSONB(none_as_null=True), nullable=True)
    brain_regime = Column(Text, nullable=True)
    brain_bias = Column(Text, nullable=True)
    brain_conviction = Column(Text, nullable=True)
    brain_primary_p = Column(Float, nullable=True)
    brain_malformed = Column(Boolean, nullable=True)
    brain_text = Column(Text, nullable=True)
    match_bias = Column(Boolean, nullable=True)
    match_regime = Column(Boolean, nullable=True)
    match_conviction = Column(Boolean, nullable=True)
    generated_at = Column(DateTime(timezone=True), nullable=False)

    __table_args__ = (_SCHEMA,)


class MarketBriefModel(Base):
    """Persisted market briefs (from ``briefs/repository.py`` ``MarketBriefModel``)."""

    __tablename__ = "market_briefs"

    id = Column(BigInteger, Identity(), primary_key=True)
    # Shared-spine keying (WP5 / migration 0020): the active product; writers pass
    # it, existing rows were backfilled to 'GC'.
    instrument = Column(Text, nullable=False)
    content = Column(Text, nullable=False)
    session = Column(Text, nullable=True)
    generated_at = Column(DateTime(timezone=True), nullable=False)
    is_weekly = Column(Boolean, default=False)
    brief_type = Column(Text, nullable=False, server_default="market")

    __table_args__ = (_SCHEMA,)


class BriefFailureModel(Base):
    """One brief-generation failure event (from ``signals/brief_failures.py``)."""

    __tablename__ = "brief_failures"

    id = Column(BigInteger, Identity(), primary_key=True)
    # Shared-spine keying (WP5 / migration 0020): the active product; writers pass
    # it, existing rows were backfilled to 'GC'.
    instrument = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False)
    failure_source = Column(Text, nullable=False)
    trigger_source = Column(Text, nullable=True)
    failure_reason = Column(Text, nullable=False)
    error_class = Column(Text, nullable=True)
    error_message = Column(Text, nullable=True)
    provider_attempted = Column(Text, nullable=True)
    chain_length = Column(Integer, nullable=True)
    is_macro_stage = Column(Boolean, nullable=False, default=False)

    __table_args__ = (
        Index("ix_brief_failures_created_at", "created_at"),
        Index("ix_brief_failures_failure_source", "failure_source"),
        _SCHEMA,
    )


class LevelReactionModel(Base):
    """One terminal level-reaction scenario (from ``signals/level_reactions.py``)."""

    __tablename__ = "level_reactions"

    id = Column(BigInteger, Identity(), primary_key=True)
    created_at = Column(DateTime(timezone=True), nullable=False)
    instrument = Column(Text, nullable=False)
    price = Column(Float, nullable=False)
    role = Column(Text, nullable=False)
    tier = Column(Text, nullable=False)
    state = Column(Text, nullable=False)
    scenario = Column(Text, nullable=True)
    confidence = Column(Float, nullable=False, default=0.0)
    block_size = Column(Integer, nullable=False, default=0)
    block_age_s = Column(Float, nullable=True)
    distance_ticks = Column(Integer, nullable=False, default=0)
    evidence_json = Column(JSONB, nullable=True)
    signal_id = Column(Integer, nullable=True)
    source_tags = Column(Text, nullable=True)
    horizon = Column(Text, nullable=True)
    level_age_days = Column(Float, nullable=True)

    __table_args__ = (
        Index("ix_level_reactions_created_at", "created_at"),
        Index("ix_level_reactions_scenario", "scenario"),
        _SCHEMA,
    )


class OptionsSnapshotModel(Base):
    """Aggregate options metrics per fetch cycle (from ``options/models.py``)."""

    __tablename__ = "options_snapshots"

    id = Column(BigInteger, Identity(), primary_key=True)
    symbol = Column(Text, nullable=False)
    provider = Column(Text, nullable=False)
    fetched_at = Column(DateTime(timezone=True), nullable=False)
    spot_price = Column(Float, nullable=False)
    total_gex_oi = Column(Float, nullable=False)
    total_gex_vol = Column(Float, nullable=True)
    zero_gamma_strike = Column(Float, nullable=True)
    call_wall_strike = Column(Float, nullable=True)
    call_wall_gex = Column(Float, nullable=True)
    put_wall_strike = Column(Float, nullable=True)
    put_wall_gex = Column(Float, nullable=True)
    pc_ratio = Column(Float, nullable=True)
    top_5_gex = Column(JSONB, nullable=True)
    bucket_metrics = Column(JSONB, nullable=True)
    created_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )
    # New GEX-contract columns (P9.13): strike-aggregated top_5_gex + honest bases.
    total_gex_weighted = Column(Float, nullable=True)
    gross_gex = Column(Float, nullable=True)
    gex_basis = Column(Text, nullable=True)
    oi_coverage = Column(Float, nullable=True)
    spot_source = Column(Text, nullable=True)
    # Per-expiration ledger, schema version 1 (migration 0046). Nullable: every
    # row written before that migration has none.
    expiration_ledger = Column(JSONB, nullable=True)

    __table_args__ = (
        Index("idx_options_snapshots_symbol_time", "symbol", "fetched_at"),
        _SCHEMA,
    )


class OptionsStrikeDataModel(Base):
    """Per-strike options GEX data (from ``options/models.py``).

    Hypertable keyed on ``fetched_at`` (denormalized from the parent snapshot;
    the ETL backfills it). Composite primary key ``(id, fetched_at)`` so the
    partitioning column participates; ``snapshot_id`` keeps its FK to
    ``options_snapshots``.
    """

    __tablename__ = "options_strike_data"

    id = Column(BigInteger, Identity(), nullable=False)
    fetched_at = Column(DateTime(timezone=True), nullable=False)
    snapshot_id = Column(
        BigInteger,
        ForeignKey("booksmart_data.options_snapshots.id", ondelete="CASCADE"),
        nullable=False,
    )
    strike = Column(Float, nullable=False)
    expiration = Column(Text, nullable=False)
    option_type = Column(Text, nullable=False)
    bid = Column(Float, nullable=True)
    ask = Column(Float, nullable=True)
    volume = Column(Integer, nullable=True)
    open_interest = Column(Integer, nullable=True)
    delta = Column(Float, nullable=True)
    gamma = Column(Float, nullable=True)
    iv = Column(Float, nullable=True)
    gex_oi = Column(Float, nullable=True)
    gex_vol = Column(Float, nullable=True)
    oi_change_1d = Column(Float, nullable=True)
    vol_change_20m = Column(Float, nullable=True)

    __table_args__ = (
        PrimaryKeyConstraint("id", "fetched_at"),
        Index("idx_options_strike_data_snapshot", "snapshot_id"),
        _SCHEMA,
    )


# ── New event tables (normative spec = sprint plan §DDL) ────────────────────


class SignalEventModel(Base):
    """Signal-lifecycle transition events (CONFIRMATION/INVALIDATION/...)."""

    __tablename__ = "signal_events"

    id = Column(BigInteger, Identity(always=True), primary_key=True)
    ts = Column(DateTime(timezone=True), nullable=False)
    signal_id = Column(Text, nullable=False)
    update_type = Column(Text, nullable=False)
    target_index = Column(Integer, nullable=True)
    instrument = Column(Text, nullable=True)
    signal_type = Column(Text, nullable=True)
    confidence = Column(Text, nullable=True)  # HIGH/MEDIUM/LOW tier string (SignalUpdated.confidence)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (
        Index("ix_bd_sigev_signal", "signal_id"),
        Index("ix_bd_sigev_ts", "ts"),
        _SCHEMA,
    )


class BdRegimeTransitionModel(Base):
    """Confirmed regime-label transitions (Plan 2 §1.8) — the regime history.

    One row per confirmed detector transition; ``advisory_sent`` records the
    single combined handler's send decision. Event ``direction``/``message``
    are intentionally not columns (direction is reconstructible from
    ``new_label``).

    ``held_minutes`` is NOT reconstructible the same way, which is why it is a
    column: the detector's cooldown suppresses re-publications while still
    advancing the confirmed label, so two consecutive rows for an (axis, window)
    need not be consecutive labels and differencing their ``created_at`` would
    silently span the muted changes between them. NULL where the previous label
    was seeded at boot or after a NO-READ gap — its start is genuinely unknown —
    and NULL on every row written before migration 0027, for which no backfill
    is possible for exactly that reason.
    """

    __tablename__ = "regime_transitions"

    id = Column(BigInteger, Identity(always=True), primary_key=True)
    created_at = Column(DateTime(timezone=True), nullable=False)
    instrument = Column(Text, nullable=False)
    axis = Column(Text, nullable=False)
    window = Column(Text, nullable=False)
    previous_label = Column(Text, nullable=False)
    new_label = Column(Text, nullable=False)
    kind = Column(Text, nullable=False)  # ONSET|REVERSAL|ESCALATION|FADE|FLAP_RESOLVE|VOL_SHIFT
    magnitude = Column(Float, nullable=True)
    vol_regime = Column(Text, nullable=True)
    window_fill_pct = Column(Float, nullable=True)
    confirmed_minutes = Column(Integer, nullable=False)
    held_minutes = Column(Float, nullable=True)
    grade = Column(Text, nullable=True)
    conjunction_json = Column(Text, nullable=True)
    advisory_sent = Column(Boolean, nullable=False, default=False)

    __table_args__ = (
        Index("ix_bd_regtrans_created_at", "created_at"),
        Index("ix_bd_regtrans_kind", "kind"),
        _SCHEMA,
    )


class OiDailyModel(Base):
    """EOD open-interest baseline for real oi_change_1d / oi_shift_score."""

    __tablename__ = "oi_daily"

    id = Column(BigInteger, Identity(always=True), primary_key=True)
    symbol = Column(Text, nullable=False)
    underlying = Column(Text, nullable=True)
    strike = Column(Numeric, nullable=False)
    option_type = Column(Text, nullable=False)
    expiration = Column(DateTime(timezone=True), nullable=False)
    observation_date = Column(Date, nullable=False)
    open_interest = Column(BigInteger, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (
        UniqueConstraint("symbol", "observation_date"),
        Index("ix_bd_oidaily_obs", "observation_date"),
        _SCHEMA,
    )


class FlowAbsorptionEventModel(Base):
    """Flow-absorption follow-through events."""

    __tablename__ = "flow_absorption_events"

    id = Column(BigInteger, Identity(always=True), primary_key=True)
    ts = Column(DateTime(timezone=True), nullable=False)
    instrument = Column(Text, nullable=False)
    detection_method = Column(Text, nullable=True)
    timeframe = Column(Text, nullable=True)
    window_seconds = Column(DOUBLE_PRECISION, nullable=True)
    side = Column(Text, nullable=True)
    returns_points = Column(DOUBLE_PRECISION, nullable=True)
    directional_return_points = Column(DOUBLE_PRECISION, nullable=True)
    returns_floor_points = Column(DOUBLE_PRECISION, nullable=True)
    delta = Column(DOUBLE_PRECISION, nullable=True)
    delta_threshold = Column(DOUBLE_PRECISION, nullable=True)
    ft_volume_total = Column(DOUBLE_PRECISION, nullable=True)
    originating_trade_id = Column(Text, nullable=True)
    signal_horizon = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (
        Index("ix_bd_fae_ts", "ts"),
        _SCHEMA,
    )


class UoaAlertModel(Base):
    """Emitted unusual-options-activity alerts."""

    __tablename__ = "uoa_alerts"

    id = Column(BigInteger, Identity(always=True), primary_key=True)
    ts = Column(DateTime(timezone=True), nullable=False)
    symbol = Column(Text, nullable=False)
    underlying = Column(Text, nullable=True)
    signal_type = Column(Text, nullable=False)
    severity = Column(Text, nullable=False)
    headline = Column(Text, nullable=True)
    details = Column(Text, nullable=True)
    directional_bias = Column(Text, nullable=True)
    conviction_weight = Column(DOUBLE_PRECISION, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())

    __table_args__ = (
        Index("ix_bd_uoaal_ts_sym", "ts", "symbol"),
        _SCHEMA,
    )


class IngestLossEventModel(Base):
    """Recorded ingest-loss events (overflow / flush_failure)."""

    __tablename__ = "ingest_loss_events"

    id = Column(BigInteger, Identity(always=True), primary_key=True)
    ts = Column(DateTime(timezone=True), nullable=False)
    data_type = Column(Text, nullable=False)
    instrument = Column(Text, nullable=True)
    kind = Column(Text, nullable=False)
    rows_lost = Column(Integer, nullable=False)
    first_ts = Column(DateTime(timezone=True), nullable=True)
    last_ts = Column(DateTime(timezone=True), nullable=True)
    details = Column(JSONB, nullable=True)

    __table_args__ = (
        Index("ix_bd_ile_ts", "ts"),
        _SCHEMA,
    )


class NewsItemModel(Base):
    """DB-backed news/econ store (WP5 / migration 0020; operator news ownership).

    Every fetching instance upserts items by ``natural_key`` (the UNIQUE dedup
    anchor) ``ON CONFLICT DO NOTHING`` — the insert outcome drives insert-wins
    broadcast arbitration (plan decision 14). ``news: "off"`` instances (NQ) read
    the store through the calendar-consumer reader in ``booksmart.news.store``
    instead of fetching. ``kind`` is ``econ_event | holiday | headline``. Tiny
    rows — no prune target (decision 16).
    """

    __tablename__ = "news_items"

    id = Column(BigInteger, Identity(always=True), primary_key=True)
    kind = Column(Text, nullable=False)
    natural_key = Column(Text, nullable=False)
    event_time = Column(DateTime(timezone=True), nullable=True)
    title = Column(Text, nullable=False)
    impact = Column(Text, nullable=True)
    country = Column(Text, nullable=True)
    forecast = Column(Text, nullable=True)
    previous = Column(Text, nullable=True)
    actual = Column(Text, nullable=True)
    source = Column(Text, nullable=False)
    first_seen_by = Column(Text, nullable=True)
    fetched_at = Column(DateTime(timezone=True), nullable=False)
    payload = Column(JSONB, nullable=True)

    __table_args__ = (
        UniqueConstraint("natural_key", name="uq_news_items_natural_key"),
        Index("ix_news_items_kind_event_time", "kind", "event_time"),
        Index("ix_news_items_fetched_at", "fetched_at"),
        _SCHEMA,
    )


class UserSettingModel(Base):
    """Server-persisted single-user settings blob store (frontend v2 §4.6).

    One JSONB value per key; the v2 client stores its whole UI blob under
    ``"ui.v1"``. Written via the WS ``set_settings`` action (upsert, 64 KiB
    per-value cap enforced at the API layer).
    """

    __tablename__ = "user_settings"

    key = Column(Text, primary_key=True)
    value = Column(JSONB, nullable=False)
    updated_at = Column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    __table_args__ = (_SCHEMA,)


class OutlookRunModel(Base):
    """One run of the outlook for a product and a frame, answered or not."""

    __tablename__ = "outlook_runs"

    id = Column(BigInteger, Identity(), primary_key=True)
    instrument = Column(Text, nullable=False)
    contract = Column(Text, nullable=True)
    generated_at = Column(DateTime(timezone=True), nullable=False)
    as_of = Column(DateTime(timezone=True), nullable=False)
    frame = Column(Text, nullable=False)
    close_at = Column(DateTime(timezone=True), nullable=True)
    trigger = Column(Text, nullable=False)
    status = Column(Text, nullable=False)
    permission = Column(Text, nullable=True)
    confidence = Column(Text, nullable=True)
    answer = Column(JSONB(none_as_null=True), nullable=True)
    facts = Column(JSONB(none_as_null=True), nullable=True)
    model = Column(Text, nullable=True)
    attempts = Column(JSONB(none_as_null=True), nullable=True)
    error = Column(Text, nullable=True)

    __table_args__ = (_SCHEMA,)

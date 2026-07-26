"""booksmart_data schema: retire SQLite app-state onto Postgres.

Revision ID: 0014
Revises: 0013
Create Date: 2026-07-03

Creates the ``booksmart_data`` schema and its 17 tables: the app-state tables
migrated off the former SQLite ``options.db`` (signals, staging_signals,
signal_attempts, staging_signal_attempts, staging_specialist_findings,
staging_fusion_panels, staging_market_briefs, market_briefs, brief_failures,
level_reactions, options_snapshots, options_strike_data) plus the new event
tables (signal_events, oi_daily, flow_absorption_events, uoa_alerts,
ingest_loss_events). ``options_strike_data`` is promoted to a TimescaleDB
hypertable keyed on ``fetched_at``. Column truth = the SQLAlchemy models in
``booksmart.core.booksmart_data_models`` (spec: sprint plan §DDL). Additive;
the downgrade removes only what this migration created.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0014"
down_revision: Union[str, None] = "0013"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"

# Creation order (parents before children). Downgrade drops in reverse.
_TABLES: tuple[str, ...] = (
    "signals",
    "staging_signals",
    "signal_attempts",
    "staging_signal_attempts",
    "staging_specialist_findings",
    "staging_fusion_panels",
    "staging_market_briefs",
    "market_briefs",
    "brief_failures",
    "level_reactions",
    "options_snapshots",
    "options_strike_data",
    "signal_events",
    "oi_daily",
    "flow_absorption_events",
    "uoa_alerts",
    "ingest_loss_events",
)


def upgrade() -> None:
    op.execute(f"CREATE SCHEMA IF NOT EXISTS {_SCHEMA}")

    # ── Migrated app-state tables ────────────────────────────────────────────
    op.create_table(
        "signals",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("instrument", sa.Text(), nullable=False),
        sa.Column("signal_type", sa.Text(), nullable=False),
        sa.Column("killzone", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Text(), nullable=True),
        sa.Column("trigger", sa.Text(), nullable=True),
        sa.Column("signal_code", sa.Text(), nullable=True),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        schema=_SCHEMA,
    )

    op.create_table(
        "staging_signals",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("instrument", sa.Text(), nullable=False),
        sa.Column("signal_type", sa.Text(), nullable=False),
        sa.Column("killzone", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Text(), nullable=True),
        sa.Column("trigger", sa.Text(), nullable=True),
        sa.Column("signal_code", sa.Text(), nullable=True),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("cycle_id", sa.Text(), nullable=True),
        sa.Column("panel_id", sa.Text(), nullable=True),
        sa.Column("signal_stream", sa.Text(), nullable=True),
        schema=_SCHEMA,
    )

    op.create_table(
        "signal_attempts",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("instrument", sa.Text(), nullable=False),
        sa.Column("killzone", sa.Text(), nullable=True),
        sa.Column("killzone_slot_number", sa.Integer(), nullable=True),
        sa.Column("outcome", sa.Text(), nullable=False),
        sa.Column("signal_id", sa.Text(), nullable=True),
        sa.Column("signal_type", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Text(), nullable=True),
        sa.Column("failed_gate", sa.Text(), nullable=True),
        sa.Column("bias_status", sa.Text(), nullable=True),
        sa.Column("bias_fired_trigger", sa.Text(), nullable=True),
        sa.Column("veto_reason", sa.Text(), nullable=True),
        sa.Column("error_class", sa.Text(), nullable=True),
        sa.Column("macro_provider", sa.Text(), nullable=True),
        sa.Column("macro_model", sa.Text(), nullable=True),
        sa.Column("micro_provider", sa.Text(), nullable=True),
        sa.Column("micro_model", sa.Text(), nullable=True),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        sa.Column("context_payload", sa.LargeBinary(), nullable=True),
        sa.Column("context_payload_size_bytes", sa.Integer(), nullable=True),
        sa.Column("trigger", sa.Text(), nullable=True),
        sa.Column("macro_brief_failed", sa.Boolean(), nullable=True),
        sa.Column("macro_brief_failure_reason", sa.Text(), nullable=True),
        sa.Column("suppressed_duplicate", sa.Boolean(), nullable=True),
        schema=_SCHEMA,
    )

    op.create_table(
        "staging_signal_attempts",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("instrument", sa.Text(), nullable=False),
        sa.Column("killzone", sa.Text(), nullable=True),
        sa.Column("killzone_slot_number", sa.Integer(), nullable=True),
        sa.Column("outcome", sa.Text(), nullable=False),
        sa.Column("signal_id", sa.Text(), nullable=True),
        sa.Column("signal_type", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Text(), nullable=True),
        sa.Column("failed_gate", sa.Text(), nullable=True),
        sa.Column("bias_status", sa.Text(), nullable=True),
        sa.Column("bias_fired_trigger", sa.Text(), nullable=True),
        sa.Column("veto_reason", sa.Text(), nullable=True),
        sa.Column("error_class", sa.Text(), nullable=True),
        sa.Column("macro_provider", sa.Text(), nullable=True),
        sa.Column("macro_model", sa.Text(), nullable=True),
        sa.Column("micro_provider", sa.Text(), nullable=True),
        sa.Column("micro_model", sa.Text(), nullable=True),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        sa.Column("context_payload", sa.LargeBinary(), nullable=True),
        sa.Column("context_payload_size_bytes", sa.Integer(), nullable=True),
        sa.Column("trigger", sa.Text(), nullable=True),
        sa.Column("macro_brief_failed", sa.Boolean(), nullable=True),
        sa.Column("macro_brief_failure_reason", sa.Text(), nullable=True),
        sa.Column("suppressed_duplicate", sa.Boolean(), nullable=True),
        sa.Column("cycle_id", sa.Text(), nullable=True),
        sa.Column("panel_id", sa.Text(), nullable=True),
        sa.Column("signal_stream", sa.Text(), nullable=True),
        schema=_SCHEMA,
    )

    op.create_table(
        "staging_specialist_findings",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("panel_id", sa.Text(), nullable=False),
        sa.Column("cycle_id", sa.Text(), nullable=True),
        sa.Column("specialist_key", sa.Text(), nullable=False),
        sa.Column("bias", sa.Text(), nullable=True),
        sa.Column("state", sa.Text(), nullable=True),
        sa.Column("trajectory", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=True),
        sa.Column("one_line", sa.Text(), nullable=True),
        sa.Column("report", sa.Text(), nullable=True),
        sa.Column("primary_level", sa.Float(), nullable=True),
        sa.Column("primary_level_role", sa.Text(), nullable=True),
        sa.Column("degraded", sa.Boolean(), nullable=True),
        sa.Column("failure_class", sa.Text(), nullable=True),
        sa.Column("retry_count", sa.Integer(), nullable=True),
        sa.Column("missing_cross_inputs", sa.Text(), nullable=True),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        sa.Column("provider", sa.Text(), nullable=True),
        sa.Column("model", sa.Text(), nullable=True),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("raw", postgresql.JSONB(), nullable=True),
        schema=_SCHEMA,
    )

    op.create_table(
        "staging_fusion_panels",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("panel_id", sa.Text(), nullable=False),
        sa.Column("cycle_id", sa.Text(), nullable=True),
        sa.Column("alignment_score", sa.Float(), nullable=True),
        sa.Column("dimensions_aligned", sa.Integer(), nullable=True),
        sa.Column("long_alignment_score", sa.Float(), nullable=True),
        sa.Column("short_alignment_score", sa.Float(), nullable=True),
        sa.Column("dominant_side", sa.Text(), nullable=True),
        sa.Column("shared_level_weight", sa.Float(), nullable=True),
        sa.Column("flow_vote", sa.Text(), nullable=True),
        sa.Column("cycle_mode", sa.Text(), nullable=True),
        sa.Column("cycle_complete", sa.Boolean(), nullable=True),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        schema=_SCHEMA,
    )

    op.create_table(
        "staging_market_briefs",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("panel_id", sa.Text(), nullable=True),
        sa.Column("cycle_id", sa.Text(), nullable=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("killzone", sa.Text(), nullable=True),
        sa.Column("session", sa.Text(), nullable=True),
        sa.Column("dimensions_aligned", sa.Integer(), nullable=True),
        sa.Column("code_dimensions_aligned", sa.Integer(), nullable=True),
        sa.Column("directive_ok", sa.Boolean(), nullable=True),
        sa.Column("directive_repaired", sa.Boolean(), nullable=True),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        schema=_SCHEMA,
    )

    op.create_table(
        "market_briefs",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("killzone", sa.Text(), nullable=True),
        sa.Column("session", sa.Text(), nullable=True),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("is_weekly", sa.Boolean(), nullable=True),
        sa.Column(
            "brief_type", sa.Text(), nullable=False, server_default=sa.text("'market'")
        ),
        schema=_SCHEMA,
    )

    op.create_table(
        "brief_failures",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("killzone", sa.Text(), nullable=True),
        sa.Column("failure_source", sa.Text(), nullable=False),
        sa.Column("trigger_source", sa.Text(), nullable=True),
        sa.Column("failure_reason", sa.Text(), nullable=False),
        sa.Column("error_class", sa.Text(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("provider_attempted", sa.Text(), nullable=True),
        sa.Column("chain_length", sa.Integer(), nullable=True),
        sa.Column("is_macro_stage", sa.Boolean(), nullable=False),
        schema=_SCHEMA,
    )

    op.create_table(
        "level_reactions",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("instrument", sa.Text(), nullable=False),
        sa.Column("killzone", sa.Text(), nullable=True),
        sa.Column("price", sa.Float(), nullable=False),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column("tier", sa.Text(), nullable=False),
        sa.Column("state", sa.Text(), nullable=False),
        sa.Column("scenario", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("block_size", sa.Integer(), nullable=False),
        sa.Column("block_age_s", sa.Float(), nullable=True),
        sa.Column("distance_ticks", sa.Integer(), nullable=False),
        sa.Column("evidence_json", postgresql.JSONB(), nullable=True),
        sa.Column("signal_id", sa.Integer(), nullable=True),
        sa.Column("source_tags", sa.Text(), nullable=True),
        sa.Column("horizon", sa.Text(), nullable=True),
        sa.Column("level_age_days", sa.Float(), nullable=True),
        schema=_SCHEMA,
    )

    op.create_table(
        "options_snapshots",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("symbol", sa.Text(), nullable=False),
        sa.Column("provider", sa.Text(), nullable=False),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("spot_price", sa.Float(), nullable=False),
        sa.Column("total_gex_oi", sa.Float(), nullable=False),
        sa.Column("total_gex_vol", sa.Float(), nullable=True),
        sa.Column("zero_gamma_strike", sa.Float(), nullable=True),
        sa.Column("call_wall_strike", sa.Float(), nullable=True),
        sa.Column("call_wall_gex", sa.Float(), nullable=True),
        sa.Column("put_wall_strike", sa.Float(), nullable=True),
        sa.Column("put_wall_gex", sa.Float(), nullable=True),
        sa.Column("pc_ratio", sa.Float(), nullable=True),
        sa.Column("top_5_gex", postgresql.JSONB(), nullable=True),
        sa.Column("bucket_metrics", postgresql.JSONB(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("total_gex_weighted", sa.Float(), nullable=True),
        sa.Column("gross_gex", sa.Float(), nullable=True),
        sa.Column("gex_basis", sa.Text(), nullable=True),
        sa.Column("oi_coverage", sa.Float(), nullable=True),
        sa.Column("spot_source", sa.Text(), nullable=True),
        schema=_SCHEMA,
    )

    op.create_table(
        "options_strike_data",
        sa.Column("id", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "snapshot_id",
            sa.BigInteger(),
            sa.ForeignKey("booksmart_data.options_snapshots.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("strike", sa.Float(), nullable=False),
        sa.Column("expiration", sa.Text(), nullable=False),
        sa.Column("option_type", sa.Text(), nullable=False),
        sa.Column("bid", sa.Float(), nullable=True),
        sa.Column("ask", sa.Float(), nullable=True),
        sa.Column("volume", sa.Integer(), nullable=True),
        sa.Column("open_interest", sa.Integer(), nullable=True),
        sa.Column("delta", sa.Float(), nullable=True),
        sa.Column("gamma", sa.Float(), nullable=True),
        sa.Column("iv", sa.Float(), nullable=True),
        sa.Column("gex_oi", sa.Float(), nullable=True),
        sa.Column("gex_vol", sa.Float(), nullable=True),
        sa.Column("oi_change_1d", sa.Float(), nullable=True),
        sa.Column("vol_change_20m", sa.Float(), nullable=True),
        sa.PrimaryKeyConstraint("id", "fetched_at"),
        schema=_SCHEMA,
    )

    # ── New event tables ─────────────────────────────────────────────────────
    op.create_table(
        "signal_events",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("signal_id", sa.Text(), nullable=False),
        sa.Column("update_type", sa.Text(), nullable=False),
        sa.Column("target_index", sa.Integer(), nullable=True),
        sa.Column("instrument", sa.Text(), nullable=True),
        sa.Column("signal_type", sa.Text(), nullable=True),
        sa.Column("confidence", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        schema=_SCHEMA,
    )

    op.create_table(
        "oi_daily",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("symbol", sa.Text(), nullable=False),
        sa.Column("underlying", sa.Text(), nullable=True),
        sa.Column("strike", sa.Numeric(), nullable=False),
        sa.Column("option_type", sa.Text(), nullable=False),
        sa.Column("expiration", sa.DateTime(timezone=True), nullable=False),
        sa.Column("observation_date", sa.Date(), nullable=False),
        sa.Column("open_interest", sa.BigInteger(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        sa.UniqueConstraint("symbol", "observation_date"),
        schema=_SCHEMA,
    )

    op.create_table(
        "flow_absorption_events",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("instrument", sa.Text(), nullable=False),
        sa.Column("detection_method", sa.Text(), nullable=True),
        sa.Column("timeframe", sa.Text(), nullable=True),
        sa.Column("window_seconds", postgresql.DOUBLE_PRECISION(), nullable=True),
        sa.Column("side", sa.Text(), nullable=True),
        sa.Column("returns_points", postgresql.DOUBLE_PRECISION(), nullable=True),
        sa.Column("directional_return_points", postgresql.DOUBLE_PRECISION(), nullable=True),
        sa.Column("returns_floor_points", postgresql.DOUBLE_PRECISION(), nullable=True),
        sa.Column("delta", postgresql.DOUBLE_PRECISION(), nullable=True),
        sa.Column("delta_threshold", postgresql.DOUBLE_PRECISION(), nullable=True),
        sa.Column("ft_volume_total", postgresql.DOUBLE_PRECISION(), nullable=True),
        sa.Column("originating_trade_id", sa.Text(), nullable=True),
        sa.Column("signal_horizon", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        schema=_SCHEMA,
    )

    op.create_table(
        "uoa_alerts",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("symbol", sa.Text(), nullable=False),
        sa.Column("underlying", sa.Text(), nullable=True),
        sa.Column("signal_type", sa.Text(), nullable=False),
        sa.Column("severity", sa.Text(), nullable=False),
        sa.Column("headline", sa.Text(), nullable=True),
        sa.Column("details", sa.Text(), nullable=True),
        sa.Column("directional_bias", sa.Text(), nullable=True),
        sa.Column("conviction_weight", postgresql.DOUBLE_PRECISION(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        schema=_SCHEMA,
    )

    op.create_table(
        "ingest_loss_events",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("data_type", sa.Text(), nullable=False),
        sa.Column("instrument", sa.Text(), nullable=True),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("rows_lost", sa.Integer(), nullable=False),
        sa.Column("first_ts", sa.DateTime(timezone=True), nullable=True),
        sa.Column("last_ts", sa.DateTime(timezone=True), nullable=True),
        sa.Column("details", postgresql.JSONB(), nullable=True),
        schema=_SCHEMA,
    )

    # ── Hypertable: options_strike_data keyed on fetched_at ──────────────────
    op.execute(
        "SELECT create_hypertable("
        "'booksmart_data.options_strike_data', 'fetched_at', "
        "chunk_time_interval => INTERVAL '7 days', "
        "migrate_data => true, "
        "if_not_exists => true"
        ");"
    )

    # ── Indexes ──────────────────────────────────────────────────────────────
    op.create_index(
        "ix_bd_signals_generated_at", "signals", ["generated_at"], schema=_SCHEMA
    )
    op.create_index(
        "ix_bd_signals_signal_code", "signals", ["signal_code"], schema=_SCHEMA
    )
    op.create_index(
        "ix_signal_attempts_created_at", "signal_attempts", ["created_at"], schema=_SCHEMA
    )
    op.create_index(
        "ix_signal_attempts_outcome", "signal_attempts", ["outcome"], schema=_SCHEMA
    )
    op.create_index(
        "ix_signal_attempts_failed_gate", "signal_attempts", ["failed_gate"], schema=_SCHEMA
    )
    op.create_index(
        "ix_signal_attempts_killzone", "signal_attempts", ["killzone"], schema=_SCHEMA
    )
    op.create_index(
        "ix_staging_signal_attempts_created_at",
        "staging_signal_attempts",
        ["created_at"],
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_staging_signal_attempts_outcome",
        "staging_signal_attempts",
        ["outcome"],
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_staging_signal_attempts_failed_gate",
        "staging_signal_attempts",
        ["failed_gate"],
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_staging_signal_attempts_killzone",
        "staging_signal_attempts",
        ["killzone"],
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_brief_failures_created_at", "brief_failures", ["created_at"], schema=_SCHEMA
    )
    op.create_index(
        "ix_brief_failures_killzone", "brief_failures", ["killzone"], schema=_SCHEMA
    )
    op.create_index(
        "ix_brief_failures_failure_source",
        "brief_failures",
        ["failure_source"],
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_level_reactions_created_at", "level_reactions", ["created_at"], schema=_SCHEMA
    )
    op.create_index(
        "ix_level_reactions_scenario", "level_reactions", ["scenario"], schema=_SCHEMA
    )
    op.create_index(
        "idx_options_snapshots_symbol_time",
        "options_snapshots",
        ["symbol", "fetched_at"],
        schema=_SCHEMA,
    )
    op.create_index(
        "idx_options_strike_data_snapshot",
        "options_strike_data",
        ["snapshot_id"],
        schema=_SCHEMA,
    )
    op.create_index("ix_bd_sigev_signal", "signal_events", ["signal_id"], schema=_SCHEMA)
    op.create_index("ix_bd_sigev_ts", "signal_events", ["ts"], schema=_SCHEMA)
    op.create_index(
        "ix_bd_oidaily_obs", "oi_daily", ["observation_date"], schema=_SCHEMA
    )
    op.create_index(
        "ix_bd_fae_ts", "flow_absorption_events", ["ts"], schema=_SCHEMA
    )
    op.create_index(
        "ix_bd_uoaal_ts_sym", "uoa_alerts", ["ts", "symbol"], schema=_SCHEMA
    )
    op.create_index("ix_bd_ile_ts", "ingest_loss_events", ["ts"], schema=_SCHEMA)


def downgrade() -> None:
    for table in reversed(_TABLES):
        op.drop_table(table, schema=_SCHEMA)

    # Drop the schema only if this migration left it empty of other objects.
    op.execute(
        """
        DO $$
        BEGIN
            IF NOT EXISTS (
                SELECT 1
                FROM pg_class c
                JOIN pg_namespace n ON n.oid = c.relnamespace
                WHERE n.nspname = 'booksmart_data'
            ) THEN
                EXECUTE 'DROP SCHEMA IF EXISTS booksmart_data CASCADE';
            END IF;
        END
        $$;
        """
    )

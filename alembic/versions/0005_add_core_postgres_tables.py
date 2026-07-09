"""Add core PostgreSQL tables.

Revision ID: 0005
Revises: 0004
Create Date: 2026-05-15

"""

from typing import Sequence, Union

from alembic import op

revision: str = "0005"
down_revision: Union[str, None] = "0004"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

CORE_TABLE_NAMES: tuple[str, ...] = (
    "absorption_events",
    "program_detections",
    "delta_metrics",
    "session_cvd",
    "liquidity_markers",
    "max_liquidity_levels",
    "liquidity_key_levels",
    "liquidity_dynamics",
    "liquidity_regimes",
    "absorption_at_levels",
    "signals",
    "signal_updates",
    "signal_outcomes",
    "rd_performance",
    "hedging_pressure",
)

CRITICAL_RUNTIME_TABLES: tuple[str, ...] = ("delta_metrics", "session_cvd")


def _execute(sql: str) -> None:
    op.execute(sql)


def upgrade() -> None:
    _execute(
        """
        CREATE TABLE IF NOT EXISTS absorption_events (
            id BIGSERIAL PRIMARY KEY,
            instrument TEXT NOT NULL,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            price_level NUMERIC(12, 4) NOT NULL,
            volume INTEGER NOT NULL,
            side TEXT NOT NULL,
            time_window_ms INTEGER NOT NULL,
            aggressor_trades INTEGER,
            first_trade_time TIMESTAMP WITH TIME ZONE,
            last_trade_time TIMESTAMP WITH TIME ZONE,
            detection_method TEXT NOT NULL,
            threshold_used INTEGER,
            price_impact NUMERIC(12, 4),
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_absorption_events_timestamp "
        "ON absorption_events (timestamp);"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS program_detections (
            id BIGSERIAL PRIMARY KEY,
            instrument TEXT NOT NULL,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            regime TEXT NOT NULL,
            confidence NUMERIC(4, 3) NOT NULL,
            method TEXT NOT NULL,
            cumulative_volume BIGINT,
            duration_seconds NUMERIC(8, 2),
            ofi_zscore NUMERIC(6, 3),
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_program_detections_timestamp "
        "ON program_detections (timestamp);"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS delta_metrics (
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            timeframe TEXT NOT NULL,
            delta BIGINT NOT NULL,
            buy_volume BIGINT NOT NULL,
            sell_volume BIGINT NOT NULL,
            imbalance NUMERIC(5, 4),
            delta_rate NUMERIC(10, 2),
            bias TEXT,
            trade_count INTEGER,
            PRIMARY KEY (timestamp, instrument, timeframe)
        );
        """
    )
    _execute(
        "SELECT create_hypertable("
        "'delta_metrics', 'timestamp', "
        "migrate_data := true, "
        "if_not_exists := true"
        ");"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS session_cvd (
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            session_cvd BIGINT NOT NULL,
            session_buy_volume BIGINT NOT NULL,
            session_sell_volume BIGINT NOT NULL,
            PRIMARY KEY (timestamp, instrument)
        );
        """
    )
    _execute(
        "SELECT create_hypertable("
        "'session_cvd', 'timestamp', "
        "migrate_data := true, "
        "if_not_exists := true"
        ");"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS liquidity_markers (
            id BIGSERIAL PRIMARY KEY,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            price_level NUMERIC(12, 4) NOT NULL,
            volume_delta INTEGER NOT NULL,
            event_type TEXT NOT NULL,
            side TEXT NOT NULL,
            bbo_distance_ticks INTEGER,
            liquidity_before INTEGER,
            liquidity_after INTEGER,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_liquidity_markers_timestamp "
        "ON liquidity_markers (timestamp);"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS max_liquidity_levels (
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            side TEXT NOT NULL,
            rank INTEGER NOT NULL,
            price_level NUMERIC(12, 4) NOT NULL,
            volume INTEGER NOT NULL,
            bbo_distance_ticks INTEGER,
            duration_seconds NUMERIC(8, 2),
            PRIMARY KEY (timestamp, instrument, side, rank)
        );
        """
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS liquidity_key_levels (
            id BIGSERIAL PRIMARY KEY,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            price_zone NUMERIC(12, 4) NOT NULL,
            zone_width_ticks INTEGER NOT NULL,
            avg_volume INTEGER NOT NULL,
            max_volume INTEGER,
            role TEXT NOT NULL,
            event_type TEXT NOT NULL,
            persistence_pct NUMERIC(4, 3),
            distance_ticks INTEGER,
            score NUMERIC(10, 2),
            trend TEXT,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_liquidity_key_levels_timestamp "
        "ON liquidity_key_levels (timestamp);"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS liquidity_dynamics (
            id BIGSERIAL PRIMARY KEY,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            event_type TEXT NOT NULL,
            price_level NUMERIC(12, 4) NOT NULL,
            side TEXT NOT NULL,
            volume_delta INTEGER,
            volume_before INTEGER,
            volume_after INTEGER,
            at_key_level BOOLEAN,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_liquidity_dynamics_timestamp "
        "ON liquidity_dynamics (timestamp);"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS liquidity_regimes (
            id BIGSERIAL PRIMARY KEY,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            regime TEXT NOT NULL,
            previous_regime TEXT,
            bid_imbalance_ratio NUMERIC(6, 4),
            near_imbalance_ratio NUMERIC(6, 4),
            confidence NUMERIC(4, 3),
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_liquidity_regimes_timestamp "
        "ON liquidity_regimes (timestamp);"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS absorption_at_levels (
            id BIGSERIAL PRIMARY KEY,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            price_level NUMERIC(12, 4) NOT NULL,
            absorption_volume INTEGER NOT NULL,
            liquidity_volume INTEGER NOT NULL,
            level_role TEXT NOT NULL,
            outcome TEXT NOT NULL,
            side TEXT NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_absorption_at_levels_timestamp "
        "ON absorption_at_levels (timestamp);"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS signals (
            id SERIAL PRIMARY KEY,
            instrument TEXT NOT NULL,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            killzone TEXT,
            signal_type TEXT NOT NULL,
            entry_price NUMERIC(12, 4),
            stop_loss NUMERIC(12, 4),
            targets JSONB,
            bias_reasoning TEXT,
            confirmation_data JSONB,
            ai_provider TEXT NOT NULL,
            ai_model TEXT NOT NULL,
            prompt_tokens INTEGER,
            completion_tokens INTEGER,
            status TEXT,
            invalidation_reason TEXT,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS signal_updates (
            id SERIAL PRIMARY KEY,
            signal_id INTEGER REFERENCES signals(id),
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            update_type TEXT NOT NULL,
            details TEXT,
            data JSONB,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS signal_outcomes (
            id SERIAL PRIMARY KEY,
            signal_id INTEGER UNIQUE REFERENCES signals(id),
            outcome TEXT NOT NULL,
            pnl_ticks NUMERIC(8, 2),
            exit_price NUMERIC(12, 4),
            exit_reason TEXT,
            duration_seconds INTEGER,
            context_snapshot JSONB,
            indicator_accuracy JSONB,
            hedging_pressure_aligned BOOLEAN,
            ai_review TEXT,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS rd_performance (
            date DATE NOT NULL,
            instrument TEXT NOT NULL,
            total_signals INTEGER,
            wins INTEGER,
            losses INTEGER,
            breakevens INTEGER,
            total_pnl_ticks NUMERIC(10, 2),
            avg_win_ticks NUMERIC(8, 2),
            avg_loss_ticks NUMERIC(8, 2),
            profit_factor NUMERIC(6, 3),
            best_killzone TEXT,
            worst_killzone TEXT,
            hedging_aligned_win_rate NUMERIC(5, 2),
            hedging_against_win_rate NUMERIC(5, 2),
            weekly_summary TEXT,
            PRIMARY KEY (date, instrument)
        );
        """
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS hedging_pressure (
            id SERIAL PRIMARY KEY,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            symbol TEXT NOT NULL,
            score NUMERIC(5, 4) NOT NULL,
            direction TEXT NOT NULL,
            regime TEXT NOT NULL,
            regime_intensity NUMERIC(4, 3),
            gex_regime_score NUMERIC(5, 4),
            wall_gravity NUMERIC(5, 4),
            zero_gamma_score NUMERIC(5, 4),
            pc_trend_score NUMERIC(5, 4),
            oi_shift_score NUMERIC(5, 4),
            call_wall_strike NUMERIC(10, 2),
            put_wall_strike NUMERIC(10, 2),
            narrative TEXT,
            snapshot_id INTEGER,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_hedging_pressure_timestamp "
        "ON hedging_pressure (timestamp);"
    )


def downgrade() -> None:
    for table_name in reversed(CORE_TABLE_NAMES):
        _execute(f"DROP TABLE IF EXISTS {table_name} CASCADE;")

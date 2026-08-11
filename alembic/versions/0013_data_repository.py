"""Master data repository: market-data + indicator-output store (Phase A).

Revision ID: 0013
Revises: 0012
Create Date: 2026-06-14

Creates the master historical repository tables (trades, bbo_quotes,
mbp_snapshots, options_trades, daily_bars), the coverage ledger
(data_coverage), and the indicator-output tables (large_trade_alerts,
large_trade_followthroughs, svi_alerts, uoa_events, clusterer_checkpoints,
uoa_adv_state). Promotes the high-rate tables to TimescaleDB hypertables with
compression + retention policies, retro-fits 3-day compression to the existing
hypertables, and schema-reconciles the dormant 0005 event tables by ADDing the
columns their event dataclasses have grown since 0005/0007.

See docs/archive/data-storage-sprint-plan.md sections 5.1 and 7. All additive; the
downgrade removes only what this migration created.
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0013"
down_revision: Union[str, None] = "0012"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


# ── Schema-reconciliation column additions (dormant 0005 tables) ─────────────
# Each tuple is (column_name, column_ddl). Downgrade drops them in reverse.
PROGRAM_DETECTION_NEW_COLUMNS: tuple[tuple[str, str], ...] = (
    ("previous_regime", "TEXT"),
    ("signal_horizon", "TEXT"),
    ("window_seconds", "NUMERIC(8, 2)"),
    ("sample_count", "INTEGER"),
    ("age_seconds", "NUMERIC(8, 2)"),
    ("window_fill_pct", "NUMERIC(5, 4)"),
    ("flow_concentration", "NUMERIC(6, 4)"),
    ("meta_order_top_share", "NUMERIC(6, 4)"),
)

LIQUIDITY_DYNAMICS_NEW_COLUMNS: tuple[tuple[str, str], ...] = (
    ("mbo_add_count", "INTEGER"),
    ("mbo_delete_count", "INTEGER"),
    ("mbo_modify_count", "INTEGER"),
    ("size_bucket", "TEXT"),
    ("signal_horizon", "TEXT"),
    ("window_seconds", "NUMERIC(8, 2)"),
    ("sample_count", "INTEGER"),
)

LIQUIDITY_KEY_LEVELS_NEW_COLUMNS: tuple[tuple[str, str], ...] = (
    ("bucket_start", "NUMERIC(12, 4)"),
    ("bucket_end", "NUMERIC(12, 4)"),
    ("signal_horizon", "TEXT"),
    ("window_seconds", "NUMERIC(8, 2)"),
    ("sample_count", "INTEGER"),
    ("snapshot_ts", "TIMESTAMP WITH TIME ZONE"),
)

LIQUIDITY_REGIMES_NEW_COLUMNS: tuple[tuple[str, str], ...] = (
    ("signal_horizon", "TEXT"),
    ("window_seconds", "NUMERIC(8, 2)"),
    ("sample_count", "INTEGER"),
    ("window_fill_pct", "NUMERIC(5, 4)"),
)

_RECONCILE: tuple[tuple[str, tuple[tuple[str, str], ...]], ...] = (
    ("program_detections", PROGRAM_DETECTION_NEW_COLUMNS),
    ("liquidity_dynamics", LIQUIDITY_DYNAMICS_NEW_COLUMNS),
    ("liquidity_key_levels", LIQUIDITY_KEY_LEVELS_NEW_COLUMNS),
    ("liquidity_regimes", LIQUIDITY_REGIMES_NEW_COLUMNS),
)

# New tables this migration creates (dropped in reverse on downgrade).
_NEW_TABLES: tuple[str, ...] = (
    "trades",
    "bbo_quotes",
    "mbp_snapshots",
    "options_trades",
    "daily_bars",
    "data_coverage",
    "large_trade_alerts",
    "large_trade_followthroughs",
    "svi_alerts",
    "uoa_events",
    "clusterer_checkpoints",
    "uoa_adv_state",
)

# Existing hypertables that gain 3-day compression (no retention).
_RETROFIT_COMPRESSION: tuple[tuple[str, str], ...] = (
    ("minute_bars", "instrument"),
    ("delta_metrics", "instrument, timeframe"),
    ("session_cvd", "instrument"),
    ("svi_metrics", "instrument"),
)


def _execute(sql: str) -> None:
    op.execute(sql)


def _make_hypertable(table: str, time_column: str, chunk: str) -> None:
    _execute(
        f"SELECT create_hypertable("
        f"'{table}', '{time_column}', "
        f"chunk_time_interval => INTERVAL '{chunk}', "
        f"migrate_data => true, "
        f"if_not_exists => true"
        f");"
    )


def _enable_compression(table: str, segmentby: str, compress_after: str) -> None:
    _execute(
        f"ALTER TABLE {table} SET ("
        f"timescaledb.compress, "
        f"timescaledb.compress_segmentby = '{segmentby}'"
        f");"
    )
    _execute(
        f"SELECT add_compression_policy('{table}', INTERVAL '{compress_after}');"
    )


def _add_retention(table: str, retention: str) -> None:
    _execute(f"SELECT add_retention_policy('{table}', INTERVAL '{retention}');")


def upgrade() -> None:
    # ── Master historical repository ─────────────────────────────────────────
    _execute(
        """
        CREATE TABLE IF NOT EXISTS trades (
            ts TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            price DOUBLE PRECISION NOT NULL,
            volume INTEGER NOT NULL,
            side SMALLINT NOT NULL,
            aggressor_raw SMALLINT,
            trade_id TEXT NOT NULL,
            source TEXT NOT NULL,
            PRIMARY KEY (ts, instrument, trade_id)
        );
        """
    )
    _make_hypertable("trades", "ts", "1 day")
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_trades_instrument_ts "
        "ON trades (instrument, ts DESC);"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS bbo_quotes (
            ts TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            bid DOUBLE PRECISION,
            ask DOUBLE PRECISION,
            bid_size INTEGER,
            ask_size INTEGER,
            PRIMARY KEY (ts, instrument)
        );
        """
    )
    _make_hypertable("bbo_quotes", "ts", "1 day")
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_bbo_quotes_instrument_ts "
        "ON bbo_quotes (instrument, ts DESC);"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS mbp_snapshots (
            ts TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            bids JSONB,
            asks JSONB,
            update_type SMALLINT,
            PRIMARY KEY (ts, instrument)
        );
        """
    )
    _make_hypertable("mbp_snapshots", "ts", "1 day")

    _execute(
        """
        CREATE TABLE IF NOT EXISTS options_trades (
            ts TIMESTAMP WITH TIME ZONE NOT NULL,
            symbol TEXT NOT NULL,
            underlying TEXT,
            exchange TEXT,
            price DOUBLE PRECISION NOT NULL,
            volume INTEGER NOT NULL,
            aggressor SMALLINT,
            trade_id TEXT NOT NULL,
            PRIMARY KEY (ts, symbol, trade_id)
        );
        """
    )
    _make_hypertable("options_trades", "ts", "1 day")
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_options_trades_underlying_ts "
        "ON options_trades (underlying, ts DESC);"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS daily_bars (
            trade_date DATE NOT NULL,
            instrument TEXT NOT NULL,
            open DOUBLE PRECISION,
            high DOUBLE PRECISION,
            low DOUBLE PRECISION,
            close DOUBLE PRECISION,
            settlement_price DOUBLE PRECISION,
            volume BIGINT,
            num_trades BIGINT,
            bid_volume BIGINT,
            ask_volume BIGINT,
            source TEXT,
            PRIMARY KEY (trade_date, instrument)
        );
        """
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS data_coverage (
            id BIGSERIAL PRIMARY KEY,
            data_type TEXT NOT NULL,
            instrument TEXT NOT NULL,
            start_ts TIMESTAMP WITH TIME ZONE NOT NULL,
            end_ts TIMESTAMP WITH TIME ZONE NOT NULL,
            source TEXT NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE,
            updated_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_data_coverage_lookup "
        "ON data_coverage (data_type, instrument, start_ts);"
    )

    # ── Indicator-output tables ──────────────────────────────────────────────
    _execute(
        """
        CREATE TABLE IF NOT EXISTS large_trade_alerts (
            ts TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            threshold_contracts INTEGER,
            trade_volume INTEGER,
            side TEXT,
            price NUMERIC(12, 4),
            trade_id TEXT NOT NULL,
            PRIMARY KEY (ts, instrument, trade_id)
        );
        """
    )
    _make_hypertable("large_trade_alerts", "ts", "7 days")

    _execute(
        """
        CREATE TABLE IF NOT EXISTS large_trade_followthroughs (
            triggered_at TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            side TEXT,
            stage TEXT NOT NULL,
            window_start TIMESTAMP WITH TIME ZONE,
            window_end TIMESTAMP WITH TIME ZONE,
            threshold INTEGER,
            volume_total BIGINT,
            opposite_volume_total BIGINT,
            net_volume BIGINT,
            contributing_trades INTEGER,
            originating_trade_id TEXT NOT NULL,
            PRIMARY KEY (triggered_at, instrument, originating_trade_id, stage)
        );
        """
    )
    _make_hypertable("large_trade_followthroughs", "triggered_at", "7 days")

    _execute(
        """
        CREATE TABLE IF NOT EXISTS svi_alerts (
            ts TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            flow_regime TEXT,
            previous_regime TEXT,
            signed_pressure_short NUMERIC(6, 5),
            persistence_lag1 NUMERIC(6, 5),
            message TEXT,
            PRIMARY KEY (ts, instrument)
        );
        """
    )
    _make_hypertable("svi_alerts", "ts", "7 days")

    _execute(
        """
        CREATE TABLE IF NOT EXISTS uoa_events (
            ts TIMESTAMP WITH TIME ZONE NOT NULL,
            symbol TEXT NOT NULL,
            underlying TEXT,
            strike NUMERIC(10, 2),
            expiry TIMESTAMP WITH TIME ZONE,
            option_type TEXT,
            signal_type TEXT NOT NULL,
            severity TEXT,
            volume INTEGER,
            open_interest INTEGER,
            volume_oi_ratio NUMERIC(12, 4),
            volume_vs_adv NUMERIC(12, 4),
            delta NUMERIC(6, 4),
            premium NUMERIC(16, 2),
            trade_side TEXT,
            dte INTEGER,
            moneyness TEXT,
            PRIMARY KEY (ts, symbol, signal_type)
        );
        """
    )
    _make_hypertable("uoa_events", "ts", "7 days")
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_uoa_events_underlying_ts "
        "ON uoa_events (underlying, ts DESC);"
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS clusterer_checkpoints (
            ts TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            checkpoints JSONB,
            PRIMARY KEY (ts, instrument)
        );
        """
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS uoa_adv_state (
            symbol TEXT NOT NULL,
            trade_date DATE NOT NULL,
            session_volume BIGINT,
            session_premium DOUBLE PRECISION,
            PRIMARY KEY (symbol, trade_date)
        );
        """
    )

    # ── Compression + retention on new hypertables (section 7) ───────────────
    _enable_compression("trades", "instrument", "3 days")
    _add_retention("trades", "730 days")

    _enable_compression("bbo_quotes", "instrument", "3 days")
    _add_retention("bbo_quotes", "90 days")

    _enable_compression("mbp_snapshots", "instrument", "3 days")
    _add_retention("mbp_snapshots", "90 days")

    _enable_compression("options_trades", "underlying", "3 days")
    _add_retention("options_trades", "730 days")

    _enable_compression("large_trade_alerts", "instrument", "7 days")
    _add_retention("large_trade_alerts", "365 days")

    _enable_compression("large_trade_followthroughs", "instrument", "7 days")
    _add_retention("large_trade_followthroughs", "365 days")

    _enable_compression("svi_alerts", "instrument", "7 days")
    _add_retention("svi_alerts", "365 days")

    _enable_compression("uoa_events", "underlying", "7 days")
    _add_retention("uoa_events", "365 days")

    # ── Retro-fit 3-day compression to existing hypertables (no retention) ───
    for table, segmentby in _RETROFIT_COMPRESSION:
        _enable_compression(table, segmentby, "3 days")

    # ── Schema-reconcile dormant 0005 event tables (ADD nullable only) ───────
    for table, columns in _RECONCILE:
        clauses = ",\n            ".join(
            f"ADD COLUMN IF NOT EXISTS {name} {ddl}" for name, ddl in columns
        )
        _execute(f"ALTER TABLE {table}\n            {clauses};")


def downgrade() -> None:
    # Reverse schema reconciliation.
    for table, columns in reversed(_RECONCILE):
        for name, _ddl in reversed(columns):
            _execute(f"ALTER TABLE {table} DROP COLUMN IF EXISTS {name};")

    # Remove retro-fitted compression from existing hypertables.
    for table, _segmentby in reversed(_RETROFIT_COMPRESSION):
        _execute(f"SELECT remove_compression_policy('{table}', if_exists => true);")
        _execute(f"ALTER TABLE {table} SET (timescaledb.compress = false);")

    # Drop new tables (their compression/retention policies drop with them).
    for table in reversed(_NEW_TABLES):
        _execute(f"DROP TABLE IF EXISTS {table} CASCADE;")

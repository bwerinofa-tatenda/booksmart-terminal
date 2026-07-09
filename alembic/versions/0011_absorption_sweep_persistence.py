"""Absorption redesign columns + sweep_events table.

Revision ID: 0011
Revises: 0010
Create Date: 2026-06-06

"""

from typing import Sequence, Union

from alembic import op

revision: str = "0011"
down_revision: Union[str, None] = "0010"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

ABSORPTION_NEW_COLUMNS: tuple[str, ...] = (
    "volume_delta_ratio",
    "signal_horizon",
    "window_seconds",
    "sample_count",
    "age_seconds",
    "window_fill_pct",
    "measurement_windows_minutes",
    "outcome",
    "displacement_ticks",
    "refill_ratio",
    "one_sided",
    "confirmation_window_s",
    "aggressor_side",
    "absorbing_side",
    "peak_displacement_ticks",
)


def _execute(sql: str) -> None:
    op.execute(sql)


def upgrade() -> None:
    _execute(
        """
        ALTER TABLE absorption_events
            ADD COLUMN IF NOT EXISTS volume_delta_ratio NUMERIC(6, 4),
            ADD COLUMN IF NOT EXISTS signal_horizon TEXT,
            ADD COLUMN IF NOT EXISTS window_seconds NUMERIC(8, 2),
            ADD COLUMN IF NOT EXISTS sample_count INTEGER,
            ADD COLUMN IF NOT EXISTS age_seconds NUMERIC(8, 2),
            ADD COLUMN IF NOT EXISTS window_fill_pct NUMERIC(5, 4),
            ADD COLUMN IF NOT EXISTS measurement_windows_minutes JSONB,
            ADD COLUMN IF NOT EXISTS outcome TEXT,
            ADD COLUMN IF NOT EXISTS displacement_ticks NUMERIC(8, 2),
            ADD COLUMN IF NOT EXISTS refill_ratio NUMERIC(8, 4),
            ADD COLUMN IF NOT EXISTS one_sided BOOLEAN,
            ADD COLUMN IF NOT EXISTS confirmation_window_s NUMERIC(8, 2),
            ADD COLUMN IF NOT EXISTS aggressor_side TEXT,
            ADD COLUMN IF NOT EXISTS absorbing_side TEXT,
            ADD COLUMN IF NOT EXISTS peak_displacement_ticks NUMERIC(8, 2);
        """
    )

    _execute(
        """
        CREATE TABLE IF NOT EXISTS sweep_events (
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
            price_impact NUMERIC(12, 4),
            volume_delta_ratio NUMERIC(6, 4),
            displacement_ticks NUMERIC(8, 2),
            outcome TEXT,
            one_sided BOOLEAN,
            confirmation_window_s NUMERIC(8, 2),
            threshold_used INTEGER,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_sweep_events_timestamp "
        "ON sweep_events (timestamp);"
    )


def downgrade() -> None:
    _execute("DROP TABLE IF EXISTS sweep_events CASCADE;")
    for column_name in reversed(ABSORPTION_NEW_COLUMNS):
        _execute(f"ALTER TABLE absorption_events DROP COLUMN IF EXISTS {column_name};")

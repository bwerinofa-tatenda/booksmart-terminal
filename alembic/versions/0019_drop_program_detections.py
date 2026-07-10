"""Drop program_detections table (buy/sell program indicator removed).

Revision ID: 0019
Revises: 0018
Create Date: 2026-07-10

The buy/sell program detection indicator was removed. This drops the
``program_detections`` table (and its timestamp index), created in 0005 and
schema-reconciled with additional columns in 0013. Downgrade recreates the
table with the exact post-0013 schema; the dropped data is NOT restored.
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0019"
down_revision: Union[str, None] = "0018"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_program_detections_timestamp;")
    op.execute("DROP TABLE IF EXISTS program_detections;")


def downgrade() -> None:
    op.execute(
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
            created_at TIMESTAMP WITH TIME ZONE,
            previous_regime TEXT,
            signal_horizon TEXT,
            window_seconds NUMERIC(8, 2),
            sample_count INTEGER,
            age_seconds NUMERIC(8, 2),
            window_fill_pct NUMERIC(5, 4),
            flow_concentration NUMERIC(6, 4),
            meta_order_top_share NUMERIC(6, 4)
        );
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_program_detections_timestamp "
        "ON program_detections (timestamp);"
    )

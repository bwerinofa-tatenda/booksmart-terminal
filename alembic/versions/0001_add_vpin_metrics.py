"""Add VPIN metrics table.

Revision ID: 0001
Revises:
Create Date: 2026-03-21

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "vpin_metrics",
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("instrument", sa.Text(), nullable=False),
        sa.Column("vpin", sa.Numeric(5, 4), nullable=False),
        sa.Column("bucket_imbalance", sa.Numeric(5, 4), nullable=False),
        sa.Column("bucket_direction", sa.Text(), nullable=False),
        sa.Column("bucket_buy_volume", sa.Integer(), nullable=False),
        sa.Column("bucket_sell_volume", sa.Integer(), nullable=False),
        sa.Column("bucket_duration_seconds", sa.Numeric(8, 2), nullable=True),
        sa.Column("alert_level", sa.Text(), nullable=True),
        sa.Column("buckets_completed", sa.Integer(), nullable=True),
        sa.PrimaryKeyConstraint("timestamp", "instrument"),
    )

    # Promote to a TimescaleDB hypertable (no-op if not using TimescaleDB)
    op.execute(
        "SELECT create_hypertable("
        "'vpin_metrics', 'timestamp', "
        "migrate_data := true, "
        "if_not_exists := true"
        ");"
    )


def downgrade() -> None:
    op.drop_table("vpin_metrics")

"""Replace VPIN metrics with SVI metrics.

Revision ID: 0004
Revises: 0003
Create Date: 2026-05-11

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0004"
down_revision: Union[str, None] = "0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_table("vpin_metrics")

    op.create_table(
        "svi_metrics",
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("instrument", sa.Text(), nullable=False),
        sa.Column("bucket_volume", sa.Integer(), nullable=False),
        sa.Column("buckets_completed", sa.Integer(), nullable=False),
        sa.Column("bucket_duration_seconds", sa.Numeric(8, 2), nullable=False),
        sa.Column("signed_imbalance", sa.Numeric(6, 5), nullable=False),
        sa.Column("signed_pressure_short", sa.Numeric(6, 5), nullable=False),
        sa.Column("signed_pressure_long", sa.Numeric(6, 5), nullable=False),
        sa.Column("signed_pressure_ema", sa.Numeric(6, 5), nullable=True),
        sa.Column("cum_signed_volume", sa.BigInteger(), nullable=False),
        sa.Column("persistence_lag1", sa.Numeric(6, 5), nullable=False),
        sa.Column("persistence_lag_k", JSONB(), nullable=False),
        sa.Column("run_length", sa.Integer(), nullable=False),
        sa.Column("sign_flip_rate", sa.Numeric(5, 4), nullable=False),
        sa.Column("imbalance_dispersion", sa.Numeric(6, 5), nullable=False),
        sa.Column("lead_corr_k", sa.Numeric(6, 5), nullable=False),
        sa.Column("pressure_price_divergence", sa.Boolean(), nullable=False),
        sa.Column("flow_regime", sa.Text(), nullable=False),
        sa.PrimaryKeyConstraint("timestamp", "instrument"),
    )

    op.execute(
        "SELECT create_hypertable("
        "'svi_metrics', 'timestamp', "
        "if_not_exists := true"
        ");"
    )


def downgrade() -> None:
    op.drop_table("svi_metrics")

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

    op.execute(
        "SELECT create_hypertable("
        "'vpin_metrics', 'timestamp', "
        "migrate_data := true, "
        "if_not_exists := true"
        ");"
    )

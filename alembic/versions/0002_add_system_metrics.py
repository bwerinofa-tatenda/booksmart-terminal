"""Add system_metrics hypertable.

Revision ID: 0002
Revises: 0001
Create Date: 2026-04-05

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "system_metrics",
        sa.Column("time", sa.DateTime(timezone=True), nullable=False),
        sa.Column("component", sa.Text(), nullable=False),
        sa.Column("metric_name", sa.Text(), nullable=False),
        sa.Column("value", sa.Numeric(14, 4), nullable=False),
        sa.Column("labels", JSONB(), server_default="{}"),
        sa.PrimaryKeyConstraint("time", "component", "metric_name"),
    )

    # Promote to TimescaleDB hypertable
    op.execute(
        "SELECT create_hypertable("
        "'system_metrics', 'time', "
        "migrate_data := true, "
        "if_not_exists := true"
        ");"
    )

    # Enable compression on the hypertable first, then add the policy
    op.execute(
        "ALTER TABLE system_metrics SET ("
        "timescaledb.compress, "
        "timescaledb.compress_segmentby = 'component, metric_name'"
        ");"
    )
    op.execute(
        "SELECT add_compression_policy("
        "'system_metrics', INTERVAL '1 day'"
        ");"
    )

    # Drop chunks older than 90 days
    op.execute(
        "SELECT add_retention_policy("
        "'system_metrics', INTERVAL '90 days'"
        ");"
    )


def downgrade() -> None:
    # Policies are dropped automatically when the table is dropped
    op.drop_table("system_metrics")

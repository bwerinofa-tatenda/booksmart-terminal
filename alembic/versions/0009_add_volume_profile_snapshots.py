"""Add volume_profile_snapshots table.

Revision ID: 0009
Revises: 0008
Create Date: 2026-06-03

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0009"
down_revision: Union[str, None] = "0008"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "volume_profile_snapshots",
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("instrument", sa.Text(), nullable=False),
        sa.Column("poc_price", sa.Numeric(12, 4)),
        sa.Column("value_area_high", sa.Numeric(12, 4)),
        sa.Column("value_area_low", sa.Numeric(12, 4)),
        sa.Column("session_high", sa.Numeric(12, 4)),
        sa.Column("session_low", sa.Numeric(12, 4)),
        sa.Column("total_volume", sa.BigInteger()),
        sa.Column("price_buckets", JSONB()),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.PrimaryKeyConstraint("date", "instrument"),
    )
    op.execute(
        "CREATE INDEX ix_volume_profile_snapshots_lookup "
        "ON volume_profile_snapshots "
        "(instrument, date DESC);"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_volume_profile_snapshots_lookup;")
    op.drop_table("volume_profile_snapshots")

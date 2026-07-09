"""Widen svi_metrics PK to include buckets_completed.

Multi-overflow trades can close several SVI buckets at the same exchange
timestamp, causing a PK collision on (timestamp, instrument).  Adding
buckets_completed to the key disambiguates these rows.

Revision ID: 0008
Revises: 0007
Create Date: 2026-05-27

"""

from typing import Sequence, Union

from alembic import op

revision: str = "0008"
down_revision: Union[str, None] = "0007"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.drop_constraint("svi_metrics_pkey", "svi_metrics", type_="primary")
    op.create_primary_key(
        "svi_metrics_pkey",
        "svi_metrics",
        ["timestamp", "instrument", "buckets_completed"],
    )


def downgrade() -> None:
    op.drop_constraint("svi_metrics_pkey", "svi_metrics", type_="primary")
    op.create_primary_key(
        "svi_metrics_pkey",
        "svi_metrics",
        ["timestamp", "instrument"],
    )

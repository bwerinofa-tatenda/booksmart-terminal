"""SVI confirmation-machine observability columns.

Revision ID: 0012
Revises: 0011
Create Date: 2026-06-11

"""

from typing import Sequence, Union

from alembic import op

revision: str = "0012"
down_revision: Union[str, None] = "0011"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

SVI_NEW_COLUMNS: tuple[str, ...] = (
    "snr",
    "instant_regime",
    "regime_age_seconds",
)


def _execute(sql: str) -> None:
    op.execute(sql)


def upgrade() -> None:
    _execute(
        """
        ALTER TABLE svi_metrics
            ADD COLUMN IF NOT EXISTS snr NUMERIC(8, 4),
            ADD COLUMN IF NOT EXISTS instant_regime TEXT,
            ADD COLUMN IF NOT EXISTS regime_age_seconds NUMERIC(10, 2)
        """
    )


def downgrade() -> None:
    for column_name in reversed(SVI_NEW_COLUMNS):
        _execute(f"ALTER TABLE svi_metrics DROP COLUMN IF EXISTS {column_name};")

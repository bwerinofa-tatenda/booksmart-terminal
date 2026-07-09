"""Drop bias column from delta_metrics.

Revision ID: 0006
Revises: 0005
Create Date: 2026-05-25

"""

from typing import Sequence, Union

from alembic import op

revision: str = "0006"
down_revision: Union[str, None] = "0005"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE delta_metrics DROP COLUMN IF EXISTS bias;")


def downgrade() -> None:
    op.execute("ALTER TABLE delta_metrics ADD COLUMN IF NOT EXISTS bias TEXT;")

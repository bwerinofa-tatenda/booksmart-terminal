"""Add expiration_ledger to options_snapshots, the per-expiration ledger.

Step 4 of ``tasks/mech-calendar-plan-2026-09-08.md``, which holds the reasoning
for one JSONB column rather than five typed ones.

Nullable is not optional: every row written before this has no ledger. The
schema goes as a kwarg rather than folded into the table name, which is the
defect 0030 shipped and had to fix in a follow-up commit.

Revision ID: 0046
Revises: 0045
Create Date: 2026-09-10
"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision: str = "0046"
down_revision: Union[str, None] = "0045"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "options_snapshots",
        sa.Column("expiration_ledger", JSONB(), nullable=True),
        schema="booksmart_data",
    )


def downgrade() -> None:
    op.drop_column(
        "options_snapshots",
        "expiration_ledger",
        schema="booksmart_data",
    )

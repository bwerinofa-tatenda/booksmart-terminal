"""Add cells to staging_specialist_findings, the numbers a specialist card draws.

Nullable: every row written before this has none, and only the delta and candle
specialists store any. The schema goes as a kwarg, as 0047 does.

Revision ID: 0050
Revises: 0049
Create Date: 2026-10-06
"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision: str = "0050"
down_revision: Union[str, None] = "0049"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "staging_specialist_findings",
        sa.Column("cells", JSONB(), nullable=True),
        schema="booksmart_data",
    )


def downgrade() -> None:
    op.drop_column(
        "staging_specialist_findings",
        "cells",
        schema="booksmart_data",
    )

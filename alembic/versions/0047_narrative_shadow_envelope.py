"""Add narrative_envelope to staging_mech_directives, the narrative shadow record.

Step 12 of ``tasks/mech-calendar-plan-2026-09-08.md``, which holds the envelope's
keys and the reason the column is JSONB rather than this table's JSON in Text.

Nullable is not optional: every row written before this, and every cycle with the
narrative off, has no envelope. The schema goes as a kwarg rather than folded into
the table name, which is the defect 0030 shipped and had to fix in a follow-up.

Revision ID: 0047
Revises: 0046
Create Date: 2026-09-14
"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision: str = "0047"
down_revision: Union[str, None] = "0046"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "staging_mech_directives",
        sa.Column("narrative_envelope", JSONB(), nullable=True),
        schema="booksmart_data",
    )


def downgrade() -> None:
    op.drop_column(
        "staging_mech_directives",
        "narrative_envelope",
        schema="booksmart_data",
    )

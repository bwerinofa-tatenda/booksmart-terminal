"""Frontend v2 server-persisted user settings (plan §4.6).

Revision ID: 0021
Revises: 0020
Create Date: 2026-07-12

Single-user settings blob store for the v2 terminal: one JSONB value per key
(the client stores its whole UI blob under ``"ui.v1"``), upserted via the WS
``set_settings`` action (64 KiB per-value cap enforced at the API layer).
Standalone table — orderable anywhere in the chain (plan D31: next free head).
"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0021"
down_revision: Union[str, None] = "0020"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"


def upgrade() -> None:
    op.create_table(
        "user_settings",
        sa.Column("key", sa.Text(), primary_key=True),
        sa.Column("value", postgresql.JSONB(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.text("now()"),
        ),
        schema=_SCHEMA,
    )


def downgrade() -> None:
    op.drop_table("user_settings", schema=_SCHEMA)

"""Add inputs_json to staging_mech_directives, the snapshot a directive was built from.

D504 item 2. The table records what the synthesizer DECIDED and nothing about
what it was given, so a stored BALANCE row cannot say which price trend, flow
agreement or dominant side produced it. That is the gap that made the 2026-09-04
diagnosis recompute its inputs from three other tables. Nullable and unindexed:
every row written before this is legitimately NULL, and the column is read by
the scoring harness in bulk rather than filtered on.

The table is in the ``booksmart_data`` schema (0022 created it there, 0025 alters
it there), so the name is qualified rather than left to ``search_path``. 0042's
unqualified ``pattern_episodes`` is not a precedent for it: that table is in
``public``.

Revision ID: 0044
Revises: 0043
Create Date: 2026-09-04
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0044"
down_revision: Union[str, None] = "0043"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        "ALTER TABLE booksmart_data.staging_mech_directives "
        "ADD COLUMN IF NOT EXISTS inputs_json TEXT;"
    )


def downgrade() -> None:
    op.execute(
        "ALTER TABLE booksmart_data.staging_mech_directives "
        "DROP COLUMN IF EXISTS inputs_json;"
    )

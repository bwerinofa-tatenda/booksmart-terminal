"""Persist how long the previous regime label was held.

The FLOW surface anchors on live state — "PRICE 30m: TRENDING_UP, held 47m" —
and that hold time cannot be derived from the rows already in this table. The
detector's per-edge cooldown (``regime_transitions.py``, default 600 s) mutes a
re-publication while STILL advancing the confirmed label, so two consecutive
rows for an (axis, window) are not necessarily consecutive labels: differencing
their ``created_at`` silently spans every suppressed change in between and
reports one long regime where there were several short ones. Measured on the
live table before this change: 27 of 339 rows had no valid predecessor.

Only the detector's in-memory ``_label_started`` knows when the current label
actually began, so the value is computed at write time and stored.

Nullable, and NOT backfilled. Two distinct reasons, both permanent:
  - existing rows predate the tracking and their true starts are unrecoverable;
  - a label SEEDED at boot or after a NO-READ gap was already in force when the
    detector started looking, so its start is unknown even going forward.
Both render as "—" rather than as a number the surface cannot stand behind.

Revision ID: 0027
Revises: 0026
Create Date: 2026-07-27
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0027"
down_revision: Union[str, None] = "0026"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"


def upgrade() -> None:
    op.add_column(
        "regime_transitions",
        sa.Column("held_minutes", sa.Float(), nullable=True),
        schema=_SCHEMA,
    )


def downgrade() -> None:
    op.drop_column("regime_transitions", "held_minutes", schema=_SCHEMA)

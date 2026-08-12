"""Persist the mid price the liquidity-dynamics side label is derived from.

F16 replaces the current four-way STACKING/PULLING sign flip with five states.
Relabelling a historical row requires re-deriving ``side``, and ``side`` is
computed at ``indicators/liquidity/dynamics.py:276`` as::

    side = "SELL" if price > self._last_mid_price else "BUY"

from a mid price passed in at ``:114`` and held at ``:121``. The table stores
the resulting labels (``side``, ``dominant``, ``implication``) and the volume
primitives, but never the mid price, so a stored row cannot be recomputed and
therefore cannot be relabelled. Every row written before this column exists is
permanently unrelabelable, which is why the column lands ahead of the F16 build
rather than with it.

Recovering the value later by joining ``minute_bars`` on timestamp does not
work, and the reason is worth recording so it is not attempted. The label is a
boundary test against the mid, and markers cluster near the mid; a minute bar
carries a minute of price movement, so the join's error is centred exactly on
the boundary that decides the label. Away from the mid the join is unnecessary,
and near it the join is a coin flip.

Nullable, and NOT backfilled, for the same reason: the mid price at the moment
each existing row was written is unrecoverable.

This migration is inert on its own. It adds a column nothing yet writes, so it
is safe to apply ahead of the image that carries the writer, and it MUST be
applied before that image ships or the INSERT will fail.

Revision ID: 0030
Revises: 0029
Create Date: 2026-08-12
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0030"
down_revision: Union[str, None] = "0029"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"


def upgrade() -> None:
    op.add_column(
        "liquidity_dynamics",
        sa.Column("mid_price", sa.Numeric(12, 4), nullable=True),
        schema=_SCHEMA,
    )


def downgrade() -> None:
    op.drop_column("liquidity_dynamics", "mid_price", schema=_SCHEMA)

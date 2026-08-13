"""Persist F16's five-state reading and the distance it was decided on.

The producer used to answer one question, "is this price above or below the
mid", and turn that plus STACKING/PULLING into a direction. F16 replaces it with
five states that read two further inputs: how far the level sits from price, and
whether anything actually traded there.

``marker_state`` is not a restatement of ``implication`` and neither recovers the
other. Two of the five states publish NEUTRAL and they are different events: a
far stack is a magnet naming a target at its own price, a far pull is interest
leaving. A query that saw only ``implication`` could not separate them.

``distance_ticks`` is what keeps a stored row re-labelable. With it and the
``mid_price`` column migration 0030 added, the near/far cut can be recomputed
from the row; without it the cut is unrecoverable the moment the mid moves,
because the mid a marker was judged against is not the mid at read time.

Nullable, and NOT backfilled, and here the NULL earns its keep twice over. It is
the scheme discontinuity made readable: a row with a NULL ``marker_state`` was
written by the four-way sign flip and carries the OBSTACLE model on all four
arms, a row with a value was written by the five states. Any study that pools
the two without splitting on this column is pooling opposite labels for the same
event. Backfilling is not possible in principle either: rows before migration
0030 have no mid to measure distance from, and rows before 0031 have no trade
count to split PULLING-near on.

This migration is inert on its own. It adds two columns nothing yet writes, so
it is safe to apply ahead of the image that carries the writer, and it MUST be
applied before that image ships or every ``liquidity_dynamics`` INSERT will
fail, which is the whole marker path for all three products.

Revision ID: 0032
Revises: 0031
Create Date: 2026-08-13
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0032"
down_revision: Union[str, None] = "0031"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "liquidity_dynamics",
        sa.Column("marker_state", sa.Text(), nullable=True),
    )
    op.add_column(
        "liquidity_dynamics",
        sa.Column("distance_ticks", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("liquidity_dynamics", "distance_ticks")
    op.drop_column("liquidity_dynamics", "marker_state")

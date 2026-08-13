"""Persist whether a liquidity marker's price actually traded in its window.

F16 replaces the four-way STACKING/PULLING sign flip with five states. Two of
them, PULLING-near-with-trades and PULLING-near-without, split on whether the
level was consumed or cancelled, and they carry OPPOSITE directions. Before this
column nothing in the chain could tell them apart: ``LiquidityMarker`` had
exactly two inputs, ``on_frame`` and ``on_mbo_event``, and its only caller
``LiquidityHeatmap`` had ``on_book_update`` and ``on_mbo_event``, so the whole
path was book-only and never saw a print.

``traded_volume`` rides alongside ``trade_count`` because absorption is a size
question. A count on its own cannot separate a one-lot print from a
five-hundred-lot sweep, and only the second explains a level going away.

Nullable, and NOT backfilled. A row written before the tape reached this
producer has no reading at all, which is a different thing from a reading of
zero: on a new row, 0 means "nothing traded here", and that is a load-bearing
value the five states act on. NULL keeps "never measured" distinguishable from
it. Recovering the value for old rows by joining the trade tape on timestamp and
price is possible in principle, but it would have to reconstruct each window's
exact boundaries from monotonic clock state that was never persisted, so it is
not attempted.

This migration is inert on its own. It adds two columns nothing yet writes, so
it is safe to apply ahead of the image that carries the writer, and it MUST be
applied before that image ships or the INSERT will fail.

Revision ID: 0031
Revises: 0030
Create Date: 2026-08-13
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0031"
down_revision: Union[str, None] = "0030"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "liquidity_dynamics",
        sa.Column("trade_count", sa.Integer(), nullable=True),
    )
    op.add_column(
        "liquidity_dynamics",
        sa.Column("traded_volume", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("liquidity_dynamics", "traded_volume")
    op.drop_column("liquidity_dynamics", "trade_count")

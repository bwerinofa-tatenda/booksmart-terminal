"""Persist the 3-bucket buy/sell composition published on the SVI panel.

The panel's third gauge was ``signed_pressure_long``, a mean of fifty buckets'
signed imbalances. It is replaced by the share of the last three CLOSED buckets'
volume that was buying. The change that matters is the WINDOW, not the
statistic: measured, this column equals ``(1 + signed_pressure_3) / 2`` exactly,
because every closed bucket carries identical volume, so it is the same quantity
over three buckets instead of fifty, rendered as a buy/sell split.

**Why it is persisted rather than left live-only.** SVI hydrates its panel from
history on a page load. A live-only field would be the one blank gauge on an
otherwise populated panel after every reload, until three more buckets closed,
which on gold is about twenty minutes. It cannot be recovered from the stored
row either: ``svi_metrics`` carries the 10- and 50-bucket pressures and the
closing bucket's own imbalance, and none of those reconstructs a 3-bucket
window without the two neighbouring rows, which paging does not guarantee.

Nullable and NOT backfilled. A NULL means the row predates the column. It also
means "no bucket had closed yet", which the tracker reports as None, and the two
are deliberately not distinguished: neither has a composition to report. Zero is
NOT available as a sentinel, because 0.0 is a real reading (an all-sell window)
and so is 0.5 (a balanced one).

``Numeric(5, 4)`` holds a share in [0, 1] to four decimal places, matching
``sign_flip_rate`` on the same table rather than the ``(6, 5)`` used by the
signed columns, which spend their extra digit on the sign. Four places is not
lossy for the reading it carries: the share has a denominator of three times
``bucket_volume``, so gold's finest step is 1/1500.

**This migration is NOT inert and must be applied WITH the image that carries
the writer, not after it.** ``svi_update_to_row_dict`` names every column it
writes, so code deployed against an unmigrated database fails every
``svi_metrics`` INSERT, which is the whole SVI history path on all three
products. Applying it early is safe; applying it late is not. Note that 0031,
0032 and 0033 were also unapplied as of 2026-08-13, so this ships behind them.

Revision ID: 0034
Revises: 0033
Create Date: 2026-08-14
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0034"
down_revision: Union[str, None] = "0033"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "svi_metrics",
        sa.Column("composition_buy_pct", sa.Numeric(5, 4), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("svi_metrics", "composition_buy_pct")

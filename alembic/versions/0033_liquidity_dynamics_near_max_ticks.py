"""Persist the near/far threshold each F16 marker was labelled against.

F16 tests one number to decide which of the five states a marker gets:
``distance_ticks < config.near_max_ticks``. 0032 persisted the distance. This
persists the other side of that comparison, and without both a stored row is not
re-labelable.

**The threshold is not a constant, which is why this is not bookkeeping.** It is
per-product config: ES 32, NQ 250, GC the 100 default. So a query pooling the
three products is already pooling three different cuts. It is also a bind-mounted
file (``./config:/app/config``), so an edit to a template moves the cut for every
subsequent row on a container restart, with no code change and no schema change
to mark the discontinuity. Nothing else in the row records which cut was in
force.

**What this column is NOT.** The scheme stamp approved with F16 was for telling
one labelling SCHEME from another in a pooled query. That job is already done, by
0032: ``marker_state IS NULL`` means the four-way sign flip wrote the row and
``NOT NULL`` means the five states did, and it is a complete split because there
is one write path (``dynamics.py`` to ``batch_writer``) and ``_classify_marker_state``
returns a state on all five branches. A version integer on top would be a second
answer to a solved question, and it would not have caught the threshold drift
either, since nothing bumps a version when a yaml file changes. This column
answers "which cut", not "which scheme"; read the two together.

Nullable and NOT backfilled. A NULL here means the row predates the column, and
the cut it used is unrecoverable, which is the honest reading rather than
stamping old rows with today's config and inventing agreement.

This migration is inert on its own. It adds a column nothing yet writes, so it
is safe to apply ahead of the image carrying the writer, and it MUST be applied
before that image ships or every ``liquidity_dynamics`` INSERT will fail, which
is the whole marker path for all three products. It ships with 0031 and 0032,
which are also not applied as of 2026-08-13.

Revision ID: 0033
Revises: 0032
Create Date: 2026-08-13
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0033"
down_revision: Union[str, None] = "0032"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "liquidity_dynamics",
        sa.Column("near_max_ticks", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("liquidity_dynamics", "near_max_ticks")

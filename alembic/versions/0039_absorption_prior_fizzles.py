"""Persist the per-level fizzle base rate carried on each absorption event.

ABS.3. The detector counts bursts that die, but ``_fizzle_counts`` is keyed by
REASON and pooled over the whole book, so nothing could say how many one-sided
bursts died at THIS level before the one being reported. The event now carries
that count and this column stores it.

**Why it is persisted rather than left live-only.** The count is the denominator
the outcome is read against, and a denominator that exists only in the AI context
cannot be checked afterwards. Stored, the same question is answerable off history
by anyone refitting the absorption thresholds: how often did a level with N prior
fizzles go on to hold. Nothing already in the table reconstructs it, because a
fizzle emits no row anywhere by definition, which is the whole reason the counter
had to be added.

Nullable and NOT backfilled. A NULL means the row predates the column. Zero is
NOT available as a sentinel: zero is the real and common reading for the first
burst at a level, and telling "no prior fizzles" apart from "we were not counting
yet" is exactly what the NULL is for.

``Integer`` rather than a narrower type to match ``sample_count`` and
``aggressor_trades`` on the same table. The value is a session-to-date count
cleared by ``reset_session``, so it is small, but nothing bounds it.

**This migration is NOT inert and must be applied WITH the image that carries the
writer, not after it.** ``absorption_event_to_row`` names every column it writes,
so code deployed against an unmigrated database fails every ``absorption_events``
INSERT, which is the absorption history path on all three products. Applying it
early is safe; applying it late is not.

Revision ID: 0039
Revises: 0038
Create Date: 2026-08-24
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0039"
down_revision: Union[str, None] = "0038"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "absorption_events",
        sa.Column("prior_fizzles_at_level", sa.Integer(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("absorption_events", "prior_fizzles_at_level")

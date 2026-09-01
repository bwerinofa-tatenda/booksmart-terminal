"""Add pattern_episodes.observed, what the tape supplied beside what was demanded.

EI-5a. Rows carry ``priors``, the parameters the gate held the episode to, and
nothing carried what the tape did against them: the table can say a sweep had to
clear five ticks and not that it ran 7.5, which leaves DE-2 and DE-7 blind to the
distribution they would move a gate through. JSONB matches ``priors`` beside it,
because what a pattern measures against its own gate belongs to the pattern.

Nullable with no default, so NULL says the row predates the column. Safe to apply
EARLY, ahead of the image that writes it, for the reason 0040's docstring gives.

Revision ID: 0042
Revises: 0041
Create Date: 2026-09-01
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0042"
down_revision: Union[str, None] = "0041"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute("ALTER TABLE pattern_episodes ADD COLUMN IF NOT EXISTS observed JSONB;")


def downgrade() -> None:
    op.execute("ALTER TABLE pattern_episodes DROP COLUMN IF EXISTS observed;")

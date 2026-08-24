"""Create pattern_episodes, the episode log the later fits are computed from.

Locked decision 3 of the signal redesign. Every fit named in a DE row (DE-2,
DE-5, DE-7, DE-8) has to be computable from this log ALONE, and that single
requirement is what fixes the shape. A base rate is a ratio, so a table holding
only the episodes that worked has no denominator: invalidated and expired
candidates are rows here, not discards, and ``verdict`` is a column rather than
something implied by presence in the table.

The name is ``pattern_episodes`` and not ``episodes`` on purpose. ``refill_episodes``
(migration 0038) already uses the word for a narrower thing, a single level
absorbing without moving, and the two are unrelated. A query writer meeting
``episodes`` next to ``refill_episodes`` would reasonably assume one is a subset
of the other. ``pattern_episodes`` says what distinguishes it: one row per
episode of a named PATTERN, which is what ``episode_type`` holds.

``transitions`` is JSONB and everything else is a named column, which is locked
decision 3's rule that queryable fields are columns. Phase names belong to the
pattern, so no two patterns share a vocabulary and there is nothing to make a
column out of; the fields every pattern has in common are named.

Plain table with a timestamp index, mirroring ``refill_episodes`` rather than the
high-rate repository tables. Deliberately NOT a hypertable, and the rate is the
reason: one row per resolved episode per level, which is nothing like ``trades``.

**Apply this WITH the image that carries the writer, not after it.** The rule is
inherited verbatim from 0038 because the failure is identical. Once anything
publishes an episode, every row is queued against the key ``pattern_episodes``;
without the table the batch flush raises, the writer catches it and logs
``recorder.batch_write_failed``, and the whole batch for that key is dropped.
That is not a crash, so it is invisible from the outside. The migration is safe
to apply EARLY, on its own, ahead of the image: it creates a table nothing yet
writes.

Revision ID: 0040
Revises: 0039
Create Date: 2026-08-24
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0040"
down_revision: Union[str, None] = "0039"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS pattern_episodes (
            id BIGSERIAL PRIMARY KEY,
            episode_type TEXT NOT NULL,
            instrument TEXT NOT NULL,
            side TEXT NOT NULL,
            level_price NUMERIC(12, 4) NOT NULL,
            verdict TEXT NOT NULL,
            opened_at TIMESTAMP WITH TIME ZONE NOT NULL,
            resolved_at TIMESTAMP WITH TIME ZONE NOT NULL,
            duration_seconds NUMERIC(10, 2),
            session_bucket TEXT NOT NULL,
            instant_regime TEXT,
            confirmed_regime TEXT,
            transitions JSONB,
            priors JSONB,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_pattern_episodes_opened_at "
        "ON pattern_episodes (opened_at);"
    )
    # Every base rate the log exists to answer is scoped to one pattern on one
    # product, then counted by verdict, so this is the shape those queries take.
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_pattern_episodes_lookup "
        "ON pattern_episodes (instrument, episode_type, opened_at);"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_pattern_episodes_lookup;")
    op.execute("DROP INDEX IF EXISTS ix_pattern_episodes_opened_at;")
    op.execute("DROP TABLE IF EXISTS pattern_episodes;")

"""Add signal_attempts.atr_points, ATR availability per attempt.

D377(1). F6 asked how often ``MinuteBarATR.atr_points`` returns None, per
product per hour. The only rows carrying the figure were emitted signals: 38 of
them over five days against 2,015 poll instants that produced an attempt row, a
1.9% sample. It is biased in the worst possible direction, because a missing ATR
may itself suppress emission, so the emitted rows over-represent exactly the
instants where the ATR was present. This column makes the sample complete.

The question could not be answered retrospectively from the database at all,
which is why a new column is the only route. The ATR filters its in-memory
series on ``bar.source`` with ``sources=(SOURCE_LIVE,)``, and
``public.minute_bars.source`` records which writer wrote the row LAST, so a heal
upserting over a live bar relabels it ``history``. ``created_at`` survives the
relabel but cannot separate a promptly written healed bar from a live one, which
is exactly the distinction the ATR turns on.

**Nullable with no server default, and that is the design.** NULL is the
measurement, not a missing value to backfill: it says the volatility floor was
unavailable at that attempt. A server default would erase the distinction the
column exists to record, and 0.0 is a legal ATR reading besides. Rows written
before this migration stay NULL and are indistinguishable from a genuine miss,
so read the column only from its first write forward.

``staging_signal_attempts`` gets the same column. That table is a faithful
parallel copy of the prod one, and the shadow orchestrator writes it through the
same ``_record_attempt_safely`` choke point, so the value reaches its writer
whether or not the shadow path wanted it. Given the writer must accept the
argument, it must also store it: dropping it would leave every staging row NULL
and make a prod-versus-shadow parity read on this column report that the shadow
pipeline never had an ATR.

No index. The queries this serves group by product and hour over a few days of
rows and are read by a human running a probe, not by the pipeline, so
``ix_signal_attempts_created_at`` already carries them.

Safe to apply EARLY, ahead of the image that writes it: an added nullable column
is invisible to the running code, which names its columns explicitly through
SQLAlchemy. The reverse order is the one that fails, since the image writing
``atr_points`` against a table without the column raises on every attempt.

Revision ID: 0041
Revises: 0040
Create Date: 2026-08-24
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0041"
down_revision: Union[str, None] = "0040"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"

# The prod attempts table and its faithful shadow mirror.
_TABLES: tuple[str, ...] = ("signal_attempts", "staging_signal_attempts")


def upgrade() -> None:
    for table_name in _TABLES:
        op.execute(
            f"ALTER TABLE {_SCHEMA}.{table_name} "
            f"ADD COLUMN IF NOT EXISTS atr_points DOUBLE PRECISION;"
        )


def downgrade() -> None:
    for table_name in _TABLES:
        op.execute(
            f"ALTER TABLE {_SCHEMA}.{table_name} DROP COLUMN IF EXISTS atr_points;"
        )

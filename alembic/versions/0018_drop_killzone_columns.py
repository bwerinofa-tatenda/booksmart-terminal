"""Drop killzone columns + indexes (killzone concept removed).

Revision ID: 0018
Revises: 0017
Create Date: 2026-07-09

The killzone subsystem was removed: signals/briefs/attempts no longer carry a
killzone label (the 4-session model + hour-of-day buckets are the live time
context). This drops the now-dead ``killzone`` / ``killzone_slot_number``
columns and their indexes from the ``booksmart_data`` schema. All drops are
IF EXISTS so a partially-migrated DB is tolerated; downgrade re-adds the columns
(nullable) and indexes but does not restore the dropped data.
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0018"
down_revision: Union[str, None] = "0017"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"

# (table, column) pairs carrying a killzone value in the live schema
# (10 columns across 8 tables; verified against the live DB at head 0017).
_KILLZONE_COLUMNS: tuple[tuple[str, str], ...] = (
    ("signals", "killzone"),
    ("staging_signals", "killzone"),
    ("signal_attempts", "killzone"),
    ("signal_attempts", "killzone_slot_number"),
    ("staging_signal_attempts", "killzone"),
    ("staging_signal_attempts", "killzone_slot_number"),
    ("market_briefs", "killzone"),
    ("staging_market_briefs", "killzone"),
    ("brief_failures", "killzone"),
    ("level_reactions", "killzone"),
)

# Indexes over the killzone column (created in 0014).
_KILLZONE_INDEXES: tuple[str, ...] = (
    "ix_signal_attempts_killzone",
    "ix_staging_signal_attempts_killzone",
    "ix_brief_failures_killzone",
)


def upgrade() -> None:
    for index_name in _KILLZONE_INDEXES:
        op.execute(f"DROP INDEX IF EXISTS {_SCHEMA}.{index_name};")
    for table_name, column_name in _KILLZONE_COLUMNS:
        op.execute(
            f"ALTER TABLE {_SCHEMA}.{table_name} DROP COLUMN IF EXISTS {column_name};"
        )


def downgrade() -> None:
    # Re-add the columns (nullable; the dropped data is NOT restored) and indexes.
    for table_name, column_name in _KILLZONE_COLUMNS:
        col_type = "INTEGER" if column_name.endswith("slot_number") else "TEXT"
        op.execute(
            f"ALTER TABLE {_SCHEMA}.{table_name} "
            f"ADD COLUMN IF NOT EXISTS {column_name} {col_type};"
        )
    op.execute(
        f"CREATE INDEX IF NOT EXISTS ix_signal_attempts_killzone "
        f"ON {_SCHEMA}.signal_attempts (killzone);"
    )
    op.execute(
        f"CREATE INDEX IF NOT EXISTS ix_staging_signal_attempts_killzone "
        f"ON {_SCHEMA}.staging_signal_attempts (killzone);"
    )
    op.execute(
        f"CREATE INDEX IF NOT EXISTS ix_brief_failures_killzone "
        f"ON {_SCHEMA}.brief_failures (killzone);"
    )

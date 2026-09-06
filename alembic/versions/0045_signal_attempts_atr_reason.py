"""Add signal_attempts.atr_reason, why the ATR was absent.

D520. A NULL atr_points said the volatility floor was unavailable and nothing
said which of nine causes produced it, so a stale feed, a thin window and a
provider that was never wired all read the same. Nullable with no default:
rows written before this migration stay NULL and cannot be backfilled, so read
the column only from its first write forward. Safe to apply ahead of the image
that writes it, since an added nullable column is invisible to running code.

Revision ID: 0045
Revises: 0044
Create Date: 2026-09-06
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0045"
down_revision: Union[str, None] = "0044"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"

# The prod attempts table and its faithful shadow mirror.
_TABLES: tuple[str, ...] = ("signal_attempts", "staging_signal_attempts")


def upgrade() -> None:
    for table_name in _TABLES:
        op.execute(
            f"ALTER TABLE {_SCHEMA}.{table_name} ADD COLUMN IF NOT EXISTS atr_reason TEXT;"
        )


def downgrade() -> None:
    for table_name in _TABLES:
        op.execute(
            f"ALTER TABLE {_SCHEMA}.{table_name} DROP COLUMN IF EXISTS atr_reason;"
        )

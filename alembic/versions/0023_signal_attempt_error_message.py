"""Persist the exception message on failed signal attempts.

``signal_attempts.error_class`` records only ``type(exc).__name__``; the
message from ``str(exc)`` went to ``logger.exception`` and nowhere else. Docker
logs are dropped when a container is recreated, so a four-day run of 683
``PIPELINE_ERROR`` rows was left with ``error_class='RuntimeError'`` and no
recoverable cause — diagnosing it required reading source instead of running a
query. This column is the durable record.

Nullable by design: historical rows have no message, and a successful attempt
never has one.

Revision ID: 0023
Revises: 0022
Create Date: 2026-07-25
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0023"
down_revision: Union[str, None] = "0022"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"


def upgrade() -> None:
    # Mirrored onto the staging table for the same reason 0022 mirrored
    # ``decision_json``: the shadow pipeline writes attempts of its own, and a
    # column present on only one of the pair makes the two rows non-comparable.
    op.add_column(
        "signal_attempts",
        sa.Column("error_message", sa.Text(), nullable=True),
        schema=_SCHEMA,
    )
    op.add_column(
        "staging_signal_attempts",
        sa.Column("error_message", sa.Text(), nullable=True),
        schema=_SCHEMA,
    )


def downgrade() -> None:
    op.drop_column("staging_signal_attempts", "error_message", schema=_SCHEMA)
    op.drop_column("signal_attempts", "error_message", schema=_SCHEMA)

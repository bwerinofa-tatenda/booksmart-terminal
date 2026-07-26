"""Commit-coupled coverage natural key + uoa_events source identity.

Revision ID: 0015
Revises: 0014
Create Date: 2026-07-04

Ingest-integrity foundation (sprint plan Phase 5.1):

* ``data_coverage`` gains a UNIQUE natural key ``(data_type, instrument,
  start_ts, source)`` so the ledger can be maintained by ON CONFLICT upsert
  instead of the deleted client-side negative-id scheme. Pre-existing duplicate
  natural keys are collapsed first, keeping the row with the greatest ``end_ts``.
* ``uoa_events`` gains ``source_trade_id`` + ``event_seq`` (P9 writes them) and
  a UNIQUE identity index ``(ts, symbol, signal_type, event_seq)``. ``ts`` (the
  hypertable partition column) is included so the index is hypertable-legal. The
  original ``(ts, symbol, signal_type)`` primary key is dropped so the identity
  actually extends to ``event_seq`` instead of the old key still rejecting rows.

Mostly additive; the downgrade restores what this migration created/dropped (the
data_coverage de-dupe is not reversible).
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0015"
down_revision: Union[str, None] = "0014"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # ── data_coverage: collapse duplicate natural keys, then enforce uniqueness ─
    # Keep the row with the greatest end_ts (tie-break: greatest id) per
    # (data_type, instrument, start_ts, source); delete the rest.
    op.execute(
        """
        WITH ranked AS (
            SELECT id,
                   ROW_NUMBER() OVER (
                       PARTITION BY data_type, instrument, start_ts, source
                       ORDER BY end_ts DESC, id DESC
                   ) AS rn
            FROM data_coverage
        )
        DELETE FROM data_coverage
        WHERE id IN (SELECT id FROM ranked WHERE rn > 1);
        """
    )
    op.create_index(
        "uq_data_coverage_natural",
        "data_coverage",
        ["data_type", "instrument", "start_ts", "source"],
        unique=True,
    )

    # ── uoa_events: source identity columns + hypertable-legal unique index ────
    op.add_column("uoa_events", sa.Column("source_trade_id", sa.Text(), nullable=True))
    op.add_column(
        "uoa_events",
        sa.Column("event_seq", sa.Integer(), nullable=False, server_default="0"),
    )
    op.create_index(
        "uq_uoa_events_identity",
        "uoa_events",
        ["ts", "symbol", "signal_type", "event_seq"],
        unique=True,
    )
    # The original (ts, symbol, signal_type) primary key still rejects a second
    # event that differs only by event_seq, so the identity is not actually
    # extended until that key is dropped. The new unique index above (which
    # includes the ts partition column) becomes the effective identity.
    op.drop_constraint("uoa_events_pkey", "uoa_events", type_="primary")


def downgrade() -> None:
    op.create_primary_key(
        "uoa_events_pkey", "uoa_events", ["ts", "symbol", "signal_type"]
    )
    op.drop_index("uq_uoa_events_identity", table_name="uoa_events")
    op.drop_column("uoa_events", "event_seq")
    op.drop_column("uoa_events", "source_trade_id")
    op.drop_index("uq_data_coverage_natural", table_name="data_coverage")

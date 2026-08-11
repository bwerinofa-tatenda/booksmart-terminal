"""Trade journal: the operator's own executed trades, from MetaTrader 5.

Nothing in this database has ever held a trade of the operator's. ``trades`` is
the market tape (Rithmic prints), and the name collision is the trap this
migration is written around: the journal gets its own tables and does not touch
that one.

  journal_deals        one MT5 deal, verbatim. Includes balance operations,
                       which are not trades; they are kept because dropping
                       them at ingest would make the account's cash history
                       unreconcilable, and they are excluded at derivation.
                       ``ts`` is UTC; ``ts_raw`` is the broker's naive server
                       clock. BOTH are stored: the conversion depends on a
                       configured timezone, and keeping the raw value means a
                       wrong zone is repaired by recomputing one column instead
                       of re-exporting the account's whole history. The three
                       offset columns carry the evidence for that conversion:
                       what was applied to this row, what the export actually
                       measured, and when. Where the first two differ, the row
                       was converted with an offset nobody measured.
  journal_positions    one trade, derived by grouping deals on position_id.
                       Rebuildable from journal_deals at any time.
  journal_symbol_map   which BookSmart product a broker symbol refers to.
                       Recorded, never inferred: XAUUSD.pro is spot gold and GC
                       is a COMEX future, and no string comparison establishes
                       that link. Seeded by the application on first ingest, so
                       a hand-corrected row here is never overwritten.

Keyed ``(provider, account, ...)`` throughout. Four MetaTrader terminals share
the operator's host, so a key on ticket alone would collide the day a second
account is added.

Revision ID: 0029
Revises: 0028
Create Date: 2026-08-09
"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import DOUBLE_PRECISION

from alembic import op

revision: str = "0029"
down_revision: Union[str, None] = "0028"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"


def upgrade() -> None:
    op.create_table(
        "journal_deals",
        sa.Column("provider", sa.Text(), nullable=False),
        sa.Column("account", sa.Text(), nullable=False),
        sa.Column("ticket", sa.BigInteger(), nullable=False),
        sa.Column("order_ticket", sa.BigInteger(), nullable=True),
        sa.Column("position_id", sa.BigInteger(), nullable=True),
        sa.Column("ts", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ts_raw", sa.DateTime(timezone=False), nullable=False),
        sa.Column("time_msc", sa.BigInteger(), nullable=True),
        sa.Column("offset_applied_seconds", sa.Integer(), nullable=False),
        sa.Column("export_offset_seconds", sa.Integer(), nullable=False),
        sa.Column("export_server_time", sa.DateTime(timezone=False), nullable=False),
        sa.Column("broker_symbol", sa.Text(), nullable=False),
        sa.Column("product", sa.Text(), nullable=True),
        sa.Column("deal_type", sa.SmallInteger(), nullable=False),
        sa.Column("type_name", sa.Text(), nullable=True),
        sa.Column("entry", sa.SmallInteger(), nullable=True),
        sa.Column("entry_name", sa.Text(), nullable=True),
        sa.Column("reason", sa.SmallInteger(), nullable=True),
        sa.Column("reason_name", sa.Text(), nullable=True),
        sa.Column("volume", DOUBLE_PRECISION(), nullable=False),
        sa.Column("price", DOUBLE_PRECISION(), nullable=False),
        sa.Column("commission", DOUBLE_PRECISION(), nullable=False),
        sa.Column("swap", DOUBLE_PRECISION(), nullable=False),
        sa.Column("fee", DOUBLE_PRECISION(), nullable=False),
        sa.Column("profit", DOUBLE_PRECISION(), nullable=False),
        sa.Column("comment", sa.Text(), nullable=True),
        sa.Column("ingested_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("provider", "account", "ticket"),
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_journal_deals_ts", "journal_deals", ["ts"], schema=_SCHEMA
    )
    op.create_index(
        "ix_journal_deals_position",
        "journal_deals",
        ["provider", "account", "position_id"],
        schema=_SCHEMA,
    )

    op.create_table(
        "journal_positions",
        sa.Column("provider", sa.Text(), nullable=False),
        sa.Column("account", sa.Text(), nullable=False),
        sa.Column("position_id", sa.BigInteger(), nullable=False),
        sa.Column("product", sa.Text(), nullable=True),
        sa.Column("broker_symbol", sa.Text(), nullable=False),
        sa.Column("direction", sa.Text(), nullable=False),
        sa.Column("opened_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("entry_volume", DOUBLE_PRECISION(), nullable=False),
        sa.Column("closed_volume", DOUBLE_PRECISION(), nullable=False),
        sa.Column("avg_entry_price", DOUBLE_PRECISION(), nullable=False),
        sa.Column("avg_exit_price", DOUBLE_PRECISION(), nullable=True),
        sa.Column("is_open", sa.Boolean(), nullable=False),
        sa.Column("gross_profit", DOUBLE_PRECISION(), nullable=False),
        sa.Column("commission", DOUBLE_PRECISION(), nullable=False),
        sa.Column("swap", DOUBLE_PRECISION(), nullable=False),
        sa.Column("fee", DOUBLE_PRECISION(), nullable=False),
        sa.Column("net_profit", DOUBLE_PRECISION(), nullable=False),
        sa.Column("close_reason", sa.SmallInteger(), nullable=True),
        sa.Column("close_reason_name", sa.Text(), nullable=True),
        sa.Column("deal_count", sa.Integer(), nullable=False),
        sa.Column("derived_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("provider", "account", "position_id"),
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_journal_positions_opened_at",
        "journal_positions",
        ["opened_at"],
        schema=_SCHEMA,
    )

    op.create_table(
        "journal_symbol_map",
        sa.Column("provider", sa.Text(), nullable=False),
        sa.Column("broker_symbol", sa.Text(), nullable=False),
        sa.Column("product", sa.Text(), nullable=True),
        sa.Column("note", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("provider", "broker_symbol"),
        schema=_SCHEMA,
    )


def downgrade() -> None:
    op.drop_table("journal_symbol_map", schema=_SCHEMA)
    op.drop_index(
        "ix_journal_positions_opened_at", "journal_positions", schema=_SCHEMA
    )
    op.drop_table("journal_positions", schema=_SCHEMA)
    op.drop_index("ix_journal_deals_position", "journal_deals", schema=_SCHEMA)
    op.drop_index("ix_journal_deals_ts", "journal_deals", schema=_SCHEMA)
    op.drop_table("journal_deals", schema=_SCHEMA)

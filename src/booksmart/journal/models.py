"""SQLAlchemy models for the trade journal, in the ``booksmart_data`` schema.

Three tables. ``journal_deals`` is the source of truth and stores the export
verbatim; ``journal_positions`` is derived from it and can be rebuilt at any
time; ``journal_symbol_map`` records which BookSmart product each broker symbol
refers to.

The key everywhere is ``(provider, account, ...)``. ``provider`` is not
speculative generality: four MetaTrader terminals share this host and each has
its own account, so a journal keyed on ticket alone would collide the day a
second account is added.
"""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    BigInteger,
    Boolean,
    Column,
    DateTime,
    Index,
    Integer,
    SmallInteger,
    Text,
)
from sqlalchemy.dialects.postgresql import DOUBLE_PRECISION

from ..core.database import Base

_SCHEMA = {"schema": "booksmart_data"}


def _now() -> datetime:
    """The clock ``derived_at`` is stamped from, as a seam a test can drive."""
    return datetime.now(timezone.utc)


class JournalDealModel(Base):
    """One MT5 deal. Includes balance operations, which are not trades.

    ``ts`` is UTC and ``ts_raw`` is the broker's server clock, naive, exactly as
    exported. Both are stored on purpose: the conversion between them depends on
    a configured timezone, and keeping the raw value means a wrong zone is fixed
    by recomputing one column rather than by re-exporting everything.
    """

    __tablename__ = "journal_deals"

    provider = Column(Text, primary_key=True)
    account = Column(Text, primary_key=True)
    ticket = Column(BigInteger, primary_key=True)

    order_ticket = Column(BigInteger, nullable=True)
    position_id = Column(BigInteger, nullable=True)

    ts = Column(DateTime(timezone=True), nullable=False)
    ts_raw = Column(DateTime(timezone=False), nullable=False)
    time_msc = Column(BigInteger, nullable=True)

    # The clock evidence behind ``ts``. Where ``offset_applied_seconds`` differs
    # from ``export_offset_seconds``, this row was converted with an offset the
    # export never measured, and it rests on the configured zone's DST rules.
    offset_applied_seconds = Column(Integer, nullable=False)
    export_offset_seconds = Column(Integer, nullable=False)
    export_server_time = Column(DateTime(timezone=False), nullable=False)

    broker_symbol = Column(Text, nullable=False)
    # NULL is a legitimate value: the trade is journalled, it simply has no
    # BookSmart product to sit beside. Never a guess.
    product = Column(Text, nullable=True)

    deal_type = Column(SmallInteger, nullable=False)
    type_name = Column(Text, nullable=True)
    entry = Column(SmallInteger, nullable=True)
    entry_name = Column(Text, nullable=True)
    reason = Column(SmallInteger, nullable=True)
    reason_name = Column(Text, nullable=True)

    volume = Column(DOUBLE_PRECISION, nullable=False)
    price = Column(DOUBLE_PRECISION, nullable=False)
    commission = Column(DOUBLE_PRECISION, nullable=False, default=0.0)
    swap = Column(DOUBLE_PRECISION, nullable=False, default=0.0)
    fee = Column(DOUBLE_PRECISION, nullable=False, default=0.0)
    profit = Column(DOUBLE_PRECISION, nullable=False, default=0.0)

    comment = Column(Text, nullable=True)
    ingested_at = Column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    __table_args__ = (
        Index("ix_journal_deals_ts", "ts"),
        Index("ix_journal_deals_position", "provider", "account", "position_id"),
        _SCHEMA,
    )


class JournalPositionModel(Base):
    """One trade, derived from the deals sharing a ``position_id``.

    Derived and therefore disposable: it can be rebuilt from ``journal_deals``
    at any time, which is why the deals are stored raw in the first place.
    """

    __tablename__ = "journal_positions"

    provider = Column(Text, primary_key=True)
    account = Column(Text, primary_key=True)
    position_id = Column(BigInteger, primary_key=True)

    product = Column(Text, nullable=True)
    broker_symbol = Column(Text, nullable=False)
    direction = Column(Text, nullable=False)

    opened_at = Column(DateTime(timezone=True), nullable=False)
    closed_at = Column(DateTime(timezone=True), nullable=True)

    entry_volume = Column(DOUBLE_PRECISION, nullable=False)
    closed_volume = Column(DOUBLE_PRECISION, nullable=False)
    avg_entry_price = Column(DOUBLE_PRECISION, nullable=False)
    avg_exit_price = Column(DOUBLE_PRECISION, nullable=True)
    is_open = Column(Boolean, nullable=False)

    gross_profit = Column(DOUBLE_PRECISION, nullable=False)
    commission = Column(DOUBLE_PRECISION, nullable=False)
    swap = Column(DOUBLE_PRECISION, nullable=False)
    fee = Column(DOUBLE_PRECISION, nullable=False)
    net_profit = Column(DOUBLE_PRECISION, nullable=False)

    # The field a hand-kept journal is least reliable about: stop-out, target,
    # or closed by hand. Taken from the deal that closed the position.
    close_reason = Column(SmallInteger, nullable=True)
    close_reason_name = Column(Text, nullable=True)

    deal_count = Column(Integer, nullable=False)

    # ``onupdate`` as well as ``default``: a rebuild reaches these rows through
    # merge, which issues an UPDATE, and without it the one column that says
    # which rows a rebuild moved stays frozen at first derivation.
    # The lambdas are not redundant: ``default=_now`` binds the function object
    # at import, so a test that replaces the module attribute never reaches it.
    derived_at = Column(
        DateTime(timezone=True),
        default=lambda: _now(),
        onupdate=lambda: _now(),
    )

    __table_args__ = (
        Index("ix_journal_positions_opened_at", "opened_at"),
        _SCHEMA,
    )


class JournalSymbolMapModel(Base):
    """Which BookSmart product a broker symbol refers to.

    A recorded table, never inference. ``XAUUSD.pro`` is spot gold and ``GC`` is
    a COMEX futures contract: they move together, they do not print together,
    and no amount of string similarity establishes the link.
    """

    __tablename__ = "journal_symbol_map"

    provider = Column(Text, primary_key=True)
    broker_symbol = Column(Text, primary_key=True)
    product = Column(Text, nullable=True)
    note = Column(Text, nullable=True)

    __table_args__ = (_SCHEMA,)

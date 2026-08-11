"""Value types for the trade journal, plus the MT5 constants they carry.

``RawDeal`` is what the CSV says. ``JournalDeal`` is that plus the two things
the CSV cannot know: which BookSmart product the broker's symbol refers to, and
what the deal's server timestamp is in UTC. Keeping them apart is deliberate,
because it makes "the parser was right and the mapping was wrong" a
distinguishable state.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

# ── MT5 enumerations, by value ──────────────────────────────────────────────
# Carried as plain integers because that is what the export stores. The export
# also carries each one's name, so a value that is not listed here still reaches
# the database readable rather than as a bare number.

DEAL_TYPE_BUY = 0
DEAL_TYPE_SELL = 1

DEAL_ENTRY_IN = 0
DEAL_ENTRY_OUT = 1
DEAL_ENTRY_INOUT = 2
DEAL_ENTRY_OUT_BY = 3

#: The only two deal types that are a trade. Everything else in an MT5 history
#: is money moving for another reason: a deposit, a credit, a daily commission
#: sweep, a dividend, a tax. Counting those as trades is the first mistake a
#: journal built on deals makes.
TRADE_DEAL_TYPES = (DEAL_TYPE_BUY, DEAL_TYPE_SELL)

#: Entry kinds whose volume and price can be averaged into an entry or an exit.
#: ``INOUT`` (a reversal) and ``OUT_BY`` (closed against an opposite position)
#: are neither. A group holding one gets no position row at all, because every
#: field this journal computes would be wrong for it and none would look wrong.
SIMPLE_ENTRY_KINDS = (DEAL_ENTRY_IN, DEAL_ENTRY_OUT)


@dataclass(frozen=True)
class RawDeal:
    """One row of the export, converted from text and otherwise untouched."""

    ticket: int
    order_ticket: int
    position_id: int
    ts_raw: datetime  # naive, the broker's server clock
    time_msc: int
    broker_symbol: str
    deal_type: int
    type_name: str
    entry: int
    entry_name: str
    reason: int
    reason_name: str
    volume: float
    price: float
    commission: float
    swap: float
    fee: float
    profit: float
    comment: str


@dataclass(frozen=True)
class JournalExport:
    """A parsed export: the metadata block plus its deals."""

    version: str
    account: str
    server: str
    company: str
    currency: str
    server_time: datetime  # naive, when the export was written
    gmt_offset_seconds: int
    declared_deal_count: int
    deals: tuple[RawDeal, ...]


@dataclass(frozen=True)
class JournalDeal:
    """A deal ready to store: identified, timestamped in UTC, product-mapped."""

    provider: str
    account: str
    ticket: int
    order_ticket: int
    position_id: int
    ts: datetime  # timezone-aware UTC
    ts_raw: datetime  # naive, kept so a wrong zone is a recompute not a refetch
    time_msc: int

    # The clock evidence, carried per row rather than inferred later. The offset
    # actually used to convert THIS deal, beside the one the export measured and
    # the instant it measured it. When the first differs from the second, the
    # conversion rested on the configured zone's daylight-saving rules being the
    # broker's, which a single measurement cannot establish. Storing all three
    # is what makes that visible afterwards, and what makes ``ts_raw`` genuinely
    # recomputable rather than recomputable in principle.
    #
    # Read the pair with a tolerance, never with equality. The applied offset is
    # a whole number of minutes and the measured one carries the EA's quote lag,
    # so they differ by a few seconds on ordinary rows and an exact comparison
    # selects the whole table.
    offset_applied_seconds: int
    export_offset_seconds: int
    export_server_time: datetime  # naive, when the measurement was taken
    broker_symbol: str
    product: str | None
    deal_type: int
    type_name: str
    entry: int
    entry_name: str
    reason: int
    reason_name: str
    volume: float
    price: float
    commission: float
    swap: float
    fee: float
    profit: float
    comment: str


@dataclass(frozen=True)
class JournalPosition:
    """One trade, assembled from the deals that opened and closed it."""

    provider: str
    account: str
    position_id: int
    product: str | None
    broker_symbol: str
    direction: str  # "long" or "short"
    opened_at: datetime
    closed_at: datetime | None
    entry_volume: float
    closed_volume: float
    avg_entry_price: float
    avg_exit_price: float | None
    is_open: bool
    gross_profit: float
    commission: float
    swap: float
    fee: float
    net_profit: float
    close_reason: int | None
    close_reason_name: str | None
    deal_count: int

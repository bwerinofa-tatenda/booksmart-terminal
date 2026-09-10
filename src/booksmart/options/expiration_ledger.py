"""The per-expiration options ledger, computed as a pure function.

The ledger is written to a JSONB column through ``json.dumps(obj, default=str)``,
so a ``date`` degrades to its ISO string on the way out and never comes back as a
``date``. That degradation is one-way and silent: a reader comparing a read-back
value to a ``date`` gets ``False`` with no error.

``largest.oi_share`` is computed over the DTE>=1 open-interest total, not the
all-block total. Open interest on a block that has already expired or expires
today is structurally stale, so it is withheld rather than zeroed and is absent
from both the output and the arithmetic.
"""

from __future__ import annotations

import dataclasses
import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime

LEDGER_SCHEMA_VERSION = 1

UNIT_LABEL = "contracts.v1"

OPEN_INTEREST_WITHHELD_REASON = "open_interest_structurally_stale_at_or_past_expiry"

_CBOE_SYMBOL = re.compile(r"^([A-Za-z]+)\d{6}[CP]\d+$")
_GC_TOKEN = re.compile(r"^([A-Za-z0-9]+)[A-Za-z]\d$")


@dataclass
class _Totals:
    """Mutable per-block accumulator. Internal, and never part of the payload."""

    volume: int = 0
    open_interest: int = 0

    def add(self, quote: "LedgerQuote") -> None:
        self.volume += quote.volume
        self.open_interest += quote.open_interest


@dataclass(frozen=True)
class LedgerQuote:
    """One enriched option quote, shaped like the options engine's pass 1 record."""

    expiration: date | datetime
    root: str | None
    is_call: bool
    strike: float
    gamma: float | None
    open_interest: int
    volume: int


@dataclass(frozen=True)
class ExpirationBlock:
    """One (expiration date, root) block. It carries no open-interest share."""

    expiration_date: date
    root: str | None
    total_volume: int
    volume_share: float | None
    total_open_interest: int | None
    open_interest_withheld_reason: str | None
    unit: str


@dataclass(frozen=True)
class LargestBlock:
    """The DTE>=1 block holding the most open interest, and that block's share."""

    expiration_date: date
    root: str | None
    total_open_interest: int
    oi_share: float | None
    unit: str


@dataclass(frozen=True)
class ExpirationLedger:
    """The per-expiration ledger. ``blocks`` is a sequence, never a mapping.

    A block is identified by ``(expiration_date, root)``, so the front block
    needs both: a weekly landing on a monthly's day gives one date two blocks.
    The front block is the earliest expiration, and among blocks sharing it the
    alphabetically first root, with an unrooted block ahead of any named one.
    """

    blocks: tuple[ExpirationBlock, ...]
    front_expiration: date | None
    front_root: str | None
    largest: LargestBlock | None
    version: int


def extract_option_root(symbol: str) -> str | None:
    """Return the product root for a GC or CBOE option symbol, or None.

    The CBOE grammar is tried first because it is fully anchored. The GC rule
    applied to a CBOE symbol yields a plausible root no product has, which
    mislabels silently instead of falling through.
    """
    cboe = _CBOE_SYMBOL.match(symbol)
    if cboe:
        return cboe.group(1)
    token = symbol.split(" ", 1)[0] if " " in symbol else symbol[:4]
    gc = _GC_TOKEN.match(token)
    if gc:
        return gc.group(1)
    return None


def ledger_payload(ledger: ExpirationLedger) -> dict:
    """Return the ledger in the shape the JSONB column takes.

    The write path is ``json.dumps(obj, default=str)``, which swallows a
    dataclass and stores its repr as a JSON string with no error, so every
    writer goes through here rather than through the dataclass.
    """
    return dataclasses.asdict(ledger)


def _as_date(value: date | datetime) -> date:
    """Narrow a datetime to its calendar date.

    A datetime is a date by subclassing, so nothing static rejects one and
    every options feed supplies one. A block is a day, not an instant.
    """
    return value.date() if isinstance(value, datetime) else value


def build_expiration_ledger(
    quotes: Iterable[LedgerQuote], *, evaluation_date: date | datetime
) -> ExpirationLedger:
    """Build the per-expiration ledger from enriched quotes. Pure, and no I/O.

    Args:
        quotes: Enriched option quotes, each already carrying its root.
        evaluation_date: The session date. A block expiring on or before it
            withholds open interest and cannot be the ``largest`` block.
    """
    evaluation_day = _as_date(evaluation_date)
    totals: dict[tuple[date, str | None], _Totals] = {}
    for quote in quotes:
        key = (_as_date(quote.expiration), quote.root)
        totals.setdefault(key, _Totals()).add(quote)

    total_volume = sum(acc.volume for acc in totals.values())
    blocks = tuple(
        _build_block(expiration, root, acc, total_volume, evaluation_day)
        for (expiration, root), acc in sorted(
            totals.items(), key=lambda item: (item[0][0], item[0][1] or "")
        )
    )
    return ExpirationLedger(
        blocks=blocks,
        front_expiration=blocks[0].expiration_date if blocks else None,
        front_root=blocks[0].root if blocks else None,
        largest=_select_largest(blocks),
        version=LEDGER_SCHEMA_VERSION,
    )


def _build_block(
    expiration: date,
    root: str | None,
    totals: _Totals,
    total_volume: int,
    evaluation_date: date,
) -> ExpirationBlock:
    withheld = expiration <= evaluation_date
    volume = totals.volume
    return ExpirationBlock(
        expiration_date=expiration,
        root=root,
        total_volume=volume,
        volume_share=volume / total_volume if volume else None,
        total_open_interest=None if withheld else totals.open_interest,
        open_interest_withheld_reason=OPEN_INTEREST_WITHHELD_REASON if withheld else None,
        unit=UNIT_LABEL,
    )


def _select_largest(blocks: tuple[ExpirationBlock, ...]) -> LargestBlock | None:
    """Rank only blocks carrying an open-interest total, which excludes 0DTE.

    ``blocks`` arrives sorted by (expiration, root) and max returns the first
    maximal element, so a tie goes to the earlier expiration and then to the
    alphabetically first root. That is the block sort's own tiebreak rather
    than a second copy of it.
    """
    candidates = [b for b in blocks if b.total_open_interest is not None]
    if not candidates:
        return None
    dte1_total = sum(b.total_open_interest for b in candidates)
    winner = max(candidates, key=lambda b: b.total_open_interest)
    return LargestBlock(
        expiration_date=winner.expiration_date,
        root=winner.root,
        total_open_interest=winner.total_open_interest,
        oi_share=winner.total_open_interest / dte1_total if dte1_total else None,
        unit=UNIT_LABEL,
    )

"""Assemble deals into positions.

MetaTrader's history is deals, not trades. A deal is one fill. A trade is a
position: everything sharing a ``position_id``, from the fill that opened it to
the fill that closed it, possibly with scale-ins and partial closes in between.

Two mistakes this module exists to avoid.

**Counting money movements as trades.** An MT5 history contains deposits,
credits, daily commission sweeps, dividends and taxes alongside the fills.
Ingesting them as trades inflates the trade count and corrupts every average.
Only ``DEAL_TYPE_BUY`` and ``DEAL_TYPE_SELL`` are trades.

That is a rule about *structure*, and applying it to the *money* as well was a
separate mistake. Brokers use one of two booking schemes and they are
alternatives: commission either sits on the trade legs, or the legs read zero
and it arrives as its own deal carrying the id of the position it was charged
against. Under the second scheme, dropping that deal overstates every trade by
the whole commission, in the flattering direction, with nothing to show for it
afterwards. So a non-trade deal that carries money and a real position id has
its money folded into that position and stays out of everything else: it is a
charge, not a fill, so it moves no volume, sets no direction and is not counted
in ``deal_count``. Folding is safe under both schemes, because no broker charges
twice.

**Averaging by row instead of by volume.** One lot at 3300 and three at 3320 is
an average entry of 3315, not 3310. The unweighted mean is wrong for every
scaled entry, and it is wrong in a direction that flatters the trade whenever
the trader added into a winner.

**Inventing a position from its closing fill.** A group with no opening fill
carries no evidence of direction or entry price. Reading them off the closing
fill inverts the first and reports the exit as the second, and the resulting row
looks entirely ordinary. Such a group is skipped, loudly. The deals are stored
regardless, so nothing is lost and the position appears as soon as its opening
fill is ingested.

**Averaging over the part of an entry that survived.** The check above catches a
group with *no* opening fill. A group whose opening fills are only partly in the
window passes it and derives a row that looks entirely ordinary: one lot at 3300
and three at 3320 closed at 3400, with the first fill aged out, reports an entry
of 3320 and a completed three-lot trade. The tell is arithmetic and is computed
two lines from where the row is built: a position cannot close more than it
opened. Such a group is skipped too.

**Booking a reversal or a close-by-opposite as an ordinary position.**
``DEAL_ENTRY_INOUT`` closes and reopens in one deal, and ``DEAL_ENTRY_OUT_BY``
closes against an opposite position. Neither is an entry or an exit, so the
fields this module computes are not merely imprecise for them, they are wrong:
a reversed group reports the direction it started with, and a closed-by-opposite
group reports itself as still open with nothing closed. Counting them and
writing the row anyway was the earlier behaviour and it is worse than silence.
These groups are skipped too.

**Merging trades that carry no position id.** A blank id parses as zero, and
every zero groups together, so unrelated trades in unrelated instruments become
one position with their prices averaged. A trade deal without a positive id is
therefore skipped rather than grouped.

The four refusals share one rule: the deals are always stored, so a skip costs
nothing that a later ingest or a richer derivation cannot recover, while a
plausible wrong row cannot be detected once it is written.

One thing this module cannot do on its own, and the caller must. A group stays
derivable right up until the deal that spoils it arrives, so refusing to return
a row is not the same as there being no row: an earlier ingest may already have
written one, and it is now stale rather than absent. Deriving is only half of
it. :mod:`booksmart.journal.ingest` and :mod:`booksmart.journal.rebuild` remove
the rows for ids they considered and this function declined, which is safe
precisely because deals are the source of truth and positions are derived.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from collections.abc import Iterable, Sequence

from .records import (
    DEAL_ENTRY_IN,
    DEAL_ENTRY_OUT,
    DEAL_TYPE_BUY,
    SIMPLE_ENTRY_KINDS,
    TRADE_DEAL_TYPES,
    JournalDeal,
    JournalPosition,
)

logger = logging.getLogger(__name__)

#: Volume tolerance when deciding whether a position is fully closed. Lot sizes
#: are exact to two decimals on every venue here, so this only absorbs float
#: representation error from summing them.
_VOLUME_EPSILON = 1e-9


def derive_positions(deals: Iterable[JournalDeal]) -> list[JournalPosition]:
    """Group deals into positions, oldest first.

    Pass every deal known for the positions concerned, not just the ones that
    arrived in the latest export. A position derived from a partial group is
    wrong in ways that look right, and it would overwrite a correct row.

    Deals that are not trades are dropped, so an account whose history is
    nothing but deposits produces no positions rather than one bogus one.
    """
    groups: dict[tuple[str, str, int], list[JournalDeal]] = defaultdict(list)
    charges: dict[tuple[str, str, int], list[JournalDeal]] = defaultdict(list)
    for deal in deals:
        key = (deal.provider, deal.account, deal.position_id)
        if deal.deal_type in TRADE_DEAL_TYPES:
            groups[key].append(deal)
        elif deal.position_id > 0 and _carries_money(deal):
            charges[key].append(deal)

    positions = []
    derived: set[tuple[str, str, int]] = set()
    incomplete = []
    complex_groups = []
    clipped = []
    unidentified = 0

    for key, group in groups.items():
        position_id = key[2]
        if position_id <= 0:
            unidentified += len(group)
            continue
        if any(d.entry not in SIMPLE_ENTRY_KINDS for d in group):
            complex_groups.append(position_id)
            continue
        if not any(d.entry == DEAL_ENTRY_IN for d in group):
            incomplete.append(position_id)
            continue
        opened = sum(d.volume for d in group if d.entry == DEAL_ENTRY_IN)
        closed = sum(d.volume for d in group if d.entry == DEAL_ENTRY_OUT)
        if closed > opened + _VOLUME_EPSILON:
            clipped.append(position_id)
            continue
        positions.append(
            _position_of(sorted(group, key=_deal_order), charges.get(key, ()))
        )
        derived.add(key)

    stranded = sorted(key[2] for key in charges if key not in derived)

    if incomplete:
        logger.warning(
            "journal.position_without_opening_fill position_ids=%s; no position "
            "row was written for these because their opening fill is not in the "
            "journal, and direction taken from a closing fill would be inverted. "
            "The deals themselves are stored. Widen the export window to recover "
            "them",
            ",".join(str(pid) for pid in sorted(incomplete)),
        )

    if complex_groups:
        logger.warning(
            "journal.position_with_complex_entry position_ids=%s; no position "
            "row was written for these because they contain a reversal "
            "(DEAL_ENTRY_INOUT) or a close against an opposite position "
            "(DEAL_ENTRY_OUT_BY), which this module cannot express as one "
            "entry and one exit. The deals are stored, so these trades are in "
            "the journal as fills and only the assembled row is missing. Any "
            "row an earlier ingest wrote for them is removed by the caller",
            ",".join(str(pid) for pid in sorted(complex_groups)),
        )

    if clipped:
        logger.warning(
            "journal.position_closing_more_than_it_opened position_ids=%s; no "
            "position row was written for these because they close more volume "
            "than the journal has opening fills for, so part of the entry is "
            "outside the export window and any average over what remains is "
            "wrong while looking ordinary. Widen the export window to recover "
            "them",
            ",".join(str(pid) for pid in sorted(clipped)),
        )

    if stranded:
        logger.warning(
            "journal.charge_without_a_position position_ids=%s; these carry "
            "money charged against a position that produced no row, so the "
            "amounts are stored as deals but are in no position total",
            ",".join(str(pid) for pid in stranded),
        )

    if unidentified:
        logger.warning(
            "journal.trade_without_position_id deals=%d; these carry no "
            "position id, so there is nothing to group them by and grouping "
            "them together would average unrelated instruments into one "
            "position. They are stored as deals and assembled into nothing",
            unidentified,
        )

    return sorted(positions, key=lambda p: p.opened_at)


def _deal_order(deal: JournalDeal) -> tuple[object, int, int]:
    """Sort key for the fills of one position.

    ``ts`` alone is second resolution, so two exits in the same second fall back
    to whatever order they arrived in, which for the stored path is a result set
    the database was free to return in any order. ``time_msc`` is carried from
    the export for exactly this, and the ticket settles the remainder.
    """
    return (deal.ts, deal.time_msc, deal.ticket)


def _carries_money(deal: JournalDeal) -> bool:
    """Whether a non-trade deal moves anything that belongs in a position."""
    return bool(deal.commission or deal.swap or deal.fee or deal.profit)


def _position_of(
    group: Sequence[JournalDeal], charges: Sequence[JournalDeal] = ()
) -> JournalPosition:
    first = group[0]
    entries = [d for d in group if d.entry == DEAL_ENTRY_IN]
    exits = [d for d in group if d.entry == DEAL_ENTRY_OUT]

    entry_volume = sum(d.volume for d in entries)
    closed_volume = sum(d.volume for d in exits)
    is_open = closed_volume < entry_volume - _VOLUME_EPSILON

    # The opening fill decides the direction; the closing fill is its opposite
    # and would invert it. ``derive_positions`` guarantees there is one, which is
    # why there is no fallback here: a guessed direction is worse than no row.
    opening = entries[0]
    direction = "long" if opening.deal_type == DEAL_TYPE_BUY else "short"

    last_exit = exits[-1] if exits else None
    closed = last_exit is not None and not is_open

    # Money from the fills plus anything charged against this position on a
    # deal that is not itself a fill. Structure above, money here: the charges
    # are deliberately absent from every field computed before this point.
    money = [*group, *charges]
    gross_profit = sum(d.profit for d in money)
    commission = sum(d.commission for d in money)
    swap = sum(d.swap for d in money)
    fee = sum(d.fee for d in money)

    return JournalPosition(
        provider=first.provider,
        account=first.account,
        position_id=first.position_id,
        product=first.product,
        broker_symbol=first.broker_symbol,
        direction=direction,
        opened_at=opening.ts,
        closed_at=last_exit.ts if closed else None,
        entry_volume=entry_volume,
        closed_volume=closed_volume,
        avg_entry_price=_volume_weighted_price(entries, fallback=opening.price),
        avg_exit_price=_volume_weighted_price(exits) if exits else None,
        is_open=is_open,
        gross_profit=gross_profit,
        commission=commission,
        swap=swap,
        fee=fee,
        # Reported, never estimated: the costs are on the deals themselves.
        net_profit=gross_profit + commission + swap + fee,
        close_reason=last_exit.reason if closed else None,
        close_reason_name=last_exit.reason_name if closed else None,
        deal_count=len(group),
    )


def _volume_weighted_price(
    deals: Sequence[JournalDeal], *, fallback: float = 0.0
) -> float:
    """Mean fill price weighted by volume, which is the only correct mean here."""
    total_volume = sum(d.volume for d in deals)
    if total_volume <= 0:
        return fallback
    return sum(d.price * d.volume for d in deals) / total_volume

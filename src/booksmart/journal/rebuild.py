"""Repair what a stored deal got wrong: its timezone and its product.

This is the command that makes ``ts_raw`` and ``broker_symbol`` worth storing.
The broker's own clock reading and its own symbol are kept on every row
precisely so that a wrong ``JOURNAL_SERVER_TIMEZONE`` or a missing symbol-map
entry is arithmetic to undo rather than a re-export to beg for, but without
something that performs the arithmetic that is a promise and not a capability.
MetaTrader exports a trailing window, so by the time either is found to be wrong
the deals that prove it may no longer be in any file the terminal will write.

The two are the same shape and the module covers both. A hand edit to
``journal_symbol_map`` is documented as the way to correct a mapping, and
without a remap it corrects only trades not yet ingested, which is the half the
operator already has.

What it changes and what it must not:

  * ``ts`` and ``offset_applied_seconds`` are recomputed. They are derived.
  * ``product`` is re-resolved from the current symbol map, which is the runtime
    source of truth. A symbol removed from the map goes back to NULL, because
    the map is what decides and not what it once said.
  * ``ts_raw`` is never touched. It is the broker's own reading and the only
    thing a *second* correction could work from. Neither is ``broker_symbol``,
    for the same reason.
  * ``export_offset_seconds`` and ``export_server_time`` are never touched
    either. They record what the export measured at the time, which stays true
    regardless of what the zone turns out to be.
  * Positions are rebuilt from the corrected deals, because their timestamps and
    products are copied from the fills and would otherwise stay as they were.
  * Positions that no longer derive have their rows removed, so a rebuild cannot
    leave the account half on one clock and half on another.

There is no verification here and there cannot be. The export's recorded offset
is what :mod:`booksmart.journal.normalize` checks a zone against on ingest, and
a rebuild is used exactly when that check passed and was still wrong. The caller
is asserting a zone established some other way, so this refuses an empty one and
otherwise does as it is told.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, replace

from .normalize import TimezoneNotConfigured, offset_seconds, to_utc
from .positions import derive_positions
from .records import TRADE_DEAL_TYPES
from .repository import JournalRepository

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class RebuildResult:
    """What one rebuild touched, for the caller to report."""

    account: str
    timezone_name: str
    deals_updated: int
    deals_moved: int
    symbols_remapped: int
    positions_written: int
    positions_removed: int


async def rebuild_journal(
    *, repository: JournalRepository, account: str, timezone_name: str
) -> RebuildResult:
    """Recompute every stored deal's UTC timestamp under ``timezone_name``."""
    if not timezone_name:
        raise TimezoneNotConfigured(
            "a rebuild needs the timezone to rebuild INTO, and none was given. "
            "There is no default: applying the wrong one here would move every "
            "stored trade to a different hour just as silently as the original "
            "mistake did."
        )

    stored = await repository.load_deals(account)
    if not stored:
        logger.warning(
            "journal.rebuild_found_nothing account=%s; no deals are stored for "
            "this account, so there was nothing to recompute",
            account,
        )
        return RebuildResult(
            account=account,
            timezone_name=timezone_name,
            deals_updated=0,
            deals_moved=0,
            symbols_remapped=0,
            positions_written=0,
            positions_removed=0,
        )

    symbol_map = await repository.load_symbol_map()
    corrected = [
        replace(
            deal,
            ts=to_utc(deal.ts_raw, timezone_name=timezone_name),
            offset_applied_seconds=offset_seconds(timezone_name, deal.ts_raw),
            product=symbol_map.get(deal.broker_symbol),
        )
        for deal in stored
    ]

    moved = sum(
        1 for old, new in zip(stored, corrected, strict=True) if old.ts != new.ts
    )
    remapped = sum(
        1
        for old, new in zip(stored, corrected, strict=True)
        if old.product != new.product
    )
    logger.warning(
        "journal.rebuild account=%s timezone=%s deals=%d moved=%d remapped=%d; "
        "the raw broker clock and symbol are unchanged, so this can be run "
        "again if the zone or the map also turns out to be wrong",
        account,
        timezone_name,
        len(corrected),
        moved,
        remapped,
    )

    deals_updated = await repository.upsert_deals(corrected)
    positions = derive_positions(corrected)
    positions_written = await repository.upsert_positions(positions)

    # Everything this rebuild looked at and could not assemble. A rebuild reads
    # the whole account, so leaving such a row behind strands it on the clock
    # and the map the account has just moved off.
    derived = {position.position_id for position in positions}
    considered = {
        deal.position_id
        for deal in corrected
        if deal.deal_type in TRADE_DEAL_TYPES and deal.position_id > 0
    }
    positions_removed = await repository.delete_positions(
        account, sorted(considered - derived)
    )

    return RebuildResult(
        account=account,
        timezone_name=timezone_name,
        deals_updated=deals_updated,
        deals_moved=moved,
        symbols_remapped=remapped,
        positions_written=positions_written,
        positions_removed=positions_removed,
    )

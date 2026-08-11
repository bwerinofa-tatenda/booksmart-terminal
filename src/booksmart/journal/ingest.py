"""Run one export through the journal: parse, check, map, store.

The order of the steps is the design. Every check that can reject the whole file
runs before anything is written, so a bad export leaves the journal exactly as
it was rather than half-loaded.

  1. parse            is this file even an export?
  2. account guard    is it *this* account's export?
  3. timezone check   does the configured clock agree with the recorded one?
  4. symbol map       seed the defaults, then read the table
  5. normalise        UTC timestamps and products
  6. write deals      the source of truth
  7. derive positions, write what derived and remove what no longer does

Step 3 is called here rather than left to step 5, which repeats it. Seeding the
symbol map is a write, and it used to happen first, so a file rejected for a
disagreeing clock left rows behind and the paragraph above was not true. The
check is pure, so running it twice costs a comparison and buys the invariant.

Step 7 removes as well as writes because a position stops being derivable: the
deal that spoils a group arrives after the group was already assembled and
stored. Deleting derived rows is safe, since the deals in step 6 are what they
are derived from.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

from .config import JournalConfig
from .normalize import check_timezone, normalize_deals
from .parser import parse_export
from .positions import derive_positions
from .records import TRADE_DEAL_TYPES
from .repository import JournalRepository

logger = logging.getLogger(__name__)


class AccountMismatch(ValueError):
    """The export belongs to a different account than the one configured.

    Four MetaTrader terminals share this host and each writes a file of the same
    name in its own data folder. Reading the wrong one would merge somebody
    else's trades into this journal, and every downstream number would be wrong
    without ever looking wrong.
    """


class AccountNotConfigured(ValueError):
    """No account is configured, so the guard above cannot be applied.

    Separate from a mismatch because it is a different mistake with a different
    fix. It is also the more dangerous of the two: an unset ``JOURNAL_ACCOUNT``
    used to skip the check entirely, which turned the one defence against
    reading another terminal's file into something you had to opt into.
    """


@dataclass(frozen=True)
class IngestResult:
    """What one ingest did, for the caller to report."""

    account: str
    server: str
    deals_parsed: int
    deals_written: int
    positions_written: int
    positions_removed: int
    unmapped_symbols: tuple[str, ...]
    server_utc_offset_seconds: int


class JournalIngestor:
    """Loads one export into the journal."""

    def __init__(
        self, *, config: JournalConfig, repository: JournalRepository
    ) -> None:
        self._config = config
        self._repository = repository

    async def ingest_file(self, path: str | Path | None = None) -> IngestResult:
        """Ingest the configured export file, or ``path`` when given."""
        # Checked before ``Path`` is built, because ``Path("")`` is ``.`` and a
        # directory is truthy: the guard as a Path test could never fire and the
        # operator got a permission error on the working directory instead.
        raw = path if path is not None else self._config.export_path
        if not str(raw).strip():
            raise ValueError(
                "no export path: set JOURNAL_EXPORT_PATH or pass one explicitly"
            )
        # cp1252, not UTF-8. The EA opens the file with FILE_ANSI, which writes
        # the system codepage, so a broker comment or company name carrying an
        # accent is a decode error rather than a mangled character.
        return await self.ingest_text(Path(raw).read_text(encoding="cp1252"))

    async def ingest_text(self, text: str) -> IngestResult:
        """Ingest an export's contents."""
        export = parse_export(text)

        expected = self._config.account
        if not expected:
            raise AccountNotConfigured(
                "JOURNAL_ACCOUNT is not set, so this export cannot be checked "
                f"against the account it is meant for. The file names account "
                f"{export.account!r} on server {export.server!r}. Nothing was "
                "written. Set JOURNAL_ACCOUNT to the account this journal is "
                "for; several MetaTrader terminals write a file of the same "
                "name on this host and only this setting tells them apart."
            )
        if export.account != expected:
            raise AccountMismatch(
                f"export is for account {export.account!r} on server "
                f"{export.server!r}, but this journal is configured for account "
                f"{expected!r}. Nothing was written. Check which terminal wrote "
                "the file before changing the configuration."
            )

        # Before the seed, which is a write. ``normalize_deals`` runs the same
        # check again; it is pure, and the invariant is worth the repeat.
        check_timezone(
            timezone_name=self._config.server_timezone,
            server_time=export.server_time,
            recorded_offset_seconds=export.gmt_offset_seconds,
        )

        await self._repository.seed_symbol_map()
        symbol_map = await self._repository.load_symbol_map()

        deals = normalize_deals(
            export,
            timezone_name=self._config.server_timezone,
            symbol_map=symbol_map,
            provider=self._config.provider,
        )

        deals_written = await self._repository.upsert_deals(deals)

        # Derive from what is STORED for these positions, never from this batch
        # alone. The export is a trailing window, so it can carry a position's
        # closing fill without the opening one that gives it a direction.
        touched = {
            deal.position_id
            for deal in deals
            if deal.deal_type in TRADE_DEAL_TYPES
        }
        stored = await self._repository.load_deals_for_positions(
            export.account, sorted(touched)
        )
        positions = derive_positions(stored)
        positions_written = await self._repository.upsert_positions(positions)

        # A group this run considered and declined to derive. Whatever row it
        # had is stale now, and stale is the failure the refusal exists to
        # avoid. Scoped to ``touched``, so nothing outside this run can go.
        derived = {position.position_id for position in positions}
        positions_removed = await self._repository.delete_positions(
            export.account,
            sorted(pid for pid in touched if pid > 0 and pid not in derived),
        )

        # Trades only. A balance deal carries a blank symbol, every account
        # opens with one, and reporting it asks the operator to map "".
        unmapped = tuple(
            sorted(
                {
                    d.broker_symbol
                    for d in deals
                    if d.product is None
                    and d.deal_type in TRADE_DEAL_TYPES
                    and d.broker_symbol
                }
            )
        )
        if unmapped:
            logger.warning(
                "journal.unmapped_symbols symbols=%s; these trades are stored "
                "with no BookSmart product and carry no market context",
                ",".join(unmapped),
            )

        return IngestResult(
            account=export.account,
            server=export.server,
            deals_parsed=len(export.deals),
            deals_written=deals_written,
            positions_written=positions_written,
            positions_removed=positions_removed,
            unmapped_symbols=unmapped,
            server_utc_offset_seconds=export.gmt_offset_seconds,
        )

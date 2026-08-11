"""Load the MT5 journal export into Postgres.

Run from the HOST, not inside a container: ``scripts/`` is not copied into the
Docker image, and the export lives in the MetaTrader terminal's own data folder
on Windows.

    JOURNAL_ACCOUNT=3120445 \\
    JOURNAL_SERVER_TIMEZONE=Europe/Athens \\
    JOURNAL_EXPORT_PATH="$APPDATA/MetaQuotes/Terminal/<id>/MQL5/Files/booksmart_journal_deals.csv" \\
    PYTHONPATH=src python scripts/ingest_journal.py

Or pass the file directly:

    PYTHONPATH=src python scripts/ingest_journal.py --file path/to/export.csv

Re-running is safe. The MT5 deal ticket is stable, so an overlapping export
updates the rows it already wrote rather than duplicating them.

The first run against a new broker will usually stop on the timezone check.
That is the script working: it will print the offset the export recorded, and
you set ``JOURNAL_SERVER_TIMEZONE`` to the IANA zone that matches it. Guessing
here is what silently files every trade into the wrong session.

If a zone turns out to be wrong AFTER trades are already stored, correct it in
the environment and then re-apply it to what is stored:

    JOURNAL_SERVER_TIMEZONE=Europe/Athens \\
    PYTHONPATH=src python scripts/ingest_journal.py --rebuild

That reads no file. It recomputes every stored deal's UTC timestamp from the
broker clock kept on the row, and rebuilds the positions, so a wrong zone is
arithmetic to undo rather than a re-export to hope for. It matters because the
Expert Advisor only exports a trailing window: by the time a zone is found to
be wrong, the deals that prove it may be older than anything MetaTrader will
still write out.
"""

from __future__ import annotations

import argparse
import asyncio
import os
import sys

from booksmart.core.booksmart_data import (
    close_booksmart_data,
    get_bd_session,
    init_booksmart_data,
)
from booksmart.journal import (
    AccountMismatch,
    AccountNotConfigured,
    ClockReadingUnusable,
    JournalConfig,
    JournalIngestor,
    MalformedExport,
    NotAJournalExport,
    TimezoneMismatch,
    TimezoneNotConfigured,
    rebuild_journal,
)
from booksmart.journal import models as journal_models  # noqa: F401  (registers tables)
from booksmart.journal.repository import JournalRepository


def _database_url() -> str:
    url = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL")
    if not url:
        raise SystemExit(
            "DATABASE_URL is not set. Point it at the same Postgres the rest of "
            "BookSmart uses."
        )
    return url


async def _rebuild() -> int:
    config = JournalConfig()
    if not config.account:
        raise SystemExit(
            "JOURNAL_ACCOUNT is not set, and a rebuild has to know whose rows "
            "to recompute."
        )

    await init_booksmart_data(_database_url())
    try:
        result = await rebuild_journal(
            repository=JournalRepository(
                session_factory=get_bd_session, provider=config.provider
            ),
            account=config.account,
            timezone_name=config.server_timezone,
        )
    finally:
        await close_booksmart_data()

    print(f"account          {result.account}")
    print(f"rebuilt into     {result.timezone_name}")
    print(f"deals updated    {result.deals_updated}")
    print(f"deals moved      {result.deals_moved}")
    print(f"symbols remapped {result.symbols_remapped}")
    print(f"positions        {result.positions_written}")
    if result.positions_removed:
        print(
            f"positions removed {result.positions_removed}"
            "  (no longer derivable from the stored deals; the deals remain)"
        )
    print(
        "\nThe broker's own clock reading and symbol on each row are untouched, "
        "so this can be run again if the zone or the symbol map is also wrong."
    )
    return 0


async def _run(export_path: str | None) -> int:
    config = JournalConfig()
    path = export_path or config.export_path
    if not path:
        raise SystemExit(
            "no export to read: pass --file or set JOURNAL_EXPORT_PATH. The "
            "Expert Advisor writes it to the terminal's MQL5\\Files folder."
        )

    await init_booksmart_data(_database_url())
    try:
        ingestor = JournalIngestor(
            config=config,
            repository=JournalRepository(
                session_factory=get_bd_session, provider=config.provider
            ),
        )
        result = await ingestor.ingest_file(path)
    finally:
        await close_booksmart_data()

    offset_hours = result.server_utc_offset_seconds / 3600
    print(f"account          {result.account} on {result.server}")
    print(f"broker clock     {offset_hours:+.2f}h from GMT at export")
    print(f"deals parsed     {result.deals_parsed}")
    print(f"deals written    {result.deals_written}")
    print(f"positions        {result.positions_written}")
    if result.positions_removed:
        print(
            f"positions removed {result.positions_removed}"
            "  (a deal arrived that these can no longer be assembled from; the "
            "row they had described a trade that is not in the deals)"
        )
    if result.unmapped_symbols:
        print(
            "unmapped symbols "
            + ", ".join(result.unmapped_symbols)
            + "  (stored, but with no market context; add them to "
            "journal_symbol_map)"
        )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", dest="file", default=None, help="export CSV path")
    parser.add_argument(
        "--rebuild",
        action="store_true",
        help=(
            "read no file; re-apply JOURNAL_SERVER_TIMEZONE to the deals "
            "already stored and rebuild their positions"
        ),
    )
    args = parser.parse_args()

    try:
        if args.rebuild:
            return asyncio.run(_rebuild())
        return asyncio.run(_run(args.file))
    except FileNotFoundError as exc:
        print(f"export not found: {exc}", file=sys.stderr)
        print(
            "Attach the Expert Advisor to a chart in the ACG terminal and let it "
            "run once; it writes the file on attach.",
            file=sys.stderr,
        )
        return 2
    except (NotAJournalExport, MalformedExport) as exc:
        print(f"{exc}", file=sys.stderr)
        return 2
    except UnicodeDecodeError as exc:
        print(f"the export is not readable as text: {exc}", file=sys.stderr)
        print(
            "The Expert Advisor writes the file with FILE_ANSI, which is this "
            "machine's system codepage, and this script reads it as cp1252. A "
            "terminal running a different codepage needs that changed rather "
            "than the file re-exported.",
            file=sys.stderr,
        )
        return 2
    except (AccountMismatch, AccountNotConfigured) as exc:
        print(f"{exc}", file=sys.stderr)
        return 3
    except (
        TimezoneNotConfigured,
        TimezoneMismatch,
        ClockReadingUnusable,
    ) as exc:
        print(f"{exc}", file=sys.stderr)
        return 4


if __name__ == "__main__":
    raise SystemExit(main())

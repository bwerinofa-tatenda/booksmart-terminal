"""Parse the CSV the journal Expert Advisor writes.

Format, as written by ``services/mt5-journal-ea/TradesExport.mq5``:

    #booksmart_journal_export,v1
    #account=...,server=...,company=...,currency=...
    #server_time=...,gmt_time=...,gmt_offset_seconds=...
    #deals=...,from=...,to=...
    ticket,order_ticket,position_id,time_server,...
    101,201,5001,2026.08.09 10:00:00,...

Lines beginning with ``#`` are metadata, not rows. The row block is ordinary
quoted CSV, so a comma inside a broker comment does not split the record.

This module does no interpretation. It converts text to numbers and leaves the
server timestamps naive; turning those into UTC needs a configured timezone and
is :mod:`booksmart.journal.normalize`'s job.

It is deliberately strict, and the reason is narrow. Every field it reads has a
value that is both legal and wrong: zero commission, ``DEAL_ENTRY_IN``,
``DEAL_REASON_CLIENT``, a complete history. So a missing column, a blank cell,
an unknown format version or a file shorter than its own header claims are all
refusals rather than defaults. Loading such a file would not look like damage
afterwards, which is exactly why it has to fail now.
"""

from __future__ import annotations

import csv
from datetime import datetime

from .records import JournalExport, RawDeal

_MAGIC = "#booksmart_journal_export"
_TIME_FORMAT = "%Y.%m.%d %H:%M:%S"

#: The only layout this module knows how to read. An EA that writes a different
#: one must stop the run rather than be read under these column meanings.
_SUPPORTED_VERSION = "v1"

#: Metadata without which the file cannot be trusted or placed in time.
_REQUIRED_METADATA = ("account", "server_time", "gmt_offset_seconds", "deals")

#: Every column the EA writes. A file missing one of these is not a readable
#: export with a gap; it is a file whose remaining columns cannot be trusted to
#: mean what this parser thinks they mean.
_REQUIRED_COLUMNS = (
    "ticket",
    "order_ticket",
    "position_id",
    "time_server",
    "time_msc",
    "symbol",
    "type",
    "type_name",
    "entry",
    "entry_name",
    "reason",
    "reason_name",
    "volume",
    "price",
    "commission",
    "swap",
    "fee",
    "profit",
    "comment",
)

class NotAJournalExport(ValueError):
    """The file is not this EA's output.

    Worth its own error rather than an empty result: an MT5 account statement
    parsed as an export yields zero deals, which reads as "no trades yet" and
    is the most misleading possible outcome.
    """


class MalformedExport(ValueError):
    """The file is an export but a row or the metadata block will not parse."""


class UnsupportedExportVersion(MalformedExport):
    """The export declares a layout this parser does not know.

    Separate from a malformed file because the operator's action is different:
    the file is fine and this code is behind it.
    """


class IncompleteExport(MalformedExport):
    """The file carries fewer deals than its own header declares.

    The EA writes ``#deals=`` from ``HistoryDealsTotal()`` before it writes a
    single row, so a run that dies part way through leaves a file that parses
    cleanly and is simply short. Read as complete, a dropped closing fill
    reopens a position that is actually closed.
    """


def parse_export(text: str) -> JournalExport:
    """Parse an export into its metadata and deals."""
    lines = text.splitlines()
    if not lines or not lines[0].startswith(_MAGIC):
        raise NotAJournalExport(
            "not a BookSmart journal export: the first line must start with "
            f"{_MAGIC!r}. An MT5 account statement is a different format and "
            "would parse as zero deals."
        )

    version = _version_of(lines[0])
    if version != _SUPPORTED_VERSION:
        raise UnsupportedExportVersion(
            f"export declares format {version!r}, and this parser reads only "
            f"{_SUPPORTED_VERSION!r}. The column meanings may have changed, so "
            "reading it under the old layout could silently mis-file every "
            "field. Update booksmart.journal to match the Expert Advisor."
        )

    meta: dict[str, str] = {}
    header_index: int | None = None

    for index, line in enumerate(lines):
        if line.startswith("#"):
            meta.update(_metadata_of(line))
            continue
        if not line.strip():
            continue
        header_index = index
        break

    if header_index is None:
        raise MalformedExport("export has metadata but no column header")

    missing_meta = [key for key in _REQUIRED_METADATA if not meta.get(key)]
    if missing_meta:
        raise MalformedExport(
            f"export metadata is missing {', '.join(missing_meta)}. Every one of "
            "these is needed to trust the file: whose account it is, when the "
            "clock was read, what that clock said, and how many deals the file "
            "should carry."
        )

    deals = tuple(_deals_of(lines[header_index:]))

    declared = _int_of(meta.get("deals"), "deals")
    if declared != len(deals):
        raise IncompleteExport(
            f"export header declares {declared} deals but the file carries "
            f"{len(deals)}. Nothing was read. The likeliest cause is an export "
            "that stopped part way through, and accepting the short file would "
            "quietly drop trades or reopen a closed position."
        )

    return JournalExport(
        version=version,
        account=meta.get("account", ""),
        server=meta.get("server", ""),
        company=meta.get("company", ""),
        currency=meta.get("currency", ""),
        server_time=_time_of(meta.get("server_time", "")),
        gmt_offset_seconds=_int_of(
            meta.get("gmt_offset_seconds"), "gmt_offset_seconds"
        ),
        declared_deal_count=declared,
        deals=deals,
    )


def _version_of(first_line: str) -> str:
    parts = first_line.lstrip("#").split(",")
    return parts[1].strip() if len(parts) > 1 else ""


def _metadata_of(line: str) -> dict[str, str]:
    """Read one ``#key=value,key=value`` line.

    A value containing a comma splits here and the tail of it is lost.
    ``company`` is free text and often holds one ("FXPRO Financial Services,
    Ltd."), and ``server`` could. Neither is used for anything but display, and
    every field this parser requires is an account number, a currency code, a
    timestamp or an integer, none of which can hold a comma. So the simple split
    truncates a label and never a decision.
    """
    found: dict[str, str] = {}
    for part in line.lstrip("#").split(","):
        key, sep, value = part.partition("=")
        if sep:
            found[key.strip()] = value.strip()
    return found


def _deals_of(block: list[str]):
    reader = csv.DictReader(block)

    present = set(reader.fieldnames or ())
    missing = [name for name in _REQUIRED_COLUMNS if name not in present]
    if missing:
        raise MalformedExport(
            f"export is missing the column(s) {', '.join(missing)}. A missing "
            "column reads as an empty cell on every row, and an empty cell used "
            "to become zero, so the whole file would load with a plausible "
            "wrong value in that field rather than failing."
        )

    for row in reader:
        if not any((value or "").strip() for value in row.values()):
            continue  # a blank line, not a deal
        yield _deal_of(row)


def _deal_of(row: dict[str, str | None]) -> RawDeal:
    try:
        return RawDeal(
            ticket=_int_of(row.get("ticket"), "ticket"),
            order_ticket=_int_of(row.get("order_ticket"), "order_ticket"),
            position_id=_int_of(row.get("position_id"), "position_id"),
            ts_raw=_time_of(row.get("time_server")),
            time_msc=_int_of(row.get("time_msc"), "time_msc"),
            broker_symbol=(row.get("symbol") or "").strip(),
            deal_type=_int_of(row.get("type"), "type"),
            type_name=(row.get("type_name") or "").strip(),
            entry=_int_of(row.get("entry"), "entry"),
            entry_name=(row.get("entry_name") or "").strip(),
            reason=_int_of(row.get("reason"), "reason"),
            reason_name=(row.get("reason_name") or "").strip(),
            volume=_float_of(row.get("volume"), "volume"),
            price=_float_of(row.get("price"), "price"),
            commission=_float_of(row.get("commission"), "commission"),
            swap=_float_of(row.get("swap"), "swap"),
            fee=_float_of(row.get("fee"), "fee"),
            profit=_float_of(row.get("profit"), "profit"),
            comment=(row.get("comment") or ""),
        )
    except MalformedExport:
        # Already precise about which field and why. Wrapping it would bury
        # that under a repr of the whole row.
        raise
    except ValueError as exc:
        raise MalformedExport(f"cannot parse deal row {row!r}: {exc}") from exc


def _int_of(value: str | None, field: str) -> int:
    text = (value or "").strip()
    if not text:
        raise MalformedExport(_blank_message(field))
    return int(text)


def _float_of(value: str | None, field: str) -> float:
    text = (value or "").strip()
    if not text:
        raise MalformedExport(_blank_message(field))
    return float(text)


def _blank_message(field: str) -> str:
    """Why an empty numeric cell is refused instead of defaulted.

    Zero is a real reading in every numeric column here: no commission,
    ``DEAL_ENTRY_IN``, ``DEAL_REASON_CLIENT``, a trade that made nothing. A
    blank that becomes zero is therefore indistinguishable afterwards from a
    genuine one, which is what makes defaulting worse than failing.
    """
    return (
        f"export has an empty {field}, and it cannot be defaulted: zero is a "
        f"real value in that column, so the row would look ordinary and be "
        f"wrong."
    )


def _time_of(value: str | None) -> datetime:
    text = (value or "").strip()
    if not text:
        raise MalformedExport("export is missing a timestamp")
    return datetime.strptime(text, _TIME_FORMAT)

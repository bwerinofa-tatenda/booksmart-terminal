"""Trade journal: the operator's own executed trades, from MetaTrader 5.

This is a different concern from everything else that writes to the database.
``recorder/`` captures the market tape and ``backfill/`` replays history; both
are about what the *market* did. This package is about what the *trader* did,
and the two only meet at the join in ``product``.

Source of the data is an in-terminal Expert Advisor
(``services/mt5-journal-ea/``) which writes closed deal history to a CSV. Python
never connects to MetaTrader and never holds a broker credential; see the plan
in ``docs/trade-journal-pipeline-plan.md`` for why that is a design decision and
not a limitation.
"""

from .config import JournalConfig
from .ingest import (
    AccountMismatch,
    AccountNotConfigured,
    IngestResult,
    JournalIngestor,
)
from .normalize import (
    ClockReadingUnusable,
    TimezoneMismatch,
    TimezoneNotConfigured,
)
from .parser import (
    IncompleteExport,
    MalformedExport,
    NotAJournalExport,
    UnsupportedExportVersion,
)
from .rebuild import RebuildResult, rebuild_journal

__all__ = [
    "AccountMismatch",
    "AccountNotConfigured",
    "ClockReadingUnusable",
    "IncompleteExport",
    "IngestResult",
    "JournalConfig",
    "JournalIngestor",
    "MalformedExport",
    "NotAJournalExport",
    "RebuildResult",
    "TimezoneMismatch",
    "TimezoneNotConfigured",
    "UnsupportedExportVersion",
    "rebuild_journal",
]

"""Trade-journal settings, read from ``JOURNAL_*`` environment variables.

Deliberately not part of :class:`booksmart.config.Settings`. The journal runs
from a host-side script against a CSV on disk; it is not started by
``python -m booksmart`` and has no place in the runtime's configuration graph.

No credential appears here, and none is needed. The Expert Advisor runs inside
a terminal the operator logged in by hand, so nothing in this process ever holds
a broker password.
"""

from __future__ import annotations

from pydantic_settings import BaseSettings


class JournalConfig(BaseSettings):
    """Where the export is, whose account it should be, and what clock it uses."""

    #: Which trading platform produced the export. Part of every primary key.
    provider: str = "mt5"

    #: The account this journal is for. When set, an export from any other
    #: account is refused rather than merged in. Four MetaTrader terminals share
    #: this host, so picking up the wrong file is a live possibility.
    account: str = ""

    #: IANA timezone of the broker's server clock, for example
    #: ``Europe/Athens``. There is no default, because a wrong default here
    #: silently misfiles every trade and a missing one merely stops the run.
    #: Checked on every ingest against the offset the export recorded.
    server_timezone: str = ""

    #: Path to the CSV the Expert Advisor writes, normally
    #: ``<terminal data folder>\MQL5\Files\booksmart_journal_deals.csv``.
    export_path: str = ""

    model_config = {"env_prefix": "JOURNAL_"}

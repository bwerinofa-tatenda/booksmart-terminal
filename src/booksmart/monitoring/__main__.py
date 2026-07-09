"""Allow ``python -m booksmart.monitoring.watchdog`` execution."""

from __future__ import annotations

import asyncio

from .watchdog import run_watchdog

if __name__ == "__main__":
    asyncio.run(run_watchdog())

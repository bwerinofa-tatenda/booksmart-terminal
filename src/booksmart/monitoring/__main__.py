"""Allow ``python -m booksmart.monitoring.watchdog`` execution."""

from __future__ import annotations

import asyncio

from dotenv import load_dotenv

from .watchdog import run_watchdog

if __name__ == "__main__":
    # Mirror main.py's boot: resolve a .env-only BOOKSMART_PROFILE before the
    # watchdog reads it (load_profile_from_env raises without it).
    load_dotenv()
    asyncio.run(run_watchdog())

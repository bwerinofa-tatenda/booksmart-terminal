# Test conftest
"""Pytest configuration and fixtures."""

import os

import pytest


@pytest.fixture(autouse=True)
def _isolate_environ():
    """Snapshot and restore ``os.environ`` around every test.

    Any code path that calls ``load_dotenv()`` (or sets an env var without
    cleaning up) leaks into the shared process environment for the rest of
    the session. A leaked ``RITHMIC_INSTRUMENTS`` / ``NATS_INSTRUMENTS`` value
    silently steers ``ActiveInstrumentProvider`` onto its env-fallback tier,
    which poisoned the instrument-routing tests when they ran later in the
    full suite. Restoring the snapshot keeps every test hermetic regardless
    of ordering.
    """
    saved = dict(os.environ)
    try:
        yield
    finally:
        os.environ.clear()
        os.environ.update(saved)


@pytest.fixture
def event_bus():
    from booksmart.core.event_bus import EventBus

    return EventBus()


@pytest.fixture
async def bd_session():
    """Initialise the ``booksmart_data`` store on in-memory SQLite for a test.

    Binds ``sqlite+aiosqlite://`` (the schema-translated test backend), creates
    every ``booksmart_data`` table, yields the module, and disposes the engine
    afterwards so each test starts from an empty store.
    """
    from booksmart.core import booksmart_data as bd
    from booksmart.core import booksmart_data_models  # noqa: F401 — register models
    from booksmart.core.database import Base

    await bd.init_booksmart_data("sqlite+aiosqlite://")
    engine = bd.get_bd_engine()
    tables = [t for t in Base.metadata.sorted_tables if t.schema == "booksmart_data"]
    async with engine.begin() as conn:
        await conn.run_sync(lambda sync_conn: Base.metadata.create_all(sync_conn, tables=tables))
    try:
        yield bd
    finally:
        await bd.close_booksmart_data()

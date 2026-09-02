# Test conftest
"""Pytest configuration, the test-size taxonomy, and shared fixtures."""

import os
from pathlib import Path

import pytest

SIZES = ("small", "medium", "large")

# Directory defaults, so a size is declared once per tier instead of on 6,299
# tests. Anything not listed is small, which is Google's own default (D497).
DIRECTORY_SIZE = {"integration": "medium", "e2e": "large"}

TIMEOUT_SECONDS = {"small": 30, "medium": 300, "large": 900}

_TESTS_ROOT = Path(__file__).resolve().parent


def size_of(rel_parts: tuple[str, ...], declared: frozenset[str]) -> str:
    """Return the size of a test, given its path under tests/ and its markers.

    Args:
        rel_parts: path components relative to ``tests/``.
        declared: the size markers the test carries, if any.

    Raises:
        ValueError: the test declares more than one size.
    """
    explicit = [size for size in SIZES if size in declared]
    if len(explicit) > 1:
        raise ValueError(f"a test declares more than one size: {sorted(explicit)}")
    if explicit:
        return explicit[0]
    return DIRECTORY_SIZE.get(rel_parts[0] if rel_parts else "", "small")


def pytest_collection_modifyitems(items):
    """Give every test a size marker and the timeout that goes with it."""
    for item in items:
        try:
            rel_parts = Path(item.path).resolve().relative_to(_TESTS_ROOT).parts
        except ValueError:
            rel_parts = ()
        size = size_of(rel_parts, frozenset(m.name for m in item.iter_markers()))
        item.add_marker(getattr(pytest.mark, size))
        if item.get_closest_marker("timeout") is None:
            item.add_marker(pytest.mark.timeout(TIMEOUT_SECONDS[size]))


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

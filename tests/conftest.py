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


# Absorption keys gc-default.yaml deliberately sets away from their WP0 values:
# the two displacement bands, re-tuned from measured tape on 2026-08-25 (P0.2 in
# tasks/absorption-sweep-fix-plan.md — break = p90 anchor-relative excursion,
# hold = p25 final displacement, each scaled to the detector's 45s window). The
# WP0 golden fixture stays a pure record of the pre-template values, so the two
# byte-equivalence gates exclude these keys and assert them directly instead.
# Defined once, here, because both gates must agree on what was changed on
# purpose; two copies would let one gate quietly stop checking.
_GC_RETUNED_BANDS = {"break_band_ticks": 40, "hold_band_ticks": 6}


@pytest.fixture
def assert_absorption_matches_wp0():
    """Compare a resolved GC absorption config against the WP0 golden fixture.

    Every key must be byte-identical except the deliberately re-tuned bands,
    which must equal their new intended values.
    """

    def _assert(resolved: dict, wp0: dict) -> None:
        assert {k: v for k, v in resolved.items() if k not in _GC_RETUNED_BANDS} == {
            k: v for k, v in wp0.items() if k not in _GC_RETUNED_BANDS
        }
        assert {k: resolved[k] for k in _GC_RETUNED_BANDS} == _GC_RETUNED_BANDS

    return _assert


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

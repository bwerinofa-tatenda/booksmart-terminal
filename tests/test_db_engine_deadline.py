"""#152: every Postgres statement carries a deadline.

Both production engines used to set ``pool_size``, ``max_overflow`` and
``pool_pre_ping`` and nothing else, so an asyncpg call had no deadline at all:
``command_timeout`` defaults to ``None``. ``pool_pre_ping`` does not cover this.
It catches a connection that is already dead, by issuing a cheap probe before
handing the connection out; it says nothing about a connection that answers the
probe and then hangs mid-statement. The failure mode that leaves behind is an
await that never returns, which is indistinguishable from a slow product and
survives every restart of everything except the process holding it.

The engine is the right place for the number. Wrapping individual awaits covers
the call sites someone remembered; one number at the engine covers every call
site including the ones added later.

These guards pin the wiring rather than SQLAlchemy's internals. ``connect_args``
is merged into a closure inside the pool creator and is not readable off the
engine afterwards, so the tests spy on the constructor and assert what our own
code passes to it. The spy calls through to the real ``create_async_engine``, so
the engine built here is a real one and a kwarg SQLAlchemy would reject still
fails the test.
"""

from __future__ import annotations

from booksmart.core import booksmart_data, database

PG_URL = "postgresql+asyncpg://user:pw@localhost:5432/booksmart"
SQLITE_URL = "sqlite+aiosqlite:///:memory:"


def _spy_on_engine_factory(monkeypatch, module):
    """Record the kwargs the module passes, and build the real engine anyway."""
    captured: list[dict] = []
    real = module.create_async_engine

    def spy(url, **kwargs):
        captured.append(kwargs)
        return real(url, **kwargs)

    monkeypatch.setattr(module, "create_async_engine", spy)
    return captured


async def test_the_postgres_engine_carries_a_command_deadline(monkeypatch):
    captured = _spy_on_engine_factory(monkeypatch, database)
    try:
        await database.init_postgres(PG_URL)
        assert len(captured) == 1
        connect_args = captured[0].get("connect_args", {})
        assert connect_args.get("command_timeout") == database.PG_COMMAND_TIMEOUT_S
    finally:
        if database._pg_engine is not None:
            await database._pg_engine.dispose()
        database._pg_engine = None
        database._pg_session_factory = None


async def test_the_booksmart_data_engine_carries_the_same_deadline(monkeypatch):
    """The second engine is the one a sweep forgets.

    Two engines reach the same Postgres and only one of them being bounded is
    the state this item exists to end, so the number is asserted to be the same
    object rather than merely equal to a number repeated here.
    """
    captured = _spy_on_engine_factory(monkeypatch, booksmart_data)
    try:
        await booksmart_data.init_booksmart_data(PG_URL)
        assert len(captured) == 1
        connect_args = captured[0].get("connect_args", {})
        assert connect_args.get("command_timeout") == database.PG_COMMAND_TIMEOUT_S
    finally:
        if booksmart_data._bd_engine is not None:
            await booksmart_data._bd_engine.dispose()
        booksmart_data._bd_engine = None
        booksmart_data._bd_session_factory = None


async def test_the_sqlite_test_engine_is_not_given_an_asyncpg_only_kwarg(monkeypatch):
    """``command_timeout`` is an asyncpg connect kwarg and aiosqlite rejects it.

    The whole suite builds this engine, so getting this wrong does not fail one
    test, it fails everything, and the branch is worth its own guard.
    """
    captured = _spy_on_engine_factory(monkeypatch, booksmart_data)
    try:
        await booksmart_data.init_booksmart_data(SQLITE_URL)
        assert len(captured) == 1
        connect_args = captured[0].get("connect_args", {})
        assert "command_timeout" not in connect_args
        assert connect_args.get("check_same_thread") is False
    finally:
        if booksmart_data._bd_engine is not None:
            await booksmart_data._bd_engine.dispose()
        booksmart_data._bd_engine = None
        booksmart_data._bd_session_factory = None


def test_the_deadline_clears_every_deliberate_call_site_bound():
    """An engine deadline below a call-site bound would silently replace it.

    Two reads are deliberately bounded tighter than everything else, at 2.0s for
    the cross-market render and 1.0s for the specialist history block, and both
    degrade gracefully when they fire. If the engine's number were at or below
    those, the engine would raise first and their graceful degrade would become
    unreachable code. So the engine number is a backstop against a hang, not a
    latency budget, and it has to sit above every budget anyone has set.
    """
    from booksmart.ai.orchestrator import _CROSS_CONTEXT_TIMEOUT_S

    specialist_history_bound_s = 1.0
    assert database.PG_COMMAND_TIMEOUT_S > _CROSS_CONTEXT_TIMEOUT_S
    assert database.PG_COMMAND_TIMEOUT_S > specialist_history_bound_s


def test_the_deadline_clears_the_slowest_measured_statement_by_a_wide_margin():
    """Measured 2026-08-12 against production, read-only, hottest instrument.

    The slowest statement of the eight timed was a full 8h aggregate over ESU6
    trades at 177.8ms. The seeder's own paged read, which is the heaviest thing
    the startup path runs, measured 28.5ms cold and 17.4ms warm per page. A
    deadline must clear that tail with room for a cold cache, concurrent write
    load from three product processes, and the WSL2 bind-mount flakiness that
    produced the 2026-07-20 SIGBUS, because a deadline under the natural tail of
    a legitimate query is worse than no deadline at all.

    100x the measured maximum is the floor this pins. It is deliberately a
    floor and not an equality: the number is free to rise if a slower legitimate
    query is found, and only a change that drops it back toward the measured
    tail should fail here.
    """
    slowest_measured_s = 0.1778
    assert database.PG_COMMAND_TIMEOUT_S >= slowest_measured_s * 100

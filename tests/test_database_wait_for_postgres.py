"""Guards for the startup wait that covers an auto-heal restart.

After a `wsl --shutdown` recovery the daemon restarts every container from its
own `restart: unless-stopped` policy, which ignores the compose `depends_on`
graph entirely. Measured 2026-08-13: all eight containers started inside 58 ms
and the product process reached the database 4.3 s before Postgres finished
replaying WAL, so the seed lost its whole warm-up. `init_postgres` cannot catch
that on its own because a SQLAlchemy engine is lazy and never connects.
"""

from __future__ import annotations

import booksmart.core.database as db


async def test_returns_immediately_when_the_server_already_answers(monkeypatch):
    """The `docker compose up` path must not pay for the restart path."""
    calls = {"health": 0, "sleep": 0}

    async def fake_health(*, log_failures: bool = True) -> bool:
        calls["health"] += 1
        return True

    async def fake_sleep(_seconds: float) -> None:
        calls["sleep"] += 1

    monkeypatch.setattr(db, "pg_health_check", fake_health)
    monkeypatch.setattr(db.asyncio, "sleep", fake_sleep)

    assert await db.wait_for_postgres() is True
    assert calls["health"] == 1
    assert calls["sleep"] == 0, "a ready server must not be slept against"


async def test_retries_while_the_database_system_is_starting_up(monkeypatch):
    """The defect: two failures then success must still return ready.

    Collapsing the loop to a single attempt is the mutation this kills.
    """
    calls = {"health": 0, "sleep": 0}

    async def fake_health(*, log_failures: bool = True) -> bool:
        calls["health"] += 1
        return calls["health"] >= 3

    async def fake_sleep(_seconds: float) -> None:
        calls["sleep"] += 1

    monkeypatch.setattr(db, "pg_health_check", fake_health)
    monkeypatch.setattr(db.asyncio, "sleep", fake_sleep)

    assert await db.wait_for_postgres() is True
    assert calls["health"] == 3
    assert calls["sleep"] == 2, "one sleep between each pair of attempts"


async def test_gives_up_at_the_deadline_rather_than_blocking_the_boot(monkeypatch):
    """A server that never arrives must degrade, not hang the process."""
    clock = {"now": 0.0}
    calls = {"health": 0}

    async def fake_health(*, log_failures: bool = True) -> bool:
        calls["health"] += 1
        return False

    async def fake_sleep(seconds: float) -> None:
        clock["now"] += seconds

    monkeypatch.setattr(db, "pg_health_check", fake_health)
    monkeypatch.setattr(db.asyncio, "sleep", fake_sleep)
    monkeypatch.setattr(db.time, "monotonic", lambda: clock["now"])

    assert await db.wait_for_postgres(timeout_s=5.0, interval_s=1.0) is False
    # Bounded by the budget rather than looping forever.
    assert calls["health"] <= 7


async def test_the_wait_does_not_log_a_traceback_per_failed_attempt(monkeypatch):
    """24 s of retries must not print 24 tracebacks at boot."""
    seen: list[bool] = []

    async def fake_health(*, log_failures: bool = True) -> bool:
        seen.append(log_failures)
        return len(seen) >= 2

    async def fake_sleep(_seconds: float) -> None:
        return None

    monkeypatch.setattr(db, "pg_health_check", fake_health)
    monkeypatch.setattr(db.asyncio, "sleep", fake_sleep)

    assert await db.wait_for_postgres() is True
    assert seen == [False, False], "the polling path must stay quiet"


async def test_health_check_still_logs_by_default(monkeypatch):
    """The added keyword must not quieten the existing caller."""

    class Boom:
        async def __aenter__(self):
            raise RuntimeError("down")

        async def __aexit__(self, *_a):
            return False

    monkeypatch.setattr(db, "get_pg_session", lambda: Boom())
    logged: list[str] = []
    monkeypatch.setattr(
        db.logger, "exception", lambda msg, *a, **k: logged.append(msg)
    )

    assert await db.pg_health_check() is False
    assert logged, "monitoring's health gauge still wants the traceback"

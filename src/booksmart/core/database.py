"""Database connectivity: async PostgreSQL/TimescaleDB.

Provides engine factories, session factories, and health checks.
"""

from __future__ import annotations

import asyncio
import logging
import time
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

logger = logging.getLogger(__name__)


# Deadline for every asyncpg statement, in seconds (#152). asyncpg defaults
# ``command_timeout`` to None, so before this an await on a hung connection
# never returned. ``pool_pre_ping`` does not cover that: it detects a connection
# that is already dead, not one that answers the ping and then hangs.
#
# Picked from measurement, 2026-08-12, read-only against production on the
# hottest instrument. Of eight timed statements the slowest was a full 8h
# aggregate over ESU6 trades at 177.8ms; the seeder's paged read, the heaviest
# thing startup runs, was 28.5ms cold and 17.4ms warm per page. 30s is about
# 170x that maximum.
#
# The margin is the point, not slack. This is a backstop against a hang, not a
# latency budget, so it must sit above every deliberate budget or it would raise
# first and make their graceful degrade unreachable: the cross-market render
# bounds itself at 2.0s and the specialist history block at 1.0s. It also has to
# clear a cold cache, concurrent write load from three product processes, and
# the WSL2 bind-mount flakiness behind the 2026-07-20 SIGBUS. A deadline under
# the natural tail of a legitimate query is worse than no deadline.
#
# Migrations are unaffected: alembic/env.py builds its own engine through
# async_engine_from_config and never reaches this one, so a long index build
# cannot be cut short by this number.
PG_COMMAND_TIMEOUT_S = 30.0


# ── SQLAlchemy Base ─────────────────────────────────────────────────────────


class Base(DeclarativeBase):
    """Shared declarative base for all SQLAlchemy models."""



# ── Async PostgreSQL / TimescaleDB ──────────────────────────────────────────


_pg_engine: AsyncEngine | None = None
_pg_session_factory: async_sessionmaker[AsyncSession] | None = None


async def init_postgres(database_url: str) -> AsyncEngine:
    """Create the async PostgreSQL engine and session factory.

    Args:
        database_url: e.g. ``postgresql+asyncpg://user:pass@host:5432/db``
    """
    global _pg_engine, _pg_session_factory

    _pg_engine = create_async_engine(
        database_url,
        echo=False,
        pool_size=10,
        max_overflow=20,
        pool_pre_ping=True,
        connect_args={"command_timeout": PG_COMMAND_TIMEOUT_S},
    )
    _pg_session_factory = async_sessionmaker(
        bind=_pg_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    logger.info("PostgreSQL engine initialised: %s", database_url.split("@")[-1])
    return _pg_engine


def get_pg_engine() -> AsyncEngine:
    if _pg_engine is None:
        raise RuntimeError("PostgreSQL engine not initialised. Call init_postgres() first.")
    return _pg_engine


@asynccontextmanager
async def get_pg_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide an async session that auto-commits on success and rolls back on error."""
    if _pg_session_factory is None:
        raise RuntimeError("PostgreSQL not initialised. Call init_postgres() first.")

    session = _pg_session_factory()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()


async def pg_health_check(*, log_failures: bool = True) -> bool:
    """Return True if the PostgreSQL connection is healthy.

    ``log_failures=False`` is for callers that expect to fail repeatedly and
    handle it themselves, such as :func:`wait_for_postgres` polling a server
    that is still starting. Monitoring keeps the default so its gauge still
    carries the traceback.
    """
    try:
        async with get_pg_session() as session:
            result = await session.execute(text("SELECT 1"))
            return result.scalar() == 1
    except Exception:
        if log_failures:
            logger.exception("PostgreSQL health check failed")
        return False


async def wait_for_postgres(
    *, timeout_s: float = 60.0, interval_s: float = 1.0
) -> bool:
    """Poll until PostgreSQL answers a trivial query, or the budget expires.

    :func:`init_postgres` builds a SQLAlchemy engine, and an engine is lazy: it
    opens no connection, so it succeeds against a server that is still starting
    and every consumer then discovers the truth separately.

    That gap is not hypothetical. After a ``wsl --shutdown`` auto-heal the
    daemon restarts containers from ``restart: unless-stopped``, which ignores
    the compose ``depends_on`` graph, so the product process does not wait for
    the database the way ``docker compose up`` makes it wait. Measured
    2026-08-13: all eight containers started inside 58 ms, GC started 7.2 ms
    after timescaledb, and Postgres accepted connections 23.7 s later. The seed
    ran 4.3 s too early and lost its entire warm-up.

    On the healthy path the first attempt succeeds and this costs one round
    trip. Returns True if the server answered inside the budget.
    """
    deadline = time.monotonic() + timeout_s
    attempts = 0
    while True:
        attempts += 1
        if await pg_health_check(log_failures=False):
            if attempts > 1:
                logger.info("PostgreSQL ready after %d attempts", attempts)
            return True
        if time.monotonic() >= deadline:
            logger.warning(
                "PostgreSQL not ready within %.0fs (%d attempts)",
                timeout_s,
                attempts,
            )
            return False
        await asyncio.sleep(interval_s)


async def close_postgres() -> None:
    global _pg_engine, _pg_session_factory
    if _pg_engine:
        await _pg_engine.dispose()
        _pg_engine = None
        _pg_session_factory = None
        logger.info("PostgreSQL engine disposed")

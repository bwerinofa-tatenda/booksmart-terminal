"""Database connectivity: async PostgreSQL/TimescaleDB.

Provides engine factories, session factories, and health checks.
"""

from __future__ import annotations

import logging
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


# ── SQLAlchemy Base ─────────────────────────────────────────────────────────


class Base(DeclarativeBase):
    """Shared declarative base for all SQLAlchemy models."""

    pass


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


async def pg_health_check() -> bool:
    """Return True if the PostgreSQL connection is healthy."""
    try:
        async with get_pg_session() as session:
            result = await session.execute(text("SELECT 1"))
            return result.scalar() == 1
    except Exception:
        logger.exception("PostgreSQL health check failed")
        return False


async def close_postgres() -> None:
    global _pg_engine, _pg_session_factory
    if _pg_engine:
        await _pg_engine.dispose()
        _pg_engine = None
        _pg_session_factory = None
        logger.info("PostgreSQL engine disposed")

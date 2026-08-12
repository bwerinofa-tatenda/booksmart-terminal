"""Async session layer for the ``booksmart_data`` Postgres schema.

The signal/brief/attempt/level-reaction/options repositories persist their
app-state here (retiring the former SQLite ``options.db``). This module owns a
dedicated async engine + ``async_sessionmaker`` pointed at the same
TimescaleDB database as the raw-data engine (:mod:`booksmart.core.database`),
kept separate so the app-state store can be initialised, degraded, or (in
tests) swapped for an in-memory SQLite independently of the raw-tape engine.

Degraded mode (locked): if :func:`init_booksmart_data` failed or was never
called, :func:`bd_ready` returns ``False`` and every repository short-circuits
to a benign default — writes are no-ops that log once per function, reads
return empty. This mirrors today's ``postgres_ready=False`` behaviour so the
app still boots with the database down.

Tests bind ``sqlite+aiosqlite://`` (an in-memory SQLite on a single shared
connection). SQLite has no ``booksmart_data`` schema, so the engine carries a
``schema_translate_map`` that folds ``booksmart_data`` to the default schema,
and the three ``@compiles`` shims below make the Postgres column types the
models declare (``JSONB``/``DOUBLE_PRECISION``/``BigInteger``+``Identity``)
render as their SQLite equivalents. All three are dialect-scoped to ``sqlite``
and therefore inert on Postgres.
"""

from __future__ import annotations

import json
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy import BigInteger
from sqlalchemy.dialects.postgresql import DOUBLE_PRECISION, JSONB
from sqlalchemy.engine import make_url
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.pool import StaticPool

from .database import PG_COMMAND_TIMEOUT_S

logger = logging.getLogger(__name__)


def _json_serializer(obj) -> str:  # noqa: ANN001
    """Serialize JSONB column values, degrading non-JSON types to ``str``.

    The retired SQLite writers all serialised with ``json.dumps(..., default=str)``
    so timestamps and other non-native values degraded to strings rather than
    failing the write. Wiring the same serializer at the engine level preserves
    that behaviour for every ``JSONB`` column on both backends.
    """
    return json.dumps(obj, default=str)


# ── SQLite type shims (test path only; dialect-scoped, inert on Postgres) ────


@compiles(JSONB, "sqlite")
def _compile_jsonb_sqlite(element, compiler, **kw) -> str:  # noqa: ANN001
    return "JSON"


@compiles(DOUBLE_PRECISION, "sqlite")
def _compile_double_sqlite(element, compiler, **kw) -> str:  # noqa: ANN001
    return "FLOAT"


@compiles(BigInteger, "sqlite")
def _compile_bigint_sqlite(element, compiler, **kw) -> str:  # noqa: ANN001
    # SQLite only auto-increments an ``INTEGER PRIMARY KEY`` (the rowid alias);
    # a ``BIGINT`` PK does not, so an ``Identity()`` id never populates. Render
    # BigInteger as INTEGER on SQLite so the in-memory test tables behave.
    return "INTEGER"


# ── Async engine + session factory ──────────────────────────────────────────


_bd_engine: AsyncEngine | None = None
_bd_session_factory: async_sessionmaker[AsyncSession] | None = None

# Names of repo functions that have already logged a degraded-mode notice
# (log-once-per-function so a database-down boot does not spam the log).
_degraded_logged: set[str] = set()


async def init_booksmart_data(database_url: str) -> AsyncEngine:
    """Create the async engine + session factory for the ``booksmart_data`` store.

    On a SQLite URL (tests) the engine folds the ``booksmart_data`` schema to
    the default via ``schema_translate_map`` and uses a single shared
    connection (``StaticPool``) so an in-memory database survives across
    sessions. On Postgres the schema is used as declared.
    """
    global _bd_engine, _bd_session_factory

    url = make_url(database_url)
    if url.get_backend_name() == "sqlite":
        engine = create_async_engine(
            database_url,
            echo=False,
            poolclass=StaticPool,
            connect_args={"check_same_thread": False},
            json_serializer=_json_serializer,
        )
        engine = engine.execution_options(
            schema_translate_map={"booksmart_data": None}
        )
    else:
        engine = create_async_engine(
            database_url,
            echo=False,
            pool_size=10,
            max_overflow=20,
            pool_pre_ping=True,
            json_serializer=_json_serializer,
            # #152: the same one number as the other engine, imported rather
            # than repeated. Two engines reach the same Postgres and only one of
            # them being bounded is the state this closes.
            connect_args={"command_timeout": PG_COMMAND_TIMEOUT_S},
        )

    _bd_engine = engine
    _bd_session_factory = async_sessionmaker(
        bind=_bd_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    _degraded_logged.clear()

    logger.info("booksmart_data engine initialised: %s", database_url.split("@")[-1])
    return _bd_engine


def get_bd_engine() -> AsyncEngine:
    if _bd_engine is None:
        raise RuntimeError(
            "booksmart_data engine not initialised. Call init_booksmart_data() first."
        )
    return _bd_engine


@asynccontextmanager
async def get_bd_session() -> AsyncGenerator[AsyncSession, None]:
    """Async session that commits on success and rolls back on error."""
    if _bd_session_factory is None:
        raise RuntimeError(
            "booksmart_data not initialised. Call init_booksmart_data() first."
        )

    session = _bd_session_factory()
    try:
        yield session
        await session.commit()
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()


def bd_ready() -> bool:
    """True when the ``booksmart_data`` store is initialised and usable."""
    return _bd_session_factory is not None


def bd_is_sqlite() -> bool:
    """True when the store is backed by SQLite (the in-memory test path).

    SQLite cannot auto-generate a composite-primary-key id (only a sole
    ``INTEGER PRIMARY KEY`` aliases the rowid), so the one composite-PK
    hypertable (``options_strike_data``) supplies its ids explicitly on this
    backend; on Postgres the ``IDENTITY`` populates them.
    """
    return _bd_engine is not None and _bd_engine.dialect.name == "sqlite"


def bd_degraded(func: str) -> None:
    """Log a degraded-mode notice for ``func`` once (best-effort short-circuit)."""
    if func not in _degraded_logged:
        _degraded_logged.add(func)
        logger.warning(
            "booksmart_data not ready — %s degraded (no-op write / empty read)", func
        )


async def close_booksmart_data() -> None:
    global _bd_engine, _bd_session_factory
    if _bd_engine is not None:
        await _bd_engine.dispose()
        _bd_engine = None
        _bd_session_factory = None
        _degraded_logged.clear()
        logger.info("booksmart_data engine disposed")

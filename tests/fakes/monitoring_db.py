"""The arrangement a monitoring collect cycle runs against with no infrastructure.

SQLAlchemy's AsyncSession is a type this repository does not own, so its double
belongs here with a contract test beside it, per tests/fakes/__init__.py. The
patches around it travel with the session because they are one arrangement: a
cycle that reaches the database also reads the market gate and the health check.

Six test modules had built this independently. The session was byte-identical in
all six; the wrappers differed only in whether they accepted a callable gate,
which the union accepts.
"""

from __future__ import annotations

from contextlib import contextmanager
from unittest.mock import AsyncMock, MagicMock, patch


@contextmanager
def monitoring_db(market_open=True):
    """Patch the infrastructure MonitoringService._collect_cycle reads.

    Args:
        market_open: a bool, or a callable taking the cycle's ``now``.

    Yields:
        The session double, so a caller can see what the cycle did with it.
    """
    session = MagicMock()
    # MagicMock base, so session.add() stays synchronous the way the real one is.
    session.flush = AsyncMock()
    session.rollback = AsyncMock()

    ctx = AsyncMock()
    ctx.__aenter__ = AsyncMock(return_value=session)
    ctx.__aexit__ = AsyncMock(return_value=False)

    gate = market_open if callable(market_open) else (lambda *a, **k: market_open)

    with (
        patch(
            "booksmart.monitoring.service.pg_health_check",
            new_callable=AsyncMock,
            return_value=True,
        ),
        patch("booksmart.monitoring.service.get_pg_session", return_value=ctx),
        patch("booksmart.monitoring.service._market_open", side_effect=gate),
    ):
        yield session

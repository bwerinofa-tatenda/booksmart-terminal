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
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from sqlalchemy.ext.asyncio import AsyncSession

# A fixed volume, so the headroom gauges read the same on every host. The real
# call is shutil.disk_usage on /app/data, a container path no dev machine has.
DISK = SimpleNamespace(total=400 * 1024**3, used=100 * 1024**3, free=300 * 1024**3)


@contextmanager
def monitoring_db(market_open=True):
    """Patch the infrastructure MonitoringService._collect_cycle reads.

    Args:
        market_open: a bool, or a callable taking the cycle's ``now``.

    Yields:
        The session double, so a caller can see what the cycle did with it.
        Override ``session.execute`` on it to give a loader a value; the
        default answers every query the way an empty database does.
    """
    # spec, because AsyncSession is not ours: an unconstrained double answers a
    # name the real type lacks, so the test asserts on a path production cannot
    # reach. MagicMock base keeps session.add() synchronous, as the real one is.
    session = MagicMock(spec=AsyncSession)
    session.flush = AsyncMock()
    session.rollback = AsyncMock()

    # scalar_one_or_none() is the only method the service calls on a result, and
    # None is what a real one returns for a query matching no rows. Every caller
    # already guards `is not None`, so this exercises their null branch.
    result = MagicMock()
    result.scalar_one_or_none = MagicMock(return_value=None)
    session.execute = AsyncMock(return_value=result)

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
        # Patched at the call rather than by pointing the path somewhere real,
        # which made a small test read the free space of the host running it.
        patch("booksmart.monitoring.service.shutil.disk_usage", lambda _path: DISK),
    ):
        yield session

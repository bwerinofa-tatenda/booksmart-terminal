"""The confirmed front-month contract: where it is kept, and how boot picks one.

Phase 1 of the volume-crossover roll gate. The gate itself (phase 3) decides
when to move; this module is the memory that makes the decision survive a
restart, plus the boot seed that answers the question before any gate has run.

Seed order, highest first (D8, D10):

1. ``RITHMIC_CONTRACT_OVERRIDE`` -- the operator's pin. Always wins, bypasses
   the gate, and is deliberately NOT written to the table: a persisted pin would
   keep being served through tier 2 after the operator removed it, so the disarm
   would be silently inert.
2. The persisted contract. From the second boot onward this is the answer, and
   it is what stops a restart from re-deciding a roll against a tape that has
   moved.
3. Recorded volume -- the most-traded contract in the most recent session that
   has live tape. Bridge-independent, so it still answers during a Rithmic
   maintenance window.
4. Whatever the provider resolves, which is the pre-existing behaviour and ends
   at a calendar computation that is always available.

Tiers 3 and 4 are derivations and are written down; tier 1 is not, and tier 2 is
already there.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlalchemy import select

from ..feeds.bars.series import SOURCE_LIVE
from .models import ActiveContractModel

if TYPE_CHECKING:
    from ..feeds.bars.repository import BarRepository
    from .active_instrument import ActiveInstrumentProvider

logger = logging.getLogger(__name__)


CONTRACT_SOURCE_OVERRIDE = "override"
CONTRACT_SOURCE_PERSISTED = "persisted"
CONTRACT_SOURCE_RECORDED = "recorded_volume"
CONTRACT_SOURCE_RESOLVED = "resolved"
# Written by the roll gate rather than by the boot seed. It is the only source
# that means "the tape was measured and it disagreed with where we were".
CONTRACT_SOURCE_CROSSOVER = "volume_crossover"

# How far back from the newest live bar the recorded-volume read looks. One day
# rather than the whole lookback, because a window that spans a roll is owned by
# the contract that just died: it held the volume for most of the window and
# would win a sum. Anchoring on the newest live bar is what makes a weekend or a
# holiday harmless -- the window follows the tape rather than the clock.
_RECORDED_SESSION_SPAN_S = 86_400


@dataclass(frozen=True)
class SeededContract:
    """What the boot seed chose, which tier it came from, and whether it stuck."""

    instrument: str
    source: str
    persisted: bool


class ContractStateStore:
    """Read/write boundary for ``active_contract``.

    ``session_factory`` is anything that returns an async context manager
    yielding a session -- both ``async_sessionmaker`` and the runtime's
    ``get_pg_session`` satisfy it, which is the same shape ``BarRepository``
    takes.
    """

    def __init__(self, *, session_factory) -> None:
        self._session_factory = session_factory

    async def load(self, root_symbol: str) -> ActiveContractModel | None:
        """Return the confirmed row for ``root_symbol``, or None if there is none.

        Returns None rather than raising when the database is unavailable: the
        seed's whole purpose is to answer at boot, and a boot that cannot reach
        Postgres still has tiers 3 and 4 below this one.
        """
        stmt = select(ActiveContractModel).where(
            ActiveContractModel.root_symbol == root_symbol
        )
        try:
            async with self._session_factory() as session:
                result = await session.execute(stmt)
                return result.scalar_one_or_none()
        except Exception:
            logger.warning(
                "contract_state.load_failed root=%s", root_symbol, exc_info=True
            )
            return None

    async def save(self, root_symbol: str, instrument: str, *, source: str) -> None:
        """Write ``instrument`` as the confirmed contract for ``root_symbol``.

        Replaces the existing row rather than adding one. ``merge`` is used in
        place of a PostgreSQL ``ON CONFLICT``: this is a once-per-roll write of a
        single row, so the dialect-neutral form costs nothing and keeps the store
        testable against a real engine.
        """
        row = ActiveContractModel(
            root_symbol=root_symbol,
            instrument=instrument,
            source=source,
            confirmed_at=datetime.now(timezone.utc),
        )
        try:
            async with self._session_factory() as session:
                await session.merge(row)
                await session.commit()
        except Exception:
            logger.warning(
                "contract_state.save_failed root=%s instrument=%s",
                root_symbol,
                instrument,
                exc_info=True,
            )


async def recorded_max_volume_contract(
    root_symbol: str,
    exchange: str,
    *,
    bars: "BarRepository",
    now_epoch: int | None = None,
) -> str | None:
    """The most-traded contract of ``root_symbol`` in the last recorded session.

    Two deliberate narrowings, each of which changes the answer:

    **Live tape only.** A history replay writes bars for whichever contract was
    active when the replay ran, and one runs on every startup, so a history row
    is evidence about the replay rather than about the market. A live row is
    proof the feed held that subscription at that moment, which is the question.

    **Anchored on the newest live bar, not on now.** The window is the day ending
    at the last bar the tape actually carries, so a weekend, a holiday or a feed
    outage shortens nothing, and a window that would otherwise stretch back
    across a roll cannot hand back the contract that just died.

    Returns the exchange-qualified instrument, or None when there is no live tape
    for this root at all -- which on a fresh deploy into a dark database is the
    expected answer, and is why tier 4 sits below this.
    """
    now_epoch = now_epoch if now_epoch is not None else int(time.time())
    anchor = await bars.latest_epoch_for_root(
        root_symbol, now_epoch, sources=(SOURCE_LIVE,)
    )
    if anchor is None:
        return None

    # The anchor sets the START of the window; the end stays ``now``. By
    # construction there is no tape after the anchor, so ending there would buy
    # nothing and would put a boundary comparison on the one row that defines
    # the boundary.
    symbol = await bars.resolve_front_month_instrument(
        root_symbol,
        anchor - _RECORDED_SESSION_SPAN_S,
        now_epoch,
        sources=(SOURCE_LIVE,),
    )
    # No test pins the falsy arm and none should pretend to: the anchor row
    # itself satisfies every predicate of the query above -- same root, same
    # source, and it sits inside a window that starts before it and ends after
    # it -- so an empty answer needs the row to be deleted between the two
    # reads. It is one expression rather than a branch for exactly that reason.
    return f"{symbol}:{exchange}" if symbol else None


async def seed_active_contract(
    provider: "ActiveInstrumentProvider",
    *,
    store: ContractStateStore,
    bars: "BarRepository | None" = None,
    now_epoch: int | None = None,
) -> SeededContract:
    """Resolve the contract to start on, persist it if it was derived, prime it.

    Priming matters as much as choosing: ``prime_initial_instrument`` is what
    makes a later bridge push read as a roll rather than as a first observation,
    so a seed that resolves a contract and does not prime it leaves the provider
    believing it has seen nothing.
    """
    root = provider.root_symbol

    if provider.contract_override:
        instrument = provider.contract_override
        logger.info(
            "contract_state.seeded root=%s instrument=%s source=%s",
            root, instrument, CONTRACT_SOURCE_OVERRIDE,
        )
        provider.prime_initial_instrument(instrument)
        return SeededContract(instrument, CONTRACT_SOURCE_OVERRIDE, persisted=False)

    row = await store.load(root)
    if row is not None:
        instrument = str(row.instrument)
        logger.info(
            "contract_state.seeded root=%s instrument=%s source=%s confirmed_at=%s",
            root, instrument, CONTRACT_SOURCE_PERSISTED, row.confirmed_at,
        )
        # The row's stamp is a roll epoch only when a crossover wrote it. Every
        # other source is boot deciding where to START, and their confirmed_at
        # is the moment the seed ran, so passing it on would put D13's marker on
        # a fresh deploy at a time nothing happened -- a line the trader cannot
        # tell from a real roll.
        provider.prime_initial_instrument(
            instrument,
            confirmed_at=(
                row.confirmed_at if row.source == CONTRACT_SOURCE_CROSSOVER else None
            ),
        )
        return SeededContract(instrument, CONTRACT_SOURCE_PERSISTED, persisted=False)

    instrument = None
    source = CONTRACT_SOURCE_RECORDED
    if bars is not None:
        instrument = await recorded_max_volume_contract(
            root, provider.exchange, bars=bars, now_epoch=now_epoch
        )
    if instrument is None:
        instrument = await provider.resolve_active_instrument_async()
        source = CONTRACT_SOURCE_RESOLVED

    logger.info(
        "contract_state.seeded root=%s instrument=%s source=%s",
        root, instrument, source,
    )
    await store.save(root, instrument, source=source)
    provider.prime_initial_instrument(instrument)
    return SeededContract(instrument, source, persisted=True)

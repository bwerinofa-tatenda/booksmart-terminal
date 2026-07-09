"""Part A regression: feed-without-greeks chains persist per-strike Greeks + GEX.

Before the fix, ``run()`` passed the RAW ``chain.quotes`` (delta/gamma/iv None)
to ``insert_snapshot_with_strikes``, so every persisted strike had NULL Greeks
and ``strike_gex(gamma=None, ...) == 0`` — gex_oi/gex_vol all zero, top_5_gex all
0.0, total_gex_vol NULL. The engine now threads the ENRICHED quotes through an
instance stash so the persist path writes the same Greeks the snapshot used.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import AsyncIterator

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.feeds.base import BaseOptionsFeed
from booksmart.options.repository import OptionsRepository
from booksmart.options.types import (
    FeedStatus,
    OptionsChainSnapshot,
    OptionQuote,
    OptionType,
)

SPOT = 3300.0


class _NoGreeksFeed(BaseOptionsFeed):
    """Minimal Rithmic-style feed: provides NO greeks (delta=gamma=iv=None)."""

    def __init__(self, chain: OptionsChainSnapshot) -> None:
        self._chain = chain

    async def connect(self) -> None:  # pragma: no cover - unused by run()
        ...

    async def disconnect(self) -> None:  # pragma: no cover - unused by run()
        ...

    async def fetch_chain(self, underlying: str) -> OptionsChainSnapshot | None:
        return self._chain

    async def subscribe_chain(self, underlying: str) -> None:  # pragma: no cover
        ...

    async def stream(self) -> AsyncIterator[OptionsChainSnapshot]:  # pragma: no cover
        yield self._chain

    def provides_greeks(self) -> bool:
        return False

    def is_streaming(self) -> bool:
        return False

    def is_market_open(self) -> bool:  # pragma: no cover - unused by run()
        return True

    def get_status(self) -> FeedStatus:  # pragma: no cover - unused by run()
        return FeedStatus(
            connected=True,
            streaming=False,
            market_open=True,
            last_update=datetime.now(timezone.utc),
            provider="rithmic",
        )


def _quote(strike: float, option_type: OptionType) -> OptionQuote:
    """A quote with NO greeks (the engine must compute them)."""
    now = datetime.now(timezone.utc)
    return OptionQuote(
        symbol=f"OGQ6 {'C' if option_type == OptionType.CALL else 'P'}{int(strike)}",
        underlying="GCQ6",
        strike=strike,
        expiration=now + timedelta(days=30),
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=100,
        open_interest=200,
        timestamp=now,
        delta=None,
        gamma=None,
        iv=None,
    )


def _chain() -> OptionsChainSnapshot:
    """ATM-centred chain so the computed gamma (and GEX) is non-zero."""
    quotes = [
        _quote(3300.0, OptionType.CALL),
        _quote(3300.0, OptionType.PUT),
        _quote(3250.0, OptionType.PUT),
        _quote(3350.0, OptionType.CALL),
    ]
    return OptionsChainSnapshot(
        underlying="GCQ6",
        spot_price=SPOT,
        quotes=quotes,
        timestamp=datetime.now(timezone.utc),
        provider="rithmic",
    )


@pytest.mark.asyncio
async def test_run_persists_computed_greeks_and_gex(bd_session):
    from sqlalchemy import select

    from booksmart.core.booksmart_data_models import OptionsSnapshotModel

    repo = OptionsRepository()
    engine = OptionsEngine(
        feed=_NoGreeksFeed(_chain()),
        config=OptionsEngineConfig(symbol="GC"),
        repository=repo,
    )
    await engine.run()

    header = await repo.get_latest_snapshot("GC")
    assert header is not None
    snapshot_id = header["id"]

    rows = await repo.get_strikes_by_snapshot(snapshot_id)
    assert rows, "strikes should have been persisted"

    # Greeks were computed and persisted (not NULL) for every strike.
    enriched = [r for r in rows if r["delta"] is not None]
    assert len(enriched) == len(rows)
    assert all(r["gamma"] is not None and r["iv"] is not None for r in rows)
    assert len(enriched) > 0

    # ATM strikes carry non-zero per-strike GEX (was 0 with NULL gamma).
    atm = [r for r in rows if r["strike"] == 3300.0]
    assert atm, "expected ATM strikes in the chain"
    assert all(r["gex_oi"] != 0 for r in atm)
    assert all(r["gex_vol"] != 0 for r in atm)

    # Header top_5_gex has a non-zero entry (was all 0.0).
    assert header["top_5_gex"]
    assert any(entry["gex"] != 0 for entry in header["top_5_gex"])

    # total_gex_vol summed across enriched quotes — persisted, not None, non-zero.
    async with bd_session.get_bd_session() as session:
        model = (
            await session.execute(
                select(OptionsSnapshotModel).where(OptionsSnapshotModel.id == snapshot_id)
            )
        ).scalars().first()
        assert model.total_gex_vol is not None
        assert model.total_gex_vol != 0

    # Greeks were computed ONCE: the persisted gamma equals the engine's stashed
    # enriched-quote gamma (no second enrichment pass on the persist path).
    stashed = {q.symbol: q for q in engine._last_calc_quotes}
    assert stashed, "engine should stash enriched quotes"
    rows_by_strike_type = {(r["strike"], r["option_type"]): r for r in rows}
    for q in engine._last_calc_quotes:
        row = rows_by_strike_type[(q.strike, "call" if q.is_call else "put")]
        assert row["gamma"] == q.gamma
        assert row["delta"] == q.delta
        assert row["iv"] == q.iv

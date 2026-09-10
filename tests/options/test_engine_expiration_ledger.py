"""The ledger is computed by the engine AND survives into the persisted row.

Step 5 of ``tasks/mech-calendar-plan-2026-09-08.md``. Two seams, not one.
``_build_snapshot_data`` is a dict literal projecting named keys, so a key
present on the engine's result dict is dropped on its way to the repository
unless that literal names it too. Step 4's round-trip test hands a hand-built
dict straight to the repository and never walks this path, so nothing else in
the suite can see the gap.

The chain is ordered so its LAST quote is the only one on the front
expiration: dropping the final record then moves the front, which is the
mutation seam for the engine half.
"""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType

NOW = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
FRONT = datetime(2026, 6, 19, 17, 30, tzinfo=timezone.utc)
BACK = datetime(2026, 7, 28, 17, 30, tzinfo=timezone.utc)


class _GreeksFeed:
    def provides_greeks(self) -> bool:
        return True


def _engine() -> OptionsEngine:
    return OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))


def _quote(
    symbol: str,
    strike: float,
    option_type: OptionType,
    expiration: datetime,
    *,
    open_interest: int,
    volume: int,
) -> OptionQuote:
    return OptionQuote(
        symbol=symbol,
        underlying="GC",
        strike=strike,
        expiration=expiration,
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=volume,
        open_interest=open_interest,
        timestamp=NOW,
        gamma=0.01,
    )


def _chain() -> OptionsChainSnapshot:
    return OptionsChainSnapshot(
        underlying="GC",
        spot_price=2000.0,
        quotes=[
            _quote("OGN6 C2000", 2000.0, OptionType.CALL, BACK, open_interest=400, volume=10),
            _quote("OGN6 P1950", 1950.0, OptionType.PUT, BACK, open_interest=200, volume=10),
            _quote("OGM6 C2010", 2010.0, OptionType.CALL, FRONT, open_interest=300, volume=20),
        ],
        timestamp=NOW,
        provider="test",
    )


@pytest.mark.small
def test_the_engine_snapshot_carries_a_ledger_built_from_the_pass_1_records():
    snapshot = _engine()._calculate_from_chain(_chain(), now=NOW)

    ledger = snapshot["expiration_ledger"]
    assert ledger["front_expiration"] == date(2026, 6, 19)
    assert ledger["front_root"] == "OG", "the root comes from extract_option_root(q.symbol)"
    assert [b["expiration_date"] for b in ledger["blocks"]] == [
        date(2026, 6, 19),
        date(2026, 7, 28),
    ]
    front = ledger["blocks"][0]
    assert front["total_open_interest"] == 300
    assert front["total_volume"] == 20


@pytest.mark.small
def test_the_ledger_survives_the_projection_into_the_persisted_row():
    """``_build_snapshot_data`` names its keys, so an unnamed one never persists."""
    engine = _engine()
    snapshot = engine._calculate_from_chain(_chain(), now=NOW)

    row = engine._build_snapshot_data("test", snapshot, {}, NOW, "test")

    assert row["expiration_ledger"] == snapshot["expiration_ledger"]
    assert row["expiration_ledger"]["front_expiration"] == date(2026, 6, 19)

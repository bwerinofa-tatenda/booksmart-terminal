"""A 0DTE bucket with no volume is published unavailable, not OI-weighted.

At or past expiry the expiration ledger withholds open interest as
structurally stale, so borrowing it to weight a 0DTE surface invents a
reading nothing measured. The bucket carries the ledger's own reason instead.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.expiration_ledger import OPEN_INTEREST_WITHHELD_REASON
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType

NOW = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
EXP_0DTE = datetime(2026, 6, 5, 18, 0, tzinfo=timezone.utc)


class _GreeksFeed:
    def provides_greeks(self) -> bool:
        return True


def _quote(option_type: OptionType, *, volume: int) -> OptionQuote:
    return OptionQuote(
        symbol=f"G1R6 {'C' if option_type is OptionType.CALL else 'P'}2000",
        underlying="GC",
        strike=2000.0,
        expiration=EXP_0DTE,
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=volume,
        open_interest=200,
        timestamp=NOW,
        gamma=0.01,
        iv=0.20,
    )


def _zero_dte_bucket(volume: int) -> dict:
    engine = OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))
    chain = OptionsChainSnapshot(
        underlying="GC",
        spot_price=2000.0,
        quotes=[
            _quote(OptionType.CALL, volume=volume),
            _quote(OptionType.PUT, volume=volume),
        ],
        timestamp=NOW,
        provider="test",
    )
    return engine._compute_buckets(chain, now=NOW)["0dte"]


def test_untraded_0dte_is_unavailable_not_oi_weighted() -> None:
    bucket = _zero_dte_bucket(0)
    assert bucket["unavailable_reason"] == OPEN_INTEREST_WITHHELD_REASON
    assert bucket["snapshot"]["total_gex"] == pytest.approx(0.0)


def test_traded_0dte_is_available() -> None:
    bucket = _zero_dte_bucket(50)
    assert bucket["unavailable_reason"] is None
    assert bucket["snapshot"]["gross_gex"] > 0.0

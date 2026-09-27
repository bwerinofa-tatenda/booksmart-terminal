"""SHORT_DATED_OTM spreads over four severities on the product's premium scale.

Each arm sits exactly ON a cut point, so a moved threshold fails here rather
than passing on a value that was never near it. premium = price * size * 100.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from booksmart.options.uoa.config import UOAConfig
from booksmart.options.uoa.detector import UOADetector
from booksmart.options.uoa.types import OptionSide, OptionTrade, Severity

NOW = datetime.now(timezone.utc)


def _trade(price: float) -> OptionTrade:
    return OptionTrade(
        timestamp=NOW,
        symbol="OGZ6 C3000",
        underlying="GC",
        strike=3000.0,
        expiry=NOW,
        option_type=OptionSide.CALL,
        price=price,
        size=100,
        exchange="COMEX",
        delta=0.10,
    )


@pytest.mark.parametrize(
    ("price", "expected"),
    [
        (0.40, Severity.LOW),
        (0.50, Severity.MEDIUM),
        (2.50, Severity.HIGH),
        (7.50, Severity.EXTREME),
    ],
)
def test_short_dated_severity_ladder(price: float, expected: Severity) -> None:
    detector = UOADetector(UOAConfig())
    event = detector.check_short_dated_otm(_trade(price))
    assert event is not None
    assert event.severity is expected


class _StubPremiumBaseline:
    """The one fetcher method `check_short_dated_otm` calls, at a fixed baseline."""

    def __init__(self, baseline: float) -> None:
        self._baseline = baseline

    def _rolling_premium_adv(self, symbol: str) -> float:
        return self._baseline


@pytest.mark.parametrize(
    ("baseline", "expected"),
    [
        (1_000.0, Severity.HIGH),
        (1_000.5, Severity.MEDIUM),
    ],
    ids=["exactly_5x_bumps", "just_under_5x_does_not"],
)
def test_short_dated_rolling_premium_bump(baseline: float, expected: Severity) -> None:
    # price 0.50 x 100 contracts x 100 = 5,000 USD, MEDIUM on the ladder; 5,000 / 1,000 is 5.
    detector = UOADetector(UOAConfig(), adv_fetcher=_StubPremiumBaseline(baseline))
    event = detector.check_short_dated_otm(_trade(0.50))
    assert event is not None
    assert event.severity is expected


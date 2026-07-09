"""Tests for the in-process rolling ADV baseline (D1)."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

from booksmart.options.uoa import OptionSide, OptionTrade, UOADetector
from booksmart.options.uoa.adv_fetcher import ADVFetcher
from booksmart.options.uoa.config import GC_OPTIONS_ADV_SEED_PER_STRIKE

SYMBOL = "OGJ6C2800"


def _make_trade() -> OptionTrade:
    return OptionTrade(
        timestamp=datetime.now(timezone.utc),
        symbol=SYMBOL,
        underlying="GC",
        strike=2800.0,
        expiry=datetime(2026, 4, 17, tzinfo=timezone.utc),
        option_type=OptionSide.CALL,
        price=15.50,
        size=50,
        exchange="COMEX",
    )


def _record_days(fetcher: ADVFetcher, volumes: list[int]) -> None:
    """Record one volume per distinct recent day, newest = today."""
    today = date.today()
    for i, vol in enumerate(volumes):
        fetcher.record_daily_volume(SYMBOL, vol, trade_date=today - timedelta(days=i))


def test_seed_symbol_returns_rolling_mean_after_three_days() -> None:
    """>=3 distinct recorded days -> rolling mean replaces the 500 seed."""
    fetcher = ADVFetcher()
    _record_days(fetcher, [300, 600, 900])  # mean = 600

    assert fetcher.seed_symbol(SYMBOL) == 600.0


def test_seed_symbol_returns_seed_below_three_days() -> None:
    """<3 distinct recorded days -> hardcoded seed."""
    fetcher = ADVFetcher()
    _record_days(fetcher, [300, 600])  # only 2 days

    assert fetcher.seed_symbol(SYMBOL) == float(GC_OPTIONS_ADV_SEED_PER_STRIKE)


def test_record_session_volumes_engages_rolling() -> None:
    """record_session_volumes across 3 days engages the rolling mean."""
    fetcher = ADVFetcher()
    today = date.today()
    for i, vol in enumerate([1000, 2000, 3000]):
        fetcher.record_session_volumes({SYMBOL: vol}, trade_date=today - timedelta(days=i))

    assert fetcher.seed_symbol(SYMBOL) == 2000.0


def test_get_adv_falls_back_to_rolling_when_no_baseline() -> None:
    """get_adv with no baseline returns the rolling-or-seed value."""
    fetcher = ADVFetcher()
    _record_days(fetcher, [300, 600, 900])

    assert fetcher.get_adv(SYMBOL) == 600.0


def test_reset_session_refreshes_state_adv_from_fetcher() -> None:
    """reset_session re-seeds state.adv from the fetcher's rolling baseline."""
    fetcher = ADVFetcher()
    detector = UOADetector(adv_fetcher=fetcher)

    # First sight of the symbol latches the stale 500 seed (no rolling data yet).
    detector.process_trade(_make_trade())
    state = detector._symbol_states[SYMBOL]
    assert state.adv == float(GC_OPTIONS_ADV_SEED_PER_STRIKE)

    # Now 3 days of volumes accumulate; reset should pick up the rolling mean.
    _record_days(fetcher, [300, 600, 900])
    detector.reset_session()

    assert detector._symbol_states[SYMBOL].adv == 600.0
    assert detector._adv_cache[SYMBOL] == 600.0

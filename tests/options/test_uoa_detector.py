"""Unit tests for UOA (Unusual Options Activity) detector."""

from __future__ import annotations

import logging
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.options.uoa import (
    CALIBRATED_UOA_CONFIG,
    BlockTradeThresholds,
    Moneyness,
    OptionSide,
    OptionTrade,
    Severity,
    TradeSide,
    UOAConfig,
    UOADetector,
    UOASignalType,
    VolumeThresholds,
)
from booksmart.options.uoa import detector as uoa_detector

# ── Fixtures ────────────────────────────────────────────────────────────────


@pytest.fixture
def detector() -> UOADetector:
    """Create a detector with default config."""
    return UOADetector()


@pytest.fixture
def custom_config() -> UOAConfig:
    """Create a custom config for testing."""
    return UOAConfig(
        volume_oi_ratio_threshold=2.0,
        volume=VolumeThresholds(
            low_multiplier=2.0,
            medium_multiplier=5.0,
            high_multiplier=10.0,
            extreme_multiplier=50.0,
        ),
        block=BlockTradeThresholds(
            min_premium_usd=50_000.0,
            extreme_premium_usd=500_000.0,
        ),
    )


@pytest.fixture
def sample_trade() -> OptionTrade:
    """Create a sample option trade."""
    return OptionTrade(
        timestamp=datetime.now(timezone.utc),
        symbol="OGJ6C2800",
        underlying="GC",
        strike=2800.0,
        expiry=datetime(2026, 4, 17, tzinfo=timezone.utc),
        option_type=OptionSide.CALL,
        price=15.50,
        size=50,
        exchange="COMEX",
        delta=0.45,
        bid=15.40,
        ask=15.60,
    )


def make_trade(
    symbol: str = "OGJ6C2800",
    size: int = 50,
    price: float = 15.50,
    delta: float | None = 0.45,
    exchange: str = "COMEX",
    bid: float | None = 15.40,
    ask: float | None = 15.60,
    timestamp: datetime | None = None,
    expiry: datetime | None = None,
    strike: float = 2800.0,
    option_type: OptionSide = OptionSide.CALL,
    underlying_price: float | None = None,
    source_trade_id: str | None = None,
) -> OptionTrade:
    """Helper to create trades with custom parameters."""
    return OptionTrade(
        timestamp=timestamp or datetime.now(timezone.utc),
        symbol=symbol,
        underlying="GC",
        strike=strike,
        expiry=expiry or datetime(2026, 4, 17, tzinfo=timezone.utc),
        option_type=option_type,
        price=price,
        size=size,
        exchange=exchange,
        delta=delta,
        bid=bid,
        ask=ask,
        underlying_price=underlying_price,
        source_trade_id=source_trade_id,
    )


def _clear_spike_latch(detector: UOADetector, symbol: str) -> None:
    """Reset a symbol's volume-spike storm latch so a direct check re-evaluates.

    ``process_trade`` now emits a volume spike inline (and latches it) as volume
    accumulates, so a subsequent direct ``check_volume_spike`` would otherwise be
    suppressed by the latch. Tests that assert the isolated severity clear it.
    """
    state = detector._symbol_states.get(symbol)
    if state is not None:
        state.last_spike_tier = 0
        state.last_spike_mult = 0.0


# ── replayed-print guard (#133) ─────────────────────────────────────────────

_REPLAY_ID = "OGJ6C2800:1785327430:825082"


def _block_print(
    source_trade_id: str | None = _REPLAY_ID,
    size: int = 50,
    price: float = 150.0,
) -> OptionTrade:
    """One print that trips BLOCK_TRADE and nothing else.

    750,000 of premium (150.00 x 50 x 100) clears the 500,000 block floor, and
    the expiry is a year out so short-dated OTM cannot fire. No ADV is seeded,
    so the volume spike has a zero denominator and stays silent. Exactly one
    event, which is what makes "the second call returned nothing" unambiguous.
    """
    ts = datetime(2026, 7, 29, 13, 30, tzinfo=timezone.utc)
    return make_trade(
        size=size,
        price=price,
        timestamp=ts,
        expiry=ts + timedelta(days=365),
        source_trade_id=source_trade_id,
    )


class TestReplayedPrintIsDeclined:
    """A re-subscription republishes a symbol's most recent print (#133/D143).

    The tape table has always declined it -- options_trades is UNIQUE on
    (ts, symbol, trade_id) where trade_id is the same symbol:ssboe:usecs recipe
    -- and the detector was the one path that did not.
    """

    def test_a_replayed_print_produces_no_second_event(self, detector: UOADetector) -> None:
        first = detector.process_trade(_block_print())
        second = detector.process_trade(_block_print())

        assert [e.signal_type for e in first] == [UOASignalType.BLOCK_TRADE]
        assert second == []

    def test_a_replayed_print_does_not_double_count_session_volume(
        self, detector: UOADetector
    ) -> None:
        """The state mutation runs before every check, so a replay inflated the
        spike denominator as well as duplicating the row."""
        detector.process_trade(_block_print())
        detector.process_trade(_block_print())

        # 50 is the size of ONE print, not a multiple of anything the code reads.
        assert detector.get_session_volumes()["OGJ6C2800"] == 50

    def test_a_distinct_fill_in_the_same_microsecond_is_not_dropped(
        self, detector: UOADetector
    ) -> None:
        """Two real fills of one option CAN share symbol:ssboe:usecs -- CME
        reports it routinely -- so size and price are part of the identity."""
        first = detector.process_trade(_block_print(size=50))
        second = detector.process_trade(_block_print(size=60))

        assert len(first) == 1
        assert len(second) == 1
        assert detector.get_session_volumes()["OGJ6C2800"] == 110

    def test_a_print_at_the_same_size_but_a_different_price_is_not_dropped(
        self, detector: UOADetector
    ) -> None:
        assert len(detector.process_trade(_block_print(price=150.0))) == 1
        assert len(detector.process_trade(_block_print(price=151.0))) == 1

    def test_a_print_without_an_id_is_never_dropped(self, detector: UOADetector) -> None:
        """Every row before 2026-07-08 carries a NULL source_trade_id, and the
        snapshot adapter still does. The guard must fail OPEN there rather than
        collapse an entire era's identical prints into one."""
        first = detector.process_trade(_block_print(source_trade_id=None))
        second = detector.process_trade(_block_print(source_trade_id=None))

        assert len(first) == 1
        assert len(second) == 1
        assert detector.get_session_volumes()["OGJ6C2800"] == 100

    def test_the_guard_is_bounded_and_eviction_fails_open(
        self, detector: UOADetector, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        """Past the cap the oldest id is forgotten, and a forgotten print is
        processed again rather than dropped forever. Failing open is the safe
        direction: the worst case is today's behaviour for that one print."""
        monkeypatch.setattr(uoa_detector, "_SEEN_TRADES_MAX", 3)
        ids = [f"OGJ6C2800:178532743{i}:1" for i in range(4)]

        for tid in ids:
            assert len(detector.process_trade(_block_print(source_trade_id=tid))) == 1

        # The fourth insert pushed the first id out, so it is unknown again.
        assert len(detector.process_trade(_block_print(source_trade_id=ids[0]))) == 1
        # ...while an id still inside the window is declined.
        assert detector.process_trade(_block_print(source_trade_id=ids[3])) == []

    def test_reset_session_clears_the_guard(self, detector: UOADetector) -> None:
        """Ids embed an absolute epoch second so they cannot recur across days;
        clearing at the session boundary reclaims the memory."""
        detector.process_trade(_block_print())
        assert detector.process_trade(_block_print()) == []

        detector.reset_session()

        assert len(detector.process_trade(_block_print())) == 1

    def test_declined_replays_are_counted(self, detector: UOADetector) -> None:
        """A silent drop with no counter is the defect this codebase has already
        paid for twice (D141, #121)."""
        assert detector.replayed_trades_declined == 0

        detector.process_trade(_block_print())
        detector.process_trade(_block_print())
        detector.process_trade(_block_print())

        assert detector.replayed_trades_declined == 2


# ── UOAEvent Tests ──────────────────────────────────────────────────────────


class TestOptionTrade:
    """Tests for OptionTrade dataclass."""

    def test_premium_calculation(self, sample_trade: OptionTrade) -> None:
        """Premium should be price * size * 100."""
        expected = 15.50 * 50 * 100  # $77,500
        assert sample_trade.premium == expected

    def test_trade_side_buy(self) -> None:
        """Trade at ask should be classified as BUY."""
        trade = make_trade(price=15.60, bid=15.40, ask=15.60)
        assert trade.trade_side == TradeSide.BUY

    def test_trade_side_sell(self) -> None:
        """Trade at bid should be classified as SELL."""
        trade = make_trade(price=15.40, bid=15.40, ask=15.60)
        assert trade.trade_side == TradeSide.SELL

    def test_trade_side_above_mid_is_buy(self) -> None:
        """Trade above mid should be classified as BUY."""
        trade = make_trade(price=15.55, bid=15.40, ask=15.60)  # mid = 15.50
        assert trade.trade_side == TradeSide.BUY

    def test_trade_side_below_mid_is_sell(self) -> None:
        """Trade below mid should be classified as SELL."""
        trade = make_trade(price=15.45, bid=15.40, ask=15.60)  # mid = 15.50
        assert trade.trade_side == TradeSide.SELL

    def test_trade_side_unknown_no_quotes(self) -> None:
        """Trade without bid/ask should be UNKNOWN."""
        trade = make_trade(bid=None, ask=None)
        assert trade.trade_side == TradeSide.UNKNOWN

    def test_trade_side_aggressor_takes_precedence_over_bidask(self) -> None:
        """An explicit aggressor overrides bid/ask inference, even when they disagree."""
        # Price at the bid would infer SELL, but the exchange says BUY.
        trade = make_trade(price=15.40, bid=15.40, ask=15.60)
        trade.aggressor = TradeSide.BUY
        assert trade.trade_side == TradeSide.BUY

    def test_trade_side_aggressor_sell(self) -> None:
        """Aggressor SELL is returned without bid/ask context."""
        trade = make_trade(bid=None, ask=None)
        trade.aggressor = TradeSide.SELL
        assert trade.trade_side == TradeSide.SELL

    def test_trade_side_falls_back_to_bidask_when_no_aggressor(self) -> None:
        """With aggressor None the bid/ask inference still applies."""
        trade = make_trade(price=15.60, bid=15.40, ask=15.60)
        assert trade.aggressor is None
        assert trade.trade_side == TradeSide.BUY


# ── Volume Spike Detection Tests ────────────────────────────────────────────


class TestVolumeSpike:
    """Tests for volume spike detection."""

    def test_no_spike_below_threshold(self, detector: UOADetector) -> None:
        """Volume below 1.5x ADV should not trigger."""
        detector.set_adv("OGJ6C2800", 1000.0)

        # Process trades totaling 1000 (1.0x ADV)
        for _ in range(20):
            trade = make_trade(size=50)
            detector.process_trade(trade)

        event = detector.check_volume_spike("OGJ6C2800")
        assert event is None

    def test_low_severity_spike(self, detector: UOADetector) -> None:
        """Volume 1.5-9x ADV should be LOW severity."""
        detector.set_adv("OGJ6C2800", 1000.0)

        # Process trades totaling 5000 (5x ADV)
        for _ in range(100):
            trade = make_trade(size=50)
            detector.process_trade(trade)

        _clear_spike_latch(detector, "OGJ6C2800")
        event = detector.check_volume_spike("OGJ6C2800")
        assert event is not None
        assert event.signal_type == UOASignalType.VOLUME_SPIKE
        assert event.severity == Severity.LOW
        assert 1.5 <= event.volume_vs_adv < 9.0

    def test_medium_severity_spike(self, detector: UOADetector) -> None:
        """Volume 9-25x ADV should be MEDIUM severity."""
        detector.set_adv("OGJ6C2800", 1000.0)

        # Process trades totaling 12000 (12x ADV)
        for _ in range(240):
            trade = make_trade(size=50)
            detector.process_trade(trade)

        _clear_spike_latch(detector, "OGJ6C2800")
        event = detector.check_volume_spike("OGJ6C2800")
        assert event is not None
        assert event.severity == Severity.MEDIUM
        assert 9.0 <= event.volume_vs_adv < 25.0

    def test_high_severity_spike(self, detector: UOADetector) -> None:
        """Volume 25-40x ADV should be HIGH severity."""
        detector.set_adv("OGJ6C2800", 100.0)

        # Process trades totaling 3000 (30x ADV)
        for _ in range(60):
            trade = make_trade(size=50)
            detector.process_trade(trade)

        _clear_spike_latch(detector, "OGJ6C2800")
        event = detector.check_volume_spike("OGJ6C2800")
        assert event is not None
        assert event.severity == Severity.HIGH
        assert 25.0 <= event.volume_vs_adv < 40.0

    def test_extreme_severity_spike(self, detector: UOADetector) -> None:
        """Volume >40x ADV should be EXTREME severity."""
        detector.set_adv("OGJ6C2800", 50.0)

        # Process trades totaling 2500 (50x ADV)
        for _ in range(50):
            trade = make_trade(size=50)
            detector.process_trade(trade)

        _clear_spike_latch(detector, "OGJ6C2800")
        event = detector.check_volume_spike("OGJ6C2800")
        assert event is not None
        assert event.severity == Severity.EXTREME
        assert event.volume_vs_adv >= 40.0

    def test_no_adv_no_spike(self, detector: UOADetector) -> None:
        """Without ADV baseline, no spike should be detected."""
        # Don't set ADV
        for _ in range(100):
            trade = make_trade(size=50)
            detector.process_trade(trade)

        event = detector.check_volume_spike("OGJ6C2800")
        assert event is None

    def test_premium_is_sum_of_execution_premiums(self, detector: UOADetector) -> None:
        """Volume spike premium should be the sum of actual trade premiums."""
        detector.set_adv("OGJ6C2800", 1000.0)

        # Feed several trades, all below the block premium threshold.
        prices = [10.0, 12.0, 15.0, 8.0, 11.0]
        expected_premium = 0.0
        for price in prices * 40:  # 200 trades, 10000 contracts (10x ADV)
            trade = make_trade(size=50, price=price)
            detector.process_trade(trade)
            expected_premium += price * 50 * 100

        _clear_spike_latch(detector, "OGJ6C2800")
        event = detector.check_volume_spike("OGJ6C2800")
        assert event is not None
        assert event.signal_type == UOASignalType.VOLUME_SPIKE
        assert event.premium == pytest.approx(expected_premium)


# ── Block Trade Detection Tests ─────────────────────────────────────────────


@pytest.fixture
def calibrated_detector() -> UOADetector:
    """Detector using the production calibration (block 100k/2M, premium-only)."""
    return UOADetector(CALIBRATED_UOA_CONFIG)


class TestBlockTrade:
    """Tests for block trade detection (premium-only, calibrated thresholds)."""

    def test_block_medium(self, calibrated_detector: UOADetector) -> None:
        """$120k premium should be a MEDIUM block."""
        # 80 contracts * $15 * 100 = $120,000
        trade = make_trade(size=80, price=15.0)
        event = calibrated_detector.check_block_trade(trade)

        assert event is not None
        assert event.signal_type == UOASignalType.BLOCK_TRADE
        assert event.premium == 120_000
        assert event.severity == Severity.MEDIUM

    def test_block_high(self, calibrated_detector: UOADetector) -> None:
        """$600k premium should be a HIGH block."""
        # 100 contracts * $60 * 100 = $600,000
        trade = make_trade(size=100, price=60.0)
        event = calibrated_detector.check_block_trade(trade)

        assert event is not None
        assert event.premium == 600_000
        assert event.severity == Severity.HIGH

    def test_block_extreme(self, calibrated_detector: UOADetector) -> None:
        """$2.5M premium should be an EXTREME block."""
        # 500 contracts * $50 * 100 = $2,500,000
        trade = make_trade(size=500, price=50.0)
        event = calibrated_detector.check_block_trade(trade)

        assert event is not None
        assert event.premium == 2_500_000
        assert event.severity == Severity.EXTREME

    def test_block_boundary_min_premium_is_medium(self, calibrated_detector: UOADetector) -> None:
        """Premium exactly at the $100k floor should be a MEDIUM block."""
        # 100 contracts * $10 * 100 = $100,000
        trade = make_trade(size=100, price=10.0)
        event = calibrated_detector.check_block_trade(trade)

        assert event is not None
        assert event.premium == 100_000
        assert event.severity == Severity.MEDIUM

    def test_block_boundary_high_threshold(self, calibrated_detector: UOADetector) -> None:
        """Premium exactly at $500k (5x min) should be HIGH."""
        # 100 contracts * $50 * 100 = $500,000
        trade = make_trade(size=100, price=50.0)
        event = calibrated_detector.check_block_trade(trade)

        assert event is not None
        assert event.premium == 500_000
        assert event.severity == Severity.HIGH

    def test_block_boundary_extreme_threshold(self, calibrated_detector: UOADetector) -> None:
        """Premium exactly at $2M should be EXTREME."""
        # 200 contracts * $100 * 100 = $2,000,000
        trade = make_trade(size=200, price=100.0)
        event = calibrated_detector.check_block_trade(trade)

        assert event is not None
        assert event.premium == 2_000_000
        assert event.severity == Severity.EXTREME

    def test_no_block_below_premium(self, calibrated_detector: UOADetector) -> None:
        """Premium below the floor should not be a block."""
        # 20 contracts * $5 * 100 = $10,000
        trade = make_trade(size=20, price=5.0)
        event = calibrated_detector.check_block_trade(trade)

        assert event is None

    def test_size_alone_does_not_trigger_block(self, calibrated_detector: UOADetector) -> None:
        """Large contract count with sub-floor premium is no longer a block."""
        # 200 contracts * $4.50 * 100 = $90,000 (< $100k floor)
        trade = make_trade(size=200, price=4.50)
        event = calibrated_detector.check_block_trade(trade)

        assert event is None

    def test_block_trade_side_preserved(self, calibrated_detector: UOADetector) -> None:
        """Block trade should preserve inferred trade side."""
        trade = make_trade(size=100, price=50.60, bid=50.40, ask=50.60)
        event = calibrated_detector.check_block_trade(trade)

        assert event is not None
        assert event.trade_side == TradeSide.BUY


# ── Short-Dated OTM Detection Tests ─────────────────────────────────────────


class TestShortDatedOTM:
    """Tests for short-dated OTM detection (wired via process_trade)."""

    def test_short_dated_otm_delta_path(self, detector: UOADetector) -> None:
        """OTM option expiring in 2 days should trigger via the delta path."""
        expiry = datetime.now(timezone.utc) + timedelta(days=1)
        trade = make_trade(delta=0.15, size=50, expiry=expiry)

        event = detector.check_short_dated_otm(trade)

        assert event is not None
        assert event.signal_type == UOASignalType.SHORT_DATED_OTM
        assert event.dte <= 2
        assert event.moneyness == Moneyness.OTM

    def test_no_short_dated_far_expiry(self, detector: UOADetector) -> None:
        """Option expiring in 10 days should not trigger."""
        expiry = datetime.now(timezone.utc) + timedelta(days=10)
        trade = make_trade(delta=0.15, size=50, expiry=expiry)

        event = detector.check_short_dated_otm(trade)
        assert event is None

    def test_no_short_dated_itm_delta(self, detector: UOADetector) -> None:
        """High-delta (ITM) option should not trigger even if short-dated."""
        expiry = datetime.now(timezone.utc) + timedelta(days=1)
        trade = make_trade(delta=0.70, size=50, expiry=expiry)

        event = detector.check_short_dated_otm(trade)
        assert event is None

    def test_short_dated_delta_boundary(self, detector: UOADetector) -> None:
        """Delta exactly at max_delta emits; just above does not."""
        expiry = datetime.now(timezone.utc) + timedelta(days=1)

        at_boundary = make_trade(delta=0.30, size=50, expiry=expiry)
        assert detector.check_short_dated_otm(at_boundary) is not None

        above = make_trade(delta=0.31, size=50, expiry=expiry)
        assert detector.check_short_dated_otm(above) is None

    def test_short_dated_minimum_size(self, detector: UOADetector) -> None:
        """Trades below min_contracts should not trigger."""
        expiry = datetime.now(timezone.utc) + timedelta(days=1)
        trade = make_trade(delta=0.15, size=5, expiry=expiry)

        event = detector.check_short_dated_otm(trade)
        assert event is None

    def test_short_dated_via_process_trade_strike_fallback(
        self, calibrated_detector: UOADetector
    ) -> None:
        """15-lot 1-DTE call, strike 3.5% above spot, no delta -> SHORT_DATED_OTM."""
        expiry = datetime.now(timezone.utc) + timedelta(days=1)
        trade = make_trade(
            size=15,
            price=1.0,  # $1,500 premium, well below block floor
            delta=None,
            bid=None,
            ask=None,
            expiry=expiry,
            strike=2070.0,
            underlying_price=2000.0,  # strike/spot = 1.035 > 1.03 => OTM call
        )

        events = calibrated_detector.process_trade(trade)

        assert events
        event = next(e for e in events if e.signal_type == UOASignalType.SHORT_DATED_OTM)
        assert event.moneyness == Moneyness.OTM

    def test_short_dated_strike_near_spot_no_event(
        self, calibrated_detector: UOADetector
    ) -> None:
        """Same trade but strike near spot (ATM) -> no short-dated event."""
        expiry = datetime.now(timezone.utc) + timedelta(days=1)
        trade = make_trade(
            size=15,
            price=1.0,
            delta=None,
            bid=None,
            ask=None,
            expiry=expiry,
            strike=2000.0,
            underlying_price=2000.0,  # ratio 1.0 => ATM, not OTM
        )

        events = calibrated_detector.process_trade(trade)
        assert events == []

    def test_short_dated_no_delta_no_spot_no_event(
        self, calibrated_detector: UOADetector
    ) -> None:
        """Delta None and underlying_price None cannot confirm OTM -> no event."""
        expiry = datetime.now(timezone.utc) + timedelta(days=1)
        trade = make_trade(
            size=15,
            price=1.0,
            delta=None,
            bid=None,
            ask=None,
            expiry=expiry,
            strike=2070.0,
            underlying_price=None,
        )

        events = calibrated_detector.process_trade(trade)
        assert events == []

    def test_short_dated_below_min_contracts_via_process_trade(
        self, calibrated_detector: UOADetector
    ) -> None:
        """Size below min_contracts -> no short-dated event."""
        expiry = datetime.now(timezone.utc) + timedelta(days=1)
        trade = make_trade(
            size=5,
            price=1.0,
            delta=0.15,
            expiry=expiry,
        )

        events = calibrated_detector.process_trade(trade)
        assert events == []

    def test_block_and_short_dated_both_returned(
        self, calibrated_detector: UOADetector
    ) -> None:
        """A trade qualifying as both block and short-dated returns BOTH events.

        The old first-match early return dropped the second label; process_trade
        now collects every hit (P9.3 multi-label).
        """
        expiry = datetime.now(timezone.utc) + timedelta(days=1)
        # 50 contracts * $40 * 100 = $200,000 (block) and short-dated OTM by delta.
        trade = make_trade(
            size=50,
            price=40.0,
            delta=0.15,
            expiry=expiry,
        )

        events = calibrated_detector.process_trade(trade)

        signal_types = {e.signal_type for e in events}
        assert UOASignalType.BLOCK_TRADE in signal_types
        assert UOASignalType.SHORT_DATED_OTM in signal_types


# ── Pushed-Greeks Delta Tests ───────────────────────────────────────────────


class TestPushedGreeksDelta:
    """Tests for engine-pushed deltas used when the trade carries no delta."""

    def test_pushed_delta_classifies_moneyness(self, detector: UOADetector) -> None:
        """update_greeks delta is used for moneyness when trade.delta is None."""
        detector.set_adv("OGJ6C2800", 10.0)
        detector.update_greeks({"OGJ6C2800": 0.15})

        # Push enough volume to trigger a spike; trades carry no delta.
        for _ in range(20):
            detector.process_trade(make_trade(size=50, delta=None, bid=None, ask=None))

        _clear_spike_latch(detector, "OGJ6C2800")
        event = detector.check_volume_spike("OGJ6C2800")
        assert event is not None
        # |0.15| < atm_delta_min (0.40) => OTM via the pushed delta, not ATM fallback.
        assert event.moneyness == Moneyness.OTM
        # The emitted delta reflects the pushed value (not the dead 0.0 live default).
        assert event.delta == 0.15

    def test_pushed_delta_short_dated_otm(self, detector: UOADetector) -> None:
        """check_short_dated_otm uses the pushed delta (not the +/-3% band)."""
        detector.update_greeks({"OGJ6C2800": 0.15})
        expiry = datetime.now(timezone.utc) + timedelta(days=1)
        # No trade delta, no underlying_price -> would be unconfirmable without
        # the pushed map; the pushed |0.15| <= max_delta confirms OTM.
        trade = make_trade(
            size=50, delta=None, bid=None, ask=None, expiry=expiry, underlying_price=None
        )

        event = detector.check_short_dated_otm(trade)
        assert event is not None
        assert event.signal_type == UOASignalType.SHORT_DATED_OTM
        assert event.moneyness == Moneyness.OTM
        # The emitted delta reflects the pushed value (not the dead 0.0 live default).
        assert event.delta == 0.15

    def test_pushed_delta_itm_blocks_short_dated(self, detector: UOADetector) -> None:
        """A pushed ITM delta (> max_delta) blocks the short-dated OTM signal.

        The trade carries an underlying_price that classifies it OTM via the
        strike/spot fallback (strike 2800 / spot 2000 = 1.40 > 1.03), so WITHOUT
        a pushed delta it WOULD emit a SHORT_DATED_OTM event. Pushing the ITM
        0.70 delta is therefore the sole cause of the suppression.
        """
        expiry = datetime.now(timezone.utc) + timedelta(days=1)
        trade = make_trade(
            size=50, delta=None, bid=None, ask=None, expiry=expiry, underlying_price=2000.0
        )
        # Guard: without the pushed delta the strike/spot fallback emits OTM.
        baseline = detector.check_short_dated_otm(trade)
        assert baseline is not None
        assert baseline.signal_type == UOASignalType.SHORT_DATED_OTM

        # Push an ITM delta (> max_delta) -> the pushed delta now blocks it.
        detector.update_greeks({"OGJ6C2800": 0.70})
        assert detector.check_short_dated_otm(trade) is None

    def test_no_greeks_map_uses_strike_spot_fallback(
        self, calibrated_detector: UOADetector
    ) -> None:
        """Without any pushed delta the +/-3% strike/spot fallback still applies."""
        expiry = datetime.now(timezone.utc) + timedelta(days=1)
        trade = make_trade(
            size=15,
            price=1.0,
            delta=None,
            bid=None,
            ask=None,
            expiry=expiry,
            strike=2070.0,
            underlying_price=2000.0,  # ratio 1.035 > 1.03 => OTM via fallback
        )

        events = calibrated_detector.process_trade(trade)
        assert events
        event = next(e for e in events if e.signal_type == UOASignalType.SHORT_DATED_OTM)
        assert event.moneyness == Moneyness.OTM


# ── Moneyness Classification Tests ──────────────────────────────────────────


class TestMoneynessClassification:
    """Tests for moneyness classification."""

    def test_itm_classification(self, detector: UOADetector) -> None:
        """Delta >= 0.60 should be ITM."""
        result = detector._classify_moneyness(0.65)
        assert result == Moneyness.ITM

    def test_atm_classification(self, detector: UOADetector) -> None:
        """Delta 0.40-0.60 should be ATM."""
        result = detector._classify_moneyness(0.50)
        assert result == Moneyness.ATM

    def test_otm_classification(self, detector: UOADetector) -> None:
        """Delta < 0.40 should be OTM."""
        result = detector._classify_moneyness(0.25)
        assert result == Moneyness.OTM

    def test_none_delta_is_atm(self, detector: UOADetector) -> None:
        """None delta with no strike/spot should default to ATM."""
        result = detector._classify_moneyness(None)
        assert result == Moneyness.ATM

    def test_strike_spot_fallback_call_otm(self, detector: UOADetector) -> None:
        """No delta: call strike >3% above spot is OTM."""
        result = detector._classify_moneyness(None, strike=2070.0, spot_price=2000.0, is_call=True)
        assert result == Moneyness.OTM

    def test_strike_spot_fallback_call_itm(self, detector: UOADetector) -> None:
        """No delta: call strike >3% below spot is ITM."""
        result = detector._classify_moneyness(None, strike=1930.0, spot_price=2000.0, is_call=True)
        assert result == Moneyness.ITM

    def test_strike_spot_fallback_put_otm(self, detector: UOADetector) -> None:
        """No delta: put strike >3% below spot is OTM."""
        result = detector._classify_moneyness(
            None, strike=1930.0, spot_price=2000.0, is_call=False
        )
        assert result == Moneyness.OTM

    def test_strike_spot_fallback_atm_band(self, detector: UOADetector) -> None:
        """No delta: strike within +/-3% of spot is ATM."""
        result = detector._classify_moneyness(None, strike=2000.0, spot_price=2000.0, is_call=True)
        assert result == Moneyness.ATM


# ── Severity Classification Tests ───────────────────────────────────────────


class TestSeverityClassification:
    """Tests for severity classification based on volume ratio."""

    def test_severity_low(self, detector: UOADetector) -> None:
        """1.5-9x should be LOW."""
        assert detector._classify_volume_severity(5.0) == Severity.LOW

    def test_severity_medium(self, detector: UOADetector) -> None:
        """9-25x should be MEDIUM."""
        assert detector._classify_volume_severity(15.0) == Severity.MEDIUM

    def test_severity_high(self, detector: UOADetector) -> None:
        """25-40x should be HIGH."""
        assert detector._classify_volume_severity(30.0) == Severity.HIGH

    def test_severity_extreme(self, detector: UOADetector) -> None:
        """40x+ should be EXTREME."""
        assert detector._classify_volume_severity(50.0) == Severity.EXTREME


# ── Session Summary Tests ───────────────────────────────────────────────────


class TestSessionSummary:
    """Tests for session summary generation."""

    def test_empty_summary(self, detector: UOADetector) -> None:
        """Empty session should return zero counts."""
        summary = detector.get_session_summary()

        assert summary.total_events == 0
        assert summary.largest_block is None

    def test_summary_counts_events(self, detector: UOADetector) -> None:
        """Summary should count events by type and severity."""
        detector.set_adv("OGJ6C2800", 100.0)

        # Generate some events
        for _ in range(60):
            trade = make_trade(size=50)
            detector.process_trade(trade)

        summary = detector.get_session_summary()

        assert summary.total_events > 0
        assert len(summary.events_by_type) > 0
        assert len(summary.events_by_severity) > 0

    def test_summary_tracks_largest_block(self, calibrated_detector: UOADetector) -> None:
        """Summary should track largest block trade."""
        # Small block ($100k floor under the calibration)
        trade1 = make_trade(size=100, price=10.0)  # $100k
        calibrated_detector.process_trade(trade1)

        # Large block
        trade2 = make_trade(size=200, price=15.0)  # $300k
        calibrated_detector.process_trade(trade2)

        summary = calibrated_detector.get_session_summary()

        assert summary.largest_block is not None
        assert summary.largest_block.premium == 300_000

    def test_summary_top_events_limited(self, detector: UOADetector) -> None:
        """Top events should be limited by config."""
        config = UOAConfig(top_events_limit=5)
        detector = UOADetector(config)
        detector.set_adv("OGJ6C2800", 10.0)

        # Generate many events
        for _ in range(50):
            trade = make_trade(size=100)
            detector.process_trade(trade)

        summary = detector.get_session_summary()

        assert len(summary.top_events) <= 5


# ── Config Tests ────────────────────────────────────────────────────────────


class TestUOAConfig:
    """Tests for UOA configuration."""

    def test_default_config_values(self) -> None:
        """Default config should have expected values."""
        config = UOAConfig()

        assert config.volume_oi_ratio_threshold == 2.0
        assert config.volume.low_multiplier == 1.5
        assert config.volume.extreme_multiplier == 40.0
        assert config.block.min_premium_usd == 500_000.0
        assert config.short_dated.min_contracts == 10

    def test_custom_config(self, custom_config: UOAConfig) -> None:
        """Custom config should override defaults."""
        detector = UOADetector(custom_config)

        assert detector.config.volume.low_multiplier == 2.0
        assert detector.config.block.min_premium_usd == 50_000.0

    def test_calibrated_config_values(self) -> None:
        """Production calibration should match the locked thresholds."""
        cfg = CALIBRATED_UOA_CONFIG

        assert cfg.volume.low_multiplier == 2.0
        assert cfg.volume.medium_multiplier == 5.0
        assert cfg.volume.high_multiplier == 10.0
        assert cfg.volume.extreme_multiplier == 20.0
        assert cfg.block.min_premium_usd == 100_000.0
        assert cfg.block.extreme_premium_usd == 2_000_000.0
        assert cfg.short_dated.max_dte == 2
        assert cfg.short_dated.max_delta == 0.30
        assert cfg.short_dated.min_contracts == 10


# ── Integration Tests ───────────────────────────────────────────────────────


class TestIntegration:
    """Integration tests for full detection flow."""

    def test_process_trade_returns_event(self, detector: UOADetector) -> None:
        """process_trade should return the detected events as a list."""
        # Large block trade ($600k premium) should return event immediately
        trade = make_trade(size=200, price=30.0)
        events = detector.process_trade(trade)

        assert events
        assert any(e.signal_type == UOASignalType.BLOCK_TRADE for e in events)

    def test_reset_session_clears_state(self, detector: UOADetector) -> None:
        """reset_session should clear accumulated state."""
        detector.set_adv("OGJ6C2800", 100.0)

        # Accumulate some volume
        for _ in range(20):
            trade = make_trade(size=50)
            detector.process_trade(trade)

        # Reset
        detector.reset_session()

        # Summary should be empty
        summary = detector.get_session_summary()
        assert summary.total_events == 0

    def test_multiple_symbols_tracked(self, detector: UOADetector) -> None:
        """Detector should track multiple symbols independently."""
        detector.set_adv("OGJ6C2800", 100.0)
        detector.set_adv("OGJ6P2700", 100.0)

        # Trade on first symbol
        trade1 = make_trade(symbol="OGJ6C2800", size=50)
        detector.process_trade(trade1)

        # Trade on second symbol
        trade2 = make_trade(symbol="OGJ6P2700", size=75)
        detector.process_trade(trade2)

        # Check both tracked
        event1 = detector.check_volume_spike("OGJ6C2800")
        event2 = detector.check_volume_spike("OGJ6P2700")

        # Neither should spike yet (below 2x)
        assert event1 is None
        assert event2 is None


# ── The unpruned symbol dict reports its own size (D236, item 7) ─────────────


def _track_symbols(detector: UOADetector, count: int) -> None:
    """Track ``count`` distinct option symbols through the production path."""
    for i in range(count):
        detector.process_trade(make_trade(symbol=f"OGJ6C{2800 + i}", strike=2800.0 + i))


def test_reset_session_reports_how_many_symbols_are_tracked(caplog) -> None:
    """``_symbol_states`` is never pruned, and nothing could count it.

    D233 flagged the unbounded growth, and no probe could size it from
    outside: no count was logged, ``main.py`` only iterates the dict to reset
    it, and a ``docker compose exec`` gets a fresh process with an empty one.
    Item 7 therefore had to be closed by a database proxy over distinct traded
    symbols rather than by reading the dict. This line is what closes that gap.

    ``reset_session`` is the right place. It fires once at the daily rollover,
    which is when the day's peak has been reached, so successive lines in one
    container's log are the growth curve itself.

    The second detector is the control. A single count would also pass against
    a literal baked into the format string, or against the length of some other
    collection that happened to match; two different counts from two detectors
    can only come from the dict being measured.
    """
    small = UOADetector()
    _track_symbols(small, 3)

    big = UOADetector()
    _track_symbols(big, 17)

    with caplog.at_level(logging.INFO, logger=uoa_detector.__name__):
        small.reset_session()
        big.reset_session()

    reported = [r.getMessage() for r in caplog.records if "tracked_symbols=" in r.getMessage()]
    assert len(reported) == 2, f"reset_session logged no symbol count: {caplog.text!r}"
    assert "tracked_symbols=3" in reported[0], reported[0]
    assert "tracked_symbols=17" in reported[1], reported[1]

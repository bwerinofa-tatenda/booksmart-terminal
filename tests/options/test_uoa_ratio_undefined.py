"""B8: a volume/OI ratio with no open interest is absent, not 0.0.

Open interest is 0 on every ES and NQ UOA event and on a third of GC's, where
volume / 0 is undefined and the row renders it as (0.0x). The row also shows one
print's size beside a ratio that divides the whole session's volume, so its three
numbers do not divide. Both are pinned here, on each of the three signal types
that compute the ratio.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.core.models import UOAEventModel
from booksmart.options.uoa import OptionSide, OptionTrade, UOADetector, UOAEvent, UOASignalType
from booksmart.websocket.history_api import normalize_uoa_history
from booksmart.websocket.serializers import serialize_uoa_event

_TS = datetime(2026, 7, 29, 13, 30, tzinfo=timezone.utc)


def _print(seq: int, size: int, price: float, days: int, delta: float) -> OptionTrade:
    return OptionTrade(
        timestamp=_TS,
        symbol="OGJ6C2800",
        underlying="GC",
        strike=2800.0,
        expiry=_TS + timedelta(days=days),
        option_type=OptionSide.CALL,
        price=price,
        size=size,
        exchange="COMEX",
        delta=delta,
        bid=price - 0.1,
        ask=price + 0.1,
        source_trade_id=f"OGJ6C2800:1785327430:{seq}",
    )


def _block_print(seq: int) -> OptionTrade:
    """One print that trips BLOCK_TRADE and nothing else.

    750,000 of premium (150.00 x 50 x 100) clears the block floor, the expiry is
    a year out so short-dated OTM cannot fire, and no ADV is seeded so the volume
    spike stays silent unless a test asks for one.
    """
    return _print(seq, size=50, price=150.0, days=365, delta=0.45)


def _short_dated_print(seq: int) -> OptionTrade:
    """Tomorrow's expiry, well out of the money, too small to be a block."""
    return _print(seq, size=30, price=0.60, days=1, delta=0.10)


def _one_event(detector: UOADetector, seq: int) -> UOAEvent:
    events = detector.process_trade(_block_print(seq))
    assert [e.signal_type for e in events] == [UOASignalType.BLOCK_TRADE]
    return events[0]


def test_a_zero_oi_event_reports_no_ratio():
    """Undefined is not zero, and the page already has an em dash for undefined."""
    event = _one_event(UOADetector(), seq=1)
    assert event.open_interest == 0
    assert event.volume_oi_ratio is None


def test_a_zero_oi_event_carries_the_volume_the_ratio_divides():
    """The row shows this print's size; the ratio divides the session's volume."""
    detector = UOADetector()
    _one_event(detector, seq=1)
    event = _one_event(detector, seq=2)
    assert event.volume == 50
    assert event.session_volume == 100


def test_a_volume_spike_with_no_open_interest_reports_no_ratio():
    """Site two of three, and the one signal where volume already IS the session's."""
    detector = UOADetector()
    detector.set_adv("OGJ6C2800", 10.0)
    events = detector.process_trade(_block_print(seq=1))
    spike = next(e for e in events if e.signal_type is UOASignalType.VOLUME_SPIKE)
    assert spike.volume_oi_ratio is None
    assert spike.volume == 50
    assert spike.session_volume == 50


def test_a_short_dated_otm_with_no_open_interest_reports_no_ratio():
    """Site three of three; the print is 30 and the session behind it is 60."""
    detector = UOADetector()
    for seq in (1, 2):
        detector.process_trade(_short_dated_print(seq))
    event = detector.check_short_dated_otm(_short_dated_print(3))
    assert event is not None
    assert event.signal_type is UOASignalType.SHORT_DATED_OTM
    assert event.volume_oi_ratio is None
    assert event.volume == 30
    assert event.session_volume == 60


def test_the_wire_sends_null_rather_than_rounding_it():
    """round(None, 2) raises, so the serializer has to branch rather than coerce."""
    detector = UOADetector()
    _one_event(detector, seq=1)
    wire = serialize_uoa_event(_one_event(detector, seq=2))
    assert wire["volume_oi_ratio"] is None
    assert wire["volume"] == 50
    assert wire["session_volume"] == 100


def test_open_interest_is_still_divided_when_there_is_some():
    """The control: 100 of session volume over 10 of OI is 10, not 5 and not a dash."""
    detector = UOADetector()
    detector.update_open_interest({"OGJ6C2800": 10})
    _one_event(detector, seq=1)
    event = _one_event(detector, seq=2)
    assert event.open_interest == 10
    assert event.volume_oi_ratio == 10.0
    assert serialize_uoa_event(event)["volume_oi_ratio"] == 10.0


def _legacy_row(open_interest: int, ratio: float) -> UOAEventModel:
    return UOAEventModel(
        ts=_TS,
        symbol="OGJ6C2800",
        underlying="GC",
        strike=2800.0,
        expiry=_TS,
        option_type="CALL",
        signal_type="BLOCK_TRADE",
        severity="HIGH",
        volume=13,
        open_interest=open_interest,
        volume_oi_ratio=ratio,
        volume_vs_adv=0.0,
        delta=0.5,
        premium=1000.0,
        trade_side="BUY",
        dte=7,
        moneyness="OTM",
        event_seq=0,
    )


def test_history_reads_a_stored_zero_oi_ratio_as_absent():
    """D-B8d: a row written before this fix carries a 0 that means undefined."""
    out = normalize_uoa_history(_legacy_row(open_interest=0, ratio=0.0))
    assert out["volume_oi_ratio"] is None
    assert out["session_volume"] is None


def test_history_leaves_a_real_ratio_alone():
    """The control on the read side."""
    out = normalize_uoa_history(_legacy_row(open_interest=10, ratio=5.0))
    assert out["volume_oi_ratio"] == 5.0

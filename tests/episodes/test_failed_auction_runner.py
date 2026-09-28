"""FAILED_AUCTION through the runner: the minute's OHLC, the roll, and the install.

The detector's own arms are in ``test_failed_auction.py``; these pin what the
runner hands it and what reaches the row and the gate
(tasks/book1-route-a-plan-2026-09-27.md, D7 and D7b).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.config import load_concentration_config
from booksmart.core import runtime_flags
from booksmart.core.types import Side, TradeEvent
from booksmart.episodes.ledger import BiasLedger
from booksmart.episodes.runner import EpisodeRunner
from booksmart.indicators.liquidity.session_references import Ref

_UTC = timezone.utc
_T0 = datetime(2026, 9, 21, 14, 30, tzinfo=_UTC)
_MINUTE = timedelta(minutes=1)
_SECOND = timedelta(seconds=1)
_HIGH = Ref("prior_day_high", 100.5, "high", _T0, _T0 + timedelta(hours=6))


class _SpyWriter:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict]] = []

    def add(self, table_key: str, row: dict) -> None:
        self.calls.append((table_key, row))


def _rows(writer: _SpyWriter, key: str) -> list[dict]:
    return [row for table_key, row in writer.calls if table_key == key]


def _runner(ledger: BiasLedger | None = None) -> tuple[EpisodeRunner, _SpyWriter]:
    writer = _SpyWriter()
    runner = EpisodeRunner(
        instrument="GCZ6",
        tick_size=0.10,
        near_max_ticks=100,
        concentration_config=load_concentration_config(
            None, price_anchor="last", close_on_opposite=False, tick_size=0.10
        ),
        batch_writer=writer,
        ledger=ledger,
    )
    return runner, writer


def _trade(at: datetime, price: float) -> TradeEvent:
    return TradeEvent(
        instrument="GCZ6", exchange_timestamp=at, price=price, volume=1, side=Side.BUY
    )


def _minute(runner: EpisodeRunner, start: datetime, *prices: float) -> None:
    """One print per second from ``start``, in tape order."""
    for n, price in enumerate(prices):
        runner.on_trade(_trade(start + n * _SECOND, price))


def _episodes(writer: _SpyWriter) -> list[tuple]:
    return [
        (row["episode_type"], row["side"], row["level_price"], row["verdict"],
         row["opened_at"], row["resolved_at"])
        for row in _rows(writer, "pattern_episodes")
    ]


def test_a_hammer_minute_from_the_tape_promotes_at_the_reference():
    runner, writer = _runner()
    assert runner.set_references([_HIGH], at=_T0)
    _minute(runner, _T0, 100.2, 101.0, 100.1, 100.3)
    _minute(runner, _T0 + _MINUTE, 100.3)
    assert _episodes(writer) == [
        ("FAILED_AUCTION", "SHORT", 100.5, "PROMOTED", _T0, _T0 + _MINUTE)
    ]


def test_a_print_out_of_order_inside_the_minute_still_counts_toward_the_high():
    runner, writer = _runner()
    assert runner.set_references([_HIGH], at=_T0)
    for offset, price in ((0, 100.2), (1, 100.1), (3, 100.3), (2, 101.0)):
        runner.on_trade(_trade(_T0 + offset * _SECOND, price))
    _minute(runner, _T0 + _MINUTE, 100.3)
    assert _episodes(writer) == [
        ("FAILED_AUCTION", "SHORT", 100.5, "PROMOTED", _T0, _T0 + _MINUTE)
    ]


def test_a_new_minute_starts_its_high_and_low_afresh():
    runner, writer = _runner()
    assert runner.set_references([_HIGH], at=_T0)
    _minute(runner, _T0 - _MINUTE, 100.2, 101.2, 100.3)
    _minute(runner, _T0, 100.3, 100.4, 100.3)
    _minute(runner, _T0 + _MINUTE, 100.3)
    assert _episodes(writer) == []


def test_a_roll_resolves_a_probe_in_flight_on_the_retired_contract():
    runner, writer = _runner()
    assert runner.set_references([_HIGH], at=_T0)
    _minute(runner, _T0, 100.2, 101.0, 100.6)
    _minute(runner, _T0 + _MINUTE, 100.6)
    runner.reset("GCG7", at=_T0 + 90 * _SECOND)
    rows = _rows(writer, "pattern_episodes")
    assert [(row["instrument"], row["verdict"], row["resolved_at"]) for row in rows] == [
        ("GCZ6", "INVALIDATED", _T0 + 90 * _SECOND)
    ]


def test_a_late_install_files_each_replayed_stamp_as_its_own_gate_evaluation():
    runner, writer = _runner(ledger=BiasLedger("GCZ6"))
    second = Ref("overnight_high", 101.5, "high", _T0, _T0 + timedelta(hours=6))
    _minute(runner, _T0, 100.2, 101.0, 100.1, 100.3)
    _minute(runner, _T0 + _MINUTE, 100.3)
    _minute(runner, _T0 + 2 * _MINUTE, 101.2, 102.0, 101.1, 101.3)
    _minute(runner, _T0 + 3 * _MINUTE, 101.3)
    assert runner.set_references([_HIGH, second], at=_T0 + 3 * _MINUTE + _SECOND)
    gates = [(row["side"], row["at"]) for row in _rows(writer, "ledger_gate_decisions")]
    assert gates == [("SHORT", _T0 + _MINUTE), ("SHORT", _T0 + 3 * _MINUTE)]


def test_an_install_during_seeding_is_refused_and_takes_effect_after_it():
    runner, writer = _runner()
    runtime_flags.set_seeding_active(True)
    try:
        refused = runner.set_references([_HIGH], at=_T0)
    finally:
        runtime_flags.set_seeding_active(False)
    _minute(runner, _T0, 100.2, 101.0, 100.1, 100.3)
    _minute(runner, _T0 + _MINUTE, 100.3)
    before = _episodes(writer)
    accepted = runner.set_references([_HIGH], at=_T0 + _MINUTE + _SECOND)
    assert (refused, before, accepted) == (False, [], True)
    assert _episodes(writer) == [
        ("FAILED_AUCTION", "SHORT", 100.5, "PROMOTED", _T0, _T0 + _MINUTE)
    ]


def test_the_minute_low_reaches_a_low_reference():
    low = Ref("prior_day_low", 99.5, "low", _T0, _T0 + timedelta(hours=6))
    runner, writer = _runner()
    assert runner.set_references([low], at=_T0)
    _minute(runner, _T0, 99.8, 99.0, 99.9, 99.7)
    _minute(runner, _T0 + _MINUTE, 99.7)
    assert _episodes(writer) == [
        ("FAILED_AUCTION", "LONG", 99.5, "PROMOTED", _T0, _T0 + _MINUTE)
    ]

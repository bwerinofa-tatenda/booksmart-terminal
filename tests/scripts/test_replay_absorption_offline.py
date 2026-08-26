"""Tests for the offline absorption/sweep replay harness.

The load-bearing one is lookahead. The harness merges two independently
timestamped streams, and if the quote cursor is allowed to run past the trade it
is serving, every candidate gets anchored on a mid from its own future. That
does not crash and it does not look wrong in the output: it inflates the
displacement tail, which is precisely the statistic DE-26 asks about. A harness
that fabricates the answer it was built to measure is worse than no harness, so
the cursor gets a test rather than a comment.

The rest pin the decode and the two documented limits, so that a later reader
finds them asserted rather than described.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

from booksmart.core.types import Side, TradeEvent

_REPO = Path(__file__).resolve().parents[2]
_SCRIPT = _REPO / "scripts" / "replay_absorption_offline.py"


def _load_module():
    spec = importlib.util.spec_from_file_location("replay_absorption_offline", _SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


replay_mod = _load_module()

_T0 = datetime(2026, 8, 25, 13, 30, 0, tzinfo=timezone.utc)


def _trade(offset_s: float, price: float = 3350.0, volume: int = 10) -> TradeEvent:
    return TradeEvent(
        instrument="GCZ6",
        exchange_timestamp=_T0 + timedelta(seconds=offset_s),
        price=price,
        volume=volume,
        side=Side.BUY,
        trade_id=f"t{offset_s}",
    )


class _SpyDetector:
    """Records the book the harness presented at each trade.

    Carries the four hook attributes because _instrument_detector rebinds them;
    a spy that lacked them would fail on setup rather than on the property under
    test.
    """

    def __init__(self, book) -> None:
        self._book = book
        self.seen: list[tuple[datetime, object]] = []
        self.drained_at: datetime | None = None

    async def _emit_sweep(self, *a, **k):  # pragma: no cover - never reached
        raise AssertionError("spy detector emits nothing")

    async def _emit_rejected(self, *a, **k):  # pragma: no cover
        raise AssertionError("spy detector emits nothing")

    async def _emit_absorption(self, *a, **k):  # pragma: no cover
        raise AssertionError("spy detector emits nothing")

    def _record_fizzle(self, *a, **k):  # pragma: no cover
        raise AssertionError("spy detector emits nothing")

    async def on_trade(self, trade: TradeEvent) -> None:
        bbo = self._book.get_bbo()
        self.seen.append((trade.exchange_timestamp, bbo))

    async def finalize_overdue(self, now: datetime) -> None:
        self.drained_at = now


async def test_quote_cursor_never_runs_ahead_of_the_trade():
    """Every mid the detector sees comes from a quote at or before its trade.

    The quotes here straddle each trade deliberately: a naive cursor that
    advanced while `<` the NEXT trade, or that took the nearest quote rather
    than the preceding one, would pick up the 3351/3352 quote at t=0.5 and
    serve it to the trade at t=0.
    """
    book = replay_mod._ReplayBook()
    detector = _SpyDetector(book)
    quotes = [
        (_T0 + timedelta(seconds=0.0), 3350.0, 3350.2),
        (_T0 + timedelta(seconds=0.5), 3351.0, 3352.0),
        (_T0 + timedelta(seconds=1.0), 3360.0, 3360.2),
        (_T0 + timedelta(seconds=9.0), 3399.0, 3399.2),
    ]
    trades = [_trade(0.0), _trade(0.6), _trade(1.0), _trade(2.0)]

    await replay_mod.replay(trades, quotes, detector, book, drain_ms=1000)

    # Reconstruct the newest quote at or before each trade, independently.
    for trade_ts, bbo in detector.seen:
        eligible = [q for q in quotes if q[0] <= trade_ts]
        assert eligible, f"no quote at or before {trade_ts}"
        _, want_bid, want_ask = eligible[-1]
        assert (bbo.bid, bbo.ask) == (want_bid, want_ask), (
            f"at {trade_ts} the book held {bbo}, expected the quote at "
            f"{eligible[-1][0]}"
        )


async def test_trade_before_the_first_quote_gets_no_mid():
    """No mid rather than a borrowed one.

    detector.py:315 skips a candidate whose anchor_mid is None, which is the
    correct outcome for a trade the stored book cannot cover. Filling it from
    the first later quote would be lookahead wearing a helpful face.
    """
    book = replay_mod._ReplayBook()
    detector = _SpyDetector(book)
    quotes = [(_T0 + timedelta(seconds=5), 3350.0, 3350.2)]
    trades = [_trade(0.0), _trade(6.0)]

    await replay_mod.replay(trades, quotes, detector, book, drain_ms=1000)

    assert detector.seen[0][1] is None, "the pre-quote trade must see no book"
    assert detector.seen[1][1] is not None, "the post-quote trade must see one"


async def test_pending_candidates_are_drained_at_the_tail():
    """Without the drain the last window's candidates never resolve, which
    truncates the distribution systematically at one end."""
    book = replay_mod._ReplayBook()
    detector = _SpyDetector(book)
    quotes = [(_T0, 3350.0, 3350.2)]
    trades = [_trade(0.0), _trade(1.0)]

    await replay_mod.replay(trades, quotes, detector, book, drain_ms=46000)

    assert detector.drained_at == trades[-1].exchange_timestamp + timedelta(
        milliseconds=46000
    )


class _HookOnly:
    """A detector that only carries the four hooked attributes.

    _instrument_detector rebinds them, so the originals need to exist and to
    accept the call; nothing else about a detector is exercised here.
    """

    async def _emit_sweep(self, *a, **k) -> None:
        return None

    async def _emit_rejected(self, *a, **k) -> None:
        return None

    async def _emit_absorption(self, *a, **k) -> None:
        return None

    def _record_fizzle(self, *a, **k) -> None:
        return None


def _stub_candidate(deadline: datetime) -> SimpleNamespace:
    return SimpleNamespace(
        price=3350.0, peak_displacement_ticks=20.0, deadline=deadline
    )


async def test_resolution_records_whether_its_peak_was_truncated():
    """An early break ends the observation, so its peak is a lower bound.

    _scan_impact pops the candidate the moment the band is cleared
    (detector.py:318-321, :333), while the deadline safety net at :467 emits
    under the SAME "IMPACT" label after the full confirmation window has run.
    The outcome column therefore cannot separate them, and only the deadline
    resolutions carry an exact peak. Calibrating the band off a distribution
    that mixes the two reads a truncated tail as the real one, which is the
    single statistic this harness exists to report.

    HELD and every fizzle are unconditionally deadline resolutions:
    _emit_absorption is reached only from :531 and _record_fizzle only from
    :496, both inside _finalize.
    """
    out: list = []
    detector = _HookOnly()
    replay_mod._instrument_detector(detector, out)

    deadline = _T0 + timedelta(seconds=45)
    candidate = _stub_candidate(deadline)

    await detector._emit_sweep(
        candidate, "GCZ6", _T0 + timedelta(seconds=10), "IMPACT",
        displacement_ticks=20.0,
    )
    await detector._emit_sweep(
        candidate, "GCZ6", deadline, "IMPACT", displacement_ticks=20.0
    )
    await detector._emit_rejected(
        candidate, _T0 + timedelta(seconds=5), disp_ticks=-20.0
    )
    detector._record_fizzle(candidate, 1.0, False, None)
    await detector._emit_absorption(
        SimpleNamespace(
            price_level=3350.0, peak_displacement_ticks=4.0,
            displacement_ticks=1.0,
        )
    )

    assert [r.outcome for r in out] == [
        "IMPACT", "IMPACT", "REJECTED", "FIZZLE", "HELD",
    ]
    assert [r.early for r in out] == [True, False, True, False, False]


def test_side_decode_matches_the_writer():
    """1 and 2, per nats_feed.py:103-104. An unmapped value must not pass."""
    assert replay_mod._SIDES == {1: Side.BUY, 2: Side.SELL}


def test_unmapped_side_raises_rather_than_defaulting(tmp_path: Path):
    csv_path = tmp_path / "trades.csv"
    csv_path.write_text(
        "ts,price,volume,side\n2026-08-25 13:30:00+00,3350.0,10,3\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="unmapped trades.side"):
        replay_mod._load_trades(csv_path, "GCZ6")


def test_psql_hour_only_offset_parses():
    """psql renders a whole-hour offset as +00, which fromisoformat rejects."""
    assert replay_mod._parse_ts("2026-08-25 13:30:00+00") == _T0
    assert replay_mod._parse_ts("2026-08-25 13:30:00+00:00") == _T0


def test_level_volume_is_zero_so_refill_stays_unmeasured():
    """The documented limit, asserted.

    bbo_quotes has no depth at an arbitrary price. 0 is how the real book
    spells "cannot see this level" (order_book.py:409-411), and _retry_anchor
    treats it as unavailable, so refill_ratio stays None on every replayed
    candidate. Fabricating a size here would silently exercise the HELD refill
    gate against invented data.
    """
    book = replay_mod._ReplayBook()
    book.set_bbo(3350.0, 3350.2)
    assert book.get_level_volume(3350.0, "BUY") == 0
    assert book.get_level_volume(3350.0, "SELL") == 0

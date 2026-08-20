"""The minute-bar axis contract: a bar is stamped at the minute it COVERS.

Rithmic labels a bar with its END-of-interval marker, so the frame it sends for
12:35:00 is the record of 12:34:00-12:35:00. Every other timestamp in this system
is on the opening edge: a trade ``ts``, a live tick, a synthetic ``backfill_vp``
print, and the chart's own tick bucketing. Storing Rithmic's label verbatim put
one convention in the bar table and the other everywhere else, which is the
defect measured across 13.9M prints in
``docs/chart-marker-bar-axis-diagnosis-2026-08-20.md``.

This file pins the corrected axis at every seam that has to agree with it. Each
test names the wrong answer it would get on the old axis, because a uniform shift
is invisible to any assertion that only measures a difference: the fixtures here
deliberately compare a bar against something that is NOT a bar (a wall clock, a
bucket grid, a session marker), since that is the only comparison the two
conventions disagree about.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

import pytest

try:  # pragma: no cover - import guard, mirrors tests/feeds/bars/test_rithmic_bar_feed.py
    import msgpack

    from booksmart.backfill.orchestrator import (
        _expected_minute_markers,
        _missing_marker_intervals,
        _vp_bars_to_trade_rows,
    )
    from booksmart.feeds.bars.config import BarsSettings
    from booksmart.feeds.bars.feed import RithmicBarFeed
    from booksmart.feeds.bars.range_provider import BarRangeProvider
    from booksmart.feeds.bars.returns import BarReturnsProvider
    from booksmart.feeds.bars.series import Bar, BarSeries
    from booksmart.feeds.historical import HistoricalBar, HistoricalBarFetcher, to_open_edge
    from booksmart.signals.geometry import aggregate_minute_bars

    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False

pytestmark = pytest.mark.skipif(not HAS_DEPS, reason="bars package or msgpack not available")


MINUTE = 60
# 2026-08-19 12:00:00Z, a minute boundary. Chosen because the diagnosis' worked
# example is the GCZ6 tape either side of 12:32Z that day.
T0 = int(datetime(2026, 8, 19, 12, 0, tzinfo=timezone.utc).timestamp())


def _utc(epoch: int) -> datetime:
    return datetime.fromtimestamp(epoch, tz=timezone.utc)


# -- the conversion itself ---------------------------------------------------


def test_to_open_edge_moves_a_rithmic_marker_onto_the_minute_it_covers() -> None:
    """The frame labelled 12:35 is the record of 12:34, so it is re-stamped 12:34."""
    marker = _utc(T0 + 35 * MINUTE)
    bar = HistoricalBar(
        request_id="hist",
        symbol="GCZ6",
        exchange="COMEX",
        timestamp=marker,
        open_price=4423.8,
        high_price=4425.8,
        low_price=4423.4,
        close_price=4425.3,
        volume=45,
        bid_volume=20,
        ask_volume=25,
        num_trades=9,
    )

    shifted = to_open_edge(bar)

    assert shifted.timestamp == marker - timedelta(seconds=MINUTE)
    # Nothing but the stamp moves; the prices are the same record.
    assert shifted.open_price == bar.open_price
    assert shifted.close_price == bar.close_price
    assert shifted.volume == bar.volume


def test_to_open_edge_respects_a_non_minute_period() -> None:
    """The shift is one INTERVAL, not one minute. Nothing requests a 5-minute
    period today, but the caller is the only thing that knows the period, so the
    helper must take it rather than assume 60."""
    marker = _utc(T0 + 5 * MINUTE)
    bar = HistoricalBar(
        request_id="hist",
        symbol="GCZ6",
        exchange="COMEX",
        timestamp=marker,
        open_price=1.0,
        high_price=1.0,
        low_price=1.0,
        close_price=1.0,
        volume=1,
        bid_volume=0,
        ask_volume=1,
        num_trades=1,
    )

    assert to_open_edge(bar, period_seconds=300).timestamp == _utc(T0)


# -- the live feed -----------------------------------------------------------


class _FakeMessage:
    def __init__(self, data: bytes) -> None:
        self.data = data


def _pack_live_bar(*, ssboe: int, symbol: str = "GCZ6", exchange: str = "COMEX") -> bytes:
    """A live frame exactly as the bridge sends it; ssboe is Rithmic's end marker."""
    return msgpack.packb(
        [
            "live",   # 0 request_id
            symbol,   # 1
            exchange, # 2
            ssboe,    # 3
            0,        # 4 usecs
            4499.0,   # 5 open
            4500.5,   # 6 high
            4498.5,   # 7 low
            4500.0,   # 8 close
            100,      # 9 volume
            30,       # 10 bid_volume
            70,       # 11 ask_volume
            5,        # 12 num_trades
        ],
        use_bin_type=True,
    )


async def test_a_live_frame_is_stored_against_the_minute_it_covers() -> None:
    """The bridge's 12:35 frame lands in the series at 12:34.

    On the old axis it landed at 12:35, one minute ahead of every trade inside it.
    """
    series = BarSeries()
    feed = RithmicBarFeed(BarsSettings(persist=False), series)
    feed._symbol = "GCZ6"

    marker = T0 + 35 * MINUTE
    await feed._on_bar(_FakeMessage(_pack_live_bar(ssboe=marker)))

    assert series.epochs() == [marker - MINUTE]


# -- the gap-detection grid --------------------------------------------------


def test_the_expected_marker_grid_is_on_the_opening_edge() -> None:
    """Three whole minutes between 12:00 and 12:03 are covered by three bars,
    stamped 12:00, 12:01 and 12:02.

    On the old axis the grid was 12:01, 12:02, 12:03 - the same three bars, named
    for the instants they end at. Once the table moves, a grid still built that way
    reports every stored bar as missing.
    """
    markers = _expected_minute_markers(_utc(T0), _utc(T0 + 3 * MINUTE))

    assert markers == [_utc(T0), _utc(T0 + MINUTE), _utc(T0 + 2 * MINUTE)]


def test_the_marker_grid_excludes_a_minute_that_has_not_finished() -> None:
    """A bar exists only once its minute has closed, so a range ending mid-minute
    yields no marker for that minute."""
    markers = _expected_minute_markers(_utc(T0), _utc(T0 + MINUTE + 30))

    assert markers == [_utc(T0)]


def test_a_refetch_span_starts_at_the_first_missing_minute_itself() -> None:
    """A run of missing markers ``[M .. P]`` is the wall-clock span ``[M, P + 60)``.

    Both edges are the point. On the closing-edge axis the same minutes were named
    ``[M+60 .. P+60]`` and the span was built by subtracting a minute from the
    first marker; carrying that subtraction forward asks the bridge for a minute
    that is not missing, and the request window is what the bridge charges for.

    The gap is placed strictly INSIDE the candidate window on purpose. When it
    starts on the boundary, ``max(candidate_start, ...)`` clamps a one-minute
    overreach back to the boundary and the error is invisible - which is why this
    guard was missing and a mutation of the leading edge survived the suite.
    """
    missing = [_utc(T0 + 2 * MINUTE), _utc(T0 + 3 * MINUTE)]

    spans = _missing_marker_intervals(
        missing,
        candidate_start=_utc(T0),
        candidate_end=_utc(T0 + 10 * MINUTE),
    )

    assert spans == [(_utc(T0 + 2 * MINUTE), _utc(T0 + 4 * MINUTE))]


def test_a_gap_split_by_a_present_minute_yields_two_spans() -> None:
    """Two runs either side of one present minute, each on the same edges.

    Without this the leading edge is pinned only on the first run, and the
    loop body that starts a fresh run is a second, separate place to get it
    wrong.
    """
    missing = [_utc(T0), _utc(T0 + 3 * MINUTE), _utc(T0 + 4 * MINUTE)]

    spans = _missing_marker_intervals(
        missing,
        candidate_start=_utc(T0 - 5 * MINUTE),
        candidate_end=_utc(T0 + 10 * MINUTE),
    )

    assert spans == [
        (_utc(T0), _utc(T0 + MINUTE)),
        (_utc(T0 + 3 * MINUTE), _utc(T0 + 5 * MINUTE)),
    ]


# -- bucketing onto an absolute clock grid -----------------------------------


class _StubBar:
    """The structural shape ``aggregate_minute_bars`` reads off a bar."""

    def __init__(self, epoch: int, high: float, low: float, close: float) -> None:
        self.epoch = epoch
        self.high = high
        self.low = low
        self.close = close


def test_five_minute_buckets_group_the_minutes_they_actually_contain() -> None:
    """The 12:00 five-minute bucket holds the bars covering 12:00 through 12:04.

    On the old axis those same five minutes were labelled 12:01..12:05 and rolled
    up under the label 12:05 via ``ceil``. Bucketing an opening-edge bar with
    ``ceil`` puts the 12:00 bar in the PREVIOUS bucket, which is the aggregated-
    timeframe half of the same defect.
    """
    bars = [_StubBar(T0 + i * MINUTE, high=10.0 + i, low=1.0, close=5.0) for i in range(5)]

    buckets = aggregate_minute_bars(
        bars,
        bucket_seconds=5 * MINUTE,
        min_bucket_bars=1,
        now_epoch=T0 + 60 * MINUTE,
    )

    assert [b.epoch for b in buckets] == [T0]
    assert buckets[0].high == 14.0


def test_a_bucket_still_in_progress_is_not_returned() -> None:
    """A bucket is closed when the interval it labels has ELAPSED, which for an
    opening-edge label is ``epoch + bucket_seconds <= now``. Returning it early
    understates its own range."""
    bars = [_StubBar(T0 + i * MINUTE, high=10.0, low=1.0, close=5.0) for i in range(5)]

    # now sits inside the 12:00-12:05 bucket, one minute before it closes.
    buckets = aggregate_minute_bars(
        bars,
        bucket_seconds=5 * MINUTE,
        min_bucket_bars=1,
        now_epoch=T0 + 4 * MINUTE,
    )

    assert buckets == []


# -- trailing coverage against a wall clock ----------------------------------


def _bar(epoch: int) -> Bar:
    return Bar(
        epoch=epoch,
        open=1.0,
        high=1.0,
        low=1.0,
        close=1.0,
        volume=1,
        bid_volume=0,
        ask_volume=1,
        num_trades=1,
        source="live",
    )


def test_coverage_counts_the_closed_minutes_of_the_trailing_window() -> None:
    """At 12:10:30 the last five CLOSED minutes are 12:05 through 12:09.

    On the old axis the same five bars were labelled 12:06..12:10 and the predicate
    was ``floor - W < e <= floor``. Applied to opening-edge bars that predicate
    counts the in-progress minute and drops the oldest closed one.
    """
    series = BarSeries()
    for i in range(5, 10):
        series.upsert(_bar(T0 + i * MINUTE))

    assert series.coverage(5 * MINUTE, now_epoch=T0 + 10 * MINUTE + 30) == 1.0


def test_coverage_does_not_credit_the_minute_still_in_progress() -> None:
    """The bar stamped 12:10 at 12:10:30 is the minute being traded right now. It
    is not evidence that the window is covered."""
    series = BarSeries()
    series.upsert(_bar(T0 + 10 * MINUTE))

    assert series.coverage(5 * MINUTE, now_epoch=T0 + 10 * MINUTE + 30) == 0.0


# -- the feed's own idea of "healthy" ----------------------------------------


class _FakeRepository:
    def __init__(self, bars: list[Bar]) -> None:
        self._bars = bars

    async def load_range(self, *, instrument, start_epoch, end_epoch, sources):
        return list(self._bars)


class _RecordingFetcher:
    def __init__(self) -> None:
        self.calls: list[dict[str, Any]] = []

    async def fetch_minute_bars(self, *, symbol, exchange, start_utc, end_utc, timeout_s=60.0):
        self.calls.append({"start_utc": start_utc, "end_utc": end_utc})
        return [], {"status": "complete", "bar_count": 0}


class _ConnectedNats:
    is_connected = True


async def test_a_feed_holding_the_just_closed_minute_reports_no_gap(monkeypatch) -> None:
    """At 12:10:30 the newest bar that can exist covers 12:09, so it is stamped
    12:09 and the feed is fully caught up.

    On the old axis that bar was labelled 12:10 and ``floor(now) - latest`` was 0.
    Left unchanged against opening-edge data the same expression reads a constant
    60, so a healthy feed permanently reports one minute of missing tail.

    The fixture tightens ``heal_gap_seconds`` to 30 to make that visible. At the
    shipped default of 120 the phantom gap does not clear the threshold, so the
    replay would not actually fire - the damage is that the threshold silently
    means 60 seconds less than it says, which is a fault that surfaces only when
    someone later tunes it. Pinning the gap at its source is cheaper than pinning
    every consumer of a number that is wrong by a constant.
    """
    now = T0 + 10 * MINUTE + 30
    monkeypatch.setattr("booksmart.feeds.bars.feed.time.time", lambda: float(now))

    series = BarSeries()
    fetcher = _RecordingFetcher()
    feed = RithmicBarFeed(
        BarsSettings(persist=False, heal_gap_seconds=30),
        series,
        repository=_FakeRepository([_bar(T0 + 9 * MINUTE)]),
        fetcher_factory=lambda nc: fetcher,
    )
    feed._nats = _ConnectedNats()

    await feed.seed_from_db_and_heal("GCZ6", "COMEX")

    assert fetcher.calls == []


async def test_the_heal_fetch_starts_at_the_first_uncovered_minute(monkeypatch) -> None:
    """Holding a bar labelled 12:05 at 12:10:30, the replay window starts at 12:06.

    Unlike its neighbours this assertion is the SAME on both axes, and it is here
    for that reason rather than in spite of it. The replay window is expressed in
    the bridge's own terms, which stay Rithmic's closing-edge terms - the shift
    happens on the way back, not on the way out. So ``latest_epoch + 60`` keeps its
    value while changing meaning: it was the exact first missing label, and becomes
    a window that re-requests the newest held bar and then continues. The overlap
    is one bar and the upsert absorbs it.

    Rewriting the gap arithmetic in the next commit is exactly the change that
    could move this by a minute without anything else noticing, so it is pinned.
    """
    now = T0 + 10 * MINUTE + 30
    monkeypatch.setattr("booksmart.feeds.bars.feed.time.time", lambda: float(now))

    series = BarSeries()
    fetcher = _RecordingFetcher()
    feed = RithmicBarFeed(
        BarsSettings(persist=False, heal_gap_seconds=30),
        series,
        repository=_FakeRepository([_bar(T0 + 5 * MINUTE)]),
        fetcher_factory=lambda nc: fetcher,
    )
    feed._nats = _ConnectedNats()

    await feed.seed_from_db_and_heal("GCZ6", "COMEX")

    assert len(fetcher.calls) == 1
    assert fetcher.calls[0]["start_utc"] == _utc(T0 + 6 * MINUTE)


# -- synthetic volume-profile prints -----------------------------------------


def test_volume_profile_prints_inherit_the_bar_stamp_unchanged() -> None:
    """A VP bar already re-stamped at ingest needs no second conversion.

    ``_vp_bars_to_trade_rows`` subtracted a minute of its own, which was correct
    while the bar carried Rithmic's end marker and is a double shift once the
    fetcher hands it the opening edge. The trade id carries the same epoch, so this
    also pins that the id is built from the stamp the row is written with.
    """
    covers = _utc(T0 + 32 * MINUTE)
    bar = HistoricalBar(
        request_id="vp",
        symbol="GCZ6",
        exchange="COMEX",
        timestamp=covers,
        open_price=4423.8,
        high_price=4425.8,
        low_price=4423.4,
        close_price=4425.3,
        volume=45,
        bid_volume=20,
        ask_volume=25,
        num_trades=9,
        profile_prices=[4424.0],
        profile_bid_volumes=[7],
        profile_ask_volumes=[11],
    )

    rows = _vp_bars_to_trade_rows([bar], instrument="GCZ6")

    assert {row["ts"] for row in rows} == {covers}
    assert all(f":{int(covers.timestamp())}:" in row["trade_id"] for row in rows)


# -- the replay path, which is the half the migration rests on ----------------
#
# The heal and backfill tests elsewhere drive a STUB fetcher, so they never
# exercise the conversion; they would pass against a fetcher that returned
# Rithmic's label untouched. The stored history is what the migration shifts, so
# the real object is driven here.


class _ReplayNats:
    """Enough NATS to run one ``history_replay`` handshake."""

    is_connected = True

    def __init__(self) -> None:
        self._handlers: dict[str, Any] = {}
        self.published: list[tuple[str, bytes]] = []

    async def subscribe(self, subject: str, *, cb):
        self._handlers[subject] = cb

        class _Sub:
            async def unsubscribe(_self) -> None:
                self._handlers.pop(subject, None)

        return _Sub()

    async def publish(self, subject: str, data: bytes) -> None:
        self.published.append((subject, data))

    async def deliver(self, subject: str, payload: bytes) -> None:
        cb = self._handlers.get(subject)
        if cb is not None:
            await cb(_FakeMessage(payload))


async def _replay(*, bar_kind: str, ssboe: int) -> list[HistoricalBar]:
    """Run one replay that returns a single bar stamped ``ssboe``."""
    import asyncio
    import json

    nats = _ReplayNats()
    fetcher = HistoricalBarFetcher(nats)
    task = asyncio.create_task(
        fetcher.fetch_minute_bars(
            symbol="GCZ6",
            exchange="COMEX",
            start_utc=_utc(T0),
            end_utc=_utc(T0 + 3600),
            timeout_s=2.0,
            bar_kind=bar_kind,
        )
    )
    for _ in range(200):
        if nats.published:
            break
        await asyncio.sleep(0.01)
    assert nats.published, "fetcher must publish a history_replay command"
    request_id = json.loads(nats.published[0][1].decode())["request_id"]

    await nats.deliver(
        "rithmic.history.bars.GCZ6.COMEX",
        msgpack.packb(
            [request_id, "GCZ6", "COMEX", ssboe, 0,
             4499.0, 4500.5, 4498.5, 4500.0, 100, 30, 70, 5],
            use_bin_type=True,
        ),
    )
    await nats.deliver(
        "rithmic.history.status",
        json.dumps(
            {"request_id": request_id, "status": "complete", "bar_count": 1, "error": None}
        ).encode(),
    )
    bars, _status = await asyncio.wait_for(task, timeout=2.0)
    return bars


async def test_a_replayed_minute_bar_comes_back_on_the_opening_edge() -> None:
    """The replay is asked in Rithmic's terms and answers in ours."""
    marker = T0 + 35 * MINUTE

    bars = await _replay(bar_kind="minute", ssboe=marker)

    assert [b.timestamp for b in bars] == [_utc(marker - MINUTE)]


async def test_a_replayed_volume_profile_bar_is_shifted_too() -> None:
    """Volume-profile bars are minute bars carrying a per-price profile, and
    ``_vp_bars_to_trade_rows`` now trusts their stamp, so they must arrive on the
    same axis as any other minute bar."""
    marker = T0 + 35 * MINUTE

    bars = await _replay(bar_kind="volume_profile", ssboe=marker)

    assert [b.timestamp for b in bars] == [_utc(marker - MINUTE)]


# -- the two window providers on the live signal path -------------------------
#
# ``BarReturnsProvider`` and ``BarRangeProvider`` both pick a window anchor from
# a wall clock and judge feed staleness against one, so both move with the axis.
# Neither is in the compensation list this change started from, and neither of
# their own test files notices the flip: those fixtures build a series and read
# it back on the same axis, so a uniform shift cancels. The three properties
# below compare a bar against something that is NOT a bar, which is the only
# comparison the two conventions disagree about.


def _priced(epoch: int, *, open_: float, high: float, low: float, close: float) -> Bar:
    return Bar(
        epoch=epoch,
        open=open_,
        high=high,
        low=low,
        close=close,
        volume=10,
        bid_volume=5,
        ask_volume=5,
        num_trades=3,
        source="live",
    )


def _window_series(*, floor: int, window: int, first_open: float, last_close: float) -> BarSeries:
    """One bar per minute of ``[floor - window, floor)``, the closed window.

    The bar one minute EARLIER is included too, priced distinctly, so an anchor
    that drifts either way reads a different open and the assertion catches it.
    """
    series = BarSeries()
    series.upsert(_priced(floor - window - MINUTE, open_=50.0, high=50.0, low=50.0, close=50.0))
    epochs = list(range(floor - window, floor, MINUTE))
    for i, epoch in enumerate(epochs):
        open_ = first_open if i == 0 else 100.0
        close = last_close if i == len(epochs) - 1 else 100.0
        series.upsert(
            _priced(
                epoch,
                open_=open_,
                high=max(open_, close),
                low=min(open_, close),
                close=close,
            )
        )
    return series


def test_the_returns_window_anchors_on_the_first_minute_it_covers() -> None:
    """A 5-minute window at 12:10 opens at the bar stamped 12:05.

    ``coverage`` counts the minutes ``[floor - W, floor)``, so the first bar
    inside the window is the one stamped exactly ``floor - W`` and its open is the
    displacement origin. On the old axis that bar's END label was ``floor - W``,
    which put it outside the window, and the anchor was ``floor - W + 60``. Left
    unchanged the provider now reads the SECOND minute's open and reports the move
    over four minutes as if it were five.
    """
    floor = T0 + 10 * MINUTE
    series = _window_series(floor=floor, window=5 * MINUTE, first_open=90.0, last_close=110.0)

    result = BarReturnsProvider(series).get_returns(5 * MINUTE, now_epoch=floor)

    # 110 close minus the 12:05 open of 90. Anchoring a minute late reads 100 and
    # reports 10.0; anchoring a minute early reads 50 and reports 60.0.
    assert result == {"returns_points": 20.0, "returns_pct": 22.2222}


def test_the_range_population_starts_at_the_first_minute_of_the_window() -> None:
    """The anchor bar's own high and low belong to the range.

    Same anchor, read as a population bound rather than as a price. The range and
    the returns must span the same bars or ``range >= |displacement|`` stops being
    guaranteed, which is the invariant the vol/price divergence rests on.
    """
    floor = T0 + 10 * MINUTE
    series = BarSeries()
    for epoch in range(floor - 5 * MINUTE, floor, MINUTE):
        series.upsert(_priced(epoch, open_=100.0, high=100.0, low=100.0, close=100.0))
    # The first minute of the window carries the only wick in it.
    series.upsert(_priced(floor - 5 * MINUTE, open_=100.0, high=150.0, low=100.0, close=100.0))

    result = BarRangeProvider(series).get_range(5 * MINUTE, now_epoch=floor)

    # Dropping the first minute leaves a flat population and a range of 0.0.
    assert result == {"range_points": 50.0}


def test_staleness_is_measured_from_the_end_of_the_bar_it_reads() -> None:
    """A bar stamped 12:00 carries tape up to 12:01, so at 12:04 it is 180s old.

    The threshold is a statement about the tape, not about a label. On the opening
    edge the newest bar of a healthy feed is stamped one minute back, so measuring
    from the stamp itself would make every configured ``staleness_s`` mean sixty
    seconds less than it says - the same silent tightening the heal gap has, on
    the path that decides whether a returns or range window is reported at all.
    """
    window = 3600
    newest = T0
    series = BarSeries()
    for epoch in range(newest - 56 * MINUTE, newest + MINUTE, MINUTE):
        series.upsert(_priced(epoch, open_=100.0, high=100.0, low=100.0, close=104.0))
    provider = BarReturnsProvider(series, staleness_s=180.0)

    # 12:04:00 exactly: the bar's tape ended at 12:01, so it is 180s old, which is
    # the tolerance and not past it. Measuring from the stamp reads 240 and declines.
    assert provider.get_returns(window, now_epoch=newest + MINUTE + 180) is not None
    # One second later it is past the tolerance and the window is withheld.
    assert provider.get_returns(window, now_epoch=newest + MINUTE + 181) is None


async def test_a_replayed_daily_bar_is_left_alone() -> None:
    """A daily bar is NOT shifted, and this is the guard that says so out loud.

    ``fetch_minute_bars`` serves three kinds. Its period is one session rather
    than an interval of seconds, both consumers key on ``timestamp.date()``
    (``backfill.orchestrator.maintain_daily_bars`` and ``core.roll_gate``), and
    the containment measurement behind this whole change covers minute bars only.
    A blanket 60-second shift here would move a bar onto the wrong trade date on
    the days the stamp sits within a minute of midnight, and would be inventing a
    fact rather than correcting one.
    """
    marker = T0 + 35 * MINUTE

    bars = await _replay(bar_kind="daily", ssboe=marker)

    assert [b.timestamp for b in bars] == [_utc(marker)]

"""Unit tests for RithmicBarFeed.

The feed consumes MessagePack ``HistoricalBar`` rows published live to
``rithmic.bars.live.{sym}.{exch}`` (request_id="live", ssboe = Rithmic
end-of-interval marker epoch), mirrors them into a BarSeries, and persists
each bar on close via a repository. These tests stub NATS, the repository,
and the history fetcher so the request/response/persist behaviour is
verified without a live broker, database, or bridge.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from unittest.mock import MagicMock

import pytest

try:  # pragma: no cover - import guard
    import msgpack
    from nats.errors import SlowConsumerError

    from booksmart.feeds.bars.config import BarsSettings
    from booksmart.feeds.bars.feed import RithmicBarFeed
    from booksmart.feeds.bars.series import SOURCE_LIVE, Bar, BarSeries
    from booksmart.feeds.historical import HistoricalBar

    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False

pytestmark = pytest.mark.skipif(
    not HAS_DEPS, reason="bars package or msgpack not available"
)


# ── fakes ───────────────────────────────────────────────────────────────────


class _FakeMessage:
    def __init__(self, data: bytes) -> None:
        self.data = data


class _FakeSubscription:
    def __init__(self, fake_nats: "_FakeNats", subject: str) -> None:
        self._fake_nats = fake_nats
        self._subject = subject
        self.unsubscribed = False

    async def unsubscribe(self) -> None:
        self.unsubscribed = True
        self._fake_nats.handlers.pop(self._subject, None)


class _FakeNats:
    """Minimal stand-in for the NATS client used by RithmicBarFeed."""

    def __init__(self) -> None:
        self.is_connected = True
        self.handlers: dict[str, Any] = {}
        self.published: list[tuple[str, bytes]] = []
        self.drained = False

    async def subscribe(self, subject: str, *, cb):
        self.handlers[subject] = cb
        return _FakeSubscription(self, subject)

    async def publish(self, subject: str, data: bytes) -> None:
        self.published.append((subject, data))

    async def drain(self) -> None:
        self.drained = True

    async def deliver_bar(self, subject: str, payload: bytes) -> None:
        cb = self.handlers.get(subject)
        if cb is not None:
            await cb(_FakeMessage(payload))


class _FakeRepository:
    """Records every persistence call for assertions."""

    def __init__(self, load_result: list | None = None) -> None:
        self.upsert_calls: list[dict[str, Any]] = []
        self.load_calls: list[dict[str, Any]] = []
        self._load_result = load_result or []
        self.raise_on_upsert = False
        # When True, upsert_many records the call but returns 0 (the contract's
        # failure signal) without raising -- mirrors BarRepository's behaviour.
        self.return_zero = False

    async def upsert_many(self, bars, *, instrument, exchange, source, chunk_size=1000):
        if self.raise_on_upsert:
            raise RuntimeError("db down")
        bars = list(bars)
        self.upsert_calls.append(
            {
                "epochs": [b.epoch for b in bars],
                "bars": bars,
                "instrument": instrument,
                "exchange": exchange,
                "source": source,
            }
        )
        return 0 if self.return_zero else len(bars)

    async def load_range(self, *, instrument, start_epoch, end_epoch, sources):
        self.load_calls.append(
            {
                "instrument": instrument,
                "start": start_epoch,
                "end": end_epoch,
                "sources": tuple(sources),
            }
        )
        return list(self._load_result)

    async def latest_epoch(self, instrument):  # pragma: no cover - unused here
        return None


class _StubFetcher:
    """Stub HistoricalBarFetcher returning canned bars and recording the call."""

    def __init__(self, bars: list) -> None:
        self._bars = bars
        self.calls: list[dict[str, Any]] = []

    async def fetch_minute_bars(
        self, *, symbol, exchange, start_utc, end_utc, timeout_s: float = 60.0
    ):
        self.calls.append(
            {
                "symbol": symbol,
                "exchange": exchange,
                "start_utc": start_utc,
                "end_utc": end_utc,
            }
        )
        return list(self._bars), {"status": "complete", "bar_count": len(self._bars)}


def _pack_bar(
    *,
    ssboe: int,
    symbol: str = "GCM6",
    exchange: str = "COMEX",
    request_id: str = "live",
    close_price: float = 4500.0,
    bid_volume: int = 30,
    ask_volume: int = 70,
    volume: int | None = None,
) -> bytes:
    """Serialise a HistoricalBar array exactly as the bridge sends it.

    Keys mirror ``services/rithmic-bridge/src/Models/HistoricalBar.cs``. For
    live frames the bridge sets request_id="live" and ssboe = the Rithmic
    end-of-interval marker epoch.
    """
    bar = [
        request_id,                                    # 0
        symbol,                                        # 1
        exchange,                                      # 2
        ssboe,                                         # 3
        0,                                             # 4 usecs
        close_price - 1.0,                             # 5 open
        close_price + 0.5,                             # 6 high
        close_price - 1.5,                             # 7 low
        close_price,                                   # 8 close
        volume if volume is not None else bid_volume + ask_volume,  # 9 volume
        bid_volume,                                    # 10 bid_volume
        ask_volume,                                    # 11 ask_volume
        5,                                             # 12 num_trades
    ]
    return msgpack.packb(bar, use_bin_type=True)


def _history_bar(*, ssboe: int, close_price: float = 4600.0) -> HistoricalBar:
    return HistoricalBar(
        request_id="hist",
        symbol="GCM6",
        exchange="COMEX",
        timestamp=datetime.fromtimestamp(ssboe, tz=timezone.utc),
        open_price=close_price - 1.0,
        high_price=close_price + 0.5,
        low_price=close_price - 1.5,
        close_price=close_price,
        volume=80,
        bid_volume=30,
        ask_volume=50,
        num_trades=4,
    )


def _make_feed(repository=None, fetcher=None, *, persist=True) -> RithmicBarFeed:
    config = BarsSettings(persist=persist)
    series = BarSeries()
    factory = (lambda nc: fetcher) if fetcher is not None else None
    return RithmicBarFeed(config, series, repository=repository, fetcher_factory=factory)


# Two different things, deliberately not one constant.
#
# ``SSBOE_n`` is what the bridge puts on the wire: Rithmic's end-of-interval
# marker. ``M_n`` is the minute that frame covers, which is the key the feed
# stores it under. They were the same constant while the feed stored the marker
# verbatim, and that conflation is precisely what made the axis defect invisible
# to this file: a test that sends X and asserts X cannot tell the two apart.
SSBOE1 = 1_700_000_040  # minute-aligned
SSBOE2 = SSBOE1 + 60
SSBOE3 = SSBOE2 + 60
M1 = SSBOE1 - 60
M2 = SSBOE2 - 60
M3 = SSBOE3 - 60


# ── tests ────────────────────────────────────────────────────────────────────


async def test_live_frame_upserts_series_keyed_by_ssboe():
    nats = _FakeNats()
    feed = _make_feed()
    feed._nats = nats
    await feed.subscribe("GCM6", "COMEX")

    assert feed._subject == "rithmic.bars.live.GCM6.COMEX"

    await nats.deliver_bar(
        "rithmic.bars.live.GCM6.COMEX",
        _pack_bar(ssboe=SSBOE1, close_price=4500.0, bid_volume=30, ask_volume=70),
    )

    assert len(feed.series) == 1
    assert feed.bars_received == 1
    bar = feed.series.bar_at_or_after(M1)
    assert bar is not None
    assert bar.epoch == M1
    assert bar.close == 4500.0
    assert bar.bid_volume == 30
    assert bar.ask_volume == 70
    assert bar.volume == 100


async def test_same_epoch_refresh_overwrites_in_progress_bar():
    nats = _FakeNats()
    feed = _make_feed()
    feed._nats = nats
    await feed.subscribe("GCM6", "COMEX")

    await nats.deliver_bar(
        "rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE1, volume=100)
    )
    await nats.deliver_bar(
        "rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE1, volume=250, close_price=4503.0)
    )

    assert len(feed.series) == 1
    bar = feed.series.bar_at_or_after(M1)
    assert bar is not None
    assert bar.volume == 250
    assert bar.close == 4503.0


async def test_persist_on_close_finalizes_prior_minute_only():
    nats = _FakeNats()
    repo = _FakeRepository()
    feed = _make_feed(repository=repo)
    feed._nats = nats
    await feed.subscribe("GCM6", "COMEX")

    # M1 arrives: nothing closed yet (no minute strictly before M1 in series).
    await nats.deliver_bar("rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE1))
    assert repo.upsert_calls == []

    # M2 arrives: M1 is now closed and must be persisted exactly once.
    await nats.deliver_bar("rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE2))

    assert len(repo.upsert_calls) == 1
    call = repo.upsert_calls[0]
    assert call["epochs"] == [M1]
    assert call["source"] == "live"
    assert call["instrument"] == "GCM6"
    assert call["exchange"] == "COMEX"
    assert feed._persisted_through == M1

    # A refresh of in-progress M2 must not re-persist anything.
    await nats.deliver_bar(
        "rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE2, volume=300)
    )
    assert len(repo.upsert_calls) == 1


async def test_flush_to_db_persists_tail_including_in_progress():
    nats = _FakeNats()
    repo = _FakeRepository()
    feed = _make_feed(repository=repo)
    feed._nats = nats
    await feed.subscribe("GCM6", "COMEX")

    await nats.deliver_bar("rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE1))
    await nats.deliver_bar("rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE2))
    # M1 persisted on close of M2; M2 still in-progress.
    assert repo.upsert_calls[-1]["epochs"] == [M1]

    await feed.flush_to_db()

    assert repo.upsert_calls[-1]["epochs"] == [M2]
    assert repo.upsert_calls[-1]["source"] == "live"
    assert feed._persisted_through == M2

    # Second flush with nothing new -> no extra call.
    n = len(repo.upsert_calls)
    await feed.flush_to_db()
    assert len(repo.upsert_calls) == n


async def test_on_instrument_change_flushes_clears_resubscribes_reseeds(monkeypatch):
    # Pin the clock, as the heal test below does. The 2023 fixture bars read as
    # a three-year gap against a live one, so the reseed heals over the fake
    # NATS and waits out a real fetcher timeout: 122s became 0.01s (D497).
    monkeypatch.setattr("booksmart.feeds.bars.feed.time.time", lambda: float(SSBOE2))
    nats = _FakeNats()
    seeded = [
        Bar(M1, 4499.0, 4500.5, 4498.5, 4500.0, 100, 30, 70, 5, SOURCE_LIVE),
        Bar(M2, 4500.0, 4501.5, 4499.5, 4501.0, 120, 40, 80, 6, SOURCE_LIVE),
    ]
    repo = _FakeRepository(load_result=seeded)
    feed = _make_feed(repository=repo)
    feed._nats = nats
    await feed.subscribe("GCM6", "COMEX")

    # An in-progress bar that should be flushed before the swap.
    await nats.deliver_bar("rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE1))
    old_sub = feed._sub

    await feed.on_instrument_change("GCN6", "COMEX")

    # Old subscription unsubscribed; flush persisted the pre-swap tail.
    assert old_sub.unsubscribed is True
    assert any(c["source"] == "live" for c in repo.upsert_calls)

    # New subject is active and reseed pulled from the repository.
    assert feed._subject == "rithmic.bars.live.GCN6.COMEX"
    assert "rithmic.bars.live.GCN6.COMEX" in nats.handlers
    assert repo.load_calls and repo.load_calls[-1]["instrument"] == "GCN6"

    # Series now holds the reseeded bars.
    assert len(feed.series) == 2
    assert feed.series.bar_at_or_after(M1) is not None


async def test_seed_from_db_and_heal_fetches_gap_and_persists_history(monkeypatch):
    nats = _FakeNats()
    # Pin wall-clock so the gap math is deterministic regardless of run time.
    now = 1_700_000_440
    monkeypatch.setattr("booksmart.feeds.bars.feed.time.time", lambda: float(now))
    floor_now = now - (now % 60)
    # Old DB bars far in the past -> large tail gap triggers heal.
    db_epoch = floor_now - 3600
    db_bars = [Bar(db_epoch, 4499.0, 4500.5, 4498.5, 4500.0, 100, 30, 70, 5, SOURCE_LIVE)]
    repo = _FakeRepository(load_result=db_bars)

    # Fetched history: one closed minute and the in-progress current minute.
    heal_closed = floor_now - 60
    fetcher = _StubFetcher(
        [
            _history_bar(ssboe=heal_closed, close_price=4600.0),
            _history_bar(ssboe=floor_now, close_price=4601.0),
        ]
    )
    feed = _make_feed(repository=repo, fetcher=fetcher)
    feed._nats = nats

    await feed.seed_from_db_and_heal("GCM6", "COMEX")

    # Fetcher invoked with a start strictly after the latest DB bar.
    assert len(fetcher.calls) == 1
    call = fetcher.calls[0]
    assert call["symbol"] == "GCM6"
    assert int(call["start_utc"].timestamp()) == db_epoch + 60

    # Fetched bars entered the series (DB bar + 2 fetched = 3).
    assert len(feed.series) == 3
    assert feed.series.bar_at_or_after(heal_closed) is not None
    assert feed.series.bar_at_or_after(floor_now) is not None

    # History persisted respecting the high-water rule: the closed healed
    # minute is written as source="history"; the in-progress minute is not.
    history_calls = [c for c in repo.upsert_calls if c["source"] == "history"]
    assert history_calls, "healed closed bars must be persisted"
    persisted_epochs = {e for c in history_calls for e in c["epochs"]}
    assert heal_closed in persisted_epochs
    assert floor_now not in persisted_epochs
    assert feed._persisted_through == heal_closed


async def test_repository_failure_does_not_crash_feed():
    nats = _FakeNats()
    repo = _FakeRepository()
    repo.raise_on_upsert = True
    feed = _make_feed(repository=repo)
    feed._nats = nats
    await feed.subscribe("GCM6", "COMEX")

    # M1 then M2: persist-on-close will raise inside the repository.
    await nats.deliver_bar("rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE1))
    await nats.deliver_bar("rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE2))

    # Feed survived; bars still landed in the series; high-water not advanced.
    assert len(feed.series) == 2
    assert feed.bars_received == 2
    assert feed._persisted_through == 0

    # flush also swallows the error.
    await feed.flush_to_db()
    assert feed._persisted_through == 0


# ── Phase C: distinct slow-consumer error logging ─────────────────────────────


async def test_error_cb_logs_slow_consumer_distinctly(caplog):
    feed = _make_feed()
    sub = MagicMock()
    sub.pending_msgs = 12
    sub.pending_bytes = 3456
    err = SlowConsumerError(
        subject="rithmic.bars.live.GCM6.COMEX", reply="", sid=3, sub=sub
    )

    with caplog.at_level("WARNING"):
        await feed._on_error(err)

    text = caplog.text
    assert "slow consumer" in text.lower()
    assert "rithmic.bars.live.GCM6.COMEX" in text
    assert "pending_msgs=12" in text


async def test_error_cb_logs_generic_error(caplog):
    feed = _make_feed()
    with caplog.at_level("ERROR"):
        await feed._on_error(RuntimeError("oops"))
    assert "Bar feed NATS error: oops" in caplog.text


async def test_persist_zero_return_holds_high_water_and_retries():
    nats = _FakeNats()
    repo = _FakeRepository()
    repo.return_zero = True  # upsert_many "fails" by returning 0 (no raise).
    feed = _make_feed(repository=repo)
    feed._nats = nats
    await feed.subscribe("GCM6", "COMEX")

    # M1 then M2: M1 closes, persist attempted but returns 0.
    await nats.deliver_bar("rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE1))
    await nats.deliver_bar("rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE2))

    assert len(repo.upsert_calls) == 1
    assert repo.upsert_calls[0]["epochs"] == [M1]
    # High-water did NOT advance because nothing was actually written.
    assert feed._persisted_through == 0

    # M3 arrives: M1 AND M2 are now closed and must be retried together
    # (M1 was never marked persisted).
    await nats.deliver_bar("rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE3))
    assert len(repo.upsert_calls) == 2
    assert repo.upsert_calls[1]["epochs"] == [M1, M2]
    assert feed._persisted_through == 0

    # DB recovers: subsequent retry returns rows and the mark finally advances.
    repo.return_zero = False
    await feed.flush_to_db()  # flushes M1, M2 (closed) + M3 (in-progress)
    assert repo.upsert_calls[-1]["epochs"] == [M1, M2, M3]
    assert feed._persisted_through == M3


async def test_flush_zero_return_does_not_advance_high_water():
    nats = _FakeNats()
    repo = _FakeRepository()
    repo.return_zero = True
    feed = _make_feed(repository=repo)
    feed._nats = nats
    await feed.subscribe("GCM6", "COMEX")

    await nats.deliver_bar("rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE1))
    await feed.flush_to_db()

    assert repo.upsert_calls[-1]["epochs"] == [M1]
    assert feed._persisted_through == 0  # 0-return must not advance the mark

    # On recovery the same bar is re-submitted and the mark advances.
    repo.return_zero = False
    await feed.flush_to_db()
    assert repo.upsert_calls[-1]["epochs"] == [M1]
    assert feed._persisted_through == M1


async def test_cross_symbol_frame_is_ignored():
    nats = _FakeNats()
    feed = _make_feed()
    feed._nats = nats
    await feed.subscribe("GCM6", "COMEX")

    # A frame carrying a different symbol (e.g. a late delivery after a roll)
    # arrives on the active subject; the roll guard must drop it.
    await nats.deliver_bar(
        "rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE1, symbol="GCN6")
    )
    assert len(feed.series) == 0
    assert feed.bars_received == 0

    # A matching-symbol frame is still accepted.
    await nats.deliver_bar(
        "rithmic.bars.live.GCM6.COMEX", _pack_bar(ssboe=SSBOE1, symbol="GCM6")
    )
    assert len(feed.series) == 1
    assert feed.bars_received == 1


async def test_heal_current_delegates_when_subscribed(monkeypatch):
    feed = _make_feed()
    feed._symbol = "GCM6"
    feed._exchange = "COMEX"

    calls: list[tuple[str, str]] = []

    async def _fake_seed(symbol, exchange):
        calls.append((symbol, exchange))

    monkeypatch.setattr(feed, "seed_from_db_and_heal", _fake_seed)
    await feed.heal_current()

    assert calls == [("GCM6", "COMEX")]


async def test_heal_current_is_noop_when_not_subscribed(monkeypatch):
    feed = _make_feed()
    # No symbol/exchange set -> must not call seed_from_db_and_heal.
    assert feed._symbol is None and feed._exchange is None

    called = False

    async def _fake_seed(symbol, exchange):
        nonlocal called
        called = True

    monkeypatch.setattr(feed, "seed_from_db_and_heal", _fake_seed)
    await feed.heal_current()

    assert called is False

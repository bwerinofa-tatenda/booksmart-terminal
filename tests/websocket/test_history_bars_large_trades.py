"""Chart-history dispatch tests for bars and large trades."""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime, timezone

import pytest

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.feeds.bars.series import SOURCE_LIVE, Bar
from booksmart.websocket import auth as ws_auth
from booksmart.websocket import serializers
from booksmart.websocket.server import WebSocketServer, _UnknownAction


def _make_auth_config() -> WebSocketAuthConfig:
    return WebSocketAuthConfig(
        passphrase_hash=ws_auth.hash_passphrase("test-pass"),
        secret="test-secret-0123456789abcdef0123456789abcdef",
    )


def _make_server(
    *,
    bar_repo=None,
    large_trade_repo=None,
) -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=_make_auth_config(),
        bar_repo=bar_repo,
        large_trade_repo=large_trade_repo,
    )


@dataclass
class _FakeBarRepo:
    instrument: str | None = "GCQ6"
    bars: list[Bar] = field(default_factory=list)
    resolve_calls: list[tuple[str, int, int]] = field(default_factory=list)
    load_calls: list[tuple[str, int, int]] = field(default_factory=list)
    before_calls: list[tuple[str, int, int]] = field(default_factory=list)
    latest_epoch_calls: list[tuple[str, int]] = field(default_factory=list)

    async def latest_epoch_for_root(
        self, root: str, before_epoch: int, *, sources
    ) -> int | None:
        # Anchor: the newest bar epoch STRICTLY before `before_epoch` across all
        # `root` contracts (the fake carries one root's tape), else None.
        self.latest_epoch_calls.append((root, before_epoch))
        candidates = [b.epoch for b in self.bars if b.epoch < before_epoch]
        return max(candidates) if candidates else None

    async def resolve_front_month_instrument(
        self,
        root: str,
        start_epoch: int,
        end_epoch: int,
        *,
        sources,
    ) -> str | None:
        self.resolve_calls.append((root, start_epoch, end_epoch))
        # Faithful to the real repo: resolution needs at least one bar in the
        # inclusive [start, end] window. A `before` cursor is always a real bar
        # epoch, so the bar AT `before` (the window's upper edge) anchors it.
        if self.bars and not any(
            start_epoch <= b.epoch <= end_epoch for b in self.bars
        ):
            return None
        return self.instrument

    async def load_range(
        self, instrument: str, start_epoch: int, end_epoch: int, *, sources
    ) -> list[Bar]:
        self.load_calls.append((instrument, start_epoch, end_epoch))
        return list(self.bars)

    async def load_before(
        self, instrument: str, before_epoch: int, limit: int, *, sources
    ) -> list[Bar]:
        # Count-based (D-H2): the `limit` newest bars STRICTLY before
        # `before_epoch`, ascending — reaches back across gaps regardless of
        # how far the previous bar is.
        self.before_calls.append((instrument, before_epoch, limit))
        rows = sorted(
            (b for b in self.bars if b.epoch < before_epoch), key=lambda b: b.epoch
        )
        return rows[-limit:] if limit else []


@dataclass
class _FakeLargeTradeRepo:
    rows: list[dict]
    calls: list[tuple[str, int]] = field(default_factory=list)

    async def load_recent(self, instrument: str, *, limit: int = 50) -> list[dict]:
        self.calls.append((instrument, limit))
        return list(self.rows)


def test_normalize_bar_shape() -> None:
    bar = Bar(
        epoch=1_700_000_000,
        open=2350.0,
        high=2351.0,
        low=2349.5,
        close=2350.5,
        volume=120,
        bid_volume=55,
        ask_volume=65,
        num_trades=12,
        source=SOURCE_LIVE,
    )

    assert serializers.normalize_bar(bar) == {
        "time": 1_700_000_000,
        "open": 2350.0,
        "high": 2351.0,
        "low": 2349.5,
        "close": 2350.5,
        "volume": 120,
        "bidVolume": 55,
        "askVolume": 65,
    }


def test_normalize_large_trade_shape() -> None:
    row = {
        "ts": datetime(2026, 6, 20, 12, 0, tzinfo=timezone.utc),
        "instrument": "GCQ6",
        "threshold_contracts": 20,
        "trade_volume": 48,
        "side": "SELL",
        "price": 2352.25,
        "trade_id": "trade-7",
    }

    assert serializers.normalize_large_trade(row) == {
        "trade_id": "trade-7",
        "instrument": "GCQ6",
        "exchange_timestamp": "2026-06-20T12:00:00+00:00",
        "price": 2352.25,
        "volume": 48,
        "side": "SELL",
    }


async def test_dispatch_get_bars_returns_normalized_payload_and_clamps_limit() -> None:
    end = 1_700_000_600
    bar_repo = _FakeBarRepo(
        instrument="GCQ6",
        bars=[
            Bar(
                epoch=end - 60,
                open=2350.0,
                high=2351.0,
                low=2349.5,
                close=2350.5,
                volume=120,
                bid_volume=55,
                ask_volume=65,
                num_trades=12,
                source=SOURCE_LIVE,
            )
        ],
    )
    server = _make_server(bar_repo=bar_repo)

    out = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "limit": 99_999, "end": end},
    )

    expected_start = end - 5000 * 60
    assert bar_repo.resolve_calls == [("GC", expected_start, end)]
    assert bar_repo.load_calls == [("GCQ6", expected_start, end)]
    assert out == {
        "instrument": "GCQ6",
        "bars": [serializers.normalize_bar(bar_repo.bars[0])],
    }


def _bar(epoch: int) -> Bar:
    return Bar(
        epoch=epoch,
        open=2350.0,
        high=2351.0,
        low=2349.5,
        close=2350.5,
        volume=120,
        bid_volume=55,
        ask_volume=65,
        num_trades=12,
        source=SOURCE_LIVE,
    )


async def test_dispatch_get_bars_before_returns_strictly_before_newest_ascending() -> None:
    base = 1_700_000_000
    # Five 1-min bars; `before` lands ON the 4th (base+180).
    bar_repo = _FakeBarRepo(
        instrument="GCQ6",
        bars=[_bar(base + i * 60) for i in range(5)],
    )
    server = _make_server(bar_repo=bar_repo)
    before = base + 180

    out = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "before": before},
    )

    # Anchor = newest bar strictly before `before` (base+120); default limit
    # 1500 → front month resolved over [anchor - 1500*60, anchor].
    anchor = base + 120
    assert bar_repo.latest_epoch_calls == [("GC", before)]
    assert bar_repo.resolve_calls == [("GC", anchor - 1500 * 60, anchor)]
    assert bar_repo.before_calls == [("GCQ6", before, 1500)]
    # Legacy load_range is NOT touched by the before form.
    assert bar_repo.load_calls == []
    # Strictly before `before` (base+180 and base+240 excluded), ascending.
    assert [b["time"] for b in out["bars"]] == [base, base + 60, base + 120]
    assert out["instrument"] == "GCQ6"


async def test_dispatch_get_bars_before_weekend_gap_page_is_non_empty() -> None:
    friday = 1_700_000_000
    friday_bars = [_bar(friday + i * 60) for i in range(3)]  # 3 pre-gap bars
    reopen = friday + 120 + 49 * 3600  # ~49h GC weekend gap after the last bar
    sunday_bars = [_bar(reopen + i * 60) for i in range(2)]
    bar_repo = _FakeBarRepo(instrument="GCQ6", bars=friday_bars + sunday_bars)
    server = _make_server(bar_repo=bar_repo)

    # Client pages older with before = the first post-weekend (oldest loaded) bar.
    out = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "before": reopen},
    )

    # Count semantics: the page returns the pre-gap Friday bars, NOT a false
    # empty page. A fixed-window LOAD over [reopen - 1500*60, reopen] (~25h)
    # would be empty (the Friday bars are ~49h back), which is exactly the bug
    # the count-based form avoids. Front-month resolution is anchored at the
    # newest pre-cursor bar (friday+120), so its window always contains real
    # bars regardless of how deep the gap runs.
    anchor = friday + 120
    assert [b["time"] for b in out["bars"]] == [friday, friday + 60, friday + 120]
    assert out["bars"]  # non-empty
    assert bar_repo.latest_epoch_calls == [("GC", reopen)]
    assert bar_repo.resolve_calls == [("GC", anchor - 1500 * 60, anchor)]
    assert bar_repo.before_calls == [("GCQ6", reopen, 1500)]


async def test_dispatch_get_bars_before_clamps_limit_to_5000() -> None:
    before = 1_700_500_000
    bar_repo = _FakeBarRepo(instrument="GCQ6", bars=[_bar(before - 60)])
    server = _make_server(bar_repo=bar_repo)

    out = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "before": before, "limit": 99_999},
    )

    anchor = before - 60  # the sole bar, newest strictly before `before`
    assert bar_repo.latest_epoch_calls == [("GC", before)]
    assert bar_repo.resolve_calls == [("GC", anchor - 5000 * 60, anchor)]
    assert bar_repo.before_calls == [("GCQ6", before, 5000)]
    assert [b["time"] for b in out["bars"]] == [before - 60]


async def test_dispatch_get_bars_explicit_instrument_beats_the_resolver() -> None:
    # D12, and the plan calls it load-bearing rather than a convenience. The
    # resolver picks whichever contract of `root` carries the most volume in the
    # window, so for the first BARS_lookback_hours=16 after a roll, which is
    # under two sessions, it still answers the OUTGOING contract. Left to
    # resolve, the chart would stitch the retired contract's history onto the
    # new contract's live tape and show a price gap that never traded.
    before = 1_700_500_000
    bar_repo = _FakeBarRepo(instrument="GCQ6", bars=[_bar(before - 60)])
    server = _make_server(bar_repo=bar_repo)

    out = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "before": before, "instrument": "GCZ6"},
    )

    # The fake resolver would have said GCQ6. It is never asked.
    assert bar_repo.resolve_calls == []
    assert bar_repo.before_calls == [("GCZ6", before, 1500)]
    assert out["instrument"] == "GCZ6"


async def test_dispatch_get_bars_explicit_instrument_skips_the_anchor_query() -> None:
    # The anchor exists only to give the resolver a window that contains bars.
    # With the contract already named there is nothing left to resolve, so the
    # query is not issued at all rather than issued and discarded.
    before = 1_700_500_000
    bar_repo = _FakeBarRepo(instrument="GCQ6", bars=[_bar(before - 60)])
    server = _make_server(bar_repo=bar_repo)

    await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "before": before, "instrument": "GCZ6"},
    )

    assert bar_repo.latest_epoch_calls == []


async def test_dispatch_get_bars_explicit_instrument_on_the_legacy_end_form() -> None:
    # The initial chart load uses the end/limit form, so it needs the same
    # bypass; a roll that only reached the scroll-back path would still open on
    # the wrong contract.
    end = 1_700_000_600
    bar_repo = _FakeBarRepo(instrument="GCQ6", bars=[_bar(end - 60)])
    server = _make_server(bar_repo=bar_repo)

    out = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "limit": 10, "end": end, "instrument": "GCZ6"},
    )

    start = end - 10 * 60
    assert bar_repo.resolve_calls == []
    assert bar_repo.load_calls == [("GCZ6", start, end)]
    assert out["instrument"] == "GCZ6"


async def test_dispatch_get_bars_empty_instrument_reads_as_unspecified() -> None:
    # A client that initialises its contract state to "" before the first HELLO
    # arrives must get the resolver, not an empty chart. The two readings of a
    # falsy instrument differ in exactly that way, and only one of them is a
    # blank screen.
    before = 1_700_500_000
    bar_repo = _FakeBarRepo(instrument="GCQ6", bars=[_bar(before - 60)])
    server = _make_server(bar_repo=bar_repo)

    out = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "before": before, "instrument": ""},
    )

    anchor = before - 60
    assert bar_repo.resolve_calls == [("GC", anchor - 1500 * 60, anchor)]
    assert out["instrument"] == "GCQ6"


async def test_dispatch_get_bars_explicit_instrument_with_no_bars_is_still_empty() -> None:
    # A contract the client names but the store has never seen must return the
    # same empty payload as any other miss, not a payload naming a contract with
    # no bars behind it.
    before = 1_700_500_000
    bar_repo = _FakeBarRepo(instrument="GCQ6", bars=[])
    server = _make_server(bar_repo=bar_repo)

    out = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "before": before, "instrument": "GCZ6"},
    )

    assert out == {"instrument": "", "bars": []}


async def test_dispatch_get_bars_legacy_end_form_unchanged() -> None:
    end = 1_700_000_600
    bar_repo = _FakeBarRepo(instrument="GCQ6", bars=[_bar(end - 60)])
    server = _make_server(bar_repo=bar_repo)

    out = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "limit": 10, "end": end},
    )

    start = end - 10 * 60
    # No `before` → the legacy end/limit window path, byte-identical: load_range
    # used, the count-based load_before never called.
    assert bar_repo.load_calls == [("GCQ6", start, end)]
    assert bar_repo.before_calls == []
    assert bar_repo.resolve_calls == [("GC", start, end)]
    assert out == {
        "instrument": "GCQ6",
        "bars": [serializers.normalize_bar(_bar(end - 60))],
    }


async def test_dispatch_get_bars_default_form_returns_newest_bars_across_weekend_gap() -> None:
    now = int(time.time())
    # Default form (no before/end): cursor = now. The newest tape is ~32h old (a
    # Sunday weekend gap), yet the page must still return those bars via the
    # anchor — not a false-empty page from a now-anchored fixed window.
    newest = now - 32 * 3600
    bar_repo = _FakeBarRepo(
        instrument="GCQ6", bars=[_bar(newest - i * 60) for i in range(3)]
    )
    server = _make_server(bar_repo=bar_repo)

    out = await server._dispatch_history_action("get_bars", {"root": "GC"})

    times = [b["time"] for b in out["bars"]]
    assert times == sorted(times)  # ascending
    assert times == [newest - 120, newest - 60, newest]
    assert all(t < now for t in times)  # strictly before now
    assert out["instrument"] == "GCQ6"
    # Cursor = now (>= the `now` sampled here); anchor = the newest stored bar,
    # so resolution runs over [newest - 1500*60, newest].
    assert len(bar_repo.latest_epoch_calls) == 1
    assert bar_repo.latest_epoch_calls[0][0] == "GC"
    assert bar_repo.latest_epoch_calls[0][1] >= now
    assert bar_repo.resolve_calls == [("GC", newest - 1500 * 60, newest)]


async def test_dispatch_get_bars_default_form_empty_repo_is_start_of_history() -> None:
    bar_repo = _FakeBarRepo(instrument="GCQ6", bars=[])
    server = _make_server(bar_repo=bar_repo)

    out = await server._dispatch_history_action("get_bars", {"root": "GC"})

    assert out == {"instrument": "", "bars": []}
    # Anchor is None → resolver and loader are never called.
    assert len(bar_repo.latest_epoch_calls) == 1
    assert bar_repo.resolve_calls == []
    assert bar_repo.load_calls == []
    assert bar_repo.before_calls == []


async def test_dispatch_get_bars_before_mid_gap_cursor_returns_pre_gap_page() -> None:
    friday = 1_700_000_000
    friday_bars = [_bar(friday + i * 60) for i in range(3)]  # 3 pre-gap bars
    reopen = friday + 120 + 49 * 3600  # ~49h GC weekend gap after the last bar
    sunday_bars = [_bar(reopen + i * 60) for i in range(2)]
    bar_repo = _FakeBarRepo(instrument="GCQ6", bars=friday_bars + sunday_bars)
    server = _make_server(bar_repo=bar_repo)

    # Cursor strictly INSIDE the gap, 40h past the last Friday bar — deeper than
    # limit*60 (25h), so a cursor-anchored resolve window would MISS the Friday
    # bars entirely. The anchor pulls resolution back to friday+120.
    cursor = friday + 120 + 40 * 3600
    out = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "before": cursor},
    )

    anchor = friday + 120  # newest bar strictly before the mid-gap cursor
    assert bar_repo.latest_epoch_calls == [("GC", cursor)]
    assert bar_repo.resolve_calls == [("GC", anchor - 1500 * 60, anchor)]
    assert bar_repo.before_calls == [("GCQ6", cursor, 1500)]
    assert [b["time"] for b in out["bars"]] == [friday, friday + 60, friday + 120]
    assert out["bars"]  # non-empty


async def test_dispatch_get_bars_before_roll_selects_higher_volume_contract_at_anchor() -> None:
    # A contract roll: old-contract bars, then (after a ~30h roll gap) the new
    # front month. The `before` cursor lands in the post-roll gap. The anchor is
    # the newest real bar (new front month), so front-month resolution runs over
    # [anchor - limit*60, anchor] — the window where the higher-volume new
    # contract is active — not the empty gap around the cursor.
    base = 1_700_000_000
    old_bars = [_bar(base + i * 60) for i in range(3)]
    roll_anchor = base + 120 + 30 * 3600
    new_bars = [_bar(roll_anchor + i * 60) for i in range(3)]
    bar_repo = _FakeBarRepo(instrument="GCZ6", bars=old_bars + new_bars)
    server = _make_server(bar_repo=bar_repo)

    cursor = roll_anchor + 120 + 5 * 3600  # in the gap after the newest new bar
    out = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "before": cursor},
    )

    anchor = roll_anchor + 120  # newest bar strictly before the cursor
    assert bar_repo.latest_epoch_calls == [("GC", cursor)]
    assert bar_repo.resolve_calls == [("GC", anchor - 1500 * 60, anchor)]
    assert out["instrument"] == "GCZ6"
    assert out["bars"]  # non-empty


async def test_dispatch_get_bars_disjoint_pages_no_overlap() -> None:
    base = 1_700_000_000
    bars = [_bar(base + i * 60) for i in range(6)]  # base .. base+300
    bar_repo = _FakeBarRepo(instrument="GCQ6", bars=bars)
    server = _make_server(bar_repo=bar_repo)

    page1 = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "before": base + 360, "limit": 3},
    )
    times1 = [b["time"] for b in page1["bars"]]
    assert times1 == [base + 180, base + 240, base + 300]

    # Page 2 pages older with before = page 1's oldest bar → strictly older,
    # contiguous, no overlap.
    page2 = await server._dispatch_history_action(
        "get_bars",
        {"root": "GC", "before": times1[0], "limit": 3},
    )
    times2 = [b["time"] for b in page2["bars"]]
    assert times2 == [base, base + 60, base + 120]
    assert set(times1).isdisjoint(times2)


async def test_dispatch_get_large_trades_returns_normalized_rows_and_clamps_limit() -> None:
    row = {
        "ts": datetime(2026, 6, 20, 12, 0, tzinfo=timezone.utc),
        "instrument": "GCQ6",
        "threshold_contracts": 20,
        "trade_volume": 52,
        "side": "BUY",
        "price": 2351.75,
        "trade_id": "trade-9",
    }
    large_trade_repo = _FakeLargeTradeRepo(rows=[row])
    server = _make_server(large_trade_repo=large_trade_repo)

    out = await server._dispatch_history_action(
        "get_large_trades",
        {"instrument": "GCQ6", "limit": 9999, "threshold": 30},
    )

    assert large_trade_repo.calls == [("GCQ6", 500)]
    assert out == [serializers.normalize_large_trade(row)]


async def test_dispatch_history_returns_empty_shapes_without_repos() -> None:
    server = _make_server()

    bars = await server._dispatch_history_action("get_bars", {"root": "GC"})
    trades = await server._dispatch_history_action(
        "get_large_trades",
        {"instrument": "GCQ6"},
    )

    assert bars == {"instrument": "", "bars": []}
    assert trades == []


async def test_dispatch_history_unknown_action_still_raises() -> None:
    server = _make_server()

    with pytest.raises(_UnknownAction):
        await server._dispatch_history_action("unknown_action", {})

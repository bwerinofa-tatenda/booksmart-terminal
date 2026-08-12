"""Generic ranged-history dispatcher tests (frontend v2 plan §4.4 / D-H2)."""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import (
    OptionsSnapshotModel,
    OptionsStrikeDataModel,
    UserSettingModel,  # noqa: F401 — ensure model registered for create_all
)
from booksmart.core.models import (
    DailyBarModel,
    DeltaMetricModel,
    LargeTradeAlertModel,
    UOAEventModel,
)
from booksmart.feeds.bars.repository import MinuteBarModel
from booksmart.feeds.bars.series import SOURCE_LIVE
from booksmart.websocket.history_api import BadRequestError, HistoryApi

BASE = datetime(2026, 6, 20, 12, 0, 0, tzinfo=timezone.utc)


class _FakeBarRepo:
    """Front-month resolver — always returns the same contract for a root."""

    def __init__(self, instrument: str | None = "GCQ6") -> None:
        self.instrument = instrument
        self.calls: list[tuple[str, int, int]] = []

    async def resolve_front_month_instrument(self, root, start, end):
        self.calls.append((root, start, end))
        return self.instrument


@pytest.fixture
async def store():
    """In-memory schema-translated store with ALL tables + a HistoryApi.

    Both the ``pg`` and ``bd`` factories point at the one engine (the schema
    translate map folds ``booksmart_data`` to the default schema), so the
    public and booksmart_data models coexist.
    """
    from booksmart.core import booksmart_data as bd
    from booksmart.core import (
        booksmart_data_models,  # noqa: F401
        models,  # noqa: F401
    )
    from booksmart.core.database import Base

    await bd.init_booksmart_data("sqlite+aiosqlite://")
    engine = bd.get_bd_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    api = HistoryApi(
        pg_session_factory=bd.get_bd_session,
        bd_session_factory=bd.get_bd_session,
        bar_repo=_FakeBarRepo(),
    )
    try:
        yield bd, api
    finally:
        await bd.close_booksmart_data()


async def _add(bd, *rows) -> None:
    async with bd.get_bd_session() as session:
        for row in rows:
            session.add(row)


# ── domain routing ───────────────────────────────────────────────────────────


async def test_unknown_domain_raises(store) -> None:
    _bd, api = store
    with pytest.raises(BadRequestError) as exc:
        await api.get_history({"domain": "programs"})  # removed domain
    assert str(exc.value) == "unknown_domain"


async def test_no_programs_domain() -> None:
    from booksmart.websocket.history_api import DOMAINS

    assert "programs" not in DOMAINS


# ── delta: happy path, ascending, fields, paging, group non-split ────────────


async def _seed_delta(bd, timestamps, timeframes=("5m", "1h", "4h")) -> None:
    rows = []
    for ts in timestamps:
        for tf in timeframes:
            rows.append(
                DeltaMetricModel(
                    timestamp=ts,
                    instrument="GCQ6",
                    timeframe=tf,
                    delta=10,
                    buy_volume=100,
                    sell_volume=90,
                    imbalance=0.05,
                    delta_rate=1.0,
                    trade_count=5,
                )
            )
    await _add(bd, *rows)


async def test_delta_happy_path_ascending_and_fields(store) -> None:
    bd, api = store
    ts_list = [BASE + timedelta(minutes=i) for i in range(3)]
    await _seed_delta(bd, ts_list, timeframes=("5m",))

    out = await api.get_history(
        {"domain": "delta", "instrument": "GCQ6", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    rows = out["rows"]
    assert len(rows) == 3
    # ascending by timestamp
    assert [r["timestamp"] for r in rows] == sorted(r["timestamp"] for r in rows)
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["history"]["delta"])
    assert fields <= set(rows[0].keys())


async def test_delta_strictly_before_excludes_boundary(store) -> None:
    bd, api = store
    ts_list = [BASE, BASE + timedelta(minutes=1)]
    await _seed_delta(bd, ts_list, timeframes=("5m",))

    # before == the newest row's epoch → that row is excluded (strictly before).
    out = await api.get_history(
        {"domain": "delta", "instrument": "GCQ6", "before": int((BASE + timedelta(minutes=1)).timestamp())}
    )
    assert len(out["rows"]) == 1
    assert out["rows"][0]["timestamp"].startswith("2026-06-20T12:00:00")


async def test_delta_count_based_paging_and_empty_end(store) -> None:
    bd, api = store
    ts_list = [BASE + timedelta(minutes=i) for i in range(5)]
    await _seed_delta(bd, ts_list, timeframes=("5m",))

    before = int((BASE + timedelta(hours=1)).timestamp())
    page1 = await api.get_history(
        {"domain": "delta", "instrument": "GCQ6", "before": before, "limit": 2}
    )
    assert len(page1["rows"]) == 2
    # newest two, ascending
    assert page1["rows"][-1]["timestamp"].startswith("2026-06-20T12:04:00")

    oldest_epoch = int(datetime.fromisoformat(page1["rows"][0]["timestamp"]).replace(tzinfo=timezone.utc).timestamp())
    page2 = await api.get_history(
        {"domain": "delta", "instrument": "GCQ6", "before": oldest_epoch, "limit": 2}
    )
    assert len(page2["rows"]) == 2
    # disjoint from page1
    assert {r["timestamp"] for r in page1["rows"]} & {r["timestamp"] for r in page2["rows"]} == set()

    # page to the very start → empty page = end-of-history.
    empty = await api.get_history(
        {"domain": "delta", "instrument": "GCQ6", "before": int(BASE.timestamp()), "limit": 2}
    )
    assert empty["rows"] == []


async def test_delta_never_splits_timestamp_group(store) -> None:
    bd, api = store
    # 2 timestamps × 3 timeframes = 6 rows; limit 2 lands inside the newest group.
    ts_list = [BASE, BASE + timedelta(minutes=1)]
    await _seed_delta(bd, ts_list, timeframes=("5m", "1h", "4h"))

    out = await api.get_history(
        {"domain": "delta", "instrument": "GCQ6", "before": int((BASE + timedelta(hours=1)).timestamp()), "limit": 2}
    )
    # The whole newest-timestamp group is returned (3 rows), never a partial 2.
    newest = (BASE + timedelta(minutes=1)).isoformat()[:19]
    returned_ts = {r["timestamp"][:19] for r in out["rows"]}
    assert returned_ts == {newest}
    assert len(out["rows"]) == 3


async def test_delta_timeframes_param_filter(store) -> None:
    bd, api = store
    await _seed_delta(bd, [BASE], timeframes=("5m", "1h", "4h"))
    out = await api.get_history(
        {
            "domain": "delta",
            "instrument": "GCQ6",
            "before": int((BASE + timedelta(hours=1)).timestamp()),
            "params": {"timeframes": ["5m"]},
        }
    )
    assert {r["timeframe"] for r in out["rows"]} == {"5m"}


# ── large_trades (ts column) ─────────────────────────────────────────────────


async def test_large_trades_happy_path(store) -> None:
    bd, api = store
    rows = [
        LargeTradeAlertModel(
            ts=BASE + timedelta(minutes=i),
            instrument="GCQ6",
            threshold_contracts=20,
            trade_volume=40 + i,
            side="BUY",
            price=2350.0 + i,
            trade_id=f"lt-{i}",
        )
        for i in range(3)
    ]
    await _add(bd, *rows)
    out = await api.get_history(
        {"domain": "large_trades", "instrument": "GCQ6", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    assert len(out["rows"]) == 3
    assert out["rows"][0]["trade_id"] == "lt-0"
    assert out["rows"][0]["threshold"] == 20


# ── uoa keys on underlying, not the option-contract symbol (D-H3) ────────────


async def test_uoa_filters_on_underlying(store) -> None:
    bd, api = store
    await _add(
        bd,
        UOAEventModel(
            ts=BASE,
            symbol="OGQ6C2400",  # the individual option contract
            underlying="GC",
            strike=2400.0,
            expiry=BASE,
            option_type="CALL",
            signal_type="BLOCK_TRADE",
            severity="HIGH",
            volume=500,
            open_interest=100,
            volume_oi_ratio=5.0,
            volume_vs_adv=3.0,
            delta=0.5,
            premium=1000.0,
            trade_side="BUY",
            dte=7,
            moneyness="OTM",
            event_seq=0,
        ),
    )
    # Query by product key → matches via the underlying column.
    out = await api.get_history(
        {"domain": "uoa", "underlying": "GC", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    assert len(out["rows"]) == 1
    assert out["rows"][0]["underlying"] == "GC"
    assert out["rows"][0]["signal_type"] == "BLOCK"  # backend→frontend map

    # Querying the option-contract label as underlying matches nothing.
    miss = await api.get_history(
        {"domain": "uoa", "underlying": "OGQ6C2400", "before": int((BASE + timedelta(hours=1)).timestamp())}
    )
    assert miss["rows"] == []


# ── daily_bars: date-keyed, root-prefix roll-agnostic ────────────────────────


async def test_daily_bars_date_keyed_root_prefix(store) -> None:
    bd, api = store
    await _add(
        bd,
        DailyBarModel(
            trade_date=datetime(2026, 6, 18).date(),
            instrument="GCQ6",
            open=2340.0,
            high=2360.0,
            low=2330.0,
            close=2350.0,
            volume=10000,
            bid_volume=5000,
            ask_volume=5000,
            source="test",
        ),
    )
    out = await api.get_history(
        {"domain": "daily_bars", "root": "GC", "before": int((BASE + timedelta(days=5)).timestamp())}
    )
    assert len(out["rows"]) == 1
    row = out["rows"][0]
    # normalize_bar wire shape (feeds the 1D chart).
    assert set(row.keys()) == {"time", "open", "high", "low", "close", "volume", "bidVolume", "askVolume"}
    assert row["close"] == 2350.0


# ── daily_bars fallback: aggregate minute_bars into trade-date dailies ────────
# The daily_bars table is empty (Rithmic quarterly-history ceiling), so the domain
# aggregates the minute tape into dailies using the house 18:00 ET session convention.


def _date_epoch(y: int, m: int, d: int) -> int:
    return int(datetime(y, m, d, tzinfo=timezone.utc).timestamp())


async def _minute(
    bd, *, ts, o, h, low, c, vol, bid=0, ask=0, instrument="GCQ6", source=SOURCE_LIVE
) -> None:
    await _add(
        bd,
        MinuteBarModel(
            timestamp=ts,
            instrument=instrument,
            exchange="COMEX",
            open=o,
            high=h,
            low=low,
            close=c,
            volume=vol,
            bid_volume=bid,
            ask_volume=ask,
            num_trades=1,
            source=source,
        ),
    )


async def test_daily_fallback_aggregates_ohlcv_per_trade_date(store) -> None:
    bd, api = store
    # Three minutes on the SAME trade date (June 17, all before 18:00 ET) → one daily.
    # 10:00 / 11:00 / 12:00 UTC = 06:00 / 07:00 / 08:00 EDT → session date 2026-06-17.
    await _minute(bd, ts=datetime(2026, 6, 17, 10, 0, tzinfo=timezone.utc), o=100, h=101, low=99, c=100, vol=10, bid=6, ask=4)
    await _minute(bd, ts=datetime(2026, 6, 17, 11, 0, tzinfo=timezone.utc), o=100, h=105, low=98, c=103, vol=20, bid=11, ask=9)
    await _minute(bd, ts=datetime(2026, 6, 17, 12, 0, tzinfo=timezone.utc), o=103, h=104, low=97, c=102, vol=30, bid=12, ask=18)

    out = await api.get_history(
        {"domain": "daily_bars", "root": "GC", "before": int((BASE + timedelta(days=1)).timestamp())}
    )
    assert len(out["rows"]) == 1
    row = out["rows"][0]
    assert row["time"] == _date_epoch(2026, 6, 17)
    assert row["open"] == 100.0  # first minute
    assert row["high"] == 105.0  # max
    assert row["low"] == 97.0  # min
    assert row["close"] == 102.0  # last minute
    assert row["volume"] == 60  # sum
    assert row["bidVolume"] == 29
    assert row["askVolume"] == 31


async def test_daily_fallback_ignores_a_tape_it_did_not_name(store) -> None:
    """#153: the 1D aggregate names its tapes, so a third writer cannot reach the chart.

    ``minute_bars`` pools the live tape and replayed history. This read wants both,
    because a session the live feed missed exists only as replayed history and a
    live-only 1D chart would drop whole sessions. What it must NOT do is absorb a
    tape nobody named, which is what an unfiltered read does.

    The decoy sits on the same trade date as the real bar and carries an extreme
    range, so if it lands it moves every folded field at once: high, low, close and
    volume. Against today's data the predicate is a no-op (production holds exactly
    two tape values, measured 2026-08-12), so what this pins is the choice.
    """
    bd, api = store
    await _minute(bd, ts=datetime(2026, 6, 17, 10, 0, tzinfo=timezone.utc), o=100, h=101, low=99, c=100, vol=10)
    await _minute(
        bd,
        ts=datetime(2026, 6, 17, 11, 0, tzinfo=timezone.utc),
        o=500, h=900, low=1, c=500, vol=999,
        source="synthetic",
    )

    out = await api.get_history(
        {"domain": "daily_bars", "root": "GC", "before": int((BASE + timedelta(days=1)).timestamp())}
    )
    assert len(out["rows"]) == 1
    row = out["rows"][0]
    assert row["high"] == 101.0
    assert row["low"] == 99.0
    assert row["close"] == 100.0  # the 11:00 decoy would otherwise be the last minute
    assert row["volume"] == 10


async def test_daily_fallback_rollover_boundary_1800_et(store) -> None:
    bd, api = store
    # The 18:00 ET session rollover: 17:59 ET vs 18:01 ET on the SAME calendar day land
    # in DIFFERENT trade dates. June = EDT (UTC-4): 21:59 UTC = 17:59 EDT (session 06-18),
    # 22:01 UTC = 18:01 EDT (session 06-19).
    await _minute(bd, ts=datetime(2026, 6, 18, 21, 59, tzinfo=timezone.utc), o=200, h=201, low=199, c=200, vol=5)
    await _minute(bd, ts=datetime(2026, 6, 18, 22, 1, tzinfo=timezone.utc), o=300, h=301, low=299, c=300, vol=7)

    out = await api.get_history(
        {"domain": "daily_bars", "root": "GC", "before": int((BASE + timedelta(days=1)).timestamp())}
    )
    times = [r["time"] for r in out["rows"]]
    assert times == [_date_epoch(2026, 6, 18), _date_epoch(2026, 6, 19)]  # ascending, split
    by_date = {r["time"]: r for r in out["rows"]}
    assert by_date[_date_epoch(2026, 6, 18)]["close"] == 200.0
    assert by_date[_date_epoch(2026, 6, 19)]["close"] == 300.0


async def test_daily_fallback_count_based_paging_and_empty_floor(store) -> None:
    bd, api = store
    # One minute each on three consecutive trade dates (all 12:00 UTC = 08:00 EDT).
    for day, price in ((15, 150.0), (16, 160.0), (17, 170.0)):
        await _minute(
            bd, ts=datetime(2026, 6, day, 12, 0, tzinfo=timezone.utc), o=price, h=price, low=price, c=price, vol=10
        )

    before = int((BASE + timedelta(days=1)).timestamp())  # after all three
    page1 = await api.get_history({"domain": "daily_bars", "root": "GC", "before": before, "limit": 2})
    assert [r["time"] for r in page1["rows"]] == [_date_epoch(2026, 6, 16), _date_epoch(2026, 6, 17)]

    # Page older from the oldest returned trade date's epoch (strictly-before).
    page2 = await api.get_history(
        {"domain": "daily_bars", "root": "GC", "before": page1["rows"][0]["time"], "limit": 2}
    )
    assert [r["time"] for r in page2["rows"]] == [_date_epoch(2026, 6, 15)]

    # Page to the very start → empty page = end-of-history (empty floor).
    empty = await api.get_history(
        {"domain": "daily_bars", "root": "GC", "before": page2["rows"][0]["time"], "limit": 2}
    )
    assert empty["rows"] == []


async def test_daily_fallback_real_table_wins_over_aggregation(store) -> None:
    bd, api = store
    # A real daily_bars row must be returned as-is (no minute aggregation) — the fallback
    # only fires when the table yields nothing for the request.
    await _add(
        bd,
        DailyBarModel(
            trade_date=datetime(2026, 6, 17).date(),
            instrument="GCQ6",
            open=1.0, high=2.0, low=0.5, close=1.5,
            volume=999, bid_volume=500, ask_volume=499, source="real",
        ),
    )
    await _minute(bd, ts=datetime(2026, 6, 17, 12, 0, tzinfo=timezone.utc), o=100, h=100, low=100, c=100, vol=10)
    out = await api.get_history(
        {"domain": "daily_bars", "root": "GC", "before": int((BASE + timedelta(days=1)).timestamp())}
    )
    assert len(out["rows"]) == 1
    assert out["rows"][0]["close"] == 1.5  # the REAL row, not the aggregated 100.0


async def test_daily_fallback_dedups_roll_overlap_to_higher_volume_contract(store) -> None:
    bd, api = store
    # Two contracts trade on the SAME trade date (roll overlap) at DIFFERENT price ladders
    # (contango). The fallback must keep the higher-volume contract per date — NOT blend the
    # two ladders (mirrors the real-table `_dedup_date_rows`).
    await _minute(
        bd, ts=datetime(2026, 6, 17, 10, 0, tzinfo=timezone.utc),
        o=100, h=101, low=99, c=100, vol=5, instrument="GCQ6",
    )
    await _minute(
        bd, ts=datetime(2026, 6, 17, 11, 0, tzinfo=timezone.utc),
        o=2100, h=2105, low=2098, c=2103, vol=50, instrument="GCZ6",
    )
    out = await api.get_history(
        {"domain": "daily_bars", "root": "GC", "before": int((BASE + timedelta(days=1)).timestamp())}
    )
    assert len(out["rows"]) == 1
    row = out["rows"][0]
    # GCZ6 (higher volume) wins the date; a blend would give high=2105, low=99, volume=55.
    assert row["high"] == 2105.0
    assert row["low"] == 2098.0
    assert row["close"] == 2103.0
    assert row["volume"] == 50


async def test_daily_fallback_memoizes_by_before_date(store) -> None:
    bd, api = store
    await _minute(bd, ts=datetime(2026, 6, 17, 12, 0, tzinfo=timezone.utc), o=100, h=101, low=99, c=100, vol=10)
    before = int((BASE + timedelta(days=1)).timestamp())
    first = await api.get_history({"domain": "daily_bars", "root": "GC", "before": before})
    assert first["rows"][0]["high"] == 101.0

    # Mutate the tape (a higher high on the SAME completed date) then re-query with the same
    # before-date: the memo returns the prior scan (completed sessions are immutable), proving
    # the fallback is not re-scanning the whole tape on every 1D entry.
    await _minute(bd, ts=datetime(2026, 6, 17, 13, 0, tzinfo=timezone.utc), o=100, h=200, low=99, c=150, vol=10)
    second = await api.get_history({"domain": "daily_bars", "root": "GC", "before": before})
    assert second["rows"][0]["high"] == 101.0  # cached — no re-scan


async def test_daily_fallback_since_includes_prior_evening_segment(store) -> None:
    bd, api = store
    # Trade date D = 2026-06-18. Its session OPENS 18:00 ET on D-1 (2026-06-17),
    # i.e. 22:00 UTC in June's EDT — a minute bar BEFORE D midnight that still
    # belongs to D. A `since` = D-midnight scan must reach one day back to fold
    # that evening segment into the D candle, not drop it.
    await _minute(
        bd, ts=datetime(2026, 6, 17, 22, 0, tzinfo=timezone.utc),
        o=200, h=201, low=199, c=200, vol=5,
    )  # 18:00 EDT → trade date 2026-06-18 (the previous-evening open)
    await _minute(
        bd, ts=datetime(2026, 6, 18, 12, 0, tzinfo=timezone.utc),
        o=210, h=215, low=208, c=212, vol=7,
    )  # 08:00 EDT → trade date 2026-06-18 (daytime segment)

    out = await api.get_history({
        "domain": "daily_bars",
        "root": "GC",
        "before": int(BASE.timestamp()),  # 2026-06-20, after D
        "since": _date_epoch(2026, 6, 18),  # D midnight
    })

    assert len(out["rows"]) == 1
    row = out["rows"][0]
    assert row["time"] == _date_epoch(2026, 6, 18)
    assert row["open"] == 200.0  # the 22:00 UTC previous-evening bar folds first
    assert row["high"] == 215.0
    assert row["low"] == 199.0
    assert row["close"] == 212.0
    assert row["volume"] == 12  # 5 + 7 summed across the two segments


# ── options_strikes: dte REQUIRED + band + cap ───────────────────────────────


async def test_options_strikes_dte_required(store) -> None:
    _bd, api = store
    with pytest.raises(BadRequestError) as exc:
        await api.get_history({"domain": "options_strikes", "symbol": "GC", "params": {}})
    assert str(exc.value) == "dte_required"


async def test_options_strikes_band_and_dte_filter(store) -> None:
    bd, api = store
    async with bd.get_bd_session() as session:
        snap = OptionsSnapshotModel(
            symbol="GC",
            provider="rithmic",
            fetched_at=BASE,
            spot_price=2350.0,
            total_gex_oi=1.0,
        )
        session.add(snap)
        await session.flush()
        snap_id = snap.id
        # DTE 0 strikes: one in-band (2360), one out-of-band (2600); one DTE 5.
        # Explicit ids: sqlite cannot auto-generate a composite-PK id (only a
        # sole INTEGER PRIMARY KEY aliases the rowid); Postgres IDENTITY fills them.
        session.add_all(
            [
                OptionsStrikeDataModel(
                    id=1, fetched_at=BASE, snapshot_id=snap_id, strike=2360.0,
                    expiration=BASE.isoformat(), option_type="call",
                ),
                OptionsStrikeDataModel(
                    id=2, fetched_at=BASE, snapshot_id=snap_id, strike=2600.0,
                    expiration=BASE.isoformat(), option_type="call",
                ),
                OptionsStrikeDataModel(
                    id=3, fetched_at=BASE, snapshot_id=snap_id, strike=2360.0,
                    expiration=(BASE + timedelta(days=5)).isoformat(), option_type="put",
                ),
            ]
        )

    out = await api.get_history(
        {
            "domain": "options_strikes",
            "symbol": "GC",
            "before": int((BASE + timedelta(hours=1)).timestamp()),
            "params": {"dte": 0, "band_pct": 0.05},
        }
    )
    strikes = {r["strike"] for r in out["rows"]}
    # DTE 0 + within 5% of 2350 (≈2237–2462) → only 2360 matches.
    assert strikes == {2360.0}


# ── auth-gate (enforced at the server message router) ────────────────────────


async def test_get_history_requires_auth() -> None:
    from unittest.mock import AsyncMock, MagicMock

    from booksmart.config import WebSocketAuthConfig
    from booksmart.core.event_bus import EventBus
    from booksmart.websocket import auth as ws_auth
    from booksmart.websocket.server import WebSocketServer

    server = WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("p"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
    )
    replies: list[dict] = []

    async def _capture(ws, req_id, *, ok, data=None, error=None):
        replies.append({"ok": ok, "error": error})

    server._send_reply = _capture
    ws = MagicMock()
    ws.booksmart_authenticated = False
    ws.send = AsyncMock()
    ws.remote_address = ("127.0.0.1", 1)

    await server._handle_client_message(
        ws, json.dumps({"action": "get_history", "reqId": "r1", "domain": "delta"})
    )
    assert replies == [{"ok": False, "error": "unauthorized"}]


async def test_get_history_no_api_returns_empty() -> None:
    from booksmart.config import WebSocketAuthConfig
    from booksmart.core.event_bus import EventBus
    from booksmart.websocket import auth as ws_auth
    from booksmart.websocket.server import WebSocketServer

    server = WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("p"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
    )
    out = await server._dispatch_history_action("get_history", {"domain": "delta"})
    assert out == {"instrument": "", "rows": []}


# ── full-cap history page stays under 256 KiB (D27) ──────────────────────────


async def test_full_cap_history_page_under_256kib(store) -> None:
    bd, api = store
    # Seed >1000 large-trade rows across distinct timestamps.
    rows = [
        LargeTradeAlertModel(
            ts=BASE + timedelta(seconds=i),
            instrument="GCQ6",
            threshold_contracts=20,
            trade_volume=40,
            side="BUY",
            price=2350.0,
            trade_id=f"lt-{i}",
        )
        for i in range(1200)
    ]
    await _add(bd, *rows)
    out = await api.get_history(
        {"domain": "large_trades", "instrument": "GCQ6", "before": int((BASE + timedelta(days=1)).timestamp()), "limit": 1000}
    )
    assert 0 < len(out["rows"]) <= 1000
    assert len(json.dumps(out).encode("utf-8")) < 256 * 1024

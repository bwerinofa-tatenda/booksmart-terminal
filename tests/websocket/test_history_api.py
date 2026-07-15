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
    from booksmart.core import booksmart_data_models  # noqa: F401
    from booksmart.core import models  # noqa: F401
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

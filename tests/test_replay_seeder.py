from __future__ import annotations

import asyncio
import json
import logging
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

import booksmart.core.runtime_flags as runtime_flags
from booksmart.backfill.seeder import _DEFAULT_SEED_DELTA_HOURS, ReplaySeeder
from booksmart.config import Settings
from booksmart.core.event_bus import EventBus
from booksmart.core.types import (
    BBOEvent,
    DeltaUpdate,
    Side,
    SVIUpdate,
    TradeEvent,
)
from booksmart.indicators.absorption.config import AbsorptionConfig
from booksmart.indicators.absorption.detector import AbsorptionDetector
from booksmart.indicators.delta.tracker import DeltaTracker
from booksmart.indicators.large_trades import LargeTradeTracker
from booksmart.indicators.liquidity.clustering import LiquidityClusterer
from booksmart.indicators.liquidity.config import HeatmapConfig
from booksmart.indicators.svi.config import SVIConfig
from booksmart.indicators.svi.tracker import SVITracker
from booksmart.indicators.volume_profile.tracker import VolumeProfileTracker
from booksmart.main import _event_predates_capture_boundary, register_indicator_output_handlers
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
from booksmart.options.uoa.adv_fetcher import ADVFetcher
from booksmart.options.uoa.detector import UOADetector

NOW = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)
INSTRUMENT = "GCM6"
OPTION_SYMBOL = "OGQ6C2300"


@pytest.fixture(autouse=True)
def _reset_seeding_flag():
    runtime_flags.set_seeding_active(False)
    yield
    runtime_flags.set_seeding_active(False)


class _FakeBatchWriter:
    def __init__(self) -> None:
        self.rows: list[tuple[str, dict]] = []

    def add(self, table_key: str, row: dict) -> None:
        self.rows.append((table_key, row))


class _FakeBot:
    def __init__(self) -> None:
        self.calls: list[tuple[str, str]] = []

    async def broadcast_svi_alert(self, text: str) -> None:
        self.calls.append(("broadcast_svi_alert", text))

    async def broadcast_large_trade(self, text: str) -> None:
        self.calls.append(("broadcast_large_trade", text))

    async def broadcast_liquidity_marker(self, text: str) -> None:
        self.calls.append(("broadcast_liquidity_marker", text))

    async def broadcast_absorption(self, text: str) -> None:
        self.calls.append(("broadcast_absorption", text))

    async def broadcast_sweep(self, text: str) -> None:
        self.calls.append(("broadcast_sweep", text))

    async def broadcast_uoa(self, text: str) -> None:
        self.calls.append(("broadcast_uoa", text))


class _FakeLevelReactionMonitor:
    def on_marker(self, event) -> None:
        pass

    def on_absorption(self, event) -> None:
        pass

    def on_sweep(self, event) -> None:
        pass

    def on_trade(self, event) -> None:
        pass


class _NoopOptionsEngine:
    def __init__(self, symbol: str = "GC") -> None:
        self.config = SimpleNamespace(symbol=symbol)

    async def seed_oi_baseline(self, now: datetime | None = None) -> int:
        return 0


class _SlowOptionsEngine:
    def __init__(self, sleep_seconds: float, symbol: str = "GC") -> None:
        self.config = SimpleNamespace(symbol=symbol)
        self.sleep_seconds = sleep_seconds

    async def seed_oi_baseline(self, now: datetime | None = None) -> int:
        await asyncio.sleep(self.sleep_seconds)
        return 0


class _GreeksReadyFeed:
    @staticmethod
    def provides_greeks() -> bool:
        return True


class _StubOptionsRepository:
    def __init__(self, snapshot: dict, strike_rows: list[dict]) -> None:
        self._snapshot = snapshot
        self._strike_rows = strike_rows

    async def get_latest_snapshot(self, symbol: str) -> dict | None:
        return self._snapshot if self._snapshot.get("symbol") == symbol else None

    async def get_strikes_by_snapshot(self, snapshot_id: int) -> list[dict]:
        if snapshot_id != int(self._snapshot["id"]):
            return []
        return list(self._strike_rows)


class _LateProgramPublishSeeder(ReplaySeeder):
    """A seeder that publishes a late event during ``_seed_uoa`` (any output event
    exercises the same publish_sync-drain-before-flag-clear guarantee)."""

    def __init__(self, session_factory, indicators_bundle, settings, event_bus: EventBus) -> None:
        super().__init__(session_factory, indicators_bundle, settings)
        self._event_bus = event_bus

    async def _seed_uoa(self, now: datetime) -> int:
        self._event_bus.publish_sync(
            DeltaUpdate(
                instrument=INSTRUMENT,
                timestamp=now,
                timeframes={
                    "5m": {
                        "delta": 10,
                        "buy_volume": 10,
                        "sell_volume": 0,
                        "imbalance": 1.0,
                        "delta_rate": 1.0,
                        "trade_count": 1,
                    }
                },
                session_cvd=10,
            )
        )
        return 0


async def _make_session_factory():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
        await conn.exec_driver_sql(
            """
            CREATE TABLE trades (
                ts TIMESTAMP NOT NULL,
                instrument TEXT NOT NULL,
                price REAL NOT NULL,
                volume INTEGER NOT NULL,
                side INTEGER NOT NULL,
                aggressor_raw INTEGER,
                trade_id TEXT NOT NULL,
                source TEXT NOT NULL,
                PRIMARY KEY (ts, instrument, trade_id)
            )
            """
        )
        await conn.exec_driver_sql(
            """
            CREATE TABLE data_coverage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_type TEXT NOT NULL,
                instrument TEXT NOT NULL,
                start_ts TIMESTAMP NOT NULL,
                end_ts TIMESTAMP NOT NULL,
                source TEXT NOT NULL,
                created_at TIMESTAMP,
                updated_at TIMESTAMP
            )
            """
        )
        await conn.exec_driver_sql(
            """
            CREATE TABLE bbo_quotes (
                ts TIMESTAMP NOT NULL,
                instrument TEXT NOT NULL,
                bid REAL,
                ask REAL,
                bid_size INTEGER,
                ask_size INTEGER,
                PRIMARY KEY (ts, instrument)
            )
            """
        )
        await conn.exec_driver_sql(
            """
            CREATE TABLE large_trade_alerts (
                ts TIMESTAMP NOT NULL,
                instrument TEXT NOT NULL,
                threshold_contracts INTEGER,
                trade_volume INTEGER,
                side TEXT,
                price REAL,
                trade_id TEXT NOT NULL,
                PRIMARY KEY (ts, instrument, trade_id)
            )
            """
        )
        await conn.exec_driver_sql(
            """
            CREATE TABLE clusterer_checkpoints (
                ts TIMESTAMP NOT NULL,
                instrument TEXT NOT NULL,
                checkpoints TEXT,
                PRIMARY KEY (ts, instrument)
            )
            """
        )
        await conn.exec_driver_sql(
            """
            CREATE TABLE options_trades (
                ts TIMESTAMP NOT NULL,
                symbol TEXT NOT NULL,
                underlying TEXT,
                exchange TEXT,
                price REAL NOT NULL,
                volume INTEGER NOT NULL,
                aggressor INTEGER,
                trade_id TEXT NOT NULL,
                PRIMARY KEY (ts, symbol, trade_id)
            )
            """
        )
        await conn.exec_driver_sql(
            """
            CREATE TABLE uoa_adv_state (
                symbol TEXT NOT NULL,
                trade_date DATE NOT NULL,
                session_volume INTEGER,
                session_premium REAL,
                PRIMARY KEY (symbol, trade_date)
            )
            """
        )

    session_maker = async_sessionmaker(engine, expire_on_commit=False)

    @asynccontextmanager
    async def _factory():
        session = session_maker()
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

    return engine, _factory


async def _insert_trade_rows(session_factory, rows: list[dict]) -> None:
    async with session_factory() as session:
        for row in rows:
            await session.execute(
                text(
                    """
                    INSERT INTO trades
                    (ts, instrument, price, volume, side, aggressor_raw, trade_id, source)
                    VALUES
                    (:ts, :instrument, :price, :volume, :side, :aggressor_raw, :trade_id, :source)
                    """
                ),
                row,
            )


async def _insert_bbo_rows(session_factory, rows: list[dict]) -> None:
    async with session_factory() as session:
        for row in rows:
            await session.execute(
                text(
                    """
                    INSERT INTO bbo_quotes
                    (ts, instrument, bid, ask, bid_size, ask_size)
                    VALUES
                    (:ts, :instrument, :bid, :ask, :bid_size, :ask_size)
                    """
                ),
                row,
            )


async def _insert_option_trade_rows(session_factory, rows: list[dict]) -> None:
    async with session_factory() as session:
        for row in rows:
            await session.execute(
                text(
                    """
                    INSERT INTO options_trades
                    (ts, symbol, underlying, exchange, price, volume, aggressor, trade_id)
                    VALUES
                    (:ts, :symbol, :underlying, :exchange, :price, :volume, :aggressor, :trade_id)
                    """
                ),
                row,
            )


async def _insert_coverage_row(
    session_factory,
    *,
    data_type: str,
    instrument: str,
    start_ts: datetime,
    end_ts: datetime,
    source: str,
) -> None:
    async with session_factory() as session:
        await session.execute(
            text(
                """
                INSERT INTO data_coverage
                (data_type, instrument, start_ts, end_ts, source, created_at, updated_at)
                VALUES
                (:data_type, :instrument, :start_ts, :end_ts, :source, :created_at, :updated_at)
                """
            ),
            {
                "data_type": data_type,
                "instrument": instrument,
                "start_ts": start_ts,
                "end_ts": end_ts,
                "source": source,
                "created_at": NOW,
                "updated_at": NOW,
            },
        )


async def _insert_large_trade_alert(
    session_factory,
    *,
    ts: datetime = NOW - timedelta(minutes=3),
    instrument: str = INSTRUMENT,
    side: str = "BUY",
    trade_id: str = "lt-1",
) -> None:
    async with session_factory() as session:
        await session.execute(
            text(
                """
                INSERT INTO large_trade_alerts
                (ts, instrument, threshold_contracts, trade_volume, side, price, trade_id)
                VALUES
                (:ts, :instrument, :threshold_contracts, :trade_volume, :side, :price, :trade_id)
                """
            ),
            {
                "ts": ts,
                "instrument": instrument,
                "threshold_contracts": 100,
                "trade_volume": 140,
                "side": side,
                "price": 2300.4,
                "trade_id": trade_id,
            },
        )


async def _insert_clusterer_checkpoint(session_factory) -> list[dict]:
    checkpoints = [
        {"qualified_bins": [2299.9, 2300.0]},
        {"qualified_bins": [2300.1]},
    ]
    async with session_factory() as session:
        await session.execute(
            text(
                """
                INSERT INTO clusterer_checkpoints
                (ts, instrument, checkpoints)
                VALUES
                (:ts, :instrument, :checkpoints)
                """
            ),
            {
                "ts": NOW - timedelta(hours=1),
                "instrument": INSTRUMENT,
                "checkpoints": json.dumps(checkpoints),
            },
        )
    return checkpoints


async def _insert_uoa_rows(session_factory) -> None:
    async with session_factory() as session:
        await session.execute(
            text(
                """
                INSERT INTO uoa_adv_state
                (symbol, trade_date, session_volume, session_premium)
                VALUES
                (:symbol, :trade_date, :session_volume, :session_premium)
                """
            ),
            {
                "symbol": OPTION_SYMBOL,
                "trade_date": date(2026, 6, 12),
                "session_volume": 150,
                "session_premium": 120000.0,
            },
        )
        await session.execute(
            text(
                """
                INSERT INTO uoa_adv_state
                (symbol, trade_date, session_volume, session_premium)
                VALUES
                (:symbol, :trade_date, :session_volume, :session_premium)
                """
            ),
            {
                "symbol": OPTION_SYMBOL,
                "trade_date": date(2026, 6, 13),
                "session_volume": 180,
                "session_premium": 140000.0,
            },
        )
        await session.execute(
            text(
                """
                INSERT INTO options_trades
                (ts, symbol, underlying, exchange, price, volume, aggressor, trade_id)
                VALUES
                (:ts, :symbol, :underlying, :exchange, :price, :volume, :aggressor, :trade_id)
                """
            ),
            {
                "ts": NOW - timedelta(minutes=5),
                "symbol": OPTION_SYMBOL,
                "underlying": "GC",
                "exchange": "COMEX",
                "price": 12.5,
                "volume": 10,
                "aggressor": 1,
                "trade_id": "opt-1",
            },
        )
        await session.execute(
            text(
                """
                INSERT INTO options_trades
                (ts, symbol, underlying, exchange, price, volume, aggressor, trade_id)
                VALUES
                (:ts, :symbol, :underlying, :exchange, :price, :volume, :aggressor, :trade_id)
                """
            ),
            {
                "ts": NOW - timedelta(minutes=2),
                "symbol": OPTION_SYMBOL,
                "underlying": "GC",
                "exchange": "COMEX",
                "price": 13.0,
                "volume": 12,
                "aggressor": 1,
                "trade_id": "opt-2",
            },
        )


def _build_trade_rows(now: datetime) -> tuple[list[dict], dict[str, int]]:
    rows: list[dict] = []
    buy_volume = 0
    sell_volume = 0

    for index in range(12):
        ts = now - timedelta(minutes=59) + timedelta(seconds=index * 50)
        volume = 60
        rows.append(
            {
                "ts": ts,
                "instrument": INSTRUMENT,
                "price": 2299.9 if index % 2 == 0 else 2300.2,
                "volume": volume,
                "side": 2,
                "aggressor_raw": 2,
                "trade_id": f"abs-{index}",
                "source": "live",
            }
        )
        sell_volume += volume

    for index in range(20):
        ts = now - timedelta(minutes=9) + timedelta(seconds=index * 20)
        volume = 500
        # Four prints hold the POC bin; the remaining sixteen step one bin each
        # so the seeded profile occupies seventeen bins in total. It used to
        # occupy four, which is under ``volume_profile.min_occupied_bins`` on
        # every product and so published no POC to assert on; ten cleared the
        # floors of the day and went back under when D268 raised them to
        # ES 20 / GC 16 / NQ 18. A four-bin profile was never what a replay
        # produces either: ``seed_bar`` spreads each bar's volume across every
        # bin its range overlaps.
        price = 2300.0 if index < 4 else round(2300.0 + (index - 3) * 0.1, 1)
        rows.append(
            {
                "ts": ts,
                "instrument": INSTRUMENT,
                "price": price,
                "volume": volume,
                "side": 1,
                "aggressor_raw": 1,
                "trade_id": f"svi-{index}",
                "source": "live",
            }
        )
        buy_volume += volume

    rows.sort(key=lambda row: (row["ts"], row["trade_id"]))
    return rows, {
        "buy_volume": buy_volume,
        "sell_volume": sell_volume,
        "delta": buy_volume - sell_volume,
        "trade_count": len(rows),
    }


def _build_bbo_rows(trade_rows: list[dict]) -> list[dict]:
    rows = []
    for index, trade in enumerate(
        row for row in trade_rows if row["ts"] >= NOW - timedelta(minutes=10)
    ):
        rows.append(
            {
                "ts": trade["ts"],
                "instrument": trade["instrument"],
                "bid": trade["price"] - 0.1,
                "ask": trade["price"] + 0.1,
                "bid_size": 10 + index,
                "ask_size": 12 + index,
            }
        )
    return rows


def _build_bundle(event_bus: EventBus, *, options_engine=None):
    fake_writer = _FakeBatchWriter()
    fake_bot = _FakeBot()
    register_indicator_output_handlers(
        event_bus,
        batch_writer=fake_writer,
        bot=fake_bot,
        market_data_allowed=lambda now=None: True,
        level_reaction_monitor=_FakeLevelReactionMonitor(),
        uoa_signal_provider=None,
    )

    delta = DeltaTracker(event_bus)
    svi = SVITracker(event_bus, config=SVIConfig())
    volume_profile = VolumeProfileTracker(bin_size=0.1)
    absorption = AbsorptionDetector(event_bus, config=AbsorptionConfig())
    large_trades = LargeTradeTracker()
    clusterer = LiquidityClusterer(HeatmapConfig())
    adv_fetcher = ADVFetcher()
    uoa_detector = UOADetector(adv_fetcher=adv_fetcher)
    bundle = SimpleNamespace(
        delta=delta,
        svi=svi,
        volume_profile=volume_profile,
        absorption=absorption,
        large_trades=large_trades,
        clusterer=clusterer,
        options_engine=options_engine or _NoopOptionsEngine(),
        adv_fetcher=adv_fetcher,
        uoa_detector=uoa_detector,
    )
    return bundle, fake_writer, fake_bot


async def test_replay_seeder_populates_trade_suites_and_suppresses_side_effects():
    engine, session_factory = await _make_session_factory()
    try:
        trade_rows, expected = _build_trade_rows(NOW)
        bbo_rows = _build_bbo_rows(trade_rows)
        await _insert_trade_rows(session_factory, trade_rows)
        await _insert_bbo_rows(session_factory, bbo_rows)
        await _insert_coverage_row(
            session_factory,
            data_type="bbo",
            instrument=INSTRUMENT,
            start_ts=NOW - timedelta(minutes=10),
            end_ts=NOW,
            source="live",
        )
        await _insert_large_trade_alert(session_factory)
        checkpoints = await _insert_clusterer_checkpoint(session_factory)
        await _insert_uoa_rows(session_factory)

        event_bus = EventBus()
        delta_events: list[DeltaUpdate] = []
        svi_updates: list[SVIUpdate] = []
        event_bus.subscribe(DeltaUpdate, lambda event: delta_events.append(event))
        event_bus.subscribe(SVIUpdate, lambda event: svi_updates.append(event))

        bundle, fake_writer, fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        await seeder.seed(NOW)

        delta_state = bundle.delta.get_state(INSTRUMENT)
        assert delta_state["timeframes"]["5m"]["trade_count"] > 0
        assert delta_state["timeframes"]["1h"]["trade_count"] == expected["trade_count"]
        assert delta_state["timeframes"]["1h"]["buy_volume"] == expected["buy_volume"]
        assert delta_state["timeframes"]["1h"]["sell_volume"] == expected["sell_volume"]
        assert delta_state["timeframes"]["1h"]["delta"] == expected["delta"]
        assert delta_state["timeframes"]["8h"]["delta"] == expected["delta"]

        svi_state = await bundle.svi.get_current_state(INSTRUMENT)
        assert svi_state["flow_regime"] != "WARMING_UP"
        assert svi_state["buckets_completed"] >= 20

        vp_state = bundle.volume_profile.get_state(INSTRUMENT)
        assert vp_state["poc"] == 2300.0

        assert len(bundle.absorption._volume_history) > 0
        assert bundle.clusterer.get_checkpoints_serializable() == checkpoints
        assert len(bundle.large_trades.get_state(now=NOW)["recent_alerts"]) == 1
        assert bundle.uoa_detector.get_session_volumes()[OPTION_SYMBOL] == 22

        # R2 (2026-07-27): delta is SILENT during the replay — this used to assert
        # the opposite. Nothing consumed those updates even then: the two
        # DeltaUpdate subscribers are ``_persist_delta_update``, which returns on
        # this very flag (and the empty ``fake_writer.rows`` below is that same
        # fact), and ``flow_absorption.on_delta_update``, which gates on
        # ``returns_points`` — None throughout, because the bar series it reads is
        # warmed AFTER the seed. Building each update is quadratic in flushed
        # trade-seconds, and on the real ES 8h window that measured 32.23s of a
        # 120s ``seed_timeout_seconds`` budget: the ES and NQ seeds were cancelled
        # every restart, truncating the volume profile fed by the same loop.
        assert delta_events == []
        # SVI still emits, deliberately: its arm measured 0.23s on that same
        # window, so it costs nothing worth gating.
        assert svi_updates
        assert fake_writer.rows == []
        assert fake_bot.calls == []
        assert runtime_flags.is_seeding_active() is False
    finally:
        await engine.dispose()


async def test_replay_seeder_excludes_trades_at_or_after_live_boundary():
    engine, session_factory = await _make_session_factory()
    boundary = NOW - timedelta(minutes=1)
    try:
        await _insert_trade_rows(
            session_factory,
            [
                {
                    "ts": boundary - timedelta(seconds=1),
                    "instrument": INSTRUMENT,
                    "price": 2300.0,
                    "volume": 5,
                    "side": 1,
                    "aggressor_raw": 1,
                    "trade_id": "before-boundary",
                    "source": "live",
                },
                {
                    "ts": boundary,
                    "instrument": INSTRUMENT,
                    "price": 2300.1,
                    "volume": 7,
                    "side": 1,
                    "aggressor_raw": 1,
                    "trade_id": "at-boundary",
                    "source": "live",
                },
                {
                    "ts": boundary + timedelta(seconds=1),
                    "instrument": INSTRUMENT,
                    "price": 2300.2,
                    "volume": 9,
                    "side": 2,
                    "aggressor_raw": 2,
                    "trade_id": "after-boundary",
                    "source": "live",
                },
            ],
        )

        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        await seeder.seed(NOW, boundary=boundary)

        delta_state = bundle.delta.get_state(INSTRUMENT)
        assert delta_state["timeframes"]["1h"]["trade_count"] == 1
        assert delta_state["timeframes"]["1h"]["buy_volume"] == 5
        assert delta_state["timeframes"]["1h"]["sell_volume"] == 0
        assert delta_state["timeframes"]["1h"]["delta"] == 5
    finally:
        await engine.dispose()


def test_capture_boundary_gate_skips_only_pre_started_at_events():
    boundary = NOW

    assert _event_predates_capture_boundary(
        TradeEvent(
            instrument=INSTRUMENT,
            exchange_timestamp=boundary - timedelta(microseconds=1),
            price=2300.0,
            volume=1,
            side=Side.BUY,
            trade_id="trade-before",
        ),
        boundary,
    )
    assert not _event_predates_capture_boundary(
        TradeEvent(
            instrument=INSTRUMENT,
            exchange_timestamp=boundary,
            price=2300.0,
            volume=1,
            side=Side.BUY,
            trade_id="trade-at",
        ),
        boundary,
    )
    assert _event_predates_capture_boundary(
        BBOEvent(
            instrument=INSTRUMENT,
            timestamp=boundary - timedelta(microseconds=1),
            bid=2299.9,
            bid_size=10,
            ask=2300.1,
            ask_size=12,
        ),
        boundary,
    )
    assert not _event_predates_capture_boundary(
        BBOEvent(
            instrument=INSTRUMENT,
            timestamp=boundary,
            bid=2299.9,
            bid_size=10,
            ask=2300.1,
            ask_size=12,
        ),
        boundary,
    )
    # boundary=None ⇒ never predates, regardless of event type.
    assert not _event_predates_capture_boundary(
        TradeEvent(
            instrument=INSTRUMENT,
            exchange_timestamp=boundary,
            price=2300.0,
            volume=1,
            side=Side.BUY,
            trade_id="trade-no-boundary",
        ),
        None,
    )


async def test_replay_seeder_uses_session_open_for_uoa_trade_window():
    engine, session_factory = await _make_session_factory()
    session_now = datetime(2026, 6, 15, 0, 30, tzinfo=timezone.utc)
    session_open = datetime(2026, 6, 14, 22, 0, tzinfo=timezone.utc)
    try:
        await _insert_option_trade_rows(
            session_factory,
            [
                {
                    "ts": session_open - timedelta(minutes=1),
                    "symbol": OPTION_SYMBOL,
                    "underlying": "GC",
                    "exchange": "COMEX",
                    "price": 12.0,
                    "volume": 50,
                    "aggressor": 1,
                    "trade_id": "pre-open",
                },
                {
                    "ts": session_open + timedelta(minutes=15),
                    "symbol": OPTION_SYMBOL,
                    "underlying": "GC",
                    "exchange": "COMEX",
                    "price": 12.5,
                    "volume": 7,
                    "aggressor": 1,
                    "trade_id": "post-open-1",
                },
                {
                    "ts": session_now - timedelta(minutes=20),
                    "symbol": OPTION_SYMBOL,
                    "underlying": "GC",
                    "exchange": "COMEX",
                    "price": 13.0,
                    "volume": 11,
                    "aggressor": 1,
                    "trade_id": "post-open-2",
                },
            ],
        )

        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument="", seed_delta_hours=8),
        )

        await seeder.seed(session_now)

        assert bundle.uoa_detector.get_session_volumes()[OPTION_SYMBOL] == 18
    finally:
        await engine.dispose()


async def test_live_queue_events_wait_until_seed_completion():
    engine, session_factory = await _make_session_factory()
    try:
        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(
            event_bus,
            options_engine=_SlowOptionsEngine(0.05),
        )
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        live_queue: asyncio.Queue[TradeEvent] = asyncio.Queue(maxsize=50_000)
        await live_queue.put(
            TradeEvent(
                instrument=INSTRUMENT,
                exchange_timestamp=NOW,
                price=2300.5,
                volume=25,
                side=Side.BUY,
                trade_id="live-1",
            )
        )

        seed_task = asyncio.create_task(seeder.seed(NOW))
        await asyncio.sleep(0.01)
        assert live_queue.qsize() == 1
        await seed_task

        processed = await asyncio.wait_for(live_queue.get(), timeout=1.0)
        assert processed.trade_id == "live-1"
        assert live_queue.empty()
    finally:
        await engine.dispose()


async def test_replay_seeder_drains_publish_sync_tasks_before_clearing_seed_flag():
    engine, session_factory = await _make_session_factory()
    try:
        event_bus = EventBus()
        bundle, fake_writer, fake_bot = _build_bundle(event_bus)
        seeder = _LateProgramPublishSeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument="", seed_delta_hours=8),
            event_bus,
        )

        await seeder.seed(NOW)
        await asyncio.sleep(0)

        assert fake_writer.rows == []
        assert fake_bot.calls == []
        assert runtime_flags.is_seeding_active() is False
    finally:
        await engine.dispose()


async def test_seed_timeout_clears_seeding_flag():
    engine, session_factory = await _make_session_factory()
    try:
        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(
            event_bus,
            options_engine=_SlowOptionsEngine(0.2),
        )
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        with pytest.raises(asyncio.TimeoutError):
            await asyncio.wait_for(seeder.seed(NOW), timeout=0.01)

        assert runtime_flags.is_seeding_active() is False
    finally:
        await engine.dispose()


async def test_replay_seeder_restores_clusterer_into_live_heatmap_reference():
    engine, session_factory = await _make_session_factory()
    try:
        checkpoints = await _insert_clusterer_checkpoint(session_factory)

        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(event_bus)
        stale_clusterer = bundle.clusterer
        live_clusterer = LiquidityClusterer(HeatmapConfig())
        bundle.heatmap = SimpleNamespace(_clusterer=live_clusterer)

        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        await seeder.seed(NOW)

        assert live_clusterer.get_checkpoints_serializable() == checkpoints
        assert stale_clusterer.get_checkpoints_serializable() == []
    finally:
        await engine.dispose()


async def test_seed_oi_baseline_uses_collision_free_symbol_key():
    repository = _StubOptionsRepository(
        snapshot={"id": 7, "symbol": "GC", "fetched_at": NOW},
        strike_rows=[
            {
                "strike": 2650.0,
                "expiration": datetime(2026, 8, 21, 17, 30, tzinfo=timezone.utc).isoformat(),
                "option_type": "call",
                "open_interest": 42,
            }
        ],
    )
    engine = OptionsEngine(
        feed=_GreeksReadyFeed(),
        config=SimpleNamespace(symbol="GC"),
        repository=repository,
    )

    seeded = await engine.seed_oi_baseline(NOW)

    assert seeded == 1
    # Collision-free key: {expiry_date}|{C/P}|{strike} (P9.12).
    assert engine._seeded_oi_by_symbol["2026-08-21|C|2650"] == 42

    snapshot = engine._calculate_from_chain(
        OptionsChainSnapshot(
            underlying="GC",
            spot_price=2600.0,
            quotes=[
                OptionQuote(
                    symbol="OGQ6 C2650",
                    underlying="GC",
                    strike=2650.0,
                    expiration=datetime(2026, 8, 21, 17, 30, tzinfo=timezone.utc),
                    option_type=OptionType.CALL,
                    bid=10.0,
                    ask=10.5,
                    volume=0,
                    open_interest=0,
                    timestamp=NOW,
                    delta=0.5,
                    gamma=0.02,
                    iv=0.2,
                )
            ],
            timestamp=NOW,
            provider="rithmic",
        ),
        now=NOW,
    )

    assert snapshot["oi_coverage"] == 1.0


async def test_seed_after_a_long_closure_restores_the_baseline():
    # A restart inside a holiday weekend is the only time this seed is needed, and it
    # is exactly when the newest snapshot predates the closure (gc-oi-dark-2026-09-08).
    closure_age = timedelta(hours=33, minutes=42)
    repository = _StubOptionsRepository(
        snapshot={"id": 11, "symbol": "GC", "fetched_at": NOW - closure_age},
        strike_rows=[
            {
                "strike": strike,
                "expiration": datetime(2026, 8, 21, 17, 30, tzinfo=timezone.utc).isoformat(),
                "option_type": "call",
                "open_interest": open_interest,
            }
            for strike, open_interest in ((2600.0, 118), (2650.0, 42), (2700.0, 7))
        ],
    )
    engine = OptionsEngine(
        feed=_GreeksReadyFeed(),
        config=SimpleNamespace(symbol="GC"),
        repository=repository,
    )

    seeded = await engine.seed_oi_baseline(NOW)

    assert seeded == 3, (
        f"seeded {seeded} of the snapshot's 3 OI-positive strikes from a baseline "
        f"{closure_age.total_seconds() / 3600:.1f}h old; a stale baseline is what a "
        "restart during a long closure has, and the alternative to it is zero OI"
    )


# ── reseed_svi: the daily 21/22 UTC reset used to wipe SVI with no re-warm ────
# D134 / #68. reset_session() zeroes _total_buckets_completed, and nothing put it
# back, so every product re-entered the 18:00 ET reopen warm-up gated. ES needs
# warm_up_buckets * bucket_volume = 80k contracts at 1-2 buckets/hour overnight,
# i.e. 10-20h — gated by construction on a perfect feed, which is why this looked
# like a feed defect for three re-rootings.


async def test_reseed_svi_restores_the_warmup_the_daily_reset_wiped():
    engine, session_factory = await _make_session_factory()
    try:
        trade_rows, _expected = _build_trade_rows(NOW)
        await _insert_trade_rows(session_factory, trade_rows)

        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        await seeder.seed(NOW)
        warm = await bundle.svi.get_current_state(INSTRUMENT)
        assert warm["buckets_completed"] >= bundle.svi.config.warm_up_buckets

        # The 21:00/22:00 UTC cron wipe.
        bundle.svi.reset_session()
        wiped = await bundle.svi.get_current_state(INSTRUMENT)
        assert wiped["buckets_completed"] == 0
        assert wiped["flow_regime"] == "WARMING_UP"

        buckets = await seeder.reseed_svi(NOW)

        rewarmed = await bundle.svi.get_current_state(INSTRUMENT)
        assert buckets >= bundle.svi.config.warm_up_buckets
        assert rewarmed["buckets_completed"] == buckets
        assert rewarmed["flow_regime"] != "WARMING_UP"
    finally:
        await engine.dispose()


async def test_reseed_svi_touches_only_svi_so_live_indicators_do_not_double_count():
    """Delta/VP/absorption/large-trades were NOT reset — replaying them double-counts.

    This is the test that rejects the obvious wrong fix of calling ``seed()``
    again from the reset cron.
    """
    engine, session_factory = await _make_session_factory()
    try:
        trade_rows, _expected = _build_trade_rows(NOW)
        await _insert_trade_rows(session_factory, trade_rows)
        await _insert_large_trade_alert(session_factory)

        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        await seeder.seed(NOW)
        delta_before = bundle.delta.get_state(INSTRUMENT)["timeframes"]["1h"]["trade_count"]
        vp_before = bundle.volume_profile.get_state(INSTRUMENT)
        absorption_before = len(bundle.absorption._volume_history)
        alerts_before = len(bundle.large_trades.get_state(now=NOW)["recent_alerts"])
        assert delta_before > 0 and absorption_before > 0

        bundle.svi.reset_session()
        await seeder.reseed_svi(NOW)

        assert (
            bundle.delta.get_state(INSTRUMENT)["timeframes"]["1h"]["trade_count"]
            == delta_before
        )
        assert bundle.volume_profile.get_state(INSTRUMENT) == vp_before
        assert len(bundle.absorption._volume_history) == absorption_before
        assert len(bundle.large_trades.get_state(now=NOW)["recent_alerts"]) == alerts_before
    finally:
        await engine.dispose()


async def test_the_seed_restores_the_day_of_large_prints_and_not_only_the_last_ten():
    engine, session_factory = await _make_session_factory()
    try:
        for i in range(12):
            await _insert_large_trade_alert(
                session_factory,
                ts=NOW - timedelta(minutes=10 + 20 * i),
                trade_id=f"lt-{i}",
            )
        await _insert_large_trade_alert(
            session_factory,
            ts=NOW - timedelta(hours=25),
            side="SELL",
            trade_id="lt-yesterday",
        )
        await _insert_large_trade_alert(
            session_factory,
            ts=NOW - timedelta(minutes=30),
            instrument="GCQ6",
            side="SELL",
            trade_id="lt-other-contract",
        )

        bundle, _fake_writer, _fake_bot = _build_bundle(EventBus())
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        await seeder.seed(NOW)

        state = bundle.large_trades.get_state(now=NOW)
        four_hours = next(row for row in state["study"]["windows"] if row["name"] == "4h")
        assert (four_hours["buy_count"], four_hours["sell_count"]) == (12, 0)
        assert state["study"]["seconds_since_sell"] is None
        assert len(state["recent_alerts"]) == 10
    finally:
        await engine.dispose()


async def test_the_seed_leaves_a_print_older_than_a_day_in_the_database():
    engine, session_factory = await _make_session_factory()
    try:
        await _insert_large_trade_alert(
            session_factory,
            ts=NOW - timedelta(hours=25),
            side="SELL",
            trade_id="lt-yesterday",
        )
        bundle, _fake_writer, _fake_bot = _build_bundle(EventBus())
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        await seeder.seed(NOW)

        an_hour_after_it = bundle.large_trades.get_state(now=NOW - timedelta(hours=24))
        assert an_hour_after_it["study"]["last_print"] is None, "the seed held a day-old print"
    finally:
        await engine.dispose()


async def test_reseed_svi_holds_seeding_active_for_the_whole_replay():
    """Otherwise the replay broadcasts and persists ~20 bucket closes as if live.

    The output handlers and the delta tracker read ``runtime_flags.SEEDING_ACTIVE``
    directly, so the flag — not the call site — is what suppresses them.
    """
    engine, session_factory = await _make_session_factory()
    try:
        trade_rows, _expected = _build_trade_rows(NOW)
        await _insert_trade_rows(session_factory, trade_rows)

        event_bus = EventBus()
        bundle, fake_writer, fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        await seeder.seed(NOW)
        bundle.svi.reset_session()
        fake_writer.rows.clear()
        fake_bot.calls.clear()

        flag_during_replay: list[bool] = []
        original_on_trade = bundle.svi.on_trade

        async def _observe(trade):
            flag_during_replay.append(runtime_flags.SEEDING_ACTIVE)
            await original_on_trade(trade)

        bundle.svi.on_trade = _observe

        await seeder.reseed_svi(NOW)

        assert flag_during_replay, "the replay fed no trades — the assertion is vacuous"
        assert all(flag_during_replay), "SEEDING_ACTIVE must be held for every replayed trade"
        assert runtime_flags.SEEDING_ACTIVE is False, "the flag must be released afterwards"
        assert fake_bot.calls == []
        assert fake_writer.rows == []
    finally:
        await engine.dispose()


async def test_reseed_svi_with_no_tape_releases_the_suppression_flag():
    """A re-seed that finds nothing must not leave SEEDING_ACTIVE latched on.

    This runs from a cron, unattended, once a day. If an empty or unreachable
    tape left the flag set, every indicator broadcast and every batch-writer row
    would be silently dropped for the rest of the process's life — the failure
    would look like "the product went quiet", with nothing in the logs tying it
    to the reset.
    """
    engine, session_factory = await _make_session_factory()
    try:
        event_bus = EventBus()
        bundle, fake_writer, fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        buckets = await seeder.reseed_svi(NOW)

        assert buckets == 0
        assert runtime_flags.SEEDING_ACTIVE is False
        assert fake_bot.calls == []
        assert fake_writer.rows == []
    finally:
        await engine.dispose()


# ── T6: a seed that replays nothing has to survive log retention ─────────────
#
# Two seeds returned zero trades outright on 2026-08-06, at 05:23 and 08:07, on
# all three products. It did not reproduce on the 2026-08-12 restart, so it is
# intermittent, and by the time anyone looked the window had aged out of
# container-log retention. Nothing outside the logs recorded that the seed had
# come back empty, so the incident is now unreachable for good.
#
# So the seed reports its yield to the caller instead of only logging it. The
# caller publishes it as a gauge, and gauges are re-written to ``system_metrics``
# on every collection cycle for the life of the process, which outlives any log
# window. The warning below is the live half; the returned count is the durable
# half, and it is the half the next occurrence actually needs.


async def test_seed_reports_a_zero_yield_when_the_replay_finds_no_trades():
    engine, session_factory = await _make_session_factory()
    try:
        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        summary = await seeder.seed(NOW)

        assert summary is not None, "the caller cannot publish a yield it is not given"
        assert summary["replay_rows"] == 0
        assert summary["svi_buckets"] == 0
    finally:
        await engine.dispose()


# ── T22 / T6: "queried and found nothing" is not "never got to query" ────────
#
# ``_run_suite`` wraps every suite in ``except Exception: return default``, so a
# seed in which every suite died still reported ``seed.complete`` and a summary
# of zeroes. Measured on the 09:10:10Z auto-heal recovery: all three products
# logged five ``seed.*_failed`` lines carrying
# ``CannotConnectNowError('the database system is starting up')`` and then a
# ``seed.complete`` with ``duration_seconds`` 0.021 to 0.041, against about 1.1
# to 1.3 s on a healthy seed.
#
# Two gauges are published from this summary and their documented reading is
# "seed.completed 1 with replay_rows 0 means the query ran and the tape was not
# there". That reading is only true if a dead suite is distinguishable from an
# empty one, and until now it was not: both produced exactly the same summary.
#
# ``wait_for_postgres`` (``e3700f6``) closed the timing hole that caused the
# 09:10 occurrence. The silence is the separate half and outlives it: ANY suite
# failure, from any cause, still reports as a clean seed.


class _RefusingSession:
    """A session factory that fails the way a starting Postgres fails."""

    def __init__(self) -> None:
        self.attempts = 0

    @asynccontextmanager
    async def __call__(self):
        self.attempts += 1
        raise RuntimeError("the database system is starting up")
        yield  # pragma: no cover - unreachable, keeps this a generator


async def test_a_seed_whose_suites_all_died_does_not_report_a_clean_seed():
    factory = _RefusingSession()
    event_bus = EventBus()
    bundle, _fake_writer, _fake_bot = _build_bundle(event_bus)
    seeder = ReplaySeeder(
        factory,
        bundle,
        SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
    )

    summary = await seeder.seed(NOW)

    assert factory.attempts > 0, "the suites must have reached the database at all"
    # Four, not the incident's five: ``options_oi`` reaches ``booksmart_data``
    # through the options engine's own repository rather than through this
    # factory, so refusing ``public`` cannot touch it. In production both stores
    # were starting, which is why all five died there.
    assert summary["suites_failed"] == 4
    assert summary["replay_rows"] == 0


async def test_a_healthy_seed_reports_no_failed_suites():
    """The control. Without it, a hardcoded non-zero count would pass the test
    above and mark every future healthy seed as broken."""
    engine, session_factory = await _make_session_factory()
    try:
        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        summary = await seeder.seed(NOW)

        assert summary["suites_failed"] == 0
    finally:
        await engine.dispose()


async def test_seed_reports_every_replayed_row_when_the_tape_is_there():
    """The positive arm, built from the same producer as the healthy-path test.

    Without it a yield hardcoded to zero would satisfy the empty-tape guard
    above and still record every future seed as dead.

    The extra row five hours back is deliberate. It is inside the replay window
    and outside every per-indicator window below it, so it pins the count as
    taken before those windows narrow the tape. Counted after, a product whose
    tape happens to sit outside the 60-minute absorption window would report a
    dead seed and raise a false T6.
    """
    engine, session_factory = await _make_session_factory()
    try:
        trade_rows, expected = _build_trade_rows(NOW)
        trade_rows.insert(
            0,
            {
                "ts": NOW - timedelta(hours=5),
                "instrument": INSTRUMENT,
                "price": 2298.0,
                "volume": 40,
                "side": 1,
                "aggressor_raw": 1,
                "trade_id": "outside-every-narrow-window",
                "source": "live",
            },
        )
        await _insert_trade_rows(session_factory, trade_rows)

        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        summary = await seeder.seed(NOW)

        assert summary["replay_rows"] == len(trade_rows)
        assert summary["replay_rows"] == expected["trade_count"] + 1
        assert summary["absorption_trades"] == expected["trade_count"]
    finally:
        await engine.dispose()


async def test_an_empty_replay_warns_and_a_populated_one_does_not(caplog):
    """The live half: one greppable key, at WARNING, only on the dead seed.

    ``seed.trade_stats`` already carried the counts at INFO, which is why the
    08-06 seeds were invisible: nothing separated them from the 400-odd INFO
    lines a healthy startup emits, and nothing raised them above the level a
    tail is filtered at.
    """
    engine, session_factory = await _make_session_factory()
    try:
        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=8),
        )

        with caplog.at_level(logging.WARNING, logger="booksmart.backfill.seeder"):
            await seeder.seed(NOW)
        assert [r for r in caplog.records if "seed.no_trades_replayed" in r.getMessage()]

        await _insert_trade_rows(session_factory, _build_trade_rows(NOW)[0])
        caplog.clear()
        with caplog.at_level(logging.WARNING, logger="booksmart.backfill.seeder"):
            await seeder.seed(NOW)
        assert not [r for r in caplog.records if "seed.no_trades_replayed" in r.getMessage()]
    finally:
        await engine.dispose()


async def test_default_seed_window_reaches_back_sixteen_hours():
    """A default-configured seeder replays 16 hours of delta, not 8.

    D291 measured the 8-hour window meeting its SVI bucket target in 58.8
    percent of ES windows and 74.0 percent of NQ ones, and 16 hours moving
    those to 77.9 and 87.8 before the curve flattens at about 24. The number
    under test is the declared default of ``Settings.seed_delta_hours``,
    because D291 also measured the field unset in all three containers, so
    the default is what production resolves to.

    It is read off the field rather than written in as a literal for two
    reasons: a literal would make the test agree with itself, and reading
    ``Settings()`` instead would let a developer's .env decide the verdict.

    The one-hour row is the positive control. It sits inside both windows, so
    a run counting one trade has a working replay and a short window, while a
    run counting zero has a broken query. Without it the two failures are
    indistinguishable.
    """
    engine, session_factory = await _make_session_factory()
    try:
        await _insert_trade_rows(
            session_factory,
            [
                {
                    "ts": NOW - timedelta(hours=12),
                    "instrument": INSTRUMENT,
                    "price": 2299.5,
                    "volume": 40,
                    "side": 2,
                    "aggressor_raw": 2,
                    "trade_id": "window-12h",
                    "source": "live",
                },
                {
                    "ts": NOW - timedelta(hours=1),
                    "instrument": INSTRUMENT,
                    "price": 2300.5,
                    "volume": 40,
                    "side": 1,
                    "aggressor_raw": 1,
                    "trade_id": "window-1h",
                    "source": "live",
                },
            ],
        )

        declared_default = Settings.model_fields["seed_delta_hours"].default
        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(
                active_instrument=f"{INSTRUMENT}:COMEX",
                seed_delta_hours=declared_default,
            ),
        )

        summary = await seeder.seed(NOW)

        assert summary["delta_trades"] == 2, (
            "the 12-hour-old trade fell outside the seed window; "
            f"Settings.seed_delta_hours defaults to {declared_default}"
        )
    finally:
        await engine.dispose()


async def test_seed_window_fallback_matches_the_settings_default():
    """A settings object without the field must not get a different window.

    ``_seed_trade_indicators`` and ``reseed_svi`` both resolve the window with
    ``getattr(self._settings, "seed_delta_hours", _DEFAULT_SEED_DELTA_HOURS)``,
    and every caller in production supplies the field, so the fallback is
    reachable only from a duck-typed double. That is precisely what this suite
    passes, so a fallback left behind when the settings default moves would
    silently change the window those tests measure.

    The behavioural half below reaches only ``_seed_trade_indicators``; nothing
    in this suite drives ``reseed_svi`` through a double that omits the field.
    So the constant is asserted directly as well, which is what covers the
    second site.
    """
    assert _DEFAULT_SEED_DELTA_HOURS == Settings.model_fields["seed_delta_hours"].default, (
        "seeder._DEFAULT_SEED_DELTA_HOURS drifted from Settings.seed_delta_hours"
    )

    engine, session_factory = await _make_session_factory()
    try:
        await _insert_trade_rows(
            session_factory,
            [
                {
                    "ts": NOW - timedelta(hours=12),
                    "instrument": INSTRUMENT,
                    "price": 2299.5,
                    "volume": 40,
                    "side": 2,
                    "aggressor_raw": 2,
                    "trade_id": "fallback-12h",
                    "source": "live",
                },
                {
                    "ts": NOW - timedelta(hours=1),
                    "instrument": INSTRUMENT,
                    "price": 2300.5,
                    "volume": 40,
                    "side": 1,
                    "aggressor_raw": 1,
                    "trade_id": "fallback-1h",
                    "source": "live",
                },
            ],
        )

        event_bus = EventBus()
        bundle, _fake_writer, _fake_bot = _build_bundle(event_bus)
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(active_instrument=f"{INSTRUMENT}:COMEX"),
        )

        summary = await seeder.seed(NOW)

        assert summary["delta_trades"] == 2, (
            "the getattr fallback in seeder.py disagrees with "
            f"Settings.seed_delta_hours, which is "
            f"{Settings.model_fields['seed_delta_hours'].default}"
        )
    finally:
        await engine.dispose()


def _trade_row(ts: datetime, volume: int, side: int, trade_id: str) -> dict:
    return {
        "ts": ts,
        "instrument": INSTRUMENT,
        "price": 2300.0,
        "volume": volume,
        "side": side,
        "aggressor_raw": side,
        "trade_id": trade_id,
        "source": "live",
    }


async def _seeded_session_total(now: datetime, rows: list[dict], *, seed_delta_hours: int):
    engine, session_factory = await _make_session_factory()
    try:
        await _insert_trade_rows(session_factory, rows)
        bundle, _fake_writer, _fake_bot = _build_bundle(EventBus())
        seeder = ReplaySeeder(
            session_factory,
            bundle,
            SimpleNamespace(
                active_instrument=f"{INSTRUMENT}:COMEX", seed_delta_hours=seed_delta_hours
            ),
        )

        await seeder.seed(now)

        return bundle.delta.get_state(INSTRUMENT)["full_session_cvd"]
    finally:
        await engine.dispose()


async def test_a_seed_inside_a_young_session_counts_only_that_session():
    now = datetime(2026, 6, 16, 0, 30, tzinfo=timezone.utc)
    rows = [
        _trade_row(datetime(2026, 6, 15, 20, 0, tzinfo=timezone.utc), 50, 1, "prior-session"),
        _trade_row(datetime(2026, 6, 15, 22, 10, tzinfo=timezone.utc), 30, 1, "session-buy"),
        _trade_row(datetime(2026, 6, 15, 23, 0, tzinfo=timezone.utc), 10, 2, "session-sell"),
    ]

    total = await _seeded_session_total(now, rows, seed_delta_hours=8)

    assert total == 20, (
        f"the session opened at 22:00Z and holds +30 and -10, so 20; got {total} "
        "(70 is the delta window's net, which counts the 50 of the session before)"
    )


async def test_a_seed_inside_an_old_session_counts_from_its_open():
    now = datetime(2026, 6, 16, 16, 0, tzinfo=timezone.utc)
    rows = [
        _trade_row(datetime(2026, 6, 15, 22, 30, tzinfo=timezone.utc), 40, 1, "before-window"),
        _trade_row(datetime(2026, 6, 16, 12, 0, tzinfo=timezone.utc), 15, 2, "in-window"),
    ]

    total = await _seeded_session_total(now, rows, seed_delta_hours=8)

    assert total == 25, (
        f"the session opened at 22:00Z and holds +40 and -15, so 25; got {total} "
        "(-15 is the 8 hour delta window alone, which misses the buy at 22:30Z)"
    )


async def test_a_seed_with_the_market_closed_leaves_the_total_to_the_replay():
    now = datetime(2026, 6, 20, 12, 0, tzinfo=timezone.utc)
    rows = [_trade_row(datetime(2026, 6, 19, 20, 0, tzinfo=timezone.utc), 5, 1, "friday")]

    total = await _seeded_session_total(now, rows, seed_delta_hours=24)

    assert total == 5, (
        f"on a Saturday no session is open, so the replayed total stands at 5; got {total}"
    )

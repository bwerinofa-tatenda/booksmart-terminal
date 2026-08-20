from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from booksmart.backfill.orchestrator import (
    _HISTORY_SOURCE_CUTOVER,
    BackfillOrchestrator,
    Gap,
)
from booksmart.core.models import DataCoverageModel, TradeModel
from booksmart.feeds.bars.repository import MinuteBarModel
from booksmart.feeds.historical import HistoricalBar


class _FakeBarRepository:
    def __init__(self, *, fail_calls: set[int] | None = None) -> None:
        self.calls: list[dict] = []
        self._fail_calls = set(fail_calls or set())

    async def upsert_many(
        self,
        bars,
        *,
        instrument: str,
        exchange: str,
        source: str,
        chunk_size: int = 1000,
    ) -> int:
        call_index = len(self.calls)
        rows = list(bars)
        self.calls.append(
            {
                "bars": rows,
                "instrument": instrument,
                "exchange": exchange,
                "source": source,
                "chunk_size": chunk_size,
            }
        )
        if call_index in self._fail_calls:
            return 0
        return len(rows)


class _FakeBatchWriter:
    def __init__(self, *, fail_flushes: set[int] | None = None) -> None:
        self._pending: list[dict] = []
        self.rows: list[dict] = []
        self.write_errors = 0
        self.flush_calls = 0
        self._fail_flushes = set(fail_flushes or set())

    def add(self, table_key: str, row: dict) -> None:
        assert table_key == "trades"
        self._pending.append(dict(row))

    async def flush_once(self) -> None:
        flush_index = self.flush_calls
        self.flush_calls += 1
        if flush_index in self._fail_flushes:
            self.write_errors += 1
            self._pending.clear()
            return

        by_id = {row["trade_id"]: row for row in self.rows}
        for row in self._pending:
            by_id.setdefault(row["trade_id"], row)
        self.rows = list(by_id.values())
        self._pending.clear()

    async def write_immediately(self, table_key: str, rows: list[dict]) -> int:
        assert table_key == "trades"
        flush_index = self.flush_calls
        self.flush_calls += 1
        if flush_index in self._fail_flushes:
            self.write_errors += 1
            raise RuntimeError("boom")

        by_id = {row["trade_id"]: row for row in self.rows}
        for row in rows:
            by_id.setdefault(row["trade_id"], dict(row))
        self.rows = list(by_id.values())
        return len(rows)


class _FakeFetcher:
    def __init__(self) -> None:
        self.calls: list[dict] = []
        self._responses: dict[tuple[str, datetime, datetime], list[object]] = {}

    def add_response(
        self,
        *,
        bar_kind: str,
        start_ts: datetime,
        end_ts: datetime,
        response: object,
    ) -> None:
        key = (bar_kind, start_ts, end_ts)
        self._responses.setdefault(key, []).append(response)

    async def fetch_minute_bars(
        self,
        *,
        symbol: str,
        exchange: str,
        start_utc: datetime,
        end_utc: datetime,
        timeout_s: float = 60.0,
        bar_kind: str = "minute",
        bar_period_seconds: int | None = None,
    ):
        self.calls.append(
            {
                "symbol": symbol,
                "exchange": exchange,
                "start": start_utc,
                "end": end_utc,
                "bar_kind": bar_kind,
                "timeout_s": timeout_s,
                "bar_period_seconds": bar_period_seconds,
            }
        )
        key = (bar_kind, start_utc, end_utc)
        queue = self._responses.get(key)
        if not queue:
            raise AssertionError(f"missing fake response for {key!r}")
        response = queue.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


def _settings(**overrides):
    values = {
        "active_instrument": "GCQ6:COMEX",
        "backfill_lookback_days": 3,
        "backfill_max_gap_hours": 72,
    }
    values.update(overrides)
    return SimpleNamespace(**values)


def _bar(
    ts: datetime,
    *,
    volume: int = 10,
    bid_volume: int = 4,
    ask_volume: int = 6,
    profile_prices: list[float] | None = None,
    profile_bid_volumes: list[int] | None = None,
    profile_ask_volumes: list[int] | None = None,
    profile_no_aggressor_volumes: list[int] | None = None,
) -> HistoricalBar:
    return HistoricalBar(
        request_id="req",
        symbol="GCQ6",
        exchange="COMEX",
        timestamp=ts,
        open_price=2300.0,
        high_price=2301.0,
        low_price=2299.0,
        close_price=2300.5,
        volume=volume,
        bid_volume=bid_volume,
        ask_volume=ask_volume,
        num_trades=3,
        settlement_price=None,
        profile_prices=profile_prices,
        profile_bid_volumes=profile_bid_volumes,
        profile_ask_volumes=profile_ask_volumes,
        profile_no_aggressor_volumes=profile_no_aggressor_volumes,
    )


async def _make_session_factory():
    engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        poolclass=StaticPool,
    )
    async with engine.begin() as conn:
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
                updated_at TIMESTAMP,
                UNIQUE (data_type, instrument, start_ts, source)
            )
            """
        )
        await conn.exec_driver_sql(
            """
            CREATE TABLE trades (
                ts TIMESTAMP NOT NULL,
                instrument TEXT NOT NULL,
                price REAL,
                volume INTEGER,
                side INTEGER,
                aggressor_raw INTEGER,
                trade_id TEXT,
                source TEXT
            )
            """
        )
        await conn.exec_driver_sql(
            """
            CREATE TABLE minute_bars (
                timestamp TIMESTAMP NOT NULL,
                instrument TEXT NOT NULL,
                exchange TEXT NOT NULL,
                open REAL NOT NULL,
                high REAL NOT NULL,
                low REAL NOT NULL,
                close REAL NOT NULL,
                volume INTEGER NOT NULL,
                bid_volume INTEGER NOT NULL,
                ask_volume INTEGER NOT NULL,
                num_trades INTEGER NOT NULL,
                source TEXT NOT NULL,
                created_at TIMESTAMP,
                PRIMARY KEY (timestamp, instrument)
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


async def _insert_coverage(
    session_factory,
    *rows: tuple[str, datetime, datetime],
) -> None:
    async with session_factory() as session:
        for data_type, start_ts, end_ts in rows:
            session.add(
                DataCoverageModel(
                    data_type=data_type,
                    instrument="GCQ6",
                    start_ts=start_ts,
                    end_ts=end_ts,
                    source="live",
                )
            )


async def _insert_minute_bars(
    session_factory,
    *markers: datetime,
    source: str = "history",
) -> None:
    async with session_factory() as session:
        for marker in markers:
            session.add(
                MinuteBarModel(
                    timestamp=marker,
                    instrument="GCQ6",
                    exchange="COMEX",
                    open=2300.0,
                    high=2301.0,
                    low=2299.0,
                    close=2300.5,
                    volume=10,
                    bid_volume=4,
                    ask_volume=6,
                    num_trades=3,
                    source=source,
                )
            )


async def _insert_trades(
    session_factory,
    *timestamps: datetime,
    instrument: str = "GCQ6",
    source: str = "live",
) -> None:
    # Written through the model rather than raw SQL, and the difference is not
    # style. A raw INSERT binds the datetime through the sqlite driver's own
    # adapter, which writes "...10:00:00+00:00", while a query binds it through
    # the DateTime column type, which writes "...10:00:00.000000". sqlite then
    # compares those as strings, '+' sorts below '.', and a print sitting
    # EXACTLY on a chunk boundary silently falls outside `ts >= :start_ts`.
    # Nothing about that is true of the timestamptz comparison in production, so
    # it is a fixture artifact that would quietly move a boundary assertion.
    async with session_factory() as session:
        for index, ts in enumerate(timestamps):
            session.add(
                TradeModel(
                    ts=ts,
                    instrument=instrument,
                    price=2300.0,
                    volume=1,
                    side=1,
                    trade_id=f"live-{index}-{ts.isoformat()}",
                    source=source,
                )
            )


def _every(start: datetime, end: datetime, step: timedelta) -> list[datetime]:
    marks: list[datetime] = []
    cursor = start
    while cursor <= end:
        marks.append(cursor)
        cursor += step
    return marks


async def _coverage_rows(session_factory) -> list[DataCoverageModel]:
    async with session_factory() as session:
        result = await session.execute(
            select(DataCoverageModel).order_by(
                DataCoverageModel.start_ts,
                DataCoverageModel.data_type,
            )
        )
        return list(result.scalars().all())


def _make_orchestrator(
    *,
    session_factory,
    recorder_started_at: datetime | None,
    settings=None,
    bar_repository: _FakeBarRepository | None = None,
    batch_writer: _FakeBatchWriter | None = None,
) -> BackfillOrchestrator:
    orchestrator = BackfillOrchestrator(
        object(),
        bar_repository or _FakeBarRepository(),
        session_factory,
        SimpleNamespace(started_at=recorder_started_at),
        settings or _settings(),
        batch_writer or _FakeBatchWriter(),
    )
    orchestrator._fetcher = _FakeFetcher()
    return orchestrator


async def _disable_sleep(monkeypatch) -> None:
    async def _no_sleep(_seconds: float) -> None:
        return None

    monkeypatch.setattr("booksmart.backfill.orchestrator.asyncio.sleep", _no_sleep)


def _as_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


async def test_compute_gaps_excludes_weekend_drops_slivers_and_clips_to_recorder_start():
    engine, session_factory = await _make_session_factory()
    try:
        recorder_started_at = datetime(2026, 6, 15, 12, 1, 30, tzinfo=timezone.utc)
        now = datetime(2026, 6, 15, 12, 5, 0, tzinfo=timezone.utc)
        friday_start = datetime(2026, 6, 12, 12, 1, 30, tzinfo=timezone.utc)
        friday_close = datetime(2026, 6, 12, 21, 0, tzinfo=timezone.utc)
        sunday_open = datetime(2026, 6, 14, 22, 0, tzinfo=timezone.utc)
        live_cutoff = datetime(2026, 6, 15, 11, 59, 30, tzinfo=timezone.utc)

        await _insert_coverage(
            session_factory,
            ("minute_bar", friday_start, friday_close),
            ("trade", friday_start, friday_close),
            ("minute_bar", sunday_open, live_cutoff),
            ("trade", sunday_open, live_cutoff),
        )
        await _insert_minute_bars(
            session_factory,
            datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc),
        )

        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=recorder_started_at,
        )

        gaps = await orchestrator.compute_gaps(now)

        assert [(gap.data_type, gap.start_ts, gap.end_ts) for gap in gaps] == [
            (
                "trade",
                datetime(2026, 6, 15, 11, 59, 30, tzinfo=timezone.utc),
                recorder_started_at,
            )
        ]
        assert all(gap.start_ts.weekday() != 5 for gap in gaps)
        assert all(gap.end_ts <= recorder_started_at for gap in gaps)
    finally:
        await engine.dispose()


async def test_compute_gaps_falls_back_to_now_when_recorder_boundary_missing(caplog):
    engine, session_factory = await _make_session_factory()
    try:
        now = datetime(2026, 6, 14, 22, 2, 0, tzinfo=timezone.utc)
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=None,
            settings=_settings(backfill_lookback_days=1),
        )

        with caplog.at_level("WARNING"):
            gaps = await orchestrator.compute_gaps(now)

        assert [(gap.data_type, gap.start_ts, gap.end_ts) for gap in gaps] == [
            (
                "minute_bar",
                datetime(2026, 6, 14, 22, 0, tzinfo=timezone.utc),
                now,
            ),
            (
                "trade",
                datetime(2026, 6, 14, 22, 0, tzinfo=timezone.utc),
                now,
            ),
        ]
        assert any(
            "backfill.recorder_boundary_unavailable" in record.getMessage()
            for record in caplog.records
        )
    finally:
        await engine.dispose()


async def test_truncate_oldest_gaps_applies_max_horizon_per_data_type():
    engine, session_factory = await _make_session_factory()
    try:
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 14, 0, 0, tzinfo=timezone.utc),
            settings=_settings(backfill_max_gap_hours=72),
        )
        first_start = datetime(2026, 6, 10, 0, 0, tzinfo=timezone.utc)
        first_end = datetime(2026, 6, 12, 0, 0, tzinfo=timezone.utc)
        second_start = first_end
        second_end = datetime(2026, 6, 14, 0, 0, tzinfo=timezone.utc)

        truncated = orchestrator._truncate_oldest_gaps(
            [
                Gap("minute_bar", "GCQ6", "COMEX", first_start, first_end),
                Gap("trade", "GCQ6", "COMEX", first_start, first_end),
                Gap("minute_bar", "GCQ6", "COMEX", second_start, second_end),
                Gap("trade", "GCQ6", "COMEX", second_start, second_end),
            ]
        )

        minute_bar_gaps = [
            (gap.start_ts, gap.end_ts)
            for gap in truncated
            if gap.data_type == "minute_bar"
        ]
        trade_gaps = [
            (gap.start_ts, gap.end_ts)
            for gap in truncated
            if gap.data_type == "trade"
        ]

        assert minute_bar_gaps == [
            (datetime(2026, 6, 11, 0, 0, tzinfo=timezone.utc), first_end),
            (second_start, second_end),
        ]
        assert trade_gaps == [
            (datetime(2026, 6, 11, 0, 0, tzinfo=timezone.utc), first_end),
            (second_start, second_end),
        ]
        assert sum(
            (
                gap.end_ts - gap.start_ts
                for gap in truncated
                if gap.data_type == "minute_bar"
            ),
            timedelta(),
        ) == timedelta(hours=72)
        assert sum(
            (
                gap.end_ts - gap.start_ts
                for gap in truncated
                if gap.data_type == "trade"
            ),
            timedelta(),
        ) == timedelta(hours=72)
    finally:
        await engine.dispose()


async def test_fill_transforms_vp_bars_to_synthetic_trades_and_is_idempotent(monkeypatch):
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        batch_writer = _FakeBatchWriter()
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc),
            batch_writer=batch_writer,
        )
        fetcher = _FakeFetcher()
        chunk_start = datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)
        chunk_end = datetime(2026, 6, 15, 10, 2, tzinfo=timezone.utc)
        # The fetcher hands back opening-edge bars, so 10:00 IS the first minute
        # of the chunk. Rithmic's own closing-edge labels never get this far.
        minute_bars = [
            _bar(datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)),
            _bar(datetime(2026, 6, 15, 10, 1, tzinfo=timezone.utc)),
        ]
        vp_bars = [
            _bar(
                datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc),
                profile_prices=[2300.001, 2300.004],
                profile_bid_volumes=[3, 0],
                profile_ask_volumes=[5, 7],
                profile_no_aggressor_volumes=[9, 11],
            ),
            _bar(
                datetime(2026, 6, 15, 10, 1, tzinfo=timezone.utc),
                profile_prices=[],
                profile_bid_volumes=[],
                profile_ask_volumes=[],
            ),
            _bar(
                datetime(2026, 6, 15, 10, 1, tzinfo=timezone.utc),
                profile_prices=None,
                profile_bid_volumes=None,
                profile_ask_volumes=None,
                profile_no_aggressor_volumes=None,
            ),
        ]
        fetcher.add_response(
            bar_kind="minute",
            start_ts=chunk_start,
            end_ts=chunk_end,
            response=(minute_bars, {"status": "complete"}),
        )
        fetcher.add_response(
            bar_kind="volume_profile",
            start_ts=chunk_start,
            end_ts=chunk_end,
            response=(vp_bars, {"status": "complete"}),
        )
        orchestrator._fetcher = fetcher

        gap = Gap(
            data_type="trade",
            instrument="GCQ6",
            exchange="COMEX",
            start_ts=chunk_start,
            end_ts=chunk_end,
        )
        stats = await orchestrator.fill([gap])
        coverage_after_first = await _coverage_rows(session_factory)

        fetcher.add_response(
            bar_kind="minute",
            start_ts=chunk_start,
            end_ts=chunk_end,
            response=(minute_bars, {"status": "complete"}),
        )
        fetcher.add_response(
            bar_kind="volume_profile",
            start_ts=chunk_start,
            end_ts=chunk_end,
            response=(vp_bars, {"status": "complete"}),
        )
        rerun_stats = await orchestrator.fill([gap])

        minute_epoch = int(chunk_start.timestamp())
        trade_ids = sorted(row["trade_id"] for row in batch_writer.rows)
        assert trade_ids == [
            f"vp:{minute_epoch}:2300.0010:B",
            f"vp:{minute_epoch}:2300.0010:S",
            f"vp:{minute_epoch}:2300.0040:B",
        ]
        assert sorted((row["side"], row["volume"]) for row in batch_writer.rows) == [
            (1, 5),
            (1, 7),
            (2, 3),
        ]
        assert all(row["ts"] == chunk_start for row in batch_writer.rows)
        assert len(batch_writer.rows) == 3
        assert stats.synthetic_trades_written == 3
        assert rerun_stats.synthetic_trades_written == 3
        # Typed fill: a trade gap stamps ONLY trade coverage (no minute_bar).
        assert [
            (row.data_type, _as_utc(row.start_ts), _as_utc(row.end_ts))
            for row in coverage_after_first
        ] == [("trade", chunk_start, chunk_end)]
        # Synthetic rows carry no fabricated aggressor flag.
        assert all("aggressor_raw" not in row for row in batch_writer.rows)
    finally:
        await engine.dispose()


async def test_fill_live_trades_present_skips_the_fetch_synthesis_and_coverage(
    monkeypatch,
):
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        batch_writer = _FakeBatchWriter()
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc),
            batch_writer=batch_writer,
        )
        # No fetcher response is registered on purpose: the live-trades check runs
        # BEFORE the history request, so nothing may be asked of the bridge. If the
        # check ever slips back behind the fetch, `_FakeFetcher` raises on the
        # missing response and the chunk is recorded as failed.
        fetcher = _FakeFetcher()
        chunk_start = datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)
        chunk_end = datetime(2026, 6, 15, 10, 2, tzinfo=timezone.utc)
        orchestrator._fetcher = fetcher

        # A single live trade inside the gap must NOT let backfill claim coverage
        # for the whole range: synthesis is skipped AND no backfill coverage row
        # is stamped (backfill-type-blind-fill honesty).
        async with session_factory() as session:
            await session.execute(
                text(
                    "INSERT INTO trades (ts, instrument, price, volume, side, "
                    "trade_id, source) VALUES "
                    "(:ts, 'GCQ6', 2300.0, 1, 1, 'live-1', 'live')"
                ),
                {"ts": datetime(2026, 6, 15, 10, 1, 30, tzinfo=timezone.utc)},
            )

        gap = Gap(
            data_type="trade",
            instrument="GCQ6",
            exchange="COMEX",
            start_ts=chunk_start,
            end_ts=chunk_end,
        )
        stats = await orchestrator.fill([gap])

        assert fetcher.calls == []  # the history request is never paid for
        assert stats.chunks_skipped_live == 1
        assert stats.chunks_fetched == 0  # a skip is not a fetch
        assert stats.chunks_failed == 0  # handled cleanly, not a failure
        assert stats.synthetic_trades_written == 0
        assert batch_writer.rows == []  # no synthetic trades written
        # No backfill coverage stamped over the unrepaired range.
        assert [
            (row.data_type, row.source) for row in await _coverage_rows(session_factory)
        ] == []
    finally:
        await engine.dispose()


async def test_fill_live_trades_arriving_during_the_fetch_still_skip_synthesis(
    monkeypatch,
):
    """The pre-fetch check cannot see a trade that lands while the fetch runs.

    The history request takes seconds, so the range can go from empty to
    live-covered between the cheap pre-check and the write. The check inside
    `_write_synthetic_trades` is what catches that, and it stays load-bearing
    after the pre-check is hoisted in front of it.
    """
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        batch_writer = _FakeBatchWriter()
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc),
            batch_writer=batch_writer,
        )
        chunk_start = datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)
        chunk_end = datetime(2026, 6, 15, 10, 2, tzinfo=timezone.utc)
        vp_bars = [
            _bar(
                datetime(2026, 6, 15, 10, 1, tzinfo=timezone.utc),
                profile_prices=[2300.001],
                profile_bid_volumes=[3],
                profile_ask_volumes=[5],
            ),
        ]

        class _TradeLandsMidFetch(_FakeFetcher):
            async def fetch_minute_bars(self, **kwargs):
                response = await super().fetch_minute_bars(**kwargs)
                async with session_factory() as session:
                    await session.execute(
                        text(
                            "INSERT INTO trades (ts, instrument, price, volume, "
                            "side, trade_id, source) VALUES "
                            "(:ts, 'GCQ6', 2300.0, 1, 1, 'live-2', 'live')"
                        ),
                        {"ts": datetime(2026, 6, 15, 10, 1, 30, tzinfo=timezone.utc)},
                    )
                return response

        fetcher = _TradeLandsMidFetch()
        fetcher.add_response(
            bar_kind="volume_profile",
            start_ts=chunk_start,
            end_ts=chunk_end,
            response=(vp_bars, {"status": "complete"}),
        )
        orchestrator._fetcher = fetcher

        gap = Gap(
            data_type="trade",
            instrument="GCQ6",
            exchange="COMEX",
            start_ts=chunk_start,
            end_ts=chunk_end,
        )
        stats = await orchestrator.fill([gap])

        assert len(fetcher.calls) == 1  # the pre-check passed, so we did fetch
        assert stats.synthetic_trades_written == 0
        assert batch_writer.rows == []  # the late live trade still wins
        assert [
            (row.data_type, row.source) for row in await _coverage_rows(session_factory)
        ] == []
    finally:
        await engine.dispose()


async def test_fill_repairs_a_hole_whose_leading_edge_carries_live_trades(monkeypatch):
    """T24 Layer 1: a straggler at the gap's own edge must not discard the gap.

    A gap's endpoints are trade rows by construction, so `ts BETWEEN :start AND
    :end LIMIT 1` always matches its own boundary and every gap was discarded,
    including the ones that are entirely empty. Measured on ESU6 2026-08-13:
    trades run to 00:30:05, hours 01 to 04 are empty, the tape resumes 05:22:56,
    and that 4 h 52 m hole was skipped on every boot forever.
    """
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        batch_writer = _FakeBatchWriter()
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 15, 14, 0, tzinfo=timezone.utc),
            batch_writer=batch_writer,
        )
        chunk_start = datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)
        chunk_end = datetime(2026, 6, 15, 13, 0, tzinfo=timezone.utc)

        # The stragglers, and nothing else in three hours.
        await _insert_trades(
            session_factory,
            datetime(2026, 6, 15, 10, 0, 0, tzinfo=timezone.utc),
            datetime(2026, 6, 15, 10, 0, 30, tzinfo=timezone.utc),
        )

        vp_bars = [
            _bar(
                datetime(2026, 6, 15, 10, 4, tzinfo=timezone.utc),
                profile_prices=[2300.001],
                profile_bid_volumes=[3],
                profile_ask_volumes=[5],
            ),
            _bar(
                datetime(2026, 6, 15, 11, 59, tzinfo=timezone.utc),
                profile_prices=[2301.002],
                profile_bid_volumes=[7],
                profile_ask_volumes=[11],
            ),
        ]
        fetcher = _FakeFetcher()
        fetcher.add_response(
            bar_kind="volume_profile",
            start_ts=chunk_start,
            end_ts=chunk_end,
            response=(vp_bars, {"status": "complete"}),
        )
        orchestrator._fetcher = fetcher

        gap = Gap(
            data_type="trade",
            instrument="GCQ6",
            exchange="COMEX",
            start_ts=chunk_start,
            end_ts=chunk_end,
        )
        stats = await orchestrator.fill([gap])

        assert len(fetcher.calls) == 1  # the hole is fetched, not discarded
        assert stats.chunks_skipped_live == 0
        assert stats.chunks_fetched == 1
        assert stats.chunks_failed == 0
        assert stats.synthetic_trades_written == 4
        assert sorted({row["ts"] for row in batch_writer.rows}) == [
            datetime(2026, 6, 15, 10, 4, tzinfo=timezone.utc),
            datetime(2026, 6, 15, 11, 59, tzinfo=timezone.utc),
        ]
        assert all(row["source"] == "backfill_vp" for row in batch_writer.rows)
        assert [
            (row.data_type, _as_utc(row.start_ts), _as_utc(row.end_ts))
            for row in await _coverage_rows(session_factory)
        ] == [("trade", chunk_start, chunk_end)]
    finally:
        await engine.dispose()


async def test_fill_writes_only_the_uncovered_window_and_leaves_live_tape_alone(
    monkeypatch,
):
    """D231's second half: fill the missing sub-ranges, not the whole chunk.

    The repair is synthetic, derived from bar OHLCV, so a minute the live feed
    already recorded must keep its real prints. Filling more is not better.
    """
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        batch_writer = _FakeBatchWriter()
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 15, 14, 0, tzinfo=timezone.utc),
            batch_writer=batch_writer,
        )
        chunk_start = datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)
        chunk_end = datetime(2026, 6, 15, 13, 0, tzinfo=timezone.utc)

        # The first hour is genuinely covered; everything after it is a hole.
        await _insert_trades(
            session_factory,
            *_every(
                datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc),
                datetime(2026, 6, 15, 11, 0, tzinfo=timezone.utc),
                timedelta(minutes=4),
            ),
        )

        vp_bars = [
            _bar(
                ts,
                profile_prices=[2300.001],
                profile_bid_volumes=[3],
                profile_ask_volumes=[5],
            )
            for ts in (
                datetime(2026, 6, 15, 10, 29, tzinfo=timezone.utc),  # covered
                datetime(2026, 6, 15, 11, 4, tzinfo=timezone.utc),
                datetime(2026, 6, 15, 11, 29, tzinfo=timezone.utc),
                datetime(2026, 6, 15, 11, 59, tzinfo=timezone.utc),
            )
        ]
        fetcher = _FakeFetcher()
        fetcher.add_response(
            bar_kind="volume_profile",
            start_ts=chunk_start,
            end_ts=chunk_end,
            response=(vp_bars, {"status": "complete"}),
        )
        orchestrator._fetcher = fetcher

        gap = Gap(
            data_type="trade",
            instrument="GCQ6",
            exchange="COMEX",
            start_ts=chunk_start,
            end_ts=chunk_end,
        )
        stats = await orchestrator.fill([gap])

        written_minutes = sorted({row["ts"] for row in batch_writer.rows})
        assert written_minutes == [
            datetime(2026, 6, 15, 11, 4, tzinfo=timezone.utc),
            datetime(2026, 6, 15, 11, 29, tzinfo=timezone.utc),
            datetime(2026, 6, 15, 11, 59, tzinfo=timezone.utc),
        ]
        # The bar sitting inside the live-covered hour is dropped, not written.
        assert datetime(2026, 6, 15, 10, 29, tzinfo=timezone.utc) not in written_minutes
        assert stats.synthetic_trades_written == 6
    finally:
        await engine.dispose()


async def test_fill_still_skips_a_contiguous_range_that_holds_a_quiet_spell(
    monkeypatch,
):
    """The guard rail: a live-covered chunk is still skipped, fetch and all.

    The tape here is built from D231's MEASUREMENT, not from the tolerance the
    fix happens to carry, and that distinction is the whole point of the test.
    A control assembled by stretching the input until the guard admits it can
    only ever prove that the input and the constant agree; this one has to hold
    for tape that was actually observed. So the cadence is prints seconds apart,
    and the one quiet spell is 1.90 minutes, the largest product-specific quiet
    D231 found in 7 days. The smallest shared feed loss in the same sample was
    9.32 minutes, so nothing here is anywhere near a real hole.
    """
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        batch_writer = _FakeBatchWriter()
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 15, 14, 0, tzinfo=timezone.utc),
            batch_writer=batch_writer,
        )
        chunk_start = datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)
        chunk_end = datetime(2026, 6, 15, 11, 0, tzinfo=timezone.utc)

        quiet_start = datetime(2026, 6, 15, 10, 20, tzinfo=timezone.utc)
        await _insert_trades(
            session_factory,
            # active tape up to the quiet spell
            *_every(
                chunk_start,
                quiet_start,
                timedelta(seconds=20),
            ),
            # the quiet spell: 1.90 minutes, D231's largest measured quiet
            *_every(
                quiet_start + timedelta(seconds=114),
                chunk_end,
                timedelta(seconds=20),
            ),
        )

        # No fetcher response is registered on purpose: nothing may be asked of
        # the bridge for a chunk the live tape already covers.
        fetcher = _FakeFetcher()
        orchestrator._fetcher = fetcher

        gap = Gap(
            data_type="trade",
            instrument="GCQ6",
            exchange="COMEX",
            start_ts=chunk_start,
            end_ts=chunk_end,
        )
        stats = await orchestrator.fill([gap])

        assert fetcher.calls == []
        assert stats.chunks_skipped_live == 1
        assert stats.chunks_fetched == 0
        assert stats.chunks_failed == 0
        assert batch_writer.rows == []
        assert await _coverage_rows(session_factory) == []
    finally:
        await engine.dispose()


async def test_fill_does_not_pay_for_a_fetch_it_cannot_use(monkeypatch):
    """A sub-minute shortfall is not a repair job, and the floor is why.

    Synthetic rows are one timestamp per minute bar, so a fragment shorter than
    a minute can never be filled. Without the floor an arithmetic sliver would
    mark the chunk uncovered on every run and re-fetch the whole tape forever,
    which is the login storm the skip exists to prevent. The 5.5-minute spacing
    here is half a minute past the tolerance, so it clears the contiguity test
    and leaves exactly that kind of sliver behind.
    """
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        batch_writer = _FakeBatchWriter()
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 15, 14, 0, tzinfo=timezone.utc),
            batch_writer=batch_writer,
        )
        chunk_start = datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)
        chunk_end = datetime(2026, 6, 15, 11, 0, tzinfo=timezone.utc)

        await _insert_trades(
            session_factory,
            *_every(
                datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc),
                datetime(2026, 6, 15, 11, 0, tzinfo=timezone.utc),
                timedelta(minutes=5, seconds=30),
            ),
            datetime(2026, 6, 15, 10, 59, 30, tzinfo=timezone.utc),
        )

        # No response registered: a fetch here is the failure being pinned.
        fetcher = _FakeFetcher()
        orchestrator._fetcher = fetcher

        gap = Gap(
            data_type="trade",
            instrument="GCQ6",
            exchange="COMEX",
            start_ts=chunk_start,
            end_ts=chunk_end,
        )
        stats = await orchestrator.fill([gap])

        assert fetcher.calls == []
        assert stats.chunks_skipped_live == 1
        assert stats.chunks_failed == 0
    finally:
        await engine.dispose()


async def test_fill_does_not_read_the_daily_close_as_a_hole(monkeypatch):
    """The closed hour is excluded structurally, never absorbed by the tolerance.

    GC breaks 17:00 to 18:00 ET, which is 21:00 to 22:00 UTC on this date. D231:
    the halt measures 60.0 to 71.8 minutes and the weekend 2,940, so a tolerance
    big enough to swallow it would have to exceed 72 minutes and would then miss
    every real feed loss in the 9 to 69 minute range.
    """
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        batch_writer = _FakeBatchWriter()
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 16, 2, 0, tzinfo=timezone.utc),
            batch_writer=batch_writer,
        )
        chunk_start = datetime(2026, 6, 15, 20, 0, tzinfo=timezone.utc)
        chunk_end = datetime(2026, 6, 15, 23, 0, tzinfo=timezone.utc)

        await _insert_trades(
            session_factory,
            *_every(
                datetime(2026, 6, 15, 20, 0, 10, tzinfo=timezone.utc),
                datetime(2026, 6, 15, 20, 59, tzinfo=timezone.utc),
                timedelta(minutes=2),
            ),
            # nothing at all between 20:58:10 and 22:00:10: the market is shut
            *_every(
                datetime(2026, 6, 15, 22, 0, 10, tzinfo=timezone.utc),
                datetime(2026, 6, 15, 22, 59, tzinfo=timezone.utc),
                timedelta(minutes=2),
            ),
        )

        fetcher = _FakeFetcher()
        orchestrator._fetcher = fetcher

        gap = Gap(
            data_type="trade",
            instrument="GCQ6",
            exchange="COMEX",
            start_ts=chunk_start,
            end_ts=chunk_end,
        )
        stats = await orchestrator.fill([gap])

        assert fetcher.calls == []  # the shut hour is not a repair job
        assert stats.chunks_skipped_live == 1
        assert stats.chunks_failed == 0
        assert batch_writer.rows == []
    finally:
        await engine.dispose()


async def test_fill_does_not_write_the_minute_the_close_begins(monkeypatch):
    """The repair window is half-open at the top, and that boundary is a guard.

    A synthetic row is stamped at the START of the minute it represents, so a
    row at 21:00:00 is the 21:00 minute, which is shut. The uncovered window
    ends at exactly that instant, so admitting its own end would write one
    synthetic print into the halt on every repair that runs up to a close.

    Added 2026-08-18 because the mutation pass found nothing killed the
    difference: relaxing `_within_any` to a closed interval survived all five
    of the other guards, each of which happens to place its boundary where no
    bar falls. Its evidence is that kill, not a red.
    """
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        batch_writer = _FakeBatchWriter()
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 16, 2, 0, tzinfo=timezone.utc),
            batch_writer=batch_writer,
        )
        chunk_start = datetime(2026, 6, 15, 19, 0, tzinfo=timezone.utc)
        chunk_end = datetime(2026, 6, 15, 23, 0, tzinfo=timezone.utc)

        # Live tape for the first half hour, then a real hole that runs into
        # the 21:00 to 22:00 UTC close.
        await _insert_trades(
            session_factory,
            *_every(
                datetime(2026, 6, 15, 19, 0, 10, tzinfo=timezone.utc),
                datetime(2026, 6, 15, 19, 30, tzinfo=timezone.utc),
                timedelta(minutes=2),
            ),
        )

        vp_bars = [
            _bar(
                ts,
                profile_prices=[2300.001],
                profile_bid_volumes=[3],
                profile_ask_volumes=[5],
            )
            for ts in (
                datetime(2026, 6, 15, 20, 58, tzinfo=timezone.utc),
                datetime(2026, 6, 15, 21, 0, tzinfo=timezone.utc),  # the window's end
                datetime(2026, 6, 15, 21, 29, tzinfo=timezone.utc),
                datetime(2026, 6, 15, 22, 29, tzinfo=timezone.utc),
            )
        ]
        fetcher = _FakeFetcher()
        fetcher.add_response(
            bar_kind="volume_profile",
            start_ts=chunk_start,
            end_ts=chunk_end,
            response=(vp_bars, {"status": "complete"}),
        )
        orchestrator._fetcher = fetcher

        gap = Gap(
            data_type="trade",
            instrument="GCQ6",
            exchange="COMEX",
            start_ts=chunk_start,
            end_ts=chunk_end,
        )
        await orchestrator.fill([gap])

        written_minutes = sorted({row["ts"] for row in batch_writer.rows})
        # 21:00 is the window's own exclusive end; 21:29 is well inside the halt.
        assert written_minutes == [
            datetime(2026, 6, 15, 20, 58, tzinfo=timezone.utc),
            datetime(2026, 6, 15, 22, 29, tzinfo=timezone.utc),
        ]
    finally:
        await engine.dispose()


async def test_fill_empty_windows_write_coverage_and_rerun_finds_no_gap(monkeypatch):
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 14, 22, 4, tzinfo=timezone.utc),
            settings=_settings(backfill_lookback_days=1),
        )
        fetcher = _FakeFetcher()
        empty_start = datetime(2026, 6, 14, 22, 0, tzinfo=timezone.utc)
        empty_end = datetime(2026, 6, 14, 22, 2, tzinfo=timezone.utc)
        zero_bar_start = empty_end
        zero_bar_end = datetime(2026, 6, 14, 22, 4, tzinfo=timezone.utc)

        fetcher.add_response(
            bar_kind="minute",
            start_ts=empty_start,
            end_ts=empty_end,
            response=([], {"status": "empty"}),
        )
        fetcher.add_response(
            bar_kind="volume_profile",
            start_ts=empty_start,
            end_ts=empty_end,
            response=([], {"status": "empty"}),
        )
        fetcher.add_response(
            bar_kind="minute",
            start_ts=zero_bar_start,
            end_ts=zero_bar_end,
            response=([], {"status": "complete"}),
        )
        fetcher.add_response(
            bar_kind="volume_profile",
            start_ts=zero_bar_start,
            end_ts=zero_bar_end,
            response=([], {"status": "complete"}),
        )
        orchestrator._fetcher = fetcher

        empty_stats = await orchestrator.fill(
            [
                Gap(
                    data_type="minute_bar",
                    instrument="GCQ6",
                    exchange="COMEX",
                    start_ts=empty_start,
                    end_ts=empty_end,
                ),
                Gap(
                    data_type="trade",
                    instrument="GCQ6",
                    exchange="COMEX",
                    start_ts=empty_start,
                    end_ts=empty_end,
                ),
            ]
        )
        zero_bar_stats = await orchestrator.fill(
            [
                Gap(
                    data_type="minute_bar",
                    instrument="GCQ6",
                    exchange="COMEX",
                    start_ts=zero_bar_start,
                    end_ts=zero_bar_end,
                ),
                Gap(
                    data_type="trade",
                    instrument="GCQ6",
                    exchange="COMEX",
                    start_ts=zero_bar_start,
                    end_ts=zero_bar_end,
                ),
            ]
        )
        coverage_rows = await _coverage_rows(session_factory)
        rerun_gaps = await orchestrator.compute_gaps(
            datetime(2026, 6, 14, 22, 4, tzinfo=timezone.utc)
        )

        # Each typed gap yields exactly one coverage row of its own type.
        assert empty_stats.chunks_fetched == 2
        assert empty_stats.chunks_failed == 0
        assert zero_bar_stats.chunks_fetched == 2
        assert zero_bar_stats.chunks_failed == 0
        assert [
            (row.data_type, _as_utc(row.start_ts), _as_utc(row.end_ts))
            for row in coverage_rows
        ] == [
            ("minute_bar", empty_start, empty_end),
            ("trade", empty_start, empty_end),
            ("minute_bar", zero_bar_start, zero_bar_end),
            ("trade", zero_bar_start, zero_bar_end),
        ]
        assert rerun_gaps == []
    finally:
        await engine.dispose()


async def test_backfill_coverage_rerun_is_idempotent():
    engine, session_factory = await _make_session_factory()
    try:
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=None,
        )
        start = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)

        # Re-running the same repaired chunk must extend the existing coverage row
        # (natural key data_type/instrument/start_ts/source) rather than hit the
        # unique index with a duplicate insert.
        await orchestrator._insert_backfill_coverage(
            data_type="minute_bar",
            instrument="GCQ6",
            start_ts=start,
            end_ts=start + timedelta(minutes=10),
        )
        await orchestrator._insert_backfill_coverage(
            data_type="minute_bar",
            instrument="GCQ6",
            start_ts=start,
            end_ts=start + timedelta(minutes=30),
        )

        rows = await _coverage_rows(session_factory)
        assert len(rows) == 1
        assert rows[0].source == "backfill"
        assert _as_utc(rows[0].end_ts) == start + timedelta(minutes=30)
    finally:
        await engine.dispose()


async def test_fill_chunks_to_24h_retries_once_and_leaves_failed_chunk_unrecorded(
    monkeypatch,
):
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 17, 0, 0, tzinfo=timezone.utc),
        )
        fetcher = _FakeFetcher()
        first_chunk_start = datetime(2026, 6, 15, 0, 0, tzinfo=timezone.utc)
        first_chunk_end = datetime(2026, 6, 16, 0, 0, tzinfo=timezone.utc)
        second_chunk_start = first_chunk_end
        second_chunk_end = datetime(2026, 6, 16, 6, 0, tzinfo=timezone.utc)

        fetcher.add_response(
            bar_kind="minute",
            start_ts=first_chunk_start,
            end_ts=first_chunk_end,
            response=RuntimeError("first chunk failed"),
        )
        fetcher.add_response(
            bar_kind="minute",
            start_ts=first_chunk_start,
            end_ts=first_chunk_end,
            response=RuntimeError("first chunk failed again"),
        )
        fetcher.add_response(
            bar_kind="minute",
            start_ts=second_chunk_start,
            end_ts=second_chunk_end,
            response=(
                [_bar(second_chunk_start + timedelta(minutes=1))],
                {"status": "complete"},
            ),
        )
        orchestrator._fetcher = fetcher

        gap = Gap(
            data_type="minute_bar",
            instrument="GCQ6",
            exchange="COMEX",
            start_ts=first_chunk_start,
            end_ts=second_chunk_end,
        )
        stats = await orchestrator.fill([gap])
        coverage_rows = await _coverage_rows(session_factory)

        assert stats.chunks_fetched == 1
        assert stats.chunks_failed == 1
        assert all(
            (call["end"] - call["start"]) <= timedelta(hours=24)
            for call in fetcher.calls
        )
        # Typed fill: a minute_bar gap stamps ONLY minute_bar coverage.
        assert [
            (row.data_type, _as_utc(row.start_ts), _as_utc(row.end_ts))
            for row in coverage_rows
        ] == [
            ("minute_bar", second_chunk_start, second_chunk_end),
        ]
    finally:
        await engine.dispose()


async def test_fill_minute_bar_gap_still_fetches_when_live_trades_cover_it(monkeypatch):
    """The hoisted live-trades check is gated on ``data_type == "trade"``, and this
    pins the gate rather than the check.

    Nothing else in the suite puts a minute_bar gap next to a live trade row, so
    deleting ``data_type == "trade" and`` left every test green. It is not a
    theoretical mutation: a minute_bar gap exists BECAUSE the live feed owned those
    minutes, so live TRADES cover the same range by construction. Lose the gate and
    every minute_bar chunk skips, the history repair stops, and the run still reads
    healthy, because a high ``chunks_skipped_live`` beside a low ``chunks_fetched``
    is exactly what a correct trade run looks like.
    """
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc),
        )
        fetcher = _FakeFetcher()
        chunk_start = datetime(2026, 6, 15, 10, 0, tzinfo=timezone.utc)
        chunk_end = datetime(2026, 6, 15, 10, 2, tzinfo=timezone.utc)
        fetcher.add_response(
            bar_kind="minute",
            start_ts=chunk_start,
            end_ts=chunk_end,
            response=([_bar(chunk_start)], {"status": "complete"}),
        )
        orchestrator._fetcher = fetcher

        # The live tape owns this range. For a TRADE gap that is grounds to skip;
        # for a minute_bar gap it is the ordinary case and must change nothing.
        async with session_factory() as session:
            await session.execute(
                text(
                    "INSERT INTO trades (ts, instrument, price, volume, side, "
                    "trade_id, source) VALUES "
                    "(:ts, 'GCQ6', 2300.0, 1, 1, 'live-1', 'live')"
                ),
                {"ts": datetime(2026, 6, 15, 10, 1, 30, tzinfo=timezone.utc)},
            )

        gap = Gap(
            data_type="minute_bar",
            instrument="GCQ6",
            exchange="COMEX",
            start_ts=chunk_start,
            end_ts=chunk_end,
        )
        stats = await orchestrator.fill([gap])

        assert stats.chunks_skipped_live == 0  # the gate held: a bar gap never skips
        assert stats.chunks_fetched == 1
        assert len(fetcher.calls) == 1  # the history request WAS paid for
        assert [
            (row.data_type, _as_utc(row.start_ts), _as_utc(row.end_ts))
            for row in await _coverage_rows(session_factory)
        ] == [("minute_bar", chunk_start, chunk_end)]
    finally:
        await engine.dispose()


async def test_fill_survives_a_live_trades_check_that_raises(monkeypatch):
    """A DB blip inside the hoisted check must cost ONE chunk, not the whole run.

    Before the hoist this query lived inside ``_write_synthetic_trades``, which runs
    inside ``_fill_chunk``'s try, so a transient failure got one retry and then
    counted as a failed chunk while the loop carried on. Hoisted above the try it
    escapes ``fill()`` entirely: every remaining chunk is abandoned,
    ``duration_seconds`` and ``last_run`` are never set, and ``backfill.summary`` is
    never emitted. That last one matters operationally, because the deploy runbook
    reads the absence of that line as "the old image is running", so a transient
    blip presents as a failed deploy.
    """
    await _disable_sleep(monkeypatch)
    engine, session_factory = await _make_session_factory()
    try:
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=datetime(2026, 6, 17, 0, 0, tzinfo=timezone.utc),
        )
        fetcher = _FakeFetcher()
        first_start = datetime(2026, 6, 15, 0, 0, tzinfo=timezone.utc)
        first_end = datetime(2026, 6, 16, 0, 0, tzinfo=timezone.utc)
        second_start = first_end
        second_end = datetime(2026, 6, 16, 6, 0, tzinfo=timezone.utc)

        # Only the SECOND chunk gets a response. The first must never reach the
        # fetch, and `_FakeFetcher` raises on a missing response, so if it somehow
        # does the test fails rather than passing for the wrong reason.
        fetcher.add_response(
            bar_kind="volume_profile",
            start_ts=second_start,
            end_ts=second_end,
            response=([_bar(second_start + timedelta(minutes=1))], {"status": "complete"}),
        )
        orchestrator._fetcher = fetcher

        calls = {"n": 0}

        async def _flaky_uncovered_trade_windows(*, instrument, start_ts, end_ts):
            calls["n"] += 1
            if calls["n"] <= 2:  # both attempts on the first chunk
                raise RuntimeError("db blip during the coverage check")
            return [(start_ts, end_ts)]

        orchestrator._uncovered_trade_windows = _flaky_uncovered_trade_windows

        gap = Gap(
            data_type="trade",
            instrument="GCQ6",
            exchange="COMEX",
            start_ts=first_start,
            end_ts=second_end,
        )
        stats = await orchestrator.fill([gap])

        # The blip is charged to its own chunk and the run continues.
        assert stats.chunks_failed == 1
        assert stats.chunks_fetched == 1
        assert calls["n"] == 3  # two attempts on the first chunk, then the second
        # The summary is emitted, which is what the runbook reads.
        assert stats.duration_seconds > 0
        assert orchestrator.last_run is stats
    finally:
        await engine.dispose()


def _minute_range(start: datetime, count: int) -> list[datetime]:
    return [start + timedelta(minutes=i) for i in range(count)]


async def test_reconcile_writes_coverage_for_present_unledgered_bars():
    # An out-of-band script wrote minute_bars but no data_coverage row. The
    # reconcile must stamp coverage for the contiguous present span so the ledger
    # stops lagging reality (the Phase 6B "catches up at next boot" claim).
    engine, session_factory = await _make_session_factory()
    try:
        now = datetime(2026, 6, 15, 12, 20, tzinfo=timezone.utc)
        recorder_started_at = now
        present = _minute_range(datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc), 10)
        await _insert_minute_bars(session_factory, *present)

        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=recorder_started_at,
            settings=_settings(backfill_lookback_days=1),
        )

        written = await orchestrator.reconcile_minute_bar_coverage(now)

        assert written == 1
        rows = await _coverage_rows(session_factory)
        minute_rows = [r for r in rows if r.data_type == "minute_bar"]
        assert len(minute_rows) == 1
        row = minute_rows[0]
        assert row.source == "backfill"
        assert _as_utc(row.start_ts) == datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)
        assert _as_utc(row.end_ts) == datetime(2026, 6, 15, 12, 10, tzinfo=timezone.utc)

        # The reconciled range must no longer be re-detected as a minute_bar gap.
        gaps = await orchestrator.compute_gaps(now)
        for gap in gaps:
            if gap.data_type != "minute_bar":
                continue
            assert not (
                gap.start_ts < datetime(2026, 6, 15, 12, 10, tzinfo=timezone.utc)
                and gap.end_ts > datetime(2026, 6, 15, 12, 1, tzinfo=timezone.utc)
            )
    finally:
        await engine.dispose()


async def test_reconcile_splits_span_around_hole_and_leaves_hole_uncovered():
    # A genuine intra-span hole must split the present run into two coverage
    # spans and leave the hole itself uncovered — the reconcile must never claim
    # coverage where bars do not physically exist.
    engine, session_factory = await _make_session_factory()
    try:
        now = datetime(2026, 6, 15, 12, 20, tzinfo=timezone.utc)
        first_run = _minute_range(datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc), 3)
        second_run = _minute_range(datetime(2026, 6, 15, 12, 6, tzinfo=timezone.utc), 3)
        await _insert_minute_bars(session_factory, *first_run, *second_run)

        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=now,
            settings=_settings(backfill_lookback_days=1),
        )

        written = await orchestrator.reconcile_minute_bar_coverage(now)

        assert written == 2
        rows = await _coverage_rows(session_factory)
        spans = sorted(
            (_as_utc(r.start_ts), _as_utc(r.end_ts))
            for r in rows
            if r.data_type == "minute_bar"
        )
        assert spans == [
            (
                datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc),
                datetime(2026, 6, 15, 12, 3, tzinfo=timezone.utc),
            ),
            (
                datetime(2026, 6, 15, 12, 6, tzinfo=timezone.utc),
                datetime(2026, 6, 15, 12, 9, tzinfo=timezone.utc),
            ),
        ]
        # The hole (12:03..12:05 markers absent) is not covered by any span.
        assert all(
            not (start <= datetime(2026, 6, 15, 12, 5, tzinfo=timezone.utc) <= end)
            for start, end in spans
        )
    finally:
        await engine.dispose()


async def test_reconcile_is_idempotent():
    engine, session_factory = await _make_session_factory()
    try:
        now = datetime(2026, 6, 15, 12, 20, tzinfo=timezone.utc)
        present = _minute_range(datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc), 10)
        await _insert_minute_bars(session_factory, *present)

        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=now,
            settings=_settings(backfill_lookback_days=1),
        )

        first = await orchestrator.reconcile_minute_bar_coverage(now)
        second = await orchestrator.reconcile_minute_bar_coverage(now)

        assert first == 1
        # Second pass is a no-op: the span it would write is already ledgered, so
        # it is subtracted out of the candidate windows (no duplicate row).
        assert second == 0
        rows = [r for r in await _coverage_rows(session_factory) if r.data_type == "minute_bar"]
        assert len(rows) == 1
    finally:
        await engine.dispose()


# ── source-aware gap detection from the cutover (live-only sessions) ─────────
#
# Every research harness reads `where source = 'history'`. Gap detection and its
# inverse were source-blind, so a minute the live feed had written counted as
# present and the history replay for it never ran. Measured on 2026-08-08: ES
# had 2 of 17 front-month sessions visible to the harnesses since live
# ingestion began, against 21 of 29 before it, while 14 of those 17 were
# complete in the table. The repair is forward-only, so sessions that produced
# already-published numbers keep producing them.

_AFTER_CUT = datetime(2026, 8, 12, 12, 1, tzinfo=timezone.utc)
_BEFORE_CUT = datetime(2026, 6, 15, 12, 1, tzinfo=timezone.utc)


def _at(anchor: datetime, minutes: int) -> datetime:
    return anchor + timedelta(minutes=minutes)


async def _gaps_covering(orchestrator, now: datetime, instant: datetime) -> bool:
    gaps = await orchestrator.compute_gaps(now)
    return any(
        gap.data_type == "minute_bar"
        and _as_utc(gap.start_ts) <= instant <= _as_utc(gap.end_ts)
        for gap in gaps
    )


async def _run_split_source_case(anchor: datetime):
    """History bars at +0..+4, live-only bars at +5..+9. Returns (live?, hist?)."""
    engine, session_factory = await _make_session_factory()
    try:
        now = _at(anchor, 19)
        await _insert_minute_bars(session_factory, *_minute_range(anchor, 5))
        await _insert_minute_bars(
            session_factory,
            *_minute_range(_at(anchor, 5), 5),
            source="live",
        )
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=now,
            settings=_settings(backfill_lookback_days=1),
        )
        live_is_gap = await _gaps_covering(orchestrator, now, _at(anchor, 7))
        history_is_gap = await _gaps_covering(orchestrator, now, _at(anchor, 2))
        return live_is_gap, history_is_gap
    finally:
        await engine.dispose()


async def test_live_only_minutes_after_cutover_are_detected_as_a_gap():
    live_is_gap, history_is_gap = await _run_split_source_case(_AFTER_CUT)

    assert live_is_gap, "a live-only minute after the cutover must be re-fetched as history"
    assert not history_is_gap, "a minute already stored as history must never be re-fetched"


async def test_live_only_minutes_before_cutover_are_left_alone():
    # The forward-only boundary. Making detection source-aware everywhere would
    # re-fetch the study window and overwrite the rows behind C-087 and C-089.
    live_is_gap, history_is_gap = await _run_split_source_case(_BEFORE_CUT)

    assert not live_is_gap, "a live-only minute before the cutover must not be re-fetched"
    assert not history_is_gap


async def test_the_cutover_minute_itself_is_on_the_source_aware_side():
    # The constant reads "at or after", and the minute it names is the last of
    # the study window plus one. Which side of the boundary that minute falls on
    # decides whether a published number can still be reproduced, so pin it.
    #
    # A gap anchors its `start_ts` on the first MISSING marker, so asking whether
    # an instant lies inside a gap cannot separate the two cases: the boundary
    # minute reads as covered either way. The anchor itself separates them. Live
    # bars run either side of the cutover, all inside one market window, so the
    # anchor of the gap that follows them IS the first minute that stopped
    # counting. Markers are opening edges, so with `>=` that anchor is the
    # cutover itself; a `>` predicate would grandfather the cutover minute and
    # push the anchor a minute later.
    engine, session_factory = await _make_session_factory()
    try:
        now = _HISTORY_SOURCE_CUTOVER + timedelta(minutes=12)
        await _insert_minute_bars(
            session_factory,
            *_minute_range(_HISTORY_SOURCE_CUTOVER - timedelta(minutes=3), 6),
            source="live",
        )
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=now,
            settings=_settings(backfill_lookback_days=1),
        )

        gaps = await orchestrator.compute_gaps(now)
        trailing = [
            gap
            for gap in gaps
            if gap.data_type == "minute_bar"
            and _as_utc(gap.end_ts) >= _HISTORY_SOURCE_CUTOVER
        ]
        assert len(trailing) == 1, [str(gap.start_ts) for gap in trailing]

        assert _as_utc(trailing[0].start_ts) == _HISTORY_SOURCE_CUTOVER, (
            "the last live minute before the cutover must still count as present, "
            "and the cutover minute itself must not"
        )
    finally:
        await engine.dispose()


async def test_reconcile_does_not_ledger_a_live_only_span_after_cutover():
    # `reconcile_minute_bar_coverage` is the documented inverse of the gap
    # detector. If it stays source-blind it stamps coverage over the live-only
    # span, that coverage is subtracted before detection runs, and the gap the
    # detector would now find never reaches it.
    engine, session_factory = await _make_session_factory()
    try:
        now = _at(_AFTER_CUT, 19)
        await _insert_minute_bars(
            session_factory,
            *_minute_range(_AFTER_CUT, 10),
            source="live",
        )
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=now,
            settings=_settings(backfill_lookback_days=1),
        )

        written = await orchestrator.reconcile_minute_bar_coverage(now)

        assert written == 0
        assert [r for r in await _coverage_rows(session_factory) if r.data_type == "minute_bar"] == []
    finally:
        await engine.dispose()


async def test_reconcile_still_ledgers_a_live_only_span_before_cutover():
    engine, session_factory = await _make_session_factory()
    try:
        now = _at(_BEFORE_CUT, 19)
        await _insert_minute_bars(
            session_factory,
            *_minute_range(_BEFORE_CUT, 10),
            source="live",
        )
        orchestrator = _make_orchestrator(
            session_factory=session_factory,
            recorder_started_at=now,
            settings=_settings(backfill_lookback_days=1),
        )

        written = await orchestrator.reconcile_minute_bar_coverage(now)

        assert written == 1
    finally:
        await engine.dispose()

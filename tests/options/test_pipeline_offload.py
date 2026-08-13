"""Pipeline offload + bulk insert parity (options persistence on booksmart_data).

Covers:
- Golden parity for ``insert_snapshot_with_strikes`` after the
  compute-before-transaction + bulk-insert restructure: snapshot header,
  strike row count, and per-row values (gex_oi/gex_vol included) must match
  the per-quote ``strike_gex`` arithmetic, deterministically across runs.
- ``run_stream`` executes GEX/hedging compute via ``asyncio.to_thread`` (off the
  event loop thread) while the async persist + event publishing stay on the loop.
- ``run`` (the POLLING path) does the same. It did not until 2026-07-27: it
  computed inline on the loop, which on the CBOE path stalled ES for 2.5-4.8 min
  per run and got the process cut as a NATS slow consumer every ~20 minutes.
"""

from __future__ import annotations

import threading
from datetime import datetime, timedelta, timezone
from typing import AsyncIterator

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.gex import strike_gex
from booksmart.options.repository import OptionsRepository
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType

NOW = datetime(2026, 6, 10, 12, 0, tzinfo=timezone.utc)
FIXED_EXPIRY = datetime(2026, 7, 28, 18, 0, tzinfo=timezone.utc)
SPOT = 3300.0


def _quote(
    symbol: str,
    strike: float,
    option_type: OptionType,
    *,
    gamma: float = 0.01,
    delta: float = 0.5,
    volume: int = 100,
    open_interest: int = 200,
    expiration: datetime = FIXED_EXPIRY,
) -> OptionQuote:
    return OptionQuote(
        symbol=symbol,
        underlying="GCQ6",
        strike=strike,
        expiration=expiration,
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=volume,
        open_interest=open_interest,
        timestamp=NOW,
        delta=delta,
        gamma=gamma,
        iv=0.2,
    )


def _chain(expiration: datetime = FIXED_EXPIRY) -> OptionsChainSnapshot:
    """Small synthetic chain: mixed calls/puts plus one zero-OI/zero-volume put."""
    quotes = [
        _quote("OGQ6 C3300", 3300.0, OptionType.CALL, gamma=0.010, delta=0.55,
               expiration=expiration),
        _quote("OGQ6 P3250", 3250.0, OptionType.PUT, gamma=0.012, delta=-0.45,
               expiration=expiration),
        _quote("OGQ6 C3350", 3350.0, OptionType.CALL, gamma=0.008, delta=0.35,
               volume=50, open_interest=400, expiration=expiration),
        _quote("OGQ6 P3200", 3200.0, OptionType.PUT, gamma=0.015, delta=-0.30,
               volume=0, open_interest=0, expiration=expiration),
        _quote("OGQ6 C3400", 3400.0, OptionType.CALL, gamma=0.005, delta=0.20,
               volume=10, open_interest=1000, expiration=expiration),
    ]
    return OptionsChainSnapshot(
        underlying="GCQ6",
        spot_price=SPOT,
        quotes=quotes,
        timestamp=NOW,
        provider="rithmic",
    )


def _snapshot_data(buckets: dict | None = None) -> dict:
    data = {
        "symbol": "GC",
        "provider": "rithmic",
        "fetched_at": NOW,
        "total_gex": -1234.5,
        "zero_gamma": 3310.0,
        "call_wall_strike": 3400.0,
        "call_wall_gex": 250.0,
        "put_wall_strike": 3200.0,
        "put_wall_gex": -180.0,
        "pc_ratio": 0.85,
    }
    if buckets is not None:
        data["bucket_metrics"] = buckets
    return data


# ── Golden parity: bulk-insert restructure preserves header + row values ─────


async def test_insert_snapshot_with_strikes_golden_parity(bd_session):
    repo = OptionsRepository()
    chain = _chain()
    buckets = {"all": {"quote_count": len(chain.quotes)}}

    snapshot_id = await repo.insert_snapshot_with_strikes(
        snapshot_data=_snapshot_data(buckets),
        quotes=chain.quotes,
        spot_price=chain.spot_price,
    )

    header = await repo.get_latest_snapshot("GC")
    assert header is not None
    assert header["id"] == snapshot_id
    assert header["provider"] == "rithmic"
    assert header["spot_price"] == SPOT
    assert header["total_gex_oi"] == -1234.5
    assert header["zero_gamma_strike"] == 3310.0
    assert header["call_wall_strike"] == 3400.0
    assert header["call_wall_gex"] == 250.0
    assert header["put_wall_strike"] == 3200.0
    assert header["put_wall_gex"] == -180.0
    assert header["pc_ratio"] == 0.85
    assert header["bucket_metrics"] == buckets

    # top_5_gex: per-quote OI GEX sorted by |gex| desc — the original arithmetic.
    expected_top5 = [
        {
            "strike": q.strike,
            "gex": strike_gex(
                q.gamma, q.open_interest or 0, SPOT, multiplier=100, is_call=q.is_call
            ),
        }
        for q in chain.quotes
    ]
    expected_top5.sort(key=lambda x: abs(x["gex"]), reverse=True)
    assert header["top_5_gex"] == expected_top5[:5]

    rows = await repo.get_strikes_by_snapshot(snapshot_id)
    assert len(rows) == len(chain.quotes)
    rows_by_key = {(r["strike"], r["option_type"]): r for r in rows}
    assert len(rows_by_key) == len(chain.quotes)
    for q in chain.quotes:
        row = rows_by_key[(q.strike, "call" if q.is_call else "put")]
        oi = q.open_interest or 0
        vol = q.volume or 0
        assert row["snapshot_id"] == snapshot_id
        assert row["expiration"] == q.expiration.isoformat()
        assert row["bid"] == q.bid
        assert row["ask"] == q.ask
        assert row["volume"] == vol
        assert row["open_interest"] == oi
        assert row["delta"] == q.delta
        assert row["gamma"] == q.gamma
        assert row["iv"] == q.iv
        assert row["gex_oi"] == strike_gex(q.gamma, oi, SPOT, multiplier=100, is_call=q.is_call)
        assert row["gex_vol"] == strike_gex(q.gamma, vol, SPOT, multiplier=100, is_call=q.is_call)
        assert row["oi_change_1d"] is None
        assert row["vol_change_20m"] is None


async def test_insert_snapshot_with_strikes_deterministic_across_runs(bd_session):
    repo = OptionsRepository()
    chain = _chain()

    id1 = await repo.insert_snapshot_with_strikes(_snapshot_data(), chain.quotes, chain.spot_price)
    id2 = await repo.insert_snapshot_with_strikes(_snapshot_data(), chain.quotes, chain.spot_price)
    assert id1 != id2

    def _strip(rows: list[dict]) -> list[dict]:
        return [{k: v for k, v in r.items() if k not in ("id", "snapshot_id")} for r in rows]

    assert _strip(await repo.get_strikes_by_snapshot(id1)) == _strip(
        await repo.get_strikes_by_snapshot(id2)
    )

    snaps = {s["id"]: s for s in await repo.get_recent_snapshots("GC", limit=2)}
    header1 = {k: v for k, v in snaps[id1].items() if k != "id"}
    header2 = {k: v for k, v in snaps[id2].items() if k != "id"}
    assert header1 == header2


async def test_insert_snapshot_with_strikes_empty_quotes(bd_session):
    repo = OptionsRepository()
    snapshot_id = await repo.insert_snapshot_with_strikes(_snapshot_data(), [], SPOT)
    assert await repo.get_strikes_by_snapshot(snapshot_id) == []
    header = await repo.get_latest_snapshot("GC")
    assert header is not None and header["top_5_gex"] == []


# ── run_stream: compute offloaded via asyncio.to_thread; persist loop-side ────


class _StreamingFeed:
    """Single-chain streaming feed stub for ``run_stream``."""

    def __init__(self, chain: OptionsChainSnapshot) -> None:
        self._chain = chain

    def provides_greeks(self) -> bool:
        return True

    def is_streaming(self) -> bool:
        return True

    async def stream(self) -> AsyncIterator[OptionsChainSnapshot]:
        yield self._chain


class _RecordingRepository:
    """Duck-typed async repository capturing the thread each insert ran on."""

    def __init__(self) -> None:
        self.thread_ids: list[int] = []
        self.calls: list[dict] = []

    async def insert_snapshot_with_strikes(self, snapshot_data, quotes, spot_price, multiplier=100):
        self.thread_ids.append(threading.get_ident())
        self.calls.append(
            {"snapshot_data": snapshot_data, "quotes": quotes, "spot_price": spot_price}
        )
        return 1


class _RecordingBus:
    """Duck-typed event bus capturing the thread each publish ran on."""

    def __init__(self) -> None:
        self.events: list = []
        self.thread_ids: list[int] = []

    async def publish(self, event) -> None:
        self.thread_ids.append(threading.get_ident())
        self.events.append(event)


class _RecordingMonitoring:
    """Duck-typed monitoring sink capturing pipeline-duration reports."""

    def __init__(self) -> None:
        self.calls: list[dict] = []
        self.thread_ids: list[int] = []

    def report_pipeline_duration_ms(self, duration_ms, breakdown=None, now=None) -> None:
        self.thread_ids.append(threading.get_ident())
        self.calls.append({"duration_ms": duration_ms, "breakdown": breakdown})


@pytest.mark.asyncio
async def test_run_stream_offloads_compute_and_persists_loop_side():
    # run_stream uses the real wall clock for DTE, so keep the expiry in the
    # future relative to the test run rather than pinning a calendar date.
    chain = _chain(expiration=datetime.now(timezone.utc) + timedelta(days=45))
    repo = _RecordingRepository()
    bus = _RecordingBus()
    monitoring = _RecordingMonitoring()
    engine = OptionsEngine(
        feed=_StreamingFeed(chain),
        config=OptionsEngineConfig(symbol="GC"),
        event_bus=bus,
        repository=repo,
        monitoring=monitoring,
    )

    loop_thread = threading.get_ident()
    await engine.run_stream()

    # The async persist runs ON the loop thread (the worker computes GEX/hedging
    # off-loop; the repository commit is awaited loop-side after to_thread returns).
    assert repo.thread_ids and all(t == loop_thread for t in repo.thread_ids)
    # Event publishing stayed on the loop.
    assert bus.thread_ids and all(t == loop_thread for t in bus.thread_ids)
    assert len(bus.events) == 2  # OptionsUpdate + HedgingPressureUpdate

    # The pipeline duration was reported to monitoring on the loop thread, with
    # the per-stage breakdown attached (wiring for the slow-run WARNING).
    assert len(monitoring.calls) == 1
    assert all(t == loop_thread for t in monitoring.thread_ids)
    assert monitoring.calls[0]["duration_ms"] >= 0.0
    assert "strikes=" in monitoring.calls[0]["breakdown"]

    # The persist received a snapshot of the inputs: equal content, copied list.
    call = repo.calls[0]
    assert call["quotes"] == chain.quotes
    assert call["quotes"] is not chain.quotes
    assert call["spot_price"] == chain.spot_price
    assert call["snapshot_data"]["symbol"] == "GC"
    assert call["snapshot_data"]["bucket_metrics"]

    snapshot = await engine.get_latest_snapshot()
    hedging = await engine.get_latest_hedging_pressure()
    assert snapshot is not None and snapshot["total_gex"] != 0.0
    assert hedging is not None and "buckets" in hedging


@pytest.mark.asyncio
async def test_run_stream_swallows_worker_exception_and_advances_clock(monkeypatch):
    """A pipeline failure in the worker thread must propagate through
    asyncio.to_thread into run_stream's except block: the loop keeps running,
    _last_pipeline_run advances (so the next chain re-arms the cadence), no
    stale snapshot/hedging is published, and no events are emitted."""
    chain = _chain(expiration=datetime.now(timezone.utc) + timedelta(days=45))
    bus = _RecordingBus()
    engine = OptionsEngine(
        feed=_StreamingFeed(chain),
        config=OptionsEngineConfig(symbol="GC"),
        event_bus=bus,
        repository=_RecordingRepository(),
    )

    def _boom(*args, **kwargs):
        raise RuntimeError("compute exploded in worker")

    # _run_pipeline_blocking is the exact callable handed to asyncio.to_thread.
    monkeypatch.setattr(engine, "_run_pipeline_blocking", _boom)

    await engine.run_stream()  # must not raise

    assert engine._last_pipeline_run is not None
    assert engine._latest_snapshot is None
    assert engine._latest_hedging_pressure is None
    assert bus.events == []


# ── run (polling): same offload — this is the path that starved ES ────────────


class _PollingFeed:
    """Single-chain polling feed stub for ``run`` (the CBOE path)."""

    def __init__(self, chain: OptionsChainSnapshot) -> None:
        self._chain = chain
        self.fetch_calls = 0

    def provides_greeks(self) -> bool:
        return True

    def is_streaming(self) -> bool:
        return False

    async def fetch_chain(self, symbol: str) -> OptionsChainSnapshot:
        self.fetch_calls += 1
        return self._chain


@pytest.mark.asyncio
async def test_run_offloads_compute_and_persists_loop_side():
    """The polling path must offload exactly like run_stream.

    Until 2026-07-27 ``run`` computed GEX/hedging/buckets inline. On the CBOE
    path that carries the full-chain greeks AND _compute_dealer_flow's profile
    grid — 2.5-4.8 min per run on ES, which blew the NATS 30s write deadline,
    got the client cut as a slow consumer every ~20 min, and wiped SVI's warmup
    on each reconnect (main.py reset_market_runtime_state).
    """
    chain = _chain(expiration=datetime.now(timezone.utc) + timedelta(days=45))
    feed = _PollingFeed(chain)
    repo = _RecordingRepository()
    bus = _RecordingBus()
    engine = OptionsEngine(
        feed=feed,
        config=OptionsEngineConfig(symbol="GC"),
        event_bus=bus,
        repository=repo,
    )

    loop_thread = threading.get_ident()
    compute_threads: list[int] = []
    real_pipeline = engine._run_pipeline_blocking

    def _recording_pipeline(*args, **kwargs):
        compute_threads.append(threading.get_ident())
        return real_pipeline(*args, **kwargs)

    engine._run_pipeline_blocking = _recording_pipeline

    await engine.run()

    assert feed.fetch_calls == 1
    # The compute ran OFF the loop thread. This is the whole point of the fix.
    assert compute_threads and all(t != loop_thread for t in compute_threads)
    # Persist + publish stayed ON it (async work is not thread-safe off-loop).
    assert repo.thread_ids and all(t == loop_thread for t in repo.thread_ids)
    assert bus.thread_ids and all(t == loop_thread for t in bus.thread_ids)
    assert len(bus.events) == 2  # OptionsUpdate + HedgingPressureUpdate

    # Same persist payload the inline version produced: enriched quotes copied
    # out of the worker, bucket metrics attached, live spot provenance.
    call = repo.calls[0]
    assert call["spot_price"] == chain.spot_price
    assert call["quotes"] and call["quotes"] is not chain.quotes
    assert call["snapshot_data"]["symbol"] == "GC"
    assert call["snapshot_data"]["spot_source"] == "live"
    assert call["snapshot_data"]["bucket_metrics"]

    snapshot = await engine.get_latest_snapshot()
    hedging = await engine.get_latest_hedging_pressure()
    assert snapshot is not None and snapshot["total_gex"] != 0.0
    assert hedging is not None and "buckets" in hedging


@pytest.mark.asyncio
async def test_run_swallows_worker_exception(monkeypatch):
    """A worker-thread failure propagates back through asyncio.to_thread into
    run's except block: no raise, no stale publish, no half-written state."""
    chain = _chain(expiration=datetime.now(timezone.utc) + timedelta(days=45))
    bus = _RecordingBus()
    repo = _RecordingRepository()
    engine = OptionsEngine(
        feed=_PollingFeed(chain),
        config=OptionsEngineConfig(symbol="GC"),
        event_bus=bus,
        repository=repo,
    )

    def _boom(*args, **kwargs):
        raise RuntimeError("compute exploded in worker")

    monkeypatch.setattr(engine, "_run_pipeline_blocking", _boom)

    await engine.run()  # must not raise

    assert engine._latest_snapshot is None
    assert engine._latest_hedging_pressure is None
    assert bus.events == []
    assert repo.calls == []


@pytest.mark.asyncio
async def test_run_reports_pipeline_duration_loop_side():
    """The polling path must report its duration to monitoring, like run_stream.

    ``options.pipeline_duration_ms`` exists, alerts above threshold, and until now
    was fed only by ``run_stream``. ``run`` unpacked the same ``total_ms`` and
    ``breakdown`` into throwaway names, so the ONE product slow enough to need the
    metric -- the CBOE poller, measured at 335s to 447s per run on ES -- was the
    only one emitting nothing. Reporting is loop-side for the reason run_stream
    already states: _safe_alert schedules on the running loop, which the worker
    thread does not have.
    """
    chain = _chain(expiration=datetime.now(timezone.utc) + timedelta(days=45))
    monitoring = _RecordingMonitoring()
    engine = OptionsEngine(
        feed=_PollingFeed(chain),
        config=OptionsEngineConfig(symbol="GC"),
        event_bus=_RecordingBus(),
        repository=_RecordingRepository(),
        monitoring=monitoring,
    )

    loop_thread = threading.get_ident()
    await engine.run()

    assert len(monitoring.calls) == 1
    assert all(t == loop_thread for t in monitoring.thread_ids)
    assert monitoring.calls[0]["duration_ms"] >= 0.0
    # The breakdown is the per-stage split that makes a slow run diagnosable at
    # all; a bare duration would not have identified the bucket pass.
    breakdown = monitoring.calls[0]["breakdown"]
    assert "strikes=" in breakdown
    assert "buckets_ms=" in breakdown


@pytest.mark.asyncio
async def test_run_without_monitoring_still_completes():
    """Monitoring is optional wiring, so the poll must not require it.

    Most of this suite builds the engine with monitoring=None, and every non-test
    caller could too. Pinning this keeps the new report from becoming a hard
    dependency that turns an absent sink into a dark pipeline.
    """
    chain = _chain(expiration=datetime.now(timezone.utc) + timedelta(days=45))
    repo = _RecordingRepository()
    engine = OptionsEngine(
        feed=_PollingFeed(chain),
        config=OptionsEngineConfig(symbol="GC"),
        event_bus=_RecordingBus(),
        repository=repo,
    )

    await engine.run()

    assert engine.monitoring is None
    assert len(repo.calls) == 1

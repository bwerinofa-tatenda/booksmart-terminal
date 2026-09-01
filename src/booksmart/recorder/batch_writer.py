"""Bounded async batch writer for recorder and persistence rows."""

from __future__ import annotations

import asyncio
import logging
import time
from collections import deque
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from threading import Lock
from typing import Protocol

from sqlalchemy import func
from sqlalchemy.dialects.postgresql import insert as pg_insert

from ..core.booksmart_data_models import (
    BdRegimeTransitionModel,
    FlowAbsorptionEventModel,
    IngestLossEventModel,
    OiDailyModel,
    SignalEventModel,
    UoaAlertModel,
)
from ..core.models import (
    AbsorptionEventModel,
    BboQuoteModel,
    ClustererCheckpointModel,
    DataCoverageModel,
    DeltaMetricModel,
    EpisodeLogModel,
    GateDecisionLogModel,
    HeatmapColumnModel,
    HedgingPressureModel,
    LargeTradeAlertModel,
    LargeTradeFollowThroughModel,
    LiquidityDynamicsModel,
    LiquidityKeyLevelModel,
    LiquidityRefillEpisodeModel,
    LiquidityRegimeModel,
    MbpSnapshotModel,
    OptionsTradeModel,
    SessionCVDModel,
    SVIAlertModel,
    SVIMetricModel,
    SweepEventModel,
    TradeModel,
    UOAAdvStateModel,
    UOAEventModel,
)

logger = logging.getLogger(__name__)


# #156: how often a failed flush is retried before the batch is declared lost,
# and how long to wait between attempts. Operator ruling 2026-08-12, branch A.
#
# Retrying a write is normally the wrong reflex, but two measured facts make it
# right here. The replay cannot duplicate: ``trades`` is keyed
# (ts, instrument, trade_id) and every insert below ends in
# ``on_conflict_do_nothing`` or an explicit upsert. And nothing else can repair
# the hole with REAL prints. Until T24 Layer 1 landed on 2026-08-18 nothing
# repaired it at all: the backfill's coverage check was a ``LIMIT 1`` over a
# sub-range minutes to hours wide, and every hole measured in production sits
# inside 383 to 12,013 surviving rows, so synthesis was skipped permanently.
# That check is a contiguity test now and the hole does get filled, but it is
# filled with rows derived from bar OHLCV, which give SVI approximated signed
# volume rather than the tick history that was lost. Without this retry a lost
# trade batch is still lost for good; what replaces it is an approximation.
#
# The delays are short on purpose. The losses recorded in production hit two to
# five different tables inside the same second, which is the connection going
# away rather than a bad batch, and the next attempt is what recovers it. The
# whole budget is under a second so the flush loop is never blocked for long,
# and it is skipped entirely while stopping.
_FLUSH_MAX_RETRIES = 3
_FLUSH_RETRY_DELAYS_S = (0.05, 0.2, 0.5)


class AsyncSessionFactory(Protocol):
    def __call__(self): ...


_TABLES = {
    "absorption_events": AbsorptionEventModel,
    "trades": TradeModel,
    "bbo_quotes": BboQuoteModel,
    "mbp_snapshots": MbpSnapshotModel,
    "heatmap_columns": HeatmapColumnModel,
    "options_trades": OptionsTradeModel,
    "data_coverage": DataCoverageModel,
    "delta_metrics": DeltaMetricModel,
    "session_cvd": SessionCVDModel,
    "liquidity_dynamics": LiquidityDynamicsModel,
    "refill_episodes": LiquidityRefillEpisodeModel,
    "pattern_episodes": EpisodeLogModel,
    "ledger_gate_decisions": GateDecisionLogModel,
    "liquidity_key_levels": LiquidityKeyLevelModel,
    "liquidity_regimes": LiquidityRegimeModel,
    "hedging_pressure": HedgingPressureModel,
    "svi_metrics": SVIMetricModel,
    "sweep_events": SweepEventModel,
    "large_trade_alerts": LargeTradeAlertModel,
    "large_trade_followthroughs": LargeTradeFollowThroughModel,
    "svi_alerts": SVIAlertModel,
    "uoa_events": UOAEventModel,
    "clusterer_checkpoints": ClustererCheckpointModel,
    "uoa_adv_state": UOAAdvStateModel,
    "ingest_loss_events": IngestLossEventModel,
    "signal_events": SignalEventModel,
    "flow_absorption_events": FlowAbsorptionEventModel,
    "uoa_alerts": UoaAlertModel,
    "oi_daily": OiDailyModel,
    "regime_transitions": BdRegimeTransitionModel,
}

# Event-timestamp column per table for commit-coupled coverage. Tables absent
# from this map are not coverage-coupled (no on_commit notification).
_TS_COLUMNS = {
    "trades": "ts",
    "bbo_quotes": "ts",
    "mbp_snapshots": "ts",
    "options_trades": "ts",
    "minute_bars": "timestamp",
}

# Instrument-identity column per coverage-coupled table. Commit/loss coverage is
# per (data_type, instrument), so a flushed batch is grouped by this column
# before being reported — a batch may span several instruments (e.g. two futures
# contracts during a roll). Mirrors the ``instrument or "*"`` key the recorder
# opens intervals under (options rows key on the underlying, "*" when absent).
_INSTRUMENT_COLUMNS = {
    "trades": "instrument",
    "bbo_quotes": "instrument",
    "mbp_snapshots": "instrument",
    "options_trades": "underlying",
    "minute_bars": "instrument",
}


class BatchWriter:
    """Non-blocking, bounded queues with SQLAlchemy Core batch flushes."""

    def __init__(
        self,
        session_factory_or_pool,
        config,
        *,
        on_loss=None,
        on_commit=None,
    ) -> None:
        self._session_factory = session_factory_or_pool
        self.flush_rows = int(getattr(config, "recorder_flush_rows", 500))
        self.flush_interval_ms = int(
            getattr(config, "recorder_flush_interval_ms", 1000)
        )
        self.queue_max_rows = int(getattr(config, "recorder_queue_max_rows", 50_000))

        # Optional commit-coupled coverage callbacks. Subscribable after
        # construction (the CoverageTracker wires itself in) as well as injected.
        self.on_loss = on_loss
        self.on_commit = on_commit

        self._queues: dict[str, deque[dict]] = {}
        self._lock = Lock()
        self._flush_event: asyncio.Event | None = None
        self._loop: asyncio.AbstractEventLoop | None = None
        self._stopping = False

        self.rows_written = 0
        self.rows_dropped = 0
        self.last_flush_ms = 0.0
        self.last_flush_ms_by_table: dict[str, float] = {}
        """Milliseconds spent inside each table's write, for the LAST cycle only.

        ``flush_once`` writes sequentially and awaits one transaction per table,
        so the values partition ``last_flush_ms`` and a share is a real share.
        Rebuilt per cycle rather than accumulated: a table that wrote nothing
        this cycle must not appear to have cost time in it."""
        self.write_errors = 0
        self.ingest_loss_rows = 0
        # #156: batches a retry saved. write_errors stays the count of batches
        # actually LOST, so this is the only place a near-miss is visible; a
        # recovery that only ever reached a log line would age out of retention
        # exactly like the seed yield in T6 did.
        self.flush_retries = 0

    def _enqueue(self, table_key: str, row: dict) -> tuple[bool, bool]:
        """Append under the lock. Returns (accepted, should_flush)."""
        with self._lock:
            queue = self._queues.get(table_key)
            if queue is None:
                queue = deque(maxlen=self.queue_max_rows)
                self._queues[table_key] = queue
            if len(queue) >= self.queue_max_rows:
                self.rows_dropped += 1
                if table_key == "ingest_loss_events":
                    # The loss-event ROW was dropped, but the data loss it records
                    # is real: still count its rows into ingest_loss_rows so the
                    # CRITICAL monitoring rule fires. Persistence of the loss row
                    # failed, not the loss itself — never let it go unalerted.
                    self.ingest_loss_rows += int(row.get("rows_lost", 0) or 0)
                return False, False
            queue.append(row)
            if table_key == "ingest_loss_events":
                # Count the DROPPED data rows this loss event represents, not the
                # loss-event row itself: the alert reports {value} as rows lost.
                self.ingest_loss_rows += int(row.get("rows_lost", 0) or 0)
            return True, len(queue) >= self.flush_rows

    def add(self, table_key: str, row: dict) -> bool:
        """Append a row without blocking; drop the incoming row if full.

        Returns ``True`` when the row was accepted, ``False`` on drop. On drop
        the ``on_loss`` callback (if set) is invoked outside the lock so a loss
        handler may safely re-enter ``add``.
        """
        accepted, should_flush = self._enqueue(table_key, row)
        if not accepted:
            if self.on_loss is not None:
                self.on_loss(table_key, [row], kind="overflow")
            return False
        if should_flush and self._flush_event is not None:
            self._flush_event.set()
        return True

    def add_threadsafe(self, table_key: str, row: dict) -> bool:
        """Thread-context variant: schedule the flush wake on the event loop."""
        accepted, should_flush = self._enqueue(table_key, row)
        if not accepted:
            if self.on_loss is not None:
                self.on_loss(table_key, [row], kind="overflow")
            return False
        if should_flush and self._flush_event is not None and self._loop is not None:
            self._loop.call_soon_threadsafe(self._flush_event.set)
        return True

    @property
    def queue_depths(self) -> dict[str, int]:
        with self._lock:
            return {key: len(queue) for key, queue in self._queues.items()}

    @property
    def queue_depth_max(self) -> int:
        depths = self.queue_depths
        return max(depths.values(), default=0)

    def stop(self) -> None:
        self._stopping = True
        if self._flush_event is not None:
            self._flush_event.set()

    async def run(self) -> None:
        """Flush forever until stopped or cancelled.

        Database errors are contained per batch: the failed rows are dropped,
        ``write_errors`` is incremented, and the loop continues.
        """
        self._flush_event = asyncio.Event()
        self._loop = asyncio.get_running_loop()
        interval = max(self.flush_interval_ms, 1) / 1000.0
        try:
            while not self._stopping:
                try:
                    await asyncio.wait_for(self._flush_event.wait(), timeout=interval)
                except asyncio.TimeoutError:
                    pass
                self._flush_event.clear()
                await self.flush_once()
        except asyncio.CancelledError:
            await self.flush_once()
            raise
        finally:
            await self.flush_once()

    async def flush_once(self) -> None:
        batches = self._drain()
        if not batches:
            return

        started = time.perf_counter()
        # Built locally and swapped in whole, so a reader mid-cycle sees the
        # previous complete cycle rather than a half-filled one.
        per_table: dict[str, float] = {}
        for table_key, rows in batches.items():
            table_started = time.perf_counter()
            try:
                await self._write_with_retry(table_key, rows)
                self.rows_written += len(rows)
                self._notify_commit(table_key, rows)
            except Exception as exc:
                self.write_errors += 1
                logger.warning(
                    "recorder.batch_write_failed table=%s rows=%d",
                    table_key,
                    len(rows),
                    exc_info=True,
                )
                if self.on_loss is not None:
                    # The writer is the last layer holding the exception, so if
                    # it is not handed over here the durable loss record can
                    # never say why the batch died (#162).
                    self.on_loss(table_key, rows, kind="flush_failure", cause=exc)
            finally:
                # A table that failed still held the cycle for as long as it
                # took to fail, and that time is charged to the others.
                per_table[table_key] = (time.perf_counter() - table_started) * 1000.0
        self.last_flush_ms_by_table = per_table
        self.last_flush_ms = (time.perf_counter() - started) * 1000.0

    async def _write_with_retry(self, table_key: str, rows: list[dict]) -> None:
        """Write one table's batch, retrying a transient failure in place (#156).

        Raises the LAST exception once the budget is exhausted, so the caller's
        except branch is reached exactly as before: one ``write_errors``, one
        log line, one ``on_loss``. That matters more than it looks.
        ``recorder.ingest_loss_rows`` is a CRITICAL alert at ``delta_gt 0`` with
        no sustain, and ``on_loss`` force-closes the coverage interval, so
        reporting per attempt would multiply both for a single loss.

        The backoff is skipped while stopping. ``run()`` awaits ``flush_once``
        from its ``CancelledError`` handler and again in ``finally``, and a
        connection that has just failed will not recover inside a sub-second
        wait, so waiting there only delays shutdown. The attempts still run.
        """
        for attempt in range(_FLUSH_MAX_RETRIES + 1):
            try:
                if table_key == "data_coverage_update":
                    await self._write_coverage_updates(rows)
                else:
                    await self._write_insert(table_key, rows)
                if attempt:
                    self.flush_retries += 1
                    logger.info(
                        "recorder.batch_write_recovered table=%s rows=%d "
                        "attempts=%d: transient failure, no data lost",
                        table_key,
                        len(rows),
                        attempt + 1,
                    )
                return
            except Exception:
                if attempt == _FLUSH_MAX_RETRIES:
                    raise
                if not self._stopping:
                    await asyncio.sleep(_FLUSH_RETRY_DELAYS_S[attempt])

    def _notify_commit(self, table_key: str, rows: list[dict]) -> None:
        """Push the committed per-instrument min/max event-ts of a batch.

        Coverage is per (data_type, instrument); a single flushed batch may carry
        rows for several instruments, so the commit is grouped by the table's
        instrument column and reported one instrument at a time. Reporting a
        table-wide min/max would extend every open interval of the type — false
        coverage for instruments whose rows were not in the batch.
        """
        if self.on_commit is None:
            return
        ts_column = _TS_COLUMNS.get(table_key)
        if ts_column is None:
            return
        instrument_column = _INSTRUMENT_COLUMNS.get(table_key)
        grouped: dict[str, list[datetime]] = {}
        for row in rows:
            ts = row.get(ts_column)
            if ts is None:
                continue
            instrument = (
                (row.get(instrument_column) or "*") if instrument_column else "*"
            )
            grouped.setdefault(instrument, []).append(ts)
        for instrument, stamps in grouped.items():
            self.on_commit(table_key, instrument, min(stamps), max(stamps), len(stamps))

    async def write_immediately(self, table_key: str, rows: list[dict]) -> int:
        """Write rows directly, bypassing the in-memory queue."""
        if not rows:
            return 0

        try:
            if table_key == "data_coverage_update":
                await self._write_coverage_updates(rows)
            else:
                await self._write_insert(table_key, rows)
            self.rows_written += len(rows)
        except Exception:
            self.write_errors += 1
            logger.warning(
                "recorder.batch_write_failed table=%s rows=%d",
                table_key,
                len(rows),
                exc_info=True,
            )
            raise
        return len(rows)

    def _drain(self) -> dict[str, list[dict]]:
        batches: dict[str, list[dict]] = {}
        with self._lock:
            for table_key, queue in self._queues.items():
                if not queue:
                    continue
                rows = list(queue)
                queue.clear()
                batches[table_key] = rows
        return batches

    async def _write_insert(self, table_key: str, rows: list[dict]) -> None:
        model = _TABLES[table_key]
        if table_key == "bbo_quotes":
            # `bbo-tie-first-write-wins`: two quotes stamped at the same
            # (ts, instrument) previously lost the later one to
            # on_conflict_do_nothing. De-dupe within the batch keeping the LAST
            # (avoids "ON CONFLICT ... cannot affect row a second time"), then
            # upsert so the freshest book wins the tie.
            deduped: dict[tuple, dict] = {}
            for row in rows:
                deduped[(row["ts"], row["instrument"])] = row
            rows = list(deduped.values())
        # Group by exact key-set: a single multi-row INSERT ... VALUES requires
        # identical keys across all dicts, and different writers for the same
        # table can legitimately emit different column subsets (e.g. event vs
        # snapshot rows for liquidity_key_levels). Grouping also lets omitted
        # columns fall back to their server/Python defaults per subgroup.
        groups: dict[frozenset, list[dict]] = {}
        for row in rows:
            groups.setdefault(frozenset(row.keys()), []).append(row)
        # One session/transaction for every chunk of this table so the per-table
        # flush is atomic: a later chunk raising rolls the whole table batch back
        # before flush_once reports on_commit/on_loss. Otherwise earlier chunks
        # could commit in isolation yet be counted as both covered and lost.
        async with self._session_scope() as session:
            for group_keys, group_rows in groups.items():
                # Postgres caps a statement at 32767 bind params. Chunk each group
                # so rows*columns stays well under the cap (headroom under 30_000).
                cols = len(group_keys)
                chunk = max(1, 30_000 // max(cols, 1))
                for start in range(0, len(group_rows), chunk):
                    sub_rows = group_rows[start : start + chunk]
                    stmt = pg_insert(model).values(sub_rows)
                    if table_key == "uoa_adv_state":
                        stmt = stmt.on_conflict_do_update(
                            index_elements=[
                                UOAAdvStateModel.symbol,
                                UOAAdvStateModel.trade_date,
                            ],
                            set_={
                                "session_volume": stmt.excluded.session_volume,
                                "session_premium": stmt.excluded.session_premium,
                            },
                        )
                    elif table_key == "bbo_quotes":
                        stmt = stmt.on_conflict_do_update(
                            index_elements=[
                                BboQuoteModel.ts,
                                BboQuoteModel.instrument,
                            ],
                            set_={
                                "bid": stmt.excluded.bid,
                                "ask": stmt.excluded.ask,
                                "bid_size": stmt.excluded.bid_size,
                                "ask_size": stmt.excluded.ask_size,
                            },
                        )
                    else:
                        stmt = stmt.on_conflict_do_nothing()
                    await session.execute(stmt)

    async def _write_coverage_updates(self, rows: list[dict]) -> None:
        """Natural-key upsert of coverage intervals (commit-coupled).

        Each row carries the full natural key (data_type, instrument, start_ts,
        source); ON CONFLICT extends end_ts to the greater of the stored and
        incoming values. Replaces the deleted UPDATE-by-negative-id scheme.
        """
        now = datetime.now(timezone.utc)
        # De-dupe same-natural-key rows within the batch (keep the greatest
        # end_ts): a throttled on_commit push and a subsequent split close can
        # both target one interval before the next flush drains the queue, and
        # ON CONFLICT DO UPDATE cannot affect the same row twice in one INSERT.
        deduped: dict[tuple, dict] = {}
        for row in rows:
            key = (row["data_type"], row["instrument"], row["start_ts"], row["source"])
            existing = deduped.get(key)
            if existing is None or row["end_ts"] >= existing["end_ts"]:
                deduped[key] = row
        values = [
            {
                "data_type": row["data_type"],
                "instrument": row["instrument"],
                "start_ts": row["start_ts"],
                "end_ts": row["end_ts"],
                "source": row["source"],
                "created_at": row.get("created_at", now),
                "updated_at": row.get("updated_at", now),
            }
            for row in deduped.values()
        ]
        stmt = pg_insert(DataCoverageModel).values(values)
        stmt = stmt.on_conflict_do_update(
            index_elements=[
                DataCoverageModel.data_type,
                DataCoverageModel.instrument,
                DataCoverageModel.start_ts,
                DataCoverageModel.source,
            ],
            set_={
                "end_ts": func.greatest(
                    DataCoverageModel.end_ts, stmt.excluded.end_ts
                ),
                "updated_at": stmt.excluded.updated_at,
            },
        )
        async with self._session_scope() as session:
            await session.execute(stmt)

    @asynccontextmanager
    async def _session_scope(self):
        """Yield one session spanning an entire per-table flush.

        When a session factory is injected, every statement of a table write runs
        in the SAME session/transaction so they commit or roll back together.
        When a bare session/pool is injected, statements run directly on it.
        """
        if callable(self._session_factory):
            async with self._session_factory() as session:
                yield session
        else:
            yield self._session_factory

"""In-memory live data coverage interval maintenance (commit-coupled)."""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone

from .batch_writer import _INSTRUMENT_COLUMNS, _TS_COLUMNS

logger = logging.getLogger(__name__)

_SPLIT_GAP_SECONDS = 120.0
_UPDATE_INTERVAL_SECONDS = 30.0

# Cap on the exception string kept in ingest_loss_events.details (#162). A
# driver error stringifies the failed statement and every bound parameter, so
# an uncapped message would write the lost batch back into the row that
# records losing it, on the one path that runs only when the database is
# already in trouble. The head identifies the failure; the rest is a copy.
_LOSS_ERROR_MAX_CHARS = 500

# BatchWriter table_key -> coverage data_type. Only these tables advance
# coverage; a commit/loss on any other table is ignored by the tracker.
_TABLE_KEY_TO_DATA_TYPE = {
    "trades": "trade",
    "bbo_quotes": "bbo",
    "mbp_snapshots": "mbp",
    "options_trades": "options_trade",
    "minute_bars": "minute_bar",
}


@dataclass
class _Interval:
    data_type: str
    instrument: str
    source: str
    start_ts: datetime
    last_row_ts: datetime  # advanced by record() — drives OPEN/SPLIT decisions
    committed_end_ts: datetime | None  # advanced only by on_commit; None until first commit
    last_push_ts: datetime | None  # committed ts at the last enqueued upsert (throttle)


class CoverageTracker:
    """Track coverage intervals; persist end_ts only for committed writes.

    Intervals open/split on accepted row arrival, but their persisted extent
    (``end_ts``) advances solely from BatchWriter commit notifications, so the
    ledger can never claim coverage for data that was never durably written.
    """

    def __init__(self, batch_writer) -> None:
        self._batch_writer = batch_writer
        self._current: dict[tuple[str, str], _Interval] = {}
        # Closed-but-not-yet-fully-committed intervals per key. A split or an
        # overflow closes the open interval while its accepted rows are still
        # queued; their later commit must still land on the correct interval, so
        # the interval is retained here (ordered by start_ts) until its rows
        # commit or are declared lost.
        self._closed: dict[tuple[str, str], list[_Interval]] = {}
        # Subscribe as the BatchWriter commit/loss callbacks.
        batch_writer.on_commit = self.on_commit
        batch_writer.on_loss = self.on_loss

    def record(self, data_type: str, instrument: str, row_ts: datetime) -> None:
        """Handle OPEN/SPLIT for an ACCEPTED row. Enqueues no DB row itself."""
        if row_ts.tzinfo is None:
            row_ts = row_ts.replace(tzinfo=timezone.utc)
        key = (data_type, instrument)
        interval = self._current.get(key)

        if (
            interval is None
            or (row_ts - interval.last_row_ts).total_seconds() > _SPLIT_GAP_SECONDS
        ):
            if interval is not None:
                # The old interval's rows may still be queued (not yet committed):
                # retain it as closed-pending so their commit still advances it,
                # and persist whatever has committed so far.
                self._maybe_push(interval)
                self._closed.setdefault(key, []).append(interval)
            self._current[key] = _Interval(
                data_type=data_type,
                instrument=instrument,
                source="live",
                start_ts=row_ts,
                last_row_ts=row_ts,
                committed_end_ts=None,
                last_push_ts=None,
            )
            return

        if row_ts > interval.last_row_ts:
            interval.last_row_ts = row_ts

    def on_commit(
        self,
        table_key: str,
        instrument: str,
        min_ts: datetime,
        max_ts: datetime,
        count: int,
    ) -> None:
        """Advance committed coverage, routing the range to its owning interval(s).

        A single committed batch can span several intervals of one key (a stall
        replay flushes rows across a >120s gap in one go), and rows accepted
        before an overflow/split commit after their interval has closed. The
        committed ``[min_ts, max_ts]`` window is therefore matched against every
        candidate interval by boundary — never applied blindly to the current
        one — capped at each interval's own last accepted row.
        """
        data_type = _TABLE_KEY_TO_DATA_TYPE.get(table_key)
        if data_type is None:
            return
        key = (data_type, instrument)
        if min_ts.tzinfo is None:
            min_ts = min_ts.replace(tzinfo=timezone.utc)
        if max_ts.tzinfo is None:
            max_ts = max_ts.replace(tzinfo=timezone.utc)

        # Closed intervals own only rows up to their last accepted row, so an
        # over-reaching batch max is capped to that boundary (the remainder
        # belongs to a later interval). The open interval trusts max_ts: every
        # committed row was recorded first, so max_ts never exceeds its extent.
        candidates = [(closed, True) for closed in self._closed.get(key, ())]
        current = self._current.get(key)
        if current is not None:
            candidates.append((current, False))
        for interval, is_closed in candidates:
            if is_closed:
                reach = min(max_ts, interval.last_row_ts)
                # A closed interval owns a bounded row range: skip a window that
                # falls entirely outside [start_ts, last_row_ts] (it belongs to a
                # neighbouring interval).
                if reach < interval.start_ts or min_ts > interval.last_row_ts:
                    continue
            else:
                reach = max_ts
                # The open interval trusts max_ts; only skip a stale window that
                # committed entirely before it began.
                if reach < interval.start_ts:
                    continue
            if interval.committed_end_ts is None or reach > interval.committed_end_ts:
                interval.committed_end_ts = reach
                if (
                    interval.last_push_ts is None
                    or (reach - interval.last_push_ts).total_seconds()
                    >= _UPDATE_INTERVAL_SECONDS
                ):
                    self._push(interval)

        self._evict_finished(key)

    def _evict_finished(self, key: tuple[str, str]) -> None:
        """Persist + drop closed intervals whose accepted rows have all committed."""
        remaining: list[_Interval] = []
        for interval in self._closed.get(key, ()):
            if (
                interval.committed_end_ts is not None
                and interval.committed_end_ts >= interval.last_row_ts
            ):
                self._maybe_push(interval)
            else:
                remaining.append(interval)
        if remaining:
            self._closed[key] = remaining
        else:
            self._closed.pop(key, None)

    def on_loss(
        self,
        table_key: str,
        rows: list[dict],
        *,
        kind: str,
        cause: BaseException | None = None,
    ) -> None:
        """Force-close the affected intervals + record durable ingest-loss events.

        Losses are instrument-scoped: lost rows are grouped by the table's
        instrument column so only the matching (data_type, instrument) intervals
        force-close and each emitted loss event names the instrument taken from
        its own lost rows. Non-coverage tables (no data_type / instrument column)
        record a single generic loss event with no interval to close.

        ``cause`` is the exception that lost the batch, recorded into the event
        so a reader can tell a connection that went away from a batch that is
        genuinely bad (#162). It is absent on the overflow path, which drops a
        row against a full queue with no exception involved, and that absence
        is what keeps an overflow from reading as a database error.
        """
        if table_key == "ingest_loss_events":
            # Never recurse on a lost loss-event row. The loss is still counted
            # into ingest_loss_rows by the writer (so the CRITICAL monitoring rule
            # fires); log at CRITICAL so it is unmistakable in the logs too.
            logger.critical(
                "coverage.ingest_loss_events_overflow rows=%d — a data-loss event "
                "could not be persisted (counted in ingest_loss_rows for alerting)",
                len(rows),
            )
            return

        data_type = _TABLE_KEY_TO_DATA_TYPE.get(table_key)
        instrument_column = _INSTRUMENT_COLUMNS.get(table_key)
        ts_column = _TS_COLUMNS.get(table_key)

        if data_type is None or instrument_column is None:
            self._emit_loss_event(
                table_key, data_type or table_key, None, kind, rows, ts_column, cause
            )
            return

        grouped: dict[str, list[dict]] = {}
        for row in rows:
            instrument = row.get(instrument_column) or "*"
            grouped.setdefault(instrument, []).append(row)
        for instrument, lost_rows in grouped.items():
            key = (data_type, instrument)
            interval = self._current.pop(key, None)
            if interval is not None:
                # Force-close at the last COMMITTED ts (never the lost rows' ts).
                self._push(interval)
            if kind == "overflow":
                # Overflow drops only the incoming row; the queued rows of the
                # closed interval still commit, so keep it pending so their
                # commit lands. A fresh accepted+committed row re-opens the key.
                if interval is not None:
                    self._closed.setdefault(key, []).append(interval)
            else:
                # A flush failure drained every queued row of the table, so no
                # further commit can reach the closed intervals: persist what
                # committed and drop them.
                for closed in self._closed.pop(key, ()):
                    self._maybe_push(closed)
            self._emit_loss_event(
                table_key, data_type, instrument, kind, lost_rows, ts_column, cause
            )

    def _emit_loss_event(
        self,
        table_key: str,
        data_type: str,
        instrument: str | None,
        kind: str,
        rows: list[dict],
        ts_column: str | None,
        cause: BaseException | None = None,
    ) -> None:
        first_ts: datetime | None = None
        last_ts: datetime | None = None
        if ts_column is not None:
            stamps = sorted(
                row[ts_column] for row in rows if row.get(ts_column) is not None
            )
            if stamps:
                first_ts, last_ts = stamps[0], stamps[-1]
        details: dict[str, object] = {"table_key": table_key}
        if cause is not None:
            details["error_type"] = type(cause).__name__
            details["error"] = str(cause)[:_LOSS_ERROR_MAX_CHARS]
        self._batch_writer.add(
            "ingest_loss_events",
            {
                "ts": datetime.now(timezone.utc),
                "data_type": data_type,
                "instrument": instrument,
                "kind": kind,
                "rows_lost": len(rows),
                "first_ts": first_ts,
                "last_ts": last_ts,
                "details": details,
            },
        )

    def flush_final(self) -> None:
        for interval in list(self._current.values()):
            self._maybe_push(interval)
        for intervals in list(self._closed.values()):
            for interval in intervals:
                self._maybe_push(interval)

    def _push(self, interval: _Interval) -> None:
        # Persist the interval's committed extent and mark it pushed. An interval
        # that never committed (no durable data) leaves no coverage row. Advance
        # last_push_ts ONLY when the upsert was actually accepted into the writer:
        # if the bounded queue drops it, leave last_push_ts so the next push (on
        # the next committed advance or flush_final) retries, rather than silently
        # under-reporting coverage for data that did commit.
        if interval.committed_end_ts is None:
            return
        if self._enqueue_upsert(interval):
            interval.last_push_ts = interval.committed_end_ts

    def _maybe_push(self, interval: _Interval) -> None:
        # Persist only an un-pushed advance (skips a redundant upsert when the
        # committed extent already reached the DB via a throttled on_commit push).
        if (
            interval.committed_end_ts is not None
            and interval.committed_end_ts != interval.last_push_ts
        ):
            self._push(interval)

    def _enqueue_upsert(self, interval: _Interval) -> bool:
        now = datetime.now(timezone.utc)
        return self._batch_writer.add(
            "data_coverage_update",
            {
                "data_type": interval.data_type,
                "instrument": interval.instrument,
                "start_ts": interval.start_ts,
                "end_ts": interval.committed_end_ts,
                "source": interval.source,
                "created_at": now,
                "updated_at": now,
            },
        )

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import msgpack

from booksmart.feeds.nats_feed import (
    _AGGRESSOR_BUY,
    _AGGRESSOR_SELL,
    _K_AGGRESSOR,
    _K_ASK_PRICE,
    _K_ASK_SIZE,
    _K_BID_PRICE,
    _K_BID_SIZE,
    _K_MBP_ASK_PRICES,
    _K_MBP_ASK_SIZES,
    _K_MBP_BID_PRICES,
    _K_MBP_BID_SIZES,
    _K_MBP_UPDATE_TYPE,
    _K_SSBOE,
    _K_SYMBOL,
    _K_TRADE_PRICE,
    _K_TRADE_SIZE,
    _K_TYPE,
    _K_USECS,
    _TICK_BBO,
    _TICK_MBP,
    _TICK_TRADE,
)
from booksmart.recorder import BatchWriter, CaptureRecorder, CoverageTracker
from booksmart.recorder.batch_writer import (
    _FLUSH_MAX_RETRIES,
    _FLUSH_RETRY_DELAYS_S,
)


class _FakeMsg:
    def __init__(self, subject: str, data: bytes):
        self.subject = subject
        self.data = data


class _FakeSession:
    def __init__(self, *, fail: bool = False):
        self.fail = fail
        self.executed: list[tuple[object, object]] = []

    async def execute(self, stmt, params=None):
        if self.fail:
            raise RuntimeError("boom")
        self.executed.append((stmt, params))


class _FakeSessionFactory:
    def __init__(self, *, fail: bool = False):
        self.session = _FakeSession(fail=fail)

    def __call__(self):
        return self

    async def __aenter__(self):
        return self.session

    async def __aexit__(self, exc_type, exc, tb):
        return False


class _FakeWriter:
    def __init__(self):
        self.rows: list[tuple[str, dict]] = []

    def add(self, table_key: str, row: dict) -> bool:
        self.rows.append((table_key, row))
        return True


class _ToggleWriter:
    """Fake writer whose ``add`` can be made to reject a table (queue-full stub).

    Records every ``add`` attempt (``attempts``) separately from the rows it
    actually accepted (``rows``) so a test can observe both that an upsert was
    attempted and whether it was durably enqueued.
    """

    def __init__(self):
        self.rows: list[tuple[str, dict]] = []
        self.attempts: list[tuple[str, dict]] = []
        self.reject_tables: set[str] = set()

    def add(self, table_key: str, row: dict) -> bool:
        self.attempts.append((table_key, row))
        if table_key in self.reject_tables:
            return False
        self.rows.append((table_key, row))
        return True


def _config(**overrides):
    data = {
        "recorder_flush_rows": 500,
        "recorder_flush_interval_ms": 1000,
        "recorder_queue_max_rows": 50_000,
        "recorder_mbp_sample_seconds": 1,
        "url": "nats://test:4222",
    }
    data.update(overrides)
    return SimpleNamespace(**data)


def _recorder(fake_writer: _FakeWriter, **overrides) -> CaptureRecorder:
    config = _config(**overrides)
    return CaptureRecorder(
        fake_writer,
        config.url,
        mbp_sample_seconds=config.recorder_mbp_sample_seconds,
        options_underlying=getattr(config, "options_underlying", "GC"),
    )


def _pack(tick: list) -> bytes:
    return msgpack.packb(tick, use_bin_type=True)


def _tick(size: int = 25) -> list:
    return [0] * size


async def _wait_for(predicate, timeout: float = 1.0) -> None:
    deadline = asyncio.get_running_loop().time() + timeout
    while asyncio.get_running_loop().time() < deadline:
        if predicate():
            return
        await asyncio.sleep(0.01)
    raise AssertionError("condition not reached")


async def test_batch_flush_on_row_count_threshold():
    factory = _FakeSessionFactory()
    writer = BatchWriter(
        factory,
        _config(recorder_flush_rows=2, recorder_flush_interval_ms=10_000),
    )
    task = asyncio.create_task(writer.run())
    try:
        await asyncio.sleep(0)
        writer.add("trades", _trade_row("a"))
        writer.add("trades", _trade_row("b"))
        await _wait_for(lambda: writer.rows_written == 2)
    finally:
        writer.stop()
        await task

    assert writer.rows_written == 2
    assert len(factory.session.executed) == 1


async def test_batch_flush_on_timer():
    factory = _FakeSessionFactory()
    writer = BatchWriter(
        factory,
        _config(recorder_flush_rows=99, recorder_flush_interval_ms=10),
    )
    task = asyncio.create_task(writer.run())
    try:
        await asyncio.sleep(0)
        writer.add("trades", _trade_row("timer"))
        await _wait_for(lambda: writer.rows_written == 1)
    finally:
        writer.stop()
        await task

    assert len(factory.session.executed) == 1


async def test_flush_ms_is_broken_out_per_table():
    """Which table owns a flush cycle, not merely how long the cycle took.

    ``flush_once`` writes the tables sequentially and awaits one transaction per
    table, so a cycle costs the SUM of all tables and every table shares one
    frontier: a slow table delays the others by exactly its own duration. The
    aggregate ``last_flush_ms`` cannot say which one that is, and the choice
    between the available remedies (flush concurrently, cap the per-table batch,
    make the ``bbo_quotes`` upsert cheaper) turns on precisely that share.
    Measured 2026-08-14 the recorder's stored-trade frontier ran 312.9 s behind
    real time inside RTH with ``bbo_quotes`` carrying 11.7 rows for every one of
    ``trades``, which is the reading this instrument exists to attribute.

    The write is stubbed rather than driven through SQL because the quantity
    under test is ``flush_once``'s attribution of time across tables, not what
    any one table writes.
    """
    writer = BatchWriter(_FakeSessionFactory(), _config())

    async def _slow_write(table_key: str, rows: list[dict]) -> None:
        await asyncio.sleep(0.05 if table_key == "bbo_quotes" else 0.001)

    writer._write_with_retry = _slow_write
    writer.add("trades", _trade_row("a"))
    writer.add("bbo_quotes", _trade_row("b"))
    await writer.flush_once()

    per_table = writer.last_flush_ms_by_table
    assert set(per_table) == {"trades", "bbo_quotes"}
    assert per_table["bbo_quotes"] > per_table["trades"]
    # Sequential by construction, so the parts cannot exceed the whole and the
    # share is a real share. This is the assertion that would break first if
    # flush_once ever started writing the tables concurrently.
    assert sum(per_table.values()) <= writer.last_flush_ms
    assert per_table["bbo_quotes"] / writer.last_flush_ms > 0.5


async def test_flush_ms_by_table_forgets_a_table_that_stops_writing():
    """The breakout reports the LAST cycle, not a running union of all cycles.

    A stale entry would read as a table still costing time in a cycle it took no
    part in, which inverts the share this instrument is for.
    """
    writer = BatchWriter(_FakeSessionFactory(), _config())

    writer.add("trades", _trade_row("a"))
    writer.add("bbo_quotes", _trade_row("b"))
    await writer.flush_once()
    assert set(writer.last_flush_ms_by_table) == {"trades", "bbo_quotes"}

    writer.add("trades", _trade_row("c"))
    await writer.flush_once()
    assert set(writer.last_flush_ms_by_table) == {"trades"}


def test_drop_on_overflow_increments_counter_and_does_not_block():
    writer = BatchWriter(
        _FakeSessionFactory(),
        _config(recorder_queue_max_rows=1),
    )

    writer.add("trades", _trade_row("first"))
    writer.add("trades", _trade_row("second"))

    assert writer.rows_dropped == 1
    assert writer.queue_depths["trades"] == 1


def test_add_returns_bool_and_invokes_on_loss_on_overflow():
    losses: list[tuple[str, int, str]] = []
    writer = BatchWriter(
        _FakeSessionFactory(),
        _config(recorder_queue_max_rows=1),
        on_loss=lambda tk, rows, *, kind, cause=None: losses.append(
            (tk, len(rows), kind)
        ),
    )

    assert writer.add("trades", _trade_row("first")) is True
    assert writer.add("trades", _trade_row("second")) is False
    assert losses == [("trades", 1, "overflow")]


def test_add_threadsafe_enqueues_and_reports_overflow():
    writer = BatchWriter(
        _FakeSessionFactory(),
        _config(recorder_queue_max_rows=1),
    )

    assert writer.add_threadsafe("trades", _trade_row("a")) is True
    assert writer.queue_depths["trades"] == 1
    assert writer.add_threadsafe("trades", _trade_row("b")) is False
    assert writer.rows_dropped == 1


async def test_flush_notifies_on_commit_with_batch_ts_range():
    commits: list[tuple] = []
    factory = _FakeSessionFactory()
    writer = BatchWriter(
        factory,
        _config(recorder_flush_rows=2, recorder_flush_interval_ms=10_000),
        on_commit=lambda tk, instr, mn, mx, cnt: commits.append(
            (tk, instr, mn, mx, cnt)
        ),
    )
    t0 = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)
    first = _trade_row("a")
    first["ts"] = t0
    second = _trade_row("b")
    second["ts"] = t0 + timedelta(seconds=5)

    task = asyncio.create_task(writer.run())
    try:
        await asyncio.sleep(0)
        writer.add("trades", first)
        writer.add("trades", second)
        await _wait_for(lambda: len(commits) == 1)
    finally:
        writer.stop()
        await task

    assert commits[0] == ("trades", "GCM6", t0, t0 + timedelta(seconds=5), 2)


async def test_flush_commit_groups_by_instrument():
    commits: list[tuple] = []
    factory = _FakeSessionFactory()
    writer = BatchWriter(
        factory,
        _config(recorder_flush_rows=3, recorder_flush_interval_ms=10_000),
        on_commit=lambda tk, instr, mn, mx, cnt: commits.append(
            (tk, instr, mn, mx, cnt)
        ),
    )
    t0 = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)
    front = _trade_row("a")
    front["ts"] = t0
    back = _trade_row("b")
    back["instrument"] = "GCQ6"
    back["ts"] = t0 + timedelta(seconds=90)
    front_late = _trade_row("c")
    front_late["ts"] = t0 + timedelta(seconds=5)

    task = asyncio.create_task(writer.run())
    try:
        await asyncio.sleep(0)
        writer.add("trades", front)
        writer.add("trades", back)
        writer.add("trades", front_late)
        await _wait_for(lambda: len(commits) == 2)
    finally:
        writer.stop()
        await task

    # A mixed-instrument batch reports one commit per instrument with its own
    # min/max â€” never a table-wide max that would over-extend the other.
    by_instrument = {c[1]: c for c in commits}
    assert by_instrument["GCM6"] == ("trades", "GCM6", t0, t0 + timedelta(seconds=5), 2)
    assert by_instrument["GCQ6"] == (
        "trades",
        "GCQ6",
        t0 + timedelta(seconds=90),
        t0 + timedelta(seconds=90),
        1,
    )


class _FlakySessionFactory:
    """Fails the first ``fail_times`` attempts, then succeeds.

    Models the failure actually measured in production for #156: the
    connection goes away for a moment and the next attempt works. Recorded
    losses cluster across two to five different tables inside the same second,
    which is the connection dropping rather than a batch of bad rows, and the
    lost windows contain zero surviving trades, so the batch went whole.

    ``attempts`` is counted so a test can prove the retry is BOUNDED. An
    unbounded retry against a database that is genuinely down would spin the
    flush loop forever, which is worse than the loss it replaces.
    """

    def __init__(self, *, fail_times: int):
        self._remaining = fail_times
        self.attempts = 0
        self.executed: list[object] = []
        self._failing = False

    def __call__(self):
        return self

    async def __aenter__(self):
        self.attempts += 1
        self._failing = self._remaining > 0
        if self._failing:
            self._remaining -= 1
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    async def execute(self, stmt, params=None):
        if self._failing:
            raise RuntimeError("connection went away")
        self.executed.append(stmt)


async def test_a_transient_flush_failure_is_retried_and_the_batch_survives():
    """#156 branch A: the measured failure is transient, so retry before losing.

    Before this, one failed statement destroyed the batch outright: ``_drain``
    empties the queue before any statement runs, and the except branch counted,
    logged and continued. Nothing else could repair it either. Backfill cannot,
    because ``_live_trades_present`` is a ``LIMIT 1`` over the whole backfill
    sub-range and every measured hole sits inside 383 to 12,013 surviving rows,
    so synthesis is skipped and coverage is withheld forever.
    """
    losses: list[tuple[str, int, str]] = []
    factory = _FlakySessionFactory(fail_times=1)
    writer = BatchWriter(
        factory,
        _config(recorder_flush_rows=1, recorder_flush_interval_ms=10),
        on_loss=lambda tk, rows, *, kind, cause=None: losses.append(
            (tk, len(rows), kind)
        ),
    )

    writer.add("trades", _trade_row("recovered"))
    await writer.flush_once()

    assert factory.attempts == 2, "the first attempt failed; it must be retried"
    assert writer.rows_written == 1, "the recovered row is written exactly once"
    assert losses == [], "a recovered batch is not a loss and must not alert"
    assert writer.write_errors == 0, "write_errors counts unrecovered failures"
    assert writer.flush_retries == 1, "the recovery is still visible"


async def test_a_persistent_flush_failure_still_loses_the_batch_exactly_once(caplog):
    """The retry is bounded, and exhausting it must land on today's behaviour.

    ``recorder.ingest_loss_rows`` is a CRITICAL alert at ``delta_gt 0`` with no
    sustain, and ``on_loss`` force-closes the coverage interval. Reporting the
    same loss once per attempt would multiply both.
    """
    losses: list[tuple[str, int, str]] = []
    factory = _FlakySessionFactory(fail_times=99)
    writer = BatchWriter(
        factory,
        _config(recorder_flush_rows=1, recorder_flush_interval_ms=10),
        on_loss=lambda tk, rows, *, kind, cause=None: losses.append(
            (tk, len(rows), kind)
        ),
    )

    writer.add("trades", _trade_row("doomed"))
    with caplog.at_level(logging.WARNING, logger="booksmart.recorder.batch_writer"):
        await writer.flush_once()

    assert factory.attempts == 1 + _FLUSH_MAX_RETRIES, "the retry must be bounded"
    assert losses == [("trades", 1, "flush_failure")], "reported once, not per attempt"
    assert writer.write_errors == 1, "one unrecovered batch is one error"
    assert writer.rows_written == 0

    # The exception the operator is SHOWN must be the database's, not one the
    # retry bookkeeping produced. Both abort the batch and both reach on_loss,
    # so every assertion above passes either way; only this one separates them.
    # An IndexError off the delay table would be logged with exc_info as the
    # cause of the loss and send the next incident the wrong way, which is the
    # same defect class as a log line describing behaviour the code lacks.
    failed = [r for r in caplog.records if "batch_write_failed" in r.getMessage()]
    assert len(failed) == 1, "one log line per lost batch, not one per attempt"
    assert failed[0].exc_info is not None
    raised = failed[0].exc_info[1]
    assert isinstance(raised, RuntimeError), f"logged cause was {raised!r}"
    assert "connection went away" in str(raised)


def test_the_retry_delay_table_covers_every_retry():
    """A drift between these two constants is an IndexError in production.

    ``_FLUSH_RETRY_DELAYS_S[attempt]`` is indexed by the attempt number, so
    raising the retry count without extending the table would raise from inside
    the error handler on the one path that only runs when the database is
    already failing, which is the worst place to find out.
    """
    assert len(_FLUSH_RETRY_DELAYS_S) == _FLUSH_MAX_RETRIES


async def test_the_retry_does_not_sleep_once_the_writer_is_stopping():
    """Shutdown must not be delayed by retrying a database that is down.

    ``run()`` awaits ``flush_once`` from both its ``CancelledError`` handler and
    its ``finally``, so a backoff sleep on that path delays every shutdown by
    the full retry budget for no benefit: a connection that just failed will not
    recover inside it. The attempts still happen, only the waiting is dropped.
    """
    factory = _FlakySessionFactory(fail_times=99)
    writer = BatchWriter(factory, _config())
    writer.stop()

    started = asyncio.get_running_loop().time()
    writer.add("trades", _trade_row("shutdown"))
    await writer.flush_once()
    elapsed = asyncio.get_running_loop().time() - started

    assert factory.attempts == 1 + _FLUSH_MAX_RETRIES
    assert elapsed < sum(_FLUSH_RETRY_DELAYS_S), "stopping must skip the backoff"


async def test_flush_failure_invokes_on_loss_with_flush_failure_kind():
    losses: list[tuple[str, int, str]] = []
    writer = BatchWriter(
        _FakeSessionFactory(fail=True),
        _config(recorder_flush_rows=1, recorder_flush_interval_ms=10),
        on_loss=lambda tk, rows, *, kind, cause=None: losses.append(
            (tk, len(rows), kind)
        ),
    )

    task = asyncio.create_task(writer.run())
    try:
        await asyncio.sleep(0)
        writer.add("trades", _trade_row("err"))
        await _wait_for(lambda: losses)
    finally:
        writer.stop()
        await task

    assert losses[0] == ("trades", 1, "flush_failure")


async def test_flush_failure_hands_the_database_exception_to_on_loss():
    """#162: the durable loss record has to be able to say WHY.

    ``ingest_loss_events`` proved a loss happened and carried the count, the
    table and the window, but not the exception, so on 2026-08-12 transience
    had to be inferred from 44 events touching two to five tables inside the
    same second. The writer is the only layer that still holds the exception,
    so if it does not hand it over here, nothing downstream can recover it.

    The identity matters as much as the presence, for the same reason the
    logged cause does: the retry's own bookkeeping raises from inside this
    path too, and naming it as the cause would send the next incident the
    wrong way.
    """
    causes: list[BaseException | None] = []
    factory = _FlakySessionFactory(fail_times=99)
    writer = BatchWriter(
        factory,
        _config(recorder_flush_rows=1, recorder_flush_interval_ms=10),
        on_loss=lambda tk, rows, *, kind, cause=None: causes.append(cause),
    )

    writer.add("trades", _trade_row("doomed"))
    await writer.flush_once()

    assert len(causes) == 1
    assert isinstance(causes[0], RuntimeError), f"got {causes[0]!r}"
    assert "connection went away" in str(causes[0])


def test_ingest_loss_rows_counts_lost_rows_not_events():
    writer = BatchWriter(_FakeSessionFactory(), _config())

    # A single loss event stands for many dropped data rows; the counter (and the
    # alert value derived from it) must reflect rows lost, not events enqueued.
    writer.add("ingest_loss_events", {"rows_lost": 500, "kind": "flush_failure"})
    writer.add("ingest_loss_events", {"rows_lost": 3, "kind": "overflow"})

    assert writer.ingest_loss_rows == 503


def test_dropped_loss_event_still_counts_rows_for_alerting():
    writer = BatchWriter(_FakeSessionFactory(), _config(recorder_queue_max_rows=1))

    # First loss-event row fills the (size-1) queue and is counted normally.
    assert writer.add("ingest_loss_events", {"rows_lost": 10, "kind": "flush_failure"}) is True
    assert writer.ingest_loss_rows == 10

    # The queue is full, so the next loss-event ROW is dropped â€” but the data loss
    # it records is real: its rows_lost must STILL count into ingest_loss_rows so
    # the CRITICAL monitoring rule fires even though the loss row could not persist.
    assert writer.add("ingest_loss_events", {"rows_lost": 7, "kind": "overflow"}) is False
    assert writer.rows_dropped == 1
    assert writer.ingest_loss_rows == 17


def test_dropped_non_loss_row_does_not_count_as_ingest_loss():
    writer = BatchWriter(_FakeSessionFactory(), _config(recorder_queue_max_rows=1))

    # A non-loss table overflow is a plain drop: it bumps rows_dropped but must
    # NOT touch ingest_loss_rows (only ingest_loss_events rows carry rows_lost).
    assert writer.add("trades", _trade_row("first")) is True
    assert writer.add("trades", _trade_row("second")) is False
    assert writer.rows_dropped == 1
    assert writer.ingest_loss_rows == 0


async def test_write_immediately_chunks_above_bind_param_cap():
    factory = _FakeSessionFactory()
    writer = BatchWriter(factory, _config())

    # trades has 8 columns; chunk = 30_000 // 8 = 3750 rows per statement.
    # 8000 rows -> ceil(8000 / 3750) == 3 statements, all within the 32767 cap.
    rows = [_trade_row(str(i)) for i in range(8000)]
    written = await writer.write_immediately("trades", rows)

    assert written == 8000
    assert writer.rows_written == 8000
    assert len(factory.session.executed) == 3


async def test_coverage_update_upserts_natural_key_rows():
    start = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)
    new_end = start + timedelta(minutes=30)
    factory = _FakeSessionFactory()
    writer = BatchWriter(factory, _config())

    # The commit-coupled path enqueues full natural-key rows (no client id). It
    # must emit a single Core INSERT ... ON CONFLICT â€” not an ORM bulk UPDATE by
    # primary key (the shape that broke the production write) which would pass a
    # list of executemany params.
    written = await writer.write_immediately(
        "data_coverage_update",
        [
            {
                "data_type": "minute_bar",
                "instrument": "GCQ6",
                "start_ts": start,
                "end_ts": new_end,
                "source": "live",
                "created_at": start,
                "updated_at": new_end,
            }
        ],
    )
    assert written == 1
    assert len(factory.session.executed) == 1
    _stmt, params = factory.session.executed[0]
    assert params is None


async def test_coverage_update_dedupes_same_natural_key_keeping_greatest_end():
    from sqlalchemy.dialects import postgresql

    factory = _FakeSessionFactory()
    writer = BatchWriter(factory, _config())
    start = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)

    def _cov(end: datetime) -> dict:
        return {
            "data_type": "trade",
            "instrument": "GCM6",
            "start_ts": start,
            "end_ts": end,
            "source": "live",
        }

    # Two rows with the SAME natural key in one batch would otherwise trip
    # "ON CONFLICT DO UPDATE cannot affect row a second time".
    await writer.write_immediately(
        "data_coverage_update",
        [_cov(start + timedelta(seconds=5)), _cov(start + timedelta(seconds=30))],
    )
    stmt, _params = factory.session.executed[0]
    bound = set(stmt.compile(dialect=postgresql.dialect()).params.values())
    assert (start + timedelta(seconds=30)) in bound  # greatest end kept
    assert (start + timedelta(seconds=5)) not in bound  # lesser end dropped


async def test_bbo_batch_dedupes_same_ts_instrument_keeping_last():
    from sqlalchemy.dialects import postgresql

    factory = _FakeSessionFactory()
    writer = BatchWriter(factory, _config())
    t0 = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)

    def _bbo(bid: float, ask: float) -> dict:
        return {
            "ts": t0,
            "instrument": "GCM6",
            "bid": bid,
            "ask": ask,
            "bid_size": 1,
            "ask_size": 1,
        }

    # Two quotes at the same (ts, instrument): the LAST must win the tie.
    await writer.write_immediately(
        "bbo_quotes", [_bbo(2400.0, 2401.0), _bbo(2402.0, 2403.0)]
    )
    stmt, _params = factory.session.executed[0]
    bound = set(stmt.compile(dialect=postgresql.dialect()).params.values())
    assert 2402.0 in bound and 2403.0 in bound
    assert 2400.0 not in bound


async def test_trade_context_is_tracked_per_instrument():
    fake_writer = _FakeWriter()
    recorder = _recorder(fake_writer)

    for symbol, price in (("GCM6", 2400.0), ("GCQ6", 2500.0)):
        tick = _tick()
        tick[_K_TYPE] = _TICK_TRADE
        tick[_K_SYMBOL] = symbol
        tick[_K_SSBOE] = 1_700_000_000
        tick[_K_TRADE_PRICE] = price
        tick[_K_TRADE_SIZE] = 1
        tick[_K_AGGRESSOR] = _AGGRESSOR_BUY
        await recorder._on_trade_message(
            _FakeMsg(f"rithmic.trade.{symbol}.COMEX", _pack(tick))
        )

    # Side-inference context is keyed per instrument, never global.
    assert recorder._last_trade_price == {"GCM6": 2400.0, "GCQ6": 2500.0}
    assert recorder._last_trade_side == {
        "GCM6": _AGGRESSOR_BUY,
        "GCQ6": _AGGRESSOR_BUY,
    }


async def test_trade_decode_maps_int_keys_and_infers_side():
    fake_writer = _FakeWriter()
    recorder = _recorder(fake_writer)

    first = _tick()
    first[_K_TYPE] = _TICK_TRADE
    first[_K_SYMBOL] = "GCM6"
    first[_K_SSBOE] = 1_700_000_000
    first[_K_TRADE_PRICE] = 2400.0
    first[_K_TRADE_SIZE] = 3
    first[_K_AGGRESSOR] = _AGGRESSOR_BUY
    await recorder._on_trade_message(_FakeMsg("rithmic.trade.GCM6.COMEX", _pack(first)))

    second = _tick()
    second[_K_TYPE] = _TICK_TRADE
    second[_K_SYMBOL] = "GCM6"
    second[_K_SSBOE] = 1_700_000_001
    second[_K_TRADE_PRICE] = 2399.9
    second[_K_TRADE_SIZE] = 5
    second[_K_AGGRESSOR] = 0
    await recorder._on_trade_message(_FakeMsg("rithmic.trade.GCM6.COMEX", _pack(second)))

    table_key, row = fake_writer.rows[-1]
    assert table_key == "trades"
    assert row["instrument"] == "GCM6"
    assert row["price"] == 2399.9
    assert row["volume"] == 5
    assert row["side"] == _AGGRESSOR_SELL
    assert row["aggressor_raw"] == 0
    assert row["source"] == "live"


async def test_mbp_one_per_second_latest_wins():
    fake_writer = _FakeWriter()
    recorder = _recorder(fake_writer)

    first = _tick()
    first[_K_TYPE] = _TICK_MBP
    first[_K_SYMBOL] = "GCM6"
    first[_K_SSBOE] = 1_700_000_000
    first[_K_USECS] = 100
    first[_K_MBP_BID_PRICES] = [2399.9]
    first[_K_MBP_BID_SIZES] = [1]
    first[_K_MBP_ASK_PRICES] = [2400.1]
    first[_K_MBP_ASK_SIZES] = [2]
    first[_K_MBP_UPDATE_TYPE] = 7

    second = list(first)
    second[_K_USECS] = 900_000
    second[_K_MBP_BID_SIZES] = [9]
    second[_K_MBP_ASK_SIZES] = [8]

    await recorder._on_mbp_message(_FakeMsg("rithmic.mbp.GCM6.COMEX", _pack(first)))
    await recorder._on_mbp_message(_FakeMsg("rithmic.mbp.GCM6.COMEX", _pack(second)))
    recorder.flush_pending_mbp()

    assert fake_writer.rows == [
        (
            "mbp_snapshots",
            {
                "ts": datetime.fromtimestamp(1_700_000_000.9, tz=timezone.utc),
                "instrument": "GCM6",
                "bids": [[2399.9, 9]],
                "asks": [[2400.1, 8]],
                "update_type": 7,
            },
        )
    ]


async def test_ragged_mbp_arrays_are_a_counted_drop_not_a_truncated_tape():
    """Unequal price/size arrays must not be recorded as a partial book.

    The MBP zip is ``strict=True``, so a bridge frame with a missing size raises
    instead of silently keeping only the levels that happen to have both. This is
    the handler that makes that safe: it counts the drop in ``decode_errors`` and
    logs it. Without strict, the frame below would have been written to the replay
    tape as a one-level book â€” a fabricated snapshot no later reader could detect.
    """
    fake_writer = _FakeWriter()
    recorder = _recorder(fake_writer)

    tick = _tick()
    tick[_K_TYPE] = _TICK_MBP
    tick[_K_SYMBOL] = "GCM6"
    tick[_K_SSBOE] = 1_700_000_000
    tick[_K_MBP_BID_PRICES] = [2399.9, 2399.8]
    tick[_K_MBP_BID_SIZES] = [1]  # bridge dropped the second size
    tick[_K_MBP_ASK_PRICES] = [2400.1]
    tick[_K_MBP_ASK_SIZES] = [2]
    tick[_K_MBP_UPDATE_TYPE] = 7

    await recorder._on_mbp_message(_FakeMsg("rithmic.mbp.GCM6.COMEX", _pack(tick)))
    recorder.flush_pending_mbp()

    assert recorder.decode_errors == 1
    assert fake_writer.rows == []


async def test_mbp_same_instrument_different_seconds_emits_each_second():
    fake_writer = _FakeWriter()
    recorder = _recorder(fake_writer)

    first = _tick()
    first[_K_TYPE] = _TICK_MBP
    first[_K_SYMBOL] = "GCM6"
    first[_K_SSBOE] = 1_700_000_000
    first[_K_MBP_BID_PRICES] = [2399.9]
    first[_K_MBP_BID_SIZES] = [1]
    first[_K_MBP_ASK_PRICES] = [2400.1]
    first[_K_MBP_ASK_SIZES] = [2]
    first[_K_MBP_UPDATE_TYPE] = 7

    second = list(first)
    second[_K_SSBOE] = 1_700_000_001
    second[_K_MBP_BID_SIZES] = [3]
    second[_K_MBP_ASK_SIZES] = [4]

    await recorder._on_mbp_message(_FakeMsg("rithmic.mbp.GCM6.COMEX", _pack(first)))
    await recorder._on_mbp_message(_FakeMsg("rithmic.mbp.GCM6.COMEX", _pack(second)))
    recorder.flush_pending_mbp()

    rows = [row for table_key, row in fake_writer.rows if table_key == "mbp_snapshots"]
    assert len(rows) == 2
    assert rows[0]["ts"] == datetime.fromtimestamp(1_700_000_000, tz=timezone.utc)
    assert rows[0]["bids"] == [[2399.9, 1]]
    assert rows[1]["ts"] == datetime.fromtimestamp(1_700_000_001, tz=timezone.utc)
    assert rows[1]["bids"] == [[2399.9, 3]]


def test_coverage_persists_only_after_commit():
    fake_writer = _FakeWriter()
    coverage = CoverageTracker(fake_writer)
    t0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)

    # Recording accepted rows opens/extends the in-memory interval but writes
    # nothing: coverage is coupled to committed writes only.
    coverage.record("trade", "GCM6", t0)
    coverage.record("trade", "GCM6", t0 + timedelta(seconds=30))
    assert fake_writer.rows == []

    # A commit advances end_ts to the committed max and enqueues the natural-key
    # upsert (no client-assigned id).
    coverage.on_commit("trades", "GCM6", t0, t0 + timedelta(seconds=30), 2)
    upserts = [row for key, row in fake_writer.rows if key == "data_coverage_update"]
    assert len(upserts) == 1
    assert upserts[0]["start_ts"] == t0
    assert upserts[0]["end_ts"] == t0 + timedelta(seconds=30)
    assert upserts[0]["source"] == "live"
    assert "id" not in upserts[0]


def test_coverage_retries_push_when_upsert_dropped():
    # The writer's coverage queue is full, so the upsert is dropped on the first
    # push. last_push_ts must NOT advance on a dropped upsert, so a later commit
    # re-attempts (retries) the push rather than silently under-reporting coverage.
    writer = _ToggleWriter()
    writer.reject_tables.add("data_coverage_update")
    coverage = CoverageTracker(writer)
    t0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)

    coverage.record("trade", "GCM6", t0)
    coverage.on_commit("trades", "GCM6", t0, t0, 1)

    # The upsert was attempted but the full queue dropped it (nothing durable yet).
    attempts = [row for key, row in writer.attempts if key == "data_coverage_update"]
    accepted = [row for key, row in writer.rows if key == "data_coverage_update"]
    assert len(attempts) == 1
    assert accepted == []

    # The queue drains. A later commit advances the committed extent by only 5s â€”
    # well under the 30s throttle â€” so the ONLY reason a push fires now is that the
    # dropped push never advanced last_push_ts. The retry lands the true extent.
    writer.reject_tables.discard("data_coverage_update")
    coverage.on_commit(
        "trades", "GCM6", t0 + timedelta(seconds=5), t0 + timedelta(seconds=5), 1
    )

    retried = [row for key, row in writer.rows if key == "data_coverage_update"]
    assert len(retried) == 1
    assert retried[-1]["start_ts"] == t0
    assert retried[-1]["end_ts"] == t0 + timedelta(seconds=5)


def test_coverage_splits_interval_on_row_gap():
    fake_writer = _FakeWriter()
    coverage = CoverageTracker(fake_writer)
    t0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)

    coverage.record("trade", "GCM6", t0)
    coverage.on_commit("trades", "GCM6", t0, t0, 1)
    # A >120s gap in row arrival closes the first interval and opens a second.
    coverage.record("trade", "GCM6", t0 + timedelta(seconds=241))
    coverage.on_commit(
        "trades", "GCM6", t0 + timedelta(seconds=241), t0 + timedelta(seconds=241), 1
    )

    upserts = [row for key, row in fake_writer.rows if key == "data_coverage_update"]
    starts = sorted({row["start_ts"] for row in upserts})
    assert starts == [t0, t0 + timedelta(seconds=241)]


def test_coverage_only_advances_on_commit_not_on_record():
    fake_writer = _FakeWriter()
    coverage = CoverageTracker(fake_writer)
    t0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)

    coverage.record("trade", "GCM6", t0)
    # Later rows arrive but only an earlier ts has committed: end_ts must reflect
    # the committed max, never the (uncommitted) latest row ts.
    coverage.record("trade", "GCM6", t0 + timedelta(seconds=45))
    coverage.on_commit("trades", "GCM6", t0, t0 + timedelta(seconds=20), 1)

    upserts = [row for key, row in fake_writer.rows if key == "data_coverage_update"]
    assert len(upserts) == 1
    assert upserts[0]["end_ts"] == t0 + timedelta(seconds=20)


def test_coverage_force_close_and_loss_event_on_on_loss():
    fake_writer = _FakeWriter()
    coverage = CoverageTracker(fake_writer)
    t0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)

    coverage.record("trade", "GCM6", t0)
    coverage.on_commit("trades", "GCM6", t0, t0, 1)
    fake_writer.rows.clear()

    lost = [
        {"ts": t0 + timedelta(seconds=5), "instrument": "GCM6"},
        {"ts": t0 + timedelta(seconds=6), "instrument": "GCM6"},
    ]
    coverage.on_loss("trades", lost, kind="overflow")

    loss_rows = [row for key, row in fake_writer.rows if key == "ingest_loss_events"]
    assert len(loss_rows) == 1
    loss = loss_rows[0]
    assert loss["data_type"] == "trade"
    assert loss["instrument"] == "GCM6"
    assert loss["kind"] == "overflow"
    assert loss["rows_lost"] == 2
    assert loss["first_ts"] == t0 + timedelta(seconds=5)
    assert loss["last_ts"] == t0 + timedelta(seconds=6)

    # Force-closed at the last COMMITTED ts (t0), never at the lost rows' ts.
    closes = [row for key, row in fake_writer.rows if key == "data_coverage_update"]
    assert closes and closes[-1]["end_ts"] == t0

    # A fresh accepted+committed row re-opens the interval.
    fake_writer.rows.clear()
    coverage.record("trade", "GCM6", t0 + timedelta(seconds=300))
    coverage.on_commit(
        "trades",
        "GCM6",
        t0 + timedelta(seconds=300),
        t0 + timedelta(seconds=300),
        1,
    )
    reopened = [row for key, row in fake_writer.rows if key == "data_coverage_update"]
    assert reopened and reopened[-1]["start_ts"] == t0 + timedelta(seconds=300)


def test_loss_event_details_carry_the_exception_type_and_message():
    """#162: ``details`` was ``{"table_key": ...}`` and nothing else.

    The type is the field a retry policy is tuned on, because it separates
    "the connection went away" from "this batch is genuinely bad" without
    parsing prose. The message is kept alongside it because the type alone
    does not distinguish two different operational errors.
    """
    fake_writer = _FakeWriter()
    coverage = CoverageTracker(fake_writer)
    t0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)

    coverage.record("trade", "GCM6", t0)
    coverage.on_commit("trades", "GCM6", t0, t0, 1)
    fake_writer.rows.clear()

    coverage.on_loss(
        "trades",
        [{"ts": t0 + timedelta(seconds=5), "instrument": "GCM6"}],
        kind="flush_failure",
        cause=RuntimeError("connection went away"),
    )

    loss = [row for key, row in fake_writer.rows if key == "ingest_loss_events"][0]
    assert loss["details"]["table_key"] == "trades"
    assert loss["details"]["error_type"] == "RuntimeError"
    assert loss["details"]["error"] == "connection went away"


def test_loss_event_details_omit_the_error_keys_when_there_is_no_cause():
    """The positive control, built the way the real producer calls it.

    ``batch_writer.py`` reports an overflow with no exception at all, so a
    reader filtering on ``error_type`` must see a genuine absence rather than
    a null or an empty string that reads as an unclassified failure. This is
    also what stops the widening from turning every overflow into a row that
    looks like a database error.
    """
    fake_writer = _FakeWriter()
    coverage = CoverageTracker(fake_writer)
    t0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)

    coverage.record("trade", "GCM6", t0)
    coverage.on_commit("trades", "GCM6", t0, t0, 1)
    fake_writer.rows.clear()

    coverage.on_loss(
        "trades", [{"ts": t0 + timedelta(seconds=5), "instrument": "GCM6"}], kind="overflow"
    )

    loss = [row for key, row in fake_writer.rows if key == "ingest_loss_events"][0]
    assert loss["details"] == {"table_key": "trades"}


def test_loss_event_details_bound_the_error_string():
    """An unbounded message would put the lost rows back into the record.

    A driver error stringifies the failed statement and its bound parameters,
    so a 500-row batch produces a message far larger than the loss row that
    carries it, on the one path that only runs when the database is already
    in trouble. The head is what identifies the failure; the parameter dump
    is a copy of data the event already counts.
    """
    fake_writer = _FakeWriter()
    coverage = CoverageTracker(fake_writer)
    t0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)

    coverage.record("trade", "GCM6", t0)
    coverage.on_commit("trades", "GCM6", t0, t0, 1)
    fake_writer.rows.clear()

    huge = "deadlock detected [SQL: INSERT INTO trades ...] " + ("x" * 5000)
    coverage.on_loss(
        "trades",
        [{"ts": t0 + timedelta(seconds=5), "instrument": "GCM6"}],
        kind="flush_failure",
        cause=RuntimeError(huge),
    )

    loss = [row for key, row in fake_writer.rows if key == "ingest_loss_events"][0]
    recorded = loss["details"]["error"]
    assert len(recorded) < 1000, f"error string was {len(recorded)} chars"
    assert recorded.startswith("deadlock detected"), "the identifying head is kept"


def test_coverage_commit_is_instrument_scoped():
    fake_writer = _FakeWriter()
    coverage = CoverageTracker(fake_writer)
    t0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)

    # Two contracts have open intervals during a roll.
    coverage.record("trade", "GCM6", t0)
    coverage.record("trade", "GCQ6", t0)

    # A commit for GCM6 only must not advance the GCQ6 interval.
    coverage.on_commit("trades", "GCM6", t0, t0 + timedelta(seconds=30), 1)

    upserts = [row for key, row in fake_writer.rows if key == "data_coverage_update"]
    assert len(upserts) == 1
    assert upserts[0]["instrument"] == "GCM6"
    assert upserts[0]["end_ts"] == t0 + timedelta(seconds=30)


def test_coverage_loss_is_instrument_scoped():
    fake_writer = _FakeWriter()
    coverage = CoverageTracker(fake_writer)
    t0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)

    coverage.record("trade", "GCM6", t0)
    coverage.on_commit("trades", "GCM6", t0, t0, 1)
    coverage.record("trade", "GCQ6", t0)
    coverage.on_commit("trades", "GCQ6", t0, t0, 1)
    fake_writer.rows.clear()

    # A loss of GCM6 rows force-closes ONLY GCM6 and names GCM6 in the event.
    coverage.on_loss(
        "trades", [{"ts": t0 + timedelta(seconds=5), "instrument": "GCM6"}], kind="overflow"
    )

    loss_rows = [row for key, row in fake_writer.rows if key == "ingest_loss_events"]
    assert len(loss_rows) == 1
    assert loss_rows[0]["instrument"] == "GCM6"

    # GCQ6 stays open: a later GCQ6 commit still advances its interval.
    fake_writer.rows.clear()
    coverage.on_commit("trades", "GCQ6", t0 + timedelta(seconds=60), t0 + timedelta(seconds=60), 1)
    upserts = [row for key, row in fake_writer.rows if key == "data_coverage_update"]
    assert upserts and upserts[-1]["instrument"] == "GCQ6"
    assert upserts[-1]["end_ts"] == t0 + timedelta(seconds=60)


def test_coverage_overflow_keeps_pending_interval_until_queued_rows_commit():
    fake_writer = _FakeWriter()
    coverage = CoverageTracker(fake_writer)
    t0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)

    # Two rows accepted; only the first has committed when an overflow drops an
    # incoming row and force-closes the interval. The second row is still queued.
    coverage.record("trade", "GCM6", t0)
    coverage.record("trade", "GCM6", t0 + timedelta(seconds=30))
    coverage.on_commit("trades", "GCM6", t0, t0, 1)
    coverage.on_loss(
        "trades",
        [{"ts": t0 + timedelta(seconds=45), "instrument": "GCM6"}],
        kind="overflow",
    )
    fake_writer.rows.clear()

    # The still-queued row now commits: its coverage must land on the closed
    # interval (durably-written rows), not be dropped because the interval was
    # already force-closed by the overflow.
    coverage.on_commit(
        "trades", "GCM6", t0 + timedelta(seconds=30), t0 + timedelta(seconds=30), 1
    )

    upserts = [row for key, row in fake_writer.rows if key == "data_coverage_update"]
    assert upserts
    assert upserts[-1]["start_ts"] == t0
    assert upserts[-1]["end_ts"] == t0 + timedelta(seconds=30)


def test_coverage_commit_spanning_a_split_persists_both_intervals():
    fake_writer = _FakeWriter()
    coverage = CoverageTracker(fake_writer)
    t0 = datetime(2026, 6, 14, 12, 0, tzinfo=timezone.utc)

    # A replay burst records rows across a >120s gap before either committed, so
    # record() splits into two intervals while both sets of rows are still queued.
    coverage.record("trade", "GCM6", t0)
    coverage.record("trade", "GCM6", t0 + timedelta(seconds=200))

    # One flush commits the whole burst: the batch min/max spans both intervals.
    coverage.on_commit("trades", "GCM6", t0, t0 + timedelta(seconds=200), 2)

    upserts = [row for key, row in fake_writer.rows if key == "data_coverage_update"]
    ends_by_start = {row["start_ts"]: row["end_ts"] for row in upserts}
    # The earlier interval is not swallowed by the later interval's max_ts: each
    # committed interval persists its own extent.
    assert ends_by_start[t0] == t0
    assert ends_by_start[t0 + timedelta(seconds=200)] == t0 + timedelta(seconds=200)


async def test_db_error_in_flush_is_swallowed_and_counted():
    writer = BatchWriter(
        _FakeSessionFactory(fail=True),
        _config(recorder_flush_rows=1, recorder_flush_interval_ms=10),
    )
    task = asyncio.create_task(writer.run())
    try:
        await asyncio.sleep(0)
        writer.add("trades", _trade_row("err"))
        await _wait_for(lambda: writer.write_errors == 1)
        assert not task.done()
    finally:
        writer.stop()
        await task

    assert writer.rows_written == 0
    assert writer.queue_depths["trades"] == 0


async def test_bbo_decode_updates_context_for_trade_inference():
    fake_writer = _FakeWriter()
    recorder = _recorder(fake_writer)

    bbo = _tick()
    bbo[_K_TYPE] = _TICK_BBO
    bbo[_K_SYMBOL] = "GCM6"
    bbo[_K_SSBOE] = 1_700_000_000
    bbo[_K_BID_PRICE] = 2399.0
    bbo[_K_BID_SIZE] = 10
    bbo[_K_ASK_PRICE] = 2401.0
    bbo[_K_ASK_SIZE] = 12
    await recorder._on_bbo_message(_FakeMsg("rithmic.bbo.GCM6.COMEX", _pack(bbo)))

    trade = _tick()
    trade[_K_TYPE] = _TICK_TRADE
    trade[_K_SYMBOL] = "GCM6"
    trade[_K_SSBOE] = 1_700_000_001
    trade[_K_TRADE_PRICE] = 2400.8
    trade[_K_TRADE_SIZE] = 2
    trade[_K_AGGRESSOR] = 0
    await recorder._on_trade_message(_FakeMsg("rithmic.trade.GCM6.COMEX", _pack(trade)))

    assert fake_writer.rows[-1][1]["side"] == _AGGRESSOR_BUY


def _bbo_msg(at_us, bid, bid_size, *, ask=2401.0, ask_size=12, symbol="GCM6"):
    tick = _tick()
    tick[_K_TYPE] = _TICK_BBO
    tick[_K_SYMBOL] = symbol
    tick[_K_SSBOE] = 1_700_000_000 + at_us // 1_000_000
    tick[_K_USECS] = at_us % 1_000_000
    tick[_K_BID_PRICE] = bid
    tick[_K_BID_SIZE] = bid_size
    tick[_K_ASK_PRICE] = ask
    tick[_K_ASK_SIZE] = ask_size
    return _FakeMsg(f"rithmic.bbo.{symbol}.COMEX", _pack(tick))


def _bbo_written(writer) -> list[tuple[str, float, int, int]]:
    return [
        (row["instrument"], row["bid"], row["bid_size"], row["ask_size"])
        for table_key, row in writer.rows
        if table_key == "bbo_quotes"
    ]


async def test_bbo_sampling_off_writes_every_row():
    writer = _FakeWriter()
    recorder = _recorder(writer)

    await recorder._on_bbo_message(_bbo_msg(100_000, 2399.0, 10))
    await recorder._on_bbo_message(_bbo_msg(400_000, 2399.0, 11))
    await recorder._on_bbo_message(_bbo_msg(800_000, 2399.0, 13))

    assert _bbo_written(writer) == [
        ("GCM6", 2399.0, 10, 12),
        ("GCM6", 2399.0, 11, 12),
        ("GCM6", 2399.0, 13, 12),
    ], f"sampling off must write every row; wrote {_bbo_written(writer)}"


async def test_bbo_sampling_keeps_the_last_size_only_row_of_each_second():
    writer = _FakeWriter()
    recorder = CaptureRecorder(writer, "nats://test:4222", bbo_size_sample_ms=1000)

    await recorder._on_bbo_message(_bbo_msg(100_000, 2399.0, 10))
    await recorder._on_bbo_message(_bbo_msg(400_000, 2399.0, 11))
    await recorder._on_bbo_message(_bbo_msg(800_000, 2399.0, 13))
    await recorder.disconnect()

    assert _bbo_written(writer) == [
        ("GCM6", 2399.0, 10, 12),
        ("GCM6", 2399.0, 13, 12),
    ], f"size-only rows in one second should collapse to the last; wrote {_bbo_written(writer)}"


async def test_bbo_price_change_is_written_at_once_and_drops_the_pending_size_row():
    writer = _FakeWriter()
    recorder = CaptureRecorder(writer, "nats://test:4222", bbo_size_sample_ms=1000)

    await recorder._on_bbo_message(_bbo_msg(100_000, 2399.0, 10))
    await recorder._on_bbo_message(_bbo_msg(300_000, 2399.0, 14))
    await recorder._on_bbo_message(_bbo_msg(600_000, 2399.1, 15))

    assert _bbo_written(writer) == [
        ("GCM6", 2399.0, 10, 12),
        ("GCM6", 2399.1, 15, 12),
    ], f"a price change should write at once; wrote {_bbo_written(writer)}"

    await recorder.disconnect()

    assert _bbo_written(writer) == [
        ("GCM6", 2399.0, 10, 12),
        ("GCM6", 2399.1, 15, 12),
    ], f"disconnect must not resurrect a dropped size row; wrote {_bbo_written(writer)}"


async def test_bbo_pending_size_row_is_written_when_its_bucket_ends():
    writer = _FakeWriter()
    recorder = CaptureRecorder(writer, "nats://test:4222", bbo_size_sample_ms=1000)

    await recorder._on_bbo_message(_bbo_msg(100_000, 2399.0, 10))
    await recorder._on_bbo_message(_bbo_msg(999_999, 2399.0, 16))
    await recorder._on_bbo_message(_bbo_msg(1_000_000, 2399.0, 17))

    assert _bbo_written(writer) == [
        ("GCM6", 2399.0, 10, 12),
        ("GCM6", 2399.0, 16, 12),
    ], f"a size-only row should be written when its bucket ends; wrote {_bbo_written(writer)}"


async def test_bbo_sampling_is_per_instrument():
    writer = _FakeWriter()
    recorder = CaptureRecorder(writer, "nats://test:4222", bbo_size_sample_ms=1000)

    await recorder._on_bbo_message(_bbo_msg(100_000, 2399.0, 10))
    await recorder._on_bbo_message(_bbo_msg(150_000, 2410.0, 20, ask=2411.0, symbol="GCQ6"))
    await recorder._on_bbo_message(_bbo_msg(300_000, 2399.0, 11))
    await recorder._on_bbo_message(_bbo_msg(350_000, 2410.0, 21, ask=2411.0, symbol="GCQ6"))

    assert sorted(_bbo_written(writer)) == [
        ("GCM6", 2399.0, 10, 12),
        ("GCQ6", 2410.0, 20, 12),
    ], f"one instrument's pending row must not ride another's bucket; wrote {_bbo_written(writer)}"

    await recorder.disconnect()

    assert sorted(_bbo_written(writer)) == [
        ("GCM6", 2399.0, 10, 12),
        ("GCM6", 2399.0, 11, 12),
        ("GCQ6", 2410.0, 20, 12),
        ("GCQ6", 2410.0, 21, 12),
    ], f"each instrument's pending row should be written on disconnect; wrote {_bbo_written(writer)}"


async def test_bbo_one_sided_quote_compares_against_the_previous_row():
    writer = _FakeWriter()
    recorder = CaptureRecorder(writer, "nats://test:4222", bbo_size_sample_ms=1000)

    await recorder._on_bbo_message(_bbo_msg(100_000, 2399.0, 10))
    await recorder._on_bbo_message(_bbo_msg(200_000, 0.0, 0, ask_size=13))
    await recorder._on_bbo_message(_bbo_msg(300_000, 0.0, 0, ask_size=18))

    assert _bbo_written(writer) == [
        ("GCM6", 2399.0, 10, 12),
        ("GCM6", 0.0, 0, 13),
    ], f"a one-sided quote must compare against the previous row; wrote {_bbo_written(writer)}"


def test_bbo_sample_setting_binds_its_env_name_and_defaults_off(monkeypatch, tmp_path):
    from booksmart.config import Settings

    monkeypatch.chdir(tmp_path)  # keep the repo's own .env out of it
    monkeypatch.delenv("RECORDER_BBO_SIZE_SAMPLE_MS", raising=False)

    assert Settings().recorder_bbo_size_sample_ms == 0, "the setting must default off"

    monkeypatch.setenv("RECORDER_BBO_SIZE_SAMPLE_MS", "1000")

    assert Settings().recorder_bbo_size_sample_ms == 1000, "the env name must bind the field"


def _trade_row(trade_id: str) -> dict:
    return {
        "ts": datetime.now(timezone.utc),
        "instrument": "GCM6",
        "price": 2400.0,
        "volume": 1,
        "side": 1,
        "aggressor_raw": 1,
        "trade_id": trade_id,
        "source": "live",
    }


class _FakeNatsClient:
    is_connected = True

    def __init__(self) -> None:
        self.subscribed: list[str] = []

    async def subscribe(self, subject, cb=None, **kwargs):
        self.subscribed.append(subject)
        return SimpleNamespace()


async def test_mbp_subscription_skipped_when_disabled(monkeypatch):
    client = _FakeNatsClient()

    async def _fake_connect(url, **kwargs):
        return client

    monkeypatch.setattr("booksmart.recorder.capture.nats.connect", _fake_connect)

    recorder = CaptureRecorder(_FakeWriter(), "nats://test:4222", mbp_enabled=False)
    await recorder.connect()

    assert "rithmic.trade.>" in client.subscribed
    assert "rithmic.bbo.>" in client.subscribed
    assert "rithmic.mbp.>" not in client.subscribed


async def test_mbp_subscription_present_when_enabled(monkeypatch):
    client = _FakeNatsClient()

    async def _fake_connect(url, **kwargs):
        return client

    monkeypatch.setattr("booksmart.recorder.capture.nats.connect", _fake_connect)

    recorder = CaptureRecorder(_FakeWriter(), "nats://test:4222", mbp_enabled=True)
    await recorder.connect()

    assert "rithmic.mbp.>" in client.subscribed

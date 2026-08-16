"""A4 step 1: the writer's lifecycle is owned by the writer, not by a flag.

A-D28 in one sentence: ``batch_writer`` is bound to ``recorder_enabled`` so that
about twenty-five downstream ``batch_writer is None`` gates keep working, which
is right for the DATA path and wrong for the lifecycle. Four sites read the
flag-bound name when they should read the object: the task, its done-callback,
the shutdown, and the ``MonitoringService`` argument. A-D32 adds a fifth for the
sampler, which is a producer with a lifetime of its own.

⚠️ **The seam these tests bind to is chosen here and did not exist before.** The
plan says the test exercises "the construction block as a unit" and names no
unit: every one of these sites is inline inside ``main()``, a function of some
six thousand lines that cannot be called from a test. So the construction and
the four lifecycle sites move into five module-level helpers in ``main.py``,
each called from exactly the position it occupies today, so no startup or
shutdown ORDERING moves. The precedent is ``main._unseed_then_roll``, extracted
for the same reason while repairing C3-1: a closure inside ``main()`` that
nothing could reach was moved out to give its ordering a seam.

The last test is the one this file exists for. The five before it assert
BINDINGS, and bindings are exactly what A-D18's five existing tests already
assert, which is how a heatmap-only mode that writes zero rows from the first
second got through a gate. ``flush_once`` is called from three places and all
three are inside ``run()``; with no ``run()`` task there is no flush at all,
``add`` still returns True, and ``stop`` cannot flush the tail either. So the
last test asserts THE LOOP RUNS, by watching a row reach a session.
"""

from __future__ import annotations

import asyncio
import logging
from contextlib import asynccontextmanager
from types import SimpleNamespace

import pytest

from booksmart.config import FeedMode
from booksmart.heatmap.column import decode_column, encode_column


def _settings(*, recorder_enabled: bool, heatmap_store_enabled: bool):
    """Only what the construction block reads, so a new read shows up as an error."""
    return SimpleNamespace(
        feed_mode=FeedMode.NATS,
        recorder_enabled=recorder_enabled,
        heatmap_store_enabled=heatmap_store_enabled,
        # flush_rows=1 so a single row flushes without waiting out the interval.
        recorder_flush_rows=1,
        recorder_flush_interval_ms=10,
        recorder_queue_max_rows=50_000,
        recorder_mbp_sample_seconds=1,
        recorder_mbp_enabled=False,
    )


def _product_spec():
    options = SimpleNamespace(underlying="GC", exchange="COMEX", symbology=None)
    return SimpleNamespace(
        options=options,
        exchange="COMEX",
        root_symbol="GC",
        tick_size=0.1,
    )


def _options_settings():
    return SimpleNamespace(rithmic_underlying="GC")


def _nats_config():
    return SimpleNamespace(url="nats://localhost:4222")


class _RecordingSession:
    """Captures every statement, so "the row reached the database" is checkable."""

    def __init__(self) -> None:
        self.executed: list[object] = []

    async def execute(self, statement):
        self.executed.append(statement)
        return

    async def commit(self):
        return None


def _session_factory(session: _RecordingSession):
    @asynccontextmanager
    async def factory():
        yield session

    return factory


def _build(settings, session_factory):
    from booksmart import main

    return main._build_recorder_stack(
        settings,
        _product_spec(),
        _options_settings(),
        _nats_config(),
        session_factory,
        postgres_ready=True,
    )


def test_writer_constructed_when_only_heatmap_store_enabled() -> None:
    """The outer condition widens; it does not stay on recorder_enabled."""
    stack = _build(
        _settings(recorder_enabled=False, heatmap_store_enabled=True),
        _session_factory(_RecordingSession()),
    )

    assert stack.heatmap_writer is not None


def test_batch_writer_is_none_when_recorder_disabled() -> None:
    """Gate 2 BL1, pinned on the name the downstream gates actually read.

    A-D18 binds ``batch_writer`` to ``recorder_enabled`` and about twenty-five
    ``batch_writer is None`` checks depend on that. Widening the condition and
    then assigning the writer straight to ``batch_writer`` would turn the whole
    data path on in heatmap-only mode, and no test of the flag would notice.
    """
    stack = _build(
        _settings(recorder_enabled=False, heatmap_store_enabled=True),
        _session_factory(_RecordingSession()),
    )

    assert stack.batch_writer is None


def test_capture_recorder_and_coverage_tracker_are_none_when_recorder_disabled() -> None:
    stack = _build(
        _settings(recorder_enabled=False, heatmap_store_enabled=True),
        _session_factory(_RecordingSession()),
    )

    assert stack.capture_recorder is None
    assert stack.coverage_tracker is None


def test_both_writers_are_the_same_object_when_both_enabled() -> None:
    """One queue and one flush loop, not two writers racing the same table."""
    stack = _build(
        _settings(recorder_enabled=True, heatmap_store_enabled=True),
        _session_factory(_RecordingSession()),
    )

    assert stack.batch_writer is stack.heatmap_writer
    assert stack.batch_writer is stack.writer


def test_nothing_is_constructed_when_both_flags_are_off() -> None:
    """The widened condition must still be a condition."""
    stack = _build(
        _settings(recorder_enabled=False, heatmap_store_enabled=False),
        _session_factory(_RecordingSession()),
    )

    assert stack.writer is None
    assert stack.batch_writer is None
    assert stack.heatmap_writer is None


def test_sampler_not_started_when_store_disabled() -> None:
    """A-D20: no heatmap writer means no sampler, and no task object either."""
    from booksmart import main

    task = main._start_column_sampler(
        _settings(recorder_enabled=True, heatmap_store_enabled=False),
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=None,
    )

    assert task is None


def test_warn_logged_when_store_disabled(caplog) -> None:
    """A-D20 / m9: the disabled flag is named once, at WARNING, not inferred."""
    from booksmart import main

    with caplog.at_level(logging.WARNING, logger=main.__name__):
        _build(
            _settings(recorder_enabled=True, heatmap_store_enabled=False),
            _session_factory(_RecordingSession()),
        )

    messages = [r.getMessage() for r in caplog.records]
    assert sum("heatmap.store_disabled" in m for m in messages) == 1
    assert any("heatmap_store_enabled" in m for m in messages)


async def test_rows_reach_the_database_in_heatmap_only_mode() -> None:
    """A-D28, gate 3 blocker 2. The assertion is that the LOOP RUNS.

    Not that ``writer_task is not None``: a task object bound to nothing is
    exactly what every test above would accept. The row has to come out the
    other end, and the tail has to survive shutdown.
    """
    from booksmart import main

    session = _RecordingSession()
    stack = _build(
        _settings(recorder_enabled=False, heatmap_store_enabled=True),
        _session_factory(session),
    )
    writer_task = main._start_writer_task(stack.writer, None)
    assert writer_task is not None

    frame = encode_column(
        epoch_ms=1_700_000_000_000,
        mid_tick=20_000,
        levels=[(0, 20_000, 7)],
        tier=0,
    )
    emit = main._heatmap_emit(stack.heatmap_writer, "GCZ6")
    emit(frame, 1_700_000_000_000, 0)

    for _ in range(50):
        await asyncio.sleep(0.01)
        if session.executed:
            break
    assert session.executed, "the flush loop never ran, so no row reached a session"

    # Second half: the tail must survive the shutdown path, which today is
    # skipped entirely in heatmap-only mode because it is nested under
    # ``if batch_writer:`` and that name is None here.
    emit(frame, 1_700_000_001_000, 0)
    before = len(session.executed)
    await main._stop_writer(stack.writer, writer_task)
    assert len(session.executed) > before, "the shutdown path did not flush the tail"


async def test_monitoring_receives_the_writer_not_the_flag_bound_name() -> None:
    """A-D28 site 4. ``_collect_recorder_metric`` returns early on a None writer.

    ⚠️ The plan calls these ``db.recorder.*``; the collector emits them as
    ``recorder.*`` (monitoring/service.py:694-716). Asserted as they are.
    """
    from unittest.mock import AsyncMock

    from booksmart.monitoring.registry import MetricsRegistry
    from booksmart.monitoring.service import MonitoringService

    stack = _build(
        _settings(recorder_enabled=False, heatmap_store_enabled=True),
        _session_factory(_RecordingSession()),
    )
    registry = MetricsRegistry()
    service = MonitoringService(
        bot=AsyncMock(), registry=registry, batch_writer=stack.writer
    )

    service._collect_recorder_metric()

    assert "recorder.rows_dropped" in registry._gauges


def test_main_hands_monitoring_the_writer_object() -> None:
    """A-D28 site 4 pinned where it actually lives, which is a line in main().

    The test above pins what ``MonitoringService`` does when it is GIVEN a
    writer. It does not pin which name ``main()`` hands it, and the two are
    different claims: measured on this file, mutating that one argument back
    to the flag-bound ``batch_writer`` left all eleven other tests green. The
    site cannot be reached any other way, because ``main()`` is some six
    thousand lines and no test can call it, so the instrument left is its
    source. Reading source as a gate has precedent here: the frontend's
    ``check:no-legacy-client`` is the same shape.
    """
    import inspect

    from booksmart import main

    after = inspect.getsource(main.main)
    after = after[after.index("monitoring = MonitoringService(") :]
    argument = after[after.index("batch_writer=") :].split("\n", 1)[0].strip()

    assert argument == "batch_writer=writer,"


async def test_sampler_shutdown_is_bounded_and_survives_a_dead_sampler() -> None:
    """A-D32, and gate 5 blocker F2's three defects in one test.

    A sampler that had ALREADY failed is the case a bare
    ``except CancelledError`` misses: ``.cancel()`` on a done task is a no-op,
    the await re-raises the stored exception, and it leaves the ``finally``
    before the writer's own flush ever runs. That loses the whole queue rather
    than one row, which is worse than what A-D32 was written to fix.
    """
    from booksmart import main

    async def dies() -> None:
        raise RuntimeError("sampler died at 09:31")

    dead = asyncio.create_task(dies())
    await asyncio.sleep(0)

    await main._stop_sampler(dead)  # must not raise

    async def wedged() -> None:
        try:
            await asyncio.sleep(3600)
        except asyncio.CancelledError:
            await asyncio.sleep(3600)  # ignores the cancel, as a wedge does

    stuck = asyncio.create_task(wedged())
    await asyncio.sleep(0)

    loop = asyncio.get_running_loop()
    started = loop.time()
    await main._stop_sampler(stuck)
    # Bounded, and asserted as ELAPSED TIME rather than as "wait_for was used":
    # an outer wait_for around code that catches CancelledError is not a bound.
    assert loop.time() - started < 30.0
    stuck.cancel()

    # Third arm, and without it a _stop_sampler that returns immediately
    # survives both arms above: neither "does not raise" nor "is bounded"
    # observes that the producer was actually stopped.
    async def polite() -> None:
        await asyncio.sleep(3600)

    good = asyncio.create_task(polite())
    await asyncio.sleep(0)

    await main._stop_sampler(good)

    assert good.cancelled(), "the producer was not stopped before the final flush"


def test_emit_row_carries_the_frame_and_its_header_counters() -> None:
    """The seven columns are filled from the frame, not from a second source."""
    from booksmart import main

    rows: list[tuple[str, dict]] = []
    writer = SimpleNamespace(add=lambda table, row: rows.append((table, row)))

    frame = encode_column(
        epoch_ms=1_700_000_000_000,
        mid_tick=20_000,
        levels=[(0, 20_000, 7), (1, 20_001, 3)],
        tier=2,
    )
    main._heatmap_emit(writer, "GCZ6")(frame, 1_700_000_000_000, 2)

    assert len(rows) == 1
    table, row = rows[0]
    assert table == "heatmap_columns"
    decoded = decode_column(frame)
    assert row["frame"] == frame
    assert row["instrument"] == "GCZ6"
    assert row["tier"] == 2
    assert row["band_ticks"] == 1024
    assert row["level_count"] == decoded.level_count
    assert row["dropped"] == decoded.dropped
    assert row["ts"].timestamp() == pytest.approx(1_700_000_000.0)

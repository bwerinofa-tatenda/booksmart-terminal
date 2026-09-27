"""A4 step 1: the writer's lifecycle is owned by the writer, not by a flag.

A-D28 in one sentence: ``batch_writer`` is bound to ``recorder_enabled`` so that
about twenty-five downstream ``batch_writer is None`` gates keep working, which
is right for the DATA path and wrong for the lifecycle. Four sites read the
flag-bound name when they should read the object: the task, its done-callback,
the shutdown, and the ``MonitoringService`` argument. A-D32 adds a fifth for the
sampler, which is a producer with a lifetime of its own.

**The seam these tests bind to is chosen here and did not exist before.** The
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
from contextlib import asynccontextmanager, suppress
from types import SimpleNamespace

import msgpack
import pytest

from booksmart.config import FeedMode
from booksmart.feeds.nats_feed import (
    _K_ASK_PRICE,
    _K_ASK_SIZE,
    _K_BID_PRICE,
    _K_BID_SIZE,
    _K_SSBOE,
    _K_SYMBOL,
    _K_TYPE,
    _K_USECS,
    _TICK_BBO,
)
from booksmart.heatmap.column import decode_column, encode_column

# The bound test drives a deliberately wedged double that swallows every cancel
# and releases itself on a wall clock, so a regression in the bound under test
# hangs the whole suite rather than failing one test. 60s is well clear of that
# double's own 12s ceiling; it exists to turn a hang into a failure.
pytestmark = pytest.mark.timeout(60)


def _settings(
    *,
    recorder_enabled: bool,
    heatmap_store_enabled: bool,
    recorder_bbo_size_sample_ms: int = 0,
):
    """Only what the construction block reads, so a new read shows up as an error."""
    return SimpleNamespace(
        feed_mode=FeedMode.NATS,
        recorder_enabled=recorder_enabled,
        heatmap_store_enabled=heatmap_store_enabled,
        recorder_bbo_size_sample_ms=recorder_bbo_size_sample_ms,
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
        # Neither the codec default 1024, which is also the double's, nor the
        # 2048 all three products ship: either is vacuous (W5 M6, D553).
        heatmap_band_rows=1536,
        # 3 for the same reason: not the default 1, and not NQ's 4 (D557).
        heatmap_price_per_row=3,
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


def _call_source(src: str, opening: str) -> str:
    """The text of ONE call, from its name to its balanced closing paren.

    Reading a whole 6,000 line function for ``kwarg=name,`` finds any call that
    happens to pass the same name, which is not the assertion anybody means.
    """
    start = src.index(opening)
    depth = 0
    for end in range(src.index("(", start), len(src)):
        if src[end] == "(":
            depth += 1
        elif src[end] == ")":
            depth -= 1
            if depth == 0:
                return src[start : end + 1]
    raise AssertionError(f"unbalanced parentheses after {opening!r}")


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


async def test_recorder_samples_bbo_at_the_configured_interval() -> None:
    stack = _build(
        _settings(
            recorder_enabled=True,
            heatmap_store_enabled=False,
            recorder_bbo_size_sample_ms=1000,
        ),
        _session_factory(_RecordingSession()),
    )
    for usecs, bid_size in ((100_000, 10), (400_000, 11), (800_000, 13)):
        tick = [0] * 25
        tick[_K_TYPE] = _TICK_BBO
        tick[_K_SYMBOL] = "GCZ6"
        tick[_K_SSBOE] = 1_700_000_000
        tick[_K_USECS] = usecs
        tick[_K_BID_PRICE] = 4400.0
        tick[_K_BID_SIZE] = bid_size
        tick[_K_ASK_PRICE] = 4400.1
        tick[_K_ASK_SIZE] = 5
        msg = SimpleNamespace(subject="rithmic.bbo.GCZ6.COMEX", data=msgpack.packb(tick))
        await stack.capture_recorder._on_bbo_message(msg)

    depth = stack.batch_writer.queue_depths["bbo_quotes"]
    assert depth == 1, f"the setting did not reach the recorder: {depth} BBO rows queued, want 1"


def test_sampler_not_started_when_store_disabled() -> None:
    """A-D20: no heatmap writer means no sampler, and no task object either."""
    from booksmart import main

    task = main._start_column_sampler(
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=None,
    )

    assert task is None


_LIVE_FRAME = encode_column(
    epoch_ms=1_750_000_000_050, mid_tick=20_000, levels=[(0, 20_000, 7)], tier=0
)


class _SamplerDouble:
    """Stands in for ``ColumnSampler`` and records how it was CONSTRUCTED.

    The constructor arguments are the assertion, not scaffolding. Both of the
    helper's live arguments were unguarded: a hardcoded ``0.25`` tick size
    stores every GC frame with a geometry off by 2.5x, and neither
    ``mid_tick``, ``base_tick`` nor any level address in the archive carries a
    record that would say so.
    """

    instances: list["_SamplerDouble"] = []

    def __init__(
        self,
        order_book,
        tick_size,
        row_count=1024,
        interval_ms=1000,
        *,
        price_per_row=1,
        extra_flags=None,
        on_missed_observation=None,
    ) -> None:
        self.order_book = order_book
        self.tick_size = tick_size
        self.row_count = row_count
        self.price_per_row = price_per_row
        self.interval_ms = interval_ms
        self.extra_flags = extra_flags
        self.on_missed_observation = on_missed_observation
        self.emit = None
        self.live = None
        self.live_wanted = None
        self.ran = False
        _SamplerDouble.instances.append(self)

    async def run(self, emit=None, *, live=None, live_wanted=None) -> None:
        self.emit = emit
        self.live = live
        self.live_wanted = live_wanted
        self.ran = True
        if live is not None:
            live(_LIVE_FRAME)
        if emit is None:
            return
        # One frame through the real emit path, so the assertions downstream
        # are about a row that actually arrived rather than about a call.
        emit(encode_column(epoch_ms=0, mid_tick=20_000, levels=[], tier=2), 1_700_000_000_000, 2)


@pytest.fixture
def sampler_double(monkeypatch):
    """Patch both of the helper's deferred imports at their source modules."""
    import booksmart.core.active_instrument as active_instrument
    import booksmart.heatmap.sampler as sampler_module

    _SamplerDouble.instances.clear()
    monkeypatch.setattr(sampler_module, "ColumnSampler", _SamplerDouble)
    monkeypatch.setattr(
        active_instrument,
        "get_active_instrument_provider",
        lambda: SimpleNamespace(get_symbol=lambda: "GCZ6"),
    )
    return _SamplerDouble


async def test_started_sampler_runs_and_carries_both_of_its_live_arguments(
    sampler_double,
) -> None:
    """The helper's body had no test on it at all, only its ``None`` arm.

    Three mutations survived the whole suite because of that, and this test is
    what closes the two that are silent data corruption rather than wiring:
    the tick size and the instrument. The third, replacing ``sampler.run(emit)``
    with ``asyncio.sleep(0)``, dies here on the row never arriving.
    """
    from booksmart import main

    rows: list[tuple[str, dict]] = []
    writer = SimpleNamespace(add=lambda table, row: rows.append((table, row)))
    book = object()
    spec = _product_spec()

    task = main._start_column_sampler(
        order_book=book,
        product_spec=spec,
        heatmap_writer=writer,
    )
    await task

    assert len(sampler_double.instances) == 1
    built = sampler_double.instances[0]
    assert built.order_book is book
    # _product_spec() is 0.1. A hardcoded 0.25 passes every other assertion.
    assert built.tick_size == 0.1
    # Dropping this argument leaves the sampler on its own 1024 default, which
    # stores every GC frame at half the band and says so nowhere.
    assert built.row_count == spec.heatmap_band_rows
    assert built.emit is not None, "run() was never given the emit callable"

    # D557's second half of the band, and this line is why it is asserted here
    # rather than only through a frame: the grep that found section C's sites
    # was for `encode_column`, which does not return this constructor call.
    assert built.price_per_row == spec.heatmap_price_per_row, (
        f"the sampler was built at quantum {built.price_per_row}, the product "
        f"asks for {spec.heatmap_price_per_row}"
    )

    assert len(rows) == 1, "the sampler ran but no row reached the writer"
    # Resolved per frame from the provider, NOT product_spec.root_symbol, which
    # is "GC". That mutant writes rows A5's reader cannot find.
    assert rows[0][1]["instrument"] == "GCZ6"


# Phase 2 step 2.4a, second half: the two settings D345 splits the seam on.
#
# HEATMAP_SAMPLE_INTERVAL_MS is the cadence and HEATMAP_LIVE_ENABLED is the
# audience, and they are two settings rather than one because folding them
# would make the POC's 50 ms NQ tail silently change what the STORE writes as
# well. D23's cost argument lands on the flag rather than on the frame: with a
# single sampler the book walk precedes any per-client work, so the only place
# left to not pay it is the sampler's start.


def _live_settings(*, interval_ms=None, live_enabled=None):
    """Only what the sampler helper reads, so a new read shows up as an error."""
    fields = {}
    if interval_ms is not None:
        fields["heatmap_sample_interval_ms"] = interval_ms
    if live_enabled is not None:
        fields["heatmap_live_enabled"] = live_enabled
    return SimpleNamespace(**fields)


class _WsServerDouble:
    def __init__(self, *, subscribed: bool = True) -> None:
        self.frames: list[bytes] = []
        self.subscribed = subscribed

    def broadcast_heat_column(self, frame: bytes) -> None:
        self.frames.append(frame)

    def has_heat_subscribers(self) -> bool:
        return self.subscribed


async def test_sampler_starts_live_only_with_no_writer(sampler_double) -> None:
    """A-D20's gate widens: no writer is no longer no sampler.

    The POC runs the 50 ms tail on one product with the column store off, so a
    helper that returns None whenever heatmap_writer is None makes the whole of
    Phase 2 unreachable. The store arm is unchanged and still has its own test.
    """
    from booksmart import main

    task = main._start_column_sampler(
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=None,
        settings=_live_settings(live_enabled=True),
        ws_server=_WsServerDouble(),
    )

    assert task is not None
    await task
    assert sampler_double.instances[0].ran


async def test_no_store_emit_when_there_is_no_writer(sampler_double) -> None:
    """Live-only must not build a store callback around a writer that is None.

    Without this the helper passes an emit closure that calls ``writer.add`` on
    None at the first sample, a second into the run rather than at startup.
    """
    from booksmart import main

    task = main._start_column_sampler(
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=None,
        settings=_live_settings(live_enabled=True),
        ws_server=_WsServerDouble(),
    )
    await task

    assert sampler_double.instances[0].emit is None


async def test_the_sample_interval_setting_reaches_the_sampler(sampler_double) -> None:
    """The cadence is a setting, not the constructor default.

    A helper that keeps constructing ``ColumnSampler(book, tick_size)`` ships a
    1 Hz tail whatever the setting says, and every other assertion here passes.
    """
    from booksmart import main

    task = main._start_column_sampler(
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=SimpleNamespace(add=lambda table, row: None),
        settings=_live_settings(interval_ms=50, live_enabled=True),
        ws_server=_WsServerDouble(),
    )
    await task

    assert sampler_double.instances[0].interval_ms == 50


async def test_the_default_interval_is_one_second(sampler_double) -> None:
    """Positive control, and it is the deployed value rather than a loosening.

    Every product except the POC one runs at 1000 ms, so a helper that reads
    the setting must still land on 1000 when nothing sets it. Read off
    ``Settings`` rather than written as a literal, so the two cannot drift.
    """
    from booksmart import main
    from booksmart.config import Settings

    task = main._start_column_sampler(
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=SimpleNamespace(add=lambda table, row: None),
    )
    await task

    assert Settings.model_fields["heatmap_sample_interval_ms"].default == 1000
    assert sampler_double.instances[0].interval_ms == 1000


@pytest.fixture
def real_sampler(monkeypatch):
    """The real ``ColumnSampler``, with only the instrument provider stubbed.

    ``sampler_double`` replaces the sampler, so N1/N2's validation never runs
    under it and the three arms below would pass against any helper at all.
    """
    import booksmart.core.active_instrument as active_instrument

    monkeypatch.setattr(
        active_instrument,
        "get_active_instrument_provider",
        lambda: SimpleNamespace(get_symbol=lambda: "GCZ6"),
    )


async def _cancel(task) -> None:
    task.cancel()
    with suppress(asyncio.CancelledError):
        await task


def test_a_bad_interval_costs_the_heatmap_and_not_the_product(real_sampler) -> None:
    """Re-review opus F3. N1/N2's guard is right and lands in the wrong place.

    ``HEATMAP_SAMPLE_INTERVAL_MS`` arrives from an env file, so a typo is one
    character. N1/N2 made the sampler refuse it loudly, which is correct, but
    the raise escapes this helper into ``main()`` at a point BEFORE
    ``ws_server.start()``, ``scheduler.start()`` and the replay seed. So a
    mistyped heatmap cadence does not cost the heatmap; it costs the product,
    every dimension of it, and under ``restart: unless-stopped`` it crash-loops
    rather than failing once.

    ``capture_recorder`` twelve lines below the call site is the in-repo shape
    for this: an optional startup component that cannot start logs and is set
    to None, and the process carries on.

    Returning None rather than a task is the contract this helper already has
    for a heatmap that does not start (``:2040-2041``), and ``_stop_sampler``
    already accepts None.
    """
    from booksmart import main

    task = main._start_column_sampler(
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=None,
        settings=_live_settings(interval_ms=30, live_enabled=True),
        ws_server=_WsServerDouble(),
    )

    assert task is None


async def test_a_good_interval_still_starts_the_real_sampler(real_sampler) -> None:
    """The control, and it states its own value rather than loosening the arm above.

    Without it, a helper that returns None whenever anything at all goes wrong
    satisfies the arm above by never starting the sampler, which is the defect
    the containment is meant to avoid rather than cause.
    """
    from booksmart import main

    task = main._start_column_sampler(
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=None,
        settings=_live_settings(interval_ms=50, live_enabled=True),
        ws_server=_WsServerDouble(),
    )

    assert task is not None
    await _cancel(task)


def test_a_bad_interval_is_logged_with_its_traceback(real_sampler, caplog) -> None:
    """Contained is not the same as silent, and silent is the worse failure.

    A heatmap that quietly does not exist looks exactly like a heatmap that is
    switched off. The message has to name the setting, which N1/N2's own text
    already does, and carry the traceback so the value is in the log rather
    than only in the env file nobody may read.
    """
    from booksmart import main

    with caplog.at_level(logging.ERROR, logger="booksmart.main"):
        main._start_column_sampler(
            order_book=object(),
            product_spec=_product_spec(),
            heatmap_writer=None,
            settings=_live_settings(interval_ms=30, live_enabled=True),
            ws_server=_WsServerDouble(),
        )

    tracebacks = [r for r in caplog.records if r.exc_info is not None]
    assert len(tracebacks) == 1, "a heatmap that silently does not exist reads as one switched off"


async def test_the_live_frame_reaches_the_server(sampler_double) -> None:
    """The fan-out is the whole point of the step, asserted on the FRAME.

    Not on ``live is not None``: a helper that passes some other callable, or
    that passes the store emit by mistake, satisfies that and puts nothing on
    the wire.
    """
    from booksmart import main

    ws_server = _WsServerDouble()
    task = main._start_column_sampler(
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=None,
        settings=_live_settings(interval_ms=50, live_enabled=True),
        ws_server=ws_server,
    )
    await task

    assert ws_server.frames == [_LIVE_FRAME]


async def test_no_live_callable_when_live_is_disabled(sampler_double) -> None:
    """D23 at the flag. Live off means run() is handed nothing to fan out to.

    The topic filter would still reject the column, but that rejection happens
    after the per-client work; this is the short circuit one layer earlier.
    """
    from booksmart import main

    ws_server = _WsServerDouble()
    task = main._start_column_sampler(
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=SimpleNamespace(add=lambda table, row: None),
        settings=_live_settings(live_enabled=False),
        ws_server=ws_server,
    )
    await task

    assert sampler_double.instances[0].live is None
    assert sampler_double.instances[0].live_wanted is None
    assert ws_server.frames == []


async def test_the_cost_gate_is_the_servers_own_subscriber_check(sampler_double) -> None:
    """B2. The predicate has to be bound to THIS server, not merely truthy.

    Asserted on identity through ``__self__``/``__func__`` rather than on the
    predicate's return value, the way the extra_flags arm above already does
    it. A helper passing ``lambda: True``, or passing some other server's
    method, satisfies every behavioural assertion in this file and reinstates
    the ungated 20 Hz book walk that B2 is about.
    """
    from booksmart import main

    ws_server = _WsServerDouble()
    task = main._start_column_sampler(
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=None,
        settings=_live_settings(interval_ms=50, live_enabled=True),
        ws_server=ws_server,
    )
    await task

    gate = sampler_double.instances[0].live_wanted
    assert gate.__self__ is ws_server
    assert gate.__func__ is type(ws_server).has_heat_subscribers


def test_the_two_settings_bind_to_their_env_names(monkeypatch, tmp_path) -> None:
    """The names are the contract with .env.prod, so bind them, do not read them.

    A field whose env var never binds is the silent half of a setting: the
    deploy sets HEATMAP_LIVE_ENABLED, the container carries it, and the field
    stays False. Settings has no env_prefix, so the name is the field upcased,
    which is also how HEATMAP_STORE_ENABLED already works.
    """
    from booksmart.config import Settings

    monkeypatch.chdir(tmp_path)  # keep the repo's own .env out of it
    monkeypatch.setenv("HEATMAP_SAMPLE_INTERVAL_MS", "50")
    monkeypatch.setenv("HEATMAP_LIVE_ENABLED", "true")

    settings = Settings()

    assert settings.heatmap_sample_interval_ms == 50
    assert settings.heatmap_live_enabled is True


# Phase 2 step 2.4b: D21's DIVERGED bit finally gets a producer.
#
# The monitor rides the sampler's existing ``extra_flags`` seam, which part A
# already pins all the way to the frame, so what is left to bind here is that
# the monitor is BUILT and HANDED OVER, watching the same book, on the ruled
# dwell, with M8's counters attached.


class _FeedDouble:
    """Only ``get_drop_counts``, which is the whole of what the sampler needs."""

    def __init__(self, counts: tuple[int, int] = (3, 7)) -> None:
        self.counts = counts

    def get_drop_counts(self) -> tuple[int, int]:
        return self.counts


async def test_the_divergence_monitor_watches_the_same_book(sampler_double) -> None:
    """Four facts, and each one is a mutant that leaves every other arm green.

    A monitor built on a fresh OrderBook watches a book nothing writes to and
    never fires. A dwell taken from D21's own heading is 750 rather than the
    100 the operator ruled on 2026-08-14, which is a 7.5x detection latency on
    the one loss mode nothing else sees. And a monitor built without the
    counters flags DIVERGED at the moment of peak load, on a book that is fine,
    which is exactly the false positive M8 exists to remove.
    """
    from booksmart import main
    from booksmart.heatmap.divergence import BboDivergenceMonitor

    book = object()
    task = main._start_column_sampler(
        order_book=book,
        product_spec=_product_spec(),
        heatmap_writer=SimpleNamespace(add=lambda table, row: None),
        feed=_FeedDouble(),
    )
    await task

    extra_flags = sampler_double.instances[0].extra_flags
    assert extra_flags is not None, "the sampler was built with no flag source"
    monitor = extra_flags.__self__
    assert extra_flags == monitor.check, (
        f"the flag source is {extra_flags.__func__.__name__}, not check"
    )
    assert isinstance(monitor, BboDivergenceMonitor)
    assert monitor.book is book
    assert monitor.dwell_ms == 100  # D21 as amended, not the 750 in its body
    assert monitor.drop_counts() == (3, 7)

    # The skip signal must end the episode extra_flags opened, so a second
    # monitor instance here would leave every episode uncleared. D532 S1-E9.
    on_missed = sampler_double.instances[0].on_missed_observation
    assert on_missed is not None, "the sampler was built with no missed-slot sink"
    assert on_missed == monitor.observation_missed, (
        f"the sampler was wired to {on_missed.__func__.__name__}, "
        "not observation_missed"
    )


async def test_no_drop_counts_when_the_feed_does_not_carry_them(sampler_double) -> None:
    """Synthetic and replay have no queue to overflow, so they have no counters.

    Read defensively for the same reason ``_book_reseed_drop_counts`` does:
    only NatsFeed exposes them, and a monitor that assumed otherwise would
    break every non-NATS mode at the first sample rather than at startup.
    """
    from booksmart import main

    task = main._start_column_sampler(
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=SimpleNamespace(add=lambda table, row: None),
        feed=SimpleNamespace(),
    )
    await task

    assert sampler_double.instances[0].extra_flags.__self__.drop_counts is None


class _DyingSampler:
    def __init__(
        self,
        order_book,
        tick_size,
        row_count=1024,
        interval_ms=1000,
        *,
        price_per_row=1,
        extra_flags=None,
        on_missed_observation=None,
    ) -> None:
        pass

    async def run(self, emit=None, *, live=None, live_wanted=None) -> None:
        raise RuntimeError("sampler died at 09:31")


async def test_started_sampler_attaches_the_callback_it_is_given(monkeypatch) -> None:
    """A-D32 defect 3, pinned functionally now that the attach is in the helper.

    Rev 10 ruled that the functional arm carries the whole pin and that the
    structural half should go. What shipped was the inverse, and a source
    assertion cannot see a handle that was discarded, which is how the shape
    A-D32 forbids by name survived.
    """
    import booksmart.core.active_instrument as active_instrument
    import booksmart.heatmap.sampler as sampler_module
    from booksmart import main

    monkeypatch.setattr(sampler_module, "ColumnSampler", _DyingSampler)
    monkeypatch.setattr(
        active_instrument,
        "get_active_instrument_provider",
        lambda: SimpleNamespace(get_symbol=lambda: "GCZ6"),
    )

    seen: list[object] = []

    task = main._start_column_sampler(
        order_book=object(),
        product_spec=_product_spec(),
        heatmap_writer=SimpleNamespace(add=lambda table, row: None),
        done_callback=seen.append,
    )
    with pytest.raises(RuntimeError):
        await task
    await asyncio.sleep(0)

    assert seen == [task]


def test_warn_logged_when_store_is_enabled_but_inert(caplog) -> None:
    """m9's OTHER arm, and the one step 5's operator actually meets.

    The flag is on and the table still fills with nothing, because one of the
    two transitive conditions failed. The disabled arm was covered from the
    start; this one logged nothing at all, so the only signal was silence,
    which is precisely what m9 exists to stop. Asserted on both conditions
    separately because they fail independently and a reader needs to know
    WHICH.
    """
    from booksmart import main

    for settings in (
        _settings(recorder_enabled=False, heatmap_store_enabled=True),
        _settings(recorder_enabled=True, heatmap_store_enabled=True),
    ):
        caplog.clear()
        with caplog.at_level(logging.WARNING, logger=main.__name__):
            stack = main._build_recorder_stack(
                settings,
                _product_spec(),
                _options_settings(),
                _nats_config(),
                _session_factory(_RecordingSession()),
                postgres_ready=False,
            )

        assert stack.heatmap_writer is None
        messages = [r.getMessage() for r in caplog.records]
        assert sum("heatmap.store_inert" in m for m in messages) == 1
        # The flag is ON, so the disabled warning must NOT also fire: two
        # warnings that contradict each other are worse than one.
        assert not any("heatmap.store_disabled" in m for m in messages)
        assert any("postgres_ready=False" in m for m in messages)


def test_no_inert_warning_when_the_store_is_simply_off(caplog) -> None:
    """The new warning is bound to the flag being SET, not to the early return."""
    from booksmart import main

    with caplog.at_level(logging.WARNING, logger=main.__name__):
        main._build_recorder_stack(
            _settings(recorder_enabled=False, heatmap_store_enabled=False),
            _product_spec(),
            _options_settings(),
            _nats_config(),
            _session_factory(_RecordingSession()),
            postgres_ready=False,
        )

    assert not any("heatmap.store_inert" in r.getMessage() for r in caplog.records)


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

    The plan calls these ``db.recorder.*``; the collector emits them as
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
    # Take the first line that IS the argument rather than the first line that
    # merely contains the text: a comment inside the call carrying
    # `batch_writer=` would otherwise be read as the argument and the mutation
    # would survive. Review minor 13.
    argument = next(
        line.strip()
        for line in after.split("\n")
        if line.strip().startswith("batch_writer=")
    )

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

    # Second arm, and without it a _stop_sampler that returns immediately
    # survives the first: "does not raise" does not observe that the producer
    # was actually stopped. The BOUND has its own test below, through the real
    # shutdown path, which is a stronger pin than repeating a wedge here.
    async def polite() -> None:
        await asyncio.sleep(3600)

    good = asyncio.create_task(polite())
    await asyncio.sleep(0)

    await main._stop_sampler(good)

    assert good.cancelled(), "the producer was not stopped before the final flush"


async def test_start_writer_task_attaches_the_callback_it_is_given() -> None:
    """Gate 4 blocker B3, pinned at the seam that exists.

    B3 was that renaming the task's producer without renaming its
    done-callback raises ``NameError`` on the ``recorder_enabled=True`` path.
    That shape is closed by construction here, because the task and its
    callback are now one call and there is no partial application. What is
    left to pin is that the helper attaches what it is handed; that main()
    hands it ``log_background_task_exception`` is a source fact, and
    ``log_background_task_exception`` is a nested ``def`` inside main() that
    no test can import.
    """
    from booksmart import main

    seen: list[object] = []

    async def dies() -> None:
        raise RuntimeError("writer died at 09:31")

    task = main._start_writer_task(SimpleNamespace(run=dies), seen.append)
    with pytest.raises(RuntimeError):
        await task
    await asyncio.sleep(0)

    assert seen == [task]


class _OrderedWriter:
    """Records adds and the moment ``run()`` returns, in ONE ordered list.

    ``run()`` parks on the flush event until ``stop()`` sets it. Returning
    immediately instead would record ``run_returned`` before either path can
    emit, no ``add`` could ever follow it, and the mutant would pass alongside
    the honest implementation: the positive control would BE the defect.
    """

    def __init__(self) -> None:
        self.calls: list[tuple] = []
        self._flush = asyncio.Event()
        self._adds = 0

    def add(self, table, row) -> bool:
        self._adds += 1
        self.calls.append(("add", self._adds))
        return True

    async def run(self) -> None:
        await self._flush.wait()
        self.calls.append(("run_returned",))

    def stop(self) -> None:
        self._flush.set()


async def _quiet() -> None:
    """A double for the stretch between the two stops. It must NOT yield.

    ``ws_server.stop()`` and ``capture_recorder.disconnect()`` sit there. An
    ``async def`` with no ``await`` in its body completes without handing the
    event loop anything, which is what makes the mutation below deterministic
    rather than turn-dependent.
    """
    return


async def test_no_row_is_enqueued_after_the_final_flush() -> None:
    """A-D32, gate 4 blocker B6. The producer stops BEFORE the last flush.

    Not asserted as ``sampler_task.cancelled()``: a cancelled task
    satisfies that even when the cancellation lands after the flush, which is
    precisely the defect. Asserted on rows, in order.

    The order of the two stops inside main() is pinned separately, by source,
    for the reason ``test_main_hands_monitoring_the_writer_object`` gives.
    """
    from booksmart import main

    writer = _OrderedWriter()
    writer_task = main._start_writer_task(writer, None)

    parked = asyncio.Event()
    may_finish = asyncio.Event()

    async def sampler() -> None:
        try:
            await asyncio.sleep(3600)
        except asyncio.CancelledError:
            parked.set()
            await may_finish.wait()
            # The partial bucket it was holding: the concrete shape in which
            # A-D32's await is load-bearing rather than decorative.
            writer.add("heatmap_columns", {})
            raise

    async def releaser() -> None:
        await parked.wait()
        may_finish.set()

    sampler_task = asyncio.create_task(sampler())
    await asyncio.sleep(0)
    release_task = asyncio.create_task(releaser())

    await main._stop_sampler(sampler_task)
    await _quiet()
    await _quiet()
    await main._stop_writer(writer, writer_task)
    await release_task

    assert ("add", 1) in writer.calls, "the sampler's final row never arrived"
    tail = writer.calls[writer.calls.index(("run_returned",)) :]
    assert tail == [("run_returned",)], f"an add followed run_returned: {writer.calls}"


async def test_shutdown_completes_promptly_when_the_sampler_ignores_cancellation() -> None:
    """The BOUND, and it is asserted as elapsed time (G8-1).

    NOTE: the double swallows EVERY cancel, and the note that used to stand
    here saying not to do that was measured WRONG. It said the swallow-everything
    shape hangs the honest arm too, which was true only while the honest arm
    was itself ``wait_for``; the implementation moved it to ``asyncio.wait``,
    which never issues a second cancel, and nobody re-derived the double.
    Measured on 3.12.10 against this double: ``wait`` returns at 5.02 s and
    passes, ``wait_for`` returns at 12.06 s and fails. Against the old
    catch-once-and-park double BOTH shapes returned at 5 s, so it pinned
    nothing, and a faithful ``wait_for`` mutant survived all 54 heatmap tests.

    The park double could not have worked here for a second reason worth
    keeping: it absorbs exactly one cancellation, and ``_stop_sampler`` spends
    that one on its own explicit ``.cancel()``. By the time a ``wait_for``
    timeout fired its second cancel the double was parked on a plain await
    with no handler left, and died immediately.

    The wall-clock self-release is what keeps a regression a FAILURE rather
    than a hang, since this suite has no ``pytest-timeout``. The event is only
    so a passing run does not leave the double running for twelve seconds.

    Do not make this test fast by patching the 5.0 constant down. The
    constant is the guard; a test that substitutes its own value pins nothing.
    The five seconds is the cost of having the pin.
    """
    from booksmart import main

    writer = _OrderedWriter()
    writer_task = main._start_writer_task(writer, None)

    released = asyncio.Event()

    async def wedged() -> None:
        loop = asyncio.get_running_loop()
        deadline = loop.time() + 12.0
        while not released.is_set() and loop.time() < deadline:
            try:
                await asyncio.sleep(0.05)
            except asyncio.CancelledError:
                continue

    sampler_task = asyncio.create_task(wedged())
    await asyncio.sleep(0)

    async def shutdown_path() -> None:
        await main._stop_sampler(sampler_task)
        await _quiet()
        await main._stop_writer(writer, writer_task)

    loop = asyncio.get_running_loop()
    started = loop.time()
    # It DOES return; that is not the pin. The elapsed time is the pin: an
    # outer bound around code that catches CancelledError is not a bound.
    await asyncio.wait_for(shutdown_path(), timeout=15.0)
    assert loop.time() - started < 10.0

    released.set()
    await sampler_task


def test_main_wires_the_stack_it_built_and_stops_the_sampler_first() -> None:
    """The facts that live only as lines inside main(), which no test can call.

    Whitespace is normalised first. The assertion here used to embed
    ``\\n        `` and so pinned the formatter's current indentation as
    though it were the contract; a reflow of an unrelated argument would have
    failed it, and a test that fails for a reason it does not name teaches
    people to edit the test.

    THE UNPACK IS THE NEW PART AND IT IS THE POINT. ``_build_recorder_stack``
    is a good extraction, but it turned one untested region into a tested
    helper plus a five-name unpack that nothing checked, and gate 2's BL1
    lives in the unpack now. Measured: ``batch_writer = _recorder_stack.writer``
    passes 366 of 366 tests, which is the whole recorder data path switched on
    in heatmap-only mode. The same swap on ``heatmap_writer`` starts the column
    sampler in recorder-only mode, writing ``heatmap_columns`` rows that step 3
    exists to keep off until step 5. This is the phase's own recorded lesson
    turned on the binding the file exists to protect: a helper extracted for
    testability pins the helper, and the call site stays unpinned.
    """
    import inspect

    from booksmart import main

    src = " ".join(inspect.getsource(main.main).split())

    assert '_start_writer_task( writer, log_background_task_exception("batch_writer")' in src
    # The handle is BOUND. Discarding it is the shape A-D32 forbids by name,
    # and replacing the call with None is A4 doing nothing at all; neither is
    # visible to a test of the helper, and both leave every other line intact.
    assert "sampler_task = _start_column_sampler(" in src
    assert 'done_callback=log_background_task_exception("heatmap_sampler")' in src
    # Phase 2. Both of these default to a helper that starts a 1 Hz store-only
    # sampler, which is what every product except the POC one wants, so
    # dropping either argument leaves all of this file's helper tests green
    # and ships a live tail that emits nothing. Same shape as the unpack
    # mutations above: the helper is tested and the call site is not.
    #
    # Scoped to THIS call rather than to main() as a whole. Measured: a bare
    # ``"settings=settings," in src`` passes with the argument deleted, because
    # main() hands ``settings`` to other helpers by the same name, so the
    # assertion was reading somebody else's call.
    call = _call_source(src, "sampler_task = _start_column_sampler(")
    assert "settings=settings," in call
    assert "ws_server=ws_server," in call
    # 2.4b. Without the feed the monitor is built with no counters, so M8's
    # suppression is off in production and nothing about the helper's own tests
    # would say so: they pass a double.
    assert "feed=feed," in call
    assert "batch_writer = _recorder_stack.batch_writer" in src
    assert "heatmap_writer = _recorder_stack.heatmap_writer" in src
    assert src.index("_stop_sampler(sampler_task)") < src.index("_stop_writer(writer, writer_task)")


def test_emit_row_carries_the_frame_and_its_header_counters() -> None:
    """The seven columns are filled from the frame, not from a second source.

    TWO FRAMES, and that is the repair rather than a thoroughness flourish.
    With one frame, three of the seven assertions were satisfied by the
    fixture whatever the code did, so each of these passed 366 of 366 tests:
    hardcoding ``"dropped": 0``, hardcoding ``"level_count": 2``, and reading
    ``ts`` off ``header.epoch_ms`` instead of the emitted ``ts_ms``. An
    assertion that compares against ``decoded.level_count`` cannot kill a
    hardcode when the fixture's value IS the hardcoded one; only a second row
    with a different value can. That is ``pin-the-defect``'s positive-control
    failure three times over in one test.

    The ``ts`` case is the one with production behind it: ``_pack_tier`` writes
    ``epoch_ms=0`` into every tier above 0 (``heatmap/sampler.py:328``), so the
    frame's own stamp and the emitted one genuinely differ up there, and the
    mutant would stamp every tier-1 to tier-4 row at the Unix epoch. ``ts`` is
    part of the primary key and of A-D26. Both frames here carry ``epoch_ms=0``
    for that reason. ``dropped`` matters too: A4 step 5's success criterion 6
    reads it out of the database and calls a reading in the hundreds a STOP.

    Out-of-band levels are what make ``dropped`` non-zero. ``base_tick`` is
    ``mid_tick - 512``, so at a mid of 20,000 the band is 19,488 to 20,511 and
    anything past it is counted rather than clamped (A-D8).
    """
    from booksmart import main

    rows: list[tuple[str, dict]] = []
    writer = SimpleNamespace(add=lambda table, row: rows.append((table, row)))

    two_levels_one_dropped = encode_column(
        epoch_ms=0,
        mid_tick=20_000,
        levels=[(0, 20_000, 7), (1, 20_001, 3), (1, 20_600, 5)],
        tier=2,
    )
    three_levels_two_dropped = encode_column(
        epoch_ms=0,
        mid_tick=20_000,
        levels=[
            (0, 19_990, 11),
            (0, 20_000, 7),
            (1, 20_001, 3),
            (1, 20_600, 5),
            (0, 19_000, 9),
        ],
        tier=3,
    )

    emit = main._heatmap_emit(writer, "GCZ6")
    emit(two_levels_one_dropped, 1_700_000_000_000, 2)
    emit(three_levels_two_dropped, 1_700_000_016_000, 3)

    assert len(rows) == 2
    for (table, row), frame, tier, ts_ms in (
        (rows[0], two_levels_one_dropped, 2, 1_700_000_000_000),
        (rows[1], three_levels_two_dropped, 3, 1_700_000_016_000),
    ):
        decoded = decode_column(frame)
        assert table == "heatmap_columns"
        assert row["frame"] == frame
        assert row["instrument"] == "GCZ6"
        assert row["tier"] == tier
        # Vacuous here, and deliberately left that way: both frames are at the
        # codec default. The arm below is where the width is pinned.
        assert row["band_ticks"] == decoded.row_count
        assert row["level_count"] == decoded.level_count
        assert row["dropped"] == decoded.dropped
        assert row["ts"].timestamp() == pytest.approx(ts_ms / 1000.0)

    # The two rows disagree on all three of the columns that were vacuous, so
    # no single hardcoded value can satisfy both.
    assert rows[0][1]["level_count"] != rows[1][1]["level_count"]
    assert rows[0][1]["dropped"] != rows[1][1]["dropped"]
    assert rows[0][1]["ts"] != rows[1][1]["ts"]
    # And neither row's ts is the frame's own stamp, which is the epoch.
    assert decode_column(two_levels_one_dropped).epoch_ms == 0


def test_the_stored_band_is_each_frames_own_width() -> None:
    """One narrow row and one wide row, so no constant satisfies both.

    The band is a per-product spec value, so the archive holds whatever width
    the frame in hand declares and ``band_ticks`` is the index saying which
    one a row's bytes are in. The arm above cannot pin that: both frames sit
    at the codec default, so asserting the default is vacuous there and
    writing the module constant back into ``_heatmap_emit`` passes it.
    """
    from booksmart import main

    rows: list[tuple[str, dict]] = []
    writer = SimpleNamespace(add=lambda table, row: rows.append((table, row)))

    narrow = encode_column(
        epoch_ms=0, mid_tick=20_000, levels=[(0, 20_000, 7)], row_count=1024
    )
    wide = encode_column(
        epoch_ms=0, mid_tick=20_000, levels=[(0, 20_000, 7)], row_count=2048
    )

    emit = main._heatmap_emit(writer, "GCZ6")
    emit(narrow, 1_700_000_000_000, 0)
    emit(wide, 1_700_000_001_000, 0)

    assert [row["band_ticks"] for _, row in rows] == [
        decode_column(narrow).row_count,
        decode_column(wide).row_count,
    ]
    # The two disagree, which is what the arm above cannot do at one width.
    assert rows[0][1]["band_ticks"] != rows[1][1]["band_ticks"]


def test_the_stored_band_counts_ticks_and_not_rows() -> None:
    """DQ6. The column is named ``band_ticks`` and since D557 a row is not a tick.

    Both frames declare the same ``row_count``, so the width cannot separate
    them and the arm above passes with the quantum ignored. What differs is how
    many ticks the band spans, which is what A5's reader lays a price axis from.
    """
    from booksmart import main

    rows: list[tuple[str, dict]] = []
    writer = SimpleNamespace(add=lambda table, row: rows.append((table, row)))

    one_tick_rows = encode_column(
        epoch_ms=0, mid_tick=20_000, levels=[(0, 20_000, 7)], row_count=1024
    )
    four_tick_rows = encode_column(
        epoch_ms=0,
        mid_tick=20_000,
        levels=[(0, 20_000, 7)],
        row_count=1024,
        price_per_row=4,
    )

    emit = main._heatmap_emit(writer, "GCZ6")
    emit(one_tick_rows, 1_700_000_000_000, 0)
    emit(four_tick_rows, 1_700_000_001_000, 0)

    stored = [row["band_ticks"] for _, row in rows]
    assert stored == [1024, 4096], (
        f"band_ticks is row_count times the frame's own quantum, got {stored}"
    )

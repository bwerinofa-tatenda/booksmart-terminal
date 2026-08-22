"""Phase 2 step 2.3: the HEAT_COLUMN topic and its one-slot per-client mailbox.

Six arms. The plan asks for seven; the seventh,
``test_a_one_second_clock_jump_emits_one_column``, was written by part A and
lives at ``tests/heatmap/test_sampler.py:138`` with a stronger sibling beside
it, so it is discharged there rather than duplicated here. Duplicating it would
put two tests on one behaviour and make the mutation ambiguous.

Arm 5 is the plan's ``test_sample_is_not_called_with_zero_subscribers`` moved
one layer down, per D345. With a single sampler the store consumer needs the
sample whether or not a client is watching, so the assertion is unsatisfiable
where the plan puts it. D23's gate is on the live emit, which is where step 2.4a
already puts it, and the cost D23 exists to avoid is carried by
``HEATMAP_LIVE_ENABLED`` at the sampler's start rather than per frame.
"""

from __future__ import annotations

import asyncio
import json
import logging
from collections import deque
from dataclasses import dataclass, field

import pytest

from booksmart.config import WebSocketAuthConfig
from booksmart.core.event_bus import EventBus
from booksmart.heatmap.column import decode_header, encode_column
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.server import (
    TOPIC_FILTER_BYPASS,
    VALID_TOPICS,
    WebSocketServer,
    _QueuedOutboundMessage,
)


def _frame(epoch_ms: int) -> bytes:
    """One real BKH2 frame, identifiable by its epoch."""
    return encode_column(
        epoch_ms=epoch_ms,
        mid_tick=400,
        levels=[(0, 399, 7), (1, 401, 11)],
    )


@dataclass(eq=False)
class FakeWebSocket:
    remote_address: tuple[str, int] = ("127.0.0.1", 8765)
    subprotocol: str | None = None
    sent_messages: list[str | bytes] = field(default_factory=list)

    async def send(self, message: str | bytes) -> None:
        self.sent_messages.append(message)


def _make_server() -> WebSocketServer:
    return WebSocketServer(
        EventBus(),
        port=0,
        auth_config=WebSocketAuthConfig(
            passphrase_hash=ws_auth.hash_passphrase("test-pass"),
            secret="test-secret-0123456789abcdef0123456789abcdef",
        ),
    )


def _attach(
    server: WebSocketServer,
    websocket: FakeWebSocket,
    *,
    topics: list[str] | None,
) -> None:
    """Attach a client WITHOUT a drain task, so the mailboxes can be inspected."""
    server._clients.add(websocket)
    server._client_formats[websocket] = "binary"
    server._client_hot[websocket] = deque(maxlen=server._outbound_queue_size)
    server._client_control[websocket] = deque()
    server._client_replay[websocket] = deque()
    server._client_wakeups[websocket] = asyncio.Event()
    server._client_heat[websocket] = None
    server._client_heat_evictions[websocket] = 0
    if topics is not None:
        server._client_topics[websocket] = frozenset(topics)


async def test_heat_frames_are_topic_filtered() -> None:
    """A client that did not subscribe to HEAT_COLUMN receives no column."""
    server = _make_server()
    watcher = FakeWebSocket()
    bystander = FakeWebSocket()
    _attach(server, watcher, topics=["HEAT_COLUMN"])
    _attach(server, bystander, topics=["TRADE"])

    server.broadcast_heat_column(_frame(1_750_000_000_000))

    assert server._client_heat[watcher] is not None
    assert server._client_heat[bystander] is None


async def test_a_client_that_never_subscribed_receives_no_column() -> None:
    """M1 and M3. The bystander above uses topics=["TRADE"], which is the case
    that already worked. The case that did not is topics=None.

    ``_topics_allow`` returns True for a client with no recorded topic set, by
    a documented back-compat rule, and every client starts that way:
    ``ConnectionManager.ts:126`` only sends a subscribe once ``desiredTopics``
    is non-empty, so on a page that never calls ``replaceTopics`` the window is
    the whole connection. ``has_heat_subscribers`` already refuses to count
    such a client and its docstring says why; the delivery side did not match
    it. So one console socket subscribing to HEAT_COLUMN, which is exactly how
    Step 2.8's browser check is performed, started 20 binary frames a second at
    every dashboard still inside that window, on both subprotocols, where a
    JSON client cannot parse them.

    The second assertion is M3's, and it is what kills the natural wrong
    implementation of ``has_heat_subscribers`` (``any(self._topics_allow(c,
    HEAT_EVENT_TYPE) for c in self._clients)``), which is the hazard the
    method's own docstring names.
    """
    server = _make_server()
    watcher = FakeWebSocket()
    never_subscribed = FakeWebSocket()
    _attach(server, watcher, topics=["HEAT_COLUMN"])
    _attach(server, never_subscribed, topics=None)

    server.broadcast_heat_column(_frame(1_750_000_000_000))

    assert server._client_heat[watcher] is not None
    assert server._client_heat[never_subscribed] is None
    assert server._client_heat_evictions[never_subscribed] == 0


async def test_a_lone_unsubscribed_client_does_not_open_the_gate() -> None:
    """M3's other half, and the control that keeps the arm above honest.

    Without this, ``has_heat_subscribers`` returning False for every input
    satisfies the assertion above by shutting the stream off entirely.
    """
    server = _make_server()
    never_subscribed = FakeWebSocket()
    _attach(server, never_subscribed, topics=None)

    assert not server.has_heat_subscribers()

    watcher = FakeWebSocket()
    _attach(server, watcher, topics=["HEAT_COLUMN"])

    assert server.has_heat_subscribers()


async def test_a_departing_client_stops_subscribing_before_it_loses_its_mailbox() -> None:
    """N7. The heat branch carries ``if websocket not in self._client_heat: return``
    and that guard is unreachable, so its mutant survives.

    Mutation run of 2026-08-21, whole heat suite: deleting the guard changed
    nothing. It cannot fire from ``broadcast_heat_column`` because teardown runs
    with no await in it and ``_enqueue_for_client`` never awaits, so the window
    where a client still holds the topic but has lost the mailbox is real and
    unobservable. An unpinned guard reads as protection and is not.

    Deleting it makes correctness rest on the teardown staying await-free, which
    is a coupling to a distant function that nothing states or checks. So this
    pins the property that makes the deletion safe on its own terms: at the
    instant the mailbox is dropped, this client is no longer counted as a heat
    subscriber. Order the pops the other way and there is a point inside the
    teardown where ``has_heat_subscribers`` is True and the mailbox is already
    gone, which is precisely the KeyError the guard was catching, and it would
    take the column stream down for every OTHER client with it.

    Observed from inside ``_client_heat.pop`` because that is the only vantage
    point that can see the intermediate state at all.
    """
    server = _make_server()
    websocket = FakeWebSocket()
    _attach(server, websocket, topics=["HEAT_COLUMN"])

    subscribed_at_mailbox_drop: list[bool] = []

    class _Watched(dict):
        def pop(self, key, *args):
            subscribed_at_mailbox_drop.append(server.has_heat_subscribers())
            return super().pop(key, *args)

    server._client_heat = _Watched(server._client_heat)

    server._forget_client(websocket)

    assert subscribed_at_mailbox_drop == [False], (
        "the mailbox was dropped while this client still counted as a heat "
        "subscriber, so a broadcast landing in that window would KeyError"
    )
    assert websocket not in server._client_topics
    assert websocket not in server._client_heat


async def test_heat_topic_is_registered() -> None:
    """An unregistered topic name rejects the WHOLE subscribe request.

    A dev route asking for an unregistered HEAT_COLUMN would be refused, fall
    through to the no-set case, and then receive every other stream while the
    heatmap still rendered. It works, which is the worst available symptom.
    """
    assert "HEAT_COLUMN" in VALID_TOPICS

    server = _make_server()
    websocket = FakeWebSocket()
    _attach(server, websocket, topics=None)

    await server._handle_subscribe(websocket, {"topics": ["HEAT_COLUMN"]}, req_id=1)

    # An authenticated session's drain task owns every send, so the reply is
    # routed through the control queue rather than straight to the socket.
    reply = json.loads(server._client_control[websocket][-1].message)
    assert reply["ok"] is True, reply
    assert server._client_topics[websocket] == frozenset({"HEAT_COLUMN"})


def test_heat_never_enters_a_replay_registry() -> None:
    """The column is live-only. A replayed heat frame is a stale wall.

    This arm is GREEN before step 2.4 and that is not a free pass: it asserts
    an absence, so nothing can make it red until the type exists. Its evidence
    is the mutation, not the run. Registering HEAT_COLUMN in any one of the four
    registries at step 2.4 kills it, and no other arm here notices.
    """
    server = _make_server()

    assert "HEAT_COLUMN" not in WebSocketServer._LATEST_ONLY_TYPES
    assert "HEAT_COLUMN" not in WebSocketServer._HISTORY_TYPES
    assert "HEAT_COLUMN" not in server._history_buffers
    assert "HEAT_COLUMN" not in TOPIC_FILTER_BYPASS


async def test_heat_does_not_evict_the_trade_tape() -> None:
    """300 columns must not push a queued TRADE out of the hot deque.

    The hot deque is bounded and drops oldest-first, so heat sharing it would
    make a 20 Hz stream silently delete the tape of a client that stalled for
    thirteen seconds.
    """
    server = _make_server()
    websocket = FakeWebSocket()
    _attach(server, websocket, topics=["TRADE", "HEAT_COLUMN"])

    server._enqueue_for_client(
        websocket,
        _QueuedOutboundMessage(event_type="TRADE", hot=True, message='{"t":1}'),
    )
    for i in range(300):
        server.broadcast_heat_column(_frame(1_750_000_000_000 + i * 50))

    assert [m.event_type for m in server._client_hot[websocket]] == ["TRADE"]


async def test_live_emit_is_not_called_with_zero_subscribers() -> None:
    """D23: with nobody watching, the fan-out does not run at all.

    This is a short circuit, not the topic filter. The filter would reject the
    frame INSIDE _enqueue_for_client, which means the per-client work already
    happened; D23 exists so the live process does no per-client work for a dev
    route nobody has open.
    """
    server = _make_server()
    websocket = FakeWebSocket()
    _attach(server, websocket, topics=["TRADE"])

    calls: list[str] = []
    original = server._enqueue_for_client

    def spy(ws, queued_message) -> None:
        calls.append(queued_message.event_type)
        original(ws, queued_message)

    server._enqueue_for_client = spy  # type: ignore[method-assign]

    server.broadcast_heat_column(_frame(1_750_000_000_000))

    assert calls == []


async def test_the_trade_tape_is_sent_even_while_columns_keep_arriving() -> None:
    """M4. Heat drains LAST, and nothing pinned that: draining it FIRST passed
    the whole suite.

    The ordering is load-bearing and `_drain_client_queue`'s own docstring says
    why. Once per-send latency is above 50 ms the one-slot mailbox is refilled
    between every two sends, so a heat-first loop never reaches the hot deque and
    the trade tape is starved for as long as the client stays slow. That is the
    exact failure ``test_heat_does_not_evict_the_trade_tape`` above is written to
    prevent, and it cannot see this one, because it inspects the QUEUE and never
    runs the drain.

    So this arm runs the real drain against a socket that is slow and that
    refills the mailbox on every send, which is what a 20 Hz producer does to a
    client sending slower than 50 ms a frame. The refill is deliberately
    unbounded: bound it, and a heat-first loop eventually runs out of columns
    and delivers the trade anyway, which is the assertion passing for a reason
    that has nothing to do with the ordering.
    """
    server = _make_server()
    sent: list[str | bytes] = []

    class _SlowSocket:
        """Slow enough that the mailbox refills between two sends."""

        remote_address = ("127.0.0.1", 8765)
        subprotocol = None

        async def send(self, message: str | bytes) -> None:
            sent.append(message)
            server.broadcast_heat_column(_frame(1_750_000_000_000 + len(sent)))
            await asyncio.sleep(0.01)

    websocket = _SlowSocket()
    _attach(server, websocket, topics=["TRADE", "HEAT_COLUMN"])
    server._client_formats[websocket] = "json"

    server._enqueue_for_client(
        websocket,
        _QueuedOutboundMessage(event_type="TRADE", hot=True, message='{"t":1}'),
    )
    server.broadcast_heat_column(_frame(1_750_000_000_000))

    task = asyncio.create_task(server._drain_client_queue(websocket))
    try:
        await asyncio.sleep(0.2)
    finally:
        task.cancel()
        await asyncio.gather(task, return_exceptions=True)

    assert '{"t":1}' in sent, (
        "the trade tape was never sent: a column refilled the mailbox between "
        f"every two sends and starved it across {len(sent)} sends"
    )
    assert sent[0] == '{"t":1}', "control, then replay, then hot, then heat"


async def test_heat_mailbox_keeps_the_newest() -> None:
    """Three columns into a stalled client leaves the THIRD, not the first.

    Newest-wins on the wire: handing a slow client a backlog of stale columns
    is worse than handing it the current one. A FIFO deque would deliver 1, 2,
    3 in that order, which is the opposite rule.
    """
    server = _make_server()
    websocket = FakeWebSocket()
    _attach(server, websocket, topics=["HEAT_COLUMN"])

    for i in (1, 2, 3):
        server.broadcast_heat_column(_frame(1_750_000_000_000 + i))

    queued = server._client_heat[websocket]
    assert queued is not None
    assert decode_header(queued.message).epoch_ms == 1_750_000_000_003
    assert server._client_heat_evictions[websocket] == 2


async def test_a_pending_column_is_dropped_when_heat_leaves_the_topic_set() -> None:
    """Codex council leg, minor 1. A queued column outlives the subscription.

    ``_enqueue_for_client`` filters on the topic set as it stands at enqueue,
    and the mailbox then holds that column until the drain wakes. A
    ``subscribe`` arriving in between runs on the read loop, a different task,
    so it replaces the topic set while the column is still in the slot and the
    drain sends it afterwards. That is one binary frame after the client asked
    for no more, which is the same failure M1 closed from the other end: a JSON
    client cannot parse it, and this one is worse in that the client did
    everything right.
    """
    server = _make_server()
    websocket = FakeWebSocket()
    _attach(server, websocket, topics=["HEAT_COLUMN", "TRADE"])

    server.broadcast_heat_column(_frame(1_750_000_000_000))
    assert server._client_heat[websocket] is not None, "nothing queued to drop"

    await server._handle_subscribe(websocket, {"topics": ["TRADE"]}, req_id=1)

    assert server._client_heat[websocket] is None


async def test_a_pending_column_survives_a_subscribe_that_keeps_heat() -> None:
    """The control, and the arm that stops the fix being "clear on subscribe".

    A client narrowing an unrelated topic still wants its column. Dropping the
    slot on every subscribe would pass the arm above and lose a frame on a
    topic change that has nothing to do with the heatmap.
    """
    server = _make_server()
    websocket = FakeWebSocket()
    _attach(server, websocket, topics=["HEAT_COLUMN", "TRADE"])

    server.broadcast_heat_column(_frame(1_750_000_000_000))

    await server._handle_subscribe(
        websocket, {"topics": ["HEAT_COLUMN", "SVI"]}, req_id=2
    )

    queued = server._client_heat[websocket]
    assert queued is not None
    assert decode_header(queued.message).epoch_ms == 1_750_000_000_000


async def test_a_rejected_subscribe_leaves_the_pending_column_alone() -> None:
    """The second control. ``_handle_subscribe`` documents that an unknown topic
    rejects the WHOLE request and leaves the current set untouched, so a drop
    placed before that validation would discard a column for a client whose
    subscription never changed.
    """
    server = _make_server()
    websocket = FakeWebSocket()
    _attach(server, websocket, topics=["HEAT_COLUMN"])

    server.broadcast_heat_column(_frame(1_750_000_000_000))

    await server._handle_subscribe(websocket, {"topics": ["NOT_A_TOPIC"]}, req_id=3)

    assert server._client_topics[websocket] == frozenset({"HEAT_COLUMN"})
    assert server._client_heat[websocket] is not None


# --- the eviction counter has to leave the process -------------------------
#
# ``_client_heat_evictions`` is incremented at ``server.py:927`` and read by
# nothing outside this file. Its own comment at ``:392`` says the count "is kept
# so a slow client is measurable rather than merely served late", and a counter
# no production path reads is measurable only from a debugger. S3's bounds table
# asks for "server-side heat evictions: reported, and 0 with one healthy
# client", and ``scripts/probe_column_stream.py`` tells its reader to get the
# number from a product log line, because a probe that runs no server cannot
# produce it.
#
# The three arms below pin the three separate things that makes true, and each
# one kills a different wrong implementation: log nothing (arm 1), log only when
# non-zero (arm 1), log the wrong total (arm 2), log per eviction (arm 3).

_SERVER_LOGGER = "booksmart.websocket.server"
_EVICTION_KEY = "websocket.heat_evictions"


def _eviction_lines(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [
        record.getMessage()
        for record in caplog.records
        if record.getMessage().startswith(_EVICTION_KEY)
    ]


async def test_a_healthy_client_reports_zero_evictions_when_it_leaves(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """The departure line is UNCONDITIONAL, so zero is a positive record.

    This is the arm S3 needs and it is the one that is easy to get wrong. A
    line emitted only when the count is non-zero makes "no evictions" and "the
    line was refactored away" the same observation: an empty grep, read as a
    pass. The bound is "reported, and 0", not "nothing was reported", so a
    healthy run has to leave ``total=0`` behind in the log to be checkable.
    """
    server = _make_server()
    websocket = FakeWebSocket()
    _attach(server, websocket, topics=["HEAT_COLUMN"])

    server.broadcast_heat_column(_frame(1_750_000_000_000))
    # What a healthy client does: the drain empties the slot before the next
    # column lands, so nothing is ever overwritten.
    server._client_heat[websocket] = None

    with caplog.at_level(logging.INFO, logger=_SERVER_LOGGER):
        server._forget_client(websocket)

    lines = _eviction_lines(caplog)
    assert len(lines) == 1, f"expected exactly one departure line, got {lines}"
    assert "total=0" in lines[0], lines[0]


async def test_the_eviction_total_reaches_the_log_when_the_client_leaves(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """Three columns into a stalled client is two evictions, and the log says 2.

    ``test_heat_mailbox_keeps_the_newest`` above already pins the counter's
    arithmetic by reading the attribute directly. This pins that the number
    survives the process, which is the half that did not exist: ``_forget_client``
    popped the entry and the count went with it.
    """
    server = _make_server()
    websocket = FakeWebSocket()
    _attach(server, websocket, topics=["HEAT_COLUMN"])

    for i in (1, 2, 3):
        server.broadcast_heat_column(_frame(1_750_000_000_000 + i))

    with caplog.at_level(logging.INFO, logger=_SERVER_LOGGER):
        server._forget_client(websocket)

    # The departure line specifically. caplog's handler is installed for the
    # whole test rather than only inside the block above, so the first
    # eviction's state=started warning is in the record list too, and this
    # client is slow by construction so it has one.
    departures = [line for line in _eviction_lines(caplog) if "total=" in line]
    assert len(departures) == 1, f"expected exactly one departure line, got {departures}"
    assert "total=2" in departures[0], departures[0]


async def test_the_first_eviction_is_logged_once_while_the_client_is_still_slow(
    caplog: pytest.LogCaptureFixture,
) -> None:
    """A slow client is visible DURING the run, and costs exactly one line.

    The departure line alone would be too late for the case the counter exists
    to serve: a dashboard left open for a day never departs, so a client
    shedding columns right now would be recorded only after it stops mattering.
    The 0 -> 1 transition fires once per client per connection, so it needs no
    throttle; logging every eviction would put 20 lines a second into the log
    for exactly the client that is already struggling.
    """
    server = _make_server()
    websocket = FakeWebSocket()
    _attach(server, websocket, topics=["HEAT_COLUMN"])

    with caplog.at_level(logging.INFO, logger=_SERVER_LOGGER):
        # Two columns into an undrained mailbox is exactly ONE eviction, and it
        # announces itself there. Asserting only at five would let the line fire
        # on the second eviction instead of the first and still count one, which
        # is a client that sheds a column and says nothing.
        for i in (0, 1):
            server.broadcast_heat_column(_frame(1_750_000_000_000 + i))
        assert server._client_heat_evictions[websocket] == 1, "arm precondition"
        started_at_one = [
            line for line in _eviction_lines(caplog) if "state=started" in line
        ]
        assert len(started_at_one) == 1, (
            f"the FIRST eviction is the one that announces, got {started_at_one}"
        )

        for i in range(2, 6):
            server.broadcast_heat_column(_frame(1_750_000_000_000 + i))

    started = [line for line in _eviction_lines(caplog) if "state=started" in line]
    assert len(started) == 1, (
        f"five evictions should announce themselves once, not {len(started)} times: "
        f"{started}"
    )

"""The doubles in this package must accept what production sends the real type.

A double for a type we do not own encodes a belief about someone else's API,
and it keeps passing when their next release breaks us. The honest antidote is
to run the same assertions against the fake and the real thing.

For the client and the connection that needs a broker and a socket, which a
small test may not have, so those assertions are structural: every call
production actually makes must bind against both signatures, and every
attribute it reads must exist on both. The database session is the exception
and gets a behavioural arm, because what the service does with a session is
ours and needs no infrastructure to run.

Call shapes below are transcribed from the call sites, not invented. Change a
call site and the arm that covers it should change with it.
"""

from __future__ import annotations

import importlib.util
import inspect
import warnings
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from sqlalchemy.ext.asyncio import AsyncSession
from structlog.testing import capture_logs

from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import MonitoringService
from fakes.monitoring_db import monitoring_db
from fakes.nats_client import FakeNatsClient
from fakes.ws_connection import FakeWebSocket

# `websockets.legacy` warns on import; server.py:23 imports from it anyway, and
# the contract is against what production uses, not what we wish it used.
with warnings.catch_warnings():
    warnings.simplefilter("ignore", DeprecationWarning)
    from websockets.server import WebSocketServerProtocol

nats_client_module = pytest.importorskip("nats.aio.client", reason="nats-py not installed")
RealNatsClient = nats_client_module.Client


def _handler(msg):  # a stand-in for the bound method every call site passes
    raise AssertionError("never invoked; only bound against a signature")


NATS_CALLS = [
    ("subscribe", ("rithmic.status",), {"cb": _handler}, "nats_feed.py:408"),
    ("subscribe", ("rithmic.front_month.>",), {"cb": _handler}, "nats_feed.py:413"),
    (
        "subscribe",
        ("rithmic.trade.GCM6.COMEX",),
        {"cb": _handler, "pending_msgs_limit": 8, "pending_bytes_limit": 16},
        "nats_feed.py:478 and :710",
    ),
    ("publish", ("rithmic.command", b"{}"), {}, "nats_feed.py:495"),
    ("drain", (), {}, "nats_feed.py:431"),
]

WS_CALLS = [
    ("send", ("a json string",), {}, "server.py:683"),
    ("send", (b"BKH2 frame bytes",), {}, "server.py:677"),
]


def _binds(owner, method_name, args, kwargs) -> str | None:
    """None when the call binds, else why it did not."""
    member = getattr(owner, method_name, None)
    if member is None:
        return f"{owner.__name__} has no {method_name!r}"
    try:
        inspect.signature(member).bind(None, *args, **kwargs)
    except TypeError as exc:
        return str(exc)
    return None


@pytest.mark.parametrize(
    ("method", "args", "kwargs", "site"),
    NATS_CALLS,
    ids=[f"{m}@{s}" for m, _, _, s in NATS_CALLS],
)
def test_the_feed_calls_bind_against_the_real_client_and_the_fake(method, args, kwargs, site):
    real = _binds(RealNatsClient, method, args, kwargs)
    fake = _binds(FakeNatsClient, method, args, kwargs)

    assert real is None, (
        f"{site} calls {method}() in a shape nats-py no longer accepts: {real}. "
        "Production is broken against the installed client, not just the fake."
    )
    assert fake is None, (
        f"FakeNatsClient.{method}() has drifted from the call at {site}: {fake}. "
        "The real client accepts this call; the fake does not, so every test "
        "using it is exercising a shape production never sends."
    )


@pytest.mark.parametrize(
    ("method", "args", "kwargs", "site"),
    WS_CALLS,
    ids=[f"{m}@{s}" for m, _, _, s in WS_CALLS],
)
def test_the_server_calls_bind_against_the_real_connection_and_the_fake(
    method, args, kwargs, site
):
    real = _binds(WebSocketServerProtocol, method, args, kwargs)
    fake = _binds(FakeWebSocket, method, args, kwargs)

    assert real is None, (
        f"{site} calls {method}() in a shape websockets no longer accepts: {real}."
    )
    assert fake is None, (
        f"FakeWebSocket.{method}() has drifted from the call at {site}: {fake}."
    )


@pytest.mark.parametrize("attribute", ["is_connected"])
def test_attributes_the_feed_reads_exist_on_the_real_client_and_the_fake(attribute):
    """`is_connected` is read at nats_feed.py:387 and eight other sites."""
    assert hasattr(RealNatsClient, attribute), (
        f"nats-py no longer exposes {attribute!r} on Client; the feed reads it"
    )
    assert attribute in FakeNatsClient().__dict__ or hasattr(FakeNatsClient, attribute), (
        f"FakeNatsClient exposes no {attribute!r}, so a test reading it sees "
        "an AttributeError where production sees a value"
    )


def test_is_connected_is_a_property_on_the_real_client_and_settable_on_the_fake():
    """A known, deliberate divergence, pinned so it stays deliberate.

    The real client computes `is_connected`; the fake stores it, because
    `drain()` has to flip it. Production only ever reads it, so the divergence
    is invisible to it. If nats-py ever makes it settable, the fake can stop
    being special and this arm is what says so.
    """
    assert isinstance(
        inspect.getattr_static(RealNatsClient, "is_connected"), property
    ), "nats-py changed is_connected from a property; the fake's plain attribute may now match"

    client = FakeNatsClient()
    assert client.is_connected is True
    client.is_connected = False
    assert client.is_connected is False


async def test_a_positional_callback_is_refused_by_the_fake_as_it_would_be_by_a_broker():
    """subscribe()'s second positional parameter is `queue`, not `cb`.

    Before the fake carried the real parameter order, `subscribe(subject, cb)`
    written positionally recorded a working subscription in tests and silently
    became a queue-group name against a real broker.
    """
    bound = inspect.signature(RealNatsClient.subscribe).bind(None, "subj", _handler)
    assert bound.arguments.get("queue") is _handler, (
        "nats-py moved `queue` out of the second position; the fake's ordering "
        "was copied from it and needs re-deriving"
    )

    with pytest.raises(TypeError, match="needs cb="):
        await FakeNatsClient().subscribe("subj", _handler)


def test_subprotocol_is_absent_from_the_real_connection_class():
    """Why server.py:605 reads it as getattr(websocket, "subprotocol", None).

    websockets sets it in WebSocketCommonProtocol.__init__, so it exists on an
    instance and not on the class. If it ever becomes a class attribute the
    defensive read can be simplified, and this arm is the notice.
    """
    assert not hasattr(WebSocketServerProtocol, "subprotocol"), (
        "websockets now exposes subprotocol on the class; server.py:605 can drop "
        "its getattr default, and FakeWebSocket's plain attribute is now a match"
    )
    assert hasattr(FakeWebSocket(), "subprotocol"), (
        "FakeWebSocket lost subprotocol; server.py:605 would then read None for "
        "every client and never select the binary path"
    )


def test_remote_address_is_indexable_on_the_fake():
    """server.py:1405 does `websocket.remote_address[0]`, so a bare string passes."""
    assert hasattr(WebSocketServerProtocol, "remote_address")
    assert FakeWebSocket().remote_address[0] == "127.0.0.1"


# Transcribed from service.py, where each is called as `session.<member>`.
SESSION_MEMBERS = ["add", "add_all", "begin_nested", "execute", "flush", "rollback"]


@pytest.mark.parametrize("member", SESSION_MEMBERS)
def test_the_session_double_carries_every_member_the_service_calls(member):
    real = hasattr(AsyncSession, member)
    assert real, (
        f"SQLAlchemy no longer exposes AsyncSession.{member}; the monitoring "
        "service calls it, so production is broken against the installed "
        "version and not only the double"
    )
    with monitoring_db() as session:
        assert hasattr(session, member), (
            f"the shared session double has no {member!r}, so a collector "
            "calling it raises where production would not"
        )


def test_the_session_double_refuses_a_member_the_real_session_lacks():
    """An unconstrained double answers every name, including a wrong one.

    `query()` is the sync Session API of SQLAlchemy 1.x and is absent from
    AsyncSession, so it is the mistake this actually prevents: a test written
    against it passes, records a call, and asserts on a method production could
    never reach. A double for a type we do not own has to refuse what the real
    type refuses, or it is a second implementation nobody checks.
    """
    assert not hasattr(AsyncSession, "query"), (
        "SQLAlchemy added AsyncSession.query; pick another absent member, "
        "because this arm can no longer tell a constrained double from a bare one"
    )
    with monitoring_db() as session, pytest.raises(AttributeError):
        getattr(session, "query")  # noqa: B009 - the access IS the subject here


def _monitoring_feed():
    """The feed is ours, so its double stays local; only the session is shared."""
    feed = MagicMock()
    type(feed).__name__ = "NatsFeed"
    feed.is_connected = MagicMock(return_value=True)
    feed.last_tick_age_seconds = MagicMock(return_value=0.05)
    feed.seconds_since_subscribe = MagicMock(return_value=None)
    feed.get_status = MagicMock(
        return_value={"connected": True, "bridge.state": "STREAMING"}
    )
    return feed


def _row_derived(gauge_key: str) -> bool:
    """True for a gauge the cycle publishes only when a query returned a row."""
    return gauge_key in {
        "db.pgdata_bytes",
        "db.tape_live_age_seconds",
        "db.bars_age_seconds",
    } or gauge_key.startswith("db.hypertable_size.")


async def test_the_session_double_serves_every_read_a_collect_cycle_makes():
    """The one double here whose consumer is ours, so parity can be behavioural.

    Two properties, and a mutation pass is what found the second one missing.
    Every read sits behind its own `except Exception: logger.warning(...,
    exc_info=True)`, so a session that satisfies nothing fails no test: it
    leaves every database gauge dark, in six modules that are green about
    something else. But a bare MagicMock does not error at all, because
    `float(MagicMock())` is 1.0, so instead of going dark those gauges each
    carry a fabricated value. A double that stops erroring can start lying,
    and only the second check below can tell the two apart.
    """
    registry = MetricsRegistry()
    svc = MonitoringService(
        bot=AsyncMock(), registry=registry, feed=_monitoring_feed()
    )

    with (
        monitoring_db(market_open=True) as session,
        patch("booksmart.monitoring.service.datetime") as clock,
        capture_logs() as logs,
    ):
        clock.now.return_value = datetime(2026, 7, 27, 18, 0, tzinfo=timezone.utc)
        await svc._collect_cycle()

    assert session.execute.call_count > 0, (
        "the cycle never reached the session, so this arm proves nothing about "
        "the double. Something above the database reads now short-circuits."
    )

    failed = sorted({entry["event"] for entry in logs if entry.get("exc_info")})
    assert not failed, (
        f"{len(failed)} kinds of read failed against the shared arrangement and "
        f"every one was swallowed: {failed}. Expected none. The tests using it "
        "stay green with those gauges dark, so the double is not evidence of "
        "anything the service does against a real session."
    )

    gauges = {f"{p.component}.{p.metric_name}" for p in registry.flush()}
    assert "db.healthy" in gauges, (
        "the database collector published no gauge at all, so the check below "
        "would pass whatever the double returned. Either the collector stopped "
        "publishing db.healthy or these keys are no longer read this way."
    )

    fabricated = sorted(key for key in gauges if _row_derived(key))
    assert not fabricated, (
        f"the double answers every query with no rows, yet the cycle published "
        f"{fabricated}. Expected those gauges dark, because the service sets "
        "each one only inside an `is not None` branch. A MagicMock result "
        "satisfies float() with 1.0, so this is what a lying double looks like."
    )


async def test_the_arrangement_reports_a_fixed_disk_rather_than_the_hosts():
    """A small test may not read the machine it runs on.

    The arrangement pointed `_PGDATA_VOLUME_PATH` at `tempfile.gettempdir()`,
    which exists, so `shutil.disk_usage` succeeded and every module using this
    fake published the developer's own free space as a gauge. It passes on a
    laptop and says nothing, and it is a wall-clock-shaped dependency on a
    different axis: the value changes between two runs of the same test.

    The hermetic technique was already in the tree at
    tests/test_monitoring.py:1356 and simply had not reached the shared fake.
    """
    registry = MetricsRegistry()
    svc = MonitoringService(bot=AsyncMock(), registry=registry, feed=_monitoring_feed())

    with (
        monitoring_db(market_open=True),
        patch("booksmart.monitoring.service.datetime") as clock,
    ):
        clock.now.return_value = datetime(2026, 7, 27, 18, 0, tzinfo=timezone.utc)
        await svc._collect_cycle()

    published = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}
    assert "db.pgdata_free_bytes" in published, (
        "the cycle published no free-space gauge, so this arm cannot tell a "
        "fixed disk from the host's. Either the collector stopped publishing it "
        "or disk_usage now raises against the arrangement."
    )
    assert published["db.pgdata_free_bytes"] == float(300 * 1024**3), (
        f"db.pgdata_free_bytes is {published['db.pgdata_free_bytes']:.0f}, not the "
        f"{float(300 * 1024**3):.0f} the arrangement fixes. A value that is not "
        "the arranged one is this host's real free space, which makes every "
        "small test using this fake read the machine it runs on."
    )


def test_the_fakes_package_resolves_inside_this_repository():
    """`tests` is a package in site-packages here, so the prefix must be `fakes`.

    async_rithmic and eventkit each ship a top-level `tests` package, and a
    regular package beats a namespace portion wherever it sits on sys.path.
    A third-party `fakes` would shadow this one exactly as silently.
    """
    spec = importlib.util.find_spec("fakes")
    assert spec is not None and spec.origin is not None, "the fakes package is not importable"

    resolved = Path(spec.origin).resolve()
    expected = Path(__file__).resolve().parent / "__init__.py"
    assert resolved == expected, (
        f"`import fakes` resolves to {resolved}, not this repository's "
        f"{expected}. Something on sys.path is shadowing the shared doubles."
    )

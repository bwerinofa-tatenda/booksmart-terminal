"""D11: what every connected client is told when the contract rolls.

Phase 4 of ``docs/gc-roll-volume-crossover-plan-2026-07-23.md``. The plan chose a
fresh HELLO over a new event type, and that choice only works because of two
facts that already hold: ``build_hello`` reads the contract off the
active-instrument provider rather than off a captured argument
(``websocket/hello.py:61``), and HELLO is already in ``TOPIC_FILTER_BYPASS``
(``websocket/server.py:152``) so it reaches clients that subscribed to nothing.

The subject under test is a module-level seam rather than the roll listener
itself. ``_on_instrument_change`` is a closure inside a 6,000-line ``main()``
that no test constructs, so anything left inside it is reachable by nothing;
``_unseed_then_roll`` was extracted from the same closure for the same reason
and says so in its own docstring (``main.py:301``).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

import pytest

from booksmart.core import active_instrument as ai
from booksmart.main import _broadcast_roll_hello


@dataclass
class _FakeWsServer:
    payloads: list[dict] = field(default_factory=list)
    raises: Exception | None = None

    async def broadcast_payload(self, payload: dict) -> None:
        if self.raises is not None:
            raise self.raises
        self.payloads.append(payload)


@dataclass
class _StubProvider:
    """The two things ``build_hello`` asks of the provider, and it asks them apart.

    ``get_symbol`` is the contract, read directly. ``root_symbol`` is read a step
    away, by ``get_active_product`` resolving the product spec off the same
    provider (``products/registry.py:54``), which is what makes a stub carrying
    only the contract raise rather than answer.
    """

    symbol: str
    root_symbol: str = "GC"
    # D13's roll epoch, read directly like ``get_symbol``. None is the answer a
    # provider that has not rolled gives, so it is also the right stub default.
    confirmed_at: datetime | None = None

    def get_symbol(self) -> str:
        return self.symbol


@pytest.fixture
def bound_provider():
    """Bind the global provider and restore it.

    The provider is a module-level singleton shared by every test in the
    process, so a test that rebinds it without restoring leaks a rolled
    contract into thousands of unrelated assertions.
    """
    saved = ai._provider

    def bind(symbol: str) -> None:
        ai.set_active_instrument_provider(_StubProvider(symbol))

    yield bind
    ai._provider = saved


async def test_a_roll_broadcasts_exactly_one_hello():
    ws = _FakeWsServer()

    await _broadcast_roll_hello(ws)

    assert len(ws.payloads) == 1
    assert ws.payloads[0]["eventType"] == "HELLO"


async def test_the_hello_carries_the_contract_the_provider_rolled_to(bound_provider):
    # commit_roll has already moved the provider by the time the change
    # listeners run, so the payload must be built from the provider HERE rather
    # than from anything captured before the roll.
    bound_provider("GCZ6")
    ws = _FakeWsServer()

    await _broadcast_roll_hello(ws)

    assert ws.payloads[0]["data"]["product"]["contract"] == "GCZ6"


async def test_a_second_roll_reports_the_second_contract(bound_provider):
    # Pins that nothing caches the payload across rolls. A HELLO built once and
    # re-sent would pass the guard above and fail here.
    ws = _FakeWsServer()
    bound_provider("GCZ6")
    await _broadcast_roll_hello(ws)
    bound_provider("GCG7")
    await _broadcast_roll_hello(ws)

    assert [p["data"]["product"]["contract"] for p in ws.payloads] == ["GCZ6", "GCG7"]


async def test_no_websocket_server_is_not_an_error():
    # Not defensive padding: the roll listener is registered at main.py:2617 and
    # ws_server is not constructed until main.py:3006, so a roll landing in that
    # window really does see None.
    await _broadcast_roll_hello(None)


def test_the_roll_listener_actually_calls_it():
    """The seam above is worth nothing unless the roll reaches it.

    Every other guard in this file drives ``_broadcast_roll_hello`` directly, so
    all five stay green against a version of ``_on_instrument_change`` that never
    calls it, and D11 would be a function nothing invokes.

    Asserted against the source because ``_on_instrument_change`` is a closure
    inside a ``main()`` some six thousand lines long that no test constructs. The
    same instrument is used for the same reason at
    ``tests/heatmap/test_store_wiring.py`` and ``tests/test_delta_feed_gap.py``.

    The position is asserted too, not only the presence. The HELLO is what makes a
    connected client re-request its history at the new contract, so it has to
    follow the resubscribe and the resets: sent earlier, the client reloads
    against a server still holding the retired contract, which is the state the
    broadcast exists to end.
    """
    import inspect

    from booksmart import main as main_module

    source = inspect.getsource(main_module.main)
    listener = source[source.index("async def _on_instrument_change("):]
    listener = listener[: listener.index("\n    instrument_provider.on_instrument_change(")]

    assert "_broadcast_roll_hello(ws_server)" in listener
    assert listener.index("_broadcast_roll_hello(ws_server)") > listener.index(
        "monitoring.notify_indicator_reset("
    )


async def test_a_failed_broadcast_does_not_reach_the_caller():
    # The roll itself has already happened by this point. Letting the broadcast
    # escape would surface as active_instrument.roll_failed and send the next
    # diagnosis at the wrong half of the problem.
    ws = _FakeWsServer(raises=RuntimeError("no clients"))

    await _broadcast_roll_hello(ws)

    assert ws.payloads == []

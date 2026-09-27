# U15: P6, the alert topic (three commits and a mutation pass)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U15-alert-topic.md`.

**What and why.** U13 stores every monitoring alert that fires in `monitoring_alerts`, and U14
serves those rows as a history domain. Tower's MONITOR page also needs each alert live, so this
unit puts every fired alert on the event bus and sends it to WebSocket clients as a
`MONITORING_ALERT` frame. The frame and the stored row are built from one object, so MONITOR reads
one shape live and on reload. The publish comes after the row is queued and before the Telegram
send, because the send can retry for seconds and can fail; a frame therefore means the rule fired,
not that Telegram took the message. This is a publish on the alert path, so the unit ends with a
mutation pass. It makes three commits, then the pass:

1. **P (prefactor):** a new frozen dataclass, `MonitoringAlertFired`, holds the six fields of a
   fired alert. `_send_monitoring_alert` builds it once and `_record_alert` queues the row from it.
   The row doesn't change and no behaviour changes.
2. **R (red):** the contract lists `MONITORING_ALERT`; the Python contract test gets a fixture;
   new tests pin the frame, its equality with the history row, the replay ring and the topic; a new
   test file pins the service's publish and main's wiring. Five publish tests, 38 websocket tests
   and one kit contract test fail.
3. **G (green):** the service takes the bus and publishes; main passes it; the serializer; the
   server's three registrations (event type, topic, replay ring); the kit's type and mock.
4. **M (mutation, no commit):** twelve single changes to P's and G's code. Each is applied, the
   tests run and must fail, and the change is reverted, leaving the tree clean.

Every change is given below as exact text. Change no other line of these files, and change no other
file: `src/booksmart/monitoring/events.py` (new), `src/booksmart/monitoring/service.py`,
`frontend/contract/ws_contract.json`, `tests/websocket/_events.py`,
`tests/websocket/test_frontend_contract.py`, `tests/websocket/test_new_events.py`,
`tests/websocket/test_replay_persistence.py`, `tests/websocket/test_subscriptions.py`,
`tests/test_monitoring_alert_publish.py` (new), `src/booksmart/main.py`,
`src/booksmart/websocket/serializers.py`, `src/booksmart/websocket/server.py`,
`frontend/packages/kit/src/types/events.ts`,
`frontend/packages/kit/src/services/mock/fixtures/events.ts`.

---

## Step P (prefactor): one object for each fired alert

#### P.1 CREATE `src/booksmart/monitoring/events.py`

```file
"""Monitoring events put on the bus (TD9 item 3)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class MonitoringAlertFired:
    """One monitoring alert that fired: the monitoring_alerts row and the live frame."""

    at: datetime
    instrument: str
    severity: str
    rule: str
    value: float | None
    message: str
```

#### P.2 EDIT `src/booksmart/monitoring/service.py`

```find
from collections.abc import Sequence
from datetime import datetime, timezone
```

```replace
from collections.abc import Sequence
from dataclasses import asdict
from datetime import datetime, timezone
```

#### P.3 EDIT `src/booksmart/monitoring/service.py`

```find
from .heap_census import census
```

```replace
from .events import MonitoringAlertFired
from .heap_census import census
```

#### P.4 EDIT `src/booksmart/monitoring/service.py`

```find
        self._record_alert(severity, text, rule=rule, value=value, at=at)
        await self._bot.broadcast_monitoring(rendered, severity=severity)

    def _record_alert(
        self, severity: str, text: str, *, rule: str, value: float | None, at: datetime
    ) -> None:
        # Queued, never awaited: a slow database must not hold the alert back.
        if self._batch_writer is None:
            return
        try:
            self._batch_writer.add(
                "monitoring_alerts",
                {
                    "at": at,
                    "instrument": self._instrument,
                    "severity": severity,
                    "rule": rule,
                    "value": value,
                    "message": text,
                },
            )
        except Exception:
            logger.exception("monitoring.alert_record_failed", rule=rule)
```

```replace
        alert = MonitoringAlertFired(
            at=at,
            instrument=self._instrument,
            severity=severity,
            rule=rule,
            value=value,
            message=text,
        )
        self._record_alert(alert)
        await self._bot.broadcast_monitoring(rendered, severity=severity)

    def _record_alert(self, alert: MonitoringAlertFired) -> None:
        # Queued, never awaited: a slow database must not hold the alert back.
        if self._batch_writer is None:
            return
        try:
            self._batch_writer.add("monitoring_alerts", asdict(alert))
        except Exception:
            logger.exception("monitoring.alert_record_failed", rule=alert.rule)
```

### Run step P

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md P`
   - Expect four `OP` lines, `OP P.1 CREATE src/booksmart/monitoring/events.py` and then `OP P.2
     EDIT`, `OP P.3 EDIT` and `OP P.4 EDIT`, each naming `src/booksmart/monitoring/service.py`;
     then `APPLY P ok ops=4 files-written=2 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring.py --tb=line`
   - Expect `116 passed`, then `CHECK pytest exit=0`. No test fails: P changes no behaviour, and
     these files pin the stored row and the send as U13 left them.
3. `node tasks/tower-plan/check.mjs ruff src/booksmart/monitoring/events.py src/booksmart/monitoring/service.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U15-alert-topic.md P`
   - Expect `STAGED A src/booksmart/monitoring/events.py` and `STAGED M
     src/booksmart/monitoring/service.py`; the commit hook's `All checks passed!`; git's own
     `[<branch> <sha>] refactor(monitoring): ...` summary with `2 files changed, 32 insertions(+),
     16 deletions(-)` and `create mode 100644 src/booksmart/monitoring/events.py`; then `COMMIT P ok
     sha=<sha> files=2`.

#### P COMMIT

```message
refactor(monitoring): build each fired alert as one object

A new frozen dataclass, MonitoringAlertFired in monitoring/events.py,
holds the six fields of a monitoring alert that fired: when the rule
fired, the product root, the severity, the rule, the reading and the
alert's own text. _send_monitoring_alert builds it once, and
_record_alert queues the monitoring_alerts row from it with asdict,
so the row doesn't change. Nothing else uses it yet; the next two
commits pin and add the live frame built from the same object.

Step P of U15 in tasks/tower-plan.md.
```

---

## Step R (red): the contract and the tests expect the topic

#### R.1 EDIT `frontend/contract/ws_contract.json`

```find
    "LEDGER": ["ts", "instrument", "side", "emit", "enabled", "conviction", "raw_conviction", "threshold", "conviction_met", "confirmation_is_new", "fresh_type", "fresh_age_s", "decay_half_life_s", "freshness_window_s", "reason"]
  },
```

```replace
    "LEDGER": ["ts", "instrument", "side", "emit", "enabled", "conviction", "raw_conviction", "threshold", "conviction_met", "confirmation_is_new", "fresh_type", "fresh_age_s", "decay_half_life_s", "freshness_window_s", "reason"],
    "MONITORING_ALERT": ["ts", "instrument", "severity", "rule", "value", "message"]
  },
```

#### R.2 EDIT `tests/websocket/_events.py`

```find
    LargeTradeFollowThroughAlert,
)
from booksmart.options.uoa.types import (
```

```replace
    LargeTradeFollowThroughAlert,
)
from booksmart.monitoring.events import MonitoringAlertFired
from booksmart.options.uoa.types import (
```

#### R.3 EDIT `tests/websocket/_events.py`

```find
    return GateDecisionLogged(instrument="GCZ6", decision=decision, decay_half_life_s=3600.0)
```

```replace
    return GateDecisionLogged(instrument="GCZ6", decision=decision, decay_half_life_s=3600.0)


def make_monitoring_alert(*, at: datetime = TS) -> MonitoringAlertFired:
    """One CRITICAL feed-lag alert (TD9 item 3), as the monitoring service fires it."""
    return MonitoringAlertFired(
        at=at,
        instrument="GC",
        severity="CRITICAL",
        rule="bridge.feed_age_seconds",
        value=203.4,
        message=(
            "FEED LAGGING: data is 203s behind the market. Ticks are still arriving, "
            "so the link is fine and the bridge cannot keep up. Check its CPU and the "
            "option-chain subscriptions."
        ),
    )
```

#### R.4 EDIT `tests/websocket/test_frontend_contract.py`

```find
        "LEDGER": S.serialize(E.make_gate_decision_logged()),
```

```replace
        "LEDGER": S.serialize(E.make_gate_decision_logged()),
        "MONITORING_ALERT": S.serialize(E.make_monitoring_alert()),
```

#### R.5 EDIT `tests/websocket/test_new_events.py`

```find
import json
from datetime import datetime, timezone
```

```replace
import json
from dataclasses import asdict
from datetime import datetime, timezone
```

#### R.6 EDIT `tests/websocket/test_new_events.py`

```find
    make_level_reaction,
)
```

```replace
    make_level_reaction,
    make_monitoring_alert,
)
```

#### R.7 EDIT `tests/websocket/test_new_events.py`

```find
from booksmart.core.models import GateDecisionLogModel, gate_decision_to_row_dict
```

```replace
from booksmart.core.models import (
    GateDecisionLogModel,
    MonitoringAlertModel,
    gate_decision_to_row_dict,
)
```

#### R.8 EDIT `tests/websocket/test_new_events.py`

```find
from booksmart.websocket.history_api import normalize_gate_decision_history
```

```replace
from booksmart.websocket.history_api import (
    normalize_gate_decision_history,
    normalize_monitoring_alert_history,
)
```

#### R.9 EDIT `tests/websocket/test_new_events.py`

```find
    assert frame == normalize_gate_decision_history(stored)
```

```replace
    assert frame == normalize_gate_decision_history(stored)


# ── MONITORING_ALERT (TD9 item 3, a monitoring alert that fired) ──────────────


def test_monitoring_alert_frame_is_the_alert_under_the_contract_names() -> None:
    out = S.serialize(make_monitoring_alert())
    assert out["eventType"] == "MONITORING_ALERT"
    assert set(out) - {"eventType"} == _contract_fields("MONITORING_ALERT")
    assert out["ts"] == TS.isoformat()
    assert out["instrument"] == "GC"
    assert out["severity"] == "CRITICAL"
    assert out["rule"] == "bridge.feed_age_seconds"
    assert out["value"] == 203.4
    json.dumps(out)


def test_monitoring_alert_frame_equals_the_history_row_of_the_same_alert() -> None:
    """One alert, one shape, live or on reload through ``monitoring_alerts``."""
    alert = make_monitoring_alert()
    frame = S.serialize(alert)
    del frame["eventType"]
    assert frame == normalize_monitoring_alert_history(MonitoringAlertModel(**asdict(alert)))
```

#### R.10 EDIT `tests/websocket/test_replay_persistence.py`

```find
from collections import deque

from _events import make_episode, make_gate_decision_logged
```

```replace
from collections import deque
from datetime import timedelta

from _events import TS, make_episode, make_gate_decision_logged, make_monitoring_alert
```

#### R.11 EDIT `tests/websocket/test_replay_persistence.py`

```find
    assert [f["side"] for f in frames] == ["LONG", "SHORT"]
```

```replace
    assert [f["side"] for f in frames] == ["LONG", "SHORT"]


# ── MONITORING_ALERT replay class (TD9 item 3) ────────────────────────────────


async def test_published_monitoring_alerts_replay_in_order_on_reconnect() -> None:
    """The whole live seam, as for LEDGER: a ring, so a reconnecting MONITOR page gets
    the recent alerts back, oldest first."""
    server = _server()
    server._install_subscriptions()
    later = TS + timedelta(seconds=30)

    await server._event_bus.publish(make_monitoring_alert())
    await server._event_bus.publish(make_monitoring_alert(at=later))

    ws = _FakeWS()
    _register(server, ws)
    await server._replay_buffer(ws)

    frames = [json.loads(m) for m in _replayed(server, ws)]
    assert [f["eventType"] for f in frames] == ["MONITORING_ALERT", "MONITORING_ALERT"]
    assert [f["ts"] for f in frames] == [TS.isoformat(), later.isoformat()]
```

#### R.12 EDIT `tests/websocket/test_subscriptions.py`

```find
def _capture_reply(sink: list[dict]):
```

```replace
async def test_monitoring_alert_topic_is_registered() -> None:
    """The consequence ``test_episode_topic_is_registered`` pins, for MONITORING_ALERT:
    the subscribe is accepted and the recorded set is what filters."""
    server = _make_server()
    ws = _wire_client(server)
    replies: list[dict] = []
    server._send_reply = _capture_reply(replies)

    await server._handle_subscribe(ws, {"topics": ["MONITORING_ALERT"]}, "r6")

    assert replies[0]["ok"] is True, replies[0]
    assert server._topics_allow(ws, "MONITORING_ALERT") is True
    assert server._topics_allow(ws, "TRADE") is False


def _capture_reply(sink: list[dict]):
```

#### R.13 CREATE `tests/test_monitoring_alert_publish.py`

```file
"""Each monitoring alert that fires is published on the bus for Tower's MONITOR page.

The frame is published before the Telegram send, so a slow or failed send never
holds it back, and it is the same object the monitoring_alerts row is queued from.
"""

from __future__ import annotations

import ast
import asyncio
from dataclasses import asdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import AsyncMock

from booksmart.core.event_bus import EventBus
from booksmart.monitoring.events import MonitoringAlertFired
from booksmart.monitoring.registry import MetricsRegistry
from booksmart.monitoring.service import MonitoringService

_T0 = datetime(2026, 9, 21, 14, 0, tzinfo=timezone.utc)
_MAIN = Path(__file__).resolve().parents[1] / "src" / "booksmart" / "main.py"


class _Writer:
    """Keeps every monitoring_alerts row offered to it."""

    def __init__(self) -> None:
        self.rows: list[dict] = []

    def add(self, table_key: str, row: dict) -> bool:
        if table_key == "monitoring_alerts":
            self.rows.append(row)
        return True


def _service(*, bus: EventBus | None, writer: _Writer | None = None):
    bot = AsyncMock()
    bot.broadcast_monitoring = AsyncMock()
    service = MonitoringService(
        bot=bot,
        registry=MetricsRegistry(),
        batch_writer=writer,
        instrument="ES",
        event_bus=bus,
    )
    return service, bot


def _bus() -> tuple[EventBus, list[MonitoringAlertFired]]:
    bus = EventBus()
    published: list[MonitoringAlertFired] = []
    bus.subscribe(MonitoringAlertFired, published.append)
    return bus, published


async def _fire_feed_age_warning(service) -> None:
    """90 s late for 121 s: over the WARNING rule's 60 s line for its 120 s sustain."""
    await service._evaluate_thresholds({"bridge.feed_age_seconds": 90.0}, _T0)
    await service._evaluate_thresholds(
        {"bridge.feed_age_seconds": 90.0}, _T0 + timedelta(seconds=121)
    )


async def _drain() -> None:
    """Let the scheduled alert and publish tasks run to their end."""
    for _ in range(3):
        await asyncio.sleep(0)


async def test_the_published_alert_is_the_queued_row():
    bus, published = _bus()
    writer = _Writer()
    service, _ = _service(bus=bus, writer=writer)

    await _fire_feed_age_warning(service)
    await _drain()

    assert len(published) == 1, f"expected one published alert, got {published!r}"
    assert [asdict(alert) for alert in published] == writer.rows


async def test_a_failed_send_still_publishes_the_alert():
    bus, published = _bus()
    service, bot = _service(bus=bus)
    bot.broadcast_monitoring.side_effect = RuntimeError("telegram down")

    service.notify_indicator_reset("reconnect")
    await _drain()

    assert [alert.rule for alert in published] == ["indicator.reset"]


async def test_a_held_send_does_not_hold_the_alert_back():
    bus, published = _bus()
    service, bot = _service(bus=bus)
    released = asyncio.Event()

    async def _held_send(*args, **kwargs) -> None:
        await released.wait()

    bot.broadcast_monitoring.side_effect = _held_send

    service.notify_indicator_reset("roll")
    await _drain()
    try:
        assert [alert.rule for alert in published] == ["indicator.reset"]
    finally:
        released.set()
        await _drain()


async def test_without_a_bus_the_alert_still_goes_out():
    service, bot = _service(bus=None)

    await _fire_feed_age_warning(service)

    assert bot.broadcast_monitoring.await_count == 1


def test_main_hands_the_services_bus_to_the_monitoring_service():
    """The one MonitoringService built in main gets the bus the WebSocket server reads."""
    calls = [
        node
        for node in ast.walk(ast.parse(_MAIN.read_text(encoding="utf-8")))
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "MonitoringService"
    ]
    assert len(calls) == 1, f"expected one MonitoringService call in main.py, got {len(calls)}"
    keywords = {kw.arg: ast.unparse(kw.value) for kw in calls[0].keywords}
    assert keywords.get("event_bus") == "event_bus", f"MonitoringService keywords: {keywords}"
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md R`
   - Expect thirteen `OP` lines, `OP R.1 EDIT frontend/contract/ws_contract.json` to `OP R.13 CREATE
     tests/test_monitoring_alert_publish.py`, each naming the file of its heading above; then
     `APPLY R ok ops=13 files-written=7 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_publish.py --tb=line`
   - Expect `5 failed` (no `passed` count: the file holds only these five), then `CHECK pytest
     exit=1`. The five `FAILED` lines, and no others:
     - `FAILED tests/test_monitoring_alert_publish.py::test_the_published_alert_is_the_queued_row`
     - `FAILED tests/test_monitoring_alert_publish.py::test_a_failed_send_still_publishes_the_alert`
     - `FAILED tests/test_monitoring_alert_publish.py::test_a_held_send_does_not_hold_the_alert_back`
     - `FAILED tests/test_monitoring_alert_publish.py::test_without_a_bus_the_alert_still_goes_out`
     - `FAILED tests/test_monitoring_alert_publish.py::test_main_hands_the_services_bus_to_the_monitoring_service`
   - The reasons, in the `E` lines: the first four say `TypeError: MonitoringService.__init__() got
     an unexpected keyword argument 'event_bus'` (the service doesn't take a bus yet); the last is
     an `AssertionError` whose message starts `MonitoringService keywords: {'bot': 'bot',` and has
     no `'event_bus'` key (main doesn't pass one yet).
3. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=line`
   - Expect `38 failed, 100 passed, 2 warnings`, then `CHECK pytest exit=1`. The two warnings are
     the `websockets` deprecation warnings these files print before this unit too. The 38 `FAILED`
     lines, and no others:
     - 33 lines `FAILED
       tests/websocket/test_frontend_contract.py::test_every_event_serializer_emits_contract_fields[<EVENT>]`,
       one for each of ABSORPTION, COB_SNAPSHOT, DELTA, DEPTH_SNAPSHOT, ECONOMIC_CALENDAR, EPISODE,
       HEDGING_PRESSURE, HELLO, KILLZONE_UPDATE, LARGE_TRADE, LARGE_TRADE_FT, LEDGER,
       LEVEL_REACTION, LIQUIDITY_KEY_LEVEL, LIQUIDITY_MARKER, MARKET_BRIEF, MARKET_HOLIDAY,
       MONITORING_ALERT, NEWS_STATE, OPTIONS_LADDER, OPTIONS_STATUS, PRICE_TICK, REGIME_TRANSITION,
       REGIME_UPDATE, SIGNAL_CREATED, SIGNAL_UPDATED, SVI, SVI_ALERT, SWEEP, TRADE, UOA, UOA_STATUS
       and VOLUME_PROFILE. All of them fail, not only MONITORING_ALERT, because the fixtures are
       built in one call that stops at the MONITORING_ALERT one.
     - `FAILED tests/websocket/test_frontend_contract.py::test_every_contract_event_has_a_fixture`
     - `FAILED tests/websocket/test_new_events.py::test_monitoring_alert_frame_is_the_alert_under_the_contract_names`
     - `FAILED tests/websocket/test_new_events.py::test_monitoring_alert_frame_equals_the_history_row_of_the_same_alert`
     - `FAILED tests/websocket/test_replay_persistence.py::test_published_monitoring_alerts_replay_in_order_on_reconnect`
     - `FAILED tests/websocket/test_subscriptions.py::test_monitoring_alert_topic_is_registered`
   - The reasons, in the `E` lines: 36 say `ValueError: No serializer registered for
     MonitoringAlertFired`; the replay test's says `AssertionError: assert [] ==
     ['MONITORING_...TORING_ALERT']` (pytest shortens the list); the subscription test's shows a
     reply with `'unknown': ['MONITORING_ALERT']`, `'error': 'unknown_topic'` and `'ok': False`.
4. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts`
   - Expect `Tests  1 failed | 74 passed (75)`, then `CHECK vitest exit=1`. The failing test is
     `contract enumerations match ws_contract.json > event types equal the contract event keys`,
     and its diff shows the one line `-   "MONITORING_ALERT",`: the contract has the event and the
     kit's list doesn't yet.
5. `node tasks/tower-plan/check.mjs ruff tests/test_monitoring_alert_publish.py tests/websocket/_events.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
6. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U15-alert-topic.md R`
   - Expect `STAGED M frontend/contract/ws_contract.json`, `STAGED A
     tests/test_monitoring_alert_publish.py`, and `STAGED M` for `tests/websocket/_events.py`,
     `tests/websocket/test_frontend_contract.py`, `tests/websocket/test_new_events.py`,
     `tests/websocket/test_replay_persistence.py` and `tests/websocket/test_subscriptions.py`; the
     commit hook's `All checks passed!`; git's own `[<branch> <sha>] test(ws): ...` summary with `7
     files changed, 225 insertions(+), 4 deletions(-)` and `create mode 100644
     tests/test_monitoring_alert_publish.py`; then `COMMIT R ok sha=<sha> files=7`.

#### R COMMIT

```message
test(ws): pin the monitoring alert topic

TD9 item 3 sends each monitoring alert that fires to Tower's MONITOR
page as a MONITORING_ALERT frame. The contract lists its six fields,
the stored row's; the Python contract test gets a fixture; new tests
pin the frame against the history row of the same alert, the replay
ring and the topic. A new test file pins the service's publish: the
published alert is the queued row, it goes out when the send fails or
is held, a service with no bus still sends, and main hands the service
the bus the server reads. Red: nothing publishes or serializes the
alert yet.

Step R of U15 in tasks/tower-plan.md.
```

---

## Step G (green): publish, serialize, register, and the kit

#### G.1 EDIT `src/booksmart/monitoring/service.py`

```find
        instrument: str | None = None,
    ) -> None:
```

```replace
        instrument: str | None = None,
        event_bus=None,
    ) -> None:
```

#### G.2 EDIT `src/booksmart/monitoring/service.py`

```find
        self._batch_writer = batch_writer
```

```replace
        self._batch_writer = batch_writer
        self._event_bus = event_bus
```

#### G.3 EDIT `src/booksmart/monitoring/service.py`

```find
        self._record_alert(alert)
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

```replace
        self._record_alert(alert)
        self._publish_alert(alert)
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

#### G.4 EDIT `src/booksmart/monitoring/service.py`

```find
            logger.exception("monitoring.alert_record_failed", rule=alert.rule)
```

```replace
            logger.exception("monitoring.alert_record_failed", rule=alert.rule)

    def _publish_alert(self, alert: MonitoringAlertFired) -> None:
        # Tower's MONITORING_ALERT topic. Ahead of the send, which can retry for seconds,
        # and unguarded: publish_sync only schedules the handlers and logs what it drops.
        if self._event_bus is None:
            return
        self._event_bus.publish_sync(alert)
```

#### G.5 EDIT `src/booksmart/main.py`

```find
        db_growth_warn_gb_per_day=settings.db_growth_warn_gb_per_day,
        instrument=product_spec.root_symbol,
    )
```

```replace
        db_growth_warn_gb_per_day=settings.db_growth_warn_gb_per_day,
        instrument=product_spec.root_symbol,
        event_bus=event_bus,
    )
```

#### G.6 EDIT `src/booksmart/websocket/serializers.py`

```find
    LargeTradeFollowThroughAlert,
)
from booksmart.options.uoa.types import UOAEvent
```

```replace
    LargeTradeFollowThroughAlert,
)
from booksmart.monitoring.events import MonitoringAlertFired
from booksmart.options.uoa.types import UOAEvent
```

#### G.7 EDIT `src/booksmart/websocket/serializers.py`

```find
    return {"eventType": "LEDGER", "ts": _serialize_datetime(row.pop("at")), **row}
```

```replace
    return {"eventType": "LEDGER", "ts": _serialize_datetime(row.pop("at")), **row}


# MONITORING_ALERT: one monitoring alert that fired (TD9 item 3), the six fields the
# ``monitoring_alerts`` row holds, from the one object both are built from.
@register(MonitoringAlertFired)
def serialize_monitoring_alert(event: MonitoringAlertFired) -> dict:
    """Serialize MonitoringAlertFired to the MONITORING_ALERT wire shape."""
    row = asdict(event)
    return {"eventType": "MONITORING_ALERT", "ts": _serialize_datetime(row.pop("at")), **row}
```

#### G.8 EDIT `src/booksmart/websocket/server.py`

```find
    LargeTradeFollowThroughAlert,
)
from booksmart.options.uoa.types import UOAEvent
```

```replace
    LargeTradeFollowThroughAlert,
)
from booksmart.monitoring.events import MonitoringAlertFired
from booksmart.options.uoa.types import UOAEvent
```

#### G.9 EDIT `src/booksmart/websocket/server.py`

```find
    GateDecisionLogged,
]
```

```replace
    GateDecisionLogged,
    # TD9 item 3: every monitoring alert that fired, for Tower's MONITOR page, published
    # before the Telegram send so a slow or failed send doesn't hold it back.
    MonitoringAlertFired,
]
```

#### G.10 EDIT `src/booksmart/websocket/server.py`

```find
        "LEDGER",
        "NEWS_STATE",
```

```replace
        "LEDGER",
        "MONITORING_ALERT",
        "NEWS_STATE",
```

#### G.11 EDIT `src/booksmart/websocket/server.py`

```find
        "LEDGER": 50,
    }
```

```replace
        "LEDGER": 50,
        # A ring like LEDGER. Each product fired 16 to 20 alerts in about ten hours of logs
        # (tasks/tower-plan.md PR194, PR305), so 50 frames hold a day or more of its alerts.
        "MONITORING_ALERT": 50,
    }
```

#### G.12 EDIT `frontend/packages/kit/src/types/events.ts`

```find
  'LEDGER',
] as const;
```

```replace
  'LEDGER',
  'MONITORING_ALERT',
] as const;
```

#### G.13 EDIT `frontend/packages/kit/src/types/events.ts`

```find
  freshness_window_s: number;
  reason: string;
}
```

```replace
  freshness_window_s: number;
  reason: string;
}

/**
 * One monitoring alert that fired (TD9 item 3): the six fields the
 * `monitoring_alerts` history domain ships, so MONITOR reads one shape live and
 * on reload. `ts` is when the rule fired, ISO on the wire.
 *
 * @public flat wire payload; mirrored by WireEventMap (contract surface).
 */
export interface MonitoringAlertEvent {
  eventType: 'MONITORING_ALERT';
  ts: string;
  instrument: string;
  severity: string;
  rule: string;
  value: number | null;
  message: string;
}
```

#### G.14 EDIT `frontend/packages/kit/src/types/events.ts`

```find
  LEDGER: LedgerEvent;
}
```

```replace
  LEDGER: LedgerEvent;
  MONITORING_ALERT: MonitoringAlertEvent;
}
```

#### G.15 EDIT `frontend/packages/kit/src/services/mock/fixtures/events.ts`

```find
    ...alert.draw(rng),
  };
}
```

```replace
    ...alert.draw(rng),
  };
}

function buildMonitoringAlert(product: ProductId, rng: Rng): Record<string, unknown> {
  const atS = MOCK_LIVE_BASE_S + 3600 + randInt(rng, 0, 3600);
  return {
    eventType: 'MONITORING_ALERT',
    // ISO and named `ts`, as the backend ships it; see `MonitoringAlertEvent` in types/events.
    ts: new Date(atS * 1000).toISOString(),
    ...alertFields(product, pick(rng, ALERT_CASES), rng),
  };
}
```

#### G.16 EDIT `frontend/packages/kit/src/services/mock/fixtures/events.ts`

```find
  LEDGER: buildLedger,
};
```

```replace
  LEDGER: buildLedger,
  MONITORING_ALERT: buildMonitoringAlert,
};
```

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md G`
   - Expect sixteen `OP` lines, `OP G.1 EDIT src/booksmart/monitoring/service.py` to `OP G.16 EDIT
     frontend/packages/kit/src/services/mock/fixtures/events.ts`, each naming the file of its
     heading above; then `APPLY G ok ops=16 files-written=6 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_publish.py tests/test_monitoring_alert_write.py tests/test_monitoring.py --tb=line`
   - Expect `121 passed`, then `CHECK pytest exit=0`.
3. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=line`
   - Expect `138 passed, 2 warnings`, then `CHECK pytest exit=0`.
4. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts`
   - Expect `Tests  76 passed (76)`, then `CHECK vitest exit=0`.
5. `node tasks/tower-plan/check.mjs ruff src/booksmart/monitoring/service.py src/booksmart/main.py src/booksmart/websocket/serializers.py src/booksmart/websocket/server.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
6. `node tasks/tower-plan/check.mjs eslint packages/kit/src/types/events.ts packages/kit/src/services/mock/fixtures/events.ts`
   - Expect nothing but `CHECK eslint exit=0`.
7. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U15-alert-topic.md G`
   - Expect six `STAGED M` lines: `frontend/packages/kit/src/services/mock/fixtures/events.ts`,
     `frontend/packages/kit/src/types/events.ts`, `src/booksmart/main.py`,
     `src/booksmart/monitoring/service.py`, `src/booksmart/websocket/serializers.py` and
     `src/booksmart/websocket/server.py`; the commit hook's `All checks passed!`; git's own
     `[<branch> <sha>] feat(ws): ...` summary with `6 files changed, 59 insertions(+)`; then
     `COMMIT G ok sha=<sha> files=6`.

#### G COMMIT

```message
feat(ws): publish each monitoring alert to its own topic

_send_monitoring_alert puts the alert on the bus after it queues the
stored row and before the Telegram send, which can retry for seconds,
so a slow or failed send never holds the frame back. A service with
no bus skips it, and main passes the bus. The server serializes the
alert from the object the row is queued from, so the MONITORING_ALERT
frame equals the monitoring_alerts history row, and keeps the last 50
in a replay ring. A frame means the rule fired, not that Telegram
took it. The kit names the event and its type, and the mock builds
it from the shared alertFields.

Step G of U15 in tasks/tower-plan.md.
```

---

## Step M (mutation): every guard P and G added must be caught

Twelve mutants, each one small wrong version of P's or G's code. Each runs as four commands: apply
the mutant, run the tests (they **must fail**, with exactly the `FAILED` lines named), apply the
revert, and check the tree is clean. Nothing in step M is committed. Every mutant runs the same six
test files.

- If a mutant's test command ends `CHECK pytest exit=0`, the mutant **survived**. STOP there: don't
  apply its revert, leave the tree as it is, and report the mutant id and the whole output.
- The `FAILED` lines must be exactly the ones named, no more and no fewer. Any difference is a STOP,
  as U00 says; don't apply the revert in that case either.
- `CHECK clean exit=0 lines=0` after each revert means the files are back to commit G, byte for
  byte. Any other `lines=` count is a STOP.

### Mutant M1: the alert is never published

#### M1.1 EDIT `src/booksmart/monitoring/service.py`

```find
        self._record_alert(alert)
        self._publish_alert(alert)
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

```replace
        self._record_alert(alert)
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

#### M1R.1 EDIT `src/booksmart/monitoring/service.py`

```find
        self._record_alert(alert)
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

```replace
        self._record_alert(alert)
        self._publish_alert(alert)
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

### Run mutant M1

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M1`
   - Expect: `OP M1.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M1 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `3 failed, 150 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly these
     `FAILED` lines:
     - `FAILED tests/test_monitoring_alert_publish.py::test_the_published_alert_is_the_queued_row`
     - `FAILED tests/test_monitoring_alert_publish.py::test_a_failed_send_still_publishes_the_alert`
     - `FAILED tests/test_monitoring_alert_publish.py::test_a_held_send_does_not_hold_the_alert_back`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M1R`
   - Expect: `OP M1R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M1R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M2: the alert is published after the send

#### M2.1 EDIT `src/booksmart/monitoring/service.py`

```find
        self._publish_alert(alert)
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

```replace
        await self._bot.broadcast_monitoring(rendered, severity=severity)
        self._publish_alert(alert)
```

#### M2R.1 EDIT `src/booksmart/monitoring/service.py`

```find
        await self._bot.broadcast_monitoring(rendered, severity=severity)
        self._publish_alert(alert)
```

```replace
        self._publish_alert(alert)
        await self._bot.broadcast_monitoring(rendered, severity=severity)
```

### Run mutant M2

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M2`
   - Expect: `OP M2.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M2 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `2 failed, 151 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly these
     `FAILED` lines:
     - `FAILED tests/test_monitoring_alert_publish.py::test_a_failed_send_still_publishes_the_alert`
     - `FAILED tests/test_monitoring_alert_publish.py::test_a_held_send_does_not_hold_the_alert_back`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M2R`
   - Expect: `OP M2R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M2R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M3: the publish without its bus check

#### M3.1 EDIT `src/booksmart/monitoring/service.py`

```find
        if self._event_bus is None:
            return
        self._event_bus.publish_sync(alert)
```

```replace
        self._event_bus.publish_sync(alert)
```

#### M3R.1 EDIT `src/booksmart/monitoring/service.py`

```find
        self._event_bus.publish_sync(alert)
```

```replace
        if self._event_bus is None:
            return
        self._event_bus.publish_sync(alert)
```

### Run mutant M3

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M3`
   - Expect: `OP M3.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M3 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `7 failed, 146 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly these
     `FAILED` lines (U13's tests build the service without a bus, so they fail too):
     - `FAILED tests/test_monitoring_alert_write.py::test_a_threshold_alert_records_its_rule_reading_and_cycle_time`
     - `FAILED tests/test_monitoring_alert_write.py::test_the_row_keeps_the_alert_text_not_the_rendered_message`
     - `FAILED tests/test_monitoring_alert_write.py::test_the_row_fills_every_column_but_the_key`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_failing_write_is_logged_and_the_alert_still_goes_out`
     - `FAILED tests/test_monitoring_alert_write.py::test_without_a_writer_the_alert_goes_out_and_nothing_is_logged`
     - `FAILED tests/test_monitoring_alert_write.py::test_the_recorder_writes_the_row_to_monitoring_alerts`
     - `FAILED tests/test_monitoring_alert_publish.py::test_without_a_bus_the_alert_still_goes_out`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M3R`
   - Expect: `OP M3R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M3R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M4: a second object, carrying the rendered text, is published

#### M4.1 EDIT `src/booksmart/monitoring/service.py`

```find
        self._publish_alert(alert)
```

```replace
        self._publish_alert(
            MonitoringAlertFired(
                at=at,
                instrument=self._instrument,
                severity=severity,
                rule=rule,
                value=value,
                message=rendered,
            )
        )
```

#### M4R.1 EDIT `src/booksmart/monitoring/service.py`

```find
        self._publish_alert(
            MonitoringAlertFired(
                at=at,
                instrument=self._instrument,
                severity=severity,
                rule=rule,
                value=value,
                message=rendered,
            )
        )
```

```replace
        self._publish_alert(alert)
```

### Run mutant M4

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M4`
   - Expect: `OP M4.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M4 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `1 failed, 152 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly this
     `FAILED` line:
     - `FAILED tests/test_monitoring_alert_publish.py::test_the_published_alert_is_the_queued_row`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M4R`
   - Expect: `OP M4R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M4R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M5: main doesn't pass the bus

#### M5.1 EDIT `src/booksmart/main.py`

```find
        instrument=product_spec.root_symbol,
        event_bus=event_bus,
    )
```

```replace
        instrument=product_spec.root_symbol,
    )
```

#### M5R.1 EDIT `src/booksmart/main.py`

```find
        instrument=product_spec.root_symbol,
    )
```

```replace
        instrument=product_spec.root_symbol,
        event_bus=event_bus,
    )
```

### Run mutant M5

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M5`
   - Expect: `OP M5.1 EDIT src/booksmart/main.py`, then `APPLY M5 ok ops=1 files-written=1 moved=0
     deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `1 failed, 152 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly this
     `FAILED` line:
     - `FAILED tests/test_monitoring_alert_publish.py::test_main_hands_the_services_bus_to_the_monitoring_service`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M5R`
   - Expect: `OP M5R.1 EDIT src/booksmart/main.py`, then `APPLY M5R ok ops=1 files-written=1
     moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M6: the server never subscribes to the event

#### M6.1 EDIT `src/booksmart/websocket/server.py`

```find
    MonitoringAlertFired,
]
```

```replace
]
```

#### M6R.1 EDIT `src/booksmart/websocket/server.py`

```find
    # before the Telegram send so a slow or failed send doesn't hold it back.
]
```

```replace
    # before the Telegram send so a slow or failed send doesn't hold it back.
    MonitoringAlertFired,
]
```

### Run mutant M6

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M6`
   - Expect: `OP M6.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M6 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `1 failed, 152 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly this
     `FAILED` line:
     - `FAILED tests/websocket/test_replay_persistence.py::test_published_monitoring_alerts_replay_in_order_on_reconnect`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M6R`
   - Expect: `OP M6R.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M6R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M7: no replay ring for the frame

#### M7.1 EDIT `src/booksmart/websocket/server.py`

```find
        "MONITORING_ALERT": 50,
    }
```

```replace
    }
```

#### M7R.1 EDIT `src/booksmart/websocket/server.py`

```find
        # (tasks/tower-plan.md PR194, PR305), so 50 frames hold a day or more of its alerts.
    }
```

```replace
        # (tasks/tower-plan.md PR194, PR305), so 50 frames hold a day or more of its alerts.
        "MONITORING_ALERT": 50,
    }
```

### Run mutant M7

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M7`
   - Expect: `OP M7.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M7 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `1 failed, 152 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly this
     `FAILED` line:
     - `FAILED tests/websocket/test_replay_persistence.py::test_published_monitoring_alerts_replay_in_order_on_reconnect`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M7R`
   - Expect: `OP M7R.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M7R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M8: the frame kept as latest-only instead of a ring

#### M8.1 EDIT `src/booksmart/websocket/server.py`

```find
            "NEWS_STATE",
        }
    )
```

```replace
            "NEWS_STATE",
            "MONITORING_ALERT",
        }
    )
```

#### M8R.1 EDIT `src/booksmart/websocket/server.py`

```find
            "NEWS_STATE",
            "MONITORING_ALERT",
        }
    )
```

```replace
            "NEWS_STATE",
        }
    )
```

### Run mutant M8

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M8`
   - Expect: `OP M8.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M8 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `1 failed, 152 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly this
     `FAILED` line:
     - `FAILED tests/websocket/test_replay_persistence.py::test_published_monitoring_alerts_replay_in_order_on_reconnect`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M8R`
   - Expect: `OP M8R.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M8R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M9: the topic missing from the valid set

#### M9.1 EDIT `src/booksmart/websocket/server.py`

```find
        "LEDGER",
        "MONITORING_ALERT",
        "NEWS_STATE",
```

```replace
        "LEDGER",
        "NEWS_STATE",
```

#### M9R.1 EDIT `src/booksmart/websocket/server.py`

```find
        "LEDGER",
        "NEWS_STATE",
```

```replace
        "LEDGER",
        "MONITORING_ALERT",
        "NEWS_STATE",
```

### Run mutant M9

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M9`
   - Expect: `OP M9.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M9 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `1 failed, 152 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly this
     `FAILED` line:
     - `FAILED tests/websocket/test_subscriptions.py::test_monitoring_alert_topic_is_registered`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M9R`
   - Expect: `OP M9R.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M9R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M10: the stamp left as a datetime

#### M10.1 EDIT `src/booksmart/websocket/serializers.py`

```find
    return {"eventType": "MONITORING_ALERT", "ts": _serialize_datetime(row.pop("at")), **row}
```

```replace
    return {"eventType": "MONITORING_ALERT", "ts": row.pop("at"), **row}
```

#### M10R.1 EDIT `src/booksmart/websocket/serializers.py`

```find
    return {"eventType": "MONITORING_ALERT", "ts": row.pop("at"), **row}
```

```replace
    return {"eventType": "MONITORING_ALERT", "ts": _serialize_datetime(row.pop("at")), **row}
```

### Run mutant M10

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M10`
   - Expect: `OP M10.1 EDIT src/booksmart/websocket/serializers.py`, then `APPLY M10 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `3 failed, 150 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly these
     `FAILED` lines:
     - `FAILED tests/websocket/test_new_events.py::test_monitoring_alert_frame_is_the_alert_under_the_contract_names`
     - `FAILED tests/websocket/test_new_events.py::test_monitoring_alert_frame_equals_the_history_row_of_the_same_alert`
     - `FAILED tests/websocket/test_replay_persistence.py::test_published_monitoring_alerts_replay_in_order_on_reconnect`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M10R`
   - Expect: `OP M10R.1 EDIT src/booksmart/websocket/serializers.py`, then `APPLY M10R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M11: the stamp shipped under both names

#### M11.1 EDIT `src/booksmart/websocket/serializers.py`

```find
    return {"eventType": "MONITORING_ALERT", "ts": _serialize_datetime(row.pop("at")), **row}
```

```replace
    return {"eventType": "MONITORING_ALERT", "ts": _serialize_datetime(row["at"]), **row}
```

#### M11R.1 EDIT `src/booksmart/websocket/serializers.py`

```find
    return {"eventType": "MONITORING_ALERT", "ts": _serialize_datetime(row["at"]), **row}
```

```replace
    return {"eventType": "MONITORING_ALERT", "ts": _serialize_datetime(row.pop("at")), **row}
```

### Run mutant M11

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M11`
   - Expect: `OP M11.1 EDIT src/booksmart/websocket/serializers.py`, then `APPLY M11 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `3 failed, 150 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly these
     `FAILED` lines:
     - `FAILED tests/websocket/test_new_events.py::test_monitoring_alert_frame_is_the_alert_under_the_contract_names`
     - `FAILED tests/websocket/test_new_events.py::test_monitoring_alert_frame_equals_the_history_row_of_the_same_alert`
     - `FAILED tests/websocket/test_replay_persistence.py::test_published_monitoring_alerts_replay_in_order_on_reconnect`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M11R`
   - Expect: `OP M11R.1 EDIT src/booksmart/websocket/serializers.py`, then `APPLY M11R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M12: the reading dropped from the alert object

#### M12.1 EDIT `src/booksmart/monitoring/service.py`

```find
            value=value,
            message=text,
        )
```

```replace
            value=None,
            message=text,
        )
```

#### M12R.1 EDIT `src/booksmart/monitoring/service.py`

```find
            value=None,
            message=text,
        )
```

```replace
            value=value,
            message=text,
        )
```

### Run mutant M12

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M12`
   - Expect: `OP M12.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M12 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/test_monitoring_alert_write.py tests/test_monitoring_alert_publish.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `3 failed, 150 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly these
     `FAILED` lines (U13's tests read the stored reading; the published alert still equals the
     row, so no test of this unit's catches it, and that is why U13's file is in the set):
     - `FAILED tests/test_monitoring_alert_write.py::test_a_threshold_alert_records_its_rule_reading_and_cycle_time`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_reconnect_storm_records_the_window_count`
     - `FAILED tests/test_monitoring_alert_write.py::test_a_slow_pipeline_records_its_duration`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U15-alert-topic.md M12R`
   - Expect: `OP M12R.1 EDIT src/booksmart/monitoring/service.py`, then `APPLY M12R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

When M12's clean check prints `lines=0`, the unit is done; report as U00 says.

---

## Orchestrator gates

These are the orchestrator's, not the implementer's. `<path>` is U15's worktree and `<base>` the
sha it was cut from (U14's last commit on `tower/integration`). `<P>`, `<R>` and `<G>` are the
unit's three commits. Times are the dry run's on scratch (`tasks/tower-plan.md`, W151 and W152); a
time here is a record of one run, not a limit. U15 is a high-risk unit: it publishes on the
monitoring alert path (unit map, RK13).

**Before dispatch:**

1. **G3 is open: TO12 has been ruled.** If it hasn't, STOP (CONTRACT, G3). It was ruled as
   recommended on 2026-09-26 (`tasks/operator-rulings.md` at `cf75f408`, PR280), so this gate is
   satisfied.
2. U15 chains on U14, so `tower/integration` holds U14's two commits: `git log --oneline -2
   tower/integration` prints `<G> feat(history): serve the stored monitoring alerts` and `<R>
   test(history): pin the monitoring alerts domain`, in that order.
3. **The protocol's steps 1 and 2, the warm-up included, in its uncapped form (PD102).** On scratch
   the dry run had no warm-up, and its two frontend checks printed `TIMEOUT` (R's vitest at 25,324
   ms, G's eslint at 25,302 ms). The replay's fresh worktree ran `npm ci` (25,831 ms), then the
   uncapped pair (vitest `Tests  9 passed (9)` in 44,318 ms, eslint exit 0 with no output in 35,464
   ms), then the confirming pair through `check.mjs` (2,411 and 1,618 ms); every command of the
   run after that finished inside 14,000 ms.
4. The protocol's step 3, the dispatch.

**After the report** (protocol step 4 first):

5. `git -C <path> log --oneline <base>..HEAD` prints three lines: `<G> feat(ws): publish each
   monitoring alert to its own topic`, `<R> test(ws): pin the monitoring alert topic` and `<P>
   refactor(monitoring): build each fired alert as one object`.
6. **P holds the event, R the tests and the contract, G the code and the kit.** `git -C <path> show
   --name-only --format= <P>` prints exactly `src/booksmart/monitoring/events.py` and
   `src/booksmart/monitoring/service.py`. The same for `<R>` prints exactly
   `frontend/contract/ws_contract.json`, `tests/test_monitoring_alert_publish.py`,
   `tests/websocket/_events.py`, `tests/websocket/test_frontend_contract.py`,
   `tests/websocket/test_new_events.py`, `tests/websocket/test_replay_persistence.py` and
   `tests/websocket/test_subscriptions.py`. For `<G>` it prints exactly
   `frontend/packages/kit/src/services/mock/fixtures/events.ts`,
   `frontend/packages/kit/src/types/events.ts`, `src/booksmart/main.py`,
   `src/booksmart/monitoring/service.py`, `src/booksmart/websocket/serializers.py` and
   `src/booksmart/websocket/server.py`.
7. **Fourteen paths change, and none is Markdown.** These print `14`, then nothing, then one path
   (the control, which shows the pathspec reads the range):
   ```powershell
   @(git -C <path> diff --name-only <base>..HEAD).Count
   git -C <path> diff --name-only <base>..HEAD -- '*.md'
   git -C <path> diff --name-only <base>..HEAD -- '*.json'
   ```
   The third prints `frontend/contract/ws_contract.json`. So there is no Vale comparison for this
   unit (PD114).
8. **P changed nothing and R was red for the stated reason.** The report's output for Run step P,
   command 2, shows `116 passed`. For Run step R, command 2 shows the five `FAILED` lines and `5
   failed`, command 3 the 38 `FAILED` lines and `38 failed, 100 passed, 2 warnings`, and command 4
   `Tests  1 failed | 74 passed (75)` with the `event types equal the contract event keys` title,
   each with the messages the brief names. A different count or message goes back to the planner.
9. **Every mutant was killed and reverted.** For each of M1 to M12 the report shows `CHECK pytest
   exit=1` with exactly the `FAILED` lines the brief names, then `CHECK clean exit=0 lines=0`
   after its revert. Then `git -C <path> status --porcelain --untracked-files=no` prints nothing
   and `git -C <path> rev-parse HEAD` is `<G>`. A mutant reported as surviving, a missing mutant,
   or a different `FAILED` set stops the unit and goes back to the planner (RK13). On scratch each
   mutant's test command took 9,478 to 11,786 ms.
10. **G added lines only.** `git -C <path> diff --numstat <R> <G>` prints `11 0`, `19 0`, `1 0`,
    `10 0`, `10 0` and `8 0` against the mock's `events.ts`, the kit's `types/events.ts`,
    `main.py`, `service.py`, `serializers.py` and `server.py`. A nonzero second column goes back to
    the planner.
11. From `<path>`: `PYTHONPATH=src python -m pytest tests -q` ends `8467 passed, 2 skipped, 26
    deselected` with its warnings count (371,082 ms): U14's 8457 and this unit's ten new tests (the
    five publish tests, two frame tests, the replay test, the topic test and the contract
    fixture's `MONITORING_ALERT` case). `python -m ruff check --no-cache src scripts tests` prints
    `All checks passed!` (975 ms). The count is scratch's. On `tower/integration` it is the plan's
    protocol step 5 (PD123): no `failed` or `error`, and `passed` the last recorded run's plus 10.
12. From `<path>/frontend`: `node node_modules/typescript/bin/tsc -b` exits 0 (18,056 ms).
13. **The title report.** `node node_modules/vitest/vitest.mjs run --project terminal --project kit
    --reporter=json --outputFile=<absolute path>\titles-u15-tk.json` exits 0 (106,194 ms). Then,
    from `<path>`, `node tasks/tower-plan/titles.mjs <absolute path>\titles-u14-tk.json <absolute
    path>\titles-u15-tk.json`, where the first file is the report U14's gate 11 wrote, **exits 1**
    (it does on any difference) and prints exactly two lines (168 ms):
    ```text
    ADDED every mock event fixture matches the contract top-level keys (exact) MONITORING_ALERT
    TITLES before=2485 after=2486 missing=0 added=1 duplicates-before=0 duplicates-after=0 not-passed-before=0 not-passed-after=0 DIFFERENT
    ```
14. `node node_modules/vitest/vitest.mjs run --project tower` prints `Test Files  24 passed (24)`
    and `Tests  230 passed (230)` (25,165 ms).
15. `node node_modules/eslint/bin/eslint.js .` exits 1 with `8 problems (8 errors, 0 warnings)`,
    its output equal line for line to U14's gate 13 (23,867 ms): `Compare-Object (Get-Content
    <U14's file>) (Get-Content <this file>)` prints nothing.
16. `node scripts/run-knip.mjs` exits 1 (15,832 ms). Saved to a file and compared with U14's gate 14
    output by `Compare-Object (Get-Content <U14's file>) (Get-Content <this file>)`, it differs in
    exactly two lines: `<=` `LargeTradeFtEvent  interface  packages/kit/src/types/events.ts:353:18`
    and `=>` the same with `:354:18`. G's `'MONITORING_ALERT',` in `CONTRACT_EVENT_TYPES` moves that
    line down by one; knip listed the interface before U15. `MonitoringAlertEvent` must not appear.
17. `node scripts/headless-tower.mjs`: last line `TOWER HEADLESS passed=85 failed=0
    console-errors=0`, exit 0 (24,532 ms). Tower loads the kit's mock `fixtures/events.ts`, which G
    changed.

**At batch 2's deploy:**

18. After `scripts/deploy.ps1` has recreated the products, from the main tree in PowerShell:
    ```powershell
    docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "from booksmart.websocket.server import VALID_TOPICS; from booksmart.monitoring.service import MonitoringService; print('MONITORING_ALERT' in VALID_TOPICS, hasattr(MonitoringService, '_publish_alert'))"
    ```
    prints `True True`. Before the deploy the same import prints `False False`, so the printed line
    is the new image's. The same two imports and `print`, saved as a script and piped into
    `python -` with `PYTHONPATH=src`, printed `True True` on scratch at `d53e099` (1,473 ms). The
    `False False` end follows from `main`: its `server.py` defines `VALID_TOPICS` and its
    `service.py` defines `MonitoringService`, and neither `MONITORING_ALERT` nor `_publish_alert`
    appears anywhere under `src/` on `main`, so an image built from `main` before batch 2 lands
    imports both names and prints `False False` (W151).
19. Batch 2's `Dnnn` row for P6 (protocol, batch end) names U15's change: every monitoring alert
    that fires is sent to WebSocket clients as a `MONITORING_ALERT` frame equal to its stored
    `monitoring_alerts` row, published after the row is queued and before the Telegram send, so a
    frame means the rule fired, not that Telegram took the message; the server replays the last 50
    to a reconnecting client. No page reads the frame until U17.

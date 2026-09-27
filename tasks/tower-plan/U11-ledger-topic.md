# U11: P4, the LEDGER topic published from the gate (three commits and a mutation pass)

Read `tasks/tower-plan/U00-rules.md` first. This brief is `tasks/tower-plan/U11-ledger-topic.md`.

**What and why.** The emission gate evaluates each side once per ledger cycle, and every evaluation
is stored in `public.ledger_gate_decisions`, whatever it decided. Tower's CASE page needs those
decisions live as well as on reload, so this unit puts each one on the event bus as
`GateDecisionLogged` and sends it to WebSocket clients as a `LEDGER` frame. The frame is built by
the same function that builds the stored row, so CASE reads one shape either way. The publish is
the last call in `_flush_ledger`, after the stored row and the arm, so a fault in it costs neither.
This is the signal and emission path, so the unit ends with a mutation pass. It makes three
commits, then the pass:

1. **P (prefactor):** the event class alone, in `ledger.py`. Nothing uses it yet and no behaviour
   changes; the red tests import it, so it has to exist before them.
2. **R (red):** the contract lists `LEDGER`; the Python contract test gets a fixture; new tests pin
   the frame, its equality with the history row, the replay ring, the topic, and the runner's
   publish; the publish allowlist names the new call. Five runner tests, 37 websocket tests and
   one kit contract test fail.
3. **G (green):** the publish in the runner, the serializer, the server's three registrations
   (event type, topic, replay ring), and the kit's type and mock.
4. **M (mutation, no commit):** thirteen single changes to G's code. Each is applied, the tests
   run and must fail, and the change is reverted, leaving the tree clean.

Every change is given below as exact text. Change no other line of these files, and change no other
file: `src/booksmart/episodes/ledger.py`, `frontend/contract/ws_contract.json`,
`tests/websocket/_events.py`, `tests/websocket/test_frontend_contract.py`,
`tests/websocket/test_new_events.py`, `tests/websocket/test_replay_persistence.py`,
`tests/websocket/test_subscriptions.py`, `tests/episodes/test_episode_runner.py`,
`src/booksmart/episodes/runner.py`, `src/booksmart/websocket/serializers.py`,
`src/booksmart/websocket/server.py`, `frontend/packages/kit/src/types/events.ts`,
`frontend/packages/kit/src/services/mock/fixtures/events.ts`.

---

## Step P (prefactor): the bus event

#### P.1 EDIT `src/booksmart/episodes/ledger.py`

```find
    changelog: str | None


class BiasLedger:
```

```replace
    changelog: str | None


@dataclass(frozen=True)
class GateDecisionLogged:
    """One gate evaluation, put on the bus for Tower's LEDGER topic (TD9 item 2).

    Carries the three inputs of ``core.models.gate_decision_to_row_dict``, so the
    live frame and the stored row are built by one function. Here beside
    ``EpisodeArmed`` for the same import-cycle reason.
    """

    instrument: str
    decision: EmissionDecision
    decay_half_life_s: float


class BiasLedger:
```

### Run step P

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md P`
   - Expect: `OP P.1 EDIT src/booksmart/episodes/ledger.py`, then `APPLY P ok ops=1 files-written=1
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/episodes/test_episode_runner.py --tb=line`
   - Expect: `119 passed`, then `CHECK pytest exit=0`. That is the file's count before this unit;
     nothing uses the class yet.
3. `node tasks/tower-plan/check.mjs ruff src/booksmart/episodes/ledger.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
4. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U11-ledger-topic.md P`
   - Expect: `STAGED M	src/booksmart/episodes/ledger.py`; the commit hook's `All checks passed!`;
     git's own `[<branch> <sha>] refactor(episodes): ...` summary with `1 file changed, 14
     insertions(+)`; then `COMMIT P ok sha=<sha> files=1`.

#### P COMMIT

```message
refactor(episodes): add the gate decision bus event

GateDecisionLogged carries one emission-gate evaluation with the
ledger's instrument and decay half-life, the three inputs of the
function that builds the stored ledger_gate_decisions row. It sits
beside EpisodeArmed in ledger.py for the same import-cycle reason.
Nothing publishes or reads it yet; the next two commits pin and add
the LEDGER topic that does.

Step P of U11 in tasks/tower-plan.md.
```

---

## Step R (red): the contract and the tests expect the topic

#### R.1 EDIT `frontend/contract/ws_contract.json`

```find
    "NEWS_STATE": ["events", "headlines"]
```

```replace
    "NEWS_STATE": ["events", "headlines"],
    "LEDGER": ["ts", "instrument", "side", "emit", "enabled", "conviction", "raw_conviction", "threshold", "conviction_met", "confirmation_is_new", "fresh_type", "fresh_age_s", "decay_half_life_s", "freshness_window_s", "reason"]
```

#### R.2 EDIT `tests/websocket/_events.py`

```find
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
```

```replace
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
from booksmart.episodes.ledger import EmissionDecision, EvidenceContribution, GateDecisionLogged
```

#### R.3 EDIT `tests/websocket/_events.py`

```find
        priors={"reclaim_window_minutes": 5},
    )
```

```replace
        priors={"reclaim_window_minutes": 5},
    )


def make_gate_decision_logged(*, side: str = "LONG") -> GateDecisionLogged:
    """One emitting gate decision (TD9 item 2), confirmed by an episode 120 s before it."""
    fresh = EvidenceContribution(
        at=TS - timedelta(seconds=120),
        weight=0.1,
        episode_type="LOADING_AGGRESSIVE",
        side=side,
        verdict=EpisodeVerdict.PROMOTED,
        level_price=2348.0,
    )
    decision = EmissionDecision(
        side=side,
        at=TS,
        emit=True,
        enabled=True,
        conviction=0.52,
        raw_conviction=0.52,
        threshold=0.36,
        conviction_met=True,
        fresh_confirmation=fresh,
        freshness_window_s=900.0,
    )
    return GateDecisionLogged(instrument="GCZ6", decision=decision, decay_half_life_s=3600.0)
```

#### R.4 EDIT `tests/websocket/test_frontend_contract.py`

```find
        "EPISODE": S.serialize(E.make_episode()),
```

```replace
        "EPISODE": S.serialize(E.make_episode()),
        "LEDGER": S.serialize(E.make_gate_decision_logged()),
```

#### R.5 EDIT `tests/websocket/test_new_events.py`

```find
    make_episode,
    make_killzone_update,
```

```replace
    make_episode,
    make_gate_decision_logged,
    make_killzone_update,
```

#### R.6 EDIT `tests/websocket/test_new_events.py`

```find
from booksmart.core.types import BBO, Side, TradeEvent
```

```replace
from booksmart.core.models import GateDecisionLogModel, gate_decision_to_row_dict
from booksmart.core.types import BBO, Side, TradeEvent
```

#### R.7 EDIT `tests/websocket/test_new_events.py`

```find
from booksmart.websocket import serializers as S
```

```replace
from booksmart.websocket import serializers as S
from booksmart.websocket.history_api import normalize_gate_decision_history
```

#### R.8 EDIT `tests/websocket/test_new_events.py`

```find
    out = S.serialize(make_episode())
    assert "priors" not in out
```

```replace
    out = S.serialize(make_episode())
    assert "priors" not in out


# ── LEDGER (TD9 item 2, the emission gate's record) ───────────────────────────


def test_ledger_frame_is_the_stored_row_under_the_contract_names() -> None:
    out = S.serialize(make_gate_decision_logged())
    assert out["eventType"] == "LEDGER"
    assert set(out) - {"eventType"} == _contract_fields("LEDGER")
    assert out["ts"] == TS.isoformat()
    assert out["instrument"] == "GCZ6"
    assert out["fresh_type"] == "LOADING_AGGRESSIVE"
    assert out["fresh_age_s"] == 120.0
    assert out["decay_half_life_s"] == 3600.0
    assert out["reason"] == "conviction 0.52 confirmed by LOADING_AGGRESSIVE"
    # A datetime left in the frame raises here, not in _on_event, which swallows it.
    json.dumps(out)


def test_ledger_frame_equals_the_history_row_of_the_same_decision() -> None:
    """One decision, one shape, whichever way CASE reads it: live, or on reload
    through the ``ledger_gate_decisions`` domain."""
    logged = make_gate_decision_logged()
    stored = GateDecisionLogModel(
        **gate_decision_to_row_dict(
            logged.decision,
            instrument=logged.instrument,
            decay_half_life_s=logged.decay_half_life_s,
        )
    )
    frame = S.serialize(logged)
    del frame["eventType"]
    assert frame == normalize_gate_decision_history(stored)
```

#### R.9 EDIT `tests/websocket/test_replay_persistence.py`

```find
from _events import make_episode
```

```replace
from _events import make_episode, make_gate_decision_logged
```

#### R.10 EDIT `tests/websocket/test_replay_persistence.py`

```find
    assert frames[0]["episode_type"] == "STOP_RUN_RECLAIM"
    assert frames[0]["verdict"] == "PROMOTED"
```

```replace
    assert frames[0]["episode_type"] == "STOP_RUN_RECLAIM"
    assert frames[0]["verdict"] == "PROMOTED"


# ── LEDGER replay class (TD9 item 2) ──────────────────────────────────────────


async def test_published_gate_decisions_replay_in_order_on_reconnect() -> None:
    """The whole live seam, as for EPISODE: serialized, buffered and replayed. A ring,
    so a reconnecting CASE page gets the recent decisions back, oldest first, and not
    only the newest."""
    server = _server()
    server._install_subscriptions()

    # publish awaits _on_event's task, so the frame is buffered when it returns.
    await server._event_bus.publish(make_gate_decision_logged())
    await server._event_bus.publish(make_gate_decision_logged(side="SHORT"))

    ws = _FakeWS()
    _register(server, ws)
    await server._replay_buffer(ws)

    frames = [json.loads(m) for m in _replayed(server, ws)]
    assert [f["eventType"] for f in frames] == ["LEDGER", "LEDGER"]
    assert [f["side"] for f in frames] == ["LONG", "SHORT"]
```

#### R.11 EDIT `tests/websocket/test_subscriptions.py`

```find
    assert server._topics_allow(ws, "TRADE") is False


def _capture_reply(sink: list[dict]):
```

```replace
    assert server._topics_allow(ws, "TRADE") is False


async def test_ledger_topic_is_registered() -> None:
    """The consequence ``test_episode_topic_is_registered`` pins, for LEDGER: the
    subscribe is accepted and the recorded set is what filters. Rejected, the client
    would get every stream on the server and no error anywhere."""
    server = _make_server()
    ws = _wire_client(server)
    replies: list[dict] = []
    server._send_reply = _capture_reply(replies)

    await server._handle_subscribe(ws, {"topics": ["LEDGER"]}, "r5")

    assert replies[0]["ok"] is True, replies[0]
    assert server._topics_allow(ws, "LEDGER") is True
    assert server._topics_allow(ws, "TRADE") is False


def _capture_reply(sink: list[dict]):
```

#### R.12 EDIT `tests/episodes/test_episode_runner.py`

```find
from booksmart.episodes.ledger import BiasLedger, EpisodeArmed, LedgerConfig
```

```replace
from booksmart.episodes.ledger import BiasLedger, EpisodeArmed, GateDecisionLogged, LedgerConfig
```

#### R.13 EDIT `tests/episodes/test_episode_runner.py`

```find
        ("runner.py", "_arm", "publish_sync"),
    }
)
```

```replace
        ("runner.py", "_arm", "publish_sync"),
        # TD9 item 2: every gate decision, for Tower's LEDGER topic; a decision, not a payload.
        ("runner.py", "_publish_gate_decision", "publish_sync"),
    }
)
```

#### R.14 EDIT `tests/episodes/test_episode_runner.py`

```find
    (row,) = _gate_rows(writer)
    assert row["decay_half_life_s"] == 1200.0
    assert row["freshness_window_s"] == 600.0
```

```replace
    (row,) = _gate_rows(writer)
    assert row["decay_half_life_s"] == 1200.0
    assert row["freshness_window_s"] == 600.0


# --- TD9 item 2: every gate decision goes out for Tower's LEDGER topic ---------


class _GateFrameSpy:
    """Sync for the same reason `_BusSpy` is: one `sleep(0)` is then enough."""

    def __init__(self) -> None:
        self.seen: list[GateDecisionLogged] = []

    def __call__(self, event: GateDecisionLogged) -> None:
        self.seen.append(event)


def _spied_bus() -> tuple[EventBus, _GateFrameSpy]:
    bus = EventBus()
    spy = _GateFrameSpy()
    bus.subscribe(GateDecisionLogged, spy)
    return bus, spy


async def test_every_gate_decision_goes_out_while_the_breaker_is_pulled():
    """The topic is the gate's record, so the decisions that matter most are the
    ones that did not arm, as with the stored row. The frame carries the stored
    row's decision, under the same instrument and stamp."""
    bus, spy = _spied_bus()
    runner, writer = _runner(ledger=BiasLedger("GCZ6"), emission_enabled=lambda: False)
    runner.subscribe(bus)

    _feed(runner, _fixture_stream(_by_id(1714)))
    await asyncio.sleep(0)

    (row,) = _gate_rows(writer)
    (logged,) = spy.seen
    assert logged.instrument == row["instrument"] == "GCZ6"
    assert logged.decision.at == row["at"]
    assert logged.decision.side == row["side"]
    assert logged.decision.emit is False
    assert logged.decision.enabled is False


async def test_the_published_instrument_follows_the_ledger_not_the_runner():
    """The stored row's argument, for the frame: a label from the runner reads the
    same until a rebind fails, and then names a contract nobody evaluated."""
    bus, spy = _spied_bus()
    ledger = BiasLedger("GCG7")
    runner, _ = _runner(instrument="GCZ6", ledger=ledger, emission_enabled=lambda: False)
    runner.subscribe(bus)

    _feed(runner, _fixture_stream(_by_id(1714)))
    await asyncio.sleep(0)

    (logged,) = spy.seen
    assert logged.instrument == "GCG7"


async def test_the_published_half_life_is_the_ledger_s_own():
    """Not the freshness window standing in for it: both are seconds on one config."""
    bus, spy = _spied_bus()
    ledger = BiasLedger(
        "GCZ6", LedgerConfig(decay_half_life_s=1200.0, freshness_window_s=600.0)
    )
    runner, _ = _runner(ledger=ledger, emission_enabled=lambda: False)
    runner.subscribe(bus)

    _feed(runner, _fixture_stream(_by_id(1714)))
    await asyncio.sleep(0)

    (logged,) = spy.seen
    assert logged.decay_half_life_s == 1200.0


class _LedgerHostileBus(EventBus):
    """Refuses the LEDGER frame and nothing else, for the reason `_ArmHostileBus`
    is selective: the arm's hand-off has to get through for the test to read it."""

    def publish_sync(self, event: object) -> None:
        if isinstance(event, GateDecisionLogged):
            raise RuntimeError("ledger frame refused")
        super().publish_sync(event)


async def test_a_refused_ledger_frame_costs_neither_the_gate_row_nor_the_arm():
    """The frame is published last, so a fault in it comes after the row is queued
    and the decision is armed. The `ledger_failed` line proves the refusal fired."""
    bus = _LedgerHostileBus()
    armed_spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, armed_spy)
    ledger = BiasLedger("GCZ6", LedgerConfig(conviction_threshold=0.05))
    runner, writer = _runner(ledger=ledger, emission_enabled=lambda: True)
    runner.subscribe(bus)

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))
    await asyncio.sleep(0)

    (row,) = _gate_rows(writer)
    assert row["emit"] is True
    (armed,) = armed_spy.seen
    assert armed.decision.emit is True
    assert any(e["event"] == "episodes.ledger_failed" for e in logs)
```

### Run step R

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md R`
   - Expect fourteen `OP` lines, `OP R.1 EDIT frontend/contract/ws_contract.json` to `OP R.14 EDIT
     tests/episodes/test_episode_runner.py`, each naming the file of its heading above; then
     `APPLY R ok ops=14 files-written=7 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/episodes/test_episode_runner.py --tb=line`
   - Expect `5 failed, 118 passed`, then `CHECK pytest exit=1`. The five `FAILED` lines, and no
     others:
     - `FAILED tests/episodes/test_episode_runner.py::test_the_episode_layer_publishes_nothing_back_onto_the_bus`
     - `FAILED tests/episodes/test_episode_runner.py::test_every_gate_decision_goes_out_while_the_breaker_is_pulled`
     - `FAILED tests/episodes/test_episode_runner.py::test_the_published_instrument_follows_the_ledger_not_the_runner`
     - `FAILED tests/episodes/test_episode_runner.py::test_the_published_half_life_is_the_ledger_s_own`
     - `FAILED tests/episodes/test_episode_runner.py::test_a_refused_ledger_frame_costs_neither_the_gate_row_nor_the_arm`
   - The reasons, in the `E` lines: the first says `Right contains one more item: ('runner.py',
     '_publish_gate_decision', 'publish_sync')` (the allowlist names a call that doesn't exist
     yet); the next three say `ValueError: not enough values to unpack (expected 1, got 0)` (no
     frame was published); the last says `assert False` under `where False = any(...)` (no
     `episodes.ledger_failed` log, because nothing published to refuse). Captured log lines are
     printed between them; they are expected.
3. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=line`
   - Expect `37 failed, 95 passed, 2 warnings`, then `CHECK pytest exit=1`. The two warnings are the
     `websockets` deprecation warnings these files print before this unit too. The 37 `FAILED`
     lines, and no others:
     - 32 lines `FAILED
       tests/websocket/test_frontend_contract.py::test_every_event_serializer_emits_contract_fields[<EVENT>]`,
       one for each of ABSORPTION, COB_SNAPSHOT, DELTA, DEPTH_SNAPSHOT, ECONOMIC_CALENDAR, EPISODE,
       HEDGING_PRESSURE, HELLO, KILLZONE_UPDATE, LARGE_TRADE, LARGE_TRADE_FT, LEDGER,
       LEVEL_REACTION, LIQUIDITY_KEY_LEVEL, LIQUIDITY_MARKER, MARKET_BRIEF, MARKET_HOLIDAY,
       NEWS_STATE, OPTIONS_LADDER, OPTIONS_STATUS, PRICE_TICK, REGIME_TRANSITION, REGIME_UPDATE,
       SIGNAL_CREATED, SIGNAL_UPDATED, SVI, SVI_ALERT, SWEEP, TRADE, UOA, UOA_STATUS and
       VOLUME_PROFILE. All of them fail, not only LEDGER, because the fixtures are built in one call
       that stops at the LEDGER one.
     - `FAILED tests/websocket/test_frontend_contract.py::test_every_contract_event_has_a_fixture`
     - `FAILED tests/websocket/test_new_events.py::test_ledger_frame_is_the_stored_row_under_the_contract_names`
     - `FAILED tests/websocket/test_new_events.py::test_ledger_frame_equals_the_history_row_of_the_same_decision`
     - `FAILED tests/websocket/test_replay_persistence.py::test_published_gate_decisions_replay_in_order_on_reconnect`
     - `FAILED tests/websocket/test_subscriptions.py::test_ledger_topic_is_registered`
   - The reasons, in the `E` lines: 35 say `ValueError: No serializer registered for
     GateDecisionLogged`; the replay test's says `AssertionError: assert [] == ['LEDGER',
     'LEDGER']`; the subscription test's shows a reply with `'unknown': ['LEDGER']`, `'error':
     'unknown_topic'` and `'ok': False`.
4. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts`
   - Expect `Tests  1 failed | 72 passed (73)`, then `CHECK vitest exit=1`. The failing test is
     `contract enumerations match ws_contract.json > event types equal the contract event keys`,
     and its diff shows the one line `-   "LEDGER",`: the contract has the event and the kit's list
     doesn't yet.
5. `node tasks/tower-plan/check.mjs ruff tests/websocket/_events.py tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py tests/episodes/test_episode_runner.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
6. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U11-ledger-topic.md R`
   - Expect seven `STAGED M` lines: `frontend/contract/ws_contract.json`,
     `tests/episodes/test_episode_runner.py`, `tests/websocket/_events.py`,
     `tests/websocket/test_frontend_contract.py`, `tests/websocket/test_new_events.py`,
     `tests/websocket/test_replay_persistence.py` and `tests/websocket/test_subscriptions.py`; the
     commit hook's `All checks passed!`; git's own `[<branch> <sha>] test(ws): ...` summary with `7
     files changed, 210 insertions(+), 3 deletions(-)`; then `COMMIT R ok sha=<sha> files=7`.

#### R COMMIT

```message
test(ws): pin every gate decision onto the ledger topic

TD9 item 2 puts each emission-gate evaluation on the wire as a LEDGER
frame. The contract lists its fifteen fields, the stored row's; the
Python contract test gets a fixture; new tests pin the frame against
the history row of the same decision, the replay ring, the topic, and
the runner's publish: every decision, breaker pulled or not, under the
ledger's instrument and half-life, and after the row and the arm, so
a refused frame costs neither. The publish allowlist names the new
call. Red: nothing serializes or publishes the event yet.

Step R of U11 in tasks/tower-plan.md.
```

---

## Step G (green): publish, serialize, register, and the kit

#### G.1 EDIT `src/booksmart/episodes/runner.py`

```find
from .ledger import BiasLedger, EmissionDecision, EpisodeArmed
```

```replace
from .ledger import BiasLedger, EmissionDecision, EpisodeArmed, GateDecisionLogged
```

#### G.2 EDIT `src/booksmart/episodes/runner.py`

```find
                self._arm(self.ledger.instrument, decision, line)
```

```replace
                self._arm(self.ledger.instrument, decision, line)
                self._publish_gate_decision(self.ledger, decision)
```

#### G.3 EDIT `src/booksmart/episodes/runner.py`

```find
        self._event_bus.publish_sync(
            EpisodeArmed(instrument=instrument, decision=decision, changelog=changelog)
        )
```

```replace
        self._event_bus.publish_sync(
            EpisodeArmed(instrument=instrument, decision=decision, changelog=changelog)
        )

    def _publish_gate_decision(self, ledger: BiasLedger, decision: EmissionDecision) -> None:
        """Put every gate evaluation on the bus for Tower's LEDGER topic (TD9 item 2).

        Whatever ``emit`` says, because the topic is the gate's record, not its
        output. Last in the flush, because the frame is the least durable of the
        three: a fault here costs neither the stored row nor the arm.
        """
        if self._event_bus is None:
            return
        self._event_bus.publish_sync(
            GateDecisionLogged(
                instrument=ledger.instrument,
                decision=decision,
                decay_half_life_s=ledger.config.decay_half_life_s,
            )
        )
```

#### G.4 EDIT `src/booksmart/websocket/serializers.py`

```find
from booksmart.core.timezone import to_local
```

```replace
from booksmart.core.models import gate_decision_to_row_dict
from booksmart.core.timezone import to_local
```

#### G.5 EDIT `src/booksmart/websocket/serializers.py`

```find
from booksmart.episodes.events import EpisodeEvent
```

```replace
from booksmart.episodes.events import EpisodeEvent
from booksmart.episodes.ledger import GateDecisionLogged
```

#### G.6 EDIT `src/booksmart/websocket/serializers.py`

```find
        "transitions": [[phase, at.isoformat()] for phase, at in event.transitions],
    }
```

```replace
        "transitions": [[phase, at.isoformat()] for phase, at in event.transitions],
    }


# LEDGER: one emission-gate evaluation, whatever it decided (TD9 item 2). Built by the
# row writer's own function, so the frame and the ``ledger_gate_decisions`` page are one
# shape; ``at`` ships as ``ts``, the name protocol.ts coerces, as EPISODE's stamp does.
@register(GateDecisionLogged)
def serialize_ledger(event: GateDecisionLogged) -> dict:
    """Serialize GateDecisionLogged to the LEDGER wire shape."""
    row = gate_decision_to_row_dict(
        event.decision, instrument=event.instrument, decay_half_life_s=event.decay_half_life_s
    )
    return {"eventType": "LEDGER", "ts": _serialize_datetime(row.pop("at")), **row}
```

#### G.7 EDIT `src/booksmart/websocket/server.py`

```find
from booksmart.episodes.events import EpisodeEvent
from booksmart.feeds.bars.series import SOURCE_HISTORY, SOURCE_LIVE
```

```replace
from booksmart.episodes.events import EpisodeEvent
from booksmart.episodes.ledger import GateDecisionLogged
from booksmart.feeds.bars.series import SOURCE_HISTORY, SOURCE_LIVE
```

#### G.8 EDIT `src/booksmart/websocket/server.py`

```find
    # misfiring detector is diagnosed on, so that gate would darken it exactly then.
    EpisodeEvent,
]
```

```replace
    # misfiring detector is diagnosed on, so that gate would darken it exactly then.
    EpisodeEvent,
    # TD9 item 2: every emission-gate decision, whatever it decided, for Tower's CASE
    # page. Read-only like EPISODE; the stored row and the arm come first in the flush.
    GateDecisionLogged,
]
```

#### G.9 EDIT `src/booksmart/websocket/server.py`

```find
        "EPISODE",
        "NEWS_STATE",
```

```replace
        "EPISODE",
        "LEDGER",
        "NEWS_STATE",
```

#### G.10 EDIT `src/booksmart/websocket/server.py`

```find
        "EPISODE": 50,
    }
```

```replace
        "EPISODE": 50,
        # A ring like EPISODE, one frame per gate evaluation. The busiest ledger, ES's,
        # averaged 156.4 rows a day over 7 days (tasks/tower-plan.md W134), so 50 frames
        # hold about its last 7.7 hours.
        "LEDGER": 50,
    }
```

#### G.11 EDIT `frontend/packages/kit/src/types/events.ts`

```find
  'EPISODE',
  'NEWS_STATE',
] as const;
```

```replace
  'EPISODE',
  'NEWS_STATE',
  'LEDGER',
] as const;
```

#### G.12 EDIT `frontend/packages/kit/src/types/events.ts`

```find
  /** `[{key, title, ts}, ...]`, newest first. */
  headlines: unknown;
}
```

```replace
  /** `[{key, title, ts}, ...]`, newest first. */
  headlines: unknown;
}

/**
 * One emission-gate evaluation, whatever it decided (TD9 item 2): the fifteen
 * fields the `ledger_gate_decisions` history domain ships, so CASE reads one
 * shape live and on reload. `ts` is the decision's exchange stamp, ISO on the
 * wire.
 *
 * @public flat wire payload; mirrored by WireEventMap (contract surface).
 */
export interface LedgerEvent {
  eventType: 'LEDGER';
  ts: string;
  instrument: string;
  side: string;
  emit: boolean;
  enabled: boolean;
  conviction: number;
  raw_conviction: number;
  threshold: number;
  conviction_met: boolean;
  confirmation_is_new: boolean;
  fresh_type: string | null;
  fresh_age_s: number | null;
  decay_half_life_s: number;
  freshness_window_s: number;
  reason: string;
}
```

#### G.13 EDIT `frontend/packages/kit/src/types/events.ts`

```find
  NEWS_STATE: NewsStateEvent;
}
```

```replace
  NEWS_STATE: NewsStateEvent;
  LEDGER: LedgerEvent;
}
```

#### G.14 EDIT `frontend/packages/kit/src/services/mock/fixtures/events.ts`

```find
    reason: ledgerReason(gate, side, conviction, threshold, atS - (freshAgeS ?? 0)),
  };
}
```

```replace
    reason: ledgerReason(gate, side, conviction, threshold, atS - (freshAgeS ?? 0)),
  };
}

function buildLedger(product: ProductId, rng: Rng): Record<string, unknown> {
  const atS = MOCK_LIVE_BASE_S + 3600 + randInt(rng, 0, 3600);
  return {
    eventType: 'LEDGER',
    // ISO and named `ts`, as the backend ships it; see `LedgerEvent` in types/events.
    ts: new Date(atS * 1000).toISOString(),
    ...ledgerFields(product, pick(rng, LEDGER_CASES), rng, atS),
  };
}
```

#### G.15 EDIT `frontend/packages/kit/src/services/mock/fixtures/events.ts`

```find
  NEWS_STATE: buildNewsState,
};
```

```replace
  NEWS_STATE: buildNewsState,
  LEDGER: buildLedger,
};
```

### Run step G

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md G`
   - Expect fifteen `OP` lines, `OP G.1 EDIT src/booksmart/episodes/runner.py` to `OP G.15 EDIT
     frontend/packages/kit/src/services/mock/fixtures/events.ts`, each naming the file of its
     heading above; then `APPLY G ok ops=15 files-written=5 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/episodes/test_episode_runner.py --tb=line`
   - Expect `123 passed`, then `CHECK pytest exit=0`.
3. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=line`
   - Expect `132 passed, 2 warnings` (the same two `websockets` deprecation warnings), then `CHECK
     pytest exit=0`.
4. `node tasks/tower-plan/check.mjs vitest packages/kit/src/services/mock/fixtures/contract.test.ts`
   - Expect `Tests  74 passed (74)`, then `CHECK vitest exit=0`. The new test is the mock fixture's
     LEDGER case.
5. `node tasks/tower-plan/check.mjs ruff src/booksmart/episodes/runner.py src/booksmart/websocket/serializers.py src/booksmart/websocket/server.py`
   - Expect: `All checks passed!`, then `CHECK ruff exit=0`.
6. `node tasks/tower-plan/check.mjs eslint packages/kit/src/types/events.ts packages/kit/src/services/mock/fixtures/events.ts`
   - Expect nothing but `CHECK eslint exit=0`.
7. `node tasks/tower-plan/commit-step.mjs tasks/tower-plan/U11-ledger-topic.md G`
   - Expect five `STAGED M` lines: `frontend/packages/kit/src/services/mock/fixtures/events.ts`,
     `frontend/packages/kit/src/types/events.ts`, `src/booksmart/episodes/runner.py`,
     `src/booksmart/websocket/serializers.py` and `src/booksmart/websocket/server.py`; the commit
     hook's `All checks passed!`; git's own `[<branch> <sha>] feat(ws): ...` summary with `5 files
     changed, 82 insertions(+), 1 deletion(-)`; then `COMMIT G ok sha=<sha> files=5`. The one
     deletion is the runner's import line, which G.1 replaces.

#### G COMMIT

```message
feat(ws): publish every gate decision to the ledger topic

The episode runner puts each emission-gate evaluation on the bus as
GateDecisionLogged, last in the ledger flush so a fault in it costs
neither the stored row nor the arm, and whatever emit says, because
the topic is the gate's record. The server serializes it with the
row writer's own function, so the LEDGER frame equals the
ledger_gate_decisions history row, and keeps the last 50 in a replay
ring. The kit names the event and its type, and the mock builds it
from the shared ledgerFields.

Step G of U11 in tasks/tower-plan.md.
```

---

## Step M (mutation): every guard G added must be caught

Thirteen mutants, each one small wrong version of G's code. Each runs as four commands: apply the
mutant, run the tests (they **must fail**, with exactly the `FAILED` lines named), apply the
revert, and check the tree is clean. Nothing in step M is committed.

- If a mutant's test command ends `CHECK pytest exit=0`, the mutant **survived**. STOP there: don't
  apply its revert, leave the tree as it is, and report the mutant id and the whole output.
- The `FAILED` lines must be exactly the ones named, no more and no fewer. Any difference is a STOP,
  as U00 says; don't apply the revert in that case either.
- `CHECK clean exit=0 lines=0` after each revert means the files are back to commit G, byte for
  byte. Any other `lines=` count is a STOP.

### Mutant M1: the publish without its bus check

#### M1.1 EDIT `src/booksmart/episodes/runner.py`

```find
        if self._event_bus is None:
            return
        self._event_bus.publish_sync(
            GateDecisionLogged(
```

```replace
        self._event_bus.publish_sync(
            GateDecisionLogged(
```

#### M1R.1 EDIT `src/booksmart/episodes/runner.py`

```find
        self._event_bus.publish_sync(
            GateDecisionLogged(
```

```replace
        if self._event_bus is None:
            return
        self._event_bus.publish_sync(
            GateDecisionLogged(
```

### Run mutant M1

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M1`
   - Expect: `OP M1.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M1 ok ops=1 files-written=1
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/episodes/test_episode_runner.py --tb=no`
   - Expect `3 failed, 120 passed`, then `CHECK pytest exit=1`, with exactly these `FAILED` lines
     (runners with no bus now log `episodes.ledger_failed` on every flush):
     - `FAILED tests/episodes/test_episode_runner.py::test_a_stub_ledger_is_not_silently_taking_the_failure_path`
     - `FAILED tests/episodes/test_episode_runner.py::test_a_runner_that_was_never_subscribed_arms_nothing_and_does_not_fault`
     - `FAILED tests/episodes/test_episode_runner.py::test_a_refused_gate_row_is_not_reported_as_a_ledger_failure`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M1R`
   - Expect: `OP M1R.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M1R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M2: publish only a decision that emitted

#### M2.1 EDIT `src/booksmart/episodes/runner.py`

```find
        if self._event_bus is None:
            return
        self._event_bus.publish_sync(
            GateDecisionLogged(
```

```replace
        if self._event_bus is None or not decision.emit:
            return
        self._event_bus.publish_sync(
            GateDecisionLogged(
```

#### M2R.1 EDIT `src/booksmart/episodes/runner.py`

```find
        if self._event_bus is None or not decision.emit:
            return
        self._event_bus.publish_sync(
            GateDecisionLogged(
```

```replace
        if self._event_bus is None:
            return
        self._event_bus.publish_sync(
            GateDecisionLogged(
```

### Run mutant M2

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M2`
   - Expect: `OP M2.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M2 ok ops=1 files-written=1
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/episodes/test_episode_runner.py --tb=no`
   - Expect `3 failed, 120 passed`, then `CHECK pytest exit=1`, with exactly these `FAILED` lines:
     - `FAILED tests/episodes/test_episode_runner.py::test_every_gate_decision_goes_out_while_the_breaker_is_pulled`
     - `FAILED tests/episodes/test_episode_runner.py::test_the_published_instrument_follows_the_ledger_not_the_runner`
     - `FAILED tests/episodes/test_episode_runner.py::test_the_published_half_life_is_the_ledger_s_own`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M2R`
   - Expect: `OP M2R.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M2R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M3: publish only while the breaker is on

#### M3.1 EDIT `src/booksmart/episodes/runner.py`

```find
        if self._event_bus is None:
            return
        self._event_bus.publish_sync(
            GateDecisionLogged(
```

```replace
        if self._event_bus is None or not decision.enabled:
            return
        self._event_bus.publish_sync(
            GateDecisionLogged(
```

#### M3R.1 EDIT `src/booksmart/episodes/runner.py`

```find
        if self._event_bus is None or not decision.enabled:
            return
        self._event_bus.publish_sync(
            GateDecisionLogged(
```

```replace
        if self._event_bus is None:
            return
        self._event_bus.publish_sync(
            GateDecisionLogged(
```

### Run mutant M3

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M3`
   - Expect: `OP M3.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M3 ok ops=1 files-written=1
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/episodes/test_episode_runner.py --tb=no`
   - Expect `3 failed, 120 passed`, then `CHECK pytest exit=1`, with exactly these `FAILED` lines:
     - `FAILED tests/episodes/test_episode_runner.py::test_every_gate_decision_goes_out_while_the_breaker_is_pulled`
     - `FAILED tests/episodes/test_episode_runner.py::test_the_published_instrument_follows_the_ledger_not_the_runner`
     - `FAILED tests/episodes/test_episode_runner.py::test_the_published_half_life_is_the_ledger_s_own`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M3R`
   - Expect: `OP M3R.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M3R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M4: the runner's instrument instead of the ledger's

#### M4.1 EDIT `src/booksmart/episodes/runner.py`

```find
            GateDecisionLogged(
                instrument=ledger.instrument,
```

```replace
            GateDecisionLogged(
                instrument=self.instrument,
```

#### M4R.1 EDIT `src/booksmart/episodes/runner.py`

```find
            GateDecisionLogged(
                instrument=self.instrument,
```

```replace
            GateDecisionLogged(
                instrument=ledger.instrument,
```

### Run mutant M4

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M4`
   - Expect: `OP M4.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M4 ok ops=1 files-written=1
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/episodes/test_episode_runner.py --tb=no`
   - Expect `1 failed, 122 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line:
     - `FAILED tests/episodes/test_episode_runner.py::test_the_published_instrument_follows_the_ledger_not_the_runner`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M4R`
   - Expect: `OP M4R.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M4R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M5: the freshness window standing in for the half-life

#### M5.1 EDIT `src/booksmart/episodes/runner.py`

```find
                decision=decision,
                decay_half_life_s=ledger.config.decay_half_life_s,
```

```replace
                decision=decision,
                decay_half_life_s=ledger.config.freshness_window_s,
```

#### M5R.1 EDIT `src/booksmart/episodes/runner.py`

```find
                decision=decision,
                decay_half_life_s=ledger.config.freshness_window_s,
```

```replace
                decision=decision,
                decay_half_life_s=ledger.config.decay_half_life_s,
```

### Run mutant M5

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M5`
   - Expect: `OP M5.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M5 ok ops=1 files-written=1
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/episodes/test_episode_runner.py --tb=no`
   - Expect `1 failed, 122 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line:
     - `FAILED tests/episodes/test_episode_runner.py::test_the_published_half_life_is_the_ledger_s_own`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M5R`
   - Expect: `OP M5R.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M5R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M6: the publish first in the flush

#### M6.1 EDIT `src/booksmart/episodes/runner.py`

```find
                self._store_gate_decision(decision)
                self._arm(self.ledger.instrument, decision, line)
                self._publish_gate_decision(self.ledger, decision)
```

```replace
                self._publish_gate_decision(self.ledger, decision)
                self._store_gate_decision(decision)
                self._arm(self.ledger.instrument, decision, line)
```

#### M6R.1 EDIT `src/booksmart/episodes/runner.py`

```find
                self._publish_gate_decision(self.ledger, decision)
                self._store_gate_decision(decision)
                self._arm(self.ledger.instrument, decision, line)
```

```replace
                self._store_gate_decision(decision)
                self._arm(self.ledger.instrument, decision, line)
                self._publish_gate_decision(self.ledger, decision)
```

### Run mutant M6

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M6`
   - Expect: `OP M6.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M6 ok ops=1 files-written=1
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/episodes/test_episode_runner.py --tb=no`
   - Expect `1 failed, 122 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line:
     - `FAILED tests/episodes/test_episode_runner.py::test_a_refused_ledger_frame_costs_neither_the_gate_row_nor_the_arm`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M6R`
   - Expect: `OP M6R.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M6R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M7: the publish between the stored row and the arm

#### M7.1 EDIT `src/booksmart/episodes/runner.py`

```find
                self._store_gate_decision(decision)
                self._arm(self.ledger.instrument, decision, line)
                self._publish_gate_decision(self.ledger, decision)
```

```replace
                self._store_gate_decision(decision)
                self._publish_gate_decision(self.ledger, decision)
                self._arm(self.ledger.instrument, decision, line)
```

#### M7R.1 EDIT `src/booksmart/episodes/runner.py`

```find
                self._store_gate_decision(decision)
                self._publish_gate_decision(self.ledger, decision)
                self._arm(self.ledger.instrument, decision, line)
```

```replace
                self._store_gate_decision(decision)
                self._arm(self.ledger.instrument, decision, line)
                self._publish_gate_decision(self.ledger, decision)
```

### Run mutant M7

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M7`
   - Expect: `OP M7.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M7 ok ops=1 files-written=1
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/episodes/test_episode_runner.py --tb=no`
   - Expect `1 failed, 122 passed`, then `CHECK pytest exit=1`, with exactly this `FAILED` line:
     - `FAILED tests/episodes/test_episode_runner.py::test_a_refused_ledger_frame_costs_neither_the_gate_row_nor_the_arm`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M7R`
   - Expect: `OP M7R.1 EDIT src/booksmart/episodes/runner.py`, then `APPLY M7R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M8: the server never subscribes to the event

#### M8.1 EDIT `src/booksmart/websocket/server.py`

```find
    # page. Read-only like EPISODE; the stored row and the arm come first in the flush.
    GateDecisionLogged,
]
```

```replace
    # page. Read-only like EPISODE; the stored row and the arm come first in the flush.
]
```

#### M8R.1 EDIT `src/booksmart/websocket/server.py`

```find
    # page. Read-only like EPISODE; the stored row and the arm come first in the flush.
]
```

```replace
    # page. Read-only like EPISODE; the stored row and the arm come first in the flush.
    GateDecisionLogged,
]
```

### Run mutant M8

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M8`
   - Expect: `OP M8.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M8 ok ops=1 files-written=1
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `1 failed, 131 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly this
     `FAILED` line:
     - `FAILED tests/websocket/test_replay_persistence.py::test_published_gate_decisions_replay_in_order_on_reconnect`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M8R`
   - Expect: `OP M8R.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M8R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M9: no replay ring for the frame

#### M9.1 EDIT `src/booksmart/websocket/server.py`

```find
        "LEDGER": 50,
    }
```

```replace
    }
```

#### M9R.1 EDIT `src/booksmart/websocket/server.py`

```find
        # hold about its last 7.7 hours.
    }
```

```replace
        # hold about its last 7.7 hours.
        "LEDGER": 50,
    }
```

### Run mutant M9

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M9`
   - Expect: `OP M9.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M9 ok ops=1 files-written=1
     moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `1 failed, 131 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly this
     `FAILED` line:
     - `FAILED tests/websocket/test_replay_persistence.py::test_published_gate_decisions_replay_in_order_on_reconnect`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M9R`
   - Expect: `OP M9R.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M9R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M10: the frame kept as latest-only instead of a ring

#### M10.1 EDIT `src/booksmart/websocket/server.py`

```find
            "NEWS_STATE",
        }
    )
```

```replace
            "NEWS_STATE",
            "LEDGER",
        }
    )
```

#### M10R.1 EDIT `src/booksmart/websocket/server.py`

```find
            "NEWS_STATE",
            "LEDGER",
        }
    )
```

```replace
            "NEWS_STATE",
        }
    )
```

### Run mutant M10

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M10`
   - Expect: `OP M10.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M10 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `1 failed, 131 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly this
     `FAILED` line:
     - `FAILED tests/websocket/test_replay_persistence.py::test_published_gate_decisions_replay_in_order_on_reconnect`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M10R`
   - Expect: `OP M10R.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M10R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M11: the topic missing from the valid set

#### M11.1 EDIT `src/booksmart/websocket/server.py`

```find
        "EPISODE",
        "LEDGER",
        "NEWS_STATE",
```

```replace
        "EPISODE",
        "NEWS_STATE",
```

#### M11R.1 EDIT `src/booksmart/websocket/server.py`

```find
        "EPISODE",
        "NEWS_STATE",
```

```replace
        "EPISODE",
        "LEDGER",
        "NEWS_STATE",
```

### Run mutant M11

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M11`
   - Expect: `OP M11.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M11 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `1 failed, 131 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly this
     `FAILED` line:
     - `FAILED tests/websocket/test_subscriptions.py::test_ledger_topic_is_registered`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M11R`
   - Expect: `OP M11R.1 EDIT src/booksmart/websocket/server.py`, then `APPLY M11R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M12: the stamp left as a datetime

#### M12.1 EDIT `src/booksmart/websocket/serializers.py`

```find
    return {"eventType": "LEDGER", "ts": _serialize_datetime(row.pop("at")), **row}
```

```replace
    return {"eventType": "LEDGER", "ts": row.pop("at"), **row}
```

#### M12R.1 EDIT `src/booksmart/websocket/serializers.py`

```find
    return {"eventType": "LEDGER", "ts": row.pop("at"), **row}
```

```replace
    return {"eventType": "LEDGER", "ts": _serialize_datetime(row.pop("at")), **row}
```

### Run mutant M12

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M12`
   - Expect: `OP M12.1 EDIT src/booksmart/websocket/serializers.py`, then `APPLY M12 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `3 failed, 129 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly these
     `FAILED` lines:
     - `FAILED tests/websocket/test_new_events.py::test_ledger_frame_is_the_stored_row_under_the_contract_names`
     - `FAILED tests/websocket/test_new_events.py::test_ledger_frame_equals_the_history_row_of_the_same_decision`
     - `FAILED tests/websocket/test_replay_persistence.py::test_published_gate_decisions_replay_in_order_on_reconnect`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M12R`
   - Expect: `OP M12R.1 EDIT src/booksmart/websocket/serializers.py`, then `APPLY M12R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

### Mutant M13: the stamp shipped under both names

#### M13.1 EDIT `src/booksmart/websocket/serializers.py`

```find
    return {"eventType": "LEDGER", "ts": _serialize_datetime(row.pop("at")), **row}
```

```replace
    return {"eventType": "LEDGER", "ts": _serialize_datetime(row["at"]), **row}
```

#### M13R.1 EDIT `src/booksmart/websocket/serializers.py`

```find
    return {"eventType": "LEDGER", "ts": _serialize_datetime(row["at"]), **row}
```

```replace
    return {"eventType": "LEDGER", "ts": _serialize_datetime(row.pop("at")), **row}
```

### Run mutant M13

1. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M13`
   - Expect: `OP M13.1 EDIT src/booksmart/websocket/serializers.py`, then `APPLY M13 ok ops=1
     files-written=1 moved=0 deleted=0`.
2. `node tasks/tower-plan/check.mjs pytest tests/websocket/test_frontend_contract.py tests/websocket/test_new_events.py tests/websocket/test_replay_persistence.py tests/websocket/test_subscriptions.py --tb=no`
   - Expect `3 failed, 129 passed, 2 warnings`, then `CHECK pytest exit=1`, with exactly these
     `FAILED` lines:
     - `FAILED tests/websocket/test_new_events.py::test_ledger_frame_is_the_stored_row_under_the_contract_names`
     - `FAILED tests/websocket/test_new_events.py::test_ledger_frame_equals_the_history_row_of_the_same_decision`
     - `FAILED tests/websocket/test_replay_persistence.py::test_published_gate_decisions_replay_in_order_on_reconnect`
3. `node tasks/tower-plan/apply-edits.mjs tasks/tower-plan/U11-ledger-topic.md M13R`
   - Expect: `OP M13R.1 EDIT src/booksmart/websocket/serializers.py`, then `APPLY M13R ok ops=1
     files-written=1 moved=0 deleted=0`.
4. `node tasks/tower-plan/check.mjs clean`
   - Expect: `CHECK clean exit=0 lines=0`.

---

## Orchestrator gates

These are the orchestrator's, not the implementer's. `<path>` is U11's worktree and `<base>` the
sha it was cut from (U10's last commit on `tower/integration`). `<P>`, `<R>` and `<G>` are the
unit's three commits. Times are the dry run's on scratch (`tasks/tower-plan.md`, W138 and W139).
U11 is a high-risk unit on the signal and emission path (unit map, RK4).

**Before dispatch:**

1. **G3 is open: TO12 has been ruled.** If it hasn't, STOP (CONTRACT, G3). It was ruled as
   recommended on 2026-09-26 (`tasks/operator-rulings.md` at `cf75f408`, PR280), so this gate is
   satisfied; PR177's "it hadn't" expired that day.
2. U11 chains on U10, so `tower/integration` holds U10's two commits: `git log --oneline -2
   tower/integration` prints `<G> feat(history): serve the ledger gate decisions` and `<R>
   test(history): pin the ledger gate decisions domain`, in that order.
3. The protocol's steps 1 and 2 (worktree, `npm ci`, the warm-up). Python needs no warm-up: in a
   new worktree with no bytecode under `src/` or `tests/`, R's two pytest commands took 6,131 ms
   and 6,922 ms.
4. The protocol's step 3, the dispatch.

**After the report** (protocol step 4 first):

5. `git -C <path> log --oneline <base>..HEAD` prints three lines: `<G> feat(ws): publish every gate
   decision to the ledger topic`, `<R> test(ws): pin every gate decision onto the ledger topic` and
   `<P> refactor(episodes): add the gate decision bus event`.
6. **P holds the class, R the tests and the contract, G the code and the kit.** `git -C <path> show
   --name-only --format= <P>` prints exactly `src/booksmart/episodes/ledger.py`. The same for
   `<R>` prints exactly `frontend/contract/ws_contract.json`,
   `tests/episodes/test_episode_runner.py`, `tests/websocket/_events.py`,
   `tests/websocket/test_frontend_contract.py`, `tests/websocket/test_new_events.py`,
   `tests/websocket/test_replay_persistence.py` and `tests/websocket/test_subscriptions.py`. For
   `<G>` it prints exactly `frontend/packages/kit/src/services/mock/fixtures/events.ts`,
   `frontend/packages/kit/src/types/events.ts`, `src/booksmart/episodes/runner.py`,
   `src/booksmart/websocket/serializers.py` and `src/booksmart/websocket/server.py`.
7. **Thirteen paths change, and none is Markdown.** These print `13`, then nothing, then one path
   (the control, which shows the pathspec reads the range):
   ```powershell
   @(git -C <path> diff --name-only <base>..HEAD).Count
   git -C <path> diff --name-only <base>..HEAD -- '*.md'
   git -C <path> diff --name-only <base>..HEAD -- '*.json'
   ```
   The third prints `frontend/contract/ws_contract.json`. So there is no Vale comparison for this
   unit (PD77).
8. **P changed nothing and R was red for the stated reason.** The report's output for Run step P,
   command 2, shows `119 passed`. For Run step R, command 2 shows the five `FAILED` lines and `5
   failed, 118 passed`, command 3 the 37 `FAILED` lines and `37 failed, 95 passed, 2 warnings`,
   and command 4 `Tests  1 failed | 72 passed (73)` with the `event types equal the contract event
   keys` title, each with the messages the brief names. A different count or message goes back to
   the planner.
9. **Every mutant was killed and reverted.** For each of M1 to M13 the report shows `CHECK pytest
   exit=1` with exactly the `FAILED` lines the brief names, then `CHECK clean exit=0 lines=0`
   after its revert. Then `git -C <path> status --porcelain --untracked-files=no` prints nothing
   and `git -C <path> rev-parse HEAD` is `<G>`. A mutant reported as surviving, a missing mutant,
   or a different `FAILED` set stops the unit and goes back to the planner (RK4).
10. **G added lines only, apart from one import.** `git -C <path> diff --numstat <R> <G>` prints
    `11 0`, `29 0`, `19 1`, `14 0` and `9 0` against the mock's `events.ts`, the kit's
    `types/events.ts`, `runner.py`, `serializers.py` and `server.py`. The one deletion is the
    runner's import: `git -C <path> diff <R> <G> -- src/booksmart/episodes/runner.py` shows one
    `-` line, `-from .ledger import BiasLedger, EmissionDecision, EpisodeArmed`, and its `+` twin
    ending `, GateDecisionLogged`. Any other deletion goes back to the planner.
11. From `<path>`: `PYTHONPATH=src python -m pytest tests -q` ends `8438 passed, 2 skipped, 26
    deselected` (262,628 ms; U10's run was 8429, and U11 adds nine: four runner tests, the two
    frame tests, the replay test, the topic test, and the contract guard's `LEDGER` case), and
    `python -m ruff check --no-cache src scripts tests` prints `All checks passed!` (535 ms). The
    count is scratch's. On `tower/integration` it is the plan's protocol step 5 (PD123): no
    `failed` or `error`, and `passed` the last recorded run's plus 9.
12. From `<path>/frontend`: `node node_modules/typescript/bin/tsc -b` exits 0 (14,325 ms).
13. **The title report.** `node node_modules/vitest/vitest.mjs run --project terminal --project kit
    --reporter=json --outputFile=<absolute path>\titles-u11-tk.json` exits 0 (100,230 ms). Then,
    from `<path>`, `node tasks/tower-plan/titles.mjs <absolute path>\titles-u10-tk.json <absolute
    path>\titles-u11-tk.json`, where the first file is the report U10's gate 11 wrote, **exits 1**
    (it does on any difference) and prints exactly two lines (139 ms):
    ```text
    ADDED every mock event fixture matches the contract top-level keys (exact) LEDGER
    TITLES before=2483 after=2484 missing=0 added=1 duplicates-before=0 duplicates-after=0 not-passed-before=0 not-passed-after=0 DIFFERENT
    ```
    If U10's report is gone, compare with U09's instead. That exits 1 and prints three lines:
    ```text
    ADDED every mock event fixture matches the contract top-level keys (exact) LEDGER
    ADDED every mock history domain matches the contract row keys (exact) ledger_gate_decisions
    TITLES before=2482 after=2484 missing=0 added=2 duplicates-before=0 duplicates-after=0 not-passed-before=0 not-passed-after=0 DIFFERENT
    ```
14. `node node_modules/vitest/vitest.mjs run --project tower` prints `Test Files  24 passed (24)`
    and `Tests  230 passed (230)` (21,143 ms).
15. `node node_modules/eslint/bin/eslint.js .` exits 1 with `8 problems (8 errors, 0 warnings)`,
    its output equal line for line to U10's gate 13 (20,225 ms).
16. `node scripts/run-knip.mjs` exits 1 (3,672 ms). Saved to a file and compared with U10's gate 14
    output by `Compare-Object (Get-Content <U10's file>) (Get-Content <this file>)`, it differs in
    exactly two lines: `<=` `LargeTradeFtEvent  interface  packages/kit/src/types/events.ts:352:18`
    and `=>` the same with `:353:18`. G's `'LEDGER',` in `CONTRACT_EVENT_TYPES` moves that line
    down by one; knip listed the interface before U11. `LedgerEvent` must not appear.
17. `node scripts/headless-tower.mjs`: last line `TOWER HEADLESS passed=85 failed=0
    console-errors=0`, exit 0 (21,942 ms). Tower loads the kit's mock `fixtures/events.ts`, which G
    changed.

**At batch 2's deploy:**

18. After `scripts/deploy.ps1` has recreated the products, from the main tree in PowerShell:
    ```powershell
    docker compose --env-file .env.prod -p booksmart exec -T booksmart python -c "from booksmart.websocket.server import VALID_TOPICS; from booksmart.episodes.runner import EpisodeRunner; print('LEDGER' in VALID_TOPICS, hasattr(EpisodeRunner, '_publish_gate_decision'))"
    ```
    prints `True True`. Before the deploy the same import prints `False False`, so the printed line
    is the new image's. Both ends were measured without touching a running container: against the
    image built at 2026-09-25T16:34:55Z, in a throwaway `docker run --rm --entrypoint python
    booksmart-booksmart -c "..."`, it printed `False False` in 1,327 ms, and on scratch at
    `56fd822` it printed `True True`.
19. Batch 2's `Dnnn` row for P4 (protocol, batch end) names U11's change: every emission-gate
    evaluation, whatever it decided, is sent to WebSocket clients as a `LEDGER` frame equal to its
    stored `ledger_gate_decisions` row, and the server replays the last 50 to a reconnecting client.
    No page reads the frame until U19.

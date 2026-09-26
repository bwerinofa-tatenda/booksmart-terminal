"""The episode runner: live events in, episode-log rows out, and nothing else
(P2.4).

Step 4 of P2 is "log-only", and that is two claims rather than one. The first is
that the detector reaches its verdicts from the events the live process actually
publishes, which is a different question from the replay in
``test_stop_run_reclaim.py``: there the detector was handed the fields it wanted,
here it has to find them across ``SweepEvent``, ``LiquidityKeyLevelEvent``,
``SVIUpdate``, ``LiquidityMarkerEvent``, ``AbsorptionEvent`` and the trade tape.
The sweep carries none of the level's role, its zone width or the regime pair.
The second claim is that the row is the ONLY thing that leaves: no Telegram, no
signal path, no event of its own.

The fixture is the same four GCZ6 episodes, replayed through the bus shapes, so
the verdicts and the resolution stamps here must match ``_EXPECTED`` in the
detector's own test exactly. A divergence is the wiring losing something the
detector was given directly.

**Minute closes are reconstructed from the trade tape**, because there is no live
bar-close callback: ``RithmicBarFeed`` has no close hook and ``seed_bar`` has no
live caller, which is the same finding that made the trade tape the clock for
``ValueAreaAcceptanceTracker``. Each fixture bar becomes one print inside its own
minute, so the print that rolls the minute over closes the one before it at the
boundary between them.
"""

from __future__ import annotations

import ast
import asyncio
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest
from structlog.processors import JSONRenderer
from structlog.testing import capture_logs

from booksmart.config import load_concentration_config
from booksmart.core import runtime_flags
from booksmart.core.event_bus import EventBus
from booksmart.core.types import (
    AbsorptionEvent,
    FlowAbsorptionEvent,
    LiquidityKeyLevelEvent,
    LiquidityMarkerEvent,
    Side,
    SVIUpdate,
    SweepEvent,
    TradeEvent,
    ValueAreaAcceptanceEvent,
    ValueAreaExcursionEvent,
)
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
from booksmart.episodes.ledger import BiasLedger, EpisodeArmed, LedgerConfig
from booksmart.episodes.runner import EpisodeRunner

_FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "stop_run_reclaim_tape.json"

_GC_TICK = 0.10
_GC_NEAR_MAX = 100

_UTC = timezone.utc


def _ts(raw: str) -> datetime:
    return datetime.fromisoformat(raw)


def _by_id(sweep_id: int) -> dict:
    episodes = json.loads(_FIXTURE.read_text(encoding="utf-8"))["episodes"]
    return next(e for e in episodes if e["sweep_id"] == sweep_id)


class _SpyWriter:
    """Stands in for the batch writer, recording the TABLE KEY as well as the
    row. Log-only is a claim about where the row went, and a spy that kept only
    rows could not tell one table from another."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, dict]] = []

    def add(self, table_key: str, row: dict) -> None:
        self.calls.append((table_key, row))


def _episode_rows(writer: _SpyWriter) -> list[dict]:
    """The rows on the episode log, not every row the runner queued.

    A ledger-bearing runner also queues its gate decision, so a count over
    `calls` reads the two tables as one.
    """
    return [row for key, row in writer.calls if key == "pattern_episodes"]


def _runner(
    instrument: str = "GCZ6",
    *,
    ledger: object | None = None,
    emission_enabled: object | None = None,
    writer: _SpyWriter | None = None,
) -> tuple[EpisodeRunner, _SpyWriter]:
    writer = writer or _SpyWriter()
    runner = EpisodeRunner(
        instrument=instrument,
        tick_size=_GC_TICK,
        near_max_ticks=_GC_NEAR_MAX,
        # The production settings, not the dataclass defaults: both of these
        # change what counts as a burst, so a runner built on the defaults would
        # route LOADING into a clusterer nothing runs.
        concentration_config=load_concentration_config(
            None, price_anchor="last", close_on_opposite=False, tick_size=_GC_TICK
        ),
        batch_writer=writer,
        ledger=ledger,
        emission_enabled=emission_enabled,
    )
    return runner, writer


def _key_level(
    at: datetime,
    price: float,
    role: str,
    zone_width_ticks: int,
    event_type: str = "NEW_LEVEL",
    instrument: str = "GCZ6",
) -> LiquidityKeyLevelEvent:
    return LiquidityKeyLevelEvent(
        instrument=instrument,
        timestamp=at,
        price_zone=price,
        zone_width_ticks=zone_width_ticks,
        avg_volume=500,
        role=role,
        event_type=event_type,
        persistence_pct=0.0,
        distance_ticks=0,
    )


def _svi(at: datetime, instant: str, confirmed: str, instrument: str = "GCZ6") -> SVIUpdate:
    return SVIUpdate(
        instrument=instrument,
        timestamp=at,
        bucket_volume=500,
        buckets_completed=40,
        bucket_duration_seconds=30.0,
        signed_imbalance=0.0,
        signed_pressure_short=0.0,
        signed_pressure_long=0.0,
        signed_pressure_ema=None,
        cum_signed_volume=0,
        persistence_lag1=0.0,
        persistence_lag_k=[],
        run_length=0,
        sign_flip_rate=0.0,
        imbalance_dispersion=0.0,
        lead_corr_k=0.0,
        pressure_price_divergence=False,
        flow_regime=confirmed,
        instant_regime=instant,
    )


def _sweep(
    at: datetime,
    price_level: float,
    side: Side,
    displacement_ticks: float,
    outcome: str = "BROKEN",
    instrument: str = "GCZ6",
) -> SweepEvent:
    return SweepEvent(
        instrument=instrument,
        timestamp=at,
        price_level=price_level,
        volume=200,
        side=side,
        time_window_ms=1000,
        aggressor_trades=12,
        first_trade_time=at,
        last_trade_time=at,
        detection_method="IMPACT",
        displacement_ticks=displacement_ticks,
        outcome=outcome,
    )


def _marker(
    at: datetime, price_level: float, side: str, state: str, instrument: str = "GCZ6"
) -> LiquidityMarkerEvent:
    return LiquidityMarkerEvent(
        instrument=instrument,
        timestamp=at,
        price_level=price_level,
        event_type="STACKING",
        side=side,
        volume_delta=100,
        volume_before=100,
        volume_after=200,
        at_key_level=True,
        marker_state=state,
    )


def _absorption(
    at: datetime, price_level: float, absorbing_side: Side | None, instrument: str = "GCZ6"
) -> AbsorptionEvent:
    return AbsorptionEvent(
        instrument=instrument,
        timestamp=at,
        price_level=price_level,
        volume=150,
        side=Side.BUY,
        time_window_ms=1000,
        aggressor_trades=8,
        first_trade_time=at,
        last_trade_time=at,
        detection_method="IMPACT",
        absorbing_side=absorbing_side,
    )


def _trade(
    at: datetime,
    price: float,
    instrument: str = "GCZ6",
    volume: int = 1,
    side: Side = Side.BUY,
) -> TradeEvent:
    """The default is one lot, which is BELOW the large-print floor on purpose.

    Every arm written before LOADING existed uses this builder as a minute clock,
    and a default at or above the floor would quietly turn all of them into
    loading tape as well.
    """
    return TradeEvent(
        instrument=instrument,
        exchange_timestamp=at,
        price=price,
        volume=volume,
        side=side,
    )


def _fixture_stream(episode: dict) -> list[object]:
    """Build one captured episode as the events the live bus carries, in tape
    order.

    Every bar becomes a print 59 seconds into its own minute, so the print that
    rolls a minute over carries that minute's real close price and the runner
    closes it at the boundary. The rank breaks ties on identical stamps: the
    level and the regime are state the sweep reads, so they precede it.
    """
    instrument = episode["instrument"]
    sweep, level, regime = episode["sweep"], episode["level"], episode["regime"]

    ranked: list[tuple[datetime, int, object]] = [
        (
            _ts(level["at"]),
            0,
            _key_level(
                _ts(level["at"]),
                level["price"],
                level["role"],
                level["zone_width_ticks"],
                instrument=instrument,
            ),
        ),
        (
            _ts(regime["at"]),
            0,
            _svi(_ts(regime["at"]), regime["instant"], regime["confirmed"], instrument=instrument),
        ),
        (
            _ts(sweep["at"]),
            1,
            _sweep(
                _ts(sweep["at"]),
                sweep["price_level"],
                Side(sweep["side"]),
                sweep["displacement_ticks"],
                sweep["outcome"],
                instrument=instrument,
            ),
        ),
    ]
    for m in episode["markers"]:
        ranked.append(
            (
                _ts(m["at"]),
                2,
                _marker(_ts(m["at"]), m["price_level"], m["side"], m["state"], instrument),
            )
        )
    for a in episode["absorptions"]:
        side = Side(a["absorbing_side"]) if a["absorbing_side"] else None
        ranked.append(
            (_ts(a["at"]), 2, _absorption(_ts(a["at"]), a["price_level"], side, instrument))
        )
    for b in episode["bars"]:
        at = _ts(b["at"]) + timedelta(seconds=59)
        ranked.append((at, 3, _trade(at, b["close"], instrument)))

    return [event for _, _, event in sorted(ranked, key=lambda item: (item[0], item[1]))]


_HANDLERS = {
    LiquidityKeyLevelEvent: "on_key_level",
    SVIUpdate: "on_svi_update",
    SweepEvent: "on_sweep",
    LiquidityMarkerEvent: "on_marker",
    AbsorptionEvent: "on_absorption",
    TradeEvent: "on_trade",
    ValueAreaExcursionEvent: "on_value_area_excursion",
    ValueAreaAcceptanceEvent: "on_value_area_acceptance",
}


def _feed(runner: EpisodeRunner, events: list[object]) -> None:
    for event in events:
        getattr(runner, _HANDLERS[type(event)])(event)


# The same four episodes the detector's own replay pins, with the same verdicts
# and the same resolution stamps. A divergence here is the wiring, not the rules.
_EXPECTED = [
    (1714, "PROMOTED", "2026-08-21T06:46:00+00:00", "DRIFT_LONG"),
    (1720, "INVALIDATED", "2026-08-21T08:07:00+00:00", "DRIFT_SHORT"),
    (1799, "EXPIRED", "2026-08-24T10:00:00+00:00", "NEUTRAL"),
    (1745, "PROMOTED", "2026-08-21T12:08:57.092558+00:00", "CHOPPY"),
]


@pytest.mark.parametrize(
    ("sweep_id", "verdict", "resolved_at", "regime"),
    _EXPECTED,
    ids=[str(row[0]) for row in _EXPECTED],
)
def test_the_live_event_shapes_reach_the_recorded_verdict(sweep_id, verdict, resolved_at, regime):
    runner, writer = _runner()

    _feed(runner, _fixture_stream(_by_id(sweep_id)))

    assert len(writer.calls) == 1
    table_key, row = writer.calls[0]
    assert table_key == "pattern_episodes"
    assert row["episode_type"] == "STOP_RUN_RECLAIM"
    assert row["verdict"] == verdict
    assert row["resolved_at"] == _ts(resolved_at)
    assert row["confirmed_regime"] == regime


async def test_subscribe_routes_every_stream_the_runner_needs():
    """The subscription map is its own failure mode: a handler wired to the
    wrong type, or a type left out, loses one input silently and the detector
    just never opens. Publishing a whole episode through a real bus is what
    proves all six arrive."""
    runner, writer = _runner()
    bus = EventBus()
    runner.subscribe(bus)

    for event in _fixture_stream(_by_id(1714)):
        await bus.publish(event)

    assert len(writer.calls) == 1
    assert writer.calls[0][1]["verdict"] == "PROMOTED"


_PACKAGE = Path(__file__).resolve().parents[2] / "src" / "booksmart" / "episodes"
_FORBIDDEN_PARTS = frozenset({"telegram", "formatters", "bot", "signals", "ai"})

# Read off EventBus rather than transcribed, because a transcribed list is what
# F2 was: the tuple named four methods, the bus grew a fifth, and the guard went
# on reporting clean. Anything the bus offers for putting an event out counts.
_BUS_PUBLISHERS = frozenset(
    name for name in dir(EventBus) if name.startswith(("publish", "emit", "broadcast"))
)
_PUBLISHING_METHODS = _BUS_PUBLISHERS | {"send_message", "send_photo"}

# (file, enclosing function, method) allowed to publish, and it is exhaustive.
# Adding an entry is a decision, so it fails here first. P6's tape broadcast is
# a frame for a dashboard client; P7's `_arm` puts an armed DECISION out and
# builds no payload, which is what keeps the import guard above exact.
_SANCTIONED_PUBLISH = frozenset(
    {
        ("runner.py", "_broadcast", "publish_sync"),
        ("runner.py", "_arm", "publish_sync"),
    }
)


def _owner(tree: ast.Module) -> dict[int, str]:
    """Map each node to the name of the function that lexically contains it.

    ``ast.walk`` is breadth-first from the module, so an outer function is
    visited before anything nested in it and plain assignment leaves the
    innermost name standing. Line numbers would be the easy key and the wrong
    one: they move under any edit above them, so the allowlist would drift onto
    a neighbouring call without anything failing.
    """
    owner: dict[int, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for child in ast.walk(node):
                owner[id(child)] = node.name
    return owner


def _parsed_package() -> list[tuple[Path, ast.Module]]:
    return [
        (path, ast.parse(path.read_text(encoding="utf-8")))
        for path in sorted(_PACKAGE.rglob("*.py"))
    ]


def _dotted(node: ast.expr) -> str:
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return f"{_dotted(node.value)}.{node.attr}"
    return ""


def _forbidden(module: str) -> bool:
    return bool(_FORBIDDEN_PARTS.intersection(module.split(".")))


def test_the_episode_layer_imports_no_delivery_path():
    """Log-only, stated as what the layer may import. The table-key assertions
    above pin where the row goes; this pins that nothing else can be added
    without the guard firing, which is the half a row assertion cannot see.

    Parsed rather than string-matched, which is the whole of the P2 gate's M6.
    The old form tested ``line.startswith(("import ", "from "))`` against raw
    text, so an import indented inside a function passed it, every continuation
    line of a parenthesised ``from x import (...)`` passed it (``runner.py`` has
    one), and ``importlib.import_module`` passed it. It also scanned prose: a
    docstring line beginning "from" was read as an import, and
    ``stop_run_reclaim.py`` has one of those too. Matching dotted PARTS rather
    than substrings is the other half, so a path or a comment containing
    ``formatters`` cannot score.
    """
    offenders: list[tuple[str, int, str]] = []
    for path, tree in _parsed_package():
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                # The imported NAME is joined on, not just the module: the
                # forbidden part can sit on either side of the `import`, and
                # `from booksmart import telegram` is a delivery path reached
                # through a module path that is not one.
                base = node.module or ""
                modules = [
                    f"{base}.{alias.name}" if base else alias.name for alias in node.names
                ]
            elif isinstance(node, ast.Call) and _dotted(node.func).endswith(
                ("import_module", "__import__")
            ):
                modules = [
                    arg.value
                    for arg in node.args
                    if isinstance(arg, ast.Constant) and isinstance(arg.value, str)
                ]
            else:
                continue
            offenders += [(path.name, node.lineno, m) for m in modules if _forbidden(m)]

    assert offenders == []


def test_the_episode_layer_publishes_nothing_back_onto_the_bus():
    """The half no import guard can see, and the reason M6 was ruled a major
    rather than a minor.

    ``EventBus`` is already imported at ``runner.py:44`` because ``subscribe``
    needs it, so ``self._bus.publish(...)`` would need no new import at all and
    the arm above would stay green through it. The layer's defining property is
    that the only thing that leaves is the row, and a property enforced by half
    a check is not enforced.

    P6 review F2. The tuple named four methods and the bus has a fifth,
    ``publish_sync``, which is the one P6 went on to use. So the guard stayed
    green through the single change designed to make this layer publish, which
    is the exact failure it was written to prevent, one method name over. A
    name-matching guard is only as good as its list, so the list is now pinned
    against the bus rather than kept in step by hand.

    Equality against the allowlist rather than a subtraction, so it fails in
    BOTH directions. A new publish anywhere in the package fails, and so does
    the sanctioned one going away, which is what stops the entry outliving the
    call it describes and quietly licensing whatever later takes its name.
    """
    assert {"publish", "publish_sync"} <= _BUS_PUBLISHERS  # the derivation still resolves

    hits: list[tuple[str, str, str]] = []
    for path, tree in _parsed_package():
        owners = _owner(tree)
        hits += [
            (path.name, owners.get(id(node), "<module>"), node.func.attr)
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and node.func.attr in _PUBLISHING_METHODS
        ]

    assert sorted(set(hits)) == sorted(_SANCTIONED_PUBLISH)


def test_main_constructs_the_runner_and_wires_all_four_call_sites():
    """Nothing in this file could see ``main.py`` until now: the real-bus arm
    above builds its own runner and calls ``subscribe`` itself, so deleting
    ``episode_runner.subscribe(event_bus)`` from ``main.py`` left every episode
    test green while the layer was wired to nothing in production.

    The two resets are here for the same reason. They were added to ``main.py``
    beside the heatmap resets they mirror, and a runner that resets only when a
    test calls it directly is a runner that never resets.
    """
    source = (_PACKAGE.parents[0] / "main.py").read_text(encoding="utf-8")
    tree = ast.parse(source)

    called = {
        _dotted(node.func)
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
    }

    assert "EpisodeRunner" in called
    assert "episode_runner.subscribe" in called
    assert "episode_runner.reset" in called
    assert "episode_runner.reset_daily" in called


def test_a_sweep_with_no_known_level_opens_nothing():
    """The three fields the detector needs and the sweep does not carry come off
    the key-level grid, so a break at a price the grid never named is not an
    episode of this pattern."""
    runner, writer = _runner()
    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)

    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert writer.calls == []


def test_the_nearest_level_inside_the_band_owns_the_break():
    """A sweep prints at a traded price, never at the level's own bin, so the
    two are not equal. Half the level's own ``zone_width_ticks`` is the same
    rule OPT.2 matches a wall on. The nearest wins so one break is one episode:
    two rows for one break would double-count the base rate."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))
    runner.on_key_level(_key_level(seen, 4621.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    # 4 ticks from 4620.0 and 6 from 4621.0, both inside the 10-tick half-zone.
    runner.on_sweep(_sweep(at, 4620.4, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert len(writer.calls) == 1
    assert writer.calls[0][1]["level_price"] == 4620.0


@pytest.mark.parametrize(
    ("sweep_price", "opens"),
    [(4621.0, True), (4621.1, False)],
    ids=["on-the-band", "outside-the-band"],
)
def test_the_band_is_half_the_zone_and_is_inclusive(sweep_price, opens):
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    # zone_width_ticks 20 at a 0.10 tick: the half-zone is exactly 1.00 in price.
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, sweep_price, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert bool(writer.calls) is opens


def test_the_tie_is_broken_on_the_price_not_the_publication_order():
    """Two levels exactly equidistant from a break is a coin flip on which one
    owns it, and the coin must not be the order the grid happened to publish
    them in: a live run and a replay of the same tape can populate the map in
    different orders, and the row has to be the same either way. The lower price
    wins, which is arbitrary but fixed."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    # Published high-first, so insertion order and the rule disagree.
    runner.on_key_level(_key_level(seen, 4621.0, "support", 20))
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    # 5 ticks from each.
    runner.on_sweep(_sweep(at, 4620.5, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert len(writer.calls) == 1
    assert writer.calls[0][1]["level_price"] == 4620.0


def test_a_minute_closes_once_when_the_tape_passes_it():
    """A minute is closed by the print that leaves it, not by every print inside
    it. The discriminating shape is a minute whose HIGH is above the level and
    whose close is below: closing on each print would hand ``on_bar`` the 4621.0
    print as a close and reclaim a level that the minute actually finished
    under, which turns an invalidation into a reclaim on intrabar noise."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    runner.on_trade(_trade(at.replace(minute=45, second=10), 4621.0))
    runner.on_trade(_trade(at.replace(minute=45, second=50), 4619.0))
    for minute in (46, 47, 48, 52):
        runner.on_trade(_trade(at.replace(minute=minute, second=30), 4619.0))

    assert len(writer.calls) == 1
    row = writer.calls[0][1]
    assert row["verdict"] == "INVALIDATED"
    assert row["resolved_at"] == datetime(2026, 8, 21, 6, 48, tzinfo=_UTC)


@pytest.mark.parametrize(
    ("absorbing_side", "verdict", "resolved_at"),
    [
        (Side.BUY, "PROMOTED", datetime(2026, 8, 21, 6, 46, tzinfo=_UTC)),
        (Side.SELL, "EXPIRED", datetime(2026, 8, 21, 6, 51, tzinfo=_UTC)),
        (None, "EXPIRED", datetime(2026, 8, 21, 6, 51, tzinfo=_UTC)),
    ],
    ids=["defends", "wrong-side", "unknown-side"],
)
def test_the_absorbing_side_decides_whether_it_confirms(absorbing_side, verdict, resolved_at):
    """A reclaimed support is confirmed by a BUYER standing there. A seller
    absorbing into it is the opposite read, and ``absorbing_side`` is nullable on
    both the event and the stored row, so a side that is not known cannot be the
    defending one either. The BUY arm is the control: without it the other two
    would pass on absorptions confirming nothing at all."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    runner.on_trade(_trade(at.replace(minute=45, second=30), 4621.0))
    runner.on_absorption(_absorption(at.replace(minute=45, second=40), 4620.0, absorbing_side))
    # Closes 06:45 at 06:46:00 on the 4621.0 print: the reclaim.
    runner.on_trade(_trade(at.replace(minute=46, second=30), 4619.0))
    # Nothing else confirms, so an unconfirmed reclaim runs to its deadline.
    runner.on_trade(_trade(at.replace(minute=52, second=30), 4619.0))
    runner.on_trade(_trade(at.replace(minute=53, second=30), 4619.0))

    assert len(writer.calls) == 1
    row = writer.calls[0][1]
    assert row["verdict"] == verdict
    assert row["resolved_at"] == resolved_at


def test_seeding_leaves_the_detector_inert_and_the_reference_state_warm():
    """Seeding suppresses what can OPEN or RESOLVE a candidate, and warms
    everything else. The two halves are a different question and this arm used to
    conflate them.

    What a leak would change is the state the first LIVE event reads: an open
    minute in the past, a candidate in flight from replayed tape, or pulls that
    label a live break as ``BROKEN_VACUUM`` off tape from before the restart.
    None of those come from the level grid or from SVI, which carry no candidate
    and reach no detector call. Dropping those two is not caution, it is a hole:
    the grid is a delta stream, so a level dropped here is never republished, and
    the regime pair stays empty until the next volume bucket closes, which strands
    the first live episodes with the empty pair SVI.2 requires them to carry.
    Warming them is what replaying a recent window is FOR.
    """
    runner, writer = _runner()
    episode = _by_id(1714)

    runtime_flags.set_seeding_active(True)
    try:
        _feed(runner, _fixture_stream(episode))
    finally:
        runtime_flags.set_seeding_active(False)

    assert writer.calls == []
    assert runner.open_minute is None
    assert runner.stop_run_reclaim.tracked == []
    assert runner.stop_run_reclaim.recent_pulls == []

    level = episode["level"]
    assert runner.levels == {level["price"]: (level["role"], level["zone_width_ticks"])}
    assert runner.instant_regime == episode["regime"]["instant"]
    assert runner.confirmed_regime == episode["regime"]["confirmed"]


def test_a_removed_level_stops_owning_a_later_break():
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20, event_type="LEVEL_REMOVED"))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert writer.calls == []


def test_an_unknown_role_opens_nothing():
    """The grid publishes ``unknown`` as a role in its own right. Direction comes
    from the role, so there is no side to trade and no episode to log."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "unknown", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert writer.calls == []


def test_seeding_drops_the_input_rather_than_the_row():
    """Suppressing at the store alone would leave a candidate opened from
    replayed tape in flight, to resolve into a live row once seeding ended. The
    seeder replays a bounded recent window on every restart, so that row would
    double-count the base rate the log exists to measure."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))
    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)

    runtime_flags.set_seeding_active(True)
    try:
        runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    finally:
        runtime_flags.set_seeding_active(False)

    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert writer.calls == []


def test_the_minute_closes_at_its_boundary_not_at_its_last_print():
    """The stamp is the boundary and the price is the last print, which is what
    ``minute_bars`` holds and what the replay fixture feeds.

    The discriminating case is a break detected AFTER that minute's last print:
    here the sweep lands at 06:44:59.99 and the close printed at 06:44:59.95.
    Stamped at the boundary the bar is 06:45:00, after the break, so the hammer
    reclaim counts. Stamped at the last print it precedes the break and
    ``on_bar`` skips it, which loses the shape ``RECLAIM_WINDOW_BARS`` counts
    from.
    """
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    runner.on_trade(_trade(datetime(2026, 8, 21, 6, 44, 30, tzinfo=_UTC), 4619.0))
    runner.on_trade(_trade(datetime(2026, 8, 21, 6, 44, 59, 950000, tzinfo=_UTC), 4621.0))
    runner.on_sweep(
        _sweep(datetime(2026, 8, 21, 6, 44, 59, 990000, tzinfo=_UTC), 4620.0, Side.SELL, -6.0)
    )
    # Rolls 06:44 over: closed at 06:45:00 with the 4621.0 print as its close.
    runner.on_trade(_trade(datetime(2026, 8, 21, 6, 45, 30, tzinfo=_UTC), 4619.5))
    # Nothing confirms, so the deadline at 06:50:00 is what resolves it.
    runner.on_trade(_trade(datetime(2026, 8, 21, 6, 51, 30, tzinfo=_UTC), 4619.4))
    runner.on_trade(_trade(datetime(2026, 8, 21, 6, 52, 30, tzinfo=_UTC), 4619.3))

    assert len(writer.calls) == 1
    row = writer.calls[0][1]
    assert row["verdict"] == "EXPIRED"
    assert row["transitions"] == [
        ["BROKEN", "2026-08-21T06:44:59.990000+00:00"],
        ["RECLAIMED", "2026-08-21T06:45:00+00:00"],
    ]
    assert row["resolved_at"] == datetime(2026, 8, 21, 6, 50, tzinfo=_UTC)


def test_a_late_print_from_a_closed_minute_does_not_move_a_judged_close():
    """The same rule ``ValueAreaAcceptanceTracker`` applies, for the same reason.
    Without it the 4621.0 print below would become the 06:45 close and turn an
    invalidation into a reclaim."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    runner.on_trade(_trade(at.replace(minute=44, second=58), 4619.5))
    runner.on_trade(_trade(at.replace(minute=45, second=30), 4619.4))
    runner.on_trade(_trade(at.replace(minute=44, second=59), 4621.0))
    runner.on_trade(_trade(at.replace(minute=46, second=30), 4619.3))
    runner.on_trade(_trade(at.replace(minute=47, second=30), 4619.2))

    assert len(writer.calls) == 1
    assert writer.calls[0][1]["verdict"] == "INVALIDATED"


def test_the_regime_pair_on_the_row_is_the_latest_seen():
    """The sweep carries no regime, so the pair is read off the last
    ``SVIUpdate``. SVI.2: the instant read stamps the episode and the confirmed
    one is what the ledger will read, so both ride and neither substitutes."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))
    runner.on_svi_update(_svi(seen, "NEUTRAL", "NEUTRAL"))
    runner.on_svi_update(_svi(seen.replace(minute=43), "DRIFT_SHORT", "DRIFT_LONG"))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert len(writer.calls) == 1
    row = writer.calls[0][1]
    assert row["instant_regime"] == "DRIFT_SHORT"
    assert row["confirmed_regime"] == "DRIFT_LONG"


# --- what the P2 gate found (2026-08-24) -------------------------------------
# M3, M4 and M1 in docs/signal-redesign-p2-consolidated.md. M3 was leg B alone,
# M4 leg B with the worse half found on the heatmap during adjudication, M1 both
# legs.


def test_an_out_of_order_print_inside_the_open_minute_does_not_move_the_close():
    """The late-print guard catches a print from an EARLIER minute and nothing
    else, so a print out of order INSIDE the open minute walks straight into the
    close price.

    The bus promises no order, and the shape below is what that costs: 06:45
    really finishes at 4619.0, under the level, and the 4621.0 print from 38
    seconds earlier arrives after it. Taking the later ARRIVAL rather than the
    later STAMP closes the minute above the level and turns an invalidation into
    a reclaim, which is a false entry in the numerator.
    """
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    runner.on_trade(_trade(at.replace(minute=45, second=58), 4619.0))
    runner.on_trade(_trade(at.replace(minute=45, second=20), 4621.0))
    for minute in (46, 47, 48):
        runner.on_trade(_trade(at.replace(minute=minute, second=30), 4619.0))

    assert len(writer.calls) == 1
    assert writer.calls[0][1]["verdict"] == "INVALIDATED"


def test_a_later_print_inside_the_open_minute_still_moves_the_close():
    """The control on the arm above, and it is the arm that stops the fix being
    "keep the first print of the minute". The same two prices in tape order: the
    4621.0 print is genuinely last, so it IS the close and the minute reclaims."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    runner.on_trade(_trade(at.replace(minute=45, second=20), 4619.0))
    runner.on_trade(_trade(at.replace(minute=45, second=58), 4621.0))
    for minute in (46, 47, 52, 53):
        runner.on_trade(_trade(at.replace(minute=minute, second=30), 4619.0))

    assert len(writer.calls) == 1
    row = writer.calls[0][1]
    assert row["verdict"] == "EXPIRED"
    assert row["transitions"][-1] == ["RECLAIMED", "2026-08-21T06:46:00+00:00"]


def test_a_level_published_during_seeding_owns_the_first_live_break():
    """The grid is a DELTA stream. ``NEW_LEVEL`` fires only for prices in
    ``resting_prices - known_or_pending`` (heatmap.py:283 and :290-309), so a
    level the runner drops during seeding is never announced again: the heatmap
    believes it has already said it. The break then matches nothing and the
    episode is lost, rather than merely delayed."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)

    runtime_flags.set_seeding_active(True)
    try:
        runner.on_key_level(_key_level(seen, 4620.0, "support", 20))
    finally:
        runtime_flags.set_seeding_active(False)

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert len(writer.calls) == 1
    assert writer.calls[0][1]["level_price"] == 4620.0


def test_the_regime_pair_seeded_before_the_handoff_rides_the_first_live_row():
    """The other half of the same hole. SVI republishes only when a volume bucket
    closes, so dropping the seeded pair leaves both regimes empty across however
    long that takes, and SVI.2 requires both on every row."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    runtime_flags.set_seeding_active(True)
    try:
        runner.on_svi_update(_svi(seen, "DRIFT_SHORT", "DRIFT_LONG"))
    finally:
        runtime_flags.set_seeding_active(False)

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert len(writer.calls) == 1
    row = writer.calls[0][1]
    assert row["instant_regime"] == "DRIFT_SHORT"
    assert row["confirmed_regime"] == "DRIFT_LONG"


def test_a_replayed_absorption_cannot_confirm_a_candidate_opened_live():
    """M16 corrected, and the correction turns an "equivalent mutant" into a
    missing arm.

    The seeding guard on ``on_absorption`` was recorded as equivalent, on the
    argument that ``on_sweep`` is gated too so nothing can be tracked while
    seeding runs. That is a property of the STARTUP sequence rather than of the
    code, and it is false at the other seeding window: ``reseed_svi`` sets
    ``SEEDING_ACTIVE`` on a WARM system after the daily session reset
    (``seeder.py:397``), so the detector can be holding a candidate opened from
    live tape when the replay begins. The guard is load-bearing, and it was
    unpinned rather than redundant.

    ``test_the_absorbing_side_decides_whether_it_confirms[defends]`` is the
    control: the same shape ungated promotes at 06:46:00.
    """
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    runner.on_trade(_trade(at.replace(minute=45, second=30), 4621.0))

    runtime_flags.set_seeding_active(True)
    try:
        runner.on_absorption(_absorption(at.replace(minute=45, second=40), 4620.0, Side.BUY))
    finally:
        runtime_flags.set_seeding_active(False)

    # Closes 06:45 at 06:46:00 on the 4621.0 print: the reclaim. Nothing live
    # confirmed it, so it runs to its deadline rather than promoting.
    runner.on_trade(_trade(at.replace(minute=46, second=30), 4619.0))
    runner.on_trade(_trade(at.replace(minute=52, second=30), 4619.0))
    runner.on_trade(_trade(at.replace(minute=53, second=30), 4619.0))

    assert len(writer.calls) == 1
    row = writer.calls[0][1]
    assert row["verdict"] == "EXPIRED"
    assert row["resolved_at"] == datetime(2026, 8, 21, 6, 51, tzinfo=_UTC)


def test_a_contract_roll_rebinds_the_instrument():
    """``_on_instrument_change`` resets the heatmap, the level monitor, the delta
    tracker and the volume profile (main.py:2734-2761) and touches the episode
    runner nowhere. The instrument is stamped on the row, so without a rebind
    every row after a roll names the retired contract."""
    runner, writer = _runner()
    runner.reset("GCG7")

    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))
    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert len(writer.calls) == 1
    assert writer.calls[0][1]["instrument"] == "GCG7"


def test_a_contract_roll_resolves_an_in_flight_candidate_rather_than_dropping_it():
    """Locked decision 3: every verdict produces a row. A roll destroys the level
    grid the candidate was opened against, so it cannot be judged on its merits
    any more, but clearing ``tracked`` would delete an opened episode with no row
    at all - the same denominator hole as the blocker, by a different route.
    INVALIDATED is the conservative reading: the reclaim did not arrive, so it
    lands in the denominator and can never inflate the base rate."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))
    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    assert runner.stop_run_reclaim.tracked != []

    runner.reset("GCG7", at=datetime(2026, 8, 21, 6, 45, tzinfo=_UTC))

    assert len(writer.calls) == 1
    row = writer.calls[0][1]
    assert row["verdict"] == "INVALIDATED"
    assert row["resolved_at"] == datetime(2026, 8, 21, 6, 45, tzinfo=_UTC)
    assert runner.stop_run_reclaim.tracked == []


def test_a_roll_stamped_behind_the_break_still_produces_its_row():
    """Forced by mutation: the clamp on the roll's stamp had no arm.

    The roll fires off the host clock and the break is stamped from the
    exchange, so the roll can land behind a transition already recorded. That is
    the backwards stamp ``resolve`` rejects, and unclamped it raises out of the
    reset itself, which costs more than the row: the comprehension abandons the
    candidates it had not reached, the levels never clear, and
    ``_on_instrument_change`` catches it broadly, logs ``roll_failed`` and
    abandons everything after the reset."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))
    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))

    runner.reset("GCG7", at=at - timedelta(seconds=5))

    assert len(writer.calls) == 1
    row = writer.calls[0][1]
    assert row["verdict"] == "INVALIDATED"
    assert row["resolved_at"] == at
    assert runner.levels == {}


def test_a_contract_roll_drops_the_retired_contracts_levels():
    """``heatmap.reset(new_sym)`` clears ``_known_resting_prices`` outright
    (heatmap.py:154), publishing no ``LEVEL_REMOVED`` for any of them. A mirror
    that does not clear with it matches a break on the new contract against a
    shelf that belonged to the old one."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    runner.reset("GCG7")

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert writer.calls == []


def test_the_daily_reset_drops_the_levels_the_grid_cleared():
    """The CME session boundary clears the same four structures on the heatmap
    without a removal for any of them (heatmap.py:175-178), so the mirror goes
    stale there too. The candidate is left alone, because it holds its own level
    price and its reclaim can still legitimately arrive."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    runner.reset_daily()

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert writer.calls == []


def test_the_daily_reset_keeps_the_regime_pair():
    """The control on the arm above. The boundary resets the heatmap and the
    level monitor and does NOT reset SVI (main.py:4665-4667), so the regime pair
    carries across it. A reset that cleared everything would pass that arm while
    reintroducing the empty pair at every session boundary."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_svi_update(_svi(seen, "DRIFT_SHORT", "DRIFT_LONG"))

    runner.reset_daily()
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    assert len(writer.calls) == 1
    row = writer.calls[0][1]
    assert row["instant_regime"] == "DRIFT_SHORT"
    assert row["confirmed_regime"] == "DRIFT_LONG"


# --- Batch 4: the shutdown drain and the recorded matching band ---------------


def test_the_drain_resolves_everything_in_flight_as_invalidated():
    """Nothing drained ``tracked`` at process exit, so a candidate open at
    shutdown was opened and never logged. That is the same denominator hole B1
    opened this gate with, reached by a third route.

    INVALIDATED is the conservative reading and it matches the call already
    taken for a contract roll: the reclaim did not arrive, so the episode lands
    in the DENOMINATOR and can never inflate the base rate the log measures.
    This process restarts often, so a base rate that silently drops its
    in-flight cases at every restart is the failure worth avoiding.
    """
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    assert runner.stop_run_reclaim.tracked != []
    assert writer.calls == []

    runner.drain(at=at + timedelta(seconds=30))

    assert runner.stop_run_reclaim.tracked == []
    assert [row["verdict"] for _, row in writer.calls] == ["INVALIDATED"]


def test_the_drain_stamps_forward_when_shutdown_lands_behind_a_transition():
    """The same clamp ``reset`` needs, for the same reason. A shutdown stamp
    taken from the wall clock can land behind a transition recorded off an
    exchange stamp, and ``resolve`` rejects that and raises. The row would then
    be lost at exactly the moment there is no later event to recover it."""
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    runner.drain(at=at - timedelta(seconds=30))

    assert [row["verdict"] for _, row in writer.calls] == ["INVALIDATED"]
    assert writer.calls[0][1]["resolved_at"] == at


def test_the_drain_on_an_empty_detector_writes_nothing():
    """The control. A drain that emitted a row per shutdown regardless would
    pass the arm above and manufacture episodes that never opened."""
    runner, writer = _runner()
    runner.drain(at=datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC))
    assert writer.calls == []


def test_main_drains_the_runner_before_the_writers_final_flush():
    """The ordering is the whole of the implementation risk here, so it is
    pinned rather than assumed.

    ``episode_runner``'s writer IS the recorder's ``writer`` (``main.py`` builds
    it once and passes it in), and ``_stop_writer`` performs that writer's final
    flush. A drain queued after that line is silently discarded, which is the
    exact failure the drain exists to close: it would look correct in every test
    above, which construct their own writer, and produce nothing in production.

    ``_stop_sampler`` states the rule in its own docstring: stop the producer
    before the writer's final flush. The drain is a producer.
    """
    source = (_PACKAGE.parents[0] / "main.py").read_text(encoding="utf-8")
    tree = ast.parse(source)

    lines: dict[str, list[int]] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            lines.setdefault(_dotted(node.func), []).append(node.lineno)

    assert "episode_runner.drain" in lines, "main.py never drains the runner"
    assert "_stop_writer" in lines
    assert max(lines["episode_runner.drain"]) < min(lines["_stop_writer"])


def test_the_runner_records_the_band_it_actually_matched_at():
    """Both bands ride on the row, because they answer different questions and
    the asymmetry between them has to be measurable from the log alone.

    The runner passes the band rather than the detector re-deriving it: the
    halving rule lives in ``_match_level`` and putting it in two places is how
    the two silently drift apart. Zone width 20 here, so the matching band is
    10 ticks against a 20-tick confirmation band.
    """
    runner, writer = _runner()
    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))

    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    for minute, price in ((45, 4619.5), (46, 4619.4), (47, 4619.3), (48, 4619.2)):
        runner.on_trade(_trade(at.replace(minute=minute, second=59), price))

    priors = writer.calls[0][1]["priors"]
    assert priors["match_band_ticks"] == 10.0
    assert priors["confirmation_band_ticks"] == 20


def test_the_layer_has_a_switch_and_it_defaults_to_on():
    """A circuit breaker, and the default is the whole design.

    Defaulting ON is not a shadow launch: the no-shadow-launch ruling forbids
    shipping something that runs where nobody can see it, not shipping
    something that can be stopped. Defaulting OFF would be the actual breach,
    because a layer nobody remembers to turn on produces no evidence and the
    first product to reach live tape would be the one that shipped dark.

    ``RECORDER_ENABLED`` is the flag this must not be confused with. That one
    is the DATA PATH's switch, roughly twenty-five ``batch_writer is None``
    gates hang off it, and pulling it drops the whole tape; it was measured as
    the mitigation for this layer once and it is not one. The home is the
    product template since DE-24, not ``Settings`` (D439).
    """
    from booksmart.config import load_episodes_config

    assert load_episodes_config(None).log_enabled is True


def _subscribe_guards() -> list[ast.If]:
    """Every ``if`` in ``main.py`` whose body subscribes the episode runner.

    Located by NAME rather than by exact test, deliberately, because the arm
    below is what pins the guard's polarity. A locator tight enough to reject
    ``if not ...log_enabled`` would make that arm pass by construction, and the
    failure it reported would be "no guard found" rather than "the guard is
    inverted", which is the wrong sentence to hand whoever has to fix it.
    """
    source = (_PACKAGE.parents[0] / "main.py").read_text(encoding="utf-8")

    return [
        node
        for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.If)
        and "log_enabled" in ast.dump(node.test)
        and any(
            _dotted(call.func) == "episode_runner.subscribe"
            for stmt in node.body
            for call in ast.walk(stmt)
            if isinstance(call, ast.Call)
        )
    ]


def test_the_subscribe_call_sits_behind_the_flag():
    """The guard is on ``subscribe`` alone, and one guard is provably enough.

    ``_record`` is reachable only from an event handler, from ``reset`` and
    from ``drain``, and the last two resolve ``detector.tracked``, which stays
    empty when no handler ever fires. So an unsubscribed runner cannot reach
    the writer by any route, and gating construction as well would buy nothing
    while forcing a ``is not None`` check at the three other call sites in
    ``main.py``.

    Read out of the AST rather than grepped, for the reason the wiring arm
    above already gives: a flag that is read into a local and then never
    consulted passes any text match, and this one has exactly one job.

    The exact-dump comparison is the half mutation had to teach me. This arm
    first shipped asserting only that the name appeared somewhere in the test
    expression, and an inverted guard survived it: ``not`` wraps the attribute
    in a ``UnaryOp`` and leaves the name exactly where a substring match looks
    for it. So the flag would have read as a working breaker while doing the
    opposite of what it says, which is worse than having no breaker, because
    the operator who pulls it in an incident turns the layer ON. Comparing the
    whole test against the parsed spelling rejects any rewriting of the
    condition, and that tightness is intended: this guard is one attribute
    lookup and a changed one deserves a second look.

    The spelling is the ledger's own config since DE-24, and it is deliberately
    not hoisted to a local: see D439.
    """
    wanted = ast.dump(ast.parse("bias_ledger.config.log_enabled", mode="eval").body)
    guards = _subscribe_guards()

    assert len(guards) == 1, f"expected exactly one guard, found {len(guards)}"
    assert ast.dump(guards[0].test) == wanted, "the episode-log guard is not a plain read of the flag"


def test_the_off_branch_says_so_at_warning():
    """Being off has to be legible in the tape, and mutation found it was not.

    A layer that is off because somebody turned it off and a layer that is off
    because the flag was mistyped produce exactly the same thing, which is
    nothing, and only one of them is a decision. The log line is the whole of
    the difference, so deleting it is a real defect and it survived the first
    mutation pass with no test naming it.

    Three properties, and each is load-bearing rather than decorative. The
    LEVEL is warning, because a boot sequence this long buries an info line and
    the operator reading it is looking for what is not running. The PREFIX is
    the dotted event key, matching ``heatmap.store_disabled`` at the same
    file's other disabled-store warning, so one grep finds every layer that
    chose to be dark. And the message names the template section and key, not
    the field, because the greppable name has to be the one an operator edits.
    """
    (guard,) = _subscribe_guards()

    warnings = [
        call
        for stmt in guard.orelse
        for call in ast.walk(stmt)
        if isinstance(call, ast.Call) and _dotted(call.func) == "logger.warning"
    ]

    assert len(warnings) == 1, "the off branch does not warn exactly once"
    message = warnings[0].args[0]
    assert isinstance(message, ast.Constant)
    assert message.value.startswith("episodes.disabled")
    assert "episodes.log_enabled" in message.value


# --- BREAK_ACCEPT wiring (P3) -----------------------------------------------
#
# The second detector reaches the runner through two streams the first one
# never used, and the wiring is where a pattern goes dark without saying so.
# These pin the four places it can: the subscription, the seeding gate, the
# minute close that carries the deadline, and the session boundary.

_VAH = 3412.5
_VAL = 3400.0
_RUN_AT = datetime(2026, 8, 21, 14, 3, 0, tzinfo=_UTC)


def _excursion(
    at: datetime,
    kind: str,
    side: str = "above",
    edge_price: float = _VAH,
    min_closes: int = 3,
    min_volume: int = 2000,
    instrument: str = "GCZ6",
    closes: int = 1,
    volume_outside: int = 800,
) -> ValueAreaExcursionEvent:
    # The pair is clear of the priors above for the reason `_acceptance` gives
    # below: equal values let an arm reading what the run reached pass while
    # reading the bar it was judged against.
    return ValueAreaExcursionEvent(
        instrument=instrument,
        timestamp=at,
        kind=kind,
        side=side,
        edge_price=edge_price,
        close_price=edge_price + 0.5,
        closes=closes,
        volume_outside=volume_outside,
        value_area_low=_VAL,
        value_area_high=_VAH,
        min_closes=min_closes,
        min_volume=min_volume,
    )


def _acceptance(
    at: datetime,
    side: str = "above",
    edge_price: float = _VAH,
    instrument: str = "GCZ6",
    consecutive_closes: int = 4,
    volume_outside: int = 4200,
) -> ValueAreaAcceptanceEvent:
    # `consecutive_closes` is 4 against a `min_closes` of 3 on purpose. Equal
    # values would let an arm reading the observed pair pass while reading the
    # prior instead, which is the one way this can go wrong invisibly.
    return ValueAreaAcceptanceEvent(
        instrument=instrument,
        timestamp=at,
        side=side,
        edge_price=edge_price,
        close_price=edge_price + 0.8,
        consecutive_closes=consecutive_closes,
        volume_outside=volume_outside,
        value_area_low=_VAL,
        value_area_high=_VAH,
        min_closes=3,
        min_volume=2000,
    )


def _break_accept_rows(writer: _SpyWriter) -> list[dict]:
    return [row for _, row in writer.calls if row["episode_type"] == "BREAK_ACCEPT"]


async def test_the_excursion_and_acceptance_streams_reach_a_promoted_row():
    """Through a real bus rather than by calling the handlers, because the
    subscription map is the failure mode: a type left out loses the stream
    silently and the pattern simply never opens."""
    runner, writer = _runner()
    bus = EventBus()
    runner.subscribe(bus)

    await bus.publish(_excursion(_RUN_AT, "STARTED"))
    await bus.publish(_acceptance(_RUN_AT + timedelta(seconds=240)))

    rows = _break_accept_rows(writer)
    assert len(rows) == 1
    assert rows[0]["verdict"] == "PROMOTED"
    assert rows[0]["side"] == "LONG"
    assert rows[0]["level_price"] == _VAH
    assert rows[0]["resolved_at"] == _RUN_AT + timedelta(seconds=240)


def test_the_prior_on_the_row_is_the_one_the_tracker_reported():
    """Not the one this layer could look up. The tracker judged the run, so a
    second reader of the same config would agree with it right up until the day
    the config moved and one of the two was restarted."""
    runner, writer = _runner()

    runner.on_value_area_excursion(_excursion(_RUN_AT, "STARTED", min_closes=5, min_volume=9000))
    runner.on_value_area_acceptance(_acceptance(_RUN_AT + timedelta(seconds=300)))

    (row,) = _break_accept_rows(writer)
    assert row["priors"]["acceptance_min_closes"] == 5
    assert row["priors"]["acceptance_min_volume"] == 9000


def test_the_observed_pair_on_the_row_is_the_one_the_acceptance_reported():
    """EI-5a's forwarding leg, and the reason the hook was widened rather than
    the detector given a new input. The two values are already on the event that
    fires the promotion, so the runner passes them through; deriving them here
    would be a second reader of a measurement the tracker owns."""
    runner, writer = _runner()

    runner.on_value_area_excursion(_excursion(_RUN_AT, "STARTED"))
    runner.on_value_area_acceptance(
        _acceptance(
            _RUN_AT + timedelta(seconds=300), consecutive_closes=7, volume_outside=31000
        )
    )

    (row,) = _break_accept_rows(writer)
    assert row["observed"] == {"acceptance_closes": 7, "acceptance_volume": 31000}


def test_the_observed_pair_on_a_rejected_row_is_the_one_the_excursion_reported():
    """The rejection's leg of the same forwarding, and it was the missing one.

    Binding the prior here rather than what the run reached would report that
    every failed run got exactly as far as the bar it failed, which reads off
    the table as a perfectly calibrated gate and is an artefact of the binding.
    The detector's own arms cannot see this: they are fed the pair directly.
    """
    runner, writer = _runner()

    runner.on_value_area_excursion(_excursion(_RUN_AT, "STARTED"))
    runner.on_value_area_excursion(
        _excursion(
            _RUN_AT + timedelta(seconds=180), "REJECTED", closes=2, volume_outside=640
        )
    )

    (row,) = _break_accept_rows(writer)
    assert row["verdict"] == "INVALIDATED"
    assert row["observed"] == {"acceptance_closes": 2, "acceptance_volume": 640}


def test_the_regime_pair_the_runner_holds_rides_the_break_accept_row():
    runner, writer = _runner()
    runner.on_svi_update(_svi(_RUN_AT - timedelta(seconds=30), "TRENDING_LONG", "DRIFT_LONG"))

    runner.on_value_area_excursion(_excursion(_RUN_AT, "STARTED"))
    runner.on_value_area_acceptance(_acceptance(_RUN_AT + timedelta(seconds=240)))

    (row,) = _break_accept_rows(writer)
    assert row["instant_regime"] == "TRENDING_LONG"
    assert row["confirmed_regime"] == "DRIFT_LONG"


def test_seeding_drops_the_excursion_rather_than_the_row():
    """Both kinds are gated, and both have to be: one opens a candidate and the
    other resolves it. A candidate opened from replayed tape would resolve into
    a live row once seeding ended, double-counting a base rate the seeder
    replays on every restart."""
    runner, writer = _runner()
    runtime_flags.set_seeding_active(True)
    try:
        runner.on_value_area_excursion(_excursion(_RUN_AT, "STARTED"))
        runner.on_value_area_acceptance(_acceptance(_RUN_AT + timedelta(seconds=240)))
    finally:
        runtime_flags.set_seeding_active(False)

    assert writer.calls == []
    assert runner.break_accept.tracked is None


def test_seeding_gates_an_acceptance_for_a_run_already_in_flight():
    """The flag is the runner's one switch and this detector does not
    second-guess it, so a run opened live goes blind for as long as it is on
    rather than taking the promotion.

    That window is reachable: the SVI re-seed at ``backfill/seeder.py`` turns
    seeding on mid-session around an in-process replay of stored trades, and
    the bus stays live throughout. An acceptance landing inside it is genuine
    and is dropped, so the run reaches its deadline and logs EXPIRED. That is
    the cost of one meaning for the flag, and the alternative is worse: a
    detector that decides for itself when seeding does not apply to it is a
    second definition of seeding, held in one file.
    """
    runner, writer = _runner()
    runner.on_value_area_excursion(_excursion(_RUN_AT, "STARTED"))

    runtime_flags.set_seeding_active(True)
    try:
        runner.on_value_area_acceptance(_acceptance(_RUN_AT + timedelta(seconds=240)))
    finally:
        runtime_flags.set_seeding_active(False)

    assert _break_accept_rows(writer) == []
    assert runner.break_accept.tracked is not None


def test_a_quiet_run_expires_on_the_minute_close_at_its_deadline():
    """The bar reaches BREAK_ACCEPT as a stamp and nothing else. A run whose
    tape stopped printing has no event of its own left to arrive, so without
    this heartbeat it would sit open until a roll or a shutdown found it."""
    runner, writer = _runner()
    runner.on_value_area_excursion(_excursion(_RUN_AT, "STARTED"))

    deadline = _RUN_AT + timedelta(seconds=runner.break_accept.ACCEPTANCE_DEADLINE_S)
    for offset in (0, 1801, 1862):
        runner.on_trade(_trade(_RUN_AT + timedelta(seconds=offset), 3413.0))

    (row,) = _break_accept_rows(writer)
    assert row["verdict"] == "EXPIRED"
    assert row["resolved_at"] == deadline


def test_the_daily_reset_resolves_the_run_the_tracker_just_forgot():
    """The same block calls ``volume_profile.reset_session()``, which drops the
    run inside the tracker without publishing anything. A candidate left here
    waits for a rejection its own upstream can no longer send."""
    runner, writer = _runner()
    runner.on_value_area_excursion(_excursion(_RUN_AT, "STARTED"))
    last_print = _RUN_AT + timedelta(seconds=90)
    runner.on_trade(_trade(last_print, 3413.0))

    runner.reset_daily()

    (row,) = _break_accept_rows(writer)
    assert row["verdict"] == "INVALIDATED"
    assert row["resolved_at"] == last_print
    assert runner.break_accept.tracked is None


def test_the_daily_reset_leaves_a_stop_run_candidate_in_flight():
    """The asymmetry is deliberate. A reclaim can still legitimately arrive
    after the boundary because the candidate holds its own level price; an
    acceptance run cannot, because its upstream forgot it."""
    runner, writer = _runner()
    runner.on_key_level(
        _key_level(datetime(2026, 8, 21, 6, 40, tzinfo=_UTC), 4620.0, "support", 20)
    )
    runner.on_sweep(
        _sweep(datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC), 4620.0, Side.SELL, -6.0)
    )
    assert runner.stop_run_reclaim.tracked != []

    runner.reset_daily()

    assert runner.stop_run_reclaim.tracked != []
    assert writer.calls == []


def test_the_drain_resolves_a_run_outside_the_value_area():
    runner, writer = _runner()
    runner.on_value_area_excursion(_excursion(_RUN_AT, "STARTED"))

    runner.drain(at=_RUN_AT + timedelta(seconds=120))

    (row,) = _break_accept_rows(writer)
    assert row["verdict"] == "INVALIDATED"
    assert row["resolved_at"] == _RUN_AT + timedelta(seconds=120)


def test_a_contract_roll_rebinds_break_accept_as_well():
    runner, writer = _runner()

    runner.reset("GCG7", at=_RUN_AT)
    runner.on_value_area_excursion(_excursion(_RUN_AT + timedelta(seconds=60), "STARTED"))
    runner.on_value_area_acceptance(_acceptance(_RUN_AT + timedelta(seconds=300)))

    (row,) = _break_accept_rows(writer)
    assert row["instrument"] == "GCG7"


# --- P3: the LOADING routing --------------------------------------------------
#
# The detector is replayed against real tape in `test_loading.py`, which hands it
# the fields it wants. These arms are the other half of the same question the
# STOP_RUN_RECLAIM block above asks: whether the live streams reach those fields
# at all, and whether each route sits where the guards around it require.
#
# Three of them are about POSITION rather than about presence, and each names a
# way the route can be present and still wrong: the trade route below the
# out-of-order guards, the sweep route above the level match, and the bar route
# inside the minute close.

_LOAD_AT = datetime(2026, 8, 21, 6, 45, tzinfo=_UTC)


def _loading_rows(writer: _SpyWriter) -> list[dict]:
    return [
        row
        for _, row in writer.calls
        if row["episode_type"] in ("LOADING_AGGRESSIVE", "LOADING_PASSIVE")
    ]


def _quiet(runner: EpisodeRunner, at: datetime | None = None) -> None:
    """The regime the aggressive mode's open gate admits. Passive has no gate,
    so the arms that exercise it set a trending pair instead."""
    runner.on_svi_update(_svi(at or _LOAD_AT, "NEUTRAL", "NEUTRAL"))


def test_two_large_prints_on_one_side_reach_an_armed_campaign():
    """The whole aggressive route in one arm: the size, the side, the price and
    the regime pair all have to survive the trip from ``TradeEvent`` to the
    detector, and the row is what proves it.

    Twenty seconds apart is four burst timeouts, so the second print starts a
    second burst rather than extending the first. That is the arming condition
    Q-LOAD.1 states, and it is why the two prints cannot simply be adjacent.

    The two sizes differ, and both are clear of the floor, because this is the
    only arm on which the size claim above is testable. The detector cannot make
    it: it is handed a volume. Passing the floor here in place of the print's own
    would leave every verdict, stamp and price below unchanged and write a table
    saying every campaign in production opened on exactly twenty lots.
    """
    runner, writer = _runner()
    _quiet(runner)

    runner.on_trade(_trade(_LOAD_AT.replace(second=10), 4620.0, volume=25))
    runner.on_trade(_trade(_LOAD_AT.replace(second=30), 4620.0, volume=60))

    (row,) = _loading_rows(writer)
    assert row["episode_type"] == "LOADING_AGGRESSIVE"
    assert row["verdict"] == "PROMOTED"
    assert row["side"] == "LONG"
    assert row["level_price"] == 4620.0
    assert row["resolved_at"] == _LOAD_AT.replace(second=30)
    assert row["confirmed_regime"] == "NEUTRAL"
    assert row["observed"] == {
        "first_burst_contracts": 25,
        "second_burst_contracts": 60,
    }


@pytest.mark.parametrize(
    ("volume", "opens"),
    [(20, True), (19, False)],
    ids=["at-the-floor", "under-the-floor"],
)
def test_the_print_size_floor_decides_what_reaches_the_detector(volume, opens):
    """Locked decision 8's twenty contracts, and the boundary rather than a
    comfortable pair: the floor is stated as at-or-above, so nineteen and twenty
    are the two prints that tell a ``>=`` from a ``>``.

    Asserted on the tracked candidate rather than on a row, because a print that
    opens a campaign writes nothing until something resolves it. A row-only
    assertion here would pass on a floor that admitted neither print.
    """
    runner, _ = _runner()
    _quiet(runner)

    runner.on_trade(_trade(_LOAD_AT.replace(second=10), 4620.0, volume=volume))

    assert (runner.loading.aggressive.tracked is not None) is opens


def test_a_sweep_that_matches_no_level_still_contradicts_a_campaign():
    """The sweep route takes the sweep's own price and sits ABOVE the level
    match, and both halves are load-bearing.

    A passive campaign's level came off an ``AbsorptionEvent``, which is a traded
    price rather than a grid level, so matching the sweep to the grid first would
    compare two vocabularies and hand the detector a level its candidate was
    never opened at. Worse, a sweep matching no grid level at all returns early,
    and this arm is that case: no level is ever published, so a routing placed
    after the match writes nothing and the campaign survives the level giving
    way. The detector applies its own identity band.

    The trending pair is deliberate too. Passive has no regime gate, so this is
    also the arm that shows the pair is recorded without being read.
    """
    runner, writer = _runner()
    runner.on_svi_update(_svi(_LOAD_AT, "TRENDING_LONG", "TRENDING_LONG"))

    runner.on_absorption(_absorption(_LOAD_AT.replace(second=40), 4620.0, Side.SELL))
    runner.on_sweep(_sweep(_LOAD_AT.replace(minute=46, second=10), 4620.2, Side.BUY, 6.0))

    assert runner.levels == {}
    (row,) = _loading_rows(writer)
    assert row["episode_type"] == "LOADING_PASSIVE"
    assert row["verdict"] == "INVALIDATED"
    assert row["side"] == "SHORT"
    assert row["level_price"] == 4620.0
    assert row["resolved_at"] == _LOAD_AT.replace(minute=46, second=10)
    assert row["confirmed_regime"] == "TRENDING_LONG"


def test_a_quiet_campaign_expires_on_a_minute_close():
    """A campaign nobody is adding to has no next print of its own to notice its
    deadline on, and an hour of silence is exactly what EXPIRED records. The
    minute close is the only clock this layer has, so the bar route is what
    turns that silence into a row.

    Every print after the opening one is a single lot, below the floor, so none
    of them can reach the detector directly. Without the bar route there is no
    row at all.
    """
    runner, writer = _runner()
    _quiet(runner)

    runner.on_trade(_trade(_LOAD_AT.replace(second=10), 4620.0, volume=25))
    # Closes 06:45 at 06:46:00, an hour short of the deadline.
    runner.on_trade(_trade(_LOAD_AT.replace(hour=7, minute=46, second=30), 4620.0))
    # Closes 07:46 at 07:47:00, which is past it.
    runner.on_trade(_trade(_LOAD_AT.replace(hour=7, minute=47, second=30), 4620.0))

    (row,) = _loading_rows(writer)
    assert row["verdict"] == "EXPIRED"
    assert row["resolved_at"] == _LOAD_AT.replace(hour=7, minute=45, second=10)


def test_a_print_from_a_closed_minute_never_reaches_the_detector():
    """The trade route sits at the BOTTOM of ``on_trade``, below both
    out-of-order guards, and that position is the arm.

    Both things the detector holds refuse a backwards stamp. The clusterer would
    read a late print as extending whichever burst is open, at a price and a
    distance that never happened; ``resolve`` raises outright on a transition
    behind the one before it, which here would take the whole handler out. A
    route at the top of the handler turns this arm into an error rather than a
    failure, which is the loudest possible way to be wrong.
    """
    runner, writer = _runner()
    _quiet(runner)

    runner.on_trade(_trade(_LOAD_AT.replace(second=10), 4620.0, volume=25))
    # Rolls the minute over, so 06:45 is judged and closed.
    runner.on_trade(_trade(_LOAD_AT.replace(minute=46, second=30), 4620.0))
    # A large print from the minute already closed, arriving late.
    runner.on_trade(_trade(_LOAD_AT.replace(second=50), 4640.0, volume=25))

    assert _loading_rows(writer) == []
    tracked = runner.loading.aggressive.tracked
    assert tracked is not None
    assert tracked.level_price == 4620.0


def test_seeding_drops_the_tape_loading_would_open_on():
    """Both routes open a candidate, so both are gated. The second half is the
    control: the same two events ungated open both campaigns, so the arm cannot
    pass on a runner that never routes anything at all."""
    runner, writer = _runner()
    _quiet(runner)

    runtime_flags.set_seeding_active(True)
    try:
        runner.on_trade(_trade(_LOAD_AT.replace(second=10), 4620.0, volume=25))
        runner.on_absorption(_absorption(_LOAD_AT.replace(second=20), 4610.0, Side.SELL))
    finally:
        runtime_flags.set_seeding_active(False)

    assert writer.calls == []
    assert runner.loading.aggressive.tracked is None
    assert runner.loading.passive.tracked is None

    runner.on_trade(_trade(_LOAD_AT.replace(second=30), 4620.0, volume=25))
    runner.on_absorption(_absorption(_LOAD_AT.replace(second=40), 4610.0, Side.SELL))

    assert runner.loading.aggressive.tracked is not None
    assert runner.loading.passive.tracked is not None


def test_the_drain_resolves_both_loading_modes():
    """The detector is in the lifecycle tuple, so the shutdown drain reaches it.
    A campaign open at exit with no row is the same denominator hole the drain
    was built for, reached by a fourth route."""
    runner, writer = _runner()
    _quiet(runner)

    runner.on_trade(_trade(_LOAD_AT.replace(second=10), 4620.0, volume=25))
    runner.on_absorption(_absorption(_LOAD_AT.replace(second=20), 4610.0, Side.SELL))

    runner.drain(at=_LOAD_AT.replace(minute=46))

    assert sorted((row["episode_type"], row["verdict"]) for row in _loading_rows(writer)) == [
        ("LOADING_AGGRESSIVE", "INVALIDATED"),
        ("LOADING_PASSIVE", "INVALIDATED"),
    ]


# --- P3: the LEVEL_RESOLUTION routing -----------------------------------------
#
# The detector is replayed against real tape in `test_level_resolution.py`. These
# arms ask the other question: whether the live streams carry the four fields the
# gate needs, and whether each of the five routes sits where its neighbours
# require.
#
# The position argument runs the OPPOSITE way to LOADING's on one route and the
# same way on the others, which is the thing an editor is most likely to
# "correct". The trade route sits BELOW the level match, because a contest is a
# question about a level and a print matching none has nothing to ask. Every
# route that ANSWERS a contest sits ABOVE its match, because there a miss loses
# the answer rather than an opening.

_LR_AT = datetime(2026, 8, 21, 6, 45, tzinfo=_UTC)


def _lr_rows(writer: _SpyWriter) -> list[dict]:
    return [row for _, row in writer.calls if row["episode_type"] == "LEVEL_RESOLUTION"]


def _contested(runner: EpisodeRunner, *, level: bool = True) -> None:
    """A 25-lot seller into a support the sellers are trending into.

    Every limb of the gate is here and each comes from a different stream: the
    role off the level grid, the aggressor off the trade, the trend off SVI, and
    the band off the level's own zone width.

    The print lands four ticks OFF the level, inside the ten-tick half-zone the
    match admits. A print sitting exactly on the level would make the traded
    price and the grid price the same number, and then nothing downstream could
    tell which of the two the row was opened at.
    """
    if level:
        runner.on_key_level(_key_level(_LR_AT, 4620.0, "support", 20))
    runner.on_svi_update(_svi(_LR_AT, "TRENDING_SHORT", "TRENDING_SHORT"))
    runner.on_trade(
        _trade(_LR_AT.replace(second=10), 4620.4, volume=25, side=Side.SELL)
    )


def test_a_large_print_into_a_level_in_trend_reaches_a_contest():
    """The whole trade route in one arm, answered by the sweep route.

    The sweep prints two ticks off the level, which the contest's own band
    admits, and the row is what proves the level price came off the GRID rather
    than off either traded price.
    """
    runner, writer = _runner()
    _contested(runner)

    runner.on_sweep(_sweep(_LR_AT.replace(minute=47), 4620.2, Side.SELL, -6.0))

    (row,) = _lr_rows(writer)
    assert row["verdict"] == "PROMOTED"
    assert row["side"] == "SHORT"
    assert row["level_price"] == 4620.0
    assert row["resolved_at"] == _LR_AT.replace(minute=47)
    assert row["confirmed_regime"] == "TRENDING_SHORT"
    assert row["priors"]["match_band_ticks"] == 10.0, (
        "the HALF-zone the match actually used, not the twenty-tick zone width; "
        "the detector turns this into the band it answers on"
    )
    assert [phase for phase, _ in row["transitions"]] == [
        "CONTESTED",
        "RESOLVED_BREAK",
    ]


def test_a_sweep_of_a_level_the_grid_has_dropped_still_answers():
    """The sweep route sits ABOVE the level match, and this is that position.

    The grid drops a level the moment the heatmap stops seeing size resting
    there, which is exactly what a break of it looks like from upstream. Routed
    below the match, the sweep that settles the question would find no level to
    match and return, and the contest would then EXPIRE fifteen minutes later as
    though nobody had answered it. The contest carries the band it opened with,
    so it can still recognise the price.
    """
    runner, writer = _runner()
    _contested(runner)

    runner.on_key_level(
        _key_level(_LR_AT.replace(minute=46), 4620.0, "support", 20, "LEVEL_REMOVED")
    )
    assert runner.levels == {}

    runner.on_sweep(_sweep(_LR_AT.replace(minute=47), 4620.2, Side.SELL, -6.0))

    (row,) = _lr_rows(writer)
    assert row["verdict"] == "PROMOTED"
    assert [phase for phase, _ in row["transitions"]] == [
        "CONTESTED",
        "RESOLVED_BREAK",
    ]


def test_a_large_print_matching_no_level_opens_no_contest():
    """The trade route sits BELOW the level match, and this is that position.

    The second half is the control, and without it the arm passes on a runner
    that routes nothing at all: the same print, with the level published,
    opens one.
    """
    runner, _ = _runner()
    _contested(runner, level=False)

    assert runner.levels == {}
    assert runner.level_resolution.tracked == []

    runner.on_key_level(_key_level(_LR_AT, 4620.0, "support", 20))
    runner.on_trade(
        _trade(_LR_AT.replace(second=20), 4620.0, volume=25, side=Side.SELL)
    )

    assert len(runner.level_resolution.tracked) == 1


def test_a_defence_from_each_producer_resolves_a_contest_to_a_hold():
    """Two defences, arriving by two different streams, because the rule counts
    defences rather than counting either producer.

    The absorption route and the marker route are separate wirings and either
    one missing would leave this at one defence, which is a phase rather than an
    answer. The marker's side is deliberately not passed on and the marker here
    is a BUY one at a support, which is what a defence of that level looks like.
    """
    runner, writer = _runner()
    _contested(runner)

    runner.on_absorption(_absorption(_LR_AT.replace(minute=46), 4620.0, Side.BUY))
    assert _lr_rows(writer) == [], "one defence is a phase, not an answer"

    runner.on_marker(
        _marker(_LR_AT.replace(minute=48), 4620.1, "BUY", "DEFENDED_LEVEL")
    )

    (row,) = _lr_rows(writer)
    assert row["verdict"] == "PROMOTED"
    assert row["resolved_at"] == _LR_AT.replace(minute=48)
    assert [phase for phase, _ in row["transitions"]] == [
        "CONTESTED",
        "DEFENDED_ONCE",
        "RESOLVED_HOLD",
    ]


def test_a_contest_nobody_answers_expires_on_a_minute_close():
    """The bar route. A level nobody answers has no event of its own to notice
    its deadline on, so without this the contest sits open until the drain and
    the row reports fifteen minutes as however long the process ran.

    Every print after the opening one is a single lot, below the floor, so none
    of them reaches the detector directly.
    """
    runner, writer = _runner()
    _contested(runner)

    # Closes 06:45 at 06:46:00, short of the 07:00:10 deadline.
    runner.on_trade(_trade(_LR_AT.replace(hour=7, minute=0, second=30), 4620.0))
    # Closes 07:00 at 07:01:00, which is past it.
    runner.on_trade(_trade(_LR_AT.replace(hour=7, minute=1, second=30), 4620.0))

    (row,) = _lr_rows(writer)
    assert row["verdict"] == "EXPIRED"
    assert row["resolved_at"] == _LR_AT.replace(hour=7, minute=0, second=10), (
        "stamped at the deadline, not at the bar that noticed it"
    )


def test_seeding_drops_the_tape_a_contest_would_open_on():
    """The trade route opens a candidate, so it is gated, and the second half is
    the control that stops this passing on a runner that never routes."""
    runner, writer = _runner()
    runner.on_key_level(_key_level(_LR_AT, 4620.0, "support", 20))
    runner.on_svi_update(_svi(_LR_AT, "TRENDING_SHORT", "TRENDING_SHORT"))

    runtime_flags.set_seeding_active(True)
    try:
        runner.on_trade(
            _trade(_LR_AT.replace(second=10), 4620.0, volume=25, side=Side.SELL)
        )
    finally:
        runtime_flags.set_seeding_active(False)

    assert writer.calls == []
    assert runner.level_resolution.tracked == []

    runner.on_trade(
        _trade(_LR_AT.replace(second=30), 4620.0, volume=25, side=Side.SELL)
    )

    assert len(runner.level_resolution.tracked) == 1


def test_the_drain_resolves_a_contest_in_flight():
    """The detector is in the lifecycle tuple, so the shutdown drain reaches it.
    A contest open at exit with no row is the denominator hole locked decision 3
    rules against, and INVALIDATED is the right label for it here for the same
    reason it is everywhere else: the question was not answered, a rule ended
    it."""
    runner, writer = _runner()
    _contested(runner)

    runner.drain(at=_LR_AT.replace(minute=50))

    (row,) = _lr_rows(writer)
    assert row["verdict"] == "INVALIDATED"
    assert row["resolved_at"] == _LR_AT.replace(minute=50)


# --- P3: the FLOW_ABSORPTION routing ------------------------------------------
#
# The detector is replayed against real stored tape in `test_flow_absorption.py`,
# which hands it a reference price as an argument. These arms ask where that
# argument comes from, because it is the whole of this detector's wiring: it
# holds no level grid, no size floor and no clock, so everything on the row that
# is not one of its two sample constants arrives either from the runner or from
# the producer's own event.
#
# The reference is the genuinely new thing here. The other four patterns open on
# a price the event itself carries; this one opens on a price the RUNNER holds,
# which is what makes an event landing before the first print of the process a
# route to a candidate measured from zero.

_FA_REFERENCE = 4600.0
_FA_CONTAINING_CLOSE = 4602.0


def _fa_at(minute: int, second: int) -> datetime:
    return datetime(2026, 8, 21, 9, minute, second, tzinfo=_UTC)


_FA_OPENING = _fa_at(30, 10)
_FA_AT = _fa_at(30, 20)

# Every print is a single lot, below the large-print floor, so this tape drives
# the minute closes and reaches no other detector. The minute the event landed in
# goes on to close two points ABOVE the reference, which is what makes the early
# sample read with the buyer while the verdict goes against him, and what gives
# the arm below a second candidate reference to be wrong about.
_FA_TAPE: list[tuple[datetime, float]] = [
    (_fa_at(30, 40), _FA_CONTAINING_CLOSE),
    (_fa_at(31, 30), 4601.0),
    (_fa_at(32, 30), 4599.0),
    (_fa_at(33, 30), 4597.0),
    (_fa_at(34, 30), 4590.0),
    (_fa_at(35, 30), 4592.0),
    (_fa_at(36, 30), 4593.0),
]


def _flow_absorption(
    at: datetime,
    side: Side = Side.BUY,
    detection_method: str = "FLOW_DELTA",
    window_seconds: int = 300,
    delta_threshold: int = 550,
    returns_floor_points: float = 5.0,
    instrument: str = "GCZ6",
) -> FlowAbsorptionEvent:
    """The producer's own event, with a GC-shaped set of thresholds.

    ``directional_return_points`` is filled in and deliberately never read: it is
    the producer's BACKWARD measure over its own window, and every row it writes
    sits below the floor by construction, so the forward question this layer asks
    cannot be answered from it.
    """
    return FlowAbsorptionEvent(
        instrument=instrument,
        timestamp=at,
        detection_method=detection_method,
        timeframe="5m",
        window_seconds=window_seconds,
        side=side,
        returns_points=1.4,
        directional_return_points=0.3,
        returns_floor_points=returns_floor_points,
        delta=780,
        delta_threshold=delta_threshold,
    )


def _fa_rows(writer: _SpyWriter) -> list[dict]:
    return [row for _, row in writer.calls if row["episode_type"] == "FLOW_ABSORPTION"]


def _absorbed(runner: EpisodeRunner, event: FlowAbsorptionEvent | None = None) -> None:
    """One print for the reference, the event ten seconds later, then the tape."""
    runner.on_trade(_trade(_FA_OPENING, _FA_REFERENCE))
    runner.on_flow_absorption(event if event is not None else _flow_absorption(_FA_AT))
    for at, price in _FA_TAPE:
        runner.on_trade(_trade(at, price))


async def test_the_flow_absorption_stream_reaches_a_promoted_row():
    """Through a real bus rather than by calling the handler, because the
    subscription map is the failure mode: a type left out loses the stream
    silently and the pattern never opens at all.

    The stamp is the second half of the arm. Nothing happens to this episode at
    09:36:00. That is only the bar which revealed where the tape had got to by
    09:35:20, and a row stamped there would report the deadline as five minutes
    and forty seconds, which is a fact about feed cadence rather than about the
    market.
    """
    runner, writer = _runner()
    bus = EventBus()
    runner.subscribe(bus)

    await bus.publish(_trade(_FA_OPENING, _FA_REFERENCE))
    await bus.publish(_flow_absorption(_FA_AT))
    for at, price in _FA_TAPE:
        await bus.publish(_trade(at, price))

    (row,) = _fa_rows(writer)
    assert row["verdict"] == "PROMOTED"
    assert row["side"] == "LONG"
    assert row["opened_at"] == _FA_AT
    assert row["resolved_at"] == _FA_AT + timedelta(
        seconds=runner.flow_absorption.VERDICT_DEADLINE_S
    )
    assert [phase for phase, _ in row["transitions"]] == ["FLOW_DELTA", "EARLY_WITH"]


def test_the_reference_is_the_last_print_and_not_the_bar_it_landed_in():
    """The runner supplies the reference, and this is the arm that says which
    price it supplies.

    The event lands ten seconds after a print at 4600.0, in a minute that goes on
    to close at 4602.0. Only one of those is available when the event arrives;
    the other is two points away and eighty seconds in the future.

    Two points is worth a verdict here. The tape ends ten points below the
    reference against a floor of eleven, so it EXPIRES; measured from the
    minute's close instead it is twelve points and the row would read PROMOTED.
    """
    runner, writer = _runner()

    _absorbed(runner, _flow_absorption(_FA_AT, returns_floor_points=11.0))

    (row,) = _fa_rows(writer)
    assert row["level_price"] == _FA_REFERENCE
    assert row["verdict"] == "EXPIRED"


def test_an_event_before_the_first_print_opens_nothing():
    """There is nowhere for the reference to come from yet.

    Before the first trade the runner's last price is still its initial 0.0, and
    a candidate opened on that measures the whole of the move from zero, so it
    logs PROMOTED against any tape at all. Dropping the event loses one episode;
    keeping it writes a row that is false rather than missing.

    The second half is the control. Without it this passes on a runner that
    routes the stream nowhere.
    """
    runner, writer = _runner()

    runner.on_flow_absorption(_flow_absorption(_FA_AT))

    assert runner.flow_absorption.tracked == []
    assert writer.calls == []

    runner.on_trade(_trade(_FA_OPENING, _FA_REFERENCE))
    runner.on_flow_absorption(_flow_absorption(_FA_AT))

    assert len(runner.flow_absorption.tracked) == 1


def test_seeding_drops_the_flow_the_layer_would_open_on():
    """The handler opens a candidate, so it is gated. A candidate opened on
    replayed tape would resolve into a live row once seeding ended, inflating a
    base rate the seeder replays on every restart.

    The reference print is fed outside the flag, so what this removes is the
    event alone rather than the state the event needs.
    """
    runner, writer = _runner()
    runner.on_trade(_trade(_FA_OPENING, _FA_REFERENCE))

    runtime_flags.set_seeding_active(True)
    try:
        runner.on_flow_absorption(_flow_absorption(_FA_AT))
    finally:
        runtime_flags.set_seeding_active(False)

    assert writer.calls == []
    assert runner.flow_absorption.tracked == []

    runner.on_flow_absorption(_flow_absorption(_FA_AT))

    assert len(runner.flow_absorption.tracked) == 1


def test_the_row_is_written_from_the_producers_own_event():
    """Side and all three thresholds come off the event, not off this layer.

    The floor is the one with teeth. This tape ends ten points with the seller,
    which the default of five would call INVALIDATED; the event's own floor of
    twelve is what makes it EXPIRED. So the verdict is part of the assertion
    rather than the priors being read back in isolation, where a row carrying
    the right numbers beside a verdict reached with the wrong ones would pass.

    The regime pair is the mirror image: it is on the row because the RUNNER
    holds it, the event carrying no regime of its own, and this is the one
    pattern of the five that gates on neither.
    """
    runner, writer = _runner()
    runner.on_svi_update(_svi(_fa_at(29, 0), "TRENDING_SHORT", "DRIFT_SHORT"))

    _absorbed(
        runner,
        _flow_absorption(
            _FA_AT,
            side=Side.SELL,
            detection_method="LARGE_TRADE_FT",
            window_seconds=600,
            delta_threshold=900,
            returns_floor_points=12.0,
        ),
    )

    (row,) = _fa_rows(writer)
    assert row["side"] == "SHORT"
    assert row["verdict"] == "EXPIRED"
    assert row["priors"]["returns_floor_points"] == 12.0
    assert row["priors"]["delta_threshold"] == 900
    assert row["priors"]["window_seconds"] == 600
    assert row["instant_regime"] == "TRENDING_SHORT"
    assert row["confirmed_regime"] == "DRIFT_SHORT"
    assert [phase for phase, _ in row["transitions"]] == [
        "LARGE_TRADE_FT",
        "EARLY_AGAINST",
    ]


def test_the_drain_resolves_a_flow_episode_in_flight():
    """The detector is in the lifecycle tuple, so the shutdown drain reaches it.
    Five minutes is the shortest deadline of the five patterns, and a process
    stopping inside one still leaves an opened episode with no row, which is the
    denominator hole locked decision 3 rules against."""
    runner, writer = _runner()
    runner.on_trade(_trade(_FA_OPENING, _FA_REFERENCE))
    runner.on_flow_absorption(_flow_absorption(_FA_AT))

    runner.drain(at=_fa_at(32, 0))

    (row,) = _fa_rows(writer)
    assert row["verdict"] == "INVALIDATED"
    assert row["resolved_at"] == _fa_at(32, 0)


def test_a_contract_roll_rebinds_flow_absorption_as_well():
    """The same tuple reached by the other lifecycle call. A candidate opened
    after a roll and stamped on the retired contract is the failure the pairing
    of the named attributes and the detector list exists to make hard."""
    runner, writer = _runner()

    runner.reset("GCG7", at=_fa_at(29, 0))
    _absorbed(runner)

    (row,) = _fa_rows(writer)
    assert row["instrument"] == "GCG7"


# P4 step 5: the ledger seam.
#
# `_record` is the only route to the writer, so it is also the only route the
# ledger needs. The load-bearing property is the ORDER and the isolation: the
# row is the durable artifact and a ledger defect must not cost one.
#
# That is not a hypothetical. `BiasLedger` raises on purpose for an unknown
# episode type or an unknown side, so a seventh detector shipped without a
# weight would take out the rest of that handler's work - and `_record`'s work
# is the episode log, which is P3's working product.
#
# The mechanism here used to be stated as `EventBus` swallowing handler
# exceptions "with no traceback anywhere", and that is wrong: the bus catches
# and calls `logger.exception` (`core/event_bus.py:74-79` sync, `:85-86`
# async), so the traceback IS there. What the bus does not do is finish the
# handler, so the events after the raising one in the same `_record` list lose
# their rows silently. That is the property these arms pin, and the inaccurate
# version mattered because a reader trusting it during an incident would not go
# looking for a traceback that exists.


def _stub_decision(side: str, at: datetime, enabled: bool) -> SimpleNamespace:
    """Every field `_feed_ledger` reads off a decision, in one place.

    Both stubs below build their return here rather than each holding its own
    literal. The runner's log line is where the shadow record P5 fits against
    comes from, so it grows a field whenever that record turns out to be
    missing one, and a stub that has not grown with it takes the contained
    error path instead of failing - see
    `test_a_stub_ledger_is_not_silently_taking_the_failure_path`.
    """
    return SimpleNamespace(
        side=side,
        at=at,
        emit=False,
        enabled=enabled,
        conviction=0.0,
        raw_conviction=0.0,
        threshold=0.60,
        conviction_met=False,
        fresh_confirmation=None,
        reason="stub",
    )


class _SpyLedger:
    def __init__(self, *, raises: bool = False) -> None:
        # The two ledger log lines are labelled by the ledger, so a stub needs
        # one. See `test_the_ledger_lines_are_labelled_by_the_ledger`.
        self.instrument = "GCZ6"
        self.observed: list[object] = []
        self.checked: list[bool] = []
        self._raises = raises

    def observe(self, event: object) -> None:
        if self._raises:
            raise RuntimeError("ledger is broken")
        self.observed.append(event)

    def filing_side(self, event: object) -> str:
        return event.side

    def changelog(self, side: str, at: datetime) -> str | None:
        return None

    def emission_check(self, side: str, at: datetime, *, enabled: bool) -> object:
        self.checked.append(enabled)
        return _stub_decision(side, at, enabled)


class _OrderSpyLedger:
    """Records how many rows the writer already held each time it was fed.

    The order is asserted through the writer rather than through a shared
    journal because the writer is the thing the order is ABOUT.
    """

    def __init__(self, writer: _SpyWriter) -> None:
        self.instrument = "GCZ6"
        self._writer = writer
        self.rows_at_observe: list[int] = []

    def observe(self, event: object) -> None:
        self.rows_at_observe.append(len(self._writer.calls))

    def filing_side(self, event: object) -> str:
        return event.side

    def changelog(self, side: str, at: datetime) -> str | None:
        return None

    def emission_check(self, side: str, at: datetime, *, enabled: bool) -> object:
        return _stub_decision(side, at, enabled)


def test_the_row_is_written_before_the_ledger_is_fed():
    """Strictly after the row is a stated design property, so it gets an arm.

    `test_a_ledger_that_raises_does_not_cost_the_episode_row` does not cover
    it: the containment catches the exception either way, so that arm passes
    with the two calls in either order. What the containment does NOT catch is
    a `BaseException` - a `KeyboardInterrupt` landing inside `observe` during a
    shutdown, which is exactly when in-flight rows are being drained - and fed
    first, that loses the row. The order is the property; the try/except is the
    second layer, not the first.
    """
    runner, writer = _runner()
    ledger = _OrderSpyLedger(writer)
    runner.ledger = ledger

    _feed(runner, _fixture_stream(_by_id(1714)))

    assert writer.calls
    # Each observe sees its OWN row already written, so the counts run 1, 2, 3.
    assert ledger.rows_at_observe == list(range(1, len(writer.calls) + 1))


def test_an_episode_reaching_the_recorder_moves_the_ledger():
    ledger = BiasLedger("GCZ6")
    runner, writer = _runner(ledger=ledger)

    _feed(runner, _fixture_stream(_by_id(1714)))

    (_, row) = writer.calls[0]
    assert row["verdict"] == "PROMOTED"
    assert ledger.score(row["side"], row["resolved_at"]) == pytest.approx(0.10)


def test_a_runner_with_no_ledger_still_records_the_row():
    """The default. P4 must be droppable without taking P3 with it."""
    runner, writer = _runner(ledger=None)

    _feed(runner, _fixture_stream(_by_id(1714)))

    assert len(writer.calls) == 1
    assert writer.calls[0][1]["verdict"] == "PROMOTED"


def test_a_ledger_that_raises_does_not_cost_the_episode_row():
    """The row is written FIRST and the ledger call is contained.

    Standing in for an exception that production would never show: the bus
    swallows it, so without the containment here the failure is a silently
    truncated episode log rather than a traceback.
    """
    ledger = _SpyLedger(raises=True)
    runner, writer = _runner(ledger=ledger)

    _feed(runner, _fixture_stream(_by_id(1714)))

    assert len(writer.calls) == 1
    assert writer.calls[0][1]["verdict"] == "PROMOTED"


def test_a_ledger_failure_is_logged_rather_than_swallowed():
    ledger = _SpyLedger(raises=True)
    runner, _ = _runner(ledger=ledger)

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))

    assert any(entry["event"] == "episodes.ledger_failed" for entry in logs)


def test_the_emission_decision_is_evaluated_and_logged_while_the_flag_is_off():
    """The phase ships the gate wired, evaluated, logged and OFF. Without the
    log there is no shadow record for P5 to fit the threshold against, and the
    'off' half would be indistinguishable from 'not built'."""
    runner, _ = _runner(ledger=BiasLedger("GCZ6"), emission_enabled=lambda: False)

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))

    checks = [entry for entry in logs if entry["event"] == "episodes.emission_check"]
    assert len(checks) == 1
    assert checks[0]["emit"] is False
    assert checks[0]["enabled"] is False


def test_the_off_path_log_carries_the_counterfactual():
    """C1. `emit` and `enabled` are constants for the whole shadow period and
    `reason` short-circuits to "emission disabled", so the arm above passes on
    a line carrying no information at all. P5 cannot count what would have
    fired, which is the one thing the log exists for.

    The freshness limb is the sharp one: it is what the phase is about, and it
    reached the record in no form.
    """
    runner, _ = _runner(ledger=BiasLedger("GCZ6"), emission_enabled=lambda: False)

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))

    (check,) = [e for e in logs if e["event"] == "episodes.emission_check"]
    assert check["conviction_met"] is False
    assert check["fresh_type"] == "STOP_RUN_RECLAIM"
    assert check["threshold"] == 0.60
    assert check["at"] is not None
    # C6, the observability half. `conviction` is logged post-clamp, so a raw
    # sum of 0.99 and one of 3.0 both log 1.0 and the saturation dead zone is
    # invisible in the artifact as well as unfixed in the code. The dead zone
    # itself is deliberately NOT closed - see `test_the_clamp_still_saturates`.
    assert check["raw_conviction"] == pytest.approx(0.10)


def test_the_shadow_records_join_key_survives_the_json_renderer():
    """`at` is the only thing joining a check line back to its episode row, and
    it reaches a consumer through `JSONRenderer` rather than through
    `capture_logs`. A `datetime` has no JSON form, so the renderer falls back to
    `repr` and the join key ships as `datetime.datetime(2026, 8, 26, ...)`,
    which nothing outside Python parses.

    Asserted through the renderer on purpose. The kwarg is where the defect
    looks fine: the arm above reads `check["at"] is not None` and passes on the
    value that breaks the join.
    """
    runner, writer = _runner(ledger=BiasLedger("GCZ6"), emission_enabled=lambda: False)

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))

    (check,) = [e for e in logs if e["event"] == "episodes.emission_check"]
    rendered = json.loads(JSONRenderer()(None, "info", dict(check)))

    # The join itself, performed rather than described: parse the rendered
    # stamp and match it against the row this line is supposed to reach.
    (row,) = _episode_rows(writer)
    assert datetime.fromisoformat(rendered["at"]) == row["resolved_at"]


def test_the_emission_flag_is_read_at_each_evaluation():
    """A captured bool would defeat DE-24 before it is answered.

    One of that evaluation's three candidate homes is a `runtime_triggers` file
    read with no restart at all. A flag snapshotted at construction cannot honour
    that home, so the runner takes a callable and calls it per evaluation.
    """
    flag = {"on": False}
    ledger = _SpyLedger()
    runner, _ = _runner(ledger=ledger, emission_enabled=lambda: flag["on"])

    _feed(runner, _fixture_stream(_by_id(1714)))
    before = len(ledger.checked)
    flag["on"] = True
    _feed(runner, _fixture_stream(_by_id(1720)))

    # Asserted as a split rather than as an exact list: the second stream feeds
    # a runner that already has state, so it resolves the candidate it opens AND
    # anything the first stream left in flight. How many episodes that is is the
    # detectors' business, not this test's. What is this test's business is that
    # every evaluation before the flip read False and every one after read True,
    # off one runner that was never reconstructed.
    assert before >= 1
    assert ledger.checked[:before] == [False] * before
    assert ledger.checked[before:] == [True] * (len(ledger.checked) - before)
    assert len(ledger.checked) > before


def test_the_flag_defaults_off_when_no_reader_is_given():
    ledger = _SpyLedger()
    runner, _ = _runner(ledger=ledger, emission_enabled=None)

    _feed(runner, _fixture_stream(_by_id(1714)))

    assert ledger.checked == [False]


def test_a_stub_ledger_is_not_silently_taking_the_failure_path():
    """The guard on the stubs above, and it caught a live drift.

    `_feed_ledger` contains its own exceptions on purpose, which means a stub
    that has fallen behind the object it stands for does not fail a test - it
    routes the run through `episodes.ledger_failed` and every assertion still
    holds, because each of them is on state the stub recorded BEFORE the
    attribute the runner wanted was missing. The arms above would have gone on
    passing while covering the error path instead of the path they name.

    That is not hypothetical: adding the counterfactual fields to the emission
    line left `_SpyLedger.emission_check` returning a namespace without them,
    and this arm is what surfaces it. Assert on the absence of the failure
    event rather than on the stub's shape, so it also catches the next field
    the runner reads.
    """
    ledger = _SpyLedger()
    runner, _ = _runner(ledger=ledger, emission_enabled=None)

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))

    assert [entry for entry in logs if entry["event"] == "episodes.ledger_failed"] == []
    assert ledger.checked == [False]


def test_the_changelog_reaches_a_log_with_its_line_intact():
    """The changelog is the phase's headline product and nothing pinned it.

    `ledger_changed` appeared in no test, so deleting the three-line block
    that emits it killed nothing, and the narrative locked decision 4 calls
    the point of the ledger would have stopped being written with the suite
    still green. `emission_check` had an arm; this one did not.

    Asserted on the payload rather than on the event name, because the name
    alone survives the block being reduced to a bare `logger.info` - and the
    payload is also where the changelog's arithmetic becomes observable from
    outside `test_ledger.py`, which is the other gap it closes.
    """
    ledger = BiasLedger("GCZ6")
    runner, _ = _runner(ledger=ledger)

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))

    changed = [entry for entry in logs if entry["event"] == "episodes.ledger_changed"]
    assert len(changed) == 1
    assert changed[0]["change"] == (
        "long case 0.10, up from 0.00: STOP_RUN_RECLAIM PROMOTED at 4620 (+0.10)"
    )


def test_the_ledger_lines_are_labelled_by_the_ledger():
    """What makes the rebind below observable, rather than merely correct.

    `BiasLedger.instrument` was assigned twice and read nowhere in `src`. The
    rebind's own justification is that "a label that goes stale on a roll is a
    log line naming a contract that is no longer trading", and there was no
    such line: both ledger lines took the runner's copy, so the ledger's label
    could go stale without a single log differing.

    These two lines report the LEDGER's state - its changelog, its gate - so
    they take the ledger's label. The arm desyncs the two deliberately,
    because while they agree no assertion can tell which one was read, and a
    divergence is exactly the condition the rebind exists to prevent: if it
    ever happens, the log is where it has to be visible.
    """
    ledger = BiasLedger("GCZ6")
    runner, _ = _runner(ledger=ledger)
    ledger.instrument = "GCQ7"

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))

    lines = [
        entry
        for entry in logs
        if entry["event"] in ("episodes.ledger_changed", "episodes.emission_check")
    ]
    assert len(lines) >= 2
    assert {entry["instrument"] for entry in lines} == {"GCQ7"}
    # The row is still the runner's business and still carries the runner's
    # label. This arm moves the two ledger lines and nothing else.
    assert runner.instrument == "GCZ6"


def test_a_contract_roll_rebinds_the_ledger_too():
    """The same pairing the detector list exists to enforce, one layer along.

    The runner rebinds its own instrument on a roll because the row is stamped
    with it. The ledger is a second per-product object holding the same label,
    and a label that goes stale on a roll is a log line naming a contract that
    is no longer trading.
    """
    ledger = BiasLedger("GCZ6")
    runner, _ = _runner(ledger=ledger)

    runner.reset("GCG7", at=datetime(2026, 8, 21, 6, 40, tzinfo=_UTC))

    assert ledger.instrument == "GCG7"


def test_a_contract_roll_does_not_discard_the_accumulated_bias():
    """Deliberate, and the opposite call to the one the level grid takes.

    A roll destroys the grid a candidate was opened against, so the grid is
    cleared. It does not destroy which way gold is going, and the ledger's two
    cases are about direction rather than about a contract. The decay already
    handles staleness on the only timescale that matters here: a roll takes far
    longer than the 1800 s half-life, so anything genuinely stale is already
    near zero by the time the roll lands.
    """
    ledger = BiasLedger("GCZ6")
    runner, _ = _runner(ledger=ledger)
    _feed(runner, _fixture_stream(_by_id(1714)))
    rolled_at = datetime(2026, 8, 21, 6, 47, tzinfo=_UTC)
    before = ledger.score("LONG", rolled_at)
    assert before > 0

    runner.reset("GCG7", at=rolled_at)

    assert ledger.score("LONG", rolled_at) == pytest.approx(before)


# -- The WS bridge seam (P6) --------------------------------------------------
#
# The dashboard tape needs the resolved episode as an event, and the only route
# to a WS client is the bus, because `websocket/server.py` subscribes by TYPE.
# Publishing is not a delivery path; a SUBSCRIBER is one, and the only
# subscriber P6 adds is a serializer, so `test_the_episode_layer_imports_no_
# delivery_path` above still holds and is not relaxed for any of this.


class _BusSpy:
    """A SYNC handler on purpose.

    `EventBus.publish` calls a sync handler inline and only defers coroutine
    ones, so a sync spy completes inside the first step of the task
    `publish_sync` schedules. That makes one `asyncio.sleep(0)` a sufficient
    and deterministic wait rather than a slept-on race.
    """

    def __init__(self) -> None:
        self.seen: list[EpisodeEvent] = []

    def __call__(self, event: EpisodeEvent) -> None:
        self.seen.append(event)


async def test_a_resolved_episode_is_published_on_the_bus():
    """The live half of P6: the row lands AND the event goes out.

    Asserted together rather than in two arms, because the property is that the
    broadcast is additive. An implementation that published instead of writing
    would pass a broadcast-only arm.
    """
    bus = EventBus()
    spy = _BusSpy()
    bus.subscribe(EpisodeEvent, spy)
    runner, writer = _runner()
    runner.subscribe(bus)

    _feed(runner, _fixture_stream(_by_id(1714)))
    await asyncio.sleep(0)

    assert len(writer.calls) == 1
    assert len(spy.seen) == 1
    published = spy.seen[0]
    assert published.episode_type == "STOP_RUN_RECLAIM"
    assert published.verdict is EpisodeVerdict.PROMOTED
    assert published.resolved_at == _ts("2026-08-21T06:46:00+00:00")


async def test_a_runner_that_was_never_subscribed_broadcasts_nothing():
    """The gate, and it is P4's gate reused rather than a second flag.

    `subscribe` is called only under the template's `episodes.log_enabled`
    (`main.py`), so a runner that was never subscribed holds no bus and cannot
    reach a client. The bus here exists and carries a listener; what it never
    got is the runner.
    """
    bus = EventBus()
    spy = _BusSpy()
    bus.subscribe(EpisodeEvent, spy)
    runner, writer = _runner()

    _feed(runner, _fixture_stream(_by_id(1714)))
    await asyncio.sleep(0)

    assert len(writer.calls) == 1
    assert spy.seen == []


async def test_a_ledger_failure_does_not_cost_the_broadcast():
    """Pins that the publish sits OUTSIDE the ledger's try/except.

    Inside it, a ledger raising would take the tape down with it, and the tape
    is what P7 diagnoses a misfiring detector with. The containment in
    `_feed_ledger` exists to protect the row; it must not also swallow the
    thing that shows a human what happened.
    """
    bus = EventBus()
    spy = _BusSpy()
    bus.subscribe(EpisodeEvent, spy)
    runner, writer = _runner(ledger=_SpyLedger(raises=True))
    runner.subscribe(bus)

    _feed(runner, _fixture_stream(_by_id(1714)))
    await asyncio.sleep(0)

    assert len(writer.calls) == 1
    assert len(spy.seen) == 1


# -- What _record's three consumers owe each other (P6 review, leg A) ----------


class _FailingWriter(_SpyWriter):
    """Records the attempt, then raises on the row at ``fails_at`` (1-based).

    Recording before raising is what lets an arm tell "the row was never
    attempted" apart from "the row was attempted and lost".
    """

    def __init__(self, *, fails_at: int) -> None:
        super().__init__()
        self._fails_at = fails_at

    def add(self, table_key: str, row: dict) -> None:
        super().add(table_key, row)
        if len(self.calls) == self._fails_at:
            raise RuntimeError("batch writer is broken")


async def test_a_lifecycle_resolution_during_seeding_reaches_nothing():
    """``record_episode`` is gated on the seeder; its two siblings were not.

    Every TAPE handler on this runner returns early while
    ``runtime_flags.SEEDING_ACTIVE`` is set, so the gate looks total from
    outside. Three paths reach ``_record`` past all of them: ``reset``,
    ``reset_daily`` and ``drain`` call it directly, on candidates opened from
    live tape before the flag went up. That window is not a cold-start
    curiosity: ``reseed_svi`` sets the flag on a WARM system after the daily
    session reset.

    In it the row is dropped by ``record_episode``'s own gate while the ledger
    still moves and the bus still carries a frame. Two costs, and the second
    one reaches a decision. The seeder replays a bounded recent window on every
    restart, so a case moved here is moved again on the next one, which is the
    exact double-count the store refuses the row to avoid. And the
    ``episodes.emission_check`` line is the shadow record P5 fits its threshold
    against, so a line written here is one with no row to join back to,
    because the row is the thing that was dropped.
    """
    bus = EventBus()
    spy = _BusSpy()
    bus.subscribe(EpisodeEvent, spy)
    ledger = _SpyLedger()
    runner, writer = _runner(ledger=ledger)
    runner.subscribe(bus)

    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))
    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))

    runtime_flags.set_seeding_active(True)
    try:
        with capture_logs() as logs:
            runner.drain(at=at + timedelta(seconds=30))
            await asyncio.sleep(0)
    finally:
        runtime_flags.set_seeding_active(False)

    assert writer.calls == []
    assert ledger.observed == []
    assert spy.seen == []
    assert [e for e in logs if e["event"] == "episodes.emission_check"] == []


async def test_a_row_that_fails_to_write_costs_only_its_own_row():
    """``_feed_ledger``'s docstring names this failure shape as one this layer
    must not have, and contains itself against it. The row write in front of it
    is uncontained, so the shape survives one step upstream: a writer raising
    on the first of two drained candidates costs the second its row, its
    ledger contribution and its tape frame, as well as the first one's.

    ``add`` is a queue append and does not raise in production, which is the
    same footing the ledger containment already sits on. What makes it worth
    pinning is where the exception goes: on the tape handlers the bus swallows
    it, so the failure reads as a silently truncated episode log rather than as
    a traceback, and on this path it escapes into the shutdown that called
    ``drain``.
    """
    bus = EventBus()
    spy = _BusSpy()
    bus.subscribe(EpisodeEvent, spy)
    ledger = _SpyLedger()
    runner, writer = _runner(ledger=ledger, writer=_FailingWriter(fails_at=1))
    runner.subscribe(bus)

    seen = datetime(2026, 8, 21, 6, 40, tzinfo=_UTC)
    runner.on_key_level(_key_level(seen, 4620.0, "support", 20))
    runner.on_key_level(_key_level(seen, 4610.0, "support", 20))
    at = datetime(2026, 8, 21, 6, 44, 55, tzinfo=_UTC)
    runner.on_sweep(_sweep(at, 4620.0, Side.SELL, -6.0))
    runner.on_sweep(_sweep(at, 4610.0, Side.SELL, -6.0))

    with capture_logs() as logs:
        runner.drain(at=at + timedelta(seconds=30))
        await asyncio.sleep(0)

    # Both rows attempted, the first one lost, and neither event's other two
    # consumers paid for it.
    assert len(writer.calls) == 2
    assert len(ledger.observed) == 2
    assert len(spy.seen) == 2
    assert any(entry["event"] == "episodes.record_failed" for entry in logs)


class _ArmedSpy:
    """Sync for the same reason `_BusSpy` is: one `sleep(0)` is then enough."""

    def __init__(self) -> None:
        self.seen: list[EpisodeArmed] = []

    def __call__(self, event: EpisodeArmed) -> None:
        self.seen.append(event)


def _arming_runner(*, threshold: float, enabled: bool):
    """A runner whose ledger arms on the single fixture episode, or does not.

    The threshold is moved rather than five extra episodes being fabricated to
    reach 0.60. What P7.2a pins is the SEAM, and a lowered threshold reaches it
    through the real gate; five hand-built events would only add a fixture that
    can drift away from the detector's own output.

    ``file_break_accept`` is forced ON here and production has it OFF (D581), so
    every BREAK_ACCEPT arm reached through this helper describes the R6 override
    rather than the shipped default. The default is covered separately, by
    ``test_a_promoted_break_accept_is_silenced_on_the_shipped_default``.
    """
    ledger = BiasLedger(
        "GCZ6",
        LedgerConfig(conviction_threshold=threshold, file_break_accept=True),
    )
    return _runner(ledger=ledger, emission_enabled=lambda: enabled)


async def test_an_armed_decision_is_published_for_the_delivery_path():
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    runner, writer = _arming_runner(threshold=0.05, enabled=True)
    runner.subscribe(bus)

    _feed(runner, _fixture_stream(_by_id(1714)))
    await asyncio.sleep(0)

    assert len(_episode_rows(writer)) == 1
    (armed,) = spy.seen
    assert armed.instrument == "GCZ6"
    assert armed.decision.emit is True
    assert armed.decision.fresh_confirmation is not None
    # The changelog the ledger already computed for its own log line, carried
    # rather than recomputed downstream: it is the narrative a trader reads and
    # a second derivation of it is a second thing that can disagree.
    assert armed.changelog is not None
    assert "long case" in armed.changelog


async def test_a_decision_that_did_not_arm_publishes_nothing():
    """Gated on `emit`, not on the breaker alone.

    The breaker is on here and the conviction is 0.10 against the shipped 0.60,
    so a publish keyed off `enabled` rather than off the decision would pass the
    arm above and fail here. That is the whole difference between a delivery
    path and a firehose.
    """
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    runner, writer = _arming_runner(threshold=0.60, enabled=True)
    runner.subscribe(bus)

    _feed(runner, _fixture_stream(_by_id(1714)))
    await asyncio.sleep(0)

    assert len(_episode_rows(writer)) == 1
    assert spy.seen == []


async def test_the_breaker_still_stops_an_otherwise_armed_decision():
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    runner, _ = _arming_runner(threshold=0.05, enabled=False)
    runner.subscribe(bus)

    _feed(runner, _fixture_stream(_by_id(1714)))
    await asyncio.sleep(0)

    assert spy.seen == []


async def test_a_runner_that_was_never_subscribed_arms_nothing_and_does_not_fault():
    """The same gate the tape broadcast has, and it is not free here.

    `main.py` calls `subscribe` only under `episodes.log_enabled`, so that flag
    is upstream of the emission as well as of the tape.

    The second assertion is what makes the first one mean anything, and a
    mutation pass is what showed it: `_arm` runs INSIDE the ledger's
    try/except, so dropping the bus check raises `AttributeError` on
    `None.publish_sync`, the containment swallows it, and an empty spy looks
    identical to a gate that held. Asserting the failure path did not run is
    the only thing that separates them.
    """
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    runner, writer = _arming_runner(threshold=0.05, enabled=True)

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))
        await asyncio.sleep(0)

    assert len(_episode_rows(writer)) == 1
    assert spy.seen == []
    assert [e for e in logs if e["event"] == "episodes.ledger_failed"] == []


async def test_the_armed_instrument_follows_the_ledger_not_the_runner():
    """Which contract the emission names is the ledger's, and it decides real
    things downstream: the row it is saved under and the thread it is sent to.

    The two agree while the roll rebinds both, so this is the only state that
    separates them. `_feed_ledger`'s log lines are labelled the same way and for
    the same reason - a line naming a retired contract is how a failed rebind
    becomes visible instead of silently reattributing evidence.
    """
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    ledger = BiasLedger("GCZ7", LedgerConfig(conviction_threshold=0.05))
    runner, _ = _runner(instrument="GCZ6", ledger=ledger, emission_enabled=lambda: True)
    runner.subscribe(bus)

    _feed(runner, _fixture_stream(_by_id(1714)))
    await asyncio.sleep(0)

    (armed,) = spy.seen
    assert armed.instrument == "GCZ7"


def _episode_at(
    episode_type: str, verdict: EpisodeVerdict, at: datetime, side: str = "LONG"
) -> EpisodeEvent:
    """One resolution, stamped exactly where the caller says.

    The two arms below need a PROMOTED and an INVALIDATED carrying the SAME
    `resolved_at`, which is what a minute close produces and what no detector
    can be driven into on demand from real tape.
    """
    return EpisodeEvent(
        episode_type=episode_type,
        instrument="GCZ6",
        side=side,
        level_price=3400.0,
        verdict=verdict,
        opened_at=at - timedelta(seconds=30),
        resolved_at=at,
        session_bucket="NY",
        instant_regime="NEUTRAL",
        confirmed_regime="NEUTRAL",
    )


async def _close_one_minute(runner: EpisodeRunner) -> None:
    runner.on_trade(_trade(_ts("2026-08-27T10:00:30+00:00"), 3400.0))
    runner.on_trade(_trade(_ts("2026-08-27T10:01:05+00:00"), 3400.0))
    await asyncio.sleep(0)


async def test_a_contradiction_on_the_same_bar_close_does_not_arm_on_the_promotion():
    """The ledger's contradiction guard is unreachable from the seam feeding it.

    `_fresh_confirmation` already refuses a confirmation that a contradiction is
    stamped at or after, and its docstring names this exact case: "two episodes
    resolving on one minute close disagree, and disagreement is not
    confirmation". `_close_minute` calls `_record` once per detector and the
    gate is evaluated per event, so the promotion is scored, armed and published
    while the invalidation that cancels it is still one call away. An arm is
    irreversible: the trader has the message.

    The threshold is 0.04 against an aggregate of 0.05 on purpose. Conviction is
    MET in the correct outcome, so the contradiction is the only thing that can
    stop the arm; stopping it on the score would pass against a ledger carrying
    no guard at all.
    """
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    runner, _ = _arming_runner(threshold=0.04, enabled=True)
    runner.subscribe(bus)
    runner.stop_run_reclaim.on_bar = lambda *, closed_at, close: [
        _episode_at("STOP_RUN_RECLAIM", EpisodeVerdict.PROMOTED, closed_at)
    ]
    runner.break_accept.on_bar = lambda *, closed_at: [
        _episode_at("BREAK_ACCEPT", EpisodeVerdict.INVALIDATED, closed_at)
    ]

    with capture_logs() as logs:
        await _close_one_minute(runner)

    assert spy.seen == []
    checks = [e for e in logs if e["event"] == "episodes.emission_check"]
    # One evaluation for the whole close, not one per detector. This is the
    # property the fix adds; the assertion above is what it buys.
    assert len(checks) == 1
    # Both halves reached the ledger and the gate did run on the aggregate, so
    # an empty spy is the guard holding rather than the seam never firing.
    assert checks[0]["conviction"] == pytest.approx(0.05)
    assert checks[0]["conviction_met"] is True
    assert checks[0]["emit"] is False
    assert [e for e in logs if e["event"] == "episodes.ledger_failed"] == []


async def test_two_resolutions_in_one_list_are_evaluated_together():
    """The same defect one level in, and it is a different code path.

    The arm above coalesces ACROSS the five `_record` calls a bar close makes.
    This one is a single detector returning two resolutions in one list, which
    the loop inside `_record` walks; a fix applied only to `_close_minute` leaves
    it, and a detector resolving two candidates on one deadline is ordinary.
    """
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    runner, _ = _arming_runner(threshold=0.04, enabled=True)
    runner.subscribe(bus)
    runner.stop_run_reclaim.on_bar = lambda *, closed_at, close: [
        _episode_at("STOP_RUN_RECLAIM", EpisodeVerdict.PROMOTED, closed_at),
        _episode_at("BREAK_ACCEPT", EpisodeVerdict.INVALIDATED, closed_at),
    ]

    with capture_logs() as logs:
        await _close_one_minute(runner)

    assert spy.seen == []
    checks = [e for e in logs if e["event"] == "episodes.emission_check"]
    assert len(checks) == 1
    assert checks[0]["conviction_met"] is True
    assert checks[0]["emit"] is False
    assert [e for e in logs if e["event"] == "episodes.ledger_failed"] == []


async def test_a_tape_handler_calling_record_repeatedly_is_one_evaluation():
    """The third path, and it is live tape rather than a bar close.

    `on_absorption` makes three `_record` calls against one `event.timestamp`,
    and `on_sweep`, `on_marker` and `on_trade` have the same shape. A fix that
    coalesces inside `_record` and across `_close_minute` alone leaves all four,
    so the guard stays unreachable on the tape that actually feeds it while the
    two arms above pass. The seam is the inbound event, not the bar.
    """
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    runner, _ = _arming_runner(threshold=0.04, enabled=True)
    runner.subscribe(bus)
    at = _ts("2026-08-27T10:00:30+00:00")
    runner.stop_run_reclaim.on_absorption = lambda **_: [
        _episode_at("STOP_RUN_RECLAIM", EpisodeVerdict.PROMOTED, at)
    ]
    runner.level_resolution.on_absorption = lambda **_: [
        _episode_at("BREAK_ACCEPT", EpisodeVerdict.INVALIDATED, at)
    ]

    with capture_logs() as logs:
        runner.on_absorption(_absorption(at, 3400.0, Side.BUY))
        await asyncio.sleep(0)

    assert spy.seen == []
    checks = [e for e in logs if e["event"] == "episodes.emission_check"]
    assert len(checks) == 1
    assert checks[0]["conviction_met"] is True
    assert checks[0]["emit"] is False
    assert [e for e in logs if e["event"] == "episodes.ledger_failed"] == []


async def test_the_cycle_is_evaluated_at_its_newest_resolution():
    """Which stamp the flush asks about, and a mutation pass is why it has an arm.

    Marking the side with the FIRST resolution instead of the newest survived
    every arm above, because all three drive one stamp. The stamp is not
    cosmetic: freshness and decay are both measured from it, so an evaluation
    asked at the older of two resolutions ages the newer evidence backwards and
    can put the case outside its own freshness window.
    """
    ledger = BiasLedger("GCZ6", LedgerConfig(conviction_threshold=0.60))
    runner, _ = _runner(ledger=ledger, emission_enabled=lambda: False)
    early = _ts("2026-08-27T10:00:00+00:00")
    late = early + timedelta(seconds=45)

    with capture_logs() as logs:
        runner._record(
            [
                _episode_at("STOP_RUN_RECLAIM", EpisodeVerdict.PROMOTED, early),
                _episode_at("FLOW_ABSORPTION", EpisodeVerdict.PROMOTED, late),
            ]
        )

    (check,) = [e for e in logs if e["event"] == "episodes.emission_check"]
    assert check["at"] == late.isoformat()


async def test_a_caller_reaching_record_directly_still_gets_one_evaluation():
    """`_record` holds a cycle of its own, and a mutation pass is why it has an arm.

    Every caller today is a decorated handler, so removing this one changes no
    other arm - which is exactly the shape that gets deleted as redundant. It is
    the seam: `reset`, `reset_daily` and `drain` all reach `_record` past every
    tape gate, and `_record`'s own docstring records that putting the seeding
    gate here rather than at those three call sites is what makes a fourth
    lifecycle path inherit it instead of remembering it. The cycle is here for
    the same reason.
    """
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    runner, _ = _arming_runner(threshold=0.04, enabled=True)
    runner.subscribe(bus)
    at = _ts("2026-08-27T10:00:30+00:00")

    with capture_logs() as logs:
        runner._record(
            [
                _episode_at("STOP_RUN_RECLAIM", EpisodeVerdict.PROMOTED, at),
                _episode_at("BREAK_ACCEPT", EpisodeVerdict.INVALIDATED, at),
            ]
        )
        await asyncio.sleep(0)

    assert spy.seen == []
    assert len([e for e in logs if e["event"] == "episodes.emission_check"]) == 1
    assert [e for e in logs if e["event"] == "episodes.ledger_failed"] == []


async def test_both_sides_moved_in_one_cycle_are_both_evaluated():
    """Coalescing is per SIDE, and a mutation pass is why it has an arm.

    Flushing only the first pending side survived every arm above, because all
    of them move one case. The two cases are independent: a level resolving
    long and a run failing short on the same close are not one another's
    contradiction, so a flush that stops after the first drops the other side's
    changelog and its gate with no trace.
    """
    ledger = BiasLedger("GCZ6", LedgerConfig(conviction_threshold=0.60))
    runner, _ = _runner(ledger=ledger, emission_enabled=lambda: False)
    at = _ts("2026-08-27T10:00:30+00:00")

    with capture_logs() as logs:
        runner._record(
            [
                _episode_at("STOP_RUN_RECLAIM", EpisodeVerdict.PROMOTED, at),
                _episode_at("FLOW_ABSORPTION", EpisodeVerdict.PROMOTED, at, side="SHORT"),
            ]
        )

    checks = [e for e in logs if e["event"] == "episodes.emission_check"]
    assert [c["side"] for c in checks] == ["LONG", "SHORT"]
    changed = [e for e in logs if e["event"] == "episodes.ledger_changed"]
    assert len(changed) == 2


async def test_a_promoted_break_accept_is_evaluated_on_the_case_it_fades():
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    runner, _ = _arming_runner(threshold=0.04, enabled=True)
    runner.subscribe(bus)
    at = _ts("2026-08-27T10:00:30+00:00")

    with capture_logs() as logs:
        runner._record([_episode_at("BREAK_ACCEPT", EpisodeVerdict.PROMOTED, at)])
        await asyncio.sleep(0)

    checks = [e for e in logs if e["event"] == "episodes.emission_check"]
    assert [c["side"] for c in checks] == ["SHORT"]
    (armed,) = spy.seen
    assert armed.decision.side == "SHORT"
    assert [e for e in logs if e["event"] == "episodes.ledger_failed"] == []


async def test_a_promoted_break_accept_arms_the_faded_case_on_the_shipped_default():
    """The runner seam on the config production runs, which no other arm reaches.

    The ledger is built inline rather than through ``_arming_runner`` because
    that helper passes filing explicitly, so the shipped default has to reach
    the call site untouched to be what this reads.
    """
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    ledger = BiasLedger("GCZ6", LedgerConfig(conviction_threshold=0.04))
    runner, _ = _runner(ledger=ledger, emission_enabled=lambda: True)
    runner.subscribe(bus)
    at = _ts("2026-08-27T10:00:30+00:00")

    with capture_logs() as logs:
        runner._record([_episode_at("BREAK_ACCEPT", EpisodeVerdict.PROMOTED, at)])
        await asyncio.sleep(0)

    checks = [e for e in logs if e["event"] == "episodes.emission_check"]
    assert [c["side"] for c in checks] == ["SHORT"], (
        "filing_side runs whatever observe filed (runner.py:712-713), so the faded "
        f"case is still evaluated; got {[c['side'] for c in checks]!r}"
    )
    assert [a.decision.side for a in spy.seen] == ["SHORT"], (
        "a LONG promotion files its 0.10 into the SHORT case on the shipped default, "
        f"over the 0.04 threshold, so SHORT arms; armed {[a.decision.side for a in spy.seen]!r}"
    )
    assert [e for e in logs if e["event"] == "episodes.ledger_failed"] == []


async def test_an_expired_break_accept_is_evaluated_on_its_own_side():
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    runner, _ = _arming_runner(threshold=0.04, enabled=True)
    runner.subscribe(bus)
    at = _ts("2026-08-27T10:00:30+00:00")

    with capture_logs() as logs:
        runner._record([_episode_at("BREAK_ACCEPT", EpisodeVerdict.EXPIRED, at)])
        await asyncio.sleep(0)

    checks = [e for e in logs if e["event"] == "episodes.emission_check"]
    assert [c["side"] for c in checks] == ["LONG"]
    assert spy.seen == []
    assert [e for e in logs if e["event"] == "episodes.ledger_failed"] == []


def test_a_side_whose_observe_raised_is_not_evaluated():
    """The containment splits with the work, and a mutation pass is why it has
    an arm.

    Marking the side anyway survived every arm above, because the failure ones
    all assert on the row and on `ledger_failed`. An observe that raised means
    the case did NOT move, so a gate run on it scores state the episode never
    reached - and this gate arms. The failure has to cost that event its case
    and stop there.
    """
    ledger = _SpyLedger(raises=True)
    runner, writer = _runner(ledger=ledger, emission_enabled=lambda: True)

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))

    assert len(writer.calls) == 1
    assert any(e["event"] == "episodes.ledger_failed" for e in logs)
    assert [e for e in logs if e["event"] == "episodes.emission_check"] == []
    assert ledger.checked == []


# -- the gate decision reaches a table, not only a log line (EI-5b) ----------
# The shadow record every fit uses lives in a rotating docker log, which hands
# back a stale file past the current one without saying so.


class _GateHostileWriter(_SpyWriter):
    """Accepts episode rows and refuses gate rows.

    Selective rather than total, because the property under test is that a
    diagnostic write cannot cost the emission path anything. A writer that
    refused everything would fail the episode write first and prove nothing
    about which handler caught what.
    """

    def add(self, table_key: str, row: dict) -> None:
        if table_key == "ledger_gate_decisions":
            raise RuntimeError("gate row refused")
        super().add(table_key, row)


def _gate_rows(writer: _SpyWriter) -> list[dict]:
    return [row for key, row in writer.calls if key == "ledger_gate_decisions"]


def test_the_gate_decision_reaches_the_batch_writer():
    runner, writer = _runner(ledger=BiasLedger("GCZ6"), emission_enabled=lambda: False)

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))

    (row,) = _gate_rows(writer)
    (check,) = [e for e in logs if e["event"] == "episodes.emission_check"]
    assert row["instrument"] == "GCZ6"
    assert row["side"] == check["side"]
    assert row["at"].isoformat() == check["at"]


def test_the_gate_decision_is_stored_while_the_breaker_is_pulled():
    """The stored record has to be the shadow record, which means the rows that
    matter most are the ones that did not arm. A store gated on `emit` would
    hold only the numerator and could never produce a threshold."""
    runner, writer = _runner(ledger=BiasLedger("GCZ6"), emission_enabled=lambda: False)

    _feed(runner, _fixture_stream(_by_id(1714)))

    (row,) = _gate_rows(writer)
    assert row["enabled"] is False
    assert row["emit"] is False
    assert row["conviction_met"] is False


async def test_a_refused_gate_row_does_not_cost_the_arm():
    """The containment argument, and the reason it is a separate `try`. A raise
    inside `_flush_ledger`'s existing handler would skip `_arm`, so a
    diagnostic write nobody trades on would take out the live emission path.
    """
    bus = EventBus()
    spy = _ArmedSpy()
    bus.subscribe(EpisodeArmed, spy)
    ledger = BiasLedger("GCZ6", LedgerConfig(conviction_threshold=0.05))
    runner, _ = _runner(
        ledger=ledger, emission_enabled=lambda: True, writer=_GateHostileWriter()
    )
    runner.subscribe(bus)

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))
    await asyncio.sleep(0)

    (armed,) = spy.seen
    assert armed.decision.emit is True
    assert any(e["event"] == "episodes.gate_record_failed" for e in logs)


def test_a_refused_gate_row_is_not_reported_as_a_ledger_failure():
    """ED-5: the label names what failed. `episodes.ledger_failed` means the
    case did not move and the gate was not evaluated, which is a different
    incident and a much worse one."""
    runner, _ = _runner(
        ledger=BiasLedger("GCZ6"),
        emission_enabled=lambda: False,
        writer=_GateHostileWriter(),
    )

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))

    assert [e for e in logs if e["event"] == "episodes.ledger_failed"] == []
    assert len([e for e in logs if e["event"] == "episodes.emission_check"]) == 1


class _ArmHostileBus(EventBus):
    """Refuses the hand-off to delivery and nothing else.

    Selective for the reason `_GateHostileWriter` is: the runner also publishes
    every resolved episode through this method, outside `_flush_ledger`'s
    handler, so a bus that refused everything would raise on the broadcast
    first and say nothing about which of the two gate calls the row survived.
    """

    def publish_sync(self, event: object) -> None:
        if isinstance(event, EpisodeArmed):
            raise RuntimeError("delivery is down")
        super().publish_sync(event)


def test_a_failed_hand_off_to_delivery_does_not_cost_the_gate_row():
    """The reverse of `test_a_refused_gate_row_does_not_cost_the_arm`, and the
    only arm that reads the ORDER of the two calls off a single cycle. The row
    is queued first, so a delivery fault costs the emission and keeps the
    record; swapped, it costs both, and the rows it would drop are exactly the
    ones a diagnosis of that fault gets computed from.

    The `ledger_failed` line is asserted because it is what proves the refusal
    fired. Without it a bus that quietly ignored the event would pass.
    """
    ledger = BiasLedger("GCZ6", LedgerConfig(conviction_threshold=0.05))
    runner, writer = _runner(ledger=ledger, emission_enabled=lambda: True)
    runner.subscribe(_ArmHostileBus())

    with capture_logs() as logs:
        _feed(runner, _fixture_stream(_by_id(1714)))

    (row,) = _gate_rows(writer)
    assert row["emit"] is True
    assert any(e["event"] == "episodes.ledger_failed" for e in logs)


def test_the_stored_instrument_follows_the_ledger_not_the_runner():
    """The same argument `test_the_armed_instrument_...` makes, one table over,
    and a mutation pass is why it has an arm. The two agree while the roll
    rebinds both, so a row labelled from the runner reads identically until a
    rebind fails - at which point every decision after it is filed under a
    contract that was never evaluated."""
    ledger = BiasLedger("GCG7")
    runner, writer = _runner(
        instrument="GCZ6", ledger=ledger, emission_enabled=lambda: False
    )

    _feed(runner, _fixture_stream(_by_id(1714)))

    (row,) = _gate_rows(writer)
    assert row["instrument"] == "GCG7"


def test_the_stored_priors_are_the_ledger_s_own_two():
    """Not one field standing in for the other. A mutation pass showed nothing
    separated them: they are read from the same config object, they are both
    seconds, and the shipped pair differs only in value.

    What it costs is the whole point of storing them. A re-fit pooling across a
    half-life change reads the window instead, sees no change, and pools two
    generating processes as one.
    """
    ledger = BiasLedger(
        "GCZ6", LedgerConfig(decay_half_life_s=1200.0, freshness_window_s=600.0)
    )
    runner, writer = _runner(ledger=ledger, emission_enabled=lambda: False)

    _feed(runner, _fixture_stream(_by_id(1714)))

    (row,) = _gate_rows(writer)
    assert row["decay_half_life_s"] == 1200.0
    assert row["freshness_window_s"] == 600.0

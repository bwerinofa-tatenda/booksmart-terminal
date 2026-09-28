"""Tests for the signal-lifecycle additions to ``AIOrchestrator`` (Phase C):

- ``check_signal_levels`` — the first-ever ``SignalUpdated`` publisher. Crosses
  ACTIVE signals against the latest trade price and emits TARGET_HIT (with the
  correct ``target_index``) / STOP_HIT (invalidating) events, stop-first on a
  tie, idempotent via the per-target ``hit`` flag and the status flip.
- ``rehydrate_active_signals`` — re-seeds ``_active_signals`` (keyed by the
  human-readable signal code) from persisted ACTIVE rows so the lifecycle
  survives container restarts.

The orchestrator construction mirrors ``tests/ai/test_orchestrator_attempts.py``;
``SignalUpdated`` events are captured via a real ``EventBus`` subscriber.
``check_signal_levels`` is sync but publishes through ``publish_sync`` (which
schedules ``publish`` onto the running loop), so the helpers run it inside an
async test and drain the loop with ``asyncio.sleep(0)``.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.core.types import SignalUpdated
from booksmart.signals.construction import locked_construction_params
from booksmart.signals.path_metrics import SignalPathSampler

# Stubs (no AI round-trip is exercised here)


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:  # pragma: no cover — unused
        return {"instrument": instrument}


class _StubPromptBuilder:
    def build_signal_prompt(self, *a, **k):  # pragma: no cover — unused
        return "system", "user"


class _StubProvider:
    name = "deepseek"

    def is_available(self) -> bool:
        return True

    async def generate(self, *a, **k) -> AIResponse:  # pragma: no cover — unused
        return AIResponse(text="", provider=self.name, model="m", total_tokens=0, latency_ms=0.0)


def _make_orchestrator(**kwargs) -> tuple[AIOrchestrator, list[SignalUpdated]]:
    """Build an orchestrator wired to a real EventBus and return the captured
    SignalUpdated list (populated by a subscriber)."""
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _StubProvider())
    bus = EventBus()
    captured: list[SignalUpdated] = []
    bus.subscribe(SignalUpdated, captured.append)
    orch = AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=bus,
        **kwargs,
    )
    return orch, captured


async def _drain() -> None:
    """Let any tasks scheduled by ``publish_sync`` run to completion."""
    for _ in range(5):
        await asyncio.sleep(0)


# Human-readable signal code used as the default lifecycle key in these tests.
_CODE = "050626NY1"


def _long_signal(**over) -> dict:
    sig = {
        "id": _CODE,
        "instrument": "GCM6",
        "signal_type": "LONG",
        "status": "ACTIVE",
        "entry_price": 4450.00,
        "stop_loss": 4447.00,
        "targets": [
            {"label": "T1", "price": 4453.00, "hit": False},
            {"label": "T2", "price": 4456.00, "hit": False},
        ],
    }
    sig.update(over)
    return sig


def _short_signal(**over) -> dict:
    sig = {
        "id": _CODE,
        "instrument": "GCM6",
        "signal_type": "SHORT",
        "status": "ACTIVE",
        "entry_price": 4450.00,
        "stop_loss": 4453.00,
        "targets": [
            {"label": "T1", "price": 4447.00, "hit": False},
            {"label": "T2", "price": 4444.00, "hit": False},
        ],
    }
    sig.update(over)
    return sig


# check_signal_levels — TARGET_HIT (LONG)


async def test_long_target_hit_publishes_with_index_and_sets_hit():
    orch, captured = _make_orchestrator()
    sig = _long_signal()
    orch._active_signals[sig["id"]] = sig

    # Price reaches T1 (4453.00) but not T2 (4456.00).
    await orch.check_signal_levels("GCM6", 4453.00)
    await _drain()

    assert len(captured) == 1
    evt = captured[0]
    assert evt.update_type == "TARGET_HIT"
    assert evt.signal_id == _CODE
    assert evt.target_index == 0
    # The event is self-identifying for the Telegram thread.
    assert evt.instrument == "GCM6"
    assert evt.signal_type == "LONG"
    assert sig["targets"][0]["hit"] is True
    assert sig["targets"][1]["hit"] is False
    # Signal stays ACTIVE — no stop hit.
    assert sig["status"] == "ACTIVE"


async def test_long_duplicate_tick_does_not_republish_hit_target():
    orch, captured = _make_orchestrator()
    sig = _long_signal()
    orch._active_signals[sig["id"]] = sig

    await orch.check_signal_levels("GCM6", 4453.50)
    await _drain()
    assert len(captured) == 1

    # Same (or higher) price again — T1 already hit, must not re-publish.
    await orch.check_signal_levels("GCM6", 4453.50)
    await orch.check_signal_levels("GCM6", 4454.00)
    await _drain()
    assert len(captured) == 1


async def test_long_one_tick_crossing_two_targets_publishes_both_in_order():
    orch, captured = _make_orchestrator()
    sig = _long_signal()
    orch._active_signals[sig["id"]] = sig

    # A single print at 4457.00 clears both T1 (4453) and T2 (4456).
    await orch.check_signal_levels("GCM6", 4457.00)
    await _drain()

    assert len(captured) == 2
    assert [e.update_type for e in captured] == ["TARGET_HIT", "TARGET_HIT"]
    assert [e.target_index for e in captured] == [0, 1]
    assert all(t["hit"] is True for t in sig["targets"])


# check_signal_levels — STOP_HIT (LONG)


async def test_long_stop_hit_invalidates_and_stops_target_checks():
    orch, captured = _make_orchestrator()
    # Construct a (pathological) signal where the same tick would satisfy BOTH
    # the stop and a target: stop 4453.00, T1 4453.00. Stop must win — one
    # STOP_HIT, no TARGET_HIT, status flips to INVALIDATED.
    sig = _long_signal(
        stop_loss=4453.00,
        targets=[{"label": "T1", "price": 4453.00, "hit": False}],
    )
    orch._active_signals[sig["id"]] = sig

    await orch.check_signal_levels("GCM6", 4453.00)
    await _drain()

    assert len(captured) == 1
    assert captured[0].update_type == "STOP_HIT"
    assert captured[0].signal_id == _CODE
    assert captured[0].target_index is None
    assert captured[0].instrument == "GCM6"
    assert captured[0].signal_type == "LONG"
    assert sig["status"] == "INVALIDATED"
    assert sig["targets"][0]["hit"] is False


async def test_long_invalidated_signal_no_longer_checked():
    orch, captured = _make_orchestrator()
    sig = _long_signal()
    orch._active_signals[sig["id"]] = sig

    # First: stop hit (price below stop 4447.00).
    await orch.check_signal_levels("GCM6", 4446.00)
    await _drain()
    assert len(captured) == 1
    assert captured[0].update_type == "STOP_HIT"

    # Now price rallies above both targets — but the signal is INVALIDATED, so
    # nothing further publishes.
    await orch.check_signal_levels("GCM6", 4460.00)
    await _drain()
    assert len(captured) == 1


# check_signal_levels — SHORT mirror


async def test_short_target_hit_mirrors_long():
    orch, captured = _make_orchestrator()
    sig = _short_signal()
    orch._active_signals[sig["id"]] = sig

    # SHORT target below price: 4447.00 reached when price drops to it.
    await orch.check_signal_levels("GCM6", 4447.00)
    await _drain()

    assert len(captured) == 1
    assert captured[0].update_type == "TARGET_HIT"
    assert captured[0].target_index == 0
    assert captured[0].instrument == "GCM6"
    assert captured[0].signal_type == "SHORT"
    assert sig["targets"][0]["hit"] is True
    assert sig["status"] == "ACTIVE"


async def test_short_stop_hit_mirrors_long():
    orch, captured = _make_orchestrator()
    sig = _short_signal()
    orch._active_signals[sig["id"]] = sig

    # SHORT stop ABOVE entry: 4453.00. Price rising to it invalidates.
    await orch.check_signal_levels("GCM6", 4453.50)
    await _drain()

    assert len(captured) == 1
    assert captured[0].update_type == "STOP_HIT"
    assert captured[0].instrument == "GCM6"
    assert captured[0].signal_type == "SHORT"
    assert sig["status"] == "INVALIDATED"


async def test_short_one_tick_crossing_two_targets_publishes_both():
    orch, captured = _make_orchestrator()
    sig = _short_signal()
    orch._active_signals[sig["id"]] = sig

    # A drop to 4443.00 clears T1 (4447) and T2 (4444).
    await orch.check_signal_levels("GCM6", 4443.00)
    await _drain()

    assert [e.target_index for e in captured] == [0, 1]
    assert all(t["hit"] is True for t in sig["targets"])


# check_signal_levels — skip / isolation paths


async def test_signal_without_targets_or_stop_skipped_silently():
    orch, captured = _make_orchestrator()
    sig = _long_signal(stop_loss=None, targets=[])
    orch._active_signals[sig["id"]] = sig

    await orch.check_signal_levels("GCM6", 4460.00)
    await _drain()
    assert captured == []
    assert sig["status"] == "ACTIVE"


async def test_non_active_signal_ignored():
    orch, captured = _make_orchestrator()
    sig = _long_signal(status="INVALIDATED")
    orch._active_signals[sig["id"]] = sig

    await orch.check_signal_levels("GCM6", 4460.00)
    await _drain()
    assert captured == []


async def test_other_instrument_ignored():
    orch, captured = _make_orchestrator()
    sig = _long_signal(instrument="ESZ5")
    orch._active_signals[sig["id"]] = sig

    # Trade on a different instrument must not touch this signal.
    await orch.check_signal_levels("GCM6", 4460.00)
    await _drain()
    assert captured == []
    assert all(t["hit"] is False for t in sig["targets"])


async def test_no_signal_type_payload_skipped():
    orch, captured = _make_orchestrator()
    # A defensively-malformed entry with no usable signal_type.
    orch._active_signals["050626NY7"] = {
        "id": "050626NY7",
        "instrument": "GCM6",
        "status": "ACTIVE",
    }

    await orch.check_signal_levels("GCM6", 4460.00)
    await _drain()
    assert captured == []


# rehydrate_active_signals — restore from persisted SQLite


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


async def test_rehydrate_restores_active_signals(_init_bd):
    from booksmart.signals import repository

    # Persist two ACTIVE signals (signal codes carried in the payload — the
    # human-readable ids the publisher used, NOT the DB row ids).
    await repository.save_signal(
        {
            "id": "050626NY3",
            "instrument": "GCM6",
            "signal_type": "LONG",
            "status": "ACTIVE",
            "stop_loss": 4447.00,
            "targets": [
                {"label": "T1", "price": 4453.00, "hit": True},
                {"label": "T2", "price": 4456.00, "hit": False},
            ],
        }
    )
    await repository.save_signal(
        {
            "id": "050626NY5",
            "instrument": "GCM6",
            "signal_type": "SHORT",
            "status": "ACTIVE",
            "stop_loss": 4453.00,
            "targets": [{"label": "T1", "price": 4447.00, "hit": False}],
        }
    )

    orch, _ = _make_orchestrator()
    count = await orch.rehydrate_active_signals()

    assert count == 2
    assert set(orch._active_signals.keys()) == {"050626NY3", "050626NY5"}
    # hit flag restored verbatim so an already-hit target does not re-fire.
    assert orch._active_signals["050626NY3"]["targets"][0]["hit"] is True
    assert orch._active_signals["050626NY3"]["targets"][1]["hit"] is False

    # A subsequent crossing on the restored SHORT fires correctly off the
    # rehydrated state.
    _, captured = _make_orchestrator()
    orch.event_bus.subscribe(SignalUpdated, captured.append)
    await orch.check_signal_levels("GCM6", 4447.00)
    await _drain()
    hit = [
        e for e in captured if e.signal_id == "050626NY5" and e.update_type == "TARGET_HIT"
    ]
    assert len(hit) == 1


async def test_rehydrate_excludes_non_active_and_old(_init_bd):
    from datetime import datetime, timedelta, timezone

    from sqlalchemy import select

    from booksmart.signals.repository import SignalModel, save_signal

    # ACTIVE + recent -> restored.
    await save_signal(
        {"id": "050626NY1", "instrument": "GCM6", "signal_type": "LONG", "status": "ACTIVE",
         "stop_loss": 4447.0, "targets": []}
    )
    # INVALIDATED -> excluded by status filter.
    await save_signal(
        {"id": "050626NY2", "instrument": "GCM6", "signal_type": "LONG", "status": "INVALIDATED",
         "stop_loss": 4447.0, "targets": []}
    )
    # ACTIVE but >24h old -> excluded by age filter. Back-date generated_at.
    await save_signal(
        {"id": "050626NY3", "instrument": "GCM6", "signal_type": "LONG", "status": "ACTIVE",
         "stop_loss": 4447.0, "targets": []}
    )
    async with _init_bd.get_bd_session() as db:
        old = (
            await db.execute(
                select(SignalModel).where(SignalModel.signal_code == "050626NY3")
            )
        ).scalars().first()
        old.generated_at = datetime.now(timezone.utc) - timedelta(hours=48)

    orch, _ = _make_orchestrator()
    count = await orch.rehydrate_active_signals()

    assert count == 1
    assert set(orch._active_signals.keys()) == {"050626NY1"}


async def test_rehydrate_empty_table_returns_zero(_init_bd):
    orch, _ = _make_orchestrator()
    count = await orch.rehydrate_active_signals()
    assert count == 0
    assert orch._active_signals == {}


async def test_rehydrate_restores_cooldown_from_latest_persisted_signal(_init_bd):
    from datetime import datetime, timezone

    from booksmart.signals import repository

    await repository.save_signal(
        {
            "id": "050626NY7",
            "instrument": "GCM6",
            "signal_type": "LONG",
            "confidence": "MEDIUM",
            "status": "INVALIDATED",
            "targets": [],
        }
    )
    orch, _ = _make_orchestrator(signal_dedup_window_minutes=10)

    assert await orch.rehydrate_active_signals() == 0
    assert orch._should_suppress_directional_signal(
        {
            "instrument": "GCM6",
            "signal_type": "LONG",
            "confidence": "MEDIUM",
        },
        datetime.now(timezone.utc),
    )


async def test_rehydrate_store_unavailable_returns_zero_without_raising():
    # booksmart_data not initialised -> load degrades to [], loader swallows it,
    # rehydrate returns 0 without raising.
    from booksmart.core.booksmart_data import close_booksmart_data

    await close_booksmart_data()

    orch, _ = _make_orchestrator()
    count = await orch.rehydrate_active_signals()
    assert count == 0
    assert orch._active_signals == {}


async def test_stop_hit_persists_invalidation_so_restart_does_not_reactivate(_init_bd):
    """Runtime STOP_HIT must be written back to persistence: after a restart the
    rehydrated payload is INVALIDATED, not the stale emit-time ACTIVE snapshot
    (otherwise a stopped-out signal resumes crossing levels)."""
    from booksmart.signals import repository

    # Emit-time snapshot: ACTIVE, targets unhit (this is what save_signal stores).
    await repository.save_signal(_long_signal(id="050626NY11"))

    orch, _ = _make_orchestrator()
    await orch.rehydrate_active_signals()
    assert orch._active_signals["050626NY11"]["status"] == "ACTIVE"

    # Stop crossed -> INVALIDATED in memory AND persisted back.
    await orch.check_signal_levels("GCM6", 4446.00)
    await _drain()
    assert orch._active_signals["050626NY11"]["status"] == "INVALIDATED"

    # A fresh orchestrator (simulating a restart) must NOT reload it as ACTIVE.
    orch2, captured2 = _make_orchestrator()
    count = await orch2.rehydrate_active_signals()
    assert count == 0
    assert "050626NY11" not in orch2._active_signals

    # And a later rally past the targets publishes nothing (it is gone).
    await orch2.check_signal_levels("GCM6", 4460.00)
    await _drain()
    assert captured2 == []


async def test_target_hit_persists_hit_flag_so_restart_does_not_refire(_init_bd):
    """Runtime TARGET_HIT must persist the hit flag: after a restart the
    already-hit target does not re-publish TARGET_HIT."""
    from booksmart.signals import repository

    await repository.save_signal(_long_signal(id="050626NY12"))

    orch, _ = _make_orchestrator()
    await orch.rehydrate_active_signals()

    # Hit T1 only -> persisted with hit=True.
    await orch.check_signal_levels("GCM6", 4453.00)
    await _drain()
    assert orch._active_signals["050626NY12"]["targets"][0]["hit"] is True

    # Restart: rehydrate from persistence. T1 must come back hit=True.
    orch2, captured2 = _make_orchestrator()
    await orch2.rehydrate_active_signals()
    assert orch2._active_signals["050626NY12"]["targets"][0]["hit"] is True

    # A tick at T1 again must NOT re-fire T1; only T2 (still unhit) can fire.
    await orch2.check_signal_levels("GCM6", 4453.50)
    await _drain()
    assert captured2 == []  # T1 already hit, T2 (4456) not reached

    await orch2.check_signal_levels("GCM6", 4456.00)
    await _drain()
    hits = [e for e in captured2 if e.update_type == "TARGET_HIT"]
    assert [e.target_index for e in hits] == [1]  # only T2


async def test_rehydrate_skips_payload_without_str_id(_init_bd):
    from booksmart.signals.repository import save_signal

    # Payload with a non-string id cannot be keyed/de-duped -> skipped.
    await save_signal(
        {"id": 42, "instrument": "GCM6", "signal_type": "LONG",
         "status": "ACTIVE", "stop_loss": 4447.0, "targets": []}
    )
    await save_signal(
        {"id": "050626NY9", "instrument": "GCM6", "signal_type": "LONG",
         "status": "ACTIVE", "stop_loss": 4447.0, "targets": []}
    )

    orch, _ = _make_orchestrator()
    count = await orch.rehydrate_active_signals()

    assert count == 1
    assert set(orch._active_signals.keys()) == {"050626NY9"}


# check_signal_levels: the terminal status on a completed ladder


async def test_a_fully_hit_ladder_closes_in_the_same_pass():
    """A print clearing every rung closes the signal in that same pass."""
    orch, captured = _make_orchestrator()
    sig = _long_signal()
    orch._active_signals[sig["id"]] = sig

    # 4456.00 clears T1 (4453) and T2 (4456), so no rung is left unhit.
    await orch.check_signal_levels("GCM6", 4456.00)
    await _drain()

    assert [e.update_type for e in captured] == ["TARGET_HIT", "TARGET_HIT"]
    assert [e.target_index for e in captured] == [0, 1]
    assert sig["status"] == "CLOSED"


async def test_a_closed_signal_does_not_publish_a_later_stop_hit():
    """The defect itself, at the seam the trader observes: a trade that took
    its last target must never report a stop afterwards."""
    orch, captured = _make_orchestrator()
    sig = _long_signal()
    orch._active_signals[sig["id"]] = sig

    await orch.check_signal_levels("GCM6", 4456.00)
    await _drain()
    captured.clear()

    # Far through the stop (4447.00), long after the ladder completed.
    await orch.check_signal_levels("GCM6", 4400.00)
    await _drain()

    assert captured == []
    assert sig["status"] == "CLOSED"


async def test_a_closed_signal_is_not_rehydrated(_init_bd):
    """The close is persisted, so a restart does not resume a finished trade."""
    from booksmart.signals import repository

    await repository.save_signal(_long_signal(id="050626NY13"))

    orch, _ = _make_orchestrator()
    await orch.rehydrate_active_signals()
    await orch.check_signal_levels("GCM6", 4456.00)
    await _drain()

    orch2, captured2 = _make_orchestrator()
    assert await orch2.rehydrate_active_signals() == 0

    await orch2.check_signal_levels("GCM6", 4400.00)
    await _drain()
    assert captured2 == []


async def test_a_rehydrated_complete_ladder_is_closed_and_persisted(_init_bd):
    """The existing dangling population: an ACTIVE payload whose ladder is
    already complete is closed on the first tick that reaches it, with no
    target flipping and nothing published."""
    from booksmart.signals import repository

    done = _long_signal(id="050626NY14")
    for target in done["targets"]:
        target["hit"] = True
    await repository.save_signal(done)

    orch, captured = _make_orchestrator()
    await orch.rehydrate_active_signals()

    # Above the stop (4447.00) and no rung left to reach, so nothing mutates.
    await orch.check_signal_levels("GCM6", 4451.00)
    await _drain()
    assert captured == []

    orch2, _ = _make_orchestrator()
    assert await orch2.rehydrate_active_signals() == 0


async def test_a_rehydrated_complete_ladder_never_stops_out(_init_bd):
    """The same dangling population under a print BEYOND the stop.

    The arm above picks a safe price, so it never sees the branch that runs
    first: the stop is evaluated ahead of the ladder-closure check, and a row
    the old code persisted ACTIVE with every rung already hit therefore
    published STOP_HIT and persisted INVALIDATED on its first tick through the
    stop. The trader reads that as a trade stopping out after it had made its
    full ladder. Closing at the rehydration boundary is what forecloses it, so
    the row is not counted as restored either.
    """
    from booksmart.signals import repository

    done = _long_signal(id="050626NY15")
    for target in done["targets"]:
        target["hit"] = True
    await repository.save_signal(done)

    orch, captured = _make_orchestrator()
    restored = await orch.rehydrate_active_signals()

    # Far through the stop (4447.00), on a ladder with no rung left to reach.
    await orch.check_signal_levels("GCM6", 4400.00)
    await _drain()

    assert captured == [], f"published {[e.update_type for e in captured]} on 050626NY15"
    row = await repository.get_signal_by_code("050626NY15")
    assert row is not None
    assert row["payload"]["status"] == "CLOSED"
    # A row closed at the boundary is not an active one, so it is not counted.
    assert restored == 0


async def test_a_malformed_rung_costs_the_rung_and_not_the_signal(_init_bd):
    """The ladder predicate's non-dict guard, pinned where something reaches it.

    Both council legs found that guard unreachable from ``check_signal_levels``,
    which raises one line earlier on ``target.get("hit")``, so dropping it
    survived the whole suite. Rehydration reaches it, and there the guard is
    load-bearing: without it a single malformed rung raises inside the
    per-payload ``except`` and a live signal is lost on the restart that was
    meant to restore it.
    """
    from booksmart.signals import repository

    malformed = _long_signal(id="050626NY16")
    malformed["targets"] = [None, {"label": "T2", "price": 4456.00, "hit": False}]
    await repository.save_signal(malformed)

    orch, _ = _make_orchestrator()

    assert await orch.rehydrate_active_signals() == 1


# check_signal_levels: a level crossed inside one exchange second (D573)

_T = datetime(2026, 9, 14, 18, 0, 27, 100_000, tzinfo=timezone.utc)


def _at(seconds: float) -> datetime:
    return _T + timedelta(seconds=seconds)


async def test_long_stop_crossed_inside_a_second_publishes_stop_hit():
    orch, captured = _make_orchestrator()
    sig = _long_signal()
    orch._active_signals[sig["id"]] = sig

    await orch.check_signal_levels("GCM6", 4450.50, _at(0.0))
    await orch.check_signal_levels("GCM6", 4446.90, _at(0.5))
    await _drain()

    published = [e.update_type for e in captured]
    assert published == ["STOP_HIT"], (
        f"LONG stop 4447.00, second print of the second at 4446.90: published {published}"
    )
    assert sig["status"] == "INVALIDATED"


async def test_short_stop_crossed_inside_a_second_publishes_stop_hit():
    orch, captured = _make_orchestrator()
    sig = _short_signal()
    orch._active_signals[sig["id"]] = sig

    await orch.check_signal_levels("GCM6", 4449.50, _at(0.0))
    await orch.check_signal_levels("GCM6", 4453.10, _at(0.5))
    await _drain()

    published = [e.update_type for e in captured]
    assert published == ["STOP_HIT"], (
        f"SHORT stop 4453.00, second print of the second at 4453.10: published {published}"
    )
    assert sig["status"] == "INVALIDATED"


async def test_long_target_touched_inside_a_second_publishes_target_hit():
    orch, captured = _make_orchestrator()
    sig = _long_signal()
    orch._active_signals[sig["id"]] = sig

    await orch.check_signal_levels("GCM6", 4450.50, _at(0.0))
    await orch.check_signal_levels("GCM6", 4453.00, _at(0.5))
    await _drain()

    hits = [(e.update_type, e.target_index) for e in captured]
    assert hits == [("TARGET_HIT", 0)], (
        f"LONG T1 4453.00, second print of the second at 4453.00: published {hits}"
    )


async def test_short_target_touched_inside_a_second_publishes_target_hit():
    orch, captured = _make_orchestrator()
    sig = _short_signal()
    orch._active_signals[sig["id"]] = sig

    await orch.check_signal_levels("GCM6", 4449.50, _at(0.0))
    await orch.check_signal_levels("GCM6", 4447.00, _at(0.5))
    await _drain()

    hits = [(e.update_type, e.target_index) for e in captured]
    assert hits == [("TARGET_HIT", 0)], (
        f"SHORT T1 4447.00, second print of the second at 4447.00: published {hits}"
    )


async def test_path_sampler_takes_only_the_first_print_of_each_second():
    params = locked_construction_params("GC")
    orch, captured = _make_orchestrator(
        archetype_construction_mode="shadow", construction_params=params
    )
    sig = _long_signal()
    sig["placement_path"] = SignalPathSampler(params.tick).initialize(
        signal_type="LONG",
        entry_price=4450.00,
        entry_zone_low=4449.00,
        entry_zone_high=4451.00,
        emission_price=4450.00,
        emitted_at=_at(-1.0),
        stop=4447.00,
        targets=[4453.00, 4456.00],
    )
    orch._active_signals[sig["id"]] = sig

    prints = (
        (0.0, 4450.50), (0.2, 4451.50), (0.4, 4448.00), (0.6, 4450.00),
        (1.0, 4450.20), (61.0, 4450.30),
    )
    for seconds, price in prints:
        await orch.check_signal_levels("GCM6", price, _at(seconds))
    await _drain()

    assert captured == [], f"no print here crosses a level: published {captured}"
    path = sig["placement_path"]
    taken = (path["sample_count"], path["min_price"], path["max_price"], path["last_sample_price"])
    assert taken == (3, 4450.20, 4450.50, 4450.30), (
        f"first print of each exchange second (0.0 s, 1.0 s, 61.0 s): "
        f"(count, min, max, last) was {taken}"
    )
    last_at = datetime.fromisoformat(path["last_sample_at"])
    assert last_at == _at(61.0), f"last sample stamped {last_at}, not the 61.0 s print's time"


# check_signal_levels: the path reaches its own terminal after production acts off-grid (D573 F1)


def _long_with_path(zone_low: float, zone_high: float):
    params = locked_construction_params("GC")
    orch, captured = _make_orchestrator(
        archetype_construction_mode="shadow", construction_params=params
    )
    sig = _long_signal()
    sig["placement_path"] = SignalPathSampler(params.tick).initialize(
        signal_type="LONG",
        entry_price=4450.00,
        entry_zone_low=zone_low,
        entry_zone_high=zone_high,
        emission_price=4450.00,
        emitted_at=_at(-1.0),
        stop=4447.00,
        targets=[4453.00, 4456.00],
    )
    orch._active_signals[sig["id"]] = sig
    return orch, captured, sig


async def _feed(orch, prints) -> None:
    for seconds, price in prints:
        await orch.check_signal_levels("GCM6", price, _at(seconds))
    await _drain()


async def test_path_terminalises_with_production_on_a_grid_stop():
    orch, captured, sig = _long_with_path(4449.00, 4451.00)

    await _feed(orch, ((0.0, 4450.50), (1.0, 4446.90)))

    published = [e.update_type for e in captured]
    assert published == ["STOP_HIT"], f"LONG stop 4447.00, grid print 4446.90: published {published}"
    path = sig["placement_path"]
    got = (path["state"], path["terminal_reason"])
    assert got == ("TERMINAL", "STOP_HIT"), (
        f"production and the path share the 1.0 s grid print: (state, reason) was {got}"
    )


async def test_path_reaches_its_stop_after_production_stops_off_grid():
    orch, captured, sig = _long_with_path(4449.00, 4451.00)

    await _feed(orch, (
        (0.0, 4450.50), (1.0, 4449.00), (1.4, 4446.90), (1.7, 4445.00),
        (2.0, 4446.50), (3.0, 4448.00),
    ))

    published = [e.update_type for e in captured]
    assert published == ["STOP_HIT"], f"LONG stop 4447.00 crossed at 1.4 s: published {published}"
    path = sig["placement_path"]
    got = (path["state"], path["terminal_reason"], path["sample_count"], path["min_price"])
    assert got == ("TERMINAL", "STOP_HIT", 3, 4446.50), (
        "production stopped on the off-grid 1.4 s print; the path should stop on the 2.0 s "
        f"grid print at 4446.50: (state, reason, samples, min) was {got}"
    )
    terminal_at = datetime.fromisoformat(path["terminal_at"])
    assert terminal_at == _at(2.0), f"path terminal stamped {terminal_at}, not the 2.0 s print's"


async def test_pending_path_reaches_its_stop_after_production_stops_off_grid():
    orch, captured, sig = _long_with_path(4451.50, 4452.50)

    await _feed(orch, (
        (0.0, 4450.00), (1.0, 4449.00), (1.3, 4446.80), (2.0, 4446.60), (3.0, 4448.00),
    ))

    published = [e.update_type for e in captured]
    assert published == ["STOP_HIT"], f"LONG stop 4447.00 crossed at 1.3 s: published {published}"
    path = sig["placement_path"]
    got = (path["state"], path["terminal_reason"], path["sample_count"])
    assert got == ("TERMINAL", "STOP_HIT", 3), (
        "zone 4451.50 to 4452.50 never touched, production stopped on the off-grid 1.3 s "
        f"print; the pending path should stop on the 2.0 s grid print: "
        f"(state, reason, samples) was {got}"
    )


async def test_path_completes_its_ladder_after_production_closes_off_grid():
    orch, captured, sig = _long_with_path(4449.00, 4451.00)

    await _feed(orch, (
        (0.0, 4450.50), (1.0, 4453.20), (2.0, 4455.00), (2.6, 4456.10), (3.0, 4457.00),
    ))

    hits = [(e.update_type, e.target_index) for e in captured]
    assert hits == [("TARGET_HIT", 0), ("TARGET_HIT", 1)], f"T1 then T2: published {hits}"
    path = sig["placement_path"]
    got = (path["state"], path["terminal_reason"], path["sample_count"], path["max_price"])
    assert got == ("TERMINAL", "TARGET_LADDER_COMPLETE", 4, 4457.00), (
        "production closed on the off-grid 2.6 s print; the path should complete its ladder "
        f"on the 3.0 s grid print at 4457.00: (state, reason, samples, max) was {got}"
    )

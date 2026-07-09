"""Integration tests for the off-cycle signal-loop wake (Phase C, spec 2.5/C3).

A confirmed Tier-A level reaction wakes the signal loop so it re-attempts a
generation immediately instead of waiting out the in-killzone 60s sleep. The
safety-critical property is that the wake only *interrupts the sleep* — the loop
top still re-evaluates :class:`SignalLoopPolicy`, so a wake that arrives outside
a killzone does NOT generate a signal (killzone gating stays intact).

These tests exercise the real collaborators the runtime wires together
(``WakeGate``, ``SignalLoopPolicy``, an ``asyncio.Event`` wake, and the
``on_level_reaction`` WakeGate glue from ``main.py``) against a minimal loop body
that mirrors ``main.py``'s structure: re-evaluate policy at the top, skip-sleep
when not generating, interruptible wait otherwise. The AI round-trip is replaced
by a counter so "did it generate" is observable without a provider.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

from booksmart.core.types import LevelReactionEvent, SignalHorizon
from booksmart.indicators.liquidity.level_reaction import (
    S1_CONFIRMED,
    S5_WATCH,
    TEST,
    WakeGate,
)
from booksmart.signals.policy import SignalLoopPolicy

KZ = {"name": "LON1"}


def _event(scenario: str | None, tier: str, state: str = "") -> LevelReactionEvent:
    return LevelReactionEvent(
        instrument="GCM6",
        timestamp=datetime.now(timezone.utc),
        price=4450.0,
        role="support",
        state=state or (scenario or TEST),
        previous_state="REVERSAL_WATCH",
        tier=tier,
        scenario=scenario,
        confidence=0.8,
        signal_horizon=SignalHorizon.SESSION,
    )


class _Harness:
    """A minimal stand-in for the main.py signal loop + on_level_reaction glue.

    ``current_killzone`` controls what the policy sees at the loop top.
    ``run_one_iteration`` runs exactly one pass of the loop body and reports
    whether it would have generated (``generated``), mirroring the real loop:
    evaluate policy -> if not should_generate, plain skip-sleep + continue;
    else "generate" (counter) then interruptible wait on the wake.
    """

    def __init__(self) -> None:
        self.policy = SignalLoopPolicy()
        self.wake = asyncio.Event()
        self.gate = WakeGate(debounce_s=30.0)
        self.current_killzone: dict | None = KZ
        self.generations = 0

    async def on_level_reaction(self, event: LevelReactionEvent, now_mono: float) -> None:
        # Mirrors main.py on_level_reaction WakeGate glue (terminal-scenario path).
        if event.scenario is None:
            return
        if self.gate.should_wake(event, now_mono):
            self.wake.set()

    async def run_one_iteration(self) -> bool:
        """One loop pass; returns True iff it generated this pass."""
        now = datetime.now(timezone.utc)
        decision = self.policy.evaluate(self.current_killzone, now)
        if not decision.should_generate:
            # Policy-skip sleep stays a plain sleep in main.py (NOT the wake) —
            # the wake only replaces the in-killzone sleeps. Model it as a no-op
            # so the wake cannot smuggle a generation past the gate.
            return False
        self.generations += 1
        # In-killzone interruptible wait (the wake replaces the 60s sleep).
        try:
            await asyncio.wait_for(self.wake.wait(), timeout=0.01)
        except asyncio.TimeoutError:
            pass
        finally:
            self.wake.clear()
        return True


# ---------------------------------------------------------------------------
# WakeGate glue: which events set the wake


async def test_tier_a_confirmation_sets_wake():
    h = _Harness()
    assert not h.wake.is_set()
    await h.on_level_reaction(_event(S1_CONFIRMED, "A"), now_mono=100.0)
    assert h.wake.is_set()


async def test_tier_b_confirmation_does_not_set_wake():
    h = _Harness()
    await h.on_level_reaction(_event(S1_CONFIRMED, "B"), now_mono=100.0)
    assert not h.wake.is_set()


async def test_non_terminal_event_does_not_set_wake():
    h = _Harness()
    # No scenario (a TEST transition) -> on_level_reaction returns early.
    await h.on_level_reaction(_event(None, "A", state=TEST), now_mono=100.0)
    assert not h.wake.is_set()


async def test_non_wake_scenario_does_not_set_wake():
    h = _Harness()
    # S5_WATCH is terminal/persisted but NOT a wake scenario (only S1/S2/S3).
    await h.on_level_reaction(_event(S5_WATCH, "A"), now_mono=100.0)
    assert not h.wake.is_set()


# ---------------------------------------------------------------------------
# Debounce: a second confirmation inside the window does not re-wake


async def test_debounce_suppresses_second_wake():
    h = _Harness()
    await h.on_level_reaction(_event(S1_CONFIRMED, "A"), now_mono=100.0)
    assert h.wake.is_set()
    h.wake.clear()

    # Within debounce (30s): the gate suppresses, wake stays clear.
    await h.on_level_reaction(_event(S1_CONFIRMED, "A"), now_mono=110.0)
    assert not h.wake.is_set()

    # Past debounce: the gate allows the wake again.
    await h.on_level_reaction(_event(S1_CONFIRMED, "A"), now_mono=200.0)
    assert h.wake.is_set()


# ---------------------------------------------------------------------------
# Policy intact: an off-killzone wake re-evaluates and does NOT generate


async def test_off_killzone_wake_does_not_generate():
    h = _Harness()
    h.current_killzone = None  # outside any killzone

    # A confirmed Tier-A reaction sets the wake even outside a killzone...
    await h.on_level_reaction(_event(S1_CONFIRMED, "A"), now_mono=100.0)
    assert h.wake.is_set()

    # ...but the loop top re-evaluates policy: outside killzone -> no generation.
    generated = await h.run_one_iteration()
    assert generated is False
    assert h.generations == 0
    # The wake was not consumed by a generation; it is still set (the plain
    # policy-skip path never touches it), proving the wake cannot bypass gating.
    assert h.wake.is_set()


async def test_in_killzone_wake_generates_then_clears():
    h = _Harness()
    h.current_killzone = KZ  # inside a killzone

    await h.on_level_reaction(_event(S1_CONFIRMED, "A"), now_mono=100.0)
    assert h.wake.is_set()

    generated = await h.run_one_iteration()
    assert generated is True
    assert h.generations == 1
    # The interruptible wait consumed and cleared the wake.
    assert not h.wake.is_set()

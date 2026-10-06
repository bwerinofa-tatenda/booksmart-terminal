"""The bridge that carries a stored specialist cycle from its own bus to the main bus."""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.core.event_bus import EventBus
from booksmart.core.types import SignalGenerated, SpecialistCycleStored
from booksmart.main import _forward_specialist_cycle_events

AT = datetime(2026, 10, 2, 14, 30, tzinfo=timezone.utc)


def _buses() -> tuple[EventBus, EventBus]:
    specialist_bus, main_bus = EventBus(), EventBus()
    _forward_specialist_cycle_events(specialist_bus, main_bus)
    return specialist_bus, main_bus


async def test_a_stored_cycle_on_the_specialist_bus_reaches_the_main_bus() -> None:
    specialist_bus, main_bus = _buses()
    received: list = []
    main_bus.subscribe(SpecialistCycleStored, received.append)
    event = SpecialistCycleStored(cycle_id="c-1", cycle_mode="half_hour", timestamp=AT)

    await specialist_bus.publish(event)

    assert len(received) == 1, f"the main bus got {len(received)} cycle event(s)"
    assert received[0] is event


async def test_a_signal_event_does_not_cross_from_the_specialist_bus() -> None:
    specialist_bus, main_bus = _buses()
    received: list = []
    main_bus.subscribe(SignalGenerated, received.append)

    await specialist_bus.publish(
        SignalGenerated(signal_id="sig-1", instrument="GCM6", signal_type="LONG", timestamp=AT)
    )

    assert received == [], f"{len(received)} signal event(s) crossed to the main bus"

"""Persistence guards for absorption/sweep events.

Two concerns:

1. Field drift — every dataclass field on ``AbsorptionEvent``/``SweepEvent``
   must have a matching column on its persistence model, and the production
   ``absorption_event_to_row``/``sweep_event_to_row`` mappers (the same code
   the main.py writers call) must instantiate the model without error. If a
   future field is added to the dataclass without a column (or with a name
   mismatch), these tests fail against the real mapper.

2. Writer degradation — the shared ``absorption_db_*`` failure quartet must
   disable persistence (and swallow the error) when ``get_pg_session``
   raises ``RuntimeError`` (PostgreSQL unavailable).

The failure-flag state machine is a nested closure in
``main.py:create_app`` and so cannot be imported; the degradation
control-flow is replicated here against the real mappers and the real
``get_pg_session`` contract.
"""

from datetime import datetime, timezone

import pytest

from booksmart.core import database as db
from booksmart.core.models import (
    AbsorptionEventModel,
    SweepEventModel,
    absorption_event_to_row,
    sweep_event_to_row,
)
from booksmart.core.types import (
    AbsorptionEvent,
    Side,
    SignalHorizon,
    SweepEvent,
)

_BASE_TS = datetime(2026, 6, 6, 8, 0, tzinfo=timezone.utc)


def _absorption_event() -> AbsorptionEvent:
    """A fully-populated absorption event (every field set non-default)."""
    return AbsorptionEvent(
        instrument="GCM6",
        timestamp=_BASE_TS,
        price_level=3350.5,
        volume=120,
        side=Side.BUY,
        time_window_ms=45000,
        aggressor_trades=8,
        first_trade_time=_BASE_TS,
        last_trade_time=_BASE_TS,
        detection_method="ABSORPTION",
        threshold_used=50,
        price_impact=0.2,
        signal_horizon=SignalHorizon.SESSION,
        window_seconds=45.0,
        sample_count=8,
        age_seconds=45.0,
        window_fill_pct=1.0,
        volume_delta_ratio=0.7321,
        measurement_windows_minutes=(1, 5, 15),
        outcome="HELD",
        displacement_ticks=2.0,
        confirmation_window_s=45.0,
        one_sided=True,
        refill_ratio=1.25,
        aggressor_side=Side.BUY,
        absorbing_side=Side.SELL,
        peak_displacement_ticks=3.5,
        prior_fizzles_at_level=6,
    )


def _sweep_event() -> SweepEvent:
    """A fully-populated sweep event (every field set non-default)."""
    return SweepEvent(
        instrument="GCM6",
        timestamp=_BASE_TS,
        price_level=3351.0,
        volume=150,
        side=Side.SELL,
        time_window_ms=45000,
        aggressor_trades=3,
        first_trade_time=_BASE_TS,
        last_trade_time=_BASE_TS,
        detection_method="IMPACT",
        price_impact=0.6,
        volume_delta_ratio=0.85,
        threshold_used=100,
        displacement_ticks=6.0,
        outcome="BROKEN",
        one_sided=True,
        confirmation_window_s=45.0,
    )


def test_absorption_every_field_has_column():
    columns = {c.name for c in AbsorptionEventModel.__table__.columns}
    missing = [f for f in AbsorptionEvent.__dataclass_fields__ if f not in columns]
    assert not missing, f"AbsorptionEvent fields without a column: {missing}"


def test_sweep_every_field_has_column():
    columns = {c.name for c in SweepEventModel.__table__.columns}
    missing = [f for f in SweepEvent.__dataclass_fields__ if f not in columns]
    assert not missing, f"SweepEvent fields without a column: {missing}"


def test_absorption_writer_mapping_roundtrips():
    event = _absorption_event()
    row = absorption_event_to_row(event)

    assert row.instrument == event.instrument
    assert row.side == "BUY"
    assert row.signal_horizon == event.signal_horizon.value
    assert row.aggressor_side == "BUY"
    assert row.absorbing_side == "SELL"
    assert row.measurement_windows_minutes == [1, 5, 15]
    assert isinstance(row.measurement_windows_minutes, list)
    assert row.outcome == "HELD"
    assert row.refill_ratio == event.refill_ratio
    assert row.one_sided is True


def test_absorption_writer_mapping_carries_peak_displacement():
    event = _absorption_event()
    row = absorption_event_to_row(event)
    assert row.peak_displacement_ticks == event.peak_displacement_ticks


def test_absorption_writer_mapping_carries_prior_fizzles():
    """The base rate is the denominator the outcome is read against, so it has to
    reach history: a fizzle emits no row anywhere, and nothing else in the table
    reconstructs how many died at the level before this one."""
    event = _absorption_event()
    row = absorption_event_to_row(event)
    assert row.prior_fizzles_at_level == event.prior_fizzles_at_level == 6


def test_absorption_writer_mapping_absorbing_side_none():
    event = _absorption_event()
    event.absorbing_side = None
    row = absorption_event_to_row(event)
    assert row.absorbing_side is None


def test_sweep_writer_mapping_roundtrips():
    event = _sweep_event()
    row = sweep_event_to_row(event)

    assert row.instrument == event.instrument
    assert row.side == "SELL"
    assert row.detection_method == "IMPACT"
    assert row.outcome == "BROKEN"
    assert row.displacement_ticks == event.displacement_ticks
    assert row.one_sided is True


class _PersistenceState:
    """Replica of main.py's shared absorption_db_* failure quartet."""

    def __init__(self) -> None:
        self.write_enabled = True
        self.unavailable_logged = False
        self.consecutive_failures = 0
        self.disable_after = 5

    def _failed(self, transient: bool) -> None:
        if not transient:
            self.unavailable_logged = True
            self.write_enabled = False
            return
        self.consecutive_failures += 1
        if self.consecutive_failures >= self.disable_after:
            self.unavailable_logged = True
            self.write_enabled = False

    async def persist(self, row) -> None:
        if not self.write_enabled:
            return
        try:
            async with db.get_pg_session() as session:
                session.add(row)
            self.consecutive_failures = 0
        except RuntimeError:
            self._failed(transient=False)
        except Exception:
            self._failed(transient=True)


@pytest.mark.asyncio
async def test_writer_disables_on_runtime_error(monkeypatch):
    """PostgreSQL-unavailable (RuntimeError) disables persistence, no raise."""
    monkeypatch.setattr(db, "_pg_session_factory", None)
    state = _PersistenceState()

    # Must not raise even though get_pg_session raises RuntimeError.
    await state.persist(absorption_event_to_row(_absorption_event()))

    assert state.write_enabled is False
    assert state.unavailable_logged is True

    # Once disabled, a second persist is a no-op (does not re-enter the session).
    await state.persist(sweep_event_to_row(_sweep_event()))
    assert state.write_enabled is False

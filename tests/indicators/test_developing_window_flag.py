"""The developing value-area window flag, through the real tracker and the shipped templates."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timedelta, timezone

import pytest
import yaml

from booksmart.core.types import Side, TradeEvent
from booksmart.indicators.volume_profile.config import VolumeProfileConfig
from booksmart.indicators.volume_profile.tracker import VolumeProfileTracker
from booksmart.products.templates import template_path_by_product

NOW = datetime(2026, 8, 4, 12, 0, 0, tzinfo=timezone.utc)

RUNTIME_TEMPLATES = sorted(template_path_by_product().values())


def _tracker_state(config: VolumeProfileConfig, *, hours: float = 6.0) -> dict:
    """Drive the real tracker with two-sided tape over 21 prices and return its state.

    21 distinct prices on a 1.00 bin keep the occupied-bin count clear of the floor.
    """
    tracker = VolumeProfileTracker(bin_size=1.0, config=config)
    start = NOW - timedelta(hours=hours)
    steps = int(hours * 60)
    for minute in range(steps):
        ts = start + timedelta(minutes=minute)
        price = 3400.0 + (minute % 21) - 10
        tracker.on_trade(
            TradeEvent(
                instrument="GCZ6",
                exchange_timestamp=ts,
                price=price,
                volume=50,
                side=Side.BUY if minute % 2 else Side.SELL,
            )
        )
    return tracker.get_state("GCZ6")


def test_the_shipped_default_enables_the_developing_window():
    """The dataclass default is on, because it is GC's config."""
    found = VolumeProfileConfig().developing_va_enabled
    assert found is True, f"expected the default developing_va_enabled True, found {found!r}"


@pytest.mark.parametrize("template", RUNTIME_TEMPLATES, ids=lambda p: p.stem)
def test_every_shipped_product_template_enables_it(template):
    """Each product's own template turns the developing window on."""
    section = yaml.safe_load(template.read_text(encoding="utf-8"))["volume_profile"]
    assert section["developing_va_enabled"] is True, template.name


def test_the_runtime_templates_cover_all_three_products():
    """The template list is the three products, so the parametrized test can't check nothing."""
    found = {p.stem for p in RUNTIME_TEMPLATES}
    assert found == {"gc-default", "es-draft", "nq-draft"}, (
        f"expected the three product templates, found {sorted(found)}"
    )


def test_the_real_tracker_returns_an_all_none_developing_window():
    """With the flag off the real tracker fills the session fields and leaves the four developing fields None."""
    state = _tracker_state(replace(VolumeProfileConfig(), developing_va_enabled=False))

    assert state["value_area_low"] is not None, "the session VA IS populated"
    assert state["value_area_high"] is not None, (
        f"expected value_area_high populated, found {state['value_area_high']!r}"
    )
    assert state["poc"] is not None, f"expected poc populated, found {state['poc']!r}"

    for field in (
        "developing_value_area_low",
        "developing_value_area_high",
        "developing_poc",
        "developing_coverage_minutes",
    ):
        assert state[field] is None, field


def test_the_developing_window_is_reachable_when_the_flag_is_on():
    """With the flag on the real tracker fills the developing fields, so None above is the flag."""
    state = _tracker_state(replace(VolumeProfileConfig(), developing_va_enabled=True))
    assert state["developing_value_area_low"] is not None, (
        f"expected developing_value_area_low populated, found {state['developing_value_area_low']!r}"
    )
    assert state["developing_poc"] is not None, (
        f"expected developing_poc populated, found {state['developing_poc']!r}"
    )

"""WP6 — Δ2: synthetic feed base/tick derive from the active ProductSpec.

reconciled-plan §2.4 Δ2: ``SyntheticConfig.base_price`` no longer defaults to the
stale hardcoded gold anchor ``2350.0`` — it derives from the active product's
``reference_price`` (GC → 4585.0 after the D317 soak-start refresh). ``tick_size`` likewise
derives from the spec's ``tick_size``. These are spec-derived runtime fields,
EXCLUDED from the WP0 golden config fixture, and are pinned here instead.
"""

from __future__ import annotations

from booksmart.feeds.simulator.synthetic_feed import SyntheticConfig, SyntheticFeed
from booksmart.products import get_active_product


def test_base_price_defaults_to_active_spec_reference_price():
    """The default base_price equals the active spec's reference_price, not 2350.0."""
    spec = get_active_product()
    cfg = SyntheticConfig()
    assert cfg.base_price == spec.reference_price
    assert cfg.base_price == 4585.0  # GC reference price (D317 soak-start refresh)
    assert cfg.base_price != 2350.0  # the retired hardcoded gold anchor


def test_tick_size_defaults_to_active_spec_tick_size():
    """The default tick_size equals the active spec's tick_size."""
    spec = get_active_product()
    cfg = SyntheticConfig()
    assert cfg.tick_size == spec.tick_size
    assert cfg.tick_size == 0.10  # GC tick size


def test_explicit_values_override_spec_defaults():
    """An explicit base_price / tick_size still wins over the spec-derived default."""
    cfg = SyntheticConfig(base_price=2350.0, tick_size=0.25)
    assert cfg.base_price == 2350.0
    assert cfg.tick_size == 0.25


def test_feed_seeds_price_state_from_spec_base_price():
    """SyntheticFeed seeds its price/BBO state from the spec-derived base_price."""
    spec = get_active_product()
    feed = SyntheticFeed(SyntheticConfig())
    assert feed._price == spec.reference_price
    assert feed._ask == spec.reference_price
    assert feed._bid == spec.reference_price - spec.tick_size

"""GC — the COMEX Gold Futures ProductSpec.

Instrument facts transcribed from current code:
- ``contract_multiplier=100`` — ``options/gex.py:13`` / ``options/engine.py`` literal.
- ``tick_size=0.10`` — ``signals/bias_tracker.py`` ``_TICK_SIZE``.
- ``reference_price=3400.0`` — ``options/feeds/nats_options_feed.py`` ``_SPOT_FALLBACK["GC"]``
  (Δ3 → 4185.0 is WP8, not now).

``market_hours`` (WP1b), ``options`` (WP1c), and ``prose`` (WP4) are left at
their ``None`` defaults; those slices populate them.
"""

from __future__ import annotations

from ..core.contract_calendar import GCContractCalendar
from .base import ProductSpec

GC = ProductSpec(
    product_id="GC",
    name="COMEX Gold Futures",
    root_symbol="GC",
    exchange="COMEX",
    tick_size=0.10,
    tick_value=10.0,  # $ per tick per contract (tick_size * multiplier)
    contract_multiplier=100,  # oz per contract
    price_decimals=1,
    unit_label="USD per oz",
    reference_price=3400.0,
    # even months G/J/M/Q/V/Z; expiry = 3rd-to-last business day of prior month;
    # FND = last business day of M-2.
    calendar=GCContractCalendar(),
)

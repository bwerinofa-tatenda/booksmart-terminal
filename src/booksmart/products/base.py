"""ProductSpec — the frozen, typed description of a tradable product.

A ``ProductSpec`` bundles the instrument facts (tick, multiplier, exchange…)
with the behavioral objects a product needs (calendar now; market hours,
options symbology, and prompt prose in later slices). One instance per product
lives in this package (``gc.py``, later ``es.py`` / ``nq.py``) and is looked up
through :mod:`booksmart.products.registry`.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..core.contract_calendar import ContractCalendar


@dataclass(frozen=True)
class ProductSpec:
    """Frozen description of a single tradable product.

    The instrument facts and ``calendar`` are populated in WP1a. The three
    trailing fields are owned by later slices and default to ``None`` so a
    product can be constructed today with just calendar + instrument facts:

    - ``market_hours`` — a ``MarketHoursSpec`` (WP1b)
    - ``options`` — an ``OptionsSpec | None`` (WP1c)
    - ``prose`` — a ``ProductProse`` for prompt parameterization (WP4)
    """

    product_id: str
    name: str
    root_symbol: str
    exchange: str
    tick_size: float
    tick_value: float  # $ per tick per contract
    contract_multiplier: int  # feeds gex.py / engine.py multiplier
    price_decimals: int
    unit_label: str  # for the prompt frame, e.g. "USD per oz"
    reference_price: float  # options spot fallback + synthetic base
    calendar: ContractCalendar

    # Owned by later slices — safe defaults so GC constructs from facts alone.
    market_hours: Any = None  # WP1b: MarketHoursSpec
    options: Any = None  # WP1c: OptionsSpec | None
    prose: Any = None  # WP4: ProductProse

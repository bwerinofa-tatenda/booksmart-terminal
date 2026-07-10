"""GC — the COMEX Gold Futures ProductSpec.

Instrument facts transcribed from current code:
- ``contract_multiplier=100`` — ``options/gex.py:13`` / ``options/engine.py`` literal.
- ``tick_size=0.10`` — ``signals/bias_tracker.py`` ``_TICK_SIZE``.
- ``reference_price=3400.0`` — ``options/feeds/nats_options_feed.py`` ``_SPOT_FALLBACK["GC"]``
  (Δ3 → 4185.0 is WP8, not now).

``market_hours`` (WP1b) encodes ``COMEX_GOLD_HOURS`` (18:00→17:00 ET, daily
break 17:00→18:00, no extra breaks, CME holidays). ``options`` (WP1c) and
``prose`` (WP4) are left at their ``None`` defaults; those slices populate them.
"""

from __future__ import annotations

from datetime import time
from zoneinfo import ZoneInfo

from ..core.contract_calendar import GCContractCalendar
from .base import MarketHoursSpec, ProductSpec
from .cme_holidays import CME_HOLIDAY_NAMES, CME_HOLIDAYS_2026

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
    # COMEX Gold: opens 18:00 ET (Sun), closes 17:00 ET (Fri), daily maintenance
    # break 17:00→18:00 ET Mon–Thu, dark Saturday. Byte-identical to the old
    # ``COMEX_GOLD_HOURS`` GC helpers.
    market_hours=MarketHoursSpec(
        tz=ZoneInfo("America/New_York"),
        open=time(18, 0),
        close=time(17, 0),
        daily_break=(time(17, 0), time(18, 0)),
        extra_breaks=(),
        holidays=CME_HOLIDAYS_2026,
        holiday_names=CME_HOLIDAY_NAMES,
    ),
)

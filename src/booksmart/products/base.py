"""ProductSpec — the frozen, typed description of a tradable product.

A ``ProductSpec`` bundles the instrument facts (tick, multiplier, exchange…)
with the behavioral objects a product needs (calendar now; market hours,
options symbology, and prompt prose in later slices). One instance per product
lives in this package (``gc.py``, later ``es.py`` / ``nq.py``) and is looked up
through :mod:`booksmart.products.registry`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta, timezone
from typing import Any, Mapping, Sequence
from zoneinfo import ZoneInfo

from ..core.contract_calendar import ContractCalendar


@dataclass(frozen=True)
class MarketHoursSpec:
    """Per-product trading-hours + holiday description.

    The ``is_open`` / ``get_closure_reason`` logic is ported verbatim from the
    old ``core.market_hours`` GC helpers, parameterized by these fields. For GC
    the values reproduce ``COMEX_GOLD_HOURS`` exactly, so results stay
    byte-identical. Times are exchange-local wall times in ``tz``.
    """

    tz: ZoneInfo
    open: time
    close: time
    daily_break: tuple[time, time]  # (start, end) of the daily maintenance break
    holidays: Sequence[date]
    holiday_names: Mapping[date, str] = field(default_factory=dict)
    extra_breaks: tuple[tuple[time, time], ...] = ()

    @staticmethod
    def _coerce_utc(now_utc: datetime | None) -> datetime:
        now = now_utc or datetime.now(timezone.utc)
        if now.tzinfo is None:
            return now.replace(tzinfo=timezone.utc)
        return now.astimezone(timezone.utc)

    def is_open(self, now_utc: datetime | None = None) -> bool:
        """Check if the market is currently open (byte-identical to the old GC helper)."""
        now_et = self._coerce_utc(now_utc).astimezone(self.tz)
        day = now_et.weekday()
        current_time = now_et.time()

        if now_et.date() in self.holidays:
            return False

        if day == 5:
            return False

        if day == 4 and current_time >= self.close:
            return False

        if day == 6 and current_time < self.open:
            return False

        if day in (0, 1, 2, 3):
            if self.daily_break[0] <= current_time < self.daily_break[1]:
                return False

        for break_start, break_end in self.extra_breaks:
            if break_start <= current_time < break_end:
                return False

        return True

    def get_closure_reason(
        self, now_utc: datetime | None = None, holiday_name: str | None = None
    ) -> dict | None:
        """Return a dict describing why the market is closed, or ``None`` if open.

        Extended closures (holidays, weekends) return a dict; the daily
        maintenance break returns ``None`` so callers can distinguish
        broadcast-worthy closures from routine breaks.
        """
        now = self._coerce_utc(now_utc)
        now_et = now.astimezone(self.tz)
        day = now_et.weekday()
        current_time = now_et.time()

        if self.is_open(now):
            return None

        if now_et.date() in self.holidays:
            name = holiday_name or self.holiday_names.get(now_et.date(), "CME Holiday")
            key = f"holiday:{now_et.date().isoformat()}"
            return {"type": "holiday", "name": name, "next_open": "Next business day 18:00 ET", "key": key}

        # Weekend closure spans Friday close → Sunday open; use the Friday date as stable key
        if day == 5:
            friday = now_et.date() - timedelta(days=1)
            return {"type": "weekend", "name": "Weekend", "next_open": "Sunday 18:00 ET", "key": f"weekend:{friday.isoformat()}"}
        if day == 4 and current_time >= self.close:
            return {"type": "weekend", "name": "Weekend", "next_open": "Sunday 18:00 ET", "key": f"weekend:{now_et.date().isoformat()}"}
        if day == 6 and current_time < self.open:
            friday = now_et.date() - timedelta(days=2)
            return {"type": "weekend", "name": "Weekend", "next_open": "Today 18:00 ET", "key": f"weekend:{friday.isoformat()}"}

        # Daily break — not an extended closure
        return None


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
    market_hours: "MarketHoursSpec | None" = None  # WP1b
    options: Any = None  # WP1c: OptionsSpec | None
    prose: Any = None  # WP4: ProductProse

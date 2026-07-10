"""Average Daily Volume (ADV) fetcher for UOA detection.

ADV Baseline Strategy:
- Days 1-4: Hardcoded seed value (see config.OPTIONS_ADV_SEED_PER_STRIKE)
- Days 5+: Rolling 5-day intraday baseline from own recorded volumes
- Fallback: Previous day's ADV if rolling calc fails
"""

from __future__ import annotations

import logging
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from enum import Enum
from typing import Protocol

from ..feeds.config import parse_option_symbol, resolve_option_expiration

logger = logging.getLogger(__name__)

# Rolling-ADV floors. A near-empty rolling window can otherwise collapse the
# baseline toward zero and make ordinary volume look like an extreme spike.
# calibrate offline
_ADV_FLOOR = 25.0
# Premium-ADV floor ($): the rolling session-premium baseline used for
# block-trade conviction. calibrate offline
_PREMIUM_ADV_FLOOR = 5000.0


class ADVSource(Enum):
    """Source of ADV baseline data."""

    EXTERNAL = "external"  # Barchart or similar
    ROLLING = "rolling"  # 5-day rolling from own data
    FALLBACK = "fallback"  # Previous day's cached value


@dataclass
class StrikeADV:
    """ADV data for a single strike."""

    symbol: str
    strike: float
    expiration: date
    option_type: str  # "C" or "P"
    adv: float
    source: ADVSource
    as_of_date: date


@dataclass
class ADVBaseline:
    """Complete ADV baseline for an underlying."""

    underlying: str
    strikes: dict[str, StrikeADV] = field(default_factory=dict)
    source: ADVSource = ADVSource.EXTERNAL
    fetched_at: datetime | None = None
    days_of_data: int = 0

    def get_adv(self, symbol: str) -> float | None:
        """Get ADV for a specific option symbol."""
        strike_data = self.strikes.get(symbol)
        return strike_data.adv if strike_data else None


class ADVDataSource(Protocol):
    """Protocol for ADV data sources."""

    async def fetch_adv(self, underlying: str, expirations: list[date]) -> dict[str, float]:
        """Fetch ADV per option symbol. Returns {symbol: adv}."""
        ...


class HardcodedADVSource:
    """Returns a hardcoded ADV seed for every requested symbol.

    This is a bootstrap source used until the rolling 5-day baseline
    takes over.  See config.py for the seed value and its limitations.
    """

    def __init__(self, seed_per_strike: float | None = None):
        from .config import OPTIONS_ADV_SEED_PER_STRIKE

        self._seed = seed_per_strike or OPTIONS_ADV_SEED_PER_STRIKE

    async def close(self) -> None:
        pass

    async def fetch_adv(self, underlying: str, expirations: list[date]) -> dict[str, float]:
        """Return hardcoded seed ADV.

        Returns empty dict — the seed is applied per-symbol at init time
        by ADVFetcher.seed_symbol(), not here.  This source exists to
        satisfy the ADVDataSource protocol.
        """
        return {}


class ADVFetcher:
    """Fetches and manages ADV baselines for UOA detection.

    Transition Strategy:
    - Days 1-4: Hardcoded seed per strike (OPTIONS_ADV_SEED_PER_STRIKE)
    - Day 5+: Rolling 5-day intraday baseline from own recorded volumes

    Call seed_symbol(symbol) when a new option symbol is first seen to
    give it the hardcoded ADV.  Call record_daily_volume() at end of
    each session.  After 5 days of recorded data the rolling average
    automatically replaces the seed.

    The switch is logged: "ADV baseline switched to rolling intraday (5-day)"
    """

    ROLLING_WINDOW_DAYS = 5

    def __init__(
        self,
        external_source: ADVDataSource | None = None,
        cache_dir: str | None = None,
        seed_per_strike: float | None = None,
    ):
        # Instance-owned options ADV seed (council #3). Resolved once from the
        # active product's ``uoa.options_adv_seed_per_strike`` template value so
        # ``seed_symbol`` never re-imports the GC global (NQ 50, ES 500, GC 500).
        # ``None`` falls back to the global so a bare ``ADVFetcher()`` (tests,
        # tooling) stays byte-identical to the pre-fix GC seed.
        from .config import OPTIONS_ADV_SEED_PER_STRIKE

        self._seed_per_strike = float(
            seed_per_strike if seed_per_strike is not None else OPTIONS_ADV_SEED_PER_STRIKE
        )
        self._external_source = external_source or HardcodedADVSource(
            seed_per_strike=self._seed_per_strike
        )
        self._cache_dir = cache_dir

        # Current baseline
        self._baseline: ADVBaseline | None = None

        # Historical daily session state for rolling calculation / restore.
        # {symbol: [(trade_date, session_volume, session_premium), ...]}
        self._daily_volumes: dict[str, list[tuple[date, int, float]]] = defaultdict(list)

        # Track when we started collecting data
        self._start_date: date | None = None

        # Track if we've switched to rolling
        self._using_rolling = False

        # Last successful external fetch
        self._last_external_fetch: date | None = None

        # Fallback cache (previous day's ADV)
        self._fallback_cache: dict[str, float] = {}

        # Unsupported symbols
        self._unsupported_symbols_logged: set[str] = set()

    @property
    def days_of_data(self) -> int:
        """Number of days of volume data collected."""
        if not self._start_date:
            return 0
        return (date.today() - self._start_date).days + 1

    @property
    def source(self) -> ADVSource:
        """Current ADV source being used.

        Reports ROLLING when at least one symbol has >=3 recorded days in the
        rolling window (i.e. the rolling mean is actually engaged for some
        strike), otherwise EXTERNAL.
        """
        cutoff = date.today() - timedelta(days=self.ROLLING_WINDOW_DAYS)
        for daily_data in self._daily_volumes.values():
            distinct_days = len({d for d, _, _ in daily_data if d > cutoff})
            if distinct_days >= 3:
                return ADVSource.ROLLING
        return ADVSource.EXTERNAL

    def _rolling_adv(self, symbol: str) -> float | None:
        """Compute the rolling-mean ADV for a symbol from recorded volumes.

        Returns the mean over distinct recorded days inside the rolling
        window when >=3 distinct days exist, otherwise None.
        """
        daily_data = self._daily_volumes.get(symbol)
        if not daily_data:
            return None
        cutoff = date.today() - timedelta(days=self.ROLLING_WINDOW_DAYS)
        recent = [(d, v) for d, v, _premium in daily_data if d > cutoff]
        distinct_days = len({d for d, _ in recent})
        if distinct_days >= 3:
            return max(sum(v for _, v in recent) / distinct_days, _ADV_FLOOR)
        return None

    def _rolling_premium_adv(self, symbol: str) -> float | None:
        """Rolling-mean session premium ($) for a symbol, floored.

        Same window / distinct-day discipline as :meth:`_rolling_adv`, over the
        recorded per-session premiums, floored at ``_PREMIUM_ADV_FLOOR``. Returns
        None when fewer than 3 distinct recorded days exist in the window.
        """
        daily_data = self._daily_volumes.get(symbol)
        if not daily_data:
            return None
        cutoff = date.today() - timedelta(days=self.ROLLING_WINDOW_DAYS)
        recent = [(d, premium) for d, _v, premium in daily_data if d > cutoff]
        distinct_days = len({d for d, _ in recent})
        if distinct_days >= 3:
            return max(sum(p for _, p in recent) / distinct_days, _PREMIUM_ADV_FLOOR)
        return None

    async def fetch_baseline(
        self,
        underlying: str,
        expirations: list[date],
    ) -> ADVBaseline:
        """Fetch ADV baseline using appropriate source.

        Automatically transitions from external to rolling after 5 days.
        """
        today = date.today()

        # Initialize start date on first call
        if self._start_date is None:
            self._start_date = today
            logger.info("ADV collection started on %s", today)

        # Check if we should switch to rolling baseline
        if not self._using_rolling and self.days_of_data >= self.ROLLING_WINDOW_DAYS:
            self._using_rolling = True
            logger.info("ADV baseline switched from external source to rolling intraday (5-day)")

        # Fetch based on current mode
        if self._using_rolling:
            baseline = await self._fetch_rolling_baseline(underlying, expirations)
        else:
            baseline = await self._fetch_external_baseline(underlying, expirations)

        self._baseline = baseline
        return baseline

    async def _fetch_external_baseline(
        self,
        underlying: str,
        expirations: list[date],
    ) -> ADVBaseline:
        """Fetch ADV from external source (Days 1-4)."""
        today = date.today()

        try:
            adv_data = await self._external_source.fetch_adv(underlying, expirations)

            if adv_data:
                self._last_external_fetch = today
                self._fallback_cache = adv_data.copy()

                strikes = {}
                for symbol, adv in adv_data.items():
                    # Parse symbol to extract strike info
                    strike_info = self._parse_option_symbol(symbol)
                    if strike_info:
                        strikes[symbol] = StrikeADV(
                            symbol=symbol,
                            strike=strike_info["strike"],
                            expiration=strike_info["expiration"],
                            option_type=strike_info["option_type"],
                            adv=adv,
                            source=ADVSource.EXTERNAL,
                            as_of_date=today,
                        )

                logger.info(
                    "Fetched external ADV for %d strikes on %s",
                    len(strikes),
                    underlying,
                )

                return ADVBaseline(
                    underlying=underlying,
                    strikes=strikes,
                    source=ADVSource.EXTERNAL,
                    fetched_at=datetime.now(timezone.utc),
                    days_of_data=self.days_of_data,
                )

        except Exception as e:
            logger.warning("External ADV fetch failed: %s", e)

        # Fallback to cached values
        if self._fallback_cache:
            logger.info("Using fallback ADV cache from previous fetch")
            strikes = {}
            for symbol, adv in self._fallback_cache.items():
                strike_info = self._parse_option_symbol(symbol)
                if strike_info:
                    strikes[symbol] = StrikeADV(
                        symbol=symbol,
                        strike=strike_info["strike"],
                        expiration=strike_info["expiration"],
                        option_type=strike_info["option_type"],
                        adv=adv,
                        source=ADVSource.FALLBACK,
                        as_of_date=self._last_external_fetch or today,
                    )

            return ADVBaseline(
                underlying=underlying,
                strikes=strikes,
                source=ADVSource.FALLBACK,
                fetched_at=datetime.now(timezone.utc),
                days_of_data=self.days_of_data,
            )

        # No data available
        logger.warning("No ADV data available - returning empty baseline")
        return ADVBaseline(
            underlying=underlying,
            source=ADVSource.EXTERNAL,
            fetched_at=datetime.now(timezone.utc),
            days_of_data=self.days_of_data,
        )

    async def _fetch_rolling_baseline(
        self,
        underlying: str,
        expirations: list[date],
    ) -> ADVBaseline:
        """Calculate ADV from rolling 5-day window (Days 5+)."""
        today = date.today()
        cutoff = today - timedelta(days=self.ROLLING_WINDOW_DAYS)

        strikes = {}
        for symbol, daily_data in self._daily_volumes.items():
            # Filter to rolling window
            recent = [(d, v) for d, v, _premium in daily_data if d > cutoff]

            if recent:
                # Calculate average
                total_volume = sum(v for _, v in recent)
                days_count = len(set(d for d, _ in recent))
                adv = total_volume / days_count if days_count > 0 else 0

                strike_info = self._parse_option_symbol(symbol)
                if strike_info:
                    strikes[symbol] = StrikeADV(
                        symbol=symbol,
                        strike=strike_info["strike"],
                        expiration=strike_info["expiration"],
                        option_type=strike_info["option_type"],
                        adv=adv,
                        source=ADVSource.ROLLING,
                        as_of_date=today,
                    )

        logger.info(
            "Calculated rolling ADV for %d strikes (%d-day window)",
            len(strikes),
            self.ROLLING_WINDOW_DAYS,
        )

        return ADVBaseline(
            underlying=underlying,
            strikes=strikes,
            source=ADVSource.ROLLING,
            fetched_at=datetime.now(timezone.utc),
            days_of_data=self.days_of_data,
        )

    def record_daily_volume(
        self,
        symbol: str,
        volume: int,
        trade_date: date | None = None,
        session_premium: float = 0.0,
    ) -> None:
        """Record end-of-day volume for rolling ADV calculation.

        Call this at end of each trading day with total volume per strike.
        """
        trade_date = trade_date or date.today()
        if self._start_date is None or trade_date < self._start_date:
            self._start_date = trade_date

        rows = self._daily_volumes[symbol]
        for index, (existing_date, _existing_volume, _existing_premium) in enumerate(rows):
            if existing_date == trade_date:
                rows[index] = (trade_date, volume, float(session_premium))
                break
        else:
            rows.append((trade_date, volume, float(session_premium)))

        cutoff = trade_date - timedelta(days=self.ROLLING_WINDOW_DAYS * 2)
        self._daily_volumes[symbol] = [
            (d, v, premium)
            for d, v, premium in rows
            if d > cutoff
        ]
        self._daily_volumes[symbol].sort(key=lambda entry: entry[0])

    def seed_symbol(self, symbol: str) -> float:
        """Return the rolling-mean ADV for a symbol, else the hardcoded seed.

        Computes the rolling mean directly from recorded daily volumes when
        >=3 distinct recorded days exist inside the rolling window (a 3-day
        floor avoids 1-day noise); otherwise returns the instance-owned seed
        (council #3 — the active product's seed, not the re-imported GC global).
        """
        rolling = self._rolling_adv(symbol)
        if rolling is not None:
            return rolling

        return self._seed_per_strike

    def get_adv(self, symbol: str) -> float | None:
        """Get current ADV for a symbol.

        Prefers the current baseline entry when present; otherwise falls back
        to the rolling-or-seed value so callers always get a usable baseline.
        """
        if self._baseline:
            adv = self._baseline.get_adv(symbol)
            if adv is not None:
                return adv
        return self.seed_symbol(symbol)

    def is_unusual_volume(self, symbol: str, current_volume: int, threshold: float = 2.0) -> bool:
        """Check if current volume is unusual (exceeds threshold * ADV).

        Args:
            symbol: Option symbol
            current_volume: Current session volume
            threshold: Multiple of ADV to consider unusual (default 2x)

        Returns:
            True if volume exceeds threshold * ADV
        """
        adv = self.get_adv(symbol)
        if adv is None or adv == 0:
            return False
        return current_volume > (adv * threshold)

    def _record_unsupported_symbol(self, symbol: str) -> None:
        if symbol in self._unsupported_symbols_logged:
            logger.debug("Skipping unsupported ADV symbol: %s", symbol)
            return
        self._unsupported_symbols_logged.add(symbol)
        logger.warning("Skipping unsupported ADV symbol: %s", symbol)

    def _parse_option_symbol(self, symbol: str) -> dict | None:
        """Parse a supported monthly CME GC option symbol."""
        parsed = parse_option_symbol(symbol)
        if not parsed:
            self._record_unsupported_symbol(symbol)
            return None

        expiration = resolve_option_expiration(parsed["month"], parsed["year_digit"])
        return {
            "strike": parsed["strike"],
            "expiration": expiration,
            "option_type": "C" if parsed["option_type"] == "CALL" else "P",
        }

    def record_session_volumes(
        self,
        symbol_volumes: dict[str, int],
        trade_date: date | None = None,
        session_premiums: dict[str, float] | None = None,
    ) -> None:
        """Record end-of-session volumes for all tracked symbols.

        Call this once at the end of each trading day with a dict of
        {symbol: total_session_volume}.  This feeds the rolling 5-day
        ADV calculation.

        Args:
            symbol_volumes: Mapping of option symbol to session volume.
            trade_date: Date of the session (defaults to today).
            session_premiums: Optional mapping of option symbol to total session premium.
        """
        trade_date = trade_date or date.today()
        session_premiums = session_premiums or {}
        recorded = 0
        for symbol, volume in symbol_volumes.items():
            if volume > 0:
                self.record_daily_volume(
                    symbol,
                    volume,
                    trade_date,
                    session_premium=float(session_premiums.get(symbol, 0.0)),
                )
                recorded += 1

        logger.info(
            "Recorded daily volumes for %d symbols on %s (day %d of data)",
            recorded,
            trade_date,
            self.days_of_data,
        )

    def export_state(self) -> list[dict]:
        """Return persisted daily ADV state rows in a deterministic order."""
        rows: list[dict] = []
        for symbol in sorted(self._daily_volumes):
            for trade_date, session_volume, session_premium in sorted(
                self._daily_volumes[symbol], key=lambda entry: entry[0]
            ):
                rows.append(
                    {
                        "symbol": symbol,
                        "trade_date": trade_date,
                        "session_volume": session_volume,
                        "session_premium": session_premium,
                    }
                )
        return rows

    def restore_state(self, rows: list[dict]) -> None:
        """Replace the in-memory rolling state from persisted rows."""
        self._daily_volumes.clear()
        self._start_date = None
        for row in sorted(rows, key=lambda entry: (entry["symbol"], entry["trade_date"])):
            self.record_daily_volume(
                row["symbol"],
                int(row["session_volume"]),
                trade_date=row["trade_date"],
                session_premium=float(row.get("session_premium", 0.0) or 0.0),
            )
        self._using_rolling = self.days_of_data >= self.ROLLING_WINDOW_DAYS

    async def close(self) -> None:
        """Clean up resources."""
        if hasattr(self._external_source, "close"):
            await self._external_source.close()

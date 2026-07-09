"""GC Futures Contract Calendar — expiry dates, roll logic, and symbol building.

CME Gold (GC) trades in even months only: Feb (G), Apr (J), Jun (M), Aug (Q), Oct (V), Dec (Z).
Last Trade Date = 3rd-to-last business day of month PRIOR to contract month.
First Notice Date = last business day of month two months prior to contract month.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from typing import ClassVar


@dataclass(frozen=True)
class FuturesContract:
    """Represents a single futures contract."""

    symbol: str  # Full symbol, e.g., "GCJ6"
    root: str  # Root symbol, e.g., "GC"
    month_code: str  # Single letter month code, e.g., "J"
    year: int  # Full year, e.g., 2026
    exchange: str  # Exchange code, e.g., "COMEX"
    expiry_date: date  # Last trading date
    first_notice_date: date  # First notice date

    @property
    def instrument(self) -> str:
        """Full instrument string for Rithmic, e.g., 'GCJ6:COMEX'."""
        return f"{self.symbol}:{self.exchange}"

    @property
    def contract_month(self) -> date:
        """First day of the contract month."""
        month = GCContractCalendar.MONTH_CODE_TO_NUM[self.month_code]
        return date(self.year, month, 1)


class GCContractCalendar:
    """Calendar for CME Gold (GC) futures contracts.

    GC trades in even months: Feb, Apr, Jun, Aug, Oct, Dec.
    """

    ROOT: ClassVar[str] = "GC"
    EXCHANGE: ClassVar[str] = "COMEX"

    # Month codes for GC (even months only)
    GC_MONTH_CODES: ClassVar[tuple[str, ...]] = ("G", "J", "M", "Q", "V", "Z")

    # Full month code mapping
    MONTH_CODE_TO_NUM: ClassVar[dict[str, int]] = {
        "F": 1,
        "G": 2,
        "H": 3,
        "J": 4,
        "K": 5,
        "M": 6,
        "N": 7,
        "Q": 8,
        "U": 9,
        "V": 10,
        "X": 11,
        "Z": 12,
    }

    NUM_TO_MONTH_CODE: ClassVar[dict[int, str]] = {v: k for k, v in MONTH_CODE_TO_NUM.items()}

    # GC contract months (even months)
    GC_CONTRACT_MONTHS: ClassVar[tuple[int, ...]] = (2, 4, 6, 8, 10, 12)

    # Default roll window: days before first notice date to start rolling
    DEFAULT_ROLL_DAYS: ClassVar[int] = 5

    def __init__(self, roll_days: int = DEFAULT_ROLL_DAYS) -> None:
        """Initialize calendar with roll window configuration.

        Args:
            roll_days: Number of business days before first notice to trigger roll.
        """
        self.roll_days = roll_days

    def build_symbol(self, root: str, month_code: str, year: int) -> str:
        """Build CME symbol from components.

        Args:
            root: Root symbol (e.g., "GC")
            month_code: Single letter month code (e.g., "J")
            year: Full year (e.g., 2026)

        Returns:
            Symbol string, e.g., "GCJ6"
        """
        year_digit = year % 10
        return f"{root}{month_code}{year_digit}"

    def build_instrument(self, contract: FuturesContract) -> str:
        """Build full instrument string for Rithmic.

        Args:
            contract: FuturesContract instance

        Returns:
            Instrument string, e.g., "GCJ6:COMEX"
        """
        return contract.instrument

    def calculate_expiry(self, month_code: str, year: int) -> date:
        """Calculate Last Trade Date for a GC contract.

        GC Last Trade Date = 3rd-to-last business day of month PRIOR to contract month.

        Args:
            month_code: Contract month code (e.g., "J" for April)
            year: Contract year

        Returns:
            Last trading date
        """
        contract_month = self.MONTH_CODE_TO_NUM[month_code]

        # Get the prior month
        if contract_month == 1:
            prior_month = 12
            prior_year = year - 1
        else:
            prior_month = contract_month - 1
            prior_year = year

        # Find last day of prior month
        if prior_month == 12:
            last_day = date(prior_year, 12, 31)
        else:
            last_day = date(prior_year, prior_month + 1, 1) - timedelta(days=1)

        # Find 3rd-to-last business day
        return self._nth_last_business_day(last_day, 3)

    def calculate_first_notice(self, month_code: str, year: int) -> date:
        """Calculate First Notice Date for a GC contract.

        First Notice Date = last business day of month two months prior to contract month.

        Args:
            month_code: Contract month code (e.g., "J" for April)
            year: Contract year

        Returns:
            First notice date
        """
        contract_month = self.MONTH_CODE_TO_NUM[month_code]

        # Get two months prior
        prior_month = contract_month - 2
        prior_year = year
        if prior_month <= 0:
            prior_month += 12
            prior_year -= 1

        # Find last day of that month
        if prior_month == 12:
            last_day = date(prior_year, 12, 31)
        else:
            last_day = date(prior_year, prior_month + 1, 1) - timedelta(days=1)

        # Find last business day
        return self._nth_last_business_day(last_day, 1)

    def _nth_last_business_day(self, from_date: date, n: int) -> date:
        """Find the nth-to-last business day ending on or before from_date.

        Args:
            from_date: Starting date (typically last day of month)
            n: Which business day from the end (1 = last, 2 = 2nd-to-last, etc.)

        Returns:
            The nth-to-last business day
        """
        current = from_date
        count = 0

        while count < n:
            if self._is_business_day(current):
                count += 1
                if count == n:
                    return current
            current -= timedelta(days=1)

        return current

    def _is_business_day(self, d: date) -> bool:
        """Check if date is a business day (not weekend or US holiday).

        Note: This is a simplified check. For production, integrate with
        a proper holiday calendar (e.g., pandas_market_calendars).
        """
        # Weekend check
        if d.weekday() >= 5:
            return False

        # US market holidays (simplified - major holidays only)
        # For production, use a proper holiday calendar
        holidays = self._get_us_holidays(d.year)
        return d not in holidays

    def _get_us_holidays(self, year: int) -> set[date]:
        """Get US market holidays for a given year.

        Simplified set of major holidays. For production, use pandas_market_calendars.
        """
        holidays = set()

        # New Year's Day (observed)
        nyd = date(year, 1, 1)
        if nyd.weekday() == 6:  # Sunday
            holidays.add(date(year, 1, 2))
        elif nyd.weekday() == 5:  # Saturday
            holidays.add(date(year - 1, 12, 31))
        else:
            holidays.add(nyd)

        # MLK Day - 3rd Monday of January
        holidays.add(self._nth_weekday(year, 1, 0, 3))

        # Presidents Day - 3rd Monday of February
        holidays.add(self._nth_weekday(year, 2, 0, 3))

        # Good Friday (approximate - 2 days before Easter Sunday)
        easter = self._easter_sunday(year)
        holidays.add(easter - timedelta(days=2))

        # Memorial Day - last Monday of May
        holidays.add(self._last_weekday(year, 5, 0))

        # Juneteenth (observed) - June 19
        juneteenth = date(year, 6, 19)
        if juneteenth.weekday() == 6:
            holidays.add(date(year, 6, 20))
        elif juneteenth.weekday() == 5:
            holidays.add(date(year, 6, 18))
        else:
            holidays.add(juneteenth)

        # Independence Day (observed)
        july4 = date(year, 7, 4)
        if july4.weekday() == 6:
            holidays.add(date(year, 7, 5))
        elif july4.weekday() == 5:
            holidays.add(date(year, 7, 3))
        else:
            holidays.add(july4)

        # Labor Day - 1st Monday of September
        holidays.add(self._nth_weekday(year, 9, 0, 1))

        # Thanksgiving - 4th Thursday of November
        holidays.add(self._nth_weekday(year, 11, 3, 4))

        # Christmas (observed)
        xmas = date(year, 12, 25)
        if xmas.weekday() == 6:
            holidays.add(date(year, 12, 26))
        elif xmas.weekday() == 5:
            holidays.add(date(year, 12, 24))
        else:
            holidays.add(xmas)

        return holidays

    def _nth_weekday(self, year: int, month: int, weekday: int, n: int) -> date:
        """Find the nth occurrence of a weekday in a month.

        Args:
            year: Year
            month: Month (1-12)
            weekday: Day of week (0=Monday, 6=Sunday)
            n: Which occurrence (1=first, 2=second, etc.)
        """
        first_day = date(year, month, 1)
        first_weekday = first_day.weekday()

        # Days until first occurrence of target weekday
        days_until = (weekday - first_weekday) % 7

        # Add weeks for nth occurrence
        target_day = 1 + days_until + (n - 1) * 7

        return date(year, month, target_day)

    def _last_weekday(self, year: int, month: int, weekday: int) -> date:
        """Find the last occurrence of a weekday in a month."""
        # Start from last day of month
        if month == 12:
            last_day = date(year, 12, 31)
        else:
            last_day = date(year, month + 1, 1) - timedelta(days=1)

        # Walk back to find the weekday
        days_back = (last_day.weekday() - weekday) % 7
        return last_day - timedelta(days=days_back)

    def _easter_sunday(self, year: int) -> date:
        """Calculate Easter Sunday using the Anonymous Gregorian algorithm."""
        a = year % 19
        b = year // 100
        c = year % 100
        d = b // 4
        e = b % 4
        f = (b + 8) // 25
        g = (b - f + 1) // 3
        h = (19 * a + b - d - g + 15) % 30
        i = c // 4
        k = c % 4
        ll = (32 + 2 * e + 2 * i - h - k) % 7
        m = (a + 11 * h + 22 * ll) // 451
        month = (h + ll - 7 * m + 114) // 31
        day = ((h + ll - 7 * m + 114) % 31) + 1
        return date(year, month, day)

    def get_contract(self, month_code: str, year: int) -> FuturesContract:
        """Create a FuturesContract for the given month and year.

        Args:
            month_code: Contract month code (e.g., "J")
            year: Contract year

        Returns:
            FuturesContract instance
        """
        symbol = self.build_symbol(self.ROOT, month_code, year)
        expiry = self.calculate_expiry(month_code, year)
        first_notice = self.calculate_first_notice(month_code, year)

        return FuturesContract(
            symbol=symbol,
            root=self.ROOT,
            month_code=month_code,
            year=year,
            exchange=self.EXCHANGE,
            expiry_date=expiry,
            first_notice_date=first_notice,
        )

    def get_front_month(self, as_of: date) -> FuturesContract:
        """Get the active front-month contract for a given date.

        The front month is the nearest contract that hasn't reached its
        first notice date yet.

        Args:
            as_of: Reference date

        Returns:
            Active front-month contract
        """
        # Start searching from current month
        year = as_of.year
        month = as_of.month

        # Find the next GC contract month
        for _ in range(12):  # Max 12 iterations to find next contract
            # Find next even month
            if month not in self.GC_CONTRACT_MONTHS:
                # Find next even month
                for m in self.GC_CONTRACT_MONTHS:
                    if m > month:
                        month = m
                        break
                else:
                    # Wrap to next year
                    month = self.GC_CONTRACT_MONTHS[0]
                    year += 1

            month_code = self.NUM_TO_MONTH_CODE[month]
            contract = self.get_contract(month_code, year)

            # Check if this contract is still active (before first notice)
            if as_of < contract.first_notice_date:
                return contract

            # Move to next contract month
            idx = self.GC_CONTRACT_MONTHS.index(month)
            if idx == len(self.GC_CONTRACT_MONTHS) - 1:
                month = self.GC_CONTRACT_MONTHS[0]
                year += 1
            else:
                month = self.GC_CONTRACT_MONTHS[idx + 1]

        # Fallback (shouldn't reach here)
        raise ValueError(f"Could not find front month contract for {as_of}")

    def get_next_contract(self, contract: FuturesContract) -> FuturesContract:
        """Get the next contract after the given one.

        Args:
            contract: Current contract

        Returns:
            Next contract in the series
        """
        current_month = self.MONTH_CODE_TO_NUM[contract.month_code]
        idx = self.GC_CONTRACT_MONTHS.index(current_month)

        if idx == len(self.GC_CONTRACT_MONTHS) - 1:
            # December -> February next year
            next_month = self.GC_CONTRACT_MONTHS[0]
            next_year = contract.year + 1
        else:
            next_month = self.GC_CONTRACT_MONTHS[idx + 1]
            next_year = contract.year

        next_month_code = self.NUM_TO_MONTH_CODE[next_month]
        return self.get_contract(next_month_code, next_year)

    def days_until_roll(self, as_of: date) -> int:
        """Calculate days remaining before roll window begins.

        Args:
            as_of: Reference date

        Returns:
            Days until roll window starts. Negative if already in roll window.
        """
        front = self.get_front_month(as_of)
        roll_start = self._subtract_business_days(front.first_notice_date, self.roll_days)
        return (roll_start - as_of).days

    def should_roll(self, as_of: date) -> bool:
        """Check if we should roll to the next contract.

        Returns True if within the roll window (roll_days before first notice).

        Args:
            as_of: Reference date

        Returns:
            True if within roll window
        """
        return self.days_until_roll(as_of) <= 0

    def _subtract_business_days(self, from_date: date, days: int) -> date:
        """Subtract business days from a date.

        Args:
            from_date: Starting date
            days: Number of business days to subtract

        Returns:
            Resulting date
        """
        current = from_date
        remaining = days

        while remaining > 0:
            current -= timedelta(days=1)
            if self._is_business_day(current):
                remaining -= 1

        return current

    def get_contract_chain(self, as_of: date, count: int = 4) -> list[FuturesContract]:
        """Get a chain of upcoming contracts.

        Args:
            as_of: Reference date
            count: Number of contracts to return

        Returns:
            List of contracts starting from front month
        """
        contracts = []
        current = self.get_front_month(as_of)

        for _ in range(count):
            contracts.append(current)
            current = self.get_next_contract(current)

        return contracts

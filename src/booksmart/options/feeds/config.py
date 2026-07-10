"""Configuration for options feeds."""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from pydantic import Field
from pydantic_settings import BaseSettings


# Rithmic option product codes for COMEX Gold (GCM6 and similar roots).
# Discovered via RTrader Pro's Product dropdown — listed instruments returned by
# RequestGetInstrumentByUnderlying will carry one of these as their product_code.
#
# OG - COMEX Gold Options (monthly, 3rd-Friday expiration)
#
# Weekly product codes exist, but BookSmart currently treats monthly OG options
# as the supported canonical symbol policy until weekly symbology can be
# specified and regression-tested with confidence across live feed + UOA paths.
DEFAULT_GC_OPTION_PRODUCTS: list[str] = [
    "OG",
]


# Weekly full-size COMEX Gold option product codes (live-probed 2026-06-04).
# Friday (OG1-OG5) plus the Mon/Tue/Wed/Thu families (G{w}M / G{w}T / G{w}W /
# G{w}R for weeks 1-5). Out of scope: micro weeklies, the L01-L31 dailies, and
# ECG* event contracts. Override via RITHMIC_WEEKLY_OPTION_PRODUCTS.
DEFAULT_GC_WEEKLY_OPTION_PRODUCTS: list[str] = [
    "OG1",
    "OG2",
    "OG3",
    "OG4",
    "OG5",
    "G1M",
    "G2M",
    "G3M",
    "G4M",
    "G5M",
    "G1T",
    "G2T",
    "G3T",
    "G4T",
    "G5T",
    "G1W",
    "G2W",
    "G3W",
    "G4W",
    "G5W",
    "G1R",
    "G2R",
    "G3R",
    "G4R",
    "G5R",
]


# CME month codes for GC options symbology
MONTH_CODES = {
    1: "F",  # January
    2: "G",  # February
    3: "H",  # March
    4: "J",  # April
    5: "K",  # May
    6: "M",  # June
    7: "N",  # July
    8: "Q",  # August
    9: "U",  # September
    10: "V",  # October
    11: "X",  # November
    12: "Z",  # December
}

# Reverse lookup: code -> month
CODE_TO_MONTH = {v: k for k, v in MONTH_CODES.items()}


def resolve_option_year(year_digit: int, as_of: date | None = None) -> int:
    """Resolve a 1-digit CME option year into a full year."""
    reference = as_of or date.today()
    decade = (reference.year // 10) * 10
    year = decade + year_digit
    if year < reference.year:
        year += 10
    return year


def get_third_friday(year: int, month: int) -> date:
    """Return the third Friday for the given month."""
    first_day = date(year, month, 1)
    days_until_friday = (4 - first_day.weekday()) % 7
    first_friday = first_day + timedelta(days=days_until_friday)
    return first_friday + timedelta(days=14)


def expiry_datetime_utc(
    expiration: date,
    local_time: str = "12:30",
    tz_name: str = "America/Chicago",
) -> datetime:
    """Build the exchange-local expiry wall-time as a tz-aware UTC datetime.

    Options terminate at a local exchange time (12:30 America/Chicago for GC),
    not midnight UTC. Anchoring to the local wall time (DST-aware via
    ``zoneinfo``) keeps a 0DTE contract's time-to-expiry > 0 during the session
    so greeks (and GEX) stay non-zero instead of collapsing to zero all day.

    Args:
        expiration: Expiration calendar date.
        local_time: Local termination time as ``"HH:MM"``.
        tz_name: IANA timezone name for the exchange.

    Returns:
        The expiry instant converted to UTC.
    """
    hour_str, _, minute_str = local_time.partition(":")
    local_dt = datetime(
        expiration.year,
        expiration.month,
        expiration.day,
        int(hour_str),
        int(minute_str or 0),
        tzinfo=ZoneInfo(tz_name),
    )
    return local_dt.astimezone(timezone.utc)


def resolve_option_expiration(
    month: int,
    year_digit: int,
    as_of: date | None = None,
) -> date:
    """Resolve the monthly OG expiration date from month + year digit."""
    year = resolve_option_year(year_digit, as_of=as_of)
    return get_third_friday(year, month)


# Weekly family -> ISO weekday (Mon=0 .. Sun=6). The Friday families (``OG{w}``)
# expire Friday; the Mon/Tue/Wed/Thu families are ``G{w}M/T/W/R``.
_WEEKLY_WEEKDAY = {"M": 0, "T": 1, "W": 2, "R": 3}


def _weekly_expiry_weekday(symbol: str) -> int:
    """Return the ISO weekday a weekly option family settles on.

    ``OG{w}`` Friday families -> Friday (4); ``G{w}{D}`` -> the D letter's
    weekday. Reads the family off the 5-char root of the spaced symbol.
    """
    root = symbol.split(" ", 1)[0] if " " in symbol else symbol[:5]
    product = root[:-2]  # strip the month code + year digit
    if product.startswith("OG"):
        return 4  # Friday
    return _WEEKLY_WEEKDAY.get(product[-1], 4)


def weekly_expiry_date(
    symbol: str,
    month: int,
    year_digit: int,
    week: int | None,
    as_of: date | None = None,
) -> date:
    """Exact weekly-option expiry date: the nth-week weekday of the contract month.

    Anchors to ``parse_option_symbol``'s week + family instead of the monthly
    third-Friday heuristic. A week index that overflows the month (e.g. a 5th
    Friday that does not exist) rolls back to the last present occurrence.
    """
    import calendar as _calendar

    year = resolve_option_year(year_digit, as_of=as_of)
    weekday = _weekly_expiry_weekday(symbol)
    n = week or 1
    first = date(year, month, 1)
    offset = (weekday - first.weekday()) % 7
    day = 1 + offset + (n - 1) * 7
    last_day = _calendar.monthrange(year, month)[1]
    while day > last_day:
        day -= 7
    return date(year, month, day)


def resolve_option_expiry_datetime(
    symbol: str,
    parsed: dict,
    local_time: str = "12:30",
    tz_name: str = "America/Chicago",
    as_of: date | None = None,
) -> datetime:
    """Resolve an option's expiry instant from its parsed components.

    Weeklies use the exact nth-week weekday computation; monthlies use the
    third-Friday rule. Both anchor to the exchange-local termination wall time.
    """
    if parsed.get("is_weekly"):
        exp_date = weekly_expiry_date(
            symbol,
            int(parsed["month"]),
            int(parsed["year_digit"]),
            parsed.get("week"),
            as_of=as_of,
        )
    else:
        exp_date = resolve_option_expiration(
            int(parsed["month"]), int(parsed["year_digit"]), as_of=as_of
        )
    return expiry_datetime_utc(exp_date, local_time, tz_name)


def _gc_options_spec():
    """Return the GC :class:`RithmicOptionsSpec` (lazy import avoids a cycle)."""
    from ...products.gc import GC

    return GC.options


def _default_options_underlying_contract() -> str:
    """Δ1: default the options underlying contract to GC's active front month.

    Replaces the stale ``"GCM6"`` literal (an expired contract). The
    ``RITHMIC_OPTIONS_UNDERLYING_CONTRACT`` env override still wins.
    """
    from ...products.gc import GC

    return GC.calendar.get_front_month(date.today()).symbol


class RithmicOptionsConfig(BaseSettings):
    """Configuration for RithmicOptionsFeed.

    Loads the live Rithmic/NATS options root symbol, connection settings,
    and discovery filters from `RITHMIC_*` environment variables.
    Provider selection and OIC credentials are owned separately by
    `booksmart.config.OptionsConfig`.
    """

    # Rithmic connection (reuses existing RITHMIC_* env vars)
    user: str = ""
    password: str = ""
    system: str = "Rithmic Paper Trading"
    gateway: str = "capetown"
    app_name: str = "booksmart"
    app_version: str = "1.0.0"

    # FCM/IB identity
    fcm_id: str = "Rithmic"
    ib_id: str = "Rithmic"

    # Options-specific settings shared by the live feed and legacy tests.
    # `underlying` is the product root used when subscribing to a chain;
    # `options_underlying_contract` below is the specific futures contract
    # used for Rithmic instrument discovery.
    underlying: str = Field(default_factory=lambda: _gc_options_spec().underlying)
    exchange: str = Field(default_factory=lambda: _gc_options_spec().exchange)
    strike_range_pct: float = 0.15  # legacy ±% filter, superseded by strike_band_dollars
    expirations_months: int = 3  # next N monthly expirations (used only for legacy flow)
    risk_free_rate: float = 0.05  # for greeks computation

    # Exchange-local option termination wall time (DST-aware via zoneinfo). GC
    # options expire at 12:30 America/Chicago; anchoring expiry here keeps 0DTE
    # contracts at time-to-expiry > 0 intraday so greeks/GEX stay non-zero.
    expiry_local_time: str = Field(
        default_factory=lambda: _gc_options_spec().expiry_local_time,
        validation_alias="RITHMIC_EXPIRY_LOCAL_TIME",
    )
    expiry_timezone: str = Field(
        default_factory=lambda: _gc_options_spec().expiry_timezone,
        validation_alias="RITHMIC_EXPIRY_TIMEZONE",
    )

    # Strike intervals (legacy formula-based symbology, kept for tests)
    strike_interval_near: float = Field(
        default_factory=lambda: _gc_options_spec().strike_interval_near
    )
    strike_interval_far: float = Field(
        default_factory=lambda: _gc_options_spec().strike_interval_far
    )
    near_atm_threshold: float = 0.05

    # ── Discovery-based options chain (RequestGetInstrumentByUnderlying) ──
    # The specific futures contract the options settle into.
    # Rithmic's ticker plant wants the full contract code (e.g. "GCM6"), not
    # the product root ("GC"). Override via RITHMIC_OPTIONS_UNDERLYING_CONTRACT.
    # Δ1: the no-env default derives from GC's active front month (was the stale
    # literal "GCM6"); env override still wins.
    options_underlying_contract: str = Field(
        default_factory=_default_options_underlying_contract,
        validation_alias="RITHMIC_OPTIONS_UNDERLYING_CONTRACT",
    )

    # Absolute dollar band around spot — keep strikes within [spot-band, spot+band].
    strike_band_dollars: float = 200.0

    # Drop monthly instruments expiring further out than this many calendar days.
    max_days_to_expiry: int = 75

    # Weekly chains live close to expiry; subscribe only within this many
    # calendar days (applied per-product to weekly_option_products).
    weekly_max_days_to_expiry: int = 14

    # Allow-list of monthly Rithmic product codes. Only instruments whose
    # product_code is in this list (or weekly_option_products) are subscribed.
    option_products: list[str] = Field(default_factory=lambda: list(DEFAULT_GC_OPTION_PRODUCTS))

    # Allow-list of weekly Rithmic product codes (Friday + Mon/Tue/Wed/Thu).
    weekly_option_products: list[str] = Field(
        default_factory=lambda: list(DEFAULT_GC_WEEKLY_OPTION_PRODUCTS)
    )

    # Connection tuning
    connect_timeout: float = 10.0
    reconnect_base_delay: float = 1.0
    reconnect_max_delay: float = 60.0

    # Snapshot aggregation
    snapshot_debounce_ms: int = 100  # aggregate updates within this window

    # Spot-price staleness window (seconds). A snapshot built from a spot older
    # than this is tagged ``spot_source="stale"`` and the cached spot is
    # invalidated so the pipeline skips the cycle instead of pricing GEX off a
    # frozen spot. Threaded in from the locked ``OptionsConfig.spot_stale_seconds``
    # (env ``OPTIONS_SPOT_STALE_SECONDS``) by the feed factory; this default only
    # applies to direct ``RithmicOptionsConfig()`` construction (e.g. tests).
    spot_stale_seconds: float = 300.0

    model_config = {"env_prefix": "RITHMIC_"}


def build_option_symbol(
    month: int,
    year: int,
    option_type: str,
    strike: float,
) -> str:
    """Build CME GC option symbol.

    Format: OG{month_code}{year_digit}{C/P}{strike}

    Examples:
        - OGJ6C2800 = April 2026 Gold Call, strike $2800
        - OGM6P2600 = June 2026 Gold Put, strike $2600

    Args:
        month: Expiration month (1-12)
        year: Expiration year (e.g., 2026)
        option_type: "C" for call, "P" for put
        strike: Strike price (will be formatted as integer)

    Returns:
        CME option symbol string
    """
    month_code = MONTH_CODES[month]
    year_digit = year % 10
    strike_int = int(strike)
    return f"OG{month_code}{year_digit}{option_type.upper()}{strike_int}"


def parse_option_symbol(symbol: str) -> dict | None:
    """Parse a supported CME GC option symbol into components.

    Accepts three forms, all yielding the same additive shape:
      * monthly spaced form ``"OGQ6 C2650"`` (4-char root ``OG`` + month code
        + year digit) and the legacy compact form ``"OGJ6C2800"``;
      * weekly spaced form ``"OG1M6 P5755"`` / ``"G1RM6 C3250"`` (5-char root
        = product + month code + year digit), where ``OG{w}`` is the Friday
        family and ``G{w}{D}`` the Mon/Tue/Wed/Thu families.

    Weekly roots are only recognised in the spaced live form; the compact form
    stays monthly-only.

    Args:
        symbol: CME option symbol (e.g., "OGQ6 C2650", "OGJ6C2800",
            "G1RM6 C3250", "OG1M6 P5755")

    Returns:
        Dict with month, year_digit, option_type, strike, is_weekly, week
        (week is None for monthly roots), or None if invalid.
    """
    if " " in symbol:
        root_token, _, strike_token = symbol.partition(" ")
        type_field = strike_token[:1]
        strike_field = strike_token[1:]
        # A 5-char first token is a weekly root (product + month code + year).
        is_weekly = len(root_token) == 5
        if not is_weekly:
            # Monthly spaced root must be exactly OG + month code + year digit.
            if len(root_token) != 4 or not root_token.startswith("OG"):
                return None
    else:
        if not symbol.startswith("OG") or len(symbol) < 6:
            return None
        root_token = symbol[:4]
        type_field = symbol[4:5]
        strike_field = symbol[5:]
        is_weekly = False

    try:
        # Month code and year digit are the last two characters of the root
        # for every form; weekly roots prepend a 3-char product code.
        month_code = root_token[-2]
        year_digit = int(root_token[-1])
        option_type = type_field

        if month_code not in CODE_TO_MONTH:
            return None
        if option_type not in ("C", "P"):
            return None

        week: int | None = None
        if is_weekly:
            product = root_token[:-2]
            # Week digit: OG{w} Friday family -> product[2]; G{w}{D} -> product[1].
            week_char = product[2] if product.startswith("OG") else product[1]
            week = int(week_char)

        strike = int(strike_field)

        return {
            "month": CODE_TO_MONTH[month_code],
            "year_digit": year_digit,
            "option_type": "CALL" if option_type == "C" else "PUT",
            "strike": float(strike),
            "is_weekly": is_weekly,
            "week": week,
        }
    except (ValueError, IndexError):
        return None


def calculate_strike_range(
    spot_price: float,
    range_pct: float = 0.15,
    interval_near: float = 10.0,
    interval_far: float = 50.0,
    near_threshold: float = 0.05,
) -> list[float]:
    """Calculate strikes within ±range_pct of spot.

    Uses finer intervals near ATM and coarser intervals far OTM.

    Args:
        spot_price: Current underlying price
        range_pct: Percentage range (e.g., 0.15 for ±15%)
        interval_near: Strike interval near ATM
        interval_far: Strike interval far OTM
        near_threshold: Threshold for "near ATM" (fraction of spot)

    Returns:
        Sorted list of strike prices
    """
    low = spot_price * (1 - range_pct)
    high = spot_price * (1 + range_pct)
    near_low = spot_price * (1 - near_threshold)
    near_high = spot_price * (1 + near_threshold)

    strikes = set()

    # Near ATM: use fine interval
    strike = int(near_low / interval_near) * interval_near
    while strike <= near_high:
        if low <= strike <= high:
            strikes.add(strike)
        strike += interval_near

    # Far OTM (below near range): use coarse interval
    strike = int(low / interval_far) * interval_far
    while strike < near_low:
        if low <= strike <= high:
            strikes.add(strike)
        strike += interval_far

    # Far OTM (above near range): use coarse interval
    strike = (int(near_high / interval_far) + 1) * interval_far
    while strike <= high:
        strikes.add(strike)
        strike += interval_far

    return sorted(strikes)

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
from typing import ClassVar, Mapping, Sequence
from zoneinfo import ZoneInfo

from ..core.contract_calendar import NUM_TO_MONTH_CODE, ContractCalendar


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
    # NOTE: ``holidays`` is the ``CME_HOLIDAYS_2026`` table (concrete 2026 dates)
    # for ALL products — GC/ES/NQ share it. It only covers the 2026 calendar year;
    # a multi-year run must extend it. (Contract-expiry holiday math is separate:
    # ``ContractCalendar._get_us_holidays`` computes the US market holiday set per
    # year for the equity third-Friday roll-back.)
    holidays: Sequence[date]
    holiday_names: Mapping[date, str] = field(default_factory=dict)
    extra_breaks: tuple[tuple[time, time], ...] = ()
    # NYSE cash session (open, close) in ``tz``; the mech calendar facts read its close.
    cash_session: tuple[time, time] | None = None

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

    def market_phase(self, now_utc: datetime | None = None) -> str:
        """``"open"`` / ``"break"`` / ``"closed"`` — the tristate the wire carries.

        #112 (ruled D123): a scheduled halt must not render as MARKET CLOSED. That
        alarm tells the trader to stop trusting the page, and the 16:15-16:30 ET
        equity-futures break fires five times a week on ES and NQ with nothing to
        act on — an alarm that routine becomes wallpaper before the day it matters.

        Derived from the two predicates already above so the exchange calendar
        stays in ONE place: ``get_closure_reason`` returns a dict for the extended
        closures (holiday, weekend) and ``None`` for a routine break, which is
        exactly the line this needs. Both ``daily_break`` and ``extra_breaks``
        fall through to that ``None`` and are therefore ``"break"``.
        """
        now = self._coerce_utc(now_utc)
        if self.is_open(now):
            return "open"
        return "closed" if self.get_closure_reason(now) is not None else "break"

    def break_resumes_at(self, now_utc: datetime | None = None) -> datetime | None:
        """UTC instant the CURRENT scheduled break ends, or ``None`` outside one.

        The client's "resumes 16:30 ET" line reads this rather than owning a clock:
        a second copy of the break windows in the frontend is how #112 gets
        re-reported a third time (D123).
        """
        now = self._coerce_utc(now_utc)
        if self.market_phase(now) != "break":
            return None
        now_et = now.astimezone(self.tz)
        current = now_et.time()
        for _start, end in (self.daily_break, *self.extra_breaks):
            if _start <= current < end:
                return datetime.combine(now_et.date(), end, tzinfo=self.tz).astimezone(
                    timezone.utc
                )
        return None

    def open_since(self, now_utc: datetime | None = None) -> datetime | None:
        """UTC instant the CURRENT continuous open run began, or ``None`` if shut.

        The counterpart to ``break_resumes_at``, and it lives here for the same
        reason: a second copy of the break windows somewhere else is how the
        calendar drifts. #150 needs it because the stale-feed gate is a single
        instantaneous sample of tick age taken at a slot boundary, while a
        scheduled break leaves the tape legitimately silent for its whole
        length. Without this the first slot after every break is declined.

        Returns the latest reopen edge at or before ``now``. The edges are the
        session open and the end of each break window, which are the only ways
        a run can start.

        Known limit, and it is larger than it looks. A full-day holiday has no
        edge in that set AND every edge falling on it is rejected by ``is_open``,
        so on the day AFTER one this returns ``None`` from 00:00 exchange-local
        until that day's first surviving edge: 16:30 on a product with the
        equity halt, 18:00 without it. The scan only reaches yesterday, which is
        why it does not find the edge before the holiday.

        ``None`` disables the caller's exemption, so the gate stays armed rather
        than going quiet. That is the safe direction, and there is no legitimate
        silence in those hours anyway. Affects the 6 holidays whose next open day
        is not a Sunday; the other 3 fall on a Friday and the Sunday 18:00 edge
        covers them.
        """
        now = self._coerce_utc(now_utc)
        if not self.is_open(now):
            return None
        now_et = now.astimezone(self.tz)
        edges = (self.open, self.daily_break[1], *(end for _s, end in self.extra_breaks))
        candidates = [
            local
            for days_back in (0, 1)
            for edge in edges
            for local in (
                datetime.combine(now_et.date() - timedelta(days=days_back), edge, tzinfo=self.tz),
            )
            if local <= now_et and self.is_open(local)
        ]
        if not candidates:
            return None
        return max(candidates).astimezone(timezone.utc)


def expected_open_minutes(
    hours: MarketHoursSpec, start: datetime, end: datetime, now: datetime | None = None
) -> int:
    """Count minutes in ``[start, end)`` the exchange is open, per the product's own spec.

    ``now`` truncates the window: a minute that has not elapsed cannot hold a
    bar, and counting it reports a closed market as an outage.
    """
    if now is not None:
        end = min(end, now)
    minutes = 0
    cursor = start
    while cursor < end:
        if hours.is_open(cursor):
            minutes += 1
        cursor += timedelta(minutes=1)
    return minutes


class GCOptionSymbology:
    """Grammar object wrapping the GC option symbology + expiry helpers.

    Delegates verbatim to the module functions in
    ``booksmart.options.feeds.config`` — ``build_option_symbol`` /
    ``parse_option_symbol`` plus the six expiry helpers
    (``resolve_option_year``, ``get_third_friday``, ``expiry_datetime_utc``,
    ``resolve_option_expiration``, ``weekly_expiry_date``,
    ``resolve_option_expiry_datetime``). Those functions stay the single
    implementation (the feed still imports them directly); this object gives the
    :class:`RithmicOptionsSpec` a symbology handle. Imports are lazy so the
    ``products`` package keeps no ``options`` top-level dependency.
    """

    def build(self, month: int, year: int, option_type: str, strike: float) -> str:
        from ..options.feeds.config import build_option_symbol

        return build_option_symbol(month, year, option_type, strike)

    def parse(self, symbol: str) -> dict | None:
        from ..options.feeds.config import parse_option_symbol

        return parse_option_symbol(symbol)

    def resolve_year(self, year_digit: int, as_of: date | None = None) -> int:
        from ..options.feeds.config import resolve_option_year

        return resolve_option_year(year_digit, as_of=as_of)

    def third_friday(self, year: int, month: int) -> date:
        from ..options.feeds.config import get_third_friday

        return get_third_friday(year, month)

    def expiry_datetime_utc(
        self, expiration: date, local_time: str = "12:30", tz_name: str = "America/Chicago"
    ) -> datetime:
        from ..options.feeds.config import expiry_datetime_utc

        return expiry_datetime_utc(expiration, local_time, tz_name)

    def monthly_expiration(
        self, month: int, year_digit: int, as_of: date | None = None
    ) -> date:
        from ..options.feeds.config import resolve_option_expiration

        return resolve_option_expiration(month, year_digit, as_of=as_of)

    def weekly_expiry_date(
        self,
        symbol: str,
        month: int,
        year_digit: int,
        week: int | None,
        as_of: date | None = None,
    ) -> date:
        from ..options.feeds.config import weekly_expiry_date

        return weekly_expiry_date(symbol, month, year_digit, week, as_of=as_of)

    def resolve_expiry_datetime(
        self,
        symbol: str,
        parsed: dict,
        local_time: str = "12:30",
        tz_name: str = "America/Chicago",
        as_of: date | None = None,
    ) -> datetime:
        from ..options.feeds.config import resolve_option_expiry_datetime

        return resolve_option_expiry_datetime(
            symbol, parsed, local_time, tz_name, as_of=as_of
        )

    def candidate_monthly_contracts(self, calendar, today: date) -> list[str]:
        """Monthly OG codes to seed bridge discovery.

        The FIRST TWO calendar months whose OG termination
        (``calendar.calculate_option_expiry``) falls on or after ``today``.
        Discovered via ``getattr`` by
        ``NatsOptionsFeed._candidate_option_contracts``.

        The walk is over CALENDAR months and their option terminations, never
        over the GC futures chain. COMEX lists gold options on the serial
        months too, and the near-dated chain is usually one of them: on
        2026-08-24 it is OGU6, and September is not a GC futures month, so
        there is no GCU6 to derive it from. This is the same lesson
        ``EquityIndexOptionSymbology.candidate_monthly_contracts`` records for
        the ES serials.

        Replaces the feed's own derivation, which took the resolved futures
        contract and walked the active-month chain from it. With GCZ6 active
        that emitted OGZ6 and OGG7 at DTE 92 and 155, both past
        ``max_days_to_expiry`` 75, so every monthly instrument was pruned, no
        quote survived the ``not is_weekly`` predicate, and the engine omitted
        the MONTHLY bucket. See ``docs/gex-ladder-dark-buckets-2026-08-24.md``.
        """
        codes: list[str] = []
        year, month = today.year, today.month
        while len(codes) < 2:
            month_code = NUM_TO_MONTH_CODE[month]
            if calendar.calculate_option_expiry(month_code, year) >= today:
                codes.append(f"OG{month_code}{year % 10}")
            month += 1
            if month > 12:
                month, year = 1, year + 1
        return codes

    def settlement_contract(self, root: str, expiry: datetime, calendar) -> str:
        """The GC futures contract an option chain exercises into.

        The first contract in ``calendar.contract_months`` whose own OG chain
        terminates ON OR AFTER this option's expiry. COMEX lists gold options
        on the serial months too and no GCU6 or GCX6 exists to spell, so the
        root's own letter cannot be read (D-A1.1).

        Inclusive because a monthly settles into its own month: OGQ6
        terminates 2026-07-28 and exercises into GCQ6 (D-A1.3). Measured
        against ``calculate_option_expiry`` and never ``calculate_expiry``,
        which is a roll-style date, falls after the option termination, and is
        not the exchange last trading day.
        """
        target = expiry.date()
        year, month = target.year, target.month
        for _ in range(24):
            if month in calendar.contract_months:
                code = NUM_TO_MONTH_CODE[month]
                if calendar.calculate_option_expiry(code, year) >= target:
                    return calendar.get_contract(code, year).symbol
            month += 1
            if month > 12:
                month, year = 1, year + 1
        raise ValueError(f"no settlement contract for {root} expiring {target}")


class EquityIndexOptionSymbology:
    """CME equity-index (ES / NQ) options-on-futures symbology — DRAFT, probe-gated.

    Grammar (live Rithmic probe 2026-07-10, ``docs/es-nq-options-symbology-probe.md``)::

        {root}{monthCode}{yearDigit} {C|P}{strike}

    a SPACE before the C/P, an integer strike, month codes ``F G H J K M N Q U V X Z``
    (Jan…Dec), year = last digit. Full-size roots only — the micro roots (``MES`` /
    ``MNQ``) are intentionally NOT registered so micro prints are dropped from the
    E-mini UOA tap. The allowed roots are passed at construction (they mirror the
    owning :class:`RithmicOptionsSpec`'s ``monthly_roots`` / ``weekly_roots``), so a
    print whose product root is neither an ES/NQ full-size root nor a valid month
    code is rejected — GC (``OG``…) symbols therefore parse to ``None`` here.

    The WP7b UOA tap consumes ``parse`` (``NatsOptionsFeed._parse_symbol``) plus the
    de-gold strategy methods (``candidate_monthly_contracts`` discovery seeds,
    ``settlement_contract`` chain settlement — both getattr-discovered by the tap);
    the backfill seeder getattr-discovers ``resolve_expiry_datetime`` for replayed
    DTE (on the live path per-root expiry still comes from bridge discovery). The
    date rules are the operator-approved DRAFTS (2026-07-11); the empirical
    soak-lock against a live discovery reply is a market-open operator step
    (OPERATOR-TODO §B, hard stop 4).
    """

    _MONTH_CODE_TO_NUM: ClassVar[dict[str, int]] = {
        "F": 1, "G": 2, "H": 3, "J": 4, "K": 5, "M": 6,
        "N": 7, "Q": 8, "U": 9, "V": 10, "X": 11, "Z": 12,
    }

    def __init__(
        self,
        *,
        monthly_roots: Sequence[str],
        weekly_roots: Sequence[str],
        calendar: ContractCalendar | None = None,
        expiry_local_time: str = "15:00",
        expiry_timezone: str = "America/Chicago",
    ) -> None:
        self._monthly = frozenset(monthly_roots)
        self._weekly = frozenset(weekly_roots)
        # B3: expiry resolution needs the product calendar (holiday walk-backs)
        # and the spec walltime. ``None`` keeps parse-only construction legal
        # (bare tests); ``resolve_expiry_datetime`` raises loudly without it.
        self._calendar = calendar
        self._expiry_local_time = expiry_local_time
        self._expiry_timezone = expiry_timezone

    def parse(self, symbol: str) -> dict | None:
        """Parse a CME ES/NQ options-on-futures symbol into the standard shape.

        Returns the same dict shape as ``options.feeds.config.parse_option_symbol``
        (``month``, ``year_digit``, ``option_type`` as ``"CALL"``/``"PUT"``,
        ``strike``, ``is_weekly``, ``week``) or ``None`` for an unsupported symbol.
        """
        if " " not in symbol:
            return None
        root_token, _, strike_token = symbol.partition(" ")
        if len(root_token) < 3 or len(strike_token) < 2:
            return None

        type_field = strike_token[:1]
        strike_field = strike_token[1:]
        if type_field not in ("C", "P"):
            return None

        product = root_token[:-2]
        month_code = root_token[-2]
        year_char = root_token[-1]
        if month_code not in self._MONTH_CODE_TO_NUM:
            return None

        is_weekly = product in self._weekly
        if not is_weekly and product not in self._monthly:
            # Excludes micros (MES/MNQ) and any foreign root (e.g. GC's OG).
            return None

        try:
            year_digit = int(year_char)
            strike = int(strike_field)
        except ValueError:
            return None

        return {
            "month": self._MONTH_CODE_TO_NUM[month_code],
            "year_digit": year_digit,
            "option_type": "CALL" if type_field == "C" else "PUT",
            "strike": float(strike),
            "is_weekly": is_weekly,
            "week": self._week_of(product) if is_weekly else None,
        }

    @staticmethod
    def _week_of(product: str) -> int | None:
        """Week number carried by a weekly/daily root (``EW2``→2, ``QN3``→3,
        ``E1A``→1); ``None`` for a rootful weekly with no week digit (``EW``)."""
        for ch in product:
            if ch.isdigit():
                return int(ch)
        return None

    # Reverse month map for code emission (explicit literal — no comprehension
    # over the ClassVar inside the class body).
    _NUM_TO_MONTH_CODE: ClassVar[dict[int, str]] = {
        1: "F", 2: "G", 3: "H", 4: "J", 5: "K", 6: "M",
        7: "N", 8: "Q", 9: "U", 10: "V", 11: "X", 12: "Z",
    }

    def candidate_monthly_contracts(self, calendar, today: date) -> list[str]:
        """Monthly option codes to seed bridge discovery (council B1a de-gold).

        For each monthly root: the FIRST TWO calendar months whose
        holiday-adjusted third Friday (``calendar.calculate_expiry`` — walks
        back off holidays, Juneteenth-correct) is on/after ``today`` — the
        equity mirror of GC's [resolved, next] OG pair. ES/NQ monthlies list
        SERIAL + quarterly months, so codes come from the option-expiry walk,
        NOT the quarterly futures chain (a naive root+contract-month emission
        would emit ESU6/ESZ6 and skip the serials ESN6/ESQ6). Discovered via
        ``getattr`` by ``NatsOptionsFeed._candidate_option_contracts``. GC's
        symbology gained the same method on 2026-08-24, off its own OG
        termination rule, for exactly the serial-month reason recorded here.
        """
        codes: list[str] = []
        for root in sorted(self._monthly):
            year, month, found = today.year, today.month, 0
            while found < 2:
                month_code = self._NUM_TO_MONTH_CODE[month]
                if calendar.calculate_expiry(month_code, year) >= today:
                    codes.append(f"{root}{month_code}{year % 10}")
                    found += 1
                month += 1
                if month > 12:
                    month, year = 1, year + 1
        return codes

    def settlement_contract(self, root: str, expiry: datetime, calendar) -> str:
        """The futures contract an option chain settles into (council B1b).

        Monthly roots settle into the first quarterly future expiring ON/after
        the option — inclusive ``>=`` via ``get_front_month(expiry - 1 day)``
        (equity FND == expiry, and ``get_front_month`` keeps a contract while
        ``as_of < FND``): the quarterly ESU6 option settles the SAME-day-expiring
        ESU6 future; serials like ESN6 land on the next quarterly (no July
        future exists). Weekly/daily/EOM roots settle STRICTLY after —
        ``get_front_month(expiry)`` skips a future expiring the same date
        (EW3U6, 2026-09-18 → ESZ6; EWU6, 2026-09-30 → ESZ6). DRAFT expiry-week
        rule (operator decision 2026-07-11): soak-validated at market open — a
        root family that never streams means this family's rule must flip
        (OPERATOR-TODO §B). Called directly by
        ``NatsOptionsFeed._underlying_for_root``, which since D-A1.1 requires
        every symbology to implement it; GC has its own calendar rule.
        """
        product = root[:-2]
        if product in self._monthly:
            return calendar.get_front_month(expiry.date() - timedelta(days=1)).symbol
        return calendar.get_front_month(expiry.date()).symbol

    # Daily-family letter → weekday (Mon=0 … Thu=3); Friday families carry a
    # week digit instead of a letter and default to 4 below.
    _DAILY_WEEKDAY: ClassVar[dict[str, int]] = {"A": 0, "B": 1, "C": 2, "D": 3}

    @staticmethod
    def _last_day_of_month(year: int, month: int) -> date:
        if month == 12:
            return date(year, 12, 31)
        return date(year, month + 1, 1) - timedelta(days=1)

    def resolve_expiry_datetime(
        self,
        symbol: str,
        parsed: dict,
        local_time: str | None = None,
        tz_name: str | None = None,
        as_of: date | None = None,
    ) -> datetime:
        """Resolve a CME equity-index option's expiry instant (B3, replay path).

        Signature mirrors ``GCOptionSymbology.resolve_expiry_datetime`` so the
        backfill seeder's ``getattr`` discovery picks it up with NO seeder
        change. Date rules (operator-approved DRAFTS, 2026-07-11 — the
        empirical soak-lock vs a live discovery reply is a market-open operator
        step, OPERATOR-TODO §B):

        * monthly roots (``ES``/``NQ``)   -> 3rd Friday, holiday walk-back
          (``calculate_expiry`` — Juneteenth-correct, unlike GC's unadjusted
          ``get_third_friday``)
        * ``EW{n}`` / ``QN{n}`` weeklies  -> nth Friday of the month, walk back
          to the prior business day on holidays (2026-07-03 → 07-02)
        * ``EW`` / ``QN`` (week=None)     -> LAST business day of the month (EOM)
        * ``E{w}{A-D}`` dailies           -> nth occurrence of the letter's
          weekday (A=Mon … D=Thu; the letter is re-read from the symbol's root
          token because ``parsed`` does not carry it — the same trick as GC's
          ``_weekly_expiry_weekday``), walk back on holidays
        * year via the GC decade rule (``resolve_option_year``)

        OPERATOR-TODO (Q2 decision): a SINGLE 15:00 America/Chicago walltime
        serves ALL families. AM-settled monthlies (~8:30 CT SOQ) are mis-timed
        by ~6.5h in REPLAYED sub-day DTE only (the live tap takes expiry from
        bridge discovery) — future per-family walltime split if soak evidence
        demands it.
        """
        from ..options.feeds.config import expiry_datetime_utc, resolve_option_year

        cal = self._calendar
        if cal is None:
            raise ValueError(
                "EquityIndexOptionSymbology.resolve_expiry_datetime requires the "
                "product calendar — construct the symbology with calendar=..."
            )
        root_token = symbol.partition(" ")[0]
        product = root_token[:-2]
        month = int(parsed["month"])
        year = resolve_option_year(int(parsed["year_digit"]), as_of=as_of)

        if product in self._monthly:
            # Monthly: third Friday, holiday walk-back (Juneteenth-correct).
            exp_date = cal.calculate_expiry(self._NUM_TO_MONTH_CODE[month], year)
        else:
            week = parsed.get("week")
            if week is None:
                # EW/QN with no week digit: end-of-month — LAST business day.
                exp_date = self._last_day_of_month(year, month)
            else:
                weekday = self._DAILY_WEEKDAY.get(product[-1], 4)
                last = self._last_day_of_month(year, month)
                first_offset = (weekday - date(year, month, 1).weekday()) % 7
                day = 1 + first_offset + (int(week) - 1) * 7
                while day > last.day:
                    # Overflow (a 5th occurrence that does not exist) rolls
                    # back — mirrors GC's weekly_expiry_date.
                    day -= 7
                exp_date = date(year, month, day)
            while not cal._is_business_day(exp_date):
                # Holiday/weekend walk-back to the prior business day (e.g. the
                # observed 2026-07-03 Independence Day Friday → Thursday 07-02).
                exp_date -= timedelta(days=1)
        return expiry_datetime_utc(
            exp_date,
            local_time or self._expiry_local_time,
            tz_name or self._expiry_timezone,
        )


@dataclass(frozen=True)
class RithmicOptionsSpec:
    """Rithmic/GC arm of :data:`OptionsSpec` — today's GC fields verbatim.

    Field defaults reproduce the GC options facts, so
    ``OptionsConfig`` / ``RithmicOptionsConfig`` can spec-derive their
    defaults (env still wins) and stay byte-identical to the pre-refactor
    literals.
    """

    source: ClassVar[str] = "rithmic"

    underlying: str = "GC"
    exchange: str = "COMEX"
    monthly_roots: tuple[str, ...] = ("OG",)
    weekly_roots: tuple[str, ...] = ()
    # GC uses ``GCOptionSymbology`` (the default); the ES/NQ UOA source (§5.7)
    # carries an ``EquityIndexOptionSymbology``. Both expose ``.parse`` (the only
    # method the tap consumes).
    symbology: "GCOptionSymbology | EquityIndexOptionSymbology" = field(
        default_factory=GCOptionSymbology
    )
    expiry_local_time: str = "12:30"
    expiry_timezone: str = "America/Chicago"
    strike_interval_near: float = 10.0
    strike_interval_far: float = 50.0


@dataclass(frozen=True)
class CboeIndexOptionsSpec:
    """CBOE index-options arm of :data:`OptionsSpec`.

    A dataclass shape only — populated for ES/NQ and consumed by the CBOE
    adapter/feed factory in WP7b. GC never uses this arm.

    ``uoa_source`` is the two-source ES/NQ correction (§5.7): CBOE index chains
    are ANALYTICS ONLY; ES/NQ UOA comes from CME options-on-futures trade prints
    via the existing Rithmic bridge. A CBOE-arm product MAY therefore carry a
    :class:`RithmicOptionsSpec` describing that CME tap. ``None`` (GC and any
    analytics-only product) means no UOA tap. Additive WP1c follow-up landed
    inside WP7b — do NOT reopen WP1c.
    """

    source: ClassVar[str] = "cboe"

    underlying_symbol: str
    endpoint_path: str
    rth_only: bool
    translation: str = "additive"
    strike_band_pct: float = 0.04
    max_days_to_expiry: int = 45
    poll_minutes: int = 10
    uoa_source: "RithmicOptionsSpec | None" = None
    # WP7c dealer-flow profile grid half-width as a fraction of spot. gflows builds
    # its exposure profiles over 0.5x-1.5x spot, so the CBOE analytics path uses
    # 0.50 (0.5x-1.5x). The GC/Rithmic path keeps the engine's ±5% zero-gamma grid
    # (this field is unread there), so GC output stays byte-identical.
    profile_range: float = 0.50
    # Index options close at 16:15 ET, after the 16:00 cash close (mech-calendar plan P103).
    session_close_et: time = time(16, 15)


# Discriminated union (discriminator: the ``source`` ClassVar). The analytics
# source is the union arm; GC uses the Rithmic arm, ES/NQ the CBOE arm. A CBOE-arm
# product MAY additionally carry a Rithmic ``uoa_source`` (§5.7) — the arm no
# longer implies a single source per product.
OptionsSpec = RithmicOptionsSpec | CboeIndexOptionsSpec


@dataclass(frozen=True)
class ProductProse:
    """Per-product prose strings substituted into code-side prompt text.

    WP1d populated the two ``<frame>`` strings (rendered in
    ``PromptBuilder._format_frame``); WP4 adds the persona-noun fields +
    ``vocab_tokens`` (prompt pack §2.1). Each field is copied VERBATIM into one
    of the nine code-side persona sites; for GC every value reproduces today's
    bytes, so the parameterized render stays byte-identical (guarded by the
    golden prompt hashes + the WP4 byte-identity gate). The shared-specialist
    ``{{token}}`` literals are NOT ProductProse fields (pack §1.3, "no other new
    fields") — they live in ``prompt_builder._SPECIALIST_PROSE_TOKENS``.
    """

    frame_descriptor: str  # frame line 1 parenthetical (product descriptor)
    frame_tick_line: str  # frame line 2 body (tick size + values + unit)
    noun: str  # e.g. "gold futures (GC)" — sites 5, 6, 9
    noun_exchange: str  # e.g. "gold futures (GC, COMEX)" — site 1
    noun_hyphen: str  # e.g. "gold-futures (GC)" — sites 2, 7, 8
    vocab_tokens: tuple[str, ...]  # output_quality._MARKET_TOKENS union (§2.3)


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
    options: "OptionsSpec | None" = None  # WP1c
    prose: "ProductProse | None" = None  # frame (WP1d); persona strings (WP4)

    # Emission-decision H3 entry-distance gate (Plan 1). Placeholder 9999.0 (H3
    # effectively off) until a product's 5m drift rung is set from its regime CDF.
    emission_entry_distance_pts: float = 9999.0

    # Rows in one heatmap column, so the band is this many ticks either side of
    # the mid halved. Per product because how far resting size sits from the mid
    # is an instrument fact; measured per product in D514.
    heatmap_band_rows: int = 1024
    # Ticks per row, so the band reaches rows times this many ticks. Above 1 the
    # ticks sharing a row collapse at MAX and the tick an order sat on is not
    # recoverable, which is what buys the reach; D557.
    heatmap_price_per_row: int = 1

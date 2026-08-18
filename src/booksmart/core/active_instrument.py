"""Active Instrument Provider — single source of truth for the current trading instrument.

Resolution priority (highest first):
    1. ``RITHMIC_CONTRACT_OVERRIDE`` env var (operator escape hatch)
    2. Cached push answer from the C# bridge via :class:`NatsFeed`
       (``rithmic.front_month.{sym}.{exch}`` subscription, freshest answer)
    3. On-demand pull via ``NatsFeed.query_front_month()`` (async path only)
    4. ``NATS_INSTRUMENTS`` / ``RITHMIC_INSTRUMENTS`` env fallback —
       used at boot or during Rithmic maintenance window
    5. :class:`GCContractCalendar` local computation — final fallback for
       synthetic/replay modes that have no bridge

The sync :meth:`get_active_instrument` skips tier 3 (no async pull). Callers
that need to force a fresh answer should use :meth:`resolve_active_instrument_async`.

Auto-roll wiring: when :meth:`set_feed` is called, the provider registers a
listener on the feed's front-month subject. Cache updates that represent an
actual change (not the initial seed) fire the provider's own
``on_instrument_change(old, new)`` listeners — used by ``main.py`` to publish
a roll command to the bridge.
"""

from __future__ import annotations

import copy
import inspect
import logging
import os
from dataclasses import dataclass
from datetime import date, datetime, timezone
from typing import TYPE_CHECKING, Awaitable, Callable

from ..products.registry import get_product_by_root
from .contract_calendar import ContractCalendar, FuturesContract

if TYPE_CHECKING:
    from ..feeds.nats_feed import NatsFeed
    from ..products.base import ProductSpec

logger = logging.getLogger(__name__)


# ── Public types ───────────────────────────────────────────────────────────────


@dataclass
class ActiveInstrumentInfo:
    """Information about the currently active instrument."""

    instrument: str  # Full instrument string, e.g., "GCJ6:COMEX"
    symbol: str  # Symbol only, e.g., "GCJ6"
    exchange: str  # Exchange only, e.g., "COMEX"
    contract: FuturesContract  # Full contract details
    is_override: bool  # True if using manual override
    days_until_roll: int  # Days until roll window begins
    source: str  # "override" | "bridge_push" | "bridge_pull" | "env" | "calendar"


# Change-listener signature kept backwards compatible with existing callers.
InstrumentChangeListener = Callable[[str, str], Awaitable[None] | None]


# ── Helpers ────────────────────────────────────────────────────────────────────


def contract_symbol(instrument: str | None) -> str | None:
    """Strip the exchange suffix: ``"GCQ6:COMEX"`` -> ``"GCQ6"``.

    Both forms coexist by design — the orchestrator/context path carries the
    exchange-qualified instrument while event objects carry the bare contract —
    so any comparison ACROSS those two worlds must normalise both sides.
    Comparing them raw is not an error, it is a silent always-False that reads
    as "no events" (bug register S06; it is what blinded absorption, sweeps and
    large trades in B22).

    Deliberately does NOT reduce to the product root (``"GC"``): ``GCQ6`` and
    ``GCV6`` must stay distinct or the roll-contamination guard collapses.
    """
    if instrument is None:
        return None
    return instrument.split(":", 1)[0]


def _decode_decade(as_of_year: int, year_digit: int) -> int:
    """Pick the calendar year for a single-digit CME year code.

    Rithmic encodes the year as the last digit of the calendar year (e.g.
    "GCM6" = June 2026 *or* June 2036). We anchor to ``as_of_year`` and pick
    the decade that places the resulting year closest to it. This replaces
    the legacy ``2020 + year_digit`` hardcode which silently breaks in 2030.

    Examples:
        as_of_year=2026, digit=6 → 2026
        as_of_year=2029, digit=0 → 2030  (close-to-rollover, pick forward)
        as_of_year=2030, digit=9 → 2029  (just-past, pick backward)
    """
    decade_base = (as_of_year // 10) * 10
    candidate = decade_base + year_digit
    if candidate + 5 < as_of_year:
        candidate += 10
    elif candidate - 5 > as_of_year:
        candidate -= 10
    return candidate


def _parse_env_instrument(env_value: str, root_symbol: str) -> str | None:
    """Extract the first ``SYMBOL:EXCHANGE`` entry whose symbol starts with
    ``root_symbol`` from a comma-separated env var value. Returns ``None``
    if no match found."""
    for pair in env_value.split(","):
        pair = pair.strip()
        if ":" not in pair:
            continue
        symbol, _ = pair.split(":", 1)
        if symbol.startswith(root_symbol):
            return pair
    return None


# ── Provider ───────────────────────────────────────────────────────────────────


class ActiveInstrumentProvider:
    """Provides the authoritative active instrument for all runtime components.

    Usage::

        provider = ActiveInstrumentProvider.from_env()
        provider.set_feed(nats_feed)         # opt-in to bridge-driven resolution
        provider.on_instrument_change(callback)

        # Sync read — best-available cached answer, never blocks.
        instrument = provider.get_active_instrument()

        # Async read — forces a fresh pull through the bridge if cache empty.
        instrument = await provider.resolve_active_instrument_async()
    """

    def __init__(
        self,
        roll_days: int = 5,
        contract_override: str | None = None,
        root_symbol: str = "GC",
        exchange: str | None = None,
        calendar: ContractCalendar | None = None,
    ) -> None:
        # Calendar and exchange default to the registered product for
        # ``root_symbol`` (loud KeyError if unknown — never a gold fallback).
        if calendar is None or exchange is None:
            spec = get_product_by_root(root_symbol)
            if calendar is None:
                # Reuse the product's calendar, overriding only the roll window. A
                # shallow copy avoids mutating the shared spec calendar and works for
                # every calendar subclass regardless of constructor signature
                # (GCContractCalendar takes roll_days only; EquityIndexContractCalendar
                # needs root/exchange). Behaviour is a pure function of the calendar's
                # attributes, so GC stays byte-identical.
                calendar = copy.copy(spec.calendar)
                calendar.roll_days = roll_days
            if exchange is None:
                exchange = spec.exchange
        self._calendar = calendar
        self._override = contract_override or None
        self._root_symbol = root_symbol
        self._exchange = exchange
        self._listeners: list[InstrumentChangeListener] = []
        self._last_instrument: str | None = None
        self._confirmed_at: datetime | None = None

        self._feed: "NatsFeed | None" = None

    # ── Construction ────────────────────────────────────────────────────────

    @classmethod
    def from_active_spec(cls, spec: "ProductSpec") -> "ActiveInstrumentProvider":
        """Build the provider bound to the profile-resolved active ``ProductSpec``.

        The root / exchange / calendar all come from ``spec`` (the product named by
        ``BOOKSMART_PROFILE``), so ES/NQ resolve their OWN instrument instead of
        silently inheriting GC. ``RITHMIC_ROLL_DAYS`` / ``RITHMIC_CONTRACT_OVERRIDE``
        still read from env; a NON-BLANK ``RITHMIC_ROOT_SYMBOL`` that disagrees with
        the profile product is REJECTED loudly (a blank one is ignored — the profile
        product wins). For a GC profile this reduces to ``root_symbol="GC"`` — the
        exact construction ``from_env`` used before, so GC stays byte-identical.
        """
        explicit_root = (os.getenv("RITHMIC_ROOT_SYMBOL") or "").strip()
        if explicit_root and explicit_root != spec.root_symbol:
            raise ValueError(
                f"RITHMIC_ROOT_SYMBOL={explicit_root!r} disagrees with the "
                f"BOOKSMART_PROFILE product root {spec.root_symbol!r} "
                f"(product={spec.product_id!r}). Leave RITHMIC_ROOT_SYMBOL blank to "
                f"use the profile, or set it to {spec.root_symbol!r}."
            )
        override = os.getenv("RITHMIC_CONTRACT_OVERRIDE") or None
        if override:
            # C2: validate + normalize the override against the profile product.
            # A wrong-exchange or wrong-root override (a GCQ6 under an ES
            # profile is exchange-wrong by implication) is REJECTED loudly; a
            # suffix-less one is normalized to SYMBOL:EXCHANGE so the Tier-1
            # override return is always fully qualified and bar startup's
            # partition never reaches its hardcoded COMEX fallback. GC
            # outcome-identical: 'GCQ6' → 'GCQ6:COMEX' (what that fallback
            # produced anyway).
            sym, _, exch = override.partition(":")
            if exch and exch != spec.exchange:
                raise ValueError(
                    f"RITHMIC_CONTRACT_OVERRIDE={override!r} names exchange "
                    f"{exch!r} but the BOOKSMART_PROFILE product "
                    f"{spec.product_id!r} trades on {spec.exchange!r}."
                )
            if not sym.startswith(spec.root_symbol):
                raise ValueError(
                    f"RITHMIC_CONTRACT_OVERRIDE={override!r} does not match the "
                    f"BOOKSMART_PROFILE product root {spec.root_symbol!r} "
                    f"(product={spec.product_id!r})."
                )
            override = f"{sym}:{spec.exchange}"
        roll_days = int(os.getenv("RITHMIC_ROLL_DAYS", "5"))
        # Passing only ``root_symbol`` lets the constructor derive exchange +
        # a roll-window copy of the calendar from the SAME registered spec.
        return cls(
            roll_days=roll_days,
            contract_override=override,
            root_symbol=spec.root_symbol,
        )

    @classmethod
    def from_env(cls) -> "ActiveInstrumentProvider":
        """Create the provider, resolving the active product from ``BOOKSMART_PROFILE``.

        When a profile is set (the runtime path), the root/exchange/calendar are
        bound from the profile product via :meth:`from_active_spec` (which also
        cross-checks an explicit ``RITHMIC_ROOT_SYMBOL``). When no profile is set
        (unit tests / tooling), the legacy env path applies:

            ``RITHMIC_CONTRACT_OVERRIDE`` — Manual override (optional)
            ``RITHMIC_ROLL_DAYS`` — Days before expiry to roll (default: 5)
            ``RITHMIC_ROOT_SYMBOL`` — Contract root; blank/unset normalizes to ``"GC"``
        """
        from ..products.profiles import PROFILE_ENV_VAR

        if os.getenv(PROFILE_ENV_VAR, "").strip():
            from ..products import get_product, load_profile_from_env

            spec = get_product(load_profile_from_env().instance.product)
            return cls.from_active_spec(spec)

        override = os.getenv("RITHMIC_CONTRACT_OVERRIDE") or None
        roll_days = int(os.getenv("RITHMIC_ROLL_DAYS", "5"))
        # Blank/unset normalizes to GC (a bare ``RITHMIC_ROOT_SYMBOL=`` in .env no
        # longer crashes boot via ``get_product_by_root("")``).
        root_symbol = (os.getenv("RITHMIC_ROOT_SYMBOL") or "").strip() or "GC"
        return cls(
            roll_days=roll_days,
            contract_override=override,
            root_symbol=root_symbol,
        )

    def set_feed(self, feed: "NatsFeed") -> None:
        """Inject the :class:`NatsFeed` instance used as the bridge-source.

        Registers a listener on the feed's front-month subject. Since D9 that
        listener is observability only: it logs what the bridge reported,
        including when the report disagrees with the confirmed contract, and it
        moves nothing and fires no ``on_instrument_change``. The Rithmic flag
        carries no liquidity gate, so while a feed is attached the only thing
        that moves the contract is :meth:`commit_roll`.

        Attaching a feed is also what puts the provider in live mode, which is
        what allows the confirmed tier to answer at all. See
        :meth:`_confirmed_contract` for why that gate exists.
        """
        self._feed = feed
        feed.on_front_month_change(self._on_feed_front_month_change)

    # ── Resolution (sync) ───────────────────────────────────────────────────

    def get_active_instrument(self, as_of: date | None = None) -> str:
        """Return the active instrument string (e.g., ``"GCJ6:COMEX"``).

        Synchronous — never publishes a network request. Reads the best
        cached/computed answer in priority order. Use
        :meth:`resolve_active_instrument_async` if you need to force a
        bridge pull before falling back.
        """
        instrument, _source = self._resolve_sync(as_of or date.today())
        return instrument

    def get_symbol(self, as_of: date | None = None) -> str:
        """Return just the symbol (e.g., ``"GCJ6"``)."""
        return self.get_active_instrument(as_of).split(":", 1)[0]

    @property
    def root_symbol(self) -> str:
        """The configured product root — the active spec key."""
        return self._root_symbol

    @property
    def exchange(self) -> str:
        """The product's exchange, as resolved from the registered spec."""
        return self._exchange

    @property
    def contract_override(self) -> str | None:
        """The Tier-1 operator pin, normalised, or None.

        Read by the boot seed so that the pin can win WITHOUT the seed writing it
        down: a persisted pin would still be served after the operator removed
        it, which would make the disarm silently inert.
        """
        return self._override

    @property
    def last_instrument(self) -> str | None:
        """The instrument the provider currently believes is live, or None.

        This is what :meth:`prime_initial_instrument` sets and what
        :meth:`check_for_roll` compares against, so it is also the read that says
        whether a seed primed the provider at all.
        """
        return self._last_instrument

    @property
    def confirmed_at(self) -> datetime | None:
        """When the confirmed contract last ROLLED, or None if it never has.

        D13's chart marker draws at this, so the distinction it has to carry is
        roll versus first observation: a boot that merely decided where to start
        has not rolled, and a marker there would put a line on the chart at a
        moment nothing happened. That is why the seed passes it only for a
        persisted ``volume_crossover`` row and ``commit_roll`` stamps only when
        there was an old contract to leave.

        Timezone-aware UTC, matching the ``confirmed_at`` column the roll gate
        writes; a naive value would become a wrong epoch on the wire.
        """
        return self._confirmed_at

    @property
    def calendar(self) -> ContractCalendar:
        """The product's contract calendar.

        Exposed for the roll gate, which has to name the contract AFTER the
        confirmed one and cannot get there from any of the other reads: the
        confirmed contract is a symbol, and every calendar method that walks
        the series takes a ``FuturesContract``. Read-only, because the calendar
        is built from the active spec at construction and carries this
        provider's roll window.
        """
        return self._calendar

    @property
    def bridge_front_month(self) -> str | None:
        """The bridge's current front-month symbol for this product, or None.

        Exposed because the confirmed contract outranks the bridge from D8 on,
        so a consumer can no longer see the flag's answer through
        :meth:`get_symbol`. The capture recorder needs both: across a roll the
        flag and the volume gate disagree by design, and the ruling of
        2026-08-14 is that both contracts are recorded rather than one of them
        guessed at. Bare symbol, matching :meth:`get_symbol`, not an instrument.
        """
        return self._cached_from_feed()

    def get_info(self, as_of: date | None = None) -> ActiveInstrumentInfo:
        """Return full information about the active instrument."""
        as_of = as_of or date.today()
        instrument, source = self._resolve_sync(as_of)
        return self._build_info(instrument, source, as_of)

    # ── Resolution (async) ──────────────────────────────────────────────────

    async def resolve_active_instrument_async(
        self,
        as_of: date | None = None,
        pull_timeout: float = 10.0,
    ) -> str:
        """Resolve the active instrument, forcing a bridge pull when no
        cached push answer is available.

        Override and cached-push tiers are checked first (synchronous). If
        neither is set and a feed is attached, an on-demand
        :meth:`NatsFeed.query_front_month` is issued. Failures fall through
        to env / calendar tiers; the provider never raises — the absolute
        worst case is a calendar-computed answer, which is always available.
        """
        as_of = as_of or date.today()

        # Tier 1: operator override.
        if self._override:
            return self._override

        # Tier 1b: the confirmed contract (D8). Live mode only -- see
        # ``_confirmed_contract`` for why the feed is what gates it. A
        # confirmed answer also means no bridge pull is worth making: the
        # pull's answer would land in tier 2, which this tier now outranks.
        confirmed = self._confirmed_contract()
        if confirmed:
            return confirmed

        # Tier 2: cached bridge push.
        cached = self._cached_from_feed()
        if cached:
            return f"{cached}:{self._exchange}"

        # Tier 3: on-demand pull through the bridge (async only).
        if self._feed is not None:
            try:
                trading_symbol = await self._feed.query_front_month(
                    self._root_symbol, self._exchange, timeout=pull_timeout
                )
                return f"{trading_symbol}:{self._exchange}"
            except Exception as ex:
                # FrontMonthMaintenanceWindow, FrontMonthTimeout,
                # FrontMonthEmpty, FrontMonthError, plus any unexpected
                # bridge errors. Log and fall through to env/calendar.
                logger.warning(
                    "active_instrument.bridge_pull_failed: %s — falling back",
                    ex,
                )

        # Tier 4: env fallback (NATS_INSTRUMENTS / RITHMIC_INSTRUMENTS).
        env_match = self._resolve_from_env()
        if env_match:
            return env_match

        # Tier 5: calendar (synthetic/replay/no-bridge).
        return self._calendar.get_front_month(as_of).instrument

    # ── Listener registration ───────────────────────────────────────────────

    def prime_initial_instrument(
        self, instrument: str, *, confirmed_at: datetime | None = None
    ) -> None:
        """Record the instrument resolved at startup so the seed handler can
        detect a mismatch if the bridge later reports a different front month.

        ``confirmed_at`` is the moment that instrument was ROLLED to, when the
        seed knows it, which is only for a persisted crossover row. It travels
        with the instrument rather than beside it, under the same
        first-write-wins rule, because two fields with different write rules
        would eventually disagree about which roll the epoch belongs to.
        """
        if self._last_instrument is None:
            self._last_instrument = instrument
            self._confirmed_at = confirmed_at

    def on_instrument_change(self, callback: InstrumentChangeListener) -> None:
        """Register a callback for instrument changes.

        Args:
            callback: ``Callable[[old_instrument, new_instrument], None]``,
                where each is a full ``"SYMBOL:EXCHANGE"`` string. Async
                callables are accepted and awaited if returned.
        """
        self._listeners.append(callback)

    def commit_roll(self, new_instrument: str, *, source: str) -> str | None:
        """Move the confirmed contract. The only live-mode transition (D9).

        Called by the roll gate once a volume crossover has been confirmed, and
        by the boot seed for its first observation. Nothing else moves the
        contract in live mode: a bridge push used to, and that is precisely how
        the feed came to follow a contract nobody was trading.

        Returns the new instrument when this was a real move, else None.
        Returning None covers two cases that are both no-ops on purpose: the
        gate re-confirming a contract already held, which is the common case
        once a crossover stands, and the first observation, where there is no
        old contract to have rolled away from.
        """
        old = self._last_instrument
        if old == new_instrument:
            return None

        self._last_instrument = new_instrument
        if old is None:
            logger.info(
                "active_instrument.confirmed: %s (source=%s)", new_instrument, source
            )
            return None

        # Before the listeners, not after, and the ordering is load-bearing: D11
        # broadcasts a fresh HELLO from one of them and ``build_hello`` reads the
        # stamp off this provider, so stamping afterwards would announce this
        # roll carrying the previous roll's epoch.
        self._confirmed_at = datetime.now(timezone.utc)
        logger.info(
            "active_instrument.rolled: %s -> %s (source=%s)",
            old, new_instrument, source,
        )
        self._fire_change_listeners_sync(old, new_instrument)
        return new_instrument

    def check_for_roll(self, as_of: date | None = None) -> str | None:
        """Manually check for a roll (used by synthetic/replay modes where
        the bridge isn't pushing). Fires ``on_instrument_change`` if the
        sync-resolved instrument has changed since last check.

        Returns the new instrument when a change was detected, else None.
        """
        current = self.get_active_instrument(as_of)
        if self._last_instrument is None:
            self._last_instrument = current
            return None
        if current != self._last_instrument:
            old = self._last_instrument
            self._last_instrument = current
            logger.info("Active instrument changed (poll): %s → %s", old, current)
            self._fire_change_listeners_sync(old, current)
            return current
        return None

    # ── Calendar helpers (preserved API) ────────────────────────────────────

    def should_roll(self, as_of: date | None = None) -> bool:
        """Check if within the calendar-computed roll window."""
        if self._override:
            return False
        return self._calendar.should_roll(as_of or date.today())

    def days_until_roll(self, as_of: date | None = None) -> int:
        """Days until calendar-computed roll window begins."""
        return self._calendar.days_until_roll(as_of or date.today())

    def get_contract_chain(
        self, as_of: date | None = None, count: int = 4
    ) -> list[FuturesContract]:
        """Get upcoming contracts from the calendar."""
        return self._calendar.get_contract_chain(as_of or date.today(), count)

    # ── Internals ───────────────────────────────────────────────────────────

    def _resolve_sync(self, as_of: date) -> tuple[str, str]:
        """Sync resolution returning (instrument, source). Source is one
        of ``"override"``, ``"confirmed"``, ``"bridge_push"``, ``"env"``,
        ``"calendar"``."""
        # Tier 1
        if self._override:
            return self._override, "override"

        # Tier 1b
        confirmed = self._confirmed_contract()
        if confirmed:
            return confirmed, "confirmed"

        # Tier 2
        cached = self._cached_from_feed()
        if cached:
            return f"{cached}:{self._exchange}", "bridge_push"

        # Tier 4 (no async pull in sync path)
        env_match = self._resolve_from_env()
        if env_match:
            return env_match, "env"

        # Tier 5
        return self._calendar.get_front_month(as_of).instrument, "calendar"

    def _confirmed_contract(self) -> str | None:
        """The confirmed contract, when it is allowed to answer (D8).

        Live mode only, and the feed is what decides that. In replay and
        synthetic there is no bridge and no gate, so the only roll mechanism
        those modes have is ``check_for_roll``, which detects a roll by
        comparing a freshly resolved answer against ``_last_instrument``.
        Serving ``_last_instrument`` back to it would make every comparison
        equal and the poll could never fire again.
        """
        if self._feed is None:
            return None
        return self._last_instrument

    def _cached_from_feed(self) -> str | None:
        if self._feed is None:
            return None
        return self._feed.get_cached_front_month(self._root_symbol, self._exchange)

    def _resolve_from_env(self) -> str | None:
        for var in ("NATS_INSTRUMENTS", "RITHMIC_INSTRUMENTS"):
            raw = os.getenv(var)
            if raw:
                match = _parse_env_instrument(raw, self._root_symbol)
                if match:
                    return match
        return None

    def _on_feed_front_month_change(
        self, symbol: str, exchange: str, old: str | None, new: str
    ) -> None:
        """Callback registered on :meth:`NatsFeed.on_front_month_change`.

        Observability only since D9. The Rithmic front-month flag carries no
        liquidity gate, so a push is a report about a flag and not evidence
        that anyone is trading the contract it names. It is logged, including
        when it disagrees with what is confirmed, and it changes nothing:
        :meth:`commit_roll` is the only thing that moves the contract in live
        mode, and the roll gate is the only thing that calls it.

        The feed's own cache is still consulted, one tier lower, for the boot
        that has nothing confirmed yet.
        """
        # Filter to our tracked pair only — a single bridge may push for
        # multiple (sym, exch) pairs once we go multi-product.
        if symbol != self._root_symbol or exchange != self._exchange:
            return

        if self._override:
            logger.info(
                "active_instrument.push_ignored_override: %s/%s %s->%s "
                "(override=%s)",
                symbol, exchange, old, new, self._override,
            )
            return

        new_instrument = f"{new}:{exchange}"
        if self._last_instrument is not None and self._last_instrument != new_instrument:
            # The one worth reading in a log: the bridge has moved on and the
            # gate has not agreed. Either the crossover has not happened yet,
            # or the gate is not running.
            logger.info(
                "active_instrument.push_disagrees_with_confirmed: %s (bridge) "
                "vs %s (confirmed)",
                new_instrument, self._last_instrument,
            )
            return

        logger.info(
            "active_instrument.push_observed: %s->%s", old, new_instrument
        )

    def _fire_change_listeners_sync(self, old: str, new: str) -> None:
        """Fire listeners. Async listeners are scheduled but not awaited
        — the push pipeline must not block on slow downstream handlers."""
        import asyncio

        for listener in list(self._listeners):
            try:
                result = listener(old, new)
                if inspect.isawaitable(result):
                    try:
                        loop = asyncio.get_running_loop()
                        loop.create_task(result)
                    except RuntimeError:
                        # No running loop — drop the coroutine to avoid
                        # an unawaited warning. Mainly hits in unit tests
                        # that don't run in an event loop.
                        result.close()
            except Exception:
                logger.exception(
                    "active_instrument.change_listener_failed %s→%s", old, new
                )

    def _build_info(
        self, instrument: str, source: str, as_of: date
    ) -> ActiveInstrumentInfo:
        """Construct :class:`ActiveInstrumentInfo` for the given instrument.

        For override/bridge/env sources, attempts to recover a
        :class:`FuturesContract` by parsing the symbol's last two
        characters as ``{month_code}{year_digit}``. Falls back to the
        calendar's front-month if parsing fails.
        """
        parts = instrument.split(":", 1)
        symbol = parts[0]
        exchange = parts[1] if len(parts) > 1 else self._exchange

        contract: FuturesContract
        if source == "calendar":
            contract = self._calendar.get_front_month(as_of)
        else:
            contract = self._contract_from_symbol(symbol, as_of)

        return ActiveInstrumentInfo(
            instrument=instrument,
            symbol=symbol,
            exchange=exchange,
            contract=contract,
            is_override=(source == "override"),
            days_until_roll=self._calendar.days_until_roll(as_of),
            source=source,
        )

    def _contract_from_symbol(self, symbol: str, as_of: date) -> FuturesContract:
        """Best-effort parse of e.g. ``"GCM6"`` into a :class:`FuturesContract`.

        Uses :func:`_decode_decade` to pick the right century rather than
        the legacy hardcoded ``2020 + digit``. On any parse failure, falls
        back to the calendar's current front-month so callers never see a
        broken contract object.
        """
        try:
            if len(symbol) < 2:
                raise ValueError(f"symbol too short: {symbol!r}")
            month_code = symbol[-2]
            year_digit = int(symbol[-1])
            year = _decode_decade(as_of.year, year_digit)
            return self._calendar.get_contract(month_code, year)
        except (KeyError, ValueError, IndexError) as ex:
            logger.warning(
                "active_instrument.contract_parse_failed: %s (%s) — falling back",
                symbol, ex,
            )
            return self._calendar.get_front_month(as_of)


# ── Module-level singleton (preserved API) ─────────────────────────────────────


_provider: ActiveInstrumentProvider | None = None


def get_active_instrument_provider() -> ActiveInstrumentProvider:
    """Get or create the global ActiveInstrumentProvider singleton.

    Lazily builds from ``BOOKSMART_PROFILE`` (via :meth:`from_env`) so every
    module-level ``get_active_product`` / active-instrument consumer shares the
    ONE profile-resolved provider. ``main.py`` binds it explicitly at boot with
    :func:`set_active_instrument_provider`.
    """
    global _provider
    if _provider is None:
        _provider = ActiveInstrumentProvider.from_env()
    return _provider


def set_active_instrument_provider(provider: ActiveInstrumentProvider) -> None:
    """Bind the global provider once at boot (main.py), from the active ProductSpec.

    Ensures all consumers that resolve through the singleton (``get_active_product``,
    the prompt builder's default spec, etc.) see the SAME profile-bound provider.
    """
    global _provider
    _provider = provider


def get_active_instrument() -> str:
    """Convenience function to get the current active instrument."""
    return get_active_instrument_provider().get_active_instrument()

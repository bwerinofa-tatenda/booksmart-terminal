"""NATS-based options feed — consumes option BBO from C# bridge via NATS."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import time
from datetime import date, datetime, timezone
from pathlib import Path
from typing import AsyncIterator, Awaitable, Callable

import msgpack
import nats
from nats.aio.client import Client as NatsClient
from nats.errors import SlowConsumerError

from ...products.base import GCOptionSymbology
from ...products.gc import GC
from ..types import FeedStatus, OptionQuote, OptionsChainSnapshot, OptionType
from ..uoa.types import OptionSide, OptionTrade, TradeSide
from .base import BaseOptionsFeed
from .config import (
    RithmicOptionsConfig,
    expiry_datetime_utc,
    get_third_friday,
    parse_option_symbol,
    resolve_option_expiry_datetime,
)

logger = logging.getLogger(__name__)


# NormalizedTick MessagePack integer keys (matches C# NormalizedTick.cs)
_K_TYPE = 0
_K_SYMBOL = 1
_K_EXCHANGE = 2
_K_SSBOE = 3
_K_USECS = 4
_K_TRADE_PRICE = 5
_K_TRADE_SIZE = 6
_K_AGGRESSOR = 7
_K_TRADE_VOLUME = 8
_K_BID_PRICE = 9
_K_BID_SIZE = 10
_K_ASK_PRICE = 11
_K_ASK_SIZE = 12
_K_OPEN_INTEREST = 24
_K_IS_SNAPSHOT = 26

# Rithmic UpdateBits. Every chain (template 105) takes LAST_TRADE|OPEN_INTEREST
# because BBO is 99.99% of the traffic (tasks/feed-lag-2026-08-21.md); quotes are
# asked for per strike (template 100, BBO alone) over the in-band band only. D495.
_CHAIN_UPDATE_BITS = 1 | 2048
_SYMBOL_UPDATE_BITS = 2
_TICK_TRADE = 1
_TICK_BBO = 2

# Hard cap on the distinct unsupported-symbol set so a noisy tape (or the
# wildcard tap, before it stopped recording) can never grow it without bound.
_UNSUPPORTED_SYMBOLS_CAP = 512

# Pending buffers just under the nats-py default (500K vs 512*1024) so a paused
# run_stream overflows LOUDLY via SlowConsumerError, not silently. A dropped BBO is
# superseded; a dropped trade loses a UOA print. Phase C, nats-slow-consumer-sprint-plan.
_OPTIONS_PENDING_MSGS_LIMIT = 500_000
_OPTIONS_PENDING_BYTES_LIMIT = 128 * 1024 * 1024  # 128 MiB

# How long the bridge gets for one list_options command. It runs every search
# sequentially, so a timeout here is the expected outcome of a slow night
# rather than an outage: a healthy walk used 140.7s (tasks/fix-plan-2026-08-20.md).
_DISCOVERY_TIMEOUT_SECONDS = 150.0

# Only the GC calendar implements calculate_option_expiry; this fallback
# exists for a bare NatsOptionsFeed() in tests, which has no symbology.
_GC_SYMBOLOGY = GCOptionSymbology()

# Oldest persisted chain still worth serving. Not about expiry, which
# _filter_discovered_options already handles on every reuse; about the strike
# band, since spot drifts and an old chain brackets the wrong strikes.
_CHAIN_CACHE_MAX_AGE_DAYS = 7.0


class NatsOptionsFeed(BaseOptionsFeed):
    """Options feed consuming option BBO from NATS (via C# rithmic-bridge).

    Drop-in replacement for RithmicOptionsFeed. The C# bridge subscribes to
    OG* option symbols on Rithmic and publishes BBO updates to
    rithmic.options.bbo.{sym}.{exchange}. This feed subscribes to those
    subjects and builds OptionsChainSnapshot objects.
    """

    def __init__(
        self,
        config: RithmicOptionsConfig | None = None,
        *,
        shared_nats_client: NatsClient | None = None,
        nats_url: str | None = None,
        status_callback: Callable[[bool, str], None] | None = None,
        symbology=None,
        contract_multiplier: int = 100,
        spot_fallback: float | None = None,
        calendar=None,
        market_hours=None,
        trade_only: bool = False,
        chain_cache_dir: Path | None = None,
    ) -> None:
        self._config = config or RithmicOptionsConfig()
        # Where a successful discovery is persisted so a later timeout has
        # something to serve. ``None`` disables the whole mechanism, which is
        # what bare construction and the tests get, so pre-F3a behaviour holds.
        self._chain_cache_dir = chain_cache_dir
        # Age in days of the chain currently in use, when it came off disk;
        # ``None`` means the bridge answered and the chain is first-hand.
        self._cached_chain_age_days: float | None = None
        self._shared_nc = shared_nats_client
        self._own_nc: NatsClient | None = None
        self._nats_url = nats_url or "nats://nats:4222"

        # Option-symbol grammar (WP7b): an object exposing ``.parse(symbol) ->
        # dict | None``. ``None`` binds the module-level GC ``parse_option_symbol``,
        # byte-identical. Also read via getattr for B1a/B1b discovery strategy.
        self._symbology = symbology
        self._parse_symbol = symbology.parse if symbology is not None else parse_option_symbol
        # Contract multiplier ($/point) stamped on every emitted ``OptionTrade`` so
        # premium math is spec-correct (GC 100, ES 50, NQ 20). Default 100 keeps GC
        # byte-identical.
        self._contract_multiplier = contract_multiplier

        # Per-instance spot fallback: the class ``_SPOT_FALLBACK`` table plus, for
        # a spec-injected ES/NQ tap, that product's ``reference_price`` keyed by
        # ITS underlying, so an ES/NQ tap seeds ~7550 / ~29950, not GC's 4185.
        self._spot_fallback = dict(self._SPOT_FALLBACK)
        if spot_fallback is not None:
            self._spot_fallback[self._config.underlying] = spot_fallback
            self._default_spot_fallback = spot_fallback
        else:
            self._default_spot_fallback = GC.reference_price

        # Product contract calendar (B1c), threaded from the ACTIVE ProductSpec by
        # ``create_uoa_tap_feed``; ``None`` binds GC's, byte-identical. Feeds the
        # discovery seeds, settlement resolution and the underlying fallback.
        self._calendar = calendar if calendar is not None else GC.calendar
        # Product market hours (B1d): gates the discovery retry loop and
        # ``is_market_open()``, so an ES/NQ tap honors the 16:15-16:30 ET halt
        # and CME-equity holidays. ``None`` binds GC hours, byte-identical.
        self._market_hours = market_hours if market_hours is not None else GC.market_hours

        # Optional ActiveInstrumentProvider, injected via
        # set_instrument_provider(). When set, ``_subscribe_spot`` reads the spot
        # futures symbol from it rather than computing it from the calendar.
        self._instrument_provider = None

        self._connected = False
        self._streaming = False
        self._status_callback = status_callback
        self._status_task: asyncio.Task | None = None
        self._spot_recalibration_task: asyncio.Task | None = None
        self._discovery_retry_task: asyncio.Task | None = None
        self._last_published_status: tuple[bool, str] | None = None
        self._subscribe_requested_underlying: str | None = None
        self._discovery_in_progress = False
        self._last_discovered_count: int | None = None
        self._last_matched_count: int | None = None
        # Requested monthly roots the bridge answered for with nothing. Empty on
        # a trade-only tap, which has no chain-completeness contract (D-A1.10).
        self._missing_roots: list[str] = []
        self._awaiting_first_quote = False
        self._unsupported_symbols_logged: set[str] = set()
        self._unsupported_cap_hit = False
        # Engine-driven degraded reason, set when the options pipeline skips a
        # cycle on a non-live snapshot spot. Folded into current_options_status so
        # a subscribed and quoting feed cannot report healthy while it skips.
        self._spot_degraded_reason: str | None = None

        # Subscribed option symbols plus the parallel set of NATS-sanitized
        # subject tokens (space -> '_'), which lets the wildcard trade handler
        # drop an already-subscribed print before paying for the msgpack unpack.
        self._subscribed_symbols: set[str] = set()
        self._subscribed_tokens: set[str] = set()
        self._nats_subs: list = []

        # Strikes the bridge holds a template-100 BBO subscription for. Tracked
        # apart from _subscribed_symbols, which accumulates and is never pruned:
        # this one follows the band, so it shrinks when spot moves away. D495.
        self._bridge_symbol_subs: set[str] = set()

        # Single wildcard trade subscription (rithmic.options.trade.>) feeding
        # the far-OTM UOA tap for symbols we never subscribed per-symbol.
        self._wildcard_trade_sub = None

        # Real expiration per option root (e.g. "OGQ6") from bridge discovery.
        # Populated in _discover_listed_options; consulted by the BBO/trade
        # handlers in preference to the third-Friday heuristic.
        self._expiry_by_root: dict[str, datetime] = {}

        # Optional async callback invoked for every parsed option trade.
        self._trade_callback: Callable[[OptionTrade], Awaitable[None]] | None = None

        # Cached quotes keyed by symbol
        self._quotes: dict[str, OptionQuote] = {}

        # Current spot price (from underlying futures BBO) + the wall-clock
        # instant it last updated, so a snapshot can report spot provenance.
        self._spot_price: float | None = None
        self._spot_price_ts: datetime | None = None
        self._spot_sub = None

        # Trade-only tap (D236). Set by ``create_uoa_tap_feed``, whose feed never
        # reaches ``OptionsEngine``, so nothing drains ``_update_queue`` and
        # ``_on_option_bbo`` skips building a snapshot no consumer exists for.
        self._trade_only = trade_only

        # Stream queue for snapshot updates
        self._update_queue: asyncio.Queue[OptionsChainSnapshot] = asyncio.Queue(maxsize=100)
        self._queue_overflow_drops = 0
        self._snapshot_frames_skipped = 0

        # Last update timestamp
        self._last_update: datetime | None = None

        # Error state
        self._last_error: str | None = None

        self._available_expirations: list[datetime] = []

        # Debounce state
        self._last_snapshot_time: float = 0.0

    @property
    def _nc(self) -> NatsClient | None:
        """Return the active NATS client (shared or own)."""
        return self._shared_nc or self._own_nc

    def set_instrument_provider(self, provider) -> None:
        """Inject an :class:`ActiveInstrumentProvider` for spot-symbol resolution.

        The provider is consulted by :meth:`_subscribe_spot` to find the
        currently-active underlying futures contract. Passing ``None`` reverts
        to the legacy calendar-based path.
        """
        self._instrument_provider = provider

    def set_trade_callback(
        self, callback: Callable[[OptionTrade], Awaitable[None]] | None
    ) -> None:
        """Register an async callback invoked for every parsed option trade."""
        self._trade_callback = callback

    @staticmethod
    def _sanitize_token(symbol: str) -> str:
        """Sanitize a symbol into a legal NATS subject token (space -> '_')."""
        return symbol.replace(" ", "_")

    @staticmethod
    def _root_of(symbol: str) -> str:
        """Return the option root token for a chain symbol.

        For the live spaced form the root is the full first token, so both
        4-char monthly roots (``"OGQ6 C2650"`` -> ``"OGQ6"``) and 5-char weekly
        roots (``"G1RM6 C3250"`` -> ``"G1RM6"``) survive intact. The legacy
        compact form is monthly-only and keeps its ``OG`` + month + year root
        (``"OGJ6C3000"`` -> ``"OGJ6"``).
        """
        if " " in symbol:
            return symbol.split(" ", 1)[0]
        return symbol[:4]

    def _underlying_for_root(self, root: str, expiry: datetime) -> str:
        """Return the futures contract an option chain settles into.

        Delegated to the product symbology, which reads the listing CALENDAR:
        the only payload value that reaches it is the expiring instrument's
        own expiration, so which OTHER monthlies came back no longer moves any
        anchor (D-A1.1). A feed built with no symbology falls back to the GC
        rule, which is the only calendar implementing it.
        """
        symbology = self._symbology if self._symbology is not None else _GC_SYMBOLOGY
        return symbology.settlement_contract(root, expiry, self._calendar)

    def _wildcard_trade_subject(self) -> str:
        """Exchange-scoped wildcard for the UOA trade tap (E1).

        The bridge always publishes 5 tokens
        (``rithmic.options.trade.{token}.{exchange}`` — NatsPublisher.cs), so
        pinning the exchange token keeps GC's delivered stream byte-identical
        today (only COMEX prints exist) while preventing cross-exchange
        ingestion on the shared spine: GC's grammar ACCEPTS ES daily roots
        ('E1AN6 C4400' parses as a GC week-1 weekly), so an unscoped ``.>``
        would let a live GC process ingest CME prints into GC UOA the moment
        the bridge publishes ES/NQ options. ES↔NQ (both CME) cross-talk is
        dropped by each product's mutually-non-parsing symbology at unpack-CPU
        cost only.
        """
        return f"rithmic.options.trade.*.{self._config.exchange}"

    def _resolve_underlying_contract(self) -> str:
        """Resolve the active underlying contract for options discovery.

        Uses the injected ActiveInstrumentProvider when available (honours
        operator override + bridge-driven roll). Falls back to the static
        ``options_underlying_contract`` config value for tests or standalone
        usage.
        """
        if self._instrument_provider is not None:
            try:
                return self._instrument_provider.get_symbol()
            except Exception:
                logger.exception(
                    "options.underlying_resolve_via_provider_failed — "
                    "falling back to config"
                )
        return self._config.options_underlying_contract

    async def _unsubscribe_active_roots(self) -> None:
        """Tell the bridge to drop template-105 subs for every active root."""
        if not (self._nc and self._nc.is_connected and self._subscribed_symbols):
            return
        for root in sorted({self._root_of(s) for s in self._subscribed_symbols}):
            expiry = self._expiry_by_root.get(root)
            if expiry is None:
                continue
            try:
                cmd = {
                    "action": "unsubscribe_options_underlying",
                    "underlying": self._underlying_for_root(root, expiry),
                    "exchange": self._config.exchange,
                    "expiration_date": expiry.strftime("%Y%m%d"),
                }
                await self._nc.publish("rithmic.command", json.dumps(cmd).encode())
            except Exception:
                pass

        if self._bridge_symbol_subs:
            try:
                await self._publish_symbol_command(
                    "unsubscribe_options_symbols", sorted(self._bridge_symbol_subs)
                )
            except Exception:
                pass
            # Cleared whether or not the command landed. The strikes are on the
            # contract being torn down, so replaying them at the next bridge
            # restart would ask for instruments that no longer trade.
            self._bridge_symbol_subs.clear()

    async def _publish_symbol_command(self, action: str, symbols: list[str]) -> None:
        """Send one template-100 command covering ``symbols``."""
        cmd = {
            "action": action,
            "symbols": symbols,
            "exchange": self._config.exchange,
            "update_bits": _SYMBOL_UPDATE_BITS,
        }
        await self._nc.publish("rithmic.command", json.dumps(cmd).encode())

    async def _sync_symbol_subscriptions(self, wanted: set[str]) -> None:
        """Move the per-strike BBO subscriptions onto ``wanted``.

        Joiners and leavers go as separate commands so the bridge registry
        moves in one direction per frame. Each leaver then loses its cached
        quote: nothing else evicts one before its expiry instant, so a strike
        that drops out of the band would go on serving its last BBO into greeks
        and GEX with the feed reporting healthy throughout.
        """
        joiners = sorted(wanted - self._bridge_symbol_subs)
        leavers = sorted(self._bridge_symbol_subs - wanted)

        if joiners:
            await self._publish_symbol_command("subscribe_options_symbols", joiners)
            self._bridge_symbol_subs |= set(joiners)
        if leavers:
            await self._publish_symbol_command("unsubscribe_options_symbols", leavers)
            self._bridge_symbol_subs -= set(leavers)
            for symbol in leavers:
                self._quotes.pop(symbol, None)

    def _chain_subscribe_command(self, root: str, expiry: datetime, exchange: str) -> dict:
        """Build the template-105 chain subscribe command for one option root.

        Shared by the initial subscribe and the post-bridge-restart resubscribe
        because the two must agree on the update bits. A restarted bridge
        rebuilds its subscription registry from these commands, so bits carried
        on only one of the paths come back as full quote traffic at the next
        bridge restart, which is the point nobody is watching for it.

        The bits go unconditionally now, so a bridge predating the field would
        resolve its own default and serve the whole chain's BBO. That is what
        makes the deploy order load-bearing: bridge first, Python second (D495).
        """
        return {
            "action": "subscribe_options_underlying",
            "underlying": self._underlying_for_root(root, expiry),
            "exchange": exchange,
            "expiration_date": expiry.strftime("%Y%m%d"),
            "update_bits": _CHAIN_UPDATE_BITS,
        }

    async def resubscribe_after_bridge_restart(self) -> int:
        """Re-send both option subscription layers after a bridge restart.

        A restarted bridge loses its in-memory subscription registry while the
        Python-side state (subscribed symbols, NATS subjects, quotes) survives,
        so the chains and the per-strike band both need re-sending. The chain
        replay alone would come back as trades and open interest with no BBO on
        any strike, which every liveness check here reads as healthy.

        This fires only on a bridge PROCESS restart, detected from
        uptime_seconds. A Rithmic socket reconnect with the process alive is
        replayed by the bridge's own registries and is invisible here (D495).

        Returns the number of commands sent; never raises.
        """
        sent = 0
        try:
            if not (self._nc and self._nc.is_connected and self._subscribed_symbols):
                return 0
            for root in sorted({self._root_of(s) for s in self._subscribed_symbols}):
                expiry = self._expiry_by_root.get(root)
                if expiry is None:
                    logger.warning(
                        "No expiration known for option root %s — skipping "
                        "subscribe_options_underlying",
                        root,
                    )
                    continue
                cmd = self._chain_subscribe_command(root, expiry, self._config.exchange)
                await self._nc.publish("rithmic.command", json.dumps(cmd).encode())
                sent += 1
            if self._bridge_symbol_subs:
                await self._publish_symbol_command(
                    "subscribe_options_symbols", sorted(self._bridge_symbol_subs)
                )
                sent += 1
            logger.info(
                "Re-sent %d option subscription commands after bridge restart", sent
            )
        except Exception:
            logger.exception("options.resubscribe_after_bridge_restart_failed")
        return sent

    async def on_contract_roll(self) -> None:
        """Handle an underlying futures contract roll.

        Tears down stale options state (subscriptions, quotes, spot BBO)
        and re-subscribes to the new contract's option chain via
        :meth:`subscribe_chain`.
        """
        underlying = self._subscribe_requested_underlying
        if not underlying or not self._connected:
            return

        new_contract = self._resolve_underlying_contract()
        logger.info("options.contract_roll: re-subscribing to %s", new_contract)

        await self._unsubscribe_active_roots()

        for sub in self._nats_subs:
            try:
                await sub.unsubscribe()
            except Exception:
                pass
        self._nats_subs.clear()
        self._subscribed_symbols.clear()
        self._subscribed_tokens.clear()
        self._quotes.clear()
        self._expiry_by_root.clear()
        self._unsupported_symbols_logged.clear()
        self._unsupported_cap_hit = False

        if self._spot_sub:
            try:
                await self._spot_sub.unsubscribe()
            except Exception:
                pass
            self._spot_sub = None
        self._spot_price = None
        self._spot_price_ts = None

        if self._spot_recalibration_task is not None:
            self._spot_recalibration_task.cancel()
            try:
                await self._spot_recalibration_task
            except asyncio.CancelledError:
                pass
            self._spot_recalibration_task = None

        await self.subscribe_chain(underlying)

    def set_status_callback(self, callback: Callable[[bool, str], None] | None) -> None:
        if callback is not self._status_callback:
            self._last_published_status = None
        self._status_callback = callback
        self._publish_status()

    def current_options_status(self) -> tuple[bool, str]:
        if not self._connected:
            return False, self._last_error or "Options feed not connected"

        if not self._nc or not self._nc.is_connected:
            return False, "Options feed not connected"

        if self._discovery_in_progress:
            return False, "Discovering live options instruments"

        if self._last_error and not self._subscribed_symbols and not self._quotes:
            return False, self._last_error

        if not self._subscribe_requested_underlying:
            return False, "Options feed connected — chain not subscribed"

        if self._last_discovered_count == 0:
            return False, "No listed options discovered"

        if self._last_matched_count == 0 and self._last_discovered_count is not None:
            return False, "No supported option instruments matched discovery filters"

        if not self._subscribed_symbols:
            return False, "No option instruments subscribed"

        if self._awaiting_first_quote or not self._quotes:
            return False, "Waiting for first live options quote"

        # Connected + subscribed + quoting, but the pipeline is skipping cycles
        # because the spot is stale/fallback — report degraded, not healthy.
        if self._spot_degraded_reason:
            return False, self._spot_degraded_reason

        # Quoting off a chain the bridge never re-confirmed: the same class of
        # state as the spot check above, so the same treatment rather than a
        # silent pass. The age is in the message because six days is not hours.
        if self._cached_chain_age_days is not None:
            return False, (
                f"Serving cached options chain, {self._cached_chain_age_days:.1f} days old"
            )

        # Quotes are arriving, so every check above passes, but a monthly root
        # the bridge never answered for means the chain has a hole nothing else
        # can see: its symbols are absent, not wrong (D-A1.4).
        if self._missing_roots:
            return False, (
                f"Options chain incomplete: no listings for {', '.join(self._missing_roots)}"
            )

        return True, ""

    def set_spot_degraded(self, reason: str | None) -> None:
        """Mark or clear the pipeline-skipped-on-spot-provenance degraded status.

        Called by the options engine when it skips a cycle because the snapshot
        spot was not live (``reason`` set) and again to clear it (``reason``
        ``None``) once a live spot resumes. Propagated through the existing
        status callback so monitoring / WS see the degradation.
        """
        if reason == self._spot_degraded_reason:
            return
        self._spot_degraded_reason = reason
        self._publish_status()

    def _publish_status(self) -> None:
        if self._status_callback is None:
            return

        status = self.current_options_status()
        if status == self._last_published_status:
            return

        self._last_published_status = status
        try:
            self._status_callback(*status)
        except Exception:
            logger.exception("Failed to publish options status")

    def _record_unparseable_symbol(self, symbol: str, reason: str) -> None:
        if symbol in self._unsupported_symbols_logged:
            logger.debug("Skipping unsupported option symbol %s: %s", symbol, reason)
            return
        if len(self._unsupported_symbols_logged) >= _UNSUPPORTED_SYMBOLS_CAP:
            if not self._unsupported_cap_hit:
                self._unsupported_cap_hit = True
                logger.info(
                    "Unsupported option symbol set hit cap (%d); suppressing further "
                    "per-symbol warnings",
                    _UNSUPPORTED_SYMBOLS_CAP,
                )
            logger.debug("Skipping unsupported option symbol %s: %s (capped)", symbol, reason)
            return
        self._unsupported_symbols_logged.add(symbol)
        logger.warning("Skipping unsupported option symbol %s: %s", symbol, reason)

    def _enqueue_snapshot(self, snapshot: OptionsChainSnapshot) -> None:
        try:
            self._update_queue.put_nowait(snapshot)
            return
        except asyncio.QueueFull:
            self._queue_overflow_drops += 1

        try:
            self._update_queue.get_nowait()
        except asyncio.QueueEmpty:
            pass

        try:
            self._update_queue.put_nowait(snapshot)
        except asyncio.QueueFull:
            self._queue_overflow_drops += 1

        if self._queue_overflow_drops in (1, 10, 100) or self._queue_overflow_drops % 1000 == 0:
            logger.warning(
                "Options snapshot queue overflow: dropped=%d maxsize=%d",
                self._queue_overflow_drops,
                self._update_queue.maxsize,
            )

    def _ensure_status_task(self) -> None:
        if self._status_task is None or self._status_task.done():
            self._status_task = asyncio.create_task(self._status_loop())

    async def _status_loop(self) -> None:
        while self._connected:
            self._publish_status()
            try:
                await asyncio.sleep(1.0)
            except asyncio.CancelledError:
                break

    # ── BaseOptionsFeed interface ───────────────────────────────────────────

    async def connect(self) -> None:
        """Connect to NATS (or reuse shared connection from NatsFeed)."""
        if self._connected:
            return

        if self._shared_nc and self._shared_nc.is_connected:
            # The shared NatsFeed connection owns its own disconnect / reconnect
            # / error callbacks; nothing to wire here.
            logger.info("NatsOptionsFeed using shared NATS connection")
        else:
            # Create own connection. ping_interval stays at the nats-py default:
            # the server write_deadline (30s) guards a stalled consumer, and
            # tighter client pings would churn reconnects during a loop stall.
            logger.info("NatsOptionsFeed connecting to NATS: %s", self._nats_url)
            self._own_nc = await nats.connect(
                self._nats_url,
                disconnected_cb=self._on_disconnected,
                reconnected_cb=self._on_reconnected,
                error_cb=self._on_error,
                max_reconnect_attempts=-1,
            )

        self._connected = True
        self._last_error = None
        self._ensure_status_task()
        self._publish_status()
        logger.info("NatsOptionsFeed connected")

    # ── NATS connection callbacks (own connection only) ─────────────────────

    async def _on_disconnected(self) -> None:
        """Called when the options feed's own NATS connection drops."""
        logger.warning("NatsOptionsFeed NATS disconnected")

    async def _on_reconnected(self) -> None:
        """Called when the options feed's own NATS connection reconnects."""
        logger.warning("NatsOptionsFeed NATS reconnected")

    async def _on_error(self, e: Exception) -> None:
        """Called on errors on the options feed's own NATS connection.

        A SlowConsumerError means an options subscription buffer overflowed —
        surface it DISTINCTLY (subject + pending counts) so a paused-consumer
        regression is attributable rather than buried in a generic line.
        """
        if isinstance(e, SlowConsumerError):
            sub = getattr(e, "sub", None)
            logger.warning(
                "NatsOptionsFeed slow consumer — subscription buffer overflow, "
                "messages dropped: subject=%s sid=%s pending_msgs=%s "
                "pending_bytes=%s",
                getattr(e, "subject", "?"),
                getattr(e, "sid", "?"),
                getattr(sub, "pending_msgs", "?"),
                getattr(sub, "pending_bytes", "?"),
            )
            return
        logger.warning("NatsOptionsFeed NATS error: %s", e)

    async def disconnect(self) -> None:
        """Disconnect from NATS."""
        # Unsubscribe all NATS subscriptions
        for sub in self._nats_subs:
            try:
                await sub.unsubscribe()
            except Exception:
                pass
        self._nats_subs.clear()

        if self._wildcard_trade_sub:
            try:
                await self._wildcard_trade_sub.unsubscribe()
            except Exception:
                pass
            self._wildcard_trade_sub = None

        if self._spot_sub:
            try:
                await self._spot_sub.unsubscribe()
            except Exception:
                pass
            self._spot_sub = None

        if self._spot_recalibration_task is not None:
            self._spot_recalibration_task.cancel()
            try:
                await self._spot_recalibration_task
            except asyncio.CancelledError:
                pass
            self._spot_recalibration_task = None

        if self._discovery_retry_task is not None:
            self._discovery_retry_task.cancel()
            try:
                await self._discovery_retry_task
            except asyncio.CancelledError:
                pass
            self._discovery_retry_task = None

        # Tell the bridge to drop the per-underlying template-105 subscriptions
        await self._unsubscribe_active_roots()

        # Only close our own connection, not the shared one
        if self._own_nc:
            try:
                await self._own_nc.drain()
            except Exception:
                pass
            self._own_nc = None

        self._connected = False
        self._streaming = False
        self._last_error = None
        self._subscribe_requested_underlying = None
        self._last_discovered_count = None
        self._last_matched_count = None
        self._awaiting_first_quote = False
        self._unsupported_symbols_logged.clear()
        self._unsupported_cap_hit = False
        self._subscribed_symbols.clear()
        self._subscribed_tokens.clear()
        self._quotes.clear()
        self._expiry_by_root.clear()
        while not self._update_queue.empty():
            try:
                self._update_queue.get_nowait()
            except asyncio.QueueEmpty:
                break
        self._spot_price = None
        self._spot_price_ts = None
        self._last_update = None
        self._publish_status()
        if self._status_task is not None:
            self._status_task.cancel()
            try:
                await self._status_task
            except asyncio.CancelledError:
                pass
            self._status_task = None
        logger.info("NatsOptionsFeed disconnected")

    async def fetch_chain(self, underlying: str) -> OptionsChainSnapshot | None:
        """Return latest cached options chain snapshot."""
        if not self._connected:
            logger.warning("fetch_chain called but not connected")
            return None

        if not self._streaming:
            await self.subscribe_chain(underlying)
            await asyncio.sleep(0.5)

        if not self._quotes:
            logger.warning("No quotes available for %s", underlying)
            return None

        return self._build_snapshot(underlying)

    # Reasonable fallback spot prices by underlying (updated periodically).
    # Used only if the live BBO has not been received within the wait window.
    _SPOT_FALLBACK: dict[str, float] = {
        "GC": GC.reference_price,  # Gold futures spot fallback (spec.reference_price)
        "CL": 75.0,  # WTI Crude
        "NG": 3.0,  # Natural Gas
        "SI": 33.0,  # Silver
    }

    def _fresh_spot(self) -> float | None:
        """Return the live spot price, or None if none has arrived or it is stale.

        Guards the subscription paths (subscribe / discovery retry / spot
        recalibration): a spot BBO that arrived and then aged past
        ``spot_stale_seconds`` must not seed a strike band. A stale cached spot
        is invalidated here (mirroring :meth:`_build_snapshot`) so a later fresh
        BBO has to re-seed before we subscribe again.
        """
        if self._spot_price is None or self._spot_price_ts is None:
            return None
        age = (datetime.now(timezone.utc) - self._spot_price_ts).total_seconds()
        if age > self._config.spot_stale_seconds:
            self._spot_price = None
            self._spot_price_ts = None
            return None
        return self._spot_price

    async def subscribe_chain(self, underlying: str) -> None:
        """Subscribe to options chain updates via NATS.

        Discovers the live chain via the bridge, sends one
        subscribe_options_underlying command per option root, and subscribes to
        the NATS BBO and trade subjects of each matched symbol.

        Re-subscribes if the real spot price arrives after our fallback
        subscription and drifts significantly, so we don't waste a
        subscription on strikes far away from the market.
        """
        if not self._connected or not self._nc:
            raise RuntimeError("Not connected to NATS")

        self._subscribe_requested_underlying = underlying
        self._last_error = None
        self._last_discovered_count = None
        self._last_matched_count = None
        if not self._quotes and not self._subscribed_symbols:
            self._awaiting_first_quote = True
        self._publish_status()

        # Subscribe to underlying futures BBO for spot price tracking
        await self._subscribe_spot(underlying)

        # Poll for live spot price up to 15 s, every 500 ms
        for _ in range(30):
            if self._fresh_spot() is not None:
                break
            await asyncio.sleep(0.5)

        # Only subscribe once a REAL, FRESH spot has arrived: a fallback-centered
        # or stale-aged band wastes the subscription on far strikes and
        # contaminates the snapshot. Failures caught so the retry task is created.
        spot = self._fresh_spot()
        if spot is not None:
            logger.info(
                "Spot price for %s options: %.2f (live)", underlying, spot
            )
            try:
                await self._do_subscribe_chain(underlying, spot)
            except Exception as exc:
                self._last_error = f"Options subscription failed: {exc}"
                logger.exception(
                    "options.subscribe_chain_failed underlying=%s", underlying
                )
        else:
            logger.warning(
                "No live spot for %s yet — deferring chain subscription to the "
                "retry loop",
                underlying,
            )

        # One wildcard trade subscription, so far-OTM and weekly prints we never
        # per-symbol subscribed still reach the UOA tap. It overlaps the
        # per-symbol subjects, so _on_wildcard_option_trade dedupes.
        if self._wildcard_trade_sub is None:
            self._wildcard_trade_sub = await self._nc.subscribe(
                self._wildcard_trade_subject(),
                cb=self._on_wildcard_option_trade,
                pending_msgs_limit=_OPTIONS_PENDING_MSGS_LIMIT,
                pending_bytes_limit=_OPTIONS_PENDING_BYTES_LIMIT,
            )

        # Start background task that resubscribes if the real spot drifts far
        # enough that our strike window no longer covers the ATM region.
        if self._spot_recalibration_task is None or self._spot_recalibration_task.done():
            self._spot_recalibration_task = asyncio.create_task(
                self._spot_recalibration_loop(underlying)
            )

        # Keep retrying in the background whenever the chain is missing, second
        # hand (incl. the deferred no-spot case), or a subscription error was
        # recorded on this attempt.
        retry_running = (
            self._discovery_retry_task is not None and not self._discovery_retry_task.done()
        )
        if (self._chain_needs_retry() or self._last_error) and not retry_running:
            self._discovery_retry_task = asyncio.create_task(
                self._discovery_retry_loop(underlying)
            )

    async def _do_subscribe_chain(self, underlying: str, spot: float) -> None:
        """Discover real listed options via the bridge, then subscribe.

        Never guesses symbols. Discovery uses the specific GC futures contract
        (e.g. ``GCM6``) from config — not the product root (``GC``). The bridge
        streams the whole chain per root via template 105
        (``MarketDataUpdateByUnderlying``), so we send one
        ``subscribe_options_underlying`` per distinct option root and subscribe
        to the BBO and trade subjects of each matched symbol.
        """
        contract = self._resolve_underlying_contract()
        exchange = self._config.exchange
        had_quotes = bool(self._quotes)
        existing_subscription_count = len(self._subscribed_symbols)

        logger.info(
            "Discovering %s options via bridge: contract=%s exchange=%s spot=%.2f",
            underlying,
            contract,
            exchange,
            spot,
        )
        self._discovery_in_progress = True
        self._publish_status()
        try:
            discovered = await self._discover_listed_options(contract, exchange, spot)
            self._last_discovered_count = len(discovered)
            if not self._trade_only:
                requested = self._candidate_option_contracts()
                returned = {
                    self._root_of(str(item.get("symbol", ""))) for item in discovered
                }
                self._missing_roots = [r for r in requested if r not in returned]
                if self._missing_roots and discovered:
                    # A root the bridge never answered for leaves a partial chain
                    # whose symbols are absent rather than wrong, so no
                    # downstream check can notice it (D-A1.4).
                    logger.warning(
                        "Options discovery returned no listings for %s: asked %s, got %s",
                        ", ".join(self._missing_roots),
                        ", ".join(requested),
                        ", ".join(sorted(returned)),
                    )
            if not discovered:
                logger.warning(
                    "No listed options discovered for contract=%s exchange=%s — "
                    "no subscription will be made (will retry on next recalibration)",
                    contract,
                    exchange,
                )
                return

            option_symbols = self._filter_discovered_options(discovered, spot)
            self._last_matched_count = len(option_symbols)
            if not option_symbols:
                logger.warning(
                    "Discovery returned %d instruments for %s but none matched filters "
                    "(products=%d, band=±$%.0f, max_dte=%d, spot=%.2f)",
                    len(discovered),
                    contract,
                    len(self._config.option_products),
                    self._config.strike_band_dollars,
                    self._config.max_days_to_expiry,
                    spot,
                )
                return

            logger.info(
                "Subscribing to %s options: spot=%.2f discovered=%d matched=%d",
                underlying,
                spot,
                len(discovered),
                len(option_symbols),
            )

            # Subscribe the whole chain per distinct root via template 105.
            for root in sorted({self._root_of(s) for s in option_symbols}):
                expiry = self._expiry_by_root.get(root)
                if expiry is None:
                    logger.warning(
                        "No expiration known for option root %s — skipping "
                        "subscribe_options_underlying",
                        root,
                    )
                    continue
                cmd = self._chain_subscribe_command(root, expiry, exchange)
                await self._nc.publish("rithmic.command", json.dumps(cmd).encode())

            if not self._trade_only:
                await self._sync_symbol_subscriptions(set(option_symbols))

            for symbol in option_symbols:
                if symbol in self._subscribed_symbols:
                    continue
                token = self._sanitize_token(symbol)
                bbo_sub = await self._nc.subscribe(
                    f"rithmic.options.bbo.{token}.{exchange}",
                    cb=self._on_option_bbo,
                    pending_msgs_limit=_OPTIONS_PENDING_MSGS_LIMIT,
                    pending_bytes_limit=_OPTIONS_PENDING_BYTES_LIMIT,
                )
                trade_sub = await self._nc.subscribe(
                    f"rithmic.options.trade.{token}.{exchange}",
                    cb=self._on_option_trade,
                    pending_msgs_limit=_OPTIONS_PENDING_MSGS_LIMIT,
                    pending_bytes_limit=_OPTIONS_PENDING_BYTES_LIMIT,
                )
                self._nats_subs.append(bbo_sub)
                self._nats_subs.append(trade_sub)
                self._subscribed_symbols.add(symbol)
                self._subscribed_tokens.add(token)

            self._streaming = bool(self._subscribed_symbols)
            if not had_quotes and existing_subscription_count == 0:
                self._awaiting_first_quote = True
            self._last_error = None
            logger.info(
                "Subscribed to %d option symbols for %s via NATS (spot=%.2f)",
                len(self._subscribed_symbols),
                underlying,
                spot,
            )
        except Exception as e:
            self._last_error = f"Options subscription failed: {e}"
            self._publish_status()
            raise
        finally:
            self._discovery_in_progress = False
            self._publish_status()

    def _filter_discovered_options(
        self,
        discovered: list[dict],
        spot: float,
        now: datetime | None = None,
    ) -> list[str]:
        """Apply product / strike / DTE filters to discovered instruments.

        Filters in order:
          1. put_call_indicator ∈ {C, P} and product_code ∈ effective allow-list
             (monthly option_products plus weekly_option_products)
          2. |strike − spot| ≤ strike_band_dollars
          3. expiration within the product's DTE cap (weekly_max_days_to_expiry
             for weekly products, else max_days_to_expiry); DTE==0 chains are
             kept all day, expired roots (DTE<0) are dropped.

        ``now`` is injectable for deterministic DTE tests; defaults to UTC now.
        """
        weekly_products = set(self._config.weekly_option_products)
        allowed_products = set(self._config.option_products) | weekly_products
        band = self._config.strike_band_dollars
        weekly_max_dte = self._config.weekly_max_days_to_expiry
        monthly_max_dte = self._config.max_days_to_expiry
        today = (now or datetime.now(timezone.utc)).date()

        kept: list[str] = []
        rejected = {"type": 0, "product": 0, "symbol": 0, "strike": 0, "dte": 0, "empty": 0}

        for instr in discovered:
            symbol = instr.get("symbol") or ""
            if not symbol:
                rejected["empty"] += 1
                continue

            pc = (instr.get("put_call_indicator") or "").upper()
            if pc not in ("C", "P"):
                rejected["type"] += 1
                continue

            product_code = (instr.get("product_code") or "").upper()
            if allowed_products and product_code not in allowed_products:
                rejected["product"] += 1
                continue

            if self._parse_symbol(symbol) is None:
                rejected["symbol"] += 1
                self._record_unparseable_symbol(
                    symbol,
                    f"symbol format unsupported for product_code={product_code or 'unknown'}",
                )
                continue

            strike = instr.get("strike_price") or 0.0
            if strike <= 0 or abs(strike - spot) > band:
                rejected["strike"] += 1
                continue

            max_dte = weekly_max_dte if product_code in weekly_products else monthly_max_dte

            # expiration_date format is YYYYMMDD (per Rithmic convention)
            exp_str = (instr.get("expiration") or "").strip()
            if len(exp_str) >= 8:
                try:
                    exp_date = datetime.strptime(exp_str[:8], "%Y%m%d").date()
                    dte = (exp_date - today).days
                    if dte < 0 or dte > max_dte:
                        rejected["dte"] += 1
                        continue
                except ValueError:
                    rejected["dte"] += 1
                    continue
            # if expiration is unparseable, keep it — better than silently dropping

            kept.append(symbol)

        logger.debug(
            "Discovery filter: kept=%d rejected=%s",
            len(kept),
            rejected,
        )
        if rejected["product"] or rejected["symbol"]:
            logger.info(
                "Discovery excluded unsupported option instruments: product=%d symbol=%d",
                rejected["product"],
                rejected["symbol"],
            )
        return kept

    def _candidate_option_contracts(self) -> list[str]:
        """Return candidate monthly option contract codes for the front chain.

        Both shipped symbologies now emit the codes from their own option-expiry
        walk (serial + quarterly) rather than from a futures chain: see
        ``EquityIndexOptionSymbology.candidate_monthly_contracts`` for ES/NQ and
        ``GCOptionSymbology.candidate_monthly_contracts`` for GC.

        The derivation below is the no-hook fallback, reached only by a symbology
        implementing no such method. It is wrong for gold in two ways, which is
        why GC stopped using it: it cannot reach a serial month, since no futures
        contract exists to derive one from, and the futures chain rolls on its own
        calendar, so after the roll to GCZ6 both codes sat past
        ``max_days_to_expiry``. See ``docs/gex-ladder-dark-buckets-2026-08-24.md``.
        """
        fn = getattr(self._symbology, "candidate_monthly_contracts", None)
        if fn is not None:
            return fn(self._calendar, date.today())
        calendar = self._calendar
        contract_symbol = self._resolve_underlying_contract()
        try:
            month_code = contract_symbol[2]
            year_digit = int(contract_symbol[3])
            today = date.today()
            year = (today.year // 10) * 10 + year_digit
            # 1-digit year: only the decade needs disambiguating; a resolved
            # contract is never more than ~a year stale.
            if year < today.year - 1:
                year += 10
            first = calendar.get_contract(month_code, year)
            contracts = [first, calendar.get_next_contract(first)]
        except (IndexError, ValueError, KeyError):
            contracts = calendar.get_contract_chain(date.today(), 2)
        codes: list[str] = []
        for contract in contracts:
            code = "OG" + contract.symbol[2:]
            if code not in codes:
                codes.append(code)
        return codes

    def _chain_cache_path(self, contract: str, exchange: str) -> Path | None:
        """Where this contract's chain is persisted, or None when disabled.

        Keyed by contract AND exchange rather than by product, which makes the
        roll hazard structural instead of a check somebody has to remember:
        GCZ6's options are not GCG7's, so after a roll the new contract simply
        finds no file rather than being handed the old one to reject.
        """
        if self._chain_cache_dir is None:
            return None
        return Path(self._chain_cache_dir) / f"{contract}_{exchange}.json"

    def _persist_chain(self, contract: str, exchange: str, instruments: list[dict]) -> None:
        """Save a first-hand chain so a later timeout has something to serve.

        Written to a temporary file and renamed, because a discovery can be in
        flight while another process reads, and a half-written JSON file would
        be indistinguishable from a corrupt one. Any failure is logged and
        swallowed: persistence is a convenience for the NEXT discovery and must
        never be able to fail the one that succeeded.
        """
        path = self._chain_cache_path(contract, exchange)
        if path is None or not instruments:
            return
        payload = {
            "saved_at": datetime.now(timezone.utc).isoformat(),
            "contract": contract,
            "exchange": exchange,
            "instruments": instruments,
        }
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(".json.tmp")
            tmp.write_text(json.dumps(payload), encoding="utf-8")
            os.replace(tmp, path)
        except Exception as exc:
            logger.warning("Could not persist options chain for %s %s: %s", contract, exchange, exc)

    def _load_cached_chain(self, contract: str, exchange: str) -> list[dict] | None:
        """Return the persisted chain for this contract, or None to refuse it.

        Refuses on four grounds, all of which read as "no cache" to the caller:
        the feature is off, no file exists, the file does not parse, or it is
        older than the age cap. On success it records the age, which is what
        makes the reuse visible in current_options_status rather than silent.
        """
        path = self._chain_cache_path(contract, exchange)
        if path is None or not path.exists():
            return None
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
            saved_at = datetime.fromisoformat(payload["saved_at"])
            instruments = payload["instruments"]
        except Exception as exc:
            logger.warning("Unreadable options chain cache at %s: %s", path, exc)
            return None

        if saved_at.tzinfo is None:
            saved_at = saved_at.replace(tzinfo=timezone.utc)
        age_days = (datetime.now(timezone.utc) - saved_at).total_seconds() / 86400.0
        if age_days > _CHAIN_CACHE_MAX_AGE_DAYS:
            logger.warning(
                "Refusing options chain cache for %s %s: %.1f days old, cap is %.1f",
                contract,
                exchange,
                age_days,
                _CHAIN_CACHE_MAX_AGE_DAYS,
            )
            return None
        if not instruments:
            return None

        self._cached_chain_age_days = age_days
        return instruments

    async def _discover_listed_options(
        self,
        contract: str,
        exchange: str,
        spot: float,
    ) -> list[dict]:
        """Ask the C# bridge for every listed option on this futures contract.

        Sends one ``list_options`` command carrying the ``underlying`` contract
        (which keeps the reply subject unchanged), the monthly OG codes, and the
        weekly ``option_products`` codes from config. It also carries the optional
        ``spot``, ``strike_band_dollars``, ``max_days_to_expiry`` and
        ``weekly_max_days_to_expiry`` filters so the bridge prunes BEFORE
        serialising: the merged 8.6k-instrument payload otherwise exceeds NATS's
        1MiB default and the publish fails.

        The bridge runs a template-109 ``SearchSymbols`` per monthly code and one
        narrow product-code search per weekly product, merges, dedupes, filters
        and publishes. :meth:`_filter_discovered_options` re-applies the same
        cuts, and each instrument's ``expiration`` seeds :attr:`_expiry_by_root`.
        """
        if not self._nc:
            return []

        subject = f"rithmic.options.discovered.{contract}.{exchange}"
        loop = asyncio.get_running_loop()
        reply_future: asyncio.Future[list[dict]] = loop.create_future()

        async def _on_reply(msg) -> None:
            if reply_future.done():
                return
            try:
                payload = json.loads(msg.data.decode("utf-8"))
                reply_future.set_result(payload.get("instruments") or [])
            except Exception as exc:
                reply_future.set_exception(exc)

        sub = await self._nc.subscribe(subject, cb=_on_reply)
        try:
            cmd = {
                "action": "list_options",
                "underlying": contract,
                "exchange": exchange,
                "option_contracts": self._candidate_option_contracts(),
                "option_products": list(self._config.weekly_option_products),
                "spot": spot,
                "strike_band_dollars": self._config.strike_band_dollars,
                "max_days_to_expiry": self._config.max_days_to_expiry,
                "weekly_max_days_to_expiry": self._config.weekly_max_days_to_expiry,
            }
            await self._nc.publish("rithmic.command", json.dumps(cmd).encode())

            try:
                # The bridge runs every search sequentially, 2 monthly CONTAINS
                # plus one narrow search per weekly product, ~70-110s live. 35s
                # suited the monthly-only burst and blanks the whole chain now.
                instruments = await asyncio.wait_for(
                    reply_future, timeout=_DISCOVERY_TIMEOUT_SECONDS
                )
            except asyncio.TimeoutError:
                logger.warning(
                    "Options discovery timed out after %.0fs for %s %s",
                    _DISCOVERY_TIMEOUT_SECONDS,
                    contract,
                    exchange,
                )
                # Serve the last chain the bridge confirmed, if recent enough.
                # Nothing downstream trusts it: the caller re-applies the strike
                # band and the DTE cut, so a stale file cannot leak an expiry.
                cached = self._load_cached_chain(contract, exchange)
                if cached is None:
                    return []
                logger.warning(
                    "Serving cached options chain for %s %s: %d instruments, %.1f days old",
                    contract,
                    exchange,
                    len(cached),
                    self._cached_chain_age_days or 0.0,
                )
                self._populate_expiry_map(cached)
                return cached

            # First-hand answer, so any earlier reuse stops being the story.
            self._cached_chain_age_days = None
            self._persist_chain(contract, exchange, instruments)
            self._populate_expiry_map(instruments)
            return instruments
        finally:
            try:
                await sub.unsubscribe()
            except Exception:
                pass

    def _populate_expiry_map(self, instruments: list[dict]) -> None:
        """Seed _expiry_by_root from discovered instruments' expiration dates."""
        for instr in instruments:
            symbol = instr.get("symbol") or ""
            if self._parse_symbol(symbol) is None:
                continue
            exp_str = (instr.get("expiration") or "").strip()
            if len(exp_str) < 8:
                continue
            try:
                exp_date = datetime.strptime(exp_str[:8], "%Y%m%d").date()
            except ValueError:
                continue
            self._expiry_by_root[self._root_of(symbol)] = expiry_datetime_utc(
                exp_date,
                self._config.expiry_local_time,
                self._config.expiry_timezone,
            )

    async def _spot_recalibration_loop(self, underlying: str) -> None:
        """Monitor spot drift and re-subscribe options if strike window becomes stale.

        Runs as long as the feed is streaming. Checks every 60 s; if the real
        spot has moved more than half the dollar strike band away from the spot
        used at last subscription, we expand the strike window by subscribing
        the new range (existing strikes stay subscribed — bridge dedups). Each
        tick also evicts cached quotes whose exact expiry instant has passed.
        """
        last_sub_spot = self._spot_price or self._spot_fallback.get(
            underlying, self._default_spot_fallback
        )
        # Trigger re-subscription once spot drifts past half the dollar strike
        # band (the actual subscription filter), not the legacy percentage knob.
        drift_dollars = self._config.strike_band_dollars * 0.5

        while self._streaming and self._connected:
            try:
                await asyncio.sleep(60)

                self._evict_expired_quotes()

                current_spot = self._fresh_spot()
                if current_spot is None or current_spot <= 0:
                    continue

                drift = abs(current_spot - last_sub_spot)
                if drift < drift_dollars:
                    continue

                logger.info(
                    "Options re-subscription triggered: spot drifted $%.2f "
                    "(from %.2f to %.2f, threshold $%.2f)",
                    drift,
                    last_sub_spot,
                    current_spot,
                    drift_dollars,
                )
                await self._do_subscribe_chain(underlying, current_spot)
                last_sub_spot = current_spot
            except asyncio.CancelledError:
                break
            except Exception:
                logger.exception("Error in options spot recalibration loop")

    def _evict_expired_quotes(self) -> None:
        """Drop cached quotes whose exact expiry instant has already passed."""
        now = datetime.now(timezone.utc)
        expired = [sym for sym, q in self._quotes.items() if q.expiration <= now]
        for sym in expired:
            del self._quotes[sym]
        if expired:
            logger.info("options.expired_quotes_evicted count=%d", len(expired))

    def _chain_needs_retry(self) -> bool:
        """True while the chain is missing, unsubscribed, or served off disk.

        A cached chain populates the same two fields a first-hand one does, so
        a count-and-symbols test reads the fallback as recovery and stands down
        on the one state the retry exists to escape (D487).
        """
        if self._cached_chain_age_days is not None:
            return True
        return not (self._last_discovered_count and self._subscribed_symbols)

    async def _discovery_retry_loop(self, underlying: str) -> None:
        """Retry chain discovery after an empty or second-hand outcome.

        Discovery only runs once per subscribe; spot-drift recalibration aside,
        a single failure (timeout / empty reply) otherwise leaves the chain
        blank until the next contract roll, and a timeout that fell back to the
        cache leaves it stale for as long. This loop re-attempts on a
        60s, 120s, then 300s-repeating backoff (discovery itself costs
        ~70-110s, so no sub-60s retries) and self-cancels the moment a
        first-hand chain is actually subscribed.
        """
        attempt = 0
        while self._connected:
            # Already recovered (this path or recalibration) — stop retrying.
            if not self._chain_needs_retry():
                return

            attempt += 1
            delay = 60 if attempt == 1 else (120 if attempt == 2 else 300)
            try:
                await asyncio.sleep(delay)
            except asyncio.CancelledError:
                break

            if not self._connected:
                break
            # Don't burn discovery cost while the market is closed or another
            # discovery (subscribe / recalibration) is already running.
            if not self._market_hours.is_open() or self._discovery_in_progress:
                continue

            # Keep deferring until a real, fresh spot arrives — never subscribe a
            # fallback-centered or stale-aged band (spot provenance guard,
            # P9.6/9.19).
            spot = self._fresh_spot()
            if spot is None:
                continue
            try:
                await self._do_subscribe_chain(underlying, spot)
            except asyncio.CancelledError:
                break
            except Exception:
                logger.exception("Error in options discovery retry loop")

            self._publish_status()
            if not self._chain_needs_retry():
                return

    async def stream(self) -> AsyncIterator[OptionsChainSnapshot]:
        """Yield options chain snapshots as they become available."""
        while self._streaming:
            try:
                snapshot = await asyncio.wait_for(self._update_queue.get(), timeout=1.0)
                yield snapshot
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                break

    def provides_greeks(self) -> bool:
        """NATS/Rithmic does not provide greeks — compute client-side."""
        return False

    def is_streaming(self) -> bool:
        """NATS provides real-time streaming data."""
        return True

    def is_market_open(self) -> bool:
        """Check if this feed's options market is open (instance market hours)."""
        return self._market_hours.is_open()

    def get_status(self) -> FeedStatus:
        """Return current feed status."""
        connected, message = self.current_options_status()
        return FeedStatus(
            connected=connected,
            streaming=self._streaming and bool(self._subscribed_symbols),
            market_open=self.is_market_open(),
            last_update=self._last_update,
            provider="nats",
            error=message if not connected else None,
        )

    # ── Spot price tracking ─────────────────────────────────────────────────

    async def _subscribe_spot(self, underlying: str) -> None:
        """Subscribe to underlying futures BBO for spot price.

        Resolves the futures contract symbol via the injected
        :class:`ActiveInstrumentProvider` when available (so we honour
        operator override + bridge-driven roll). Falls back to the GC spec's
        contract calendar (``self._calendar``) when no provider is set —
        e.g. tests, or callers that haven't migrated yet.
        """
        futures_symbol = self._resolve_spot_symbol(underlying)

        subject = f"rithmic.bbo.{futures_symbol}.{self._config.exchange}"
        self._spot_sub = await self._nc.subscribe(
            subject,
            cb=self._on_spot_bbo,
            pending_msgs_limit=_OPTIONS_PENDING_MSGS_LIMIT,
            pending_bytes_limit=_OPTIONS_PENDING_BYTES_LIMIT,
        )
        logger.info("Subscribed to spot BBO: %s (underlying=%s)", subject, underlying)

    def _resolve_spot_symbol(self, underlying: str) -> str:
        """Pick the active futures contract symbol for the given underlying."""
        if self._instrument_provider is not None:
            try:
                # `get_symbol()` returns the contract symbol portion only
                # (e.g. "GCM6"), already accounting for override + push cache.
                return self._instrument_provider.get_symbol()
            except Exception:
                logger.exception(
                    "options.spot_resolve_via_provider_failed underlying=%s — "
                    "falling back to calendar", underlying,
                )

        contract = self._calendar.get_front_month(date.today())
        return contract.symbol

    @staticmethod
    def _tick_getter(tick):
        """Return a (key) -> value accessor that works for both array and map
        MessagePack encodings.

        C# ``[MessagePackObject]`` with integer ``[Key(N)]`` attributes
        serialises as an array by default, so Python deserialises to a list
        indexed by key number. We also accept dict for forward compatibility.
        """
        if isinstance(tick, (list, tuple)):

            def _get(key: int, default=None):
                return tick[key] if key < len(tick) else default

            return _get
        return lambda key, default=None: tick.get(key, default)

    async def _on_spot_bbo(self, msg) -> None:
        """Handle underlying futures BBO for spot price tracking."""
        try:
            tick = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
            g = self._tick_getter(tick)
            bid = g(_K_BID_PRICE, 0.0) or 0.0
            ask = g(_K_ASK_PRICE, 0.0) or 0.0
            if bid > 0 and ask > 0:
                self._spot_price = (bid + ask) / 2
            elif bid > 0:
                self._spot_price = bid
            elif ask > 0:
                self._spot_price = ask
            else:
                return
            self._spot_price_ts = datetime.now(timezone.utc)
        except Exception as e:
            logger.debug("Failed to parse spot BBO: %s", e)

    # ── Option BBO handling ─────────────────────────────────────────────────

    def _resolve_expiry(self, symbol: str, parsed: dict) -> datetime:
        """Resolve an option's expiration as a tz-aware UTC datetime.

        Prefers the real expiration carried by discovery (``_expiry_by_root``).
        Falls back to an EXACT computation when the root is unknown: weeklies use
        their nth-week weekday, monthlies use the third-Friday rule — never the
        blanket third-Friday heuristic that mis-dated every weekly family.
        """
        expiry = self._expiry_by_root.get(self._root_of(symbol))
        if expiry is not None:
            return expiry
        return resolve_option_expiry_datetime(
            symbol,
            parsed,
            self._config.expiry_local_time,
            self._config.expiry_timezone,
        )

    async def _on_option_bbo(self, msg) -> None:
        """Handle option BBO messages from NATS."""
        try:
            tick = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
            g = self._tick_getter(tick)
            symbol = g(_K_SYMBOL, "") or ""

            # Parse-based acceptance: monthly + weekly spaced roots parse; any
            # other symbol (futures, event contracts, garbage) is recorded once.
            parsed = self._parse_symbol(symbol)
            if not parsed:
                self._record_unparseable_symbol(
                    symbol or "<missing>",
                    "BBO received for unsupported symbol format",
                )
                return

            ssboe = g(_K_SSBOE, 0) or 0
            usecs = g(_K_USECS, 0) or 0
            if ssboe:
                ts = datetime.fromtimestamp(ssboe + usecs / 1_000_000, tz=timezone.utc)
            else:
                ts = datetime.now(timezone.utc)

            expiration = self._resolve_expiry(symbol, parsed)

            incoming_bid = g(_K_BID_PRICE, 0.0) or 0.0
            incoming_ask = g(_K_ASK_PRICE, 0.0) or 0.0

            # OptionQuote is frozen, so carry prior volume / OI / last forward or
            # a BBO update wipes what the trade stream set. The OI carrier
            # (template 158) arrives BBO-typed with bid==ask==0: carry those too.
            prior = self._quotes.get(symbol)
            if incoming_bid <= 0 and incoming_ask <= 0 and prior is not None:
                bid = prior.bid
                ask = prior.ask
            else:
                bid = incoming_bid
                ask = incoming_ask
            incoming_oi = int(g(_K_OPEN_INTEREST, 0) or 0)
            prior_oi = prior.open_interest if prior else 0
            open_interest = incoming_oi if incoming_oi > 0 else prior_oi

            quote = OptionQuote(
                symbol=symbol,
                underlying=self._config.underlying,
                strike=parsed["strike"],
                expiration=expiration,
                option_type=(
                    OptionType.CALL if parsed["option_type"] == "CALL" else OptionType.PUT
                ),
                bid=bid or 0.0,
                ask=ask or 0.0,
                volume=prior.volume if prior else 0,
                open_interest=open_interest,
                timestamp=ts,
                last=prior.last if prior else None,
                delta=None,
                gamma=None,
                iv=None,
                is_weekly=parsed["is_weekly"],
            )

            self._quotes[symbol] = quote
            self._last_update = ts
            if self._awaiting_first_quote:
                self._awaiting_first_quote = False
                self._publish_status()

            # Debounce snapshot emission, skipped whole on a trade-only tap that
            # has no snapshot consumer (D236). The BBO handling ABOVE must keep
            # running either way: it caches the quote the trade path reads.
            if not self._trade_only:
                now_mono = time.monotonic()
                debounce_s = self._config.snapshot_debounce_ms / 1000.0
                if now_mono - self._last_snapshot_time >= debounce_s:
                    self._last_snapshot_time = now_mono
                    snapshot = self._build_snapshot(self._config.underlying)
                    if snapshot:
                        self._enqueue_snapshot(snapshot)

        except Exception as e:
            logger.debug("Failed to handle option BBO: %s", e)

    # ── Option trade handling ───────────────────────────────────────────────

    async def _on_option_trade(self, msg) -> None:
        """Handle option trade messages from NATS and feed UOA detection."""
        try:
            tick = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
            g = self._tick_getter(tick)
            symbol = g(_K_SYMBOL, "") or ""

            # Parse-based acceptance: monthly + weekly spaced roots parse; any
            # other symbol (futures, event contracts, garbage) is recorded once.
            parsed = self._parse_symbol(symbol)
            if not parsed:
                self._record_unparseable_symbol(
                    symbol or "<missing>", "trade received for unsupported symbol format"
                )
                return

            ssboe = g(_K_SSBOE, 0) or 0
            usecs = g(_K_USECS, 0) or 0
            if ssboe:
                ts = datetime.fromtimestamp(ssboe + usecs / 1_000_000, tz=timezone.utc)
            else:
                ts = datetime.now(timezone.utc)

            price = g(_K_TRADE_PRICE, 0.0) or 0.0
            size = int(g(_K_TRADE_SIZE, 0) or 0)
            trade_volume = int(g(_K_TRADE_VOLUME, 0) or 0)

            expiration = self._resolve_expiry(symbol, parsed)
            option_type = (
                OptionType.CALL if parsed["option_type"] == "CALL" else OptionType.PUT
            )

            # Rebuild the cached quote preserving bid/ask, updating last/volume.
            # Rithmic key 8 is cumulative session volume when present; otherwise
            # accumulate locally from trade sizes.
            prior = self._quotes.get(symbol)
            is_snapshot = bool(g(_K_IS_SNAPSHOT, False))
            if is_snapshot:
                # A subscription snapshot restates a trade that already happened, so it
                # moves last and nothing else (D-B7b).
                volume = prior.volume if prior else 0
            else:
                volume = trade_volume if trade_volume > 0 else ((prior.volume if prior else 0) + size)
            incoming_oi = int(g(_K_OPEN_INTEREST, 0) or 0)
            prior_oi = prior.open_interest if prior else 0
            open_interest = incoming_oi if incoming_oi > 0 else prior_oi

            quote = OptionQuote(
                symbol=symbol,
                underlying=self._config.underlying,
                strike=parsed["strike"],
                expiration=expiration,
                option_type=option_type,
                bid=prior.bid if prior else 0.0,
                ask=prior.ask if prior else 0.0,
                volume=volume,
                open_interest=open_interest,
                timestamp=ts,
                last=price,
                delta=prior.delta if prior else None,
                gamma=prior.gamma if prior else None,
                iv=prior.iv if prior else None,
                is_weekly=parsed["is_weekly"],
            )
            self._quotes[symbol] = quote
            self._last_update = ts

            # A trade is a live quote here, so it clears the gate a BBO would;
            # without this a trade-only tap reports "Waiting for first live
            # options quote" forever. After the parse check, so a bad symbol cannot.
            if self._awaiting_first_quote:
                self._awaiting_first_quote = False
                self._publish_status()

        except Exception as e:
            logger.debug("Failed to handle option trade: %s", e)
            return

        if is_snapshot:
            self._snapshot_frames_skipped += 1
            if self._snapshot_frames_skipped in (1, 100) or (
                self._snapshot_frames_skipped % 1000 == 0
            ):
                logger.info(
                    "Skipped option snapshot frame for %s (%d this process)",
                    symbol,
                    self._snapshot_frames_skipped,
                )
            return

        trade = self._build_option_trade(msg)
        if trade is not None and self._trade_callback is not None:
            try:
                await self._trade_callback(trade)
            except Exception:
                logger.exception("Option trade callback failed for %s", symbol)

    def _build_option_trade(self, msg, *, record_unparseable: bool = True) -> OptionTrade | None:
        """Parse a NATS option-trade message into an OptionTrade.

        Pure parse/deserialize: unpacks the tick, rejects unsupported symbols
        (logged once), resolves the expiry, and builds the trade. bid/ask are
        carried from the cached quote (read-only) and are None when no quote is
        cached yet — so this helper never mutates the chain snapshot and is safe
        to call from the wildcard tap for unsubscribed symbols.

        ``record_unparseable`` is False on the wildcard path: that subject sees
        every option print on the exchange, so an unparseable symbol there is
        the norm and must not grow the unsupported-symbol set or log a warning.

        Returns None for a subscription snapshot frame, which restates a print
        that already happened and so must never reach UOA a second time.
        """
        try:
            tick = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
            g = self._tick_getter(tick)
            if g(_K_IS_SNAPSHOT, False):
                return None
            symbol = g(_K_SYMBOL, "") or ""

            parsed = self._parse_symbol(symbol)
            if not parsed:
                if record_unparseable:
                    self._record_unparseable_symbol(
                        symbol or "<missing>", "trade received for unsupported symbol format"
                    )
                else:
                    logger.debug("Skipping unparseable wildcard option symbol %s", symbol)
                return None

            ssboe = g(_K_SSBOE, 0) or 0
            usecs = g(_K_USECS, 0) or 0
            if ssboe:
                ts = datetime.fromtimestamp(ssboe + usecs / 1_000_000, tz=timezone.utc)
            else:
                ts = datetime.now(timezone.utc)

            price = g(_K_TRADE_PRICE, 0.0) or 0.0
            size = int(g(_K_TRADE_SIZE, 0) or 0)
            aggressor_code = int(g(_K_AGGRESSOR, 0) or 0)
            exchange = g(_K_EXCHANGE, "") or self._config.exchange

            expiration = self._resolve_expiry(symbol, parsed)

            if aggressor_code == 1:
                aggressor = TradeSide.BUY
            elif aggressor_code == 2:
                aggressor = TradeSide.SELL
            else:
                aggressor = None

            prior = self._quotes.get(symbol)
            bid = prior.bid if prior and prior.bid > 0 else None
            ask = prior.ask if prior and prior.ask > 0 else None

            # Tape-print identity — same recipe as the raw options_trades row.
            source_trade_id = f"{symbol}:{ssboe}:{usecs}"

            return OptionTrade(
                timestamp=ts,
                symbol=symbol,
                underlying=self._config.underlying,
                strike=parsed["strike"],
                expiry=expiration,
                option_type=(
                    OptionSide.CALL if parsed["option_type"] == "CALL" else OptionSide.PUT
                ),
                price=price,
                size=size,
                exchange=exchange,
                bid=bid,
                ask=ask,
                aggressor=aggressor,
                underlying_price=self._spot_price,
                source_trade_id=source_trade_id,
                contract_multiplier=self._contract_multiplier,
            )
        except Exception as e:
            logger.debug("Failed to build option trade: %s", e)
            return None

    async def _on_wildcard_option_trade(self, msg) -> None:
        """Handle option trades on the wildcard subject for far-OTM UOA.

        NATS delivers each specific-symbol trade twice once both the per-symbol
        subscription and the wildcard subscription are active. Symbols already
        in :attr:`_subscribed_symbols` are handled (and quote-cached) by
        :meth:`_on_option_trade`, so they are dropped here to avoid double
        counting. The drop is taken straight off ``msg.subject`` — shape
        ``rithmic.options.trade.{token}.{exchange}`` — so an already-subscribed
        print never pays for a second msgpack unpack. Every other parseable
        trade is forwarded to the UOA callback WITHOUT touching the quote cache
        — an unsubscribed strike must never pollute the chain snapshot.
        """
        subject = getattr(msg, "subject", "") or ""
        parts = subject.split(".")
        if len(parts) >= 4 and parts[3] in self._subscribed_tokens:
            return

        trade = self._build_option_trade(msg, record_unparseable=False)
        if trade is None:
            return

        # Second-line guard: the symbol from the unpacked tick must also not be
        # one we already cover per-symbol (covers any subject/token skew).
        if trade.symbol in self._subscribed_symbols:
            return

        if self._trade_callback is not None:
            try:
                await self._trade_callback(trade)
            except Exception:
                logger.exception(
                    "Wildcard option trade callback failed for %s", trade.symbol
                )

    # ── Snapshot building ───────────────────────────────────────────────────

    def _build_snapshot(self, underlying: str) -> OptionsChainSnapshot | None:
        """Build a snapshot from cached quotes, tagging spot provenance.

        ``spot_source`` is ``live`` when the futures BBO is fresher than
        ``spot_stale_seconds``, ``stale`` when a spot was seen but has aged past
        that window (the cached spot is then invalidated so a later fresh BBO
        must re-seed it), and ``fallback`` when no live spot has arrived at all.
        The engine only runs the pipeline when this is ``live``.
        """
        if not self._quotes:
            return None

        now = datetime.now(timezone.utc)
        stale_after = self._config.spot_stale_seconds
        if self._spot_price is not None and self._spot_price_ts is not None:
            age = (now - self._spot_price_ts).total_seconds()
            if age <= stale_after:
                spot_source = "live"
                spot = self._spot_price
            else:
                spot_source = "stale"
                spot = self._spot_price
                # Invalidate so a fresh BBO must re-seed before we price again.
                self._spot_price = None
                self._spot_price_ts = None
        else:
            spot_source = "fallback"
            spot = self._spot_fallback.get(underlying, self._default_spot_fallback)

        return OptionsChainSnapshot(
            underlying=underlying,
            spot_price=spot,
            quotes=list(self._quotes.values()),
            timestamp=self._last_update or now,
            provider="nats",
            spot_source=spot_source,
        )

    def reset_session_volumes(self) -> None:
        """Zero the cached per-symbol session volume at the daily boundary.

        Rithmic key-8 session volume is cumulative across the day; without a
        reset the first quote of the new session would carry yesterday's volume
        forward until a fresh key-8 value arrives. OptionQuote is frozen, so each
        cached quote is rebuilt with ``volume=0`` (all other fields preserved).
        Called from the DST-guarded end-of-day boundary alongside the UOA volume
        recording.
        """
        from dataclasses import replace

        rebuilt = 0
        for symbol, quote in list(self._quotes.items()):
            if quote.volume:
                self._quotes[symbol] = replace(quote, volume=0)
                rebuilt += 1
        logger.info("options.session_volume_reset symbols=%d", rebuilt)

    # ── Expiration discovery ────────────────────────────────────────────────

    def _discover_expirations(self) -> None:
        """Generate next N monthly expirations for GC options."""
        from datetime import date

        today = date.today()
        expirations = []

        for i in range(self._config.expirations_months):
            month = today.month + i
            year = today.year
            while month > 12:
                month -= 12
                year += 1

            exp_date = get_third_friday(year, month)
            if exp_date > today:
                expirations.append(
                    datetime(exp_date.year, exp_date.month, exp_date.day, tzinfo=timezone.utc)
                )

        self._available_expirations = expirations
        logger.info("Discovered %d expirations", len(expirations))

    # ── Properties ──────────────────────────────────────────────────────────

    @property
    def spot_price(self) -> float | None:
        """Current spot price of the underlying."""
        return self._spot_price

    @property
    def subscribed_count(self) -> int:
        """Number of subscribed option symbols."""
        return len(self._subscribed_symbols)

    @property
    def quote_count(self) -> int:
        """Number of cached quotes."""
        return len(self._quotes)

    @property
    def queue_overflow_drops(self) -> int:
        """Number of snapshots dropped due to queue overflow."""
        return self._queue_overflow_drops

    @property
    def snapshot_frames_skipped(self) -> int:
        """Vendor snapshot frames seen and not counted as prints (B7)."""
        return self._snapshot_frames_skipped

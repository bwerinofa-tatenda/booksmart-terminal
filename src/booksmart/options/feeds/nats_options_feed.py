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

# Rithmic UpdateBits for a template-105 chain subscription that only reads
# prints: LAST_TRADE | OPEN_INTEREST, dropping BBO. Measured 2026-08-21 over 90s
# on the live stream, 745,552 option BBO messages against 74 option trades, so
# this is the whole of the traffic and every strike and expiration is kept.
# Open interest stays because session_volume / open_interest is the core UOA
# ratio, and side classification is unaffected because the exchange aggressor
# rides on the trade itself.
_TRADE_ONLY_UPDATE_BITS = 1 | 2048
_TICK_TRADE = 1
_TICK_BBO = 2

# Hard cap on the distinct unsupported-symbol set so a noisy tape (or the
# wildcard tap, before it stopped recording) can never grow it without bound.
_UNSUPPORTED_SYMBOLS_CAP = 512

# Per-subscription client-side pending buffers for the high-rate options BBO,
# per-symbol trade, wildcard-trade, and spot-BBO subjects. Set explicitly, just
# under the nats-py default msgs limit (500K vs 512*1024) with the bytes limit
# at the nats-py default, so that while run_stream is paused on the loop (e.g.
# the 30-min pipeline pre-Phase-B, or any future stall) the buffer is bounded
# and an overflow surfaces *visibly* via SlowConsumerError -> error_cb rather
# than silently. A dropped BBO update is harmless — the next quote supersedes it
# and the pipeline reads the latest cached quotes. Trade drops are NOT
# idempotent (each lost print drops a UOA execution and its accumulated volume);
# they are tolerated only because overflow requires an extreme, loudly-alerted
# stall, well past the point Phase B's offload was built to prevent.
_OPTIONS_PENDING_MSGS_LIMIT = 500_000
_OPTIONS_PENDING_BYTES_LIMIT = 128 * 1024 * 1024  # 128 MiB

# How long the bridge gets to answer one list_options command. It runs every
# search sequentially - 2 monthly CONTAINS plus one narrow search per weekly
# product - so the walk is long by construction. Measured 2026-08-20 at the
# COMEX reopen, a HEALTHY walk spent at most 140.7s of this, about 6% of
# margin, on a gateway whose heartbeat RTT was a normal 251-357 ms. So a
# timeout here is the expected outcome of a slow night rather than the
# signature of an outage, which is what makes the cache below worth having.
# A module constant rather than a literal so a test can collapse it.
_DISCOVERY_TIMEOUT_SECONDS = 150.0

# Oldest persisted chain still worth serving. The cap is not about expiry,
# which _filter_discovered_options already handles on every reuse by dropping
# any root whose DTE has gone negative against today. It is about the strike
# band: spot drifts, and a chain discovered around a spot far from today's
# brackets the wrong strikes even where every root in it is still listed.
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
        # what bare construction and the tests get, so nothing about the
        # pre-F3a behaviour changes unless a directory is wired in.
        self._chain_cache_dir = chain_cache_dir
        # Age in days of the chain currently in use, when it came off disk;
        # ``None`` means the bridge answered and the chain is first-hand.
        self._cached_chain_age_days: float | None = None
        self._shared_nc = shared_nats_client
        self._own_nc: NatsClient | None = None
        self._nats_url = nats_url or "nats://nats:4222"

        # Option-symbol grammar (WP7b symbology injection). A ``symbology`` object
        # exposes ``.parse(symbol) -> dict | None`` (the WP1c ``GCOptionSymbology``
        # pattern). ``None`` binds the module-level GC ``parse_option_symbol`` — so
        # the GC feed stays byte-identical AND pays no extra call layer. The
        # ES/NQ UOA tap passes its spec symbology so CME symbols parse.
        # The whole object is also kept for B1a/B1b strategy discovery
        # (``candidate_monthly_contracts`` / ``settlement_contract`` via getattr);
        # ``None`` and GC symbology objects lack those methods → GC code paths.
        self._symbology = symbology
        self._parse_symbol = symbology.parse if symbology is not None else parse_option_symbol
        # Contract multiplier ($/point) stamped on every emitted ``OptionTrade`` so
        # premium math is spec-correct (GC 100, ES 50, NQ 20). Default 100 keeps GC
        # byte-identical.
        self._contract_multiplier = contract_multiplier

        # Per-instance spot fallback (Fable minor b): the class ``_SPOT_FALLBACK``
        # table (GC + commodity defaults) plus, for a spec-injected tap (ES/NQ), the
        # active product's ``reference_price`` keyed by ITS underlying — so an ES/NQ
        # tap seeds ~7550 / ~29950, not GC's 4185. GC / bare construction passes
        # ``spot_fallback=None`` → the class table + GC default, byte-identical.
        self._spot_fallback = dict(self._SPOT_FALLBACK)
        if spot_fallback is not None:
            self._spot_fallback[self._config.underlying] = spot_fallback
            self._default_spot_fallback = spot_fallback
        else:
            self._default_spot_fallback = GC.reference_price

        # Product contract calendar (B1c de-gold): threaded from the ACTIVE
        # ProductSpec by ``create_uoa_tap_feed``; ``None`` (GC / bare
        # construction) binds GC's calendar — byte-identical. Feeds the
        # discovery seed codes (B1a), settlement resolution (B1b) and the
        # spot/underlying fallback when no ActiveInstrumentProvider is injected.
        self._calendar = calendar if calendar is not None else GC.calendar
        # Product market hours (B1d de-gold): gates the discovery retry loop and
        # ``is_market_open()`` / FeedStatus, so an ES/NQ tap honors the
        # 16:15–16:30 ET equity halt + CME-equity holidays instead of GC's
        # COMEX hours. ``None`` binds GC hours — byte-identical.
        self._market_hours = market_hours if market_hours is not None else GC.market_hours

        # Optional ActiveInstrumentProvider injected via set_instrument_provider().
        # When set, `_subscribe_spot` reads the spot futures symbol from the
        # provider (which routes through the bridge-driven cache) instead of
        # computing it locally from the calendar. None falls back to legacy
        # calendar-based resolution for backwards compatibility.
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
        self._awaiting_first_quote = False
        self._unsupported_symbols_logged: set[str] = set()
        self._unsupported_cap_hit = False
        # Engine-driven degraded reason: set when the options pipeline skips a
        # cycle because the snapshot spot was not live (stale/fallback), cleared
        # once live spot resumes. Folded into current_options_status so a
        # subscribed+quoting feed does not keep reporting healthy while every
        # pipeline cycle is being skipped.
        self._spot_degraded_reason: str | None = None

        # Subscribed option symbols, plus the parallel set of NATS-sanitized
        # subject tokens (space -> '_'). The token set lets the wildcard trade
        # handler drop an already-subscribed print straight off msg.subject,
        # before paying for the msgpack unpack.
        self._subscribed_symbols: set[str] = set()
        self._subscribed_tokens: set[str] = set()
        self._nats_subs: list = []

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

        # Trade-only tap (D236). Set by ``create_uoa_tap_feed``, which never
        # hands its feed to ``OptionsEngine``, so nothing calls ``stream()`` and
        # nothing drains ``_update_queue`` below. With it set, ``_on_option_bbo``
        # skips building a snapshot no consumer exists for. ``False`` is every
        # engine-fed feed, which keeps GC byte-identical.
        self._trade_only = trade_only

        # Stream queue for snapshot updates
        self._update_queue: asyncio.Queue[OptionsChainSnapshot] = asyncio.Queue(maxsize=100)
        self._queue_overflow_drops = 0

        # Last update timestamp
        self._last_update: datetime | None = None

        # Error state
        self._last_error: str | None = None

        # Available expirations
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
        """Return the GC futures contract a chain settles into.

        Monthly OG roots (4 chars) embed their settlement contract month —
        ``OGQ6`` exercises into ``GCQ6`` — so the definitional slice applies
        (live-verified in Phase 2). The front-month calendar must NOT be used
        here: ``get_front_month(2026-07-28)`` is GCV6 because the calendar
        liquidity-rolls off GCQ6 on 2026-06-30, which would point the live
        monthly subscription at a contract its chain never settles into.

        Weekly roots (5 chars, e.g. ``G1RM6``) settle into the underlying of
        the first monthly OG expiry on/after their own expiry (CME listing
        rule), anchored to the real monthly expiries discovery seeded into
        ``_expiry_by_root`` (probe-pinned 2026-06-04: GCQ6 streamed every
        weekly family). The front-month calendar is only a fallback — its
        early roll would mis-anchor weeklies expiring in the back half of a
        monthly window (a July-2 weekly belongs to GCQ6, not GCV6).
        """
        fn = getattr(self._symbology, "settlement_contract", None)
        if fn is not None:
            # Equity-index path (B1b): monthly options settle into the first
            # quarterly future expiring ON/after the option (inclusive); weekly/
            # daily/EOM strictly AFTER (equity FND == expiry). GC keeps the OG
            # embed / discovery-anchored logic below. NOTE: never read the
            # discovery payload's per-instrument ``underlying`` — the bridge
            # computes it as 'GC'+root[2:] (informational-only).
            return fn(root, expiry, self._calendar)
        if len(root) == 4:
            return "GC" + root[2:]
        monthly_after = [
            (exp, monthly_root)
            for monthly_root, exp in self._expiry_by_root.items()
            if len(monthly_root) == 4 and exp.date() >= expiry.date()
        ]
        if monthly_after:
            return "GC" + min(monthly_after)[1][2:]
        return self._calendar.get_front_month(expiry.date()).symbol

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

    def _chain_subscribe_command(self, root: str, expiry: datetime, exchange: str) -> dict:
        """Build the template-105 chain subscribe command for one option root.

        Shared by the initial subscribe and the post-bridge-restart resubscribe
        because the two must agree on the update bits. A restarted bridge
        rebuilds its subscription registry from these commands, so bits carried
        on only one of the paths come back as full quote traffic at the next
        bridge restart, which is the point nobody is watching for it.

        The field is omitted entirely rather than sent as the default, so an
        older bridge that has never heard of it resolves what it hardcodes.
        """
        cmd = {
            "action": "subscribe_options_underlying",
            "underlying": self._underlying_for_root(root, expiry),
            "exchange": exchange,
            "expiration_date": expiry.strftime("%Y%m%d"),
        }
        if self._trade_only:
            cmd["update_bits"] = _TRADE_ONLY_UPDATE_BITS
        return cmd

    async def resubscribe_after_bridge_restart(self) -> int:
        """Re-send template-105 chain subscriptions after a bridge restart.

        A restarted bridge loses its in-memory subscription registry while the
        Python-side state (subscribed symbols, NATS subjects, quotes) survives,
        so only the subscribe_options_underlying commands need re-sending —
        no re-discovery, no NATS subject changes. Re-sending is idempotent on
        the bridge (a benign refresh). Returns the number of commands sent;
        never raises.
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
            logger.info(
                "Re-sent %d option chain subscriptions after bridge restart", sent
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

        # Quoting off a chain the bridge never re-confirmed. Same class of
        # state as the spot check above — the feed works, but not fully — so
        # it gets the same treatment rather than a silent pass, and the age is
        # in the message because a chain hours old and one six days old are
        # very different things to a reader.
        if self._cached_chain_age_days is not None:
            return False, (
                f"Serving cached options chain, {self._cached_chain_age_days:.1f} days old"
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
            # Create own connection. ping_interval is left at the nats-py
            # default — the server write_deadline (30s) guards a stalled
            # consumer; tighter client pings would only churn reconnects during
            # a loop stall. Pending limits are set per-subscription below.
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

        # Only subscribe the chain once a REAL, FRESH spot has arrived.
        # Subscribing a fallback-centered — or stale-aged — strike band wastes a
        # subscription on strikes far from the market and contaminates the
        # snapshot; defer to the retry loop (below), which re-attempts once a
        # live BBO lands. A discovery/subscription failure is caught here so the
        # retry/recalibration tasks ALWAYS get created (a single restart-time
        # failure otherwise leaves the chain blank until the next roll).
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

        # Subscribe once to the wildcard trade subject so far-OTM / weekly
        # option prints we never per-symbol subscribed still reach the UOA tap.
        # The per-symbol subscriptions above and this wildcard both deliver the
        # same specific-symbol trade, so _on_wildcard_option_trade dedupes.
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

        # Keep retrying in the background whenever discovery came back empty,
        # nothing is subscribed (incl. the deferred no-spot case), or a
        # subscription error was recorded on this attempt.
        discovery_empty = self._last_discovered_count == 0 or not self._subscribed_symbols
        retry_running = (
            self._discovery_retry_task is not None and not self._discovery_retry_task.done()
        )
        if (
            discovery_empty or not self._subscribed_symbols or self._last_error
        ) and not retry_running:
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

        The derivation below is the no-hook fallback, reached only by a
        symbology object that implements no such method. It takes the RESOLVED
        underlying futures contract (e.g. ``GCQ6`` -> ``OGQ6``) and its next
        chain contract. That is wrong for gold in two ways, which is why GC
        stopped using it: it cannot reach a serial month, because no futures
        contract exists to derive one from, and the futures chain rolls on its
        own calendar, so after the roll to GCZ6 both codes sat past
        ``max_days_to_expiry`` and every monthly quote was pruned. See
        ``docs/gex-ladder-dark-buckets-2026-08-24.md``.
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

        Sends one ``list_options`` command carrying the GC ``underlying``
        contract (which keeps the reply subject
        ``rithmic.options.discovered.{contract}.{exchange}`` unchanged), the
        monthly ``option_contracts`` OG codes, and the weekly ``option_products``
        codes from config. The command also carries the optional ``spot``,
        ``strike_band_dollars``, ``max_days_to_expiry`` and
        ``weekly_max_days_to_expiry`` filter fields so the bridge can prune the
        merged chain BEFORE serialising the reply (the merged 8.6k-instrument
        payload otherwise exceeds NATS's 1MiB default and the publish fails).
        The bridge runs a template-109 ``SearchSymbols`` per monthly code and
        one narrow product-code search per weekly product, merges and dedupes
        the results, applies the filter, and publishes the pruned list back on
        that subject. :meth:`_filter_discovered_options` re-applies the same
        cuts as an idempotent second pass. The real per-root ``expiration``
        carried by each instrument seeds :attr:`_expiry_by_root`.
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
                # The bridge answers after running every search sequentially —
                # 2 monthly CONTAINS plus one narrow search per weekly product
                # (25 by default), ~70-110s measured live. 35s was enough for
                # the monthly-only burst but times out the weekly one, which
                # would blank the whole chain on every fresh subscribe.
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
                # Serve the last chain the bridge did confirm, if one is
                # recent enough. Nothing downstream trusts it: the caller's
                # _filter_discovered_options re-applies the strike band
                # against the CURRENT spot and drops any root whose DTE has
                # gone negative, both computed at call time, so a stale file
                # cannot leak an expired option into a subscription. Returning
                # [] here takes the whole options dimension dark instead.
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

    async def _discovery_retry_loop(self, underlying: str) -> None:
        """Retry chain discovery after an empty restart-time outcome.

        Discovery only runs once per subscribe; spot-drift recalibration aside,
        a single failure (timeout / empty reply) otherwise leaves the chain
        blank until the next contract roll. This loop re-attempts on a
        60s, 120s, then 300s-repeating backoff (discovery itself costs
        ~70-110s, so no sub-60s retries) and self-cancels the moment a chain is
        actually subscribed.
        """
        attempt = 0
        while self._connected:
            # Already recovered (this path or recalibration) — stop retrying.
            if self._last_discovered_count and self._subscribed_symbols:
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
            if self._last_discovered_count and self._subscribed_symbols:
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

            # OptionQuote is frozen — carry prior volume / OI / last forward so a
            # BBO update never wipes values populated by the trade stream. The OI
            # carrier (template 158) arrives as a BBO-typed tick with bid==ask==0;
            # in that case carry prior bid/ask forward instead of zeroing them.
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

            # Debounce snapshot emission. Skipped whole on a trade-only tap,
            # which has no snapshot consumer: measured 2026-08-14, ES and NQ each
            # built and discarded ~4,000 snapshots in the 12 minutes after a
            # restart, logging "queue overflow" the whole time, while GC (whose
            # feed IS engine-fed, so its queue drains) logged none. The BBO
            # handling ABOVE this must keep running either way, because it caches
            # the quote that the trade path reads. See D236.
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

            # A trade is a live quote for this purpose, so it clears the gate the
            # same way a BBO does. This used to be the BBO path's job alone, which
            # was harmless only while every tap also received quotes: a trade-only
            # tap with the BBO bit dropped fills _quotes and _last_update here and
            # then reports "Waiting for first live options quote" forever, because
            # current_options_status reads the flag before it looks at _quotes.
            # Placed after the parse check above on purpose - an unsupported symbol
            # must not clear it.
            if self._awaiting_first_quote:
                self._awaiting_first_quote = False
                self._publish_status()

        except Exception as e:
            logger.debug("Failed to handle option trade: %s", e)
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
        """
        try:
            tick = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
            g = self._tick_getter(tick)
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

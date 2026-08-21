"""NATS-based market data feed — consumes NormalizedTick from C# bridge."""

from __future__ import annotations

import asyncio
import inspect
import json
import logging
import time
from datetime import datetime, timedelta, timezone
from typing import AsyncIterator, Awaitable, Callable

import msgpack
import nats
from nats.aio.client import Client as NatsClient
from nats.errors import SlowConsumerError
from pydantic_settings import BaseSettings

from ..core.event_bus import EventBus
from ..core.types import (
    BBOEvent,
    FeedReconnected,
    OrderBookEvent,
    OrderBookSnapshot,
    Side,
    TradeEvent,
)
from .base import BaseFeed

logger = logging.getLogger(__name__)


# ── Front-month query exceptions ───────────────────────────────────────────────


class FrontMonthError(RuntimeError):
    """Base class for front-month query failures."""


class FrontMonthMaintenanceWindow(FrontMonthError):
    """Rithmic returned rp_code=7 — bridge is connected but the upstream
    service is in its nightly maintenance window. Callers should fall back
    to a cached or env-configured value rather than retry immediately."""


class FrontMonthTimeout(FrontMonthError):
    """The bridge did not publish a reply within the requested timeout.
    Indicates either the bridge is disconnected from Rithmic, NATS is
    misrouted, or Rithmic is slow."""


class FrontMonthEmpty(FrontMonthError):
    """The bridge published a reply but trading_symbol was empty / unknown."""


# Listener signature for front-month changes. Async or sync callables both fine.
#   args: (symbol, exchange, old_trading_symbol, new_trading_symbol)
#   old_trading_symbol is None on the initial seed (no prior value cached).
FrontMonthListener = Callable[
    [str, str, str | None, str], Awaitable[None] | None
]

# NormalizedTick type constants (matches C# NormalizedTick.cs integer keys)
_TICK_TRADE = 1
_TICK_BBO = 2
_TICK_MBO = 3
_TICK_MBP = 4

# NormalizedTick MessagePack integer key mapping (matches [Key(N)] in C#)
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
_K_ORDER_ID = 13
_K_MBO_ACTION = 14
_K_MBO_SIDE = 15
_K_MBO_PRICE = 16
_K_MBO_SIZE = 17
_K_SEQUENCE_NUMBER = 18
# MBP depth arrays (type=4, per OrderBook template_id=156)
_K_MBP_BID_PRICES = 19
_K_MBP_BID_SIZES = 20
_K_MBP_ASK_PRICES = 21
_K_MBP_ASK_SIZES = 22
_K_MBP_UPDATE_TYPE = 23

# MBO action constants
_MBO_NEW = 1
_MBO_CHANGE = 2
_MBO_DELETE = 3
_MBO_ACTION_MAP = {_MBO_NEW: "ADD", _MBO_CHANGE: "MODIFY", _MBO_DELETE: "DELETE"}

# Aggressor constants
_AGGRESSOR_BUY = 1
_AGGRESSOR_SELL = 2

# D1 instrumentation. An MBP frame carrying no levels that is not a CLEAR or a
# NO_BOOK is discarded in ``_deserialize_tick``, and that discard was silent.
# The bridge publishes such a frame unconditionally (``MessageRouter.cs`` has no
# empty-array guard), so the path is reachable. Whether it is ever taken is a
# question only production can answer, and only if the discard leaves a trace.
#
# Keyed by ``(symbol, update_type)`` rather than counted globally, because the
# consequence depends entirely on the type: discarding an empty SNAPSHOT_IMAGE
# (3) drops a book reset, while discarding an empty SOLO (7) drops nothing. A
# single number would mix the two and answer neither.
_empty_mbp_discards: dict[tuple[str, int], int] = {}


def empty_mbp_discards() -> dict[tuple[str, int], int]:
    """Return a copy of the empty-MBP discard counts by (symbol, update type)."""
    return dict(_empty_mbp_discards)


def reset_empty_mbp_discards() -> None:
    """Clear the empty-MBP discard counts."""
    _empty_mbp_discards.clear()


# #154 instrumentation. The exchange sequence number reaches Python on every MBO
# tick and was read nowhere, so a shed depth frame left no trace at all and the
# loss could only be inferred. This layer observes it and does not act on it.
#
# Three facts about the wire decide the shape, and none of them is obvious from
# the Python side alone:
#
# * One DepthByOrder message publishes MANY ticks that all carry the SAME
#   sequence. MessageRouter.cs:335 computes it once, outside the per-element
#   loop at :337-354, and :356-357 counts the elements past the first. So a
#   repeat is an ORDINARY outcome and a detector that called it a duplicate
#   would fire continuously on a healthy stream.
# * An absent sequence arrives as literal zero, because :335 is
#   HasSequenceNumber ? SequenceNumber : 0. Folded into the ordinary counters,
#   a feed on which Rithmic never populates the field is indistinguishable from
#   a perfect one, which is the worst failure a loss detector can have. It gets
#   its own number, and it never becomes the last-seen position.
# * A gap count and the width of what the gaps swallowed are different figures.
#   One gap of 500 and 500 gaps of one are different failures.
#
# Keyed per instrument because a roll subscribes the new contract before the old
# one is dropped (roll_contract leaves the old NATS subscription dormant), so
# two sequence spaces reach one feed and a shared counter would read the switch
# between them as a gap.
_MBO_SEQUENCE_OUTCOMES = (
    "first",
    "absent",
    "repeat",
    "advance",
    "gap",
    "backwards",
    "missing",
)

_mbo_sequence_last: dict[str, int] = {}
_mbo_sequence_counts: dict[str, dict[str, int]] = {}


def mbo_sequence_counts() -> dict[str, dict[str, int]]:
    """Return a copy of the MBO sequence outcome counts, by instrument."""
    return {symbol: dict(counts) for symbol, counts in _mbo_sequence_counts.items()}


def reset_mbo_sequence_tracking() -> None:
    """Clear the MBO sequence positions and outcome counts."""
    _mbo_sequence_last.clear()
    _mbo_sequence_counts.clear()


def _mbo_sequence_totals() -> dict:
    """Flat per-outcome totals across instruments, plus the detail underneath."""
    totals: dict = {
        f"mbo_sequence.{outcome}": 0 for outcome in _MBO_SEQUENCE_OUTCOMES
    }
    for counts in _mbo_sequence_counts.values():
        for outcome in _MBO_SEQUENCE_OUTCOMES:
            totals[f"mbo_sequence.{outcome}"] += counts[outcome]
    totals["mbo_sequence.by_instrument"] = mbo_sequence_counts()
    return totals


def _record_mbo_sequence(symbol: str, sequence: int) -> None:
    """Classify one MBO tick's sequence against the last one seen for *symbol*."""
    counts = _mbo_sequence_counts.setdefault(
        symbol, dict.fromkeys(_MBO_SEQUENCE_OUTCOMES, 0)
    )

    if sequence <= 0:
        counts["absent"] += 1
        return

    previous = _mbo_sequence_last.get(symbol)
    _mbo_sequence_last[symbol] = sequence

    if previous is None:
        counts["first"] += 1
        return
    if sequence == previous:
        counts["repeat"] += 1
        return
    if sequence == previous + 1:
        counts["advance"] += 1
        return
    if sequence < previous:
        counts["backwards"] += 1
        _log_mbo_sequence_anomaly("backwards", symbol, previous, sequence, counts)
        return

    counts["gap"] += 1
    counts["missing"] += sequence - previous - 1
    _log_mbo_sequence_anomaly("gap", symbol, previous, sequence, counts)


def _log_mbo_sequence_anomaly(
    kind: str, symbol: str, previous: int, sequence: int, counts: dict[str, int]
) -> None:
    """First, then every thousandth. An anomaly can arrive at the MBO message
    rate, and a line per tick would bury the finding under its own volume. Same
    cadence as the empty-MBP discard above, for the same reason."""
    total = counts[kind]
    if total == 1 or total % 1000 == 0:
        logger.warning(
            "mbo.sequence_%s symbol=%s previous=%s sequence=%s count=%d missing=%d",
            kind,
            symbol,
            previous,
            sequence,
            total,
            counts["missing"],
        )

# Per-subscription client-side pending buffers for the high-rate tick subjects.
# Set explicitly (the nats-py defaults are 512K msgs / 128MiB) so a paused
# consumer — e.g. while the event loop is briefly blocked — buffers a bounded,
# known amount and drops *visibly* via SlowConsumerError -> _on_error instead of
# silently. Sized generously: at GC tick rates these hold tens of seconds of
# backlog, well past any expected loop stall, but stay finite so a wedged loop
# cannot grow the buffer without bound. The library default already overflows
# loudly to error_cb; we sit just under it (500K vs 512*1024) deliberately.
_TICK_PENDING_MSGS_LIMIT = 500_000
_TICK_PENDING_BYTES_LIMIT = 128 * 1024 * 1024  # 128 MiB


def _exchange_for_symbol(symbol: str) -> str:
    """Spec exchange for a bare trading symbol lacking a ``:EXCHANGE`` suffix.

    Used only for instrument strings that omit the exchange; the exchange
    comes from the product spec, never a hardcoded default.
    """
    from ..products import get_product_for_symbol

    return get_product_for_symbol(symbol).exchange


def _heartbeat_age_seconds(last_heartbeat_utc: str | None) -> float | None:
    """Seconds since the bridge last received a heartbeat REPLY.

    ``heartbeat_rtt_ms`` is written only on the reply path, so a bridge whose
    Rithmic link has gone quiet keeps publishing its last good round trip. The
    gauge freezes at a small, healthy-looking number instead of climbing, and
    nothing downstream can tell that from a genuinely fast link. This is the
    field that does move.

    ``None``, never ``0.0``, when the stamp is absent or unreadable: zero means
    "replied this instant", which would be the same blindness wearing a
    different number. The caller leaves the gauge unset in that case.

    The bridge formats it as ``yyyy-MM-ddTHH:mm:ssZ``
    (``services/rithmic-bridge/src/Metrics/BridgeMetrics.cs:154``).
    """
    if not last_heartbeat_utc:
        return None
    try:
        stamped = datetime.fromisoformat(last_heartbeat_utc.replace("Z", "+00:00"))
    except ValueError:
        return None
    if stamped.tzinfo is None:
        stamped = stamped.replace(tzinfo=timezone.utc)
    # Clamp: clock skew between the bridge host and this process must read as
    # fresh rather than negative, so the value stays a duration.
    return max(0.0, (datetime.now(timezone.utc) - stamped).total_seconds())


def _feed_age_seconds(last_trade_ssboe: object) -> float | None:
    """Seconds between the exchange stamp on the last trade and now.

    The gauge above answers "is the link alive". This one answers "is the data
    current", and the 2026-08-21 lag showed those are different questions: the
    bridge held its connection, answered every heartbeat and drained its queue
    while serving a tape 470-489s behind the market. It had fallen to ~38% of
    real time under the ES/NQ option chains, so it was reading every frame,
    just far too slowly. Nothing that reports on the bridge's own activity can
    see that; only the age of the data can.

    ``ssboe`` is the exchange's own epoch second, carried on the trade and
    republished on ``rithmic.status`` every 5s
    (``services/rithmic-bridge/src/Metrics/BridgeMetrics.cs:130``).

    ``None``, never ``0.0``, when the value is absent or unreadable, and zero
    is one of those: the field is a C# ``long``, so a bridge that has not seen
    a trade yet publishes 0 rather than omitting the key. Read literally that
    is a trade from 1970, which would alarm on every cold start; read as an age
    it is "traded this instant", which is the blindness this function exists to
    remove. It is neither.
    """
    try:
        stamp = int(last_trade_ssboe)  # type: ignore[call-overload]
    except (TypeError, ValueError):
        return None
    if stamp <= 0:
        return None
    # Clamp, as above: an exchange clock ahead of this process reads as fresh.
    return max(0.0, datetime.now(timezone.utc).timestamp() - stamp)


class NatsFeedConfig(BaseSettings):
    """Configuration for NatsFeed, loaded from NATS_* env vars."""

    url: str = "nats://nats:4222"
    instruments: str = ""  # comma-separated "GCM6:COMEX"
    status_timeout: float = 30.0
    warm_up_seconds: float = 60.0

    model_config = {"env_prefix": "NATS_"}

    @property
    def instrument_list(self) -> list[str]:
        return [i.strip() for i in self.instruments.split(",") if i.strip()]


class NatsFeed(BaseFeed):
    """Market data feed consuming NormalizedTick messages from NATS.

    The C# rithmic-bridge sidecar publishes MessagePack-encoded ticks to NATS
    subjects. This feed subscribes to three per instrument,
    rithmic.trade.{sym}.{exchange}, rithmic.bbo.{sym}.{exchange} and
    rithmic.mbp.{sym}.{exchange}, and converts them to the standard
    TradeEvent/BBOEvent/OrderBookSnapshot types.

    rithmic.mbo is deliberately not among them; see the note in subscribe().
    """

    def __init__(
        self,
        config: NatsFeedConfig | None = None,
        event_bus: EventBus | None = None,
        order_book=None,
    ) -> None:
        self.config = config or NatsFeedConfig()
        self.event_bus = event_bus
        self.order_book = order_book

        self._nc: NatsClient | None = None
        self._subscriptions: list = []
        self._status_sub = None

        # Event queue for stream()
        self._event_queue: asyncio.Queue = asyncio.Queue(maxsize=50_000)
        self._queue_overflow_drops = 0
        self._queue_overflow_drops_by_type: dict[str, int] = {}
        self._dropped_from_queue_by_type: dict[str, int] = {}
        self._deserialize_drops_by_type: dict[str, int] = {}
        self._deserialize_errors = 0

        # Bridge status tracking
        self._last_status: dict | None = None
        self._last_status_time: float = 0.0

        # Bridge-restart callbacks, fired when the bridge instance now running
        # turns out to have started after we last sent our subscribe commands.
        # The handler task is held here so the event loop's weak reference
        # is not the only thing keeping it alive.
        self._bridge_restart_callbacks: list[Callable[[], Awaitable[None]]] = []
        self._bridge_restart_task: asyncio.Task | None = None

        # Monotonic time we last published subscribe commands to the bridge,
        # None before the first subscribe(). Compared against the running
        # bridge's start time to decide whether it can be holding them.
        self._last_subscribe_at: float | None = None

        # Monotonic time of the last accepted tick (None until first tick)
        self._last_tick_time: float | None = None

        # Warm-up state
        self._warm_up_until: datetime | None = None

        # Connection state
        self._connected = False
        self._subscribed_instruments: set[str] = set()

        # Trade identity — seed from wall-clock ns so restarts don't collide
        self._trade_seq: int = time.time_ns() % 1_000_000

        # Trade-side inference context (used when bridge sends aggressor=0)
        self._last_trade_price: float | None = None
        self._last_trade_side: Side | None = None
        self._last_bbo_bid: float | None = None
        self._last_bbo_ask: float | None = None
        self._last_bbo_at: datetime | None = None

        # ── Front-month state ────────────────────────────────────────────
        # Cache of last-known trading_symbol per "SYMBOL:EXCHANGE" key.
        # Populated by the persistent rithmic.front_month.> subscription;
        # consumed by ActiveInstrumentProvider as the freshest source.
        self._fm_cache: dict[str, str] = {}
        # Pending pull replies: keyed by "SYMBOL:EXCHANGE", each entry is the
        # list of Futures awaiting the next message for that pair. Plural
        # because two concurrent query_front_month() calls for the same pair
        # should both resolve from the same incoming message.
        self._fm_pending: dict[str, list[asyncio.Future]] = {}
        # Change listeners — fired on every cache update (including the
        # initial seed where old is None). Suppression of seed-vs-change is
        # the consumer's responsibility (ActiveInstrumentProvider does this).
        self._fm_listeners: list[FrontMonthListener] = []
        self._fm_sub = None  # NATS Subscription handle

    # ── BaseFeed interface ──────────────────────────────────────────────────

    async def connect(self) -> None:
        """Connect to NATS server and subscribe to bridge status."""
        if self._nc and self._nc.is_connected:
            return

        if self._connected:
            return

        nats_url = self.config.url
        logger.info("Connecting to NATS: %s", nats_url)

        # ping_interval is left at the nats-py default (2 min): the server's
        # write_deadline (30s, deploy/nats-server.conf) is what guards a stalled
        # consumer, and tightening client pings would only add reconnect churn
        # during the very loop stalls Phase B removes. Pending limits are set
        # per-subscription (see subscribe()), not at connect time.
        self._nc = await nats.connect(
            nats_url,
            reconnected_cb=self._on_reconnected,
            disconnected_cb=self._on_disconnected,
            error_cb=self._on_error,
            max_reconnect_attempts=-1,  # reconnect forever
        )

        # Subscribe to bridge status
        self._status_sub = await self._nc.subscribe("rithmic.status", cb=self._on_status_message)

        # Persistent wildcard subscription for front-month push updates.
        # The bridge publishes to rithmic.front_month.{sym}.{exch} on initial
        # subscription, on Rithmic's FrontMonthContractUpdate pushes, and on
        # on-demand `get_front_month` pulls (forced republish).
        self._fm_sub = await self._nc.subscribe(
            "rithmic.front_month.>", cb=self._on_front_month_message
        )

        self._connected = True
        logger.info("NATS connected: %s", nats_url)

    async def disconnect(self) -> None:
        """Gracefully disconnect from NATS."""
        if self._nc and self._nc.is_connected and self._subscribed_instruments:
            try:
                await self.unsubscribe(list(self._subscribed_instruments))
            except Exception as e:
                logger.warning("NATS unsubscribe during disconnect failed: %s", e)

        if self._nc:
            # Drain all subscriptions
            try:
                await self._nc.drain()
            except Exception as e:
                logger.warning("NATS drain error: %s", e)
            self._nc = None

        self._connected = False
        self._subscriptions.clear()
        self._subscribed_instruments.clear()
        self._fm_sub = None
        # Fault any pending pull futures so awaiters don't hang past disconnect.
        for futures in self._fm_pending.values():
            for fut in futures:
                if not fut.done():
                    fut.set_exception(
                        FrontMonthError("NatsFeed disconnected before reply")
                    )
        self._fm_pending.clear()
        while not self._event_queue.empty():
            try:
                self._event_queue.get_nowait()
            except asyncio.QueueEmpty:
                break
        logger.info("NATS feed disconnected")

    async def subscribe(self, instruments: list[str]) -> None:
        """Subscribe to market data for instruments via NATS.

        Args:
            instruments: List of "SYMBOL:EXCHANGE" strings (e.g., ["GCM6:COMEX"])
        """
        if not self._nc or not self._nc.is_connected:
            raise RuntimeError("Not connected to NATS")

        for instrument in instruments:
            if ":" in instrument:
                symbol, exchange = instrument.split(":", 1)
            else:
                symbol, exchange = instrument, _exchange_for_symbol(instrument)

            if instrument in self._subscribed_instruments:
                continue

            # Subscribe to NATS subjects for this instrument. MBP (top-of-book
            # aggregated levels, template_id=156) is the only depth source.
            # MBO is deliberately NOT ordered: process_mbo_event has skipped
            # the level view on any feed carrying MBP since ca993d8, so on the
            # live path the MBO stream was decoded and discarded. The method
            # stays for synthetic and replay feeds, which emit no MBP at all.
            for data_type in ("trade", "bbo", "mbp"):
                subject = f"rithmic.{data_type}.{symbol}.{exchange}"
                sub = await self._nc.subscribe(
                    subject,
                    cb=self._on_tick_message,
                    pending_msgs_limit=_TICK_PENDING_MSGS_LIMIT,
                    pending_bytes_limit=_TICK_PENDING_BYTES_LIMIT,
                )
                self._subscriptions.append(sub)

            self._subscribed_instruments.add(instrument)

            # Send subscribe command to C# bridge via rithmic.command
            cmd = {
                "action": "subscribe",
                "symbol": symbol,
                "exchange": exchange,
                "data_types": ["trade", "bbo", "mbp"],
            }
            await self._nc.publish("rithmic.command", json.dumps(cmd).encode())
            self._last_subscribe_at = time.monotonic()
            # A subscribe means the book's contents are no longer a confirmed
            # image: whatever is in it predates this subscription, and the
            # snapshot that would confirm it has not arrived yet. Marking only,
            # never clearing, so the analytics pipeline keeps its levels.
            if self.order_book is not None:
                self.order_book.mark_unseeded()
            logger.info("Subscribed to %s:%s via NATS", symbol, exchange)

    async def unsubscribe(self, instruments: list[str]) -> None:
        """Unsubscribe from instruments."""
        if not self._nc or not self._nc.is_connected:
            return

        for instrument in instruments:
            if ":" in instrument:
                symbol, exchange = instrument.split(":", 1)
            else:
                symbol, exchange = instrument, _exchange_for_symbol(instrument)

            if instrument not in self._subscribed_instruments:
                continue

            # Send unsubscribe command to C# bridge
            cmd = {
                "action": "unsubscribe",
                "symbol": symbol,
                "exchange": exchange,
            }
            await self._nc.publish("rithmic.command", json.dumps(cmd).encode())
            self._subscribed_instruments.discard(instrument)
            logger.info("Unsubscribed from %s:%s", symbol, exchange)

    async def stream(
        self,
    ) -> AsyncIterator[TradeEvent | OrderBookEvent | BBOEvent | OrderBookSnapshot]:
        """Yield normalized events from the NATS feed."""
        while self._connected:
            try:
                event = await asyncio.wait_for(self._event_queue.get(), timeout=1.0)
                yield event
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                break

    def is_connected(self) -> bool:
        """Check NATS connection + bridge status freshness."""
        if not self._nc or not self._nc.is_connected:
            return False

        # Bridge must have sent a status message within status_timeout
        if self._last_status_time == 0.0:
            # No status received yet — allow grace period on startup
            return True

        age = time.monotonic() - self._last_status_time
        return age < self.config.status_timeout

    async def wait_for_bridge_ready(self, timeout: float = 15.0) -> bool:
        """Wait until the bridge reports a STREAMING/CONNECTED state.

        Returns True if the bridge is ready, False on timeout.
        """
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if (
                self._last_status
                and self._last_status.get("state") in ("STREAMING", "CONNECTED")
                and self._last_status_time > 0
                and (time.monotonic() - self._last_status_time) < self.config.status_timeout
            ):
                return True
            await asyncio.sleep(0.5)
        return False

    def get_drop_counts(self) -> tuple[int, int]:
        """M8's pair: MBP evictions from the queue, then quotes shed at the door.

        Separate from ``get_status`` because the heatmap's divergence monitor
        reads this at the column cadence, up to twenty times a second, and
        ``get_status`` assembles the whole health dict including the
        per-instrument MBO sequence totals.

        Two counters, not one, and the choice of counter per key is the whole
        point. ``_dropped_from_queue_by_type["mbp"]`` counts a snapshot that
        was destroyed, so the book may be corrupt. ``_queue_overflow_drops_by_
        type["bbo"]`` counts a quote that was shed at the door and never
        re-enqueued, so the quote went stale. An overflowing MBP stamps the
        overflow counter as well, on its way to evicting the head, so reading
        the MBP number from there would count snapshots that survived.
        """
        return (
            self._dropped_from_queue_by_type.get("mbp", 0),
            self._queue_overflow_drops_by_type.get("bbo", 0),
        )

    def get_status(self) -> dict:
        """Return merged NATS connection state + bridge status."""
        nats_connected = self._nc is not None and self._nc.is_connected

        status_age = 0.0
        if self._last_status_time > 0:
            status_age = time.monotonic() - self._last_status_time

        bridge_status = self._last_status or {}

        return {
            # NATS connection state
            "nats_connected": nats_connected,
            "nats_url": self.config.url,
            "subscribed_instruments": list(self._subscribed_instruments),
            "status_age_seconds": round(status_age, 1),
            "queue_overflow_drops": self._queue_overflow_drops,
            "event_queue_depth": self._event_queue.qsize(),
            "queue_overflow_drops_by_type": dict(self._queue_overflow_drops_by_type),
            "dropped_from_queue_by_type": dict(self._dropped_from_queue_by_type),
            "deserialize_drops_by_type": dict(self._deserialize_drops_by_type),
            "deserialize_errors": self._deserialize_errors,
            # #154. Flat totals for the monitoring gauges, the per-instrument
            # detail beside them because a roll puts two sequence spaces on one
            # feed. `absent` is the discriminator: all-absent means the field is
            # not populated on this account, which reads as a clean stream in
            # every other counter here.
            **_mbo_sequence_totals(),
            # Bridge status (from rithmic.status)
            "bridge.state": bridge_status.get("state", "unknown"),
            "bridge.heartbeat_rtt_ms": bridge_status.get("heartbeat_rtt_ms", 0),
            # The honest half of the pair. The RTT above freezes when replies
            # stop arriving; this keeps counting. None when unreadable, which
            # the monitoring service turns into an absent gauge rather than a
            # fresh-looking zero.
            "bridge.heartbeat_age_seconds": _heartbeat_age_seconds(
                bridge_status.get("last_heartbeat_utc")
            ),
            # One level out from the pair above: those two say the LINK is
            # alive, this says the DATA is current. A bridge that has fallen
            # behind real time reads healthy on both of them. See D351.
            "bridge.feed_age_seconds": _feed_age_seconds(
                bridge_status.get("last_trade_ssboe")
            ),
            "bridge.reconnects": bridge_status.get("reconnects", 0),
            "bridge.trade_count": bridge_status.get("trade_count", 0),
            "bridge.trade_frames_received": bridge_status.get("trade_frames_received", 0),
            "bridge.trade_dropped_presence": bridge_status.get("trade_dropped_presence", 0),
            # #151 split `trade_dropped_invalid`, which aliased "statistic update,
            # right to drop" with "print the bridge could not read". The `flagged_*`
            # three are an UPPER BOUND on lost tape; the `unflagged_*` two are not.
            # D319 read them live and the bound is loose: `flagged_no_data` carries
            # the options resubscribe snapshot, which is a frame per subscribed
            # strike with price and size zero for anything that has not traded, and
            # dropping those is correct. Steady-state loss measured at 0.00%. Read
            # a rise in these as a question, not as a count of lost prints.
            "bridge.trade_dropped_unflagged_no_data": bridge_status.get(
                "trade_dropped_unflagged_no_data", 0
            ),
            "bridge.trade_dropped_unflagged_partial": bridge_status.get(
                "trade_dropped_unflagged_partial", 0
            ),
            "bridge.trade_dropped_flagged_no_price": bridge_status.get(
                "trade_dropped_flagged_no_price", 0
            ),
            "bridge.trade_dropped_flagged_no_size": bridge_status.get(
                "trade_dropped_flagged_no_size", 0
            ),
            "bridge.trade_dropped_flagged_no_data": bridge_status.get(
                "trade_dropped_flagged_no_data", 0
            ),
            "bridge.bbo_count": bridge_status.get("bbo_count", 0),
            "bridge.mbo_count": bridge_status.get("mbo_count", 0),
            "bridge.mbp_count": bridge_status.get("mbp_count", 0),
            "bridge.uptime_seconds": bridge_status.get("uptime_seconds", 0),
            "bridge.nats_publish_errors": bridge_status.get("nats_publish_errors", 0),
            "bridge.nats_dropped_ticks": bridge_status.get("nats_dropped_ticks", 0),
            "bridge.gateway_rotations": bridge_status.get("gateway_rotations", 0),
            "bridge.memory_mb": bridge_status.get("memory_mb", 0),
            "bridge.options_subscribed_count": bridge_status.get("options_subscribed_count", 0),
            # #151's drop identity cannot be closed without this one.
            # `RecordTradeFrameReceived` is unconditional at the top of the C#
            # `HandleTrade`, so an option print IS counted in
            # `trade_frames_received`; but `PublishTrade` then branches, and an
            # option increments `options_trade_count` where an outright
            # increments `trade_count`. Export only the first and every option
            # print reads as unexplained loss.
            "bridge.options_trade_count": bridge_status.get("options_trade_count", 0),
            # Computed
            "connected": self.is_connected(),
            "warming_up": self.is_warming_up(),
            # Data freshness, distinct from "connected": the NATS link and the
            # bridge status stream both stay healthy while Rithmic itself is
            # silent, so this is the only field that goes bad during a source
            # outage. None until the first tick of the process lifetime.
            "last_tick_age_seconds": self.last_tick_age_seconds(),
        }

    # ── Contract rolling ────────────────────────────────────────────────────

    async def roll_contract(
        self, old_symbol: str, new_symbol: str, exchange: str | None = None
    ) -> None:
        """Roll the active contract: switch local NATS subscriptions and
        send the roll command to the C# bridge.

        Subscribes to the new instrument's subjects FIRST (no data gap),
        then sends the atomic roll command, then removes the old instrument
        from the tracked set. Old NATS-level subscriptions are left dormant
        — they drain on the next ``disconnect()``.

        ``exchange`` defaults to the new contract's spec exchange (never a
        hardcoded gold default).

        Idempotent: ``old_symbol == new_symbol`` is a no-op."""
        if old_symbol == new_symbol:
            logger.debug("roll_contract noop: %s == %s", old_symbol, new_symbol)
            return

        if exchange is None:
            exchange = _exchange_for_symbol(new_symbol)

        if not self._nc or not self._nc.is_connected:
            raise RuntimeError("Not connected to NATS")

        new_instrument = f"{new_symbol}:{exchange}"
        old_instrument = f"{old_symbol}:{exchange}"

        if new_instrument not in self._subscribed_instruments:
            for data_type in ("trade", "bbo", "mbp"):
                subject = f"rithmic.{data_type}.{new_symbol}.{exchange}"
                sub = await self._nc.subscribe(
                    subject,
                    cb=self._on_tick_message,
                    pending_msgs_limit=_TICK_PENDING_MSGS_LIMIT,
                    pending_bytes_limit=_TICK_PENDING_BYTES_LIMIT,
                )
                self._subscriptions.append(sub)
            self._subscribed_instruments.add(new_instrument)

        cmd = {
            "action": "roll",
            "old_symbol": old_symbol,
            "new_symbol": new_symbol,
            "exchange": exchange,
        }
        await self._nc.publish("rithmic.command", json.dumps(cmd).encode())

        self._subscribed_instruments.discard(old_instrument)
        logger.info("Roll command sent: %s → %s", old_symbol, new_symbol)

    # ── Front-month resolution (push subscriber + on-demand pull) ───────────

    def on_front_month_change(self, listener: FrontMonthListener) -> None:
        """Register a listener fired on every front-month cache update.

        The listener is invoked as ``listener(symbol, exchange, old, new)``
        where ``old`` is ``None`` on the initial seed and the previous
        cached trading_symbol on subsequent updates. ``new`` is the current
        trading_symbol from Rithmic (e.g. ``"GCM6"``).

        Both sync and async callables are accepted. Listener exceptions are
        logged and swallowed — they MUST NOT block the push pipeline.
        """
        self._fm_listeners.append(listener)

    def get_cached_front_month(
        self, symbol: str, exchange: str
    ) -> str | None:
        """Return the last-known trading_symbol for the pair, or None if
        no push has arrived yet. Synchronous — used by callers that need
        a non-blocking peek (e.g. ActiveInstrumentProvider's cache check
        before falling back to env)."""
        return self._fm_cache.get(f"{symbol}:{exchange}")

    async def query_front_month(
        self,
        symbol: str,
        exchange: str,
        timeout: float = 10.0,
    ) -> str:
        """Force a fresh front-month query through the bridge.

        Publishes ``{"action":"get_front_month",...}`` on ``rithmic.command``
        and awaits the next message on ``rithmic.front_month.{sym}.{exch}``.
        The bridge sends with forceRepublish=true so we are guaranteed a
        fresh payload even if the contract hasn't changed.

        Raises:
            FrontMonthMaintenanceWindow: Rithmic returned rp_code=7.
            FrontMonthTimeout: no reply within ``timeout`` seconds.
            FrontMonthEmpty: bridge replied with an empty trading_symbol.
        """
        if not self._nc or not self._nc.is_connected:
            raise FrontMonthError("Not connected to NATS")

        key = f"{symbol}:{exchange}"
        loop = asyncio.get_event_loop()
        future: asyncio.Future = loop.create_future()
        self._fm_pending.setdefault(key, []).append(future)

        try:
            cmd = {
                "action": "get_front_month",
                "symbol": symbol,
                "exchange": exchange,
            }
            await self._nc.publish("rithmic.command", json.dumps(cmd).encode())
            logger.debug("front_month query published: %s/%s", symbol, exchange)

            try:
                payload = await asyncio.wait_for(future, timeout=timeout)
            except asyncio.TimeoutError as ex:
                raise FrontMonthTimeout(
                    f"No reply from bridge within {timeout}s for {symbol}/{exchange}"
                ) from ex

            error = payload.get("error")
            if error == "maintenance_window":
                raise FrontMonthMaintenanceWindow(
                    f"Rithmic maintenance window for {symbol}/{exchange} "
                    f"(rp_code={payload.get('rp_code')})"
                )
            if error in ("timeout", "error"):
                raise FrontMonthError(
                    f"Bridge-side {error} for {symbol}/{exchange}"
                )
            if error == "empty":
                raise FrontMonthEmpty(
                    f"Empty trading_symbol for {symbol}/{exchange}"
                )

            trading_symbol = payload.get("trading_symbol")
            if not trading_symbol:
                raise FrontMonthEmpty(
                    f"Missing trading_symbol in front-month reply for "
                    f"{symbol}/{exchange}: {payload}"
                )
            return trading_symbol
        finally:
            pending = self._fm_pending.get(key, [])
            try:
                pending.remove(future)
            except ValueError:
                pass
            if not pending:
                self._fm_pending.pop(key, None)

    async def _on_front_month_message(self, msg) -> None:
        """Handler for ``rithmic.front_month.{sym}.{exch}`` messages.

        Resolves any pending pull Futures, then updates the cache and
        fires registered change listeners.
        """
        try:
            # Subject shape: rithmic.front_month.{symbol}.{exchange}
            parts = msg.subject.split(".") if msg.subject else []
            if len(parts) < 4 or parts[0] != "rithmic" or parts[1] != "front_month":
                logger.warning("front_month_unexpected_subject: %s", msg.subject)
                return
            symbol = parts[2]
            exchange = parts[3]
            key = f"{symbol}:{exchange}"

            try:
                payload = json.loads(msg.data)
            except Exception:
                logger.exception("front_month_decode_failed: %s", msg.data[:200])
                return

            # Resolve any pull futures FIRST so they don't block on listener
            # side effects (e.g. a slow async listener).
            for fut in list(self._fm_pending.get(key, [])):
                if not fut.done():
                    fut.set_result(payload)

            # Error payloads don't update cache or fire change listeners — the
            # consumer (Python caller of query_front_month) handles them via
            # the resolved Future above.
            if payload.get("error"):
                logger.warning(
                    "front_month_error_payload: %s %s",
                    key, payload.get("error"),
                )
                return

            trading_symbol = payload.get("trading_symbol")
            if not trading_symbol:
                return

            previous = self._fm_cache.get(key)
            if previous == trading_symbol:
                # Same value (e.g. forced-republish from a pull, or
                # bridge-side dedupe failure). Cache untouched; do not fire
                # change listeners. Pull awaiter has already been resolved.
                return

            self._fm_cache[key] = trading_symbol
            logger.info(
                "front_month_cache_updated: %s previous=%s new=%s source=%s",
                key, previous, trading_symbol, payload.get("source"),
            )

            await self._fire_front_month_listeners(
                symbol, exchange, previous, trading_symbol
            )
        except Exception:
            logger.exception("front_month_handler_unexpected_error")

    async def _fire_front_month_listeners(
        self, symbol: str, exchange: str, old: str | None, new: str
    ) -> None:
        for listener in list(self._fm_listeners):
            try:
                result = listener(symbol, exchange, old, new)
                if inspect.isawaitable(result):
                    await result
            except Exception:
                logger.exception(
                    "front_month_listener_failed: %s/%s %s→%s",
                    symbol, exchange, old, new,
                )

    # ── Warm-up logic ───────────────────────────────────────────────────────

    def is_warming_up(self) -> bool:
        if self._warm_up_until is None:
            return False
        return datetime.now(timezone.utc) < self._warm_up_until

    # ── Bridge restart handling ─────────────────────────────────────────────

    def add_bridge_restart_callback(self, cb: Callable[[], Awaitable[None]]) -> None:
        """Register an async callable invoked (no args) once per bridge
        instance that is found to have started after our last subscribe, as
        reported by uptime_seconds in rithmic.status. Callback exceptions are
        logged and swallowed."""
        self._bridge_restart_callbacks.append(cb)

    def last_tick_age_seconds(self) -> float | None:
        """Seconds since the last accepted tick, or None if no tick yet."""
        if self._last_tick_time is None:
            return None
        return time.monotonic() - self._last_tick_time

    def seconds_since_subscribe(self) -> float | None:
        """Seconds since we last published subscribe commands, None before the first.

        How long we have been waiting for data we have actually asked for. The
        staleness alarm falls back to this when no tick has ever arrived, which
        is the only case ``last_tick_age_seconds`` cannot measure and the case
        that left the desk dark for 5h11m on 2026-08-12.

        A bridge-restart resubscribe resets it, which is intended: the new
        bridge instance gets the same grace to deliver a first tick as a fresh
        process does.
        """
        if self._last_subscribe_at is None:
            return None
        return time.monotonic() - self._last_subscribe_at

    async def _handle_bridge_restart(self) -> None:
        """Restore bridge-side subscriptions after a bridge process restart.

        A restarted bridge container has an empty in-memory subscription
        registry, so market data stays dark until subscribe commands are
        re-sent. Our NATS-subject subscriptions are still intact, so this
        bypasses subscribe() (whose dedupe guard would skip
        already-subscribed instruments) and re-publishes the command
        payloads directly. Re-sending is safe and idempotent — the bridge
        records commands while disconnected and replays them on connect.
        """
        try:
            if not self._nc or not self._nc.is_connected:
                logger.warning(
                    "Bridge restart: NATS not connected, skipping resubscribe"
                )
                return

            sent = 0
            for instrument in list(self._subscribed_instruments):
                if ":" in instrument:
                    symbol, exchange = instrument.split(":", 1)
                else:
                    symbol, exchange = instrument, _exchange_for_symbol(instrument)
                cmd = {
                    "action": "subscribe",
                    "symbol": symbol,
                    "exchange": exchange,
                    "data_types": ["trade", "bbo", "mbp"],
                }
                # Per-instrument guard: one failed publish must not abort the
                # remaining resubscribes or the restart callbacks below.
                try:
                    await self._nc.publish("rithmic.command", json.dumps(cmd).encode())
                except Exception:
                    logger.exception(
                        "Bridge restart: resubscribe publish failed for %s", instrument
                    )
                    continue
                sent += 1

            # Mark the reconcile point unconditionally, including when there
            # was nothing to re-send. The condition that fired this handler
            # compares the bridge's start time against this field, so it must
            # be false afterwards or the next status message fires it again.
            self._last_subscribe_at = time.monotonic()

            # This path bypasses subscribe(), so it carries its own unseed.
            # The restarted bridge holds an empty subscription registry, so
            # the book's contents predate every subscription now in force.
            # Not conditioned on `sent`: the trigger is the restart, not the
            # publish, and a restart whose resubscribes all failed is the case
            # where a book left stamped SEEDED would be most wrong.
            if self.order_book is not None:
                self.order_book.mark_unseeded()

            logger.info("Bridge restart: re-sent %d instrument subscriptions", sent)

            for cb in list(self._bridge_restart_callbacks):
                try:
                    await cb()
                except Exception:
                    logger.exception("Bridge restart callback failed")
        except Exception:
            logger.exception("Bridge restart handling failed")

    # ── NATS connection callbacks ───────────────────────────────────────────

    async def _on_reconnected(self) -> None:
        """Called when NATS reconnects."""
        self._connected = True
        self._warm_up_until = datetime.now(timezone.utc) + timedelta(
            seconds=self.config.warm_up_seconds
        )
        if self.event_bus:
            await self.event_bus.publish(
                FeedReconnected(
                    warm_up_until=self._warm_up_until,
                    timestamp=datetime.now(timezone.utc),
                )
            )
        logger.warning(
            "NATS reconnected — warm-up until %s",
            self._warm_up_until.isoformat(),
        )

    async def _on_disconnected(self) -> None:
        """Called when NATS disconnects."""
        self._connected = False
        logger.warning("NATS disconnected")

    async def _on_error(self, e: Exception) -> None:
        """Called on NATS errors.

        A SlowConsumerError means a client-side subscription buffer overflowed
        (the consumer fell behind the publish rate) — surface it DISTINCTLY with
        the subject and pending counts so a regression of the 2026-06-09 loop
        stall is immediately attributable instead of buried in a generic line.
        """
        if isinstance(e, SlowConsumerError):
            sub = getattr(e, "sub", None)
            pending_msgs = getattr(sub, "pending_msgs", "?")
            pending_bytes = getattr(sub, "pending_bytes", "?")
            logger.warning(
                "NATS slow consumer — subscription buffer overflow, messages "
                "dropped: subject=%s sid=%s pending_msgs=%s pending_bytes=%s",
                getattr(e, "subject", "?"),
                getattr(e, "sid", "?"),
                pending_msgs,
                pending_bytes,
            )
            return
        logger.error("NATS error: %s", e)

    # ── Message handlers ────────────────────────────────────────────────────

    async def _on_status_message(self, msg) -> None:
        """Handle rithmic.status JSON messages."""
        try:
            self._last_status = json.loads(msg.data.decode())
            now = time.monotonic()
            self._last_status_time = now

            # Can the bridge instance now running possibly be holding our
            # subscriptions? uptime_seconds is its own age, so subtracting it
            # from our clock gives the moment it started. If that is after we
            # last published subscribe commands, it came up with an empty
            # registry and never saw them, so re-send.
            #
            # Both operands are durations measured on THIS process's clock, so
            # no cross-container clock comparison is involved and skew cannot
            # affect the verdict.
            #
            # This subsumes the plain restart case that an uptime_seconds drop
            # used to catch: a restart moves the start time forward past our
            # last subscribe just the same. It also catches what a drop could
            # not, and what left the desk dark for 5h11m on 2026-08-12: the
            # bridge that received our commands died before it ever published
            # a status, so there was no earlier uptime to fall from, and the
            # replacement's first status looked like a normal first message.
            #
            # A missing or non-numeric uptime, or no subscribe of our own yet,
            # never triggers.
            uptime = (
                self._last_status.get("uptime_seconds")
                if isinstance(self._last_status, dict)
                else None
            )
            if (
                isinstance(uptime, (int, float))
                and self._last_subscribe_at is not None
                and now - uptime > self._last_subscribe_at
            ):
                logger.warning(
                    "Bridge restart detected: running bridge started %.1fs after "
                    "our last subscribe (bridge uptime=%ss)",
                    (now - uptime) - self._last_subscribe_at,
                    uptime,
                )
                self._bridge_restart_task = asyncio.create_task(
                    self._handle_bridge_restart()
                )
        except Exception as e:
            logger.warning("Failed to parse status message: %s", e)

    def latest_bbo_mid(self) -> tuple[float, datetime] | None:
        """Latest own-futures BBO mid + exchange timestamp, or None before the
        first two-sided quote. The CBOE analytics feed's basis leg consumes this
        (``CboeOptionsFeed.set_futures_price_source``); staleness is judged by
        the consumer against the returned timestamp."""
        if (
            self._last_bbo_bid is None
            or self._last_bbo_ask is None
            or self._last_bbo_at is None
        ):
            return None
        return (self._last_bbo_bid + self._last_bbo_ask) / 2.0, self._last_bbo_at

    async def _on_tick_message(self, msg) -> None:
        """Handle incoming NormalizedTick messages (MessagePack)."""
        tick_type_name = "unknown"
        try:
            tick = msgpack.unpackb(msg.data, raw=False, strict_map_key=False)
            tick_type_name = self._tick_type_name(tick)
            event = self._deserialize_tick(
                tick,
                last_trade_price=self._last_trade_price,
                last_trade_side=self._last_trade_side,
                bbo_bid=self._last_bbo_bid,
                bbo_ask=self._last_bbo_ask,
            )
            if event is None:
                self._increment_counter(self._deserialize_drops_by_type, tick_type_name)
                return
            if event is not None:
                if isinstance(event, BBOEvent):
                    if event.bid > 0:
                        self._last_bbo_bid = event.bid
                    if event.ask > 0:
                        self._last_bbo_ask = event.ask
                    self._last_bbo_at = event.timestamp
                elif isinstance(event, TradeEvent):
                    self._trade_seq += 1
                    event.trade_id = f"{event.instrument}:{int(event.exchange_timestamp.timestamp())}:{self._trade_seq}"
                    self._last_trade_price = event.price
                    self._last_trade_side = event.side
                self._last_tick_time = time.monotonic()
                self._enqueue_event(event)
        except Exception as e:
            self._deserialize_errors += 1
            self._increment_counter(self._deserialize_drops_by_type, tick_type_name)
            logger.warning("Failed to deserialize tick: %s", e)

    def _enqueue_event(
        self,
        event: TradeEvent | BBOEvent | OrderBookEvent | OrderBookSnapshot,
    ) -> None:
        try:
            self._event_queue.put_nowait(event)
            return
        except asyncio.QueueFull:
            self._queue_overflow_drops += 1
            self._increment_counter(
                self._queue_overflow_drops_by_type, self._event_type_name(event)
            )

        # A full queue costs exactly one event; this chooses which one (#68).
        #
        # A quote is replaceable: `OrderBook.update_bbo` assigns `self._bbo`
        # outright, the next quote supersedes a shed one, and both book
        # consumers are already rate-limited to ~1 Hz. The side-inference
        # context the feed keeps for itself (`_last_bbo_bid`/`_ask`) is updated
        # in `_on_tick_message` BEFORE this call, so shedding here cannot
        # change how a later trade is classified.
        #
        # Nothing else is replaceable. A trade accumulates into CVD, delta, the
        # volume profile and the SVI volume buckets, so a lost one is wrong
        # forever; MBO/MBP carry increments, so a lost one corrupts the book.
        # Shed the incoming quote and leave the queue alone; everything else
        # evicts the oldest, as before.
        if isinstance(event, BBOEvent):
            self._log_overflow_if_due()
            return

        try:
            dropped_event = self._event_queue.get_nowait()
            self._increment_counter(
                self._dropped_from_queue_by_type, self._event_type_name(dropped_event)
            )
        except asyncio.QueueEmpty:
            pass

        try:
            self._event_queue.put_nowait(event)
        except asyncio.QueueFull:
            self._queue_overflow_drops += 1
            self._increment_counter(
                self._queue_overflow_drops_by_type, self._event_type_name(event)
            )

        self._log_overflow_if_due()

    def _log_overflow_if_due(self) -> None:
        if self._queue_overflow_drops in (1, 10, 100) or self._queue_overflow_drops % 1000 == 0:
            logger.warning(
                "NATS event queue overflow: dropped=%d maxsize=%d",
                self._queue_overflow_drops,
                self._event_queue.maxsize,
            )

    @staticmethod
    def _increment_counter(counters: dict[str, int], key: str) -> None:
        counters[key] = counters.get(key, 0) + 1

    @staticmethod
    def _event_type_name(
        event: TradeEvent | BBOEvent | OrderBookEvent | OrderBookSnapshot,
    ) -> str:
        if isinstance(event, TradeEvent):
            return "trade"
        if isinstance(event, BBOEvent):
            return "bbo"
        if isinstance(event, OrderBookEvent):
            return "mbo"
        if isinstance(event, OrderBookSnapshot):
            return "mbp"
        return "unknown"

    @staticmethod
    def _tick_type_name(tick: list | dict) -> str:
        if isinstance(tick, (list, tuple)):
            tick_type = tick[_K_TYPE] if _K_TYPE < len(tick) else 0
        else:
            tick_type = tick.get(_K_TYPE, 0)
        return {
            _TICK_TRADE: "trade",
            _TICK_BBO: "bbo",
            _TICK_MBO: "mbo",
            _TICK_MBP: "mbp",
        }.get(tick_type, "unknown")

    # ── Deserialization ─────────────────────────────────────────────────────

    @staticmethod
    def _deserialize_tick(
        tick: list | dict,
        *,
        last_trade_price: float | None = None,
        last_trade_side: Side | None = None,
        bbo_bid: float | None = None,
        bbo_ask: float | None = None,
    ) -> TradeEvent | BBOEvent | OrderBookEvent | OrderBookSnapshot | None:
        """Convert NormalizedTick to typed event.

        C# MessagePack ``[MessagePackObject]`` with integer ``[Key(N)]``
        attributes serialises as an **array**, so *tick* arrives as a list
        indexed by key number.  We also accept a dict (map) for
        forward-compatibility if the C# side ever switches format.
        """
        if isinstance(tick, (list, tuple)):
            # Array format — index directly, with bounds checking
            def _g(key: int, default=None):
                return tick[key] if key < len(tick) else default
        else:
            # Map/dict format
            _g = lambda key, default=None: tick.get(key, default)  # noqa: E731

        tick_type = _g(_K_TYPE, 0)
        symbol = _g(_K_SYMBOL, "")
        ssboe = _g(_K_SSBOE, 0)
        usecs = _g(_K_USECS, 0)

        # Build timestamp from ssboe + usecs
        if ssboe:
            ts = datetime.fromtimestamp(ssboe + usecs / 1_000_000, tz=timezone.utc)
        else:
            ts = datetime.now(timezone.utc)

        if tick_type == _TICK_TRADE:
            price = _g(_K_TRADE_PRICE, 0.0)
            size = _g(_K_TRADE_SIZE, 0)
            if not price or price <= 0 or not size or size <= 0:
                return None  # Invalid trade — filtered

            aggressor = _g(_K_AGGRESSOR, 0)
            if aggressor == _AGGRESSOR_BUY:
                side = Side.BUY
            elif aggressor == _AGGRESSOR_SELL:
                side = Side.SELL
            else:
                side = NatsFeed._infer_trade_side_from_context(
                    price=price,
                    last_trade_price=last_trade_price,
                    last_trade_side=last_trade_side,
                    bbo_bid=bbo_bid,
                    bbo_ask=bbo_ask,
                )
            return TradeEvent(
                instrument=symbol,
                exchange_timestamp=ts,
                price=price,
                volume=size,
                side=side,
            )

        if tick_type == _TICK_BBO:
            bid = _g(_K_BID_PRICE, 0.0)
            ask = _g(_K_ASK_PRICE, 0.0)
            if (not bid or bid <= 0) and (not ask or ask <= 0):
                return None  # No valid prices — filtered

            return BBOEvent(
                instrument=symbol,
                timestamp=ts,
                bid=bid if bid and bid > 0 else 0.0,
                bid_size=_g(_K_BID_SIZE, 0) if bid and bid > 0 else 0,
                ask=ask if ask and ask > 0 else 0.0,
                ask_size=_g(_K_ASK_SIZE, 0) if ask and ask > 0 else 0,
            )

        if tick_type == _TICK_MBO:
            # #154. Observation only: the classification never changes the event
            # returned below, and the order book is not touched.
            _record_mbo_sequence(str(symbol), int(_g(_K_SEQUENCE_NUMBER, 0) or 0))
            mbo_action = _g(_K_MBO_ACTION, 0)
            mbo_side_val = _g(_K_MBO_SIDE, 0)
            return OrderBookEvent(
                instrument=symbol,
                timestamp=ts,
                order_id=_g(_K_ORDER_ID, ""),
                action=_MBO_ACTION_MAP.get(mbo_action, "UNKNOWN"),
                side="BUY" if mbo_side_val == _AGGRESSOR_BUY else "SELL",
                price=_g(_K_MBO_PRICE, 0.0),
                size=_g(_K_MBO_SIZE, 0),
            )

        if tick_type == _TICK_MBP:
            bid_prices = _g(_K_MBP_BID_PRICES) or []
            bid_sizes = _g(_K_MBP_BID_SIZES) or []
            ask_prices = _g(_K_MBP_ASK_PRICES) or []
            ask_sizes = _g(_K_MBP_ASK_SIZES) or []
            update_type = int(_g(_K_MBP_UPDATE_TYPE, 0) or 0)

            # Zip parallel arrays, keep zero-size rows so downstream can apply
            # delete updates for MBP levels.
            # ``strict`` because unequal price/size arrays mean a malformed MBP
            # frame, and truncating to the shorter one would feed a PARTIAL book
            # into the order-book state (invisible corruption downstream in
            # liquidity/absorption/SVI). ``_on_tick_message`` wraps this decode in
            # try/except and turns the raise into a counted, logged drop
            # (``_deserialize_errors`` + the per-type counter), so the frame is
            # lost either way — this way it is lost VISIBLY.
            bids = [
                (float(p), int(s))
                for p, s in zip(bid_prices, bid_sizes, strict=True)
                if p and p > 0 and s is not None and s >= 0
            ]
            asks = [
                (float(p), int(s))
                for p, s in zip(ask_prices, ask_sizes, strict=True)
                if p and p > 0 and s is not None and s >= 0
            ]

            # CLEAR/NO_BOOK frames can arrive without payload levels and should
            # still be propagated so the order book can be reset.
            if not bids and not asks and update_type not in (1, 2):
                key = (str(symbol), update_type)
                count = _empty_mbp_discards.get(key, 0) + 1
                _empty_mbp_discards[key] = count
                # First, then every thousandth. If this fires at all it can fire
                # at the MBP message rate, and a line per frame would bury the
                # finding under its own volume.
                if count == 1 or count % 1000 == 0:
                    logger.warning(
                        "mbp.empty_frame_discarded symbol=%s update_type=%s count=%d",
                        symbol,
                        update_type,
                        count,
                    )
                return None  # Empty MBP frame, counted above

            return OrderBookSnapshot(
                instrument=symbol,
                timestamp=ts,
                bids=bids,
                asks=asks,
                update_type=update_type,
            )

        return None

    @staticmethod
    def _infer_trade_side_from_context(
        *,
        price: float,
        last_trade_price: float | None,
        last_trade_side: Side | None,
        bbo_bid: float | None,
        bbo_ask: float | None,
    ) -> Side:
        if last_trade_price is not None:
            if price > last_trade_price:
                return Side.BUY
            if price < last_trade_price:
                return Side.SELL
            if last_trade_side is not None:
                return last_trade_side

        if bbo_bid is not None and bbo_ask is not None and bbo_bid > 0 and bbo_ask > 0:
            midpoint = (bbo_bid + bbo_ask) / 2.0
            if price > midpoint:
                return Side.BUY
            if price < midpoint:
                return Side.SELL

        if last_trade_side is not None:
            return last_trade_side
        return Side.BUY

    # ── Shared NATS connection accessor (for NatsOptionsFeed) ───────────────

    @property
    def nats_client(self) -> NatsClient | None:
        """Expose the NATS client for shared use by NatsOptionsFeed."""
        return self._nc

    @property
    def last_bridge_status(self) -> dict | None:
        """Expose the last bridge status for NatsOptionsFeed."""
        return self._last_status

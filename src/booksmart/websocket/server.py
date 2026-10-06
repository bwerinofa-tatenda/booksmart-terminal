"""WebSocket server for frontend connection.

Broadcasts events from the EventBus to all connected WebSocket clients.
Runs alongside the existing application (Telegram delivery continues in parallel).
"""

from __future__ import annotations

import asyncio
import http
import json
import logging
import os
import time
from collections import deque
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from typing import TYPE_CHECKING, Any, Awaitable, Callable

import msgpack
import websockets
from websockets.exceptions import NegotiationError
from websockets.server import WebSocketServerProtocol

from booksmart.core.event_bus import EventBus
from booksmart.core.types import (
    AbsorptionEvent,
    BBOEvent,
    CalendarEvent,
    DeltaUpdate,
    HedgingPressureUpdate,
    LevelReactionEvent,
    LiquidityKeyLevelEvent,
    LiquidityMarkerEvent,
    MarketBriefEvent,
    MarketHolidayEvent,
    OutlookRunCompleted,
    RegimeTransition,
    SignalGenerated,
    SignalUpdated,
    SpecialistCycleStored,
    SVIAlert,
    SVIUpdate,
    SweepEvent,
    TradeEvent,
)
from booksmart.episodes.events import EpisodeEvent
from booksmart.feeds.bars.series import SOURCE_HISTORY, SOURCE_LIVE
from booksmart.indicators.large_trades import (
    LargeTradeAlert,
    LargeTradeFollowThroughAlert,
)
from booksmart.options.uoa.types import UOAEvent
from booksmart.outlook import schedule as outlook_schedule
from booksmart.websocket import auth as ws_auth
from booksmart.websocket.depth_streamer import DepthStreamer
from booksmart.websocket.hello import build_hello
from booksmart.websocket.history_api import BadRequestError
from booksmart.websocket.serializers import KillzoneUpdate, serialize, serialize_price_tick

# The chart draws the complete stored record, so it reads both tapes. It is a
# picture of what happened, not an input to a live stop, and a chart that
# silently omitted every healed minute would show gaps the market did not have.
_CHART_TAPES = (SOURCE_LIVE, SOURCE_HISTORY)

if TYPE_CHECKING:
    from booksmart.ai.orchestrator import AIOrchestrator
    from booksmart.config import WebSocketAuthConfig
    from booksmart.feeds.bars.large_trade_repository import LargeTradeRepository
    from booksmart.feeds.bars.repository import BarRepository
    from booksmart.feeds.rithmic.order_book import OrderBook
    from booksmart.killzones.scheduler import KillzoneScheduler
    from booksmart.news.calendar import EconomicCalendar
    from booksmart.outlook.service import OutlookService
    from booksmart.telegram.bot import BookSmartBot
    from booksmart.websocket.history_api import HistoryApi

# Phase 4. Clients advertising the binary subprotocol get MessagePack frames,
# everyone else gets JSON text. The replay buffer is kept as JSON either way
# and transcoded on send, so one buffer serves both.
WIRE_PROTOCOL_BINARY = "booksmart-binary-v1"
WIRE_PROTOCOL_JSON = "booksmart-json-v1"
SUPPORTED_SUBPROTOCOLS = (WIRE_PROTOCOL_BINARY, WIRE_PROTOCOL_JSON)
_AUTH_SUBPROTOCOL_PREFIX = "booksmart-auth."


class _UnknownAction(Exception):
    pass

def _select_subprotocol(_connection: Any, subprotocols: list[str]) -> str | None:
    if not subprotocols:
        return None

    filtered_subprotocols = [
        subprotocol
        for subprotocol in subprotocols
        if not subprotocol.startswith(_AUTH_SUBPROTOCOL_PREFIX)
    ]
    if not filtered_subprotocols:
        return None

    proposed_subprotocols = set(filtered_subprotocols)
    for subprotocol in SUPPORTED_SUBPROTOCOLS:
        if subprotocol in proposed_subprotocols:
            return subprotocol

    raise NegotiationError(
        "invalid subprotocol; expected one of " + ", ".join(SUPPORTED_SUBPROTOCOLS)
    )

logger = logging.getLogger(__name__)

# All event types to subscribe to
EVENT_TYPES: list[type] = [
    TradeEvent,
    BBOEvent,
    DeltaUpdate,
    SVIUpdate,
    SVIAlert,
    AbsorptionEvent,
    SweepEvent,
    LiquidityMarkerEvent,
    LiquidityKeyLevelEvent,
    HedgingPressureUpdate,
    CalendarEvent,
    SignalGenerated,
    SignalUpdated,
    MarketBriefEvent,
    MarketHolidayEvent,
    UOAEvent,
    # Frontend v2 data plane (plan §4.3). Already bus-published, so each gains a
    # WS subscription rather than a new call site.
    LargeTradeAlert,
    LargeTradeFollowThroughAlert,
    LevelReactionEvent,
    # P3-0: the current trading session, published by the main.py killzone loop.
    KillzoneUpdate,
    # P14-0. A third, read-only subscriber to RegimeTransition. main.py §C.3's
    # "exactly ONE subscriber" invariant forbids a second decide-send-INSERT
    # handler racing the rate limiter, not a broadcast; SVI_ALERT is the precedent.
    RegimeTransition,
    # P6 pattern-episode tape, the same read-only bridge as RegimeTransition.
    # Deliberately NOT gated on the emission breaker: the tape is what a
    # misfiring detector is diagnosed on, so that gate would darken it exactly then.
    EpisodeEvent,
    OutlookRunCompleted,
    SpecialistCycleStored,
]

# Frontend v2 topic subscriptions (plan §4.2). ``subscribe`` replaces a
# client's topic set; a client that never subscribed receives ALL topics
# (back-compat). Control/handshake frames bypass filtering.
TOPIC_FILTER_BYPASS = frozenset({"REPLY", "HELLO", "OPTIONS_STATUS", "UOA_STATUS"})

VALID_TOPICS = frozenset(
    {
        "TRADE",
        "PRICE_TICK",
        "DEPTH_SNAPSHOT",
        "DELTA",
        "SVI",
        "SVI_ALERT",
        "ABSORPTION",
        "SWEEP",
        "LIQUIDITY_MARKER",
        "LIQUIDITY_KEY_LEVEL",
        "HEDGING_PRESSURE",
        "ECONOMIC_CALENDAR",
        "SIGNAL_CREATED",
        "SIGNAL_UPDATED",
        "MARKET_BRIEF",
        "MARKET_HOLIDAY",
        "UOA",
        "LARGE_TRADE",
        "LARGE_TRADE_FT",
        "VOLUME_PROFILE",
        "COB_SNAPSHOT",
        "REGIME_UPDATE",
        "LEVEL_REACTION",
        "OPTIONS_LADDER",
        "KILLZONE_UPDATE",
        "REGIME_TRANSITION",
        "EPISODE",
        "NEWS_STATE",
        "OUTLOOK",
        "SPECIALIST_CYCLE",
        # Registered, but absent from ws_contract.json: a 4-byte-magic binary
        # frame is not a JSON contract event. Not cosmetic, since one unknown
        # topic rejects the whole subscribe and an unset client sees every stream.
        "HEAT_COLUMN",
    }
)

# The event type carrying a BKH2 column. Live-only by construction: it appears
# in no replay registry, so a reconnecting client gets the next live column
# rather than a stale wall.
HEAT_EVENT_TYPE = "HEAT_COLUMN"


def _build_options_status_payload(connected: bool, message: str = "") -> dict[str, bool | str]:
    return {
        "eventType": "OPTIONS_STATUS",
        "connected": connected,
        "message": message,
    }


def _build_news_state_payload(events: list[dict], headlines: list[dict]) -> dict:
    """The NEWS_STATE wire payload.

    Module level, and called rather than inlined, so the frontend contract gate
    can build the real shape instead of a hand-written copy that drifts from it.
    """
    return {"eventType": "NEWS_STATE", "events": events, "headlines": headlines}


@dataclass(frozen=True)
class _QueuedOutboundMessage:
    event_type: str
    hot: bool
    # Every event on this server is a JSON string except the heat column, which
    # is a BKH2 frame the sampler already encoded. Bytes ride the queue as-is
    # and are relayed unwrapped by _send_to_client.
    message: str | bytes

    def to_json(self) -> str:
        if isinstance(self.message, bytes):
            raise TypeError("binary payload has no JSON form")
        return self.message


class WebSocketServer:
    """Async WebSocket server that broadcasts EventBus events to connected clients."""

    HOST = "127.0.0.1"
    OUTBOUND_QUEUE_SIZE = 256

    # Ring buffer size for trade events replayed to new clients
    TRADE_BUFFER_SIZE = 500

    # Frontend v2 §4.2/§6.2: how long to wait for a client's first `subscribe`
    # before replaying anyway. The v2 client subscribes on open, so this only
    # bounds a legacy client, which then gets the unfiltered replay.
    _REPLAY_SUBSCRIBE_FALLBACK_S = 0.25

    # The in-memory replay rings are the only source of each section's last
    # state before close, and they die on a backend restart. Persisted to one
    # JSON file under DATA_ROOT, debounced write-side so there is no per-frame IO.
    _STATE_WRITE_DEBOUNCE_S = 5.0

    _HOT_EVENT_TYPES = frozenset({"TRADE", "PRICE_TICK", "DEPTH_SNAPSHOT"})

    # The news store is written by the calendar's own daily/hourly schedule, so
    # a minute is well inside the resolution anything downstream can use.
    _NEWS_POLL_INTERVAL_S = 60.0

    # Event types where we keep only the latest value (state snapshots)
    _LATEST_ONLY_TYPES = frozenset(
        {
            "DELTA",
            "SVI",
            "HEDGING_PRESSURE",
            "PRICE_TICK",
            # Bookmap consumes only the freshest depth; replaying stale frames on
            # reconnect would flash old walls. Keep latest-only.
            "DEPTH_SNAPSHOT",
            # Frontend v2 state snapshots (plan §4.3 replay classes).
            "VOLUME_PROFILE",
            "COB_SNAPSHOT",
            "REGIME_UPDATE",
            "OPTIONS_LADDER",
            # P3-0: current session — latest-only (a session is always current).
            "KILLZONE_UPDATE",
            # The whole news window in one frame, so the newest one is the only
            # one worth replaying. Latest-only also gives the on-connect send
            # for free through _replay_buffer.
            "NEWS_STATE",
        }
    )

    # Event types buffered as a short history list
    _HISTORY_TYPES: dict[str, int] = {
        "TRADE": 500,
        "ABSORPTION": 100,
        "SWEEP": 100,
        "SIGNAL_CREATED": 50,
        "SIGNAL_UPDATED": 50,
        "LIQUIDITY_KEY_LEVEL": 100,
        "LIQUIDITY_MARKER": 200,
        "SVI_ALERT": 50,
        "UOA": 50,
        "ECONOMIC_CALENDAR": 50,
        # Frontend v2 ring buffers (plan §4.3 replay classes).
        "LARGE_TRADE": 100,
        "LARGE_TRADE_FT": 100,
        "LEVEL_REACTION": 100,
        # P14-0: confirmed transitions are rare, so a short ring mirroring
        # SVI_ALERT lets a reconnecting Flow client re-see recent ribbon markers
        # without a history round-trip.
        "REGIME_TRANSITION": 50,
        # A ring rather than latest-only: the tape is a list of discrete
        # outcomes. 50 mirrors REGIME_TRANSITION and holds over a session per
        # product, on P5's measured 104 rows in 9.5 hours across three products.
        "EPISODE": 50,
    }

    # DEPTH_SNAPSHOT re-ticks at 4Hz with a fresh wall-clock ``t`` even on a
    # static book, so persisting it would rewrite the file 24/7 with the market
    # closed, and a restored stale frame would flash old walls. Live ring only.
    _PERSIST_EXCLUDED_TYPES = frozenset({"DEPTH_SNAPSHOT"})

    # S43: stamped into every frame restored from the state file, carrying the
    # file's ``saved_at`` epoch. Deliberately not a ws_contract field, since it
    # applies to every event type and a client that ignores it is unaffected.
    _RESTORED_MARKER = "restored_from"

    def __init__(
        self,
        event_bus: EventBus,
        port: int | None = None,
        calendar: "EconomicCalendar | None" = None,
        uoa_degraded: bool = False,
        options_feed_connected: bool = False,
        order_book: "OrderBook | None" = None,
        outbound_queue_size: int | None = None,
        auth_config: "WebSocketAuthConfig | None" = None,
        bar_repo: "BarRepository | None" = None,
        large_trade_repo: "LargeTradeRepository | None" = None,
        history_api: "HistoryApi | None" = None,
        heatmap_repo: Any = None,
        news_fetch: "Callable[[], Awaitable[dict | None]] | None" = None,
    ) -> None:
        """Initialize the WebSocket server.

        Args:
            port: defaults to the WS_PORT env var, else 8765.
            calendar: broadcasts market holidays on connect when given.
            uoa_degraded: whether UOA is snapshot-based rather than streaming.
            order_book: enables DEPTH_SNAPSHOT streaming when given.
            bar_repo, large_trade_repo: chart backfill history.
            history_api: the v2 ``get_history`` / ``get_settings`` dispatcher.
            heatmap_repo: BKH2 column reader (A-D24). Absent, the heatmap action
                answers an empty page rather than an error, so a client's paging
                loop terminates instead of retrying the same window.
            news_fetch: returns the current news window as
                ``{"events": [...], "headlines": [...]}``, or ``None`` when the
                store could not be read. Absent, NEWS_STATE is never polled.
        """
        from booksmart.config import load_ws_auth_config

        self._event_bus = event_bus
        self._port = int(os.getenv("WS_PORT", "8765")) if port is None else port
        # Loopback by default. In Docker behind Caddy set WS_HOST=0.0.0.0: the
        # port stays UNPUBLISHED, and the firewall plus the auth gate are the
        # security boundary, not the bind address.
        self._host = os.getenv("WS_HOST", self.HOST)
        self._calendar = calendar
        self._news_fetch = news_fetch
        self._news_task: asyncio.Task | None = None
        # None until the first poll, which is what makes that poll unconditional:
        # no real fingerprint can equal it, the empty window included.
        self._news_fingerprint: str | None = None
        self._uoa_degraded = uoa_degraded
        self._options_feed_connected = options_feed_connected
        self._options_status = _build_options_status_payload(
            options_feed_connected,
            "" if options_feed_connected else "Options feed not connected",
        )
        self._outbound_queue_size = (
            self.OUTBOUND_QUEUE_SIZE if outbound_queue_size is None else outbound_queue_size
        )
        self._auth = auth_config or load_ws_auth_config()
        self._allowed_origins = set(self._auth.origin_allowlist())
        self._rate_limiter = ws_auth.LoginRateLimiter()
        self._clients: set[WebSocketServerProtocol] = set()
        # Phase 4: per-client wire format, keyed by the WS object so a send
        # dispatches JSON or MessagePack without re-inspecting the subprotocol.
        # Defaults to JSON for a client that did not negotiate binary.
        self._client_formats: dict[WebSocketServerProtocol, str] = {}
        # Two per-client queues, one drain task. Hot data drops the OLDEST under
        # load to keep the freshest tick; control never drops and is flushed
        # first. Enqueue is synchronous, so publish never blocks on a slow client.
        self._client_hot: dict[
            WebSocketServerProtocol, deque[_QueuedOutboundMessage]
        ] = {}
        self._client_control: dict[
            WebSocketServerProtocol, deque[_QueuedOutboundMessage]
        ] = {}
        # Connect-time history replay, drained after control but before hot, so
        # the receive loop stays free during the flood and an RPC REPLY can
        # overtake ~1.5k buffered frames (cold-open head-of-line fix).
        self._client_replay: dict[
            WebSocketServerProtocol, deque[_QueuedOutboundMessage]
        ] = {}
        # A ONE-SLOT mailbox, drained last, newest wins: a client not draining is
        # slow, and a bounded deque would hand it the oldest stale column first,
        # which is the opposite rule. Evictions are counted to make slow visible.
        self._client_heat: dict[
            WebSocketServerProtocol, _QueuedOutboundMessage | None
        ] = {}
        self._client_heat_evictions: dict[WebSocketServerProtocol, int] = {}
        self._client_wakeups: dict[WebSocketServerProtocol, asyncio.Event] = {}
        self._client_drain_tasks: dict[WebSocketServerProtocol, asyncio.Task[None]] = {}
        # Frontend v2 topic subscriptions (plan §4.2): an absent entry means the
        # client never subscribed → ALL topics (back-compat). A ``subscribe``
        # action replaces the set wholesale.
        self._client_topics: dict[WebSocketServerProtocol, frozenset[str]] = {}
        self._server: websockets.WebSocketServer | None = None
        self._running = False
        self._subscriptions_installed = False
        self._depth_streamer: DepthStreamer | None = (
            DepthStreamer(order_book) if order_book is not None else None
        )
        self._depth_task: asyncio.Task | None = None

        # Event replay buffer: latest-only snapshots and history ring buffers.
        # Kept as JSON strings; transcoded to MessagePack on send for any
        # client that negotiated the binary wire protocol.
        self._latest_events: dict[str, str] = {}  # eventType -> JSON message
        self._history_buffers: dict[str, deque[str]] = {
            et: deque(maxlen=cap) for et, cap in self._HISTORY_TYPES.items()
        }

        # Restore the replay rings from disk before serving, so a reconnecting
        # client re-sees each section's last-before-close state. Path resolves
        # from WS_REPLAY_STATE_PATH, else <DATA_ROOT>; neither set disables it.
        self._replay_state_path = self._resolve_replay_state_path()
        self._last_state_write = 0.0
        self._load_state_file()

        # Brief pipeline dependencies (set via set_brief_deps)
        self._orchestrator: "AIOrchestrator | None" = None
        self._bot: "BookSmartBot | None" = None
        self._killzone_scheduler: "KillzoneScheduler | None" = None
        self._instrument: str = ""
        self._bar_repo = bar_repo
        self._large_trade_repo = large_trade_repo
        self._history_api = history_api
        self._heatmap_repo = heatmap_repo
        self._outlook_service: "OutlookService | None" = None

    def set_outlook_service(self, service: "OutlookService") -> None:
        """Inject the service that runs the outlook on demand."""
        self._outlook_service = service

    def set_brief_deps(
        self,
        orchestrator: "AIOrchestrator",
        bot: "BookSmartBot",
        killzone_scheduler: "KillzoneScheduler",
        instrument: str,
    ) -> None:
        """Inject dependencies needed for on-demand brief generation."""
        self._orchestrator = orchestrator
        self._bot = bot
        self._killzone_scheduler = killzone_scheduler
        self._instrument = instrument

    @property
    def port(self) -> int:
        """Return the port being listened on, or the configured one if not started."""
        # port=0 asks the OS for any free port, so the configured value is not
        # the answer once bound. Without this a caller hardcodes a port (D497 C5).
        if self._server is not None and self._server.sockets:
            return self._server.sockets[0].getsockname()[1]
        return self._port

    @property
    def client_count(self) -> int:
        """Return the number of connected clients."""
        return len(self._clients)

    def _install_subscriptions(self) -> None:
        for event_type in EVENT_TYPES:
            self._event_bus.subscribe(event_type, self._on_event)
        self._subscriptions_installed = True

    def _remove_subscriptions(self) -> None:
        for event_type in EVENT_TYPES:
            self._event_bus.unsubscribe(event_type, self._on_event)
        self._subscriptions_installed = False

    async def start(self) -> None:
        """Start the WebSocket server and subscribe to events."""
        if self._running:
            logger.warning("WebSocket server already running")
            return

        if not self._auth.enabled:
            logger.info(
                "WebSocket server disabled (WS_AUTH_ENABLED=false); not starting"
            )
            return

        if not self._auth.passphrase_hash or not self._auth.secret:
            raise RuntimeError("WS_AUTH_PASSPHRASE_HASH and WS_AUTH_SECRET must be set")
        if not self._allowed_origins:
            logger.warning("WebSocket Origin allowlist is empty; Origin check disabled")

        # Subscribe to all event types
        self._install_subscriptions()

        # Advertising `subprotocols=` makes the library echo the negotiated
        # protocol back via `websocket.subprotocol`, which is what `_handler`
        # dispatches on. Order matters: first match wins, so binary leads.
        try:
            self._server = await websockets.serve(
                self._handler,
                self._host,
                self._port,
                ping_interval=20,
                ping_timeout=20,
                # Explicit frame-size bound (plan §4.5 / D27). Serializer size
                # tests keep every payload well under this.
                max_size=2 * 1024 * 1024,
                subprotocols=SUPPORTED_SUBPROTOCOLS,
                select_subprotocol=_select_subprotocol,
                process_request=self._process_request,
            )
        except Exception:
            self._remove_subscriptions()
            self._server = None
            raise
        self._running = True
        logger.info("WebSocket server started on ws://%s:%d", self._host, self._port)

        # Start depth snapshot broadcast loop if an order book is wired
        if self._depth_streamer is not None:
            self._depth_task = asyncio.create_task(self._depth_broadcast_loop())
            logger.info("Depth snapshot streaming enabled (250ms interval)")

        if self._news_fetch is not None:
            self._news_task = asyncio.create_task(self._news_poll_loop())

    async def stop(self) -> None:
        """Stop the WebSocket server and unsubscribe from events."""
        # Flush before teardown. The write-side debounce may have skipped the
        # newest <5s of frames, and once the feed stops no later frame arrives
        # to trigger the write. No-op when persistence is disabled.
        self._write_state_file()

        if not self._running and not self._subscriptions_installed:
            return

        # Unsubscribe from all event types
        if self._subscriptions_installed:
            self._remove_subscriptions()

        # Close all client connections
        if self._clients:
            await asyncio.gather(
                *[client.close(1001, "Server shutting down") for client in self._clients],
                return_exceptions=True,
            )
            self._clients.clear()
        if self._client_drain_tasks:
            for task in self._client_drain_tasks.values():
                task.cancel()
            await asyncio.gather(*self._client_drain_tasks.values(), return_exceptions=True)
            self._client_drain_tasks.clear()
        self._client_hot.clear()
        self._client_control.clear()
        self._client_heat.clear()
        self._client_heat_evictions.clear()
        self._client_wakeups.clear()
        self._client_formats.clear()
        self._client_topics.clear()

        # Stop depth broadcast loop
        if self._depth_task is not None:
            self._depth_task.cancel()
            try:
                await self._depth_task
            except asyncio.CancelledError:
                pass
            self._depth_task = None

        if self._news_task is not None:
            self._news_task.cancel()
            try:
                await self._news_task
            except asyncio.CancelledError:
                pass
            self._news_task = None

        # Stop the server
        if self._server:
            self._server.close()
            await self._server.wait_closed()
            self._server = None

        self._running = False
        logger.info("WebSocket server stopped")

    async def _handler(self, websocket: WebSocketServerProtocol) -> None:
        """Handle a WebSocket client connection.

        Args:
            websocket: The connected WebSocket client.
        """
        client_addr = websocket.remote_address
        if not getattr(websocket, "booksmart_authenticated", False):
            logger.info("WebSocket login-only client connected: %s", client_addr)
            try:
                async for message in websocket:
                    await self._handle_client_message(websocket, message)
            except websockets.exceptions.ConnectionClosed as e:
                logger.info(
                    "WebSocket login-only client disconnected: %s (code=%s)",
                    client_addr,
                    e.code,
                )
            except Exception:
                logger.exception("Error handling login-only WebSocket client: %s", client_addr)
            return

        # `websocket.subprotocol` is what the library echoed back during the
        # handshake, and it is `None` for a vanilla upgrade request, which is
        # the legacy client.
        fmt = (
            "binary"
            if getattr(websocket, "subprotocol", None) == WIRE_PROTOCOL_BINARY
            else "json"
        )
        self._client_formats[websocket] = fmt
        logger.info(
            "WebSocket client connected: %s (format=%s)", client_addr, fmt
        )
        self._clients.add(websocket)
        self._client_hot[websocket] = deque(maxlen=self._outbound_queue_size)
        self._client_control[websocket] = deque()
        self._client_replay[websocket] = deque()
        self._client_heat[websocket] = None
        self._client_heat_evictions[websocket] = 0
        self._client_wakeups[websocket] = asyncio.Event()

        # HELLO goes first, before any replay (plan §4.1), so the client has
        # product facts before rendering anything. It and the status frames
        # bypass the topic filter, so they ship immediately.
        await self._send_hello_on_connect(websocket)
        await self._send_uoa_status_on_connect(websocket)
        await self._send_options_status_on_connect(websocket)

        # Deferred until the first `subscribe` (plan §4.2/§6.2), so a chart-only
        # view never gets the full ring. Blocking here BEFORE the drain task
        # starts keeps this coroutine the sole sender during replay.
        await self._await_first_subscribe(websocket)
        await self._send_holidays_on_connect(websocket)
        await self._send_latest_brief_on_connect(websocket)
        await self._replay_buffer(websocket)
        self._client_drain_tasks[websocket] = asyncio.create_task(
            self._drain_client_queue(websocket)
        )

        try:
            # Keep connection alive, handle incoming messages
            async for message in websocket:
                await self._handle_client_message(websocket, message)
        except websockets.exceptions.ConnectionClosed as e:
            logger.info("WebSocket client disconnected: %s (code=%s)", client_addr, e.code)
        except Exception:
            logger.exception("Error handling WebSocket client: %s", client_addr)
        finally:
            self._forget_client(websocket)
            drain_task = self._client_drain_tasks.pop(websocket, None)
            if drain_task is not None:
                drain_task.cancel()
                await asyncio.gather(drain_task, return_exceptions=True)
            logger.debug("Client removed from set: %s", client_addr)

    @staticmethod
    def _encode_binary(json_message: str) -> bytes:
        """Transcode a JSON string into a MessagePack-encoded payload.

        Parsing + re-encoding on every send is cheap relative to network
        cost — `json.loads` is a C extension and `msgpack.packb` is a
        single-pass pack of the same Python object graph.
        """
        return msgpack.packb(json.loads(json_message), use_bin_type=True)

    async def _send_to_client(
        self, websocket: WebSocketServerProtocol, json_message: str | bytes
    ) -> None:
        """Send a JSON-serialized message to one client, transcoding to
        MessagePack when that client negotiated the binary subprotocol.

        A payload that is already bytes is a pre-encoded binary frame (the heat
        column) and is relayed untouched on both subprotocols. Transcoding it
        would wrap the frame in MessagePack and the client's decoder would fail
        on the magic; the binary path would not even reach the send, because
        json.loads raises UnicodeDecodeError on non-UTF-8 bytes.
        """
        if isinstance(json_message, bytes):
            await websocket.send(json_message)
            return
        fmt = self._client_formats.get(websocket, "json")
        if fmt == "binary":
            await websocket.send(self._encode_binary(json_message))
        else:
            await websocket.send(json_message)

    def _buffer_message(self, event_type: str, message: str) -> None:
        """Store a serialized message in the appropriate replay buffer."""
        if event_type in self._LATEST_ONLY_TYPES:
            self._latest_events[event_type] = message
        elif event_type in self._history_buffers:
            self._history_buffers[event_type].append(message)
        else:
            return
        # FIX 1 (round-4): the ring changed → persist it (debounced, atomic). Excluded
        # types (DEPTH_SNAPSHOT) stay live-only so the 4Hz depth tick never drives the
        # debounced write, which would otherwise fire perpetually 24/7.
        if event_type not in self._PERSIST_EXCLUDED_TYPES:
            self._maybe_persist_state()

    @staticmethod
    def _resolve_replay_state_path() -> str | None:
        """Resolve the replay-state file path. Explicit ``WS_REPLAY_STATE_PATH``
        wins; else derive ``<DATA_ROOT>/ws_replay_state.json``. Returns ``None``
        when neither env is present so persistence stays OFF outside a configured
        data volume (tests never set these; the Docker deployment sets
        ``DATA_ROOT=/app/data``)."""
        explicit = os.getenv("WS_REPLAY_STATE_PATH")
        if explicit:
            return explicit
        data_root = os.getenv("DATA_ROOT")
        if not data_root:
            return None
        return os.path.join(data_root, "ws_replay_state.json")

    def _maybe_persist_state(self) -> None:
        """Persist the replay rings, debounced to at most once per
        ``_STATE_WRITE_DEBOUNCE_S`` (write-side check — no per-frame IO)."""
        if self._replay_state_path is None:
            return
        now = time.monotonic()
        if now - self._last_state_write < self._STATE_WRITE_DEBOUNCE_S:
            return
        self._last_state_write = now
        self._write_state_file()

    def _write_state_file(self) -> None:
        """Atomically write the replay rings to the state file (tmp + os.replace).
        Frames are stored as their already-serialized strings — no re-serialization
        drift. Each ring is capped by construction, so the file stays ~1-2MB."""
        path = self._replay_state_path
        if path is None:
            return
        try:
            state = {
                "version": 1,
                "saved_at": time.time(),
                "latest_events": {
                    et: msg
                    for et, msg in self._latest_events.items()
                    if et not in self._PERSIST_EXCLUDED_TYPES
                },
                "history_buffers": {
                    et: list(buf) for et, buf in self._history_buffers.items()
                },
            }
            parent = os.path.dirname(path)
            if parent:
                os.makedirs(parent, exist_ok=True)
            tmp = f"{path}.tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(state, f)
            os.replace(tmp, path)
        except Exception:
            logger.exception("Failed to persist WS replay state to %s", path)

    @classmethod
    def _mark_restored(cls, message: str, saved_at: float) -> str:
        """Stamp a frame that came off disk with the state file's ``saved_at`` epoch.

        Nothing else on the wire tells a restored frame from a live one: the
        string is byte-identical, and the frame's own timestamp cannot settle it,
        because a snapshot frozen at Friday's close looks like a slow live one.
        Done once at restore rather than per send, so the rings go on holding
        already-serialized strings. An already-marked frame keeps its original
        date, since re-dating would understate the staleness a little more on
        every restart, and a non-JSON frame passes through unchanged. S43.
        """
        try:
            frame = json.loads(message)
        except Exception:
            return message
        if not isinstance(frame, dict) or cls._RESTORED_MARKER in frame:
            return message
        frame[cls._RESTORED_MARKER] = saved_at
        return json.dumps(frame)

    def _load_state_file(self) -> None:
        """Seed the replay rings from the persisted state file, if present and
        parseable. Malformed/missing → start empty (logged, never raises). Restored
        frames are the same serialized strings the live path buffers — save for the
        ``restored_from`` staleness marker stamped on here (S43) — so they flow through
        the identical topic-filtered replay as live-buffered ones."""
        path = self._replay_state_path
        if path is None:
            return
        try:
            with open(path, encoding="utf-8") as f:
                state = json.load(f)
        except FileNotFoundError:
            return
        except Exception:
            logger.warning("WS replay state file %s is malformed; starting empty", path)
            return
        if not isinstance(state, dict):
            logger.warning("WS replay state file %s is not an object; starting empty", path)
            return
        # ``bool`` is rejected explicitly because it is an ``int`` SUBCLASS: a
        # hand-edited ``"saved_at": true`` would stamp ``restored_from: true``,
        # which the client's ``typeof v === 'number'`` guard reads as LIVE.
        saved_at = state.get("saved_at")
        if isinstance(saved_at, bool) or not isinstance(saved_at, (int, float)):
            # Stat only here, not inside the parse ``try``, where a stat failure
            # landed in the blanket ``except`` and discarded a valid state file.
            try:
                saved_at = os.path.getmtime(path)
            except OSError:
                logger.warning(
                    "WS replay state file %s carries no usable saved_at and cannot be "
                    "stat-ed; starting empty rather than restoring unmarked frames",
                    path,
                )
                return
        latest = state.get("latest_events")
        if isinstance(latest, dict):
            for event_type, message in latest.items():
                if event_type in self._LATEST_ONLY_TYPES and isinstance(message, str):
                    self._latest_events[event_type] = self._mark_restored(message, saved_at)
        history = state.get("history_buffers")
        if isinstance(history, dict):
            for event_type, messages in history.items():
                buffer = self._history_buffers.get(event_type)
                if buffer is None or not isinstance(messages, list):
                    continue
                for message in messages:
                    if isinstance(message, str):
                        buffer.append(self._mark_restored(message, saved_at))
        logger.info("Loaded WS replay state from %s (saved_at=%s)", path, saved_at)

    @staticmethod
    def _make_outbound_message(
        event_type: str, message: str | bytes
    ) -> _QueuedOutboundMessage:
        return _QueuedOutboundMessage(
            event_type=event_type,
            hot=event_type in WebSocketServer._HOT_EVENT_TYPES,
            message=message,
        )

    def _forget_client(self, websocket: WebSocketServerProtocol) -> None:
        """Drop every per-client map for a departing connection.

        The subscription goes FIRST, and that order is load-bearing rather than
        tidy. Every delivery gate reads _client_topics, so forgetting it first
        makes "subscribed" imply "has a mailbox" at every point in here, which
        is what lets the heat branch index _client_heat without a guard. The
        other way round leaves a window where has_heat_subscribers is still
        True and the mailbox is already gone, and a broadcast landing in it
        raises KeyError out of the fan-out loop, taking the column stream down
        for every OTHER client too. Council gate N7.

        The drain task is NOT dropped here: cancelling it has to be awaited,
        and this runs synchronously so a broadcast cannot observe a
        half-dismantled client.
        """
        self._client_topics.pop(websocket, None)
        self._clients.discard(websocket)
        self._client_formats.pop(websocket, None)
        self._client_hot.pop(websocket, None)
        self._client_control.pop(websocket, None)
        self._client_replay.pop(websocket, None)
        self._client_heat.pop(websocket, None)
        evictions = self._client_heat_evictions.pop(websocket, None)
        if evictions is not None:
            # Unconditional, zero included. Emitted only when non-zero, "evicted
            # nothing" and "the line was refactored away" become the same empty
            # grep, and an empty grep read as a pass is a silent failure. S3.
            logger.info(
                "websocket.heat_evictions client=%s total=%d",
                websocket.remote_address,
                evictions,
            )
        self._client_wakeups.pop(websocket, None)

    def _topics_allow(self, websocket: WebSocketServerProtocol, event_type: str) -> bool:
        """Frontend v2 topic filter (plan §4.2). No subscribe ever received →
        all topics (back-compat); REPLY/HELLO/OPTIONS_STATUS/UOA_STATUS bypass."""
        topics = self._client_topics.get(websocket)
        if topics is None:
            return True
        if event_type in TOPIC_FILTER_BYPASS:
            return True
        return event_type in topics

    def _enqueue_for_client(
        self,
        websocket: WebSocketServerProtocol,
        queued_message: _QueuedOutboundMessage,
    ) -> None:
        """Queue a message for one client. Synchronous and non-blocking: hot
        events append to a bounded deque (oldest auto-dropped under load),
        control events append to an unbounded deque (never dropped). Never
        awaits, so the publish path is never stalled by a slow client.

        This is the single per-client enqueue point (both hot and control
        queues), so the topic filter is enforced exactly once, here."""
        if not self._topics_allow(websocket, queued_message.event_type):
            return
        if queued_message.event_type == HEAT_EVENT_TYPE:
            # M1. Explicit membership, NOT _topics_allow, which returns True for
            # a client with no recorded set. Otherwise one subscriber opens the
            # stream to every client in its connect window, JSON ones included.
            topics = self._client_topics.get(websocket)
            if topics is None or HEAT_EVENT_TYPE not in topics:
                return
            # No mailbox check: _forget_client drops the subscription before the
            # mailbox, so reaching here means it exists. The old guard was
            # unreachable and its mutant survived the whole suite. Council N7.
            if self._client_heat[websocket] is not None:
                self._client_heat_evictions[websocket] += 1
                if self._client_heat_evictions[websocket] == 1:
                    # The 0 -> 1 edge, so a shedding client is visible WHILE it
                    # is slow; _forget_client's total is too late for a dashboard
                    # left open all day. Once per connection, so no throttle.
                    logger.warning(
                        "websocket.heat_evictions client=%s state=started",
                        websocket.remote_address,
                    )
            self._client_heat[websocket] = queued_message
        elif queued_message.hot:
            hot = self._client_hot.get(websocket)
            if hot is None:
                return
            hot.append(queued_message)
        else:
            control = self._client_control.get(websocket)
            if control is None:
                return
            control.append(queued_message)
        wakeup = self._client_wakeups.get(websocket)
        if wakeup is not None:
            wakeup.set()

    async def _drain_client_queue(self, websocket: WebSocketServerProtocol) -> None:
        """Send queued messages to one client until the connection drops,
        flushing pending control messages before hot ones, and the heat column
        last of all. Woken by the per-client event whenever work is enqueued.

        Heat drains last because it is the only stream that discards under
        pressure: a column skipped here is replaced by a fresher one 50 ms
        later, whereas a control frame is never dropped and a hot frame carries
        tape nothing else will repeat."""
        control = self._client_control.get(websocket)
        replay = self._client_replay.get(websocket)
        if replay is None:
            replay = deque()
        hot = self._client_hot.get(websocket)
        wakeup = self._client_wakeups.get(websocket)
        if control is None or hot is None or wakeup is None:
            return

        def _pending_heat() -> _QueuedOutboundMessage | None:
            return self._client_heat.get(websocket)

        while True:
            while control or replay or hot or _pending_heat() is not None:
                if control:
                    queued_message = control.popleft()
                elif replay:
                    queued_message = replay.popleft()
                elif hot:
                    queued_message = hot.popleft()
                else:
                    queued_message = _pending_heat()
                    if queued_message is None:
                        break
                    self._client_heat[websocket] = None
                try:
                    await self._send_to_client(websocket, queued_message.message)
                except (websockets.exceptions.ConnectionClosed, BrokenPipeError):
                    self._clients.discard(websocket)
                    return
                except Exception:
                    logger.exception(
                        "Error sending to client %s", websocket.remote_address
                    )
                    self._clients.discard(websocket)
                    return
            # No work left: clear, re-check for a late arrival, then sleep.
            wakeup.clear()
            if control or replay or hot or _pending_heat() is not None:
                continue
            await wakeup.wait()

    async def _await_first_subscribe(self, websocket: WebSocketServerProtocol) -> None:
        """Block until the client's first ``subscribe`` is processed, or a short
        fallback elapses (plan §4.2/§6.2).

        Runs BEFORE the client's drain task is created, so every send that
        follows on this connection — the subscribe reply, the on-connect
        holiday/brief pushes, and the replay ring — is emitted sequentially by
        this coroutine and never races a queued live frame. The v2 client sends
        ``subscribe`` immediately on open, so this returns within a few ms; a
        legacy client that never subscribes falls through after the fallback and
        receives the full replay under ``topics=None`` (all topics — unchanged
        behaviour, at most a small startup delay). Any pre-subscribe frames it
        processes (e.g. the subscribe reply) are direct sends; live events that
        arrive meanwhile buffer in the client's queues and flush once the drain
        task starts.
        """
        deadline = time.monotonic() + self._REPLAY_SUBSCRIBE_FALLBACK_S
        try:
            while websocket not in self._client_topics:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    return
                try:
                    raw = await asyncio.wait_for(websocket.recv(), timeout=remaining)
                except asyncio.TimeoutError:
                    return
                await self._handle_client_message(websocket, raw)
        except websockets.exceptions.ConnectionClosed:
            return

    async def _replay_buffer(self, websocket: WebSocketServerProtocol) -> None:
        """Queue buffered event history for a newly connected client, filtered
        by the client's subscribed topics (plan §4.2/§6.2): a chart-only view
        never receives UOA/off-topic replay. A client that never subscribed has
        ``topics=None`` → every frame passes (unchanged back-compat).

        Enqueued (not sent inline) so the receive loop starts immediately and
        RPC replies — which travel on the higher-priority control queue — can
        overtake the replay backlog. The drain task owns the actual sends
        (single-sender discipline), draining control → replay → hot.
        """
        messages: list[str] = []

        # Collect history buffers (trades first so chart draws before overlays)
        for et in self._HISTORY_TYPES:
            if not self._topics_allow(websocket, et):
                continue
            messages.extend(self._history_buffers[et])

        # Collect latest-only snapshots
        for et, msg in self._latest_events.items():
            if not self._topics_allow(websocket, et):
                continue
            messages.append(msg)

        if not messages:
            return

        replay = self._client_replay.get(websocket)
        wakeup = self._client_wakeups.get(websocket)
        if replay is None or wakeup is None:
            return
        for msg in messages:
            replay.append(self._make_outbound_message("REPLAY", msg))
        wakeup.set()

        logger.info(
            "Queued %d replay events for client %s (drained behind control/REPLY)",
            len(messages),
            websocket.remote_address,
        )

    async def _on_event(self, event: Any) -> None:
        """Handle an event from the EventBus: buffer and broadcast to clients.

        Args:
            event: The event to broadcast.
        """
        try:
            data = serialize(event)
            message = json.dumps(data)
            event_type = data.get("eventType", "")

            # Always buffer, even when no clients are connected
            self._buffer_message(event_type, message)

            # For TradeEvent, also produce and buffer PRICE_TICK
            price_tick_message: str | None = None
            if isinstance(event, TradeEvent):
                price_tick_data = serialize_price_tick(event)
                price_tick_message = json.dumps(price_tick_data)
                self._buffer_message("PRICE_TICK", price_tick_message)

            # Broadcast to connected clients
            if self._clients:
                await self._broadcast(message, event_type=event_type)
                if price_tick_message:
                    await self._broadcast(price_tick_message, event_type="PRICE_TICK")

        except Exception:
            logger.exception("Error serializing/broadcasting event: %s", type(event).__name__)

    async def _broadcast(self, message: str | bytes, *, event_type: str) -> None:
        """Broadcast a message to all connected clients.

        Messages are queued per-client so the publish path never awaits a
        websocket send for hot events.

        Args:
            message: The JSON message to broadcast, or a pre-encoded binary
                frame, which is relayed unwrapped.
        """
        if not self._clients:
            return

        queued_message = self._make_outbound_message(event_type, message)
        for client in tuple(self._clients):
            self._enqueue_for_client(client, queued_message)

    def has_heat_subscribers(self) -> bool:
        """Is anyone watching the heatmap right now?

        A client with no recorded topic set does NOT count. Every client starts
        that way and _topics_allow admits all types for it, so counting it here
        would make the gate below true for the whole connect window of any
        client on any page.
        """
        return any(
            HEAT_EVENT_TYPE in topics for topics in self._client_topics.values()
        )

    def broadcast_heat_column(self, frame: bytes) -> None:
        """Fan one BKH2 column out to the clients watching the heatmap.

        Synchronous, like _enqueue_for_client, so the sampler's emit is never
        stalled by a slow client. The early return is D23's gate and is a short
        circuit: the topic filter would reject the frame inside
        _enqueue_for_client, after the per-client work. What skips the book walk
        itself is ColumnSampler.run's own has_heat_subscribers check, not a
        flag (D345, council blocker B2).
        """
        if not self.has_heat_subscribers():
            return
        queued_message = _QueuedOutboundMessage(
            event_type=HEAT_EVENT_TYPE, hot=False, message=frame
        )
        for client in tuple(self._clients):
            self._enqueue_for_client(client, queued_message)

    async def _send_hello_on_connect(self, websocket: WebSocketServerProtocol) -> None:
        """Send the HELLO product-metadata payload to a newly connected client."""
        try:
            await self._send_to_client(websocket, json.dumps(build_hello()))
        except (websockets.exceptions.ConnectionClosed, BrokenPipeError):
            return
        except Exception:
            logger.exception("Error sending HELLO to client %s", websocket.remote_address)

    async def broadcast_payload(self, payload: dict) -> None:
        """Buffer + broadcast a pre-serialized server-push payload.

        Entry point for the frontend v2 data-plane loops in ``main.py``
        (VOLUME_PROFILE / COB_SNAPSHOT / REGIME_UPDATE / OPTIONS_LADDER):
        mirrors the ``_on_event`` path — always buffered per the payload's
        replay class, even with no clients connected.
        """
        try:
            message = json.dumps(payload)
            event_type = str(payload.get("eventType", ""))
            self._buffer_message(event_type, message)
            if self._clients:
                await self._broadcast(message, event_type=event_type)
        except Exception:
            logger.exception(
                "Error broadcasting payload: %s", payload.get("eventType")
            )

    async def _poll_news_once(self) -> None:
        """Broadcast the news window when it has changed since the last poll.

        The gate is what makes polling affordable: the store moves a handful of
        times a week, so an unchanged tick must cost nothing on the wire. Row
        order is excluded from the fingerprint because the marks are keyed and
        re-sorted client-side, so a reorder is not a change. A ``None`` snapshot
        is a degraded read, held rather than broadcast: an empty layer on screen
        is indistinguishable from "no events today".
        """
        if self._news_fetch is None:
            return
        snapshot = await self._news_fetch()
        if snapshot is None:
            return
        events = list(snapshot.get("events") or [])
        headlines = list(snapshot.get("headlines") or [])
        fingerprint = json.dumps(
            {
                # forecast and previous are in it because the scrape revises them,
                # and a chart left open would hold the superseded number.
                "events": sorted(
                    (
                        str(e.get("key")),
                        e.get("ts"),
                        e.get("actual"),
                        e.get("forecast"),
                        e.get("previous"),
                    )
                    for e in events
                ),
                "headlines": sorted(str(h.get("key")) for h in headlines),
            },
            default=str,
        )
        if fingerprint == self._news_fingerprint:
            return
        self._news_fingerprint = fingerprint
        await self.broadcast_payload(_build_news_state_payload(events, headlines))

    async def _news_poll_loop(self) -> None:
        while True:
            try:
                await self._poll_news_once()
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("News snapshot poll failed")
            await asyncio.sleep(self._NEWS_POLL_INTERVAL_S)

    async def _send_holidays_on_connect(self, websocket: WebSocketServerProtocol) -> None:
        """Send market holidays for the next 30 days as individual MARKET_HOLIDAY events."""
        if not self._calendar:
            return
        if not self._topics_allow(websocket, "MARKET_HOLIDAY"):
            return

        try:
            today = date.today()
            end_date = today + timedelta(days=30)
            holidays = self._calendar.get_holidays_in_range(today, end_date)

            for holiday in holidays:
                # Create individual MARKET_HOLIDAY event for each holiday
                event = MarketHolidayEvent(
                    date=holiday.get("date", ""),
                    name=holiday.get("name", ""),
                    type=holiday.get("type", ""),
                    reason=holiday.get("reason", ""),
                    exchange=holiday.get("exchange", ""),
                )
                data = serialize(event)
                message = json.dumps(data)
                await self._send_to_client(websocket, message)

            if holidays:
                logger.debug(
                    "Sent %d MARKET_HOLIDAY events to client %s",
                    len(holidays),
                    websocket.remote_address,
                )
        except Exception:
            logger.exception("Error sending holidays to client %s", websocket.remote_address)

    async def _send_latest_brief_on_connect(self, websocket: WebSocketServerProtocol) -> None:
        """Send the most recent market brief to a newly connected client."""
        if not self._topics_allow(websocket, "MARKET_BRIEF"):
            return
        try:
            from booksmart.briefs.repository import get_latest_brief

            latest = await get_latest_brief()
            if latest is None:
                return

            event = MarketBriefEvent(
                content=latest["content"],
                timestamp=latest["generated_at"],
                brief_id=latest["id"],
                is_weekly=bool(latest.get("is_weekly", False)),
            )
            data = serialize(event)
            await self._send_to_client(websocket, json.dumps(data))
            logger.debug(
                "Sent latest brief (id=%d) to client %s",
                latest["id"],
                websocket.remote_address,
            )
        except Exception:
            logger.exception("Error sending latest brief to client %s", websocket.remote_address)

    async def _process_request(self, connection: Any, request: Any) -> Any:
        origin = request.headers.get("Origin")
        if self._allowed_origins and origin not in self._allowed_origins:
            connection.booksmart_authenticated = False
            return connection.respond(http.HTTPStatus.FORBIDDEN, "Forbidden\n")

        token = self._extract_auth_token(request)
        # Deliberate refinement: missing token means login-only, not 401, so the
        # client can obtain its first session token without leaking any data.
        if token is None:
            connection.booksmart_authenticated = False
            return None
        if ws_auth.verify_session_token(token, self._auth.secret):
            connection.booksmart_authenticated = True
            return None

        connection.booksmart_authenticated = False
        return connection.respond(http.HTTPStatus.UNAUTHORIZED, "Unauthorized\n")

    @staticmethod
    def _extract_auth_token(request: Any) -> str | None:
        for header_value in request.headers.get_all("Sec-WebSocket-Protocol"):
            for candidate in header_value.split(","):
                protocol = candidate.strip()
                if protocol.startswith(_AUTH_SUBPROTOCOL_PREFIX):
                    return protocol[len(_AUTH_SUBPROTOCOL_PREFIX) :]
        return None

    async def _handle_client_message(self, websocket: WebSocketServerProtocol, raw: str) -> None:
        """Route an incoming client message to the appropriate handler."""
        try:
            msg = json.loads(raw)
        except json.JSONDecodeError:
            logger.debug("Non-JSON message from %s: %s", websocket.remote_address, raw)
            return

        action = msg.get("action")
        req_id = msg.get("reqId")
        if action == "login":
            await self._handle_login(websocket, msg, req_id)
            return
        if action == "generate_brief":
            if getattr(websocket, "booksmart_authenticated", False):
                await self._handle_generate_brief()
            return
        if req_id is None:
            logger.debug("Unknown/unkeyed action from %s: %s", websocket.remote_address, action)
            return
        if not getattr(websocket, "booksmart_authenticated", False):
            await self._send_reply(websocket, req_id, ok=False, error="unauthorized")
            return
        if action == "subscribe":
            await self._handle_subscribe(websocket, msg, req_id)
            return

        try:
            data = await self._dispatch_history_action(action, msg)
            await self._send_reply(websocket, req_id, ok=True, data=data)
        except _UnknownAction:
            logger.info(
                "ws.request_rejected action=%s reason=unknown_action req_id=%s client=%s",
                action,
                req_id,
                websocket.remote_address,
            )
            await self._send_reply(websocket, req_id, ok=False, error="unknown_action")
        except BadRequestError as e:
            # BadRequest replies were previously invisible server-side — the
            # ultra review's "make it observable" mandate (2026-07-20).
            logger.info(
                "ws.request_rejected action=%s domain=%s reason=%s req_id=%s client=%s",
                action,
                msg.get("domain"),
                e,
                req_id,
                websocket.remote_address,
            )
            await self._send_reply(websocket, req_id, ok=False, error=str(e))
        except Exception:
            logger.exception(
                "Error handling WebSocket action %s from %s",
                action,
                websocket.remote_address,
            )
            await self._send_reply(websocket, req_id, ok=False, error="internal_error")

    async def _handle_subscribe(
        self,
        websocket: WebSocketServerProtocol,
        msg: dict[str, Any],
        req_id: Any,
    ) -> None:
        """Replace the client's topic set (plan §4.2).

        An unknown topic name rejects the whole request (the current set is
        left untouched) and the error reply lists the valid names.
        """
        raw_topics = msg.get("topics")
        if not isinstance(raw_topics, list):
            await self._send_reply(
                websocket,
                req_id,
                ok=False,
                error="invalid_topics",
                data={"valid_topics": sorted(VALID_TOPICS)},
            )
            return
        topics = [str(topic) for topic in raw_topics]
        unknown = sorted(set(topics) - VALID_TOPICS)
        if unknown:
            await self._send_reply(
                websocket,
                req_id,
                ok=False,
                error="unknown_topic",
                data={"unknown": unknown, "valid_topics": sorted(VALID_TOPICS)},
            )
            return
        self._client_topics[websocket] = frozenset(topics)
        if HEAT_EVENT_TYPE not in self._client_topics[websocket]:
            # Codex council minor 1. The heat mailbox is the only queue holding
            # a message across enqueue and drain, and _enqueue_for_client
            # filtered on the topic set as it stood then, so a column would ship.
            self._client_heat[websocket] = None
        await self._send_reply(
            websocket, req_id, ok=True, data={"topics": sorted(set(topics))}
        )

    async def _handle_login(
        self,
        websocket: WebSocketServerProtocol,
        msg: dict[str, Any],
        req_id: Any,
    ) -> None:
        ip = websocket.remote_address[0] if websocket.remote_address else "unknown"
        if self._rate_limiter.is_locked(ip):
            logger.warning("WebSocket login rate-limited for ip=%s", ip)
            await self._send_reply(websocket, req_id, ok=False, error="rate_limited")
            return

        passphrase = msg.get("passphrase") or ""
        if ws_auth.verify_passphrase(passphrase, self._auth.passphrase_hash):
            self._rate_limiter.record_success(ip)
            token = ws_auth.issue_session_token(
                self._auth.secret,
                self._auth.token_ttl_seconds,
            )
            logger.info("WebSocket login succeeded for ip=%s", ip)
            await self._send_reply(
                websocket,
                req_id,
                ok=True,
                data={"token": token, "ttl": self._auth.token_ttl_seconds},
            )
            return

        self._rate_limiter.record_failure(ip)
        logger.warning("WebSocket login failed for ip=%s", ip)
        await self._send_reply(websocket, req_id, ok=False, error="invalid_passphrase")

    async def _send_reply(
        self,
        websocket: WebSocketServerProtocol,
        req_id: Any,
        *,
        ok: bool,
        data: Any = None,
        error: str | None = None,
    ) -> None:
        reply: dict[str, Any] = {"eventType": "REPLY", "reqId": req_id, "ok": ok}
        if data is not None:
            reply["data"] = data
        if error is not None:
            reply["error"] = error
        message = json.dumps(reply)
        # An authenticated session's drain task owns ALL sends, so the reply goes
        # through the control queue and can never race an event send, which
        # websockets forbids. A login-only connection has no drain task.
        if websocket in self._client_control:
            self._enqueue_for_client(
                websocket, self._make_outbound_message("REPLY", message)
            )
        else:
            await self._send_to_client(websocket, message)

    async def _dispatch_history_action(self, action: Any, msg: dict[str, Any]) -> Any:
        from booksmart.briefs import repository as briefs_repo
        from booksmart.signals import repository as signals_repo
        from booksmart.websocket import serializers as ws_serializers

        if action == "list_briefs":
            rows = await briefs_repo.list_recent_briefs(int(msg.get("limit", 50)))
            return [ws_serializers.normalize_brief_history(row) for row in rows]
        if action == "get_brief":
            row = await briefs_repo.get_brief_by_id(int(msg["id"]))
            return ws_serializers.normalize_brief_history(row) if row else None
        if action == "list_signal_sessions":
            return await signals_repo.list_signal_sessions(int(msg.get("limit", 50)))
        if action == "list_signals":
            rows = await signals_repo.list_signals(
                str(msg["session"]),
                int(msg.get("limit", 100)),
            )
            return [ws_serializers.normalize_signal_summary(row) for row in rows]
        if action == "get_signal":
            row = await signals_repo.get_signal_by_code(str(msg["code"]))
            return ws_serializers.normalize_signal_full(row) if row else None
        if action == "get_bars":
            if self._bar_repo is None:
                return {"instrument": "", "bars": []}
            from ..core.active_instrument import get_active_instrument_provider

            active_root = get_active_instrument_provider().root_symbol
            root = str(msg.get("root", active_root))
            limit = max(1, min(int(msg.get("limit", 1500)), 5000))
            before_raw = msg.get("before")
            end_raw = msg.get("end")
            # D12. A named contract is taken as-is. The resolver picks whichever
            # contract of `root` has the most volume in the window, so for the
            # first day after a roll it still answers the OUTGOING one.
            named = msg.get("instrument")
            named = str(named) if named else None
            if before_raw is None and end_raw is not None:
                # Legacy explicit fixed-range form {end, limit}: the `limit`
                # 1-min bars in the window [end - limit*60, end], byte-identical
                # to the original. `before` always wins over `end` (below).
                end = int(end_raw)
                start = end - limit * 60
                instrument = named or await self._bar_repo.resolve_front_month_instrument(
                    root,
                    start,
                    end,
                    sources=_CHART_TAPES,
                )
                if instrument is None:
                    return {"instrument": "", "bars": []}
                bars = await self._bar_repo.load_range(
                    instrument, start, end, sources=_CHART_TAPES
                )
                if not bars:
                    return {"instrument": "", "bars": []}
                return {
                    "instrument": instrument,
                    "bars": [ws_serializers.normalize_bar(bar) for bar in bars],
                }
            # Gap-aware count-based form (D-H2). The anchor window includes the
            # anchor bar, so it is non-empty by construction, and the load is a
            # count query, so a cursor inside a session gap still returns bars.
            cursor = int(before_raw) if before_raw is not None else int(time.time())
            if named is not None:
                # The anchor exists only to hand the resolver a window with bars
                # in it, so a named contract leaves both queries nothing to do.
                # An empty load below returns the same payload a None anchor would.
                instrument = named
            else:
                anchor = await self._bar_repo.latest_epoch_for_root(
                    root, cursor, sources=_CHART_TAPES
                )
                if anchor is None:
                    return {"instrument": "", "bars": []}
                instrument = await self._bar_repo.resolve_front_month_instrument(
                    root,
                    anchor - limit * 60,
                    anchor,
                    sources=_CHART_TAPES,
                )
                if instrument is None:
                    return {"instrument": "", "bars": []}
            bars = await self._bar_repo.load_before(
                instrument, cursor, limit, sources=_CHART_TAPES
            )
            if not bars:
                return {"instrument": "", "bars": []}
            return {
                "instrument": instrument,
                "bars": [ws_serializers.normalize_bar(bar) for bar in bars],
            }
        if action == "get_heatmap_columns":
            from ..heatmap.repository import get_heatmap_columns

            return await get_heatmap_columns(msg, self._heatmap_repo)
        if action == "get_large_trades":
            if self._large_trade_repo is None:
                return []
            instrument = str(msg["instrument"])
            limit = max(1, min(int(msg.get("limit", 50)), 500))
            rows = await self._large_trade_repo.load_recent(instrument, limit=limit)
            return [ws_serializers.normalize_large_trade(row) for row in rows]
        if action == "get_hello":
            return build_hello()
        if action == "get_history":
            if self._history_api is None:
                return {"instrument": "", "rows": []}
            _t0 = time.perf_counter()
            result = await self._history_api.get_history(msg)
            logger.info(
                "ws.get_history domain=%s limit=%s rows=%d dur_ms=%d",
                msg.get("domain"),
                msg.get("limit"),
                len(result.get("rows", [])) if isinstance(result, dict) else -1,
                round((time.perf_counter() - _t0) * 1000),
            )
            return result
        if action == "get_settings":
            if self._history_api is None:
                return {"entries": {}}
            return await self._history_api.get_settings(msg)
        if action == "set_settings":
            if self._history_api is None:
                raise BadRequestError("settings_unavailable")
            return await self._history_api.set_settings(msg)
        if action == "get_outlook_run":
            if self._history_api is None:
                return {"run": None}
            return await self._history_api.get_outlook_run(msg)
        if action == "generate_outlook":
            frame = msg.get("frame")
            if not isinstance(frame, str) or frame not in outlook_schedule.CLOSES:
                raise BadRequestError("bad_frame")
            if self._outlook_service is None:
                raise BadRequestError("outlook_unavailable")
            accepted, running = self._outlook_service.request_run(frame)
            return {"accepted": accepted, "running_frame": running}
        if action == "get_specialist_cadence":
            if self._history_api is None:
                return {"cadence": "hour"}
            return await self._history_api.get_specialist_cadence(msg)
        if action == "set_specialist_cadence":
            if self._history_api is None:
                raise BadRequestError("cadence_not_saved")
            return await self._history_api.set_specialist_cadence(msg)
        raise _UnknownAction(action)

    async def _handle_generate_brief(self) -> None:
        """On-demand brief generation triggered by a WebSocket client."""
        if self._orchestrator is None:
            logger.warning("On-demand brief requested but orchestrator not set")
            return

        logger.info("On-demand brief generation requested via WebSocket")
        brief_result = await self._orchestrator.generate_brief_result(self._instrument)
        if brief_result is None:
            logger.warning("On-demand brief generation returned None")
            return
        content = brief_result.content
        fallback_alert = brief_result.fallback_alert

        if self._bot and fallback_alert:
            from booksmart.telegram.formatters import format_brief_fallback_alert

            try:
                await self._bot.broadcast_brief_alert(
                    format_brief_fallback_alert(fallback_alert)
                )
            except Exception:
                logger.exception("Failed to broadcast on-demand brief fallback alert")

        from booksmart.briefs.formatting import prepend_market_brief_prefix, resolve_brief_session
        from booksmart.briefs.repository import save_brief

        now = datetime.now(timezone.utc)
        content = prepend_market_brief_prefix(
            content,
            generated_at=now,
            label="ON_DEMAND",
        )
        default_session = (
            self._killzone_scheduler.get_current_session() if self._killzone_scheduler else None
        )
        session = resolve_brief_session("ON_DEMAND", default_session=default_session)
        brief_id = await save_brief(content=content, session=session)

        event = MarketBriefEvent(
            content=content,
            timestamp=now,
            brief_id=brief_id,
        )

        # Publish to EventBus (reaches all WS clients via _on_event)
        await self._event_bus.publish(event)

        # Broadcast to Telegram
        if self._bot:
            await self._bot.broadcast_brief(content)

        logger.info("On-demand brief generated and broadcast (id=%d)", brief_id)

    def set_options_status(self, connected: bool, message: str = "") -> None:
        self._options_feed_connected = connected
        payload = _build_options_status_payload(connected, message)
        if payload == self._options_status:
            return
        self._options_status = payload
        if self._running and self._clients:
            asyncio.create_task(
                self._broadcast(json.dumps(payload), event_type=payload["eventType"])
            )

    def set_options_feed_connected(self, connected: bool) -> None:
        self.set_options_status(
            connected,
            "" if connected else "Options feed not connected",
        )

    async def _send_options_status_on_connect(self, websocket: WebSocketServerProtocol) -> None:
        """Send options feed connection status to a newly connected client."""
        try:
            status = self._options_status
            await self._send_to_client(websocket, json.dumps(status))
            logger.debug(
                "Sent OPTIONS_STATUS to client %s: connected=%s message=%s",
                websocket.remote_address,
                status["connected"],
                status["message"],
            )
        except Exception:
            logger.exception("Error sending options status to client %s", websocket.remote_address)

    async def _depth_broadcast_loop(self) -> None:
        """Background task: poll DepthStreamer and broadcast to all clients."""
        while True:
            try:
                await asyncio.sleep(0.05)  # poll at 20 Hz, streamer rate-limits to 4 FPS
                if self._depth_streamer is None:
                    break
                snapshot = self._depth_streamer.get_snapshot()
                if snapshot is None:
                    continue
                message = json.dumps(snapshot)
                self._buffer_message("DEPTH_SNAPSHOT", message)
                if self._clients:
                    await self._broadcast(message, event_type="DEPTH_SNAPSHOT")
            except asyncio.CancelledError:
                break
            except Exception:
                logger.exception("Error in depth broadcast loop")

    async def _send_uoa_status_on_connect(self, websocket: WebSocketServerProtocol) -> None:
        """Send UOA degraded status to a newly connected client."""
        try:
            status = {
                "eventType": "UOA_STATUS",
                "degraded": self._uoa_degraded,
                "message": (
                    "Volume-spike mode: block trades unavailable" if self._uoa_degraded else ""
                ),
                "supported_signals": ["SPIKE"] if self._uoa_degraded else [],
            }
            await self._send_to_client(websocket, json.dumps(status))
            logger.debug(
                "Sent UOA_STATUS to client %s: degraded=%s",
                websocket.remote_address,
                self._uoa_degraded,
            )
        except Exception:
            logger.exception("Error sending UOA status to client %s", websocket.remote_address)

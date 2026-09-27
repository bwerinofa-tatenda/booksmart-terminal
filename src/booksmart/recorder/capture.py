"""Dedicated NATS capture recorder for live tick storage."""

from __future__ import annotations

import logging
import time
from datetime import date, datetime, timedelta, timezone

import msgpack
import nats
from nats.aio.client import Client as NatsClient
from nats.errors import SlowConsumerError

from ..core.types import Side
from ..feeds.nats_feed import (
    _AGGRESSOR_BUY,
    _AGGRESSOR_SELL,
    _K_AGGRESSOR,
    _K_ASK_PRICE,
    _K_ASK_SIZE,
    _K_BID_PRICE,
    _K_BID_SIZE,
    _K_EXCHANGE,
    _K_IS_SNAPSHOT,
    _K_MBP_ASK_PRICES,
    _K_MBP_ASK_SIZES,
    _K_MBP_BID_PRICES,
    _K_MBP_BID_SIZES,
    _K_MBP_UPDATE_TYPE,
    _K_SSBOE,
    _K_SYMBOL,
    _K_TRADE_PRICE,
    _K_TRADE_SIZE,
    _K_TYPE,
    _K_USECS,
    _TICK_BBO,
    _TICK_MBP,
    _TICK_PENDING_BYTES_LIMIT,
    _TICK_PENDING_MSGS_LIMIT,
    _TICK_TRADE,
    NatsFeed,
)
from ..options.feeds.config import parse_option_symbol

logger = logging.getLogger(__name__)

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


class CaptureRecorder:
    """Decode bridge ticks on a separate NATS connection and enqueue rows."""

    def __init__(
        self,
        batch_writer,
        nats_url: str,
        *,
        mbp_sample_seconds: int = 1,
        mbp_enabled: bool = False,
        bbo_size_sample_ms: int = 0,
        options_underlying: str = "",
        options_exchange: str = "",
        instrument_exchange: str = "",
        instrument_root: str = "",
        coverage_tracker=None,
        symbology=None,
    ) -> None:
        self._batch_writer = batch_writer
        self._coverage_tracker = coverage_tracker
        self._nats_url = nats_url
        self._mbp_sample_seconds = int(mbp_sample_seconds)
        self._mbp_enabled = bool(mbp_enabled)
        self._bbo_size_sample_ms = int(bbo_size_sample_ms)
        self._options_underlying = options_underlying
        # E2: exchange scope for the options-trade wildcard. With it set, the
        # capture subject pins the exchange token so a COMEX (GC) recorder never
        # persists CME prints its grammar happens to parse (GC's parser accepts
        # ES daily roots). Empty = the legacy full wildcard (bare construction /
        # tests) — byte-compatible.
        self._options_exchange = options_exchange
        # Active product root for the futures-tick scope (council #9). ES and NQ
        # share the CME exchange, so the exchange-scoped subject alone lets an ES
        # process persist NQ trades (and vice versa) into the shared DB. With a
        # root set, a futures tick whose symbol does not start with this root is
        # dropped. Empty = no root filter (single-owner / tests); GC (COMEX) sees
        # only GC-prefixed symbols on its exchange, so the filter is a no-op there
        # and recorded output stays byte-identical.
        self._instrument_root = instrument_root
        # Contract scope on top of the root filter (operator ruling 2026-08-14,
        # docs/heatmap-feasibility.md §66.5). The root filter separates products; it
        # was never a contract filter and nothing else was one either, so any month
        # sharing the root was recorded — 289,141 ESZ6/NQZ6 rows on 2026-08-12. With
        # a provider set, only the resolved front month is in scope, plus the next
        # contract while both are live across a roll. Attached after construction
        # via set_active_instrument_provider; unset = root filter only, so GC and
        # every bare construction stay byte-identical.
        self._active_instrument_provider = None
        self._scope_cache: tuple[tuple[date, str | None], frozenset[str]] | None = None
        # Active product's option-symbol grammar (WP7b). ``symbology`` exposes
        # ``.parse(symbol) -> dict | None`` (WP1c ``GCOptionSymbology`` pattern);
        # ``None`` binds the module-level GC ``parse_option_symbol`` so the GC
        # recorder stays byte-identical.
        self._parse_symbol = symbology.parse if symbology is not None else parse_option_symbol
        # Scope the futures tick capture to this instance's exchange (shared-spine
        # bulkhead, plan A.5): with an exchange set, the wildcard tick subjects
        # become ``rithmic.{dt}.*.{exchange}`` so a COMEX process never captures
        # CME rows (and vice versa) into the shared DB. Empty = wildcard (the
        # single-process "one wildcard owner" case). GC (COMEX) captures the same
        # rows as the old ``>`` wildcard, so recorded output is byte-identical.
        self._instrument_exchange = instrument_exchange

        self.started_at: datetime | None = None
        self.decode_errors = 0
        self.snapshot_rows_skipped = 0

        self._nc: NatsClient | None = None
        self._subscriptions: list = []
        self._connected = False
        self._trade_seq = time.time_ns() % 1_000_000
        self._option_trade_seq = time.time_ns() % 1_000_000

        self._last_trade_price: dict[str, float] = {}
        self._last_trade_side: dict[str, int] = {}
        self._last_bbo_bid: dict[str, float] = {}
        self._last_bbo_ask: dict[str, float] = {}
        self._pending_mbp: dict[str, tuple[int, dict]] = {}
        self._bbo_prices_seen: dict[str, tuple[float, float]] = {}
        self._pending_bbo: dict[str, tuple[int, dict]] = {}

    def _tick_subject(self, data_type: str) -> str:
        """NATS subject for a futures tick stream, scoped to this instance.

        With an ``instrument_exchange`` set, the symbol token is wildcarded but the
        exchange token is pinned (``rithmic.{dt}.*.{exchange}``); otherwise the
        full multi-token wildcard (``rithmic.{dt}.>``) is used.
        """
        if self._instrument_exchange:
            return f"rithmic.{data_type}.*.{self._instrument_exchange}"
        return f"rithmic.{data_type}.>"

    def _options_trade_subject(self) -> str:
        """NATS subject for the options-trade capture, scoped to the UOA exchange.

        With ``options_exchange`` set the symbol token is wildcarded but the
        exchange token is pinned (``rithmic.options.trade.*.{exchange}``);
        otherwise the legacy full wildcard (``rithmic.options.trade.>``) is
        kept (E2 exchange scoping — see __init__).
        """
        if self._options_exchange:
            return f"rithmic.options.trade.*.{self._options_exchange}"
        return "rithmic.options.trade.>"

    def set_active_instrument_provider(self, provider) -> None:
        """Attach the contract scope after construction.

        The recorder is built before the provider exists in ``main.py`` (``:1870``
        against ``:1964``), and the provider is a process singleton that must not be
        constructed twice, so the scope is injected rather than passed in. Mirrors
        ``ActiveInstrumentProvider.set_feed``, which solves the same ordering problem
        in the other direction.
        """
        self._active_instrument_provider = provider
        self._scope_cache = None
        if provider is not None:
            provider.on_instrument_change(self._invalidate_contract_scope)

    def _invalidate_contract_scope(self, *_args) -> None:
        """Drop the cached contract scope. Registered on the provider's roll signal.

        Takes ``*_args`` because the provider calls its listeners with ``(old, new)``.
        """
        self._scope_cache = None

    def _contract_scope(self) -> frozenset[str]:
        """The contract symbols in scope right now, cached per date and flag value.

        Recomputed once per date, immediately on a confirmed roll, and whenever the
        bridge's front-month flag moves. The tick path calls this per message, and
        resolving the front month walks the calendar, so an uncached read would put
        that walk on every trade and quote. The flag is part of the key rather than
        a listener because reading it is one dict lookup on the feed, while the two
        calendar answers below are the expensive part; in replay and synthetic there
        is no feed, the flag is always None, and the key degrades to the date alone.

        The set is a union, not an intersection, and that is deliberate: the
        RESOLVED front month, the bridge's flag, and the calendar's next two
        contracts while the calendar says a roll is due. Those disagree during a
        roll and the ruling of 2026-08-14 is that the disagreement degrades the
        data rather than losing it.

        The flag is a separate term from the resolved answer because since D8 it is
        no longer reachable through the resolved one. The confirmed contract now
        outranks the flag, so an early flip leaves get_symbol() on the outgoing
        month; without this term the recorder would drop every tick on the incoming
        contract until the volume gate agreed. Over-capture can be deleted later,
        and live rows on a contract that is genuinely trading cannot be recovered.
        """
        provider = self._active_instrument_provider
        bridge = provider.bridge_front_month
        key = (date.today(), bridge)
        cached = self._scope_cache
        if cached is not None and cached[0] == key:
            return cached[1]

        scope = {provider.get_symbol()}
        if bridge:
            scope.add(bridge)
        if provider.should_roll():
            scope.update(c.symbol for c in provider.get_contract_chain(count=2))
        frozen = frozenset(scope)
        self._scope_cache = (key, frozen)
        return frozen

    def _futures_symbol_in_scope(self, symbol: str) -> bool:
        """Whether a futures tick symbol belongs in this instance's capture.

        Two filters, applied in order.

        Council #9, the product filter: with a root set, only symbols that start with
        it are in scope (``ES`` matches ``ESM6`` but not ``NQM6`` or the ``MES``/``MNQ``
        micros, which carry the ``M`` prefix). Empty root = no filter.

        The 2026-08-14 ruling, the contract filter: with a provider set, the symbol
        must also be a contract this recorder is meant to hold. ``"ESZ6".startswith("ES")``
        is ``True``, which is why the root filter alone let a back month through.
        No provider = product filter only, so existing callers are unchanged.
        """
        if not self._instrument_root:
            return True
        if not symbol.startswith(self._instrument_root):
            return False
        if self._active_instrument_provider is None:
            return True
        return symbol in self._contract_scope()

    async def connect(self) -> None:
        if self._nc and self._nc.is_connected:
            return
        if self._connected:
            return

        logger.info("Recorder connecting to NATS: %s", self._nats_url)
        self._nc = await nats.connect(
            self._nats_url,
            reconnected_cb=self._on_reconnected,
            disconnected_cb=self._on_disconnected,
            error_cb=self._on_error,
            max_reconnect_attempts=-1,
        )

        subscriptions = [
            (self._tick_subject("trade"), self._on_trade_message),
            (self._tick_subject("bbo"), self._on_bbo_message),
            # Options trades are keyed by underlying, not by this instance's
            # futures exchange; the wildcard-capture parse-gate is WP7b (A.5).
            # E2: scoped to the UOA source's exchange when configured (GC →
            # COMEX, ES/NQ → CME); blank keeps the legacy full wildcard.
            (self._options_trade_subject(), self._on_option_trade_message),
        ]
        # MBP snapshots are unconsumed (AG-10): only subscribe/capture them when
        # explicitly enabled, so a disabled recorder never runs _on_mbp_message
        # or _emit_mbp_row and no rows land in the (retention-bounded) table.
        if self._mbp_enabled:
            subscriptions.append((self._tick_subject("mbp"), self._on_mbp_message))
        for subject, callback in subscriptions:
            sub = await self._nc.subscribe(
                subject,
                cb=callback,
                pending_msgs_limit=_TICK_PENDING_MSGS_LIMIT,
                pending_bytes_limit=_TICK_PENDING_BYTES_LIMIT,
            )
            self._subscriptions.append(sub)

        if self.started_at is None:
            self.started_at = datetime.now(timezone.utc)
        self._connected = True
        logger.info("Recorder NATS connected: %s", self._nats_url)

    async def disconnect(self) -> None:
        if self._nc:
            try:
                await self._nc.drain()
            except Exception:
                logger.warning("Recorder NATS drain failed", exc_info=True)
            self._nc = None
        self.flush_pending_mbp()
        self.flush_pending_bbo()
        self._subscriptions.clear()
        self._connected = False

    def flush_pending_mbp(self) -> None:
        pending = list(self._pending_mbp.values())
        self._pending_mbp.clear()
        for _bucket, row in pending:
            self._emit_mbp_row(row)

    def flush_pending_bbo(self) -> None:
        pending = list(self._pending_bbo.values())
        self._pending_bbo.clear()
        for _bucket, row in pending:
            self._emit_bbo_row(row)

    def _sample_bbo_row(self, row: dict) -> None:
        """D594: a price change goes out at once; size-only rows keep the last per bucket."""
        instrument = row["instrument"]
        bucket = (row["ts"] - _EPOCH) // timedelta(milliseconds=self._bbo_size_sample_ms)
        pending = self._pending_bbo.get(instrument)
        if pending is not None and pending[0] != bucket:
            self._emit_bbo_row(self._pending_bbo.pop(instrument)[1])
        prices = (row["bid"], row["ask"])
        if self._bbo_prices_seen.get(instrument) != prices:
            self._bbo_prices_seen[instrument] = prices
            self._pending_bbo.pop(instrument, None)
            self._emit_bbo_row(row)
        else:
            self._pending_bbo[instrument] = (bucket, row)

    async def _on_trade_message(self, msg) -> None:
        try:
            tick = self._decode(msg.data)
            row = self._trade_row(tick)
            if row is None:
                return
            if self._batch_writer.add("trades", row):
                self._record_coverage("trade", row["instrument"], row["ts"])
        except Exception:
            self.decode_errors += 1
            logger.warning("recorder.trade_decode_failed", exc_info=True)

    async def _on_bbo_message(self, msg) -> None:
        try:
            tick = self._decode(msg.data)
            row = self._bbo_row(tick)
            if row is None:
                return
            if self._bbo_size_sample_ms > 0:
                self._sample_bbo_row(row)
            else:
                self._emit_bbo_row(row)
        except Exception:
            self.decode_errors += 1
            logger.warning("recorder.bbo_decode_failed", exc_info=True)

    async def _on_mbp_message(self, msg) -> None:
        try:
            tick = self._decode(msg.data)
            row = self._mbp_row(tick)
            if row is None:
                return
            bucket = int(row["ts"].timestamp()) // max(self._mbp_sample_seconds, 1)
            previous = self._pending_mbp.get(row["instrument"])
            if previous is not None and previous[0] != bucket:
                self._emit_mbp_row(previous[1])
            self._pending_mbp[row["instrument"]] = (bucket, row)
        except Exception:
            self.decode_errors += 1
            logger.warning("recorder.mbp_decode_failed", exc_info=True)

    async def _on_option_trade_message(self, msg) -> None:
        try:
            tick = self._decode(msg.data)
            row = self._options_trade_row(tick)
            if row is None:
                return
            if self._batch_writer.add("options_trades", row):
                instrument = row["underlying"] or "*"
                self._record_coverage("options_trade", instrument, row["ts"])
        except Exception:
            self.decode_errors += 1
            logger.warning("recorder.options_trade_decode_failed", exc_info=True)

    def _decode(self, data: bytes) -> list | dict:
        return msgpack.unpackb(data, raw=False, strict_map_key=False)

    def _trade_row(self, tick: list | dict) -> dict | None:
        g = self._tick_getter(tick)
        if int(g(_K_TYPE, _TICK_TRADE) or 0) != _TICK_TRADE:
            return None
        symbol = g(_K_SYMBOL, "") or ""
        price = float(g(_K_TRADE_PRICE, 0.0) or 0.0)
        size = int(g(_K_TRADE_SIZE, 0) or 0)
        if not symbol or price <= 0 or size <= 0:
            return None
        if not self._futures_symbol_in_scope(symbol):
            return None

        aggressor = int(g(_K_AGGRESSOR, 0) or 0)
        if aggressor == _AGGRESSOR_BUY:
            side = _AGGRESSOR_BUY
        elif aggressor == _AGGRESSOR_SELL:
            side = _AGGRESSOR_SELL
        else:
            side = self._infer_trade_side(symbol, price)

        ts = self._timestamp(g)
        self._trade_seq += 1
        trade_id = f"{symbol}:{int(ts.timestamp())}:{self._trade_seq}"
        self._last_trade_price[symbol] = price
        self._last_trade_side[symbol] = side
        return {
            "ts": ts,
            "instrument": symbol,
            "price": price,
            "volume": size,
            "side": side,
            "aggressor_raw": aggressor,
            "trade_id": trade_id,
            "source": "live",
        }

    def _bbo_row(self, tick: list | dict) -> dict | None:
        g = self._tick_getter(tick)
        if int(g(_K_TYPE, _TICK_BBO) or 0) != _TICK_BBO:
            return None
        symbol = g(_K_SYMBOL, "") or ""
        bid = float(g(_K_BID_PRICE, 0.0) or 0.0)
        ask = float(g(_K_ASK_PRICE, 0.0) or 0.0)
        if not symbol or (bid <= 0 and ask <= 0):
            return None
        if not self._futures_symbol_in_scope(symbol):
            return None
        bid_size = int(g(_K_BID_SIZE, 0) or 0) if bid > 0 else 0
        ask_size = int(g(_K_ASK_SIZE, 0) or 0) if ask > 0 else 0
        if bid > 0:
            self._last_bbo_bid[symbol] = bid
        if ask > 0:
            self._last_bbo_ask[symbol] = ask
        return {
            "ts": self._timestamp(g),
            "instrument": symbol,
            "bid": bid if bid > 0 else 0.0,
            "ask": ask if ask > 0 else 0.0,
            "bid_size": bid_size,
            "ask_size": ask_size,
        }

    def _mbp_row(self, tick: list | dict) -> dict | None:
        g = self._tick_getter(tick)
        if int(g(_K_TYPE, _TICK_MBP) or 0) != _TICK_MBP:
            return None
        symbol = g(_K_SYMBOL, "") or ""
        if not symbol:
            return None
        if not self._futures_symbol_in_scope(symbol):
            return None
        bid_prices = g(_K_MBP_BID_PRICES) or []
        bid_sizes = g(_K_MBP_BID_SIZES) or []
        ask_prices = g(_K_MBP_ASK_PRICES) or []
        ask_sizes = g(_K_MBP_ASK_SIZES) or []
        update_type = int(g(_K_MBP_UPDATE_TYPE, 0) or 0)
        # ``strict`` for the same reason as the live decoder in nats_feed: unequal
        # price/size arrays mean a malformed frame, and silently recording the
        # truncation would bake a partial book into the replay tape. The caller
        # (``_on_mbp_message``) counts and logs the drop.
        bids = [
            [float(price), int(size)]
            for price, size in zip(bid_prices, bid_sizes, strict=True)
            if price and price > 0 and size is not None and size >= 0
        ]
        asks = [
            [float(price), int(size)]
            for price, size in zip(ask_prices, ask_sizes, strict=True)
            if price and price > 0 and size is not None and size >= 0
        ]
        if not bids and not asks and update_type not in (1, 2):
            return None
        return {
            "ts": self._timestamp(g),
            "instrument": symbol,
            "bids": bids[:10],
            "asks": asks[:10],
            "update_type": update_type,
        }

    def _options_trade_row(self, tick: list | dict) -> dict | None:
        g = self._tick_getter(tick)
        if int(g(_K_TYPE, _TICK_TRADE) or 0) != _TICK_TRADE:
            return None
        symbol = g(_K_SYMBOL, "") or ""
        price = float(g(_K_TRADE_PRICE, 0.0) or 0.0)
        size = int(g(_K_TRADE_SIZE, 0) or 0)
        if not symbol or price <= 0 or size <= 0:
            return None

        # Wildcard-capture parse-gate (§5.7 / plan A.5): the tap subscribes the
        # shared ``rithmic.options.trade.>`` wildcard, so on the shared spine it
        # sees every product's prints. A print that does not parse under THIS
        # product's symbology is a foreign/event contract — drop it (do NOT write
        # an ``underlying=""`` row). Intentional recorder-side delta: GC stops
        # persisting the rare unparseable rows it used to write; capture-only
        # table, no analytics consumer.
        if self._parse_symbol(symbol) is None:
            return None
        # B7: a vendor snapshot restates a print that was already stored; storing it
        # again writes a duplicate trade at a whole-second timestamp.
        if bool(g(_K_IS_SNAPSHOT, False)):
            self.snapshot_rows_skipped += 1
            n = self.snapshot_rows_skipped
            # The feed's cadence (nats_options_feed.py), so the two counters read alike.
            if n in (1, 100) or n % 1000 == 0:
                logger.info("recorder.snapshot_row_skipped %s (%d this process)", symbol, n)
            return None
        underlying = self._options_underlying
        exchange = g(_K_EXCHANGE, "") or ""
        ts = self._timestamp(g)
        self._option_trade_seq += 1
        trade_id = f"{symbol}:{int(ts.timestamp())}:{self._option_trade_seq}"
        return {
            "ts": ts,
            "symbol": symbol,
            "underlying": underlying,
            "exchange": exchange,
            "price": price,
            "volume": size,
            "aggressor": int(g(_K_AGGRESSOR, 0) or 0),
            "trade_id": trade_id,
        }

    def _emit_mbp_row(self, row: dict) -> None:
        if self._batch_writer.add("mbp_snapshots", row):
            self._record_coverage("mbp", row["instrument"], row["ts"])

    def _emit_bbo_row(self, row: dict) -> None:
        if self._batch_writer.add("bbo_quotes", row):
            self._record_coverage("bbo", row["instrument"], row["ts"])

    def _record_coverage(self, data_type: str, instrument: str, ts: datetime) -> None:
        if self._coverage_tracker is not None:
            self._coverage_tracker.record(data_type, instrument, ts)

    def _infer_trade_side(self, symbol: str, price: float) -> int:
        last_trade_side = None
        last_side = self._last_trade_side.get(symbol)
        if last_side == _AGGRESSOR_BUY:
            last_trade_side = Side.BUY
        elif last_side == _AGGRESSOR_SELL:
            last_trade_side = Side.SELL

        side = NatsFeed._infer_trade_side_from_context(
            price=price,
            last_trade_price=self._last_trade_price.get(symbol),
            last_trade_side=last_trade_side,
            bbo_bid=self._last_bbo_bid.get(symbol),
            bbo_ask=self._last_bbo_ask.get(symbol),
        )
        return _AGGRESSOR_BUY if side.value == "BUY" else _AGGRESSOR_SELL

    @staticmethod
    def _tick_getter(tick: list | dict):
        if isinstance(tick, (list, tuple)):
            return lambda key, default=None: tick[key] if key < len(tick) else default
        return lambda key, default=None: tick.get(key, default)

    @staticmethod
    def _timestamp(g) -> datetime:
        ssboe = int(g(_K_SSBOE, 0) or 0)
        usecs = int(g(_K_USECS, 0) or 0)
        if ssboe:
            return datetime.fromtimestamp(ssboe + usecs / 1_000_000, tz=timezone.utc)
        return datetime.now(timezone.utc)

    async def _on_reconnected(self) -> None:
        self._connected = True
        logger.warning("Recorder NATS reconnected")

    async def _on_disconnected(self) -> None:
        self._connected = False
        logger.warning("Recorder NATS disconnected")

    async def _on_error(self, e: Exception) -> None:
        if isinstance(e, SlowConsumerError):
            sub = getattr(e, "sub", None)
            logger.warning(
                "Recorder NATS slow consumer: subject=%s sid=%s "
                "pending_msgs=%s pending_bytes=%s",
                getattr(e, "subject", "?"),
                getattr(e, "sid", "?"),
                getattr(sub, "pending_msgs", "?"),
                getattr(sub, "pending_bytes", "?"),
            )
            return
        logger.error("Recorder NATS error: %s", e)

"""Live minute-bar feed driven by the C# bridge's TimeBar stream.

The bridge publishes one finalized ``HistoricalBar`` per minute to
``rithmic.bars.live.{symbol}.{exchange}`` (request_id="live"), and its ssboe
carries Rithmic's end-of-interval marker: the frame labelled 12:35:00 is the
record of 12:34:00-12:35:00. ``to_open_edge`` re-stamps it onto the minute it
covers as it arrives, so every epoch this feed puts into the series or the
database is an opening edge, the same axis a trade ts uses. See ``series.py``
for the authoritative note. This feed mirrors those bars into an in-memory
``BarSeries`` and, when a repository is supplied, persists each bar once
it closes (the arrival of minute ``M`` finalizes every open minute before
``M``). Startup seeds the series from the database and heals any tail gap
via a one-shot ``history_replay`` through ``HistoricalBarFetcher``.

The feed owns its own NATS connection and must never crash the app:
repository and fetcher failures are logged and swallowed.
"""

from __future__ import annotations

import logging
import time
from datetime import datetime, timezone
from typing import Any, Callable

import nats
from nats.errors import SlowConsumerError

from ..historical import HistoricalBarFetcher, _decode_bar, to_open_edge
from .config import BarsSettings
from .series import SOURCE_HISTORY, SOURCE_LIVE, Bar, BarSeries, data_age_seconds

logger = logging.getLogger(__name__)


def _floor_minute(epoch: int) -> int:
    """Round a unix-second epoch down to the start of its minute."""
    return epoch - (epoch % 60)


class RithmicBarFeed:
    """Consume live minute bars over NATS and keep a BarSeries warm.

    The feed is single-instrument at a time. ``on_instrument_change`` swaps
    the active contract: flush, clear, resubscribe, reseed.
    """

    def __init__(
        self,
        config: BarsSettings,
        series: BarSeries,
        repository: Any | None = None,
        fetcher_factory: Callable[[Any], Any] | None = None,
    ) -> None:
        self.config = config
        self.series = series
        self.repository = repository
        self._fetcher_factory = fetcher_factory or (lambda nc: HistoricalBarFetcher(nc))

        self._nats: Any | None = None
        self._sub: Any | None = None
        self._symbol: str | None = None
        self._exchange: str | None = None
        self._subject: str | None = None

        # High-water mark: every series bar with epoch <= this value has been
        # written to the repository as a finalized (closed) bar.
        self._persisted_through: int = 0
        self.bars_received: int = 0

    # ── connection ──────────────────────────────────────────────────────────

    async def connect(self) -> None:
        """Connect to NATS, reconnecting forever."""
        if self._nats and self._nats.is_connected:
            return

        logger.info("Connecting bar feed to NATS: %s", self.config.nats_url)
        self._nats = await nats.connect(
            self.config.nats_url,
            reconnected_cb=self._on_reconnected,
            disconnected_cb=self._on_disconnected,
            error_cb=self._on_error,
            max_reconnect_attempts=-1,  # reconnect forever
        )
        logger.info("Bar feed NATS connected: %s", self.config.nats_url)

    async def _on_reconnected(self) -> None:
        logger.info("Bar feed NATS reconnected")

    async def _on_disconnected(self) -> None:
        logger.warning("Bar feed NATS disconnected")

    async def _on_error(self, e: Exception) -> None:
        # A SlowConsumerError means the bar subscription buffer overflowed;
        # log it distinctly (subject + pending counts) even though the
        # once-per-minute bar stream makes this unlikely.
        if isinstance(e, SlowConsumerError):
            sub = getattr(e, "sub", None)
            logger.warning(
                "Bar feed NATS slow consumer — buffer overflow: subject=%s "
                "sid=%s pending_msgs=%s pending_bytes=%s",
                getattr(e, "subject", "?"),
                getattr(e, "sid", "?"),
                getattr(sub, "pending_msgs", "?"),
                getattr(sub, "pending_bytes", "?"),
            )
            return
        logger.error("Bar feed NATS error: %s", e)

    # ── subscription ────────────────────────────────────────────────────────

    async def subscribe(self, symbol: str, exchange: str) -> None:
        """Subscribe to the live-bar subject for ``symbol``/``exchange``.

        Unsubscribes any previously active subscription first.
        """
        if self._nats is None or not self._nats.is_connected:
            raise RuntimeError("Bar feed not connected to NATS")

        if self._sub is not None:
            try:
                await self._sub.unsubscribe()
            except Exception as e:  # pragma: no cover - defensive
                logger.warning("Bar feed unsubscribe failed: %s", e)
            self._sub = None

        subject = f"rithmic.bars.live.{symbol}.{exchange}"
        self._sub = await self._nats.subscribe(subject, cb=self._on_bar)
        self._symbol = symbol
        self._exchange = exchange
        self._subject = subject
        logger.info("Bar feed subscribed to %s", subject)

    async def _on_bar(self, msg: Any) -> None:
        """Handle one live minute bar: upsert, then persist closed opens."""
        decoded = _decode_bar(msg.data)
        if decoded is None:
            return
        # The one conversion point for live bars: Rithmic's closing-edge label
        # becomes the minute the bar actually covers, before anything reads it.
        bar = to_open_edge(decoded)

        # Roll guard: ignore any late cross-symbol delivery after a contract
        # swap so a stale frame can never contaminate the active series.
        if self._symbol and bar.symbol and bar.symbol != self._symbol:
            logger.debug(
                "Bar feed ignoring cross-symbol frame %s (active=%s)",
                bar.symbol,
                self._symbol,
            )
            return

        epoch = int(bar.timestamp.timestamp())
        self.series.upsert(
            Bar(
                epoch=epoch,
                open=bar.open_price,
                high=bar.high_price,
                low=bar.low_price,
                close=bar.close_price,
                volume=int(bar.volume),
                bid_volume=int(bar.bid_volume),
                ask_volume=int(bar.ask_volume),
                num_trades=int(bar.num_trades),
                source=SOURCE_LIVE,
            )
        )
        self.bars_received += 1

        # Persist-on-close: the arrival of minute ``epoch`` finalizes every
        # still-open minute strictly before it. Sequential async handler keeps
        # this race-free per subscription.
        if self.repository is not None and self.config.persist:
            await self._persist_closed(self._symbol, self._exchange, newest_epoch=epoch)

    async def _persist_closed(
        self,
        symbol: str | None,
        exchange: str | None,
        *,
        newest_epoch: int,
        source: str = "live",
    ) -> None:
        """Write finalized bars (``_persisted_through`` < epoch < newest) to DB."""
        if symbol is None or exchange is None:
            return
        closed = [
            self.series.bar_at_or_after(e)
            for e in self.series.epochs()
            if self._persisted_through < e < newest_epoch
        ]
        closed = [b for b in closed if b is not None]
        if not closed:
            return
        try:
            # upsert_many never raises: it returns rows written (>0) on success
            # and 0 on failure. Advance the high-water mark only on success so
            # failed bars stay pending and retry on the next close/flush.
            written = await self.repository.upsert_many(
                closed, instrument=symbol, exchange=exchange, source=source
            )
            if written > 0:
                self._persisted_through = max(b.epoch for b in closed)
            else:
                logger.warning(
                    "bar persist failed; will retry on next close/flush "
                    "(%s:%s, %d bars)",
                    symbol,
                    exchange,
                    len(closed),
                )
        except Exception:
            logger.exception("Bar feed persist-on-close failed for %s:%s", symbol, exchange)

    # ── persistence ─────────────────────────────────────────────────────────

    async def flush_to_db(self) -> None:
        """Persist all series bars past the high-water mark (incl. in-progress)."""
        if self.repository is None:
            return
        if self._symbol is None or self._exchange is None:
            return
        pending = [
            self.series.bar_at_or_after(e)
            for e in self.series.epochs()
            if e > self._persisted_through
        ]
        pending = [b for b in pending if b is not None]
        if not pending:
            return
        try:
            # Advance the high-water mark only when upsert_many reports rows
            # written (>0); on a 0 return the bars stay pending and retry.
            written = await self.repository.upsert_many(
                pending, instrument=self._symbol, exchange=self._exchange, source="live"
            )
            if written > 0:
                self._persisted_through = max(b.epoch for b in pending)
            else:
                logger.warning(
                    "bar persist failed; will retry on next close/flush "
                    "(%s:%s, %d bars)",
                    self._symbol,
                    self._exchange,
                    len(pending),
                )
        except Exception:
            logger.exception(
                "Bar feed flush_to_db failed for %s:%s", self._symbol, self._exchange
            )

    async def seed_from_db_and_heal(self, symbol: str, exchange: str) -> None:
        """Seed the series from the DB then heal any tail gap via history replay."""
        now = int(time.time())

        if self.repository is not None:
            try:
                bars = await self.repository.load_range(
                    instrument=symbol,
                    start_epoch=now - self.config.lookback_hours * 3600,
                    end_epoch=now,
                    # Both tapes: the series is the shared warm store, and every
                    # bar now carries its own provenance, so a consumer that
                    # needs one tape filters rather than being seeded a
                    # narrower series than the others get.
                    sources=(SOURCE_LIVE, SOURCE_HISTORY),
                )
                for bar in bars:
                    self.series.upsert(bar)
                self._persisted_through = max(
                    (b.epoch for b in bars), default=0
                )
            except Exception:
                logger.exception("Bar feed seed_from_db failed for %s:%s", symbol, exchange)

        latest = self.series.latest()
        latest_epoch = latest.epoch if latest is not None else 0
        # Epochs are opening edges, so the newest bar that can exist covers the
        # minute before this one and carries label ``floor(now) - 60``. A healthy
        # feed therefore has gap 0; a positive gap is missing tail. Subtracting the
        # minute here rather than comparing against ``floor(now)`` keeps
        # ``heal_gap_seconds`` meaning what it says: a constant 60 would make the
        # configured threshold 60 seconds tighter than the number in the config.
        gap = _floor_minute(now) - 60 - latest_epoch
        if gap <= self.config.heal_gap_seconds:
            return
        if self._nats is None or not self._nats.is_connected:
            return

        # The replay window stays in the bridge's closing-edge terms, so this is
        # not the mirror of the line above. ``latest_epoch + 60`` re-requests the
        # newest held bar and continues from there; the overlap is one bar and the
        # upsert absorbs it. Being exact here would risk dropping a minute if the
        # bridge treats its window edge as exclusive.
        start_epoch = latest_epoch + 60 if latest_epoch else now - self.config.lookback_hours * 3600
        start_utc = datetime.fromtimestamp(start_epoch, tz=timezone.utc)
        end_utc = datetime.now(timezone.utc)

        try:
            fetcher = self._fetcher_factory(self._nats)
            fetched, _status = await fetcher.fetch_minute_bars(
                symbol=symbol,
                exchange=exchange,
                start_utc=start_utc,
                end_utc=end_utc,
            )
        except Exception:
            logger.exception("Bar feed heal fetch failed for %s:%s", symbol, exchange)
            return

        for hb in fetched:
            self.series.upsert(
                Bar(
                    epoch=int(hb.timestamp.timestamp()),
                    open=hb.open_price,
                    high=hb.high_price,
                    low=hb.low_price,
                    close=hb.close_price,
                    volume=int(hb.volume),
                    bid_volume=int(hb.bid_volume),
                    ask_volume=int(hb.ask_volume),
                    num_trades=int(hb.num_trades),
                    source=SOURCE_HISTORY,
                )
            )

        # Persist healed history up to (but not including) the in-progress
        # minute; leave the current minute to flush. Reuses the high-water rule.
        # ``_persist_closed`` bounds strictly below ``newest_epoch``, and on the
        # opening-edge axis the in-progress minute is the one labelled
        # ``floor(now)``, so this bound is now exactly what the sentence above
        # says. On the closing-edge axis it excluded the just-CLOSED bar instead,
        # which the next flush then picked up.
        if self.repository is not None and self.config.persist:
            await self._persist_closed(
                symbol, exchange, newest_epoch=_floor_minute(now), source="history"
            )

    async def heal_current(self) -> None:
        """Re-seed and heal the active instrument (e.g. after a feed reconnect).

        No-op when no instrument is subscribed; otherwise reuses the seed/heal
        path for the currently active symbol/exchange.
        """
        if self._symbol is None or self._exchange is None:
            return
        await self.seed_from_db_and_heal(self._symbol, self._exchange)

    async def on_instrument_change(self, new_symbol: str, exchange: str) -> None:
        """Swap the active contract: flush, clear, resubscribe, reseed."""
        await self.flush_to_db()
        self.series.clear()
        self._persisted_through = 0
        await self.subscribe(new_symbol, exchange)
        await self.seed_from_db_and_heal(new_symbol, exchange)

    async def disconnect(self) -> None:
        """Flush, unsubscribe, and tear down the NATS connection."""
        await self.flush_to_db()
        if self._sub is not None:
            try:
                await self._sub.unsubscribe()
            except Exception as e:  # pragma: no cover - defensive
                logger.warning("Bar feed unsubscribe during disconnect failed: %s", e)
            self._sub = None
        if self._nats is not None:
            try:
                await self._nats.drain()
            except Exception as e:  # pragma: no cover - defensive
                logger.warning("Bar feed NATS drain error: %s", e)
            self._nats = None
        logger.info("Bar feed disconnected")

    # ── status ──────────────────────────────────────────────────────────────

    def get_status(self) -> dict[str, Any]:
        """Return a snapshot of feed health for monitoring."""
        latest = self.series.latest()
        latest_epoch = latest.epoch if latest is not None else None
        last_bar_age_s = (
            data_age_seconds(latest, int(time.time())) if latest is not None else None
        )
        return {
            "nats_connected": bool(self._nats is not None and self._nats.is_connected),
            "subject": self._subject,
            "series_len": len(self.series),
            "latest_epoch": latest_epoch,
            "last_bar_age_s": last_bar_age_s,
            "persisted_through": self._persisted_through,
            "bars_received": self.bars_received,
            "persist_enabled": bool(self.repository is not None and self.config.persist),
        }

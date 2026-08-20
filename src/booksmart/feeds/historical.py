"""Historical bar fetcher driven by the C# bridge's HISTORY_PLANT client.

The bridge exposes a one-shot ``history_replay`` command on
``rithmic.command``. Each invocation publishes ``HistoricalBar`` rows
to ``rithmic.history.bars.{symbol}.{exchange}`` and a final JSON status
to ``rithmic.history.status``. This module is the Python-side
request/response handshake.
"""

from __future__ import annotations

import asyncio
import json
import logging
import uuid
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from typing import Any

logger = logging.getLogger(__name__)

try:  # pragma: no cover - msgpack is required only in live/Docker
    import msgpack
except ImportError:  # pragma: no cover
    msgpack = None  # type: ignore[assignment]


# Bar kinds whose stamp is re-based onto the opening edge on the way out of this
# module. "daily" is deliberately absent: its period is a session rather than an
# interval of seconds, both of its consumers key on ``timestamp.date()``
# (backfill/orchestrator.py, core/roll_gate.py), and the containment evidence in
# docs/chart-marker-bar-axis-diagnosis-2026-08-20.md measures minute bars only.
# Shifting a daily bar would be inventing a fact rather than correcting one.
_OPEN_EDGE_BAR_KINDS = frozenset({"minute", "volume_profile"})

# MessagePack integer keys must match HistoricalBar.cs in the bridge.
_K_REQUEST_ID = 0
_K_SYMBOL = 1
_K_EXCHANGE = 2
_K_SSBOE = 3
_K_USECS = 4
_K_OPEN = 5
_K_HIGH = 6
_K_LOW = 7
_K_CLOSE = 8
_K_VOLUME = 9
_K_BID_VOLUME = 10
_K_ASK_VOLUME = 11
_K_NUM_TRADES = 12
_K_SETTLEMENT_PRICE = 13
_K_PROFILE_PRICES = 14
_K_PROFILE_BID_VOLUMES = 15
_K_PROFILE_ASK_VOLUMES = 16
_K_PROFILE_NO_AGGRESSOR_VOLUMES = 17


@dataclass(frozen=True)
class HistoricalBar:
    """One replayed bar from the Rithmic history plant."""

    request_id: str
    symbol: str
    exchange: str
    timestamp: datetime
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    volume: int
    bid_volume: int
    ask_volume: int
    num_trades: int
    settlement_price: float | None = None
    profile_prices: list[float] | None = None
    profile_bid_volumes: list[int] | None = None
    profile_ask_volumes: list[int] | None = None
    profile_no_aggressor_volumes: list[int] | None = None


def to_open_edge(bar: HistoricalBar, period_seconds: int = 60) -> HistoricalBar:
    """Re-stamp a Rithmic bar from its closing edge onto the interval it covers.

    Rithmic labels a bar with the instant it ENDS, so the frame carrying
    ``ssboe`` 12:35:00 is the record of 12:34:00-12:35:00. Every other timestamp
    in this system is an opening edge: a trade ``ts``, a live tick, a synthetic
    ``backfill_vp`` print. Storing Rithmic's label verbatim put one convention in
    ``minute_bars`` and the other everywhere else.

    This is the single conversion point. Apply it at the two places a decoded bar
    enters the system and every consumer downstream reads one axis.

    The caller passes the period because the decoder cannot know it, and because
    the shift is one INTERVAL rather than one minute.
    """
    return replace(bar, timestamp=bar.timestamp - timedelta(seconds=period_seconds))


def _decode_bar(raw: bytes) -> HistoricalBar | None:
    if msgpack is None:
        raise RuntimeError("msgpack is required to decode historical bars")
    try:
        tick = msgpack.unpackb(raw, raw=False, strict_map_key=False)
    except Exception as exc:  # pragma: no cover - guarded by tests via mocks
        logger.warning("history.bar_decode_failed: %s", exc)
        return None

    if isinstance(tick, (list, tuple)):
        def _g(key: int, default=None):
            return tick[key] if key < len(tick) else default
    else:
        def _g(key: int, default=None):
            return tick.get(key, default)

    ssboe = int(_g(_K_SSBOE, 0) or 0)
    usecs = int(_g(_K_USECS, 0) or 0)
    if ssboe <= 0:
        return None
    ts = datetime.fromtimestamp(ssboe + usecs / 1_000_000, tz=timezone.utc)
    settlement_price = _g(_K_SETTLEMENT_PRICE)
    profile_prices = _g(_K_PROFILE_PRICES)
    profile_bid_volumes = _g(_K_PROFILE_BID_VOLUMES)
    profile_ask_volumes = _g(_K_PROFILE_ASK_VOLUMES)
    profile_no_aggressor_volumes = _g(_K_PROFILE_NO_AGGRESSOR_VOLUMES)

    return HistoricalBar(
        request_id=str(_g(_K_REQUEST_ID, "")),
        symbol=str(_g(_K_SYMBOL, "")),
        exchange=str(_g(_K_EXCHANGE, "")),
        timestamp=ts,
        open_price=float(_g(_K_OPEN, 0.0) or 0.0),
        high_price=float(_g(_K_HIGH, 0.0) or 0.0),
        low_price=float(_g(_K_LOW, 0.0) or 0.0),
        close_price=float(_g(_K_CLOSE, 0.0) or 0.0),
        volume=int(_g(_K_VOLUME, 0) or 0),
        bid_volume=int(_g(_K_BID_VOLUME, 0) or 0),
        ask_volume=int(_g(_K_ASK_VOLUME, 0) or 0),
        num_trades=int(_g(_K_NUM_TRADES, 0) or 0),
        settlement_price=None if settlement_price is None else float(settlement_price),
        profile_prices=None if profile_prices is None else [float(v) for v in profile_prices],
        profile_bid_volumes=None if profile_bid_volumes is None else [int(v) for v in profile_bid_volumes],
        profile_ask_volumes=None if profile_ask_volumes is None else [int(v) for v in profile_ask_volumes],
        profile_no_aggressor_volumes=None
        if profile_no_aggressor_volumes is None
        else [int(v) for v in profile_no_aggressor_volumes],
    )


class HistoricalBarFetcher:
    """Send ``history_replay`` to the bridge and collect the replay bars.

    Designed as a one-shot helper used by the startup recovery flow. It
    is safe to instantiate per recovery cycle; long-lived bridge state
    lives on the C# side.
    """

    def __init__(self, nats_client: Any, *, bar_period_minutes: int = 1) -> None:
        if nats_client is None:
            raise ValueError("nats_client is required")
        self._nc = nats_client
        self._bar_period_minutes = bar_period_minutes

    async def fetch_minute_bars(
        self,
        *,
        symbol: str,
        exchange: str,
        start_utc: datetime,
        end_utc: datetime,
        timeout_s: float = 60.0,
        bar_kind: str = "minute",
        bar_period_seconds: int | None = None,
    ) -> tuple[list[HistoricalBar], dict[str, Any]]:
        """Fetch bars in ``[start_utc, end_utc)``.

        The window is in the bridge's own terms, which are Rithmic's closing-edge
        labels. The bars that come back are not: a minute or volume-profile bar is
        re-stamped onto the interval it covers before it is returned, so asking for
        a window starting at 12:06 yields a bar stamped 12:05. See ``to_open_edge``.

        Returns ``(bars, status)`` where ``status`` is the final JSON payload
        published by the bridge (``status`` ∈ ``{"complete", "empty", "error", "timeout"}``).
        ``timeout`` is fabricated locally if the bridge does not respond.

        Retries once if the first attempt times out with zero bars (covers the
        race where the command arrives before the bridge listener is subscribed).
        """
        if start_utc.tzinfo is None:
            start_utc = start_utc.replace(tzinfo=timezone.utc)
        if end_utc.tzinfo is None:
            end_utc = end_utc.replace(tzinfo=timezone.utc)
        if end_utc <= start_utc:
            return [], {"status": "skipped", "bar_count": 0, "error": "non_positive_window"}

        bars, status = await self._fetch_once(
            symbol=symbol,
            exchange=exchange,
            start_utc=start_utc,
            end_utc=end_utc,
            timeout_s=timeout_s,
            bar_kind=bar_kind,
            bar_period_seconds=bar_period_seconds,
        )

        if status.get("status") == "timeout" and len(bars) == 0:
            logger.info(
                "history.retry: first attempt timed out with 0 bars, retrying once"
            )
            await asyncio.sleep(2.0)
            bars, status = await self._fetch_once(
                symbol=symbol,
                exchange=exchange,
                start_utc=start_utc,
                end_utc=end_utc,
                timeout_s=timeout_s,
                bar_kind=bar_kind,
                bar_period_seconds=bar_period_seconds,
            )

        # The one conversion point for replayed bars. Below this line a
        # HistoricalBar of a minute-grained kind is stamped at the interval it
        # covers, which is the axis every other timestamp in the system uses.
        if bar_kind in _OPEN_EDGE_BAR_KINDS:
            period = bar_period_seconds or self._bar_period_minutes * 60
            bars = [to_open_edge(bar, period) for bar in bars]

        return bars, status

    async def _fetch_once(
        self,
        *,
        symbol: str,
        exchange: str,
        start_utc: datetime,
        end_utc: datetime,
        timeout_s: float,
        bar_kind: str,
        bar_period_seconds: int | None,
    ) -> tuple[list[HistoricalBar], dict[str, Any]]:
        request_id = uuid.uuid4().hex
        bars_subject = f"rithmic.history.bars.{symbol}.{exchange}"

        collected: list[HistoricalBar] = []
        status_future: asyncio.Future[dict[str, Any]] = asyncio.get_event_loop().create_future()

        async def _on_bar(msg: Any) -> None:
            bar = _decode_bar(msg.data)
            if bar is None:
                return
            if bar.request_id and bar.request_id != request_id:
                return
            collected.append(bar)

        async def _on_status(msg: Any) -> None:
            try:
                payload = json.loads(msg.data.decode())
            except Exception as exc:  # pragma: no cover - defensive
                logger.warning("history.status_decode_failed: %s", exc)
                return
            if payload.get("request_id") != request_id:
                return
            if not status_future.done():
                status_future.set_result(payload)

        bars_sub = await self._nc.subscribe(bars_subject, cb=_on_bar)
        status_sub = await self._nc.subscribe("rithmic.history.status", cb=_on_status)

        try:
            cmd = {
                "action": "history_replay",
                "request_id": request_id,
                "symbol": symbol,
                "exchange": exchange,
                "start_ssboe": int(start_utc.timestamp()),
                "finish_ssboe": int(end_utc.timestamp()),
                "bar_kind": bar_kind,
                "bar_period_minutes": self._bar_period_minutes,
                "timeout_seconds": max(10, int(timeout_s)),
            }
            if bar_period_seconds is not None:
                cmd["bar_period_seconds"] = bar_period_seconds
            await self._nc.publish("rithmic.command", json.dumps(cmd).encode())
            logger.info(
                "history.replay_requested: request_id=%s symbol=%s exchange=%s "
                "start=%s end=%s",
                request_id,
                symbol,
                exchange,
                start_utc.isoformat(),
                end_utc.isoformat(),
            )

            try:
                status = await asyncio.wait_for(status_future, timeout=timeout_s)
            except asyncio.TimeoutError:
                status = {
                    "request_id": request_id,
                    "status": "timeout",
                    "bar_count": len(collected),
                    "error": f"no status after {timeout_s:.0f}s",
                }
                logger.warning(
                    "history.replay_timeout: request_id=%s collected=%d",
                    request_id,
                    len(collected),
                )

            # Give NATS a moment to deliver any bar messages that were already
            # in flight when the status arrived.
            await asyncio.sleep(0.2)
        finally:
            for sub in (bars_sub, status_sub):
                try:
                    await sub.unsubscribe()
                except Exception:  # pragma: no cover - defensive
                    pass

        return collected, status

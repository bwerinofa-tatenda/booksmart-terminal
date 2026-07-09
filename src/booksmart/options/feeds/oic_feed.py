"""OIC/iVolatility options feed implementation."""

from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timezone
from typing import AsyncIterator
from zoneinfo import ZoneInfo

import httpx

from ..auth import OICAuth
from ..types import FeedStatus, OptionQuote, OptionsChainSnapshot, OptionType
from .base import BaseOptionsFeed

logger = logging.getLogger(__name__)

IVOL_API_URL = "https://private-authorization.ivolatility.com/options-monitor/listOptionDataRow"
ET_TZ = ZoneInfo("America/New_York")


class OICOptionsFeed(BaseOptionsFeed):
    """Options feed using OIC/iVolatility API.

    Characteristics:
    - Underlying: GLD (Gold ETF)
    - Data type: Delayed snapshots (20-min refresh)
    - Greeks: Provided (delta, gamma, IV)
    - Market hours: Equity hours 09:30-16:00 ET, weekdays only
    - Scheduling: Internal polling timer (is_streaming() returns False)
    """

    def __init__(
        self,
        email: str | None = None,
        password: str | None = None,
        user_id: str = "OIC_test",
        bearer_token: str | None = None,
        stock_id: int = 9362,
        region_id: int = 1,
        poll_interval_minutes: int = 20,
    ) -> None:
        self._static_token = (bearer_token or "").strip() or None

        if self._static_token:
            self._auth = None
        else:
            if not email or not password:
                raise ValueError("OICOptionsFeed requires email/password or bearer_token")
            self._auth = OICAuth(email=email, password=password, user_id=user_id)

        self._user_id = user_id
        self._stock_id = stock_id
        self._region_id = region_id
        self._poll_interval = poll_interval_minutes * 60

        self._connected = False
        self._subscribed_underlying: str | None = None
        self._latest_snapshot: OptionsChainSnapshot | None = None
        self._last_error: str | None = None
        self._snapshot_queue: asyncio.Queue[OptionsChainSnapshot] = asyncio.Queue()
        self._poll_task: asyncio.Task | None = None

    async def connect(self) -> None:
        """Validate credentials by attempting to get a token."""
        try:
            await self._get_token()
            self._connected = True
            self._last_error = None
            logger.info("OICOptionsFeed connected")
        except Exception as e:
            self._last_error = str(e)
            raise

    async def disconnect(self) -> None:
        """Stop polling and release resources."""
        if self._poll_task and not self._poll_task.done():
            self._poll_task.cancel()
            try:
                await self._poll_task
            except asyncio.CancelledError:
                pass
        self._poll_task = None
        self._connected = False
        self._subscribed_underlying = None
        logger.info("OICOptionsFeed disconnected")

    async def fetch_chain(self, underlying: str) -> OptionsChainSnapshot | None:
        """Fetch options chain from iVolatility API."""
        try:
            token = await self._get_token()
            raw_data = await self._fetch_raw(token)
            if not raw_data:
                return None

            snapshot = self._parse_chain(underlying, raw_data)
            self._latest_snapshot = snapshot
            self._last_error = None
            return snapshot

        except Exception as e:
            self._last_error = str(e)
            logger.exception("OICOptionsFeed fetch_chain failed")
            return None

    async def subscribe_chain(self, underlying: str) -> None:
        """Start internal polling timer for the underlying."""
        self._subscribed_underlying = underlying

        if self._poll_task and not self._poll_task.done():
            self._poll_task.cancel()
            try:
                await self._poll_task
            except asyncio.CancelledError:
                pass

        self._poll_task = asyncio.create_task(self._poll_loop(underlying))
        logger.info(
            "OICOptionsFeed subscribed to %s (polling every %d min)",
            underlying,
            self._poll_interval // 60,
        )

    async def _poll_loop(self, underlying: str) -> None:
        """Internal polling loop that fetches data at regular intervals."""
        while True:
            if self.is_market_open():
                snapshot = await self.fetch_chain(underlying)
                if snapshot:
                    await self._snapshot_queue.put(snapshot)
            else:
                logger.debug("OICOptionsFeed: market closed, skipping poll")

            await asyncio.sleep(self._poll_interval)

    async def stream(self) -> AsyncIterator[OptionsChainSnapshot]:
        """Yield snapshots from the polling queue."""
        while True:
            snapshot = await self._snapshot_queue.get()
            yield snapshot

    def provides_greeks(self) -> bool:
        """OIC provides delta, gamma, IV directly."""
        return True

    def is_streaming(self) -> bool:
        """OIC uses polling, not streaming."""
        return False

    def is_market_open(self) -> bool:
        """Check if equity market is open (09:30-16:00 ET, weekdays)."""
        now_et = datetime.now(ET_TZ)

        if now_et.weekday() >= 5:
            return False

        market_open = now_et.replace(hour=9, minute=30, second=0, microsecond=0)
        market_close = now_et.replace(hour=16, minute=0, second=0, microsecond=0)

        return market_open <= now_et <= market_close

    def get_status(self) -> FeedStatus:
        """Return current feed status."""
        return FeedStatus(
            connected=self._connected,
            streaming=False,
            market_open=self.is_market_open(),
            last_update=self._latest_snapshot.timestamp if self._latest_snapshot else None,
            provider="oic",
            error=self._last_error,
        )

    async def _get_token(self) -> str:
        """Get a valid bearer token."""
        if self._static_token:
            return self._static_token
        if not self._auth:
            raise RuntimeError("OICOptionsFeed auth not configured")
        return await self._auth.get_token()

    async def _fetch_raw(self, token: str) -> list[dict]:
        """Fetch raw options data from iVolatility API."""
        headers = {"Authorization": f"Bearer {token}"}
        params = {
            "stockId": self._stock_id,
            "regionId": self._region_id,
            "center": 0,
            "rtMode": "RT",
            "userId": self._user_id,
            "columns": "strike,bid,ask,volume,delta,gamma,openinterest_eod,volume_eod,expirationdate,forwardprice,days,iv",
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.get(IVOL_API_URL, headers=headers, params=params)
            if resp.status_code == 200:
                data = resp.json()
                return data if isinstance(data, list) else data.get("data", [])
            else:
                logger.error("iVol API error: %d", resp.status_code)
                return []

    def _parse_chain(self, underlying: str, raw_data: list[dict]) -> OptionsChainSnapshot:
        """Parse raw iVolatility data into OptionsChainSnapshot."""
        quotes: list[OptionQuote] = []
        spot_price = 0.0
        now = datetime.now(timezone.utc)

        for row in raw_data:
            try:
                strike = float(row.get("strike", 0))
                delta = float(row.get("delta", 0))
                gamma = float(row.get("gamma", 0))
                bid = float(row.get("bid", 0))
                ask = float(row.get("ask", 0))
                volume = int(row.get("volume", 0) or row.get("volume_eod", 0))
                oi = int(row.get("openinterest_eod", 0))
                iv = float(row.get("iv", 0))
                forward = float(row.get("forwardprice", 0))

                exp_str = row.get("expirationdate", "")
                if exp_str:
                    expiration = datetime.strptime(exp_str[:10], "%Y-%m-%d").replace(
                        tzinfo=timezone.utc
                    )
                else:
                    continue

                if forward > 0:
                    spot_price = forward

                option_type = OptionType.CALL if delta > 0 else OptionType.PUT

                quote = OptionQuote(
                    symbol=f"{underlying}{expiration.strftime('%y%m%d')}{'C' if delta > 0 else 'P'}{int(strike)}",
                    underlying=underlying,
                    strike=strike,
                    expiration=expiration,
                    option_type=option_type,
                    bid=bid,
                    ask=ask,
                    volume=volume,
                    open_interest=oi,
                    timestamp=now,
                    delta=delta,
                    gamma=gamma,
                    iv=iv,
                )
                quotes.append(quote)

            except (ValueError, TypeError) as e:
                logger.debug("Skipping invalid row: %s", e)
                continue

        return OptionsChainSnapshot(
            underlying=underlying,
            spot_price=spot_price,
            quotes=quotes,
            timestamp=now,
            provider="oic",
        )

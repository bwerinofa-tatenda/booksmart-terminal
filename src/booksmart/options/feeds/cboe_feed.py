"""CBOE index-options feed (ES/NQ options analytics source — WP7b, §5.7).

A non-streaming REST snapshot adapter over the CBOE delayed-quotes JSON payload
(``…/delayed_quotes/options/{ticker}.json``: an interleaved call/put
``data.options`` list carrying per-leg bid/ask/last/volume/OI/IV/delta/gamma +
``data.current_price`` underlying level + a ``timestamp``; ~15-min delay). It
feeds the **OptionsEngine analytics path only** — GEX / walls / zero-gamma /
hedging. It NEVER reaches the UOA detector: ES/NQ UOA comes from CME
options-on-futures trade prints via the Rithmic tap (§5.7), so this feed is
never handed a ``uoa_adapter`` and infers no trades from snapshot deltas.

Endpoint-agnostic: the base URL + optional auth header are config
(``CBOE_BASE_URL`` / ``CBOE_API_KEY``). The free CBOE endpoint's ToS bars
automated use (R6 / OD-5) — running it is an explicit operator acceptance and
NO live endpoint value is baked in here.

Reference implementation: gflows (github.com/aaguiar10/gflows, MIT) — the
operator-designated CBOE project. Ported verbatim: the option-symbol strike /
expiry regexes (``\\d[A-Z](\\d+)\\d\\d\\d`` / ``(\\d{6})[CP]``), the interleaved
call/put ``data.options`` parsing, the payload-timestamp − 15 min convention,
and the DTE ≤ 1 volume-over-OI 0DTE rule (matched downstream by the engine's
``DTE_VOLUME_PREFERRED_MAX``).

Basis translation (in-adapter, additive — everything downstream runs in futures
points): F0 = ATM put-call parity (K + C_mid − P_mid) on the nearest 0/1-DTE
expiry at the payload timestamp; basis = own-futures price at that timestamp −
F0; median over the last 5 fetches, clamped to ±3× the carry-formula estimate
(index × (SOFR − div) × t); every strike += basis. ``spot_source="live"`` only
when BOTH legs are fresh (a valid ATM call+put AND a fresh own-futures price);
otherwise ``"stale"`` and the engine skips the cycle (the existing safe no-op).
"""

from __future__ import annotations

import asyncio
import logging
import re
import statistics
from collections import deque
from datetime import datetime, time, timedelta, timezone
from typing import AsyncIterator, Callable
from zoneinfo import ZoneInfo

import httpx

from ...products.base import CboeIndexOptionsSpec
from ..types import FeedStatus, OptionQuote, OptionsChainSnapshot, OptionType
from .base import BaseOptionsFeed
from .config import get_third_friday

logger = logging.getLogger(__name__)

ET_TZ = ZoneInfo("America/New_York")

# gflows (MIT) option-symbol regexes — verbatim.
_STRIKE_RE = re.compile(r"\d[A-Z](\d+)\d\d\d")
_EXPIRY_RE = re.compile(r"(\d{6})([CP])")

# The vendor timestamp is ~15 min delayed by convention (gflows).
_PAYLOAD_DELAY = timedelta(minutes=15)

# NDX regular-trading-hours window (rth_only spec). Index options: 09:30–16:15 ET.
_RTH_OPEN = time(9, 30)
_RTH_CLOSE = time(16, 15)
# The polling window widens RTH by ±15 min (plan WP7b: "NQ polls gated to RTH±15min").
_POLL_OPEN = time(9, 15)
_POLL_CLOSE = time(16, 30)

# ── Carry-formula clamp bounds (SAFETY only — not product calibration) ──────────
# The basis clamp is ±3× a carry estimate (index × (SOFR − div) × t) so a bad
# parity leg can never inject a wild basis (R8). These are conservative
# front-quarterly inputs, NOT calibration §9 values — flagged for operator
# ratification. Overridable per-construction.
_DEFAULT_SOFR = 0.043
_DEFAULT_DIV_YIELD = 0.013
_DEFAULT_CARRY_HORIZON_DAYS = 90  # front-quarterly futures horizon for the clamp


class CboeOptionsFeed(BaseOptionsFeed):
    """Non-streaming CBOE index-options analytics feed (see module docstring)."""

    def __init__(
        self,
        *,
        spec: CboeIndexOptionsSpec,
        base_url: str = "",
        api_key: str = "",
        poll_interval_minutes: int = 10,
        spot_stale_seconds: float = 300.0,
        futures_price_source: Callable[[], tuple[float, datetime] | None] | None = None,
        sofr: float = _DEFAULT_SOFR,
        div_yield: float = _DEFAULT_DIV_YIELD,
        carry_horizon_days: int = _DEFAULT_CARRY_HORIZON_DAYS,
        http_timeout: float = 30.0,
        now_fn: Callable[[], datetime] | None = None,
    ) -> None:
        self._spec = spec
        # Endpoint is config-owned + optional; empty base URL = no live endpoint
        # bound (OD-5). fetch_chain degrades to None rather than guessing a host.
        self._base_url = (base_url or "").rstrip("/")
        self._api_key = api_key or ""
        self._poll_interval = poll_interval_minutes * 60
        self._spot_stale_seconds = float(spot_stale_seconds)
        self._futures_price_source = futures_price_source
        self._sofr = sofr
        self._div_yield = div_yield
        self._carry_horizon_days = carry_horizon_days
        self._http_timeout = http_timeout
        self._now_fn = now_fn or (lambda: datetime.now(timezone.utc))

        self._connected = False
        self._subscribed_underlying: str | None = None
        self._latest_snapshot: OptionsChainSnapshot | None = None
        self._last_error: str | None = None
        # Rolling window of the last 5 raw basis estimates (median smooths the
        # 15-min-delay skew between the parity leg and the live futures price).
        self._basis_window: deque[float] = deque(maxlen=5)

    # ── Feed lifecycle ──────────────────────────────────────────────────────

    def set_futures_price_source(
        self, source: Callable[[], tuple[float, datetime] | None] | None
    ) -> None:
        """Inject the own-futures price source used for basis translation.

        The callable returns ``(mid, timestamp)`` of the latest futures BBO mid,
        or ``None`` when no fresh price exists. A missing/stale futures leg makes
        the snapshot ``spot_source="stale"`` → the engine skips (safe no-op).
        """
        self._futures_price_source = source

    async def connect(self) -> None:
        self._connected = True
        self._last_error = None
        if not self._base_url:
            logger.warning(
                "CboeOptionsFeed connected with no CBOE_BASE_URL — fetch_chain "
                "will degrade to no data until an endpoint is configured (OD-5)."
            )
        logger.info(
            "CboeOptionsFeed connected: ticker=%s rth_only=%s",
            self._spec.underlying_symbol,
            self._spec.rth_only,
        )

    async def disconnect(self) -> None:
        self._connected = False
        self._subscribed_underlying = None
        logger.info("CboeOptionsFeed disconnected")

    async def subscribe_chain(self, underlying: str) -> None:
        """No-op for the non-streaming CBOE feed — main.py schedules ``options.run``."""
        self._subscribed_underlying = underlying

    async def stream(self) -> AsyncIterator[OptionsChainSnapshot]:
        """CBOE is polled via the scheduler (``fetch_chain``); nothing streams here."""
        return
        yield  # pragma: no cover - makes this an async generator

    def provides_greeks(self) -> bool:
        """CBOE passes vendor greeks through (Black-76 recompute bypassed)."""
        return True

    def is_streaming(self) -> bool:
        return False

    @property
    def rth_only(self) -> bool:
        return self._spec.rth_only

    def is_market_open(self, now: datetime | None = None) -> bool:
        """Market-hours gate from the spec.

        ``rth_only`` (NDX→NQ): 09:30–16:15 ET, weekdays. Otherwise (SPX→ES): the
        near-24×5 GTH complex — open on any weekday (weekends closed).
        """
        now_et = (now or self._now_fn()).astimezone(ET_TZ)
        if now_et.weekday() >= 5:
            return False
        if self._spec.rth_only:
            return _RTH_OPEN <= now_et.time() <= _RTH_CLOSE
        return True

    def is_poll_window_open(self, now: datetime | None = None) -> bool:
        """Whether the scheduler should poll now (RTH ±15 min for ``rth_only``)."""
        now_et = (now or self._now_fn()).astimezone(ET_TZ)
        if now_et.weekday() >= 5:
            return False
        if self._spec.rth_only:
            return _POLL_OPEN <= now_et.time() <= _POLL_CLOSE
        return True

    def get_status(self) -> FeedStatus:
        return FeedStatus(
            connected=self._connected,
            streaming=False,
            market_open=self.is_market_open(),
            last_update=self._latest_snapshot.timestamp if self._latest_snapshot else None,
            provider="cboe",
            error=self._last_error,
        )

    async def fetch_chain(self, underlying: str) -> OptionsChainSnapshot | None:
        """GET the delayed-quotes payload, parse, filter, basis-translate."""
        try:
            payload = await self._fetch_payload()
            if payload is None:
                return None
            # Off the loop: the parse is pure CPU sized by the payload, and it
            # yields nowhere, so on the loop it is a hard stall for its whole
            # duration. Measured 2026-08-14 with the production ES spec: 10 to
            # 14 us per leg, and the loop gap equalled the parse duration to
            # within 0.2 ms at every size tested (155 ms at 10,800 legs, 557 ms
            # at 54,000). Safe as a thread only while fetch_chain is
            # single-flight per feed instance, which OptionsEngine.run
            # guarantees by awaiting each poll: `_resolve_basis` appends to
            # `self._basis_window` (:422+) and that deque is not synchronised.
            snapshot = await asyncio.to_thread(self._snapshot_from_payload, payload)
            self._latest_snapshot = snapshot
            self._last_error = None
            return snapshot
        except Exception as exc:  # noqa: BLE001 - degrade, never crash the pipeline
            self._last_error = str(exc)
            logger.exception("CboeOptionsFeed fetch_chain failed")
            return None

    async def _fetch_payload(self) -> dict | None:
        """GET ``{base_url}/{endpoint_path}`` (optional bearer). None if no endpoint."""
        if not self._base_url:
            return None
        url = f"{self._base_url}/{self._spec.endpoint_path.lstrip('/')}"
        headers = {"Authorization": f"Bearer {self._api_key}"} if self._api_key else {}
        # CBOE moved the endpoint behind a 307 on 2026-09-24 (D600).
        async with httpx.AsyncClient(
            timeout=self._http_timeout, follow_redirects=True
        ) as client:
            resp = await client.get(url, headers=headers)
            if resp.status_code == 200:
                return resp.json()
            logger.warning("CBOE endpoint returned HTTP %d for %s", resp.status_code, url)
            return None

    # ── Pure parse (unit-tested directly on a recorded payload) ─────────────

    def _snapshot_from_payload(self, payload: dict) -> OptionsChainSnapshot:
        """Build an ``OptionsChainSnapshot`` from a CBOE delayed-quotes payload.

        Pure + deterministic (no I/O): parse → filter → basis-translate. The
        payload timestamp (− 15 min) stamps the snapshot; ``current_price`` is the
        raw index level used for the strike band + basis reference.
        """
        data = payload.get("data") or {}
        current_price = float(data.get("current_price") or 0.0)
        ts = self._payload_timestamp(payload)
        today = ts.astimezone(ET_TZ).date()

        legs = self._parse_legs(data.get("options") or [], ts)

        # F0 = ATM put-call parity on the nearest 0/1-DTE expiry (fall back to the
        # nearest expiry overall so a chain without a ≤1-DTE expiry still prices).
        f0, parity_reason = self._compute_f0(legs, current_price, today)
        futures = self._futures_price_source() if self._futures_price_source else None
        basis, spot_source, spot_price = self._resolve_basis(
            f0, parity_reason, futures, current_price, today
        )

        band = current_price * self._spec.strike_band_pct
        low, high = current_price - band, current_price + band
        quotes: list[OptionQuote] = []
        for leg in legs:
            dte = (leg["expiry_date"] - today).days
            if dte < 0 or dte > self._spec.max_days_to_expiry:
                continue
            if leg["strike"] < low or leg["strike"] > high:
                continue
            if leg["bid"] <= 0:  # drop zero-bid wings
                continue
            quotes.append(
                OptionQuote(
                    symbol=leg["symbol"],
                    underlying=self._spec.underlying_symbol,
                    strike=leg["strike"] + basis,  # additive translation → futures points
                    expiration=leg["expiry_dt"],
                    option_type=leg["option_type"],
                    bid=leg["bid"],
                    ask=leg["ask"],
                    volume=leg["volume"],
                    open_interest=leg["open_interest"],
                    timestamp=ts,
                    last=leg["last"],
                    delta=leg["delta"],
                    gamma=leg["gamma"],
                    iv=leg["iv"],
                    is_weekly=self._is_weekly(leg["expiry_date"]),
                )
            )

        return OptionsChainSnapshot(
            underlying=self._spec.underlying_symbol,
            spot_price=spot_price,
            quotes=quotes,
            timestamp=ts,
            provider="cboe",
            spot_source=spot_source,
        )

    def _payload_timestamp(self, payload: dict) -> datetime:
        raw = payload.get("timestamp")
        if isinstance(raw, str) and raw:
            try:
                parsed = datetime.fromisoformat(raw.replace("Z", "+00:00"))
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=ET_TZ)
                return parsed.astimezone(timezone.utc) - _PAYLOAD_DELAY
            except ValueError:
                pass
        return self._now_fn() - _PAYLOAD_DELAY

    def _parse_legs(self, options: list, ts: datetime) -> list[dict]:
        """Parse the interleaved call/put ``data.options`` list into leg dicts."""
        legs: list[dict] = []
        for entry in options:
            symbol = (entry.get("option") or entry.get("symbol") or "").strip()
            expiry_date, option_type = self._parse_expiry_type(symbol)
            strike = self._parse_strike(symbol)
            if expiry_date is None or option_type is None or strike is None:
                continue
            legs.append(
                {
                    "symbol": symbol,
                    "strike": strike,
                    "expiry_date": expiry_date,
                    "expiry_dt": datetime(
                        expiry_date.year,
                        expiry_date.month,
                        expiry_date.day,
                        tzinfo=timezone.utc,
                    ),
                    "option_type": option_type,
                    "bid": float(entry.get("bid") or 0.0),
                    "ask": float(entry.get("ask") or 0.0),
                    "last": _opt_float(entry.get("last_trade_price", entry.get("last"))),
                    "volume": int(entry.get("volume") or 0),
                    "open_interest": int(entry.get("open_interest") or 0),
                    "iv": _opt_float(entry.get("iv")),
                    "delta": _opt_float(entry.get("delta")),
                    "gamma": _opt_float(entry.get("gamma")),
                }
            )
        return legs

    @staticmethod
    def _parse_expiry_type(symbol: str):
        m = _EXPIRY_RE.search(symbol)
        if not m:
            return None, None
        try:
            expiry_date = datetime.strptime(m.group(1), "%y%m%d").date()
        except ValueError:
            return None, None
        option_type = OptionType.CALL if m.group(2) == "C" else OptionType.PUT
        return expiry_date, option_type

    @staticmethod
    def _parse_strike(symbol: str) -> float | None:
        m = _STRIKE_RE.search(symbol)
        if not m:
            return None
        try:
            return float(int(m.group(1)))
        except ValueError:
            return None

    @staticmethod
    def _is_weekly(expiry_date) -> bool:
        """True when the expiry is not the 3rd-Friday AM monthly."""
        return expiry_date != get_third_friday(expiry_date.year, expiry_date.month)

    # ── Basis translation ───────────────────────────────────────────────────

    def _compute_f0(
        self, legs: list[dict], current_price: float, today
    ) -> tuple[float | None, str | None]:
        """ATM put-call-parity forward on the nearest 0/1-DTE expiry.

        Returns ``(f0, None)``, or ``(None, reason)`` naming the exit taken:
        ``no_current_price``, ``no_legs``, ``no_quotable_legs`` (every leg is
        one-sided or expired) or ``no_two_sided_atm`` (fresh legs, but no strike
        carries both a call and a put).
        """
        if current_price <= 0:
            return None, "no_current_price"
        if not legs:
            return None, "no_legs"
        # Group by (expiry_date, strike) → {CALL, PUT}, keeping fresh legs only.
        by_expiry: dict = {}
        for leg in legs:
            if leg["bid"] <= 0 or leg["ask"] <= 0:
                continue
            dte = (leg["expiry_date"] - today).days
            if dte < 0:
                continue
            by_expiry.setdefault(dte, {}).setdefault(leg["strike"], {})[
                leg["option_type"]
            ] = leg
        if not by_expiry:
            return None, "no_quotable_legs"
        # Prefer the nearest 0/1-DTE expiry; else the nearest expiry overall.
        dtes = sorted(by_expiry)
        near = [d for d in dtes if d <= 1] or dtes
        target_dte = near[0]
        strikes = by_expiry[target_dte]
        # ATM strike = the strike (with both legs) closest to the index level.
        atm = None
        for strike, pair in strikes.items():
            if OptionType.CALL in pair and OptionType.PUT in pair:
                if atm is None or abs(strike - current_price) < abs(atm - current_price):
                    atm = strike
        if atm is None:
            return None, "no_two_sided_atm"
        call = strikes[atm][OptionType.CALL]
        put = strikes[atm][OptionType.PUT]
        call_mid = (call["bid"] + call["ask"]) / 2
        put_mid = (put["bid"] + put["ask"]) / 2
        return atm + call_mid - put_mid, None

    def _resolve_basis(self, f0, parity_reason, futures, current_price, today):
        """Resolve (basis, spot_source, spot_price).

        Both legs must be fresh — a valid ATM parity (``f0``) AND a fresh
        own-futures price — for ``spot_source="live"``; otherwise the snapshot is
        ``"stale"`` (basis 0, engine skips) and the basis window is left untouched.

        The stale case logs WHICH leg failed. ``spot_source`` stays the three-value
        vocabulary the engine, the store and the UI share, so the reason rides the
        log rather than widening that type.
        """
        futures_fresh = self._futures_is_fresh(futures)
        if f0 is None or not futures_fresh:
            # The parity reason wins when both legs fail; futures_fresh is carried
            # so the other leg stays visible in the same line.
            logger.warning(
                "options.basis_stale: reason=%s futures_fresh=%s underlying=%s",
                parity_reason or "futures_stale",
                futures_fresh,
                self._spec.underlying_symbol,
            )
            return 0.0, "stale", 0.0
        futures_mid, _ = futures
        raw_basis = futures_mid - f0
        self._basis_window.append(raw_basis)
        basis = statistics.median(self._basis_window)
        # Clamp to ±3× the carry-formula estimate so a bad leg can't inject drift.
        clamp = 3.0 * abs(self._carry_estimate(current_price))
        if clamp > 0:
            basis = max(-clamp, min(clamp, basis))
        return basis, "live", futures_mid

    def _futures_is_fresh(self, futures) -> bool:
        if not futures:
            return False
        _, ts = futures
        age = (self._now_fn() - ts).total_seconds()
        return age <= self._spot_stale_seconds

    def _carry_estimate(self, current_price: float) -> float:
        """Front-quarterly carry = index × (SOFR − div) × t (safety-clamp input)."""
        t = self._carry_horizon_days / 365.0
        return current_price * (self._sofr - self._div_yield) * t


def _opt_float(value) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None

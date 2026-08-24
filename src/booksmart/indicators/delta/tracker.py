"""Multi-timeframe delta tracker.

Maintains 6 rolling windows (5m, 10m, 15m, 30m, 1h, 4h) of buy/sell volume,
computing delta, imbalance, delta rate, and returns.
"""

from __future__ import annotations

import logging
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any

from ...core import runtime_flags
from ...core.event_bus import EventBus
from ...core.types import (
    DeltaUpdate,
    Side,
    TradeEvent,
    classify_horizon,
)
from .price_regime import classify_price_regime
from .vol_regime import classify_vol_regime

logger = logging.getLogger(__name__)


@dataclass
class _SecondBucket:
    """Aggregates trades within a single second."""

    timestamp: datetime | None = None
    buy_volume: int = 0
    sell_volume: int = 0
    trade_count: int = 0
    flushed: bool = False

    @property
    def delta(self) -> int:
        return self.buy_volume - self.sell_volume


# A silence longer than this is a hole in the tape, not a quiet stretch, and is
# subtracted from ``window_fill_pct``. The fraction is 300s on the 4h window;
# the floor keeps short windows from reading ordinary quiet spacing as a hole.
# Measured over 14 days of ``delta_metrics``, the 1st-percentile 5m window holds
# 31 (ES) / 35 (GC) / 150 (NQ) trades — under 10s apart — so one print a minute
# still counts as continuous tape at every window length.
_GAP_FLOOR_SECONDS = 60.0
_GAP_WINDOW_FRACTION = 1 / 48


@dataclass
class _TimeframeState:
    """Rolling window state for one timeframe."""

    name: str
    window_seconds: int
    buckets: deque = field(default_factory=deque)

    def trimmed_buckets(self) -> list[_SecondBucket]:
        if not self.buckets:
            return []
        now = self.buckets[-1].timestamp
        if now is None:
            return []
        cutoff = now - timedelta(seconds=self.window_seconds)
        return [
            b for b in self.buckets
            if b.timestamp is not None and b.timestamp >= cutoff
        ]

    def trimmed_stats(self, now_epoch: int | None = None) -> dict:
        """Compute delta stats only from buckets within the actual wall-clock window.

        This fixes the identical-timeframe bug: when trades are sparse, all
        deques contain the same bucket objects. By filtering to only buckets
        whose timestamps fall within the last `window_seconds`, each
        timeframe correctly reflects its own time horizon.

        ``window_fill_pct`` is time-COVERAGE: the fraction of the window that is
        actually backed by tape. The window is anchored on ``now_epoch`` (the
        wall clock), not on the newest bucket, and every hole longer than
        ``_gap_threshold`` is subtracted — leading, interior and trailing alike.
        A quiet but connected window still reads 1.0; a window that is mostly
        hole reads near 0.0 wherever the surviving buckets sit. Distinct from
        ``trade_count`` (density).

        ``now_epoch`` defaults to the newest bucket's timestamp, which by
        construction cannot see a trailing hole. Production always passes the
        wall clock.
        """
        buckets = self.trimmed_buckets()
        if not buckets:
            return {"delta": 0, "buy_volume": 0, "sell_volume": 0, "trade_count": 0,
                    "bucket_count": 0, "elapsed_seconds": 0.0, "window_fill_pct": 0.0}
        now = buckets[-1].timestamp
        if now is None:
            return {"delta": 0, "buy_volume": 0, "sell_volume": 0, "trade_count": 0,
                    "bucket_count": 0, "elapsed_seconds": 0.0, "window_fill_pct": 0.0}
        buy = sell = trades = count = 0
        first_ts = None
        for b in buckets:
            buy += b.buy_volume
            sell += b.sell_volume
            trades += b.trade_count
            count += 1
            if first_ts is None:
                first_ts = b.timestamp
        elapsed = (now - first_ts).total_seconds() if first_ts else 0.0
        fill = self._coverage_pct(buckets, now, now_epoch)
        return {
            "delta": buy - sell,
            "buy_volume": buy,
            "sell_volume": sell,
            "trade_count": trades,
            "bucket_count": count,
            "elapsed_seconds": round(elapsed, 1),
            "window_fill_pct": fill,
        }

    def _gap_threshold(self) -> float:
        return max(_GAP_FLOOR_SECONDS, self.window_seconds * _GAP_WINDOW_FRACTION)

    def _coverage_pct(
        self,
        buckets: list[_SecondBucket],
        newest: datetime,
        now_epoch: int | None,
    ) -> float:
        """Fraction of ``[now - window, now]`` that tape actually covers.

        Walks the bucket timestamps between the two window edges — the edges
        included, so a leading or trailing hole counts the same as an interior
        one — and subtracts every step longer than ``_gap_threshold``.
        """
        if not self.window_seconds:
            return 0.0
        # Built in the buckets' own frame: production stamps them tz-aware UTC,
        # but a naive fixture must not raise on the subtraction below.
        right_edge = (
            datetime.fromtimestamp(now_epoch, tz=newest.tzinfo)
            if now_epoch is not None
            else newest
        )
        left_edge = right_edge - timedelta(seconds=self.window_seconds)
        marks = [left_edge]
        marks += [
            b.timestamp for b in buckets
            if b.timestamp is not None and left_edge <= b.timestamp <= right_edge
        ]
        marks.append(right_edge)
        threshold = self._gap_threshold()
        holes = 0.0
        # strict=False: pairwise walk, so the shifted list is one shorter.
        for prev, nxt in zip(marks, marks[1:], strict=False):
            step = (nxt - prev).total_seconds()
            if step > threshold:
                holes += step
        covered = max(0.0, self.window_seconds - holes)
        return covered / self.window_seconds


TIMEFRAMES = {
    "5m": 300,
    "10m": 600,
    "15m": 900,
    "30m": 1800,
    "1h": 3600,
    "4h": 14400,
    "8h": 28800,
}

# Long displacement windows classified for the PRICE regime axis ONLY (Decision 13).
# These are RETURNS-ONLY and context-path-only: they carry no cumulative delta (the
# per-trade aggressor sign is unrecoverable from bars ⇒ restart-fragile), hold no
# ``_TimeframeState`` / deque, and are deliberately NOT added to ``TIMEFRAMES``. They
# are computed solely in the ``get_state`` context path (gated by the flag), so
# ``_emit_delta_update`` / ``DeltaUpdate`` / the delta DB metrics stay byte-identical.
RETURNS_ONLY_TIMEFRAMES = {
    "12h": 43200,
    "24h": 86400,
}


def _firmness(delta: int, returns_points: float | None) -> float | None:
    """Lots per point of displacement over one window (DLT.3).

    Delta only means something against what it bought. The reward check reduces
    the pair to which side of a floor it landed on; this is that same pair as a
    continuous quantity, so the 800 lots that move gold four points in Asia stop
    reading like the 800 that move it one point into a New York wall.

    Unsigned: direction is already carried twice over, by ``delta`` itself and by
    the reward check's DIVERGENT verdict, and delta spent moving price the wrong
    way is exactly as firm as delta spent moving it the right way.

    None, never a large number, when there is no displacement to divide by. That
    covers a window with no bar coverage and one that is exactly flat, which is
    the same pair ``_format_reward_check`` refuses to conflate.

    A function rather than an expression because it has two call sites: the row
    build here and the in-flight bucket merge in ``get_state``. It is derived
    from ``delta``, so it goes stale the moment that merge moves it, which is
    why ``imbalance`` is recomputed there too.
    """
    if not returns_points:
        return None
    return round(abs(delta) / abs(returns_points), 2)


class DeltaTracker:
    """Multi-timeframe delta engine: 5m/10m/15m/30m/1h/4h/8h.

    Each trade updates the current 1-second bucket. Delta metrics and
    returns are computed by summing over the window of buckets. Emits
    DeltaUpdate events every second and stores 1-minute aggregated
    metrics to DB.
    """

    def __init__(
        self,
        event_bus: EventBus,
        returns_provider: Any = None,
        *,
        price_regime_enabled: bool = False,
        range_provider: Any = None,
        vol_regime_enabled: bool = False,
    ) -> None:
        self.event_bus = event_bus
        # Duck-typed: .get_returns(window_seconds) -> dict|None with keys
        # returns_points/returns_pct. When absent or unavailable, returns surface
        # as None (not 0.0) so consumers can distinguish "no data" from "flat".
        self._returns_provider = returns_provider
        # PRICE-REGIME axis (Decision 9/12/13). When True, the ``get_state`` context
        # path tags every standard timeframe (5m–8h) with a ``price_regime`` label
        # and appends 12h/24h returns-only rows. Dark by default ⇒ ``get_state`` /
        # ``DeltaUpdate`` / the DB metrics path are byte-identical to pre-sprint.
        self._price_regime_enabled = price_regime_enabled
        # RANGE axis. When True, the ``get_state`` context path tags every window
        # with ``range_points``/``vol_regime``. Dark by default ⇒ emit/DB paths
        # byte-identical.
        self._range_provider = range_provider
        self._vol_regime_enabled = vol_regime_enabled

        # Timeframe states
        self._states: dict[str, _TimeframeState] = {}
        for name, seconds in TIMEFRAMES.items():
            self._states[name] = _TimeframeState(
                name=name,
                window_seconds=seconds,
                buckets=deque(maxlen=seconds),
            )

        # Current second bucket
        self._current_bucket = _SecondBucket()
        self._current_second: int = 0

        # Session CVD: net signed volume for the current 4-session window
        # (ASIA / SYDNEY / LONDON / NEW_YORK). Reset on each session boundary via
        # reset_session_cvd(), and on a full reset() / reset_session().
        self._session_cvd: int = 0
        self._session_buy_volume: int = 0
        self._session_sell_volume: int = 0
        # Full-trading-session CVD (frontend v2 §4.3 ``full_session_cvd``): a
        # running signed total that SURVIVES the 4 killzone boundaries and resets
        # ONCE per trading day at the SYDNEY session open (CME daily boundary),
        # driven from main.py's session_monitor via reset_full_session_cvd(). It
        # is deliberately NOT touched by reset_session_cvd() (killzone boundary)
        # or reset_session() (intraday clear); a contract roll (reset()) clears it.
        self._full_session_cvd: int = 0
        self._last_price: float | None = None
        self._instrument: str | None = None

    def reset(self, new_instrument: str | None = None) -> None:
        """Reset state on contract roll (or manual flush).

        Clears all timeframe bucket windows, the current in-flight bucket,
        and session-cvd accumulators. The new contract starts with empty
        deques — first trade after reset re-seeds ``_instrument`` to the
        new symbol automatically (legacy behavior preserved).
        """
        for state in self._states.values():
            state.buckets.clear()
        self._current_bucket = _SecondBucket()
        self._current_second = 0
        self._session_cvd = 0
        self._session_buy_volume = 0
        self._session_sell_volume = 0
        # A contract roll is a genuinely new instrument — the full-trading-session
        # accumulator must not carry across contracts.
        self._full_session_cvd = 0
        self._last_price = None
        self._instrument = new_instrument
        logger.info("DeltaTracker reset: instrument=%s", new_instrument)

    async def on_trade(self, trade: TradeEvent) -> None:
        """Process a trade and update all timeframe windows."""
        now = trade.exchange_timestamp
        second = int(now.timestamp())

        # Roll to new second if needed
        if second != self._current_second:
            await self._flush_second()
            self._current_second = second
            self._current_bucket = _SecondBucket(timestamp=now)

        # Accumulate into current bucket
        if trade.side == Side.BUY:
            self._current_bucket.buy_volume += trade.volume
            self._session_buy_volume += trade.volume
            self._full_session_cvd += trade.volume
        else:
            self._current_bucket.sell_volume += trade.volume
            self._session_sell_volume += trade.volume
            self._full_session_cvd -= trade.volume
        self._current_bucket.trade_count += 1
        self._session_cvd = self._session_buy_volume - self._session_sell_volume
        self._last_price = trade.price
        if self._instrument is None:
            self._instrument = trade.instrument

    # NOTE: Once a bucket is flushed (flushed=True), it must not be
    # mutated. All timeframe deques share the same bucket object.
    async def _flush_second(self) -> None:
        """Flush current second bucket to all timeframe windows and emit DeltaUpdate."""
        if self._current_bucket.trade_count == 0:
            return
        if self._current_bucket.flushed:
            return
        # Phase 2: log when the 5m window first fills (no more warm-up). The
        # depth is read BEFORE the append because the deque is bounded at
        # window_seconds, so once full it stays full and `len == window_seconds`
        # is true on every subsequent flush forever — the "first fills" line was
        # re-logging at ~470/hour on GC (#107). Testing the transition instead
        # also re-arms itself for free: any path that clears the windows drops
        # the depth back below the bound, so the next genuine fill logs again
        # without a flag to reset.
        state_5m = self._states.get("5m")
        was_full = state_5m is not None and len(state_5m.buckets) >= state_5m.window_seconds

        self._current_bucket.flushed = True
        for state in self._states.values():
            state.buckets.append(self._current_bucket)

        if state_5m and not was_full and len(state_5m.buckets) == state_5m.window_seconds:
            logger.info(
                "5m timeframe window fully populated (%d buckets) — all timeframes now diverging",
                state_5m.window_seconds,
            )

        # Phase 3: trace-level log to confirm tick-by-tick accumulation (NOT clearing)
        logger.debug(
            "Flush second=%d: trades=%d delta=%+d, 5m_buckets=%d 1h_buckets=%d",
            self._current_second,
            self._current_bucket.trade_count,
            self._current_bucket.delta,
            len(self._states["5m"].buckets) if "5m" in self._states else 0,
            len(self._states["1h"].buckets) if "1h" in self._states else 0,
        )

        # Emit DeltaUpdate event for the frontend
        await self._emit_delta_update()

    def _compute_state(
        self,
        instrument: str,
        *,
        include_price_regime: bool = False,
        include_vol_regime: bool = False,
    ) -> dict:
        """Compute metrics from flushed deques only, without side effects.

        Each timeframe sums only buckets within the last N seconds for that
        window, so 5m/10m/15m etc. correctly diverge even when sharing bucket
        objects. That trim is anchored on the newest bucket; only
        ``window_fill_pct`` is measured against the wall clock, which is why
        ``now_epoch`` is threaded into ``trimmed_stats``.

        ``include_price_regime`` (driven True only from ``get_state``, never from
        ``_emit_delta_update``): tag every standard timeframe (5m–8h) with a
        ``price_regime`` label and append 12h/24h returns-only rows (Decision 13).
        Default False keeps the emit/DB path byte-identical.
        """
        # One wall-clock read for the whole snapshot: every window and both the
        # returns and range axes resolve their floor from the same ``now_epoch``,
        # so a minute rolling over mid-computation can never make the two axes (or
        # two windows) accept/reject against different floors.
        now_epoch = int(time.time())
        timeframes: dict[str, Any] = {}
        for name, state in self._states.items():
            trimmed = state.trimmed_stats(now_epoch=now_epoch)
            total = trimmed["buy_volume"] + trimmed["sell_volume"]
            imbalance = trimmed["delta"] / total if total > 0 else 0.0
            # Compute delta rate from trimmed elapsed
            elapsed_s = trimmed["elapsed_seconds"]
            delta_rate = trimmed["delta"] / (elapsed_s / 60.0) if elapsed_s > 0 else 0.0
            # Returns sourced from the injected bar-returns provider (continuous
            # wall-clock). Absent provider or no window data -> None (returns
            # unavailable is propagated as None, never conflated with a flat 0.0).
            r = (
                self._returns_provider.get_returns(
                    state.window_seconds, now_epoch=now_epoch
                )
                if self._returns_provider
                else None
            )
            returns_points = round(r["returns_points"], 4) if r else None
            returns_pct = round(r["returns_pct"], 4) if r else None
            row = {
                "delta": trimmed["delta"],
                "buy_volume": trimmed["buy_volume"],
                "sell_volume": trimmed["sell_volume"],
                "imbalance": round(imbalance, 4),
                "delta_rate": round(delta_rate, 2),
                "trade_count": trimmed["trade_count"],
                "returns_points": returns_points,
                "returns_pct": returns_pct,
                "window_fill_pct": round(trimmed["window_fill_pct"], 4),
                "window_seconds": state.window_seconds,
                "signal_horizon": classify_horizon(state.window_seconds).value,
                # Lots per point of displacement, over the SAME window the reward
                # check reads (DLT.3). Recomputed by ``get_state`` when the
                # in-flight bucket moves ``delta``.
                "firmness": _firmness(trimmed["delta"], returns_points),
            }
            if include_price_regime:
                # Displacement label (None when returns are unavailable). PRICE
                # axis (UP/DOWN), orthogonal to the SVI flow_regime (LONG/SHORT).
                row["price_regime"] = classify_price_regime(returns_points, name)
            if include_vol_regime:
                # Range label (RANGE axis, unsigned — QUIET/ELEVATED/EXPANDED).
                # None when range is unavailable. Orthogonal to price_regime
                # (UP/DOWN) and the SVI flow_regime (LONG/SHORT).
                rng = (
                    self._range_provider.get_range(
                        state.window_seconds, now_epoch=now_epoch
                    )
                    if self._range_provider
                    else None
                )
                row["range_points"] = round(rng["range_points"], 4) if rng else None
                row["vol_regime"] = classify_vol_regime(row["range_points"], name)
            timeframes[name] = row

        if include_price_regime or include_vol_regime:
            # 12h/24h returns-only displacement rows (Decision 13): returns + regime
            # ONLY — no delta/buy/sell (per-trade aggressor sign is unrecoverable
            # from bars). Present even when returns are cold so the window surfaces
            # as n/a rather than silently vanishing.
            for name, seconds in RETURNS_ONLY_TIMEFRAMES.items():
                r = (
                    self._returns_provider.get_returns(seconds, now_epoch=now_epoch)
                    if self._returns_provider
                    else None
                )
                ro_points = round(r["returns_points"], 4) if r else None
                ro_pct = round(r["returns_pct"], 4) if r else None
                timeframes[name] = {
                    "returns_points": ro_points,
                    "returns_pct": ro_pct,
                    "window_seconds": seconds,
                }
                if include_price_regime:
                    timeframes[name]["price_regime"] = classify_price_regime(
                        ro_points, name
                    )
                if include_vol_regime:
                    rng = (
                        self._range_provider.get_range(seconds, now_epoch=now_epoch)
                        if self._range_provider
                        else None
                    )
                    timeframes[name]["range_points"] = (
                        round(rng["range_points"], 4) if rng else None
                    )
                    timeframes[name]["vol_regime"] = classify_vol_regime(
                        timeframes[name]["range_points"], name
                    )
        return {
            "instrument": instrument,
            "timeframes": timeframes,
            "session_cvd": self._session_cvd,
            # The day-anchored total (DLT.2), which until now left the tracker
            # only on the DeltaUpdate event and so reached the websocket and
            # nothing else. ``session_cvd`` above resets at each of the four
            # killzone boundaries, which erases exactly the accumulation this one
            # exists to carry; publishing both is what lets a reader tell "buyers
            # have been net long all day" from "buyers are net long this
            # killzone".
            "full_session_cvd": self._full_session_cvd,
            "last_price": self._last_price,
        }

    async def _emit_delta_update(self) -> None:
        """Build and publish a DeltaUpdate event from current state.

        Silent during startup replay. Two of the three DeltaUpdate subscribers
        already discard what a replay produces — ``_persist_delta_update``
        returns on the same flag, and ``flow_absorption.on_delta_update`` gates
        on ``returns_points``, which is None throughout because the bar series
        it reads is warmed AFTER the seed. So the emit was pure cost, and the
        cost is quadratic: ``_compute_state`` calls ``trimmed_stats`` per
        timeframe, each rebuilding a list over a deque holding up to
        ``window_seconds`` buckets (28,800 at 8h), once per flushed
        trade-second.

        The THIRD subscriber is ``WebSocketServer._on_event``, reached through
        ``EVENT_TYPES`` rather than an explicit ``subscribe`` call, which is why
        the original of this comment undercounted. It does NOT discard: it
        buffers and broadcasts, so skipping the emit leaves the latest-only
        DELTA buffer empty from boot until the first live trade. That is
        tolerable rather than free — ``delta`` is a hydratable history domain,
        so a client connecting in that window is served persisted
        ``delta_metrics`` rows instead of nothing.

        Measured on the real ES 8h window (237,451 trades, 12,263 flushes):
        32.23s with the emit, 0.23s without, ``full_session_cvd`` identical.
        That 32s sat inside a 120s ``seed_timeout_seconds`` budget the ES and NQ
        seeds were blowing every restart, which truncated the volume profile —
        it is fed from the same replay loop and only ever got the prefix that
        streamed before the cancel.

        The buckets themselves are appended in ``_flush_second`` BEFORE this
        call, so skipping it costs no delta state; the first live trade after
        the seed flushes and emits a full snapshot.
        """
        if runtime_flags.SEEDING_ACTIVE:
            return
        # `_instrument` is set by `on_trade` on the first trade ever processed
        # (before any flush emits an update — flush only fires when
        # trade_count > 0). If we still see None here, something upstream is
        # emitting flushes without trades; skip silently with a warning rather
        # than the legacy "GC" fallback which silently mislabelled events.
        if self._instrument is None:
            logger.warning(
                "delta.emit_skipped: _instrument unset (no trades observed yet)"
            )
            return
        state = self._compute_state(self._instrument)
        event = DeltaUpdate(
            instrument=state["instrument"],
            timestamp=self._current_bucket.timestamp or datetime.now(timezone.utc),
            timeframes=state["timeframes"],
            session_cvd=self._session_cvd,
            # Frontend v2 explicit CVD fields (additive). ``_session_cvd`` is the
            # killzone-window accumulator (reset on each 4-session boundary);
            # ``_full_session_cvd`` is the running trading-day total (resets once
            # per day at the SYDNEY open). The legacy ``session_cvd`` wire field
            # stays byte-identical (= the killzone value).
            killzone_cvd=self._session_cvd,
            full_session_cvd=self._full_session_cvd,
        )
        await self.event_bus.publish(event)

    def get_state(self, instrument: str) -> dict:
        """Get current state across all timeframes for context engine."""
        state = self._compute_state(
            instrument,
            include_price_regime=self._price_regime_enabled,
            include_vol_regime=self._vol_regime_enabled,
        )
        # Add in-flight bucket contributions
        if self._current_bucket.trade_count > 0 and not self._current_bucket.flushed:
            # Bucket hasn't been flushed yet — its data is NOT in the deques.
            # Add it transiently to the computation.
            for name in self._states:
                tf = state["timeframes"][name]
                bucket = self._current_bucket
                tf["delta"] += bucket.delta
                tf["buy_volume"] += bucket.buy_volume
                tf["sell_volume"] += bucket.sell_volume
                total = tf["buy_volume"] + tf["sell_volume"]
                tf["imbalance"] = round(tf["delta"] / total if total > 0 else 0.0, 4)
                tf["trade_count"] += bucket.trade_count
                # Derived from the delta this block just moved, same as
                # ``imbalance`` above, so it is recomputed rather than carried.
                tf["firmness"] = _firmness(tf["delta"], tf["returns_points"])
        return state

    def get_regime_ladder(self, instrument: str) -> dict:
        """Per-window regime read for the transition detector (Plan 2).

        Forces BOTH include-flags True — the detector must see regimes even
        while the stored prompt flags stay dark — and returns ONLY the
        monitored windows (15m/30m/1h) with the five detector keys.
        """
        state = self._compute_state(
            instrument,
            include_price_regime=True,
            include_vol_regime=True,
        )
        timeframes = state["timeframes"]
        ladder: dict[str, dict] = {}
        for window in ("15m", "30m", "1h"):
            row = timeframes[window]
            ladder[window] = {
                "price_regime": row["price_regime"],
                "vol_regime": row["vol_regime"],
                "returns_points": row["returns_points"],
                "range_points": row["range_points"],
                "window_fill_pct": row["window_fill_pct"],
            }
        return ladder

    def reset_session(self, *, clear_windows: bool = True) -> None:
        """Reset session CVD and (optionally) clear all timeframe bucket windows.

        Intended for intraday session transitions (e.g. CME reset at 23:00 UTC).
        Clears accumulated session-level CVD so the next session starts from a
        clean slate.  The in-flight bucket and session CVD are also zeroed.

        ``clear_windows=True`` (default) also empties every timeframe deque —
        used for full clears (contract roll, reconnect).  ``clear_windows=False``
        leaves the rolling timeframe windows intact so the trailing 1h/4h/8h
        delta survives the daily CME boundary (the deque trimming already handles
        the maintenance break).
        """
        if clear_windows:
            for state in self._states.values():
                state.buckets.clear()
        self._current_bucket = _SecondBucket()
        self._current_second = 0
        self._session_cvd = 0
        self._session_buy_volume = 0
        self._session_sell_volume = 0
        logger.info("DeltaTracker session reset")

    def on_feed_gap(self) -> None:
        """Retain every accumulator across a feed gap, and log what survived.

        A reconnect interrupts the trade tape without ending the session, so
        nothing here is invalidated by it:

        * The timeframe deques hold CLOSED one-second buckets. Each is a
          historical fact that the gap does not revise, and the deques trim by
          time, so the outage reads as a hole in the window — which is what it
          was. Clearing them turns "most of the window plus a hole" into
          nothing, which is strictly less true.
        * The in-flight bucket is already complete. Unlike SVI's VOLUME-keyed
          buckets — where an open one really does straddle a gap and must be
          dropped (see ``SVITracker.on_feed_gap``) — these are keyed on the
          wall-clock second, so every trade in the open bucket landed before
          the gap and the next trade, being in a later second, flushes it
          through the normal ``on_trade`` path.
        * Session CVD is a running total for a session that has not ended.
          ``session_monitor`` owns its scoping and resets it on the killzone
          boundary; zeroing it here desynchronises it from the killzone.

        Contrast ``reset_session()``, which a genuine session boundary still
        calls, and ``reset()``, which a contract roll calls: there the prior
        tape belongs to another session or another instrument and must not
        carry over.
        """
        retained = max((len(state.buckets) for state in self._states.values()), default=0)
        logger.info(
            "DeltaTracker feed gap — state retained (%d buckets in the widest window, "
            "session_cvd=%+d)",
            retained,
            self._session_cvd,
        )

    def reset_session_cvd(self, session: str = "") -> None:
        """Reset the killzone-window CVD on a 4-session (SYDNEY/ASIA/LONDON/NEW_YORK)
        boundary. Deliberately does NOT touch ``_full_session_cvd`` — the
        full-trading-session total survives killzone boundaries (frontend v2 §4.3)
        and resets once per day via :meth:`reset_full_session_cvd`."""
        self._session_cvd = 0
        self._session_buy_volume = 0
        self._session_sell_volume = 0
        logger.info("Session CVD reset: session=%s", session)

    def reset_full_session_cvd(self) -> None:
        """Reset the full-trading-session CVD (frontend v2 ``full_session_cvd``).

        Called once per trading day at the SYDNEY session open (the CME daily
        boundary) from main.py's session_monitor. Independent of the killzone
        boundary reset so the running trading-day total is scoped to the day,
        not the current killzone."""
        self._full_session_cvd = 0
        logger.info("Full-session CVD reset (trading-day boundary)")

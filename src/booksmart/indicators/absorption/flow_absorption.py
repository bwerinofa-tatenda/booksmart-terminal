"""Flow-absorption detection: high one-sided flow that price did not reward.

Two independent paths emit a :class:`FlowAbsorptionEvent`:

- FLOW_DELTA — driven off :class:`DeltaUpdate`. For each watched timeframe a
  signed window delta beyond ``delta_threshold_*`` whose directional return
  (``returns_points * sign``) stays below ``returns_floor_*_points`` is flagged
  once. The flag latches per (instrument, timeframe) until the delta re-arms
  (drops below threshold or flips sign); a per-timeframe cooldown (one window
  length) suppresses repeats even across an opposite-direction episode.
- LARGE_TRADE_FT — driven off the large-trade 5m follow-through alert. The
  alert is held pending until its window closes, then resolved against the live
  5m bar return: a directional return below ``ft_returns_floor_points`` emits;
  a rewarded move emits nothing. If returns stay unavailable through the grace
  deadline the pending is dropped.

Returns are sourced from a duck-typed provider exposing
``get_returns(window_seconds) -> dict | None`` (the BarReturnsProvider that also
feeds DeltaTracker).
"""

from __future__ import annotations

import logging
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta

from ...core.event_bus import EventBus
from ...core.types import DeltaUpdate, FlowAbsorptionEvent, Side, classify_horizon
from ..large_trades.types import LargeTradeFollowThroughAlert
from .config import FlowAbsorptionConfig

logger = logging.getLogger(__name__)


@dataclass
class _TimeframeSpec:
    """Per-timeframe thresholds resolved from the config."""

    window_seconds: int
    delta_threshold: int
    returns_floor: float
    cooldown_s: float


@dataclass
class _TfState:
    """Latch/cooldown state for one (instrument, timeframe)."""

    latched: bool = False
    latched_sign: int = 0
    cooldown_until: datetime | None = None


@dataclass
class _Pending:
    """A large-trade follow-through awaiting return resolution."""

    instrument: str
    side: Side
    resolve_at: datetime
    deadline: datetime
    ft_volume_total: int
    ft_threshold: int
    originating_trade_id: str


class FlowAbsorptionDetector:
    """Flags one-sided flow that was not rewarded by price."""

    def __init__(
        self,
        event_bus: EventBus,
        config: FlowAbsorptionConfig | None = None,
        returns_provider=None,
    ) -> None:
        self.event_bus = event_bus
        self.config = config or FlowAbsorptionConfig()
        self._returns_provider = returns_provider

        self._tf_specs: dict[str, _TimeframeSpec] = {
            "5m": _TimeframeSpec(
                window_seconds=300,
                delta_threshold=self.config.delta_threshold_5m,
                returns_floor=self.config.returns_floor_5m_points,
                cooldown_s=self.config.cooldown_5m_s,
            ),
            "10m": _TimeframeSpec(
                window_seconds=600,
                delta_threshold=self.config.delta_threshold_10m,
                returns_floor=self.config.returns_floor_10m_points,
                cooldown_s=self.config.cooldown_10m_s,
            ),
        }

        # Latch/cooldown state, keyed (instrument, timeframe).
        self._states: dict[tuple[str, str], _TfState] = {}
        # Large-trade follow-throughs awaiting resolution.
        self._pendings: list[_Pending] = []
        # Trade ids already taken pending (dedupe).
        self._seen_ft_ids: set[str] = set()

        self._recent: deque[FlowAbsorptionEvent] = deque(maxlen=100)
        self._dropped_no_returns = 0

    # ── Delta-flow path ───────────────────────────────────────────────────

    async def on_delta_update(self, update: DeltaUpdate) -> None:
        for tf, spec in self._tf_specs.items():
            tf_data = update.timeframes.get(tf)
            if not isinstance(tf_data, dict):
                continue

            returns_points = tf_data.get("returns_points")
            window_fill_pct = tf_data.get("window_fill_pct")
            delta = tf_data.get("delta")
            # Gates: any failure freezes this timeframe entirely (no latch
            # change, no emission).
            if returns_points is None:
                continue
            if window_fill_pct is None or window_fill_pct < self.config.min_window_fill_pct:
                continue
            if delta is None:
                continue

            state = self._states.setdefault((update.instrument, tf), _TfState())
            sign = 1 if delta > 0 else -1
            condition = (
                abs(delta) >= spec.delta_threshold
                and returns_points * sign < spec.returns_floor
            )

            # Un-latch first: re-arm when flow drops below threshold or flips.
            if state.latched and (abs(delta) < spec.delta_threshold or sign != state.latched_sign):
                state.latched = False

            if (
                not state.latched
                and condition
                and (state.cooldown_until is None or update.timestamp >= state.cooldown_until)
            ):
                directional = returns_points * sign
                event = FlowAbsorptionEvent(
                    instrument=update.instrument,
                    timestamp=update.timestamp,
                    detection_method="FLOW_DELTA",
                    timeframe=tf,
                    window_seconds=spec.window_seconds,
                    side=Side.BUY if delta > 0 else Side.SELL,
                    returns_points=returns_points,
                    directional_return_points=directional,
                    returns_floor_points=spec.returns_floor,
                    delta=delta,
                    delta_threshold=spec.delta_threshold,
                    signal_horizon=classify_horizon(spec.window_seconds),
                )
                state.latched = True
                state.latched_sign = sign
                state.cooldown_until = update.timestamp + timedelta(seconds=spec.cooldown_s)
                self._recent.append(event)
                await self.event_bus.publish(event)
                logger.info(
                    "Flow absorption (FLOW_DELTA) %s %s: delta=%d dir_return=%.2f < floor %.2f",
                    update.instrument,
                    tf,
                    delta,
                    directional,
                    spec.returns_floor,
                )

        # Drive FT resolution during active tape.
        await self.resolve_due(update.timestamp)

    # ── Large-trade follow-through path ───────────────────────────────────

    async def on_followthrough(self, alert: LargeTradeFollowThroughAlert) -> None:
        if alert.stage != "5m":
            return
        if alert.originating_trade_id in self._seen_ft_ids:
            return
        self._seen_ft_ids.add(alert.originating_trade_id)
        self._pendings.append(
            _Pending(
                instrument=alert.instrument,
                side=alert.side,
                resolve_at=alert.window_end,
                deadline=alert.window_end + timedelta(seconds=self.config.ft_resolve_grace_s),
                ft_volume_total=alert.volume_total,
                ft_threshold=alert.threshold,
                originating_trade_id=alert.originating_trade_id,
            )
        )

    async def resolve_due(self, now: datetime) -> None:
        # Snapshot iteration + claim-before-terminal: removing the pending from
        # the live list is the CLAIM, and it happens before any await, so a
        # concurrent resolve_due caller (suspended inside event_bus.publish for
        # the Telegram round-trip) can neither re-read a claimed pending from
        # the live list nor re-emit one from its own stale snapshot — a failed
        # claim means another resolver already handled it, so skip.
        for pending in list(self._pendings):
            if now < pending.resolve_at:
                continue

            r = self._returns_provider.get_returns(300) if self._returns_provider else None
            if r is None:
                if now < pending.deadline:
                    continue
                if not self._remove_pending(pending):
                    continue
                self._dropped_no_returns += 1
                logger.info(
                    "Flow absorption (LARGE_TRADE_FT) %s: dropped, returns unavailable through grace",
                    pending.instrument,
                )
                continue

            returns_points = r["returns_points"]
            directional = returns_points * (1 if pending.side == Side.BUY else -1)
            if not self._remove_pending(pending):
                continue
            if directional < self.config.ft_returns_floor_points:
                event = FlowAbsorptionEvent(
                    instrument=pending.instrument,
                    timestamp=now,
                    detection_method="LARGE_TRADE_FT",
                    timeframe="5m",
                    window_seconds=300,
                    side=pending.side,
                    returns_points=returns_points,
                    directional_return_points=directional,
                    returns_floor_points=self.config.ft_returns_floor_points,
                    delta=None,
                    delta_threshold=pending.ft_threshold,
                    ft_volume_total=pending.ft_volume_total,
                    originating_trade_id=pending.originating_trade_id,
                    signal_horizon=classify_horizon(300),
                )
                self._recent.append(event)
                await self.event_bus.publish(event)
                logger.info(
                    "Flow absorption (LARGE_TRADE_FT) %s %s: vol=%d dir_return=%.2f < floor %.2f",
                    pending.instrument,
                    pending.side.value,
                    pending.ft_volume_total,
                    directional,
                    self.config.ft_returns_floor_points,
                )
            # else: rewarded — already removed without emitting.

    def _remove_pending(self, pending: _Pending) -> bool:
        """Claim ``pending`` for terminal handling; False if already claimed."""
        try:
            self._pendings.remove(pending)
        except ValueError:
            return False
        return True

    # ── Read / lifecycle ──────────────────────────────────────────────────

    def get_recent(self, instrument: str, minutes: int = 30, *, now: datetime) -> list[dict]:
        cutoff = now - timedelta(minutes=minutes)
        return [
            {
                "instrument": e.instrument,
                "timestamp": e.timestamp.isoformat(),
                "detection_method": e.detection_method,
                "timeframe": e.timeframe,
                "window_seconds": e.window_seconds,
                "side": e.side.value,
                "returns_points": e.returns_points,
                "directional_return_points": e.directional_return_points,
                "returns_floor_points": e.returns_floor_points,
                "delta": e.delta,
                "delta_threshold": e.delta_threshold,
                "ft_volume_total": e.ft_volume_total,
                "originating_trade_id": e.originating_trade_id,
                "signal_horizon": e.signal_horizon.value,
            }
            for e in self._recent
            if e.instrument == instrument and e.timestamp >= cutoff
        ]

    def on_feed_gap(self) -> None:
        """Retain everything across a feed gap (#123).

        A gap interrupts the tape without ending the session, so nothing here
        has been invalidated — and #117 made the delta windows survive one,
        which is what makes the distinction load-bearing rather than tidy. The
        TRIGGERING input (the delta window, still above threshold) now survives
        a reconnect. If ``reset_session`` still ran, the SUPPRESSION would not:
        clearing ``_states`` drops the latch and the cooldown together, so the
        next ``DeltaUpdate`` re-emits flow the latch existed to emit once.

        ``_pendings`` is retained for the same reason and one of its own. A gap
        cannot make a pending resolve WRONGLY: ``resolve_due`` reads
        ``get_returns(300)``, and ``BarReturnsProvider`` already fails closed on
        a gap-shaped window (staleness above 180s, and its span floor), so the
        pending sits unresolved and ``deadline`` drops it after the grace. The
        downside of keeping it is bounded and already handled. Clearing is what
        is unbounded: it discards follow-throughs taken legitimately before a
        ten-second blip, and dropping ``_seen_ft_ids`` with them re-arms the
        duplicate on any alert the bus redelivers — the same defect one table
        over.

        A pure retain-and-log, like ``DeltaTracker.on_feed_gap``. It exists as a
        method rather than as a skipped call in ``reset_market_runtime_state``
        so the gap semantics live next to the state they protect, where anyone
        adding a field will meet them.
        """
        logger.info(
            "Flow absorption: feed gap — retaining %d latch/cooldown states, %d pendings",
            len(self._states),
            len(self._pendings),
        )

    def reset_session(self) -> None:
        self._states.clear()
        self._pendings.clear()
        self._seen_ft_ids.clear()
        self._recent.clear()
        self._dropped_no_returns = 0
        logger.info("Flow absorption detector reset")

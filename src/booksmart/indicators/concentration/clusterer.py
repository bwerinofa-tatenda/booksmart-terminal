from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from booksmart.core.types import Side

from .config import ConcentrationConfig
from .metrics import clip_profile, concentration_hhi, top_burst_share

# A burst on a busy session can run to thousands of prints, and this lives on
# the live tape, so the sample is bounded. It bounds MEMORY only: `prints`
# still counts every trade, and the modal share is read off the recent sample.
MAX_CLIP_SAMPLES = 512


@dataclass
class _Burst:
    """An open or completed same-side meta-order burst (float path)."""

    side: Side
    first_price: float
    last_price: float
    first_timestamp: datetime
    last_timestamp: datetime
    volume: int = 0
    prints: int = 0
    clips: deque[int] = field(
        default_factory=lambda: deque(maxlen=MAX_CLIP_SAMPLES)
    )
    """Individual print sizes, for the clip profile (D358).

    Kept per burst rather than per side, because the question is whether ONE
    participant is working size, and a burst is the closest thing here to one
    participant.
    """

    @property
    def duration_seconds(self) -> float:
        return max(0.0, (self.last_timestamp - self.first_timestamp).total_seconds())


@dataclass
class _CompletedBurst:
    volume: int
    end_timestamp: datetime
    mode_size: int = 0
    modal_clip_share: float = 0.0
    distinct_sizes: int = 0


@dataclass
class _SideState:
    open_burst: _Burst | None = None
    completed: deque[_CompletedBurst] = field(default_factory=deque)


class MetaOrderClusterer:
    """Cluster trades into per-side meta-order bursts and report concentration.

    Reimplements the open/extend/close burst semantics (originally prototyped in
    the retired order-flow-regime package) on the live float path: a burst
    extends an open same-side burst when the trade is within
    ``burst_timeout_seconds`` of its last trade AND within
    ``price_tolerance_ticks * tick_size`` of its first price; otherwise it
    closes (timeout, price drift, or an opposite-side trade) and a new burst
    opens. Per side a rolling ``window_seconds`` history of completed burst
    volumes is kept so concentration reflects recent structure only.
    """

    def __init__(self, config: ConcentrationConfig) -> None:
        self._config = config
        self._sides: dict[Side, _SideState] = {}
        self._latest_observed: datetime | None = None

    def observe(self, *, side: Side, price: float, volume: int, timestamp: datetime) -> None:
        self._latest_observed = timestamp

        # An opposite-side trade closes any open burst on the other side, unless
        # the opt-in close_on_opposite flag tolerates interleaving (then each
        # side's burst is bounded solely by its own timeout and price anchor).
        if self._config.close_on_opposite:
            opposite = Side.SELL if side == Side.BUY else Side.BUY
            opp_state = self._sides.get(opposite)
            if opp_state is not None and opp_state.open_burst is not None:
                self._close_burst(opp_state, opp_state.open_burst.last_timestamp)

        state = self._sides.setdefault(side, _SideState())
        burst = state.open_burst

        if burst is not None:
            timed_out = (
                timestamp - burst.last_timestamp
            ).total_seconds() > self._config.burst_timeout_seconds
            tolerance = self._config.price_tolerance_ticks * self._config.tick_size
            anchor_price = (
                burst.last_price if self._config.price_anchor == "last" else burst.first_price
            )
            drifted = abs(price - anchor_price) > tolerance
            if timed_out or drifted:
                self._close_burst(state, burst.last_timestamp)
                burst = None

        if burst is None:
            burst = _Burst(
                side=side,
                first_price=price,
                last_price=price,
                first_timestamp=timestamp,
                last_timestamp=timestamp,
            )
            state.open_burst = burst
        else:
            burst.last_timestamp = timestamp
            burst.last_price = price

        burst.volume += volume
        burst.prints += 1
        burst.clips.append(int(volume))

        # Time-bound the completed-burst history on every trade. Without this,
        # the deque is pruned only lazily inside _window_volumes() and can grow
        # unbounded between concentration() calls within a session.
        cutoff = timestamp - timedelta(seconds=self._config.window_seconds)
        for side_state in self._sides.values():
            self._evict(side_state, cutoff)

    def concentration(
        self,
        side: Side | None = None,
        *,
        now: datetime | None = None,
    ) -> float:
        resolved = self._resolve_side(side, now=now)
        if resolved is None:
            return 0.0
        volumes = self._window_volumes(resolved, now=now)
        if sum(volumes) < self._config.min_window_volume:
            return 0.0
        return concentration_hhi(volumes)

    def top_share(
        self,
        side: Side | None = None,
        *,
        now: datetime | None = None,
    ) -> float:
        resolved = self._resolve_side(side, now=now)
        if resolved is None:
            return 0.0
        volumes = self._window_volumes(resolved, now=now)
        if sum(volumes) < self._config.min_window_volume:
            return 0.0
        return top_burst_share(volumes)

    def active_meta_order(self, side: Side) -> dict | None:
        state = self._sides.get(side)
        if state is None or state.open_burst is None:
            return None
        burst = state.open_burst
        mode_size, modal_share, distinct = clip_profile(burst.clips)
        return {
            "volume": burst.volume,
            "prints": burst.prints,
            "duration_seconds": burst.duration_seconds,
            "first_price": burst.first_price,
            "mode_size": mode_size,
            "modal_clip_share": modal_share,
            "distinct_sizes": distinct,
        }

    def completed_bursts(self, side: Side) -> list[_CompletedBurst]:
        """The closed bursts still inside the window, oldest first.

        The clip profile of a burst that has already closed is what a sequencing
        question runs over, and while the burst is open that question cannot be
        asked yet.
        """
        state = self._sides.get(side)
        return list(state.completed) if state is not None else []

    def reset(self) -> None:
        self._sides.clear()
        self._latest_observed = None

    def _close_burst(self, state: _SideState, end_timestamp: datetime) -> None:
        burst = state.open_burst
        if burst is None:
            return
        mode_size, modal_share, distinct = clip_profile(burst.clips)
        state.completed.append(
            _CompletedBurst(
                volume=burst.volume,
                end_timestamp=end_timestamp,
                mode_size=mode_size,
                modal_clip_share=modal_share,
                distinct_sizes=distinct,
            )
        )
        state.open_burst = None

    def _resolve_side(
        self,
        side: Side | None,
        *,
        now: datetime | None = None,
    ) -> Side | None:
        if side is not None:
            return side
        dominant: Side | None = None
        dominant_volume = -1.0
        for candidate in self._sides:
            volume = sum(self._window_volumes(candidate, now=now))
            if volume > dominant_volume:
                dominant_volume = volume
                dominant = candidate
        return dominant

    def _window_volumes(
        self,
        side: Side,
        *,
        now: datetime | None = None,
    ) -> list[float]:
        state = self._sides.get(side)
        if state is None:
            return []
        reference = now or self._latest_observed
        if reference is None:
            # No trade observed yet; only an open burst (if any) could count.
            return [float(state.open_burst.volume)] if state.open_burst is not None else []
        cutoff = reference - timedelta(seconds=self._config.window_seconds)
        self._evict(state, cutoff)
        volumes: list[float] = [
            float(c.volume) for c in state.completed if c.end_timestamp >= cutoff
        ]
        if (
            state.open_burst is not None
            and state.open_burst.last_timestamp >= cutoff
        ):
            volumes.append(float(state.open_burst.volume))
        return volumes

    @staticmethod
    def _evict(state: _SideState, cutoff: datetime) -> None:
        completed = state.completed
        while completed and completed[0].end_timestamp < cutoff:
            completed.popleft()

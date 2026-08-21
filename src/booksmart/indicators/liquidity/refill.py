"""Refill episodes: a level that keeps absorbing without going anywhere.

D358, the small readable descendant of the retired iceberg suite. It answers
that suite's first question, is hidden size refilling here, and deliberately
drops its second, how much remains, which is where the survival estimator and
the tranche graph went. Nothing here is extracted from it: the suite keyed every
state on order identity, and this needs none.

Two facts about the sampler next door decide the whole design.

The first is why the sensor exists at all. ``LiquidityMarker._flush_window``
gates on NET book change, and a level that is consumed and replenished nets to
about zero by construction, so the marker path skips it every window. The refill
signature is not merely unread, it is structurally invisible to the one
component that already computes every input needed to see it.

The second is why the sensor reads the TAPE rather than the book deltas.
``_compare_levels`` builds an accumulator only where a sub-comparison saw a
delta, so a level whose size is restored between two samples produces no
accumulator at all. That is the fastest and most mechanical refill, and an
accumulator-driven sensor would miss precisely it. The candidate set is
therefore every price that printed, with the book read from the window-start
and window-end snapshots the flush already holds.

Log-first by design: episodes are published and persisted with no influence on
emission until the distributions they collect set their own thresholds. The
constants in ``RefillConfig`` are provisional and exist to bound log volume, not
to be believed. They live here in code rather than in the product templates,
because a template field ahead of the image that reads it is the failure mode
recorded for 2026-08-14.
"""

from __future__ import annotations

import logging
import math
from collections import deque
from dataclasses import dataclass
from datetime import datetime

from ...core.event_bus import EventBus
from ...core.types import LiquidityRefillEvent
from .config import HeatmapConfig

logger = logging.getLogger(__name__)

CONSUMED_THROUGH = "CONSUMED_THROUGH"
PULLED = "PULLED"
PRICE_LEFT = "PRICE_LEFT"
FADED = "FADED"

# Written as literals rather than built from the phase, so the three keys stay
# greppable and stable in the log aggregate.
_EVENT_KEYS = {
    "OPEN": "refill.episode_open",
    "EXTEND": "refill.episode_extend",
    "END": "refill.episode_end",
}


@dataclass
class RefillConfig:
    """Provisional thresholds. Calibration replaces every one of them.

    They cannot come from stored history: ``public.liquidity_dynamics`` holds
    only windows that passed the marker path's net-impact gate, so no
    refill-shaped window was ever persisted. Running the logger is the only
    source, which is why this ships ahead of the rest of the loading family.
    """

    ratio_floor: float = 1.0
    """Traded volume as a multiple of the size the level ever displayed.

    At 1.0 the level absorbed at least what it showed. This single number is the
    iceberg question, and the whole of what the retired suite's first half asked.
    """
    min_traded_contracts: int = 25
    """Absolute floor, so one lot into a two-lot level cannot qualify."""
    net_flat_fraction: float = 0.25
    """How far the displayed size may end from where it started, and still count
    as having stayed put."""
    collapse_fraction: float = 0.25
    """How far the size must fall for the level to count as gone."""
    max_gap_windows: int = 1
    """Non-qualifying windows tolerated before the episode closes FADED.

    One window of grace, so a decisive ending has somewhere to arrive: a level
    eaten late in one window often has its mid crossing confirmed in the next.
    """
    max_clip_samples: int = 64
    max_tracked_levels: int = 256


@dataclass
class _Episode:
    side: str
    opened_at: datetime
    refill_windows: int = 0
    consumed_total: int = 0
    max_ratio: float = 0.0
    gap_windows: int = 0
    gap_traded: int = 0


@dataclass
class _Window:
    """One level's numbers for one window, read off the flush's own inputs."""

    price: float
    traded: int
    size_start: int
    size_now: int
    distance_ticks: int
    stacking: int
    pulling: int
    at_key_level: bool = False

    @property
    def display_ref(self) -> int:
        return max(self.size_start, self.size_now, 1)

    @property
    def ratio(self) -> float:
        return self.traded / float(self.display_ref)


class RefillTracker:
    """Tracks refill episodes across observation windows.

    Composed inside ``LiquidityMarker`` rather than wired as its own indicator,
    because every input it needs is already assembled at flush time and
    re-deriving them elsewhere would put two copies of the tick grid in the
    codebase. Prices arrive already snapped by the caller for the same reason:
    one snap implementation means the book and the tape cannot disagree about
    which level they are describing.
    """

    def __init__(
        self,
        config: HeatmapConfig,
        event_bus: EventBus,
        refill_config: RefillConfig | None = None,
    ) -> None:
        self.config = config
        self.event_bus = event_bus
        self.refill_config = refill_config or RefillConfig()
        self._episodes: dict[float, _Episode] = {}
        self._clips: dict[float, deque[int]] = {}

    # -- Inputs ---------------------------------------------------------------

    def on_trade(self, tick_key: float, volume: int) -> None:
        """Record one print's SIZE at an already-snapped price.

        The count and the volume are the sampler's job and it already does them.
        What it does not keep is the individual sizes, and those are the clip
        statistic: an iceberg's display quantity is constant, so its prints
        cluster at one size.
        """
        try:
            if volume <= 0 or not math.isfinite(tick_key):
                return
            clips = self._clips.get(tick_key)
            if clips is None:
                if len(self._clips) >= self.refill_config.max_clip_samples * 8:
                    self._prune_clips()
                clips = deque(maxlen=self.refill_config.max_clip_samples)
                self._clips[tick_key] = clips
            clips.append(int(volume))
        except Exception:
            logger.debug("refill.on_trade failed", exc_info=True)

    def observe_window(
        self,
        *,
        instrument: str,
        timestamp: datetime,
        mid_price: float,
        size_start: dict[float, int],
        size_now: dict[float, int],
        traded_volume: dict[float, int],
        oscillation: dict[float, tuple[int, int]],
        key_levels: list[dict],
        window_seconds: float,
    ) -> None:
        """Score every printed level, then advance or end the open episodes.

        Defensive like ``LiquidityMarker.on_trade`` and ``level_reaction.on_trade``,
        its siblings on the same tape: this runs inside the feed loop, and a
        sensor must never be able to take the loop down.
        """
        try:
            self._observe(
                instrument=instrument,
                timestamp=timestamp,
                mid_price=mid_price,
                size_start=size_start,
                size_now=size_now,
                traded_volume=traded_volume,
                oscillation=oscillation,
                key_levels=key_levels,
                window_seconds=window_seconds,
            )
        except Exception:
            logger.debug("refill.observe_window failed", exc_info=True)

    def reset(self) -> None:
        self._episodes.clear()
        self._clips.clear()

    # -- Scoring --------------------------------------------------------------

    def _observe(
        self,
        *,
        instrument: str,
        timestamp: datetime,
        mid_price: float,
        size_start: dict[float, int],
        size_now: dict[float, int],
        traded_volume: dict[float, int],
        oscillation: dict[float, tuple[int, int]],
        key_levels: list[dict],
        window_seconds: float,
    ) -> None:
        if mid_price is None or not math.isfinite(mid_price) or mid_price <= 0:
            return

        # Open episodes are scored even in windows where nothing printed, since
        # a level going quiet is how three of the four endings are reached.
        prices = set(traded_volume) | set(self._episodes)
        for price in sorted(prices):
            if not math.isfinite(price):
                continue
            window = self._window(
                price=price,
                mid_price=mid_price,
                size_start=size_start,
                size_now=size_now,
                traded_volume=traded_volume,
                oscillation=oscillation,
                key_levels=key_levels,
            )
            episode = self._episodes.get(price)

            if self._qualifies(window):
                self._advance(
                    window, episode, instrument, timestamp, mid_price, window_seconds
                )
            elif episode is not None:
                self._settle(
                    window, episode, instrument, timestamp, mid_price, window_seconds
                )

        self._prune_clips()
        self._evict_oldest()

    def _window(
        self,
        *,
        price: float,
        mid_price: float,
        size_start: dict[float, int],
        size_now: dict[float, int],
        traded_volume: dict[float, int],
        oscillation: dict[float, tuple[int, int]],
        key_levels: list[dict],
    ) -> _Window:
        tick = self.config.tick_size or 0.01
        stacking, pulling = oscillation.get(price, (0, 0))
        return _Window(
            price=price,
            traded=max(0, int(traded_volume.get(price, 0) or 0)),
            size_start=max(0, int(size_start.get(price, 0) or 0)),
            size_now=max(0, int(size_now.get(price, 0) or 0)),
            distance_ticks=round(abs(price - mid_price) / tick),
            stacking=stacking,
            pulling=pulling,
            at_key_level=any(
                kl.get("bucket_start", 0) <= price <= kl.get("bucket_end", 0)
                for kl in key_levels
            ),
        )

    def _qualifies(self, window: _Window) -> bool:
        """Absorbed a multiple of what it showed, near price, and still there."""
        cfg = self.refill_config
        if max(window.size_start, window.size_now) <= 0:
            # Nothing rested here at either end of the window, so there is
            # nothing to refill however much traded. Without this the `max(.., 1)`
            # floor in `display_ref` would let any print at a level the book
            # never showed clear a ratio of 1.0, and a traded price can be
            # absent from the snapshot for ordinary reasons: the distance clip,
            # the depth limit, or a level consumed and never replaced.
            return False
        if window.distance_ticks >= self.config.near_max_ticks:
            return False
        if window.traded < cfg.min_traded_contracts:
            return False
        if window.traded < cfg.ratio_floor * window.display_ref:
            return False
        return abs(window.size_now - window.size_start) <= (
            cfg.net_flat_fraction * window.display_ref
        )

    # -- Episode transitions --------------------------------------------------

    def _advance(
        self,
        window: _Window,
        episode: _Episode | None,
        instrument: str,
        timestamp: datetime,
        mid_price: float,
        window_seconds: float,
    ) -> None:
        if episode is None:
            # A bid below the mid that keeps absorbing is a passive buyer, so
            # the episode's direction is the side of the book it rests on. Same
            # derivation the marker path makes, and taken once, here.
            side = "SELL" if window.price > mid_price else "BUY"
            episode = _Episode(side=side, opened_at=timestamp)
            self._episodes[window.price] = episode
            phase = "OPEN"
        else:
            phase = "EXTEND"

        episode.refill_windows += 1
        episode.consumed_total += window.traded
        episode.max_ratio = max(episode.max_ratio, window.ratio)
        episode.gap_windows = 0
        episode.gap_traded = 0
        self._publish(
            window, episode, instrument, timestamp, mid_price, window_seconds, phase, ""
        )

    def _settle(
        self,
        window: _Window,
        episode: _Episode,
        instrument: str,
        timestamp: datetime,
        mid_price: float,
        window_seconds: float,
    ) -> None:
        reason = self._ending(window, episode, mid_price)
        if not reason:
            episode.gap_windows += 1
            episode.gap_traded += window.traded
            if episode.gap_windows <= self.refill_config.max_gap_windows:
                return
            reason = FADED
        self._episodes.pop(window.price, None)
        self._clips.pop(window.price, None)
        self._publish(
            window,
            episode,
            instrument,
            timestamp,
            mid_price,
            window_seconds,
            "END",
            reason,
        )

    def _ending(
        self, window: _Window, episode: _Episode, mid_price: float
    ) -> str:
        """Which of the four endings this window shows, or empty for none yet.

        How an episode ends is the trade. Consumed-through is the defender being
        overwhelmed, and the strongest break confirmation available because the
        defence that just failed was measured rather than assumed. Pulled is the
        defender stopping voluntarily, which is either a full load or an
        abandonment and is resolved downstream by what price does next.
        Price-left is the defence working, and it is the loading-to-move
        transition the whole family exists to catch.
        """
        collapsed = window.size_now <= (
            self.refill_config.collapse_fraction * max(window.size_start, 1)
        )
        eaten = (window.traded + episode.gap_traded) > 0
        far = window.distance_ticks >= self.config.near_max_ticks
        if episode.side == "BUY":
            crossed_beyond = mid_price < window.price
        else:
            crossed_beyond = mid_price > window.price
        away_defended = not crossed_beyond

        if collapsed and eaten and crossed_beyond:
            return CONSUMED_THROUGH
        if far and away_defended:
            return PRICE_LEFT
        if collapsed and not eaten:
            return PULLED
        # Eaten but the mid has not crossed yet, or anything else undecided:
        # the caller's gap tolerance gives it a window to resolve in.
        return ""

    # -- Emission -------------------------------------------------------------

    def _publish(
        self,
        window: _Window,
        episode: _Episode,
        instrument: str,
        timestamp: datetime,
        mid_price: float,
        window_seconds: float,
        phase: str,
        end_reason: str,
    ) -> None:
        mode_size, modal_share, distinct = self._clip_stats(window.price)
        event = LiquidityRefillEvent(
            instrument=instrument,
            timestamp=timestamp,
            price_level=window.price,
            side=episode.side,
            phase=phase,
            refill_windows=episode.refill_windows,
            consumed_total=episode.consumed_total,
            consumed_window=window.traded,
            display_size=window.display_ref,
            replenishment_ratio=round(window.ratio, 4),
            max_replenishment_ratio=round(episode.max_ratio, 4),
            book_oscillation=window.stacking >= 1 and window.pulling >= 1,
            stacking_count=window.stacking,
            pulling_count=window.pulling,
            modal_clip_share=modal_share,
            mode_size=mode_size,
            distinct_sizes=distinct,
            distance_ticks=window.distance_ticks,
            at_key_level=window.at_key_level,
            mid_price=mid_price,
            duration_seconds=max(
                0.0, (timestamp - episode.opened_at).total_seconds()
            ),
            end_reason=end_reason,
            near_max_ticks=self.config.near_max_ticks,
            window_seconds=window_seconds,
        )
        logger.info(
            _EVENT_KEYS[phase],
            extra={
                "instrument": instrument,
                "price_level": window.price,
                "side": episode.side,
                "refill_windows": episode.refill_windows,
                "consumed_total": episode.consumed_total,
                "consumed_window": window.traded,
                "display_size": window.display_ref,
                "replenishment_ratio": event.replenishment_ratio,
                "modal_clip_share": modal_share,
                "book_oscillation": event.book_oscillation,
                "distance_ticks": window.distance_ticks,
                "end_reason": end_reason,
            },
        )
        self.event_bus.publish_sync(event)

    def _clip_stats(self, price: float) -> tuple[int, float, int]:
        clips = self._clips.get(price)
        if not clips:
            return 0, 0.0, 0
        counts: dict[int, int] = {}
        for size in clips:
            counts[size] = counts.get(size, 0) + 1
        mode_size = max(counts, key=lambda size: counts[size])
        return mode_size, round(counts[mode_size] / len(clips), 4), len(counts)

    # -- Housekeeping ---------------------------------------------------------

    def _prune_clips(self) -> None:
        """Print sizes are kept only where an episode is open to report them."""
        for price in [p for p in self._clips if p not in self._episodes]:
            self._clips.pop(price, None)

    def _evict_oldest(self) -> None:
        limit = self.refill_config.max_tracked_levels
        while len(self._episodes) > limit:
            oldest = min(self._episodes, key=lambda p: self._episodes[p].opened_at)
            self._episodes.pop(oldest, None)
            self._clips.pop(oldest, None)

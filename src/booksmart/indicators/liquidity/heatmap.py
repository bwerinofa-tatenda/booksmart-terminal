"""Liquidity Heatmap engine — rolling frame buffer with persistent zone analytics.

Maintains a time-indexed ring buffer of depth snapshots (DepthFrames) and
coordinates two sub-components:
- LiquidityClusterer: identifies persistent support/resistance zones
- LiquidityMarker: detects liquidity marker events and regime shifts

No plotting. All output feeds the ContextEngine for signal generation.
"""

from __future__ import annotations

import logging
import time
from collections import deque
from dataclasses import dataclass
from datetime import datetime, timezone

from ...core.event_bus import EventBus
from ...core.types import LiquidityKeyLevelEvent, SignalHorizon
from .clustering import LiquidityClusterer
from .cob import CobConfig, build_cob_snapshot, cob_blocks_as_dicts, display_cob_config
from .config import HeatmapConfig
from .dynamics import LiquidityMarker

logger = logging.getLogger(__name__)

# A book baseline captured this many seconds (or more) after the absorption
# event is too stale to verdict the level — level_outcome degrades to UNKNOWN.
_BASELINE_VALIDITY_S = 90.0
_RECENT_REMOVED_LEVELS_CAP = 5
_RECENT_REMOVED_LEVELS_TTL_S = 15 * 60.0


@dataclass
class DepthFrame:
    """One retained point of the rolling window.

    Carries the CLUSTERER'S BINS, not the raw book. The window is one hour at
    10 frames per second, so retaining the raw level maps here meant holding
    36,000 full-depth books per product; that is what exhausted the WSL VM
    (docs/wedge-root-cause-corrected-2026-08-20.md). Nothing downstream reads
    the window at raw resolution: the clusterer bins on the way in, and the one
    reader that needs raw prices needs only the newest capture, which lives on
    ``LiquidityHeatmap._latest_book``.

    The bins are on the grid that was current when the frame was captured, so a
    bucket-width change discards the window rather than replaying it.
    """

    timestamp: datetime
    bid_bins: dict[float, int]
    ask_bins: dict[float, int]
    mid_price: float
    spread: float


@dataclass
class BookSnapshot:
    """The newest capture at raw price resolution, kept for exactly one frame.

    Only ``get_absorption_at_levels`` reads this, and only ever the latest, so
    it is a single object rather than a field on every retained frame.
    """

    bid_levels: dict[float, int]
    ask_levels: dict[float, int]
    bid_order_counts: dict[float, int]
    ask_order_counts: dict[float, int]


class LiquidityHeatmap:
    """Continuous liquidity analytics via a rolling depth-frame buffer."""

    def __init__(
        self,
        event_bus: EventBus,
        config: HeatmapConfig | None = None,
        *,
        instrument: str,
        volume_profile=None,
        cob_config: "CobConfig | None" = None,
    ) -> None:
        self.event_bus = event_bus
        if config is None:
            raise ValueError(
                "LiquidityHeatmap requires an explicit HeatmapConfig "
                "(resolve from the product template before construction; "
                "no silent gold preset)"
            )
        self.config = config
        self._volume_profile = volume_profile
        if not instrument:
            raise ValueError(
                "LiquidityHeatmap requires a non-empty instrument symbol "
                "(resolve via ActiveInstrumentProvider before construction)"
            )
        self.instrument = instrument

        self._frames: deque[DepthFrame] = deque(maxlen=self.config.max_frames)
        self._latest_book: BookSnapshot | None = None
        self._clusterer = LiquidityClusterer(self.config)
        self._marker = LiquidityMarker(self.config, event_bus)

        self._frame_interval_s = self.config.frame_interval_ms / 1000.0
        self._last_capture_mono: float = 0.0

        self._cluster_refresh_every = max(1, 1000 // self.config.frame_interval_ms)
        self._frames_since_refresh: int = 0

        self._known_key_levels: list[dict] = []
        self._known_key_level_prices: set[float] = set()
        self._known_resting_prices: set[float] = set()
        self._known_resting_roles: dict[float, str] = {}
        self._level_removed_miss_counts: dict[float, int] = {}
        self._recent_removed_levels: deque[dict] = deque(maxlen=_RECENT_REMOVED_LEVELS_CAP)
        self._last_mid_price: float | None = None
        # Historical hi/lo fusion candidates (tag, price), refreshed off the hot
        # path by main.py. An identity-stable list so the clusterer cache stays
        # warm between provider refreshes.
        self._historical_candidates: list[tuple[str, float]] = []
        self._order_book = None
        # Council #12: a template-built CobConfig (ES/NQ carry a full cob section)
        # is injected whole; GC (no cob section → cob_config=None) keeps the
        # heatmap-derived construction so the COB ladder stays byte-identical.
        if cob_config is not None:
            self._cob_config = cob_config
        else:
            self._cob_config = CobConfig(
                block_min_size=self.config.block_min_size,
                verified_band_dollars=self.config.verified_band_dollars,
            )
        self._absorption_baselines: dict[tuple[float, str], tuple[int, datetime, str]] = {}

        logger.info(
            "LiquidityHeatmap ready: instrument=%s frame=%dms buffer=%dmin cluster=%dticks",
            instrument,
            self.config.frame_interval_ms,
            self.config.buffer_minutes,
            self.config.cluster_ticks,
        )

    def reset(self, new_instrument: str | None = None) -> None:
        if new_instrument is not None:
            self.instrument = new_instrument
        self._frames.clear()
        self._latest_book = None
        self._clusterer = LiquidityClusterer(self.config)
        self._marker = LiquidityMarker(self.config, self.event_bus)
        self._last_capture_mono = 0.0
        self._frames_since_refresh = 0
        self._known_key_levels = []
        self._known_key_level_prices.clear()
        self._known_resting_prices.clear()
        self._known_resting_roles.clear()
        self._level_removed_miss_counts.clear()
        self._recent_removed_levels.clear()
        self._last_mid_price = None
        self._historical_candidates = []
        self._order_book = None
        self._absorption_baselines.clear()
        logger.info("LiquidityHeatmap reset: instrument=%s", self.instrument)

    def reset_session(self) -> None:
        self._marker.reset_session()

    def reset_daily(self) -> None:
        """CME session-boundary reset: clear rolling frames/stats but preserve
        the 8h hourly checkpoints so multi-hour shelves survive the boundary.
        """
        self._frames.clear()
        self._latest_book = None
        self._clusterer.reset_stats_preserving_checkpoints()
        self._marker.reset_session()
        self._known_key_levels = []
        self._known_key_level_prices.clear()
        self._known_resting_prices.clear()
        self._known_resting_roles.clear()
        self._level_removed_miss_counts.clear()
        self._recent_removed_levels.clear()
        self._historical_candidates = []
        self._frames_since_refresh = 0
        logger.info("LiquidityHeatmap daily reset (CME boundary): instrument=%s", self.instrument)

    # ── Feed Integration ─────────────────────────────────────────────────────

    def on_mbo_event(self, action: str) -> None:
        self._marker.on_mbo_event(action)

    def on_trade(self, ev) -> None:
        """Forward a print so the marker can tell a consumed level from a cancelled one.

        This is the only path by which the tape reaches the marker: everything
        else arriving here is book state.
        """
        self._marker.on_trade(ev)

    def on_book_update(self, order_book, timestamp: datetime) -> None:
        """Capture one depth frame, stamped by the event that caused it.

        The stamp is required rather than defaulted to the cached BBO clock.
        That clock freezes whenever level 1 holds both its price and its size
        while deeper levels migrate, which is the shape of accumulation, and it
        published a zero-second regime window beside a confident label (D505 C1).
        """
        self._order_book = order_book

        now_mono = time.monotonic()
        if now_mono - self._last_capture_mono < self._frame_interval_s:
            return
        self._last_capture_mono = now_mono

        bbo = order_book.get_bbo()
        if bbo is None or bbo.bid <= 0 or bbo.ask <= 0:
            return

        depth = order_book.get_depth(n_levels=self.config.depth_levels)
        mid_price = (bbo.bid + bbo.ask) / 2.0
        spread = bbo.ask - bbo.bid

        self._last_mid_price = mid_price

        bid_levels = {lv.price: lv.total_size for lv in depth.get("bids", [])}
        ask_levels = {lv.price: lv.total_size for lv in depth.get("asks", [])}
        bid_order_counts = {lv.price: lv.order_count for lv in depth.get("bids", [])}
        ask_order_counts = {lv.price: lv.order_count for lv in depth.get("asks", [])}
        bid_levels, ask_levels, bid_order_counts, ask_order_counts = self._apply_distance_clip(
            bid_levels, ask_levels, bid_order_counts, ask_order_counts, mid_price,
        )
        if not bid_levels and not ask_levels:
            return

        self._latest_book = BookSnapshot(
            bid_levels=bid_levels,
            ask_levels=ask_levels,
            bid_order_counts=bid_order_counts,
            ask_order_counts=ask_order_counts,
        )

        # Evict before adding: the clusterer's counts are a window, and adding
        # first would let the ring overflow past maxlen unrecorded.
        if len(self._frames) == self._frames.maxlen:
            old = self._frames[0]
            self._clusterer.remove_binned_frame(old.bid_bins, old.ask_bins)

        bid_bins, ask_bins = self._clusterer.add_frame(bid_levels, ask_levels, timestamp)
        self._frames.append(
            DepthFrame(
                timestamp=timestamp,
                bid_bins=bid_bins,
                ask_bins=ask_bins,
                mid_price=mid_price,
                spread=spread,
            )
        )

        self._frames_since_refresh += 1
        if self._frames_since_refresh >= self._cluster_refresh_every:
            self._refresh_key_levels(mid_price, timestamp)
            self._frames_since_refresh = 0

        self._marker.on_frame(
            bid_levels, ask_levels, mid_price, timestamp,
            self._known_key_levels, self.instrument,
        )

    def _book_levels(self) -> list[tuple[float, str, int, float]] | None:
        if self._order_book is None:
            return None
        return self._order_book.get_resting_levels()

    def _refresh_key_levels(self, mid_price: float, timestamp: datetime) -> None:
        self._clusterer.maybe_record_hourly_checkpoint(timestamp.hour)

        levels = self._clusterer.compute_key_levels(
            mid_price,
            volume_profile=self._volume_profile,
            book_levels=self._book_levels(),
            refresh_swept_grace=True,
            extra_candidates=self._historical_candidates,
        )
        # Events fire only for resting/confluence levels — structure VA edges
        # drift bin-to-bin intraday and would spam NEW_LEVEL/LEVEL_REMOVED.
        resting = [lv for lv in levels if lv.get("level_type") in ("resting", "confluence")]
        resting_prices = {lv["price_zone"] for lv in resting}
        resting_roles = {lv["price_zone"]: lv.get("role", "unknown") for lv in resting}

        known_or_pending = self._known_resting_prices | set(self._level_removed_miss_counts)
        new_prices = resting_prices - known_or_pending
        missing_prices = (self._known_resting_prices | set(self._level_removed_miss_counts)) - (
            resting_prices
        )

        buffer_seconds = self.config.buffer_minutes * 60.0
        sample_count = len(self._frames)
        for lv in resting:
            if lv["price_zone"] in new_prices:
                self.event_bus.publish_sync(
                    LiquidityKeyLevelEvent(
                        instrument=self.instrument,
                        timestamp=timestamp,
                        price_zone=lv["price_zone"],
                        zone_width_ticks=lv["zone_width_ticks"],
                        avg_volume=lv["avg_volume"],
                        role=lv["role"],
                        event_type="NEW_LEVEL",
                        persistence_pct=lv["persistence_pct"],
                        distance_ticks=lv.get("distance_ticks", 0),
                        bucket_start=lv.get("bucket_start"),
                        bucket_end=lv.get("bucket_end"),
                        signal_horizon=SignalHorizon.STRUCTURAL,
                        window_seconds=buffer_seconds,
                        sample_count=sample_count,
                    )
                )

        for price in resting_prices:
            self._level_removed_miss_counts.pop(price, None)

        removed_after_misses: list[float] = []
        hysteresis = max(1, self.config.level_removed_hysteresis)
        for price in missing_prices:
            misses = self._level_removed_miss_counts.get(price, 0) + 1
            if misses >= hysteresis:
                removed_after_misses.append(price)
                self._level_removed_miss_counts.pop(price, None)
            else:
                self._level_removed_miss_counts[price] = misses

        for price in removed_after_misses:
            role = self._known_resting_roles.get(price, "unknown")
            swept = self._clusterer.is_swept_bin(price)
            self._record_recent_removed_level(price, role, timestamp, swept)
            self.event_bus.publish_sync(
                LiquidityKeyLevelEvent(
                    instrument=self.instrument,
                    timestamp=timestamp,
                    price_zone=price,
                    zone_width_ticks=self.config.cluster_ticks,
                    avg_volume=0,
                    role=role,
                    event_type="LEVEL_REMOVED",
                    persistence_pct=0.0,
                    distance_ticks=0,
                    signal_horizon=SignalHorizon.STRUCTURAL,
                    window_seconds=buffer_seconds,
                    sample_count=sample_count,
                )
            )
            self._known_resting_roles.pop(price, None)

        # marker at_key_level matching keys off the FULL fused list so markers
        # at POC/structure levels still flag at_key_level=True
        self._known_key_levels = levels
        self._known_key_level_prices = {lv["price_zone"] for lv in levels}
        self._known_resting_prices = resting_prices
        self._known_resting_roles.update(resting_roles)

    def _apply_distance_clip(
        self,
        bid_levels: dict[float, int],
        ask_levels: dict[float, int],
        bid_order_counts: dict[float, int],
        ask_order_counts: dict[float, int],
        mid_price: float,
    ) -> tuple[dict[float, int], dict[float, int], dict[float, int], dict[float, int]]:
        range_dollars = self.config.distance_clip_dollars
        if range_dollars <= 0:
            return bid_levels, ask_levels, bid_order_counts, ask_order_counts

        lower = mid_price - range_dollars
        upper = mid_price + range_dollars

        bid_levels = {p: s for p, s in bid_levels.items() if lower <= p <= upper}
        ask_levels = {p: s for p, s in ask_levels.items() if lower <= p <= upper}
        bid_order_counts = {p: c for p, c in bid_order_counts.items() if lower <= p <= upper}
        ask_order_counts = {p: c for p, c in ask_order_counts.items() if lower <= p <= upper}
        return bid_levels, ask_levels, bid_order_counts, ask_order_counts

    def set_historical_candidates(self, candidates: list[tuple[str, float]]) -> None:
        """Replace the historical hi/lo fusion candidates.

        Called off the hot path (startup, session-group boundary, ~6h fallback,
        and reset paths). The list is passed by reference into every clusterer
        ``compute_*`` call, so its identity stays stable until the next refresh —
        keeping the clusterer cache warm between provider recomputes.
        """
        self._historical_candidates = candidates

    def set_cluster_ticks(self, cluster_ticks: int) -> bool:
        new_ticks = max(1, int(cluster_ticks))
        if new_ticks == self.config.cluster_ticks:
            return False

        self.config.cluster_ticks = new_ticks
        # A profile that names its own tick count is not on this grid, so a
        # bucket width typed into the Telegram key-levels thread must not clear
        # its session. A profile that does not still follows, which is the
        # shipped state for every product whose template names no count.
        if self._volume_profile is not None and not self._volume_profile.owns_bin_size:
            self._volume_profile.set_bin_size(new_ticks * self.config.tick_size)
        # The window is discarded rather than replayed. Retained frames hold
        # bins on the OLD grid, and feeding those to a clusterer built on the
        # new one corrupts it silently: a bin price that misses ``_bins`` is
        # skipped, and one that coincides decrements a bin it never contributed
        # to. Neither raises and neither logs. So the window cold-starts, and
        # the cost is bounded by min_persistence_frames rather than by
        # max_frames: at the shipped 300 frames and 100 ms that is 30 seconds
        # of capture, not the hour the buffer holds.
        self._frames.clear()
        self._latest_book = None
        self._clusterer = LiquidityClusterer(self.config)
        self._known_key_levels = []
        self._known_key_level_prices = set()
        self._known_resting_prices = set()
        self._known_resting_roles = {}
        self._level_removed_miss_counts = {}
        self._frames_since_refresh = 0

        logger.info(
            "LiquidityHeatmap key-level bin width updated: %d ticks (%.2f); "
            "window cleared, rebuilding from live capture",
            new_ticks, new_ticks * self.config.tick_size,
        )
        return True

    # ── ContextEngine API ────────────────────────────────────────────────────

    def _record_recent_removed_level(
        self, price: float, role: str, timestamp: datetime, swept: bool,
    ) -> None:
        self._prune_recent_removed_levels(timestamp)
        self._recent_removed_levels.append(
            {"price": price, "role": role, "ts": timestamp, "swept": swept}
        )

    def _recent_removed_reference_time(self) -> datetime:
        if self._frames:
            return self._frames[-1].timestamp
        if self._recent_removed_levels:
            return max(record["ts"] for record in self._recent_removed_levels)
        return datetime.now(timezone.utc)

    def _prune_recent_removed_levels(self, reference: datetime) -> None:
        kept = deque(maxlen=_RECENT_REMOVED_LEVELS_CAP)
        for record in self._recent_removed_levels:
            age_s = (reference - record["ts"]).total_seconds()
            if age_s <= _RECENT_REMOVED_LEVELS_TTL_S:
                kept.append(record)
        self._recent_removed_levels = kept

    def _recent_removed_levels_summary(self) -> list[dict]:
        reference = self._recent_removed_reference_time()
        self._prune_recent_removed_levels(reference)
        rows: list[dict] = []
        for record in reversed(self._recent_removed_levels):
            age_s = max(0.0, (reference - record["ts"]).total_seconds())
            rows.append(
                {
                    "price": record["price"],
                    "role": record["role"],
                    "swept": record["swept"],
                    "age_s": round(age_s, 1),
                }
            )
        return rows

    async def get_key_levels(self, instrument: str) -> list[dict]:
        if not self._frames:
            return []
        return self._clusterer.compute_key_levels(
            self._frames[-1].mid_price,
            volume_profile=self._volume_profile,
            book_levels=self._book_levels(),
            extra_candidates=self._historical_candidates,
        )

    async def get_liquidity_targets(self, instrument: str) -> list[dict]:
        if not self._frames:
            return []
        return self._clusterer.compute_targets(
            self._frames[-1].mid_price,
            volume_profile=self._volume_profile,
            book_levels=self._book_levels(),
            extra_candidates=self._historical_candidates,
        )

    def get_cob_context(self) -> dict:
        """Return the live COB mid and resting blocks for the AI context.

        Runs in the context-build path and must never raise: any failure to
        build the snapshot degrades to the empty shape ``{"mid": None,
        "blocks": []}``.
        """
        if self._order_book is None:
            return {"mid": None, "blocks": []}
        try:
            snapshot = build_cob_snapshot(self._order_book, self._cob_config)
        except Exception:
            logger.debug("get_cob_context: snapshot build failed", exc_info=True)
            return {"mid": None, "blocks": []}
        return {
            "mid": snapshot.mid if snapshot else None,
            "blocks": cob_blocks_as_dicts(snapshot),
        }

    def get_cob_snapshot(self):
        """Return the full live :class:`CobSnapshot` (ladder rows + blocks).

        Used by the frontend v2 COB_SNAPSHOT loop, which needs the binned
        ladder that ``get_cob_context`` drops. Builds through
        ``display_cob_config`` so the column carries the whole book and the
        chart's own gear is the only size floor (D483, D612). Returns
        ``None`` on an empty book or any build failure — never raises.
        """
        if self._order_book is None:
            return None
        try:
            snapshot = build_cob_snapshot(
                self._order_book, display_cob_config(self._cob_config)
            )
            if snapshot is not None:
                snapshot.signal_block_min_size = self._cob_config.block_min_size
            return snapshot
        except Exception:
            logger.debug("get_cob_snapshot: snapshot build failed", exc_info=True)
            return None

    async def get_dynamics_summary(self, instrument: str) -> dict:
        return self._marker.get_summary()

    @staticmethod
    def _parse_event_ts(raw) -> datetime | None:
        """Parse an absorption event's ISO timestamp to a tz-aware UTC datetime.

        Returns None when the value is missing or unparseable. Naive parses are
        assumed UTC so age subtraction against a tz-aware capture never raises.
        """
        if not isinstance(raw, str) or not raw:
            return None
        try:
            ts = datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except ValueError:
            return None
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        return ts

    @staticmethod
    def _resolve_absorption_defender_side(ab: dict, level: dict) -> str:
        side = str(ab.get("side", "")).upper()
        if side == "BUY":
            return "SELL"
        if side == "SELL":
            return "BUY"

        role = str(level.get("role", "")).lower()
        if role == "resistance" or level.get("above_price") is True:
            return "SELL"
        return "BUY"

    @staticmethod
    def _side_sum_within_bin(levels: dict[float, int], price_zone: float, bin_half: float) -> int:
        return sum(v for p, v in levels.items() if abs(p - price_zone) <= bin_half)

    async def get_absorption_at_levels(
        self, instrument: str, absorption_events: list[dict]
    ) -> list[dict]:
        """Cross-reference recent absorption events with key liquidity levels.

        The resting-volume baseline for each event is captured at FIRST
        cross-reference (when the event's price first lands near a key level)
        and reused on later calls — it is the volume at that first look, not at
        the absorption instant. ``baseline_age_seconds`` reports how long after
        the event that capture happened; when it exceeds ``_BASELINE_VALIDITY_S``
        (or the event timestamp is missing/unparseable), the book verdict is
        unreliable and ``level_outcome`` degrades to ``UNKNOWN``.

        On the current MBP-only feed, order counts are synthetic: one order per
        populated price level. ``vol_per_order``/``volume_per_order`` and
        ``defender_type`` are therefore concentration proxies, not true
        per-order measurements.
        """
        if not self._frames or self._latest_book is None or not absorption_events:
            return []

        latest = self._frames[-1]
        # Raw prices, and only the newest capture: the retained window is
        # binned, which is too coarse to verdict a level held or broken.
        book = self._latest_book
        captured_at = latest.timestamp or datetime.now(timezone.utc)
        key_levels = self._clusterer.get_absorption_match_levels(
            latest.mid_price,
            volume_profile=self._volume_profile,
            book_levels=self._book_levels(),
            extra_candidates=self._historical_candidates,
        )
        if not key_levels:
            return []

        current_keys = set()
        for ab in absorption_events:
            ab_price = ab.get("price_level")
            if ab_price:
                current_keys.add((ab_price, ab.get("timestamp", "")))
        stale = [k for k in self._absorption_baselines if k not in current_keys]
        for k in stale:
            del self._absorption_baselines[k]

        proximity = self.config.absorption_proximity_ticks * self.config.tick_size
        bin_half = self.config.cluster_ticks * self.config.tick_size / 2.0

        results = []
        for ab in absorption_events:
            ab_price = ab.get("price_level")
            if not ab_price:
                continue

            best_level = None
            best_dist = float("inf")
            for lv in key_levels:
                dist = abs(ab_price - lv["price_zone"])
                if dist <= proximity and dist < best_dist:
                    best_dist = dist
                    best_level = lv

            if best_level is None:
                continue

            ab_key = (ab_price, ab.get("timestamp", ""))
            if ab_key not in self._absorption_baselines:
                defender_side = self._resolve_absorption_defender_side(ab, best_level)
                defender_levels = (
                    book.bid_levels if defender_side == "BUY" else book.ask_levels
                )
                current_vol = self._side_sum_within_bin(
                    defender_levels, best_level["price_zone"], bin_half
                )
                self._absorption_baselines[ab_key] = (
                    current_vol, captured_at, defender_side,
                )
            baseline, baseline_captured_at, defender_side = self._absorption_baselines[ab_key]

            defender_levels = book.bid_levels if defender_side == "BUY" else book.ask_levels
            current_vol = self._side_sum_within_bin(
                defender_levels, best_level["price_zone"], bin_half
            )

            event_ts = self._parse_event_ts(ab.get("timestamp"))
            if event_ts is None:
                baseline_age_seconds = None
            else:
                baseline_age_seconds = (baseline_captured_at - event_ts).total_seconds()

            defender_order_counts = (
                book.bid_order_counts if defender_side == "BUY" else book.ask_order_counts
            )
            order_count_at_level = self._side_sum_within_bin(
                defender_order_counts, best_level["price_zone"], bin_half
            )
            vol_per_order = current_vol / order_count_at_level if order_count_at_level > 0 else 0.0
            defender_type = (
                "institutional" if vol_per_order > 20.0 and order_count_at_level < 5 else "retail"
            )

            level_swept = bool(best_level.get("swept", False))
            if baseline_age_seconds is None or baseline_age_seconds > _BASELINE_VALIDITY_S:
                level_outcome = "UNKNOWN"
            elif level_swept and current_vol <= 0:
                level_outcome = "BROKEN"
            else:
                level_outcome = "HELD" if current_vol >= baseline * 0.5 else "BROKEN"

            results.append(
                {
                    "price_level": ab_price,
                    "absorption_volume": ab.get("volume", 0),
                    "side": ab.get("side", ""),
                    "level_role": best_level["role"],
                    "level_price_zone": best_level["price_zone"],
                    "level_avg_volume": best_level["avg_volume"],
                    "level_persistence_pct": best_level["persistence_pct"],
                    "level_swept": level_swept,
                    "current_volume_at_level": current_vol,
                    "resting_volume_at_start": baseline,
                    "baseline_age_seconds": (
                        None if baseline_age_seconds is None
                        else round(baseline_age_seconds, 1)
                    ),
                    "outcome": ab.get("outcome", "HELD"),
                    "level_outcome": level_outcome,
                    "displacement_ticks": ab.get("displacement_ticks"),
                    "distance_to_level_ticks": round(best_dist / self.config.tick_size, 1),
                    "order_count_at_level": order_count_at_level,
                    "volume_per_order": round(vol_per_order, 1),
                    "defender_type": defender_type,
                    "volume_delta_ratio": ab.get("volume_delta_ratio", 0.0),
                    "detection_method": ab.get("detection_method", ""),
                    "timestamp": ab.get("timestamp", ""),
                }
            )

        return results

    async def get_heatmap_summary(self, instrument: str) -> dict:
        key_levels = await self.get_key_levels(instrument)
        targets = await self.get_liquidity_targets(instrument)
        dynamics = await self.get_dynamics_summary(instrument)

        return {
            "key_levels": key_levels,
            "targets": targets,
            "dynamics": dynamics,
            "regime": {
                "regime": dynamics.get("regime", "UNKNOWN"),
                "regime_confidence": dynamics.get("regime_confidence", 0.0),
                "resting_depth_ratio": dynamics.get("resting_depth_ratio", 0.0),
                "near_resting_depth_ratio": dynamics.get("near_resting_depth_ratio", 0.0),
            },
            "frame_count": len(self._frames),
            "recent_removed_levels": self._recent_removed_levels_summary(),
        }

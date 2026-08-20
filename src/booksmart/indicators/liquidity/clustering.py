"""Persistent liquidity zone detection via price binning and incremental statistics.

Maintains per-bin running stats as frames flow through the ring buffer.
Never does a full O(N) recompute — all updates are O(active_levels).
"""

from __future__ import annotations

import logging
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from typing import TYPE_CHECKING

from .config import HeatmapConfig

if TYPE_CHECKING:
    from ..volume_profile.tracker import VolumeProfileTracker

logger = logging.getLogger(__name__)

_TrendFrame = tuple[dict[float, int], dict[float, int]]
_GraceKey = tuple[float, bool]


@dataclass
class BinStats:
    """Running statistics for a single price cluster bin."""

    bin_price: float

    # Bid side
    bid_count: int = 0  # Number of frames where bid volume > 0 at this bin
    bid_sum: int = 0  # Cumulative bid volume across all populated frames
    bid_max: int = 0  # Peak bid volume seen in any single frame

    # Ask side
    ask_count: int = 0
    ask_sum: int = 0
    ask_max: int = 0

    # Latest frame volume (current resting contracts)
    last_bid_volume: int = 0
    last_ask_volume: int = 0

    # Recent frame volumes used only for membership/score smoothing.
    bid_membership_history: deque[int] = field(default_factory=deque)
    ask_membership_history: deque[int] = field(default_factory=deque)

    @property
    def avg_bid_volume(self) -> float:
        return self.bid_sum / self.bid_count if self.bid_count > 0 else 0.0

    @property
    def avg_ask_volume(self) -> float:
        return self.ask_sum / self.ask_count if self.ask_count > 0 else 0.0

    @property
    def avg_total_volume(self) -> float:
        return self.avg_bid_volume + self.avg_ask_volume

    @property
    def smoothed_bid_volume(self) -> float:
        if not self.bid_membership_history:
            return 0.0
        return sum(self.bid_membership_history) / len(self.bid_membership_history)

    @property
    def smoothed_ask_volume(self) -> float:
        if not self.ask_membership_history:
            return 0.0
        return sum(self.ask_membership_history) / len(self.ask_membership_history)


class LiquidityClusterer:
    """Detects persistent liquidity zones from a rolling frame buffer.

    Algorithm:
    1. Bin prices into cluster_ticks-wide buckets.
    2. Maintain incremental per-bin statistics (BinStats) as frames enter/exit
       the ring buffer — O(levels) per update, not O(frames).
    3. Qualify bins by persistence+volume OR a single large resting block.
    4. Score on RESTING side-relevant volume weighted by persistence and 8h.
    5. Fuse Volume Profile structure (POC/VAH/VAL/HVN/prior-day) as candidates.
    6. Role: above mid_price = resistance, below = support.
    7. Tag distance from mid-price: near / medium / far.
    8. Trend: compare recent half vs older half of trend window.
    """

    def __init__(self, config: HeatmapConfig) -> None:
        self.config = config
        self._bin_size = config.cluster_ticks * config.tick_size
        self._membership_smooth_frames = max(1, config.membership_smooth_frames)
        self._bins: dict[float, BinStats] = {}
        self._total_frames: int = 0

        # 8h persistence: hourly checkpoints of qualified bin prices
        self._hourly_checkpoints: deque[set[float]] = deque(maxlen=8)
        self._last_checkpoint_hour: int | None = None

        # Trend detection: binned frames plus O(1) per-bin older/recent sums.
        self._trend_window_size = max(1, config.trend_shift_lookback_frames)
        self._trend_frames: deque[_TrendFrame] = deque()
        self._trend_older_frames: deque[_TrendFrame] = deque()
        self._trend_recent_frames: deque[_TrendFrame] = deque()
        self._trend_older_sums: dict[float, int] = {}
        self._trend_recent_sums: dict[float, int] = {}

        # Cache to avoid recomputing on every call between updates
        self._cached_levels: list[dict] = []
        self._cached_visible_persistence_levels: dict[_GraceKey, dict] = {}
        self._cache_valid: bool = False
        # Last extra (historical hi/lo) candidate set fused into the cache. The
        # provider hands an identity-stable list between refreshes, so this only
        # changes when the provider actually recomputes — the cache stays warm
        # frame-to-frame. Stored as a tuple snapshot for value comparison.
        self._last_extra_candidates: tuple[tuple[str, float], ...] = ()

        # Absorption-only swept-level grace. Key is (bin_price, above_price).
        self._last_visible_persistence_levels: dict[_GraceKey, dict] = {}
        self._swept_grace_levels: dict[_GraceKey, tuple[dict, int]] = {}

    # ── Frame lifecycle ───────────────────────────────────────────────────────

    def add_frame(
        self,
        bid_levels: dict[float, int],
        ask_levels: dict[float, int],
        timestamp: datetime,
    ) -> tuple[dict[float, int], dict[float, int]]:
        """Incorporate a new frame into bin statistics.

        Returns the binned frame it applied. The caller retains that instead of
        the raw level maps, and hands it back to ``remove_binned_frame`` on
        eviction, so the raw book is never kept alive for the length of the ring
        buffer.
        """
        self._total_frames += 1
        self._cache_valid = False

        bid_bins = self._aggregate_to_bins(bid_levels)
        ask_bins = self._aggregate_to_bins(ask_levels)

        for bin_p, vol in bid_bins.items():
            stats = self._get_or_create(bin_p)
            stats.bid_count += 1
            stats.bid_sum += vol
            stats.last_bid_volume = vol
            stats.bid_membership_history.append(vol)
            if vol > stats.bid_max:
                stats.bid_max = vol

        for bin_p, vol in ask_bins.items():
            stats = self._get_or_create(bin_p)
            stats.ask_count += 1
            stats.ask_sum += vol
            stats.last_ask_volume = vol
            stats.ask_membership_history.append(vol)
            if vol > stats.ask_max:
                stats.ask_max = vol

        # Reset stale side volumes for bins not in current frame
        for bin_p, stats in self._bins.items():
            if bin_p not in bid_bins:
                stats.last_bid_volume = 0
                stats.bid_membership_history.append(0)
            if bin_p not in ask_bins:
                stats.last_ask_volume = 0
                stats.ask_membership_history.append(0)

        self._append_trend_frame((bid_bins, ask_bins))
        return bid_bins, ask_bins

    def remove_binned_frame(
        self,
        bid_bins: dict[float, int],
        ask_bins: dict[float, int],
    ) -> None:
        """Remove an expired frame when it falls off the ring buffer.

        Takes the bins ``add_frame`` returned, not raw levels. The two are not
        interchangeable and the difference is silent: a bin price subtracted
        from a clusterer on a different grid either misses ``self._bins`` and is
        skipped, or coincides with a real bin and decrements the wrong one. The
        parameter name is the guard, so do not add a raw-level path back.
        """
        self._cache_valid = False
        total_frames_before = self._total_frames
        remove_from_history = total_frames_before <= self._membership_smooth_frames
        self._total_frames = max(0, self._total_frames - 1)

        for bin_p, vol in bid_bins.items():
            if bin_p not in self._bins:
                continue
            stats = self._bins[bin_p]
            stats.bid_count = max(0, stats.bid_count - 1)
            stats.bid_sum = max(0, stats.bid_sum - vol)

        for bin_p, vol in ask_bins.items():
            if bin_p not in self._bins:
                continue
            stats = self._bins[bin_p]
            stats.ask_count = max(0, stats.ask_count - 1)
            stats.ask_sum = max(0, stats.ask_sum - vol)

        if remove_from_history:
            for stats in self._bins.values():
                if len(stats.bid_membership_history) == total_frames_before:
                    stats.bid_membership_history.popleft()
                if len(stats.ask_membership_history) == total_frames_before:
                    stats.ask_membership_history.popleft()

        # Prune empty bins to keep dict lean
        empty = [p for p, s in self._bins.items() if s.bid_count == 0 and s.ask_count == 0]
        for p in empty:
            del self._bins[p]

    # ── Public analytics ──────────────────────────────────────────────────────

    def compute_key_levels(
        self,
        mid_price: float,
        volume_profile: "VolumeProfileTracker | None" = None,
        book_levels: list[tuple[float, str, int, float]] | None = None,
        *,
        refresh_swept_grace: bool = False,
        extra_candidates: list[tuple[str, float]] | None = None,
    ) -> list[dict]:
        """Compute current key support/resistance levels.

        Ranks levels on RESTING side-relevant volume weighted by persistence
        and 8h durability — traded volume no longer feeds the score. Volume
        Profile structure (POC/VAH/VAL/HVN/prior-day) is fused as first-class
        candidates with confluence tags. ``extra_candidates`` are additional
        ``(tag, price)`` fusion candidates (historical hi/lo levels) that inherit
        bin-snapping, merge, confluence-promotion, and the structure tail for
        free. Role is determined by position relative to mid_price (above =
        resistance, below = support). Returns the top ``top_n_per_side``
        resting/confluence levels per side, then structure-only levels appended
        in distance order.
        """
        # Invalidate the cache only when the extra-candidate SET changes — the
        # provider hands an identity-stable list between refreshes so the common
        # frame-to-frame case leaves the cache warm (R3).
        extra_snapshot = tuple(extra_candidates) if extra_candidates else ()
        if extra_snapshot != self._last_extra_candidates:
            self._cache_valid = False
            self._last_extra_candidates = extra_snapshot

        if self._cache_valid and self._cached_levels:
            if refresh_swept_grace:
                self._sync_swept_grace(self._cached_visible_persistence_levels)
            return self._enrich_distances(self._cached_levels, mid_price)

        if self._total_frames < 10:
            return []

        book_agg = self._aggregate_book_levels(book_levels)

        qualified, visible_persist = self._qualified_resting_levels(
            mid_price,
            volume_profile=volume_profile,
            book_agg=book_agg,
        )
        self._cached_visible_persistence_levels = dict(visible_persist)
        if refresh_swept_grace:
            self._sync_swept_grace(visible_persist)

        # Per-side top-N selection on the resting/confluence universe
        above = sorted(
            (lv for lv in qualified if lv["above_price"]),
            key=lambda x: -x["score"],
        )[: self.config.top_n_per_side]
        below = sorted(
            (lv for lv in qualified if not lv["above_price"]),
            key=lambda x: -x["score"],
        )[: self.config.top_n_per_side]
        resting_levels = above + below
        selected_bins = {lv["price_zone"] for lv in resting_levels}
        qualified_by_bin = {lv["price_zone"]: lv for lv in qualified}

        structure_levels = self._fuse_volume_profile(
            volume_profile, mid_price, resting_levels, selected_bins, qualified_by_bin,
            extra_candidates=extra_candidates,
        )

        resting_levels.sort(key=lambda x: -x["score"])
        levels = resting_levels + structure_levels

        self._cached_levels = levels
        self._cache_valid = True

        return self._enrich_distances(levels, mid_price)

    def get_absorption_match_levels(
        self,
        mid_price: float,
        volume_profile: "VolumeProfileTracker | None" = None,
        book_levels: list[tuple[float, str, int, float]] | None = None,
        *,
        extra_candidates: list[tuple[str, float]] | None = None,
    ) -> list[dict]:
        """Return uncapped qualified levels plus swept-grace levels for absorption.

        This accessor deliberately bypasses the published top-N list. Swept
        entries are persistence-qualified levels from the prior refresh whose
        current side-relevant resting volume has printed to zero; they remain
        matchable for ``absorption_match_grace_refreshes`` refreshes only here.
        ``extra_candidates`` is accepted for call-site uniformity; absorption
        matching tracks live resting/swept liquidity only, so naked historical
        hi/lo levels never enter this universe.
        """
        if self._total_frames < 10:
            return []

        book_agg = self._aggregate_book_levels(book_levels)
        levels, _ = self._qualified_resting_levels(
            mid_price,
            volume_profile=volume_profile,
            book_agg=book_agg,
            include_swept_flag=True,
        )

        current_keys = {(lv["price_zone"], lv["above_price"]) for lv in levels}
        for key, (level, remaining) in self._swept_grace_levels.items():
            if remaining <= 0 or key in current_keys:
                continue
            swept = dict(level)
            swept["swept"] = True
            levels.append(swept)

        return self._enrich_distances(levels, mid_price)

    def is_swept_bin(self, price: float) -> bool:
        bin_p = self._round_to_bin(price)
        return any(
            key[0] == bin_p and remaining > 0
            for key, (_, remaining) in self._swept_grace_levels.items()
        )

    def compute_targets(
        self,
        mid_price: float,
        volume_profile: "VolumeProfileTracker | None" = None,
        book_levels: list[tuple[float, str, int, float]] | None = None,
        *,
        extra_candidates: list[tuple[str, float]] | None = None,
    ) -> list[dict]:
        """Return high-liquidity zones away from price — take-profit magnets.

        "Away" means medium or far distance, plus a near-band exception for a
        block-flagged level at least ``tier_min_t1_distance_ticks`` away (a
        qualified block may claim T1 inside $10). Sorted by distance ascending
        so the nearest target comes first (T1, T2, T3...).
        """
        all_levels = self.compute_key_levels(
            mid_price, volume_profile, book_levels, extra_candidates=extra_candidates
        )
        targets = [
            lv
            for lv in all_levels
            if lv.get("distance_category") in ("medium", "far")
            or (
                lv.get("block_flag")
                and lv.get("distance_ticks", 0) >= self.config.tier_min_t1_distance_ticks
            )
        ]
        targets.sort(key=lambda x: x["distance_ticks"])
        return targets

    # ── 8h persistence ─────────────────────────────────────────────────────────

    def maybe_record_hourly_checkpoint(self, current_hour: int) -> None:
        """Record an hourly checkpoint if the hour has changed."""
        if self._last_checkpoint_hour is None:
            self._last_checkpoint_hour = current_hour
        elif current_hour != self._last_checkpoint_hour:
            self.record_hourly_checkpoint()
            self._last_checkpoint_hour = current_hour

    def record_hourly_checkpoint(self) -> None:
        """Capture the current set of qualified bin prices as an hourly checkpoint."""
        if self._total_frames < 10:
            return
        qualified: set[float] = set()
        for bin_p, stats in self._bins.items():
            persistence = self._persistence(stats)
            avg_vol = stats.avg_total_volume
            if self._meets_persistence_gate(stats, persistence, avg_vol):
                qualified.add(bin_p)
        self._hourly_checkpoints.append(qualified)

    def get_checkpoints_serializable(self) -> list[dict[str, list[float]]]:
        """Return the 8h checkpoint deque in a JSON-safe shape."""
        return [
            {"qualified_bins": sorted(checkpoint)}
            for checkpoint in self._hourly_checkpoints
        ]

    def restore_checkpoints(self, data: list[dict[str, list[float]]]) -> None:
        """Replace the 8h checkpoint deque from persisted JSON-safe rows."""
        restored = [
            {float(bin_price) for bin_price in checkpoint.get("qualified_bins", [])}
            for checkpoint in data
        ]
        self._hourly_checkpoints = deque(restored, maxlen=8)

    def _get_8h_persistence(self, bin_price: float) -> tuple[int, int, float]:
        """Return (count, total, fraction) of hourly checkpoints containing this bin."""
        if not self._hourly_checkpoints:
            return (0, 0, 0.0)
        total = len(self._hourly_checkpoints)
        count = sum(1 for cp in self._hourly_checkpoints if bin_price in cp)
        return (count, total, round(count / total, 2))

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _aggregate_to_bins(self, levels: dict[float, int]) -> dict[float, int]:
        """Map price->volume dict to bin_price->volume dict."""
        bins: dict[float, int] = {}
        for price, vol in levels.items():
            if vol <= 0:
                continue
            bin_p = self._round_to_bin(price)
            bins[bin_p] = bins.get(bin_p, 0) + vol
        return bins

    def _round_to_bin(self, price: float) -> float:
        return round(round(price / self._bin_size) * self._bin_size, 6)

    def _get_or_create(self, bin_p: float) -> BinStats:
        if bin_p not in self._bins:
            self._bins[bin_p] = BinStats(
                bin_price=bin_p,
                bid_membership_history=deque(maxlen=self._membership_smooth_frames),
                ask_membership_history=deque(maxlen=self._membership_smooth_frames),
            )
        return self._bins[bin_p]

    def _persistence(self, stats: BinStats) -> float:
        """Fraction of total frames where this bin had any volume."""
        if self._total_frames == 0:
            return 0.0
        return max(stats.bid_count, stats.ask_count) / self._total_frames

    def _meets_persistence_gate(
        self,
        stats: BinStats,
        persistence: float | None = None,
        avg_vol: float | None = None,
    ) -> bool:
        evidence_frames = max(stats.bid_count, stats.ask_count)
        if evidence_frames < self.config.min_persistence_frames:
            return False
        persistence = self._persistence(stats) if persistence is None else persistence
        avg_vol = stats.avg_total_volume if avg_vol is None else avg_vol
        return (
            persistence >= self.config.min_cluster_persistence_pct
            and avg_vol >= self.config.min_cluster_volume
        )

    @staticmethod
    def _side_relevant_resting_volume(stats: BinStats, above_price: bool) -> int:
        return stats.last_ask_volume if above_price else stats.last_bid_volume

    @staticmethod
    def _side_relevant_smoothed_volume(stats: BinStats, above_price: bool) -> float:
        return stats.smoothed_ask_volume if above_price else stats.smoothed_bid_volume

    def _qualified_resting_levels(
        self,
        mid_price: float,
        *,
        volume_profile: "VolumeProfileTracker | None",
        book_agg: dict[tuple[float, str], list[tuple[int, float]]],
        include_swept_flag: bool = False,
    ) -> tuple[list[dict], dict[_GraceKey, dict]]:
        qualified: list[dict] = []
        visible_persist: dict[_GraceKey, dict] = {}

        for bin_p, stats in self._bins.items():
            persistence = self._persistence(stats)
            avg_vol = stats.avg_total_volume
            above_price = bin_p > mid_price
            resting_volume = self._side_relevant_resting_volume(stats, above_price)
            smoothed_resting_volume = self._side_relevant_smoothed_volume(stats, above_price)

            ages = self._side_book_ages(book_agg, bin_p, above_price)
            is_block = ages[2] >= self.config.block_min_size
            meets_persist = self._meets_persistence_gate(stats, persistence, avg_vol)
            if smoothed_resting_volume <= 0 or not (meets_persist or is_block):
                continue

            traded_vol = (
                volume_profile.get_volume_at_bin(bin_p) if volume_profile is not None else 0
            )
            level = self._build_resting_level(
                bin_p=bin_p,
                stats=stats,
                above_price=above_price,
                avg_vol=avg_vol,
                persistence=persistence,
                resting_volume=resting_volume,
                scoring_resting_volume=smoothed_resting_volume,
                traded_vol=traded_vol,
                ages=ages,
            )
            if include_swept_flag:
                level["swept"] = False
            qualified.append(level)

            if meets_persist:
                visible_persist[(level["price_zone"], above_price)] = level

        return qualified, visible_persist

    def _build_resting_level(
        self,
        *,
        bin_p: float,
        stats: BinStats,
        above_price: bool,
        avg_vol: float,
        persistence: float,
        resting_volume: int,
        scoring_resting_volume: float,
        traded_vol: int,
        ages: tuple[float | None, float | None, int, float | None],
    ) -> dict:
        p8h = self._get_8h_persistence(bin_p)
        score = scoring_resting_volume * (0.5 + 0.5 * persistence) * (1.0 + p8h[2])
        half = self._bin_size / 2.0
        return {
            "price_zone": round(bin_p, 4),
            "bucket_start": round(bin_p - half, 4),
            "bucket_end": round(bin_p + half, 4),
            "zone_width_ticks": self.config.cluster_ticks,
            "avg_volume": round(avg_vol),
            "bid_volume": stats.last_bid_volume,
            "ask_volume": stats.last_ask_volume,
            "traded_volume": traded_vol,
            "max_volume": max(stats.bid_max, stats.ask_max),
            "persistence_pct": round(persistence, 3),
            "persistence_8h": p8h[2],
            "persistence_8h_count": p8h[0],
            "persistence_8h_total": p8h[1],
            "above_price": above_price,
            "role": "resistance" if above_price else "support",
            "score": round(score, 2),
            "trend": self._compute_trend(bin_p),
            "level_type": "resting",
            "sources": ["resting"],
            "resting_volume": resting_volume,
            "newest_age_s": ages[0],
            "oldest_age_s": ages[1],
            "largest_resting_level": ages[2],
            "largest_resting_age_s": ages[3],
            "block_flag": ages[2] >= self.config.block_min_size,
        }

    def _sync_swept_grace(self, visible_persist: dict[_GraceKey, dict]) -> None:
        current_keys = set(visible_persist)
        next_grace: dict[_GraceKey, tuple[dict, int]] = {}
        for key, (level, remaining) in self._swept_grace_levels.items():
            if key in current_keys:
                continue
            remaining -= 1
            if remaining > 0:
                next_grace[key] = (level, remaining)

        grace_refreshes = self.config.absorption_match_grace_refreshes
        if grace_refreshes > 0:
            for key, previous_level in self._last_visible_persistence_levels.items():
                if key in current_keys or key in next_grace:
                    continue
                stats = self._bins.get(key[0])
                if stats is not None and self._side_relevant_resting_volume(stats, key[1]) > 0:
                    continue
                swept = dict(previous_level)
                swept["bid_volume"] = stats.last_bid_volume if stats is not None else 0
                swept["ask_volume"] = stats.last_ask_volume if stats is not None else 0
                swept["resting_volume"] = 0
                swept["swept"] = True
                next_grace[key] = (swept, grace_refreshes)

        self._swept_grace_levels = next_grace
        self._last_visible_persistence_levels = dict(visible_persist)

    def _append_trend_frame(self, frame: _TrendFrame) -> None:
        if len(self._trend_frames) == self._trend_window_size:
            self._trend_frames.popleft()
            if self._trend_older_frames:
                old_frame = self._trend_older_frames.popleft()
                self._subtract_trend_sums(self._trend_older_sums, old_frame)
            else:
                old_frame = self._trend_recent_frames.popleft()
                self._subtract_trend_sums(self._trend_recent_sums, old_frame)

        self._trend_frames.append(frame)
        self._trend_recent_frames.append(frame)
        self._add_trend_sums(self._trend_recent_sums, frame)
        self._rebalance_trend_halves()

    def _rebalance_trend_halves(self) -> None:
        desired_older = len(self._trend_frames) // 2
        while len(self._trend_older_frames) < desired_older and self._trend_recent_frames:
            frame = self._trend_recent_frames.popleft()
            self._subtract_trend_sums(self._trend_recent_sums, frame)
            self._trend_older_frames.append(frame)
            self._add_trend_sums(self._trend_older_sums, frame)

        while len(self._trend_older_frames) > desired_older:
            frame = self._trend_older_frames.pop()
            self._subtract_trend_sums(self._trend_older_sums, frame)
            self._trend_recent_frames.appendleft(frame)
            self._add_trend_sums(self._trend_recent_sums, frame)

    def _add_trend_sums(self, sums: dict[float, int], frame: _TrendFrame) -> None:
        for side_bins in frame:
            for bin_p, vol in side_bins.items():
                sums[bin_p] = sums.get(bin_p, 0) + vol

    def _subtract_trend_sums(self, sums: dict[float, int], frame: _TrendFrame) -> None:
        for side_bins in frame:
            for bin_p, vol in side_bins.items():
                new_vol = sums.get(bin_p, 0) - vol
                if new_vol <= 0:
                    sums.pop(bin_p, None)
                else:
                    sums[bin_p] = new_vol

    def _compute_trend(self, bin_p: float) -> str:
        """Compare recent half vs older half of the trend window."""
        n = len(self._trend_frames)
        if n < 100:
            return "stable"

        half = n // 2
        recent_sum = self._trend_recent_sums.get(bin_p, 0)
        older_sum = self._trend_older_sums.get(bin_p, 0)
        recent_avg = recent_sum / half
        older_avg = older_sum / half

        if older_avg == 0:
            return "stable"
        ratio = recent_avg / older_avg
        if ratio > 1.15:
            return "building"
        if ratio < 0.85:
            return "thinning"
        return "stable"

    # ── Resting-book ages / blocks ──────────────────────────────────────────────

    def _aggregate_book_levels(
        self, book_levels: list[tuple[float, str, int, float]] | None
    ) -> dict[tuple[float, str], list[tuple[int, float]]]:
        """Group raw resting levels into (bin_price, side) -> [(size, age), ...]."""
        agg: dict[tuple[float, str], list[tuple[int, float]]] = {}
        if not book_levels:
            return agg
        for price, side, size, age in book_levels:
            if size <= 0:
                continue
            bin_p = self._round_to_bin(price)
            agg.setdefault((bin_p, side), []).append((size, age))
        return agg

    def _side_book_ages(
        self,
        book_agg: dict[tuple[float, str], list[tuple[int, float]]],
        bin_p: float,
        above_price: bool,
    ) -> tuple[float | None, float | None, int, float | None]:
        """Return (newest_age, oldest_age, largest_size, largest_age) for the
        side-relevant resting levels in this bin. Side is SELL above mid, BUY below.
        """
        side = "SELL" if above_price else "BUY"
        entries = book_agg.get((bin_p, side))
        if not entries:
            return (None, None, 0, None)
        ages = [age for _, age in entries]
        largest_size, largest_age = max(entries, key=lambda e: e[0])
        return (min(ages), max(ages), largest_size, largest_age)

    # ── Volume-profile fusion ───────────────────────────────────────────────────

    def _fuse_volume_profile(
        self,
        volume_profile: "VolumeProfileTracker | None",
        mid_price: float,
        resting_levels: list[dict],
        selected_bins: set[float],
        qualified_by_bin: dict[float, dict],
        *,
        extra_candidates: list[tuple[str, float]] | None = None,
    ) -> list[dict]:
        """Tag selected resting levels with VP structure and build the structure tail.

        Structure bins that match qualified-but-unselected levels emit that
        real level as confluence; bins without qualified evidence emit a bare
        structure-only dict. ``extra_candidates`` (historical hi/lo levels) are
        folded into the same candidate list and inherit identical handling.
        """
        if volume_profile is None and not extra_candidates:
            return []

        vp_state = (
            volume_profile.get_state()
            if volume_profile is not None
            else {}
        )
        try:
            raw_top = (
                {self._round_to_bin(p) for p in volume_profile.get_top_volume_bins(10)}
                if volume_profile is not None
                else set()
            )
        except AttributeError:
            raw_top = set()

        poc = vp_state.get("poc")
        poc_bin = self._round_to_bin(poc) if poc is not None else None

        # (tag, raw_price) candidates; skipped when price is None
        candidates: list[tuple[str, float]] = []
        mid_bin = self._round_to_bin(mid_price)
        for tag, price in (
            ("poc", poc),
            ("vah", vp_state.get("value_area_high")),
            ("val", vp_state.get("value_area_low")),
        ):
            if price is not None:
                candidates.append((tag, price))
        for hvn in vp_state.get("high_volume_nodes") or []:
            hp = hvn.get("price")
            if hp is not None:
                candidates.append(("hvn", hp))
        prior = vp_state.get("prior_day")
        if prior is not None:
            for tag, key in (
                ("prior_poc", "poc"),
                ("prior_vah", "value_area_high"),
                ("prior_val", "value_area_low"),
                ("prior_high", "session_high"),
                ("prior_low", "session_low"),
            ):
                price = prior.get(key)
                if price is not None:
                    candidates.append((tag, price))
        for tag, price in (
            ("session_high", vp_state.get("session_high")),
            ("session_low", vp_state.get("session_low")),
        ):
            if price is not None and self._round_to_bin(price) != mid_bin:
                candidates.append((tag, price))
        for naked_poc in vp_state.get("naked_prior_pocs") or []:
            price = naked_poc.get("price")
            if price is not None:
                candidates.append(("naked_poc", price))
        # Historical hi/lo candidates fuse identically to VP structure.
        for tag, price in extra_candidates or []:
            if price is not None:
                candidates.append((tag, price))

        # bin_price -> set of tags landing on that bin
        tags_by_bin: dict[float, set[str]] = {}
        for tag, price in candidates:
            tags_by_bin.setdefault(self._round_to_bin(price), set()).add(tag)
        # raw-set HVN only AUGMENTS bins that already exist (a selected resting
        # level or a real candidate) — it never spawns a new structure bin, which
        # would reintroduce the shelf-adjacent clustering the de-cluster collapses.
        for bin_p in raw_top:
            if poc_bin is not None and bin_p == poc_bin:
                continue
            if bin_p in selected_bins or bin_p in tags_by_bin:
                tags_by_bin.setdefault(bin_p, set()).add("hvn")

        # Tag selected resting levels in place
        for lv in resting_levels:
            bin_p = lv["price_zone"]
            extra = tags_by_bin.get(bin_p)
            if not extra:
                continue
            for tag in extra:
                if tag not in lv["sources"]:
                    lv["sources"].append(tag)
            if len(lv["sources"]) > 1:
                lv["level_type"] = "confluence"

        # Structure tail for bins not matching a selected level, ordered
        # nearest-first (distance_ticks asc once enriched).
        structure: list[dict] = []
        for bin_p, tags in tags_by_bin.items():
            if bin_p in selected_bins:
                continue
            qualified_level = qualified_by_bin.get(bin_p)
            if qualified_level is None:
                structure.append(
                    self._structure_dict(bin_p, sorted(tags), volume_profile, mid_price)
                )
                continue

            rescued = dict(qualified_level)
            rescued["sources"] = list(rescued.get("sources", []))
            for tag in sorted(tags):
                if tag not in rescued["sources"]:
                    rescued["sources"].append(tag)
            rescued["level_type"] = "confluence"
            structure.append(rescued)
        structure.sort(key=lambda lv: abs(lv["price_zone"] - mid_price))
        return structure

    def _structure_dict(
        self,
        bin_p: float,
        tags: list[str],
        volume_profile: "VolumeProfileTracker | None",
        mid_price: float,
    ) -> dict:
        """Build a structure-only level dict (no resting volume)."""
        above_price = bin_p > mid_price
        half = self._bin_size / 2.0
        traded_volume = (
            volume_profile.get_volume_at_bin(bin_p) if volume_profile is not None else 0
        )
        return {
            "price_zone": round(bin_p, 4),
            "bucket_start": round(bin_p - half, 4),
            "bucket_end": round(bin_p + half, 4),
            "zone_width_ticks": self.config.cluster_ticks,
            "avg_volume": 0,
            "bid_volume": 0,
            "ask_volume": 0,
            "traded_volume": traded_volume,
            "max_volume": 0,
            "persistence_pct": 0.0,
            "persistence_8h": 0.0,
            "persistence_8h_count": 0,
            "persistence_8h_total": 0,
            "above_price": above_price,
            "role": "resistance" if above_price else "support",
            "score": 0.0,
            "trend": "stable",
            "level_type": "structure",
            "sources": tags,
            "resting_volume": 0,
            "newest_age_s": None,
            "oldest_age_s": None,
            "largest_resting_level": 0,
            "largest_resting_age_s": None,
            "block_flag": False,
        }

    def reset_stats_preserving_checkpoints(self) -> None:
        """Clear rolling stats at the CME session boundary while preserving the
        8h hourly checkpoints — the book does not forget multi-hour shelves.
        """
        self._bins.clear()
        self._total_frames = 0
        self._trend_frames.clear()
        self._trend_older_frames.clear()
        self._trend_recent_frames.clear()
        self._trend_older_sums.clear()
        self._trend_recent_sums.clear()
        self._cached_levels = []
        self._cached_visible_persistence_levels = {}
        self._cache_valid = False
        self._last_visible_persistence_levels.clear()
        self._swept_grace_levels.clear()

    def _enrich_distances(self, levels: list[dict], mid_price: float) -> list[dict]:
        """Add/update distance fields relative to current mid_price."""
        enriched = []
        for lv in levels:
            distance_ticks = round(abs(lv["price_zone"] - mid_price) / self.config.tick_size)
            if distance_ticks < self.config.near_max_ticks:
                distance_category = "near"
            elif distance_ticks <= self.config.medium_max_ticks:
                distance_category = "medium"
            else:
                distance_category = "far"

            above_price = lv["price_zone"] > mid_price
            enriched.append(
                {
                    **lv,
                    "distance_ticks": distance_ticks,
                    "distance_category": distance_category,
                    "above_price": above_price,
                    "role": "resistance" if above_price else "support",
                    # resting_volume is side-relevant — keep it in sync with the
                    # role re-derived at query time (mid may have crossed the bin
                    # since the cached compute).
                    "resting_volume": lv["ask_volume"] if above_price else lv["bid_volume"],
                }
            )
        return enriched

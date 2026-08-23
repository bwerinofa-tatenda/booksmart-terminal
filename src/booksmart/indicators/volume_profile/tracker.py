"""Session-scoped volume profile: traded volume per price bin.

Accumulates total volume and delta (buy - sell) at each price bin since
session start. Resets on session boundary (same trigger as DeltaTracker).
"""

from __future__ import annotations

import logging
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime

from ...core.event_bus import EventBus
from ...core.types import Side, TradeEvent
from ..liquidity.config import HeatmapConfig
from . import analytics
from .acceptance import ValueAreaAcceptanceTracker
from .config import VolumeProfileConfig

logger = logging.getLogger(__name__)


@dataclass
class _BinAccumulator:
    total_volume: int = 0
    buy_volume: int = 0
    sell_volume: int = 0

    @property
    def delta(self) -> int:
        return self.buy_volume - self.sell_volume


@dataclass
class _DevelopingSlice:
    """One fixed-width time slice of the rolling developing profile.

    ``slice_index`` is the floored epoch-minute slice key; ``bins`` holds the
    same {bin_price: accumulator} shape as the session profile.
    ``first_epoch`` is the earliest trade epoch routed into this slice, so
    coverage can be measured from real data rather than the floored start.
    """

    slice_index: int
    bins: dict[float, _BinAccumulator] = field(default_factory=dict)
    first_epoch: float | None = None


class VolumeProfileTracker:
    """Accumulates traded volume per price bin across the session."""

    def __init__(
        self,
        bin_size: float,
        config: VolumeProfileConfig | None = None,
        level_separation: float | None = None,
        event_bus: EventBus | None = None,
    ) -> None:
        self._bin_size = bin_size
        # How far apart two shelves must be to be two levels, as opposed to how
        # wide a bar is. None means no separate answer was given, so the bin
        # width is it, which is what every caller meant before D272 -- and note
        # that this default has always been INERT: _local_peak_nodes only calls
        # a bin a peak when it beats both neighbours, so two accepted peaks are
        # never closer than two bins and any radius under 2 * bin_size rejects
        # nothing. That is why no floor is enforced on the value: below the
        # inert threshold it simply does not participate.
        self._level_separation = level_separation or bin_size
        # The former product preset was identical to the dataclass defaults
        # (no product-specific values), so the neutral default drops the silent
        # preset while preserving behaviour.
        self._config = config or VolumeProfileConfig()
        self._bins: dict[float, _BinAccumulator] = {}
        self._session_high: float | None = None
        self._session_low: float | None = None
        self._coverage_start: datetime | None = None
        self._coverage_end: datetime | None = None
        self._prior_day: dict | None = None
        self._naked_pocs: list[dict] = []
        # Rolling developing profile: a deque of fixed-width time slices that
        # persists across the session reset (intentional — see reset_session).
        self._developing_slices: deque[_DevelopingSlice] = deque()
        self._developing_latest_ts: datetime | None = None
        self._developing_slice_seconds = self._config.developing_slice_minutes * 60
        self._developing_window_seconds = self._config.developing_window_minutes * 60
        # Q-VP.1. Its own concern, so its own module; it is given the value area
        # as a callable rather than a pair because it needs the SETTLED boundary
        # as it stands at each minute close, and resolving that walks every
        # occupied bin.
        self._acceptance = ValueAreaAcceptanceTracker(
            self._config, event_bus, value_area=self._settled_value_area
        )

    @classmethod
    def from_heatmap_config(
        cls,
        config: HeatmapConfig,
        vp_config: VolumeProfileConfig | None = None,
        event_bus: EventBus | None = None,
    ) -> "VolumeProfileTracker":
        """Build the tracker, taking the tick COUNT from whichever config owns it.

        The tick SIZE is always the heatmap's, because it is an instrument fact
        rather than a grid choice and there is only one true value for it.

        No config at all means no owned width, so the borrow is made EXPLICIT
        rather than left to the field default. Without that line __init__ would
        fabricate a VolumeProfileConfig() whose cluster_ticks is GC's 10, and
        owns_bin_size would then report a choice nobody made while the width in
        force was in fact the heatmap's.

        The HVN de-clustering radius is always the heatmap's grid, whether or not
        the profile owns its bin width, because that grid is already this
        system's answer to how far apart two levels are: it is the Telegram
        key-level bucket, the specialist co-location grid and construction's
        level_grid_ticks. Captured once here rather than followed live, since it
        is not a grid the bins sit on, so a mid-session change would re-rank the
        peaks with no reset to make the change visible. D272.
        """
        if vp_config is None:
            vp_config = VolumeProfileConfig(cluster_ticks=None)
        ticks = vp_config.cluster_ticks or config.cluster_ticks
        return cls(
            bin_size=ticks * config.tick_size,
            config=vp_config,
            level_separation=config.cluster_ticks * config.tick_size,
            event_bus=event_bus,
        )

    @property
    def owns_bin_size(self) -> bool:
        """True when the profile's own config names its bin width.

        Read by LiquidityHeatmap.set_cluster_ticks, which must not drag an owned
        profile onto the key-level bucket grid at runtime.
        """
        return self._config.cluster_ticks is not None

    def on_trade(self, trade: TradeEvent) -> None:
        # Before the volume is added, deliberately. This print can close the
        # PREVIOUS minute, and that minute's close is judged against the value
        # area as it stood when it closed, not against one that already carries
        # the first print of the minute after it.
        self._acceptance.on_trade(trade)

        bin_p = self._round_to_bin(trade.price)
        self._add_volume(bin_p, trade.volume, trade.side)
        self._route_developing(bin_p, trade.volume, trade.side, trade.exchange_timestamp)

        if self._session_high is None or trade.price > self._session_high:
            self._session_high = trade.price
        if self._session_low is None or trade.price < self._session_low:
            self._session_low = trade.price
        self._record_coverage(trade.exchange_timestamp)

    def seed_bar(
        self,
        *,
        low: float,
        high: float,
        close: float,
        buy_volume: int,
        sell_volume: int,
        timestamp: datetime,
    ) -> None:
        """Seed one historical bar into the profile without distorting trade counts.

        Valid bars spread each side's volume uniformly across the grid bins
        overlapped by ``[low, high]``. Degenerate bars fall back to the old
        close-bin lump so startup recovery remains conservative on bad input.
        """
        if close <= 0:
            return

        buy_volume = max(0, int(buy_volume))
        sell_volume = max(0, int(sell_volume))
        if buy_volume == 0 and sell_volume == 0:
            return

        if self._bar_requires_close_lump(low=low, high=high):
            self._lump_bar_at_close(close, buy_volume, sell_volume, timestamp)
            return

        bins = self._bins_overlapping(low, high)
        if not bins:
            self._lump_bar_at_close(close, buy_volume, sell_volume, timestamp)
            return

        # Clamp the remainder bin into the bar's range: a close just outside
        # [low, high] (malformed bar) must not deposit mass beyond the extremes.
        close_bin = min(max(self._round_to_bin(close), bins[0]), bins[-1])
        self._spread_side_volume(bins, close_bin, buy_volume, Side.BUY, timestamp)
        self._spread_side_volume(bins, close_bin, sell_volume, Side.SELL, timestamp)

        if self._session_high is None or high > self._session_high:
            self._session_high = high
        if self._session_low is None or low < self._session_low:
            self._session_low = low
        self._record_coverage(timestamp)

    def set_bin_size(self, bin_size: float) -> None:
        if bin_size == self._bin_size:
            return
        # Only reachable for a profile that BORROWED the heatmap's grid
        # (heatmap.set_cluster_ticks guards on owns_bin_size), and a borrowed
        # profile has no separation of its own to preserve: the two were equal
        # coming in and the new bucket width is the new answer to both.
        self._level_separation = bin_size
        self._bin_size = bin_size
        self._bins.clear()
        # The developing slices are keyed to the old grid; drop them on rebin.
        self._developing_slices.clear()
        self._developing_latest_ts = None
        self._session_high = None
        self._session_low = None
        self._coverage_start = None
        self._coverage_end = None
        # Same reasoning as reset_session: the run's boundary came off bins that
        # no longer exist, and on a rebin it would come back at a different price.
        self._acceptance.reset_session()
        logger.info("VolumeProfile rebin: bin_size=%.4f (data reset)", bin_size)

    def reset_session(self, *, clear_developing: bool = False) -> None:
        self._bins.clear()
        # On the DAILY 22:00 UTC reset (clear_developing=False) the developing
        # profile persists BY DESIGN: the rolling window is what keeps the
        # developing VA from spanning the whole CME session, so same-contract
        # day boundaries must not wipe it. On a monthly CONTRACT ROLL
        # (clear_developing=True) the instrument changes, so the developing
        # window must be wiped too — old-contract price levels are stale.
        if clear_developing:
            self._developing_slices.clear()
            self._developing_latest_ts = None
        self._session_high = None
        self._session_low = None
        self._coverage_start = None
        self._coverage_end = None
        # The bins the run was judged against are gone, so the run goes with
        # them on EITHER reset: unlike the developing window, an acceptance run
        # is anchored to a boundary that no longer exists.
        self._acceptance.reset_session()
        logger.info("VolumeProfile session reset (clear_developing=%s)", clear_developing)

    def get_volume_at_bin(self, bin_price: float) -> int:
        acc = self._bins.get(bin_price)
        return acc.total_volume if acc else 0

    def get_top_volume_bins(self, n: int = 10) -> list[float]:
        """Return the prices of the top ``n`` volume bins (POC included)."""
        return analytics.compute_top_volume_bins(self._bins, n)

    @property
    def session_high(self) -> float | None:
        return self._session_high

    @property
    def session_low(self) -> float | None:
        return self._session_low

    def set_prior_day(self, snap: dict | None) -> None:
        """Store a compact prior-day reference, or clear it when None.

        Tolerates either a snapshot dict or a get_state dict; only the
        ``date``, ``poc``, value-area, and session-extreme keys are retained.
        A get_state dict has no ``date`` key, so it falls back to None.
        """
        if snap is None:
            self._prior_day = None
            return
        self._prior_day = {
            "date": snap.get("date"),
            "poc": snap.get("poc"),
            "value_area_high": snap.get("value_area_high"),
            "value_area_low": snap.get("value_area_low"),
            "session_high": snap.get("session_high"),
            "session_low": snap.get("session_low"),
        }

    def set_naked_pocs(self, pocs: list[dict] | None) -> None:
        """Store compact naked prior POC references."""
        self._naked_pocs = []
        for poc in pocs or []:
            price = poc.get("price")
            if price is None:
                continue
            self._naked_pocs.append(
                {
                    "price": float(price),
                    "date": poc.get("date"),
                    "age_days": poc.get("age_days"),
                }
            )

    def _price_buckets(self) -> list[dict]:
        """The per-bin distribution, ascending by price.

        One producer for both consumers. get_state ships this on the live
        VOLUME_PROFILE frame and snapshot writes it to volume_profile_snapshots,
        and the two are read side by side on the same chart, so a second
        comprehension here would let the drawn profile disagree with the stored
        one with nothing on screen to say so.

        Deliberately NOT gated by min_occupied_bins: that floor exists so a 70%
        quantile band is never published as an estimate it cannot support, and a
        sum per bin is honest at any bin count, exactly as session_high and
        total_volume are.
        """
        return [
            {
                "price": price,
                "volume": acc.total_volume,
                "buy_volume": acc.buy_volume,
                "sell_volume": acc.sell_volume,
            }
            for price, acc in sorted(self._bins.items(), key=lambda item: item[0])
        ]

    def _settled_value_area(self) -> tuple[float | None, float | None]:
        """The value area as get_state publishes it, participation floor included.

        The floor is applied here for the same reason get_state applies it: below
        it the 70% band is not an estimate. A boundary nobody may read is not a
        boundary acceptance may be judged against either, so acceptance goes
        quiet exactly where the published number does.
        """
        if len(self._bins) < self._config.min_occupied_bins:
            return None, None
        return analytics.compute_value_area(self._bins, self._config.value_area_pct)

    def get_state(self, instrument: str = "") -> dict:
        """Return the current volume-profile state (None-safe on empty)."""
        total_volume = sum(acc.total_volume for acc in self._bins.values())
        poc = analytics.compute_poc(self._bins)
        val, vah = analytics.compute_value_area(self._bins, self._config.value_area_pct)
        hvns = analytics.compute_hvns(
            self._bins,
            self._config.max_hvns,
            min_separation=self._level_separation,
            prominence_pct=self._config.hvn_prominence_pct,
            grid_step=self._bin_size,
        )
        lvns = analytics.compute_lvns(
            self._bins,
            hvns,
            lvn_max_pct=self._config.lvn_max_pct,
            grid_step=self._bin_size,
        )
        if poc is not None:
            poc_price, poc_volume, poc_delta = poc
        else:
            poc_price = poc_volume = poc_delta = None
        # Participation floor. Below it the profile is too sparse for a 70%
        # quantile band to be an estimate, so publish nothing rather than a
        # number a consumer would have to know to distrust. Gates the DERIVED
        # quantities only: session_high/low and total_volume are a max, a min
        # and a sum, which are honest at any bin count. Same shape as the
        # developing gate above, which returns None below its coverage floor.
        if len(self._bins) < self._config.min_occupied_bins:
            poc_price = poc_volume = poc_delta = None
            val = vah = None
            hvns = []
            lvns = []
        dev_val, dev_vah, dev_poc, dev_coverage = self._developing_value_area()
        return {
            "instrument": instrument,
            "total_volume": total_volume,
            "poc": poc_price,
            "poc_volume": poc_volume,
            "poc_delta": poc_delta,
            "value_area_high": vah,
            "value_area_low": val,
            "value_area_pct": self._config.value_area_pct,
            "developing_value_area_low": dev_val,
            "developing_value_area_high": dev_vah,
            "developing_poc": dev_poc,
            "developing_coverage_minutes": dev_coverage,
            "session_high": self._session_high,
            "session_low": self._session_low,
            "coverage_start": (
                self._coverage_start.isoformat() if self._coverage_start is not None else None
            ),
            "coverage_end": (
                self._coverage_end.isoformat() if self._coverage_end is not None else None
            ),
            "high_volume_nodes": hvns,
            "low_volume_nodes": lvns,
            "price_buckets": self._price_buckets(),
            "prior_day": self._prior_day,
            "naked_prior_pocs": self._live_filtered_naked_pocs(),
        }

    def snapshot(self, date, instrument: str) -> dict | None:
        """Return a persistence dict, or None if the profile is empty."""
        if not self._bins:
            return None
        total_volume = sum(acc.total_volume for acc in self._bins.values())
        if total_volume == 0:
            return None
        poc = analytics.compute_poc(self._bins)
        val, vah = analytics.compute_value_area(self._bins, self._config.value_area_pct)
        date_str = date.isoformat() if hasattr(date, "isoformat") else str(date)
        price_buckets = self._price_buckets()
        return {
            "date": date_str,
            "instrument": instrument,
            "poc": poc[0] if poc is not None else None,
            "value_area_high": vah,
            "value_area_low": val,
            "session_high": self._session_high,
            "session_low": self._session_low,
            "total_volume": total_volume,
            "price_buckets": price_buckets,
        }

    def _round_to_bin(self, price: float) -> float:
        return round(round(price / self._bin_size) * self._bin_size, 6)

    def _add_volume(self, bin_price: float, volume: int, side: Side) -> None:
        acc = self._bins.setdefault(bin_price, _BinAccumulator())
        acc.total_volume += volume
        if side == Side.BUY:
            acc.buy_volume += volume
        else:
            acc.sell_volume += volume

    def _route_developing(
        self,
        bin_price: float,
        volume: int,
        side: Side,
        timestamp: datetime,
    ) -> None:
        """Route volume into the rolling time slice for ``timestamp``.

        No-op when the developing VA is disabled. Locates-or-inserts the slice
        by floored slice index so out-of-order replay lands correctly, then
        evicts slices whose end is older than ``max_seen_ts - window``.
        """
        if not self._config.developing_va_enabled or volume <= 0:
            return

        epoch = timestamp.timestamp()
        slice_index = int(epoch // self._developing_slice_seconds)

        if (
            self._developing_latest_ts is None
            or timestamp > self._developing_latest_ts
        ):
            self._developing_latest_ts = timestamp

        slc = self._locate_or_insert_slice(slice_index)
        slc.first_epoch = epoch if slc.first_epoch is None else min(slc.first_epoch, epoch)
        acc = slc.bins.setdefault(bin_price, _BinAccumulator())
        acc.total_volume += volume
        if side == Side.BUY:
            acc.buy_volume += volume
        else:
            acc.sell_volume += volume

        self._evict_developing_slices()

    def _locate_or_insert_slice(self, slice_index: int) -> _DevelopingSlice:
        # Slices are held in ascending slice_index order; live ingest appends
        # while out-of-order replay inserts at the right position.
        for slc in self._developing_slices:
            if slc.slice_index == slice_index:
                return slc
        new_slice = _DevelopingSlice(slice_index=slice_index)
        if not self._developing_slices or slice_index > self._developing_slices[-1].slice_index:
            self._developing_slices.append(new_slice)
        elif slice_index < self._developing_slices[0].slice_index:
            self._developing_slices.appendleft(new_slice)
        else:
            ordered = sorted(
                [*self._developing_slices, new_slice],
                key=lambda s: s.slice_index,
            )
            self._developing_slices = deque(ordered)
        return new_slice

    def _evict_developing_slices(self) -> None:
        if self._developing_latest_ts is None:
            return
        cutoff_epoch = self._developing_latest_ts.timestamp() - self._developing_window_seconds
        # A slice spans [slice_index, slice_index + 1) * slice_seconds; drop it
        # once its end is older than the cutoff.
        while self._developing_slices:
            head = self._developing_slices[0]
            slice_end = (head.slice_index + 1) * self._developing_slice_seconds
            if slice_end <= cutoff_epoch:
                self._developing_slices.popleft()
            else:
                break

    def _developing_merged_bins(self) -> dict[float, _BinAccumulator]:
        """Sum the rolling slices into one {bin_price: accumulator} map."""
        merged: dict[float, _BinAccumulator] = {}
        for slc in self._developing_slices:
            for price, acc in slc.bins.items():
                target = merged.setdefault(price, _BinAccumulator())
                target.total_volume += acc.total_volume
                target.buy_volume += acc.buy_volume
                target.sell_volume += acc.sell_volume
        return merged

    def _developing_coverage_minutes(self) -> float:
        """Trailing minutes spanned by the live slices (first real trade → latest).

        Measured from the oldest surviving slice's first routed trade (not the
        floored slice start) so two trades straddling a slice boundary report
        their real span, not a near-full slice of phantom coverage.
        """
        if not self._developing_slices or self._developing_latest_ts is None:
            return 0.0
        first_epoch = self._developing_slices[0].first_epoch
        if first_epoch is None:
            return 0.0
        span_seconds = self._developing_latest_ts.timestamp() - first_epoch
        return max(0.0, span_seconds / 60.0)

    def _developing_value_area(
        self,
    ) -> tuple[float | None, float | None, float | None, float | None]:
        """Return (dev_val, dev_vah, dev_poc, coverage_minutes), all None when
        disabled, below the coverage floor, or empty."""
        if not self._config.developing_va_enabled:
            return None, None, None, None
        coverage = self._developing_coverage_minutes()
        if coverage < self._config.developing_min_coverage_minutes:
            return None, None, None, None
        merged = self._developing_merged_bins()
        if not merged:
            return None, None, None, None
        val, vah = analytics.compute_value_area(merged, self._config.value_area_pct)
        poc = analytics.compute_poc(merged)
        if val is None or vah is None or poc is None:
            return None, None, None, None
        return val, vah, poc[0], coverage

    def _bar_requires_close_lump(self, *, low: float, high: float) -> bool:
        return high < low or low <= 0 or high <= 0 or (high - low) > 50.0

    def _lump_bar_at_close(
        self,
        close: float,
        buy_volume: int,
        sell_volume: int,
        timestamp: datetime,
    ) -> None:
        close_bin = self._round_to_bin(close)
        self._add_volume(close_bin, buy_volume, Side.BUY)
        self._add_volume(close_bin, sell_volume, Side.SELL)
        self._route_developing(close_bin, buy_volume, Side.BUY, timestamp)
        self._route_developing(close_bin, sell_volume, Side.SELL, timestamp)
        if self._session_high is None or close > self._session_high:
            self._session_high = close
        if self._session_low is None or close < self._session_low:
            self._session_low = close
        self._record_coverage(timestamp)

    def _bins_overlapping(self, low: float, high: float) -> list[float]:
        start = self._round_to_bin(low)
        end = self._round_to_bin(high)
        if end < start:
            return []
        steps = int(round((end - start) / self._bin_size))
        return [round(start + i * self._bin_size, 6) for i in range(steps + 1)]

    def _spread_side_volume(
        self,
        bin_prices: list[float],
        close_bin: float,
        volume: int,
        side: Side,
        timestamp: datetime,
    ) -> None:
        if volume <= 0:
            return
        share, remainder = divmod(volume, len(bin_prices))
        if share:
            for bin_price in bin_prices:
                self._add_volume(bin_price, share, side)
                self._route_developing(bin_price, share, side, timestamp)
        if remainder:
            self._add_volume(close_bin, remainder, side)
            self._route_developing(close_bin, remainder, side, timestamp)

    def _record_coverage(self, timestamp: datetime) -> None:
        if self._coverage_start is None or timestamp < self._coverage_start:
            self._coverage_start = timestamp
        if self._coverage_end is None or timestamp > self._coverage_end:
            self._coverage_end = timestamp

    def _live_filtered_naked_pocs(self) -> list[dict]:
        filtered: list[dict] = []
        for poc in self._naked_pocs:
            price = poc["price"]
            if (
                self._session_low is not None
                and self._session_high is not None
                and self._session_low <= price <= self._session_high
            ):
                continue
            filtered.append(dict(poc))
            if len(filtered) >= 3:
                break
        return filtered

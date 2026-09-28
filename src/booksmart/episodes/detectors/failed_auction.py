"""FAILED_AUCTION: price probes through a named session reference and closes
back inside it within the reclaim window (BOOK-1 route A).

The event is the one ``scripts/failed_auction_census.py`` counted, restated bar
by bar: ``probe_events`` there and ``on_bar`` here agree on the same bars
(tasks/book1-route-a-plan-2026-09-27.md, D1 and D8b). The first failed probe of
a reference retires it for its trading day, as the census kept first events.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import datetime, timedelta

from ...indicators.liquidity.session_references import Ref
from ..base import EpisodeCandidate, EpisodeDetector
from ..events import EpisodeEvent, EpisodeVerdict
from .stop_run_reclaim import StopRunReclaimDetector

# The census's tolerance: 4096.4 - 4095.9 is 4.9999999999954525 ticks in floats.
_EPS = 1e-9
_MINUTE = timedelta(minutes=1)


@dataclass(frozen=True)
class ClosedBar:
    """One closed minute from the runner; ``at`` is the minute's start."""

    at: datetime
    open: float
    high: float
    low: float
    close: float
    instant_regime: str
    confirmed_regime: str


@dataclass
class _Probe:
    candidate: EpisodeCandidate
    deadline: datetime
    bars_left: int


@dataclass
class _Tracked:
    ref: Ref
    inside: bool | None = None
    probe: _Probe | None = None


def _merged(refs: Iterable[Ref]) -> list[Ref]:
    """References at one price and span file one episode, so one probe weighs once."""
    groups: dict[tuple[str, float, datetime, datetime], list[Ref]] = {}
    for ref in refs:
        groups.setdefault((ref.kind, ref.price, ref.live_from, ref.live_until), []).append(ref)
    return [
        replace(group[0], name="+".join(sorted(ref.name for ref in group)))
        for group in groups.values()
    ]


class FailedAuctionDetector(EpisodeDetector):
    """One candidate per probe of a live reference, resolved on minute closes."""

    episode_type = "FAILED_AUCTION"

    RECLAIM_WINDOW_BARS = StopRunReclaimDetector.RECLAIM_WINDOW_BARS
    RECLAIM_WINDOW_S = StopRunReclaimDetector.RECLAIM_WINDOW_S
    BUFFER_BARS = 1440

    def __init__(
        self, *, instrument: str, tick_size: float, min_penetration_ticks: float
    ) -> None:
        self.instrument = instrument
        self.tick_size = tick_size
        self.min_penetration_ticks = min_penetration_ticks
        self._tracked: dict[tuple[str, datetime], _Tracked] = {}
        self._retired: set[tuple[str, datetime]] = set()
        self._bars: deque[ClosedBar] = deque(maxlen=self.BUFFER_BARS)

    def on_bar(self, bar: ClosedBar) -> list[EpisodeEvent]:
        """Feed one closed minute to every tracked reference, and keep it for replay."""
        self._bars.append(bar)
        resolved: list[EpisodeEvent] = []
        for key in list(self._tracked):
            resolved.extend(self._step(key, bar))
        return resolved

    def set_references(self, refs: Iterable[Ref], *, at: datetime) -> list[EpisodeEvent]:
        """Track ``refs`` from now on, replaying the kept minutes into each new one.

        A reference that changed or went away is abandoned INVALIDATED; one that
        is unchanged keeps its state; a retired one stays retired.
        """
        incoming = {(ref.name, ref.live_from): ref for ref in _merged(refs)}
        resolved: list[EpisodeEvent] = []
        for key in list(self._tracked):
            if incoming.get(key) != self._tracked[key].ref:
                resolved.extend(self._abandon(key, at))
        self._retired &= set(incoming)
        for key, ref in incoming.items():
            if key in self._tracked or key in self._retired:
                continue
            self._tracked[key] = _Tracked(ref)
            for bar in self._bars:
                if key not in self._tracked:
                    break
                resolved.extend(self._step(key, bar))
        return resolved

    def reset(
        self, *, at: datetime, new_instrument: str | None = None
    ) -> list[EpisodeEvent]:
        """Abandon everything in flight and forget the day: a roll or a shutdown."""
        resolved = [event for key in list(self._tracked) for event in self._abandon(key, at)]
        self._retired.clear()
        self._bars.clear()
        if new_instrument is not None:
            self.instrument = new_instrument
        return resolved

    def _step(self, key: tuple[str, datetime], bar: ClosedBar) -> list[EpisodeEvent]:
        tracked = self._tracked[key]
        ref = tracked.ref
        closed_at = bar.at + _MINUTE
        resolved: list[EpisodeEvent] = []
        probe = tracked.probe
        if probe is not None and closed_at > probe.deadline:
            resolved.append(
                self.resolve(probe.candidate, EpisodeVerdict.INVALIDATED, at=probe.deadline)
            )
            tracked.probe = probe = None
        if bar.at >= ref.live_until:
            return resolved
        if bar.at >= ref.live_from:
            if tracked.inside is None:
                tracked.inside = self._inside(ref, bar.open)
            # Inside means no probe is in flight: its bar closed outside, and a
            # close back inside since then would have promoted it.
            if tracked.inside and self._depth(ref, bar) >= self.min_penetration_ticks - _EPS:
                probe = tracked.probe = self._open(ref, bar)
            if probe is not None:
                if self._inside(ref, bar.close):
                    resolved.append(
                        self.resolve(probe.candidate, EpisodeVerdict.PROMOTED, at=closed_at)
                    )
                    del self._tracked[key]
                    self._retired.add(key)
                    return resolved
                probe.bars_left -= 1
                if probe.bars_left == 0:
                    resolved.append(
                        self.resolve(probe.candidate, EpisodeVerdict.INVALIDATED, at=closed_at)
                    )
                    tracked.probe = None
        tracked.inside = self._inside(ref, bar.close)
        return resolved

    def _open(self, ref: Ref, bar: ClosedBar) -> _Probe:
        candidate = self.open_candidate(
            instrument=self.instrument,
            side=ref.fade_side,
            level_price=ref.price,
            at=bar.at,
            phase="PROBED",
            instant_regime=bar.instant_regime,
            confirmed_regime=bar.confirmed_regime,
            priors={
                "min_penetration_ticks": self.min_penetration_ticks,
                "reclaim_window_bars": self.RECLAIM_WINDOW_BARS,
                "reclaim_window_s": self.RECLAIM_WINDOW_S,
            },
            observed={"reference": ref.name, "penetration_ticks": self._depth(ref, bar)},
        )
        deadline = min(bar.at + timedelta(seconds=self.RECLAIM_WINDOW_S), ref.live_until)
        return _Probe(candidate, deadline, self.RECLAIM_WINDOW_BARS)

    def _abandon(self, key: tuple[str, datetime], at: datetime) -> list[EpisodeEvent]:
        probe = self._tracked[key].probe
        resolved = []
        if probe is not None:
            stamp = max(min(at, probe.deadline), probe.candidate.last_transition_at)
            resolved.append(self.resolve(probe.candidate, EpisodeVerdict.INVALIDATED, at=stamp))
        del self._tracked[key]
        return resolved

    @staticmethod
    def _inside(ref: Ref, price: float) -> bool:
        return price < ref.price if ref.kind == "high" else price > ref.price

    def _depth(self, ref: Ref, bar: ClosedBar) -> float:
        reach = bar.high - ref.price if ref.kind == "high" else ref.price - bar.low
        return reach / self.tick_size

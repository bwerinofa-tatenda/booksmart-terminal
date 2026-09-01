"""Census the resolved-episode population per detector and product (P8 item 1).

A measurement instrument, like ``episode_outcomes`` beside it. Nothing live
imports it; ``scripts/de_population_census.py`` drives it over
``public.pattern_episodes`` to update the deferred-evaluation rows.

Contributing means a verdict the ledger files, which excludes EXPIRED. The
rule is restated here rather than imported so the census reads on its own,
and ``tests/research/test_episode_population.py`` fails if the two drift.

The denominator is occupied hours rather than the wall-clock span, because a
span counts a shut market as tape and understates every rate taken against it.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from datetime import datetime
from typing import Iterable, Mapping

from ..episodes.events import EpisodeVerdict


def contributes(verdict: EpisodeVerdict) -> bool:
    """Whether the ledger files a weighted contribution for this verdict."""
    return verdict is not EpisodeVerdict.EXPIRED


@dataclass(frozen=True)
class EpisodeRow:
    """One resolved episode, as the census reads it out of storage."""

    episode_type: str
    instrument: str
    verdict: EpisodeVerdict
    resolved_at: datetime


@dataclass(frozen=True)
class PopulationCell:
    counts: Mapping[EpisodeVerdict, int] = field(default_factory=dict)

    @property
    def total(self) -> int:
        return sum(self.counts.values())

    @property
    def contributing(self) -> int:
        return sum(n for v, n in self.counts.items() if contributes(v))

    @property
    def promoted(self) -> int:
        return self.counts.get(EpisodeVerdict.PROMOTED, 0)

    @property
    def invalidated(self) -> int:
        return self.counts.get(EpisodeVerdict.INVALIDATED, 0)

    @property
    def expired(self) -> int:
        return self.counts.get(EpisodeVerdict.EXPIRED, 0)

    @property
    def expiry_rate(self) -> float:
        return self.expired / self.total if self.total else 0.0


def tally(rows: Iterable[EpisodeRow]) -> dict[tuple[str, str], PopulationCell]:
    """Count verdicts per (episode type, instrument).

    Kept split by product because DE-8's skew is a per-product fact and
    pooling it is what the row forbids.
    """
    counters: dict[tuple[str, str], Counter[EpisodeVerdict]] = {}
    for row in rows:
        key = (row.episode_type, row.instrument)
        counters.setdefault(key, Counter())[row.verdict] += 1
    return {key: PopulationCell(dict(c)) for key, c in counters.items()}


def roll_up(
    cells: Mapping[tuple[str, str], PopulationCell],
) -> dict[str, PopulationCell]:
    """Sum the products of each episode type into one cell."""
    counters: dict[str, Counter[EpisodeVerdict]] = {}
    for (episode_type, _instrument), cell in cells.items():
        counters.setdefault(episode_type, Counter()).update(cell.counts)
    return {name: PopulationCell(dict(c)) for name, c in counters.items()}


def active_hours(stamps: Iterable[datetime]) -> int:
    """Count the distinct clock hours that carry at least one episode."""
    return len({s.replace(minute=0, second=0, microsecond=0) for s in stamps})

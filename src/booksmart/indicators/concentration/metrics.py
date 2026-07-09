from __future__ import annotations

from collections.abc import Iterable


def concentration_hhi(volumes: Iterable[float]) -> float:
    """Herfindahl-Hirschman index over burst volumes.

    Returns Sum((v / total) ** 2) in (0, 1]: -> 1.0 when a single meta-order
    dominates, -> 1/n for n equally sized actors. Returns 0.0 for an empty
    iterable or a zero/negative total.
    """
    values = [float(v) for v in volumes]
    total = sum(values)
    if total <= 0:
        return 0.0
    return sum((v / total) ** 2 for v in values)


def top_burst_share(volumes: Iterable[float]) -> float:
    """Share of total volume held by the single largest burst.

    Returns max(v) / total. Returns 0.0 for an empty iterable or a
    zero/negative total.
    """
    values = [float(v) for v in volumes]
    total = sum(values)
    if total <= 0:
        return 0.0
    return max(values) / total

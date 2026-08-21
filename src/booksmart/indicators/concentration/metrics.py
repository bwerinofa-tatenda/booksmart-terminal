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


def clip_profile(sizes: Iterable[int]) -> tuple[int, float, int]:
    """How uniform the individual print sizes are (D358).

    Returns ``(mode_size, modal_share, distinct_sizes)``. A working algorithm
    slices a parent order into a constant clip, and an iceberg's display
    quantity is constant by definition, so both cluster at one size: the share
    goes to 1.0 and the count of distinct sizes to 1. A crowd of independent
    participants scatters across many sizes.

    This is the one statistic the other burst measurements cannot express.
    Volume, prints and duration are all identical between twenty prints of 50
    and twenty prints of assorted sizes.

    Non-positive sizes do not vote: a zero-volume print carries no clip
    information. An empty sample, or one that filters down to nothing, returns
    ``(0, 0.0, 0)`` rather than raising, because both callers read this on the
    live tape. A tie on the mode resolves toward the LARGER size, so that the
    answer depends on the sizes rather than on the order they arrived in.
    """
    counts: dict[int, int] = {}
    total = 0
    for size in sizes:
        value = int(size)
        if value <= 0:
            continue
        counts[value] = counts.get(value, 0) + 1
        total += 1
    if not total:
        return 0, 0.0, 0
    mode_size = max(counts, key=lambda size: (counts[size], size))
    return mode_size, round(counts[mode_size] / total, 4), len(counts)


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

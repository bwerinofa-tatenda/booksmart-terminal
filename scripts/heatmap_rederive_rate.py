"""How often a wider heatmap band would rebuild the ring texture.

Widening the band spends the texture's walking room: `DRIFT_BUDGET` is
`TEX_ROWS - row_count`, so 2048 rows halves it and a column that walks out of
the budget rebuilds 39.3 MB from the CPU ring. This replays the stored mid
series through the client's own `needsReDerive` and `viewportBaseFor` at each
candidate width and counts the rebuilds. Premise for W5; see D514.

    python scripts/heatmap_rederive_rate.py mids.psv
"""

from __future__ import annotations

import sys
from collections import defaultdict

TEX_ROWS = 4096
RING_CAPACITY = 2400
WIDTHS = (1024, 2048)
TIER_SECONDS = {0: 1, 1: 4, 2: 16, 3: 64, 4: 256}


def needs_rederive(base: int, viewport: int, budget: int) -> bool:
    offset = base - viewport
    return offset < 0 or offset > budget


def viewport_base_for(newest: int, lo: int, hi: int, width: int) -> int:
    budget = TEX_ROWS - width
    headroom = budget // 4
    centred = lo - (TEX_ROWS - (hi - lo)) // 2
    offset = min(max(newest - centred, headroom), budget - headroom)
    return newest - offset


def replay(mids: list[int], width: int) -> int:
    """Rebuilds the live path would run over this mid series at this width."""
    budget = TEX_ROWS - width
    bases = [mid - width // 2 for mid in mids]
    viewport: int | None = None
    rebuilds = 0
    for i, base in enumerate(bases):
        if viewport is None:
            viewport = viewport_base_for(base, base, base + width, width)
            continue
        if not needs_rederive(base, viewport, budget):
            continue
        held = bases[max(0, i - RING_CAPACITY + 1) : i + 1]
        lo, max_base = min(held), max(held)
        nxt = viewport_base_for(base, lo, max_base + width, width)
        if nxt != viewport:
            rebuilds += 1
            viewport = nxt
    return rebuilds


def main(path: str) -> int:
    series: dict[tuple[str, int], list[int]] = defaultdict(list)
    span: dict[tuple[str, int], list[int]] = {}
    with open(path, encoding="ascii") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            instrument, tier, epoch_ms, mid = line.split("|")
            key = (instrument, int(tier))
            series[key].append(int(mid))
            stamps = span.setdefault(key, [int(epoch_ms), int(epoch_ms)])
            stamps[0] = min(stamps[0], int(epoch_ms))
            stamps[1] = max(stamps[1], int(epoch_ms))
    print(f"{'instrument':<12}{'tier':>5}{'frames':>9}{'days':>7}" + "".join(f"{w:>10} rebuilds/day" for w in WIDTHS))
    for key in sorted(series):
        instrument, tier = key
        mids = series[key]
        days = (span[key][1] - span[key][0]) / 86_400_000 or 1.0
        cells = "".join(f"{replay(mids, w) / days:>23.1f}" for w in WIDTHS)
        print(f"{instrument:<12}{tier:>5}{len(mids):>9}{days:>7.1f}{cells}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

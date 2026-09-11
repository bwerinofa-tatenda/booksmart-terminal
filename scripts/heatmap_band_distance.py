"""Where the heatmap's resting levels sit relative to the mid, out of band included.

Reads ``instrument|epoch_ms|hex`` lines, the ``psql -A -t -F '|'`` form of a
``select instrument, ..., encode(frame,'hex') from public.heatmap_columns``,
and reports the distance-from-mid distribution of resting levels per
instrument. A stored frame holds the band only, so the out-of-band half is
inferred from persistence and every out-of-band figure it prints is a lower
bound. The method, its limits and what the week measured are D514.

    PYTHONPATH=src python scripts/heatmap_band_distance.py frames.psv [period_s]
"""

from __future__ import annotations

import sys
from collections import defaultdict

from booksmart.heatmap.column import FLAG_NO_MID, FLAG_SATURATED, decode_column

BIN_EDGES = (512, 1024, 2048, 4096)
BIN_LABELS = ("0-512", "512-1024", "1024-2048", "2048-4096", "4096+")
WIDTHS = (1024, 2048, 4096)
PERSISTENT_SECONDS = 3600
CARRY_SECONDS = 24 * 3600
TICK_SIZE = {"GC": 0.10, "ES": 0.25, "NQ": 0.25}
MODULI = (4, 10)


def _bin(distance: int) -> int:
    for i, edge in enumerate(BIN_EDGES):
        if distance < edge:
            return i
    return len(BIN_EDGES)


def load(path: str) -> tuple[dict[str, list], dict[str, int]]:
    frames: dict[str, list] = defaultdict(list)
    saturated: dict[str, int] = defaultdict(int)
    with open(path, encoding="ascii") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            instrument, _epoch, hexframe = line.split("|", 2)
            column = decode_column(bytes.fromhex(hexframe))
            if column.flags & FLAG_NO_MID:
                continue
            if column.flags & FLAG_SATURATED:
                saturated[instrument] += 1
            frames[instrument].append(column)
    return frames, saturated


def episodes(cols: list) -> list[tuple]:
    """(level, start, last_seen, size, gone_at) per resting episode.

    Frames in (last_seen, gone_at) are out of band by construction: an in-band
    frame with the level present would have advanced last_seen, and one with
    it absent is gone_at.
    """
    active: dict[tuple[int, int], list] = {}
    out: list[tuple] = []
    for i, col in enumerate(cols):
        lo, hi = col.base_tick, col.band_top_tick
        for level in list(active):
            if not lo <= level[1] < hi:
                continue
            size = col.levels.get(level)
            if size is None:
                state = active.pop(level)
                out.append((level, state[0], state[1], state[2], i))
            else:
                active[level][1] = i
                active[level][2] = size
        for level, size in col.levels.items():
            if level not in active:
                active[level] = [i, i, size]
    for level, state in active.items():
        out.append((level, state[0], state[1], state[2], len(cols)))
    return out


class Hist:
    def __init__(self) -> None:
        self.count = [0] * len(BIN_LABELS)
        self.size = [0] * len(BIN_LABELS)

    def shares(self, field: str) -> list[float]:
        values = getattr(self, field)
        total = sum(values) or 1
        return [v / total for v in values]


def analyse(cols: list, persistent_frames: int, carry_frames: int):
    """Distance histograms, plus the tick residues where they are answerable.

    ``residues`` is None for a quantised frame rather than a number. A level's
    key is its ROW's low edge and the origin snaps to the row grid, so every
    key is a multiple of the quantum and the histogram would read 100% in
    bucket 0. The tick an order sat on is discarded at encode time, so this is
    the question being unanswerable and not an arithmetic slip to correct.
    """
    mids = [c.mid_tick for c in cols]
    hists = {
        key: Hist()
        for key in ("all.strict", "all.carry", "persistent.strict", "persistent.carry")
    }
    quantised = any(c.price_per_row != 1 for c in cols)
    residues = None if quantised else {m: [0] * m for m in MODULI}
    eps = episodes(cols)
    persistent_count = 0
    for level, start, last_seen, size, gone_at in eps:
        tick = level[1]
        persistent = last_seen - start + 1 >= persistent_frames
        strict_targets = [hists["all.strict"], hists["all.carry"]]
        carry_targets = [hists["all.carry"]]
        if persistent:
            persistent_count += 1
            strict_targets += [hists["persistent.strict"], hists["persistent.carry"]]
            carry_targets.append(hists["persistent.carry"])
            if residues is not None:
                weight = size * (last_seen - start + 1)
                for m in MODULI:
                    residues[m][tick % m] += weight
        for i in range(start, last_seen + 1):
            b = _bin(abs(tick - mids[i]))
            for h in strict_targets:
                h.count[b] += 1
                h.size[b] += size
        for i in range(last_seen + 1, min(gone_at, last_seen + 1 + carry_frames)):
            b = _bin(abs(tick - mids[i]))
            for h in carry_targets:
                h.count[b] += 1
                h.size[b] += size
    return hists, residues, len(eps), persistent_count


def mid_stats(cols: list, window: int) -> tuple[int, int]:
    mids = [c.mid_tick for c in cols]
    total = max(mids) - min(mids)
    worst = 0
    for i in range(len(mids)):
        part = mids[i : i + window]
        worst = max(worst, max(part) - min(part))
    return total, worst


def main(path: str, period_s: int) -> int:
    persistent_frames = max(1, PERSISTENT_SECONDS // period_s)
    carry_frames = max(1, CARRY_SECONDS // period_s)
    frames, saturated = load(path)
    for instrument in sorted(frames):
        cols = frames[instrument]
        tick_size = TICK_SIZE.get(instrument[:2], 0.25)
        total, worst_day = mid_stats(cols, carry_frames)
        hists, residues, n_eps, n_persistent = analyse(cols, persistent_frames, carry_frames)
        print(f"\n===== {instrument}: {len(cols)} frames with a mid at {period_s} s =====")
        print(f"   saturated frames        : {saturated[instrument]} (size weights clipped there)")
        print(f"   mid range over the file : {total} ticks ({total * tick_size:.1f} pts)")
        print(f"   worst 24 h mid range    : {worst_day} ticks ({worst_day * tick_size:.1f} pts)")
        print(f"   resting episodes        : {n_eps}, {n_persistent} of them >= 1 h")
        print(f"   {'distance bin':<24}" + "".join(f"{lab:>12}" for lab in BIN_LABELS))
        for key, hist in hists.items():
            for field in ("count", "size"):
                row = hist.shares(field)
                print(f"   {key + '/' + field:<24}" + "".join(f"{100 * v:11.1f}%" for v in row))
        strict = hists["persistent.strict"]
        carry = hists["persistent.carry"]
        print("   capture of persistent level-frames by band width (strict / carry):")
        for width in WIDTHS:
            half = width // 2
            for field in ("count", "size"):
                s = sum(strict.shares(field)[: _bin(half - 1) + 1])
                c = sum(carry.shares(field)[: _bin(half - 1) + 1])
                print(f"      +/-{half:>5} ticks {field:<6}: {100 * s:5.1f}% / {100 * c:5.1f}%")
        if residues is None:
            # A file can straddle the deploy, so report the set rather than one.
            quanta = sorted({c.price_per_row for c in cols})
            print(f"   persistent size by tick residue: NOT AVAILABLE at quanta {quanta}.")
            print("      The key is the row's low edge, so every residue is 0 by construction")
            print("      and the tick an order sat on was discarded at encode time (D561).")
            continue
        print("   persistent size by tick residue (what row binning would merge):")
        for m in MODULI:
            total_w = sum(residues[m]) or 1
            cells = "  ".join(f"{r}:{100 * w / total_w:5.1f}%" for r, w in enumerate(residues[m]))
            print(f"      mod {m:<3}: {cells}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 256))

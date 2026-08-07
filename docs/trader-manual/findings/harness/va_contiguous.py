"""Value areas by two constructions, for the C-087 follow-up.

Reads a price-volume histogram on standard input as CSV with the columns
hist, product, instrument, d_et, p, v. Writes one row per histogram and
session on standard output, carrying both constructions side by side.

PERCENTILE. The band between the 15th and the 85th percentile of volume,
walking price upward. This reproduces harness/value_areas.sql exactly, so
running it against the same histogram is a check on this script.

CONTIGUOUS. The classic band. Start at the point of control. Compare the two
levels above the band against the two levels below. Add the heavier pair.
Repeat until the band holds 70 percent of the volume.

Both enclose 70 percent, so the constructions differ only in contiguity and in
the growth rule.

Two choices are stated because the data forces them and neither is standard.
The walk visits OCCUPIED levels, not every tick, because a profile built from
one price per minute bar leaves most ticks empty and a pair of empty ticks
would carry no information. Ties in the pair comparison go upward, and ties
for the point of control go to the level nearest the middle of the range.
"""

import csv
import sys
from itertools import groupby

SHARE = 0.70
LOWER = 0.15
UPPER = 0.85


def percentile_band(levels):
    """Return (val, vah, poc) for the 15th to 85th percentile construction."""
    total = sum(v for _, v in levels)
    val = vah = levels[-1][0]
    seen = 0.0
    got_val = False
    for price, vol in levels:
        seen += vol
        if not got_val and seen >= LOWER * total:
            val = price
            got_val = True
        if seen >= UPPER * total:
            vah = price
            break
    return val, vah, poc_of(levels)


def poc_of(levels):
    """Heaviest level, ties broken toward the middle of the price range."""
    mid = (len(levels) - 1) / 2.0
    best = max(range(len(levels)), key=lambda i: (levels[i][1], -abs(i - mid)))
    return levels[best][0]


def contiguous_band(levels):
    """Return (val, vah, poc) for the classic band grown out of the point of control."""
    n = len(levels)
    total = sum(v for _, v in levels)
    mid = (n - 1) / 2.0
    seat = max(range(n), key=lambda i: (levels[i][1], -abs(i - mid)))
    lo = hi = seat
    held = levels[seat][1]
    while held < SHARE * total and (lo > 0 or hi < n - 1):
        up = sum(levels[hi + k][1] for k in range(1, min(2, n - 1 - hi) + 1)) if hi < n - 1 else -1.0
        dn = sum(levels[lo - k][1] for k in range(1, min(2, lo) + 1)) if lo > 0 else -1.0
        if up >= dn:
            step = min(2, n - 1 - hi)
            held += sum(levels[hi + k][1] for k in range(1, step + 1))
            hi += step
        else:
            step = min(2, lo)
            held += sum(levels[lo - k][1] for k in range(1, step + 1))
            lo -= step
    return levels[lo][0], levels[hi][0], levels[seat][0]


def main():
    sys.stdout.reconfigure(newline="")
    reader = csv.DictReader(sys.stdin)
    writer = csv.writer(sys.stdout)
    writer.writerow(
        ["hist", "product", "instrument", "d_et", "levels",
         "val_p", "vah_p", "poc_p", "val_c", "vah_c", "poc_c"]
    )

    def key(row):
        return (row["hist"], row["product"], row["instrument"], row["d_et"])

    for (hist, product, instrument, d_et), rows in groupby(reader, key):
        levels = sorted((float(r["p"]), float(r["v"])) for r in rows)
        if len(levels) < 3:
            continue
        val_p, vah_p, poc_p = percentile_band(levels)
        val_c, vah_c, poc_c = contiguous_band(levels)
        writer.writerow(
            [hist, product, instrument, d_et, len(levels),
             val_p, vah_p, poc_p, val_c, vah_c, poc_c]
        )


if __name__ == "__main__":
    main()

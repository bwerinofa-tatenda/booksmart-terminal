"""The BKH2 column codec: pure, offline, no I/O and no clock.

BKH2 is the STORED format. It carries BKH1's header fields plus four the store
needs, and a SPARSE payload instead of BKH1's dense interleaved plane, so the
two carry different magics and a divergence between them is visible in the
first four bytes. The layout is the frame table in
``tasks/book-persistence-plan.md``; the rules below are A-D8 (band), A-D9
(whole frame stored, sorted entries, fixed fields), A-D10 (header-only frame)
and A-D11 (``scale_ref``).
"""

from __future__ import annotations

import struct
from collections.abc import Iterable
from dataclasses import dataclass

MAGIC = b"BKH2"
VERSION = 2
HEADER_SIZE = 40
ENTRY_SIZE = 4
#: A-D8's band, as the default a caller naming no width gets. Per product since
#: W5 (``ProductSpec.heatmap_band_rows``, 2048 on all three since D553), and every frame
#: carries its own ``row_count``, header-only ones included (A-D9).
ROW_COUNT = 1024
#: Both a level size and ``dropped`` are u16, so both saturate here.
MAX_U16 = 65_535

FLAG_RESYNC = 0x01
FLAG_UNSEEDED = 0x02
FLAG_SATURATED = 0x04
FLAG_SUSPECT = 0x08
FLAG_DIVERGED = 0x10
FLAG_UNCONFIRMED = 0x20
FLAG_PARTIAL = 0x40
FLAG_NO_MID = 0x80

_SIDE_BIT = 0x8000
_ROW_MASK = 0x7FFF

# magic, version, flags, symbol_id, price_per_row, reserved0, epoch_ms,
# base_tick, row_count, scale_ref, mid_tick, level_count, dropped, tier,
# reserved1, source_count.
_HEADER = struct.Struct("<4sBBHHHQiHHiHHBBH")
_ENTRY = struct.Struct("<HH")


@dataclass(frozen=True)
class DecodedHeader:
    """The 40-byte header alone, without walking the payload entries.

    The store's write path needs exactly two of these fields (``level_count``
    and ``dropped``) to fill the row's counter columns, and decoding the
    payload to read them would walk the whole band for nothing.

    NOTE: this is a READABILITY change and the docstring used to oversell it as
    a performance one, at "fifteen frames a second per product". The real rate is
    1.332 per second per product, which is what A4 step 5's success criterion 3
    cross-checks against: the five tier periods are (1, 4, 16, 64, 256) seconds
    and every tier emits on its own, so the rate is their reciprocals summed. At
    that rate walking 1024 entries costs microseconds per second. The extraction
    is worth having anyway; it is just not worth having for that reason.
    """

    version: int
    flags: int
    symbol_id: int
    price_per_row: int
    epoch_ms: int
    base_tick: int
    row_count: int
    scale_ref: int
    mid_tick: int
    level_count: int
    dropped: int
    tier: int
    source_count: int

    @property
    def band_top_tick(self) -> int:
        """One past the last tick the band covers, so ``[base_tick, top)``.

        The band is ``row_count * price_per_row`` ticks, not ``row_count``.
        Offline readers had the product written out by hand and two of them
        dropped the quantum, which is silent at 1 and wrong above it (D561).
        """
        return self.base_tick + self.row_count * self.price_per_row


@dataclass(frozen=True)
class DecodedColumn:
    """A decoded BKH2 frame, with levels re-keyed to absolute ticks.

    A level's key is the absolute tick of its ROW's low edge, so at a quantum
    above 1 the row covers ``[tick, tick + price_per_row)`` and the tick a
    contributing order sat on is not recoverable. D557.
    """

    version: int
    flags: int
    symbol_id: int
    price_per_row: int
    epoch_ms: int
    base_tick: int
    row_count: int
    scale_ref: int
    mid_tick: int
    level_count: int
    dropped: int
    tier: int
    source_count: int
    levels: dict[tuple[int, int], int]

    @property
    def band_top_tick(self) -> int:
        """One past the last tick the band covers. See ``DecodedHeader``."""
        return self.base_tick + self.row_count * self.price_per_row


def band_origin(mid_tick: int, row_count: int, price_per_row: int) -> int:
    """The absolute tick of the band's first row, snapped to the row grid (DQ3).

    Shared rather than inlined because the sampler's ``scale_ref`` window has to
    select exactly the band the frame carries, and two copies of this that drift
    put the p99 over a different set of levels with nothing raising.
    """
    return (mid_tick // price_per_row - row_count // 2) * price_per_row


def encode_column(
    *,
    epoch_ms: int,
    mid_tick: int | None,
    levels: Iterable[tuple[int, int, int]],
    scale_ref: int = 1,
    tier: int = 0,
    diverged_fraction: int = 0,
    source_count: int = 1,
    flags: int = 0,
    row_count: int = ROW_COUNT,
    price_per_row: int = 1,
) -> bytes:
    """Pack one column into a BKH2 frame.

    ``levels`` is ``(side, abs_tick, size)`` with side 0 for bid and 1 for ask,
    in any order. ``mid_tick`` of ``None`` means no mid was available and
    produces the header-only frame A-D10 defines.

    ``row_count`` is the band, and it is a parameter rather than the module
    constant because the sampler already had its own and the two could not be
    made to agree; W5.

    ``price_per_row`` is how many ticks one row spans, per product (D557). It is
    never written as 0, which is reserved as the pre-D557 one-tick reading, and
    the band therefore covers ``row_count * price_per_row`` ticks.
    """
    if mid_tick is None:
        return _HEADER.pack(
            MAGIC, VERSION, flags | FLAG_NO_MID, 0, price_per_row, 0, epoch_ms,
            0, row_count, 1, 0, 0, 0, tier, diverged_fraction, source_count,
        )

    # DQ3: the band origin snaps to the row grid, so a difference of two base
    # ticks is always divisible by the quantum. Three client sites use that
    # quotient as an array index. ``mid_tick`` itself stays exact.
    base_tick = band_origin(mid_tick, row_count, price_per_row)
    base_row = base_tick // price_per_row
    sizes: dict[int, int] = {}
    dropped = 0
    for side, abs_tick, size in levels:
        row_offset = abs_tick // price_per_row - base_row
        if not 0 <= row_offset < row_count:
            # A-D8: out of band is dropped and counted, never clamped to an
            # edge row, because clamping paints a wall that does not exist.
            dropped += 1
            continue
        if size > MAX_U16:
            size = MAX_U16
            flags |= FLAG_SATURATED
        addr = (side << 15) | row_offset
        # DQ2: MAX, not SUM. ``scale_ref`` is a p99 over per-tick sizes, so a
        # row's value has to stay inside a tick's own distribution.
        if size > sizes.get(addr, -1):
            sizes[addr] = size

    # A-D9: sorted ascending by addr, so the fixture is deterministic and a
    # producer emitting duplicate addresses shows up as a sort violation.
    entries = sorted(sizes.items())
    header = _HEADER.pack(
        MAGIC, VERSION, flags, 0, price_per_row, 0, epoch_ms,
        base_tick, row_count, min(max(scale_ref, 1), MAX_U16), mid_tick,
        len(entries), min(dropped, MAX_U16), tier, diverged_fraction, source_count,
    )
    return header + b"".join(_ENTRY.pack(addr, size) for addr, size in entries)


def decode_header(frame: bytes) -> DecodedHeader:
    """Unpack the 40-byte header and stop there."""
    (
        magic, version, flags, symbol_id, price_per_row, _reserved0, epoch_ms,
        base_tick, row_count, scale_ref, mid_tick,
        level_count, dropped, tier, _reserved1, source_count,
    ) = _HEADER.unpack_from(frame, 0)
    if magic != MAGIC:
        raise ValueError(f"not a BKH2 frame: magic {magic!r}")

    return DecodedHeader(
        version=version,
        flags=flags,
        symbol_id=symbol_id,
        # DQ1: a literal zero is every frame written before D557, so it reads
        # as 1 rather than as a quantum.
        price_per_row=price_per_row or 1,
        epoch_ms=epoch_ms,
        base_tick=base_tick,
        row_count=row_count,
        scale_ref=scale_ref,
        mid_tick=mid_tick,
        level_count=level_count,
        dropped=dropped,
        tier=tier,
        source_count=source_count,
    )


def decode_column(frame: bytes) -> DecodedColumn:
    """Unpack a BKH2 frame, re-keying every level to its absolute tick."""
    header = decode_header(frame)

    levels: dict[tuple[int, int], int] = {}
    for i in range(header.level_count):
        addr, size = _ENTRY.unpack_from(frame, HEADER_SIZE + i * ENTRY_SIZE)
        side = 1 if addr & _SIDE_BIT else 0
        row = addr & _ROW_MASK
        levels[(side, header.base_tick + row * header.price_per_row)] = size

    return DecodedColumn(
        version=header.version,
        flags=header.flags,
        symbol_id=header.symbol_id,
        price_per_row=header.price_per_row,
        epoch_ms=header.epoch_ms,
        base_tick=header.base_tick,
        row_count=header.row_count,
        scale_ref=header.scale_ref,
        mid_tick=header.mid_tick,
        level_count=header.level_count,
        dropped=header.dropped,
        tier=header.tier,
        source_count=header.source_count,
        levels=levels,
    )

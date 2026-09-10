"""BKH2 codec tests (Part A phase A1).

The import of ``booksmart.heatmap.column`` sits inside each test body on
purpose, so the red commit that introduces this file contains no stub and each
test fails on its own ``ModuleNotFoundError``.

Every expectation here is transcribed from the frame table in
``tasks/book-persistence-plan.md`` ("### The BKH2 frame") and from decisions
A-D8, A-D9, A-D10 and A-D11, not from any implementation.
"""

import struct
from pathlib import Path

# The golden column, hand built. Level set, mid and header values below; the
# expected bytes were packed field by field from the frame table's offsets and
# now live in the fixture file, which A6's TypeScript decoder reads too. One
# artifact, version-controlled: never a second hand-maintained copy.
GOLDEN_EPOCH_MS = 1_700_000_000_000
GOLDEN_MID_TICK = 24_000
GOLDEN_BASE_TICK = GOLDEN_MID_TICK - 512  # A-D8
GOLDEN_SCALE_REF = 250
GOLDEN_SOURCE_COUNT = 1

# (side, abs_tick, size), side 0 bid and 1 ask, fed in an order that is neither
# insertion-sorted nor side-grouped.
GOLDEN_LEVELS = [
    (1, 24_001, 900),  # ask, row 513
    (0, 24_000, 700),  # bid, row 512
    (0, 23_487, 111),  # one tick below the band, dropped
    (1, 24_000, 42),  # ask, row 512, locked against the bid above
    (0, 23_488, 5),  # bid, row 0
    (1, 24_512, 222),  # one tick above the band, dropped
]

GOLDEN_PATH = Path(__file__).resolve().parents[1] / "fixtures" / "heatmap" / "bkh2_golden.bin"
GOLDEN_BYTES = GOLDEN_PATH.read_bytes()


def test_encode_golden_bytes():
    from booksmart.heatmap.column import encode_column

    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=GOLDEN_MID_TICK,
        levels=GOLDEN_LEVELS,
        scale_ref=GOLDEN_SCALE_REF,
        tier=0,
        source_count=GOLDEN_SOURCE_COUNT,
    )

    assert frame == GOLDEN_BYTES
    assert len(frame) == 40 + 4 * 4  # 40-byte header, four 4-byte entries


def test_header_field_offsets():
    from booksmart.heatmap.column import encode_column

    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=GOLDEN_MID_TICK,
        levels=GOLDEN_LEVELS,
        scale_ref=GOLDEN_SCALE_REF,
        tier=0,
        source_count=GOLDEN_SOURCE_COUNT,
    )

    assert frame[0:4] == b"BKH2"
    assert struct.unpack_from("<I", frame, 0)[0] == 0x32484B42
    assert struct.unpack_from("<B", frame, 4)[0] == 2  # version
    assert struct.unpack_from("<B", frame, 5)[0] == 0  # flags
    assert struct.unpack_from("<H", frame, 6)[0] == 0  # symbol_id, A-D9
    assert struct.unpack_from("<H", frame, 8)[0] == 1  # price_per_row, D557
    assert struct.unpack_from("<H", frame, 10)[0] == 0  # reserved0, A-D9
    assert struct.unpack_from("<Q", frame, 12)[0] == GOLDEN_EPOCH_MS
    assert struct.unpack_from("<i", frame, 20)[0] == GOLDEN_BASE_TICK
    assert struct.unpack_from("<H", frame, 24)[0] == 1024  # row_count
    assert struct.unpack_from("<H", frame, 26)[0] == GOLDEN_SCALE_REF
    assert struct.unpack_from("<i", frame, 28)[0] == GOLDEN_MID_TICK
    assert struct.unpack_from("<H", frame, 32)[0] == 4  # level_count
    assert struct.unpack_from("<H", frame, 34)[0] == 2  # dropped
    assert struct.unpack_from("<B", frame, 36)[0] == 0  # tier
    assert struct.unpack_from("<B", frame, 37)[0] == 0  # reserved1
    assert struct.unpack_from("<H", frame, 38)[0] == GOLDEN_SOURCE_COUNT


GOLDEN_FLAGGED_PATH = (
    Path(__file__).resolve().parents[1] / "fixtures" / "heatmap" / "bkh2_golden_flagged.bin"
)
GOLDEN_FLAGGED_BYTES = GOLDEN_FLAGGED_PATH.read_bytes()

# A second shared artifact, and the header fields the first one leaves at zero
# are the whole reason it exists. A6's phase review measured that moving
# ``flags``, or ``tier``, to any other zero-valued byte in the TypeScript builder
# and the TypeScript decoder TOGETHER left that suite green at 16/0: the first
# fixture carries both as zero, so it cannot tell the right offset from any other
# empty one, and ``flags`` is the field POC D10's render rule keys on.
# ``symbol_id``, ``reserved0`` and ``reserved1`` stay zero here because A-D9 says
# nothing ever writes them; the two a producer does write are now covered.
GOLDEN_FLAGGED_EPOCH_MS = 1_700_000_256_000
GOLDEN_FLAGGED_MID_TICK = 30_000
GOLDEN_FLAGGED_BASE_TICK = GOLDEN_FLAGGED_MID_TICK - 512  # A-D8
GOLDEN_FLAGGED_SCALE_REF = 500
GOLDEN_FLAGGED_SOURCE_COUNT = 61
GOLDEN_FLAGGED_TIER = 3
GOLDEN_FLAGGED_LEVELS = [
    (0, 30_000, 1234),  # bid, row 512
    (1, 30_001, 4321),  # ask, row 513
    (1, 29_487, 999),  # one tick below the band, dropped
]


def test_encode_golden_flagged_bytes():
    from booksmart.heatmap.column import FLAG_SATURATED, FLAG_UNSEEDED, encode_column

    frame = encode_column(
        epoch_ms=GOLDEN_FLAGGED_EPOCH_MS,
        mid_tick=GOLDEN_FLAGGED_MID_TICK,
        levels=GOLDEN_FLAGGED_LEVELS,
        scale_ref=GOLDEN_FLAGGED_SCALE_REF,
        tier=GOLDEN_FLAGGED_TIER,
        source_count=GOLDEN_FLAGGED_SOURCE_COUNT,
        flags=FLAG_UNSEEDED | FLAG_SATURATED,
    )

    assert frame == GOLDEN_FLAGGED_BYTES
    assert len(frame) == 40 + 2 * 4
    # Read back at the frame table's own offsets rather than through the decoder,
    # so a matching pair of offset mistakes cannot hide in a round trip.
    assert struct.unpack_from("<B", frame, 5)[0] == FLAG_UNSEEDED | FLAG_SATURATED
    assert struct.unpack_from("<B", frame, 36)[0] == GOLDEN_FLAGGED_TIER
    assert struct.unpack_from("<i", frame, 20)[0] == GOLDEN_FLAGGED_BASE_TICK
    assert struct.unpack_from("<H", frame, 32)[0] == 2  # level_count
    assert struct.unpack_from("<H", frame, 34)[0] == 1  # dropped


def test_out_of_band_levels_are_dropped_not_clamped():
    from booksmart.heatmap.column import decode_column, encode_column

    mid_tick = 24_000
    base_tick = mid_tick - 512
    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=mid_tick,
        levels=[
            (0, base_tick - 1, 111),  # below the band
            (0, mid_tick, 700),  # in band, row 512
            (1, base_tick + 1024, 222),  # above the band
        ],
        scale_ref=GOLDEN_SCALE_REF,
    )

    assert struct.unpack_from("<H", frame, 32)[0] == 1  # level_count
    assert struct.unpack_from("<H", frame, 34)[0] == 2  # dropped
    assert len(frame) == 40 + 4

    column = decode_column(frame)
    assert column.levels == {(0, mid_tick): 700}
    # Neither edge row carries the dropped size, on either side.
    assert (0, base_tick) not in column.levels
    assert (1, base_tick) not in column.levels
    assert (0, base_tick + 1023) not in column.levels
    assert (1, base_tick + 1023) not in column.levels
    assert 111 not in column.levels.values()
    assert 222 not in column.levels.values()


def test_saturation_sets_bit2():
    from booksmart.heatmap.column import FLAG_SATURATED, decode_column, encode_column

    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=GOLDEN_MID_TICK,
        levels=[(0, GOLDEN_MID_TICK, 70_000)],
        scale_ref=GOLDEN_SCALE_REF,
    )

    assert FLAG_SATURATED == 0x04
    assert struct.unpack_from("<B", frame, 5)[0] & FLAG_SATURATED
    column = decode_column(frame)
    assert column.flags & FLAG_SATURATED
    assert column.levels == {(0, GOLDEN_MID_TICK): 65_535}


def test_roundtrip():
    from booksmart.heatmap.column import decode_column, encode_column

    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=GOLDEN_MID_TICK,
        levels=GOLDEN_LEVELS,
        scale_ref=GOLDEN_SCALE_REF,
        tier=0,
        source_count=GOLDEN_SOURCE_COUNT,
    )
    column = decode_column(frame)

    assert column.levels == {
        (0, 23_488): 5,
        (0, 24_000): 700,
        (1, 24_000): 42,
        (1, 24_001): 900,
    }
    assert column.epoch_ms == GOLDEN_EPOCH_MS
    assert column.base_tick == GOLDEN_BASE_TICK
    assert column.mid_tick == GOLDEN_MID_TICK
    assert column.row_count == 1024
    assert column.scale_ref == GOLDEN_SCALE_REF
    assert column.level_count == 4
    assert column.dropped == 2
    assert column.tier == 0
    assert column.source_count == GOLDEN_SOURCE_COUNT
    assert column.symbol_id == 0
    assert column.version == 2


def test_entries_are_sorted_ascending_by_addr():
    from booksmart.heatmap.column import encode_column

    mid_tick = 24_000
    base_tick = mid_tick - 512
    # Fed in strictly DESCENDING address order: asks high to low, then bids.
    levels = [(1, base_tick + off, 100 + off) for off in (900, 600, 513)]
    levels += [(0, base_tick + off, 200 + off) for off in (1023, 512, 7, 0)]

    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=mid_tick,
        levels=levels,
        scale_ref=GOLDEN_SCALE_REF,
    )

    level_count = struct.unpack_from("<H", frame, 32)[0]
    assert level_count == 7
    addrs = [struct.unpack_from("<H", frame, 40 + 4 * i)[0] for i in range(level_count)]
    assert addrs == sorted(addrs)
    assert all(b > a for a, b in zip(addrs, addrs[1:], strict=False))
    # Bids (side 0) address below 0x8000, asks (side 1) at or above it.
    assert addrs == [0, 7, 512, 1023, 0x8000 | 513, 0x8000 | 600, 0x8000 | 900]


def test_dropped_saturates_and_scale_ref_is_never_zero():
    """The two frame-table field invariants the eight tests above do not reach.

    ``dropped`` is documented as saturating, which A-D9 restates ("including
    when `dropped` saturates at 65,535"), and ``scale_ref`` is documented as
    never 0 because a decoder divides by it.
    """
    from booksmart.heatmap.column import encode_column

    mid_tick = 24_000
    base_tick = mid_tick - 512
    out_of_band = ((0, base_tick - 1 - i, 10) for i in range(65_600))
    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=mid_tick,
        levels=out_of_band,
        scale_ref=0,
    )

    assert struct.unpack_from("<H", frame, 34)[0] == 65_535  # dropped, saturated
    assert struct.unpack_from("<H", frame, 32)[0] == 0  # level_count
    assert struct.unpack_from("<H", frame, 26)[0] == 1  # scale_ref, never 0


def test_decode_rejects_a_foreign_magic():
    """BKH1 and BKH2 carry different magics so a divergence is visible in the
    first four bytes rather than latent, which needs the decoder to look."""
    import pytest

    from booksmart.heatmap.column import decode_column, encode_column

    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=GOLDEN_MID_TICK,
        levels=GOLDEN_LEVELS,
        scale_ref=GOLDEN_SCALE_REF,
    )
    foreign = b"BKH1" + frame[4:]

    with pytest.raises(ValueError):
        decode_column(foreign)


def test_header_only_frame():
    from booksmart.heatmap.column import FLAG_NO_MID, decode_column, encode_column

    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=None,
        levels=[(0, 24_000, 700), (1, 24_001, 900)],
        scale_ref=GOLDEN_SCALE_REF,
        tier=3,
        source_count=61,
    )

    assert len(frame) == 40
    assert FLAG_NO_MID == 0x80
    assert struct.unpack_from("<H", frame, 32)[0] == 0  # level_count, A-D9
    assert struct.unpack_from("<H", frame, 24)[0] == 1024  # row_count, A-D9
    assert struct.unpack_from("<i", frame, 20)[0] == 0  # base_tick
    assert struct.unpack_from("<i", frame, 28)[0] == 0  # mid_tick
    assert struct.unpack_from("<H", frame, 26)[0] == 1  # scale_ref, never 0
    assert struct.unpack_from("<H", frame, 34)[0] == 0  # dropped
    assert struct.unpack_from("<B", frame, 5)[0] & FLAG_NO_MID

    column = decode_column(frame)
    assert column.levels == {}
    assert column.row_count == 1024
    assert column.scale_ref == 1
    assert column.tier == 3
    assert column.source_count == 61


def test_addr_packs_side_in_bit15():
    from booksmart.heatmap.column import decode_column, encode_column

    mid_tick = 24_000
    base_tick = mid_tick - 512
    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=mid_tick,
        levels=[(0, mid_tick, 700), (1, mid_tick, 42)],
        scale_ref=GOLDEN_SCALE_REF,
    )

    assert struct.unpack_from("<H", frame, 32)[0] == 2
    bid_addr = struct.unpack_from("<H", frame, 40)[0]
    ask_addr = struct.unpack_from("<H", frame, 44)[0]
    assert bid_addr == mid_tick - base_tick == 512
    assert ask_addr == 0x8000 | 512
    assert ask_addr - bid_addr == 0x8000

    column = decode_column(frame)
    assert column.levels == {(0, mid_tick): 700, (1, mid_tick): 42}


# W6 step 2, D557: a row spans ``price_per_row`` ticks. Every expectation below is
# transcribed from that step's decisions DQ1 to DQ3 and not from any
# implementation, and the quantum-4 numbers are stated here rather than computed.
Q = 4
Q_MID_TICK = 24_000
Q_ROW_COUNT = 1024
#: ``mid_tick // Q - row_count // 2`` back in ticks: (6000 - 512) * 4. DQ3.
Q_BASE_TICK = 21_952
#: The band is a count of ROWS, so it spans Q times as many ticks: [21952, 26048).
Q_BAND_TICKS = Q_ROW_COUNT * Q


def test_price_per_row_travels_at_offset_8():
    from booksmart.heatmap.column import HEADER_SIZE, decode_column, decode_header, encode_column

    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=Q_MID_TICK,
        levels=[(0, Q_MID_TICK, 700)],
        scale_ref=GOLDEN_SCALE_REF,
        price_per_row=Q,
    )

    # DQ1 spends the u32 at offset 8 as two u16, so the header does not grow and
    # no version bump is needed. Read at the frame table's offsets, not through
    # the decoder, so a matching pair of offset mistakes cannot hide.
    assert HEADER_SIZE == 40
    assert struct.unpack_from("<H", frame, 8)[0] == Q
    assert struct.unpack_from("<H", frame, 10)[0] == 0, "bytes 10-11 stay reserved"
    assert decode_header(frame).price_per_row == Q
    assert decode_column(frame).price_per_row == Q


def test_the_live_path_never_writes_a_zero_quantum():
    """Zero at offset 8 is the pre-D557 one-tick-per-row reading (DQ1)."""
    from booksmart.heatmap.column import decode_column, encode_column

    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=GOLDEN_MID_TICK,
        levels=GOLDEN_LEVELS,
        scale_ref=GOLDEN_SCALE_REF,
    )

    # A shipped producer that wrote zero would be indistinguishable from one that
    # has not shipped, which is the whole of what the field discriminates.
    assert struct.unpack_from("<H", frame, 8)[0] == 1
    assert decode_column(frame).price_per_row == 1


def test_a_legacy_zero_quantum_decodes_as_one():
    """DQ1's legacy reading, and the decoder needs it as much as the client does."""
    from booksmart.heatmap.column import decode_column, decode_header, encode_column

    current = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=GOLDEN_MID_TICK,
        levels=GOLDEN_LEVELS,
        scale_ref=GOLDEN_SCALE_REF,
    )
    legacy = bytearray(current)
    legacy[8:10] = b"\x00\x00"
    legacy = bytes(legacy)

    # Read as a literal zero, a row index would multiply out to nothing and the
    # whole band would decode onto base_tick, which is the archive going blank.
    assert decode_header(legacy).price_per_row == 1
    assert decode_column(legacy).price_per_row == 1
    assert decode_column(legacy).levels == decode_column(current).levels
    assert len(decode_column(legacy).levels) == 4


def test_a_header_only_frame_carries_the_quantum():
    """A-D10's frame is not exempt: DQ4 clears the client ring on a change."""
    from booksmart.heatmap.column import decode_column, encode_column

    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=None,
        levels=[(0, Q_MID_TICK, 700)],
        scale_ref=GOLDEN_SCALE_REF,
        price_per_row=Q,
    )

    # A no-mid bucket emitting 0 while live frames emit 4 would clear the ring on
    # every quiet bucket, discarding history nothing was wrong with.
    assert len(frame) == 40
    assert struct.unpack_from("<H", frame, 8)[0] == Q
    assert decode_column(frame).price_per_row == Q


def test_base_tick_snaps_to_the_row_grid():
    from booksmart.heatmap.column import encode_column

    def base_of(mid_tick: int) -> int:
        frame = encode_column(
            epoch_ms=GOLDEN_EPOCH_MS,
            mid_tick=mid_tick,
            levels=[],
            scale_ref=GOLDEN_SCALE_REF,
            price_per_row=Q,
        )
        assert struct.unpack_from("<i", frame, 28)[0] == mid_tick, "the mid stays exact"
        return struct.unpack_from("<i", frame, 20)[0]

    assert base_of(Q_MID_TICK) == Q_BASE_TICK
    assert Q_BASE_TICK % Q == 0

    # DQ3's property, and the reason it is mandatory rather than tidy: three
    # client sites divide a difference of two base ticks by the quantum and use
    # the result as an array index, so every such difference must be exact.
    assert base_of(Q_MID_TICK + 1) == Q_BASE_TICK
    assert base_of(Q_MID_TICK + 3) == Q_BASE_TICK
    assert base_of(Q_MID_TICK + 4) == Q_BASE_TICK + Q
    for mid in (Q_MID_TICK + 1, Q_MID_TICK + 3, Q_MID_TICK + 4, Q_MID_TICK - 7):
        assert (base_of(mid) - Q_BASE_TICK) % Q == 0


def test_ticks_inside_one_row_collapse_at_max():
    from booksmart.heatmap.column import decode_column, encode_column

    # Row 512 of this frame is ticks 24000 to 24003 inclusive.
    row_origin = Q_BASE_TICK + 512 * Q
    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=Q_MID_TICK,
        levels=[
            (0, row_origin, 300),
            (0, row_origin + 2, 900),
            (0, row_origin + 1, 100),
            (1, row_origin + 1, 50),
        ],
        scale_ref=GOLDEN_SCALE_REF,
        price_per_row=Q,
    )

    # DQ2. MAX, not SUM: scale_ref is a p99 over per-tick sizes, so a sum would
    # multiply row values by roughly four against an unchanged reference and
    # saturate the map, which is the D555 defect on the one product this is for.
    assert struct.unpack_from("<H", frame, 32)[0] == 2, "one entry per row per side"
    column = decode_column(frame)
    assert column.levels == {(0, row_origin): 900, (1, row_origin): 50}
    assert column.levels[(0, row_origin)] != 300 + 900 + 100
    assert struct.unpack_from("<H", frame, 34)[0] == 0, "a collapse is not a drop"


def test_the_band_spans_row_count_times_the_quantum():
    """The band is `row_count` ROWS, which is what the step buys: 4x the reach."""
    from booksmart.heatmap.column import decode_column, encode_column

    top_row_origin = Q_BASE_TICK + (Q_ROW_COUNT - 1) * Q
    frame = encode_column(
        epoch_ms=GOLDEN_EPOCH_MS,
        mid_tick=Q_MID_TICK,
        levels=[
            (0, Q_BASE_TICK - 1, 111),
            (0, Q_BASE_TICK, 5),
            (1, Q_BASE_TICK + Q_BAND_TICKS - 1, 222),
            (1, Q_BASE_TICK + Q_BAND_TICKS, 333),
        ],
        scale_ref=GOLDEN_SCALE_REF,
        price_per_row=Q,
    )

    # An encoder that kept a tick offset as its row index would admit 1024 TICKS
    # and drop the top three quarters of the band, silently, at a quarter reach.
    assert struct.unpack_from("<H", frame, 32)[0] == 2
    assert struct.unpack_from("<H", frame, 34)[0] == 2
    column = decode_column(frame)
    assert column.levels == {(0, Q_BASE_TICK): 5, (1, top_row_origin): 222}
    assert 111 not in column.levels.values()
    assert 333 not in column.levels.values()

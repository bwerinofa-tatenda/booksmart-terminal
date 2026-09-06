"""W5: the band a product emits, read off the frame rather than off the spec.

How far resting size sits from the mid is an instrument fact, so the band is
per product (D514). Gold and NQ carry 2,048 rows; ES keeps 1,024, where the
book is dense enough near the mid that a wider band buys almost nothing.

The arms pin the three SPEC values, read off the decoded header rather than off
the attribute. They do NOT reach the production wiring, which this file once
claimed they did: ``_column`` passes the width to ``encode_column`` itself. The
wiring is pinned in ``test_store_wiring`` and ``test_sampler``, one arm per pack
call.
"""

from booksmart.heatmap.column import DecodedColumn, decode_column, encode_column
from booksmart.products.base import ProductSpec
from booksmart.products.es import ES
from booksmart.products.gc import GC
from booksmart.products.nq import NQ

MID_TICK = 500_000
FAR_TICK = MID_TICK + 900


def _column(spec: ProductSpec) -> DecodedColumn:
    """One bid 900 ticks above the mid, packed at the product's own band."""
    return decode_column(
        encode_column(
            epoch_ms=1_800_000_000_000,
            mid_tick=MID_TICK,
            levels=[(0, FAR_TICK, 10)],
            row_count=spec.heatmap_band_rows,
        )
    )


def test_gold_keeps_a_level_900_ticks_from_the_mid():
    """W5's range half. At 1,024 rows the band is the mid plus or minus 512, so
    a level inside gold's own weekly range fell outside it and was dropped at
    the producer, before the client saw anything to draw."""
    column = _column(GC)

    assert column.row_count == 2048
    assert column.dropped == 0
    assert column.levels == {(0, FAR_TICK): 10}


def test_the_nasdaq_band_widens_with_gold():
    """D514: NQ's book thins out at the edges the same way gold's does."""
    column = _column(NQ)

    assert column.row_count == 2048
    assert column.dropped == 0
    assert column.levels == {(0, FAR_TICK): 10}


def test_the_sp_band_is_deliberately_left_narrow():
    """The control, and what says the widening is per product rather than
    global. ES drops the same level, which is the ruled behaviour: its resting
    size sits near the mid, so a second 1,024 rows would carry little and cost
    the client ring 9.8 MB to hold."""
    column = _column(ES)

    assert column.row_count == 1024
    assert column.dropped == 1
    assert column.levels == {}

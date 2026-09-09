"""W5: the band a product emits, read off the frame rather than off the spec.

How far resting size sits from the mid is an instrument fact, so the band is
per product (D514). All three shipped products now carry 2,048 rows; ES joined
them under D553, which also supplies the control below.

The arms pin the three SPEC values, read off the decoded header rather than off
the attribute. They do NOT reach the production wiring, which this file once
claimed they did: ``_column`` passes the width to ``encode_column`` itself. The
wiring is pinned in ``test_store_wiring`` and ``test_sampler``, one arm per pack
call.
"""

from dataclasses import replace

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


def test_the_sp_band_widens_too():
    """D553 reverses the ES half of D514. Both reasons it gave were refuted:
    the client ring is allocated at BAND_ROWS whatever ES emits, so the 9.8 MB
    is already paid, and the frame is sparse at 4 bytes per level, so row_count
    costs nothing on the wire."""
    column = _column(ES)

    assert column.row_count == 2048
    assert column.dropped == 0
    assert column.levels == {(0, FAR_TICK): 10}


def test_a_product_left_at_the_base_default_still_drops_the_far_level():
    """The control, and what says the widening is per product rather than
    global. The three arms above now agree, so an implementation that widened
    every product at once would pass all of them. Taking one override away is
    what still separates the cases: a product nobody has measured keeps
    ProductSpec's own default and cannot carry a level 900 ticks out."""
    unwidened = replace(ES, heatmap_band_rows=ProductSpec.heatmap_band_rows)

    column = _column(unwidened)

    assert column.row_count == 1024
    assert column.dropped == 1
    assert column.levels == {}

"""W5: the band a product emits, read off the frame rather than off the spec.

How far resting size sits from the mid is an instrument fact, so the band is
per product (D514). All three shipped products now carry 2,048 rows; ES joined
them under D553, which also supplies the control below.

The arms pin the three SPEC values, read off the decoded header rather than off
the attribute. They do NOT reach the production wiring, which this file once
claimed they did: ``_column`` passes the width to ``encode_column`` itself. The
wiring is pinned in ``test_store_wiring`` and ``test_sampler``, one arm per pack
call.

Since D557 the band is two spec fields rather than one, so its reach is
``heatmap_band_rows`` times ``heatmap_price_per_row`` ticks and both are here.
"""

from dataclasses import replace

from booksmart.heatmap.column import DecodedColumn, decode_column, encode_column
from booksmart.products.base import ProductSpec
from booksmart.products.es import ES
from booksmart.products.gc import GC
from booksmart.products.nq import NQ

MID_TICK = 500_000
FAR_TICK = MID_TICK + 900
#: 3,001 and not 3,000, so a row's low edge is not also the level's own tick.
NQ_FAR_TICK = MID_TICK + 3001


def _column(spec: ProductSpec, level_tick: int = FAR_TICK) -> DecodedColumn:
    """One bid above the mid, packed at the product's own band: rows and quantum."""
    return decode_column(
        encode_column(
            epoch_ms=1_800_000_000_000,
            mid_tick=MID_TICK,
            levels=[(0, level_tick, 10)],
            row_count=spec.heatmap_band_rows,
            price_per_row=spec.heatmap_price_per_row,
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


def test_the_nasdaq_row_spans_four_ticks():
    """D557 D1, and the whole of what W6 step 2 buys. NQ's tick is 0.25 index
    points, so 2,048 one-tick rows reach 1.73% of price; four ticks per row
    reach four times that at the same row count and the same bytes on the wire.
    """
    column = _column(NQ, NQ_FAR_TICK)

    assert column.price_per_row == 4
    assert column.dropped == 0, "3,001 ticks out is inside 2,048 four-tick rows"
    # The key is the ROW's low edge, so a level resting on 3,001 reports at
    # 3,000 and the tick it sat on is not recoverable above quantum 1 (D557).
    assert column.levels == {(0, NQ_FAR_TICK - 1): 10}


def test_the_quantum_is_per_product_like_the_width():
    """The control. Only NQ carries an override, so taking that one away is what
    separates a product asking for four ticks from a producer quantising the lot.
    """
    unquantised = replace(NQ, heatmap_price_per_row=ProductSpec.heatmap_price_per_row)

    assert _column(GC).price_per_row == 1
    assert _column(ES).price_per_row == 1

    column = _column(unquantised, NQ_FAR_TICK)

    assert column.price_per_row == 1
    assert column.dropped == 1, "3,001 ticks out is outside 2,048 one-tick rows"

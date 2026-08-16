"""A3 steps 1 and 2: the model's shape, and the writer knowing the table.

Both import inside the test body on purpose. ``HeatmapColumnModel`` does not
exist yet, and an import at module scope would collect-error the whole file
rather than fail these two tests, which is a different red and a worse one:
a collect error says nothing about which assertion is unmet.

Gate 2 BL2 in one line, and it is why this file exists at all: rev 2 made the
one irreversible phase the one phase with no red step, on the reasoning that
A3's instrument is a PowerShell harness needing Docker. That is true of the
policy assertions and false of everything here, which is ordinary pytest,
needs no database and runs in milliseconds.
"""

from __future__ import annotations

from sqlalchemy import BigInteger, Integer, LargeBinary, SmallInteger, Text
from sqlalchemy.types import DateTime


def test_tablename_is_heatmap_columns() -> None:
    from booksmart.core.models import HeatmapColumnModel

    assert HeatmapColumnModel.__tablename__ == "heatmap_columns"


def test_primary_key_is_exactly_ts_instrument_tier() -> None:
    """A-D26 and A-D3 together: one row per (bucket close, product, tier).

    EXACTLY, not merely containing. A surrogate ``id`` would let the same
    (ts, instrument, tier) be inserted twice, and the writer's upsert has
    nothing else to conflict on; two frames for one bucket is the corruption
    this key exists to make impossible. Same shape as MbpSnapshotModel, which
    is the model this one sits beside.
    """
    from booksmart.core.models import HeatmapColumnModel

    table = HeatmapColumnModel.__table__
    assert {column.name for column in table.primary_key.columns} == {
        "ts",
        "instrument",
        "tier",
    }


def test_column_set_and_types() -> None:
    """The seven columns A3 step 7 builds, each with the type it is built with.

    ``ts`` is TIMESTAMPTZ rather than a bigint of epoch milliseconds (A-D26).
    The frame's own header carries epoch ms; the table column is a timestamp so
    Timescale can chunk, compress and retain on it like every other hypertable
    here. ``frame`` is BYTEA, the packed column from A1's codec.
    """
    from booksmart.core.models import HeatmapColumnModel

    table = HeatmapColumnModel.__table__
    assert {column.name for column in table.columns} == {
        "ts",
        "instrument",
        "tier",
        "band_ticks",
        "level_count",
        "dropped",
        "frame",
    }

    expected = {
        "ts": DateTime,
        "instrument": Text,
        "tier": SmallInteger,
        "band_ticks": Integer,
        "level_count": Integer,
        "dropped": Integer,
        "frame": LargeBinary,
    }
    for name, kind in expected.items():
        assert isinstance(table.columns[name].type, kind), name

    # DateTime alone would also admit a naive column, which loses the offset on
    # every read; the whole plant is timezone-aware.
    assert table.columns["ts"].type.timezone is True
    # And SmallInteger is a subclass of Integer, so the tier assertion above
    # passes for a plain Integer too. Pin the narrow one.
    assert not isinstance(table.columns["tier"].type, BigInteger)


def test_batch_writer_knows_the_table() -> None:
    """A3 step 2. Registered under the name the retention and size lists use.

    Every other consumer, the retention target list, the hypertable size list,
    the migration, addresses this table as the string ``heatmap_columns``. The
    writer resolving that string to this model is what makes the four agree.
    """
    from booksmart.core.models import HeatmapColumnModel
    from booksmart.recorder.batch_writer import _TABLES

    assert _TABLES["heatmap_columns"] is HeatmapColumnModel

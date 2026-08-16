"""The heatmap column store: one encoded frame per bucket close, per tier.

``ts`` is the epoch of the bucket CLOSE (A-D26), so a row covers the half-open
span ``(ts - tier_period, ts]``. The primary key is the whole identity of a
frame, ``(ts, instrument, tier)``, with no surrogate id: a second row for that
tuple would be a duplicate of the same bucket, not a second observation of it.

Every column is NOT NULL. ``band_ticks``, ``level_count`` and ``dropped`` are
counters that are always known at encode time, and a NULL in any of them would
read as "unknown" for a frame that necessarily knows the answer. ``frame`` is
the encoded payload; a row without one is not a frame.

**Six-hour chunks**, not the default seven days. At a 7-day retention that is 28
live chunks of roughly 86,000 rows and 82 MB each at the measured N, so
retention expires in 6-hour steps. With a default chunk this table would drop
nothing at all until a whole week aged out, which is the opposite of what a
7-day window on the only firehose-rate BYTEA table is for.

``create_default_indexes => FALSE`` because the primary key already provides the
``ts`` index Timescale would otherwise add, and a second one on a table written
at 1 Hz per tier per product is pure write cost.

Compression follows ``0013_data_repository.py``'s pattern, not 0016's: 0016 is
policy-only and assumes ``timescaledb.compress`` is already set, and
``add_compression_policy`` fails on a table that never had it. ``segmentby`` is
``instrument, tier`` per A-D13, so a read for one product and one tier touches
its own segments. ``compress_orderby = 'ts DESC'`` is set EXPLICITLY even though
Timescale defaults to exactly that: the default is a dependency nothing in this
plan would catch changing, and one line removes it.

**This migration is inert with respect to the running system.** Nothing writes
``heatmap_columns`` until A4 turns ``heatmap_store_enabled`` on, and that flag
defaults to false on all three products. Applying it early is therefore safe in
both directions, which is the opposite of 0034's constraint.

The downgrade drops the table, and dropping a hypertable removes its retention
and compression jobs with it, so the two policies need no separate removal.

Revision ID: 0035
Revises: 0034
Create Date: 2026-08-16
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0035"
down_revision: Union[str, None] = "0034"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE public.heatmap_columns (
            ts            TIMESTAMPTZ  NOT NULL,
            instrument    TEXT         NOT NULL,
            tier          SMALLINT     NOT NULL,
            band_ticks    INTEGER      NOT NULL,
            level_count   INTEGER      NOT NULL,
            dropped       INTEGER      NOT NULL,
            frame         BYTEA        NOT NULL,
            PRIMARY KEY (ts, instrument, tier)
        );
        """
    )
    op.execute(
        "SELECT create_hypertable('public.heatmap_columns', 'ts', "
        "chunk_time_interval => INTERVAL '6 hours', "
        "create_default_indexes => FALSE);"
    )
    op.execute(
        """
        ALTER TABLE public.heatmap_columns SET (
            timescaledb.compress,
            timescaledb.compress_segmentby = 'instrument, tier',
            timescaledb.compress_orderby = 'ts DESC'
        );
        """
    )
    op.execute(
        "SELECT add_compression_policy('public.heatmap_columns', INTERVAL '12 hours');"
    )
    op.execute(
        "SELECT add_retention_policy('public.heatmap_columns', INTERVAL '7 days');"
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS public.heatmap_columns;")

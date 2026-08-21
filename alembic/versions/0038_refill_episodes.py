"""Create refill_episodes, the store for levels that absorb without moving.

D358. A level that keeps replacing what it loses is invisible to every table
already here, and the reason is structural rather than a gap in coverage:
``LiquidityMarker._flush_window`` skips any level whose net book change is
under the threshold, and a refilling level nets to about zero by construction.
So ``liquidity_dynamics`` holds no refill-shaped window and never has. This
table is the only place the ratio, duration and ending distributions can be
measured from, which is why all three phases are written and not just the
close: the shape of an episode over time is the measurement.

Plain table with a timestamp index, mirroring ``liquidity_dynamics`` rather
than the high-rate repository tables of 0013. It is deliberately NOT a
hypertable. The rate is one row per qualifying window per level, which is
nothing like ``trades`` or ``minute_bars``, and a hypertable would buy chunk
management for a table that will not need it.

**Apply this WITH the image that carries the writer, not after it.** Once
``booksmart.main`` subscribes ``_persist_liquidity_refill``, every episode is
queued against the key ``refill_episodes``. Without the table the batch flush
raises, which the writer catches and logs as ``recorder.batch_write_failed``,
and the whole batch for that key is dropped along with the ``on_loss`` record.
That is not a crash, so it will not be noticed from the outside; it is silent
data loss for the one signal that cannot be recovered from history. The
migration is safe to apply EARLY, on its own, ahead of the image: it creates a
table nothing yet writes.

Revision ID: 0038
Revises: 0037
Create Date: 2026-08-21
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0038"
down_revision: Union[str, None] = "0037"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS refill_episodes (
            id BIGSERIAL PRIMARY KEY,
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            price_level NUMERIC(12, 4) NOT NULL,
            side TEXT NOT NULL,
            phase TEXT NOT NULL,
            refill_windows INTEGER,
            consumed_total INTEGER,
            consumed_window INTEGER,
            display_size INTEGER,
            replenishment_ratio NUMERIC(10, 4),
            max_replenishment_ratio NUMERIC(10, 4),
            book_oscillation BOOLEAN,
            stacking_count INTEGER,
            pulling_count INTEGER,
            modal_clip_share NUMERIC(6, 4),
            mode_size INTEGER,
            distinct_sizes INTEGER,
            distance_ticks INTEGER,
            near_max_ticks INTEGER,
            at_key_level BOOLEAN,
            mid_price NUMERIC(12, 4),
            duration_seconds NUMERIC(10, 2),
            end_reason TEXT,
            window_seconds NUMERIC(8, 2),
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_refill_episodes_timestamp "
        "ON refill_episodes (timestamp);"
    )
    # Calibration reads one product's episodes at a time, and an episode is
    # identified by its level, so this is the shape every study query takes.
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_refill_episodes_lookup "
        "ON refill_episodes (instrument, price_level, timestamp);"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_refill_episodes_lookup;")
    op.execute("DROP INDEX IF EXISTS ix_refill_episodes_timestamp;")
    op.execute("DROP TABLE IF EXISTS refill_episodes;")

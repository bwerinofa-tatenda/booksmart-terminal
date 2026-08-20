"""Re-base ``minute_bars`` onto the opening edge of the minute it covers.

Rithmic labels a bar with the instant it ENDS: the frame carrying ``ssboe``
12:35 is the record of 12:34 to 12:35. That label was decoded and stored
unchanged from the initial commit, and no decision record defends it, so
``minute_bars.timestamp`` has always been a closing edge while every other
timestamp in the system - trade ``ts``, live ticks, ``backfill_vp`` prints, the
chart's own tick bucketing - is an opening edge. Measured across 13.9M live
prints on all three products, a trade in minute ``M`` lands inside the bar
labelled ``M+1`` between 99.26% and 99.63% of the time
(``docs/chart-marker-bar-axis-diagnosis-2026-08-20.md``).

This migration moves the stored rows to match the code, which moves in the same
deploy. There is no honest intermediate state, so the two ship together.

**Why this is a rebuild and not an UPDATE.** ``minute_bars`` is a compressed
hypertable partitioned on the very column being shifted, with primary key
``(timestamp, instrument)``. A plain ``UPDATE ... SET timestamp = timestamp -
INTERVAL '60 seconds'`` fails three ways at once: it is rejected on compressed
chunks, it moves rows across chunk boundaries, and it collides with the primary
key row already sitting 60 seconds back, because the unique index is checked per
row as the update walks the table. The mapping ``(T, I) -> (T - 60, I)`` is
injective, so a fresh table has no collisions by construction. Reading a
compressed hypertable is transparent, so the ``INSERT ... SELECT`` needs no
decompress bracket and none of the disk spike that 0024 had to accept.

**Index names are schema-global**, so the old table's indexes are renamed out of
the way before the new table claims those names. Miss one and the rebuilt table
carries a ``minute_bars_new_*`` name forever, while the archive keeps the
canonical one and the next migration to name that index finds the wrong table.

There are **three** and only two are written down. 0010 declares the primary key
and ``ix_minute_bars_lookup``; ``create_hypertable`` then adds a default time
index named for the table, ``minute_bars_timestamp_idx``, which appears in no
migration at all. A rebuild written by reading 0010 therefore hands over two
names and silently loses the third. That is what the first rehearsal run of this
migration caught, and it is the argument for rehearsing before the dark window
rather than discovering it inside one.

**Compression is re-established on the new table.** The policy job follows the
old hypertable through its rename, so without step 9 below the table that is
being written to would never compress.
``scripts/test_migrations_timescale.ps1``'s ``Assert-0016Objects`` asserts a
14-day compression policy on a hypertable named ``minute_bars`` and is what
catches a forgotten recreate.

**The pre-shift rows are kept, not dropped**, by operator ruling of 2026-08-20.
``scripts/pg_backup.ps1`` excludes ``minute_bars`` and ``deploy.ps1``'s rollback
covers images and ``frontend/dist`` only, never the database, so
``minute_bars_pre0037`` plus the dedicated dump taken in the dark window are the
only rollback that exists.

``downgrade()`` restores those rows exactly and DROPS the shifted table. Rows
written on the new axis after the migration are therefore lost by a rollback.
That is bounded by the time since the deploy and is healed from Rithmic by the
ordinary minute-bar gap backfill, which is why the archive is worth more than
those rows.

**Measured on production at 2026-08-20 11:45Z**, which is what the copy moves:
374,169 rows over 28 chunks, 25 of them compressed, 25 MB in total, spanning
2026-02-12 19:59Z to 2026-08-20 11:45Z across five instruments (GCQ6 99,149,
ESU6 90,772, NQU6 88,905, GCM6 76,609, GCZ6 18,734).

The table is small, so the rebuild takes seconds and the dark window is not
sized by the copy. What the window is for is the writer: ESU6, NQU6 and GCZ6
all carried a row stamped at the minute of the probe, so a feed left running
would append on the old axis behind the ``INSERT ... SELECT`` and those rows
would survive the swap one minute out of place, with nothing to distinguish
them afterwards. Re-run the probe before the window::

    docker compose -p booksmart exec -T timescaledb psql -U booksmart -d booksmart \\
      -c "SELECT count(*), min(timestamp), max(timestamp), count(DISTINCT instrument) FROM minute_bars;" \\
      -c "SELECT count(*), count(*) FILTER (WHERE is_compressed) FROM timescaledb_information.chunks WHERE hypertable_name='minute_bars';"

``data_coverage`` is deliberately NOT touched. Its ``minute_bar`` rows are
wall-clock spans, not copies of a bar label: ``CoverageTracker`` never sees a
minute bar, and the two writers in ``backfill/orchestrator.py`` emit the same
instants before and after this change. A blanket shift there would corrupt rows
that are currently exactly right.

Revision ID: 0037
Revises: 0036
Create Date: 2026-08-20
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0037"
down_revision: Union[str, None] = "0036"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Every column of minute_bars in DDL order (0010), named explicitly so the copy
# does not depend on ordinal position.
_COLUMNS = (
    "timestamp",
    "instrument",
    "exchange",
    "open",
    "high",
    "low",
    "close",
    "volume",
    "bid_volume",
    "ask_volume",
    "num_trades",
    "source",
    "created_at",
)


def _execute(sql: str) -> None:
    op.execute(sql)


def upgrade() -> None:
    # 1. A fresh hypertable with the same column definitions. No chunk interval
    #    is given, matching 0010, so both tables carry the same default.
    _execute("CREATE TABLE minute_bars_new (LIKE minute_bars INCLUDING DEFAULTS);")
    _execute(
        "SELECT create_hypertable("
        "'minute_bars_new', 'timestamp', "
        "migrate_data := true, "
        "if_not_exists := true"
        ");"
    )

    # 2. The shift itself. Only `timestamp` changes; every other value is carried
    #    across untouched, `created_at` included, so the archive stays readable.
    select_list = ", ".join(
        "timestamp - INTERVAL '60 seconds'" if column == "timestamp" else column
        for column in _COLUMNS
    )
    _execute(
        f"INSERT INTO minute_bars_new ({', '.join(_COLUMNS)}) "
        f"SELECT {select_list} FROM minute_bars;"
    )

    # 3. Free the global index names before the new table claims them. All THREE
    #    of them: renaming a table does not rename its indexes, so the archive
    #    would otherwise keep every canonical name.
    _execute("ALTER TABLE minute_bars RENAME TO minute_bars_pre0037;")
    _execute("ALTER INDEX minute_bars_pkey RENAME TO minute_bars_pre0037_pkey;")
    _execute(
        "ALTER INDEX ix_minute_bars_lookup RENAME TO ix_minute_bars_pre0037_lookup;"
    )
    _execute(
        "ALTER INDEX minute_bars_timestamp_idx"
        " RENAME TO minute_bars_pre0037_timestamp_idx;"
    )

    # 4. Swap in. The primary key is added after the rename so PostgreSQL names it
    #    `minute_bars_pkey` from the table it now sits on. The default time index
    #    is renamed rather than created, because `create_hypertable` already built
    #    it in step 1 and named it for `minute_bars_new`.
    _execute("ALTER TABLE minute_bars_new RENAME TO minute_bars;")
    _execute("ALTER TABLE minute_bars ADD PRIMARY KEY (timestamp, instrument);")
    _execute(
        "CREATE INDEX ix_minute_bars_lookup ON minute_bars (instrument, timestamp DESC);"
    )
    _execute(
        "ALTER INDEX minute_bars_new_timestamp_idx"
        " RENAME TO minute_bars_timestamp_idx;"
    )

    # 5. Compression, as 0013 set it up and 0016 widened it. The old policy job
    #    followed the archive through its rename and is left there.
    _execute(
        "ALTER TABLE minute_bars SET ("
        "timescaledb.compress, "
        "timescaledb.compress_segmentby = 'instrument'"
        ");"
    )
    _execute("SELECT add_compression_policy('minute_bars', INTERVAL '14 days');")


def downgrade() -> None:
    # The DROP takes the shifted table's own indexes with it, so all three names
    # are free again by the time the archive reclaims them.
    _execute("DROP TABLE IF EXISTS minute_bars CASCADE;")
    _execute("ALTER TABLE minute_bars_pre0037 RENAME TO minute_bars;")
    _execute("ALTER INDEX minute_bars_pre0037_pkey RENAME TO minute_bars_pkey;")
    _execute(
        "ALTER INDEX ix_minute_bars_pre0037_lookup RENAME TO ix_minute_bars_lookup;"
    )
    _execute(
        "ALTER INDEX minute_bars_pre0037_timestamp_idx"
        " RENAME TO minute_bars_timestamp_idx;"
    )

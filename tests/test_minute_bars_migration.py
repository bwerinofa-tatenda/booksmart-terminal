from __future__ import annotations

import importlib.util
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MIGRATION_PATH = PROJECT_ROOT / "alembic" / "versions" / "0010_add_minute_bars.py"
MIGRATION_0037_PATH = (
    PROJECT_ROOT / "alembic" / "versions" / "0037_minute_bars_opening_edge.py"
)


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0010", MIGRATION_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_0010_revision_chain():
    migration = _load_migration()

    assert migration.revision == "0010"
    assert migration.down_revision == "0009"


def test_0010_upgrade_creates_minute_bars_hypertable():
    sql = MIGRATION_PATH.read_text(encoding="utf-8")

    assert "CREATE TABLE IF NOT EXISTS minute_bars" in sql
    assert "PRIMARY KEY (timestamp, instrument)" in sql
    assert "create_hypertable(" in sql
    assert "'minute_bars', 'timestamp'" in sql
    assert "ix_minute_bars_lookup" in sql


def test_0010_downgrade_drops_minute_bars():
    sql = MIGRATION_PATH.read_text(encoding="utf-8")

    assert "DROP TABLE IF EXISTS minute_bars CASCADE" in sql


# --- 0037: re-base the stored rows onto the opening edge ---------------------
#
# There is no seam in this suite that can run TimescaleDB, so these are source
# tests, and the rehearsal in `scripts/test_migrations_timescale.ps1` is what
# proves the statements execute. What these can do that the rehearsal cannot is
# read the statements the way a reviewer would: the copy's column list is built
# by an f-string over `_COLUMNS`, and a column dropped from that tuple would
# lose a column of every row with nothing in the SQL text to see.


def _load_0037():
    spec = importlib.util.spec_from_file_location("migration_0037", MIGRATION_0037_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _statements(direction: str) -> list[str]:
    """Every statement `direction` sends, in order, with whitespace collapsed.

    Recorded off the module's `op` rather than read out of the file, so the
    generated INSERT is inspected as the database will receive it.
    """
    module = _load_0037()
    recorded: list[str] = []

    class _RecordingOp:
        @staticmethod
        def execute(sql: object) -> None:
            recorded.append(" ".join(str(sql).split()))

    module.op = _RecordingOp
    getattr(module, direction)()
    return recorded


def _minute_bars_columns() -> list[str]:
    """The table's columns, read out of the DDL that created it.

    Deliberately NOT 0037's own `_COLUMNS`. Comparing the copy against the tuple
    it is generated from proves only that the tuple agrees with itself: a column
    dropped from it changes both sides of the comparison and the guard stays
    green. A mutation of exactly that shape survived the first version of this
    test, which is why the expectation now comes from elsewhere.

    No migration alters `minute_bars` after 0010, so this DDL is the whole of
    the schema. If one ever does, this parse stops being the truth and the
    failure lands here rather than on a column silently lost in a rebuild.
    """
    ddl = MIGRATION_PATH.read_text(encoding="utf-8")
    body = ddl.split("CREATE TABLE IF NOT EXISTS minute_bars (", 1)[1].split(");", 1)[0]
    columns = []
    for line in body.splitlines():
        name = line.strip().split(" ", 1)[0].rstrip(",")
        if name and name.upper() != "PRIMARY":
            columns.append(name)
    assert len(columns) == 13, f"DDL parse found {columns}"
    return columns


def _one(statements: list[str], fragment: str) -> str:
    matches = [s for s in statements if fragment in s]
    assert len(matches) == 1, f"expected exactly one statement with {fragment!r}"
    return matches[0]


def _at(statements: list[str], fragment: str) -> int:
    return statements.index(_one(statements, fragment))


def test_0037_revision_chain():
    migration = _load_0037()

    assert migration.revision == "0037"
    assert migration.down_revision == "0036"


def test_0037_shifts_the_timestamp_and_carries_every_other_column():
    """The copy moves `timestamp` back one minute and touches nothing else.

    This is the whole of the data migration, so it gets the strictest guard in
    the file. Both lists are compared by position against the table's real DDL:
    that pins the arity, the order, the single shift, and the fact that no other
    column is transformed on the way across. A column silently dropped here
    would be unrecoverable once the archive is eventually removed.
    """
    expected = _minute_bars_columns()
    insert = _one(_statements("upgrade"), "INSERT INTO minute_bars_new")

    head, _, tail = insert.partition(" SELECT ")
    select_list = tail.partition(" FROM ")[0]
    target_list = head[head.index("(") + 1 : head.rindex(")")]

    assert [c.strip() for c in target_list.split(",")] == expected
    assert [c.strip() for c in select_list.split(",")] == [
        "timestamp - INTERVAL '60 seconds'",
        *(c for c in expected if c != "timestamp"),
    ]


def test_0037_builds_the_copy_as_a_hypertable_before_filling_it():
    """A plain table would swap in cleanly and degrade every range query.

    Order matters as well as presence: promoting a table that already holds the
    rows has to move them into chunks under a stronger lock, which is exactly
    what a dark window is too short for.
    """
    statements = _statements("upgrade")

    assert _at(statements, "'minute_bars_new', 'timestamp'") < _at(
        statements, "INSERT INTO minute_bars_new"
    )


# The complete index set of the live hypertable, and how a rebuild has to hand
# each name over: (canonical name, the statement that frees it, the statement
# that re-establishes it on the swapped-in table).
#
# Measured on production 2026-08-20, and the third row is why this is a table
# rather than a pair of assertions:
#
#     indexname                 | where it comes from
#     --------------------------+---------------------------------------------
#     minute_bars_pkey          | PRIMARY KEY (timestamp, instrument), 0010
#     ix_minute_bars_lookup     | CREATE INDEX, 0010
#     minute_bars_timestamp_idx | create_hypertable(), named for the table
#
# `minute_bars_timestamp_idx` appears nowhere in 0010. TimescaleDB creates it as
# the default time index and names it after the table, so a rebuild written by
# reading the migration that created the table handles two of the three, and the
# copy silently keeps `minute_bars_new_timestamp_idx` while the archive walks off
# with the canonical name. That is not a cosmetic difference: the next migration
# to name the index would find it on the archive.
_INDEX_HANDOVER = (
    (
        "ALTER INDEX minute_bars_pkey RENAME TO minute_bars_pre0037_pkey;",
        "ADD PRIMARY KEY (timestamp, instrument)",
    ),
    (
        "ALTER INDEX ix_minute_bars_lookup RENAME TO ix_minute_bars_pre0037_lookup;",
        "CREATE INDEX ix_minute_bars_lookup ON minute_bars",
    ),
    (
        "ALTER INDEX minute_bars_timestamp_idx"
        " RENAME TO minute_bars_pre0037_timestamp_idx;",
        "ALTER INDEX minute_bars_new_timestamp_idx"
        " RENAME TO minute_bars_timestamp_idx;",
    ),
)


def test_0037_hands_every_global_index_name_over_at_the_swap():
    """Index names are schema-global, so the archive has to release each one
    before the swapped-in table can claim it.

    Miss one and the rebuilt table carries a `minute_bars_new_*` name forever,
    which nothing fails on at the time. The primary key is added AFTER the swap
    for the same reason: PostgreSQL derives its name from the table the
    constraint sits on.

    The third row of `_INDEX_HANDOVER` was found by the rehearsal in
    `scripts/test_migrations_timescale.ps1`, not by reading, which is the
    argument for running it before the deploy rather than during one.
    """
    statements = _statements("upgrade")
    swap = _at(statements, "ALTER TABLE minute_bars_new RENAME TO minute_bars;")

    assert _at(statements, "ALTER TABLE minute_bars RENAME TO minute_bars_pre0037;") < swap
    for freed, re_established in _INDEX_HANDOVER:
        assert _at(statements, freed) < swap
        assert _at(statements, re_established) > swap

    # Nothing may still answer to the scratch name once the swap is done. The
    # renames above are the only statements allowed to mention it at all.
    leftover = [
        s
        for s in statements[swap + 1 :]
        if "minute_bars_new" in s and "RENAME TO minute_bars" not in s
    ]
    assert not leftover, leftover


def test_0037_re_establishes_compression_on_the_table_being_written_to():
    """The old policy job follows the archive through its rename.

    So compression is not inherited by the swap: without these two statements
    the live table would never compress and the volume would grow without
    bound. The settings match `_enable_compression("minute_bars", "instrument")`
    in 0013 as widened to 14 days by 0016.
    """
    statements = _statements("upgrade")
    swap = _at(statements, "ALTER TABLE minute_bars_new RENAME TO minute_bars;")

    assert _at(statements, "timescaledb.compress_segmentby = 'instrument'") > swap
    assert _at(statements, "add_compression_policy('minute_bars', INTERVAL '14 days')") > swap


def test_0037_keeps_the_pre_shift_rows_and_downgrade_restores_them():
    """`minute_bars_pre0037` is the only rollback this table has.

    `scripts/pg_backup.ps1` excludes `minute_bars` and `deploy.ps1`'s rollback
    never touches the database, so an upgrade that dropped anything would make
    the shift irreversible. Kept by operator ruling of 2026-08-20.
    """
    assert not [s for s in _statements("upgrade") if "DROP" in s]

    down = _statements("downgrade")
    assert down[0] == "DROP TABLE IF EXISTS minute_bars CASCADE;"
    assert "ALTER TABLE minute_bars_pre0037 RENAME TO minute_bars;" in down
    # Every name the upgrade parked on the archive comes back, the implicit
    # hypertable index included. The DROP takes the shifted table's copies with
    # it, so these renames land on free names.
    assert "ALTER INDEX minute_bars_pre0037_pkey RENAME TO minute_bars_pkey;" in down
    assert (
        "ALTER INDEX ix_minute_bars_pre0037_lookup RENAME TO ix_minute_bars_lookup;"
        in down
    )
    assert (
        "ALTER INDEX minute_bars_pre0037_timestamp_idx"
        " RENAME TO minute_bars_timestamp_idx;" in down
    )


def test_0037_leaves_data_coverage_alone():
    """Deliberate, and the reverse of what the plan for this work called for.

    `data_coverage`'s `minute_bar` rows are wall-clock spans rather than copies
    of a bar label: `CoverageTracker` never sees a minute bar, and both writers
    in `backfill/orchestrator.py` emit the same instants before and after the
    axis change. A blanket shift there would corrupt rows that are currently
    exactly right, so this guard exists to stop one being added back.
    """
    for direction in ("upgrade", "downgrade"):
        assert not [s for s in _statements(direction) if "data_coverage" in s]

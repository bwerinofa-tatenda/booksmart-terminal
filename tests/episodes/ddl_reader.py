"""Read the DDL a migration actually ships, as text, and a model's columns.

Shared by the two persistence suites here because the check they run is the
same one: a row key with no column, or a column with no DDL, fails neither the
suite nor startup. It fails at the first flush in production, as
`recorder.batch_write_failed`, and it takes the whole batch with it.

Read the file text rather than executing `upgrade`, because that text is what
ships. A second copy of this parsing in the second suite would be a second
thing to drift, and a weakened gate is invisible while it stays green.
"""

from __future__ import annotations

import re
from pathlib import Path

from sqlalchemy.dialects import postgresql

VERSIONS = Path(__file__).resolve().parents[2] / "alembic" / "versions"


def ddl_columns(body: str) -> dict[str, tuple[str, bool]]:
    """`name -> (type as written, NOT NULL)`, from a CREATE TABLE body.

    Two normalisations, and both are spellings rather than differences.
    `BIGSERIAL` is how postgres writes an autoincrementing `BIGINT`, which is
    what `BigInteger(primary_key=True, autoincrement=True)` compiles to, and a
    `PRIMARY KEY` is `NOT NULL` by definition.
    """
    columns: dict[str, tuple[str, bool]] = {}
    for line in body.splitlines():
        match = re.match(r"\s*([a-z_]+)\s+([A-Z].*?),?\s*$", line)
        if match is None:
            continue
        name, rest = match.group(1), match.group(2)
        not_null = "NOT NULL" in rest or "PRIMARY KEY" in rest
        written = rest.replace("NOT NULL", "").replace("PRIMARY KEY", "").strip()
        columns[name] = (written.replace("BIGSERIAL", "BIGINT"), not_null)
    return columns


def created_columns(table: str) -> dict[str, tuple[str, bool]]:
    """The columns whichever migration creates `table` declares."""
    pattern = re.compile(rf"CREATE TABLE IF NOT EXISTS {table} \((.*?)\);", re.DOTALL)
    for path in sorted(VERSIONS.glob("0*.py")):
        match = pattern.search(path.read_text(encoding="utf-8"))
        if match is not None:
            return ddl_columns(match.group(1))
    raise AssertionError(f"no migration creates {table}")


def added_columns(table: str) -> dict[str, tuple[str, bool]]:
    """Columns any later migration bolts onto `table`.

    Reading only the CREATE was correct while one migration owned a table and
    silently wrong the moment a second one widened it: a model column added
    later would look like a column no migration ships, which is the exact
    failure this check exists to catch.
    """
    added: dict[str, tuple[str, bool]] = {}
    pattern = re.compile(
        rf"ALTER TABLE {table}\s+ADD COLUMN IF NOT EXISTS\s+([a-z_]+)\s+([^;]+?)\s*;",
        re.DOTALL,
    )
    for path in sorted(VERSIONS.glob("0*.py")):
        for match in pattern.finditer(path.read_text(encoding="utf-8")):
            written = " ".join(match.group(2).split())
            added[match.group(1)] = (
                written.replace("NOT NULL", "").strip(),
                "NOT NULL" in written,
            )
    return added


def shipped_columns(table: str) -> dict[str, tuple[str, bool]]:
    """Everything the migration chain leaves on `table`."""
    columns = created_columns(table)
    columns.update(added_columns(table))
    return columns


def model_columns(model: type) -> dict[str, tuple[str, bool]]:
    dialect = postgresql.dialect()
    return {
        column.name: (str(column.type.compile(dialect)), not column.nullable)
        for column in model.__table__.columns
    }


def reverses(filename: str) -> set[str]:
    """The objects one migration's `downgrade` names in a DROP.

    The only reader here that looks past `upgrade`, which is why it exists: a
    downgrade body replaced by `pass` leaves every other check in this module
    green, so the file reads as gated and is not. Names only, since what a
    downgrade has to get right is which object it removes.
    """
    source = (VERSIONS / filename).read_text(encoding="utf-8")
    match = re.search(r"^def downgrade\(\)[^:]*:\n(.*)\Z", source, re.M | re.DOTALL)
    assert match is not None, f"{filename} declares no downgrade"
    return set(
        re.findall(
            r"DROP (?:TABLE|INDEX|COLUMN) IF EXISTS ([a-z_]+)", match.group(1)
        )
    )


def chain_link(filename: str) -> tuple[str, str]:
    """The `(revision, down_revision)` a migration file declares."""
    source = (VERSIONS / filename).read_text(encoding="utf-8")
    revision = re.search(r'^revision(?::\s*str)?\s*=\s*"(\d+)"', source, re.M)
    down = re.search(r'^down_revision.*=\s*"(\d+)"', source, re.M)
    assert revision is not None and down is not None, f"{filename} declares no chain"
    return revision.group(1), down.group(1)

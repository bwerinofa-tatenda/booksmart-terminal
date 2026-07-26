"""Scope the three unscoped staging tables by product (bug register S12).

``staging_specialist_findings`` (2,853 rows), ``staging_fusion_panels`` (450) and
``staging_market_briefs`` (441) were keyed only by ``panel_id``/``cycle_id``, so
all three products interleave with no way to tell them apart. That is not a
cosmetic gap — it silently corrupts analysis:

    A specialist-degradation table built from these rows averages GC, ES and NQ
    together. Measured 2026-07-25, SVI usability ranges from 2.2% on ES to 57.9%
    on GC, and NQ's ``options`` no_call rate (86%) is an outlier against 33-44%
    elsewhere. The blended figures pointed at the wrong specialists entirely.

``staging_mech_directives`` already carries ``instrument`` and is the precedent
followed here (same name, same ``Text``, same nullability).

**Backfill, not just a column.** A nullable column added to a table with 3,744
existing rows leaves every historical row unattributable, which preserves the
exact defect for all data written before today. The rows ARE recoverable:
``staging_mech_directives`` carries both ``panel_id`` and ``instrument``, so a
join on ``panel_id`` restores scope for every row whose panel produced a
directive. Measured coverage: findings 1,890/2,853 (66.2%), fusion panels
315/450 (70.0%), briefs 314/441 (71.2%). The remainder have no directive row, so
``panel_id`` alone is maximal here — review confirmed that joins from the NULL
rows to ``staging_signal_attempts``, ``staging_signals`` and
``staging_mech_directives`` on ``panel_id``, plus cross-table propagation on
``cycle_id``, all return zero additional rows.

That is NOT the same as saying the remainder are unrecoverable. Roughly 75% of
them predate 2026-07-19 23:10, the moment ES and NQ first appear anywhere in the
database, and the pre-relaunch era is single-product ``GCQ6:COMEX``. An era arm
would lift coverage to ~92%, but it is an inference from documented absence
rather than a join, so it is deliberately NOT done here — it belongs in its own
migration, under its own operator sign-off, where it can be reasoned about
separately from a mechanical join.

Left NULLABLE deliberately. Making it NOT NULL would require inventing a value
for the unrecoverable rows, and a wrong product label is worse than an absent
one for exactly the analysis this column exists to enable.

**Deploy order is not optional.** Code that writes ``instrument`` against a
schema without the column does not degrade — it ABORTS brief generation:
``save_staging_specialist_findings`` swallows the insert error and returns 0,
the orchestrator treats 0 as a hard abort and returns ``None``, and that
surfaces only as a ``brief_failures`` row. So: migrate BEFORE deploying the
code, and revert the code BEFORE running ``downgrade()``. ``downgrade()`` is
SQL-correct but is not operationally reversible on its own.

Revision ID: 0025
Revises: 0024
Create Date: 2026-07-25
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0025"
down_revision: Union[str, None] = "0024"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_TABLES = (
    "staging_specialist_findings",
    "staging_fusion_panels",
    "staging_market_briefs",
)

# Backfill from the one staging table that was already scoped.
#
# A panel can produce several directive rows, and a panel is single-product by
# construction (panel_id is a per-process uuid4 stamped identically into
# staging_mech_directives and the three writers). The HAVING clause refuses to
# TRUST that invariant: with a plain DISTINCT, a panel_id carrying two
# instruments would silently resolve to whichever subquery row the planner
# reached first — a coin flip, no error, wrong label. That is precisely the
# failure class this migration exists to end, so an ambiguous panel is SKIPPED
# and left NULL, which already means "not recoverable" here.
#
# Verified zero ambiguous panels on this database at write time; the guard is
# for restored backups and other environments, where it has not been checked.
_BACKFILL = """
UPDATE booksmart_data.{table} AS t
   SET instrument = d.instrument
  FROM (
        SELECT panel_id, min(instrument) AS instrument
          FROM booksmart_data.staging_mech_directives
         WHERE panel_id IS NOT NULL AND instrument IS NOT NULL
         GROUP BY panel_id
        HAVING count(DISTINCT instrument) = 1
       ) AS d
 WHERE t.panel_id = d.panel_id
   AND t.instrument IS NULL
"""


def upgrade() -> None:
    conn = op.get_bind()
    for table in _TABLES:
        op.add_column(
            table,
            sa.Column("instrument", sa.Text(), nullable=True),
            schema="booksmart_data",
        )
        conn.execute(sa.text(_BACKFILL.format(table=table)))


def downgrade() -> None:
    for table in _TABLES:
        op.drop_column(table, "instrument", schema="booksmart_data")

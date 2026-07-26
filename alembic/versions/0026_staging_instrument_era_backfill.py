"""Backfill pre-relaunch staging rows as GC by era (bug register S12, part 2).

Migration 0025 added ``instrument`` and recovered scope by joining ``panel_id``
against ``staging_mech_directives``. That join is mechanical and exact, but it
can only reach rows whose panel produced a directive — and ``staging_mech_
directives`` itself only begins at the Plan-3 relaunch. Measured consequence:
the join recovered **zero** rows from the pre-relaunch era. Every one of the 892
pre-relaunch rows was left NULL.

This migration labels them ``GCQ6:COMEX`` on the evidence below. It is a
DOCUMENTED-RECORD INFERENCE, not a join, which is why it is a separate
migration under its own operator sign-off (granted 2026-07-25) rather than a
silent second UPDATE inside 0025.

**Why the era is single-product.** ES and NQ do not exist anywhere in this
database before the relaunch. Earliest ES/NQ artifact, measured across three
independently-scoped tables:

    staging_mech_directives   2026-07-19 23:11:06
    market_briefs             2026-07-19 23:11:06
    signal_attempts           2026-07-19 23:20:18

The cutoff here is ``2026-07-19 23:00+00`` — eleven minutes clear of the
earliest, so no ES or NQ row can fall inside the window.

**Why GCQ6:COMEX specifically, and why the window is bounded at BOTH ends.**
GC rolled contracts inside the wider history: ``signal_attempts`` holds
``GCM6:COMEX`` through 2026-05-26 and ``GCQ6:COMEX`` from 2026-06-04. A blanket
"pre-relaunch = GCQ6" would therefore mislabel anything older than the roll. It
does not bite on this database — the oldest NULL staging row is 2026-06-29, and
there are zero NULL rows before 2026-06-01 — but the lower bound is enforced in
SQL anyway, because this migration will also run against restored backups and
other environments where that has not been checked. Rows outside the verified
GCQ6 window stay NULL.

**Granularity.** Writes the exchange-qualified form to match the staging
convention (``staging_mech_directives``, ``staging_signals``,
``staging_signal_attempts`` all use ``GCQ6:COMEX``). Note that
``market_briefs`` in the same schema stores the ROOT form (``GC``) for the same
era — that inconsistency is bug-register S06 and is deliberately NOT resolved
here; following the staging precedent is what keeps old and new staging rows
joinable to each other.

Measured effect (2026-07-25): findings 705, fusion panels 97, briefs 90 — 892
rows, lifting per-product coverage from 66.2/70.0/71.2% to roughly 91/92/92%.
The rows that remain NULL are post-relaunch and genuinely ambiguous: they are
multi-product-era rows with no directive row, so NULL keeps its strict meaning
of "not recoverable", never "probably GC".

Revision ID: 0026
Revises: 0025
Create Date: 2026-07-25
"""

from datetime import datetime, timezone
from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0026"
down_revision: Union[str, None] = "0025"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_TABLES = (
    "staging_specialist_findings",
    "staging_fusion_panels",
    "staging_market_briefs",
)

_GC_ERA_LABEL = "GCQ6:COMEX"

# Bounded at BOTH ends on purpose — see the module docstring. The upper bound
# keeps ES/NQ out; the lower bound keeps the GCM6 era out.
#
# datetime objects, NOT strings: the async driver (asyncpg) binds timestamptz
# parameters by type and rejects a string outright, rather than coercing it.
_ERA_START = datetime(2026, 6, 4, tzinfo=timezone.utc)
_ERA_END = datetime(2026, 7, 19, 23, 0, tzinfo=timezone.utc)

_ERA_BACKFILL = """
UPDATE booksmart_data.{table}
   SET instrument = :label
 WHERE instrument IS NULL
   AND generated_at >= :era_start
   AND generated_at <  :era_end
"""

# Reverses exactly what upgrade() set. Safe here because 0025's panel_id join
# provably recovered NOTHING in this window, so every GCQ6:COMEX label inside it
# came from this migration. In an environment where that does not hold, this
# would also clear join-derived labels — re-running 0025's backfill restores
# them, since that join is deterministic.
_ERA_REVERT = """
UPDATE booksmart_data.{table}
   SET instrument = NULL
 WHERE instrument = :label
   AND generated_at >= :era_start
   AND generated_at <  :era_end
"""


def _run(sql: str) -> None:
    conn = op.get_bind()
    params = {
        "label": _GC_ERA_LABEL,
        "era_start": _ERA_START,
        "era_end": _ERA_END,
    }
    for table in _TABLES:
        conn.execute(sa.text(sql.format(table=table)), params)


def upgrade() -> None:
    _run(_ERA_BACKFILL)


def downgrade() -> None:
    _run(_ERA_REVERT)

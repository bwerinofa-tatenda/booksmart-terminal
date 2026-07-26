"""Widen ``system_metrics.value`` — ``pgdata_bytes`` outgrew numeric(14,4).

``numeric(14,4)`` caps the integer part at 10 digits, i.e. values below 10^10.
The ``db.pgdata_bytes`` gauge reached **9,999,563,799** and then crossed 10 GB,
after which every INSERT raised::

    numeric field overflow — a field with precision 14, scale 4 must round to
    an absolute value less than 10^10

The writer flushes a batch, so one oversized gauge failed the whole batch:
**all** metric writes stopped at 2026-07-24 17:16:20 and never resumed.

Downstream, this is also the root cause of the latched watchdog. The dead-man
switch reads ``MAX(time) FROM system_metrics WHERE component='heartbeat'``
(``monitoring/watchdog.py:29``), so with writes failing its ``last_seen`` froze
at that exact instant and ``stale_seconds`` grew forever. It was never a
watchdog defect — see bug register S22/S23.

Widening rather than clamping: the value is a real, honestly growing
measurement, and clamping would silently under-report database size. It is also
not specific to one gauge — ``hypertable_size.bbo_quotes`` is already at
7.9e9 and will hit the same ceiling shortly, so fixing only ``pgdata_bytes``
would just defer this. numeric(20,4) leaves ~10^16 bytes (10 PB) of headroom.

**TimescaleDB constraint:** ``ALTER COLUMN … TYPE`` is rejected outright on a
hypertable that has compressed chunks (``FeatureNotSupportedError: operation
not supported on hypertables with compressed chunks``). The chunks must be
decompressed first. Only the chunks that were *actually* compressed are
recompressed afterwards — the newest chunk is the active write target and is
deliberately left uncompressed, so blanket-compressing every chunk would change
behaviour rather than restore it.

Measured before writing this: 13 of 14 chunks compressed, 102 MB on disk,
~726 MB decompressed, against 299 GB free. The expansion is immaterial here.

Revision ID: 0024
Revises: 0023
Create Date: 2026-07-25
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0024"
down_revision: Union[str, None] = "0023"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_COMPRESSED_CHUNKS = sa.text(
    "SELECT format('%I.%I', chunk_schema, chunk_name) "
    "FROM timescaledb_information.chunks "
    "WHERE hypertable_schema = 'public' AND hypertable_name = 'system_metrics' "
    "AND is_compressed "
    "ORDER BY range_start"
)


def _retype(new_type: sa.types.TypeEngine, old_type: sa.types.TypeEngine) -> None:
    conn = op.get_bind()
    compressed = [row[0] for row in conn.execute(_COMPRESSED_CHUNKS)]

    for chunk in compressed:
        conn.execute(sa.text("SELECT decompress_chunk(CAST(:c AS regclass))"), {"c": chunk})

    op.alter_column(
        "system_metrics",
        "value",
        existing_type=old_type,
        type_=new_type,
        existing_nullable=False,
        schema="public",
    )

    # Restore exactly the prior compression state.
    for chunk in compressed:
        conn.execute(sa.text("SELECT compress_chunk(CAST(:c AS regclass))"), {"c": chunk})


def upgrade() -> None:
    _retype(sa.Numeric(20, 4), sa.Numeric(14, 4))


def downgrade() -> None:
    # Narrowing will fail if any stored value has outgrown numeric(14,4) —
    # which is the whole reason this migration exists. Left as a plain
    # reversal: if it errors, the data genuinely does not fit.
    _retype(sa.Numeric(14, 4), sa.Numeric(20, 4))

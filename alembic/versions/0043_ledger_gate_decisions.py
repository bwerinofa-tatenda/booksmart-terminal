"""Create ledger_gate_decisions, the record a threshold fit is computed from.

EI-5b. The gate's only record was an ``episodes.emission_check`` log line, and
docker rotates those, so a fit older than one rotation cannot be re-run. Every
evaluation is a row, not only those that armed: a store with the numerator
alone cannot say how often the gate was reached and refused. The two priors
ride along because the work order plans to move the half-life, and without
them decisions either side of that change pool silently. Plain table with a
timestamp index, mirroring 0040 and safe to apply early for its reasons.

Revision ID: 0043
Revises: 0042
Create Date: 2026-09-01
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0043"
down_revision: Union[str, None] = "0042"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE IF NOT EXISTS ledger_gate_decisions (
            id BIGSERIAL PRIMARY KEY,
            at TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            side TEXT NOT NULL,
            emit BOOLEAN NOT NULL,
            enabled BOOLEAN NOT NULL,
            conviction DOUBLE PRECISION NOT NULL,
            raw_conviction DOUBLE PRECISION NOT NULL,
            threshold DOUBLE PRECISION NOT NULL,
            conviction_met BOOLEAN NOT NULL,
            confirmation_is_new BOOLEAN NOT NULL,
            fresh_type TEXT,
            fresh_age_s DOUBLE PRECISION,
            decay_half_life_s DOUBLE PRECISION NOT NULL,
            freshness_window_s DOUBLE PRECISION NOT NULL,
            reason TEXT NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE
        );
        """
    )
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_ledger_gate_decisions_at "
        "ON ledger_gate_decisions (at);"
    )
    # A fit is scoped to one product and one side, then read in time order, so
    # this is the shape those queries take.
    op.execute(
        "CREATE INDEX IF NOT EXISTS ix_ledger_gate_decisions_lookup "
        "ON ledger_gate_decisions (instrument, side, at);"
    )


def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_ledger_gate_decisions_lookup;")
    op.execute("DROP INDEX IF EXISTS ix_ledger_gate_decisions_at;")
    op.execute("DROP TABLE IF EXISTS ledger_gate_decisions;")

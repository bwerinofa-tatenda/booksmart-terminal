"""The confirmed front-month contract, one row per product root.

Phase 1 of the volume-crossover roll gate. The runtime currently adopts
Rithmic's front-month flag verbatim, that flag carries no liquidity gate, and a
process restart is what applied a premature GC roll and stranded loaded GCQ6
chart history against GCV6 live bars. The gate decides; this table is where the
decision survives the restart.

``root_symbol`` is the whole primary key (D6, D7). The question this table
answers is "which contract is current", not "which contracts have been current",
so a second row per root would turn every read into a query with an ordering.
The roll history is a log concern.

``instrument`` is the exchange-qualified form, ``'GCZ6:COMEX'``. That is what a
bridge subscription takes, and storing the bare symbol would put a second
exchange-defaulting step between this row and the subscription that uses it.

Not a hypertable and no policies: at most one row per product, rewritten at most
once per roll.

**This migration is inert with respect to the running system.** Nothing reads or
writes ``active_contract`` until the phase-1 boot seed ships, and while
``RITHMIC_CONTRACT_OVERRIDE`` is set the seed neither reads nor writes it (D10).
So it is safe to apply ahead of the image, in both directions.

The downgrade drops the table.

Revision ID: 0036
Revises: 0035
Create Date: 2026-08-18
"""

from typing import Sequence, Union

from alembic import op

revision: str = "0036"
down_revision: Union[str, None] = "0035"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.execute(
        """
        CREATE TABLE public.active_contract (
            root_symbol   TEXT         NOT NULL,
            instrument    TEXT         NOT NULL,
            source        TEXT         NOT NULL,
            confirmed_at  TIMESTAMPTZ  NOT NULL,
            PRIMARY KEY (root_symbol)
        );
        """
    )


def downgrade() -> None:
    op.execute("DROP TABLE IF EXISTS public.active_contract;")

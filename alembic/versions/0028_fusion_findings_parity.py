"""Persist the LLM-vs-mechanical findings parity, not only its log line.

The mech sprint's headline measurement is per-key agreement between what the
six specialists said and what the six classifiers compute from the same ctx.
It was emitted as a single INFO line, computed BEHIND ``isEnabledFor(INFO)`` —
so a container at ``LOG_LEVEL=WARNING`` deleted the measurement itself, and
because the line was the only copy nothing downstream could tell "they agreed"
from "no one looked". Council F9; Decision E says persist both sides.

Home is ``staging_fusion_panels`` because that row is written on EVERY cycle in
every brief mode (a failure aborts the cycle), and it is keyed by the panel_id
the comparison is about. ``staging_mech_directives`` would have been the closer
semantic fit but it is not written in ``llm`` mode — exactly the Phase 4a dark
mode the measurement exists to serve.

  findings_agree     0..6, the count of keys agreeing on (state, degraded).
                     ``degraded`` is half the pair on purpose: every key's DEFER
                     state is also a legitimate computed state, so scoring
                     ``state`` alone manufactures agreement.
  findings_parity    the per-key detail, ``key=LLM|MECH`` with ``*`` marking
                     degraded and a trailing ``X`` marking a disagreement.
  findings_in_force  whether THIS row's fusion was computed from the mechanical
                     findings (``mech``/``mech_shadow``) or merely compared
                     against them (``llm``/``shadow``). Not derivable from
                     ``cycle_mode``, which carries the cycle TYPE
                     (live_bias / shadow_compare), not the brief mode.

All three nullable and NOT backfilled: rows written before this change carry no
comparison, and NULL means "not measured" — distinct from 0, which means
measured and in total disagreement.

Revision ID: 0028
Revises: 0027
Create Date: 2026-08-05
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0028"
down_revision: Union[str, None] = "0027"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"
_TABLE = "staging_fusion_panels"


def upgrade() -> None:
    op.add_column(
        _TABLE, sa.Column("findings_agree", sa.Integer(), nullable=True), schema=_SCHEMA
    )
    op.add_column(
        _TABLE, sa.Column("findings_parity", sa.Text(), nullable=True), schema=_SCHEMA
    )
    op.add_column(
        _TABLE,
        sa.Column("findings_in_force", sa.Boolean(), nullable=True),
        schema=_SCHEMA,
    )


def downgrade() -> None:
    op.drop_column(_TABLE, "findings_in_force", schema=_SCHEMA)
    op.drop_column(_TABLE, "findings_parity", schema=_SCHEMA)
    op.drop_column(_TABLE, "findings_agree", schema=_SCHEMA)

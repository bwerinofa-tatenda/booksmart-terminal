"""Add missing runtime persistence schema objects.

Revision ID: 0022
Revises: 0021
Create Date: 2026-07-19
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0022"
down_revision: Union[str, None] = "0021"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"


def upgrade() -> None:
    op.create_table(
        "staging_mech_directives",
        sa.Column("id", sa.BigInteger(), sa.Identity(), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("cycle_id", sa.Text(), nullable=True),
        sa.Column("panel_id", sa.Text(), nullable=True),
        sa.Column("instrument", sa.Text(), nullable=True),
        sa.Column("brief_mode", sa.Text(), nullable=False),
        sa.Column("regime", sa.Text(), nullable=True),
        sa.Column("bias", sa.Text(), nullable=True),
        sa.Column("conviction", sa.Text(), nullable=True),
        sa.Column("primary_p", sa.Float(), nullable=True),
        sa.Column("dimensions_aligned", sa.Integer(), nullable=True),
        sa.Column("invalidation", sa.Text(), nullable=True),
        sa.Column("squeeze_watch", sa.Text(), nullable=True),
        sa.Column("alt1_bias", sa.Text(), nullable=True),
        sa.Column("alt1_p", sa.Float(), nullable=True),
        sa.Column("alt1_activation", sa.Text(), nullable=True),
        sa.Column("alt2_bias", sa.Text(), nullable=True),
        sa.Column("alt2_p", sa.Float(), nullable=True),
        sa.Column("alt2_activation", sa.Text(), nullable=True),
        sa.Column("rules_fired", sa.Text(), nullable=True),
        sa.Column("digest_text", sa.Text(), nullable=True),
        sa.Column("brain_regime", sa.Text(), nullable=True),
        sa.Column("brain_bias", sa.Text(), nullable=True),
        sa.Column("brain_conviction", sa.Text(), nullable=True),
        sa.Column("brain_primary_p", sa.Float(), nullable=True),
        sa.Column("brain_malformed", sa.Boolean(), nullable=True),
        sa.Column("brain_text", sa.Text(), nullable=True),
        sa.Column("match_bias", sa.Boolean(), nullable=True),
        sa.Column("match_regime", sa.Boolean(), nullable=True),
        sa.Column("match_conviction", sa.Boolean(), nullable=True),
        sa.Column("generated_at", sa.DateTime(timezone=True), nullable=False),
        schema=_SCHEMA,
    )

    op.create_table(
        "regime_transitions",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("instrument", sa.Text(), nullable=False),
        sa.Column("axis", sa.Text(), nullable=False),
        sa.Column("window", sa.Text(), nullable=False),
        sa.Column("previous_label", sa.Text(), nullable=False),
        sa.Column("new_label", sa.Text(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("magnitude", sa.Float(), nullable=True),
        sa.Column("vol_regime", sa.Text(), nullable=True),
        sa.Column("window_fill_pct", sa.Float(), nullable=True),
        sa.Column("confirmed_minutes", sa.Integer(), nullable=False),
        sa.Column("grade", sa.Text(), nullable=True),
        sa.Column("conjunction_json", sa.Text(), nullable=True),
        sa.Column("advisory_sent", sa.Boolean(), nullable=False),
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_bd_regtrans_created_at",
        "regime_transitions",
        ["created_at"],
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_bd_regtrans_kind",
        "regime_transitions",
        ["kind"],
        schema=_SCHEMA,
    )

    op.add_column(
        "signal_attempts",
        sa.Column("decision_json", sa.Text(), nullable=True),
        schema=_SCHEMA,
    )
    op.add_column(
        "staging_signal_attempts",
        sa.Column("decision_json", sa.Text(), nullable=True),
        schema=_SCHEMA,
    )


def downgrade() -> None:
    op.drop_column("staging_signal_attempts", "decision_json", schema=_SCHEMA)
    op.drop_column("signal_attempts", "decision_json", schema=_SCHEMA)
    op.drop_table("regime_transitions", schema=_SCHEMA)
    op.drop_table("staging_mech_directives", schema=_SCHEMA)

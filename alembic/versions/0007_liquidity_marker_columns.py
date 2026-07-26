"""Add liquidity marker columns to liquidity_dynamics table.

Revision ID: 0007
Revises: 0006
Create Date: 2026-05-26

"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0007"
down_revision: Union[str, None] = "0006"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("liquidity_dynamics", sa.Column("order_count", sa.Integer, server_default="0"))
    op.add_column("liquidity_dynamics", sa.Column("stacking_count", sa.Integer, server_default="0"))
    op.add_column("liquidity_dynamics", sa.Column("pulling_count", sa.Integer, server_default="0"))
    op.add_column("liquidity_dynamics", sa.Column("dominant", sa.Text, nullable=True))
    op.add_column("liquidity_dynamics", sa.Column("implication", sa.Text, nullable=True))
    op.add_column("liquidity_dynamics", sa.Column("bucket_start", sa.Numeric(12, 4), nullable=True))
    op.add_column("liquidity_dynamics", sa.Column("bucket_end", sa.Numeric(12, 4), nullable=True))
    op.alter_column("liquidity_dynamics", "side", nullable=True)


def downgrade() -> None:
    op.alter_column("liquidity_dynamics", "side", nullable=False)
    op.drop_column("liquidity_dynamics", "bucket_end")
    op.drop_column("liquidity_dynamics", "bucket_start")
    op.drop_column("liquidity_dynamics", "implication")
    op.drop_column("liquidity_dynamics", "dominant")
    op.drop_column("liquidity_dynamics", "pulling_count")
    op.drop_column("liquidity_dynamics", "stacking_count")
    op.drop_column("liquidity_dynamics", "order_count")

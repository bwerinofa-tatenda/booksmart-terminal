"""Add iceberg_evaluation_reports table.

Revision ID: 0003
Revises: 0002
Create Date: 2026-05-03

"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "0003"
down_revision: Union[str, None] = "0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "iceberg_evaluation_reports",
        sa.Column("timestamp_ns", sa.BigInteger(), nullable=False),
        sa.Column("instrument", sa.Text(), nullable=False),
        sa.Column("iceberg_type", sa.Text(), nullable=False),
        sa.Column("prediction_method", sa.Text(), nullable=False),
        sa.Column("training_window_start_ns", sa.BigInteger(), nullable=False),
        sa.Column("training_window_end_ns", sa.BigInteger(), nullable=False),
        sa.Column("test_window_start_ns", sa.BigInteger(), nullable=False),
        sa.Column("test_window_end_ns", sa.BigInteger(), nullable=False),
        sa.Column("n_icebergs", sa.Integer(), nullable=False),
        sa.Column("n_tranches_evaluated", sa.Integer(), nullable=False),
        sa.Column("accuracy", sa.Numeric(10, 4), nullable=False),
        sa.Column("precision_score", sa.Numeric(10, 4), nullable=False),
        sa.Column("recall", sa.Numeric(10, 4), nullable=False),
        sa.Column("f1", sa.Numeric(10, 4), nullable=False),
        sa.Column("confusion_matrix", JSONB(), nullable=False),
        sa.Column("mae", sa.Numeric(14, 2), nullable=False),
        sa.Column("rmse", sa.Numeric(14, 2), nullable=False),
        sa.Column("mae_pct_of_mean_total", sa.Numeric(10, 4), nullable=False),
        sa.Column("rmse_pct_of_mean_total", sa.Numeric(10, 4), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.PrimaryKeyConstraint(
            "timestamp_ns",
            "instrument",
            "iceberg_type",
            "prediction_method",
        ),
    )
    op.execute(
        "CREATE INDEX ix_iceberg_eval_reports_lookup "
        "ON iceberg_evaluation_reports "
        "(instrument, iceberg_type, prediction_method, timestamp_ns DESC);"
    )



def downgrade() -> None:
    op.execute("DROP INDEX IF EXISTS ix_iceberg_eval_reports_lookup;")
    op.drop_table("iceberg_evaluation_reports")

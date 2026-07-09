"""Add minute_bars hypertable.

Revision ID: 0010
Revises: 0009
Create Date: 2026-06-04

"""

from typing import Sequence, Union

from alembic import op

revision: str = "0010"
down_revision: Union[str, None] = "0009"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def _execute(sql: str) -> None:
    op.execute(sql)


def upgrade() -> None:
    _execute(
        """
        CREATE TABLE IF NOT EXISTS minute_bars (
            timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
            instrument TEXT NOT NULL,
            exchange TEXT NOT NULL,
            open NUMERIC(12, 4) NOT NULL,
            high NUMERIC(12, 4) NOT NULL,
            low NUMERIC(12, 4) NOT NULL,
            close NUMERIC(12, 4) NOT NULL,
            volume BIGINT NOT NULL,
            bid_volume BIGINT NOT NULL,
            ask_volume BIGINT NOT NULL,
            num_trades BIGINT NOT NULL,
            source TEXT NOT NULL,
            created_at TIMESTAMP WITH TIME ZONE,
            PRIMARY KEY (timestamp, instrument)
        );
        """
    )
    _execute(
        "SELECT create_hypertable("
        "'minute_bars', 'timestamp', "
        "migrate_data := true, "
        "if_not_exists := true"
        ");"
    )
    _execute(
        "CREATE INDEX IF NOT EXISTS ix_minute_bars_lookup "
        "ON minute_bars (instrument, timestamp DESC);"
    )


def downgrade() -> None:
    _execute("DROP TABLE IF EXISTS minute_bars CASCADE;")

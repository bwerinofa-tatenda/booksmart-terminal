"""Add uoa_events.session_volume, the volume volume_oi_ratio divides.

B8 of ``tasks/options-fixes-b-2026-09-19.md`` holds why the ratio is null, not 0, with no OI.

Nullable is not optional and no row can be backfilled: the only relation to the
stored columns is ``session_volume = volume_oi_ratio * open_interest``, and both
factors are 0 on the rows with no open interest, which is most of them. Safe to
apply ahead of the image that writes it, since an added nullable column is
invisible to code that never names it. ``uoa_events`` is in the default schema,
so there is no ``schema=`` kwarg here; 0015 added source_trade_id the same way.

Revision ID: 0048
Revises: 0047
Create Date: 2026-09-20
"""

from typing import Sequence, Union

import sqlalchemy as sa

from alembic import op

revision: str = "0048"
down_revision: Union[str, None] = "0047"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("uoa_events", sa.Column("session_volume", sa.Integer(), nullable=True))


def downgrade() -> None:
    op.drop_column("uoa_events", "session_volume")

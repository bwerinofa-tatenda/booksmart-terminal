"""Move stored calendar releases onto their true instant (D575).

``_ff_to_utc`` read the feed's UTC wall times as New York time, so every
``econ_event`` row sat late by the New York offset in ``event_time``, in the
head of ``natural_key`` and in the payload. This moves all three. Data only.
It must run before a process that reads the feed as UTC writes a row, which is
the order ``scripts/deploy.ps1`` gives: tasks/news-marks-fix-plan-2026-10-04.md.

Revision ID: 0049
Revises: 0048
Create Date: 2026-10-04
"""

from datetime import datetime, timezone
from typing import Callable, Sequence, Union
from zoneinfo import ZoneInfo

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision: str = "0049"
down_revision: Union[str, None] = "0048"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_NEW_YORK = ZoneInfo("America/New_York")

# A Table, not sa.table(): only a Table follows the test backend's
# schema_translate_map, so the same statements run on SQLite and on Postgres.
_news_items = sa.Table(
    "news_items",
    sa.MetaData(),
    sa.Column("id", sa.BigInteger, primary_key=True),
    sa.Column("kind", sa.Text),
    sa.Column("natural_key", sa.Text),
    sa.Column("event_time", sa.DateTime(timezone=True)),
    sa.Column("payload", JSONB),
    schema="booksmart_data",
)


def _as_utc(stored: datetime) -> datetime:
    # The SQLite test backend drops tzinfo; Postgres returns an aware value.
    if stored.tzinfo is None:
        return stored.replace(tzinfo=timezone.utc)
    return stored.astimezone(timezone.utc)


def _to_true_instant(stored: datetime) -> datetime:
    """The stored instant's New York wall time, which is the feed's UTC time."""
    return _as_utc(stored).astimezone(_NEW_YORK).replace(tzinfo=timezone.utc)


def _to_late_instant(stored: datetime) -> datetime:
    """The old parse: the feed's UTC wall time read as New York time."""
    return _as_utc(stored).replace(tzinfo=_NEW_YORK).astimezone(timezone.utc)


def _stamp(moment: datetime) -> tuple[str, str]:
    return moment.date().isoformat(), moment.strftime("%H:%M")


def _rewrite(shift: Callable[[datetime], datetime], *, newest_first: bool) -> None:
    conn = op.get_bind()
    column = _news_items.c.event_time
    rows = conn.execute(
        sa.select(
            _news_items.c.id,
            _news_items.c.natural_key,
            _news_items.c.event_time,
            _news_items.c.payload,
        )
        .where(_news_items.c.kind == "econ_event", column.is_not(None))
        .order_by(column.desc() if newest_first else column.asc(), _news_items.c.id)
    ).all()

    # Refuse before the first write: a key that doesn't carry its own row's time
    # can't be moved by rule, and half a move is worse than none.
    strangers = [
        row.id
        for row in rows
        if not row.natural_key.startswith("|".join(_stamp(_as_utc(row.event_time))) + "|")
    ]
    if strangers:
        raise RuntimeError(
            f"news_items rows whose natural_key does not carry their event_time: {strangers}"
        )

    for row in rows:
        moved = shift(row.event_time)
        day, hhmm = _stamp(moved)
        rest = row.natural_key.split("|", 2)[2]
        values = {"event_time": moved, "natural_key": f"{day}|{hhmm}|{rest}"}
        if isinstance(row.payload, dict):
            values["payload"] = {**row.payload, "event_date": day, "event_time": hhmm}
        conn.execute(sa.update(_news_items).where(_news_items.c.id == row.id).values(**values))


def upgrade() -> None:
    # Oldest first: a row moves earlier, onto a key that only an older row of the
    # same name could hold, and that one has already moved.
    _rewrite(_to_true_instant, newest_first=False)


def downgrade() -> None:
    _rewrite(_to_late_instant, newest_first=True)

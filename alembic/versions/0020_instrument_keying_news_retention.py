"""Instrument keying + news store + OD-2 retention (symbol-agnostic WP5).

Revision ID: 0020
Revises: 0019
Create Date: 2026-07-10

Shared-spine keying + the news/econ store + the OD-2 retention raise. All three
products write the one shared DB, so the app-state that was implicitly GC-scoped
gains an ``instrument`` discriminator (plan decision 12/16, reconciled spine §4/§5.5):

* ``booksmart_data.market_briefs`` + ``booksmart_data.brief_failures`` gain
  ``instrument`` TEXT NOT NULL (existing rows backfilled to ``'GC'``; the writers
  now pass the active product). Plain tables — a simple ADD COLUMN.
* ``system_metrics`` PK ``(time, component, metric_name)`` gains ``instrument`` so
  each product's heartbeat is distinct and the per-product watchdog filters its own
  (``monitoring/watchdog.py`` ``_HEARTBEAT_QUERY`` gains ``AND instrument = …``).
  ``system_metrics`` is a COMPRESSED hypertable (0002), so the PK swap decompresses
  any compressed chunks first — safe only in the dark window (prod has no live
  writers). R2 (spine §4): the PK-surgery mechanics are verified on a scratch
  TimescaleDB (``scripts/test_migrations_timescale.ps1``); the compressed-chunk
  decompress path on real historical data is verified by the operator against a
  fresh prod backup in the dark window. If PK surgery proves ugly on real
  compressed data the documented fallback is a new instrument-keyed table +
  compatibility view — NOT taken here because the scratch rehearsal succeeds.
* ``booksmart_data.news_items`` — the DB-backed news/econ store (operator news
  ownership, 2026-07-07). ``natural_key`` is the UNIQUE dedup anchor for the
  insert-wins upsert (``ON CONFLICT (natural_key) DO NOTHING``); a store-backed
  reader exposes the calendar consumer interface to ``news: "off"`` instances.
  Tiny rows — NO prune target (decision 16).

Retention (OD-2, conservative, reconciled with the data sprint's 0016):
* ``bbo_quotes`` + ``mbp_snapshots`` (depth) raised to **90d** — 0016 had cut
  ``mbp_snapshots`` to 14d, and the config-driven weekly reconcile had held
  ``bbo_quotes`` at 14d; both go back up to 90d here (config defaults updated in
  the same WP so the reconcile job agrees).
* ``delta_metrics`` extended **30d -> 120d** — the calibration lock harness needs
  >=30 *trading* days (~45 calendar) of per-tf |delta| history, which 0016's 30d
  silently truncated.
* ``trades`` + ``options_trades`` STAY at 730d — the irreversible calibration-corpus
  shrink to 90d is deferred for operator ratification (OPERATOR-TODO §B; hard
  stop 3). 0016's compression windows are untouched.

Authored + tested only. Executing this against prod (``D:/booksmart-data``) is a
hard stop — run it in the dark window against a fresh full backup.
"""

from typing import Sequence, Union

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "0020"
down_revision: Union[str, None] = "0019"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

_SCHEMA = "booksmart_data"


def _replace_retention(table: str, days: int) -> None:
    op.execute(f"SELECT remove_retention_policy('{table}', if_exists => true);")
    op.execute(
        f"SELECT add_retention_policy('{table}', drop_after => INTERVAL '{days} days');"
    )


def upgrade() -> None:
    # ── Instrument keying: market_briefs + brief_failures (plain tables) ───────
    # Add NOT NULL with a server_default so existing rows backfill to 'GC', then
    # drop the default — the writers now pass the active product explicitly.
    for table in ("market_briefs", "brief_failures"):
        op.add_column(
            table,
            sa.Column("instrument", sa.Text(), nullable=False, server_default="GC"),
            schema=_SCHEMA,
        )
        op.alter_column(table, "instrument", server_default=None, schema=_SCHEMA)

    # ── Instrument keying: system_metrics PK surgery (compressed hypertable) ──
    # Decompress first so the ADD COLUMN / SET NOT NULL / PK swap are unrestricted
    # (dark window only — prod has no live writers). No-op on a fresh hypertable.
    op.execute("SELECT decompress_chunk(c, true) FROM show_chunks('system_metrics') c;")
    op.execute("ALTER TABLE system_metrics ADD COLUMN instrument TEXT;")
    op.execute("UPDATE system_metrics SET instrument = 'GC' WHERE instrument IS NULL;")
    op.execute("ALTER TABLE system_metrics ALTER COLUMN instrument SET NOT NULL;")
    op.execute("ALTER TABLE system_metrics DROP CONSTRAINT IF EXISTS system_metrics_pkey;")
    op.execute(
        "ALTER TABLE system_metrics ADD CONSTRAINT system_metrics_pkey "
        "PRIMARY KEY (time, component, metric_name, instrument);"
    )

    # ── News/econ store: booksmart_data.news_items ────────────────────────────
    op.create_table(
        "news_items",
        sa.Column("id", sa.BigInteger(), sa.Identity(always=True), primary_key=True),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("natural_key", sa.Text(), nullable=False),
        sa.Column("event_time", sa.DateTime(timezone=True), nullable=True),
        sa.Column("title", sa.Text(), nullable=False),
        sa.Column("impact", sa.Text(), nullable=True),
        sa.Column("country", sa.Text(), nullable=True),
        sa.Column("forecast", sa.Text(), nullable=True),
        sa.Column("previous", sa.Text(), nullable=True),
        sa.Column("actual", sa.Text(), nullable=True),
        sa.Column("source", sa.Text(), nullable=False),
        sa.Column("first_seen_by", sa.Text(), nullable=True),
        sa.Column("fetched_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("payload", postgresql.JSONB(), nullable=True),
        sa.UniqueConstraint("natural_key", name="uq_news_items_natural_key"),
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_news_items_kind_event_time",
        "news_items",
        ["kind", "event_time"],
        schema=_SCHEMA,
    )
    op.create_index(
        "ix_news_items_fetched_at", "news_items", ["fetched_at"], schema=_SCHEMA
    )

    # ── Retention (OD-2): raw depth/bbo -> 90d, delta_metrics -> 120d ─────────
    # trades + options_trades intentionally UNTOUCHED at 730d (OPERATOR-TODO §B).
    _replace_retention("bbo_quotes", 90)
    _replace_retention("mbp_snapshots", 90)
    _replace_retention("delta_metrics", 120)


def downgrade() -> None:
    # ── Retention: restore the pre-0020 chain values ─────────────────────────
    # bbo_quotes was 90d since 0013 (untouched in-chain); mbp_snapshots 14d and
    # delta_metrics 30d were the 0016 values.
    _replace_retention("bbo_quotes", 90)
    _replace_retention("mbp_snapshots", 14)
    _replace_retention("delta_metrics", 30)

    # ── News store ────────────────────────────────────────────────────────────
    op.drop_index("ix_news_items_fetched_at", table_name="news_items", schema=_SCHEMA)
    op.drop_index(
        "ix_news_items_kind_event_time", table_name="news_items", schema=_SCHEMA
    )
    op.drop_table("news_items", schema=_SCHEMA)

    # ── system_metrics PK: restore (time, component, metric_name) ─────────────
    # Rolling back to the single-product schema: the 3-column PK cannot represent
    # instrument-distinct rows that share a (time, component, metric_name) key, so
    # collapse any such duplicates first (keep one row per key). Lossy by nature —
    # a rollback of the instrument-keying migration returns to a world with one
    # product, so multi-instrument rows have no place. No-op on GC-only data.
    op.execute("SELECT decompress_chunk(c, true) FROM show_chunks('system_metrics') c;")
    op.execute("ALTER TABLE system_metrics DROP CONSTRAINT IF EXISTS system_metrics_pkey;")
    op.execute(
        "DELETE FROM system_metrics a USING system_metrics b "
        "WHERE a.ctid < b.ctid "
        "AND a.time = b.time AND a.component = b.component "
        "AND a.metric_name = b.metric_name;"
    )
    op.execute(
        "ALTER TABLE system_metrics ADD CONSTRAINT system_metrics_pkey "
        "PRIMARY KEY (time, component, metric_name);"
    )
    op.execute("ALTER TABLE system_metrics DROP COLUMN instrument;")

    # ── Instrument keying: market_briefs + brief_failures ────────────────────
    for table in ("market_briefs", "brief_failures"):
        op.drop_column(table, "instrument", schema=_SCHEMA)

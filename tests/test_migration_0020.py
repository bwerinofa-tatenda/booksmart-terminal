"""Schema + SQL assertions for migration 0020 (instrument keying + news + retention).

Validates the migration's revision chain, the SQL it emits, and the ORM model
metadata WITHOUT a live database (mirrors ``test_migration_0013`` /
``test_core_postgres_migration``). Applying it against a real TimescaleDB — the
R2 PK-surgery mechanics on the compressed ``system_metrics`` hypertable — is the
acceptance-gate step in ``scripts/test_migrations_timescale.ps1``.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

MIGRATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "0020_instrument_keying_news_retention.py"
)


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0020", MIGRATION_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _sql() -> str:
    return MIGRATION_PATH.read_text(encoding="utf-8")


# ── Revision chain ────────────────────────────────────────────────────────────


def test_revision_chain():
    module = _load_migration()
    assert module.revision == "0020"
    assert module.down_revision == "0019"


# ── Instrument keying: market_briefs + brief_failures ─────────────────────────


def test_market_brief_and_brief_failure_gain_instrument():
    sql = _sql()
    # Added NOT NULL with a GC backfill default, then the default is dropped.
    assert 'server_default="GC"' in sql
    assert 'sa.Column("instrument", sa.Text(), nullable=False' in sql
    for table in ("market_briefs", "brief_failures"):
        assert table in sql


def test_orm_models_carry_instrument_not_null():
    from booksmart.core.booksmart_data_models import BriefFailureModel, MarketBriefModel

    for model in (MarketBriefModel, BriefFailureModel):
        col = model.__table__.c.instrument
        assert col.nullable is False


# ── Instrument keying: system_metrics PK surgery ──────────────────────────────


def test_system_metrics_pk_surgery_sql():
    sql = _sql()
    # Decompress the compressed hypertable first (dark-window only).
    assert "decompress_chunk(c, true) FROM show_chunks('system_metrics') c" in sql
    assert "ALTER TABLE system_metrics ADD COLUMN instrument TEXT" in sql
    assert "UPDATE system_metrics SET instrument = 'GC'" in sql
    assert "ALTER TABLE system_metrics ALTER COLUMN instrument SET NOT NULL" in sql
    assert "DROP CONSTRAINT IF EXISTS system_metrics_pkey" in sql
    assert "ADD CONSTRAINT system_metrics_pkey" in sql
    assert "PRIMARY KEY (time, component, metric_name, instrument)" in sql


def test_system_metrics_model_pk_includes_instrument():
    from booksmart.core.models import SystemMetricModel

    pk = {c.name for c in SystemMetricModel.__table__.primary_key.columns}
    assert pk == {"time", "component", "metric_name", "instrument"}
    assert SystemMetricModel.__table__.c.instrument.nullable is False


# ── News store ────────────────────────────────────────────────────────────────


def test_news_items_table_created_with_natural_key_unique():
    sql = _sql()
    assert 'op.create_table(\n        "news_items"' in sql
    assert 'sa.UniqueConstraint("natural_key", name="uq_news_items_natural_key")' in sql


def test_news_item_model_shape():
    from booksmart.core.booksmart_data_models import NewsItemModel

    cols = {c.name for c in NewsItemModel.__table__.columns}
    assert cols == {
        "id", "kind", "natural_key", "event_time", "title", "impact", "country",
        "forecast", "previous", "actual", "source", "first_seen_by", "fetched_at",
        "payload",
    }
    assert NewsItemModel.__table__.schema == "booksmart_data"
    # NOT NULL discriminators / anchors.
    for name in ("kind", "natural_key", "title", "source", "fetched_at"):
        assert NewsItemModel.__table__.c[name].nullable is False
    # Explicitly-nullable fields.
    for name in ("event_time", "impact", "country", "forecast", "previous", "actual"):
        assert NewsItemModel.__table__.c[name].nullable is True
    # natural_key carries a unique constraint (the ON CONFLICT dedup anchor).
    unique_cols = {
        tuple(c.name for c in con.columns)
        for con in NewsItemModel.__table__.constraints
        if con.__class__.__name__ == "UniqueConstraint"
    }
    assert ("natural_key",) in unique_cols


# ── Retention (OD-2) ──────────────────────────────────────────────────────────


def test_retention_raises_bbo_mbp_delta():
    sql = _sql()
    # Upgrade sets 90/90/120.
    assert "_replace_retention(\"bbo_quotes\", 90)" in sql
    assert "_replace_retention(\"mbp_snapshots\", 90)" in sql
    assert "_replace_retention(\"delta_metrics\", 120)" in sql


def test_retention_leaves_trades_and_options_trades_untouched():
    sql = _sql()
    # The irreversible corpus shrink is deferred — the migration never re-policies
    # trades / options_trades.
    assert "_replace_retention(\"trades\"" not in sql
    assert "_replace_retention(\"options_trades\"" not in sql


def test_downgrade_restores_prior_state():
    sql = _sql()
    # Downgrade restores the 0016 windows for mbp/delta (bbo was 90 since 0013).
    assert "_replace_retention(\"mbp_snapshots\", 14)" in sql
    assert "_replace_retention(\"delta_metrics\", 30)" in sql
    # Restores the 3-column system_metrics PK and drops the instrument column,
    # collapsing any instrument-distinct duplicates first (lossy rollback).
    assert "DELETE FROM system_metrics a USING system_metrics b" in sql
    assert "PRIMARY KEY (time, component, metric_name);" in sql
    assert "ALTER TABLE system_metrics DROP COLUMN instrument" in sql
    # Drops news_items and the instrument columns.
    assert 'op.drop_table("news_items"' in sql
    assert 'op.drop_column(table, "instrument"' in sql

from __future__ import annotations

import importlib.util
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MIGRATION_PATH = PROJECT_ROOT / "alembic" / "versions" / "0010_add_minute_bars.py"


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0010", MIGRATION_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_0010_revision_chain():
    migration = _load_migration()

    assert migration.revision == "0010"
    assert migration.down_revision == "0009"


def test_0010_upgrade_creates_minute_bars_hypertable():
    sql = MIGRATION_PATH.read_text(encoding="utf-8")

    assert "CREATE TABLE IF NOT EXISTS minute_bars" in sql
    assert "PRIMARY KEY (timestamp, instrument)" in sql
    assert "create_hypertable(" in sql
    assert "'minute_bars', 'timestamp'" in sql
    assert "ix_minute_bars_lookup" in sql


def test_0010_downgrade_drops_minute_bars():
    sql = MIGRATION_PATH.read_text(encoding="utf-8")

    assert "DROP TABLE IF EXISTS minute_bars CASCADE" in sql

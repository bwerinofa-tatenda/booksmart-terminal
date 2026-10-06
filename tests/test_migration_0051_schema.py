"""Migration 0051 must create ``outlook_runs`` with the columns the model declares."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest.mock import Mock

import sqlalchemy as sa

from booksmart.core.booksmart_data_models import OutlookRunModel

_MIGRATION = (
    Path(__file__).resolve().parents[1] / "alembic" / "versions" / "0051_outlook_runs.py"
)
_TABLE = OutlookRunModel.__table__


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0051", _MIGRATION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.op = Mock()
    return module


def _created(module):
    module.upgrade()
    assert module.op.create_table.call_count == 1
    return module.op.create_table.call_args


def _columns(call) -> dict[str, sa.Column]:
    return {arg.name: arg for arg in call.args[1:] if isinstance(arg, sa.Column)}


def test_upgrade_creates_the_table_where_the_model_resolves():
    call = _created(_load_migration())
    assert call.args[0] == OutlookRunModel.__tablename__
    assert call.kwargs["schema"] == _TABLE.schema


def test_the_migration_and_the_model_have_the_same_columns():
    migrated = set(_columns(_created(_load_migration())))
    declared = set(_TABLE.columns.keys())
    assert migrated == declared, (
        f"only in the migration: {sorted(migrated - declared)}; "
        f"only in the model: {sorted(declared - migrated)}"
    )


def test_each_column_is_nullable_in_both_places_or_in_neither():
    migrated = _columns(_created(_load_migration()))
    for name, column in _TABLE.columns.items():
        assert bool(migrated[name].nullable) == bool(column.nullable), (
            f"{name}: nullable is {migrated[name].nullable} in the migration "
            f"and {column.nullable} in the model"
        )


def test_downgrade_drops_the_table_from_the_same_schema():
    module = _load_migration()
    module.downgrade()
    assert module.op.drop_table.call_count == 1
    call = module.op.drop_table.call_args
    assert call.args[0] == OutlookRunModel.__tablename__
    assert call.kwargs.get("schema") == _TABLE.schema


def test_it_chains_onto_0050():
    module = _load_migration()
    assert module.revision == "0051"
    assert module.down_revision == "0050"

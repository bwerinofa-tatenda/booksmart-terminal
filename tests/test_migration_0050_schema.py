"""Migration 0050 must add ``cells`` where staging_specialist_findings lives."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest.mock import patch

from sqlalchemy.dialects.postgresql import JSONB

from booksmart.core.booksmart_data_models import StagingSpecialistFindingModel

_MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "0050_specialist_finding_cells.py"
)

_COLUMNS = {"cells"}


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0050", _MIGRATION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_upgrade_adds_cells_where_the_model_resolves():
    module = _load_migration()
    with patch.object(module.op, "add_column") as add_column:
        module.upgrade()

    assert len(add_column.call_args_list) == len(_COLUMNS)
    added = set()
    for call in add_column.call_args_list:
        assert call.args[0] == StagingSpecialistFindingModel.__tablename__
        assert call.kwargs.get("schema") == StagingSpecialistFindingModel.__table__.schema
        added.add(call.args[1].name)
    assert added == _COLUMNS


def test_downgrade_drops_cells_from_the_same_schema():
    module = _load_migration()
    with patch.object(module.op, "drop_column") as drop_column:
        module.downgrade()

    assert len(drop_column.call_args_list) == len(_COLUMNS)
    dropped = set()
    for call in drop_column.call_args_list:
        assert call.args[0] == StagingSpecialistFindingModel.__tablename__
        assert call.kwargs.get("schema") == StagingSpecialistFindingModel.__table__.schema
        dropped.add(call.args[1])
    assert dropped == _COLUMNS


def test_the_model_declares_cells():
    assert _COLUMNS <= set(StagingSpecialistFindingModel.__table__.columns.keys())


def test_cells_is_nullable_jsonb_in_both_places():
    module = _load_migration()
    with patch.object(module.op, "add_column") as add_column:
        module.upgrade()
    column = add_column.call_args_list[0].args[1]
    assert column.nullable
    assert isinstance(column.type, JSONB)

    model_column = StagingSpecialistFindingModel.__table__.columns["cells"]
    assert model_column.nullable
    assert isinstance(model_column.type, JSONB)


def test_it_chains_onto_0049():
    module = _load_migration()
    assert module.revision == "0050"
    assert module.down_revision == "0049"

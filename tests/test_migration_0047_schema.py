"""Migration 0047 must add its column where staging_mech_directives actually lives.

The same guard as 0046's, repeated rather than shared because the defect is
per-migration. The assertions read the model rather than the literal, and they
check the table name and the ``schema=`` kwarg apart, because a
``"booksmart_data.<table>"`` name with no kwarg survives a kwarg-only check and
fails at deploy, as 0030 did.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest.mock import patch

from sqlalchemy.dialects.postgresql import JSONB

from booksmart.core.booksmart_data_models import StagingMechDirectiveModel

_MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "0047_narrative_shadow_envelope.py"
)

_COLUMNS = {"narrative_envelope"}


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0047", _MIGRATION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_upgrade_adds_the_column_where_the_model_resolves():
    module = _load_migration()
    with patch.object(module.op, "add_column") as add_column:
        module.upgrade()

    assert len(add_column.call_args_list) == len(_COLUMNS)
    added = set()
    for call in add_column.call_args_list:
        assert call.args[0] == StagingMechDirectiveModel.__tablename__
        assert call.kwargs.get("schema") == StagingMechDirectiveModel.__table__.schema
        added.add(call.args[1].name)
    assert added == _COLUMNS


def test_downgrade_drops_the_column_from_the_same_schema():
    module = _load_migration()
    with patch.object(module.op, "drop_column") as drop_column:
        module.downgrade()

    assert len(drop_column.call_args_list) == len(_COLUMNS)
    dropped = set()
    for call in drop_column.call_args_list:
        assert call.args[0] == StagingMechDirectiveModel.__tablename__
        assert call.kwargs.get("schema") == StagingMechDirectiveModel.__table__.schema
        dropped.add(call.args[1])
    assert dropped == _COLUMNS


def test_the_model_declares_the_column():
    assert _COLUMNS <= set(StagingMechDirectiveModel.__table__.columns.keys())


def test_the_column_is_nullable_jsonb_in_both_places():
    """Nullable because no row written before this migration carries an envelope."""
    module = _load_migration()
    with patch.object(module.op, "add_column") as add_column:
        module.upgrade()
    column = add_column.call_args_list[0].args[1]
    assert column.nullable
    assert isinstance(column.type, JSONB)

    model_column = StagingMechDirectiveModel.__table__.columns["narrative_envelope"]
    assert model_column.nullable
    assert isinstance(model_column.type, JSONB)


def test_it_chains_onto_the_current_head():
    module = _load_migration()
    # Alembic keys a migration on this variable, not on the filename.
    assert module.revision == "0047"
    assert module.down_revision == "0046"

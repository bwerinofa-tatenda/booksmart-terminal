"""Migration 0048 must add its column where uoa_events actually lives.

The same guard as 0046's and 0047's, repeated rather than shared because the
defect is per-migration. The assertions read the model rather than the literal,
and they check the table name and the ``schema=`` kwarg apart, because a
``"booksmart_data.<table>"`` name with no kwarg survives a kwarg-only check and
fails at deploy, as 0030 did. This table resolves to the default schema, so what
the pair has to agree on here is that neither of them names one.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest.mock import patch

import sqlalchemy as sa

from booksmart.core.models import UOAEventModel

_MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "0048_uoa_events_session_volume.py"
)

_COLUMNS = {"session_volume"}


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0048", _MIGRATION)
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
        assert call.args[0] == UOAEventModel.__tablename__
        assert call.kwargs.get("schema") == UOAEventModel.__table__.schema
        added.add(call.args[1].name)
    assert added == _COLUMNS


def test_downgrade_drops_the_column_from_the_same_schema():
    module = _load_migration()
    with patch.object(module.op, "drop_column") as drop_column:
        module.downgrade()

    assert len(drop_column.call_args_list) == len(_COLUMNS)
    dropped = set()
    for call in drop_column.call_args_list:
        assert call.args[0] == UOAEventModel.__tablename__
        assert call.kwargs.get("schema") == UOAEventModel.__table__.schema
        dropped.add(call.args[1])
    assert dropped == _COLUMNS


def test_the_model_declares_the_column():
    assert _COLUMNS <= set(UOAEventModel.__table__.columns.keys())


def test_the_column_is_a_nullable_integer_in_both_places():
    """Nullable because no row written before this migration can be backfilled."""
    module = _load_migration()
    with patch.object(module.op, "add_column") as add_column:
        module.upgrade()
    column = add_column.call_args_list[0].args[1]
    assert column.nullable
    assert isinstance(column.type, sa.Integer)

    model_column = UOAEventModel.__table__.columns["session_volume"]
    assert model_column.nullable
    assert isinstance(model_column.type, sa.Integer)


def test_it_chains_onto_the_current_head():
    module = _load_migration()
    # Alembic keys a migration on this variable, not on the filename.
    assert module.revision == "0048"
    assert module.down_revision == "0047"

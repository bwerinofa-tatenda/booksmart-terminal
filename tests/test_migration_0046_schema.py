"""Migration 0046 must add its column where options_snapshots actually lives.

Same guard as 0031, 0032 and 0033, for the same trap, and repeated rather than
shared because the defect is per-migration. ``OptionsSnapshotModel`` declares
``booksmart_data``, so the literal happens to be right here; the assertions read
the model rather than the literal so it stays right if the table ever moves.

Table NAME and ``schema=`` kwarg are both asserted. 0030's mutation run on
2026-08-12 measured that passing ``"booksmart_data.<table>"`` as the name with no
kwarg SURVIVES a kwarg-only assertion and fails at deploy exactly as 0030 did.

The call COUNT is asserted even though this adds a single column, so a later
edit adding a second one has to come back through these tests.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest.mock import patch

from sqlalchemy.dialects.postgresql import JSONB

from booksmart.core.booksmart_data_models import OptionsSnapshotModel

_MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "0046_options_expiration_ledger.py"
)

_COLUMNS = {"expiration_ledger"}


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0046", _MIGRATION)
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
        assert call.args[0] == OptionsSnapshotModel.__tablename__
        assert call.kwargs.get("schema") == OptionsSnapshotModel.__table__.schema
        added.add(call.args[1].name)
    assert added == _COLUMNS


def test_downgrade_drops_the_column_from_the_same_schema():
    module = _load_migration()
    with patch.object(module.op, "drop_column") as drop_column:
        module.downgrade()

    assert len(drop_column.call_args_list) == len(_COLUMNS)
    dropped = set()
    for call in drop_column.call_args_list:
        assert call.args[0] == OptionsSnapshotModel.__tablename__
        assert call.kwargs.get("schema") == OptionsSnapshotModel.__table__.schema
        dropped.add(call.args[1])
    assert dropped == _COLUMNS


def test_the_model_declares_the_column():
    """A column in the migration and not the model is invisible to the writer.

    A subset check reads that direction only. The reverse, a model column no
    migration adds, fails the INSERT on a fresh database and is NOT gated here:
    catching it needs an alembic-against-metadata comparison this plan does not
    build.
    """
    assert _COLUMNS <= set(OptionsSnapshotModel.__table__.columns.keys())


def test_the_column_is_nullable_jsonb_in_both_places():
    """Nullable because every row written before this migration has no ledger.

    ``op.add_column`` with NOT NULL against a populated table fails the deploy
    outright, and nothing downstream may require the column to be present.
    """
    module = _load_migration()
    with patch.object(module.op, "add_column") as add_column:
        module.upgrade()
    column = add_column.call_args_list[0].args[1]
    assert column.nullable
    assert isinstance(column.type, JSONB)

    model_column = OptionsSnapshotModel.__table__.columns["expiration_ledger"]
    assert model_column.nullable
    assert isinstance(model_column.type, JSONB)


def test_it_chains_onto_the_current_head():
    module = _load_migration()
    # Alembic keys a migration on this variable, not on the filename, so a
    # wrong value fails on the NEXT migration's down_revision (F1).
    assert module.revision == "0046"
    assert module.down_revision == "0045"

"""Migration 0033 must add its column where liquidity_dynamics actually lives.

Same guard as 0031 and 0032, for the same trap, and it is repeated rather than
shared because the defect it catches is per-migration: ``liquidity_dynamics`` is
created unqualified by 0005 and is not on the list of tables 0014 moved into
``booksmart_data``, so it resolves through search_path to ``public``.
``LiquidityDynamicsModel`` declares no schema for the same reason. A migration
that hardcodes ``booksmart_data`` targets a table that does not exist, and the
deploy's migration gate fails the whole upgrade with UndefinedTableError before
any container is touched. 0030 shipped that defect and needed a follow-up commit
to fix it.

Table NAME and ``schema=`` kwarg are both asserted, because a kwarg-only check
leaves the defect reachable by a second spelling. 0030's mutation run on
2026-08-12 measured it: passing ``"booksmart_data.liquidity_dynamics"`` as the
name with no kwarg SURVIVED a kwarg-only assertion and fails at deploy exactly
as the original did.

The call COUNT is asserted even though this migration adds a single column, so
that a later edit adding a second one has to come back through these tests
rather than passing on the strength of the first.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest.mock import patch

import sqlalchemy as sa

from booksmart.core.models import LiquidityDynamicsModel

_MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "0033_liquidity_dynamics_near_max_ticks.py"
)

_COLUMNS = {"near_max_ticks"}


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0033", _MIGRATION)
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
        assert call.args[0] == LiquidityDynamicsModel.__tablename__
        assert call.kwargs.get("schema") == LiquidityDynamicsModel.__table__.schema
        added.add(call.args[1].name)
    assert added == _COLUMNS


def test_downgrade_drops_the_column_from_the_same_schema():
    module = _load_migration()
    with patch.object(module.op, "drop_column") as drop_column:
        module.downgrade()

    assert len(drop_column.call_args_list) == len(_COLUMNS)
    dropped = set()
    for call in drop_column.call_args_list:
        assert call.args[0] == LiquidityDynamicsModel.__tablename__
        assert call.kwargs.get("schema") == LiquidityDynamicsModel.__table__.schema
        dropped.add(call.args[1])
    assert dropped == _COLUMNS


def test_the_model_declares_the_column():
    """The migration and the model must not drift apart.

    A column added by migration but absent from the model is invisible to the
    writer; one added to the model but absent from the migration fails the
    INSERT on a fresh database. Only checking both together catches either.
    """
    assert _COLUMNS <= set(LiquidityDynamicsModel.__table__.columns.keys())


def test_the_column_is_a_nullable_integer_in_both_places():
    """Type and nullability are asserted on the MIGRATION and on the MODEL.

    The two can drift, and each direction fails differently. Nullable: a NOT
    NULL column erases the discontinuity this column exists to record, and
    ``op.add_column`` with NOT NULL against a populated table fails the deploy
    outright. Integer: the whole use of this column is the comparison
    ``distance_ticks < near_max_ticks``, and a Text column compares
    lexicographically, so "250" < "32" is true and every NQ row re-labels
    silently. That one is the reason this test is not just about NULL.
    """
    module = _load_migration()
    with patch.object(module.op, "add_column") as add_column:
        module.upgrade()
    column = add_column.call_args_list[0].args[1]
    assert column.nullable
    assert isinstance(column.type, sa.Integer)

    model_column = LiquidityDynamicsModel.__table__.columns["near_max_ticks"]
    assert model_column.nullable
    assert isinstance(model_column.type, sa.Integer)


def test_it_chains_onto_the_marker_state_migration():
    """0033 is meaningless without 0032's state and distance.

    The threshold is only readable next to the distance it was tested against,
    and the state is what the pair explains. A chain that let 0033 apply without
    0032 would produce a column recording the cut for a label that is not there.
    """
    assert _load_migration().down_revision == "0032"

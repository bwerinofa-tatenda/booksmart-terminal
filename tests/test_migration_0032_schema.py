"""Migration 0032 must add its columns where liquidity_dynamics actually lives.

Same guard as 0031, for the same trap, and it is repeated rather than shared
because the defect it catches is per-migration: ``liquidity_dynamics`` is
created unqualified by 0005 and is not on the list of tables 0014 moved into
``booksmart_data``, so it resolves through search_path to ``public``.
``LiquidityDynamicsModel`` declares no schema for the same reason. A migration
that hardcodes ``booksmart_data`` targets a table that does not exist, and the
deploy's migration gate fails the whole upgrade with UndefinedTableError before
any container is touched. 0030 shipped that defect and needed a follow-up commit
to fix it.

Both columns are asserted, not just the last one: ``call_args`` holds only the
final call, so a version that got ``marker_state`` wrong and ``distance_ticks``
right would pass a single-call check and still fail the deploy.

Table NAME and ``schema=`` kwarg are both asserted, because a kwarg-only check
leaves the defect reachable by a second spelling. 0030's mutation run on
2026-08-12 measured it: passing ``"booksmart_data.liquidity_dynamics"`` as the
name with no kwarg SURVIVED a kwarg-only assertion and fails at deploy exactly
as the original did.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest.mock import patch

from booksmart.core.models import LiquidityDynamicsModel

_MIGRATION = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "0032_liquidity_dynamics_marker_state.py"
)

_COLUMNS = {"marker_state", "distance_ticks"}


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0032", _MIGRATION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_upgrade_adds_both_columns_where_the_model_resolves():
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


def test_downgrade_drops_both_columns_from_the_same_schema():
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


def test_the_model_declares_both_columns():
    """The migration and the model must not drift apart.

    A column added by migration but absent from the model is invisible to the
    writer; one added to the model but absent from the migration fails the
    INSERT on a fresh database. Only checking both together catches either.
    """
    assert _COLUMNS <= set(LiquidityDynamicsModel.__table__.columns.keys())


def test_it_chains_onto_the_trade_count_migration():
    """0032 is meaningless without 0031's trade counts.

    Both PULLING-near states are decided on ``trade_count``, so a chain that
    let 0032 apply without 0031 would produce a ``marker_state`` column that can
    never hold ABSORPTION. The revision order is the only thing enforcing it.
    """
    assert _load_migration().down_revision == "0031"

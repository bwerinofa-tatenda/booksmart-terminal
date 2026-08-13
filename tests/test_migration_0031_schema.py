"""Migration 0031 must add its columns where liquidity_dynamics actually lives.

The same trap 0030 fell into, which is why this exists before 0031 ever runs:
``liquidity_dynamics`` is created unqualified by 0005 and is not on the list of
tables 0014 moved into ``booksmart_data``, so it resolves through search_path to
``public``. ``LiquidityDynamicsModel`` declares no schema for the same reason. A
migration that hardcodes ``booksmart_data`` targets a table that does not exist,
and the deploy's migration gate fails the whole upgrade with UndefinedTableError
before any container is touched.

Both columns are asserted, not just the last one. ``call_args`` holds only the
final call, so a version that got ``trade_count`` wrong and ``traded_volume``
right would pass a single-call check while still failing the deploy.

Table NAME and ``schema=`` kwarg are both asserted, because checking only the
kwarg leaves the defect reachable by a second spelling: 0030's own mutation run
on 2026-08-12 showed that passing ``"booksmart_data.liquidity_dynamics"`` as the
name with no kwarg SURVIVED a kwarg-only assertion, and that form fails at
deploy exactly as the original did.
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
    / "0031_liquidity_dynamics_trade_counts.py"
)

_COLUMNS = {"trade_count", "traded_volume"}


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0031", _MIGRATION)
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

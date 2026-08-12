"""Migration 0030 must add mid_price where liquidity_dynamics actually lives.

``liquidity_dynamics`` is created unqualified by 0005 and is not on the list of
tables 0014 moved into ``booksmart_data``, so it resolves through search_path to
``public``. ``LiquidityDynamicsModel`` declares no schema for the same reason,
and 0007 added seven columns to this table passing no ``schema=`` at all. A
migration that hardcodes ``booksmart_data`` targets a table that does not exist,
and the deploy's migration gate fails the whole upgrade with UndefinedTableError
before any container is touched.

The assertion reads the schema off the real ``op`` call rather than off a module
constant, so it also catches the kwarg being inlined at the call site.

Both the table NAME and the ``schema=`` kwarg are asserted, because checking
only the kwarg leaves the same defect reachable by a second spelling. Mutation
tested 2026-08-12: with the kwarg assertion alone, replacing the table name with
``"booksmart_data.liquidity_dynamics"`` and passing no kwarg SURVIVED, and that
form fails at deploy exactly as the original did.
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
    / "0030_liquidity_dynamics_mid_price.py"
)


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0030", _MIGRATION)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_upgrade_adds_the_column_where_the_model_resolves():
    module = _load_migration()
    with patch.object(module.op, "add_column") as add_column:
        module.upgrade()
    assert add_column.call_args.args[0] == LiquidityDynamicsModel.__tablename__
    assert add_column.call_args.kwargs.get("schema") == (
        LiquidityDynamicsModel.__table__.schema
    )


def test_downgrade_drops_the_column_from_the_same_schema():
    module = _load_migration()
    with patch.object(module.op, "drop_column") as drop_column:
        module.downgrade()
    assert drop_column.call_args.args[0] == LiquidityDynamicsModel.__tablename__
    assert drop_column.call_args.kwargs.get("schema") == (
        LiquidityDynamicsModel.__table__.schema
    )

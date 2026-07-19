"""Schema assertions for migration 0022 runtime persistence objects."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from unittest.mock import Mock, call

import sqlalchemy as sa

MIGRATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "alembic"
    / "versions"
    / "0022_runtime_persistence_schema.py"
)


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0022", MIGRATION_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _column_map(create_table_call: call) -> dict[str, sa.Column]:
    return {
        arg.name: arg
        for arg in create_table_call.args[1:]
        if isinstance(arg, sa.Column)
    }


def test_revision_chain():
    module = _load_migration()
    assert module.revision == "0022"
    assert module.down_revision == "0021"


def test_upgrade_creates_exact_runtime_schema_objects():
    module = _load_migration()
    module.op = Mock()

    module.upgrade()

    assert module.op.create_table.call_count == 2
    assert module.op.create_index.call_count == 2
    assert module.op.add_column.call_count == 2

    mech_call, regime_call = module.op.create_table.call_args_list
    assert mech_call.args[0] == "staging_mech_directives"
    assert mech_call.kwargs == {"schema": "booksmart_data"}
    assert regime_call.args[0] == "regime_transitions"
    assert regime_call.kwargs == {"schema": "booksmart_data"}

    mech = _column_map(mech_call)
    assert list(mech) == [
        "id",
        "created_at",
        "cycle_id",
        "panel_id",
        "instrument",
        "brief_mode",
        "regime",
        "bias",
        "conviction",
        "primary_p",
        "dimensions_aligned",
        "invalidation",
        "squeeze_watch",
        "alt1_bias",
        "alt1_p",
        "alt1_activation",
        "alt2_bias",
        "alt2_p",
        "alt2_activation",
        "rules_fired",
        "digest_text",
        "brain_regime",
        "brain_bias",
        "brain_conviction",
        "brain_primary_p",
        "brain_malformed",
        "brain_text",
        "match_bias",
        "match_regime",
        "match_conviction",
        "generated_at",
    ]
    mech_types = {
        "id": sa.BigInteger,
        "created_at": sa.DateTime,
        "cycle_id": sa.Text,
        "panel_id": sa.Text,
        "instrument": sa.Text,
        "brief_mode": sa.Text,
        "regime": sa.Text,
        "bias": sa.Text,
        "conviction": sa.Text,
        "primary_p": sa.Float,
        "dimensions_aligned": sa.Integer,
        "invalidation": sa.Text,
        "squeeze_watch": sa.Text,
        "alt1_bias": sa.Text,
        "alt1_p": sa.Float,
        "alt1_activation": sa.Text,
        "alt2_bias": sa.Text,
        "alt2_p": sa.Float,
        "alt2_activation": sa.Text,
        "rules_fired": sa.Text,
        "digest_text": sa.Text,
        "brain_regime": sa.Text,
        "brain_bias": sa.Text,
        "brain_conviction": sa.Text,
        "brain_primary_p": sa.Float,
        "brain_malformed": sa.Boolean,
        "brain_text": sa.Text,
        "match_bias": sa.Boolean,
        "match_regime": sa.Boolean,
        "match_conviction": sa.Boolean,
        "generated_at": sa.DateTime,
    }
    assert all(isinstance(mech[name].type, type_) for name, type_ in mech_types.items())
    assert isinstance(mech["id"].type, sa.BigInteger)
    assert mech["id"].primary_key is True
    assert {name for name, column in mech.items() if column.primary_key} == {"id"}
    assert isinstance(mech["id"].server_default, sa.Identity)
    assert mech["id"].server_default.always is False
    assert isinstance(mech["created_at"].type, sa.DateTime)
    assert mech["created_at"].type.timezone is True
    assert mech["generated_at"].type.timezone is True
    assert isinstance(mech["primary_p"].type, sa.Float)
    assert isinstance(mech["dimensions_aligned"].type, sa.Integer)
    assert isinstance(mech["brain_malformed"].type, sa.Boolean)
    assert mech["brief_mode"].nullable is False
    assert mech["generated_at"].nullable is False
    assert all(
        column.nullable is True
        for name, column in mech.items()
        if name not in {"id", "brief_mode", "generated_at", "created_at"}
    )

    regime = _column_map(regime_call)
    assert list(regime) == [
        "id",
        "created_at",
        "instrument",
        "axis",
        "window",
        "previous_label",
        "new_label",
        "kind",
        "magnitude",
        "vol_regime",
        "window_fill_pct",
        "confirmed_minutes",
        "grade",
        "conjunction_json",
        "advisory_sent",
    ]
    regime_types = {
        "id": sa.BigInteger,
        "created_at": sa.DateTime,
        "instrument": sa.Text,
        "axis": sa.Text,
        "window": sa.Text,
        "previous_label": sa.Text,
        "new_label": sa.Text,
        "kind": sa.Text,
        "magnitude": sa.Float,
        "vol_regime": sa.Text,
        "window_fill_pct": sa.Float,
        "confirmed_minutes": sa.Integer,
        "grade": sa.Text,
        "conjunction_json": sa.Text,
        "advisory_sent": sa.Boolean,
    }
    assert all(
        isinstance(regime[name].type, type_)
        for name, type_ in regime_types.items()
    )
    assert isinstance(regime["id"].type, sa.BigInteger)
    assert regime["id"].primary_key is True
    assert {name for name, column in regime.items() if column.primary_key} == {"id"}
    assert isinstance(regime["id"].server_default, sa.Identity)
    assert regime["id"].server_default.always is True
    assert isinstance(regime["created_at"].type, sa.DateTime)
    assert regime["created_at"].type.timezone is True
    assert isinstance(regime["magnitude"].type, sa.Float)
    assert isinstance(regime["confirmed_minutes"].type, sa.Integer)
    assert isinstance(regime["advisory_sent"].type, sa.Boolean)
    assert {
        name for name, column in regime.items() if column.nullable is False
    } == {
        "id",
        "created_at",
        "instrument",
        "axis",
        "window",
        "previous_label",
        "new_label",
        "kind",
        "confirmed_minutes",
        "advisory_sent",
    }
    assert all(
        regime[name].nullable is True
        for name in (
            "magnitude",
            "vol_regime",
            "window_fill_pct",
            "grade",
            "conjunction_json",
        )
    )

    assert module.op.create_index.call_args_list == [
        call(
            "ix_bd_regtrans_created_at",
            "regime_transitions",
            ["created_at"],
            schema="booksmart_data",
        ),
        call(
            "ix_bd_regtrans_kind",
            "regime_transitions",
            ["kind"],
            schema="booksmart_data",
        ),
    ]

    added = module.op.add_column.call_args_list
    assert [item.args[0] for item in added] == [
        "signal_attempts",
        "staging_signal_attempts",
    ]
    for item in added:
        column = item.args[1]
        assert item.kwargs == {"schema": "booksmart_data"}
        assert column.name == "decision_json"
        assert isinstance(column.type, sa.Text)
        assert column.nullable is True


def test_downgrade_drops_only_0022_objects():
    module = _load_migration()
    module.op = Mock()

    module.downgrade()

    assert module.op.drop_column.call_args_list == [
        call(
            "staging_signal_attempts",
            "decision_json",
            schema="booksmart_data",
        ),
        call("signal_attempts", "decision_json", schema="booksmart_data"),
    ]
    assert module.op.drop_table.call_args_list == [
        call("regime_transitions", schema="booksmart_data"),
        call("staging_mech_directives", schema="booksmart_data"),
    ]

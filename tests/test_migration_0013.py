"""Schema assertions for migration 0013 (master data repository, Phase A).

These tests validate the SQLAlchemy model metadata and the migration's
revision chain WITHOUT connecting to a live database. Applying the migration
against a real TimescaleDB instance is an acceptance-gate step run manually /
in CI (alembic upgrade head + downgrade + re-upgrade on a scratch container).
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest
from sqlalchemy import DateTime, Text

from booksmart.core.models import (
    BboQuoteModel,
    ClustererCheckpointModel,
    DailyBarModel,
    DataCoverageModel,
    LargeTradeAlertModel,
    LargeTradeFollowThroughModel,
    MbpSnapshotModel,
    OptionsTradeModel,
    SVIAlertModel,
    TradeModel,
    UOAAdvStateModel,
    UOAEventModel,
)

# (model, expected tablename, expected PK columns, sample non-PK columns)
MODEL_SPECS = [
    (TradeModel, "trades", {"ts", "instrument", "trade_id"},
     {"price", "volume", "side", "aggressor_raw", "source"}),
    (BboQuoteModel, "bbo_quotes", {"ts", "instrument"},
     {"bid", "ask", "bid_size", "ask_size"}),
    (MbpSnapshotModel, "mbp_snapshots", {"ts", "instrument"},
     {"bids", "asks", "update_type"}),
    (OptionsTradeModel, "options_trades", {"ts", "symbol", "trade_id"},
     {"underlying", "exchange", "price", "volume", "aggressor"}),
    (DailyBarModel, "daily_bars", {"trade_date", "instrument"},
     {"open", "high", "low", "close", "settlement_price",
      "volume", "num_trades", "bid_volume", "ask_volume", "source"}),
    (DataCoverageModel, "data_coverage", {"id"},
     {"data_type", "instrument", "start_ts", "end_ts", "source",
      "created_at", "updated_at"}),
    (LargeTradeAlertModel, "large_trade_alerts", {"ts", "instrument", "trade_id"},
     {"threshold_contracts", "trade_volume", "side", "price"}),
    (LargeTradeFollowThroughModel, "large_trade_followthroughs",
     {"triggered_at", "instrument", "originating_trade_id", "stage"},
     {"side", "window_start", "window_end", "threshold",
      "volume_total", "contributing_trades"}),
    (SVIAlertModel, "svi_alerts", {"ts", "instrument"},
     {"flow_regime", "previous_regime", "signed_pressure_short",
      "persistence_lag1", "message"}),
    (UOAEventModel, "uoa_events", {"ts", "symbol", "signal_type", "event_seq"},
     {"underlying", "strike", "expiry", "option_type", "severity", "volume",
      "open_interest", "volume_oi_ratio", "volume_vs_adv", "delta", "premium",
      "trade_side", "dte", "moneyness", "source_trade_id"}),
    (ClustererCheckpointModel, "clusterer_checkpoints", {"ts", "instrument"},
     {"checkpoints"}),
    (UOAAdvStateModel, "uoa_adv_state", {"symbol", "trade_date"},
     {"session_volume", "session_premium"}),
]


def _load_migration():
    path = (
        Path(__file__).resolve().parents[1]
        / "alembic"
        / "versions"
        / "0013_data_repository.py"
    )
    spec = importlib.util.spec_from_file_location("migration_0013", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize("model, tablename, pk, _cols", MODEL_SPECS,
                         ids=[s[1] for s in MODEL_SPECS])
def test_model_tablename(model, tablename, pk, _cols):
    assert model.__tablename__ == tablename


@pytest.mark.parametrize("model, _tablename, pk, _cols", MODEL_SPECS,
                         ids=[s[1] for s in MODEL_SPECS])
def test_model_primary_key(model, _tablename, pk, _cols):
    pk_cols = set(model.__table__.primary_key.columns.keys())
    assert pk_cols == pk


@pytest.mark.parametrize("model, _tablename, _pk, cols", MODEL_SPECS,
                         ids=[s[1] for s in MODEL_SPECS])
def test_model_columns_present(model, _tablename, _pk, cols):
    actual = set(model.__table__.columns.keys())
    missing = cols - actual
    assert not missing, f"{model.__tablename__} missing columns: {missing}"


def test_migration_revision_chain():
    module = _load_migration()
    assert module.revision == "0013"
    assert module.down_revision == "0012"


def test_migration_creates_expected_tables():
    module = _load_migration()
    expected = {
        "trades", "bbo_quotes", "mbp_snapshots", "options_trades", "daily_bars",
        "data_coverage", "large_trade_alerts", "large_trade_followthroughs",
        "svi_alerts", "uoa_events", "clusterer_checkpoints", "uoa_adv_state",
    }
    assert expected == set(module._NEW_TABLES)


def test_migration_reconciliation_targets_dormant_tables():
    module = _load_migration()
    reconciled = {table for table, _cols in module._RECONCILE}
    assert reconciled == {
        "program_detections",
        "liquidity_dynamics",
        "liquidity_key_levels",
        "liquidity_regimes",
    }


def test_uoa_event_model_types_match_runtime_event_shape():
    assert isinstance(UOAEventModel.__table__.c.expiry.type, DateTime)
    assert getattr(UOAEventModel.__table__.c.expiry.type, "timezone", False) is True
    assert isinstance(UOAEventModel.__table__.c.moneyness.type, Text)


def test_migration_uses_timestamptz_and_text_for_uoa_event_shape():
    sql = (
        Path(__file__).resolve().parents[1]
        / "alembic"
        / "versions"
        / "0013_data_repository.py"
    ).read_text(encoding="utf-8")

    assert "expiry TIMESTAMP WITH TIME ZONE" in sql
    assert "moneyness TEXT" in sql

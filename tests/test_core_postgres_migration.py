from __future__ import annotations

import importlib.util
from pathlib import Path

from booksmart.core import models  # noqa: F401
from booksmart.core.database import Base

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MIGRATION_PATH = PROJECT_ROOT / "alembic" / "versions" / "0005_add_core_postgres_tables.py"
PREEXISTING_MIGRATION_TABLES = {
    "system_metrics",
    "svi_metrics",
    "volume_profile_snapshots",
    "minute_bars",
    "sweep_events",
    # Phase B capture/storage tables are owned by migration 0013, not 0005.
    "trades",
    "bbo_quotes",
    "mbp_snapshots",
    "options_trades",
    "daily_bars",
    "data_coverage",
    "large_trade_alerts",
    "large_trade_followthroughs",
    "svi_alerts",
    "uoa_events",
    "clusterer_checkpoints",
    "uoa_adv_state",
    # The heatmap column store is owned by migration 0035.
    "heatmap_columns",
    # The confirmed front-month contract is owned by migration 0036.
    "active_contract",
    # Refill episodes (D358) are owned by migration 0038.
    "refill_episodes",
    # The episode log (locked decision 3) is owned by migration 0040.
    "pattern_episodes",
    # The emission-gate log (EI-5b) is owned by migration 0043.
    "ledger_gate_decisions",
}

# Tables that migration 0005 still lists in CORE_TABLE_NAMES for historical
# reasons, but whose ORM models were removed and which a later migration drops,
# so they no longer appear among the live public-schema model tables. Migration
# 0017 (Phase 11 / AG-2..AG-4) drops the dormant legacy tables below.
PHASE11_DROPPED_TABLES = {
    "signals",
    "signal_updates",
    "signal_outcomes",
    "rd_performance",
    "liquidity_markers",
    "max_liquidity_levels",
    "absorption_at_levels",
    "program_detections",  # ProgramDetectionModel removed; migration 0019 drops it (buy/sell removal).
}


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0005", MIGRATION_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_0005_covers_all_core_model_tables_not_already_migrated():
    migration = _load_migration()

    # The booksmart-data sprint (§1.2) registers schema-qualified
    # ``booksmart_data`` models on the shared Base; this test only reasons about
    # the public-schema core tables migration 0005 owns.
    model_tables = {
        name for name, table in Base.metadata.tables.items() if table.schema is None
    } - PREEXISTING_MIGRATION_TABLES

    assert set(migration.CORE_TABLE_NAMES) - PHASE11_DROPPED_TABLES == model_tables


def test_0005_includes_delta_runtime_tables():
    migration = _load_migration()

    assert set(migration.CRITICAL_RUNTIME_TABLES) == {"delta_metrics", "session_cvd"}
    assert set(migration.CRITICAL_RUNTIME_TABLES) <= set(migration.CORE_TABLE_NAMES)


def test_0005_creates_delta_tables_as_hypertables():
    sql = MIGRATION_PATH.read_text(encoding="utf-8")

    assert "create_hypertable(" in sql
    assert "'delta_metrics', 'timestamp'" in sql
    assert "'session_cvd', 'timestamp'" in sql


def test_booksmart_data_models_no_signalmodel_registry_collision():
    """Regression: importing ``booksmart_data_models`` alongside ``core.models``
    must not collide on the shared declarative registry.

    Both modules map onto the same core ``Base`` (§1.2). The data model is named
    ``BdSignalModel`` (not ``SignalModel``) so the shared registry has a unique
    class name: a second class reusing ``"SignalModel"`` once made mapper
    configuration — and therefore every core ORM query in the process — raise
    ``InvalidRequestError: Multiple classes found for path "SignalModel"``. The
    legacy public ``SignalModel`` was itself dropped in Phase 11 (AG-2), so the
    collision can no longer arise; this guards that the shared registry still
    configures cleanly with ``BdSignalModel`` as the sole such class.
    """
    from sqlalchemy import select
    from sqlalchemy.orm import configure_mappers

    from booksmart.core import booksmart_data_models  # noqa: F401

    # Resolve every string relationship across the shared registry — the exact
    # step that failed when the data module shadowed the core SignalModel name.
    configure_mappers()

    # An ORM query on an unrelated core model must still compile (the control
    # that raised WITH the collision present).
    assert "trades" in str(select(models.TradeModel))

    # The surviving signal model lives on the booksmart_data schema.
    assert booksmart_data_models.BdSignalModel.__table__.schema == "booksmart_data"

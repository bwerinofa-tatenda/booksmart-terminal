"""Persistence guards for SVI metrics (D10 observability columns).

Two concerns mirror ``test_absorption_persistence.py``:

1. Field drift — every SVIUpdate field the writer persists must have a
   matching column on ``SVIMetricModel``. The 2026-06-11 confirmation-machine
   sprint added ``snr``/``instant_regime``/``regime_age_seconds`` to both the
   event and the table; these tests fail if a future field is added to the
   event-to-row mapping without a column (or with a name mismatch).

2. Writer mapping — ``main.py:on_svi_update`` builds ``SVIMetricModel`` inline
   in a ``create_app`` closure that cannot be imported, so the exact keyword
   mapping is replicated here against the real model and exercised with a
   fully-populated update. The new observability columns must round-trip.

The 0012 migration is exercised the way the other column-add migrations are
(revision-chain via module load + SQL text assertions).
"""

from __future__ import annotations

import importlib.util
from datetime import datetime, timezone
from pathlib import Path

from booksmart.core.models import SVIMetricModel
from booksmart.core.types import SVIUpdate

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MIGRATION_PATH = (
    PROJECT_ROOT / "alembic" / "versions" / "0012_svi_confirmation_observability.py"
)

_BASE_TS = datetime(2026, 6, 6, 8, 0, tzinfo=timezone.utc)

# Columns the writer never sets (warm-up/horizon/window fields live only on the
# event for downstream consumers; the table has no column for them).
_EVENT_FIELDS_WITHOUT_COLUMN = {
    "signal_horizon",
    "window_seconds",
    "sample_count",
    "window_fill_pct",
}


def _svi_update() -> SVIUpdate:
    """A fully-populated SVI update (every persisted field set non-default)."""
    return SVIUpdate(
        instrument="GCM6",
        timestamp=_BASE_TS,
        bucket_volume=500,
        buckets_completed=42,
        bucket_duration_seconds=748.5,
        signed_imbalance=0.31,
        signed_pressure_short=0.18,
        signed_pressure_long=0.14,
        signed_pressure_ema=0.16,
        cum_signed_volume=12000,
        persistence_lag1=0.05,
        persistence_lag_k=[0.05, 0.02, -0.01],
        run_length=6,
        sign_flip_rate=0.12,
        imbalance_dispersion=0.09,
        lead_corr_k=0.04,
        pressure_price_divergence=True,
        flow_regime="TRENDING_LONG",
        snr=0.6123,
        instant_regime="TRENDING_LONG",
        regime_age_seconds=1497.0,
    )


def _writer_row(event: SVIUpdate) -> SVIMetricModel:
    """Replica of the ``main.py:on_svi_update`` keyword mapping."""
    return SVIMetricModel(
        timestamp=event.timestamp,
        instrument=event.instrument,
        bucket_volume=event.bucket_volume,
        buckets_completed=event.buckets_completed,
        bucket_duration_seconds=event.bucket_duration_seconds,
        signed_imbalance=event.signed_imbalance,
        signed_pressure_short=event.signed_pressure_short,
        signed_pressure_long=event.signed_pressure_long,
        signed_pressure_ema=event.signed_pressure_ema,
        cum_signed_volume=event.cum_signed_volume,
        persistence_lag1=event.persistence_lag1,
        persistence_lag_k=event.persistence_lag_k,
        run_length=event.run_length,
        sign_flip_rate=event.sign_flip_rate,
        imbalance_dispersion=event.imbalance_dispersion,
        lead_corr_k=event.lead_corr_k,
        pressure_price_divergence=event.pressure_price_divergence,
        flow_regime=event.flow_regime,
        snr=event.snr,
        instant_regime=event.instant_regime,
        regime_age_seconds=event.regime_age_seconds,
    )


def _load_migration():
    spec = importlib.util.spec_from_file_location("migration_0012", MIGRATION_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_observability_columns_present():
    columns = {c.name for c in SVIMetricModel.__table__.columns}
    assert {"snr", "instant_regime", "regime_age_seconds"} <= columns


def test_observability_columns_nullable():
    columns = {c.name: c for c in SVIMetricModel.__table__.columns}
    assert columns["snr"].nullable is True
    assert columns["instant_regime"].nullable is True
    assert columns["regime_age_seconds"].nullable is True


def test_persisted_event_fields_have_columns():
    columns = {c.name for c in SVIMetricModel.__table__.columns}
    missing = [
        f
        for f in SVIUpdate.__dataclass_fields__
        if f not in columns and f not in _EVENT_FIELDS_WITHOUT_COLUMN
    ]
    assert not missing, f"SVIUpdate fields without a column: {missing}"


def test_writer_mapping_roundtrips_observability():
    event = _svi_update()
    row = _writer_row(event)

    assert row.instrument == event.instrument
    assert row.flow_regime == "TRENDING_LONG"
    assert row.snr == event.snr
    assert row.instant_regime == event.instant_regime
    assert row.regime_age_seconds == event.regime_age_seconds


def test_writer_mapping_handles_warming_up_defaults():
    event = _svi_update()
    event.instant_regime = "WARMING_UP"
    event.snr = 0.0
    event.regime_age_seconds = 0.0
    row = _writer_row(event)

    assert row.instant_regime == "WARMING_UP"
    assert row.snr == 0.0
    assert row.regime_age_seconds == 0.0


def test_0012_revision_chain():
    migration = _load_migration()

    assert migration.revision == "0012"
    assert migration.down_revision == "0011"


def test_0012_upgrade_adds_observability_columns():
    sql = MIGRATION_PATH.read_text(encoding="utf-8")

    assert "ALTER TABLE svi_metrics" in sql
    assert "ADD COLUMN IF NOT EXISTS snr NUMERIC(8, 4)" in sql
    assert "ADD COLUMN IF NOT EXISTS instant_regime TEXT" in sql
    assert "ADD COLUMN IF NOT EXISTS regime_age_seconds NUMERIC(10, 2)" in sql
    # Exactly three columns are added (mirror of the downgrade's one-DROP-template
    # pin): a fourth ADD COLUMN would be an unintended schema change.
    assert sql.count("ADD COLUMN") == 3


def test_0012_downgrade_drops_only_new_columns():
    """Downgrade drops exactly the three new columns (template loop over the tuple)."""
    migration = _load_migration()
    sql = MIGRATION_PATH.read_text(encoding="utf-8")

    # The tuple is the single source of truth for which columns get dropped, and
    # downgrade iterates it via an f-string template (the literal column names
    # therefore never appear pre-interpolation in the source).
    assert migration.SVI_NEW_COLUMNS == ("snr", "instant_regime", "regime_age_seconds")
    assert "for column_name in reversed(SVI_NEW_COLUMNS):" in sql
    assert (
        'ALTER TABLE svi_metrics DROP COLUMN IF EXISTS {column_name};' in sql
    )
    # No other svi_metrics column is named in a hand-written DROP statement.
    assert sql.count("DROP COLUMN") == 1

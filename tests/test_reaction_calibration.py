"""Host-only, read-only horizon-calibration CLI over ``level_reactions``.

Exercises ``build_report`` against an in-memory SQLite standing in for the
read-only ``booksmart_data`` store: the per-horizon scenario summary, the
horizon x age x tier x role table (hold/break/trap/phantom rates), and the
naked hi/lo roll-up. Also covers the ``--min-rows`` guard that degrades the
report to raw counts while the store is still near-empty.
"""

from __future__ import annotations

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool

from signal_lab.tier_1_measure.reaction_calibration import reaction_calibration as rc


@pytest.fixture()
def sqlite_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    with engine.begin() as conn:
        conn.execute(
            text(
                "CREATE TABLE level_reactions "
                "(horizon TEXT, level_age_days REAL, tier TEXT, role TEXT, "
                "scenario TEXT, instrument TEXT, created_at TEXT)"
            )
        )
    return engine


def _patch_conn(monkeypatch, engine):
    monkeypatch.setattr(rc, "_connect_readonly", lambda target=None: engine.connect())


def _insert(conn, rows: list[tuple]) -> None:
    conn.execute(
        text(
            "INSERT INTO level_reactions "
            "(horizon, level_age_days, tier, role, scenario, instrument, created_at) "
            "VALUES (:horizon, :age, :tier, :role, :scenario, :instrument, :created_at)"
        ),
        [
            {
                "horizon": h,
                "age": age,
                "tier": tier,
                "role": role,
                "scenario": scenario,
                "instrument": inst,
                "created_at": "2026-06-14T12:00:00+00:00",
            }
            for (h, age, tier, role, scenario, inst) in rows
        ],
    )


def test_reaction_calibration_rates_when_sufficient(sqlite_engine, monkeypatch):
    with sqlite_engine.begin() as conn:
        _insert(
            conn,
            # A 5-day-old daily high (age band [3-7)): held 3x, broke once.
            [("daily", 5.0, "A", "resistance", "S1_CONFIRMED", "GC")] * 3
            + [("daily", 5.0, "A", "resistance", "S2_CONFIRMED", "GC")]
            # Naked 5-day-old daily level: held twice, broke once.
            + [("daily", 5.0, "A", "support", "NAKED_HOLD", "GC")] * 2
            + [("daily", 5.0, "A", "support", "NAKED_BREAK", "GC")],
        )
    _patch_conn(monkeypatch, sqlite_engine)

    # min_rows=1 forces the calibrated (rates) path with a small seed.
    report = rc.build_report(":memory:", min_rows=1)

    assert "# Level-Reaction Horizon Calibration" in report
    assert "instrument: ALL" in report
    assert "total rows: 7" in report
    # Sufficient ⇒ rates are shown, header is NOT the raw-counts degradation.
    assert "(raw counts)" not in report
    assert "INSUFFICIENT FOR CALIBRATION" not in report

    # Per-horizon scenario summary aggregates every bucket of the horizon.
    assert "## Per-horizon scenario counts" in report
    assert "daily" in report
    assert "hold=3" in report
    assert "break=1" in report
    assert "naked_hold=2" in report

    # Horizon x age x tier x role table: the 3-of-4 hold ⇒ 75.0% hold rate.
    assert "## Horizon x age x tier x role" in report
    assert "[3-7)" in report
    assert "resistance" in report
    assert "75.0%" in report

    # Naked roll-up: 2-of-3 naked holds ⇒ 66.7%.
    assert "## Naked hi/lo roll-up (horizon x age)" in report
    assert "66.7%" in report


def test_reaction_calibration_raw_counts_when_insufficient(sqlite_engine, monkeypatch):
    with sqlite_engine.begin() as conn:
        _insert(
            conn,
            [
                ("weekly", None, "B", "support", "S1_CONFIRMED", "GC"),
                ("weekly", None, "B", "support", "S1_CONFIRMED", "GC"),
            ],
        )
    _patch_conn(monkeypatch, sqlite_engine)

    # Default min-rows guard (30): 2 rows ⇒ raw counts only, rates suppressed.
    report = rc.build_report(":memory:")

    assert "total rows: 2" in report
    assert "INSUFFICIENT FOR CALIBRATION" in report
    assert "(raw counts)" in report
    # Null level_age_days folds into the "null" age band.
    assert "weekly" in report
    assert "null" in report
    # Rates are suppressed in this mode.
    assert "%" not in report


def test_reaction_calibration_filters_by_instrument(sqlite_engine, monkeypatch):
    with sqlite_engine.begin() as conn:
        _insert(
            conn,
            [
                ("daily", 2.0, "A", "resistance", "S1_CONFIRMED", "GC"),
                ("daily", 2.0, "A", "resistance", "S1_CONFIRMED", "SI"),
                ("daily", 2.0, "A", "resistance", "S2_CONFIRMED", "SI"),
            ],
        )
    _patch_conn(monkeypatch, sqlite_engine)

    report = rc.build_report(":memory:", instrument="GC", min_rows=1)

    # Only the single GC row survives the instrument filter.
    assert "instrument: GC" in report
    assert "total rows: 1" in report


def test_reaction_calibration_no_rows(sqlite_engine, monkeypatch):
    _patch_conn(monkeypatch, sqlite_engine)

    report = rc.build_report(":memory:")

    assert "total rows: 0" in report
    assert "(no rows)" in report
    assert "(no naked rows)" in report

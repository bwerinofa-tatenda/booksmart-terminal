"""Phase 7 — the offline outcome-calibration CLI over the committed streams.

Exercises ``build_report`` against an in-memory SQLite standing in for the
read-only ``booksmart_data`` store: the ``signal_events`` outcome report
(win-rate / sequencing / time-to-first-target) and the ``--stream`` alert
summaries.
"""

from __future__ import annotations

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.pool import StaticPool

from signal_lab.tier_1_measure.outcome_calibration import outcome_calibration as oc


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
                "CREATE TABLE signals (signal_code TEXT, confidence TEXT, "
                "trigger TEXT, generated_at TEXT)"
            )
        )
        conn.execute(
            text(
                "CREATE TABLE signal_events (signal_id TEXT, update_type TEXT, "
                "target_index INTEGER, ts TEXT)"
            )
        )
        conn.execute(
            text("CREATE TABLE flow_absorption_events (ts TEXT, detection_method TEXT, side TEXT)")
        )
        conn.execute(
            text(
                "CREATE TABLE uoa_alerts "
                "(ts TEXT, severity TEXT, symbol TEXT, signal_type TEXT, "
                "conviction_weight REAL)"
            )
        )
    return engine


def _patch_conn(monkeypatch, engine):
    monkeypatch.setattr(oc, "_connect_readonly", lambda target=None: engine.connect())


def test_outcome_calibration_signal_events_win_rate(sqlite_engine, monkeypatch):
    with sqlite_engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO signals VALUES "
                "('S1','HIGH','S1_trigger','2026-06-14T12:00:00+00:00'),"
                "('S2','HIGH','S1_trigger','2026-06-14T12:00:00+00:00')"
            )
        )
        conn.execute(
            text(
                "INSERT INTO signal_events VALUES "
                "('S1','TARGET_HIT',0,'2026-06-14T12:02:00+00:00'),"
                "('S2','STOP_HIT',NULL,'2026-06-14T12:01:00+00:00')"
            )
        )
    _patch_conn(monkeypatch, sqlite_engine)

    report = oc.build_report(":memory:", stream="signal_events")

    assert "Win-rate by tier x trigger" in report
    assert "HIGH" in report
    # One first-target win + one stop ⇒ 50% win-rate on the HIGH/S1_trigger bucket.
    assert "50.0%" in report
    assert "Stop-before-target sequencing" in report
    assert "Time-to-first-target histogram" in report
    # S1 hit its first target 120s after generation ⇒ <5m band.
    assert "<5m" in report


def test_outcome_calibration_uoa_alerts_stream(sqlite_engine, monkeypatch):
    with sqlite_engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO uoa_alerts VALUES "
                "('2026-06-14T12:00:00+00:00','HIGH','OGQ6C3400','VOLUME_SPIKE',0.6),"
                "('2026-06-14T13:00:00+00:00','EXTREME','OGQ6C3400','VOLUME_SPIKE',0.9)"
            )
        )
    _patch_conn(monkeypatch, sqlite_engine)

    report = oc.build_report(":memory:", stream="uoa_alerts")

    assert "UOA alerts per day" in report
    assert "By severity" in report
    assert "rate-limit behaviour" in report
    assert "OGQ6C3400" in report
    # A clean stream says nothing about duplicates: the notice must be evidence,
    # not decoration, or it stops meaning anything when it does appear.
    assert "duplicate row(s) dropped" not in report


def test_outcome_calibration_uoa_alerts_drops_double_written_rows(
    sqlite_engine, monkeypatch
):
    """S10 / #79 — a re-persisted alert must not be counted twice.

    All three rows share one ``ts`` because that is what ``ts`` IS on this table:
    ``UOASnapshotAdapter.process_snapshot`` stamps every event of a poll cycle
    with a single ``datetime.now()``. Two rows are byte-identical on
    ``(ts, symbol, signal_type, severity)`` — the same alert written twice — and
    the third differs only in ``severity``, which the provider's
    ``symbol:severity`` rate limiter permits and which must therefore SURVIVE.
    """
    with sqlite_engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO uoa_alerts VALUES "
                "('2026-06-14T12:00:02+00:00','EXTREME','OGQ6C3400','VOLUME_SPIKE',0.9),"
                "('2026-06-14T12:00:02+00:00','EXTREME','OGQ6C3400','VOLUME_SPIKE',0.9),"
                "('2026-06-14T12:00:02+00:00','MEDIUM','OGQ6C3400','VOLUME_SPIKE',0.3)"
            )
        )
    _patch_conn(monkeypatch, sqlite_engine)

    report = oc.build_report(":memory:", stream="uoa_alerts")

    # The copy is dropped and the differing-severity row is kept: 2, not 3 and not 1.
    assert "2026-06-14      2 alerts" in report
    assert "EXTREME=1 MEDIUM=1" in report
    # Conviction is the number that reaches signal weight, so it is the one that
    # matters: (0.9 + 0.3) / 2, NOT the inflated (0.9 + 0.9 + 0.3) / 3.
    assert "mean=0.60" in report
    assert "mean=0.70" not in report
    # And the drop is reported rather than laundered — the write-side cause is
    # still open, so this rate is the evidence that chases it.
    assert "1 duplicate row(s) dropped" in report
    assert "33.3% of 3 fetched" in report


def test_outcome_calibration_flow_absorption_stream(sqlite_engine, monkeypatch):
    with sqlite_engine.begin() as conn:
        conn.execute(
            text(
                "INSERT INTO flow_absorption_events VALUES "
                "('2026-06-14T12:00:00+00:00','FLOW_DELTA','BUY'),"
                "('2026-06-14T12:30:00+00:00','LARGE_TRADE_FT','SELL')"
            )
        )
    _patch_conn(monkeypatch, sqlite_engine)

    report = oc.build_report(":memory:", stream="flow_absorption")

    assert "Flow-absorption events per day" in report
    assert "FLOW_DELTA" in report
    assert "By side" in report

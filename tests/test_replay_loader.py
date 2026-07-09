"""Tests for signal_lab.tier_1_measure.replay_harness.loaders."""

from __future__ import annotations

import gzip
import json
import sqlite3
from datetime import datetime, timezone

from signal_lab.tier_1_measure.replay_harness.loaders import load_attempts


def _create_fixture_db(path: str, rows: list[dict]) -> None:
    """Create a minimal signal_attempts table and insert rows."""
    conn = sqlite3.connect(path)
    conn.execute(
        """
        CREATE TABLE signal_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at TEXT NOT NULL,
            instrument TEXT NOT NULL,
            killzone TEXT,
            outcome TEXT NOT NULL,
            signal_type TEXT,
            confidence TEXT,
            failed_gate TEXT,
            veto_reason TEXT,
            error_class TEXT,
            macro_provider TEXT,
            macro_model TEXT,
            micro_provider TEXT,
            micro_model TEXT,
            latency_ms INTEGER,
            context_payload BLOB
        )
        """
    )
    for row in rows:
        ctx = row.get("context")
        payload = None
        if ctx is not None:
            raw = json.dumps(ctx, default=str).encode("utf-8")
            payload = gzip.compress(raw)
        conn.execute(
            """
            INSERT INTO signal_attempts
                (created_at, instrument, killzone, outcome, signal_type,
                 confidence, failed_gate, veto_reason, error_class,
                 macro_provider, macro_model, micro_provider, micro_model,
                 latency_ms, context_payload)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["created_at"],
                row.get("instrument", "GCM6"),
                row.get("killzone"),
                row["outcome"],
                row.get("signal_type"),
                row.get("confidence"),
                row.get("failed_gate"),
                row.get("veto_reason"),
                row.get("error_class"),
                row.get("macro_provider"),
                row.get("macro_model"),
                row.get("micro_provider"),
                row.get("micro_model"),
                row.get("latency_ms"),
                payload,
            ),
        )
    conn.commit()
    conn.close()


_SAMPLE_ROWS = [
    {
        "created_at": "2026-05-15T10:00:00+00:00",
        "instrument": "GCM6",
        "killzone": "LON1",
        "outcome": "NO_SIGNAL",
        "signal_type": "NO_SIGNAL",
        "failed_gate": "GATE_3",
        "context": {"svi": {"regime": "ABSORBING"}, "macro_brief": "bullish"},
    },
    {
        "created_at": "2026-05-15T14:00:00+00:00",
        "instrument": "GCM6",
        "killzone": "NY2",
        "outcome": "EMITTED",
        "signal_type": "LONG",
        "confidence": "HIGH",
        "context": {"svi": {"regime": "TRENDING_LONG"}, "macro_brief": "bullish"},
    },
    {
        "created_at": "2026-05-15T15:00:00+00:00",
        "instrument": "GCM6",
        "killzone": "NY3",
        "outcome": "VETOED",
        "signal_type": "SHORT",
        "confidence": "MEDIUM",
        "veto_reason": "insufficient_frameworks",
        "context": None,
    },
]


class TestLoadAttempts:
    def test_loads_all_rows(self, tmp_path):
        db = str(tmp_path / "test.db")
        _create_fixture_db(db, _SAMPLE_ROWS)

        results = load_attempts(db)
        assert len(results) == 3

    def test_decompresses_context(self, tmp_path):
        db = str(tmp_path / "test.db")
        _create_fixture_db(db, _SAMPLE_ROWS)

        results = load_attempts(db)
        first = results[0]
        assert first["context"] is not None
        assert first["context"]["svi"]["regime"] == "ABSORBING"

    def test_none_context_when_payload_missing(self, tmp_path):
        db = str(tmp_path / "test.db")
        _create_fixture_db(db, _SAMPLE_ROWS)

        results = load_attempts(db)
        vetoed = [r for r in results if r["outcome"] == "VETOED"][0]
        assert vetoed["context"] is None

    def test_since_until_filter(self, tmp_path):
        db = str(tmp_path / "test.db")
        _create_fixture_db(db, _SAMPLE_ROWS)

        results = load_attempts(
            db,
            since=datetime(2026, 5, 15, 13, 0, tzinfo=timezone.utc),
            until=datetime(2026, 5, 15, 14, 30, tzinfo=timezone.utc),
        )
        assert len(results) == 1
        assert results[0]["outcome"] == "EMITTED"

    def test_limit(self, tmp_path):
        db = str(tmp_path / "test.db")
        _create_fixture_db(db, _SAMPLE_ROWS)

        results = load_attempts(db, limit=1)
        assert len(results) == 1

    def test_preserves_metadata_fields(self, tmp_path):
        db = str(tmp_path / "test.db")
        _create_fixture_db(db, _SAMPLE_ROWS)

        results = load_attempts(db)
        first = results[0]
        assert first["instrument"] == "GCM6"
        assert first["killzone"] == "LON1"
        assert first["outcome"] == "NO_SIGNAL"
        assert first["failed_gate"] == "GATE_3"

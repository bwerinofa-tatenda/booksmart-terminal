"""Tests for the read-only construction replay (Plan 4 §3.3).

Pins: the RO-refusal contract (BOOKSMART_RO_URL required, no DATABASE_URL /
other connection-env fallback), fixture-mode read-only behavior (ZERO DB access,
writes only the requested report), and report content (every §3.3 bullet plus
the limitations paragraph). No database is touched anywhere in this module.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

_REPO = Path(__file__).resolve().parents[2]
_SCRIPT = _REPO / "scripts" / "replay_signal_construction.py"
_FIXTURE = _REPO / "tests" / "fixtures" / "signal_construction_paths.json"


def _load_module():
    spec = importlib.util.spec_from_file_location("replay_signal_construction", _SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


replay = _load_module()


# ── RO connection guard ──────────────────────────────────────────────────────


def test_resolve_ro_dsn_requires_ro_url():
    with pytest.raises(replay.ReplayConfigError):
        replay.resolve_ro_dsn({})


def test_resolve_ro_dsn_refuses_database_url():
    with pytest.raises(replay.ReplayConfigError):
        replay.resolve_ro_dsn({"DATABASE_URL": "postgresql://rw@db/booksmart"})


def test_resolve_ro_dsn_refuses_database_url_even_with_ro_present():
    with pytest.raises(replay.ReplayConfigError):
        replay.resolve_ro_dsn(
            {
                "BOOKSMART_RO_URL": "postgresql://ro@db/booksmart",
                "DATABASE_URL": "postgresql://rw@db/booksmart",
            }
        )


def test_resolve_ro_dsn_accepts_only_ro_url():
    dsn = replay.resolve_ro_dsn({"BOOKSMART_RO_URL": "postgresql://ro@db/booksmart"})
    assert dsn == "postgresql://ro@db/booksmart"


def test_main_db_mode_refuses_without_ro_url(tmp_path, monkeypatch):
    monkeypatch.delenv("BOOKSMART_RO_URL", raising=False)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    out = tmp_path / "r.md"
    rc = replay.main(["--since", "2026-07-13T00:00:00Z", "--output", str(out)])
    assert rc == 2
    assert not out.exists()  # refused before any DB access / write


def test_main_db_mode_refuses_when_database_url_present(tmp_path, monkeypatch):
    monkeypatch.setenv("BOOKSMART_RO_URL", "postgresql://ro@db/booksmart")
    monkeypatch.setenv("DATABASE_URL", "postgresql://rw@db/booksmart")
    out = tmp_path / "r.md"
    rc = replay.main(["--since", "2026-07-13T00:00:00Z", "--output", str(out)])
    assert rc == 2
    assert not out.exists()


def test_main_db_mode_requires_since(tmp_path, monkeypatch):
    monkeypatch.setenv("BOOKSMART_RO_URL", "postgresql://ro@db/booksmart")
    out = tmp_path / "r.md"
    rc = replay.main(["--output", str(out)])
    assert rc == 2


# ── fixture mode (read-only, zero DB) ────────────────────────────────────────


def test_fixture_mode_writes_report_without_db(tmp_path, monkeypatch):
    # Even with a bogus DATABASE_URL in the environment, fixture mode never
    # inspects the environment or opens a connection — it just replays the file.
    monkeypatch.setenv("DATABASE_URL", "postgresql://should-never-be-read")
    monkeypatch.delenv("BOOKSMART_RO_URL", raising=False)
    out = tmp_path / "report.md"
    rc = replay.main(["--fixture", str(_FIXTURE), "--output", str(out)])
    assert rc == 0
    assert out.exists()
    text = out.read_text(encoding="utf-8")
    assert "placement path replay" in text


def test_fixture_report_contains_every_bullet(tmp_path):
    out = tmp_path / "report.md"
    report = replay.run_fixture(_FIXTURE, out)
    # sessions / decisions / recipe counts / construction reasons.
    assert "sessions: 2" in report
    assert "## Decisions" in report
    assert "## Recipe counts" in report
    assert "S3_TRAP_REVERSAL" in report
    assert "## Construction primary reasons" in report
    assert "H9_TARGET_UNSOURCED" in report
    # activation / no-touch / pre-entry-stop.
    assert "activation (entry touched): 3" in report
    assert "no-touch (ENTRY_NOT_TOUCHED): 1" in report
    assert "pre_entry_stop" in report
    # planned risk / T1 / P2 R / MFE / MAE / capture ratio.
    assert "planned risk" in report
    assert "P2 R" in report
    assert "MFE" in report and "MAE" in report
    assert "T1 capture ratio" in report
    # outcomes-by-recipe matrix + coverage + discrepancy.
    assert "## Outcomes by recipe" in report
    assert "## Sampler coverage" in report
    assert "coverage: 100.00%" in report
    assert "discrepancies >1 tick: 0" in report
    # limitations paragraph.
    assert "## Limitations" in report
    assert "not fills" in report
    assert "sub-second extrema" in report
    assert "causal profitability" in report


def test_fixture_report_matches_gate_grep(tmp_path):
    # Mirror the §3.4 gate: grep -c "MFE\|MAE\|activation\|STOP_HIT" >= 4.
    out = tmp_path / "report.md"
    report = replay.run_fixture(_FIXTURE, out)
    tokens = ("MFE", "MAE", "activation", "STOP_HIT")
    hits = sum(1 for line in report.splitlines() if any(tok in line for tok in tokens))
    assert hits >= 4


# ── pure replay correctness ──────────────────────────────────────────────────


def test_replay_one_activation_and_ladder_complete():
    record = {
        "signal_id": "010101NY1",
        "signal_type": "LONG",
        "tick": 0.5,
        "emitted_at": "2026-07-13T14:00:00+00:00",
        "entry_price": 100.5,
        "stop": 98.0,
        "targets": [102.0, 104.0],
        "entry_zone_low": 100.0,
        "entry_zone_high": 101.0,
        "recipe": "S1_DEFENDED_REVERSAL",
        "trades": [
            ["2026-07-13T14:00:00+00:00", 100.5],
            ["2026-07-13T14:00:01+00:00", 103.0],
            ["2026-07-13T14:00:02+00:00", 104.0],
        ],
        "payload_placement_path": None,
    }
    out = replay.replay_one(record)
    assert out["activated"] is True
    assert out["terminal_reason"] == replay.TERMINAL_TARGET_LADDER_COMPLETE
    assert out["t1_crossed"] is True
    assert out["mfe_points"] == 3.5  # 104 - 100.5
    assert out["covered"] is False  # no payload path present


def test_replay_one_flags_extrema_discrepancy():
    record = {
        "signal_id": "010101NY2",
        "signal_type": "LONG",
        "tick": 0.5,
        "emitted_at": "2026-07-13T14:00:00+00:00",
        "entry_price": 100.5,
        "stop": 90.0,
        "targets": [105.0],
        "entry_zone_low": 100.0,
        "entry_zone_high": 101.0,
        "trades": [
            ["2026-07-13T14:00:00+00:00", 100.5],
            ["2026-07-13T14:00:01+00:00", 99.0],  # replay min = 99.0
        ],
        # Payload claims a wildly different min ⇒ >1 tick discrepancy.
        "payload_placement_path": {"min_price": 80.0, "max_price": 100.5},
    }
    out = replay.replay_one(record)
    assert out["covered"] is True
    assert out["extrema_discrepancy"] is True


def test_replay_records_counts_pre_entry_stop():
    records = replay.load_fixture_records(_FIXTURE)
    replayed = replay.replay_records(records)
    pre = [
        r
        for r in replayed
        if r["terminal_reason"] == replay.TERMINAL_STOP_HIT and not r["activated"]
    ]
    assert len(pre) == 1
    # And zero replay-vs-payload discrepancies for the internally-consistent fixture.
    assert not any(r["extrema_discrepancy"] for r in replayed)

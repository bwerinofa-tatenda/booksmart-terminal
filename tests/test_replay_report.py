"""Tests for signal_lab.tier_1_measure.replay_harness.report."""

from __future__ import annotations

from signal_lab.tier_1_measure.replay_harness.report import (
    CSV_COLUMNS,
    _binomial_ci,
    compare,
    read_csv,
    write_csv,
)


_BASELINE_ROWS = [
    {
        "id": "1",
        "instrument": "GCM6",
        "killzone": "LON1",
        "original_outcome": "EMITTED",
        "replay_outcome": "EMITTED",
        "original_failed_gate": "",
        "replay_failed_gate": "",
        "replay_signal_type": "LONG",
        "replay_confidence": "HIGH",
        "replay_latency_ms": "5",
    },
    {
        "id": "2",
        "instrument": "GCM6",
        "killzone": "NY2",
        "original_outcome": "NO_SIGNAL",
        "replay_outcome": "NO_SIGNAL",
        "original_failed_gate": "GATE_3",
        "replay_failed_gate": "GATE_3",
        "replay_signal_type": "NO_SIGNAL",
        "replay_confidence": "LOW",
        "replay_latency_ms": "3",
    },
    {
        "id": "3",
        "instrument": "GCM6",
        "killzone": "NY3",
        "original_outcome": "NO_SIGNAL",
        "replay_outcome": "NO_SIGNAL",
        "original_failed_gate": "GATE_4b",
        "replay_failed_gate": "GATE_4b",
        "replay_signal_type": "NO_SIGNAL",
        "replay_confidence": "LOW",
        "replay_latency_ms": "4",
    },
]

_CANDIDATE_ROWS = [
    {
        "id": "1",
        "instrument": "GCM6",
        "killzone": "LON1",
        "original_outcome": "EMITTED",
        "replay_outcome": "NO_SIGNAL",
        "original_failed_gate": "",
        "replay_failed_gate": "GATE_6",
        "replay_signal_type": "NO_SIGNAL",
        "replay_confidence": "LOW",
        "replay_latency_ms": "6",
    },
    {
        "id": "2",
        "instrument": "GCM6",
        "killzone": "NY2",
        "original_outcome": "NO_SIGNAL",
        "replay_outcome": "EMITTED",
        "original_failed_gate": "GATE_3",
        "replay_failed_gate": "",
        "replay_signal_type": "LONG",
        "replay_confidence": "MEDIUM",
        "replay_latency_ms": "8",
    },
    {
        "id": "3",
        "instrument": "GCM6",
        "killzone": "NY3",
        "original_outcome": "NO_SIGNAL",
        "replay_outcome": "NO_SIGNAL",
        "original_failed_gate": "GATE_4b",
        "replay_failed_gate": "GATE_4b",
        "replay_signal_type": "NO_SIGNAL",
        "replay_confidence": "LOW",
        "replay_latency_ms": "3",
    },
]


class TestWriteAndReadCsv:
    def test_round_trip(self, tmp_path):
        path = tmp_path / "out.csv"
        write_csv(_BASELINE_ROWS, path)
        loaded = read_csv(path)
        assert len(loaded) == 3
        assert loaded[0]["id"] == "1"
        assert loaded[0]["original_outcome"] == "EMITTED"

    def test_columns_match(self, tmp_path):
        path = tmp_path / "out.csv"
        write_csv(_BASELINE_ROWS, path)
        loaded = read_csv(path)
        assert list(loaded[0].keys()) == CSV_COLUMNS

    def test_creates_parent_dirs(self, tmp_path):
        path = tmp_path / "nested" / "deep" / "out.csv"
        write_csv(_BASELINE_ROWS, path)
        assert path.exists()


class TestBinomialCi:
    def test_zero_trials(self):
        lo, hi = _binomial_ci(0, 0)
        assert lo == 0.0
        assert hi == 0.0

    def test_all_successes(self):
        lo, hi = _binomial_ci(10, 10)
        assert lo > 0.5
        assert hi <= 1.0

    def test_half(self):
        lo, hi = _binomial_ci(50, 100)
        assert 0.3 < lo < 0.5
        assert 0.5 < hi < 0.7


class TestCompare:
    def test_report_contains_sections(self, tmp_path):
        b_path = tmp_path / "baseline.csv"
        c_path = tmp_path / "candidate.csv"
        write_csv(_BASELINE_ROWS, b_path)
        write_csv(_CANDIDATE_ROWS, c_path)

        md = compare(b_path, c_path)

        assert "# Replay Comparison Report" in md
        assert "## Emission Rate" in md
        assert "## Gate Histogram" in md
        assert "## Crossovers" in md

    def test_report_shows_crossovers(self, tmp_path):
        b_path = tmp_path / "baseline.csv"
        c_path = tmp_path / "candidate.csv"
        write_csv(_BASELINE_ROWS, b_path)
        write_csv(_CANDIDATE_ROWS, c_path)

        md = compare(b_path, c_path)

        # id=1 went EMITTED -> NO_SIGNAL, id=2 went NO_SIGNAL -> EMITTED
        assert "id=1" in md
        assert "id=2" in md
        assert "id=3" not in md.split("## Crossovers")[1]

    def test_report_shows_gate_histogram(self, tmp_path):
        b_path = tmp_path / "baseline.csv"
        c_path = tmp_path / "candidate.csv"
        write_csv(_BASELINE_ROWS, b_path)
        write_csv(_CANDIDATE_ROWS, c_path)

        md = compare(b_path, c_path)

        assert "GATE_3" in md
        assert "GATE_4b" in md
        assert "GATE_6" in md

    def test_report_shows_ci(self, tmp_path):
        b_path = tmp_path / "baseline.csv"
        c_path = tmp_path / "candidate.csv"
        write_csv(_BASELINE_ROWS, b_path)
        write_csv(_CANDIDATE_ROWS, c_path)

        md = compare(b_path, c_path)

        assert "95% CI" in md

    def test_no_crossovers_message(self, tmp_path):
        b_path = tmp_path / "baseline.csv"
        c_path = tmp_path / "candidate.csv"
        write_csv(_BASELINE_ROWS, b_path)
        write_csv(_BASELINE_ROWS, c_path)  # same data

        md = compare(b_path, c_path)

        assert "No crossovers" in md

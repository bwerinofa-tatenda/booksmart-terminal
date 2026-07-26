"""Tests for signal_lab.tier_1_measure.replay_harness.runner."""

from __future__ import annotations

from booksmart.ai.prompt_builder import PromptBuilder
from signal_lab.tier_1_measure.replay_harness.runner import (
    StubReplayProvider,
    _parse_replay_response,
    replay_one,
)


class TestParseReplayResponse:
    def test_no_signal_with_gate(self):
        text = (
            "SIGNAL TYPE: NO SIGNAL\n"
            "CONFIDENCE: LOW\n"
            "NO SIGNAL: GATE_3 — insufficient confirming frameworks\n"
        )
        result = _parse_replay_response(text)
        assert result["replay_outcome"] == "NO_SIGNAL"
        assert result["replay_signal_type"] == "NO_SIGNAL"
        assert result["replay_failed_gate"] == "GATE_3"

    def test_emitted_long(self):
        text = (
            "SIGNAL TYPE: LONG\n"
            "CONFIDENCE: HIGH\n"
            "ENTRY: 3350.00\n"
        )
        result = _parse_replay_response(text)
        assert result["replay_outcome"] == "EMITTED"
        assert result["replay_signal_type"] == "LONG"
        assert result["replay_confidence"] == "HIGH"
        assert result["replay_failed_gate"] is None

    def test_emitted_short(self):
        text = "SIGNAL TYPE: SHORT\nCONFIDENCE: MEDIUM\n"
        result = _parse_replay_response(text)
        assert result["replay_outcome"] == "EMITTED"
        assert result["replay_signal_type"] == "SHORT"

    def test_multi_gate(self):
        text = "NO SIGNAL: GATE_3 + GATE_4b — compound failure\nSIGNAL TYPE: NO SIGNAL\n"
        result = _parse_replay_response(text)
        assert result["replay_failed_gate"] == "GATE_3+GATE_4b"

    def test_no_structured_gate_returns_none(self):
        text = "SIGNAL TYPE: NO SIGNAL\nCONFIDENCE: LOW\nNo trade today.\n"
        result = _parse_replay_response(text)
        assert result["replay_outcome"] == "NO_SIGNAL"
        assert result["replay_failed_gate"] is None

    def test_defaults_on_empty_text(self):
        result = _parse_replay_response("")
        assert result["replay_outcome"] == "NO_SIGNAL"
        assert result["replay_signal_type"] == "NO_SIGNAL"
        assert result["replay_confidence"] == "LOW"


class TestStubReplayProvider:
    def test_default_response_is_no_signal(self):
        stub = StubReplayProvider()
        text = stub.generate("system", "user")
        assert "NO SIGNAL" in text

    def test_custom_responses(self):
        stub = StubReplayProvider(responses=[
            "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n",
            "SIGNAL TYPE: NO SIGNAL\nCONFIDENCE: LOW\n",
        ])
        assert "LONG" in stub.generate("s", "u")
        assert "NO SIGNAL" in stub.generate("s", "u")
        # Third call falls back to default
        assert "NO SIGNAL" in stub.generate("s", "u")


class TestReplayOne:
    def test_stub_replay_produces_result(self):
        attempt = {
            "id": 1,
            "instrument": "GCM6",
            "killzone": "LON1",
            "outcome": "EMITTED",
            "failed_gate": None,
            "context": {"svi": {"regime": "ABSORBING"}, "macro_brief": "bullish"},
        }
        pb = PromptBuilder()
        stub = StubReplayProvider()

        result = replay_one(attempt, pb, stub)

        assert result["id"] == 1
        assert result["original_outcome"] == "EMITTED"
        assert result["replay_outcome"] == "NO_SIGNAL"
        assert result["replay_failed_gate"] == "GATE_3"
        assert "replay_latency_ms" in result

    def test_replay_with_custom_response(self):
        attempt = {
            "id": 2,
            "instrument": "GCM6",
            "killzone": "NY2",
            "outcome": "NO_SIGNAL",
            "failed_gate": "GATE_4b",
            "context": {"svi": {"regime": "TRENDING_LONG"}, "macro_brief": "bearish"},
        }
        pb = PromptBuilder()
        stub = StubReplayProvider(responses=[
            "SIGNAL TYPE: LONG\nCONFIDENCE: MEDIUM\n"
        ])

        result = replay_one(attempt, pb, stub)

        assert result["original_outcome"] == "NO_SIGNAL"
        assert result["original_failed_gate"] == "GATE_4b"
        assert result["replay_outcome"] == "EMITTED"
        assert result["replay_signal_type"] == "LONG"

    def test_replay_with_missing_context(self):
        attempt = {
            "id": 3,
            "instrument": "GCM6",
            "killzone": None,
            "outcome": "VETOED",
            "failed_gate": None,
            "context": None,
        }
        pb = PromptBuilder()
        stub = StubReplayProvider()

        result = replay_one(attempt, pb, stub)
        assert result["replay_outcome"] == "NO_SIGNAL"

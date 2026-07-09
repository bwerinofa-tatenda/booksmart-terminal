"""Direct unit tests for ``AIOrchestrator._parse_signal_response`` trade-plan
extraction (Phase B): entry/stop/targets parsing off the visible signal body.

These call the parser directly on a minimally-constructed orchestrator (stubbed
context engine / prompt builder / single scripted provider) so no AI round-trip
or SQLite is needed. The construction pattern mirrors
``tests/ai/test_orchestrator_attempts.py``.
"""

from __future__ import annotations

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


class _StubPromptBuilder:
    def build_signal_prompt(self, context, macro_brief="", uoa_context="", bias_status=None):
        del context, macro_brief, uoa_context, bias_status
        return "system", "user"


class _StubProvider:
    name = "deepseek"

    def is_available(self) -> bool:
        return True

    async def generate(self, *a, **k) -> AIResponse:  # pragma: no cover — unused here
        return AIResponse(text="", provider=self.name, model="m", total_tokens=0, latency_ms=0.0)


def _make_orchestrator() -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _StubProvider())
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
    )


def _parse(text: str) -> dict:
    return _make_orchestrator()._parse_signal_response(text, {})


# ---------------------------------------------------------------------------
# Entry / stop


def test_entry_range_midpoint():
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n"
        "Entry Zone: 4450.00 - 4451.00\n"
    )
    assert sig["entry_price"] == 4450.50


def test_entry_single_value():
    sig = _parse("SIGNAL TYPE: SHORT\nCONFIDENCE: MEDIUM\nEntry Zone: 4460.30\n")
    assert sig["entry_price"] == 4460.30


def test_stop_loss_parsed_ignoring_reason():
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n"
        "Entry Zone: 4450.00 - 4451.00\n"
        "Stop Loss: 4447.20 (below the COB bid block / prior-day VAL)\n"
    )
    assert sig["stop_loss"] == 4447.20


# ---------------------------------------------------------------------------
# Targets


def test_three_targets_in_order():
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n"
        "Entry Zone: 4450.00\n"
        "Targets:\n"
        "  T1: 4453.00 (tier:A, heatmap target)\n"
        "  T2: 4456.50 (tier:B, VP HVN)\n"
        "  T3: 4460.00 (tier:C, options call wall)\n"
    )
    labels = [t["label"] for t in sig["targets"]]
    prices = [t["price"] for t in sig["targets"]]
    assert labels == ["T1", "T2", "T3"]
    assert prices == [4453.00, 4456.50, 4460.00]
    assert all(t["hit"] is False for t in sig["targets"])


def test_five_targets_uncapped():
    body = "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\nEntry Zone: 4450.00\nTargets:\n"
    for n in range(1, 6):
        body += f"  T{n}: {4452.0 + n:.2f} (tier:B, heatmap)\n"
    sig = _parse(body)
    assert [t["label"] for t in sig["targets"]] == ["T1", "T2", "T3", "T4", "T5"]
    assert len(sig["targets"]) == 5


def test_tier_extracted_from_annotation():
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\nEntry Zone: 4450.00\n"
        "Targets:\n  T1: 4452.30 (tier:A, heatmap target 4452.30)\n"
    )
    t1 = sig["targets"][0]
    assert t1["tier"] == "A"
    assert t1["source"] == "tier:A, heatmap target 4452.30"


def test_source_annotation_preserved_when_no_tier():
    sig = _parse(
        "SIGNAL TYPE: SHORT\nCONFIDENCE: MEDIUM\nEntry Zone: 4460.00\n"
        "Targets:\n  T1: 4456.00 (VP POC)\n"
    )
    t1 = sig["targets"][0]
    assert t1["tier"] is None
    assert t1["source"] == "VP POC"


def test_dollar_and_comma_prices_parsed():
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n"
        "Entry Zone: $4,452.30 - $4,453.10\n"
        "Stop Loss: $4,449.00 (structure)\n"
        "Targets:\n  T1: $4,460.00 (tier:A, block)\n"
    )
    assert sig["entry_price"] == 4452.70
    assert sig["stop_loss"] == 4449.00
    assert sig["targets"][0]["price"] == 4460.00


def test_prose_t1_does_not_create_target():
    # "T1" mid-sentence (not line-anchored) must NOT be parsed as a target.
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\nEntry Zone: 4450.00\n"
        "The runner past T1 should trail under the prior swing.\n"
        "Targets:\n  T1: 4453.00 (tier:A, heatmap)\n"
    )
    assert len(sig["targets"]) == 1
    assert sig["targets"][0]["price"] == 4453.00


def test_wrapped_prose_line_starting_with_target_token_does_not_leak_phantom():
    # A bracketed PERSISTENCE EVIDENCE quote that wraps onto a continuation line
    # *beginning* with "T1:" sits BEFORE the Targets: header, so target parsing
    # (scoped to the post-header region) must ignore it — only the real ladder
    # entry survives.
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n"
        "PERSISTENCE EVIDENCE: [the move from\n"
        "T1: 4450 onward is corroborated across windows]\n"
        "Entry Zone: 4452.00 - 4453.00\n"
        "Targets:\n  T1: 4455.00 (tier:A, block)\n"
    )
    assert [t["label"] for t in sig["targets"]] == ["T1"]
    assert sig["targets"][0]["price"] == 4455.00


def test_wrapped_prose_decoy_entry_does_not_hijack_real_entry():
    # A RED-TEAM SUMMARY quote that wraps to a line beginning "Entry Zone: <decoy>"
    # sits above the canonical entry (which is the line just before Targets:).
    # Entry parsing takes the LAST pre-header match -> the real 4460-4461 zone,
    # never the 4400 decoy.
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n"
        "RED-TEAM SUMMARY: [the bear case is that\n"
        "Entry Zone: 4400 is a decoy and price reverses]\n"
        "Entry Zone: 4460.00 - 4461.00\n"
        "Stop Loss: 4457.00 (below VAL)\n"
        "Targets:\n  T1: 4465.00 (tier:A, block)\n"
    )
    assert sig["entry_price"] == 4460.50
    assert sig["stop_loss"] == 4457.00


def test_tier_substring_inside_word_not_treated_as_tier():
    # "frontier" contains the substring "tier" but must not yield tier 'A'; the
    # source annotation is preserved verbatim and tier stays None.
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\nEntry Zone: 4450.00\n"
        "Targets:\n  T1: 4455.00 (frontier above prior VAH)\n"
    )
    t1 = sig["targets"][0]
    assert t1["tier"] is None
    assert t1["source"] == "frontier above prior VAH"


# ---------------------------------------------------------------------------
# Defensive paths


def test_no_signal_leaves_entry_and_targets_empty():
    sig = _parse(
        "SIGNAL TYPE: NO SIGNAL\n"
        "NO SIGNAL: GATE_6 — no source in the proposed direction.\n"
        "Entry Zone: 4450.00 - 4451.00\n"  # must be ignored on NO_SIGNAL
        "Targets:\n  T1: 4453.00 (tier:A)\n"
    )
    assert sig["signal_type"] == "NO_SIGNAL"
    assert sig["entry_price"] is None
    assert sig["stop_loss"] is None
    assert sig["targets"] == []


def test_malformed_target_line_skipped_without_raising():
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\nEntry Zone: 4450.00\n"
        "Targets:\n"
        "  T1: 4453.00 (tier:A, heatmap)\n"
        "  T2: not-a-number (tier:B)\n"  # malformed price -> skipped
        "  T3: 4460.00 (tier:C, wall)\n"
    )
    labels = [t["label"] for t in sig["targets"]]
    assert labels == ["T1", "T3"]


def test_unparseable_entry_still_parses_targets():
    # Entry line absent / malformed, but targets must still extract.
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n"
        "Entry Zone: see notes\n"  # no numeric -> entry stays None
        "Targets:\n  T1: 4453.00 (tier:A, heatmap)\n"
    )
    assert sig["entry_price"] is None
    assert len(sig["targets"]) == 1
    assert sig["targets"][0]["price"] == 4453.00

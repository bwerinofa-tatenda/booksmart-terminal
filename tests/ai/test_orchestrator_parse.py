"""Direct unit tests for ``AIOrchestrator._parse_signal_response`` entry
extraction: the ONE trade-plan field still read off the visible signal body.

``stop_loss`` and ``targets`` are no longer parsed at all (Phase 3 / D3) — the
``Stop Loss:`` / ``T<n>:`` regexes are retired and mechanical geometry writes
both. Their tests live in ``tests/ai/test_mechanical_geometry.py`` and
``tests/signals/test_geometry_trade_plan.py``.

These call the parser directly on a minimally-constructed orchestrator (stubbed
context engine / prompt builder / single scripted provider) so no AI round-trip
or SQLite is needed. The context carries value edges either side of the live
price so a directional body still produces a plan and stays LONG/SHORT — without
them every directional signal would (correctly) be declined, and these tests
would be measuring the decline rather than the entry parse.
"""

from __future__ import annotations

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.signals.construction import locked_construction_params

GC = locked_construction_params("GC")
assert GC is not None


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


def _ctx(around: float) -> dict:
    """Structural levels 3 ticks either side of ``around`` (inside the LOW cap)."""
    return {
        "instrument": "GCZ6:COMEX",
        "delta": {"last_price": around},
        "volume_profile": {
            "value_area_high": around + 3 * GC.tick,
            "value_area_low": around - 3 * GC.tick,
        },
    }


def _parse(text: str, around: float = 4450.0) -> dict:
    return _make_orchestrator()._parse_signal_response(text, _ctx(around))


# ---------------------------------------------------------------------------
# Entry


def test_entry_range_midpoint():
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n"
        "Entry Zone: 4450.00 - 4451.00\n"
    )
    assert sig["entry_price"] == 4450.50


def test_entry_single_value():
    sig = _parse("SIGNAL TYPE: SHORT\nCONFIDENCE: MEDIUM\nEntry Zone: 4460.30\n", 4460.30)
    assert sig["entry_price"] == 4460.30


def test_dollar_and_comma_prices_parsed():
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n"
        "Entry Zone: $4,452.30 - $4,453.10\n",
        4452.70,
    )
    assert sig["entry_price"] == 4452.70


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
        "Targets:\n  T1: 4465.00 (tier:A, block)\n",
        4460.50,
    )
    assert sig["entry_price"] == 4460.50


def test_an_entry_after_the_targets_header_is_not_read():
    """The entry region ends at the ``Targets:`` header.

    4400 is the only ``Entry Zone`` line in the body but it sits AFTER the
    header, so nothing parses and the entry falls back to the live price.
    """
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n"
        "Targets:\n"
        "Entry Zone: 4400.00\n",
        4450.0,
    )
    assert sig["entry_price"] == 4450.0


def test_unparseable_entry_falls_back_to_the_live_price():
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n"
        "Entry Zone: see notes\n",  # no numeric -> no parse
        4450.0,
    )
    assert sig["entry_price"] == 4450.0


# ---------------------------------------------------------------------------
# The retired fields


def test_stop_and_targets_do_not_come_from_the_body():
    """The prose names a stop and three targets; none of them is used."""
    sig = _parse(
        "SIGNAL TYPE: LONG\nCONFIDENCE: HIGH\n"
        "Entry Zone: 4450.00\n"
        "Stop Loss: 4447.20 (below the COB bid block / prior-day VAL)\n"
        "Targets:\n"
        "  T1: 4453.00 (tier:A, heatmap target)\n"
        "  T2: 4456.50 (tier:B, VP HVN)\n"
        "  T3: 4460.00 (tier:C, options call wall)\n"
    )
    assert sig["signal_type"] == "LONG"
    assert sig["stop_loss"] == 4449.50  # VAL 4449.70 minus the 2-tick buffer
    assert [t["price"] for t in sig["targets"]] != [4453.00, 4456.50, 4460.00]
    assert all(t["tier"] is None for t in sig["targets"])


def test_a_body_with_no_plan_lines_at_all_still_gets_geometry():
    sig = _parse("SIGNAL TYPE: SHORT\nCONFIDENCE: HIGH\n", 4450.0)
    assert sig["signal_type"] == "SHORT"
    assert sig["stop_loss"] == 4450.50  # VAH 4450.30 plus the 2-tick buffer
    assert len(sig["targets"]) == 3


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

"""Phase 4b / D2 — the mech directive PRODUCES the signal candidate.

Until this phase the micro LLM was the only source of a candidate and the
mechanical layer merely gated it. ``_build_mech_candidate`` inverts that: the
directive already parsed onto ``parsed_brief`` becomes the candidate, and the
micro call is skipped entirely.

The load-bearing test here is ``test_a_candidate_is_produced_with_the_llm_chain
_dead`` — the sprint plan's Phase 4 verify, and the first point at which the
sprint's goal is demonstrably met. It records every call through
``_generate_text_with_fallback`` — the single funnel every LLM call on this path
goes through — and asserts the list is EMPTY while a complete directional
candidate still comes out. That is the same falsifiable shape Phase 7 uses on the
M5 baseline: if an LLM call survived, the run fails loudly instead of quietly
producing a candidate by the old route.

Amended at Phase 6: the veto used to be switched off in this harness to isolate
the producer. It is now left at its production default, because Phase 6 retired
it under the mechanical producer (Decision F) — so the zero-call claim holds with
nothing switched off for it.
"""

from __future__ import annotations

import asyncio

import pytest

from booksmart.ai.orchestrator import AIOrchestrator, BriefGenerationResult
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.signals.bias_tracker import parse_brief_directive
from booksmart.signals.construction import locked_construction_params

GC = locked_construction_params("GC")
assert GC is not None

_INV = "PRICE_CLOSE:BELOW@1990"


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


class _StubPromptBuilder:
    def build_signal_prompt(self, context, **kwargs):
        del context, kwargs
        return "system", "user"


class _StubProvider:
    name = "deepseek"

    def is_available(self) -> bool:
        return True

    async def generate(self, *a, **k) -> AIResponse:
        return AIResponse(
            text="", provider=self.name, model="m", total_tokens=0, latency_ms=0.0
        )


def _orchestrator(*, mech_candidate_enabled: bool = True) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _StubProvider())
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        # The veto is left at its production default (True) DELIBERATELY. Phase 6
        # retired it under the mechanical producer, so the no-LLM claim below is
        # now unconditional rather than an artefact of the harness.
        signal_veto_enabled=True,
        mech_candidate_enabled=mech_candidate_enabled,
    )


def _llm_call_recorder(o: AIOrchestrator, monkeypatch, *, reply: str = "") -> list[str]:
    """Record every LLM call by ``generation_type``, without raising.

    Raising is the wrong instrument here: ``generate_signal`` catches broadly,
    so a poisoned call is swallowed and returns None — indistinguishable from a
    decline. Counting the calls measures what is actually being asserted.

    ``reply`` is what the stubbed chain answers with. The default empty string
    parses to NO_SIGNAL, which is fine when the assertion is about the Signal
    call alone — but a NO_SIGNAL never reaches the veto, so a test that asserts
    anything ABOUT the veto must hand back a directional reply.

    It returns a ``BriefGenerationResult`` — the real return type — not an
    ``AIResponse``. The difference is not cosmetic: the caller reads ``.content``,
    so the wrong type raises into ``generate_signal``'s broad ``except``, the
    cycle silently returns None, and a call-count assertion still passes over the
    top of a crash. That is what this stub did before Phase 6.
    """
    seen: list[str] = []

    async def _recording(*a, generation_type="?", **k):
        seen.append(generation_type)
        return BriefGenerationResult(content=reply, provider="deepseek", model="m")

    monkeypatch.setattr(o, "_generate_text_with_fallback", _recording)
    return seen


def _brief(*, bias="LONG", conviction="STRONG", regime="CONTINUATION"):
    parsed = parse_brief_directive(
        "<brief_directive>\n"
        f"regime: {regime}\n"
        f"bias: {bias}\n"
        f"conviction: {conviction}\n"
        "primary_p: 0.62\n"
        "dimensions_aligned: 3\n"
        f"invalidation: {_INV}\n"
        "squeeze_watch: NONE\n"
        "</brief_directive>"
    )
    assert parsed is not None and parsed.malformed is False
    return parsed


def _ctx(last_price: float = 2000.0, *, levels: bool = True) -> dict:
    """A signal context shaped like the live one: price NESTED under delta."""
    ctx: dict = {"instrument": "GCZ6:COMEX", "delta": {"last_price": last_price}}
    if levels:
        ctx["volume_profile"] = {
            "value_area_high": last_price + 3 * GC.tick,
            "value_area_low": last_price - 3 * GC.tick,
        }
    return ctx


# ── The sprint's goal check ──────────────────────────────────────────────────


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


def test_a_candidate_is_produced_with_the_llm_chain_dead(_init_bd, monkeypatch):
    """Phase 4 verify: ZERO LLM calls on the path, and a candidate still lands.

    ``_generate_text_with_fallback`` is the single funnel every LLM call on this
    path goes through, so an empty call list is the whole claim. A complete
    directional candidate coming out the other side is the demonstrable form of
    the sprint's goal.

    Unconditional as of Phase 6: nothing is switched off for it. The veto — the
    one other LLM call on this path — is at its production default and retired
    by Decision F under the mechanical producer.
    """
    o = _orchestrator(mech_candidate_enabled=True)
    calls = _llm_call_recorder(o, monkeypatch)

    parsed = _brief(bias="LONG", conviction="STRONG")
    signal = asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
        )
    )

    assert calls == []
    assert signal is not None
    assert signal["signal_type"] == "LONG"
    assert signal["confidence"] == "HIGH"
    # A tradeable plan, not just a direction.
    assert signal["entry_price"] == 2000.0
    assert signal["stop_loss"] is not None
    assert signal["targets"]


def test_the_switch_off_leaves_the_micro_as_the_producer(_init_bd, monkeypatch):
    """Inverse of the above — otherwise "no Signal call" could be passing vacuously."""
    o = _orchestrator(mech_candidate_enabled=False)
    calls = _llm_call_recorder(o, monkeypatch)

    parsed = _brief()
    asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
        )
    )

    assert calls == ["Signal"]


# ── Conviction → tier ────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("conviction", "tier"),
    [("STRONG", "HIGH"), ("MODERATE", "MEDIUM"), ("WEAK", "LOW")],
)
def test_conviction_maps_to_the_confidence_tier(conviction, tier):
    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(conviction=conviction), _ctx())
    assert signal["signal_type"] == "LONG"
    assert signal["confidence"] == tier


def test_a_weak_candidate_is_a_deliberate_low_not_a_missing_field():
    """``confidence_explicit`` gates LOW broadcast; the directive always states one.

    The LLM parser defaults an ABSENT confidence line to LOW and records
    ``confidence_explicit=False`` so that omission is not silently suppressed.
    A mechanical WEAK is the opposite case — stated, deliberate — and must be
    marked as such or the gate cannot tell the two apart.
    """
    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(conviction="WEAK"), _ctx())
    assert signal["confidence"] == "LOW"
    assert signal["confidence_explicit"] is True


# ── Declines, each with its own gate ─────────────────────────────────────────


def test_a_wait_conviction_is_no_signal():
    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(conviction="WAIT"), _ctx())
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "MECH_WAIT"


def test_a_neutral_bias_is_no_signal():
    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(bias="NEUTRAL", regime="BALANCE"), _ctx())
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "MECH_WAIT"


def test_a_malformed_directive_is_not_reported_as_a_quiet_market():
    """A broken synthesizer must NOT land in the same bucket as "no setup".

    Folding the two together is how a silent production failure reads as an
    honestly quiet market in the attempt stats — the exact misreading that let
    881 idle slots look like a 100% crash rate, in reverse.
    """
    o = _orchestrator()
    malformed = parse_brief_directive("no directive block here at all")
    signal = o._build_mech_candidate(malformed, _ctx())
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "MECH_NO_DIRECTIVE"


def test_a_missing_directive_is_not_reported_as_a_quiet_market():
    o = _orchestrator()
    signal = o._build_mech_candidate(None, _ctx())
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "MECH_NO_DIRECTIVE"


def test_no_placeable_stop_declines_and_clears_the_plan():
    """Same gate and same reasoning as the LLM path — never a NULL-stop signal."""
    o = _orchestrator()
    # No structural levels and no ATR provider ⇒ no stop candidate survives.
    signal = o._build_mech_candidate(_brief(), _ctx(levels=False))
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "NO_MECHANICAL_STOP"
    assert signal["stop_loss"] is None
    assert signal["targets"] == []


def test_the_candidate_matches_the_parser_dict_shape():
    """Downstream (clamp, emission decision, veto, persistence) must not be able
    to tell the two producers apart — same keys, or something silently reads None."""
    o = _orchestrator()
    # Compared DIRECTIONAL-to-directional: the geometry keys are only written on
    # a directional path, so pairing a LONG against a NO_SIGNAL would compare two
    # different shapes and "pass" by measuring the wrong thing.
    mech = o._build_mech_candidate(_brief(), _ctx())
    llm = o._parse_signal_response("SIGNAL TYPE: LONG\nCONFIDENCE: HIGH", _ctx())
    assert mech["signal_type"] == llm["signal_type"] == "LONG"
    assert set(mech) == set(llm)


# ── Phase 6 / Decision F — the veto is retired under the mechanical producer ──


def test_the_veto_does_not_audit_a_mechanical_candidate(_init_bd, monkeypatch):
    """The veto steelmans a NARRATIVE; the mechanical candidate has none.

    Asserted on a DIRECTIONAL signal, because ``sig_type in ("LONG","SHORT")``
    is the veto's other precondition — assert this on a NO_SIGNAL and it passes
    without the retirement existing at all.
    """
    o = _orchestrator(mech_candidate_enabled=True)
    calls = _llm_call_recorder(o, monkeypatch)

    parsed = _brief(bias="LONG", conviction="STRONG")
    signal = asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
        )
    )

    assert signal["signal_type"] == "LONG", "not a directional signal — vacuous"
    assert "Veto" not in calls
    assert o._veto_active is False


def test_the_veto_still_audits_an_llm_candidate(_init_bd, monkeypatch):
    """Inverse. Retirement is scoped to the mechanical producer, not global.

    Without this the test above would also pass if the veto were simply broken,
    or if ``signal_veto_enabled`` had quietly stopped being honoured.
    """
    o = _orchestrator(mech_candidate_enabled=False)
    calls = _llm_call_recorder(
        o, monkeypatch, reply="SIGNAL TYPE: LONG\nCONFIDENCE: HIGH"
    )

    parsed = _brief(bias="LONG", conviction="STRONG")
    asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
        )
    )

    assert calls == ["Signal", "Veto"]
    assert o._veto_active is True


def test_the_retired_veto_releases_its_slot_reserve():
    """The budget reserve follows the gate, or it starves a chain for nothing.

    ``_veto_reserve_seconds`` holds a quarter of the slot back so the veto chain
    can still run. Held under the mechanical producer it would shorten a slot for
    a call that is never made — the same reasoning the ``signal_veto_enabled``
    branch already carries.
    """
    llm = _orchestrator(mech_candidate_enabled=False)
    mech = _orchestrator(mech_candidate_enabled=True)
    llm._llm_slot_budget_seconds = mech._llm_slot_budget_seconds = 480.0

    assert llm._veto_reserve_seconds() > 0.0
    assert mech._veto_reserve_seconds() == 0.0

"""The narrative branch of the mech override (mech-calendar plan step 11).

Every failure of the model, the validator or the clock returns the mech result
unchanged. An accepted narrative replaces the digest only, keeps the directive
block verbatim after it, and names the real model as the provider.
"""

from __future__ import annotations

import asyncio
import json
from dataclasses import asdict
from pathlib import Path

import pytest
from pydantic import ValidationError

import booksmart.ai.orchestrator as orchestrator_module
from ai.test_mech_directive import GRID, synth
from booksmart.ai.orchestrator import AIOrchestrator, directive_producer
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.config import AIConfig
from booksmart.core.event_bus import EventBus
from booksmart.signals.bias_tracker import parse_brief_directive

pytestmark = pytest.mark.small

_GOLDEN = json.loads(
    (Path(__file__).resolve().parent.parent / "fixtures" / "mech_directive_golden_df7beb31.json")
    .read_text(encoding="utf-8")
)
_CASE = "with_calendar"
_PROSE = (
    "Buyers hold the initiative above value while the front expiry still carries "
    "most of the open gamma."
)


def _directive():
    inputs, carry = next((i, c) for name, i, c in GRID if name == _CASE)
    return synth(inputs, carry)


def _reply(directive, prose=_PROSE):
    return json.dumps({"regime": directive.regime, "lean": directive.bias.lower(), "prose": prose})


class _ScriptedProvider:
    def __init__(self, *, reply="", error=None, gate=None):
        self.reply, self.error, self.gate = reply, error, gate
        self.calls: list[dict] = []

    def is_available(self) -> bool:
        return True

    async def generate(
        self, system_prompt, user_prompt, *, model="", temperature=0.7, max_tokens=4096, **kwargs
    ) -> AIResponse:
        self.calls.append(
            {"system": system_prompt, "user": user_prompt, "model": model, "max_tokens": max_tokens}
        )
        if self.gate is not None:
            await self.gate.wait()
        if self.error is not None:
            raise self.error
        return AIResponse(
            text=self.reply, provider="scripted", model=model, total_tokens=7, latency_ms=1.0
        )


class _Inert:
    """The override path skips all context and prompt work, so neither is consulted."""


def _orchestrator(provider, *, narrative_enabled):
    providers = ProviderManager(default="scripted")
    providers.register("scripted", provider)
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_Inert(),
        prompt_builder=_Inert(),
        event_bus=EventBus(),
        macro_provider="scripted",
        macro_model="scripted-model",
        micro_provider="scripted",
        micro_model="scripted-model",
        brief_provider="scripted",
        brief_model="scripted-model",
        signal_veto_enabled=False,
        brief_mode="mech",
        narrative_enabled=narrative_enabled,
    )


async def _brief(provider, *, narrative_enabled, directive):
    orch = _orchestrator(provider, narrative_enabled=narrative_enabled)
    result = await orch.generate_brief_result("GCZ6", mech_override=directive)
    assert result is not None, "the override path returned no brief at all"
    return result


async def _mech_baseline(directive):
    return await _brief(_ScriptedProvider(reply="unused"), narrative_enabled=False, directive=directive)


async def test_narrative_flag_off_leaves_the_directive_fields_untouched():
    directive = _directive()
    provider = _ScriptedProvider(reply=_reply(directive))

    result = await _brief(provider, narrative_enabled=False, directive=directive)

    fields = asdict(result.directive)
    del fields["digest_text"]
    assert fields == _GOLDEN[_CASE], (
        f"flag off, case {_CASE!r}: the delivered directive differs from the df7beb31 golden"
    )
    assert provider.calls == [], f"flag off, yet the provider saw {len(provider.calls)} call(s)"


async def test_narrative_flag_on_routes_through_the_provider():
    directive = _directive()
    provider = _ScriptedProvider(reply=_reply(directive))

    result = await _brief(provider, narrative_enabled=True, directive=directive)

    assert len(provider.calls) == 1, f"expected one narrative call, the provider saw {provider.calls}"
    assert result.content.startswith(_PROSE), (
        f"the accepted prose does not open the delivered brief; it opens {result.content[:80]!r}"
    )


async def test_narrative_cap_clears_the_largest_replay_completion():
    largest_replay_completion = 3944  # tasks/narrative-guidance-2026-09-23, rev 3 replay
    directive = _directive()
    provider = _ScriptedProvider(reply=_reply(directive))

    await _brief(provider, narrative_enabled=True, directive=directive)

    cap = provider.calls[0]["max_tokens"]
    assert cap > largest_replay_completion, (
        f"the narrative call is capped at {cap} tokens, at or under the "
        f"{largest_replay_completion} the replay's longest reply spent"
    )


async def test_provider_failure_falls_back_to_mech_output():
    directive = _directive()
    baseline = await _mech_baseline(directive)
    provider = _ScriptedProvider(error=RuntimeError("provider down"))

    result = await _brief(provider, narrative_enabled=True, directive=directive)

    assert (result.provider, result.content) == ("mech", baseline.content), (
        f"a failing provider must leave the mech brief unchanged; provider={result.provider!r}"
    )


async def test_rejected_prose_falls_back_to_mech_output():
    directive = _directive()
    baseline = await _mech_baseline(directive)
    provider = _ScriptedProvider(reply=_reply(directive, prose="Price sits 12 points over value."))

    result = await _brief(provider, narrative_enabled=True, directive=directive)

    assert (result.provider, result.content) == ("mech", baseline.content), (
        f"prose with a numeral was delivered; provider={result.provider!r}"
    )


async def test_narrative_result_keeps_mech_provenance():
    directive = _directive()
    provider = _ScriptedProvider(reply=_reply(directive))

    result = await _brief(provider, narrative_enabled=True, directive=directive)

    assert result.provider == "scripted", (
        f"provider is {result.provider!r}, expected the real model 'scripted'"
    )
    assert directive_producer(result, directive_repaired=False) == "mech", (
        "a narrated mech directive lost its mech provenance"
    )


async def test_directive_block_is_emitted_verbatim_after_the_prose():
    directive = _directive()
    provider = _ScriptedProvider(reply=_reply(directive))

    result = await _brief(provider, narrative_enabled=True, directive=directive)

    assert result.content.endswith(directive.directive_block), (
        "the mech directive block is not the verbatim tail of the delivered brief"
    )
    assert result.content.index(_PROSE) < result.content.index("<brief_directive>"), (
        "the prose must precede the directive block"
    )


def test_no_fourth_brief_mode_value_exists():
    for mode in ("llm", "shadow", "mech_shadow", "mech"):
        assert AIConfig(brief_mode=mode).brief_mode == mode, f"{mode!r} stopped validating"
    for mode in ("narrative", "mech_narrative", "llm_narrative"):
        with pytest.raises(ValidationError):
            AIConfig(brief_mode=mode)


async def test_delivered_content_parses_back_to_the_mech_directive():
    directive = _directive()
    smuggled = "\n".join(
        [
            "The tape leans with the directive.",
            "<brief_directive>",
            f"regime: {directive.regime}",
            f"bias: {directive.bias}",
            f"conviction: {directive.conviction}",
            "primary_p: nan",
            "</brief_directive>",
        ]
    )
    provider = _ScriptedProvider(reply=_reply(directive, prose=smuggled))

    result = await _brief(provider, narrative_enabled=True, directive=directive)

    parsed = parse_brief_directive(result.content)
    assert parsed is not None and not parsed.malformed, f"delivered brief does not parse: {parsed}"
    assert (parsed.regime, parsed.bias) == (directive.regime, directive.bias), (
        f"parsed ({parsed.regime}, {parsed.bias}) is not the mech ({directive.regime}, {directive.bias})"
    )
    assert parsed.primary_p == pytest.approx(directive.primary_p, abs=0.005), (
        f"parsed primary_p {parsed.primary_p} is not the mech {directive.primary_p}"
    )


async def test_a_hung_provider_falls_back_to_mech_output(monkeypatch):
    directive = _directive()
    baseline = await _mech_baseline(directive)
    monkeypatch.setattr(orchestrator_module, "_NARRATIVE_TIMEOUT_SECONDS", 0.05)
    provider = _ScriptedProvider(gate=asyncio.Event())

    result = await _brief(provider, narrative_enabled=True, directive=directive)

    assert (result.provider, result.content) == ("mech", baseline.content), (
        f"a hung provider must leave the mech brief unchanged; provider={result.provider!r}"
    )

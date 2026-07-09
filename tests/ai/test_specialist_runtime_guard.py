"""Phase 1 — SpecialistRuntime._invoke_one empty/degenerate guard.

A fake provider returns (a) empty ⇒ DEFER failure_class=empty, (b) a reasoning
loop ⇒ DEFER failure_class=loop, (c) good output ⇒ a well-formed finding. The
guard's response is NEVER another LLM call (the orchestrator fallback chain
already retries the primary PRIMARY_RETRIES times before reaching a fallback
model) — it returns a typed DEFER finding. We also assert the call never raises
and the typed DEFER carries the right bias/state/trajectory/confidence.

Specialists take the FULL fallback chain (max_attempts=None → 1 + PRIMARY_RETRIES
primary attempts, then configured fallback models), matching the brief and signal
paths — the fused panel is the sole bias source for both macro and micro.
"""

from __future__ import annotations

import asyncio
from types import SimpleNamespace

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.ai.specialists.contract import DEFER_STATE
from booksmart.ai.specialists.runtime import (
    _LOOP_CHAR_THRESHOLD,
    SpecialistRuntime,
)
from booksmart.core.event_bus import EventBus

_GOOD_SVI = """\
SPECIALIST: svi
=== READ ===
CURRENT_BIAS: LONG
STATE: TRENDING_LONG
TRAJECTORY: STRENGTHENING
CONFIDENCE: 0.72
ONE_LINE: Pressure built all session and price followed.
=== REPORT ===
Sustained buy pressure with rewarded delta; the trend strengthened into NY.
"""


class _CountingProvider:
    """Provider returning a queued list of responses; counts every call."""

    def __init__(self, name: str, *, responses: list[str | Exception]) -> None:
        self.name = name
        self.responses = list(responses)
        self.calls = 0

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        del system_prompt, user_prompt, kwargs
        self.calls += 1
        if not self.responses:
            raise RuntimeError(f"{self.name}: no more scripted responses")
        nxt = self.responses.pop(0)
        if isinstance(nxt, Exception):
            raise nxt
        return AIResponse(text=nxt, provider=self.name, model=model or f"{self.name}-x")


class _StubContext:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


class _StubPrompts:
    pass


def _ai_config() -> SimpleNamespace:
    return SimpleNamespace(
        specialist_provider="openrouter",
        specialist_model="deepseek/deepseek-v4-flash:free",
        specialist_fallback_models=("nvidia/nemotron-3-super-120b-a12b:free",),
        specialist_reasoning_effort="high",
        specialist_timeout_seconds=110,
    )


def _runtime(responses: list[str | Exception]) -> tuple[SpecialistRuntime, _CountingProvider]:
    provider = _CountingProvider("openrouter", responses=responses)
    pm = ProviderManager(default="openrouter")
    pm.register("openrouter", provider)
    orch = AIOrchestrator(
        provider_manager=pm,
        context_engine=_StubContext(),
        prompt_builder=_StubPrompts(),
        event_bus=EventBus(),
    )
    return SpecialistRuntime(orch, _ai_config()), provider


def test_good_output_yields_finding():
    rt, provider = _runtime([_GOOD_SVI])
    finding = asyncio.run(rt._invoke_one("svi", "sys", "usr"))
    assert not finding.degraded
    assert finding.failure_class is None
    assert finding.specialist_key == "svi"
    assert finding.bias == "LONG"
    assert finding.state == "TRENDING_LONG"
    assert finding.confidence == pytest.approx(0.72)
    # Exactly ONE provider call — no outer retry on success.
    assert provider.calls == 1


def test_empty_output_defers_with_failure_class_empty():
    rt, provider = _runtime([""])
    finding = asyncio.run(rt._invoke_one("svi", "sys", "usr"))
    assert finding.degraded
    assert finding.failure_class == "empty"
    assert finding.bias == "NEUTRAL"
    assert finding.state == DEFER_STATE["svi"]
    assert finding.trajectory == "STABLE"
    assert finding.confidence == 0.0
    # No outer retry: a single primary attempt (max_attempts=1).
    assert provider.calls == 1


def test_reasoning_loop_defers_with_failure_class_loop():
    # Near the cap, no contract marker ⇒ loop.
    loop_text = "blah " * (_LOOP_CHAR_THRESHOLD // 4)
    assert len(loop_text) >= _LOOP_CHAR_THRESHOLD
    assert "=== READ ===" not in loop_text
    rt, provider = _runtime([loop_text])
    finding = asyncio.run(rt._invoke_one("svi", "sys", "usr"))
    assert finding.degraded
    assert finding.failure_class == "loop"
    assert finding.state == DEFER_STATE["svi"]
    assert provider.calls == 1


def test_token_cap_truncation_defers_loop_even_with_short_text():
    """A response truncated at the COMPLETION-TOKEN cap (no marker) ⇒ DEFER(loop).

    This is the realistic loop signal: a 2,048-token reply at ~4 chars/token is
    ~8k chars — well under the old _MAX_TOKENS×6 char threshold that could never
    fire. The guard now keys off completion_tokens at/above the cap fraction, so a
    truncated reply with only a few hundred CHARS still defers as a loop.
    """
    from booksmart.ai.specialists.runtime import _MAX_TOKENS

    class _CapProvider:
        name = "openrouter"

        def is_available(self):
            return True

        async def generate(self, *a, model="", **k):
            # Short body, NO contract marker, but completion_tokens AT the cap.
            return AIResponse(
                text="looping reasoning with no contract marker " * 5,
                provider="openrouter", model=model or "x",
                completion_tokens=_MAX_TOKENS,
            )

    pm = ProviderManager(default="openrouter")
    pm.register("openrouter", _CapProvider())
    orch = AIOrchestrator(
        provider_manager=pm, context_engine=_StubContext(),
        prompt_builder=_StubPrompts(), event_bus=EventBus(),
    )
    rt = SpecialistRuntime(orch, _ai_config())
    finding = asyncio.run(rt._invoke_one("svi", "sys", "usr"))
    assert finding.degraded
    assert finding.failure_class == "loop"


def test_near_cap_truncation_with_contract_marker_is_not_a_loop():
    """A truncated reply that DID emit the contract marker is NOT a loop.

    Hitting the token cap alone is insufficient — only a truncated reply that never
    reached the ``=== READ ===`` marker is a degenerate loop. A well-formed (but
    long) reply that includes the marker parses normally.
    """
    from booksmart.ai.specialists.runtime import _MAX_TOKENS

    class _CapButGoodProvider:
        name = "openrouter"

        def is_available(self):
            return True

        async def generate(self, *a, model="", **k):
            return AIResponse(
                text=_GOOD_SVI, provider="openrouter", model=model or "x",
                completion_tokens=_MAX_TOKENS,
            )

    pm = ProviderManager(default="openrouter")
    pm.register("openrouter", _CapButGoodProvider())
    orch = AIOrchestrator(
        provider_manager=pm, context_engine=_StubContext(),
        prompt_builder=_StubPrompts(), event_bus=EventBus(),
    )
    rt = SpecialistRuntime(orch, _ai_config())
    finding = asyncio.run(rt._invoke_one("svi", "sys", "usr"))
    assert not finding.degraded
    assert finding.state == "TRENDING_LONG"


def test_degenerate_parse_defers_with_failure_class_parse():
    # Well-formed-looking header but STATE out of the svi enum ⇒ degenerate parse.
    bad = (
        "SPECIALIST: svi\n=== READ ===\nCURRENT_BIAS: LONG\n"
        "STATE: NONSENSE_STATE\nTRAJECTORY: STABLE\nCONFIDENCE: 0.5\n"
    )
    rt, provider = _runtime([bad])
    finding = asyncio.run(rt._invoke_one("svi", "sys", "usr"))
    assert finding.degraded
    assert finding.failure_class == "parse"
    assert provider.calls == 1


def test_attempt_chain_honors_max_attempts_cap():
    # The orchestrator helper honors max_attempts: passing max_attempts=1 yields a
    # chain with exactly one primary entry. Production _invoke_one no longer caps
    # (it takes the full fallback chain); this cap is now used only by the startup
    # probe (best-effort, single shot). This test pins the helper's behavior.
    rt, _ = _runtime([_GOOD_SVI])
    chain = rt._orchestrator._build_attempt_chain(
        "openrouter", "deepseek/deepseek-v4-flash:free", (), max_attempts=1
    )
    primary = [c for c in chain if c == ("openrouter", "deepseek/deepseek-v4-flash:free")]
    assert len(primary) == 1, f"expected 1 primary attempt, got chain {chain}"


def test_falls_back_to_nemotron_when_primary_model_fails():
    class _FallbackByModelProvider:
        name = "openrouter"

        def __init__(self):
            self.calls: list[str] = []

        def is_available(self):
            return True

        async def generate(self, system_prompt, user_prompt, *, model="", **kwargs):
            del system_prompt, user_prompt, kwargs
            self.calls.append(model)
            if model == "deepseek/deepseek-v4-flash:free":
                raise RuntimeError("primary unavailable")
            if model == "nvidia/nemotron-3-super-120b-a12b:free":
                return AIResponse(text=_GOOD_SVI, provider="openrouter", model=model)
            raise RuntimeError(f"unexpected model {model}")

    provider = _FallbackByModelProvider()
    pm = ProviderManager(default="openrouter")
    pm.register("openrouter", provider)
    orch = AIOrchestrator(
        provider_manager=pm,
        context_engine=_StubContext(),
        prompt_builder=_StubPrompts(),
        event_bus=EventBus(),
    )
    rt = SpecialistRuntime(orch, _ai_config())

    finding = asyncio.run(rt._invoke_one("svi", "sys", "usr"))

    assert not finding.degraded
    assert finding.state == "TRENDING_LONG"
    # Full fallback chain: the primary is tried (1 + PRIMARY_RETRIES) = 3 times
    # before the configured fallback model succeeds.
    assert provider.calls == [
        "deepseek/deepseek-v4-flash:free",
        "deepseek/deepseek-v4-flash:free",
        "deepseek/deepseek-v4-flash:free",
        "nvidia/nemotron-3-super-120b-a12b:free",
    ]


def test_timeout_defers_never_raises():
    # A provider that hangs forever ⇒ the wall-clock timeout fires ⇒ DEFER(timeout),
    # never raises. Use a tiny timeout so the test is fast.
    class _Hang:
        name = "openrouter"

        def is_available(self):
            return True

        async def generate(self, *a, **k):
            await asyncio.sleep(3600)

    pm = ProviderManager(default="openrouter")
    pm.register("openrouter", _Hang())
    orch = AIOrchestrator(
        provider_manager=pm,
        context_engine=_StubContext(),
        prompt_builder=_StubPrompts(),
        event_bus=EventBus(),
    )
    cfg = _ai_config()
    cfg.specialist_timeout_seconds = 0.05
    rt = SpecialistRuntime(orch, cfg)
    finding = asyncio.run(rt._invoke_one("svi", "sys", "usr"))
    assert finding.degraded
    assert finding.failure_class == "timeout"
    assert finding.state == DEFER_STATE["svi"]


def test_provider_chain_exhaustion_defers_never_raises():
    # Every attempt errors ⇒ the orchestrator raises internally ⇒ the runtime
    # catches it and DEFERs (failure_class=error), never propagating.
    rt, _ = _runtime([RuntimeError("boom")])
    finding = asyncio.run(rt._invoke_one("svi", "sys", "usr"))
    assert finding.degraded
    assert finding.failure_class == "error"
    assert finding.state == DEFER_STATE["svi"]


def test_unknown_key_raises():
    rt, _ = _runtime([_GOOD_SVI])
    with pytest.raises(KeyError):
        asyncio.run(rt._invoke_one("not_a_key", "sys", "usr"))


def test_startup_probe_ok_on_a_live_model():
    # A model that returns a token ⇒ the startup probe reports OK (one call).
    rt, provider = _runtime(["OK"])
    assert asyncio.run(rt.probe_model()) is True
    assert provider.calls == 1


def test_startup_probe_false_on_a_dead_slug():
    # A bad slug surfaces as a provider error ⇒ the probe returns False (a warning,
    # never a crash) so an operator sees the 404 at startup, not at the first panel.
    rt, _ = _runtime([RuntimeError("404 model not found")])
    assert asyncio.run(rt.probe_model()) is False


def test_startup_probe_false_on_empty_completion():
    # An empty completion (the model responded but produced nothing) ⇒ False.
    rt, _ = _runtime([""])
    assert asyncio.run(rt.probe_model()) is False

"""Repo-binding seam: ``AIOrchestrator`` routes its four signal-persistence
calls through ``self._repo`` (a :class:`SignalRepoBinding`).

The prod default (no binding) wires to the live ``signal_repository`` /
``signal_attempts`` module functions, so behaviour is byte-identical. An
injected fake binding captures the four calls instead, which is how the shadow
"staging" pipeline writes its own tables without touching prod rows. Also pins
that ``_record_attempt_safely`` is now an instance method that records via
``self._repo.record_attempt``.
"""

from __future__ import annotations

from booksmart.ai.orchestrator import (
    AIOrchestrator,
    SignalRepoBinding,
    _default_repo_binding,
)
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.signals import attempts as signal_attempts
from booksmart.signals import repository as signal_repository


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument, "killzone": {"name": "LON1", "slot": 1}}


class _StubPromptBuilder:
    def build_signal_prompt(self, context, macro_brief="", uoa_context="", bias_status=None):
        return "system signal", "user signal"

    def build_brief_prompt(self, context, uoa_summary_text=None, **kwargs):
        return "system brief", "user brief"


class _ScriptedProvider:
    def __init__(self, name: str, *, responses: list[str | Exception]) -> None:
        self.name = name
        self.responses = list(responses)

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        next_resp = self.responses.pop(0)
        if isinstance(next_resp, Exception):
            raise next_resp
        return AIResponse(
            text=next_resp,
            provider=self.name,
            model=model or f"{self.name}-default",
            total_tokens=10,
            latency_ms=1.0,
        )


def _providers() -> ProviderManager:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider("deepseek", responses=[]))
    return providers


def _make(repo_binding=None) -> AIOrchestrator:
    return AIOrchestrator(
        provider_manager=_providers(),
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        repo_binding=repo_binding,
    )


def test_default_binding_wires_to_prod_modules():
    binding = _default_repo_binding()
    assert binding.count_signals_for_session is signal_repository.count_signals_for_session
    assert binding.record_attempt is signal_attempts.record_attempt
    assert binding.update_signal_payload is signal_repository.update_signal_payload
    assert binding.load_active_signals is signal_repository.load_active_signals
    assert binding.load_latest_signal is signal_repository.get_latest_signal


def test_orchestrator_default_repo_is_prod_binding():
    o = _make()
    assert o._repo.count_signals_for_session is signal_repository.count_signals_for_session
    assert o._repo.record_attempt is signal_attempts.record_attempt
    assert o._repo.update_signal_payload is signal_repository.update_signal_payload
    assert o._repo.load_active_signals is signal_repository.load_active_signals
    assert o._repo.load_latest_signal is signal_repository.get_latest_signal


async def test_injected_binding_routes_all_four_calls():
    calls: dict[str, list] = {
        "count": [],
        "record": [],
        "update": [],
        "load": [],
    }

    async def _count(prefix: str) -> int:
        calls["count"].append(prefix)
        return 7

    async def _record(**kwargs) -> int:
        calls["record"].append(kwargs)
        return 1

    async def _update(signal: dict) -> bool:
        calls["update"].append(signal)
        return True

    async def _load(**kwargs) -> list[dict]:
        calls["load"].append(kwargs)
        return []

    binding = SignalRepoBinding(
        count_signals_for_session=_count,
        record_attempt=_record,
        update_signal_payload=_update,
        load_active_signals=_load,
    )
    o = _make(repo_binding=binding)

    # count
    assert await o._repo.count_signals_for_session("050626NY") == 7
    assert calls["count"] == ["050626NY"]

    # record (via the now-instance-method _record_attempt_safely)
    await o._record_attempt_safely(
        instrument="GC",
        outcome=signal_attempts.OUTCOME_NO_SIGNAL,
        ctx={"killzone": {"name": "LON1"}},
        signal={"signal_type": "NO_SIGNAL"},
        macro_result=None,
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
    )
    assert len(calls["record"]) == 1
    assert calls["record"][0]["instrument"] == "GC"
    assert calls["record"][0]["outcome"] == signal_attempts.OUTCOME_NO_SIGNAL

    # update
    await o._persist_signal_mutation({"id": "050626NY1", "status": "INVALIDATED"})
    assert calls["update"] == [{"id": "050626NY1", "status": "INVALIDATED"}]


async def test_rehydrate_uses_bound_load_active_signals():
    captured: list[dict] = []

    async def _load(**kwargs) -> list[dict]:
        captured.append(kwargs)
        return [{"id": "050626NY1", "status": "ACTIVE", "signal_type": "LONG"}]

    async def _count(p) -> int:
        return 0

    async def _record(**k) -> int:
        return 1

    async def _update(s) -> bool:
        return True

    binding = SignalRepoBinding(
        count_signals_for_session=_count,
        record_attempt=_record,
        update_signal_payload=_update,
        load_active_signals=_load,
    )
    o = _make(repo_binding=binding)

    restored = await o.rehydrate_active_signals()
    assert restored == 1
    assert captured  # the bound loader was called, not the prod module
    assert "050626NY1" in o._active_signals


async def test_rehydrate_restores_latest_directional_cooldown():
    from datetime import datetime, timedelta, timezone

    now = datetime.now(timezone.utc)

    async def _count(p) -> int:
        return 0

    async def _record(**k) -> int:
        return 1

    async def _update(s) -> bool:
        return True

    async def _load(**kwargs) -> list[dict]:
        return []

    async def _latest() -> dict:
        return {
            "instrument": "GCM6",
            "signal_type": "LONG",
            "confidence": "MEDIUM",
            "generated_at": now - timedelta(minutes=2),
        }

    binding = SignalRepoBinding(
        count_signals_for_session=_count,
        record_attempt=_record,
        update_signal_payload=_update,
        load_active_signals=_load,
        load_latest_signal=_latest,
    )
    o = AIOrchestrator(
        provider_manager=_providers(),
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        signal_dedup_window_minutes=10,
        repo_binding=binding,
    )

    assert await o.rehydrate_active_signals() == 0
    assert o._should_suppress_directional_signal(
        {
            "instrument": "GCM6",
            "signal_type": "LONG",
            "confidence": "MEDIUM",
        },
        now,
    )


def test_record_attempt_safely_is_instance_method():
    """It must take ``self`` (de-staticmethoded) so it can reach ``self._repo``."""
    import inspect

    sig = inspect.signature(AIOrchestrator._record_attempt_safely)
    assert "self" in sig.parameters
    assert not isinstance(
        inspect.getattr_static(AIOrchestrator, "_record_attempt_safely"), staticmethod
    )

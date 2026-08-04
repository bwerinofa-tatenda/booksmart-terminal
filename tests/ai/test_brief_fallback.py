from __future__ import annotations

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {
            "instrument": instrument,
            # Mechanical geometry is the sole author of the stop and anchors on
            # structure; without a live price and a level the scripted LONGs
            # below would be declined and no signal would carry the alert.
            "delta": {"last_price": 3372.50},
            "volume_profile": {"value_area_high": 3372.80, "value_area_low": 3372.20},
        }


class _StubPromptBuilder:
    def __init__(self) -> None:
        self.signal_macro_brief: str | None = None

    def build_macro_prompt(self, context: dict) -> tuple[str, str]:
        del context
        return "system macro", "user macro"

    def build_signal_prompt(
        self, context: dict, macro_brief: str = "", uoa_context: str = "", bias_status=None
    ) -> tuple[str, str]:
        del context, uoa_context, bias_status
        self.signal_macro_brief = macro_brief
        return "system signal", "user signal"

    def build_brief_prompt(
        self, context: dict, uoa_summary_text: str | None = None, **kwargs
    ) -> tuple[str, str]:
        del context, uoa_summary_text, kwargs
        return "system brief", "user brief"

    def build_weekly_brief_prompt(self, context: dict, daily_briefs: list[dict]) -> tuple[str, str]:
        del context, daily_briefs
        return "system weekly", "user weekly"

    def build_daily_brief_prompt(
        self,
        context: dict,
        hourly_briefs: list[dict],
        prior_daily: dict | str | None = None,
    ) -> tuple[str, str]:
        del context, hourly_briefs, prior_daily
        return "system daily", "user daily"


def _valid_daily_brief() -> str:
    return """DAILY BRIEF - GCM6 - 2026-06-30 (session close 21:00 UTC)
SESSION_REGIME: BALANCE
RANGE: high 2355.0 / low 2338.5 / close 2348.0 / net +4.0 (+0.17%)
VALUE: POC 2347.0 | VAH 2352.0 | VAL 2342.0 | developing=no
HVNS: 2347.0
LVNS: 2340.0
LEVELS_DEFENDED: 2342.0 - held
LEVELS_BROKEN: none
FLOW_SUMMARY: CVD neutral; reward verdict DIVERGENT
OPTIONS_GAMMA: positive GEX, call wall 2360, put wall 2325
WHAT_CHANGED: Trend cooled into balance.
CARRY_FORWARD: Neutral bias; watch 2342.0 and 2352.0.
RISKS_NEXT_SESSION: Invalidation beyond value.

NARRATIVE: Balance carried forward.
"""


class _StubProvider:
    def __init__(self, name: str, *, fail_attempts: int, text: str) -> None:
        self.name = name
        self.fail_attempts = fail_attempts
        self.text = text
        self.calls = 0
        self.models: list[str] = []

    def is_available(self) -> bool:
        return True

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> AIResponse:
        del system_prompt, user_prompt, temperature, max_tokens, kwargs
        self.calls += 1
        self.models.append(model)
        if self.calls <= self.fail_attempts:
            raise RuntimeError(f"{self.name} unavailable")
        resolved_model = model or f"{self.name}-default"
        return AIResponse(
            text=self.text,
            provider=self.name,
            model=resolved_model,
            total_tokens=42,
            latency_ms=5.0,
        )


class _ModelSelectiveDeepSeekProvider(_StubProvider):
    def __init__(self, *, reject_model: str, text: str) -> None:
        super().__init__("deepseek", fail_attempts=0, text=text)
        self.reject_model = reject_model

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> AIResponse:
        del system_prompt, user_prompt, temperature, max_tokens, kwargs
        self.calls += 1
        self.models.append(model)
        if model == self.reject_model:
            raise RuntimeError(f"deepseek rejects model {model}")
        resolved_model = model or "deepseek-default"
        return AIResponse(
            text=self.text,
            provider=self.name,
            model=resolved_model,
            total_tokens=42,
            latency_ms=5.0,
        )


class _SequenceProvider(_StubProvider):
    def __init__(self, name: str, *, fail_attempts: int, texts: list[str]) -> None:
        super().__init__(name, fail_attempts=fail_attempts, text="")
        self.texts = texts

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> AIResponse:
        del system_prompt, user_prompt, temperature, max_tokens, kwargs
        self.calls += 1
        self.models.append(model)
        if self.calls <= self.fail_attempts:
            raise RuntimeError(f"{self.name} unavailable")
        text = self.texts.pop(0)
        resolved_model = model or f"{self.name}-default"
        return AIResponse(
            text=text,
            provider=self.name,
            model=resolved_model,
            total_tokens=42,
            latency_ms=5.0,
        )


def _build_orchestrator(
    claude_provider: _StubProvider,
    deepseek_provider: _StubProvider,
    *,
    brief_provider: str = "claude",
    brief_model: str = "claude-opus-4-6",
    micro_model: str = "deepseek-v4-pro",
    prompt_builder: _StubPromptBuilder | None = None,
) -> AIOrchestrator:
    providers = ProviderManager(default="claude")
    providers.register("claude", claude_provider)
    providers.register("deepseek", deepseek_provider)
    prompt_builder = prompt_builder or _StubPromptBuilder()

    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=prompt_builder,
        event_bus=EventBus(),
        macro_provider="claude",
        macro_model="claude-opus-4-6",
        micro_provider="deepseek",
        micro_model=micro_model,
        brief_provider=brief_provider,
        brief_model=brief_model,
        signal_veto_enabled=False,
    )


@pytest.mark.asyncio
async def test_generate_brief_result_falls_back_after_two_claude_retries():
    claude = _StubProvider("claude", fail_attempts=3, text="claude brief")
    deepseek = _StubProvider("deepseek", fail_attempts=0, text="deepseek brief")
    orchestrator = _build_orchestrator(claude, deepseek)

    result = await orchestrator.generate_brief_result("GCM6")

    assert result is not None
    assert result.content == "deepseek brief"
    assert result.provider == "deepseek"
    assert result.model == "deepseek-v4-pro"
    assert result.fallback_alert is not None
    assert "Primary claude (claude-opus-4-6) unavailable" in result.fallback_alert
    assert "Switched to deepseek" in result.fallback_alert
    assert claude.calls == 3
    assert deepseek.calls == 1


@pytest.mark.asyncio
async def test_generate_brief_result_no_alert_when_claude_succeeds():
    claude = _StubProvider("claude", fail_attempts=0, text="claude brief")
    deepseek = _StubProvider("deepseek", fail_attempts=0, text="deepseek brief")
    orchestrator = _build_orchestrator(claude, deepseek)

    result = await orchestrator.generate_brief_result("GCM6")

    assert result is not None
    assert result.content == "claude brief"
    assert result.provider == "claude"
    assert result.model == "claude-opus-4-6"
    assert result.fallback_alert is None
    assert claude.calls == 1
    assert deepseek.calls == 0


@pytest.mark.asyncio
async def test_generate_brief_result_falls_back_on_degenerate_text():
    bad_brief = "regime balance " + " ".join(["emitting"] * 10)
    claude = _StubProvider("claude", fail_attempts=0, text=bad_brief)
    deepseek = _StubProvider("deepseek", fail_attempts=0, text="usable market brief")
    orchestrator = _build_orchestrator(claude, deepseek)

    result = await orchestrator.generate_brief_result("GCM6")

    assert result is not None
    assert result.content == "usable market brief"
    assert result.provider == "deepseek"
    assert result.fallback_alert is not None
    assert claude.calls == 3
    assert deepseek.calls == 1


@pytest.mark.asyncio
async def test_generate_weekly_brief_result_uses_same_fallback_path():
    claude = _StubProvider("claude", fail_attempts=3, text="claude weekly")
    deepseek = _StubProvider("deepseek", fail_attempts=0, text="deepseek weekly")
    orchestrator = _build_orchestrator(claude, deepseek)

    result = await orchestrator.generate_weekly_brief_result("GCM6", daily_briefs=[])

    assert result is not None
    assert result.content == "deepseek weekly"
    assert result.provider == "deepseek"
    assert result.model == "deepseek-v4-pro"
    assert result.fallback_alert is not None
    assert claude.calls == 3
    assert deepseek.calls == 1


@pytest.mark.asyncio
async def test_generate_weekly_brief_result_falls_back_on_degenerate_text():
    bad_weekly = "Weekly recap " + " ".join(["XNUM"] * 12)
    claude = _StubProvider("claude", fail_attempts=0, text=bad_weekly)
    deepseek = _StubProvider("deepseek", fail_attempts=0, text="usable weekly recap")
    orchestrator = _build_orchestrator(claude, deepseek)

    result = await orchestrator.generate_weekly_brief_result("GCM6", daily_briefs=[])

    assert result is not None
    assert result.content == "usable weekly recap"
    assert result.provider == "deepseek"
    assert result.fallback_alert is not None
    assert claude.calls == 3
    assert deepseek.calls == 1


@pytest.mark.asyncio
async def test_generate_daily_brief_result_uses_schema_validator():
    claude = _StubProvider("claude", fail_attempts=0, text="not a daily schema")
    deepseek = _StubProvider("deepseek", fail_attempts=0, text=_valid_daily_brief())
    orchestrator = _build_orchestrator(claude, deepseek)

    result = await orchestrator.generate_daily_brief_result("GCM6")

    assert result is not None
    assert result.content == _valid_daily_brief().strip()
    assert result.provider == "deepseek"
    assert result.fallback_alert is not None
    assert claude.calls == 3
    assert deepseek.calls == 1


@pytest.mark.asyncio
async def test_generate_brief_result_tries_alternate_deepseek_fallback_models():
    claude = _StubProvider("claude", fail_attempts=0, text="claude brief")
    deepseek = _ModelSelectiveDeepSeekProvider(
        reject_model="deepseek-v4-pro",
        text="deepseek recovered brief",
    )
    orchestrator = _build_orchestrator(
        claude,
        deepseek,
        brief_provider="deepseek",
        brief_model="deepseek-v4-pro",
    )

    result = await orchestrator.generate_brief_result("GCM6")

    assert result is not None
    assert result.content == "deepseek recovered brief"
    assert result.provider == "deepseek"
    assert result.model != "deepseek-v4-pro"
    assert result.fallback_alert is None or "deepseek" in result.fallback_alert
    assert claude.calls == 0
    assert deepseek.calls >= 2


@pytest.mark.asyncio
async def test_generate_brief_result_uses_deepseek_v4_pro_as_primary_by_default():
    """The default brief primary is now deepseek/deepseek-v4-pro (per AIConfig)."""
    claude = _StubProvider("claude", fail_attempts=0, text="claude brief")
    deepseek = _StubProvider("deepseek", fail_attempts=0, text="deepseek brief")
    orchestrator = _build_orchestrator(
        claude,
        deepseek,
        brief_provider="deepseek",
        brief_model="deepseek-v4-pro",
    )

    result = await orchestrator.generate_brief_result("GCM6")

    assert result is not None
    assert result.content == "deepseek brief"
    assert result.provider == "deepseek"
    assert result.model == "deepseek-v4-pro"
    assert result.fallback_alert is None
    assert deepseek.calls == 1
    assert claude.calls == 0


@pytest.mark.asyncio
async def test_generate_brief_result_deepseek_chain_exhausts_without_claude_hop():
    """A deepseek primary chain ends after its own alternates — no claude hop.

    Post-DeepSeek-only switch, ``CROSS_PROVIDER_FALLBACK`` no longer has a
    ``deepseek`` entry, so a deepseek primary that fully fails exhausts only its
    own alternate models (deepseek-v4-pro x3, then deepseek-v4-flash, then
    deepseek-chat = 5 attempts) and never reaches claude. ``generate_brief_result``
    swallows the resulting RuntimeError and returns ``None``.
    """
    claude = _StubProvider("claude", fail_attempts=0, text="claude rescued brief")
    deepseek = _StubProvider("deepseek", fail_attempts=99, text="deepseek brief")
    orchestrator = _build_orchestrator(
        claude,
        deepseek,
        brief_provider="deepseek",
        brief_model="deepseek-v4-pro",
    )

    result = await orchestrator.generate_brief_result("GCM6")

    # Chain exhausted within deepseek → no rescue, returns None and caches nothing.
    assert result is None
    assert orchestrator._latest_canonical_brief is None
    # primary attempts: 1 + 2 retries = 3, plus alt models v4-flash and chat = 5
    assert deepseek.calls == 5
    # claude is never attempted — deepseek has no cross-provider fallback.
    assert claude.calls == 0


@pytest.mark.asyncio
async def test_cold_start_brief_fallback_strips_analysis_and_surfaces_alert():
    """Cold-start canonical-brief generation strips ``<analysis>`` and surfaces
    the provider-fallback alert onto the first signal.

    Post-CRB-overhaul contract: the signal loop no longer regenerates a macro
    pass per cycle — it reuses the cached canonical brief. On a cache miss the
    brief is generated once (here Claude fails, DeepSeek rescues), its
    ``<analysis>`` reasoning is stripped before it reaches the micro prompt, and
    the cold-start fallback alert is surfaced via ``macro_fallback_alert``.
    Brief provenance (provider/model) is recorded *with the brief*, so the
    cold-start signal carries the alert with empty macro_provider/model
    (``_consume_pending_macro_fallback``) rather than re-claiming it.
    """
    claude = _StubProvider("claude", fail_attempts=3, text="claude macro")
    prompt_builder = _StubPromptBuilder()
    deepseek = _SequenceProvider(
        "deepseek",
        fail_attempts=0,
        texts=[
            "<analysis>private macro reasoning</analysis>\n\n"
            "## PRIMARY HYPOTHESIS\nDeepSeek fallback macro\n"
            "Confidence: MEDIUM · Probability: 0.55",
            "SIGNAL TYPE: LONG\n"
            "CONFIDENCE: MEDIUM\n\n"
            "PERSISTENCE EVIDENCE: SVI structural support.\n"
            "RED-TEAM SUMMARY: SVI flow_regime flips to TRENDING_SHORT.",
        ],
    )
    orchestrator = _build_orchestrator(
        claude,
        deepseek,
        prompt_builder=prompt_builder,
    )

    signal = await orchestrator.generate_signal("GCM6")

    assert signal is not None
    # The canonical brief reached the micro prompt with its <analysis> stripped.
    assert prompt_builder.signal_macro_brief is not None
    assert "<analysis>" not in prompt_builder.signal_macro_brief
    assert "private macro reasoning" not in prompt_builder.signal_macro_brief
    assert "DeepSeek fallback macro" in prompt_builder.signal_macro_brief
    assert signal["macro_brief"] == prompt_builder.signal_macro_brief
    # The cold-start provider-fallback alert is surfaced on this signal …
    assert signal["macro_fallback_alert"] is not None
    assert "Switched to deepseek" in signal["macro_fallback_alert"]
    # … but provider/model are not re-claimed on the signal: they were recorded
    # when the canonical brief itself was generated.
    assert signal["macro_provider"] == ""
    assert signal["macro_model"] == ""


@pytest.mark.asyncio
async def test_brief_total_failure_returns_none_and_caches_nothing():
    """When every provider fails, the canonical-brief generation returns None.

    Post-CRB-overhaul replacement for the removed ``_run_macro`` total-failure
    test: there is no longer a separate macro pass with its own provenance
    clearing. ``_generate_text_with_fallback`` raises once the chain exhausts,
    ``generate_brief_result`` swallows it and returns ``None`` (no canonical
    brief is cached), so the signal loop falls back to no macro context exactly
    as the old per-cycle macro-failure path did.
    """
    claude = _StubProvider("claude", fail_attempts=99, text="never returned")
    deepseek = _StubProvider("deepseek", fail_attempts=99, text="never returned")
    orchestrator = _build_orchestrator(claude, deepseek)

    result = await orchestrator.generate_brief_result("GCM6")

    assert result is None
    # Both providers were fully exhausted, and nothing was cached for reuse.
    assert claude.calls + deepseek.calls > 0
    assert orchestrator._latest_canonical_brief is None


class _BriefOnlyFailingProvider(_StubProvider):
    """DeepSeek stub that fails every BRIEF call but answers the micro SIGNAL call.

    Distinguishes the two by the stub system prompt ("system brief" vs
    "system signal"), so a cold-start canonical-brief total failure can be
    exercised while still letting the separate micro signal call succeed.
    """

    def __init__(self, *, signal_text: str) -> None:
        super().__init__("deepseek", fail_attempts=0, text=signal_text)

    async def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        model: str = "",
        temperature: float = 0.7,
        max_tokens: int = 4096,
        **kwargs,
    ) -> AIResponse:
        del user_prompt, temperature, max_tokens, kwargs
        self.calls += 1
        self.models.append(model)
        if "brief" in system_prompt.lower():
            raise RuntimeError("deepseek brief unavailable")
        return AIResponse(
            text=self.text,
            provider=self.name,
            model=model or "deepseek-default",
            total_tokens=42,
            latency_ms=5.0,
        )


@pytest.mark.asyncio
async def test_cold_start_brief_total_failure_proceeds_without_macro_context():
    """A cold-start signal whose canonical-brief generation totally fails still
    proceeds, with empty macro context and no claimed brief provenance.

    Replaces the removed ``_run_macro`` provenance test at the signal level: the
    micro prompt is built with ``macro_brief=""`` and the signal carries
    None macro provider/model/alert rather than claiming the primary produced
    output.
    """
    claude = _StubProvider("claude", fail_attempts=99, text="never returned")
    prompt_builder = _StubPromptBuilder()
    deepseek = _BriefOnlyFailingProvider(
        signal_text="SIGNAL TYPE: LONG\nCONFIDENCE: MEDIUM\n",
    )
    orchestrator = _build_orchestrator(
        claude,
        deepseek,
        brief_provider="claude",
        brief_model="claude-opus-4-6",
        prompt_builder=prompt_builder,
    )

    signal = await orchestrator.generate_signal("GCM6")

    assert signal is not None
    assert signal["signal_type"] == "LONG"
    # Canonical brief generation failed → micro prompt got no macro brief.
    assert prompt_builder.signal_macro_brief == ""
    # No provenance is claimed and no fallback alert is fabricated on the signal.
    assert signal["macro_provider"] is None
    assert signal["macro_model"] is None
    assert signal["macro_fallback_alert"] is None

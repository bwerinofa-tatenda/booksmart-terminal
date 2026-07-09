"""Phase 5 (A3) — VALUE_REJECT detector feature-fact in the brief prompt.

When the VALUE_REJECT detector is live (``AI_VALUE_REJECT_ENABLED``) the macro
brief carries a ``<detectors value_reject="ACTIVE"/>`` line so ``market_macro.md``
can condition its VALUE_REJECT trigger on that fact. Dark (the prod default) the
line is omitted entirely, keeping the brief USER render byte-identical.

The orchestrator threads the flag as ``value_reject_detector_active`` and only
forwards it as a kwarg when the detector is active — so the prod call seam is
unchanged when off.
"""

from __future__ import annotations

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus

_DETECTOR_LINE = '<detectors value_reject="ACTIVE"/>'


def _ctx() -> dict:
    return {
        "_freshness_meta": {},
        "instrument": "GCM6",
        "delta": {
            "session_cvd": 100,
            "last_price": 2000.0,
            "timeframes": {
                "5m": {"delta": 200, "returns_points": 6.0, "returns_pct": 0.2,
                       "window_fill_pct": 0.9, "window_seconds": 300},
            },
        },
    }


def test_flag_off_render_omits_detectors_and_matches_default():
    pb = PromptBuilder()
    _, default_user = pb.build_brief_prompt(_ctx())
    assert "<detectors" not in default_user
    # Explicit False is byte-identical to the default render.
    _, explicit_off_user = pb.build_brief_prompt(_ctx(), value_reject_detector_active=False)
    assert explicit_off_user == default_user


def test_flag_on_render_emits_detectors_once_before_data_sections():
    pb = PromptBuilder()
    _, user = pb.build_brief_prompt(_ctx(), value_reject_detector_active=True)
    assert user.count(_DETECTOR_LINE) == 1
    # Positioned after the frame and before the UOA/data (dimensions legend) sections.
    i_frame = user.index("<frame")
    i_detector = user.index(_DETECTOR_LINE)
    i_dimensions = user.index("<dimensions")
    assert i_frame < i_detector < i_dimensions


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


class _RecordingPromptBuilder:
    """Captures the kwargs the orchestrator forwards to ``build_brief_prompt``."""

    def __init__(self) -> None:
        self.brief_kwargs: dict | None = None

    def build_brief_prompt(self, context, uoa_summary_text=None, **kwargs):
        self.brief_kwargs = kwargs
        return "s", "u"

    def build_signal_prompt(self, context, macro_brief="", uoa_context="", bias_status=None):
        return "s", "u"


class _ScriptedProvider:
    name = "deepseek"

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        return AIResponse(text="", provider="deepseek", model=model, total_tokens=0, latency_ms=0.0)


def _orchestrator(rec, **kwargs) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider())
    return AIOrchestrator(
        providers,
        _StubContextEngine(),
        rec,
        EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        **kwargs,
    )


def test_default_ctor_forwards_no_value_reject_kwarg():
    import asyncio

    rec = _RecordingPromptBuilder()
    o = _orchestrator(rec)
    asyncio.run(o.generate_brief_result("GCM6"))
    assert rec.brief_kwargs is not None
    assert "value_reject_detector_active" not in rec.brief_kwargs


def test_active_ctor_forwards_value_reject_true():
    import asyncio

    rec = _RecordingPromptBuilder()
    o = _orchestrator(rec, value_reject_detector_active=True)
    asyncio.run(o.generate_brief_result("GCM6"))
    assert rec.brief_kwargs is not None
    assert rec.brief_kwargs.get("value_reject_detector_active") is True

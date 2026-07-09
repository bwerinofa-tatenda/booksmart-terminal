from __future__ import annotations

from booksmart.config import AIConfig, load_ai_config


def _detach(monkeypatch) -> None:
    for var in (
        "AI_SIGNAL_INTERVAL_SECONDS",
        "AI_MICRO_PROVIDER",
        "AI_MICRO_MODEL",
        "AI_MICRO_FALLBACK_MODELS",
        "AI_MICRO_REASONING_EFFORT",
        "AI_VETO_PROVIDER",
        "AI_VETO_MODEL",
        "AI_SPECIALIST_PROVIDER",
        "AI_SPECIALIST_MODEL",
        "AI_SPECIALIST_FALLBACK_MODELS",
    ):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setitem(AIConfig.model_config, "env_file", None)


def test_live_signal_defaults(monkeypatch):
    _detach(monkeypatch)

    config = load_ai_config()

    assert config.signal_interval_seconds == 600
    assert config.micro_provider == "deepseek"
    assert config.micro_model == "deepseek-v4-pro"
    assert config.micro_fallback_models == "qwen3.7-plus@alibaba"
    assert config.micro_reasoning_effort == "none"
    assert config.veto_provider == "deepseek"
    assert config.veto_model == "deepseek-v4-pro"
    assert config.specialist_provider == "deepseek"
    assert config.specialist_model == "deepseek-v4-flash"
    assert config.specialist_fallback_models == (
        "nvidia/nemotron-3-super-120b-a12b:free@openrouter,"
        "deepseek/deepseek-v4-flash:free@openrouter"
    )


def test_live_signal_env_override(monkeypatch):
    _detach(monkeypatch)
    monkeypatch.setenv("AI_SIGNAL_INTERVAL_SECONDS", "900")

    config = load_ai_config()

    assert config.signal_interval_seconds == 900

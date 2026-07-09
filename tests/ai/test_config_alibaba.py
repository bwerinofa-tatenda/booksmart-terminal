"""Tests for the Alibaba config fields on AIConfig.

Pins that the three accepted env aliases for the API key, the base_url aliases,
and the explicit-cache flag all resolve, and that ``alibaba`` is a valid
AIProviderChoice.
"""

from __future__ import annotations

import pytest

from booksmart.config import AIConfig, AIProviderChoice


def _load(monkeypatch, **env) -> AIConfig:
    for k, v in env.items():
        monkeypatch.setenv(k, v)
    return AIConfig()


def test_alibaba_is_a_provider_choice():
    assert AIProviderChoice.ALIBABA.value == "alibaba"


@pytest.mark.parametrize(
    "env_name",
    ["ALIBABA_API_KEY", "AI_ALIBABA_API_KEY", "DASHSCOPE_API_KEY"],
)
def test_api_key_aliases(monkeypatch, env_name):
    # Clear the other aliases so they cannot shadow the one under test.
    for other in ("ALIBABA_API_KEY", "AI_ALIBABA_API_KEY", "DASHSCOPE_API_KEY"):
        if other != env_name:
            monkeypatch.delenv(other, raising=False)
    cfg = _load(monkeypatch, **{env_name: "sk-test"})
    assert cfg.alibaba_api_key == "sk-test"


@pytest.mark.parametrize(
    "env_name",
    ["ALIBABA_BASE_URL", "AI_ALIBABA_BASE_URL", "DASHSCOPE_BASE_URL"],
)
def test_base_url_aliases(monkeypatch, env_name):
    for other in ("ALIBABA_BASE_URL", "AI_ALIBABA_BASE_URL", "DASHSCOPE_BASE_URL"):
        if other != env_name:
            monkeypatch.delenv(other, raising=False)
    cfg = _load(
        monkeypatch,
        **{env_name: "https://private.maas.aliyuncs.com/compatible-mode/v1"},
    )
    assert cfg.alibaba_base_url == (
        "https://private.maas.aliyuncs.com/compatible-mode/v1"
    )


def test_base_url_default_is_public_intl_endpoint(monkeypatch):
    for env_name in (
        "ALIBABA_BASE_URL",
        "AI_ALIBABA_BASE_URL",
        "DASHSCOPE_BASE_URL",
    ):
        monkeypatch.delenv(env_name, raising=False)
    cfg = AIConfig()
    assert cfg.alibaba_base_url == (
        "https://dashscope-intl.aliyuncs.com/compatible-mode/v1"
    )


def test_explicit_cache_defaults_true(monkeypatch):
    monkeypatch.delenv("AI_ALIBABA_EXPLICIT_CACHE", raising=False)
    cfg = AIConfig()
    assert cfg.alibaba_explicit_cache is True


def test_explicit_cache_can_be_disabled(monkeypatch):
    cfg = _load(monkeypatch, AI_ALIBABA_EXPLICIT_CACHE="false")
    assert cfg.alibaba_explicit_cache is False


def test_no_alibaba_key_defaults_empty(monkeypatch):
    for env_name in ("ALIBABA_API_KEY", "AI_ALIBABA_API_KEY", "DASHSCOPE_API_KEY"):
        monkeypatch.delenv(env_name, raising=False)
    cfg = AIConfig()
    assert cfg.alibaba_api_key == ""

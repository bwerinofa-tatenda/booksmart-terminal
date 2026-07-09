"""Config tests for the shadow "staging" pipeline env vars.

Five prefixed vars: AI_SIGNAL_SHADOW_ENABLED / AI_SIGNAL_SHADOW_INTERVAL_SECONDS
/ AI_SIGNAL_DEDUP_WINDOW_MINUTES / AI_SIGNAL_DEDUP_MIN_MOVE_DOLLARS (AIConfig)
and TELEGRAM_SIGNALS_STAGING_THREAD_ID (TelegramConfig). Defaults are the
ship-dark values; env overrides must resolve.
"""

from __future__ import annotations

from booksmart.config import (
    AIConfig,
    TelegramConfig,
    load_ai_config,
    load_telegram_config,
)

_SHADOW_ENV_VARS = [
    "AI_SIGNAL_SHADOW_ENABLED",
    "AI_SIGNAL_SHADOW_INTERVAL_SECONDS",
    "AI_SIGNAL_DEDUP_WINDOW_MINUTES",
    "AI_SIGNAL_DEDUP_MIN_MOVE_DOLLARS",
    "TELEGRAM_SIGNALS_STAGING_THREAD_ID",
]


def _detach_and_clear(monkeypatch) -> None:
    """Clear the shadow env vars AND detach from the repo .env files so a real
    line there cannot leak in and mask the disabled-by-default values."""
    for var in _SHADOW_ENV_VARS:
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setitem(AIConfig.model_config, "env_file", None)
    monkeypatch.setitem(TelegramConfig.model_config, "env_file", None)


def test_ai_shadow_defaults_are_ship_dark(monkeypatch):
    _detach_and_clear(monkeypatch)

    config = load_ai_config()

    assert config.signal_shadow_enabled is False
    assert config.signal_shadow_interval_seconds == 300
    assert config.signal_dedup_window_minutes == 10
    assert config.signal_shadow_cooldown_minutes == 30


def test_staging_thread_id_defaults_to_disabled(monkeypatch):
    _detach_and_clear(monkeypatch)

    config = load_telegram_config()

    assert config.signals_staging_thread_id == 0


def test_ai_shadow_env_overrides_resolve(monkeypatch):
    _detach_and_clear(monkeypatch)
    monkeypatch.setenv("AI_SIGNAL_SHADOW_ENABLED", "true")
    monkeypatch.setenv("AI_SIGNAL_SHADOW_INTERVAL_SECONDS", "120")
    monkeypatch.setenv("AI_SIGNAL_DEDUP_WINDOW_MINUTES", "15")
    monkeypatch.setenv("AI_SIGNAL_SHADOW_COOLDOWN_MINUTES", "45")

    config = load_ai_config()

    assert config.signal_shadow_enabled is True
    assert config.signal_shadow_interval_seconds == 120
    assert config.signal_dedup_window_minutes == 15
    assert config.signal_shadow_cooldown_minutes == 45


def test_staging_thread_id_env_override_resolves(monkeypatch):
    _detach_and_clear(monkeypatch)
    monkeypatch.setenv("TELEGRAM_SIGNALS_STAGING_THREAD_ID", "78468")

    config = load_telegram_config()

    assert config.signals_staging_thread_id == 78468

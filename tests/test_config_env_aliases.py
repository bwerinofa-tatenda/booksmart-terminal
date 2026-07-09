import pytest

from booksmart.config import (
    DeltaReturnsMode,
    FeedMode,
    OptionsProvider,
    TelegramConfig,
    load_ai_config,
    load_config,
    load_large_trade_config,
    load_options_config,
    load_telegram_config,
    load_volume_profile_config,
)


CONFIG_ENV_VARS = [
    "ANTHROPIC_API_KEY",
    "AI_ANTHROPIC_API_KEY",
    "DEEPSEEK_API_KEY",
    "AI_DEEPSEEK_API_KEY",
    "GROK_API_KEY",
    "AI_GROK_API_KEY",
    "GEMINI_API_KEY",
    "AI_GEMINI_API_KEY",
    "OPENROUTER_API_KEY",
    "AI_OPENROUTER_API_KEY",
    "OIC_EMAIL",
    "OPTIONS_OIC_EMAIL",
    "OIC_PASSWORD",
    "OPTIONS_OIC_PASSWORD",
    "OIC_USER_ID",
    "OPTIONS_OIC_USER_ID",
    "OIC_BEARER_TOKEN",
    "OPTIONS_BEARER_TOKEN",
    "IVOL_BEARER_TOKEN",
    "OPTIONS_RITHMIC_UNDERLYING",
    "RITHMIC_UNDERLYING",
    "TELEGRAM_DELTA_RETURNS_MODE",
    "TELEGRAM_LIQUIDITY_MARKER_THREAD_ID",
    "TELEGRAM_HEDGING_0DTE_THREAD_ID",
    "LARGE_TRADE_THRESHOLD_CONTRACTS",
    "LARGE_TRADE_RECENT_ALERT_LIMIT",
    "LARGE_TRADE_FOLLOWTHROUGH_1M_THRESHOLD",
    "LARGE_TRADE_FOLLOWTHROUGH_5M_THRESHOLD",
    "LARGE_TRADE_FOLLOWTHROUGH_1M_WINDOW_SECONDS",
    "LARGE_TRADE_FOLLOWTHROUGH_5M_WINDOW_SECONDS",
    "VOLUME_PROFILE_HVN_PROMINENCE_PCT",
    "VOLUME_PROFILE_LVN_MAX_PCT",
    "VOLUME_PROFILE_NAKED_POC_LOOKBACK_SESSIONS",
    "VOLUME_PROFILE_DEVELOPING_VA_ENABLED",
    "VOLUME_PROFILE_DEVELOPING_WINDOW_MINUTES",
    "VOLUME_PROFILE_DEVELOPING_SLICE_MINUTES",
    "VOLUME_PROFILE_DEVELOPING_MIN_COVERAGE_MINUTES",
]


def _clear_config_env(monkeypatch) -> None:
    for env_var in CONFIG_ENV_VARS:
        monkeypatch.delenv(env_var, raising=False)


# ── AI provider alias tests ────────────────────────────────────────────────


def test_ai_config_accepts_documented_api_key_names(monkeypatch):
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "anthropic-doc-key")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "deepseek-doc-key")

    config = load_ai_config()

    assert config.anthropic_api_key == "anthropic-doc-key"
    assert config.deepseek_api_key == "deepseek-doc-key"


def test_ai_config_accepts_prefixed_api_key_names(monkeypatch):
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("AI_ANTHROPIC_API_KEY", "anthropic-prefixed-key")
    monkeypatch.setenv("AI_OPENROUTER_API_KEY", "openrouter-prefixed-key")

    config = load_ai_config()

    assert config.anthropic_api_key == "anthropic-prefixed-key"
    assert config.openrouter_api_key == "openrouter-prefixed-key"


def test_volume_profile_config_accepts_new_env_overrides(monkeypatch):
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("VOLUME_PROFILE_HVN_PROMINENCE_PCT", "0.33")
    monkeypatch.setenv("VOLUME_PROFILE_LVN_MAX_PCT", "0.45")
    monkeypatch.setenv("VOLUME_PROFILE_NAKED_POC_LOOKBACK_SESSIONS", "7")

    config = load_volume_profile_config()

    assert config.hvn_prominence_pct == 0.33
    assert config.lvn_max_pct == 0.45
    assert config.naked_poc_lookback_sessions == 7


def test_volume_profile_config_accepts_developing_va_env_overrides(monkeypatch):
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("VOLUME_PROFILE_DEVELOPING_VA_ENABLED", "true")
    monkeypatch.setenv("VOLUME_PROFILE_DEVELOPING_WINDOW_MINUTES", "180")

    config = load_volume_profile_config()

    assert config.developing_va_enabled is True
    assert config.developing_window_minutes == 180


@pytest.mark.parametrize(
    "env_var,attr",
    [
        ("GROK_API_KEY", "grok_api_key"),
        ("AI_GROK_API_KEY", "grok_api_key"),
        ("GEMINI_API_KEY", "gemini_api_key"),
        ("AI_GEMINI_API_KEY", "gemini_api_key"),
        ("DEEPSEEK_API_KEY", "deepseek_api_key"),
        ("AI_DEEPSEEK_API_KEY", "deepseek_api_key"),
        ("OPENROUTER_API_KEY", "openrouter_api_key"),
        ("AI_OPENROUTER_API_KEY", "openrouter_api_key"),
    ],
)
def test_ai_config_every_provider_alias(monkeypatch, env_var: str, attr: str):
    """Each provider key is loadable via both documented and prefixed env name."""
    _clear_config_env(monkeypatch)
    monkeypatch.setenv(env_var, "test-key-value")

    config = load_ai_config()
    assert getattr(config, attr) == "test-key-value"


def test_ai_config_documented_name_takes_precedence_over_prefixed(monkeypatch):
    """When both ANTHROPIC_API_KEY and AI_ANTHROPIC_API_KEY are set, documented wins."""
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "doc-wins")
    monkeypatch.setenv("AI_ANTHROPIC_API_KEY", "prefixed-loses")

    config = load_ai_config()
    assert config.anthropic_api_key == "doc-wins"


def test_ai_config_defaults_to_empty_when_unset(monkeypatch):
    """All API keys default to empty string when no env var is set."""
    _clear_config_env(monkeypatch)

    config = load_ai_config()

    assert config.anthropic_api_key == ""
    assert config.deepseek_api_key == ""
    assert config.grok_api_key == ""
    assert config.gemini_api_key == ""
    assert config.openrouter_api_key == ""


# ── OIC / Options alias tests ──────────────────────────────────────────────


def test_options_config_prefers_authoritative_oic_token_name(monkeypatch):
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("IVOL_BEARER_TOKEN", "legacy-token")
    monkeypatch.setenv("OPTIONS_BEARER_TOKEN", "prefixed-token")
    monkeypatch.setenv("OIC_BEARER_TOKEN", "authoritative-token")

    config = load_options_config()

    assert config.bearer_token == "authoritative-token"


def test_options_config_accepts_documented_and_prefixed_oic_auth_names(monkeypatch):
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("OIC_EMAIL", "doc@example.com")
    monkeypatch.setenv("OPTIONS_OIC_PASSWORD", "prefixed-password")
    monkeypatch.setenv("OIC_USER_ID", "OIC_doc")

    config = load_options_config()

    assert config.oic_email == "doc@example.com"
    assert config.oic_password == "prefixed-password"
    assert config.oic_user_id == "OIC_doc"


def test_options_config_falls_back_to_legacy_ivol_token(monkeypatch):
    """IVOL_BEARER_TOKEN is accepted when the authoritative name is absent."""
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("IVOL_BEARER_TOKEN", "legacy-only")

    config = load_options_config()
    assert config.bearer_token == "legacy-only"


def test_options_config_falls_back_to_prefixed_token(monkeypatch):
    """OPTIONS_BEARER_TOKEN works when OIC_BEARER_TOKEN is absent."""
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("OPTIONS_BEARER_TOKEN", "prefixed-only")

    config = load_options_config()
    assert config.bearer_token == "prefixed-only"


def test_options_config_defaults_when_no_auth(monkeypatch):
    """Defaults are sane when no OIC env vars are set."""
    _clear_config_env(monkeypatch)

    config = load_options_config()

    assert config.oic_email == ""
    assert config.oic_password == ""
    assert config.oic_user_id == "OIC_test"  # default
    assert config.bearer_token == ""


def test_options_config_accepts_documented_rithmic_underlying_name(monkeypatch):
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("OPTIONS_RITHMIC_UNDERLYING", "SI")

    config = load_options_config()

    assert config.rithmic_underlying == "SI"


def test_options_config_falls_back_to_legacy_rithmic_underlying_name(monkeypatch):
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("RITHMIC_UNDERLYING", "CL")

    config = load_options_config()

    assert config.rithmic_underlying == "CL"


def test_options_config_rithmic_underlying_defaults_to_gc(monkeypatch):
    _clear_config_env(monkeypatch)

    config = load_options_config()

    assert config.rithmic_underlying == "GC"


# ── Telegram config tests ──────────────────────────────────────────────────


def test_telegram_config_accepts_liquidity_marker_thread_id(monkeypatch):
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("TELEGRAM_LIQUIDITY_MARKER_THREAD_ID", "11249")

    config = load_telegram_config()

    assert config.liquidity_marker_thread_id == 11249


def test_telegram_config_accepts_delta_returns_mode(monkeypatch):
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("TELEGRAM_DELTA_RETURNS_MODE", "points")

    config = load_telegram_config()

    assert config.delta_returns_mode == DeltaReturnsMode.POINTS


def test_telegram_config_accepts_hedging_0dte_thread_id(monkeypatch):
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("TELEGRAM_HEDGING_0DTE_THREAD_ID", "54650")

    config = load_telegram_config()

    assert config.hedging_0dte_thread_id == 54650


def test_telegram_config_hedging_0dte_thread_id_defaults_to_disabled(monkeypatch):
    """Default 0 means the 0DTE post is disabled until the env var is set."""
    _clear_config_env(monkeypatch)
    # Detach from the repo .env so a prod TELEGRAM_HEDGING_0DTE_THREAD_ID line
    # cannot leak in and mask the disabled-by-default field value.
    monkeypatch.setitem(TelegramConfig.model_config, "env_file", None)

    config = load_telegram_config()

    assert config.hedging_0dte_thread_id == 0


# ── Large trade config tests ────────────────────────────────────────────────


def test_large_trade_config_accepts_followthrough_env_overrides(monkeypatch):
    _clear_config_env(monkeypatch)
    monkeypatch.setenv("LARGE_TRADE_THRESHOLD_CONTRACTS", "30")
    monkeypatch.setenv("LARGE_TRADE_RECENT_ALERT_LIMIT", "12")
    monkeypatch.setenv("LARGE_TRADE_FOLLOWTHROUGH_1M_THRESHOLD", "120")
    monkeypatch.setenv("LARGE_TRADE_FOLLOWTHROUGH_5M_THRESHOLD", "550")
    monkeypatch.setenv("LARGE_TRADE_FOLLOWTHROUGH_1M_WINDOW_SECONDS", "45")
    monkeypatch.setenv("LARGE_TRADE_FOLLOWTHROUGH_5M_WINDOW_SECONDS", "240")

    config = load_large_trade_config()

    assert config.threshold_contracts == 30
    assert config.recent_alert_limit == 12
    assert config.followthrough_1m_threshold == 120
    assert config.followthrough_5m_threshold == 550
    assert config.followthrough_1m_window_seconds == 45
    assert config.followthrough_5m_window_seconds == 240


# ── FeedMode and OptionsProvider enum loading ──────────────────────────────


@pytest.mark.parametrize(
    "mode_str,expected",
    [
        ("synthetic", FeedMode.SYNTHETIC),
        ("replay", FeedMode.REPLAY),
        ("nats", FeedMode.NATS),
    ],
)
def test_feed_mode_enum_loaded_from_env(monkeypatch, mode_str: str, expected: FeedMode):
    """FEED_MODE env var maps to the correct FeedMode enum member."""
    monkeypatch.setenv("FEED_MODE", mode_str)
    config = load_config()
    assert config.feed_mode == expected


@pytest.mark.parametrize(
    "provider_str,expected",
    [
        ("oic", OptionsProvider.OIC),
        ("rithmic", OptionsProvider.RITHMIC),
    ],
)
def test_options_provider_enum_loaded_from_env(
    monkeypatch, provider_str: str, expected: OptionsProvider
):
    """OPTIONS_PROVIDER env var maps to the correct OptionsProvider enum member."""
    monkeypatch.setenv("OPTIONS_PROVIDER", provider_str)
    config = load_options_config()
    assert config.provider == expected

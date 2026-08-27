"""Global configuration loaded from environment variables."""

from __future__ import annotations

from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING

from pydantic import AliasChoices, Field, field_validator, model_validator
from pydantic_settings import BaseSettings

if TYPE_CHECKING:
    from .episodes.ledger import LedgerConfig
    from .indicators.absorption.config import FlowAbsorptionConfig
    from .indicators.concentration import ConcentrationConfig
    from .products.templates import AnalysisTemplate

from .indicators.absorption.config import AbsorptionConfig
from .indicators.large_trades.config import LargeTradeConfig
from .indicators.liquidity.config import HeatmapConfig
from .indicators.svi.config import SVIConfig
from .indicators.volume_profile.config import VolumeProfileConfig


class FeedMode(str, Enum):
    SYNTHETIC = "synthetic"
    REPLAY = "replay"
    NATS = "nats"


class OptionsProvider(str, Enum):
    """Options data provider selection."""

    RITHMIC = "rithmic"  # CME GC options (real-time, compute greeks)
    CBOE = "cboe"  # CBOE index chains (SPX->ES, NDX->NQ; delayed, provides greeks) — WP7b


class RecordingMode(str, Enum):
    """Recording mode for MBO/MBP data capture."""

    FULL = "full"  # Always record MBO (highest fidelity)
    MBP_ONLY = "mbp"  # Only MBP (lowest bandwidth)


class AIProviderChoice(str, Enum):
    CLAUDE = "claude"
    DEEPSEEK = "deepseek"
    GROK = "grok"
    GEMINI = "gemini"
    OPENROUTER = "openrouter"
    ALIBABA = "alibaba"  # Alibaba Cloud Model Studio (Bailian/DashScope) — Qwen-direct


class LogFormat(str, Enum):
    JSON = "json"
    CONSOLE = "console"


class DeltaReturnsMode(str, Enum):
    BOTH = "both"
    POINTS = "points"
    PCT = "pct"


# ── Sub-configs (embedded) ──────────────────────────────────────────────────


class WebSocketAuthConfig(BaseSettings):
    """Single-user WebSocket session-login auth (Phase 3).

    ``passphrase_hash`` and ``secret`` MUST both be set or the WebSocket server
    refuses to start (fail-closed). ``passphrase_hash`` is a scrypt hash from
    ``booksmart.websocket.auth.hash_passphrase``; ``secret`` is the HMAC key
    that signs session tokens (use >= 32 random bytes). ``allowed_origins`` is a
    comma-separated Origin allowlist enforced at the handshake (empty = not
    enforced — configure it in production). When ``enabled`` is false the server
    does not start at all — for a backend-only deployment (Telegram pipeline, no
    frontend) that needs no WS auth secrets (env ``WS_AUTH_ENABLED``).
    """

    enabled: bool = True
    passphrase_hash: str = ""
    secret: str = ""
    allowed_origins: str = ""
    token_ttl_seconds: int = 12 * 3600

    model_config = {
        "env_prefix": "WS_AUTH_",
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }

    def origin_allowlist(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]


def _gc_options_spec():
    """Return the GC :class:`RithmicOptionsSpec` (lazy import avoids a cycle)."""
    from .products.gc import GC

    return GC.options


class OptionsConfig(BaseSettings):
    """Options analytics settings with provider switching."""

    # Provider selection (env: OPTIONS_PROVIDER)
    provider: OptionsProvider = OptionsProvider.RITHMIC

    # Options-analytics instrument label. Blank means "use the product default",
    # which main.py resolves from the active arm (rithmic -> rithmic_underlying,
    # cboe -> spec underlying_symbol). Env OPTIONS_SYMBOL still wins.
    symbol: str = ""
    fetch_interval_min: int = 20

    # Root symbol for the streaming Rithmic/NATS options subscription. The
    # connection and live discovery settings are a SEPARATE config,
    # RithmicOptionsConfig on the RITHMIC_ prefix; only the symbol lives here.
    rithmic_underlying: str = Field(
        default_factory=lambda: _gc_options_spec().underlying,
        validation_alias=AliasChoices("OPTIONS_RITHMIC_UNDERLYING", "RITHMIC_UNDERLYING"),
    )

    # Past this age a snapshot is tagged ``spot_source="stale"`` and the cycle is
    # SKIPPED rather than pricing GEX off a frozen spot. Threaded into the NATS
    # options feed config, so this is the single source of truth for both.
    spot_stale_seconds: float = 300.0

    model_config = {"env_prefix": "OPTIONS_"}


class AIConfig(BaseSettings):
    """AI provider settings."""

    default_provider: AIProviderChoice = AIProviderChoice.DEEPSEEK
    anthropic_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("ANTHROPIC_API_KEY", "AI_ANTHROPIC_API_KEY"),
    )
    deepseek_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("DEEPSEEK_API_KEY", "AI_DEEPSEEK_API_KEY"),
    )
    grok_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("GROK_API_KEY", "AI_GROK_API_KEY"),
    )
    gemini_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("GEMINI_API_KEY", "AI_GEMINI_API_KEY"),
    )
    openrouter_api_key: str = Field(
        default="",
        validation_alias=AliasChoices("OPENROUTER_API_KEY", "AI_OPENROUTER_API_KEY"),
    )
    # Alibaba Cloud Model Studio (Bailian/DashScope) — Qwen-direct. Unlike the
    # other providers, the base URL MUST be configurable: the operator's models
    # are served from a private MaaS workspace host, not a public fixed URL.
    alibaba_api_key: str = Field(
        default="",
        validation_alias=AliasChoices(
            "ALIBABA_API_KEY",
            "AI_ALIBABA_API_KEY",
            "DASHSCOPE_API_KEY",  # canonical Alibaba env name
        ),
    )
    alibaba_base_url: str = Field(
        default="https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
        validation_alias=AliasChoices(
            "ALIBABA_BASE_URL",
            "AI_ALIBABA_BASE_URL",
            "DASHSCOPE_BASE_URL",
        ),
    )
    # Sends a cache_control marker on the system-prompt prefix. Always-on is safe
    # because the server ignores it under ~1024 tokens; hits bill at ~10% and are
    # reported back in usage.
    alibaba_explicit_cache: bool = True

    # Macro (signal-pipeline upstream context) — DeepSeek
    macro_provider: str = "deepseek"
    macro_model: str = "deepseek-v4-pro"

    # Micro (signal generation) — promoted specialist-live route
    micro_provider: str = "deepseek"
    micro_model: str = "deepseek-v4-pro"

    # Market brief — primary provider/model used by the brief pipeline.
    # Decoupled from macro_* so brief generation can run independently of
    # the signal pipeline's macro stage. Defaults to DeepSeek v4-pro.
    brief_provider: str = "deepseek"
    brief_model: str = "deepseek-v4-pro"

    # Per-task fallback model lists (comma-separated OpenRouter slugs, tried in
    # order after the primary model). Empty = no extra model fallbacks.
    brief_fallback_models: str = ""
    micro_fallback_models: str = "qwen3.7-plus@alibaba"

    # Veto (pre-trade adversarial check). Empty provider/model => inherit the
    # micro provider/model (historical behaviour); the defaults pin the veto to
    # DeepSeek so a micro-model switch does not silently move the veto too.
    veto_provider: str = "deepseek"
    veto_model: str = "deepseek-v4-pro"
    veto_fallback_models: str = ""

    # Per-task reasoning effort (OpenRouter unified scale:
    # minimal|low|medium|high|xhigh, or "none" to disable; empty = model default).
    brief_reasoning_effort: str = "high"
    micro_reasoning_effort: str = "none"
    veto_reasoning_effort: str = "none"

    # Phase 3: Multi-pass generation. The veto is downgrade-only: a fired veto
    # caps the signal's tier one step (HIGH→MEDIUM→LOW) and still emits — it
    # never blocks. Disable to skip the pass entirely.
    signal_veto_enabled: bool = True      # Pre-trade veto pass for LONG/SHORT signals

    # Gates ONLY the Telegram broadcast: LOW-tier signals are generated, saved and
    # published to the event bus and websocket either way. Dark so the exploratory
    # tier opens for a measurement window rather than on deploy.
    broadcast_low_signals: bool = False   # env: AI_BROADCAST_LOW_SIGNALS

    signal_interval_seconds: int = 600  # env: AI_SIGNAL_INTERVAL_SECONDS

    # A SECOND AIOrchestrator on its own timer and EventBus, writing to staging
    # tables and posting to the staging thread only. It reads prod's CACHED
    # canonical brief, so it costs no macro call. Off ⇒ prod path byte-identical.
    signal_shadow_enabled: bool = False  # env: AI_SIGNAL_SHADOW_ENABLED
    signal_shadow_interval_seconds: int = 300  # env: AI_SIGNAL_SHADOW_INTERVAL_SECONDS
    signal_dedup_window_minutes: int = 10  # env: AI_SIGNAL_DEDUP_WINDOW_MINUTES
    signal_shadow_cooldown_minutes: int = 30  # env: AI_SIGNAL_SHADOW_COOLDOWN_MINUTES

    # Per-indicator specialists → deterministic fusion → the SOLE production bias,
    # feeding both the hourly brief and every 10-min signal slot. The startup slug
    # probe is FATAL for that reason: there is no second bias source.
    specialist_model: str = "deepseek-v4-flash"  # env: AI_SPECIALIST_MODEL

    # OFF by operator ruling 2026-07-30: signals must not require an LLM and every
    # specialist cycle is one by construction. There is NO mechanical replacement,
    # so the lane is simply dark. docs/mech-sprint-implementation-plan.md §1.3.
    specialist_enabled: bool = False  # env: AI_SPECIALIST_ENABLED
    # Fallback entries may use model@provider when they cross providers.
    specialist_fallback_models: str = (
        "nvidia/nemotron-3-super-120b-a12b:free@openrouter,"
        "deepseek/deepseek-v4-flash:free@openrouter"
    )  # env: AI_SPECIALIST_FALLBACK_MODELS
    specialist_provider: str = "deepseek"  # env: AI_SPECIALIST_PROVIDER
    specialist_timeout_seconds: int = 110  # Just under the provider httpx 120s timeout
    specialist_concurrency: int = 8        # asyncio.Semaphore bound on the fan-out (headroom over the 6-key roster)
    specialist_refresh_seconds: int = 300  # Panel staleness / on-change short-circuit window
    specialist_reasoning_effort: str = "medium"  # env: AI_SPECIALIST_REASONING_EFFORT

    # Specialist historical-context lane (P8, dark by default). When enabled, each
    # wave-1 specialist receives a budgeted, fail-open <historical_context> block
    # sourced from booksmart_data (today + prior N sessions).
    specialist_history_enabled: bool = False  # env: AI_SPECIALIST_HISTORY_ENABLED
    specialist_history_sessions: int = 5       # env: AI_SPECIALIST_HISTORY_SESSIONS

    # Canonical brief refresh cadence (event-driven bias tracking)
    brief_refresh_safety_minutes: int = 45  # Staleness backstop only; failure-retry is event-driven via the bias tracker
    bias_flip_rebroadcast_debounce_minutes: int = 5  # Min gap between bias-flip-triggered brief re-broadcasts
    bias_flip_confirmation_cycles: int = 3  # Consecutive signal cycles a bias trigger must stay true before it fires

    # ── Anticipatory signal-pipeline sprint flags (dark by default) ──────────
    # PRICE-REGIME (Phase A): decisions 9-13, signal-pipeline-anticipatory-sprint-plan.
    # CO-REQ at flip: BARS_LOOKBACK_HOURS=25, or the 24h window renders n/a.
    price_regime_enabled: bool = False  # env: AI_PRICE_REGIME_ENABLED

    # VOL-REGIME: per-window RANGE classifier (QUIET / ELEVATED / EXPANDED) on the
    # same get_state path as price_regime above, fed by BarRangeProvider. Same
    # co-req at flip: BARS_LOOKBACK_HOURS=25.
    vol_regime_enabled: bool = False  # env: AI_VOL_REGIME_ENABLED

    # REGIME-TRANSITION detector: tasks/regime-transitions-build-sheet.md §1.6. The
    # four knobs below are operator-tunable ONLY on planning-session instruction;
    # the monitored window set and the weights are code constants, not settings.
    regime_transition_enabled: bool = False  # env: AI_REGIME_TRANSITION_ENABLED
    regime_transition_confirm_minutes: int = 3  # env: AI_REGIME_TRANSITION_CONFIRM_MINUTES
    regime_transition_cooldown_seconds: int = 600  # env: AI_REGIME_TRANSITION_COOLDOWN_SECONDS
    regime_watch_max_per_hour: int = 4  # env: AI_REGIME_WATCH_MAX_PER_HOUR
    regime_transition_align_decay_minutes: int = 30  # env: AI_REGIME_TRANSITION_ALIGN_DECAY_MINUTES

    # ARMED_SETUP (Phase 1 / P1): non-executable Telegram advisory emitted once at
    # a DirectionalWatch arm-edge, built from the brief's primary_p / alternatives
    # / invalidation. Dark ⇒ payload never stashed, nothing broadcast.
    armed_setup_enabled: bool = False  # env: AI_ARMED_SETUP_ENABLED
    armed_setup_min_p: float = 0.55  # env: AI_ARMED_SETUP_MIN_P (primary_p floor)

    # HuntDirective (P2): a <hunt_directive> block spliced into the signal prompt
    # while a DirectionalWatch is armed. It permits a LOW-tier emission in the ARMED
    # DIRECTION ONLY, with every GATE intact. Dark ⇒ prompt byte-identical.
    hunt_directive_enabled: bool = False  # env: AI_HUNT_DIRECTIVE_ENABLED

    # VALUE_REJECT (P4): VAH/VAL as ephemeral value edges in the level-reaction
    # monitor. NO code regime-gate, by decision 6 of the anticipatory sprint plan:
    # the SVI flow_regime rides the terminal as context and the prompts judge it.
    value_reject_enabled: bool = False  # env: AI_VALUE_REJECT_ENABLED

    # Mech sprint 4a: the directive votes on the six ``mech_dimensions`` reads of
    # ctx instead of the LLM panel's findings. The classifiers run and log per-key
    # parity EITHER WAY, which is how the switch earns its evidence while live.
    mech_dimensions_enabled: bool = False  # env: AI_MECH_DIMENSIONS_ENABLED

    # Mech sprint 4b: the directive PRODUCES the candidate and the micro LLM call is
    # skipped, prompt build included. It is the LAST LLM call on the signal path, so
    # this is the switch the no-LLM close turns on.
    mech_candidate_enabled: bool = False  # env: AI_MECH_CANDIDATE_ENABLED

    # Reversal-against-position surfacing (P5). An emitted opposing signal
    # INVALIDATES the prior ACTIVE one in BookSmart's LEDGER only: no broker close,
    # no hard block. Decision 5, signal-pipeline-sprint-review-guide.md:219.
    reversal_surfacing_enabled: bool = False  # env: AI_REVERSAL_SURFACING_ENABLED

    # EMERGING flow advisory. This flag does NOTHING on its own since M1 (operator
    # ruling 2026-08-17); it is half of a single rollback switch with the flag below,
    # and that switch is PRODUCTION, not shadow. D435.
    flow_emerging_enabled: bool = False  # env: AI_FLOW_EMERGING_ENABLED

    # The other half. BOTH ON is the ROLLBACK HATCH and its only remaining purpose:
    # the setting at which F1 is a measured no-op against pre-F1 counting. NOT an
    # A/B lever any more, and flipping it changes the live prompt surface. D435.
    flow_emerging_counts_lone_leg: bool = False  # env: AI_FLOW_EMERGING_COUNTS_LONE_LEG

    # Which engine authors the fused BIAS brief: llm | shadow | mech | mech_shadow
    # (tasks/mech-directive-build-sheet.md §1.9). Default moved shadow -> mech on
    # 2026-07-30, no-LLM ruling; pairs with the ATR plan, mech sprint plan §1.3-1.4.
    brief_mode: str = "mech"  # env: AI_BRIEF_MODE

    # Legacy / fallback
    model_signals: str = "deepseek-v4-pro"
    model_briefs: str = "deepseek-v4-pro"

    model_config = {"env_prefix": "AI_"}

    @field_validator("brief_mode")
    @classmethod
    def _validate_brief_mode(cls, v: str) -> str:
        allowed = {"llm", "shadow", "mech_shadow", "mech"}
        if v not in allowed:
            raise ValueError(
                f"AI_BRIEF_MODE must be one of {sorted(allowed)}, got {v!r}"
            )
        return v

    @model_validator(mode="after")
    def _validate_mech_combination(self) -> "AIConfig":
        """Refuse the mech flag combinations that stamp LLM output as mechanical.

        The three mech switches are set independently by env, no use site can see
        the others, and a bad combination fails SILENTLY: signals labelled
        ``provider='mech'`` that an LLM actually decided. Both rules below guard
        that one failure, and construction is the only place to catch it before an
        emission. Provenance stamping in ``_build_mech_candidate`` is the runtime
        backstop; this is the check that stops the container starting.

        Raises:
            ValueError: if ``mech_candidate_enabled`` is set without a mech
                ``brief_mode`` or without ``mech_dimensions_enabled``.
        """
        if not self.mech_candidate_enabled:
            return self
        if self.brief_mode not in {"mech", "mech_shadow"}:
            raise ValueError(
                "AI_MECH_CANDIDATE_ENABLED requires AI_BRIEF_MODE in "
                f"{{mech, mech_shadow}}, got {self.brief_mode!r}. In "
                f"{self.brief_mode!r} the synthesizer's directive is withheld and "
                "the BRAIN LLM writes the <brief_directive> the candidate would "
                "then be built from — a signal an LLM decided, stamped 'mech', "
                "with the micro skipped and the veto retired."
            )
        if not self.mech_dimensions_enabled:
            raise ValueError(
                "AI_MECH_CANDIDATE_ENABLED requires AI_MECH_DIMENSIONS_ENABLED. "
                "Without it the directive is mechanical only in its RULES: every "
                "rule is a predicate over the LLM panel's findings, so the "
                "candidate's direction and conviction still come from the model "
                "chain the switch claims to have removed."
            )
        return self


class TelegramConfig(BaseSettings):
    """Telegram bot and topic-thread settings for supergroup."""

    bot_token: str = ""
    # Empty, NOT a hardcoded group, so a missing env fails CLOSED rather than
    # alerting into a group the operator has left: D65, ~2.1h of misdelivery. The
    # WATCHDOG is the only consumer; the pipeline reads the profile.
    group_id: str = ""
    # Data channels
    liquidity_thread_id: int = 1037
    key_levels_thread_id: int = 2350
    svi_thread_id: int = Field(
        default=1035,
        validation_alias=AliasChoices(
            "TELEGRAM_SVI_THREAD_ID",
            "TELEGRAM_VPIN_THREAD_ID",
        ),
    )
    signals_thread_id: int = 4
    delta_thread_id: int = 1041
    liquidity_marker_thread_id: int = Field(
        default=11249,
        validation_alias=AliasChoices(
            "TELEGRAM_LIQUIDITY_MARKER_THREAD_ID",
            "TELEGRAM_STACKPULL_THREAD_ID",
        ),
    )
    hedging_thread_id: int = 1046
    # 0DTE hedging-pressure thread. Default 0 means disabled — the 0DTE post is
    # skipped entirely until TELEGRAM_HEDGING_0DTE_THREAD_ID is set in the env.
    hedging_0dte_thread_id: int = 0
    # Shadow "staging" signals thread. 0 disables: broadcast_signal_staging
    # suppresses until the env id is set. It fails TWICE - the id is unset and the
    # category is absent from every profile whitelist, so no such topic exists.
    signals_staging_thread_id: int = 0
    large_trades_thread_id: int = 1039
    absorption_thread_id: int = 1050
    # Legacy channels
    monitoring_thread_id: int = 1
    uoa_thread_id: int = 2
    briefs_thread_id: int = 3
    news_thread_id: int = 2353
    # Runtime input defaults
    delta_returns_mode: DeltaReturnsMode = DeltaReturnsMode.BOTH

    model_config = {
        "env_prefix": "TELEGRAM_",
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }


# ── Root Config ─────────────────────────────────────────────────────────────


class Settings(BaseSettings):
    """Root application settings. Loads from .env file and environment."""

    # Centralized data root — all recordings, logs, caches go here
    data_root: str = "D:/booksmart-data"

    feed_mode: FeedMode = FeedMode.NATS
    replay_file: str = ""
    replay_speed: float = 1.0  # 0=instant, 1=real-time, 10=10x faster
    replay_loop: bool = False  # Loop replay indefinitely

    # Logging
    log_level: str = "INFO"
    log_format: LogFormat = LogFormat.JSON

    database_url: str = "postgresql+asyncpg://booksmart:password@localhost:5432/booksmart"

    # Live capture recorder
    recorder_enabled: bool = True
    recorder_flush_rows: int = 500
    recorder_flush_interval_ms: int = 1000
    recorder_queue_max_rows: int = 50_000
    recorder_mbp_sample_seconds: int = 1
    # MBP snapshots are unconsumed (AG-10): capture only when explicitly enabled.
    recorder_mbp_enabled: bool = False
    seed_timeout_seconds: int = 120
    # D291: at 8 the SVI bucket target was met in 58.8% of ES windows and 74.0%
    # of NQ ones; 16 moves those to 77.9% and 87.8%, and the curve is flat past
    # about 24 because the residual failures are windows with no rows at all.
    seed_delta_hours: int = 16
    retention_trades_days: int = 730
    # OD-2 (WP5 / migration 0020). These MUST track the migration's own policies,
    # because the weekly reconcile job reads them from here. trades and
    # options_trades stay 730d: shrinking a corpus is irreversible (OPERATOR-TODO §B).
    retention_bbo_days: int = 90
    retention_mbp_days: int = 90
    retention_options_trades_days: int = 730
    retention_indicator_events_days: int = 365
    retention_delta_metrics_days: int = 120
    retention_session_cvd_days: int = 30
    retention_svi_metrics_days: int = 30
    retention_options_strike_days: int = 90
    retention_staging_days: int = 90
    retention_attempt_blob_days: int = 180
    # A-D30: the heatmap column store is the only firehose-rate BYTEA table, so
    # it gets its own short retention rather than sharing the depth window.
    retention_heatmap_days: int = 7
    # D428. Was 2.0, below this database's measured 3.49 GB/day, so the rate alarm
    # fired continuously on a healthy system. 12.0 has margin against both brackets
    # D428 records. A coarse anomaly floor, NOT the capacity alarm, which is D422.
    db_growth_warn_gb_per_day: float = 12.0

    # The episode log's circuit breaker (P2.4). ON by default BY DESIGN: the layer
    # publishes nothing and reaches no delivery path, and a breaker that ships off
    # produces no evidence. Not recorder_enabled, which drops the tape. DE-24.
    episode_log_enabled: bool = True

    # The bias ledger's emission breaker (P4). OFF at merge, the opposite default to
    # the flag above and for the opposite reason: this is the first thing in the
    # redesign that would reach a trader. Home still open as DE-24; D390.
    episode_emission_enabled: bool = False

    # Heatmap column store (Part A). Off everywhere until A4 step 5 turns it on
    # for one product; the read cap bounds a single history reply, not the table.
    heatmap_store_enabled: bool = False
    heatmap_store_max_read_bytes: int = 8_388_608

    # The live column tail (Phase 2, D345). Two settings rather than one because
    # cadence and audience are different questions: folding them would let the POC's
    # 50 ms interval change what the STORE writes. D23 is the cost argument.
    heatmap_sample_interval_ms: int = 1000
    heatmap_live_enabled: bool = False

    # Book re-seed lever (Part C). The delay is the bridge's gap between the
    # unsubscribe and resubscribe frames and decides whether the lever works at all:
    # D279 puts the threshold inside (0, 100] ms. A setting, so it moves on recreate.
    book_reseed_enabled: bool = True
    book_reseed_wait_seconds: float = 5.0
    book_reseed_timeout_seconds: float = 30.0
    book_reseed_delay_ms: int = 500

    # The volume-crossover roll gate, staged per service in docker-compose.yml.
    # False rather than True on purpose: an armed gate can MOVE THE TRADED CONTRACT,
    # so a product with no compose line ends up inert. RITHMIC_CONTRACT_OVERRIDE wins.
    roll_gate_enabled: bool = False

    # Sub-configs are loaded separately to respect their prefixes
    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}

    @property
    def recordings_dir(self) -> Path:
        """Directory for JSONL recordings."""
        return Path(self.data_root) / "recordings"

    @property
    def logs_dir(self) -> Path:
        """Directory for application logs."""
        return Path(self.data_root) / "logs"

    @property
    def options_chains_dir(self) -> Path:
        """Directory holding the last options chain each contract discovered.

        Lives under the data root rather than in the repo because it is state
        the running system produces, and because the data root is already the
        mounted volume that survives a container recreate.
        """
        return Path(self.data_root) / "options_chains"

    def ensure_data_dirs(self) -> None:
        """Create all data subdirectories if they don't exist."""
        for subdir in [self.recordings_dir, self.logs_dir, self.options_chains_dir]:
            subdir.mkdir(parents=True, exist_ok=True)


def load_config() -> Settings:
    """Load the root configuration from environment / .env file."""
    return Settings()


def load_options_config() -> OptionsConfig:
    return OptionsConfig()


def load_ai_config() -> AIConfig:
    return AIConfig()


def load_telegram_config() -> TelegramConfig:
    return TelegramConfig()


def load_ws_auth_config() -> WebSocketAuthConfig:
    return WebSocketAuthConfig()


# ── Three-tier precedence helper: env var > template section > dataclass default ──
# A ``None`` at either of the first two tiers means UNSET, not "set to null", so an
# omitted template key falls through. tests/fixtures/golden_config_gc.json pins that.


def _pick(settings, template_section, defaults, name: str):
    if settings is not None:
        env_val = getattr(settings, name, None)
        if env_val is not None:
            return env_val
    if template_section is not None:
        tmpl_val = getattr(template_section, name, None)
        if tmpl_val is not None:
            return tmpl_val
    return getattr(defaults, name)


class LargeTradeSettings(BaseSettings):
    threshold_contracts: int | None = None
    recent_alert_limit: int | None = None
    followthrough_1m_threshold: int | None = None
    followthrough_5m_threshold: int | None = None
    followthrough_1m_window_seconds: float | None = None
    followthrough_5m_window_seconds: float | None = None

    model_config = {"env_prefix": "LARGE_TRADE_", "env_file": ".env", "extra": "ignore"}


def load_large_trade_config(template: "AnalysisTemplate | None" = None) -> LargeTradeConfig:
    settings = LargeTradeSettings()
    defaults = LargeTradeConfig()
    section = getattr(template, "large_trades", None)
    return LargeTradeConfig(
        **{
            f.name: _pick(settings, section, defaults, f.name)
            for f in defaults.__dataclass_fields__.values()
        }
    )


class HeatmapSettings(BaseSettings):
    marker_threshold: int | None = None
    comparison_window_seconds: float | None = None
    sub_comparison_seconds: float | None = None
    min_persistence_frames: int | None = None
    membership_smooth_frames: int | None = None
    level_removed_hysteresis: int | None = None
    absorption_match_grace_refreshes: int | None = None
    s1_flip_min_volume: int | None = None
    acceptance_max_beyond_ticks: int | None = None
    verified_band_dollars: float | None = None
    tier_min_block_age_s: float | None = None
    tier_min_t1_distance_ticks: int | None = None
    tier_front_run_ticks: int | None = None
    distance_clip_dollars: float | None = None
    top_n_per_side: int | None = None
    hilo_enabled: bool | None = None
    hilo_session_days: int | None = None
    hilo_daily_days: int | None = None
    hilo_weekly_weeks: int | None = None
    hilo_monthly_months: int | None = None

    model_config = {"env_prefix": "HEATMAP_", "env_file": ".env", "extra": "ignore"}


def load_heatmap_config(
    template: "AnalysisTemplate | None" = None, *, tick_size: float | None = None
) -> HeatmapConfig:
    """Build the GC-tunable heatmap config; ``tick_size`` (an instrument fact, never
    template-fed) is injected from the active ProductSpec and OVERWRITES the 0.10
    dataclass default so ES/NQ (0.25) bin/tier/distance in the right units. Omitted
    (tests/tooling) keeps the GC default → byte-identical."""
    settings = HeatmapSettings()
    defaults = HeatmapConfig()
    section = getattr(template, "heatmap", None)
    resolved = {
        f.name: _pick(settings, section, defaults, f.name)
        for f in defaults.__dataclass_fields__.values()
    }
    if tick_size is not None:
        resolved["tick_size"] = tick_size
    return HeatmapConfig(**resolved)


class AbsorptionSettings(BaseSettings):
    sweep_min_volume: int | None = None
    sweep_ratio_threshold: float | None = None
    trigger_volume: int | None = None
    confirmation_window_ms: int | None = None
    hold_band_ticks: float | None = None
    break_band_ticks: float | None = None
    min_one_sided_ratio: float | None = None

    model_config = {"env_prefix": "ABSORPTION_", "env_file": ".env", "extra": "ignore"}


def load_absorption_config(
    template: "AnalysisTemplate | None" = None, *, tick_size: float | None = None
) -> AbsorptionConfig:
    """Build the absorption config; ``tick_size`` (an instrument fact, never
    template-fed) is injected from the active ProductSpec and OVERWRITES the 0.10
    dataclass default so ES/NQ (0.25) size displacement bands correctly. Omitted
    (tests/tooling) keeps the GC default → byte-identical."""
    settings = AbsorptionSettings()
    defaults = AbsorptionConfig()
    section = getattr(template, "absorption", None)
    resolved = {
        f.name: _pick(settings, section, defaults, f.name)
        for f in defaults.__dataclass_fields__.values()
    }
    if tick_size is not None:
        resolved["tick_size"] = tick_size
    return AbsorptionConfig(**resolved)


def load_flow_absorption_config(template: "AnalysisTemplate | None" = None) -> FlowAbsorptionConfig:
    """Flow-absorption config: template section > dataclass default (no env tier).

    Constructed bare at the FlowAbsorption wiring today; the template feeds its
    thresholds. The dataclass defaults are already the GC values.
    """
    from .indicators.absorption.config import FlowAbsorptionConfig

    defaults = FlowAbsorptionConfig()
    section = getattr(template, "flow_absorption", None)
    return FlowAbsorptionConfig(
        **{
            f.name: _pick(None, section, defaults, f.name)
            for f in defaults.__dataclass_fields__.values()
        }
    )


def load_episodes_config(template: "AnalysisTemplate | None" = None) -> "LedgerConfig":
    """Bias-ledger priors: template section > dataclass default (no env tier).

    No env tier on purpose. These are priors that P5's scorer is expected to
    fit per product, and the template is the per-product mechanism; an env var
    would put one value across all three products and be invisible to the fit.
    The breaker that DOES need an env var is `episode_emission_enabled`, which
    is a Settings field for exactly that reason.
    """
    from .episodes.ledger import LedgerConfig

    defaults = LedgerConfig()
    section = getattr(template, "episodes", None)
    return LedgerConfig(
        **{
            f.name: _pick(None, section, defaults, f.name)
            for f in defaults.__dataclass_fields__.values()
        }
    )


def load_concentration_config(
    template: "AnalysisTemplate | None" = None,
    *,
    price_anchor: str,
    close_on_opposite: bool,
    tick_size: float | None = None,
) -> ConcentrationConfig:
    """Meta-order ConcentrationConfig: template section > dataclass default.

    ``tick_size`` (instrument fact) is injected from the active ProductSpec and
    OVERWRITES the 0.10 dataclass default so ES/NQ (0.25) cluster tolerance is
    correct; omitted (tests/tooling) keeps the GC default → byte-identical. The
    per-site ``price_anchor`` / ``close_on_opposite`` args are NOT template-fed —
    the caller supplies them, preserved verbatim.
    """
    from .indicators.concentration import ConcentrationConfig

    defaults = ConcentrationConfig()
    section = getattr(template, "concentration", None)
    kwargs = {
        f.name: _pick(None, section, defaults, f.name)
        for f in defaults.__dataclass_fields__.values()
        if f.name not in ("price_anchor", "close_on_opposite", "tick_size")
    }
    if tick_size is not None:
        kwargs["tick_size"] = tick_size
    return ConcentrationConfig(
        price_anchor=price_anchor, close_on_opposite=close_on_opposite, **kwargs
    )


class SVISettings(BaseSettings):
    bucket_volume: int | None = None
    short_window: int | None = None
    long_window: int | None = None
    snr_window: int | None = None
    warm_up_buckets: int | None = None
    cooldown_seconds: int | None = None
    regime_pressure_threshold: float | None = None
    regime_snr_threshold: float | None = None
    snr_drift_threshold: float | None = None
    neutral_threshold: float | None = None
    chop_threshold: float | None = None
    divergence_threshold: float | None = None
    divergence_min_price_move: float | None = None
    divergence_vol_scale: float | None = None
    directional_min_buckets: int | None = None
    confirmation_buckets_escalation: int | None = None
    confirmation_buckets_default: int | None = None
    persistence_chop_threshold: float | None = None

    model_config = {"env_prefix": "SVI_", "env_file": ".env", "extra": "ignore"}


def load_svi_config(template: "AnalysisTemplate | None" = None) -> SVIConfig:
    settings = SVISettings()
    defaults = SVIConfig()
    section = getattr(template, "svi", None)
    return SVIConfig(
        **{
            f.name: _pick(settings, section, defaults, f.name)
            for f in defaults.__dataclass_fields__.values()
        }
    )


class VolumeProfileSettings(BaseSettings):
    value_area_pct: float | None = None
    max_hvns: int | None = None
    hvn_prominence_pct: float | None = None
    lvn_max_pct: float | None = None
    naked_poc_lookback_sessions: int | None = None
    developing_va_enabled: bool | None = None
    developing_window_minutes: int | None = None
    developing_slice_minutes: int | None = None
    developing_min_coverage_minutes: int | None = None
    min_occupied_bins: int | None = None
    cluster_ticks: int | None = None

    model_config = {"env_prefix": "VOLUME_PROFILE_", "env_file": ".env", "extra": "ignore"}


def load_volume_profile_config(
    template: "AnalysisTemplate | None" = None,
) -> VolumeProfileConfig:
    settings = VolumeProfileSettings()
    defaults = VolumeProfileConfig()
    section = getattr(template, "volume_profile", None)
    merged = {
        f.name: _pick(settings, section, defaults, f.name)
        for f in defaults.__dataclass_fields__.values()
    }
    # Below one tick is two wrong answers at once: owns_bin_size tests for None so 0
    # claims a width, while from_heatmap_config reads `0 or cluster_ticks` and
    # borrows one. The unreachable None arm is a KEPT surviving mutant. D272, D268.
    ticks = merged.get("cluster_ticks")
    if ticks is not None and ticks < 1:
        raise ValueError(
            f"volume_profile cluster_ticks must be at least 1 tick, got {ticks}; "
            "the borrow is asked for in code, not in a template, by passing "
            "VolumeProfileConfig(cluster_ticks=None) to from_heatmap_config"
        )
    return VolumeProfileConfig(**merged)

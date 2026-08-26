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

    # Root symbol passed into the streaming Rithmic/NATS options subscription.
    # Connection details and live discovery/filter settings are loaded
    # separately from RithmicOptionsConfig via RITHMIC_* env vars. Spec-derived
    # default (env OPTIONS_RITHMIC_UNDERLYING / RITHMIC_UNDERLYING still wins).
    rithmic_underlying: str = Field(
        default_factory=lambda: _gc_options_spec().underlying,
        validation_alias=AliasChoices("OPTIONS_RITHMIC_UNDERLYING", "RITHMIC_UNDERLYING"),
    )

    # Spot-price staleness window (seconds). A snapshot built from a spot older
    # than this is tagged ``spot_source="stale"`` and the pipeline skips the
    # cycle instead of pricing GEX off a frozen spot. Single source of truth,
    # threaded into the NATS options feed config (env OPTIONS_SPOT_STALE_SECONDS
    # via the OPTIONS_ prefix).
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
    # Alibaba explicit context cache (prompt cache). When on, the provider sends
    # a cache_control marker on the system-prompt prefix; the server ignores it
    # for prefixes under ~1024 tokens, so always-on is safe. Hits are billed at
    # ~10% and reported back in usage.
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

    # LOW-tier signals are always generated, saved, and published (event bus /
    # websocket); this flag gates ONLY their Telegram broadcast. Ships dark
    # (False) so the exploratory tier can be switched on deliberately for a
    # measurement window without flooding the signals thread on deploy.
    broadcast_low_signals: bool = False   # env: AI_BROADCAST_LOW_SIGNALS

    signal_interval_seconds: int = 600  # env: AI_SIGNAL_INTERVAL_SECONDS

    # Shadow "staging" signal pipeline. Master flag ships dark (False): when off,
    # nothing is constructed and the prod signal path is byte-identical. When on,
    # a second AIOrchestrator runs on its own timer + EventBus, writes to staging
    # SQLite tables, reads prod's cached canonical brief (zero macro cost), and
    # posts to the staging Telegram thread only. Prod and staging both use plain
    # same-direction cooldowns, with direction flips and tier escalations allowed.
    signal_shadow_enabled: bool = False  # env: AI_SIGNAL_SHADOW_ENABLED
    signal_shadow_interval_seconds: int = 300  # env: AI_SIGNAL_SHADOW_INTERVAL_SECONDS
    signal_dedup_window_minutes: int = 10  # env: AI_SIGNAL_DEDUP_WINDOW_MINUTES
    signal_shadow_cooldown_minutes: int = 30  # env: AI_SIGNAL_SHADOW_COOLDOWN_MINUTES

    # Specialist runtime (per-indicator AI specialists → deterministic fusion →
    # the SOLE production brief + signal path). The specialist-fused workflow is
    # always on: the fused panel feeds BOTH macro (the hourly brief) and micro
    # (every 10-min signal slot). The startup probe surfaces a bad slug
    # immediately and is FATAL (the fused brief is the sole production bias
    # source for both macro and micro).
    specialist_model: str = "deepseek-v4-flash"  # env: AI_SPECIALIST_MODEL

    # Master switch for the specialist lane, OFF by operator ruling 2026-07-30:
    # specialists must not require an LLM, and every specialist cycle is an LLM
    # call by construction. False makes _build_specialist_bias_cycle return None,
    # which both callers already treat as "no cycle this slot". There is NO
    # mechanical replacement — the lane is simply dark until the mechanization
    # sprint builds one. Set AI_SPECIALIST_ENABLED=true to restore it.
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
    # PRICE-REGIME (Phase A): per-window displacement classifier + 12h/24h
    # returns-only windows surfaced into macro+micro context. Dark ⇒ get_state /
    # DeltaUpdate / prompts byte-identical. Co-req at flip: BARS_LOOKBACK_HOURS=25
    # (24h returns need BarSeries.maxlen >= 1440; below that 24h renders n/a).
    price_regime_enabled: bool = False  # env: AI_PRICE_REGIME_ENABLED

    # VOL-REGIME (2026-07-11): per-window RANGE classifier (QUIET / ELEVATED /
    # EXPANDED) on the same get_state context path, fed by BarRangeProvider.
    # Dark ⇒ get_state / DeltaUpdate / prompts byte-identical. Same co-req at
    # flip: BARS_LOOKBACK_HOURS=25 (24h range needs BarSeries.maxlen >= 1440).
    vol_regime_enabled: bool = False  # env: AI_VOL_REGIME_ENABLED

    # REGIME-TRANSITION detector (Plan 2, tasks/regime-transitions-build-sheet.md):
    # streak-confirmed price/vol label transitions on 15m/30m/1h, conjunction-graded
    # Watching advisories + TRANSITION_ALIGN emission-score row. Dark ⇒ the minute
    # loop never calls the detector; no events, no advisories, no rows. The K /
    # cooldown / decay knobs below are operator-tunable ONLY on planning-session
    # instruction (§1.6) — the monitored window set and weights are code constants.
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

    # HuntDirective (Phase 2 / P2): a <hunt_directive> priming block spliced into
    # the signal prompt while a DirectionalWatch is armed, instructing the micro to
    # score the armed-direction entry each cycle and permitting a LOW-tier emission
    # in the armed direction ONLY (all GATEs intact; opposing-flip / TTL disarms).
    # Dark ⇒ no kwarg passed, signal prompt byte-identical.
    hunt_directive_enabled: bool = False  # env: AI_HUNT_DIRECTIVE_ENABLED

    # VALUE_REJECT (Phase 3 / P4): VAH/VAL tracked as ephemeral value edges in the
    # level-reaction monitor. A value-edge hold/reject emits VALUE_REJECT_CONFIRMED
    # (feeds last_confirmation + the VALUE_REJECT trigger, carrying the SVI
    # flow_regime as context — no code regime-gate, per Decision 6); a value-edge
    # break emits VALUE_BREAK (data-collection only, excluded from last_confirmation
    # and the key-levels broadcast). Dark ⇒ no value pass, no terminal, the trigger
    # never fires; the plain NAKED_* path is byte-identical.
    value_reject_enabled: bool = False  # env: AI_VALUE_REJECT_ENABLED

    # Mechanical dimensions (mech sprint Phase 4a): the mech directive votes on the
    # six ``mech_dimensions`` classifications of ctx instead of the LLM panel's
    # findings. Off ⇒ the distilled SynthInputs are byte-identical to before; the
    # classifiers still run and their per-key parity against the LLM findings is
    # logged every cycle either way (verification concurrent with live).
    mech_dimensions_enabled: bool = False  # env: AI_MECH_DIMENSIONS_ENABLED

    # Mechanical candidate (mech sprint Phase 4b): the mech directive PRODUCES the
    # signal candidate and the micro LLM call is skipped entirely — prompt build
    # included. This is the last LLM call on the signal path, so leaving it running
    # would keep every LLM failure class alive in the Phase 7 close. Off ⇒ the micro
    # is the producer exactly as before.
    mech_candidate_enabled: bool = False  # env: AI_MECH_CANDIDATE_ENABLED

    # Reversal-against-position surfacing (Phase 4 / P5): while a directional
    # position is LIVE (its last target not yet hit), inject a compact
    # <active_position> FACT block into the signal prompt so the micro can weigh
    # an OPPOSING setup as DECISION SUPPORT under the reversal-bar discipline
    # (promoted into trader_expert.md, Decision 7). An emitted opposing signal is
    # LABELED reversal_against_position (Telegram prefix) and INVALIDATES the prior
    # opposite-side ACTIVE signal (status→INVALIDATED, surfaced via SignalUpdated;
    # Decision 5). Never auto-closes, never hard-blocks. Dark ⇒ no block injected,
    # no label, no invalidation; the signal prompt is byte-identical.
    reversal_surfacing_enabled: bool = False  # env: AI_REVERSAL_SURFACING_ENABLED

    # EMERGING flow advisory (Phase 5 / P3). This flag NO LONGER DOES ANYTHING ON
    # ITS OWN — M1, operator ruling 2026-08-17. It used to gate a render-only arm
    # that labelled a lone directional leg agreement="EMERGING" vote=0 without
    # changing what counted, which was Decision 8's A/B arm. F1 made that arm emit
    # nothing (a lone directional leg is claimed by COHERENT before the EMERGING
    # branch can label it), it was never enabled in production, and F1 itself ruled
    # the question the A/B existed to answer, so the arm is deleted and the EMERGING
    # branch is gated on the lone-leg demotion instead. The two flags are now one
    # switch: see flow_emerging_counts_lone_leg. WARNING — that switch is still a
    # PRODUCTION flag, not shadow-only: fuse_panel feeds the SOLE live bias path
    # (the hourly fused brief AND the panel injected into every 10-min micro
    # prompt), so flipping it changes the live prompt surface.
    flow_emerging_enabled: bool = False  # env: AI_FLOW_EMERGING_ENABLED

    # EMERGING lone-leg COUNTING split (go-live DP3): with flow_emerging_enabled,
    # gates the ONE counting change — demoting a LONE present directional leg from a
    # counted COHERENT +1 to the vote-0 EMERGING lean. Alone it is inert.
    # BOTH ON is the ROLLBACK HATCH, and that is now its only purpose: it is the
    # setting where F1 is a measured no-op against pre-F1 behaviour, so it is what to
    # flip if the counted ledger has to go back. Do NOT flip it expecting to collect
    # Decision-8 A/B evidence; that path is closed (M1) because the render-only arm
    # it needed no longer exists. reconstruct_emerging_ab_outcomes still parses old
    # rows and is not a live experiment.
    flow_emerging_counts_lone_leg: bool = False  # env: AI_FLOW_EMERGING_COUNTS_LONE_LEG

    # MECH DIRECTIVE (Plan 3, tasks/mech-directive-build-sheet.md §1.9): the mode
    # for the specialist-fused BIAS brief. "llm" = brain LLM authors the brief
    # (byte-identical to pre-plan). "shadow" (committed default) = the mechanical
    # synthesizer also runs and its directive is diffed against the canonical brain
    # brief into staging_mech_directives, but the brain stays canonical. "mech" =
    # the synthesizer's directive is canonical, the brain LLM is skipped.
    # "mech_shadow" = the synthesizer is canonical AND the brain runs as a shadowed
    # reference (cache=False) feeding the diff. With the Commit D mech_override seam
    # landed, mech/mech_shadow activate the override (synthesizer canonical, brain
    # skipped on the canonical path); mech_shadow adds the reference brain call.
    # Committed default moved "shadow" -> "mech" on 2026-07-30 by operator ruling:
    # signals must work with NO LLM. "mech" takes the brain off the canonical path
    # entirely (no shadow reference call either, unlike mech_shadow). The brain
    # supplied the trade plan, so this pairs with the ATR placeholder in
    # orchestrator._fill_mechanical_trade_plan; neither half is much use alone.
    # Set AI_BRIEF_MODE=shadow to put the brain back.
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

        Council #8. Each of the three mech switches removes one LLM dependency,
        and each was validated on its own — but they are set independently by
        env, and the bad combinations are one edit away from the live config and
        fail SILENTLY, producing signals labelled ``provider='mech'`` that an LLM
        actually decided. Refusing at construction is the only place this can be
        caught before it reaches an emission, because none of the three flags is
        visible from the others at their use sites (``mech_dimensions_enabled``
        is wired to the specialist orchestrator, ``mech_candidate_enabled`` to
        the prod one).

        Both rules guard the SAME failure: a candidate built by the mechanical
        rules from inputs an LLM supplied, emitted with the micro skipped and the
        veto retired. Provenance stamping (see ``_build_mech_candidate``) is the
        runtime backstop; this is the one that stops the container starting.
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
    # Empty, NOT a hardcoded group. This default has already misdelivered once:
    # on 2026-07-20 GC was recreated with this repo's compose but a STALE
    # `.env.prod` whose `TELEGRAM_GROUP_ID` was missing, so the watchdog fell
    # back to the old supergroup and alerted into a group the operator had
    # migrated away from for ~2.1h. It was noticed only because the NEW group's
    # Monitoring went quiet. A blank group makes that fail closed: the send is
    # skipped and logged as undeliverable instead of going somewhere unwatched.
    # The main pipeline does not read this at all — it takes its chat id from the
    # SessionProfile (`instance.delivery.chat_id`, main.py) — the watchdog is the
    # one consumer, because it is deliberately cross-product and env-driven.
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
    # Shadow "staging" signals thread (prod supergroup thread 78468). Default 0
    # means disabled — broadcast_signal_staging hard-suppresses until
    # TELEGRAM_SIGNALS_STAGING_THREAD_ID is set; the AI_SIGNAL_SHADOW_ENABLED
    # master flag still gates whether the shadow pipeline is built at all.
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

    # Feed mode
    feed_mode: FeedMode = FeedMode.NATS
    replay_file: str = ""
    replay_speed: float = 1.0  # 0=instant, 1=real-time, 10=10x faster
    replay_loop: bool = False  # Loop replay indefinitely

    # Logging
    log_level: str = "INFO"
    log_format: LogFormat = LogFormat.JSON

    # Database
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
    # OD-2 (WP5 / migration 0020): raw depth/bbo raised to 90d, delta_metrics to
    # 120d (calibration lock harness needs >=30 trading days of per-tf |delta|).
    # The weekly reconcile job reads these, so they track the migration policies.
    # trades + options_trades stay 730d (irreversible corpus shrink deferred —
    # OPERATOR-TODO §B).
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
    # D428. Was 2.0, which sat BELOW this database's measured growth of 3.49
    # GB/day, so the rate alarm fired on a healthy system continuously. Bracketed
    # rather than guessed, and tests/test_monitoring.py pins both ends:
    #
    #   from below, a benign 6 h window reads up to 9.44 GB/day (3.49 baseline
    #   plus the largest single movement measured, 1.4887 GB, which enters a 6 h
    #   rate as 5.95);
    #   from above, 294 GB free against the 21-day headroom alert makes 14.0
    #   GB/day the rate that breaches it, and a threshold above that would stay
    #   silent while days-to-full was already firing.
    #
    # 12.0 has margin on both sides. It is a coarse anomaly floor, not the
    # capacity alarm: db.pgdata_days_to_full carries both terms and is what
    # actually decides whether the disk is filling (D422).
    db_growth_warn_gb_per_day: float = 12.0

    # The episode log's circuit breaker (P2.4). ON by default, which is the
    # design rather than an oversight: the layer publishes nothing and reaches
    # no delivery path, so the flag exists to bound the blast radius of a defect
    # in it, and a breaker that ships off produces no evidence to judge the
    # layer by. Not to be confused with recorder_enabled, which is the DATA
    # PATH's switch and drops the whole tape.
    #
    # Where the flag LIVES is a separate question and is deliberately still open
    # as DE-24: a Settings field is pulled by an .env.prod write plus a container
    # recreate, so it fixes blast radius while being unavailable in an incident.
    episode_log_enabled: bool = True

    # The bias ledger's emission breaker (P4). OFF at merge, which is the
    # opposite default to episode_log_enabled above and for the opposite
    # reason: that flag guards a layer that only writes rows, this one guards
    # the first thing in the redesign that would reach a trader. P4 evaluates
    # the predicate and logs the changelog either way, so the evidence to judge
    # it by accumulates with the breaker closed and nothing runs in the dark.
    #
    # Where it LIVES is DE-24, the same open question episode_log_enabled left,
    # and it is not settled by shipping it here: D390's gate is that the
    # session shipping a flag does not choose its home, and this is that
    # session. Settings is the provisional home by precedent. DE-24 now governs
    # two flags and whichever session answers it moves both.
    episode_emission_enabled: bool = False

    # Heatmap column store (Part A). Off everywhere until A4 step 5 turns it on
    # for one product; the read cap bounds a single history reply, not the table.
    heatmap_store_enabled: bool = False
    heatmap_store_max_read_bytes: int = 8_388_608

    # The live column tail (Phase 2, D345). Two settings rather than one,
    # because the cadence and the audience are different questions: folding
    # them would mean the POC's 50 ms interval also changed what the store
    # writes. The interval feeds ColumnSampler and the flag decides whether the
    # sampler fans its frame out to the WebSocket server at all, which is where
    # D23's cost argument lands now that one sampler serves both paths.
    heatmap_sample_interval_ms: int = 1000
    heatmap_live_enabled: bool = False

    # Book re-seed lever (Part C). The delay is the gap the bridge holds
    # between the unsubscribe and the resubscribe frames, and it is the one
    # value here that decides whether the lever works at all: D279 measured
    # zero failing 2 of 2 and 100 ms and 500 ms passing 3 of 3, so the
    # threshold is inside (0, 100] ms. Kept as a setting rather than a
    # constant because it is the value most likely to need moving, and a
    # setting moves on a recreate where a constant needs a rebuild.
    book_reseed_enabled: bool = True
    book_reseed_wait_seconds: float = 5.0
    book_reseed_timeout_seconds: float = 30.0
    book_reseed_delay_ms: int = 500

    # The volume-crossover roll gate. Off everywhere until one product is armed,
    # and staged per service in docker-compose.yml for the same reason the two
    # flags above are. False rather than True on purpose: an armed gate can move
    # the traded contract, so a product with no compose line has to end up inert.
    # RITHMIC_CONTRACT_OVERRIDE still outranks this, and outranks it later, inside
    # RollGate.run.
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
#
# ``settings`` is the env-overlay ``BaseSettings`` (all fields Optional, ``None``
# when unset); ``template_section`` is the matching :class:`AnalysisTemplate`
# sub-dataclass (``None`` fields = not set in the file); ``defaults`` is the base
# config carrying the dataclass field defaults. A template that omits a key falls
# through to the default — the golden snapshot proves gc-default is byte-equal to
# no template.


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
    # Anything below one tick is two wrong answers at once: owns_bin_size tests
    # for None, so 0 claims a width, while from_heatmap_config reads
    # `0 or config.cluster_ticks` and quietly borrows one. Caught here rather
    # than in load_template so VOLUME_PROFILE_CLUSTER_TICKS is under the same
    # guard as the template key. D272.
    #
    # The None arm cannot be reached from here and is kept anyway: _pick treats
    # an absent or null template value as unset and falls through to the
    # dataclass default, which is a real width since D268, so `ticks` is always
    # an int on this path. It stays because the field's declared type is
    # `int | None`, that default was None until D268, and without the arm a
    # return to None is a TypeError at startup on every product rather than a
    # borrow. Reported as a surviving mutant in D272 rather than deleted.
    ticks = merged.get("cluster_ticks")
    if ticks is not None and ticks < 1:
        raise ValueError(
            f"volume_profile cluster_ticks must be at least 1 tick, got {ticks}; "
            "the borrow is asked for in code, not in a template, by passing "
            "VolumeProfileConfig(cluster_ticks=None) to from_heatmap_config"
        )
    return VolumeProfileConfig(**merged)

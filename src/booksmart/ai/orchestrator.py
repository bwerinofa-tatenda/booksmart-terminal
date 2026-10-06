"""AI orchestrator — manages the AI pipeline lifecycle.

Coordinates: context building → prompt construction → AI generation →
response parsing → signal storage → event publishing → Telegram delivery.
"""

from __future__ import annotations

import asyncio
import contextlib
import contextvars
import json
import logging
import re
import time
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING, Awaitable, Callable

from ..core.event_bus import EventBus
from ..core.types import SignalGenerated, SignalUpdated, SpecialistCycleStored
from ..options.uoa import UOADetector, UOASignalProvider, UOASummaryGenerator
from ..signals import attempts as signal_attempts
from ..signals import bias_tracker
from ..signals import repository as signal_repository
from ..signals.bias_tracker import CONVICTION_VOCABULARY, BiasStatus, ParsedBrief
from ..signals.geometry import (
    ATR_ERROR,
    ATR_NO_PROVIDER,
    ATR_UNATTRIBUTED,
    TARGET_R_MULTIPLES,
    ATRReading,
    tier_cap_ticks,
)
from ..signals.path_metrics import FLUSH_SECONDS, SignalPathSampler
from ..signals.signal_code import build_signal_code, session_abbrev, source_date_for
from ..signals.trigger import extract_trigger
from .context_engine import ContextEngine
from .output_quality import brief_output_quality_issue, daily_brief_schema_issue
from .prompt_builder import PromptBuilder
from .providers import ProviderManager
from .specialist_cells import build_cells

if TYPE_CHECKING:
    from ..signals.construction import ConstructionParams
    from ..signals.emission import EmissionDecision
    from .cross_context import CrossContextBinding
    from .mech_directive import MechDirective
    from .specialists.fusion import FusionPanel
    from .specialists.runtime import SpecialistPanel

logger = logging.getLogger(__name__)

_PANEL_LOG_SCOPES = {"live_bias": "specialist_live", "half_hour": "specialist_half_hour"}

# Bulkhead budget for the cross-market sibling read (WP7d) — a hung DB read must
# never block brief generation, so the render is wrapped in this wait_for.
_CROSS_CONTEXT_TIMEOUT_S = 2.0

# ── Slot LLM budget (S09) ────────────────────────────────────────────────────
# One deadline for the WHOLE call, scoped to the asyncio task that set it, so
# anything on another task stays unbounded. docs/slot-budget-calibration.md.
_LLM_SLOT_DEADLINE: contextvars.ContextVar[float | None] = contextvars.ContextVar(
    "booksmart_llm_slot_deadline", default=None
)

# Fraction of the configured slot interval the LLM stages may consume: 480 s at
# the production 600 s interval. Strictly below the interval, so a loop that has
# fallen behind catches up rather than drifting further.
_LLM_SLOT_BUDGET_FRACTION = 0.8

# Fail-fast floor: an attempt with less than this left cannot finish, so starting
# it only guarantees a mid-flight cancellation with a CancelledError in place of
# a diagnosable reason.
_CHAIN_MIN_ATTEMPT_SECONDS = 15.0

# ── Reserves carved out of the slot budget ───────────────────────────────────
# These COMPOSE rather than double-count: the veto reserve is a tail reserve
# applied once, the per-attempt cap is an intra-chain cap applied per call.
_VETO_RESERVE_SECONDS = 120.0

# ...but never more than this share of the budget, so a short configured cadence
# cannot hand it all to the veto and starve the micro chain. At the production
# 600 s interval the two rules coincide exactly: 0.25 x 480 s = 120 s.
_VETO_RESERVE_MAX_FRACTION = 0.25

# Per-attempt cap. The greedy "this attempt may use everything left" split
# deletes the fallback chain outright. This exists for the providers that
# configure no wall clock at all, and for a server that dribbles bytes forever.
_CHAIN_ATTEMPT_CAP_SECONDS = 150.0

# The narrative await inherits no slot deadline (P74-P76), so it carries its own.
# Same value as one budgeted chain attempt, applied to the whole chain: 3.19.
_NARRATIVE_TIMEOUT_SECONDS = _CHAIN_ATTEMPT_CAP_SECONDS

# 8192: 2.1x the longest rev 3 replay reply, 3,944 tokens (D598).
_NARRATIVE_MAX_TOKENS = 8192


class SlotBudgetExhausted(RuntimeError):
    """Raised when a fallback chain runs out of slot budget mid-chain.

    A distinct class, not a bare RuntimeError, because ``record_attempt``
    persists ``type(exc).__name__`` in ``error_class``: a budget-abandoned slot
    is then queryable on its own instead of hiding among the generic
    ``RuntimeError`` chain exhaustions. See docs/slot-budget-calibration.md.
    """


# ── Veto could not run (S09 fail-closed) ─────────────────────────────────────
# ``_veto_signal`` returns None for PASS, so a swallowed exception used to be
# indistinguishable from one and flipped real GATED decisions to EMITTED.
VETO_UNAVAILABLE = "VETO_UNAVAILABLE"
_VETO_UNAVAILABLE_GATE = "B0_VETO_UNAVAILABLE"


def _parse_provider_model(entry: str, default_provider: str) -> tuple[str, str]:
    """Split a fallback-model entry into ``(provider, model)``.

    Supports an optional ``model@provider`` suffix so a fallback chain can
    cross providers (e.g. ``"deepseek-v4-pro@deepseek"`` from a Qwen primary).
    Entries without ``@`` are treated as models on ``default_provider`` —
    exactly the legacy behaviour, so existing fallback lists are unchanged.

    Splits on the LAST ``@`` so OpenRouter slugs (which contain ``/`` but never
    ``@``) and version-bearing model ids (e.g. ``qwen3.7-plus``) survive intact.
    A ``provider`` segment containing ``/`` is rejected (treated as no-suffix)
    so a stray OpenRouter slug with no real suffix cannot masquerade as a
    provider name.
    """
    if "@" not in entry:
        return default_provider, entry.strip()
    model_part, provider_part = entry.rsplit("@", 1)
    model_part = model_part.strip()
    provider_part = provider_part.strip()
    # Guard: a provider name with a "/" is almost certainly a slug with no real
    # suffix (or a malformed entry) — fall back to default-provider semantics.
    if not model_part or not provider_part or "/" in provider_part:
        return default_provider, entry.strip().rstrip("@").strip()
    return provider_part, model_part


@dataclass(frozen=True)
class SignalRepoBinding:
    """Indirection over the signal-persistence calls the orchestrator makes.

    Prod binds these to the live ``signal_repository`` / ``signal_attempts``
    module functions (see :func:`_default_repo_binding`); the shadow "staging"
    pipeline binds them to the ``staging_*`` variants so it writes its own
    SQLite tables without touching prod rows. When the orchestrator is
    constructed with no binding (the prod default) the wiring is byte-identical
    to calling the module functions directly.
    """

    count_signals_for_session: Callable[[str], Awaitable[int]]
    record_attempt: Callable[..., Awaitable[int]]
    update_signal_payload: Callable[[dict], Awaitable[bool]]
    load_active_signals: Callable[..., Awaitable[list[dict]]]
    load_latest_signal: Callable[[], Awaitable[dict | None]] | None = None


def _default_repo_binding() -> SignalRepoBinding:
    """Return the prod binding wired to the live signal-persistence modules."""
    return SignalRepoBinding(
        count_signals_for_session=signal_repository.count_signals_for_session,
        record_attempt=signal_attempts.record_attempt,
        update_signal_payload=signal_repository.update_signal_payload,
        load_active_signals=signal_repository.load_active_signals,
        load_latest_signal=signal_repository.get_latest_signal,
    )

_ANALYSIS_BLOCK_RE = re.compile(
    r"<analysis>.*?</analysis>\s*", flags=re.DOTALL
)
_SIGNAL_TYPE_RE = re.compile(
    r"^\s*SIGNAL\s+TYPE\s*:\s*(LONG|SHORT|NO\s+SIGNAL)\b",
    flags=re.IGNORECASE | re.MULTILINE,
)
_CONFIDENCE_RE = re.compile(
    r"^\s*CONFIDENCE\s*:\s*(HIGH|MEDIUM|LOW)\b",
    flags=re.IGNORECASE | re.MULTILINE,
)

# Pre-trade veto is downgrade-only: a fired veto caps the declared tier one
# step instead of dropping the signal (LOW is the floor — it still emits).
_VETO_DOWNGRADE = {"HIGH": "MEDIUM", "MEDIUM": "LOW", "LOW": "LOW"}
_CONFIDENCE_RANK = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}

# NO_SIGNAL gate-attribution contract. The first line after </analysis> must match
# this shape so the runtime can populate ``signal_attempts.failed_gate``. See
# ``skills/trader_expert.md``, section "## NO_SIGNAL Output Contract".
_FAILED_GATE_RE = re.compile(
    r"^\s*NO\s+SIGNAL\s*:\s*"
    r"(GATE_(?:1|2|3|4b|4|5|6|7|8)|PERSISTENCE|WAIT_[A-Z_]+|BIAS_FLIP|GATE_UNKNOWN)"
    r"(\s*\+\s*(?:GATE_(?:1|2|3|4b|4|5|6|7|8)|PERSISTENCE|WAIT_[A-Z_]+|BIAS_FLIP))*"
    r"\s*[—\-:]\s*",
    flags=re.IGNORECASE | re.MULTILINE,
)


# Entry extraction (LONG/SHORT only), a range becoming its midpoint. Only the
# region BEFORE ``Targets:`` is searched, so a quoted decoy on a continuation line
# cannot hijack it. Stop and target patterns are gone: geometry writes those (D3).
_PRICE = r"\$?\d[\d,]*(?:\.\d+)?"
_ENTRY_RE = re.compile(
    rf"^\s*ENTRY\s+ZONE\s*:\s*({_PRICE})(?:\s*[-–—]\s*({_PRICE}))?",
    flags=re.IGNORECASE | re.MULTILINE,
)
# The ``Targets:`` header line (optionally indented); bounds the entry region.
_TARGETS_HEADER_RE = re.compile(r"^\s*TARGETS\s*:\s*$", flags=re.IGNORECASE | re.MULTILINE)

# Recorded in ``signal_attempts.failed_gate`` when mechanical geometry cannot
# place a stop beyond real structure within the tier's risk cap. The signal is
# declined outright — never emitted with a NULL or over-cap stop.
_NO_MECHANICAL_STOP_GATE = "NO_MECHANICAL_STOP"
# Phase 4b decline classes, kept distinct so a broken synthesizer never reads as
# a quiet market in the attempt stats.
_MECH_NO_DIRECTIVE_GATE = "MECH_NO_DIRECTIVE"
_MECH_WAIT_GATE = "MECH_WAIT"
# The directive's premise no longer holds. Its own gate because emission's E3
# branches are structurally unreachable for a mechanical signal. Council #5,
# docs/mech-sprint-decision-log.md.
_MECH_BIAS_INVALID_GATE = "MECH_BIAS_INVALID"
# A live same-direction position already exists. Its own gate because the dedup
# cooldown equals the slot cadence and so cannot catch a repeat. Council #2, same
# document.
_MECH_POSITION_OPEN_GATE = "MECH_POSITION_OPEN"


def _parse_price(raw: str) -> float:
    """Parse a price token tolerating a leading ``$`` and thousands commas."""
    return float(raw.replace("$", "").replace(",", "").strip())


def _reparse_entry_zone_bounds(text: str) -> tuple[float, float] | None:
    """Re-derive normalized entry-zone bounds from the raw micro response (§1.11).

    Plan 4 shadow/enforce needs the RAW ``Entry Zone`` bounds (the legacy parser
    keeps only the midpoint) so the price-path observer can detect a true entry
    activation. This mirrors ``_extract_trade_plan``'s pre-header / last-match
    discipline exactly and is byte-untouching to the legacy parser and payload:
    single value → equal bounds; ``low - high`` → ``(min, max)``. Returns
    ``None`` when no entry line parses; the caller then falls back to the
    structured entry price.
    """
    header_match = _TARGETS_HEADER_RE.search(text)
    pre_region = text[: header_match.start()] if header_match is not None else text
    entry_matches = list(_ENTRY_RE.finditer(pre_region))
    if not entry_matches:
        return None
    entry_match = entry_matches[-1]
    try:
        low = _parse_price(entry_match.group(1))
        high_raw = entry_match.group(2)
        high = _parse_price(high_raw) if high_raw else low
    except (ValueError, AttributeError):  # pragma: no cover — defensive
        return None
    return (min(low, high), max(low, high))


def _extract_failed_gate(text: str) -> str | None:
    """Parse the structured ``NO SIGNAL: GATE_<N>[_b] [+ ...] — <reason>`` first-line.

    Returns the canonical gate token (or `+`-joined tokens for multi-gate),
    or ``None`` if no structured attribution is present (e.g. legacy free-form
    output during the pre-contract rollover window).
    """
    match = _FAILED_GATE_RE.search(text)
    if match is None:
        return None
    # The full structured prefix is everything from "NO SIGNAL:" up to the
    # em-dash / colon separator. Pull every GATE_* / PERSISTENCE token in order.
    prefix = match.group(0)
    tokens = re.findall(
        r"GATE_(?:1|2|3|4b|4|5|6|7|8)|PERSISTENCE|WAIT_[A-Z_]+|BIAS_FLIP|GATE_UNKNOWN",
        prefix,
        flags=re.IGNORECASE,
    )
    if not tokens:
        return None
    # Normalise casing: GATE_4b keeps a lowercase 'b'; every other token
    # (GATE_*, PERSISTENCE, WAIT_*, BIAS_FLIP, GATE_UNKNOWN) is uppercase.
    normalised = []
    for t in tokens:
        upper = t.upper()
        if upper == "GATE_4B":
            normalised.append("GATE_4b")
        else:
            normalised.append(upper)
    return "+".join(normalised)


def _strip_analysis_block(text: str) -> str:
    """Remove ``<analysis>...</analysis>`` reasoning traces from AI output.

    The macro and micro skill prompts instruct the model to reason inside
    an ``<analysis>`` block that is stripped before delivery to Telegram.
    """
    return _ANALYSIS_BLOCK_RE.sub("", text).strip()


def _brief_generation_quality_issue(text: str) -> str | None:
    return brief_output_quality_issue(_strip_analysis_block(text))


def _daily_brief_generation_quality_issue(text: str) -> str | None:
    cleaned = _strip_analysis_block(text)
    return daily_brief_schema_issue(cleaned) or brief_output_quality_issue(cleaned)


def _elapsed_ms(start_perf: float) -> int:
    """Milliseconds elapsed since a ``time.perf_counter()`` checkpoint."""
    return int((time.perf_counter() - start_perf) * 1000)


def _candles_15m_state(ctx: dict | None, now: datetime) -> str | None:
    """The latest closed 15m candle's state; None when absent or as stale as the vote."""
    from .mech_dimensions import _CANDLES_STALE_SECONDS

    payload = ctx.get("candles") if isinstance(ctx, dict) else None
    if not isinstance(payload, dict):
        return None
    as_of = payload.get("as_of_epoch")
    if not isinstance(as_of, (int, float)) or now.timestamp() - as_of > _CANDLES_STALE_SECONDS:
        return None
    timeframes = payload.get("timeframes")
    cell = timeframes.get("15m") if isinstance(timeframes, dict) else None
    state = cell.get("state") if isinstance(cell, dict) else None
    return state if isinstance(state, str) else None


@dataclass(slots=True)
class BriefGenerationResult:
    content: str
    provider: str
    model: str
    fallback_alert: str | None = None
    total_tokens: int = 0
    latency_ms: float = 0.0
    prompt_tokens: int = 0
    completion_tokens: int = 0
    cached_tokens: int = 0
    # The parsed <brief_directive>, attached by generate_brief_result so the
    # specialist shadow caller can validate it against the code-owned fusion count
    # without re-parsing. None for callers that do not parse.
    parsed_brief: "ParsedBrief | None" = None
    # The mech directive the content was built from; None when the brain wrote it.
    directive: "MechDirective | None" = None
    # The narrative shadow envelope (plan step 12); None when no narrative ran.
    narrative_envelope: dict | None = None


def directive_producer(result: BriefGenerationResult, *, directive_repaired: bool) -> str:
    """Who authored the delivered directive, read off the artefact and never off the mode."""
    return "mech" if result.directive is not None and not directive_repaired else "llm"


@dataclass(frozen=True, slots=True)
class SpecialistBiasSnapshot:
    cycle_id: str
    panel_id: str
    source_killzone: str
    generated_at: datetime
    panel_block: str
    brief_text: str
    parsed_brief: ParsedBrief
    # Plan 1: the code-owned fusion ledger for this cycle, threaded to
    # generate_signal so the emission decision can read per-direction dims. None on
    # paths that build no snapshot.
    fusion_panel: "FusionPanel | None" = None
    # WHO wrote ``parsed_brief``: "mech" (the synthesizer) or "llm" (the brain).
    # Provenance is a property of the directive, not of the flag, and this defaults
    # to the SAFE value. D23, docs/mech-sprint-decision-log.md.
    producer: str = "llm"


@dataclass(slots=True)
class SpecialistBiasCycleBuild:
    snapshot: SpecialistBiasSnapshot
    brief_result: BriefGenerationResult
    ctx: dict
    call_count: int
    cache_hit_count: int
    degraded_count: int
    directive_ok: bool | None
    brief_persisted: bool
    dimensions_aligned: int | None
    cycle_complete: bool = False


@dataclass(frozen=True, slots=True)
class PanelStage:
    cycle_id: str
    log_scope: str
    ctx: dict
    cycle_now: datetime
    ladder: dict
    panel: "SpecialistPanel"
    effective_panel: "SpecialistPanel"
    fusion: "FusionPanel"
    panel_latency_ms: int
    degraded_count: int
    call_count: int
    cache_hit_count: int
    retry_total: int


class AIOrchestrator:
    """Orchestrates the AI analysis pipeline.

    Signal generation reads a SINGLE canonical brief instead of regenerating a
    macro pass per cycle:
    1. The canonical brief (one generation, cached) emits a machine-readable
       ``<brief_directive>`` block (Contract 1) plus the human five-section body.
    2. Each signal cycle reuses the cached canonical brief + directive and
       evaluates whether the standing structural bias still HOLDS against the
       live context (event-driven bias tracking). The micro model
       (DeepSeek) then produces the microstructure-confirmed trade signal.

    When the standing bias flips or becomes ambiguous, the orchestrator raises a
    pending-refresh flag the main loop reads to debounce-refresh the canonical
    brief.
    """

    PRIMARY_RETRIES = 2
    # Per-provider alternate models tried after the primary model fails.
    # Shared by both macro and brief fallback chains via _build_attempt_chain.
    PROVIDER_ALT_MODELS: dict[str, tuple[str, ...]] = {
        "deepseek": ("deepseek-v4-pro", "deepseek-v4-flash", "deepseek-chat"),
        "claude": ("claude-opus-4-6",),
    }
    # When the primary provider exhausts attempts, switch to this provider
    # using its default model. Shared by macro and brief fallback chains.
    CROSS_PROVIDER_FALLBACK: dict[str, tuple[str, str]] = {
        "claude": ("deepseek", "deepseek-v4-pro"),
    }

    # Backwards-compatibility aliases so any external callers / tests still resolve.
    BRIEF_PRIMARY_RETRIES = PRIMARY_RETRIES
    BRIEF_PROVIDER_ALT_MODELS = PROVIDER_ALT_MODELS
    BRIEF_CROSS_PROVIDER_FALLBACK = CROSS_PROVIDER_FALLBACK

    def __init__(
        self,
        provider_manager: ProviderManager,
        context_engine: ContextEngine,
        prompt_builder: PromptBuilder,
        event_bus: EventBus,
        *,
        uoa_detector: UOADetector | None = None,
        uoa_signal_provider: UOASignalProvider | None = None,
        macro_provider: str = "deepseek",
        macro_model: str = "deepseek-v4-pro",
        micro_provider: str = "deepseek",
        micro_model: str = "deepseek-v4-pro",
        brief_provider: str = "deepseek",
        brief_model: str = "deepseek-v4-pro",
        brief_fallback_models: tuple[str, ...] | list[str] | None = None,
        micro_fallback_models: tuple[str, ...] | list[str] | None = None,
        veto_provider: str = "",
        veto_model: str = "",
        veto_fallback_models: tuple[str, ...] | list[str] | None = None,
        brief_reasoning_effort: str = "high",
        micro_reasoning_effort: str = "high",
        veto_reasoning_effort: str | None = "none",
        signal_veto_enabled: bool = True,
        signal_dedup_window_minutes: int = 0,
        signal_interval_seconds: int | None = None,
        bias_flip_confirmation_cycles: int = 3,
        emission_decision_mode: str = "legacy",
        archetype_construction_mode: str = "legacy",
        construction_params: "ConstructionParams | None" = None,
        regime_align_decay_minutes: int = 30,
        armed_setup_enabled: bool = False,
        armed_setup_min_p: float = 0.55,
        hunt_directive_enabled: bool = False,
        reversal_surfacing_enabled: bool = False,
        value_reject_detector_active: bool = False,
        flow_emerging_enabled: bool = False,
        flow_emerging_counts_lone_leg: bool = False,
        brief_mode: str = "shadow",
        mech_dimensions_enabled: bool = False,
        mech_candidate_enabled: bool = False,
        narrative_enabled: bool = False,
        repo_binding: SignalRepoBinding | None = None,
        external_brief_cache: bool = False,
        brief_source: "AIOrchestrator | None" = None,
        specialist_runtime=None,
        cross_context: "CrossContextBinding | None" = None,
        atr_provider=None,
        session_change=None,
    ) -> None:
        self.providers = provider_manager
        self.context = context_engine
        self.prompts = prompt_builder
        self.event_bus = event_bus
        self._uoa_detector = uoa_detector
        self._uoa_signal_provider = uoa_signal_provider
        self._uoa_summary_generator = UOASummaryGenerator()
        self._macro_provider = macro_provider
        self._macro_model = macro_model
        self._micro_provider = micro_provider
        self._micro_model = micro_model
        self._brief_provider = brief_provider
        self._brief_model = brief_model
        self._brief_fallback_models = tuple(brief_fallback_models or ())
        self._micro_fallback_models = tuple(micro_fallback_models or ())
        # Veto defaults to the micro provider/model (historical behaviour) when
        # not explicitly configured, so existing callers are unaffected.
        self._veto_provider = veto_provider or micro_provider
        self._veto_model = veto_model or micro_model
        self._veto_fallback_models = tuple(veto_fallback_models or ())
        self._brief_reasoning_effort = brief_reasoning_effort
        self._micro_reasoning_effort = micro_reasoning_effort
        self._veto_reasoning_effort = veto_reasoning_effort
        self._signal_veto_enabled = signal_veto_enabled
        self._signal_dedup_window = timedelta(
            minutes=max(0, signal_dedup_window_minutes)
        )
        # S09 slot LLM budget, derived from the CONFIGURED cadence, never a
        # hardcoded 600. None leaves the chains unbounded; main.py threads
        # ai_config.signal_interval_seconds in for the live loop.
        self._llm_slot_budget_seconds = (
            signal_interval_seconds * _LLM_SLOT_BUDGET_FRACTION
            if signal_interval_seconds and signal_interval_seconds > 0
            else None
        )
        self._last_directional_emission: dict[str, tuple[datetime, str, str]] = {}
        # Stateful Contract-5 evaluator: a bias trigger must persist N
        # consecutive signal cycles (edge-triggered) before it fires.
        self._bias_tracker = bias_tracker.BiasStatusTracker(bias_flip_confirmation_cycles)
        self._bias_flip_confirmation_cycles = bias_flip_confirmation_cycles
        # Plan 1 emission decision mode: legacy (off), shadow (compute and persist,
        # no behaviour change) or enforce (code-owned tier plus GATED block).
        self._emission_mode = emission_decision_mode
        # Plan 4 archetype construction mode in {legacy, shadow, enforce}, with the
        # locked ConstructionParams built and validated at startup in main.py. params
        # None keeps construction legacy regardless of mode.
        self._construction_mode = archetype_construction_mode
        self._construction_params = construction_params
        # Phase 3 (D3): averaged-true-range source for mechanical price geometry.
        # Anything exposing ``atr_points() -> float | None``. None removes the ATR
        # FALLBACK stop only; structural stops are unaffected.
        self._atr_provider = atr_provider
        # Anything exposing ``get_session_points() -> float | None``; None stores null.
        self._session_change = session_change
        # Plan 4 §1.11 measurement-only price-path observer, active only in
        # shadow/enforce. PURE: it mutates placement_path telemetry and never touches
        # production status, hits or events.
        self._path_observer_active = (
            archetype_construction_mode != "legacy" and construction_params is not None
        )
        self._path_sampler = (
            SignalPathSampler(construction_params.tick)
            if self._path_observer_active
            else None
        )
        self._dirty_placement_paths: set[str] = set()
        # Exchange second of the last print, so the path is sampled once per second.
        self._last_print_second: int | None = None
        # Plan 2 §1.5: confirmed ALIGNED PRICE ONSET/REVERSAL events, noted by main's
        # single on_regime_transition handler, never a second EventBus subscription.
        # Pruned on both write and read.
        self._recent_regime_onsets: list = []
        self._regime_align_decay_minutes = int(regime_align_decay_minutes)
        # Per-STREAM bias trackers for the paired shadow signals. The two streams
        # carry DIFFERENT raw directives, so one shared tracker would re-prime on
        # every alternating call and neither could confirm a flip for G4.
        self._stream_bias_trackers: dict[str, "bias_tracker.BiasStatusTracker"] = {}
        self._active_signals: dict[str, dict] = {}
        # Cached canonical brief (raw text plus parsed directive) shared across
        # signal cycles. None until the first brief generation.
        self._latest_canonical_brief: tuple[str, ParsedBrief] | None = None
        self._last_brief_refresh: datetime | None = None
        # Set by generate_signal when the standing bias no longer HOLDS so the
        # main loop can debounce-refresh + re-broadcast the canonical brief.
        self._pending_brief_refresh: BiasStatus | None = None
        # Fallback alert from the most recent _ensure_canonical_brief generation,
        # surfaced onto the next signal's ``macro_fallback_alert`` then cleared, so a
        # provider fallback during a cache-miss brief still reaches operators.
        self._pending_macro_fallback_alert: str | None = None
        # P1 ARMED_SETUP advisory, dark by default. Only the prod orchestrator is
        # handed a True flag; the specialist shadow additionally self-excludes inside
        # ``_maybe_stash_armed_setup``.
        self._armed_setup_enabled = armed_setup_enabled
        self._armed_setup_min_p = armed_setup_min_p
        # One-shot payload stashed on a fresh arm-edge, drained by the main loop. The
        # prod signal path is single-stream, so a scalar last-emitted episode_at
        # dedups re-emits across brief refreshes and restarts.
        self._pending_armed_setup: dict | None = None
        self._last_emitted_armed_watch_episode_at: datetime | None = None
        # P2 HuntDirective, dark by default: splices a <hunt_directive> priming block
        # into the signal prompt when a DirectionalWatch is armed. Prompt-only, so
        # the flag gate suffices with no _specialist_runtime discriminator.
        self._hunt_directive_enabled = hunt_directive_enabled
        # P5 reversal-against-position surfacing, dark by default: injects an
        # <active_position> FACT block, labels an opposing signal, and invalidates the
        # prior opposite-side ACTIVE signal (Decision 5). Prompt and label only.
        self._reversal_surfacing_enabled = reversal_surfacing_enabled
        # A3 feature-fact for the macro grammar. market_macro.md conditions its
        # VALUE_REJECT trigger on this, so a dark detector can never be armed as an
        # activation or invalidation that would then never fire.
        self._value_reject_detector_active = value_reject_detector_active
        # P3 EMERGING flow advisory. fuse_panel runs on the SPECIALIST orchestrator,
        # the sole production bias path, so this is a LIVE change and not shadow-only.
        # It alters the panel render; the count moves only with the lone-leg demotion.
        self._flow_emerging_enabled = flow_emerging_enabled
        self._flow_emerging_counts_lone_leg = flow_emerging_counts_lone_leg
        # Plan 3 §1.9 MECH DIRECTIVE mode in {llm, shadow, mech_shadow, mech}. Under
        # mech and mech_shadow the synthesizer directive is canonical and the brain is
        # skipped; mech_shadow additionally fires one reference brain call to diff.
        self._brief_mode = brief_mode
        # Phase 4a: the mech directive votes on the six mech_dimensions
        # classifications rather than the LLM panel's findings. The classifiers run
        # and log per-key parity in BOTH states, so the flip has evidence first.
        self._mech_dimensions_enabled = mech_dimensions_enabled
        # Phase 4b: the directive produces the candidate and the micro call is
        # skipped. Belongs to whichever orchestrator runs generate_signal, not to the
        # directive's producer, and reads the verdict off ``parsed_brief``.
        self._mech_candidate_enabled = mech_candidate_enabled
        # Mech-calendar step 11: an LLM narrates the mech digest behind the validator.
        self._narrative_enabled = narrative_enabled
        # Persistence indirection. None binds to the live signal_repository and
        # signal_attempts module functions; the shadow pipeline injects a staging one.
        self._repo = repo_binding or _default_repo_binding()
        # Shadow brief-cache seam: when set, _ensure_canonical_brief reads from
        # ``brief_source`` instead of ever generating one.
        self._external_brief_cache = external_brief_cache
        self._brief_source = brief_source
        # Specialist-runtime seam (Phase 6c/6d). None on prod, so the shadow path is
        # never entered. When set, ``generate_specialist_shadow_cycle`` drives panel,
        # fuse, fused brief, paired signals.
        self._specialist_runtime = specialist_runtime
        # Isolated shadow brief cache, DISTINCT from prod's _latest_canonical_brief so
        # the fused macro directive never touches prod's.
        self._latest_shadow_canonical_brief: tuple[str, ParsedBrief | None] | None = None
        # Immutable live specialist bias snapshot. Distinct from the raw canonical
        # brief cache so a manual or raw generation cannot silently replace it.
        self._live_specialist_bias: SpecialistBiasSnapshot | None = None
        # Per-signal lineage the shadow cycle stamps onto the NEXT generate_signal's
        # attempt row so it joins back to its panel. Set and cleared around each
        # paired call.
        self._pending_signal_lineage: dict | None = None
        # Attempt-write health for the in-flight paired shadow signal, flipped True
        # only after a lineage attempt row actually landed. The cycle_complete gate
        # reads it, so a stream that wrote no row at all keeps its cycle incomplete.
        self._pending_attempt_ok: bool = False
        # Cross-market sibling-context binding (WP7d). None on GC and on any product
        # whose profile omits features.cross_context, which leaves the brief without a
        # cross-context section. Rendered fail-open and staleness-guarded.
        self._cross_context = cross_context

    def _build_attempt_chain(
        self,
        primary_provider: str,
        primary_model: str,
        fallback_models: tuple[str, ...] | list[str] = (),
        *,
        max_attempts: int | None = None,
    ) -> list[tuple[str, str]]:
        """Build the ordered (provider, model) attempt chain.

        Order: the primary repeated ``1 + PRIMARY_RETRIES`` times, the duplicates
        being the retries; then the configured fallback models; then the legacy
        per-provider alternates; then the cross-provider fallback and its own
        alternates. Providers not registered with the ``ProviderManager`` are
        skipped, so a known-unusable provider is never attempted.

        ``max_attempts`` caps the PRIMARY entries only, fallbacks being appended
        unchanged. Specialists pass a small value so their retry budget is
        bounded here rather than compounding an outer retry.
        """
        chain: list[tuple[str, str]] = []
        seen: set[tuple[str, str]] = set()

        # 1. Primary attempts (1 initial + retries). Retries intentionally
        # appear multiple times in the chain. ``max_attempts`` caps how many
        # primary entries are kept (clamped to >=1 when provided).
        primary_count = 1 + self.PRIMARY_RETRIES
        if max_attempts is not None:
            primary_count = max(1, min(primary_count, max_attempts))
        if primary_provider and primary_model and self.providers.has_provider(primary_provider):
            primary_key = (primary_provider, primary_model)
            for _ in range(primary_count):
                chain.append(primary_key)
            seen.add(primary_key)

        def _add_unique(provider: str, model: str) -> None:
            if not provider or not model:
                return
            if not self.providers.has_provider(provider):
                return
            key = (provider, model)
            if key in seen:
                return
            seen.add(key)
            chain.append(key)

        # 2. Explicit configured fallback models. An entry may carry a
        # ``model@provider`` suffix to cross providers; without one it stays on the
        # primary. Tried before the legacy alternates.
        for fb_entry in fallback_models:
            fb_provider, fb_model = _parse_provider_model(fb_entry, primary_provider)
            _add_unique(fb_provider, fb_model)

        # 2b. Legacy per-provider alternate models (e.g. deepseek-direct chain).
        for alt_model in self.PROVIDER_ALT_MODELS.get(primary_provider, ()):
            _add_unique(primary_provider, alt_model)

        # 3. Cross-provider fallback + its alternates
        cross = self.CROSS_PROVIDER_FALLBACK.get(primary_provider)
        if cross is not None:
            cross_provider, cross_model = cross
            _add_unique(cross_provider, cross_model)
            for alt_model in self.PROVIDER_ALT_MODELS.get(cross_provider, ()):
                _add_unique(cross_provider, alt_model)

        return chain

    def _build_brief_attempt_chain(self) -> list[tuple[str, str]]:
        return self._build_attempt_chain(
            self._brief_provider, self._brief_model, self._brief_fallback_models
        )

    def get_live_specialist_bias(self) -> SpecialistBiasSnapshot | None:
        return self._live_specialist_bias

    def install_live_specialist_bias(self, snapshot: SpecialistBiasSnapshot) -> None:
        self._live_specialist_bias = snapshot
        self._pending_brief_refresh = None
        self._bias_tracker.reset()

    def invalidate_live_specialist_bias(self, expected_killzone: str) -> None:
        current = self._live_specialist_bias
        self._live_specialist_bias = None
        if current is not None:
            logger.info(
                "specialist_live: invalidated snapshot source=%s incoming=%s cycle_id=%s",
                current.source_killzone,
                expected_killzone,
                current.cycle_id,
            )

    def _veto_reserve_seconds(self) -> float:
        """Slot budget held back so the veto chain can still run (S09 fix 1a).

        ``_VETO_RESERVE_SECONDS``, clamped to ``_VETO_RESERVE_MAX_FRACTION`` of
        the budget so a short cadence cannot hand the whole slot to the veto and
        starve the micro chain. Zero when there is no budget and zero when the
        veto is off. Derivation: docs/slot-budget-calibration.md.

        Keyed on the SWITCH alone, not on Phase 6's per-cycle retirement
        (council #3, revising D17): the reserve is staked out before the
        directive's provenance is known, and over-reserving costs a mechanical
        cycle nothing, since it makes no LLM call to be shortened.
        """
        budget = self._llm_slot_budget_seconds
        if budget is None or not self._signal_veto_enabled:
            return 0.0
        return min(_VETO_RESERVE_SECONDS, budget * _VETO_RESERVE_MAX_FRACTION)

    async def _generate_text_with_fallback(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        generation_type: str,
        primary_provider: str,
        primary_model: str,
        temperature: float,
        max_tokens: int,
        reasoning_effort: str | None,
        top_p: float | None,
        frequency_penalty: float | None,
        fallback_models: tuple[str, ...] | list[str] = (),
        max_attempts: int | None = None,
        response_validator: Callable[[str], str | None] | None = None,
        reserve_for_veto: bool = True,
    ) -> BriefGenerationResult:
        # ``reserve_for_veto`` defaults to True so that ANY chain added inside a
        # budgeted call preserves the veto's slice by default; only the veto chain
        # itself opts out (it IS the reserve). Unbudgeted callers ignore it.
        attempts = self._build_attempt_chain(
            primary_provider, primary_model, fallback_models, max_attempts=max_attempts
        )

        if not attempts:
            raise RuntimeError(
                f"{generation_type} generation failed: no usable AI providers registered "
                f"(primary='{primary_provider}', model='{primary_model}')."
            )

        primary_attempt_count = sum(
            1 for provider, model in attempts
            if provider == primary_provider and model == primary_model
        )
        last_error: Exception | None = None
        primary_attempts_done = 0
        switched_to_fallback = False
        first_fallback: tuple[str, str] | None = None

        # S09: the deadline the caller staked out for this whole slot, shared by
        # every chain in the call. None (any caller outside a budgeted slot) keeps
        # the pre-S09 unbounded behaviour.
        deadline = _LLM_SLOT_DEADLINE.get()
        if deadline is not None and reserve_for_veto:
            # Tail reserve, applied ONCE to the deadline the non-veto chains see. The
            # veto chain passes reserve_for_veto=False and draws on the full remaining
            # budget, so the two never double-count.
            deadline -= self._veto_reserve_seconds()

        def _budget_exhausted(done: int, left: float) -> SlotBudgetExhausted:
            return SlotBudgetExhausted(
                f"{generation_type} generation abandoned after {done}/"
                f"{len(attempts)} attempts: slot LLM budget exhausted "
                f"({left:.1f}s left of the slot, floor "
                # !r, not str(): str(TimeoutError()) is '' and rendered the most
                # common cause of an abandoned chain as an empty "Last error: ".
                f"{_CHAIN_MIN_ATTEMPT_SECONDS:.0f}s). Last error: {last_error!r}"
            )

        for idx, (provider, model) in enumerate(attempts, start=1):
            attempt_timeout: float | None = None
            if deadline is not None:
                remaining = deadline - time.monotonic()
                if remaining < _CHAIN_MIN_ATTEMPT_SECONDS:
                    # Abandon BEFORE the fallback-switch log below, so a chain cut
                    # short is never mis-reported as a provider switch.
                    raise _budget_exhausted(idx - 1, remaining) from last_error
                if idx < len(attempts):
                    # Not the last entry: leave at least one more attempt's worth of
                    # budget behind, so a hung call can never delete the fallbacks.
                    headroom = min(
                        _CHAIN_ATTEMPT_CAP_SECONDS,
                        remaining - _CHAIN_MIN_ATTEMPT_SECONDS,
                    )
                    attempt_timeout = (
                        headroom if headroom >= _CHAIN_MIN_ATTEMPT_SECONDS else remaining
                    )
                else:
                    # Last entry: nothing left to preserve, so it may use the rest.
                    attempt_timeout = remaining
            is_primary = (provider == primary_provider and model == primary_model)
            if not is_primary and not switched_to_fallback:
                switched_to_fallback = True
                first_fallback = (provider, model)
                logger.warning(
                    "%s primary %s/%s unavailable after %d attempts. "
                    "Switching to fallback %s/%s.",
                    generation_type,
                    primary_provider,
                    primary_model,
                    primary_attempts_done,
                    provider,
                    model,
                )
            try:
                # asyncio.timeout, NOT wait_for: on 3.11 (production) wait_for
                # SWALLOWS a shutdown cancel landing on the same loop turn as the
                # response, and the cycle runs on through broadcast. S09.
                async with (
                    asyncio.timeout(attempt_timeout)
                    if attempt_timeout is not None
                    else contextlib.nullcontext()
                ):
                    response = await self.providers.generate_with_provider(
                        system_prompt,
                        user_prompt,
                        provider_name=provider,
                        model=model,
                        temperature=temperature,
                        max_tokens=max_tokens,
                        reasoning_effort=reasoning_effort,
                        top_p=top_p,
                        frequency_penalty=frequency_penalty,
                    )
                if response_validator is not None:
                    quality_issue = response_validator(response.text)
                    if quality_issue is not None:
                        raise ValueError(
                            f"{generation_type} output failed quality guard: "
                            f"{quality_issue}"
                        )
            except Exception as exc:
                last_error = exc
                if is_primary:
                    primary_attempts_done += 1
                logger.warning(
                    "%s attempt %d/%d (%s/%s) failed: %s",
                    generation_type,
                    idx,
                    len(attempts),
                    provider,
                    model,
                    exc,
                )
                continue

            fallback_alert: str | None = None
            if switched_to_fallback:
                logger.warning(
                    "%s generated via fallback provider '%s' (%s) after primary exhausted",
                    generation_type,
                    response.provider,
                    response.model,
                )
                fallback_alert = (
                    f"{generation_type.upper()} ALERT\n\n"
                    f"Primary {primary_provider} ({primary_model}) unavailable "
                    f"after {primary_attempt_count} attempts. "
                    f"Switched to {response.provider} ({response.model})."
                )
            return BriefGenerationResult(
                content=response.text,
                provider=response.provider,
                model=response.model,
                fallback_alert=fallback_alert,
                total_tokens=response.total_tokens,
                latency_ms=response.latency_ms,
                prompt_tokens=response.prompt_tokens,
                completion_tokens=response.completion_tokens,
                cached_tokens=getattr(response, "cached_tokens", 0),
            )

        # A budget kill on the LAST chain entry lands here, not at the top-of-loop
        # check. Re-check the deadline so it is classified as SlotBudgetExhausted
        # like every other entry, rather than as a generic RuntimeError.
        if deadline is not None:
            left = deadline - time.monotonic()
            if left < _CHAIN_MIN_ATTEMPT_SECONDS:
                raise _budget_exhausted(len(attempts), left) from last_error

        provider_summary = ", ".join(f"{p}/{m}" for p, m in attempts)
        first_fallback_str = (
            f"{first_fallback[0]}/{first_fallback[1]}" if first_fallback else "<none>"
        )
        raise RuntimeError(
            f"{generation_type} generation failed after {len(attempts)} attempts "
            f"(primary={primary_provider}/{primary_model}, "
            f"first_fallback={first_fallback_str}, chain=[{provider_summary}]). "
            # !r: str(TimeoutError()) is '' — the single most common last_error on
            # this path rendered as an empty "Last error: ".
            f"Last error: {last_error!r}"
        ) from last_error

    async def _generate_brief_text_with_fallback(
        self,
        system_prompt: str,
        user_prompt: str,
        *,
        brief_type: str,
        temperature: float = 0.35,
        max_tokens: int = 8192,
        reasoning_effort: str | None = None,
        top_p: float | None = 0.9,
        frequency_penalty: float | None = 0.3,
        response_validator: Callable[[str], str | None] | None = _brief_generation_quality_issue,
    ) -> BriefGenerationResult:
        return await self._generate_text_with_fallback(
            system_prompt,
            user_prompt,
            generation_type=brief_type,
            primary_provider=self._brief_provider,
            primary_model=self._brief_model,
            fallback_models=self._brief_fallback_models,
            temperature=temperature,
            max_tokens=max_tokens,
            reasoning_effort=(
                reasoning_effort if reasoning_effort is not None else self._brief_reasoning_effort
            ),
            top_p=top_p,
            frequency_penalty=frequency_penalty,
            response_validator=response_validator,
        )

    async def _ensure_canonical_brief(
        self, ctx: dict
    ) -> tuple[str, ParsedBrief | None]:
        """Return the cached canonical brief (text + parsed directive).

        On a cold start / restart (empty cache) this generates the canonical
        brief once via the ``generate_brief_result`` path to populate the cache.
        That path also surfaces any provider-fallback alert; we stash it in
        ``self._pending_macro_fallback_alert`` so the next signal still carries
        ``macro_fallback_alert`` for the operator broadcast.

        Returns ``("", None)`` only if generation fails outright (the signal
        proceeds without macro context, exactly as the old per-cycle macro
        failure path did).
        """
        # Shadow read-only seam: when bound to an external brief source, never
        # generate. A cold prod cache returns ("", None) so generate_signal proceeds
        # brief-less through prod's own no-brief degradation path.
        if self._external_brief_cache and self._brief_source is not None:
            cached = self._brief_source._latest_canonical_brief
            if cached is not None:
                text, parsed = cached
                return text, parsed
            return "", None

        if self._latest_canonical_brief is not None:
            text, parsed = self._latest_canonical_brief
            return text, parsed

        # Cache miss: generate the canonical brief once. ``ctx`` is rebuilt inside
        # generate_brief_result, which needs the UOA summary path, so the instrument
        # goes through that flow rather than the prebuilt ctx.
        instrument = ctx.get("instrument")
        if not instrument:
            from ..core.active_instrument import get_active_instrument_provider

            instrument = get_active_instrument_provider().get_symbol()
            logger.warning(
                "canonical brief: context missing 'instrument'; using active "
                "product symbol %r",
                instrument,
            )
        result = await self.generate_brief_result(instrument)
        if result is None:
            return "", None
        # Surface any cold-start fallback alert onto the next signal.
        if result.fallback_alert:
            self._pending_macro_fallback_alert = result.fallback_alert
        if self._latest_canonical_brief is not None:
            text, parsed = self._latest_canonical_brief
            return text, parsed
        return result.content, None

    def _consume_pending_macro_fallback(self) -> BriefGenerationResult | None:
        """Pop a pending cold-start fallback alert as a ``BriefGenerationResult``.

        Returns a result carrying only ``fallback_alert`` (with empty content,
        so ``_record_attempt_safely`` flags ``macro_brief_failed``) when a
        cache-miss brief generation switched providers; otherwise ``None``. The
        alert is consumed (cleared) so it surfaces on exactly one signal.
        """
        alert = self._pending_macro_fallback_alert
        if not alert:
            return None
        self._pending_macro_fallback_alert = None
        return BriefGenerationResult(content="", provider="", model="", fallback_alert=alert)

    # ── P1 ARMED_SETUP advisory ───────────────────────────────────────────────

    def _maybe_stash_armed_setup(
        self, parsed_brief: "ParsedBrief | None", *, now: datetime | None = None
    ) -> None:
        """Stash a NON-EXECUTABLE ARMED_SETUP advisory on a fresh watch arm-edge.

        Self-gating so ``generate_signal`` can call it unconditionally: a no-op
        unless ``AI_ARMED_SETUP_ENABLED`` and this is the PROD orchestrator. On a
        NEW arm EPISODE whose brief ``primary_p`` clears ``armed_setup_min_p`` it
        stashes a payload for the main loop to broadcast. Once per EPISODE: a
        same-direction re-state refreshes the TTL clock and does NOT re-emit.

        The prod discriminator is ``_specialist_runtime is None``, NOT the plan's
        v1 ``macro_brief_override is None``. That gate predates the
        specialist-always-on promotion and would suppress every prod emission,
        because the sole live loop passes a fused directive (verified 2026-07-01).
        """
        if not self._armed_setup_enabled or self._specialist_runtime is not None:
            return
        watch = self._active_bias_tracker().current_directional_watch(now=now)
        if watch is None or watch.episode_at == self._last_emitted_armed_watch_episode_at:
            return
        primary_p = getattr(parsed_brief, "primary_p", None)
        if primary_p is None or primary_p < self._armed_setup_min_p:
            return
        self._pending_armed_setup = self._build_armed_setup_payload(watch, parsed_brief)
        self._last_emitted_armed_watch_episode_at = watch.episode_at

    @staticmethod
    def _build_armed_setup_payload(
        watch: "bias_tracker.DirectionalWatch", parsed_brief: "ParsedBrief"
    ) -> dict:
        """Assemble the in-memory ARMED_SETUP advisory payload (Telegram-only).

        Each ``Alt.activation`` and the ``invalidation`` are rendered back to their
        canonical Contract-2 token via ``bias_tracker._trigger_token`` so the card
        speaks the same trigger vocabulary as the directive.
        """
        alternatives = [
            {
                "activation": bias_tracker._trigger_token(alt.activation),
                "bias": alt.bias,
                "p": alt.p,
            }
            for alt in (parsed_brief.alternatives or [])
        ]
        return {
            "direction": watch.direction,
            # Concise descriptor for the card; the raw arming directive stays available on
            # DirectionalWatch.source_trigger for any future consumer.
            "source_trigger": f"squeeze_watch:{watch.direction}",
            "primary_p": parsed_brief.primary_p,
            "primary_bias": parsed_brief.bias,
            "invalidation": bias_tracker._trigger_token(parsed_brief.invalidation),
            "alternatives": alternatives,
        }

    def consume_pending_armed_setup(self) -> dict | None:
        """Return and clear the pending ARMED_SETUP advisory payload (P1).

        Mirrors ``_consume_pending_macro_fallback``: the main loop calls this right
        after ``generate_signal`` (on the NO_SIGNAL path too) and, when non-None,
        formats + broadcasts the advisory. ``None`` on the common no-arm-edge path.
        """
        payload = self._pending_armed_setup
        self._pending_armed_setup = None
        return payload

    def _maybe_build_hunt_directive(self, *, now: datetime | None = None) -> str:
        """Compose the ``<hunt_directive>`` priming block when a watch is armed (P2).

        Self-gating so ``generate_signal`` can call it unconditionally: ``""``
        becomes NO kwarg under the conditional-kwargs idiom, so the prompt stays
        byte-identical unless ``AI_HUNT_DIRECTIVE_ENABLED`` and a watch is armed
        within TTL. The block permits a LOW-tier emission in the armed direction
        only, with every gate intact, and vanishes the cycle the watch disarms.

        Read-only, and ``now`` is injectable for tests. The TTL clock is
        ``armed_at``, refreshed on every same-direction re-state, so the 180 min
        bound runs from the macro's LAST re-state rather than from first arm.
        """
        if not self._hunt_directive_enabled:
            return ""
        watch = self._active_bias_tracker().current_directional_watch(now=now)
        if watch is None or watch.direction not in ("LONG", "SHORT"):
            return ""
        return self._render_hunt_directive(watch.direction)

    @staticmethod
    def _render_hunt_directive(direction: str) -> str:
        """Render the static ``<hunt_directive>`` block for an armed ``direction``.

        Authored in the trader skill's voice and REFERENCES the skill's existing
        ``## LOW Tier Emission Profile`` + GATE sections by name (Decision 11) rather
        than duplicating their rules. Ends with a blank line so the splice keeps
        ``<macro_brief>`` on its own line.
        """
        opposite = "SHORT" if direction == "LONG" else "LONG"
        return (
            f'<hunt_directive direction="{direction}">\n'
            f"A DirectionalWatch is ARMED {direction}. This is a PRIMING directive, not a\n"
            f"trade command — the standing bias is hunting a {direction} entry; help find or\n"
            f"reject it. This cycle:\n"
            f"- ACTIVELY score the {direction}-aligned entry: enumerate the preconditions a\n"
            f"  durable {direction} needs and report which are MET vs MISSING right now,\n"
            f"  citing the specific evidence for each inside <analysis>.\n"
            f"- The armed direction lowers the emission bar to LOW tier in {direction} ONLY:\n"
            f"  you MAY emit a LOW {direction} on a single durable dimension with a named\n"
            f'  TRIGGER ANCHOR per your "## LOW Tier Emission Profile". This relaxes NOTHING\n'
            f"  else.\n"
            f"- Every GATE stays UNCHANGED and fully in force: GATE 1 (macro alignment),\n"
            f"  GATE 4 / 4b (adverse-flow / exhaustion), GATE 5 (stop-hunt), GATE 6 (target\n"
            f"  sourcing), GATE 7 (invalidation specificity). If the {direction} entry cannot\n"
            f"  clear them — or no tight (≤5-tick) reversal-stop anchor can be named — output\n"
            f"  NO SIGNAL; never force the armed side.\n"
            f"- This hunt DISARMS the instant an opposing terminal confirmation fires or the\n"
            f"  standing bias FLIPS against {direction}. On either, discard this directive: a\n"
            f"  {opposite} is then the sanctioned handoff, not a violation.\n"
            f"</hunt_directive>\n\n"
        )

    def _maybe_build_active_position(self, instrument: str) -> tuple[str, dict | None]:
        """Return ``(rendered_block, active_signal)`` for reversal surfacing (P5).

        Returns ``("", None)`` — which the conditional-kwargs idiom turns into NO
        kwarg ⇒ the signal prompt is BYTE-IDENTICAL — unless
        ``AI_REVERSAL_SURFACING_ENABLED`` AND there is a LIVE directional position on
        ``instrument`` (an ACTIVE LONG/SHORT with >=1 UNHIT target; a fully-hit
        ladder = closed position ⇒ excluded). The most-recent such signal is treated
        as "the position" (Decision 5 keeps at most one side live). ``active_signal``
        is returned so ``generate_signal`` can LABEL a later reversal emission and
        invalidate the prior side. Read-only + defensive: never mutates registry
        state, never raises.
        """
        if not self._reversal_surfacing_enabled:
            return "", None
        try:
            active = self._select_active_position(instrument)
            if active is None:
                return "", None
            # Render via the PromptBuilder staticmethod on the CLASS (not the
            # injected ``self.prompts``, which may be a stub) so the pure formatter
            # is reused without coupling to the builder instance's concrete type.
            return PromptBuilder._format_active_position(active), active
        except Exception:  # pragma: no cover — advisory context must not abort signal
            logger.warning("active_position build failed", exc_info=True)
            return "", None

    @staticmethod
    def _has_unhit_target(targets: object) -> bool:
        """True while the ladder still holds a target nothing has hit."""
        return any(
            isinstance(t, dict) and not t.get("hit")
            for t in (targets or [])
        )

    def _select_active_position(self, instrument: str) -> dict | None:
        """Pick the LIVE directional position on ``instrument`` (P5 selection).

        A candidate is an ACTIVE LONG/SHORT signal on the instrument with >=1 UNHIT
        target — a fully-hit or target-less ladder is a closed/unmanageable position
        and is EXCLUDED (so reversal surfacing never fires against an already-closed
        trade). The most-recent candidate by emission timestamp wins; ``None`` when no
        live position exists.
        """
        candidates = [
            s
            for s in self._active_signals.values()
            if s.get("status") == "ACTIVE"
            and s.get("instrument") == instrument
            and s.get("signal_type") in ("LONG", "SHORT")
            and self._has_unhit_target(s.get("targets"))
        ]
        if not candidates:
            return None
        return max(candidates, key=self._signal_recency_key)

    @staticmethod
    def _signal_recency_key(signal: dict) -> datetime:
        """UTC-aware emission-time sort key for picking the most-recent signal.

        Parses the ISO ``timestamp``; a missing / naive / malformed value floors to
        ``datetime.min`` (UTC) so it never wins the ``max`` and comparisons never
        raise on a naive-vs-aware mix.
        """
        ts = signal.get("timestamp")
        parsed: datetime | None = None
        if isinstance(ts, datetime):
            parsed = ts
        elif isinstance(ts, str):
            try:
                parsed = datetime.fromisoformat(ts)
            except ValueError:
                parsed = None
        if parsed is None:
            return datetime.min.replace(tzinfo=timezone.utc)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed

    async def _invalidate_opposing_active_signals(
        self, instrument: str, new_side: str, now: datetime
    ) -> None:
        """Invalidate prior opposite-side ACTIVE signals on a reversal emit (Decision 5).

        A new directional signal that opposes a live position INVALIDATES the prior
        opposite-side ACTIVE signal(s) on the same instrument: ``status`` →
        ``INVALIDATED``, persisted (so a restart does not rehydrate them ACTIVE and
        resume crossing levels), and SURFACED via a ``REVERSED`` ``SignalUpdated``
        (reusing the existing signal-update broadcast + its LOW-tier gate). Never
        auto-manages price — this is bookkeeping + surfacing tied to the opposing
        emission. Best-effort per signal; the caller wraps it so a failure never
        aborts the emit.

        Signals with no unhit target (fully-hit or target-less ladders) are
        skipped — they are closed records, mirroring ``_select_active_position``.
        """
        opposite = "SHORT" if new_side == "LONG" else "LONG"
        for prior in list(self._active_signals.values()):
            if prior.get("status") != "ACTIVE":
                continue
            if prior.get("instrument") != instrument:
                continue
            if prior.get("signal_type") != opposite:
                continue
            if not self._has_unhit_target(prior.get("targets")):
                # Fully-hit or target-less ladder = a CLOSED position record
                # (mirrors _select_active_position) — a completed trade must not
                # be relabelled INVALIDATED/REVERSED by a later opposing emit.
                continue
            prior["status"] = "INVALIDATED"
            # Plan 4 §1.11: terminalise the prior signal's measurement path BEFORE
            # persisting, so the one write captures both the status flip and the
            # terminal telemetry.
            if self._path_sampler is not None:
                prior_path = prior.get("placement_path")
                if isinstance(prior_path, dict):
                    self._path_sampler.observe_terminal(prior_path, "REVERSED", now)
            await self._persist_signal_mutation(prior)
            try:
                await self.event_bus.publish(
                    SignalUpdated(
                        signal_id=prior.get("id"),
                        update_type="REVERSED",
                        timestamp=now,
                        instrument=prior.get("instrument"),
                        signal_type=prior.get("signal_type"),
                        confidence=prior.get("confidence"),
                    )
                )
            except Exception:  # pragma: no cover — surfacing must not abort emit
                logger.warning(
                    "reversal surface publish failed for %s",
                    prior.get("id"),
                    exc_info=True,
                )

    async def generate_signal(
        self,
        instrument: str,
        *,
        specialist_panel: str = "",
        macro_brief_override: tuple[str, "ParsedBrief | None"] | None = None,
        ctx_override: dict | None = None,
        fusion_panel: "FusionPanel | None" = None,
        brief_producer: str | None = None,
    ) -> dict | None:
        """Full two-stage signal generation pipeline.

        Stage 1 (macro/DeepSeek): regime, context, directional bias
        Stage 2 (micro/DeepSeek): microstructure confirmation → signal

        Holiday adjustments:
        - CLOSED: No signals generated (returns None)
        - EARLY_CLOSE: Confidence multiplied by 0.7
        - LOW_LIQUIDITY: Confidence multiplied by 0.8

        Every call (except market-CLOSED short-circuits) produces exactly one
        row in ``signal_attempts`` for Phase 2 measurement; see
        ``signal_lab/IMPLEMENTATION_PLAN.md``.
        """
        start_perf = time.perf_counter()
        ctx: dict | None = None
        macro_result: BriefGenerationResult | None = None
        response_provider: str | None = None
        response_model: str | None = None
        signal_trigger: str | None = None
        bias_status: BiasStatus | None = None
        # S09: stake out this slot's LLM deadline ONCE, reset in the finally. It
        # bounds the LLM CHAINS ONLY, so a slot can still overrun on a stalled DB or
        # a hung broadcast; the unbudgeted 20% is headroom, not a guarantee.
        deadline_token = _LLM_SLOT_DEADLINE.set(
            time.monotonic() + self._llm_slot_budget_seconds
            if self._llm_slot_budget_seconds is not None
            else None
        )
        try:
            # 1. Build context. The paired shadow streams pass the SAME captured
            # snapshot so control and specialist evaluate identical indicators for a
            # fair G4 comparison; prod passes None and builds its own.
            ctx = ctx_override if ctx_override is not None else await self.context.build_context(instrument)

            # 1b. Check for market closure
            holiday = ctx.get("macro", {}).get("holiday")
            if holiday and holiday.get("type") == "CLOSED":
                logger.info(
                    "Signal generation blocked: market closed for %s",
                    holiday.get("name", "holiday"),
                )
                # Intentionally not recorded as an attempt — this is an upstream
                # market-hours gate, not a pipeline outcome we want histogrammed.
                return None

            # 1c. Derive trigger from context (computed once, reused for all outcomes).
            # The standing SQUEEZE watch (read-only from the tracker) contributes a
            # SQUEEZE_SETUP annotation trigger when armed (Phase F).
            squeeze_watch_dir, _ = self._current_squeeze_watch()
            signal_trigger = extract_trigger(ctx, squeeze_watch=squeeze_watch_dir)

            # 2. Stage 1: reuse the cached canonical brief rather than regenerating a
            # macro pass every cycle. A cold-start fallback alert is surfaced below
            # via macro_result. The shadow path supplies the brief explicitly.
            if macro_brief_override is not None:
                macro_brief, parsed_brief = macro_brief_override
                macro_result = None
            else:
                macro_brief, parsed_brief = await self._ensure_canonical_brief(ctx)
                macro_result = self._consume_pending_macro_fallback()

            # 2b. Get real-time UOA context if available
            uoa_context = ""
            if self._uoa_signal_provider is not None:
                uoa_context = self._uoa_signal_provider.format_for_ai_context()
                if uoa_context:
                    logger.debug("UOA context added to signal prompt (%d chars)", len(uoa_context))

            # 2c. Does the standing structural bias still hold (Contract 5)? Stateful:
            # a trigger must persist N cycles after its edge, and the unconfirmed
            # window reads HOLDS. A malformed directive yields INVALIDATED_AMBIGUOUS.
            try:
                bias_status = self._active_bias_tracker().evaluate(parsed_brief, ctx)
            except Exception:  # pragma: no cover — defensive
                logger.warning("Bias-status evaluation failed; defaulting to malformed", exc_info=True)
                bias_status = BiasStatus("INVALIDATED_AMBIGUOUS", None, "malformed_brief")

            # 2c-bis. Expose the SQUEEZE watch on the context dict so it lands in
            # the attempt context_payload automatically (Phase D), mirroring how
            # bias_status/bias_fired_trigger flow to record_attempt.
            ctx["bias"] = {
                "squeeze_watch": bias_status.squeeze_watch,
                "squeeze_watch_armed_minutes": bias_status.squeeze_watch_armed_minutes,
            }

            # 2c-ter. ARMED_SETUP advisory (P1), self-gated. On a fresh arm-edge it
            # stashes a NON-EXECUTABLE advisory the main loop broadcasts. Guarded
            # because an advisory must never break signal generation.
            try:
                self._maybe_stash_armed_setup(parsed_brief)
            except Exception:  # pragma: no cover — advisory failure must not abort
                logger.warning("ARMED_SETUP stash failed", exc_info=True)

            # 2d. When the standing bias no longer HOLDS, flag a debounced brief
            # refresh for the main loop. This cycle still generates off the current
            # directive; the refresh re-caches out-of-band with Telegram muted.
            if macro_brief_override is None and bias_status.status != "HOLDS":
                self._pending_brief_refresh = bias_status

            # 3. Stage 2: micro signal. The kwarg is passed ONLY when a panel is
            # present, so the prod call keeps the builder's default render. A present
            # panel injects the fused ledger and flips raw sections to evidence-only.
            signal_panel_kwargs = (
                {"specialist_panel": specialist_panel} if specialist_panel else {}
            )
            # 3b. HuntDirective (P2), self-gated. When a watch is armed it primes the
            # micro to hunt the armed direction, LOW-tier armed side only and all
            # GATEs intact. Guarded because priming must never abort generation.
            try:
                hunt_directive = self._maybe_build_hunt_directive()
            except Exception:  # pragma: no cover — priming block must not abort signal
                logger.warning("HuntDirective build failed", exc_info=True)
                hunt_directive = ""
            signal_hunt_kwargs = (
                {"hunt_directive": hunt_directive} if hunt_directive else {}
            )
            # 3c. Reversal-against-position surfacing (P5), self-gated. Injects an
            # <active_position> FACT block so the micro weighs an OPPOSING setup under
            # the reversal-bar discipline. ``active_signal`` is reused after the parse.
            active_position_block, active_signal = self._maybe_build_active_position(
                instrument
            )
            signal_active_position_kwargs = (
                {"active_position": active_position_block}
                if active_position_block
                else {}
            )
            # 3d. Phase 4b (D2): the directive PRODUCES the candidate and the micro
            # call is skipped outright. Gated on the flag AND on provenance, so an
            # LLM-authored directive falls through to the micro. D23, mech log.
            mech_produced = self._mech_candidate_enabled and brief_producer == "mech"
            if self._mech_candidate_enabled and not mech_produced:
                logger.warning(
                    "Mech candidate SKIPPED for %s: the directive was not produced "
                    "mechanically (producer=%s) — falling back to the micro so an "
                    "LLM-authored directive is not emitted as a mechanical signal",
                    instrument,
                    brief_producer or "unknown",
                )
            if mech_produced:
                signal = self._build_mech_candidate(
                    parsed_brief, ctx, bias_status, instrument=instrument
                )
                # Bind a micro_result of the SAME shape rather than guarding each of
                # its later uses. Zero tokens is not a placeholder: no LLM ran, which
                # is the whole point.
                micro_result = BriefGenerationResult(
                    content=signal["raw_response"],
                    provider="mech",
                    model="mech-directive-v1",
                )
                response_provider = micro_result.provider
                response_model = micro_result.model
                response_text = micro_result.content
            else:
                system, user = self.prompts.build_signal_prompt(
                    ctx,
                    macro_brief=macro_brief,
                    uoa_context=uoa_context,
                    bias_status=bias_status,
                    **signal_panel_kwargs,
                    **signal_hunt_kwargs,
                    **signal_active_position_kwargs,
                )
                micro_result = await self._generate_text_with_fallback(
                    system,
                    user,
                    generation_type="Signal",
                    primary_provider=self._micro_provider,
                    primary_model=self._micro_model,
                    fallback_models=self._micro_fallback_models,
                    temperature=0.25,
                    max_tokens=6144,
                    reasoning_effort=self._micro_reasoning_effort,
                    top_p=0.85,
                    frequency_penalty=0.2,
                )
                response_provider = micro_result.provider
                response_model = micro_result.model

                # Strip <analysis> reasoning block before parsing / persistence
                response_text = _strip_analysis_block(micro_result.content)

                # 4. Parse
                signal = self._parse_signal_response(response_text, ctx)

            # 4-clamp. Front-run placement: pull any target sitting at/beyond a
            # Tier-A/B block to its placement price (spec 1.4). LONG/SHORT with
            # parsed targets only; never raises.
            if signal.get("signal_type") in ("LONG", "SHORT") and signal.get("targets"):
                self._clamp_targets_to_blocks(signal, ctx)

            # Emission decision (Plan 1): capture the PRE-veto declared tier E4 reads.
            # The veto below mutates signal["confidence"], and reading the mutated one
            # would double-count it with P1. Mode-guarded so legacy adds no key.
            if self._emission_mode != "legacy":
                signal["declared_confidence"] = signal["confidence"]

            # 4a. Phase 3b pre-trade veto, downgrade-only: a fired veto caps the tier
            # one step and the signal still emits. Retired for a MECHANICALLY produced
            # candidate, keyed on ``mech_produced``. D16, D18, D23, D31 in the mech log.
            sig_type = signal.get("signal_type", "")
            veto_downgrade_reason: str | None = None
            veto_unavailable = False
            if self._signal_veto_enabled and not mech_produced and sig_type in ("LONG", "SHORT"):
                veto_result = await self._veto_signal(
                    response_text, sig_type, signal.get("confidence")
                )
                if veto_result == VETO_UNAVAILABLE:
                    # The veto did NOT run. Fail closed (S09): the marker is persisted
                    # so P1 is charged and B1 can fire. The tier is NOT downgraded; a
                    # downgrade answers a veto that FOUND something. See 4c.
                    veto_unavailable = True
                    veto_downgrade_reason = VETO_UNAVAILABLE
                elif veto_result is not None:
                    original_confidence = str(signal.get("confidence") or "LOW").upper()
                    downgraded_confidence = _VETO_DOWNGRADE.get(
                        original_confidence, "LOW"
                    )
                    # P1 needs the reason in every mode, so capture it
                    # unconditionally. In enforce the code owns the tier, so the veto
                    # no longer mutates confidence and the DOWNGRADED log is suppressed.
                    veto_downgrade_reason = veto_result
                    if self._emission_mode != "enforce":
                        signal["confidence"] = downgraded_confidence
                        logger.info(
                            "Signal DOWNGRADED for %s: %s→%s (%s)",
                            instrument,
                            original_confidence,
                            downgraded_confidence,
                            veto_result,
                        )
                        # The tier cap moved under an already-placed stop, so geometry
                        # is re-derived against the tier the signal will publish at.
                        # Reached only when the re-plan finds no stop at all.
                        if downgraded_confidence != original_confidence and not (
                            self._apply_mechanical_geometry(signal, ctx)
                        ):
                            logger.info(
                                "Mechanical geometry declined %s after the veto "
                                "downgrade to %s: no usable stop",
                                instrument,
                                downgraded_confidence,
                            )
                            signal["signal_type"] = "NO_SIGNAL"
                            signal["failed_gate"] = _NO_MECHANICAL_STOP_GATE

            # 4b. Apply holiday confidence adjustment
            if holiday:
                holiday_type = holiday.get("type")
                if holiday_type == "EARLY_CLOSE":
                    signal["holiday_adjustment"] = 0.7
                    signal["holiday_reason"] = holiday.get("name")
                elif holiday_type == "LOW_LIQUIDITY":
                    signal["holiday_adjustment"] = 0.8
                    signal["holiday_reason"] = holiday.get("name")

            if signal.get("signal_type") == "NO_SIGNAL":
                logger.info("AI analysis: NO SIGNAL for %s", instrument)
                await self._record_attempt_safely(
                    instrument=instrument,
                    outcome=signal_attempts.OUTCOME_NO_SIGNAL,
                    ctx=ctx,
                    signal=signal,
                    macro_result=macro_result,
                    micro_provider=response_provider,
                    micro_model=response_model,
                    latency_ms=_elapsed_ms(start_perf),
                    trigger=signal_trigger,
                    bias_status=bias_status,
                )
                return None

            # 4c. Emission decision (Plan 1). CHOKE POINT, after NO_SIGNAL and before
            # store. Shadow persists without changing behaviour, enforce adds the
            # GATED block, legacy skips. A conversion crash returns None, never drops.
            emission_decision = None
            if self._emission_mode != "legacy":
                emission_decision = self._decide_emission_safely(
                    signal=signal,
                    ctx=ctx,
                    sig_type=sig_type,
                    parsed_brief=parsed_brief,
                    bias_status=bias_status,
                    veto_reason=veto_downgrade_reason,
                    fusion_panel=fusion_panel,
                )
                if veto_unavailable and emission_decision is not None:
                    # Stamp the un-run veto onto the RECORDED decision in shadow too,
                    # so decision_json can never say emit=true for a cycle enforce
                    # blocks. Added in the adapter because decide_emission is locked.
                    emission_decision = replace(
                        emission_decision,
                        emit=False,
                        primary_reason=_VETO_UNAVAILABLE_GATE,
                        gates={**emission_decision.gates, "B0": "FAIL"},
                    )
                if veto_unavailable and self._emission_mode == "enforce":
                    # HARD BLOCK. The P1 penalty above is a score nudge, not a
                    # guarantee: a strong enough signal clears the floor anyway. This
                    # holds even when the adapter crashed and returned None.
                    signal["failed_gate"] = _VETO_UNAVAILABLE_GATE
                    if emission_decision is not None:
                        signal["emission_decision"] = emission_decision.to_json()
                    logger.error(
                        "EMISSION-GATED instrument=%s primary=%s (veto did not run; "
                        "failing closed)",
                        instrument,
                        _VETO_UNAVAILABLE_GATE,
                    )
                    await self._record_attempt_safely(
                        instrument=instrument,
                        outcome=signal_attempts.OUTCOME_GATED,
                        ctx=ctx,
                        signal=signal,
                        macro_result=macro_result,
                        micro_provider=response_provider,
                        micro_model=response_model,
                        veto_reason=veto_downgrade_reason,
                        latency_ms=_elapsed_ms(start_perf),
                        trigger=signal_trigger,
                        bias_status=bias_status,
                        decision_json=(
                            json.dumps(emission_decision.to_json())
                            if emission_decision is not None
                            else None
                        ),
                    )
                    return None
                if emission_decision is not None:
                    signal["emission_decision"] = emission_decision.to_json()
                    # Plan 4 shadow: log construction.divergence when the counterfactual
                    # would block or re-tier against the base decision. Observational
                    # only; never changes emit, tier or payload here.
                    if (
                        self._construction_mode == "shadow"
                        and emission_decision.construction is not None
                    ):
                        behavioral_block = not emission_decision.emit
                        if (
                            emission_decision.construction_would_block != behavioral_block
                            or emission_decision.counterfactual_tier
                            != emission_decision.final_tier
                        ):
                            logger.warning(
                                "construction.divergence instrument=%s would_block=%s "
                                "base_block=%s cf_reason=%s cf_tier=%s base_tier=%s "
                                "cf_net=%.2f base_net=%.2f",
                                instrument,
                                emission_decision.construction_would_block,
                                behavioral_block,
                                emission_decision.construction_primary_reason,
                                emission_decision.counterfactual_tier,
                                emission_decision.final_tier,
                                emission_decision.counterfactual_net,
                                emission_decision.net,
                            )
                    if self._emission_mode == "enforce":
                        if emission_decision.emit:
                            # EMIT: the code owns the tier (replaces the LLM tier).
                            prior_tier = str(signal.get("confidence") or "LOW").upper()
                            signal["confidence"] = emission_decision.final_tier
                            # The tier reaches the ladder ONLY through the risk cap,
                            # and moves it BOTH ways: a LOW lifted to MEDIUM re-opens
                            # the cap as surely as a HIGH cut to LOW closes it.
                            if self._retier_moves_the_cap(
                                prior_tier, emission_decision.final_tier
                            ):
                                if not self._apply_mechanical_geometry(signal, ctx):
                                    signal["failed_gate"] = _NO_MECHANICAL_STOP_GATE
                                    logger.warning(
                                        "EMISSION-GATED instrument=%s primary=%s tier=%s "
                                        "(no usable stop after the code-owned re-tier)",
                                        instrument,
                                        _NO_MECHANICAL_STOP_GATE,
                                        emission_decision.final_tier,
                                    )
                                    await self._record_attempt_safely(
                                        instrument=instrument,
                                        outcome=signal_attempts.OUTCOME_GATED,
                                        ctx=ctx,
                                        signal=signal,
                                        macro_result=macro_result,
                                        micro_provider=response_provider,
                                        micro_model=response_model,
                                        veto_reason=veto_downgrade_reason,
                                        latency_ms=_elapsed_ms(start_perf),
                                        trigger=signal_trigger,
                                        bias_status=bias_status,
                                        decision_json=json.dumps(
                                            emission_decision.to_json()
                                        ),
                                    )
                                    return None
                                # The re-planned ladder is the one that emits, so it is
                                # the one H4 has to answer (D548). None keeps the first
                                # decision, matching the adapter's inert contract.
                                redecided = self._decide_emission_safely(
                                    signal=signal,
                                    ctx=ctx,
                                    sig_type=sig_type,
                                    parsed_brief=parsed_brief,
                                    bias_status=bias_status,
                                    veto_reason=veto_downgrade_reason,
                                    fusion_panel=fusion_panel,
                                )
                                if redecided is not None:
                                    emission_decision = redecided
                                    signal["emission_decision"] = emission_decision.to_json()
                        if not emission_decision.emit:
                            # GATED: the code-owned decision blocks the signal.
                            signal["failed_gate"] = emission_decision.primary_reason
                            logger.warning(
                                "EMISSION-GATED instrument=%s primary=%s tier=%s net=%.2f",
                                instrument,
                                emission_decision.primary_reason,
                                emission_decision.final_tier,
                                emission_decision.net,
                            )
                            await self._record_attempt_safely(
                                instrument=instrument,
                                outcome=signal_attempts.OUTCOME_GATED,
                                ctx=ctx,
                                signal=signal,
                                macro_result=macro_result,
                                micro_provider=response_provider,
                                micro_model=response_model,
                                veto_reason=veto_downgrade_reason,
                                latency_ms=_elapsed_ms(start_perf),
                                trigger=signal_trigger,
                                bias_status=bias_status,
                                decision_json=json.dumps(emission_decision.to_json()),
                            )
                            return None
                        # The re-decision at :1647 can move the tier, and only
                        # signal["confidence"] reaches the ladder's cap, so a
                        # disagreement here is a reporting one (D558).
                        if emission_decision.final_tier != signal.get("confidence"):
                            logger.warning(
                                "EMISSION-TIER-DIVERGENCE instrument=%s row=%s "
                                "payload=%s net=%.2f",
                                instrument,
                                signal.get("confidence"),
                                emission_decision.final_tier,
                                emission_decision.net,
                            )
                        # Stamped last: it says the LLM declared a tier, and the
                        # re-decision above reads it into E4.
                        signal["confidence_explicit"] = True
                    elif (
                        not emission_decision.emit
                        or emission_decision.final_tier != signal.get("confidence")
                    ):
                        logger.warning(
                            "EMISSION-DIVERGENCE instrument=%s would_block=%s "
                            "primary=%s tier=%s declared=%s net=%.2f",
                            instrument,
                            not emission_decision.emit,
                            emission_decision.primary_reason,
                            emission_decision.final_tier,
                            signal.get("declared_confidence"),
                            emission_decision.net,
                        )

            # 5. Store. Human-readable id: source-tz DDMMYY, session abbreviation, and
            # a per-session sequence. Race-free because save runs before the next emit
            # under the single signal-loop coroutine.
            now = datetime.now(timezone.utc)
            session = session_abbrev(ctx.get("session"))
            src_date = source_date_for(now)
            seq = (
                await self._repo.count_signals_for_session(
                    f"{src_date.strftime('%d%m%y')}{session}"
                )
                + 1
            )
            signal["id"] = build_signal_code(src_date, session, seq)
            signal["instrument"] = instrument
            signal["ai_provider"] = micro_result.provider
            signal["ai_model"] = micro_result.model
            # macro_result is only populated on a cold-start cache miss that
            # switched providers; on warm-cache cycles the canonical brief's
            # provenance was recorded when the brief itself was generated.
            signal["macro_provider"] = macro_result.provider if macro_result else None
            signal["macro_model"] = macro_result.model if macro_result else None
            signal["macro_fallback_alert"] = macro_result.fallback_alert if macro_result else None
            signal["macro_brief"] = macro_brief
            signal["prompt_tokens"] = micro_result.prompt_tokens
            signal["completion_tokens"] = micro_result.completion_tokens
            signal["timestamp"] = datetime.now(timezone.utc).isoformat()
            signal["status"] = "ACTIVE"
            signal["raw_response"] = response_text

            # Add UOA directional summary if available
            if self._uoa_signal_provider is not None:
                uoa_summary = self._uoa_signal_provider.get_directional_summary(minutes=5)
                signal["uoa_bias"] = uoa_summary.get("net_bias")
                signal["uoa_confidence"] = uoa_summary.get("confidence", 0.0)

            emitted_at = datetime.now(timezone.utc)
            if self._should_suppress_directional_signal(signal, emitted_at):
                await self._record_attempt_safely(
                    instrument=instrument,
                    outcome=signal_attempts.OUTCOME_EMITTED,
                    ctx=ctx,
                    signal=signal,
                    macro_result=macro_result,
                    micro_provider=response_provider,
                    micro_model=response_model,
                    veto_reason=veto_downgrade_reason,
                    latency_ms=_elapsed_ms(start_perf),
                    trigger=signal_trigger,
                    bias_status=bias_status,
                    suppressed_duplicate=True,
                    decision_json=(
                        json.dumps(emission_decision.to_json())
                        if emission_decision is not None
                        else None
                    ),
                )
                logger.info(
                    "Signal suppressed (same-direction cooldown): %s %s confidence=%s",
                    signal.get("signal_type"),
                    instrument,
                    signal.get("confidence"),
                )
                return None

            # 5b. Reversal-against-position label and invalidation (P5, Decision 5).
            # An emitted signal opposing a live position is labelled, and the prior
            # opposite side is invalidated. Bookkeeping: it never manages price.
            if active_signal is not None and signal.get("signal_type") in ("LONG", "SHORT"):
                active_side = str(active_signal.get("signal_type") or "")
                if active_side in ("LONG", "SHORT") and signal["signal_type"] != active_side:
                    signal["reversal_against_position"] = True
                    try:
                        await self._invalidate_opposing_active_signals(
                            instrument, signal["signal_type"], now
                        )
                    except Exception:  # pragma: no cover — surfacing must not abort emit
                        logger.warning("reversal invalidation failed", exc_info=True)

            # Plan 4 §1.11: attach the measurement-only placement path (shadow/
            # enforce only). Re-parses the RAW entry-zone bounds so the observer
            # can detect a true entry activation; legacy adds no such keys.
            if self._path_observer_active:
                emission_price = bias_tracker.current_price_from_context(ctx)
                self._init_placement_path(signal, response_text, emitted_at, emission_price)

            self._active_signals[signal["id"]] = signal

            # 6. Publish event with full signal data
            await self.event_bus.publish(
                SignalGenerated(
                    signal_id=signal["id"],
                    instrument=instrument,
                    signal_type=signal.get("signal_type", ""),
                    timestamp=datetime.now(timezone.utc),
                    full_signal=signal,  # Include complete SignalModel data
                )
            )

            logger.info(
                "Signal generated: %s %s (confidence=%s, bias=%s, micro=%s/%s, %d cached prompt tok)",
                signal.get("signal_type"),
                instrument,
                signal.get("confidence"),
                bias_status.status,
                micro_result.provider,
                micro_result.model,
                micro_result.cached_tokens,
            )

            signal["trigger"] = signal_trigger
            await self._record_attempt_safely(
                instrument=instrument,
                outcome=signal_attempts.OUTCOME_EMITTED,
                ctx=ctx,
                signal=signal,
                macro_result=macro_result,
                micro_provider=response_provider,
                micro_model=response_model,
                veto_reason=veto_downgrade_reason,
                latency_ms=_elapsed_ms(start_perf),
                trigger=signal_trigger,
                bias_status=bias_status,
                suppressed_duplicate=False,
                decision_json=(
                    json.dumps(emission_decision.to_json())
                    if emission_decision is not None
                    else None
                ),
            )
            self._last_directional_emission[instrument] = (
                emitted_at,
                str(signal.get("signal_type", "")),
                str(signal.get("confidence", "LOW")).upper(),
            )
            return signal

        except Exception as exc:
            logger.exception("Signal generation failed for %s", instrument)
            await self._record_attempt_safely(
                instrument=instrument,
                outcome=signal_attempts.OUTCOME_PIPELINE_ERROR,
                ctx=ctx,
                signal=None,
                macro_result=macro_result,
                micro_provider=response_provider,
                micro_model=response_model,
                error_class=type(exc).__name__,
                # The class alone is not diagnosable: 683 rows of bare "RuntimeError"
                # cost a source dive because str(exc) only reached logger.exception,
                # and container logs die on recreate. Truncation is the writer's job.
                error_message=str(exc) or None,
                latency_ms=_elapsed_ms(start_perf),
                trigger=signal_trigger,
                bias_status=bias_status,
            )
            return None
        finally:
            _LLM_SLOT_DEADLINE.reset(deadline_token)

    def note_regime_transition(self, event) -> None:
        """Plan 2 §1.5: retain ALIGNED PRICE ONSET/REVERSAL transitions.

        Called ONLY by main's single ``on_regime_transition`` handler after its
        decide→send→INSERT sequence — never by a second EventBus subscription.
        Non-qualifying events (other kinds, other grades, VOL axis) are ignored;
        entries older than the align decay are pruned on write.
        """
        try:
            if getattr(event, "axis", None) != "PRICE":
                return
            if getattr(event, "kind", None) not in ("ONSET", "REVERSAL"):
                return
            conjunction = getattr(event, "conjunction", None) or {}
            if conjunction.get("grade") != "ALIGNED":
                return
            self._recent_regime_onsets.append(event)
            self._prune_regime_onsets(datetime.now(timezone.utc))
        except Exception:  # pragma: no cover — advisory path must never raise
            logger.exception("note_regime_transition failed (ignored)")

    def _prune_regime_onsets(self, now: datetime) -> None:
        horizon = timedelta(minutes=self._regime_align_decay_minutes)
        self._recent_regime_onsets = [
            evt
            for evt in self._recent_regime_onsets
            if isinstance(getattr(evt, "timestamp", None), datetime)
            and now - evt.timestamp <= horizon
        ]

    def _current_aligned_onset_direction(self, now: datetime) -> str | None:
        """Most-recent unexpired ALIGNED onset/reversal direction, else None.

        REVERSAL arms on the NEW label direction (already stamped on the
        event's ``direction``); if both directions remain in the window, the
        most recent event wins (§1.5).
        """
        self._prune_regime_onsets(now)
        if not self._recent_regime_onsets:
            return None
        latest = max(self._recent_regime_onsets, key=lambda evt: evt.timestamp)
        return latest.direction

    def _decide_emission_safely(
        self,
        *,
        signal: dict,
        ctx: dict,
        sig_type: str,
        parsed_brief: "ParsedBrief | None",
        bias_status: "BiasStatus | None",
        veto_reason: str | None,
        fusion_panel: "FusionPanel | None",
    ) -> "EmissionDecision | None":
        """Build EmissionInputs from live locals and run the pure Plan-1 decision.

        TOTAL by contract: any extraction failure is swallowed and returns None so
        a conversion crash never drops an otherwise-emitted signal (shadow
        inertness). ``decide_emission`` is itself pure + total; this wrapper only
        guards the ctx/dict extraction. Returns the decision with ``mode`` stamped
        (frozen dataclass ⇒ stamped via ``replace``).
        """
        try:
            from ..products import get_active_product
            from ..signals.emission import (
                EmissionInputs,
                EmissionParams,
                decide_emission,
                snapshot_inputs,
            )

            product = get_active_product()
            live_price = bias_tracker.current_price_from_context(ctx)

            # Plan 4 construction (Commit 2). Build ONE menu from the same ctx the
            # prompt used and assess the UNCHANGED parsed signal; in shadow it only
            # rides the decision as telemetry. The pure module is total.
            construction_assessment = None
            construction_mode = "legacy"
            if self._construction_mode != "legacy" and self._construction_params is not None:
                from ..signals.construction import (
                    assess_construction,
                    build_construction_menu,
                )

                menu = build_construction_menu(
                    ctx, datetime.now(timezone.utc), self._construction_params
                )
                construction_assessment = assess_construction(
                    signal,
                    menu,
                    live_price,
                    self._construction_params,
                    require_declaration=self._construction_mode == "enforce",
                )
                construction_mode = self._construction_mode
            opposite = "SHORT" if sig_type == "LONG" else "LONG"
            if fusion_panel is not None:
                panel_aligned = int(fusion_panel.dimensions_for_bias(sig_type))
                panel_opposed = int(fusion_panel.dimensions_for_bias(opposite))
            else:
                panel_aligned = None
                panel_opposed = None

            if parsed_brief is not None:
                brief_bias = parsed_brief.bias
                brief_conviction = parsed_brief.conviction
                brief_dims = parsed_brief.dimensions_aligned
                brief_malformed = bool(parsed_brief.malformed)
                alt_biases = [
                    alt.bias
                    for alt in (parsed_brief.alternatives or [])
                    if getattr(alt, "bias", None) is not None
                ]
            else:
                brief_bias = None
                brief_conviction = None
                brief_dims = None
                brief_malformed = False
                alt_biases = []

            status = bias_status.status if bias_status is not None else "HOLDS"
            flipped_to_bias = (
                bias_status.new_bias
                if (bias_status is not None and status == "FLIPPED")
                else None
            )

            # The same object the ladder was built from, so the H4 floor check and
            # geometry's own floor read one number rather than two copies (D548).
            geometry_params = self._geometry_params()
            inputs = EmissionInputs(
                sig_type=sig_type,
                entry=signal.get("entry_price"),
                stop=signal.get("stop_loss"),
                targets=[t["price"] for t in signal["targets"]],
                declared_confidence=str(signal.get("declared_confidence") or "LOW"),
                confidence_explicit=bool(signal.get("confidence_explicit")),
                live_price=live_price,
                # H4 multiplies these two together, so they come from one object
                # or the floor is measured in a tick the ladder never used.
                tick_size=(
                    geometry_params.tick
                    if geometry_params is not None
                    else product.tick_size
                ),
                entry_distance_pts=product.emission_entry_distance_pts,
                min_t1_ticks=(
                    geometry_params.min_t1_ticks if geometry_params is not None else 0
                ),
                brief_bias=brief_bias,
                brief_conviction=brief_conviction,
                brief_dimensions_aligned=brief_dims,
                brief_malformed=brief_malformed,
                alt_biases=alt_biases,
                flipped_to_bias=flipped_to_bias,
                bias_status=status,
                veto_reason=veto_reason,
                panel_aligned=panel_aligned,
                panel_opposed=panel_opposed,
                aligned_onset_direction=self._current_aligned_onset_direction(
                    datetime.now(timezone.utc)
                ),
                construction_mode=construction_mode,
                construction=construction_assessment,
                candles_15m_state=_candles_15m_state(ctx, datetime.now(timezone.utc)),
            )
            decision = decide_emission(inputs, EmissionParams())
            return replace(
                decision,
                mode=self._emission_mode,
                inputs=snapshot_inputs(inputs),
            )
        except Exception:  # pragma: no cover — defensive; must never drop a signal
            logger.exception(
                "emission-decision adapter failed for %s (shadow-inert; signal "
                "unaffected)",
                signal.get("instrument"),
            )
            return None

    async def _record_attempt_safely(
        self,
        *,
        instrument: str,
        outcome: str,
        ctx: dict | None,
        signal: dict | None,
        macro_result: BriefGenerationResult | None,
        micro_provider: str | None,
        micro_model: str | None,
        veto_reason: str | None = None,
        error_class: str | None = None,
        error_message: str | None = None,
        latency_ms: int | None = None,
        trigger: str | None = None,
        bias_status: BiasStatus | None = None,
        suppressed_duplicate: bool | None = None,
        decision_json: str | None = None,
    ) -> None:
        """Best-effort persistence of an attempt row. Never raises."""
        try:
            signal = signal or {}
            reading = self._atr_reading()
            attempt_id = await self._repo.record_attempt(
                instrument=instrument,
                outcome=outcome,
                context=ctx,
                signal_id=signal.get("id"),
                signal_type=signal.get("signal_type"),
                confidence=signal.get("confidence"),
                failed_gate=signal.get("failed_gate"),
                decision_json=decision_json,
                bias_status=(bias_status.status if bias_status is not None else None),
                bias_fired_trigger=(
                    bias_status.fired_trigger if bias_status is not None else None
                ),
                veto_reason=veto_reason,
                error_class=error_class,
                error_message=error_message,
                macro_provider=(macro_result.provider if macro_result else None),
                macro_model=(macro_result.model if macro_result else None),
                micro_provider=micro_provider,
                micro_model=micro_model,
                latency_ms=latency_ms,
                trigger=trigger,
                macro_brief_failed=(
                    bool(macro_result.fallback_alert)
                    if macro_result is not None and not macro_result.content
                    else None
                ),
                macro_brief_failure_reason=(
                    macro_result.fallback_alert[:200]
                    if macro_result is not None
                    and not macro_result.content
                    and macro_result.fallback_alert
                    else None
                ),
                suppressed_duplicate=suppressed_duplicate,
                # D377(1). Stamped here, not at the seven call sites, so every
                # outcome carries it. Emission does not gate on the ATR: the
                # volatility floor fails open when it is absent (D520).
                atr_points=reading.points,
                atr_reason=reading.reason,
                # Lineage kwargs are passed ONLY when set, by the specialist shadow
                # cycle. Prod has none, so its record_attempt signature is untouched.
                **(self._pending_signal_lineage or {}),
            )
            # On a paired shadow attempt the cycle is joinable ONLY when this row
            # actually landed with a positive id; anything else keeps the cycle
            # incomplete. Prod has no pending lineage, so this never fires there.
            if self._pending_signal_lineage:
                self._pending_attempt_ok = isinstance(attempt_id, int) and attempt_id > 0
        except Exception:  # pragma: no cover — defensive
            if self._pending_signal_lineage:
                self._pending_attempt_ok = False
            logger.exception(
                "Failed to record signal attempt (instrument=%s outcome=%s)",
                instrument,
                outcome,
            )

    def _should_suppress_directional_signal(
        self, signal: dict, now: datetime
    ) -> bool:
        """Suppress a same-direction, non-escalating repeat inside the cooldown."""
        if self._signal_dedup_window <= timedelta(0):
            return False
        signal_type = str(signal.get("signal_type", "")).upper()
        if signal_type not in ("LONG", "SHORT"):
            return False
        instrument = str(signal.get("instrument", ""))
        previous = self._last_directional_emission.get(instrument)
        if previous is None:
            return False
        previous_at, previous_type, previous_confidence = previous
        if signal_type != previous_type or now - previous_at >= self._signal_dedup_window:
            return False
        confidence = str(signal.get("confidence", "LOW")).upper()
        return _CONFIDENCE_RANK.get(confidence, 0) <= _CONFIDENCE_RANK.get(
            previous_confidence, 0
        )

    def _active_bias_tracker(self):
        """The bias tracker for the in-flight signal call.

        On the prod (and plain-shadow) path there is no pending lineage, so this is
        the default ``_bias_tracker`` — byte-identical. On the paired specialist
        shadow path the in-flight ``signal_stream`` (control / specialist) selects an
        INDEPENDENT per-stream tracker so each stream accumulates its own N-cycle
        confirmation without the other stream re-priming it. Lazily created.
        """
        lineage = self._pending_signal_lineage
        if not lineage:
            return self._bias_tracker
        stream = lineage.get("signal_stream")
        if not stream:
            return self._bias_tracker
        tracker = self._stream_bias_trackers.get(stream)
        if tracker is None:
            tracker = bias_tracker.BiasStatusTracker(self._bias_flip_confirmation_cycles)
            self._stream_bias_trackers[stream] = tracker
        return tracker

    def _current_squeeze_watch(self) -> tuple[str, int]:
        """Read the bias tracker's standing SQUEEZE watch for the brief prompt.

        Returns ``(direction, armed_minutes)`` — ``("NONE", 0)`` when no watch is
        armed or the watch has aged past its TTL. Read-only: the tracker's state
        is owned by Phase D, so this never mutates it (the TTL disarm itself
        happens inside ``evaluate`` on the next signal cycle).
        """
        tracker = self._active_bias_tracker()
        direction = getattr(tracker, "_squeeze_watch_dir", None)
        armed_at = getattr(tracker, "_squeeze_watch_armed_at", None)
        if direction is None or armed_at is None:
            return "NONE", 0
        age_minutes = (datetime.now(timezone.utc) - armed_at).total_seconds() / 60.0
        if age_minutes > bias_tracker.SQUEEZE_WATCH_TTL_MINUTES:
            return "NONE", 0
        return direction, max(0, int(age_minutes))

    async def generate_brief_result(
        self,
        instrument: str,
        *,
        specialist_panel: str = "",
        ctx: dict | None = None,
        cache: bool = True,
        previous_daily: str | None = None,
        mech_override: "MechDirective | None" = None,
        mech_inputs_json: str | None = None,
        mech_now: datetime | None = None,
    ) -> BriefGenerationResult | None:
        """Generate a market brief with provider retry and fallback metadata.

        ``specialist_panel`` (empty on prod) injects the rendered fused panel and
        flips raw sections to ``<evidence_only>``; it is byte-identical when
        empty. ``ctx`` lets the shadow path reuse a context. ``cache`` False keeps
        the brief out of prod's ``_latest_canonical_brief``, the shadow path
        owning its own. ``previous_daily`` injects a carry-forward block.

        ``mech_override`` (Plan 3 §D.1) makes the mechanical synthesizer
        canonical: the brain LLM and all of its context work are skipped and the
        result is built from the rendered directive. Only the two specialist
        cycle methods pass it; every other caller gets the brain path unchanged.
        ``mech_now`` is the cycle clock that stamps the narrative envelope's reference.
        """
        try:
            if mech_override is not None:
                # Plan 3 §D.1 cycle-produced override: the synthesizer is canonical, so
                # skip ALL brain-path work and return here. Those reads are pure but
                # wasted, and in ``mech`` mode they are latency every cycle forever.
                content = (
                    mech_override.digest_text + "\n\n" + mech_override.directive_block
                )
                # Parse via the NORMAL parser (not a bypass) so the rendered block is
                # proven grammatical, reusing the same None->malformed fallback stanza.
                parsed = bias_tracker.parse_brief_directive(content)
                if parsed is None:
                    parsed = ParsedBrief(
                        regime=None,
                        bias=None,
                        conviction=None,
                        primary_p=None,
                        dimensions_aligned=None,
                        invalidation=None,
                        malformed=True,
                        raw=content,
                    )
                # No LLM ran: zero tokens, provider stamped mech, no fallback alert.
                # This return skips the ``if cache:`` stanza below, which is a no-op
                # anyway because both override call sites pass cache=False (D23).
                mech_result = BriefGenerationResult(
                    content=content,
                    provider="mech",
                    model="mech-directive-v1",
                    prompt_tokens=0,
                    completion_tokens=0,
                    cached_tokens=0,
                    total_tokens=0,
                    parsed_brief=parsed,
                    directive=mech_override,
                )
                if not self._narrative_enabled:
                    return mech_result
                return await self._narrate(
                    mech_result, mech_override, mech_inputs_json, mech_now
                )
            if ctx is None:
                ctx = await self.context.build_context(instrument)

            uoa_summary_text: str | None = None
            if self._uoa_signal_provider is not None:
                events = self._uoa_signal_provider.get_recent_events(minutes=480)
                formatted = self._uoa_summary_generator.generate_from_events(events)
                uoa_summary_text = self._uoa_summary_generator.format_for_prompt(formatted)
                logger.debug(
                    "UOA summary for brief: %d events, bias=%s",
                    formatted.total_unusual_trades,
                    formatted.positioning_bias.value,
                )

            sw_dir, sw_minutes = self._current_squeeze_watch()
            # Pass specialist_panel ONLY when present so the prod brief call is
            # byte-identical (default render) and existing stubs are unaffected.
            brief_panel_kwargs = (
                {"specialist_panel": specialist_panel} if specialist_panel else {}
            )
            if previous_daily:
                brief_panel_kwargs["previous_daily"] = previous_daily
            # A3: conditional kwarg ⇒ dark brief USER render byte-identical.
            brief_detector_kwargs = (
                {"value_reject_detector_active": True}
                if self._value_reject_detector_active
                else {}
            )
            # Cross-market sibling block (WP7d): best-effort, staleness-guarded and
            # bulkheaded, so any failure leaves the brief on its own evidence. Passed
            # only when non-empty, which keeps the GC render unchanged.
            cross_context_block = ""
            if self._cross_context is not None:
                try:
                    rendered = await asyncio.wait_for(
                        self._cross_context.render(),
                        timeout=_CROSS_CONTEXT_TIMEOUT_S,
                    )
                    if rendered:
                        cross_context_block = rendered
                except Exception:
                    logger.debug("cross-context block unavailable", exc_info=True)
            brief_cross_kwargs = (
                {"cross_context": cross_context_block} if cross_context_block else {}
            )
            system, user = self.prompts.build_brief_prompt(
                ctx,
                uoa_summary_text,
                squeeze_watch=sw_dir,
                squeeze_watch_armed_minutes=sw_minutes,
                **brief_panel_kwargs,
                **brief_detector_kwargs,
                **brief_cross_kwargs,
            )
            result = await self._generate_brief_text_with_fallback(
                system,
                user,
                brief_type="Market brief",
            )
            # Strip <analysis> reasoning block before parsing / delivery. The
            # in-pass self-audit now lives in the market_macro skill, so there
            # is no separate critique/revise round-trip here.
            result.content = _strip_analysis_block(result.content)

            # Parse the Contract-1 <brief_directive> and cache the canonical tuple. A
            # None parse still caches, as a malformed ParsedBrief, so the signal loop
            # reads alignment as unproven rather than regenerating every cycle.
            parsed = bias_tracker.parse_brief_directive(result.content)
            if parsed is None:
                parsed = ParsedBrief(
                    regime=None,
                    bias=None,
                    conviction=None,
                    primary_p=None,
                    dimensions_aligned=None,
                    invalidation=None,
                    malformed=True,
                    raw=result.content,
                )
            # The shadow path passes cache=False so the FUSED brief never touches
            # prod's cache or bias tracker; the parsed directive rides back on the
            # result for the shadow caller to cache and validate.
            result.parsed_brief = parsed
            if cache:
                self._latest_canonical_brief = (result.content, parsed)
                self._last_brief_refresh = datetime.now(timezone.utc)
                # Every successful generation is a fresh map, so reset the tracker and
                # let the next cycle re-prime. Otherwise a still-true fired token
                # re-flags a refresh every debounce window on the same map.
                self._bias_tracker.reset()

            return result
        except Exception:
            logger.exception("Brief generation failed")
            return None

    async def generate_brief(self, instrument: str) -> str | None:
        """Generate a market brief using the macro model (DeepSeek).

        Includes UOA summary from prior session/overnight if available.
        """
        result = await self.generate_brief_result(instrument)
        if result is None:
            return None
        return result.content

    async def _narrate(
        self,
        mech_result: BriefGenerationResult,
        directive: "MechDirective",
        inputs_json: str | None,
        now: datetime | None = None,
    ) -> BriefGenerationResult:
        """Replace the mech digest with accepted LLM prose; any failure keeps ``mech_result``.

        Every outcome carries its shadow envelope (plan step 12), stamped with ``now``.
        """
        # Local, like the mech_directive imports: the specialists package imports this module.
        from . import narrative
        from .narrative_validator import validate

        try:
            bound = narrative.bound_values(directive, inputs_json)
            system_prompt, user_prompt = narrative.build_prompt(directive, bound)
            async with asyncio.timeout(_NARRATIVE_TIMEOUT_SECONDS):
                reply = await self._generate_brief_text_with_fallback(
                    system_prompt,
                    user_prompt,
                    brief_type="Narrative brief",
                    max_tokens=_NARRATIVE_MAX_TOKENS,
                )
            try:
                result = narrative.parse_reply(reply.content)
            except ValueError as exc:
                logger.warning("Narrative reply unparseable (%s); mech digest kept", exc)
                unparseable = narrative.envelope(
                    "rejected", directive, bound, inputs_json, now, reason="unparseable_reply"
                )
                return replace(mech_result, narrative_envelope=unparseable)
            verdict = validate(result, directive, bound)
            if not verdict.accepted:
                logger.warning("Narrative rejected (%s); mech digest kept", verdict.reason)
                rejected = narrative.envelope(
                    "rejected",
                    directive,
                    bound,
                    inputs_json,
                    now,
                    prose=result.prose,
                    reason=verdict.reason,
                )
                return replace(mech_result, narrative_envelope=rejected)
            content = narrative.substitute(result.prose, bound) + "\n\n" + directive.directive_block
            accepted = narrative.envelope(
                "accepted", directive, bound, inputs_json, now, prose=result.prose
            )
        except (Exception, TimeoutError):
            logger.warning("Narrative failed; mech digest kept", exc_info=True)
            failed = narrative.envelope("provider_failure", directive, {}, inputs_json, now)
            return replace(mech_result, narrative_envelope=failed)
        # The block is the mech block verbatim and check 0 keeps the prose free of a
        # second one, so the mech parse is the parse of the delivered text.
        return replace(
            reply,
            content=content,
            parsed_brief=mech_result.parsed_brief,
            directive=directive,
            narrative_envelope=accepted,
        )

    def _build_mech_directive_safely(
        self, instrument, fusion, panel, ctx, *, ladder=None, now=None
    ):
        """Build the mechanical directive for the bias cycle (Plan 3 §B.2). Best-effort.

        Returns ``(directive, inputs_json)``, and ``(None, None)`` when
        ``brief_mode == "llm"`` or on any failure, in which case the cycle persists
        no B.3 row and behaves as before. The snapshot rides back with the directive
        rather than on ``self`` so the two can never be paired across cycles (D504
        item 2). Built BEFORE ``generate_brief_result`` so §D.1 can pass the
        directive as ``mech_override``.

        The squeeze carry is sourced from ``_current_squeeze_watch`` ON THE PROD
        ORCHESTRATOR through the ``brief_source`` seam, so ``BiasStatusTracker``
        stays the sole carry owner: this specialist orchestrator's own tracker
        never ingests a live directive, so reading ``self`` would always see None
        and archetype-D carry could never engage. The brain-prompt squeeze reads
        stay on ``self``, which keeps llm/shadow bytes unchanged.
        """
        if self._brief_mode == "llm":
            return None, None
        try:
            from ..products import get_active_product
            from .mech_directive import SqueezeCarry, SynthParams, synthesize_directive
            from .mech_inputs import build_synth_inputs, synth_inputs_json

            # ``ladder`` and ``now`` are the CYCLE's when it has them: the panel
            # classification, this distillation and the event ages inside it must age
            # against one instant, off one ladder read (council #21).
            if ladder is None:
                try:
                    ladder = self.context.delta_tracker.get_regime_ladder(instrument)
                except Exception:
                    ladder = {}
            sw_source = self._brief_source if self._brief_source is not None else self
            sw_dir, _sw_minutes = sw_source._current_squeeze_watch()
            carry = (
                SqueezeCarry(direction=sw_dir) if sw_dir in {"LONG", "SHORT"} else None
            )
            product = get_active_product()
            level_grid = getattr(self._specialist_runtime, "_level_grid", 2.0)
            inputs = build_synth_inputs(ctx, fusion, panel, ladder, product, now=now)
            params = SynthParams(tick_size=product.tick_size, level_grid=level_grid)
            return synthesize_directive(inputs, params, carry), synth_inputs_json(inputs)
        except Exception:  # pragma: no cover — defensive; mech path never breaks the cycle
            logger.warning(
                "mech-directive build failed (shadow-inert; cycle unaffected)",
                exc_info=True,
            )
            return None, None

    async def _persist_mech_directive_row(
        self,
        *,
        mech,
        cycle_id,
        panel_id,
        instrument,
        brief_mode,
        brain_parsed,
        brain_text=None,
        inputs_json=None,
        narrative_envelope=None,
    ) -> None:
        """Persist the B.3 mech-vs-brain diff row (Plan 3 §B.3). Best-effort.

        Called only in non-``llm`` modes, AFTER the canonical brief is parsed.
        ``brief_mode`` is the EFFECTIVE mode this row is written under, the C.1
        scope key, and is never inferred from NULL brain fields:
          * ``"shadow"``: ``brain_*`` from the SAME cycle's canonical brain, with
            ``brain_text`` NULL because that brief is already persisted.
          * ``"mech"``: brain retired on the bias path, so every ``brain_*`` is
            NULL by design and no reference call is made.
          * ``"mech_shadow"``: both from the §1.9 reference call, NULL on failure.
        A failure here NEVER alters the canonical brief or its persistence.
        """
        if mech is None:
            return
        try:
            from ..signals import repository as _repo

            bp = brain_parsed
            await _repo.save_staging_mech_directive(
                mech,
                brief_mode=brief_mode,
                cycle_id=cycle_id,
                panel_id=panel_id,
                instrument=instrument,
                brain_regime=getattr(bp, "regime", None) if bp is not None else None,
                brain_bias=getattr(bp, "bias", None) if bp is not None else None,
                brain_conviction=(
                    getattr(bp, "conviction", None) if bp is not None else None
                ),
                brain_primary_p=(
                    getattr(bp, "primary_p", None) if bp is not None else None
                ),
                brain_malformed=(bool(bp.malformed) if bp is not None else None),
                brain_text=brain_text,
                inputs_json=inputs_json,
                narrative_envelope=narrative_envelope,
            )
        except Exception:  # pragma: no cover — defensive; mech path never breaks the cycle
            logger.warning(
                "mech-directive persist failed (shadow-inert; cycle unaffected)",
                exc_info=True,
            )

    def _read_session_points(self, instrument: str) -> float | None:
        """The session's price change in points. None with no provider or on a fault."""
        provider = getattr(self, "_session_change", None)
        if provider is None:
            return None
        try:
            return provider.get_session_points()
        except Exception:
            logger.exception("specialist.session_points_failed instrument=%s", instrument)
            return None

    def _read_regime_ladder(self, instrument: str) -> dict:
        """The cycle's ONE regime-ladder read. ``{}`` on any failure."""
        try:
            return self.context.delta_tracker.get_regime_ladder(instrument)
        except Exception:
            return {}

    def _build_mech_panel(self, ctx: dict, cycle_id: str, *, ladder: dict, now):
        """A ``SpecialistPanel`` classified from ctx, with no LLM call (Phase 5).

        Uses ``classify_panel_findings``, NOT ``classify_all``: the panel contract
        requires all six keys, a key with no input being a typed DEFER rather
        than absent, because fusion and persistence both count over the dict.

        Call accounting is stamped honestly: ``invoked_keys`` is empty and ALL SIX
        keys land in ``no_call_keys`` (D14, council F18). The three tuples
        partition the panel's keys by what each COST, and a mechanical key that
        answers costs nothing exactly like one that defers, so filtering on
        ``degraded`` stopped them summing to six. The Phase 7 gauges read them.

        ``ladder`` and ``now`` come from the cycle, so this panel, the directive
        distilled from it and the parity line describe one instant (council #21).
        """
        from .mech_dimensions import classify_panel_findings
        from .specialists.runtime import SpecialistPanel

        findings = classify_panel_findings(ctx, ladder, now)
        return SpecialistPanel(
            findings=findings,
            generated_at=time.time(),
            cycle_id=cycle_id,
            invoked_keys=(),
            cache_hit_keys=(),
            no_call_keys=tuple(findings),
            latency_by_key={},
        )

    def _apply_mech_dimensions(self, panel, ctx: dict, *, ladder: dict, now):
        """Return ``(panel_the_directive_is_built_from, parity_or_None)``.

        Council #4. Phase 4a swapped inside ``build_synth_inputs``, so it reached
        only ``findings``: the counts and flow vote still came from ``fuse_panel``,
        and conviction derives from those, so a "mechanical" directive could carry
        an LLM's tier. Swapping the PANEL, before fusion, makes it all-or-nothing.

        MEASURING and PUTTING IN FORCE are separate, and the flag answers only
        the first. Under ``llm``/``shadow`` the BRAIN is canonical and is handed
        ``render_panel_block``, so swapping there would rewrite its own prompt
        and kill the cycle on the repair. The swap is gated on the mech panel
        BEING canonical; the comparison runs in every mode, a measurement
        conditional on the switch it informs being worthless. An already-
        mechanical panel is not re-classified (council #10).
        """
        if not self._mech_dimensions_enabled:
            return panel, None
        if not getattr(panel, "invoked_keys", ()):
            # No paid call was made for this panel, so no LLM authored it: it is
            # already the mechanical one (or an empty/failed panel, which a
            # re-classification would not improve).
            return panel, None

        from dataclasses import replace as _replace

        from .mech_dimensions import classify_panel_findings
        from .mech_inputs import compare_findings, log_findings_parity

        mech_findings = classify_panel_findings(ctx, ladder, now)
        parity = compare_findings(panel.findings, mech_findings)
        log_findings_parity(parity)
        if self._brief_mode not in {"mech", "mech_shadow"}:
            return panel, parity
        return _replace(panel, findings=mech_findings), parity

    async def _run_panel_stage(self, instrument: str, *, cycle_mode: str) -> PanelStage | None:
        import uuid as _uuid

        from ..signals import repository as _repo
        from .specialists import fuse_panel

        if self._specialist_runtime is None:
            return None

        # Phase 4a made the 2026-07-30 ruling's premise false: there IS now a
        # mechanical specialist, so the cycle no longer returns None when the LLM
        # switch is off. This is the gate that stranded the system. D11, mech log.
        from ..config import load_ai_config

        specialists_enabled = load_ai_config().specialist_enabled
        if not specialists_enabled and not self._mech_dimensions_enabled:
            return None

        cycle_id = str(_uuid.uuid4())
        log_scope = _PANEL_LOG_SCOPES.get(cycle_mode, "specialist_shadow")
        try:
            ctx = await self.context.build_context(instrument)
        except Exception:
            logger.exception("%s: context build failed", log_scope)
            return None

        # The cycle's clock and its ONE ladder read — shared by the panel
        # classification, the mech-dimensions swap and the distiller, so every
        # part of this directive describes the same instant (council #21).
        cycle_now = datetime.now(timezone.utc)
        ladder = self._read_regime_ladder(instrument)

        panel_start = time.perf_counter()
        if specialists_enabled:
            try:
                panel = await self._specialist_runtime.generate_panel(ctx, cycle_id=cycle_id)
            except Exception:
                logger.exception("%s: panel generation failed", log_scope)
                return None
            panel_provider = getattr(self._specialist_runtime, "_provider", None)
            panel_model = getattr(self._specialist_runtime, "_model", None)
        else:
            panel = self._build_mech_panel(ctx, cycle_id, ladder=ladder, now=cycle_now)
            panel_provider, panel_model = "mech", "mech-dimensions-v1"
        panel_latency_ms = _elapsed_ms(panel_start)
        degraded_count = sum(1 for f in panel.findings.values() if f.degraded)
        invoked_keys = getattr(panel, "invoked_keys", ())
        cache_hit_keys = getattr(panel, "cache_hit_keys", ())
        call_count = len(invoked_keys)
        cache_hit_count = len(cache_hit_keys)
        retry_total = sum(f.retry_count or 0 for f in panel.findings.values())
        cells = build_cells(ctx, session_points=self._read_session_points(instrument))
        findings_written = await _repo.save_staging_specialist_findings(
            panel,
            latency_ms=int(panel_latency_ms),
            provider=panel_provider,
            model=panel_model,
            instrument=instrument,
            cells=cells,
        )
        if not findings_written:
            logger.warning(
                "specialist_shadow: findings persistence failed (0 rows) — aborting "
                "cycle %s to avoid orphaned downstream rows",
                cycle_id,
            )
            return None

        # Phase 4a, corrected: swap the PANEL, not just the distiller's findings, and
        # do it AFTER the findings write, the only record of what the LLM panel said.
        # The accounting above stays with the panel that was actually generated.
        effective_panel, findings_parity = self._apply_mech_dimensions(
            panel, ctx, ladder=ladder, now=cycle_now
        )

        fusion = fuse_panel(
            effective_panel,
            emerging_enabled=self._flow_emerging_enabled,
            emerging_counts_lone_leg=self._flow_emerging_counts_lone_leg,
            level_grid=getattr(self._specialist_runtime, "_level_grid", 2.0),
        )
        if await _repo.save_staging_fusion_panel(
            fusion,
            cycle_id=cycle_id,
            cycle_mode=cycle_mode,
            instrument=instrument,
            findings_parity=findings_parity,
            findings_in_force=effective_panel is not panel,
        ) < 0:
            logger.warning(
                "specialist_shadow: fusion-panel persistence failed — aborting cycle %s",
                cycle_id,
            )
            return None

        await self.event_bus.publish(
            SpecialistCycleStored(cycle_id=cycle_id, cycle_mode=cycle_mode, timestamp=cycle_now)
        )
        return PanelStage(
            cycle_id=cycle_id,
            log_scope=log_scope,
            ctx=ctx,
            cycle_now=cycle_now,
            ladder=ladder,
            panel=panel,
            effective_panel=effective_panel,
            fusion=fusion,
            panel_latency_ms=panel_latency_ms,
            degraded_count=degraded_count,
            call_count=call_count,
            cache_hit_count=cache_hit_count,
            retry_total=retry_total,
        )

    async def _build_specialist_bias_cycle(
        self,
        instrument: str,
        *,
        source_killzone: str,
        session: str | None = None,
        monitoring=None,
        cycle_mode: str,
        previous_daily: str | None = None,
    ) -> SpecialistBiasCycleBuild | None:
        from ..signals import repository as _repo
        from .specialists import render_panel_block, validate_directive

        stage = await self._run_panel_stage(instrument, cycle_mode=cycle_mode)
        if stage is None:
            return None
        cycle_id = stage.cycle_id
        log_scope = stage.log_scope
        ctx = stage.ctx
        cycle_now = stage.cycle_now
        ladder = stage.ladder
        panel = stage.panel
        effective_panel = stage.effective_panel
        fusion = stage.fusion
        panel_latency_ms = stage.panel_latency_ms
        degraded_count = stage.degraded_count
        call_count = stage.call_count
        cache_hit_count = stage.cache_hit_count
        retry_total = stage.retry_total

        directive_repaired = False
        if monitoring is not None:
            try:
                monitoring.set_gauge("specialist.calls", float(call_count))
                monitoring.set_gauge("specialist.cache_hits", float(cache_hit_count))
                monitoring.set_gauge("specialist.degraded", float(degraded_count))
                monitoring.set_gauge("specialist.retry", float(retry_total))
                monitoring.set_gauge("specialist.panel_latency_ms", float(panel_latency_ms))
                for key, finding in panel.findings.items():
                    if finding.confidence is not None:
                        monitoring.set_gauge(
                            f"specialist.confidence.{key}", float(finding.confidence)
                        )
            except Exception:  # pragma: no cover — gauges never break the loop
                logger.debug("specialist_shadow: gauge publish failed", exc_info=True)

        # Both read the EFFECTIVE panel: the block must state the findings the
        # fusion header above it was computed from, and the directive must vote
        # on the same six.
        panel_block = render_panel_block(fusion, effective_panel)
        # Plan 3 §B.2: build the mechanical directive from the same fusion/panel/
        # ctx/ladder BEFORE the brief call (shadow-inert at Commit B — diffed only,
        # never overridden). None in llm mode / on any failure.
        mech_directive, mech_inputs_json = self._build_mech_directive_safely(
            instrument, fusion, effective_panel, ctx, ladder=ladder, now=cycle_now
        )
        shadow_brief_text = ""
        shadow_parsed = None
        directive_ok: bool | None = None
        brief_persisted = False
        resolved_code_dimensions_aligned = fusion.dimensions_aligned
        # Plan 3 §B.2/§D.1: under mech and mech_shadow the synthesizer is canonical,
        # so the built directive is passed as mech_override and the brain is skipped.
        # Shadow builds it but withholds it; a failed build falls back to the brain.
        mech_override_kwargs = (
            {
                "mech_override": mech_directive,
                "mech_inputs_json": mech_inputs_json,
                "mech_now": cycle_now,
            }
            if mech_directive is not None
            and self._brief_mode in {"mech", "mech_shadow"}
            else {}
        )
        brief_result = await self.generate_brief_result(
            instrument,
            specialist_panel=panel_block,
            ctx=ctx,
            cache=False,
            previous_daily=previous_daily,
            **mech_override_kwargs,
        )
        if brief_result is None or not brief_result.content:
            return None
        shadow_brief_text = brief_result.content
        shadow_parsed = brief_result.parsed_brief

        async def _reprompt(hint: str) -> str:
            repaired = await self.generate_brief_result(
                instrument,
                specialist_panel=panel_block + "\n<!-- " + hint + " -->",
                ctx=ctx,
                cache=False,
                previous_daily=previous_daily,
            )
            return repaired.content if repaired is not None else ""

        try:
            validation = await validate_directive(fusion, shadow_brief_text, _reprompt)
            directive_ok = validation.ok
            directive_repaired = validation.repaired
            resolved_code_dimensions_aligned = validation.code_count
            if validation.repaired and validation.repaired_text:
                shadow_brief_text = validation.repaired_text
                shadow_parsed = bias_tracker.parse_brief_directive(shadow_brief_text)
                if shadow_parsed is None:
                    shadow_parsed = ParsedBrief(
                        regime=None,
                        bias=None,
                        conviction=None,
                        primary_p=None,
                        dimensions_aligned=None,
                        invalidation=None,
                        malformed=True,
                        raw=shadow_brief_text,
                    )
        except Exception:
            logger.warning("specialist_shadow: directive validation errored", exc_info=True)
            directive_ok = False

        if directive_repaired and monitoring is not None:
            try:
                monitoring.set_gauge("specialist.directive_repair", 1.0)
            except Exception:  # pragma: no cover
                logger.debug("specialist_shadow: repair gauge failed", exc_info=True)

        if directive_ok:
            self._latest_shadow_canonical_brief = (shadow_brief_text, shadow_parsed)

        brief_result.content = shadow_brief_text
        brief_result.parsed_brief = shadow_parsed
        brief_persisted = await _repo.save_staging_market_brief(
            shadow_brief_text,
            panel_id=panel.panel_id,
            cycle_id=cycle_id,
            instrument=instrument,
            session=session,
            dimensions_aligned=(
                shadow_parsed.dimensions_aligned if shadow_parsed is not None else None
            ),
            code_dimensions_aligned=resolved_code_dimensions_aligned,
            directive_ok=directive_ok,
            directive_repaired=directive_repaired,
        ) >= 0
        # Plan 3 §B.2/§B.3/§1.9: persist the mech-vs-brain diff row. shadow reads
        # brain_* off this cycle, mech leaves them NULL, mech_shadow makes one extra
        # reference call binding a FRESH local so brief_result stays the mech result.
        brain_parsed_for_row = shadow_parsed
        brain_text_for_row: str | None = None
        if self._brief_mode == "mech":
            brain_parsed_for_row = None
        elif self._brief_mode == "mech_shadow" and mech_directive is not None:
            brain_parsed_for_row = None
            try:
                reference_result = await self.generate_brief_result(
                    instrument,
                    specialist_panel=panel_block,
                    ctx=ctx,
                    cache=False,
                    previous_daily=previous_daily,
                )
                if reference_result is None:
                    raise RuntimeError("reference brain brief returned None")
                brain_parsed_for_row = reference_result.parsed_brief
                brain_text_for_row = reference_result.content
            except Exception:
                logger.warning("MECH-SHADOW reference brain call failed", exc_info=True)
                brain_parsed_for_row = None
                brain_text_for_row = None
        await self._persist_mech_directive_row(
            mech=mech_directive,
            cycle_id=cycle_id,
            panel_id=panel.panel_id,
            instrument=instrument,
            brief_mode=self._brief_mode,
            brain_parsed=brain_parsed_for_row,
            brain_text=brain_text_for_row,
            inputs_json=mech_inputs_json,
            narrative_envelope=brief_result.narrative_envelope,
        )
        if not brief_persisted or directive_ok is not True or shadow_parsed is None:
            return None

        # A REPAIR demotes provenance, because repaired text is LLM prose re-parsed.
        # D23, mech log.
        brief_producer = directive_producer(brief_result, directive_repaired=directive_repaired)
        if brief_producer != "mech" and self._brief_mode in {"mech", "mech_shadow"}:
            logger.info(
                "%s: directive producer is LLM in %s mode (provider=%s repaired=%s) "
                "— the mechanical candidate will DECLINE this cycle rather than "
                "build from it",
                log_scope,
                self._brief_mode,
                brief_result.provider,
                directive_repaired,
            )

        return SpecialistBiasCycleBuild(
            snapshot=SpecialistBiasSnapshot(
                cycle_id=cycle_id,
                panel_id=panel.panel_id,
                source_killzone=source_killzone,
                generated_at=datetime.now(timezone.utc),
                panel_block=panel_block,
                brief_text=shadow_brief_text,
                parsed_brief=shadow_parsed,
                fusion_panel=fusion,
                producer=brief_producer,
            ),
            brief_result=brief_result,
            ctx=ctx,
            call_count=call_count,
            cache_hit_count=cache_hit_count,
            degraded_count=degraded_count,
            directive_ok=directive_ok,
            brief_persisted=brief_persisted,
            dimensions_aligned=resolved_code_dimensions_aligned,
        )

    async def generate_specialist_live_bias(
        self,
        instrument: str,
        *,
        source_killzone: str,
        session: str | None = None,
        monitoring=None,
        previous_daily: str | None = None,
    ) -> SpecialistBiasCycleBuild | None:
        from ..signals import repository as _repo

        build = await self._build_specialist_bias_cycle(
            instrument,
            source_killzone=source_killzone,
            session=session,
            monitoring=monitoring,
            cycle_mode="live_bias",
            previous_daily=previous_daily,
        )
        if build is None:
            return None
        build.cycle_complete = bool(
            await _repo.mark_specialist_cycle_complete(build.snapshot.cycle_id)
        )
        return build

    async def generate_specialist_half_hour(self, instrument: str) -> bool:
        """Store one panel and its fusion row between hourly cycles; no directive, no brief."""
        stage = await self._run_panel_stage(instrument, cycle_mode="half_hour")
        return stage is not None

    async def generate_specialist_shadow_cycle(
        self,
        instrument: str,
        *,
        source_killzone: str | None = None,
        session: str | None = None,
        monitoring=None,
    ) -> dict | None:
        """Drive ONE isolated specialist shadow cycle end-to-end (Phase 6c/6d).

        Only entered when a ``specialist_runtime`` is attached, so the prod path
        is byte-identical. Every write goes to the ``staging_*`` tables and prod's
        ``_latest_canonical_brief`` is NEVER touched.

        Pipeline: build the context once, generate and persist the findings (6a),
        fuse and persist the fusion panel (6b), render the fused panel, generate
        the shadow brief with it injected and validate its directive against the
        code-owned count before persisting and caching it (6c), then run TWO
        paired signals on one ``cycle_id``, a CONTROL on prod's raw-data directive
        with no panel and a SPECIALIST on the fused brief plus panel (6d).

        Returns a summary dict, or ``None`` on a build/panel failure. Never raises.
        """
        import uuid as _uuid

        from ..signals import repository as _repo
        from .specialists import fuse_panel, render_panel_block, validate_directive

        if self._specialist_runtime is None:
            return None

        # Operator ruling 2026-07-30: a shadow specialist cycle is an LLM call end to
        # end, so the no-LLM switch turns the lane OFF wholesale rather than degrading
        # it. There is no mechanical specialist on THIS path to fall back to.
        from ..config import load_ai_config

        if not load_ai_config().specialist_enabled:
            return None

        cycle_id = str(_uuid.uuid4())
        try:
            ctx = await self.context.build_context(instrument)
        except Exception:
            logger.exception("specialist_shadow: context build failed")
            return None

        # One clock and one ladder read for the cycle (council #21) — see the
        # live cycle for the reasoning.
        cycle_now = datetime.now(timezone.utc)
        ladder = self._read_regime_ladder(instrument)

        # 2. Panel fan-out + findings persistence (6a).
        panel_start = time.perf_counter()
        try:
            panel = await self._specialist_runtime.generate_panel(ctx, cycle_id=cycle_id)
        except Exception:
            logger.exception("specialist_shadow: panel generation failed")
            return None
        panel_latency_ms = _elapsed_ms(panel_start)
        degraded_count = sum(1 for f in panel.findings.values() if f.degraded)
        # The TRUE call count is the keys that issued a paid invocation, NOT the count
        # of non-degraded findings: a cache hit is non-degraded but made no call, and a
        # timed-out paid call is degraded but did. The runtime stamps it on the panel.
        invoked_keys = getattr(panel, "invoked_keys", ())
        cache_hit_keys = getattr(panel, "cache_hit_keys", ())
        call_count = len(invoked_keys)
        cache_hit_count = len(cache_hit_keys)
        retry_total = sum(f.retry_count or 0 for f in panel.findings.values())
        # Parent write (6a). A transient failure returns 0 rows, so ABORT rather than
        # orphan a fusion/brief/signal that cannot join back to its findings. An absent
        # cycle is the safe default; a half-connected row set would corrupt G2/G4.
        findings_written = await _repo.save_staging_specialist_findings(
            panel,
            latency_ms=int(panel_latency_ms),
            provider=getattr(self._specialist_runtime, "_provider", None),
            model=getattr(self._specialist_runtime, "_model", None),
            instrument=instrument,
        )
        if not findings_written:
            logger.warning(
                "specialist_shadow: findings persistence failed (0 rows) — aborting "
                "cycle %s to avoid orphaned downstream rows", cycle_id
            )
            return None

        # Phase 4a (council #4): swap the mech dimensions at the PANEL, after the
        # findings write and before fusion, so the dimension counts and the flow vote
        # come from the six findings the directive votes on. ``replace`` keeps panel_id.
        effective_panel, findings_parity = self._apply_mech_dimensions(
            panel, ctx, ladder=ladder, now=cycle_now
        )

        # 3. Fuse → persist the fusion panel (6b). On a persistence failure (-1) the
        # fusion parent is missing, so ABORT before generating a brief/signals that
        # would orphan against it.
        fusion = fuse_panel(
            effective_panel,
            emerging_enabled=self._flow_emerging_enabled,
            emerging_counts_lone_leg=self._flow_emerging_counts_lone_leg,
            level_grid=getattr(self._specialist_runtime, "_level_grid", 2.0),
        )
        if await _repo.save_staging_fusion_panel(
            fusion,
            cycle_id=cycle_id,
            cycle_mode="shadow_compare",
            instrument=instrument,
            findings_parity=findings_parity,
            findings_in_force=effective_panel is not panel,
        ) < 0:
            logger.warning(
                "specialist_shadow: fusion-panel persistence failed — aborting cycle %s",
                cycle_id,
            )
            return None

        # Phase 7 gauges — direct set_gauge calls (no event needed).
        directive_repaired = False
        if monitoring is not None:
            try:
                monitoring.set_gauge("specialist.calls", float(call_count))
                monitoring.set_gauge("specialist.cache_hits", float(cache_hit_count))
                monitoring.set_gauge("specialist.degraded", float(degraded_count))
                monitoring.set_gauge("specialist.retry", float(retry_total))
                monitoring.set_gauge("specialist.panel_latency_ms", float(panel_latency_ms))
                for key, f in panel.findings.items():
                    if f.confidence is not None:
                        monitoring.set_gauge(
                            f"specialist.confidence.{key}", float(f.confidence)
                        )
            except Exception:  # pragma: no cover — gauges never break the loop
                logger.debug("specialist_shadow: gauge publish failed", exc_info=True)

        # 4. Render the fused panel block (the EFFECTIVE panel — the block must
        # state the findings its own fusion header was computed from).
        panel_block = render_panel_block(fusion, effective_panel)

        # Plan 3 §B.2: build the mechanical directive BEFORE the brief call
        # (shadow-inert at Commit B — diffed only). None in llm mode / on failure.
        mech_directive, mech_inputs_json = self._build_mech_directive_safely(
            instrument, fusion, effective_panel, ctx, ladder=ladder, now=cycle_now
        )

        # 5. FUSED shadow brief + directive validation (6c).
        shadow_brief_text = ""
        shadow_parsed = None
        directive_ok: bool | None = None
        brief_persisted = False
        resolved_code_dimensions_aligned = fusion.dimensions_aligned
        # Plan 3 §B.2/§D.1: in mech / mech_shadow the synthesizer is canonical, so
        # mech_override skips the brain LLM. llm -> None; shadow -> built but withheld;
        # a failed mech build (None) falls back to the brain.
        mech_override_kwargs = (
            {
                "mech_override": mech_directive,
                "mech_inputs_json": mech_inputs_json,
                "mech_now": cycle_now,
            }
            if mech_directive is not None
            and self._brief_mode in {"mech", "mech_shadow"}
            else {}
        )
        brief_result = await self.generate_brief_result(
            instrument,
            specialist_panel=panel_block,
            ctx=ctx,
            cache=False,
            **mech_override_kwargs,
        )
        if brief_result is not None and brief_result.content:
            shadow_brief_text = brief_result.content
            shadow_parsed = brief_result.parsed_brief

            async def _reprompt(hint: str) -> str:
                # One repair: re-emit the brief with the code-owned count stated.
                repaired = await self.generate_brief_result(
                    instrument,
                    specialist_panel=panel_block + "\n<!-- " + hint + " -->",
                    ctx=ctx,
                    cache=False,
                )
                return repaired.content if repaired is not None else ""

            try:
                validation = await validate_directive(fusion, shadow_brief_text, _reprompt)
                directive_ok = validation.ok
                directive_repaired = validation.repaired
                resolved_code_dimensions_aligned = validation.code_count
                # On a repair, persist the CORRECTED brief, not the pre-repair one whose
                # directive disagreed. Re-parse so the shadow cache and the staging row
                # carry the matching ParsedBrief.
                if validation.repaired and validation.repaired_text:
                    shadow_brief_text = validation.repaired_text
                    shadow_parsed = bias_tracker.parse_brief_directive(shadow_brief_text)
                    if shadow_parsed is None:
                        shadow_parsed = ParsedBrief(
                            regime=None, bias=None, conviction=None, primary_p=None,
                            dimensions_aligned=None, invalidation=None,
                            malformed=True, raw=shadow_brief_text,
                        )
            except Exception:
                logger.warning("specialist_shadow: directive validation errored", exc_info=True)
                directive_ok = False

            if directive_repaired and monitoring is not None:
                try:
                    monitoring.set_gauge("specialist.directive_repair", 1.0)
                except Exception:  # pragma: no cover
                    logger.debug("specialist_shadow: repair gauge failed", exc_info=True)

            # "One repair then FAIL": a directive still disagreeing with the code count
            # after one repair is persisted for the audit but never consumed. Neither
            # the shadow cache nor a specialist signal is produced off it.
            if directive_ok:
                # Cache in the ISOLATED shadow cache (never prod's canonical cache).
                self._latest_shadow_canonical_brief = (shadow_brief_text, shadow_parsed)

            brief_persisted = await _repo.save_staging_market_brief(
                shadow_brief_text,
                panel_id=panel.panel_id,
                cycle_id=cycle_id,
                instrument=instrument,
                session=session,
                dimensions_aligned=(
                    shadow_parsed.dimensions_aligned if shadow_parsed is not None else None
                ),
                code_dimensions_aligned=resolved_code_dimensions_aligned,
                directive_ok=directive_ok,
                directive_repaired=directive_repaired,
            ) >= 0

            # Plan 3 §B.2/§B.3/§1.9: persist the mech-vs-brain diff row. shadow reads
            # brain_* off this cycle, mech leaves them NULL, mech_shadow makes one extra
            # reference call binding a FRESH local so the canonical result is untouched.
            brain_parsed_for_row = shadow_parsed
            brain_text_for_row: str | None = None
            if self._brief_mode == "mech":
                brain_parsed_for_row = None
            elif self._brief_mode == "mech_shadow" and mech_directive is not None:
                brain_parsed_for_row = None
                try:
                    reference_result = await self.generate_brief_result(
                        instrument, specialist_panel=panel_block, ctx=ctx, cache=False
                    )
                    if reference_result is None:
                        raise RuntimeError("reference brain brief returned None")
                    brain_parsed_for_row = reference_result.parsed_brief
                    brain_text_for_row = reference_result.content
                except Exception:
                    logger.warning(
                        "MECH-SHADOW reference brain call failed", exc_info=True
                    )
                    brain_parsed_for_row = None
                    brain_text_for_row = None
            await self._persist_mech_directive_row(
                mech=mech_directive,
                cycle_id=cycle_id,
                panel_id=panel.panel_id,
                instrument=instrument,
                brief_mode=self._brief_mode,
                brain_parsed=brain_parsed_for_row,
                brain_text=brain_text_for_row,
                inputs_json=mech_inputs_json,
                narrative_envelope=brief_result.narrative_envelope,
            )

        # 6. Paired control / specialist shadow signals on the same cycle_id (6d).
        # Without a persisted brief the cycle is unjoinable, so no paired signals are
        # generated off it. ``brief_persisted`` covers both no-content and write-failed.
        control_brief = (
            self._brief_source._latest_canonical_brief
            if self._brief_source is not None
            else None
        )
        # CONTROL: prod's raw-data directive read through the brief_source seam, no
        # panel, as the G4 baseline. A cold or failed prod canonical would make it a
        # no-macro-context signal, so the pairing is skipped rather than made unfair.
        prod_brief_warm = bool(control_brief and control_brief[0] and control_brief[0].strip())
        control_ran = False
        specialist_ran = False
        signals_ok = True
        if not brief_persisted:
            logger.warning(
                "specialist_shadow: shadow brief not persisted for cycle %s — skipping "
                "paired signals; cycle stays incomplete (no joinable brief row)",
                cycle_id,
            )
        else:
            if prod_brief_warm:
                _, control_ok = await self._run_paired_shadow_signal(
                    instrument,
                    cycle_id=cycle_id,
                    panel_id=panel.panel_id,
                    stream="control",
                    macro_brief_override=control_brief,
                    specialist_panel="",
                    ctx_override=dict(ctx),
                    fusion_panel=fusion,
                )
                control_ran = True
                signals_ok = signals_ok and control_ok
            else:
                logger.info(
                    "specialist_shadow: prod canonical brief cold/empty — skipping the "
                    "control paired signal this cycle (no fair G4 baseline)"
                )
            # SPECIALIST: the fused shadow brief plus the rendered panel, only once the
            # directive validated. Both streams get the same snapshot as a per-stream
            # shallow copy, so one stream's ct["bias"] write cannot bleed into the other.
            if directive_ok:
                _, specialist_ok = await self._run_paired_shadow_signal(
                    instrument,
                    cycle_id=cycle_id,
                    panel_id=panel.panel_id,
                    stream="specialist",
                    macro_brief_override=(shadow_brief_text, shadow_parsed),
                    specialist_panel=panel_block,
                    ctx_override=dict(ctx),
                    fusion_panel=fusion,
                )
                specialist_ran = True
                signals_ok = signals_ok and specialist_ok

        # Cycle-integrity mark (Phase 6): cycle_complete=True only when every step
        # landed and the cycle is fully joinable. Requiring BOTH streams excludes
        # cold-prod and failed-directive cycles, which are not like-for-like G4 rows.
        fully_connected = (
            brief_persisted
            and directive_ok is True
            and control_ran
            and specialist_ran
            and signals_ok
        )
        cycle_complete = False
        if fully_connected:
            # Only report complete when the completion update actually landed —
            # otherwise the fusion row still reads cycle_complete=False and counting
            # this cycle as complete would over-report G2/G4 coverage.
            cycle_complete = bool(await _repo.mark_specialist_cycle_complete(cycle_id))

        return {
            "cycle_id": cycle_id,
            "panel_id": panel.panel_id,
            "calls": call_count,
            "cache_hits": cache_hit_count,
            "degraded": degraded_count,
            "dimensions_aligned": resolved_code_dimensions_aligned,
            "directive_ok": directive_ok,
            "cycle_complete": cycle_complete,
        }

    async def _run_paired_shadow_signal(
        self,
        instrument: str,
        *,
        cycle_id: str,
        panel_id: str,
        stream: str,
        macro_brief_override: tuple[str, "ParsedBrief | None"],
        specialist_panel: str,
        ctx_override: dict | None = None,
        fusion_panel: "FusionPanel | None" = None,
    ) -> tuple[dict | None, bool]:
        """Generate + persist ONE paired shadow signal (control or specialist).

        Stamps the cycle_id/panel_id/signal_stream lineage onto the attempt row
        (via ``_pending_signal_lineage``) and persists any EMITTED LONG/SHORT to
        ``staging_signals`` with the same lineage. ``ctx_override`` is the SAME
        captured snapshot passed to both paired streams so they evaluate the
        identical indicator context. Best-effort: never raises.

        Returns ``(signal, persisted_ok)``, the second being True only when this
        stream wrote a lineage ATTEMPT row and any emitted LONG/SHORT landed in
        ``staging_signals``. It is False on either write failing and also when NO
        attempt was written at all, as a CLOSED-market early return does, so the
        cycle_complete gate keeps that cycle out of the G2/G4 lineage.
        """
        from ..signals import repository as _repo

        self._pending_signal_lineage = {
            "cycle_id": cycle_id,
            "panel_id": panel_id,
            "signal_stream": stream,
        }
        # Fresh attempt-write health for THIS stream: False until a row lands. A
        # generate_signal path that records NO attempt (CLOSED market) leaves it False.
        self._pending_attempt_ok = False
        try:
            signal = await self.generate_signal(
                instrument,
                specialist_panel=specialist_panel,
                macro_brief_override=macro_brief_override,
                ctx_override=ctx_override,
                fusion_panel=fusion_panel,
            )
        except Exception:
            logger.exception("specialist_shadow: paired %s signal failed", stream)
            signal = None
        finally:
            self._pending_signal_lineage = None

        # The attempt row (every stream writes one via _record_attempt_safely) must
        # have landed for the stream to be fully joinable in the lineage. A failed
        # attempt write keeps the cycle incomplete even when no signal was emitted.
        persisted_ok = self._pending_attempt_ok
        if signal is not None and signal.get("signal_type") in ("LONG", "SHORT"):
            try:
                saved_id = await _repo.save_staging_signal(
                    signal, cycle_id=cycle_id, panel_id=panel_id, signal_stream=stream
                )
                # A non-positive id means the write did not land (defensive: the repo
                # may also return a sentinel rather than raise) — treat as a failure.
                # AND the attempt write must also have landed.
                persisted_ok = persisted_ok and saved_id is not None and saved_id > 0
            except Exception:
                logger.exception("specialist_shadow: save %s staging signal failed", stream)
                persisted_ok = False
        return signal, persisted_ok

    async def generate_daily_brief_result(
        self,
        instrument: str,
        *,
        ctx: dict | None = None,
        hourly_briefs: list[dict] | None = None,
        prior_daily: dict | str | None = None,
    ) -> BriefGenerationResult | None:
        """Generate a schema-validated daily recap brief."""
        try:
            if ctx is None:
                ctx = await self.context.build_context(instrument)
            system, user = self.prompts.build_daily_brief_prompt(
                ctx,
                hourly_briefs or [],
                prior_daily,
            )
            result = await self._generate_brief_text_with_fallback(
                system,
                user,
                brief_type="Daily brief",
                response_validator=_daily_brief_generation_quality_issue,
            )
            result.content = _strip_analysis_block(result.content)
            logger.info("Daily brief generated (%s/%s)", result.provider, result.model)
            return result
        except Exception:
            logger.exception("Daily brief generation failed")
            return None

    async def generate_weekly_brief_result(
        self,
        instrument: str,
        daily_briefs: list[dict],
    ) -> BriefGenerationResult | None:
        """Generate a weekly recap brief with provider retry and fallback metadata."""
        try:
            ctx = await self.context.build_context(instrument)
            system, user = self.prompts.build_weekly_brief_prompt(ctx, daily_briefs)
            result = await self._generate_brief_text_with_fallback(
                system,
                user,
                brief_type="Weekly brief",
            )
            result.content = _strip_analysis_block(result.content)
            logger.info("Weekly brief generated (%s/%s)", result.provider, result.model)
            return result
        except Exception:
            logger.exception("Weekly brief generation failed")
            return None

    async def generate_weekly_brief(self, instrument: str, daily_briefs: list[dict]) -> str | None:
        """Generate a weekly recap brief using the macro model (DeepSeek).

        Args:
            instrument: Active instrument identifier.
            daily_briefs: Daily briefs from SQLite for the current week.
        """
        result = await self.generate_weekly_brief_result(instrument, daily_briefs)
        if result is None:
            return None
        return result.content

    def set_uoa_detector(self, detector: UOADetector) -> None:
        """Set or update the UOA detector instance.

        Allows late binding of the detector after orchestrator creation.
        """
        self._uoa_detector = detector

    def set_uoa_signal_provider(self, provider: UOASignalProvider) -> None:
        """Set or update the UOA signal provider instance.

        Allows late binding of the provider after orchestrator creation.
        """
        self._uoa_signal_provider = provider

    # ── Phase 3: Pre-trade Veto ─────────────────────────────────────────────

    @staticmethod
    def _build_veto_system(opposite: str) -> str:
        """Build the veto-auditor system prompt for the active product.

        Persona site 9 (``{noun}``) + the LOW-tier stop-cap quantum
        (``{cap_ticks}``, §3 registry) parameterize per product; for GC the render
        is byte-identical to today (``gold futures (GC)`` / ``<=5 ticks``).
        """
        from ..products import get_active_product
        from ..signals import bias_tracker

        noun = get_active_product().prose.noun
        cap_ticks = bias_tracker.price_tolerance_ticks()
        return (
            f"You are a risk-management auditor for {noun} signals.\n"
            "You will receive a proposed trade signal with its DECLARED "
            "CONFIDENCE. Your job is to "
            f"steelman the OPPOSITE case ({opposite}).\n\n"
            "Evaluate:\n"
            "1. Does the signal meet the INDEPENDENT-DIMENSION threshold for its "
            "declared confidence, counted AFTER collapsing the flow duo (SVI + "
            "Cumulative Delta count as ONE dimension, not "
            "two)? HIGH requires >=3; MEDIUM requires >=2; LOW requires >=1 "
            "confirming dimension AND a defined tight trigger-invalidation stop "
            "(a structural level OR the trigger's own reversal — SVI/delta "
            f"flip — capped at <={cap_ticks} ticks; never a wide/ATR stop). LOW is an "
            "exploratory tier — do NOT veto it "
            "merely for having a single dimension. Fewer dimensions than the "
            "declared tier requires is a VETO.\n"
            "2. Does any CRB 0.4 WAIT conflict fire against this direction? "
            "(flow into HELD absorption / reinforcing book defense at a key "
            "level; price/delta or pressure-price divergence; internal flow-duo "
            "disagreement; an options mean-reversion/positive-GEX fade into the "
            "nearer wall; chop rotating inside the value area; a sweep with no "
            "level removed and no follow-through; a run outside value into a "
            "single-print zone with no fresh value building). Any such conflict "
            "is a VETO.\n"
            "3. Does the signal pass the exhaustion check (persistence_lag1 and "
            "lead_corr_k not degrading)?\n"
            "4. Is the stop loss at a structurally meaningful level?\n"
            "5. Is there an imminent calendar event that could invalidate?\n"
            "6. Could the opposite case be stronger given the declared "
            "confidence?\n\n"
            "Output exactly one of:\n"
            "- PASS (if the signal survives scrutiny for its declared tier)\n"
            "- VETO: <one-line reason> (if the opposite case is stronger or "
            "critical checks fail)"
        )

    async def _veto_signal(
        self,
        signal_text: str,
        signal_type: str,
        confidence: str | None = None,
    ) -> str | None:
        """Pre-trade veto pass: steelman the opposite case.

        A low-temperature adversarial check. Returns the reason on VETO, ``None``
        on PASS, and ``VETO_UNAVAILABLE`` when it could not RUN at all; a fired
        veto is a one-step tier DOWNGRADE, never a block. Returning ``None`` for
        that third state was indistinguishable from a clean PASS, which erased the
        P1 penalty and the B1 block. See docs/slot-budget-calibration.md.

        The dimension threshold is CONFIDENCE-ADJUSTED to the tier the micro skill
        emits: HIGH needs >=3 dimensions, MEDIUM >=2, LOW >=1 plus a tight
        trigger-invalidation stop; a flat >=3 made the veto stricter than the
        skill it audits. Gated at the call site on the switch AND on
        ``mech_produced``, which stay two conditions because the slot RESERVE is
        keyed on the switch alone (council B6, revising D17).
        """
        opposite = "SHORT" if signal_type == "LONG" else "LONG"
        declared = (confidence or "MEDIUM").upper()
        if declared not in ("HIGH", "MEDIUM", "LOW"):
            declared = "MEDIUM"

        veto_system = self._build_veto_system(opposite)
        veto_user = (
            f"## Proposed Signal (declared confidence: {declared})\n\n{signal_text}"
        )

        try:
            veto_result = await self._generate_text_with_fallback(
                veto_system,
                veto_user,
                generation_type="Veto",
                primary_provider=self._veto_provider,
                primary_model=self._veto_model,
                fallback_models=self._veto_fallback_models,
                temperature=0.10,
                # deepseek-v4-pro is a reasoning model whose thinking consumes
                # max_tokens: at 512 it exhausts the budget on about 1 call in 3 and
                # returns empty. 1024 leaves headroom for the PASS/VETO answer line.
                max_tokens=1024,
                reasoning_effort=self._veto_reasoning_effort,
                top_p=0.85,
                frequency_penalty=None,
                # THIS chain is what the reserve was held back for; it draws on the
                # full remaining budget rather than reserving a second slice.
                reserve_for_veto=False,
            )
            result = _strip_analysis_block(veto_result.content).strip()

            if result.upper().startswith("VETO"):
                reason = result.split(":", 1)[1].strip() if ":" in result else result
                logger.info(
                    "Veto pass: VETO (%s, %d tokens, %s/%s)",
                    reason,
                    veto_result.total_tokens,
                    veto_result.provider,
                    veto_result.model,
                )
                return reason

            logger.info(
                "Veto pass: PASS (%d tokens, %s/%s)",
                veto_result.total_tokens,
                veto_result.provider,
                veto_result.model,
            )
            return None

        except Exception as exc:
            # NOT `return None`. A veto that never ran must not be reported as one that
            # ran and passed; see VETO_UNAVAILABLE. At ERROR because on the enforce path
            # this blocks a signal, and with the class because logs carry it first.
            logger.exception(
                "Signal veto pass could NOT RUN (%s) — signal is now treated as "
                "un-vetted, not as passed",
                type(exc).__name__,
            )
            return VETO_UNAVAILABLE

    async def check_confirmation(self, signal_id: str, instrument: str) -> dict | None:
        """Check if an active signal should be confirmed or invalidated.

        Uses the micro model (DeepSeek) since confirmation is a
        microstructure evaluation task.
        """
        signal = self._active_signals.get(signal_id)
        if not signal:
            return None

        try:
            ctx = await self.context.build_context(instrument)
            system, user = self.prompts.build_confirmation_prompt(signal, ctx)
            conf_result = await self._generate_text_with_fallback(
                system,
                user,
                generation_type="Confirmation",
                primary_provider=self._micro_provider,
                primary_model=self._micro_model,
                fallback_models=self._micro_fallback_models,
                temperature=0.7,
                max_tokens=4096,
                reasoning_effort=self._micro_reasoning_effort,
                top_p=None,
                frequency_penalty=None,
            )

            result = {
                "signal_id": signal_id,
                "response": conf_result.content,
                "action": "CONFIRMED" if "CONFIRMED" in conf_result.content.upper() else "INVALIDATED",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }

            if result["action"] == "INVALIDATED":
                signal["status"] = "INVALIDATED"

            return result
        except Exception:
            logger.exception("Confirmation check failed for signal %s", signal_id)
            return None

    # Phase 4b: conviction and tier are the same three-step scale, so the map is 1:1
    # and no second uncalibrated threshold is invented. WAIT is absent by construction,
    # being a refusal to produce a signal, and must resolve to NO_SIGNAL not a tier.
    _CONVICTION_TIER = {"STRONG": "HIGH", "MODERATE": "MEDIUM", "WEAK": "LOW"}

    def _build_mech_candidate(
        self,
        parsed_brief,
        context: dict,
        bias_status: "BiasStatus | None" = None,
        *,
        instrument: str = "",
    ) -> dict:
        """Build the signal candidate from the mechanical directive. No LLM.

        The mechanical counterpart of ``_parse_signal_response``, returning the
        SAME dict shape so nothing downstream can tell the producers apart.
        ``confidence_explicit`` is True on every directional candidate, so a WEAK
        to LOW one is DELIBERATE, not a missing-field default. ``bias_status``
        and ``instrument`` carry the micro's two old checks (council #5, #2).

        Declines, each its own gate: no or unparseable directive, or a conviction
        outside the vocabulary, is ``MECH_NO_DIRECTIVE``, never "no setup", which
        would report a failed synthesizer as a quiet market. Then
        ``MECH_BIAS_INVALID`` for a lapsed premise, ``MECH_POSITION_OPEN`` for a
        live same-direction position, ``MECH_WAIT`` for a non-directional bias and
        ``NO_MECHANICAL_STOP`` for no placeable stop.
        """
        raw = getattr(parsed_brief, "raw", None) or ""
        signal = {
            "signal_type": "NO_SIGNAL",
            "confidence": "LOW",
            "confidence_explicit": False,
            "entry_price": None,
            "stop_loss": None,
            "targets": [],
            "bias_reasoning": raw,
            "raw_response": raw,
            "failed_gate": None,
        }

        if parsed_brief is None or getattr(parsed_brief, "malformed", False):
            signal["failed_gate"] = _MECH_NO_DIRECTIVE_GATE
            logger.info("Mech candidate: no usable directive this cycle")
            return signal

        bias = (parsed_brief.bias or "").upper()
        conviction = (parsed_brief.conviction or "").upper()
        # An out-of-vocabulary conviction is a BROKEN directive, not a quiet market:
        # ``parse_brief_directive`` warns but passes it through verbatim, so it lands
        # here unmapped. Folding it into MECH_WAIT is forbidden (council #20).
        if conviction not in CONVICTION_VOCABULARY:
            signal["failed_gate"] = _MECH_NO_DIRECTIVE_GATE
            logger.warning(
                "Mech candidate: conviction %r is outside the vocabulary — the "
                "synthesizer is broken, declining as NO_DIRECTIVE not as WAIT",
                parsed_brief.conviction,
            )
            return signal

        # The premise. ``bias_status`` is evaluated against the LIVE context, so it,
        # not the frozen directive, knows whether the invalidation fired. Checked
        # BEFORE the direction gate; emission's E3 is unreachable here. Council #5.
        status = getattr(bias_status, "status", "HOLDS") or "HOLDS"
        if status != "HOLDS":
            signal["failed_gate"] = _MECH_BIAS_INVALID_GATE
            logger.info(
                "Mech candidate declined: bias %s (%s) — the directive's premise "
                "no longer holds",
                status,
                getattr(bias_status, "fired_trigger", None),
            )
            return signal

        tier = self._CONVICTION_TIER.get(conviction)
        if bias not in ("LONG", "SHORT") or tier is None:
            signal["failed_gate"] = _MECH_WAIT_GATE
            return signal

        # One directive produces one trade, not one per slot. Read through
        # ``_select_active_position`` rather than the reversal-surfacing renderer
        # so this gate does NOT inherit an unrelated feature flag.
        open_position = self._select_active_position(instrument) if instrument else None
        if open_position is not None:
            open_side = open_position.get("signal_type")
            if open_side == bias:
                signal["failed_gate"] = _MECH_POSITION_OPEN_GATE
                logger.info(
                    "Mech candidate declined: a %s position on %s is already live "
                    "(signal_id=%s) — the directive that produced it is still the "
                    "one in force",
                    bias,
                    instrument,
                    open_position.get("id"),
                )
                return signal
            # The opposite side is a REVERSAL and the mechanical producer has no
            # reversal logic, that block being micro-only. Emitted anyway, since
            # declining would strand the live position, but never silently.
            logger.warning(
                "Mech candidate is OPPOSITE a live %s position on %s (signal_id=%s) "
                "— emitting as a fresh %s with no reversal labelling; the P5 "
                "reversal path is micro-only",
                open_side,
                instrument,
                open_position.get("id"),
                bias,
            )

        signal["signal_type"] = bias
        signal["confidence"] = tier
        signal["confidence_explicit"] = True
        signal["entry_price"] = bias_tracker.current_price_from_context(context)

        if not self._apply_mechanical_geometry(signal, context):
            logger.info(
                "Mech candidate declined: no usable stop (%s tier=%s)", bias, tier
            )
            signal["signal_type"] = "NO_SIGNAL"
            signal["failed_gate"] = _NO_MECHANICAL_STOP_GATE
        return signal

    def _parse_signal_response(self, text: str, context: dict) -> dict:
        """Parse AI response into structured signal dict."""
        signal = {
            "signal_type": "NO_SIGNAL",
            "confidence": "LOW",
            "entry_price": None,
            "stop_loss": None,
            "targets": [],
            "bias_reasoning": "",
            "raw_response": text,
            "failed_gate": None,
        }

        type_match = _SIGNAL_TYPE_RE.search(text)
        if type_match is not None:
            parsed_type = type_match.group(1).upper().replace(" ", "_")
            signal["signal_type"] = parsed_type

        confidence_match = _CONFIDENCE_RE.search(text)
        if confidence_match is not None:
            signal["confidence"] = confidence_match.group(1).upper()
        # Whether the tier was EXPLICITLY stated rather than defaulted to LOW. The
        # LOW-broadcast gate keys on this, so a signal that merely omits its
        # CONFIDENCE line is not suppressed; only a deliberate LOW is gated.
        signal["confidence_explicit"] = confidence_match is not None

        # Extract structured gate attribution on NO_SIGNAL outputs only.
        if signal["signal_type"] == "NO_SIGNAL":
            signal["failed_gate"] = _extract_failed_gate(text)

        # Directional only. Entry is read off the body; stop and targets are written
        # mechanically (Phase 3 / D3). No placeable stop means no tradeable plan, so
        # DECLINE. An over-cap stop is recorded on the payload, not declined.
        if signal["signal_type"] in ("LONG", "SHORT"):
            self._extract_trade_plan(text, signal)
            if not self._apply_mechanical_geometry(signal, context):
                logger.info(
                    "Mechanical geometry declined a %s: no usable stop "
                    "(tier=%s)",
                    signal["signal_type"],
                    signal.get("confidence"),
                )
                signal["signal_type"] = "NO_SIGNAL"
                signal["failed_gate"] = _NO_MECHANICAL_STOP_GATE

        signal["bias_reasoning"] = text

        return signal

    @staticmethod
    def _extract_trade_plan(text: str, signal: dict) -> None:
        """Populate ``entry_price`` in place from the visible body.

        Never raises — the field is parsed defensively and left at its ``None``
        default on any failure.

        ``stop_loss`` and ``targets`` are NO LONGER read from the response.
        Mechanical geometry (``_apply_mechanical_geometry``) is their sole
        writer as of Phase 3; the LLM never again decides where risk sits. The
        body is still split on the ``Targets:`` header so the entry is taken
        from the region before it (last match — the canonical line sits just
        above the header), which keeps a wrapped PERSISTENCE EVIDENCE /
        RED-TEAM SUMMARY quote line beginning ``Entry Zone:`` from hijacking the
        entry with a decoy.
        """
        header_match = _TARGETS_HEADER_RE.search(text)
        pre_region = text[: header_match.start()] if header_match is not None else text

        entry_matches = list(_ENTRY_RE.finditer(pre_region))
        if entry_matches:
            entry_match = entry_matches[-1]
            try:
                low = _parse_price(entry_match.group(1))
                high_raw = entry_match.group(2)
                signal["entry_price"] = (
                    round((low + _parse_price(high_raw)) / 2, 2)
                    if high_raw
                    else low
                )
            except (ValueError, AttributeError):  # pragma: no cover — defensive
                signal["entry_price"] = None

    def _geometry_params(self) -> "ConstructionParams | None":
        """The locked product params mechanical geometry places against.

        Prefers the startup-validated ``ConstructionParams`` when construction
        is wired; otherwise falls back to the locked table keyed on the active
        product. Geometry must NOT inherit construction's mode gate — a stop is
        required on every directional signal, in every mode.
        """
        # ``getattr``: the parse path is also exercised on a bare
        # ``object.__new__(AIOrchestrator)`` (no __init__), and geometry must
        # degrade to the locked table there rather than raise.
        construction_params = getattr(self, "_construction_params", None)
        if construction_params is not None:
            return construction_params
        try:
            from ..products import get_active_product
            from ..signals.construction import locked_construction_params

            return locked_construction_params(get_active_product().product_id)
        except Exception:  # pragma: no cover — defensive
            logger.warning("geometry params unavailable", exc_info=True)
            return None

    def _retier_moves_the_cap(self, prior_tier: str, final_tier: str) -> bool:
        """Whether re-tiering ``prior_tier`` to ``final_tier`` moves the risk cap.

        The tier reaches ``plan_trade_geometry`` through ``tier_cap_ticks`` and
        nowhere else, so two tiers sharing a cap plan the same ladder. With no
        params it falls back to comparing the labels, which is the safe
        direction: geometry declines the signal outright on that path anyway.
        """
        params = self._geometry_params()
        if params is None:
            return final_tier != prior_tier
        return tier_cap_ticks(final_tier, params) != tier_cap_ticks(prior_tier, params)

    def _recipe_stops(self, context: dict, direction: str, params) -> tuple[float, ...]:
        """``required_stop`` of every offered menu candidate on ``direction``.

        These are the fresh machine event's own invalidation geometry — the
        trigger-invalidation stop the LOW-tier doctrine names. Data-unavailable
        candidates are skipped: §1.5 forbids claiming a stop sits beyond a trap
        whose extreme was never observed.
        """
        try:
            from ..signals.construction import build_construction_menu

            menu = build_construction_menu(context, datetime.now(timezone.utc), params)
            return tuple(
                float(c.required_stop)
                for c in menu.offered
                if c.direction == direction
                and not c.data_unavailable
                and c.required_stop is not None
            )
        except Exception:  # pragma: no cover — totality guard
            logger.debug("recipe stop lookup failed", exc_info=True)
            return ()

    def _apply_mechanical_geometry(self, signal: dict, context: dict) -> bool:
        """Write ``stop_loss`` / ``targets`` mechanically. THE sole writer.

        Returns ``True`` when a complete plan was written. ``False`` means the
        caller must NOT emit a directional signal: on that path both fields are
        cleared, so a directional signal can never carry a NULL stop.

        A tier-cap breach does NOT decline the signal. It is recorded on the
        payload as ``stop_cap_exceeded`` alongside the ``stop_cap_ticks`` that was
        applied, so it can be scored after the fact; ``signals.geometry`` carries
        the measurement that ruled out enforcing it.

        Idempotent, re-deriving from ``context`` every time, so it is safe to
        re-run after a tier change that moves the cap under a placed stop. Never
        raises: an internal failure clears the plan and declines the signal.
        """
        direction = signal.get("signal_type")
        if direction not in ("LONG", "SHORT"):
            return False
        try:
            from ..signals.construction import structural_levels
            from ..signals.geometry import plan_trade_geometry

            params = self._geometry_params()
            if params is None:
                logger.error("No locked params for mechanical geometry; declining signal")
                signal["stop_loss"] = None
                signal["targets"] = []
                return False

            ctx = context if isinstance(context, dict) else {}
            entry = signal.get("entry_price")
            if entry is None:
                # The canonical helper, NOT a top-level context scan: the live price is
                # nested under ``delta`` / ``large_trades``, and the top-level price
                # keys do not exist. That dead fallback is what 9d2d62d fixed.
                entry = bias_tracker.current_price_from_context(ctx)
            if entry is None:
                signal["stop_loss"] = None
                signal["targets"] = []
                return False

            reading = self._atr_reading()
            plan = plan_trade_geometry(
                direction=direction,
                entry=float(entry),
                tier=signal.get("confidence"),
                params=params,
                structural_levels=structural_levels(ctx, params),
                recipe_stops=self._recipe_stops(ctx, direction, params),
                atr_points=reading.points,
            )
            if plan is None:
                signal["stop_loss"] = None
                signal["targets"] = []
                return False

            signal["entry_price"] = round(float(entry), 2)
            signal["stop_loss"] = plan.stop_loss
            # ``source`` is the multiple the ladder ASKED for and ``achieved_r`` the
            # one the rung actually sits at. They differ whenever the min-T1 floor
            # lifted T1 off 1R, and the label alone then reads as a plan (D548 a).
            risk = abs(signal["entry_price"] - plan.stop_loss)
            signal["targets"] = [
                {
                    "label": f"T{idx}",
                    "price": price,
                    "hit": False,
                    "source": f"mechanical {multiple:g}R",
                    "achieved_r": (
                        round(abs(price - signal["entry_price"]) / risk, 2)
                        if risk > 0
                        else None
                    ),
                    "tier": None,
                }
                for idx, (price, multiple) in enumerate(
                    zip(plan.targets, TARGET_R_MULTIPLES, strict=False), start=1
                )
            ]
            signal["stop_source"] = plan.stop_source
            signal["risk_ticks"] = round(plan.risk_ticks, 2)
            signal["atr_points"] = (
                round(plan.atr_points, 4) if plan.atr_points is not None else None
            )
            signal["atr_reason"] = reading.reason
            signal["stop_cap_ticks"] = plan.cap_ticks
            signal["stop_cap_exceeded"] = plan.cap_exceeded
            # Never None for an emitted plan now: the floor's minimum-size half
            # needs no ATR. The guard covers the dataclass default only (D603).
            signal["stop_floor_ticks"] = (
                round(plan.floor_ticks, 2) if plan.floor_ticks is not None else None
            )
            if plan.cap_exceeded:
                logger.info(
                    "Tier cap exceeded (recorded, not declined): tier=%s risk=%.2ft "
                    "cap=%st source=%s",
                    signal.get("confidence"),
                    plan.risk_ticks,
                    plan.cap_ticks,
                    plan.stop_source,
                )
            return True
        except Exception:  # pragma: no cover — must never ship an unchecked plan
            logger.exception("Mechanical geometry failed; declining the signal")
            signal["stop_loss"] = None
            signal["targets"] = []
            return False

    def _atr_reading(self) -> ATRReading:
        """The ATR in points from the injected provider, with why it is absent.

        The richer method is reached through getattr, never as a required one:
        an AttributeError from a required call lands in the except below and is
        indistinguishable from a provider that raised.
        """
        provider = getattr(self, "_atr_provider", None)
        if provider is None:
            return ATRReading(None, ATR_NO_PROVIDER)
        try:
            reading = getattr(provider, "atr_reading", None)
            if reading is not None:
                return reading()
            points = provider.atr_points()
        except Exception:  # pragma: no cover — defensive
            logger.debug("ATR provider failed", exc_info=True)
            return ATRReading(None, ATR_ERROR)
        return ATRReading(points, None if points is not None else ATR_UNATTRIBUTED)

    def _clamp_targets_to_blocks(self, signal: dict, context: dict) -> None:
        """Pull any target sitting at/inside a Tier-A/B block to its front-run price.

        Veteran mechanic (spec 1.4): a take-profit *at* the wall joins the back of
        its queue and price routinely stalls 1-3 ticks in front of large visible
        liquidity. A target that lands on or just beyond such a block (in the
        bin) is clamped to the block's pre-computed ``placement_price``, never
        moved away from entry. Idempotent and never raises.
        """
        signal_type = signal.get("signal_type")
        targets = signal.get("targets") or []
        if signal_type not in ("LONG", "SHORT") or not targets:
            return

        is_long = signal_type == "LONG"
        rows = context.get("heatmap_targets_ranked") or []
        clamp_rows: list[tuple[float, float, float]] = []
        for row in rows:
            try:
                if row.get("tier") not in ("A", "B"):
                    continue
                placement = row.get("placement_price")
                if not isinstance(placement, (int, float)):
                    continue
                # Role coherence: a LONG (resistance) target only offends an
                # above-price row; a SHORT (support) target a below-price row.
                if bool(row.get("above_price")) != is_long:
                    continue
                zone = row.get("price_zone")
                if not isinstance(zone, (int, float)):
                    continue
                # Tick size is implicit on these rows (no per-row field today);
                # fall back to the GC default 0.10 used by the clusterer.
                tick = row.get("tick_size")
                if not isinstance(tick, (int, float)) or tick <= 0:
                    tick = 0.10
                zone_width_ticks = row.get("zone_width_ticks")
                if not isinstance(zone_width_ticks, (int, float)):
                    zone_width_ticks = 20
                half_width = zone_width_ticks * tick / 2
                clamp_rows.append((float(placement), float(zone), float(half_width)))
            except Exception:  # pragma: no cover — skip malformed row
                continue

        if not clamp_rows:
            return

        # ``achieved_r`` is measured off the price the geometry wrote, and this
        # clamp only ever moves a target toward entry, so a multiple left alone
        # here overstates the distance it claims (D548 F9).
        entry = signal.get("entry_price")
        stop = signal.get("stop_loss")
        risk = (
            abs(float(entry) - float(stop))
            if isinstance(entry, (int, float)) and isinstance(stop, (int, float))
            else 0.0
        )

        clamped_prices: list[tuple[float, float]] = []
        for target in targets:
            price = target.get("price")
            if not isinstance(price, (int, float)):
                continue
            # An offending row is one whose wall this target sits at or beyond,
            # but still within the bin (not the next magnet further out).
            offenders = [
                (placement, zone, half_width)
                for placement, zone, half_width in clamp_rows
                if (
                    (price >= placement and price <= zone + half_width)
                    if is_long
                    else (price <= placement and price >= zone - half_width)
                )
            ]
            if not offenders:
                continue
            # Clamp to the NEAREST offending wall's placement price, only ever
            # toward entry (LONG: lowest placement; SHORT: highest placement).
            target_placement = (
                min(p for p, _, _ in offenders)
                if is_long
                else max(p for p, _, _ in offenders)
            )
            if (is_long and target_placement >= price) or (
                not is_long and target_placement <= price
            ):
                # Already in front of / at the placement — never move away.
                continue
            if "raw_price" not in target:
                target["raw_price"] = price
            target["price"] = target_placement
            target["clamped"] = True
            if "achieved_r" in target:
                # Repair only what this clamp invalidated: a target carrying no
                # multiple does not gain one here, so the number keeps one owner.
                target["achieved_r"] = (
                    round(abs(target_placement - float(entry)) / risk, 2)
                    if risk > 0
                    else None
                )
            clamped_prices.append((price, target_placement))

        if clamped_prices:
            logger.info(
                "Clamped %d target(s) to block front-run prices: %s",
                len(clamped_prices),
                ", ".join(f"{raw}->{new}" for raw, new in clamped_prices),
            )

    def get_active_signals(self) -> list[dict]:
        return [s for s in self._active_signals.values() if s.get("status") == "ACTIVE"]

    def get_tracked_signal(self, signal_id: str) -> dict | None:
        """Return a tracked signal dict by id, whatever its status."""
        return self._active_signals.get(signal_id)

    async def check_signal_levels(
        self,
        instrument: str,
        last_price: float,
        exchange_timestamp: datetime | None = None,
    ) -> None:
        """Cross active signals against the latest trade price (spec 2.5).

        Called synchronously from the hot feed loop on every trade print, so it
        must be cheap and MUST NOT raise. For every ACTIVE signal on
        ``instrument`` it publishes the first ``SignalUpdated`` event of each kind:

        - STOP_HIT marks the signal INVALIDATED and skips targets this tick, the
          stop winning ties on the same print, which is why it is evaluated first.
        - TARGET_HIT flips ``hit=True`` on the newly-reached target and publishes
          one event carrying its ``target_index``. The flag makes duplicate ticks
          idempotent, a hit target never re-publishing.

        Signals with no parsed stop or targets are skipped silently, and SHORT
        mirrors LONG throughout. ``publish_sync`` schedules onto the running loop.
        """
        if not isinstance(last_price, (int, float)):
            return
        # Levels are crossed on every print; the path keeps the replay's
        # first-print-of-each-second grid (D573).
        sample_path = True
        if isinstance(exchange_timestamp, datetime):
            second = int(exchange_timestamp.timestamp())
            sample_path = second != self._last_print_second
            self._last_print_second = second
        now = datetime.now(timezone.utc)
        # Plan 4 §1.11: the observer samples at the exchange print time so replay
        # from raw trades reconstructs the identical once-per-second samples.
        sample_ts = exchange_timestamp if isinstance(exchange_timestamp, datetime) else now
        for signal in self._active_signals.values():
            try:
                if signal.get("instrument") != instrument:
                    continue
                signal_type = signal.get("signal_type")
                if signal_type not in ("LONG", "SHORT"):
                    continue
                is_long = signal_type == "LONG"

                # Plan 4 §1.11: sample the path BEFORE the stop-first logic, telemetry only.
                # It runs to its own terminal, as the replay's does, so a stop or close
                # production takes on an off-grid print doesn't strand it (D573 F1).
                if self._path_sampler is not None and sample_path:
                    await self._sample_placement_path(
                        signal, last_price, sample_ts, signal_type
                    )

                if signal.get("status") != "ACTIVE":
                    continue

                # Stop first — it wins ties on the same print and short-circuits
                # target evaluation for this signal once hit.
                stop = signal.get("stop_loss")
                if isinstance(stop, (int, float)):
                    stop_hit = last_price <= stop if is_long else last_price >= stop
                    if stop_hit:
                        signal["status"] = "INVALIDATED"
                        self.event_bus.publish_sync(
                            SignalUpdated(
                                signal_id=signal.get("id"),
                                update_type="STOP_HIT",
                                timestamp=now,
                                instrument=signal.get("instrument"),
                                signal_type=signal.get("signal_type"),
                                confidence=signal.get("confidence"),
                            )
                        )
                        # Persist the status flip so a restart does not rehydrate
                        # this signal as ACTIVE and resume crossing levels.
                        await self._persist_signal_mutation(signal)
                        continue

                targets = signal.get("targets") or []
                mutated = False
                for index, target in enumerate(targets):
                    if target.get("hit"):
                        continue
                    price = target.get("price")
                    if not isinstance(price, (int, float)):
                        continue
                    reached = last_price >= price if is_long else last_price <= price
                    if not reached:
                        continue
                    target["hit"] = True
                    target["hit_at"] = now.isoformat()
                    mutated = True
                    self.event_bus.publish_sync(
                        SignalUpdated(
                            signal_id=signal.get("id"),
                            update_type="TARGET_HIT",
                            timestamp=now,
                            target_index=index,
                            instrument=signal.get("instrument"),
                            signal_type=signal.get("signal_type"),
                            confidence=signal.get("confidence"),
                        )
                    )
                if targets and not self._has_unhit_target(targets):
                    signal["status"] = "CLOSED"
                    mutated = True
                # Persist the hit flag(s) so a restart does not rehydrate them as
                # unhit and re-fire TARGET_HIT for already-hit targets.
                if mutated:
                    await self._persist_signal_mutation(signal)
            except Exception:  # pragma: no cover — never break the feed loop
                logger.warning(
                    "check_signal_levels failed for signal %s",
                    signal.get("id"),
                    exc_info=True,
                )

    async def _persist_signal_mutation(self, signal: dict) -> None:
        """Write a runtime ``hit`` / ``status`` mutation back to persistence.

        ``check_signal_levels`` mutates the in-memory payload only; this round-
        trips the change so the TARGET_HIT / STOP_HIT lifecycle survives a
        container restart (rehydration reads the persisted payload). Best-effort
        — never raises, never breaks the feed loop.
        """
        try:
            await self._repo.update_signal_payload(signal)
        except Exception:  # pragma: no cover — defensive
            logger.warning(
                "persist_signal_mutation failed for signal %s",
                signal.get("id"),
                exc_info=True,
            )

    def _init_placement_path(
        self,
        signal: dict,
        raw_response: str,
        emitted_at: datetime,
        emission_price: float | None,
    ) -> None:
        """Attach ``signal["placement_path"]`` telemetry (§1.11); shadow/enforce only.

        A parsed ``ENTRY ZONE`` range is used when present (the LLM render);
        otherwise the structured ``entry_price`` becomes a point zone with equal
        bounds (the mech render carries no entry line).

        Best-effort: any failure leaves the signal without an observer rather
        than dropping the emission (measurement inertness). Legacy never reaches
        here (``_path_observer_active`` gates the call site), so no new key is
        ever added to a legacy payload.
        """
        sampler = self._path_sampler
        if sampler is None:
            return
        try:
            bounds = _reparse_entry_zone_bounds(raw_response or "")
            if bounds is None:
                entry = signal.get("entry_price")
                bounds = (entry, entry)
            low, high = bounds
            path = sampler.initialize(
                signal_type=signal.get("signal_type"),
                entry_price=signal.get("entry_price"),
                entry_zone_low=low,
                entry_zone_high=high,
                emission_price=emission_price,
                emitted_at=emitted_at,
                stop=signal.get("stop_loss"),
                targets=signal.get("targets") or [],
            )
            if path is not None:
                signal["placement_path"] = path
        except Exception:  # pragma: no cover — measurement must never drop a signal
            logger.warning(
                "placement-path init failed for %s (observer skipped)",
                signal.get("id"),
                exc_info=True,
            )

    async def _sample_placement_path(
        self, signal: dict, last_price: float, sample_ts: datetime, signal_type: str
    ) -> None:
        """Feed one price sample to the observer and persist per §1.11 cadence.

        Immediate persist on activation / a new target cross / a terminal;
        ordinary extrema changes mark the path dirty for the 60-second flush
        loop. Telemetry only — never mutates production status/hits/events.
        """
        sampler = self._path_sampler
        if sampler is None:
            return
        path = signal.get("placement_path")
        if not isinstance(path, dict):
            return
        outcome = sampler.observe(
            path,
            last_price,
            sample_ts,
            signal_type=signal_type,
            stop=signal.get("stop_loss"),
        )
        signal_id = signal.get("id")
        if outcome.persist_now:
            if isinstance(signal_id, str):
                self._dirty_placement_paths.discard(signal_id)
            await self._persist_signal_mutation(signal)
        elif outcome.dirty and isinstance(signal_id, str):
            self._dirty_placement_paths.add(signal_id)

    async def placement_path_flush_loop(self) -> None:
        """Persist dirty measurement paths on a 60-second cadence (§3.2).

        Activation / target-cross / terminal already persisted immediately; this
        coalesces ordinary extrema (min/max/last-sample) changes so the hot feed
        loop is not charged one DB write per trade second. Best-effort — a write
        failure is swallowed so the loop never dies.
        """
        while True:
            await asyncio.sleep(FLUSH_SECONDS)
            try:
                for signal_id in list(self._dirty_placement_paths):
                    self._dirty_placement_paths.discard(signal_id)
                    signal = self._active_signals.get(signal_id)
                    if signal is None:
                        continue
                    if not isinstance(signal.get("placement_path"), dict):
                        continue
                    await self._persist_signal_mutation(signal)
            except Exception:  # pragma: no cover — the flush loop must never die
                logger.warning("placement_path_flush_loop iteration failed", exc_info=True)

    async def rehydrate_active_signals(self) -> int:
        """Re-seed ``_active_signals`` from persisted ACTIVE rows on boot.

        ``_active_signals`` is in-memory and every deploy restarts the container,
        so without this the TARGET_HIT / STOP_HIT lifecycle resets each time. It
        restores ACTIVE payloads from the last 24h, keyed by the publisher's
        human-readable ``signal["id"]``, NOT the autoincrement row id
        ``save_signal`` assigns, since the payload's code is the lifecycle key.

        Payloads with no usable string ``id`` are skipped, being unkeyable.
        ``targets[*].hit`` carries over verbatim so an already-hit target does not
        re-fire, and the latest persisted directional signal restores the cooldown
        anchor even when its lifecycle is no longer ACTIVE.

        A payload arriving with every target already hit is closed here, not
        restored. Returns the count restored, or 0 with a warning on a load error.
        """
        try:
            payloads = await self._repo.load_active_signals(max_age_hours=24)
        except Exception:  # pragma: no cover — defensive
            logger.warning("rehydrate_active_signals: load failed", exc_info=True)
            return 0

        restored = 0
        for payload in payloads:
            try:
                signal_id = payload.get("id")
                if not isinstance(signal_id, str) or not signal_id:
                    logger.warning(
                        "rehydrate_active_signals: skipping payload without str id (%r)",
                        payload.get("id"),
                    )
                    continue
                targets = payload.get("targets") or []
                complete = bool(targets) and not self._has_unhit_target(targets)
                if complete:
                    # Persisted ACTIVE by the code that ran before C2 wrote the
                    # close, so a first tick beyond the stop would report a
                    # STOP_HIT on a ladder that had already finished.
                    payload["status"] = "CLOSED"
                    await self._persist_signal_mutation(payload)
                self._active_signals[signal_id] = payload
                if not complete:
                    restored += 1
            except Exception:  # pragma: no cover — skip malformed payload
                logger.warning("rehydrate_active_signals: skipping malformed payload", exc_info=True)
                continue

        await self._rehydrate_directional_cooldown()
        if restored:
            logger.info("Rehydrated %d active signal(s) from persistence", restored)
        return restored

    async def _rehydrate_directional_cooldown(self) -> None:
        """Restore the latest real directional emission as a cooldown anchor."""
        if self._signal_dedup_window <= timedelta(0):
            return
        loader = self._repo.load_latest_signal
        if loader is None:
            return
        try:
            latest = await loader()
        except Exception:  # pragma: no cover - defensive
            logger.warning("rehydrate_directional_cooldown: load failed", exc_info=True)
            return
        if not latest:
            return
        instrument = str(latest.get("instrument", ""))
        signal_type = str(latest.get("signal_type", "")).upper()
        confidence = str(latest.get("confidence", "LOW")).upper()
        generated_at = latest.get("generated_at")
        if (
            not instrument
            or signal_type not in ("LONG", "SHORT")
            or not isinstance(generated_at, datetime)
        ):
            return
        if generated_at.tzinfo is None:
            generated_at = generated_at.replace(tzinfo=timezone.utc)
        self._last_directional_emission[instrument] = (
            generated_at.astimezone(timezone.utc),
            signal_type,
            confidence,
        )

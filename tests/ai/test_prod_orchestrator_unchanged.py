"""Prod-byte-identical guard for the shadow-pipeline seams.

Constructing ``AIOrchestrator`` with NO new kwargs (the prod call) must leave
the new seams in their inert state: the repo binding is the prod module
functions, the external brief cache is off, and there is no brief source. If
any of these regress, the prod signal path would no longer be byte-identical
when ``AI_SIGNAL_SHADOW_ENABLED`` is off.
"""

from __future__ import annotations

from ai.golden_hash import Golden, assert_golden
from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.signals import attempts as signal_attempts
from booksmart.signals import repository as signal_repository


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


class _StubPromptBuilder:
    def build_signal_prompt(self, context, macro_brief="", uoa_context="", bias_status=None):
        return "s", "u"

    def build_brief_prompt(self, context, uoa_summary_text=None, **kwargs):
        return "s", "u"


class _ScriptedProvider:
    name = "deepseek"

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        return AIResponse(text="", provider="deepseek", model=model, total_tokens=0, latency_ms=0.0)


def _prod_orchestrator() -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider())
    # The exact prod-shape construction: positional core args + the keyword args
    # main.py passes, with NONE of the new shadow kwargs.
    return AIOrchestrator(
        providers,
        _StubContextEngine(),
        _StubPromptBuilder(),
        EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
    )


def test_default_repo_binding_is_prod_modules():
    o = _prod_orchestrator()
    assert o._repo.count_signals_for_session is signal_repository.count_signals_for_session
    assert o._repo.record_attempt is signal_attempts.record_attempt
    assert o._repo.update_signal_payload is signal_repository.update_signal_payload
    assert o._repo.load_active_signals is signal_repository.load_active_signals
    assert o._repo.load_latest_signal is signal_repository.get_latest_signal


def test_external_brief_cache_off_by_default():
    o = _prod_orchestrator()
    assert o._external_brief_cache is False
    assert o._brief_source is None


def test_specialist_seams_inert_on_prod_construction():
    """The prod ctor (no specialist_runtime) leaves every specialist seam inert.

    THE KEY SAFETY INVARIANT: with no specialist_runtime, no shadow brief cache,
    and no pending lineage, the specialist shadow path is never entered and the
    prod signal/brief calls never pass a panel ⇒ byte-identical.
    """
    o = _prod_orchestrator()
    assert o._specialist_runtime is None
    assert o._latest_shadow_canonical_brief is None
    assert o._pending_signal_lineage is None


def test_generate_specialist_shadow_cycle_is_noop_without_runtime():
    """With no specialist_runtime, the shadow-cycle entry point returns None and
    never touches prod's canonical cache."""
    import asyncio

    o = _prod_orchestrator()
    result = asyncio.run(o.generate_specialist_shadow_cycle("GCM6"))
    assert result is None
    assert o._latest_canonical_brief is None
    assert o._latest_shadow_canonical_brief is None


def test_prompt_builders_byte_identical_without_specialist_panel():
    """The prod prompt-build call (no specialist_panel) is byte-identical.

    The orchestrator never passes ``specialist_panel`` on the prod path, so the
    real PromptBuilder's default-arg render must equal the explicit-empty render
    AND must contain no panel / evidence-only relabel. This is the FORK-3
    prod-byte-identical invariant at the prompt seam.
    """
    from booksmart.ai.prompt_builder import PromptBuilder

    pb = PromptBuilder()
    ctx = {
        "_freshness_meta": {},
        "instrument": "GCM6",
        "delta": {"session_cvd": 0, "timeframes": {
            "5m": {"delta": 200, "returns_points": 6.0, "window_fill_pct": 0.9}}},
    }

    # build_brief_prompt: default (prod) == explicit empty, and no panel artefacts.
    s_def, u_def = pb.build_brief_prompt(ctx)
    s_empty, u_empty = pb.build_brief_prompt(ctx, specialist_panel="")
    assert (s_def, u_def) == (s_empty, u_empty)
    assert "<specialist_panel" not in u_def
    assert "<evidence_only" not in u_def

    # build_signal_prompt: default (prod) == explicit empty, and no panel artefacts.
    ss_def, su_def = pb.build_signal_prompt(ctx, macro_brief="Macro.")
    ss_empty, su_empty = pb.build_signal_prompt(ctx, macro_brief="Macro.", specialist_panel="")
    assert (ss_def, su_def) == (ss_empty, su_empty)
    assert "<specialist_panel" not in su_def
    assert "<evidence_only" not in su_def


# ── Golden byte-identity (#6): pinned SHA-256 of representative full-context prompts
# Captured from the empty-panel (prod) render. Unlike the same-run default-vs-empty
# comparison above (which only proves the two paths agree WITH EACH OTHER), these
# pinned hashes anchor the ACTUAL prompt bytes: any future change that perturbs the
# empty-panel brief/signal prompt body trips the golden assertion. The hashes are of
# a production-SHAPED context (every votable section populated, deterministic). If a
# DELIBERATE prompt change lands, regenerate these from the empty-panel render.


def _golden_ctx() -> dict:
    """A deterministic, production-shaped context with EVERY conditional section
    populated — the votable dimensions AND the branches the original golden ctx
    omitted (absorption / absorption_sweeps, the options snapshot + 0DTE sub-view,
    the calendar, and the liquidity branches: targets, dynamics, regime, removed
    levels, COB blocks, level-reaction, absorption-at-levels). This exercises the
    FULL empty-panel prompt body, not a sparse subset, so the pinned hashes anchor
    the whole prod render surface. The delta section also carries the PRICE-REGIME
    render surface (a 30m full row tagged with ``price_regime`` plus a 12h
    returns-only window) so the displacement-axis stack line + returns-only JSON
    filtering are anchored too.
    """
    return {
        "_freshness_meta": {
            "delta": {"freshness": "live", "coverage_complete": True},
            "svi": {"freshness": "live", "warmup": "complete", "coverage_complete": True},
            "absorption": {"freshness": "live"},
            "absorption_sweeps": {"freshness": "live"},
            "large_trades": {"freshness": "live"},
            "options": {"freshness": "live", "data_age_seconds": 12},
            "hedging_pressure": {"freshness": "live"},
        },
        "instrument": "GCM6",
        "session": "NEW_YORK",
        "timestamp": "2026-06-19T14:00:00+00:00",
        "svi": {"flow_regime": "TRENDING_LONG", "lead_corr_k": 0.4,
                "buckets_completed": 30, "bucket_duration_seconds": 45,
                "signed_pressure_ema": 0.31, "persistence_lag_k": [0.4, 0.3, 0.2]},
        "delta": {"session_cvd": 1200, "last_price": 2350.5, "timeframes": {
            "5m": {"delta": 5000, "returns_points": 3.0, "window_fill_pct": 0.9},
            "30m": {"delta": 9000, "returns_points": 24.0, "returns_pct": 1.02,
                    "window_fill_pct": 1.0, "window_seconds": 1800,
                    "price_regime": "DRIFT_UP"},
            "12h": {"returns_points": 95.0, "returns_pct": 4.1,
                    "window_seconds": 43200, "price_regime": "TRENDING_UP"}}},
        "heatmap_key_levels": [{"price_zone": 2351.0, "role": "resistance"}],
        "heatmap_targets": [{"price_zone": 2355.0, "role": "resistance"}],
        "heatmap_targets_ranked": [{"price_zone": 2355.0, "role": "resistance", "tier": "A",
                                    "sources": ["resting"]}],
        "heatmap_dynamics": {
            "active_stacking": [{"price": 2351.0, "side": "ASK", "delta": 200,
                                 "at_key_level": True, "implication": "DEFEND",
                                 "size_bucket": "LARGE", "order_count": 4,
                                 "volume_before": 100, "volume_after": 300}],
            "active_pulling": [],
            "resting_depth_ratio": 1.1,
            "near_resting_depth_ratio": 0.95,
        },
        "heatmap_regime": {"regime": "UPTREND", "regime_confidence": 0.7},
        "heatmap_removed_levels": [{"price_zone": 2349.0, "pulled": True}],
        "cob_blocks": [{"price": 2350.5, "size": 400, "side": "BUY", "age_s": 12.0}],
        "level_reaction": {"tracked": [
            {"price": 2351.0, "role": "resistance", "tier": "A", "state": "S1_REJECTION",
             "confidence": 0.6, "test_count": 2}],
            "last_confirmation": {"scenario": "VALUE_REJECT_CONFIRMED", "price": 2352.0,
                                  "role": "resistance", "tier": "C", "confidence": 0.6,
                                  "flow_regime": "TRENDING_LONG"}},
        "volume_profile": {"developing_poc": 2350.0, "poc": 2350.0,
                           "developing_value_area_low": 2348.0,
                           "developing_value_area_high": 2352.0},
        "large_trades": {"recent_alerts": [
            {"price": 2350.0, "trade_volume": 120, "side": "BUY"}],
            "threshold_contracts": 50, "last_alert_age_seconds": 30.0},
        "absorption": [{"side": "BUY", "price_zone": 2350.0, "displacement_ticks": 1,
                        "refill_ratio": 0.8}],
        "absorption_sweeps": [{"detection_method": "IMPACT", "price_zone": 2351.0,
                               "displacement_ticks": 3, "side": "SELL"}],
        "absorption_at_levels": [{"level_price_zone": 2351.0, "level_outcome": "HELD",
                                  "defender_type": "SELLER"}],
        "options": {"total_gex": -5.0e7, "gross_gex": 8.0e7, "call_wall_strike": 2360.0,
                    "call_wall_gex": 3.0e7, "put_wall_strike": 2340.0,
                    "put_wall_gex": -2.0e7, "zero_gamma": 2352.0, "pc_ratio": 0.9,
                    "total_call_volume": 1200, "total_put_volume": 1080,
                    "spot_price": 2350.5, "oi_coverage": 0.85, "gex_basis": "oi"},
        "options_0dte": {"call_wall_strike": 2360.0, "put_wall_strike": 2345.0,
                         "regime": "MOMENTUM", "total_gex": -2.0e7},
        "hedging_pressure": {"score": 0.12, "direction": "LONG", "regime": "positive_gamma",
                             "regime_intensity": 0.6, "gex_regime_score": 0.1,
                             "wall_gravity": 0.02, "zero_gamma_score": 0.0,
                             "pc_trend_score": 0.0, "narrative": "dealers long gamma",
                             "call_wall_strike": 2360.0},
        "calendar": [{"event": "CPI", "impact": "high", "minutes_until": 25,
                      "forecast": "3.2%"}],
    }


# Provenance and the re-pinning procedure: docs/prompt-hash-provenance.md.
# The char count is pinned beside each hash so a failure can report how far the
# render moved; assert_golden refuses a pin whose two halves disagree.
_GOLDEN_BRIEF_SYS = Golden(
    "d316f7046063ebb3837a6f286a76e989d1a929ca15fbab6dabcbcda27fdd03c2", 66850
)
_GOLDEN_BRIEF_USR = Golden(
    "0b127c42873350f613e8cfb265b4b155960f23439ea246068bb977c29c09f053", 8194
)
_GOLDEN_SIGNAL_SYS = Golden(
    "d7e50b2645d08dc6fc3d0c7c8735061fab860cacba236a6eff13313a566aaf48", 89126
)
_GOLDEN_SIGNAL_USR = Golden(
    "a9a8a21a4be89fca2e53c46a036f5244cfdd1a55ddab98b8dc3c77af46cc54b2", 9806
)


def test_empty_panel_brief_prompt_matches_golden_hash():
    """The empty-panel (prod) brief prompt reproduces the pinned golden bytes.

    NOT literally pre-sprint: BRIEF_SYS/BRIEF_USR were DELIBERATELY regenerated for the
    P4/Decision-6 macro grammar (the VALUE_REJECT trigger in market_macro.md + the
    <level_reaction> flow_regime render). See the _GOLDEN_* header note for the full
    per-phase provenance; the flag-dark seams stay byte-stable against THAT pinned baseline.
    """
    from booksmart.ai.prompt_builder import PromptBuilder

    pb = PromptBuilder()
    ctx = _golden_ctx()
    renders = {
        "default-arg": pb.build_brief_prompt(ctx),
        "explicit specialist_panel=''": pb.build_brief_prompt(ctx, specialist_panel=""),
    }
    for how, (s, u) in renders.items():
        assert_golden(s, _GOLDEN_BRIEF_SYS, f"BRIEF_SYS, {how} render")
        assert_golden(u, _GOLDEN_BRIEF_USR, f"BRIEF_USR, {how} render")


def test_empty_panel_signal_prompt_matches_golden_hash():
    """The empty-panel (prod) signal prompt reproduces the pinned golden bytes.

    NOT literally pre-sprint: SIGNAL_SYS was DELIBERATELY regenerated as Phase A /
    P4 / P5 / P3 JUDGMENT was PROMOTED into skills/trader_expert.md (loaded
    unconditionally into the micro system prompt — Decision 7, prod DOWN this sprint),
    and SIGNAL_USR carries the P4 flow_regime + Phase-A price-regime <delta> renders.
    See the _GOLDEN_* header note for the full per-phase provenance; the flag-dark seams
    stay byte-stable against THAT pinned baseline, not against pre-sprint bytes.
    """
    from booksmart.ai.prompt_builder import PromptBuilder

    pb = PromptBuilder()
    ctx = _golden_ctx()
    renders = {
        "default-arg": pb.build_signal_prompt(ctx, macro_brief="Macro brief text."),
        "explicit specialist_panel=''": pb.build_signal_prompt(
            ctx, macro_brief="Macro brief text.", specialist_panel=""
        ),
    }
    for how, (s, u) in renders.items():
        assert_golden(s, _GOLDEN_SIGNAL_SYS, f"SIGNAL_SYS, {how} render")
        assert_golden(u, _GOLDEN_SIGNAL_USR, f"SIGNAL_USR, {how} render")


class _RecordingPromptBuilder:
    """Captures the kwargs the orchestrator actually passes to the prompt builders.

    ``build_signal_prompt`` mirrors the FULL production signature (explicit
    ``specialist_panel=""`` keyword-only, no catch-all ``**kwargs``) so an unexpected
    kwarg leaked onto the prod signal path raises a ``TypeError`` at the call seam —
    a hard contract, not a silently-captured extra. The brief recorder keeps
    ``**kwargs`` so the existing "no specialist_panel kwarg" assertion can inspect the
    full captured set.
    """

    def __init__(self) -> None:
        self.brief_kwargs: dict | None = None
        self.signal_specialist_panel: str | None = None

    def build_brief_prompt(self, context, uoa_summary_text=None, **kwargs):
        self.brief_kwargs = kwargs
        return "s", "u"

    def build_signal_prompt(self, context, macro_brief="", uoa_context="",
                            bias_status=None, *, specialist_panel=""):
        self.signal_specialist_panel = specialist_panel
        return "s", "u"


class _RecordingProvider:
    """Captures the EXACT system + user prompt the orchestrator sends downstream."""

    name = "deepseek"

    def __init__(self) -> None:
        self.system: str | None = None
        self.user: str | None = None

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        self.system = system_prompt
        self.user = user_prompt
        return AIResponse(text="brief body", provider="deepseek", model=model or "deepseek-v4-pro")


class _GoldenContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return _golden_ctx()


def test_prod_brief_orchestration_sends_byte_identical_prompt_through_real_builder():
    """Exact-prompt proof through REAL prod orchestration (not just kwargs).

    A recording PROVIDER captures the exact system + user prompt the prod
    ``generate_brief_result`` sends when wired with the REAL PromptBuilder over a
    full production-shaped context. That captured prompt must byte-for-byte equal the
    direct empty-panel ``build_brief_prompt(ctx)`` render AND the pinned golden bytes
    — proving prod orchestration injects no specialist panel and perturbs nothing.
    """
    import asyncio

    from booksmart.ai.prompt_builder import PromptBuilder

    pb = PromptBuilder()
    provider = _RecordingProvider()
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", provider)
    o = AIOrchestrator(
        providers,
        _GoldenContextEngine(),
        pb,
        EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
    )
    asyncio.run(o.generate_brief_result("GCM6"))

    # The orchestrator-sent prompt equals the direct empty-panel render exactly.
    direct_s, direct_u = pb.build_brief_prompt(_golden_ctx(), specialist_panel="")
    assert provider.system == direct_s
    assert provider.user == direct_u
    # And it carries no panel artefacts + reproduces the pinned golden bytes.
    assert "<specialist_panel" not in provider.user
    assert "<evidence_only" not in provider.user
    assert_golden(provider.system, _GOLDEN_BRIEF_SYS, "BRIEF_SYS, as sent by the orchestrator")
    assert_golden(provider.user, _GOLDEN_BRIEF_USR, "BRIEF_USR, as sent by the orchestrator")


def test_prod_brief_call_passes_no_specialist_panel_kwarg():
    """The prod ``generate_brief_result`` must pass NO ``specialist_panel`` kwarg.

    The byte-identity invariant lives at the call seam: on the prod path the
    orchestrator only forwards ``specialist_panel`` when it is non-empty, so the
    prompt builder is invoked exactly as it was pre-sprint (no panel kwarg present).
    A recording prompt builder proves the real ``generate_brief_result`` call
    never injects the panel.
    """
    import asyncio

    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider())
    rec = _RecordingPromptBuilder()
    o = AIOrchestrator(
        providers,
        _StubContextEngine(),
        rec,
        EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
    )
    asyncio.run(o.generate_brief_result("GCM6"))
    assert rec.brief_kwargs is not None
    assert "specialist_panel" not in rec.brief_kwargs


def test_prod_signal_call_passes_empty_specialist_panel():
    """The prod ``generate_signal`` must pass NO non-empty ``specialist_panel``.

    On the prod path the orchestrator forwards ``specialist_panel`` only when it is
    non-empty (``signal_panel_kwargs`` guard), so the real signal call reaches the
    builder with the default empty panel. The recording builder uses the FULL prod
    signature (explicit ``specialist_panel``, no ``**kwargs``), so a leaked panel —
    or any other unexpected kwarg — would TypeError here rather than slip through.
    """
    import asyncio

    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider())
    rec = _RecordingPromptBuilder()
    o = AIOrchestrator(
        providers,
        _StubContextEngine(),
        rec,
        EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
    )
    asyncio.run(o.generate_signal("GCM6"))
    # The signal builder was reached with the default empty panel (prod byte-identity).
    assert rec.signal_specialist_panel == ""

"""Phase 6 lineage integration — one specialist shadow cycle persists the full
connected row set, and flag-off persists nothing.

A single ``generate_specialist_shadow_cycle`` must write:
  * 6 ``staging_specialist_findings`` (one per key);
  * 1 ``staging_fusion_panels`` row;
  * 1 ``staging_market_briefs`` row (the FUSED directive, validated);
  * 2 paired ``staging_signals`` (control + specialist) on the SAME cycle_id;
all sharing ``cycle_id`` / ``panel_id`` so the lineage join
(panel → findings → brief → attempts → signals) is connected. With the
specialist seam absent (prod ctor), the entry point is a no-op and writes nothing.
"""

from __future__ import annotations

import asyncio

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.ai.specialists.contract import STATE_ENUMS, Finding
from booksmart.ai.specialists.fusion import fuse_panel
from booksmart.ai.specialists.registry import SPECIALISTS
from booksmart.ai.specialists.runtime import SpecialistPanel
from booksmart.core.event_bus import EventBus
from booksmart.signals import repository as signal_repository


@pytest.fixture()
async def _init_bd(bd_session, monkeypatch):
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "true")
    yield bd_session


# ── Fixed panel (no LLM — the runtime is faked) ──────────────────────────────


def _finding(key: str) -> Finding:
    return Finding(
        specialist_key=key,
        bias="LONG",
        state=sorted(STATE_ENUMS[key])[0],
        trajectory="STRENGTHENING",
        confidence=0.7,
        one_line="ok",
        report="body",
        primary_level=None,
        primary_level_role=None,
        degraded=False,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw=f"SPECIALIST: {key}\n=== READ ===\nCURRENT_BIAS: LONG",
    )


def _fixed_panel() -> SpecialistPanel:
    findings = {key: _finding(key) for key in SPECIALISTS}
    # The fake stands in for a real fan-out that INVOKED all 6 specialists, so it
    # carries honest call accounting (invoked_keys = the 6 keys, each with a real
    # per-call latency). The orchestrator reads len(invoked_keys) for the call
    # count — a panel that made no call must NOT report calls.
    return SpecialistPanel(
        findings=findings, generated_at=0.0, cycle_id="will_be_overwritten",
        panel_id="fixed-panel-uuid",
        invoked_keys=tuple(SPECIALISTS),
        latency_by_key=dict.fromkeys(SPECIALISTS, 12.0),
    )


class _FakeRuntime:
    """A SpecialistRuntime stand-in: returns a fixed panel, stamping the cycle_id."""

    _provider = "openrouter"
    _model = "deepseek/deepseek-v4-flash:free"

    async def generate_panel(self, ctx, *, cycle_id=None):
        from dataclasses import replace

        return replace(_fixed_panel(), cycle_id=cycle_id)


def _bias_finding(key: str, bias: str) -> Finding:
    return Finding(
        specialist_key=key,
        bias=bias,
        state=sorted(STATE_ENUMS[key])[0],
        trajectory="STRENGTHENING",
        confidence=0.7,
        one_line="ok",
        report="body",
        primary_level=None,
        primary_level_role=None,
        degraded=False,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None,
        raw=f"SPECIALIST: {key}\n=== READ ===\nCURRENT_BIAS: {bias}",
    )


def _conflict_panel() -> SpecialistPanel:
    findings = {
        "svi": _bias_finding("svi", "LONG"),
        "cumulative_delta": _bias_finding("cumulative_delta", "LONG"),
        "liquidity": _bias_finding("liquidity", "SHORT"),
        "options": _bias_finding("options", "SHORT"),
        "large_trades": _bias_finding("large_trades", "SHORT"),
        "volume_profile": _bias_finding("volume_profile", "NEUTRAL"),
    }
    return SpecialistPanel(
        findings=findings, generated_at=0.0, cycle_id="will_be_overwritten",
        panel_id="conflict-panel-uuid",
        invoked_keys=tuple(SPECIALISTS),
        latency_by_key=dict.fromkeys(SPECIALISTS, 12.0),
    )


class _ConflictRuntime:
    _provider = "openrouter"
    _model = "deepseek/deepseek-v4-flash:free"

    async def generate_panel(self, ctx, *, cycle_id=None):
        from dataclasses import replace

        return replace(_conflict_panel(), cycle_id=cycle_id)


# ── Scripted provider for the brief + paired signals ─────────────────────────


def _directive(dims: int, *, bias: str = "LONG") -> str:
    return (
        "## PRIMARY HYPOTHESIS\nFused brain.\n"
        "<brief_directive>\n"
        "regime: CONTINUATION\n"
        f"bias: {bias}\n"
        "conviction: STRONG\n"
        "primary_p: 0.6\n"
        f"dimensions_aligned: {dims}\n"
        "invalidation: SVI_REGIME:TRENDING_SHORT\n"
        "</brief_directive>\n"
    )


_SIGNAL_LONG = "SIGNAL TYPE: LONG\nCONFIDENCE: MEDIUM\nEntry Zone: 2350.0\n"


class _ScriptedProvider:
    """Routes by prompt content: a brief prompt → directive, a signal prompt → LONG."""

    name = "deepseek"

    def __init__(self, dims: int) -> None:
        self._dims = dims

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        # Brief prompts carry the macro skill markers; signal prompts ask for a
        # SIGNAL TYPE. The real PromptBuilder emits a "brief_directive" hint in the
        # brief system prompt and a signal contract in the signal system prompt.
        text_blob = f"{system_prompt}\n{user_prompt}".lower()
        is_brief = "brief" in text_blob and "signal type" not in text_blob
        out = _directive(self._dims) if is_brief else _SIGNAL_LONG
        return AIResponse(text=out, provider=self.name, model=model or "deepseek-v4-pro")


class _StubContext:
    async def build_context(self, instrument: str) -> dict:
        return {
            "instrument": instrument,
            "killzone": {"name": "LON1", "slot": 1},
            "_freshness_meta": {},
            "delta": {"session_cvd": 0, "timeframes": {
                "5m": {"delta": 200, "returns_points": 6.0, "window_fill_pct": 0.9}}},
            # Mechanical geometry anchors the stop on structure; without a level
            # below the 2350.0 entry the scripted LONG would be declined for
            # want of a stop and no lineage would be written at all.
            "volume_profile": {"value_area_high": 2350.3, "value_area_low": 2349.7},
        }


class _StubPrompt:
    """Returns brief/signal prompts whose text lets the scripted provider route."""

    def build_brief_prompt(self, context, uoa_summary_text=None, *, specialist_panel="", **kwargs):
        return "system brief macro", f"user brief {specialist_panel}"

    def build_signal_prompt(self, context, macro_brief="", uoa_context="",
                            bias_status=None, *, specialist_panel=""):
        return "system signal SIGNAL TYPE contract", f"user signal {specialist_panel}"


def _prod_with_cached_brief(dims: int) -> AIOrchestrator:
    """A prod orchestrator carrying a cached canonical brief (the CONTROL source)."""
    from booksmart.signals.bias_tracker import ParsedBrief

    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider(dims))
    prod = AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContext(),
        prompt_builder=_StubPrompt(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        signal_veto_enabled=False,
    )
    prod._latest_canonical_brief = (
        _directive(dims),
        ParsedBrief(regime="CONTINUATION", bias="LONG", conviction="STRONG",
                    primary_p=0.6, dimensions_aligned=dims, invalidation=None,
                    malformed=False, raw=_directive(dims)),
    )
    return prod


def _specialist_shadow(prod, dims: int) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider(dims))
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContext(),
        prompt_builder=_StubPrompt(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        signal_veto_enabled=False,
        repo_binding=_staging_binding(),
        external_brief_cache=False,
        brief_source=prod,
        specialist_runtime=_FakeRuntime(),
    )


def _staging_binding():
    from booksmart.ai.orchestrator import SignalRepoBinding
    from booksmart.signals import attempts as a
    from booksmart.signals import repository as r

    return SignalRepoBinding(
        count_signals_for_session=r.count_staging_signals_for_session,
        record_attempt=a.record_staging_attempt,
        update_signal_payload=r.update_staging_signal_payload,
        load_active_signals=r.load_active_staging_signals,
    )


def _code_dims() -> int:
    return fuse_panel(_fixed_panel()).dimensions_aligned


def _conflict_code_dims_long() -> int:
    return fuse_panel(_conflict_panel()).dimensions_for_bias("LONG")


# ── Tests ────────────────────────────────────────────────────────────────────


async def test_one_cycle_persists_connected_lineage(_init_bd):
    dims = _code_dims()
    prod = _prod_with_cached_brief(dims)
    shadow = _specialist_shadow(prod, dims)

    summary = await shadow.generate_specialist_shadow_cycle("GCM6", session="NEW_YORK")
    assert summary is not None
    cycle_id = summary["cycle_id"]
    panel_id = summary["panel_id"]
    assert summary["calls"] == len(SPECIALISTS)  # 6 non-degraded
    assert summary["dimensions_aligned"] == dims
    assert summary["directive_ok"] is True

    assert summary["cycle_complete"] is True

    lineage = await signal_repository.load_specialist_lineage(cycle_id)
    # 8 findings, 1 fusion panel, 1 shadow brief.
    assert len(lineage["findings"]) == len(SPECIALISTS)
    assert {f["panel_id"] for f in lineage["findings"]} == {panel_id}
    assert len(lineage["fusion"]) == 1
    assert lineage["fusion"][0]["panel_id"] == panel_id
    assert lineage["fusion"][0]["cycle_mode"] == "shadow_compare"
    # The fully-persisted cycle is flagged complete (enters G2/G4).
    assert lineage["fusion"][0]["cycle_complete"] is True
    assert len(lineage["briefs"]) == 1
    assert lineage["briefs"][0]["directive_ok"] is True
    assert lineage["briefs"][0]["panel_id"] == panel_id

    # 2 paired LONG signals on the SAME cycle_id, both streams present.
    streams = sorted(s["signal_stream"] for s in lineage["signals"])
    assert streams == ["control", "specialist"]
    assert all(s["panel_id"] == panel_id for s in lineage["signals"])

    # The attempts join is connected too — both streams recorded their attempt.
    att_streams = sorted(a["signal_stream"] for a in lineage["attempts"])
    assert att_streams == ["control", "specialist"]
    assert all(a["panel_id"] == panel_id for a in lineage["attempts"])


async def test_live_bias_cycle_persists_complete_audit_without_paired_signals(_init_bd):
    dims = _code_dims()
    prod = _prod_with_cached_brief(dims)
    shadow = _specialist_shadow(prod, dims)

    build = await shadow.generate_specialist_live_bias(
        "GCM6",
        source_killzone="LON1",
        session="NEW_YORK",
    )
    assert build is not None
    assert build.snapshot.source_killzone == "LON1"
    assert build.dimensions_aligned == dims
    assert build.cycle_complete is True

    lineage = await signal_repository.load_specialist_lineage(build.snapshot.cycle_id)
    assert len(lineage["findings"]) == len(SPECIALISTS)
    assert len(lineage["fusion"]) == 1
    assert lineage["fusion"][0]["cycle_mode"] == "live_bias"
    assert lineage["fusion"][0]["cycle_complete"] is True
    assert len(lineage["briefs"]) == 1
    assert lineage["briefs"][0]["directive_ok"] is True
    assert lineage["signals"] == []
    assert lineage["attempts"] == []


async def test_live_bias_uses_repaired_brief_result_content(_init_bd):
    dims = _code_dims()
    wrong = dims - 1
    prod = _prod_with_cached_brief(dims)
    provider = _RepairProvider(wrong_dims=wrong, right_dims=dims)
    shadow = _specialist_shadow_with_provider(prod, provider)

    build = await shadow.generate_specialist_live_bias(
        "GCM6",
        source_killzone="LON1",
        session="NEW_YORK",
    )

    assert build is not None
    assert f"dimensions_aligned: {dims}" in build.brief_result.content
    assert f"dimensions_aligned: {wrong}" not in build.brief_result.content
    assert build.brief_result.parsed_brief is not None
    assert build.brief_result.parsed_brief.dimensions_aligned == dims
    assert build.snapshot.parsed_brief.dimensions_aligned == dims


async def test_bias_resolved_code_count_is_persisted_when_bias_differs_from_dominant_side(_init_bd):
    dims = _conflict_code_dims_long()
    assert dims == 1
    prod = _prod_with_cached_brief(dims)
    provider = _ScriptedProvider(dims)
    shadow = _specialist_shadow_with_provider(prod, provider, runtime=_ConflictRuntime())

    summary = await shadow.generate_specialist_shadow_cycle("GCM6", session="NEW_YORK")
    assert summary is not None
    assert summary["dimensions_aligned"] == 1
    assert summary["directive_ok"] is True

    lineage = await signal_repository.load_specialist_lineage(summary["cycle_id"])
    assert lineage["briefs"][0]["dimensions_aligned"] == 1
    assert lineage["briefs"][0]["code_dimensions_aligned"] == 1
    assert lineage["fusion"][0]["dimensions_aligned"] == 3
    assert lineage["fusion"][0]["long_alignment_score"] == 1.0
    assert lineage["fusion"][0]["short_alignment_score"] == 3.0
    assert lineage["fusion"][0]["dominant_side"] == "SHORT"


class _RepairProvider:
    """First brief emits a WRONG dims; the repair brief (hint present) emits right.

    Signal prompts always return LONG. The repair re-prompt appends the
    ``repair_directive_hint`` (which contains "Re-emit the directive with
    dimensions_aligned=<code>") to the panel, so the brief user prompt carries it —
    that is the route signal for the corrected emission.
    """

    name = "deepseek"

    def __init__(self, *, wrong_dims: int, right_dims: int) -> None:
        self._wrong = wrong_dims
        self._right = right_dims

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        text_blob = f"{system_prompt}\n{user_prompt}".lower()
        is_brief = "brief" in text_blob and "signal type" not in text_blob
        if not is_brief:
            return AIResponse(text=_SIGNAL_LONG, provider=self.name, model=model or "deepseek-v4-pro")
        # The repair hint instructs "dimensions_aligned=<code>" — detect it.
        is_repair = f"dimensions_aligned={self._right}" in text_blob
        dims = self._right if is_repair else self._wrong
        return AIResponse(text=_directive(dims), provider=self.name, model=model or "deepseek-v4-pro")


def _specialist_shadow_with_provider(prod, provider, runtime=None) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", provider)
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContext(),
        prompt_builder=_StubPrompt(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        signal_veto_enabled=False,
        repo_binding=_staging_binding(),
        external_brief_cache=False,
        brief_source=prod,
        specialist_runtime=runtime or _FakeRuntime(),
    )


async def test_repair_persists_and_caches_the_corrected_brief(_init_bd):
    """After a repair, the stored + cached shadow brief is the CORRECTED text."""
    dims = _code_dims()
    wrong = dims - 1  # the brain first re-counts wrongly
    assert wrong != dims
    prod = _prod_with_cached_brief(dims)
    provider = _RepairProvider(wrong_dims=wrong, right_dims=dims)
    shadow = _specialist_shadow_with_provider(prod, provider)

    summary = await shadow.generate_specialist_shadow_cycle("GCM6", session="NEW_YORK")
    assert summary is not None
    assert summary["directive_ok"] is True

    # The persisted shadow brief carries the CORRECTED directive (code dims), not
    # the pre-repair wrong count.
    cycle_id = summary["cycle_id"]
    lineage = await signal_repository.load_specialist_lineage(cycle_id)
    assert len(lineage["briefs"]) == 1
    assert lineage["briefs"][0]["dimensions_aligned"] == dims
    assert lineage["briefs"][0]["directive_ok"] is True

    # The stored brief CONTENT is the repaired body (the wrong-count brief is gone).
    from sqlalchemy import select

    async with _init_bd.get_bd_session() as db:
        rows = (
            await db.execute(
                select(signal_repository.StagingMarketBriefModel).where(
                    signal_repository.StagingMarketBriefModel.cycle_id == cycle_id
                )
            )
        ).scalars().all()
        assert len(rows) == 1
        assert f"dimensions_aligned: {dims}" in rows[0].content
        assert f"dimensions_aligned: {wrong}" not in rows[0].content

    # The in-memory shadow cache also holds the corrected text (never prod's cache).
    cached_text, cached_parsed = shadow._latest_shadow_canonical_brief
    assert f"dimensions_aligned: {dims}" in cached_text
    assert cached_parsed is not None
    assert cached_parsed.dimensions_aligned == dims
    # Prod's canonical cache is never touched by the shadow path.
    assert shadow._latest_canonical_brief is None


class _StubbornBriefProvider:
    """Always emits the WRONG dims for briefs — even on the repair re-prompt.

    The directive validation must FAIL after exactly one repair: the failed brief is
    persisted (directive_ok=False) for the audit, but NOT consumed as canonical
    (no shadow-cache update) and NO specialist signal is generated. The control
    signal still runs (it reads prod's directive, independent of the fused brief).
    """

    name = "deepseek"

    def __init__(self, *, wrong_dims: int) -> None:
        self._wrong = wrong_dims

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        text_blob = f"{system_prompt}\n{user_prompt}".lower()
        is_brief = "brief" in text_blob and "signal type" not in text_blob
        if not is_brief:
            return AIResponse(text=_SIGNAL_LONG, provider=self.name, model=model or "deepseek-v4-pro")
        # Brief — stubbornly the wrong count, repair re-prompt included.
        return AIResponse(text=_directive(self._wrong), provider=self.name,
                          model=model or "deepseek-v4-pro")


async def test_persistent_mismatch_leaves_shadow_cache_unchanged_and_no_specialist_signal(_init_bd):
    """One-repair-then-FAIL: a failed directive is NOT consumed as canonical.

    Persisted with directive_ok=False (observability), but ``_latest_shadow_canonical_brief``
    stays None and the SPECIALIST signal is never generated. The CONTROL signal
    still runs (prod directive), so exactly ONE staging signal lands.
    """
    code_dims = _code_dims()
    wrong = code_dims - 1
    assert wrong != code_dims
    prod = _prod_with_cached_brief(code_dims)
    provider = _StubbornBriefProvider(wrong_dims=wrong)
    shadow = _specialist_shadow_with_provider(prod, provider)

    summary = await shadow.generate_specialist_shadow_cycle("GCM6", session="NEW_YORK")
    assert summary is not None
    assert summary["directive_ok"] is False

    # A failed directive means the specialist stream never ran, so the cycle is NOT
    # like-for-like and must be flagged INCOMPLETE (excluded from G2/G4).
    assert summary["cycle_complete"] is False

    # The shadow canonical cache was NEVER populated by the failed directive.
    assert shadow._latest_shadow_canonical_brief is None
    assert shadow._latest_canonical_brief is None  # prod cache untouched

    cycle_id = summary["cycle_id"]
    lineage = await signal_repository.load_specialist_lineage(cycle_id)
    # The failed brief IS persisted (audit), flagged directive_ok=False.
    assert len(lineage["briefs"]) == 1
    assert lineage["briefs"][0]["directive_ok"] is False
    # The fusion row stays INCOMPLETE — a single-stream cycle never enters G2/G4.
    assert lineage["fusion"][0]["cycle_complete"] is not True
    # Only the CONTROL stream produced a signal — the specialist signal was skipped.
    streams = sorted(s["signal_stream"] for s in lineage["signals"])
    assert streams == ["control"]
    att_streams = sorted(a["signal_stream"] for a in lineage["attempts"])
    assert att_streams == ["control"]


def test_paired_streams_use_independent_bias_trackers():
    """Control and specialist streams must NOT share one BiasStatusTracker.

    Sharing one tracker re-primes (resets the confirmation streak) on every
    alternating call, so neither stream could accumulate its own N-cycle
    confirmation for G4. Each stream selects an independent per-stream tracker; the
    prod path (no lineage) always uses the default tracker (byte-identical).
    """
    prod = _prod_with_cached_brief(5)
    shadow = _specialist_shadow(prod, 5)

    # No pending lineage ⇒ the default tracker (prod-identical selection).
    shadow._pending_signal_lineage = None
    assert shadow._active_bias_tracker() is shadow._bias_tracker

    # Control stream ⇒ its own tracker, distinct from the default.
    shadow._pending_signal_lineage = {"signal_stream": "control"}
    control_tracker = shadow._active_bias_tracker()
    assert control_tracker is not shadow._bias_tracker

    # Specialist stream ⇒ a DIFFERENT tracker from control.
    shadow._pending_signal_lineage = {"signal_stream": "specialist"}
    specialist_tracker = shadow._active_bias_tracker()
    assert specialist_tracker is not control_tracker
    assert specialist_tracker is not shadow._bias_tracker

    # Re-selecting the same stream returns the SAME (persistent) tracker.
    shadow._pending_signal_lineage = {"signal_stream": "control"}
    assert shadow._active_bias_tracker() is control_tracker
    shadow._pending_signal_lineage = None


def test_shadow_brief_does_not_reset_stream_trackers_streak():
    """The fused shadow brief (cache=False) must NOT re-prime the per-stream trackers.

    The prod ``generate_brief_result`` resets ``self._bias_tracker`` after a
    cache=True generation (fresh map ⇒ fresh episode). The shadow path generates
    with cache=False, so neither the default tracker NOR the independent per-stream
    trackers are reset — their N-cycle confirmation streaks accumulate across
    pre-killzone cycles (the G4 prerequisite). This proves the streak survives a
    shadow-brief regeneration, refuting "the next cycle re-primes the tracker."
    """
    prod = _prod_with_cached_brief(5)
    shadow = _specialist_shadow(prod, 5)

    # Select the specialist stream's independent tracker and seed a streak on it.
    shadow._pending_signal_lineage = {"signal_stream": "specialist"}
    tracker = shadow._active_bias_tracker()
    tracker._primed_raw = "DIRECTIVE_RAW"
    tracker._token_state = {"SVI_REGIME:TRENDING_LONG": object()}  # non-empty state
    seeded_state = tracker._token_state

    # A cache=False brief generation (the shadow path) must NOT reset this tracker.
    asyncio.run(shadow.generate_brief_result("GCM6", cache=False))
    again = shadow._active_bias_tracker()
    assert again is tracker  # same persistent per-stream tracker
    assert again._token_state is seeded_state  # streak state untouched (not re-primed)
    assert again._primed_raw == "DIRECTIVE_RAW"

    # Sanity: the prod default tracker is a DIFFERENT object and is the one prod
    # resets — the shadow stream tracker is isolated from that reset path.
    assert tracker is not shadow._bias_tracker
    shadow._pending_signal_lineage = None


def _prod_with_cold_cache(dims: int) -> AIOrchestrator:
    """A prod orchestrator whose canonical brief cache is COLD (never generated)."""
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider(dims))
    prod = AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContext(),
        prompt_builder=_StubPrompt(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        signal_veto_enabled=False,
    )
    # No _latest_canonical_brief seeded — the cold-cache / startup-race case.
    assert prod._latest_canonical_brief is None
    return prod


async def test_cold_prod_cache_skips_control_signal(_init_bd):
    """When prod's canonical brief is cold, the CONTROL paired signal is skipped.

    The fused (specialist) brief + signal still run (the shadow path generates its
    own brief), but with no valid prod directive there is no fair G4 baseline, so
    the control stream emits nothing — no control attempt, no control signal.
    """
    dims = _code_dims()
    prod = _prod_with_cold_cache(dims)
    shadow = _specialist_shadow(prod, dims)

    summary = await shadow.generate_specialist_shadow_cycle("GCM6", session="NEW_YORK")
    assert summary is not None
    # A cold prod cache means the CONTROL stream never ran, so there is no fair G4
    # baseline — the cycle is flagged INCOMPLETE (single-stream, excluded from G2/G4).
    assert summary["cycle_complete"] is False
    cycle_id = summary["cycle_id"]
    lineage = await signal_repository.load_specialist_lineage(cycle_id)

    # The fused brief still generated + validated.
    assert len(lineage["briefs"]) == 1
    assert lineage["briefs"][0]["directive_ok"] is True
    # The fusion row stays INCOMPLETE — only one stream ran this cycle.
    assert lineage["fusion"][0]["cycle_complete"] is not True
    # ONLY the specialist stream produced a signal — control was skipped (cold prod).
    streams = sorted(s["signal_stream"] for s in lineage["signals"])
    assert streams == ["specialist"]
    att_streams = sorted(a["signal_stream"] for a in lineage["attempts"])
    assert att_streams == ["specialist"]


async def test_findings_persistence_failure_aborts_cycle_no_orphans(_init_bd, monkeypatch):
    """A transient findings-write failure ABORTS the cycle — no orphaned downstream.

    With the parent findings write returning 0 rows (storage failure), the
    orchestrator must NOT generate a fusion panel, brief, or paired signals that
    cannot join back to their findings. The cycle is simply absent from the lineage.
    """
    dims = _code_dims()
    prod = _prod_with_cached_brief(dims)
    shadow = _specialist_shadow(prod, dims)

    async def _no_findings(*a, **k):
        return 0

    monkeypatch.setattr(
        signal_repository, "save_staging_specialist_findings", _no_findings
    )
    summary = await shadow.generate_specialist_shadow_cycle("GCM6", session="NEW_YORK")
    assert summary is None  # cycle aborted

    # Nothing downstream persisted: no fusion panels, no briefs, no signals at all.
    overall = await signal_repository.summarize_staging_specialist_findings(
        __import__("datetime").datetime(2000, 1, 1, tzinfo=__import__("datetime").timezone.utc)
    )
    assert overall["panels"] == 0
    assert overall["briefs"] == 0
    assert overall["complete_cycles"] == 0


async def test_brief_persistence_failure_leaves_cycle_incomplete(_init_bd, monkeypatch):
    """A brief-write failure leaves the cycle ``cycle_complete=False`` (excluded from G2/G4).

    The findings + fusion parents persisted, but the brief storage failed, so the
    cycle must not be marked complete — the integrity flag keeps a half-persisted
    cycle out of the decision-quality comparison.
    """
    dims = _code_dims()
    prod = _prod_with_cached_brief(dims)
    shadow = _specialist_shadow(prod, dims)

    async def _fail_brief(*a, **k):
        return -1

    monkeypatch.setattr(signal_repository, "save_staging_market_brief", _fail_brief)
    summary = await shadow.generate_specialist_shadow_cycle("GCM6", session="NEW_YORK")
    assert summary is not None
    assert summary["cycle_complete"] is False

    cycle_id = summary["cycle_id"]
    lineage = await signal_repository.load_specialist_lineage(cycle_id)
    # Findings + fusion persisted, but the cycle is flagged INCOMPLETE.
    assert len(lineage["findings"]) == len(SPECIALISTS)
    assert len(lineage["fusion"]) == 1
    assert lineage["fusion"][0]["cycle_complete"] is not True
    # G2/G4 see zero complete cycles despite a fusion panel existing.
    overall = await signal_repository.summarize_staging_specialist_findings(
        __import__("datetime").datetime(2000, 1, 1, tzinfo=__import__("datetime").timezone.utc)
    )
    assert overall["panels"] == 1
    assert overall["complete_cycles"] == 0


async def test_signal_persistence_failure_leaves_cycle_incomplete(_init_bd, monkeypatch):
    """An EMITTED paired signal that fails to persist leaves ``cycle_complete=False``.

    The contract is that ``mark_specialist_cycle_complete`` fires ONLY after every
    persistence step — findings + fusion + brief + paired signals — landed. Both
    paired streams emit a LONG here; if ``save_staging_signal`` raises, that emitted
    signal never reaches ``staging_signals``, so the cycle is half-persisted and must
    NOT be marked complete (it must stay out of the G2/G4 lineage).
    """
    dims = _code_dims()
    prod = _prod_with_cached_brief(dims)
    shadow = _specialist_shadow(prod, dims)

    def _raise(*_a, **_k):
        raise RuntimeError("staging_signals write failed")

    monkeypatch.setattr(signal_repository, "save_staging_signal", _raise)
    summary = await shadow.generate_specialist_shadow_cycle("GCM6", session="NEW_YORK")
    assert summary is not None
    # The brief still persisted, but the emitted paired signals did not — so the
    # integrity flag must keep the cycle incomplete.
    assert summary["cycle_complete"] is False

    cycle_id = summary["cycle_id"]
    lineage = await signal_repository.load_specialist_lineage(cycle_id)
    # Findings + fusion + brief persisted; the cycle is flagged INCOMPLETE.
    assert len(lineage["findings"]) == len(SPECIALISTS)
    assert len(lineage["fusion"]) == 1
    assert lineage["fusion"][0]["cycle_complete"] is not True
    assert len(lineage["briefs"]) == 1
    # No signal rows landed (the write raised for both streams).
    assert lineage["signals"] == []
    # G2/G4 see zero complete cycles despite a fusion panel + brief existing.
    overall = await signal_repository.summarize_staging_specialist_findings(
        __import__("datetime").datetime(2000, 1, 1, tzinfo=__import__("datetime").timezone.utc)
    )
    assert overall["panels"] == 1
    assert overall["briefs"] == 1
    assert overall["complete_cycles"] == 0


class _ClosedContext(_StubContext):
    """A context whose market-hours block reports CLOSED.

    ``generate_signal`` short-circuits a CLOSED market by returning None WITHOUT
    recording a staging attempt (an upstream market-hours gate, not a pipeline
    outcome). Both paired streams therefore write NO attempt row this cycle.
    """

    async def build_context(self, instrument: str) -> dict:
        ctx = await super().build_context(instrument)
        ctx["macro"] = {"holiday": {"type": "CLOSED", "name": "Test Holiday"}}
        return ctx


async def test_closed_market_paired_signals_write_no_attempt_leaves_cycle_incomplete(_init_bd):
    """A CLOSED-market cycle records NO staging attempt ⇒ cycle stays INCOMPLETE.

    ``generate_signal`` returns None on a CLOSED market WITHOUT writing an attempt
    row (it is an upstream market-hours gate). With the attempt-write health defaulting
    to UNOBSERVED, a stream that wrote no attempt must NOT count as connected — the
    cycle_complete gate keeps the cycle out of G2/G4 even though the brief persisted.
    This is the zero-attempt path the prior True-default mis-handled (it would have
    flagged the cycle complete with no joinable signal-attempt evidence).
    """
    dims = _code_dims()
    prod = _prod_with_cached_brief(dims)
    shadow = _specialist_shadow(prod, dims)
    # Both the shadow cycle and the prod control read a CLOSED context.
    shadow.context = _ClosedContext()
    prod.context = _ClosedContext()

    summary = await shadow.generate_specialist_shadow_cycle("GCM6", session="NEW_YORK")
    assert summary is not None
    # No staging attempt row was written by either paired stream ⇒ INCOMPLETE.
    assert summary["cycle_complete"] is False

    cycle_id = summary["cycle_id"]
    lineage = await signal_repository.load_specialist_lineage(cycle_id)
    # Findings + fusion persisted, but the cycle is flagged INCOMPLETE.
    assert len(lineage["findings"]) == len(SPECIALISTS)
    assert len(lineage["fusion"]) == 1
    assert lineage["fusion"][0]["cycle_complete"] is not True
    # No paired attempt rows landed (the CLOSED gate recorded none) ⇒ no signals.
    assert lineage["attempts"] == []
    assert lineage["signals"] == []
    overall = await signal_repository.summarize_staging_specialist_findings(
        __import__("datetime").datetime(2000, 1, 1, tzinfo=__import__("datetime").timezone.utc)
    )
    assert overall["complete_cycles"] == 0


async def test_attempt_write_failure_leaves_cycle_incomplete(_init_bd):
    """A failed lineage ATTEMPT write leaves ``cycle_complete=False``.

    Every paired stream writes a ``staging_signal_attempts`` row through the repo
    binding's ``record_attempt``. If that write does not land (id <= 0), the stream
    cannot be joined back to its panel via the attempts table, so the cycle is NOT
    fully connected and must stay out of G2/G4 — even though findings + fusion +
    brief + both signals persisted. This proves the attempt-write status is
    propagated into the completion gate (not silently ignored).
    """
    import dataclasses

    dims = _code_dims()
    prod = _prod_with_cached_brief(dims)
    shadow = _specialist_shadow(prod, dims)

    # Replace the binding's record_attempt with one that always reports a failed
    # write (id = -1) — the lineage attempt never lands.
    async def _fail_attempt(*a, **k):
        return -1

    shadow._repo = dataclasses.replace(
        shadow._repo, record_attempt=_fail_attempt
    )

    summary = await shadow.generate_specialist_shadow_cycle("GCM6", session="NEW_YORK")
    assert summary is not None
    # Both streams emitted, but their attempt rows failed to persist ⇒ incomplete.
    assert summary["cycle_complete"] is False

    cycle_id = summary["cycle_id"]
    lineage = await signal_repository.load_specialist_lineage(cycle_id)
    assert len(lineage["findings"]) == len(SPECIALISTS)
    assert len(lineage["fusion"]) == 1
    assert lineage["fusion"][0]["cycle_complete"] is not True
    overall = await signal_repository.summarize_staging_specialist_findings(
        __import__("datetime").datetime(2000, 1, 1, tzinfo=__import__("datetime").timezone.utc)
    )
    assert overall["complete_cycles"] == 0


async def test_flag_off_writes_no_rows(_init_bd):
    """The prod ctor (no specialist_runtime) ⇒ no-op ⇒ no staging rows at all."""
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider(5))
    prod = AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContext(),
        prompt_builder=_StubPrompt(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
    )
    result = await prod.generate_specialist_shadow_cycle("GCM6")
    assert result is None
    # No specialist staging rows written.
    summary = await signal_repository.summarize_staging_specialist_findings(
        __import__("datetime").datetime(2000, 1, 1, tzinfo=__import__("datetime").timezone.utc)
    )
    assert summary["findings_total"] == 0
    assert summary["panels"] == 0
    assert summary["briefs"] == 0


async def test_every_staging_row_is_scoped_to_its_product(_init_bd):
    """S12: all three staging tables must record WHICH product wrote the row.

    They were keyed only by panel_id/cycle_id, so GC, ES and NQ interleaved with
    no way to separate them. That is not cosmetic — a specialist-degradation
    table built from these rows silently averages three products, and the
    measured spread is enormous (SVI usability 2.2% on ES vs 57.9% on GC), so
    the blended numbers pointed at the wrong specialists.

    ``staging_mech_directives`` was already scoped and is the precedent; these
    three now match it.
    """
    from sqlalchemy import select

    dims = _code_dims()
    shadow = _specialist_shadow(_prod_with_cached_brief(dims), dims)

    summary = await shadow.generate_specialist_shadow_cycle("GCM6", session="NEW_YORK")
    assert summary is not None
    cycle_id = summary["cycle_id"]

    async with _init_bd.get_bd_session() as db:
        for model in (
            signal_repository.StagingSpecialistFindingModel,
            signal_repository.StagingFusionPanelModel,
            signal_repository.StagingMarketBriefModel,
        ):
            rows = (
                await db.execute(select(model).where(model.cycle_id == cycle_id))
            ).scalars().all()
            assert rows, f"{model.__tablename__}: no rows written"
            assert all(r.instrument == "GCM6" for r in rows), (
                f"{model.__tablename__}: unscoped rows "
                f"{[r.instrument for r in rows]}"
            )


async def test_every_live_bias_staging_row_is_scoped_to_its_product(_init_bd):
    """S12 on the path production ACTUALLY runs.

    The shadow-cycle test above drives ``generate_specialist_shadow_cycle``,
    which has no caller anywhere in ``src/`` — production goes
    ``main.py -> generate_specialist_live_bias -> _build_specialist_bias_cycle``,
    a DIFFERENT set of three ``save_staging_*`` call sites. Review proved the
    gap mechanically: deleting ``instrument=`` from all three live-path sites
    left the entire specialist suite green (54 passed), because every existing
    assertion pointed at the dead path. Both paths are guarded now.
    """
    from sqlalchemy import select

    dims = _code_dims()
    shadow = _specialist_shadow(_prod_with_cached_brief(dims), dims)

    build = await shadow.generate_specialist_live_bias(
        "GCM6",
        source_killzone="LON1",
        session="NEW_YORK",
    )
    assert build is not None
    cycle_id = build.snapshot.cycle_id

    async with _init_bd.get_bd_session() as db:
        for model in (
            signal_repository.StagingSpecialistFindingModel,
            signal_repository.StagingFusionPanelModel,
            signal_repository.StagingMarketBriefModel,
        ):
            rows = (
                await db.execute(select(model).where(model.cycle_id == cycle_id))
            ).scalars().all()
            assert rows, f"{model.__tablename__}: no rows written on the live path"
            assert all(r.instrument == "GCM6" for r in rows), (
                f"{model.__tablename__}: unscoped rows on the LIVE path "
                f"{[r.instrument for r in rows]}"
            )

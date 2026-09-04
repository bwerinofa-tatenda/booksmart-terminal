"""Plan 3 Commit D — the mech / mech_shadow cutover path.

Once ``generate_brief_result`` carries the ``mech_override`` seam (D.1), the two
specialist cycle methods make the mechanical synthesizer canonical:

  * ``mech``        — the brain LLM is skipped entirely; the snapshot, the
    returned ``brief_result``, and the B.3 row all carry the synthesizer's
    directive; the row is ``brief_mode="mech"`` with ``brain_*`` NULL by design.
  * ``mech_shadow`` — canonical behaviour IDENTICAL to ``mech``, PLUS one extra
    ``cache=False`` reference brain call (NO ``mech_override``) whose parsed
    directive + content feed ``brain_*`` on a ``brief_mode="mech_shadow"`` row.
    The reference result is failure-isolated and NEVER leaks onto the canonical
    ``brief_result`` (the canonical-leak guard, §1.9 BINDING RULE).

Safety invariant: mech substitution activates ONLY through the explicit override,
so a direct ``generate_brief_result`` (raw-hourly / WebSocket / cache-warm) stays
brain-only even when the global flag is ``mech``.

Recording/scripted-provider harness mirrors ``tests/ai/test_mech_directive_wiring.py``.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, timezone

import pytest
from sqlalchemy import select

from booksmart.ai.orchestrator import AIOrchestrator, SignalRepoBinding
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.ai.specialists.contract import STATE_ENUMS, Finding
from booksmart.ai.specialists.fusion import fuse_panel
from booksmart.ai.specialists.registry import SPECIALISTS
from booksmart.ai.specialists.runtime import SpecialistPanel
from booksmart.core.booksmart_data_models import (
    StagingMarketBriefModel,
    StagingMechDirectiveModel,
)
from booksmart.core.event_bus import EventBus
from booksmart.signals.bias_tracker import BiasStatusTracker


@pytest.fixture()
async def _init_bd(bd_session, monkeypatch):
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "true")
    yield bd_session


# ── Fixed all-LONG panel (no LLM — the runtime is faked) ─────────────────────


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
    return SpecialistPanel(
        findings=findings,
        generated_at=0.0,
        cycle_id="will_be_overwritten",
        panel_id="fixed-panel-uuid",
        invoked_keys=tuple(SPECIALISTS),
        latency_by_key=dict.fromkeys(SPECIALISTS, 12.0),
    )


class _FakeRuntime:
    _provider = "openrouter"
    _model = "deepseek/deepseek-v4-flash:free"
    _level_grid = 2.0

    async def generate_panel(self, ctx, *, cycle_id=None):
        return replace(_fixed_panel(), cycle_id=cycle_id)


def _code_dims() -> int:
    return fuse_panel(_fixed_panel()).dimensions_aligned


# ── Scripted / counting / raising brief providers (the "brain") ──────────────

# The scripted brain content carries a UNIQUE marker so a canonical-leak (the
# brain prose landing on the returned brief_result) is detectable.
_BRAIN_MARKER = "Fused brain (scripted reference)."


def _directive(dims: int) -> str:
    return (
        "## PRIMARY HYPOTHESIS\n"
        f"{_BRAIN_MARKER}\n"
        "<brief_directive>\n"
        "regime: CONTINUATION\n"
        "bias: LONG\n"
        "conviction: STRONG\n"
        "primary_p: 0.60\n"
        f"dimensions_aligned: {dims}\n"
        "invalidation: SVI_REGIME:TRENDING_SHORT\n"
        "</brief_directive>\n"
    )


class _CountingProvider:
    """Brief prompt → the fixed brain directive; counts every generate() call."""

    name = "deepseek"

    def __init__(self, dims: int) -> None:
        self._dims = dims
        self.calls = 0

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        del system_prompt, user_prompt, kwargs
        self.calls += 1
        return AIResponse(
            text=_directive(self._dims), provider=self.name, model=model or "deepseek-v4-pro"
        )


class _RaisingProvider:
    """Every generate() raises — the reference brain call fails (test d)."""

    name = "deepseek"

    def __init__(self) -> None:
        self.calls = 0

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        del system_prompt, user_prompt, model, kwargs
        self.calls += 1
        raise RuntimeError("brain provider is down")


class _StubContext:
    async def build_context(self, instrument: str) -> dict:
        return {
            "instrument": instrument,
            "killzone": {"name": "LON1", "slot": 1},
            "_freshness_meta": {},
            "delta": {
                "session_cvd": 0,
                "last_price": 2350.0,
                "timeframes": {
                    "5m": {"delta": 200, "returns_points": 6.0, "window_fill_pct": 0.9}
                },
            },
        }


class _StubPrompt:
    def build_brief_prompt(self, context, uoa_summary_text=None, *, specialist_panel="", **kwargs):
        del context, uoa_summary_text, specialist_panel, kwargs
        return "system brief macro", "user brief"


class _CountingUOA:
    """A UOA signal provider whose get_recent_events increments a counter.

    Only the BRAIN path in generate_brief_result reads it; the override branch
    returns before that read — so it counts how many times the brain path ran.
    """

    def __init__(self) -> None:
        self.recent_calls = 0

    def get_recent_events(self, minutes=480):
        self.recent_calls += 1
        return []


def _staging_binding() -> SignalRepoBinding:
    from booksmart.signals import attempts as a
    from booksmart.signals import repository as r

    return SignalRepoBinding(
        count_signals_for_session=r.count_staging_signals_for_session,
        record_attempt=a.record_staging_attempt,
        update_signal_payload=r.update_staging_signal_payload,
        load_active_signals=r.load_active_staging_signals,
    )


def _specialist(brief_mode: str, provider, *, brief_source=None) -> AIOrchestrator:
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
        brief_mode=brief_mode,
        repo_binding=_staging_binding(),
        external_brief_cache=False,
        brief_source=brief_source,
        specialist_runtime=_FakeRuntime(),
    )


async def _run_bias_cycle(orch: AIOrchestrator):
    return await orch.generate_specialist_live_bias(
        "GCM6", source_killzone="LON1", session="NEW_YORK"
    )


async def _run_shadow_cycle(orch: AIOrchestrator):
    return await orch.generate_specialist_shadow_cycle(
        "GCM6", source_killzone="LON1", session="NEW_YORK"
    )


async def _mech_rows(bd):
    async with bd.get_bd_session() as db:
        return (await db.execute(select(StagingMechDirectiveModel))).scalars().all()


async def _brief_rows(bd):
    async with bd.get_bd_session() as db:
        return (await db.execute(select(StagingMarketBriefModel))).scalars().all()


# ── mech mode ───────────────────────────────────────────────────────────────


async def test_specialist_live_bias_disabled_skips_cycle(monkeypatch, _init_bd):
    provider = _CountingProvider(_code_dims())
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "false")

    assert await _run_bias_cycle(_specialist("mech", provider)) is None
    assert provider.calls == 0


async def test_specialist_shadow_disabled_skips_cycle(monkeypatch, _init_bd):
    provider = _CountingProvider(_code_dims())
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "false")

    assert await _run_shadow_cycle(_specialist("mech", provider)) is None
    assert provider.calls == 0


async def test_mech_mode_snapshot_and_brief_result_are_synthesizer(_init_bd):
    """mech: the snapshot parsed_brief AND the returned brief_result are the mech
    directive — stamped provider "mech", zero tokens, no fallback_alert; the brain
    prose never appears."""
    orch = _specialist("mech", _CountingProvider(_code_dims()))
    build = await _run_bias_cycle(orch)
    assert build is not None

    # The snapshot's parsed_brief is the synthesizer's (well-formed, not the brain).
    parsed = build.snapshot.parsed_brief
    assert parsed is not None and parsed.malformed is False
    assert parsed.bias in {"LONG", "SHORT", "NEUTRAL"}

    # The RETURNED brief_result (main.py broadcasts this) is the mech override.
    br = build.brief_result
    assert br.provider == "mech"
    assert br.model == "mech-directive-v1"
    assert br.total_tokens == 0
    assert br.prompt_tokens == 0
    assert br.completion_tokens == 0
    assert br.cached_tokens == 0
    assert br.fallback_alert is None
    assert "<brief_directive>" in br.content
    assert _BRAIN_MARKER not in br.content  # no brain prose leaked


async def test_mech_mode_makes_no_brain_call(_init_bd):
    """mech: the canonical override path calls the brain provider ZERO times."""
    provider = _CountingProvider(_code_dims())
    orch = _specialist("mech", provider)
    build = await _run_bias_cycle(orch)
    assert build is not None
    assert provider.calls == 0


async def test_mech_mode_b3_row_is_mech_with_brain_null(_init_bd):
    """mech: exactly ONE B.3 row, brief_mode="mech", every brain_* NULL (brain
    retired on the bias path — no reference call)."""
    orch = _specialist("mech", _CountingProvider(_code_dims()))
    build = await _run_bias_cycle(orch)
    assert build is not None

    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    row = rows[0]
    assert row.brief_mode == "mech"
    assert row.cycle_id == build.snapshot.cycle_id
    assert row.brain_regime is None
    assert row.brain_bias is None
    assert row.brain_conviction is None
    assert row.brain_primary_p is None
    assert row.brain_malformed is None
    assert row.brain_text is None
    # Match flags are None whenever the paired brain field is absent.
    assert row.match_bias is None
    assert row.match_regime is None
    assert row.match_conviction is None
    # The synthesizer directive fields are still populated + logged.
    assert row.regime is not None and row.bias is not None
    assert row.digest_text


async def test_mech_directive_is_consumed_by_bias_tracker(_init_bd):
    """The bias tracker evaluate() consumes the mech directive (alternatives +
    invalidation triggers parsed) without error — the signal-loop input contract."""
    orch = _specialist("mech", _CountingProvider(_code_dims()))
    build = await _run_bias_cycle(orch)
    assert build is not None

    parsed = build.snapshot.parsed_brief
    # The synthesizer always emits an invalidation trigger + exactly two alternatives.
    assert parsed.invalidation is not None
    assert len(parsed.alternatives) == 2
    for alt in parsed.alternatives:
        assert alt.bias in {"LONG", "SHORT", "NEUTRAL"}
        assert alt.activation is not None

    # The stateful tracker ingests it and returns a BiasStatus without raising.
    tracker = BiasStatusTracker(confirmation_cycles=1)
    status = tracker.evaluate(parsed, {"delta": {"last_price": 2350.0}})
    assert status is not None
    assert status.status in {"HOLDS", "FLIPPED", "INVALIDATED_AMBIGUOUS"}


async def test_raw_caller_stays_brain_only_under_mech_flag(_init_bd):
    """The safety invariant: a direct generate_brief_result WITHOUT mech_override
    (the raw-hourly / WebSocket / cache-warm shape) runs the BRAIN even when the
    global flag is mech. mech substitution is override-gated, not flag-gated."""
    orch = _specialist("mech", _CountingProvider(_code_dims()))
    result = await orch.generate_brief_result("GCM6")  # no mech_override
    assert result is not None
    assert result.provider != "mech"
    assert result.model != "mech-directive-v1"
    assert _BRAIN_MARKER in result.content  # the scripted brain body


# ── llm / shadow unchanged (byte-identical to pre-D) ─────────────────────────


@pytest.mark.parametrize("mode", ["llm", "shadow"])
async def test_llm_and_shadow_return_the_brain_brief(_init_bd, mode):
    """llm/shadow keep the brain canonical: the returned brief_result is the brain
    brief (NOT the synthesizer) — byte-identical to pre-D behaviour, one brain call."""
    provider = _CountingProvider(_code_dims())
    orch = _specialist(mode, provider)
    build = await _run_bias_cycle(orch)
    assert build is not None
    assert build.brief_result.provider != "mech"
    assert _BRAIN_MARKER in build.brief_result.content
    # Exactly one brain LLM call (the canonical brain; no override, no reference).
    assert provider.calls == 1


# ── mech_shadow mode ─────────────────────────────────────────────────────────


async def test_mech_shadow_canonical_is_byte_identical_to_mech(_init_bd):
    """(a) The mech_shadow canonical snapshot/brief equals the SAME cycle run in
    mech — the reference call is observationally invisible to the canonical path."""
    mech_build = await _run_bias_cycle(_specialist("mech", _CountingProvider(_code_dims())))
    shadow_build = await _run_bias_cycle(
        _specialist("mech_shadow", _CountingProvider(_code_dims()))
    )
    assert mech_build is not None and shadow_build is not None

    # The canonical brief bytes + parsed directive fields match exactly.
    assert shadow_build.brief_result.content == mech_build.brief_result.content
    assert shadow_build.snapshot.brief_text == mech_build.snapshot.brief_text
    ms, mm = shadow_build.snapshot.parsed_brief, mech_build.snapshot.parsed_brief
    assert (ms.regime, ms.bias, ms.conviction, ms.primary_p) == (
        mm.regime,
        mm.bias,
        mm.conviction,
        mm.primary_p,
    )
    assert ms.raw == mm.raw


async def test_mech_shadow_returned_brief_result_is_mech_not_brain(_init_bd):
    """(a2) CANONICAL-LEAK GUARD: the RETURNED brief_result (main.py broadcasts it)
    carries the MECH content/provider/alert, NOT the scripted brain reference."""
    orch = _specialist("mech_shadow", _CountingProvider(_code_dims()))
    build = await _run_bias_cycle(orch)
    assert build is not None

    br = build.brief_result
    assert br.provider == "mech"
    assert br.model == "mech-directive-v1"
    assert br.total_tokens == 0
    assert br.fallback_alert is None
    assert "<brief_directive>" in br.content
    # The scripted brain prose is in brain_text (the row), NEVER on brief_result.
    assert _BRAIN_MARKER not in br.content


async def test_mech_shadow_persists_one_row_with_brain_populated(_init_bd):
    """(b) Exactly ONE mech_shadow row; brain_* from the scripted reference brief;
    brain_text set; match flags computed."""
    orch = _specialist("mech_shadow", _CountingProvider(_code_dims()))
    build = await _run_bias_cycle(orch)
    assert build is not None

    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    row = rows[0]
    assert row.brief_mode == "mech_shadow"
    assert row.cycle_id == build.snapshot.cycle_id
    # brain_* parsed from the scripted reference directive.
    assert row.brain_regime == "CONTINUATION"
    assert row.brain_bias == "LONG"
    assert row.brain_conviction == "STRONG"
    assert row.brain_primary_p == 0.60
    assert row.brain_malformed is False
    # brain_text carries the reference call's full content (mech_shadow ONLY).
    assert row.brain_text is not None
    assert _BRAIN_MARKER in row.brain_text
    # Match flags are computed (bool, not None — brain fields present).
    assert isinstance(row.match_bias, bool)
    assert isinstance(row.match_regime, bool)
    assert isinstance(row.match_conviction, bool)
    assert row.match_bias == (row.bias == row.brain_bias)


async def test_mech_shadow_makes_exactly_one_brain_call(_init_bd):
    """(c) Exactly ONE LLM brain call per cycle — the reference call (proving the
    canonical override path made none)."""
    provider = _CountingProvider(_code_dims())
    orch = _specialist("mech_shadow", provider)
    build = await _run_bias_cycle(orch)
    assert build is not None
    assert provider.calls == 1


async def test_mech_shadow_reference_failure_isolated(_init_bd):
    """(d) The reference brain call fails (provider raises): the canonical snapshot,
    the returned brief_result, and the staging-brief persistence are all unaffected;
    the row is persisted brief_mode="mech_shadow" with brain_* NULL."""
    orch = _specialist("mech_shadow", _RaisingProvider())
    build = await _run_bias_cycle(orch)
    # Canonical cycle unaffected — the mech directive still drove the whole cycle.
    assert build is not None
    assert build.brief_result.provider == "mech"
    assert "<brief_directive>" in build.brief_result.content
    assert build.snapshot.parsed_brief.malformed is False

    # The canonical (mech) brief still persisted.
    briefs = await _brief_rows(_init_bd)
    assert len(briefs) == 1

    # The B.3 row landed with brain_* NULL (reference failure) + mech_shadow mode.
    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    row = rows[0]
    assert row.brief_mode == "mech_shadow"
    assert row.brain_regime is None
    assert row.brain_bias is None
    assert row.brain_conviction is None
    assert row.brain_primary_p is None
    assert row.brain_malformed is None
    assert row.brain_text is None
    assert row.match_bias is None


async def test_mech_shadow_reference_kwargs_cache_false_no_override(_init_bd):
    """(e) The reference call's recorded kwargs carry cache=False and NO
    mech_override."""
    orch = _specialist("mech_shadow", _CountingProvider(_code_dims()))
    calls: list[dict] = []
    orig = orch.generate_brief_result

    async def _rec(instrument, **kwargs):
        calls.append(dict(kwargs))
        return await orig(instrument, **kwargs)

    orch.generate_brief_result = _rec
    build = await _run_bias_cycle(orch)
    assert build is not None

    # In a mech_shadow live cycle there are exactly two brief calls: the canonical
    # override + the reference. The reference is the one WITHOUT mech_override.
    ref_calls = [c for c in calls if "mech_override" not in c]
    canonical_calls = [c for c in calls if "mech_override" in c]
    assert len(ref_calls) == 1
    assert len(canonical_calls) == 1
    assert ref_calls[0]["cache"] is False
    assert "mech_override" not in ref_calls[0]


async def test_override_branch_position_get_recent_events(_init_bd):
    """(f) OVERRIDE-BRANCH POSITION (D.1 pin): a counting UOA provider records ZERO
    get_recent_events in a mech cycle (the canonical override does no context work)
    and EXACTLY ONE in a mech_shadow cycle (the reference call's own)."""
    mech_uoa = _CountingUOA()
    mech_orch = _specialist("mech", _CountingProvider(_code_dims()))
    mech_orch.set_uoa_signal_provider(mech_uoa)
    assert await _run_bias_cycle(mech_orch) is not None
    assert mech_uoa.recent_calls == 0

    shadow_uoa = _CountingUOA()
    shadow_orch = _specialist("mech_shadow", _CountingProvider(_code_dims()))
    shadow_orch.set_uoa_signal_provider(shadow_uoa)
    assert await _run_bias_cycle(shadow_orch) is not None
    assert shadow_uoa.recent_calls == 1


async def test_mech_shadow_skips_reference_when_mech_build_fails(_init_bd):
    """(review-fix 1) A FAILED mech build in a mech_shadow cycle makes EXACTLY ONE
    brain call — the canonical fallback (no override) — NOT two.

    When ``_build_mech_directive_safely`` builds nothing the canonical
    ``generate_brief_result`` runs the brain as its fallback (no ``mech_override``);
    the §1.9 reference call exists solely to feed the diff row, and no row is written
    when mech is None (``_persist_mech_directive_row`` early-returns), so firing it
    would be a SECOND identical brain call. It must be skipped: the returned brief
    degrades safely to the brain and NO staging_mech_directives row lands.
    """
    provider = _CountingProvider(_code_dims())
    orch = _specialist("mech_shadow", provider)
    # Force the mech build to fail (instance override — a plain callable, not a bound
    # method, so it is invoked with the positional build args, no self).
    orch._build_mech_directive_safely = lambda *a, **k: (None, None)

    build = await _run_bias_cycle(orch)
    assert build is not None
    # Exactly ONE brain call — the canonical fallback. (Pre-fix this fired twice.)
    assert provider.calls == 1
    # Safe degradation: the returned brief is the BRAIN brief, not a mech directive.
    assert build.brief_result.provider != "mech"
    assert _BRAIN_MARKER in build.brief_result.content
    # No B.3 row (mech None ⇒ _persist_mech_directive_row early-returns).
    assert await _mech_rows(_init_bd) == []


# ── mech_shadow SHADOW cycle (generate_specialist_shadow_cycle) ───────────────
# The shadow cycle's reference call differs from the live cycle's: it threads NO
# previous_daily. These vectors mirror the critical live-cycle pins for that path.


async def test_mech_shadow_shadow_cycle_persisted_brief_is_mech_not_brain(_init_bd):
    """(review-fix 3a) SHADOW-CYCLE binding rule: the mech_shadow shadow cycle
    persists the MECH directive as the canonical staging brief (never the brain);
    the brain reference lands ONLY in the diff row's brain_text — they never cross."""
    orch = _specialist("mech_shadow", _CountingProvider(_code_dims()))
    summary = await _run_shadow_cycle(orch)
    assert summary is not None

    # The single persisted staging brief is the MECH directive, not the brain.
    briefs = await _brief_rows(_init_bd)
    assert len(briefs) == 1
    assert "<brief_directive>" in briefs[0].content
    assert _BRAIN_MARKER not in briefs[0].content  # the brain never became canonical

    # The brain reference is captured SEPARATELY, in the diff row's brain_text.
    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    assert rows[0].brief_mode == "mech_shadow"
    assert rows[0].brain_text is not None
    assert _BRAIN_MARKER in rows[0].brain_text


async def test_the_shadow_cycle_row_also_carries_the_inputs_snapshot(_init_bd):
    """The SHADOW cycle is the second writer of a directive row (D504 item 2).

    Its snapshot arm is separate from the live cycle's: a mutant that stops the
    shadow call site passing it survives every other test in the package.
    """
    import json

    orch = _specialist("mech_shadow", _CountingProvider(_code_dims()))
    assert await _run_shadow_cycle(orch) is not None

    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    payload = json.loads(rows[0].inputs_json)
    assert payload["price"] == 2350.0
    assert {"dominant_side", "flow_agreement", "trend_1h"} <= set(payload)


async def test_mech_shadow_shadow_cycle_reference_kwargs(_init_bd):
    """(review-fix 3b) The shadow cycle makes exactly ONE brain brief call — the
    reference — whose recorded kwargs carry cache=False, NO mech_override, and NO
    previous_daily (the shadow cycle's canonical call passes none either, unlike the
    live cycle). The canonical call DOES carry mech_override (it took the override)."""
    orch = _specialist("mech_shadow", _CountingProvider(_code_dims()))
    calls: list[dict] = []
    orig = orch.generate_brief_result

    async def _rec(instrument, **kwargs):
        calls.append(dict(kwargs))
        return await orig(instrument, **kwargs)

    orch.generate_brief_result = _rec
    summary = await _run_shadow_cycle(orch)
    assert summary is not None

    ref_calls = [c for c in calls if "mech_override" not in c]
    canonical_calls = [c for c in calls if "mech_override" in c]
    # Exactly one canonical (override) brief call + one reference (brain) brief call.
    assert len(canonical_calls) == 1
    assert len(ref_calls) == 1
    assert ref_calls[0]["cache"] is False
    assert "mech_override" not in ref_calls[0]
    # The shadow cycle threads NO previous_daily to EITHER brief call.
    assert "previous_daily" not in ref_calls[0]
    assert "previous_daily" not in canonical_calls[0]


async def test_mech_shadow_shadow_cycle_row_brain_populated(_init_bd):
    """(review-fix 3c) The shadow cycle writes exactly ONE brief_mode="mech_shadow"
    diff row with brain_* populated from the scripted reference brief."""
    orch = _specialist("mech_shadow", _CountingProvider(_code_dims()))
    summary = await _run_shadow_cycle(orch)
    assert summary is not None

    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    row = rows[0]
    assert row.brief_mode == "mech_shadow"
    assert row.cycle_id == summary["cycle_id"]
    assert row.brain_regime == "CONTINUATION"
    assert row.brain_bias == "LONG"
    assert row.brain_conviction == "STRONG"
    assert row.brain_primary_p == 0.60
    assert row.brain_malformed is False
    assert row.brain_text is not None
    assert _BRAIN_MARKER in row.brain_text
    # Match flags computed (brain fields present).
    assert isinstance(row.match_bias, bool)


async def test_mech_shadow_shadow_cycle_reference_failure_isolated(_init_bd):
    """(review-fix 3d) A raising provider fails the shadow cycle's reference brain
    call: the canonical mech brief still persists and the diff row lands brief_mode=
    "mech_shadow" with every brain_* NULL."""
    orch = _specialist("mech_shadow", _RaisingProvider())
    summary = await _run_shadow_cycle(orch)
    assert summary is not None

    # The canonical (mech) brief still persisted, unaffected by the reference failure.
    briefs = await _brief_rows(_init_bd)
    assert len(briefs) == 1
    assert "<brief_directive>" in briefs[0].content
    assert _BRAIN_MARKER not in briefs[0].content

    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    row = rows[0]
    assert row.brief_mode == "mech_shadow"
    assert row.brain_regime is None
    assert row.brain_bias is None
    assert row.brain_conviction is None
    assert row.brain_primary_p is None
    assert row.brain_malformed is None
    assert row.brain_text is None
    assert row.match_bias is None


async def test_shadow_cycle_mech_build_failure_single_brain_call(_init_bd):
    """(whole-plan F8) The SHADOW cycle's failed-mech-build pin, mirroring the live
    cycle's: mech_shadow with a None mech build makes EXACTLY ONE brain call (the
    canonical fallback), persists the BRAIN brief, skips the reference, writes no
    diff row. The duplicated second-cycle branch must degrade identically."""
    provider = _CountingProvider(_code_dims())
    orch = _specialist("mech_shadow", provider)
    orch._build_mech_directive_safely = lambda *a, **k: (None, None)

    summary = await _run_shadow_cycle(orch)
    assert summary is not None
    assert provider.calls == 1
    briefs = await _brief_rows(_init_bd)
    assert len(briefs) == 1
    assert _BRAIN_MARKER in briefs[0].content
    assert await _mech_rows(_init_bd) == []


async def test_shadow_cycle_llm_mode_routing(_init_bd):
    """(whole-plan F8) llm-mode routing on the SHADOW cycle: brain canonical, one
    brain call, NO staging_mech_directives row."""
    provider = _CountingProvider(_code_dims())
    orch = _specialist("llm", provider)
    summary = await _run_shadow_cycle(orch)
    assert summary is not None
    assert provider.calls == 1
    briefs = await _brief_rows(_init_bd)
    assert len(briefs) == 1
    assert _BRAIN_MARKER in briefs[0].content
    assert await _mech_rows(_init_bd) == []


async def test_shadow_cycle_shadow_mode_routing(_init_bd):
    """(whole-plan F8) shadow-mode routing on the SHADOW cycle: brain canonical
    (single call, no reference), diff row brief_mode="shadow" with brain_* parsed
    from the SAME canonical result and brain_text NULL (the canonical brief is
    already persisted — B.3 forbids duplicating it)."""
    provider = _CountingProvider(_code_dims())
    orch = _specialist("shadow", provider)
    summary = await _run_shadow_cycle(orch)
    assert summary is not None
    assert provider.calls == 1
    briefs = await _brief_rows(_init_bd)
    assert len(briefs) == 1
    assert _BRAIN_MARKER in briefs[0].content

    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    row = rows[0]
    assert row.brief_mode == "shadow"
    assert row.brain_bias == "LONG"
    assert row.brain_text is None
    assert isinstance(row.match_bias, bool)


async def test_shadow_cycle_mech_mode_routing(_init_bd):
    """(whole-plan F8) mech-mode routing on the SHADOW cycle: ZERO brain calls,
    the persisted staging brief is the synthesizer's, row brief_mode="mech" with
    every brain_* NULL by design."""
    provider = _CountingProvider(_code_dims())
    orch = _specialist("mech", provider)
    summary = await _run_shadow_cycle(orch)
    assert summary is not None
    assert provider.calls == 0
    briefs = await _brief_rows(_init_bd)
    assert len(briefs) == 1
    assert "<brief_directive>" in briefs[0].content
    assert _BRAIN_MARKER not in briefs[0].content

    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    row = rows[0]
    assert row.brief_mode == "mech"
    assert row.brain_regime is None
    assert row.brain_text is None
    assert row.match_bias is None


# ── Squeeze-carry source (whole-plan F1) ──────────────────────────────────────
# The standing squeeze watch lives on the PROD orchestrator's tracker (main.py
# installs the cycle snapshot there; its signal path's evaluate() arms it). The
# mech build must read carry through the brief_source seam — this specialist
# orchestrator's own tracker never ingests a live directive.


async def test_mech_carry_reads_standing_watch_from_brief_source(_init_bd):
    """(whole-plan F1) With the prod orchestrator's tracker armed LONG and the
    specialist orchestrator's own tracker cold, the mech directive carries the
    standing watch forward: squeeze_watch == "LONG" (no arm/supersede evidence in
    this fixture — the ladder degrades to {} so PT is None)."""
    prod = _specialist("llm", _CountingProvider(_code_dims()))
    prod._bias_tracker._squeeze_watch_dir = "LONG"
    prod._bias_tracker._squeeze_watch_armed_at = datetime.now(timezone.utc)

    orch = _specialist("mech", _CountingProvider(_code_dims()), brief_source=prod)
    assert await _run_bias_cycle(orch) is not None
    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    assert rows[0].squeeze_watch == "LONG"


async def test_mech_carry_without_brief_source_stays_none(_init_bd):
    """Control for the F1 pin: the identical cycle with NO brief_source (only the
    own, never-armed tracker) emits NONE — proving the LONG above flowed through
    the seam and not from the fixture."""
    orch = _specialist("mech", _CountingProvider(_code_dims()))
    assert await _run_bias_cycle(orch) is not None
    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    assert rows[0].squeeze_watch == "NONE"

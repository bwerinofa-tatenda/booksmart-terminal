"""Plan 3 Commit B — distiller + shadow wiring + staging_mech_directives.

Drives the specialist BIAS cycle (``_build_specialist_bias_cycle`` via
``generate_specialist_live_bias``) under each ``brief_mode`` and asserts the B.2
branch behaviour + B.3 persistence:

  * shadow mode → the brain brief is UNCHANGED and EXACTLY ONE
    ``staging_mech_directives`` row lands with match flags computed;
  * llm mode → no ``staging_mech_directives`` row (and a byte-identical brain
    brief, proving shadow adds a row without touching the brain);
  * mech / mech_shadow → route to the shadow branch at this tree state
    (brief_mode="shadow" row, brain canonical);
  * distiller totality → an empty ctx yields a ``SynthInputs`` of Nones, no raise.

Recording/scripted-provider harness mirrors
``tests/ai/test_specialist_shadow_lineage.py``.
"""

from __future__ import annotations

import pytest
from sqlalchemy import select

from booksmart.ai.mech_inputs import build_synth_inputs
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


@pytest.fixture()
async def _init_bd(bd_session):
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
        latency_by_key={key: 12.0 for key in SPECIALISTS},
    )


class _FakeRuntime:
    """Returns the fixed panel, stamping the cycle_id. Carries the live grid."""

    _provider = "openrouter"
    _model = "deepseek/deepseek-v4-flash:free"
    _level_grid = 2.0

    async def generate_panel(self, ctx, *, cycle_id=None):
        from dataclasses import replace

        return replace(_fixed_panel(), cycle_id=cycle_id)


def _code_dims() -> int:
    return fuse_panel(_fixed_panel()).dimensions_aligned


# ── Scripted brief provider (the "brain") ────────────────────────────────────


def _directive(dims: int) -> str:
    return (
        "## PRIMARY HYPOTHESIS\nFused brain.\n"
        "<brief_directive>\n"
        "regime: CONTINUATION\n"
        "bias: LONG\n"
        "conviction: STRONG\n"
        "primary_p: 0.60\n"
        f"dimensions_aligned: {dims}\n"
        "invalidation: SVI_REGIME:TRENDING_SHORT\n"
        "</brief_directive>\n"
    )


def _stored(dims: int) -> str:
    """The brief bytes as PERSISTED — generate_brief_result strips the content."""
    return _directive(dims).strip()


class _ScriptedProvider:
    """Brief prompt → a fixed directive (the deterministic brain brief)."""

    name = "deepseek"

    def __init__(self, dims: int) -> None:
        self._dims = dims

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        del system_prompt, user_prompt, kwargs
        return AIResponse(
            text=_directive(self._dims), provider=self.name, model=model or "deepseek-v4-pro"
        )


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


def _staging_binding() -> SignalRepoBinding:
    from booksmart.signals import attempts as a
    from booksmart.signals import repository as r

    return SignalRepoBinding(
        count_signals_for_session=r.count_staging_signals_for_session,
        record_attempt=a.record_staging_attempt,
        update_signal_payload=r.update_staging_signal_payload,
        load_active_signals=r.load_active_staging_signals,
    )


def _specialist(brief_mode: str, dims: int) -> AIOrchestrator:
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
        brief_mode=brief_mode,
        repo_binding=_staging_binding(),
        external_brief_cache=False,
        specialist_runtime=_FakeRuntime(),
    )


async def _run_bias_cycle(orch: AIOrchestrator):
    return await orch.generate_specialist_live_bias(
        "GCM6", source_killzone="LON1", session="NEW_YORK"
    )


async def _mech_rows(bd):
    async with bd.get_bd_session() as db:
        return (
            await db.execute(select(StagingMechDirectiveModel))
        ).scalars().all()


async def _brief_rows(bd):
    async with bd.get_bd_session() as db:
        return (
            await db.execute(select(StagingMarketBriefModel))
        ).scalars().all()


# ── Tests ─────────────────────────────────────────────────────────────────────


def test_distiller_totality_empty_ctx():
    """An empty ctx yields a SynthInputs of Nones (no raise) — the B.1 totality."""
    dims = _code_dims()
    fusion = fuse_panel(_fixed_panel())
    panel = _fixed_panel()

    class _P:
        tick_size = 0.10

    si = build_synth_inputs({}, fusion, panel, None, _P())
    # ctx-derived optional concepts all degrade to None / empty.
    assert si.price is None
    assert si.vah is None and si.val is None and si.poc is None
    assert si.options_regime is None
    assert si.call_wall is None and si.put_wall is None
    assert si.absorption_events == ()
    assert si.sweep_events == ()
    assert si.calendar_next is None
    assert si.trend_1h is None and si.trend_30m is None and si.vol_30m is None
    assert si.value_reject_active is False
    # fusion-derived required fields still populated (never None).
    assert si.dominant_side == fusion.dominant_side
    assert si.flow_direction == fusion.flow_vote.direction
    # findings threaded through untouched.
    assert set(si.findings) == set(panel.findings)
    del dims


async def test_shadow_mode_persists_one_mech_row_with_match_flags(_init_bd):
    dims = _code_dims()
    orch = _specialist("shadow", dims)

    build = await _run_bias_cycle(orch)
    assert build is not None

    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    row = rows[0]
    assert row.brief_mode == "shadow"
    assert row.cycle_id == build.snapshot.cycle_id
    assert row.panel_id == build.snapshot.panel_id
    assert row.instrument == "GCM6"
    # The synthesizer's directive fields are populated.
    assert row.bias in {"LONG", "SHORT", "NEUTRAL"}
    assert row.regime is not None
    assert row.conviction is not None
    assert row.primary_p is not None
    assert row.dimensions_aligned is not None
    assert row.digest_text
    # rules_fired is JSON.
    import json

    assert isinstance(json.loads(row.rules_fired), list)
    # brain_* from THIS cycle's canonical brain brief (the scripted directive).
    assert row.brain_regime == "CONTINUATION"
    assert row.brain_bias == "LONG"
    assert row.brain_conviction == "STRONG"
    assert row.brain_primary_p == 0.60
    assert row.brain_malformed is False
    # brain_text stays NULL in shadow (the brief is stored in staging_market_briefs).
    assert row.brain_text is None
    # Match flags are COMPUTED (bool, not None — brain fields are present).
    assert isinstance(row.match_bias, bool)
    assert isinstance(row.match_regime, bool)
    assert isinstance(row.match_conviction, bool)
    # match_bias reflects the actual comparison.
    assert row.match_bias == (row.bias == row.brain_bias)


async def test_llm_mode_persists_no_mech_row_and_brain_brief_unchanged(_init_bd):
    dims = _code_dims()
    orch = _specialist("llm", dims)

    build = await _run_bias_cycle(orch)
    assert build is not None

    # No mech directive row in llm mode.
    assert await _mech_rows(_init_bd) == []
    # The brain brief still persisted (byte-identical to the scripted directive).
    briefs = await _brief_rows(_init_bd)
    assert len(briefs) == 1
    assert briefs[0].content == _stored(dims)


async def test_shadow_leaves_brain_brief_bytes_identical_to_llm(_init_bd):
    """The persisted brain brief bytes are the same under llm and shadow (STOP-IF)."""
    dims = _code_dims()

    llm_build = await _run_bias_cycle(_specialist("llm", dims))
    assert llm_build is not None
    shadow_build = await _run_bias_cycle(_specialist("shadow", dims))
    assert shadow_build is not None

    briefs = await _brief_rows(_init_bd)
    contents = {b.content for b in briefs}
    # Both cycles wrote the SAME brain brief bytes (shadow added only the mech row).
    assert contents == {_stored(dims)}
    # Exactly one mech row overall — from the shadow cycle only.
    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    assert rows[0].cycle_id == shadow_build.snapshot.cycle_id


@pytest.mark.parametrize("mode", ["mech", "mech_shadow"])
async def test_mech_modes_route_as_shadow_at_commit_b(_init_bd, mode):
    """At the Commit-B tree state mech/mech_shadow are inert: shadow-branch routing.

    The mech_override seam does not exist until Commit D, so the row is written with
    brief_mode="shadow", the brain stays canonical, and NO brain_text is stored.
    """
    dims = _code_dims()
    orch = _specialist(mode, dims)

    build = await _run_bias_cycle(orch)
    assert build is not None

    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    # The inert branch persists brief_mode="shadow" (never the raw mech/mech_shadow).
    assert rows[0].brief_mode == "shadow"
    assert rows[0].brain_bias == "LONG"  # brain remained canonical + diffed
    assert rows[0].brain_text is None

    # The canonical brief the cycle returned is the BRAIN brief (no mech override).
    assert build.brief_result.content == _stored(dims)

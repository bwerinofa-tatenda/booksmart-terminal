"""Plan 3 Commit B — distiller + shadow wiring + staging_mech_directives.

Drives the specialist BIAS cycle (``_build_specialist_bias_cycle`` via
``generate_specialist_live_bias``) under each ``brief_mode`` and asserts the B.2
branch behaviour + B.3 persistence:

  * shadow mode → the brain brief is UNCHANGED and EXACTLY ONE
    ``staging_mech_directives`` row lands with match flags computed;
  * llm mode → no ``staging_mech_directives`` row (and a byte-identical brain
    brief, proving shadow adds a row without touching the brain);
  * distiller totality → an empty ctx yields a ``SynthInputs`` of Nones, no raise.

The ``mech`` / ``mech_shadow`` end-to-end behaviour (the override cutover) lands
in Commit D and is covered by ``tests/ai/test_mech_directive_cutover.py`` — those
modes are no longer inert once the ``mech_override`` seam exists.

Recording/scripted-provider harness mirrors
``tests/ai/test_specialist_shadow_lineage.py``.
"""

from __future__ import annotations

import pytest
from datetime import datetime, timezone
from sqlalchemy import select

from booksmart.ai import mech_dimensions, mech_inputs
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


def _raw_hourly() -> AIOrchestrator:
    """A NON-specialist orchestrator (``specialist_runtime`` left at its None default,
    ``brief_mode`` at its "shadow" default) — the prod raw-hourly shape constructed at
    main.py:2251. The mech build lives INSIDE the two specialist cycle methods, behind
    the ``specialist_runtime``-None early return (orchestrator.py:2082/2331); this
    orchestrator must never build a MechDirective or write a staging_mech_directives row.
    """
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider(_code_dims()))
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


def test_distiller_totality_malformed_typed_ctx():
    """Malformed-TYPED ctx sections/containers degrade like an absent key (no raise).

    A section stored as a non-dict (svi/volume_profile/hedging_pressure) or an event
    container stored as a non-list (calendar/absorption_at_levels/absorption_sweeps)
    must resolve to None/empty exactly as an absent key would — never a KeyError on
    ``calendar[0]`` nor an AttributeError on ``.get`` (the B.1 totality contract).
    """
    fusion = fuse_panel(_fixed_panel())
    panel = _fixed_panel()

    class _P:
        tick_size = 0.10

    ctx = {
        "calendar": {},  # dict, not a list → no calendar[0]
        "svi": "error",  # non-dict string → no .get
        "volume_profile": 123,  # non-dict scalar
        "hedging_pressure": "x",  # non-dict string
        "absorption_at_levels": "bad",  # non-list container
        "absorption_sweeps": {},  # dict, not a list
    }
    si = build_synth_inputs(ctx, fusion, panel, None, _P())  # must not raise

    assert si.vah is None and si.val is None and si.poc is None
    assert si.svi_pressure_price_divergence is False
    assert si.options_regime is None
    assert si.call_wall is None and si.put_wall is None
    assert si.absorption_events == ()
    assert si.sweep_events == ()
    assert si.calendar_next is None


def test_distiller_calendar_selects_nearest_not_feed_order():
    """Out-of-order calendar → the NEAREST event (smallest minutes_until) is chosen,
    not ``[0]``: the unsorted-feed-order bug the review flagged (finding 3)."""
    fusion = fuse_panel(_fixed_panel())
    panel = _fixed_panel()

    class _P:
        tick_size = 0.10

    ctx = {
        "calendar": [
            {"event_name": "FOMC", "minutes_until": 120.0, "impact": "HIGH"},
            {"event_name": "CPI", "minutes_until": 15.0, "impact": "MEDIUM"},
            {"event_name": "PPI", "minutes_until": 45.0, "impact": "LOW"},
        ]
    }
    si = build_synth_inputs(ctx, fusion, panel, None, _P())
    assert si.calendar_next is not None
    assert si.calendar_next.name == "CPI"
    assert si.calendar_next.minutes_until == 15.0
    assert si.calendar_next.impact == "MEDIUM"


def test_distiller_calendar_all_none_minutes_degrades_to_none():
    """A calendar whose entries carry no numeric minutes_until → calendar_next None."""
    fusion = fuse_panel(_fixed_panel())
    panel = _fixed_panel()

    class _P:
        tick_size = 0.10

    ctx = {
        "calendar": [
            {"event_name": "TBD1", "minutes_until": None, "impact": "HIGH"},
            {"event_name": "TBD2", "minutes_until": "n/a", "impact": "LOW"},
        ]
    }
    si = build_synth_inputs(ctx, fusion, panel, None, _P())
    assert si.calendar_next is None


async def test_prod_orchestrator_unchanged(_init_bd):
    """A non-specialist (prod raw-hourly) orchestrator builds NO MechDirective and
    writes NO staging_mech_directives row.

    The mech build sits inside ``_build_specialist_bias_cycle`` and
    ``generate_specialist_shadow_cycle``, both guarded by the ``specialist_runtime``
    -None early return (orchestrator.py:2082/2331). ``brief_mode`` is left at its
    "shadow" default — the mode under which a row WOULD be written if the mech build
    were reachable — so this test fails if a refactor lifts ``_build_mech_directive_safely``
    above that guard or onto a shared path.
    """
    orch = _raw_hourly()
    assert orch._specialist_runtime is None

    # Both specialist cycle entry points early-return None at the guard ...
    assert (
        await orch.generate_specialist_live_bias(
            "GCM6", source_killzone="LON1", session="NEW_YORK"
        )
        is None
    )
    assert (
        await orch.generate_specialist_shadow_cycle(
            "GCM6", source_killzone="LON1", session="NEW_YORK"
        )
        is None
    )

    # ... and NO mech directive row (and no staging brief row) was written.
    assert await _mech_rows(_init_bd) == []
    assert await _brief_rows(_init_bd) == []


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


# ── Council #3: the snapshot carries WHO wrote the directive ─────────────────
#
# The flag says the mechanical producer is switched on; it says nothing about who
# wrote the ``<brief_directive>`` actually in hand. These pin the stamp that the
# signal path keys its retirement decisions off.


async def test_the_snapshot_stamps_the_synthesizer_as_the_producer(_init_bd):
    """``mech`` mode, no repair — the directive IS the synthesizer's."""
    orch = _specialist("mech", _code_dims())

    build = await _run_bias_cycle(orch)
    assert build is not None
    assert build.snapshot.producer == "mech"
    # And the snapshot is USABLE: the thing the live loop passes to generate_signal
    # alongside the stamp is a parsed directive, not None.
    assert build.snapshot.parsed_brief is not None
    assert build.snapshot.parsed_brief.malformed is False
    assert build.snapshot.brief_text


async def test_the_snapshot_stamps_the_brain_in_shadow_mode(_init_bd):
    """``shadow`` keeps the brain canonical, so the directive is the brain's.

    Without this the stamp could be a constant "mech" and every test above would
    still pass.
    """
    build = await _run_bias_cycle(_specialist("shadow", _code_dims()))
    assert build is not None
    assert build.snapshot.producer == "llm"


async def test_a_repaired_directive_is_stamped_as_the_brains(_init_bd, monkeypatch):
    """The sharpest case, and the one ``provider == "mech"`` alone gets wrong.

    A repair re-prompts through ``generate_brief_result`` WITHOUT ``mech_override``
    — it is a brain call — and its output REPLACES ``brief_result.content`` and
    ``.parsed_brief``. What it does not replace is ``.provider``, which stays
    "mech" from the original override. So a stamp keyed on the provider alone
    would report an LLM-authored directive as mechanical, the signal path would
    retire the veto off it, and the emission would be stamped ``provider="mech"``
    end to end. The ``not directive_repaired`` conjunct is what prevents that.
    """
    from booksmart.ai import specialists as _specialists_pkg

    async def _always_repaired(fusion, text, reprompt):
        del fusion, reprompt
        return _specialists_pkg.DirectiveValidation(
            ok=True,
            brain_count=None,
            code_count=0,
            repaired=True,
            repaired_text=text,
        )

    monkeypatch.setattr(_specialists_pkg, "validate_directive", _always_repaired)

    orch = _specialist("mech", _code_dims())
    build = await _run_bias_cycle(orch)
    assert build is not None
    assert build.snapshot.producer == "llm"


# ── Phase 4a: mech_dimensions findings swap ──────────────────────────────────
#
# The discriminating ctx below is ``{"volume_profile": {}}``: the panel fixture's
# volume_profile finding and the classifier's BOTH read STATE "BALANCE" — they
# differ ONLY in ``degraded``. That is the DEFER_STATE trap (contract.py:113-120)
# in miniature, so these tests also pin that a state-only comparison is blind to
# the swap.


class _Prod:
    tick_size = 0.10


_VP_ONLY_CTX = {"volume_profile": {}}


def test_the_switch_off_keeps_the_llm_findings():
    """Default ⇒ the panel's findings vote; the classifications are computed but unused."""
    panel = _fixed_panel()
    si = build_synth_inputs(_VP_ONLY_CTX, fuse_panel(panel), panel, None, _Prod())

    assert set(si.findings) == set(panel.findings)
    vp = si.findings["volume_profile"]
    assert vp.state == "BALANCE"
    # The tell: the LLM finding is a DETERMINED balance, the classifier's is a
    # DEFER. Same state, opposite meaning — only ``degraded`` separates them.
    assert vp.degraded is False
    assert vp is panel.findings["volume_profile"]


def test_the_switch_on_votes_on_the_classifications_not_the_panel():
    panel = _fixed_panel()
    si = build_synth_inputs(
        _VP_ONLY_CTX, fuse_panel(panel), panel, None, _Prod(), mech_findings=True
    )

    vp = si.findings["volume_profile"]
    assert vp.state == "BALANCE"  # identical STATE to the panel's …
    assert vp.degraded is True  # … but it is the classifier's DEFER, not the LLM's
    assert vp is not panel.findings["volume_profile"]


def test_the_swap_is_all_or_nothing():
    """A key the classifiers skip is ABSENT — it must not fall back to the panel.

    Mixing the two sources inside one directive would make its ``rules_fired``
    un-attributable to either, so the five dimensions with no ctx input this
    cycle drop out rather than silently keeping their LLM opinion.
    """
    panel = _fixed_panel()
    si = build_synth_inputs(
        _VP_ONLY_CTX, fuse_panel(panel), panel, None, _Prod(), mech_findings=True
    )

    assert set(si.findings) == {"volume_profile"}
    assert len(panel.findings) > 1  # the panel really did offer the others


def test_a_raising_classifier_is_dropped_not_propagated(monkeypatch):
    """The B.1 totality contract survives a broken classifier (never breaks the cycle)."""

    def _boom(ctx, ladder=None, now=None):
        raise RuntimeError("classifier exploded")

    monkeypatch.setitem(mech_dimensions.CLASSIFIERS, "volume_profile", _boom)

    panel = _fixed_panel()
    si = build_synth_inputs(
        _VP_ONLY_CTX, fuse_panel(panel), panel, None, _Prod(), mech_findings=True
    )
    assert si.findings == {}  # dropped, not raised


def test_parity_scores_state_and_degraded_as_a_pair(caplog):
    """Same STATE + different ``degraded`` counts as a DISAGREEMENT, not a match.

    Every key's DEFER state is also a legitimate computed state, so scoring
    ``state`` alone manufactures agreement between "I measured balance" and
    "I could not answer".
    """
    panel = _fixed_panel()
    mech = mech_dimensions.classify_all(_VP_ONLY_CTX, {}, datetime.now(timezone.utc))

    assert panel.findings["volume_profile"].state == mech["volume_profile"].state

    with caplog.at_level("INFO", logger="booksmart.ai.mech_inputs"):
        mech_inputs._log_findings_parity(dict(panel.findings), mech)

    line = next(r.getMessage() for r in caplog.records if "mech-findings parity" in r.getMessage())
    # 0/6: volume_profile disagrees on ``degraded`` despite the identical STATE,
    # and the other five are present-vs-absent.
    assert "parity 0/6" in line
    assert "volume_profile=BALANCE|BALANCE* X" in line

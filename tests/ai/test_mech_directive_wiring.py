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

import json
import re
from datetime import datetime, timezone

import pytest
from sqlalchemy import func, select

from booksmart.ai import mech_dimensions, mech_inputs
from booksmart.ai.mech_directive import PRIMARY_REGIMES
from booksmart.ai.mech_inputs import build_synth_inputs
from booksmart.ai.orchestrator import AIOrchestrator, SignalRepoBinding
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.ai.specialists.contract import STATE_ENUMS, Finding
from booksmart.ai.specialists.fusion import fuse_panel
from booksmart.ai.specialists.registry import SPECIALISTS
from booksmart.ai.specialists.runtime import SpecialistPanel
from booksmart.core.booksmart_data_models import (
    StagingFusionPanelModel,
    StagingMarketBriefModel,
    StagingMechDirectiveModel,
    StagingSpecialistFindingModel,
)
from booksmart.core.event_bus import EventBus
from booksmart.core.market_hours import ET_TZ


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


def _specialist(
    brief_mode: str,
    dims: int,
    *,
    mech_dimensions_enabled: bool = False,
    session_change=None,
) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider(dims))
    extra = {} if session_change is None else {"session_change": session_change}
    return AIOrchestrator(
        **extra,
        mech_dimensions_enabled=mech_dimensions_enabled,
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


async def _run_half_hour(orch: AIOrchestrator):
    return await orch.generate_specialist_half_hour("GCM6")


def _cycle_events(orch: AIOrchestrator) -> list:
    from booksmart.core.types import SpecialistCycleStored

    events: list = []
    orch.event_bus.subscribe(SpecialistCycleStored, events.append)
    return events


def _half_hour_orch(monkeypatch, *, mech_dimensions_enabled: bool = True) -> AIOrchestrator:
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "false")
    return _specialist("mech", _code_dims(), mech_dimensions_enabled=mech_dimensions_enabled)


async def _mech_rows(bd):
    async with bd.get_bd_session() as db:
        return (
            await db.execute(select(StagingMechDirectiveModel))
        ).scalars().all()


async def _sql_null_envelope_count(bd) -> int:
    async with bd.get_bd_session() as db:
        return (
            await db.execute(
                select(func.count())
                .select_from(StagingMechDirectiveModel)
                .where(StagingMechDirectiveModel.narrative_envelope.is_(None))
            )
        ).scalar_one()


async def _fusion_rows(bd):
    async with bd.get_bd_session() as db:
        return (
            await db.execute(select(StagingFusionPanelModel))
        ).scalars().all()


async def _finding_rows(bd) -> dict:
    async with bd.get_bd_session() as db:
        rows = (
            await db.execute(select(StagingSpecialistFindingModel))
        ).scalars().all()
    return {row.specialist_key: row for row in rows}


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


async def test_the_stored_row_carries_the_inputs_the_directive_was_built_from(_init_bd):
    # Without this the row says what was decided and not what it was given (D504).
    import json

    orch = _specialist("shadow", _code_dims())
    assert await _run_bias_cycle(orch) is not None

    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    payload = json.loads(rows[0].inputs_json)

    # The ctx value the cycle actually ran on, not a placeholder.
    assert payload["price"] == 2350.0
    # No ladder is threaded by this harness, so the trend concepts are stored as
    # the absent-but-known None rather than being left off the snapshot.
    assert payload["trend_1h"] is None
    assert {"dominant_side", "flow_agreement", "flow_direction", "findings"} <= set(payload)
    assert payload["dominant_side"] in {"LONG", "SHORT", "TIE", "NONE"}


async def test_a_row_written_without_a_snapshot_leaves_the_column_null(_init_bd):
    # Nullable by construction: every row written before migration 0044 is
    # legitimately NULL, so no reader may require the column.
    from booksmart.ai.mech_directive import MechDirective
    from booksmart.signals import repository as r

    await r.save_staging_mech_directive(
        MechDirective(
            regime="BALANCE",
            bias="NEUTRAL",
            conviction="WAIT",
            primary_p=0.30,
            dimensions_aligned=0,
            invalidation="SVI_REGIME:CHOPPY",
            squeeze_watch="NONE",
            alt1_bias="LONG",
            alt1_p=0.30,
            alt1_activation="SVI_REGIME:CHOPPY",
            alt2_bias="SHORT",
            alt2_p=0.20,
            alt2_activation="SVI_REGIME:CHOPPY",
            rules_fired=[],
            digest_text="digest",
            directive_block="<brief_directive>",
        ),
        brief_mode="mech",
    )

    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1
    assert rows[0].inputs_json is None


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


def _swapper(*, enabled: bool = True, brief_mode: str = "mech") -> AIOrchestrator:
    """An orchestrator whose interesting properties are the switch and the mode.

    ``brief_mode`` defaults to ``mech`` because that is where the swap is IN
    FORCE. The default is not ``llm`` — the orchestrator's own default — on
    purpose: these tests are about what the swap does when it happens, and the
    gate itself is pinned separately below.
    """
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider(0))
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContext(),
        prompt_builder=_StubPrompt(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        mech_dimensions_enabled=enabled,
        brief_mode=brief_mode,
    )


_NOW = datetime(2026, 8, 4, 12, 0, tzinfo=timezone.utc)


def test_the_switch_off_keeps_the_llm_findings():
    """Default ⇒ the panel is handed on untouched."""
    panel = _fixed_panel()
    effective, _ = _swapper(enabled=False)._apply_mech_dimensions(
        panel, _VP_ONLY_CTX, ladder={}, now=_NOW
    )

    assert effective is panel
    vp = effective.findings["volume_profile"]
    assert vp.state == "BALANCE"
    # The tell: the LLM finding is a DETERMINED balance, the classifier's is a
    # DEFER. Same state, opposite meaning — only ``degraded`` separates them.
    assert vp.degraded is False


def test_the_switch_on_votes_on_the_classifications_not_the_panel():
    panel = _fixed_panel()
    effective, _ = _swapper()._apply_mech_dimensions(
        panel, _VP_ONLY_CTX, ladder={}, now=_NOW
    )

    vp = effective.findings["volume_profile"]
    assert vp.state == "BALANCE"  # identical STATE to the panel's …
    assert vp.degraded is True  # … but it is the classifier's DEFER, not the LLM's
    assert vp is not panel.findings["volume_profile"]


def test_the_swap_is_all_or_nothing():
    """No LLM finding survives the swap — not one key falls back to the panel.

    Mixing the two sources inside one directive would make its ``rules_fired``
    un-attributable to either, so the five dimensions with no ctx input this
    cycle become typed DEFERs rather than silently keeping their LLM opinion.
    (A typed DEFER and an absent key fuse identically — ``_bias_sign`` returns 0
    for both — so this is the panel contract's shape, not a change of vote.)
    """
    panel = _fixed_panel()
    effective, _ = _swapper()._apply_mech_dimensions(
        panel, _VP_ONLY_CTX, ladder={}, now=_NOW
    )

    assert set(effective.findings) == set(panel.findings), "the panel contract is all seven"
    survivors = [
        k for k, f in effective.findings.items() if f is panel.findings.get(k)
    ]
    assert survivors == []


def test_the_swap_reaches_the_fusion_not_only_the_findings():
    """Council #4 — the defect this fix exists for.

    The swap used to happen inside ``build_synth_inputs``, which took its
    ``findings`` from the classifiers but ``dominant_side`` / ``long_dims`` /
    ``short_dims`` / the flow vote from ``fuse_panel(panel)`` — the LLM panel.
    Conviction is derived from those dimension counts, so a directive built
    "mechanically" could be emitted at a tier the LLM decided.

    The all-LONG fixture fuses to a confident LONG; the same ctx classifies to
    six DEFERs, which fuse to nothing. If the swap reaches the fusion, the two
    cannot agree.
    """
    panel = _fixed_panel()
    llm_fusion = fuse_panel(panel)
    assert llm_fusion.dominant_side == "LONG" and llm_fusion.dimensions_aligned >= 1

    effective, _ = _swapper()._apply_mech_dimensions(
        panel, _VP_ONLY_CTX, ladder={}, now=_NOW
    )
    mech_fusion = fuse_panel(effective)

    assert mech_fusion.dominant_side != "LONG"
    assert mech_fusion.dimensions_aligned == 0

    # ...and the distiller reports the fusion it was handed, from the same panel.
    si = build_synth_inputs(_VP_ONLY_CTX, mech_fusion, effective, None, _Prod())
    assert si.dominant_side == mech_fusion.dominant_side
    assert si.long_dims == mech_fusion.long_dimensions_aligned
    assert set(si.findings) == set(effective.findings)


def test_an_already_mechanical_panel_is_not_reclassified():
    """Council #10 — Phase 5's panel IS the classifications.

    Re-running them would compare mech against mech and print the diff under an
    ``llm|mech`` header. ``invoked_keys`` is the discriminator: no paid call was
    made, so no LLM authored this panel.
    """
    o = _swapper()
    mech_panel = o._build_mech_panel(_VP_ONLY_CTX, "cycle-1", ladder={}, now=_NOW)
    assert mech_panel.invoked_keys == ()

    assert o._apply_mech_dimensions(
        mech_panel, _VP_ONLY_CTX, ladder={}, now=_NOW
    ) == (mech_panel, None)


def test_the_swap_preserves_the_panel_id():
    """Lineage joins (findings → fusion → brief → signal) key on ``panel_id``."""
    panel = _fixed_panel()
    effective, _ = _swapper()._apply_mech_dimensions(
        panel, _VP_ONLY_CTX, ladder={}, now=_NOW
    )
    assert effective.panel_id == panel.panel_id == "fixed-panel-uuid"


def test_a_raising_classifier_degrades_that_key_and_keeps_the_cycle():
    """The B.1 totality contract survives a broken classifier (never breaks the cycle).

    ``classify_panel_findings`` widens a raising classifier to a typed DEFER
    rather than dropping the key, because fusion and persistence both count over
    the dict and a missing key would silently shrink the panel.
    """
    import pytest as _pytest

    monkeypatch = _pytest.MonkeyPatch()

    def _boom(ctx, ladder=None, now=None):
        raise RuntimeError("classifier exploded")

    monkeypatch.setitem(mech_dimensions.CLASSIFIERS, "volume_profile", _boom)
    try:
        effective, _ = _swapper()._apply_mech_dimensions(
            _fixed_panel(), _VP_ONLY_CTX, ladder={}, now=_NOW
        )
    finally:
        monkeypatch.undo()

    assert set(effective.findings) == set(SPECIALISTS)
    assert effective.findings["volume_profile"].degraded is True


def test_parity_scores_state_and_degraded_as_a_pair(caplog):
    """Same STATE + different ``degraded`` counts as a DISAGREEMENT, not a match.

    Every key's DEFER state is also a legitimate computed state, so scoring
    ``state`` alone manufactures agreement between "I measured balance" and
    "I could not answer".
    """
    panel = _fixed_panel()
    mech = mech_dimensions.classify_all(_VP_ONLY_CTX, {}, datetime.now(timezone.utc))

    assert panel.findings["volume_profile"].state == mech["volume_profile"].state

    parity = mech_inputs.compare_findings(dict(panel.findings), mech)
    with caplog.at_level("INFO", logger="booksmart.ai.mech_inputs"):
        mech_inputs.log_findings_parity(parity)

    line = next(r.getMessage() for r in caplog.records if "mech-findings parity" in r.getMessage())
    # 0/7: volume_profile disagrees on ``degraded`` despite the identical STATE,
    # and the other six are present-vs-absent.
    assert "parity 0/7" in line
    assert "volume_profile=BALANCE|BALANCE* X" in line


def test_the_parity_line_is_logged_by_the_swap_not_by_the_distiller(caplog):
    """The comparison must be emitted where BOTH sides exist.

    Inside the distiller it was emitted on every call including the ones with no
    LLM panel; here it is emitted exactly when a swap actually replaces one.
    """
    panel = _fixed_panel()
    o = _swapper()

    with caplog.at_level("INFO", logger="booksmart.ai.mech_inputs"):
        o._apply_mech_dimensions(panel, _VP_ONLY_CTX, ladder={}, now=_NOW)
    assert any("mech-findings parity" in r.getMessage() for r in caplog.records)

    caplog.clear()
    with caplog.at_level("INFO", logger="booksmart.ai.mech_inputs"):
        build_synth_inputs(_VP_ONLY_CTX, fuse_panel(panel), panel, None, _Prod())
    assert not any("mech-findings parity" in r.getMessage() for r in caplog.records)


async def test_the_swap_reaches_the_persisted_fusion_and_directive(_init_bd):
    """F12 — the wiring, end to end through the live bias cycle.

    Every test above calls ``_apply_mech_dimensions`` directly, which proves the
    helper and nothing about whether the cycle uses it. This runs the real cycle
    twice in ``mech`` mode with only the switch differing, and reads what was
    PERSISTED: the fusion row (council #4's half — ``dominant_side`` and the
    dimension scores) and the directive row (the findings half — ``rules_fired``
    is a predicate over the six findings).

    ``mech`` mode for both, deliberately. In ``shadow`` the brain's scripted
    ``dimensions_aligned`` is validated against the code count, so the swap makes
    the cycle reject its own brief and return None — a real behaviour, but it
    would make this comparison measure the validator instead of the swap.
    """
    dims = _code_dims()

    llm_build = await _run_bias_cycle(_specialist("mech", dims))
    assert llm_build is not None
    mech_build = await _run_bias_cycle(
        _specialist("mech", dims, mech_dimensions_enabled=True)
    )
    assert mech_build is not None

    fusions = {f.cycle_id: f for f in await _fusion_rows(_init_bd)}
    llm_fusion = fusions[llm_build.snapshot.cycle_id]
    mech_fusion = fusions[mech_build.snapshot.cycle_id]

    # The all-LONG panel fuses to a confident LONG; the stub ctx classifies to
    # almost nothing. If the swap did not reach fusion these would be equal.
    assert llm_fusion.dominant_side == "LONG"
    assert mech_fusion.dominant_side != "LONG"
    assert mech_fusion.long_alignment_score < llm_fusion.long_alignment_score

    directives = {d.cycle_id: d for d in await _mech_rows(_init_bd)}
    assert (
        directives[mech_build.snapshot.cycle_id].rules_fired
        != directives[llm_build.snapshot.cycle_id].rules_fired
    ), "the directive voted on the same findings under both switches"


async def test_specialists_off_and_mech_on_produces_a_usable_snapshot(
    _init_bd, monkeypatch
):
    """F13 — Phase 5's actual claim, which its own test never made.

    Phase 5 exists because the specialist guard stranded the system: 970 of 1,200
    recent attempts never reached ``build_context``, every one recorded as
    NO_CURRENT_SPECIALIST_BIAS, because no snapshot was ever installed. Its test
    asserted that the mechanical panel got built and that no LLM fan-out ran —
    both true of a cycle that then returns None, which would leave the system
    exactly as stranded.

    So this asserts the thing the live loop needs: a snapshot, with a directive
    the freshness gate will accept (``_live_specialist_bias_is_current`` rejects
    a malformed one) and the panel/brief text the signal call is handed.
    """
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "false")
    orch = _specialist("mech", _code_dims(), mech_dimensions_enabled=True)

    build = await _run_bias_cycle(orch)

    assert build is not None, "the cycle produced no snapshot — Phase 5's defect"
    snapshot = build.snapshot
    assert snapshot.parsed_brief is not None
    assert snapshot.parsed_brief.malformed is False
    assert snapshot.brief_text
    assert snapshot.panel_block
    assert snapshot.producer == "mech"


async def test_the_mechanical_cycle_makes_no_paid_panel_call(_init_bd, monkeypatch):
    """Inverse of the above: the snapshot did not come from a fan-out.

    ``_FakeRuntime.generate_panel`` is the only LLM panel source in this harness;
    poisoning it proves the completed cycle above never used it.
    """
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "false")
    orch = _specialist("mech", _code_dims(), mech_dimensions_enabled=True)

    async def _boom(ctx, *, cycle_id=None):
        raise AssertionError("an LLM panel fan-out survived")

    monkeypatch.setattr(orch._specialist_runtime, "generate_panel", _boom)

    assert await _run_bias_cycle(orch) is not None


class _SessionPoints:
    def __init__(self, result) -> None:
        self._result = result

    def get_session_points(self, *, now_epoch=None):
        if isinstance(self._result, Exception):
            raise self._result
        return self._result


async def test_the_bias_cycle_stores_the_cells_of_its_own_context(_init_bd, monkeypatch):
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "false")
    orch = _specialist("mech", _code_dims(), mech_dimensions_enabled=True)

    await _run_bias_cycle(orch)

    rows = await _finding_rows(_init_bd)
    cells = rows["cumulative_delta"].cells
    assert cells is not None, "the cycle stored no cells on the cumulative_delta row"
    assert cells["timeframes"][0]["tf"] == "5m"
    assert cells["timeframes"][0]["delta"] == 200
    assert cells["timeframes"][0]["points"] == 6.0
    assert cells["session_delta"] is None
    assert cells["session_points"] is None
    assert rows["svi"].cells is None


async def test_the_bias_cycle_stores_the_session_points_of_its_provider(
    _init_bd, monkeypatch
):
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "false")
    orch = _specialist(
        "mech",
        _code_dims(),
        mech_dimensions_enabled=True,
        session_change=_SessionPoints(14.5),
    )

    await _run_bias_cycle(orch)

    cells = (await _finding_rows(_init_bd))["cumulative_delta"].cells
    assert cells is not None, "the cycle stored no cells on the cumulative_delta row"
    assert cells["session_points"] == 14.5, (
        "the cycle didn't store the provider's session points: "
        f"{cells['session_points']!r}"
    )


async def test_a_failing_session_points_provider_does_not_stop_the_cycle(
    _init_bd, monkeypatch
):
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "false")
    orch = _specialist(
        "mech",
        _code_dims(),
        mech_dimensions_enabled=True,
        session_change=_SessionPoints(RuntimeError("no bars")),
    )

    await _run_bias_cycle(orch)

    rows = await _finding_rows(_init_bd)
    assert "cumulative_delta" in rows, "the cycle stored no cumulative_delta row"
    cells = rows["cumulative_delta"].cells
    assert cells["session_points"] is None
    assert cells["timeframes"][0]["tf"] == "5m"
    assert len(await _fusion_rows(_init_bd)) == 1


# ── measuring vs putting in force — the two questions the flag conflates ─────


@pytest.mark.parametrize("mode", ["llm", "shadow"])
def test_the_dark_modes_measure_without_swapping(mode, caplog):
    """``mech_dimensions_enabled`` with a BRAIN-canonical mode is Phase 4a's dark
    wiring, and the config validator permits it deliberately.

    In ``llm``/``shadow`` the brain writes the directive from
    ``render_panel_block(fusion, panel)``. Swap there and the brain's own prompt
    is rewritten with findings it did not produce — a mode this file promises to
    leave byte-identical. The comparison still has to run: a measurement gated on
    the switch it exists to inform measures nothing.
    """
    panel = _fixed_panel()
    with caplog.at_level("INFO", logger="booksmart.ai.mech_inputs"):
        effective, parity = _swapper(brief_mode=mode)._apply_mech_dimensions(
            panel, _VP_ONLY_CTX, ladder={}, now=_NOW
        )

    assert effective is panel, f"{mode} is brain-canonical; its panel is untouched"
    assert parity is not None and parity.total == 7
    assert any("mech-findings parity" in r.getMessage() for r in caplog.records)


@pytest.mark.parametrize("mode", ["mech", "mech_shadow"])
def test_the_canonical_modes_put_the_classifications_in_force(mode):
    """The same set that decides ``mech_override``: where the synthesizer writes
    the directive, the mechanical findings are what it writes it from."""
    panel = _fixed_panel()
    effective, parity = _swapper(brief_mode=mode)._apply_mech_dimensions(
        panel, _VP_ONLY_CTX, ladder={}, now=_NOW
    )

    assert effective is not panel
    assert effective.findings["volume_profile"].degraded is True
    assert parity is not None


async def test_the_dark_mode_cycle_still_yields_a_snapshot(_init_bd):
    """The regression this gate repairs, at the level that matters.

    Swapping under a brain-canonical mode does not merely change bytes: the
    brain's scripted ``dimensions_aligned`` then disagrees with the code count
    computed from the mechanical fusion, the repair fires and fails, and the
    cycle returns None — no snapshot, so the live loop is back to
    NO_CURRENT_SPECIALIST_BIAS. Pinned end to end, not on the helper.
    """
    build = await _run_bias_cycle(
        _specialist("llm", _code_dims(), mech_dimensions_enabled=True)
    )

    assert build is not None
    assert build.snapshot.parsed_brief is not None


async def test_the_dark_mode_leaves_the_brains_panel_block_byte_identical(_init_bd):
    """The contract this file states in ``_build_mech_directive_safely``:
    ``llm``/``shadow`` bytes unchanged. Compares the actual prompt input."""
    seen: dict[bool, str] = {}

    async def _run(dims_on: bool):
        orch = _specialist("llm", _code_dims(), mech_dimensions_enabled=dims_on)
        original = orch.generate_brief_result

        async def _spy(instrument, *, specialist_panel=None, **kwargs):
            seen[dims_on] = specialist_panel
            return await original(
                instrument, specialist_panel=specialist_panel, **kwargs
            )

        orch.generate_brief_result = _spy
        await _run_bias_cycle(orch)

    await _run(False)
    await _run(True)

    assert seen[True] == seen[False]
    assert "<specialist_panel" in seen[False]


def test_the_measurement_survives_a_quiet_log_level(caplog):
    """F9 — the comparison is not a side effect of logging.

    ``log_findings_parity`` used to compute the diff behind its own
    ``isEnabledFor(INFO)`` guard, so a container at ``LOG_LEVEL=WARNING`` deleted
    the sprint's headline measurement — and since the line was the only copy,
    nothing downstream could tell the difference between "they agreed" and "no
    one looked".
    """
    panel = _fixed_panel()
    with caplog.at_level("WARNING", logger="booksmart.ai.mech_inputs"):
        _, parity = _swapper()._apply_mech_dimensions(
            panel, _VP_ONLY_CTX, ladder={}, now=_NOW
        )

    assert not any("mech-findings parity" in r.getMessage() for r in caplog.records)
    assert parity is not None
    assert parity.agree == 0 and parity.total == 7
    assert "volume_profile=BALANCE|BALANCE* X" in parity.text


# ── F9 — the parity is persisted, not just printed ───────────────────────────


async def _parity_row(bd, orch):
    """The fusion row this cycle wrote, found by its own cycle_id."""
    build = await _run_bias_cycle(orch)
    assert build is not None, "the cycle produced no snapshot"
    rows = {f.cycle_id: f for f in await _fusion_rows(bd)}
    return rows[build.snapshot.cycle_id]


async def test_the_parity_is_persisted_on_the_fusion_row(_init_bd):
    """A log line is not a measurement anyone can query later."""
    row = await _parity_row(_init_bd, _specialist("mech", _code_dims(), mech_dimensions_enabled=True))

    assert row.findings_agree is not None
    assert 0 <= row.findings_agree <= 6
    assert row.findings_parity
    assert "volume_profile=" in row.findings_parity
    assert row.findings_in_force is True


async def test_a_dark_cycle_persists_the_parity_and_says_it_was_not_in_force(_init_bd):
    """``llm`` mode is where the measurement matters most and where the closer
    table — ``staging_mech_directives`` — writes no row at all.

    ``findings_in_force`` is what separates this from the row above; it cannot be
    read off ``cycle_mode``, which carries the cycle TYPE, not the brief mode.
    """
    row = await _parity_row(_init_bd, _specialist("llm", _code_dims(), mech_dimensions_enabled=True))

    assert row.findings_agree is not None
    assert row.findings_parity
    assert row.findings_in_force is False


async def test_an_unmeasured_cycle_stores_null_not_zero(_init_bd):
    """NULL is "no one looked"; 0 is "measured, agreed on nothing". Collapsing
    them would let a switched-off container read as total divergence."""
    row = await _parity_row(_init_bd, _specialist("mech", _code_dims(), mech_dimensions_enabled=False))

    assert row.findings_agree is None
    assert row.findings_parity is None
    assert row.findings_in_force is None


# ── F11 — what "specialists off" costs in each canonical mode ────────────────


async def _brief_calls(bd, mode: str, monkeypatch) -> int:
    """Count the paid brain calls one bias cycle makes with specialists off."""
    del bd
    monkeypatch.setenv("AI_SPECIALIST_ENABLED", "false")
    orch = _specialist(mode, _code_dims(), mech_dimensions_enabled=True)
    calls: list[str] = []
    original = orch.generate_brief_result

    async def _counting(instrument, **kwargs):
        result = await original(instrument, **kwargs)
        # A mech_override call is answered by the synthesizer, not the provider —
        # only the ones WITHOUT it reach the model chain.
        if kwargs.get("mech_override") is None:
            calls.append(instrument)
        return result

    orch.generate_brief_result = _counting
    assert await _run_bias_cycle(orch) is not None
    return len(calls)


async def test_mech_mode_with_specialists_off_makes_no_brain_call(_init_bd, monkeypatch):
    """The zero-LLM claim, in the mode that actually carries it."""
    assert await _brief_calls(_init_bd, "mech", monkeypatch) == 0


async def test_mech_shadow_still_pays_for_one_reference_brain_call(
    _init_bd, monkeypatch
):
    """F11 — Phase 5's tests only ever ran ``mech``, and the two modes differ here.

    ``mech_shadow`` fires one extra reference call (cache=False, no
    ``mech_override``) purely to fill the ``brain_*`` diff columns. That is the
    design and it is what ``mech_shadow`` costs — but it means "specialists off"
    does NOT mean "no LLM" until prod moves ``mech_shadow`` → ``mech``, which is
    an operator env change (D21) and not something this repo can assert.
    """
    assert await _brief_calls(_init_bd, "mech_shadow", monkeypatch) == 1


# ── Step 12: the narrative shadow envelope on the mech directive row ─────────


class _Narrator:
    """Replies to the narrative prompt with JSON naming the directive's own regime."""

    name = "narrator"

    def __init__(
        self,
        prose: str = "Buyers hold the initiative above value.",
        *,
        other_regime: bool = False,
        raw: str | None = None,
        error: Exception | None = None,
    ) -> None:
        self.prose, self.other_regime, self.raw, self.error = prose, other_regime, raw, error
        self.prompts: list[str] = []
        self.replied_regime: str | None = None

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs) -> AIResponse:
        del system_prompt, kwargs
        self.prompts.append(user_prompt)
        if self.error is not None:
            raise self.error
        text = self.raw
        if text is None:
            found = re.search(r"^\[\[regime\]\] = (\S+)$", user_prompt, re.MULTILINE)
            assert found, f"no regime line in the narrative prompt: {user_prompt[:200]!r}"
            regime = found.group(1)
            if self.other_regime:
                regime = next(other for other in PRIMARY_REGIMES if other != regime)
            self.replied_regime = regime
            text = json.dumps({"regime": regime, "lean": "neutral", "prose": self.prose})
        return AIResponse(text=text, provider=self.name, model=model or "narrator-model")


def _narrating(provider: _Narrator, *, narrative_enabled: bool = True) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _ScriptedProvider(_code_dims()))
    providers.register("narrator", provider)
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContext(),
        prompt_builder=_StubPrompt(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        brief_provider="narrator",
        brief_model="narrator-model",
        signal_veto_enabled=False,
        brief_mode="mech",
        narrative_enabled=narrative_enabled,
        repo_binding=_staging_binding(),
        external_brief_cache=False,
        specialist_runtime=_FakeRuntime(),
    )


async def _envelope_row(bd, provider: _Narrator, *, narrative_enabled: bool = True):
    build = await _run_bias_cycle(_narrating(provider, narrative_enabled=narrative_enabled))
    rows = await _mech_rows(bd)
    assert len(rows) == 1, f"expected one staging_mech_directives row, got {len(rows)}"
    return build, rows[0]


def _pick(envelope: dict | None, *keys: str) -> tuple | None:
    return None if envelope is None else tuple(envelope[key] for key in keys)


def _reference_and_cycle_clock(row) -> tuple[str | None, str]:
    stamp = row.narrative_envelope["reference_at"]
    cycle = json.loads(row.inputs_json)["calendar_facts"]["as_of_et"]
    if stamp is None:
        return None, cycle
    return datetime.fromisoformat(stamp).astimezone(ET_TZ).time().isoformat(), cycle


async def test_envelope_round_trips(_init_bd):
    build, row = await _envelope_row(_init_bd, _Narrator())

    assert row.narrative_envelope == build.brief_result.narrative_envelope
    assert _pick(row.narrative_envelope, "status", "reference_price") == ("accepted", 2350.0)
    # Values, not references: the row must read the same after the inputs move.
    assert row.narrative_envelope["bound_values"]["price"] == "2350"
    reference, cycle = _reference_and_cycle_clock(row)
    assert reference == cycle, f"accepted envelope reference_at {reference} ET, cycle {cycle} ET"


async def test_rejection_is_recorded_with_its_reason(_init_bd):
    _, row = await _envelope_row(_init_bd, _Narrator("Buyers hold above [[not_a_value]]."))

    assert _pick(row.narrative_envelope, "status", "reason") == (
        "rejected",
        "unknown_placeholder:not_a_value",
    )
    envelope = row.narrative_envelope
    got = (envelope["bound_values"].get("price"), envelope["reference_price"])
    assert got == ("2350", 2350.0), f"rejected envelope bound price, reference price: {got}"
    reference, cycle = _reference_and_cycle_clock(row)
    assert reference == cycle, f"rejected envelope reference_at {reference} ET, cycle {cycle} ET"


async def test_provider_failure_is_recorded(_init_bd):
    provider = _Narrator(error=RuntimeError("narrator down"))
    _, row = await _envelope_row(_init_bd, provider)

    assert provider.prompts, "the narrator was never asked, so nothing failed"
    assert row.narrative_envelope == {
        "version": 1,
        "status": "provider_failure",
        "reason": None,
        "prose": None,
        "regime": None,
        "bound_values": None,
        "reference_price": None,
        "reference_at": None,
        "target": None,
    }


async def test_envelope_carries_its_schema_version(_init_bd):
    _, row = await _envelope_row(_init_bd, _Narrator())

    assert _pick(row.narrative_envelope, "version") == (1,)


@pytest.mark.parametrize(
    "prose,expected",
    [
        ("Buyers hold above 2350.", ("rejected", "numeral", "Buyers hold above 2350.")),
        ("Buyers hold above [[price]].", ("accepted", None, "Buyers hold above [[price]].")),
    ],
)
async def test_envelope_records_no_digit_in_accepted_prose(_init_bd, prose, expected):
    _, row = await _envelope_row(_init_bd, _Narrator(prose))
    envelope = row.narrative_envelope

    assert _pick(envelope, "status", "reason", "prose") == expected
    accepted_prose = envelope["prose"] if envelope["status"] == "accepted" else ""
    assert not any(ch.isnumeric() for ch in accepted_prose)


@pytest.mark.parametrize("other_regime", [False, True])
async def test_envelope_regime_equals_the_directive_regime(_init_bd, other_regime):
    provider = _Narrator(other_regime=other_regime)
    _, row = await _envelope_row(_init_bd, provider)

    assert (provider.replied_regime != row.regime) is other_regime
    assert _pick(row.narrative_envelope, "regime") == (row.regime,)


async def test_a_cycle_with_the_narrative_off_leaves_the_envelope_null(_init_bd):
    provider = _Narrator()
    _, row = await _envelope_row(_init_bd, provider, narrative_enabled=False)

    assert (provider.prompts, row.narrative_envelope) == ([], None)
    sql_nulls = await _sql_null_envelope_count(_init_bd)
    assert sql_nulls == 1, f"narrative_envelope IS NULL matched {sql_nulls} of 1 flag-off row"


async def test_an_unparseable_reply_is_recorded_as_rejected(_init_bd):
    _, row = await _envelope_row(_init_bd, _Narrator(raw="not json"))

    assert _pick(row.narrative_envelope, "status", "reason", "prose") == (
        "rejected",
        "unparseable_reply",
        None,
    )
    envelope = row.narrative_envelope
    got = (envelope["bound_values"].get("price"), envelope["reference_price"])
    assert got == ("2350", 2350.0), f"unparseable envelope bound price, reference price: {got}"
    reference, cycle = _reference_and_cycle_clock(row)
    assert reference == cycle, f"unparseable envelope reference_at {reference} ET, cycle {cycle} ET"


async def test_the_shadow_cycle_row_carries_the_envelope(_init_bd):
    await _narrating(_Narrator()).generate_specialist_shadow_cycle(
        "GCM6", source_killzone="LON1", session="NEW_YORK"
    )

    rows = await _mech_rows(_init_bd)
    assert len(rows) == 1, f"expected one staging_mech_directives row, got {len(rows)}"
    assert _pick(rows[0].narrative_envelope, "status", "reference_price") == ("accepted", 2350.0)
    reference, cycle = _reference_and_cycle_clock(rows[0])
    assert reference == cycle, f"shadow envelope reference_at {reference} ET, cycle {cycle} ET"


async def _fusion_rows_by_id(bd) -> list:
    return sorted(await _fusion_rows(bd), key=lambda row: row.id)


async def test_a_half_hour_run_stores_the_panel_and_its_fusion_and_nothing_else(
    _init_bd, monkeypatch
):
    orch = _half_hour_orch(monkeypatch)

    stored = await _run_half_hour(orch)

    assert stored is True, f"the half-hour run returned {stored!r}"
    findings = await _finding_rows(_init_bd)
    assert sorted(findings) == sorted(SPECIALISTS), f"finding rows: {sorted(findings)}"
    fusion = await _fusion_rows_by_id(_init_bd)
    assert len(fusion) == 1, f"expected one fusion row, got {len(fusion)}"
    assert fusion[0].cycle_mode == "half_hour", f"fusion row cycle_mode: {fusion[0].cycle_mode}"
    assert fusion[0].cycle_complete is False, (
        f"fusion row cycle_complete: {fusion[0].cycle_complete}"
    )
    finding_cycles = {row.cycle_id for row in findings.values()}
    assert finding_cycles == {fusion[0].cycle_id}, (
        f"finding rows carry cycles {finding_cycles}, the fusion row {fusion[0].cycle_id}"
    )
    mech = await _mech_rows(_init_bd)
    assert mech == [], f"a half-hour run stored {len(mech)} mech directive row(s)"
    briefs = await _brief_rows(_init_bd)
    assert briefs == [], f"a half-hour run stored {len(briefs)} brief row(s)"


async def test_a_half_hour_run_leaves_the_installed_snapshot_as_it_was(_init_bd, monkeypatch):
    orch = _half_hour_orch(monkeypatch)
    build = await _run_bias_cycle(orch)
    orch.install_live_specialist_bias(build.snapshot)

    await _run_half_hour(orch)

    assert orch.get_live_specialist_bias() is build.snapshot, (
        "the half-hour run replaced the installed snapshot"
    )
    modes = [row.cycle_mode for row in await _fusion_rows_by_id(_init_bd)]
    assert modes == ["live_bias", "half_hour"], f"fusion row modes: {modes}"
    counts = (len(await _mech_rows(_init_bd)), len(await _brief_rows(_init_bd)))
    assert counts == (1, 1), f"mech rows, brief rows after both runs: {counts}"


async def test_a_half_hour_run_with_no_panel_source_stores_nothing(_init_bd, monkeypatch):
    orch = _half_hour_orch(monkeypatch, mech_dimensions_enabled=False)

    stored = await _run_half_hour(orch)

    assert stored is False, f"a run with no panel source returned {stored!r}"
    counts = (len(await _finding_rows(_init_bd)), len(await _fusion_rows(_init_bd)))
    assert counts == (0, 0), f"finding rows, fusion rows with no panel source: {counts}"


async def test_a_half_hour_run_announces_its_stored_cycle(_init_bd, monkeypatch):
    orch = _half_hour_orch(monkeypatch)
    events = _cycle_events(orch)

    await _run_half_hour(orch)

    assert len(events) == 1, f"expected one cycle event, got {len(events)}"
    assert events[0].cycle_mode == "half_hour", f"event cycle_mode: {events[0].cycle_mode}"
    fusion = await _fusion_rows_by_id(_init_bd)
    assert events[0].cycle_id == fusion[0].cycle_id, (
        f"event cycle {events[0].cycle_id}, fusion row cycle {fusion[0].cycle_id}"
    )
    assert events[0].timestamp.tzinfo is not None, "the cycle event's timestamp is naive"


async def test_the_hourly_cycle_announces_its_stored_cycle(_init_bd, monkeypatch):
    orch = _half_hour_orch(monkeypatch)
    events = _cycle_events(orch)

    build = await _run_bias_cycle(orch)

    assert len(events) == 1, f"expected one cycle event, got {len(events)}"
    assert events[0].cycle_mode == "live_bias", f"event cycle_mode: {events[0].cycle_mode}"
    assert events[0].cycle_id == build.snapshot.cycle_id, (
        f"event cycle {events[0].cycle_id}, snapshot cycle {build.snapshot.cycle_id}"
    )


async def test_a_cycle_whose_fusion_row_is_not_stored_announces_nothing(_init_bd, monkeypatch):
    async def _not_stored(*args, **kwargs) -> int:
        return -1

    monkeypatch.setattr(
        "booksmart.signals.repository.save_staging_fusion_panel", _not_stored
    )
    orch = _half_hour_orch(monkeypatch)
    events = _cycle_events(orch)

    stored = await _run_half_hour(orch)

    assert stored is False, f"a run whose fusion row was not stored returned {stored!r}"
    assert events == [], f"a cycle with no fusion row announced {len(events)} event(s)"


async def test_the_cycle_event_arrives_after_its_fusion_row_is_readable(_init_bd, monkeypatch):
    from booksmart.core.types import SpecialistCycleStored

    orch = _half_hour_orch(monkeypatch)
    rows_seen: list[int] = []

    async def _count_rows(event) -> None:
        rows_seen.append(len(await _fusion_rows(_init_bd)))

    orch.event_bus.subscribe(SpecialistCycleStored, _count_rows)

    await _run_half_hour(orch)

    assert rows_seen == [1], f"fusion rows readable when the event arrived: {rows_seen}"

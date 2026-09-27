"""Commit 2 wiring tests for Plan 4 archetype construction (shadow mode).

Drive ``AIOrchestrator.generate_signal`` end-to-end (house pattern of
``test_emission_wiring.py``) and assert the shadow-construction contract:

- legacy construction is INERT — the emission decision carries SKIPPED_DISABLED
  H5–H11 rows, P3/P4=0, and no nested construction / counterfactual keys;
- shadow does NOT inject the menu into the prompt (``construction_recipes`` never
  reaches the ctx) and the micro prompt is byte-identical to a legacy run;
- shadow nests the assessment + counterfactual in ``emission_decision`` and
  persists it via the attempt ``decision_json``;
- a would-block construction neither blocks nor mutates the emitted signal in
  shadow (it only logs ``construction.divergence``);
- the profile parser rejects invalid cross-modes and the pre-checkpoint enforce
  mode, ``construction_params_for_product`` rejects a product mismatch, and no
  committed profile ships the new key.

Local fakes only (no conftest changes); ``bd_session`` provides the in-memory
booksmart_data store.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

import pytest
from sqlalchemy import select

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.booksmart_data_models import SignalAttemptModel
from booksmart.core.event_bus import EventBus
from booksmart.products.profiles import ProfileError, _parse_features
from booksmart.signals.construction import (
    ConstructionConfigError,
    construction_params_for_product,
)

_CONSTRUCTION_GATE_IDS = ("H5", "H6", "H7", "H8", "H9", "H10", "H11")

_LONG_SIGNAL = (
    "SIGNAL TYPE: LONG\n"
    "CONFIDENCE: MEDIUM\n"
    "Entry Zone: 3372.0 - 3373.0\n"
    "Stop Loss: 3370.0 (below POC)\n"
    "Targets:\n"
    "T1: 3375.0 (tier:A, VP level)\n"
    "T2: 3378.0 (tier:B, wall)\n"
)


def _gc_params():
    return construction_params_for_product(
        "GC", tick=0.10, level_grid_ticks=20, min_t1_ticks=30,
        front_run_ticks=2, strong_front_run_ticks=3, block_min_size=20,
    )


# Mechanical geometry anchors the stop on structure; without a level below the
# 3372.5 entry the LONG would be declined for want of a stop and these wiring
# tests would measure the decline rather than construction.
# 3369.0 rather than the 3372.2 this carried until D548: 5 ticks of risk against
# GC's 30-tick minimum-T1 floor is the floored ladder H4 now rejects, so the
# LONG gated on geometry. The stop lands at 3368.80, which is 37 ticks.
_VP_LEVELS = {"volume_profile": {"value_area_high": 3374.0, "value_area_low": 3369.0}}


class _StubContextEngine:
    def __init__(self, ctx: dict | None = None) -> None:
        base = ctx if ctx is not None else {"killzone": {"name": "LON1", "slot": 1}}
        self._ctx = {**_VP_LEVELS, **base}
        self.last_ctx: dict | None = None

    async def build_context(self, instrument: str) -> dict:
        self.last_ctx = {**self._ctx, "instrument": instrument}
        return self.last_ctx


class _StubPromptBuilder:
    def build_macro_prompt(self, context: dict) -> tuple[str, str]:
        del context
        return "system macro", "user macro"

    def build_signal_prompt(
        self, context: dict, macro_brief: str = "", uoa_context: str = "", bias_status=None
    ) -> tuple[str, str]:
        del context, macro_brief, uoa_context, bias_status
        return "system signal", "user signal"

    def build_brief_prompt(
        self, context: dict, uoa_summary_text: str | None = None, **kwargs
    ) -> tuple[str, str]:
        del context, uoa_summary_text, kwargs
        return "system brief", "user brief"


class _ScriptedProvider:
    """Provider returning queued responses; records every (system, user) prompt."""

    def __init__(self, name: str, *, responses: list[str]) -> None:
        self.name = name
        self.responses = list(responses)
        self.prompts: list[tuple[str, str]] = []

    def is_available(self) -> bool:
        return True

    async def generate(
        self, system_prompt: str, user_prompt: str, *, model: str = "", **kwargs
    ) -> AIResponse:
        del kwargs
        self.prompts.append((system_prompt, user_prompt))
        if not self.responses:
            raise RuntimeError(f"{self.name}: no more scripted responses")
        return AIResponse(
            text=self.responses.pop(0),
            provider=self.name,
            model=model or f"{self.name}-default",
            total_tokens=42,
            latency_ms=5.0,
        )


class _StubPanel:
    def __init__(self, dims: dict[str, int]) -> None:
        self._dims = dims

    def dimensions_for_bias(self, bias: str) -> int:
        return self._dims.get(bias, 0)


def _orchestrator(
    *,
    construction_mode: str,
    construction_params=None,
    emission_mode: str = "shadow",
    ctx: dict | None = None,
    responses: list[str] | None = None,
) -> tuple[AIOrchestrator, _ScriptedProvider, _StubContextEngine]:
    if responses is None:
        responses = ["macro brief", _LONG_SIGNAL]
    provider = _ScriptedProvider("deepseek", responses=responses)
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", provider)
    context_engine = _StubContextEngine(ctx)
    orch = AIOrchestrator(
        provider_manager=providers,
        context_engine=context_engine,
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        macro_provider="deepseek",
        macro_model="deepseek-v4-pro",
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        brief_provider="deepseek",
        brief_model="deepseek-v4-pro",
        signal_veto_enabled=False,
        emission_decision_mode=emission_mode,
        archetype_construction_mode=construction_mode,
        construction_params=construction_params,
    )
    return orch, provider, context_engine


async def _attempt_rows(bd_session) -> list[SignalAttemptModel]:
    async with bd_session.get_bd_session() as db:
        return list((await db.execute(select(SignalAttemptModel))).scalars().all())


# ── legacy inertness / payload equality ──────────────────────────────────────


async def test_legacy_construction_is_inert(bd_session):
    """Construction legacy (emission shadow): the decision carries inert
    SKIPPED_DISABLED H5–H11 rows and P3/P4=0, NO nested construction / counterfactual
    keys, and the emitted trade plan is untouched."""
    orch, _, _ = _orchestrator(
        construction_mode="legacy", ctx={"delta": {"last_price": 3373.0}}
    )
    signal = await orch.generate_signal("GCM6")

    assert signal is not None
    assert signal["signal_type"] == "LONG"
    assert signal["confidence"] == "MEDIUM"  # unmutated LLM tier
    decision = signal["emission_decision"]
    assert all(decision["gates"][g] == "SKIPPED_DISABLED" for g in _CONSTRUCTION_GATE_IDS)
    assert decision["components"]["P3"] == 0.0
    assert decision["components"]["P4"] == 0.0
    assert "construction" not in decision
    assert "counterfactual_net" not in decision


async def test_shadow_prompt_and_ctx_unchanged(bd_session):
    """Shadow never injects the menu: the micro prompt is byte-identical to a
    legacy run and ``construction_recipes`` never reaches the ctx."""
    ctx = {"delta": {"last_price": 3373.0}}
    legacy_orch, legacy_prov, _ = _orchestrator(construction_mode="legacy", ctx=dict(ctx))
    await legacy_orch.generate_signal("GCM6")

    shadow_orch, shadow_prov, shadow_ctx_engine = _orchestrator(
        construction_mode="shadow", construction_params=_gc_params(), ctx=dict(ctx)
    )
    await shadow_orch.generate_signal("GCM6")

    # identical prompt stream (system, user) for macro + micro
    assert shadow_prov.prompts == legacy_prov.prompts
    # the menu was never stashed on the ctx
    assert "construction_recipes" not in shadow_ctx_engine.last_ctx


async def test_the_llm_path_keeps_its_parsed_entry_range(bd_session):
    orch, _, _ = _orchestrator(
        construction_mode="shadow",
        construction_params=_gc_params(),
        ctx={"delta": {"last_price": 3373.0}},
    )
    signal = await orch.generate_signal("GCM6")

    assert signal is not None, "the scripted LLM LONG produced no signal"
    path = signal.get("placement_path") or {}
    zone = (path.get("entry_zone_low"), path.get("entry_zone_high"))
    assert zone == (3372.0, 3373.0), (
        f"LLM LONG with 'Entry Zone: 3372.0 - 3373.0': placement zone was {zone}, "
        f"entry_price {signal['entry_price']}"
    )


# ── shadow nesting / persistence ─────────────────────────────────────────────


async def test_shadow_nests_construction_and_persists(bd_session):
    """Shadow: the assessment + counterfactual ride ``emission_decision`` and the
    attempt row's decision_json round-trips the same breakdown."""
    orch, _, _ = _orchestrator(
        construction_mode="shadow",
        construction_params=_gc_params(),
        ctx={"delta": {"last_price": 3373.0}},
    )
    signal = await orch.generate_signal("GCM6")

    assert signal is not None
    decision = signal["emission_decision"]
    # nested construction telemetry (code-owned recipe identity/provenance)
    assert isinstance(decision["construction"], dict)
    assert "recipe_status" in decision["construction"]
    assert "counterfactual_net" in decision
    assert "counterfactual_tier" in decision
    # the H5–H11 rows carry TRUE statuses (not SKIPPED_DISABLED)
    assert decision["gates"]["H5"] != "SKIPPED_DISABLED"

    rows = await _attempt_rows(bd_session)
    assert len(rows) == 1
    assert rows[0].decision_json is not None
    assert json.loads(rows[0].decision_json) == decision


async def test_shadow_would_block_neither_blocks_nor_mutates(bd_session, caplog):
    """Shadow + a construction that WOULD block (empty catalogue → unsourced
    targets / no recipe): the signal still emits with its unmutated tier, the
    counterfactual records the block, and one construction.divergence WARNING fires."""
    orch, _, _ = _orchestrator(
        construction_mode="shadow",
        construction_params=_gc_params(),
        ctx={"delta": {"last_price": 3373.0}},
    )
    panel = _StubPanel({"LONG": 5, "SHORT": 0})  # lift base net so it emits cleanly
    with caplog.at_level(logging.WARNING):
        signal = await orch.generate_signal("GCM6", fusion_panel=panel)

    assert signal is not None
    assert signal["signal_type"] == "LONG"
    assert signal["confidence"] == "MEDIUM"  # shadow never mutates the tier
    decision = signal["emission_decision"]
    assert decision["emit"] is True                     # behavioral emit unchanged
    assert decision["construction_would_block"] is True  # construction would GATE
    assert "construction.divergence" in caplog.text


# ── config rejections ────────────────────────────────────────────────────────


def test_mode_combination_rejection():
    """Cross-mode matrix (§1.3): construction may not outrank emission_decision."""
    with pytest.raises(ProfileError, match="invalid features configuration"):
        _parse_features(
            {"emission_decision": "legacy", "archetype_construction": "shadow"}
        )


def test_pre_checkpoint_enforce_rejection():
    """Commits 2/3 reject archetype_construction=enforce at startup (§1.3)."""
    with pytest.raises(ProfileError, match="Plan4 enforce unavailable before operator checkpoint"):
        _parse_features(
            {"emission_decision": "enforce", "archetype_construction": "enforce"}
        )


def test_shadow_construction_with_shadow_emission_is_valid():
    """The intended GC soak config parses cleanly."""
    features = _parse_features(
        {"emission_decision": "shadow", "archetype_construction": "shadow"}
    )
    assert features.archetype_construction == "shadow"
    assert features.emission_decision == "shadow"


def test_default_features_leave_construction_legacy():
    features = _parse_features(None)
    assert features.archetype_construction == "legacy"


def test_product_mismatch_rejection():
    """§1.10: a runtime tick/grid that disagrees with LOCKED_PRODUCT_PARAMS raises
    a startup configuration error — never a GC fallback."""
    with pytest.raises(ConstructionConfigError):
        construction_params_for_product(
            "GC", tick=0.25, level_grid_ticks=20, min_t1_ticks=30,
            front_run_ticks=2, strong_front_run_ticks=3, block_min_size=20,
        )
    with pytest.raises(ConstructionConfigError):
        construction_params_for_product(
            "ES", tick=0.25, level_grid_ticks=16, min_t1_ticks=10,
            front_run_ticks=1, strong_front_run_ticks=2, block_min_size=20,  # wrong block
        )


def test_no_committed_profile_ships_construction_enforce():
    """No committed profile YAML ships archetype_construction: enforce. The
    2026-07-19 relaunch ruling commits 'archetype_construction: shadow' in all
    three profiles, so the merge-time invariant narrows to the surviving
    pre-section-3.5 guarantee: enforce is never a committed default (profiles.py
    rejects enforce at parse)."""
    profiles_dir = Path(__file__).resolve().parents[2] / "config" / "profiles"
    yaml_files = list(profiles_dir.glob("*.yaml"))
    assert yaml_files, f"no profile YAMLs found under {profiles_dir}"
    for path in yaml_files:
        text = path.read_text(encoding="utf-8")
        assert "archetype_construction: enforce" not in text, path

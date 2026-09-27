"""Phase 4b / D2 — the mech directive PRODUCES the signal candidate.

Until this phase the micro LLM was the only source of a candidate and the
mechanical layer merely gated it. ``_build_mech_candidate`` inverts that: the
directive already parsed onto ``parsed_brief`` becomes the candidate, and the
micro call is skipped entirely.

The load-bearing test here is ``test_a_candidate_is_produced_with_the_llm_chain
_dead`` — the sprint plan's Phase 4 verify, and the first point at which the
sprint's goal is demonstrably met. It records every call through
``_generate_text_with_fallback`` — the single funnel every LLM call on this path
goes through — and asserts the list is EMPTY while a complete directional
candidate still comes out. That is the same falsifiable shape Phase 7 uses on the
M5 baseline: if an LLM call survived, the run fails loudly instead of quietly
producing a candidate by the old route.

Amended at Phase 6: the veto used to be switched off in this harness to isolate
the producer. It is now left at its production default, because Phase 6 retired
it under the mechanical producer (Decision F) — so the zero-call claim holds with
nothing switched off for it.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone

import pytest

from booksmart.ai.orchestrator import AIOrchestrator, BriefGenerationResult
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.signals import construction
from booksmart.signals.bias_tracker import BiasStatus, parse_brief_directive
from booksmart.signals.construction import locked_construction_params

GC = locked_construction_params("GC")
assert GC is not None

_INV = "PRICE_CLOSE:BELOW@1990"


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:
        return {"instrument": instrument}


class _StubPromptBuilder:
    def build_signal_prompt(self, context, **kwargs):
        del context, kwargs
        return "system", "user"


class _StubProvider:
    name = "deepseek"

    def is_available(self) -> bool:
        return True

    async def generate(self, *a, **k) -> AIResponse:
        return AIResponse(
            text="", provider=self.name, model="m", total_tokens=0, latency_ms=0.0
        )


def _orchestrator(
    *,
    mech_candidate_enabled: bool = True,
    archetype_construction_mode: str = "legacy",
    construction_params=None,
) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _StubProvider())
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        micro_provider="deepseek",
        micro_model="deepseek-v4-pro",
        # The veto is left at its production default (True) DELIBERATELY. Phase 6
        # retired it under the mechanical producer, so the no-LLM claim below is
        # now unconditional rather than an artefact of the harness.
        signal_veto_enabled=True,
        mech_candidate_enabled=mech_candidate_enabled,
        archetype_construction_mode=archetype_construction_mode,
        construction_params=construction_params,
    )


def _llm_call_recorder(o: AIOrchestrator, monkeypatch, *, reply: str = "") -> list[str]:
    """Record every LLM call by ``generation_type``, without raising.

    Raising is the wrong instrument here: ``generate_signal`` catches broadly,
    so a poisoned call is swallowed and returns None — indistinguishable from a
    decline. Counting the calls measures what is actually being asserted.

    ``reply`` is what the stubbed chain answers with. The default empty string
    parses to NO_SIGNAL, which is fine when the assertion is about the Signal
    call alone — but a NO_SIGNAL never reaches the veto, so a test that asserts
    anything ABOUT the veto must hand back a directional reply.

    It returns a ``BriefGenerationResult`` — the real return type — not an
    ``AIResponse``. The difference is not cosmetic: the caller reads ``.content``,
    so the wrong type raises into ``generate_signal``'s broad ``except``, the
    cycle silently returns None, and a call-count assertion still passes over the
    top of a crash. That is what this stub did before Phase 6.
    """
    seen: list[str] = []

    async def _recording(*a, generation_type="?", **k):
        seen.append(generation_type)
        return BriefGenerationResult(content=reply, provider="deepseek", model="m")

    monkeypatch.setattr(o, "_generate_text_with_fallback", _recording)
    return seen


def _brief(*, bias="LONG", conviction="STRONG", regime="CONTINUATION"):
    parsed = parse_brief_directive(
        "<brief_directive>\n"
        f"regime: {regime}\n"
        f"bias: {bias}\n"
        f"conviction: {conviction}\n"
        "primary_p: 0.62\n"
        "dimensions_aligned: 3\n"
        f"invalidation: {_INV}\n"
        "squeeze_watch: NONE\n"
        "</brief_directive>"
    )
    assert parsed is not None and parsed.malformed is False
    return parsed


def _live_position(side: str, *, instrument: str = "GCZ6:COMEX") -> dict:
    """An ACTIVE directional signal with an unhit target — what ``_active_signals``
    holds and what ``_select_active_position`` counts as a LIVE position."""
    return {
        "id": "sig-1",
        "instrument": instrument,
        "signal_type": side,
        "status": "ACTIVE",
        "entry_price": 2000.0,
        "stop_loss": 1995.0,
        "timestamp": "2026-08-04T12:00:00+00:00",
        "targets": [{"label": "T1", "price": 2010.0, "hit": False}],
    }


def _ctx(last_price: float = 2000.0, *, levels: bool = True) -> dict:
    """A signal context shaped like the live one: price NESTED under delta."""
    ctx: dict = {"instrument": "GCZ6:COMEX", "delta": {"last_price": last_price}}
    if levels:
        ctx["volume_profile"] = {
            "value_area_high": last_price + 3 * GC.tick,
            "value_area_low": last_price - 3 * GC.tick,
        }
    return ctx


# ── The sprint's goal check ──────────────────────────────────────────────────


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


def test_a_candidate_is_produced_with_the_llm_chain_dead(_init_bd, monkeypatch):
    """Phase 4 verify: ZERO LLM calls on the path, and a candidate still lands.

    ``_generate_text_with_fallback`` is the single funnel every LLM call on this
    path goes through, so an empty call list is the whole claim. A complete
    directional candidate coming out the other side is the demonstrable form of
    the sprint's goal.

    Unconditional as of Phase 6: nothing is switched off for it. The veto — the
    one other LLM call on this path — is at its production default and retired
    by Decision F under the mechanical producer.
    """
    o = _orchestrator(mech_candidate_enabled=True)
    calls = _llm_call_recorder(o, monkeypatch)

    parsed = _brief(bias="LONG", conviction="STRONG")
    signal = asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
            brief_producer="mech",
        )
    )

    assert calls == []
    assert signal is not None
    assert signal["signal_type"] == "LONG"
    assert signal["confidence"] == "HIGH"
    # A tradeable plan, not just a direction.
    assert signal["entry_price"] == 2000.0
    assert signal["stop_loss"] is not None
    assert signal["targets"]


def test_the_switch_off_leaves_the_micro_as_the_producer(_init_bd, monkeypatch):
    """Inverse of the above — otherwise "no Signal call" could be passing vacuously.

    Handed a MECHANICALLY-produced directive, so the only difference from the
    test above is the switch: provenance alone must not activate the producer
    any more than the flag alone may (see the council #3 pair below).
    """
    o = _orchestrator(mech_candidate_enabled=False)
    calls = _llm_call_recorder(o, monkeypatch)

    parsed = _brief()
    asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
            brief_producer="mech",
        )
    )

    assert calls == ["Signal"]



@pytest.mark.parametrize(
    ("conviction", "tier"),
    [("STRONG", "HIGH"), ("MODERATE", "MEDIUM"), ("WEAK", "LOW")],
)
def test_conviction_maps_to_the_confidence_tier(conviction, tier):
    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(conviction=conviction), _ctx())
    assert signal["signal_type"] == "LONG"
    assert signal["confidence"] == tier


def test_a_weak_candidate_is_a_deliberate_low_not_a_missing_field():
    """``confidence_explicit`` gates LOW broadcast; the directive always states one.

    The LLM parser defaults an ABSENT confidence line to LOW and records
    ``confidence_explicit=False`` so that omission is not silently suppressed.
    A mechanical WEAK is the opposite case — stated, deliberate — and must be
    marked as such or the gate cannot tell the two apart.
    """
    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(conviction="WEAK"), _ctx())
    assert signal["confidence"] == "LOW"
    assert signal["confidence_explicit"] is True


# ── Declines, each with its own gate ─────────────────────────────────────────


def test_a_wait_conviction_is_no_signal():
    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(conviction="WAIT"), _ctx())
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "MECH_WAIT"


def test_a_neutral_bias_is_no_signal():
    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(bias="NEUTRAL", regime="BALANCE"), _ctx())
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "MECH_WAIT"


def test_a_malformed_directive_is_not_reported_as_a_quiet_market():
    """A broken synthesizer must NOT land in the same bucket as "no setup".

    Folding the two together is how a silent production failure reads as an
    honestly quiet market in the attempt stats — the exact misreading that let
    881 idle slots look like a 100% crash rate, in reverse.
    """
    o = _orchestrator()
    malformed = parse_brief_directive("no directive block here at all")
    signal = o._build_mech_candidate(malformed, _ctx())
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "MECH_NO_DIRECTIVE"


def test_a_missing_directive_is_not_reported_as_a_quiet_market():
    o = _orchestrator()
    signal = o._build_mech_candidate(None, _ctx())
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "MECH_NO_DIRECTIVE"


def test_no_placeable_stop_declines_and_clears_the_plan():
    """Same gate and same reasoning as the LLM path — never a NULL-stop signal."""
    o = _orchestrator()
    # No structural levels and no ATR provider ⇒ no stop candidate survives.
    signal = o._build_mech_candidate(_brief(), _ctx(levels=False))
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "NO_MECHANICAL_STOP"
    assert signal["stop_loss"] is None
    assert signal["targets"] == []


def test_the_candidate_matches_the_parser_dict_shape():
    """Downstream (clamp, emission decision, veto, persistence) must not be able
    to tell the two producers apart — same keys, or something silently reads None."""
    o = _orchestrator()
    # Compared DIRECTIONAL-to-directional: the geometry keys are only written on
    # a directional path, so pairing a LONG against a NO_SIGNAL would compare two
    # different shapes and "pass" by measuring the wrong thing.
    mech = o._build_mech_candidate(_brief(), _ctx())
    llm = o._parse_signal_response("SIGNAL TYPE: LONG\nCONFIDENCE: HIGH", _ctx())
    assert mech["signal_type"] == llm["signal_type"] == "LONG"
    assert set(mech) == set(llm)


# ── Phase 6 / Decision F — the veto is retired under the mechanical producer ──


def test_the_veto_does_not_audit_a_mechanical_candidate(_init_bd, monkeypatch):
    """The veto steelmans a NARRATIVE; the mechanical candidate has none.

    Asserted on a DIRECTIONAL signal, because ``sig_type in ("LONG","SHORT")``
    is the veto's other precondition — assert this on a NO_SIGNAL and it passes
    without the retirement existing at all.
    """
    o = _orchestrator(mech_candidate_enabled=True)
    calls = _llm_call_recorder(o, monkeypatch)

    parsed = _brief(bias="LONG", conviction="STRONG")
    signal = asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
            brief_producer="mech",
        )
    )

    assert signal["signal_type"] == "LONG", "not a directional signal — vacuous"
    assert "Veto" not in calls


def test_the_veto_still_audits_an_llm_candidate(_init_bd, monkeypatch):
    """Inverse. Retirement is scoped to the mechanical producer, not global.

    Without this the test above would also pass if the veto were simply broken,
    or if ``signal_veto_enabled`` had quietly stopped being honoured.
    """
    o = _orchestrator(mech_candidate_enabled=False)
    calls = _llm_call_recorder(
        o, monkeypatch, reply="SIGNAL TYPE: LONG\nCONFIDENCE: HIGH"
    )

    parsed = _brief(bias="LONG", conviction="STRONG")
    asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
        )
    )

    assert calls == ["Signal", "Veto"]


def test_the_veto_still_audits_an_llm_directive_under_the_mech_flag(
    _init_bd, monkeypatch
):
    """Council #3, the load-bearing case: the FLAG is not the producer.

    ``mech_candidate_enabled`` says the mechanical producer is switched on. It
    says nothing about who wrote the ``<brief_directive>`` in hand — the brain
    emits the same schema through the same parser, and a repaired directive is
    LLM-authored too. Keyed on the flag alone, this cycle would emit an LLM
    signal stamped ``provider="mech"`` with the veto retired off it.

    So: same flag as the retirement test above, provenance ``"llm"``, and the
    cycle must fall all the way through to the micro AND its veto.
    """
    o = _orchestrator(mech_candidate_enabled=True)
    calls = _llm_call_recorder(
        o, monkeypatch, reply="SIGNAL TYPE: LONG\nCONFIDENCE: HIGH"
    )

    parsed = _brief(bias="LONG", conviction="STRONG")
    asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
            brief_producer="llm",
        )
    )

    assert calls == ["Signal", "Veto"]


def test_an_unstamped_directive_is_treated_as_the_brains(_init_bd, monkeypatch):
    """A caller that supplies no provenance must not be READ as mechanical.

    The default has to fail towards the LLM path, because that is the one that
    keeps its guarantees (the veto, the micro's own confirmation). Defaulting
    the other way would silently re-open council #3 for every call site that is
    added later and forgets the kwarg.
    """
    o = _orchestrator(mech_candidate_enabled=True)
    calls = _llm_call_recorder(o, monkeypatch)

    parsed = _brief(bias="LONG", conviction="STRONG")
    asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
        )
    )

    assert calls == ["Signal"]


def test_the_veto_reserve_is_held_whenever_the_veto_is_switched_on():
    """The reserve is keyed on the SWITCH, not on the per-cycle retirement.

    Revises D17 (council #3). ``_veto_reserve_seconds`` is consumed inside
    ``_generate_text_with_fallback``, which is staked out BEFORE the directive's
    provenance is known — and under ``mech_candidate_enabled`` an LLM-authored
    directive still falls through to the micro and the veto (the test above).
    Releasing the reserve on the flag would starve exactly those cycles. The
    asymmetry is deliberate and cheap: over-reserving costs a mechanical cycle
    nothing, because it makes no LLM call to be shortened.
    """
    llm = _orchestrator(mech_candidate_enabled=False)
    mech = _orchestrator(mech_candidate_enabled=True)
    llm._llm_slot_budget_seconds = mech._llm_slot_budget_seconds = 480.0

    assert llm._veto_reserve_seconds() == mech._veto_reserve_seconds() > 0.0

    # ...and it is still the veto switch that releases it — pin that the equality
    # above is not passing because the reserve ignores everything.
    off = _orchestrator(mech_candidate_enabled=True)
    off._signal_veto_enabled = False
    off._llm_slot_budget_seconds = 480.0
    assert off._veto_reserve_seconds() == 0.0


# ── Council #5 — the premise is re-checked against the live context ───────────


def test_an_invalidated_bias_declines_rather_than_emitting_the_stale_side():
    """The directive is FROZEN at cycle start; ``bias_status`` is live.

    On the micro path GATE 1 read ``<bias_status>`` and the LLM was expected to
    stand down; the mechanical producer reads the directive alone, so an
    invalidation that fired mid-cycle would emit in the dead direction. The
    emission layer's own E3 branch cannot save it — that branch compares the
    signal against the bias and is unreachable when the two are the same object
    by construction.
    """
    o = _orchestrator()
    signal = o._build_mech_candidate(
        _brief(bias="LONG", conviction="STRONG"),
        _ctx(),
        BiasStatus("FLIPPED", "SHORT", _INV),
    )
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "MECH_BIAS_INVALID"


def test_a_holding_bias_is_not_treated_as_an_invalidation():
    """Inverse — otherwise the gate above could be declining everything."""
    o = _orchestrator()
    signal = o._build_mech_candidate(
        _brief(bias="LONG", conviction="STRONG"),
        _ctx(),
        BiasStatus("HOLDS", None, None),
    )
    assert signal["signal_type"] == "LONG"


def test_the_live_cycle_passes_the_bias_status_it_already_computed(
    _init_bd, monkeypatch
):
    """F12: the gate is wired, not merely present.

    ``bias_status`` defaults to None (= HOLDS) so a direct unit construction
    still works — which means the two tests above would pass unchanged if the
    production call site never supplied it. This one runs the whole cycle with a
    tracker that says INVALIDATED and pins that the candidate declined.
    """
    o = _orchestrator(mech_candidate_enabled=True)
    calls = _llm_call_recorder(o, monkeypatch)
    # Patched on the TRACKER, not on ``_active_bias_tracker`` — the selector is
    # part of the wiring under test.
    monkeypatch.setattr(
        o._bias_tracker,
        "evaluate",
        lambda *a, **k: BiasStatus("INVALIDATED_AMBIGUOUS", None, _INV),
    )

    parsed = _brief(bias="LONG", conviction="STRONG")
    signal = asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
            brief_producer="mech",
        )
    )

    assert calls == [], "the mechanical producer still ran, so the gate is the one under test"
    assert signal is None or signal.get("signal_type") == "NO_SIGNAL"


# ── Council #2 — one directive produces one trade, not one per slot ──────────


def test_a_live_same_side_position_declines_the_next_slot():
    """Nothing between the directive and the emit is per-trade.

    The directive is regenerated on the killzone cadence and re-read every slot,
    so a HOLDS LONG re-produces the same LONG until the bias flips — the micro's
    ``<active_position>`` block was the only thing that saw the open trade, and
    it is consumed by a prompt that no longer runs.
    """
    o = _orchestrator()
    o._active_signals["s1"] = _live_position("LONG")
    signal = o._build_mech_candidate(
        _brief(bias="LONG"), _ctx(), None, instrument="GCZ6:COMEX"
    )
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "MECH_POSITION_OPEN"


def test_an_opposite_position_does_not_block_the_reversal():
    """Declining here would strand the live position with no counter-signal.

    Emitted, but the orchestrator logs that it carries no reversal labelling —
    the P5 reversal path lives in the micro prompt and the mechanical producer
    has no replacement for it.
    """
    o = _orchestrator()
    o._active_signals["s1"] = _live_position("SHORT")
    signal = o._build_mech_candidate(
        _brief(bias="LONG"), _ctx(), None, instrument="GCZ6:COMEX"
    )
    assert signal["signal_type"] == "LONG"


def test_a_closed_position_does_not_block_the_next_trade():
    """A fully-hit ladder is a completed trade, not a live one.

    Same exclusion ``_select_active_position`` already applies for reversal
    surfacing — reading it any other way would freeze the product after its
    first winning trade of the session.
    """
    o = _orchestrator()
    closed = _live_position("LONG")
    for t in closed["targets"]:
        t["hit"] = True
    o._active_signals["s1"] = closed
    signal = o._build_mech_candidate(
        _brief(bias="LONG"), _ctx(), None, instrument="GCZ6:COMEX"
    )
    assert signal["signal_type"] == "LONG"


def test_the_live_cycle_passes_the_instrument_to_the_position_gate(
    _init_bd, monkeypatch
):
    """F12 again: ``instrument`` defaults to "" and "" selects nothing.

    A decline that depends on an argument nobody supplies is not a gate, so the
    three tests above are only worth their assertions if the production call
    site threads the instrument through. This runs the cycle to prove it does.
    """
    o = _orchestrator(mech_candidate_enabled=True)
    calls = _llm_call_recorder(o, monkeypatch)
    o._active_signals["s1"] = _live_position("LONG")

    parsed = _brief(bias="LONG", conviction="STRONG")
    signal = asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
            brief_producer="mech",
        )
    )

    assert calls == []
    assert signal is None or signal.get("signal_type") == "NO_SIGNAL"


# ── Council #20 — a broken conviction is a broken synthesizer ────────────────


def test_an_out_of_vocabulary_conviction_is_not_reported_as_a_quiet_market():
    """``parse_brief_directive`` WARNS on an unknown conviction and passes it on.

    So it arrives here as an unmapped token. Folding it into MECH_WAIT would
    report a broken synthesizer as "no setup" — the same misreading the
    malformed-directive gate exists to prevent, one field further in.
    """
    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(conviction="VERY_STRONG"), _ctx())
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "MECH_NO_DIRECTIVE"


# ── F14 — the mechanical candidate against construction ENFORCE ──────────────


def _enforce_menu() -> "construction.ConstructionMenu":
    """A menu that OFFERS a recipe matching the candidate below.

    Deliberately not an empty menu: if the menu were unavailable the assessment
    would fail for that reason and the test would pass while measuring nothing.
    Here the only thing wrong with the candidate is that it never declared.
    """
    from datetime import datetime, timedelta, timezone

    now = datetime(2026, 7, 17, 12, 0, 0, tzinfo=timezone.utc)
    ctx = {
        "delta": {"last_price": 2000.0},
        "level_reaction": {"last_confirmation": None, "tracked": [
            {"last_scenario": "S1_CONFIRMED", "price": 1999.0, "role": "support",
             "tier": "A", "confidence": 0.8,
             "last_scenario_ts": (now - timedelta(seconds=60)).isoformat(),
             "source_tags": None, "zone_width_ticks": 5,
             "last_scenario_evidence": {}},
        ]},
        "heatmap_targets_ranked": [
            {"price_zone": 2005.0, "placement_price": 2004.8, "above_price": True,
             "role": "resistance", "tier": "A", "confluence": False,
             "qualifies_t1": True, "sources": ["resting"]},
        ],
        "volume_profile": {"poc": 2010.0, "high_volume_nodes": [],
                           "low_volume_nodes": []},
    }
    return construction.build_construction_menu(ctx, now, GC)


def test_a_mechanical_candidate_can_never_declare_a_construction_recipe():
    """F14 — the collision that is waiting at the construction checkpoint.

    Under ``archetype_construction: enforce`` the orchestrator passes
    ``require_declaration=True``, and ``_select_recipe`` then demands a literal
    ``Construction Recipe: <ID> @ <price>`` line in the signal's
    ``raw_response``. The LLM emitted that line because the prompt told it to.
    The mechanical producer's ``raw_response`` is the synthesizer's directive —
    it has no recipe vocabulary at all and cannot acquire one without the entry
    placement layer this sprint never built (council F6).

    ``emission.py`` interleaves H5 into ``_ENFORCE_GATE_ORDER``, so this status
    becomes the primary reason and blocks the emission — every time, for every
    candidate. Not a tuning problem: a 100% block.

    LATENT, NOT LIVE: all three profiles ship ``shadow`` and
    ``products/profiles.py`` startup-rejects ``enforce`` outright until the
    operator checkpoint (pinned by ``test_pre_checkpoint_enforce_rejection``).
    Whoever lifts that guard has to satisfy this test first.
    """
    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(), _ctx())
    assert signal["signal_type"] == "LONG", "the premise: a directional candidate"

    menu = _enforce_menu()
    assert menu.status == "MENU_OK" and menu.offered, "the menu must offer something"

    a = construction.assess_construction(
        signal, menu, 2000.0, GC, require_declaration=True
    )
    assert a.recipe_status == "H5_DECLARATION_MISMATCH"
    assert a.declaration is None


def test_the_same_candidate_passes_construction_under_shadow():
    """The control, and the reason this is a launch trap and not a live defect.

    The identical candidate against the identical menu PASSES H5 when the
    declaration is not required — it even selects the right recipe. Nothing is
    wrong with its geometry. Without this the test above would pass just as
    happily for a candidate that was simply broken.
    """
    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(), _ctx())

    a = construction.assess_construction(
        signal, _enforce_menu(), 2000.0, GC, require_declaration=False
    )
    assert a.recipe_status == "PASS"
    assert a.selected_recipe_id == "S1_DEFENDED_REVERSAL"


def test_a_declared_recipe_is_what_would_unblock_enforce():
    """Names the fix, so the pin above is not just a wall.

    The mechanical producer has to learn to write the line — which means
    choosing a recipe and an anchor, i.e. the entry placement layer the sprint
    left to the micro and then removed (council F6). Prepending the line by hand
    proves the rest of the assessment is already satisfied and that the recipe
    choice is the whole of the missing work.
    """
    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(), _ctx())
    menu = _enforce_menu()
    offered = menu.offered[0]
    declared = dict(
        signal,
        raw_response=(
            f"Construction Recipe: {offered.recipe_id} @ {offered.anchor_price}\n"
            f"{signal['raw_response']}"
        ),
    )

    a = construction.assess_construction(
        declared, menu, 2000.0, GC, require_declaration=True
    )
    assert a.recipe_status == "PASS"
    assert a.declaration == {
        "recipe_id": "S1_DEFENDED_REVERSAL", "anchor": 1999.0
    }


# ── F15 — the §1.11 placement observer under the mechanical producer ─────────


def test_the_prose_entry_parse_finds_no_zone_in_a_mechanical_directive():
    """The directive block carries no ENTRY ZONE line, so the prose parse returns
    None on a mechanical candidate. ``_init_placement_path`` then falls back to the
    structured entry price, which the two tests below pin.
    """
    from booksmart.ai.orchestrator import _reparse_entry_zone_bounds

    o = _orchestrator()
    signal = o._build_mech_candidate(_brief(), _ctx())

    assert _reparse_entry_zone_bounds(signal["raw_response"]) is None
    assert "Entry" not in signal["raw_response"]

    # The control: the micro's text parses, so this is about the producer's
    # output format and not about the parser being broken.
    micro_text = "SIGNAL TYPE: LONG\nENTRY ZONE: 1999.5 - 2000.5\nCONFIDENCE: HIGH"
    assert _reparse_entry_zone_bounds(micro_text) == (1999.5, 2000.5)


def test_a_mechanical_candidate_arms_the_placement_observer_on_its_entry_price(_init_bd):
    o = _orchestrator(archetype_construction_mode="shadow", construction_params=GC)
    parsed = _brief(bias="LONG", conviction="STRONG")
    signal = asyncio.run(
        o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
            brief_producer="mech",
        )
    )

    assert signal is not None, "a STRONG LONG directive produced no mech candidate"
    path = signal.get("placement_path")
    assert path is not None, (
        f"mech LONG at entry {signal['entry_price']}: no placement_path attached"
    )
    entry = signal["entry_price"]
    zone = (path["state"], path["entry_zone_low"], path["entry_zone_high"])
    assert zone == ("PENDING_ENTRY", entry, entry), (
        f"mech LONG at entry {entry}: (state, zone low, zone high) was {zone}"
    )
    risk = abs(entry - signal["stop_loss"])
    assert path["planned_risk_points"] == pytest.approx(risk), (
        f"entry {entry}, stop {signal['stop_loss']}: planned risk was "
        f"{path['planned_risk_points']}, not {risk}"
    )
    planned = [c["planned_price"] for c in path["target_crosses"]]
    targets = [t["price"] for t in signal["targets"]]
    assert planned == targets, f"path targets {planned}, signal targets {targets}"


def test_the_point_zone_is_the_signals_entry_price_not_the_emission_print():
    o = _orchestrator(archetype_construction_mode="shadow", construction_params=GC)
    signal = {
        "signal_type": "LONG",
        "entry_price": 2000.0,
        "stop_loss": 1997.0,
        "targets": [{"price": 2003.0, "label": "T1"}],
        "raw_response": "<brief_directive>\nbias: LONG\n</brief_directive>",
    }
    o._init_placement_path(
        signal,
        signal["raw_response"],
        datetime(2026, 9, 7, 12, 0, tzinfo=timezone.utc),
        emission_price=1999.0,
    )

    path = signal.get("placement_path")
    assert path is not None, "directive with no ENTRY ZONE line, entry 2000.0: no path attached"
    got = (path["entry_zone_low"], path["entry_zone_high"], path["emission_price"])
    assert got == (2000.0, 2000.0, 1999.0), (
        f"entry 2000.0, emitted at 1999.0: (zone low, zone high, emission) was {got}"
    )


@pytest.mark.medium
def test_a_withheld_first_loop_signal_still_blocks_the_next_slot(_init_bd):
    """D517's constraint: the rule withholds delivery and nothing else.

    MECH_POSITION_OPEN keys on the tracked signal, so a signal that is recorded
    but not sent must still decline the next slot. If it did not, the rule would
    quietly re-open a position the desk believes is closed.
    """
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace

    from booksmart.core.booksmart_data import get_bd_session
    from booksmart.core.booksmart_data_models import StagingMechDirectiveModel
    from booksmart.main import _persist_and_deliver_live_signal

    flip = datetime.now(timezone.utc) - timedelta(seconds=300)

    class _Recorder:
        def __init__(self):
            self.sent = []

        async def broadcast_signal(self, sig):
            self.sent.append(sig)

    recorder = _Recorder()
    o = _orchestrator()

    async def _run():
        async with get_bd_session() as db:
            for offset, bias in ((-1800, "SHORT"), (0, "LONG")):
                db.add(
                    StagingMechDirectiveModel(
                        created_at=flip + timedelta(seconds=offset),
                        generated_at=flip + timedelta(seconds=offset),
                        instrument="GCZ6:COMEX",
                        brief_mode="mech",
                        bias=bias,
                    )
                )
            await db.flush()
        parsed = _brief(bias="LONG", conviction="STRONG")
        signal = await o.generate_signal(
            "GCZ6:COMEX",
            macro_brief_override=(parsed.raw, parsed),
            ctx_override=_ctx(),
            brief_producer="mech",
        )
        assert signal is not None, "the producer made no signal, so there is no seam to test"
        return await _persist_and_deliver_live_signal(
            signal,
            bot=recorder,
            ai_config=SimpleNamespace(
                broadcast_low_signals=True, suppress_first_loop_delivery=True
            ),
            snapshot=SimpleNamespace(
                cycle_id="cyc-1",
                panel_id="pan-1",
                source_killzone="NY",
                generated_at=flip,
            ),
            slot_at=flip,
        )

    outcome = asyncio.run(_run())

    assert outcome == "withheld_first_loop"
    assert recorder.sent == []

    candidate = o._build_mech_candidate(
        _brief(bias="LONG"), _ctx(), None, instrument="GCZ6:COMEX"
    )
    assert candidate["failed_gate"] == "MECH_POSITION_OPEN", (
        "a withheld signal stopped blocking the next slot, so the rule broke "
        "the D517 constraint it was built under"
    )


def test_the_orchestrators_accessor_is_what_withholds_a_lifecycle_ping():
    """The composition step 6d performs, run for real rather than described.

    Every other lifecycle arm hands _signal_update_broadcast_suppressed a dict
    it built itself, so get_tracked_signal is never executed and a mutant that
    guts it survives the whole suite.
    """
    from types import SimpleNamespace

    from booksmart.main import _signal_update_broadcast_suppressed

    o = _orchestrator()
    o._active_signals["sig-withheld"] = {
        "id": "sig-withheld",
        "reemission_suppressed": True,
    }
    event = SimpleNamespace(
        signal_id="sig-withheld", update_type="TARGET_HIT", confidence="HIGH"
    )

    assert _signal_update_broadcast_suppressed(
        event,
        False,
        tracked_signal=o.get_tracked_signal(event.signal_id),
    ) is True, (
        "the accessor did not hand the tracked dict to the gate, so a signal "
        "the trader never received would still get a target-hit ping"
    )

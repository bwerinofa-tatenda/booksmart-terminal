"""Mechanical geometry on the orchestrator (Phase 3 / D3).

``_apply_mechanical_geometry`` is the SOLE writer of ``stop_loss`` and
``targets``. These tests run the production path — a real ``AIOrchestrator``,
the real ``_parse_signal_response`` — and pin:

* a directional signal never leaves the parser with a NULL stop: either a
  mechanical plan is written, or the signal is downgraded to ``NO_SIGNAL``;
* the LLM's ``Stop Loss:`` / ``T<n>:`` prose is ignored — the regex is retired;
* the entry fallback reads the NESTED live price
  (``ctx["delta"]["last_price"]``), never the top-level ``price`` /
  ``last_price`` / ``current_price`` keys, which are assigned nowhere. That is
  the defect 9d2d62d fixed in the deleted placeholder; the lesson outlives it.
"""

from __future__ import annotations

from dataclasses import replace

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus
from booksmart.signals.construction import ConstructionParams, locked_construction_params
from booksmart.signals.geometry import STOP_SOURCE_ATR, STOP_SOURCE_STRUCTURE

GC = locked_construction_params("GC")
assert GC is not None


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

    async def generate(self, *a, **k) -> AIResponse:  # pragma: no cover — unused
        return AIResponse(text="", provider=self.name, model="m", total_tokens=0, latency_ms=0.0)


class _FixedATR:
    def __init__(self, points: float | None) -> None:
        self._points = points

    def atr_points(self) -> float | None:
        return self._points


def _orchestrator(
    atr: float | None = None, params: ConstructionParams | None = None
) -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _StubProvider())
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
        atr_provider=_FixedATR(atr) if atr is not None else None,
        construction_params=params,
    )


def _ctx(last_price: float = 2000.0, *, levels: bool = True) -> dict:
    """A signal context shaped like the live one: price NESTED under delta."""
    ctx: dict = {"instrument": "GCZ6:COMEX", "delta": {"last_price": last_price}}
    if levels:
        # Value edges 3 ticks either side of the live price: inside GC's 5-tick
        # LOW cap once the 2-tick stop buffer is added.
        ctx["volume_profile"] = {
            "value_area_high": last_price + 3 * GC.tick,
            "value_area_low": last_price - 3 * GC.tick,
        }
    return ctx


def _signal(signal_type: str = "LONG", confidence: str = "MEDIUM", entry=None) -> dict:
    return {
        "signal_type": signal_type,
        "confidence": confidence,
        "entry_price": entry,
        "stop_loss": None,
        "targets": [],
    }


# The entry fallback (the 9d2d62d lesson, carried forward)


def test_entry_falls_back_to_the_nested_live_price():
    signal = _signal()
    assert _orchestrator()._apply_mechanical_geometry(signal, _ctx(2500.0)) is True
    # 2500 is not a tick, a cap, a buffer, a multiple or any other module
    # constant — it can only have come from ctx["delta"]["last_price"].
    assert signal["entry_price"] == 2500.0
    assert signal["stop_loss"] is not None


def test_the_old_top_level_keys_are_not_a_price_source():
    """Pins the defect: restoring the top-level scan must fail this test."""
    signal = _signal()
    ctx = {
        "instrument": "GCZ6:COMEX",
        "price": 9999.0,
        "last_price": 9999.0,
        "current_price": 9999.0,
        "volume_profile": {"value_area_high": 9999.3, "value_area_low": 9998.7},
    }
    assert _orchestrator()._apply_mechanical_geometry(signal, ctx) is False
    assert signal["entry_price"] is None
    assert signal["stop_loss"] is None
    assert signal["targets"] == []


def test_a_parsed_entry_is_never_overwritten_by_the_fallback():
    signal = _signal(entry=2010.0)
    ctx = _ctx(2000.0)
    ctx["volume_profile"] = {"value_area_low": 2009.7, "value_area_high": 2010.3}
    assert _orchestrator()._apply_mechanical_geometry(signal, ctx) is True
    assert signal["entry_price"] == 2010.0


def test_no_price_anywhere_declines_the_signal():
    signal = _signal()
    assert (
        _orchestrator()._apply_mechanical_geometry(signal, {"instrument": "GCZ6:COMEX"})
        is False
    )
    assert signal["stop_loss"] is None
    assert signal["targets"] == []


# Sole-writer behaviour through the production parser


_LONG_BODY = (
    "SIGNAL TYPE: LONG\n"
    "CONFIDENCE: MEDIUM\n"
    "Entry Zone: 2000.00\n"
    "Stop Loss: 1900.00 (a hundred points of prose risk)\n"
    "Targets:\n"
    "  T1: 9999.00 (tier:A, invented)\n"
)

_SHORT_BODY = _LONG_BODY.replace("SIGNAL TYPE: LONG", "SIGNAL TYPE: SHORT")


def test_the_llm_stop_and_targets_are_ignored():
    """The prose asks for a 100-point stop and a 9999 target; neither survives."""
    orch = _orchestrator()
    ctx = _ctx(2000.0, levels=False)
    # 40 ticks out, so the structural stop clears GC's 30-tick minimum size (D603).
    ctx["volume_profile"] = {"value_area_low": 2000.0 - 40 * GC.tick}
    signal = orch._parse_signal_response(_LONG_BODY, ctx)

    assert signal["signal_type"] == "LONG"
    assert signal["entry_price"] == 2000.0
    assert signal["stop_loss"] != 1900.00
    assert signal["stop_loss"] == round(2000.0 - 4.0 - GC.stop_buffer_ticks * GC.tick, 2)
    assert [t["price"] for t in signal["targets"]] != [9999.00]
    assert signal["stop_source"] == STOP_SOURCE_STRUCTURE


def test_a_directional_signal_never_leaves_the_parser_with_a_null_stop():
    """Two runs of the SAME body over contexts that differ only in structure.

    With levels the signal stays directional and carries a stop; without them
    there is nothing to place risk against, so the signal is declined outright
    rather than emitted with ``stop_loss=None``.
    """
    orch = _orchestrator()

    with_levels = orch._parse_signal_response(_LONG_BODY, _ctx(2000.0))
    assert with_levels["signal_type"] == "LONG"
    assert with_levels["stop_loss"] is not None
    assert len(with_levels["targets"]) == 3

    without = orch._parse_signal_response(_LONG_BODY, _ctx(2000.0, levels=False))
    assert without["signal_type"] == "NO_SIGNAL"
    assert without["stop_loss"] is None
    assert without["targets"] == []
    assert without["failed_gate"] == "NO_MECHANICAL_STOP"


def test_an_over_cap_low_signal_still_emits_and_carries_the_breach_flag():
    """The identical body at MEDIUM and at LOW emits the SAME geometry.

    The only level is 20 ticks away — legitimate risk for MEDIUM, four times
    GC's LOW cap. Declining LOW here would silence ~96% of live LOW signals
    (measured 2026-08-04: 2 of 54 historical LOW signals sit inside their cap),
    so the breach is recorded on the payload instead. ``stop_cap_exceeded`` is
    the ONLY field that differs between the two tiers, which is what makes it a
    usable after-the-fact discriminator rather than a restatement of distance.
    """
    orch = _orchestrator()
    ctx = _ctx(2000.0, levels=False)
    ctx["volume_profile"] = {"value_area_low": 2000.0 - 20 * GC.tick}

    medium = orch._parse_signal_response(_LONG_BODY, ctx)
    assert medium["signal_type"] == "LONG"
    assert medium["risk_ticks"] > GC.low_risk_cap_ticks
    assert medium["stop_cap_exceeded"] is False
    assert medium["stop_cap_ticks"] is None

    low = orch._parse_signal_response(
        _LONG_BODY.replace("CONFIDENCE: MEDIUM", "CONFIDENCE: LOW"), ctx
    )
    assert low["signal_type"] == "LONG"
    assert low["failed_gate"] != "NO_MECHANICAL_STOP"
    assert low["stop_cap_exceeded"] is True
    assert low["stop_cap_ticks"] == GC.low_risk_cap_ticks
    # Same stop, same targets — the tier changed the flag, not the geometry.
    assert low["stop_loss"] == medium["stop_loss"]
    assert [t["price"] for t in low["targets"]] == [
        t["price"] for t in medium["targets"]
    ]


def test_a_cap_compliant_low_signal_is_not_flagged():
    """The inverse of the above: a stop inside the cap leaves the flag clear.

    Without this, ``stop_cap_exceeded is True`` above would also pass if the
    field were hardcoded to the tier rather than to the measured breach. The
    cap is lifted by ``min_t1_ticks`` so it stays servable once the stop floor
    reaches that size, which sits above GC's locked LOW cap (D603).
    """
    cap = GC.min_t1_ticks + GC.low_risk_cap_ticks
    orch = _orchestrator(params=replace(GC, low_risk_cap_ticks=cap))
    low = orch._parse_signal_response(
        _LONG_BODY.replace("CONFIDENCE: MEDIUM", "CONFIDENCE: LOW"), _ctx(2000.0)
    )
    assert low["signal_type"] == "LONG"
    assert low["stop_cap_ticks"] == cap
    assert low["risk_ticks"] <= cap
    assert low["stop_cap_exceeded"] is False


def test_the_atr_provider_is_the_fallback_when_no_structure_exists():
    """No levels at all, but a live ATR: a MEDIUM signal still gets risk."""
    orch = _orchestrator(atr=2.0)
    signal = orch._parse_signal_response(_LONG_BODY, _ctx(2000.0, levels=False))

    assert signal["signal_type"] == "LONG"
    assert signal["stop_source"] == STOP_SOURCE_ATR
    assert signal["atr_points"] == 2.0
    assert signal["atr_reason"] is None
    # 1.5 x 2.0 = 3.0 points of risk.
    assert signal["stop_loss"] == 1997.0


def test_the_stop_anchors_on_the_raw_level_not_its_front_run_placement():
    """A Tier-A bid wall below entry: zone 1995.00, front-run placement 1995.20.

    The placement is pulled TOWARD entry so a take-profit stalls in front of the
    wall — the wrong side for a stop, which has to sit beyond it. Anchoring on
    the placement would give 1995.00; the raw zone gives 1994.80. The two differ
    by exactly the front-run offset, so this fails the moment the catalogue's
    ``price`` is read in place of its ``raw_price``. Both clear GC's 30-tick
    minimum size, so structure is what places the stop (D603).
    """
    orch = _orchestrator()
    ctx = _ctx(2000.0, levels=False)
    ctx["heatmap_targets_ranked"] = [
        {
            "tier": "A",
            "price_zone": 1995.00,
            "placement_price": 1995.20,
            "above_price": False,
        }
    ]
    signal = orch._parse_signal_response(_LONG_BODY, ctx)

    assert signal["signal_type"] == "LONG"
    assert signal["stop_source"] == STOP_SOURCE_STRUCTURE
    assert signal["stop_loss"] == round(1995.00 - GC.stop_buffer_ticks * GC.tick, 2)
    assert signal["stop_loss"] != round(1995.20 - GC.stop_buffer_ticks * GC.tick, 2)


def test_the_volatility_floor_is_recorded_on_the_payload():
    """``stop_floor_ticks`` is what makes a widened stop auditable after the fact.

    GC's value edges sit 3 ticks out, so structure would place the stop 5 ticks
    from entry once the 2-tick buffer is added. An 8.0-point ATR floors that at
    ``0.5 * 8.0 / 0.10`` = 40 ticks, above GC's 30-tick minimum size, so the
    structural candidate is refused and the ATR stop takes it. Without the
    recorded floor, a reader of the payload cannot tell that outcome from "no
    structure existed".
    """
    orch = _orchestrator(atr=8.0)
    signal = orch._parse_signal_response(_LONG_BODY, _ctx(2000.0))

    assert signal["stop_floor_ticks"] == 40.0
    assert signal["stop_source"] == STOP_SOURCE_ATR
    assert signal["stop_loss"] == 1988.0


def test_an_absent_atr_records_a_null_floor_and_still_emits():
    """The fail-open case, and the only one where a sub-noise stop can ship.

    ``None`` here is not "the floor bound on nothing" — it is "there was no
    floor", which is the state F6 exists to count. Measured 2026-08-20: 16 of 27
    live signals carried no ATR at all.
    """
    orch = _orchestrator()
    signal = orch._parse_signal_response(_LONG_BODY, _ctx(2000.0))

    assert signal["stop_floor_ticks"] is None
    assert signal["atr_points"] is None
    assert signal["atr_reason"] == "NO_PROVIDER"
    assert signal["stop_source"] == STOP_SOURCE_STRUCTURE
    assert signal["stop_loss"] == round(2000.0 - 5 * GC.tick, 2)


def test_targets_carry_the_mechanical_source_label():
    orch = _orchestrator()
    signal = orch._parse_signal_response(_LONG_BODY, _ctx(2000.0))
    assert [t["label"] for t in signal["targets"]] == ["T1", "T2", "T3"]
    assert all(t["source"].startswith("mechanical ") for t in signal["targets"])
    assert all(t["hit"] is False for t in signal["targets"])


def test_a_floored_target_records_the_multiple_it_actually_achieved():
    """GC's value edges give 5 ticks of risk against a 30-tick T1 floor.

    So the ladder comes back sitting on the floor: ``source`` still says 1R
    while T1 is 6R from entry. D548 (a) is that the payload has to say which,
    because the two numbers are the difference between a plan and a lottery.
    """
    orch = _orchestrator()
    signal = orch._parse_signal_response(_LONG_BODY, _ctx(2000.0))

    assert signal["entry_price"] - signal["stop_loss"] == 0.5
    assert [t["source"] for t in signal["targets"]] == [
        "mechanical 1R",
        "mechanical 2R",
        "mechanical 3R",
    ]
    assert [t["achieved_r"] for t in signal["targets"]] == [6.0, 7.0, 8.0]


def test_a_clean_ladder_records_the_multiple_its_label_claims():
    """The control, and the reason the arm above is not satisfied by a constant.

    A 2.0-point ATR gives 3.0 points of risk, which is exactly GC's 30-tick
    floor, so nothing is lifted and the achieved multiples equal the labels.
    """
    orch = _orchestrator(atr=2.0)
    signal = orch._parse_signal_response(_LONG_BODY, _ctx(2000.0))

    assert signal["stop_loss"] == 1997.0
    assert [t["achieved_r"] for t in signal["targets"]] == [1.0, 2.0, 3.0]


def test_a_short_ladder_records_a_positive_achieved_multiple():
    """The mirror of the arm above, and the only thing pinning the ``abs()``.

    A SHORT ladder sits BELOW entry, so the unsigned distance is what makes an
    achieved multiple comparable with the ``mechanical NR`` label beside it.
    Dropping the ``abs()`` returns -1.0, which reads as a target behind the
    entry. Found by the close review as F5: the mutant survived the whole
    suite, because every existing arm here is LONG.
    """
    orch = _orchestrator(atr=2.0)
    signal = orch._parse_signal_response(_SHORT_BODY, _ctx(2000.0))

    assert signal["signal_type"] == "SHORT"
    assert signal["stop_loss"] - signal["entry_price"] == 3.0
    assert [t["price"] for t in signal["targets"]] == [1997.0, 1994.0, 1991.0]
    assert [t["achieved_r"] for t in signal["targets"]] == [1.0, 2.0, 3.0]


def test_a_no_signal_body_is_untouched_by_geometry():
    orch = _orchestrator()
    signal = orch._parse_signal_response(
        "SIGNAL TYPE: NO SIGNAL\nNO SIGNAL: GATE_6 — no source.\n", _ctx(2000.0)
    )
    assert signal["signal_type"] == "NO_SIGNAL"
    assert signal["failed_gate"] == "GATE_6"
    assert signal["stop_loss"] is None

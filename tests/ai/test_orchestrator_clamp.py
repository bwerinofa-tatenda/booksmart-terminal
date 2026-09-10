"""Direct unit tests for ``AIOrchestrator._clamp_targets_to_blocks`` (Phase B).

Front-run placement: a target sitting at/beyond a Tier-A/B block (inside its
bin) is pulled to the block's pre-computed ``placement_price``, never moved away
from entry, idempotently. Rows are hand-built to the
``heatmap_targets_ranked`` schema (tier / placement_price / price_zone /
zone_width_ticks / above_price).
"""

from __future__ import annotations

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.core.event_bus import EventBus


class _StubContextEngine:
    async def build_context(self, instrument: str) -> dict:  # pragma: no cover — unused
        return {"instrument": instrument}


class _StubPromptBuilder:
    def build_signal_prompt(self, *a, **k):  # pragma: no cover — unused
        return "system", "user"


class _StubProvider:
    name = "deepseek"

    def is_available(self) -> bool:
        return True

    async def generate(self, *a, **k) -> AIResponse:  # pragma: no cover — unused
        return AIResponse(text="", provider=self.name, model="m", total_tokens=0, latency_ms=0.0)


def _orch() -> AIOrchestrator:
    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _StubProvider())
    return AIOrchestrator(
        provider_manager=providers,
        context_engine=_StubContextEngine(),
        prompt_builder=_StubPromptBuilder(),
        event_bus=EventBus(),
    )


def _row(**over) -> dict:
    base = {
        "tier": "A",
        "placement_price": 4452.80,  # = 4453.00 wall - 2 ticks (LONG/resistance)
        "price_zone": 4453.00,
        "zone_width_ticks": 20,
        "above_price": True,
    }
    base.update(over)
    return base


def _long(targets: list[dict], rows: list[dict]) -> dict:
    sig = {"signal_type": "LONG", "targets": targets}
    _orch()._clamp_targets_to_blocks(sig, {"heatmap_targets_ranked": rows})
    return sig


def _short(targets: list[dict], rows: list[dict]) -> dict:
    sig = {"signal_type": "SHORT", "targets": targets}
    _orch()._clamp_targets_to_blocks(sig, {"heatmap_targets_ranked": rows})
    return sig


# LONG (resistance above price)


def test_long_target_at_wall_clamps_down_to_placement():
    sig = _long([{"label": "T1", "price": 4453.00}], [_row()])
    t = sig["targets"][0]
    assert t["price"] == 4452.80
    assert t["clamped"] is True
    assert t["raw_price"] == 4453.00


def test_long_target_beyond_placement_inside_bucket_clamps():
    # 4453.50 is past the placement (4452.80) and inside the bin
    # (zone 4453.00 + half_width 1.00 = 4454.00) -> offends, clamp down.
    sig = _long([{"label": "T1", "price": 4453.50}], [_row()])
    assert sig["targets"][0]["price"] == 4452.80
    assert sig["targets"][0]["clamped"] is True


def test_long_target_far_beyond_bucket_untouched():
    # 4460.00 is the next magnet, outside this bin (>4454.00) -> untouched.
    sig = _long([{"label": "T1", "price": 4460.00}], [_row()])
    t = sig["targets"][0]
    assert t["price"] == 4460.00
    assert "clamped" not in t
    assert "raw_price" not in t


def test_long_target_already_in_front_untouched():
    # 4452.50 sits in front of the placement (4452.80) -> already good.
    sig = _long([{"label": "T1", "price": 4452.50}], [_row()])
    t = sig["targets"][0]
    assert t["price"] == 4452.50
    assert "clamped" not in t


# SHORT (support below price) — mirror


def test_short_target_at_wall_clamps_up_to_placement():
    row = _row(
        above_price=False,
        price_zone=4447.00,
        placement_price=4447.20,  # wall + 2 ticks for support
    )
    sig = _short([{"label": "T1", "price": 4447.00}], [row])
    t = sig["targets"][0]
    assert t["price"] == 4447.20
    assert t["clamped"] is True
    assert t["raw_price"] == 4447.00


def test_short_target_already_in_front_untouched():
    row = _row(above_price=False, price_zone=4447.00, placement_price=4447.20)
    sig = _short([{"label": "T1", "price": 4447.50}], [row])
    assert sig["targets"][0]["price"] == 4447.50
    assert "clamped" not in sig["targets"][0]


# Row eligibility


def test_tier_c_rows_ignored():
    sig = _long([{"label": "T1", "price": 4453.00}], [_row(tier="C")])
    assert sig["targets"][0]["price"] == 4453.00
    assert "clamped" not in sig["targets"][0]


def test_rows_without_placement_price_ignored():
    sig = _long([{"label": "T1", "price": 4453.00}], [_row(placement_price=None)])
    assert sig["targets"][0]["price"] == 4453.00
    assert "clamped" not in sig["targets"][0]


def test_wrong_side_row_ignored():
    # A below-price (support) row must not clamp a LONG (resistance) target.
    sig = _long(
        [{"label": "T1", "price": 4453.00}],
        [_row(above_price=False, price_zone=4453.00, placement_price=4453.20)],
    )
    assert sig["targets"][0]["price"] == 4453.00
    assert "clamped" not in sig["targets"][0]


def test_empty_rows_no_op():
    sig = _long([{"label": "T1", "price": 4453.00}], [])
    assert sig["targets"][0]["price"] == 4453.00


def test_missing_key_no_op():
    sig = {"signal_type": "LONG", "targets": [{"label": "T1", "price": 4453.00}]}
    _orch()._clamp_targets_to_blocks(sig, {})  # no heatmap_targets_ranked key
    assert sig["targets"][0]["price"] == 4453.00


def test_nearest_offending_wall_chosen_for_long():
    # Two ask-side walls offend; LONG clamps to the LOWER placement (toward entry).
    rows = [
        _row(price_zone=4453.00, placement_price=4452.80),
        _row(price_zone=4454.00, placement_price=4453.80),
    ]
    sig = _long([{"label": "T1", "price": 4453.50}], rows)
    assert sig["targets"][0]["price"] == 4452.80


# Idempotency / never-move-away


def test_idempotent_second_call_no_further_change():
    rows = [_row()]
    sig = _long([{"label": "T1", "price": 4453.00}], rows)
    assert sig["targets"][0]["price"] == 4452.80
    raw_after_first = sig["targets"][0]["raw_price"]
    # Re-run on the already-clamped signal — placement (4452.80) no longer
    # offends (it sits in front of the wall) so nothing changes; raw_price kept.
    _orch()._clamp_targets_to_blocks(sig, {"heatmap_targets_ranked": rows})
    assert sig["targets"][0]["price"] == 4452.80
    assert sig["targets"][0]["raw_price"] == raw_after_first == 4453.00


# achieved_r follows the clamped price (D548 F9)


def test_clamp_recomputes_achieved_r_from_the_clamped_price():
    # The clamp only ever moves a target TOWARD entry, so a multiple left at
    # the pre-clamp price always overstates the distance. Entry 4450.00 against
    # a 4449.50 stop is 0.50 of risk: 4453.00 was 6R, 4452.80 is 5.6R.
    sig = {
        "signal_type": "LONG",
        "entry_price": 4450.00,
        "stop_loss": 4449.50,
        "targets": [{"label": "T1", "price": 4453.00, "achieved_r": 6.0}],
    }
    _orch()._clamp_targets_to_blocks(sig, {"heatmap_targets_ranked": [_row()]})
    t = sig["targets"][0]
    assert t["price"] == 4452.80
    assert t["achieved_r"] == 5.6


def test_clamp_drops_achieved_r_when_risk_is_unknown():
    # No entry/stop means the multiple cannot be recomputed, and a stale one is
    # worse than none: it contradicts the price rendered beside it.
    sig = {
        "signal_type": "LONG",
        "targets": [{"label": "T1", "price": 4453.00, "achieved_r": 6.0}],
    }
    _orch()._clamp_targets_to_blocks(sig, {"heatmap_targets_ranked": [_row()]})
    t = sig["targets"][0]
    assert t["price"] == 4452.80
    assert t["achieved_r"] is None


def test_unclamped_target_keeps_its_achieved_r():
    # 4460.00 is outside the bin, so nothing moves and the geometry's own
    # multiple must survive. No entry or stop, deliberately: a recompute here
    # could only yield None, so the arm tells "left alone" from "recomputed".
    sig = {
        "signal_type": "LONG",
        "targets": [{"label": "T1", "price": 4460.00, "achieved_r": 20.0}],
    }
    _orch()._clamp_targets_to_blocks(sig, {"heatmap_targets_ranked": [_row()]})
    t = sig["targets"][0]
    assert t["price"] == 4460.00
    assert t["achieved_r"] == 20.0


def test_clamp_does_not_invent_an_achieved_r():
    sig = {
        "signal_type": "LONG",
        "entry_price": 4450.00,
        "stop_loss": 4449.50,
        "targets": [{"label": "T1", "price": 4453.00}],
    }
    _orch()._clamp_targets_to_blocks(sig, {"heatmap_targets_ranked": [_row()]})
    t = sig["targets"][0]
    assert t["price"] == 4452.80
    assert "achieved_r" not in t


def test_never_moves_price_away_from_entry():
    # Placement ABOVE the target would move it away from a LONG entry — forbidden.
    row = _row(price_zone=4453.00, placement_price=4453.40)
    sig = _long([{"label": "T1", "price": 4453.20}], [row])
    # 4453.20 is below placement 4453.40: clamping would push it UP (away from
    # entry), so it must be left untouched.
    assert sig["targets"][0]["price"] == 4453.20
    assert "clamped" not in sig["targets"][0]

"""Composite hedging-pressure redesign (A2 score-redesign).

Pins the new direction composite and its parts:
  score = 0.40*wall_gravity + 0.30*zero_gamma_score + 0.30*pc_trend_score

WHAT/WHY this locks:
- GEX sign is REMOVED from direction: ``gex_regime_score`` is emitted but UNWEIGHTED,
  so varying GEX magnitude (same sign/walls/zg/pc) must not move ``score``.
- Wall gravity is REGIME-CONDITIONED: a cleared wall in MOMENTUM is +/-1 continuation,
  but in MEAN_REVERSION the magnet is void (0.0) — the old self-contradiction is gone.
- zero_gamma_score saturates at 2% spot-flip distance (x50); P/C trend is symmetric.

All inputs are hand-built snapshot dicts (no chain, no greeks), so the arithmetic is
fully deterministic and independent of the real date.
"""

from __future__ import annotations

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine


def _engine() -> OptionsEngine:
    return OptionsEngine(config=OptionsEngineConfig(symbol="GC"))


def _snapshot(
    *,
    total_gex: float,
    gross_gex: float,
    call_wall_strike: float = 2050.0,
    put_wall_strike: float = 1950.0,
    zero_gamma: float | None = None,
    pc_ratio: float = 1.0,
    spot_price: float = 2000.0,
) -> dict:
    """Minimal hedging-pressure input snapshot (mirrors the audit-phase1 helper)."""
    return {
        "spot_price": spot_price,
        "total_gex": total_gex,
        "gross_gex": gross_gex,
        "call_wall_strike": call_wall_strike,
        "put_wall_strike": put_wall_strike,
        "zero_gamma": zero_gamma,
        "pc_ratio": pc_ratio,
    }


# ── regime-conditioned wall gravity ──────────────────────────────────────────


class TestWallGravityRegimeConditioned:
    def test_momentum_above_call_wall_is_full_continuation(self) -> None:
        """MOMENTUM (total_gex<0) with spot above the call wall -> +1.0 continuation,
        a positive score, and a non-bearish direction (the cleared-wall breakout)."""
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=-1.0, gross_gex=1.0, spot_price=2100.0)
        )
        assert hp["wall_gravity"] == pytest.approx(1.0)
        assert hp["score"] > 0
        assert hp["direction"] not in ("BEARISH", "STRONG_BEARISH")

    def test_momentum_below_put_wall_is_full_downside(self) -> None:
        """MOMENTUM with spot below the put wall -> -1.0 continuation."""
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=-1.0, gross_gex=1.0, spot_price=1900.0)
        )
        assert hp["wall_gravity"] == pytest.approx(-1.0)

    def test_mean_reversion_cleared_wall_is_void(self) -> None:
        """MEAN_REVERSION (total_gex>0) with spot beyond the call wall -> magnet void."""
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=1.0, gross_gex=1.0, spot_price=2100.0)
        )
        assert hp["wall_gravity"] == pytest.approx(0.0)

    def test_mean_reversion_in_band_distance_formula(self) -> None:
        """In-band MEAN_REVERSION uses (call_dist-put_dist)/total_dist.

        call_wall 2050, put_wall 1980, spot 2000 -> (50-20)/70 == 30/70.
        """
        hp = _engine()._compute_hedging_pressure(
            _snapshot(
                total_gex=1.0,
                gross_gex=1.0,
                call_wall_strike=2050.0,
                put_wall_strike=1980.0,
                spot_price=2000.0,
            )
        )
        assert hp["wall_gravity"] == pytest.approx(30.0 / 70.0)


# ── symmetric P/C trend ──────────────────────────────────────────────────────


class TestPcTrendSymmetry:
    def test_pc_two_is_minus_one_third(self) -> None:
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=1.0, gross_gex=1.0, pc_ratio=2.0)
        )
        assert hp["pc_trend_score"] == pytest.approx(-1.0 / 3.0)

    def test_pc_half_is_plus_one_third(self) -> None:
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=1.0, gross_gex=1.0, pc_ratio=0.5)
        )
        assert hp["pc_trend_score"] == pytest.approx(1.0 / 3.0)

    def test_pc_one_is_zero(self) -> None:
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=1.0, gross_gex=1.0, pc_ratio=1.0)
        )
        assert hp["pc_trend_score"] == pytest.approx(0.0)

    def test_pc_zero_is_plus_one(self) -> None:
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=1.0, gross_gex=1.0, pc_ratio=0.0)
        )
        assert hp["pc_trend_score"] == pytest.approx(1.0)


# ── zero-gamma saturation (x50, 2% spot-flip distance) ───────────────────────


class TestZeroGammaSaturation:
    def test_two_percent_above_flip_saturates(self) -> None:
        """spot 2% above the flip -> (0.02)*50 == 1.0 (saturated)."""
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=1.0, gross_gex=1.0, zero_gamma=2000.0, spot_price=2040.0)
        )
        assert hp["zero_gamma_score"] == pytest.approx(1.0)

    def test_one_percent_above_flip_is_half(self) -> None:
        """spot 1% above the flip -> (0.01)*50 == 0.5."""
        hp = _engine()._compute_hedging_pressure(
            _snapshot(total_gex=1.0, gross_gex=1.0, zero_gamma=2000.0, spot_price=2020.0)
        )
        assert hp["zero_gamma_score"] == pytest.approx(0.5)


# ── GEX magnitude is unweighted in the direction composite ───────────────────


# ── zero / absent net GEX honest labelling (D3) ──────────────────────────────


class TestZeroNetGexLabelling:
    def test_flat_net_gex_is_mean_reversion(self) -> None:
        """total_gex==0 with gross>0 -> MEAN_REVERSION and a 'flat' narrative,
        never 'negative GEX'."""
        hp = _engine()._compute_hedging_pressure(_snapshot(total_gex=0.0, gross_gex=100.0))
        assert hp["regime"] == "MEAN_REVERSION"
        narrative = hp["narrative"]
        assert "flat" in narrative
        assert "no net GEX" in narrative
        assert "negative GEX" not in narrative

    def test_no_gex_data_narrative(self) -> None:
        """gross_gex==0 -> 'no GEX data' narrative with intensity 0."""
        hp = _engine()._compute_hedging_pressure(_snapshot(total_gex=0.0, gross_gex=0.0))
        assert "no GEX data" in hp["narrative"]
        assert hp["regime_intensity"] == 0.0
        assert "negative GEX" not in hp["narrative"]


def test_gex_magnitude_does_not_move_score_but_changes_regime_score() -> None:
    """Two snapshots identical except for GEX magnitude (same sign, walls, zg, pc)
    produce the SAME composite ``score`` (GEX is unweighted), while the diagnostic
    ``gex_regime_score`` differs with the intensity."""
    engine = _engine()
    low = engine._compute_hedging_pressure(
        _snapshot(total_gex=30.0, gross_gex=100.0, zero_gamma=1900.0)
    )
    high = engine._compute_hedging_pressure(
        _snapshot(total_gex=90.0, gross_gex=100.0, zero_gamma=1900.0)
    )
    assert low["score"] == high["score"]
    assert low["gex_regime_score"] != high["gex_regime_score"]
    assert low["gex_regime_score"] == pytest.approx(0.3)
    assert high["gex_regime_score"] == pytest.approx(0.9)

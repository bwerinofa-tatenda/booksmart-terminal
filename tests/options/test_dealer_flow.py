"""WP7c — gflows dealer-flow port (kernels + yield curve + exposure profile).

Pins the ported closed-form Black-Scholes exposure kernels against an INDEPENDENT
oracle (scipy.stats.norm, a different code path than the module's erf kernels),
plus one hardcoded regression value per exposure so a formula drift is caught. The
tenor-matched risk-free curve is pinned on its tenor-preference ladder + static
fallback; ``compute_dealer_flow`` is pinned on the delta-flip crossing and the
call-vs-put net-exposure signs. All gflows-derived: the reference math is
github.com/aaguiar10/gflows modules/stats.py + calc.py.
"""

from __future__ import annotations

import math

import numpy as np
import pytest
from scipy.stats import norm

from booksmart.options import dealer_flow as df


# ── Independent oracle (scipy.stats.norm) ─────────────────────────────────────


def _oracle(S, K, vol, T, r, q):
    dp = (math.log(S / K) + (r - q + 0.5 * vol**2) * T) / (vol * math.sqrt(T))
    return dp, norm.cdf(dp), norm.pdf(dp)


# ── Kernel correctness vs the oracle + one hardcoded pin each ─────────────────


def test_calc_dp_cdf_pdf_matches_scipy():
    S = np.array([[100.0]])
    K = np.array([100.0])
    vol = np.array([0.20])
    T = np.array([0.25])
    r = np.array([0.03])
    dp, cdf, pdf = df.calc_dp_cdf_pdf(S, K, vol, T, r, 0.0)
    o_dp, o_cdf, o_pdf = _oracle(100.0, 100.0, 0.20, 0.25, 0.03, 0.0)
    assert dp[0, 0] == pytest.approx(o_dp, rel=1e-12)
    assert cdf[0, 0] == pytest.approx(o_cdf, rel=1e-12)
    assert pdf[0, 0] == pytest.approx(o_pdf, rel=1e-12)
    # Hardcoded pin: dp = (0 + (0.03+0.02)*0.25)/(0.2*0.5) = 0.125.
    assert dp[0, 0] == pytest.approx(0.125, abs=1e-12)


def test_calc_delta_ex_call_and_put():
    S = np.array([[100.0]])
    K = np.array([100.0])
    vol = np.array([0.20])
    T = np.array([0.25])
    r = np.array([0.03])
    OI = np.array([1000.0])
    _, cdf, _ = df.calc_dp_cdf_pdf(S, K, vol, T, r, 0.0)

    call = df.calc_delta_ex(S, T, 0.0, True, OI, cdf)[0, 0]
    put = df.calc_delta_ex(S, T, 0.0, False, OI, cdf)[0, 0]
    # call = Φ(dp)·OI·S ; Φ(0.125)=0.5497382…  → 54973.82
    assert call == pytest.approx(0.5497382 * 1000 * 100, rel=1e-5)
    assert call == pytest.approx(54973.82, rel=1e-5)
    # put = -(1-Φ)·OI·S — always the opposite sign of a call at the same strike.
    assert put == pytest.approx(-(1 - 0.5497382) * 1000 * 100, rel=1e-5)
    assert call > 0 > put


def test_calc_gamma_ex_matches_oracle():
    S = np.array([[100.0]])
    K = np.array([105.0])
    vol = np.array([0.25])
    T = np.array([0.10])
    r = np.array([0.03])
    OI = np.array([500.0])
    _, _, pdf = df.calc_dp_cdf_pdf(S, K, vol, T, r, 0.0)
    got = df.calc_gamma_ex(S, vol, T, 0.0, OI, pdf)[0, 0]
    _, _, o_pdf = _oracle(100.0, 105.0, 0.25, 0.10, 0.03, 0.0)
    want = o_pdf / (0.25 * math.sqrt(0.10)) * 500 * 100
    assert got == pytest.approx(want, rel=1e-9)
    assert got > 0  # gamma exposure is positive for a long-OI strike


def test_calc_vanna_and_charm_match_oracle():
    S = np.array([[100.0]])
    K = np.array([100.0])
    vol = np.array([0.20])
    T = np.array([0.25])
    r = np.array([0.03])
    OI = np.array([1000.0])
    dp, cdf, pdf = df.calc_dp_cdf_pdf(S, K, vol, T, r, 0.0)
    o_dp, o_cdf, o_pdf = _oracle(100.0, 100.0, 0.20, 0.25, 0.03, 0.0)
    dm = o_dp - 0.20 * math.sqrt(0.25)

    vanna = df.calc_vanna_ex(S, vol, T, 0.0, OI, dp, pdf)[0, 0]
    want_vanna = -o_pdf * (dm / 0.20) * 1000 * 100 * 0.20
    assert vanna == pytest.approx(want_vanna, rel=1e-9)

    charm = df.calc_charm_ex(S, vol, T, r, 0.0, True, OI, dp, cdf, pdf)[0, 0]
    common = o_pdf * (2 * 0.03 * 0.25 - dm * 0.20 * math.sqrt(0.25)) / (
        2 * 0.25 * 0.20 * math.sqrt(0.25)
    )
    want_charm = -common * 1000 * 100 * 0.25  # q=0 → call/put charm == -common·OI·S·T
    assert charm == pytest.approx(want_charm, rel=1e-9)


# ── Tenor-matched risk-free curve ─────────────────────────────────────────────

_CURVE = {
    "1mo": 0.041,
    "3mo": 0.043,
    "6mo": 0.045,
    "1yr": 0.046,
    "2yr": 0.047,
    "5yr": 0.050,
    "10yr": 0.052,
}


@pytest.mark.parametrize(
    "days,expected",
    [(5, 0.041), (30, 0.041), (60, 0.043), (150, 0.045), (300, 0.046), (700, 0.047)],
)
def test_get_tenor_matched_rate_ladder(days, expected):
    assert df.get_tenor_matched_rate(days, _CURVE) == expected


def test_get_tenor_matched_rate_falls_back_to_next_tenor():
    # 15 DTE prefers 1mo; with 1mo absent it falls through to 3mo.
    curve = {k: v for k, v in _CURVE.items() if k != "1mo"}
    assert df.get_tenor_matched_rate(15, curve) == curve["3mo"]


def test_get_tenor_matched_rate_empty_curve_defaults():
    assert df.get_tenor_matched_rate(30, {}) == 0.030


def test_curve_static_fallback_when_both_sources_fail(monkeypatch):
    monkeypatch.setattr(df, "_fetch_fred_curve", lambda _t: {})
    monkeypatch.setattr(df, "_fetch_yfinance_curve", lambda _t: {})
    assert df._fetch_curve_uncached(None) == df._STATIC_CURVE


def test_curve_cache_holds_for_ttl(monkeypatch):
    df._curve_cache["ts"] = None
    df._curve_cache["curve"] = None
    calls = {"n": 0}

    def _fake_uncached(_t):
        calls["n"] += 1
        return {"3mo": 0.05, "5yr": 0.06}

    monkeypatch.setattr(df, "_fetch_curve_uncached", _fake_uncached)
    first = df.fetch_treasury_yield_curve()
    second = df.fetch_treasury_yield_curve()
    assert first == second == {"3mo": 0.05, "5yr": 0.06}
    assert calls["n"] == 1  # second call served from the 4h cache


# ── compute_dealer_flow: zero_delta flip + net vanna/charm signs ─────────────


def _leg(strike, is_call, weight, iv=0.20, T=0.05, r=0.04):
    return {
        "strike": strike,
        "iv": iv,
        "T": T,
        "weight": weight,
        "is_call": is_call,
        "r": r,
    }


def test_compute_dealer_flow_delta_flip_inside_grid():
    """A balanced call+put book flips the delta profile once, near spot."""
    spot = 5000.0
    legs = [_leg(4900, True, 500), _leg(5100, False, 500)]
    out = df.compute_dealer_flow(
        legs, spot, from_strike=2500.0, to_strike=7500.0, n_levels=300
    )
    assert out is not None
    zd = out["zero_delta"]
    assert isinstance(zd, float)
    assert 2500.0 < zd < 7500.0
    # Symmetric OI at symmetric strikes → the flip brackets spot.
    assert 4900.0 < zd < 5100.0


def test_compute_dealer_flow_none_when_no_crossing():
    """An all-call book: totaldelta is positive everywhere → no flip → None."""
    spot = 5000.0
    legs = [_leg(4950, True, 400), _leg(5050, True, 400)]
    out = df.compute_dealer_flow(
        legs, spot, from_strike=2500.0, to_strike=7500.0, n_levels=300
    )
    assert out is not None
    assert out["zero_delta"] is None  # sentinel, never 0.0
    assert not isinstance(out["zero_delta"], float)


def test_compute_dealer_flow_net_vanna_sign_tracks_call_put_imbalance():
    """Call-heavy vs put-heavy books flip the SIGN of chain-level net vanna.

    At one strike a call and a put share the same per-contract vanna, so
    net_vanna ∝ (call_OI − put_OI); swapping the imbalance must flip its sign
    (the absolute sign depends on the forward drift and is not asserted here).
    """
    spot = 5000.0
    call_heavy = df.compute_dealer_flow(
        [_leg(5000, True, 1000), _leg(5000, False, 100)],
        spot,
        from_strike=2500.0,
        to_strike=7500.0,
        n_levels=300,
    )
    put_heavy = df.compute_dealer_flow(
        [_leg(5000, True, 100), _leg(5000, False, 1000)],
        spot,
        from_strike=2500.0,
        to_strike=7500.0,
        n_levels=300,
    )
    assert call_heavy["net_vanna"] != 0.0 and put_heavy["net_vanna"] != 0.0
    assert call_heavy["net_vanna"] * put_heavy["net_vanna"] < 0.0  # opposite signs
    # net_charm is a finite float either way (magnitude sanity).
    assert math.isfinite(call_heavy["net_charm"])
    assert math.isfinite(put_heavy["net_charm"])


def test_compute_dealer_flow_empty_returns_none():
    assert (
        df.compute_dealer_flow(
            [], 5000.0, from_strike=2500.0, to_strike=7500.0, n_levels=300
        )
        is None
    )

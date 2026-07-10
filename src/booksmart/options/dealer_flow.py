"""Dealer-flow enrichment — gflows port (WP7c).

Ports the closed-form Black-Scholes exposure kernels (delta / gamma / vanna /
charm) from gflows ``modules/stats.py`` plus two ``modules/calc.py`` helpers —
the tenor-matched risk-free-rate curve (FRED -> yfinance -> static fallback,
4-hour TTL cache) and the exposure-profile construction. Consumed by
``OptionsEngine`` on the **CBOE index-options analytics path ONLY** (§5.7): the
new ``zero_delta`` / ``net_vanna`` / ``net_charm`` hedging outputs are additive
and are NEVER computed on the GC / Rithmic path, so GC output is byte-identical.

Reference implementation: gflows (github.com/aaguiar10/gflows), the operator's
designated CBOE SPX/NDX project (gflows-reference memory; §5.7). The BS exposure
formulas, the FRED -> yfinance -> static yield-curve fallback chain, and the
0.5x-1.5x / 300-level exposure profile are ported faithfully. numba is dropped —
it is not a project dependency, and numpy/scipy reproduce the identical float64
closed-form math; ``requests`` / ``yfinance`` are imported lazily so their
absence simply degrades to the static curve (gflows' own last-resort branch).

    MIT License — Copyright (c) 2023 - present aaguiar10

    Permission is hereby granted, free of charge, to any person obtaining a copy
    of this software and associated documentation files (the "Software"), to deal
    in the Software without restriction, including without limitation the rights
    to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
    copies of the Software, and to permit persons to whom the Software is
    furnished to do so, subject to the following conditions:

    The above copyright notice and this permission notice shall be included in all
    copies or substantial portions of the Software.

    THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
    IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
    FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
    AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
    LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
    OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
    SOFTWARE.
"""

from __future__ import annotations

import logging
import math
from datetime import datetime, timedelta, timezone
from typing import Sequence, TypedDict

import numpy as np
from scipy.special import erf

logger = logging.getLogger(__name__)

_SQRT2 = math.sqrt(2.0)
# gflows scales every exposure by 1e9 for display; kept so ported magnitudes are
# gflows-comparable. Scaling a profile does not move its zero crossing, so the
# flip level (``zero_delta``) is scale-independent.
_EXPOSURE_SCALE = 10.0**9


# ── Black-Scholes exposure kernels (ported from gflows modules/stats.py) ──────
# Each function mirrors the corresponding numba kernel line-for-line; ``S`` is a
# 2-D column of spot levels ((n_levels, 1)) broadcast against the 1-D per-leg
# arrays (K / vol / T / r shaped (n_legs,)), so results are (n_levels, n_legs).


def calc_dp_cdf_pdf(
    S: np.ndarray,
    K: np.ndarray,
    vol: np.ndarray,
    T: np.ndarray,
    r: np.ndarray,
    q: float,
):
    """d+ (a.k.a. d1) with the standard-normal CDF and PDF evaluated at it."""
    dp = (np.log(S / K) + (r - q + 0.5 * vol**2) * T) / (vol * np.sqrt(T))
    cdf_dp = 0.5 * (1.0 + erf(dp / _SQRT2))
    pdf_dp = np.exp(-(dp**2) / 2.0) / np.sqrt(math.tau)
    return dp, cdf_dp, pdf_dp


def calc_delta_ex(S, T, q, is_call, OI, cdf_dp):
    """Delta exposure — change in option price per one-percent move in S."""
    if is_call:
        delta = np.exp(-q * T) * cdf_dp
    else:
        delta = -np.exp(-q * T) * (1.0 - cdf_dp)
    return delta * OI * S


def calc_gamma_ex(S, vol, T, q, OI, pdf_dp):
    """Gamma exposure — change in delta per one-percent move in S (call==put)."""
    gamma = np.exp(-q * T) * pdf_dp / (S * vol * np.sqrt(T))
    return gamma * OI * S * S


def calc_vanna_ex(S, vol, T, q, OI, dp, pdf_dp):
    """Vanna exposure — change in delta per one-percent move in IV (call==put)."""
    dm = dp - vol * np.sqrt(T)
    vanna = -np.exp(-q * T) * pdf_dp * (dm / vol)
    return vanna * OI * S * vol


def calc_charm_ex(S, vol, T, r, q, is_call, OI, dp, cdf_dp, pdf_dp):
    """Charm exposure — change in delta per day until expiration."""
    dm = dp - vol * np.sqrt(T)
    common = (
        np.exp(-q * T)
        * pdf_dp
        * (2.0 * (r - q) * T - dm * vol * np.sqrt(T))
        / (2.0 * T * vol * np.sqrt(T))
    )
    if is_call:
        charm = q * np.exp(-q * T) * cdf_dp - common
    else:
        charm = -q * np.exp(-q * T) * (1.0 - cdf_dp) - common
    return charm * OI * S * T


# ── Tenor-matched risk-free-rate curve (ported from gflows modules/calc.py) ───

# gflows caches the curve for 4 hours via cachetools; a tiny hand-rolled TTL cache
# keeps the same behaviour without adding a dependency. Only the "latest" (no
# target_date) curve is cached — the pipeline never asks for a historical date.
_CURVE_TTL = timedelta(hours=4)
_curve_cache: dict[str, object] = {"ts": None, "curve": None}

# Static last-resort curve (neutral ~3% upward-sloping), verbatim from gflows.
_STATIC_CURVE: dict[str, float] = {
    "1mo": 0.025,
    "3mo": 0.027,
    "6mo": 0.029,
    "1yr": 0.030,
    "2yr": 0.031,
    "5yr": 0.033,
    "10yr": 0.035,
}


def fetch_treasury_yield_curve(target_date: datetime | None = None) -> dict[str, float]:
    """Treasury yield curve keyed by tenor (FRED -> yfinance -> static fallback).

    Primary: FRED (official Federal Reserve series, exact maturities).
    Fallback: yfinance (^IRX 3mo / ^FVX 5yr / ^TNX 10yr).
    Last resort: the neutral ~3% ``_STATIC_CURVE``.

    The "latest" curve (``target_date is None``) is cached for 4 hours.
    """
    if target_date is None:
        ts = _curve_cache.get("ts")
        cached = _curve_cache.get("curve")
        if (
            isinstance(cached, dict)
            and isinstance(ts, datetime)
            and datetime.now(timezone.utc) - ts < _CURVE_TTL
        ):
            return cached

    curve = _fetch_curve_uncached(target_date)

    if target_date is None:
        _curve_cache["curve"] = curve
        _curve_cache["ts"] = datetime.now(timezone.utc)
    return curve


def _fetch_curve_uncached(target_date: datetime | None) -> dict[str, float]:
    rates = _fetch_fred_curve(target_date)
    if len(rates) >= 3:
        return rates

    rates = _fetch_yfinance_curve(target_date)
    if len(rates) >= 2:
        return rates

    return dict(_STATIC_CURVE)


def _fetch_fred_curve(target_date: datetime | None) -> dict[str, float]:
    """FRED CSV per-tenor fetch (empty dict on any failure -> caller falls back)."""
    try:
        import requests
    except Exception:
        return {}

    series_ids = {
        "1mo": "DGS1MO",
        "3mo": "DGS3MO",
        "6mo": "DGS6MO",
        "1yr": "DGS1",
        "2yr": "DGS2",
        "5yr": "DGS5",
        "10yr": "DGS10",
    }
    if target_date:
        end_date = target_date + timedelta(days=1)
        start_date = target_date - timedelta(days=7)
    else:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)

    rates: dict[str, float] = {}
    base_url = "https://fred.stlouisfed.org/graph/fredgraph.csv"
    for tenor, series_id in series_ids.items():
        try:
            params = {
                "id": series_id,
                "cosd": start_date.strftime("%Y-%m-%d"),
                "coed": end_date.strftime("%Y-%m-%d"),
            }
            response = requests.get(base_url, params=params, timeout=10)
            response.raise_for_status()
            lines = response.text.strip().split("\n")
            if len(lines) < 2:
                continue
            if target_date:
                target_str = target_date.strftime("%Y-%m-%d")
                for line in lines[1:]:
                    parts = line.split(",")
                    if len(parts) == 2 and parts[0] == target_str and parts[1] not in ("", ".", "NA"):
                        rates[tenor] = float(parts[1]) / 100
                        break
                if tenor not in rates:
                    for line in reversed(lines[1:]):
                        parts = line.split(",")
                        if len(parts) == 2 and parts[1] not in ("", ".", "NA") and parts[0] <= target_str:
                            rates[tenor] = float(parts[1]) / 100
                            break
            else:
                for line in reversed(lines[1:]):
                    parts = line.split(",")
                    if len(parts) == 2 and parts[1] not in ("", ".", "NA"):
                        rates[tenor] = float(parts[1]) / 100
                        break
        except Exception:
            continue
    return rates


def _fetch_yfinance_curve(target_date: datetime | None) -> dict[str, float]:
    """yfinance ^IRX/^FVX/^TNX fetch (empty dict on any failure)."""
    try:
        from yfinance import Ticker
    except Exception:
        return {}

    if target_date:
        start_date = target_date - timedelta(days=5)
        end_date = target_date + timedelta(days=1)
    else:
        start_date = None
        end_date = None

    rates: dict[str, float] = {}
    for symbol, tenor in (("^IRX", "3mo"), ("^FVX", "5yr"), ("^TNX", "10yr")):
        try:
            if start_date:
                data = Ticker(symbol).history(start=start_date, end=end_date)
            else:
                data = Ticker(symbol).history(period="5d")
            if not data.empty:
                rates[tenor] = data.tail(1)["Close"].item() / 100
        except Exception:
            continue
    return rates


def get_tenor_matched_rate(days_to_expiry: int, yield_curve: dict[str, float]) -> float:
    """Risk-free rate for a DTE, falling back to the closest available tenor."""
    if not yield_curve:
        return 0.030

    if days_to_expiry <= 30:
        tenors = ["1mo", "3mo", "6mo", "1yr"]
    elif days_to_expiry <= 90:
        tenors = ["3mo", "1mo", "6mo", "1yr"]
    elif days_to_expiry <= 180:
        tenors = ["6mo", "3mo", "1yr", "2yr"]
    elif days_to_expiry <= 365:
        tenors = ["1yr", "6mo", "2yr", "5yr"]
    elif days_to_expiry <= 730:
        tenors = ["2yr", "1yr", "5yr", "10yr"]
    elif days_to_expiry <= 1825:
        tenors = ["5yr", "2yr", "10yr"]
    else:
        tenors = ["10yr", "5yr", "2yr"]

    for tenor in tenors:
        if tenor in yield_curve:
            return yield_curve[tenor]
    if yield_curve:
        return list(yield_curve.values())[0]
    return 0.030


# ── Exposure-profile construction (ported from gflows calc.py calc_exposures) ─


class DealerFlow(TypedDict):
    """The three additive dealer-flow outputs merged into the hedging payload."""

    zero_delta: float | None
    net_vanna: float
    net_charm: float


class _Leg(TypedDict):
    strike: float
    iv: float
    T: float
    weight: float
    is_call: bool
    r: float


def _leg_arrays(legs: Sequence[_Leg]):
    K = np.array([leg["strike"] for leg in legs], dtype=float)
    vol = np.array([leg["iv"] for leg in legs], dtype=float)
    T = np.array([leg["T"] for leg in legs], dtype=float)
    r = np.array([leg["r"] for leg in legs], dtype=float)
    OI = np.array([leg["weight"] for leg in legs], dtype=float)
    return K, vol, T, r, OI


def _net_vanna_charm_at_spot(
    calls: Sequence[_Leg], puts: Sequence[_Leg], spot: float, q: float
) -> tuple[float, float]:
    """Chain-level net vanna/charm at spot: (call side - put side) / 1e9."""
    S = np.array([[spot]], dtype=float)

    def side(legs: Sequence[_Leg], is_call: bool) -> tuple[float, float]:
        if not legs:
            return 0.0, 0.0
        K, vol, T, r, OI = _leg_arrays(legs)
        dp, cdf, pdf = calc_dp_cdf_pdf(S, K, vol, T, r, q)
        vex = float(calc_vanna_ex(S, vol, T, q, OI, dp, pdf).sum())
        cex = float(calc_charm_ex(S, vol, T, r, q, is_call, OI, dp, cdf, pdf).sum())
        return vex, cex

    call_vex, call_cex = side(calls, True)
    put_vex, put_cex = side(puts, False)
    return (call_vex - put_vex) / _EXPOSURE_SCALE, (call_cex - put_cex) / _EXPOSURE_SCALE


def build_delta_profile(
    calls: Sequence[_Leg],
    puts: Sequence[_Leg],
    levels: np.ndarray,
    q: float,
) -> np.ndarray:
    """Delta-exposure profile over ``levels`` — (calls + puts) / 1e9 per level.

    Put delta exposure is intrinsically negative (``calc_delta_ex`` for puts
    returns the negative branch), so both sides are ADDED, matching gflows'
    ``call_delta_ex.sum() + put_delta_ex.sum()``.
    """
    S = levels.reshape(-1, 1)
    profile = np.zeros(levels.shape[0], dtype=float)
    for legs, is_call in ((calls, True), (puts, False)):
        if not legs:
            continue
        K, vol, T, r, OI = _leg_arrays(legs)
        _, cdf, _ = calc_dp_cdf_pdf(S, K, vol, T, r, q)
        profile = profile + calc_delta_ex(S, T, q, is_call, OI, cdf).sum(axis=1)
    return profile / _EXPOSURE_SCALE


def find_zero_flip(profile: np.ndarray, levels: np.ndarray) -> float | None:
    """First sign-crossing of ``profile``, linearly interpolated (gflows method).

    Uses a STRICT opposite-sign crossing (``profile[i]·profile[i+1] < 0``) rather
    than gflows' raw ``np.diff(np.sign(...))``: on any genuine two-sided book the
    two agree (the delta profile flips neg->pos exactly once), but the strict test
    drops the spurious 0->+ transition ``np.sign`` flags where a one-sided book's
    exposure underflows to exactly 0.0 at the grid edge. That yields ``None`` (not
    ``0.0``) when the book never truly flips — the same sentinel the ``zero_gamma``
    flip uses so the prompt renders ``n/a`` instead of a spurious $0.00 level.
    """
    idx = np.where(profile[:-1] * profile[1:] < 0.0)[0]
    if idx.size == 0:
        return None
    i = int(idx[0])
    v0, v1 = float(profile[i]), float(profile[i + 1])
    s0, s1 = float(levels[i]), float(levels[i + 1])
    denom = v1 - v0
    if denom == 0.0:
        return s0
    return s1 - (s1 - s0) * v1 / denom


def compute_dealer_flow(
    legs: Sequence[_Leg],
    spot: float,
    *,
    from_strike: float,
    to_strike: float,
    n_levels: int,
    dividend_yield: float = 0.0,
) -> DealerFlow | None:
    """Compute ``zero_delta`` / ``net_vanna`` / ``net_charm`` for one chain view.

    ``legs`` carry the post-weight-rule OI/volume weight, vendor IV, floored time
    to expiry, and a tenor-matched risk-free rate. ``net_vanna`` / ``net_charm``
    are chain-level (call - put) at spot; ``zero_delta`` is the delta-exposure
    flip over the ``n_levels`` grid spanning ``from_strike``..``to_strike``.
    Returns ``None`` when no leg qualifies.
    """
    if not legs:
        return None
    calls = [leg for leg in legs if leg["is_call"]]
    puts = [leg for leg in legs if not leg["is_call"]]

    with np.errstate(divide="ignore", invalid="ignore"):
        net_vanna, net_charm = _net_vanna_charm_at_spot(calls, puts, spot, dividend_yield)
        levels = np.linspace(from_strike, to_strike, n_levels)
        profile = build_delta_profile(calls, puts, levels, dividend_yield)
        zero_delta = find_zero_flip(profile, levels)

    return {
        "zero_delta": zero_delta,
        "net_vanna": net_vanna,
        "net_charm": net_charm,
    }

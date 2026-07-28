"""Per-window PRICE / DISPLACEMENT regime classifier (delta-suite returns axis).

This is a NEW axis, ORTHOGONAL to and NAMED DISTINCTLY from the SVI ``flow_regime``
(Decision 10). The price axis reads pure displacement — net ``returns_points`` over a
window — and labels it ``BALANCED`` / ``DRIFT_{UP|DOWN}`` / ``TRENDING_{UP|DOWN}`` with
an **UP/DOWN** direction. The flow axis (SVI) keeps its **LONG/SHORT** direction. The
two must never be merged: displacement is where price has travelled; flow is who is
leaning.

Thresholds are GC-calibrated (1pt = $1) and PROVISIONAL (Decision 12) — a per-window
drift/trend ladder. The dict is deliberately config-shaped so the threshold *source*
can later become vol-relative (ATR / % of price) or per-instrument (``ProductSpec``)
without reworking the call sites.
"""

from __future__ import annotations

# Per-window (drift, trend) magnitude ladder in absolute points. ``|ret| < drift``
# = BALANCED; ``drift <= |ret| < trend`` = DRIFT_(UP|DOWN); ``|ret| >= trend`` =
# TRENDING_(UP|DOWN). These are GC's rungs, kept byte-identical to
# ``config/templates/gc-default.yaml`` — the template overwrites this dict in place
# at boot (``products/templates.py:configure_price_regime``), so a divergence here
# is only ever visible pre-boot, but it is what ``calibrate_regime_cdf.py --root GC``
# validates against and what the WP0 golden snapshot pins.
#
# Re-seeded 2026-07-28 (#129 / D118) from GCQ6's own 120d displacement CDF
# (2026-03-30..07-28, matched-anchor sampling) at anchor percentiles TAPERED
# linearly in log2(window): drift p85@5m -> p63@24h, trend p96@5m -> p86.5@24h.
#
# The ladder this replaces was anchored per-window with no monotonicity
# constraint, which put 30m's drift rung ABOVE both its neighbours (p94.7 vs
# p88.0 at 15m and p88.6 at 1h) — a 30m read was LESS likely to leave BALANCED
# than either side — and left the five short rungs BALANCED 88-97% of the time.
# A FLAT percentile was measured and rejected: it costs 3x the published
# transitions for no gain in label persistence, and it makes the cross-horizon
# read tautological (every rung leaves BALANCED equally often BY CONSTRUCTION,
# so the ladder can no longer say the horizons differ). The taper keeps short
# windows quieter than long ones, which is the statement the ladder exists to
# make. Monotone in points across windows; drift < trend at every rung — both
# enforced by ``tests/indicators/test_regime_ladder_shape.py``, for this dict,
# for the vol ladder, and for all five live templates.
PRICE_REGIME_THRESHOLDS: dict[str, dict[str, float]] = {
    "5m": {"drift": 5.0, "trend": 9.0},
    "10m": {"drift": 6.5, "trend": 12.0},
    "15m": {"drift": 7.5, "trend": 14.0},
    "30m": {"drift": 10.0, "trend": 18.0},
    "1h": {"drift": 13.0, "trend": 23.0},
    "4h": {"drift": 24.0, "trend": 42.0},
    "8h": {"drift": 34.0, "trend": 59.0},
    "12h": {"drift": 42.0, "trend": 71.0},
    "24h": {"drift": 62.0, "trend": 108.0},
}


def classify_price_regime(
    returns_points: float | None, window_name: str
) -> str | None:
    """Classify a window's net displacement into a price-regime label.

    Args:
        returns_points: Net signed points over the window (positive = up, negative =
            down). ``None`` (returns unavailable — no bar coverage) yields ``None``.
        window_name: The ladder key (e.g. ``"30m"``). A window absent from
            :data:`PRICE_REGIME_THRESHOLDS` (e.g. ``"1m"``) yields ``None``.

    Returns:
        ``"BALANCED"`` / ``"DRIFT_UP"`` / ``"DRIFT_DOWN"`` / ``"TRENDING_UP"`` /
        ``"TRENDING_DOWN"``, or ``None`` when returns are absent or the window is not
        on the ladder. Direction is taken from the sign of ``returns_points``.
    """
    if returns_points is None:
        return None
    thresholds = PRICE_REGIME_THRESHOLDS.get(window_name)
    if thresholds is None:
        return None
    magnitude = abs(returns_points)
    if magnitude < thresholds["drift"]:
        return "BALANCED"
    direction = "UP" if returns_points > 0 else "DOWN"
    if magnitude < thresholds["trend"]:
        return f"DRIFT_{direction}"
    return f"TRENDING_{direction}"

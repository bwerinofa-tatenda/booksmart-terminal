"""Per-window VOLATILITY / RANGE regime classifier (delta-suite range axis).

Third axis, ORTHOGONAL to both the SVI ``flow_regime`` (LONG/SHORT) and the
displacement ``price_regime`` (UP/DOWN). The range axis reads windowed
high-low travel — ``range_points`` = max(high) - min(low) over the window's
minute bars — and labels its magnitude ``QUIET`` / ``ELEVATED`` / ``EXPANDED``
(no direction: range is unsigned). Names deliberately avoid the displacement
vocabulary (DRIFT/TREND) so consumers cannot conflate the axes.

Because range >= |displacement| by construction, the information is in the
DIVERGENCE between the axes: EXPANDED range + BALANCED price = churn/coiling
(wicks without travel); EXPANDED + TRENDING = climax risk.

Thresholds are GC-calibrated points, matched-anchor derived (each rung sits at
the same percentile of the range CDF as the price rung's drift/trend on the
displacement CDF). Config-shaped like ``PRICE_REGIME_THRESHOLDS`` and
template-overridable per product.
"""

from __future__ import annotations

# Per-window (elevated, expanded) magnitude ladder in absolute points.
# ``range < elevated`` = QUIET; ``elevated <= range < expanded`` = ELEVATED;
# ``range >= expanded`` = EXPANDED.
#
# Re-seeded 2026-07-28 (#129 / D118) alongside the price ladder, from GCQ6's own
# 120d RANGE CDF (2026-03-30..07-28) at the same tapered anchors — p85@5m ->
# p63@24h for ``elevated``, p96@5m -> p86.5@24h for ``expanded``. See
# ``price_regime.py`` for why the anchors taper rather than being flat. Kept
# byte-identical to ``config/templates/gc-default.yaml``; the template overwrites
# this dict in place at boot. ``elevated`` exceeds the same window's ``drift``
# rung everywhere, as range >= |displacement| by construction requires.
VOL_REGIME_THRESHOLDS: dict[str, dict[str, float]] = {
    "5m": {"elevated": 9.0, "expanded": 14.0},
    "10m": {"elevated": 12.0, "expanded": 18.0},
    "15m": {"elevated": 14.0, "expanded": 21.0},
    "30m": {"elevated": 18.0, "expanded": 28.0},
    "1h": {"elevated": 25.0, "expanded": 37.0},
    "4h": {"elevated": 46.0, "expanded": 66.0},
    "8h": {"elevated": 63.0, "expanded": 89.0},
    "12h": {"elevated": 77.0, "expanded": 106.0},
    "24h": {"elevated": 112.0, "expanded": 160.0},
}


def classify_vol_regime(range_points: float | None, window_name: str) -> str | None:
    """Classify a window's high-low range into a volatility-regime label.

    Args:
        range_points: ``max(high) - min(low)`` over the window, in points
            (>= 0). ``None`` (range unavailable — no bar coverage) yields
            ``None``.
        window_name: The ladder key (e.g. ``"30m"``). A window absent from
            :data:`VOL_REGIME_THRESHOLDS` (e.g. ``"1m"``) yields ``None``.

    Returns:
        ``"QUIET"`` / ``"ELEVATED"`` / ``"EXPANDED"``, or ``None`` when range
        is absent or the window is not on the ladder. Unsigned — range has no
        direction.
    """
    if range_points is None:
        return None
    thresholds = VOL_REGIME_THRESHOLDS.get(window_name)
    if thresholds is None:
        return None
    if range_points < thresholds["elevated"]:
        return "QUIET"
    if range_points < thresholds["expanded"]:
        return "ELEVATED"
    return "EXPANDED"

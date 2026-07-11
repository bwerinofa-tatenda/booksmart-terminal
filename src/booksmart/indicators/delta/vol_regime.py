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
displacement CDF; 60d minute_bars, 2026-07-11). Config-shaped like
``PRICE_REGIME_THRESHOLDS`` and template-overridable per product.
"""

from __future__ import annotations

# Per-window (elevated, expanded) magnitude ladder in absolute points.
# ``range < elevated`` = QUIET; ``elevated <= range < expanded`` = ELEVATED;
# ``range >= expanded`` = EXPANDED.
VOL_REGIME_THRESHOLDS: dict[str, dict[str, float]] = {
    "5m": {"elevated": 15.0, "expanded": 28.0},
    "10m": {"elevated": 15.0, "expanded": 28.0},
    "15m": {"elevated": 15.0, "expanded": 28.0},
    "30m": {"elevated": 30.0, "expanded": 45.0},
    "1h": {"elevated": 30.0, "expanded": 45.0},
    "4h": {"elevated": 55.0, "expanded": 70.0},
    "8h": {"elevated": 55.0, "expanded": 85.0},
    "12h": {"elevated": 75.0, "expanded": 105.0},
    "24h": {"elevated": 115.0, "expanded": 160.0},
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

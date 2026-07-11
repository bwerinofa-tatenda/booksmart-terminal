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

# Per-window (drift, trend) magnitude ladder in absolute points (Decision 12;
# rebalanced 2026-07-11, 60d percentile-anchored). ``|ret| < drift`` = BALANCED;
# ``drift <= |ret| < trend`` = DRIFT_(UP|DOWN); ``|ret| >= trend`` = TRENDING_(UP|DOWN).
# Full ladder incl. 5m/10m/15m. Trend gap: 2x drift on <=15m (short windows are
# noisier, so TRENDING needs more headroom), 1.5x on 30m-4h, ~1.75x on 8h+ (8h is
# 55/30 = 1.83x on the grid, 12h/24h are exactly 1.75x). Keeps TRENDING ~ the
# empirical ~15-20% trending share while BALANCED > DRIFT > TRENDING frequency
# ordering holds. Grid snap, not the ratio, is the source of truth for each value.
PRICE_REGIME_THRESHOLDS: dict[str, dict[str, float]] = {
    "5m": {"drift": 10.0, "trend": 20.0},
    "10m": {"drift": 10.0, "trend": 20.0},
    "15m": {"drift": 10.0, "trend": 20.0},
    "30m": {"drift": 20.0, "trend": 30.0},
    "1h": {"drift": 20.0, "trend": 30.0},
    "4h": {"drift": 30.0, "trend": 45.0},
    "8h": {"drift": 30.0, "trend": 55.0},
    "12h": {"drift": 40.0, "trend": 70.0},
    "24h": {"drift": 60.0, "trend": 105.0},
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

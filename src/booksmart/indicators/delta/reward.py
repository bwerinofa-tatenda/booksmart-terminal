"""Axis-R: was the aggressor flow in a window rewarded by price?

The single implementation of that question. Three consumers read it and none of
them owns a copy: the signal prompt's ``reward_check`` line
(``ai/prompt_builder.py``), the mech directive's cumulative-delta classifier
(``ai/mech_dimensions.py``), and the terminal's AXIS R column, which reaches it
through the DELTA websocket payload.

It lived in ``ai/prompt_builder.py`` until 2026-08-24 and moved here because the
websocket serializer needs it and must not import the AI layer to get it. This
is also where it belongs: it is a doctrine classifier over the delta payload,
the same shape as ``price_regime`` and ``vol_regime`` next door, whose
``VOL_REGIME_THRESHOLDS`` is configured per product by exactly the mechanism
below.

**Import the floor dicts, never copy them.** They are rewritten IN PLACE per
product by ``products.templates.configure_reward_floors``, so a copy taken at
import time freezes gold's defaults into whichever product loads next. The
values here are gold's; ES and NQ carry their own, re-seeded on measured p95 in
D262.
"""

from __future__ import annotations

from dataclasses import dataclass

# Axis-R (reward) floors for the deterministic per-TF reward_check line. A
# timeframe contributes a verdict only when its absolute delta clears its delta
# floor AND returns are available; REWARDED additionally requires delta and
# returns_points to share sign with the returns magnitude at or above that TF's
# REWARD_RETURNS_FLOOR_POINTS entry.
# Re-anchored to the 2026-06-11 absorption spec (5m=200 delta / 5pt; 10m doubles);
# 15m+ preserve the prior table's ratios relative to the 10m entry for both floors.
REWARD_DELTA_FLOOR = {"5m": 200, "10m": 400, "15m": 500, "30m": 600, "1h": 800,
                      "4h": 1600, "8h": 1600}
REWARD_RETURNS_FLOOR_POINTS = {"5m": 5.0, "10m": 10.0, "15m": 12.5, "30m": 15.0,
                               "1h": 20.0, "4h": 40.0, "8h": 40.0}


@dataclass(frozen=True)
class AxisR:
    """One timeframe's reward verdict.

    ``verdict`` is one of:

    REWARDED
        Delta and returns share a sign and the move cleared the timeframe's
        returns floor. The aggressors were right and price paid them.
    UNREWARDED
        Same sign, but the move is under the returns floor, or the window is
        exactly flat. The aggressors are right so far and price has not paid
        yet.
    DIVERGENT
        Opposite signs. Price moved against the one-sided flow, which is the
        absorption or exhaustion read.
    FLAT
        The window nets exactly zero, so there is no aggressor side to be right
        or wrong and ``side`` is None. Rare: 0.15% to 0.33% of samples over the
        14 days to 2026-08-24, measured per product in
        ``docs/market-dynamics-ledger.md`` section 8.12.

    ``below_floor`` is whether ``abs(delta)`` fell short of the timeframe's
    delta floor. It is NOT a reason to withhold the verdict. The floor is the
    p95 of ``abs(net delta)`` (``docs/es-calibration-plan.md:238``), so it
    answers whether the reading is big enough to trade, not whether it is true.
    The prompt line does drop these rows, because a prompt has a budget; the
    terminal renders them dimmed.
    """

    verdict: str
    side: str | None
    below_floor: bool


def axis_r_verdict(timeframe: str, tf: dict) -> AxisR | None:
    """Classify one timeframe's delta row, or None when it cannot be read.

    None means the axis is unevaluable rather than neutral, and the four causes
    are: the timeframe carries no floor entry, the window is under half filled
    (the tracker reports fill as a 0.0 to 1.0 fraction, so the spec's "50% fill"
    is 0.5), returns are missing, or delta is missing. A caller must never
    coerce any of those to zero.
    """
    floor = REWARD_DELTA_FLOOR.get(timeframe)
    returns_floor = REWARD_RETURNS_FLOOR_POINTS.get(timeframe)
    if floor is None or returns_floor is None:
        return None
    fill = tf.get("window_fill_pct")
    if fill is None or fill < 0.5:
        return None
    returns_points = tf.get("returns_points")
    if returns_points is None:
        return None
    delta = tf.get("delta")
    if delta is None:
        return None

    below_floor = abs(delta) < floor
    if delta == 0:
        return AxisR("FLAT", None, below_floor)

    side = "BUY" if delta > 0 else "SELL"
    same_sign = (delta > 0 and returns_points > 0) or (
        delta < 0 and returns_points < 0
    )
    opposite_sign = (delta > 0 and returns_points < 0) or (
        delta < 0 and returns_points > 0
    )
    if same_sign and abs(returns_points) >= returns_floor:
        return AxisR("REWARDED", side, below_floor)
    if opposite_sign:
        return AxisR("DIVERGENT", side, below_floor)
    # Same sign below the returns floor, or exactly flat returns.
    return AxisR("UNREWARDED", side, below_floor)

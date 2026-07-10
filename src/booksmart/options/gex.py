"""Shared gamma exposure (GEX) helper.

Standard dollar-gamma per 1 percent move: calls positive, puts negative.
"""

from __future__ import annotations

from ..products.gc import GC


def strike_gex(
    gamma: float | None,
    contracts: int | None,
    spot: float,
    multiplier: int = GC.contract_multiplier,
    is_call: bool = True,
) -> float:
    """Return dollar-gamma exposure for one strike per 1 percent move.

    Calls are positive, puts are negative.
    """
    value = (gamma or 0.0) * (contracts or 0) * multiplier * spot**2 * 0.01
    return value if is_call else -value

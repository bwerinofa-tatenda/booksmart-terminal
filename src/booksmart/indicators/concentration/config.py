from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ConcentrationConfig:
    """Configuration for meta-order burst clustering and concentration metrics.

    Defaults are heuristic and intended to be tuned later against live data.
    """

    burst_timeout_seconds: float = 5.0
    price_tolerance_ticks: int = 2
    tick_size: float = 0.10
    window_seconds: float = 300.0
    # Minimum in-window directional volume before HHI is trusted (GC floor,
    # tunable). Below it, concentration()/top_share() return 0.0, which callers
    # treat as insufficient data and skip. A single large burst whose volume
    # meets this floor is still legitimately concentrated (HHI ~= 1.0).
    min_window_volume: int = 50
    # Opt-in burst-continuation flags (defaults preserve current behavior).
    # price_anchor "first" compares price drift to the burst's first price;
    # "last" compares to the most recent extend, so a gradual same-side walk
    # (each step within tolerance) stays one burst while a gap jump still breaks.
    price_anchor: str = "first"
    # close_on_opposite True closes a same-side open burst on any opposite-side
    # trade; False lets each side's burst be bounded solely by its own timeout
    # and price anchor (both sides may hold open bursts simultaneously).
    close_on_opposite: bool = True

    def __post_init__(self) -> None:
        if self.burst_timeout_seconds <= 0:
            raise ValueError("burst_timeout_seconds must be positive")
        if self.price_tolerance_ticks < 0:
            raise ValueError("price_tolerance_ticks must be non-negative")
        if self.tick_size <= 0:
            raise ValueError("tick_size must be positive")
        if self.window_seconds <= 0:
            raise ValueError("window_seconds must be positive")
        if self.min_window_volume < 1:
            raise ValueError("min_window_volume must be at least 1")
        if self.price_anchor not in {"first", "last"}:
            raise ValueError('price_anchor must be "first" or "last"')

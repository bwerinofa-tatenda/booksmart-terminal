"""Volume profile indicator configuration."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class VolumeProfileConfig:
    """Parameters for volume profile analytics (POC, Value Area, HVN).

    Defaults are gold-tuned and intentionally shippable. The price bin grid is
    shared with the liquidity key-level buckets (see VolumeProfileTracker), so
    no bin-width parameter lives here.
    """

    value_area_pct: float = 0.70
    max_hvns: int = 9
    hvn_prominence_pct: float = 0.25
    lvn_max_pct: float = 0.40
    naked_poc_lookback_sessions: int = 10
    developing_va_enabled: bool = False
    developing_window_minutes: int = 120
    developing_slice_minutes: int = 30
    developing_min_coverage_minutes: int = 30

    @classmethod
    def for_gold(cls) -> "VolumeProfileConfig":
        return cls()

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
    # Participation floor for the SETTLED profile. compute_value_area expands
    # from the POC across OCCUPIED bins, so with K of them the 70% boundary can
    # take at most K distinct values; below the floor the band is not an
    # estimate and get_state publishes None rather than a number nobody can
    # read as provisional. Per product, because the bin grid is per product
    # (ES 4.00, GC 2.00, NQ 15.00): ES 5, GC 8, NQ 6. This default is the GC
    # value, which the golden fixture pins equal to gc-default.yaml.
    min_occupied_bins: int = 8

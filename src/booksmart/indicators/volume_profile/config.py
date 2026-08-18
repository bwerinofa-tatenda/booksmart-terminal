"""Volume profile indicator configuration."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class VolumeProfileConfig:
    """Parameters for volume profile analytics (POC, Value Area, HVN).

    Defaults are gold-tuned and intentionally shippable.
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
    # (ES 1.00, GC 1.00, NQ 5.00): ES 20, GC 16, NQ 18. This default is the GC
    # value, which the golden fixture pins equal to gc-default.yaml.
    #
    # It counts BINS, so it moves with cluster_ticks below or the floor starts
    # biting at a different amount of range. D268 halved GC's width and doubled
    # this, leaving the product at the same 160 ticks it bound at before.
    min_occupied_bins: int = 16
    # Bin width for the profile, in ticks. GC's own value, pinned equal to
    # gc-default.yaml by the golden fixture; ES is 4 and NQ 20 in their own
    # templates. Naming a width here rather than borrowing the liquidity
    # heatmap's key-level clustering grid, which is where it came from for the
    # whole of this indicator's life, buys two things: a display grid finer than
    # a key-level bucket wants to be, and independence from the runtime
    # write-back, since a bucket width typed into the Telegram key-levels thread
    # reaches set_cluster_ticks and would otherwise clear the session's bins
    # mid-session.
    #
    # None still means borrow, and that is the only way to ask for it now that
    # the default is a real width. No shipped template does; from_heatmap_config
    # builds it explicitly when handed no config at all, which is the one place
    # a borrow is still the honest answer. The TICK SIZE is never set here; that
    # is an instrument fact and stays the heatmap's.
    cluster_ticks: int | None = 10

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
    # Q-VP.1's acceptance prior: consecutive minute closes outside the value
    # edge, plus volume built outside it over those same minutes. Both are
    # required. These are STATED priors rather than measurements, and DE-7 fits
    # them from replay; the event carries them so the log the fit reads records
    # which numbers produced it.
    #
    # The values are borrowed from LevelReactionMonitor's own acceptance gate
    # (120 s and 150 contracts) expressed in these units, because that is the
    # only anchor for this quantity anywhere in the stack. Borrowed is not
    # measured: two closes and 150 contracts is where the fit STARTS. VP.1 also
    # rules that the reaction machine keeps its gate for the S-patterns, so
    # these two are separate numbers that happen to agree today and are free to
    # diverge once either is fitted.
    acceptance_min_closes: int = 2
    acceptance_min_volume: int = 150
    # F8a, 2026-08-21, reversing T16/D202. On in all three shipped templates by
    # operator ruling, and this default moves WITH gc-default.yaml because the
    # golden fixture renders the two into one key: the same pairing that holds
    # min_occupied_bins and cluster_ticks below, so a GC production value is
    # changed in both places or in neither.
    #
    # This is not only the prompt's input. Construction registers
    # developing_poc/vah/val as level candidates and _recipe_stops reads
    # required_stop off every candidate it offers, so turning this on moves the
    # stop a trader acts on. It does NOT change the mech directive:
    # classify_volume_profile still DEFERs, only its failure_class moves.
    developing_va_enabled: bool = True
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
    # this, taking the span it binds at from 140 ticks to 150.
    #
    # Two things that sentence used to get wrong, and both are corrected rather
    # than dropped because each one bounds how far it can be trusted. n bins
    # span (n-1) widths, not n, so the old and new floors are 7 x 20 and 15 x 10
    # and the equivalence is close rather than exact. And this is a SET
    # CARDINALITY, so it only describes a span at all while occupancy is
    # contiguous; a sparse tape would need more range to reach the same count,
    # and the finer the grid the more that bites. Measured on nine sessions
    # across the three products, the refined bin count lands within two bins of
    # the fully contiguous prediction every time and hits it exactly on three,
    # so the approximation holds on this tape. D272.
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

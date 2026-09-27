"""UOA detection configuration and thresholds."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class VolumeThresholds:
    """Volume spike detection thresholds.

    Attributes:
        low_multiplier: Volume >= ADV * this = LOW severity (default 1.5x)
        medium_multiplier: Volume >= ADV * this = MEDIUM severity (default 9x)
        high_multiplier: Volume >= ADV * this = HIGH severity (default 25x)
        extreme_multiplier: Volume >= ADV * this = EXTREME severity (default 40x)
    """

    # TODO: these volume multipliers depend heavily on ADV quality. With seeded or
    # partial-chain ADV, 1.5x can create noise and 25x/40x may just flag bad baselines.
    # NOTE: when the snapshot adapter feeds detection, these multipliers apply to its
    # per-interval (average per-snapshot) volume-delta baseline, so they are per-interval
    # multiples. True daily-ADV multiples require the trade-fed detector (Phase 2).
    low_multiplier: float = 1.5
    medium_multiplier: float = 9.0
    high_multiplier: float = 25.0
    extreme_multiplier: float = 40.0


@dataclass
class BlockTradeThresholds:
    """Block trade detection thresholds.

    Block detection is premium-only: a trade qualifies on execution premium
    alone (price * size * 100), with no contract-count leg.

    Attributes:
        min_premium_usd: Minimum premium in USD for block trade (default $500,000)
        extreme_premium_usd: Premium >= this = EXTREME severity (default $10,000,000)
    """

    # TODO: premium thresholds are static across expiry/moneyness. The $500k floor may be
    # too high for some GC option expiries and too low during macro weeks. Calibrate by
    # expiry bucket and actual live print premium.
    min_premium_usd: float = 500_000.0
    extreme_premium_usd: float = 10_000_000.0


@dataclass
class ShortDatedThresholds:
    """Short-dated OTM detection thresholds.

    Attributes:
        max_dte: Maximum days to expiration for short-dated (default 2)
        max_delta: Maximum absolute delta for OTM classification (default 0.30)
        min_contracts: Minimum trade size for short-dated OTM detection (default 10)
        medium_premium_usd: Premium at or above which severity is MEDIUM
        high_premium_usd: Premium at or above which severity is HIGH
        extreme_premium_usd: Premium at or above which severity is EXTREME
    """

    # TODO: max_dte=2 is an extremely short-term detector. Decide if the project also
    # needs 3-10 DTE positioning flow for session/day-ahead context.
    max_dte: int = 2
    max_delta: float = 0.30
    min_contracts: int = 10
    # GC's own measured 30-day premium distribution (D-B5a). ES and NQ trade far
    # smaller option premiums and override all three in their templates.
    medium_premium_usd: float = 5_000.0
    high_premium_usd: float = 25_000.0
    extreme_premium_usd: float = 75_000.0


@dataclass
class SkewThresholds:
    """Skew shift detection thresholds.

    Attributes:
        deviation_pct: Minimum deviation from 5-day avg to trigger (default 20%)
        lookback_days: Days for baseline calculation (default 5)
    """

    # TODO: 5-day skew baseline may be unstable when chain coverage is partial or rolls.
    # Consider a longer baseline with expiry-normalized 25-delta selection.
    deviation_pct: float = 0.20
    lookback_days: int = 5


@dataclass
class MoneynessThresholds:
    """Moneyness classification thresholds.

    Attributes:
        atm_delta_min: Minimum delta for ATM (default 0.40)
        atm_delta_max: Maximum delta for ATM (default 0.60)
    """

    # TODO: moneyness by delta is reasonable, but depends on computed greeks quality.
    # If greeks are estimated from Black-Scholes/Black-76, validate these cutoffs.
    atm_delta_min: float = 0.40
    atm_delta_max: float = 0.60


@dataclass
class UOAConfig:
    """Complete UOA detection configuration.

    Attributes:
        volume_oi_ratio_threshold: Min volume/OI ratio for unusual (default 2.0)
        volume: Volume spike thresholds
        block: Block trade thresholds
        short_dated: Short-dated OTM thresholds
        skew: Skew shift thresholds
        moneyness: Moneyness classification thresholds
        top_events_limit: Max events to keep in summary (default 10)
    """

    volume_oi_ratio_threshold: float = 2.0
    volume: VolumeThresholds = field(default_factory=VolumeThresholds)
    block: BlockTradeThresholds = field(default_factory=BlockTradeThresholds)
    short_dated: ShortDatedThresholds = field(default_factory=ShortDatedThresholds)
    skew: SkewThresholds = field(default_factory=SkewThresholds)
    moneyness: MoneynessThresholds = field(default_factory=MoneynessThresholds)
    top_events_limit: int = 10


# Default configuration instance
DEFAULT_UOA_CONFIG = UOAConfig()


# ── Hardcoded ADV Seeds ─────────────────────────────────────────────────────
#
# IMPORTANT: These are hardcoded fallback values used until rolling 5-day
# baselines are established.  They are NOT dynamically fetched.
#
# Futures ADV:
#   GC futures average ~200,000 contracts/day (source: CME Group, as of
#   early 2026).  This value is used for the rolling-ADV bootstrap only;
#   after 5 trading days the system switches to its own recorded volumes.
#
# Options ADV:
#   There is no free, reliable source for per-strike GC options ADV.
#   The value below is a rough estimate based on total GC options volume
#   (~50-80k contracts/day across all strikes) divided among the ~10-20
#   most active near-ATM strikes.  Individual strikes typically see
#   200-800 contracts/day.
#
#   >>> This is NOT best practice.  When debugging UOA volume-spike
#   >>> severity, check whether this seed is still realistic.  Replace
#   >>> with a dynamic source (CME DataMine, Barchart API, or similar)
#   >>> when one becomes available.
#
# TODO: Replace hardcoded seeds with a dynamic ADV data source.

FUTURES_ADV_SEED: int = 200_000
"""Hardcoded futures average daily volume seed (contracts/day)."""

OPTIONS_ADV_SEED_PER_STRIKE: int = 500
"""Hardcoded options ADV estimate per active strike (contracts/day).

This is a rough midpoint of the 200-800 range observed for near-ATM
strikes.  Used as the initial ADV baseline until the 5-day rolling
average takes over.  See the note above about limitations.
"""

"""Production UOA calibration.

Single source of truth for the live UOA detection thresholds. main.py passes
``CALIBRATED_UOA_CONFIG`` into ``UOADetector`` at startup; edit this file to
recalibrate. The dataclass defaults in ``config.py`` stay generic.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from .config import (
    BlockTradeThresholds,
    ShortDatedThresholds,
    UOAConfig,
    VolumeThresholds,
)

if TYPE_CHECKING:
    from ...products.templates import UOATemplate

# Calibrated 2026-06-04.
#
# Block trades (premium-only, >= $100k):
#   - The contract-count leg is gone; a block qualifies on execution premium alone.
#   - Severity floor is MEDIUM, so every block alerts.
#   - HIGH >= $500k (5x the min) alerts anytime; EXTREME >= $2M.
#
# Volume multipliers are multiples of per-strike DAILY ADV (daily-ADV semantics).
#   - The trade-fed detector is the sole VOLUME_SPIKE source on the live path.
#   - 5x = MEDIUM = the Telegram alert threshold.
#   - OPTIONS_ADV_SEED_PER_STRIKE=500 is a flat seed that suppresses wing-strike
#     spikes until the rolling 5-day baseline takes over.
#
# Short-dated OTM: <= 2 DTE, |delta| <= 0.30 (or strike/spot fallback), min 10 lots.
#
# NOTE: volume_oi_ratio_threshold is currently unused -- open interest is not
# populated on the live trade path.
CALIBRATED_UOA_CONFIG = UOAConfig(
    volume=VolumeThresholds(
        low_multiplier=2.0,
        medium_multiplier=5.0,
        high_multiplier=10.0,
        extreme_multiplier=20.0,
    ),
    block=BlockTradeThresholds(
        min_premium_usd=100_000.0,
        extreme_premium_usd=2_000_000.0,
    ),
    short_dated=ShortDatedThresholds(
        max_dte=2,
        max_delta=0.30,
        min_contracts=10,
    ),
)


def build_uoa_config(uoa: "UOATemplate | None") -> UOAConfig:
    """Build the ``UOADetector`` config from an ``AnalysisTemplate.uoa`` section.

    ``None`` (a profile whose template carries no ``uoa`` section) returns the
    calibrated GC config, preserving the pre-fix behaviour. When the section is
    present its values drive the detector so ES/NQ resolve their OWN
    block/volume/short-dated thresholds (NQ $150K/$3M, ES its policy) instead of
    silently inheriting GC's ``CALIBRATED_UOA_CONFIG``. Sub-sections the template
    omits fall to the config-dataclass defaults — the same defaults
    ``CALIBRATED_UOA_CONFIG`` leaves in place for skew/moneyness — so a GC
    template (which carries all three tuned sub-sections) rebuilds the calibrated
    values field-for-field.
    """
    if uoa is None:
        return CALIBRATED_UOA_CONFIG
    kwargs: dict = {}
    vm = uoa.volume_adv_multipliers
    if vm:
        kwargs["volume"] = VolumeThresholds(
            low_multiplier=float(vm["low"]),
            medium_multiplier=float(vm["medium"]),
            high_multiplier=float(vm["high"]),
            extreme_multiplier=float(vm["extreme"]),
        )
    bp = uoa.block_premium_usd
    if bp:
        kwargs["block"] = BlockTradeThresholds(
            min_premium_usd=float(bp["min"]),
            extreme_premium_usd=float(bp["extreme"]),
        )
    sd = uoa.short_dated
    if sd:
        defaults = ShortDatedThresholds()
        kwargs["short_dated"] = ShortDatedThresholds(
            max_dte=int(sd["max_dte"]),
            max_delta=float(sd["max_delta"]),
            min_contracts=int(sd["min_contracts"]),
            medium_premium_usd=float(
                sd.get("medium_premium_usd", defaults.medium_premium_usd)
            ),
            high_premium_usd=float(sd.get("high_premium_usd", defaults.high_premium_usd)),
            extreme_premium_usd=float(
                sd.get("extreme_premium_usd", defaults.extreme_premium_usd)
            ),
        )
    return UOAConfig(**kwargs)

"""Production UOA calibration.

Single source of truth for the live UOA detection thresholds. main.py passes
``CALIBRATED_UOA_CONFIG`` into ``UOADetector`` at startup; edit this file to
recalibrate. The dataclass defaults in ``config.py`` stay generic.
"""

from __future__ import annotations

from .config import (
    BlockTradeThresholds,
    ShortDatedThresholds,
    UOAConfig,
    VolumeThresholds,
)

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
#   - GC_OPTIONS_ADV_SEED_PER_STRIKE=500 is a flat seed that suppresses wing-strike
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

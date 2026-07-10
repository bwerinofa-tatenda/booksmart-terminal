"""Unusual Options Activity (UOA) detection module."""

from .calibration import CALIBRATED_UOA_CONFIG, build_uoa_config
from .config import (
    BlockTradeThresholds,
    MoneynessThresholds,
    ShortDatedThresholds,
    SkewThresholds,
    UOAConfig,
    VolumeThresholds,
    DEFAULT_UOA_CONFIG,
    FUTURES_ADV_SEED,
    OPTIONS_ADV_SEED_PER_STRIKE,
)
from .detector import UOADetector
from .signal_provider import RateLimitConfig, UOAAlert, UOASignalProvider
from .summary import FormattedUOASummary, PositioningBias, UOASummaryGenerator
from .types import (
    Moneyness,
    OptionSide,
    OptionTrade,
    Severity,
    TradeSide,
    UOAEvent,
    UOASignalType,
    UOASummary,
)


def __getattr__(name: str):
    """Lazy import for ADV fetcher to avoid aiohttp dependency at import time."""
    if name in ("ADVFetcher", "ADVSource", "HardcodedADVSource"):
        from .adv_fetcher import ADVFetcher, ADVSource, HardcodedADVSource

        _map = {
            "ADVFetcher": ADVFetcher,
            "ADVSource": ADVSource,
            "HardcodedADVSource": HardcodedADVSource,
        }
        return _map[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    # ADV (lazy loaded)
    "ADVFetcher",
    "ADVSource",
    "HardcodedADVSource",
    # Config
    "BlockTradeThresholds",
    "CALIBRATED_UOA_CONFIG",
    "build_uoa_config",
    "FUTURES_ADV_SEED",
    "OPTIONS_ADV_SEED_PER_STRIKE",
    "MoneynessThresholds",
    "ShortDatedThresholds",
    "SkewThresholds",
    "UOAConfig",
    "VolumeThresholds",
    "DEFAULT_UOA_CONFIG",
    # Detector
    "UOADetector",
    # Signal Provider
    "RateLimitConfig",
    "UOAAlert",
    "UOASignalProvider",
    # Summary
    "FormattedUOASummary",
    "PositioningBias",
    "UOASummaryGenerator",
    # Types
    "Moneyness",
    "OptionSide",
    "OptionTrade",
    "Severity",
    "TradeSide",
    "UOAEvent",
    "UOASignalType",
    "UOASummary",
]

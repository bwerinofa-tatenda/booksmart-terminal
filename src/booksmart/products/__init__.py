"""Product specs: typed per-product descriptions + registry."""

from __future__ import annotations

from .base import (
    CboeIndexOptionsSpec,
    EquityIndexOptionSymbology,
    GCOptionSymbology,
    MarketHoursSpec,
    OptionsSpec,
    ProductProse,
    ProductSpec,
    RithmicOptionsSpec,
)
from .es import ES
from .gc import GC
from .nq import NQ
from .profiles import (
    DeliveryConfig,
    FeaturesConfig,
    InstanceConfig,
    ProfileError,
    SessionProfile,
    load_profile,
    load_profile_from_env,
    resolve_delivery_threads,
)
from .registry import (
    get_active_product,
    get_product,
    get_product_by_root,
    get_product_for_symbol,
    register,
)

__all__ = [
    "ProductSpec",
    "ProductProse",
    "MarketHoursSpec",
    "OptionsSpec",
    "RithmicOptionsSpec",
    "CboeIndexOptionsSpec",
    "GCOptionSymbology",
    "EquityIndexOptionSymbology",
    "GC",
    "ES",
    "NQ",
    "get_active_product",
    "get_product",
    "get_product_by_root",
    "get_product_for_symbol",
    "register",
    "SessionProfile",
    "InstanceConfig",
    "DeliveryConfig",
    "FeaturesConfig",
    "ProfileError",
    "load_profile",
    "load_profile_from_env",
    "resolve_delivery_threads",
]

"""Product specs: typed per-product descriptions + registry."""

from __future__ import annotations

from .base import (
    CboeIndexOptionsSpec,
    GCOptionSymbology,
    MarketHoursSpec,
    OptionsSpec,
    ProductSpec,
    RithmicOptionsSpec,
)
from .gc import GC
from .registry import get_product, get_product_by_root, register

__all__ = [
    "ProductSpec",
    "MarketHoursSpec",
    "OptionsSpec",
    "RithmicOptionsSpec",
    "CboeIndexOptionsSpec",
    "GCOptionSymbology",
    "GC",
    "get_product",
    "get_product_by_root",
    "register",
]

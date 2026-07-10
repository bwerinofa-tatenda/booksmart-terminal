"""Product specs: typed per-product descriptions + registry."""

from __future__ import annotations

from .base import ProductSpec
from .gc import GC
from .registry import get_product, get_product_by_root, register

__all__ = [
    "ProductSpec",
    "GC",
    "get_product",
    "get_product_by_root",
    "register",
]

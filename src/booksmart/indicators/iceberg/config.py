"""Dormant iceberg configuration defaults."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class IcebergConfig:
    dt_ns: int = 300_000_000
    min_tranches_synthetic: int = 3
    k_modes_native: int = 3
    km_decimal_precision: int = 50
    synthetic_max_chains: int = 1000
    evaluation_history_limit: int = 50

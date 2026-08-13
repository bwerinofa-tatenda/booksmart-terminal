"""Options engine configuration."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class OptionsEngineConfig:
    symbol: str = ""
    fetch_interval_min: int = 20

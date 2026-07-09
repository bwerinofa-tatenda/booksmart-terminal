"""Configuration for the OHLCV bars suite (env prefix ``BARS_``)."""

from __future__ import annotations

from pydantic_settings import BaseSettings


class BarsSettings(BaseSettings):
    """Settings for the live-bar feed, returns provider, and DB persistence."""

    enabled: bool = True
    nats_url: str = "nats://nats:4222"
    staleness_seconds: float = 180.0
    min_coverage: float = 0.25
    returns_span_floor: float = 0.75
    lookback_hours: int = 16
    persist: bool = True
    heal_gap_seconds: int = 120

    model_config = {"env_prefix": "BARS_"}


def load_bars_config() -> BarsSettings:
    """Load bars settings from the environment."""
    return BarsSettings()

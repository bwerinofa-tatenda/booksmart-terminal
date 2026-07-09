from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LargeTradeConfig:
    threshold_contracts: int = 20
    recent_alert_limit: int = 10
    followthrough_1m_threshold: int = 100
    followthrough_5m_threshold: int = 500
    followthrough_1m_window_seconds: float = 60.0
    followthrough_5m_window_seconds: float = 300.0

    def __post_init__(self) -> None:
        if self.threshold_contracts <= 0:
            raise ValueError("threshold_contracts must be positive")
        if self.recent_alert_limit <= 0:
            raise ValueError("recent_alert_limit must be positive")
        if self.followthrough_1m_threshold <= 0:
            raise ValueError("followthrough_1m_threshold must be positive")
        if self.followthrough_5m_threshold <= 0:
            raise ValueError("followthrough_5m_threshold must be positive")
        if self.followthrough_1m_window_seconds <= 0:
            raise ValueError("followthrough_1m_window_seconds must be positive")
        if self.followthrough_5m_window_seconds <= 0:
            raise ValueError("followthrough_5m_window_seconds must be positive")

    @classmethod
    def for_gold(cls) -> "LargeTradeConfig":
        return cls(
            threshold_contracts=20,
            recent_alert_limit=10,
            followthrough_1m_threshold=100,
            followthrough_5m_threshold=500,
            followthrough_1m_window_seconds=60.0,
            followthrough_5m_window_seconds=300.0,
        )

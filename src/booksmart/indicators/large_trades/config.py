from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LargeTradeConfig:
    threshold_contracts: int = 20
    recent_alert_limit: int = 10
    followthrough_1m_threshold: int = 100
    followthrough_5m_threshold: int = 250  # measured p99, NOT 5x the 1m bar — D130
    followthrough_1m_window_seconds: float = 60.0
    followthrough_5m_window_seconds: float = 300.0
    # The vote's two floors; tasks/large-trades-study-2026-10-07.md measures them.
    study_min_prints: int = 3
    study_lean_share: float = 0.33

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
        if self.study_min_prints <= 0:
            raise ValueError("study_min_prints must be positive")
        if not 0 < self.study_lean_share <= 1:
            raise ValueError("study_lean_share must be above 0 and at most 1")

"""Options engine configuration."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class OptionsEngineConfig:
    oic_email: str = ""
    oic_password: str = ""
    oic_user_id: str = "OIC_test"
    bearer_token: str = ""
    symbol: str = "GLD"
    stock_id: int = 18838
    region_id: int = 1
    fetch_interval_min: int = 20
    schedule_start_utc: str = "14:40"
    schedule_end_utc: str = "22:30"

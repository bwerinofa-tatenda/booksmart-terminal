"""Regenerate the 30m bias on past marks (tasks/bias-replay-brief-2026-10-19.md)."""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")


def cost_usd(usage: dict) -> float:
    raise NotImplementedError


def is_peak(now: datetime) -> bool:
    raise NotImplementedError


def strip_dates(text: str) -> str:
    raise NotImplementedError


def session_date(mark: datetime) -> date:
    raise NotImplementedError


def build_marks(start: datetime, newest: date, oldest: date) -> list[tuple[str, datetime]]:
    raise NotImplementedError


def read_output(path: Path) -> tuple[set[tuple[str, str]], float]:
    raise NotImplementedError


def may_start(spent: float, budget: float, concurrency: int) -> bool:
    raise NotImplementedError

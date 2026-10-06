"""The rows the outlook's fact sheet is built from."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class SheetInputs:
    resolved: Mapping[str, Any]
    bars: list[Mapping[str, Any]]
    book: list[Mapping[str, Any]]
    prints: list[Mapping[str, Any]]

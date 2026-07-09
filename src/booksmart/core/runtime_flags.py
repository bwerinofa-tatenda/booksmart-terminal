"""Mutable runtime flags shared across startup/seeding flows."""

from __future__ import annotations

SEEDING_ACTIVE = False


def is_seeding_active() -> bool:
    return SEEDING_ACTIVE


def set_seeding_active(active: bool) -> None:
    global SEEDING_ACTIVE
    SEEDING_ACTIVE = bool(active)

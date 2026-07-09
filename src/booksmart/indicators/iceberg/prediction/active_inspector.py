"""Read-only wrappers over active native/synthetic detector snapshots."""

from __future__ import annotations

from ..types import NativeInFlightSnapshot, SyntheticInFlightSnapshot


class ActiveIcebergInspector:
    """Exposes detector snapshots without duplicating detector state."""

    def __init__(
        self,
        *,
        native_controller,
        synthetic_controller,
    ) -> None:
        self._native_controller = native_controller
        self._synthetic_controller = synthetic_controller

    def active_natives(self) -> tuple[NativeInFlightSnapshot, ...]:
        return self._native_controller.active_snapshots()

    def active_synthetics(self) -> tuple[SyntheticInFlightSnapshot, ...]:
        return self._synthetic_controller.active_snapshots()

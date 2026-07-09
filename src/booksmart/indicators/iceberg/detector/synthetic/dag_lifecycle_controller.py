"""Lifecycle checks for synthetic DAG components."""

from __future__ import annotations

from dataclasses import dataclass

from .tranche_dag_builder import ComponentState


@dataclass(frozen=True)
class LifecycleDecision:
    complete: bool
    cancelled: bool


class CompletionDetector:
    """Determines when synthetic components become terminal."""

    def __init__(self, *, dt_ns: int) -> None:
        self._dt_ns = dt_ns

    def evaluate(self, component: ComponentState, timestamp_ns: int) -> LifecycleDecision:
        if component.cancelled:
            return LifecycleDecision(complete=False, cancelled=True)

        if component.last_delete_timestamp_ns <= 0:
            return LifecycleDecision(complete=False, cancelled=False)

        complete_at = component.last_delete_timestamp_ns + self._dt_ns
        return LifecycleDecision(
            complete=timestamp_ns > complete_at,
            cancelled=False,
        )

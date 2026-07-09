"""Thread-safe, push-based in-memory metrics registry.

Components across the app call :meth:`record` / :meth:`set_gauge` to push
metrics.  The :class:`MonitoringService` calls :meth:`flush` on each
collection cycle to harvest everything accumulated since the last flush.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(slots=True)
class MetricPoint:
    """A single metric observation."""

    time: datetime
    component: str
    metric_name: str
    value: float
    labels: dict[str, str] = field(default_factory=dict)


class MetricsRegistry:
    """Thread-safe push-based metrics store.

    Usage::

        registry = MetricsRegistry()
        registry.record("feed.last_tick_age_ms", 1240.0)
        registry.record("ai.latency_ms", 850.0, labels={"provider": "claude"})
        registry.set_gauge("feed.connected", 1.0)

        snapshot = registry.flush()   # returns list[MetricPoint], clears counters
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._points: list[MetricPoint] = []
        self._gauges: dict[str, tuple[float, dict[str, str]]] = {}

    # ── Public API ────────────────────────────────────────────────────────

    def record(
        self,
        key: str,
        value: float,
        *,
        labels: dict[str, str] | None = None,
    ) -> None:
        """Record a transient metric (cleared on flush)."""
        component, metric_name = self._split_key(key)
        point = MetricPoint(
            time=datetime.now(timezone.utc),
            component=component,
            metric_name=metric_name,
            value=value,
            labels=labels or {},
        )
        with self._lock:
            self._points.append(point)

    def set_gauge(
        self,
        key: str,
        value: float,
        *,
        labels: dict[str, str] | None = None,
    ) -> None:
        """Set a gauge metric (persists until overwritten)."""
        with self._lock:
            self._gauges[key] = (value, labels or {})

    def flush(self) -> list[MetricPoint]:
        """Return all accumulated points + current gauges, then clear points."""
        now = datetime.now(timezone.utc)
        with self._lock:
            # Drain transient points
            points = list(self._points)
            self._points.clear()

            # Append current gauge values
            for key, (value, labels) in self._gauges.items():
                component, metric_name = self._split_key(key)
                points.append(
                    MetricPoint(
                        time=now,
                        component=component,
                        metric_name=metric_name,
                        value=value,
                        labels=labels,
                    )
                )

        return points

    # ── Internal ──────────────────────────────────────────────────────────

    @staticmethod
    def _split_key(key: str) -> tuple[str, str]:
        """Split ``"feed.last_tick_age_ms"`` → ``("feed", "last_tick_age_ms")``."""
        dot = key.find(".")
        if dot == -1:
            return ("unknown", key)
        return (key[:dot], key[dot + 1 :])

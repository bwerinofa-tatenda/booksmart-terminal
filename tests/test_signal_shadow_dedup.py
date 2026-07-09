"""Unit tests for the shadow-loop plain cooldown helper."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.main import _shadow_should_suppress


_NOW = datetime(2026, 6, 18, 14, 0, tzinfo=timezone.utc)


def _suppress(sig_type, confidence, emissions, *, window=30) -> bool:
    return _shadow_should_suppress(sig_type, confidence, _NOW, emissions, window)


def test_no_signal_type_never_suppressed():
    assert _suppress("NO_SIGNAL", "LOW", [(_NOW, "LONG", "HIGH")]) is False


def test_same_direction_same_tier_inside_window_is_suppressed():
    emissions = [(_NOW - timedelta(minutes=2), "LONG", "MEDIUM")]
    assert _suppress("LONG", "MEDIUM", emissions) is True


def test_same_direction_lower_tier_inside_window_is_suppressed():
    emissions = [(_NOW - timedelta(minutes=2), "SHORT", "HIGH")]
    assert _suppress("SHORT", "LOW", emissions) is True


def test_direction_flip_always_emits():
    emissions = [(_NOW - timedelta(minutes=2), "SHORT", "HIGH")]
    assert _suppress("LONG", "LOW", emissions) is False


def test_tier_escalation_always_emits():
    emissions = [(_NOW - timedelta(minutes=2), "LONG", "LOW")]
    assert _suppress("LONG", "MEDIUM", emissions) is False


def test_same_direction_emits_after_window():
    emissions = [(_NOW - timedelta(minutes=30), "LONG", "HIGH")]
    assert _suppress("LONG", "LOW", emissions) is False


def test_only_latest_directional_emit_is_the_anchor():
    emissions = [
        (_NOW - timedelta(minutes=4), "LONG", "HIGH"),
        (_NOW - timedelta(minutes=2), "SHORT", "LOW"),
    ]
    assert _suppress("LONG", "LOW", emissions) is False

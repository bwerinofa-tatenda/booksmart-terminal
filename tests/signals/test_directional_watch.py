"""Tests for ``BiasStatusTracker.current_directional_watch`` — the read-only
``DirectionalWatch`` projection of the standing SQUEEZE-archetype watch that
P1 (ARMED_SETUP) and P2 (HuntDirective) consume (Phase 0 / CC1).

The projection is a pure read over the same ``_squeeze_watch_*`` state exercised
by ``tests/test_bias_tracker_stateful.py``; here we assert the projection's
arm / TTL-expiry / opposing-disarm / carry semantics directly. ``evaluate``
takes an injectable ``now`` (UTC) so TTL is deterministic, and each distinct
``regime`` yields a distinct directive ``raw`` (a "new directive").
"""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.signals.bias_tracker import (
    SQUEEZE_WATCH_TTL_MINUTES,
    BiasStatusTracker,
    DirectionalWatch,
    ParsedBrief,
    parse_brief_directive,
)

_T0 = datetime(2026, 6, 11, 12, 0, 0, tzinfo=timezone.utc)
_INV = "PRICE_CLOSE:BELOW@3300"
_ALT = "bias: SHORT; p: 0.30; activation: PRICE_CLOSE:ABOVE@3320"


def _ctx(price: float) -> dict:
    return {"delta": {"last_price": price}}


def _squeeze_directive(squeeze: str, *, regime: str = "CONTINUATION") -> ParsedBrief:
    parsed = parse_brief_directive(
        "<brief_directive>\n"
        f"regime: {regime}\n"
        "bias: LONG\n"
        "conviction: STRONG\n"
        "primary_p: 0.62\n"
        "dimensions_aligned: 3\n"
        f"invalidation: {_INV}\n"
        f"squeeze_watch: {squeeze}\n"
        "alternatives:\n"
        f"- {_ALT}\n"
        "</brief_directive>"
    )
    assert parsed is not None and parsed.malformed is False
    return parsed


# ── arm ─────────────────────────────────────────────────────────────────────


def test_arming_long_projects_directional_watch():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    parsed = _squeeze_directive("LONG")
    tracker.evaluate(parsed, _ctx(3310.0), now=_T0)  # prime + arm LONG

    watch = tracker.current_directional_watch(now=_T0)
    assert isinstance(watch, DirectionalWatch)
    assert watch.direction == "LONG"
    assert watch.armed_at == _T0
    assert watch.source_trigger  # non-empty verbatim directive text
    assert watch.source_trigger == parsed.raw
    assert watch.ttl == SQUEEZE_WATCH_TTL_MINUTES == 180


def test_arming_short_projects_short_direction():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    tracker.evaluate(_squeeze_directive("SHORT"), _ctx(3310.0), now=_T0)
    watch = tracker.current_directional_watch(now=_T0)
    assert watch is not None
    assert watch.direction == "SHORT"


def test_projection_is_frozen():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    tracker.evaluate(_squeeze_directive("LONG"), _ctx(3310.0), now=_T0)
    watch = tracker.current_directional_watch(now=_T0)
    assert watch is not None
    with pytest.raises(FrozenInstanceError):
        watch.direction = "SHORT"  # type: ignore[misc]


# ── unarmed ─────────────────────────────────────────────────────────────────


def test_no_watch_ever_armed_returns_none():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    tracker.evaluate(_squeeze_directive("NONE"), _ctx(3310.0), now=_T0)
    assert tracker.current_directional_watch(now=_T0) is None


def test_fresh_tracker_returns_none():
    assert BiasStatusTracker(confirmation_cycles=1).current_directional_watch(now=_T0) is None


# ── TTL expiry ──────────────────────────────────────────────────────────────


def test_at_exactly_ttl_still_armed():
    # Strict greater-than: a watch sitting at exactly the TTL is still live
    # (parity with orchestrator._current_squeeze_watch and _with_squeeze_exposure).
    tracker = BiasStatusTracker(confirmation_cycles=1)
    tracker.evaluate(_squeeze_directive("LONG"), _ctx(3310.0), now=_T0)
    at_ttl = _T0 + timedelta(minutes=SQUEEZE_WATCH_TTL_MINUTES)
    watch = tracker.current_directional_watch(now=at_ttl)
    assert watch is not None
    assert watch.direction == "LONG"


def test_past_ttl_returns_none():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    tracker.evaluate(_squeeze_directive("LONG"), _ctx(3310.0), now=_T0)
    past_ttl = _T0 + timedelta(minutes=SQUEEZE_WATCH_TTL_MINUTES + 1)
    assert tracker.current_directional_watch(now=past_ttl) is None


def test_projection_is_read_only_does_not_disarm():
    # A past-TTL read returns None WITHOUT mutating state (unlike evaluate, which
    # owns the actual disarm) — a subsequent in-TTL read still sees the watch.
    tracker = BiasStatusTracker(confirmation_cycles=1)
    tracker.evaluate(_squeeze_directive("LONG"), _ctx(3310.0), now=_T0)
    assert tracker.current_directional_watch(now=_T0 + timedelta(minutes=181)) is None
    still = tracker.current_directional_watch(now=_T0 + timedelta(minutes=30))
    assert still is not None and still.direction == "LONG"
    assert still.armed_at == _T0  # armed_at untouched by the read


# ── opposing confirmed flip ─────────────────────────────────────────────────


def test_opposing_confirmed_flip_projects_none():
    tracker = BiasStatusTracker(confirmation_cycles=2)
    parsed = _squeeze_directive("LONG")
    tracker.evaluate(parsed, _ctx(3310.0), now=_T0)  # arm LONG, prime
    tracker.evaluate(parsed, _ctx(3330.0), now=_T0 + timedelta(minutes=1))  # streak 1
    flipped = tracker.evaluate(parsed, _ctx(3330.0), now=_T0 + timedelta(minutes=2))
    assert flipped.status == "FLIPPED" and flipped.new_bias == "SHORT"
    # evaluate() disarmed the opposing watch, so the projection is gone.
    assert tracker.current_directional_watch(now=_T0 + timedelta(minutes=2)) is None


def test_same_direction_confirmed_flip_keeps_projection():
    # Only OPPOSING flips disarm; a same-direction confirmed flip leaves the
    # watch armed, so the projection survives.
    tracker = BiasStatusTracker(confirmation_cycles=2)
    parsed = _squeeze_directive("SHORT")
    tracker.evaluate(parsed, _ctx(3310.0), now=_T0)  # arm SHORT, prime
    tracker.evaluate(parsed, _ctx(3330.0), now=_T0 + timedelta(minutes=1))  # streak 1
    flipped = tracker.evaluate(parsed, _ctx(3330.0), now=_T0 + timedelta(minutes=2))
    assert flipped.status == "FLIPPED" and flipped.new_bias == "SHORT"
    watch = tracker.current_directional_watch(now=_T0 + timedelta(minutes=2))
    assert watch is not None and watch.direction == "SHORT"


# ── explicit NONE-while-armed carries forward ───────────────────────────────


def test_explicit_none_while_armed_still_projects():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    armed = _squeeze_directive("LONG")
    tracker.evaluate(armed, _ctx(3310.0), now=_T0)  # arm LONG at T0

    # A NEW directive (distinct raw) carrying NONE arrives 10 min later: the watch
    # carries forward, armed_at unchanged, so the projection is still LONG @ T0.
    carry = _squeeze_directive("NONE", regime="REVERSAL")
    assert carry.raw != armed.raw
    tracker.evaluate(carry, _ctx(3310.0), now=_T0 + timedelta(minutes=10))
    watch = tracker.current_directional_watch(now=_T0 + timedelta(minutes=10))
    assert watch is not None
    assert watch.direction == "LONG"
    assert watch.armed_at == _T0  # carry did NOT refresh armed_at


def test_opposite_rearm_reprojects_new_direction():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    tracker.evaluate(_squeeze_directive("LONG"), _ctx(3310.0), now=_T0)  # arm LONG

    rearm = _squeeze_directive("SHORT", regime="REVERSAL")
    tracker.evaluate(rearm, _ctx(3310.0), now=_T0 + timedelta(minutes=5))
    watch = tracker.current_directional_watch(now=_T0 + timedelta(minutes=5))
    assert watch is not None
    assert watch.direction == "SHORT"
    assert watch.armed_at == _T0 + timedelta(minutes=5)  # re-armed at the new time


# ── episode_at (P1 dedup key) ────────────────────────────────────────────────


def test_episode_at_populated_on_arm():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    tracker.evaluate(_squeeze_directive("LONG"), _ctx(3310.0), now=_T0)
    watch = tracker.current_directional_watch(now=_T0)
    assert watch is not None
    assert watch.episode_at == _T0  # first-arm episode marker


def test_episode_at_stable_across_same_direction_rearm():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    tracker.evaluate(_squeeze_directive("LONG"), _ctx(3310.0), now=_T0)  # arm at T0
    later = _T0 + timedelta(minutes=50)
    # A distinct-raw directive re-states LONG 50 min later: armed_at refreshes but
    # episode_at (the arm-EPISODE marker) is stable — one continuing episode.
    tracker.evaluate(_squeeze_directive("LONG", regime="REVERSAL"), _ctx(3310.0), now=later)
    watch = tracker.current_directional_watch(now=later)
    assert watch is not None
    assert watch.armed_at == later      # TTL clock refreshed
    assert watch.episode_at == _T0      # episode unchanged


def test_episode_at_moves_on_direction_flip():
    tracker = BiasStatusTracker(confirmation_cycles=1)
    tracker.evaluate(_squeeze_directive("LONG"), _ctx(3310.0), now=_T0)  # arm LONG
    flip_at = _T0 + timedelta(minutes=5)
    tracker.evaluate(_squeeze_directive("SHORT", regime="REVERSAL"), _ctx(3310.0), now=flip_at)
    watch = tracker.current_directional_watch(now=flip_at)
    assert watch is not None
    assert watch.direction == "SHORT"
    assert watch.episode_at == flip_at  # new episode on flip

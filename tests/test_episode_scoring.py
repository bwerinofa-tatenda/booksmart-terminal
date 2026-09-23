"""Characterisation pins for score_all in scripts/score_episode_followthrough."""

from __future__ import annotations

from datetime import datetime, timedelta

import pytest

from booksmart.research.episode_outcomes import Bar, t3_distance
from scripts.score_episode_followthrough import score_all
from scripts.score_episode_outcomes import Episode

START = datetime(2026, 9, 21, 13, 0)
GC = "GCZ6"
HORIZON = timedelta(minutes=15)
NEIGHBOURHOOD = timedelta(minutes=60)
SERIES_MINUTES = 220


def _make_bars(instrument: str, start: datetime, count: int) -> list[Bar]:
    base = 100.0 if instrument.startswith("GC") else 50.0
    return [
        Bar(
            at=start + timedelta(minutes=i),
            high=base + 1.0,
            low=base - 1.0,
            close=base + 0.5,
        )
        for i in range(count)
    ]


def _episode(
    resolved_at: datetime,
    verdict: str = "PROMOTED",
    instrument: str = GC,
    episode_id: int = 1,
) -> Episode:
    return Episode(
        id=episode_id,
        episode_type="sweep",
        instrument=instrument,
        side="LONG",
        verdict=verdict,
        resolved_at=resolved_at,
        session_bucket="RTH",
        confirmed_regime=None,
    )


def test_promoted_episode_with_complete_forward_window_is_scored():
    bars = {GC: _make_bars(GC, START, SERIES_MINUTES)}
    episode = _episode(START + timedelta(minutes=100))

    rows = score_all([episode], bars, HORIZON, NEIGHBOURHOOD)

    assert len(rows) == 1
    assert rows[0].episode is episode
    t3 = t3_distance(GC)
    assert rows[0].own.range_ == pytest.approx(2.0 / t3)
    assert rows[0].own.mfe == pytest.approx(0.5 / t3)
    assert rows[0].own.mae == pytest.approx(1.5 / t3)
    assert rows[0].local.range_ == pytest.approx(2.0 / t3)
    assert rows[0].local.mfe == pytest.approx(0.5 / t3)
    assert rows[0].local.mae == pytest.approx(1.5 / t3)


def test_episode_with_verdict_other_than_promoted_is_dropped():
    bars = {GC: _make_bars(GC, START, SERIES_MINUTES)}
    resolved_at = START + timedelta(minutes=100)
    deferred = _episode(resolved_at, verdict="DEFERRED", episode_id=1)
    promoted = _episode(resolved_at, episode_id=2)

    rows = score_all([deferred, promoted], bars, HORIZON, NEIGHBOURHOOD)

    assert len(rows) == 1
    assert rows[0].episode is promoted


def test_episode_whose_instrument_has_no_bar_series_is_dropped():
    bars = {"GCH7": _make_bars("GCH7", START, SERIES_MINUTES)}

    rows = score_all(
        [_episode(START + timedelta(minutes=100))], bars, HORIZON, NEIGHBOURHOOD
    )

    assert rows == []


def test_episode_too_near_series_end_for_complete_window_is_dropped():
    bars = {GC: _make_bars(GC, START, SERIES_MINUTES)}
    resolved_at = START + timedelta(minutes=SERIES_MINUTES - 5)
    episode = _episode(resolved_at)

    rows = score_all([episode], bars, HORIZON, NEIGHBOURHOOD)

    assert rows == []

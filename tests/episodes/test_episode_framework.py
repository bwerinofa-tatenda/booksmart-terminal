"""The episode framework: phase transitions and the terminal verdict (P2.1).

The episode layer generalizes `LevelReactionMonitor` rather than competing with
it (locked decision 2, LIQ.4): tracked state per level, phase transitions,
terminal verdicts, more patterns. The monitor is NOT modified and keeps
producing S1-S6.

Two properties here are load-bearing, and both come from documents rather than
from taste.

**Every verdict produces a row, not only the promoted one.** Locked decision 3
is that every fit named in a DE row (DE-2, DE-5, DE-7, DE-8) must be computable
from the episode log alone. A base rate is a ratio, so a log holding only the
episodes that worked cannot produce one. Invalidated and expired candidates are
the denominator.

**The session bucket is stamped from the episode's own timestamp.** The replay
harness is the load-bearing validation asset (5.4), and
`KillzoneScheduler.get_current_session` reads the wall clock, so a fixture
replayed at any other hour would stamp the replaying machine's session onto
tape from a different one. That would corrupt the very per-session-bucket fits
DE-9 exists to produce.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.episodes.base import (
    EpisodeCandidate,
    EpisodeDetector,
    EpisodeVerdict,
)

# 02:30 UTC is inside ASIA (00:00-07:00). Chosen so the bucket is wrong under
# every other session if the wall clock is ever consulted instead.
_OPENED = datetime(2026, 4, 14, 2, 30, 0, tzinfo=timezone.utc)


class _Reclaim(EpisodeDetector):
    """The smallest concrete detector: phase names are the pattern's own."""

    episode_type = "STOP_RUN_RECLAIM"


def _open(**kwargs) -> EpisodeCandidate:
    params = {
        "instrument": "GCM6",
        "side": "LONG",
        "level_price": 3408.0,
        "at": _OPENED,
        "phase": "ARMED",
        "instant_regime": "LONG",
        "confirmed_regime": "NEUTRAL",
        "priors": {"reclaim_window_s": 120, "min_sweep_depth": 150},
    }
    params.update(kwargs)
    return _Reclaim().open_candidate(**params)


# -- the log has to carry its own denominators -------------------------------


@pytest.mark.parametrize(
    "verdict",
    [EpisodeVerdict.PROMOTED, EpisodeVerdict.INVALIDATED, EpisodeVerdict.EXPIRED],
)
def test_every_verdict_produces_an_episode_row(verdict):
    """The arm that decides the shape of the whole layer. A log of successes
    alone has no denominator, so DE-2, DE-5 and DE-7 could not be fitted from
    it, and locked decision 3 requires that they can."""
    candidate = _open()
    detector = _Reclaim()
    event = detector.resolve(candidate, verdict, at=_OPENED + timedelta(seconds=90))
    assert event is not None
    assert event.verdict == verdict
    assert event.episode_type == "STOP_RUN_RECLAIM"


def test_the_verdict_travels_on_the_row_rather_than_being_implied():
    """Three terminal states have to stay distinguishable in the log: promoted
    is the numerator, invalidated is a rule saying no, and expired is the
    pattern's own deadline passing. Collapsing the last two would hide which
    prior needs moving."""
    detector = _Reclaim()
    rows = [
        detector.resolve(_open(), v, at=_OPENED + timedelta(seconds=90))
        for v in (
            EpisodeVerdict.PROMOTED,
            EpisodeVerdict.INVALIDATED,
            EpisodeVerdict.EXPIRED,
        )
    ]
    assert [r.verdict for r in rows] == [
        EpisodeVerdict.PROMOTED,
        EpisodeVerdict.INVALIDATED,
        EpisodeVerdict.EXPIRED,
    ]


# -- replay safety -----------------------------------------------------------


def test_the_session_bucket_comes_from_the_episode_not_the_wall_clock():
    """02:30 UTC is ASIA. This must hold whatever hour the suite runs at, which
    is the whole point: a replayed fixture carries the tape's session, never the
    replaying machine's."""
    assert _open().session_bucket == "ASIA"


def test_a_timestamp_in_another_zone_buckets_by_its_utc_instant():
    """22:30 at UTC+4 is 18:30 UTC, which is NEW_YORK. Reading the wall digits
    instead of the instant would answer SYDNEY, so this arm is what makes the
    conversion load-bearing rather than decorative."""
    at = datetime(2026, 4, 14, 22, 30, tzinfo=timezone(timedelta(hours=4)))
    assert _open(at=at).session_bucket == "NEW_YORK"


def test_the_episode_timestamp_must_carry_a_timezone():
    """A naive datetime is read as the local zone by every conversion in the
    standard library, so it would bucket by the replaying machine's offset and
    say nothing about it. The layer's own invariant, checked where the layer
    can see it rather than inside the shared scheduler."""
    with pytest.raises(ValueError):
        _open(at=datetime(2026, 4, 14, 2, 30))


def test_each_session_boundary_lands_in_the_right_bucket():
    """The four buckets are a shared definition, so the episode layer reads the
    scheduler's boundaries rather than restating them. An arm ON each boundary,
    not merely straddling it."""
    cases = {
        21: "SYDNEY",
        0: "ASIA",
        7: "LONDON",
        13: "NEW_YORK",
    }
    for hour, expected in cases.items():
        at = datetime(2026, 4, 14, hour, 0, 0, tzinfo=timezone.utc)
        assert _open(at=at).session_bucket == expected, hour


# -- the transition log ------------------------------------------------------


def test_opening_records_the_first_transition():
    candidate = _open()
    assert candidate.phase == "ARMED"
    assert candidate.transitions == (("ARMED", _OPENED),)
    assert candidate.opened_at == _OPENED


def test_advancing_records_each_phase_with_its_own_timestamp():
    """Phase names belong to the pattern, not to the base class. The base class
    owns the ordering and the stamps, which is what makes one log queryable
    across patterns that share no vocabulary."""
    candidate = _open()
    detector = _Reclaim()
    broke = _OPENED + timedelta(seconds=10)
    reclaimed = _OPENED + timedelta(seconds=45)
    detector.advance(candidate, "BROKEN", at=broke)
    detector.advance(candidate, "RECLAIMED", at=reclaimed)
    assert candidate.phase == "RECLAIMED"
    assert candidate.transitions == (
        ("ARMED", _OPENED),
        ("BROKEN", broke),
        ("RECLAIMED", reclaimed),
    )


def test_a_candidate_that_has_resolved_cannot_advance():
    candidate = _open()
    detector = _Reclaim()
    detector.resolve(candidate, EpisodeVerdict.EXPIRED, at=_OPENED + timedelta(seconds=60))
    with pytest.raises(ValueError):
        detector.advance(candidate, "RECLAIMED", at=_OPENED + timedelta(seconds=61))


def test_a_candidate_cannot_resolve_twice():
    """A second verdict on one episode would double-count it in every base rate
    the log is meant to answer."""
    candidate = _open()
    detector = _Reclaim()
    detector.resolve(candidate, EpisodeVerdict.PROMOTED, at=_OPENED + timedelta(seconds=60))
    with pytest.raises(ValueError):
        detector.resolve(candidate, EpisodeVerdict.INVALIDATED, at=_OPENED + timedelta(seconds=61))


def test_time_cannot_run_backwards_across_a_transition():
    """Replay feeds events in tape order, so a backwards stamp means the harness
    fed them out of order. Failing loudly there is the difference between a
    broken fixture and a silently wrong duration in every fitted row."""
    candidate = _open()
    detector = _Reclaim()
    detector.advance(candidate, "BROKEN", at=_OPENED + timedelta(seconds=10))
    with pytest.raises(ValueError):
        detector.advance(candidate, "RECLAIMED", at=_OPENED + timedelta(seconds=5))


def test_resolving_cannot_run_backwards_either():
    """The verdict stamp becomes ``resolved_at`` and the duration is derived
    from it, so a backwards resolve does not merely mis-order the log, it puts
    a negative duration into every fit that reads the row."""
    candidate = _open()
    detector = _Reclaim()
    detector.advance(candidate, "BROKEN", at=_OPENED + timedelta(seconds=40))
    with pytest.raises(ValueError):
        detector.resolve(
            candidate, EpisodeVerdict.PROMOTED, at=_OPENED + timedelta(seconds=20)
        )


def test_a_transition_at_the_same_instant_is_allowed():
    """Two events inside one tape millisecond are ordinary, so equal stamps are
    not backwards. The guard above is strict inequality, and this arm sits ON
    that boundary rather than straddling it."""
    candidate = _open()
    detector = _Reclaim()
    detector.advance(candidate, "BROKEN", at=_OPENED)
    assert candidate.phase == "BROKEN"


# -- what the row has to carry ----------------------------------------------


def test_the_row_carries_both_regimes_from_the_open():
    """SVI.2: instant for the episode timestamp, confirmed for bias. Both are
    stamped at open, because the ledger reads the confirmed one later and the
    episode has to record what was true when it started."""
    event = _Reclaim().resolve(
        _open(), EpisodeVerdict.PROMOTED, at=_OPENED + timedelta(seconds=60)
    )
    assert event.instant_regime == "LONG"
    assert event.confirmed_regime == "NEUTRAL"


def test_the_row_carries_the_priors_in_force():
    """Locked decision 6: priors ship as stated constants and are logged with
    every episode, so the later fits have something to move away from."""
    event = _Reclaim().resolve(
        _open(), EpisodeVerdict.PROMOTED, at=_OPENED + timedelta(seconds=60)
    )
    assert event.priors == {"reclaim_window_s": 120, "min_sweep_depth": 150}


def test_the_row_carries_the_phase_timestamps_and_the_duration():
    """Phase timestamps are named on the row (locked decision 3: queryable
    fields are columns). The duration is derived rather than stored twice."""
    candidate = _open()
    detector = _Reclaim()
    detector.advance(candidate, "BROKEN", at=_OPENED + timedelta(seconds=10))
    resolved_at = _OPENED + timedelta(seconds=90)
    event = detector.resolve(candidate, EpisodeVerdict.PROMOTED, at=resolved_at)
    assert event.opened_at == _OPENED
    assert event.resolved_at == resolved_at
    assert event.duration_seconds == 90.0
    assert event.transitions == (("ARMED", _OPENED), ("BROKEN", _OPENED + timedelta(seconds=10)))


def test_the_row_identifies_the_level_it_happened_at():
    event = _Reclaim().resolve(
        _open(), EpisodeVerdict.PROMOTED, at=_OPENED + timedelta(seconds=60)
    )
    assert event.instrument == "GCM6"
    assert event.side == "LONG"
    assert event.level_price == 3408.0


# -- what the tape supplied is copied at both ends ---------------------------


def test_the_candidate_does_not_alias_the_dict_it_was_opened_with():
    """A detector reusing one dict across candidates would otherwise rewrite the
    history of every episode still in flight, and the rows would still look
    well formed."""
    supplied: dict[str, object] = {"sweep_depth_ticks": 6}
    candidate = _open(observed=supplied)

    supplied["sweep_depth_ticks"] = 999
    supplied["reclaim_closes"] = 3

    assert candidate.observed == {"sweep_depth_ticks": 6}


def test_the_row_does_not_alias_the_candidate_it_came_from():
    """The detector holds the candidate across the resolve that produced the row,
    and one of them fills `observed` in place. Without this copy a later write
    would reach a row already queued for the batch writer, so the value in the
    table would depend on when the flush happened to run."""
    candidate = _open(observed={"sweep_depth_ticks": 6})
    event = _Reclaim().resolve(
        candidate, EpisodeVerdict.PROMOTED, at=_OPENED + timedelta(seconds=60)
    )

    candidate.observed["sweep_depth_ticks"] = 999

    assert event.observed == {"sweep_depth_ticks": 6}


def test_a_candidate_opened_with_nothing_measured_carries_its_own_empty_dict():
    """The default is built per candidate, not shared. A literal default would
    be one dict for the life of the process, so the first detector to fill it in
    place would put its measurement on every episode opened since."""
    first = _open()
    second = _open()

    first.observed["large_print_contracts"] = 40

    assert second.observed == {}

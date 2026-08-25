"""BREAK_ACCEPT, the value-area acceptance episode (P3, Q-VP.1/DE-7).

The arms here pin the lifecycle against hand-built event streams. The replayed
real-tape fixture lands separately, in the same shape as
`test_stop_run_reclaim.py`; these are the cases a fixture cannot be relied on to
contain, which is most of the failure branches.

Two of them are worth naming because they are where this pattern can go quietly
wrong rather than loudly:

**The deadline is stamped at the deadline, not at the bar that noticed it.** The
detector holds no clock, so a run that neither accepts nor rejects is resolved on
the next event fed to it. If that event's own stamp went on the row, every
expiry duration would be a function of how busy the tape was afterwards, and the
prior fitted from those durations would be fitted to feed cadence.

**An acceptance whose side does not match the run in flight promotes nothing.**
The tracker publishes the start of a run and its acceptance under the same side,
so a mismatch means the two belong to different runs. Promoting on it would
credit an acceptance above the value area to a run that started below it, which
is a false numerator in the one direction the log cannot detect later.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.episodes.detectors.break_accept import BreakAcceptDetector
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict

_INSTRUMENT = "GCZ6"
_VAH = 3412.5
_VAL = 3400.0
_MIN_CLOSES = 3
_MIN_VOLUME = 2000

_OPEN = datetime(2026, 8, 20, 14, 3, 0, tzinfo=timezone.utc)


def _at(seconds: float) -> datetime:
    return _OPEN + timedelta(seconds=seconds)


def _detector() -> BreakAcceptDetector:
    return BreakAcceptDetector(instrument=_INSTRUMENT)


def _start(
    detector: BreakAcceptDetector,
    *,
    at: datetime = _OPEN,
    side: str = "above",
    edge_price: float = _VAH,
    closes: int = 1,
    volume_outside: int = 800,
    instant_regime: str = "TRENDING_LONG",
    confirmed_regime: str = "DRIFT_LONG",
) -> list[EpisodeEvent]:
    return detector.on_excursion(
        at=at,
        kind="STARTED",
        side=side,
        edge_price=edge_price,
        closes=closes,
        volume_outside=volume_outside,
        min_closes=_MIN_CLOSES,
        min_volume=_MIN_VOLUME,
        instant_regime=instant_regime,
        confirmed_regime=confirmed_regime,
    )


def _reject(
    detector: BreakAcceptDetector,
    *,
    at: datetime,
    side: str = "above",
    edge_price: float = _VAH,
    closes: int = 2,
    volume_outside: int = 1400,
) -> list[EpisodeEvent]:
    return detector.on_excursion(
        at=at,
        kind="REJECTED",
        side=side,
        edge_price=edge_price,
        closes=closes,
        volume_outside=volume_outside,
        min_closes=_MIN_CLOSES,
        min_volume=_MIN_VOLUME,
        instant_regime="CHOPPY",
        confirmed_regime="NEUTRAL",
    )


def _phases(event: EpisodeEvent) -> list[str]:
    return [phase for phase, _ in event.transitions]


class TestAcceptance:
    def test_an_acceptance_promotes_the_run_that_started_it(self) -> None:
        detector = _detector()
        assert _start(detector) == []

        resolved = detector.on_acceptance(at=_at(240), side="above")

        assert len(resolved) == 1
        event = resolved[0]
        assert event.episode_type == "BREAK_ACCEPT"
        assert event.verdict is EpisodeVerdict.PROMOTED
        assert event.side == "LONG"
        assert event.level_price == _VAH
        assert event.opened_at == _OPEN
        assert event.resolved_at == _at(240)
        assert _phases(event) == ["EXCURSION", "ACCEPTED"]

    def test_a_run_below_the_value_area_is_a_short(self) -> None:
        detector = _detector()
        _start(detector, side="below", edge_price=_VAL)

        resolved = detector.on_acceptance(at=_at(300), side="below")

        assert len(resolved) == 1
        assert resolved[0].side == "SHORT"
        assert resolved[0].level_price == _VAL
        assert resolved[0].verdict is EpisodeVerdict.PROMOTED

    def test_an_acceptance_on_the_other_side_promotes_nothing(self) -> None:
        detector = _detector()
        _start(detector)

        assert detector.on_acceptance(at=_at(120), side="below") == []

        # And the run is still in flight, so its own acceptance still lands.
        resolved = detector.on_acceptance(at=_at(180), side="above")
        assert [event.verdict for event in resolved] == [EpisodeVerdict.PROMOTED]

    def test_an_acceptance_with_no_run_in_flight_produces_no_row(self) -> None:
        # The seeding gate drops the STARTED and the acceptance arrives live.
        # There is no candidate to promote, and inventing one would put a row in
        # the log whose opened_at is the moment it was accepted.
        assert _detector().on_acceptance(at=_at(60), side="above") == []


class TestRejection:
    def test_a_close_back_inside_invalidates_the_run(self) -> None:
        detector = _detector()
        _start(detector)

        resolved = _reject(detector, at=_at(180))

        assert len(resolved) == 1
        event = resolved[0]
        assert event.verdict is EpisodeVerdict.INVALIDATED
        assert event.resolved_at == _at(180)
        assert _phases(event) == ["EXCURSION"]

    def test_a_rejection_with_no_run_in_flight_produces_no_row(self) -> None:
        assert _reject(_detector(), at=_at(60)) == []

    def test_a_second_start_resolves_the_one_still_in_flight(self) -> None:
        detector = _detector()
        _start(detector)

        resolved = _start(detector, at=_at(360), side="below", edge_price=_VAL)

        assert len(resolved) == 1
        assert resolved[0].verdict is EpisodeVerdict.INVALIDATED
        assert resolved[0].side == "LONG"
        assert resolved[0].resolved_at == _at(360)

        promoted = detector.on_acceptance(at=_at(600), side="below")
        assert [event.side for event in promoted] == ["SHORT"]


class TestDeadline:
    def test_a_silent_run_expires_at_the_deadline_not_at_the_bar(self) -> None:
        detector = _detector()
        _start(detector)

        assert detector.on_bar(closed_at=_at(1799)) == []
        resolved = detector.on_bar(closed_at=_at(2400))

        assert len(resolved) == 1
        assert resolved[0].verdict is EpisodeVerdict.EXPIRED
        assert resolved[0].resolved_at == _at(BreakAcceptDetector.ACCEPTANCE_DEADLINE_S)

    def test_the_deadline_is_checked_on_an_excursion_too(self) -> None:
        detector = _detector()
        _start(detector)

        # A new run starts long after the old one went quiet. The old one
        # expired when its deadline passed, not when this arrived.
        resolved = _start(detector, at=_at(3600), side="below", edge_price=_VAL)

        assert len(resolved) == 1
        assert resolved[0].verdict is EpisodeVerdict.EXPIRED
        assert resolved[0].resolved_at == _at(BreakAcceptDetector.ACCEPTANCE_DEADLINE_S)

    def test_an_acceptance_past_the_deadline_does_not_promote(self) -> None:
        detector = _detector()
        _start(detector)

        resolved = detector.on_acceptance(at=_at(2000), side="above")

        assert [event.verdict for event in resolved] == [EpisodeVerdict.EXPIRED]
        assert resolved[0].resolved_at == _at(BreakAcceptDetector.ACCEPTANCE_DEADLINE_S)


class TestReset:
    def test_the_roll_resolves_what_is_in_flight(self) -> None:
        detector = _detector()
        _start(detector)

        resolved = detector.reset(at=_at(120), new_instrument="GCG7")

        assert len(resolved) == 1
        assert resolved[0].verdict is EpisodeVerdict.INVALIDATED
        assert resolved[0].instrument == _INSTRUMENT
        assert resolved[0].resolved_at == _at(120)
        # Nothing is left behind to be resolved a second time.
        assert detector.reset(at=_at(240)) == []

    def test_a_reset_behind_the_last_transition_is_clamped_forward(self) -> None:
        detector = _detector()
        _start(detector, at=_at(300))

        resolved = detector.reset(at=_at(60))

        assert len(resolved) == 1
        assert resolved[0].resolved_at == _at(300)

    def test_the_new_contract_is_what_later_rows_carry(self) -> None:
        detector = _detector()
        detector.reset(at=_OPEN, new_instrument="GCG7")

        _start(detector, at=_at(60))
        resolved = detector.on_acceptance(at=_at(300), side="above")

        assert [event.instrument for event in resolved] == ["GCG7"]


class TestRowContents:
    def test_the_row_carries_the_priors_in_force(self) -> None:
        detector = _detector()
        _start(detector)

        event = detector.on_acceptance(at=_at(240), side="above")[0]

        assert event.priors == {
            "acceptance_min_closes": _MIN_CLOSES,
            "acceptance_min_volume": _MIN_VOLUME,
            "acceptance_deadline_s": BreakAcceptDetector.ACCEPTANCE_DEADLINE_S,
        }

    def test_the_priors_are_the_ones_the_excursion_reported(self) -> None:
        # Per-product config, read off the event rather than off a copy held
        # here: the tracker is the one that judged the run against them.
        detector = _detector()
        detector.on_excursion(
            at=_OPEN,
            kind="STARTED",
            side="above",
            edge_price=_VAH,
            closes=1,
            volume_outside=800,
            min_closes=5,
            min_volume=9000,
            instant_regime="NEUTRAL",
            confirmed_regime="NEUTRAL",
        )

        event = detector.on_acceptance(at=_at(240), side="above")[0]

        assert event.priors["acceptance_min_closes"] == 5
        assert event.priors["acceptance_min_volume"] == 9000

    def test_the_regime_pair_at_the_open_rides_on_the_row(self) -> None:
        detector = _detector()
        _start(detector, instant_regime="TRENDING_LONG", confirmed_regime="DRIFT_LONG")

        event = detector.on_acceptance(at=_at(240), side="above")[0]

        assert event.instant_regime == "TRENDING_LONG"
        assert event.confirmed_regime == "DRIFT_LONG"

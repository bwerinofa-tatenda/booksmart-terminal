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

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.core.types import (
    Side,
    TradeEvent,
    ValueAreaAcceptanceEvent,
    ValueAreaExcursionEvent,
)
from booksmart.episodes.detectors.break_accept import BreakAcceptDetector
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict
from booksmart.indicators.volume_profile.acceptance import ValueAreaAcceptanceTracker
from booksmart.indicators.volume_profile.config import VolumeProfileConfig

_INSTRUMENT = "GCZ6"
_VAH = 3412.5
_VAL = 3400.0
_MIN_CLOSES = 3
_MIN_VOLUME = 2000
# What the tape actually supplied, deliberately clear of the priors above so an
# arm asserting on the observed pair cannot pass by reading the prior instead.
_CLOSES = 4
_VOLUME = 5100
# What a run that died short of the prior had reached, clear of both the prior
# and the accepted pair for the same reason.
_REJECTED_CLOSES = 2
_REJECTED_VOLUME = 900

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
    instant_regime: str = "TRENDING_LONG",
    confirmed_regime: str = "DRIFT_LONG",
) -> list[EpisodeEvent]:
    return detector.on_excursion(
        at=at,
        kind="STARTED",
        side=side,
        edge_price=edge_price,
        # What the tracker publishes at a start: the first close outside, and
        # that one minute of volume. It describes no run yet, which is why the
        # detector drops it here and keeps only the rejection's.
        closes=1,
        volume_outside=300,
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
    closes: int = _REJECTED_CLOSES,
    volume: int = _REJECTED_VOLUME,
) -> list[EpisodeEvent]:
    return detector.on_excursion(
        at=at,
        kind="REJECTED",
        side=side,
        edge_price=edge_price,
        closes=closes,
        volume_outside=volume,
        min_closes=_MIN_CLOSES,
        min_volume=_MIN_VOLUME,
        instant_regime="CHOPPY",
        confirmed_regime="NEUTRAL",
    )


def _accept(
    detector: BreakAcceptDetector,
    *,
    at: datetime,
    side: str = "above",
    closes: int = _CLOSES,
    volume: int = _VOLUME,
) -> list[EpisodeEvent]:
    """The acceptance hook, carrying what the tracker measured as well as when.

    A helper rather than 13 call sites, for the reason `_start` is one: the two
    observed values are the same on almost every arm and only two arms care what
    they are.
    """
    return detector.on_acceptance(
        at=at, side=side, consecutive_closes=closes, volume_outside=volume
    )


def _phases(event: EpisodeEvent) -> list[str]:
    return [phase for phase, _ in event.transitions]


class TestAcceptance:
    def test_an_acceptance_promotes_the_run_that_started_it(self) -> None:
        detector = _detector()
        assert _start(detector) == []

        resolved = _accept(detector, at=_at(240))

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

        resolved = _accept(detector, at=_at(300), side="below")

        assert len(resolved) == 1
        assert resolved[0].side == "SHORT"
        assert resolved[0].level_price == _VAL
        assert resolved[0].verdict is EpisodeVerdict.PROMOTED

    def test_an_acceptance_on_the_other_side_promotes_nothing(self) -> None:
        detector = _detector()
        _start(detector)

        assert _accept(detector, at=_at(120), side="below") == []

        # And the run is still in flight, so its own acceptance still lands.
        resolved = _accept(detector, at=_at(180))
        assert [event.verdict for event in resolved] == [EpisodeVerdict.PROMOTED]

    def test_an_acceptance_with_no_run_in_flight_produces_no_row(self) -> None:
        # The seeding gate drops the STARTED and the acceptance arrives live.
        # There is no candidate to promote, and inventing one would put a row in
        # the log whose opened_at is the moment it was accepted.
        assert _accept(_detector(), at=_at(60)) == []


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

        promoted = _accept(detector, at=_at(600), side="below")
        assert [event.side for event in promoted] == ["SHORT"]

    def test_a_rejected_run_records_how_far_it_got(self) -> None:
        """The sub-threshold tail, and DE-7 cannot move the prior without it.

        Only an acceptance carried an observed pair, so every measured run in
        the table had by construction already cleared the bar, and a fit over
        that sample can argue for raising the prior and never for lowering it.
        The rejection is where the other side of the boundary lives: the tracker
        counted the closes and the volume the run reached before it died, and
        those are the numbers that say how near it came.
        """
        detector = _detector()
        _start(detector)

        resolved = detector.on_excursion(
            at=_at(180),
            kind="REJECTED",
            side="above",
            edge_price=_VAH,
            closes=2,
            volume_outside=900,
            min_closes=_MIN_CLOSES,
            min_volume=_MIN_VOLUME,
            instant_regime="CHOPPY",
            confirmed_regime="NEUTRAL",
        )

        (event,) = resolved
        assert event.verdict is EpisodeVerdict.INVALIDATED
        assert event.observed == {
            "acceptance_closes": 2,
            "acceptance_volume": 900,
        }


class TestExcursionKind:
    def test_a_kind_this_does_not_know_opens_nothing(self) -> None:
        """Only STARTED opens. The tracker publishes two kinds today, so this
        guards the day a third arrives: an unknown kind that fell through to the
        open would put a candidate in flight for a moment the detector has no
        reading of, and the row would look like every other excursion.
        """
        detector = _detector()

        assert detector.on_excursion(
            at=_OPEN,
            kind="FLIPPED",
            side="above",
            edge_price=_VAH,
            closes=_REJECTED_CLOSES,
            volume_outside=_REJECTED_VOLUME,
            min_closes=_MIN_CLOSES,
            min_volume=_MIN_VOLUME,
            instant_regime="NEUTRAL",
            confirmed_regime="NEUTRAL",
        ) == []
        assert detector.tracked is None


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

    def test_a_bar_closing_exactly_on_the_deadline_expires_the_run(self) -> None:
        """The boundary case is the common one here, not an edge. A run opens on
        a minute close and the deadline is a whole number of minutes past it, so
        in production the bar that first reaches the deadline usually lands on
        it exactly. A comparison one step out would push every expiry a minute
        late and nothing would say so.
        """
        detector = _detector()
        _start(detector)

        resolved = detector.on_bar(
            closed_at=_at(BreakAcceptDetector.ACCEPTANCE_DEADLINE_S)
        )

        assert [event.verdict for event in resolved] == [EpisodeVerdict.EXPIRED]

    def test_an_acceptance_past_the_deadline_does_not_promote(self) -> None:
        detector = _detector()
        _start(detector)

        resolved = _accept(detector, at=_at(2000))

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

    def test_a_reset_carrying_no_contract_keeps_the_one_in_use(self) -> None:
        """The daily reset and the drain both call this with no contract, and
        they are the calls that happen every session. Taking the argument
        unconditionally would blank the instrument on the way past, and the
        damage would land on the rows written afterwards rather than here.
        """
        detector = _detector()
        detector.reset(at=_OPEN)

        _start(detector, at=_at(60))
        resolved = _accept(detector, at=_at(300))

        assert [event.instrument for event in resolved] == [_INSTRUMENT]

    def test_the_new_contract_is_what_later_rows_carry(self) -> None:
        detector = _detector()
        detector.reset(at=_OPEN, new_instrument="GCG7")

        _start(detector, at=_at(60))
        resolved = _accept(detector, at=_at(300))

        assert [event.instrument for event in resolved] == ["GCG7"]


class TestRowContents:
    def test_the_row_carries_the_priors_in_force(self) -> None:
        detector = _detector()
        _start(detector)

        event = _accept(detector, at=_at(240))[0]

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
            volume_outside=300,
            min_closes=5,
            min_volume=9000,
            instant_regime="NEUTRAL",
            confirmed_regime="NEUTRAL",
        )

        event = _accept(detector, at=_at(240))[0]

        assert event.priors["acceptance_min_closes"] == 5
        assert event.priors["acceptance_min_volume"] == 9000

    def test_the_row_carries_what_the_tape_supplied_beside_what_it_demanded(
        self,
    ) -> None:
        """EI-5a. `priors` alone says the gate wanted three closes; it cannot say
        the run delivered four, so DE-7 cannot move the prior without replaying
        the tape the prior was measured on. The observed pair is named after the
        prior it answers, which is what makes the two joinable in one query."""
        detector = _detector()
        _start(detector)

        event = _accept(detector, at=_at(240))[0]

        assert event.observed == {
            "acceptance_closes": _CLOSES,
            "acceptance_volume": _VOLUME,
        }

    def test_the_observed_pair_is_the_one_the_acceptance_reported(self) -> None:
        """Off the event, never off the prior. Defaulting to the prior would
        make every row report that the tape met the bar exactly, which reads as
        a perfectly calibrated gate and is an artefact of the default."""
        detector = _detector()
        _start(detector)

        event = _accept(detector, at=_at(240), closes=9, volume=41000)[0]

        assert event.observed["acceptance_closes"] == 9
        assert event.observed["acceptance_volume"] == 41000

    def test_a_run_that_never_accepts_carries_no_observed_pair(self) -> None:
        """An expiry observed nothing, and an empty dict says so. Filling it with
        zeros would put a run that was never measured into the same bucket as one
        measured at zero, which is the distinction DE-7 fits on."""
        detector = _detector()
        _start(detector)

        event = detector.on_bar(closed_at=_at(2000))[0]

        assert event.verdict is EpisodeVerdict.EXPIRED
        assert event.observed == {}

    def test_a_run_whose_end_went_missing_carries_no_observed_pair(self) -> None:
        """The other INVALIDATED path, and the numbers on hand there belong to
        the wrong run. A second start means the tracker's rejection never
        arrived, and the pair that start carries was counted against the new
        anchor: writing it onto the old candidate would report the run that
        replaced it. Nothing measured this one, so it stays empty like an expiry.
        """
        detector = _detector()
        _start(detector)

        (event,) = _start(detector, at=_at(360), side="below", edge_price=_VAL)

        assert event.verdict is EpisodeVerdict.INVALIDATED
        assert event.observed == {}

    def test_a_run_still_in_flight_has_observed_nothing_yet(self) -> None:
        """A start opens the candidate and records no pair, so the only way one
        reaches a row is a resolution that measured it."""
        detector = _detector()
        _start(detector)

        assert detector.tracked is not None
        assert detector.tracked.observed == {}

    def test_the_regime_pair_at_the_open_rides_on_the_row(self) -> None:
        detector = _detector()
        _start(detector, instant_regime="TRENDING_LONG", confirmed_regime="DRIFT_LONG")

        event = _accept(detector, at=_at(240))[0]

        assert event.instant_regime == "TRENDING_LONG"
        assert event.confirmed_regime == "DRIFT_LONG"


# --- replayed against real stored tape ---------------------------------------
#
# The arms above build the event stream by hand. These four drive real GCZ6
# minute bars through the REAL `ValueAreaAcceptanceTracker` and let it decide
# what to publish, so the tracker's vocabulary and this detector's reading of it
# are pinned against each other rather than against a fixture author's idea of
# both. `tests/fixtures/break_accept_tape.json` was captured by
# `scripts/extract_break_accept_fixture.py`, which records how the four were
# chosen; the fixture carries no expected verdict, deliberately.
#
# **Two honest limits on what a replay here can mean.** The stored value area is
# a single end-of-session settlement, one row per instrument per day, so it is
# applied flat across each window; live, the tracker judges against a value area
# recomputed every minute from that session's own bins. And the first episode's
# run lands two minutes into its session, when the live tracker's participation
# floor would still be publishing no boundary at all. So these prove what the
# detector makes of a real tracker event stream over real prices. They do not
# claim the four episodes reached these verdicts in production.

_FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "break_accept_tape.json"


class _SyncBus:
    """Dispatch to the detector in publish order.

    The production bus schedules onto the event loop, which drops the event
    outright when none is running and reorders the stream against the tape when
    one is. Neither is a property this test is about, and the tracker only ever
    calls `publish_sync`.
    """

    def __init__(self, detector: BreakAcceptDetector) -> None:
        self._detector = detector
        self.published: list[object] = []
        self.resolved: list[EpisodeEvent] = []

    def publish_sync(self, event: object) -> None:
        self.published.append(event)
        if isinstance(event, ValueAreaExcursionEvent):
            self.resolved.extend(
                self._detector.on_excursion(
                    at=event.timestamp,
                    kind=event.kind,
                    side=event.side,
                    edge_price=event.edge_price,
                    closes=event.closes,
                    volume_outside=event.volume_outside,
                    min_closes=event.min_closes,
                    min_volume=event.min_volume,
                    instant_regime="NEUTRAL",
                    confirmed_regime="NEUTRAL",
                )
            )
        elif isinstance(event, ValueAreaAcceptanceEvent):
            self.resolved.extend(
                self._detector.on_acceptance(
                    at=event.timestamp,
                    side=event.side,
                    consecutive_closes=event.consecutive_closes,
                    volume_outside=event.volume_outside,
                )
            )


def _episode(name: str) -> dict:
    episodes = json.loads(_FIXTURE.read_text(encoding="utf-8"))["episodes"]
    return next(item for item in episodes if item["name"] == name)


def _replay(episode: dict) -> _SyncBus:
    """One synthetic print per captured bar, carrying that bar's close and its
    whole volume.

    The tracker reads the trade clock and closes a minute when a print from the
    next one arrives, so a bar reaches it as the print that turned out to be its
    close. The volume rides on that same print because the tracker only ever
    sums it per minute.
    """
    area = episode["value_area"]
    bus = _SyncBus(BreakAcceptDetector(instrument=episode["instrument"]))
    tracker = ValueAreaAcceptanceTracker(
        VolumeProfileConfig(),
        bus,
        value_area=lambda: (area["value_area_low"], area["value_area_high"]),
    )
    for bar in episode["bars"]:
        tracker.on_trade(
            TradeEvent(
                instrument=episode["instrument"],
                exchange_timestamp=datetime.fromisoformat(bar["at"]),
                price=bar["close"],
                volume=int(bar["volume"]),
                side=Side.BUY,
                trade_id=f"{episode['name']}:{bar['at']}",
            )
        )
    return bus


# name, verdict, side, level, opened, resolved, phases, session bucket
_REPLAYED = [
    (
        "gcz6-2026-08-24-below-open",
        EpisodeVerdict.PROMOTED,
        "SHORT",
        4687.0,
        "2026-08-23T22:00:00+00:00",
        "2026-08-23T22:01:00+00:00",
        ["EXCURSION", "ACCEPTED"],
        "SYDNEY",
    ),
    (
        "gcz6-2026-08-24-below-reject",
        EpisodeVerdict.INVALIDATED,
        "SHORT",
        4687.0,
        "2026-08-24T02:00:00+00:00",
        "2026-08-24T02:01:00+00:00",
        ["EXCURSION"],
        "ASIA",
    ),
    (
        "gcz6-2026-08-17-above-open",
        EpisodeVerdict.PROMOTED,
        "LONG",
        4472.0,
        "2026-08-17T14:17:00+00:00",
        "2026-08-17T14:18:00+00:00",
        ["EXCURSION", "ACCEPTED"],
        "NEW_YORK",
    ),
    (
        "gcz6-2026-08-17-below-reject",
        EpisodeVerdict.INVALIDATED,
        "SHORT",
        4440.0,
        "2026-08-17T00:19:00+00:00",
        "2026-08-17T00:20:00+00:00",
        ["EXCURSION"],
        "ASIA",
    ),
]


@pytest.mark.parametrize(
    ("name", "verdict", "side", "level", "opened", "resolved", "phases", "bucket"),
    _REPLAYED,
    ids=[row[0] for row in _REPLAYED],
)
def test_replayed_tape_reaches_the_verdict_the_bars_earned(
    name, verdict, side, level, opened, resolved, phases, bucket
) -> None:
    bus = _replay(_episode(name))

    assert len(bus.resolved) == 1, "one run, one row, whatever the verdict"
    event = bus.resolved[0]
    assert event.episode_type == "BREAK_ACCEPT"
    assert event.verdict is verdict
    assert event.side == side
    assert event.level_price == level
    assert event.opened_at == datetime.fromisoformat(opened)
    assert event.resolved_at == datetime.fromisoformat(resolved)
    assert _phases(event) == phases
    assert event.session_bucket == bucket


def test_the_replayed_rows_carry_the_products_own_priors() -> None:
    """Gold's, off `VolumeProfileConfig` rather than off a number written here:
    the tracker judged these runs against the config it was constructed with,
    and the row is what a later fit reads the threshold from."""
    config = VolumeProfileConfig()
    event = _replay(_episode("gcz6-2026-08-17-above-open")).resolved[0]

    assert event.priors["acceptance_min_closes"] == config.acceptance_min_closes
    assert event.priors["acceptance_min_volume"] == config.acceptance_min_volume


def test_a_rejection_can_clear_the_volume_floor_and_still_fail_on_the_count() -> None:
    """Both halves of the prior bind, and this episode is the one that shows it
    on real tape: 326 contracts printed outside the low against a floor of 150,
    and the run still failed because price closed back inside after one minute.
    A detector reading the volume half alone would have promoted it.
    """
    bus = _replay(_episode("gcz6-2026-08-24-below-reject"))

    (rejection,) = [
        event
        for event in bus.published
        if isinstance(event, ValueAreaExcursionEvent) and event.kind == "REJECTED"
    ]
    assert rejection.volume_outside > VolumeProfileConfig().acceptance_min_volume
    assert rejection.closes < VolumeProfileConfig().acceptance_min_closes
    assert bus.resolved[0].verdict is EpisodeVerdict.INVALIDATED


def test_a_replayed_rejection_carries_the_totals_the_tracker_published() -> None:
    """The same pair as the hand-built arm, end to end through the real tracker.

    This episode is why the censored half matters rather than being tidy: the
    volume floor cleared and the close count did not, so a fit that sees only
    acceptances is told the gate was never tested on volume. Both numbers reach
    the row off the published event, not off a second reading taken here.
    """
    bus = _replay(_episode("gcz6-2026-08-24-below-reject"))

    (rejection,) = [
        event
        for event in bus.published
        if isinstance(event, ValueAreaExcursionEvent) and event.kind == "REJECTED"
    ]
    event = bus.resolved[0]
    assert event.verdict is EpisodeVerdict.INVALIDATED
    assert event.observed == {
        "acceptance_closes": rejection.closes,
        "acceptance_volume": rejection.volume_outside,
    }

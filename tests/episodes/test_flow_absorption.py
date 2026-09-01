"""FLOW_ABSORPTION replayed against real stored tape (ABS.4, DE-3).

`tests/fixtures/flow_absorption_tape.json` was captured by
`scripts/extract_flow_absorption_fixture.py`, which records how the six events
were chosen: both detection methods, both sides, and an even spread across the
forward outcome space measured over all 302 stored events.

**The fixture carries no expected verdict and the buckets in the capture script
are not one.** Those buckets read their reference off the close of the bar
CONTAINING the event, which lands up to a minute after it and is not available
to a detector. The expectations below were derived by driving each window
through the approved design by hand, arithmetic only, and they disagree with the
capture's buckets on one episode. Three of the six also have the early phase
disagreeing with the verdict, which is the whole reason the early sample is
recorded rather than assumed to predict.

**The reference price is the last stored print at or before the event**, which
is what the runner holds when the event reaches it. Every episode here resolves
to a real print, five of them inside 50 ms of the event. The stand-in a bar-only
fixture would have to use is out by 31.25 points on `flow-absorption-72`, whose
own `returns_floor_points` is 30.

**What a replay here does and does not prove.** The events are real rows from
`booksmart_data.flow_absorption_events` and the bars are the real `minute_bars`
that followed them, so the verdicts are the verdicts this tape earns. What it
does not claim is that these episodes were logged in production: the episode
layer is log-only and was not running over this tape.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.episodes.detectors.flow_absorption import (
    FlowAbsorptionEpisodeDetector,
)
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict

_FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "flow_absorption_tape.json"

# The regimes the events landed in are not captured and are not part of this
# pattern's entry condition: unlike LOADING and LEVEL_RESOLUTION, nothing here
# gates on regime. They ride on the row as context, so the replay states them
# once and the rows carry them through.
_INSTANT = "NEUTRAL"
_CONFIRMED = "NEUTRAL"


def _episode(name: str) -> dict:
    episodes = json.loads(_FIXTURE.read_text(encoding="utf-8"))["episodes"]
    return next(item for item in episodes if item["name"] == name)


def _replay(episode: dict) -> list[EpisodeEvent]:
    """Merge the event and the bars into one tape-ordered stream.

    A bar labelled T closes at T plus 60 seconds, and it is the close that the
    detector is fed, not the label: a bar is not a fact about the tape until the
    minute it covers is over. A bar closing at the same instant as the event is
    already complete when the event arrives, so it is ordered first.
    """
    event = episode["event"]
    stream: list[tuple[datetime, int, str, dict]] = [
        (
            datetime.fromisoformat(bar["at"]) + timedelta(seconds=60),
            0,
            "bar",
            bar,
        )
        for bar in episode["bars"]
    ]
    stream.append((datetime.fromisoformat(event["ts"]), 1, "event", event))
    stream.sort(key=lambda item: (item[0], item[1]))

    detector = FlowAbsorptionEpisodeDetector(instrument=event["instrument"])
    resolved: list[EpisodeEvent] = []
    for at, _, kind, row in stream:
        if kind == "bar":
            resolved.extend(detector.on_bar(closed_at=at, close=float(row["close"])))
        else:
            resolved.extend(
                detector.on_flow_absorption(
                    at=at,
                    detection_method=row["detection_method"],
                    side=row["side"],
                    reference_price=float(episode["reference"]["price"]),
                    window_seconds=int(row["window_seconds"]),
                    delta_threshold=int(row["delta_threshold"]),
                    returns_floor_points=float(row["returns_floor_points"]),
                    instant_regime=_INSTANT,
                    confirmed_regime=_CONFIRMED,
                )
            )
    return resolved


def _phases(event: EpisodeEvent) -> list[str]:
    return [phase for phase, _ in event.transitions]


# Each row: instrument, verdict, side, reference price, opened, early phase,
# session bucket. The early stamp is always the open plus 60 s and the resolved
# stamp always the open plus 300 s, both by construction, so they are asserted
# from the open rather than restated per row: restating them would let a stamp
# taken from the arriving bar pass by being copied into the table.
_REPLAYED: list[tuple[str, tuple]] = [
    (
        "flow-absorption-326",
        ("GCZ6", EpisodeVerdict.PROMOTED, "LONG", 4634.8, "FLOW_DELTA",
         "EARLY_WITH", "LONDON"),
    ),
    (
        "flow-absorption-72",
        ("NQU6", EpisodeVerdict.PROMOTED, "SHORT", 28520.5, "LARGE_TRADE_FT",
         "EARLY_AGAINST", "NEW_YORK"),
    ),
    (
        "flow-absorption-170",
        ("GCZ6", EpisodeVerdict.INVALIDATED, "SHORT", 4451.0, "FLOW_DELTA",
         "EARLY_AGAINST", "ASIA"),
    ),
    (
        "flow-absorption-177",
        ("GCZ6", EpisodeVerdict.INVALIDATED, "LONG", 4483.0, "LARGE_TRADE_FT",
         "EARLY_AGAINST", "LONDON"),
    ),
    (
        "flow-absorption-196",
        ("GCZ6", EpisodeVerdict.EXPIRED, "LONG", 4448.7, "FLOW_DELTA",
         "EARLY_AGAINST", "LONDON"),
    ),
    (
        "flow-absorption-77",
        ("GCZ6", EpisodeVerdict.EXPIRED, "LONG", 4126.2, "LARGE_TRADE_FT",
         "EARLY_WITH", "LONDON"),
    ),
]


@pytest.mark.parametrize(
    ("name", "expected"), _REPLAYED, ids=[row[0] for row in _REPLAYED]
)
def test_replayed_tape_reaches_the_verdicts_the_bars_earned(name, expected) -> None:
    instrument, verdict, side, reference, method, early, bucket = expected
    opened_at = datetime.fromisoformat(_episode(name)["event"]["ts"])

    (event,) = _replay(_episode(name))

    assert event.episode_type == "FLOW_ABSORPTION"
    assert event.instrument == instrument
    assert event.verdict is verdict
    assert event.side == side
    assert event.level_price == pytest.approx(reference)
    assert event.session_bucket == bucket
    assert event.opened_at == opened_at
    assert _phases(event) == [method, early]
    assert event.transitions[1][1] == opened_at + timedelta(
        seconds=FlowAbsorptionEpisodeDetector.EARLY_SAMPLE_S
    )
    assert event.resolved_at == opened_at + timedelta(
        seconds=FlowAbsorptionEpisodeDetector.VERDICT_DEADLINE_S
    )


def test_the_rows_carry_the_thresholds_that_produced_the_event() -> None:
    """DE-3 asks whether this feed earns its place, and that is only answerable
    if a row says what the producer's gate was when it wrote the event. The two
    sample horizons are stated priors on the same footing, because they are the
    thing a later fit is most likely to want to move.
    """
    episode = _episode("flow-absorption-72")
    (event,) = _replay(episode)

    assert event.priors["returns_floor_points"] == 30
    assert event.priors["delta_threshold"] == 550
    assert event.priors["window_seconds"] == 300
    assert event.priors["early_sample_s"] == FlowAbsorptionEpisodeDetector.EARLY_SAMPLE_S
    assert (
        event.priors["verdict_deadline_s"]
        == FlowAbsorptionEpisodeDetector.VERDICT_DEADLINE_S
    )


def _previous_bar_close(episode: dict) -> float:
    """The stand-in a bar-only fixture is forced onto.

    The close of the bar CONTAINING the event is not a candidate: it lands after
    the event, so a detector reaching for it would be judging the tape on
    information it does not have yet. The last bar to have CLOSED is the only
    honest approximation available without a print.
    """
    minute = datetime.fromisoformat(episode["event"]["ts"]).replace(
        second=0, microsecond=0
    )
    previous = minute - timedelta(minutes=1)
    return next(
        float(bar["close"])
        for bar in episode["bars"]
        if datetime.fromisoformat(bar["at"]) == previous
    )


def test_the_row_measures_from_the_print_and_not_from_a_bar_close() -> None:
    """The substitution a bar-only fixture would force, pinned as a row fact.

    `flow-absorption-72` measures the size of the error: its stored print and
    the last close before it are 31.25 points apart, against its own
    `returns_floor_points` of 30.
    """
    episode = _episode("flow-absorption-72")

    (event,) = _replay(episode)

    assert event.level_price == pytest.approx(float(episode["reference"]["price"]))
    assert abs(_previous_bar_close(episode) - event.level_price) == pytest.approx(31.25)


def _close_at_the_deadline(episode: dict) -> float:
    """The close the verdict is judged on, re-derived from the fixture rather
    than read back off the detector, so the arm below does not lean on the thing
    it is measuring."""
    deadline = datetime.fromisoformat(episode["event"]["ts"]) + timedelta(
        seconds=FlowAbsorptionEpisodeDetector.VERDICT_DEADLINE_S
    )
    closes = sorted(
        (datetime.fromisoformat(bar["at"]) + timedelta(seconds=60), float(bar["close"]))
        for bar in episode["bars"]
    )
    return [close for closed_at, close in closes if closed_at <= deadline][-1]


def test_the_bar_close_stand_in_would_have_reached_a_different_verdict() -> None:
    """And this is the arm that makes the reference a decision rather than a
    preference: on `flow-absorption-177` the substitution is worth a whole
    verdict.

    The episode resolves INVALIDATED, 6.2 points with the buyer against a floor
    of 5. Measured from the previous bar's close instead, the same final close
    is 4.5 points with him, which is short of the floor and would have EXPIRED.
    Nothing about the tape changed; only where the move was measured from.
    """
    episode = _episode("flow-absorption-177")
    floor = float(episode["event"]["returns_floor_points"])
    stand_in = _previous_bar_close(episode)
    judged = _close_at_the_deadline(episode)

    (event,) = _replay(episode)

    assert event.verdict is EpisodeVerdict.INVALIDATED
    assert judged - event.level_price == pytest.approx(6.2)
    assert judged - event.level_price >= floor
    assert judged - stand_in < floor


# --- The boundaries the stored tape does not contain --------------------------
#
# Everything above replays real rows. Nothing below does, and the reason is that
# the six captured episodes are a SAMPLE of what the market did, and a sample
# does not contain boundaries: no bar in any of them closes exactly on a sample
# point, no two events are in flight at once, no early move is exactly flat, no
# final move lands exactly on its own floor, and none of them rolls. Each of
# those is a line in the detector that the replay arms above leave unpinned, and
# a mutation on each survived them untouched.
#
# So this tape is made up, and stated in whole points, because what these ask is
# where a boundary sits rather than what gold did.

_MADE_UP_AT = datetime(2026, 8, 21, 12, 0, 0, tzinfo=timezone.utc)
_MADE_UP_REFERENCE = 4500.0


def _minute(minute: int, second: int = 0) -> datetime:
    """A stamp offset from the event, so `_minute(1)` and `_minute(5)` ARE the
    two sample points and nothing has to restate them."""
    return _MADE_UP_AT + timedelta(minutes=minute, seconds=second)


def _opened(
    detector: FlowAbsorptionEpisodeDetector,
    *,
    at: datetime = _MADE_UP_AT,
    side: str = "BUY",
    reference: float = _MADE_UP_REFERENCE,
    floor: float = 10.0,
    method: str = "FLOW_DELTA",
) -> None:
    detector.on_flow_absorption(
        at=at,
        detection_method=method,
        side=side,
        reference_price=reference,
        window_seconds=300,
        delta_threshold=550,
        returns_floor_points=floor,
        instant_regime=_INSTANT,
        confirmed_regime=_CONFIRMED,
    )


def _bars(
    detector: FlowAbsorptionEpisodeDetector,
    closes: list[tuple[datetime, float]],
) -> list[EpisodeEvent]:
    resolved: list[EpisodeEvent] = []
    for closed_at, close in closes:
        resolved.extend(detector.on_bar(closed_at=closed_at, close=close))
    return resolved


def test_a_bar_closing_exactly_on_a_sample_point_is_that_sample() -> None:
    """The one case where the arriving bar answers for itself.

    The event lands on a minute boundary, so both of its points are minute
    closes: the early sample at 12:01 and the verdict at 12:05. Each of those
    two closes disagrees with the close before it by design, so a detector
    reaching for the held close instead reads the verdict off 4494 and calls it
    EXPIRED against a floor of ten rather than PROMOTED.

    And 12:05 is the LAST bar fed, which is what makes the other half legible: a
    detector treating a bar ON the point as not having reached it writes no row
    here at all, rather than a late one that a longer tape would hide.
    """
    detector = FlowAbsorptionEpisodeDetector(instrument="GCZ6")
    _opened(detector)

    resolved = _bars(
        detector,
        [
            (_minute(1), 4506.0),  # exactly on the early point
            (_minute(2), 4500.0),
            (_minute(3), 4497.0),
            (_minute(4), 4494.0),
            (_minute(5), 4488.0),  # exactly on the deadline, and the last bar
        ],
    )

    (event,) = resolved
    assert event.verdict is EpisodeVerdict.PROMOTED
    assert _phases(event) == ["FLOW_DELTA", "EARLY_WITH"]
    assert event.resolved_at == _minute(5)


def test_a_move_of_exactly_nothing_is_against_the_aggressor() -> None:
    """Zero has to fall on one side of the line, because the design gives two
    early phases and no third.

    It falls on AGAINST because the event is itself the claim that flow went
    unrewarded, and a minute later having paid the aggressor exactly nothing is
    that claim still standing.
    """
    detector = FlowAbsorptionEpisodeDetector(instrument="GCZ6")
    _opened(detector)

    (event,) = _bars(
        detector,
        [
            (_minute(1), _MADE_UP_REFERENCE),  # flat, on the early point
            (_minute(5), 4485.0),
        ],
    )

    assert _phases(event) == ["FLOW_DELTA", "EARLY_AGAINST"]


@pytest.mark.parametrize(
    ("final_close", "verdict"),
    [
        (_MADE_UP_REFERENCE - 10.0, EpisodeVerdict.PROMOTED),
        (_MADE_UP_REFERENCE + 10.0, EpisodeVerdict.INVALIDATED),
    ],
    ids=["exactly the floor against the aggressor", "exactly the floor with him"],
)
def test_a_move_of_exactly_the_floor_reaches_its_verdict(
    final_close: float, verdict: EpisodeVerdict
) -> None:
    """Both boundaries are inclusive, in both directions.

    An arm either side of a boundary pins which side each case falls on; only an
    arm sitting ON it pins where the boundary is. A real close landing on exactly
    its own floor is a coincidence the stored tape does not contain, which is why
    both of these are made up rather than replayed.
    """
    detector = FlowAbsorptionEpisodeDetector(instrument="GCZ6")
    _opened(detector)

    (event,) = _bars(detector, [(_minute(1), 4502.0), (_minute(5), final_close)])

    assert event.verdict is verdict


def test_both_detection_methods_can_be_in_flight_at_once() -> None:
    """The state the docstring says the upstream really produces, driven.

    FLOW_DELTA and LARGE_TRADE_FT are independent timeframe machines and neither
    knows about the other, so two events inside one five-minute window is not a
    contrived case. Keeping only the newer would delete an opened episode with no
    row, which is a hole in the denominator rather than a lost detail.

    They resolve on different bars, ninety seconds apart, because each carries
    its own deadline from its own open.
    """
    detector = FlowAbsorptionEpisodeDetector(instrument="GCZ6")
    _opened(detector, method="FLOW_DELTA")
    resolved = _bars(detector, [(_minute(1), 4502.0)])

    _opened(detector, at=_minute(1, 30), method="LARGE_TRADE_FT", side="SELL")

    resolved += _bars(
        detector,
        [
            (_minute(2), 4498.0),
            (_minute(3), 4494.0),
            (_minute(4), 4492.0),
            (_minute(5), 4488.0),
            (_minute(6), 4486.0),
            (_minute(7), 4484.0),
        ],
    )

    assert [event.side for event in resolved] == ["LONG", "SHORT"]
    assert [_phases(event)[0] for event in resolved] == [
        "FLOW_DELTA",
        "LARGE_TRADE_FT",
    ]
    assert [event.verdict for event in resolved] == [
        EpisodeVerdict.PROMOTED,
        EpisodeVerdict.INVALIDATED,
    ]
    assert [event.resolved_at for event in resolved] == [_minute(5), _minute(6, 30)]


def test_a_roll_landing_behind_a_recorded_transition_still_closes_the_row() -> None:
    """The clamp, driven from the case it exists for.

    A roll is a wall-clock event reaching exchange-stamped transitions, so
    landing behind one is a state it really gets into. `resolve` rejects a
    backwards stamp by raising, which would destroy the row rather than close it,
    so the stamp is clamped forward to the last transition instead.
    """
    detector = FlowAbsorptionEpisodeDetector(instrument="GCZ6")
    _opened(detector)
    _bars(detector, [(_minute(1), 4502.0)])
    assert len(detector.tracked[0].transitions) == 2, "the early phase is recorded"

    (event,) = detector.reset(at=_minute(0, 30), new_instrument="GCG7")

    assert event.verdict is EpisodeVerdict.INVALIDATED
    assert event.resolved_at == _minute(1), "clamped up to the last transition"


def test_a_roll_drops_the_close_it_was_measuring_against() -> None:
    """A close left behind here would judge the first candidate opened after the
    roll, and on a gold roll the two contracts sit tens of points apart, which is
    several times this floor. That is not a small error in a verdict; it is a
    PROMOTED written for a move that never happened.

    What clearing it costs is one bar of patience, and the second half of this
    arm is that cost: the first candidate opened after a roll waits for a close
    of its own rather than resolving on the last close of a contract that no
    longer trades.
    """
    detector = FlowAbsorptionEpisodeDetector(instrument="GCZ6")
    _opened(detector)
    _bars(detector, [(_minute(1), 4502.0)])
    detector.reset(at=_minute(2), new_instrument="GCG7")

    _opened(detector, at=_minute(3), reference=4560.0)

    assert _bars(detector, [(_minute(9), 4555.0)]) == [], (
        "past its deadline, with no close on this contract to judge it on"
    )
    (event,) = _bars(detector, [(_minute(10), 4550.0)])

    assert event.instrument == "GCG7"
    assert event.level_price == 4560.0
    assert event.verdict is EpisodeVerdict.EXPIRED
    assert event.resolved_at == _minute(8)


# --- The observed half, beside the floor it is judged against -----------------


def test_the_row_carries_the_move_the_floor_was_judged_against() -> None:
    """`returns_floor_points` says the gate wanted ten points; only the observed
    pair says the tape delivered twelve. Both horizons are recorded, because the
    early one is the sample the design keeps in order to ask what it predicts."""
    detector = FlowAbsorptionEpisodeDetector(instrument="GCZ6")
    _opened(detector, floor=10.0)

    (event,) = _bars(detector, [(_minute(1), 4506.0), (_minute(5), 4488.0)])

    assert event.verdict is EpisodeVerdict.PROMOTED
    assert event.observed == {
        "early_returns_points": pytest.approx(6.0),
        "returns_points": pytest.approx(-12.0),
    }


def test_the_observed_move_is_the_tape_and_not_the_floor() -> None:
    """Off the tape, never off the prior. A row defaulting to its own floor would
    report every episode clearing the bar by exactly nothing, which reads as a
    perfectly calibrated gate and is an artefact of the default."""
    detector = FlowAbsorptionEpisodeDetector(instrument="GCZ6")
    _opened(detector, floor=10.0)

    (event,) = _bars(detector, [(_minute(1), 4497.0), (_minute(5), 4475.0)])

    assert event.observed["early_returns_points"] == pytest.approx(-3.0)
    assert event.observed["returns_points"] == pytest.approx(-25.0)


def test_a_roll_before_either_sample_carries_no_observed_move() -> None:
    """An episode cut before its first sample observed nothing, and an empty dict
    says so. Zeros would put it in the same bucket as one measured at flat, and
    flat is a reading here rather than a missing one: it decides EARLY_AGAINST."""
    detector = FlowAbsorptionEpisodeDetector(instrument="GCZ6")
    _opened(detector)

    (event,) = detector.reset(at=_minute(0, 30), new_instrument="GCG7")

    assert event.verdict is EpisodeVerdict.INVALIDATED
    assert event.observed == {}


def test_a_roll_after_the_early_sample_carries_that_half_alone() -> None:
    """Each horizon is recorded as it is taken, so a roll between them leaves the
    early move on the row and no verdict move. Writing both at the close would
    report a five-minute move for a window that never reached five minutes."""
    detector = FlowAbsorptionEpisodeDetector(instrument="GCZ6")
    _opened(detector)
    _bars(detector, [(_minute(1), 4507.0)])

    (event,) = detector.reset(at=_minute(2), new_instrument="GCG7")

    assert event.observed == {"early_returns_points": pytest.approx(7.0)}


def test_an_episode_still_in_flight_has_observed_nothing_yet() -> None:
    detector = FlowAbsorptionEpisodeDetector(instrument="GCZ6")
    _opened(detector)

    assert detector.tracked[0].observed == {}

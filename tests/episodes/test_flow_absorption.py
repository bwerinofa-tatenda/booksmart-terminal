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
from datetime import datetime, timedelta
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

"""LOADING replayed against real stored tape (Q-LOAD.1, DE-8).

`tests/fixtures/loading_tape.json` was captured by
`scripts/extract_loading_fixture.py`, which records how the five windows were
chosen. The fixture carries no expected verdict, deliberately: the expectations
below were derived by driving the captured tape through the real
`MetaOrderClusterer` and reading off what it did, not from what each window was
picked to demonstrate. That distinction is not academic here. An earlier capture
labelled three windows two-burst, single-burst and flipped using a much looser
clustering rule, and when they were replayed through the production clusterer
two of the three resolved on an interleaved opposite-side print that the loose
rule had never looked at.

**Each window asserts a SEQUENCE, not one episode.** The detector resolves a
campaign and is immediately able to open the next one, and three of these
windows exercise exactly that. A window's row list is therefore the whole of
what the detector produced over it, in order.

**What a replay here does and does not prove.** The prints are real GCZ6 and
ESU6 tape filtered to `source='live'` and to the size floor the runner applies,
and the regimes are the real `svi_metrics` series over each window rather than
one row held flat, so the quiet gate is exercised against regimes that actually
change mid-window. What it does not claim is that these campaigns were logged in
production: the episode layer is log-only and was not running over this tape.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import pytest

from booksmart.config import load_concentration_config
from booksmart.episodes.detectors.loading import (
    CAMPAIGN_WINDOW_S,
    LARGE_PRINT_MIN_CONTRACTS,
    LEVEL_IDENTITY_BAND_TICKS,
    LoadingDetector,
)
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict

_FIXTURE = Path(__file__).resolve().parents[1] / "fixtures" / "loading_tape.json"

# Both products' tick sizes, stated here rather than resolved from a profile,
# because the fixture is two instruments and the profile loader would drag a
# template file into a test whose subject is the detector.
_TICK = {"GCZ6": 0.10, "ESU6": 0.25}


def _episode(name: str) -> dict:
    episodes = json.loads(_FIXTURE.read_text(encoding="utf-8"))["episodes"]
    return next(item for item in episodes if item["name"] == name)


def _detector(episode: dict) -> LoadingDetector:
    """Configured the way `main.py` configures the live clusterer.

    `price_anchor="last"` and `close_on_opposite=False` are the production
    settings and both change what counts as a burst, so a test that took the
    dataclass defaults would be pinning a clusterer nothing runs.
    """
    return LoadingDetector(
        instrument=episode["instrument"],
        config=load_concentration_config(
            None,
            price_anchor="last",
            close_on_opposite=False,
            tick_size=_TICK[episode["instrument"]],
        ),
    )


def _replay_aggressive(episode: dict) -> list[EpisodeEvent]:
    """Merge the prints and the regime series into one tape-ordered stream.

    A regime published at the same instant as a print applies to it: the SVI
    machine and the trade feed are different producers, and the regime is the
    state the print arrives into.
    """
    stream: list[tuple[datetime, int, str, dict]] = []
    for row in episode["large_prints"]:
        stream.append((datetime.fromisoformat(row["at"]), 1, "print", row))
    for row in episode["regimes"]:
        stream.append((datetime.fromisoformat(row["at"]), 0, "regime", row))
    stream.sort(key=lambda item: (item[0], item[1]))

    detector = _detector(episode)
    instant, confirmed = "", ""
    resolved: list[EpisodeEvent] = []
    for at, _, kind, row in stream:
        if kind == "regime":
            instant, confirmed = row["instant"], row["confirmed"]
            continue
        assert int(row["volume"]) >= LARGE_PRINT_MIN_CONTRACTS, (
            "the capture applies the runner's size floor, so anything smaller "
            "reaching the detector means the fixture query drifted"
        )
        resolved.extend(
            detector.on_trade(
                at=at,
                side=row["side"],
                price=float(row["price"]),
                volume=int(row["volume"]),
                instant_regime=instant,
                confirmed_regime=confirmed,
            )
        )
    return resolved


def _replay_passive(episode: dict) -> list[EpisodeEvent]:
    """Absorptions and sweeps only.

    The captured `large_prints` are context and are deliberately not fed. These
    two windows exist to pin the passive arm; feeding ES trades would also open
    aggressive campaigns, which is a different question and is pinned by the
    three GCZ6 windows.
    """
    stream: list[tuple[datetime, str, dict]] = []
    for row in episode["absorptions"]:
        stream.append((datetime.fromisoformat(row["at"]), "absorption", row))
    for row in episode["sweeps"]:
        stream.append((datetime.fromisoformat(row["at"]), "sweep", row))
    stream.sort(key=lambda item: item[0])

    detector = _detector(episode)
    resolved: list[EpisodeEvent] = []
    for at, kind, row in stream:
        if kind == "absorption":
            resolved.extend(
                detector.on_absorption(
                    at=at,
                    level_price=float(row["price_level"]),
                    outcome=row["outcome"],
                    absorbing_side=row["absorbing_side"],
                    instant_regime="",
                    confirmed_regime="",
                )
            )
        else:
            resolved.extend(
                detector.on_sweep(
                    at=at,
                    level_price=float(row["price_level"]),
                    outcome=row["outcome"],
                )
            )
    return resolved


def _replay(episode: dict) -> list[EpisodeEvent]:
    if episode["mode"] == "aggressive":
        return _replay_aggressive(episode)
    return _replay_passive(episode)


def _phases(event: EpisodeEvent) -> list[str]:
    return [phase for phase, _ in event.transitions]


# Each row: episode_type, verdict, side, level, opened, resolved, phases, bucket.
_AGGRESSIVE = "LOADING_AGGRESSIVE"
_PASSIVE = "LOADING_PASSIVE"

_REPLAYED: list[tuple[str, list[tuple]]] = [
    (
        # The window opens on a burst the gate refuses, because the confirmed
        # regime is DRIFT_SHORT at 19:42 and only goes NEUTRAL at 19:45. That
        # suppressed burst is the arm: it produces no row at all, and the three
        # campaigns that follow it do.
        "gcz6-loading-l1-gate-then-promote",
        [
            (_AGGRESSIVE, EpisodeVerdict.PROMOTED, "SHORT", 4709.2,
             "2026-08-24T19:48:35.962515+00:00", "2026-08-24T20:11:58.631610+00:00",
             ["BURST_ONE", "ARMED"], "NEW_YORK"),
            (_AGGRESSIVE, EpisodeVerdict.PROMOTED, "SHORT", 4708.0,
             "2026-08-24T20:11:58.651623+00:00", "2026-08-24T20:19:42.201240+00:00",
             ["BURST_ONE", "ARMED"], "NEW_YORK"),
            (_AGGRESSIVE, EpisodeVerdict.PROMOTED, "SHORT", 4706.5,
             "2026-08-24T20:50:19.696017+00:00", "2026-08-24T20:55:06.867421+00:00",
             ["BURST_ONE", "ARMED"], "NEW_YORK"),
        ],
    ),
    (
        # A SELL campaign killed by a BUY burst 277 seconds in. The BUY that
        # killed it does not then open its own episode: the regime had gone
        # DRIFT_SHORT by 08:30, so the gate refuses it too.
        "gcz6-loading-l2-invalidated",
        [
            (_AGGRESSIVE, EpisodeVerdict.INVALIDATED, "SHORT", 4695.0,
             "2026-08-24T08:25:04.085716+00:00", "2026-08-24T08:29:41.305669+00:00",
             ["BURST_ONE"], "LONDON"),
        ],
    ),
    (
        # Nothing follows the opening burst for 75 minutes, so the campaign
        # expires. The stamp is the deadline, exactly one hour after the open,
        # not the print that happened to be next.
        "gcz6-loading-l3-expired-then-promote",
        [
            (_AGGRESSIVE, EpisodeVerdict.EXPIRED, "LONG", 4309.8,
             "2026-08-07T02:58:48.814672+00:00", "2026-08-07T03:58:48.814672+00:00",
             ["BURST_ONE"], "ASIA"),
            (_AGGRESSIVE, EpisodeVerdict.PROMOTED, "SHORT", 4324.2,
             "2026-08-07T04:13:30.109917+00:00", "2026-08-07T04:14:09.750127+00:00",
             ["BURST_ONE", "ARMED"], "ASIA"),
        ],
    ),
    (
        # Two held absorptions by the same side, 26 minutes and one ES tick
        # apart, with no sweep in between. The level identity band is four ticks,
        # so 7674.25 is the same level as 7674.50 and the second one arms it.
        "esu6-loading-l4-passive-promoted",
        [
            (_PASSIVE, EpisodeVerdict.PROMOTED, "SHORT", 7674.5,
             "2026-08-20T18:28:39.581028+00:00", "2026-08-20T18:54:40.230616+00:00",
             ["ABSORB_ONE", "ARMED_PASSIVE"], "NEW_YORK"),
        ],
    ),
    (
        # The mirror: the level the sellers were holding is swept 573 seconds
        # later, which is the level giving way, so the campaign is invalidated
        # rather than left to expire.
        "esu6-loading-l5-passive-invalidated",
        [
            (_PASSIVE, EpisodeVerdict.INVALIDATED, "SHORT", 7797.5,
             "2026-08-17T15:17:06.777821+00:00", "2026-08-17T15:26:39.850858+00:00",
             ["ABSORB_ONE"], "NEW_YORK"),
        ],
    ),
]


@pytest.mark.parametrize(
    ("name", "expected"), _REPLAYED, ids=[row[0] for row in _REPLAYED]
)
def test_replayed_tape_reaches_the_verdicts_the_prints_earned(name, expected) -> None:
    resolved = _replay(_episode(name))

    assert len(resolved) == len(expected), (
        "the row list is the whole of what the window produced, in order"
    )
    for event, row in zip(resolved, expected, strict=True):
        episode_type, verdict, side, level, opened, closed, phases, bucket = row
        assert event.episode_type == episode_type
        assert event.verdict is verdict
        assert event.side == side
        assert event.level_price == pytest.approx(level)
        assert event.opened_at == datetime.fromisoformat(opened)
        assert event.resolved_at == datetime.fromisoformat(closed)
        assert _phases(event) == phases
        assert event.session_bucket == bucket


def test_a_burst_out_of_a_loud_regime_opens_nothing() -> None:
    """The quiet gate, on the arm that shows it is load-bearing.

    The first burst in l1 is a 22-lot SELL at 19:42:13, and it is the largest
    thing in the window's first six minutes. It produces no row, because the
    confirmed regime is DRIFT_SHORT. If the gate were read off the instant
    regime instead, which is NEUTRAL at that moment, this window would open one
    campaign earlier and every stamp below it would move.
    """
    episode = _episode("gcz6-loading-l1-gate-then-promote")
    first_regime = episode["regimes"][0]
    suppressed_at = datetime.fromisoformat("2026-08-24T19:42:13.533086+00:00")

    assert first_regime["confirmed"] == "DRIFT_SHORT"
    assert first_regime["instant"] == "NEUTRAL"
    resolved = _replay(episode)
    assert resolved, (
        "the campaigns after the gate reopens must still be logged, or this "
        "arm passes for the wrong reason"
    )
    assert min(event.opened_at for event in resolved) > suppressed_at


def test_the_rows_carry_the_burst_definition_that_produced_them() -> None:
    """The clusterer's own parameters ride on the row, not a copy of them.

    DE-8 asks which arming count is right, and the answer is only readable if a
    row says what a burst meant when it was written. The window and the size
    floor are stated priors too, so they travel the same way.
    """
    config = load_concentration_config(
        None, price_anchor="last", close_on_opposite=False, tick_size=_TICK["GCZ6"]
    )
    event = _replay(_episode("gcz6-loading-l1-gate-then-promote"))[0]

    assert event.priors["burst_timeout_seconds"] == config.burst_timeout_seconds
    assert event.priors["price_tolerance_ticks"] == config.price_tolerance_ticks
    assert event.priors["large_print_min_contracts"] == LARGE_PRINT_MIN_CONTRACTS
    assert event.priors["campaign_window_s"] == CAMPAIGN_WINDOW_S
    assert event.priors["arming_burst_count"] == 2


def test_the_passive_rows_carry_the_level_band() -> None:
    event = _replay(_episode("esu6-loading-l4-passive-promoted"))[0]

    assert event.priors["level_identity_band_ticks"] == LEVEL_IDENTITY_BAND_TICKS
    assert event.priors["campaign_window_s"] == CAMPAIGN_WINDOW_S


def test_both_de8_arming_definitions_are_computable_from_the_rows() -> None:
    """DE-8 wants one-burst and two-burst arming compared, and this is the whole
    of what that costs: two counts over one log, no extra column.

    The two-burst definition is the PROMOTED rows. The single-burst definition
    is every row, because an episode opens on its first burst whatever it later
    resolves to, and a resolved episode always writes one. The equivalent SQL
    against `pattern_episodes` is::

        SELECT count(*) FILTER (WHERE verdict = 'PROMOTED') AS two_burst,
               count(*)                                    AS single_burst
          FROM pattern_episodes
         WHERE episode_type = 'LOADING_AGGRESSIVE';

    A still-open campaign is in neither count, which is the one honest gap: it
    has opened but not written. Over the 21-day GCZ6 selection run behind this
    fixture the same two counts were 81 and 186.
    """
    rows = [
        event
        for name, _ in _REPLAYED
        for event in _replay(_episode(name))
        if event.episode_type == _AGGRESSIVE
    ]

    single_burst = len(rows)
    two_burst = sum(1 for event in rows if event.verdict is EpisodeVerdict.PROMOTED)

    assert (single_burst, two_burst) == (6, 4)

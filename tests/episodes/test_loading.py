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
from datetime import datetime, timedelta, timezone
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


def test_every_aggressive_row_says_how_big_the_prints_that_made_it_were() -> None:
    """The observed half of the size floor, and it is the half the priors cannot
    give.

    `large_print_min_contracts` says what the gate was; a row that does not also
    say what arrived cannot tell a campaign opened on a 20-lot from one opened on
    a 200-lot, so DE-8 can compare arming counts and nothing can ask whether 20
    is the right floor. Which keys are present is part of the answer: an EXPIRED
    campaign never had a second burst, and recording a zero there would put a
    fabricated print into the very distribution this exists to measure.
    """
    rows = [
        event
        for name, _ in _REPLAYED
        for event in _replay(_episode(name))
        if event.episode_type == _AGGRESSIVE
    ]
    assert len(rows) == 6

    for event in rows:
        expected = {"first_burst_contracts"}
        if event.verdict is not EpisodeVerdict.EXPIRED:
            expected.add("second_burst_contracts")
        assert set(event.observed) == expected, event.verdict
        for value in event.observed.values():
            assert isinstance(value, int)
            assert value >= LARGE_PRINT_MIN_CONTRACTS


# --- The boundaries and the branches real tape does not reach -----------------
#
# Forced by mutation. Six mutants survived the replayed windows above, and every
# one of them is a case the captured tape happens not to contain: an event
# landing exactly on a deadline or exactly on the band edge, a print straddling a
# roll, an absorption that failed, a sweep that did not break. A window is
# evidence about the population it was drawn from, which is why these are
# hand-built rather than captured - the population is the reason they are
# missing.

_AT = datetime(2026, 8, 24, 19, 0, tzinfo=timezone.utc)


def _built(instrument: str) -> LoadingDetector:
    return LoadingDetector(
        instrument=instrument,
        config=load_concentration_config(
            None,
            price_anchor="last",
            close_on_opposite=False,
            tick_size=_TICK[instrument],
        ),
    )


def _open_aggressive(
    detector: LoadingDetector,
    at: datetime,
    price: float = 4620.0,
    *,
    side: str = "BUY",
    volume: int = 25,
):
    return detector.on_trade(
        at=at,
        side=side,
        price=price,
        volume=volume,
        instant_regime="NEUTRAL",
        confirmed_regime="NEUTRAL",
    )


def _hold(detector: LoadingDetector, at: datetime, price: float, outcome: str = "HELD"):
    return detector.on_absorption(
        at=at,
        level_price=price,
        outcome=outcome,
        absorbing_side="SELL",
        instant_regime="NEUTRAL",
        confirmed_regime="NEUTRAL",
    )


def test_an_event_landing_exactly_on_the_deadline_expires() -> None:
    """The window is closed at its own edge, and only an event ON the edge says
    which side it falls.

    Every expiry in the replayed windows above is noticed by a print well past
    the deadline, so all of them pass on an exclusive comparison as readily as on
    an inclusive one. The stamp is what makes this matter beyond a tick of
    latency: an expiry is written AT the deadline, so an off-by-one here does not
    move the row's timestamp, it decides whether the row exists on this event or
    on some later one.
    """
    detector = _built("GCZ6")
    assert _open_aggressive(detector, _AT) == []

    resolved = detector.on_bar(closed_at=_AT + timedelta(seconds=CAMPAIGN_WINDOW_S))

    assert [event.verdict for event in resolved] == [EpisodeVerdict.EXPIRED]
    assert resolved[0].resolved_at == _AT + timedelta(seconds=CAMPAIGN_WINDOW_S)


def test_a_roll_clears_the_clusterer_so_no_burst_spans_two_contracts() -> None:
    """The roll resolves the campaign, and it also has to forget the prints.

    The second print here is two seconds after the first at the same price, which
    is well inside the burst timeout and the price tolerance, so a clusterer that
    survived the roll would read it as extending the retired contract's burst.
    That is not merely a stale burst: because a campaign opens on a burst START,
    an extended burst opens nothing, so the first print on the new contract would
    be swallowed silently rather than logged as the campaign it is.
    """
    detector = _built("GCZ6")
    _open_aggressive(detector, _AT)

    rolled = detector.reset(at=_AT + timedelta(seconds=1), new_instrument="GCG7")
    assert [event.verdict for event in rolled] == [EpisodeVerdict.INVALIDATED]

    assert _open_aggressive(detector, _AT + timedelta(seconds=2)) == []
    tracked = detector.aggressive.tracked
    assert tracked is not None
    assert tracked.instrument == "GCG7"
    assert tracked.opened_at == _AT + timedelta(seconds=2)


def test_a_hold_exactly_at_the_band_edge_still_arms_the_campaign() -> None:
    """The band is inclusive at its own edge, and ES is the instrument that can
    say so exactly: four ticks of 0.25 is 1.00, and both prices below are
    representable, so the comparison is the rule rather than a rounding artefact.

    The replayed l4 window arms at one tick of drift, a quarter of the band, so
    it passes whichever way the edge falls.
    """
    detector = _built("ESU6")
    assert _hold(detector, _AT, 7674.5) == []

    resolved = _hold(detector, _AT + timedelta(seconds=60), 7675.5)

    assert [event.verdict for event in resolved] == [EpisodeVerdict.PROMOTED]
    assert _phases(resolved[0]) == ["ABSORB_ONE", "ARMED_PASSIVE"]


def test_a_hold_outside_the_band_neither_arms_nor_reopens() -> None:
    """The other half of the same rule, and it fails in two directions at once.

    A same-side hold at a different level is a different level being defended.
    Arming on it would merge two campaigns into one row; reopening on it would
    discard the campaign already in flight with no row at all, which is the
    denominator hole locked decision 3 rules against. The assertion is on the
    tracked candidate rather than on the absence of a row, because the second
    failure produces no row either.
    """
    detector = _built("ESU6")
    _hold(detector, _AT, 7674.5)

    assert _hold(detector, _AT + timedelta(seconds=60), 7680.0) == []

    tracked = detector.passive.tracked
    assert tracked is not None
    assert tracked.opened_at == _AT
    assert tracked.level_price == pytest.approx(7674.5)


@pytest.mark.parametrize("outcome", ["BROKEN", "REJECTED"])
def test_an_absorption_that_did_not_hold_opens_nothing(outcome) -> None:
    """The detector's subject is a level being DEFENDED, and the same detector
    publishes all three outcomes on that axis. A level that broke, or one whose
    absorption was rejected, is the opposite evidence, so admitting either would
    log the pattern's own counterexample as an instance of it."""
    detector = _built("ESU6")

    assert _hold(detector, _AT, 7674.5, outcome=outcome) == []
    assert detector.passive.tracked is None


def test_a_sweep_that_did_not_break_leaves_the_campaign_open() -> None:
    """What contradicts a passive campaign is the level GIVING WAY, not a sweep
    arriving near it.

    The live sweep detector emits only ``BROKEN`` today, so this arm pins the
    rule rather than a case the feed currently produces. It is worth pinning
    anyway: the field is a plain string carrying an outcome vocabulary that has
    already grown once on the absorption side, and the direction of the failure
    is the expensive one, killing a campaign on evidence that the level held.
    """
    detector = _built("ESU6")
    _hold(detector, _AT, 7674.5)

    resolved = detector.on_sweep(
        at=_AT + timedelta(seconds=60), level_price=7674.5, outcome="HELD"
    )

    assert resolved == []
    assert detector.passive.tracked is not None


# --- The size of each burst, on the three verdicts ----------------------------
# Every print below is a distinct size well clear of the 20-lot floor, so a row
# reporting the floor, the other burst, or a count would differ from all three.

_SECOND_BURST_AT = _AT + timedelta(seconds=60)


def test_a_promoted_campaign_reports_both_bursts_that_armed_it() -> None:
    detector = _built("GCZ6")
    _open_aggressive(detector, _AT, volume=25)

    (event,) = _open_aggressive(detector, _SECOND_BURST_AT, volume=60)

    assert event.verdict is EpisodeVerdict.PROMOTED
    assert event.observed == {
        "first_burst_contracts": 25,
        "second_burst_contracts": 60,
    }


def test_the_burst_that_contradicted_a_campaign_is_the_one_recorded() -> None:
    """An opposite burst is not part of the campaign, and its size is still the
    reading that matters: a campaign killed by a 40-lot and one killed by a
    400-lot are different events, and the verdict alone says neither."""
    detector = _built("GCZ6")
    _open_aggressive(detector, _AT, volume=25)

    (event,) = _open_aggressive(
        detector, _SECOND_BURST_AT, side="SELL", volume=40
    )

    assert event.verdict is EpisodeVerdict.INVALIDATED
    assert event.observed == {
        "first_burst_contracts": 25,
        "second_burst_contracts": 40,
    }


def test_an_expired_campaign_reports_only_the_burst_it_had() -> None:
    """The censored tail: campaigns whose second burst never came are what a
    sample of promotions cannot contain, so this is the arm that lets the floor
    be argued DOWN as well as up."""
    detector = _built("GCZ6")
    _open_aggressive(detector, _AT, volume=25)

    (event,) = detector.on_bar(closed_at=_AT + timedelta(seconds=CAMPAIGN_WINDOW_S))

    assert event.verdict is EpisodeVerdict.EXPIRED
    assert event.observed == {"first_burst_contracts": 25}

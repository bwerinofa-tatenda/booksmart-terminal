"""LEVEL_RESOLUTION replayed against real stored tape (section 8(e)).

`tests/fixtures/level_resolution_tape.json` was captured by
`scripts/extract_level_resolution_fixture.py`, which records how the four
windows were chosen. As with LOADING, the fixture carries no expected verdict:
the expectations below were derived by applying the approved OPEN gate to the
captured rows, not from what each window was picked to demonstrate.

**Three of the four windows produce nothing, and that is the point of keeping
them.** Each is real GC tape that looks like the pattern from a distance: a large
print, at a tracked level, with the confirmed regime trending. Each fails the one
clause section 8(e) turns on, which is that the aggressor has to be the trend
side. Window 1 is a short attacking a support inside an uptrend; windows 2 and 4
are buyers defending a support inside a downtrend. A gate loose enough to open
any of them would be logging a different pattern under this name, so the negative
windows pin the gate more usefully than a third positive one would.

**Both PROMOTED branches are hand-built, and this is a real weakness in the
evidence rather than a convenience.** The two branches that matter most, the
break and the repeated hold, have no real-tape episode here at all. GC's
confirmed regime is trending on about 1% of `svi_metrics` rows over 30 days, in
two windows across 14 days, and exactly one of the thirteen large in-band prints
inside those two windows passes the gate. That one expires. Three of the thirteen
would have opened and resolved BROKEN had a regime or a level role gone the other
way; all three were probed against the production database and all three are
dead. So the alternative to hand-building was to weaken the gate until the
fixture yielded rows, which is letting the fixture design the detector. The
rarity is recorded in `docs/market-dynamics-ledger.md` as a finding about the
tape, and re-cutting the positives is a job for a later capture over more days.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.episodes.detectors.level_resolution import LevelResolutionDetector
from booksmart.episodes.detectors.loading import LARGE_PRINT_MIN_CONTRACTS
from booksmart.episodes.events import EpisodeEvent, EpisodeVerdict

_FIXTURE = (
    Path(__file__).resolve().parents[1] / "fixtures" / "level_resolution_tape.json"
)

# One product in this capture. Stated here rather than resolved from a profile,
# for the reason the LOADING replay states: the subject is the detector, and the
# profile loader would drag a template file into the test to answer it.
_TICK = {"GCZ6": 0.10}


def _episode(name: str) -> dict:
    episodes = json.loads(_FIXTURE.read_text(encoding="utf-8"))["episodes"]
    return next(item for item in episodes if item["name"] == name)


def _minute_closes(first: datetime, last: datetime) -> Iterator[datetime]:
    """The heartbeat the runner's `_close_minute` supplies in production.

    It is not decoration. The deadline is the detector's only way to finish an
    episode nobody answered, and a bar is its only clock; window 3's last
    captured event is at 02:56:55 while its deadline is at 03:02:40, so without
    these the one row the fixture earns would never be written. Running to the
    last event plus the deadline guarantees every candidate the window can open
    reaches its own.
    """
    at = first.replace(second=0, microsecond=0) + timedelta(minutes=1)
    end = last + timedelta(seconds=LevelResolutionDetector.RESOLUTION_DEADLINE_S)
    while at <= end:
        yield at
        at += timedelta(minutes=1)


def _replay(episode: dict) -> list[EpisodeEvent]:
    """Merge the print, the sweeps, the absorptions and the markers into one
    tape-ordered stream, with a minute close between each pair of minutes.

    A bar closing at stamp T sorts BEFORE anything else stamped at T, because it
    reports the minute that ended there. The level and the regime are the rows
    the capture found in force at the print, so they are read once rather than
    replayed as a series: this fixture holds one candidate print per window.
    """
    detector = LevelResolutionDetector(
        instrument=episode["instrument"], tick_size=_TICK[episode["instrument"]]
    )
    stream: list[tuple[datetime, int, str, dict]] = [
        (
            datetime.fromisoformat(episode["opening_print"]["at"]),
            1,
            "print",
            episode["opening_print"],
        )
    ]
    for kind in ("sweeps", "absorptions", "markers"):
        for row in episode[kind]:
            stream.append((datetime.fromisoformat(row["at"]), 1, kind[:-1], row))
    stamps = [item[0] for item in stream]
    for closed_at in _minute_closes(min(stamps), max(stamps)):
        stream.append((closed_at, 0, "bar", {}))
    stream.sort(key=lambda item: (item[0], item[1]))

    resolved: list[EpisodeEvent] = []
    for at, _, kind, row in stream:
        if kind == "bar":
            resolved.extend(detector.on_bar(closed_at=at))
        elif kind == "print":
            assert int(row["volume"]) >= LARGE_PRINT_MIN_CONTRACTS, (
                "the capture applies the runner's size floor, so anything "
                "smaller reaching the detector means the fixture query drifted"
            )
            resolved.extend(
                detector.on_trade(
                    at=at,
                    side=row["side"],
                    level_price=float(episode["level_price"]),
                    level_role=episode["level_role"],
                    match_band_ticks=episode["level"]["zone_width_ticks"] / 2,
                    min_contracts=LARGE_PRINT_MIN_CONTRACTS,
                    instant_regime=episode["regime"]["instant"],
                    confirmed_regime=episode["regime"]["confirmed"],
                )
            )
        elif kind == "sweep":
            resolved.extend(
                detector.on_sweep(
                    at=at,
                    level_price=float(row["price_level"]),
                    outcome=row["outcome"],
                )
            )
        elif kind == "absorption":
            resolved.extend(
                detector.on_absorption(
                    at=at,
                    price_level=float(row["price_level"]),
                    outcome=row["outcome"],
                )
            )
        else:
            resolved.extend(
                detector.on_marker(
                    at=at, state=row["state"], price_level=float(row["price_level"])
                )
            )
    return resolved


def _phases(event: EpisodeEvent) -> list[str]:
    return [phase for phase, _ in event.transitions]


# Each row: verdict, side, level, opened, resolved, phases, bucket.
_REPLAYED: list[tuple[str, list[tuple]]] = [
    (
        # A 45-lot SELL straight into a support, with the confirmed regime
        # TRENDING_LONG. The size, the level and the trend are all there; the
        # seller is not the trend side, so this is a counter-trend hit rather
        # than the trend asking a question, and it opens nothing.
        "gcz6-levelres-r1-break-sell-support",
        [],
    ),
    (
        # The mirror error, and the one that would be easiest to admit by
        # accident: TRENDING_SHORT and a support really is the pairing the gate
        # wants, but the aggressor is a 33-lot BUY. Buying a support in a
        # downtrend is the level being defended, which belongs to LOADING.
        "gcz6-levelres-r1-break-buy-support",
        [],
    ),
    (
        # The only window in the capture that passes the gate: a 24-lot SELL at
        # a support the sellers are trending into. The level is defended once, 14
        # seconds later, and then nothing answers it for the rest of the window,
        # so it expires with the defence recorded. The stamp is the deadline,
        # 900 seconds after the open, not the last event.
        "gcz6-levelres-r2-hold-sell-support",
        [
            (EpisodeVerdict.EXPIRED, "SHORT", 4690.0,
             "2026-08-25T02:47:40.992354+00:00", "2026-08-25T03:02:40.992354+00:00",
             ["CONTESTED", "DEFENDED_ONCE"], "ASIA"),
        ],
    ),
    (
        # The largest print in the capture, 84 lots, and it opens nothing for the
        # same reason as window 2. Size is not the gate.
        "gcz6-levelres-r3-neither-buy-support",
        [],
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
        verdict, side, level, opened, closed, phases, bucket = row
        assert event.episode_type == "LEVEL_RESOLUTION"
        assert event.verdict is verdict
        assert event.side == side
        assert event.level_price == pytest.approx(level)
        assert event.opened_at == datetime.fromisoformat(opened)
        assert event.resolved_at == datetime.fromisoformat(closed)
        assert _phases(event) == phases
        assert event.session_bucket == bucket


def test_the_negative_windows_are_refused_for_the_reason_claimed() -> None:
    """The three empty rows above are only evidence if they are empty because of
    the side gate.

    An empty list is the weakest assertion in the file: a detector that opened
    nothing ever would pass all three. So replay window 2 again with its own
    stamps, its own level and its own regime, changing exactly one field, and
    require that the row it refused appears. Anything else that could have
    suppressed it, the level role, the trending regime, the size floor, the band,
    is held at the value the tape had.
    """
    episode = _episode("gcz6-levelres-r1-break-buy-support")
    assert episode["opening_print"]["side"] == "BUY"
    assert episode["level_role"] == "support"
    assert episode["regime"]["confirmed"] == "TRENDING_SHORT"
    assert _replay(episode) == []

    flipped = json.loads(json.dumps(episode))
    flipped["opening_print"]["side"] = "SELL"

    resolved = _replay(flipped)
    assert [event.verdict for event in resolved] == [EpisodeVerdict.PROMOTED]
    assert _phases(resolved[0]) == ["CONTESTED", "DEFENDED_ONCE", "RESOLVED_HOLD"], (
        "the flip does not merely open a row, it resolves one on the window's "
        "own markers: the level is defended at 02:53:55 and absorbs again at "
        "02:57:55, both inside the deadline"
    )
    assert resolved[0].resolved_at == datetime.fromisoformat(
        "2026-08-25T02:57:55.591199+00:00"
    )
    assert resolved[0].resolved_at < datetime.fromisoformat(
        flipped["sweeps"][0]["at"]
    ), (
        "and it answers HOLD rather than BREAK, six minutes before the sweep "
        "that eventually breaks this support: the first answer is the answer"
    )


# The hand-built arms. One stamp, one level, one band, so each arm differs from
# its neighbours in the thing it is testing and in nothing else.
_AT = datetime(2026, 8, 24, 19, 0, tzinfo=timezone.utc)
_LEVEL = 4690.0
_BAND_TICKS = 10.0


def _built() -> LevelResolutionDetector:
    return LevelResolutionDetector(instrument="GCZ6", tick_size=_TICK["GCZ6"])


def _contest(
    detector: LevelResolutionDetector,
    *,
    at: datetime | None = None,
    side: str = "SELL",
    level_price: float = _LEVEL,
    level_role: str = "support",
    confirmed_regime: str = "TRENDING_SHORT",
) -> list[EpisodeEvent]:
    """A large print the runner has matched to a level, at the gate's happy path
    unless an argument says otherwise."""
    return detector.on_trade(
        at=at if at is not None else _AT,
        side=side,
        level_price=level_price,
        level_role=level_role,
        match_band_ticks=_BAND_TICKS,
        min_contracts=LARGE_PRINT_MIN_CONTRACTS,
        instant_regime=confirmed_regime,
        confirmed_regime=confirmed_regime,
    )


def test_a_broken_sweep_at_the_level_resolves_it_to_a_break() -> None:
    """Planning decision 2: the bus-visible real break is `SweepEvent` BROKEN.

    Planning decision 4 is the other half, and it is what this arm reads: the
    answer rides in the terminal phase rather than in the verdict, so a break and
    a hold are both PROMOTED and are told apart by `RESOLVED_BREAK`.
    """
    detector = _built()
    assert _contest(detector) == [], "opening a candidate writes no row"

    resolved = detector.on_sweep(
        at=_AT + timedelta(seconds=120), level_price=4690.2, outcome="BROKEN"
    )

    assert len(resolved) == 1
    event = resolved[0]
    assert event.verdict is EpisodeVerdict.PROMOTED
    assert event.side == "SHORT"
    assert event.level_price == pytest.approx(_LEVEL)
    assert event.resolved_at == _AT + timedelta(seconds=120)
    assert _phases(event) == ["CONTESTED", "RESOLVED_BREAK"]
    assert detector.tracked == [], "a resolved candidate stops being tracked"


def test_a_second_defence_resolves_it_to_a_hold() -> None:
    """Section 8(e)'s reversal case, and the repetition is the whole of it.

    One defence is a level doing its job. "Holds repeatedly with the aggression
    absorbed" is the sentence, so the first hold advances the phase and only the
    second one answers the question. The two signals are deliberately of
    different kinds, an absorption and a marker, because the rule counts
    defences rather than counting either producer.
    """
    detector = _built()
    _contest(detector)

    first = detector.on_absorption(
        at=_AT + timedelta(seconds=60), price_level=_LEVEL, outcome="HELD"
    )
    assert first == [], "one defence advances the phase, it does not answer"

    resolved = detector.on_marker(
        at=_AT + timedelta(seconds=180), state="DEFENDED_LEVEL", price_level=4690.1
    )

    assert len(resolved) == 1
    event = resolved[0]
    assert event.verdict is EpisodeVerdict.PROMOTED
    assert event.resolved_at == _AT + timedelta(seconds=180)
    assert _phases(event) == ["CONTESTED", "DEFENDED_ONCE", "RESOLVED_HOLD"]


def test_a_second_print_at_the_same_level_does_not_open_a_second_episode() -> None:
    """One open per level band.

    A trend arriving at a level arrives in prints, not in one print, so without
    this the busiest levels, which are the ones worth logging, would produce a
    row per print and every base rate computed off the log would be weighted by
    print count.
    """
    detector = _built()
    _contest(detector)
    _contest(detector, at=_AT + timedelta(seconds=30), level_price=4690.3)

    assert len(detector.tracked) == 1
    assert detector.tracked[0].candidate.opened_at == _AT, (
        "and it is the FIRST print that is kept: a later one replacing it would "
        "restart the deadline every time the trend hit the level again"
    )


def test_an_unanswered_contest_expires_at_the_deadline() -> None:
    detector = _built()
    _contest(detector)
    deadline = _AT + timedelta(
        seconds=LevelResolutionDetector.RESOLUTION_DEADLINE_S
    )

    assert detector.on_bar(closed_at=deadline - timedelta(seconds=1)) == []
    resolved = detector.on_bar(closed_at=deadline + timedelta(minutes=3))

    assert len(resolved) == 1
    assert resolved[0].verdict is EpisodeVerdict.EXPIRED
    assert resolved[0].resolved_at == deadline, (
        "stamped at the deadline, not at the bar that happened to notice it"
    )


def test_the_rows_carry_the_gate_that_produced_them() -> None:
    """Every prior here is a rule that could move, and a row that does not say
    which rule it was written under cannot be re-cut against a different one.

    `level_role` is the odd one out and is the reason this arm exists.
    `liquidity_key_levels` alternates support and resistance at one price about
    once a minute while price crosses it, so which side of a flicker a print
    landed on can decide whether there is a row at all. Recording it lets a later
    session ask how many opens turned on that, which is planning decision 2's
    re-labelability rule applied one pattern along.
    """
    detector = _built()
    _contest(detector)
    event = detector.on_sweep(
        at=_AT + timedelta(seconds=120), level_price=_LEVEL, outcome="BROKEN"
    )[0]

    assert event.priors["resolution_deadline_s"] == (
        LevelResolutionDetector.RESOLUTION_DEADLINE_S
    )
    assert event.priors["hold_signals_required"] == (
        LevelResolutionDetector.HOLD_SIGNALS_REQUIRED
    )
    assert event.priors["match_band_ticks"] == _BAND_TICKS
    assert event.priors["min_contracts"] == LARGE_PRINT_MIN_CONTRACTS
    assert event.priors["level_role"] == "support"


def test_a_roll_invalidates_what_is_in_flight() -> None:
    """The only rule that says no to this pattern.

    Both real answers are PROMOTED, so INVALIDATED keeps the meaning
    `events.py` documents for it: a rule refused the episode, rather than the
    market having answered it. A contract roll is that rule.
    """
    detector = _built()
    _contest(detector)

    resolved = detector.reset(at=_AT + timedelta(minutes=5), new_instrument="GCG7")

    assert [event.verdict for event in resolved] == [EpisodeVerdict.INVALIDATED]
    assert resolved[0].instrument == "GCZ6", (
        "the row belongs to the contract it was opened on"
    )
    assert detector.instrument == "GCG7"
    assert detector.tracked == []


# The arms below were added by the mutation pass, each because a mutation of the
# named line survived every arm above it. Two shapes recur and both are worth
# naming, because neither is visible from reading a green suite.
#
# A REFUSAL arm carries its own control: the same call with one field moved back
# to the value that passes. Without it the arm is satisfied by a detector that
# refuses everything, which is what a half-written gate does.
#
# A BOUNDARY arm sits exactly ON the comparison. Arms either side of a threshold
# pin which side each case falls on; only an arm on the line pins where the line
# is, so `<=` and `<` are indistinguishable until one exists.


def test_only_a_trending_regime_asks_the_question() -> None:
    """Section 8(e) is about a trend arriving somewhere, so the gate opens on the
    two trending regimes and on nothing else.

    Without this the regime lookup can acquire a default and every quiet-tape
    seller into a support becomes a contest, which is LOADING's pattern wearing
    this one's name.
    """
    detector = _built()

    for regime in ("NEUTRAL", "CHOPPY", "DRIFT_SHORT", "TRANSITION"):
        assert _contest(detector, confirmed_regime=regime) == []
        assert detector.tracked == [], f"{regime} is not a trend arriving anywhere"

    _contest(detector, confirmed_regime="TRENDING_SHORT")
    assert len(detector.tracked) == 1, "and the same print in a trend does open one"


def test_a_sell_at_resistance_is_not_an_attack_on_it() -> None:
    """The role limb of the gate, on its own.

    The aggressor and the trend both pass here and only the role is wrong: in a
    downtrend the sellers are attacking the support below, and a sale into the
    resistance above is the trend being capped rather than a level being asked a
    question. A gate reading the aggressor alone would open on both.
    """
    detector = _built()

    assert _contest(detector, level_role="resistance") == []
    assert detector.tracked == []

    _contest(detector, level_role="support")
    assert len(detector.tracked) == 1, "the same print at the attacked role opens one"


def test_a_print_on_the_edge_of_the_band_is_still_the_same_level() -> None:
    """The band that decides one-open-per-level is inclusive of its own edge.

    Ten ticks of GC is a dollar, so 4691.0 is exactly on it. A band that excluded
    its edge would open a second contest on the level it is already tracking, and
    the duplicate would be invisible in the log because both rows are honest.
    """
    detector = _built()
    _contest(detector)

    _contest(detector, at=_AT + timedelta(seconds=30), level_price=_LEVEL + 1.0)

    assert len(detector.tracked) == 1


def test_an_answer_on_the_edge_of_the_band_still_answers() -> None:
    """And the same edge on the way out, because it is the same band.

    A sweep exactly a dollar off this level answers it. The two comparisons are
    written separately in the detector, so they can drift apart, and a level that
    is at itself for the purpose of opening but not for the purpose of answering
    would expire through its own break.
    """
    detector = _built()
    _contest(detector)

    resolved = detector.on_sweep(
        at=_AT + timedelta(seconds=120), level_price=_LEVEL + 1.0, outcome="BROKEN"
    )

    assert len(resolved) == 1
    assert _phases(resolved[0]) == ["CONTESTED", "RESOLVED_BREAK"]


def test_a_sweep_that_broke_nothing_is_not_an_answer() -> None:
    """Planning decision 2 names BROKEN specifically, and this is why.

    `sweep_events` carries rejected sweeps too, and a rejected sweep at a
    contested level is evidence for the OTHER answer. Reading any sweep as a
    break would turn the clearest holds in the tape into breaks.
    """
    detector = _built()
    _contest(detector)

    assert (
        detector.on_sweep(
            at=_AT + timedelta(seconds=60), level_price=_LEVEL, outcome="REJECTED"
        )
        == []
    )
    assert len(detector.tracked) == 1

    resolved = detector.on_sweep(
        at=_AT + timedelta(seconds=120), level_price=_LEVEL, outcome="BROKEN"
    )
    assert len(resolved) == 1, "and the same sweep with a real break does answer"


def test_a_bar_landing_exactly_on_the_deadline_expires() -> None:
    """The deadline is inclusive of itself.

    Minute closes land on the second, and the contest opened on a print that did
    not, so a bar falling exactly on a deadline is uncommon rather than
    impossible. An exclusive comparison would hold the row an extra minute and
    stamp it at the deadline anyway, so the log would not show the difference.
    """
    detector = _built()
    _contest(detector)
    deadline = _AT + timedelta(seconds=LevelResolutionDetector.RESOLUTION_DEADLINE_S)

    resolved = detector.on_bar(closed_at=deadline)

    assert [event.verdict for event in resolved] == [EpisodeVerdict.EXPIRED]
    assert resolved[0].resolved_at == deadline


def test_a_drain_behind_the_tape_does_not_run_time_backwards() -> None:
    """The clamp in `reset`, and it is load-bearing rather than defensive.

    A shutdown drain is called with the runtime's own stamp, which can sit behind
    the last event the detector was fed. `resolve` refuses to run time backwards
    and raises, so an unclamped drain would take the whole shutdown path down
    rather than losing one row.
    """
    detector = _built()
    _contest(detector)
    defended_at = _AT + timedelta(minutes=5)
    detector.on_absorption(at=defended_at, price_level=_LEVEL, outcome="HELD")

    resolved = detector.reset(at=_AT + timedelta(minutes=1))

    assert [event.verdict for event in resolved] == [EpisodeVerdict.INVALIDATED]
    assert resolved[0].resolved_at == defended_at, (
        "clamped forward to the last transition, not to the stamp the drain "
        "happened to be holding"
    )


# The deadline seen from the OTHER three handlers, and the producers that reach
# them out of order. Every arm above expires a contest through `on_bar`, which
# is the runner's minute clock; these are the windows that clock does not cover.
# A bar closes only when a trade arrives in a later minute, and a sweep, an
# absorption and a marker all come off the book without needing a print, so
# between a deadline and the next minute's first print the contest is reachable
# by three handlers and unreachable by its own clock. On quiet tape that window
# has no upper bound.
#
# Found by the P3 phase review at `docs/p3-episode-detectors-phase-review.md`
# (F1, F2, F3), which is also where the runner-level consequence is traced.


@pytest.mark.parametrize("route", ["sweep", "absorption", "marker"])
def test_an_event_past_the_deadline_expires_rather_than_answering(route: str) -> None:
    """A contest cannot be answered after its own deadline has passed.

    The row otherwise reports PROMOTED while carrying
    `"resolution_deadline_s": 900.0` and a duration longer than it, and the
    contamination is not random: it moves the break-versus-hold split by exactly
    the population that should have expired. BREAK_ACCEPT already guards this
    (`test_an_acceptance_past_the_deadline_does_not_promote`); this is the same
    guard on the three handlers that can answer a contest.
    """
    detector = _built()
    _contest(detector)
    deadline = _AT + timedelta(seconds=LevelResolutionDetector.RESOLUTION_DEADLINE_S)
    late = deadline + timedelta(seconds=20)

    if route == "sweep":
        resolved = detector.on_sweep(at=late, level_price=_LEVEL, outcome="BROKEN")
    elif route == "absorption":
        resolved = detector.on_absorption(at=late, price_level=_LEVEL, outcome="HELD")
    else:
        resolved = detector.on_marker(
            at=late, state="DEFENDED_LEVEL", price_level=_LEVEL
        )

    assert [event.verdict for event in resolved] == [EpisodeVerdict.EXPIRED]
    assert _phases(resolved[0]) == ["CONTESTED"], (
        "and the late event records no phase either: it arrived after the "
        "question stopped being open"
    )
    assert resolved[0].resolved_at == deadline
    assert detector.tracked == []


def test_a_bar_after_a_late_defence_does_not_run_time_backwards() -> None:
    """The blocker, and the reason the deadline check belongs in the handlers.

    Without it a first defence landing in the post-deadline window records
    `DEFENDED_ONCE` past the deadline, and the next bar close then tries to
    resolve the contest AT the deadline, which `resolve` refuses. The raise is
    not one lost row: `_close` resolves before removing, so the contest stays
    tracked and re-raises on every minute close, and the exception escapes
    `_close_minute` before the runner advances its own bar clock, which stops
    every other detector's deadline too. `EventBus` swallows it.
    """
    detector = _built()
    _contest(detector)
    deadline = _AT + timedelta(seconds=LevelResolutionDetector.RESOLUTION_DEADLINE_S)

    detector.on_marker(
        at=deadline + timedelta(seconds=20),
        state="DEFENDED_LEVEL",
        price_level=_LEVEL,
    )

    assert detector.on_bar(closed_at=deadline + timedelta(seconds=40)) == [], (
        "the marker already expired it, so the bar has nothing left to resolve"
    )
    assert detector.tracked == []


def test_two_defences_arriving_out_of_order_still_resolve_the_hold() -> None:
    """The two producers are not ordered against each other.

    An `AbsorptionEvent` and a `LiquidityMarkerEvent` both reach `_defended`,
    from `runner.on_absorption` and `runner.on_marker`, and nothing sequences
    them the way the trade path sequences prints. `stop_run_reclaim` clamps the
    same call for the same reason. Unclamped, `holds` is already incremented
    when `advance` raises, so the contest survives holding an answer it never
    recorded and is later written EXPIRED: a verdict the tape did not produce.
    """
    detector = _built()
    _contest(detector)
    first = _AT + timedelta(minutes=5)
    detector.on_marker(at=first, state="DEFENDED_LEVEL", price_level=_LEVEL)

    resolved = detector.on_absorption(
        at=first - timedelta(seconds=2), price_level=_LEVEL, outcome="HELD"
    )

    assert [event.verdict for event in resolved] == [EpisodeVerdict.PROMOTED]
    assert _phases(resolved[0]) == ["CONTESTED", "DEFENDED_ONCE", "RESOLVED_HOLD"]
    assert resolved[0].resolved_at == first, (
        "clamped to the defence already recorded, not to the earlier stamp the "
        "second producer happened to carry"
    )


def test_a_defence_stamped_before_the_open_still_counts() -> None:
    """The same inversion against the OPEN rather than against a defence.

    An absorption is computed over a window and published after it closes, so
    its stamp can sit behind a print that opened a contest in between. The first
    `advance` needs the clamp for the same reason the second one does.
    """
    detector = _built()
    _contest(detector)

    assert (
        detector.on_absorption(
            at=_AT - timedelta(seconds=2), price_level=_LEVEL, outcome="HELD"
        )
        == []
    ), "one defence is not two, so nothing resolves yet"
    assert detector.tracked[0].holds == 1

    resolved = detector.on_marker(
        at=_AT + timedelta(minutes=1), state="DEFENDED_LEVEL", price_level=_LEVEL
    )

    assert [event.verdict for event in resolved] == [EpisodeVerdict.PROMOTED]
    assert _phases(resolved[0]) == ["CONTESTED", "DEFENDED_ONCE", "RESOLVED_HOLD"]


def test_two_contests_past_their_deadlines_both_expire() -> None:
    """More than one level can be under question at a time, and `_expire`
    removes from the list it is walking.

    The dedupe refuses a second contest at the SAME level, which is why every
    other arm here holds one. It says nothing about two different levels, and a
    trend that runs through several of them opens one at each. Both then expire
    on whichever event first passes the later deadline, so the sweep walks a
    copy: over the live list the first `_close` shortens it under the index and
    the second contest is skipped in silence, past its own deadline and still
    answerable.

    Asked for by the mutation pass. It is the last survivor of thirty-eight, and
    it is the fixture-boundary shape again rather than an oversight: two
    contests open at once and expiring on one event is a coincidence, and a
    captured window is a sample, so it contains none.
    """
    detector = _built()
    _contest(detector)
    _contest(detector, at=_AT + timedelta(minutes=1), level_price=_LEVEL + 10.0)
    assert len(detector.tracked) == 2, "two levels, so the dedupe does not fire"

    resolved = detector.on_bar(
        closed_at=_AT
        + timedelta(seconds=LevelResolutionDetector.RESOLUTION_DEADLINE_S)
        + timedelta(minutes=2)
    )

    assert [event.verdict for event in resolved] == [
        EpisodeVerdict.EXPIRED,
        EpisodeVerdict.EXPIRED,
    ]
    assert [event.level_price for event in resolved] == [_LEVEL, _LEVEL + 10.0]


# --- The observed half, beside the rule that reads it -------------------------


def test_the_row_carries_the_defences_the_level_actually_got() -> None:
    """`hold_signals_required` says the rule wanted two; only the observed count
    says this level supplied them. Section 8(e)'s reversal case is about how
    often a level holds, which is the count and not the rule reading it."""
    detector = _built()
    _contest(detector)
    detector.on_absorption(
        at=_AT + timedelta(seconds=60), price_level=_LEVEL, outcome="HELD"
    )

    (event,) = detector.on_marker(
        at=_AT + timedelta(seconds=180), state="DEFENDED_LEVEL", price_level=_LEVEL
    )

    assert event.observed == {"hold_signals": 2}


@pytest.mark.parametrize("defences", [0, 1], ids=["never defended", "defended once"])
def test_an_expiry_records_how_many_defences_it_saw(defences: int) -> None:
    """Zero is a reading here rather than an absence, which is why this is written
    on every exit where BREAK_ACCEPT's pair is not: the count is the detector's
    own and the whole window was watched. An empty dict would put a level that
    held once before failing in the same bucket as one nothing ever defended."""
    detector = _built()
    _contest(detector)
    for index in range(defences):
        detector.on_absorption(
            at=_AT + timedelta(seconds=60 + index),
            price_level=_LEVEL,
            outcome="HELD",
        )

    (event,) = detector.on_bar(
        closed_at=_AT + timedelta(seconds=LevelResolutionDetector.RESOLUTION_DEADLINE_S)
    )

    assert event.verdict is EpisodeVerdict.EXPIRED
    assert event.observed == {"hold_signals": defences}


def test_a_level_that_broke_undefended_says_it_was_never_defended() -> None:
    detector = _built()
    _contest(detector)

    (event,) = detector.on_sweep(
        at=_AT + timedelta(seconds=120), level_price=_LEVEL, outcome="BROKEN"
    )

    assert _phases(event) == ["CONTESTED", "RESOLVED_BREAK"]
    assert event.observed == {"hold_signals": 0}


def test_a_roll_records_the_defences_the_cut_window_had_seen() -> None:
    """A roll cuts the window rather than measuring nothing, so the count so far
    is a real reading and INVALIDATED is what says it was cut short. Both stamps
    ride on the row, so how long the level had is legible beside the count."""
    detector = _built()
    _contest(detector)
    detector.on_absorption(
        at=_AT + timedelta(seconds=60), price_level=_LEVEL, outcome="HELD"
    )

    (event,) = detector.reset(at=_AT + timedelta(seconds=120), new_instrument="GCG7")

    assert event.verdict is EpisodeVerdict.INVALIDATED
    assert event.observed == {"hold_signals": 1}
    assert detector.tracked == []

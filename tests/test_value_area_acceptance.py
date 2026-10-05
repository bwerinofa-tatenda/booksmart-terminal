"""P1.2: value-area acceptance becomes an event, on the VP.1 prior.

Today the only published state around the value edge is the excursion triple
``excursion_started_at`` / ``excursion_extreme`` / ``excursion_side``, written
into the context dict by ``ContextEngine._update_excursion_onset``. That is a
pollable state: it says price is outside value right now, and a consumer has to
ask. It also answers a different question from this one. Construction's
``_VALUE_EXCURSION_FADE`` reads it to FADE the excursion, on the premise that
price is coming back; acceptance is the opposite reading, that price went out
and STAYED, and no producer publishes it.

The prior is Q-VP.1's, in the workspace plan's own words: "acceptance is
consecutive closes outside plus volume built". Both halves are required, not
either. The numbers shipped with it are a stated prior and are logged on the
event so DE-7 can fit them from replay without a schema change, which is the
same re-labelability rule migrations 0030 to 0033 applied to the marker row.

The reaction machine's own 120 s / 150-contract gate is NOT unified away by
this; VP.1 rules that it keeps it for the S-patterns.

Written against the requirement: at the time these were committed no acceptance
tracker and no acceptance event existed.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import (
    Side,
    TradeEvent,
    ValueAreaAcceptanceEvent,
    ValueAreaExcursionEvent,
)
from booksmart.indicators.volume_profile.acceptance import ValueAreaAcceptanceTracker
from booksmart.indicators.volume_profile.config import VolumeProfileConfig
from booksmart.indicators.volume_profile.tracker import VolumeProfileTracker

_T0 = datetime(2026, 8, 24, 14, 0, 0, tzinfo=timezone.utc)
_VAL, _VAH = 3290.0, 3310.0
_ABOVE, _INSIDE, _BELOW = 3315.0, 3300.0, 3285.0


def _config(**over) -> VolumeProfileConfig:
    base = {"acceptance_min_closes": 2, "acceptance_min_volume": 150}
    base.update(over)
    return VolumeProfileConfig(**base)


def _trade(minute: int, price: float, volume: int) -> TradeEvent:
    return TradeEvent(
        instrument="GCZ6",
        exchange_timestamp=_T0 + timedelta(minutes=minute),
        price=price,
        volume=volume,
        side=Side.BUY,
    )


class _Harness:
    """Drives the tracker and counts value-area lookups.

    The lookup count is asserted on directly. The value area is handed over as a
    callable rather than per trade precisely so it is resolved once a minute
    instead of once a trade, and a count is the only thing that pins that.
    """

    def __init__(
        self, config: VolumeProfileConfig | None = None, count_rule: str = "minute"
    ) -> None:
        self.bus = EventBus()
        self.events: list[ValueAreaAcceptanceEvent] = []
        self.excursions: list[ValueAreaExcursionEvent] = []
        self.value_area_calls = 0
        # Settable, because a value area is not a constant: the participation
        # floor withdraws it on a sparse profile and it comes back later.
        self.value_area_result: tuple[float | None, float | None] = (_VAL, _VAH)

        async def _collect(event: ValueAreaAcceptanceEvent) -> None:
            self.events.append(event)

        async def _collect_excursion(event: ValueAreaExcursionEvent) -> None:
            self.excursions.append(event)

        self.bus.subscribe(ValueAreaAcceptanceEvent, _collect)
        self.bus.subscribe(ValueAreaExcursionEvent, _collect_excursion)
        self.tracker = ValueAreaAcceptanceTracker(
            config or _config(), self.bus, value_area=self._value_area, count_rule=count_rule
        )

    def _value_area(self) -> tuple[float | None, float | None]:
        self.value_area_calls += 1
        return self.value_area_result

    async def feed(self, *trades: TradeEvent) -> None:
        for trade in trades:
            self.tracker.on_trade(trade)
        await asyncio.sleep(0.02)


async def test_one_close_outside_is_not_acceptance():
    """A poke is not acceptance however much size goes through it."""
    h = _Harness()
    await h.feed(
        _trade(0, _ABOVE, 5000),
        _trade(1, _INSIDE, 1),  # closes minute 0, well past the volume floor
    )
    assert h.events == [], "one close outside cleared the gate on volume alone"


async def test_two_consecutive_closes_with_volume_are_acceptance():
    h = _Harness()
    await h.feed(
        _trade(0, _ABOVE, 100),
        _trade(1, _ABOVE + 1.0, 100),  # closes minute 0: one close, 100 built
        _trade(2, _ABOVE + 2.0, 1),  # closes minute 1: two closes, 200 built
    )

    assert len(h.events) == 1
    event = h.events[0]
    assert event.instrument == "GCZ6"
    assert event.side == "above"
    assert event.edge_price == _VAH
    assert event.consecutive_closes == 2
    assert event.volume_outside == 200
    assert event.close_price == _ABOVE + 1.0


async def test_the_volume_floor_is_required_as_well_as_the_close_count():
    """Both halves of the prior, not either. This is the arm that stops the
    event degenerating into "price has been outside for two minutes"."""
    h = _Harness()
    await h.feed(
        _trade(0, _ABOVE, 50),
        _trade(1, _ABOVE, 50),
        _trade(2, _ABOVE, 1),  # two closes outside, 100 built, floor is 150
    )
    assert h.events == [], "fired on the close count with the volume short"


async def test_a_close_back_inside_value_resets_the_run():
    """Sized so that WITHOUT the reset the last close would fire.

    Minute 0 closes outside, minute 1 closes inside, minute 2 closes outside. A
    run that ignored the re-entry would be holding two closes and 200 contracts
    by the end and would emit; a run that resets is holding one and 100.
    """
    h = _Harness()
    await h.feed(
        _trade(0, _ABOVE, 100),
        _trade(1, _INSIDE, 1),
        _trade(2, _ABOVE, 100),
        _trade(3, _ABOVE, 1),
    )
    assert h.events == [], "the run survived a close back inside value"


async def test_acceptance_fires_once_per_run():
    h = _Harness()
    await h.feed(
        _trade(0, _ABOVE, 100),
        _trade(1, _ABOVE, 100),
        _trade(2, _ABOVE, 100),  # acceptance here
        _trade(3, _ABOVE, 100),  # still outside, must not repeat
        _trade(4, _ABOVE, 100),
    )
    assert len(h.events) == 1, "acceptance re-fired on every later close"


async def test_a_side_flip_starts_a_new_run():
    """Sized so a side-blind run fires a minute EARLY, and is caught doing it.

    Above, then below, then below. A run that carries its count across the flip
    reaches two at minute 1's close; per side, the below run reaches two only at
    minute 2's close. Both emit `below` at the same edge with the same count, so
    the side and the count cannot tell them apart. The volume can: minute 0's
    5000 is deliberately unlike the two 100s, so a run that dragged it across the
    flip reports 5100 rather than 200. close_price says the same thing in the
    other currency, naming which close fired it.
    """
    h = _Harness()
    await h.feed(
        _trade(0, _ABOVE, 5000),
        _trade(1, _BELOW, 100),
        _trade(2, _BELOW - 1.0, 100),
        _trade(3, _BELOW - 2.0, 1),
    )

    assert len(h.events) == 1
    assert h.events[0].side == "below"
    assert h.events[0].edge_price == _VAL
    assert h.events[0].consecutive_closes == 2
    assert h.events[0].volume_outside == 200, "the run carried volume across the flip"
    assert h.events[0].close_price == _BELOW - 1.0, "it fired a minute early"


async def test_reset_session_clears_the_run():
    h = _Harness()
    await h.feed(_trade(0, _ABOVE, 100), _trade(1, _ABOVE, 100))
    h.tracker.reset_session()
    await h.feed(_trade(2, _ABOVE, 100))
    assert h.events == [], "the run survived reset_session"


async def test_the_event_carries_the_prior_that_was_in_force():
    """So DE-7 can fit the numbers off the log without a schema change."""
    h = _Harness(_config(acceptance_min_closes=2, acceptance_min_volume=150))
    await h.feed(
        _trade(0, _ABOVE, 100),
        _trade(1, _ABOVE, 100),
        _trade(2, _ABOVE, 1),
    )
    assert len(h.events) == 1
    assert h.events[0].min_closes == 2
    assert h.events[0].min_volume == 150
    assert h.events[0].value_area_low == _VAL
    assert h.events[0].value_area_high == _VAH


async def test_the_value_area_is_resolved_once_per_close_not_once_per_trade():
    """The callable exists for this reason and nothing else.

    compute_value_area walks every occupied bin, and this tracker sits on the
    live trade fan-out, so resolving per trade would put a full profile walk
    behind every print.
    """
    h = _Harness()
    minute_zero = [_trade(0, _ABOVE, 10) for _ in range(25)]
    await h.feed(*minute_zero, _trade(1, _ABOVE, 10))

    assert h.value_area_calls == 1, (
        f"26 trades spanning two minutes resolved the value area "
        f"{h.value_area_calls} times; one minute closed, so it must be 1"
    )


async def test_a_late_print_from_a_closed_minute_is_dropped():
    """Replay and a slow gateway both deliver these, and counting one moves a
    close that has already been judged.

    Sized so the late print does damage rather than nothing: minute 1 is open
    and outside value, and the late print is INSIDE, so a tracker that took it
    would judge minute 1 as a close back inside and clear the run.
    """
    h = _Harness()
    await h.feed(
        _trade(0, _ABOVE, 100),
        _trade(1, _ABOVE, 50),
        _trade(0, _INSIDE, 1),  # late, from a minute already closed
        _trade(2, _ABOVE, 1),  # closes minute 1: two closes, 150 built
    )

    assert len(h.events) == 1, "a late print from minute 0 rewrote minute 1's close"
    assert h.events[0].close_price == _ABOVE


async def test_acceptance_is_quiet_while_the_value_area_is_unpublished():
    """Below the participation floor get_state publishes no boundary, and there
    is no such thing as outside a boundary that does not exist."""
    h = _Harness()
    h.value_area_result = (None, None)
    await h.feed(
        _trade(0, _ABOVE, 100),
        _trade(1, _ABOVE, 100),
        _trade(2, _ABOVE, 100),
        _trade(3, _ABOVE, 100),
    )
    assert h.events == [], "acceptance was judged against a value area nobody has"


async def test_the_value_area_going_away_clears_the_run():
    """Sized so that WITHOUT the clear the last close would fire.

    A run holding one close, then a minute with no boundary, then another close
    outside. Carrying the run across the gap gives two closes and 200 contracts;
    clearing it gives one and 100.
    """
    h = _Harness()
    await h.feed(_trade(0, _ABOVE, 100), _trade(1, _ABOVE, 100))  # one close: 100
    h.value_area_result = (None, None)
    await h.feed(_trade(2, _ABOVE, 100))  # closes minute 1 with no boundary
    h.value_area_result = (_VAL, _VAH)
    await h.feed(_trade(3, _ABOVE, 1))  # closes minute 2: outside again

    assert h.events == [], "the run survived a minute with no value area"


@pytest.mark.parametrize(
    "wipe",
    [
        pytest.param(lambda vp: vp.reset_session(), id="reset_session"),
        pytest.param(lambda vp: vp.set_bin_size(2.0), id="set_bin_size"),
    ],
)
async def test_a_profile_wipe_clears_the_acceptance_run(wipe):
    """Both wipes drop the bins, so both drop the run anchored to them.

    Sized past the cheap explanation. An empty profile publishes no value area,
    so a run would clear on the no-boundary path anyway; that only holds while
    the profile STAYS empty. Here the bins refill inside the same minute, so by
    the time that minute closes there is a boundary again, and only the wipe
    itself can have cleared the run. Without it the pre-wipe close still counts
    and the last line fires.
    """
    bus = EventBus()
    seen: list[ValueAreaAcceptanceEvent] = []

    async def _collect(event: ValueAreaAcceptanceEvent) -> None:
        seen.append(event)

    bus.subscribe(ValueAreaAcceptanceEvent, _collect)
    vp = VolumeProfileTracker(
        bin_size=1.0, config=_config(min_occupied_bins=1), event_bus=bus
    )

    vp.on_trade(_trade(0, 3300.0, 10000))  # opens minute 0, one bin at 3300
    vp.on_trade(_trade(1, 3320.0, 100))  # closes minute 0 at 3300: inside value
    vp.on_trade(_trade(2, 3320.0, 100))  # closes minute 1 at 3320: one close out

    wipe(vp)

    vp.on_trade(_trade(2, 3300.0, 10000))  # same minute: the profile comes back
    vp.on_trade(_trade(2, 3320.0, 50))  # and minute 2 still closes outside it
    vp.on_trade(_trade(3, 3320.0, 1))  # closes minute 2
    await asyncio.sleep(0.02)

    assert seen == [], "the run survived a wipe of the bins it was judged against"


async def test_a_profile_below_the_participation_floor_is_never_accepted():
    """The floor get_state applies is the floor acceptance is judged against.

    Not the injected-callable arm above: this one goes through the real
    _settled_value_area, and it is the only thing standing between acceptance
    and a boundary the rest of the system refuses to publish. compute_value_area
    happily returns one on four bins; get_state calls that not an estimate.
    """
    bus = EventBus()
    seen: list[ValueAreaAcceptanceEvent] = []

    async def _collect(event: ValueAreaAcceptanceEvent) -> None:
        seen.append(event)

    bus.subscribe(ValueAreaAcceptanceEvent, _collect)
    vp = VolumeProfileTracker(
        bin_size=1.0, config=_config(min_occupied_bins=10), event_bus=bus
    )

    for price, volume in ((3299.0, 100), (3301.0, 100), (3300.0, 10000)):
        vp.on_trade(_trade(0, price, volume))
    assert vp.get_state("GCZ6")["value_area_high"] is None, (
        "precondition: the seeded profile must be below the floor"
    )

    for minute in (1, 2, 3, 4):
        vp.on_trade(_trade(minute, 3320.0, 100))
    await asyncio.sleep(0.02)

    assert seen == [], "accepted against a value area get_state will not publish"


class TestExcursionEvents:
    """P3: the two ends of the run, so BREAK_ACCEPT has a denominator.

    Acceptance alone is the numerator. An episode that opens on a started
    excursion and resolves on either outcome needs the start and the failure
    published too, and they have to come from THIS tracker rather than be
    re-derived downstream: DE-7 fits one parameter set, and two producers of the
    same geometry are free to drift apart.

    Written against the requirement: at the time these were committed the
    tracker knew both facts internally and published neither.
    """

    async def test_the_first_close_outside_starts_an_excursion(self):
        h = _Harness()
        await h.feed(_trade(0, _ABOVE, 100), _trade(1, _ABOVE, 1))

        assert len(h.excursions) == 1, "the run began and nothing said so"
        started = h.excursions[0]
        assert started.kind == "STARTED"
        assert started.instrument == "GCZ6"
        assert started.side == "above"
        assert started.edge_price == _VAH
        assert started.close_price == _ABOVE
        assert started.closes == 1
        assert started.volume_outside == 100

    async def test_a_continuation_close_publishes_nothing_further(self):
        """The episode opens once. A second event on the same run would open a
        second candidate against one excursion and double the denominator."""
        h = _Harness(_config(acceptance_min_closes=5))
        await h.feed(
            _trade(0, _ABOVE, 10),
            _trade(1, _ABOVE, 10),
            _trade(2, _ABOVE, 10),
            _trade(3, _ABOVE, 10),
        )

        kinds = [event.kind for event in h.excursions]
        assert kinds == ["STARTED"], f"three closes on one run published {kinds}"

    async def test_a_close_back_inside_rejects_the_run(self):
        """The failure half of the base rate, and the reason it cannot be read
        off acceptance: nothing is published when an excursion dies."""
        h = _Harness()
        await h.feed(
            _trade(0, _ABOVE, 100),
            _trade(1, _INSIDE, 40),  # closes minute 0 outside: the run starts
            _trade(2, _INSIDE, 1),  # closes minute 1 inside: the run dies
        )

        kinds = [event.kind for event in h.excursions]
        assert kinds == ["STARTED", "REJECTED"], f"published {kinds}"
        rejected = h.excursions[1]
        assert rejected.side == "above", "the rejection took the side of the CLOSE"
        assert rejected.edge_price == _VAH
        assert rejected.close_price == _INSIDE
        assert rejected.closes == 1, "the rejection reported the run it ended"
        assert rejected.volume_outside == 100

    async def test_an_accepted_run_is_not_rejected_when_it_ends(self):
        """REJECTED means the run ended WITHOUT reaching the prior. Publishing
        one for an accepted run makes the word mean two opposite things in the
        same column, and the episode it lands on has already resolved."""
        h = _Harness()
        await h.feed(
            _trade(0, _ABOVE, 100),
            _trade(1, _ABOVE, 100),
            _trade(2, _ABOVE, 1),  # closes minute 1: accepted here
            _trade(3, _INSIDE, 1),
            _trade(4, _INSIDE, 1),  # closes minute 3 back inside value
        )

        assert len(h.events) == 1, "precondition: the run must have been accepted"
        kinds = [event.kind for event in h.excursions]
        assert kinds == ["STARTED"], f"an accepted run published {kinds}"

    async def test_a_side_flip_rejects_the_old_run_and_starts_the_new_one(self):
        """One close cannot be both, so the flip is two events, in order.

        Volumes are deliberately unalike so the rejection cannot be reported
        with the new run's numbers and pass anyway.
        """
        h = _Harness()
        await h.feed(
            _trade(0, _ABOVE, 5000),
            _trade(1, _BELOW, 100),  # closes minute 0 above
            _trade(2, _BELOW, 1),  # closes minute 1 below: flip
        )

        kinds = [event.kind for event in h.excursions]
        assert kinds == ["STARTED", "REJECTED", "STARTED"], f"published {kinds}"
        rejected = h.excursions[1]
        assert rejected.side == "above", "the rejection was reported on the new side"
        assert rejected.edge_price == _VAH, "it took the new run's edge"
        assert rejected.volume_outside == 5000, "it took the new run's volume"
        started = h.excursions[2]
        assert started.side == "below"
        assert started.edge_price == _VAL
        assert started.closes == 1
        assert started.volume_outside == 100

    async def test_the_value_area_going_away_rejects_the_run(self):
        """The profile can fall below its participation floor mid-run. The run
        ends, so the episode has to end, and there is no boundary left to report:
        the anchor the run started against is the only honest price here."""
        h = _Harness()
        await h.feed(_trade(0, _ABOVE, 100), _trade(1, _ABOVE, 100))
        h.value_area_result = (None, None)
        await h.feed(_trade(2, _ABOVE, 1))  # closes minute 1 with no boundary

        kinds = [event.kind for event in h.excursions]
        assert kinds == ["STARTED", "REJECTED"], f"published {kinds}"
        rejected = h.excursions[1]
        assert rejected.value_area_low is None
        assert rejected.value_area_high is None
        assert rejected.edge_price == _VAH, "the run's own anchor was lost with it"

    async def test_reset_session_publishes_no_rejection(self):
        """A session boundary is not a verdict on the excursion. The bins the
        run was anchored to are gone, which is why the tracker drops the run,
        but nothing about the market rejected it and a row saying otherwise
        would poison the base rate at exactly one time of day."""
        h = _Harness()
        await h.feed(_trade(0, _ABOVE, 100), _trade(1, _ABOVE, 100))
        assert [e.kind for e in h.excursions] == ["STARTED"], "precondition"

        h.tracker.reset_session()
        await h.feed(_trade(2, _INSIDE, 1), _trade(3, _INSIDE, 1))

        kinds = [event.kind for event in h.excursions]
        assert kinds == ["STARTED"], f"the session boundary published {kinds}"

    async def test_both_excursion_events_carry_the_prior_in_force(self):
        """Same rule as the acceptance event: a fitted parameter cannot be
        back-tested against a log that only recorded what the old one produced."""
        h = _Harness(_config(acceptance_min_closes=2, acceptance_min_volume=150))
        await h.feed(
            _trade(0, _ABOVE, 100),
            _trade(1, _INSIDE, 1),
            _trade(2, _INSIDE, 1),
        )

        assert len(h.excursions) == 2
        for event in h.excursions:
            assert event.min_closes == 2, f"{event.kind} lost the prior"
            assert event.min_volume == 150, f"{event.kind} lost the prior"


async def test_it_is_wired_into_the_volume_profile_tracker():
    """The end-to-end arm: real bins, real value area, no injected callable."""
    bus = EventBus()
    seen: list[ValueAreaAcceptanceEvent] = []

    async def _collect(event: ValueAreaAcceptanceEvent) -> None:
        seen.append(event)

    bus.subscribe(ValueAreaAcceptanceEvent, _collect)
    vp = VolumeProfileTracker(
        bin_size=1.0,
        config=_config(min_occupied_bins=3),
        event_bus=bus,
    )

    # A profile whose POC alone clears 70 per cent, so the value area is the one
    # bin and the boundary is unambiguous. The POC print goes LAST so that
    # minute 0's close is inside value: the run must start at minute 1, and a
    # seeding order that closed minute 0 outside would reach two closes a minute
    # early and make the assertions below pass for the wrong reason.
    for price, volume in ((3299.0, 100), (3301.0, 100), (3300.0, 10000)):
        vp.on_trade(_trade(0, price, volume))
    state = vp.get_state("GCZ6")
    assert state["value_area_low"] == state["value_area_high"] == 3300.0, (
        "precondition: the seeded profile must give a one-bin value area, "
        f"got {state['value_area_low']} to {state['value_area_high']}"
    )

    vp.on_trade(_trade(1, 3320.0, 100))  # closes minute 0 inside value
    vp.on_trade(_trade(2, 3320.0, 100))  # closes minute 1 outside: one close
    vp.on_trade(_trade(3, 3320.0, 1))  # closes minute 2: two closes, 200 built
    await asyncio.sleep(0.02)

    assert len(seen) == 1
    assert seen[0].side == "above"
    assert seen[0].consecutive_closes == 2


async def test_beyond_counts_only_volume_past_the_edge():
    h = _Harness(count_rule="beyond")
    await h.feed(
        _trade(0, _INSIDE, 100),
        _trade(0, _ABOVE, 50),
        _trade(1, _INSIDE, 100),
        _trade(1, 3316.0, 60),
        _trade(2, 3317.0, 40),
        _trade(3, 3318.0, 1),
    )
    assert [(e.consecutive_closes, e.volume_outside) for e in h.events] == [(3, 150)]


async def test_beyond_excludes_a_print_at_the_edge():
    h = _Harness(count_rule="beyond")
    await h.feed(
        _trade(0, _VAH, 200),
        _trade(0, _ABOVE, 50),
        _trade(1, _ABOVE, 60),
        _trade(2, _ABOVE, 1),
    )
    assert [e.volume_outside for e in h.excursions if e.kind == "STARTED"] == [50]
    assert h.events == []


async def test_beyond_measures_from_the_anchored_edge():
    h = _Harness(count_rule="beyond")
    await h.feed(_trade(0, _ABOVE, 10), _trade(1, _ABOVE, 100))
    h.value_area_result = (_VAL, 3320.0)
    await h.feed(_trade(1, 3325.0, 60), _trade(2, 3325.0, 1))
    assert [e.volume_outside for e in h.events] == [170]


async def test_beyond_counts_below_the_low_edge():
    h = _Harness(count_rule="beyond")
    await h.feed(
        _trade(0, _INSIDE, 100),
        _trade(0, _BELOW, 50),
        _trade(1, 3284.0, 120),
        _trade(2, _BELOW, 1),
    )
    assert [(e.side, e.volume_outside) for e in h.events] == [("below", 170)]


async def test_the_default_count_rule_counts_the_whole_minute():
    h = _Harness()
    h.tracker = ValueAreaAcceptanceTracker(_config(), h.bus, value_area=h._value_area)
    await h.feed(
        _trade(0, _INSIDE, 100),
        _trade(0, _ABOVE, 50),
        _trade(1, _INSIDE, 100),
        _trade(1, 3316.0, 60),
        _trade(2, 3317.0, 40),
        _trade(3, 3318.0, 1),
    )
    assert [(e.consecutive_closes, e.volume_outside) for e in h.events] == [(2, 310)], (
        "built with no count rule, the tracker counts every contract of a minute that closes "
        "outside: 150 then 160; counting only past the edge gives 3 closes and 150"
    )


async def test_beyond_excludes_a_print_at_the_low_edge():
    h = _Harness(count_rule="beyond")
    await h.feed(
        _trade(0, _VAL, 200),
        _trade(0, _BELOW, 50),
        _trade(1, _BELOW, 60),
        _trade(2, _BELOW, 1),
    )
    assert [e.volume_outside for e in h.excursions if e.kind == "STARTED"] == [50], (
        "a print at the low edge itself is not below it"
    )
    assert h.events == []


async def test_beyond_forgets_the_open_minute_on_reset():
    h = _Harness(count_rule="beyond")
    await h.feed(_trade(0, _INSIDE, 100), _trade(0, _ABOVE, 200))
    h.tracker.reset_session()
    await h.feed(_trade(1, _ABOVE, 60), _trade(2, 3316.0, 60), _trade(3, _ABOVE, 1))
    assert [e.volume_outside for e in h.excursions if e.kind == "STARTED"] == [60]
    assert h.events == []


def test_unknown_count_rule_is_refused():
    with pytest.raises(ValueError, match="count rule"):
        ValueAreaAcceptanceTracker(
            _config(), value_area=lambda: (_VAL, _VAH), count_rule="bogus"
        )

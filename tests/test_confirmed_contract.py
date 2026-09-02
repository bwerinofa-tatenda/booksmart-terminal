"""The confirmed contract as the provider's authoritative live answer.

Phase 2 of the volume-crossover roll gate, pinning D8 and D9 of
`docs/gc-roll-volume-crossover-plan-2026-07-23.md`.

D8 puts the confirmed contract below the operator override and above the
bridge cache, in the sync path and the async one, and only in live mode.
Replay and synthetic keep the calendar answer, because that is what
`check_for_roll` polls and it is the only roll mechanism those modes have.

D9 takes roll firing away from the bridge push, which becomes observability
only, and gives it to `commit_roll` as the sole live-mode transition. The
tests that used to assert the push rolls live in
`tests/test_active_instrument_bridge.py` and now assert the opposite; the
listener-firing behaviour they were really covering is pinned here instead,
because `commit_roll` is where it happens now.

Phase 1 wrote the contract down and seeded it. Nothing read it back until
this phase, so a persisted row had no effect on any answer the provider gave.
"""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Awaitable, Callable

from freezegun import freeze_time

from booksmart.core.active_instrument import ActiveInstrumentProvider


class FakeFeed:
    """The slice of NatsFeed the provider actually touches.

    Deliberately a local copy rather than an import from the bridge test
    module: `import tests` resolves to a dependency's own package in
    site-packages, and a cross-test import would couple two files that pin
    opposite halves of D9.
    """

    def __init__(self) -> None:
        self._cache: dict[str, str] = {}
        self._listeners: list[Callable[..., Awaitable[None] | None]] = []
        self.next_query_result: str | Exception | None = None
        self.queries: list[tuple[str, str, float]] = []

    def on_front_month_change(self, listener) -> None:
        self._listeners.append(listener)

    def get_cached_front_month(self, symbol: str, exchange: str) -> str | None:
        return self._cache.get(f"{symbol}:{exchange}")

    async def query_front_month(
        self, symbol: str, exchange: str, timeout: float = 10.0
    ) -> str:
        self.queries.append((symbol, exchange, timeout))
        result = self.next_query_result
        if isinstance(result, Exception):
            raise result
        if result is None:
            raise RuntimeError("FakeFeed.next_query_result not configured")
        return result


def _live(override: str | None = None) -> tuple[ActiveInstrumentProvider, FakeFeed]:
    """A provider in live mode -- a feed is attached, which is what gates D8."""
    feed = FakeFeed()
    provider = ActiveInstrumentProvider(contract_override=override)
    provider.set_feed(feed)
    return provider, feed


# -- The confirmed tier: below the override, above the bridge cache -----------


def test_confirmed_contract_beats_the_bridge_cache():
    """The whole point of the sprint. The bridge flag has no liquidity gate, so
    a push naming a contract nobody trades must not become the answer."""
    provider, feed = _live()
    feed._cache["GC:COMEX"] = "GCQ6"
    provider.prime_initial_instrument("GCM6:COMEX")

    assert provider.get_active_instrument() == "GCM6:COMEX"


def test_the_override_still_beats_the_confirmed_contract():
    """D10. The operator pin bypasses the gate entirely, and it is the only
    thing standing in front of it on GC today."""
    provider, feed = _live(override="GCV6:COMEX")
    feed._cache["GC:COMEX"] = "GCQ6"
    provider.prime_initial_instrument("GCM6:COMEX")

    assert provider.get_active_instrument() == "GCV6:COMEX"


def test_the_confirmed_contract_is_ignored_without_a_feed(monkeypatch):
    """Live mode only, keyed on whether a feed was attached.

    Replay and synthetic must keep resolving through env/calendar, because
    `check_for_roll` compares that answer against the primed one to detect a
    roll. Serving the primed value back to it would make every comparison
    equal and the poll could never fire again.
    """
    monkeypatch.setenv("NATS_INSTRUMENTS", "GCQ6:COMEX")
    monkeypatch.delenv("RITHMIC_CONTRACT_OVERRIDE", raising=False)
    provider = ActiveInstrumentProvider()
    provider.prime_initial_instrument("GCM6:COMEX")

    assert provider.get_active_instrument() == "GCQ6:COMEX"


def test_get_info_names_the_confirmed_source():
    provider, feed = _live()
    feed._cache["GC:COMEX"] = "GCQ6"
    provider.prime_initial_instrument("GCM6:COMEX")

    info = provider.get_info()
    assert info.source == "confirmed"
    assert info.instrument == "GCM6:COMEX"
    assert info.is_override is False


async def test_async_resolution_prefers_the_confirmed_contract():
    """The async path has its own tier list and D8 changes both. A confirmed
    contract also means no bridge pull is worth making."""
    provider, feed = _live()
    feed.next_query_result = RuntimeError("should not be called")
    provider.prime_initial_instrument("GCM6:COMEX")

    assert await provider.resolve_active_instrument_async() == "GCM6:COMEX"
    assert feed.queries == []


async def test_async_resolution_still_lets_the_override_win():
    provider, feed = _live(override="GCV6:COMEX")
    feed.next_query_result = RuntimeError("should not be called")
    provider.prime_initial_instrument("GCM6:COMEX")

    assert await provider.resolve_active_instrument_async() == "GCV6:COMEX"
    assert feed.queries == []


# -- commit_roll: the sole live-mode transition -------------------------------


def test_commit_roll_moves_the_confirmed_contract():
    provider, _feed = _live()
    provider.prime_initial_instrument("GCM6:COMEX")

    assert provider.commit_roll("GCQ6:COMEX", source="gate") == "GCQ6:COMEX"
    assert provider.get_active_instrument() == "GCQ6:COMEX"


def test_commit_roll_fires_the_change_listeners_with_old_and_new():
    provider, _feed = _live()
    provider.prime_initial_instrument("GCM6:COMEX")

    fired: list[tuple] = []
    provider.on_instrument_change(lambda old, new: fired.append((old, new)))

    provider.commit_roll("GCQ6:COMEX", source="gate")
    assert fired == [("GCM6:COMEX", "GCQ6:COMEX")]


def test_commit_roll_to_the_same_contract_is_a_no_op():
    """The gate re-confirms on every run once a crossover holds, so the
    unchanged case is the common one and must not re-broadcast a roll."""
    provider, _feed = _live()
    provider.prime_initial_instrument("GCM6:COMEX")

    fired: list[tuple] = []
    provider.on_instrument_change(lambda old, new: fired.append((old, new)))

    assert provider.commit_roll("GCM6:COMEX", source="gate") is None
    assert fired == []


def test_commit_roll_from_nothing_records_without_firing():
    """First observation, not a roll. Same rule the boot seed follows: there is
    no old contract to have rolled away from."""
    provider, _feed = _live()

    fired: list[tuple] = []
    provider.on_instrument_change(lambda old, new: fired.append((old, new)))

    assert provider.commit_roll("GCM6:COMEX", source="seed") is None
    assert fired == []
    assert provider.last_instrument == "GCM6:COMEX"


async def test_commit_roll_schedules_an_async_listener():
    """Moved here from the bridge test. The behaviour is unchanged and still
    needs a guard; what changed is which call site reaches it."""
    provider, _feed = _live()
    provider.prime_initial_instrument("GCM6:COMEX")

    fired_event = asyncio.Event()

    async def async_listener(old, new):
        fired_event.set()

    provider.on_instrument_change(async_listener)
    provider.commit_roll("GCQ6:COMEX", source="gate")
    await asyncio.wait_for(fired_event.wait(), timeout=1.0)


def test_a_failing_listener_does_not_stop_the_roll():
    """The roll has already been decided by the gate and written down by the
    time listeners run, so a broken downstream handler must not leave the
    provider disagreeing with the table."""
    provider, _feed = _live()
    provider.prime_initial_instrument("GCM6:COMEX")

    def boom(old, new):
        raise RuntimeError("downstream handler is broken")

    fired: list[tuple] = []
    provider.on_instrument_change(boom)
    provider.on_instrument_change(lambda old, new: fired.append((old, new)))

    assert provider.commit_roll("GCQ6:COMEX", source="gate") == "GCQ6:COMEX"
    assert provider.get_active_instrument() == "GCQ6:COMEX"
    assert fired == [("GCM6:COMEX", "GCQ6:COMEX")]


# -- When the roll happened: the epoch D13's chart marker draws at ------------


def test_a_roll_stamps_the_moment_it_happened():
    """D13 needs a time, and the provider is the only thing that knows it live.

    The roll gate writes ``confirmed_at`` to the table on the same roll, but the
    table is not reachable from ``build_hello``, which is synchronous and reads
    only the provider.
    """
    provider, _feed = _live()
    provider.prime_initial_instrument("GCM6:COMEX")
    assert provider.confirmed_at is None

    before = datetime.now(timezone.utc)
    provider.commit_roll("GCQ6:COMEX", source="gate")
    after = datetime.now(timezone.utc)

    stamped = provider.confirmed_at
    assert stamped is not None
    assert stamped.tzinfo is not None, "a naive stamp becomes a wrong epoch on the wire"
    assert before <= stamped <= after


def test_the_stamp_is_set_before_the_listeners_see_the_roll():
    """The ordering is the whole guard, and it is invisible from outside.

    D11's fresh HELLO is broadcast from a change listener, and ``build_hello``
    reads the stamp off the provider, so a stamp written after
    ``_fire_change_listeners_sync`` would put the PREVIOUS roll's epoch in the
    payload announcing this one. Every client live at the roll would then draw
    the marker at the last roll and only a reload would correct it.
    """
    provider, _feed = _live()
    provider.prime_initial_instrument("GCM6:COMEX")

    seen: list[datetime | None] = []
    provider.on_instrument_change(lambda old, new: seen.append(provider.confirmed_at))

    provider.commit_roll("GCQ6:COMEX", source="gate")

    assert seen == [provider.confirmed_at]
    assert seen[0] is not None


def test_a_first_observation_stamps_nothing():
    """Same rule the listeners follow. Nothing rolled, so there is nothing to
    mark, and a stamp here would draw a line at the moment the process booted."""
    provider, _feed = _live()

    provider.commit_roll("GCM6:COMEX", source="seed")

    assert provider.confirmed_at is None


def test_a_re_confirmation_does_not_move_the_stamp():
    """The gate re-confirms on every run once a crossover holds. Re-stamping
    would walk the marker forward a day at a time, away from the actual roll.

    The clock is frozen and moved rather than left to run, and that is what
    makes this guard bite. Written without it the two commits land microseconds
    apart, and on this host `datetime.now` has a resolution of 15.6 ms, so a
    version that DOES re-stamp returns the identical value and the assertion
    passes. Measured: the mutant survived until the clock moved.
    """
    with freeze_time("2026-08-17 21:15:00") as clock:
        provider, _feed = _live()
        provider.prime_initial_instrument("GCM6:COMEX")
        provider.commit_roll("GCQ6:COMEX", source="gate")
        stamped = provider.confirmed_at

        # A day on, which is the real interval: the gate runs daily.
        clock.move_to("2026-08-18 21:15:00")
        provider.commit_roll("GCQ6:COMEX", source="gate")

        assert provider.confirmed_at == stamped


def test_the_seed_can_carry_a_stamp_from_a_persisted_roll():
    """The cold-load case, and it is the one the trader actually sees. The gate
    fires on a 21:15 UTC cron with nobody watching; the chart is opened the next
    morning by a process that has rolled nothing itself."""
    provider, _feed = _live()
    rolled_at = datetime(2026, 8, 17, 21, 15, tzinfo=timezone.utc)

    provider.prime_initial_instrument("GCQ6:COMEX", confirmed_at=rolled_at)

    assert provider.confirmed_at == rolled_at
    assert provider.last_instrument == "GCQ6:COMEX"


def test_priming_twice_leaves_the_first_stamp_alone():
    """``prime_initial_instrument`` is already a first-write-wins on the
    instrument, and the stamp has to travel with it rather than beside it: two
    fields with different write rules would eventually disagree about which roll
    the epoch belongs to."""
    provider, _feed = _live()
    first = datetime(2026, 8, 17, 21, 15, tzinfo=timezone.utc)

    provider.prime_initial_instrument("GCQ6:COMEX", confirmed_at=first)
    provider.prime_initial_instrument("GCZ6:COMEX", confirmed_at=datetime.now(timezone.utc))

    assert provider.last_instrument == "GCQ6:COMEX"
    assert provider.confirmed_at == first

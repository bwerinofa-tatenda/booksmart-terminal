"""The volume-crossover roll gate: D1 to D5 of the roll plan.

Phase 3 of ``docs/gc-roll-volume-crossover-plan-2026-07-23.md``. The gate is what
finally moves the confirmed contract that phase 2 made authoritative, and it moves
it on measured volume rather than on the Rithmic front-month flag, which carries no
liquidity gate and has already pointed GC at a contract nobody was trading.

Split into two units on purpose, because it is what makes D3 and D4 testable with no
bridge, no database and no clock: ``crossover_confirmed`` is a pure function over two
``{trade_date: volume}`` maps, and ``RollGate`` is the wiring that fills those maps
and acts on the answer.

The daily-bar facts these tests assume are copied from the one place in the tree that
already fetches daily bars, ``backfill/orchestrator.py::maintain_daily_bars``, rather
than guessed: the call is ``fetch_minute_bars(..., bar_kind="daily")`` (``:520-537``),
``bar.timestamp.date()`` is the trade date and ``bar.volume`` the volume (``:339-346``),
and a fetch is unusable unless ``status.get("status")`` is ``complete`` or ``empty``
(``:323``).
"""

from datetime import date, datetime, timedelta, timezone

import pytest

from booksmart.core.active_instrument import ActiveInstrumentProvider
from booksmart.core.roll_gate import RollGate, crossover_confirmed

TODAY = date(2026, 8, 18)
D1 = date(2026, 8, 17)
D2 = date(2026, 8, 14)
D3 = date(2026, 8, 13)


# ---------------------------------------------------------------------------
# D3 and D4: the pure function
# ---------------------------------------------------------------------------


def test_two_higher_settled_sessions_confirm_the_crossover():
    """The whole of D3 in its simplest form."""
    assert crossover_confirmed({D1: 100, D2: 100}, {D1: 200, D2: 200}, today=TODAY) is True


def test_an_equal_session_does_not_confirm():
    """D3 says strictly greater. Equal volume is not a crossover."""
    assert crossover_confirmed({D1: 100, D2: 200}, {D1: 200, D2: 200}, today=TODAY) is False


def test_one_down_session_breaks_the_confirmation():
    """The property that stops the gate flip-flopping across a roll.

    D3 requires BOTH of the last two settled sessions, so a candidate that leads on
    the newest session and trailed on the one before it has not crossed over. This
    is also what makes the gate restart-safe: it is a pure function of history with
    no persisted counter, so a process restart cannot lose a partial confirmation.
    """
    assert crossover_confirmed({D1: 100, D2: 300}, {D1: 200, D2: 200}, today=TODAY) is False


def test_a_single_settled_session_is_not_enough():
    """Two sessions means two, not "at least one and be generous"."""
    assert crossover_confirmed({D1: 100}, {D1: 200}, today=TODAY) is False


def test_todays_session_is_excluded_however_large_it_is():
    """D4: a complete settled session is one whose trade date is strictly before today.

    Today's bar is still forming, so a candidate can lead on it at 09:31 and trail by
    the close. Admitting it would let the gate roll on a partial session, which is the
    same class of error as trusting the front-month flag.

    The shape is load-bearing and the obvious version of this test does not work.
    Three sessions are supplied and the candidate wins on D1 and on today but LOSES on
    D2, so admitting today slides the two-session window off the losing session and
    flips the answer to True. Written with only D1 and today, the mutation that admits
    today still returns False, because the session-count floor catches it instead and
    the assertion passes for a reason that has nothing to do with what it claims.
    """
    assert crossover_confirmed(
        {D2: 100, D1: 100, TODAY: 1},
        {D2: 50, D1: 200, TODAY: 999_999},
        today=TODAY,
    ) is False


def test_a_confirmed_contract_with_no_bars_counts_as_zero():
    """The expired-contract case D4 exists for.

    Once the confirmed contract stops trading it stops producing daily bars, so the
    sessions have to come from the UNION of both contracts' dates. Reading them off
    the confirmed contract alone would leave the gate with nothing to compare and
    strand the product on a dead contract permanently.
    """
    assert crossover_confirmed({}, {D1: 200, D2: 200}, today=TODAY) is True


def test_a_candidate_missing_one_session_counts_as_zero_there():
    """The union cuts both ways: a missing candidate bar is zero, not a skipped session.

    Three sessions, for the same reason as the test above, and the reason is worth
    restating because this one fell into the hole after that one was dug out of it.
    Written with two sessions and a candidate holding only one, the mutation that
    reads the session list off the candidate alone still returns False: its settled
    list is one date long and the session-count floor answers before the comparison
    is reached. The assertion passes and pins nothing.

    With three, the candidate missing D2 leaves the mutant two dates to compare, D3
    and D1, which it wins, so it rolls. That is the behaviour this guard exists to
    forbid: moving the product onto a contract that missed a whole session.
    """
    assert crossover_confirmed(
        {D3: 100, D2: 100, D1: 100}, {D3: 200, D1: 200}, today=TODAY
    ) is False


def test_the_session_count_is_configurable_and_binds():
    """ROLL_CONFIRM_SESSIONS is a knob, so three must actually require three.

    Two assertions over the same data, because the knob is read in two places and
    the first assertion only reaches one of them. It supplies two settled sessions
    against sessions=3, so the count floor answers and the slice that selects the
    window is never evaluated: hardcoding that slice to the last two leaves this
    green. The pair below supplies three sessions with the candidate losing the
    OLDEST of them, so the answer is decided by how wide the window is and by
    nothing else.
    """
    maps = ({D1: 100, D2: 100}, {D1: 200, D2: 200})
    assert crossover_confirmed(*maps, today=TODAY, sessions=3) is False

    three = ({D3: 100, D2: 100, D1: 100}, {D3: 50, D2: 200, D1: 200})
    assert crossover_confirmed(*three, today=TODAY, sessions=3) is False
    assert crossover_confirmed(*three, today=TODAY, sessions=2) is True


def test_only_the_newest_sessions_are_read():
    """Older history cannot veto a crossover that the last two sessions confirm."""
    confirmed = {D1: 100, D2: 100, D3: 999_999}
    candidate = {D1: 200, D2: 200, D3: 1}
    assert crossover_confirmed(confirmed, candidate, today=TODAY) is True


# ---------------------------------------------------------------------------
# D2: naming the candidate
# ---------------------------------------------------------------------------


def _gc():
    return ActiveInstrumentProvider(root_symbol="GC")


def test_the_calendar_can_name_the_contract_a_symbol_refers_to():
    """D2 needs the inverse of build_symbol, and the calendar had none.

    ``get_next_contract`` takes a ``FuturesContract``, not a symbol, while everything
    that crosses a process boundary here is a symbol. Without this the gate cannot ask
    the plan's question at all.
    """
    calendar = _gc().calendar
    front = calendar.get_front_month(TODAY)
    assert calendar.contract_for_symbol(front.symbol, as_of=TODAY) == front


@pytest.mark.parametrize("symbol", ["GCZ26", "GCZ06"])
def test_a_multi_digit_year_is_refused_rather_than_resolved(symbol):
    """``build_symbol`` emits one year digit, so a longer run is not a symbol at all.

    ``"GCZ06"`` is the case that carries this guard, and it is worth saying why the
    obvious example does not. ``"GCZ26"`` is refused even with the length check
    removed, because 26 matches no ``year % 10`` and the year search falls through to
    its own raise; the two readings agree by accident. A LEADING ZERO is where they
    part: ``int("06")`` is 6, so without the length check ``"GCZ06"`` resolves quietly
    to the real December 2026 contract, and a typo that should have failed loudly
    instead produces a confident wrong answer.

    Both cases are kept. The first documents the shape, the second is the one a
    mutation can tell apart.
    """
    calendar = _gc().calendar
    with pytest.raises(ValueError):
        calendar.contract_for_symbol(symbol, as_of=TODAY)


def test_a_symbol_from_last_year_does_not_resolve_ten_years_forward():
    """The year digit is one character, so resolving it needs a reference date.

    A December contract held into January is the case that bites: naive forward-only
    scanning from the current year maps it to the SAME month a decade later, and the
    gate would then compare volumes against a contract that does not trade.
    """
    calendar = _gc().calendar
    as_of = date(2027, 1, 5)
    resolved = calendar.contract_for_symbol("GCZ6", as_of=as_of)
    assert resolved.year == 2026


def test_the_candidate_follows_the_confirmed_contract_not_the_calendar():
    """D2, and it is the decision the whole gate turns on.

    The confirmed contract is allowed to lag or lead the calendar, which is the point
    of phase 2. Asking the calendar for "the contract after today's front month" would
    silently skip a month whenever the two disagree.
    """
    calendar = _gc().calendar
    front = calendar.get_front_month(TODAY)
    behind = calendar.contract_for_symbol("GCQ6", as_of=TODAY)
    assert behind.symbol != front.symbol, (
        "premise: GCQ6 must be behind the calendar front month on 2026-08-18, "
        "otherwise this test compares a contract with itself"
    )
    assert calendar.get_next_contract(behind).symbol != calendar.get_next_contract(front).symbol


# ---------------------------------------------------------------------------
# The gate
# ---------------------------------------------------------------------------


class _Bar:
    """Only the two fields the gate reads off a HistoricalBar.

    A date stamps midnight UTC of that date, which is what most guards here want.
    An explicit datetime is accepted because whether a bar is settled turns on the
    INSTANT it carries and not on its date; the guards below need to place a bar a
    few hours before ``now`` while its date still reads as yesterday's.
    """

    def __init__(self, stamp: date | datetime, volume: int) -> None:
        # datetime subclasses date, so this test has to come first.
        self.timestamp = (
            stamp
            if isinstance(stamp, datetime)
            else datetime(stamp.year, stamp.month, stamp.day, tzinfo=timezone.utc)
        )
        self.volume = volume


class _FakeFetcher:
    """HistoricalBarFetcher's one method, recording what it was asked for."""

    def __init__(self, by_symbol: dict, status: str = "complete", boom: bool = False) -> None:
        self._by_symbol = by_symbol
        self._status = status
        self._boom = boom
        self.calls: list[str] = []

    async def fetch_minute_bars(self, *, symbol, exchange, start_utc, end_utc, **kwargs):
        self.calls.append(symbol)
        if self._boom:
            raise RuntimeError("bridge said no")
        assert kwargs.get("bar_kind") == "daily", (
            "the gate compares SETTLED SESSIONS, so it must ask for daily bars"
        )
        bars = [_Bar(d, v) for d, v in self._by_symbol.get(symbol, {}).items()]
        return bars, {"status": self._status}


class _PerSymbolStatusFetcher:
    """The same one method, with a status PER SYMBOL rather than one for both.

    ``_FakeFetcher`` carries a single status and applies it to every symbol, which
    means it can only ever fail both fetches together. The two fetches are separate
    round trips to the history plant, so failing together is the one shape the real
    thing does not have to take, and it is the shape in which None and an empty map
    are indistinguishable: both fetches empty gives an empty settled list, which the
    session-count floor answers before the difference can matter.
    """

    def __init__(self, by_symbol: dict[str, tuple[dict, str]]) -> None:
        self._by_symbol = by_symbol
        self.calls: list[str] = []

    async def fetch_minute_bars(self, *, symbol, exchange, start_utc, end_utc, **kwargs):
        self.calls.append(symbol)
        volumes, status = self._by_symbol[symbol]
        if status == RAISES:
            raise RuntimeError("bridge said no")
        bars = [_Bar(d, v) for d, v in volumes.items()]
        return bars, {"status": status}


# The two ways a single fetch can come back untrustworthy, which the gate handles
# on two separate arms: the call throws, or it returns with a status that is not
# complete or empty. Both must be no answer rather than an empty answer.
RAISES = "__raises__"


class _CountedFetcher:
    """A status carrying the bridge's own bar count, which ``_FakeFetcher`` omits.

    The real payload always has one: ``HistoryPlantClient.cs:456`` increments as each
    bar is published and ``:181`` carries the total into the status, and the Python
    side fabricates the field even on its timeout path
    (``feeds/historical.py:260``). ``_FakeFetcher`` leaving it out is therefore not an
    oversight to fix but the second shape the gate has to work in, which is why both
    fakes stay.
    """

    def __init__(self, by_symbol: dict[str, tuple[dict, int]]) -> None:
        self._by_symbol = by_symbol
        self.calls: list[str] = []

    async def fetch_minute_bars(self, *, symbol, exchange, start_utc, end_utc, **kwargs):
        self.calls.append(symbol)
        volumes, bar_count = self._by_symbol[symbol]
        bars = [_Bar(d, v) for d, v in volumes.items()]
        return bars, {"status": "complete", "bar_count": bar_count}


class _FakeStore:
    def __init__(self) -> None:
        self.saved: list[tuple[str, str, str]] = []

    async def save(self, root_symbol: str, instrument: str, *, source: str) -> None:
        self.saved.append((root_symbol, instrument, source))


def _primed(instrument: str, override: str | None = None):
    provider = ActiveInstrumentProvider(root_symbol="GC", contract_override=override)
    provider.prime_initial_instrument(instrument)
    return provider


def _now() -> datetime:
    return datetime(TODAY.year, TODAY.month, TODAY.day, 21, 15, tzinfo=timezone.utc)


async def test_an_override_short_circuits_the_gate_entirely():
    """D10: the operator pin outranks the gate, and outranks it BEFORE any work.

    Not merely "does not commit". A pinned product must issue no bridge fetch at all,
    because the fetch is the expensive half and the answer cannot matter.
    """
    provider = _primed("GCZ6:COMEX", override="GCZ6:COMEX")
    fetcher = _FakeFetcher({})
    store = _FakeStore()

    assert await RollGate(provider, store=store, fetcher=fetcher).run(_now()) is None
    assert fetcher.calls == []
    assert store.saved == []


async def test_the_gate_fetches_the_contract_after_the_confirmed_one():
    """The GATE half of D2, which the calendar guard above does not reach.

    Every other gate test here happens to run with the confirmed contract sitting on
    the calendar's front month, so a gate that asked the calendar instead of the
    confirmed contract would pass all of them. This one puts the confirmed contract a
    month behind the calendar, which is the state phase 2 exists to allow, and reads
    the fetch it actually issued.
    """
    provider = _primed("GCQ6:COMEX")
    calendar = provider.calendar
    front = calendar.get_front_month(TODAY)
    assert front.symbol != "GCQ6", (
        "premise: the confirmed contract must lag the calendar on 2026-08-18, "
        "otherwise the two readings agree and nothing is discriminated"
    )
    expected = calendar.get_next_contract(
        calendar.contract_for_symbol("GCQ6", as_of=TODAY)
    ).symbol
    fetcher = _FakeFetcher({})

    await RollGate(provider, store=_FakeStore(), fetcher=fetcher).run(_now())

    assert fetcher.calls == ["GCQ6", expected]
    assert calendar.get_next_contract(front).symbol not in fetcher.calls


async def test_a_confirmed_crossover_commits_and_persists():
    """The happy path, end to end, including the source string the row must carry."""
    provider = _primed("GCV6:COMEX")
    candidate = provider.calendar.get_next_contract(
        provider.calendar.contract_for_symbol("GCV6", as_of=TODAY)
    ).symbol
    fetcher = _FakeFetcher(
        {
            "GCV6": {D1: 100, D2: 100},
            candidate: {D1: 200, D2: 200},
        }
    )
    store = _FakeStore()

    rolled = await RollGate(provider, store=store, fetcher=fetcher).run(_now())

    assert rolled == f"{candidate}:COMEX"
    assert provider.last_instrument == f"{candidate}:COMEX"
    assert store.saved == [("GC", f"{candidate}:COMEX", "volume_crossover")]


async def test_no_crossover_commits_nothing_and_persists_nothing():
    """The common case. It must leave no trace at all, not merely not roll."""
    provider = _primed("GCV6:COMEX")
    candidate = provider.calendar.get_next_contract(
        provider.calendar.contract_for_symbol("GCV6", as_of=TODAY)
    ).symbol
    fetcher = _FakeFetcher(
        {
            "GCV6": {D1: 500, D2: 500},
            candidate: {D1: 200, D2: 200},
        }
    )
    store = _FakeStore()

    assert await RollGate(provider, store=store, fetcher=fetcher).run(_now()) is None
    assert provider.last_instrument == "GCV6:COMEX"
    assert store.saved == []


async def test_a_failing_fetch_is_a_no_op_rather_than_a_crash():
    """The gate runs on a cron. An exception must not take the scheduler down.

    A bridge that is briefly unavailable is the expected case, not the exceptional
    one, and the gate retries on its own next session with no state to repair.
    """
    provider = _primed("GCV6:COMEX")
    store = _FakeStore()
    fetcher = _FakeFetcher({}, boom=True)

    assert await RollGate(provider, store=store, fetcher=fetcher).run(_now()) is None
    assert provider.last_instrument == "GCV6:COMEX"
    assert store.saved == []


async def test_an_incomplete_status_is_a_no_op():
    """A partial replay under-reports volume, and under-reported volume rolls early.

    This is the maintenance-window case. The bars that arrive look perfectly well
    formed, so nothing downstream can detect the truncation; only the status can.
    """
    provider = _primed("GCV6:COMEX")
    candidate = provider.calendar.get_next_contract(
        provider.calendar.contract_for_symbol("GCV6", as_of=TODAY)
    ).symbol
    fetcher = _FakeFetcher(
        {"GCV6": {D1: 100, D2: 100}, candidate: {D1: 200, D2: 200}},
        status="maintenance",
    )
    store = _FakeStore()

    assert await RollGate(provider, store=store, fetcher=fetcher).run(_now()) is None
    assert provider.last_instrument == "GCV6:COMEX"
    assert store.saved == []


@pytest.mark.parametrize("failure", [RAISES, "timeout"])
async def test_an_unusable_confirmed_fetch_never_rolls_on_the_candidate_alone(failure):
    """The asymmetric failure, which is the only shape this property does anything in.

    None and an empty map are different answers and the gate acts on the difference:
    an empty map is a contract that did not trade, which can confirm a roll off an
    expired month, while None is a fetch whose answer is unknown. The two tests above
    fail BOTH fetches, so under a mutation that returns an empty map instead of None
    they still refuse to roll, through the session-count floor, and pin nothing.

    Asymmetric is also the realistic shape rather than a contrivance. The two fetches
    are separate history-plant round trips and the CONFIRMED one is issued first, so
    it is the one that meets a busy plant, a timeout or an error. Under the mutation
    the gate then compares an empty confirmed map against a healthy candidate, which
    is exactly the case the expired-contract guard pins as True, and rolls the product
    onto the next month because its own fetch failed.

    Parametrized over both arms because they are separate returns: the fetch throwing
    and the fetch answering with an unusable status.
    """
    provider = _primed("GCV6:COMEX")
    candidate = provider.calendar.get_next_contract(
        provider.calendar.contract_for_symbol("GCV6", as_of=TODAY)
    ).symbol
    fetcher = _PerSymbolStatusFetcher(
        {
            "GCV6": ({}, failure),
            candidate: ({D1: 200, D2: 200}, "complete"),
        }
    )
    store = _FakeStore()

    assert await RollGate(provider, store=store, fetcher=fetcher).run(_now()) is None
    assert provider.last_instrument == "GCV6:COMEX"
    assert store.saved == []
    assert fetcher.calls == ["GCV6"], (
        "an untrustworthy confirmed fetch must also stop the candidate fetch, "
        "which is the expensive half and cannot change the answer"
    )


async def test_running_twice_rolls_once():
    """Idempotence, because D5 adds a startup catch-up on top of the daily cron.

    A restart at 21:20 runs the gate again over the same two settled sessions and
    confirms the same crossover, so what stops a second roll being recorded is the
    gate's own ``rolled is None`` branch: one ``active_contract`` write and one
    ``roll_gate.rolled`` line for one roll.
    """
    provider = _primed("GCV6:COMEX")
    candidate = provider.calendar.get_next_contract(
        provider.calendar.contract_for_symbol("GCV6", as_of=TODAY)
    ).symbol
    fetcher = _FakeFetcher(
        {"GCV6": {D1: 100, D2: 100}, candidate: {D1: 200, D2: 200}}
    )
    store = _FakeStore()
    gate = RollGate(provider, store=store, fetcher=fetcher)

    assert await gate.run(_now()) == f"{candidate}:COMEX"
    assert await gate.run(_now()) is None
    assert store.saved == [("GC", f"{candidate}:COMEX", "volume_crossover")]


async def test_a_roll_committed_by_a_concurrent_run_is_not_saved_a_second_time():
    """The gate is not atomic, and D5 gives it two callers that can overlap.

    Reading the confirmed contract and committing the roll are separated by the two
    awaited daily-bar fetches, so a startup catch-up that boots at 21:20 and the 21:20
    cron can both read the same confirmed contract, both compute the same candidate,
    and both confirm the same crossover. The second one to arrive finds the provider
    already moved, and ``commit_roll`` answers None for exactly that case.

    Nothing above ``rolled is None`` catches this, which is what makes the branch worth
    a test rather than dead code: the crossover still confirms on the second run,
    because it is the same comparison over the same settled sessions. What the branch
    prevents is the second write, and with it a duplicate ``active_contract`` row for
    one roll. It is not what protects the change listeners; ``commit_roll``
    short-circuits on ``old == new_instrument`` and returns before
    ``_fire_change_listeners_sync`` (``active_instrument.py:445-447``), so the second
    HELLO and the second recorder re-image were never reachable from here.

    The race is driven from inside the fetcher rather than with a task and a sleep, so
    the interleaving is deterministic instead of timing-dependent.
    """
    provider = _primed("GCV6:COMEX")
    candidate = provider.calendar.get_next_contract(
        provider.calendar.contract_for_symbol("GCV6", as_of=TODAY)
    ).symbol

    class _RacingFetcher(_FakeFetcher):
        async def fetch_minute_bars(self, *, symbol, **kwargs):
            result = await super().fetch_minute_bars(symbol=symbol, **kwargs)
            # The other runner wins the race while this one awaits its bars.
            provider.commit_roll(f"{candidate}:COMEX", source="volume_crossover")
            return result

    store = _FakeStore()
    gate = RollGate(
        provider,
        store=store,
        fetcher=_RacingFetcher(
            {"GCV6": {D1: 100, D2: 100}, candidate: {D1: 200, D2: 200}}
        ),
    )

    assert await gate.run(_now()) is None
    assert store.saved == [], "the losing runner must not write the roll a second time"


async def test_a_short_fetch_is_no_answer_even_under_a_good_status():
    """A complete status is not the same thing as a complete payload.

    The count and the bars travel separately. The bridge counts what it PUBLISHED,
    incrementing per bar as it goes out (``HistoryPlantClient.cs:456``) and carrying
    the total into the status payload (``:181``); the fetcher counts what ARRIVED and
    decoded on ``rithmic.history.bars.*`` (``feeds/historical.py:204-213``), where an
    undecodable frame is dropped silently and a frame still in flight past the 200 ms
    grace window is simply not there. Nothing between the two filters, so a
    disagreement is a lost message rather than a quiet session.

    The direction is the whole point. A fetch that loses bars on the CONFIRMED
    contract under-reports its volume, and under-reported volume on the confirmed
    contract is precisely the early roll this gate exists to prevent, which is what
    ``_daily_volume``'s docstring already claims None covers.
    """
    provider = _primed("GCV6:COMEX")
    candidate = provider.calendar.get_next_contract(
        provider.calendar.contract_for_symbol("GCV6", as_of=TODAY)
    ).symbol
    fetcher = _CountedFetcher(
        {"GCV6": ({D1: 100, D2: 100}, 3), candidate: ({D1: 200, D2: 200}, 2)}
    )
    store = _FakeStore()

    assert await RollGate(provider, store=store, fetcher=fetcher).run(_now()) is None
    assert provider.last_instrument == "GCV6:COMEX"
    assert store.saved == []


async def test_a_bar_count_that_agrees_still_rolls():
    """The control for the guard above, and it is the production path.

    Every real fetch carries ``bar_count``, so a check that read a present count as a
    reason to distrust the fetch would disable the gate everywhere while leaving the
    ``_FakeFetcher`` tests, which send no count at all, green. The data is the same
    as the guard above with the two counts corrected, rather than loosened until the
    gate admits it.
    """
    provider = _primed("GCV6:COMEX")
    candidate = provider.calendar.get_next_contract(
        provider.calendar.contract_for_symbol("GCV6", as_of=TODAY)
    ).symbol
    fetcher = _CountedFetcher(
        {"GCV6": ({D1: 100, D2: 100}, 2), candidate: ({D1: 200, D2: 200}, 2)}
    )
    store = _FakeStore()

    assert await RollGate(provider, store=store, fetcher=fetcher).run(_now()) == (
        f"{candidate}:COMEX"
    )


# ---------------------------------------------------------------------------
# Settled means the period ENDED, not that its date reads as yesterday
# ---------------------------------------------------------------------------
#
# D4 excludes today's bar because it is still forming. It implements that by
# comparing the bar's DATE against today's, which is only the same question when
# the bar's date is its trade date. Nothing establishes that it is.
#
# `Ssboe` is the vendor's `marker` field copied straight through
# (`HistoryPlantClient.cs:358`, `historical.py:92`), the field has no documented
# meaning for a daily bar, and both readings are ordinary: the trade date, or the
# instant the session opened. The second one is the CME shape, and it is measured
# rather than assumed. Production `public.minute_bars` for GC over nine days
# breaks for 61 minutes at 21:00 UTC every weekday and from Fri 21:00 to Sun
# 22:00, so the trading day runs 22:00 UTC to 21:00 UTC the NEXT calendar day.
# A bar stamped at its session open therefore carries the date BEFORE its trade
# date, and on the startup catch-up, which can run at any hour, a session seven
# hours old passes `d < today` and is counted as settled.
#
# The guards below do not decide which reading is right, and the gate no longer
# needs them to. A settled bar is one whose stamp is at least 24 hours old, which
# is sound under either reading and under any other where the stamp falls inside
# the session it names: the same measurement puts the longest session at 23 hours.
# The cost is at most one session of lag, and the direction that costs is the
# direction that matters, because under-reporting the confirmed contract is what
# rolls the product early.


async def test_a_session_still_forming_is_not_settled_however_it_is_stamped():
    """The defect, in the shape the startup catch-up actually produces.

    ``now`` is 05:00 UTC, seven hours into the session that opened at 22:00 the
    previous evening. That forming bar's date is yesterday's, so ``d < today``
    admits it, and the candidate leads at the open exactly as D4's own docstring
    says it can. Counting it rolls the product on a partial session; the older,
    genuinely settled session says the candidate is still behind.
    """
    now = datetime(2026, 8, 19, 5, 0, tzinfo=timezone.utc)
    opened = datetime(2026, 8, 18, 22, 0, tzinfo=timezone.utc)  # forming, 7h in
    settled_a = datetime(2026, 8, 17, 22, 0, tzinfo=timezone.utc)
    settled_b = datetime(2026, 8, 16, 22, 0, tzinfo=timezone.utc)

    provider = _primed("GCV6:COMEX")
    candidate = provider.calendar.get_next_contract(
        provider.calendar.contract_for_symbol("GCV6", as_of=TODAY)
    ).symbol
    fetcher = _FakeFetcher(
        {
            "GCV6": {settled_b: 500, settled_a: 100, opened: 1},
            candidate: {settled_b: 50, settled_a: 200, opened: 999_999},
        }
    )
    store = _FakeStore()

    assert await RollGate(provider, store=store, fetcher=fetcher).run(now) is None
    assert provider.last_instrument == "GCV6:COMEX"
    assert store.saved == []


async def test_a_bar_a_full_day_old_is_settled():
    """The control, and it is what stops the guard above from being "drop the newest".

    Written at exactly 24 hours rather than comfortably past it, because the bound
    is the claim: a session cannot outlive its own stamp by more than the 23 hours
    the tape shows. A gate that waited two days would pass a looser version of this
    and would also never roll on the schedule D5 sets.
    """
    now = datetime(2026, 8, 19, 5, 0, tzinfo=timezone.utc)
    exactly_a_day = now - timedelta(hours=24)
    older = now - timedelta(hours=48)

    provider = _primed("GCV6:COMEX")
    candidate = provider.calendar.get_next_contract(
        provider.calendar.contract_for_symbol("GCV6", as_of=TODAY)
    ).symbol
    fetcher = _FakeFetcher(
        {
            "GCV6": {older: 100, exactly_a_day: 100},
            candidate: {older: 200, exactly_a_day: 200},
        }
    )
    store = _FakeStore()

    assert await RollGate(provider, store=store, fetcher=fetcher).run(now) == (
        f"{candidate}:COMEX"
    )


async def test_the_bridge_count_is_checked_before_the_freshness_filter():
    """Order matters between the two checks, and only one order is correct.

    The short-read check compares the payload against the bridge's own count, so it
    has to read the payload as delivered. Filtering first would make a fetch that
    arrived whole look short whenever it contained a bar too fresh to count, and the
    gate would refuse to answer on every run inside a live session.
    """
    now = datetime(2026, 8, 19, 5, 0, tzinfo=timezone.utc)
    opened = datetime(2026, 8, 18, 22, 0, tzinfo=timezone.utc)
    settled_a = now - timedelta(hours=24)
    settled_b = now - timedelta(hours=48)

    provider = _primed("GCV6:COMEX")
    candidate = provider.calendar.get_next_contract(
        provider.calendar.contract_for_symbol("GCV6", as_of=TODAY)
    ).symbol
    # Three bars delivered, three announced. Two survive the freshness filter.
    fetcher = _CountedFetcher(
        {
            "GCV6": ({settled_b: 100, settled_a: 100, opened: 100}, 3),
            candidate: ({settled_b: 200, settled_a: 200, opened: 200}, 3),
        }
    )
    store = _FakeStore()

    assert await RollGate(provider, store=store, fetcher=fetcher).run(now) == (
        f"{candidate}:COMEX"
    )


async def test_the_fetch_window_covers_the_configured_lookback():
    """The window has to be wide enough to hold the sessions the gate needs.

    Two settled sessions can span a long weekend plus a holiday, so a window sized to
    the session COUNT rather than to calendar days returns one session and the gate
    silently never confirms.
    """
    provider = _primed("GCV6:COMEX")
    seen: list[tuple[datetime, datetime]] = []

    class _WindowFetcher(_FakeFetcher):
        async def fetch_minute_bars(self, *, symbol, exchange, start_utc, end_utc, **kwargs):
            seen.append((start_utc, end_utc))
            return await super().fetch_minute_bars(
                symbol=symbol, exchange=exchange,
                start_utc=start_utc, end_utc=end_utc, **kwargs
            )

    # Thirty rather than the default ten, so the assertion below distinguishes an
    # honoured argument from a derived one. At ten the two coincide and a gate that
    # ignored the argument entirely would pass this.
    gate = RollGate(
        provider, store=_FakeStore(), fetcher=_WindowFetcher({}), lookback_days=30
    )
    await gate.run(_now())

    assert seen, "premise: the gate must have fetched something"
    start, end = seen[0]
    assert end - start >= timedelta(days=30)


async def test_a_higher_session_count_widens_the_default_window():
    """The two knobs are one knob, because the window has to be able to hold them.

    ``ROLL_CONFIRM_SESSIONS`` is settable at the construction site
    (``main.py:4683``) and ``lookback_days`` is not, so ``sessions=8`` against a fixed
    ten-day default asks for eight settled sessions out of a window that holds at
    most seven. The gate then never rolls, on any product, forever, and nothing says
    so: ``crossover_confirmed``'s floor returns False exactly as it does for a
    contract that has simply not crossed over, and the operator sees a quiet gate
    rather than a broken one. Deriving the default from the session count removes
    that shape instead of warning about it.

    Three calendar days per session rather than two, for the same reason the ten-day
    default exists: two settled sessions can span a long weekend and a holiday.
    """
    provider = _primed("GCV6:COMEX")
    seen: list[tuple[datetime, datetime]] = []

    class _WindowFetcher(_FakeFetcher):
        async def fetch_minute_bars(self, *, symbol, exchange, start_utc, end_utc, **kwargs):
            seen.append((start_utc, end_utc))
            return await super().fetch_minute_bars(
                symbol=symbol, exchange=exchange,
                start_utc=start_utc, end_utc=end_utc, **kwargs
            )

    gate = RollGate(provider, store=_FakeStore(), fetcher=_WindowFetcher({}), sessions=8)
    await gate.run(_now())

    assert seen, "premise: the gate must have fetched something"
    start, end = seen[0]
    assert end - start >= timedelta(days=24)


@pytest.mark.parametrize("root", ["GC", "ES", "NQ"])
async def test_the_gate_reads_its_root_from_the_provider(root):
    """Three products share one image, so nothing in the gate may name a product."""
    provider = ActiveInstrumentProvider(root_symbol=root)
    front = provider.calendar.get_front_month(TODAY)
    provider.prime_initial_instrument(f"{front.symbol}:{provider.exchange}")
    candidate = provider.calendar.get_next_contract(front).symbol
    fetcher = _FakeFetcher(
        {front.symbol: {D1: 100, D2: 100}, candidate: {D1: 200, D2: 200}}
    )
    store = _FakeStore()

    rolled = await RollGate(provider, store=store, fetcher=fetcher).run(_now())

    assert rolled == f"{candidate}:{provider.exchange}"
    assert store.saved == [(root, f"{candidate}:{provider.exchange}", "volume_crossover")]

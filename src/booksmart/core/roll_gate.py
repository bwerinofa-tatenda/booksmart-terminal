"""Move the confirmed contract when the tape says the next month has taken over.

Phase 3 of ``docs/gc-roll-volume-crossover-plan-2026-07-23.md``. Phase 2 made the
confirmed contract authoritative and left ``commit_roll`` as the only thing that can
move it; this is what calls it.

The reason it exists at all is that the Rithmic front-month flag carries no liquidity
gate. It is a report about a flag, not evidence that anyone is trading the contract it
names, and following it once left GC pointed at a contract with no volume for four
days. So the gate asks the only question that actually settles the matter: over the
last complete settled sessions, is the next contract trading more than the one we are
on?

Two units, and the split is what keeps the decision testable. ``crossover_confirmed``
is a pure function over two ``{trade_date: volume}`` maps, so D3 and D4 need no bridge,
no database and no clock to pin. ``RollGate`` fills those maps and acts on the answer.

Restart safety falls out of that purity rather than being engineered: the confirmation
is a function of history with no persisted counter, so a process that dies mid-roll
loses nothing and reaches the same conclusion on its next run. That is also why the
gate is safe to run on a startup catch-up as well as a daily cron.
"""

from __future__ import annotations

import logging
from collections.abc import Mapping
from datetime import date, datetime, timedelta

from booksmart.core.contract_state import CONTRACT_SOURCE_CROSSOVER

logger = logging.getLogger(__name__)

# D3. Two settled sessions, so one down-session breaks a confirmation and the gate
# cannot flip-flop across a roll.
DEFAULT_CONFIRM_SESSIONS = 2

# How far back the daily fetch reaches. Sized in calendar days rather than in
# sessions because two settled sessions can span a long weekend and a holiday, and a
# window that returns only one session never confirms anything.
DEFAULT_LOOKBACK_DAYS = 10

# Calendar days allowed per settled session when the default window is derived from
# the session count. Three rather than two for the reason above: a weekend and a
# holiday can sit between two settled sessions.
_DAYS_PER_SESSION = 3

# How old a bar's stamp must be before its period is certainly over. One hour past
# the longest trading day, which is measured rather than assumed: production minute
# bars break for 61 minutes at 21:00 UTC every weekday, so the day runs 22:00 to
# 21:00 and is 23 hours. See _daily_volume for why the gate bounds the instant
# rather than trusting the date.
_SETTLED_AFTER_HOURS = 24

# The statuses a bar fetch may be trusted on, copied from
# ``backfill/orchestrator.py::maintain_daily_bars`` rather than invented here.
_USABLE_STATUSES = {"complete", "empty"}


def crossover_confirmed(
    confirmed: Mapping[date, int],
    candidate: Mapping[date, int],
    *,
    today: date,
    sessions: int = DEFAULT_CONFIRM_SESSIONS,
) -> bool:
    """Whether ``candidate`` has out-traded ``confirmed`` in the last settled sessions.

    D3: strictly greater, in EACH of the last ``sessions`` complete settled sessions.
    Strictly, because equal volume is not a takeover; each rather than on aggregate,
    because a single blowout session would otherwise carry a contract that is
    otherwise trailing.

    D4: a complete settled session is one whose trade date is strictly before
    ``today``. Today's bar is still forming, so a candidate can lead at the open and
    trail by the close, and admitting it would let the gate roll on a partial session.

    The sessions come from the UNION of both contracts' dates, and a missing bar reads
    as zero volume. That is what lets an expired confirmed contract be rolled off at
    all: once it stops trading it stops producing bars, and reading the session list
    off it alone would leave the gate with nothing to compare forever.
    """
    settled = sorted(d for d in set(confirmed) | set(candidate) if d < today)
    if len(settled) < sessions:
        return False
    return all(
        candidate.get(d, 0) > confirmed.get(d, 0) for d in settled[-sessions:]
    )


class RollGate:
    """Confirm a roll against daily volume and commit it.

    ``fetcher`` is anything exposing ``HistoricalBarFetcher.fetch_minute_bars``;
    ``store`` anything exposing ``ContractStateStore.save``. Both are injected rather
    than constructed because the gate is scheduled beside the rest of the runtime,
    which already owns a bridge connection and a session factory.
    """

    def __init__(
        self,
        provider,
        *,
        store,
        fetcher,
        sessions: int = DEFAULT_CONFIRM_SESSIONS,
        lookback_days: int | None = None,
    ) -> None:
        self._provider = provider
        self._store = store
        self._fetcher = fetcher
        self._sessions = sessions
        # The two knobs are one knob. ROLL_CONFIRM_SESSIONS is settable and this was
        # not, so asking for more sessions than a fixed ten-day window can hold
        # disabled the gate outright and said nothing: crossover_confirmed's floor
        # returns False exactly as it does for a contract that has not crossed over.
        self._lookback_days = (
            lookback_days
            if lookback_days is not None
            else max(DEFAULT_LOOKBACK_DAYS, sessions * _DAYS_PER_SESSION)
        )

    async def run(self, now: datetime) -> str | None:
        """One evaluation. Returns the new instrument if it rolled, else None.

        Every failure path returns None rather than raising. The gate runs on a cron,
        a briefly unavailable bridge is the expected case rather than the exceptional
        one, and there is no state to repair before the next run.
        """
        provider = self._provider

        # D10. The operator pin outranks the gate, and outranks it before any work is
        # done: the fetch is the expensive half and its answer cannot matter here.
        if provider.contract_override:
            return None

        confirmed_instrument = provider.last_instrument
        if not confirmed_instrument:
            logger.info("roll_gate.skipped reason=no_confirmed_contract")
            return None

        confirmed_symbol = confirmed_instrument.split(":", 1)[0]
        today = now.date()

        # D2. The candidate follows the CONFIRMED contract, not the calendar's front
        # month. Phase 2 is precisely what allows those two to disagree, and asking
        # the calendar would silently skip a month whenever they do.
        calendar = provider.calendar
        try:
            candidate = calendar.get_next_contract(
                calendar.contract_for_symbol(confirmed_symbol, as_of=today)
            )
        except (ValueError, KeyError):
            logger.warning(
                "roll_gate.candidate_unresolved symbol=%s", confirmed_symbol,
                exc_info=True,
            )
            return None

        start = now - timedelta(days=self._lookback_days)
        confirmed_volume = await self._daily_volume(confirmed_symbol, start, now)
        if confirmed_volume is None:
            return None
        candidate_volume = await self._daily_volume(candidate.symbol, start, now)
        if candidate_volume is None:
            return None

        if not crossover_confirmed(
            confirmed_volume, candidate_volume, today=today, sessions=self._sessions
        ):
            return None

        new_instrument = f"{candidate.symbol}:{provider.exchange}"
        rolled = provider.commit_roll(new_instrument, source=CONTRACT_SOURCE_CROSSOVER)
        if rolled is None:
            # Already on it, so there is nothing to record. D5 runs this on a startup
            # catch-up as well as a daily cron, and the two can interleave inside the
            # awaited fetches above, so both can arrive here having confirmed the same
            # crossover. What this guard prevents is the write below: a second
            # active_contract row and a second roll_gate.rolled line for one roll. It
            # is NOT what protects the change listeners, which is worth stating
            # because the comment here used to claim it was: commit_roll short-circuits
            # on old == new_instrument and returns before _fire_change_listeners_sync
            # (active_instrument.py:445-447), so no second HELLO and no second recorder
            # re-image was ever reachable from here.
            return None

        await self._store.save(
            provider.root_symbol, new_instrument, source=CONTRACT_SOURCE_CROSSOVER
        )
        logger.info(
            "roll_gate.rolled root=%s from=%s to=%s sessions=%d",
            provider.root_symbol, confirmed_instrument, new_instrument, self._sessions,
        )
        return rolled

    async def _daily_volume(
        self, symbol: str, start: datetime, end: datetime
    ) -> dict[date, int] | None:
        """Daily volume by trade date, or None when the fetch cannot be trusted.

        None and an empty map mean different things and the caller acts on the
        difference: an empty map is a contract that did not trade, which is a real
        answer and can confirm a roll off an expired month, while None is a fetch that
        cannot be trusted. Under-reported volume on the confirmed contract rolls early,
        which is the failure this gate exists to prevent, so every way a fetch can
        under-report has to reach None rather than a small map. There are three, and
        the third is why the count is checked below rather than the status alone: the
        call raises, the bridge reports a status outside _USABLE_STATUSES, or it
        reports a good status over a payload that lost bars in flight.
        """
        try:
            bars, status = await self._fetcher.fetch_minute_bars(
                symbol=symbol,
                exchange=self._provider.exchange,
                start_utc=start,
                end_utc=end,
                bar_kind="daily",
            )
        except Exception:
            logger.warning("roll_gate.fetch_failed symbol=%s", symbol, exc_info=True)
            return None

        resolved = status.get("status")
        if resolved not in _USABLE_STATUSES:
            logger.warning(
                "roll_gate.fetch_unusable symbol=%s status=%s", symbol, resolved
            )
            return None

        # A short payload under a trustworthy status, which the status alone cannot
        # catch. The bridge counts what it published (HistoryPlantClient.cs:456, into
        # the status at :181) while the fetcher counts what arrived and decoded
        # (feeds/historical.py:204-213), and nothing between the two filters, so a
        # disagreement is a lost message. Both directions are refused because either
        # way the map was not built from the payload the bridge described.
        expected = status.get("bar_count")
        if isinstance(expected, int) and len(bars) != expected:
            logger.warning(
                "roll_gate.fetch_short symbol=%s got=%d want=%d",
                symbol, len(bars), expected,
            )
            return None

        # Settled means the bar's PERIOD ended, which its date does not establish.
        # Ssboe is the vendor's marker copied through unchanged
        # (HistoryPlantClient.cs:358, historical.py:92) and has no documented meaning
        # for a daily bar; the trade date and the session-open instant are both
        # ordinary readings, and the second is the CME shape. Under it a bar carries
        # the date BEFORE its trade date, so on the startup catch-up, which runs at
        # any hour, a session hours old passes crossover_confirmed's d < today.
        #
        # This bound holds under either reading, and under any other where the stamp
        # falls inside the session it names: production minute bars break 61 minutes
        # at 21:00 UTC daily and Fri 21:00 to Sun 22:00, so the longest trading day
        # is 23 hours and a stamp a full day old cannot belong to a live session.
        # The cost is at most one session of lag; the cost of the other direction is
        # rolling the product early, which is what this gate exists to prevent.
        cutoff = end - timedelta(hours=_SETTLED_AFTER_HOURS)
        return {
            bar.timestamp.date(): int(bar.volume)
            for bar in bars
            if bar.timestamp <= cutoff
        }

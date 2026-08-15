"""The capture recorder must scope to the active contract, not to the product root.

Operator ruling 2026-08-14, transcribed in ``docs/heatmap-feasibility.md`` §66.5 and
``tasks/operator-rulings.md``: the recorder filters to the resolved front month, and
also admits the next contract while both are legitimately live across a roll. Not
front-month-only, and not record-everything-and-filter-at-read.

The defect these tests pin is measured in §66.1 and §66.2. ``_futures_symbol_in_scope``
gates on ``symbol.startswith(self._instrument_root)``, and ``"ESZ6".startswith("ES")``
is ``True``, so every contract month on the right exchange is written to
``public.trades`` and ``public.bbo_quotes``. It has already happened once: 289,141
back-month rows across ESZ6 and NQZ6 between 2026-08-12 15:06Z and 2026-08-13 00:30Z.

Why the roll arm matters as much as the drop arm: front-month-only is the option the
ruling explicitly rejected. The history plant deletes expired contracts, so the live
recorder holds the only surviving tail of the outgoing month, and an exact match drops
that tail mid-session and permanently. The second test is what stops a fix from being
tightened into that.

Both tests build a real ``ActiveInstrumentProvider`` over the real ES calendar rather
than a stub, so what they exercise is the production resolution path. ``roll_days`` is
what makes them deterministic without freezing the clock: ``get_front_month`` compares
only ``as_of`` against ``first_notice_date`` and never reads ``roll_days``
(``contract_calendar.py:308-343``), while ``should_roll`` measures its window off it
(``:389-395``). So the two can be moved independently, and each test asserts the
window state it depends on instead of assuming it.
"""

from booksmart.core.active_instrument import ActiveInstrumentProvider


def _trade_tick(symbol: str):
    from booksmart.feeds.nats_feed import (
        _K_AGGRESSOR,
        _K_SSBOE,
        _K_SYMBOL,
        _K_TRADE_PRICE,
        _K_TRADE_SIZE,
        _K_TYPE,
        _TICK_TRADE,
    )

    return {
        _K_TYPE: _TICK_TRADE,
        _K_SYMBOL: symbol,
        _K_TRADE_PRICE: 20000.0,
        _K_TRADE_SIZE: 5,
        _K_AGGRESSOR: 1,
        _K_SSBOE: 1_800_000_000,
    }


def _recorder(provider):
    from booksmart.recorder.capture import CaptureRecorder

    return CaptureRecorder(
        batch_writer=object(),
        nats_url="",
        instrument_root="ES",
        active_instrument_provider=provider,
    )


def _front_and_next(provider) -> tuple[str, str]:
    """The resolved front month and the contract after it, as bare symbols."""
    front = provider.get_symbol()
    chain = provider.get_contract_chain(count=2)
    assert chain[0].symbol == front, (
        f"calendar chain head {chain[0].symbol} disagrees with the resolved "
        f"front month {front}; the test's premise is broken, not the recorder"
    )
    return front, chain[1].symbol


def test_back_month_is_dropped_outside_the_roll_window():
    """The defect itself: today a back month is admitted because it shares the root."""
    provider = ActiveInstrumentProvider(root_symbol="ES", roll_days=0)
    assert provider.should_roll() is False, (
        "premise: with roll_days=0 the roll window starts at first notice, and the "
        "front month is by definition before its own first notice"
    )
    front, nxt = _front_and_next(provider)

    rec = _recorder(provider)
    assert rec._trade_row(_trade_tick(front)) is not None
    assert rec._trade_row(_trade_tick(nxt)) is None


def test_next_contract_is_kept_during_the_roll_window():
    """The other half of the ruling: both contracts are live across a roll."""
    provider = ActiveInstrumentProvider(root_symbol="ES", roll_days=400)
    assert provider.should_roll() is True, (
        "premise: 400 business days before first notice is unconditionally in the past"
    )
    front, nxt = _front_and_next(provider)

    rec = _recorder(provider)
    assert rec._trade_row(_trade_tick(front)) is not None
    assert rec._trade_row(_trade_tick(nxt)) is not None


def test_foreign_root_is_still_dropped_with_a_provider_attached():
    """The root filter is not replaced by the contract filter, it is narrowed.

    Council #9's guard separates ES from NQ and from the MES/MNQ micros on the shared
    CME exchange. Adding contract scoping must not open that back up.
    """
    provider = ActiveInstrumentProvider(root_symbol="ES", roll_days=0)
    rec = _recorder(provider)

    assert rec._trade_row(_trade_tick("NQM6")) is None
    assert rec._trade_row(_trade_tick("MESM6")) is None

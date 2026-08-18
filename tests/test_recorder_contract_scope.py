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
    """Built exactly the way main.py builds it: constructed first, provider injected.

    The injection is the production path (``main.py:1870`` constructs, ``:1967``
    injects), so the tests go through it rather than through a constructor argument
    that would exist only for them.
    """
    from booksmart.recorder.capture import CaptureRecorder

    rec = CaptureRecorder(
        batch_writer=object(),
        nats_url="",
        instrument_root="ES",
    )
    rec.set_active_instrument_provider(provider)
    return rec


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


class _BridgeFeedStub:
    """The two methods ``ActiveInstrumentProvider.set_feed`` actually calls.

    This is not a stand-in for anything the recorder talks to. It sits at the far
    edge of the provider, in the bridge's place, so every step between the push and
    the recorder's cache is real code: ``set_feed`` (``active_instrument.py:258``)
    registers the provider's own handler, ``_on_feed_front_month_change`` (``:443``)
    decides a roll happened, and ``_fire_change_listeners_sync`` (``:489``) calls
    the recorder's listener with ``(old, new)``.
    """

    def __init__(self) -> None:
        self._listeners: list = []
        self._front: str | None = None

    def on_front_month_change(self, callback) -> None:
        self._listeners.append(callback)

    def get_cached_front_month(self, root: str, exchange: str) -> str | None:
        return self._front

    def push(self, root: str, exchange: str, symbol: str) -> None:
        """One bridge front-month message. First call seeds, later ones roll."""
        old, self._front = self._front, symbol
        for callback in self._listeners:
            callback(root, exchange, old, symbol)


def test_a_mid_session_roll_invalidates_the_cached_scope():
    """The scope cache is keyed on the DATE, so a roll must drop it explicitly.

    Without this the cache holds the pre-roll scope until the date changes, which
    inverts the whole fix: the recorder would drop ticks for the contract that just
    became the front month, and losing live rows on the active contract is worse
    than the back-month over-capture being fixed here. It is reachable outside a
    roll window too, because the bridge flag can flip while ``should_roll()`` is
    still ``False`` (the early-flag case ``_contract_scope`` is written for), and
    then the cached scope holds one symbol and it is the wrong one.

    Ordered the way ``main.py`` orders it: provider (``:1964``), recorder attach
    (``:1974``), feed (``:1980``).
    """
    provider = ActiveInstrumentProvider(root_symbol="ES", roll_days=0)
    exchange = provider.get_active_instrument().split(":", 1)[1]
    front, nxt = _front_and_next(provider)

    rec = _recorder(provider)
    feed = _BridgeFeedStub()
    provider.set_feed(feed)

    feed.push("ES", exchange, front)
    assert rec._trade_row(_trade_tick(front)) is not None
    assert rec._trade_row(_trade_tick(nxt)) is None, "premise: the cache now holds {front}"

    feed.push("ES", exchange, nxt)
    assert provider.get_symbol() == nxt, (
        "premise: the push must move the provider itself, otherwise this test "
        "proves nothing about the recorder"
    )
    assert rec._trade_row(_trade_tick(nxt)) is not None


def test_an_early_bridge_flip_widens_the_scope_without_moving_the_contract():
    """The recorder must hold both months while the flag and the gate disagree.

    D8 and D9 change what ``get_symbol()`` answers during exactly the window this
    file's ruling is about. Before them the bridge push moved the provider, so an
    early flip made the scope ``{incoming}`` and dropped the outgoing month. After
    them the confirmed contract wins, so the same flip would leave the scope
    ``{outgoing}`` and drop the INCOMING month instead. The ruling of 2026-08-14
    rejects both: over-capture can be deleted, live rows on a contract that is
    genuinely trading cannot be repaired, so the union has to carry the flag's
    answer as well as the confirmed one.

    Outside the calendar roll window on purpose. Inside it the ``should_roll`` arm
    already contributes the next contract, which would hide the defect: this is the
    early-flag case, where the flag flips while ``should_roll()`` is still False.

    Red at ``5bf4e63`` on the premise rather than the subject, and that is the
    correct red: pre-D8 the bridge answer outranks the confirmed one, so
    ``get_symbol()`` returns the incoming month and the premise assert is what
    fails. Phase 2 is what makes the premise true.
    """
    provider = ActiveInstrumentProvider(root_symbol="ES", roll_days=0)
    assert provider.should_roll() is False, (
        "premise: outside the roll window, so the roll arm of the union adds "
        "nothing and the bridge tier is the only thing under test"
    )
    exchange = provider.get_active_instrument().split(":", 1)[1]
    front, nxt = _front_and_next(provider)

    # Primed the way seed_active_contract primes it at boot, which is what makes
    # the confirmed tier answer at all.
    provider.prime_initial_instrument(f"{front}:{exchange}")

    rec = _recorder(provider)
    feed = _BridgeFeedStub()
    provider.set_feed(feed)
    feed.push("ES", exchange, nxt)

    assert provider.get_symbol() == front, (
        "premise: the confirmed contract still wins, because the volume gate has "
        "not agreed with the flag yet; that is what D8 is for"
    )
    assert rec._trade_row(_trade_tick(front)) is not None, (
        "the outgoing month is still trading and the history plant deletes it "
        "on expiry, so this tail exists nowhere else"
    )
    assert rec._trade_row(_trade_tick(nxt)) is not None, (
        "the flag says this contract is live; capturing it early costs storage, "
        "and not capturing it costs rows that cannot be recovered"
    )


def test_foreign_root_is_still_dropped_with_a_provider_attached():
    """Composition check: attaching a provider does not admit foreign roots.

    Read what this does and does not pin, because it looks like a root-filter guard
    and is not one. Mutating the root check away leaves this test GREEN, and kills
    ``test_recorder_drops_foreign_root_futures_tick`` in
    ``tests/test_wp10_fix_b_esnq.py`` instead. The reason is that with a provider
    attached the contract filter is strictly narrower than the root filter: NQM6 is
    not in a scope built from ES contracts, so it is dropped either way.

    So the root check is pinned by the WP10 test, which builds a recorder with no
    provider and therefore reaches the root check as the only filter. This test pins
    the composition of the two, which is a different and weaker claim, and it is kept
    because that composition is what a future change to either filter would break.
    """
    provider = ActiveInstrumentProvider(root_symbol="ES", roll_days=0)
    rec = _recorder(provider)

    assert rec._trade_row(_trade_tick("NQM6")) is None
    assert rec._trade_row(_trade_tick("MESM6")) is None

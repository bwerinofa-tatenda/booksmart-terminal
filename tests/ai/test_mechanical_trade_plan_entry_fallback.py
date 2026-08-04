"""The entry fallback in ``_fill_mechanical_trade_plan``.

When the model emits a directional signal without a parseable ENTRY line, the
mechanical placeholder has to source the entry price itself. It used to scan
three TOP-LEVEL context keys — "price", "last_price", "current_price" — none of
which is ever assigned on the signal context: the live price is nested, under
``ctx["delta"]["last_price"]`` with a fallback to
``ctx["large_trades"]["last_seen_trade_price"]``. The scan therefore never
matched, the fill returned early, and the signal shipped with NO stop and NO
targets.

These tests pin that: an ENTRY-less LONG/SHORT built from a realistically-shaped
context must come out with a stop and three targets.
"""

import pytest

from booksmart.ai.orchestrator import AIOrchestrator


class _Tracker:
    def __init__(self, ladder):
        self._ladder = ladder

    def get_regime_ladder(self, instrument):  # noqa: ARG002 - shape match
        return self._ladder


class _Context:
    def __init__(self, ladder):
        self.delta_tracker = _Tracker(ladder)


def _orchestrator(range_points=4.0):
    """A real AIOrchestrator with only the ladder dependency supplied.

    ``__new__`` avoids the full constructor (providers, repos, schedulers) while
    keeping the REAL ``_fill_mechanical_trade_plan`` / ``_live_15m_range`` under
    test — the production code path, not a reimplementation.
    """
    orch = AIOrchestrator.__new__(AIOrchestrator)
    orch.context = _Context({"15m": {"range_points": range_points}})
    return orch


def _ctx(last_price=2000.0):
    """Signal context shaped the way the live one is: price NESTED under delta."""
    return {"instrument": "GCZ6:COMEX", "delta": {"last_price": last_price}}


@pytest.mark.parametrize(
    "signal_type,expected_stop",
    [
        # 1.5 x 4.0 range = 6.0 risk. LONG risks down, SHORT risks up.
        ("LONG", 1994.0),
        ("SHORT", 2006.0),
    ],
)
def test_entry_falls_back_to_the_nested_live_price(signal_type, expected_stop):
    signal = {"signal_type": signal_type, "entry_price": None, "stop_loss": None, "targets": []}

    _orchestrator()._fill_mechanical_trade_plan(signal, _ctx())

    assert signal["entry_price"] == 2000.0
    assert signal["stop_loss"] == expected_stop
    assert len(signal["targets"]) == 3


def test_the_dead_top_level_keys_are_not_what_makes_it_work():
    """The entry can only have come from the nested key.

    The context carries ONLY the nested price, and 2500 matches no constant in
    the module — not a stop multiple, not a target multiple, not the range — so
    a passing assertion cannot be satisfied by anything but
    ``ctx["delta"]["last_price"]``.
    """
    signal = {"signal_type": "LONG", "entry_price": None, "stop_loss": None, "targets": []}
    ctx = _ctx(2500.0)
    assert "price" not in ctx and "last_price" not in ctx and "current_price" not in ctx

    _orchestrator()._fill_mechanical_trade_plan(signal, ctx)

    # 2500 is NOT the stop multiple, the range, or any constant in the module —
    # it can only have come from ctx["delta"]["last_price"].
    assert signal["entry_price"] == 2500.0
    assert signal["stop_loss"] == 2494.0


def test_a_parsed_entry_is_never_overwritten_by_the_fallback():
    signal = {"signal_type": "LONG", "entry_price": 2010.0, "stop_loss": None, "targets": []}

    _orchestrator()._fill_mechanical_trade_plan(signal, _ctx(2000.0))

    assert signal["entry_price"] == 2010.0
    assert signal["stop_loss"] == 2004.0


def test_the_old_top_level_keys_are_not_a_price_source():
    """Pins the defect: restoring the top-level scan must fail this test.

    A context carrying ONLY "price"/"last_price"/"current_price" is not a real
    live context — those keys are assigned nowhere. If the old scan comes back
    it would read 9999.0 here and fill a plan; the correct behaviour is to fill
    nothing, exactly as when no price is available at all.
    """
    signal = {"signal_type": "LONG", "entry_price": None, "stop_loss": None, "targets": []}
    ctx = {
        "instrument": "GCZ6:COMEX",
        "price": 9999.0,
        "last_price": 9999.0,
        "current_price": 9999.0,
    }

    _orchestrator()._fill_mechanical_trade_plan(signal, ctx)

    assert signal["stop_loss"] is None
    assert signal["targets"] == []


def test_no_price_anywhere_still_leaves_the_signal_untouched():
    signal = {"signal_type": "LONG", "entry_price": None, "stop_loss": None, "targets": []}

    _orchestrator()._fill_mechanical_trade_plan(signal, {"instrument": "GCZ6:COMEX"})

    assert signal["stop_loss"] is None
    assert signal["targets"] == []

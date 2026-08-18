"""Tests for scripts/probe_book_reseed.py, the C2 deciding measurement.

C2 publishes commands against the PRODUCTION Rithmic session. The whole reason
it is safe to run at all is C-D6's proxy: it reseeds ``MESU6:CME``, a micro
contract no product subscribes to and no recorder admits, rather than a product
symbol. ``SubscriptionManager.ReseedMarketData`` keys on ``symbol:exchange`` and
unsubscribes exactly that key, so the symbol argument is the only thing standing
between this probe and taking a product dark for the measured 0.6 s to 23.6 s
seed latency.

So the symbol guard is pinned here rather than left to the caller's care, and it
is pinned in both directions: the two micros C-D6 names are admitted, and every
product front month is refused.

The geometry helper is pinned for the reason the study's own probe records in its
header: a level count is the datum C2 reports, and a helper that counts deleted
levels reports a book that is not there.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "probe_book_reseed.py"
_spec = importlib.util.spec_from_file_location("probe_book_reseed", _SCRIPT)
probe = importlib.util.module_from_spec(_spec)
sys.modules["probe_book_reseed"] = probe
_spec.loader.exec_module(probe)


def test_the_two_micros_c_d6_names_are_admitted():
    assert probe.probe_symbol_is_safe("MESU6") is True
    assert probe.probe_symbol_is_safe("MNQU6") is True


def test_every_product_front_month_is_refused():
    # The three symbols this repository actually subscribes to. Each one would
    # cost that product its trade and BBO feed for the reseed's dark window.
    for symbol in ("ESU6", "NQU6", "GCZ6"):
        assert probe.probe_symbol_is_safe(symbol) is False


def test_a_lowercase_micro_is_refused_because_rithmic_symbols_are_upper():
    # Refusing is the safe direction: "mesu6" would not match the M-prefix
    # argument C-D6 rests on either, so the guard must not be case-folded.
    assert probe.probe_symbol_is_safe("mesu6") is False


def test_geometry_counts_only_levels_that_are_still_there():
    # A size of 0 is a delete, not a level (study section 35.5).
    geo = probe.book_geometry(
        [(6100.25, 4), (6100.00, 0), (6099.75, 7)],
        [(6100.50, 2), (6100.75, 0)],
    )
    assert geo["bid_levels"] == 2
    assert geo["ask_levels"] == 1


def test_geometry_reports_the_price_range_of_the_live_levels():
    geo = probe.book_geometry(
        [(6100.25, 4), (6099.75, 7), (6098.00, 0)],
        [(6100.50, 2), (6101.00, 3)],
    )
    assert geo["bid_range"] == (6099.75, 6100.25)
    assert geo["ask_range"] == (6100.50, 6101.00)


def test_geometry_survives_a_side_with_nothing_on_it():
    # The absent-image case reaches this helper too, and a crash there would
    # read as the probe failing rather than as the book being empty.
    geo = probe.book_geometry([], [(6100.50, 2)])
    assert geo["bid_levels"] == 0
    assert geo["bid_range"] is None
    assert geo["ask_range"] == (6100.50, 6100.50)

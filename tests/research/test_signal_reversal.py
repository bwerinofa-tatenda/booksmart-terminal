"""Pin the two trades that follow a stop: the reverse, and the re-entry.

The subject is ``booksmart.research.signal_reversal``. Every assertion is on a
returned value, never on private state, and each side arm is written so that
reading the same bars on the other side gives a different answer rather than
the same one by luck.

The subject is imported as a module rather than by name so that isort places it
in the first-party block while it does not yet exist, which is what lets the
failing test be committed on its own.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.research import signal_reversal as rev
from booksmart.research.episode_outcomes import Bar
from booksmart.research.signal_capture import ladder_score

T0 = datetime(2026, 9, 3, 14, 0, tzinfo=timezone.utc)


def _bars(specs: list[tuple[int, float, float, float]]) -> list[Bar]:
    return [
        Bar(at=T0 + timedelta(minutes=m), high=h, low=lo, close=c)
        for m, h, lo, c in specs
    ]


def _at(minute: int) -> datetime:
    return T0 + timedelta(minutes=minute)


def _ladder(side: str, entry: float, stop: float, bars: list[Bar], **kw):
    rungs = (105.0, 110.0, 115.0) if side == "LONG" else (95.0, 90.0, 85.0)
    return ladder_score(side, entry, stop, rungs, bars, **kw)


class TestReverseGeometry:
    """The opposite trade: reversed side, entered at the stop it just paid."""

    def test_a_stopped_long_becomes_a_short_entered_at_the_stop(self):
        g = rev.reverse_geometry("LONG", 100.0, 90.0)
        assert g.side == "SHORT"
        assert g.entry == pytest.approx(90.0)
        assert g.stop == pytest.approx(100.0)
        assert g.targets == (80.0, 70.0, 60.0)

    def test_a_stopped_short_becomes_a_long_entered_at_the_stop(self):
        g = rev.reverse_geometry("SHORT", 100.0, 110.0)
        assert g.side == "LONG"
        assert g.entry == pytest.approx(110.0)
        assert g.stop == pytest.approx(100.0)
        assert g.targets == (120.0, 130.0, 140.0)

    def test_the_ladder_is_measured_in_the_reversed_risk_not_in_points(self):
        g = rev.reverse_geometry("LONG", 100.0, 97.5)
        assert g.risk == pytest.approx(2.5)
        assert g.targets == (95.0, 92.5, 90.0)

    def test_the_two_stop_rules_name_one_price(self):
        mirrored = rev.reverse_geometry(
            "SHORT", 4339.8, 4350.2, rev.StopRule.MIRROR_RISK
        )
        at_entry = rev.reverse_geometry(
            "SHORT", 4339.8, 4350.2, rev.StopRule.ORIGINAL_ENTRY
        )
        assert mirrored.stop == at_entry.stop == 4339.8
        assert mirrored.targets == at_entry.targets

    def test_the_two_stop_rules_part_when_the_stop_is_on_the_wrong_side(self):
        mirrored = rev.reverse_geometry(
            "LONG", 4339.8, 4350.2, rev.StopRule.MIRROR_RISK
        )
        at_entry = rev.reverse_geometry(
            "LONG", 4339.8, 4350.2, rev.StopRule.ORIGINAL_ENTRY
        )
        assert mirrored.stop == 4360.6
        assert at_entry.stop == 4339.8
        assert mirrored.targets == at_entry.targets

    def test_the_prices_are_rounded_off_the_floating_subtraction(self):
        g = rev.reverse_geometry("SHORT", 4339.8, 4350.2)
        assert g.risk == pytest.approx(10.4)
        assert g.targets == (4360.6, 4371.0, 4381.4)

    def test_a_stop_sitting_on_the_entry_is_refused(self):
        with pytest.raises(ValueError):
            rev.reverse_geometry("LONG", 100.0, 100.0)

    def test_an_unknown_side_is_refused(self):
        with pytest.raises(ValueError):
            rev.reverse_geometry("FLAT", 100.0, 90.0)


class TestFirstReturn:
    """When price next trades back through a level, on the trade's own side."""

    def test_a_long_returns_when_a_high_reaches_the_entry(self):
        bars = _bars([(1, 96, 92, 95), (2, 99, 94, 98), (3, 101, 97, 100)])
        found = rev.first_return("LONG", 100.0, bars)
        assert found is not None
        assert found.at == _at(3)

    def test_the_boundary_belongs_to_the_return(self):
        bars = _bars([(1, 99, 92, 95), (2, 100, 94, 99)])
        found = rev.first_return("LONG", 100.0, bars)
        assert found is not None
        assert found.at == _at(2)

    def test_a_short_returns_when_a_low_reaches_the_entry(self):
        bars = _bars([(1, 108, 104, 105), (2, 106, 101, 102), (3, 103, 99, 100)])
        found = rev.first_return("SHORT", 100.0, bars)
        assert found is not None
        assert found.at == _at(3)

    def test_the_long_reading_of_the_short_bars_returns_the_first_bar(self):
        bars = _bars([(1, 108, 104, 105), (2, 106, 101, 102), (3, 103, 99, 100)])
        found = rev.first_return("LONG", 100.0, bars)
        assert found is not None
        assert found.at == _at(1)

    def test_price_that_never_comes_back_returns_nothing(self):
        bars = _bars([(1, 96, 92, 95), (2, 97, 91, 93), (3, 95, 88, 90)])
        assert rev.first_return("LONG", 100.0, bars) is None

    def test_an_empty_window_returns_nothing(self):
        assert rev.first_return("LONG", 100.0, []) is None

    def test_the_earliest_qualifying_bar_wins_whatever_order_it_arrives_in(self):
        bars = _bars([(5, 104, 97, 103), (2, 101, 96, 100), (9, 108, 99, 107)])
        found = rev.first_return("LONG", 100.0, bars)
        assert found is not None
        assert found.at == _at(2)

    def test_an_unknown_side_is_refused(self):
        with pytest.raises(ValueError):
            rev.first_return("FLAT", 100.0, _bars([(1, 101, 99, 100)]))


class TestOutcomeLabel:
    """The one word the report prints for a hypothetical trade."""

    def test_the_furthest_rung_reached_names_the_outcome(self):
        bars = _bars([(1, 104, 99, 103), (2, 108, 102, 107)])
        assert rev.outcome_label(_ladder("LONG", 100.0, 95.0, bars)) == "T1"

    def test_reaching_the_third_rung_names_the_third(self):
        bars = _bars([(1, 104, 99, 103), (2, 118, 102, 117)])
        assert rev.outcome_label(_ladder("LONG", 100.0, 95.0, bars)) == "T3"

    def test_a_ladder_the_stop_won_is_reported_as_a_stop(self):
        bars = _bars([(1, 101, 94, 95)])
        assert rev.outcome_label(_ladder("LONG", 100.0, 95.0, bars)) == rev.STOPPED

    def test_a_ladder_nothing_decided_is_neither_a_target_nor_a_stop(self):
        bars = _bars([(1, 101, 99, 100)])
        ladder = _ladder("LONG", 100.0, 95.0, bars, window_complete=False)
        assert rev.outcome_label(ladder) == rev.UNDECIDED

    def test_a_trade_that_was_never_entered_is_not_a_loss(self):
        assert rev.outcome_label(None) == rev.NOT_ENTERED


class TestTheOppositeTradeOverBars:
    """The reversed geometry run through the shipped ladder scorer."""

    def test_a_reversed_long_that_runs_two_rungs_scores_two_r(self):
        g = rev.reverse_geometry("LONG", 100.0, 90.0)
        bars = _bars([(1, 92, 84, 85), (2, 88, 69, 71)])
        scored = ladder_score(g.side, g.entry, g.stop, g.targets, bars)
        assert rev.outcome_label(scored) == "T2"
        assert scored.r == pytest.approx(2.0)

    def test_a_reversed_long_stopped_at_the_original_entry_scores_minus_one(self):
        g = rev.reverse_geometry("LONG", 100.0, 90.0)
        bars = _bars([(1, 101, 88, 100)])
        scored = ladder_score(g.side, g.entry, g.stop, g.targets, bars)
        assert rev.outcome_label(scored) == rev.STOPPED
        assert scored.r == pytest.approx(-1.0)

    def test_the_reversal_wins_the_bars_the_original_lost(self):
        bars = _bars([(1, 92, 84, 85), (2, 88, 69, 71)])
        original = ladder_score("LONG", 100.0, 90.0, (110.0, 120.0, 130.0), bars)
        g = rev.reverse_geometry("LONG", 100.0, 90.0)
        reversed_score = ladder_score(g.side, g.entry, g.stop, g.targets, bars)
        assert original.r == pytest.approx(-1.0)
        assert reversed_score.r == pytest.approx(2.0)


class TestTheReEntryOverBars:
    """The original geometry taken again, once price comes back to the entry."""

    def test_a_re_entry_that_reaches_its_first_rung_scores_its_r(self):
        arm = _bars([(1, 92, 88, 90), (2, 101, 95, 100), (3, 112, 99, 111)])
        entered = rev.first_return("LONG", 100.0, arm)
        assert entered is not None
        assert entered.at == _at(2)
        after = [b for b in arm if b.at > entered.at]
        scored = ladder_score("LONG", 100.0, 90.0, (110.0, 120.0, 130.0), after)
        assert rev.outcome_label(scored) == "T1"
        assert scored.r == pytest.approx(1.0)

    def test_no_return_to_the_entry_is_not_entered_rather_than_a_loss(self):
        arm = _bars([(1, 92, 88, 90), (2, 94, 86, 87), (3, 91, 82, 83)])
        assert rev.first_return("LONG", 100.0, arm) is None
        assert rev.outcome_label(None) == rev.NOT_ENTERED

"""The O8 dedup replay's admission rules and budget allocator.

The null arm's live control proves the harness reproduces the record, but it
exercises only the null path: it never runs either admission predicate, and it
never exercises the one behaviour the whole leg turns on, which is that a
refused arm consumes no budget and so frees it for a later one.

Loaded by path following ``test_replay_ledger.py`` next door, and registered in
``sys.modules`` before exec for the reason it gives.
"""

from __future__ import annotations

import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "replay_episode_dedup.py"
_spec = importlib.util.spec_from_file_location("replay_episode_dedup", _SCRIPT)
assert _spec and _spec.loader
R = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = R
_spec.loader.exec_module(R)

ES = "ESU6"
GC = "GCZ6"
NY = datetime(2026, 9, 2, 13, 30, tzinfo=timezone.utc)


def _arm(minutes: float, side: str = "LONG", level: float = 7650.0,
         instrument: str = ES, at: datetime | None = None) -> "R.Arm":
    return R.Arm(
        at=(at or NY) + timedelta(minutes=minutes),
        instrument=instrument,
        side=side,
        conviction=0.5,
        level_price=level,
        level_n=1,
        fresh_type="BREAK_ACCEPT",
    )


def _levels(emissions) -> list[float]:
    return [e.arm.level_price for e in emissions]


def _stamps(emissions) -> list[datetime]:
    return [e.arm.at for e in emissions]


class TestAllocator:
    """The delivery budget: three per product per killzone, in time order."""

    def test_budget_caps_a_product_killzone_at_three(self):
        arms = [_arm(i) for i in range(6)]
        assert len(R.allocate(arms, R.admit_all)) == 3

    def test_a_refused_arm_frees_the_budget_for_a_later_one(self):
        # The freed-budget mechanism, and the reason this leg is a replay
        # rather than a filter over the emitted rows.
        arms = [_arm(i) for i in range(6)]
        def refuse_first_two(arm, issued):
            return arm.at >= NY + timedelta(minutes=2)

        issued = R.allocate(arms, refuse_first_two)
        assert _stamps(issued) == [a.at for a in arms[2:5]]

    def test_the_budget_is_per_product(self):
        arms = [_arm(i) for i in range(4)]
        arms += [_arm(i, instrument=GC, level=4380.0) for i in range(4)]
        issued = R.allocate(arms, R.admit_all)
        assert sorted(e.arm.product for e in issued) == ["ES"] * 3 + ["GC"] * 3

    def test_the_budget_refills_at_a_killzone_boundary(self):
        london = datetime(2026, 9, 2, 12, 50, tzinfo=timezone.utc)
        arms = [_arm(i, at=london) for i in range(4)]
        arms += [_arm(i, at=london + timedelta(minutes=20)) for i in range(4)]
        assert len(R.allocate(arms, R.admit_all)) == 6

    def test_the_allocator_reads_arms_in_time_order_not_input_order(self):
        arms = [_arm(9), _arm(0), _arm(3), _arm(6)]
        issued = R.allocate(arms, R.admit_all)
        assert _stamps(issued) == sorted(_stamps(issued))


class TestLevelSideRule:
    """Rule (i): one emission per hour per side, per level within T3."""

    def test_a_repeat_inside_the_window_and_inside_t3_is_refused(self):
        # ES T3 is 7.50 points, so 7653.0 is 3.0 away and inside it.
        arms = [_arm(0, level=7650.0), _arm(2, level=7653.0)]
        assert _levels(R.allocate(arms, R.make_level_side_rule(60))) == [7650.0]

    def test_a_level_beyond_t3_is_admitted(self):
        arms = [_arm(0, level=7650.0), _arm(2, level=7658.0)]
        assert _levels(R.allocate(arms, R.make_level_side_rule(60))) == [
            7650.0, 7658.0
        ]

    def test_the_boundary_itself_is_refused(self):
        arms = [_arm(0, level=7650.0), _arm(2, level=7657.5)]
        assert _levels(R.allocate(arms, R.make_level_side_rule(60))) == [7650.0]

    def test_the_same_level_after_the_window_is_admitted(self):
        arms = [_arm(0, level=7650.0), _arm(61, level=7650.0)]
        assert len(R.allocate(arms, R.make_level_side_rule(60))) == 2

    def test_the_opposite_side_at_the_same_level_is_admitted(self):
        arms = [_arm(0, level=7650.0), _arm(2, side="SHORT", level=7650.0)]
        assert len(R.allocate(arms, R.make_level_side_rule(60))) == 2

    def test_the_window_runs_from_the_issued_row_not_from_the_refused_one(self):
        # Keying on arms seen would restart the clock at every refusal, which
        # is a rolling blackout rather than a dedup. 7656 is 6.0 from the
        # issued 7650 and refused; 7658 is 8.0 away and admitted.
        arms = [_arm(0, level=7650.0), _arm(2, level=7653.0),
                _arm(4, level=7656.0), _arm(6, level=7658.0)]
        assert _levels(R.allocate(arms, R.make_level_side_rule(60))) == [
            7650.0, 7658.0
        ]

    def test_an_arm_with_no_level_is_admitted_rather_than_dropped(self):
        arms = [_arm(0, level=7650.0)]
        arms.append(R.Arm(at=NY + timedelta(minutes=2), instrument=ES,
                          side="LONG", conviction=0.5, level_price=None,
                          level_n=0, fresh_type="BREAK_ACCEPT"))
        assert len(R.allocate(arms, R.make_level_side_rule(60))) == 2


class TestSideHoldRule:
    """Rule (ii): the side must have held for the hold before emitting."""

    def test_a_flip_inside_the_hold_is_refused(self):
        arms = [_arm(0, side="SHORT"), _arm(2, side="LONG")]
        issued = R.allocate(arms, R.make_side_hold_rule(5.0, arms))
        assert [e.arm.side for e in issued] == ["SHORT"]

    def test_a_flip_after_the_hold_is_admitted(self):
        arms = [_arm(0, side="SHORT"), _arm(6, side="LONG")]
        issued = R.allocate(arms, R.make_side_hold_rule(5.0, arms))
        assert [e.arm.side for e in issued] == ["SHORT", "LONG"]

    def test_a_same_side_repeat_is_never_touched(self):
        arms = [_arm(0), _arm(1), _arm(2)]
        assert len(R.allocate(arms, R.make_side_hold_rule(5.0, arms))) == 3

    def test_an_opposite_arm_that_never_emitted_still_blocks(self):
        # The flip the rule catches is the ledger changing its mind, which
        # happens whether or not the budget paid for the other side. The LONG
        # here emits nothing; reading emissions would issue two SHORTs.
        arms = [_arm(0, side="SHORT"), _arm(1), _arm(3, side="SHORT")]
        issued = R.allocate(arms, R.make_side_hold_rule(5.0, arms))
        assert _stamps(issued) == [NY]

    def test_the_other_product_does_not_block(self):
        arms = [_arm(0, side="SHORT", instrument=GC, level=4380.0),
                _arm(2, side="LONG")]
        issued = R.allocate(arms, R.make_side_hold_rule(5.0, arms))
        assert len(issued) == 2


class TestBursts:
    """The pre-registered burst definition, which is not per side."""

    def test_an_opposite_side_pair_on_one_level_is_a_burst(self):
        arms = [_arm(0, side="SHORT", level=7650.0), _arm(2, level=7651.0)]
        assert len(R.bursts(R.allocate(arms, R.admit_all))) == 1

    def test_a_pair_beyond_t3_is_not_a_burst(self):
        arms = [_arm(0, level=7650.0), _arm(2, level=7660.0)]
        assert R.bursts(R.allocate(arms, R.admit_all)) == []

    def test_a_pair_beyond_the_five_minute_window_is_not_a_burst(self):
        arms = [_arm(0, level=7650.0), _arm(6, level=7651.0)]
        assert R.bursts(R.allocate(arms, R.admit_all)) == []


class TestScoreConvention:
    """R is the race verdict read against the named side."""

    @pytest.mark.parametrize(
        "side, verdict, expected",
        [
            ("LONG", R.RaceVerdict.UP, 1.0),
            ("LONG", R.RaceVerdict.DOWN, -1.0),
            ("SHORT", R.RaceVerdict.DOWN, 1.0),
            ("SHORT", R.RaceVerdict.UP, -1.0),
            ("LONG", R.RaceVerdict.NEITHER, 0.0),
            ("LONG", R.RaceVerdict.AMBIGUOUS, 0.0),
            ("LONG", R.RaceVerdict.UNSCORABLE, 0.0),
        ],
    )
    def test_r_reads_the_verdict_against_the_named_side(self, side, verdict, expected):
        emission = R.Emission(arm=_arm(0, side=side), seq=1, prefix="EP020926NY",
                              verdict=verdict)
        assert emission.r == expected

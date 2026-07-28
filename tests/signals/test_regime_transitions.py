"""Unit tests for the regime-transition detector (Plan 2 Commit A).

Local fakes only: sync ladder callable, async SVI callable, sync snapshot
callable, recording EventBus stub. All vectors come from the build sheet
(tasks/regime-transitions-build-sheet.md §A.3).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from itertools import permutations
from types import SimpleNamespace

import pytest

from booksmart.signals.regime_transitions import (
    PRICE_LABELS,
    RegimeTransitionDetector,
    price_kind,
)

_BASE = datetime(2026, 7, 8, 15, 0, tzinfo=timezone.utc)


def T(minute: int) -> datetime:
    return _BASE + timedelta(minutes=minute)


def row(
    price: str | None,
    vol: str | None,
    *,
    returns_points: float | None = 12.0,
    range_points: float | None = 31.0,
    fill: float | None = 0.9,
) -> dict:
    return {
        "price_regime": price,
        "vol_regime": vol,
        "returns_points": returns_points,
        "range_points": range_points,
        "window_fill_pct": fill,
    }


class LadderStub:
    def __init__(self) -> None:
        self.rows: dict[str, dict] = {}

    def set(self, window: str, r: dict) -> None:
        self.rows[window] = r

    def set_all(self, r: dict) -> None:
        for w in ("15m", "30m", "1h"):
            self.rows[w] = dict(r)

    def __call__(self) -> dict:
        return self.rows


class BusStub:
    def __init__(self) -> None:
        self.published: list = []

    async def publish(self, event) -> None:
        # The real EventBus.publish is a coroutine — the detector must AWAIT it
        # (council blocker: a sync stub here concealed a discarded coroutine).
        self.published.append(event)


class SviStub:
    """Async fake; flow=None simulates an unavailable SVI read."""

    def __init__(self, flow: str | None = None) -> None:
        self.flow = flow

    async def __call__(self):
        if self.flow is None:
            return None
        return {"flow_regime": self.flow}


class SviDictStub:
    """Async fake returning a raw dict verbatim (may lack flow_regime)."""

    def __init__(self, payload: dict) -> None:
        self.payload = payload

    async def __call__(self):
        return self.payload


def snapshot_with(bias: str | None, alt_bias: str | None = None):
    alts = [SimpleNamespace(bias=alt_bias)] if alt_bias else []
    return SimpleNamespace(
        parsed_brief=SimpleNamespace(bias=bias, alternatives=alts)
    )


def make_detector(
    *,
    svi: SviStub | None = None,
    snapshot=None,
    confirm_minutes: int = 3,
    cooldown_seconds: int = 600,
):
    ladder = LadderStub()
    bus = BusStub()
    det = RegimeTransitionDetector(
        ladder_getter=ladder,
        svi_getter=svi if svi is not None else SviStub(),
        snapshot_getter=(lambda: snapshot),
        event_bus=bus,
        instrument="GCQ6",
        confirm_minutes=confirm_minutes,
        cooldown_seconds=cooldown_seconds,
    )
    return det, ladder, bus


async def drive(det, ladder, labels: list[tuple[str | None, str | None]], start=0):
    """Feed a per-minute (price, vol) sequence on the 15m window only.

    30m/1h rows are held constant-valid so they seed once and stay quiet.
    """
    events = []
    for i, (p, v) in enumerate(labels):
        ladder.set("15m", row(p, v))
        ladder.set("30m", row("BALANCED", "QUIET"))
        ladder.set("1h", row("BALANCED", "QUIET"))
        events.extend(await det.evaluate_minute(T(start + i)))
    return events


# 1. K-confirmation ---------------------------------------------------------


async def test_onset_confirms_only_after_k_consecutive_minutes():
    det, ladder, bus = make_detector()
    seq = [("BALANCED", "QUIET")]  # seed
    seq += [("DRIFT_UP", "QUIET")] * 2  # streak 1, 2 — below K=3
    events = await drive(det, ladder, seq)
    assert events == [] and bus.published == []

    events = await drive(det, ladder, [("DRIFT_UP", "QUIET")], start=3)
    assert len(events) == 1
    evt = events[0]
    assert (evt.previous_label, evt.new_label, evt.kind) == (
        "BALANCED",
        "DRIFT_UP",
        "ONSET",
    )
    assert evt.confirmed_minutes == 3
    assert bus.published == events


async def test_k1_confirms_on_the_first_differing_minute():
    # council finding 6: at K=1 the fresh pending (streak 1) must satisfy
    # `streak >= K` on the SAME evaluation, not the next one.
    det, ladder, _ = make_detector(confirm_minutes=1)
    events = await drive(det, ladder, [("BALANCED", "QUIET"), ("DRIFT_UP", "QUIET")])
    assert len(events) == 1
    assert events[0].kind == "ONSET"
    assert events[0].confirmed_minutes == 1


async def test_two_minute_flap_then_revert_clears_pending():
    det, ladder, _ = make_detector()
    seq = [
        ("BALANCED", "QUIET"),  # seed
        ("DRIFT_UP", "QUIET"),  # streak 1
        ("DRIFT_UP", "QUIET"),  # streak 2
        ("BALANCED", "QUIET"),  # revert -> pending cleared
        ("DRIFT_UP", "QUIET"),  # streak restarts at 1
        ("DRIFT_UP", "QUIET"),  # 2
    ]
    events = await drive(det, ladder, seq)
    assert events == []


# 2. NO-READ freeze + fill is observability-only ----------------------------


async def test_no_read_minutes_freeze_streaks_without_reset():
    det, ladder, _ = make_detector()
    seq = [
        ("BALANCED", "QUIET"),  # seed
        ("DRIFT_UP", "QUIET"),  # streak 1
        ("DRIFT_UP", "QUIET"),  # streak 2
        (None, "QUIET"),        # NO-READ: freeze (no advance, no reset)
        ("DRIFT_UP", "QUIET"),  # streak 3 -> confirm
    ]
    events = await drive(det, ladder, seq)
    assert len(events) == 1 and events[0].kind == "ONSET"
    assert det.last_no_read == T(3)


async def test_no_read_freezes_vol_axis_streak_too():
    # Sheet A.3 family 2: NO-READ freezes BOTH axis streaks. Pin the VOL
    # side on 30m: a price_regime=None minute must neither advance nor
    # reset a vol pending — confirmation lands on the 3rd VALID read.
    det, ladder, _ = make_detector()
    ladder.set_all(row("BALANCED", "QUIET"))
    await det.evaluate_minute(T(0))  # seed
    events = []
    for i in (1, 2):
        ladder.set("30m", row("BALANCED", "ELEVATED"))  # vol streak 1, 2
        events.extend(await det.evaluate_minute(T(i)))
    ladder.set("30m", row(None, "ELEVATED"))  # NO-READ via price on 30m
    events.extend(await det.evaluate_minute(T(3)))
    assert events == []
    ladder.set("30m", row("BALANCED", "ELEVATED"))  # streak 3 -> confirm
    events.extend(await det.evaluate_minute(T(4)))
    assert len(events) == 1
    evt = events[0]
    assert evt.axis == "VOL" and evt.window == "30m"
    assert (evt.previous_label, evt.new_label) == ("QUIET", "ELEVATED")


async def test_vol_none_is_also_no_read():
    det, ladder, _ = make_detector()
    seq = [
        ("BALANCED", "QUIET"),
        ("DRIFT_UP", None),  # NO-READ via vol
        ("DRIFT_UP", "QUIET"),
        ("DRIFT_UP", "QUIET"),
        ("DRIFT_UP", "QUIET"),
    ]
    events = await drive(det, ladder, seq)
    assert len(events) == 1  # streak counted only on the 3 valid minutes


async def test_low_fill_does_not_freeze_and_is_retained():
    det, ladder, _ = make_detector()
    ladder.set_all(row("BALANCED", "QUIET"))
    await det.evaluate_minute(T(0))  # seed
    events = []
    for i in range(1, 4):
        ladder.set("15m", row("DRIFT_UP", "QUIET", fill=0.4))
        events.extend(await det.evaluate_minute(T(i)))
    assert len(events) == 1
    assert events[0].window_fill_pct == 0.4


# 3. Boot seeding ------------------------------------------------------------


async def test_boot_seeding_emits_nothing():
    det, ladder, bus = make_detector()
    ladder.set_all(row("TRENDING_DOWN", "EXPANDED"))
    events = await det.evaluate_minute(T(0))
    assert events == [] and bus.published == []


async def test_gap_reseed_after_2k_no_reads_emits_nothing():
    det, ladder, _ = make_detector()
    seq = [("BALANCED", "QUIET")]  # seed
    seq += [(None, None)] * 6      # 2*K consecutive NO-READs
    seq += [("TRENDING_UP", "EXPANDED")]  # recovery read -> RESEED, no event
    seq += [("TRENDING_UP", "EXPANDED")] * 3  # stable — nothing pending
    events = await drive(det, ladder, seq)
    assert events == []


async def test_ladder_exception_minutes_accrue_no_read_and_trigger_reseed():
    # council fix 2026-07-16: an exception-manifested ladder outage must
    # accrue NO-READ minutes exactly like an all-None read, so a >= 2K
    # outage reseeds on recovery instead of publishing gap artifacts.
    ladder = LadderStub()
    outage = {"on": False}

    def getter():
        if outage["on"]:
            raise RuntimeError("ladder outage")
        return ladder.rows

    bus = BusStub()
    det = RegimeTransitionDetector(
        ladder_getter=getter,
        svi_getter=SviStub(),
        snapshot_getter=(lambda: None),
        event_bus=bus,
        instrument="GCQ6",
        confirm_minutes=3,
        cooldown_seconds=600,
    )
    ladder.set_all(row("BALANCED", "QUIET"))
    await det.evaluate_minute(T(0))  # seed
    outage["on"] = True
    for i in range(1, 7):  # 2*K = 6 consecutive exception minutes
        assert await det.evaluate_minute(T(i)) == []
    assert det.last_no_read == T(6)
    outage["on"] = False
    ladder.set_all(row("TRENDING_UP", "EXPANDED"))  # flipped during outage
    events = []
    for i in range(7, 11):
        events.extend(await det.evaluate_minute(T(i)))
    assert events == [] and bus.published == []  # reseed swallowed the flip
    assert det._confirmed[("PRICE", "15m")] == "TRENDING_UP"


# 4. Cooldown ----------------------------------------------------------------


async def test_cooldown_mutes_identical_repeat_but_state_moves():
    det, ladder, _ = make_detector()
    seq = [("BALANCED", "QUIET")]
    seq += [("DRIFT_UP", "QUIET")] * 3    # confirm ONSET (publish)
    seq += [("BALANCED", "QUIET")] * 3    # confirm FLAP_RESOLVE (publish)
    seq += [("DRIFT_UP", "QUIET")] * 3    # same edge again, 360s later -> muted
    events = await drive(det, ladder, seq)
    kinds = [e.kind for e in events]
    assert kinds == ["ONSET", "FLAP_RESOLVE"]
    # State still moved despite the muted event.
    assert det._confirmed[("PRICE", "15m")] == "DRIFT_UP"


async def test_held_minutes_measures_from_the_SUPPRESSED_change_not_the_last_publish():
    """The reason ``held_minutes`` is tracked in the detector instead of derived
    from the persisted rows (D92).

    The cooldown mutes an event while still advancing the confirmed label, so a
    hold measured between PUBLISHED transitions spans every muted one in between
    and reports one long regime where there were several short ones. Here the
    label really changed at minute 12; the last published row before that is at
    minute 6. A correct implementation reports 3 minutes, one that only advances
    on publish reports 9 — so this test discriminates them by 3x, not by a
    rounding error.
    """
    det, ladder, _ = make_detector()
    seq = [("BALANCED", "QUIET")]         # 0      seed
    seq += [("DRIFT_UP", "QUIET")] * 3    # 1-3    ONSET        published @3
    seq += [("BALANCED", "QUIET")] * 3    # 4-6    FLAP_RESOLVE published @6
    seq += [("DRIFT_UP", "QUIET")] * 3    # 7-9    ONSET        MUTED (360s < 600s)
    seq += [("BALANCED", "QUIET")] * 3    # 10-12  FLAP_RESOLVE MUTED (360s < 600s)
    seq += [("DRIFT_UP", "QUIET")] * 3    # 13-15  ONSET        published @15 (720s >= 600s)
    events = await drive(det, ladder, seq)

    assert [e.kind for e in events] == ["ONSET", "FLAP_RESOLVE", "ONSET"]
    # BALANCED became the confirmed label at minute 12 — the MUTED transition —
    # so the ONSET published at minute 15 held it for 3 minutes, not 9.
    assert events[-1].held_minutes == pytest.approx(3.0)


async def test_held_minutes_is_none_out_of_a_seeded_label():
    """A seed does not know when the label began, so the first transition out of
    one reports None rather than timing from boot. Same on gap recovery — a
    2*K NO-READ outage reseeds, and the label was in force throughout."""
    det, ladder, _ = make_detector()
    seq = [("BALANCED", "QUIET")]         # 0     boot seed
    seq += [("DRIFT_UP", "QUIET")] * 3    # 1-3   first transition out of the seed
    events = await drive(det, ladder, seq)
    assert len(events) == 1 and events[0].held_minutes is None

    det2, ladder2, _ = make_detector()
    seq2 = [("BALANCED", "QUIET")]        # 0     seed
    seq2 += [("DRIFT_UP", "QUIET")] * 3   # 1-3   real transition, held None
    seq2 += [(None, None)] * 6            # 4-9   2*K NO-READs -> gap
    seq2 += [("BALANCED", "QUIET")]       # 10    recovery read RESEEDS, no event
    seq2 += [("TRENDING_UP", "QUIET")] * 3  # 11-13 transition out of the RESEED
    events2 = await drive(det2, ladder2, seq2)
    assert [e.kind for e in events2] == ["ONSET", "ONSET"]
    assert events2[-1].held_minutes is None


async def test_held_minutes_measures_a_plain_uninterrupted_hold():
    det, ladder, _ = make_detector()
    seq = [("BALANCED", "QUIET")]          # 0      seed
    seq += [("DRIFT_UP", "QUIET")] * 3     # 1-3    ONSET published @3
    seq += [("DRIFT_UP", "QUIET")] * 7     # 4-10   held
    seq += [("TRENDING_UP", "QUIET")] * 3  # 11-13  ESCALATION published @13
    events = await drive(det, ladder, seq)
    assert [e.kind for e in events] == ["ONSET", "ESCALATION"]
    assert events[-1].held_minutes == pytest.approx(10.0)  # minute 3 -> minute 13


async def test_escalation_exempt_from_cooldown():
    det, ladder, _ = make_detector()
    seq = [("DRIFT_UP", "QUIET")]          # seed
    seq += [("TRENDING_UP", "QUIET")] * 3  # ESCALATION (publish)
    seq += [("DRIFT_UP", "QUIET")] * 3     # FADE (publish, distinct edge)
    seq += [("TRENDING_UP", "QUIET")] * 3  # ESCALATION again inside 600s
    events = await drive(det, ladder, seq)
    kinds = [e.kind for e in events]
    assert kinds == ["ESCALATION", "FADE", "ESCALATION"]


async def test_vol_escalation_edges_exempt_from_cooldown():
    det, ladder, _ = make_detector()

    async def vol_seq(labels, start):
        events = []
        for i, v in enumerate(labels):
            ladder.set("15m", row("BALANCED", "QUIET"))
            ladder.set("30m", row("BALANCED", v))
            ladder.set("1h", row("BALANCED", "QUIET"))
            events.extend(await det.evaluate_minute(T(start + i)))
        return events

    events = []
    events += await vol_seq(["QUIET"], 0)               # seed
    events += await vol_seq(["ELEVATED"] * 3, 1)        # QUIET->ELEVATED
    events += await vol_seq(["QUIET"] * 3, 4)           # ELEVATED->QUIET
    events += await vol_seq(["ELEVATED"] * 3, 7)        # repeat, exempt edge
    kinds = [(e.previous_label, e.new_label) for e in events]
    assert kinds == [
        ("QUIET", "ELEVATED"),
        ("ELEVATED", "QUIET"),
        ("QUIET", "ELEVATED"),
    ]


# 5. Conjunction grading — all 8 C1/C3/C4 combinations -----------------------


@pytest.mark.parametrize(
    "c1,c3,c4,expected",
    [
        (True, True, True, "ALIGNED"),
        (True, True, False, "WATCH"),
        (True, False, True, "WATCH"),
        (True, False, False, "MUTE"),
        (False, True, True, "MUTE"),
        (False, True, False, "MUTE"),
        (False, False, True, "MUTE"),
        (False, False, False, "MUTE"),
    ],
)
async def test_conjunction_grading_table(c1, c3, c4, expected):
    vol = "ELEVATED" if c1 else "QUIET"
    svi = SviStub("TRENDING_LONG" if c3 else "CHOPPY")
    snap = snapshot_with("LONG") if c4 else None
    det, ladder, _ = make_detector(svi=svi, snapshot=snap)
    seq = [("BALANCED", vol)] + [("DRIFT_UP", vol)] * 3
    events = await drive(det, ladder, seq)
    assert len(events) == 1
    conj = events[0].conjunction
    assert conj == {
        "C1_VOL": c1,
        "C3_FLOW": c3,
        "C4_BRIEF": c4,
        "grade": expected,
    }


async def test_c4_matches_alternative_bias():
    det, ladder, _ = make_detector(
        svi=SviStub("TRENDING_LONG"),
        snapshot=snapshot_with("SHORT", alt_bias="LONG"),
    )
    seq = [("BALANCED", "ELEVATED")] + [("DRIFT_UP", "ELEVATED")] * 3
    events = await drive(det, ladder, seq)
    assert events[0].conjunction["C4_BRIEF"] is True
    assert events[0].conjunction["grade"] == "ALIGNED"


async def test_svi_none_and_missing_flow_regime_fail_c3():
    # §1.4: None read, a dict WITHOUT the flow_regime key, and an unknown
    # label must all fail C3.
    for svi in (
        SviStub(None),
        SviDictStub({}),
        SviDictStub({"other_key": 1}),
        SviDictStub({"flow_regime": "UNKNOWN_LABEL"}),
    ):
        det, ladder, _ = make_detector(svi=svi, snapshot=snapshot_with("LONG"))
        seq = [("BALANCED", "ELEVATED")] + [("DRIFT_UP", "ELEVATED")] * 3
        events = await drive(det, ladder, seq)
        assert events[0].conjunction["C3_FLOW"] is False
        assert events[0].conjunction["grade"] == "WATCH"  # C1+C4 only


# 6. Fast BALANCED->TRENDING onsets ------------------------------------------


@pytest.mark.parametrize(
    "new_label,direction",
    [("TRENDING_UP", "LONG"), ("TRENDING_DOWN", "SHORT")],
)
async def test_balanced_to_trending_is_onset_with_conjunction(
    new_label, direction
):
    det, ladder, _ = make_detector()
    seq = [("BALANCED", "ELEVATED")] + [(new_label, "ELEVATED")] * 3
    events = await drive(det, ladder, seq)
    assert len(events) == 1
    evt = events[0]
    assert evt.kind == "ONSET"
    assert evt.direction == direction
    assert evt.conjunction is not None


# 7. Reversals ---------------------------------------------------------------


@pytest.mark.parametrize(
    "prev,new,direction",
    [
        ("DRIFT_UP", "DRIFT_DOWN", "SHORT"),
        ("TRENDING_UP", "TRENDING_DOWN", "SHORT"),
        ("DRIFT_DOWN", "DRIFT_UP", "LONG"),
        ("TRENDING_DOWN", "TRENDING_UP", "LONG"),
        ("TRENDING_DOWN", "DRIFT_UP", "LONG"),
        ("DRIFT_UP", "TRENDING_DOWN", "SHORT"),
    ],
)
async def test_reversals_use_new_label_direction(prev, new, direction):
    det, ladder, _ = make_detector()
    seq = [(prev, "QUIET")] + [(new, "QUIET")] * 3
    events = await drive(det, ladder, seq)
    assert len(events) == 1
    evt = events[0]
    assert evt.kind == "REVERSAL"
    assert evt.direction == direction
    assert evt.conjunction is not None


# 8. PRICE kind totality ------------------------------------------------------


def test_price_kind_total_over_all_20_ordered_pairs():
    kinds = {"ONSET", "REVERSAL", "ESCALATION", "FADE", "FLAP_RESOLVE"}
    pairs = list(permutations(PRICE_LABELS, 2))
    assert len(pairs) == 20
    for prev, new in pairs:
        k = price_kind(prev, new)
        assert k is not None and k in kinds, (prev, new, k)


def test_price_kind_specific_rows():
    assert price_kind("DRIFT_UP", "BALANCED") == "FLAP_RESOLVE"
    assert price_kind("DRIFT_DOWN", "BALANCED") == "FLAP_RESOLVE"
    assert price_kind("TRENDING_UP", "BALANCED") == "FADE"
    assert price_kind("TRENDING_DOWN", "BALANCED") == "FADE"
    assert price_kind("BALANCED", "DRIFT_UP") == "ONSET"
    assert price_kind("BALANCED", "TRENDING_DOWN") == "ONSET"
    assert price_kind("DRIFT_UP", "TRENDING_UP") == "ESCALATION"
    assert price_kind("TRENDING_UP", "DRIFT_UP") == "FADE"
    assert price_kind("DRIFT_UP", "DRIFT_DOWN") == "REVERSAL"
    assert price_kind("TRENDING_DOWN", "DRIFT_UP") == "REVERSAL"


# 9. Direction mapping feeds C3/C4 from the NEW label -------------------------


async def test_reversal_direction_drives_conjunction_checks():
    # TRENDING_DOWN -> DRIFT_UP: new direction LONG, so LONG-side flow and a
    # LONG brief bias must satisfy C3/C4.
    det, ladder, _ = make_detector(
        svi=SviStub("DRIFT_LONG"), snapshot=snapshot_with("LONG")
    )
    seq = [("TRENDING_DOWN", "EXPANDED")] + [("DRIFT_UP", "EXPANDED")] * 3
    events = await drive(det, ladder, seq)
    evt = events[0]
    assert evt.kind == "REVERSAL" and evt.direction == "LONG"
    assert evt.conjunction == {
        "C1_VOL": True,
        "C3_FLOW": True,
        "C4_BRIEF": True,
        "grade": "ALIGNED",
    }


@pytest.mark.parametrize("flow", ["TRENDING_SHORT", "DRIFT_SHORT"])
async def test_short_onset_aligned_with_short_flow_and_bias(flow):
    # Sheet A.3 family 9, SHORT side: *_DOWN -> SHORT must positively
    # satisfy C3 (both SHORT flow labels) and C4 (SHORT primary bias).
    det, ladder, _ = make_detector(
        svi=SviStub(flow), snapshot=snapshot_with("SHORT")
    )
    seq = [("BALANCED", "ELEVATED")] + [("DRIFT_DOWN", "ELEVATED")] * 3
    events = await drive(det, ladder, seq)
    assert len(events) == 1
    evt = events[0]
    assert evt.kind == "ONSET" and evt.direction == "SHORT"
    assert evt.conjunction == {
        "C1_VOL": True,
        "C3_FLOW": True,
        "C4_BRIEF": True,
        "grade": "ALIGNED",
    }


async def test_c4_matches_short_alternative_bias():
    det, ladder, _ = make_detector(
        svi=SviStub("TRENDING_SHORT"),
        snapshot=snapshot_with("LONG", alt_bias="SHORT"),
    )
    seq = [("BALANCED", "ELEVATED")] + [("DRIFT_DOWN", "ELEVATED")] * 3
    events = await drive(det, ladder, seq)
    assert events[0].conjunction["C4_BRIEF"] is True
    assert events[0].conjunction["grade"] == "ALIGNED"


async def test_short_reversal_aligned_end_to_end():
    det, ladder, _ = make_detector(
        svi=SviStub("TRENDING_SHORT"), snapshot=snapshot_with("SHORT")
    )
    seq = [("DRIFT_UP", "EXPANDED")] + [("DRIFT_DOWN", "EXPANDED")] * 3
    events = await drive(det, ladder, seq)
    assert len(events) == 1
    evt = events[0]
    assert evt.kind == "REVERSAL" and evt.direction == "SHORT"
    assert evt.conjunction["grade"] == "ALIGNED"


# 10. VOL axis events ---------------------------------------------------------


async def test_vol_shift_shape_including_direct_quiet_to_expanded():
    det, ladder, _ = make_detector()
    ladder.set_all(row("BALANCED", "QUIET"))
    await det.evaluate_minute(T(0))  # seed
    events = []
    for i in range(1, 4):
        ladder.set("30m", row("BALANCED", "EXPANDED"))
        events.extend(await det.evaluate_minute(T(i)))
    assert len(events) == 1
    evt = events[0]
    assert evt.axis == "VOL" and evt.window == "30m"
    assert (evt.previous_label, evt.new_label) == ("QUIET", "EXPANDED")
    assert evt.kind == "VOL_SHIFT"
    assert evt.vol_regime is None
    assert evt.direction is None
    assert evt.conjunction is None
    assert evt.magnitude == 31.0  # range_points, not returns_points


async def test_vol_axis_not_monitored_on_15m():
    det, ladder, _ = make_detector()
    ladder.set_all(row("BALANCED", "QUIET"))
    await det.evaluate_minute(T(0))
    events = []
    for i in range(1, 5):
        ladder.set("15m", row("BALANCED", "EXPANDED"))
        events.extend(await det.evaluate_minute(T(i)))
    assert events == []  # vol changes on 15m never produce events


# 11. confirmed_anchors — the live label's start (#109) ------------------------


def _anchor(det, axis: str, window: str) -> dict:
    for a in det.confirmed_anchors():
        if a["axis"] == axis and a["window"] == window:
            return a
    raise AssertionError(f"no anchor emitted for {axis} {window}")


async def test_anchors_are_empty_before_the_first_read():
    # "has not looked yet" must be distinguishable from "looked and cannot say".
    det, _, _ = make_detector()
    assert det.confirmed_anchors() == []


async def test_a_seeded_label_reports_no_start():
    det, ladder, _ = make_detector()
    ladder.set_all(row("BALANCED", "QUIET"))
    await det.evaluate_minute(T(0))
    anchors = det.confirmed_anchors()
    assert [(a["axis"], a["window"]) for a in anchors] == [
        ("PRICE", "15m"),
        ("PRICE", "30m"),
        ("PRICE", "1h"),
        ("VOL", "30m"),
        ("VOL", "1h"),
    ]
    for a in anchors:
        assert a["label_started"] is None, a
    # NOT the seed minute: substituting it would report every label as freshly
    # born on each boot, which is the opposite of what the hold is read for.
    assert all(a["label_started"] != T(0).isoformat() for a in anchors)


async def test_a_seeded_label_carries_the_seed_time_as_a_separate_lower_bound():
    # The seed minute is useless AS the start and sound as a BOUND: the label
    # has been in force at least since we started looking. It travels in its own
    # field so the two can never be confused for one another.
    det, ladder, _ = make_detector()
    ladder.set_all(row("BALANCED", "QUIET"))
    await det.evaluate_minute(T(0))
    for a in det.confirmed_anchors():
        assert a["label_started"] is None, a
        assert a["label_seeded_at"] == T(0).isoformat(), a


async def test_learning_the_real_start_clears_the_bound():
    # Once the start is known the bound is strictly worse information, and
    # leaving it populated invites a consumer to render the weaker number.
    det, ladder, _ = make_detector()
    await drive(det, ladder, [("BALANCED", "QUIET")] + [("DRIFT_UP", "QUIET")] * 3)
    a = _anchor(det, "PRICE", "15m")
    assert a["label_started"] == T(3).isoformat()
    assert a["label_seeded_at"] is None
    # The VOL axis on the same window never transitioned, so it is still seeded
    # — the clear is per (axis, window), not per evaluation.
    assert _anchor(det, "VOL", "30m")["label_seeded_at"] == T(0).isoformat()


async def test_the_start_is_the_confirming_minute_not_the_first_of_the_streak():
    det, ladder, _ = make_detector()
    seq = [("BALANCED", "QUIET")] + [("DRIFT_UP", "QUIET")] * 3
    events = await drive(det, ladder, seq)
    assert len(events) == 1
    a = _anchor(det, "PRICE", "15m")
    assert a["confirmed_label"] == "DRIFT_UP"
    assert a["label_started"] == T(3).isoformat()
    # The streak opened at T(1); the label was not in force until it confirmed.
    assert a["label_started"] != T(1).isoformat()


async def test_a_pending_streak_leaves_the_anchor_on_the_outgoing_label():
    # Why `confirmed_label` ships beside the stamp: for K-1 minutes the ladder
    # already reads DRIFT_UP while the stamp still dates BALANCED. A consumer
    # that renders the stamp against the ladder without checking would credit
    # the incoming regime with the outgoing one's whole lifetime.
    det, ladder, _ = make_detector()
    events = await drive(det, ladder, [("BALANCED", "QUIET")] + [("DRIFT_UP", "QUIET")] * 3)
    assert len(events) == 1  # confirmed at T(3)
    events = await drive(det, ladder, [("BALANCED", "QUIET")] * 2, start=4)
    assert events == []  # streak 1, 2 — still pending
    a = _anchor(det, "PRICE", "15m")
    assert a["confirmed_label"] == "DRIFT_UP"
    assert a["label_started"] == T(3).isoformat()


async def test_a_gap_reseed_drops_the_start_back_to_unknown():
    det, ladder, _ = make_detector()
    await drive(det, ladder, [("BALANCED", "QUIET")] + [("DRIFT_UP", "QUIET")] * 3)
    assert _anchor(det, "PRICE", "15m")["label_started"] == T(3).isoformat()
    # 2K NO-READ minutes, then a read: the recovery reseeds, and a seeded label
    # has no honest start even though one was known a minute ago.
    await drive(det, ladder, [(None, None)] * 6, start=4)
    await drive(det, ladder, [("DRIFT_UP", "QUIET")], start=10)
    a = _anchor(det, "PRICE", "15m")
    assert a["confirmed_label"] == "DRIFT_UP"
    assert a["label_started"] is None
    # The bound RE-ARMS at the recovery minute, not at boot: everything before
    # the gap is unwitnessed, so claiming the label held across it would be the
    # same fabrication the null start exists to prevent.
    assert a["label_seeded_at"] == T(10).isoformat()
    assert a["label_seeded_at"] != T(0).isoformat()


async def test_a_fully_suppressed_flap_moves_the_start_though_no_row_is_written():
    """THE reason this method exists (D93 residual, #109).

    A->B->A with both return edges muted by the cooldown: the ladder ends on A,
    the newest PUBLISHED row is also an arrival into A, so a consumer
    differencing that row's timestamp passes its own gate and reports one
    unbroken regime across the flap. `_label_started` is assigned above the
    cooldown gate, so it holds the LAST entry into A and reports the truth.
    """
    det, ladder, bus = make_detector()  # K=3, cooldown 600s
    seq = [("BALANCED", "QUIET")]  # m0 seed  -> A
    seq += [("DRIFT_UP", "QUIET")] * 3  # m1-3   -> B confirmed  (published)
    seq += [("BALANCED", "QUIET")] * 3  # m4-6   -> A confirmed  (published)
    seq += [("DRIFT_UP", "QUIET")] * 3  # m7-9   -> B confirmed  (SUPPRESSED)
    seq += [("BALANCED", "QUIET")] * 3  # m10-12 -> A confirmed  (SUPPRESSED)
    events = await drive(det, ladder, seq)

    # Both flap edges repeat an edge published 6 minutes earlier, inside the
    # 600s cooldown — so the record stops at m6 while the label kept moving.
    assert len(events) == 2 and len(bus.published) == 2
    newest_row = events[-1]
    assert newest_row.new_label == "BALANCED" and newest_row.timestamp == T(6)

    a = _anchor(det, "PRICE", "15m")
    assert a["confirmed_label"] == "BALANCED"
    assert a["label_started"] == T(12).isoformat()
    # The whole point: it is NOT the newest published row's timestamp, which is
    # what a history-derived hold would use — that reads 6 minutes too long.
    assert a["label_started"] != newest_row.timestamp.isoformat()


async def test_an_unread_window_is_omitted_rather_than_nulled():
    det, ladder, _ = make_detector()
    ladder.set("15m", row("BALANCED", "QUIET"))
    ladder.set("30m", row(None, None))  # dark window
    ladder.set("1h", row("BALANCED", "QUIET"))
    await det.evaluate_minute(T(0))
    pairs = [(a["axis"], a["window"]) for a in det.confirmed_anchors()]
    assert ("PRICE", "30m") not in pairs and ("VOL", "30m") not in pairs
    assert ("PRICE", "15m") in pairs and ("VOL", "1h") in pairs

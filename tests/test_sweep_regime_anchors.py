"""Guards for the regime-anchor sweep — the control that ruled D118 and D140.

Both rulings turned on numbers this module produced: the emission-path feed per
day, whether BALANCED% is monotone across windows, and the median confirmed
hold. Until now that arithmetic lived in a scratchpad and nothing pinned it, so
a wrong count would have looked exactly like a finding.

Every expected value below is worked out by hand from the fixture and stated in
the docstring that derives it. None is read back from the implementation.
"""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from scripts import sweep_regime_anchors as sw

BASE = int(datetime(2026, 1, 5, 12, 0, tzinfo=timezone.utc).timestamp())

# One product's 15m rungs, chosen so the hand arithmetic is obvious:
# |disp| < 10 is BALANCED, < 20 is DRIFT, else TRENDING; range < 15 is QUIET.
DRIFT, TREND = 10.0, 20.0
ELEVATED, EXPANDED = 15.0, 40.0


def _ladder(elevated: float = ELEVATED, expanded: float = EXPANDED) -> dict:
    """Same thresholds on every window, so only the 15m fixture is in play."""
    return {
        "price": dict.fromkeys(sw.W, (DRIFT, TREND)),
        "vol": dict.fromkeys(sw.W, (elevated, expanded)),
    }


def _data(closes: list[float], skip: set[int] | None = None) -> sw.RootData:
    """Minute bars at one price per minute; ``skip`` omits those minute indexes."""
    skip = skip or set()
    rows = [
        (BASE + i * 60, c, c, c)
        for i, c in enumerate(closes)
        if i not in skip
    ]
    return sw.RootData(rows)


def _price_15m(closes: list[float], ladder: dict, skip: set[int] | None = None) -> dict:
    return sw.replay(_data(closes, skip), ladder)


# ── the K=3 confirm streak ─────────────────────────────────────────────────


def test_a_three_minute_streak_confirms_and_publishes_one_onset():
    """20 flat minutes at 100, then 130 from minute 20.

    disp_15m[m] = close[m] - close[m-15]. Minutes 15-19 read 0 -> BALANCED and
    seed the state. Minute 20 is the first 130-vs-100 read, +30, which is >= the
    trend rung, so TRENDING_UP starts a streak; minutes 21 and 22 repeat it and
    the third one confirms. BALANCED -> TRENDING_UP is an ONSET, nothing has
    published this edge before, so it publishes.

    The 15m span ending at minute 22 covers minutes 7-22, spanning 100 to 130,
    so its range is 30 -- above the elevated rung, so the ONSET clears C1.
    """
    closes = [100.0] * 20 + [130.0] * 15
    result = _price_15m(closes, _ladder())

    assert result["pairs"]["PRICE 15m"]["confirmed"] == 1
    assert result["pairs"]["PRICE 15m"]["published"] == 1
    assert result["kinds"] == {"ONSET": 1}
    assert result["onset_reversal"] == 1
    assert result["onset_reversal_c1"] == 1


def test_a_two_minute_flip_never_confirms():
    """Same jump, but it lasts two minutes and reverts.

    Minutes 20 and 21 read +30 and build a streak of two. Minute 22 compares
    close[22]=100 against close[7]=100, reads 0, and matches the confirmed
    BALANCED -- which clears the pending streak. K=3 is never reached.
    """
    closes = [100.0] * 20 + [130.0] * 2 + [100.0] * 13
    result = _price_15m(closes, _ladder())

    assert result["pairs"]["PRICE 15m"]["confirmed"] == 0
    assert result["kinds"] == {}
    assert result["onset_reversal"] == 0


# ── the 600 s cooldown ─────────────────────────────────────────────────────


def _flap_closes() -> list[float]:
    """Confirms ONSET at minute 22, FADE at 25, then ONSET again at 28.

    Minutes 20-22 read +30 (TRENDING_UP confirms at 22). Minutes 23-25 read 0
    against the flat minutes 8-10, so BALANCED confirms at 25. Minutes 26-28
    read +30 against the flat minutes 11-13, so TRENDING_UP confirms again at
    28 -- six minutes, 360 s, after the first one.
    """
    return (
        [100.0] * 20
        + [130.0] * 3        # 20, 21, 22
        + [100.0] * 3        # 23, 24, 25
        + [130.0] * 3        # 26, 27, 28
        + [130.0] * 6        # 29-34, unchanged reads
    )


def test_a_repeated_edge_inside_the_cooldown_confirms_but_does_not_publish():
    """Three confirms, two publications.

    The second BALANCED -> TRENDING_UP lands 360 s after the first, inside the
    600 s cooldown keyed on (axis, window, prev, new), so it is confirmed and
    counted but never published -- and therefore never reaches the emission
    path either.
    """
    result = _price_15m(_flap_closes(), _ladder())
    pair = result["pairs"]["PRICE 15m"]

    assert pair["confirmed"] == 3
    assert pair["published"] == 2
    assert result["kinds"] == {"ONSET": 2, "FADE": 1}
    assert result["onset_reversal"] == 1, "only the published ONSET reaches the orchestrator"


def test_escalation_publishes_inside_the_cooldown():
    """DRIFT_UP -> TRENDING_UP twice, 360 s apart, and both must publish.

    Minutes 0-15 sit flat at 100, so from minute 16 the 15m read is just
    close[m] - 100 and each label can be dialled directly. 115 reads +15
    (DRIFT_UP) and 130 reads +30 (TRENDING_UP), three minutes each:

        16-18  DRIFT_UP     confirms at 18   ONSET
        19-21  TRENDING_UP  confirms at 21   ESCALATION
        22-24  DRIFT_UP     confirms at 24   FADE
        25-27  TRENDING_UP  confirms at 27   ESCALATION, 360 s after the first

    A same-direction step up in intensity is exempt from the cooldown, so the
    second one publishes even though its edge repeats inside 600 s. Every other
    edge here is distinct, so all four publications are expected.
    """
    closes = [100.0] * 16 + [115.0] * 3 + [130.0] * 3 + [115.0] * 3 + [130.0] * 8
    result = _price_15m(closes, _ladder())
    pair = result["pairs"]["PRICE 15m"]

    assert pair["confirmed"] == 4
    assert pair["published"] == 4, "the repeated ESCALATION must survive the cooldown"
    assert result["kinds"] == {"ONSET": 1, "ESCALATION": 2, "FADE": 1}


def test_the_median_hold_measures_time_between_confirms():
    """Confirms at minutes 22, 25 and 28 -- two completed holds of 3 minutes.

    The first confirm has no predecessor to measure from, so it contributes no
    hold. 3 is the answer because 25-22 and 28-25 are each three minutes, not
    because K happens to be 3.
    """
    result = _price_15m(_flap_closes(), _ladder())

    assert result["pairs"]["PRICE 15m"]["median_hold_min"] == 3
    assert sw.CONFIRM_MINUTES != 999, "K is not what this asserts"


# ── the C1 gate on the emission path ───────────────────────────────────────


def test_c1_withholds_a_directional_transition_when_the_window_is_quiet():
    """Same ONSET, but the elevated rung is lifted above the span's range.

    The 15m span ending at the confirm covers 100 to 130, a range of 30. With
    the elevated rung at 50 that reads QUIET, so the ONSET is published but does
    NOT clear C1 and never reaches the emission path.
    """
    closes = [100.0] * 20 + [130.0] * 15
    result = _price_15m(closes, _ladder(elevated=50.0, expanded=90.0))

    assert result["pairs"]["PRICE 15m"]["published"] == 1
    assert result["onset_reversal"] == 1
    assert result["onset_reversal_c1"] == 0


# ── NO-READ and reseed ─────────────────────────────────────────────────────


def test_a_read_gap_reseeds_instead_of_confirming():
    """Bars 20-30 are missing, so minutes 20-45 have no 15m read.

    A minute needs a bar at m AND at m-15. Dropping bars 20-30 blanks minutes
    20-30 directly and minutes 35-45 through their anchor, which is far more
    than the 2K = 6 consecutive NO-READs that trigger a reseed. The first read
    after the gap adopts its label outright, so the +30 that follows is never
    confirmed as a transition.
    """
    closes = [100.0] * 20 + [130.0] * 40
    result = _price_15m(closes, _ladder(), skip=set(range(20, 31)))

    assert result["reseeds"]["15m"] >= 1
    assert result["pairs"]["PRICE 15m"]["confirmed"] == 0, (
        "a reseed replaces the label without a streak, so nothing is a transition"
    )
    assert result["no_read_pct"]["15m"] > 0


# ── transition kinds ───────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("prev", "new", "expected"),
    [
        ("BALANCED", "TRENDING_UP", "ONSET"),
        ("BALANCED", "DRIFT_DOWN", "ONSET"),
        ("TRENDING_UP", "BALANCED", "FADE"),
        ("DRIFT_UP", "BALANCED", "FLAP_RESOLVE"),
        ("DRIFT_UP", "TRENDING_UP", "ESCALATION"),
        ("TRENDING_UP", "DRIFT_UP", "FADE"),
        ("TRENDING_UP", "TRENDING_DOWN", "REVERSAL"),
        ("DRIFT_UP", "TRENDING_DOWN", "REVERSAL"),
    ],
)
def test_price_kind(prev, new, expected):
    """ESCALATION is the one exempt from the cooldown, so its boundary matters.

    A same-direction step up in intensity is an ESCALATION; the same step down
    is a FADE; any change of direction is a REVERSAL and outranks both.
    """
    assert sw.price_kind(prev, new) == expected


# ── ladder derivation ──────────────────────────────────────────────────────


@pytest.mark.parametrize(
    ("value", "root", "expected"),
    [
        (12.4, "GC", 12.0),     # at or above 10 -> whole points
        (12.6, "GC", 13.0),
        (9.1, "GC", 9.0),       # below 10 -> halves (18.2 -> 18 -> 9.0)
        (9.4, "GC", 9.5),       # 18.8 -> 19 -> 9.5
        (9.9, "GC", 10.0),      # the branch boundary does not jump
        (12.4, "ES", 12.0),     # ES shares GC's granularity
        (7.3, "NQ", 5.0),       # NQ -> fives (1.46 -> 1 -> 5)
        (72.4, "NQ", 70.0),     # 14.48 -> 14 -> 70
        (73.0, "NQ", 75.0),     # 14.6 -> 15 -> 75
    ],
)
def test_snap_rounds_to_each_products_granularity(value, root, expected):
    assert sw.snap(value, root) == expected


def test_the_anchor_schedule_runs_from_the_short_end_to_the_long_end():
    """The taper is linear in log2(seconds) and pinned at both ends.

    5m and 24h are the endpoints, so they must return the arguments exactly;
    1h sits at log2(3600) between log2(300) and log2(86400), which is
    (11.8138 - 8.2288) / (16.3985 - 8.2288) = 0.4388 of the way across --
    so a p85 -> p63 schedule reads p75.35 there.
    """
    schedule = sw.taper(85.0, 63.0)

    assert schedule["5m"] == pytest.approx(85.0)
    assert schedule["24h"] == pytest.approx(63.0)
    assert schedule["1h"] == pytest.approx(75.35, abs=0.01)
    values = [schedule[w] for w in sw.W]
    assert values == sorted(values, reverse=True), "must fall monotonically"


def test_anchors_for_moves_only_the_short_end():
    """D140's whole question was one number; the trend schedule must not move."""
    at_85, at_70 = sw.anchors_for(85.0), sw.anchors_for(70.0)

    assert at_85["5m"][0] == pytest.approx(85.0)
    assert at_70["5m"][0] == pytest.approx(70.0)
    for w in sw.W:
        assert at_85[w][1] == pytest.approx(at_70[w][1]), f"trend anchor moved at {w}"
    assert at_85["24h"][0] == pytest.approx(at_70["24h"][0]), "long end must be pinned"


# ── ladder shape ───────────────────────────────────────────────────────────


def _good_ladder() -> dict:
    """Nine rungs satisfying every invariant, with room to break one at a time."""
    drift = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0]
    trend = [11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.0, 18.0, 19.0]
    elevated = [21.0, 22.0, 23.0, 24.0, 25.0, 26.0, 27.0, 28.0, 29.0]
    expanded = [31.0, 32.0, 33.0, 34.0, 35.0, 36.0, 37.0, 38.0, 39.0]
    return {
        "price": {w: (drift[i], trend[i]) for i, w in enumerate(sw.W)},
        "vol": {w: (elevated[i], expanded[i]) for i, w in enumerate(sw.W)},
    }


def test_a_well_formed_ladder_has_no_violations():
    assert sw.shape_violations(_good_ladder()) == []


def test_a_non_monotone_rung_is_caught():
    """The 30m anomaly #129 existed to remove: a rung above its right neighbour."""
    ladder = _good_ladder()
    ladder["price"]["30m"] = (99.0, ladder["price"]["30m"][1])

    violations = sw.shape_violations(ladder)
    assert any("price.drift not strictly increasing" in v for v in violations)


def test_a_flat_rung_is_caught():
    """Equal neighbours are not strictly increasing either.

    A merely-descending check (`b < a`) passes a ladder whose two shortest
    windows carry the same threshold, and two windows reading one threshold
    cannot report different regimes — the shorter rung is dead weight.
    """
    ladder = _good_ladder()
    first, second = sw.W[0], sw.W[1]
    ladder["price"][second] = (ladder["price"][first][0], ladder["price"][second][1])

    violations = sw.shape_violations(ladder)
    assert any("price.drift not strictly increasing" in v for v in violations)


def test_drift_above_trend_is_caught():
    ladder = _good_ladder()
    ladder["price"]["1h"] = (50.0, 15.0)

    assert any("drift >= trend" in v for v in sw.shape_violations(ladder))


def test_a_vol_rung_at_or_below_its_price_rung_is_caught():
    """elevated must sit above drift, or a QUIET read can outrank a BALANCED one."""
    ladder = _good_ladder()
    ladder["vol"]["4h"] = (1.0, ladder["vol"]["4h"][1])

    assert any("elevated <= drift" in v for v in sw.shape_violations(ladder))

"""Phase 2 — mechanical ``cumulative_delta`` classifier.

The per-timeframe axis-R verdict already exists in production
(``PromptBuilder._format_reward_check``); what is NEW here is the collapse to a
single STATE and the ``bias`` rule. So the tests split accordingly:

* the per-TF layer is resolved through the production renderer — a test asserts
  the classifier and ``_format_reward_check`` agree on the same timeframes dict,
  and a second one drives the REAL per-product floors through
  ``products.templates.configure_reward_floors`` so the floors are pinned as NOT
  a hardcoded constant inside the classifier;
* the collapse rule and the DIVERGENT/tie/BALANCED rulings get direct tests,
  because they have no production counterpart to resolve against;
* every non-DEFER state is asserted to carry a ``bias``.
"""

from __future__ import annotations

import copy
from datetime import datetime, timezone
from pathlib import Path

import pytest

from booksmart.ai.mech_dimensions import _majority_delta_bias, classify_cumulative_delta
from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.ai.specialists.contract import DEFER_STATE, STATE_ENUMS
from booksmart.ai.specialists.fusion import _bias_sign
from booksmart.indicators.delta import reward
from booksmart.products.templates import configure_reward_floors, load_template

NOW = datetime(2026, 8, 4, 12, 0, 0, tzinfo=timezone.utc)
REPO = Path(__file__).resolve().parents[2]


@pytest.fixture(autouse=True)
def _restore_floors():
    """The floor dicts are module-level and rewritten in place per product."""
    delta_before = dict(reward.REWARD_DELTA_FLOOR)
    returns_before = dict(reward.REWARD_RETURNS_FLOOR_POINTS)
    yield
    reward.REWARD_DELTA_FLOOR.clear()
    reward.REWARD_DELTA_FLOOR.update(delta_before)
    reward.REWARD_RETURNS_FLOOR_POINTS.clear()
    reward.REWARD_RETURNS_FLOOR_POINTS.update(returns_before)


def _tf(delta=None, returns_points=None, fill=0.9, **extra):
    row = {"window_fill_pct": fill, "returns_points": returns_points, **extra}
    if delta is not None:
        row["delta"] = delta
    return row


def _ctx(timeframes) -> dict:
    return {"instrument": "GCZ6", "delta": {"timeframes": timeframes,
                                            "last_price": 3400.0}}


def _floor(name="5m"):
    return reward.REWARD_DELTA_FLOOR[name]


def _returns_floor(name="5m"):
    return reward.REWARD_RETURNS_FLOOR_POINTS[name]


# ── every STATE in the enum ──────────────────────────────────────────────────


def test_trending_when_qualifying_timeframes_are_rewarded():
    ctx = _ctx({
        "5m": _tf(_floor("5m") + 100, _returns_floor("5m") + 1),
        "1h": _tf(_floor("1h") + 100, _returns_floor("1h") + 1),
    })
    f = classify_cumulative_delta(ctx, None, NOW)
    assert f.state == "TRENDING"
    assert f.degraded is False
    assert f.bias == "LONG"


def test_unrewarded_when_aggression_has_not_been_paid():
    ctx = _ctx({"5m": _tf(-(_floor("5m") + 100), -(_returns_floor("5m") - 1))})
    f = classify_cumulative_delta(ctx, None, NOW)
    assert f.state == "UNREWARDED"
    assert f.bias == "SHORT"


def test_divergent_when_price_moved_against_the_heavy_side():
    ctx = _ctx({"5m": _tf(_floor("5m") + 100, -(_returns_floor("5m") + 1))})
    f = classify_cumulative_delta(ctx, None, NOW)
    assert f.state == "DIVERGENT"
    assert f.degraded is False


def test_balanced_when_flow_is_genuinely_below_the_delta_floor():
    """Below-floor delta on a COMPLETE read is balance, not missing data."""
    ctx = _ctx({"5m": _tf(_floor("5m") - 1, 1.0)})
    f = classify_cumulative_delta(ctx, None, NOW)
    assert f.state == "BALANCED"
    assert f.degraded is False
    assert f.bias == "NEUTRAL"


@pytest.mark.parametrize("state", sorted(STATE_ENUMS["cumulative_delta"]))
def test_every_enum_member_is_reachable(state):
    """No STATE in the enum may be dead code."""
    cases = {
        "TRENDING": {"5m": _tf(_floor() + 100, _returns_floor() + 1)},
        "UNREWARDED": {"5m": _tf(_floor() + 100, _returns_floor() - 1)},
        "DIVERGENT": {"5m": _tf(_floor() + 100, -(_returns_floor() + 1))},
        "BALANCED": {"5m": _tf(_floor() - 1, 1.0)},
    }
    f = classify_cumulative_delta(_ctx(cases[state]), None, NOW)
    assert f.state == state
    assert f.state in STATE_ENUMS["cumulative_delta"]
    assert f.degraded is False


# ── the bias invariant ───────────────────────────────────────────────────────


@pytest.mark.parametrize("state", sorted(STATE_ENUMS["cumulative_delta"]))
def test_bias_is_populated_for_every_non_defer_state(state):
    cases = {
        "TRENDING": {"5m": _tf(_floor() + 100, _returns_floor() + 1)},
        "UNREWARDED": {"5m": _tf(_floor() + 100, _returns_floor() - 1)},
        "DIVERGENT": {"5m": _tf(_floor() + 100, -(_returns_floor() + 1))},
        "BALANCED": {"5m": _tf(_floor() - 1, 1.0)},
    }
    f = classify_cumulative_delta(_ctx(cases[state]), None, NOW)
    assert f.bias is not None, f"{state} left bias unset — it would cast no vote"
    assert f.bias in {"LONG", "SHORT", "NEUTRAL"}


def test_directional_states_vote_through_the_production_fusion_reader():
    long_ctx = _ctx({"5m": _tf(_floor() + 100, _returns_floor() + 1)})
    short_ctx = _ctx({"5m": _tf(-(_floor() + 100), -(_returns_floor() + 1))})
    assert _bias_sign(classify_cumulative_delta(long_ctx, None, NOW)) == 1
    assert _bias_sign(classify_cumulative_delta(short_ctx, None, NOW)) == -1


def test_divergent_bias_is_neutral_by_ruling_not_the_delta_sign():
    """DIVERGENT declines a direction; the spec allows "eases toward NEUTRAL".

    The delta sign here is POSITIVE — a classifier that simply followed it would
    return LONG on a window where price fell against heavy buying.
    """
    ctx = _ctx({"5m": _tf(_floor() + 100, -(_returns_floor() + 1))})
    f = classify_cumulative_delta(ctx, None, NOW)
    assert f.state == "DIVERGENT"
    assert f.bias == "NEUTRAL"
    assert _bias_sign(f) == 0


# ── the collapse rule (new design — no production counterpart) ───────────────


def test_divergent_dominates_a_rewarded_majority():
    """One DIVERGENT timeframe outranks two REWARDED ones."""
    ctx = _ctx({
        "5m": _tf(_floor("5m") + 100, -(_returns_floor("5m") + 1)),
        "15m": _tf(_floor("15m") + 100, _returns_floor("15m") + 1),
        "1h": _tf(_floor("1h") + 100, _returns_floor("1h") + 1),
    })
    assert classify_cumulative_delta(ctx, None, NOW).state == "DIVERGENT"


def test_majority_rewarded_selects_trending():
    ctx = _ctx({
        "5m": _tf(_floor("5m") + 100, _returns_floor("5m") + 1),
        "15m": _tf(_floor("15m") + 100, _returns_floor("15m") + 1),
        "1h": _tf(_floor("1h") + 100, _returns_floor("1h") - 1),
    })
    assert classify_cumulative_delta(ctx, None, NOW).state == "TRENDING"


def test_a_tie_resolves_to_the_weaker_claim():
    """1 REWARDED vs 1 UNREWARDED must not be promoted to TRENDING."""
    ctx = _ctx({
        "5m": _tf(_floor("5m") + 100, _returns_floor("5m") + 1),
        "1h": _tf(_floor("1h") + 100, _returns_floor("1h") - 1),
    })
    assert classify_cumulative_delta(ctx, None, NOW).state == "UNREWARDED"


def test_bias_is_the_majority_of_the_driving_timeframes_only():
    """A dissenting non-driving timeframe must not steer the bias.

    The two REWARDED (driving) windows are SHORT; the UNREWARDED one is LONG. A
    classifier that polled every qualifying timeframe would tie and return
    NEUTRAL.
    """
    ctx = _ctx({
        "5m": _tf(-(_floor("5m") + 100), -(_returns_floor("5m") + 1)),
        "15m": _tf(-(_floor("15m") + 100), -(_returns_floor("15m") + 1)),
        "1h": _tf(_floor("1h") + 100, _returns_floor("1h") - 1),
    })
    f = classify_cumulative_delta(ctx, None, NOW)
    assert f.state == "TRENDING"
    assert f.bias == "SHORT"


def test_opposed_driving_timeframes_tie_to_neutral_never_a_coin_flip():
    ctx = _ctx({
        "5m": _tf(_floor("5m") + 100, _returns_floor("5m") + 1),
        "1h": _tf(-(_floor("1h") + 100), -(_returns_floor("1h") + 1)),
    })
    f = classify_cumulative_delta(ctx, None, NOW)
    assert f.state == "TRENDING"
    assert f.bias == "NEUTRAL"


def test_a_driving_tie_logs_panel_delta_tie_and_stays_neutral(caplog):
    caplog.set_level("INFO", logger="booksmart.ai.mech_dimensions")
    ctx = _ctx({
        "5m": _tf(_floor("5m") + 100, _returns_floor("5m") + 1),
        "1h": _tf(-(_floor("1h") + 100), -(_returns_floor("1h") + 1)),
    })

    f = classify_cumulative_delta(ctx, None, NOW)

    ties = [r for r in caplog.records if "panel.delta_tie" in r.getMessage()]
    assert f.bias == "NEUTRAL"
    assert len(ties) == 1, (
        f"a one-to-one driving tie should log panel.delta_tie once; got {len(ties)}"
    )


def test_no_driving_timeframe_logs_no_delta_tie(caplog):
    caplog.set_level("INFO", logger="booksmart.ai.mech_dimensions")

    bias = _majority_delta_bias({}, [])

    ties = [r for r in caplog.records if "panel.delta_tie" in r.getMessage()]
    assert bias == "NEUTRAL"
    assert ties == [], (
        "no driving timeframe is an absence, not a tie, and it logged panel.delta_tie"
    )


def test_a_non_driving_timeframe_cannot_break_a_driving_tie():
    """The sharper form of "driving set only".

    Two REWARDED windows oppose each other, so the driving poll ties to NEUTRAL.
    A third, UNREWARDED, window leans LONG — a classifier that polled every
    qualifying timeframe would let it cast the deciding vote and report LONG on
    a flow read that has no agreed direction.
    """
    ctx = _ctx({
        "5m": _tf(_floor("5m") + 100, _returns_floor("5m") + 1),
        "15m": _tf(-(_floor("15m") + 100), -(_returns_floor("15m") + 1)),
        "1h": _tf(_floor("1h") + 100, _returns_floor("1h") - 1),
    })
    f = classify_cumulative_delta(ctx, None, NOW)
    assert f.state == "TRENDING"
    assert f.bias == "NEUTRAL"


# ── BALANCED must not swallow "no data" ──────────────────────────────────────


def test_missing_returns_defers_and_never_reads_as_balance():
    """``cumulative_delta.md:92-94`` — n/a returns is NOT flat-zero."""
    f = classify_cumulative_delta(_ctx({"5m": _tf(10, None)}), None, NOW)
    assert f.degraded is True
    assert f.failure_class == "reward_check_unavailable"
    assert f.state == DEFER_STATE["cumulative_delta"]
    assert _bias_sign(f) == 0


def test_partial_window_fill_defers():
    f = classify_cumulative_delta(_ctx({"5m": _tf(10, 1.0, fill=0.4)}), None, NOW)
    assert f.degraded is True
    assert f.failure_class == "reward_check_unavailable"


def test_missing_delta_field_defers():
    """A returns-only row (12h/24h shape) carries no delta at all."""
    f = classify_cumulative_delta(
        _ctx({"5m": {"returns_points": 1.0, "window_fill_pct": 0.9}}), None, NOW
    )
    assert f.degraded is True


def test_returns_only_windows_alone_defer_rather_than_balance():
    """12h/24h have no entry in either floor dict, so they yield nothing."""
    ctx = _ctx({
        "12h": {"returns_points": 40.0, "window_seconds": 43200},
        "24h": {"returns_points": 90.0, "window_seconds": 86400},
    })
    f = classify_cumulative_delta(ctx, None, NOW)
    assert f.degraded is True
    assert f.failure_class == "reward_check_unavailable"


def test_one_complete_below_floor_window_is_enough_for_balanced():
    """Balance survives beside windows that were skipped for missing data."""
    ctx = _ctx({
        "5m": _tf(_floor("5m") - 1, 1.0),
        "1h": _tf(10, None),
    })
    f = classify_cumulative_delta(ctx, None, NOW)
    assert f.state == "BALANCED"
    assert f.degraded is False


# ── a below-floor row sets no state (D610) ───────────────────────────────────


@pytest.mark.parametrize(
    ("sign", "scale"),
    [(1, 1.5), (-1, 1.5), (1, 0.5)],
    ids=["rewarded", "divergent", "unrewarded"],
)
def test_below_floor_rows_alone_read_balanced_whatever_their_verdict(sign, scale):
    ctx = _ctx({
        name: _tf(_floor(name) * 0.5, sign * _returns_floor(name) * scale)
        for name in ("5m", "1h")
    })
    f = classify_cumulative_delta(ctx, None, NOW)
    got = (f.state, f.bias, f.degraded)
    assert got == ("BALANCED", "NEUTRAL", False), f"below-floor rows set {got}"


@pytest.mark.parametrize("sign", [1, -1], ids=["unrewarded", "divergent"])
def test_below_floor_rows_cannot_outvote_an_above_floor_verdict(sign):
    ctx = _ctx({
        "5m": _tf(_floor("5m") + 100, _returns_floor("5m") + 1),
        "10m": _tf(_floor("10m") * 0.5, sign * (_returns_floor("10m") - 1)),
        "15m": _tf(_floor("15m") * 0.5, sign * (_returns_floor("15m") - 1)),
    })
    f = classify_cumulative_delta(ctx, None, NOW)
    got = (f.state, f.bias)
    assert got == ("TRENDING", "LONG"), f"two below-floor rows outvoted 5m: {got}"


# ── the per-TF layer resolves through the production renderer ────────────────


@pytest.mark.parametrize(
    ("delta", "returns", "expected_token"),
    [
        (500, 8.0, "REWARDED"),
        (500, 2.0, "UNREWARDED"),
        (500, -8.0, "DIVERGENT"),
        (500, 0.0, "UNREWARDED"),
    ],
)
def test_classifier_agrees_with_the_production_reward_check(delta, returns, expected_token):
    """The classifier must not re-derive the per-TF verdict differently.

    ``_format_reward_check`` is run on the SAME timeframes dict; the token it
    emits is the oracle, so a divergent re-implementation inside the classifier
    fails here.
    """
    timeframes = {"5m": _tf(delta, returns)}
    line = PromptBuilder._format_reward_check(timeframes)
    assert expected_token in line

    f = classify_cumulative_delta(_ctx(timeframes), None, NOW)
    collapsed = {"REWARDED": "TRENDING", "UNREWARDED": "UNREWARDED",
                 "DIVERGENT": "DIVERGENT"}[expected_token]
    assert f.state == collapsed


def test_floors_come_from_the_product_template_not_a_hardcoded_constant():
    """Pin: the SAME delta must classify differently on GC and on NQ.

    Driven through the production ``configure_reward_floors``, so the floors are
    demonstrably NOT the value under test — a classifier holding its own copy of
    GC's 5m=200 would return TRENDING for both products.

    The delta under test must sit BETWEEN the two products' 5m floors, so it
    tracks the templates and is re-centred whenever either moves. D262 re-seeded
    NQ from 600 to its measured p95 of 324; 400 then cleared both floors and the
    contrast this test exists to prove disappeared, so it is 260 now (GC 200 by
    60, NQ 324 by 64). A future floor move re-centres it again rather than
    loosening an assertion.
    """
    timeframes = {"5m": _tf(260, 8.0)}

    configure_reward_floors(load_template(REPO / "config/templates/gc-default.yaml"))
    assert reward.REWARD_DELTA_FLOOR["5m"] == 200
    gc = classify_cumulative_delta(_ctx(copy.deepcopy(timeframes)), None, NOW)

    configure_reward_floors(load_template(REPO / "config/templates/nq-draft.yaml"))
    assert reward.REWARD_DELTA_FLOOR["5m"] == 324
    nq = classify_cumulative_delta(_ctx(copy.deepcopy(timeframes)), None, NOW)

    assert gc.state == "TRENDING"   # 260 clears GC's 200 floor, +8.0 pts pays
    assert gc.degraded is False
    assert nq.state == "BALANCED"   # 260 is below NQ's 324 floor
    # DEFER_STATE["cumulative_delta"] is ALSO "BALANCED", so the state alone
    # cannot distinguish a computed balance from a defer. Assert the flag too,
    # or a floor read from the wrong table passes this test silently.
    assert nq.degraded is False
    assert gc.state != nq.state


def test_returns_floor_is_also_product_scoped():
    """NQ's 5m returns floor is 30.0; the same +8.0 move does not pay there."""
    configure_reward_floors(load_template(REPO / "config/templates/nq-draft.yaml"))
    f = classify_cumulative_delta(_ctx({"5m": _tf(700, 8.0)}), None, NOW)
    assert f.state == "UNREWARDED"


# ── absent input / purity ────────────────────────────────────────────────────


def test_absent_delta_key_returns_none():
    assert classify_cumulative_delta({"instrument": "GCZ6"}, None, NOW) is None
    assert classify_cumulative_delta({"delta": None}, None, NOW) is None
    assert classify_cumulative_delta({"delta": {}}, None, NOW) is None
    assert classify_cumulative_delta({"delta": {"timeframes": {}}}, None, NOW) is None
    assert classify_cumulative_delta(None, None, NOW) is None


def test_no_primary_level_is_ever_published():
    """The spec forbids this dimension from naming levels."""
    ctx = _ctx({"5m": _tf(_floor() + 100, _returns_floor() + 1)})
    f = classify_cumulative_delta(ctx, None, NOW)
    assert f.primary_level is None
    assert f.primary_level_role is None
    assert f.one_line


def test_classifier_does_not_mutate_the_context():
    ctx = _ctx({"5m": _tf(_floor() + 100, _returns_floor() + 1)})
    before = copy.deepcopy(ctx)
    classify_cumulative_delta(ctx, None, NOW)
    assert ctx == before


def test_non_dict_timeframe_rows_are_survivable():
    ctx = _ctx({"5m": _tf(_floor() + 100, _returns_floor() + 1), "junk": "nope"})
    assert classify_cumulative_delta(ctx, None, NOW).state == "TRENDING"

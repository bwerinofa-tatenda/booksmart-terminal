"""#129 / D118 — SHAPE invariants every regime ladder must satisfy.

The classifier tests next door pin the split CONVENTION and deliberately read
the rungs from the production dicts, so they pass under any ladder. This file
pins the part a re-seed can silently break: the ladder's shape.

What is pinned, and why each one is load-bearing:

* **Strictly increasing across windows, on all four rungs.** The rungs are
  percentiles of nested-window displacement / range CDFs, and a longer window
  strictly dominates a shorter one — so a flat or inverted step means the ladder
  was hand-edited away from its calibration. The ladder deployed before D118 had
  flat runs (5m = 10m = 15m drift = 10.0; 30m = 1h) and, measured against 120d of
  front-month bars, its 30m rung sat at the p94.7 of displacement while 15m sat
  at p88.0 and 1h at p88.6 — a 30m read was LESS likely to leave BALANCED than
  either neighbour, which is not a thing a monotone market does.
* **drift < trend / elevated < expanded** — the three-way split degenerates
  otherwise (the DRIFT and ELEVATED bands vanish).
* **elevated > drift and expanded > trend at every window.** ``range >=
  |displacement|`` by construction, so a vol rung at or below its matched price
  rung would make EXPANDED cheaper to reach than TRENDING — the divergence the
  two axes exist to show ("EXPANDED range + BALANCED price = churn") would stop
  being readable.
* **Every live template and both module dicts carry all nine windows**, and
  ``gc-default.yaml`` matches the module literals exactly (the module dicts are
  only the pre-boot fallback — ``configure_price_regime`` / ``configure_vol_regime``
  overwrite them in place from the template — so a divergence means the fallback
  and the live GC ladder disagree).

NOT pinned here: the ladder's LEVEL. No unit test can tell a well-calibrated
rung from a badly-calibrated one without the bar data; that job belongs to
``scripts/calibrate_regime_cdf.py`` and the D118 record.
"""

from __future__ import annotations

import pytest

from booksmart.indicators.delta.price_regime import PRICE_REGIME_THRESHOLDS
from booksmart.indicators.delta.vol_regime import VOL_REGIME_THRESHOLDS
from booksmart.products.templates import TEMPLATES_DIR, load_template

# Ordered shortest → longest. Order is the invariant, so it is spelled out here
# rather than taken from a dict's insertion order.
LADDER_WINDOWS = ("5m", "10m", "15m", "30m", "1h", "4h", "8h", "12h", "24h")

# Every template that can be selected at boot, live or draft (D88: ES/NQ run the
# ``-draft`` pair in production, GC runs ``gc-default``).
_TEMPLATE_NAMES = (
    "gc-default.yaml",
    "es-default.yaml",
    "es-draft.yaml",
    "nq-default.yaml",
    "nq-draft.yaml",
)


def assert_ladder_shape(ladder: dict[str, dict[str, float]], lo: str, hi: str) -> None:
    """Raise ``AssertionError`` unless ``ladder`` has a valid regime shape.

    A function rather than an inline loop so the mutation test below can prove
    the check actually rejects the shapes it claims to reject.
    """
    assert set(ladder) == set(LADDER_WINDOWS), f"windows: {sorted(ladder)}"
    for window in LADDER_WINDOWS:
        rungs = ladder[window]
        assert set(rungs) == {lo, hi}, f"{window} rungs: {sorted(rungs)}"
        assert rungs[lo] > 0.0, f"{window} {lo} not positive"
        assert rungs[lo] < rungs[hi], f"{window}: {lo} {rungs[lo]} >= {hi} {rungs[hi]}"
    # strict=False: pairwise over a sequence and its own tail — unequal by design.
    for shorter, longer in zip(LADDER_WINDOWS, LADDER_WINDOWS[1:], strict=False):
        for rung in (lo, hi):
            assert ladder[shorter][rung] < ladder[longer][rung], (
                f"{rung} not strictly increasing {shorter}->{longer}: "
                f"{ladder[shorter][rung]} -> {ladder[longer][rung]}"
            )


def assert_vol_clears_price(
    price: dict[str, dict[str, float]], vol: dict[str, dict[str, float]]
) -> None:
    """Raise unless each vol rung sits strictly above its matched price rung."""
    for window in LADDER_WINDOWS:
        assert vol[window]["elevated"] > price[window]["drift"], (
            f"{window}: elevated {vol[window]['elevated']} <= "
            f"drift {price[window]['drift']}"
        )
        assert vol[window]["expanded"] > price[window]["trend"], (
            f"{window}: expanded {vol[window]['expanded']} <= "
            f"trend {price[window]['trend']}"
        )


# ── The deployed ladders ─────────────────────────────────────────────────────


def test_module_price_ladder_shape():
    assert_ladder_shape(PRICE_REGIME_THRESHOLDS, "drift", "trend")


def test_module_vol_ladder_shape():
    assert_ladder_shape(VOL_REGIME_THRESHOLDS, "elevated", "expanded")


def test_module_vol_ladder_clears_the_price_ladder():
    assert_vol_clears_price(PRICE_REGIME_THRESHOLDS, VOL_REGIME_THRESHOLDS)


@pytest.mark.parametrize("name", _TEMPLATE_NAMES)
def test_template_ladders_have_valid_shape(name):
    tmpl = load_template(TEMPLATES_DIR / name)
    assert tmpl.price_regime is not None, f"{name} carries no price_regime block"
    assert tmpl.vol_regime is not None, f"{name} carries no vol_regime block"
    assert_ladder_shape(tmpl.price_regime, "drift", "trend")
    assert_ladder_shape(tmpl.vol_regime, "elevated", "expanded")
    assert_vol_clears_price(tmpl.price_regime, tmpl.vol_regime)


@pytest.mark.parametrize("pair", [("es-default.yaml", "es-draft.yaml"),
                                  ("nq-default.yaml", "nq-draft.yaml")])
def test_default_and_draft_ladders_agree(pair):
    """ES/NQ run the ``-draft`` template live (D88) while ``-default`` is what a
    reader reaches for. A re-seed that lands on only one of the pair ships a
    ladder nobody reviewed."""
    default, draft = (load_template(TEMPLATES_DIR / n) for n in pair)
    assert default.price_regime == draft.price_regime
    assert default.vol_regime == draft.vol_regime


def test_module_dicts_match_gc_default_template():
    """The module literals are the pre-boot fallback for the GC ladder; the
    template overwrites them in place at boot. They must not disagree."""
    tmpl = load_template(TEMPLATES_DIR / "gc-default.yaml")
    assert tmpl.price_regime == PRICE_REGIME_THRESHOLDS
    assert tmpl.vol_regime == VOL_REGIME_THRESHOLDS


# ── Mutation proof: the guards reject what they claim to reject ──────────────


# The GC price ladder as deployed before #129/D118, verbatim. Not a value under
# test — it is the counter-example, kept here so the checks above are shown to
# fail on a real historical ladder rather than on an invented one.
_PRE_D118_GC_PRICE = {
    "5m": {"drift": 10.0, "trend": 20.0},
    "10m": {"drift": 10.0, "trend": 20.0},
    "15m": {"drift": 10.0, "trend": 20.0},
    "30m": {"drift": 20.0, "trend": 30.0},
    "1h": {"drift": 20.0, "trend": 30.0},
    "4h": {"drift": 30.0, "trend": 45.0},
    "8h": {"drift": 30.0, "trend": 55.0},
    "12h": {"drift": 40.0, "trend": 70.0},
    "24h": {"drift": 60.0, "trend": 105.0},
}


def test_shape_guard_rejects_the_pre_d118_ladder():
    """The flat runs (5m = 10m = 15m, 30m = 1h, 4h = 8h drift) are exactly what
    the monotonicity check exists to catch."""
    with pytest.raises(AssertionError, match="not strictly increasing"):
        assert_ladder_shape(_PRE_D118_GC_PRICE, "drift", "trend")


def test_shape_guard_rejects_an_inverted_split():
    ladder = {w: dict(r) for w, r in PRICE_REGIME_THRESHOLDS.items()}
    ladder["1h"] = {"drift": ladder["1h"]["trend"], "trend": ladder["1h"]["drift"]}
    with pytest.raises(AssertionError, match="drift"):
        assert_ladder_shape(ladder, "drift", "trend")


def test_shape_guard_rejects_a_missing_window():
    ladder = {w: dict(r) for w, r in PRICE_REGIME_THRESHOLDS.items() if w != "8h"}
    with pytest.raises(AssertionError, match="windows"):
        assert_ladder_shape(ladder, "drift", "trend")


def test_vol_guard_rejects_a_vol_rung_at_its_price_rung():
    """``range >= |displacement|`` by construction — an elevated rung sunk to its
    drift rung is unreachable-by-construction nonsense the guard must catch."""
    vol = {w: dict(r) for w, r in VOL_REGIME_THRESHOLDS.items()}
    vol["4h"]["elevated"] = PRICE_REGIME_THRESHOLDS["4h"]["drift"]
    with pytest.raises(AssertionError, match="elevated"):
        assert_vol_clears_price(PRICE_REGIME_THRESHOLDS, vol)

"""T9: the SVI pressure gate is calibrated per product, not once for gold.

``regime_pressure_threshold`` gates TRENDING_LONG / TRENDING_SHORT
(``tracker.py:511-527``). It shipped as a single dataclass default of 0.13,
calibrated 2026-06 against a GC sample, and all three products inherited it
because ``SVITemplate`` carried no key for it.

Measured 2026-08-13 over 7 days of ``svi_metrics``, p95 of
``|signed_pressure_short|``:

    GC (GCZ6, n=698)   0.1316      0.13 sits at p95, as designed
    ES (ESU6, n=353)   0.0647      0.13 is beyond p99 (0.1059)
    NQ (NQU6, n=553)   0.0753      0.13 is between p95 and p99 (0.1412)

So the gate passed 5.16 % of GC buckets against 0.28 % of ES and 1.63 % of NQ,
and TRENDING is effectively unreachable on ES. The gate is the binding conjunct:
over the same sample the SNR conjunct passed 15.8 % to 39.4 %.

These tests pin the per-product values. They are calibration constants, so the
figures are quoted here with the sample that produced them; re-deriving them
means re-running the p95 measurement, not adjusting until something passes.

Gold re-derived 2026-08-14 (D234 follow-on), because ``bucket_volume`` moved
500 -> 400 and the two have to move together. Replaying ``SVITracker`` over
GCZ6, 08-06 to 08-13, 323,791 trades:

    bucket_volume  RTH median close-to-close   p95 |spl_short|   clears 0.13
    500 (was)      350.7 s                     0.1272            4.48 %
    400 (now)      297.7 s                     0.1435            7.98 %

400 lands the cash-session median on the ruled ~300 s target, missing by 0.8 %,
and no neighbouring value is close (450 gives 326.2 s, 350 gives 249.2 s).

The gate is derived from the RATIO, not from the absolute p95. Measured over
three windows the 400/500 p95 ratio is 1.128 / 1.114 / 1.121 against a
theoretical sqrt(500/400) = 1.118, while the absolute p95 at 500 moves 0.1136
to 0.1272 across the same windows. So the level of any one window is not stable
enough to re-derive from, and only 12 days of GCZ6 tape exist. Hence
0.13 * sqrt(500/400) = 0.1453, taken as **0.145**, which preserves the original
calibration's provenance instead of substituting a quieter window for it. The
direct measurement on the widest window, 0.1435, agrees to within 1.3 %.

Cost, priced on 1,480 closes at 500 against 1,850 at 400: gold gets 25 % more
closes by identity and 54.5 % more clearing the gate. Leaving the gate at 0.13
would have trebled them, which is why D234 called the re-derivation forced.

``neutral_threshold`` joins it 2026-08-24 (D378), for the same reason one step
earlier in the ladder. It had never been given the per-product treatment its
sibling got: a bare dataclass default of 0.05 shared by all three products with
no key on ``SVITemplate`` at all. The two thresholds do different jobs, and that
is why moving the pressure gate could not have fixed ES. ``neutral_threshold``
is the base chop gate (``tracker.py:554``) and produces DRIFT at ``:562``, so it
decides CHOPPY against directional; ``regime_pressure_threshold`` is tested only
INSIDE the DRIFT branch at ``:565``, so it decides DRIFT against TRENDING and
nothing else.

Shared, the 0.05 landed in a different place on each product. Measured over
``svi_metrics`` 2026-08-17 to 08-22 on ``|signed_pressure_short|``:

    GC (GCZ6, n=863)   p50 0.0415  p75 0.0778  p90 0.1054   0.05 sits at p57.71
    ES (ESU6, n=544)   p50 0.0265  p75 0.0449  p90 0.0643   0.05 sits at p79.04
    NQ (NQU6, n=664)   p50 0.0304  p75 0.0517  p90 0.0730   0.05 sits at p74.25

Predicted directional share is ``100 - percentile(0.05)``, giving ES 22 %,
NQ 26 % and GC 43 % against measured 14.3 %, 22.4 % and 34.4 %: the ordering is
exact and NQ matches to a tenth.

**GC's percentile is the anchor**, because GC's regime mix is the one accepted
as correct. Each product's value is its own distribution read at p57.71:

    GC  0.0502 -> 0.050   (back at p57.71)
    ES  0.0314 -> 0.031   (p57.54 after rounding)
    NQ  0.0357 -> 0.036   (p57.83 after rounding)

GC's 0.0502 rounding back to the 0.050 it already ships is the check on the
whole derivation: the anchor round-trips to the shipped default. Three decimal
places holds every product within 0.3 percentile points of the anchor.

**Not measured and it matters, and this is part of what was ruled rather than
commentary on it:** regime mix is an input to the directive and nobody has
scored what changing it does downstream. *ES speaks more* is not *ES speaks
better*, and a later reader finding ES more talkative must not read these
constants as evidence the change helped.
"""

from __future__ import annotations

import pytest

from booksmart.config import load_svi_config
from booksmart.indicators.svi.config import SVIConfig
from booksmart.products.templates import TEMPLATES_DIR, load_template

# (template that the product's profile actually resolves, measured p95 gate).
# ES and NQ resolve the ``-draft`` files; their ``-default`` twins serve the
# prompt builder and a value written there would never reach the tracker.
LIVE_TEMPLATES = [
    ("gc-default.yaml", 0.145),
    ("es-draft.yaml", 0.065),
    ("nq-draft.yaml", 0.075),
]

# (template, each product's own distribution read at GC's p57.71 anchor, 3dp).
# D378. See the module docstring for the sample that produced them.
LIVE_NEUTRAL = [
    ("gc-default.yaml", 0.050),
    ("es-draft.yaml", 0.031),
    ("nq-draft.yaml", 0.036),
]


@pytest.mark.parametrize("template_name, expected", LIVE_TEMPLATES)
def test_each_product_resolves_its_measured_pressure_gate(template_name, expected):
    """The gate the tracker reads matches the product's own p95."""
    template = load_template(TEMPLATES_DIR / template_name)
    config = load_svi_config(template)
    assert config.regime_pressure_threshold == pytest.approx(expected)


def test_the_products_do_not_share_one_gate():
    """The whole point of T9: three products, three gates.

    Guards the regression where a future edit re-collapses ES and NQ onto the
    gold default, which is what made TRENDING unreachable on ES in the first
    place and which no single-product assertion above would catch.
    """
    resolved = {
        name: load_svi_config(load_template(TEMPLATES_DIR / name)).regime_pressure_threshold
        for name, _ in LIVE_TEMPLATES
    }
    assert len(set(resolved.values())) == 3, resolved


@pytest.mark.parametrize("template_name, expected", LIVE_TEMPLATES)
def test_the_gate_stays_above_the_neutral_band(template_name, expected):
    """``neutral_threshold < regime_pressure_threshold`` is a hard invariant.

    ``SVIConfig.__post_init__`` raises when it inverts, so a future recalibration
    that lowers a gate onto the neutral floor would fail at construction rather
    than silently erase DRIFT. ES has the least headroom (0.05 to 0.065), so this
    is the arm most likely to be tripped by the next re-derivation.
    """
    config = load_svi_config(load_template(TEMPLATES_DIR / template_name))
    assert config.neutral_threshold < config.regime_pressure_threshold


def test_gold_keeps_the_dataclass_default():
    """Gold's gate and the dataclass default are one number, and stay one.

    The dataclass defaults are documented as the GOLD figures
    (``svi/config.py:17``), so the two move together or the file's own claim
    about itself goes stale. Gold's yaml now restates the value rather than
    inheriting it silently, because the D234 follow-on moved both
    ``bucket_volume`` and the gate and a reader of either file should see both.
    Pinned separately from the parametrised test above so that changing one of
    the two places fails here even when the other still reads 0.145.
    """
    assert SVIConfig().regime_pressure_threshold == pytest.approx(0.145)
    gc = load_svi_config(load_template(TEMPLATES_DIR / "gc-default.yaml"))
    assert gc.regime_pressure_threshold == SVIConfig().regime_pressure_threshold


def test_gold_bucket_volume_and_gate_moved_together():
    """The pair is the calibration, so a half-applied change must fail loudly.

    The gate is derived as ``0.13 * sqrt(500/400)``, which is only correct at a
    bucket volume of 400: at 500 the right gate is 0.13, and at any other volume
    it is neither. Editing one of the two without the other leaves a gate
    calibrated for a bucket size the tracker no longer uses, which is silent,
    which is exactly what happened to ES and NQ. Nothing else in the suite ties
    them, so this is the guard that reads them as one fact.
    """
    gc = load_svi_config(load_template(TEMPLATES_DIR / "gc-default.yaml"))
    assert (gc.bucket_volume, gc.regime_pressure_threshold) == (400, pytest.approx(0.145))
    assert SVIConfig().bucket_volume == 400


# ---------------------------------------------------------------------------
# D378: the neutral floor gets the same per-product treatment, one step earlier
# in the ladder. It decides CHOPPY against directional, which is the gate that
# was actually keeping ES quiet.


@pytest.mark.parametrize("template_name, expected", LIVE_NEUTRAL)
def test_each_product_resolves_its_measured_neutral_floor(template_name, expected):
    """The chop gate the tracker reads is the product's own, not gold's."""
    config = load_svi_config(load_template(TEMPLATES_DIR / template_name))
    assert config.neutral_threshold == pytest.approx(expected)


def test_the_products_do_not_share_one_neutral_floor():
    """The whole point of D378: three products, three floors.

    This is the arm that was failing before the change, and it failed silently:
    ``SVITemplate`` carried no ``neutral_threshold`` key, so all three products
    resolved the same 0.05 dataclass default and nothing in the suite noticed.
    ``regime_pressure_threshold`` has had this guard since T9; the floor did
    not, which is exactly how it kept an undiagnosed shared value for months.
    """
    resolved = {
        name: load_svi_config(load_template(TEMPLATES_DIR / name)).neutral_threshold
        for name, _ in LIVE_NEUTRAL
    }
    assert len(set(resolved.values())) == 3, resolved


def test_the_neutral_floors_are_ordered_by_product_dispersion():
    """ES < NQ < GC, which is what anchoring on one percentile means.

    Not a restatement of the constants above. A common percentile read across
    three distributions must come back ordered by their dispersion, and the
    measured p75s are ES 0.0449, NQ 0.0517, GC 0.0778. So this is the arm that
    fails if someone later "fixes" a quiet product by raising its floor toward
    gold's, which inverts the finding rather than applying it: the reason ES was
    quiet is that a floor calibrated on gold's wider distribution sits at ES's
    p79, and moving ES up is the direction that made it quiet in the first
    place.
    """
    floors = {
        name: load_svi_config(load_template(TEMPLATES_DIR / name)).neutral_threshold
        for name, _ in LIVE_NEUTRAL
    }
    assert (
        floors["es-draft.yaml"] < floors["nq-draft.yaml"] < floors["gc-default.yaml"]
    ), floors


def test_gold_keeps_the_neutral_dataclass_default():
    """Gold's floor and the dataclass default are one number, and stay one.

    Same contract as ``test_gold_keeps_the_dataclass_default`` above, and the
    same reason: the dataclass defaults are documented as the GOLD figures
    (``svi/config.py:17``). It is also the check on the derivation itself.
    Gold's value was not chosen, it was read off gold's own distribution at the
    anchor percentile and came back 0.0502, which rounds to the 0.05 already
    shipping. Had gold's yaml needed a different number from the default, the
    anchor would not have been gold's current percentile and the whole premise
    of D378 would have been wrong.
    """
    assert SVIConfig().neutral_threshold == pytest.approx(0.05)
    gc = load_svi_config(load_template(TEMPLATES_DIR / "gc-default.yaml"))
    assert gc.neutral_threshold == SVIConfig().neutral_threshold

"""T9 and D378: the SVI regime gates are calibrated per product, not once for gold.

Pins ``regime_pressure_threshold`` and ``neutral_threshold`` against the samples
that produced them. Both are calibration constants, so re-deriving one means
re-running its measurement rather than adjusting until something passes. They
are not interchangeable: pressure decides DRIFT against TRENDING inside the
DRIFT branch, neutral decides CHOPPY against directional one rung earlier.

Pressure: D234 and D245, measured in ``docs/session-2026-08-14-open-items.md``
section 15. Neutral: D378, measured in ``tasks/step2-d377-d378-2026-08-24.md``.
Per-product regime shares: ``docs/market-dynamics-ledger.md`` 2.16 and 3.12.

Not measured and it matters, and it is part of what D378 ruled: regime mix is an
input to the directive and the downstream effect has never been scored.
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
    than silently erase DRIFT. ES has the least headroom (0.031 to 0.065), so
    this is the arm most likely to be tripped by the next re-derivation.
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

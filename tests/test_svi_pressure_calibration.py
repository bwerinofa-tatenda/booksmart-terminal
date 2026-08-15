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

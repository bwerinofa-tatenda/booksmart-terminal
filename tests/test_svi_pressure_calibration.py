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
    ("gc-default.yaml", 0.13),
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
    """GC needed no change; its 0.13 already sat at p95 (0.1316).

    Pinned separately because the T9 row claimed 0.13 was beyond p95 on all
    three products. That was true for ES and NQ and stale for GC, so the fix
    deliberately leaves gold alone and this records why no gc yaml key exists.
    """
    assert SVIConfig().regime_pressure_threshold == pytest.approx(0.13)
    gc = load_svi_config(load_template(TEMPLATES_DIR / "gc-default.yaml"))
    assert gc.regime_pressure_threshold == SVIConfig().regime_pressure_threshold

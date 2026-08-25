"""WP2 — AnalysisTemplate loader + byte-equivalence gate.

Two things are proven here:

1. **Byte-equivalence (template-passed):** loading ``gc-default.yaml`` and feeding
   it through the wired surfaces (the five merge factories, ``flow_absorption``,
   the ``concentration`` sites, the three module mutators, and the brief titles)
   yields output byte-identical to the WP0 golden fixture — i.e. the template is
   a faithful 1:1 transcription (spine §2.4 / §6 WP2 gate). The *no-template*
   half of the gate lives in ``tests/test_config_golden_snapshot.py``.

2. **Typed loader:** unknown sections, unknown keys, and instrument facts
   (``tick_size``) are rejected; the ``options_engine.fetch_interval_min`` pin is
   30 (excluded from the fixture — dataclass defaults are 20).
"""

from __future__ import annotations

import dataclasses
import json
import os
from pathlib import Path

import pytest

from booksmart.products.templates import (
    TEMPLATES_DIR,
    TemplateError,
    apply_template,
    configure_bias_tracker,
    configure_price_regime,
    configure_reward_floors,
    configure_vol_regime,
    load_template,
    template_defaults_audit,
)

_FIXTURE = Path(__file__).parent / "fixtures" / "golden_config_gc.json"
_GC_DEFAULT = TEMPLATES_DIR / "gc-default.yaml"

_SCRUB_PREFIXES = (
    "TELEGRAM_", "RITHMIC_", "OPTIONS_", "BOOKSMART_",
    "BARS_", "AI_", "CBOE_", "NATS_", "WS_AUTH_", "LARGE_TRADE_", "HEATMAP_",
    "ABSORPTION_", "SVI_", "VOLUME_PROFILE_", "ANTHROPIC_", "DEEPSEEK_",
    "GROK_", "GEMINI_", "OPENROUTER_", "ALIBABA_", "DASHSCOPE_",
)


def _scrub_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in list(os.environ):
        if key.startswith(_SCRUB_PREFIXES):
            monkeypatch.delenv(key, raising=False)


def _norm(cfg) -> dict:
    """Dataclass config → JSON-native dict (tuples → lists), matching the fixture."""
    return json.loads(json.dumps(dataclasses.asdict(cfg)))


@pytest.fixture
def fixture() -> dict:
    return json.loads(_FIXTURE.read_text(encoding="utf-8"))


@pytest.fixture
def _restore_module_state():
    """Snapshot + restore the module-level state the mutators touch, so a test
    that applies a template never leaks into another test in the same session."""
    from booksmart.indicators.delta import reward
    from booksmart.indicators.delta.price_regime import PRICE_REGIME_THRESHOLDS
    from booksmart.signals import bias_tracker

    saved = (
        dict(PRICE_REGIME_THRESHOLDS),
        dict(reward.REWARD_DELTA_FLOOR),
        dict(reward.REWARD_RETURNS_FLOOR_POINTS),
        reward.DIRECTIONAL_DELTA_FLOOR_30M,
        bias_tracker._PRICE_TOLERANCE,
        bias_tracker._near.__defaults__,
    )
    yield
    pr, rd, rr, dir30, tol, defaults = saved
    PRICE_REGIME_THRESHOLDS.clear()
    PRICE_REGIME_THRESHOLDS.update(pr)
    reward.REWARD_DELTA_FLOOR.clear()
    reward.REWARD_DELTA_FLOOR.update(rd)
    reward.REWARD_RETURNS_FLOOR_POINTS.clear()
    reward.REWARD_RETURNS_FLOOR_POINTS.update(rr)
    reward.DIRECTIONAL_DELTA_FLOOR_30M = dir30
    bias_tracker._PRICE_TOLERANCE = tol
    bias_tracker._near.__defaults__ = defaults


# ── Loader validation ────────────────────────────────────────────────────────


def test_gc_default_loads(fixture):
    tmpl = load_template(_GC_DEFAULT)
    assert (tmpl.meta or {})["product"] == "GC"
    assert tmpl.ai.brief_title == "GOLD MARKET BRIEF"
    assert tmpl.ai.daily_brief_title == "GOLD DAILY BRIEF"
    assert tmpl.ai.skills.macro == "skills/gc/market_macro.md"  # WP4 fork


def test_no_killzones_or_buysell_section():
    text = _GC_DEFAULT.read_text(encoding="utf-8")
    assert "killzones:" not in text
    assert "buysell:" not in text


def test_options_engine_pins_30():
    """The pin is 30 (dataclass defaults are 20); excluded from the golden fixture."""
    tmpl = load_template(_GC_DEFAULT)
    assert tmpl.options_engine.fetch_interval_min == 30


def test_unknown_section_rejected(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text("bogus_section:\n  x: 1\n", encoding="utf-8")
    with pytest.raises(TemplateError, match="unknown template section"):
        load_template(p)


def test_unknown_key_in_section_rejected(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text("heatmap:\n  not_a_field: 1\n", encoding="utf-8")
    with pytest.raises(TemplateError, match="unknown key"):
        load_template(p)


def test_instrument_fact_tick_size_rejected(tmp_path):
    """tick_size is an instrument fact — it lives in the ProductSpec, never a template."""
    p = tmp_path / "bad.yaml"
    p.write_text("absorption:\n  tick_size: 0.25\n", encoding="utf-8")
    with pytest.raises(TemplateError, match="tick_size"):
        load_template(p)


@pytest.mark.parametrize("bad", [0, -4])
def test_volume_profile_cluster_ticks_below_one_rejected(tmp_path, monkeypatch, bad):
    """A width of zero or less is not a coarse profile, it is two broken answers.

    ``owns_bin_size`` reads ``cluster_ticks is not None``, so 0 makes the profile
    claim its own width, while ``from_heatmap_config`` evaluates ``0 or
    config.cluster_ticks`` and silently puts it on the heatmap's grid; the
    Telegram bucket write-back then skips the one profile that is sitting on the
    bucket it just changed. A negative value reaches ``_round_to_bin`` as a
    negative divisor. Caught in the merge factory rather than in load_template so
    the env var is covered by the same guard. D272.
    """
    from booksmart.config import load_volume_profile_config

    monkeypatch.chdir(tmp_path)
    _scrub_env(monkeypatch)
    p = tmp_path / "bad.yaml"
    p.write_text(f"volume_profile:\n  cluster_ticks: {bad}\n", encoding="utf-8")

    with pytest.raises(ValueError, match="cluster_ticks"):
        load_volume_profile_config(load_template(p))


def test_dropped_killzones_section_rejected(tmp_path):
    """The killzones section was dropped (OD-1) — it is now an unknown section."""
    p = tmp_path / "bad.yaml"
    p.write_text("killzones:\n  source_tz: '+02:00'\n", encoding="utf-8")
    with pytest.raises(TemplateError, match="unknown template section"):
        load_template(p)


def test_vol_regime_unknown_key_rejected(tmp_path):
    """vol_regime ladders accept only 'elevated'/'expanded' — a stray key is rejected."""
    p = tmp_path / "bad.yaml"
    p.write_text('vol_regime:\n  "30m": { elevated: 1, trend: 2 }\n', encoding="utf-8")
    with pytest.raises(TemplateError, match="vol_regime"):
        load_template(p)


def test_vol_regime_missing_key_rejected(tmp_path):
    """A vol_regime ladder missing 'expanded' (or 'elevated') fails at LOAD, not with
    a runtime KeyError when a range first crosses the rung."""
    p = tmp_path / "bad.yaml"
    p.write_text('vol_regime:\n  "30m": { elevated: 30 }\n', encoding="utf-8")
    with pytest.raises(TemplateError, match="vol_regime"):
        load_template(p)


def test_price_regime_missing_key_rejected(tmp_path):
    """A price_regime ladder missing 'trend' (or 'drift') fails at LOAD, not with a
    runtime KeyError when |returns| first crosses the rung."""
    p = tmp_path / "bad.yaml"
    p.write_text('price_regime:\n  "30m": { drift: 20 }\n', encoding="utf-8")
    with pytest.raises(TemplateError, match="price_regime"):
        load_template(p)


def test_es_style_extensions_load(tmp_path):
    """The LOCKED schema accepts the ES/NQ extension keys + cob/tier/cross_context."""
    p = tmp_path / "es.yaml"
    p.write_text(
        "absorption: { break_band_ticks: 4.0, sweep_min_volume: 250 }\n"
        "svi: { divergence_min_price_move: 0.25 }\n"
        "heatmap: { block_min_size: 40, verified_band_dollars: 30.0 }\n"
        "cob: { ladder_window_dollars: 25.0, block_min_size: 40 }\n"
        "tier: { block_min_size: 40, front_run_ticks: 2 }\n"
        "options_engine: { fetch_interval_min: 10 }\n"
        "cross_context: { staleness_minutes: 30 }\n",
        encoding="utf-8",
    )
    tmpl = load_template(p)
    assert tmpl.absorption.break_band_ticks == 4.0
    assert tmpl.svi.divergence_min_price_move == 0.25
    assert tmpl.cob.block_min_size == 40
    assert tmpl.tier.front_run_ticks == 2
    assert tmpl.cross_context.staleness_minutes == 30


# ── Byte-equivalence: (template-passed) ≡ (WP0 fixture) ───────────────────────


def test_factories_byte_equivalent_with_template(
    monkeypatch, tmp_path, fixture, assert_absorption_matches_wp0
):
    from booksmart.config import (
        load_absorption_config,
        load_concentration_config,
        load_flow_absorption_config,
        load_heatmap_config,
        load_large_trade_config,
        load_svi_config,
        load_volume_profile_config,
    )

    monkeypatch.chdir(tmp_path)
    _scrub_env(monkeypatch)
    tmpl = load_template(_GC_DEFAULT)

    assert _norm(load_large_trade_config(tmpl)) == fixture["load_large_trade_config"]
    assert _norm(load_heatmap_config(tmpl)) == fixture["load_heatmap_config"]
    # GC's two displacement bands are excluded and asserted directly, the same
    # way the options_engine.fetch_interval_min pin is; see the fixture's docstring.
    assert_absorption_matches_wp0(
        _norm(load_absorption_config(tmpl)), fixture["load_absorption_config"]
    )
    assert _norm(load_svi_config(tmpl)) == fixture["load_svi_config"]
    assert _norm(load_volume_profile_config(tmpl)) == fixture["load_volume_profile_config"]
    assert _norm(load_flow_absorption_config(tmpl)) == fixture["flow_absorption_config_bare"]

    conc = load_concentration_config(tmpl, price_anchor="last", close_on_opposite=False)
    assert _norm(conc) == fixture["concentration_config_tracker_site_1"]
    assert _norm(conc) == fixture["concentration_config_tracker_site_2"]


def test_mutators_byte_equivalent_with_template(_restore_module_state, fixture):
    from booksmart.indicators.delta import reward
    from booksmart.indicators.delta.price_regime import PRICE_REGIME_THRESHOLDS
    from booksmart.indicators.delta.vol_regime import VOL_REGIME_THRESHOLDS
    from booksmart.signals import bias_tracker

    tmpl = load_template(_GC_DEFAULT)
    configure_price_regime(tmpl)
    configure_vol_regime(tmpl)
    configure_reward_floors(tmpl)
    configure_bias_tracker(tmpl)

    assert PRICE_REGIME_THRESHOLDS == fixture["price_regime_thresholds"]
    assert VOL_REGIME_THRESHOLDS == fixture["vol_regime_thresholds"]
    assert reward.REWARD_DELTA_FLOOR == fixture["reward_delta_floor"]
    assert reward.REWARD_RETURNS_FLOOR_POINTS == fixture["reward_returns_floor_points"]
    assert bias_tracker._TICK_SIZE == fixture["bias_tracker_tick_size"]
    assert bias_tracker._PRICE_TOLERANCE == fixture["bias_tracker_price_tolerance"]
    # The _near default-arg was rebound in lock-step (R3 binding trap).
    assert bias_tracker._near.__defaults__ == (fixture["bias_tracker_price_tolerance"],)


def test_configure_installs_the_directional_floor(tmp_path, _restore_module_state):
    """The badge threshold rides the reward_floors section (D-B2, D386).

    It is not a reward floor and its key is named so it cannot be read as one:
    a p95 of |net delta| answers "is this big enough to trade", the two-thirds
    quantile answers "is there a side at all". They share a section because
    they share a mechanism, a module and a call site, which is cheaper than a
    second dataclass plus a second configure function for one number.

    The 999 is a value no template here produces, so the assertion proves a
    write rather than agreeing with the default by accident.
    """
    from booksmart.indicators.delta import reward

    reward.DIRECTIONAL_DELTA_FLOOR_30M = 999
    p = tmp_path / "t.yaml"
    p.write_text("reward_floors:\n  directional_30m: 480\n", encoding="utf-8")
    configure_reward_floors(load_template(p))
    assert reward.DIRECTIONAL_DELTA_FLOOR_30M == 480


def test_a_section_without_the_directional_floor_leaves_the_default(
    tmp_path, _restore_module_state
):
    """Absence has to be inert, because absence is the shipped state.

    ``_section`` rejects an unknown key and ``config/`` is a live bind mount,
    so ``directional_30m`` cannot land in the templates before the image that
    understands it; putting it there first is the 2026-08-14 crash-loop. Until
    the rebuild, every product reads the in-code default, and this test is
    what says that path is deliberate rather than an oversight.
    """
    from booksmart.indicators.delta import reward

    reward.DIRECTIONAL_DELTA_FLOOR_30M = 999
    p = tmp_path / "t.yaml"
    p.write_text("reward_floors:\n  delta: { 5m: 1 }\n", encoding="utf-8")
    configure_reward_floors(load_template(p))
    assert reward.DIRECTIONAL_DELTA_FLOOR_30M == 999


def test_brief_titles_byte_equivalent(fixture):
    tmpl = load_template(_GC_DEFAULT)
    assert tmpl.ai.brief_title == fixture["brief_title_market"]
    assert tmpl.ai.daily_brief_title == fixture["brief_title_daily"]


# ── Defaults-audit log ───────────────────────────────────────────────────────


def test_defaults_audit_lists_omitted_extension_fields():
    """gc-default omits the ES/NQ extension keys → the audit surfaces them per
    section (the gold-tuned-defaults trap countermeasure)."""
    tmpl = load_template(_GC_DEFAULT)
    lines = template_defaults_audit(tmpl)
    joined = "\n".join(lines)
    # heatmap omits its extension keys → they resolve to dataclass defaults.
    assert "template.heatmap:" in joined
    assert "block_min_size" in joined
    # cob/tier are absent entirely from gc-default → fully audited.
    assert "template.cob:" in joined
    assert "template.tier:" in joined


def test_apply_template_smoke(_restore_module_state):
    """apply_template runs the mutators + emits the audit log without raising."""
    tmpl = load_template(_GC_DEFAULT)
    apply_template(tmpl)  # default logger

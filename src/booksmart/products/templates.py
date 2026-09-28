"""AnalysisTemplate — a product's behavioral / analysis configuration (WP2).

An ``AnalysisTemplate`` is the middle tier of the three-tier precedence
``env var > template > dataclass default``. It is loaded from
``config/templates/<product>-default.yaml`` and carries ONLY behavioral knobs;
instrument facts (``tick_size``, ``tick_value``, ``contract_multiplier`` …) live
in :class:`~booksmart.products.base.ProductSpec` and are REJECTED by the loader.

The GC template (``gc-default.yaml``) is transcribed 1:1 from today's code, so
loading it is byte-equivalent to not loading it — the golden config snapshot
proves it (``tests/test_config_golden_snapshot.py`` +
``tests/test_analysis_template.py``).

Sections dropped per the reconciliation spine: ``killzones`` (OD-1) and
``buysell`` (§5.1) — there is no ``configure_killzones`` mutator and no
``killzones`` / ``buysell`` section.

The template schema is LOCKED (spine §6 / plan §WP2): the GC sections plus the
ES/NQ-required extension keys (whose dataclass defaults are gold-tuned, so
``gc-default.yaml`` omits them). Only a curated subset is WIRED in WP2 (the five
merge factories, ``flow_absorption``, ``concentration``, the three mutator
sections, and the brief titles); the remaining sections are schema-only until
their consuming WP (``uoa`` / ``options_policy`` / ``options_engine`` / ``cob`` /
``tier`` / ``cross_context``).
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any

import yaml

# Repo-root/config/templates — resolved the same way as ``prompt_builder.SKILLS_DIR``
# (this module lives at src/booksmart/products/templates.py → 4 parents = repo root).
TEMPLATES_DIR = Path(__file__).parent.parent.parent.parent / "config" / "templates"


# ── Section sub-templates (Optional fields; ``None`` = not set in the file) ───


@dataclass(frozen=True)
class AbsorptionTemplate:
    trigger_volume: int | None = None
    confirmation_window_ms: int | None = None
    cooldown_ms: int | None = None
    # ES/NQ extensions (gold-tuned dataclass defaults; gc-default omits these).
    break_band_ticks: float | None = None
    hold_band_ticks: float | None = None
    sweep_min_volume: int | None = None


@dataclass(frozen=True)
class FlowAbsorptionTemplate:
    delta_threshold_5m: int | None = None
    returns_floor_5m_points: float | None = None
    delta_threshold_10m: int | None = None
    returns_floor_10m_points: float | None = None
    ft_returns_floor_points: float | None = None
    min_window_fill_pct: float | None = None
    ft_resolve_grace_s: float | None = None
    cooldown_5m_s: float | None = None
    cooldown_10m_s: float | None = None


@dataclass(frozen=True)
class ConcentrationTemplate:
    # ``tick_size`` (instrument fact) and the per-site ``price_anchor`` /
    # ``close_on_opposite`` args are deliberately NOT template keys.
    burst_timeout_seconds: float | None = None
    price_tolerance_ticks: int | None = None
    window_seconds: float | None = None
    min_window_volume: int | None = None


@dataclass(frozen=True)
class SVITemplate:
    bucket_volume: int | None = None
    short_window: int | None = None
    long_window: int | None = None
    warm_up_buckets: int | None = None
    directional_min_buckets: int | None = None
    # ES/NQ extension.
    divergence_min_price_move: float | None = None
    # T9. The TRENDING gate. It had no key here, so all three products
    # inherited the gold default and TRENDING was unreachable on ES.
    regime_pressure_threshold: float | None = None
    # D378. The CHOPPY gate, one step earlier in the ladder, and the same
    # omission: no key here meant all three products shared the 0.05 default.
    # It is a different job from the field above, which is why moving that one
    # could not have fixed ES. This decides CHOPPY against directional
    # (tracker.py:554, producing DRIFT at :562); regime_pressure_threshold is
    # tested only inside the DRIFT branch at :565, so it decides DRIFT against
    # TRENDING and nothing else. Values are each product's own distribution of
    # |signed_pressure_short| read at GC's percentile; see
    # tests/test_svi_pressure_calibration.py.
    neutral_threshold: float | None = None


@dataclass(frozen=True)
class LargeTradesTemplate:
    threshold_contracts: int | None = None
    recent_alert_limit: int | None = None
    followthrough_1m_threshold: int | None = None
    followthrough_5m_threshold: int | None = None
    followthrough_1m_window_seconds: float | None = None
    followthrough_5m_window_seconds: float | None = None


@dataclass(frozen=True)
class HeatmapTemplate:
    # GC keys (``tick_size`` is an instrument fact and comes from the spec).
    depth_levels: int | None = None
    cluster_ticks: int | None = None
    min_cluster_persistence_pct: float | None = None
    min_cluster_volume: int | None = None
    marker_threshold: int | None = None
    distance_clip_dollars: float | None = None
    top_n_per_side: int | None = None
    hilo_enabled: bool | None = None
    naked_near_max_ticks: int | None = None
    # ES/NQ extensions (gold-tuned dataclass defaults; gc-default omits these).
    block_min_size: int | None = None
    near_max_ticks: int | None = None
    medium_max_ticks: int | None = None
    verified_band_dollars: float | None = None
    approach_ticks: int | None = None
    acceptance_min_volume: int | None = None
    acceptance_max_beyond_ticks: int | None = None
    s1_flip_min_volume: int | None = None
    tier_min_t1_distance_ticks: int | None = None
    tier_front_run_ticks: int | None = None
    tier_strong_front_run_ticks: int | None = None
    regime_range_max_shift: float | None = None
    regime_breakout_shift: float | None = None
    regime_trend_shift: float | None = None


@dataclass(frozen=True)
class VolumeProfileTemplate:
    value_area_pct: float | None = None
    max_hvns: int | None = None
    hvn_prominence_pct: float | None = None
    lvn_max_pct: float | None = None
    naked_poc_lookback_sessions: int | None = None
    developing_va_enabled: bool | None = None
    developing_window_minutes: int | None = None
    developing_slice_minutes: int | None = None
    developing_min_coverage_minutes: int | None = None
    min_occupied_bins: int | None = None
    cluster_ticks: int | None = None


@dataclass(frozen=True)
class UOATemplate:
    volume_adv_multipliers: dict[str, float] | None = None
    block_premium_usd: dict[str, float] | None = None
    short_dated: dict[str, float] | None = None
    futures_adv_seed: int | None = None
    options_adv_seed_per_strike: int | None = None


@dataclass(frozen=True)
class OptionsPolicyTemplate:
    strike_band_dollars: float | None = None
    max_days_to_expiry: int | None = None
    weekly_max_days_to_expiry: int | None = None


@dataclass(frozen=True)
class OptionsEngineTemplate:
    fetch_interval_min: int | None = None
    fetch_phase_offset_min: int | None = None


@dataclass(frozen=True)
class CobTemplate:
    ladder_window_dollars: float | None = None
    bin_dollars: float | None = None
    block_min_size: int | None = None
    block_window_dollars: float | None = None
    verified_band_dollars: float | None = None


@dataclass(frozen=True)
class TierTemplate:
    block_min_size: int | None = None
    min_t1_distance_ticks: int | None = None
    front_run_ticks: int | None = None
    strong_front_run_ticks: int | None = None
    verified_band_dollars: float | None = None


@dataclass(frozen=True)
class RewardFloorsTemplate:
    delta: dict[str, float] | None = None
    returns_points: dict[str, float] | None = None
    # The terminal header badge's threshold (D386). Not a reward floor and
    # named so it cannot be read as one: the two above are p95 payoff floors,
    # this is the two-thirds quantile of abs(30m net delta). It shares the
    # section because it shares a mechanism, a module and a call site.
    directional_30m: float | None = None


@dataclass(frozen=True)
class BiasTrackerTemplate:
    price_tolerance_ticks: int | None = None


@dataclass(frozen=True)
class SkillsTemplate:
    macro: str | None = None
    trader: str | None = None
    options: str | None = None


@dataclass(frozen=True)
class AITemplate:
    skills: SkillsTemplate | None = None
    brief_title: str | None = None
    daily_brief_title: str | None = None


@dataclass(frozen=True)
class CrossContextTemplate:
    staleness_minutes: int | None = None


@dataclass(frozen=True)
class EpisodesTemplate:
    """Bias-ledger priors (P4). Mirrors ``episodes.ledger.LedgerConfig``.

    Every shipped template carries an ``episodes:`` block now, so the hazard is
    per KEY: ``_section`` rejects an unknown key and ``config/`` is a live bind
    mount, so a key written ahead of the image that declares its field
    crash-loops every process started afterwards. Code ships first; the YAML
    follows the rebuild (D386's precedent).
    """

    decay_half_life_s: float | None = None
    freshness_window_s: float | None = None
    conviction_threshold: float | None = None
    epsilon: float | None = None
    invalidated_fraction: float | None = None
    weight_stop_run_reclaim: float | None = None
    weight_break_accept: float | None = None
    weight_flow_absorption: float | None = None
    weight_loading_aggressive: float | None = None
    weight_loading_passive: float | None = None
    weight_level_resolution: float | None = None
    weight_failed_auction: float | None = None
    max_emissions_per_session: int | None = None
    emission_enabled: bool | None = None
    log_enabled: bool | None = None
    fade_promoted_break_accept: bool | None = None
    file_break_accept: bool | None = None


@dataclass(frozen=True)
class AnalysisTemplate:
    """A product's fully-parsed analysis template (all sections optional)."""

    meta: dict[str, Any] | None = None
    absorption: AbsorptionTemplate | None = None
    flow_absorption: FlowAbsorptionTemplate | None = None
    concentration: ConcentrationTemplate | None = None
    svi: SVITemplate | None = None
    large_trades: LargeTradesTemplate | None = None
    heatmap: HeatmapTemplate | None = None
    volume_profile: VolumeProfileTemplate | None = None
    uoa: UOATemplate | None = None
    options_policy: OptionsPolicyTemplate | None = None
    options_engine: OptionsEngineTemplate | None = None
    cob: CobTemplate | None = None
    tier: TierTemplate | None = None
    price_regime: dict[str, dict[str, float]] | None = None
    vol_regime: dict[str, dict[str, float]] | None = None
    reward_floors: RewardFloorsTemplate | None = None
    bias_tracker: BiasTrackerTemplate | None = None
    ai: AITemplate | None = None
    cross_context: CrossContextTemplate | None = None
    episodes: EpisodesTemplate | None = None


# ── Loader ───────────────────────────────────────────────────────────────────


class TemplateError(ValueError):
    """A template file is malformed, carries an unknown key, or names an
    instrument fact that belongs in the ProductSpec (never a template)."""


def _section(cls, data: Any, name: str):
    """Build a typed section from its YAML mapping, rejecting unknown keys.

    An unknown key is either a typo or an instrument fact (``tick_size`` …) that
    belongs in the ProductSpec — both are hard errors (spine stop-on-contradiction).
    """
    if data is None:
        return None
    if not isinstance(data, dict):
        raise TemplateError(f"template section {name!r} must be a mapping, got {type(data).__name__}")
    allowed = {f.name for f in fields(cls)}
    unknown = sorted(set(data) - allowed)
    if unknown:
        raise TemplateError(
            f"unknown key(s) {unknown} in template section {name!r}; allowed keys are "
            f"{sorted(allowed)} (instrument facts like tick_size live in the ProductSpec, "
            f"never in a template)"
        )
    return cls(**data)


def _ai(data: Any):
    if data is None:
        return None
    if not isinstance(data, dict):
        raise TemplateError("template section 'ai' must be a mapping")
    allowed = {"skills", "brief_title", "daily_brief_title"}
    unknown = sorted(set(data) - allowed)
    if unknown:
        raise TemplateError(f"unknown key(s) {unknown} in template section 'ai'; allowed: {sorted(allowed)}")
    return AITemplate(
        skills=_section(SkillsTemplate, data.get("skills"), "ai.skills"),
        brief_title=data.get("brief_title"),
        daily_brief_title=data.get("daily_brief_title"),
    )


def _price_regime(data: Any):
    if data is None:
        return None
    if not isinstance(data, dict):
        raise TemplateError("template section 'price_regime' must be a mapping")
    result: dict[str, dict[str, float]] = {}
    for window, ladder in data.items():
        # Require BOTH keys (exact set), not just "no extras": a ladder missing
        # 'drift' or 'trend' would load but KeyError at classify time when
        # |returns| first crosses the rung. Fail at load instead.
        if not isinstance(ladder, dict) or set(ladder) != {"drift", "trend"}:
            raise TemplateError(
                f"price_regime[{window!r}] must be a mapping with keys 'drift' and 'trend', got {ladder!r}"
            )
        result[str(window)] = {k: float(v) for k, v in ladder.items()}
    return result


def _vol_regime(data: Any):
    if data is None:
        return None
    if not isinstance(data, dict):
        raise TemplateError("template section 'vol_regime' must be a mapping")
    result: dict[str, dict[str, float]] = {}
    for window, ladder in data.items():
        # Require BOTH keys (exact set), not just "no extras": a ladder missing
        # 'elevated' or 'expanded' would load but KeyError at classify time when a
        # range first crosses the rung. Fail at load instead.
        if not isinstance(ladder, dict) or set(ladder) != {"elevated", "expanded"}:
            raise TemplateError(
                f"vol_regime[{window!r}] must be a mapping with keys 'elevated' and 'expanded', got {ladder!r}"
            )
        result[str(window)] = {k: float(v) for k, v in ladder.items()}
    return result


def load_template(path: str | Path) -> AnalysisTemplate:
    """Parse a template YAML file into a typed :class:`AnalysisTemplate`.

    Raises :class:`TemplateError` on an unknown section, an unknown key inside a
    section, or an instrument fact masquerading as a template key.
    """
    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    if raw is None:
        raw = {}
    if not isinstance(raw, dict):
        raise TemplateError(f"template {path} must be a top-level mapping, got {type(raw).__name__}")

    known_sections = {f.name for f in fields(AnalysisTemplate)}
    unknown = sorted(set(raw) - known_sections)
    if unknown:
        raise TemplateError(
            f"unknown template section(s) {unknown} in {path}; known sections are "
            f"{sorted(known_sections)} (killzones/buysell were dropped — OD-1 / §5.1)"
        )

    return AnalysisTemplate(
        meta=raw.get("meta"),
        absorption=_section(AbsorptionTemplate, raw.get("absorption"), "absorption"),
        flow_absorption=_section(FlowAbsorptionTemplate, raw.get("flow_absorption"), "flow_absorption"),
        concentration=_section(ConcentrationTemplate, raw.get("concentration"), "concentration"),
        svi=_section(SVITemplate, raw.get("svi"), "svi"),
        large_trades=_section(LargeTradesTemplate, raw.get("large_trades"), "large_trades"),
        heatmap=_section(HeatmapTemplate, raw.get("heatmap"), "heatmap"),
        volume_profile=_section(VolumeProfileTemplate, raw.get("volume_profile"), "volume_profile"),
        uoa=_section(UOATemplate, raw.get("uoa"), "uoa"),
        options_policy=_section(OptionsPolicyTemplate, raw.get("options_policy"), "options_policy"),
        options_engine=_section(OptionsEngineTemplate, raw.get("options_engine"), "options_engine"),
        cob=_section(CobTemplate, raw.get("cob"), "cob"),
        tier=_section(TierTemplate, raw.get("tier"), "tier"),
        price_regime=_price_regime(raw.get("price_regime")),
        vol_regime=_vol_regime(raw.get("vol_regime")),
        reward_floors=_section(RewardFloorsTemplate, raw.get("reward_floors"), "reward_floors"),
        bias_tracker=_section(BiasTrackerTemplate, raw.get("bias_tracker"), "bias_tracker"),
        ai=_ai(raw.get("ai")),
        cross_context=_section(CrossContextTemplate, raw.get("cross_context"), "cross_context"),
        episodes=_section(EpisodesTemplate, raw.get("episodes"), "episodes"),
    )


def template_path_by_product() -> dict[str, Path]:
    """``product_id`` → template path, read from the shipped session profiles.

    The profiles are the only place that says which template a product runs on,
    so this reads them rather than restating the mapping. Cheap enough to do per
    call (three small YAML files) and deliberately uncached, so a profile edit is
    visible without a restart, the way every other profile read here behaves.
    """
    from .profiles import PROFILES_DIR, load_profile, resolve_path

    found: dict[str, Path] = {}
    for path in sorted(PROFILES_DIR.glob("*.yaml")):
        instance = load_profile(path).instance
        product = instance.product.upper()
        if product in found:
            raise ValueError(
                f"two profiles declare product {product}: {found[product]} and "
                f"{path}. A product's default template must be unambiguous — name "
                f"the one you want with BOOKSMART_PROFILE."
            )
        found[product] = resolve_path(instance.template)
    return found


def load_product_template(spec) -> AnalysisTemplate:
    """Load the template this product actually runs on.

    The active profile wins when it is for this product, because that is the file
    ``main.py`` builds the runtime from. Otherwise the shipped profile declaring
    this product supplies it.

    This used to resolve ``<product_id>-default.yaml`` unconditionally, a WP2-era
    default the WP3 profile system never superseded. For GC the two agree, since
    GC's profile names ``gc-default.yaml``; for ES and NQ they do not, and the
    difference is silent because the only consumer is the prompt builder's own
    fallback. A template value could therefore be correct in the code and wrong in
    the prompt describing it, which is how the SVI regime gate came to be stated
    to the ES and NQ specialists as gold's number.
    """
    from .profiles import ProfileError, load_profile_from_env, resolve_path

    product = spec.product_id.upper()
    try:
        instance = load_profile_from_env().instance
    except ProfileError:
        pass
    else:
        if instance.product.upper() == product:
            return load_template(resolve_path(instance.template))

    paths = template_path_by_product()
    if product not in paths:
        raise ValueError(
            f"no session profile declares product {product}; cannot resolve its "
            f"analysis template. Add a profile for it under config/profiles/."
        )
    return load_template(paths[product])


# ── Mutators (module-level state, mutated IN PLACE — R3 binding safety) ───────


def configure_price_regime(template: AnalysisTemplate) -> None:
    """Overwrite ``PRICE_REGIME_THRESHOLDS`` in place from the template.

    Mutated in place (``clear()``/``update()``) so importers that read the dict
    by reference (``delta/price_regime.py``) see the configured ladder.
    """
    if template.price_regime is None:
        return
    from ..indicators.delta.price_regime import PRICE_REGIME_THRESHOLDS

    PRICE_REGIME_THRESHOLDS.clear()
    PRICE_REGIME_THRESHOLDS.update(
        {window: dict(ladder) for window, ladder in template.price_regime.items()}
    )


def configure_vol_regime(template: AnalysisTemplate) -> None:
    """Overwrite ``VOL_REGIME_THRESHOLDS`` in place from the template.

    Mutated in place (``clear()``/``update()``) so importers that read the dict
    by reference (``delta/vol_regime.py``) see the configured ladder.
    """
    if template.vol_regime is None:
        return
    from ..indicators.delta.vol_regime import VOL_REGIME_THRESHOLDS

    VOL_REGIME_THRESHOLDS.clear()
    VOL_REGIME_THRESHOLDS.update(
        {window: dict(ladder) for window, ladder in template.vol_regime.items()}
    )


def configure_reward_floors(template: AnalysisTemplate) -> None:
    """Install the reward-floor section, which carries two kinds of floor.

    The two dicts are Axis-R's p95 payoff floors and are mutated IN PLACE,
    because importers hold a reference to them. ``directional_30m`` is the
    header badge's threshold and is a scalar, so it can only be REBOUND, and a
    rebind does not reach an importer that took a copy. Nothing outside
    ``indicators/delta/reward.py`` names that value for exactly that reason;
    the module reads its own global at call time (D-B1, D386).
    """
    rf = template.reward_floors
    if rf is None:
        return
    from ..indicators.delta import reward

    if rf.delta is not None:
        reward.REWARD_DELTA_FLOOR.clear()
        reward.REWARD_DELTA_FLOOR.update(rf.delta)
    if rf.returns_points is not None:
        reward.REWARD_RETURNS_FLOOR_POINTS.clear()
        reward.REWARD_RETURNS_FLOOR_POINTS.update(rf.returns_points)
    if rf.directional_30m is not None:
        reward.DIRECTIONAL_DELTA_FLOOR_30M = rf.directional_30m


def configure_bias_tracker(template: AnalysisTemplate) -> None:
    """Recompute the bias-tracker price tolerance from the template.

    ``_TICK_SIZE`` is spec-derived (WP1d); the template carries the tolerance in
    *ticks*. Both the module global AND ``_near``'s default argument are rebound
    (``_near`` binds its ``tol`` default at import — a plain rebind of the global
    would not reach it; R3 binding trap).
    """
    bt = template.bias_tracker
    if bt is None or bt.price_tolerance_ticks is None:
        return
    from ..signals import bias_tracker

    bias_tracker._PRICE_TOLERANCE = bt.price_tolerance_ticks * bias_tracker._TICK_SIZE
    bias_tracker._near.__defaults__ = (bias_tracker._PRICE_TOLERANCE,)


# ── Defaults-audit log (visible inheritance — the gold-tuned-defaults trap) ───

# Each entry: (template attribute name, its section dataclass). Sections whose
# omitted keys resolve to a config dataclass default are audited so the operator
# SEES which gold-tuned defaults are in effect because the template omitted them.
_AUDITED_SECTIONS: tuple[tuple[str, type], ...] = (
    ("absorption", AbsorptionTemplate),
    ("flow_absorption", FlowAbsorptionTemplate),
    ("concentration", ConcentrationTemplate),
    ("svi", SVITemplate),
    ("large_trades", LargeTradesTemplate),
    ("heatmap", HeatmapTemplate),
    ("volume_profile", VolumeProfileTemplate),
    ("uoa", UOATemplate),
    ("options_policy", OptionsPolicyTemplate),
    ("options_engine", OptionsEngineTemplate),
    ("cob", CobTemplate),
    ("tier", TierTemplate),
)


def template_defaults_audit(template: AnalysisTemplate) -> list[str]:
    """One line per section listing the template-OMITTED fields (→ dataclass
    defaults). Makes silent inheritance visible (plan §WP2 decision 12)."""
    lines: list[str] = []
    for name, cls in _AUDITED_SECTIONS:
        section = getattr(template, name)
        if section is None:
            omitted = sorted(f.name for f in fields(cls))
        else:
            omitted = sorted(f.name for f in fields(cls) if getattr(section, f.name) is None)
        if omitted:
            lines.append(f"template.{name}: {len(omitted)} field(s) → dataclass defaults: {omitted}")
    return lines


def apply_template(template: AnalysisTemplate, *, logger: logging.Logger | None = None) -> None:
    """Apply the module-level mutators and emit the startup defaults-audit log.

    The five merge factories, ``flow_absorption``, the ``concentration`` sites,
    and the brief titles are template-fed at their call sites (they take the
    template directly); this function owns the module-state mutators + audit log.
    """
    configure_price_regime(template)
    configure_vol_regime(template)
    configure_reward_floors(template)
    configure_bias_tracker(template)

    log = logger or logging.getLogger(__name__)
    for line in template_defaults_audit(template):
        log.info("analysis_template.defaults_audit: %s", line)

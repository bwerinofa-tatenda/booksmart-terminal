"""WP0 — golden config snapshot (byte-stable regression guard for GC config).

This test serializes a normalized, sorted-key dict of every GC config *surface*
and compares it to a WRITE-ONCE fixture ``tests/fixtures/golden_config_gc.json``.
The fixture is generated on first run and MUST NEVER CHANGE thereafter: any later
diff is a stop-on-contradiction (a GC config value moved undocumented). See
``tasks/reconciled-plan.md`` §2.2 / §2.4 / §6 (WP0).

AUTHORIZED MOVES (the "documented" half of that rule — append, never rewrite):
  1. 2026-07-29, ``load_large_trade_config.followthrough_5m_threshold`` 500 → 250
     (#120 / D130, operator-approved). The old value was unreachable, not strict:
     0 of 1,046 real alert-anchored 300 s windows over 10 days cleared it on any
     product, because the bar was set at 5× the 1 m bar (linear in window length)
     while the NET quantity it gates grows only ~1.4× from 60 s to 300 s. 250 is
     the measured p99 (239) of that distribution. The dataclass default and
     ``gc-default.yaml`` moved with it — this fixture pins all three equal, so
     they can only move together. Reachability is pinned by
     ``test_large_trade_alerts.py::test_followthrough_5m_bar_is_measured_not_5x_the_1m_bar``.
  2. 2026-08-05, ``VolumeProfileConfig.min_occupied_bins`` ADDED at 8
     (operator-approved, ``tasks/va-trigger-state-2026-08-05.md``). A new field,
     not a moved value: nothing already in the fixture changed. It is the
     participation floor under the settled value area. ``compute_value_area``
     expands from the POC across OCCUPIED bins, so with K of them the 70%
     boundary can take at most K distinct values, and below the floor
     ``get_state`` publishes ``None`` instead of a number no consumer can read as
     provisional. 8 is the GC value; ES is 5 and NQ is 6, in their own templates,
     because the bin grid is per product (ES 4.00, GC 2.00, NQ 15.00). The
     dataclass default and ``gc-default.yaml`` carry the same 8, and this
     fixture pins the two equal so they can only move together. The floor is
     pinned by
     ``test_volume_profile_tracker.py::test_get_state_gates_the_estimates_below_the_occupied_bin_floor``
     and the per-product values by
     ``test_volume_profile_tracker.py::test_each_product_template_resolves_its_own_floor``.
  3. 2026-08-10, ``load_svi_config.ema_enabled`` false → true (T8, operator-queued,
     ``tasks/todo.md`` T8 / decision D-T8). A moved value, and the one field where
     the "they can only move together" clause did the deciding rather than merely
     describing. ``signed_pressure_ema`` was NULL on 1,503 of 1,503 buckets across
     all three products over seven days: the flag has been False since the field
     was introduced, so the panel value was never low, it had never once been
     computed. Three tests read this key on two different renders — the
     clean-defaults render below calls ``load_svi_config()`` with no template and
     gets the dataclass default, while ``test_analysis_template.py:213`` and
     ``test_session_profile.py:302`` call it with the resolved GC template — and
     one fixture key cannot hold two answers. Enabling on the GC template alone
     would therefore have made this fixture unsatisfiable, which is why the
     dataclass default moved instead and no config surface was added. ``ema_span``
     does not move: it is 12, which is what clears ``__post_init__``'s ``>= 2``
     requirement once the flag is on. The default and the guard are pinned by
     ``test_svi.py::TestSVIConfig::test_default_ema_is_on_with_a_legal_span`` and
     ``::test_ema_span_guard_binds_only_when_the_ema_is_on``, and the resolved
     per-product value by
     ``test_svi.py::TestSVITracker::test_each_product_template_resolves_a_live_pressure_ema``.
  4. 2026-08-13, the OIC provider REMOVED (D217, operator-ruled). Six keys leave
     both ``options_config`` and ``options_engine_config`` (``region_id``,
     ``stock_id``, ``schedule_start_utc``, ``schedule_end_utc``, and via the
     exclusion lists ``oic_user_id``/``bearer_token``), and ``symbol`` moves
     ``"GLD"`` → ``""``. This is a deletion, not a moved value: OIC was the
     iVolatility provider using GLD as a gold proxy, and every one of those keys
     existed only to configure it. ``symbol`` survives because it is the
     options-analytics label; its default was the OIC proxy symbol, and blank now
     means "use the product default", which ``main.py`` resolves from the active
     arm. ``fetch_interval_min`` survives too (CBOE polls on it) and stays
     excluded. The two secret-shaped OIC fields were never IN the fixture, so
     dropping them from ``_OPTIONS_EXCLUDE``/``_ENGINE_EXCLUDE`` changes no key.
     Removal is pinned by
     ``test_options_provider_scheduling.py::TestArmCompatibilityGuard`` (boot
     guard), ``test_config_env_aliases.py::test_oic_credential_env_names_bind_nothing``
     and ``::test_options_provider_enum_rejects_oic`` (config), and
     ``test_wp10_review_fixes.py::test_gld_is_no_longer_a_default_sentinel``
     (the label default).
  5. 2026-08-18, ``VolumeProfileConfig.cluster_ticks`` ADDED at ``None`` (D267,
     operator standing instruction, ``tasks/vp-bin-granularity.md``). A new field
     at its ABSENT value, so nothing already in the fixture changed and no GC
     config value moved: ``None`` means the profile borrows the liquidity
     heatmap's key-level clustering grid, which is how the bin width has been
     derived for the whole of this indicator's life. The field exists so the
     display grid can be refined without dragging the key-level bucket, the
     specialist co-location grid and the heatmap's own clustering with it, and so
     a bucket width typed into the Telegram key-levels thread stops clearing the
     profile mid-session. GC's template does not name a count in the same commit,
     which is why both the clean-defaults render and the resolved-GC render read
     ``null`` here; D268 moves it to 10, and that is a separate authorized move
     when it lands. Resolution is pinned by
     ``test_volume_profile_tracker.py::test_vp_cluster_ticks_wins_over_the_heatmap_grid``
     and ``::test_vp_falls_back_to_the_heatmap_grid_when_it_names_no_count``, and
     the runtime guard by
     ``test_liquidity_indicator.py::TestClusterTicksDoesNotRebinAnOwnedProfile``.
  6. 2026-08-18, ``VolumeProfileConfig.cluster_ticks`` ``None`` → 10 AND
     ``min_occupied_bins`` 8 → 16 (D268, operator ask of 2026-08-17: "at least
     three times finer on NQ, ES to match, GC to be checked"). Two moved values
     in one entry because they are one decision: the first refines the grid and
     the second keeps the participation floor biting at the same RANGE, since it
     counts bins. In ticks the product is unchanged at 160, and the tracker suite
     pins that invariant on all three products rather than on GC alone.
     Measured from ``public.volume_profile_snapshots`` over 30 days, sessions
     above 1,000 contracts: GC drew 38.4 bars an average session, NQ 26.9 and ES
     16.8, so ES was the COARSEST product and the plan's premise that NQ was the
     worst is refuted by its own data. The three widths land near 80 bars each:
     GC 20 → 10 ticks ($1.00), ES 16 → 4 (1.00 pt), NQ 60 → 20 (5.00 pts). The
     heatmap's own ``cluster_ticks`` does NOT move, and that is the point of D267
     having split them: it is also the key-level bucket width, the specialist
     co-location grid and the construction ``level_grid_ticks``.
     ``min_occupied_bins`` is ES 20, GC 16, NQ 18 in their own templates. The
     dataclass default moves with ``gc-default.yaml`` for the reason authorized
     move 3 gives: this fixture renders the config twice, clean and
     template-resolved, and one key cannot hold two answers. Pinned by
     ``test_volume_profile_tracker.py::test_each_product_template_resolves_its_own_bin_width``,
     ``::test_the_floor_binds_at_the_range_it_bound_at_before_the_refinement``
     and ``::test_the_dataclass_defaults_are_still_gcs_own_values``.
  7. 2026-08-25, ``AbsorptionConfig.break_band_ticks`` 5.0 → 40.0 AND
     ``hold_band_ticks`` 3.0 → 6.0 (D399, closing council finding O7). The values
     themselves are D392's and did not move here: ``gc-default.yaml`` has shipped
     40 and 6 since ``9d3315c4``, re-derived from tape as p90 of the anchor
     excursion and p25 of the final displacement, each scaled to the detector's
     45 s confirmation window. What moved is the DATACLASS, which D392 left
     behind, so the two renders below disagreed on one key. D396 absorbed that by
     excluding both bands from the byte-equivalence gates through a shared
     conftest fixture; this entry removes the exclusion by fixing its cause, and
     the fixture and its ``_GC_RETUNED_BANDS`` constant are deleted with it.
     ⚠️ This is NOT the re-baseline D396 refused. Re-baselining means moving the
     fixture to agree with a shipped value and leaving the source alone, which is
     the gate measuring itself; here the source of truth moves first and the
     fixture follows, which is what authorized moves 3 and 6 both describe. The
     pre-move WP0 values of 5.0 and 3.0 were an ATR fraction and are recorded
     here, since nothing else keeps them once the exclusion is gone.
     Pinned by
     ``test_absorption_detector.py::test_the_dataclass_bands_are_still_gcs_own_values``
     and ``::test_each_product_template_resolves_its_own_displacement_bands``.

Scope (grep-confirmed against current code, buysell/killzones removed):
  - The 5 ``load_*_config()`` factory outputs (there is NO ``load_buysell_config``).
  - ``load_bars_config`` / ``BarsSettings`` (env-only, ``BARS_`` prefix).
  - Bare ``FlowAbsorptionConfig()`` (constructed at ``main.py`` FlowAbsorption wiring).
  - The 2 ``ConcentrationConfig`` sites in ``large_trades/tracker.py`` (the
    ``detection_manager.py`` site was deleted with buysell — only 2 remain).
  - GC indicator configs: ``HeatmapConfig``, ``TierConfig``, ``CobConfig``
    (+ its ``heatmap.py`` derivation site), ``VolumeProfileConfig`` (the GC
    values are now the dataclass field defaults — the ``for_gold`` presets were
    retired in WP2).
  - ``CALIBRATED_UOA_CONFIG`` + the ADV seeds.
  - ``OptionsConfig`` + ``RithmicOptionsConfig`` (see EXCLUSIONS below).
  - Module tunables: ``PRICE_REGIME_THRESHOLDS``, ``REWARD_DELTA_FLOOR`` /
    ``REWARD_RETURNS_FLOOR_POINTS``, bias-tracker ``_TICK_SIZE`` / ``_PRICE_TOLERANCE``.
  - ``TelegramConfig`` group id + the 15 thread ids (NOT the token; NO buysell thread).
  - The two brief-title literals (source/signature asserted).

Additions from the ``rg "class \\w+(Config|Settings)" src/booksmart`` sweep
(deliverable #2 — classes not in the explicit enumeration, all delta-free and
deterministic under clean env): ``WebSocketAuthConfig``, ``AIConfig``,
``OptionsEngineConfig``, ``RateLimitConfig``, ``NatsFeedConfig``.

Deliberately EXCLUDED from the sweep (documented, NOT silently skipped):
  - Root ``Settings`` (``config.py``): its ``retention_*`` fields are the WP5
    intentional delta (§5.5) and it carries machine-specific ``data_root`` + a DB
    credential default — including it would violate the write-once invariant.
  - ``SyntheticConfig``: ``base_price=2350.0`` is the Δ2 target (WP6) and its
    ``instrument`` field is date-dependent (``default_factory=get_active_instrument``).
    Covered by the Δ2 spec unit test instead.
  - The ``*Settings`` env-overlay classes (``LargeTradeSettings`` … ) are covered
    by their ``load_*_config`` factory outputs (clean env ⇒ all-None overlay).
  - ``OptionsProviderError`` is an exception class, not a config.

FIXTURE EXCLUSIONS (§2.4 — values covered by dedicated later-WP unit tests):
  - secret-shaped fields (credentials, tokens, api keys, passphrases);
  - ``fetch_interval_min`` (template pins 30; dataclass defaults 20 — WP2 test);
  - ``options_underlying_contract`` (Δ1, WP1c frozen-clock + env-override tests).
"""

from __future__ import annotations

import dataclasses
import inspect
import json
import os
from enum import Enum
from pathlib import Path

import pytest

# ── Serialization ───────────────────────────────────────────────────────────

_FIXTURE = Path(__file__).parent / "fixtures" / "golden_config_gc.json"

# Env prefixes scrubbed for the clean-defaults render. Covers every Settings
# env_prefix PLUS the bare AliasChoices names non-excluded fields read (e.g.
# ``alibaba_base_url`` ← DASHSCOPE_BASE_URL / ALIBABA_BASE_URL).
_SCRUB_PREFIXES = (
    "TELEGRAM_", "RITHMIC_", "OPTIONS_", "BOOKSMART_",
    "BARS_", "AI_", "CBOE_", "NATS_", "WS_AUTH_", "LARGE_TRADE_", "HEATMAP_",
    "ABSORPTION_", "SVI_", "VOLUME_PROFILE_", "ANTHROPIC_", "DEEPSEEK_",
    "GROK_", "GEMINI_", "OPENROUTER_", "ALIBABA_", "DASHSCOPE_",
)


def _json_default(obj):
    if isinstance(obj, Enum):
        return obj.value
    raise TypeError(f"non-serializable config value: {type(obj)!r}")


def _normalize(obj, *, exclude: tuple[str, ...] = ()) -> dict:
    """Reduce a config object to a plain, JSON-native dict minus excluded keys."""
    from pydantic_settings import BaseSettings

    if isinstance(obj, BaseSettings):
        d = obj.model_dump(mode="json")
    elif dataclasses.is_dataclass(obj) and not isinstance(obj, type):
        d = dataclasses.asdict(obj)
    else:
        raise TypeError(f"_normalize expects a config instance, got {type(obj)!r}")
    for key in exclude:
        d.pop(key, None)
    return d


def _scrub_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for key in list(os.environ):
        if key.startswith(_SCRUB_PREFIXES):
            monkeypatch.delenv(key, raising=False)


def _build_snapshot() -> dict:
    """Construct every GC config surface and return the normalized snapshot dict.

    MUST be called under a clean, prefix-scrubbed, tmp-cwd environment so the
    result is the pure default (spec-parity) serialization.
    """
    from booksmart.config import (
        AIConfig,
        OptionsConfig,
        TelegramConfig,
        WebSocketAuthConfig,
        load_absorption_config,
        load_heatmap_config,
        load_large_trade_config,
        load_svi_config,
        load_volume_profile_config,
    )
    from booksmart.feeds.bars.config import load_bars_config
    from booksmart.feeds.nats_feed import NatsFeedConfig
    from booksmart.indicators.absorption.config import FlowAbsorptionConfig
    from booksmart.indicators.concentration import ConcentrationConfig
    from booksmart.indicators.delta.price_regime import PRICE_REGIME_THRESHOLDS
    from booksmart.indicators.delta.reward import (
        REWARD_DELTA_FLOOR,
        REWARD_RETURNS_FLOOR_POINTS,
    )
    from booksmart.indicators.delta.vol_regime import VOL_REGIME_THRESHOLDS
    from booksmart.indicators.liquidity.cob import CobConfig
    from booksmart.indicators.liquidity.config import HeatmapConfig
    from booksmart.indicators.liquidity.tiering import TierConfig
    from booksmart.indicators.volume_profile.config import VolumeProfileConfig
    from booksmart.options.config import OptionsEngineConfig
    from booksmart.options.feeds.config import RithmicOptionsConfig
    from booksmart.options.uoa.calibration import CALIBRATED_UOA_CONFIG
    from booksmart.options.uoa.config import (
        FUTURES_ADV_SEED,
        OPTIONS_ADV_SEED_PER_STRIKE,
    )
    from booksmart.options.uoa.signal_provider import RateLimitConfig
    from booksmart.signals.bias_tracker import _PRICE_TOLERANCE, _TICK_SIZE
    from booksmart.telegram.formatters import format_brief_message

    # Secret-shaped + intentional-delta field exclusions (§2.4).
    _OPTIONS_EXCLUDE = ("fetch_interval_min",)
    _RITHMIC_EXCLUDE = ("user", "password", "options_underlying_contract")
    _AI_EXCLUDE = ("anthropic_api_key", "deepseek_api_key", "grok_api_key",
                   "gemini_api_key", "openrouter_api_key", "alibaba_api_key")
    _WS_EXCLUDE = ("passphrase_hash", "secret")
    _ENGINE_EXCLUDE = ("fetch_interval_min",)

    gc_heatmap = HeatmapConfig()
    # heatmap.py CobConfig construction site: block_min_size + verified_band_dollars
    # threaded from the live (GC) HeatmapConfig.
    cob_heatmap_site = CobConfig(
        block_min_size=gc_heatmap.block_min_size,
        verified_band_dollars=gc_heatmap.verified_band_dollars,
    )

    snapshot: dict = {
        # ── The 5 merge factories (NO load_buysell_config) ──────────────────
        "load_large_trade_config": _normalize(load_large_trade_config()),
        "load_heatmap_config": _normalize(load_heatmap_config()),
        "load_absorption_config": _normalize(load_absorption_config()),
        "load_svi_config": _normalize(load_svi_config()),
        "load_volume_profile_config": _normalize(load_volume_profile_config()),
        # ── Bars (env-only, NEW) ────────────────────────────────────────────
        "load_bars_config": _normalize(load_bars_config()),
        # ── Bare FlowAbsorptionConfig() (main.py FlowAbsorption wiring) ──────
        "flow_absorption_config_bare": _normalize(FlowAbsorptionConfig()),
        # ── The 2 ConcentrationConfig sites (tracker.py :55, :88) ───────────
        "concentration_config_tracker_site_1": _normalize(
            ConcentrationConfig(price_anchor="last", close_on_opposite=False)
        ),
        "concentration_config_tracker_site_2": _normalize(
            ConcentrationConfig(price_anchor="last", close_on_opposite=False)
        ),
        # ── GC indicator configs ────────────────────────────────────────────
        "heatmap_config_gc": _normalize(gc_heatmap),
        "tier_config_default": _normalize(TierConfig()),
        "cob_config_default": _normalize(CobConfig()),
        "cob_config_heatmap_gc_site": _normalize(cob_heatmap_site),
        "volume_profile_config_gc": _normalize(VolumeProfileConfig()),
        # ── UOA calibration + ADV seeds ─────────────────────────────────────
        "calibrated_uoa_config": _normalize(CALIBRATED_UOA_CONFIG),
        "gc_futures_adv_seed": FUTURES_ADV_SEED,
        "gc_options_adv_seed_per_strike": OPTIONS_ADV_SEED_PER_STRIKE,
        # ── Options (secrets + fetch_interval_min + Δ1 excluded) ────────────
        "options_config": _normalize(OptionsConfig(), exclude=_OPTIONS_EXCLUDE),
        "rithmic_options_config": _normalize(
            RithmicOptionsConfig(), exclude=_RITHMIC_EXCLUDE
        ),
        # ── Module tunables ─────────────────────────────────────────────────
        "price_regime_thresholds": PRICE_REGIME_THRESHOLDS,
        "vol_regime_thresholds": VOL_REGIME_THRESHOLDS,
        "reward_delta_floor": REWARD_DELTA_FLOOR,
        "reward_returns_floor_points": REWARD_RETURNS_FLOOR_POINTS,
        "bias_tracker_tick_size": _TICK_SIZE,
        "bias_tracker_price_tolerance": _PRICE_TOLERANCE,
        # ── Telegram (group id + 15 threads, NO token, NO buysell thread) ───
        "telegram_config": _normalize(TelegramConfig(), exclude=("bot_token",)),
        # ── Brief-title literals ────────────────────────────────────────────
        "brief_title_market": inspect.signature(
            format_brief_message
        ).parameters["title"].default,
        "brief_title_daily": "GOLD DAILY BRIEF",
        # ── Additions from the rg sweep (deliverable #2) ────────────────────
        "websocket_auth_config": _normalize(
            WebSocketAuthConfig(), exclude=_WS_EXCLUDE
        ),
        "ai_config": _normalize(AIConfig(), exclude=_AI_EXCLUDE),
        "options_engine_config": _normalize(
            OptionsEngineConfig(), exclude=_ENGINE_EXCLUDE
        ),
        "rate_limit_config": _normalize(RateLimitConfig()),
        "nats_feed_config": _normalize(NatsFeedConfig()),
    }
    return snapshot


def _serialize(snapshot: dict) -> str:
    return json.dumps(snapshot, sort_keys=True, indent=2, default=_json_default) + "\n"


# ── Tests ───────────────────────────────────────────────────────────────────


def test_telegram_config_has_exactly_15_threads_and_no_buysell(monkeypatch, tmp_path):
    """Guard the buysell removal: 15 thread ids, group id, NO token, NO buysell."""
    monkeypatch.chdir(tmp_path)
    _scrub_env(monkeypatch)
    from booksmart.config import TelegramConfig

    dumped = _normalize(TelegramConfig(), exclude=("bot_token",))
    thread_ids = [k for k in dumped if k.endswith("_thread_id")]
    assert len(thread_ids) == 15, thread_ids
    assert "buysell" not in " ".join(dumped).lower()
    # Empty by design, not an oversight: a hardcoded group here misdelivered the
    # watchdog's alerts to the retired supergroup for ~2.1h on 2026-07-20 when a
    # stale env_file dropped TELEGRAM_GROUP_ID. Fail closed instead.
    assert dumped["group_id"] == ""
    assert "bot_token" not in dumped


def test_brief_titles_present_in_source(monkeypatch, tmp_path):
    """The two brief titles are template-fed (WP2); gc-default.yaml is the source.

    The market-brief formatter keeps its byte-stable default ("GOLD MARKET BRIEF")
    so an un-titled call is unchanged; the titles now flow from the template.
    """
    monkeypatch.chdir(tmp_path)
    _scrub_env(monkeypatch)
    from booksmart.products.templates import TEMPLATES_DIR, load_template
    from booksmart.telegram.formatters import format_brief_message

    assert (
        inspect.signature(format_brief_message).parameters["title"].default
        == "GOLD MARKET BRIEF"
    )
    tmpl = load_template(TEMPLATES_DIR / "gc-default.yaml")
    assert tmpl.ai.brief_title == "GOLD MARKET BRIEF"
    assert tmpl.ai.daily_brief_title == "GOLD DAILY BRIEF"


def test_golden_config_snapshot_clean_defaults(monkeypatch, tmp_path):
    """Clean-defaults render is byte-stable against the write-once fixture.

    ``monkeypatch.chdir(tmp_path)`` makes ``BaseSettings(env_file=".env")`` find
    nothing; ``_scrub_env`` removes every relevant env prefix on top of the
    autouse ``_isolate_environ`` fixture. The fixture is generated on first run
    and asserted byte-identical thereafter.
    """
    monkeypatch.chdir(tmp_path)
    _scrub_env(monkeypatch)

    text = _serialize(_build_snapshot())

    if not _FIXTURE.exists():
        _FIXTURE.parent.mkdir(parents=True, exist_ok=True)
        _FIXTURE.write_text(text, encoding="utf-8")

    expected = _FIXTURE.read_text(encoding="utf-8")
    assert text == expected, (
        "Golden config snapshot drifted from tests/fixtures/golden_config_gc.json. "
        "This fixture is WRITE-ONCE (WP0) — a diff means a GC config value moved. "
        "STOP and reconcile; do NOT regenerate the fixture."
    )


def test_golden_config_snapshot_env_overrides(monkeypatch, tmp_path):
    """Representative env overrides across prefixes flow through (locks precedence)."""
    monkeypatch.chdir(tmp_path)
    _scrub_env(monkeypatch)

    monkeypatch.setenv("BARS_LOOKBACK_HOURS", "25")
    monkeypatch.setenv("TELEGRAM_GROUP_ID", "-100999000")
    monkeypatch.setenv("LARGE_TRADE_THRESHOLD_CONTRACTS", "999")
    monkeypatch.setenv("OPTIONS_SPOT_STALE_SECONDS", "123.5")
    monkeypatch.setenv("HEATMAP_MARKER_THRESHOLD", "77")
    monkeypatch.setenv("AI_SPECIALIST_CONCURRENCY", "4")

    from booksmart.config import (
        AIConfig,
        OptionsConfig,
        TelegramConfig,
        load_heatmap_config,
        load_large_trade_config,
    )
    from booksmart.feeds.bars.config import load_bars_config

    assert load_bars_config().lookback_hours == 25
    assert TelegramConfig().group_id == "-100999000"
    assert load_large_trade_config().threshold_contracts == 999
    assert OptionsConfig().spot_stale_seconds == 123.5
    assert load_heatmap_config().marker_threshold == 77
    assert AIConfig().specialist_concurrency == 4

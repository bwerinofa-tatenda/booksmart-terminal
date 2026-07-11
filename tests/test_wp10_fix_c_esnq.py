"""WP10 FIX-C — ES/NQ-correctness proofs (the gate the per-WP gates lacked).

Each test proves a FIX-C consumer resolves the ES/NQ value rather than silently
inheriting GC, while GC stays byte-identical. Covers the council fixes:

* #10 features.news:"off" selects NewsStoreReader (nq-draft) — a no-fetch,
  no-broadcast store reader — while the broadcast product (GC/ES) keeps the
  in-process EconomicCalendar fetch/broadcast path.
* #11 the specialist co-location grid = heatmap.cluster_ticks × spec.tick_size
  (GC $2.0 byte-identical; ES $4.0; NQ $15.0 — the council's "2pts not 4/15"),
  threaded through the runtime, the fusion panel, and the level-join adapters.
* #13 the decision-relevance macro note + the market-open string render the
  ACTIVE root_symbol (GC ⇒ "GC", byte-identical) rather than a hardcoded "GC".

The Juneteenth #11-adjacent holiday case (equity third-Friday roll-back) is
covered separately in tests/test_equity_index_calendar.py.
"""

from __future__ import annotations

import time
from types import SimpleNamespace

import pytest

from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.ai.specialists.adapters import _within_grid
from booksmart.ai.specialists.contract import Finding
from booksmart.ai.specialists.fusion import fuse_panel, fuse_shared_level
from booksmart.ai.specialists.runtime import SpecialistPanel, SpecialistRuntime
from booksmart.config import load_heatmap_config
from booksmart.products import get_product, load_profile
from booksmart.products.templates import load_template
from booksmart.telegram.formatters import format_market_open

_GC_T = "config/templates/gc-default.yaml"
_ES_T = "config/templates/es-draft.yaml"
_NQ_T = "config/templates/nq-draft.yaml"

_GC_P = "config/profiles/gc.yaml"
_ES_P = "config/profiles/es-draft.yaml"
_NQ_P = "config/profiles/nq-draft.yaml"

# Minimal ai_config for a bare SpecialistRuntime (orchestrator unused here — the
# runtime only stores level_grid + provider/model, never generates a panel).
_AI_CFG = SimpleNamespace(
    specialist_provider="claude",
    specialist_model="model",
    specialist_reasoning_effort="low",
    specialist_timeout_seconds=30.0,
)


def _f(key, bias, state, *, primary_level=None, degraded=False):
    """A minimal parsed Finding (mirrors tests/ai/test_fusion_alignment.py::_f)."""
    return Finding(
        specialist_key=key,
        bias=bias,
        state=state,
        trajectory="STABLE",
        confidence=0.7,
        one_line="x",
        report=None,
        primary_level=primary_level,
        primary_level_role=None,
        degraded=degraded,
        missing_cross_inputs=(),
        retry_count=0,
        failure_class=None if not degraded else "no_call",
        raw="",
    )


def _panel(findings):
    return SpecialistPanel(findings=findings, generated_at=time.time(), cycle_id="c1")


# ── #11 co-location grid = cluster_ticks × tick_size, threaded into the runtime ─
@pytest.mark.parametrize(
    "template,root,cluster_ticks,tick,grid",
    [
        (_GC_T, "GC", 20, 0.10, 2.0),   # GC 20 × 0.10 = $2.0 (byte-identical)
        (_ES_T, "ES", 16, 0.25, 4.0),   # ES 16 × 0.25 = $4.0
        (_NQ_T, "NQ", 60, 0.25, 15.0),  # NQ 60 × 0.25 = $15.0
    ],
)
def test_colocation_grid_is_cluster_ticks_times_tick(
    template, root, cluster_ticks, tick, grid
):
    """The runtime grid is the product's heatmap bin width, not GC's $2 pin."""
    spec = get_product(root)
    hcfg = load_heatmap_config(load_template(template), tick_size=spec.tick_size)
    assert hcfg.cluster_ticks == cluster_ticks
    assert spec.tick_size == tick
    computed = hcfg.cluster_ticks * spec.tick_size  # main.py's construction expr
    assert computed == pytest.approx(grid)
    runtime = SpecialistRuntime(None, _AI_CFG, level_grid=computed)
    assert runtime._level_grid == pytest.approx(grid)


def test_specialist_runtime_default_grid_is_gc_two():
    """A bare runtime (tests/tooling) keeps GC's $2.0 grid → byte-identical."""
    assert SpecialistRuntime(None, _AI_CFG)._level_grid == 2.0


def test_fuse_shared_level_honors_per_product_grid():
    """VP+book 3.0 apart, same LONG bias: the 1.5 confluence bonus only surfaces
    once the grid is wide enough — GC's $2 suppresses it, ES $4 / NQ $15 keep it."""
    vp = _f("volume_profile", "LONG", "CONTINUATION", primary_level=103.0)
    liq = _f("liquidity", "LONG", "CONTINUATION", primary_level=100.0)  # 3.0 apart
    # GC $2 grid (and the default) — 3.0 > 2.0 → no bonus (byte-identical).
    assert fuse_shared_level(vp, liq, grid=2.0) == 1.0
    assert fuse_shared_level(vp, liq) == 1.0
    # ES $4 / NQ $15 grids — 3.0 within → the 1.5 confluence bonus applies.
    assert fuse_shared_level(vp, liq, grid=4.0) == 1.5
    assert fuse_shared_level(vp, liq, grid=15.0) == 1.5


def test_fuse_panel_threads_level_grid():
    """fuse_panel(level_grid=...) forwards the grid to fuse_shared_level, so the
    co-located VP dimension carries 1.0 on GC's grid and 1.5 on the ES grid."""
    findings = {
        "svi": _f("svi", "LONG", "TRENDING_LONG"),
        "cumulative_delta": _f("cumulative_delta", "LONG", "TRENDING"),
        "liquidity": _f("liquidity", "LONG", "CONTINUATION", primary_level=100.0),
        "options": _f("options", "LONG", "CONTINUATION"),
        "large_trades": _f("large_trades", "LONG", "CONTINUATION"),
        "volume_profile": _f("volume_profile", "LONG", "CONTINUATION", primary_level=103.0),
    }
    gc_panel = fuse_panel(_panel(findings), level_grid=2.0)
    es_panel = fuse_panel(_panel(findings), level_grid=4.0)
    assert gc_panel.shared_level_weight == 1.0
    assert es_panel.shared_level_weight == 1.5
    # Default (no level_grid) == GC's $2 grid → byte-identical to the GC panel.
    assert fuse_panel(_panel(findings)).shared_level_weight == 1.0


def test_adapter_within_grid_honors_grid():
    """The shared level-join primitive every at-level adapter delegates to (Absorption/
    LargePrint/Liquidity/WallCoincidence) joins on the passed grid, defaulting to $2."""
    # A candidate price 3.0 away from the only target level.
    assert _within_grid(100.0, [103.0]) is False       # default GC $2
    assert _within_grid(100.0, [103.0], 2.0) is False   # GC $2
    assert _within_grid(100.0, [103.0], 4.0) is True    # ES $4
    assert _within_grid(100.0, [103.0], 15.0) is True   # NQ $15


# ── #13 output strings render the active root_symbol (GC byte-identical) ───────
def test_decision_relevance_macro_note_uses_root_symbol():
    """The <decision_relevance> macro-sensitivity note names the active product."""
    ctx = {"calendar": [{"event_name": "CPI", "minutes_until": 15}]}
    gc = PromptBuilder._format_decision_relevance(ctx, root_symbol="GC")
    assert gc == "<decision_relevance>CPI in 15 min — high GC sensitivity</decision_relevance>"
    es = PromptBuilder._format_decision_relevance(ctx, root_symbol="ES")
    assert "high ES sensitivity" in es
    nq = PromptBuilder._format_decision_relevance(ctx, root_symbol="NQ")
    assert "high NQ sensitivity" in nq
    # The unbound/test caller (no root_symbol) degrades to a neutral word.
    assert "high market sensitivity" in PromptBuilder._format_decision_relevance(ctx)


@pytest.mark.parametrize("template,root", [(_GC_T, "GC"), (_ES_T, "ES"), (_NQ_T, "NQ")])
def test_prompt_builder_threads_spec_root_symbol(template, root):
    """The instance PromptBuilder carries the active root_symbol it passes into the
    decision-relevance note (self._spec.root_symbol)."""
    spec = get_product(root)
    pb = PromptBuilder(spec=spec, template=load_template(template))
    assert pb._spec.root_symbol == root
    ctx = {"calendar": [{"event_name": "NFP", "minutes_until": 5}]}
    note = PromptBuilder._format_decision_relevance(ctx, root_symbol=pb._spec.root_symbol)
    assert f"high {root} sensitivity" in note


def test_market_open_broadcast_names_active_product():
    """format_market_open(label) renders the product — GC byte-identical to the old
    hardcoded 'GC futures trading has resumed'."""
    assert "GC futures trading has resumed." in format_market_open("GC").text
    assert "ES futures trading has resumed." in format_market_open("ES").text
    assert "NQ futures trading has resumed." in format_market_open("NQ").text


# ── #10 features.news selects the news implementation ──────────────────────────
# Read-path methods main.py invokes on the active calendar regardless of mode.
_READ_METHODS = (
    "get_upcoming",
    "get_holiday_today",
    "get_holidays_in_range",
    "fetch_breaking_news",
    "get_breaking_news",
    "set_actual_available_callback",
    "daily_refresh",
    "get_unposted_actual_events",
)
# Fetch/broadcast-only methods main.py invokes ONLY on the news_fetch_enabled path;
# an "off" NewsStoreReader lacks them, which is why main gates those call sites.
_BROADCAST_METHODS = (
    "current_week_key",
    "has_weekly_posted",
    "mark_weekly_posted",
    "mark_actual_posted",
    "sweep_actuals_for_day",
)


@pytest.mark.parametrize(
    "profile,news,fetch_enabled",
    [(_GC_P, "broadcast", True), (_ES_P, "broadcast", True), (_NQ_P, "off", False)],
)
def test_features_news_drives_source_selection(profile, news, fetch_enabled):
    """The profile's features.news enum drives main.py's news_fetch_enabled gate."""
    instance = load_profile(profile).instance
    assert instance.features.news == news
    # This is main.py's selection predicate verbatim.
    assert (instance.features.news != "off") is fetch_enabled


async def test_off_selects_store_reader_and_never_fetches():
    """features.news:"off" → NewsStoreReader: a read-only store drop-in whose
    daily_refresh is a no-op (no fetch) and which posts no macro actuals."""
    from booksmart.news.calendar import EconomicCalendar
    from booksmart.news.store import NewsStoreReader

    reader = NewsStoreReader()
    assert not isinstance(reader, EconomicCalendar)
    # It supplies the full read-path drop-in the ContextEngine/ws_server/holiday
    # consumers need.
    for m in _READ_METHODS:
        assert callable(getattr(reader, m)), f"NewsStoreReader missing {m}"
    # It deliberately lacks the fetch/broadcast surface (main gates those for off).
    for m in _BROADCAST_METHODS:
        assert not hasattr(reader, m), f"NewsStoreReader should not expose {m}"
    # No fetch: daily_refresh is an inert no-op and no actuals are ever posted.
    assert await reader.daily_refresh() is None
    assert reader.get_unposted_actual_events() == []


def test_broadcast_source_builds_fetch_broadcast_path():
    """The broadcast product (GC/ES) builds the in-process EconomicCalendar, which
    carries the fetch + weekly/actual broadcast surface main schedules."""
    from booksmart.news.calendar import EconomicCalendar

    cal = EconomicCalendar(state_file=None)
    for m in _READ_METHODS + _BROADCAST_METHODS:
        assert callable(getattr(cal, m)), f"EconomicCalendar missing {m}"

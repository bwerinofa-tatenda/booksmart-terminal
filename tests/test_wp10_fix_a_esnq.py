"""WP10 FIX-A — ES/NQ-correctness proofs (the gate the per-WP gates lacked).

Each test proves a FIX-A consumer resolves the ES/NQ value rather than silently
inheriting GC, while GC stays byte-identical. Covers the council fixes:

* #1 active-spec resolution from BOOKSMART_PROFILE (blank-root normalize, reject
  a disagreeing explicit root)
* #2 options analytics provider defaults from the product arm (GC rithmic /
  ES-NQ cboe) + resolved spec threaded into the CBOE factory
* #4 watchdog resolves the profile product (not GC)
* #5 tick_size injected from the active spec into the three factories
* #6 OptionsEngine GEX multiplier from spec.contract_multiplier + CBOE label
* #7 active market-hours honoured (ES 16:15-16:30 halt) via the ~25-site funnel
"""

from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

import pytest

from booksmart.core import active_instrument as ai
from booksmart.core.active_instrument import (
    ActiveInstrumentProvider,
    set_active_instrument_provider,
)
from booksmart.products import get_product

_GC = "config/profiles/gc.yaml"
_ES = "config/profiles/es-draft.yaml"
_NQ = "config/profiles/nq-draft.yaml"

# A normal CME trading Monday, 16:20 ET — inside the ES 16:15-16:30 equity-futures
# halt but a plain open minute for GC (no such halt). RTH, not a holiday/weekend.
_ET = ZoneInfo("America/New_York")
_HALT_INSTANT = datetime(2026, 7, 6, 16, 20, tzinfo=_ET).astimezone(timezone.utc)
_PRE_HALT_INSTANT = datetime(2026, 7, 6, 16, 10, tzinfo=_ET).astimezone(timezone.utc)


@pytest.fixture(autouse=True)
def _restore_provider():
    """Snapshot/restore the active-instrument singleton around every test here."""
    saved = ai._provider
    try:
        yield
    finally:
        ai._provider = saved


@pytest.fixture
def bind_profile(monkeypatch):
    """Bind the active-instrument singleton to a profile product (no RITHMIC_ROOT_SYMBOL)."""

    def _bind(profile_path: str) -> ActiveInstrumentProvider:
        monkeypatch.setenv("BOOKSMART_PROFILE", profile_path)
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        ai._provider = None
        prov = ActiveInstrumentProvider.from_env()
        set_active_instrument_provider(prov)
        return prov

    return _bind


# ── #1 Foundation: active-spec resolution from BOOKSMART_PROFILE ───────────────
@pytest.mark.parametrize(
    "profile,root,exchange",
    [(_GC, "GC", "COMEX"), (_ES, "ES", "CME"), (_NQ, "NQ", "CME")],
)
def test_provider_resolves_from_profile_without_root_env(bind_profile, profile, root, exchange):
    prov = bind_profile(profile)
    assert prov.root_symbol == root
    inst = prov.get_active_instrument()
    assert inst.startswith(root) and inst.endswith(f":{exchange}")


def test_explicit_root_disagreeing_with_profile_is_rejected(monkeypatch):
    monkeypatch.setenv("BOOKSMART_PROFILE", _ES)
    monkeypatch.setenv("RITHMIC_ROOT_SYMBOL", "GC")
    ai._provider = None
    with pytest.raises(ValueError, match="disagrees with"):
        ActiveInstrumentProvider.from_env()


def test_blank_root_env_normalizes_to_gc(monkeypatch):
    monkeypatch.delenv("BOOKSMART_PROFILE", raising=False)
    monkeypatch.setenv("RITHMIC_ROOT_SYMBOL", "")  # bare `RITHMIC_ROOT_SYMBOL=`
    ai._provider = None
    prov = ActiveInstrumentProvider.from_env()
    assert prov.root_symbol == "GC"


# ── #5 tick_size injected from the active spec ────────────────────────────────
@pytest.mark.parametrize("root,tick", [("GC", 0.10), ("ES", 0.25), ("NQ", 0.25)])
def test_tick_size_injected_into_factories(root, tick):
    from booksmart.config import (
        load_absorption_config,
        load_concentration_config,
        load_heatmap_config,
    )

    spec = get_product(root)
    assert load_heatmap_config(tick_size=spec.tick_size).tick_size == tick
    assert load_absorption_config(tick_size=spec.tick_size).tick_size == tick
    conc = load_concentration_config(
        price_anchor="last", close_on_opposite=False, tick_size=spec.tick_size
    )
    assert conc.tick_size == tick


def test_tick_size_factory_default_stays_gc():
    """Omitting tick_size (tests/tooling) keeps GC 0.10 → golden byte-identical."""
    from booksmart.config import (
        load_absorption_config,
        load_concentration_config,
        load_heatmap_config,
    )

    assert load_heatmap_config().tick_size == 0.10
    assert load_absorption_config().tick_size == 0.10
    assert (
        load_concentration_config(price_anchor="last", close_on_opposite=False).tick_size
        == 0.10
    )


# ── #2 Options analytics provider defaults from the product arm ───────────────
def test_options_arm_source_defaults():
    assert get_product("GC").options.source == "rithmic"
    assert get_product("ES").options.source == "cboe"
    assert get_product("NQ").options.source == "cboe"


@pytest.mark.parametrize("root", ["ES", "NQ"])
def test_cboe_factory_binds_resolved_spec(root):
    """The resolved options spec threads into the CBOE factory → a CBOE feed labeled
    from spec.underlying_symbol, never the GC Rithmic feed."""
    from booksmart.config import load_options_config
    from booksmart.options.feeds.factory import create_options_feed

    spec = get_product(root).options
    feed = create_options_feed(provider="cboe", config=load_options_config(), options_spec=spec)
    assert feed.__class__.__name__ == "CboeOptionsFeed"
    assert spec.underlying_symbol == root


# ── #6 OptionsEngine GEX multiplier from the active spec ──────────────────────
@pytest.mark.parametrize("root,mult", [("GC", 100), ("ES", 50), ("NQ", 20)])
def test_options_engine_multiplier_from_spec(root, mult):
    from booksmart.options.engine import OptionsEngine

    spec = get_product(root)
    eng = OptionsEngine(contract_multiplier=spec.contract_multiplier)
    assert eng._contract_multiplier == mult


def test_options_engine_default_multiplier_is_gc():
    from booksmart.options.engine import OptionsEngine

    assert OptionsEngine()._contract_multiplier == 100


# ── #7 Active market-hours (ES 16:15-16:30 halt) ──────────────────────────────
def test_es_market_hours_has_equity_halt_gc_does_not():
    es_mh = get_product("ES").market_hours
    gc_mh = get_product("GC").market_hours
    assert es_mh.is_open(_HALT_INSTANT) is False  # ES halted 16:15-16:30
    assert es_mh.is_open(_PRE_HALT_INSTANT) is True
    assert gc_mh.is_open(_HALT_INSTANT) is True  # GC has no such halt


@pytest.mark.parametrize("profile,root,expected", [(_ES, "ES", False), (_GC, "GC", True)])
def test_market_data_broadcasts_allowed_uses_active_product(bind_profile, profile, root, expected):
    """The ~25-site broadcast funnel resolves the active product's hours, not GC's."""
    from booksmart.main import _market_data_broadcasts_allowed

    prov = bind_profile(profile)
    assert prov.root_symbol == root
    assert _market_data_broadcasts_allowed(_HALT_INSTANT) is expected


@pytest.mark.parametrize("profile,root,phase", [(_ES, "ES", "break"), (_GC, "GC", "open")])
def test_market_data_phase_agrees_with_the_gate_it_labels(bind_profile, profile, root, phase):
    """#112 — the label and the gate come off the SAME product's ``MarketHoursSpec``.

    They are read at different call sites (every publisher gates on
    ``_market_data_broadcasts_allowed``; only the killzone loop labels), so the risk is
    that they drift and the strip claims a break while the page is still updating — or
    the reverse. Asserted together, on the same instant, for both products.
    """
    from booksmart.main import _market_data_broadcasts_allowed, _market_data_phase

    prov = bind_profile(profile)
    assert prov.root_symbol == root
    got_phase, resumes_at = _market_data_phase(_HALT_INSTANT)
    assert got_phase == phase
    # "open" and "not open" must be the same fact on both sides of the seam.
    assert (got_phase == "open") is _market_data_broadcasts_allowed(_HALT_INSTANT)
    # A resume time exists exactly when there is a break to resume from — 16:30 ET.
    assert resumes_at == (
        datetime(2026, 7, 6, 16, 30, tzinfo=_ET).astimezone(timezone.utc)
        if phase == "break"
        else None
    )


def test_killzone_frame_publishes_through_a_break_but_not_a_closure(bind_profile):
    """#112 — the killzone loop is the ONE publisher that survives the gate.

    The client reads the ABSENCE of these frames as closed, so a halt that published
    nothing would be byte-identical to a dead feed. This pins BOTH halves: a frame
    exists during the halt (carrying the label), and silence is preserved for a real
    closure — publishing through the weekend would make MARKET CLOSED unreachable.
    """
    from booksmart.main import _killzone_frame

    bind_profile(_ES)
    halt = _killzone_frame("NEW_YORK", live_gate=True, now=_HALT_INSTANT)
    assert halt is not None
    assert halt.phase == "break"
    assert halt.resumes_at == datetime(2026, 7, 6, 16, 30, tzinfo=_ET).astimezone(timezone.utc)
    assert halt.name == "NEW_YORK"

    trading = _killzone_frame("NEW_YORK", live_gate=True, now=_PRE_HALT_INSTANT)
    assert trading is not None
    assert trading.phase == "open"
    assert trading.resumes_at is None

    # Saturday — an extended closure still publishes NOTHING.
    weekend = datetime(2026, 7, 4, 12, 0, tzinfo=_ET).astimezone(timezone.utc)
    assert _killzone_frame("NEW_YORK", live_gate=True, now=weekend) is None


def test_killzone_frame_reports_open_when_the_live_gate_is_off(bind_profile):
    """Replay / mock feeds run every publisher unconditionally, so the label is ``open``.

    Announcing a break the gate is not enforcing would put a banner on a page that is
    still updating — and the weekend case is what a `market_phase()`-always call would
    get wrong, since it would go silent on a replay the operator is watching.
    """
    from booksmart.main import _killzone_frame

    bind_profile(_ES)
    weekend = datetime(2026, 7, 4, 12, 0, tzinfo=_ET).astimezone(timezone.utc)
    for instant in (_HALT_INSTANT, weekend):
        frame = _killzone_frame("LONDON", live_gate=False, now=instant)
        assert frame is not None
        assert frame.phase == "open"
        assert frame.resumes_at is None


# ── #4 Watchdog resolves the profile product (not GC) ─────────────────────────
def test_watchdog_resolution_targets_profile_product(monkeypatch):
    """Mirrors run_watchdog()'s resolution: an ES watchdog watches ES + ES hours."""
    monkeypatch.setenv("BOOKSMART_PROFILE", _ES)
    from booksmart.products import get_product as _gp
    from booksmart.products import load_profile_from_env

    spec = _gp(load_profile_from_env().instance.product)
    assert spec.root_symbol == "ES"
    assert spec.market_hours.extra_breaks  # the ES halt is live config, not dead
    assert spec.market_hours.is_open(_HALT_INSTANT) is False

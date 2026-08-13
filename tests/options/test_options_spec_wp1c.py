"""WP1c — OptionsSpec / GCOptionSymbology + the Δ1 options-underlying default.

Δ1 (reconciled-plan §2.4): ``RithmicOptionsConfig.options_underlying_contract``
no longer defaults to the stale literal ``"GCM6"`` — it derives from GC's active
front month when the env override is unset. Because this value is date-dependent
it is EXCLUDED from the WP0 golden fixture and pinned here instead:

  * a frozen-clock case (pinned date -> derived front-month symbol);
  * an env-override case (``RITHMIC_OPTIONS_UNDERLYING_CONTRACT`` still wins).

Also asserts the new discriminated ``OptionsSpec`` union is wired onto GC and the
symbology object round-trips through the underlying config functions.
"""

from __future__ import annotations

from datetime import date

from booksmart.options.feeds import config as rithmic_options_config
from booksmart.options.feeds.config import (
    RithmicOptionsConfig,
    build_option_symbol,
    parse_option_symbol,
)
from booksmart.products import (
    GC,
    CboeIndexOptionsSpec,
    GCOptionSymbology,
    RithmicOptionsSpec,
)

# ── Δ1: options_underlying_contract derives from the active front month ───────


def test_options_underlying_contract_derives_from_front_month(monkeypatch):
    """Pinned 2026-01-15 -> GC front month is GCJ6 (NOT the old stale 'GCM6')."""
    class FrozenDate(date):
        @classmethod
        def today(cls):
            return cls(2026, 1, 15)

    monkeypatch.delenv("RITHMIC_OPTIONS_UNDERLYING_CONTRACT", raising=False)
    monkeypatch.setattr(rithmic_options_config, "date", FrozenDate)

    # Sanity: the calendar itself resolves the pinned date to GCJ6.
    assert GC.calendar.get_front_month(date(2026, 1, 15)).symbol == "GCJ6"

    cfg = RithmicOptionsConfig()
    assert cfg.options_underlying_contract == "GCJ6"
    assert cfg.options_underlying_contract != "GCM6"  # the retired stale literal


def test_options_underlying_contract_env_override_wins(monkeypatch):
    """An explicit RITHMIC_OPTIONS_UNDERLYING_CONTRACT overrides the derived default."""
    monkeypatch.setenv("RITHMIC_OPTIONS_UNDERLYING_CONTRACT", "GCZ9")
    assert RithmicOptionsConfig().options_underlying_contract == "GCZ9"


# ── OptionsSpec discriminated union + symbology wiring ────────────────────────


def test_gc_options_is_rithmic_spec_arm():
    """GC.options is populated with the Rithmic arm carrying today's GC facts."""
    assert isinstance(GC.options, RithmicOptionsSpec)
    assert GC.options.source == "rithmic"
    assert GC.options.underlying == "GC"
    assert GC.options.exchange == "COMEX"
    assert GC.options.monthly_roots == ("OG",)
    assert len(GC.options.weekly_roots) == 25
    assert GC.options.expiry_local_time == "12:30"
    assert GC.options.expiry_timezone == "America/Chicago"
    assert GC.options.strike_interval_near == 10.0
    assert GC.options.strike_interval_far == 50.0
    # The OIC proxy fields (oic_proxy_symbol / oic_stock_id) were removed with
    # the provider itself (D217); the arm must not carry them any more.
    assert not hasattr(GC.options, "oic_proxy_symbol")
    assert not hasattr(GC.options, "oic_stock_id")


def test_gc_option_symbology_wraps_underlying_functions():
    """GCOptionSymbology.build/parse delegate verbatim to the config functions."""
    sym = GC.options.symbology
    assert isinstance(sym, GCOptionSymbology)
    assert sym.build(4, 2026, "C", 2800) == build_option_symbol(4, 2026, "C", 2800)
    assert sym.parse("OGQ6 C2650") == parse_option_symbol("OGQ6 C2650")
    # Expiry helper round-trips the weekly logic through the wrapper.
    parsed = sym.parse("G1RM6 C3250")
    assert parsed is not None and parsed["is_weekly"] is True
    resolved = sym.resolve_expiry_datetime("G1RM6 C3250", parsed)
    assert resolved.tzinfo is not None


def test_cboe_arm_is_a_dataclass_shape():
    """The CBOE arm constructs as a plain shape (consumed by WP7b, not GC)."""
    cboe = CboeIndexOptionsSpec(
        underlying_symbol="_SPX", endpoint_path="options/_SPX.json", rth_only=False
    )
    assert cboe.source == "cboe"
    assert cboe.translation == "additive"
    assert cboe.strike_band_pct == 0.04
    assert cboe.max_days_to_expiry == 45
    assert cboe.poll_minutes == 10


def test_cboe_arm_uoa_source_is_additive_and_defaults_none(monkeypatch):
    """WP7b §5.7: the CBOE arm may carry a Rithmic ``uoa_source`` (default None).

    GC's spec (Rithmic arm) is untouched; the additive field leaves the WP1c
    shape test above green.
    """
    # Default None — a CBOE-arm product with no CME UOA tap.
    plain = CboeIndexOptionsSpec(
        underlying_symbol="_SPX", endpoint_path="options/_SPX.json", rth_only=False
    )
    assert plain.uoa_source is None

    # Populated — a Rithmic CME options-on-futures UOA source.
    src = RithmicOptionsSpec(underlying="ES", exchange="CME", monthly_roots=("ES",))
    carried = CboeIndexOptionsSpec(
        underlying_symbol="_SPX",
        endpoint_path="options/_SPX.json",
        rth_only=False,
        uoa_source=src,
    )
    assert isinstance(carried.uoa_source, RithmicOptionsSpec)
    assert carried.uoa_source.underlying == "ES"
    assert carried.uoa_source.exchange == "CME"

    # GC stays the Rithmic arm — it has no ``uoa_source`` concept.
    assert isinstance(GC.options, RithmicOptionsSpec)
    assert not hasattr(GC.options, "uoa_source")

"""WP8 GAP-6 — synthetic boot-and-construct smoke for gc / es-draft / nq-draft.

The reconciled-plan WP8 gate (GAP-6, no authorization needed — synthetic, observe,
zero sends) requires that each of the three profiles boots, its indicators construct,
and emitted events carry the RIGHT instrument, and that the ES/NQ CME UOA tap is NOT
constructed while ``features.uoa`` is false (and constructs-but-idles when true).

This replays ``main.py``'s construction sub-sequence deterministically (no live NATS/
DB): profile → product spec → analysis template (apply) → market vocab → active
instrument → synthetic feed (spec-seeded, right instrument on events) → UOA-tap gate.
It complements the manual ``FEED_MODE=synthetic python -m booksmart`` boot per profile
(which reaches the same lines and logs ``Active instrument: {ESU6:CME|NQU6:CME|GCV6:COMEX}``
before the only failure — the local Postgres connection, environmental).
"""

from __future__ import annotations

import pytest

from booksmart.ai import output_quality
from booksmart.core import active_instrument
from booksmart.core.active_instrument import ActiveInstrumentProvider
from booksmart.feeds.simulator.synthetic_feed import SyntheticConfig, SyntheticFeed
from booksmart.options.feeds import create_uoa_tap_feed
from booksmart.products import (
    get_product,
    load_profile_from_env,
    resolve_delivery_threads,
)
from booksmart.products.base import CboeIndexOptionsSpec
from booksmart.products.profiles import resolve_path
from booksmart.products.templates import apply_template, load_template

# (profile file, root, exchange, expected mode)
_PROFILES = [
    ("config/profiles/gc.yaml", "GC", "COMEX", "live"),
    ("config/profiles/es-draft.yaml", "ES", "CME", "live"),
    ("config/profiles/nq-draft.yaml", "NQ", "CME", "live"),
]


@pytest.fixture(autouse=True)
def _restore_global_state():
    """Snapshot/restore the module globals ``main`` mutates during boot.

    ``apply_template`` rebinds price-regime / reward-floor / bias-tracker globals and
    ``register_market_vocab`` unions into ``_MARKET_TOKENS``; the active-instrument
    singleton caches from env. None are reset by ``conftest``. Restore them so a boot
    of an ES/NQ profile never leaks into later tests; re-applying the GC template
    returns the mutators to the parity (default) state.
    """
    saved_tokens = set(output_quality._MARKET_TOKENS)
    saved_provider = active_instrument._provider
    try:
        yield
    finally:
        output_quality._MARKET_TOKENS.clear()
        output_quality._MARKET_TOKENS.update(saved_tokens)
        active_instrument._provider = None
        # Restore the template-driven module globals to GC (parity) state.
        gc_tmpl = load_template(resolve_path("config/templates/gc-default.yaml"))
        apply_template(gc_tmpl)
        active_instrument._provider = saved_provider


def _boot_construct(monkeypatch, profile_path: str, root: str):
    """Replay main.py's construction sub-sequence for one profile; return context."""
    monkeypatch.setenv("BOOKSMART_PROFILE", profile_path)
    monkeypatch.setenv("FEED_MODE", "synthetic")
    monkeypatch.setenv("RITHMIC_ROOT_SYMBOL", root)
    # Force the active-instrument singleton to re-read env for this product.
    active_instrument._provider = None

    profile = load_profile_from_env()
    instance = profile.instance
    spec = get_product(instance.product)
    template = load_template(resolve_path(instance.template))
    apply_template(template)  # mutators + defaults-audit log — must not raise
    if spec.prose is not None:
        output_quality.register_market_vocab(spec.prose.vocab_tokens)
    resolve_delivery_threads(instance.delivery)  # must not raise
    provider = ActiveInstrumentProvider.from_env()
    return instance, spec, provider


@pytest.mark.parametrize("profile_path,root,exchange,mode", _PROFILES)
async def test_profile_boots_with_right_instrument(
    monkeypatch, profile_path, root, exchange, mode
):
    instance, spec, provider = _boot_construct(monkeypatch, profile_path, root)

    assert instance.product == root
    assert instance.mode == mode

    # Active instrument resolves to THIS product's front month + exchange.
    inst = provider.get_active_instrument()
    assert inst.startswith(root)
    assert inst.endswith(f":{exchange}")

    # Synthetic feed seeds its price state from the active spec (Δ2/Δ3) …
    feed = SyntheticFeed(SyntheticConfig())
    assert feed._price == spec.reference_price
    await feed.connect()

    # … and every emitted event carries the right instrument.
    seen = []
    async for event in feed.stream():
        seen.append(event.instrument)
        if len(seen) >= 6:
            break
    await feed.disconnect()
    assert seen, "synthetic feed emitted no events"
    assert all(sym == inst for sym in seen)
    assert all(s.startswith(root) and s.endswith(f":{exchange}") for s in seen)


@pytest.mark.parametrize("profile_path,root,exchange,mode", _PROFILES)
def test_uoa_tap_gate_matches_shipped_profiles(
    monkeypatch, profile_path, root, exchange, mode
):
    """es-draft/nq-draft ship features.uoa=true. The tap still constructs, and
    its sends still choke at the bot, but for a different reason since the
    products went live: ``uoa`` is deliberately absent from the delivery
    whitelist, measured at 798 alerts/day on ES. gc.yaml has no uoa key
    (default False) AND its Rithmic arm fails the CBOE isinstance gate, so GC
    never constructs a tap."""
    instance, spec, _ = _boot_construct(monkeypatch, profile_path, root)

    opt = spec.options
    gate_open = (
        isinstance(opt, CboeIndexOptionsSpec)
        and getattr(opt, "uoa_source", None) is not None
        and instance.features.uoa
    )
    expected = root in ("ES", "NQ")
    assert instance.features.uoa is expected
    assert gate_open is expected


@pytest.mark.parametrize("root,exchange,multiplier", [("ES", "CME", 50), ("NQ", "CME", 20)])
def test_uoa_tap_constructs_idle_when_features_uoa_true(root, exchange, multiplier):
    """The shipped profiles open the gate (features.uoa=true); the tap
    constructs engine-less and idle and nothing connects in the smoke."""
    spec = get_product(root)
    opt = spec.options
    assert isinstance(opt, CboeIndexOptionsSpec) and opt.uoa_source is not None

    tap = create_uoa_tap_feed(
        uoa_source=opt.uoa_source,
        contract_multiplier=spec.contract_multiplier,
        spot_stale_seconds=300.0,
        nats_url="nats://test:4222",
        calendar=spec.calendar,
        market_hours=spec.market_hours,
    )
    # Config is the CME UOA source, not the GC-hardwired defaults.
    assert tap._config.underlying == root
    assert tap._config.exchange == exchange
    assert tap._contract_multiplier == multiplier
    # Spec symbology governs parsing: the product's own symbols parse, GC's do not.
    own = "ESH7 C1100" if root == "ES" else "NQH7 C10000"
    assert tap._parse_symbol(own) is not None
    assert tap._parse_symbol("OGQ6 C2650") is None
    # De-gold (B1a/B1c/B1d): product calendar + market hours are threaded, the
    # discovery-fallback contract is the product front month, and the discovery
    # seed codes come from the spec symbology — never OG/GOLD.
    assert tap._calendar is spec.calendar
    assert tap._market_hours is spec.market_hours
    assert tap._config.options_underlying_contract.startswith(root)
    codes = tap._candidate_option_contracts()
    assert codes and all(c.startswith(root) for c in codes)
    assert not any(c.startswith("OG") for c in codes)
    # Idle: never handed to OptionsEngine, never connected in the smoke.
    assert tap._connected is False

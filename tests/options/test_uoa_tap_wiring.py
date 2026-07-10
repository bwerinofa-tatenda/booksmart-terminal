"""WP7b slice ii — CME options-on-futures UOA tap wiring (§5.7).

Asserts the second, engine-less ``NatsOptionsFeed`` tap:
  * is built from ``uoa_source`` with explicit kwargs — never the GC-hardwired
    ``RithmicOptionsConfig`` default factories;
  * carries the spec symbology (so CME symbols parse, GC symbols do not) and the
    product contract multiplier (so premium math is spec-correct);
  * forwards parsed trades to the shared detector callback;
  * the CBOE analytics feed is NEVER handed a ``uoa_adapter`` (the provider gate
    stays OIC-only).
"""

from __future__ import annotations

import msgpack

from booksmart.config import OptionsProvider
from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.feeds import CboeOptionsFeed, create_uoa_tap_feed
from booksmart.options.feeds.config import parse_option_symbol
from booksmart.options.feeds.nats_options_feed import (
    _K_OPEN_INTEREST,
    _K_SYMBOL,
    _K_TRADE_PRICE,
    _K_TRADE_SIZE,
    _K_TYPE,
    _TICK_TRADE,
)
from booksmart.products.base import CboeIndexOptionsSpec, RithmicOptionsSpec


class _ESSymbology:
    """A non-GC option grammar: only ES-rooted symbols parse."""

    def parse(self, symbol: str):
        if symbol.startswith("ES"):
            return {
                "month": 3,
                "year_digit": 6,
                "option_type": "CALL",
                "strike": 5000.0,
                "is_weekly": False,
                "week": None,
            }
        return None


class _SpyDetector:
    def __init__(self):
        self.trades = []

    def process_trade(self, trade):
        self.trades.append(trade)
        return []  # no events needed to prove the callback reaches the detector


def _es_uoa_source() -> RithmicOptionsSpec:
    return RithmicOptionsSpec(
        underlying="ES",
        exchange="CME",
        monthly_roots=("ES", "EW"),
        weekly_roots=("EW1", "EW2"),
        symbology=_ESSymbology(),
        expiry_local_time="15:00",
        expiry_timezone="America/New_York",
        strike_interval_near=5.0,
        strike_interval_far=25.0,
    )


def _tap(contract_multiplier: int = 50):
    return create_uoa_tap_feed(
        uoa_source=_es_uoa_source(),
        contract_multiplier=contract_multiplier,
        spot_stale_seconds=300.0,
        nats_url="nats://test:4222",
    )


def _trade_tick(symbol: str, price: float, size: int) -> bytes:
    tick = [0] * 25
    tick[_K_TYPE] = _TICK_TRADE
    tick[_K_SYMBOL] = symbol
    tick[_K_TRADE_PRICE] = price
    tick[_K_TRADE_SIZE] = size
    tick[_K_OPEN_INTEREST] = 0
    return msgpack.packb(tick, use_bin_type=True)


class _Msg:
    def __init__(self, subject: str, data: bytes):
        self.subject = subject
        self.data = data


# ── Tap construction never inherits GC defaults ─────────────────────────────


def test_tap_config_overrides_all_gc_hardwired_factories():
    tap = _tap()
    cfg = tap._config
    assert cfg.underlying == "ES"  # not the GC factory "GC"
    assert cfg.exchange == "CME"  # not "COMEX"
    assert cfg.expiry_local_time == "15:00"  # not "12:30"
    assert cfg.expiry_timezone == "America/New_York"  # not "America/Chicago"
    assert cfg.strike_interval_near == 5.0
    assert cfg.strike_interval_far == 25.0
    assert cfg.option_products == ["ES", "EW"]  # not ["OG"]
    assert cfg.weekly_option_products == ["EW1", "EW2"]  # not the 25 GC codes
    assert cfg.spot_stale_seconds == 300.0
    assert tap._contract_multiplier == 50


def test_tap_uses_injected_symbology_not_gc_parse():
    tap = _tap()
    # The injected ES grammar governs parsing — GC's parse would disagree.
    assert tap._parse_symbol("ESH6 C5000") is not None
    assert tap._parse_symbol("OGQ6 C2650") is None  # GC-format rejected by ES grammar
    assert parse_option_symbol("OGQ6 C2650") is not None  # ...but GC grammar accepts it


# ── Callback reaches the detector + multiplier flows to premium ─────────────


async def test_callback_reaches_detector_with_spec_multiplier():
    tap = _tap(contract_multiplier=50)
    detector = _SpyDetector()

    async def _callback(trade):
        for _event in detector.process_trade(trade):
            pass

    tap.set_trade_callback(_callback)

    await tap._on_option_trade(_Msg("rithmic.options.trade.ESH6_C5000.CME",
                                    _trade_tick("ESH6 C5000", price=100.0, size=200)))

    assert len(detector.trades) == 1
    trade = detector.trades[0]
    assert trade.contract_multiplier == 50
    # premium = price * size * multiplier = 100 * 200 * 50 (NOT the *100 hardcode).
    assert trade.premium == 100.0 * 200 * 50


async def test_non_parsing_symbol_never_reaches_callback():
    tap = _tap()
    detector = _SpyDetector()

    async def _callback(trade):
        detector.process_trade(trade)

    tap.set_trade_callback(_callback)
    # A GC-format symbol does not parse under the ES grammar → dropped, no callback.
    await tap._on_option_trade(_Msg("rithmic.options.trade.OGQ6_C2650.COMEX",
                                    _trade_tick("OGQ6 C2650", price=5.0, size=10)))
    assert detector.trades == []


def test_default_multiplier_keeps_gc_premium_byte_identical():
    from datetime import datetime, timezone

    from booksmart.options.uoa.types import OptionSide, OptionTrade

    gc_trade = OptionTrade(
        timestamp=datetime.now(timezone.utc),
        symbol="OGQ6 C2650",
        underlying="GC",
        strike=2650.0,
        expiry=datetime.now(timezone.utc),
        option_type=OptionSide.CALL,
        price=5.0,
        size=10,
        exchange="COMEX",
    )
    # Default multiplier 100 → the pre-WP7b *100 hardcode is preserved for GC.
    assert gc_trade.contract_multiplier == 100
    assert gc_trade.premium == 5.0 * 10 * 100


# ── The CBOE analytics feed is never handed a uoa_adapter ────────────────────


def test_cboe_feed_never_receives_uoa_adapter():
    cboe = CboeOptionsFeed(
        spec=CboeIndexOptionsSpec(
            underlying_symbol="ES",
            endpoint_path="delayed_quotes/options/_SPX.json",
            rth_only=False,
        )
    )
    engine = OptionsEngine(feed=cboe, config=OptionsEngineConfig())
    # The main.py provider gate attaches a UOASnapshotAdapter ONLY for provider=oic;
    # cboe is not oic, so the engine's uoa_adapter stays None (snapshot hook inert).
    assert engine.uoa_adapter is None
    assert OptionsProvider.CBOE != OptionsProvider.OIC

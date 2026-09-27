"""WP7b slice ii — CME options-on-futures UOA tap wiring (§5.7).

Asserts the second, engine-less ``NatsOptionsFeed`` tap:
  * is built from ``uoa_source`` with explicit kwargs — never the GC-hardwired
    ``RithmicOptionsConfig`` default factories;
  * carries the spec symbology (so CME symbols parse, GC symbols do not) and the
    product contract multiplier (so premium math is spec-correct);
  * forwards parsed trades to the shared detector callback;
  * the CBOE analytics feed is NEVER handed a ``uoa_adapter`` (the provider gate
    that attached one was OIC-only, and went with OIC in D217).
"""

from __future__ import annotations

import json
from datetime import date, datetime, timezone
from types import SimpleNamespace

import msgpack

from booksmart.config import OptionsProvider
from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.feeds import CboeOptionsFeed, create_uoa_tap_feed
from booksmart.options.feeds import nats_options_feed as feed_mod
from booksmart.options.feeds.config import RithmicOptionsConfig, parse_option_symbol
from booksmart.options.feeds.nats_options_feed import (
    _K_ASK_PRICE,
    _K_BID_PRICE,
    _K_OPEN_INTEREST,
    _K_SYMBOL,
    _K_TRADE_PRICE,
    _K_TRADE_SIZE,
    _K_TYPE,
    _TICK_BBO,
    _TICK_TRADE,
    NatsOptionsFeed,
)
from booksmart.products import get_product
from booksmart.products.base import CboeIndexOptionsSpec, RithmicOptionsSpec
from booksmart.products.gc import GC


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
    # main.py attached a UOASnapshotAdapter ONLY for provider=oic, and that gate
    # went with the provider (D217). No provider wires one now, so the engine's
    # uoa_adapter stays None and the snapshot hook is inert.
    assert engine.uoa_adapter is None
    assert [p.value for p in OptionsProvider] == ["rithmic", "cboe"]


# ── De-gold (council B): calendar/hours threading + discovery + settlement ──


def _es_tap():
    """Tap wired exactly as main.py wires it: spec uoa_source + spec calendar/hours."""
    spec = get_product("ES")
    return spec, create_uoa_tap_feed(
        uoa_source=spec.options.uoa_source,
        contract_multiplier=spec.contract_multiplier,
        spot_stale_seconds=300.0,
        nats_url="nats://test:4222",
        calendar=spec.calendar,
        market_hours=spec.market_hours,
    )


def test_tap_threads_product_calendar_and_market_hours():
    spec, tap = _es_tap()
    assert tap._calendar is spec.calendar
    assert tap._market_hours is spec.market_hours
    assert tap._symbology is spec.options.uoa_source.symbology
    # The provider-failure discovery fallback can never resolve a GOLD contract.
    assert tap._config.options_underlying_contract.startswith("ES")


def test_bare_feed_keeps_gc_calendar_hours_and_contract():
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    assert feed._calendar is GC.calendar
    assert feed._market_hours is GC.market_hours
    assert feed._config.options_underlying_contract.startswith("GC")


class _FrozenDate(date):
    @classmethod
    def today(cls):
        return date(2026, 7, 11)


def test_es_candidate_codes_from_symbology_frozen_date(monkeypatch):
    _, tap = _es_tap()
    monkeypatch.setattr(feed_mod, "date", _FrozenDate)
    assert tap._candidate_option_contracts() == ["ESN6", "ESQ6"]


def test_gc_candidate_codes_unchanged_og_pair():
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    codes = feed._candidate_option_contracts()
    assert len(codes) == 2
    assert all(c.startswith("OG") for c in codes)


def test_symbology_candidate_codes_frozen_dates():
    es = get_product("ES")
    sym = es.options.uoa_source.symbology
    cal = es.calendar
    # Serial-aware walk: July (N) + August (Q), never the quarterly-chain U/Z.
    assert sym.candidate_monthly_contracts(cal, date(2026, 7, 11)) == ["ESN6", "ESQ6"]
    assert sym.candidate_monthly_contracts(cal, date(2026, 7, 18)) == ["ESQ6", "ESU6"]
    # Juneteenth boundary: ESM6 expires 2026-06-18 (holiday walk-back off 06-19),
    # so it is still a candidate ON 06-18 and gone on 06-19.
    assert sym.candidate_monthly_contracts(cal, date(2026, 6, 18)) == ["ESM6", "ESN6"]
    assert sym.candidate_monthly_contracts(cal, date(2026, 6, 19)) == ["ESN6", "ESQ6"]
    nq = get_product("NQ")
    codes = nq.options.uoa_source.symbology.candidate_monthly_contracts(
        nq.calendar, date(2026, 7, 11)
    )
    assert codes == ["NQN6", "NQQ6"]
    assert not any(c.startswith("OG") for c in codes)


def test_settlement_contract_mappings():
    es = get_product("ES")
    sym = es.options.uoa_source.symbology
    cal = es.calendar
    utc = timezone.utc
    # Serial monthly → next quarterly (no July future exists).
    assert (
        sym.settlement_contract("ESN6", datetime(2026, 7, 17, 20, 0, tzinfo=utc), cal)
        == "ESU6"
    )
    # Quarterly monthly settles the SAME-day-expiring future (inclusive >=).
    assert (
        sym.settlement_contract("ESU6", datetime(2026, 9, 18, 20, 0, tzinfo=utc), cal)
        == "ESU6"
    )
    # Weeklies/dailies/EOM settle STRICTLY after (equity FND == expiry).
    assert (
        sym.settlement_contract("EW2N6", datetime(2026, 7, 10, 20, 0, tzinfo=utc), cal)
        == "ESU6"
    )
    assert (
        sym.settlement_contract("EWU6", datetime(2026, 9, 30, 20, 0, tzinfo=utc), cal)
        == "ESZ6"
    )
    assert (
        sym.settlement_contract("EW3U6", datetime(2026, 9, 18, 20, 0, tzinfo=utc), cal)
        == "ESZ6"
    )
    assert (
        sym.settlement_contract("E1AN6", datetime(2026, 7, 6, 20, 0, tzinfo=utc), cal)
        == "ESU6"
    )
    nq = get_product("NQ")
    assert (
        nq.options.uoa_source.symbology.settlement_contract(
            "QN2N6", datetime(2026, 7, 10, 20, 0, tzinfo=utc), nq.calendar
        )
        == "NQU6"
    )


def test_feed_underlying_for_root_dispatches_to_symbology():
    _, tap = _es_tap()
    assert (
        tap._underlying_for_root("EW2N6", datetime(2026, 7, 10, 20, 0, tzinfo=timezone.utc))
        == "ESU6"
    )


def test_gc_underlying_for_root_unchanged():
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    # A monthly OG option expiring on its own chain's termination date anchors
    # to that chain's own month: the comparator is inclusive (D-A1.3).
    assert (
        feed._underlying_for_root("OGQ6", datetime(2026, 7, 28, 17, 30, tzinfo=timezone.utc))
        == "GCQ6"
    )
    # The map below is seeded and inert: the anchor reads the calendar only.
    feed._expiry_by_root = {"OGQ6": datetime(2026, 7, 28, 17, 30, tzinfo=timezone.utc)}
    assert (
        feed._underlying_for_root("G1RM6", datetime(2026, 7, 2, 17, 30, tzinfo=timezone.utc))
        == "GCQ6"
    )


class _FakeNC:
    def __init__(self):
        self.published = []
        self.is_connected = True

    async def publish(self, subject, data):
        self.published.append((subject, data))


async def test_resubscribe_emits_es_underlying_never_gc():
    _, tap = _es_tap()
    tap._own_nc = _FakeNC()  # _nc is a read-only @property; inject via _own_nc
    tap._subscribed_symbols = {"EW2N6 C10100"}
    tap._expiry_by_root = {"EW2N6": datetime(2026, 7, 10, 20, 0, tzinfo=timezone.utc)}
    sent = await tap.resubscribe_after_bridge_restart()
    assert sent == 1
    subject, payload = tap._nc.published[0]
    assert subject == "rithmic.command"
    cmd = json.loads(payload.decode())
    assert cmd["action"] == "subscribe_options_underlying"
    assert cmd["underlying"] == "ESU6"
    assert cmd["exchange"] == "CME"
    assert not cmd["underlying"].startswith("GC")


# ── E1: exchange-scoped wildcard trade subject ────────────────────────────────


def _subject_matches(pattern: str, subject: str) -> bool:
    """Minimal NATS subject matcher: '*' = exactly one token, '>' = the rest."""
    pt, st = pattern.split("."), subject.split(".")
    for i, tok in enumerate(pt):
        if tok == ">":
            return len(st) >= i + 1
        if i >= len(st):
            return False
        if tok != "*" and tok != st[i]:
            return False
    return len(st) == len(pt)


def test_wildcard_subject_is_exchange_scoped():
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    assert feed._wildcard_trade_subject() == "rithmic.options.trade.*.COMEX"
    _, tap = _es_tap()
    assert tap._wildcard_trade_subject() == "rithmic.options.trade.*.CME"


def test_gc_grammar_accepts_es_daily_root_but_scoping_excludes_it():
    # The hazard E1 closes: GC's grammar PARSES an ES daily print as a GC weekly…
    parsed = parse_option_symbol("E1AN6 C4400")
    assert parsed is not None
    assert parsed["is_weekly"] is True
    assert parsed["week"] == 1
    # …but the scoped subject no longer delivers CME prints to a COMEX process.
    cme_print = "rithmic.options.trade.E1AN6_C4400.CME"
    comex_print = "rithmic.options.trade.OGQ6_C2650.COMEX"
    assert _subject_matches("rithmic.options.trade.>", cme_print)  # old wildcard: exposed
    assert not _subject_matches("rithmic.options.trade.*.COMEX", cme_print)  # E1: excluded
    assert _subject_matches("rithmic.options.trade.*.COMEX", comex_print)  # GC stream identical


# ── B1d: product market-hours gate ───────────────────────────────────────────


def test_es_halt_vs_gc_hours_frozen_clock():
    es = get_product("ES")
    # Wednesday 2026-07-08 16:20 ET (20:20 UTC, EDT): inside the 16:15–16:30
    # CME equity-futures halt → ES closed while GC (COMEX) is open.
    at_halt = datetime(2026, 7, 8, 20, 20, tzinfo=timezone.utc)
    assert es.market_hours.is_open(at_halt) is False
    assert GC.market_hours.is_open(at_halt) is True
    # Saturday: both closed.
    saturday = datetime(2026, 7, 11, 15, 0, tzinfo=timezone.utc)
    assert es.market_hours.is_open(saturday) is False
    assert GC.market_hours.is_open(saturday) is False


def test_feed_is_market_open_delegates_to_instance_hours():
    feed = NatsOptionsFeed(config=RithmicOptionsConfig())
    feed._market_hours = SimpleNamespace(is_open=lambda: False)
    assert feed.is_market_open() is False
    assert feed.get_status().market_open is False
    feed._market_hours = SimpleNamespace(is_open=lambda: True)
    assert feed.is_market_open() is True


# ── The tap builds no snapshot, because nothing will ever read one (D236) ────


def _bbo_tick(symbol: str, bid: float, ask: float) -> bytes:
    tick = [0] * 25
    tick[_K_TYPE] = _TICK_BBO
    tick[_K_SYMBOL] = symbol
    tick[_K_BID_PRICE] = bid
    tick[_K_ASK_PRICE] = ask
    return msgpack.packb(tick, use_bin_type=True)


def _engine_fed_equivalent() -> NatsOptionsFeed:
    """The POSITIVE CONTROL: the same feed class built the ordinary way.

    This one IS handed to ``OptionsEngine`` in production, so its queue has a
    consumer and enqueueing is correct behaviour for it. It is built from the
    real constructor rather than by loosening the tap until it passes, because
    a control assembled to satisfy the assertion proves only that the test and
    the bug agree.
    """
    return NatsOptionsFeed(
        config=RithmicOptionsConfig(underlying="ES", exchange="CME"),
        nats_url="nats://test:4222",
        symbology=_ESSymbology(),
        contract_multiplier=50,
    )


async def _drive_bbos(feed: NatsOptionsFeed, count: int) -> None:
    """Push ``count`` distinct-symbol BBOs through the real handler.

    ``_last_snapshot_time`` is reset each time so every update clears the
    debounce; otherwise one snapshot per test run reaches the queue and the
    overflow the production defect turns on is never reproduced.
    """
    for i in range(count):
        feed._last_snapshot_time = 0.0
        await feed._on_option_bbo(
            _Msg("rithmic.options.bbo.ES_H6.CME", _bbo_tick(f"ES{i}", 1.0, 2.0))
        )


async def test_trade_only_tap_enqueues_no_snapshot_while_a_fed_feed_does():
    """The tap is never handed to OptionsEngine, so nothing drains its queue.

    Measured in production 2026-08-14: within 12 minutes of a restart, ES and
    NQ each logged ``Options snapshot queue overflow: dropped=4000
    maxsize=100`` while GC, whose feed IS engine-fed, logged none. Every one
    of those snapshots was built and thrown away.

    The control is the load-bearing half. ``_on_option_bbo`` swallows every
    exception (``logger.debug`` and return), so a tap asserting only "queue
    empty" would pass just as well if the handler crashed on the first tick or
    if ``_build_snapshot`` returned None for an unrelated reason.
    """
    control = _engine_fed_equivalent()
    await _drive_bbos(control, 120)

    # The control must reproduce the production symptom, or the tap's zero
    # means nothing.
    assert control._quotes, "control built no quotes; the BBO path never ran"
    assert control._update_queue.qsize() > 0, "control enqueued nothing"
    assert control._queue_overflow_drops > 0, (
        "control did not overflow, so this test cannot see the defect"
    )

    tap = _tap()
    await _drive_bbos(tap, 120)

    # The BBO path must still run: the trade path reads self._quotes.
    assert len(tap._quotes) == 120, f"tap stopped caching quotes: {len(tap._quotes)}"
    assert tap._update_queue.qsize() == 0
    assert tap._queue_overflow_drops == 0

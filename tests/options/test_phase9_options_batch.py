"""Phase 9 (options batch) regression tests — one per locked finding.

Covers the UOA latch / ADV floor / multi-label / OI dimension / source identity,
the feed session-hygiene + spot-provenance + discovery-root fixes, the calendar
DTE + seeded-OI key + weekly-expiry fixes, the GEX-contract columns, and the
OI-shift revival.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.models import uoa_event_to_row_dict
from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.feeds.config import (
    parse_option_symbol,
    resolve_option_expiry_datetime,
    weekly_expiry_date,
)
from booksmart.options.trading_dte import trading_dte
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
from booksmart.options.uoa.adv_fetcher import (
    _ADV_FLOOR,
    _PREMIUM_ADV_FLOOR,
    ADVFetcher,
)
from booksmart.options.uoa.calibration import CALIBRATED_UOA_CONFIG
from booksmart.options.uoa.detector import UOADetector
from booksmart.options.uoa.types import OptionSide, OptionTrade, Severity, UOASignalType

NOW = datetime(2026, 6, 4, 12, 0, tzinfo=timezone.utc)


def _trade(**kw) -> OptionTrade:
    base = {
        "timestamp": datetime.now(timezone.utc),
        "symbol": "OGJ6C2800",
        "underlying": "GC",
        "strike": 2800.0,
        "expiry": datetime.now(timezone.utc) + timedelta(days=30),
        "option_type": OptionSide.CALL,
        "price": 15.0,
        "size": 50,
        "exchange": "COMEX",
        "delta": 0.45,
        "bid": 14.9,
        "ask": 15.1,
    }
    base.update(kw)
    return OptionTrade(**base)


class _GreeksFeed:
    def provides_greeks(self) -> bool:
        return True


def _engine() -> OptionsEngine:
    return OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))


def _quote(symbol, strike, expiration, option_type, *, gamma=0.01, oi=500, vol=100, weekly=False):
    return OptionQuote(
        symbol=symbol,
        underlying="GC",
        strike=strike,
        expiration=expiration,
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=vol,
        open_interest=oi,
        timestamp=NOW,
        gamma=gamma,
        is_weekly=weekly,
    )


# ── P9.1 spike latch ─────────────────────────────────────────────────────────


def test_spike_latch_does_not_refire_without_escalation() -> None:
    detector = UOADetector()
    detector.set_adv("OGJ6C2800", 1000.0)
    # First cross to 5x fires once, then stays LOW: a same-tier, <+0.5x re-check
    # must not re-fire.
    for _ in range(100):  # 5000 contracts -> 5x
        detector.process_trade(_trade(size=50))
    # Direct re-check at the same accumulated volume: latched, no escalation.
    assert detector.check_volume_spike("OGJ6C2800") is None
    # Advancing the multiple by >= 0.5x re-fires.
    for _ in range(20):  # +1000 contracts -> 6x
        detector.process_trade(_trade(size=50))
    state = detector._symbol_states["OGJ6C2800"]
    assert state.last_spike_mult >= 6.0


# ── P9.1 ADV floor ───────────────────────────────────────────────────────────


def test_rolling_adv_is_floored() -> None:
    fetcher = ADVFetcher()
    from datetime import date

    today = date.today()
    for i in range(3):
        fetcher.record_daily_volume("OGQ6 C2650", 1, trade_date=today - timedelta(days=i))
    assert fetcher._rolling_adv("OGQ6 C2650") == _ADV_FLOOR


# ── P9.15 premium-ADV floor + block conviction bump ──────────────────────────


def test_rolling_premium_adv_is_floored() -> None:
    fetcher = ADVFetcher()
    from datetime import date

    today = date.today()
    for i in range(3):
        fetcher.record_daily_volume(
            "OGQ6 C2650", 10, trade_date=today - timedelta(days=i), session_premium=1.0
        )
    assert fetcher._rolling_premium_adv("OGQ6 C2650") == _PREMIUM_ADV_FLOOR


def test_block_conviction_bumped_by_premium_adv() -> None:
    from datetime import date

    fetcher = ADVFetcher()
    today = date.today()
    for i in range(3):
        fetcher.record_daily_volume(
            "OGJ6C2800", 10, trade_date=today - timedelta(days=i), session_premium=5_000.0
        )
    detector = UOADetector(CALIBRATED_UOA_CONFIG, adv_fetcher=fetcher)
    # Premium 100k * >=5 vs 5k premium-ADV -> MEDIUM block bumped to HIGH.
    trade = _trade(size=100, price=10.0)  # 100 * 10 * 100 = $100k (MEDIUM floor)
    event = detector.check_block_trade(trade)
    assert event is not None
    assert event.severity == Severity.HIGH


# ── P9.3 multi-label ─────────────────────────────────────────────────────────


def test_process_trade_returns_all_labels() -> None:
    detector = UOADetector(CALIBRATED_UOA_CONFIG)
    expiry = datetime.now(timezone.utc) + timedelta(days=1)
    trade = _trade(size=50, price=40.0, delta=0.15, expiry=expiry)  # block + short-dated
    events = detector.process_trade(trade)
    kinds = {e.signal_type for e in events}
    assert UOASignalType.BLOCK_TRADE in kinds
    assert UOASignalType.SHORT_DATED_OTM in kinds


# ── P9.2 OI dimension ────────────────────────────────────────────────────────


def test_update_open_interest_feeds_vol_oi_bump() -> None:
    detector = UOADetector()
    detector.set_adv("OGJ6C2800", 100.0)
    # Seed a state via a trade, then push OI so vol/OI can exceed the threshold.
    detector.process_trade(_trade(size=50))
    detector.update_open_interest({"OGJ6C2800": 10})
    assert detector._symbol_states["OGJ6C2800"].open_interest == 10
    # Accumulate high volume: vol/OI far exceeds the 2.0 threshold -> conviction bump.
    for _ in range(60):  # 3000 contracts, 30x ADV = HIGH, vol/OI = 300 -> EXTREME
        detector.process_trade(_trade(size=50))
    state = detector._symbol_states["OGJ6C2800"]
    state.last_spike_tier = 0
    state.last_spike_mult = 0.0
    event = detector.check_volume_spike("OGJ6C2800")
    assert event is not None
    assert event.severity == Severity.EXTREME  # HIGH bumped one tier by vol/OI


def test_update_open_interest_clears_stale_oi() -> None:
    detector = UOADetector()
    detector.process_trade(_trade(size=50))
    detector.update_open_interest({"OGJ6C2800": 500})
    assert detector._symbol_states["OGJ6C2800"].open_interest == 500
    # A later full-chain map where this symbol's OI has dropped to zero must
    # refresh the denominator, not keep the stale positive value.
    detector.update_open_interest({"OGJ6C2800": 0})
    assert detector._symbol_states["OGJ6C2800"].open_interest == 0

    # A symbol that falls out of the chain map ENTIRELY must also be zeroed —
    # an empty map cannot leave a tracked state on its stale denominator.
    detector.update_open_interest({"OGJ6C2800": 400})
    assert detector._symbol_states["OGJ6C2800"].open_interest == 400
    detector.update_open_interest({})
    assert detector._symbol_states["OGJ6C2800"].open_interest == 0


# ── P9.4 source identity + event_seq ─────────────────────────────────────────


def test_events_carry_source_id_and_event_seq() -> None:
    detector = UOADetector(CALIBRATED_UOA_CONFIG)
    ts = datetime.now(timezone.utc)
    trade = _trade(size=200, price=30.0, timestamp=ts, source_trade_id="OGJ6C2800:1:2")
    events = detector.process_trade(trade)
    block = next(e for e in events if e.signal_type == UOASignalType.BLOCK_TRADE)
    assert block.source_trade_id == "OGJ6C2800:1:2"
    assert block.event_seq == 0
    # A second colliding block (same ts/symbol/signal_type) increments event_seq.
    events2 = detector.process_trade(
        _trade(size=200, price=30.0, timestamp=ts, source_trade_id="OGJ6C2800:1:3")
    )
    block2 = next(e for e in events2 if e.signal_type == UOASignalType.BLOCK_TRADE)
    assert block2.event_seq == 1
    row = uoa_event_to_row_dict(block2)
    assert row["source_trade_id"] == "OGJ6C2800:1:3"
    assert row["event_seq"] == 1


# ── P9.11 calendar DTE ───────────────────────────────────────────────────────


def test_trading_dte_matches_bucket_dte() -> None:
    # 2026-06-06 is a Saturday, so the session count is Friday's 1, not 2.
    exp = datetime(2026, 6, 6, 2, 0, tzinfo=timezone.utc)
    assert trading_dte(exp, NOW) == 1
    assert trading_dte(exp, NOW) == OptionsEngine._bucket_dte(exp, NOW)
    # Whole expiry day stays DTE 0 regardless of intraday time.
    same_day = datetime(2026, 6, 4, 20, 0, tzinfo=timezone.utc)
    assert trading_dte(same_day, NOW) == 0


# ── P9.12 seeded-OI key ──────────────────────────────────────────────────────


def test_seeded_oi_key_distinguishes_weekly_and_monthly() -> None:
    weekly_exp = datetime(2026, 6, 5, 12, 30, tzinfo=timezone.utc)
    monthly_exp = datetime(2026, 6, 19, 12, 30, tzinfo=timezone.utc)
    k_weekly = OptionsEngine._seeded_oi_symbol_key(weekly_exp, is_call=True, strike=3000.0)
    k_monthly = OptionsEngine._seeded_oi_symbol_key(monthly_exp, is_call=True, strike=3000.0)
    assert k_weekly != k_monthly
    # Calls and puts at the same strike/expiry are also distinct.
    k_put = OptionsEngine._seeded_oi_symbol_key(weekly_exp, is_call=False, strike=3000.0)
    assert k_weekly != k_put


# ── P9.10 weekly expiry fallback ─────────────────────────────────────────────


def test_weekly_expiry_is_exact_nth_weekday() -> None:
    # OG1 = week-1 Friday of June 2026 -> 2026-06-05.
    assert weekly_expiry_date("OG1M6 C3000", 6, 6, 1) == datetime(2026, 6, 5).date()
    # G1R = week-1 Thursday -> 2026-06-04.
    assert weekly_expiry_date("G1RM6 C3000", 6, 6, 1) == datetime(2026, 6, 4).date()
    parsed = parse_option_symbol("OG1M6 C3000")
    dt = resolve_option_expiry_datetime("OG1M6 C3000", parsed)
    assert dt.tzinfo is not None
    assert dt.date() == datetime(2026, 6, 5).date()


# ── P9.5c DTE<0 skip ─────────────────────────────────────────────────────────


def test_calculate_from_chain_skips_expired_quotes() -> None:
    live = _quote("OGM6 C3300", 3300.0, datetime(2026, 6, 18, 18, tzinfo=timezone.utc),
                  OptionType.CALL)
    expired = _quote("OGM6 C3400", 3400.0, datetime(2026, 6, 1, 18, tzinfo=timezone.utc),
                     OptionType.CALL, gamma=0.05, oi=9999)
    chain = OptionsChainSnapshot("GC", 3300.0, [live, expired], NOW, "rithmic")
    snap = _engine()._calculate_from_chain(chain, now=NOW)
    # Only the live strike contributes to the walls.
    assert snap["call_wall_strike"] == 3300.0


# ── P9.13 GEX contract columns ───────────────────────────────────────────────


def test_gex_contract_columns_present() -> None:
    exp = datetime(2026, 6, 18, 18, tzinfo=timezone.utc)
    chain = OptionsChainSnapshot(
        "GC", 3300.0,
        [_quote("OGM6 C3350", 3350.0, exp, OptionType.CALL),
         _quote("OGM6 P3250", 3250.0, exp, OptionType.PUT)],
        NOW, "rithmic",
    )
    engine = _engine()
    snap = engine._calculate_from_chain(chain, now=NOW)
    assert "total_gex_oi" in snap  # pure OI net
    assert "top_5_gex" in snap
    assert all(set(entry) == {"strike", "gex"} for entry in snap["top_5_gex"])
    data = engine._build_snapshot_data("rithmic", snap, {}, NOW, "live")
    for key in ("total_gex_weighted", "total_gex_oi", "gross_gex", "gex_basis",
                "oi_coverage", "spot_source", "top_5_gex"):
        assert key in data
    assert data["spot_source"] == "live"
    assert data["total_gex_weighted"] == snap["total_gex"]


# ── P9.14 oi_shift score + composite ─────────────────────────────────────────


def test_oi_shift_score_call_dominant_is_positive() -> None:
    today = {"C1": ("CALL", 300.0), "P1": ("PUT", 100.0)}
    prev = {"C1": ("CALL", 100.0), "P1": ("PUT", 100.0)}
    score = OptionsEngine._oi_shift_score((today, prev))
    assert score > 0  # calls grew, puts flat
    assert OptionsEngine._oi_shift_score(None) == 0.0


def test_composite_uses_oi_shift_weight() -> None:
    engine = _engine()
    snapshot = {
        "spot_price": 2000.0, "total_gex": 1.0, "gross_gex": 1.0,
        "call_wall_strike": 0.0, "put_wall_strike": 0.0, "zero_gamma": None,
        "pc_ratio": 1.0, "oi_coverage": 0.0, "gex_basis": "oi",
    }
    today = {"C1": ("CALL", 1000.0)}
    prev = {"C1": ("CALL", 0.0)}
    hp = engine._compute_hedging_pressure(snapshot, (today, prev))
    # Wall/zg/pc are all zero here, so the whole score is the oi_shift term.
    assert hp["oi_shift_score"] > 0
    assert hp["score"] == pytest.approx(0.15 * hp["oi_shift_score"], rel=1e-3)


# ── P9.6 spot provenance skip ────────────────────────────────────────────────


class _StaleSpotFeed:
    def __init__(self, source: str) -> None:
        self._source = source

    async def fetch_chain(self, underlying):
        exp = datetime.now(timezone.utc) + timedelta(days=10)
        chain = OptionsChainSnapshot(
            "GC", 3300.0, [_quote("OGM6 C3300", 3300.0, exp, OptionType.CALL)],
            datetime.now(timezone.utc), "rithmic",
        )
        chain.spot_source = self._source
        return chain

    def provides_greeks(self) -> bool:
        return True


@pytest.mark.asyncio
async def test_run_skips_when_spot_not_live() -> None:
    engine = OptionsEngine(feed=_StaleSpotFeed("stale"), config=OptionsEngineConfig(symbol="GC"))
    await engine.run()
    assert await engine.get_latest_snapshot() is None


@pytest.mark.asyncio
async def test_run_processes_when_spot_live() -> None:
    engine = OptionsEngine(feed=_StaleSpotFeed("live"), config=OptionsEngineConfig(symbol="GC"))
    await engine.run()
    assert await engine.get_latest_snapshot() is not None


class _DegradableSpotFeed(_StaleSpotFeed):
    """Stale-spot feed that also records the engine's degraded-status calls."""

    def __init__(self, source: str) -> None:
        super().__init__(source)
        self.degraded_calls: list[str | None] = []

    def set_spot_degraded(self, reason: str | None) -> None:
        self.degraded_calls.append(reason)


@pytest.mark.asyncio
async def test_run_sets_degraded_status_when_spot_not_live() -> None:
    feed = _DegradableSpotFeed("stale")
    engine = OptionsEngine(feed=feed, config=OptionsEngineConfig(symbol="GC"))
    await engine.run()
    # Skipped cycle propagated a non-None degraded reason to the feed.
    assert feed.degraded_calls and feed.degraded_calls[-1] is not None


@pytest.mark.asyncio
async def test_run_clears_degraded_status_when_spot_live() -> None:
    feed = _DegradableSpotFeed("live")
    engine = OptionsEngine(feed=feed, config=OptionsEngineConfig(symbol="GC"))
    await engine.run()
    # A live cycle clears the degraded reason.
    assert feed.degraded_calls[-1] is None


def test_options_config_exposes_spot_stale_seconds() -> None:
    from booksmart.config import OptionsConfig

    assert OptionsConfig().spot_stale_seconds == 300.0


def test_factory_threads_spot_stale_into_feed_config() -> None:
    from booksmart.config import OptionsConfig
    from booksmart.options.feeds.factory import _create_nats_options_feed

    cfg = OptionsConfig(spot_stale_seconds=123.0)
    feed = _create_nats_options_feed(cfg)
    assert feed._config.spot_stale_seconds == 123.0


def test_nats_feed_status_folds_spot_degraded() -> None:
    from types import SimpleNamespace

    from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed

    feed = NatsOptionsFeed()
    # Minimal otherwise-healthy state so the spot-degraded reason (checked last)
    # surfaces instead of a more fundamental connection issue.
    feed._connected = True
    feed._own_nc = SimpleNamespace(is_connected=True)
    feed._subscribe_requested_underlying = "GC"
    feed._last_discovered_count = 5
    feed._last_matched_count = 5
    feed._subscribed_symbols = {"OGQ6 C3000"}
    feed._awaiting_first_quote = False
    feed._quotes = {"OGQ6 C3000": object()}
    assert feed.current_options_status() == (True, "")

    feed.set_spot_degraded("Options spot stale — pipeline skipped")
    connected, message = feed.current_options_status()
    assert connected is False
    assert "pipeline skipped" in message
    # Clearing restores the healthy status path.
    feed.set_spot_degraded(None)
    assert feed.current_options_status() == (True, "")

"""WP10 FIX-B — ES/NQ-correctness proofs (the gate the per-WP gates lacked).

Each test proves a FIX-B consumer resolves the ES/NQ value rather than silently
inheriting GC, while GC stays byte-identical. Covers the council fixes:

* #3 UOA runtime — detector thresholds + options ADV seed from the active
  template (NQ $150K/$3M + seed 50, not GC's CALIBRATED_UOA_CONFIG + 500); the
  options_policy trio (NQ 1200/45/14) into the UOA tap; the replay/seeder path
  parses with the product symbology + stamps its contract multiplier
* #12 CobConfig built from the ``cob`` template reaches LiquidityHeatmap (ES
  50/4/80; GC keeps its heatmap-derived 25/2/100)
* #8 briefs/brief_failures readers filter by instrument on the shared spine
* #9 the capture recorder drops futures ticks whose symbol is a foreign root
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.pool import StaticPool

from booksmart.core import active_instrument as ai
from booksmart.core.active_instrument import (
    ActiveInstrumentProvider,
    set_active_instrument_provider,
)
from booksmart.products import get_product
from booksmart.products.templates import load_template

_GC_T = "config/templates/gc-default.yaml"
_ES_T = "config/templates/es-draft.yaml"
_NQ_T = "config/templates/nq-draft.yaml"

_GC_P = "config/profiles/gc.yaml"
_ES_P = "config/profiles/es-draft.yaml"


@pytest.fixture(autouse=True)
def _restore_provider():
    saved = ai._provider
    try:
        yield
    finally:
        ai._provider = saved


# ── #3 UOA detector thresholds + ADV seed resolve from the active template ─────
def test_uoa_detector_config_from_template_not_gc_pin():
    from booksmart.options.uoa import build_uoa_config

    gc = build_uoa_config(load_template(_GC_T).uoa)
    nq = build_uoa_config(load_template(_NQ_T).uoa)

    # GC rebuilds the calibrated values field-for-field (byte-identical).
    assert gc.block.min_premium_usd == 100_000.0
    assert gc.block.extreme_premium_usd == 2_000_000.0
    # NQ resolves its OWN ratified $150K/$3M ladder — not GC's calibrated numbers.
    assert nq.block.min_premium_usd == 150_000.0
    assert nq.block.extreme_premium_usd == 3_000_000.0


def test_uoa_config_none_template_keeps_calibrated_gc():
    from booksmart.options.uoa import CALIBRATED_UOA_CONFIG, build_uoa_config

    assert build_uoa_config(None) is CALIBRATED_UOA_CONFIG


def test_adv_fetcher_uses_instance_seed_not_global():
    from booksmart.options.uoa.adv_fetcher import ADVFetcher

    nq_seed = load_template(_NQ_T).uoa.options_adv_seed_per_strike
    assert nq_seed == 50
    # A bare fetcher (tests/tooling) keeps the GC global seed — byte-identical.
    assert ADVFetcher().seed_symbol("OGX6C2300") == 500.0
    # The NQ fetcher seeds from its instance value, never the re-imported global.
    assert ADVFetcher(seed_per_strike=nq_seed).seed_symbol("NQM6 C20000") == 50.0


# ── #3 options_policy trio threaded into the UOA tap factory ────────────────────
def test_uoa_tap_feed_carries_options_policy_and_multiplier():
    from booksmart.options.feeds.factory import create_uoa_tap_feed

    spec = get_product("NQ")
    pol = load_template(_NQ_T).options_policy
    tap = create_uoa_tap_feed(
        uoa_source=spec.options.uoa_source,
        contract_multiplier=spec.contract_multiplier,
        spot_stale_seconds=300.0,
        strike_band_dollars=pol.strike_band_dollars,
        max_days_to_expiry=pol.max_days_to_expiry,
        weekly_max_days_to_expiry=pol.weekly_max_days_to_expiry,
    )
    # NQ discovery band + expiry horizon, not GC's 200/75/14.
    assert tap._config.strike_band_dollars == 1200.0
    assert tap._config.max_days_to_expiry == 45
    assert tap._config.weekly_max_days_to_expiry == 14
    # Discovery roots come from uoa_source.monthly_roots, not the OG hardwire.
    assert tap._config.option_products == ["NQ"]
    assert tap._config.underlying == "NQ"
    # Premium multiplier is NQ's 20 (fixes the uoa/types.py *100 hardcode).
    assert tap._contract_multiplier == 20


def test_gc_tap_policy_defaults_unchanged():
    """Omitting the policy trio leaves GC's RithmicOptionsConfig defaults (200/75/14)."""
    from booksmart.options.feeds.factory import create_uoa_tap_feed

    gc = get_product("GC")
    tap = create_uoa_tap_feed(
        uoa_source=gc.options,
        contract_multiplier=gc.contract_multiplier,
        spot_stale_seconds=300.0,
    )
    assert tap._config.strike_band_dollars == 200.0
    assert tap._config.max_days_to_expiry == 75
    assert tap._config.weekly_max_days_to_expiry == 14
    assert tap._contract_multiplier == 100


# ── #3 replay/seeder parses with the product symbology + stamps its multiplier ──
async def _uoa_replay_factory():
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", poolclass=StaticPool)
    async with engine.begin() as conn:
        await conn.exec_driver_sql(
            """
            CREATE TABLE options_trades (
                ts TIMESTAMP NOT NULL, symbol TEXT NOT NULL, underlying TEXT,
                exchange TEXT, price REAL NOT NULL, volume INTEGER NOT NULL,
                aggressor INTEGER, trade_id TEXT NOT NULL,
                PRIMARY KEY (ts, symbol, trade_id)
            )
            """
        )
        await conn.exec_driver_sql(
            """
            CREATE TABLE uoa_adv_state (
                symbol TEXT NOT NULL, trade_date DATE NOT NULL,
                session_volume INTEGER, session_premium REAL,
                PRIMARY KEY (symbol, trade_date)
            )
            """
        )
    maker = async_sessionmaker(engine, expire_on_commit=False)

    @asynccontextmanager
    async def _factory():
        session = maker()
        try:
            yield session
            await session.commit()
        finally:
            await session.close()

    return engine, _factory


class _CapturingDetector:
    def __init__(self) -> None:
        self.trades: list = []

    def process_trade(self, trade):
        self.trades.append(trade)
        return []


async def test_seeder_replay_uses_product_symbology_and_multiplier():
    from types import SimpleNamespace

    from booksmart.backfill.seeder import ReplaySeeder
    from booksmart.options.uoa.adv_fetcher import ADVFetcher

    now = datetime(2026, 6, 15, 12, 0, tzinfo=timezone.utc)
    engine, factory = await _uoa_replay_factory()
    try:
        async with factory() as session:
            await session.execute(
                text(
                    "INSERT INTO options_trades "
                    "(ts, symbol, underlying, exchange, price, volume, aggressor, trade_id) "
                    "VALUES (:ts, :symbol, :underlying, :exchange, :price, :volume, :aggressor, :trade_id)"
                ),
                {
                    "ts": now - timedelta(hours=1),
                    "symbol": "NQM6 C20000",
                    "underlying": "NQ",
                    "exchange": "CME",
                    "price": 12.5,
                    "volume": 40,
                    "aggressor": 1,
                    "trade_id": "t1",
                },
            )

        nq = get_product("NQ")
        detector = _CapturingDetector()
        bundle = SimpleNamespace(
            adv_fetcher=ADVFetcher(seed_per_strike=50),
            uoa_detector=detector,
            options_engine=SimpleNamespace(config=SimpleNamespace(symbol="NQ")),
            uoa_symbology=nq.options.uoa_source.symbology,
            uoa_contract_multiplier=nq.contract_multiplier,
        )
        seeder = ReplaySeeder(factory, bundle, SimpleNamespace())
        replayed = await seeder._seed_uoa(now)
    finally:
        await engine.dispose()

    # The GC OG parser rejects the CME symbol; only the injected NQ symbology
    # parses it — so a GC-pinned replay would have dropped this print entirely.
    from booksmart.options.feeds.config import parse_option_symbol

    assert parse_option_symbol("NQM6 C20000") is None
    assert replayed == 1
    assert len(detector.trades) == 1
    trade = detector.trades[0]
    assert trade.symbol == "NQM6 C20000"
    assert trade.contract_multiplier == 20  # NQ premium multiplier, not GC's 100


# ── #12 CobConfig from the cob template reaches LiquidityHeatmap ───────────────
def _heatmap_with_cob(template_path: str):
    from booksmart.config import load_heatmap_config
    from booksmart.core.event_bus import EventBus
    from booksmart.indicators.liquidity.cob import cob_config_from_template
    from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap

    tmpl = load_template(template_path)
    spec = get_product(tmpl.meta["product"])
    cfg = load_heatmap_config(tmpl, tick_size=spec.tick_size)
    cob = cob_config_from_template(tmpl.cob)
    return LiquidityHeatmap(
        EventBus(), cfg, instrument=f"{spec.root_symbol}M6", cob_config=cob
    )


def test_cob_config_es_from_template():
    hm = _heatmap_with_cob(_ES_T)
    # ES ladder/bin/block_window = 50/4/80 (was GC 25/2/100).
    assert hm._cob_config.ladder_window_dollars == 50.0
    assert hm._cob_config.bin_dollars == 4.0
    assert hm._cob_config.block_window_dollars == 80.0
    assert hm._cob_config.block_min_size == 2000
    assert hm._cob_config.verified_band_dollars == 40.0


def test_cob_config_nq_from_template():
    hm = _heatmap_with_cob(_NQ_T)
    assert hm._cob_config.ladder_window_dollars == 200.0
    assert hm._cob_config.bin_dollars == 15.0
    assert hm._cob_config.block_window_dollars == 600.0


def test_cob_config_gc_keeps_heatmap_defaults():
    """GC omits the cob section → None → the heatmap keeps its 25/2/100 defaults."""
    hm = _heatmap_with_cob(_GC_T)
    assert hm._cob_config.ladder_window_dollars == 25.0
    assert hm._cob_config.bin_dollars == 2.0
    assert hm._cob_config.block_window_dollars == 100.0


# ── #8 briefs / brief_failures readers filter by instrument ───────────────────
async def test_brief_reads_filtered_by_instrument(bd_session):
    from booksmart.briefs import repository as repo

    await repo.save_brief(content="gold note", instrument="GC")
    await repo.save_brief(content="es note", instrument="ES")

    gc_latest = await repo.get_latest_brief(instrument="GC")
    es_latest = await repo.get_latest_brief(instrument="ES")
    assert gc_latest["content"] == "gold note"
    assert gc_latest["instrument"] == "GC"
    assert es_latest["content"] == "es note"

    today = datetime.now(timezone.utc).date()
    gc_today = await repo.get_briefs_for_date(today, instrument="GC")
    assert [b["content"] for b in gc_today] == ["gold note"]


async def test_brief_default_scope_is_active_product(bd_session, monkeypatch):
    from booksmart.briefs import repository as repo

    monkeypatch.setenv("BOOKSMART_PROFILE", _ES_P)
    monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
    ai._provider = None
    set_active_instrument_provider(ActiveInstrumentProvider.from_env())

    await repo.save_brief(content="es default", instrument="ES")
    await repo.save_brief(content="gold other", instrument="GC")

    # No instrument arg → resolves the active product (ES); the GC row is invisible.
    latest = await repo.get_latest_brief()
    assert latest["content"] == "es default"
    assert latest["instrument"] == "ES"


async def test_brief_failures_filtered_by_instrument(bd_session):
    from booksmart.signals.brief_failures import (
        FAILURE_SOURCE_MANUAL,
        list_brief_failures,
        record_brief_failure,
    )

    await record_brief_failure(
        failure_source=FAILURE_SOURCE_MANUAL, failure_reason="gc fail", instrument="GC"
    )
    await record_brief_failure(
        failure_source=FAILURE_SOURCE_MANUAL, failure_reason="es fail", instrument="ES"
    )

    es_rows = await list_brief_failures(instrument="ES")
    assert [r["failure_reason"] for r in es_rows] == ["es fail"]
    assert es_rows[0]["instrument"] == "ES"


# ── #9 recorder drops foreign-root futures ticks ──────────────────────────────
def _trade_tick(symbol: str):
    from booksmart.feeds.nats_feed import (
        _K_AGGRESSOR,
        _K_SSBOE,
        _K_SYMBOL,
        _K_TRADE_PRICE,
        _K_TRADE_SIZE,
        _K_TYPE,
        _TICK_TRADE,
    )

    return {
        _K_TYPE: _TICK_TRADE,
        _K_SYMBOL: symbol,
        _K_TRADE_PRICE: 20000.0,
        _K_TRADE_SIZE: 5,
        _K_AGGRESSOR: 1,
        _K_SSBOE: 1_800_000_000,
    }


def _recorder(root: str):
    from booksmart.recorder.capture import CaptureRecorder

    return CaptureRecorder(
        batch_writer=object(), nats_url="", instrument_root=root
    )


def test_recorder_drops_foreign_root_futures_tick():
    es_rec = _recorder("ES")
    # ES process keeps ES prints, drops the NQ sibling on the shared CME exchange.
    assert es_rec._trade_row(_trade_tick("ESM6")) is not None
    assert es_rec._trade_row(_trade_tick("NQM6")) is None
    # Micros carry the leading M, so the E-mini root never captures them.
    assert es_rec._trade_row(_trade_tick("MESM6")) is None


def test_recorder_no_root_keeps_all_and_gc_is_byte_identical():
    # Single-owner / tests (empty root): no filtering, every symbol captured.
    unscoped = _recorder("")
    assert unscoped._trade_row(_trade_tick("NQM6")) is not None
    # GC (COMEX) sees only GC-prefixed symbols on its exchange → filter is a no-op.
    gc_rec = _recorder("GC")
    assert gc_rec._trade_row(_trade_tick("GCM6")) is not None


# ── B3 replay/seeder resolves ES/NQ expiry with the EQUITY rules ───────────────
async def test_seeder_replay_es_expiry_uses_equity_resolver():
    """A replayed ES print resolves expiry via the equity rules (3rd-Friday
    walk-back family, 15:00 CT), not GC's 12:30 CT monthly/weekly rules. The
    seeder's getattr discovery picks up EquityIndexOptionSymbology.
    resolve_expiry_datetime with NO seeder change (backfill/seeder.py)."""
    from types import SimpleNamespace

    from booksmart.backfill.seeder import ReplaySeeder
    from booksmart.options.uoa.adv_fetcher import ADVFetcher

    # Monday 2026-07-13 12:00 UTC — inside the CME session (the seeder's
    # session gate skips trade replay on a closed market).
    now = datetime(2026, 7, 13, 12, 0, tzinfo=timezone.utc)
    engine, factory = await _uoa_replay_factory()
    try:
        async with factory() as session:
            await session.execute(
                text(
                    "INSERT INTO options_trades "
                    "(ts, symbol, underlying, exchange, price, volume, aggressor, trade_id) "
                    "VALUES (:ts, :symbol, :underlying, :exchange, :price, :volume, :aggressor, :trade_id)"
                ),
                {
                    "ts": now - timedelta(hours=1),
                    "symbol": "ESN6 C7500",
                    "underlying": "ES",
                    "exchange": "CME",
                    "price": 10.0,
                    "volume": 30,
                    "aggressor": 1,
                    "trade_id": "t-es-1",
                },
            )

        es = get_product("ES")
        detector = _CapturingDetector()
        bundle = SimpleNamespace(
            adv_fetcher=ADVFetcher(seed_per_strike=500),
            uoa_detector=detector,
            options_engine=SimpleNamespace(config=SimpleNamespace(symbol="ES")),
            uoa_symbology=es.options.uoa_source.symbology,
            uoa_contract_multiplier=es.contract_multiplier,
        )
        seeder = ReplaySeeder(factory, bundle, SimpleNamespace())
        replayed = await seeder._seed_uoa(now)
    finally:
        await engine.dispose()

    assert replayed == 1
    trade = detector.trades[0]
    # Equity resolver: 2026-07-17 15:00 America/Chicago (CDT) == 20:00 UTC.
    # GC's resolver would have produced 17:30 UTC (12:30 CT).
    assert trade.expiry == datetime(2026, 7, 17, 20, 0, tzinfo=timezone.utc)
    assert trade.contract_multiplier == 50


# ── B2/E2 recorder options rows: spec underlying + exchange-scoped capture ────
def _options_recorder(product: str):
    """Recorder wired exactly as main.py wires it (the B2/E2 resolution expression)."""
    from booksmart.recorder.capture import CaptureRecorder

    spec = get_product(product)
    _opt_spec = spec.options
    _rec_uoa_spec = getattr(_opt_spec, "uoa_source", None) or _opt_spec
    return CaptureRecorder(
        batch_writer=object(),
        nats_url="",
        options_underlying=(getattr(_rec_uoa_spec, "underlying", "") or ""),
        options_exchange=getattr(_rec_uoa_spec, "exchange", "") or "",
        instrument_exchange=spec.exchange,
        instrument_root=spec.root_symbol,
        symbology=getattr(_rec_uoa_spec, "symbology", None),
    )


def test_recorder_options_underlying_from_spec():
    assert _options_recorder("ES")._options_underlying == "ES"
    assert _options_recorder("NQ")._options_underlying == "NQ"
    # GC: spec underlying == today's env default → byte-identical rows.
    assert _options_recorder("GC")._options_underlying == "GC"


def test_recorder_options_subject_exchange_scoped():
    from booksmart.recorder.capture import CaptureRecorder

    assert _options_recorder("ES")._options_trade_subject() == "rithmic.options.trade.*.CME"
    assert _options_recorder("NQ")._options_trade_subject() == "rithmic.options.trade.*.CME"
    assert _options_recorder("GC")._options_trade_subject() == "rithmic.options.trade.*.COMEX"
    # Bare construction (tests/single-owner): legacy full wildcard, byte-compat.
    bare = CaptureRecorder(batch_writer=object(), nats_url="")
    assert bare._options_trade_subject() == "rithmic.options.trade.>"


def _option_trade_tick(symbol: str):
    from booksmart.feeds.nats_feed import (
        _K_EXCHANGE,
        _K_SSBOE,
        _K_SYMBOL,
        _K_TRADE_PRICE,
        _K_TRADE_SIZE,
        _K_TYPE,
        _TICK_TRADE,
    )

    return {
        _K_TYPE: _TICK_TRADE,
        _K_SYMBOL: symbol,
        _K_EXCHANGE: "CME",
        _K_TRADE_PRICE: 22.0,
        _K_TRADE_SIZE: 3,
        _K_SSBOE: 1_800_000_000,
    }


def test_gc_recorder_would_parse_es_daily_so_scoping_is_load_bearing():
    """E2 hazard documentation: the GC-grammar parse-gate PASSES an ES daily
    print ('E1AN6 C4400' parses as a GC week-1 weekly), so only the exchange-
    scoped subject keeps it out of a COMEX process's options_trades corpus."""
    gc_rec = _options_recorder("GC")
    row = gc_rec._options_trade_row(_option_trade_tick("E1AN6 C4400"))
    assert row is not None  # the parse-gate alone does NOT stop it…
    assert row["underlying"] == "GC"  # …and it would be stamped as a GC row.
    # The scoped subject is what excludes CME prints from a COMEX recorder.
    assert gc_rec._options_trade_subject() == "rithmic.options.trade.*.COMEX"

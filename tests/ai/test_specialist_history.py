"""Phase 8 — SpecialistHistoryProvider + the runtime history splice.

Covers:
  * per-suite renderer aggregates over seeded aiosqlite rows (liquidity /
    large_trades / options), the 12-line budget, and empty→None;
  * fail-open: a raising session factory and a missing spot both yield None;
  * the flag-off byte-identity of ``_compose_user`` (history=None ≡ today);
  * a flag-on integration: the composed liquidity user prompt carries exactly one
    ``<historical_context`` block, spliced after ``</session_evolution>``.
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone
from types import SimpleNamespace

import pytest

from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.ai.specialists.history import (
    HistoryQueryContext,
    SpecialistHistoryProvider,
)
from booksmart.ai.specialists.runtime import SpecialistRuntime
from booksmart.core import booksmart_data as bd
from booksmart.core.booksmart_data import get_bd_session
from booksmart.core.booksmart_data_models import LevelReactionModel, OiDailyModel
from booksmart.core.database import Base
from booksmart.core.event_bus import EventBus
from booksmart.core.models import (
    AbsorptionEventModel,
    HedgingPressureModel,
    LargeTradeFollowThroughModel,
    SweepEventModel,
    UOAEventModel,
)
from booksmart.feeds.bars.repository import MinuteBarModel
from booksmart.feeds.bars.series import SOURCE_HISTORY, SOURCE_LIVE

_UTC = timezone.utc
_INSTR = "GCM6"
_SPOT = 2350.0
_SESSION_DATE = date(2026, 6, 19)  # a Friday, no CME holiday nearby


def _utc(y, mo, d, h, mi) -> datetime:
    return datetime(y, mo, d, h, mi, tzinfo=_UTC)


# The public + booksmart_data tables the provider reads.
_TABLES = [
    AbsorptionEventModel.__table__,
    SweepEventModel.__table__,
    HedgingPressureModel.__table__,
    UOAEventModel.__table__,
    LargeTradeFollowThroughModel.__table__,
    MinuteBarModel.__table__,
    LevelReactionModel.__table__,
    OiDailyModel.__table__,
]


@pytest.fixture
async def history_db():
    """In-memory aiosqlite store with the P8 read tables created + empty."""
    await bd.init_booksmart_data("sqlite+aiosqlite://")
    engine = bd.get_bd_engine()
    async with engine.begin() as conn:
        await conn.run_sync(
            lambda sync_conn: Base.metadata.create_all(sync_conn, tables=_TABLES)
        )
    try:
        yield bd
    finally:
        await bd.close_booksmart_data()


async def _seed(*rows) -> None:
    async with get_bd_session() as db:
        for row in rows:
            db.add(row)


def _ctx(k=5) -> HistoryQueryContext:
    return HistoryQueryContext(
        instrument=_INSTR, spot=_SPOT, session_date=_SESSION_DATE, k_sessions=k
    )


def _provider() -> SpecialistHistoryProvider:
    return SpecialistHistoryProvider(session_factory=get_bd_session, settings=None)


# ── renderers ───────────────────────────────────────────────────────────────
def test_liquidity_block_aggregates(history_db):
    async def _run():
        # today: 2 absorption (BUY) + 1 sweep (SELL), all at price 2350 (in band).
        await _seed(
            AbsorptionEventModel(
                instrument=_INSTR, timestamp=_utc(2026, 6, 19, 14, 0),
                price_level=2350.0, volume=100, side="BUY",
                time_window_ms=1000, detection_method="RATIO",
            ),
            AbsorptionEventModel(
                instrument=_INSTR, timestamp=_utc(2026, 6, 19, 15, 0),
                price_level=2350.0, volume=100, side="BUY",
                time_window_ms=1000, detection_method="RATIO",
            ),
            SweepEventModel(
                instrument=_INSTR, timestamp=_utc(2026, 6, 19, 16, 0),
                price_level=2350.0, volume=100, side="SELL",
                time_window_ms=1000, detection_method="IMPACT",
            ),
            # prior session (6/18) absorption, rejected by an 8pt move.
            AbsorptionEventModel(
                instrument=_INSTR, timestamp=_utc(2026, 6, 18, 14, 0),
                price_level=2350.0, volume=100, side="BUY",
                time_window_ms=1000, detection_method="RATIO",
            ),
        )
        await _seed(
            # event1 (14:00) rejected: 7pt away within 10 min.
            MinuteBarModel(timestamp=_utc(2026, 6, 19, 14, 3), instrument=_INSTR,
                           exchange="COMEX", open=2350, high=2357, low=2350,
                           close=2356, volume=10, bid_volume=5, ask_volume=5,
                           num_trades=3, source="live"),
            # event2 (15:00) NOT rejected: 1pt.
            MinuteBarModel(timestamp=_utc(2026, 6, 19, 15, 3), instrument=_INSTR,
                           exchange="COMEX", open=2350, high=2351, low=2350,
                           close=2350, volume=10, bid_volume=5, ask_volume=5,
                           num_trades=3, source="live"),
            # sweep (16:00) window bar, NOT rejected: 2pt.
            MinuteBarModel(timestamp=_utc(2026, 6, 19, 16, 3), instrument=_INSTR,
                           exchange="COMEX", open=2350, high=2352, low=2349,
                           close=2350, volume=10, bid_volume=5, ask_volume=5,
                           num_trades=3, source="live"),
            # sweep 15-min follow-through bar: close 2345 (SELL sweep → +5pt).
            MinuteBarModel(timestamp=_utc(2026, 6, 19, 16, 15), instrument=_INSTR,
                           exchange="COMEX", open=2350, high=2350, low=2344,
                           close=2345, volume=10, bid_volume=5, ask_volume=5,
                           num_trades=3, source="live"),
            # prior 6/18 rejection bar: 8pt away.
            MinuteBarModel(timestamp=_utc(2026, 6, 18, 14, 3), instrument=_INSTR,
                           exchange="COMEX", open=2350, high=2358, low=2350,
                           close=2357, volume=10, bid_volume=5, ask_volume=5,
                           num_trades=3, source="live"),
        )
        await _seed(
            LevelReactionModel(created_at=_utc(2026, 6, 19, 14, 30), instrument=_INSTR,
                               price=2350.0, role="support", tier="A",
                               state="TERMINAL", scenario="S1_CONFIRMED"),
            LevelReactionModel(created_at=_utc(2026, 6, 19, 14, 40), instrument=_INSTR,
                               price=2350.0, role="support", tier="A",
                               state="TERMINAL", scenario="S2_CONFIRMED"),
            LevelReactionModel(created_at=_utc(2026, 6, 19, 14, 50), instrument=_INSTR,
                               price=2350.0, role="resistance", tier="B",
                               state="TERMINAL", scenario="S3_CONFIRMED"),
        )
        return await _provider().build_block("liquidity", _ctx())

    block = asyncio.run(_run())
    assert block is not None
    assert block.count("<historical_context") == 1
    assert 'window="today + prior 5 sessions"' in block
    assert (
        "ABSORPTION near 2345.0-2355.0: today 3 events, defender=BUY, "
        "rejected<=10min 1/3 (mean 7.0pt)" in block
    )
    assert "PRIOR 5 SESSIONS: this band absorbed in 1/5; mean rejection 8.0pt" in block
    assert "ET swept 2350.0 -> +5.0pt/15min" in block
    assert "LEVEL REACTIONS in band: tier A 1/2 held, tier B 0/1 held, traps 1" in block
    # 12-line budget respected (body lines <= 12).
    body = block.splitlines()[1:-1]
    assert len(body) <= 12


def test_large_trades_block_aggregates(history_db):
    async def _run():
        await _seed(
            LargeTradeFollowThroughModel(
                triggered_at=_utc(2026, 6, 19, 14, 0), instrument=_INSTR, side="BUY",
                stage="30m", window_end=_utc(2026, 6, 19, 14, 30), net_volume=500,
                originating_trade_id="A",
            ),
            LargeTradeFollowThroughModel(
                triggered_at=_utc(2026, 6, 19, 15, 0), instrument=_INSTR, side="SELL",
                stage="30m", window_end=_utc(2026, 6, 19, 15, 30), net_volume=-200,
                originating_trade_id="B",
            ),
            LargeTradeFollowThroughModel(
                triggered_at=_utc(2026, 6, 18, 14, 0), instrument=_INSTR, side="BUY",
                stage="30m", window_end=_utc(2026, 6, 18, 14, 30), net_volume=300,
                originating_trade_id="C",
            ),
        )
        return await _provider().build_block("large_trades", _ctx())

    block = asyncio.run(_run())
    assert block is not None
    assert (
        "META-ORDERS today: 2 (1 buy / 1 sell), follow-through 50%, mean net +150"
        in block
    )
    assert "PRIOR 5 SESSIONS: follow-through 100% (1 orders)" in block


def test_options_block_aggregates(history_db):
    async def _run():
        await _seed(
            HedgingPressureModel(timestamp=_utc(2026, 6, 19, 13, 0), symbol="GC",
                                 score=0.1, direction="BULLISH", regime="MOMENTUM"),
            HedgingPressureModel(timestamp=_utc(2026, 6, 19, 13, 10), symbol="GC",
                                 score=0.2, direction="BULLISH", regime="MOMENTUM"),
            HedgingPressureModel(timestamp=_utc(2026, 6, 19, 13, 20), symbol="GC",
                                 score=0.3, direction="BEARISH", regime="MEAN_REVERSION"),
        )
        await _seed(
            UOAEventModel(ts=_utc(2026, 6, 19, 14, 0), symbol="OG1", signal_type="BLOCK",
                          severity="HIGH", event_seq=0),
            UOAEventModel(ts=_utc(2026, 6, 19, 14, 5), symbol="OG1", signal_type="SPIKE",
                          severity="LOW", event_seq=0),
            UOAEventModel(ts=_utc(2026, 6, 19, 14, 10), symbol="OG2", signal_type="BLOCK",
                          severity="MEDIUM", event_seq=0),
        )
        exp = _utc(2026, 7, 31, 20, 0)
        await _seed(
            OiDailyModel(symbol="OG-C-2350", strike=2350, option_type="C",
                         expiration=exp, observation_date=date(2026, 6, 19),
                         open_interest=1500),
            OiDailyModel(symbol="OG-C-2350", strike=2350, option_type="C",
                         expiration=exp, observation_date=date(2026, 6, 18),
                         open_interest=1000),
            OiDailyModel(symbol="OG-P-2350", strike=2350, option_type="P",
                         expiration=exp, observation_date=date(2026, 6, 19),
                         open_interest=800),
            OiDailyModel(symbol="OG-P-2350", strike=2350, option_type="P",
                         expiration=exp, observation_date=date(2026, 6, 18),
                         open_interest=1000),
        )
        return await _provider().build_block("options", _ctx())

    block = asyncio.run(_run())
    assert block is not None
    assert (
        "HEDGING PRESSURE last 3 cycles: +0.10/BULLISH -> +0.20/BULLISH -> "
        "+0.30/BEARISH (MEAN_REVERSION)" in block
    )
    assert "UOA recurrence today: OG1 x2 (max HIGH), OG2 x1 (max MEDIUM)" in block
    assert (
        "OI SHIFT d/d near spot: calls +500, puts -200 (fresh call-side positioning)"
        in block
    )


def test_options_oi_line_omitted_when_table_empty(history_db):
    """oi_daily empty (P9 not yet writing) ⇒ the OI-shift line is omitted."""

    async def _run():
        await _seed(
            HedgingPressureModel(timestamp=_utc(2026, 6, 19, 13, 0), symbol="GC",
                                 score=0.1, direction="BULLISH", regime="MOMENTUM"),
            HedgingPressureModel(timestamp=_utc(2026, 6, 19, 13, 10), symbol="GC",
                                 score=0.2, direction="BULLISH", regime="MOMENTUM"),
            HedgingPressureModel(timestamp=_utc(2026, 6, 19, 13, 20), symbol="GC",
                                 score=0.3, direction="BULLISH", regime="MOMENTUM"),
        )
        return await _provider().build_block("options", _ctx())

    block = asyncio.run(_run())
    assert block is not None
    assert "OI SHIFT" not in block


def test_hedging_line_requires_three_cycles(history_db):
    """Fewer than 3 hedging rows ⇒ the 3-cycle line (and empty block) is omitted."""

    async def _run():
        await _seed(
            HedgingPressureModel(timestamp=_utc(2026, 6, 19, 13, 0), symbol="GC",
                                 score=0.1, direction="BULLISH", regime="MOMENTUM"),
            HedgingPressureModel(timestamp=_utc(2026, 6, 19, 13, 10), symbol="GC",
                                 score=0.2, direction="BULLISH", regime="MOMENTUM"),
        )
        return await _provider().build_block("options", _ctx())

    assert asyncio.run(_run()) is None


def test_liquidity_evening_session_event_counts_as_today(history_db):
    """An 18:00-ET-onward event belongs to the NEXT trading date's session."""

    async def _run():
        # Monday 2026-06-22's session opens Sunday 6/21 18:00 ET (22:00 UTC).
        # This 19:00 ET (23:00 UTC) absorption is in Monday's session, not "prior".
        await _seed(
            AbsorptionEventModel(
                instrument=_INSTR, timestamp=_utc(2026, 6, 21, 23, 0),
                price_level=2350.0, volume=100, side="BUY",
                time_window_ms=1000, detection_method="RATIO",
            ),
        )
        ctx = HistoryQueryContext(
            instrument=_INSTR, spot=_SPOT,
            session_date=date(2026, 6, 22), k_sessions=5,
        )
        return await _provider().build_block("liquidity", ctx)

    block = asyncio.run(_run())
    assert block is not None
    assert "today 1 events" in block


@pytest.mark.parametrize("suite", ["liquidity", "large_trades", "options"])
def test_empty_store_returns_none(history_db, suite):
    block = asyncio.run(_provider().build_block(suite, _ctx()))
    assert block is None


# ── fail-open ───────────────────────────────────────────────────────────────
def test_missing_spot_returns_none(history_db):
    ctx = HistoryQueryContext(instrument=_INSTR, spot=None,
                              session_date=_SESSION_DATE, k_sessions=5)
    assert asyncio.run(_provider().build_block("liquidity", ctx)) is None


def test_raising_session_factory_returns_none():
    @asynccontextmanager
    async def _boom():
        raise RuntimeError("postgres down")
        yield  # pragma: no cover

    provider = SpecialistHistoryProvider(session_factory=_boom, settings=None)
    for suite in ("liquidity", "large_trades", "options"):
        assert asyncio.run(provider.build_block(suite, _ctx())) is None


def test_unknown_suite_returns_none(history_db):
    assert asyncio.run(_provider().build_block("svi", _ctx())) is None


# ── runtime splice ──────────────────────────────────────────────────────────
def test_compose_user_flag_off_is_byte_identical():
    ev = '<evolution key="liquidity" ts="t">x</evolution>'
    cx = "<cross_inputs>c</cross_inputs>"
    legacy = SpecialistRuntime._compose_user(ev, cx, ())
    with_none = SpecialistRuntime._compose_user(ev, cx, (), None)
    assert with_none == legacy
    # The exact flag-off body.
    assert legacy == (
        '<session_evolution cap="6">\n'
        f"{ev}\n"
        "</session_evolution>\n"
        f"{cx}"
    )


def test_compose_user_splices_history_between_evolution_and_cross():
    ev = '<evolution key="liquidity" ts="t">x</evolution>'
    cx = "<cross_inputs>c</cross_inputs>"
    hist = '<historical_context source="booksmart_data" window="w">L</historical_context>'
    out = SpecialistRuntime._compose_user(ev, cx, (), hist)
    assert out.count("<historical_context") == 1
    assert out.index("</session_evolution>") < out.index("<historical_context")
    assert out.index("<historical_context") < out.index("<cross_inputs>")


# ── flag-on integration ─────────────────────────────────────────────────────
class _CapturingProvider:
    name = "openrouter"

    def __init__(self):
        self.user_by_key: dict[str, str] = {}

    def is_available(self) -> bool:
        return True

    async def generate(self, system_prompt, user_prompt, *, model="", **kwargs):
        del system_prompt, kwargs
        import re

        m = re.search(r'<evolution key="([^"]+)"', user_prompt)
        key = m.group(1) if m else "?"
        self.user_by_key[key] = user_prompt
        good = (
            f"SPECIALIST: {key}\n=== READ ===\nCURRENT_BIAS: LONG\n"
            "STATE: DEFENDED\nTRAJECTORY: STRENGTHENING\nCONFIDENCE: 0.7\n"
            "ONE_LINE: ok\n=== REPORT ===\nbody\n"
        )
        return AIResponse(text=good, provider=self.name, model=model or "x")


def _hist_runtime(provider):
    pm = ProviderManager(default="openrouter")
    pm.register("openrouter", provider)
    orch = AIOrchestrator(
        provider_manager=pm,
        context_engine=SimpleNamespace(),
        prompt_builder=SimpleNamespace(),
        event_bus=EventBus(),
    )
    cfg = SimpleNamespace(
        specialist_provider="openrouter",
        specialist_model="deepseek/deepseek-v4-flash:free",
        specialist_reasoning_effort="high",
        specialist_timeout_seconds=110,
        specialist_concurrency=8,
        specialist_refresh_seconds=300,
        specialist_history_sessions=5,
    )
    hp = SpecialistHistoryProvider(session_factory=get_bd_session, settings=cfg)
    return SpecialistRuntime(orch, cfg, hp)


def test_flag_on_injects_history_block_into_liquidity_prompt(history_db):
    async def _run():
        await _seed(
            AbsorptionEventModel(
                instrument=_INSTR, timestamp=_utc(2026, 6, 19, 14, 0),
                price_level=2350.0, volume=100, side="BUY",
                time_window_ms=1000, detection_method="RATIO",
            ),
        )
        provider = _CapturingProvider()
        rt = _hist_runtime(provider)
        ctx = {
            "instrument": _INSTR,
            "session": "NEW_YORK",
            "timestamp": "2026-06-19T14:00:00+00:00",
            "delta": {"last_price": _SPOT},
            "heatmap_key_levels": [{"price_zone": 2351.0, "role": "resistance"}],
        }
        await rt.generate_panel(ctx, cycle_id="c1")
        return provider.user_by_key.get("liquidity")

    user = asyncio.run(_run())
    assert user is not None
    assert user.count("<historical_context") == 1
    assert user.index("</session_evolution>") < user.index("<historical_context")


def test_flag_off_prompt_has_no_history_block(history_db):
    async def _run():
        await _seed(
            AbsorptionEventModel(
                instrument=_INSTR, timestamp=_utc(2026, 6, 19, 14, 0),
                price_level=2350.0, volume=100, side="BUY",
                time_window_ms=1000, detection_method="RATIO",
            ),
        )
        provider = _CapturingProvider()
        pm = ProviderManager(default="openrouter")
        pm.register("openrouter", provider)
        orch = AIOrchestrator(
            provider_manager=pm,
            context_engine=SimpleNamespace(),
            prompt_builder=SimpleNamespace(),
            event_bus=EventBus(),
        )
        cfg = SimpleNamespace(
            specialist_provider="openrouter",
            specialist_model="deepseek/deepseek-v4-flash:free",
            specialist_reasoning_effort="high",
            specialist_timeout_seconds=110,
            specialist_concurrency=8,
            specialist_refresh_seconds=300,
            specialist_history_sessions=5,
        )
        rt = SpecialistRuntime(orch, cfg, None)  # history_provider off
        ctx = {
            "instrument": _INSTR,
            "session": "NEW_YORK",
            "timestamp": "2026-06-19T14:00:00+00:00",
            "delta": {"last_price": _SPOT},
            "heatmap_key_levels": [{"price_zone": 2351.0, "role": "resistance"}],
        }
        await rt.generate_panel(ctx, cycle_id="c1")
        return provider.user_by_key.get("liquidity")

    user = asyncio.run(_run())
    assert user is not None
    assert "<historical_context" not in user


# ── #153: the specialist history fetch states its tape ──────────────────────
#
# `minute_bars` pools the live tape and replayed history under one `source`
# column. This is the seventh read of that table, alongside the six on
# `BarRepository`, and the sprint spec names it explicitly.


def test_specialist_history_fetch_requires_a_tape(history_db):
    """The fetch must be told which tape it reads; there is no default.

    The control runs first and from the same arguments, so the ``TypeError``
    can only be about the missing keyword and not about the rest of the call.
    """

    async def _run():
        provider = _provider()
        start, end = _utc(2026, 6, 18, 0, 0), _utc(2026, 6, 20, 0, 0)
        async with get_bd_session() as db:
            assert (
                await provider._fetch_minute_bars(
                    db, _INSTR, start, end, sources=(SOURCE_LIVE, SOURCE_HISTORY)
                )
                == []
            )
            with pytest.raises(TypeError):
                await provider._fetch_minute_bars(db, _INSTR, start, end)
            # ``sources=()`` satisfies the argument while asking for no tape at
            # all. It would return nothing forever, which reads exactly like a
            # window with no data and would be diagnosed as one.
            with pytest.raises(ValueError):
                await provider._fetch_minute_bars(db, _INSTR, start, end, sources=())

    asyncio.run(_run())


def test_specialist_history_reads_replayed_sessions_too(history_db):
    """A prior session present only as replayed history must still be read.

    This one is a characterisation test, not a red-first one: the behaviour is
    deliberately unchanged, and what the change adds is that the choice is now
    stated. It is worth keeping because the choice is not obvious. The window
    spans ``k`` prior sessions, and a session the live feed missed exists in
    ``minute_bars`` only as replayed history, so a live-only filter here would
    silently empty out whole prior sessions rather than adjust a number.

    Same seed as ``test_liquidity_block_aggregates`` with one variable moved:
    the 6/18 rejection bar is tagged ``history``. The PRIOR line must be
    identical. Under a live-only filter its mean rejection collapses.
    """

    async def _run():
        await _seed(
            AbsorptionEventModel(
                instrument=_INSTR, timestamp=_utc(2026, 6, 19, 14, 0),
                price_level=2350.0, volume=100, side="BUY",
                time_window_ms=1000, detection_method="RATIO",
            ),
            AbsorptionEventModel(
                instrument=_INSTR, timestamp=_utc(2026, 6, 18, 14, 0),
                price_level=2350.0, volume=100, side="BUY",
                time_window_ms=1000, detection_method="RATIO",
            ),
        )
        await _seed(
            MinuteBarModel(timestamp=_utc(2026, 6, 19, 14, 3), instrument=_INSTR,
                           exchange="COMEX", open=2350, high=2357, low=2350,
                           close=2356, volume=10, bid_volume=5, ask_volume=5,
                           num_trades=3, source=SOURCE_LIVE),
            # The one variable: this prior session was healed by replay.
            MinuteBarModel(timestamp=_utc(2026, 6, 18, 14, 3), instrument=_INSTR,
                           exchange="COMEX", open=2350, high=2358, low=2350,
                           close=2357, volume=10, bid_volume=5, ask_volume=5,
                           num_trades=3, source=SOURCE_HISTORY),
        )
        return await _provider().build_block("liquidity", _ctx())

    block = asyncio.run(_run())
    assert block is not None
    assert "PRIOR 5 SESSIONS: this band absorbed in 1/5; mean rejection 8.0pt" in block

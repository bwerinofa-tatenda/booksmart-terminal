"""WP7d — cross-market sibling-context block (prompt-pack §10).

Covers:
  * data-present render over seeded aiosqlite ``minute_bars`` + ``market_briefs``
    (last price, session Δ%, 20-day-pace rvol, sibling headline);
  * stale sibling (latest bar older than ``staleness_minutes``) → the unavailable
    variant with a real age and the data block omitted;
  * absent feature → zero output: ``build_brief_prompt`` default is byte-identical
    and carries no cross-market section; a populated block lands right after the
    frame;
  * fail-open: no bars / a raising session factory / a missing headline → None
    (never raises, never blocks);
  * the two prompt strings are byte-identical to ``docs/prompt-pack.md`` §10.
"""

from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, time, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pytest

from booksmart.ai import cross_context as cc
from booksmart.ai.cross_context import (
    CrossContextBinding,
    render_cross_context_block,
)
from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.core import booksmart_data as bd
from booksmart.core.booksmart_data import get_bd_session
from booksmart.core.booksmart_data_models import MarketBriefModel
from booksmart.core.contract_calendar import GCContractCalendar
from booksmart.core.database import Base
from booksmart.feeds.bars.repository import MinuteBarModel
from booksmart.products.base import MarketHoursSpec, ProductSpec

_UTC = timezone.utc
_SIBLING_INSTR = "NQZ6"


def _utc(y, mo, d, h, mi) -> datetime:
    return datetime(y, mo, d, h, mi, tzinfo=_UTC)


def _spec(product_id: str, name: str, root: str) -> ProductSpec:
    """A minimal ProductSpec with CME-equity-style ET session hours (no holidays)."""
    return ProductSpec(
        product_id=product_id,
        name=name,
        root_symbol=root,
        exchange="CME",
        tick_size=0.25,
        tick_value=5.0,
        contract_multiplier=20,
        price_decimals=2,
        unit_label="index points",
        reference_price=100.0,
        calendar=GCContractCalendar(),
        market_hours=MarketHoursSpec(
            tz=ZoneInfo("America/New_York"),
            open=time(18, 0),
            close=time(17, 0),
            daily_break=(time(17, 0), time(18, 0)),
            extra_breaks=(),
            holidays=(),
        ),
    )


_ACTIVE = _spec("ES", "E-mini S&P 500", "ES")
_SIBLING = _spec("NQ", "E-mini NASDAQ-100", "NQ")

_TABLES = [MinuteBarModel.__table__, MarketBriefModel.__table__]


@pytest.fixture
async def cc_db():
    """In-memory aiosqlite store with the WP7d read tables created + empty."""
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


def _bar(ts, close, volume, *, open_=None, instrument=_SIBLING_INSTR, source="live"):
    return MinuteBarModel(
        timestamp=ts,
        instrument=instrument,
        exchange="CME",
        open=open_ if open_ is not None else close,
        high=close,
        low=close,
        close=close,
        volume=volume,
        bid_volume=volume // 2,
        ask_volume=volume - volume // 2,
        num_trades=1,
        source=source,
    )


# now = 2026-06-18 22:30 UTC = 18:30 ET → trading date 2026-06-19; session opened
# 2026-06-18 22:00 UTC (elapsed 30 min). Prior sessions: 6/18 (opens 6/17 22:00),
# 6/17 (opens 6/16 22:00).
_NOW = _utc(2026, 6, 18, 22, 30)
_HEADLINE = "NQ constructive above 100.00; watch the 101 shelf."


async def _seed_fresh_present() -> None:
    await _seed(
        # current session (trading date 6/19), open 22:00 UTC:
        _bar(_utc(2026, 6, 18, 22, 0), 100.50, 100, open_=100.00),
        _bar(_utc(2026, 6, 18, 22, 29), 101.00, 100, open_=100.50),
        # prior session 6/18 (opens 6/17 22:00): 60+40 before the 30-min cutoff,
        # 999 after it (must NOT count toward the pace).
        _bar(_utc(2026, 6, 17, 22, 0), 100.00, 60),
        _bar(_utc(2026, 6, 17, 22, 20), 100.00, 40),
        _bar(_utc(2026, 6, 17, 23, 0), 100.00, 999),
        # prior session 6/17 (opens 6/16 22:00): 100 before the cutoff.
        _bar(_utc(2026, 6, 16, 22, 10), 100.00, 100),
    )
    await _seed(
        MarketBriefModel(
            instrument="NQ",
            content=f"{_HEADLINE}\nPRIMARY: continuation",
            session="RTH",
            generated_at=_utc(2026, 6, 18, 22, 25),
            is_weekly=False,
            brief_type="market",
        )
    )


# ── data-present variant ─────────────────────────────────────────────────────
def test_data_present_block_renders(cc_db):
    async def _run():
        await _seed_fresh_present()
        return await render_cross_context_block(
            active_spec=_ACTIVE, sibling_spec=_SIBLING, now=_NOW
        )

    block = asyncio.run(_run())
    assert block is not None
    # Header: sibling name + root, ET as-of stamp, age.
    assert block.startswith(
        "CROSS-MARKET CONTEXT — E-mini NASDAQ-100 (NQ), as of 18:29 ET (1m ago)\n"
    )
    # last price (2 decimals) + session Δ% (signed).
    assert "- Price: 101.00 (+1.00% this session)\n" in block
    # relative volume vs 20-day pace: today 200 / mean(100, 100) = 2.00x.
    assert "- Relative volume: 2.00x its 20-day pace at this time of day\n" in block
    # headline = first line of the latest NQ market_briefs row.
    assert f'- Latest NQ brief headline: "{_HEADLINE}"\n' in block
    # doctrine lines carry the active {ROOT}=ES and sibling {SIBLING_ROOT}=NQ.
    assert (
        "Doctrine: ES and NQ track the same US equity complex (correlation ≈0.9)"
        in block
    )
    assert (
        "Never import NQ price levels, walls, or targets as ES levels — "
        "structure does not translate across contracts." in block
    )
    assert "unavailable" not in block


# ── #153: both sibling reads name their tape ─────────────────────────────────
_DECOY_INSTR = "NQH7"


def test_sibling_reads_ignore_a_tape_they_did_not_name(cc_db):
    """A tape nobody named must not win the front-month resolve, nor price the block.

    ``minute_bars`` pools the live tape and replayed history, so both reads in
    ``_read_sibling`` name ``live`` and ``history`` explicitly. This seeds a decoy
    contract on a third tape, in the same window and with far more volume than the
    real one, which is what the front-month resolve ranks on. An unfiltered resolve
    picks the decoy and the whole block then vanishes from the brief.

    Each read is pinned by an input only it catches, because a decoy on a DIFFERENT
    contract cannot reach the second read at all: that one is already narrowed to
    ``instrument == front``. So the second seed is a same-contract bar on the third
    tape, later than every real one, which moves both the last price and the as-of
    stamp if the bar read does not name its tape.

    The filter is a no-op against today's data by design: production holds exactly
    two tape values (measured 2026-08-12, 295,210 history and 55,030 live, no NULL
    since the column is ``nullable=False``). What it pins is the choice, so a future
    third writer cannot silently reach these numbers. That is the whole reason the
    seeded value here is one that does not exist in production.
    """

    async def _run():
        await _seed_fresh_present()
        await _seed(
            _bar(
                _utc(2026, 6, 18, 22, 0),
                9000.00,
                500_000,
                instrument=_DECOY_INSTR,
                source="synthetic",
            ),
            _bar(
                _utc(2026, 6, 18, 22, 29),
                9001.00,
                500_000,
                instrument=_DECOY_INSTR,
                source="synthetic",
            ),
            # Same contract, third tape, later than every real bar: reaches the
            # second read only, and moves the price and the as-of stamp if it lands.
            _bar(_utc(2026, 6, 18, 22, 30), 9001.00, 500_000, source="synthetic"),
        )
        return await render_cross_context_block(
            active_spec=_ACTIVE, sibling_spec=_SIBLING, now=_NOW
        )

    block = asyncio.run(_run())
    assert block is not None
    # The real contract still wins the resolve, so the block is unchanged.
    assert block.startswith(
        "CROSS-MARKET CONTEXT — E-mini NASDAQ-100 (NQ), as of 18:29 ET (1m ago)\n"
    )
    assert "- Price: 101.00 (+1.00% this session)\n" in block
    assert "- Relative volume: 2.00x its 20-day pace at this time of day\n" in block
    # Nothing from the decoy's price ladder reaches the prompt.
    assert "9000" not in block
    assert "9001" not in block


# ── unavailable variant (stale sibling) ──────────────────────────────────────
def test_stale_sibling_renders_unavailable(cc_db):
    async def _run():
        await _seed_fresh_present()
        # 23:15 UTC — the latest bar (22:29) is now 46 min old (> 30 default).
        return await render_cross_context_block(
            active_spec=_ACTIVE,
            sibling_spec=_SIBLING,
            now=_utc(2026, 6, 18, 23, 15),
        )

    block = asyncio.run(_run())
    assert block == (
        "CROSS-MARKET CONTEXT — NQ: unavailable (last update 46m ago; freshness "
        "threshold 30m). Build the brief from ES evidence alone and do not infer "
        "anything from this absence."
    )


def test_custom_staleness_threshold(cc_db):
    async def _run():
        await _seed_fresh_present()
        # latest bar is 1 min old; a 0-min threshold makes even that stale.
        return await render_cross_context_block(
            active_spec=_ACTIVE,
            sibling_spec=_SIBLING,
            staleness_minutes=0,
            now=_NOW,
        )

    block = asyncio.run(_run())
    assert block is not None
    assert block.startswith("CROSS-MARKET CONTEXT — NQ: unavailable (last update 1m ago")
    assert "freshness threshold 0m" in block


# ── fail-open: absent data / raising factory / missing headline → None ───────
def test_no_bars_returns_none(cc_db):
    async def _run():
        # market_briefs row exists but there are no sibling bars at all.
        await _seed(
            MarketBriefModel(
                instrument="NQ",
                content="headline only",
                generated_at=_utc(2026, 6, 18, 22, 25),
                brief_type="market",
            )
        )
        return await render_cross_context_block(
            active_spec=_ACTIVE, sibling_spec=_SIBLING, now=_NOW
        )

    assert asyncio.run(_run()) is None


def test_missing_headline_returns_none(cc_db):
    async def _run():
        # fresh bars but no NQ market_briefs row → data-present cannot be honest.
        await _seed(
            _bar(_utc(2026, 6, 18, 22, 0), 100.50, 100, open_=100.00),
            _bar(_utc(2026, 6, 18, 22, 29), 101.00, 100, open_=100.50),
            _bar(_utc(2026, 6, 17, 22, 10), 100.00, 100),
        )
        return await render_cross_context_block(
            active_spec=_ACTIVE, sibling_spec=_SIBLING, now=_NOW
        )

    assert asyncio.run(_run()) is None


def test_raising_session_factory_returns_none():
    @asynccontextmanager
    async def _boom():
        raise RuntimeError("db down")
        yield  # pragma: no cover

    async def _run():
        return await render_cross_context_block(
            active_spec=_ACTIVE,
            sibling_spec=_SIBLING,
            now=_NOW,
            session_factory=_boom,
        )

    assert asyncio.run(_run()) is None


# ── CrossContextBinding delegates to the module renderer ─────────────────────
def test_binding_render_matches(cc_db):
    async def _run():
        await _seed_fresh_present()
        binding = CrossContextBinding(active_spec=_ACTIVE, sibling_spec=_SIBLING)
        direct = await render_cross_context_block(
            active_spec=_ACTIVE, sibling_spec=_SIBLING, now=_NOW
        )
        return await binding.render(now=_NOW), direct

    via_binding, direct = asyncio.run(_run())
    assert via_binding == direct
    assert via_binding is not None


# ── absent feature → zero output (GC / feature-absent byte-identity) ─────────
def _ctx() -> dict:
    return {
        "instrument": "GCM6",
        "session": "RTH",
        "timestamp": "2026-06-19T14:00:00",
        "derived": {"day_of_week": "Fri"},
    }


def test_brief_prompt_default_is_byte_identical():
    pb = PromptBuilder()
    _, default_user = pb.build_brief_prompt(_ctx())
    _, empty_user = pb.build_brief_prompt(_ctx(), cross_context="")
    assert default_user == empty_user
    assert "CROSS-MARKET CONTEXT" not in default_user


def test_brief_prompt_injects_block_after_frame():
    pb = PromptBuilder()
    block = "CROSS-MARKET CONTEXT — SIBLING\n- line"
    _, user = pb.build_brief_prompt(_ctx(), cross_context=block)
    # the block sits between the frame and the indicator sections.
    i_frame = user.index("</frame>")
    i_block = user.index("CROSS-MARKET CONTEXT")
    i_task = user.index("## Task")
    assert i_frame < i_block < i_task
    assert f"</frame>\n{block}\n\n" in user


# ── verbatim guard: module strings == prompt-pack §10 ────────────────────────
def test_prompt_strings_verbatim_from_pack():
    pack = Path(__file__).resolve().parents[2] / "docs" / "prompt-pack.md"
    if not pack.exists():  # docs/ is gitignored until WP9 — guard when present.
        pytest.skip("docs/prompt-pack.md not present")
    lines = pack.read_text(encoding="utf-8").splitlines()

    def block_after(marker: str) -> str:
        for i, line in enumerate(lines):
            if marker in line:
                j = i + 1
                while j < len(lines) and not lines[j].startswith(">"):
                    j += 1
                out = []
                while j < len(lines) and lines[j].startswith(">"):
                    ln = lines[j]
                    out.append("" if ln == ">" else (ln[2:] if ln.startswith("> ") else ln[1:]))
                    j += 1
                return "\n".join(out)
        raise AssertionError(f"marker not found: {marker}")

    assert cc._DATA_PRESENT_TEMPLATE == block_after("Data-present variant (verbatim):")
    assert cc._UNAVAILABLE_TEMPLATE == block_after("Unavailable variant (verbatim")

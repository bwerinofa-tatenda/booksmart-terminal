"""D383 - the `trades` display-floor history domain (tasks/trades-display-floor.md).

An additive `get_history` domain over `public.trades`, so the chart can draw prints
BELOW `large_trades.threshold_contracts` without moving that number. The alert gate is
calibrated for how often a phone buzzes and what the models are told is large; it was
never calibrated for what to draw, and those are different questions.

Three properties separate this domain from every other one here, and each is a test
below rather than a convention:

* Both bounds are MANDATORY. An absent floor is not defaulted, because a defaulted
  floor silently answers a different question than the one asked, and an absent window
  is a 1,433 ms unbounded scan against 52.8 ms bounded to 36 hours.
* `source = 'live'` is filtered server-side and is not a parameter. `backfill_vp` rows
  are MINUTE AGGREGATES (`orchestrator.py:1257`), 5.06 per cent of the table but 74.0
  per cent of the tail at ten lots and 97.5 per cent at two hundred, with a 4,330-lot
  maximum against live's 1,500. An aggregate drawn as a print is a lie to the trader.
  The seeder and the coverage orchestrator include those rows and are right to; only a
  display surface must not.
* `side` is stored as Rithmic's aggressor code (1 buy, 2 sell), not as the `Side` enum
  the `large_trades` wire carries. The client reads side with a `/sell/i` test, so an
  untranslated integer renders every print as a buy.
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import (
    UserSettingModel,  # noqa: F401 - ensure model registered for create_all
)
from booksmart.core.models import TradeModel
from booksmart.websocket.history_api import DOMAINS, BadRequestError, HistoryApi

BASE = datetime(2026, 6, 20, 12, 0, 0, tzinfo=timezone.utc)
SINCE = int((BASE - timedelta(hours=1)).timestamp())
BEFORE = int((BASE + timedelta(hours=1)).timestamp())


class _FakeBarRepo:
    async def resolve_front_month_instrument(self, root, start, end):
        return "GCZ6"


@pytest.fixture
async def store():
    """In-memory store with every table plus a HistoryApi, as test_history_api.py."""
    from booksmart.core import booksmart_data as bd
    from booksmart.core import (
        booksmart_data_models,  # noqa: F401
        models,  # noqa: F401
    )
    from booksmart.core.database import Base

    await bd.init_booksmart_data("sqlite+aiosqlite://")
    engine = bd.get_bd_engine()
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    api = HistoryApi(
        pg_session_factory=bd.get_bd_session,
        bd_session_factory=bd.get_bd_session,
        bar_repo=_FakeBarRepo(),
    )
    try:
        yield bd, api
    finally:
        await bd.close_booksmart_data()


async def _add(bd, *rows) -> None:
    async with bd.get_bd_session() as session:
        for row in rows:
            session.add(row)


def _trade(offset_s: float, volume: int, *, source: str = "live", side: int = 1,
           price: float = 2650.0, trade_id: str | None = None) -> TradeModel:
    ts = BASE + timedelta(seconds=offset_s)
    return TradeModel(
        ts=ts,
        instrument="GCZ6",
        price=price,
        volume=volume,
        side=side,
        aggressor_raw=side,
        trade_id=trade_id or f"GCZ6:{int(ts.timestamp())}:{volume}:{source}:{side}",
        source=source,
    )


def _ask(**overrides) -> dict:
    msg = {
        "domain": "trades",
        "instrument": "GCZ6",
        "before": BEFORE,
        "since": SINCE,
        "params": {"min_volume": 10},
    }
    msg.update(overrides)
    return msg


# -- registry ------------------------------------------------------------------


async def test_domain_registered() -> None:
    assert "trades" in DOMAINS
    spec = DOMAINS["trades"]
    assert spec.model is TradeModel
    assert spec.ts_attr == "ts"
    assert spec.store == "pg"
    assert spec.keying == "futures"
    assert spec.key_attr == "instrument"


# -- arm 1: the floor is never defaulted ---------------------------------------


async def test_min_volume_is_required(store) -> None:
    """No floor means no request. A defaulted floor would answer a different
    question than the one asked, and the caller could not tell which."""
    _, api = store
    with pytest.raises(BadRequestError, match="min_volume_required"):
        await api.get_history(_ask(params={}))
    with pytest.raises(BadRequestError, match="min_volume_required"):
        await api.get_history(_ask(params={"min_volume": 0}))
    with pytest.raises(BadRequestError, match="min_volume_required"):
        await api.get_history(_ask(params={"min_volume": "big"}))


# -- arm 2: the window is never unbounded --------------------------------------


async def test_since_is_required(store) -> None:
    """1,433 ms unbounded against 52.8 ms bounded to 36 hours (GC), 95.9 ms (ES)."""
    _, api = store
    with pytest.raises(BadRequestError, match="since_required"):
        await api.get_history(_ask(since=None))


# -- arm 3: a display surface excludes the synthetic half ----------------------


async def test_backfill_aggregates_are_excluded(store) -> None:
    bd, api = store
    await _add(
        bd,
        _trade(10, 30),
        # The shape that motivates the filter: a minute aggregate far above any real
        # print, which would draw as the largest trade on the chart.
        _trade(20, 4330, source="backfill_vp"),
        _trade(30, 45, source="backfill_vp"),
    )
    out = await api.get_history(_ask())
    assert [r["volume"] for r in out["rows"]] == [30]


# -- arm 4: the boundary is inclusive ------------------------------------------


async def test_min_volume_boundary_is_inclusive(store) -> None:
    """Sits ON the boundary, not either side of it: arms that straddle a threshold
    pin which side each case falls on, only an arm on it pins where it is."""
    bd, api = store
    await _add(bd, _trade(10, 9), _trade(20, 10), _trade(30, 11))
    out = await api.get_history(_ask())
    assert [r["volume"] for r in out["rows"]] == [10, 11]


# -- arm 5: the same-timestamp group survives the highest-cardinality domain ----


async def test_boundary_group_is_complete_and_still_filtered(store) -> None:
    """A sweep arrives as many fills inside one exchange millisecond, so this domain
    hits the D-H2 boundary-group re-fetch harder than any other. The re-fetch must
    return the WHOLE group past the limit, and must still apply the floor and the
    source filter while doing it."""
    bd, api = store
    await _add(
        bd,
        *[_trade(10, 30, trade_id=f"sweep-{i}") for i in range(3)],
        *[_trade(10, 5, trade_id=f"small-{i}") for i in range(2)],
        _trade(10, 900, source="backfill_vp", trade_id="agg"),
    )
    out = await api.get_history(_ask(limit=2))
    # limit 2 truncates the group mid-way; the re-fetch restores all three eligible
    # fills and admits neither the sub-floor pair nor the aggregate.
    assert len(out["rows"]) == 3
    assert {r["volume"] for r in out["rows"]} == {30}


# -- arm 6: the wire shape -----------------------------------------------------


async def test_wire_shape_carries_no_threshold(store) -> None:
    """There is no threshold on a trades row: the floor is the request parameter.
    Emitting it under the name `threshold` would feed `overlayFloors.observe` a
    number that is not a backend floor, which is the defect that store exists to
    prevent (frontend/src/store/overlayFloors.ts)."""
    bd, api = store
    await _add(bd, _trade(10, 30))
    out = await api.get_history(_ask())
    row = out["rows"][0]
    assert "threshold" not in row
    with open("frontend/contract/ws_contract.json", encoding="utf-8") as handle:
        fields = set(json.load(handle)["history"]["trades"])
    assert set(row.keys()) == fields


async def test_side_is_translated_to_the_large_trade_vocabulary(store) -> None:
    """Stored as Rithmic's aggressor code; the client reads side with a `/sell/i`
    test, so an untranslated 2 renders a sell as a buy."""
    bd, api = store
    await _add(bd, _trade(10, 30, side=1), _trade(20, 31, side=2))
    out = await api.get_history(_ask())
    assert [r["side"] for r in out["rows"]] == ["BUY", "SELL"]


# -- paging / page-size, the standard contract ---------------------------------


async def test_ascending_and_page_under_256kib(store) -> None:
    bd, api = store
    await _add(bd, *[_trade(i, 10 + (i % 5)) for i in range(1200)])
    out = await api.get_history(_ask(limit=1000))
    rows = out["rows"]
    assert 0 < len(rows) <= 1000
    assert [r["ts"] for r in rows] == sorted(r["ts"] for r in rows)
    assert len(json.dumps(out).encode("utf-8")) < 256 * 1024

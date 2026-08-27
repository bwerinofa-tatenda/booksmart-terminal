"""Phase 3: brief/signal history query helpers + wire normalizers."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.briefs import repository as briefs_repo
from booksmart.briefs.repository import MarketBriefModel
from booksmart.core.booksmart_data import get_bd_session
from booksmart.killzones.scheduler import _SESSION_START_HOUR_UTC
from booksmart.signals import repository as signals_repo
from booksmart.signals.repository import SignalModel
from booksmart.signals.signal_code import session_abbrev
from booksmart.websocket import serializers


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


_BASE = datetime(2026, 6, 20, 12, 0, tzinfo=timezone.utc)


async def _insert_brief(content, session, is_weekly, ts):
    # instrument is NOT NULL and list_recent_briefs scopes every read to the
    # active product (Council #8), so an unstamped row is written but unreadable.
    from booksmart.products.registry import get_active_product

    async with get_bd_session() as db:
        db.add(
            MarketBriefModel(
                instrument=get_active_product().root_symbol,
                content=content,
                session=session,
                generated_at=ts,
                is_weekly=is_weekly,
            )
        )


async def _insert_signal(code, payload, ts):
    async with get_bd_session() as db:
        db.add(
            SignalModel(
                instrument="GCM6",
                signal_type=payload.get("signal_type", "LONG"),
                confidence=payload.get("confidence"),
                trigger=None,
                signal_code=code,
                payload=payload,
                generated_at=ts,
            )
        )



async def test_list_recent_briefs_newest_first_and_limit(_init_bd):
    for i in range(3):
        await _insert_brief(f"brief {i}", "NEW_YORK", False, _BASE + timedelta(minutes=i))
    rows = await briefs_repo.list_recent_briefs(limit=2)
    assert len(rows) == 2
    assert rows[0]["content"] == "brief 2"  # newest first
    assert rows[1]["content"] == "brief 1"


async def test_get_brief_by_id_hit_and_miss(_init_bd):
    await _insert_brief("only", "LONDON", False, _BASE)
    bid = (await briefs_repo.list_recent_briefs())[0]["id"]
    assert (await briefs_repo.get_brief_by_id(bid))["content"] == "only"
    assert await briefs_repo.get_brief_by_id(999999) is None


# ── Signals ──────────────────────────────────────────────────────────────────


async def test_list_signal_sessions_groups_by_code_prefix(_init_bd):
    await _insert_signal("200626NY1", {"id": "200626NY1", "status": "ACTIVE"}, _BASE)
    await _insert_signal("200626NY2", {"id": "200626NY2", "status": "ACTIVE"}, _BASE + timedelta(minutes=5))
    await _insert_signal("200626LON1", {"id": "200626LON1", "status": "ACTIVE"}, _BASE - timedelta(hours=3))
    sessions = await signals_repo.list_signal_sessions()
    keys = [s["session"] for s in sessions]
    assert keys[0] == "200626NY"  # newest group first (NY2 at +5m)
    ny = next(s for s in sessions if s["session"] == "200626NY")
    assert ny["count"] == 2
    assert "200626LON" in keys


async def test_list_signal_sessions_groups_every_abbreviation_the_codes_can_carry(_init_bd):
    """Pins the grouping regex to `session_abbrev`, its only producer.

    SYDNEY was absent from the regex while `session_abbrev` emits SYD, so a
    signal built in the 21:00-00:00 UTC killzone was dropped from the Signal
    Lab selector with no error. Deriving the set here rather than listing it
    means a sixth session added to the scheduler fails this test.
    """
    labels = [*_SESSION_START_HOUR_UTC, "OFF_HOURS"]
    for offset, label in enumerate(labels):
        code = f"200626{session_abbrev(label)}1"
        await _insert_signal(code, {"id": code, "status": "ACTIVE"}, _BASE + timedelta(minutes=offset))
    keys = {s["session"] for s in await signals_repo.list_signal_sessions()}
    assert keys == {f"200626{session_abbrev(label)}" for label in labels}


async def test_list_signals_filters_by_session_prefix_newest_first(_init_bd):
    await _insert_signal("200626NY1", {"id": "200626NY1", "status": "ACTIVE"}, _BASE)
    await _insert_signal("200626NY2", {"id": "200626NY2", "status": "STOP_HIT"}, _BASE + timedelta(minutes=5))
    await _insert_signal("200626LON1", {"id": "200626LON1", "status": "ACTIVE"}, _BASE)
    rows = await signals_repo.list_signals("200626NY")
    assert len(rows) == 2
    assert rows[0]["payload"]["id"] == "200626NY2"  # newest first
    assert all(r["payload"]["id"].startswith("200626NY") for r in rows)


async def test_get_signal_by_code_hit_and_miss(_init_bd):
    await _insert_signal("200626NY1", {"id": "200626NY1", "status": "TARGET_HIT", "entry_price": 4825.0}, _BASE)
    row = await signals_repo.get_signal_by_code("200626NY1")
    assert row["payload"]["entry_price"] == 4825.0
    assert await signals_repo.get_signal_by_code("nope") is None


# ── Normalizers ──────────────────────────────────────────────────────────────


async def test_normalize_brief_history_shape(_init_bd):
    await _insert_brief("body", "NEW_YORK", True, _BASE)
    row = (await briefs_repo.list_recent_briefs())[0]
    out = serializers.normalize_brief_history(row)
    assert out["briefId"] == row["id"]
    assert out["isWeekly"] is True
    assert out["content"] == "body"
    assert out["session"] == "NEW_YORK"
    assert out["timestamp"].startswith("2026-06-20")


async def test_normalize_signal_summary_status_from_payload(_init_bd):
    # Row signal_type is LONG, but the payload lifecycle status is STOP_HIT;
    # the summary must report STOP_HIT (the authoritative state).
    await _insert_signal(
        "200626NY1",
        {"id": "200626NY1", "signal_type": "LONG", "status": "STOP_HIT", "confidence": "HIGH"},
        _BASE,
    )
    row = await signals_repo.get_signal_by_code("200626NY1")
    out = serializers.normalize_signal_summary(row)
    assert out["status"] == "STOP_HIT"
    assert out["signal_type"] == "LONG"
    assert out["confidence"] == "HIGH"


async def test_normalize_signal_full_shape(_init_bd):
    payload = {
        "id": "200626NY1",
        "signal_type": "LONG",
        "status": "ACTIVE",
        "entry_price": 4825.0,
        "stop_loss": 4820.0,
        "targets": [{"label": "T1", "price": 4830.0, "hit": False}],
        "bias_reasoning": "because",
        "ai_provider": "openrouter",
        "ai_model": "x",
    }
    await _insert_signal("200626NY1", payload, _BASE)
    row = await signals_repo.get_signal_by_code("200626NY1")
    out = serializers.normalize_signal_full(row)
    assert out["signal_id"] == "200626NY1"
    assert out["entry_price"] == 4825.0
    assert out["stop_loss"] == 4820.0
    assert out["targets"][0]["label"] == "T1"
    assert out["status"] == "ACTIVE"
    assert out["ai_provider"] == "openrouter"

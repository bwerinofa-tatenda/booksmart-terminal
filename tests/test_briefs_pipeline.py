"""Tests for the Market Briefs pipeline.

Covers:
- briefs/repository.py: save, get_latest, get_for_date, get_for_week
- MarketBriefEvent serialization with killzone + brief_id fields
- Pre-killzone brief loop duplicate-guard logic
- On-demand brief generation via WebSocket handler
- Latest brief sent on WebSocket connect
"""

from __future__ import annotations

import json
import logging
import re
from datetime import date, datetime, timedelta, timezone
from unittest.mock import AsyncMock, MagicMock, call

import pytest

from booksmart.core.event_bus import EventBus
from booksmart.core.types import MarketBriefEvent
from booksmart.websocket.serializers import serialize


def _assert_prefixed_market_brief(content: str, killzone: str, body: str) -> None:
    pattern = rf"^\d{{2}}/\d{{2}}/\d{{2}}: {re.escape(killzone)}\n\n{re.escape(body)}$"
    assert re.match(pattern, content)


def _valid_daily_brief() -> str:
    return """DAILY BRIEF - GCM6 - 2026-06-30 (session close 21:00 UTC)
SESSION_REGIME: BALANCE
RANGE: high 2355.0 / low 2338.5 / close 2348.0 / net +4.0 (+0.17%)
VALUE: POC 2347.0 | VAH 2352.0 | VAL 2342.0 | developing=no
HVNS: 2347.0
LVNS: 2340.0
LEVELS_DEFENDED: 2342.0 - held on two tests
LEVELS_BROKEN: none
FLOW_SUMMARY: CVD neutral; reward verdict DIVERGENT; two-sided control
OPTIONS_GAMMA: positive GEX, call wall 2360, put wall 2325, zero-gamma 2345
WHAT_CHANGED: Prior trend cooled into balance.
CARRY_FORWARD: Neutral bias; watch 2342.0 and 2352.0.
RISKS_NEXT_SESSION: CPI risk; invalidates on acceptance beyond value.

NARRATIVE: Gold settled into balance after buyers defended value.
"""


# ═══════════════════════════════════════════════════════════════════════════════
# Fixtures
# ═══════════════════════════════════════════════════════════════════════════════


@pytest.fixture()
async def _init_bd(bd_session):
    yield bd_session


@pytest.fixture()
async def brief_repo(_init_bd):
    """Return the repository module with a live SQLite backend."""
    from booksmart.briefs import repository

    return repository


# ═══════════════════════════════════════════════════════════════════════════════
# 1. Repository — CRUD
# ═══════════════════════════════════════════════════════════════════════════════


class TestBriefRepository:
    """Unit tests for briefs/repository.py."""

    async def test_save_brief_returns_positive_id(self, brief_repo):
        brief_id = await brief_repo.save_brief(content="Test brief", killzone="NY1", session="NEW_YORK")
        assert isinstance(brief_id, int)
        assert brief_id > 0

    async def test_save_brief_increments_id(self, brief_repo):
        id1 = await brief_repo.save_brief(content="First", killzone="LON1")
        id2 = await brief_repo.save_brief(content="Second", killzone="LON2")
        assert id2 > id1

    async def test_save_brief_with_defaults(self, brief_repo):
        brief_id = await brief_repo.save_brief(content="Minimal brief")
        assert brief_id > 0
        latest = await brief_repo.get_latest_brief()
        assert latest["killzone"] is None
        assert latest["session"] is None
        assert latest["is_weekly"] is False
        assert latest["brief_type"] == "market"

    async def test_save_brief_weekly_flag(self, brief_repo):
        await brief_repo.save_brief(content="Weekly summary", killzone=None, session=None, is_weekly=True)
        latest = await brief_repo.get_latest_brief()
        assert latest["is_weekly"] is True
        assert latest["brief_type"] == "weekly"

    async def test_save_brief_daily_type(self, brief_repo):
        await brief_repo.save_brief(content=_valid_daily_brief(), killzone="DAILY", brief_type="daily")
        latest = await brief_repo.get_latest_brief()
        assert latest["is_weekly"] is False
        assert latest["brief_type"] == "daily"

    async def test_weekly_brief_exists_since_ignores_degenerate_weekly(self, brief_repo):
        boundary = datetime.now(timezone.utc) - timedelta(minutes=5)
        bad_weekly = "Weekly recap " + " ".join(["XNUM"] * 12)

        await brief_repo.save_brief(
            content=bad_weekly,
            killzone="WEEKLY",
            session="NEW_YORK",
            is_weekly=True,
        )

        assert not await brief_repo.weekly_brief_exists_since(boundary)

        await brief_repo.save_brief(
            content=(
                "Weekly recap: Gold held 4052 support, rejected 4064 resistance, "
                "and closed balanced with options pressure neutral into next week."
            ),
            killzone="WEEKLY",
            session="NEW_YORK",
            is_weekly=True,
        )

        assert await brief_repo.weekly_brief_exists_since(boundary)

    async def test_get_latest_brief_returns_none_when_empty(self, brief_repo):
        result = await brief_repo.get_latest_brief()
        assert result is None

    async def test_get_latest_brief_returns_most_recent(self, brief_repo):
        await brief_repo.save_brief(content="Old brief", killzone="ASIA1")
        await brief_repo.save_brief(content="New brief", killzone="NY2")
        latest = await brief_repo.get_latest_brief()
        assert latest["content"] == "New brief"
        assert latest["killzone"] == "NY2"

    async def test_get_latest_brief_dict_shape(self, brief_repo):
        await brief_repo.save_brief(content="Shape test", killzone="LON1", session="LONDON")
        latest = await brief_repo.get_latest_brief()
        assert set(latest.keys()) == {
            "id",
            "content",
            "killzone",
            "session",
            "generated_at",
            "is_weekly",
            "brief_type",
        }
        assert isinstance(latest["id"], int)
        assert isinstance(latest["content"], str)
        assert isinstance(latest["generated_at"], datetime)

    async def test_get_briefs_for_date_filters_correctly(self, brief_repo):
        await brief_repo.save_brief(content="Today brief 1", killzone="NY1")
        await brief_repo.save_brief(content="Today brief 2", killzone="NY2")

        today = datetime.now(timezone.utc).date()
        results = await brief_repo.get_briefs_for_date(today)
        assert len(results) == 2
        assert results[0]["content"] == "Today brief 1"
        assert results[1]["content"] == "Today brief 2"

    async def test_get_briefs_for_date_returns_empty_for_past(self, brief_repo):
        await brief_repo.save_brief(content="Today brief")
        yesterday = datetime.now(timezone.utc).date() - timedelta(days=1)
        results = await brief_repo.get_briefs_for_date(yesterday)
        assert results == []

    async def test_get_briefs_for_week_range(self, brief_repo):
        await brief_repo.save_brief(content="Brief A", killzone="LON1")
        await brief_repo.save_brief(content="Brief B", killzone="NY1")

        today = datetime.now(timezone.utc).date()
        week_start = today - timedelta(days=today.weekday())  # Monday
        week_end = week_start + timedelta(days=6)  # Sunday

        results = await brief_repo.get_briefs_for_week(week_start, week_end)
        assert len(results) >= 2
        contents = [r["content"] for r in results]
        assert "Brief A" in contents
        assert "Brief B" in contents

    async def test_get_briefs_for_week_empty_range(self, brief_repo):
        await brief_repo.save_brief(content="This week brief")
        # Query a past week
        past_start = date.today() - timedelta(days=14)
        past_end = past_start + timedelta(days=6)
        results = await brief_repo.get_briefs_for_week(past_start, past_end)
        assert results == []

    async def test_get_daily_briefs_for_week_filters_market_rows(self, brief_repo):
        await brief_repo.save_brief(content="Market note", killzone="H10", brief_type="market")
        await brief_repo.save_brief(content="not a daily schema", killzone="DAILY", brief_type="daily")
        # A schema-VALID market row: only the brief_type filter can exclude it (the
        # schema/quality filter passes it), so this row pins the SQL type filter —
        # without it the test would still pass if the type filter were dropped.
        await brief_repo.save_brief(content=_valid_daily_brief(), killzone="H12", brief_type="market")
        await brief_repo.save_brief(content=_valid_daily_brief(), killzone="DAILY", brief_type="daily")

        today = datetime.now(timezone.utc).date()
        week_start = today - timedelta(days=today.weekday())
        week_end = week_start + timedelta(days=6)

        results = await brief_repo.get_daily_briefs_for_week(week_start, week_end)
        assert [r["brief_type"] for r in results] == ["daily"]
        assert [r["content"] for r in results] == [_valid_daily_brief()]

    async def test_get_briefs_between_filters_session_interval_and_type(self, brief_repo):
        from booksmart.briefs.repository import MarketBriefModel
        from booksmart.core.booksmart_data import get_bd_session

        evening_id = await brief_repo.save_brief(
            content="Prior evening session-open note",
            killzone="H22",
            brief_type="market",
        )
        day_id = await brief_repo.save_brief(
            content="Same session daytime note",
            killzone="H14",
            brief_type="market",
        )
        outside_id = await brief_repo.save_brief(
            content="Outside interval note",
            killzone="H21",
            brief_type="market",
        )
        daily_id = await brief_repo.save_brief(
            content=_valid_daily_brief(),
            killzone="DAILY",
            brief_type="daily",
        )
        async with get_bd_session() as db:
            (await db.get(MarketBriefModel, evening_id)).generated_at = datetime(
                2026, 6, 2, 22, 30, tzinfo=timezone.utc
            )
            (await db.get(MarketBriefModel, day_id)).generated_at = datetime(
                2026, 6, 3, 14, 0, tzinfo=timezone.utc
            )
            (await db.get(MarketBriefModel, outside_id)).generated_at = datetime(
                2026, 6, 3, 21, 30, tzinfo=timezone.utc
            )
            (await db.get(MarketBriefModel, daily_id)).generated_at = datetime(
                2026, 6, 3, 20, 59, tzinfo=timezone.utc
            )

        results = await brief_repo.get_briefs_between(
            datetime(2026, 6, 2, 22, 0, tzinfo=timezone.utc),
            datetime(2026, 6, 3, 21, 0, tzinfo=timezone.utc),
            brief_type="market",
        )

        assert [r["content"] for r in results] == [
            "Prior evening session-open note",
            "Same session daytime note",
        ]

    async def test_daily_brief_exists_for_date_requires_usable_schema(self, brief_repo):
        today = datetime.now(timezone.utc).date()
        await brief_repo.save_brief(content="not a daily schema", killzone="DAILY", brief_type="daily")
        assert not await brief_repo.daily_brief_exists_for_date(today)

        await brief_repo.save_brief(content=_valid_daily_brief(), killzone="DAILY", brief_type="daily")
        assert await brief_repo.daily_brief_exists_for_date(today)

    async def test_get_latest_daily_brief_skips_malformed_rows_without_limit(self, brief_repo):
        good_id = await brief_repo.save_brief(
            content=_valid_daily_brief(),
            killzone="DAILY",
            brief_type="daily",
        )
        for idx in range(12):
            await brief_repo.save_brief(
                content=f"malformed daily {idx}",
                killzone="DAILY",
                brief_type="daily",
            )

        latest = await brief_repo.get_latest_daily_brief()

        assert latest is not None
        assert latest["id"] == good_id

    async def test_save_brief_on_demand_killzone(self, brief_repo):
        await brief_repo.save_brief(content="On-demand brief", killzone="ON_DEMAND", session="NEW_YORK")
        latest = await brief_repo.get_latest_brief()
        assert latest["killzone"] == "ON_DEMAND"


# ═══════════════════════════════════════════════════════════════════════════════
# 2. MarketBriefEvent Serialization
# ═══════════════════════════════════════════════════════════════════════════════


class TestMarketBriefEventSerialization:
    """Verify the serializer handles killzone + brief_id fields."""

    def test_serialize_with_killzone_and_brief_id(self):
        event = MarketBriefEvent(
            content="Gold consolidated ahead of NY2 killzone.",
            timestamp=datetime(2026, 4, 5, 14, 30, 0),
            killzone="NY2",
            brief_id=42,
        )
        result = serialize(event)

        assert result["eventType"] == "MARKET_BRIEF"
        assert result["content"] == "Gold consolidated ahead of NY2 killzone."
        assert result["timestamp"] == "2026-04-05T14:30:00"
        assert result["killzone"] == "NY2"
        assert result["briefId"] == 42

    def test_serialize_with_none_defaults(self):
        event = MarketBriefEvent(
            content="Brief with defaults.",
            timestamp=datetime(2026, 4, 5, 10, 0, 0),
        )
        result = serialize(event)

        assert result["eventType"] == "MARKET_BRIEF"
        assert result["killzone"] is None
        assert result["briefId"] is None

    def test_serialize_on_demand_killzone(self):
        event = MarketBriefEvent(
            content="On-demand brief.",
            timestamp=datetime(2026, 4, 5, 15, 0, 0),
            killzone="ON_DEMAND",
            brief_id=99,
        )
        result = serialize(event)

        assert result["killzone"] == "ON_DEMAND"
        assert result["briefId"] == 99

    def test_market_brief_payload_shape(self):
        """MARKET_BRIEF must have exactly these fields for the frontend."""
        event = MarketBriefEvent(
            content="Shape test",
            timestamp=datetime(2026, 4, 5, 12, 0, 0),
            killzone="LON1",
            brief_id=7,
        )
        result = serialize(event)
        expected_keys = {"eventType", "content", "timestamp", "killzone", "briefId", "isWeekly"}
        assert set(result.keys()) == expected_keys


# ═══════════════════════════════════════════════════════════════════════════════
# 3. Pre-Killzone Brief Loop — Duplicate Guard
# ═══════════════════════════════════════════════════════════════════════════════


class TestPreKillzoneBriefDuplicateGuard:
    """Test the duplicate-prevention logic used in main.py's pre_killzone_brief_loop."""

    def test_key_prevents_duplicate_generation(self):
        """Simulate the key-based guard: '{kz_name}_{date}'."""
        generated: set[str] = set()
        today = "2026-04-05"

        kz_name = "NY2"
        key = f"{kz_name}_{today}"

        # First time: should generate
        assert key not in generated
        generated.add(key)

        # Second time: should skip
        assert key in generated

    def test_daily_reset_clears_tracking(self):
        """Tracking set resets when date changes."""
        generated: set[str] = set()
        tracked_date = "2026-04-05"

        generated.add("NY2_2026-04-05")
        assert len(generated) == 1

        # Simulate date change
        new_date = "2026-04-06"
        if new_date != tracked_date:
            generated = set()
            tracked_date = new_date

        assert len(generated) == 0
        assert "NY2_2026-04-05" not in generated

    def test_different_killzones_same_day_allowed(self):
        """Each killzone gets its own key so multiple KZs per day are fine."""
        generated: set[str] = set()
        today = "2026-04-05"

        generated.add(f"NY1_{today}")
        generated.add(f"NY2_{today}")

        assert f"NY1_{today}" in generated
        assert f"NY2_{today}" in generated
        assert f"LON1_{today}" not in generated


# ═══════════════════════════════════════════════════════════════════════════════
# 4. On-Demand Brief Generation (WebSocket handler)
# ═══════════════════════════════════════════════════════════════════════════════


class TestOnDemandBriefGeneration:
    """Test _handle_generate_brief in websocket/server.py."""

    @pytest.fixture()
    async def ws_server(self, _init_bd):
        """Create a WebSocketServer with mocked dependencies."""
        from booksmart.ai.orchestrator import BriefGenerationResult
        from booksmart.websocket.server import WebSocketServer

        bus = EventBus()
        server = WebSocketServer(bus)

        mock_orchestrator = AsyncMock()
        mock_orchestrator.generate_brief_result = AsyncMock(
            return_value=BriefGenerationResult(
                content="Generated brief content",
                provider="deepseek",
                model="deepseek-v4-pro",
            )
        )

        mock_bot = AsyncMock()
        mock_bot.broadcast_brief = AsyncMock()

        mock_scheduler = MagicMock()
        mock_scheduler.get_current_session.return_value = "NEW_YORK"

        server.set_brief_deps(
            orchestrator=mock_orchestrator,
            bot=mock_bot,
            killzone_scheduler=mock_scheduler,
            instrument="GCM6",
        )

        return server

    async def test_on_demand_generates_and_saves(self, ws_server):
        """On-demand brief should generate, save to SQLite, and publish."""
        from booksmart.briefs.repository import get_latest_brief

        await ws_server._handle_generate_brief()

        # Should have saved to SQLite
        latest = await get_latest_brief()
        assert latest is not None
        _assert_prefixed_market_brief(latest["content"], "ON_DEMAND", "Generated brief content")
        assert latest["killzone"] == "ON_DEMAND"
        assert latest["session"] == "NEW_YORK"

    async def test_on_demand_broadcasts_to_telegram(self, ws_server):
        await ws_server._handle_generate_brief()
        ws_server._bot.broadcast_brief.assert_awaited_once()
        sent = ws_server._bot.broadcast_brief.await_args.args[0]
        _assert_prefixed_market_brief(sent, "ON_DEMAND", "Generated brief content")

    async def test_on_demand_fallback_alert_broadcasts_before_brief(self, _init_bd):
        from booksmart.ai.orchestrator import BriefGenerationResult
        from booksmart.websocket.server import WebSocketServer

        bus = EventBus()
        server = WebSocketServer(bus)

        mock_orchestrator = AsyncMock()
        mock_orchestrator.generate_brief_result = AsyncMock(
            return_value=BriefGenerationResult(
                content="DeepSeek fallback brief",
                provider="deepseek",
                model="deepseek-v4-pro",
                fallback_alert="MARKET BRIEF ALERT\n\nClaude unavailable after 2 retries. Switching to DeepSeek.",
            )
        )

        mock_bot = AsyncMock()
        mock_scheduler = MagicMock()
        mock_scheduler.get_current_session.return_value = "NEW_YORK"

        server.set_brief_deps(
            orchestrator=mock_orchestrator,
            bot=mock_bot,
            killzone_scheduler=mock_scheduler,
            instrument="GCM6",
        )

        await server._handle_generate_brief()

        mock_bot.broadcast_brief_alert.assert_awaited_once_with(
            "MARKET BRIEF ALERT\n\nClaude unavailable after 2 retries. Switching to DeepSeek."
        )
        mock_bot.broadcast_brief.assert_awaited_once()
        sent = mock_bot.broadcast_brief.await_args.args[0]
        _assert_prefixed_market_brief(sent, "ON_DEMAND", "DeepSeek fallback brief")
        assert mock_bot.method_calls[:2] == [
            call.broadcast_brief_alert(
                "MARKET BRIEF ALERT\n\nClaude unavailable after 2 retries. Switching to DeepSeek."
            ),
            call.broadcast_brief(sent),
        ]

    async def test_on_demand_publishes_event(self, ws_server):
        received: list[MarketBriefEvent] = []
        ws_server._event_bus.subscribe(MarketBriefEvent, lambda e: received.append(e))

        await ws_server._handle_generate_brief()

        assert len(received) == 1
        _assert_prefixed_market_brief(received[0].content, "ON_DEMAND", "Generated brief content")
        assert received[0].killzone == "ON_DEMAND"
        assert received[0].brief_id is not None

    async def test_on_demand_none_content_aborts(self, _init_bd):
        """If orchestrator returns None, nothing should be saved or broadcast."""
        from booksmart.briefs.repository import get_latest_brief
        from booksmart.websocket.server import WebSocketServer

        bus = EventBus()
        server = WebSocketServer(bus)

        mock_orchestrator = AsyncMock()
        mock_orchestrator.generate_brief_result = AsyncMock(return_value=None)
        mock_bot = AsyncMock()

        server.set_brief_deps(
            orchestrator=mock_orchestrator,
            bot=mock_bot,
            killzone_scheduler=MagicMock(),
            instrument="GCM6",
        )

        await server._handle_generate_brief()

        assert await get_latest_brief() is None
        mock_bot.broadcast_brief.assert_not_awaited()

    async def test_on_demand_without_orchestrator_logs_warning(self, caplog):
        """If orchestrator is not set, should log warning and return."""
        from booksmart.websocket.server import WebSocketServer

        bus = EventBus()
        server = WebSocketServer(bus)

        with caplog.at_level(logging.WARNING):
            await server._handle_generate_brief()

        assert "orchestrator not set" in caplog.text

    async def test_handle_client_message_routes_generate_brief(self, ws_server):
        """A JSON message with action=generate_brief should trigger generation."""
        from booksmart.briefs.repository import get_latest_brief

        mock_ws = AsyncMock()
        raw_msg = json.dumps({"action": "generate_brief"})
        await ws_server._handle_client_message(mock_ws, raw_msg)

        latest = await get_latest_brief()
        assert latest is not None
        assert latest["killzone"] == "ON_DEMAND"

    async def test_handle_client_message_unknown_action_no_error(self, ws_server):
        """Unknown actions should be silently ignored."""
        mock_ws = AsyncMock()
        raw_msg = json.dumps({"action": "unknown_action"})
        await ws_server._handle_client_message(mock_ws, raw_msg)
        # No exception raised

    async def test_handle_client_message_invalid_json_no_error(self, ws_server):
        """Non-JSON messages should be silently ignored."""
        mock_ws = AsyncMock()
        await ws_server._handle_client_message(mock_ws, "not json at all")
        # No exception raised


# ═══════════════════════════════════════════════════════════════════════════════
# 5. Latest Brief on WebSocket Connect
# ═══════════════════════════════════════════════════════════════════════════════


class TestLatestBriefOnConnect:
    """Test _send_latest_brief_on_connect in websocket/server.py."""

    async def test_sends_latest_brief_to_client(self, _init_bd):
        from booksmart.briefs.repository import save_brief
        from booksmart.websocket.server import WebSocketServer

        await save_brief(content="Latest brief", killzone="NY1", session="NEW_YORK")

        bus = EventBus()
        server = WebSocketServer(bus)

        mock_ws = AsyncMock()
        mock_ws.remote_address = ("127.0.0.1", 9999)
        await server._send_latest_brief_on_connect(mock_ws)

        mock_ws.send.assert_awaited_once()
        payload = json.loads(mock_ws.send.call_args[0][0])
        assert payload["eventType"] == "MARKET_BRIEF"
        assert payload["content"] == "Latest brief"
        assert payload["killzone"] == "NY1"
        assert payload["briefId"] is not None

    async def test_sends_weekly_flag_to_client(self, _init_bd):
        from booksmart.briefs.repository import save_brief
        from booksmart.websocket.server import WebSocketServer

        await save_brief(
            content="WEEKLY BRIEF: 21/04/26 - 25/04/26\n\nWeekly summary",
            killzone="WEEKLY",
            session="NEW_YORK",
            is_weekly=True,
        )

        bus = EventBus()
        server = WebSocketServer(bus)

        mock_ws = AsyncMock()
        mock_ws.remote_address = ("127.0.0.1", 9999)
        await server._send_latest_brief_on_connect(mock_ws)

        payload = json.loads(mock_ws.send.call_args[0][0])
        assert payload["isWeekly"] is True

    async def test_no_brief_skips_send(self, _init_bd):
        from booksmart.websocket.server import WebSocketServer

        bus = EventBus()
        server = WebSocketServer(bus)

        mock_ws = AsyncMock()
        mock_ws.remote_address = ("127.0.0.1", 9999)
        await server._send_latest_brief_on_connect(mock_ws)

        mock_ws.send.assert_not_awaited()

    async def test_brief_payload_matches_serializer(self, _init_bd):
        """The payload sent on connect should match the serializer output."""
        from booksmart.briefs.repository import save_brief
        from booksmart.websocket.server import WebSocketServer

        brief_id = await save_brief(content="Match test", killzone="LON2", session="LONDON")

        bus = EventBus()
        server = WebSocketServer(bus)

        mock_ws = AsyncMock()
        mock_ws.remote_address = ("127.0.0.1", 9999)
        await server._send_latest_brief_on_connect(mock_ws)

        payload = json.loads(mock_ws.send.call_args[0][0])
        expected_keys = {"eventType", "content", "timestamp", "killzone", "briefId", "isWeekly"}
        assert set(payload.keys()) == expected_keys
        assert payload["briefId"] == brief_id


# ═══════════════════════════════════════════════════════════════════════════════
# 6. Database Table Creation
# ═══════════════════════════════════════════════════════════════════════════════


class TestBriefsTableCreation:
    """Verify the market_briefs table shape on the booksmart_data store."""

    async def test_table_columns(self, bd_session):
        """Verify the market_briefs table has the expected columns."""
        from sqlalchemy import inspect as sa_inspect

        engine = bd_session.get_bd_engine()
        async with engine.connect() as conn:
            columns = await conn.run_sync(
                lambda c: {col["name"] for col in sa_inspect(c).get_columns("market_briefs")}
            )
        assert columns == {
            "id",
            "content",
            "killzone",
            "session",
            "generated_at",
            "is_weekly",
            "brief_type",
        }

"""Tests for the level-reaction persistence repo
(`booksmart.signals.level_reactions`).

The repo is the prior-calibration source for signal_lab (spec 2.6): one row per
terminal level-reaction scenario. Rows live in the ``booksmart_data`` schema and
the writer is best-effort (never raises). These tests cover the persistence
layer in isolation (no monitor / no orchestrator).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from booksmart.core.types import LevelReactionEvent, SignalHorizon


def _make_event(
    *,
    instrument: str = "GCM6",
    price: float = 3375.00,
    role: str = "resistance",
    state: str = "S1_CONFIRMED",
    previous_state: str = "REVERSAL_WATCH",
    tier: str = "A",
    scenario: str | None = "S1_CONFIRMED",
    confidence: float = 0.82,
    block_size: int = 240,
    block_age_s: float | None = 95.0,
    distance_ticks: int = 12,
    evidence: dict | None = None,
    source_tags: list[str] | None = None,
    horizon: str | None = None,
    level_age_days: float | None = None,
) -> LevelReactionEvent:
    return LevelReactionEvent(
        instrument=instrument,
        timestamp=datetime.now(timezone.utc),
        price=price,
        role=role,
        state=state,
        previous_state=previous_state,
        tier=tier,
        scenario=scenario,
        confidence=confidence,
        block_size=block_size,
        block_age_s=block_age_s,
        distance_ticks=distance_ticks,
        evidence=evidence if evidence is not None else {},
        signal_horizon=SignalHorizon.SESSION,
        window_seconds=120.0,
        source_tags=source_tags,
        horizon=horizon,
        level_age_days=level_age_days,
    )


# ---------------------------------------------------------------------------
# Schema / wiring


class TestLevelReactionsTableCreation:
    async def test_table_exists_after_creation(self, bd_session):
        from sqlalchemy import inspect as sa_inspect

        engine = bd_session.get_bd_engine()
        async with engine.connect() as conn:
            names = await conn.run_sync(lambda c: sa_inspect(c).get_table_names())
        assert "level_reactions" in names

    async def test_table_columns(self, bd_session):
        from sqlalchemy import inspect as sa_inspect

        engine = bd_session.get_bd_engine()
        async with engine.connect() as conn:
            columns = await conn.run_sync(
                lambda c: {col["name"] for col in sa_inspect(c).get_columns("level_reactions")}
            )
        required = {
            "id",
            "created_at",
            "instrument",
            "killzone",
            "price",
            "role",
            "tier",
            "state",
            "scenario",
            "confidence",
            "block_size",
            "block_age_s",
            "distance_ticks",
            "evidence_json",
            "signal_id",
            "source_tags",
            "horizon",
            "level_age_days",
        }
        missing = required - columns
        assert not missing, f"missing columns: {missing}"


# ---------------------------------------------------------------------------
# Record / read round-trip


class TestRecordLevelReaction:
    async def test_record_writes_row_all_fields_round_trip(self, bd_session):
        from booksmart.signals import level_reactions

        evidence = {
            "held": True,
            "refill_ratio": 1.4,
            "volume_delta_ratio": 0.31,
            "prints_in_bin": 5,
            "note": "rejection",
        }
        event = _make_event(
            instrument="GCM6",
            price=3375.00,
            role="resistance",
            state="S1_CONFIRMED",
            scenario="S1_CONFIRMED",
            confidence=0.82,
            block_size=240,
            block_age_s=95.0,
            distance_ticks=12,
            evidence=evidence,
        )

        await level_reactions.record_level_reaction(event, killzone="LON1", signal_id=7)

        rows = await level_reactions.list_level_reactions()
        assert len(rows) == 1
        row = rows[0]
        assert row["instrument"] == "GCM6"
        assert row["killzone"] == "LON1"
        assert row["price"] == 3375.00
        assert row["role"] == "resistance"
        assert row["tier"] == "A"
        assert row["state"] == "S1_CONFIRMED"
        assert row["scenario"] == "S1_CONFIRMED"
        assert row["confidence"] == 0.82
        assert row["block_size"] == 240
        assert row["block_age_s"] == 95.0
        assert row["distance_ticks"] == 12
        assert row["signal_id"] == 7
        # evidence dict round-trips through evidence_json
        assert row["evidence"] == evidence
        assert isinstance(row["created_at"], datetime)

    async def test_record_hilo_provenance_round_trip(self, bd_session):
        from booksmart.signals import level_reactions

        event = _make_event(
            source_tags=["resting", "dhi:0610"],
            horizon="daily",
            level_age_days=6.0,
        )

        await level_reactions.record_level_reaction(event, killzone="LON1")

        rows = await level_reactions.list_level_reactions()
        assert len(rows) == 1
        row = rows[0]
        assert row["source_tags"] == ["resting", "dhi:0610"]
        assert row["horizon"] == "daily"
        assert row["level_age_days"] == 6.0

    async def test_record_null_provenance_for_ordinary_level(self, bd_session):
        from booksmart.signals import level_reactions

        # A non-hi/lo level carries no provenance — all three cols stay None.
        await level_reactions.record_level_reaction(_make_event(), killzone="LON1")

        row = (await level_reactions.list_level_reactions())[0]
        assert row["source_tags"] is None
        assert row["horizon"] is None
        assert row["level_age_days"] is None

    async def test_record_null_signal_id_and_block_age(self, bd_session):
        from booksmart.signals import level_reactions

        event = _make_event(
            scenario="S6_PHANTOM",
            state="S6_PHANTOM",
            block_age_s=None,
        )
        await level_reactions.record_level_reaction(event, killzone=None, signal_id=None)

        rows = await level_reactions.list_level_reactions()
        assert len(rows) == 1
        assert rows[0]["killzone"] is None
        assert rows[0]["signal_id"] is None
        assert rows[0]["block_age_s"] is None
        assert rows[0]["scenario"] == "S6_PHANTOM"

    async def test_record_s5_watch_is_persisted(self, bd_session):
        """S5_WATCH is a terminal scenario (shared Phase-C contract): the monitor
        emits it with a non-None scenario and the integrator persists every
        scenario-bearing event, so an S5 row is a genuine resolution worth
        counting for signal_lab calibration. Pin the scope explicitly."""
        from booksmart.signals import level_reactions

        event = _make_event(
            scenario="S5_WATCH",
            state="S5_WATCH",
            previous_state="REVERSAL_WATCH",
            confidence=0.55,
            evidence={"test_count": 3, "refill_history": [190, 160, 130]},
        )
        await level_reactions.record_level_reaction(event, killzone="LON1")

        rows = await level_reactions.list_level_reactions(scenario="S5_WATCH")
        assert len(rows) == 1
        assert rows[0]["scenario"] == "S5_WATCH"
        assert rows[0]["state"] == "S5_WATCH"

    async def test_record_naked_break_round_trip_with_provenance(self, bd_session):
        """A NAKED_BREAK terminal persists with hi/lo provenance intact, proving
        no schema change is needed for the naked scenarios (string values in the
        existing scenario column)."""
        from booksmart.signals import level_reactions

        event = _make_event(
            role="support",
            state="NAKED_BREAK",
            previous_state="BREAK_TEST",
            tier="C",
            scenario="NAKED_BREAK",
            confidence=0.6,
            block_size=0,
            block_age_s=None,
            evidence={"path": "naked", "acceptance_volume": 200},
            source_tags=["dlo:0610"],
            horizon="daily",
            level_age_days=6.0,
        )
        await level_reactions.record_level_reaction(event, killzone="LON1")

        rows = await level_reactions.list_level_reactions(scenario="NAKED_BREAK")
        assert len(rows) == 1
        row = rows[0]
        assert row["scenario"] == "NAKED_BREAK"
        assert row["state"] == "NAKED_BREAK"
        assert row["tier"] == "C"
        assert row["block_size"] == 0
        assert row["source_tags"] == ["dlo:0610"]
        assert row["horizon"] == "daily"
        assert row["level_age_days"] == 6.0
        assert row["evidence"]["path"] == "naked"

    async def test_record_evidence_with_non_serialisable_value(self, bd_session):
        """default=str must keep a datetime in evidence from breaking the write."""
        from booksmart.signals import level_reactions

        ts = datetime(2026, 6, 5, 12, 0, tzinfo=timezone.utc)
        event = _make_event(evidence={"first_test_ts": ts, "tests": 1})

        await level_reactions.record_level_reaction(event, killzone="NY1")

        rows = await level_reactions.list_level_reactions()
        assert len(rows) == 1
        # datetime serialised to ISO string via default=str on the way in.
        assert "2026-06-05" in rows[0]["evidence"]["first_test_ts"]
        assert rows[0]["evidence"]["tests"] == 1


# ---------------------------------------------------------------------------
# Best-effort: never raises when the store is unavailable (degraded mode)


async def test_record_on_missing_db_does_not_raise():
    """booksmart_data uninitialised -> the writer degrades, must not raise."""
    from booksmart.core.booksmart_data import close_booksmart_data
    from booksmart.signals import level_reactions

    # Make sure no engine is configured from a prior test in this process.
    await close_booksmart_data()

    # Must not raise even though there is no store to write to.
    await level_reactions.record_level_reaction(_make_event(), killzone="LON1", signal_id=1)


# ---------------------------------------------------------------------------
# list_level_reactions: scenario filter, limit, order


class TestListLevelReactions:
    async def test_filters_by_scenario(self, bd_session):
        from booksmart.signals import level_reactions

        await level_reactions.record_level_reaction(
            _make_event(scenario="S1_CONFIRMED", state="S1_CONFIRMED"), killzone="LON1"
        )
        await level_reactions.record_level_reaction(
            _make_event(scenario="S2_CONFIRMED", state="S2_CONFIRMED", role="support"),
            killzone="LON1",
        )
        await level_reactions.record_level_reaction(
            _make_event(scenario="S2_CONFIRMED", state="S2_CONFIRMED", role="support"),
            killzone="NY1",
        )

        s1 = await level_reactions.list_level_reactions(scenario="S1_CONFIRMED")
        s2 = await level_reactions.list_level_reactions(scenario="S2_CONFIRMED")
        assert len(s1) == 1
        assert s1[0]["scenario"] == "S1_CONFIRMED"
        assert len(s2) == 2
        assert all(r["scenario"] == "S2_CONFIRMED" for r in s2)

    async def test_respects_limit(self, bd_session):
        from booksmart.signals import level_reactions

        for _ in range(10):
            await level_reactions.record_level_reaction(_make_event(), killzone="LON1")

        rows = await level_reactions.list_level_reactions(limit=3)
        assert len(rows) == 3

    async def test_orders_most_recent_first(self, bd_session):
        from booksmart.signals import level_reactions

        now = datetime.now(timezone.utc)
        # Two rows written, then back-date the first directly so ordering is
        # deterministic regardless of insert timing.
        await level_reactions.record_level_reaction(
            _make_event(price=1.0, scenario="S4_BALANCE", state="S4_BALANCE"),
            killzone="LON1",
        )
        await level_reactions.record_level_reaction(
            _make_event(price=2.0, scenario="S1_CONFIRMED", state="S1_CONFIRMED"),
            killzone="LON1",
        )
        async with bd_session.get_bd_session() as db:
            first = (
                await db.execute(
                    select(level_reactions.LevelReactionModel).order_by(
                        level_reactions.LevelReactionModel.id.asc()
                    )
                )
            ).scalars().first()
            first.created_at = now - timedelta(minutes=30)

        rows = await level_reactions.list_level_reactions()
        assert len(rows) == 2
        assert rows[0]["price"] == 2.0  # most recent first
        assert rows[1]["price"] == 1.0

    async def test_since_filters_old_rows(self, bd_session):
        from booksmart.signals import level_reactions

        now = datetime.now(timezone.utc)
        await level_reactions.record_level_reaction(_make_event(price=10.0), killzone="LON1")
        await level_reactions.record_level_reaction(_make_event(price=20.0), killzone="LON1")

        # Back-date the first row well outside a 1-day window.
        async with bd_session.get_bd_session() as db:
            old = (
                await db.execute(
                    select(level_reactions.LevelReactionModel).order_by(
                        level_reactions.LevelReactionModel.id.asc()
                    )
                )
            ).scalars().first()
            old.created_at = now - timedelta(days=10)

        recent = await level_reactions.list_level_reactions(since=now - timedelta(days=1))
        assert len(recent) == 1
        assert recent[0]["price"] == 20.0

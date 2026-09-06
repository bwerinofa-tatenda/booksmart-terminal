"""Tests for the signal-attempt persistence repo (`booksmart.signals.attempts`).

The repo is the foundation for Phase 2 measurement of the signal pipeline.
Every call to `AIOrchestrator.generate_signal` produces one row here; these
tests cover the persistence layer in isolation (no orchestrator).
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest

# Schema / wiring


class TestSignalAttemptsTableCreation:
    async def test_table_exists_after_creation(self, bd_session):
        """`signal_attempts` table is created by the bd_session fixture."""
        from sqlalchemy import inspect as sa_inspect

        engine = bd_session.get_bd_engine()
        async with engine.connect() as conn:
            names = await conn.run_sync(lambda c: sa_inspect(c).get_table_names())
        assert "signal_attempts" in names

    async def test_table_columns(self, bd_session):
        """Verify the expected columns are present."""
        from sqlalchemy import inspect as sa_inspect

        engine = bd_session.get_bd_engine()
        async with engine.connect() as conn:
            columns = await conn.run_sync(
                lambda c: {col["name"] for col in sa_inspect(c).get_columns("signal_attempts")}
            )
        required = {
            "id",
            "created_at",
            "instrument",
            "outcome",
            "signal_id",
            "signal_type",
            "confidence",
            "failed_gate",
            "veto_reason",
            "error_class",
            "macro_provider",
            "macro_model",
            "micro_provider",
            "micro_model",
            "latency_ms",
            "context_payload",
            "context_payload_size_bytes",
            "suppressed_duplicate",
            # D377(1). Availability of the volatility floor, recorded on the
            # ATTEMPT rather than only on the emitted signal.
            "atr_points",
            # D520. WHY the value is absent, beside the value, so a NULL is
            # readable without going to a log that has already rotated.
            "atr_reason",
        }
        missing = required - columns
        assert not missing, f"missing columns: {missing}"


# Record / read round-trip


class TestRecordAttempt:
    async def test_record_emitted_returns_positive_id(self, bd_session):
        from booksmart.signals import attempts

        attempt_id = await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_EMITTED,
            context={"foo": "bar", "session": {"name": "LONDON"}},
            signal_type="LONG",
            confidence="MEDIUM",
        )
        assert attempt_id > 0

    async def test_record_emitted_round_trips_string_signal_id(self, bd_session):
        from booksmart.signals import attempts

        await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_EMITTED,
            signal_id="050626NY1",
            signal_type="LONG",
            confidence="HIGH",
        )

        rows = await attempts.list_attempts()
        assert len(rows) == 1
        assert rows[0].signal_id == "050626NY1"

    async def test_record_no_signal_with_failed_gate(self, bd_session):
        from booksmart.signals import attempts

        attempt_id = await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_NO_SIGNAL,
            signal_type="NO_SIGNAL",
            failed_gate="GATE_4b",
        )
        assert attempt_id > 0

        rows = await attempts.list_attempts()
        assert len(rows) == 1
        assert rows[0].outcome == attempts.OUTCOME_NO_SIGNAL
        assert rows[0].failed_gate == "GATE_4b"

    async def test_record_vetoed_with_reason(self, bd_session):
        from booksmart.signals import attempts

        await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_VETOED,
            signal_type="LONG",
            confidence="HIGH",
            veto_reason="insufficient_frameworks",
        )

        rows = await attempts.list_attempts()
        assert rows[0].outcome == attempts.OUTCOME_VETOED
        assert rows[0].veto_reason == "insufficient_frameworks"

    async def test_record_pipeline_error(self, bd_session):
        from booksmart.signals import attempts

        await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_PIPELINE_ERROR,
            error_class="TimeoutError",
        )

        rows = await attempts.list_attempts()
        assert rows[0].outcome == attempts.OUTCOME_PIPELINE_ERROR
        assert rows[0].error_class == "TimeoutError"

    async def test_invalid_outcome_raises(self, bd_session):
        from booksmart.signals import attempts

        with pytest.raises(ValueError, match="Invalid signal-attempt outcome"):
            await attempts.record_attempt(
                instrument="GCM6",
                outcome="WAT",
            )


# Context payload (gzip)


class TestContextPayload:
    async def test_payload_round_trip_dict(self, bd_session):
        from booksmart.signals import attempts

        ctx = {
            "session": {"name": "LONDON"},
            "macro": {"holiday": None, "regime": "BULLISH"},
            "indicators": {"svi": "TRENDING_LONG", "delta": 0.42},
            "list_field": [1, 2, 3, "abc"],
        }
        attempt_id = await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_EMITTED,
            context=ctx,
            signal_type="LONG",
            confidence="HIGH",
        )

        restored = await attempts.get_attempt_context(attempt_id)
        assert restored == ctx

    async def test_payload_handles_none_context(self, bd_session):
        from booksmart.signals import attempts

        attempt_id = await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_NO_SIGNAL,
            context=None,
        )

        assert await attempts.get_attempt_context(attempt_id) is None
        rows = await attempts.list_attempts()
        assert rows[0].context_payload_size_bytes is None

    async def test_payload_size_recorded(self, bd_session):
        from booksmart.signals import attempts

        ctx = {"key": "x" * 1000}
        attempt_id = await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_EMITTED,
            context=ctx,
        )
        rows = await attempts.list_attempts()
        assert rows[0].id == attempt_id
        # Raw size should reflect the 1000-byte string plus JSON overhead.
        assert rows[0].context_payload_size_bytes is not None
        assert rows[0].context_payload_size_bytes >= 1000

    async def test_payload_handles_non_serialisable_gracefully(self, bd_session):
        """Context with non-JSON-serialisable values should not raise."""
        from booksmart.signals import attempts

        # Object that defaults to str via default=str
        ctx = {"ts": datetime(2026, 5, 16, 12, 0, tzinfo=timezone.utc)}
        attempt_id = await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_EMITTED,
            context=ctx,
        )
        restored = await attempts.get_attempt_context(attempt_id)
        # datetime serialised to ISO string via default=str
        assert restored is not None
        assert "2026-05-16" in restored["ts"]


# D377(1): ATR availability, recorded per attempt


class TestAttemptRecordsATR:
    """The volatility floor's availability belongs on every attempt.

    F6 asked how often ``MinuteBarATR.atr_points`` returns None, per product per
    hour. It could only be answered from the 38 emitted signals over five days,
    against 2,015 poll instants that produced an attempt row: a 1.9 % sample.
    That sample is biased in the worst possible direction, because a missing ATR
    may itself suppress emission, so the emitted rows over-represent exactly the
    instants where the ATR was present. Recording it on the attempt makes the
    sample complete.
    """

    async def test_atr_points_round_trips(self, bd_session):
        from booksmart.signals import attempts

        attempt_id = await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_EMITTED,
            atr_points=1.2345,
        )
        rows = await attempts.list_attempts()
        assert rows[0].id == attempt_id
        assert rows[0].atr_points == pytest.approx(1.2345)

    async def test_atr_reason_round_trips(self, bd_session):
        """The reason is stored beside the value and read back unchanged.

        Deliberately no validation on this column: a reason nobody has seen
        before is the finding, and raising on the emission path to reject one
        would cost the signal rather than the label.
        """
        from booksmart.signals import attempts

        attempt_id = await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_NO_SIGNAL,
            atr_reason="THIN",
        )
        rows = await attempts.list_attempts()
        assert rows[0].id == attempt_id
        assert rows[0].atr_reason == "THIN"
        assert rows[0].atr_points is None

    async def test_atr_points_defaults_to_null(self, bd_session):
        """Absent means absent. NULL is the finding, not a value to fill in.

        A server default or a 0.0 stand-in would erase the distinction the
        column exists to measure, and 0.0 is a legal ATR reading besides.
        """
        from booksmart.signals import attempts

        await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_NO_SIGNAL,
        )
        rows = await attempts.list_attempts()
        assert rows[0].atr_points is None

    async def test_atr_points_recorded_on_non_emitted_outcomes(self, bd_session):
        """The whole point: NO_SIGNAL and VETOED rows carry it too.

        If this only worked on EMITTED it would reproduce the 1.9 % sample the
        column exists to replace, and it would look like it was working.
        """
        from booksmart.signals import attempts

        for outcome in (
            attempts.OUTCOME_NO_SIGNAL,
            attempts.OUTCOME_VETOED,
            attempts.OUTCOME_PIPELINE_ERROR,
        ):
            await attempts.record_attempt(
                instrument="GCM6",
                outcome=outcome,
                atr_points=0.75,
            )
        rows = await attempts.list_attempts()
        assert len(rows) == 3
        assert {r.outcome for r in rows} == {
            attempts.OUTCOME_NO_SIGNAL,
            attempts.OUTCOME_VETOED,
            attempts.OUTCOME_PIPELINE_ERROR,
        }
        assert all(r.atr_points == pytest.approx(0.75) for r in rows), [
            (r.outcome, r.atr_points) for r in rows
        ]

    async def test_staging_attempt_stores_the_atr_too(self, bd_session):
        """The shadow mirror carries it, because it is reached the same way.

        ``staging_signal_attempts`` is a faithful parallel copy of the prod
        table and the shadow orchestrator writes it through the SAME
        ``_record_attempt_safely`` choke point, so the kwarg reaches
        ``record_staging_attempt`` whether or not anyone intended it to. Given
        it must be accepted, it must also be stored: a writer that took the
        argument and dropped it would leave every staging row NULL, and a
        prod-versus-shadow parity read on this column would report that the
        shadow pipeline never had an ATR. That is a false finding of exactly
        the kind D377 exists to prevent.
        """
        from sqlalchemy import select

        from booksmart.core.booksmart_data import get_bd_session
        from booksmart.signals import attempts

        row_id = await attempts.record_staging_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_NO_SIGNAL,
            atr_points=3.25,
            atr_reason="STALE",
        )
        assert row_id > 0

        async with get_bd_session() as db:
            stored = (
                await db.execute(
                    select(attempts.StagingSignalAttemptModel).where(
                        attempts.StagingSignalAttemptModel.id == row_id
                    )
                )
            ).scalar_one()
            assert stored.atr_points == pytest.approx(3.25)
            assert stored.atr_reason == "STALE"


# Summary aggregation


class TestSummarize:
    async def test_summarize_empty_window(self, bd_session):
        from booksmart.signals import attempts

        summary = await attempts.summarize()
        assert summary["total"] == 0
        assert summary["outcomes"][attempts.OUTCOME_EMITTED] == 0
        assert summary["outcomes"][attempts.OUTCOME_NO_SIGNAL] == 0
        assert summary["failed_gates"] == {}

    async def test_summarize_four_outcomes(self, bd_session):
        from booksmart.signals import attempts

        # 1 EMITTED, 2 NO_SIGNAL, 1 VETOED, 1 PIPELINE_ERROR
        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_EMITTED,
            signal_type="LONG", confidence="MEDIUM",
        )
        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_NO_SIGNAL,
            failed_gate="GATE_4b",
        )
        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_NO_SIGNAL,
            failed_gate="GATE_4b",
        )
        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_VETOED,
            veto_reason="insufficient_frameworks",
        )
        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_PIPELINE_ERROR,
            error_class="TimeoutError",
        )

        summary = await attempts.summarize()
        assert summary["total"] == 5
        assert summary["outcomes"][attempts.OUTCOME_EMITTED] == 1
        assert summary["outcomes"][attempts.OUTCOME_NO_SIGNAL] == 2
        assert summary["outcomes"][attempts.OUTCOME_VETOED] == 1
        assert summary["outcomes"][attempts.OUTCOME_PIPELINE_ERROR] == 1
        assert summary["failed_gates"] == {"GATE_4b": 2}
        assert summary["veto_reasons"] == {"insufficient_frameworks": 1}

    async def test_summarize_separates_suppressed_duplicates(self, bd_session):
        from booksmart.signals import attempts

        await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_EMITTED,
            suppressed_duplicate=False,
        )
        await attempts.record_attempt(
            instrument="GCM6",
            outcome=attempts.OUTCOME_EMITTED,
            suppressed_duplicate=True,
        )

        summary = await attempts.summarize()

        assert summary["total"] == 2
        assert summary["outcomes"][attempts.OUTCOME_EMITTED] == 1
        assert summary["suppressed_duplicates"] == 1

    async def test_summarize_filters_by_time_window(self, bd_session):
        from booksmart.signals import attempts

        now = datetime.now(timezone.utc)
        old = now - timedelta(days=3)
        recent = now - timedelta(hours=1)

        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_EMITTED, created_at=old,
        )
        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_NO_SIGNAL, created_at=recent,
        )

        last_24h = await attempts.summarize(since=now - timedelta(hours=24))
        assert last_24h["total"] == 1
        assert last_24h["outcomes"][attempts.OUTCOME_NO_SIGNAL] == 1

        last_week = await attempts.summarize(since=now - timedelta(days=7))
        assert last_week["total"] == 2



class TestListAttempts:
    async def test_list_returns_most_recent_first(self, bd_session):
        from booksmart.signals import attempts

        now = datetime.now(timezone.utc)
        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_NO_SIGNAL,
            created_at=now - timedelta(minutes=10),
        )
        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_EMITTED,
            created_at=now,
        )

        rows = await attempts.list_attempts()
        assert len(rows) == 2
        assert rows[0].outcome == attempts.OUTCOME_EMITTED  # most recent first

    async def test_list_filters_by_outcome(self, bd_session):
        from booksmart.signals import attempts

        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_EMITTED,
        )
        await attempts.record_attempt(
            instrument="GCM6", outcome=attempts.OUTCOME_NO_SIGNAL,
        )

        emitted_rows = await attempts.list_attempts(outcome=attempts.OUTCOME_EMITTED)
        assert len(emitted_rows) == 1
        assert emitted_rows[0].outcome == attempts.OUTCOME_EMITTED

    async def test_list_limit_caps_results(self, bd_session):
        from booksmart.signals import attempts

        for _ in range(10):
            await attempts.record_attempt(
                instrument="GCM6", outcome=attempts.OUTCOME_NO_SIGNAL,
            )

        rows = await attempts.list_attempts(limit=3)
        assert len(rows) == 3


# Staging attempts: mark_last_staging_attempt_suppressed round-trip


class TestStagingSuppression:
    async def test_mark_flips_only_most_recent_and_missing_returns_false(self, bd_session):
        """`mark_last_staging_attempt_suppressed` flips the flag on the most-recent
        staging attempt for a signal_id; an unknown/empty id returns False."""
        from sqlalchemy import select

        from booksmart.core.booksmart_data import get_bd_session
        from booksmart.signals import attempts

        now = datetime.now(timezone.utc)
        older = await attempts.record_staging_attempt(
            instrument="GC",
            outcome=attempts.OUTCOME_EMITTED,
            signal_id="180626NY1",
            created_at=now - timedelta(minutes=5),
        )
        newer = await attempts.record_staging_attempt(
            instrument="GC",
            outcome=attempts.OUTCOME_EMITTED,
            signal_id="180626NY1",
            created_at=now,
        )
        assert older > 0 and newer > 0

        assert await attempts.mark_last_staging_attempt_suppressed("180626NY1") is True

        async with get_bd_session() as db:
            flags = {
                r.id: r.suppressed_duplicate
                for r in (
                    await db.execute(
                        select(attempts.StagingSignalAttemptModel).where(
                            attempts.StagingSignalAttemptModel.signal_id == "180626NY1"
                        )
                    )
                ).scalars().all()
            }
        assert flags[newer] is True  # most-recent row flipped
        assert flags[older] is None  # earlier row untouched

        # No matching row (unknown or empty signal_id) ⇒ False.
        assert await attempts.mark_last_staging_attempt_suppressed("NOPE") is False
        assert await attempts.mark_last_staging_attempt_suppressed("") is False

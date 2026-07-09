from __future__ import annotations

from datetime import datetime, timezone

from booksmart.ai.orchestrator import SpecialistBiasSnapshot
from booksmart.main import _live_specialist_bias_is_current, _next_utc_interval_boundary
from booksmart.signals.bias_tracker import ParsedBrief


def _parsed_brief(*, malformed: bool = False) -> ParsedBrief:
    return ParsedBrief(
        regime="CONTINUATION",
        bias="LONG",
        conviction="STRONG",
        primary_p=0.6,
        dimensions_aligned=3,
        invalidation=None,
        malformed=malformed,
        raw="directive",
    )


def _snapshot(generated_at: datetime, *, malformed: bool = False) -> SpecialistBiasSnapshot:
    return SpecialistBiasSnapshot(
        cycle_id="cycle-1",
        panel_id="panel-1",
        source_killzone="LON1",
        generated_at=generated_at,
        panel_block="<specialist_panel/>",
        brief_text="brief",
        parsed_brief=_parsed_brief(malformed=malformed),
    )


def test_next_utc_interval_boundary_rounds_up():
    now = datetime(2026, 6, 23, 9, 7, 31, tzinfo=timezone.utc)

    assert _next_utc_interval_boundary(now, interval_seconds=600) == datetime(
        2026, 6, 23, 9, 10, tzinfo=timezone.utc
    )


def test_next_utc_interval_boundary_keeps_exact_boundary():
    now = datetime(2026, 6, 23, 9, 10, tzinfo=timezone.utc)

    assert _next_utc_interval_boundary(now, interval_seconds=600) == now


def test_live_specialist_bias_rejects_prior_session_snapshot():
    now = datetime(2026, 6, 17, 10, 15, tzinfo=timezone.utc)
    old_snapshot = _snapshot(datetime(2026, 6, 16, 21, 59, tzinfo=timezone.utc))

    assert _live_specialist_bias_is_current(old_snapshot, now) is False


def test_live_specialist_bias_accepts_current_session_snapshot():
    now = datetime(2026, 6, 17, 10, 15, tzinfo=timezone.utc)
    # Generated 30 min ago — within the 75-min hourly freshness TTL.
    current_snapshot = _snapshot(datetime(2026, 6, 17, 9, 45, tzinfo=timezone.utc))

    assert _live_specialist_bias_is_current(current_snapshot, now) is True


def test_live_specialist_bias_rejects_stale_within_session_snapshot():
    # An in-session snapshot older than the 75-min hourly TTL is rejected: a
    # brief from 2h+ ago is stale under hourly generation.
    now = datetime(2026, 6, 17, 10, 15, tzinfo=timezone.utc)
    stale_snapshot = _snapshot(datetime(2026, 6, 17, 7, 55, tzinfo=timezone.utc))

    assert _live_specialist_bias_is_current(stale_snapshot, now) is False


def test_live_specialist_bias_rejects_malformed_directive():
    now = datetime(2026, 6, 17, 10, 15, tzinfo=timezone.utc)
    malformed_snapshot = _snapshot(
        datetime(2026, 6, 17, 9, 45, tzinfo=timezone.utc),
        malformed=True,
    )

    assert _live_specialist_bias_is_current(malformed_snapshot, now) is False

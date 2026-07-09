from __future__ import annotations

from datetime import date, datetime, timezone

from booksmart.briefs.formatting import (
    compress_brief_to_digest,
    prepend_market_brief_prefix,
    prepend_weekly_brief_prefix,
    resolve_brief_session,
)


def test_resolve_brief_session_maps_killzones_to_target_session() -> None:
    assert resolve_brief_session("LON3") == "LONDON"
    assert resolve_brief_session("NY2") == "NEW_YORK"
    assert resolve_brief_session("ASIA1") == "ASIA"


def test_resolve_brief_session_uses_default_for_non_killzones() -> None:
    assert resolve_brief_session("ON_DEMAND", default_session="NEW_YORK") == "NEW_YORK"
    assert resolve_brief_session("MANUAL", default_session="LONDON") == "LONDON"


def test_prepend_market_brief_prefix_uses_utc_date_and_killzone() -> None:
    generated_at = datetime(2026, 4, 28, 9, 36, tzinfo=timezone.utc)
    formatted = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        killzone_name="lon2",
    )
    assert formatted == "28/04/26: LON2\n\nBody text"


def test_prepend_weekly_brief_prefix_uses_monday_to_friday_range() -> None:
    formatted = prepend_weekly_brief_prefix(
        "Weekly body",
        week_start=date(2026, 4, 21),
        week_end=date(2026, 4, 25),
    )
    assert formatted == "WEEKLY BRIEF: 21/04/26 - 25/04/26\n\nWeekly body"


def test_prepend_market_brief_prefix_is_idempotent() -> None:
    generated_at = datetime(2026, 4, 28, 9, 36, tzinfo=timezone.utc)
    once = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        killzone_name="NY1",
    )
    twice = prepend_market_brief_prefix(
        once,
        generated_at=generated_at,
        killzone_name="NY1",
    )
    assert twice == once


def test_prepend_market_brief_prefix_adds_catch_up_marker() -> None:
    generated_at = datetime(2026, 5, 18, 6, 45, tzinfo=timezone.utc)
    formatted = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        killzone_name="LON3",
        is_catch_up=True,
    )
    assert formatted == "CATCH-UP - 18/05/26: LON3\n\nBody text"


def test_prepend_market_brief_prefix_adds_refresh_marker() -> None:
    generated_at = datetime(2026, 6, 6, 0, 16, tzinfo=timezone.utc)
    formatted = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        killzone_name="ASIA2",
        is_refresh=True,
    )
    assert formatted == "REFRESH - 06/06/26: ASIA2\n\nBody text"


def test_prepend_market_brief_prefix_refresh_is_idempotent() -> None:
    generated_at = datetime(2026, 6, 6, 0, 16, tzinfo=timezone.utc)
    once = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        killzone_name="ASIA2",
        is_refresh=True,
    )
    twice = prepend_market_brief_prefix(
        once,
        generated_at=generated_at,
        killzone_name="ASIA2",
        is_refresh=True,
    )
    assert twice == once


def test_prepend_market_brief_prefix_catch_up_wins_over_refresh() -> None:
    generated_at = datetime(2026, 6, 6, 0, 16, tzinfo=timezone.utc)
    formatted = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        killzone_name="ASIA2",
        is_catch_up=True,
        is_refresh=True,
    )
    assert formatted == "CATCH-UP - 06/06/26: ASIA2\n\nBody text"


def test_prepend_market_brief_prefix_catch_up_is_idempotent() -> None:
    generated_at = datetime(2026, 5, 18, 6, 45, tzinfo=timezone.utc)
    once = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        killzone_name="LON3",
        is_catch_up=True,
    )
    twice = prepend_market_brief_prefix(
        once,
        generated_at=generated_at,
        killzone_name="LON3",
        is_catch_up=True,
    )
    assert twice == once


# ── compress_brief_to_digest (CRB Contract 1: directive stripped from digest) ──


def test_compress_brief_to_digest_strips_directive_block() -> None:
    canonical = (
        "<brief_directive>\n"
        "regime: CONTINUATION\n"
        "bias: LONG\n"
        "conviction: STRONG\n"
        "primary_p: 0.62\n"
        "invalidation: PROGRAM:SELL\n"
        "</brief_directive>\n\n"
        "## PRIMARY HYPOTHESIS\n"
        "GC continuation higher.\n\n"
        "## ACTION WINDOW\n"
        "Next 60 min."
    )
    digest = compress_brief_to_digest(canonical)

    # The machine-readable directive block (and its trailing whitespace) is gone.
    assert "<brief_directive>" not in digest
    assert "</brief_directive>" not in digest
    assert "primary_p" not in digest
    # The human five-section body is preserved unchanged, with no leading blank.
    assert digest.startswith("## PRIMARY HYPOTHESIS")
    assert "GC continuation higher." in digest
    assert "## ACTION WINDOW" in digest


def test_compress_brief_to_digest_is_case_insensitive_and_handles_no_directive() -> None:
    # Tag casing must not matter (mirrors bias_tracker's IGNORECASE parse).
    upper = "<BRIEF_DIRECTIVE>\nbias: LONG\n</BRIEF_DIRECTIVE>\n\n## PRIMARY HYPOTHESIS\nBody."
    assert compress_brief_to_digest(upper) == "## PRIMARY HYPOTHESIS\nBody."

    # A brief without a directive block is returned stripped but otherwise intact.
    no_directive = "## PRIMARY HYPOTHESIS\nBody only, no directive.\n"
    assert (
        compress_brief_to_digest(no_directive)
        == "## PRIMARY HYPOTHESIS\nBody only, no directive."
    )

    # Empty input → empty digest.
    assert compress_brief_to_digest("") == ""

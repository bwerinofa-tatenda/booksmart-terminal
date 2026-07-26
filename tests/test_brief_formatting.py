from __future__ import annotations

from datetime import date, datetime, timezone

from booksmart.briefs.formatting import (
    compress_brief_to_digest,
    prepend_market_brief_prefix,
    prepend_weekly_brief_prefix,
    resolve_brief_session,
)


def test_resolve_brief_session_only_weekly_overrides_the_default() -> None:
    # The killzone→session mapping is gone: WEEKLY is the ONE label that pins a
    # session of its own (the Friday recap is always filed under NEW_YORK). Every
    # other live label — H{HH} / H_OPEN / DAILY / MANUAL / STARTUP / ON_DEMAND —
    # defers to the scheduler's current session (main.py:2951).
    assert resolve_brief_session("WEEKLY", default_session="ASIA") == "NEW_YORK"
    assert resolve_brief_session("weekly", default_session="ASIA") == "NEW_YORK"
    assert resolve_brief_session("H14", default_session="ASIA") == "ASIA"
    assert resolve_brief_session("H_OPEN", default_session="SYDNEY") == "SYDNEY"


def test_resolve_brief_session_uses_default_for_non_weekly_labels() -> None:
    assert resolve_brief_session("ON_DEMAND", default_session="NEW_YORK") == "NEW_YORK"
    assert resolve_brief_session("MANUAL", default_session="LONDON") == "LONDON"
    # A missing label is not an error — it falls through to the default too.
    assert resolve_brief_session(None, default_session="LONDON") == "LONDON"
    assert resolve_brief_session("") is None


def test_prepend_market_brief_prefix_uses_utc_date_and_upper_label() -> None:
    generated_at = datetime(2026, 4, 28, 9, 36, tzinfo=timezone.utc)
    formatted = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        label="h09",
    )
    assert formatted == "28/04/26: H09\n\nBody text"


def test_prepend_market_brief_prefix_falls_back_to_unknown_on_a_blank_label() -> None:
    # The label is the only thing carrying provenance now that the killzone
    # column is gone, so a blank one must be visible rather than silently empty.
    generated_at = datetime(2026, 4, 28, 9, 36, tzinfo=timezone.utc)
    assert (
        prepend_market_brief_prefix("Body text", generated_at=generated_at, label="   ")
        == "28/04/26: UNKNOWN\n\nBody text"
    )


def test_prepend_market_brief_prefix_converts_to_utc_before_dating() -> None:
    # 23:30 UTC-3 is 02:30 UTC the NEXT day; the prefix must date by UTC.
    from datetime import timedelta

    generated_at = datetime(2026, 4, 28, 23, 30, tzinfo=timezone(timedelta(hours=-3)))
    formatted = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        label="H02",
    )
    assert formatted == "29/04/26: H02\n\nBody text"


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
        label="H14",
    )
    twice = prepend_market_brief_prefix(
        once,
        generated_at=generated_at,
        label="H14",
    )
    assert twice == once


def test_prepend_market_brief_prefix_adds_catch_up_marker() -> None:
    generated_at = datetime(2026, 5, 18, 6, 45, tzinfo=timezone.utc)
    formatted = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        label="H06",
        is_catch_up=True,
    )
    assert formatted == "CATCH-UP - 18/05/26: H06\n\nBody text"


def test_prepend_market_brief_prefix_adds_refresh_marker() -> None:
    generated_at = datetime(2026, 6, 6, 0, 16, tzinfo=timezone.utc)
    formatted = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        label="H00",
        is_refresh=True,
    )
    assert formatted == "REFRESH - 06/06/26: H00\n\nBody text"


def test_prepend_market_brief_prefix_refresh_is_idempotent() -> None:
    generated_at = datetime(2026, 6, 6, 0, 16, tzinfo=timezone.utc)
    once = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        label="H00",
        is_refresh=True,
    )
    twice = prepend_market_brief_prefix(
        once,
        generated_at=generated_at,
        label="H00",
        is_refresh=True,
    )
    assert twice == once


def test_prepend_market_brief_prefix_catch_up_wins_over_refresh() -> None:
    generated_at = datetime(2026, 6, 6, 0, 16, tzinfo=timezone.utc)
    formatted = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        label="H00",
        is_catch_up=True,
        is_refresh=True,
    )
    assert formatted == "CATCH-UP - 06/06/26: H00\n\nBody text"


def test_prepend_market_brief_prefix_catch_up_is_idempotent() -> None:
    generated_at = datetime(2026, 5, 18, 6, 45, tzinfo=timezone.utc)
    once = prepend_market_brief_prefix(
        "Body text",
        generated_at=generated_at,
        label="H06",
        is_catch_up=True,
    )
    twice = prepend_market_brief_prefix(
        once,
        generated_at=generated_at,
        label="H06",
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

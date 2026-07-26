"""Tests for brief_failures persistence and list_brief_failures."""

from __future__ import annotations

from booksmart.signals.brief_failures import (
    FAILURE_SOURCE_MACRO_STAGE,
    FAILURE_SOURCE_PRE_KILLZONE,
    FAILURE_SOURCE_WEEKLY,
    list_brief_failures,
    record_brief_failure,
)


async def test_record_and_list_brief_failure(bd_session):
    row_id = await record_brief_failure(
        failure_source=FAILURE_SOURCE_PRE_KILLZONE,
        failure_reason="generate_brief_result_returned_none",
        trigger_source="pre_killzone:2026-05-22T06:27:00",
    )
    assert row_id > 0

    rows = await list_brief_failures()
    assert len(rows) == 1
    r = rows[0]
    assert r["failure_source"] == FAILURE_SOURCE_PRE_KILLZONE
    assert r["failure_reason"] == "generate_brief_result_returned_none"
    assert r["trigger_source"] == "pre_killzone:2026-05-22T06:27:00"
    assert r["error_class"] is None
    assert r["is_macro_stage"] is False


async def test_record_with_exception_fields(bd_session):
    await record_brief_failure(
        failure_source=FAILURE_SOURCE_MACRO_STAGE,
        failure_reason="exception:TimeoutError",
        error_class="TimeoutError",
        error_message="Connection timed out after 30s",
        provider_attempted="deepseek/deepseek-v4-pro",
        chain_length=3,
        is_macro_stage=True,
    )
    rows = await list_brief_failures()
    assert len(rows) == 1
    r = rows[0]
    assert r["error_class"] == "TimeoutError"
    assert r["error_message"] == "Connection timed out after 30s"
    assert r["provider_attempted"] == "deepseek/deepseek-v4-pro"
    assert r["chain_length"] == 3
    assert r["is_macro_stage"] is True


async def test_error_message_truncated_at_500(bd_session):
    long_msg = "x" * 1000
    await record_brief_failure(
        failure_source=FAILURE_SOURCE_PRE_KILLZONE,
        failure_reason="exception:RuntimeError",
        error_message=long_msg,
    )
    rows = await list_brief_failures()
    assert len(rows) == 1
    assert len(rows[0]["error_message"]) == 500


async def test_list_brief_failures_scopes_to_one_instrument(bd_session):
    """Council #8: the shared spine is one DB, so reads must be product-scoped.

    This is the successor to the retired killzone filter. GC/ES/NQ all write to
    the same ``brief_failures`` table; an unscoped read would put ES failures in
    a GC weekly recap. Both directions matter — the default must resolve to the
    active product, and an explicit ``instrument`` must not leak the others.
    """
    from booksmart.products.registry import get_active_product

    active = get_active_product().root_symbol
    await record_brief_failure(
        failure_source=FAILURE_SOURCE_PRE_KILLZONE,
        failure_reason="r1",
    )
    await record_brief_failure(
        failure_source=FAILURE_SOURCE_PRE_KILLZONE,
        failure_reason="r2",
        instrument="ESU6",
    )

    default_rows = await list_brief_failures()
    assert [r["failure_reason"] for r in default_rows] == ["r1"]
    assert default_rows[0]["instrument"] == active

    es_rows = await list_brief_failures(instrument="ESU6")
    assert [r["failure_reason"] for r in es_rows] == ["r2"]


async def test_list_brief_failures_filter_by_source(bd_session):
    await record_brief_failure(
        failure_source=FAILURE_SOURCE_PRE_KILLZONE,
        failure_reason="r1",
    )
    await record_brief_failure(
        failure_source=FAILURE_SOURCE_WEEKLY,
        failure_reason="r2",
    )
    rows = await list_brief_failures(failure_source=FAILURE_SOURCE_WEEKLY)
    assert len(rows) == 1
    assert rows[0]["failure_source"] == FAILURE_SOURCE_WEEKLY


async def test_record_brief_failure_returns_minus_one_on_no_db():
    """The store uninitialised -> record degrades and returns -1."""
    from booksmart.core.booksmart_data import close_booksmart_data

    await close_booksmart_data()

    result = await record_brief_failure(
        failure_source=FAILURE_SOURCE_PRE_KILLZONE,
        failure_reason="test_failure",
    )
    assert result == -1

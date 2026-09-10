"""directive_run_start over booksmart_data.staging_mech_directives."""

from datetime import datetime, timedelta, timezone

import pytest

from booksmart.core.booksmart_data_models import StagingMechDirectiveModel
from booksmart.signals.repository import (
    _DIRECTIVE_RUN_SCAN_LIMIT,
    directive_run_start,
)

pytestmark = pytest.mark.medium

_T0 = datetime(2026, 9, 8, 8, 0, 0, tzinfo=timezone.utc)


async def _rows(session, *specs, instrument="GCZ6:COMEX"):
    """Insert (minutes_offset, bias) directive rows and flush."""
    for minutes, bias in specs:
        session.add(
            StagingMechDirectiveModel(
                created_at=_T0 + timedelta(minutes=minutes),
                generated_at=_T0 + timedelta(minutes=minutes),
                instrument=instrument,
                brief_mode="mech",
                bias=bias,
            )
        )
    await session.flush()


async def test_a_lone_directive_starts_its_own_run(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "LONG"))
    assert await directive_run_start("GCZ6:COMEX", _T0 + timedelta(minutes=5)) == _T0


async def test_the_run_starts_at_the_first_row_of_the_current_bias(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "SHORT"), (10, "SHORT"), (20, "LONG"), (30, "LONG"))
    assert await directive_run_start(
        "GCZ6:COMEX", _T0 + timedelta(minutes=35)
    ) == _T0 + timedelta(minutes=20)


async def test_an_earlier_at_reads_the_run_that_was_in_force_then(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "SHORT"), (10, "LONG"), (20, "SHORT"))
    assert await directive_run_start(
        "GCZ6:COMEX", _T0 + timedelta(minutes=15)
    ) == _T0 + timedelta(minutes=10)


async def test_a_null_bias_transition_counts_as_a_flip(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, None), (10, "LONG"))
    assert await directive_run_start(
        "GCZ6:COMEX", _T0 + timedelta(minutes=15)
    ) == _T0 + timedelta(minutes=10)


async def test_another_instruments_directives_are_invisible(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "SHORT"), (10, "LONG"), instrument="ESZ6:CME")
        await _rows(db, (20, "LONG"))
    assert await directive_run_start(
        "GCZ6:COMEX", _T0 + timedelta(minutes=25)
    ) == _T0 + timedelta(minutes=20)


async def test_no_directive_at_all_cannot_be_classified(bd_session):
    assert await directive_run_start("GCZ6:COMEX", _T0) is None


async def test_a_complete_history_with_no_flip_starts_at_its_oldest_row(bd_session):
    async with bd_session.get_bd_session() as db:
        await _rows(db, (0, "LONG"), (10, "LONG"), (20, "LONG"))
    assert await directive_run_start("GCZ6:COMEX", _T0 + timedelta(minutes=25)) == _T0


async def test_a_scan_one_short_of_the_limit_still_classifies(bd_session):
    specs = [(m, "LONG") for m in range(_DIRECTIVE_RUN_SCAN_LIMIT - 1)]
    async with bd_session.get_bd_session() as db:
        await _rows(db, *specs)
    at = _T0 + timedelta(minutes=_DIRECTIVE_RUN_SCAN_LIMIT)
    assert await directive_run_start("GCZ6:COMEX", at) == _T0, (
        f"a scan of {_DIRECTIVE_RUN_SCAN_LIMIT - 1} rows did not fill the limit, "
        "so it reached the oldest directive and the run starts there"
    )


async def test_a_scan_that_fills_the_limit_cannot_be_classified(bd_session):
    specs = [(m, "LONG") for m in range(_DIRECTIVE_RUN_SCAN_LIMIT)]
    async with bd_session.get_bd_session() as db:
        await _rows(db, *specs)
    at = _T0 + timedelta(minutes=_DIRECTIVE_RUN_SCAN_LIMIT)
    assert await directive_run_start("GCZ6:COMEX", at) is None, (
        f"a scan of exactly {_DIRECTIVE_RUN_SCAN_LIMIT} rows may have been "
        "truncated, so the class is unknown rather than a guessed run start"
    )

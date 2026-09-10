"""The expiration ledger survives the write and comes back through the READ.

Step 4 of ``tasks/mech-calendar-plan-2026-09-08.md``. Every read here goes
through ``get_latest_snapshot``. A ``select()`` of its own would pass against the
defect being pinned, which is a column added to the insert and not to the read
projection: this file has already done that six times (D541).

Dates do not come back as dates. JSONB is serialised with
``json.dumps(default=str)`` (``core/booksmart_data.py:41-49``), so an
``expiration_date`` returns as its ISO string, one way and silently.
"""

from __future__ import annotations

from datetime import date, datetime, timezone

import pytest

from booksmart.core.booksmart_data_models import OptionsSnapshotModel
from booksmart.options.expiration_ledger import (
    LEDGER_SCHEMA_VERSION,
    LedgerQuote,
    build_expiration_ledger,
    ledger_payload,
)
from booksmart.options.repository import OptionsRepository
from booksmart.options.types import OptionQuote, OptionType

EVALUATION_DAY = date(2026, 9, 10)
FRONT = date(2026, 9, 18)
BACK = date(2026, 9, 25)

# D541: written by the insert, deliberately absent from the read projection.
_KNOWN_UNPROJECTED = frozenset(
    {
        "created_at",
        "gex_basis",
        "gross_gex",
        "oi_coverage",
        "spot_source",
        "total_gex_vol",
        "total_gex_weighted",
    }
)


def _quote(expiration: date, root: str, open_interest: int, volume: int) -> LedgerQuote:
    return LedgerQuote(
        expiration=expiration,
        root=root,
        is_call=True,
        strike=3300.0,
        gamma=0.001,
        open_interest=open_interest,
        volume=volume,
    )


def _ledger_payload() -> dict:
    ledger = build_expiration_ledger(
        [
            _quote(FRONT, "OGV6", 400, 30),
            _quote(BACK, "OG1", 100, 10),
        ],
        evaluation_date=EVALUATION_DAY,
        oi_coverage=1.0,
    )
    return ledger_payload(ledger)


def _snapshot(**extra) -> dict:
    return {
        "symbol": "GC",
        "provider": "rithmic",
        "spot_price": 3300.0,
        "total_gex_oi": 1.0,
        **extra,
    }


async def _write_then_read(bd_session, snapshot_data: dict) -> dict:
    repo = OptionsRepository()
    await repo.insert_snapshot_with_strikes(snapshot_data, [], spot_price=3300.0)
    header = await repo.get_latest_snapshot("GC")
    assert header is not None, "the snapshot was not persisted at all"
    return header


async def test_the_ledger_round_trips_through_the_public_read(bd_session):
    header = await _write_then_read(
        bd_session, _snapshot(expiration_ledger=_ledger_payload())
    )

    stored = header["expiration_ledger"]
    assert stored["version"] == LEDGER_SCHEMA_VERSION
    assert stored["front_expiration"] == FRONT.isoformat()
    assert [block["root"] for block in stored["blocks"]] == ["OGV6", "OG1"]
    assert [block["expiration_date"] for block in stored["blocks"]] == [
        FRONT.isoformat(),
        BACK.isoformat(),
    ]
    assert [block["total_volume"] for block in stored["blocks"]] == [30, 10]
    assert stored["largest"]["root"] == "OGV6"
    assert stored["largest"]["total_open_interest"] == 400


async def test_a_snapshot_with_no_ledger_reads_back_none(bd_session):
    header = await _write_then_read(bd_session, _snapshot())

    # Present as a key with a None value, not absent. The second half is what
    # fails when the read projection is skipped.
    assert "expiration_ledger" in header
    assert header["expiration_ledger"] is None


async def test_an_empty_ledger_persists_as_null_not_empty(bd_session):
    header = await _write_then_read(bd_session, _snapshot(expiration_ledger={}))

    assert header["expiration_ledger"] is None


async def test_the_read_projection_covers_every_column_but_the_known_drift(bd_session):
    """The insert names 20 columns and the projection 15, 82 lines apart.

    An eighth column drifting into one and not the other is invisible to every
    other test here. D541's six stay in a frozen allowlist, so the deferral is
    not relitigated and only a NEW drift fails.
    """
    header = await _write_then_read(bd_session, _snapshot())

    model_columns = set(OptionsSnapshotModel.__table__.columns.keys())
    assert model_columns - set(header) == _KNOWN_UNPROJECTED


def _chain_quote(
    expiration: datetime,
    strike: float,
    option_type: OptionType,
    volume: int,
    fetched_at: datetime,
) -> OptionQuote:
    return OptionQuote(
        symbol=f"OGU6 {int(strike)}",
        underlying="GC",
        strike=strike,
        expiration=expiration,
        option_type=option_type,
        bid=1.0,
        ask=2.0,
        volume=volume,
        open_interest=100,
        timestamp=fetched_at,
        gamma=0.001,
    )


async def _write_session(
    repo: OptionsRepository,
    *,
    fetched_at: datetime,
    front: datetime,
    call_volume: int,
    put_volume: int,
) -> None:
    back = datetime(2026, 10, 27, 18, 30, tzinfo=timezone.utc)
    quotes = [
        _chain_quote(front, 3300.0, OptionType.CALL, call_volume, fetched_at),
        _chain_quote(front, 3290.0, OptionType.PUT, put_volume, fetched_at),
        _chain_quote(back, 3310.0, OptionType.CALL, 5, fetched_at),
    ]
    await repo.insert_snapshot_with_strikes(
        _snapshot(fetched_at=fetched_at), quotes, spot_price=3300.0
    )


async def test_the_front_volume_baseline_admits_only_matching_dte_sessions_that_traded(
    bd_session,
):
    """Both halves of eligibility, because either one alone excludes a session.

    A session whose front expiration sits at another DTE is not comparable to
    today, and a session that traded no front volume divides nothing. The put
    leg carries the abs(): call and put gex_vol cancel without it.
    """
    repo = OptionsRepository()
    await _write_session(
        repo,
        fetched_at=datetime(2026, 9, 8, 18, 0, tzinfo=timezone.utc),
        front=datetime(2026, 9, 12, 18, 30, tzinfo=timezone.utc),
        call_volume=30,
        put_volume=20,
    )
    await _write_session(
        repo,
        fetched_at=datetime(2026, 9, 7, 18, 0, tzinfo=timezone.utc),
        front=datetime(2026, 9, 14, 18, 30, tzinfo=timezone.utc),
        call_volume=30,
        put_volume=20,
    )
    await _write_session(
        repo,
        fetched_at=datetime(2026, 9, 4, 18, 0, tzinfo=timezone.utc),
        front=datetime(2026, 9, 8, 18, 30, tzinfo=timezone.utc),
        call_volume=0,
        put_volume=0,
    )

    baseline = await repo.get_front_volume_baseline(
        "GC",
        reference_time=datetime(2026, 9, 10, 18, 0, tzinfo=timezone.utc),
        front_dte=4,
        min_strike_rows=1,
    )

    assert [session.session_day for session in baseline] == [date(2026, 9, 8)]
    assert baseline[0].front_volume == 50
    # 0.001 gamma * 100 multiplier * 3300^2 * 0.01 is 10890 per contract.
    assert baseline[0].front_abs_gex_vol == pytest.approx(50 * 10890.0)

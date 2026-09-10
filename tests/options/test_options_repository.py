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

from datetime import date

from booksmart.options.expiration_ledger import (
    LEDGER_SCHEMA_VERSION,
    LedgerQuote,
    build_expiration_ledger,
    ledger_payload,
)
from booksmart.options.repository import OptionsRepository

EVALUATION_DAY = date(2026, 9, 10)
FRONT = date(2026, 9, 18)
BACK = date(2026, 9, 25)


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


async def test_the_read_projection_carries_every_key_the_insert_writes_for_this_plan(
    bd_session,
):
    """Scoped to this plan's one key.

    Asserting the projection covers every model column fails on the six of D541
    and turns a recorded deferral into this step's problem.
    """
    header = await _write_then_read(
        bd_session, _snapshot(expiration_ledger=_ledger_payload())
    )

    assert "expiration_ledger" in header

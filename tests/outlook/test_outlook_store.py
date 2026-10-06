"""The outlook's run history: what ``save_run`` writes and when it writes nothing."""

from datetime import datetime, timezone  # noqa: I001

from sqlalchemy import select

from booksmart.core.booksmart_data_models import OutlookRunModel
from booksmart.outlook.store import save_run

GENERATED_AT = datetime(2026, 10, 2, 14, 2, 41, tzinfo=timezone.utc)
AS_OF = datetime(2026, 10, 2, 14, 2, 30, tzinfo=timezone.utc)
CLOSE_AT = datetime(2026, 10, 2, 14, 0, tzinfo=timezone.utc)
STALE = (
    "The newest GCZ6 minute bar is 61 minutes old. "
    "The market is closed or the feed is down, so there is no bias to give."
)
ANSWER = {"permission": "LONG", "confidence": "MEDIUM", "reasons_for": ["F1", "F2"]}
FACTS = {"F1": "The last 30m candle closed up.", "F2": "Bids rest under the price."}


def _answered(**over):
    run = {
        "instrument": "GC",
        "contract": "GCZ6",
        "generated_at": GENERATED_AT,
        "as_of": AS_OF,
        "frame": "30m",
        "close_at": CLOSE_AT,
        "trigger": "scheduled",
        "status": "answered",
        "permission": "LONG",
        "confidence": "MEDIUM",
        "answer": ANSWER,
        "facts": FACTS,
        "model": "deepseek-v4.1-flash",
        "attempts": [{"model": "deepseek-v4.1-flash", "ok": True}],
        "error": None,
    }
    run.update(over)
    return run


def _unavailable(**over):
    return _answered(
        contract=None,
        status="unavailable",
        permission=None,
        confidence=None,
        answer=None,
        facts=None,
        model=None,
        attempts=None,
        error=STALE,
        **over,
    )


async def _rows(bd) -> list[OutlookRunModel]:
    async with bd.get_bd_session() as session:
        return list((await session.execute(select(OutlookRunModel))).scalars())


async def test_an_answered_run_is_stored_with_its_answer_and_facts(bd_session):
    run_id = await save_run(**_answered())
    assert type(run_id) is int
    (row,) = await _rows(bd_session)
    assert row.id == run_id
    assert row.instrument == "GC"
    assert row.contract == "GCZ6"
    assert row.frame == "30m"
    assert row.status == "answered"
    assert row.permission == "LONG"
    assert row.answer == ANSWER
    assert row.facts == FACTS


async def test_an_unavailable_run_stores_the_sentence_and_no_sheet(bd_session):
    await save_run(**_unavailable())
    (row,) = await _rows(bd_session)
    assert row.error == STALE
    assert row.facts is None
    assert row.answer is None
    assert row.permission is None
    assert row.contract is None


async def test_a_run_on_demand_has_no_close(bd_session):
    await save_run(**_answered(trigger="on_demand", close_at=None))
    (row,) = await _rows(bd_session)
    assert row.trigger == "on_demand"
    assert row.close_at is None


async def test_a_store_that_is_not_ready_returns_none(bd_session, monkeypatch):
    monkeypatch.setattr("booksmart.outlook.store.bd_ready", lambda: False)
    assert await save_run(**_answered()) is None


async def test_a_write_the_store_refuses_returns_none(bd_session):
    assert await save_run(**_answered(status=None)) is None
    assert await _rows(bd_session) == []

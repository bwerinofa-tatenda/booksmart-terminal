"""One run of the outlook: what it asks, what it stores, and what it announces."""

from booksmart.outlook.service import OutlookService  # noqa: I001

import gzip
import json
from datetime import datetime, timezone
from pathlib import Path

import pytest
from sqlalchemy import select

from booksmart.core.booksmart_data_models import OutlookRunModel
from booksmart.core.event_bus import EventBus
from booksmart.core.types import OutlookRunCompleted
from booksmart.outlook.facts import OutlookUnavailable, build
from booksmart.outlook.loader import SheetInputs
from booksmart.products.registry import get_product_by_root

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "outlook"
NOW = datetime(2026, 10, 2, 14, 2, 31, tzinfo=timezone.utc)
CLOSE = datetime(2026, 10, 2, 14, 0, tzinfo=timezone.utc)
MH = get_product_by_root("GC").market_hours
VALID = {
    "permission": "LONG",
    "confidence": "MEDIUM",
    "summary": "s",
    "reasons": ["F1"],
    "would_change": "w",
}
ANSWERED = {
    "answer": VALID,
    "model": "DeepSeek V4.1 Flash",
    "attempts": ["DeepSeek V4.1 Flash: valid on attempt 1 (3 s)"],
}
NO_BARS = "No GC minute bars in the 24 hours before the request."


def _load(stem: str) -> tuple[dict, SheetInputs]:
    with gzip.open(FIXTURES / f"{stem}.json.gz", "rt", encoding="utf-8") as handle:
        fixture = json.load(handle)
    inputs = SheetInputs(
        resolved=fixture["resolved"],
        bars=fixture["bars"],
        book=fixture["book"],
        prints=fixture["prints"],
    )
    return fixture, inputs


class _Load:
    """Returns the inputs it was given, or raises the exception it was given."""

    def __init__(self, result) -> None:
        self.result = result
        self.calls: list[dict] = []

    async def __call__(self, **kwargs):
        self.calls.append(kwargs)
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


class _Ask:
    """Returns the mapping it was given, or raises the exception it was given."""

    def __init__(self, result=ANSWERED) -> None:
        self.result = result
        self.calls: list[tuple] = []

    def __call__(self, *args):
        self.calls.append(args)
        if isinstance(self.result, Exception):
            raise self.result
        return self.result


class _Rig:
    def __init__(self) -> None:
        self.bus = EventBus()
        self.events: list[OutlookRunCompleted] = []
        self.bus.subscribe(OutlookRunCompleted, self.events.append)

    def service(self, *, load, ask=None) -> OutlookService:
        seams = {"load": load, "clock": lambda: NOW}
        if ask is not None:
            seams["ask"] = ask
        return OutlookService(
            root="GC",
            bar_repo=None,
            pg_session_factory=None,
            market_hours=MH,
            event_bus=self.bus,
            **seams,
        )


@pytest.fixture
def rig() -> _Rig:
    return _Rig()


@pytest.fixture
def gc_30m() -> tuple[dict, SheetInputs]:
    return _load("gc_30m")


async def _rows(bd) -> list[OutlookRunModel]:
    async with bd.get_bd_session() as session:
        return list(
            (await session.execute(select(OutlookRunModel).order_by(OutlookRunModel.id))).scalars()
        )


async def test_an_answered_run_is_stored_and_announced(bd_session, rig, gc_30m):
    _, inputs = gc_30m
    await rig.service(load=_Load(inputs), ask=_Ask()).run_scheduled("30m", CLOSE)
    (row,) = await _rows(bd_session)
    assert row.instrument == "GC"
    assert row.frame == "30m"
    assert row.trigger == "scheduled"
    assert row.status == "answered"
    assert row.permission == "LONG"
    assert row.confidence == "MEDIUM"
    assert row.answer == VALID
    assert row.model == "deepseek-v4.1-flash"
    assert row.error is None
    assert row.contract == build("GC", inputs, "30m").contract
    (event,) = rig.events
    assert event.id == row.id
    assert event.frame == "30m"
    assert event.trigger == "scheduled"
    assert event.status == "answered"
    assert event.timestamp == NOW


async def test_the_model_is_asked_with_the_rendered_sheet_and_its_fact_ids(
    bd_session, rig, gc_30m
):
    fixture, inputs = gc_30m
    load, ask = _Load(inputs), _Ask()
    await rig.service(load=load, ask=ask).run_scheduled("30m", CLOSE)
    assert ask.calls == [("GC", fixture["sheet"], fixture["ids"], "30m")]
    (call,) = load.calls
    assert call["root"] == "GC"
    assert call["as_of"] == NOW
    assert call["frame"] == "30m"


async def test_the_stored_facts_are_the_sheets_head_and_its_facts(bd_session, rig, gc_30m):
    fixture, inputs = gc_30m
    await rig.service(load=_Load(inputs), ask=_Ask()).run_scheduled("30m", CLOSE)
    (row,) = await _rows(bd_session)
    assert row.facts["head"] == fixture["sheet"].splitlines()[0]
    assert {fact["id"]: fact["lean"] for fact in row.facts["facts"]} == fixture["ids"]
    for fact in row.facts["facts"]:
        assert isinstance(fact["text"], str) and fact["text"], f"{fact['id']} has no text"
        assert fact["text"] in fixture["sheet"], f"{fact['id']}: the sheet lacks its text"


async def test_a_scheduled_run_stores_its_close_and_the_moment_it_describes(
    bd_session, rig, gc_30m
):
    _, inputs = gc_30m
    await rig.service(load=_Load(inputs), ask=_Ask()).run_scheduled("30m", CLOSE)
    (row,) = await _rows(bd_session)
    assert row.close_at.replace(tzinfo=None) == datetime(2026, 10, 2, 14, 0, 0)
    assert row.as_of.replace(tzinfo=None) == datetime(2026, 10, 2, 14, 2, 31)


async def test_no_key_stores_no_answer_with_the_facts(bd_session, rig, gc_30m, monkeypatch):
    monkeypatch.delenv("OPENCODE_API_KEY", raising=False)
    _, inputs = gc_30m
    await rig.service(load=_Load(inputs)).run_scheduled("30m", CLOSE)
    (row,) = await _rows(bd_session)
    assert row.status == "no_answer"
    assert row.attempts == ["OPENCODE_API_KEY is not set."]
    assert row.facts is not None
    assert row.answer is None
    assert row.permission is None
    assert row.confidence is None
    assert row.model is None
    assert row.error is None
    assert rig.events[0].status == "no_answer"


async def test_a_sheet_the_loader_refuses_is_stored_as_unavailable(bd_session, rig):
    ask = _Ask()
    load = _Load(OutlookUnavailable(NO_BARS))
    await rig.service(load=load, ask=ask).run_scheduled("30m", CLOSE)
    (row,) = await _rows(bd_session)
    assert row.status == "unavailable"
    assert row.error == NO_BARS
    assert row.facts is None
    assert row.contract is None
    assert row.attempts is None
    assert ask.calls == []
    assert rig.events[0].status == "unavailable"


async def test_a_sheet_the_builder_refuses_is_stored_as_unavailable(bd_session, rig, gc_30m):
    fixture, inputs = gc_30m
    resolved = dict(fixture["resolved"])
    resolved["ref_epoch"] = resolved["last_bar_epoch"] + 60 + 1200
    stale = SheetInputs(resolved=resolved, bars=inputs.bars, book=inputs.book, prints=inputs.prints)
    ask = _Ask()
    await rig.service(load=_Load(stale), ask=ask).run_scheduled("30m", CLOSE)
    (row,) = await _rows(bd_session)
    assert row.status == "unavailable"
    assert row.error == (
        f"The newest {resolved['instrument']} minute bar is 20 minutes old. "
        "The market is closed or the feed is down, so there is no bias to give."
    )
    assert ask.calls == []


async def test_an_unexpected_error_is_stored_as_failed(bd_session, rig):
    await rig.service(load=_Load(RuntimeError("boom")), ask=_Ask()).run_scheduled("30m", CLOSE)
    (row,) = await _rows(bd_session)
    assert row.status == "failed"
    assert row.error is None
    assert row.facts is None
    assert rig.events[0].status == "failed"


async def test_a_model_call_that_raises_is_stored_as_failed_with_the_facts(
    bd_session, rig, gc_30m
):
    fixture, inputs = gc_30m
    service = rig.service(load=_Load(inputs), ask=_Ask(RuntimeError("boom")))
    await service.run_scheduled("30m", CLOSE)
    (row,) = await _rows(bd_session)
    assert row.status == "failed"
    assert row.error is None
    assert row.model is None
    assert row.facts["head"] == fixture["sheet"].splitlines()[0]


async def test_a_run_the_store_refuses_is_still_announced(bd_session, rig, gc_30m, monkeypatch):
    monkeypatch.setattr("booksmart.outlook.store.bd_ready", lambda: False)
    _, inputs = gc_30m
    await rig.service(load=_Load(inputs), ask=_Ask()).run_scheduled("30m", CLOSE)
    assert await _rows(bd_session) == []
    (event,) = rig.events
    assert event.id is None
    assert event.status == "answered"

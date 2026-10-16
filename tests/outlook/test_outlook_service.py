"""One run of the outlook: what it asks, what it stores, and what it announces."""

import asyncio
import gzip
import json
import threading
from datetime import datetime, timezone
from pathlib import Path

import pytest
from fakes.outlook_inputs import horizon_inputs, release
from sqlalchemy import select

from booksmart.core.booksmart_data_models import OutlookRunModel
from booksmart.core.event_bus import EventBus
from booksmart.core.types import OutlookRunCompleted
from booksmart.outlook.facts import FactSheet, OutlookUnavailable, build
from booksmart.outlook.loader import SheetInputs
from booksmart.outlook.service import OutlookService
from booksmart.products.registry import get_product_by_root

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "outlook"
NOW = datetime(2026, 10, 2, 14, 2, 31, tzinfo=timezone.utc)
CLOSE = datetime(2026, 10, 2, 14, 0, tzinfo=timezone.utc)
SESSION_OPEN = datetime(2026, 10, 1, 13, 0, tzinfo=timezone.utc)
SESSION_NOW = datetime(2026, 10, 1, 13, 2, 30, tzinfo=timezone.utc)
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


class _ByFrame:
    """Returns the captured inputs of the frame it is asked for."""

    def __init__(self) -> None:
        self.calls: list[dict] = []

    async def __call__(self, **kwargs):
        self.calls.append(kwargs)
        return _load({"30m": "gc_30m", "4h": "gc_4h"}[kwargs["frame"]])[1]


class _BlockingAsk:
    """Says when it was entered, then holds its answer until it is released."""

    def __init__(self) -> None:
        self.entered = threading.Event()
        self.release = threading.Event()

    def __call__(self, *args):
        self.entered.set()
        self.release.wait(5)
        return ANSWERED


class _Rig:
    def __init__(self) -> None:
        self.bus = EventBus()
        self.events: list[OutlookRunCompleted] = []
        self.completed = asyncio.Event()
        self.bus.subscribe(OutlookRunCompleted, self._on_completed)

    def _on_completed(self, event: OutlookRunCompleted) -> None:
        self.events.append(event)
        self.completed.set()

    async def completion(self) -> None:
        await asyncio.wait_for(self.completed.wait(), 5)
        self.completed.clear()

    def service(self, *, load, ask=None, clock=None, sleep=None) -> OutlookService:
        seams = {"load": load, "clock": clock or (lambda: NOW)}
        if ask is not None:
            seams["ask"] = ask
        if sleep is not None:
            seams["sleep"] = sleep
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


async def test_the_fact_sheet_is_built_and_rendered_off_the_event_loop(
    bd_session, rig, gc_30m, monkeypatch
):
    _, inputs = gc_30m
    threads: dict[str, int] = {}

    def recording_build(*args, **kwargs):
        threads["build"] = threading.get_ident()
        return build(*args, **kwargs)

    real_render = FactSheet.render

    def recording_render(sheet):
        threads["render"] = threading.get_ident()
        return real_render(sheet)

    monkeypatch.setattr("booksmart.outlook.service.build", recording_build)
    monkeypatch.setattr(FactSheet, "render", recording_render)
    loop_thread = threading.get_ident()
    await rig.service(load=_Load(inputs), ask=_Ask()).run_scheduled("30m", CLOSE)
    assert set(threads) == {"build", "render"}, f"a step never ran: {sorted(threads)}"
    for step, thread in threads.items():
        assert thread != loop_thread, f"{step} of the fact sheet ran on the event loop's thread"


class _CheckedAsk:
    """Records the keyword arguments it was asked with."""

    def __init__(self) -> None:
        self.calls: list[tuple[tuple, dict]] = []

    def __call__(self, *args, **checks):
        self.calls.append((args, checks))
        return ANSWERED


class _Horizon:
    """Synthetic session and day inputs for the moment a run asks about."""

    def __init__(self, events=None) -> None:
        self.events = events

    async def __call__(self, **kwargs):
        if kwargs["frame"] in ("30m", "4h"):
            return _load({"30m": "gc_30m", "4h": "gc_4h"}[kwargs["frame"]])[1]
        return horizon_inputs(int(kwargs["as_of"].timestamp()), events=self.events)


@pytest.mark.parametrize(
    ("frame", "named"), (("session", "the New York session frame"), ("day", "the day frame"))
)
async def test_a_session_or_day_run_is_stored_under_its_own_frame(bd_session, rig, frame, named):
    clock = lambda: SESSION_NOW  # noqa: E731
    accepted = rig.service(load=_Horizon(), ask=_CheckedAsk(), clock=clock).request_run(frame)
    await rig.completion()
    assert accepted == (True, None)
    (row,) = await _rows(bd_session)
    assert row.frame == frame
    assert row.status == "answered"
    assert named in row.facts["head"], f"the stored sheet is not the {frame} sheet: {row.facts['head']}"
    assert rig.events[0].frame == frame


async def test_the_sheets_answer_checks_reach_the_model_call(bd_session, rig):
    ask = _CheckedAsk()
    releases = [release(int(SESSION_NOW.timestamp()) + 3600, "ISM Manufacturing PMI")]
    service = rig.service(load=_Horizon(releases), ask=ask, clock=lambda: SESSION_NOW)
    await service.run_scheduled("session", SESSION_OPEN)
    ((args, checks),) = ask.calls
    assert args[0] == "GC" and args[3] == "session"
    assert checks["change_family"] == "L"
    (ahead,) = checks["ahead"]
    assert "ISM Manufacturing PMI" in next(
        line for line in args[1].splitlines() if line.startswith(f"{ahead} ")
    )


async def test_a_candle_frame_run_passes_no_answer_check(bd_session, rig, gc_30m):
    ask = _CheckedAsk()
    await rig.service(load=_Load(gc_30m[1]), ask=ask).run_scheduled("30m", CLOSE)
    ((_, checks),) = ask.calls
    assert checks == {}


async def test_a_tick_after_the_session_open_runs_the_session_frame_too(bd_session, rig):
    service = rig.service(load=_Horizon(), ask=_CheckedAsk())
    await service.tick(T("2026-10-01T12:50:00Z"))
    wake = await service.tick(T("2026-10-01T13:02:30Z"))
    assert [event.frame for event in rig.events] == ["30m", "session"]
    assert wake == T("2026-10-01T13:30:00Z")
    session_row = (await _rows(bd_session))[-1]
    assert session_row.trigger == "scheduled"
    assert session_row.close_at.replace(tzinfo=None) == datetime(2026, 10, 1, 13, 0, 0)


def T(text: str) -> datetime:
    """A UTC time of 2026-10-02, or the whole stamp when ``text`` carries a date."""
    stamp = text if "T" in text else f"2026-10-02T{text}"
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


async def test_a_request_is_accepted_and_stored_as_on_demand(bd_session, rig):
    service = rig.service(load=_ByFrame(), ask=_Ask())
    accepted = service.request_run("30m")
    await rig.completion()
    assert accepted == (True, None)
    (row,) = await _rows(bd_session)
    assert row.trigger == "on_demand"
    assert row.close_at is None
    assert row.frame == "30m"
    (event,) = rig.events
    assert event.trigger == "on_demand"


async def test_a_request_is_refused_while_a_run_is_in_flight(bd_session, rig):
    ask = _BlockingAsk()
    service = rig.service(load=_ByFrame(), ask=ask)
    first = service.request_run("30m")
    second = service.request_run("4h")
    assert await asyncio.to_thread(ask.entered.wait, 5)
    third = service.request_run("4h")
    ask.release.set()
    await rig.completion()
    fourth = service.request_run("4h")
    await rig.completion()
    assert [first, second, third, fourth] == [
        (True, None),
        (False, "30m"),
        (False, "30m"),
        (True, None),
    ]
    assert [row.frame for row in await _rows(bd_session)] == ["30m", "4h"]


async def test_a_request_is_refused_while_a_scheduled_run_is_in_flight(bd_session, rig):
    ask = _BlockingAsk()
    service = rig.service(load=_ByFrame(), ask=ask)
    scheduled = asyncio.create_task(service.run_scheduled("4h", CLOSE))
    assert await asyncio.to_thread(ask.entered.wait, 5)
    refused = service.request_run("30m")
    ask.release.set()
    await scheduled
    assert refused == (False, "4h")
    assert len(await _rows(bd_session)) == 1


async def test_a_scheduled_run_waits_for_a_run_in_flight(bd_session, rig):
    ask = _BlockingAsk()
    service = rig.service(load=_ByFrame(), ask=ask)
    service.request_run("30m")
    assert await asyncio.to_thread(ask.entered.wait, 5)
    scheduled = asyncio.create_task(service.run_scheduled("30m", CLOSE))
    for _ in range(3):
        await asyncio.sleep(0)
    assert not scheduled.done()
    assert rig.events == []
    ask.release.set()
    await rig.completion()
    await scheduled
    assert [event.trigger for event in rig.events] == ["on_demand", "scheduled"]
    assert len(await _rows(bd_session)) == 2


async def test_the_first_tick_arms_and_runs_nothing(bd_session, rig):
    load = _ByFrame()
    wake = await rig.service(load=load, ask=_Ask()).tick(T("14:10:00Z"))
    assert wake == T("14:30:00Z")
    assert rig.events == []
    assert await _rows(bd_session) == []
    assert load.calls == []


async def test_a_tick_at_the_armed_time_runs_the_due_frame_once(bd_session, rig):
    service = rig.service(load=_ByFrame(), ask=_Ask())
    await service.tick(T("14:10:00Z"))
    wake = await service.tick(T("14:30:00Z"))
    await service.tick(T("14:30:00Z"))
    assert wake == T("15:00:00Z")
    (event,) = rig.events
    assert event.frame == "30m"
    assert event.trigger == "scheduled"
    (row,) = await _rows(bd_session)
    assert row.close_at.replace(tzinfo=None) == datetime(2026, 10, 2, 14, 30, 0)


async def test_a_tick_runs_both_frames_in_order_when_both_are_due(bd_session, rig):
    service = rig.service(load=_ByFrame(), ask=_Ask())
    await service.tick(T("13:50:00Z"))
    wake = await service.tick(T("14:00:00Z"))
    assert [event.frame for event in rig.events] == ["30m", "4h"]
    assert wake == T("14:30:00Z")


async def test_a_break_tick_answers_the_last_candle_and_the_break_bells_run_nothing(bd_session, rig):
    service = rig.service(load=_ByFrame(), ask=_Ask())
    await service.tick(T("2026-10-01T20:44:00Z"))
    wake = await service.tick(T("2026-10-01T21:00:00Z"))
    assert [event.frame for event in rig.events] == ["30m", "4h"]
    rows = await _rows(bd_session)
    assert [row.close_at.replace(tzinfo=None) for row in rows] == [
        datetime(2026, 10, 1, 21, 0, 0),
        datetime(2026, 10, 1, 21, 0, 0),
    ]
    assert wake == T("2026-10-01T21:30:00Z")
    wake = await service.tick(T("2026-10-01T21:30:00Z"))
    assert len(rig.events) == 2
    assert wake == T("2026-10-01T22:00:00Z")


async def test_the_loop_sleeps_to_the_earliest_armed_time(rig):
    slept: list[float] = []

    async def sleep(seconds):
        slept.append(seconds)
        raise asyncio.CancelledError

    service = rig.service(load=_ByFrame(), clock=lambda: T("14:10:00Z"), sleep=sleep)
    with pytest.raises(asyncio.CancelledError):
        await service.schedule_loop()
    assert slept == [1200.0]


async def test_an_error_in_one_pass_of_the_loop_does_not_stop_it(rig):
    slept: list[float] = []
    readings = iter([RuntimeError("boom")])

    def clock():
        for reading in readings:
            raise reading
        return T("14:10:00Z")

    async def sleep(seconds):
        slept.append(seconds)
        if len(slept) == 2:
            raise asyncio.CancelledError

    service = rig.service(load=_ByFrame(), clock=clock, sleep=sleep)
    with pytest.raises(asyncio.CancelledError):
        await service.schedule_loop()
    assert slept == [30, 1200.0]

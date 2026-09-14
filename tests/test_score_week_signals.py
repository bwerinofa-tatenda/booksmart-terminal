"""The weekly scorer's clash detector against the terminal CLOSED status.

`disagreements()` reports one row per place the tape and the live record
differ. A ladder that completed live and then gave level back is not such a
place, and the ordering of the two touches is what separates the two cases.
"""

from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone

from booksmart.research.episode_outcomes import Bar
from scripts.score_week_signals import (
    Event,
    ScoredSignal,
    SignalRow,
    disagreements,
    main,
    render,
    score_all,
)

_AT = datetime(2026, 9, 2, 14, 0, 30, tzinfo=timezone.utc)
_OPEN = _AT.replace(second=0)
_INSTRUMENT = "GCZ6:COMEX"
_CODE = "020926LON1"
_HORIZONS = [5]
_TAPE_END = {"GCZ6": _OPEN + timedelta(minutes=5)}

_WON_THEN_GAVE_BACK = [
    (3501.0, 3499.0),
    (3506.0, 3499.0),  # T1
    (3521.0, 3504.0),  # T2 and T3
    (3512.0, 3505.0),
    (3506.0, 3489.0),  # the stop, after the whole ladder
    (3500.0, 3495.0),
]

_STOPPED_MID_LADDER = [
    (3501.0, 3499.0),
    (3506.0, 3499.0),  # T1
    (3507.0, 3489.0),  # the stop, with T2 and T3 still unhit
    (3521.0, 3505.0),  # T2 and T3, after the stop
    (3512.0, 3505.0),
    (3500.0, 3495.0),
]

_LADDER = (("TARGET_HIT", 0, 75), ("TARGET_HIT", 1, 130), ("TARGET_HIT", 2, 160))


def _bars(shape: list[tuple[float, float]]) -> list[Bar]:
    return [
        Bar(at=_OPEN + timedelta(minutes=n), high=high, low=low, close=(high + low) / 2)
        for n, (high, low) in enumerate(shape)
    ]


def _scored(shape: list[tuple[float, float]], status: str) -> ScoredSignal:
    row = SignalRow(
        id=9001,
        instrument=_INSTRUMENT,
        side="LONG",
        signal_code=_CODE,
        tier="MEDIUM",
        generated_at=_AT,
        entry=3500.0,
        stop=3490.0,
        targets=(3505.0, 3510.0, 3520.0),
        target_hit=(True, True, True),
        status=status,
        level_price=None,
    )
    constructed, _ = score_all([row], {"GCZ6": _bars(shape)}, _HORIZONS)
    return constructed[0]


def _live(*updates: tuple[str, int | None, int]) -> dict[tuple[str, str], list[Event]]:
    members = [
        Event(
            signal_code=_CODE,
            instrument=_INSTRUMENT,
            update_type=kind,
            target_index=index,
            ts=_OPEN + timedelta(seconds=offset),
        )
        for kind, index, offset in updates
    ]
    return {(_CODE, _INSTRUMENT): members}


def _seen(clashes: list[dict[str, str]]) -> list[tuple[str, str]]:
    return [(row["field"], row["class"]) for row in clashes]


def test_a_closed_ladder_that_gives_level_back_is_not_a_clash():
    item = _scored(_WON_THEN_GAVE_BACK, "CLOSED")
    assert item.score.target_hit_at[-1] is not None
    assert item.score.stop_hit_at > item.score.target_hit_at[-1]

    clashes = disagreements([item], _live(*_LADDER), _TAPE_END)

    assert clashes == [], (
        f"signal {item.row.id} closed with its ladder complete and touched its "
        f"stop afterwards, so the tape and the live record do not disagree, "
        f"but got {_seen(clashes)}"
    )


def test_a_closed_signal_stopped_before_its_last_target_still_clashes():
    item = _scored(_STOPPED_MID_LADDER, "CLOSED")
    assert item.score.stop_hit_at < item.score.target_hit_at[-1]

    clashes = disagreements([item], _live(*_LADDER), _TAPE_END)

    fields = [row["field"] for row in clashes]
    assert "stop" in fields and "status" in fields, (
        f"signal {item.row.id} touched its stop before its last target, so the "
        f"two records really do differ and both whole-signal rows are owed, "
        f"but the fields are {fields}"
    )


def test_an_invalidated_signal_that_stopped_out_still_agrees():
    item = _scored(_WON_THEN_GAVE_BACK, "INVALIDATED")
    live = _live(*_LADDER, ("STOP_HIT", None, 260))

    clashes = disagreements([item], live, _TAPE_END)

    assert clashes == [], (
        f"signal {item.row.id} stopped out in both records, so nothing "
        f"differs, but got {_seen(clashes)}"
    )


def test_an_active_signal_that_touched_its_stop_still_clashes():
    item = _scored(_WON_THEN_GAVE_BACK, "ACTIVE")

    clashes = disagreements([item], _live(*_LADDER), _TAPE_END)

    fields = [row["field"] for row in clashes]
    assert "stop" in fields and "status" in fields, (
        f"signal {item.row.id} is still ACTIVE with its stop touched, so "
        f"nothing terminalised it and both whole-signal rows are owed, but "
        f"the fields are {fields}"
    )


_HALT_AT = datetime(2026, 9, 9, 20, 0, 30, tzinfo=timezone.utc)
_HALT_OPEN_MINUTES = [*range(15), *range(30, 60)]


def _halt_tape() -> dict[str, list[Bar]]:
    base = _HALT_AT.replace(second=0)
    return {
        "ESZ6": [
            Bar(at=base + timedelta(minutes=m), high=5001.0, low=4999.0, close=5000.0)
            for m in _HALT_OPEN_MINUTES
        ]
    }


def _es_row(**kw) -> SignalRow:
    base = {
        "id": 9101,
        "instrument": "ESZ6:CME",
        "side": "LONG",
        "signal_code": "090926LON1",
        "tier": "LOW",
        "generated_at": _HALT_AT,
        "entry": 5000.0,
        "stop": 4990.0,
        "targets": (5010.0, 5020.0, 5030.0),
        "target_hit": (False, False, False),
        "status": None,
        "level_price": None,
    }
    return SignalRow(**{**base, **kw})


def test_a_constructed_window_across_the_halt_is_complete():
    constructed, _ = score_all([_es_row()], _halt_tape(), [60])
    assert constructed[0].complete[60] is True, (
        "ES held a bar on every open minute of the hour across the 16:15 ET halt, "
        f"but the 60-minute window read {constructed[0].complete}"
    )


def test_an_emission_race_across_the_halt_is_complete():
    row = _es_row(
        id=9102, signal_code="EP-1", side="SHORT", entry=None, stop=None,
        targets=(), target_hit=(),
    )
    _, emissions = score_all([row], _halt_tape(), [60])
    assert emissions[0].complete[60] is True, (
        "ES held a bar on every open minute of the hour across the 16:15 ET halt, "
        f"but the 60-minute race read {emissions[0].complete}"
    )


def test_an_emission_on_an_unrecognised_product_reads_as_one():
    row = _es_row(
        id=9103, instrument="CLZ6:NYMEX", signal_code="EP-2", side="SHORT", entry=None,
        stop=None, targets=(), target_hit=(),
    )
    _, emissions = score_all([row], {"CLZ6": _halt_tape()["ESZ6"]}, [60])
    got = (emissions[0].distance, emissions[0].races, emissions[0].reason)
    assert got == (None, {}, "unrecognised product"), (
        "CLZ6 has tape but no registered product, so its emission should read as an "
        f"unrecognised product with no distance and no race, but got {got}"
    )


def test_the_title_carries_the_run_date():
    page = render([], [], {}, [], [60], "2026-09-07T06:28:59Z", {}, run_date="2026-09-19")
    assert page.splitlines()[0].endswith(", 2026-09-19"), page.splitlines()[0]


class _ClockAt2330Z(datetime):
    @classmethod
    def now(cls, tz=None):
        instant = datetime(2026, 9, 19, 23, 30, tzinfo=timezone.utc)
        if tz is None:  # a local clock two hours ahead of UTC already reads the 20th
            return instant.astimezone(timezone(timedelta(hours=2))).replace(tzinfo=None)
        return instant.astimezone(tz)


def test_main_titles_the_page_with_the_utc_run_date(monkeypatch, capsys):
    monkeypatch.setattr("scripts.score_week_signals.datetime", _ClockAt2330Z)
    monkeypatch.setattr("scripts.score_week_signals.load", lambda since, horizon: ([], [], {}))
    monkeypatch.setattr(sys, "argv", ["score_week_signals.py", "--horizon-minutes", "60"])
    main()

    first = capsys.readouterr().out.splitlines()[0]
    assert first.endswith(", 2026-09-19"), (
        f"main ran at 2026-09-19 23:30Z, so the title should carry that UTC date, "
        f"but its first line is {first!r}"
    )

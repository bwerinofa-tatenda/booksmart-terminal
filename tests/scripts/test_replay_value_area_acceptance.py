"""The acceptance replay script's own tests.

Only the six pure helpers are covered, and every input is a hand-built row
dictionary of strings, which is the shape ``scripts.replay_ledger.query``
returns. Nothing here reads the database, starts docker, or replays a phase: the
tests are the leg's whole run.

The four mutants the plan names are the four rows that carry the behaviour they
break: a live close preferred over a bar close, a tie in the per-day volume
rule going to the name that sorts first, ``current_cme_day_start`` an hour
early, and the ``VOLUME_PROFILE_`` refusal removed.
"""

from __future__ import annotations

import asyncio
import subprocess
from datetime import date, datetime, timedelta, timezone

import pytest

import scripts.replay_value_area_acceptance as acceptance
from booksmart.research.acceptance_replay import (
    EpisodeKey,
    Judged,
    Print,
    ReplayResult,
    Session,
    TapeMinute,
)
from booksmart.research.acceptance_scoring import Cell, Tally
from booksmart.research.episode_outcomes import Bar, RaceVerdict
from scripts.replay_value_area_acceptance import (
    assemble_bar_sessions,
    assemble_sessions,
    current_cme_day_start,
    judged_parity,
    main,
    outside_spans,
    overflow_spans,
    parity_universe,
    precision_eligible,
)

_STAMP = "2026-09-10 14:05:00+00"
_SECOND_STAMP = "2026-09-10 14:06:00+00"
_NEXT_STAMP = "2026-09-11 14:05:00+00"
_DAY = date(2026, 9, 10)
_NEXT_DAY = date(2026, 9, 11)
_MINUTE = datetime(2026, 9, 10, 14, 5, tzinfo=timezone.utc)
_NEXT_MINUTE = datetime(2026, 9, 11, 14, 5, tzinfo=timezone.utc)


def _print_row(instrument: str, minute: str, price: float, volume: int) -> dict[str, str]:
    return {"instrument": instrument, "minute": minute, "price": str(price), "volume": str(volume)}


def _close_row(instrument: str, minute: str, close: float) -> dict[str, str]:
    return {"instrument": instrument, "minute": minute, "close": str(close)}


def _bar_row(
    instrument: str, minute: str, high: float, low: float, close: float, volume: int
) -> dict[str, str]:
    return {
        "instrument": instrument,
        "minute": minute,
        "high": str(high),
        "low": str(low),
        "close": str(close),
        "volume": str(volume),
    }


def _sessions(sessions) -> list[tuple[str, date]]:
    return [(session.instrument, session.day) for session in sessions]


def _utc(*parts: int) -> datetime:
    return datetime(*parts, tzinfo=timezone.utc)


def _drop_row(prev_time: str, time: str, prev: str, value: str) -> dict[str, str]:
    return {"prev_time": prev_time, "time": time, "prev": prev, "value": value}


def _minute_at(offset: int) -> datetime:
    return _MINUTE + timedelta(minutes=offset)


def _pooling_result() -> ReplayResult:
    """One session of nine closes against a session value area and four fixed levels.

    The prior value area high, 110, is closed above twice from minute 1 and once
    at minute 6. The prior value area low, 90, is closed below twice from minute
    4. Every other run sits on a level's inward side, which no fixed kind scores.
    """
    closes = (100.0, 112.0, 113.0, 100.0, 88.0, 87.0, 111.0, 100.0, 100.0)
    areas = {
        "session": (95.0, 105.0),
        "pvah": (110.0, 110.0),
        "pval": (90.0, 90.0),
        "pdh": (120.0, 120.0),
        "pdl": (80.0, 80.0),
    }
    judged = {
        kind: [
            [
                Judged(_minute_at(offset), close, val, vah, (Print(close, 100),))
                for offset, close in enumerate(closes)
            ]
        ]
        for kind, (val, vah) in areas.items()
    }
    return ReplayResult(judged=judged, events={}, episodes=[], levels=[], profile_only=0)


def _split_volume_result() -> ReplayResult:
    """Two closes above a level of 110, with most of each minute's volume inside it.

    Each minute prints 100 contracts at 100 and 60 at 112, so the run holds 320
    contracts counted by the minute and 120 counted beyond the edge.
    """
    closes = (112.0, 112.0, 100.0, 100.0)
    session = [
        Judged(_minute_at(offset), close, 110.0, 110.0, (Print(100.0, 100), Print(112.0, 60)))
        for offset, close in enumerate(closes)
    ]
    judged = {kind: [session] for kind in acceptance.KINDS}
    return ReplayResult(judged=judged, events={}, episodes=[], levels=[], profile_only=0)


def _wait(offset: int) -> datetime:
    """Half a second into a minute, which is where a directive cycle stamps a WAIT."""
    return _minute_at(offset) + timedelta(seconds=0.5)


def _two_day_result() -> ReplayResult:
    """A first session that never closes back inside its value area, then a quiet one."""
    first = [
        Judged(_minute_at(offset), 112.0, 95.0, 105.0, (Print(112.0, 100),))
        for offset in range(4)
    ]
    second = [
        Judged(_NEXT_MINUTE + timedelta(minutes=offset), 100.0, 95.0, 105.0, (Print(100.0, 100),))
        for offset in range(4)
    ]
    judged = {kind: [first, second] for kind in acceptance.KINDS}
    return ReplayResult(judged=judged, events={}, episodes=[], levels=[], profile_only=0)


def _cell_entry(rule: str, form: str, min_closes: int, q: float, floor: int | None) -> dict:
    """One cell as ``fit.json`` holds it."""
    return {"cell": {"rule": rule, "form": form, "min_closes": min_closes, "q": q, "floor": floor}}


def _fit_without(*missing: tuple[str, str]) -> dict:
    """A fit that chose a beyond absolute cell for every product and kind but the named pairs."""
    chosen = _cell_entry("beyond", "absolute", 3, 0.5, 200)
    return {
        product: {
            "cells": {
                f"{kind}|beyond|absolute": None if (product, kind) in missing else chosen
                for kind in acceptance.VERDICT_KINDS
            }
        }
        for product in acceptance.PRODUCTS
    }


_MINUTE_ARM = Cell("minute", "absolute", 2, 0.0, 150)
_BEYOND_ARM = Cell("beyond", "absolute", 2, 0.0, 150)
_MINUTE_FIT = Cell("minute", "absolute", 3, 0.5, 200)
_BEYOND_FIT = Cell("beyond", "absolute", 4, 1.0, 300)


def _replacement_outcomes(
    monkeypatch, cells: dict, spreads: dict[Cell, int], label: str
) -> list[str]:
    """The outcome of every replacement row whose label starts as given.

    ``cells`` is the fit's choice per key, as ``fit.json`` holds it, and
    ``spreads`` is each cell's holdout spread in hundredths.
    """

    def canned(members, cell, races, by_slot, overall):
        return [], [], Tally(100, 50 + spreads[cell]), Tally(100, 50)

    monkeypatch.setattr(acceptance, "_scored", canned)
    members = {rule: [] for rule in acceptance.COUNT_RULES}
    fitted = {"GC": {"cells": cells}}
    rows = acceptance._replacement_rows("session", "GC", members, {}, fitted, 0.0, {})
    return [row[3] for row in rows if row[0].startswith(label)]


def _rescored(monkeypatch, cells) -> tuple[list[str], list[str]]:
    """The bar re-score over two stored minutes, and every query it sent."""
    stamps = (_STAMP, _SECOND_STAMP)
    tapes = {
        "sum(volume)": [_print_row("GCZ6", stamp, 3400.0, 5) for stamp in stamps],
        "array_agg": [_close_row("GCZ6", stamp, 3400.0) for stamp in stamps],
        "minute_bars": [_bar_row("GCZ6", stamp, 3400.2, 3400.0, 3400.1, 6) for stamp in stamps],
    }
    sent: list[str] = []

    def fake_query(sql: str) -> list[dict[str, str]]:
        sent.append(sql)
        return next(rows for marker, rows in tapes.items() if marker in sql)

    monkeypatch.setattr(acceptance, "query", fake_query)
    monkeypatch.setattr(acceptance, "load_bars", lambda since=None: {})
    window = (
        datetime(2026, 9, 9, 21, 0, tzinfo=timezone.utc),
        datetime(2026, 9, 10, 21, 0, tzinfo=timezone.utc),
    )
    by_kind = dict.fromkeys(acceptance.VERDICT_KINDS, cells)
    lines = asyncio.run(acceptance._rescore("GC", window, by_kind, 0.0, {}))
    return lines, sent


def test_a_live_close_is_preferred_over_the_bar_close():
    sessions = assemble_sessions(
        [_print_row("GCZ6", _STAMP, 3400.0, 10)],
        [_close_row("GCZ6", _STAMP, 3401.0)],
        [_bar_row("GCZ6", _STAMP, 3402.0, 3399.0, 3400.5, 40)],
    )

    assert [(minute.close, minute.live) for minute in sessions[0].minutes] == [(3401.0, True)]


def test_a_minute_with_no_live_trade_closes_on_the_bar_close():
    sessions = assemble_sessions(
        [_print_row("GCZ6", _STAMP, 3400.0, 10)],
        [],
        [_bar_row("GCZ6", _STAMP, 3402.0, 3399.0, 3400.5, 40)],
    )

    assert [(minute.close, minute.live) for minute in sessions[0].minutes] == [(3400.5, False)]


def test_a_minute_with_neither_close_is_profile_only():
    sessions = assemble_sessions([_print_row("GCZ6", _STAMP, 3400.0, 10)], [], [])

    assert [(minute.close, minute.live) for minute in sessions[0].minutes] == [(None, False)]


def test_a_close_only_minute_still_becomes_a_tape_minute():
    sessions = assemble_sessions([], [_close_row("GCZ6", _STAMP, 3401.0)], [])

    assert len(sessions[0].minutes) == 1
    assert sessions[0].minutes[0].prints == ()
    assert sessions[0].minutes[0].close == 3401.0


def test_the_busiest_instrument_keeps_the_day_and_a_tie_goes_to_the_last_name():
    prints = [
        _print_row("GCG7", _STAMP, 3600.0, 300),
        _print_row("GCZ6", _STAMP, 3400.0, 100),
        _print_row("GCG7", _NEXT_STAMP, 3600.0, 100),
        _print_row("GCH7", _NEXT_STAMP, 3500.0, 100),
    ]

    assert _sessions(assemble_sessions(prints, [], [])) == [
        ("GCG7", _DAY),
        ("GCH7", _NEXT_DAY),
    ]


def test_a_bar_minute_becomes_prints_with_no_live_close():
    sessions = assemble_bar_sessions(
        [
            _bar_row("GCZ6", _STAMP, 3400.2, 3400.0, 3400.1, 4),
            _bar_row("GCZ6", _SECOND_STAMP, 3400.4, 3400.0, 3400.1, 4),
        ],
        0.1,
    )

    first, second = sessions[0].minutes
    assert (first.live, first.close) == (False, 3400.1)
    assert [(printed.price, printed.volume) for printed in first.prints] == [
        (3400.0, 1),
        (3400.1, 2),
        (3400.2, 1),
    ]
    assert [(printed.price, printed.volume) for printed in second.prints] == [
        (3400.0, 1),
        (3400.1, 1),
        (3400.2, 1),
        (3400.3, 1),
    ]


def test_a_session_keeps_its_minutes_in_time_order():
    starts = [datetime(2026, 9, 10, 14, minute, tzinfo=timezone.utc) for minute in range(12)]
    stamps = [start.strftime("%Y-%m-%d %H:%M:%S+00") for start in starts]

    sessions = assemble_sessions(
        [_print_row("GCZ6", stamp, 3400.0, 1) for stamp in reversed(stamps)], [], []
    )

    assert [minute.start for minute in sessions[0].minutes] == starts


def test_a_bar_session_keeps_its_minutes_in_time_order():
    sessions = assemble_bar_sessions(
        [
            _bar_row("GCZ6", _SECOND_STAMP, 3400.1, 3400.0, 3400.1, 2),
            _bar_row("GCZ6", _STAMP, 3400.1, 3400.0, 3400.1, 2),
        ],
        0.1,
    )

    assert [minute.start for minute in sessions[0].minutes] == [
        _MINUTE,
        _MINUTE + timedelta(minutes=1),
    ]


def test_replay_reads_each_tape_as_a_flat_list_of_rows(monkeypatch):
    stamps = (_STAMP, _SECOND_STAMP)
    tapes = {
        "sum(volume)": [_print_row("GCZ6", stamp, 3400.0, 5) for stamp in stamps],
        "array_agg": [_close_row("GCZ6", stamp, 3400.0) for stamp in stamps],
        "minute_bars": [],
    }

    def fake_query(sql: str) -> list[dict[str, str]]:
        return next(rows for marker, rows in tapes.items() if marker in sql)

    monkeypatch.setattr(acceptance, "query", fake_query)
    window = (
        datetime(2026, 9, 9, 21, 0, tzinfo=timezone.utc),
        datetime(2026, 9, 10, 21, 0, tzinfo=timezone.utc),
    )

    sessions, _ = asyncio.run(acceptance._replay("GC", window, None))

    assert [session.instrument for session in sessions] == ["GCZ6"]
    assert [minute.start for minute in sessions[0].minutes] == [
        _MINUTE,
        _MINUTE + timedelta(minutes=1),
    ]


def test_current_cme_day_start_reads_summer_and_winter():
    summer = current_cme_day_start(datetime(2026, 7, 15, 12, 0, tzinfo=timezone.utc))
    winter = current_cme_day_start(datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc))

    assert summer == datetime(2026, 7, 14, 21, 0, tzinfo=timezone.utc)
    assert winter == datetime(2026, 1, 14, 22, 0, tzinfo=timezone.utc)


def test_current_cme_day_start_keeps_the_boundary_minute_inclusive():
    at_five = current_cme_day_start(datetime(2026, 7, 14, 21, 0, tzinfo=timezone.utc))
    after = current_cme_day_start(datetime(2026, 7, 14, 21, 1, tzinfo=timezone.utc))
    before = current_cme_day_start(datetime(2026, 7, 14, 20, 59, tzinfo=timezone.utc))

    assert at_five == datetime(2026, 7, 14, 21, 0, tzinfo=timezone.utc)
    assert after == at_five
    assert before == datetime(2026, 7, 13, 21, 0, tzinfo=timezone.utc)


def test_parity_universe_splits_on_the_replayed_cme_day_and_instrument():
    a = EpisodeKey("GCZ6", "LONG", "PROMOTED", _MINUTE)
    b = EpisodeKey("GCG7", "LONG", "PROMOTED", _MINUTE)
    c = EpisodeKey("GCZ6", "LONG", "PROMOTED", _NEXT_MINUTE)
    d = EpisodeKey("GCG7", "LONG", "PROMOTED", _NEXT_MINUTE)
    sessions = [
        Session("GCZ6", _DAY, ()),
        Session("GCG7", _NEXT_DAY, ()),
    ]

    stored_in, stored_out = parity_universe([a, b, c, d], sessions)

    assert stored_in == [a, d]
    assert stored_out == [b, c]


def test_precision_eligible_needs_the_stored_span_and_a_live_minute():
    first = datetime(2026, 9, 10, 14, 0, tzinfo=timezone.utc)
    last = datetime(2026, 9, 10, 16, 0, tzinfo=timezone.utc)
    spans = {"GCZ6": (first, last)}
    live = {("GCZ6", _MINUTE)}
    key = EpisodeKey("GCZ6", "LONG", "PROMOTED", _MINUTE)
    quiet = EpisodeKey("GCZ6", "LONG", "PROMOTED", _NEXT_MINUTE)
    before = EpisodeKey("GCZ6", "LONG", "PROMOTED", first - timedelta(minutes=1))
    foreign = EpisodeKey("GCG7", "LONG", "PROMOTED", _MINUTE)

    assert precision_eligible(key, spans, live) is True
    assert precision_eligible(quiet, spans, live) is False
    assert precision_eligible(before, spans, live) is False
    assert precision_eligible(foreign, spans, live) is False


def test_main_refuses_to_run_with_a_volume_profile_variable_set(monkeypatch, capsys, tmp_path):
    def no_subprocess(*args, **kwargs):
        raise AssertionError("a subprocess ran, so the refusal did not stop main")

    monkeypatch.setenv("VOLUME_PROFILE_X", "1")
    monkeypatch.setattr(subprocess, "run", no_subprocess)

    assert main(["--phase", "parity", "--product", "GC", "--out", str(tmp_path)]) == 2
    assert "VOLUME_PROFILE_X" in capsys.readouterr().out


def test_overflow_spans_run_from_a_rise_to_a_process_start_or_the_cme_day_end():
    rows = [
        _drop_row("2026-09-22 14:02:31.355697+00", "2026-09-22 14:03:10.27201+00", "0.0000", "812.0000"),
        _drop_row("2026-09-22 14:03:10.27201+00", "2026-09-22 14:03:52.773865+00", "812.0000", "900.0000"),
        _drop_row("2026-09-22 16:00:02.5+00", "2026-09-22 16:00:40+00", "900.0000", "0.0000"),
        _drop_row("2026-09-22 19:10:05.1+00", "2026-09-22 19:10:44.2+00", "0.0000", "40.0000"),
        _drop_row("2026-09-23 13:30:05.3+00", "2026-09-23 13:30:47.4+00", "5000.0000", "120.0000"),
    ]

    assert overflow_spans(rows) == [
        (_utc(2026, 9, 22, 14, 2), _utc(2026, 9, 22, 16, 0, 40)),
        (_utc(2026, 9, 22, 19, 10), _utc(2026, 9, 22, 21, 0)),
        (_utc(2026, 9, 23, 13, 30), _utc(2026, 9, 23, 21, 0)),
    ]


def test_outside_spans_drops_a_key_from_the_span_start_up_to_its_end():
    span = (_utc(2026, 9, 22, 14, 2), _utc(2026, 9, 22, 16, 0, 40))
    before = EpisodeKey("NQZ6", "LONG", "PROMOTED", _utc(2026, 9, 22, 14, 1))
    at_start = EpisodeKey("NQZ6", "LONG", "PROMOTED", _utc(2026, 9, 22, 14, 2))
    inside = EpisodeKey("NQZ6", "LONG", "PROMOTED", _utc(2026, 9, 22, 15, 0))
    last_minute = EpisodeKey("NQZ6", "LONG", "PROMOTED", _utc(2026, 9, 22, 16, 0))
    after = EpisodeKey("NQZ6", "SHORT", "INVALIDATED", _utc(2026, 9, 22, 16, 1))

    kept = outside_spans([before, at_start, inside, last_minute, after], [span])

    assert kept == [before, after]


def test_judged_parity_drops_overflow_keys_from_stored_and_replayed():
    span = (_utc(2026, 9, 22, 14, 2), _utc(2026, 9, 22, 16, 0, 40))
    good = EpisodeKey("NQZ6", "LONG", "PROMOTED", _utc(2026, 9, 22, 13, 0))
    stray_replayed = EpisodeKey("NQZ6", "SHORT", "PROMOTED", _utc(2026, 9, 22, 13, 30))
    lost_replayed = EpisodeKey("NQZ6", "SHORT", "INVALIDATED", _utc(2026, 9, 22, 15, 0))
    lost_stored = EpisodeKey("NQZ6", "LONG", "INVALIDATED", _utc(2026, 9, 22, 15, 30))
    minutes = tuple(
        TapeMinute(key.minute, 20000.0, True, ())
        for key in (good, stray_replayed, lost_replayed, lost_stored)
    )
    sessions = [Session("NQZ6", date(2026, 9, 22), minutes)]

    raw, judged = judged_parity(
        [good, lost_stored], [good, stray_replayed, lost_replayed], sessions, [span]
    )

    assert (raw.inside, raw.matched, raw.eligible) == (2, 1, 3), (
        "before the exclusion every stored and replayed key is counted"
    )
    assert raw.recall == 0.5
    assert raw.precision == pytest.approx(1 / 3)
    assert (judged.inside, judged.matched, judged.eligible) == (1, 1, 2), (
        "the stored key and the replayed key inside the span both leave, and the "
        "replayed key outside it stays eligible on the unfiltered stored span"
    )
    assert judged.recall == 1.0
    assert judged.precision == 0.5


def test_a_verdict_kind_pools_its_member_levels_each_on_its_away_side():
    races = {
        _minute_at(1): RaceVerdict.UP,
        _minute_at(2): RaceVerdict.UP,
        _minute_at(4): RaceVerdict.DOWN,
        _minute_at(5): RaceVerdict.UP,
        _minute_at(7): RaceVerdict.DOWN,
    }
    arm = Cell("minute", "absolute", 2, 0.0, 150)

    scored = acceptance._score_grid(_pooling_result(), races, 100.0, {})

    pooled = scored[("prior_va", "minute", "absolute")][arm]
    assert pooled == (Tally(2, 1), Tally(1, 0)), (
        "prior_va accepts the high's run at minute 2 and the low's at minute 5, and rejects "
        "the high's one-close run at minute 7; an inward-side run would add minutes 1 and 4"
    )
    assert scored[("prior_extremes", "minute", "absolute")][arm] == (Tally(0, 0), Tally(0, 0))


def test_the_bar_tier_keys_only_the_runs_accepted_at_the_live_gates():
    keys = acceptance._run_keys(_pooling_result())

    assert {key for key in keys if key[:2] == ("prior_va", "minute")} == {
        ("prior_va", "minute", "above", _minute_at(1)),
        ("prior_va", "minute", "below", _minute_at(4)),
    }, (
        "the high's one-close run at minute 6 never reaches 2 closes and 150 contracts, so it "
        "is not a run at the live gates; a fixed level still keys its away side only"
    )


def test_fit_medians_read_the_slots_back_as_new_york_minutes():
    fitted = {
        "GC": {"median_minute_volume": 212.5, "by_new_york_minute": {"570": 340.0, "0": 12.0}}
    }

    medians = acceptance._fit_medians(fitted, "GC")

    assert medians == (212.5, {570: 340.0, 0: 12.0})


def test_fit_medians_refuse_a_product_the_fit_does_not_carry():
    with pytest.raises(KeyError):
        acceptance._fit_medians({}, "GC")


def test_the_bar_rescore_never_reads_the_trades_table(monkeypatch):
    _, sent = _rescored(monkeypatch, [Cell("minute", "absolute", 2, 0.0, 150)])

    assert [sql for sql in sent if "public.trades" in sql] == [], (
        "the bar tier's re-score read public.trades; before September that table holds "
        "synthetic backfill prints or nothing"
    )


def test_the_bar_rescore_scores_a_cell_only_on_its_own_count_rule(monkeypatch):
    lines, _ = _rescored(monkeypatch, [Cell("minute", "absolute", 2, 0.0, 150)])

    kinds = [line.split("|")[1].strip() for line in lines[2:]]
    assert kinds == ["session", "prior_va", "prior_extremes"], (
        "one minute cell gives one row per verdict kind; a second row per kind is that "
        "cell scored on the runs the beyond rule counted"
    )


def test_an_acceptance_stands_from_its_accepting_close_to_the_close_that_ends_it():
    sessions = [Session("GCZ6", _DAY, ())]
    waits = [(_wait(2), "GCZ6"), (_wait(3), "GCZ6"), (_wait(4), "GCZ6")]

    summary, detail = acceptance._wait_rows(waits, sessions, _pooling_result().judged)

    assert [row[3] for row in summary] == ["0", "1", "0"], (
        "the session run is accepted on the close of minute 2, known when minute 3 opens, and "
        "ended by the close of minute 3, known when minute 4 opens, so it stands only at the "
        "WAIT inside minute 3"
    )
    assert [row[1:4] for row in detail if row[1] == "session/minute"] == [
        ("session/minute", "above", "105.00")
    ], "the standing run is the one above the session value area high"


def test_a_run_left_open_at_its_session_end_stands_only_inside_that_session():
    sessions = [Session("GCZ6", _DAY, ()), Session("GCZ6", _NEXT_DAY, ())]
    next_day_wait = _NEXT_MINUTE + timedelta(minutes=1, seconds=0.5)
    waits = [(_wait(3), "GCZ6"), (next_day_wait, "GCZ6")]

    summary, _ = acceptance._wait_rows(waits, sessions, _two_day_result().judged)

    assert [row[2:4] for row in summary] == [("yes", "1"), ("yes", "0")], (
        "the first session's run has no end stamp, so it stands to the end of that session; "
        "a 1 on the second row is that run counted at a WAIT of the next session"
    )


def test_a_wait_whose_contract_day_was_not_replayed_counts_nothing():
    sessions = [Session("GCZ6", _DAY, ())]
    waits = [(_wait(3), "GCV6:COMEX"), (_NEXT_MINUTE, "GCZ6:COMEX"), (_wait(3), "GCZ6:COMEX")]

    summary, detail = acceptance._wait_rows(waits, sessions, _pooling_result().judged)

    assert [row[1:4] for row in summary] == [
        ("GCV6", "no", "n/a"),
        ("GCZ6", "no", "n/a"),
        ("GCZ6", "yes", "1"),
    ], "a WAIT on another contract, or on a day with no session, is not replayed"
    assert len(detail) == 4, (
        "only the replayed WAIT lists acceptances: one for the session and one for the prior "
        "value area, each under both count rules"
    )


def test_the_signals_query_keeps_a_signal_that_has_no_outcome_row():
    assert "LEFT JOIN booksmart_data.signal_events" in acceptance.SIGNALS_SQL, (
        "an inner join drops every signal with no outcome row before the report can list it "
        "beside a WAIT"
    )


def test_a_signal_with_no_outcome_row_is_read_with_no_first_target_verdict():
    row = {
        "id": "7",
        "signal_code": "GC-0007",
        "instrument": "GCZ6:COMEX",
        "signal_type": "LONG",
        "generated_at": _STAMP,
        "entry": "3400.0",
        "stop": "3395.0",
        "target1": "3410.0",
        "ts": "",
        "update_type": "",
        "target_index": "",
    }

    expected = acceptance._Signal("GC-0007", _MINUTE, None)

    signals = acceptance._signals_by_product([row])

    assert signals == {"GC": [expected]}, (
        "a left join hands back one row with empty outcome columns, and that signal is kept "
        "with no verdict"
    )


def test_a_holdout_cell_says_whether_the_fit_chose_it():
    fitted = _fit_without(("ES", "prior_va"))

    assert acceptance._cell_source(fitted, "ES", "session", "beyond") == "fitted"
    assert acceptance._cell_source(fitted, "ES", "prior_va", "beyond") == "2/150, no fitted cell", (
        "the fit wrote null for this key, so the holdout reads the row at 2 closes and 150 "
        "contracts, and the row has to say so"
    )
    assert acceptance._cell_source(fitted, "ES", "session", "minute") == "2/150, no fitted cell", (
        "a key the fit never wrote is read the same way as a null"
    )


def test_the_kind_table_marks_a_verdict_read_without_a_fitted_cell():
    verdicts = {
        "GC": {"session": "fail", "prior_va": "fail", "prior_extremes": "fail"},
        "ES": {"session": "fail", "prior_va": "pass", "prior_extremes": "pass"},
        "NQ": {"session": "fail", "prior_va": "pass", "prior_extremes": "insufficient"},
    }
    fitted = _fit_without(
        ("ES", "prior_va"),
        ("GC", "prior_extremes"),
        ("ES", "prior_extremes"),
        ("NQ", "prior_extremes"),
    )

    rows = acceptance._kind_rows(verdicts, fitted)

    assert rows == [
        ("session", "fail", "fail", "fail", "fail", "fail"),
        ("prior_va", "fail", "pass (2/150)", "pass", "fail", "fail"),
        (
            "prior_extremes",
            "fail (2/150)",
            "pass (2/150)",
            "insufficient (2/150)",
            "fail",
            "insufficient",
        ),
    ], (
        "a row is the kind, the three products in the order GC, ES, NQ, the kind verdict as "
        "read, and the kind verdict with every unfitted product counted as insufficient"
    )


def test_a_kind_cannot_pass_on_the_products_a_run_left_out():
    verdicts = {"GC": dict.fromkeys(acceptance.VERDICT_KINDS, "pass")}

    rows = acceptance._kind_rows(verdicts, _fit_without())

    assert [row[1:] for row in rows] == [
        ("pass", "not run", "not run", "insufficient", "insufficient")
    ] * 3, "a kind passes only when all three products pass, and two of them did not run"


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        (0.2, 0.1, "minute wins"),
        (0.1, 0.2, "beyond wins"),
        (0.1, 0.1, "tie"),
        (None, 0.1, "not measured"),
        (0.1, None, "not measured"),
    ],
)
def test_a_comparison_of_two_spreads_names_a_tie_and_an_unmeasured_side(first, second, expected):
    assert acceptance._winner(first, second, ("minute", "beyond")) == expected


@pytest.mark.parametrize(
    ("fitted_spread", "expected"), [(20, "does not beat both"), (40, "beats both")]
)
def test_a_fitted_cell_must_beat_both_spreads_at_the_live_gates(
    monkeypatch, fitted_spread, expected
):
    cells = {"session|minute|absolute": _cell_entry("minute", "absolute", 3, 0.5, 200)}
    spreads = {_MINUTE_ARM: 10, _BEYOND_ARM: 30, _MINUTE_FIT: fitted_spread}

    outcomes = _replacement_outcomes(monkeypatch, cells, spreads, "minute: fitted absolute")

    assert outcomes == [expected], (
        f"the fitted minute cell spreads 0.{fitted_spread}, against 0.10 for the minute rule and "
        "0.30 for the beyond rule at 2 closes and 150 contracts; I15 asks it to beat both"
    )


def test_a_rule_with_nothing_fitted_says_so_in_its_replacement_rows(monkeypatch):
    spreads = {_MINUTE_ARM: 10, _BEYOND_ARM: 30}

    fitted_rows = _replacement_outcomes(monkeypatch, {}, spreads, "beyond: fitted absolute")
    share_rows = _replacement_outcomes(monkeypatch, {}, spreads, "beyond: share vs absolute")

    assert fitted_rows == ["no fitted cell"], (
        "with no fitted cell there is nothing to test against the live gates"
    )
    assert share_rows == ["no fitted share cell"]


def test_minute_is_compared_with_beyond_at_their_fitted_cells(monkeypatch):
    cells = {
        "session|minute|absolute": _cell_entry("minute", "absolute", 3, 0.5, 200),
        "session|beyond|absolute": _cell_entry("beyond", "absolute", 4, 1.0, 300),
    }
    spreads = {_MINUTE_ARM: 10, _BEYOND_ARM: 30, _MINUTE_FIT: 20, _BEYOND_FIT: 15}

    outcomes = _replacement_outcomes(
        monkeypatch, cells, spreads, "minute: fitted vs beyond: fitted"
    )

    assert outcomes == ["minute wins"], (
        "at their fitted cells the minute rule spreads 0.20 and the beyond rule 0.15; against "
        "the beyond rule at 2 closes and 150 contracts, 0.30, the minute rule loses, so this "
        "row can't be read off the row beside it"
    )


def test_two_equal_spreads_at_the_live_gates_read_as_a_tie(monkeypatch):
    spreads = {_MINUTE_ARM: 30, _BEYOND_ARM: 30}

    outcomes = _replacement_outcomes(
        monkeypatch, {}, spreads, "minute at 2/150 vs beyond at 2/150"
    )

    assert outcomes == ["tie"], "both rules spread 0.30, and the row read `beyond wins`"


def test_the_cross_check_guard_hands_back_the_line_a_report_prints(monkeypatch):
    monkeypatch.setattr(acceptance, "cross_check", lambda result: None)

    line = acceptance._guard_cross_check("GC", _pooling_result())

    assert line == "cross-check: zero mismatches for every kind and rule", (
        "contract check 6 asks the report to say the cross-check found no mismatch; the guard "
        "exits before a report is written when it finds one, so reaching this line is the proof"
    )


def test_unmatched_episodes_are_counted_per_cme_day():
    keys = [
        EpisodeKey("GCZ6", "LONG", "PROMOTED", _NEXT_MINUTE),
        EpisodeKey("GCZ6", "LONG", "PROMOTED", _MINUTE),
        EpisodeKey("GCZ6", "SHORT", "INVALIDATED", _minute_at(1)),
    ]

    assert acceptance._per_day(keys) == [(_DAY, 2), (_NEXT_DAY, 1)], (
        "two keys fall on the CME day of 2026-09-10 and one on the next, listed in day order"
    )
    assert acceptance._per_day([]) == []


def test_a_relative_out_is_read_against_the_repository_root(monkeypatch, tmp_path):
    seen = {}

    async def capture(args, out):
        seen["out"] = out
        return 0

    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    monkeypatch.chdir(elsewhere)
    monkeypatch.setattr(acceptance, "ROOT_DIR", tmp_path / "repo")
    monkeypatch.setattr(acceptance, "_dispatch", capture)

    assert main(["--phase", "fit", "--out", "reports"]) == 0
    assert seen["out"] == tmp_path / "repo" / "reports", (
        "the holdout asks git about fit.json from the repository root, so a relative --out read "
        "against the working directory writes one file and checks another"
    )


def test_a_run_short_of_the_floor_under_one_count_rule_is_keyed_only_under_the_other():
    keys = acceptance._run_keys(_split_volume_result())

    assert {key for key in keys if key[0] == "prior_va"} == {
        ("prior_va", "minute", "above", _minute_at(0)),
    }, (
        "the run holds 320 contracts counted by the minute and 120 counted beyond the edge, "
        "so it reaches 150 under `minute` only"
    )


def test_bar_agreement_is_the_smaller_share_of_the_two_tiers():
    exact = {("session", "minute", "above", _minute_at(n)) for n in range(4)}
    bars = {("session", "minute", "above", _minute_at(n)) for n in range(2, 12)}

    assert acceptance._agreement(exact, bars) == (2, 0.5, 0.2, 0.2), (
        "2 of the 4 runs from trades are in the bar tier and 2 of the bar tier's 10 are in the "
        "trade tier; the smaller share is the agreement"
    )


def test_bar_agreement_is_unmeasured_when_a_tier_has_no_run():
    one = {("session", "minute", "above", _minute_at(0))}

    assert acceptance._agreement(set(), one) == (0, None, None, None)
    assert acceptance._agreement(one, set()) == (0, None, None, None)


def test_bar_coverage_counts_only_the_contract_a_day_is_replayed_on():
    rows = [
        _bar_row("GCQ6", _STAMP, 3400.2, 3400.0, 3400.1, 5),
        _bar_row("GCZ6", _STAMP, 3400.2, 3400.0, 3400.1, 60),
        _bar_row("GCZ6", _SECOND_STAMP, 3400.2, 3400.0, 3400.1, 60),
    ]

    assert acceptance._coverage(rows) == [("2026-09-10", "GCZ6", "2")], (
        "the day is replayed on GCZ6, which traded the most, so its 2 bar minutes are the "
        "day's coverage; counting GCQ6's minute as well gives 3 for 2 minutes of clock"
    )


def test_a_session_is_raced_on_the_bars_of_its_own_contract():
    bars = {
        "GCZ6": [
            Bar(_MINUTE, 3400.5, 3399.5, 3400.0),
            Bar(_minute_at(2), 3412.0, 3400.0, 3411.0),
        ],
        "GCQ6": [
            Bar(_MINUTE, 3440.5, 3439.5, 3440.0),
            Bar(_minute_at(1), 3381.0, 3380.0, 3380.5),
        ],
    }
    sessions = [Session("GCZ6", _DAY, ())]
    judged = [[Judged(_MINUTE, 3400.0, 3390.0, 3395.0, ())]]

    races = acceptance._session_races(bars, "GC", sessions, judged, 10.0)

    assert races == {_MINUTE: RaceVerdict.UP}, (
        "GCZ6 closes the minute at 3400 and reaches 3412 two minutes on, which is up by 10; "
        "pooled with GCQ6, the first bar after the minute is GCQ6's at 3380, and the race reads "
        "DOWN"
    )


def test_a_kind_is_rescored_at_the_live_gates_and_its_own_fitted_cells():
    fitted = {
        "GC": {
            "cells": {
                "session|minute|absolute": _cell_entry("minute", "absolute", 3, 0.5, 200),
                "session|beyond|share": _cell_entry("beyond", "share", 2, 0.25, None),
                "prior_va|minute|absolute": _cell_entry("minute", "absolute", 4, 1.0, 400),
                "prior_va|beyond|absolute": None,
            }
        }
    }

    assert acceptance._kind_cells(fitted, "GC", "session") == [
        Cell("minute", "absolute", 2, 0.0, 150),
        Cell("beyond", "absolute", 2, 0.0, 150),
        Cell("minute", "absolute", 3, 0.5, 200),
        Cell("beyond", "share", 2, 0.25, None),
    ], "the prior value area's fitted cell at 4 closes is not a cell the session kind is read at"
    assert acceptance._kind_cells({}, "GC", "session") == [
        Cell("minute", "absolute", 2, 0.0, 150),
        Cell("beyond", "absolute", 2, 0.0, 150),
    ], "with no fit there are only the live gates"


def test_every_signal_near_a_wait_is_listed():
    wait = _wait(3)
    signals = [
        acceptance._Signal(f"GC-{number:04d}", wait + timedelta(seconds=number), None)
        for number in range(201)
    ]

    rows = acceptance._signal_rows([(wait, "GCZ6")], signals)

    assert len(rows) == 201, (
        "201 signals fired within 30 minutes of the WAIT and each one is a row; 200 rows is "
        "the cut the report used to make without saying so"
    )


def _git_result(returncode: int, stdout: str = "") -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess(["git"], returncode, stdout=stdout, stderr="")


async def _no_replay(*args, **kwargs):
    raise AssertionError("the phase replayed where it had to refuse")


@pytest.mark.parametrize(
    ("logged", "diff_code", "expected"),
    [("abc123\n", 0, "abc123"), ("abc123\n", 1, None), ("", 0, None)],
)
def test_the_fit_is_settled_only_when_committed_and_unchanged(
    monkeypatch, tmp_path, logged, diff_code, expected
):
    def fake_git(*arguments):
        return _git_result(0, logged) if arguments[0] == "log" else _git_result(diff_code)

    monkeypatch.setattr(acceptance, "_git", fake_git)

    assert acceptance._fit_commit(tmp_path) == expected, (
        "a fit.json that git has never logged, or that differs from HEAD, is not a settled fit"
    )


def test_the_holdout_refuses_and_replays_nothing_without_a_settled_fit(monkeypatch, tmp_path):
    monkeypatch.setattr(acceptance, "_fit_commit", lambda out: None)
    monkeypatch.setattr(acceptance, "_replay", _no_replay)
    args = acceptance._parser().parse_args(["--phase", "holdout"])

    assert asyncio.run(acceptance._phase_holdout(args, tmp_path)) == 2
    assert not (tmp_path / "holdout.md").exists()


@pytest.mark.parametrize("parity", [None, "# Parity\n\nPARITY: FAIL\n"])
def test_the_fit_refuses_and_replays_nothing_unless_parity_passed(monkeypatch, tmp_path, parity):
    if parity is not None:
        (tmp_path / "parity.md").write_text(parity, encoding="utf-8")
    monkeypatch.setattr(acceptance, "_replay", _no_replay)
    args = acceptance._parser().parse_args(["--phase", "fit"])

    assert asyncio.run(acceptance._phase_fit(args, tmp_path)) == 2
    assert not (tmp_path / "fit.json").exists()


def test_the_holdout_scores_only_minutes_from_the_first_held_out_day(monkeypatch):
    monkeypatch.setattr(acceptance, "HOLDOUT_FIRST_DAY", _NEXT_DAY)

    held = acceptance._held_out(_two_day_result().judged)

    assert [len(session) for session in held["session"]] == [0, 4], (
        "the session before the first held-out day is replayed for its priors and scores "
        "nothing; it stays in the list so a run's session index still names its own day"
    )
    assert set(held) == set(acceptance.KINDS)


def test_the_holdout_verdict_is_read_at_the_absolute_cell(monkeypatch):
    absolute = Cell("beyond", "absolute", 3, 0.5, 200)
    cells = {
        "session|beyond|absolute": _cell_entry("beyond", "absolute", 3, 0.5, 200),
        "session|beyond|share": _cell_entry("beyond", "share", 3, 0.5, None),
    }

    def canned(members, cell, races, by_slot, overall):
        if cell == absolute:
            return [], [], Tally(40, 30), Tally(40, 10)
        return [], [], Tally(40, 10), Tally(40, 30)

    monkeypatch.setattr(acceptance, "_scored", canned)
    monkeypatch.setattr(acceptance, "base_rate", lambda accepted, hourly: (0.5, 0))
    members = {rule: [] for rule in acceptance.COUNT_RULES}
    fitted = {"GC": {"cells": cells}}

    _, verdict = acceptance._holdout_kind("session", "GC", members, {}, {}, fitted, 0.0, {}, {})

    assert verdict == "pass", (
        "the absolute cell continues 30 of 40 against 10 of 40 and a base rate of 0.5, which "
        "passes; every other cell is canned to fail, so `fail` means another cell was read"
    )


def test_the_race_series_holds_only_the_named_contract():
    bars = {
        "ESU6": [Bar(_MINUTE, 5001.0, 4999.0, 5000.0)],
        "ESZ6": [Bar(_MINUTE, 5051.0, 5049.0, 5050.0)],
        "NQU6": [Bar(_MINUTE, 18001.0, 17999.0, 18000.0)],
    }

    series, stamps = acceptance._race_series(bars, "ES", "U6")

    assert series == bars["ESU6"], "the fit of ES names U6, and ESZ6 trades 50 points away"
    assert stamps == [_MINUTE]


def test_replay_on_a_named_contract_drops_the_other_contract_tape(monkeypatch):
    tapes = {
        "sum(volume)": [
            _print_row("ESU6", _STAMP, 5000.0, 50),
            _print_row("ESZ6", _STAMP, 5050.0, 5),
        ],
        "array_agg": [_close_row("ESU6", _STAMP, 5000.0), _close_row("ESZ6", _STAMP, 5050.0)],
        "minute_bars": [],
    }

    def fake_query(sql: str) -> list[dict[str, str]]:
        return next(rows for marker, rows in tapes.items() if marker in sql)

    monkeypatch.setattr(acceptance, "query", fake_query)
    window = (
        datetime(2026, 9, 9, 21, 0, tzinfo=timezone.utc),
        datetime(2026, 9, 10, 21, 0, tzinfo=timezone.utc),
    )

    sessions, _ = asyncio.run(acceptance._replay("ES", window, "Z6"))

    assert [session.instrument for session in sessions] == ["ESZ6"], (
        "ESU6 traded ten times as much that day, so without the contract filter the day is "
        "replayed on ESU6"
    )


def test_a_target_stamped_with_the_stop_is_not_a_first_target():
    rows = [
        {"ts": _STAMP, "update_type": "TARGET_HIT", "target_index": "0"},
        {"ts": _STAMP, "update_type": "STOP_HIT", "target_index": ""},
    ]

    assert acceptance._target_one(rows) is False, (
        "a target is first only when it is stamped strictly before the stop"
    )

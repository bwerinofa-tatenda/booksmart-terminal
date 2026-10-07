"""The session and day fact sheets, built from synthetic minute bars.

The bars are `fakes.outlook_inputs`: every session opens at 4000.0, Sydney and New York fall a
tick a minute and Asia and London rise one, so each session's range and delta are known.
"""

import pytest
from fakes.outlook_inputs import epoch, horizon_inputs, large_print, release

from booksmart.outlook import facts as bf

# Thursday 2026-10-01, 150 seconds after London opens: Sydney and Asia are closed.
LONDON_OPEN = epoch(2026, 10, 1, 7, 2, 30)
# Sunday 2026-10-04, 150 seconds after the week reopens: no session of the new day is closed.
REOPEN = epoch(2026, 10, 4, 22, 2, 30)
# Thursday, inside the daily break.
BREAK = epoch(2026, 10, 1, 21, 1, 30)

PRINTS = [
    *(large_print(epoch(2026, 10, 1, hour, 0, 5)) for hour in (1, 2, 3)),
    large_print(epoch(2026, 10, 1, 7, 0, 30), "SELL", 40, 4000.5),
]
RELEASES = [
    release(epoch(2026, 9, 30, 23, 0), "Fed Chair Speaks"),
    release(epoch(2026, 10, 1, 12, 30), "Unemployment Claims"),
    release(epoch(2026, 10, 1, 12, 30), "Core PCE m/m"),
    release(epoch(2026, 10, 1, 14, 0), "ISM Manufacturing PMI"),
]
FRIDAY_PRINT = [large_print(epoch(2026, 10, 2, 15, 0, 0), "SELL")]


def _sheet(frame: str, ref: int = LONDON_OPEN, **inputs) -> bf.FactSheet:
    return bf.build("GC", horizon_inputs(ref, **inputs), frame)


def _fact(sheet: bf.FactSheet, family: str, start: str) -> bf.Fact:
    """The one fact of ``family`` whose text starts with ``start``."""
    found = [f for f in sheet.facts if f.id.startswith(family) and f.text.startswith(start)]
    listing = "\n".join(f"{f.id} {f.text}" for f in sheet.facts if f.id.startswith(family))
    assert len(found) == 1, (
        f"expected one {family} fact starting {start!r} on the {sheet.timeframe} sheet, "
        f"found {len(found)} among:\n{listing}"
    )
    return found[0]


def _starts(sheet: bf.FactSheet, family: str) -> list[str]:
    return [f.text for f in sheet.facts if f.id.startswith(family)]


def _has(fact: bf.Fact, *parts: str) -> None:
    for part in parts:
        assert part in fact.text, f"{fact.id} lacks {part!r}: {fact.text}"


@pytest.fixture(scope="module")
def session() -> bf.FactSheet:
    return _sheet("session", prints=PRINTS, events=RELEASES)


@pytest.fixture(scope="module")
def day() -> bf.FactSheet:
    return _sheet("day", prints=PRINTS, events=RELEASES)


# ---------- the session sheet ----------


def test_the_session_sheet_is_named_after_the_open_session():
    assert _sheet("session").timeframe == "London session"


def test_the_head_names_the_session_frame(session):
    head = session.render().splitlines()[0]
    assert head == "FACTS for GC (GCZ6) on the London session frame as of 2026-10-01 03:02 New York time"


def test_the_session_clock_is_given_on_the_new_york_clock(session):
    fact = _fact(session, "S", "The London session runs")
    _has(fact, "03:00-09:00 New York time", "opened 2 minutes before the request")


def test_the_session_is_sized_against_the_same_session_on_earlier_days(session):
    fact = _fact(session, "S", "The range of the London session")
    _has(fact, "averaged 36.0 points over the 7 London sessions", "is 9.0 points (1.00 T3)")


def test_the_last_closed_session_is_one_candle_with_its_lean(session):
    fact = _fact(session, "C", "Last closed session (Asia) candle 20:00-03:00")
    assert fact.lean == "UP", f"an Asia session that only rose leans {fact.lean}"
    _has(
        fact,
        "BUYERS_IN_CONTROL",
        "Open 4000.0, high 4042.0, low 4000.0, close 4042.0",
        "Delta +8400 of 42000 contracts",
        "Range 1.0x the average of the 7 Asia sessions before it",
    )


def test_the_session_before_it_is_given_too(session):
    fact = _fact(session, "C", "Previous closed session (Sydney) candle 18:00-20:00")
    assert fact.lean == "DOWN", f"a Sydney session that only fell leans {fact.lean}"


def test_the_session_sheet_keeps_the_day_the_4h_and_the_1h_candles(session):
    for start in ("Last closed day candle", "Last closed 4h candle", "Last closed 1h candle"):
        _fact(session, "C", start)


def test_the_day_and_session_relation_states_the_two_leans(session):
    fact = _fact(session, "C", "Day and session relation:")
    _has(
        fact,
        "CORRECTION_AGAINST_SELLERS",
        "the last closed day candle leans DOWN",
        "the last closed session candle leans UP",
    )


def test_the_forming_session_is_marked_not_closed(session):
    _has(_fact(session, "C", "Forming London session candle since 03:00"), "not closed")


def test_flow_is_given_session_by_session_then_for_the_day(session):
    assert [text.split(":")[0] for text in _starts(session, "F")] == [
        "Sydney session (18",
        "Asia session (20",
        "London session (so far, since 03",
        "Last 60 minutes",
        "Trading day cumulative delta since the 18",
    ]
    sydney = _fact(session, "F", "Sydney session")
    asia = _fact(session, "F", "Asia session")
    assert (sydney.lean, asia.lean) == ("DOWN", "UP"), "each session's delta has its own lean"
    _has(asia, "delta +8400 of 42000 contracts", "price +42.0 points from its open 4000.0")


def test_the_session_sheet_keeps_the_book_facts(session):
    assert _starts(session, "B"), "the session sheet has no book fact"


def test_large_prints_are_netted_per_session(session):
    closed = _fact(session, "P", "Large prints (single trades of 20 contracts or more) in the Asia")
    forming = _fact(session, "P", "Large prints (single trades of 20 contracts or more) in the Lon")
    assert closed.lean == "UP", f"three buyer prints and no seller print lean {closed.lean}"
    _has(closed, "3 buyer-initiated for 75 contracts", "net +75")
    _has(forming, "so far, since 03:00", "1 seller-initiated for 40 contracts", "net -40")


def test_each_side_of_the_large_prints_is_placed_against_the_last_price(session):
    closed = _fact(session, "P", "Large prints (single trades of 20 contracts or more) in the Asia")
    forming = _fact(session, "P", "Large prints (single trades of 20 contracts or more) in the Lon")
    _has(closed, "net +75. Large buys average 4010.0, out of profit at the last price.")
    _has(forming, "net -40. Large sells average 4000.5, in profit at the last price.")
    assert "Large sells" not in closed.text, f"a side with no print has no average: {closed.text}"
    assert "Large buys" not in forming.text, f"a side with no print has no average: {forming.text}"


def test_both_sides_of_the_large_prints_are_placed_when_both_traded(day):
    whole = _fact(day, "P", "Large prints (single trades of 20 contracts or more) in this trad")
    _has(
        whole,
        "Large buys average 4010.0, out of profit at the last price.",
        "Large sells average 4000.5, in profit at the last price.",
    )


def test_a_net_share_under_a_third_gives_the_prints_no_lean(day):
    whole = _fact(day, "P", "Large prints (single trades of 20 contracts or more) in this trad")
    assert whole.lean == "NONE", f"a net of +35 in 115 contracts is a 0.30 share, it leans {whole.lean}"


def test_the_levels_are_the_closed_session_the_day_and_the_prior_day(session):
    last = _fact(session, "L", "Last closed session (Asia)")
    _has(last, "high 4042.0", "low 4000.0", "close 4042.0", "Price is inside its range")
    today = _fact(session, "L", "Trading day so far")
    _has(
        today,
        "high 4042.0 (+41.9 points, +4.66 T3) made at 02:59 in the Asia session",
        "low 3988.0 (-12.1 points, -1.34 T3) made at 19:59 in the Sydney session",
        "open 4000.0",
    )
    _fact(session, "L", "Prior trading day")


def test_the_session_sheet_lists_only_the_releases_inside_the_session(session):
    (text,) = _starts(session, "E")
    assert text == (
        "High-impact USD releases at 08:30 New York time, 327 minutes after this request: "
        "Unemployment Claims; Core PCE m/m."
    )
    assert session.ids()[_fact(session, "E", "High-impact").id] == "NONE", "a release has no lean"


def test_the_session_sheet_carries_the_two_answer_checks(session):
    release_id = _fact(session, "E", "High-impact").id
    assert session.checks == {"change_family": "L", "ahead": (release_id,)}


def test_no_session_or_day_sheet_names_a_candle_frame_it_doesnt_show(session, day):
    for sheet in (session, day):
        text = sheet.render()
        for stranger in ("30m", "15m"):
            assert stranger not in text, f"the {sheet.timeframe} sheet names the {stranger} frame"


# ---------- the day sheet ----------


def test_the_day_sheet_is_named_day_and_says_which_session_is_open(day):
    assert day.timeframe == "day"
    fact = _fact(day, "S", "The trading day opened at 18:00 New York time")
    _has(fact, "542 minutes before the request", "the London session is open")


def test_the_day_is_sized_against_earlier_days_with_the_share_used(day):
    fact = _fact(day, "S", "The range of the trading day")
    _has(
        fact,
        "averaged 90.0 points over the 7 trading days",
        "is 22.5 points (2.50 T3)",
        "The range so far is 54.0 points, 60.0% of that average",
    )


def test_the_day_is_read_through_its_completed_sessions_in_order(day):
    assert [text.split(" candle")[0] for text in _starts(day, "C")] == [
        "Completed Sydney session",
        "Completed Asia session",
        "Forming London session",
        "Forming day",
        "Last closed day",
        "Last closed 4h",
    ]
    leans = [_fact(day, "C", f"Completed {name} session").lean for name in ("Sydney", "Asia")]
    assert leans == ["DOWN", "UP"], "each completed session carries its own lean"


def test_the_day_sheet_has_no_book_fact(day):
    assert _starts(day, "B") == [], "the day frame reads no book"


def test_the_days_flow_leads_and_its_sessions_follow(day):
    assert [text.split(":")[0] for text in _starts(day, "F")] == [
        "Trading day cumulative delta since the 18",
        "Sydney session (18",
        "Asia session (20",
        "London session (so far, since 03",
    ]


def test_the_days_prints_are_netted_per_session_and_over_the_day(day):
    whole = _fact(day, "P", "Large prints (single trades of 20 contracts or more) in this trad")
    _has(whole, "3 buyer-initiated for 75 contracts", "1 seller-initiated for 40", "net +35")
    _fact(day, "P", "Large prints (single trades of 20 contracts or more) in the Sydney")
    _fact(day, "P", "Large prints (single trades of 20 contracts or more) in the Asia")


def test_the_day_level_names_the_session_that_made_each_extreme(day):
    _has(
        _fact(day, "L", "Trading day so far"),
        "made at 02:59 in the Asia session",
        "made at 19:59 in the Sydney session",
    )


def test_the_day_sheet_lists_every_release_of_the_day_and_which_are_ahead(day):
    texts = _starts(day, "E")
    assert [text.split(":")[0] for text in texts] == [
        "High-impact USD release at 19",
        "High-impact USD releases at 08",
        "High-impact USD release at 10",
    ]
    assert "482 minutes before this request: Fed Chair Speaks." in texts[0]
    assert "417 minutes after this request: ISM Manufacturing PMI." in texts[2]
    ahead = tuple(f.id for f in day.facts if f.id.startswith("E") and " after " in f.text)
    assert day.checks == {"change_family": "L", "ahead": ahead}
    assert len(ahead) == 2, f"two release times are still ahead, the sheet marks {ahead}"


# ---------- the calendar ----------


@pytest.mark.parametrize(
    ("frame", "where"), (("session", "the London session"), ("day", "this trading day"))
)
def test_an_empty_calendar_is_stated_as_no_release(frame, where):
    sheet = _sheet(frame, events=[])
    (text,) = _starts(sheet, "E")
    assert text == f"The stored calendar lists no high-impact USD release inside {where}."
    assert sheet.checks["ahead"] == ()


@pytest.mark.parametrize("frame", ("session", "day"))
def test_a_calendar_that_was_not_read_is_never_stated_as_no_release(frame):
    sheet = _sheet(frame)
    (text,) = _starts(sheet, "E")
    assert text == (
        "The economic calendar was not read for this request, so scheduled releases are unknown."
    )
    assert sheet.checks["ahead"] == ()


def test_a_release_that_has_passed_is_not_ahead():
    passed = [release(LONDON_OPEN - 60, "Unemployment Claims")]
    sheet = _sheet("session", events=passed)
    _has(_fact(sheet, "E", "High-impact"), "1 minutes before this request")
    assert sheet.checks["ahead"] == ()


# ---------- the week's reopen and the daily break ----------


def test_the_reopen_reads_fridays_new_york_session_as_the_last_closed_one():
    sheet = _sheet("session", REOPEN, prints=FRIDAY_PRINT)
    assert sheet.timeframe == "Sydney session"
    last = _fact(sheet, "C", "Last closed session (New York) candle 09:00-17:00")
    _has(last, "(prior trading day)", "Range 1.0x the average of the 5 New York sessions")
    _has(_fact(sheet, "F", "New York session"), "09:00-17:00, prior trading day")
    prints = _fact(sheet, "P", "Large prints (single trades of 20 contracts or more) in the New")
    _has(prints, "1 seller-initiated for 25 contracts", "net -25")


def test_the_reopen_gives_no_trailing_hour_that_would_span_the_weekend():
    sheet = _sheet("session", REOPEN)
    assert not [t for t in _starts(sheet, "F") if t.startswith("Last 60 minutes")]


def test_a_session_older_than_the_prints_read_gets_no_net_fact(monkeypatch):
    monkeypatch.setitem(bf.PRINTS_WINDOWS, "session", (1440,))
    sheet = _sheet("session", REOPEN, prints=FRIDAY_PRINT)
    _fact(sheet, "C", "Last closed session (New York)")
    stale = [t for t in _starts(sheet, "P") if "in the New York session" in t]
    assert stale == [], "Friday's session starts before a 24-hour prints read, so it has no net"


def test_the_day_sheet_at_the_reopen_falls_back_to_the_last_closed_session():
    sheet = _sheet("day", REOPEN)
    assert [text.split(" candle")[0] for text in _starts(sheet, "C")][:3] == [
        "Last closed session (New York)",
        "Forming Sydney session",
        "Forming day",
    ]
    _has(_fact(sheet, "S", "The trading day opened"), "the Sydney session is open")


def test_inside_the_daily_break_no_session_is_open():
    sheet = _sheet("session", BREAK, events=[])
    assert sheet.timeframe == "session"
    _fact(sheet, "S", "No session is open: the trading day has ended.")
    assert [text.split(":")[0] for text in _starts(sheet, "F")][:4] == [
        "Sydney session (18",
        "Asia session (20",
        "London session (03",
        "New York session (09",
    ]
    assert not [t for t in _starts(sheet, "C") if t.startswith("Forming")]
    assert sheet.checks == {"change_family": "L", "ahead": ()}


def test_fewer_than_three_earlier_sessions_give_no_average(monkeypatch):
    monkeypatch.setattr(bf, "AVERAGE_MIN_SAMPLES", 8)
    sheet = _sheet("session")
    fact = _fact(sheet, "S", "There is no average range for the London session")
    _has(fact, "fewer than 8 earlier London sessions are loaded")
    last = _fact(sheet, "C", "Last closed session (Asia)")
    assert "x the average" not in last.text, f"a session with no average is still sized: {last.text}"

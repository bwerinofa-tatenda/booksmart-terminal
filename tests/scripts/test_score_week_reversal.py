"""The reversal driver's own tests: the slicing, the funnel, and the page.

``tests/research/test_signal_reversal.py`` pins the arithmetic. Everything that
decides which bars a hypothetical trade sees lives here, along with the two
population predicates and the tables, because those are what a reader meets.

Loaded by path, following ``tests/scripts/`` next door. Nothing here touches
Postgres: ``query`` is the only door to the container and every arm that needs
rows monkeypatches it.
"""

from __future__ import annotations

import importlib.util
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from booksmart.research.episode_outcomes import Bar
from booksmart.research.signal_reversal import NOT_ENTERED, STOPPED, UNDECIDED

_SCRIPT = Path(__file__).resolve().parents[2] / "scripts" / "score_week_reversal.py"
_spec = importlib.util.spec_from_file_location("score_week_reversal", _SCRIPT)
assert _spec and _spec.loader
S = importlib.util.module_from_spec(_spec)
sys.modules[_spec.name] = S
_spec.loader.exec_module(S)

T0 = datetime(2026, 9, 3, 14, 0, tzinfo=timezone.utc)
HORIZON = 5


def _bars(specs: list[tuple[int, float, float, float]]) -> list[Bar]:
    return [
        Bar(at=T0 + timedelta(minutes=m), high=h, low=lo, close=c)
        for m, h, lo, c in specs
    ]


def _stamps(series: list[Bar]) -> list[datetime]:
    return [b.at for b in series]


def _at(minute: int) -> datetime:
    return T0 + timedelta(minutes=minute)


def _row(**kw):
    base = {
        "id": 1,
        "instrument": "GCZ6:COMEX",
        "side": "LONG",
        "signal_code": "GC-001",
        "tier": "HIGH",
        "generated_at": T0,
        "entry": 100.0,
        "stop": 90.0,
        "targets": (110.0, 120.0, 130.0),
    }
    return S.ReversalRow(**{**base, **kw})


def _measure(row, series):
    return S.measure(row, series, _stamps(series), HORIZON)


LOST_AT_ONCE = _bars(
    [
        (0, 100.5, 99.5, 100.0),
        (1, 101.0, 95.0, 96.0),
        (2, 96.0, 89.0, 90.0),
        (3, 88.0, 80.0, 81.0),
        (4, 82.0, 69.0, 70.0),
        (5, 71.0, 65.0, 66.0),
        (6, 70.0, 64.0, 65.0),
        (7, 69.0, 63.0, 64.0),
    ]
)
"""Stopped at minute 2 with no target reached, and the move keeps going down."""

CAME_BACK = _bars(
    [
        (0, 100.5, 99.5, 100.0),
        (1, 101.0, 95.0, 96.0),
        (2, 96.0, 89.0, 90.0),
        (3, 99.0, 92.0, 98.0),
        (4, 101.0, 97.0, 100.0),
        (5, 105.0, 99.0, 104.0),
        (6, 112.0, 103.0, 111.0),
        (7, 113.0, 108.0, 112.0),
        (8, 114.0, 109.0, 113.0),
        (9, 115.0, 110.0, 114.0),
    ]
)
"""Stopped at minute 2, back through the entry at minute 4, then away."""

TARGET_THEN_STOP = _bars(
    [
        (0, 100.5, 99.5, 100.0),
        (1, 112.0, 99.0, 111.0),
        (2, 111.0, 89.0, 90.0),
        (3, 95.0, 88.0, 90.0),
        (4, 94.0, 87.0, 89.0),
        (5, 93.0, 86.0, 88.0),
        (6, 92.0, 85.0, 87.0),
        (7, 91.0, 84.0, 86.0),
    ]
)
"""Reached T1 at minute 1, then the stop at minute 2, then drifted."""

FLAT = _bars([(m, 105.0, 99.0, 104.0) for m in range(8)])
"""Neither level touched, so the row is in neither population."""


class TestTheStopFunnel:
    """Which rows reach which population, and which reach neither."""

    def test_a_row_stopped_before_any_target_is_in_both_populations(self):
        item = _measure(_row(), LOST_AT_ONCE)
        assert item.stop_at == _at(2)
        assert item.stop_first is True

    def test_a_row_that_reached_a_target_first_is_only_in_the_wider_one(self):
        item = _measure(_row(), TARGET_THEN_STOP)
        assert item.stop_at == _at(2)
        assert item.stop_first is False

    def test_a_row_the_stop_never_touched_is_in_neither(self):
        item = _measure(_row(), FLAT)
        assert item.stop_at is None
        assert item.stop_first is False

    def test_the_two_populations_are_read_off_the_measured_rows(self):
        items = [
            _measure(_row(id=1), LOST_AT_ONCE),
            _measure(_row(id=2), TARGET_THEN_STOP),
            _measure(_row(id=3), FLAT),
        ]
        assert [i.row.id for i in S.stopped(items)] == [1, 2]
        assert [i.row.id for i in S.stopped_first(items)] == [1]


class TestTheOppositeTrade:
    """The reversed trade, entered at the stop price on the stop bar."""

    def test_it_scores_the_furthest_rung_the_reversed_move_reached(self):
        opposite = _measure(_row(), LOST_AT_ONCE).hypotheticals[S.OPPOSITE_MIRRORED]
        assert opposite.outcome == "T2"
        assert opposite.r == pytest.approx(2.0)

    def test_it_is_entered_on_the_stop_bar_and_scored_from_the_next_one(self):
        item = _measure(_row(), LOST_AT_ONCE)
        assert item.hypotheticals[S.OPPOSITE_MIRRORED].entered_at == _at(2)

    def test_the_stop_bar_itself_cannot_score_the_trade_that_replaces_it(self):
        series = _bars(
            [
                (0, 100.5, 99.5, 100.0),
                (1, 101.0, 95.0, 96.0),
                (2, 96.0, 79.0, 80.0),
                (3, 84.0, 82.0, 83.0),
                (4, 85.0, 83.0, 84.0),
                (5, 86.0, 84.0, 85.0),
                (6, 87.0, 85.0, 86.0),
                (7, 88.0, 86.0, 87.0),
            ]
        )
        opposite = _measure(_row(), series).hypotheticals[S.OPPOSITE_MIRRORED]
        assert opposite.outcome == UNDECIDED, "the stop bar scored its own reversal"
        assert opposite.r is None

    def test_the_reversed_trade_can_lose_at_the_original_entry(self):
        opposite = _measure(_row(), CAME_BACK).hypotheticals[S.OPPOSITE_MIRRORED]
        assert opposite.outcome == STOPPED
        assert opposite.r == pytest.approx(-1.0)

    def test_the_two_stop_rules_score_the_same_on_a_well_formed_row(self):
        for series in (LOST_AT_ONCE, CAME_BACK, TARGET_THEN_STOP):
            item = _measure(_row(), series)
            mirrored = item.hypotheticals[S.OPPOSITE_MIRRORED]
            at_entry = item.hypotheticals[S.OPPOSITE_AT_ENTRY]
            assert (mirrored.outcome, mirrored.r) == (at_entry.outcome, at_entry.r)


class TestTheReEntry:
    """The original plan taken again, once price comes back to the entry."""

    def test_it_fills_when_price_next_trades_through_the_entry(self):
        entry = _measure(_row(), CAME_BACK).hypotheticals[S.RE_ENTRY]
        assert entry.entered_at == _at(4)
        assert entry.outcome == "T1"
        assert entry.r == pytest.approx(1.0)

    def test_price_that_never_comes_back_is_not_entered_rather_than_a_loss(self):
        entry = _measure(_row(), LOST_AT_ONCE).hypotheticals[S.RE_ENTRY]
        assert entry.outcome == NOT_ENTERED
        assert entry.entered_at is None
        assert entry.r is None

    def test_the_arming_window_starts_after_the_stop_bar(self):
        series = _bars(
            [
                (0, 100.5, 99.5, 100.0),
                (1, 101.0, 95.0, 96.0),
                (2, 101.0, 89.0, 90.0),
                (3, 95.0, 88.0, 90.0),
                (4, 94.0, 87.0, 89.0),
                (5, 93.0, 86.0, 88.0),
                (6, 92.0, 85.0, 87.0),
                (7, 91.0, 84.0, 86.0),
            ]
        )
        entry = _measure(_row(), series).hypotheticals[S.RE_ENTRY]
        assert entry.outcome == NOT_ENTERED, "the stop bar armed its own fill"


ES_DAY = datetime(2026, 9, 9, tzinfo=timezone.utc)
ES_HALT_TAPE = [
    Bar(at=ES_DAY + timedelta(hours=20, minutes=m), high=h, low=lo, close=c)
    for m, h, lo, c in [
        (10, 5000.5, 4999.5, 5000.0),
        (11, 5001.0, 4995.0, 4996.0),
        (12, 4996.0, 4989.0, 4990.0),
        (13, 4992.0, 4986.0, 4988.0),
        (14, 4993.0, 4987.0, 4989.0),
        (30, 4998.0, 4990.0, 4997.0),
        (31, 5002.0, 4997.0, 5001.0),
        *[(m, 5003.0, 4999.0, 5001.0) for m in range(32, 60)],
    ]
]
"""ES on 2026-09-09: stopped at 20:12Z, halted 20:15 to 20:30Z, back through
the entry at 20:31Z, and no bar from the 21:00Z break."""


class TestCompletenessReadsTheProductsHours:
    """Windows across a scheduled closure count only the open minutes (D567)."""

    def _measure(self):
        row = _row(
            instrument="ESZ6:CME",
            generated_at=ES_DAY + timedelta(hours=20, minutes=10),
            entry=5000.0,
            stop=4990.0,
            targets=(5010.0, 5020.0, 5030.0),
        )
        return S.measure(row, ES_HALT_TAPE, _stamps(ES_HALT_TAPE), 30)

    def test_the_opposite_trades_window_across_the_halt_is_complete(self):
        item = self._measure()
        assert item.stop_at == ES_DAY + timedelta(hours=20, minutes=12)
        opposite = {k: v.complete for k, v in item.hypotheticals.items() if k != S.RE_ENTRY}
        assert opposite == dict.fromkeys(S.OPPOSITE_RULES, True), opposite

    def test_the_re_entry_window_across_the_break_is_complete(self):
        entry = self._measure().hypotheticals[S.RE_ENTRY]
        assert entry.entered_at == ES_DAY + timedelta(hours=20, minutes=31)
        assert entry.complete is True, "every open minute of (20:31Z, 21:01Z] holds a bar"


class TestLoadRows:
    """The CSV the query hands back, turned into rows worth measuring."""

    def _raw(self, **kw) -> dict[str, str]:
        base = {
            "id": "414",
            "instrument": "GCZ6:COMEX",
            "signal_type": "SHORT",
            "signal_code": "GC-414",
            "confidence": "HIGH",
            "generated_at": "2026-09-02T13:05:00+00:00",
            "entry_price": "4339.8",
            "stop_loss": "4350.2",
            "targets": '[{"price": 4329.4}, {"price": 4319.0}, {"price": 4308.6}]',
        }
        return {**base, **kw}

    def test_a_constructed_row_carries_its_geometry(self, monkeypatch):
        monkeypatch.setattr(S, "query", lambda sql: [self._raw()])
        (row,) = S.load_rows("2026-09-01T21:15:03Z")
        assert (row.id, row.side, row.product) == (414, "SHORT", "GC")
        assert (row.entry, row.stop) == (4339.8, 4350.2)
        assert row.targets == (4329.4, 4319.0, 4308.6)

    def test_a_row_with_no_geometry_is_dropped_rather_than_scored(self, monkeypatch):
        raws = [self._raw(), self._raw(id="415", entry_price="")]
        monkeypatch.setattr(S, "query", lambda sql: raws)
        assert [r.id for r in S.load_rows("2026-09-01T21:15:03Z")] == [414]

    def test_a_row_whose_stop_sits_on_its_entry_is_dropped(self, monkeypatch):
        raws = [self._raw(), self._raw(id="416", stop_loss="4339.8")]
        monkeypatch.setattr(S, "query", lambda sql: raws)
        assert [r.id for r in S.load_rows("2026-09-01T21:15:03Z")] == [414]


def _section(page: str, heading: str) -> str:
    blocks = re.split(r"(?m)^#{1,4} ", page)
    found = [b for b in blocks if b.startswith(heading)]
    assert len(found) == 1, [b.splitlines()[0] for b in blocks]
    return found[0]


def _cells(section: str, *labels: str) -> dict[str, str]:
    lines = [ln for ln in section.splitlines() if ln.startswith("| ")]
    headers = [c.strip() for c in lines[0].strip("| ").split("|")]
    for line in lines[2:]:
        cells = [c.strip() for c in line.strip("| ").split("|")]
        if tuple(cells[: len(labels)]) == labels:
            return dict(zip(headers, cells, strict=True))
    raise AssertionError(f"{labels} not among {lines}")


class TestThePage:
    """The tables, which are the only part of this anybody reads."""

    def _page(self) -> str:
        items = [
            _measure(_row(id=1, signal_code="GC-001"), LOST_AT_ONCE),
            _measure(_row(id=2, signal_code="GC-002"), CAME_BACK),
            _measure(_row(id=3, signal_code="GC-003"), TARGET_THEN_STOP),
            _measure(_row(id=4, signal_code="GC-004"), FLAT),
        ]
        return S.render(items, "2026-09-01T21:15:03Z", HORIZON, run_date="2026-09-05")

    def test_the_two_populations_are_reported_apart(self):
        page = self._page()
        wide = _cells(_section(page, "Population B, per variant"), S.RE_ENTRY)
        narrow = _cells(_section(page, "Population A, per variant"), S.RE_ENTRY)
        assert wide["n"] == "3"
        assert narrow["n"] == "2", "the row stopped after its target reached A"

    def test_a_trade_never_entered_is_counted_and_is_not_a_stop(self):
        cells = _cells(_section(self._page(), "Population B, per variant"), S.RE_ENTRY)
        assert cells["not entered"] == "2"
        assert cells["stop"] == "0"
        assert cells["T1"] == "1"

    def test_the_opposite_trade_reports_both_stop_rules(self):
        section = _section(self._page(), "Population B, per variant")
        mirrored = _cells(section, S.OPPOSITE_MIRRORED)
        at_entry = _cells(section, S.OPPOSITE_AT_ENTRY)
        assert (mirrored["T2"], mirrored["stop"], mirrored["undecided"]) == ("1", "1", "1")
        assert at_entry == mirrored | {"variant": S.OPPOSITE_AT_ENTRY}

    def test_the_r_column_sums_only_the_rows_that_scored_one(self):
        cells = _cells(_section(self._page(), "Population B, per variant"), S.RE_ENTRY)
        assert cells["scored"] == "1"
        assert cells["sum R"] == "1.00"

    def test_every_stopped_row_is_named_with_both_outcomes(self):
        section = _section(self._page(), "3. Per signal")
        assert _cells(section, "GC-001")["re-entry"] == NOT_ENTERED
        assert _cells(section, "GC-002")["opposite"] == STOPPED
        with pytest.raises(AssertionError):
            _cells(section, "GC-004")

    def test_the_split_by_product_and_by_side_names_the_original_side(self):
        page = self._page()
        product = _cells(_section(page, "Population B, per product"), "GC", S.RE_ENTRY)
        side = _cells(_section(page, "Population B, per side"), "LONG", S.RE_ENTRY)
        assert product["n"] == "3"
        assert side["n"] == "3"

    def test_the_title_carries_the_run_date(self):
        page = S.render([], "2026-09-07T06:28:59Z", HORIZON, run_date="2026-09-19")
        assert page.splitlines()[0].endswith(", 2026-09-19"), page.splitlines()[0]


def test_the_page_is_written_without_a_byte_order_mark(tmp_path, monkeypatch):
    """PowerShell's `>` adds one and the pre-commit encoding gate refuses it."""
    out = tmp_path / "reversal.md"
    monkeypatch.setattr(S, "load_rows", lambda since: [_row()])
    monkeypatch.setattr(S, "load_bars", lambda rows, horizon: {"GCZ6": LOST_AT_ONCE})
    monkeypatch.setattr(
        sys,
        "argv",
        ["score_week_reversal.py", "--out", str(out), "--horizon-minutes", "5"],
    )
    S.main()

    assert out.read_bytes()[:3] != b"\xef\xbb\xbf"
    assert "GC-001" in out.read_text(encoding="utf-8")


class _ClockAt2330Z(datetime):
    @classmethod
    def now(cls, tz=None):
        instant = datetime(2026, 9, 19, 23, 30, tzinfo=timezone.utc)
        if tz is None:  # a local clock two hours ahead of UTC already reads the 20th
            return instant.astimezone(timezone(timedelta(hours=2))).replace(tzinfo=None)
        return instant.astimezone(tz)


def test_main_titles_the_page_with_the_utc_run_date(tmp_path, monkeypatch):
    out = tmp_path / "reversal.md"
    monkeypatch.setattr(S, "datetime", _ClockAt2330Z)
    monkeypatch.setattr(S, "load_rows", lambda since: [_row()])
    monkeypatch.setattr(S, "load_bars", lambda rows, horizon: {"GCZ6": LOST_AT_ONCE})
    monkeypatch.setattr(
        sys,
        "argv",
        ["score_week_reversal.py", "--out", str(out), "--horizon-minutes", "5"],
    )
    S.main()

    first = out.read_text(encoding="utf-8").splitlines()[0]
    assert first.endswith(", 2026-09-19"), (
        f"main ran at 2026-09-19 23:30Z, so the title should carry that UTC date, "
        f"but its first line is {first!r}"
    )

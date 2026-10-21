"""The bias replay's guards and mark list (tasks/bias-replay-brief-2026-10-19.md).

The module is loaded with ``importlib`` so the red commit passes ruff's import sort.
"""

from __future__ import annotations

import importlib
import json
from datetime import date, datetime, timezone

import pytest

replay = importlib.import_module("scripts.bias_replay")

UTC = timezone.utc
NEWEST = date(2026, 10, 19)
OLDEST = date(2026, 7, 20)
START = datetime(2026, 10, 19, 20, 45, tzinfo=UTC)  # Monday 16:45 New York


@pytest.mark.parametrize(
    ("when", "expected"),
    [
        (datetime(2026, 10, 19, 0, 59, tzinfo=UTC), False),
        (datetime(2026, 10, 19, 1, 0, tzinfo=UTC), True),
        (datetime(2026, 10, 19, 3, 59, tzinfo=UTC), True),
        (datetime(2026, 10, 19, 4, 0, tzinfo=UTC), False),
        (datetime(2026, 10, 19, 5, 59, tzinfo=UTC), False),
        (datetime(2026, 10, 19, 6, 0, tzinfo=UTC), True),
        (datetime(2026, 10, 23, 9, 59, tzinfo=UTC), True),
        (datetime(2026, 10, 19, 10, 0, tzinfo=UTC), False),
        (datetime(2026, 10, 24, 2, 0, tzinfo=UTC), False),
        (datetime(2026, 10, 25, 7, 0, tzinfo=UTC), False),
    ],
)
def test_is_peak_follows_the_go_peak_hours(when, expected):
    assert replay.is_peak(when) is expected, f"is_peak({when.isoformat()}) should be {expected}"


def test_cost_counts_cached_tokens_at_the_cached_rate():
    usage = {
        "model": "deepseek-v4.1-flash",
        "prompt_tokens": 3000,
        "cached_tokens": 2000,
        "completion_tokens": 1000,
    }
    expected = (1000 * 0.15 + 2000 * 0.003 + 1000 * 0.60) / 1_000_000
    assert replay.cost_usd(usage) == pytest.approx(expected)


def test_cost_of_an_unlisted_model_uses_the_qwen_rates():
    usage = {
        "model": "some-new-model",
        "prompt_tokens": 1000,
        "cached_tokens": 0,
        "completion_tokens": 1000,
    }
    expected = (1000 * 0.40 + 1000 * 1.60) / 1_000_000
    assert replay.cost_usd(usage) == pytest.approx(expected)


def test_strip_dates_keeps_the_time_of_the_head_line():
    head = "FACTS for GC (GCZ6) on the 30m frame as of 2026-10-19 16:29 New York time"
    assert replay.strip_dates(head) == (
        "FACTS for GC (GCZ6) on the 30m frame as of 16:29 New York time"
    )


def test_strip_dates_removes_every_iso_date_and_weekday_or_month_name():
    text = "Held since 2026-10-16 18:00. CPI (Sep) is due Tuesday; nothing else."
    stripped = replay.strip_dates(text)
    assert "2026" not in stripped, f"a calendar date survived: {stripped!r}"
    assert "Sep" not in stripped and "Tuesday" not in stripped, f"a name survived: {stripped!r}"
    assert "18:00" in stripped and "nothing else" in stripped, f"the rest changed: {stripped!r}"


def test_marks_start_with_the_newest_session_and_never_pass_the_start_time():
    marks = replay.build_marks(START, NEWEST, OLDEST)
    assert marks[0] == ("GC", datetime(2026, 10, 18, 22, 30, tzinfo=UTC))
    assert max(mark for _, mark in marks) <= START, "a mark after the start time was listed"
    sessions = [replay.session_date(mark) for _, mark in marks]
    assert sessions == sorted(sessions, reverse=True), "sessions are not newest first"
    assert [d for i, d in enumerate(sessions) if i == 0 or sessions[i - 1] != d][:2] == [
        date(2026, 10, 19),
        date(2026, 10, 16),
    ]


def test_marks_within_a_session_run_oldest_first_with_products_interleaved():
    marks = replay.build_marks(START, NEWEST, OLDEST)
    first_mark = marks[0][1]
    assert [inst for inst, mark in marks[:3] if mark == first_mark] == ["GC", "ES", "NQ"]
    day = [(inst, mark) for inst, mark in marks if replay.session_date(mark) == NEWEST]
    assert [mark for _, mark in day] == sorted(mark for _, mark in day)


def test_marks_apply_the_skip_list_per_product():
    marks = replay.build_marks(START, NEWEST, OLDEST)
    seen = {(inst, replay.session_date(mark)) for inst, mark in marks}
    for inst in ("GC", "ES", "NQ"):
        for skipped in (date(2026, 9, 7), date(2026, 9, 8)):
            assert (inst, skipped) not in seen, f"{inst} still has marks on {skipped}"
    for inst in ("ES", "NQ"):
        for skipped in (date(2026, 9, 17), date(2026, 9, 18)):
            assert (inst, skipped) not in seen, f"{inst} still has marks on {skipped}"
    assert ("GC", date(2026, 9, 17)) in seen, "GC lost a session it should keep"
    assert ("ES", date(2026, 9, 16)) in seen, "ES lost a session it should keep"


def test_marks_hold_only_marks_the_market_traded():
    marks = replay.build_marks(START, NEWEST, OLDEST)
    saturday = [m for _, m in marks if m.astimezone(replay.NY).weekday() == 5]
    assert saturday == [], f"marks fell on a New York Saturday: {saturday[:2]}"


def test_resume_reads_done_keys_and_spend_whatever_the_status(tmp_path):
    path = tmp_path / "out.jsonl"
    rows = [
        {"instrument": "GC", "close_at": "2026-10-19T20:30:00+00:00", "status": "answered",
         "cost_usd": 0.01},
        {"instrument": "ES", "close_at": "2026-10-19T20:30:00+00:00", "status": "failed",
         "cost_usd": 0.0},
        {"instrument": "NQ", "close_at": "2026-10-19T20:00:00+00:00", "status": "unavailable",
         "cost_usd": 0.0},
    ]
    path.write_text("\n".join(json.dumps(r) for r in rows) + '\n{"instrument": "GC", "cl')
    done, spent = replay.read_output(path)
    assert done == {
        ("GC", "2026-10-19T20:30:00+00:00"),
        ("ES", "2026-10-19T20:30:00+00:00"),
        ("NQ", "2026-10-19T20:00:00+00:00"),
    }
    assert spent == pytest.approx(0.01)


def test_resume_of_a_missing_file_is_empty(tmp_path):
    assert replay.read_output(tmp_path / "none.jsonl") == (set(), 0.0)


def test_budget_check_refuses_a_start_that_could_pass_the_cap():
    assert replay.may_start(16.90, 17.0, 4) is True
    assert replay.may_start(16.93, 17.0, 4) is False
    assert replay.may_start(0.0, 0.08, 4) is True
    assert replay.may_start(0.0, 0.07, 4) is False


FORWARD_START = datetime(2026, 10, 21, 0, 0, tzinfo=UTC)


def test_marks_take_a_product_list_and_keep_its_order():
    marks = replay.build_marks(
        FORWARD_START, date(2026, 10, 20), date(2026, 10, 20), products=("GC", "NQ")
    )
    by_product = {p: sum(1 for inst, _ in marks if inst == p) for p in ("GC", "ES", "NQ")}
    assert by_product == {"GC": 46, "ES": 0, "NQ": 45}, f"marks per product {by_product}"
    first = marks[0][1]
    assert [inst for inst, mark in marks[:2] if mark == first] == ["GC", "NQ"]


def test_parse_args_defaults_are_todays_constants():
    args = replay.parse_args([])
    assert args.newest == NEWEST
    assert args.oldest == OLDEST
    assert tuple(args.products) == ("GC", "ES", "NQ")
    assert args.output == replay.DEFAULT_OUTPUT
    assert args.budget_usd == 17.0


def test_parse_args_reads_the_forward_launch():
    args = replay.parse_args(
        ["--oldest", "2026-10-20", "--newest", "2026-10-30", "--products", "GC", "NQ",
         "--output", "fwd.jsonl", "--budget-usd", "5"]
    )
    assert args.oldest == date(2026, 10, 20)
    assert args.newest == date(2026, 10, 30)
    assert list(args.products) == ["GC", "NQ"]
    assert args.output == "fwd.jsonl"
    assert args.budget_usd == 5.0


def test_main_passes_the_dates_and_products_to_the_replay(monkeypatch):
    seen = []

    async def fake_replay(args, marks):
        seen.append(marks)

    monkeypatch.setattr(replay.models, "_chat", replay.models._chat)
    monkeypatch.setattr(replay, "_replay", fake_replay)
    argv = ["--oldest", "2026-10-20", "--newest", "2026-10-20", "--products", "GC", "NQ"]
    assert replay.main(argv) == 0
    (marks,) = seen
    assert {inst for inst, _ in marks} == {"GC", "NQ"}
    assert {replay.session_date(mark) for _, mark in marks} == {date(2026, 10, 20)}
    assert len(marks) == 91

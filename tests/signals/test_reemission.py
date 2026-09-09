"""D517 first-loop classification."""

from datetime import datetime, timedelta, timezone

from booksmart.signals.reemission import FIRST_LOOP_SECONDS, classify_reemission

_RUN_START = datetime(2026, 9, 8, 12, 0, 0, tzinfo=timezone.utc)


def test_a_signal_just_inside_the_bound_is_the_first_of_its_run():
    cls, seconds = classify_reemission(
        _RUN_START + timedelta(seconds=659.999), _RUN_START
    )
    assert cls == "first"
    assert seconds == 659.999


def test_a_signal_exactly_on_the_bound_is_a_repeat():
    cls, _ = classify_reemission(_RUN_START + timedelta(seconds=660.0), _RUN_START)
    assert cls == "repeat"


def test_the_flip_instant_itself_is_the_first_of_its_run():
    cls, seconds = classify_reemission(_RUN_START, _RUN_START)
    assert cls == "first"
    assert seconds == 0.0


def test_an_unattached_signal_is_unknown_and_carries_no_seconds():
    assert classify_reemission(_RUN_START, None) == ("unknown", None)


def test_the_bound_is_the_one_the_plan_decided():
    assert FIRST_LOOP_SECONDS == 660.0

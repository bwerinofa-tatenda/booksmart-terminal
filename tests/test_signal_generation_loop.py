"""Regression tests for signal-generation policy and signals table setup."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.signals.policy import SignalLoopPolicy


def _make_kz(name: str) -> dict:
    return {
        "name": name,
    }


def _utc(year: int, month: int, day: int, hour: int, minute: int = 0) -> datetime:
    return datetime(year, month, day, hour, minute, tzinfo=timezone.utc)


def _new_policy() -> SignalLoopPolicy:
    return SignalLoopPolicy()


class TestSignalLoopPolicy:
    def test_outside_killzone_skips_generation(self):
        policy = _new_policy()

        decision = policy.evaluate(None, _utc(2026, 4, 15, 12, 0))

        assert decision.should_generate is False
        assert decision.reason == "outside_killzone"

    def test_no_warmup_signal_ready_immediately(self):
        policy = _new_policy()
        kz = _make_kz("NY2")
        entry = _utc(2026, 4, 15, 13, 40)

        decision = policy.evaluate(kz, entry)

        assert decision.should_generate is True
        assert decision.reason == "ready"
        assert decision.slot_number == 1

    def test_no_signal_keeps_next_slot_unchanged(self):
        policy = _new_policy()
        kz = _make_kz("NY2")
        entry = _utc(2026, 4, 15, 13, 40)

        first = policy.evaluate(kz, entry)
        second = policy.evaluate(kz, entry + timedelta(minutes=1))

        assert first.should_generate is True
        assert first.slot_number == 1
        assert second.should_generate is True
        assert second.slot_number == 1

    def test_no_cooldown_between_accepted_signals(self):
        policy = _new_policy()
        kz = _make_kz("NY2")
        entry = _utc(2026, 4, 15, 13, 40)
        first_ready = entry

        assert policy.evaluate(kz, first_ready).should_generate is True
        policy.record_signal("NY2", first_ready)

        ready_again = policy.evaluate(kz, first_ready + timedelta(seconds=5))

        assert ready_again.should_generate is True
        assert ready_again.slot_number == 2

    def test_no_cap_allows_unbounded_signal_sequence(self):
        policy = _new_policy()
        kz = _make_kz("NY2")
        entry = _utc(2026, 4, 15, 13, 40)

        for index in range(5):
            now = entry + timedelta(minutes=index)
            assert policy.evaluate(kz, now).slot_number == index + 1
            policy.record_signal("NY2", now)

        next_decision = policy.evaluate(kz, entry + timedelta(minutes=6))
        assert next_decision.should_generate is True
        assert next_decision.slot_number == 6

    def test_same_direction_signals_are_allowed(self):
        policy = _new_policy()
        kz = _make_kz("NY2")
        entry = _utc(2026, 4, 15, 13, 40)

        first = policy.evaluate(kz, entry)
        assert first.slot_number == 1
        policy.record_signal("NY2", entry)

        second = policy.evaluate(kz, entry + timedelta(seconds=60))
        assert second.should_generate is True
        assert second.slot_number == 2

    def test_daily_reset_resets_slot_sequence(self):
        policy = _new_policy()
        kz = _make_kz("NY2")
        day1_entry = _utc(2026, 4, 15, 13, 40)

        policy.record_signal("NY2", day1_entry)
        policy.record_signal("NY2", day1_entry + timedelta(minutes=1))
        policy.record_signal("NY2", day1_entry + timedelta(minutes=2))

        day2_entry = _utc(2026, 4, 16, 13, 40)
        day2_decision = policy.evaluate(kz, day2_entry)
        assert day2_decision.should_generate is True
        assert day2_decision.slot_number == 1

"""Posted-actual keys follow the calendar's time fix (D575)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from booksmart.news.calendar import EconomicCalendar

_NFP_LATE = "2026-10-02|16:30|USD|non-farm employment change"


def _state_file(tmp_path: Path, keys: list[str]) -> Path:
    """A state file as the image before the time fix wrote it."""
    path = tmp_path / "calendar_state.json"
    body = {
        "version": 1,
        "weekly_posted_weeks": ["2026-W40"],
        "actual_posted_keys": keys,
        "updated_at": "2026-10-02T12:31:59+00:00",
    }
    path.write_text(json.dumps(body), encoding="utf-8")
    return path


def _release(
    day: str,
    hhmm: str,
    name: str = "Non-Farm Employment Change",
    country: str = "USD",
) -> dict:
    return {
        "event_date": day,
        "event_time": hhmm,
        "event_name": name,
        "country": country,
        "impact": 3,
        "actual": "29K",
    }


class TestPostedActualsFollowTheTimeFix:
    """An actual posted under the late time is not posted again under the true time."""

    def test_an_actual_posted_under_the_late_time_is_not_posted_again(self, tmp_path):
        cal = EconomicCalendar(state_file=str(_state_file(tmp_path, [_NFP_LATE])))

        again = cal.mark_actual_posted(_release("2026-10-02", "12:30"))

        assert again is False, (
            "the 12:30Z release was posted under its late 16:30Z key, "
            "so marking it must refuse and nothing is sent to Telegram twice"
        )

    def test_a_winter_key_moves_five_hours(self, tmp_path):
        late = "2026-02-19|18:30|USD|unemployment claims"
        cal = EconomicCalendar(state_file=str(_state_file(tmp_path, [late])))

        at_five = cal.is_actual_posted(_release("2026-02-19", "13:30", "Unemployment Claims"))
        at_four = cal.is_actual_posted(_release("2026-02-19", "14:30", "Unemployment Claims"))

        assert (at_five, at_four) == (True, False), (
            "a February key sits five hours late, so 13:30Z is the posted release "
            f"and 14:30Z is not; got 13:30Z={at_five}, 14:30Z={at_four}"
        )

    def test_a_key_whose_true_time_is_the_day_before_changes_its_date(self, tmp_path):
        late = "2026-09-18|02:30|JPY|late evening release"
        cal = EconomicCalendar(state_file=str(_state_file(tmp_path, [late])))

        posted = cal.is_actual_posted(
            _release("2026-09-17", "22:30", "Late Evening Release", "JPY")
        )

        assert posted, "02:30Z on the 18th, four hours late, is 22:30Z on the 17th"

    def test_the_late_key_is_kept_for_an_image_that_still_reads_late_times(self, tmp_path):
        path = _state_file(tmp_path, [_NFP_LATE])
        cal = EconomicCalendar(state_file=str(path))

        assert cal.mark_actual_posted(_release("2026-10-07", "18:00", "FOMC Meeting Minutes"))

        saved = json.loads(path.read_text(encoding="utf-8"))
        assert saved["version"] == 1, (
            f"the rolled-back image ignores any version but 1; the file says {saved['version']}"
        )
        assert _NFP_LATE in saved["actual_posted_keys"], (
            "the rolled-back image looks a release up under its late key, "
            f"and the saved file holds {saved['actual_posted_keys']}"
        )

    def test_a_saved_file_is_not_shifted_a_second_time(self, tmp_path):
        path = _state_file(tmp_path, [_NFP_LATE])
        first = EconomicCalendar(state_file=str(path))
        assert first.mark_actual_posted(_release("2026-10-07", "18:00", "FOMC Meeting Minutes"))

        second = EconomicCalendar(state_file=str(path))

        true_time = second.is_actual_posted(_release("2026-10-02", "12:30"))
        shifted_twice = second.is_actual_posted(_release("2026-10-02", "08:30"))
        assert (true_time, shifted_twice) == (True, False), (
            "a restart must read the keys it saved as they are; "
            f"12:30Z posted={true_time}, 08:30Z posted={shifted_twice}"
        )

    def test_a_key_without_a_time_does_not_stop_the_others(self, tmp_path):
        keys = ["2026-10-02||USD|untimed release", "not a key", _NFP_LATE]
        cal = EconomicCalendar(state_file=str(_state_file(tmp_path, keys)))

        timed = cal.is_actual_posted(_release("2026-10-02", "12:30"))
        untimed = cal.is_actual_posted(_release("2026-10-02", "", "Untimed Release"))

        assert (timed, untimed) == (True, True), (
            "a key that carries no time stays as it is and the rest still move; "
            f"timed posted={timed}, untimed posted={untimed}"
        )

    @pytest.mark.parametrize(
        ("day", "hhmm", "name", "country", "late_key"),
        [
            pytest.param(
                "2026-10-07",
                "18:00",
                "FOMC Meeting Minutes",
                "USD",
                "2026-10-07|22:00|USD|fomc meeting minutes",
                id="summer-four-hours",
            ),
            pytest.param(
                "2026-02-19",
                "13:30",
                "Unemployment Claims",
                "USD",
                "2026-02-19|18:30|USD|unemployment claims",
                id="winter-five-hours",
            ),
            pytest.param(
                "2026-09-17",
                "22:30",
                "Late Evening Release",
                "JPY",
                "2026-09-18|02:30|JPY|late evening release",
                id="late-key-on-the-next-day",
            ),
        ],
    )
    def test_an_actual_posted_after_the_fix_is_saved_under_both_times(
        self, tmp_path, day, hhmm, name, country, late_key
    ):
        path = _state_file(tmp_path, [])
        cal = EconomicCalendar(state_file=str(path))

        assert cal.mark_actual_posted(_release(day, hhmm, name, country))

        saved = json.loads(path.read_text(encoding="utf-8"))["actual_posted_keys"]
        true_key = f"{day}|{hhmm}|{country}|{name.lower()}"
        assert late_key in saved, (
            f"a rolled-back image looks {name} up under {late_key} and would post it again; "
            f"the saved file holds {saved}"
        )
        assert true_key in saved, (
            f"this image looks {name} up under {true_key} and would post it again; "
            f"the saved file holds {saved}"
        )

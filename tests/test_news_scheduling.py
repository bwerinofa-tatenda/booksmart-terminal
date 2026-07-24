from unittest.mock import Mock

from booksmart.main import _register_news_jobs


def _job_ids(news_mode: str) -> list[str]:
    scheduler = Mock()
    _register_news_jobs(
        scheduler,
        news_mode=news_mode,
        refresh_calendar_daily=Mock(),
        publish_weekly_macro_schedule=Mock(),
        fetch_breaking_news_scheduled=Mock(),
    )
    return [item.kwargs["job_id"] for item in scheduler.add_cron_job.call_args_list]


def test_fetch_profile_registers_refresh_without_broadcast_jobs():
    assert _job_ids("fetch") == ["calendar_daily"]


def test_broadcast_profile_registers_news_broadcast_jobs():
    assert _job_ids("broadcast") == [
        "calendar_daily",
        "weekly_macro_schedule",
        "breaking_news_dst",
        "breaking_news_std",
    ]


def test_fetch_mode_never_schedules_broadcast_only_jobs():
    """A fetch-mode product schedules the daily calendar refresh but never the
    weekly-macro-schedule or the breaking-news (actual-sweep) broadcast jobs —
    those are gated behind news_mode == "broadcast". Bind to the same job-id
    surface: the fetch set must exclude every id broadcast mode adds for them."""
    fetch_ids = set(_job_ids("fetch"))
    broadcast_only = set(_job_ids("broadcast")) - fetch_ids
    assert broadcast_only == {
        "weekly_macro_schedule",
        "breaking_news_dst",
        "breaking_news_std",
    }
    assert fetch_ids.isdisjoint(broadcast_only)

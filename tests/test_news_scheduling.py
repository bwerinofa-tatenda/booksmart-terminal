from unittest.mock import Mock

import pytest

from booksmart.main import (
    _calendar_boot_delay_seconds,
    _calendar_refresh_minute,
    _register_news_jobs,
)


def _calls(news_mode: str, product: str = "GC") -> list:
    scheduler = Mock()
    _register_news_jobs(
        scheduler,
        news_mode=news_mode,
        product=product,
        refresh_calendar_daily=Mock(),
        publish_weekly_macro_schedule=Mock(),
        fetch_breaking_news_scheduled=Mock(),
    )
    return scheduler.add_cron_job.call_args_list


def _job_ids(news_mode: str) -> list[str]:
    return [item.kwargs["job_id"] for item in _calls(news_mode)]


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


# --- S27: the daily calendar refresh must not stampede -----------------------
# Every product whose news mode is not "off" registers calendar_daily, and all
# three run on ONE host behind ONE IP. A shared hardcoded minute meant GC, ES
# and NQ hit the same rate-limited ForexFactory URL in the same instant, every
# day, which is what produced the 429s.


def test_calendar_refresh_minute_differs_per_product():
    """The three live products must not share a refresh minute."""
    minutes = [_calendar_refresh_minute(p) for p in ("GC", "ES", "NQ")]

    assert len(set(minutes)) == 3, f"products collide on the same minute: {minutes}"


def test_calendar_refresh_minute_is_deterministic():
    """Same product -> same minute across restarts (not randomised), so the
    schedule stays predictable and reproducible."""
    assert _calendar_refresh_minute("ES") == _calendar_refresh_minute("ES")


def test_unknown_product_does_not_land_on_a_live_products_slot():
    """A newly REGISTERED product must not silently collide with GC/ES/NQ.

    A `.get(product, 5)`-style default would put every future product on GC's
    exact minute — quietly reintroducing the stampede this function exists to
    prevent. The slot is derived instead, so it can never equal a live one.
    """
    live = {_calendar_refresh_minute(p) for p in ("GC", "ES", "NQ")}

    for unknown in ("CL", "ZN", "6E", "XX"):
        assert _calendar_refresh_minute(unknown) not in live


def test_es_clears_the_specialist_digest_minute():
    """ES must not share minute 12 with the specialist_findings_digest job."""
    assert _calendar_refresh_minute("ES") != 12


def test_boot_delay_is_staggered_and_gc_pays_nothing():
    """The BOOT refresh is the path that actually produced the observed 429 —
    all three containers start together on one `docker compose up`. Spacing the
    cron alone does not cover it.

    Spacing is in MINUTES because that is what was measured: with the products
    already 10s apart the third still got 429 at +0s, +5s and +30s, so the
    limiter is per-IP over a window longer than 35s. That is only affordable
    because the boot fetch is detached — see the call site in main.py.
    """
    delays = [_calendar_boot_delay_seconds(p) for p in ("GC", "ES", "NQ")]

    assert len(set(delays)) == 3, f"boot fetches still collide: {delays}"
    assert _calendar_boot_delay_seconds("GC") == 0  # someone has to go first
    gaps = [b - a for a, b in zip(sorted(delays), sorted(delays)[1:], strict=False)]
    assert all(g >= 60 for g in gaps), (
        f"gaps {gaps} are inside the measured rate-limit window; spacing this "
        "tightly was already tried and observably failed"
    )


@pytest.mark.parametrize("product", ["GC", "ES", "NQ"])
def test_registered_job_uses_that_product_minute(product):
    """The stagger is actually wired into the scheduled job, not just computed."""
    call = _calls("fetch", product=product)[0]

    assert call.kwargs["job_id"] == "calendar_daily"
    assert call.kwargs["hour"] == 0
    assert call.kwargs["minute"] == _calendar_refresh_minute(product)

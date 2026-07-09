"""B5 — the specialist shadow loop is PRE-KILLZONE-gated, not a continuous 300s loop.

``_seconds_until_next_pre_killzone_run`` returns the wait to the next pre-killzone
run (lead before a killzone start), so the loop fans the panel out ~14×/day rather
than every 300s. These tests pin the contract against the killzone scheduler's own
run list (the oracle), with no hard-coded clock arithmetic.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.killzones.scheduler import get_pre_killzone_brief_runs
from booksmart.main import _seconds_until_next_pre_killzone_run

_LEAD = 300


def _midweek_now() -> datetime:
    """A Wednesday mid-session UTC instant (GC open, killzones ahead)."""
    return datetime(2026, 6, 17, 9, 0, tzinfo=timezone.utc)


def test_wait_matches_the_next_scheduler_run():
    now = _midweek_now()
    runs = get_pre_killzone_brief_runs(now, lead_seconds=_LEAD, horizon_hours=24)
    assert runs, "expected upcoming pre-killzone runs on a midweek day"
    expected = (runs[0].run_at - now).total_seconds()
    assert _seconds_until_next_pre_killzone_run(now, lead_seconds=_LEAD) == max(0.0, expected)


def test_wait_is_zero_when_a_run_is_due_now():
    # Anchor exactly on a scheduled run time ⇒ wait collapses to 0 (run due now).
    base = _midweek_now()
    runs = get_pre_killzone_brief_runs(base, lead_seconds=_LEAD, horizon_hours=24)
    run_at = runs[0].run_at
    assert _seconds_until_next_pre_killzone_run(run_at, lead_seconds=_LEAD) == 0.0


def test_wait_is_far_more_than_one_interval_between_killzones():
    # Between two killzones the wait is the gap to the NEXT pre-killzone run — far
    # larger than a 300s tick, proving the loop is not a continuous 300s cadence.
    now = _midweek_now()
    wait = _seconds_until_next_pre_killzone_run(now, lead_seconds=_LEAD)
    # The wait must equal the exact gap to the next scheduler run AND be materially
    # larger than a single 300s heartbeat (proving the loop sleeps to the next
    # window, not on a continuous 300s cadence). 09:00 UTC sits well before the next
    # killzone lead, so the gap is many minutes, not one tick.
    runs = get_pre_killzone_brief_runs(now, lead_seconds=_LEAD, horizon_hours=24)
    expected = max(0.0, (runs[0].run_at - now).total_seconds())
    assert wait == expected
    assert wait > _LEAD  # strictly more than one 300s interval


def test_naive_datetime_is_treated_as_utc():
    aware = _midweek_now()
    naive = aware.replace(tzinfo=None)
    assert _seconds_until_next_pre_killzone_run(naive, lead_seconds=_LEAD) == (
        _seconds_until_next_pre_killzone_run(aware, lead_seconds=_LEAD)
    )


def test_closed_horizon_falls_back_to_one_hour_reprobe():
    # A Saturday (market closed all horizon) yields no runs ⇒ a 1h re-probe wait.
    saturday = datetime(2026, 6, 20, 12, 0, tzinfo=timezone.utc)
    runs = get_pre_killzone_brief_runs(saturday, lead_seconds=_LEAD, horizon_hours=24)
    if not runs:
        assert _seconds_until_next_pre_killzone_run(saturday, lead_seconds=_LEAD) == 3600.0
    else:
        # If the weekend horizon still surfaces a Sunday-evening run, the wait must
        # at least equal that run's lead (never a 300s heartbeat).
        expected = (runs[0].run_at - saturday).total_seconds()
        assert _seconds_until_next_pre_killzone_run(saturday, lead_seconds=_LEAD) == max(
            0.0, expected
        )


def test_no_run_within_one_interval_implies_no_continuous_300s_cycle():
    # Pick an instant 1h after a killzone start (mid-gap) and assert the next run is
    # more than one 300s tick away — the loop would sleep, not fire, on a 300s loop.
    now = _midweek_now()
    runs = get_pre_killzone_brief_runs(now, lead_seconds=_LEAD, horizon_hours=24)
    after_first = runs[0].killzone_start + timedelta(hours=1)
    wait = _seconds_until_next_pre_killzone_run(after_first, lead_seconds=_LEAD)
    # 1h past a killzone start the next pre-killzone window is the NEXT killzone's
    # lead, which is many minutes away — never within a single 300s tick.
    assert wait > _LEAD


def test_fake_clock_24h_fires_once_per_killzone_no_duplicates():
    """A minute-stepped 24h fake clock fires EXACTLY once per pre-killzone window.

    Walks a full midweek 24h at 1-minute granularity. Each minute, if the wait is
    0 the loop would fire and then de-bounce past the lead window (exactly as
    ``specialist_shadow_loop`` does). The set of fired killzone-start times must
    equal the scheduler's own run list over the same window (no missed window, no
    duplicate firing), proving ~14 firings/day rather than a 300s heartbeat.
    """
    start = datetime(2026, 6, 17, 0, 0, tzinfo=timezone.utc)  # Wed 00:00 UTC
    debounce = timedelta(seconds=_LEAD)
    fired_starts: list[datetime] = []

    now = start
    end = start + timedelta(hours=24)
    while now < end:
        wait = _seconds_until_next_pre_killzone_run(now, lead_seconds=_LEAD)
        if wait <= 0.0:
            # The loop fires here, then de-bounces past the run's lead window.
            runs = get_pre_killzone_brief_runs(
                now - debounce, lead_seconds=_LEAD, horizon_hours=24
            )
            due = next(r for r in runs if r.killzone_start > now)
            fired_starts.append(due.killzone_start)
            now = due.run_at + debounce + timedelta(seconds=1)
            continue
        now = now + timedelta(minutes=1)

    # The scheduler's own run list over the SAME 24h window is the oracle.
    oracle = {
        r.killzone_start
        for r in get_pre_killzone_brief_runs(start, lead_seconds=_LEAD, horizon_hours=24)
        if start <= r.run_at < end
    }
    fired_set = set(fired_starts)
    # No duplicate firing: each window fires at most once.
    assert len(fired_starts) == len(fired_set), f"duplicate firings: {fired_starts}"
    # EXACT coverage: the fired set must equal the scheduler oracle — no missed
    # pre-killzone window and no spurious one. The oracle is computed deterministically
    # from the same DST-aware scheduler function over the same 24h window, so this is
    # a tight contract, not a loose lower bound that could mask a dropped session.
    assert fired_set == oracle, (
        f"fired != oracle; missed={sorted(oracle - fired_set)} "
        f"extra={sorted(fired_set - oracle)}"
    )
    # GC runs 14 killzones; every one's pre-killzone window falls inside a full
    # midweek 00:00→24:00 UTC walk, so the count is pinned at 14.
    assert len(fired_set) == 14

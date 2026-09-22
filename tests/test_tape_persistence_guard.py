"""The tape outage of 2026-08-19, pinned at both ends.

`docs/tape-persistence-outage-2026-08-19.md` has the diagnosis. In one sentence:
`wait_for_postgres` lost a 60 s race after an auto-heal restart, `main()` failed
open, and `postgres_ready=False` then held for 24 hours with no retry, which
deleted the `BatchWriter` and silenced roughly twenty-five persistence gates
that are all written to return quietly when the writer is absent.

Two guards, and they are aimed at different halves:

* `_require_postgres_for_recorder` refuses the boot. This is the root cause and
  it reverses a considered call in D220, whose 60 s ceiling was chosen so that
  "a genuinely dead database delays the degraded boot by a minute rather than
  blocking it".
* `recorder.enabled` is published whatever the writer is. The reason nothing
  alerted for a day is that `_collect_recorder_metric` returns at its `None`
  gate, so every recorder series stopped existing rather than going to zero,
  and no threshold can fire on a series that is absent.

The call-site test at the end is the one this file would be useless without.
`tests/heatmap/test_store_wiring.py` records the measurement behind that: a
helper extracted for testability pins the helper, and the call site stays
unpinned. A guard nothing calls is exactly the shape of the defect.
"""

from __future__ import annotations

import inspect
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from booksmart.config import FeedMode


def _settings(
    *,
    feed_mode=FeedMode.NATS,
    recorder_enabled: bool = True,
    heatmap_store_enabled: bool = False,
):
    """Only the three fields the guard reads, so a fourth read shows as an error."""
    return SimpleNamespace(
        feed_mode=feed_mode,
        recorder_enabled=recorder_enabled,
        heatmap_store_enabled=heatmap_store_enabled,
    )


# ── The guard itself ─────────────────────────────────────────────────────────


def test_boot_is_refused_when_the_recorder_is_on_and_postgres_is_not_ready() -> None:
    """The 2026-08-19 case exactly: NATS, recorder on, readiness gate lost."""
    from booksmart import main

    with pytest.raises(RuntimeError):
        main._require_postgres_for_recorder(_settings(), postgres_ready=False)


def test_boot_is_refused_when_only_the_heatmap_store_is_on() -> None:
    """The condition is the recorder stack's, not `recorder_enabled` alone.

    `_build_recorder_stack` builds one writer for both flags, so a heatmap-only
    product loses its column store on the same failure and must not boot either.
    """
    from booksmart import main

    with pytest.raises(RuntimeError):
        main._require_postgres_for_recorder(
            _settings(recorder_enabled=False, heatmap_store_enabled=True),
            postgres_ready=False,
        )


def test_the_refusal_names_the_cause_and_the_two_flags() -> None:
    """An operator meets this as a crash-loop, so the message is the diagnosis.

    Without it the only signal is a container restarting, which is precisely as
    uninformative as the silence this whole change exists to remove.
    """
    from booksmart import main

    with pytest.raises(RuntimeError) as excinfo:
        main._require_postgres_for_recorder(_settings(), postgres_ready=False)

    message = str(excinfo.value)
    assert "postgres_ready" in message
    assert "recorder" in message.lower()


def test_a_ready_database_boots() -> None:
    """The positive control, and it is the arm no mutation reaches.

    Built from the SAME settings as the refusing case, differing only in the
    flag under test. A control assembled by loosening the input until the guard
    admits it would make green mean "test and bug agree".
    """
    from booksmart import main

    main._require_postgres_for_recorder(_settings(), postgres_ready=True)


def test_a_synthetic_run_without_a_database_still_boots() -> None:
    """`FEED_MODE=synthetic python -m booksmart` is documented in AGENTS.md.

    The recorder stack requires NATS mode, so in synthetic mode there is no tape
    to lose and no reason to refuse. Failing closed on every mode would break a
    local run that needs no database at all.
    """
    from booksmart import main

    main._require_postgres_for_recorder(
        _settings(feed_mode=FeedMode.SYNTHETIC), postgres_ready=False
    )


def test_a_deliberately_disabled_recorder_still_boots() -> None:
    """Both flags off means nothing was going to be stored anyway."""
    from booksmart import main

    main._require_postgres_for_recorder(
        _settings(recorder_enabled=False, heatmap_store_enabled=False),
        postgres_ready=False,
    )


def test_main_calls_the_guard_before_it_builds_the_recorder_stack() -> None:
    """The fact that lives only as a line inside `main()`, which no test can call.

    Two separate claims, and the ORDER is the second one: a guard called after
    the stack was built still refuses the boot, but it refuses it later than the
    readiness decision it belongs to, and every mutation that moves it further
    down the six thousand lines gets quietly harder to reason about. Source is
    the instrument left, with precedent in
    `tests/heatmap/test_store_wiring.py::test_main_hands_monitoring_the_writer_object`.
    """
    from booksmart import main

    src = " ".join(inspect.getsource(main.main).split())

    assert "_require_postgres_for_recorder(" in src, "the guard is never called"
    assert src.index("_require_postgres_for_recorder(") < src.index(
        "_build_recorder_stack("
    )


# ── The gauge that has to exist in order to be zero ──────────────────────────


def _service(*, batch_writer):
    from booksmart.monitoring.registry import MetricsRegistry
    from booksmart.monitoring.service import MonitoringService

    registry = MetricsRegistry()
    service = MonitoringService(
        bot=AsyncMock(), registry=registry, batch_writer=batch_writer
    )
    return service, registry


def test_recorder_enabled_is_zero_when_there_is_no_writer() -> None:
    """The 24-hour silence, in one assertion.

    Today `_collect_recorder_metric` returns at its `None` gate and publishes
    nothing, so `system_metrics` carries no row saying the recorder was off. A
    vanished series is not a zero: nothing can chart it and no rule can read it.
    """
    service, registry = _service(batch_writer=None)

    service._collect_recorder_metric()

    assert registry._gauges["recorder.enabled"][0] == 0.0


def test_recorder_enabled_is_one_when_the_writer_is_present() -> None:
    """The other arm, so a hardcoded 0.0 does not pass the test above."""
    writer = SimpleNamespace(
        rows_written=1,
        rows_dropped=0,
        write_errors=0,
        ingest_loss_rows=0,
        flush_retries=0,
        queue_depth_max=0,
        last_flush_ms=0.0,
        last_flush_ms_by_table={},
    )
    service, registry = _service(batch_writer=writer)

    service._collect_recorder_metric()

    assert registry._gauges["recorder.enabled"][0] == 1.0


def test_the_gauge_is_published_before_anything_that_can_raise() -> None:
    """A writer whose attributes explode must not take the gauge down with it.

    `_collect_recorder_metric` wraps its body in a bare `except: pass`, so a
    gauge published inside that block is lost on exactly the degraded writer an
    operator most needs to see. This is the same failure as the `None` gate, one
    line further in.
    """

    class _Exploding:
        @property
        def rows_written(self):
            raise RuntimeError("writer is degraded")

    service, registry = _service(batch_writer=_Exploding())

    service._collect_recorder_metric()

    assert registry._gauges["recorder.enabled"][0] == 1.0


# ── The page for the half the guard does not cover ───────────────────────────


async def test_a_failing_flush_pages_the_operator() -> None:
    """Writer alive, every flush failing. Fix A cannot see this one.

    `recorder.write_errors` has been collected since before the outage and no
    threshold has ever read it, so this condition stored nothing and said
    nothing. Driven through `_evaluate_thresholds` rather than asserted against
    the rules table, because a rule present in a list is not a rule that fires.

    Three cycles, not two, and the counter climbs through all of them. That is
    the shape `delta_gt` already has: the first cycle only seeds the previous
    value, the second records first-seen and returns, and the third is the one
    that fires. A counter that stopped climbing would clear the state instead,
    which is correct, because a flush that has started working again is not an
    alert.
    """
    service, _ = _service(batch_writer=None)
    now = datetime.now(timezone.utc)

    await service._evaluate_thresholds({"recorder.write_errors": 0.0}, now)
    await service._evaluate_thresholds(
        {"recorder.write_errors": 4.0}, now + timedelta(seconds=30)
    )
    service._bot.broadcast_monitoring.assert_not_called()

    await service._evaluate_thresholds(
        {"recorder.write_errors": 9.0}, now + timedelta(seconds=60)
    )

    service._bot.broadcast_monitoring.assert_called_once()
    text = service._bot.broadcast_monitoring.call_args[0][0].text
    assert "write" in text.lower()


# ── The detector: the tape stopped, whatever the reason ──────────────────────
#
# The two guards above are aimed at the causes that were FOUND. This one is
# aimed at the symptom, so it survives a cause nobody has thought of. It reads
# the stored record rather than any process's own opinion of itself, which is
# what every green signal during the outage had in common: each was a process
# reporting on itself, and the tape's absence lived only in the database.


def test_a_stalled_tape_is_flagged_while_the_market_is_open() -> None:
    """The 2026-08-19 outage, at the three-hour mark instead of the thirtieth."""
    from booksmart.monitoring.service import tape_is_stalled

    assert tape_is_stalled(tape_age_seconds=30 * 3600, bars_age_seconds=60) is True


def test_the_measured_healthy_ceiling_is_not_flagged() -> None:
    """61 minutes is a real, healthy reading, not a hypothetical.

    Measured 2026-08-20 over 2026-08-12 to 2026-08-18: the longest run of open
    minutes carrying no `source='live'` trade row was 61 minutes, starting
    2026-08-17 13:51Z, and every run near that length sits inside RTH where
    `public.trades` has known permanent holes with no backfill. A detector that
    fires here would fire most days and be muted within a week.
    """
    from booksmart.monitoring.service import tape_is_stalled

    assert tape_is_stalled(tape_age_seconds=61 * 60, bars_age_seconds=60) is False


def test_a_shut_market_is_not_flagged() -> None:
    """The weekend, and the CME daily break.

    Bars stop when the market stops, so a stale tape with a stale bar is a shut
    market rather than a fault. This is the whole reason the detector is a
    comparison and not a plain freshness threshold.
    """
    from booksmart.monitoring.service import tape_is_stalled

    assert tape_is_stalled(tape_age_seconds=30 * 3600, bars_age_seconds=7200) is False


def test_the_threshold_clears_the_measured_ceiling_with_room() -> None:
    """Pins the calibration itself, so a later edit cannot quietly narrow it.

    The number is the finding. Without this a future tightening to "one hour,
    surely that is safe" reintroduces the false positives the measurement was
    taken to avoid, and nothing would fail.
    """
    from booksmart.monitoring.service import TAPE_STALE_THRESHOLD_SECONDS

    assert TAPE_STALE_THRESHOLD_SECONDS >= 2 * 61 * 60


def test_a_missing_reading_does_not_flag() -> None:
    """An empty table or a failed query is not evidence of an outage."""
    from booksmart.monitoring.service import tape_is_stalled

    assert tape_is_stalled(tape_age_seconds=None, bars_age_seconds=60) is False
    assert tape_is_stalled(tape_age_seconds=30 * 3600, bars_age_seconds=None) is False


def test_the_tape_query_filters_to_live_rows() -> None:
    """The backfill masks the hole, so an unfiltered query cannot see it.

    Measured 2026-08-20: the 08-19 window now carries 166,077 `backfill_vp`
    rows at an average volume of 12.91 against 1.15 for live, because the record
    was repaired with per-interval aggregates rather than real prints. A
    freshness check over all sources reads that day as healthy. This is why the
    first gap sweep of `public.trades` found nothing.
    """
    import inspect

    from booksmart.monitoring.service import MonitoringService

    sql = " ".join(inspect.getsource(MonitoringService._load_tape_age_seconds).split())

    assert "'live'" in sql, "the tape freshness query must exclude backfill rows"


def test_the_bars_proxy_accepts_any_source() -> None:
    """The inverse of the test above, and it survived nine mutations without it.

    The tape side MUST filter to live rows and the bars side must NOT, which
    reads like an inconsistency and is the single most load-bearing choice here.
    Measured 2026-08-20: minute bars carry no `source='live'` row at all between
    2026-08-14 05:38Z and 2026-08-20 02:06Z, because a startup replay re-stamps
    that column, so the whole outage window reads 'history'. A proxy filtered to
    live bars would have gone silent for the entire outage and the detector
    would have reported nothing, which is the failure it exists to end.

    Asserted against the body with the docstring removed, since this docstring
    necessarily discusses the very word being excluded.
    """
    import inspect

    from booksmart.monitoring.service import MonitoringService

    method = MonitoringService._load_bars_age_seconds
    body = " ".join(inspect.getsource(method).split())
    doc = " ".join((method.__doc__ or "").split())
    body = body.replace(doc, "")

    assert "source" not in body, "the market-open proxy must not filter on source"


async def test_the_bars_proxy_measures_age_from_the_end_of_the_newest_bar() -> None:
    """`minute_bars.timestamp` labels the minute a bar OPENS, so the newest bar
    reports tape through its label plus one interval.

    Measuring from the label alone overstates the age of every bar by 60 s, and
    `BARS_FRESH_THRESHOLD_SECONDS` gates `tape_is_stalled`, a critical page. The
    error is in the false-alarm direction: a feed 9 minutes behind would read as
    10 and page the operator. Before the axis was re-based the subtraction was
    honest, because the label WAS the instant the bar's tape ended.

    Asserted against the statement the method actually sends rather than against
    the characters in the file, so extracting the SQL into a constant does not
    quietly unpin it. Written after the implementation, like
    `test_the_db_collector_calls_the_freshness_check` below and for the same
    reason: there is no seam here that can run Postgres date arithmetic, so the
    evidence that it is load-bearing is the mutation, not the commit order.
    """
    sent: list[str] = []

    class _CapturingSession:
        async def execute(self, statement):
            sent.append(" ".join(str(statement).split()))
            return SimpleNamespace(scalar_one_or_none=lambda: 42.0)

    service, _ = _service(batch_writer=None)

    assert await service._load_bars_age_seconds(_CapturingSession()) == 42.0
    assert len(sent) == 1
    assert "MAX(timestamp) + interval '60 seconds'" in sent[0], (
        "the age must be measured from the end of the bar's interval, not from "
        "the opening-edge label"
    )


def test_the_db_collector_calls_the_freshness_check() -> None:
    """A detector nothing calls is the defect, not the fix.

    Written after the implementation rather than before it, which the red-first
    rule normally forbids; the evidence that it is load-bearing is therefore the
    mutation rather than the commit order. Removing the call from
    `_collect_db_metric` fails this and nothing else.
    """
    import inspect

    from booksmart.monitoring.service import MonitoringService

    src = " ".join(inspect.getsource(MonitoringService._collect_db_metric).split())

    assert "_collect_tape_freshness(" in src, "the freshness check is never called"


async def test_a_stalled_tape_pages_the_operator() -> None:
    """Driven through `_evaluate_thresholds`, because a rule in a list is not a
    rule that fires. `eq 1` matches the shape `db.healthy` already uses."""
    service, _ = _service(batch_writer=None)
    now = datetime.now(timezone.utc)

    await service._evaluate_thresholds({"db.tape_stalled": 1.0}, now)
    await service._evaluate_thresholds(
        {"db.tape_stalled": 1.0}, now + timedelta(seconds=200)
    )

    service._bot.broadcast_monitoring.assert_called_once()
    text = service._bot.broadcast_monitoring.call_args[0][0].text
    assert "tape" in text.lower()


# The 2026-09-18 blackout ran three days unalerted: both queries behind the
# detector above are unfiltered by instrument, so one live product masks two
# dark ones. The 30-day calibration behind 45 minutes is in D580.


def test_one_dark_product_against_a_live_peer_is_flagged() -> None:
    """The 2026-09-18 blackout, at 45 minutes instead of never."""
    from booksmart.monitoring.service import tape_is_dark_against_peers

    assert (
        tape_is_dark_against_peers(
            own_tape_age_seconds=82 * 3600, peer_tape_ages_seconds=[2.0, 3.0]
        )
        is True
    )


def test_the_measured_healthy_divergence_is_not_flagged() -> None:
    """15 minutes is a real reading, not a hypothetical.

    The 14-minute ES run recurs every weekday at 20:16Z, where the ES and GC
    daily breaks do not line up. A detector firing there would fire daily and be
    muted inside a week, which is how the 2026-08-19 guard was nearly lost.
    """
    from booksmart.monitoring.service import tape_is_dark_against_peers

    for healthy in (14 * 60, 15 * 60):
        assert (
            tape_is_dark_against_peers(
                own_tape_age_seconds=healthy, peer_tape_ages_seconds=[2.0]
            )
            is False
        )


def test_the_boundary_is_the_threshold_and_not_a_minute_either_side() -> None:
    """Exactly at the threshold is healthy; one second past it is not."""
    from booksmart.monitoring.service import (
        DARK_AGAINST_PEER_THRESHOLD_SECONDS as limit,
    )
    from booksmart.monitoring.service import tape_is_dark_against_peers

    assert (
        tape_is_dark_against_peers(
            own_tape_age_seconds=limit, peer_tape_ages_seconds=[2.0]
        )
        is False
    )
    assert (
        tape_is_dark_against_peers(
            own_tape_age_seconds=limit + 1, peer_tape_ages_seconds=[2.0]
        )
        is True
    )


def test_a_shut_market_is_not_flagged_however_long_it_lasts() -> None:
    """Every product goes quiet together, so no peer can vouch for the session.

    This is the market-open proxy, and it is a better one than the bar
    freshness the older detector uses: a bar can be written by a history
    replay hours after the fact, a peer's live print cannot.
    """
    from booksmart.monitoring.service import tape_is_dark_against_peers

    assert (
        tape_is_dark_against_peers(
            own_tape_age_seconds=82 * 3600,
            peer_tape_ages_seconds=[82 * 3600, 82 * 3600],
        )
        is False
    )


def test_the_measured_global_hole_is_not_flagged() -> None:
    """The 61-minute hole that calibrates the older detector, re-read here.

    Measured 2026-08-20: the longest run of open minutes with no live row was
    61 minutes, inside RTH where `public.trades` has known permanent holes. It
    is a hole in the whole table, so every product is equally dark in it, and
    what clears it here is the peer term rather than the threshold. That is the
    arm to keep: it fails if the peer condition is ever dropped.
    """
    from booksmart.monitoring.service import tape_is_dark_against_peers

    assert (
        tape_is_dark_against_peers(
            own_tape_age_seconds=61 * 60, peer_tape_ages_seconds=[61 * 60, 61 * 60]
        )
        is False
    )


def test_a_stale_peer_is_not_proof_the_market_is_open() -> None:
    """A peer counts only while its own tape is current."""
    from booksmart.monitoring.service import tape_is_dark_against_peers

    assert (
        tape_is_dark_against_peers(
            own_tape_age_seconds=82 * 3600, peer_tape_ages_seconds=[30 * 60]
        )
        is False
    )


def test_a_missing_own_reading_does_not_flag() -> None:
    """Absence of evidence, the same rule the older detector follows."""
    from booksmart.monitoring.service import tape_is_dark_against_peers

    assert (
        tape_is_dark_against_peers(
            own_tape_age_seconds=None, peer_tape_ages_seconds=[2.0]
        )
        is False
    )


def test_a_lone_product_cannot_be_compared() -> None:
    """No peers is not the same as peers that are dark, but it alerts on neither.

    A single-product deployment, and every unit test that does not register a
    provider, land here. The comparison has nothing to read, so it declines.
    """
    from booksmart.monitoring.service import tape_is_dark_against_peers

    assert (
        tape_is_dark_against_peers(
            own_tape_age_seconds=82 * 3600, peer_tape_ages_seconds=[]
        )
        is False
    )


def test_the_threshold_clears_the_measured_divergence_with_room() -> None:
    """Pins the calibration, so a later edit cannot quietly narrow it.

    Three times the 15-minute healthy ceiling. Without this arm a tightening to
    "twenty minutes, surely that is safe" reintroduces the daily 20:16Z false
    positive and nothing would fail.
    """
    from booksmart.monitoring.service import DARK_AGAINST_PEER_THRESHOLD_SECONDS

    assert DARK_AGAINST_PEER_THRESHOLD_SECONDS >= 3 * 15 * 60


def _tape_session(rows):
    """A session answering the collector's three queries, dispatched on the SQL."""

    class _FakeSession:
        async def execute(self, statement):
            sql = " ".join(str(statement).split())
            if "GROUP BY instrument" in sql:
                return SimpleNamespace(all=lambda: rows)
            return SimpleNamespace(scalar_one_or_none=lambda: 2.0)

    return _FakeSession()


async def test_a_dark_product_reaches_the_registry_as_a_one(monkeypatch) -> None:
    """A guard nothing calls, or whose answer is dropped, is the shape of the
    defect this file opens on.

    Driven through the collector rather than asserted against its source, so
    both halves are pinned: the comparison has to run AND its answer has to
    reach the series the threshold rule reads. Written after the implementation,
    like the two call-site arms above and for the same reason.
    """
    from booksmart.monitoring import service as svc

    monkeypatch.setattr(svc, "get_active_instrument", lambda: "ESZ6:CME")
    service, registry = _service(batch_writer=None)

    await service._collect_tape_freshness(
        _tape_session([("ESZ6", 90 * 60.0), ("GCZ6", 2.0)])
    )
    published = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}

    assert published["db.tape_dark_against_peers"] == 1.0
    assert published["db.tape_own_age_seconds"] == 90 * 60.0


async def test_a_live_product_reaches_the_registry_as_a_zero(monkeypatch) -> None:
    """The other arm, so a hardcoded 1.0 does not pass the test above."""
    from booksmart.monitoring import service as svc

    monkeypatch.setattr(svc, "get_active_instrument", lambda: "ESZ6:CME")
    service, registry = _service(batch_writer=None)

    await service._collect_tape_freshness(
        _tape_session([("ESZ6", 2.0), ("GCZ6", 2.0)])
    )
    published = {f"{p.component}.{p.metric_name}": p.value for p in registry.flush()}

    assert published["db.tape_dark_against_peers"] == 0.0


async def test_a_dark_product_pages_the_operator() -> None:
    """Driven through `_evaluate_thresholds`: a rule in a list is not a rule
    that fires."""
    service, _ = _service(batch_writer=None)
    now = datetime.now(timezone.utc)

    await service._evaluate_thresholds({"db.tape_dark_against_peers": 1.0}, now)
    await service._evaluate_thresholds(
        {"db.tape_dark_against_peers": 1.0}, now + timedelta(seconds=200)
    )

    service._bot.broadcast_monitoring.assert_called_once()
    call = service._bot.broadcast_monitoring.call_args
    assert "tape" in call[0][0].text.lower()
    assert call.kwargs["severity"] == "CRITICAL", (
        "a dark contract is the whole product going silent; at WARNING it loses "
        "the critical thread and its fallback"
    )


async def test_the_per_contract_query_filters_to_live_rows() -> None:
    """The same reasoning as `test_the_tape_query_filters_to_live_rows` above.

    Asserted against the statement the method sends rather than its source, so
    extracting the SQL into a constant does not quietly unpin it. Without the
    filter a product covered by `backfill_vp` aggregates reads as printing, and
    the peer term then reports a dark contract as healthy.
    """
    sent: list[str] = []

    class _CapturingSession:
        async def execute(self, statement):
            sent.append(" ".join(str(statement).split()))
            return SimpleNamespace(all=list)

    service, _ = _service(batch_writer=None)

    assert await service._load_tape_ages_by_contract(_CapturingSession()) == {}
    assert len(sent) == 1
    assert "source = 'live'" in sent[0], (
        "the per-contract freshness query must exclude backfill rows"
    )
    assert "GROUP BY instrument" in sent[0], (
        "an ungrouped query is the unfiltered reading this rule exists to fix"
    )

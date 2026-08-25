"""BookSmart main application — wires all components together."""

from __future__ import annotations

import asyncio
import logging
import os
import signal
import zlib
from collections.abc import Iterable
from datetime import date, datetime, time, timedelta, timezone
from types import SimpleNamespace
from typing import TYPE_CHECKING, NamedTuple

from dotenv import load_dotenv

if TYPE_CHECKING:  # annotation only — the runtime import stays inside the function
    from .websocket.serializers import KillzoneUpdate

logger = logging.getLogger(__name__)

_DEFAULT_MANUAL_BRIEF_TRIGGER_REASON = "manual_file_trigger"
_MACRO_ACTUAL_SWEEP_JOB_PREFIX = "macro_actual_sweep_"
_PRE_KILLZONE_BRIEF_SAFETY_REBUILD_DEFAULT_MINUTES = 15
_DATA_COVERAGE_AUDIT_JOB_ID = "data_coverage_audit"
_RETENTION_RECONCILE_JOB_ID = "retention_reconcile_weekly"
_PRUNE_BATCH_LIMIT = 10_000
_UNFILLABLE_COVERAGE_GAP_WARN_SECONDS = 300.0
_WEEKLY_BRIEF_CATCH_UP_FAILURE_COOLDOWN = timedelta(hours=2)
_HOURLY_MARKET_BRIEF_CRON_HOURS = "0-23"
_LIVE_BIAS_CATCH_UP_INTERVAL_MINUTES = 5

_DELTA_TIMEFRAME_SECONDS = {
    "5m": 300,
    "10m": 600,
    "15m": 900,
    "30m": 1800,
    "1h": 3600,
    "4h": 14400,
    "8h": 28800,
}


_CALENDAR_SLOTS = {"GC": 0, "ES": 1, "NQ": 2}

# Strong references to detached startup tasks. asyncio holds only weak ones, so
# a task without a reference here can be collected mid-flight and simply never
# run — a silent failure with no traceback.
_BACKGROUND_TASKS: set[asyncio.Task] = set()


def _calendar_refresh_minute(product: str) -> int:
    """Per-product minute for the daily calendar refresh (bug register S27).

    Every instance whose ``news`` mode is not ``off`` registers this job, and
    all three products run on ONE host behind ONE IP. A hardcoded minute meant
    GC, ES and NQ hit the same rate-limited ForexFactory URL in the same
    instant, every day.

    Spacing the CRON does not, on its own, stop the 429 that was actually
    observed — that one came from the unstaggered BOOT refresh. See
    ``_calendar_boot_delay_seconds``. Both sites need spacing.

    Step of 8 rather than 7 so ES clears minute 12, which the
    ``specialist_findings_digest`` job already owns. GC 5 / ES 13 / NQ 21.

    Deterministic (not random) so a restart lands on the same minute and the
    schedule stays predictable. This is harm reduction, NOT the durable fix:
    the shared-spine design intends ONE fetcher writing ``news_items`` and the
    others reading it — see S05, which is blocked on a fetch-ownership ruling.
    """
    return 5 + 8 * _calendar_slot(product)


def _calendar_slot(product: str) -> int:
    """Stable per-product slot used to space every calendar fetch site (S27).

    A newly REGISTERED product must NOT silently fall back onto GC's slot —
    that would quietly reintroduce the very collision this exists to prevent —
    so unknown products derive a slot deterministically instead of defaulting.
    """
    if product in _CALENDAR_SLOTS:
        return _CALENDAR_SLOTS[product]
    return 3 + zlib.crc32(product.encode()) % 5


def _calendar_boot_delay_seconds(product: str) -> float:
    """Spacing for the STARTUP calendar refresh — GC 0s / ES 120s / NQ 240s.

    This is the path that actually produced the observed 429. Every instance
    refreshes once at boot, unstaggered: on 2026-07-25 all three containers
    started together and fired within **320 ms** of each other, and the third
    was rejected. Restarts are simultaneous by construction (one
    `docker compose up`), so that burst recurs on EVERY deploy — far more often
    than the daily cron this was first written to fix.

    MINUTES, not seconds, and that number is measured. A first attempt used
    0/5/10s on the theory that the limiter was burst-based; live on 2026-07-25
    the third product still got 429 at +0s, +5s and +30s and gave up. So the
    limit is per-IP over a window well longer than 35s. This is spaced far
    enough to clear it, which is only affordable because the caller runs it in
    the BACKGROUND — see the call site. The durable fix remains S05's
    single-owner topology: one fetcher, the others read the shared table.
    """
    return 120.0 * _calendar_slot(product)


def _options_poll_phase_offset_sec(offset_min: int, interval_min: int) -> int:
    """Normalize the configured options-poll phase offset against the interval.

    Same family as ``_calendar_boot_delay_seconds`` — products collide because
    one ``compose up`` starts them together — but the spacing cannot be derived
    from ``_calendar_slot``: there the gap is set by an external rate limit and
    is uniform per product, here it must exceed the OTHER product's pipeline run
    time, which is measured and differs per product. So it is configured per
    template (``options_engine.fetch_phase_offset_min``) rather than computed.

    An offset at a whole multiple of the interval is the same phase as no offset
    at all, so it collapses to 0 — the caller warns rather than shifting by an
    amount that silently does nothing.
    """
    if interval_min <= 0 or offset_min <= 0:
        return 0
    return (offset_min * 60) % (interval_min * 60)


def _register_news_jobs(
    scheduler,
    *,
    news_mode: str,
    product: str,
    refresh_calendar_daily,
    publish_weekly_macro_schedule,
    fetch_breaking_news_scheduled,
) -> None:
    if news_mode == "off":
        return

    scheduler.add_cron_job(
        refresh_calendar_daily,
        hour=0,
        minute=_calendar_refresh_minute(product),
        job_id="calendar_daily",
    )
    if news_mode != "broadcast":
        return

    scheduler.add_cron_job(
        publish_weekly_macro_schedule,
        day_of_week="mon",
        hour=0,
        minute=10,
        job_id="weekly_macro_schedule",
    )
    scheduler.add_cron_job(
        fetch_breaking_news_scheduled,
        hour=21,
        minute=0,
        job_id="breaking_news_dst",
    )
    scheduler.add_cron_job(
        fetch_breaking_news_scheduled,
        hour=22,
        minute=0,
        job_id="breaking_news_std",
    )


def _roll_gate_due(now: datetime) -> bool:
    """Whether this fire is the real one, of the two the roll gate is registered for.

    The scheduler takes no timezone, so a job pinned to the CME settlement hour has
    to be registered at both 21:00 and 22:00 UTC and then discard whichever one US
    daylight saving is not currently on. Same shape as the UOA and OI end-of-day
    jobs; factored out into its own function because the gate is the one job here
    where a second fire would move the traded contract a second time.
    """
    from .killzones.scheduler import _is_dst_active

    return now.hour == (21 if _is_dst_active(now) else 22)


def _register_roll_gate_jobs(scheduler, *, run_roll_gate) -> None:
    """Register the daily volume-crossover roll gate. D5.

    Minute 15 is the plan's own figure. It sits clear of the other
    session-boundary jobs, which hold :00 (the SVI and delta resets), :05 (UOA)
    and :12 (open interest), and nothing about the gate depends on any of those
    having run, because it fetches its own daily bars from the bridge rather than
    reading the bar tables. So the separation is about queue latency rather than
    correctness.
    """
    scheduler.add_cron_job(run_roll_gate, hour=21, minute=15, job_id="roll_gate_dst")
    scheduler.add_cron_job(run_roll_gate, hour=22, minute=15, job_id="roll_gate_std")


def _normalize_manual_brief_trigger_reason(raw_reason: str | None) -> str:
    if raw_reason is None:
        return _DEFAULT_MANUAL_BRIEF_TRIGGER_REASON
    compact = " ".join(raw_reason.split())
    if not compact:
        return _DEFAULT_MANUAL_BRIEF_TRIGGER_REASON
    return compact[:160]


def _consume_manual_brief_trigger_file(trigger_file_path: str) -> str | None:
    if not os.path.exists(trigger_file_path):
        return None

    raw_reason = ""
    try:
        with open(trigger_file_path, encoding="utf-8") as handle:
            raw_reason = handle.read()
    except OSError:
        logger.exception("Failed to read manual brief trigger file: %s", trigger_file_path)

    try:
        os.remove(trigger_file_path)
    except FileNotFoundError:
        pass
    except OSError:
        logger.warning("Failed to delete manual brief trigger file: %s", trigger_file_path)

    return _normalize_manual_brief_trigger_reason(raw_reason)


def _hedging_snapshot_due(
    *,
    last_sent: datetime | None,
    now: datetime,
    market_open: bool,
    has_latest_hedging: bool,
) -> bool:
    if not has_latest_hedging or not market_open:
        return False
    interval_seconds = 1800
    if last_sent is None:
        return True
    return (now - last_sent).total_seconds() >= interval_seconds


def _has_new_svi_update(
    *,
    latest_update_timestamp: datetime | None,
    last_sent_update_timestamp: datetime | None,
) -> bool:
    if latest_update_timestamp is None:
        return False
    return latest_update_timestamp != last_sent_update_timestamp


def _snapshot_due(
    *,
    last_sent: datetime | None,
    now: datetime,
    market_open: bool,
    interval_seconds: int,
) -> bool:
    if not market_open:
        return False
    if last_sent is None:
        return True
    return (now - last_sent).total_seconds() >= interval_seconds


_HILO_FALLBACK_RECOMPUTE_SECONDS = 6 * 3600  # ~6h unconditional fallback (D4)


def _hilo_recompute_due(
    last: datetime | None,
    now: datetime,
    session_changed: bool,
) -> bool:
    """Whether the historical hi/lo candidates should be recomputed.

    Due on the first call (``last`` None), on a session-group boundary, or once
    the ~6h unconditional fallback has elapsed since the last recompute.
    """
    if last is None or session_changed:
        return True
    return (now - last).total_seconds() >= _HILO_FALLBACK_RECOMPUTE_SECONDS


async def _unseed_then_roll(
    order_book,
    feed,
    old_sym: str,
    new_sym: str,
    exchange: str,
) -> None:
    """Invalidate the book's image, then roll the feed. Order is the point.

    Everything resting in the book belongs to the retired contract, and
    ``_levels`` is keyed (price, side) with no instrument dimension, so the two
    contracts' deltas would otherwise mix in one book and read as confirmed.

    The unseed runs BEFORE the roll because ``roll_contract`` subscribes the new
    subjects before it publishes, so a failure part-way through is exactly the
    case that must not stay stamped SEEDED. Marking only, never clearing (D11).

    Extracted from ``_on_instrument_change`` so this ordering has a seam to test
    against: C's success criterion 5 asks each trigger to move the book out of
    ``SEEDED`` under its own test, and as a closure inside ``main()`` this one
    was reachable by nothing. C3 gate major C3-1.
    """
    order_book.mark_unseeded()

    # Imported here rather than at module scope, matching every other NatsFeed
    # use in this file: nats-py is optional, and main() imports it lazily for
    # that reason. At module scope this name is simply not bound.
    from .feeds.nats_feed import NatsFeed

    if isinstance(feed, NatsFeed):
        await feed.roll_contract(old_sym, new_sym, exchange)


async def _broadcast_roll_hello(ws_server) -> None:
    """Tell every connected client the contract moved, by re-sending HELLO.

    D11. A fresh HELLO rather than a new event type, and the choice rests on two
    facts that already held rather than on anything added here: ``build_hello``
    reads the contract off the active-instrument provider at call time, and
    ``commit_roll`` has already moved that provider by the time the change
    listeners run; and HELLO is in ``TOPIC_FILTER_BYPASS``, so it reaches clients
    whose subscriptions name nothing that would otherwise carry it.

    Module level for the same reason ``_unseed_then_roll`` above is: as a closure
    inside a 6,000-line ``main()`` this would have no seam a test can reach.

    Never raises. The roll itself has already happened by the time this runs, so
    an exception escaping here would surface as ``active_instrument.roll_failed``
    and point the next diagnosis at the wrong half of the problem.
    """
    if ws_server is None:
        return
    try:
        from .websocket.hello import build_hello

        await ws_server.broadcast_payload(build_hello())
    except Exception:
        logger.warning("roll.hello_broadcast_failed", exc_info=True)


def _staleness_banner(
    last_tick_age_seconds: float | None,
    threshold_seconds: float = 180.0,
) -> str | None:
    if last_tick_age_seconds is None or last_tick_age_seconds < threshold_seconds:
        return None
    minutes = int(last_tick_age_seconds // 60)
    return f"STALE DATA: no market data for {minutes} min - values below are frozen"


def _sync_ws_options_status(
    ws_server: object | None,
    options_status: tuple[bool, str],
) -> None:
    if ws_server is None:
        return
    ws_server.set_options_status(*options_status)


async def _broadcast_liquidity_posts(
    order_book,
    heatmap,
    bot,
    active_symbol,
    staleness_banner: str | None = None,
    volume_profile=None,
) -> list[dict]:
    from .indicators.liquidity.cob import build_cob_snapshot
    from .telegram.formatters import format_key_levels_snapshot, format_liquidity_cob

    cob = build_cob_snapshot(order_book)
    if cob is not None:
        text = format_liquidity_cob(cob, heatmap.config.tick_size)
        if staleness_banner is not None:
            text = text.with_banner(staleness_banner)
        await bot.broadcast_liquidity_snapshot(text)
    key_levels = await heatmap.get_key_levels(active_symbol)
    if key_levels:
        bbo = order_book.get_bbo()
        mid_price = (bbo.bid + bbo.ask) / 2.0 if bbo and bbo.bid > 0 and bbo.ask > 0 else None
        text = format_key_levels_snapshot(
            key_levels,
            heatmap.config.tick_size,
            max_levels=bot.key_levels_top_n,
            mid_price=mid_price,
            volume_profile=volume_profile.get_state(active_symbol) if volume_profile else None,
        )
        if staleness_banner is not None:
            text = text.with_banner(staleness_banner)
        await bot.broadcast_key_levels_snapshot(text)
    return key_levels


def _market_data_broadcasts_allowed(now: datetime | None = None) -> bool:
    from .products import get_active_product

    return get_active_product().market_hours.is_open(now)


def _market_data_phase(now: datetime | None = None) -> tuple[str, datetime | None]:
    """``(phase, resumes_at)`` for the wire — ``open`` / ``break`` / ``closed``.

    Sibling of :func:`_market_data_broadcasts_allowed`, off the SAME
    ``MarketHoursSpec``, so the gate and the label can never disagree (#112, D123).
    """
    from .products import get_active_product

    hours = get_active_product().market_hours
    return hours.market_phase(now), hours.break_resumes_at(now)


def _killzone_frame(
    session: str, *, live_gate: bool, now: datetime | None = None
) -> KillzoneUpdate | None:
    """The KILLZONE_UPDATE this tick should publish, or ``None`` while the market is shut.

    The killzone loop is the ONE publisher that runs THROUGH the market-hours gate
    (#112, ruled D123). The client infers closure from the ABSENCE of these frames, so
    during a scheduled 15-minute halt silence is byte-identical to a dead feed and no
    frontend logic can separate them. A ``break`` frame is what makes them
    distinguishable — and only the LABEL moves: no data is synthesized here, and every
    other publisher stays gated on ``market_data_allowed``.

    ``live_gate`` mirrors that gate's switch. With it off (replay / mock feeds) every
    publisher runs unconditionally, so the honest label is ``open`` — announcing a break
    the gate is not enforcing would put a banner on a page that is still updating.
    """
    from .websocket.serializers import KillzoneUpdate

    phase, resumes_at = _market_data_phase(now) if live_gate else ("open", None)
    if phase == "closed":
        return None
    return KillzoneUpdate(
        name=session,
        timestamp=now or datetime.now(timezone.utc),
        phase=phase,
        resumes_at=resumes_at,
    )


def _current_gc_session_open(now: datetime) -> datetime | None:
    """Return the current session open in UTC, or None when the market is closed.

    Uses the ACTIVE product's market hours for the open gate (no longer GC-pinned);
    the 18:00 ET (22/23 UTC) session open is shared by GC/ES/NQ (all open 18:00 ET).
    """
    from .killzones.scheduler import _is_dst_active
    from .products import get_active_product

    market_hours = get_active_product().market_hours
    now_utc = now if now.tzinfo is not None else now.replace(tzinfo=timezone.utc)
    now_utc = now_utc.astimezone(timezone.utc)
    if not market_hours.is_open(now_utc):
        return None

    open_hour = 22 if _is_dst_active(now_utc) else 23
    session_open = datetime.combine(
        now_utc.date(), time(open_hour, 0), tzinfo=timezone.utc
    )
    if session_open > now_utc:
        session_open -= timedelta(days=1)
    return session_open


def _completed_gc_daily_session(now: datetime) -> tuple[date, datetime, datetime] | None:
    """Return (session_date, session_open, session_close) when a session just closed."""
    from .products import get_active_product

    market_hours = get_active_product().market_hours
    now_utc = now if now.tzinfo is not None else now.replace(tzinfo=timezone.utc)
    now_utc = now_utc.astimezone(timezone.utc)
    if market_hours.is_open(now_utc):
        return None

    close_probe = now_utc - timedelta(minutes=1)
    if not market_hours.is_open(close_probe):
        return None

    session_open = _current_gc_session_open(close_probe)
    if session_open is None:
        return None
    return now_utc.date(), session_open, now_utc


# ── Shadow "staging" signal-loop pure helpers (unit-testable) ────────────────
# Module-level so the dedup logic can be tested directly (the loop itself is a
# closure inside main()).

_SIGNAL_TIER_RANK = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}


def _next_utc_interval_boundary(
    now: datetime,
    *,
    interval_seconds: int,
) -> datetime:
    """Next UTC wall-clock boundary for ``interval_seconds`` (inclusive)."""
    now_utc = now if now.tzinfo is not None else now.replace(tzinfo=timezone.utc)
    now_utc = now_utc.astimezone(timezone.utc)
    stamp = now_utc.timestamp()
    remainder = stamp % interval_seconds
    if remainder == 0:
        next_stamp = stamp
    else:
        next_stamp = stamp + (interval_seconds - remainder)
    return datetime.fromtimestamp(next_stamp, tz=timezone.utc)


# Ceiling on how many discarded boundaries one wind-forward will materialise.
# A SINGLE overrun can lose at most ceil(cycle_latency / interval) - 1 slots, and
# the largest latency in all 6,688 signal_attempts rows is 1560.5 s = 2.6 slots,
# so the overrun-attributable maximum is 2. Anything longer is process downtime,
# which this instrumentation cannot attribute anyway (``next_due`` re-initialises
# at loop start, so a restart is invisible to it). 12 leaves 6x headroom over the
# largest real overrun while bounding the cost: without a cap the 17.5 h
# in-process stall of 2026-07-22..23 would have materialised ~105 boundaries and
# fired ~105 sequential INSERTs on the live critical path, and an NTP step
# forward is unbounded.
_MAX_REPORTED_MISSED_SLOTS = 12


def _missed_slot_boundaries(
    next_due: datetime,
    now: datetime,
    *,
    interval_seconds: int,
    limit: int = _MAX_REPORTED_MISSED_SLOTS,
) -> list[datetime]:
    """Slot boundaries the live-loop cursor is about to discard (S09).

    ``specialist_live_signal_loop`` serves the OLDEST due boundary, winds
    ``next_due`` past every boundary already in the past, and only THEN runs the
    cycle. So at the top of each iteration ``next_due`` is the first boundary
    after the PREVIOUS iteration's start — not after the previous cycle's end.

    The consequence is not "one boundary lost per interval of overrun": loss
    comes from ACCUMULATED lag, not from a single overrun. Simulated against this
    helper, on a 600 s cadence:

      * ONE 720 s cycle discards NOTHING — the next boundary is simply served
        120 s late;
      * SUSTAINED 720 s cycles discard their first boundary only on the 6th
        cycle, and one per five cycles thereafter (7 lost over 39);
      * 1200 s cycles (>= 2x the interval) discard one per cycle from the second
        on (9 lost over 10).

    Coverage, honestly stated. Re-measured over 2026-07-20..24 across GC/ES/NQ
    with the real per-product ``MarketHoursSpec.is_open`` at every boundary and
    each attempt row attributed to the slot its cycle STARTED in: 2,024 open
    slots expected, 498 with no attempt row = **22.9% raw loss**. Decomposed by
    gap run-length, only 41 of those slots (**2.0%**) sit in runs of 1-2 — the
    only runs a cycle overrun can produce, since one cycle can lose at most 2
    slots (see ``_MAX_REPORTED_MISSED_SLOTS``). The other ~21% sit in runs of
    4-100 consecutive slots, which is whole-process DOWNTIME, not overrun: 108 of
    NQ's 109 missing boundaries are missing on ES too and 107 of those on GC as
    well, and the single 100-slot GC run is the known ~17 h stall. (The council's
    independent pass measured 1,997 / 457 / 22.88% raw and 1.50% short-run; same
    shape, method differs only in slot attribution.)

    **This instrumentation captures the ~2%, not the ~21%.** ``next_due``
    re-initialises when the loop starts, so a boundary lost while the process was
    down is never even a candidate here. Do not read a quiet
    ``SPECIALIST_LIVE_SLOT_UNSERVED`` count as "no slots were lost".

    Returns the discarded boundaries (never the one being served), oldest first,
    truncated to ``limit``.
    """
    if interval_seconds <= 0:
        return []
    missed: list[datetime] = []
    cursor = next_due + timedelta(seconds=interval_seconds)
    while cursor <= now and len(missed) < limit:
        missed.append(cursor)
        cursor += timedelta(seconds=interval_seconds)
    return missed


async def _record_unserved_slot_boundaries(
    *,
    instrument: str,
    next_due: datetime,
    now: datetime,
    interval_seconds: int,
    market_hours,
    record,
) -> list[datetime]:
    """Persist an attempt row for each boundary the cursor discards (S09).

    Extracted from ``specialist_live_signal_loop``'s closure purely so the wiring
    is reachable by tests: the two things that matter here — that every discarded
    boundary is passed on, and that the open/closed test is applied to the
    BOUNDARY rather than to ``now`` — both survived the whole suite as mutants
    while this lived inline.

    ``record`` is the persistence callable (``_record_specialist_live_pipeline_skip``
    in production). Returns the boundaries actually recorded.
    """
    missed = _missed_slot_boundaries(next_due, now, interval_seconds=interval_seconds)
    recorded: list[datetime] = []
    for missed_at in missed:
        # Test the BOUNDARY, not ``now``: a slot the session had already closed
        # over is expected, and recording it would bury the real losses under a
        # row every 10 minutes through the overnight break.
        if not market_hours.is_open(missed_at):
            continue
        logger.warning(
            "Specialist live loop: slot UNSERVED slot=%s (the loop cursor advanced "
            "past this %ss boundary because the previous cycle had not returned by "
            "then; the CAUSE is not determined here — an LLM overrun, event-loop "
            "starvation, a hung broadcast and a stalled DB all produce this)",
            missed_at.isoformat(),
            interval_seconds,
        )
        await record(
            instrument=instrument,
            slot_at=missed_at,
            reason="SPECIALIST_LIVE_SLOT_UNSERVED",
        )
        recorded.append(missed_at)
    return recorded


def _live_specialist_bias_is_current(snapshot, now: datetime) -> bool:
    if snapshot is None or getattr(snapshot, "parsed_brief", None) is None:
        return False
    if getattr(snapshot.parsed_brief, "malformed", False):
        return False
    session_open = _current_gc_session_open(now)
    if session_open is None:
        return False
    generated_at = getattr(snapshot, "generated_at", None)
    if not isinstance(generated_at, datetime):
        return False
    generated_utc = generated_at if generated_at.tzinfo is not None else generated_at.replace(
        tzinfo=timezone.utc
    )
    generated_utc = generated_utc.astimezone(timezone.utc)
    if generated_utc < session_open:
        return False
    # Hourly freshness TTL: each 10-min signal slot reads a brief younger than
    # ~1h. Briefs generate hourly; if an hour's generation fails (retry-3 + backup
    # chain exhausted), all slots skip until the next hour's fresh retry rather
    # than silently trading on a stale brief. The window is 75 min (not 60) so a
    # brief generated at HH:00 stays valid through the HH:10/20/.../50 slots and
    # the (HH+1):00 generation before being superseded.
    return (now - generated_utc).total_seconds() <= 4500


# Import time, which is close enough to process start for the one thing that
# reads it: how long the feed has had to receive its first tick. #150 R1.
_PROCESS_STARTED_AT = datetime.now(timezone.utc)


async def _record_stale_feed_skip(
    *,
    instrument: str,
    slot_at: datetime,
    feed,
    threshold_seconds: float,
    record,
    market_hours,
    now: datetime,
    process_started_at: datetime,
) -> bool:
    """Decline a slot whose tape has gone quiet. Returns True when it declined.

    Extracted from ``specialist_live_signal_loop``'s closure for the same reason
    as ``_record_unserved_slot_boundaries``: logic left inline in that closure is
    unreachable by tests and survives the whole suite as a mutant.

    The 2026-07-27 blackout is the case this exists for. NATS stays up, the
    bridge keeps publishing status, ``is_connected()`` keeps returning True and
    every indicator holds its last computed value, so each slot can still emit a
    directional signal with a stop and targets built entirely from frozen state.
    3 h 36 m of darkness is roughly 21 such slots.

    ``record`` is the persistence callable (``_record_specialist_live_pipeline_skip``
    in production). Recording is not optional: emission is sparse enough that a
    gate silently declining every slot would be indistinguishable from a normally
    quiet market, which trades one silent failure for another.

    Two exemptions, both from the 2026-08-09 council review of the shipped
    version. Neither is a tuning knob: each covers a case where the tape is
    legitimately silent and no signal could be built from frozen state anyway,
    because there is no frozen state yet.
    """
    from .signals import attempts as signal_attempts

    # A scheduled break leaves the tape silent for its whole length, and this
    # gate is one instantaneous sample taken at a slot boundary the loop wakes on
    # within milliseconds of the reopen. The monitoring alert already carries
    # this defence (``monitoring/service.py:428-432`` drops its state at a break
    # edge); the gate inherited the alert's threshold and neither of its
    # defences, so without this the first slot after every break is declined, on
    # every product, every day.
    open_since = market_hours.open_since(now)
    if open_since is not None and (now - open_since).total_seconds() <= threshold_seconds:
        return False

    # "This feed does not measure tick age" and "this feed has not seen a tick"
    # are different facts, and the shipped version collapsed both to None. Only
    # NatsFeed measures it; the synthetic and replay feeds do not, and a gate
    # that declined them would take dev mode down 120 s after start. Absence of
    # the metric is not evidence of a stale tape, so the gate does not apply.
    age_fn = getattr(feed, "last_tick_age_seconds", None)
    if not callable(age_fn):
        return False

    age = age_fn()
    if age is None:
        # No tick yet this process lifetime. The alert reads that as "say
        # nothing", which is right for an ALARM, whose safe direction is not
        # firing. For a GATE the safe direction is inverted, and the shipped
        # version carried the convention across without inverting it, so a
        # container restarted into a blackout got a disarmed gate and a silent
        # alarm at the same time. Bound it by how long the process has actually
        # had to receive a first tick.
        if (now - process_started_at).total_seconds() <= threshold_seconds:
            return False
        measured = "never"
    elif age <= threshold_seconds:
        return False
    else:
        measured = f"{age:.0f}s"

    logger.warning(
        "Specialist live loop: slot DECLINED slot=%s reason=feed_stale age=%s "
        "threshold=%.0fs (the link is up but the source is silent, so every "
        "indicator is holding its last computed value)",
        slot_at.isoformat(),
        measured,
        threshold_seconds,
    )
    await record(
        instrument=instrument,
        slot_at=slot_at,
        reason="FEED_STALE",
        # A deliberate decline, not a failure: nothing was attempted and nothing
        # threw. Classifying it as PIPELINE_ERROR is what made 881 consecutive
        # idle slots read as a 100% crash rate.
        outcome=signal_attempts.OUTCOME_SKIPPED,
        # "never" and "3600s" are different failures with different fixes, and
        # the first only became recordable with the change above. Without this
        # the table cannot tell them apart.
        error_message=f"age={measured} threshold={threshold_seconds:.0f}s",
    )
    return True


def _regime_tick_due(
    *,
    enabled: bool,
    market_open: bool,
    last_minute: int | None,
    now_epoch: float,
) -> tuple[bool, int | None]:
    """Per-tick gate for ``regime_transition_loop`` (Plan 2 §B.2). Pure.

    Returns ``(due, new_last_minute)``. Evaluation is due only when the
    detector flag is on, the market is open, and the wall-clock minute
    (``int(now_epoch // 60)``) is new — at most one evaluation per minute.
    Disabled/closed ticks do not advance ``last_minute``.
    """
    if not enabled or not market_open:
        return False, last_minute
    minute = int(now_epoch // 60)
    if minute == last_minute:
        return False, last_minute
    return True, minute


def _decide_regime_advisory(
    event,
    now: datetime,
    *,
    sent_at: dict,
    hour_log: list,
    max_per_hour: int,
) -> bool:
    """Plan 2 §1.7 send matrix + rate limits. Sync — no await — and called
    exactly once per event; it consumes the rate-limit tokens ONLY when it
    returns True, so the decision is atomic w.r.t. the event loop.

    Send matrix: ONSET/REVERSAL only at grade ALIGNED/WATCH; ESCALATION only
    at 30m/1h; VOL_SHIFT only ELEVATED→EXPANDED; FADE/FLAP_RESOLVE never.
    Per-key limit: 1 per 30 min — key (window, direction) for directional
    kinds, (axis, window, new_label) for VOL_SHIFT. Global rolling-hour cap
    on all advisories combined.
    """
    kind = event.kind
    if kind in ("ONSET", "REVERSAL"):
        grade = (event.conjunction or {}).get("grade")
        if grade not in ("ALIGNED", "WATCH"):
            return False
        key = (event.window, event.direction)
    elif kind == "ESCALATION":
        if event.window not in ("30m", "1h"):
            return False
        direction = "LONG" if event.new_label.endswith("_UP") else "SHORT"
        key = (event.window, direction)
    elif kind == "VOL_SHIFT":
        if event.previous_label != "ELEVATED" or event.new_label != "EXPANDED":
            return False
        key = (event.axis, event.window, event.new_label)
    else:  # FADE / FLAP_RESOLVE never pass the send matrix
        return False

    last = sent_at.get(key)
    if last is not None and (now - last).total_seconds() < 1800:
        return False
    cutoff = now - timedelta(hours=1)
    hour_log[:] = [t for t in hour_log if t > cutoff]
    if len(hour_log) >= max_per_hour:
        return False
    sent_at[key] = now
    hour_log.append(now)
    return True


async def _handle_regime_transition(
    event,
    *,
    now: datetime,
    decide,
    broadcast,
    writer_add,
) -> bool:
    """Plan 2 §C.3 combined-handler order: decide ONCE (sync) → send → INSERT.

    The send is exception-isolated so a Telegram failure can never drop the
    row (transitions ARE the regime history); ``advisory_sent`` records the
    step-1 DECISION per the sheet, not delivery success. Exactly one INSERT
    per event; the send matrix is never re-evaluated at persistence time.
    """
    from dataclasses import asdict

    from .core.models import regime_transition_to_row_dict

    decision = decide(event, now)
    if decision:
        try:
            from .telegram.formatters import format_regime_watch_advisory

            await broadcast(format_regime_watch_advisory(asdict(event)))
        except Exception:
            logger.exception("regime advisory broadcast failed (row still persists)")
    if writer_add is not None:
        writer_add(
            "regime_transitions",
            regime_transition_to_row_dict(event, advisory_sent=decision),
        )
    return decision


def _panel_block_with_age(snapshot, now: datetime) -> str:
    """The snapshot's panel block plus a <panel_age minutes="N"/> line.

    The hourly panel is reused for every 10-min slot inside its TTL; the age
    line lets the micro temper an aged advisory cue (trader_expert.md) without
    any change to the counting contract.
    """
    age_min = int(
        max(0.0, (now - snapshot.generated_at).total_seconds()) // 60
    )
    return f'{snapshot.panel_block}\n<panel_age minutes="{age_min}"/>'


def _low_tier_broadcast_suppressed(signal: dict, broadcast_low: bool) -> bool:
    """True when a LOW-tier signal's Telegram broadcast should be withheld.

    A reversal-against-position emission is EXEMPT: P5 is decision-support
    surfacing and must reach the operator even at LOW tier (the common tier for a
    reversal-bar emission).
    """
    if broadcast_low:
        return False
    if signal.get("reversal_against_position"):
        return False
    return (
        str(signal.get("confidence", "")).upper() == "LOW"
        and bool(signal.get("confidence_explicit"))
    )


def _signal_update_broadcast_suppressed(event, broadcast_low: bool) -> bool:
    """True when a SignalUpdated Telegram ping should be withheld (LOW gate).

    REVERSED updates are EXEMPT: the P5 invalidation ping must be delivered even
    when the underlying signal's own broadcast was LOW-gated.
    """
    if broadcast_low:
        return False
    if str(getattr(event, "update_type", "") or "").upper() == "REVERSED":
        return False
    return str(getattr(event, "confidence", "") or "").upper() == "LOW"


async def _record_specialist_live_pipeline_skip(
    *,
    instrument: str,
    slot_at: datetime,
    reason: str,
    snapshot=None,
    error_class: str | None = None,
    error_message: str | None = None,
    outcome: str | None = None,
) -> int:
    """Record a visible attempt for specialist live-loop skips before generation.

    ``outcome`` defaults to ``PIPELINE_ERROR`` so callers that record a genuine
    failure (e.g. a context-build exception) keep their existing classification.
    Callers recording a DELIBERATE skip — nothing thrown, nothing attempted —
    must pass ``OUTCOME_SKIPPED`` explicitly. The default is deliberately the
    conservative one: a new caller that forgets is over-reported as an error,
    never under-reported as a benign skip.
    """
    from .signals import attempts as signal_attempts

    source_killzone = getattr(snapshot, "source_killzone", None)
    context = {
        "instrument": instrument,
        "slot_at": slot_at.isoformat(),
        "specialist_live": True,
        "skip_reason": reason,
    }
    if snapshot is not None:
        context["specialist_bias"] = {
            "cycle_id": getattr(snapshot, "cycle_id", None),
            "panel_id": getattr(snapshot, "panel_id", None),
            "source_killzone": source_killzone,
            "generated_at": (
                snapshot.generated_at.isoformat()
                if isinstance(getattr(snapshot, "generated_at", None), datetime)
                else None
            ),
        }
    try:
        return await signal_attempts.record_attempt(
            instrument=instrument,
            outcome=outcome or signal_attempts.OUTCOME_PIPELINE_ERROR,
            context=context,
            signal_type="NO_SIGNAL",
            error_class=error_class or reason,
            # The CALLER's exception text, never `reason`. Writing `reason` here
            # would make error_class/error_message/macro_brief_failure_reason
            # three copies of one constant — which is precisely the blindness
            # this column exists to remove. None on paths with no exception
            # (e.g. NO_CURRENT_SPECIALIST_BIAS): absent beats redundant.
            error_message=error_message,
            macro_brief_failed=True,
            macro_brief_failure_reason=reason,
            created_at=slot_at,
        )
    except Exception:
        logger.warning(
            "Failed to record specialist live skip attempt: reason=%s slot=%s",
            reason,
            slot_at.isoformat(),
            exc_info=True,
        )
        return -1


def _shadow_should_suppress(
    sig_type: str,
    confidence: str,
    now: datetime,
    emissions: list,
    window_minutes: int,
) -> bool:
    """Suppress a same-direction, non-escalating repeat inside the cooldown."""
    if sig_type not in ("LONG", "SHORT") or not emissions:
        return False
    previous_at, previous_type, previous_confidence = emissions[-1]
    if sig_type != previous_type or now - previous_at >= timedelta(minutes=window_minutes):
        return False
    return _SIGNAL_TIER_RANK.get(confidence, 0) <= _SIGNAL_TIER_RANK.get(
        previous_confidence, 0
    )


async def _shadow_loop_once(
    *,
    orchestrator,
    bot,
    instrument: str,
    session: str | None,
    now: datetime,
    emissions: list,
    window_minutes: int,
    save_staging_signal,
    mark_suppressed,
) -> str:
    """Run one shadow-pipeline iteration (no sleeping); return a status string.

    The caller owns market-open gating and the inter-cycle sleep. This generates
    a signal, applies the cooldown gate, persists to the staging tables and posts
    to the staging Telegram thread (no LOW-tier gate — LOW is posted too).
    ``emissions`` is mutated in place (POSTED LONG/SHORT appended, pruned to the
    window). Returns ``"no_signal"`` / ``"suppressed"`` / ``"emitted"`` for
    observability and tests.

    Staging ``signal_code`` uniqueness caveat: a suppressed LONG/SHORT still
    carries an EMITTED ``staging_signal_attempts`` row (flagged
    ``suppressed_duplicate``) but writes no ``staging_signals`` row, so the next
    signal reuses its per-session sequence — a staging ``signal_code`` can
    therefore repeat. Intentional: the attempt row is the measurement unit
    (filter on ``suppressed_duplicate``).
    """
    signal = await orchestrator.generate_signal(instrument)
    if signal is None:
        return "no_signal"

    sig_type = signal.get("signal_type", "")
    confidence = str(signal.get("confidence", "LOW")).upper()
    if _shadow_should_suppress(
        sig_type, confidence, now, emissions, window_minutes
    ):
        sid = signal.get("id")
        if sid:
            await mark_suppressed(sid)
        logger.info("Shadow signal suppressed (dedup): id=%s type=%s", sid, sig_type)
        return "suppressed"

    try:
        await save_staging_signal(signal)
    except Exception:
        logger.exception("Failed to persist staging signal")
    await bot.broadcast_signal_staging(signal)

    if sig_type in ("LONG", "SHORT"):
        emissions.append((now, sig_type, confidence))
        cutoff = now - timedelta(minutes=window_minutes)
        emissions[:] = [(ts, s, tier) for ts, s, tier in emissions if ts >= cutoff]
    return "emitted"


def _coverage_audit_window(now: datetime) -> tuple[datetime, datetime]:
    """Return the prior 24h GC session boundary window in UTC.

    The boundary is the daily 18:00 ET reopen marker, converted back to UTC so
    the audit stays aligned across DST changes without hard-coding 21/22/23.
    """
    from .products import get_active_product

    hours = get_active_product().market_hours
    now_utc = _as_utc(now).astimezone(timezone.utc)
    now_et = now_utc.astimezone(hours.tz)
    boundary_date = now_et.date()
    if now_et.time() < hours.open:
        boundary_date -= timedelta(days=1)
    window_end_et = datetime.combine(
        boundary_date,
        hours.open,
        tzinfo=hours.tz,
    )
    window_end = window_end_et.astimezone(timezone.utc)
    return window_end - timedelta(days=1), window_end


async def _collect_unfillable_coverage_gaps(
    backfill,
    *,
    start_ts: datetime,
    end_ts: datetime,
) -> list:
    from .backfill.orchestrator import Gap, _market_open_windows, _subtract_intervals

    market_windows = _market_open_windows(start_ts, end_ts)
    if not market_windows:
        return []

    symbol, exchange = await backfill._resolve_symbol_exchange()
    gaps: list[Gap] = []
    for data_type in ("bbo", "mbp"):
        coverage = await backfill._load_coverage_intervals(
            data_type=data_type,
            instrument=symbol,
            start_ts=start_ts,
            end_ts=end_ts,
        )
        for gap_start, gap_end in _subtract_intervals(market_windows, coverage):
            if gap_end <= gap_start:
                continue
            gaps.append(
                Gap(
                    data_type=data_type,
                    instrument=symbol,
                    exchange=exchange,
                    start_ts=gap_start,
                    end_ts=gap_end,
                )
            )
    gaps.sort(key=lambda gap: (gap.start_ts, gap.data_type))
    return gaps


def _format_unfillable_coverage_gap_warning(
    gaps: list,
    *,
    window_end: datetime,
) -> str:
    instrument = gaps[0].instrument if gaps else "<unknown>"
    parts: list[str] = []
    for data_type in ("bbo", "mbp"):
        type_gaps = [gap for gap in gaps if gap.data_type == data_type]
        if not type_gaps:
            continue
        max_minutes = max(gap.duration.total_seconds() / 60.0 for gap in type_gaps)
        parts.append(f"{data_type}={len(type_gaps)} gap(s) >5m (max {max_minutes:.1f}m)")
    audit_day = (window_end - timedelta(days=1)).date().isoformat()
    joined = ", ".join(parts)
    return (
        f"WARNING: Data coverage audit found unfillable {instrument} gaps for "
        f"{audit_day}: {joined}"
    )


async def run_data_coverage_audit(
    backfill,
    bot,
    *,
    now: datetime | None = None,
) -> None:
    from .core import runtime_flags

    if runtime_flags.SEEDING_ACTIVE:
        logger.info("Data coverage audit skipped: startup seeding still active")
        return

    audit_now = _as_utc(now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    window_start, window_end = _coverage_audit_window(audit_now)

    try:
        fillable_gaps = [
            gap
            for gap in await backfill.compute_gaps(window_end)
            if gap.end_ts > gap.start_ts
        ]
        if fillable_gaps:
            await backfill.fill(fillable_gaps)

        warning_gaps = [
            gap
            for gap in await _collect_unfillable_coverage_gaps(
                backfill,
                start_ts=window_start,
                end_ts=window_end,
            )
            if gap.duration.total_seconds() > _UNFILLABLE_COVERAGE_GAP_WARN_SECONDS
        ]
        if warning_gaps:
            await bot.broadcast_monitoring(
                _format_unfillable_coverage_gap_warning(
                    warning_gaps,
                    window_end=window_end,
                )
            )
        logger.info(
            "Data coverage audit complete: window_start=%s window_end=%s "
            "fillable_gaps=%d warned_gaps=%d",
            window_start.isoformat(),
            window_end.isoformat(),
            len(fillable_gaps),
            len(warning_gaps),
        )
    except Exception:
        logger.exception("Data coverage audit failed")


def _retention_policy_targets(settings) -> list[tuple[str, str, int]]:
    # (hypertable_schema, hypertable_name, drop_after_days)
    indicator_days = int(getattr(settings, "retention_indicator_events_days", 365))
    return [
        ("public", "trades", int(getattr(settings, "retention_trades_days", 730))),
        ("public", "bbo_quotes", int(getattr(settings, "retention_bbo_days", 14))),
        ("public", "mbp_snapshots", int(getattr(settings, "retention_mbp_days", 14))),
        ("public", "heatmap_columns", int(getattr(settings, "retention_heatmap_days", 7))),
        ("public", "options_trades", int(getattr(settings, "retention_options_trades_days", 730))),
        ("public", "large_trade_alerts", indicator_days),
        ("public", "large_trade_followthroughs", indicator_days),
        ("public", "svi_alerts", indicator_days),
        ("public", "uoa_events", indicator_days),
        ("public", "delta_metrics", int(getattr(settings, "retention_delta_metrics_days", 30))),
        ("public", "session_cvd", int(getattr(settings, "retention_session_cvd_days", 30))),
        ("public", "svi_metrics", int(getattr(settings, "retention_svi_metrics_days", 30))),
        (
            "booksmart_data",
            "options_strike_data",
            int(getattr(settings, "retention_options_strike_days", 90)),
        ),
    ]


async def reconcile_retention_policies(session_factory, settings) -> list[str]:
    from sqlalchemy import text

    changed: list[str] = []
    async with session_factory() as session:
        for schema, table_name, target_days in _retention_policy_targets(settings):
            result = await session.execute(
                text(
                    "SELECT job_id, "
                    "EXTRACT(EPOCH FROM ((config->>'drop_after')::interval)) / 86400.0 "
                    "AS retention_days "
                    "FROM timescaledb_information.jobs "
                    "WHERE proc_name = 'policy_retention' "
                    f"AND hypertable_schema = '{schema}' "
                    f"AND hypertable_name = '{table_name}'"
                )
            )
            row = result.mappings().one_or_none()
            current_days = None
            if row is not None and row.get("retention_days") is not None:
                current_days = int(round(float(row["retention_days"])))
            if current_days == target_days:
                continue

            qualified = table_name if schema == "public" else f"{schema}.{table_name}"
            if row is not None:
                await session.execute(
                    text(
                        f"SELECT remove_retention_policy('{qualified}', if_exists => true);"
                    )
                )
            await session.execute(
                text(
                    f"SELECT add_retention_policy("
                    f"'{qualified}', drop_after => INTERVAL '{target_days} days'"
                    f");"
                )
            )
            changed.append(table_name)
            logger.info(
                "Retention policy reconciled: table=%s.%s from_days=%s to_days=%d",
                schema,
                table_name,
                current_days,
                target_days,
            )

    return changed


def _plain_table_prune_targets(settings) -> list[tuple[str, str, str, int]]:
    # (schema, table, ts_column, retention_days) for non-hypertables, which cannot
    # take TimescaleDB retention policies and are pruned by batched DELETE instead.
    indicator_days = int(getattr(settings, "retention_indicator_events_days", 365))
    staging_days = int(getattr(settings, "retention_staging_days", 90))
    return [
        # public indicator event streams
        ("public", "absorption_events", "timestamp", indicator_days),
        ("public", "sweep_events", "timestamp", indicator_days),
        ("public", "liquidity_dynamics", "timestamp", indicator_days),
        ("public", "liquidity_regimes", "timestamp", indicator_days),
        ("public", "liquidity_key_levels", "timestamp", indicator_days),
        ("public", "hedging_pressure", "timestamp", indicator_days),
        # booksmart_data calibration corpora (long) + operational streams
        ("booksmart_data", "signals", "generated_at", 730),
        ("booksmart_data", "level_reactions", "created_at", 730),
        ("booksmart_data", "signal_events", "ts", 730),
        ("booksmart_data", "oi_daily", "observation_date", 730),
        ("booksmart_data", "market_briefs", "generated_at", 365),
        ("booksmart_data", "brief_failures", "created_at", 90),
        ("booksmart_data", "flow_absorption_events", "ts", 365),
        ("booksmart_data", "uoa_alerts", "ts", 365),
        ("booksmart_data", "options_snapshots", "fetched_at", 365),
        ("booksmart_data", "ingest_loss_events", "ts", 180),
        # staging_* mirrors
        ("booksmart_data", "staging_signals", "generated_at", staging_days),
        ("booksmart_data", "staging_signal_attempts", "created_at", staging_days),
        ("booksmart_data", "staging_specialist_findings", "generated_at", staging_days),
        ("booksmart_data", "staging_fusion_panels", "generated_at", staging_days),
        ("booksmart_data", "staging_market_briefs", "generated_at", staging_days),
    ]


async def _prune_batched_delete(session, sql: str) -> int:
    """Run a LIMIT-batched write loop, returning the total rows affected."""
    from sqlalchemy import text

    total = 0
    while True:
        result = await session.execute(text(sql))
        affected = result.rowcount or 0
        total += affected
        if affected < _PRUNE_BATCH_LIMIT:
            break
    return total


async def prune_plain_tables(session_factory, settings) -> dict[str, int]:
    """Batched-DELETE retention for non-hypertable stores (weekly reconcile job).

    signal_attempts gets a two-stage treatment: strip the heavy context blob at
    the blob retention (default 180d), then delete whole rows at 365d.
    """
    blob_days = int(getattr(settings, "retention_attempt_blob_days", 180))
    counts: dict[str, int] = {}
    async with session_factory() as session:
        for schema, table, ts_column, days in _plain_table_prune_targets(settings):
            qualified = f"{schema}.{table}"
            removed = await _prune_batched_delete(
                session,
                f"DELETE FROM {qualified} WHERE ctid IN ("
                f"SELECT ctid FROM {qualified} "
                f"WHERE {ts_column} < now() - INTERVAL '{days} days' "
                f"LIMIT {_PRUNE_BATCH_LIMIT})",
            )
            if removed:
                counts[qualified] = removed

        # signal_attempts: strip context blob at blob_days, delete rows at 365d.
        stripped = await _prune_batched_delete(
            session,
            "UPDATE booksmart_data.signal_attempts "
            "SET context_payload = NULL, context_payload_size_bytes = NULL "
            "WHERE ctid IN (SELECT ctid FROM booksmart_data.signal_attempts "
            f"WHERE context_payload IS NOT NULL "
            f"AND created_at < now() - INTERVAL '{blob_days} days' "
            f"LIMIT {_PRUNE_BATCH_LIMIT})",
        )
        if stripped:
            counts["booksmart_data.signal_attempts:blob_strip"] = stripped
        deleted = await _prune_batched_delete(
            session,
            "DELETE FROM booksmart_data.signal_attempts WHERE ctid IN ("
            "SELECT ctid FROM booksmart_data.signal_attempts "
            "WHERE created_at < now() - INTERVAL '365 days' "
            f"LIMIT {_PRUNE_BATCH_LIMIT})",
        )
        if deleted:
            counts["booksmart_data.signal_attempts"] = deleted

    if counts:
        logger.info(
            "Plain-table prune removed rows: %s",
            ", ".join(f"{k}={v}" for k, v in counts.items()),
        )
    return counts


def _volume_profile_recovery_coverage(
    first_seeded_at: datetime | None,
    last_seeded_at: datetime | None,
    session_open: datetime | None,
    bars_seeded: int,
) -> dict[str, object]:
    # Kept stable for the warm-seeding tests and the planned recovery reuse.
    full_session = False
    if first_seeded_at is not None and session_open is not None:
        full_session = abs((first_seeded_at - session_open).total_seconds()) <= 60.0
    return {
        "start": first_seeded_at.isoformat() if first_seeded_at is not None else None,
        "end": last_seeded_at.isoformat() if last_seeded_at is not None else None,
        "full_session": full_session,
        "bars": bars_seeded,
    }


def _weekly_market_brief_due(now: datetime) -> bool:
    now_utc = now if now.tzinfo is not None else now.replace(tzinfo=timezone.utc)
    now_utc = now_utc.astimezone(timezone.utc)
    return now_utc.weekday() == 6 and now_utc.hour == 10


def _completed_trading_week_for_weekly_brief(now: datetime) -> tuple[date, date]:
    now_utc = now if now.tzinfo is not None else now.replace(tzinfo=timezone.utc)
    today = now_utc.astimezone(timezone.utc).date()
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=4)
    return week_start, week_end


def _weekly_brief_boundary_and_week(now: datetime) -> tuple[datetime, date, date]:
    """Return ``(boundary, week_start, week_end)`` for the most recent weekly slot.

    ``boundary`` is the latest Sunday 10:00 UTC at or before *now*; the trading
    week it recaps is the Monday–Friday immediately preceding that Sunday. Used
    by the weekly-brief catch-up to detect a slot that elapsed while the process
    was down.
    """
    now_utc = now if now.tzinfo is not None else now.replace(tzinfo=timezone.utc)
    now_utc = now_utc.astimezone(timezone.utc)
    days_since_sunday = (now_utc.weekday() - 6) % 7  # Sunday -> 0
    sunday = now_utc.date() - timedelta(days=days_since_sunday)
    boundary = datetime.combine(sunday, time(10, 0), tzinfo=timezone.utc)
    if now_utc < boundary:
        boundary -= timedelta(days=7)
        sunday -= timedelta(days=7)
    week_end = sunday - timedelta(days=2)  # Friday before the Sunday slot
    week_start = week_end - timedelta(days=4)  # Monday
    return boundary, week_start, week_end


def _weekly_brief_catch_up_cooldown_until(
    now: datetime,
    cooldown: timedelta = _WEEKLY_BRIEF_CATCH_UP_FAILURE_COOLDOWN,
) -> datetime:
    now_utc = now if now.tzinfo is not None else now.replace(tzinfo=timezone.utc)
    return now_utc.astimezone(timezone.utc) + cooldown


def _weekly_brief_catch_up_is_cooling_down(
    now: datetime,
    cooldown_until: datetime | None,
) -> bool:
    if cooldown_until is None:
        return False
    now_utc = now if now.tzinfo is not None else now.replace(tzinfo=timezone.utc)
    return now_utc.astimezone(timezone.utc) < cooldown_until.astimezone(timezone.utc)


def _missing_ai_role_providers(
    role_providers: dict[str, str],
    registered_providers: Iterable[str],
) -> list[tuple[str, str]]:
    registered = set(registered_providers)
    return [
        (role_name, provider_name)
        for role_name, provider_name in role_providers.items()
        if provider_name and provider_name not in registered
    ]


def _as_utc(dt: datetime) -> datetime:
    """Treat a naive datetime (e.g. a SQLite-stored ``generated_at``, which has
    no tzinfo) as UTC so it can be compared against tz-aware datetimes."""
    return dt.replace(tzinfo=timezone.utc) if dt.tzinfo is None else dt


def _event_predates_capture_boundary(event: object, started_at: datetime | None) -> bool:
    if started_at is None:
        return False

    event_ts = getattr(event, "exchange_timestamp", None) or getattr(event, "timestamp", None)
    if not isinstance(event_ts, datetime):
        return False

    boundary_utc = _as_utc(started_at).astimezone(timezone.utc)
    return _as_utc(event_ts).astimezone(timezone.utc) < boundary_utc


def register_indicator_output_handlers(
    event_bus,
    *,
    batch_writer,
    bot,
    market_data_allowed,
    level_reaction_monitor,
    uoa_signal_provider,
) -> None:
    from .core import runtime_flags
    from .core.models import (
        absorption_event_to_row_dict,
        delta_update_to_metric_rows,
        delta_update_to_session_cvd_row_dict,
        hedging_pressure_update_to_row_dict,
        large_trade_alert_to_row_dict,
        large_trade_followthrough_to_row_dict,
        liquidity_key_level_event_to_row_dict,
        liquidity_marker_event_to_row_dict,
        liquidity_refill_event_to_row_dict,
        liquidity_regime_event_to_row_dict,
        svi_alert_to_row_dict,
        svi_update_to_row_dict,
        sweep_event_to_row_dict,
        uoa_event_to_row_dict,
    )
    from .core.types import (
        AbsorptionEvent,
        DeltaUpdate,
        FlowAbsorptionEvent,
        HedgingPressureUpdate,
        LiquidityKeyLevelEvent,
        LiquidityMarkerEvent,
        LiquidityRefillEvent,
        LiquidityRegimeEvent,
        SignalUpdated,
        SVIAlert,
        SVIUpdate,
        SweepEvent,
    )
    from .indicators.large_trades import LargeTradeAlert, LargeTradeFollowThroughAlert
    from .options.uoa import UOAEvent
    from .telegram.formatters import (
        format_absorption,
        format_flow_absorption,
        format_large_trade_alert,
        format_large_trade_followthrough,
        format_liquidity_marker_event,
        format_svi_alert,
        format_sweep,
        format_uoa_alert,
    )

    async def on_svi_alert(event: SVIAlert):
        if runtime_flags.SEEDING_ACTIVE:
            return
        if not market_data_allowed():
            return
        await bot.broadcast_svi_alert(format_svi_alert(event))

    async def on_large_trade_alert(event: LargeTradeAlert):
        if runtime_flags.SEEDING_ACTIVE:
            return
        if not market_data_allowed():
            return
        await bot.broadcast_large_trade(format_large_trade_alert(event))

    async def on_large_trade_followthrough(event: LargeTradeFollowThroughAlert):
        if runtime_flags.SEEDING_ACTIVE:
            return
        if not market_data_allowed():
            return
        await bot.broadcast_large_trade(format_large_trade_followthrough(event))

    async def on_liquidity_marker(event: LiquidityMarkerEvent):
        if runtime_flags.SEEDING_ACTIVE:
            return
        if not market_data_allowed():
            return
        if level_reaction_monitor is not None:
            level_reaction_monitor.on_marker(event)
        await bot.broadcast_liquidity_marker(format_liquidity_marker_event(event))

    async def on_absorption(event: AbsorptionEvent):
        if runtime_flags.SEEDING_ACTIVE:
            return
        if not market_data_allowed(event.timestamp):
            return
        if level_reaction_monitor is not None:
            level_reaction_monitor.on_absorption(event)
        await bot.broadcast_absorption(format_absorption(event))

    async def on_sweep(event: SweepEvent):
        if runtime_flags.SEEDING_ACTIVE:
            return
        if not market_data_allowed(event.timestamp):
            return
        if level_reaction_monitor is not None:
            level_reaction_monitor.on_sweep(event)
        await bot.broadcast_sweep(format_sweep(event))

    async def on_flow_absorption(event: FlowAbsorptionEvent):
        if runtime_flags.SEEDING_ACTIVE:
            return
        if not market_data_allowed(event.timestamp):
            return
        await bot.broadcast_absorption(format_flow_absorption(event))

    async def on_uoa_alert(alert):
        if runtime_flags.SEEDING_ACTIVE:
            return
        if not market_data_allowed():
            return
        if batch_writer is not None:
            batch_writer.add(
                "uoa_alerts",
                {
                    "ts": alert.timestamp,
                    "symbol": alert.symbol,
                    "underlying": alert.underlying,
                    "signal_type": alert.signal_type.value,
                    "severity": alert.severity.value,
                    "headline": alert.headline,
                    "details": alert.details,
                    "directional_bias": alert.directional_bias,
                    "conviction_weight": alert.conviction_weight,
                },
            )
        await bot.broadcast_uoa(format_uoa_alert(alert))

    async def _persist_liquidity_marker(event: LiquidityMarkerEvent):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add(
            "liquidity_dynamics",
            liquidity_marker_event_to_row_dict(event),
        )

    async def _persist_liquidity_refill(event: LiquidityRefillEvent):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add(
            "refill_episodes",
            liquidity_refill_event_to_row_dict(event),
        )

    async def _persist_liquidity_key_level(event: LiquidityKeyLevelEvent):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add(
            "liquidity_key_levels",
            liquidity_key_level_event_to_row_dict(event),
        )

    async def _persist_liquidity_regime(event: LiquidityRegimeEvent):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add(
            "liquidity_regimes",
            liquidity_regime_event_to_row_dict(event),
        )

    async def _persist_hedging(event: HedgingPressureUpdate):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add(
            "hedging_pressure",
            hedging_pressure_update_to_row_dict(event),
        )

    async def _persist_uoa(event: UOAEvent):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add("uoa_events", uoa_event_to_row_dict(event))

    async def _persist_large_trade_alert(event: LargeTradeAlert):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add(
            "large_trade_alerts",
            large_trade_alert_to_row_dict(event),
        )

    async def _persist_large_trade_followthrough(event: LargeTradeFollowThroughAlert):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add(
            "large_trade_followthroughs",
            large_trade_followthrough_to_row_dict(event),
        )

    async def _persist_svi_alert(event: SVIAlert):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add("svi_alerts", svi_alert_to_row_dict(event))

    async def _persist_absorption(event: AbsorptionEvent):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add("absorption_events", absorption_event_to_row_dict(event))

    async def _persist_sweep(event: SweepEvent):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add("sweep_events", sweep_event_to_row_dict(event))

    async def _persist_svi_update(event: SVIUpdate):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add("svi_metrics", svi_update_to_row_dict(event))

    async def _persist_delta_update(event: DeltaUpdate):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        for row in delta_update_to_metric_rows(event):
            batch_writer.add("delta_metrics", row)
        batch_writer.add(
            "session_cvd",
            delta_update_to_session_cvd_row_dict(event),
        )

    async def _persist_signal_event(event: SignalUpdated):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add(
            "signal_events",
            {
                "ts": event.timestamp,
                "signal_id": event.signal_id,
                "update_type": event.update_type,
                "target_index": event.target_index,
                "instrument": event.instrument,
                "signal_type": event.signal_type,
                "confidence": event.confidence,
            },
        )

    async def _persist_flow_absorption(event: FlowAbsorptionEvent):
        if runtime_flags.SEEDING_ACTIVE or batch_writer is None:
            return
        batch_writer.add(
            "flow_absorption_events",
            {
                "ts": event.timestamp,
                "instrument": event.instrument,
                "detection_method": event.detection_method,
                "timeframe": event.timeframe,
                "window_seconds": event.window_seconds,
                "side": event.side.value,
                "returns_points": event.returns_points,
                "directional_return_points": event.directional_return_points,
                "returns_floor_points": event.returns_floor_points,
                "delta": event.delta,
                "delta_threshold": event.delta_threshold,
                "ft_volume_total": event.ft_volume_total,
                "originating_trade_id": event.originating_trade_id,
                "signal_horizon": event.signal_horizon.value,
            },
        )

    event_bus.subscribe(HedgingPressureUpdate, _persist_hedging)
    event_bus.subscribe(SVIAlert, on_svi_alert)
    event_bus.subscribe(SVIAlert, _persist_svi_alert)
    event_bus.subscribe(LargeTradeAlert, on_large_trade_alert)
    event_bus.subscribe(LargeTradeAlert, _persist_large_trade_alert)
    event_bus.subscribe(LargeTradeFollowThroughAlert, on_large_trade_followthrough)
    event_bus.subscribe(
        LargeTradeFollowThroughAlert,
        _persist_large_trade_followthrough,
    )
    event_bus.subscribe(LiquidityMarkerEvent, on_liquidity_marker)
    event_bus.subscribe(LiquidityMarkerEvent, _persist_liquidity_marker)
    # D358. Persist only: no Telegram handler, because the operator ruled that
    # loading never emits on its own.
    event_bus.subscribe(LiquidityRefillEvent, _persist_liquidity_refill)
    event_bus.subscribe(LiquidityKeyLevelEvent, _persist_liquidity_key_level)
    event_bus.subscribe(LiquidityRegimeEvent, _persist_liquidity_regime)
    event_bus.subscribe(AbsorptionEvent, on_absorption)
    event_bus.subscribe(AbsorptionEvent, _persist_absorption)
    event_bus.subscribe(SweepEvent, on_sweep)
    event_bus.subscribe(SweepEvent, _persist_sweep)
    event_bus.subscribe(UOAEvent, _persist_uoa)
    event_bus.subscribe(SVIUpdate, _persist_svi_update)
    event_bus.subscribe(DeltaUpdate, _persist_delta_update)
    event_bus.subscribe(SignalUpdated, _persist_signal_event)
    event_bus.subscribe(FlowAbsorptionEvent, on_flow_absorption)
    event_bus.subscribe(FlowAbsorptionEvent, _persist_flow_absorption)

    if uoa_signal_provider is not None:
        uoa_signal_provider.on_alert(
            lambda alert: asyncio.create_task(on_uoa_alert(alert))
        )


def _resolve_options_analytics_label(
    current_symbol: str,
    effective_options_provider: str,
    rithmic_underlying: str,
    options_spec: object | None,
) -> str:
    """Resolve the options-analytics instrument label (council #6, WP10 A2).

    A blank ``OPTIONS_SYMBOL`` env (shipped in ``.env.example``) resolves to
    ``""`` via pydantic, and that is also the field default, so ``""`` means
    "use the product default" and relabels to the real underlying: the rithmic
    arm uses the configured underlying (GC), the CBOE arm (ES/NQ) uses the spec
    ``underlying_symbol``. An explicit ``OPTIONS_SYMBOL`` is left untouched.
    """
    if not current_symbol:
        if effective_options_provider == "rithmic":
            return rithmic_underlying
        if effective_options_provider == "cboe" and options_spec is not None:
            return options_spec.underlying_symbol
    return current_symbol


_ARM_ALLOWED_PROVIDERS = {"rithmic": ("rithmic",), "cboe": ("cboe",)}


def _resolve_options_provider(
    arm_source: str | None,
    env_provider: str,
    product_id: str,
) -> str:
    """Resolve the effective options provider from the product arm and env.

    The provider DEFAULTS from the active product's options arm
    (``RithmicOptionsSpec`` -> rithmic, ``CboeIndexOptionsSpec`` -> cboe), so
    ES/NQ build the CBOE analytics feed without an env edit (the pre-fix default
    was always rithmic, so ES/NQ silently ran the GC Rithmic feed).
    ``OPTIONS_PROVIDER`` still overrides, but a value incompatible with the
    product arm is rejected loudly at boot rather than resolving to a feed the
    product cannot use.
    """
    if not env_provider:
        return arm_source or "rithmic"
    allowed = _ARM_ALLOWED_PROVIDERS.get(arm_source, ())
    if arm_source is not None and env_provider not in allowed:
        raise ValueError(
            f"OPTIONS_PROVIDER={env_provider!r} is incompatible with the active "
            f"product {product_id!r} options arm ({arm_source}); "
            f"allowed for this arm: {list(allowed)}. Leave OPTIONS_PROVIDER "
            f"unset to use the product default."
        )
    return env_provider


def _require_postgres_for_recorder(settings, *, postgres_ready: bool) -> None:
    """Refuse the boot rather than run tape-blind, superseding D220's fallback.

    D220 sized ``wait_for_postgres`` at 60 s and chose to carry on when the wait
    lost, so that "a genuinely dead database delays the degraded boot by a
    minute rather than blocking it". The 2026-08-19 outage is what that costs.
    The wait lost by a few seconds after an auto-heal restart, ``postgres_ready``
    stayed False for the life of the process because nothing re-probes it,
    ``_build_recorder_stack`` below returned an empty stack, and the roughly
    twenty-five ``batch_writer is None`` gates downstream then dropped the whole
    tape for 24 hours in silence, on all three products, while every health
    signal stayed green. Full record in
    ``docs/tape-persistence-outage-2026-08-19.md``.

    So the ceiling ends the process instead. ``restart: unless-stopped`` is
    already a retry loop with exponential backoff, which is the recovery this
    would otherwise have to build, and a container restarting is something an
    operator can see. The trade is deliberate and it is not free: this turns
    invisible data loss into visible total outage, and the live delivery path
    goes down with it.

    The condition is the recorder stack's own, minus ``postgres_ready``, so a
    synthetic run and a deliberately disabled recorder both still boot.
    """
    from .config import FeedMode

    heatmap_store_enabled = bool(getattr(settings, "heatmap_store_enabled", False))
    wants_recorder = settings.feed_mode == FeedMode.NATS and (
        settings.recorder_enabled or heatmap_store_enabled
    )
    if postgres_ready or not wants_recorder:
        return

    raise RuntimeError(
        "Refusing to start the recorder with no database. "
        "postgres_ready=False after wait_for_postgres, "
        f"feed_mode={settings.feed_mode}, "
        f"recorder_enabled={settings.recorder_enabled}, "
        f"heatmap_store_enabled={heatmap_store_enabled}. "
        "Booting on would drop the entire tape silently, which is the "
        "2026-08-19 outage (docs/tape-persistence-outage-2026-08-19.md). "
        "Postgres is most likely still in crash recovery; the container "
        "restart policy will retry."
    )


class _RecorderStack(NamedTuple):
    """One ``BatchWriter``, three names, plus what hangs off it (A-D28).

    ``writer`` owns the LIFECYCLE: the task, its done-callback, the shutdown
    and the ``MonitoringService`` argument all key on this name and never on a
    flag. ``batch_writer`` stays bound to ``recorder_enabled`` because roughly
    twenty-five ``batch_writer is None`` gates downstream read it as the DATA
    path's switch (A-D18). ``heatmap_writer`` is the same object again under
    the column store's own flag, so both modes share one queue and one flush
    loop rather than racing two writers at the same tables.
    """

    writer: object | None
    batch_writer: object | None
    heatmap_writer: object | None
    coverage_tracker: object | None
    capture_recorder: object | None


def _build_recorder_stack(
    settings,
    product_spec,
    options_settings,
    nats_config,
    session_factory,
    *,
    postgres_ready: bool,
) -> _RecorderStack:
    """Build the writer and the recorder-only parts that sit on top of it."""
    from .config import FeedMode

    heatmap_store_enabled = bool(getattr(settings, "heatmap_store_enabled", False))
    if not heatmap_store_enabled:
        # A-D20: the disabled store names its own flag, once, rather than
        # leaving an empty table to be explained later.
        logger.warning(
            "heatmap.store_disabled: no column frame will be persisted; set "
            "heatmap_store_enabled (HEATMAP_STORE_ENABLED) to turn it on"
        )

    if not (
        postgres_ready
        and settings.feed_mode == FeedMode.NATS
        and (settings.recorder_enabled or heatmap_store_enabled)
    ):
        if heatmap_store_enabled:
            # m9's other arm, and the one step 5's operator actually meets:
            # the flag is ON and the table still fills with nothing, because
            # one of the two transitive conditions failed. Without this the
            # only signal is silence, and silence is what m9 exists to stop.
            logger.warning(
                "heatmap.store_inert: heatmap_store_enabled is set but no "
                "column frame will be persisted (postgres_ready=%s, feed_mode=%s)",
                postgres_ready,
                settings.feed_mode,
            )
        return _RecorderStack(None, None, None, None, None)

    from .recorder import BatchWriter, CaptureRecorder, CoverageTracker

    writer = BatchWriter(session_factory, settings)
    batch_writer = writer if settings.recorder_enabled else None
    heatmap_writer = writer if heatmap_store_enabled else None

    coverage_tracker = None
    capture_recorder = None
    if settings.recorder_enabled:
        assert nats_config is not None
        coverage_tracker = CoverageTracker(writer)
        # Option-symbol grammar for the capture parse-gate (WP7b): the Rithmic
        # arm carries its own symbology; the CBOE arm carries the CME UOA
        # symbology on ``uoa_source``. ``None`` (analytics-only / no options)
        # binds the GC default in the recorder — byte-identical for GC.
        _opt_spec = product_spec.options
        _rec_uoa_spec = getattr(_opt_spec, "uoa_source", None) or _opt_spec
        _rec_symbology = getattr(_rec_uoa_spec, "symbology", None)
        capture_recorder = CaptureRecorder(
            writer,
            nats_config.url,
            mbp_sample_seconds=settings.recorder_mbp_sample_seconds,
            mbp_enabled=settings.recorder_mbp_enabled,
            # B2: stamp options rows from the ACTIVE spec's UOA source (ES/NQ);
            # GC's spec underlying equals the env default — byte-identical. The
            # env setting stays the fallback for no-options products.
            options_underlying=(
                getattr(_rec_uoa_spec, "underlying", "") or options_settings.rithmic_underlying
            ),
            # E2: exchange-scope the recorder's options wildcard (GC → COMEX,
            # ES/NQ → CME); blank (no options spec) keeps the legacy wildcard.
            options_exchange=getattr(_rec_uoa_spec, "exchange", "") or "",
            instrument_exchange=product_spec.exchange,
            instrument_root=product_spec.root_symbol,
            coverage_tracker=coverage_tracker,
            symbology=_rec_symbology,
        )
        logger.info("Live capture recorder configured")

    return _RecorderStack(
        writer, batch_writer, heatmap_writer, coverage_tracker, capture_recorder
    )


def _start_writer_task(writer, done_callback):
    """A-D28 sites 1 and 2. ``flush_once`` is only ever called from ``run()``."""
    if writer is None:
        return None
    task = asyncio.create_task(writer.run())
    if done_callback is not None:
        task.add_done_callback(done_callback)
    return task


async def _stop_writer(writer, writer_task) -> None:
    """A-D28 site 3. ``stop()`` only sets a flag, so the loop must be awaited."""
    if writer is None:
        return
    writer.stop()
    if writer_task is None:
        return
    try:
        await asyncio.wait_for(writer_task, timeout=5.0)
    except asyncio.TimeoutError:
        writer_task.cancel()
    except asyncio.CancelledError:
        pass


async def _stop_sampler(sampler_task) -> None:
    """A-D32. Stop the producer before the writer's final flush, and bound it.

    The bound is ``asyncio.wait``, not the ``asyncio.wait_for`` the plan's
    snippet writes, and the difference is G8-1: on timeout ``wait_for`` cancels
    the inner task and then AWAITS it, so around a coroutine that swallows
    ``CancelledError`` it is not a bound at all and shutdown hangs forever.
    ``wait`` returns at the timeout whatever the task does.

    The first branch is the one a bare ``except CancelledError`` misses: a
    sampler that had ALREADY failed. ``.cancel()`` on a done task is a no-op
    and the stored exception would otherwise leave the caller's ``finally``
    before the writer flushes, losing the whole queue rather than one row.
    """
    if sampler_task is None:
        return
    sampler_task.cancel()
    done, _pending = await asyncio.wait({sampler_task}, timeout=5.0)
    if not done:
        logger.warning("heatmap.sampler_shutdown_timeout")
        return
    if sampler_task.cancelled():
        return
    exc = sampler_task.exception()
    if exc is not None:
        logger.warning("heatmap.sampler_shutdown_failed", exc_info=exc)


def _heatmap_emit(writer, instrument: str):
    """Return the sampler's ``emit(frame, ts_ms, tier)`` for one instrument.

    Only the 40-byte header is decoded. The alternative reads the same two
    counters by walking up to 1024 payload entries, 1.332 times a second: the
    five tier periods are (1, 4, 16, 64, 256) seconds and every tier emits on
    its own, so the rate is their reciprocals summed.
    """
    from .heatmap.column import ROW_COUNT, decode_header

    def emit(frame: bytes, ts_ms: int, tier: int) -> None:
        header = decode_header(frame)
        writer.add(
            "heatmap_columns",
            {
                "ts": datetime.fromtimestamp(ts_ms / 1000.0, tz=timezone.utc),
                "instrument": instrument,
                "tier": tier,
                "band_ticks": ROW_COUNT,
                "level_count": header.level_count,
                "dropped": header.dropped,
                "frame": frame,
            },
        )

    return emit


def _start_column_sampler(
    *,
    order_book,
    product_spec,
    heatmap_writer,
    settings=None,
    ws_server=None,
    feed=None,
    done_callback=None,
):
    """A-D32's fifth lifecycle site, started beside the writer's own task.

    Not in the construction block: ``ColumnSampler`` needs ``order_book``,
    which is bound thirty-eight lines later, and the done-callback needs
    ``log_background_task_exception``, which is nested inside ``main()``.

    The callback is a PARAMETER, and attaching it here rather than at the call
    site is the whole reason this signature changed. ``_start_writer_task``
    already worked this way, which is why its callback could be pinned by
    driving it; this helper used to return a bare task and leave the attach to
    ``main()``, so the only thing a test could reach was the text of a line.
    That asymmetry is what let three separate mutations at the call site
    survive the entire suite, including discarding the handle, which is the
    exact shape A-D32 forbids by name.
    """
    # D345's two settings. The store arm and the live arm turn on separately,
    # so neither implies the other and the sampler starts for either.
    interval_ms = int(getattr(settings, "heatmap_sample_interval_ms", 1000))
    live_enabled = bool(getattr(settings, "heatmap_live_enabled", False))

    if heatmap_writer is None and not live_enabled:
        return None

    from .core.active_instrument import get_active_instrument_provider
    from .heatmap.divergence import BboDivergenceMonitor
    from .heatmap.sampler import ColumnSampler

    # D21 mechanism 3, on the ruled dwell of 100 ms. It rides the sampler's
    # extra_flags seam rather than owning a task, because it needs the same
    # book at the same instant and the sampler is already there.
    #
    # Read defensively for the reason _book_reseed_drop_counts gives: only
    # NatsFeed carries M8's counters, and synthetic and replay have no queue to
    # overflow, so they simply never suppress.
    monitor = BboDivergenceMonitor(
        order_book,
        drop_counts=getattr(feed, "get_drop_counts", None),
    )
    # Re-review opus F3. N1/N2's guard is right and was landing in the wrong
    # place. The interval arrives from an env file, so a typo is one character,
    # and the raise escaped this helper into main() at a point BEFORE
    # ws_server.start(), scheduler.start() and the replay seed: a mistyped
    # heatmap cadence cost the product rather than the heatmap, and under
    # restart: unless-stopped it crash-loops instead of failing once.
    #
    # Contained HERE and not at the call site, which is where the review asked
    # for it. The call site is inside main(), a function of some six thousand
    # lines that no test can call, so a guard there is unpinnable and an
    # unpinnable guard rots. This helper already owns the whole "the heatmap
    # does not start" decision and already returns None for it thirty lines up,
    # _stop_sampler already accepts None, and here it can be driven directly.
    # capture_recorder is still the shape: log, degrade, carry on.
    try:
        sampler = ColumnSampler(
            order_book,
            product_spec.tick_size,
            interval_ms=interval_ms,
            extra_flags=monitor.check,
        )
    except Exception:
        # exc_info and not just the message, because contained is not silent:
        # a heatmap that quietly does not exist looks exactly like one that was
        # switched off, and that is the harder of the two to diagnose.
        logger.exception("heatmap_sampler.startup_failed")
        return None
    provider = get_active_instrument_provider()

    emit = None
    if heatmap_writer is not None:

        def emit(frame: bytes, ts_ms: int, tier: int) -> None:
            # Resolved per frame, not captured once: the contract rolls under a
            # process that runs for weeks, and a frozen symbol would keep
            # stamping rows with the expired contract after the book had moved.
            _heatmap_emit(heatmap_writer, provider.get_symbol())(frame, ts_ms, tier)

    # D23, at the flag AND at the loop. This used to gate only the flag, and
    # said so: "one sampler serves both paths, so the book walk happens either
    # way and the only work left to skip is the per-client fan-out". That is
    # what made the plan's deploy-order argument false, because it calls a
    # Python image with no subscriber inert, and at 50 ms the walk was twenty a
    # second buying zero delivered frames. Council blocker B2.
    live = None
    live_wanted = None
    if live_enabled and ws_server is not None:
        live = ws_server.broadcast_heat_column
        live_wanted = ws_server.has_heat_subscribers

    task = asyncio.create_task(sampler.run(emit, live=live, live_wanted=live_wanted))
    if done_callback is not None:
        task.add_done_callback(done_callback)
    return task


def _start_book_reseed(
    *,
    feed,
    order_book,
    settings,
    product_spec,
    symbol,
    drain_live,
    drop_counts=None,
    done_callback=None,
):
    """C3's re-seed lever, started once per market connect.

    Module level rather than inside ``connect_market_feeds`` for the reason
    ``_start_column_sampler`` above records: a helper that returns a bare task
    and leaves the attach to its caller puts the whole binding out of a test's
    reach, and three call-site mutations survived the entire suite that way.
    So this owns ``create_task`` and the callback attach, and every argument is
    reachable by driving it.

    The transport guard is here and the operator's off switch is NOT. The
    bridge is the only thing that can cycle a Rithmic subscription, so
    synthetic and replay have nothing to ask; ``book_reseed_enabled`` is passed
    through instead, because the coroutine owns that early return and a helper
    that resolved the flag itself would leave it looking wired while inert.
    """
    from .config import FeedMode
    from .feeds import book_reseed

    if settings.feed_mode != FeedMode.NATS:
        return None
    nats_client = getattr(feed, "nats_client", None)
    if not nats_client:
        return None

    task = asyncio.create_task(
        book_reseed.ensure_book_seeded(
            nats_client,
            order_book,
            symbol,
            product_spec.exchange,
            drain_live=drain_live,
            wait_s=settings.book_reseed_wait_seconds,
            timeout_s=settings.book_reseed_timeout_seconds,
            delay_ms=settings.book_reseed_delay_ms,
            enabled=settings.book_reseed_enabled,
            tick_size=product_spec.tick_size,
            drop_counts=drop_counts,
        )
    )
    if done_callback is not None:
        task.add_done_callback(done_callback)
    return task


async def main() -> None:
    """Main entry point — initialises all components and runs the event loop."""

    # Load .env
    load_dotenv()

    # ── 1. Logging ──────────────────────────────────────────────────────────
    from .core.logging import setup_logging

    setup_logging(
        level=os.getenv("LOG_LEVEL", "INFO"),
        fmt=os.getenv("LOG_FORMAT", "json"),
        log_dir=os.path.join(os.getenv("DATA_ROOT", "data"), "logs"),
    )
    logger.info("Starting BookSmart v%s", "0.1.0")

    # ── 2. Config ───────────────────────────────────────────────────────────
    from .config import (
        FeedMode,
        load_ai_config,
        load_config,
        load_large_trade_config,
        load_options_config,
        load_telegram_config,
    )

    settings = load_config()
    ai_config = load_ai_config()
    tg_config = load_telegram_config()

    # ── 2b. Session profile → product spec + analysis template ──────────────
    # Resolve the SessionProfile named by BOOKSMART_PROFILE (REQUIRED — Δ4; no
    # implicit-GC boot path). The profile selects the product (→ ProductSpec) and
    # the analysis template file, and carries the Telegram delivery map + runtime
    # mode. Load + apply the template BEFORE constructing any config-consuming
    # component. Precedence everywhere: env > template > default.
    from .products import (
        CboeIndexOptionsSpec,
        get_product,
        load_profile_from_env,
        resolve_delivery_threads,
    )
    from .products.profiles import resolve_path
    from .products.templates import apply_template, load_template

    profile = load_profile_from_env()
    instance = profile.instance
    product_spec = get_product(instance.product)
    analysis_template = load_template(resolve_path(instance.template))
    apply_template(analysis_template, logger=logger)
    # Fold the product's market vocabulary into the brief-quality guard (pack §2.3).
    if product_spec.prose is not None:
        from .ai.output_quality import register_market_vocab

        register_market_vocab(product_spec.prose.vocab_tokens)
    delivery_threads = resolve_delivery_threads(instance.delivery)

    # Active market hours bound ONCE from the profile product (council #7). Every
    # in-loop open/closure gate below uses this instead of a per-closure GC import,
    # so ES/NQ honour their own session (incl. the ES 16:15-16:30 halt via
    # extra_breaks). For GC it resolves to the same spec, so the
    # is_open/get_closure_reason results are byte-identical.
    active_market_hours = product_spec.market_hours

    # Cross-market sibling context (WP7d) — built only when the profile enables
    # features.cross_context (ES↔NQ) AND the sibling product is registered. GC
    # carries no cross_context ⇒ binding stays None ⇒ the brief is byte-identical.
    # A misconfigured/absent sibling degrades to None (bulkhead: context lost, not
    # boot) rather than crashing startup.
    cross_context_binding = None
    _cc_siblings = instance.features.cross_context
    if _cc_siblings:
        from .ai.cross_context import (
            CROSS_CONTEXT_STALENESS_DEFAULT,
            CrossContextBinding,
        )

        sibling_id = _cc_siblings[0]
        try:
            sibling_spec = get_product(sibling_id)
        except KeyError:
            logger.warning(
                "cross_context sibling %r is not a registered product; "
                "cross-market context disabled",
                sibling_id,
            )
        else:
            _cc_tmpl = analysis_template.cross_context
            staleness = (
                _cc_tmpl.staleness_minutes
                if _cc_tmpl is not None and _cc_tmpl.staleness_minutes is not None
                else CROSS_CONTEXT_STALENESS_DEFAULT
            )
            cross_context_binding = CrossContextBinding(
                active_spec=product_spec,
                sibling_spec=sibling_spec,
                staleness_minutes=staleness,
            )
            logger.info(
                "Cross-market context enabled: sibling=%s (staleness=%dm)",
                sibling_spec.root_symbol,
                staleness,
            )

    _ai_tmpl = analysis_template.ai
    brief_title = (_ai_tmpl.brief_title if _ai_tmpl else None) or "GOLD MARKET BRIEF"
    daily_brief_title = (_ai_tmpl.daily_brief_title if _ai_tmpl else None) or "GOLD DAILY BRIEF"
    logger.info(
        "Session profile loaded: %s (product=%s, instance=%s, mode=%s, template=%s)",
        (profile.meta or {}).get("id", "?"),
        product_spec.product_id,
        instance.instance_id,
        instance.mode,
        (analysis_template.meta or {}).get("id", "?"),
    )

    large_trade_config = load_large_trade_config(analysis_template)
    options_settings = load_options_config()
    nats_config = None
    if settings.feed_mode == FeedMode.NATS:
        from .feeds.nats_feed import NatsFeedConfig

        nats_config = NatsFeedConfig()

    # ── 3. Database ─────────────────────────────────────────────────────────
    from .core.booksmart_data import init_booksmart_data
    from .core.database import init_postgres, wait_for_postgres

    postgres_ready = False
    try:
        await init_postgres(settings.database_url)
        # The engine is lazy, so it proves nothing on its own. An auto-heal
        # restart starts this process alongside Postgres rather than after it,
        # because the daemon's restart policy ignores compose `depends_on`.
        postgres_ready = await wait_for_postgres()
        if postgres_ready:
            logger.info("PostgreSQL connected")
        else:
            logger.warning(
                "PostgreSQL did not become ready, running without database"
            )
    except Exception:
        logger.warning("PostgreSQL not available — running without database")

    # Placed here rather than at the construction site 30 lines down, because
    # the decision belongs to the readiness check it reads. Everything above is
    # still allowed to degrade; what is not allowed is reaching the recorder
    # with the flag false. See the guard's docstring for what that cost.
    _require_postgres_for_recorder(settings, postgres_ready=postgres_ready)

    try:
        await init_booksmart_data(settings.database_url)
        logger.info("booksmart_data store ready")
    except Exception:
        logger.warning(
            "booksmart_data store not available — app-state persistence degraded"
        )

    from .core.database import get_pg_session
    from .indicators.volume_profile import analytics as vp_analytics
    from .indicators.volume_profile.repository import VolumeProfileRepository

    volume_profile_repo = VolumeProfileRepository(session_factory=get_pg_session)

    _recorder_stack = _build_recorder_stack(
        settings,
        product_spec,
        options_settings,
        nats_config,
        get_pg_session,
        postgres_ready=postgres_ready,
    )
    # Unpacked into the names the rest of this function already uses, so the
    # data path's ~25 ``batch_writer is None`` gates are untouched (A-D18).
    writer = _recorder_stack.writer
    batch_writer = _recorder_stack.batch_writer
    heatmap_writer = _recorder_stack.heatmap_writer
    coverage_tracker = _recorder_stack.coverage_tracker
    capture_recorder = _recorder_stack.capture_recorder
    sampler_task = None

    # ── 4. Event bus ────────────────────────────────────────────────────────
    from .core.event_bus import EventBus

    event_bus = EventBus()
    logger.info("Event bus ready")

    # ── 4b. WebSocket server ───────────────────────────────────────────────
    from .feeds.rithmic.order_book import OrderBook

    order_book = OrderBook()
    logger.info("Shared order book ready")

    ws_server = None
    options_status: tuple[bool, str] = (False, "Options feed disabled")

    def _set_options_status(connected: bool, message: str) -> None:
        nonlocal options_status, ws_server
        status = (connected, message)
        if status != options_status:
            options_status = status
            logger.info(
                "Options status updated: connected=%s message=%s",
                connected,
                message,
            )
        else:
            options_status = status
        _sync_ws_options_status(ws_server, options_status)

    from .feeds.base import BaseFeed

    # Shared order book used by all indicators. For Rithmic, we pass this
    # into the feed so both the feed's MBOHandler and main.py share ONE
    # instance (avoiding double-processing).

    feed: BaseFeed
    if settings.feed_mode == FeedMode.SYNTHETIC:
        from .feeds.simulator.synthetic_feed import SyntheticFeed

        feed = SyntheticFeed()
        logger.info("Using SYNTHETIC feed")
    elif settings.feed_mode == FeedMode.REPLAY:
        from .feeds.simulator.replay_feed import ReplayFeed

        feed = ReplayFeed(
            settings.replay_file,
            speed=settings.replay_speed,
            loop=settings.replay_loop,
        )
        logger.info(
            "Using REPLAY feed: %s (speed=%.1fx, loop=%s)",
            settings.replay_file,
            settings.replay_speed,
            settings.replay_loop,
        )
    else:
        from .feeds.nats_feed import NatsFeed

        assert nats_config is not None
        feed = NatsFeed(nats_config, event_bus, order_book=order_book)
        logger.info("Using NATS feed (via rithmic-bridge sidecar)")

    # ── 5b. Active Instrument Provider ────────────────────────────────────────
    from .core.active_instrument import (
        ActiveInstrumentProvider,
        set_active_instrument_provider,
    )
    from .feeds.nats_feed import NatsFeed

    # Bind the provider to the profile-resolved active product (root/exchange/
    # calendar from product_spec), and register it as the process singleton so every
    # module-level get_active_product consumer resolves the SAME product. A
    # RITHMIC_ROOT_SYMBOL that disagrees with the profile is rejected here (loud).
    instrument_provider = ActiveInstrumentProvider.from_active_spec(product_spec)
    set_active_instrument_provider(instrument_provider)

    # Narrow the capture recorder from its product root to the active contract
    # (operator ruling 2026-08-14, docs/heatmap-feasibility.md §66.5). The root
    # filter alone admits every month sharing the root, which put 289,141 ESZ6 and
    # NQZ6 rows into public.trades and public.bbo_quotes on 2026-08-12. Injected
    # rather than passed at construction because the recorder is built above, before
    # this provider exists, and the provider is a singleton.
    if capture_recorder is not None:
        capture_recorder.set_active_instrument_provider(instrument_provider)

    # Inject the feed as the bridge-driven source if available. NatsFeed's
    # persistent rithmic.front_month.> subscription will populate the
    # provider's cache via the push listener registered in set_feed().
    if isinstance(feed, NatsFeed):
        instrument_provider.set_feed(feed)
        # Connect NATS early so the bridge pull (tier 3) can succeed.
        # connect() is idempotent — the later connect_market_feeds() is a
        # no-op on the connection step and only does subscribe().
        await feed.connect()
        # Live mode SEEDS the contract rather than merely resolving it (D8):
        # override, then the contract already confirmed, then the most-traded
        # contract in the last session of live tape, then the resolve chain that
        # used to sit here alone. The persisted tier is the point — it is what
        # stops a restart from adopting a front-month flag that carries no
        # liquidity gate, which is how a premature roll got applied in the first
        # place. Synthetic and replay keep the calendar path untouched.
        from .core.contract_state import ContractStateStore, seed_active_contract
        from .feeds.bars.repository import BarRepository

        try:
            seeded = await seed_active_contract(
                instrument_provider,
                store=ContractStateStore(session_factory=get_pg_session),
                bars=(
                    BarRepository(session_factory=get_pg_session)
                    if postgres_ready
                    else None
                ),
            )
            active_instrument = seeded.instrument
            seed_source = seeded.source
        except Exception as ex:
            logger.warning(
                "active_instrument.startup_seed_failed: %s — using sync fallback",
                ex,
            )
            active_instrument = instrument_provider.get_active_instrument()
            seed_source = "sync_fallback"
    else:
        # Synthetic/replay modes — bridge not in play. Sync resolution
        # walks env → calendar fallback chain.
        active_instrument = instrument_provider.get_active_instrument()
        seed_source = "sync"

    active_symbol = active_instrument.split(":", 1)[0]
    instrument_provider.prime_initial_instrument(active_instrument)
    instrument_info = instrument_provider.get_info()
    # Two sources, deliberately both logged. ``seed`` is the tier the contract
    # above actually came from; ``resolved`` is what a fresh sync resolution
    # would say. In live mode they now agree, because the seed primes the
    # confirmed contract and that is the tier _resolve_sync answers from. They
    # still diverge in replay and synthetic, where no feed is attached, so the
    # confirmed tier stays shut and resolution falls through to env or the
    # calendar. A single field here would hide that.
    logger.info(
        "Active instrument: %s seed=%s resolved=%s override=%s days_until_roll=%d",
        active_instrument,
        seed_source,
        instrument_info.source,
        instrument_info.is_override,
        instrument_info.days_until_roll,
    )

    # ── 6. Indicators ───────────────────────────────────────────────────────
    from .config import (
        load_absorption_config,
        load_concentration_config,
        load_episodes_config,
        load_flow_absorption_config,
        load_heatmap_config,
        load_volume_profile_config,
    )
    from .episodes.ledger import BiasLedger
    from .episodes.runner import EpisodeRunner
    from .feeds.bars import (
        SOURCE_LIVE,
        BarRangeProvider,
        BarReturnsProvider,
        BarSeries,
        load_bars_config,
    )
    from .feeds.bars.feed import RithmicBarFeed
    from .feeds.bars.large_trade_repository import LargeTradeRepository
    from .feeds.bars.repository import BarRepository
    from .indicators.absorption.detector import AbsorptionDetector
    from .indicators.absorption.flow_absorption import FlowAbsorptionDetector
    from .indicators.delta.tracker import DeltaTracker
    from .indicators.liquidity.heatmap import LiquidityHeatmap
    from .indicators.liquidity.historical_levels import HistoricalLevelProvider
    from .indicators.liquidity.level_reaction import LevelReactionMonitor
    from .indicators.volume_profile.tracker import VolumeProfileTracker

    absorption = AbsorptionDetector(
        event_bus,
        config=load_absorption_config(analysis_template, tick_size=product_spec.tick_size),
        order_book=order_book,
    )

    # ── 6b. OHLCV bars / bar-returns ─────────────────────────────────────────
    # Live minute bars from the bridge feed a warm in-memory BarSeries; the
    # returns provider derives windowed point/percent returns from it for the
    # delta tracker. Persistence is best-effort (BarRepository degrades when
    # PostgreSQL is unavailable), so it is built whenever persist is enabled.
    bars_cfg = load_bars_config()
    bar_series = BarSeries(maxlen=bars_cfg.lookback_hours * 60)
    bar_returns_provider = BarReturnsProvider(
        bar_series,
        staleness_s=bars_cfg.staleness_seconds,
        min_coverage=bars_cfg.min_coverage,
        span_floor=bars_cfg.returns_span_floor,
    )
    bar_range_provider = BarRangeProvider(
        bar_series,
        staleness_s=bars_cfg.staleness_seconds,
        min_coverage=bars_cfg.min_coverage,
        span_floor=bars_cfg.returns_span_floor,
    )
    # Averaged true range for mechanical price geometry (Phase 3 / D3). Reads the
    # same warm BarSeries the returns/range providers do — no DB read on the
    # emission path — and returns None whenever the feed is stale or the
    # trailing 3.5h of 15-minute buckets is not contiguous.
    #
    # LIVE TAPE ONLY (#153). The same series also receives healed bars from
    # history replay, and this is the one consumer whose output reaches a live
    # stop, so it is the one that must not average replayed minutes into the
    # range it charges a trader for. This is a real behaviour change and it can
    # remove an ATR rather than adjust one: measured 2026-08-10, NQ held 138
    # live bars against 195 healed, and the live tape alone is short of the 15
    # buckets the calculation needs. The ATR is the last of three stop sources,
    # so a slot with no recipe and no structural stop now gets none at all.
    from .signals.geometry import MinuteBarATR

    atr_provider = MinuteBarATR(
        bar_series,
        sources=(SOURCE_LIVE,),
        staleness_s=bars_cfg.staleness_seconds,
    )
    bar_repo = BarRepository(session_factory=get_pg_session) if bars_cfg.persist else None
    large_trade_repo = LargeTradeRepository(session_factory=get_pg_session)
    bar_feed = RithmicBarFeed(bars_cfg, bar_series, repository=bar_repo) if bars_cfg.enabled else None

    delta = DeltaTracker(
        event_bus,
        returns_provider=bar_returns_provider if bars_cfg.enabled else None,
        range_provider=bar_range_provider if bars_cfg.enabled else None,
        price_regime_enabled=ai_config.price_regime_enabled,
        vol_regime_enabled=ai_config.vol_regime_enabled,
    )
    flow_absorption = FlowAbsorptionDetector(
        event_bus,
        config=load_flow_absorption_config(analysis_template),
        returns_provider=bar_returns_provider if bars_cfg.enabled else None,
    )
    heatmap_config = load_heatmap_config(analysis_template, tick_size=product_spec.tick_size)
    vp_config = load_volume_profile_config(analysis_template)
    volume_profile = VolumeProfileTracker.from_heatmap_config(
        heatmap_config, vp_config=vp_config, event_bus=event_bus
    )
    # Council #12: build the COB ladder config from the active product's cob
    # template (ES 50/4/80, NQ 200/15/600); GC omits the section → None → the
    # heatmap keeps its byte-identical heatmap-derived COB defaults.
    from .indicators.liquidity.cob import cob_config_from_template

    cob_config = cob_config_from_template(analysis_template.cob)
    heatmap = LiquidityHeatmap(
        event_bus,
        heatmap_config,
        instrument=active_symbol,
        volume_profile=volume_profile,
        cob_config=cob_config,
    )
    level_reaction_monitor = LevelReactionMonitor(
        event_bus,
        heatmap_config,
        instrument=active_symbol,
        value_reject_enabled=ai_config.value_reject_enabled,
    )
    # The burst definition, built once and given to both readers of it: the live
    # `LargeTradeTracker` below and LOADING inside the episode runner. One object
    # rather than two identical loads, so the definition the log records is the
    # definition production is running by construction.
    concentration_config = load_concentration_config(
        analysis_template,
        price_anchor="last",
        close_on_opposite=False,
        tick_size=product_spec.tick_size,
    )
    # P2.4: the episode log. It subscribes and writes rows; it publishes nothing
    # and reaches no delivery path, so the only way it can affect the running
    # system is the batch writer it shares. `near_max_ticks` is the heatmap's
    # own near cut, which is what the penetration prior is a fraction of.
    # P4: the bias ledger, fed off the same rows the log writes. It reaches no
    # delivery path either: `episode_emission_enabled` is off, so the gate is
    # evaluated and logged and its answer goes nowhere. No separate breaker is
    # needed for it, because `_record` is its only feed and that is reached only
    # from a handler, so the `subscribe` gate below covers both layers.
    bias_ledger = BiasLedger(
        active_symbol, config=load_episodes_config(analysis_template)
    )
    episode_runner = EpisodeRunner(
        instrument=active_symbol,
        tick_size=product_spec.tick_size,
        near_max_ticks=heatmap_config.near_max_ticks,
        concentration_config=concentration_config,
        batch_writer=batch_writer,
        ledger=bias_ledger,
        # Read per evaluation rather than captured, so the flag can move to
        # whichever home DE-24 lands on without this line changing.
        emission_enabled=lambda: settings.episode_emission_enabled,
    )
    # The circuit breaker, and it guards `subscribe` alone. `_record` is reached
    # only from an event handler, from `reset` and from `drain`; the last two
    # resolve `detector.tracked`, which stays empty when no handler ever fires.
    # So an unsubscribed runner cannot reach the writer by any route, and gating
    # the construction above as well would buy nothing while forcing a None
    # check at the three other call sites.
    if settings.episode_log_enabled:
        episode_runner.subscribe(event_bus)
    else:
        logger.warning(
            "episodes.disabled: EPISODE_LOG_ENABLED is off, so the episode log "
            "is subscribed to nothing and will record no rows for this product"
        )
    # Historical hi/lo fusion-candidate provider (rolls up persisted minute bars
    # off the hot path). Constructed only when bar persistence is on AND the
    # feature is enabled; otherwise None and the heatmap candidate cache stays
    # empty (no behavioural change).
    historical_level_provider = (
        HistoricalLevelProvider(bar_repo, active_symbol, heatmap_config)
        if (bar_repo is not None and heatmap_config.hilo_enabled)
        else None
    )
    last_hilo_recompute: datetime | None = None

    def _current_mid() -> float | None:
        mid = heatmap._last_mid_price
        if mid is not None:
            return mid
        bbo = order_book.get_bbo()
        if bbo is not None and bbo.bid > 0 and bbo.ask > 0:
            return (bbo.bid + bbo.ask) / 2.0
        return None

    async def _recompute_historical_levels() -> bool:
        """Refresh hi/lo candidates and push them into the heatmap cache.

        Best-effort: a missing mid or provider degrades to a no-op (returns
        False so the caller leaves ``last_hilo_recompute`` unset and retries on
        the next cadence); the provider itself never raises. Coverage shortfalls
        are logged once inside refresh.
        """
        nonlocal last_hilo_recompute
        if historical_level_provider is None:
            return False
        mid = _current_mid()
        if mid is None:
            return False
        await historical_level_provider.refresh(mid)
        heatmap.set_historical_candidates(historical_level_provider.candidates())
        last_hilo_recompute = datetime.now(timezone.utc)
        return True

    async def _refresh_naked_pocs(symbol: str) -> None:
        recent = await volume_profile_repo.get_recent(
            symbol, vp_config.naked_poc_lookback_sessions
        )
        volume_profile.set_naked_pocs(vp_analytics.compute_naked_pocs(recent))

    try:
        prior = await volume_profile_repo.get_latest(active_symbol)
        volume_profile.set_prior_day(prior)
        await _refresh_naked_pocs(active_symbol)
    except Exception:
        logger.warning("volume_profile.prior_day_seed_failed", exc_info=True)

    # Seed the historical hi/lo candidates once at startup (best-effort; no-ops
    # until a mid is available, then the session monitor keeps them fresh).
    await _recompute_historical_levels()

    from .config import load_svi_config
    from .indicators.large_trades import LargeTradeTracker
    from .indicators.svi.tracker import SVITracker

    svi = SVITracker(event_bus, config=load_svi_config(analysis_template))
    large_trades = LargeTradeTracker(
        large_trade_config,
        concentration_config=concentration_config,
    )
    logger.info("Indicators initialised (incl. SVI and large trades)")

    # ── 6a. Auto-roll wiring ─────────────────────────────────────────────────
    # When the bridge pushes a front-month change (or the calendar-based poll
    # fires it in synthetic/replay mode) we:
    #   1. Send `roll` to the bridge so the new contract gets MBO/MBP/BBO/Trade
    #      subscriptions and the old one is dropped.
    #   2. Reset Camp A indicators (label-keyed state buffers) so the new
    #      contract starts with clean state — matches the operator's full-reset
    #      preference. Camp B indicators (per-instrument-keyed state dicts:
    #      SVI, absorption) reset implicitly: the new symbol key
    #      gets a fresh state slot on first event.
    async def _on_instrument_change(old: str, new: str) -> None:
        nonlocal active_instrument, active_symbol, last_hilo_recompute
        if old == new:
            return  # defensive: provider should already filter this
        try:
            old_sym = old.split(":", 1)[0]
            new_sym = new.split(":", 1)[0]
            exchange = (new.split(":", 1) + [active_instrument.split(":")[-1]])[1]

            logger.info(
                "active_instrument.rolling: %s → %s exchange=%s",
                old, new, exchange,
            )

            # Unseed first, then roll. The ordering and its reasoning live in
            # _unseed_then_roll, which exists so this trigger has a test.
            await _unseed_then_roll(order_book, feed, old_sym, new_sym, exchange)

            heatmap.reset(new_sym)
            level_reaction_monitor.reset(new_sym)
            delta.reset(new_sym)
            # Mirrors the heatmap reset above: the runner holds a copy of the
            # level grid that reset just cleared without publishing a removal.
            episode_runner.reset(new_sym)
            # Drop stale hi/lo candidates and re-point the provider at the new
            # contract; the next session-monitor cadence repopulates them.
            if historical_level_provider is not None:
                heatmap.set_historical_candidates([])
                historical_level_provider.repoint(new_sym)
                last_hilo_recompute = None
            if bar_feed:
                try:
                    await bar_feed.on_instrument_change(new_sym, exchange)
                except Exception:
                    logger.warning(
                        "bars.rollover_failed sym=%s", new_sym, exc_info=True
                    )
            svi.reset_session()
            try:
                snap = volume_profile.snapshot(
                    date=datetime.now(timezone.utc).date(), instrument=old_sym
                )
                if snap:
                    await volume_profile_repo.save(snap)
            except Exception:
                logger.warning(
                    "volume_profile.rollover_snapshot_failed sym=%s", old_sym, exc_info=True
                )
            volume_profile.reset_session(clear_developing=True)
            try:
                prior = await volume_profile_repo.get_latest(new_sym)
                volume_profile.set_prior_day(prior)
                await _refresh_naked_pocs(new_sym)
            except Exception:
                logger.warning(
                    "volume_profile.rollover_prior_day_failed sym=%s", new_sym, exc_info=True
                )
            absorption.reset_session()
            flow_absorption.reset_session()
            large_trades.reset_session()
            # Expected contract-roll wipe — tagged so it is distinguishable from
            # a reconnect incident and never counts toward the reconnect rate.
            monitoring.notify_indicator_reset("roll")

            active_instrument = new
            active_symbol = new_sym

            # D11, and it goes last on purpose. The HELLO is what makes a
            # connected client re-request its history at the new contract, so
            # everything above has to have repointed first; sent earlier, the
            # client reloads against a server still holding the retired one.
            await _broadcast_roll_hello(ws_server)

            logger.info("active_instrument.roll_complete: %s → %s", old, new)
        except Exception:
            logger.exception(
                "active_instrument.roll_failed %s → %s", old, new
            )

    instrument_provider.on_instrument_change(_on_instrument_change)

    # The roll mechanism for synthetic and replay, which get no bridge push.
    # It resolves through the calendar and compares against _last_instrument,
    # which is why the provider's confirmed tier is gated on a feed being
    # attached: serving the confirmed answer back here would make every
    # comparison equal and the poll could never fire.
    #
    # It is not scheduled in live mode at all, and since D9 that is the only
    # thing keeping it out. The old reason written here, that the push
    # listener keeps _last_instrument current so the diff always says
    # "unchanged", stopped being true when the push became observability only.
    if not isinstance(feed, NatsFeed):
        async def _periodic_roll_check() -> None:
            while True:
                try:
                    await asyncio.sleep(300.0)  # every 5 minutes
                    instrument_provider.check_for_roll()
                except asyncio.CancelledError:
                    break
                except Exception:
                    logger.exception("periodic_roll_check_failed")

        asyncio.create_task(_periodic_roll_check())
        logger.info("Periodic roll-check scheduled (non-bridge feed)")

    # ── 6b. Session scheduler (needed by Options engine) ────────────────────
    from .killzones.scheduler import KillzoneScheduler, _is_dst_active

    killzones = KillzoneScheduler()

    # ── 7. Options ──────────────────────────────────────────────────────────
    from .options.config import OptionsEngineConfig
    from .options.engine import OptionsEngine
    from .options.feeds import NatsOptionsFeed
    from .options.feeds.cboe_feed import CboeOptionsFeed
    from .options.repository import OptionsRepository
    from .options.startup import initialize_options_feed
    from .options.uoa import (
        OPTIONS_ADV_SEED_PER_STRIKE,
        UOADetector,
        UOASignalProvider,
        build_uoa_config,
    )
    from .options.uoa.adv_fetcher import ADVFetcher

    _engine_fields = {f.name for f in __import__("dataclasses").fields(OptionsEngineConfig)}
    options_config = OptionsEngineConfig(
        **{k: v for k, v in options_settings.model_dump().items() if k in _engine_fields}
    )
    # fetch_interval_min precedence env > template(options_engine) > default (WP7b —
    # single-sourced so the polling scheduler + CBOE feed read one value). The
    # env value is already folded into options_settings (default 20); the template
    # pin (gc-default 30 / ES-NQ 10) applies only when the env override is unset.
    _oe_tmpl = analysis_template.options_engine
    if (
        not (os.getenv("OPTIONS_FETCH_INTERVAL_MIN") or "").strip()
        and _oe_tmpl is not None
        and _oe_tmpl.fetch_interval_min is not None
    ):
        options_config.fetch_interval_min = _oe_tmpl.fetch_interval_min

    # ── Options provider resolution (council #2) ─────────────────────────────
    # The analytics provider DEFAULTS from the active product's options arm
    # (RithmicOptionsSpec→rithmic, CboeIndexOptionsSpec→cboe), so ES/NQ build the
    # CBOE analytics feed without an env edit (the pre-fix default was always
    # rithmic → ES/NQ silently ran the GC Rithmic feed). OPTIONS_PROVIDER still
    # overrides, but an env value incompatible with the product arm is rejected
    # loudly at boot. The whole options feed is gated on features.options.
    _opt_arm = product_spec.options
    _arm_source = getattr(_opt_arm, "source", None)  # "rithmic" | "cboe" | None
    _env_provider = (os.getenv("OPTIONS_PROVIDER") or "").strip().lower()
    effective_options_provider = _resolve_options_provider(
        _arm_source, _env_provider, product_spec.product_id
    )

    # Label options analytics with the real underlying when OPTIONS_SYMBOL is
    # blank (the field default, and what pydantic reads from an empty env), so
    # persisted snapshots and emitted OptionsUpdate/HedgingPressureUpdate carry
    # the real instrument. The rithmic arm uses the configured underlying (GC);
    # the CBOE arm (ES/NQ) uses the spec underlying_symbol. An explicit
    # OPTIONS_SYMBOL is left untouched.
    options_config.symbol = _resolve_options_analytics_label(
        options_config.symbol,
        effective_options_provider,
        options_settings.rithmic_underlying,
        _opt_arm,
    )
    options_repo = OptionsRepository()

    # Gate options-feed construction on features.options (council #2): a profile
    # with options disabled runs the rest of the pipeline without an analytics
    # feed (OptionsEngine tolerates feed=None). All shipped profiles enable it.
    if instance.features.options:
        options_feed = initialize_options_feed(
            provider=effective_options_provider,
            options_settings=options_settings,
            set_options_status=_set_options_status,
            options_spec=_opt_arm,
        )
    else:
        options_feed = None
        _set_options_status(False, "Options disabled by profile (features.options=false)")

    if hasattr(feed, "add_bridge_restart_callback") and hasattr(
        options_feed, "resubscribe_after_bridge_restart"
    ):
        feed.add_bridge_restart_callback(options_feed.resubscribe_after_bridge_restart)
        logger.info("Options feed resubscribe wired to bridge-restart detection")

    if NatsOptionsFeed is not None and isinstance(options_feed, NatsOptionsFeed):
        options_feed.set_status_callback(_set_options_status)
        # Route spot-symbol resolution through the active-instrument provider
        # so the options feed honours operator override + bridge-driven roll
        # instead of recomputing the front month locally on every subscribe.
        options_feed.set_instrument_provider(instrument_provider)

        async def _on_options_contract_roll(old: str, new: str) -> None:
            if old == new:
                return
            try:
                await options_feed.on_contract_roll()
            except Exception:
                logger.exception(
                    "options.contract_roll_failed %s → %s", old, new
                )

        instrument_provider.on_instrument_change(_on_options_contract_roll)

    if isinstance(options_feed, CboeOptionsFeed):
        # The own-futures BBO mid is the basis leg for index→futures strike
        # translation. Without this injection every snapshot resolves
        # spot_source="stale" and the engine skips persistence/broadcast
        # (the factory deliberately leaves it to main — feeds/factory.py).
        if hasattr(feed, "latest_bbo_mid"):
            options_feed.set_futures_price_source(feed.latest_bbo_mid)
            logger.info(
                "CBOE basis futures-price source wired: %s.latest_bbo_mid",
                type(feed).__name__,
            )
        else:
            logger.warning(
                "CBOE feed left without a futures-price source (%s has no "
                "latest_bbo_mid) — options snapshots will stay spot-stale",
                type(feed).__name__,
            )

    # The live trade-fed UOA detector (wired below to the option trade stream)
    # supersedes the snapshot adapter (degraded path) since Phase 2 live option
    # trades. The UOASnapshotAdapter class is retained for snapshot-only feeds.

    options = OptionsEngine(
        feed=options_feed,
        config=options_config,
        event_bus=event_bus,
        repository=options_repo,
        # WP7c: the active product's options arm gates dealer-flow enrichment. GC
        # carries the Rithmic arm, so the CBOE-only zero_delta/net_vanna/net_charm
        # path never fires and GC output stays byte-identical; ES/NQ (CBOE arm)
        # switch it on with the gflows 0.5x-1.5x/300 profile grid.
        options_spec=product_spec.options,
        # GEX/hedging contract multiplier from the active spec (GC 100, ES 50, NQ
        # 20) — no longer GC-pinned, so ES/NQ GEX is not 2x/5x overstated.
        contract_multiplier=product_spec.contract_multiplier,
    )

    logger.info(
        "Options engine ready (feed=%s, repo=active)",
        "active" if options_feed else "none",
    )

    # T20: the hedging payload is a per-process field that only a pipeline run
    # fills, so every restart starts the options dimension deferring on
    # ``no_own_input``. NQ polls RTH-only, so a restart outside the NDX window
    # leaves it deferring until the next session. The read lives here because
    # this table is written from here (``_persist_hedging`` above) and
    # ``OptionsRepository`` speaks only the ``booksmart_data`` schema.
    # ``hydrate_latest`` owns every guard: age, required keys, and never
    # overwriting a value the pipeline already produced.
    if postgres_ready:
        try:
            from sqlalchemy import text

            async with get_pg_session() as session:
                result = await session.execute(
                    text(
                        """
                        SELECT *
                        FROM hedging_pressure
                        WHERE symbol = :symbol
                        ORDER BY timestamp DESC
                        LIMIT 1
                        """
                    ),
                    {"symbol": options_config.symbol},
                )
                hedging_row = result.mappings().first()
            await options.hydrate_latest(dict(hedging_row) if hedging_row else None)
        except Exception:
            # A cold options dimension is the pre-T20 behaviour, so a failed
            # restore degrades to it rather than blocking the boot.
            logger.warning(
                "options.hydrate_failed — dimension starts cold", exc_info=True
            )

    # ── 7b. UOA Detection ────────────────────────────────────────────────────
    # Detector thresholds + options ADV seed resolve from the active product's
    # template (council #3): ES/NQ get their OWN block/volume/short-dated ladder
    # and per-strike seed instead of silently inheriting GC's CALIBRATED_UOA_CONFIG
    # + 500 seed. A GC template rebuilds the calibrated values field-for-field.
    _uoa_tmpl = analysis_template.uoa
    _uoa_config = build_uoa_config(_uoa_tmpl)
    _uoa_adv_seed = (
        _uoa_tmpl.options_adv_seed_per_strike
        if _uoa_tmpl is not None and _uoa_tmpl.options_adv_seed_per_strike is not None
        else OPTIONS_ADV_SEED_PER_STRIKE
    )
    adv_fetcher = ADVFetcher(seed_per_strike=_uoa_adv_seed)
    uoa_detector = UOADetector(config=_uoa_config, adv_fetcher=adv_fetcher)
    uoa_signal_provider = UOASignalProvider(event_bus)

    # Push the engine's per-strike computed deltas + open interest into the
    # detector (live option trades carry delta=None and no OI) so moneyness /
    # short-dated use real delta and the volume/OI dimension has a live
    # denominator. Set post-construction (engine built above).
    options._greeks_sink = uoa_detector.update_greeks
    options._oi_sink = uoa_detector.update_open_interest

    # Seed the detector with hardcoded options ADV so volume-spike
    # detection works from day 1.  The ADVFetcher will transition to a
    # rolling 5-day baseline once enough daily volumes are recorded.
    # See config.py "Hardcoded ADV Seeds" for caveats.
    logger.info(
        "UOA options ADV seed: %d contracts/strike (from analysis template — see config.py)",
        _uoa_adv_seed,
    )

    logger.info("UOA detector and signal provider ready")

    # UOA replay symbology (council #3): the CBOE arm (ES/NQ) carries the CME UOA
    # grammar on ``uoa_source``; the Rithmic arm (GC) carries its own. ``None``
    # (analytics-only / no options) binds the seeder's GC default — byte-identical.
    _uoa_replay_spec = getattr(product_spec.options, "uoa_source", None) or product_spec.options
    _uoa_replay_symbology = getattr(_uoa_replay_spec, "symbology", None)

    replay_seeder_bundle = SimpleNamespace(
        absorption=absorption,
        delta=delta,
        volume_profile=volume_profile,
        svi=svi,
        large_trades=large_trades,
        heatmap=heatmap,
        options_engine=options,
        uoa_detector=uoa_detector,
        adv_fetcher=adv_fetcher,
        # UOA replay symbology + premium multiplier from the active spec (council
        # #3): the seeder parses persisted option prints with THIS product's
        # grammar and stamps its contract multiplier, not GC's OG parser / 100.
        uoa_symbology=_uoa_replay_symbology,
        uoa_contract_multiplier=product_spec.contract_multiplier,
    )

    # Feed live option trades (NATS bridge only) into the UOA detector and
    # publish any resulting event so the already-subscribed UOASignalProvider
    # can act on it. The detector is otherwise never fed a trade stream.
    if NatsOptionsFeed is not None and isinstance(options_feed, NatsOptionsFeed):

        async def _on_option_trade(trade):
            if not market_data_allowed():
                return
            # A trade can trip several UOA checks at once; publish each hit.
            for event in uoa_detector.process_trade(trade):
                await event_bus.publish(event)

        options_feed.set_trade_callback(_on_option_trade)
        logger.info("UOA detector wired to live option trade stream")

    # ── 7b-tap. ES/NQ CME options-on-futures UOA tap (§5.7 slice ii) ──────────
    # CBOE index chains feed analytics ONLY; ES/NQ UOA comes from CME options
    # TRADE prints via a SECOND, engine-less NatsOptionsFeed that reuses the GC
    # UOA pipeline verbatim (detector, signal provider, persistence, ADV cron).
    # Gated on: the analytics arm being CBOE AND carrying a uoa_source AND the
    # profile's features.uoa. GC uses the Rithmic arm, so the wiring above is
    # untouched (uoa_tap_feed stays None). LIVE on ES and NQ: all three gate
    # conditions below resolve true in both running containers (measured
    # 2026-08-14), and the ES log carries "UOA alert generated: ES BLOCK_TRADE".
    # This comment used to say the tap was "Disabled in the draft profiles until
    # the operator's ... live enablement (hard stop 4)". That was stale, and it
    # matters: it hid the fact that process_trade below grows the detector's
    # unpruned _symbol_states on exactly the two products under investigation
    # for shedding NATS messages. See D233 and D236 in docs/work-inventory.md.
    uoa_tap_feed = None
    if (
        isinstance(_opt_arm, CboeIndexOptionsSpec)
        and _opt_arm.uoa_source is not None
        and profile.instance.features.uoa
    ):
        from .options.feeds import create_uoa_tap_feed

        # Thread the active product's options_policy trio into the tap's discovery
        # filter (council #3) so ES/NQ subscribe their own strike band + expiry
        # horizon instead of GC's 200/75/14.
        _pol = analysis_template.options_policy
        uoa_tap_feed = create_uoa_tap_feed(
            uoa_source=_opt_arm.uoa_source,
            contract_multiplier=product_spec.contract_multiplier,
            spot_stale_seconds=options_settings.spot_stale_seconds,
            nats_url=(nats_config.url if nats_config is not None else None),
            strike_band_dollars=(_pol.strike_band_dollars if _pol is not None else None),
            max_days_to_expiry=(_pol.max_days_to_expiry if _pol is not None else None),
            weekly_max_days_to_expiry=(
                _pol.weekly_max_days_to_expiry if _pol is not None else None
            ),
            # Seed the tap's spot fallback from the active product's reference_price
            # (Fable minor b) so a pre-live ES/NQ tap uses ~7550 / ~29950, not GC.
            spot_fallback=product_spec.reference_price,
            # De-gold (council B1c/B1d): the tap runs on the ACTIVE product's
            # contract calendar + market hours, not the GC defaults baked into
            # NatsOptionsFeed for bare construction.
            calendar=product_spec.calendar,
            market_hours=product_spec.market_hours,
        )
        # The tap resolves its discovery/spot contract from the active-instrument
        # provider (the ES/NQ front month), exactly like the analytics feed.
        uoa_tap_feed.set_instrument_provider(instrument_provider)

        async def _on_tap_option_trade(trade):
            if not market_data_allowed():
                return
            for event in uoa_detector.process_trade(trade):
                await event_bus.publish(event)

        uoa_tap_feed.set_trade_callback(_on_tap_option_trade)
        # NOTE: the tap is NEVER handed to OptionsEngine — trade-tap only.
        logger.info(
            "UOA CME tap wired: %s options-on-futures → shared detector (features.uoa on)",
            _opt_arm.uoa_source.underlying,
        )

    # ── 8. News source: Economic Calendar vs store reader (council #10) ────────
    # The news implementation is selected by the profile's ``features.news`` enum:
    #   "off"       → NewsStoreReader: reads econ events / headlines from the
    #                         shared booksmart_data news store and computes holidays
    #                         locally; never fetches or posts.
    #   "fetch"     → EconomicCalendar: refreshes in-process context without posting.
    #   "broadcast" → EconomicCalendar: refreshes context and posts news updates.
    from .websocket.server import WebSocketServer

    news_fetch_enabled = instance.features.news != "off"
    news_broadcast_enabled = instance.features.news == "broadcast"
    if news_fetch_enabled:
        from .news.calendar import EconomicCalendar

        calendar_state_file = os.path.join(settings.data_root, "calendar_state.json")
        calendar = EconomicCalendar(
            state_file=calendar_state_file,
            product=instance.product,
            news_broadcast=news_broadcast_enabled,
        )
    else:
        from .news.store import NewsStoreReader

        calendar = NewsStoreReader()
        logger.info(
            "News source: store reader (features.news=off) — reads the shared news "
            "store, no fetch or broadcast"
        )
    # Frontend v2 data plane (P1c): generic ranged-history + settings actions.
    # Session factories are the module-level context-manager factories; reads
    # degrade to empty pages when either store is unavailable.
    from .core.booksmart_data import get_bd_session
    from .websocket.history_api import HistoryApi

    history_api = HistoryApi(
        pg_session_factory=get_pg_session,
        bd_session_factory=get_bd_session,
        bar_repo=bar_repo,
    )
    # A5: the BKH2 column-store reader. Constructed unconditionally, like
    # `large_trade_repo` above, because the session factory is lazy and the
    # store's own flag governs whether there is anything to read, not whether
    # the action exists. The byte budget travels with the repository so the
    # reply builder never has to reach for Settings.
    from .heatmap.repository import HeatmapColumnRepository

    heatmap_repo = HeatmapColumnRepository(
        get_pg_session,
        max_read_bytes=settings.heatmap_store_max_read_bytes,
    )
    ws_server = WebSocketServer(
        event_bus,
        order_book=order_book,
        calendar=calendar,
        bar_repo=bar_repo,
        large_trade_repo=large_trade_repo,
        history_api=history_api,
        heatmap_repo=heatmap_repo,
    )
    ws_server.set_options_status(*options_status)

    # ── 9. (Session scheduler moved to 6b above) ───────────────────────────

    # ── 10. AI engine ───────────────────────────────────────────────────────
    from .ai.context_engine import ContextEngine
    from .ai.orchestrator import AIOrchestrator
    from .ai.prompt_builder import PromptBuilder
    from .ai.providers import (
        AlibabaProvider,
        ClaudeProvider,
        DeepSeekProvider,
        GeminiProvider,
        GrokProvider,
        OpenRouterProvider,
        ProviderManager,
    )

    providers = ProviderManager(default=ai_config.default_provider.value)
    ai_provider_env_hints = {
        "claude": "ANTHROPIC_API_KEY or AI_ANTHROPIC_API_KEY",
        "deepseek": "DEEPSEEK_API_KEY or AI_DEEPSEEK_API_KEY",
        "grok": "GROK_API_KEY or AI_GROK_API_KEY",
        "gemini": "GEMINI_API_KEY or AI_GEMINI_API_KEY",
        "openrouter": "OPENROUTER_API_KEY or AI_OPENROUTER_API_KEY",
        "alibaba": "ALIBABA_API_KEY or AI_ALIBABA_API_KEY or DASHSCOPE_API_KEY",
    }
    if ai_config.anthropic_api_key:
        providers.register("claude", ClaudeProvider(ai_config.anthropic_api_key))
    if ai_config.deepseek_api_key:
        providers.register("deepseek", DeepSeekProvider(ai_config.deepseek_api_key))
    if ai_config.grok_api_key:
        providers.register("grok", GrokProvider(ai_config.grok_api_key))
    if ai_config.gemini_api_key:
        providers.register("gemini", GeminiProvider(ai_config.gemini_api_key))
    if ai_config.openrouter_api_key:
        providers.register("openrouter", OpenRouterProvider(ai_config.openrouter_api_key))
    if ai_config.alibaba_api_key:
        providers.register(
            "alibaba",
            AlibabaProvider(
                ai_config.alibaba_api_key,
                base_url=ai_config.alibaba_base_url,
                explicit_cache=ai_config.alibaba_explicit_cache,
            ),
        )

    ai_provider_stats = providers.get_stats()
    registered_ai_providers = ai_provider_stats["available_providers"]
    if not registered_ai_providers:
        logger.warning(
            "No AI providers registered. Configure at least one provider key: %s. "
            "AI-generated signals and briefs will be unavailable until a provider is configured.",
            "; ".join(ai_provider_env_hints.values()),
        )
    else:
        registered_list = ", ".join(registered_ai_providers)
        if ai_config.default_provider.value not in registered_ai_providers:
            logger.warning(
                "Default AI provider '%s' is unavailable at startup. Configure %s or change AI_DEFAULT_PROVIDER. "
                "Registered providers: %s.",
                ai_config.default_provider.value,
                ai_provider_env_hints.get(ai_config.default_provider.value, "the matching API key"),
                registered_list,
            )
        role_providers = {
            "macro": ai_config.macro_provider,
            "brief": ai_config.brief_provider,
            "micro": ai_config.micro_provider,
            "veto": ai_config.veto_provider,
            "specialist": ai_config.specialist_provider,
        }
        for role_name, provider_name in _missing_ai_role_providers(
            role_providers, registered_ai_providers
        ):
            logger.warning(
                "%s AI provider '%s' is unavailable at startup. Falling back to registered providers: %s.",
                role_name,
                provider_name,
                registered_list,
            )

    context_engine = ContextEngine(
        delta_tracker=delta,
        absorption_detector=absorption,
        liquidity_heatmap=heatmap,
        options_engine=options,
        calendar=calendar,
        killzone_scheduler=killzones,
        svi_tracker=svi,
        large_trade_tracker=large_trades,
        volume_profile_tracker=volume_profile,
        level_reaction_monitor=level_reaction_monitor,
    )
    prompt_builder = PromptBuilder(spec=product_spec, template=analysis_template)

    # Plan 4 archetype construction (Commit 2). When construction is shadow/enforce,
    # build the locked ConstructionParams and VALIDATE the active ProductSpec tick +
    # HeatmapConfig grid/T1/front-run/block fields against LOCKED_PRODUCT_PARAMS
    # (§1.10) — any mismatch or unknown product raises a startup configuration error
    # here, never a silent GC fallback. legacy ⇒ None (construction stays inert).
    construction_params = None
    if instance.features.archetype_construction != "legacy":
        from .signals.construction import construction_params_for_product

        construction_params = construction_params_for_product(
            product_spec.product_id,
            tick=product_spec.tick_size,
            level_grid_ticks=heatmap_config.cluster_ticks,
            min_t1_ticks=heatmap_config.tier_min_t1_distance_ticks,
            front_run_ticks=heatmap_config.tier_front_run_ticks,
            strong_front_run_ticks=heatmap_config.tier_strong_front_run_ticks,
            block_min_size=heatmap_config.block_min_size,
        )

    def _csv_models(raw: str) -> tuple[str, ...]:
        """Parse a comma-separated OpenRouter slug list into an ordered tuple."""
        return tuple(m.strip() for m in raw.split(",") if m.strip())

    orchestrator = AIOrchestrator(
        providers,
        context_engine,
        prompt_builder,
        event_bus,
        uoa_detector=uoa_detector,
        uoa_signal_provider=uoa_signal_provider,
        macro_provider=ai_config.macro_provider,
        macro_model=ai_config.macro_model,
        micro_provider=ai_config.micro_provider,
        micro_model=ai_config.micro_model,
        brief_provider=ai_config.brief_provider,
        brief_model=ai_config.brief_model,
        brief_fallback_models=_csv_models(ai_config.brief_fallback_models),
        micro_fallback_models=_csv_models(ai_config.micro_fallback_models),
        veto_provider=ai_config.veto_provider,
        veto_model=ai_config.veto_model,
        veto_fallback_models=_csv_models(ai_config.veto_fallback_models),
        brief_reasoning_effort=ai_config.brief_reasoning_effort,
        micro_reasoning_effort=ai_config.micro_reasoning_effort,
        veto_reasoning_effort=ai_config.veto_reasoning_effort,
        signal_veto_enabled=ai_config.signal_veto_enabled,
        signal_dedup_window_minutes=ai_config.signal_dedup_window_minutes,
        # S09: the slot cadence the LLM budget is derived from (see
        # _LLM_SLOT_BUDGET_FRACTION) — read from config, never hardcoded.
        signal_interval_seconds=ai_config.signal_interval_seconds,
        bias_flip_confirmation_cycles=ai_config.bias_flip_confirmation_cycles,
        emission_decision_mode=instance.features.emission_decision,
        archetype_construction_mode=instance.features.archetype_construction,
        construction_params=construction_params,
        regime_align_decay_minutes=ai_config.regime_transition_align_decay_minutes,
        armed_setup_enabled=ai_config.armed_setup_enabled,
        armed_setup_min_p=ai_config.armed_setup_min_p,
        hunt_directive_enabled=ai_config.hunt_directive_enabled,
        reversal_surfacing_enabled=ai_config.reversal_surfacing_enabled,
        value_reject_detector_active=ai_config.value_reject_enabled,
        # Phase 4b: this is the orchestrator generate_signal runs on, so the
        # mechanical-candidate switch lives here rather than on the specialist
        # orchestrator that builds the directive.
        mech_candidate_enabled=ai_config.mech_candidate_enabled,
        cross_context=cross_context_binding,
        atr_provider=atr_provider,
    )

    # ── 10b. Shadow "staging" orchestrator (ships dark) ─────────────────────
    # A second orchestrator that runs on its own timer + EventBus, writes the
    # staging SQLite tables, reads prod's cached canonical brief (zero macro
    # cost, auto-fresh), and posts only to the staging Telegram thread. Guarded
    # entirely on the master flag: when off, nothing here is constructed and the
    # prod signal path is byte-identical. It shares providers / context_engine /
    # prompt_builder / uoa_* by reference (read-safe) and does NOT rehydrate.
    shadow_orchestrator = None
    if ai_config.signal_shadow_enabled:
        from .ai.orchestrator import SignalRepoBinding
        from .signals import attempts as _staging_attempts
        from .signals import repository as _staging_repository

        staging_binding = SignalRepoBinding(
            count_signals_for_session=_staging_repository.count_staging_signals_for_session,
            record_attempt=_staging_attempts.record_staging_attempt,
            update_signal_payload=_staging_repository.update_staging_signal_payload,
            load_active_signals=_staging_repository.load_active_staging_signals,
        )
        shadow_event_bus = EventBus()
        shadow_orchestrator = AIOrchestrator(  # noqa: F841 — signal_shadow_enabled shadow-compare wiring seam, kept intentionally
            providers,
            context_engine,
            prompt_builder,
            shadow_event_bus,
            uoa_detector=uoa_detector,
            uoa_signal_provider=uoa_signal_provider,
            macro_provider=ai_config.macro_provider,
            macro_model=ai_config.macro_model,
            micro_provider=ai_config.micro_provider,
            micro_model=ai_config.micro_model,
            brief_provider=ai_config.brief_provider,
            brief_model=ai_config.brief_model,
            brief_fallback_models=_csv_models(ai_config.brief_fallback_models),
            micro_fallback_models=_csv_models(ai_config.micro_fallback_models),
            veto_provider=ai_config.veto_provider,
            veto_model=ai_config.veto_model,
            veto_fallback_models=_csv_models(ai_config.veto_fallback_models),
            brief_reasoning_effort=ai_config.brief_reasoning_effort,
            micro_reasoning_effort=ai_config.micro_reasoning_effort,
            veto_reasoning_effort=ai_config.veto_reasoning_effort,
            signal_veto_enabled=ai_config.signal_veto_enabled,
            bias_flip_confirmation_cycles=ai_config.bias_flip_confirmation_cycles,
            emission_decision_mode=instance.features.emission_decision,
            archetype_construction_mode=instance.features.archetype_construction,
            construction_params=construction_params,
            atr_provider=atr_provider,
            repo_binding=staging_binding,
            external_brief_cache=True,
            brief_source=orchestrator,
        )
        logger.info(
            "Shadow staging orchestrator constructed (own EventBus + staging tables, "
            "interval=%ss)",
            ai_config.signal_shadow_interval_seconds,
        )

    # ── 10c. SPECIALIST orchestrator (the SOLE production bias path) ────────
    # Always constructed (no longer dark/shadow). Builds the SpecialistRuntime +
    # a SECOND orchestrator that GENERATES its own fused brief
    # (external_brief_cache=False) with the rendered specialist panel injected.
    # The fused panel feeds BOTH macro (the hourly brief) and micro (every
    # 10-min signal slot). brief_source=orchestrator lets a CONTROL signal read
    # prod's raw-data canonical brief if the shadow-compare path is reactivated.
    specialist_shadow_orchestrator = None
    from .ai.specialists import assert_matrix_consistency

    # Startup sanity check on the cross-input matrix (CI enforces it too).
    # Non-fatal: a mis-wired matrix logs here rather than crashing the shared
    # process; the assembler degrades per-input at runtime regardless.
    try:
        assert_matrix_consistency()
    except AssertionError as exc:  # pragma: no cover - startup sanity log
        logger.error(
            "Specialist cross-input matrix is inconsistent at startup: %s", exc
        )

    from types import SimpleNamespace as _SpecNS

    from .ai.orchestrator import SignalRepoBinding
    from .ai.specialists import SpecialistHistoryProvider, SpecialistRuntime
    from .signals import attempts as _spec_attempts
    from .signals import repository as _spec_repository

    # Runtime config shim: SpecialistRuntime reads ai_config.specialist_*.
    _spec_runtime_cfg = _SpecNS(
        specialist_provider=ai_config.specialist_provider,
        specialist_model=ai_config.specialist_model,
        specialist_fallback_models=_csv_models(ai_config.specialist_fallback_models),
        specialist_reasoning_effort=ai_config.specialist_reasoning_effort,
        specialist_timeout_seconds=ai_config.specialist_timeout_seconds,
        specialist_concurrency=ai_config.specialist_concurrency,
        specialist_refresh_seconds=ai_config.specialist_refresh_seconds,
        specialist_history_sessions=ai_config.specialist_history_sessions,
    )
    # Historical-context lane (P8, decision 3/4). Wired only behind the dark flag;
    # when off the runtime's provider is None and the composed prompt is byte-
    # identical to today.
    _specialist_history_provider = (
        SpecialistHistoryProvider(settings=ai_config)
        if ai_config.specialist_history_enabled
        else None
    )
    specialist_binding = SignalRepoBinding(
        count_signals_for_session=_spec_repository.count_staging_signals_for_session,
        record_attempt=_spec_attempts.record_staging_attempt,
        update_signal_payload=_spec_repository.update_staging_signal_payload,
        load_active_signals=_spec_repository.load_active_staging_signals,
    )
    specialist_event_bus = EventBus()
    specialist_shadow_orchestrator = AIOrchestrator(
        providers,
        context_engine,
        prompt_builder,
        specialist_event_bus,
        uoa_detector=uoa_detector,
        uoa_signal_provider=uoa_signal_provider,
        macro_provider=ai_config.macro_provider,
        macro_model=ai_config.macro_model,
        micro_provider=ai_config.micro_provider,
        micro_model=ai_config.micro_model,
        brief_provider=ai_config.brief_provider,
        brief_model=ai_config.brief_model,
        brief_fallback_models=_csv_models(ai_config.brief_fallback_models),
        micro_fallback_models=_csv_models(ai_config.micro_fallback_models),
        veto_provider=ai_config.veto_provider,
        veto_model=ai_config.veto_model,
        veto_fallback_models=_csv_models(ai_config.veto_fallback_models),
        brief_reasoning_effort=ai_config.brief_reasoning_effort,
        micro_reasoning_effort=ai_config.micro_reasoning_effort,
        veto_reasoning_effort=ai_config.veto_reasoning_effort,
        signal_veto_enabled=ai_config.signal_veto_enabled,
        bias_flip_confirmation_cycles=ai_config.bias_flip_confirmation_cycles,
        emission_decision_mode=instance.features.emission_decision,
        archetype_construction_mode=instance.features.archetype_construction,
        construction_params=construction_params,
        atr_provider=atr_provider,
        # P3 EMERGING advisory lives in fuse_panel, which ONLY this specialist
        # orchestrator runs — and this orchestrator IS the sole production bias
        # path, so these are live production flags (see config.py). Threaded here
        # alone; the prod/raw and shadow-compare orchestrators never fuse a panel.
        flow_emerging_enabled=ai_config.flow_emerging_enabled,
        flow_emerging_counts_lone_leg=ai_config.flow_emerging_counts_lone_leg,
        # Plan 3 §1.9 MECH DIRECTIVE mode. This specialist orchestrator owns both
        # bias-cycle methods (_build_specialist_bias_cycle + generate_specialist_
        # shadow_cycle), the SOLE producers of a mech directive; threaded here alone.
        brief_mode=ai_config.brief_mode,
        # Phase 4a: which findings the mech directive votes on. Threaded here for
        # the same reason as brief_mode — this orchestrator is the sole directive
        # producer. Off ⇒ classifiers still run and log parity, nothing votes.
        mech_dimensions_enabled=ai_config.mech_dimensions_enabled,
        value_reject_detector_active=ai_config.value_reject_enabled,
        repo_binding=specialist_binding,
        external_brief_cache=False,  # GENERATES its own fused brief
        brief_source=orchestrator,   # CONTROL reads prod's raw-data directive
        specialist_runtime=SpecialistRuntime(
            orchestrator,
            _spec_runtime_cfg,
            _specialist_history_provider,
            # Per-product co-location grid (council #11): heatmap.cluster_ticks ×
            # spec.tick_size (GC 20 × 0.10 = $2.0, byte-identical; ES/NQ 0.25-tick).
            level_grid=heatmap_config.cluster_ticks * product_spec.tick_size,
        ),
    )
    logger.info(
        "Specialist orchestrator constructed (fused brief is the sole bias path, "
        "model=%s)",
        ai_config.specialist_model,
    )
    _specialist_probe_runtime = getattr(
        specialist_shadow_orchestrator, "_specialist_runtime", None
    )
    # Council #1: the probe issues a REAL completion and refuses to start on
    # failure. That is right while the LLM panel is the sole bias source, and
    # exactly wrong once it is not: with specialists off and the mechanical
    # classifiers serving, a dead specialist model is no longer fatal — nothing
    # asks it anything — yet an unreachable provider still blocked boot and the
    # error text sent the operator to fix AI_SPECIALIST_MODEL, a variable their
    # own config had already taken out of the path. The no-LLM configuration
    # could not boot without a live LLM.
    #
    # Gated on the panel producer, NOT on the mech flag alone: with both off
    # there is no bias source at all, and the probe's refusal is the correct
    # loud failure rather than a silent one.
    if not ai_config.specialist_enabled and ai_config.mech_dimensions_enabled:
        logger.info(
            "Specialist startup probe SKIPPED: AI_SPECIALIST_ENABLED is false and "
            "the mechanical dimensions are serving the panel, so no specialist "
            "model is on the bias path and its reachability is not a start gate"
        )
    elif _specialist_probe_runtime is not None:
        # ``probe_model`` is best-effort and never raises (it catches every
        # failure and returns False), so the return value — not an exception — is
        # authoritative. The fused brief is the SOLE production bias source for
        # both macro and micro, so an unreachable specialist model at startup is
        # FATAL: refuse to start rather than silently stalling every 10-minute
        # signal slot or emitting a degenerate directive.
        try:
            probe_ok = await _specialist_probe_runtime.probe_model()
        except Exception:
            probe_ok = False
            logger.warning("Specialist startup probe raised", exc_info=True)
        if not probe_ok:
            raise RuntimeError(
                "Specialist startup probe FAILED — refusing to start with an "
                "unreachable specialist model (the fused brief is the sole "
                "production bias source, so a dead probe would stall every signal "
                "slot). Fix AI_SPECIALIST_MODEL/AI_SPECIALIST_PROVIDER."
            )

    # Deploys always restart containers and ``_active_signals`` is in-memory, so
    # re-seed the TARGET_HIT / STOP_HIT lifecycle from recent ACTIVE rows on boot
    # (best-effort — returns 0 on any load failure).
    rehydrated_signals = await orchestrator.rehydrate_active_signals()
    logger.info("Rehydrated %d active signal(s) from persistence on boot", rehydrated_signals)

    # ── 11. Telegram bot ────────────────────────────────────────────────────
    from .telegram.bot import BookSmartBot

    # Telegram delivery is driven by the profile: group/chat id + runtime mode
    # from the instance, and the per-category thread ids from the resolved
    # delivery whitelist (profile ids, env-overridden per whitelist category; a
    # category absent from the whitelist resolves to None → suppressed at the
    # send choke point). ``mode: observe`` suppresses every send. The per-product
    # bot TOKEN still comes from env (TelegramConfig).
    bot = BookSmartBot(
        token=tg_config.bot_token,
        group_id=instance.delivery.chat_id,
        mode=instance.mode,
        liquidity_thread_id=delivery_threads["liquidity"],
        key_levels_thread_id=delivery_threads["key_levels"],
        signals_thread_id=delivery_threads["signals"],
        signals_staging_thread_id=delivery_threads["signals_staging"],
        svi_thread_id=delivery_threads["svi"],
        delta_thread_id=delivery_threads["delta"],
        liquidity_marker_thread_id=delivery_threads["liquidity_marker"],
        hedging_thread_id=delivery_threads["hedging"],
        hedging_0dte_thread_id=delivery_threads["hedging_0dte"],
        large_trades_thread_id=delivery_threads["large_trades"],
        absorption_thread_id=delivery_threads["absorption"],
        monitoring_thread_id=delivery_threads["monitoring"],
        uoa_thread_id=delivery_threads["uoa"],
        briefs_thread_id=delivery_threads["briefs"],
        news_thread_id=delivery_threads["news"],
        brief_title=brief_title,
        key_level_bucket_ticks=heatmap.config.cluster_ticks,
        price_tick_size=heatmap.config.tick_size,
        on_large_trade_threshold_update=large_trades.set_threshold_contracts,
        on_key_level_bucket_ticks_update=heatmap.set_cluster_ticks,
        orchestrator=orchestrator,
        killzone_scheduler=killzones,
    )

    from .monitoring.registry import MetricsRegistry
    from .monitoring.service import MonitoringService

    metrics_registry = MetricsRegistry()
    monitoring = MonitoringService(
        bot=bot,
        registry=metrics_registry,
        feed=feed,
        orchestrator=orchestrator,
        options_feed=options_feed,
        recorder=capture_recorder,
        # A-D28 site 4: the OBJECT, not the flag-bound name.
        # ``_collect_recorder_metric`` returns early on a None writer, so
        # heatmap-only mode would otherwise report no recorder gauge at all,
        # ``rows_dropped`` included.
        batch_writer=writer,
        db_growth_warn_gb_per_day=settings.db_growth_warn_gb_per_day,
        instrument=product_spec.root_symbol,
    )

    # Wire pipeline-duration WARNINGs from the options engine (built earlier,
    # before monitoring existed) into this service (2026-06-09 slow-consumer
    # incident: a slow 30-min run must alert, not just log).
    options.monitoring = monitoring

    from .core.scheduler import Scheduler

    scheduler = Scheduler()
    ws_server.set_brief_deps(orchestrator, bot, killzones, active_instrument)

    default_manual_brief_trigger_file = os.path.join(
        settings.data_root,
        "runtime_triggers",
        "brief_now.txt",
    )
    manual_brief_trigger_file = os.getenv(
        "MANUAL_BRIEF_TRIGGER_FILE",
        default_manual_brief_trigger_file,
    )
    manual_brief_trigger_enabled = os.getenv(
        "MANUAL_BRIEF_TRIGGER_ENABLED",
        "1",
    ).strip().lower() not in {"0", "false", "off", "no"}
    try:
        manual_brief_poll_seconds = max(
            1,
            int(os.getenv("MANUAL_BRIEF_TRIGGER_POLL_SECONDS", "2")),
        )
    except ValueError:
        manual_brief_poll_seconds = 2
        logger.warning(
            "Invalid MANUAL_BRIEF_TRIGGER_POLL_SECONDS value; using default=%d",
            manual_brief_poll_seconds,
        )

    try:
        pre_killzone_safety_rebuild_minutes = max(
            5,
            int(
                os.getenv(
                    "PRE_KILLZONE_BRIEF_SAFETY_REBUILD_MINUTES",
                    str(_PRE_KILLZONE_BRIEF_SAFETY_REBUILD_DEFAULT_MINUTES),
                )
            ),
        )
    except ValueError:
        pre_killzone_safety_rebuild_minutes = _PRE_KILLZONE_BRIEF_SAFETY_REBUILD_DEFAULT_MINUTES
        logger.warning(
            "Invalid PRE_KILLZONE_BRIEF_SAFETY_REBUILD_MINUTES value; using default=%d",
            pre_killzone_safety_rebuild_minutes,
        )

    trigger_dir = os.path.dirname(manual_brief_trigger_file)
    if trigger_dir:
        os.makedirs(trigger_dir, exist_ok=True)

    brief_generation_lock = asyncio.Lock()
    # Occurrences ((label, source-tz date)) whose brief was actually delivered to
    # Telegram. Lets a safety refresh self-heal into the public anchor when a
    # broadcast never fired (e.g. the scheduler stalled after a host suspend).
    _broadcast_anchor_keys: set[tuple[str, str]] = set()
    # Serializes weekly-brief generation so the Sunday cron and the periodic
    # catch-up cannot both emit a weekly for the same slot.
    weekly_generation_lock = asyncio.Lock()
    daily_generation_lock = asyncio.Lock()

    async def _broadcast_brief_fallback_alert_if_needed(
        alert_text: str | None,
        *,
        trigger_source: str,
        label: str,
    ) -> None:
        if not alert_text:
            return
        from .telegram.formatters import format_brief_fallback_alert

        try:
            await bot.broadcast_brief_alert(format_brief_fallback_alert(alert_text))
            logger.warning(
                "Brief fallback alert sent: source=%s label=%s",
                trigger_source,
                label,
            )
        except Exception:
            logger.exception(
                "Failed to send brief fallback alert: source=%s label=%s",
                trigger_source,
                label,
            )

    async def _broadcast_macro_fallback_alert_if_needed(
        alert_text: str | None,
        *,
        instrument: str,
        label: str,
    ) -> None:
        """Surface a macro-stage fallback so operators see silent provider drift.

        Macro fallback alerts piggyback on the brief alert channel because they
        share an operator audience and the brief alert thread is already wired
        up. The alert text is produced when the orchestrator generates the
        canonical brief on a cold-start cache miss (surfaced via the signal's
        ``macro_fallback_alert``).
        """
        if not alert_text:
            return
        from .telegram.formatters import format_brief_fallback_alert

        try:
            await bot.broadcast_brief_alert(format_brief_fallback_alert(alert_text))
            logger.warning(
                "Macro fallback alert sent: instrument=%s label=%s",
                instrument,
                label,
            )
        except Exception:
            logger.exception(
                "Failed to send macro fallback alert: instrument=%s label=%s",
                instrument,
                label,
            )

    async def _publish_market_brief_result(
        brief_result,
        *,
        label: str,
        trigger_source: str,
        is_catch_up: bool = False,
        is_refresh: bool = False,
        broadcast: bool = True,
        anchor_iso: str | None = None,
    ) -> int | None:
        from .briefs.formatting import (
            compress_brief_to_digest,
            prepend_market_brief_prefix,
            resolve_brief_session,
        )
        from .briefs.repository import save_brief
        from .core.types import MarketBriefEvent
        from .killzones.scheduler import KILLZONE_SOURCE_TZ

        await _broadcast_brief_fallback_alert_if_needed(
            brief_result.fallback_alert,
            trigger_source=trigger_source,
            label=label,
        )

        digest = compress_brief_to_digest(brief_result.content)
        now = datetime.now(timezone.utc)
        content = prepend_market_brief_prefix(
            digest,
            generated_at=now,
            label=label,
            is_catch_up=is_catch_up,
            is_refresh=is_refresh,
        )
        session = resolve_brief_session(
            label,
            default_session=killzones.get_current_session(),
        )
        brief_id = await save_brief(
            content=content,
            session=session,
        )

        event = MarketBriefEvent(
            content=content,
            timestamp=now,
            brief_id=brief_id,
        )
        await event_bus.publish(event)

        if anchor_iso is not None:
            anchor_dt = datetime.fromisoformat(anchor_iso)
            if anchor_dt.tzinfo is None:
                anchor_dt = anchor_dt.replace(tzinfo=timezone.utc)
        else:
            anchor_dt = now
        anchor_key = (
            label,
            anchor_dt.astimezone(KILLZONE_SOURCE_TZ).date().isoformat(),
        )
        if not broadcast and is_refresh and anchor_key not in _broadcast_anchor_keys:
            broadcast = True
            logger.warning(
                "Refresh promoted to broadcast (no anchor delivered yet): "
                "source=%s label=%s",
                trigger_source,
                label,
            )

        if broadcast:
            delivered = await bot.broadcast_brief(content)
            if delivered:
                _broadcast_anchor_keys.add(anchor_key)
                logger.info(
                    "Market brief sent: source=%s label=%s id=%d",
                    trigger_source,
                    label,
                    brief_id,
                )
            else:
                logger.warning(
                    "Market brief delivery FAILED (saved id=%d, not broadcast): "
                    "source=%s label=%s",
                    brief_id,
                    trigger_source,
                    label,
                )
                from .signals.brief_failures import (
                    FAILURE_SOURCE_CATCH_UP,
                    FAILURE_SOURCE_MANUAL,
                    FAILURE_SOURCE_PRE_KILLZONE,
                    record_brief_failure,
                )
                _delivery_src = (
                    FAILURE_SOURCE_CATCH_UP
                    if "catch_up" in trigger_source or "missed_job" in trigger_source
                    else FAILURE_SOURCE_MANUAL
                    if trigger_source == _DEFAULT_MANUAL_BRIEF_TRIGGER_REASON
                    else FAILURE_SOURCE_PRE_KILLZONE
                )
                await record_brief_failure(
                    failure_source=_delivery_src,
                    failure_reason="telegram_send_failed",
                    trigger_source=trigger_source,
                )
        else:
            logger.info(
                "Market brief generated (broadcast muted): source=%s label=%s id=%d",
                trigger_source,
                label,
                brief_id,
            )
        return brief_id

    async def _latest_daily_content(before: datetime | None = None) -> str | None:
        try:
            from .briefs.repository import get_latest_daily_brief

            row = await get_latest_daily_brief(before=before)
        except Exception:
            logger.warning("Failed to load latest daily brief", exc_info=True)
            return None
        if not row:
            return None
        return row.get("content")

    async def generate_daily_brief(
        *,
        ctx: dict | None,
        trigger_source: str,
        session_date: date,
        session_start: datetime,
        session_end: datetime,
    ) -> int | None:
        """Generate, persist, publish, and broadcast one end-of-session daily brief."""
        from .briefs.formatting import resolve_brief_session
        from .briefs.repository import (
            daily_brief_exists_for_date,
            get_briefs_between,
            get_latest_daily_brief,
            save_brief,
        )
        from .core.types import MarketBriefEvent

        if ctx is None:
            logger.warning(
                "Daily brief skipped: no pre-reset context captured (source=%s)",
                trigger_source,
            )
            return None

        now = datetime.now(timezone.utc)
        async with daily_generation_lock:
            if await daily_brief_exists_for_date(session_date):
                logger.info(
                    "Daily brief already present for %s - skipping duplicate (source=%s)",
                    session_date,
                    trigger_source,
                )
                return None

            source_briefs = [
                b
                for b in await get_briefs_between(
                    session_start,
                    session_end,
                    brief_type="market",
                )
                if not b.get("is_weekly")
            ]
            prior_daily = await get_latest_daily_brief(before=session_start)
            logger.info(
                "Daily brief: generating for %s (%d intraday notes, source=%s, start=%s end=%s)",
                session_date,
                len(source_briefs),
                trigger_source,
                session_start.isoformat(),
                session_end.isoformat(),
            )

            daily_result = await orchestrator.generate_daily_brief_result(
                active_instrument,
                ctx=ctx,
                hourly_briefs=source_briefs,
                prior_daily=prior_daily,
            )
            if daily_result is None:
                logger.warning("Daily brief generation returned None (source=%s)", trigger_source)
                from .signals.brief_failures import FAILURE_SOURCE_DAILY, record_brief_failure

                await record_brief_failure(
                    failure_source=FAILURE_SOURCE_DAILY,
                    failure_reason="generate_daily_brief_result_returned_none",
                    trigger_source=trigger_source,
                )
                return None

            await _broadcast_brief_fallback_alert_if_needed(
                daily_result.fallback_alert,
                trigger_source=trigger_source,
                label="DAILY",
            )
            content = daily_result.content
            brief_id = await save_brief(
                content=content,
                session=resolve_brief_session("DAILY", default_session=killzones.get_current_session()),
                brief_type="daily",
            )
            await event_bus.publish(
                MarketBriefEvent(
                    content=content,
                    timestamp=now,
                    brief_id=brief_id,
                )
            )
            from .telegram.formatters import format_brief_message

            delivered = await bot.broadcast_brief(
                format_brief_message(content, title=daily_brief_title)
            )
            if delivered:
                logger.info(
                    "Daily brief sent (id=%d, source=%s, intraday_notes=%d)",
                    brief_id,
                    trigger_source,
                    len(source_briefs),
                )
            else:
                logger.warning(
                    "Daily brief delivery FAILED (saved id=%d, not broadcast, source=%s)",
                    brief_id,
                    trigger_source,
                )
                from .signals.brief_failures import FAILURE_SOURCE_DAILY, record_brief_failure

                await record_brief_failure(
                    failure_source=FAILURE_SOURCE_DAILY,
                    failure_reason="telegram_send_failed",
                    trigger_source=trigger_source,
                )
            return brief_id

    async def generate_market_brief(
        *,
        label: str,
        trigger_source: str,
        is_catch_up: bool = False,
        is_refresh: bool = False,
        broadcast: bool = True,
        anchor_iso: str | None = None,
    ) -> int | None:
        async with brief_generation_lock:
            logger.info(
                "Market brief trigger fired: source=%s label=%s catch_up=%s",
                trigger_source,
                label,
                is_catch_up,
            )

            previous_daily = await _latest_daily_content(datetime.now(timezone.utc))
            brief_result = await orchestrator.generate_brief_result(
                active_instrument,
                previous_daily=previous_daily,
            )
            if brief_result is None:
                logger.warning(
                    "Market brief generation returned None: source=%s label=%s",
                    trigger_source,
                    label,
                )
                from .signals.brief_failures import (
                    FAILURE_SOURCE_CATCH_UP,
                    FAILURE_SOURCE_MANUAL,
                    FAILURE_SOURCE_PRE_KILLZONE,
                    record_brief_failure,
                )
                _src = (
                    FAILURE_SOURCE_CATCH_UP if "catch_up" in trigger_source or "missed_job" in trigger_source
                    else FAILURE_SOURCE_MANUAL if trigger_source == _DEFAULT_MANUAL_BRIEF_TRIGGER_REASON
                    else FAILURE_SOURCE_PRE_KILLZONE
                )
                await record_brief_failure(
                    failure_source=_src,
                    failure_reason="generate_brief_result_returned_none",
                    trigger_source=trigger_source,
                )
                return None
            return await _publish_market_brief_result(
                brief_result,
                label=label,
                trigger_source=trigger_source,
                is_catch_up=is_catch_up,
                is_refresh=is_refresh,
                broadcast=broadcast,
                anchor_iso=anchor_iso,
            )

    async def generate_bias_brief(
        *,
        source_label: str,
        trigger_source: str,
        is_catch_up: bool = False,
        is_refresh: bool = False,
        broadcast: bool = True,
        anchor_iso: str | None = None,
    ) -> int | None:
        """Generate the specialist-fused bias brief (the sole production path).

        ``source_label`` is the trigger identity carried through to the snapshot's
        ``source_killzone`` field and the brief's session label — an
        hour bucket (e.g. ``"H14"``), the session-open sentinel ``"H_OPEN"``, or
        ``"MANUAL"``. The fused panel feeds both this brief (macro) and every
        10-min signal slot (micro).
        """
        async with brief_generation_lock:
            logger.info(
                "Specialist bias brief trigger fired: source=%s label=%s catch_up=%s",
                trigger_source,
                source_label,
                is_catch_up,
            )
            if specialist_shadow_orchestrator is None:
                logger.error(
                    "Specialist bias brief requested with no specialist orchestrator: "
                    "source=%s label=%s",
                    trigger_source,
                    source_label,
                )
                return None

            build = await specialist_shadow_orchestrator.generate_specialist_live_bias(
                active_instrument,
                source_killzone=source_label,
                session=killzones.get_current_session(),
                monitoring=monitoring,
                previous_daily=await _latest_daily_content(datetime.now(timezone.utc)),
            )
            if build is None:
                from .signals.brief_failures import (
                    FAILURE_SOURCE_CATCH_UP,
                    FAILURE_SOURCE_PRE_KILLZONE,
                    record_brief_failure,
                )

                logger.warning(
                    "Specialist bias brief generation returned None: source=%s label=%s",
                    trigger_source,
                    source_label,
                )
                await record_brief_failure(
                    failure_source=(
                        FAILURE_SOURCE_CATCH_UP
                        if "catch_up" in trigger_source or "missed_job" in trigger_source
                        else FAILURE_SOURCE_PRE_KILLZONE
                    ),
                    failure_reason="generate_specialist_live_bias_returned_none",
                    trigger_source=trigger_source,
                )
                return None

            brief_id = await _publish_market_brief_result(
                build.brief_result,
                label=source_label,
                trigger_source=trigger_source,
                is_catch_up=is_catch_up,
                is_refresh=is_refresh,
                broadcast=broadcast,
                anchor_iso=anchor_iso,
            )
            if brief_id is not None:
                orchestrator.install_live_specialist_bias(build.snapshot)
            return brief_id

    def _on_brief_job_missed(job_id: str, scheduled_run_time: datetime | None):
        scheduled_text = scheduled_run_time.isoformat() if scheduled_run_time is not None else "<unknown>"

        if job_id == "hourly_market_brief":
            source_hour = (
                scheduled_run_time.astimezone(timezone.utc).hour
                if scheduled_run_time is not None
                else datetime.now(timezone.utc).hour
            )
            label = f"H{source_hour:02d}"
            logger.warning(
                "Hourly market brief MISSED: job_id=%s scheduled=%s - generating catch-up",
                job_id,
                scheduled_text,
            )
            return generate_hourly_brief(
                source_label=label,
                trigger_source=f"missed_job:{job_id}",
                is_catch_up=True,
            )

        if job_id in ("session_open_brief_dst", "session_open_brief_std"):
            logger.warning(
                "Session-open market brief MISSED: job_id=%s scheduled=%s - generating catch-up",
                job_id,
                scheduled_text,
            )
            return generate_hourly_brief(
                source_label="H_OPEN",
                trigger_source=f"missed_job:{job_id}",
                is_catch_up=True,
            )

        if job_id in ("delta_reset_dst", "delta_reset_std"):
            # A missed reset means the indicator wipe and end-of-session daily
            # brief were skipped. Use APScheduler's scheduled timestamp as the
            # close boundary so a late listener still targets the just-closed
            # session; daily_brief_exists_for_date keeps delivery idempotent if
            # another recovery path already won.
            logger.warning(
                "Daily session reset MISSED: job_id=%s scheduled=%s - running catch-up reset",
                job_id,
                scheduled_text,
            )
            return reset_delta_session(
                close_time=scheduled_run_time,
                trigger_source=f"missed_job:{job_id}",
            )

        return None

    scheduler.add_missed_job_listener(_on_brief_job_missed)

    async def manual_brief_trigger_loop() -> None:
        while True:
            try:
                trigger_reason = _consume_manual_brief_trigger_file(manual_brief_trigger_file)
                if trigger_reason is not None:
                    logger.info(
                        "Manual brief trigger consumed: file=%s reason=%s",
                        manual_brief_trigger_file,
                        trigger_reason,
                    )
                    # Routed through the specialist-fused path so a manual brief is
                    # panel-constrained and installs a fresh live snapshot, matching
                    # an hourly brief (the legacy generate_market_brief plain path is
                    # now shadow/disconnected).
                    await generate_bias_brief(
                        source_label="MANUAL",
                        trigger_source=f"manual_file:{trigger_reason}",
                    )
            except Exception:
                logger.exception("Error in manual brief trigger loop")

            await asyncio.sleep(manual_brief_poll_seconds)

    async def run_startup_recovery() -> None:
        from .backfill import BackfillOrchestrator
        from .briefs.repository import get_briefs_for_date
        from .feeds.nats_feed import NatsFeed

        if not isinstance(feed, NatsFeed):
            logger.info("Startup recovery skipped: feed_mode=%s", settings.feed_mode.value)
            return

        nats_client = getattr(feed, "nats_client", None)
        if nats_client is None or not nats_client.is_connected:
            logger.warning(
                "Startup recovery skipped: NATS not connected, bridge unreachable"
            )
            return

        # Wait for bridge to report STREAMING/CONNECTED before sending commands
        bridge_ready = await feed.wait_for_bridge_ready(timeout=15.0)
        if not bridge_ready:
            logger.warning(
                "Startup recovery skipped: bridge not ready within 15s"
            )
            return

        now_utc = datetime.now(timezone.utc)
        if bar_repo is None or batch_writer is None or capture_recorder is None:
            logger.info(
                "Startup recovery skipped: backfill dependencies unavailable "
                "bar_repo=%s batch_writer=%s recorder=%s",
                bar_repo is not None,
                batch_writer is not None,
                capture_recorder is not None,
            )
            return

        if capture_recorder.started_at is None:
            logger.info("Startup recovery skipped: recorder capture-start unavailable")
            return

        backfill = BackfillOrchestrator(
            nats_client,
            bar_repo,
            get_pg_session,
            capture_recorder,
            settings,
            batch_writer,
        )

        try:
            gaps = await backfill.compute_gaps(now_utc)
            backfill_stats = await backfill.fill(gaps)
            monitoring.set_backfill_metrics(
                gaps_found=backfill_stats.gaps_found,
                chunks_fetched=backfill_stats.chunks_fetched,
                chunks_failed=backfill_stats.chunks_failed,
                chunks_skipped_live=backfill_stats.chunks_skipped_live,
                duration_seconds=backfill_stats.duration_seconds,
                synthetic_trades_written=backfill_stats.synthetic_trades_written,
            )
            if backfill_stats.gaps_found > 0:
                await bot.broadcast_monitoring(
                    "Backfill: "
                    f"{backfill_stats.gaps_found} gaps, "
                    f"{backfill_stats.minute_bars_written} bars, "
                    f"{backfill_stats.synthetic_trades_written} synthetic trades, "
                    f"{backfill_stats.duration_seconds:.1f} s"
                )
        except Exception:
            logger.exception("Startup recovery: backfill failed")

        try:
            reconciled = await backfill.reconcile_minute_bar_coverage(now_utc)
            if reconciled:
                logger.info(
                    "Startup recovery: reconciled %d minute-bar coverage span(s) "
                    "for out-of-band backfilled bars",
                    reconciled,
                )
        except Exception:
            logger.exception("Startup recovery: coverage reconcile failed")

        try:
            await backfill.maintain_daily_bars(now_utc)
        except Exception:
            logger.exception("Startup recovery: daily-bar maintenance failed")

        # Catch-up brief: after data recovery, generate a brief via the normal
        # hourly path when none exists yet for the current UTC hour (the hourly
        # generator self-skips when GC is closed and installs a fresh specialist
        # snapshot).
        try:
            briefs_today = await get_briefs_for_date(now_utc.date())
        except Exception:
            logger.exception(
                "Startup recovery: failed to read existing briefs for catch-up dedupe"
            )
            briefs_today = []

        def _generated_in_current_hour(brief: dict) -> bool:
            generated_at = brief.get("generated_at")
            if generated_at is None:
                return False
            ts = _as_utc(generated_at).astimezone(timezone.utc)
            return (ts.date(), ts.hour) == (now_utc.date(), now_utc.hour)

        if any(_generated_in_current_hour(brief) for brief in briefs_today):
            logger.info(
                "Startup recovery: market brief already exists for the current hour, "
                "skipping catch-up brief"
            )
            return

        logger.warning(
            "Startup recovery: no market brief for the current hour - generating "
            "hourly catch-up"
        )
        try:
            await generate_hourly_brief(
                trigger_source=f"startup_recovery:{now_utc.isoformat()}",
                is_catch_up=True,
            )
        except Exception:
            logger.exception("Startup recovery: catch-up brief generation failed")

    # Options scheduling: only schedule polling for non-streaming feeds (CBOE)
    # Streaming feeds (Rithmic) handle their own scheduling via subscribe_chain/stream
    if options_feed and not options_feed.is_streaming():
        # Poll cadence single-sourced from OptionsEngineConfig.fetch_interval_min —
        # replaces the old hardcode. The template pins (gc-default 30, ES/NQ 10) are
        # NOT the live cadence: OPTIONS_FETCH_INTERVAL_MIN wins over them (see the
        # precedence block where options_config is built), and production ES polled
        # 19:07 / 19:27 / 19:47 on 2026-08-13, so the live figure there is 20.
        fetch_interval = options_config.fetch_interval_min
        from .options.feeds.cboe_feed import CboeOptionsFeed

        if isinstance(options_feed, CboeOptionsFeed) and options_feed.rth_only:
            # NQ (rth_only CBOE): the NDX map is RTH-only, so gate polls to
            # RTH±15min — an off-hours poll is wasted (§5.7(6)).
            async def _run_options_poll() -> None:
                if options_feed.is_poll_window_open():
                    await options.run()

            _options_poll_job = _run_options_poll
        else:
            _options_poll_job = options.run
        # Phase offset (2026-07-27): ES and NQ come up from one `compose up`, so
        # both added options_fetch in the same second and every fire landed on the
        # same instant — the CBOE run is a 4-7 min GIL-bound compute, and the two
        # computing together starved the NATS read path badly enough for the
        # server to cut the feed three times in four minutes (against once in the
        # preceding two hours of ES computing alone).
        _phase_min = (_oe_tmpl.fetch_phase_offset_min if _oe_tmpl else None) or 0
        phase_offset_sec = _options_poll_phase_offset_sec(_phase_min, fetch_interval)
        if _phase_min and not phase_offset_sec:
            logger.warning(
                "Options poll phase offset %d min is a multiple of the %d min interval "
                "— phase unshifted; this product's polls collide with the other's",
                _phase_min,
                fetch_interval,
            )
        scheduler.add_interval_job(
            _options_poll_job,
            minutes=fetch_interval,
            job_id="options_fetch",
            phase_offset_seconds=phase_offset_sec,
        )
        logger.info(
            "Options polling scheduled: every %d min (phase +%d min)",
            fetch_interval,
            phase_offset_sec // 60,
        )

    async def _broadcast_macro_actual_update(event: dict) -> None:
        from .telegram.formatters import format_macro_release_update

        if not calendar.mark_actual_posted(event):
            return
        await bot.broadcast_news(format_macro_release_update(event))
        logger.info(
            "Macro actual posted: %s (%s)",
            event.get("event_name", "unknown"),
            event.get("event_date", ""),
        )

    def _collect_release_days(events: list[dict]) -> list[str]:
        days = {
            str(ev.get("event_date") or "").strip()
            for ev in events
            if str(ev.get("event_date") or "").strip()
        }
        return sorted(days)

    async def publish_unposted_macro_actuals() -> int:
        posted = 0
        pending = sorted(
            calendar.get_unposted_actual_events(),
            key=lambda ev: (
                str(ev.get("event_date") or ""),
                str(ev.get("event_time") or ""),
                str(ev.get("event_name") or ""),
            ),
        )
        for event in pending:
            try:
                await _broadcast_macro_actual_update(event)
                posted += 1
            except Exception:
                logger.exception("Failed publishing pending macro actual update")
        return posted

    async def run_macro_actual_sweep(day: str | None = None) -> None:
        checked = await calendar.sweep_actuals_for_day(day)
        posted = await publish_unposted_macro_actuals()
        logger.info("Macro actual sweep complete: day=%s checked=%d", day or "today", checked)
        if posted:
            logger.info("Macro actual sweep posted updates: day=%s posted=%d", day or "today", posted)

    def schedule_macro_actual_day_sweeps(events: list[dict]) -> None:
        removed = scheduler.remove_jobs_with_prefix(_MACRO_ACTUAL_SWEEP_JOB_PREFIX)
        release_days = _collect_release_days(events)
        now = datetime.now(timezone.utc)
        scheduled = 0
        for release_day_str in release_days:
            try:
                release_day = date.fromisoformat(release_day_str)
            except ValueError:
                continue
            for hour in (0, 6, 12, 18):
                run_at = datetime.combine(
                    release_day,
                    time(hour=hour, minute=15),
                    tzinfo=timezone.utc,
                )
                if run_at < (now - timedelta(minutes=1)):
                    continue
                scheduler.add_date_job(
                    run_macro_actual_sweep,
                    run_date=run_at,
                    job_id=f"{_MACRO_ACTUAL_SWEEP_JOB_PREFIX}{release_day_str}_{hour:02d}",
                    kwargs={"day": release_day_str},
                )
                scheduled += 1
        if removed or scheduled:
            logger.info(
                "Macro actual sweep schedule rebuilt: removed=%d scheduled=%d days=%d",
                removed,
                scheduled,
                len(release_days),
            )

    async def refresh_calendar_daily() -> None:
        await calendar.daily_refresh()
        if news_broadcast_enabled:
            upcoming = await calendar.get_upcoming(hours=24 * 7)
            schedule_macro_actual_day_sweeps(upcoming)

    async def publish_weekly_macro_schedule() -> None:
        upcoming = await calendar.get_upcoming(hours=24 * 7)
        schedule_macro_actual_day_sweeps(upcoming)
        week_key = calendar.current_week_key()
        if calendar.has_weekly_posted(week_key):
            logger.info("Weekly macro schedule already posted for %s", week_key)
            return
        await bot.broadcast_news(format_weekly_macro_releases(upcoming))
        calendar.mark_weekly_posted(week_key)
        logger.info("Weekly macro schedule posted to news thread (%d events)", len(upcoming))

    # Daily signal-attempts digest
    if bot:
        from .monitoring.signal_attempts_digest import publish_daily_digest

        async def _publish_signal_attempts_digest() -> None:
            await publish_daily_digest(bot)

        scheduler.add_cron_job(
            _publish_signal_attempts_digest,
            hour=0,
            minute=10,
            job_id="signal_attempts_digest",
        )

        # Daily specialist GO/NO-GO digest. Posts only when the configured
        # thread id is non-zero; no longer gated on the old shadow flag because
        # specialist live-bias rows are production lineage now.
        from .monitoring.specialist_findings_digest import (
            publish_specialist_digest,
        )

        async def _publish_specialist_digest() -> None:
            await publish_specialist_digest(
                bot,
                staging_thread_id=tg_config.signals_staging_thread_id,
            )

        scheduler.add_cron_job(
            _publish_specialist_digest,
            hour=0,
            minute=12,
            job_id="specialist_findings_digest",
        )

    # Breaking news fetch after session close: 21:00 UTC (DST) or 22:00 UTC (standard)
    async def fetch_breaking_news_scheduled():
        """Fetch breaking news — scheduled after futures session close."""
        now = datetime.now(timezone.utc)
        is_dst = _is_dst_active(now)
        expected_hour = 21 if is_dst else 22
        # Only run if we're in the correct DST window
        if now.hour == expected_hour:
            await calendar.fetch_breaking_news()
            headlines = calendar.get_breaking_news()
            if headlines:
                await bot.broadcast_news(format_breaking_news_digest(headlines))
                logger.info("Breaking news posted to news thread (%d headlines)", len(headlines))
            else:
                logger.info("Breaking news fetch returned no headlines")

    _register_news_jobs(
        scheduler,
        news_mode=instance.features.news,
        product=instance.product,
        refresh_calendar_daily=refresh_calendar_daily,
        publish_weekly_macro_schedule=publish_weekly_macro_schedule,
        fetch_breaking_news_scheduled=fetch_breaking_news_scheduled,
    )

    # End-of-day UOA volume recording: record session volumes into ADVFetcher
    # for the rolling 5-day baseline, then reset detector for next session.
    # Runs 5 min after session close to ensure all trades are processed.
    async def record_uoa_daily_volumes():
        """Record UOA session volumes and reset detector."""
        now = datetime.now(timezone.utc)
        is_dst = _is_dst_active(now)
        expected_hour = 21 if is_dst else 22
        if now.hour != expected_hour:
            return
        trade_date = now.date()
        volumes = uoa_detector.get_session_volumes()
        if volumes:
            session_premiums = {
                symbol: state.session_premium
                for symbol, state in uoa_detector._symbol_states.items()
                if state.session_volume > 0
            }
            adv_fetcher.record_session_volumes(
                volumes,
                trade_date=trade_date,
                session_premiums=session_premiums,
            )
            if batch_writer is not None:
                for row in adv_fetcher.export_state():
                    if row["trade_date"] != trade_date:
                        continue
                    batch_writer.add("uoa_adv_state", row)
            logger.info(
                "UOA end-of-day: recorded %d symbols, ADV source=%s (day %d)",
                len(volumes),
                adv_fetcher.source.value,
                adv_fetcher.days_of_data,
            )
        uoa_detector.reset_session()
        # Zero the feed's cached cumulative session volumes at the same boundary
        # so the new session doesn't carry yesterday's volume forward.
        if NatsOptionsFeed is not None and isinstance(options_feed, NatsOptionsFeed):
            options_feed.reset_session_volumes()

    scheduler.add_cron_job(record_uoa_daily_volumes, hour=21, minute=5, job_id="uoa_eod_dst")
    scheduler.add_cron_job(record_uoa_daily_volumes, hour=22, minute=5, job_id="uoa_eod_std")

    async def record_options_eod_oi():
        """Snapshot per-symbol EOD open interest into oi_daily (OI-shift baseline)."""
        now = datetime.now(timezone.utc)
        is_dst = _is_dst_active(now)
        expected_hour = 21 if is_dst else 22
        if now.hour != expected_hour or batch_writer is None:
            return
        chain = await options.get_latest_chain()
        if chain is None or not chain.quotes:
            logger.info("options.eod_oi_skipped: no latest chain")
            return
        observation_date = now.date()
        recorded = 0
        for q in chain.quotes:
            oi = int(q.open_interest or 0)
            if oi <= 0:
                continue
            batch_writer.add(
                "oi_daily",
                {
                    "symbol": q.symbol,
                    "underlying": q.underlying,
                    "strike": q.strike,
                    "option_type": q.option_type.value,
                    "expiration": q.expiration,
                    "observation_date": observation_date,
                    "open_interest": oi,
                },
            )
            recorded += 1
        logger.info(
            "options.eod_oi_recorded symbols=%d date=%s", recorded, observation_date
        )

    scheduler.add_cron_job(record_options_eod_oi, hour=21, minute=12, job_id="oi_eod_dst")
    scheduler.add_cron_job(record_options_eod_oi, hour=22, minute=12, job_id="oi_eod_std")

    async def reset_svi_session():
        """Reset SVI state at CME session boundary, then re-warm it.

        The wipe on its own leaves SVI below the warm-up gate across the 18:00 ET
        reopen — on ES, which needs 80k contracts at 1-2 buckets/hour overnight,
        for most of the session that follows. The re-seed replays the tape the
        reset just discarded, exactly as startup does.

        This cron fires inside the 17:00-18:00 ET break, which is also the
        cheapest moment to hold SEEDING_ACTIVE: it suppresses indicator
        broadcasts and persistence for the length of the replay, and there is
        no live tape to suppress. The contract-roll reset is deliberately left
        alone — a roll's new front month has no history worth replaying.
        """
        now = datetime.now(timezone.utc)
        is_dst = _is_dst_active(now)
        expected_hour = 21 if is_dst else 22
        if now.hour != expected_hour:
            return
        svi.reset_session()
        logger.info("SVI session reset (DST=%s)", is_dst)

        from .backfill import ReplaySeeder

        try:
            buckets = await asyncio.wait_for(
                ReplaySeeder(get_pg_session, replay_seeder_bundle, settings).reseed_svi(now),
                timeout=settings.seed_timeout_seconds,
            )
            logger.info("SVI session re-seeded buckets=%d", buckets)
        except asyncio.TimeoutError:
            # reseed_svi clears SEEDING_ACTIVE in its own finally on cancellation.
            logger.warning(
                "svi_reseed.timeout timeout_seconds=%d", settings.seed_timeout_seconds
            )
        except Exception:
            logger.warning("svi_reseed.failed", exc_info=True)

    scheduler.add_cron_job(reset_svi_session, hour=21, minute=0, job_id="svi_reset_dst")
    scheduler.add_cron_job(reset_svi_session, hour=22, minute=0, job_id="svi_reset_std")

    async def reset_delta_session(
        *,
        close_time: datetime | None = None,
        trigger_source: str = "daily_session_close",
    ):
        """Reset delta session CVD and volume profile at CME session boundary."""
        nonlocal last_hilo_recompute
        raw_now = close_time if close_time is not None else datetime.now(timezone.utc)
        now = raw_now if raw_now.tzinfo is not None else raw_now.replace(tzinfo=timezone.utc)
        now = now.astimezone(timezone.utc)
        is_dst = _is_dst_active(now)
        expected_hour = 21 if is_dst else 22
        if now.hour != expected_hour:
            return
        daily_session = _completed_gc_daily_session(now)
        daily_ctx = None
        if daily_session is not None:
            try:
                daily_ctx = await orchestrator.context.build_context(active_instrument)
            except Exception:
                logger.warning("daily_brief.context_capture_failed", exc_info=True)
        delta.reset_session(clear_windows=False)
        heatmap.reset_daily()  # clears the heatmap's hi/lo candidate cache
        level_reaction_monitor.reset_daily()
        episode_runner.reset_daily()  # the level grid it mirrors just cleared
        # Force a hi/lo recompute on the next session-monitor cadence so the new
        # trading date's daily extremes are picked up.
        last_hilo_recompute = None
        try:
            snap = volume_profile.snapshot(date=now.date(), instrument=active_symbol)
            if snap:
                await volume_profile_repo.save(snap)
                volume_profile.set_prior_day(snap)
                await _refresh_naked_pocs(active_symbol)
        except Exception:
            logger.warning("volume_profile.daily_snapshot_failed", exc_info=True)
        volume_profile.reset_session()
        absorption.reset_session()
        flow_absorption.reset_session()
        large_trades.reset_session()
        # Expected session-boundary wipe — tagged so it is distinguishable from
        # a reconnect incident and never counts toward the reconnect rate.
        monitoring.notify_indicator_reset("daily")
        logger.info("Indicator session reset (DST=%s)", is_dst)
        if daily_session is not None:
            session_date, session_start, session_end = daily_session
            await generate_daily_brief(
                ctx=daily_ctx,
                trigger_source=trigger_source,
                session_date=session_date,
                session_start=session_start,
                session_end=session_end,
            )
        else:
            logger.info(
                "Daily brief skipped: no completed %s session at reset time",
                product_spec.root_symbol,
            )

    scheduler.add_cron_job(reset_delta_session, hour=21, minute=0, job_id="delta_reset_dst")
    scheduler.add_cron_job(reset_delta_session, hour=22, minute=0, job_id="delta_reset_std")

    # ── Hourly market briefs ───────
    # Fires at the top of every hour 00:00–23:00 UTC (24 slots); generate_hourly_brief
    # no-ops via is_gc_market_open when GC is closed (weekends/holidays/the daily
    # maintenance break), so covering all 24 slots adds no churn while keeping the
    # 23:00 UTC standard-time reopen (18:00 EST) and the open 23:00 UTC DST hour
    # (19:00 EDT) that the old 0-22 window silently dropped. The fused specialist
    # panel feeds BOTH this brief (macro) and every 10-min signal slot (micro); the
    # paired session-open crons below still cover the STD/DST opens explicitly.
    _last_brief_generated_at: datetime | None = None

    async def generate_hourly_brief(
        *,
        source_label: str | None = None,
        trigger_source: str | None = None,
        is_catch_up: bool = False,
    ) -> int | None:
        """Generate one specialist-fused brief on the hourly cadence.

        ``source_label`` overrides the hour bucket (e.g. ``"H_OPEN"`` for the
        session-open brief, ``"MANUAL"`` for the file trigger). Defaults to the
        current UTC hour bucket ``H{HH}``. Skips when GC is closed. A
        ``_last_brief_generated_at`` guard (skip if a brief was generated in the
        last 5 min) dedups the session-open brief against the 22:00 summer slot.
        """
        nonlocal _last_brief_generated_at

        now = datetime.now(timezone.utc)
        if not active_market_hours.is_open(now):
            logger.info(
                "Hourly brief skipped: %s market closed (hour=%s)",
                product_spec.root_symbol,
                now.hour,
            )
            return None
        if (
            _last_brief_generated_at is not None
            and (now - _last_brief_generated_at).total_seconds() < 300
        ):
            logger.info(
                "Hourly brief skipped: a brief was generated <5m ago (dedup, hour=%s)",
                now.hour,
            )
            return None

        # Determine the label: an explicit override wins; otherwise auto-detect the
        # GC session-open slot (22:00 DST / 23:00 STD) and label it H_OPEN so the
        # attribution is consistent regardless of which cron won the lock. In
        # summer both the hourly (22:00) and session_open_brief_dst fire at 22:00;
        # this makes the surviving brief carry H_OPEN either way.
        if source_label:
            label = source_label
        else:
            open_hour = 22 if _is_dst_active(now) else 23
            label = "H_OPEN" if now.hour == open_hour else f"H{now.hour:02d}"
        brief_id = await generate_bias_brief(
            source_label=label,
            trigger_source=trigger_source or f"hourly:{label}",
            is_catch_up=is_catch_up,
        )
        if brief_id is not None:
            _last_brief_generated_at = now
        return brief_id

    async def generate_session_open_brief() -> None:
        """Fire the brief at GC session open (covers the winter 23:00-UTC gap).

        Paired DST/STD crons fire at 22:00 and 23:00 UTC; only the one matching
        the current DST state runs. Delegates to ``generate_hourly_brief`` with
        ``source_label="H_OPEN"``; its <5m dedup guard suppresses the redundant
        summer 22:00 fire against the hourly cron.
        """
        now = datetime.now(timezone.utc)
        is_dst = _is_dst_active(now)
        expected_hour = 22 if is_dst else 23
        if now.hour != expected_hour:
            return
        await generate_hourly_brief(source_label="H_OPEN")

    async def data_coverage_audit_scheduled() -> None:
        from .backfill import BackfillOrchestrator

        if not isinstance(feed, NatsFeed):
            logger.info("Data coverage audit skipped: feed_mode=%s", settings.feed_mode.value)
            return
        if bar_repo is None or batch_writer is None:
            logger.info(
                "Data coverage audit skipped: dependencies unavailable "
                "bar_repo=%s batch_writer=%s",
                bar_repo is not None,
                batch_writer is not None,
            )
            return

        nats_client = getattr(feed, "nats_client", None)
        if nats_client is None or not nats_client.is_connected:
            logger.warning("Data coverage audit skipped: NATS not connected")
            return

        try:
            bridge_ready = await feed.wait_for_bridge_ready(timeout=15.0)
            if not bridge_ready:
                logger.warning("Data coverage audit skipped: bridge not ready within 15s")
                return

            audit_now = datetime.now(timezone.utc)
            _, window_end = _coverage_audit_window(audit_now)
            audit_settings = SimpleNamespace(
                active_instrument=getattr(settings, "active_instrument", ""),
                backfill_lookback_days=1,
            )
            audit_backfill = BackfillOrchestrator(
                nats_client,
                bar_repo,
                get_pg_session,
                SimpleNamespace(started_at=window_end),
                audit_settings,
                batch_writer,
            )
            await run_data_coverage_audit(audit_backfill, bot, now=audit_now)
        except Exception:
            logger.exception("Data coverage audit failed")

    async def run_roll_gate_once(*, trigger: str) -> None:
        """One roll-gate evaluation, shared by the daily cron and the startup catch-up.

        Deliberately does NOT ride along inside ``run_startup_recovery``. That
        function returns early without a bar repository, a batch writer, a capture
        recorder or a recorder capture-start, and the gate needs none of the four:
        it asks the bridge for daily bars and writes a single row. Folding it in
        there would hand it four extra ways to silently never run, and a gate that
        never runs looks exactly like a gate that ran and found no crossover.
        """
        if not settings.roll_gate_enabled:
            # The rollout lever, and it is FIRST because everything below costs
            # something a disabled gate should not pay: wait_for_bridge_ready
            # alone spends fifteen seconds on a startup where the bridge is down.
            # Logged rather than silent, since a quiet skip cannot be told apart
            # from a gate that ran and found no crossover.
            logger.info("roll_gate.disabled trigger=%s", trigger)
            return

        from .core.contract_state import ContractStateStore
        from .core.roll_gate import DEFAULT_CONFIRM_SESSIONS, RollGate
        from .feeds.historical import HistoricalBarFetcher
        from .feeds.nats_feed import NatsFeed

        if not isinstance(feed, NatsFeed):
            # Replay and synthetic roll by polling check_for_roll, and D8 keeps the
            # confirmed tier shut for them precisely so that stays true.
            return

        nats_client = getattr(feed, "nats_client", None)
        if nats_client is None or not nats_client.is_connected:
            logger.warning("roll_gate.skipped reason=nats_down trigger=%s", trigger)
            return
        if not await feed.wait_for_bridge_ready(timeout=15.0):
            logger.warning("roll_gate.skipped reason=bridge_not_ready trigger=%s", trigger)
            return

        try:
            # D3's knob. Read here rather than declared on Settings, because the other
            # roll knobs (RITHMIC_ROLL_DAYS, RITHMIC_CONTRACT_OVERRIDE) are plain env
            # reads at their point of use and config.py carries no ROLL_ field at all.
            # Inside the try because bare int() raises on a typo, and outside it a
            # mistyped env var took down whichever caller ran the gate rather than
            # logging roll_gate.failed and leaving the contract where it was.
            sessions = int(os.getenv("ROLL_CONFIRM_SESSIONS", str(DEFAULT_CONFIRM_SESSIONS)))

            rolled = await RollGate(
                instrument_provider,
                store=ContractStateStore(session_factory=get_pg_session),
                fetcher=HistoricalBarFetcher(nats_client),
                sessions=sessions,
            ).run(datetime.now(timezone.utc))
        except Exception:
            logger.exception("roll_gate.failed trigger=%s", trigger)
            return

        if rolled:
            logger.info("roll_gate.committed instrument=%s trigger=%s", rolled, trigger)

    async def run_roll_gate_scheduled() -> None:
        if not _roll_gate_due(datetime.now(timezone.utc)):
            return
        await run_roll_gate_once(trigger="cron")

    async def retention_reconcile_scheduled() -> None:
        try:
            changed = await reconcile_retention_policies(get_pg_session, settings)
            if changed:
                logger.info(
                    "Retention reconcile updated %d table(s): %s",
                    len(changed),
                    ", ".join(changed),
                )
        except Exception:
            logger.exception("Retention reconcile failed")
        try:
            pruned = await prune_plain_tables(get_pg_session, settings)
            if pruned:
                logger.info(
                    "Plain-table prune removed %d row(s) across %d table(s)",
                    sum(pruned.values()),
                    len(pruned),
                )
        except Exception:
            logger.exception("Plain-table prune failed")

    scheduler.add_cron_job(
        data_coverage_audit_scheduled,
        hour=2,
        minute=0,
        job_id=_DATA_COVERAGE_AUDIT_JOB_ID,
    )
    _register_roll_gate_jobs(scheduler, run_roll_gate=run_roll_gate_scheduled)
    scheduler.add_cron_job(
        retention_reconcile_scheduled,
        day_of_week="sun",
        hour=2,
        minute=15,
        job_id=_RETENTION_RECONCILE_JOB_ID,
    )

    # Weekly brief generation: Sunday midday CAT (10:00 UTC)
    async def _generate_and_send_weekly(
        now: datetime,
        week_start: date,
        week_end: date,
        *,
        trigger_source: str,
    ) -> int | None:
        """Generate, persist, publish, and broadcast the weekly recap brief.

        Serialized under ``weekly_generation_lock`` with an in-lock existence
        re-check so the Sunday cron and the periodic catch-up cannot both emit
        a weekly for the same slot (the check-then-generate would otherwise race
        across the multi-second AI call). Skips weeks with no daily briefs so a
        fresh/empty database does not broadcast a recap of nothing.
        """
        from .briefs.formatting import prepend_weekly_brief_prefix, resolve_brief_session
        from .briefs.repository import (
            get_daily_briefs_for_week,
            save_brief,
            weekly_brief_exists_since,
        )

        boundary, _, _ = _weekly_brief_boundary_and_week(now)
        async with weekly_generation_lock:
            if await weekly_brief_exists_since(boundary):
                logger.info(
                    "Weekly brief already present since %s — skipping duplicate (source=%s)",
                    boundary.isoformat(),
                    trigger_source,
                )
                return None

            daily_briefs = await get_daily_briefs_for_week(week_start, week_end)
            if not daily_briefs:
                logger.warning(
                    "Weekly brief skipped: no daily briefs for %s to %s (source=%s)",
                    week_start,
                    week_end,
                    trigger_source,
                )
                return None
            logger.info(
                "Weekly brief: generating for %s to %s (%d daily briefs, source=%s)",
                week_start,
                week_end,
                len(daily_briefs),
                trigger_source,
            )

            weekly_result = await orchestrator.generate_weekly_brief_result(
                active_instrument, daily_briefs
            )
            if weekly_result is None:
                logger.warning("Weekly brief generation returned None (source=%s)", trigger_source)
                from .signals.brief_failures import FAILURE_SOURCE_WEEKLY, record_brief_failure

                await record_brief_failure(
                    failure_source=FAILURE_SOURCE_WEEKLY,
                    failure_reason="generate_weekly_brief_result_returned_none",
                    trigger_source=trigger_source,
                )
                return None

            await _broadcast_brief_fallback_alert_if_needed(
                weekly_result.fallback_alert,
                trigger_source=trigger_source,
                label="WEEKLY",
            )
            content = prepend_weekly_brief_prefix(
                weekly_result.content,
                week_start=week_start,
                week_end=week_end,
            )
            brief_id = await save_brief(
                content=content,
                session=resolve_brief_session("WEEKLY", default_session="NEW_YORK"),
                is_weekly=True,
                brief_type="weekly",
            )

            from .core.types import MarketBriefEvent as _MBE

            event = _MBE(
                content=content,
                timestamp=now,
                brief_id=brief_id,
                is_weekly=True,
            )
            await event_bus.publish(event)
            delivered = await bot.broadcast_brief(content)
            if delivered:
                logger.info(
                    "Weekly brief sent (id=%d, daily_briefs=%d, source=%s)",
                    brief_id,
                    len(daily_briefs),
                    trigger_source,
                )
            else:
                logger.warning(
                    "Weekly brief delivery FAILED (saved id=%d, not broadcast, source=%s)",
                    brief_id,
                    trigger_source,
                )
                from .signals.brief_failures import FAILURE_SOURCE_WEEKLY, record_brief_failure

                await record_brief_failure(
                    failure_source=FAILURE_SOURCE_WEEKLY,
                    failure_reason="telegram_send_failed",
                    trigger_source=trigger_source,
                )
            return brief_id

    async def generate_weekly_brief_scheduled():
        """Generate weekly recap brief on Sunday midday CAT."""
        now = datetime.now(timezone.utc)
        if not _weekly_market_brief_due(now):
            return

        from .briefs.repository import get_briefs_for_date

        if any(brief.get("is_weekly") for brief in await get_briefs_for_date(now.date())):
            logger.info("Weekly brief already generated today")
            return

        week_start, week_end = _completed_trading_week_for_weekly_brief(now)
        await _generate_and_send_weekly(
            now, week_start, week_end, trigger_source="weekly_schedule"
        )

    async def weekly_brief_catch_up() -> None:
        """Generate the most recent week's recap if its Sunday 10:00 UTC slot has
        already elapsed but no weekly brief was produced (e.g. the process was
        down over the weekend). Idempotent: dedupes on any weekly since the slot.
        """
        nonlocal weekly_brief_catch_up_cooldown_until
        now = datetime.now(timezone.utc)
        boundary, week_start, week_end = _weekly_brief_boundary_and_week(now)

        from .briefs.repository import weekly_brief_exists_since

        if await weekly_brief_exists_since(boundary):
            weekly_brief_catch_up_cooldown_until = None
            return
        if _weekly_brief_catch_up_is_cooling_down(
            now, weekly_brief_catch_up_cooldown_until
        ):
            logger.warning(
                "Weekly brief catch-up: cooldown active until %s - skipping retry",
                weekly_brief_catch_up_cooldown_until.isoformat(),
            )
            return
        logger.warning(
            "Weekly brief catch-up: no weekly since %s — generating for %s to %s",
            boundary.isoformat(),
            week_start,
            week_end,
        )
        brief_id = await _generate_and_send_weekly(
            now, week_start, week_end, trigger_source="weekly_catch_up"
        )
        if brief_id is None:
            weekly_brief_catch_up_cooldown_until = (
                _weekly_brief_catch_up_cooldown_until(now)
            )
            logger.warning(
                "Weekly brief catch-up: entering cooldown until %s after failed retry",
                weekly_brief_catch_up_cooldown_until.isoformat(),
            )
            return
        weekly_brief_catch_up_cooldown_until = None

    scheduler.add_cron_job(
        generate_weekly_brief_scheduled,
        day_of_week="sun",
        hour=10,
        minute=0,
        job_id="weekly_brief_sunday_midday_cat",
    )
    scheduler.add_cron_job(
        generate_hourly_brief,
        hour=_HOURLY_MARKET_BRIEF_CRON_HOURS,
        minute=0,
        job_id="hourly_market_brief",
    )
    scheduler.add_cron_job(
        generate_session_open_brief, hour=22, minute=0, job_id="session_open_brief_dst"
    )
    scheduler.add_cron_job(
        generate_session_open_brief, hour=23, minute=0, job_id="session_open_brief_std"
    )

    weekly_brief_catch_up_cooldown_until: datetime | None = None

    async def _periodic_weekly_brief_catch_up() -> None:
        await weekly_brief_catch_up()

    async def _periodic_live_bias_catch_up() -> None:

        now = datetime.now(timezone.utc)
        if not active_market_hours.is_open(now):
            return
        if brief_generation_lock.locked():
            logger.info("Live bias catch-up skipped: brief generation already running")
            return
        if _live_specialist_bias_is_current(orchestrator.get_live_specialist_bias(), now):
            return
        open_hour = 22 if _is_dst_active(now) else 23
        label = "H_OPEN" if now.hour == open_hour else f"H{now.hour:02d}"
        logger.warning(
            "Live bias catch-up: no current specialist bias at %s - generating %s",
            now.isoformat(),
            label,
        )
        await generate_hourly_brief(
            source_label=label,
            trigger_source=f"catch_up:live_bias:{label}",
            is_catch_up=True,
        )

    scheduler.add_interval_job(
        _periodic_weekly_brief_catch_up,
        minutes=pre_killzone_safety_rebuild_minutes,
        job_id="weekly_brief_catch_up",
    )
    logger.info("Weekly brief catch-up scheduled: every %d min", pre_killzone_safety_rebuild_minutes)
    scheduler.add_interval_job(
        _periodic_live_bias_catch_up,
        minutes=_LIVE_BIAS_CATCH_UP_INTERVAL_MINUTES,
        job_id="live_bias_catch_up",
    )
    logger.info(
        "Live bias catch-up scheduled: every %d min",
        _LIVE_BIAS_CATCH_UP_INTERVAL_MINUTES,
    )

    # ── 13. Event subscriptions ─────────────────────────────────────────────
    from .core.types import (
        DeltaUpdate,
        FeedReconnected,
        HedgingPressureUpdate,
        LevelReactionEvent,
        RegimeTransition,
        SignalUpdated,
        SVIUpdate,
    )
    from .indicators.large_trades import LargeTradeFollowThroughAlert
    from .telegram.formatters import (
        format_breaking_news_digest,
        format_delta_snapshot,
        format_hedging_pressure,
        format_hedging_pressure_0dte,
        format_svi_snapshot,
        format_weekly_macro_releases,
    )

    latest_hedging_event: HedgingPressureUpdate | None = None
    latest_svi_update: SVIUpdate | None = None
    delta_db_backfill_enabled = True
    delta_db_failure_disable_after = 5
    delta_db_backfill_consecutive_failures = 0
    delta_db_backfill_unavailable_logged = False
    live_market_hours_gate_enabled = settings.feed_mode == FeedMode.NATS

    def market_data_allowed(now: datetime | None = None) -> bool:
        if not live_market_hours_gate_enabled:
            return True
        return _market_data_broadcasts_allowed(now)

    from .indicators.liquidity.level_reaction import (
        NAKED_BREAK,
        NAKED_HOLD,
        VALUE_BREAK,
        VALUE_REJECT_CONFIRMED,
    )

    async def on_signal_update(event: SignalUpdated):
        if not market_data_allowed():
            return
        # Mirror the initial-broadcast gate: a LOW-tier signal whose emission was
        # withheld from the Telegram thread must not surface TARGET_HIT/STOP_HIT
        # pings there either. The websocket still receives the event via its own
        # subscriber, so only the Telegram side is gated.
        # REVERSED passes through — see helper.
        if _signal_update_broadcast_suppressed(event, ai_config.broadcast_low_signals):
            return
        await bot.broadcast_signal_update(event)

    async def on_level_reaction(event: LevelReactionEvent):
        # Terminal scenarios only: persist for signal_lab calibration and post to
        # the key-levels thread. Non-terminal transitions (APPROACH/TEST/...) carry
        # no scenario and are intentionally not broadcast (thread-noise control).
        if event.scenario is None:
            return
        from .signals.level_reactions import record_level_reaction

        await record_level_reaction(event)
        # Naked hi/lo and ephemeral value-edge (VAH/VAL) terminals are persisted
        # for calibration but never broadcast to the key-levels thread (Tier-C;
        # thread-noise control).
        if event.scenario in (NAKED_HOLD, NAKED_BREAK, VALUE_REJECT_CONFIRMED, VALUE_BREAK):
            return
        if not market_data_allowed():
            return
        await bot.broadcast_level_reaction(event)

    async def on_hedging(event: HedgingPressureUpdate):
        nonlocal latest_hedging_event
        if not market_data_allowed():
            return
        latest_hedging_event = event

    async def on_hedging_ws_ladder(event: HedgingPressureUpdate):
        """Frontend v2 OPTIONS_LADDER (plan §4.3): constructed at the engine-
        cycle handler where HEDGING_PRESSURE is produced. Pulls the cycle's
        bucket views + top-level snapshot and pushes one latest-only payload
        to WS clients. Additive — the legacy HEDGING_PRESSURE event and the
        Telegram hedging loop are untouched."""
        if not market_data_allowed():
            return
        try:
            from .websocket.serializers import serialize_options_ladder

            latest_hp = await options.get_latest_hedging_pressure()
            snapshot = await options.get_latest_snapshot()
            if not latest_hp or not snapshot:
                return
            payload = serialize_options_ladder(
                hedging=latest_hp,
                snapshot=snapshot,
                symbol=event.symbol,
                timestamp=event.timestamp,
            )
            await ws_server.broadcast_payload(payload)
        except Exception:
            logger.exception("Error building OPTIONS_LADDER payload")

    async def on_svi_update(event: SVIUpdate):
        nonlocal latest_svi_update
        if not market_data_allowed(event.timestamp):
            return
        latest_svi_update = event
        level_reaction_monitor.on_svi(event)

    event_bus.subscribe(SignalUpdated, on_signal_update)
    event_bus.subscribe(HedgingPressureUpdate, on_hedging)
    # Plan 2 §C.3: exactly ONE RegimeTransition subscriber. The combined
    # handler owns decide → send → INSERT in that order — the batch writer is
    # INSERT-only and two concurrent handlers cannot share the rate limiter
    # (contrast the SVIAlert two-subscriber persistence pattern, deliberately
    # NOT followed here).
    _regime_advisory_sent_at: dict[tuple, datetime] = {}
    _regime_advisory_hour_log: list[datetime] = []

    async def on_regime_transition(event: RegimeTransition):
        await _handle_regime_transition(
            event,
            now=datetime.now(timezone.utc),
            decide=lambda evt, when: _decide_regime_advisory(
                evt,
                when,
                sent_at=_regime_advisory_sent_at,
                hour_log=_regime_advisory_hour_log,
                max_per_hour=ai_config.regime_watch_max_per_hour,
            ),
            broadcast=bot.broadcast_signal_advisory,
            writer_add=(batch_writer.add if batch_writer is not None else None),
        )
        # Plan 2 §D.2: TRANSITION_ALIGN feed — same single subscriber, after the
        # decide→send→INSERT sequence (never a second RegimeTransition
        # subscription). The setter itself filters to ALIGNED ONSET/REVERSAL.
        orchestrator.note_regime_transition(event)

    event_bus.subscribe(HedgingPressureUpdate, on_hedging_ws_ladder)
    event_bus.subscribe(LevelReactionEvent, on_level_reaction)
    event_bus.subscribe(DeltaUpdate, flow_absorption.on_delta_update)
    event_bus.subscribe(LargeTradeFollowThroughAlert, flow_absorption.on_followthrough)
    event_bus.subscribe(SVIUpdate, on_svi_update)
    event_bus.subscribe(RegimeTransition, on_regime_transition)
    register_indicator_output_handlers(
        event_bus,
        batch_writer=batch_writer,
        bot=bot,
        market_data_allowed=market_data_allowed,
        level_reaction_monitor=level_reaction_monitor,
        uoa_signal_provider=uoa_signal_provider,
    )

    async def _heal_bars_on_reconnect():
        try:
            await bar_feed.heal_current()
        except Exception:
            logger.warning("bars.reconnect_reheal_failed", exc_info=True)

    async def on_feed_reconnected(event: FeedReconnected):
        # This line is load-bearing and it was wrong until 2026-08-12. It said
        # "resetting indicator state", which a reader takes as a blanket wipe,
        # and it is the OPPOSITE of what this path does for the trackers that
        # matter: since #117 a gap is not a session end, so svi, delta and
        # flow_absorption all keep their history (reset_market_runtime_state
        # passes feed_gap=True). Only the book-shaped state is cleared. The old
        # wording reads as a confirmed root cause for an SVI warm-up that the
        # path in fact preserves, and it cost one diagnosis a hypothesis before
        # the code was read.
        logger.info(
            "Feed reconnected: gap-preserving reset, svi/delta/flow_absorption "
            "KEEP their history, book/heatmap/absorption/large_trades cleared "
            "(warm-up until %s)",
            event.warm_up_until,
        )
        monitoring.record_feed_reconnect()
        reset_market_runtime_state(feed_gap=True)
        if bar_feed is not None:
            asyncio.create_task(_heal_bars_on_reconnect())

    event_bus.subscribe(FeedReconnected, on_feed_reconnected)

    def _delta_backfill_needed(state: dict) -> bool:
        for timeframe in ("10m", "15m", "30m", "1h", "4h", "8h"):
            frame = state.get("timeframes", {}).get(timeframe, {})
            if int(frame.get("trade_count", 0) or 0) == 0:
                return True
        return False

    async def _load_historical_delta_snapshot(instrument: str) -> tuple[dict[str, dict], int | None]:
        nonlocal delta_db_backfill_enabled
        nonlocal delta_db_backfill_unavailable_logged
        nonlocal delta_db_backfill_consecutive_failures
        from sqlalchemy import text

        from .core.database import get_pg_session

        if not delta_db_backfill_enabled:
            return {}, None

        lookback = datetime.now(timezone.utc) - timedelta(hours=8)
        try:
            async with get_pg_session() as session:
                metrics_result = await session.execute(
                    text(
                        """
                        SELECT DISTINCT ON (timeframe)
                            timeframe,
                            timestamp,
                            delta,
                            buy_volume,
                            sell_volume,
                            imbalance,
                            delta_rate,
                            trade_count
                        FROM delta_metrics
                        WHERE instrument = :instrument
                          AND timestamp >= :cutoff
                        ORDER BY timeframe, timestamp DESC
                        """
                    ),
                    {"instrument": instrument, "cutoff": lookback},
                )
                metrics_rows = metrics_result.mappings().all()
                cvd_result = await session.execute(
                    text(
                        """
                        SELECT window_cvd
                        FROM session_cvd
                        WHERE instrument = :instrument
                        ORDER BY timestamp DESC
                        LIMIT 1
                        """
                    ),
                    {"instrument": instrument},
                )
                session_cvd = cvd_result.scalar()
            delta_db_backfill_consecutive_failures = 0
        except RuntimeError:
            if not delta_db_backfill_unavailable_logged:
                logger.warning("Delta historical backfill unavailable (PostgreSQL unavailable)")
                delta_db_backfill_unavailable_logged = True
            delta_db_backfill_enabled = False
            return {}, None
        except Exception:
            delta_db_backfill_consecutive_failures += 1
            if delta_db_backfill_consecutive_failures >= delta_db_failure_disable_after:
                if not delta_db_backfill_unavailable_logged:
                    logger.exception(
                        "Failed loading historical delta snapshot for %s %d times; disabling backfill",
                        instrument,
                        delta_db_backfill_consecutive_failures,
                    )
                    delta_db_backfill_unavailable_logged = True
                delta_db_backfill_enabled = False
                return {}, None
            logger.warning(
                "Failed loading historical delta snapshot for %s; will retry (%d/%d)",
                instrument,
                delta_db_backfill_consecutive_failures,
                delta_db_failure_disable_after,
            )
            return {}, None

        historical: dict[str, dict] = {}
        for row in metrics_rows:
            timeframe = str(row.get("timeframe") or "").strip()
            if not timeframe:
                continue
            historical[timeframe] = {
                "timestamp": row.get("timestamp"),
                "delta": int(row.get("delta", 0) or 0),
                "buy_volume": int(row.get("buy_volume", 0) or 0),
                "sell_volume": int(row.get("sell_volume", 0) or 0),
                "imbalance": float(row.get("imbalance", 0.0) or 0.0),
                "delta_rate": float(row.get("delta_rate", 0.0) or 0.0),
                "trade_count": int(row.get("trade_count", 0) or 0),
            }

        return historical, (int(session_cvd) if session_cvd is not None else None)

    async def _merge_delta_backfill(state: dict) -> dict:
        if not _delta_backfill_needed(state):
            return state

        instrument = str(state.get("instrument") or active_symbol)
        historical, historical_session_cvd = await _load_historical_delta_snapshot(instrument)
        if not historical:
            return state

        now = datetime.now(timezone.utc)
        for timeframe, frame in state.get("timeframes", {}).items():
            historical_frame = historical.get(timeframe)
            if historical_frame is None:
                continue

            timestamp = historical_frame.get("timestamp")
            if isinstance(timestamp, datetime):
                ts = timestamp if timestamp.tzinfo is not None else timestamp.replace(tzinfo=timezone.utc)
                max_age = _DELTA_TIMEFRAME_SECONDS.get(timeframe, 300) * 1.5
                if (now - ts).total_seconds() > max_age:
                    continue

            live_trade_count = int(frame.get("trade_count", 0) or 0)
            if live_trade_count > 0:
                continue

            frame.update(
                {
                    "delta": historical_frame["delta"],
                    "buy_volume": historical_frame["buy_volume"],
                    "sell_volume": historical_frame["sell_volume"],
                    "imbalance": historical_frame["imbalance"],
                    "delta_rate": historical_frame["delta_rate"],
                    "trade_count": historical_frame["trade_count"],
                }
            )

        if historical_session_cvd is not None and int(state.get("session_cvd", 0) or 0) == 0:
            state["session_cvd"] = historical_session_cvd

        return state

    def _feed_staleness_banner() -> str | None:
        age_fn = getattr(feed, "last_tick_age_seconds", None)
        age = age_fn() if callable(age_fn) else None
        return _staleness_banner(age)

    # ── 13c. Snapshot broadcast loops ───────────────────────────────────────────
    async def liquidity_snapshot_loop():
        from .core.models import liquidity_key_level_snapshot_to_row_dict

        last_sent: datetime | None = None

        while True:
            try:
                now = datetime.now(timezone.utc)
                if not market_data_allowed(now):
                    last_sent = None
                    await asyncio.sleep(30)
                    continue
                if _snapshot_due(
                    last_sent=last_sent,
                    now=now,
                    market_open=active_market_hours.is_open(now),
                    interval_seconds=600,
                ):
                    key_levels = await _broadcast_liquidity_posts(
                        order_book,
                        heatmap,
                        bot,
                        active_symbol,
                        staleness_banner=_feed_staleness_banner(),
                        volume_profile=volume_profile,
                    )
                    if batch_writer is not None:
                        for level in key_levels:
                            batch_writer.add(
                                "liquidity_key_levels",
                                liquidity_key_level_snapshot_to_row_dict(
                                    instrument=active_symbol,
                                    snapshot_ts=now,
                                    level=level,
                                ),
                            )
                    last_sent = now
            except Exception:
                logger.exception("Error in liquidity snapshot loop")

            await asyncio.sleep(30)

    async def clusterer_checkpoint_loop():
        while True:
            try:
                if batch_writer is not None:
                    batch_writer.add(
                        "clusterer_checkpoints",
                        {
                            "ts": datetime.now(timezone.utc),
                            "instrument": active_symbol,
                            "checkpoints": heatmap._clusterer.get_checkpoints_serializable(),
                        },
                    )
            except Exception:
                logger.exception("Error in clusterer checkpoint loop")

            await asyncio.sleep(3600)

    async def level_reaction_tracking_loop():
        """Refresh the level-reaction monitor's tracked Tier-A/B levels (~15s).

        Runs between 30s liquidity snapshots: it re-ranks the live liquidity
        targets against the COB blocks (same tier preference the AI context
        uses) and hands the monitor the Tier-A/B rows to track. Phantom-flagged
        prices feed back in so a spoofed level is demoted out of preference.
        """
        from .indicators.liquidity.tiering import rank_targets, tier_config_from_heatmap

        while True:
            try:
                if market_data_allowed():
                    targets = await heatmap.get_liquidity_targets(active_symbol)
                    cob = heatmap.get_cob_context()
                    if targets and cob.get("mid") is not None:
                        ranked = rank_targets(
                            targets,
                            cob_blocks=cob.get("blocks", []),
                            mid_price=cob.get("mid"),
                            cfg=tier_config_from_heatmap(heatmap.config),
                            phantom_prices=level_reaction_monitor.phantom_prices(),
                        )
                        level_reaction_monitor.update_tracked_levels(ranked)
            except Exception:
                logger.exception("Error in level-reaction tracking loop")

            await asyncio.sleep(15)

    async def svi_snapshot_loop():

        last_sent: datetime | None = None
        last_sent_svi_timestamp: datetime | None = None

        while True:
            try:
                now = datetime.now(timezone.utc)
                if not market_data_allowed(now):
                    last_sent = None
                    last_sent_svi_timestamp = None
                    await asyncio.sleep(30)
                    continue
                if latest_svi_update is None:
                    await asyncio.sleep(30)
                    continue
                # Snapshot the nonlocal: reset_market_runtime_state() may null it
                # during the broadcast await below, which would crash on .timestamp.
                svi_update = latest_svi_update

                if _snapshot_due(
                    last_sent=last_sent,
                    now=now,
                    market_open=active_market_hours.is_open(now),
                    interval_seconds=600,
                ) and _has_new_svi_update(
                    latest_update_timestamp=svi_update.timestamp,
                    last_sent_update_timestamp=last_sent_svi_timestamp,
                ):
                    text = format_svi_snapshot(svi_update)
                    banner = _feed_staleness_banner()
                    if banner is not None:
                        text = text.with_banner(banner)
                    await bot.broadcast_svi(text)
                    last_sent = now
                    last_sent_svi_timestamp = svi_update.timestamp
            except Exception:
                logger.exception("Error in SVI snapshot loop")

            await asyncio.sleep(30)

    async def absorption_finalize_loop():
        # Quiet-tape safety net: candidates finalise on their deadline even when
        # no further trade arrives to drive the on_trade deadline scan. The same
        # loop resolves flow-absorption follow-throughs whose windows closed.
        while True:
            try:
                now = datetime.now(timezone.utc)
                await absorption.finalize_overdue(now)
                await flow_absorption.resolve_due(now)
            except Exception:
                logger.exception("Error in absorption finalize loop")

            await asyncio.sleep(10)

    async def delta_snapshot_loop():

        last_sent: datetime | None = None

        while True:
            try:
                now = datetime.now(timezone.utc)
                if not market_data_allowed(now):
                    last_sent = None
                    await asyncio.sleep(30)
                    continue
                if _snapshot_due(
                    last_sent=last_sent,
                    now=now,
                    market_open=active_market_hours.is_open(now),
                    interval_seconds=600,
                ):
                    state = delta.get_state(active_symbol)
                    state = await _merge_delta_backfill(state)
                    if any(
                        frame.get("trade_count", 0) > 0
                        for frame in state.get("timeframes", {}).values()
                    ):
                        text = format_delta_snapshot(
                            state,
                            returns_mode=tg_config.delta_returns_mode,
                        )
                        banner = _feed_staleness_banner()
                        if banner is not None:
                            text = text.with_banner(banner)
                        await bot.broadcast_delta_snapshot(text)
                        last_sent = now
            except Exception:
                logger.exception("Error in delta snapshot loop")

            await asyncio.sleep(30)

    async def hedging_snapshot_loop():

        last_sent: datetime | None = None
        last_sent_0dte: datetime | None = None
        idle_logged = False

        while True:
            try:
                now = datetime.now(timezone.utc)
                if not market_data_allowed(now):
                    last_sent = None
                    last_sent_0dte = None
                    await asyncio.sleep(30)
                    continue
                # Snapshot the nonlocal: reset_market_runtime_state() may null it
                # during the awaits below, which would crash on .symbol/.timestamp.
                hedging_event = latest_hedging_event
                # TODO: hedging is scheduled-only, but the underlying options calculation
                # may be 30 minutes old. Include data age in the snapshot before trading on it.
                should_send = _hedging_snapshot_due(
                    last_sent=last_sent,
                    now=now,
                    market_open=active_market_hours.is_open(now),
                    has_latest_hedging=hedging_event is not None,
                )
                if should_send:
                    snapshot = await options.get_latest_snapshot()
                    ladder = (snapshot or {}).get("gex_ladder")
                    gex_basis = (snapshot or {}).get("gex_basis")
                    # WP7c: the CBOE analytics snapshot carries the additive
                    # dealer-flow fields; GC's does not, so this stays None there
                    # and the digest line is not rendered (byte-identical).
                    dealer_flow = snapshot if snapshot and "net_vanna" in snapshot else None
                    text = format_hedging_pressure(
                        hedging_event,
                        ladder=ladder,
                        gex_basis=gex_basis,
                        dealer_flow=dealer_flow,
                    )
                    banner = _feed_staleness_banner()
                    if banner is not None:
                        text = text.with_banner(banner)
                    await bot.broadcast_hedging(text)
                    last_sent = now
                    idle_logged = False
                elif hedging_event is None and not idle_logged:
                    logger.debug("Hedging snapshot loop idle: waiting for first hedging update")
                    idle_logged = True

                # 0DTE thread: same cadence, separate timer. Skips (timer untouched,
                # retries next tick) when the thread id is unset or no 0DTE bucket
                # exists today; the "all" post above is unaffected.
                if bot.hedging_0dte_thread_id:
                    should_send_0dte = _hedging_snapshot_due(
                        last_sent=last_sent_0dte,
                        now=now,
                        market_open=active_market_hours.is_open(now),
                        has_latest_hedging=hedging_event is not None,
                    )
                    if should_send_0dte:
                        latest_hp = await options.get_latest_hedging_pressure()
                        bucket_0dte = (latest_hp or {}).get("buckets", {}).get("0dte")
                        if bucket_0dte is not None:
                            text = format_hedging_pressure_0dte(
                                bucket_0dte,
                                hedging_event.symbol,
                                hedging_event.timestamp,
                            )
                            banner = _feed_staleness_banner()
                            if banner is not None:
                                text = text.with_banner(banner)
                            await bot.broadcast_hedging_0dte(text)
                            last_sent_0dte = now
            except Exception:
                logger.exception("Error in hedging snapshot loop")

            await asyncio.sleep(30)

    # ── Frontend v2 WS data-plane loops (plan §4.3) ─────────────────────────
    # Read-only snapshot loops that push latest-only state to WS clients only
    # (EventBus/broadcast, never NATS). Each is market-hours gated like its
    # Telegram sibling; the shared 5/10/30s cadence adds no per-tick work (R9).
    async def regime_ws_loop():
        """5s REGIME_UPDATE: snapshot the delta tracker's per-TF price/vol
        regime axes. ``null`` axes/rows are preserved as null (never coerced)."""
        from .websocket.serializers import serialize_regime_update

        while True:
            try:
                if market_data_allowed():
                    state = delta.get_state(active_symbol)
                    # #109: the detector's confirmed label + its start ride
                    # along, so the frontend anchor can state how long the
                    # current regime has held instead of differencing the
                    # newest published transition (which spans every
                    # cooldown-suppressed change in between). Isolated because
                    # a failure here must cost the anchor, not the whole
                    # REGIME_UPDATE frame — the ladder is the older and more
                    # widely consumed half of this payload.
                    try:
                        anchors = regime_transition_detector.confirmed_anchors()
                    except Exception:
                        logger.exception("regime WS loop: anchor read failed")
                        anchors = []
                    payload = serialize_regime_update(
                        state,
                        timestamp=datetime.now(timezone.utc),
                        anchors=anchors,
                    )
                    await ws_server.broadcast_payload(payload)
            except Exception:
                logger.exception("Error in regime WS loop")
            await asyncio.sleep(5)

    async def cob_ws_loop():
        """10s COB_SNAPSHOT: binned ladder + resting blocks + book balance +
        liquidity regime, built from the live order book."""
        from .websocket.serializers import serialize_cob_snapshot

        while True:
            try:
                if market_data_allowed():
                    snapshot = heatmap.get_cob_snapshot()
                    if snapshot is not None:
                        dynamics = await heatmap.get_dynamics_summary(active_symbol)
                        payload = serialize_cob_snapshot(
                            snapshot,
                            dynamics,
                            instrument=active_symbol,
                            timestamp=datetime.now(timezone.utc),
                        )
                        await ws_server.broadcast_payload(payload)
            except Exception:
                logger.exception("Error in COB WS loop")
            await asyncio.sleep(10)

    async def volume_profile_ws_loop():
        """30s VOLUME_PROFILE: session profile POC/VA + HVNs + prior day."""
        from .websocket.serializers import serialize_volume_profile_state

        while True:
            try:
                if market_data_allowed():
                    state = volume_profile.get_state(active_symbol)
                    payload = serialize_volume_profile_state(
                        state, timestamp=datetime.now(timezone.utc)
                    )
                    await ws_server.broadcast_payload(payload)
            except Exception:
                logger.exception("Error in volume-profile WS loop")
            await asyncio.sleep(30)

    async def killzone_ws_loop():
        """30s KILLZONE_UPDATE: the current trading session (frontend v2 §4.3 /
        P3-0). Polls ``get_current_session()`` like ``session_monitor`` but
        publishes the bare session string on the EventBus (latest-only), so the
        WS server broadcasts it to clients. Emitting every tick serves as both
        the heartbeat and the change propagation — a reconnecting client always
        has the current session within one cadence.

        This loop runs THROUGH the market-hours gate every other publisher stops at —
        see :func:`_killzone_frame`, which owns that decision (#112, ruled D123)."""
        while True:
            try:
                frame = _killzone_frame(
                    killzones.get_current_session(),
                    live_gate=live_market_hours_gate_enabled,
                )
                if frame is not None:
                    event_bus.publish_sync(frame)
            except Exception:
                logger.exception("Error in killzone WS loop")
            await asyncio.sleep(30)

    async def specialist_live_signal_loop():
        """Run the promoted specialist-fused production loop on fixed 10-minute slots."""
        from .monitoring.service import FEED_STALE_THRESHOLD_SECONDS
        from .signals.repository import save_signal as _save_signal

        interval_seconds = ai_config.signal_interval_seconds
        next_due = _next_utc_interval_boundary(
            datetime.now(timezone.utc),
            interval_seconds=interval_seconds,
        )
        while True:
            try:
                now = datetime.now(timezone.utc)
                wait_seconds = (next_due - now).total_seconds()
                if wait_seconds > 0:
                    await asyncio.sleep(min(wait_seconds, 60.0))
                    continue

                slot_at = next_due
                # S09: record the boundaries the wind-forward is about to discard.
                # The cursor ate them silently; container logs die on recreate, so
                # the attempts table is the only durable place a lost slot shows.
                # Bounded by _MAX_REPORTED_MISSED_SLOTS — this is up to N sequential
                # DB round-trips on the live critical path, ahead of the gates below.
                while next_due <= now:
                    next_due += timedelta(seconds=interval_seconds)

                if await _record_unserved_slot_boundaries(
                    instrument=active_instrument,
                    next_due=slot_at,
                    now=now,
                    interval_seconds=interval_seconds,
                    market_hours=active_market_hours,
                    record=_record_specialist_live_pipeline_skip,
                ):
                    # Those inserts took wall-clock time. Re-read the clock so the
                    # market-open and bias-freshness gates below judge the present,
                    # not the moment before the writes.
                    now = datetime.now(timezone.utc)

                if not active_market_hours.is_open(now):
                    continue

                # #150: the tape itself, not the transport. Gate here so a dark
                # feed costs nothing downstream of this point.
                if await _record_stale_feed_skip(
                    instrument=active_instrument,
                    slot_at=slot_at,
                    feed=feed,
                    threshold_seconds=FEED_STALE_THRESHOLD_SECONDS,
                    record=_record_specialist_live_pipeline_skip,
                    market_hours=active_market_hours,
                    now=now,
                    process_started_at=_PROCESS_STARTED_AT,
                ):
                    continue

                snapshot = orchestrator.get_live_specialist_bias()
                if not _live_specialist_bias_is_current(snapshot, now):
                    logger.info(
                        "Specialist live loop: skip slot=%s reason=no_current_bias",
                        slot_at.isoformat(),
                    )
                    from .signals import attempts as _signal_attempts

                    await _record_specialist_live_pipeline_skip(
                        instrument=active_instrument,
                        slot_at=slot_at,
                        reason="NO_CURRENT_SPECIALIST_BIAS",
                        snapshot=snapshot,
                        # A deliberate skip, not a failure: no bias is available,
                        # so nothing is attempted and nothing throws. Classifying
                        # it as PIPELINE_ERROR is what made 881 consecutive idle
                        # slots read as a 100% crash rate.
                        outcome=_signal_attempts.OUTCOME_SKIPPED,
                    )
                    continue

                try:
                    live_ctx = await context_engine.build_context(active_instrument)
                except Exception as exc:
                    logger.exception(
                        "Specialist live loop: context build failed slot=%s",
                        slot_at.isoformat(),
                    )
                    await _record_specialist_live_pipeline_skip(
                        instrument=active_instrument,
                        slot_at=slot_at,
                        reason="SPECIALIST_LIVE_CONTEXT_BUILD_FAILED",
                        snapshot=snapshot,
                        error_class=type(exc).__name__,
                        error_message=str(exc) or None,
                    )
                    continue
                live_ctx["specialist_bias"] = {
                    "cycle_id": snapshot.cycle_id,
                    "panel_id": snapshot.panel_id,
                    "source_killzone": snapshot.source_killzone,
                    "generated_at": snapshot.generated_at.isoformat(),
                }
                signal = await orchestrator.generate_signal(
                    active_instrument,
                    specialist_panel=_panel_block_with_age(snapshot, now),
                    macro_brief_override=(snapshot.brief_text, snapshot.parsed_brief),
                    ctx_override=live_ctx,
                    fusion_panel=snapshot.fusion_panel,
                    brief_producer=snapshot.producer,
                )
                # P1 ARMED_SETUP — drain + broadcast a NON-EXECUTABLE arm-edge
                # advisory to the briefs thread (dark unless AI_ARMED_SETUP_ENABLED;
                # None on the common no-arm-edge path). Runs on the NO_SIGNAL path
                # too (before the None-check) so an armed setup surfaces even when
                # this cycle emits no trade.
                armed_setup = orchestrator.consume_pending_armed_setup()
                if armed_setup is not None:
                    from .telegram.formatters import format_armed_setup_advisory

                    try:
                        await bot.broadcast_brief_alert(
                            format_armed_setup_advisory(armed_setup)
                        )
                    except Exception:
                        logger.exception("Failed to broadcast ARMED_SETUP advisory")
                if signal is None:
                    logger.info(
                        "Specialist live loop: NO_SIGNAL slot=%s cycle_id=%s",
                        slot_at.isoformat(),
                        snapshot.cycle_id,
                    )
                    continue

                await _broadcast_macro_fallback_alert_if_needed(
                    signal.get("macro_fallback_alert"),
                    instrument=active_instrument,
                    label=snapshot.source_killzone,
                )

                signal["specialist_live"] = True
                signal["specialist_cycle_id"] = snapshot.cycle_id
                signal["specialist_panel_id"] = snapshot.panel_id
                signal["specialist_source_killzone"] = snapshot.source_killzone
                signal["specialist_bias_generated_at"] = snapshot.generated_at.isoformat()
                try:
                    signal_id = await _save_signal(signal)
                    logger.info(
                        "Specialist live signal persisted: id=%d type=%s slot=%s cycle_id=%s",
                        signal_id,
                        signal.get("signal_type", ""),
                        slot_at.isoformat(),
                        snapshot.cycle_id,
                    )
                except Exception:
                    logger.exception(
                        "Failed to persist specialist live signal for slot %s",
                        slot_at.isoformat(),
                    )

                if _low_tier_broadcast_suppressed(
                    signal, ai_config.broadcast_low_signals
                ):
                    logger.info(
                        "LOW-tier signal id=%s not broadcast (AI_BROADCAST_LOW_SIGNALS off)",
                        signal.get("id"),
                    )
                else:
                    await bot.broadcast_signal(signal)
            except Exception:
                logger.exception("Error in specialist live signal loop")

    # ── 13d. Session monitor ─────────────────────────────────────────────────
    async def session_monitor():
        """Detect 4-session (ASIA/SYDNEY/LONDON/NEW_YORK) transitions.

        Polls ``get_current_session()`` and, on a change, (a) captures the
        previous-session recap via ``context_engine.on_session_change`` (which the
        next brief renders), (b) resets the delta session CVD so it is scoped to the
        new session, and (c) drives the historical hi/lo recompute on the boundary.
        """
        nonlocal last_hilo_recompute
        tracked_session: str | None = None

        while True:
            now = datetime.now(timezone.utc)
            current_session = killzones.get_current_session()
            session_changed = current_session != tracked_session
            if session_changed:
                old_session = tracked_session
                await context_engine.on_session_change(current_session, active_instrument)
                if old_session is not None:
                    delta.reset_session_cvd(current_session)
                    logger.info(
                        "Session transition: %s → %s — snapshot captured, session CVD reset",
                        old_session,
                        current_session,
                    )
                    # SYDNEY is the first killzone of the CME trading day
                    # (21:00 UTC open; the maintenance break falls in the
                    # NY→SYDNEY handoff), so a transition INTO SYDNEY is the
                    # once-per-day boundary for the full-session CVD (frontend
                    # v2 §4.3). The killzone-window CVD reset above still fires
                    # on every boundary.
                    if current_session == "SYDNEY":
                        delta.reset_full_session_cvd()
                tracked_session = current_session

            # Historical hi/lo recompute: on a session-group boundary or once the
            # ~6h fallback elapses (off the hot path; coverage logged in refresh).
            if historical_level_provider is not None and _hilo_recompute_due(
                last_hilo_recompute, now, session_changed
            ):
                try:
                    await _recompute_historical_levels()
                except Exception:
                    logger.warning("hilo.recompute_failed", exc_info=True)

            await asyncio.sleep(30)  # session boundaries are hour-aligned; 30s is ample

    # ── 14. Start everything ────────────────────────────────────────────────
    logger.info("Starting all components...")

    market_feeds_connected = False
    market_closed_broadcast_sent = False
    _broadcast_sentinel = os.path.join(settings.data_root, ".market_closed_sent")

    # C-D9. The lever waits on this rather than on its own create_task, because
    # nothing drains the feed queue until process_feed starts and that can be up
    # to seed_timeout_seconds later. A wait anchored on the task would check a
    # book that never had a chance to fill, so it would always re-seed, which is
    # B2. Anchoring on the drain is also what makes one call correct at both
    # call sites of connect_market_feeds, startup and market reopen.
    book_drain_live = asyncio.Event()
    book_reseed_task: asyncio.Task | None = None

    def _book_reseed_drop_counts() -> dict[str, int]:
        """C-D12's two MBP counters, read at the moment the re-seed fires.

        This answers the council's open question 2 by observation rather than by
        a probe: if startup pressure ever does evict MBP events, the first live
        run says so. Read defensively, since only NatsFeed exposes them.
        """
        status = feed.get_status() if hasattr(feed, "get_status") else {}
        return {
            "queue_mbp": status.get("dropped_from_queue_by_type", {}).get("mbp", 0),
            "deserialize_mbp": status.get("deserialize_drops_by_type", {}).get("mbp", 0),
        }

    def reset_market_runtime_state(
        reason: str | None = "reconnect",
        *,
        clear_delta_windows: bool = True,
        feed_gap: bool = False,
    ) -> None:
        nonlocal latest_hedging_event, latest_svi_update
        order_book.clear()
        # A feed gap interrupts the tape without ending the session, so closed
        # SVI buckets stay valid and only the straddling in-flight one is
        # dropped. Wiping the warm-up here is what kept ES/NQ svi-gated:
        # _compute_freshness_meta needs 20 closed buckets and ES closes 1-2 an
        # hour on a quiet overnight tape, so 20 is 10-20h away — unreachable
        # between reconnects. ES/NQ also take a daily wipe GC cannot: their
        # 16:15-16:30 ET CME equity-index break closes the feed here, while
        # COMEX metals carry no such break. Measured 2026-07-27 over 48h:
        # svi degraded on 55.9% of specialist slots, and panels with zero
        # degraded specialists ran ES 4.2% / NQ 8.7% / GC 23.8%.
        # The genuine session boundary still calls reset_session() from the
        # 21:00/22:00 UTC cron, and a contract roll calls it too.
        svi.on_feed_gap()
        # Same argument as the SVI line above, applied to delta (#117). A
        # reconnect was classifying itself as a session end and wiping every
        # timeframe deque: measured 2026-07-27, GC's 8h window held 14,948
        # trades before a NATS blip and restarted at 1, still only 373 half an
        # hour later. The 8h delta then reads over 25 minutes of tape for the
        # next 8 hours. Note the inversion this fixes — the SCHEDULED hour-long
        # CME break already preserved the windows (clear_delta_windows=False
        # below), while a 10-second network blip cleared them.
        if feed_gap:
            delta.on_feed_gap()
        else:
            delta.reset_session(clear_windows=clear_delta_windows)
        heatmap.reset_session()
        level_reaction_monitor.reset()
        absorption.reset_session()
        # flow_absorption reads the delta window above as its TRIGGER and holds
        # its own latch/cooldown as the SUPPRESSION (#123). Wiping it here while
        # #117 preserves the trigger keeps the reason to emit and destroys the
        # reason not to, so the next DeltaUpdate re-emits flow the latch exists
        # to emit once. The two legs of the D111 council agreed on this line.
        if feed_gap:
            flow_absorption.on_feed_gap()
        else:
            flow_absorption.reset_session()
        large_trades.reset_session()
        latest_hedging_event = None
        latest_svi_update = None
        # Per-incident alert (2026-06-09 incident). reason=None on the clean
        # market-close teardown so an expected shutdown is not reported as a
        # reconnect wipe.
        if reason is not None:
            monitoring.notify_indicator_reset(reason)

    async def connect_market_feeds() -> None:
        nonlocal market_feeds_connected, book_reseed_task
        if market_feeds_connected:
            return
        await feed.connect()
        if settings.feed_mode == FeedMode.NATS:
            logger.info("Subscribing to active instrument via NATS: %s", active_instrument)
        else:
            logger.info("Subscribing to active instrument: %s", active_instrument)
        await feed.subscribe([active_instrument])
        market_feeds_connected = True

        # Held rather than discarded, so the task is not garbage-collected
        # mid-wait, and fire-and-forget so a 30 s timeout cannot stall a reopen.
        book_reseed_task = _start_book_reseed(
            feed=feed,
            order_book=order_book,
            settings=settings,
            product_spec=product_spec,
            # active_symbol, not active_instrument: the latter carries the
            # "SYMBOL:EXCHANGE" form under a contract override, and the bridge
            # command keys symbol and exchange separately. Passing it whole is
            # accepted and cycles nothing, which is a timeout rather than an
            # error. Rolls keep this current, same as every other reader.
            symbol=active_symbol,
            drain_live=book_drain_live,
            drop_counts=_book_reseed_drop_counts,
            done_callback=log_background_task_exception("book_reseed"),
        )

        if options_feed:
            try:
                if settings.feed_mode == FeedMode.NATS and hasattr(feed, "nats_client"):
                    if (
                        NatsOptionsFeed is not None
                        and isinstance(options_feed, NatsOptionsFeed)
                        and feed.nats_client
                    ):
                        options_feed._shared_nc = feed.nats_client
                        logger.info("Options feed sharing NATS connection from NatsFeed")

                await options_feed.connect()
                if options_feed.is_streaming():
                    underlying = options_settings.rithmic_underlying
                    await options_feed.subscribe_chain(underlying)
                    logger.info("Options streaming feed started: %s", underlying)
                if NatsOptionsFeed is None or not isinstance(options_feed, NatsOptionsFeed):
                    status = options_feed.get_status()
                    _set_options_status(status.connected, status.error or "")
            except Exception as e:
                logger.warning(
                    "Options feed connection failed for provider=%s: %s. "
                    "Continuing in degraded mode.",
                    effective_options_provider,
                    e,
                )
                _set_options_status(
                    False,
                    f"Options feed unavailable (provider={effective_options_provider}): {e}",
                )
        else:
            _set_options_status(False, "Options feed disabled")

        # ES/NQ CME UOA tap (§5.7): a second, engine-less NatsOptionsFeed. Share
        # the market NatsFeed connection (like the analytics feed) and subscribe
        # its trade tap. Isolated try/except so a tap failure never stalls boot.
        if uoa_tap_feed is not None:
            try:
                if (
                    settings.feed_mode == FeedMode.NATS
                    and hasattr(feed, "nats_client")
                    and feed.nats_client
                ):
                    uoa_tap_feed._shared_nc = feed.nats_client
                await uoa_tap_feed.connect()
                await uoa_tap_feed.subscribe_chain(uoa_tap_feed._config.underlying)
                logger.info(
                    "UOA CME tap connected + subscribed: %s",
                    uoa_tap_feed._config.underlying,
                )
            except Exception as e:
                logger.warning(
                    "UOA CME tap connect failed: %s. Continuing without the UOA tap.",
                    e,
                )

    async def disconnect_market_feeds(
        reason: str, *, clear_delta_windows: bool = True
    ) -> None:
        nonlocal market_feeds_connected
        if options_feed:
            try:
                await options_feed.disconnect()
            except Exception:
                logger.exception("Failed to disconnect options feed (%s)", reason)
            if NatsOptionsFeed is not None and isinstance(options_feed, NatsOptionsFeed):
                options_feed._shared_nc = None
            _set_options_status(
                False,
                f"Options feed paused while {product_spec.root_symbol} market is closed",
            )
        if uoa_tap_feed is not None:
            try:
                await uoa_tap_feed.disconnect()
            except Exception:
                logger.exception("Failed to disconnect UOA CME tap (%s)", reason)
            uoa_tap_feed._shared_nc = None
        try:
            await feed.disconnect()
        except Exception:
            logger.exception("Failed to disconnect market feed (%s)", reason)
        market_feeds_connected = False
        # Clean market-close teardown — not a reconnect incident, so suppress
        # the indicator-reset alert.  On the routine daily CME break the trailing
        # delta windows are preserved (clear_delta_windows=False) so the 1h/4h/8h
        # CVD survives into the next session instead of re-warming from empty.
        reset_market_runtime_state(reason=None, clear_delta_windows=clear_delta_windows)
        logger.info("Market feeds disconnected: %s", reason)

    async def market_hours_feed_supervisor() -> None:
        nonlocal market_closed_broadcast_sent
        while True:
            try:
                now = datetime.now(timezone.utc)
                if market_data_allowed(now):
                    if not market_feeds_connected:
                        await connect_market_feeds()
                    if market_closed_broadcast_sent:
                        market_closed_broadcast_sent = False
                        try:
                            if os.path.exists(_broadcast_sentinel):
                                os.remove(_broadcast_sentinel)
                        except OSError:
                            pass
                        from .telegram.formatters import format_market_open

                        await bot.broadcast_to_all_threads(
                            format_market_open(product_spec.root_symbol)
                        )
                        logger.info("Market open broadcast sent")
                else:
                    holiday = calendar.get_holiday_today()
                    holiday_name = holiday["name"] if holiday else None
                    closure = active_market_hours.get_closure_reason(now, holiday_name=holiday_name)
                    if market_feeds_connected:
                        # closure is None during the routine daily CME break;
                        # preserve the trailing delta windows across it.
                        await disconnect_market_feeds(
                            "market_closed",
                            clear_delta_windows=closure is not None,
                        )
                    if not market_closed_broadcast_sent:
                        if closure is not None:
                            from .telegram.formatters import format_market_closed

                            await bot.broadcast_to_all_threads(
                                format_market_closed(
                                    closure["type"], closure["name"], closure.get("next_open")
                                )
                            )
                            market_closed_broadcast_sent = True
                            try:
                                with open(_broadcast_sentinel, "w") as f:
                                    f.write(closure["key"])
                            except OSError:
                                pass
                            logger.info(
                                "Market closed broadcast sent: %s (%s)",
                                closure["name"],
                                closure["type"],
                            )
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Error in market-hours feed supervisor")
            await asyncio.sleep(30)

    async def options_stream_loop() -> None:
        while True:
            try:
                if not options_feed or not options_feed.is_streaming() or not market_data_allowed():
                    await asyncio.sleep(1)
                    continue
                status = options_feed.get_status()
                if not status.connected or not status.streaming:
                    await asyncio.sleep(1)
                    continue
                await options.run_stream()
                await asyncio.sleep(1)
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("Error in options stream loop")
                await asyncio.sleep(5)

    def log_background_task_exception(task_name: str):
        def _log_background_task_exception(task: asyncio.Task) -> None:
            if task.cancelled():
                return
            exc = task.exception()
            if exc is None:
                return
            logger.error(
                "%s task failed",
                task_name,
                exc_info=(type(exc), exc, exc.__traceback__),
            )

        return _log_background_task_exception

    if market_data_allowed(datetime.now(timezone.utc)):
        await connect_market_feeds()
    else:
        logger.info(
            "%s market closed: live feed connection deferred until market re-open",
            product_spec.root_symbol,
        )
        _set_options_status(
            False,
            f"Options feed paused while {product_spec.root_symbol} market is closed",
        )

    if news_fetch_enabled:
        # Spaced per product AND detached (S27). All three containers come up
        # together on one `docker compose up` and hit the same rate-limited
        # ForexFactory URL. Measured live: the limiter is per-IP over a window
        # longer than 35s, so clearing it costs minutes of spacing plus minutes
        # of backoff — awaiting that inline would stall startup for the later
        # products. The calendar is CONTEXT, not a precondition for trading, and
        # a failed fetch just leaves the empty calendar we already had, so
        # blocking boot on it would be strictly worse. GC pays 0s either way.
        async def _staggered_calendar_boot() -> None:
            delay = _calendar_boot_delay_seconds(instance.product)
            if delay:
                await asyncio.sleep(delay)
            await refresh_calendar_daily()

        boot_task = asyncio.create_task(_staggered_calendar_boot())
        # asyncio keeps only weak references to tasks; without this the task can
        # be garbage-collected mid-flight and the fetch silently never happens.
        _BACKGROUND_TASKS.add(boot_task)
        boot_task.add_done_callback(_BACKGROUND_TASKS.discard)
    await bot.start()

    if not market_data_allowed(datetime.now(timezone.utc)):
        from .telegram.formatters import format_market_closed

        holiday = calendar.get_holiday_today()
        holiday_name = holiday["name"] if holiday else None
        closure = active_market_hours.get_closure_reason(datetime.now(timezone.utc), holiday_name=holiday_name)
        if closure is not None:
            already_sent = False
            try:
                if os.path.exists(_broadcast_sentinel):
                    with open(_broadcast_sentinel) as f:
                        already_sent = f.read().strip() == closure["key"]
            except OSError:
                pass
            if not already_sent:
                # Fire-and-forget: a Telegram outage at boot must not stall
                # startup behind 14 threads x retry backoff.
                asyncio.create_task(
                    bot.broadcast_to_all_threads(
                        format_market_closed(
                            closure["type"], closure["name"], closure.get("next_open")
                        )
                    )
                )
                try:
                    with open(_broadcast_sentinel, "w") as f:
                        f.write(closure["key"])
                except OSError:
                    logger.warning("Could not write broadcast sentinel file")
                logger.info("Startup market-closed broadcast: %s", closure["name"])
            else:
                logger.info("Startup market-closed broadcast skipped (already sent for %s)", closure["key"])
            market_closed_broadcast_sent = True

    if news_broadcast_enabled:
        calendar.set_actual_available_callback(_broadcast_macro_actual_update)
        await publish_unposted_macro_actuals()
        await publish_weekly_macro_schedule()

    writer_task = _start_writer_task(
        writer, log_background_task_exception("batch_writer")
    )

    sampler_task = _start_column_sampler(
        order_book=order_book,
        product_spec=product_spec,
        heatmap_writer=heatmap_writer,
        settings=settings,
        ws_server=ws_server,
        feed=feed,
        done_callback=log_background_task_exception("heatmap_sampler"),
    )

    recorder_task = None
    if capture_recorder is not None:
        try:
            await capture_recorder.connect()
        except Exception:
            logger.warning("capture_recorder.startup_connect_failed", exc_info=True)
            capture_recorder = None

    await monitoring.start()
    await ws_server.start()
    scheduler.start()
    await run_startup_recovery()

    from .backfill import ReplaySeeder
    from .core import runtime_flags as startup_runtime_flags

    replay_seeder = ReplaySeeder(get_pg_session, replay_seeder_bundle, settings)
    seed_boundary = capture_recorder.started_at if capture_recorder is not None else None
    # T6: the seed's yield is published as gauges, not just logged. Gauges are
    # re-written to system_metrics on every collection cycle for the life of the
    # process, so a dead seed stays queryable long after the container log that
    # recorded it has rolled. The 08-06 incident is unreachable precisely because
    # a log line was the only record of it.
    #
    # Read them as a set of three, and seed.suites_failed is what makes the other
    # two readable. seed.completed 0 means the seed timed out or threw and never
    # reached a count at all. seed.completed 1 with replay_rows 0 and
    # suites_failed 0 is the T6 signature, the query ran and the tape was not
    # there. The same pair with suites_failed above 0 is a DIFFERENT fact with a
    # different remedy: the suites threw and were swallowed, so nothing was ever
    # queried. Those two were indistinguishable until T22, which is how a
    # recovery that lost every indicator's warm-up read as a clean empty seed.
    try:
        seed_summary = await asyncio.wait_for(
            replay_seeder.seed(datetime.now(timezone.utc), boundary=seed_boundary),
            timeout=settings.seed_timeout_seconds,
        )
        monitoring.set_gauge("seed.completed", 1.0)
        monitoring.set_gauge("seed.replay_rows", float(seed_summary["replay_rows"]))
        monitoring.set_gauge("seed.svi_buckets", float(seed_summary["svi_buckets"]))
        monitoring.set_gauge("seed.suites_failed", float(seed_summary["suites_failed"]))
    except asyncio.TimeoutError:
        startup_runtime_flags.set_seeding_active(False)
        monitoring.set_gauge("seed.completed", 0.0)
        logger.warning(
            "seed.timeout timeout_seconds=%d",
            settings.seed_timeout_seconds,
        )
    except Exception:
        startup_runtime_flags.set_seeding_active(False)
        monitoring.set_gauge("seed.completed", 0.0)
        logger.warning("seed.startup_failed", exc_info=True)

    # Warm the live bar feed: connect, subscribe to the active contract, seed
    # the series from the DB and heal any tail gap. Best-effort — bars must
    # never block or crash startup.
    if bar_feed:
        try:
            await bar_feed.connect()
            bars_symbol, _, bars_exchange = active_instrument.partition(":")
            if not bars_exchange:
                bars_exchange = "COMEX"
            await bar_feed.subscribe(bars_symbol, bars_exchange)
            await bar_feed.seed_from_db_and_heal(bars_symbol, bars_exchange)
            logger.info("bars.feed_status %s", bar_feed.get_status())
        except Exception:
            logger.warning("bars.startup_failed", exc_info=True)

    # D5's other half. The cron only fires at the settlement hour, so a process
    # that was down across it, through a deploy, a wedge or a weekend outage,
    # would otherwise carry a contract the tape has already left until the next.
    # It runs LAST of the startup steps, after the bar-feed block above, because
    # commit_roll dispatches _on_instrument_change and that listener resubscribes
    # the bar feed: run it any earlier and the feed is not yet connected, so the
    # listener's subscribe raises and every startup roll leaves the bar feed on
    # the rolled-off contract. Here the listener finds a connected, subscribed,
    # seeded feed and does exactly what it does for a roll found mid-session, and
    # the active_instrument read above has already happened, so there is nothing
    # for the listener's rebind of it to race.
    await run_roll_gate_once(trigger="startup")

    # Hourly briefs + the session-open brief are registered in the scheduling
    # section above. Startup: generate a specialist-fused brief now so the 10-min
    # signal loop has a live snapshot from the start (only if GC is open and no
    # current brief exists yet).
    asyncio.create_task(weekly_brief_catch_up())

    async def _startup_bias_brief() -> None:

        now = datetime.now(timezone.utc)
        if not active_market_hours.is_open(now):
            logger.info("Startup brief skipped: %s market closed", product_spec.root_symbol)
            return
        snapshot = orchestrator.get_live_specialist_bias()
        if _live_specialist_bias_is_current(snapshot, now):
            logger.info("Startup brief skipped: a current brief already exists")
            return
        await generate_hourly_brief(source_label="STARTUP")

    asyncio.create_task(_startup_bias_brief())

    # Start UOA signal provider
    uoa_signal_provider.start()
    logger.info("BookSmart is LIVE")

    # ── 15. Main processing loop ────────────────────────────────────────────
    # #68/D147: the ES consumer was measured taking ZERO events for seven
    # minutes while the loop stayed alive, so the queue filled at the full
    # arrival rate until NATS shed the client. The watchdog names the await
    # holding it — the one thing the counters could not say.
    from .monitoring.consumer_stall import FeedConsumerWatchdog

    feed_watchdog = FeedConsumerWatchdog()

    async def process_feed():
        """Main feed processing loop — routes events to indicators."""
        # First statement, per C-D9: from here on the queue is drained, so a
        # book that stays empty is a book Rithmic never re-imaged rather than
        # one whose events are still sitting behind a consumer that has not
        # started. The re-seed lever's wait is timed from this.
        book_drain_live.set()

        from .core.types import BBOEvent, OrderBookEvent, OrderBookSnapshot, TradeEvent

        last_signal_level_second: int | None = None
        large_trade_pipeline_stats = {
            "trades_skipped_market_gate": 0,
        }
        last_large_trade_observability_log_at = datetime.now(timezone.utc)

        async def stream_with_idle_ticks():
            """Yield feed events plus one-second idle ticks without changing BaseFeed."""
            iterator = feed.stream().__aiter__()
            pending_event = asyncio.create_task(anext(iterator))
            try:
                while True:
                    done, _ = await asyncio.wait({pending_event}, timeout=1.0)
                    if not done:
                        yield None
                        continue
                    try:
                        event = pending_event.result()
                    except StopAsyncIteration:
                        return
                    pending_event = asyncio.create_task(anext(iterator))
                    yield event
            finally:
                if not pending_event.done():
                    pending_event.cancel()
                    await asyncio.gather(pending_event, return_exceptions=True)

        def log_large_trade_observability() -> None:
            nonlocal last_large_trade_observability_log_at
            now = datetime.now(timezone.utc)
            if (now - last_large_trade_observability_log_at).total_seconds() < 60:
                return
            tracker_state = large_trades.get_state(now=now)
            feed_status = feed.get_status() if hasattr(feed, "get_status") else {}
            logger.info(
                "large_trade.pipeline_observability",
                extra={
                    "threshold_contracts": tracker_state.get("threshold_contracts"),
                    "tracker_trades_seen": tracker_state.get("trades_seen"),
                    "tracker_alerts_fired": tracker_state.get("alerts_fired"),
                    "tracker_followthroughs_fired": tracker_state.get("followthroughs_fired"),
                    "trades_skipped_market_gate": large_trade_pipeline_stats[
                        "trades_skipped_market_gate"
                    ],
                    "queue_overflow_drops": feed_status.get("queue_overflow_drops"),
                    "queue_overflow_drops_by_type": feed_status.get("queue_overflow_drops_by_type"),
                    "dropped_from_queue_by_type": feed_status.get("dropped_from_queue_by_type"),
                    "deserialize_drops_by_type": feed_status.get("deserialize_drops_by_type"),
                    "deserialize_errors": feed_status.get("deserialize_errors"),
                    "bridge_trade_count": feed_status.get("bridge.trade_count"),
                    "bridge_trade_frames_received": feed_status.get("bridge.trade_frames_received"),
                    "bridge_trade_dropped_presence": feed_status.get(
                        "bridge.trade_dropped_presence"
                    ),
                    # The three `flagged_*` counters are an upper bound on the loss
                    # term: Rithmic set LAST_TRADE and the bridge still could not
                    # read the print. The two `unflagged_*` are frames it never
                    # called a print at all. D319 read them live and the bound is
                    # loose: `flagged_no_data` is dominated by the options
                    # resubscribe snapshot, a frame per subscribed strike with price
                    # and size zero for anything that has not traded, which is
                    # correct to drop. Steady-state loss measured at 0.00%.
                    "bridge_trade_dropped_unflagged_no_data": feed_status.get(
                        "bridge.trade_dropped_unflagged_no_data"
                    ),
                    "bridge_trade_dropped_unflagged_partial": feed_status.get(
                        "bridge.trade_dropped_unflagged_partial"
                    ),
                    "bridge_trade_dropped_flagged_no_price": feed_status.get(
                        "bridge.trade_dropped_flagged_no_price"
                    ),
                    "bridge_trade_dropped_flagged_no_size": feed_status.get(
                        "bridge.trade_dropped_flagged_no_size"
                    ),
                    "bridge_trade_dropped_flagged_no_data": feed_status.get(
                        "bridge.trade_dropped_flagged_no_data"
                    ),
                },
            )
            last_large_trade_observability_log_at = now

        while True:
            if not market_data_allowed():
                # A closed market is not a stall — measured queue depth while
                # the gate is CLOSED averages 11.4, against 7446 while OPEN.
                feed_watchdog.tick()
                await asyncio.sleep(1)
                continue

            async for event in stream_with_idle_ticks():
                # Before the body, so a stall duration is time spent in the
                # body — `stream_with_idle_ticks` yields None every 1 s, so
                # this ticks at >= 1 Hz even on a silent tape.
                feed_watchdog.tick()
                try:
                    if not market_data_allowed():
                        break
                    if event is None:
                        continue
                    event_timestamp = getattr(event, "exchange_timestamp", None) or getattr(
                        event,
                        "timestamp",
                        None,
                    )
                    if not market_data_allowed(event_timestamp):
                        if isinstance(event, TradeEvent):
                            large_trade_pipeline_stats["trades_skipped_market_gate"] += 1
                        continue
                    if isinstance(event, (TradeEvent, BBOEvent)) and _event_predates_capture_boundary(
                        event,
                        getattr(capture_recorder, "started_at", None),
                    ):
                        continue

                    if isinstance(event, TradeEvent):
                        log_large_trade_observability()
                        await event_bus.publish(event)
                        large_trade_alert = large_trades.on_trade(event)
                        if large_trade_alert is not None:
                            logger.info(
                                "large_trade.alert_emitted",
                                extra={
                                    "instrument": large_trade_alert.instrument,
                                    "threshold_contracts": large_trade_alert.threshold_contracts,
                                    "trade_volume": large_trade_alert.trade_volume,
                                    "side": large_trade_alert.side.value,
                                    "price": large_trade_alert.price,
                                    "trade_id": large_trade_alert.trade_id,
                                },
                            )
                            await event_bus.publish(large_trade_alert)
                        for followthrough_alert in large_trades.drain_followthrough_alerts():
                            logger.info(
                                "large_trade.followthrough_emitted",
                                extra={
                                    "instrument": followthrough_alert.instrument,
                                    "stage": followthrough_alert.stage,
                                    "threshold": followthrough_alert.threshold,
                                    "volume_total": followthrough_alert.volume_total,
                                    "side": followthrough_alert.side.value,
                                    "originating_trade_id": followthrough_alert.originating_trade_id,
                                },
                            )
                            await event_bus.publish(followthrough_alert)
                        await absorption.on_trade(event)
                        await delta.on_trade(event)
                        volume_profile.on_trade(event)
                        await svi.on_trade(event)
                        level_reaction_monitor.on_trade(event)
                        # The tape's only route into the marker chain, which is
                        # otherwise book-only. F16 needs it to tell a level that
                        # was consumed from one that was cancelled.
                        heatmap.on_trade(event)

                        # Cross active signals against the latest print for
                        # TARGET_HIT / STOP_HIT, throttled to once per trade second.
                        second = int(event.exchange_timestamp.timestamp())
                        if second != last_signal_level_second:
                            await orchestrator.check_signal_levels(
                                active_instrument,
                                event.price,
                                event.exchange_timestamp,
                            )
                            last_signal_level_second = second

                    elif isinstance(event, BBOEvent):
                        await event_bus.publish(event)
                        order_book.update_bbo(event)

                    elif isinstance(event, OrderBookEvent):
                        order_book.process_mbo_event(event)
                        # Surface MBO action (ADD/DELETE/MODIFY) into the
                        # heatmap dynamics tracker so stack/pull events carry
                        # MBO event counts for downstream consumers.
                        heatmap.on_mbo_event(event.action)
                        heatmap.on_book_update(order_book)
                        level_reaction_monitor.on_book(order_book)

                    elif isinstance(event, OrderBookSnapshot):
                        # MBP updates can be deltas (including zero-size deletes),
                        # not only full snapshots.
                        order_book.replace_mbp_levels(
                            event.bids,
                            event.asks,
                            update_type=event.update_type,
                        )
                        heatmap.on_book_update(order_book)
                        level_reaction_monitor.on_book(order_book)
                except Exception:
                    logger.exception("Error processing %s", type(event).__name__)

            await asyncio.sleep(1)

    # Run until shutdown
    shutdown_event = asyncio.Event()

    def handle_signal(sig):
        logger.info("Received signal %s — shutting down...", sig)
        shutdown_event.set()

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, lambda s=sig: handle_signal(s))
        except NotImplementedError:
            # Windows doesn't support add_signal_handler
            pass

    feed_task = asyncio.create_task(process_feed())
    feed_watchdog_task = asyncio.create_task(feed_watchdog.watch(feed_task))
    market_hours_task = asyncio.create_task(market_hours_feed_supervisor())
    # session_monitor detects 4-session (ASIA/SYDNEY/LONDON/NEW_YORK) transitions:
    # it captures the previous-session recap, resets the delta session CVD, and
    # drives the historical hi/lo recompute on the boundary.
    # ── Regime-transition detector (Plan 2 §B.2) — constructed HERE, in the
    # task-creation region, because every dependency (delta / svi /
    # orchestrator / event_bus / ai_config) is in scope; the earlier
    # DeltaTracker site would NameError on `orchestrator`. Dark by default:
    # the loop below no-ops until AI_REGIME_TRANSITION_ENABLED flips.
    from .signals.regime_transitions import RegimeTransitionDetector

    def _fresh_specialist_snapshot():
        # §B.2: never bind the raw accessor — freshness-gate the snapshot.
        snap = orchestrator.get_live_specialist_bias()
        if snap is not None and _live_specialist_bias_is_current(
            snap, datetime.now(timezone.utc)
        ):
            return snap
        return None

    regime_transition_detector = RegimeTransitionDetector(
        ladder_getter=lambda: delta.get_regime_ladder(active_symbol),
        svi_getter=lambda: svi.get_current_state(active_symbol),
        snapshot_getter=_fresh_specialist_snapshot,
        event_bus=event_bus,
        instrument=active_symbol,
        confirm_minutes=ai_config.regime_transition_confirm_minutes,
        cooldown_seconds=ai_config.regime_transition_cooldown_seconds,
    )

    async def regime_transition_loop():
        # `time` is datetime.time in this module, so the wall-clock minute key
        # uses now.timestamp() — identical epoch semantics to time.time().
        last_minute: int | None = None

        while True:
            try:
                await asyncio.sleep(15)
                now = datetime.now(timezone.utc)
                due, last_minute = _regime_tick_due(
                    enabled=ai_config.regime_transition_enabled,
                    market_open=active_market_hours.is_open(now),
                    last_minute=last_minute,
                    now_epoch=now.timestamp(),
                )
                if not due:
                    continue
                await regime_transition_detector.evaluate_minute(now)
            except asyncio.CancelledError:
                raise
            except Exception:
                logger.exception("regime_transition_loop error")

    session_monitor_task = asyncio.create_task(session_monitor())
    liquidity_task = asyncio.create_task(liquidity_snapshot_loop())
    clusterer_checkpoint_task = asyncio.create_task(clusterer_checkpoint_loop())
    level_reaction_tracking_task = asyncio.create_task(level_reaction_tracking_loop())
    svi_task = asyncio.create_task(svi_snapshot_loop())
    absorption_finalize_task = asyncio.create_task(absorption_finalize_loop())
    delta_task = asyncio.create_task(delta_snapshot_loop())
    hedging_task = asyncio.create_task(hedging_snapshot_loop())
    # Frontend v2 WS data-plane loops (plan §4.3): regime 5s / COB 10s / VP 30s;
    # killzone 30s (P3-0 — KILLZONE_UPDATE current-session broadcast).
    regime_ws_task = asyncio.create_task(regime_ws_loop())
    cob_ws_task = asyncio.create_task(cob_ws_loop())
    volume_profile_ws_task = asyncio.create_task(volume_profile_ws_loop())
    killzone_ws_task = asyncio.create_task(killzone_ws_loop())
    # Single specialist-fed signal loop (the sole production path).
    signal_task = asyncio.create_task(specialist_live_signal_loop())
    # Plan 4 §1.11 measurement-only observer: 60s flush of dirty placement paths
    # (activation/target-cross/terminal already persist immediately). Inert when
    # construction is legacy — no signal carries a placement_path then.
    placement_path_flush_task = asyncio.create_task(orchestrator.placement_path_flush_loop())
    regime_transition_task = asyncio.create_task(regime_transition_loop())
    monitoring_task = asyncio.create_task(monitoring.run_loop())
    manual_brief_task = None
    if manual_brief_trigger_enabled:
        manual_brief_task = asyncio.create_task(manual_brief_trigger_loop())
        logger.info(
            "Manual brief trigger enabled: file=%s poll=%ss",
            manual_brief_trigger_file,
            manual_brief_poll_seconds,
        )

    options_stream_task = None
    if options_feed and options_feed.is_streaming():
        options_stream_task = asyncio.create_task(options_stream_loop())
        logger.info("Options streaming task started")

    try:
        await shutdown_event.wait()
    except KeyboardInterrupt:
        pass
    finally:
        logger.info("Shutting down...")
        feed_task.cancel()
        feed_watchdog_task.cancel()
        market_hours_task.cancel()
        session_monitor_task.cancel()
        liquidity_task.cancel()
        clusterer_checkpoint_task.cancel()
        level_reaction_tracking_task.cancel()
        svi_task.cancel()
        absorption_finalize_task.cancel()
        delta_task.cancel()
        hedging_task.cancel()
        regime_ws_task.cancel()
        cob_ws_task.cancel()
        volume_profile_ws_task.cancel()
        killzone_ws_task.cancel()
        signal_task.cancel()
        placement_path_flush_task.cancel()
        regime_transition_task.cancel()
        monitoring_task.cancel()
        if recorder_task:
            recorder_task.cancel()
        if manual_brief_task:
            manual_brief_task.cancel()
        if options_stream_task:
            options_stream_task.cancel()
        # A-D32: the sampler is a producer, so it stops at the end of the
        # producer-cancel run and before the writer's final flush below.
        await _stop_sampler(sampler_task)
        # The runner is a producer for the same reason the sampler is, and it
        # shares the recorder's writer, so its drain has to precede the final
        # flush below or the rows it produces are discarded silently. A drain
        # queued after that line passes every unit test, because those build
        # their own writer, and produces nothing in production.
        episode_runner.drain()
        await ws_server.stop()
        if capture_recorder:
            await capture_recorder.disconnect()
        if coverage_tracker:
            coverage_tracker.flush_final()
        await _stop_writer(writer, writer_task)
        uoa_signal_provider.stop()
        await monitoring.stop()
        await feed.disconnect()
        if bar_feed:
            try:
                await bar_feed.disconnect()
            except Exception:
                logger.warning("bars.shutdown_failed", exc_info=True)
        if options_feed:
            await options_feed.disconnect()
        await bot.stop()
        await scheduler.shutdown()
        from .core.booksmart_data import close_booksmart_data
        from .core.database import close_postgres

        await close_postgres()
        await close_booksmart_data()
        logger.info("BookSmart shut down cleanly")


def run() -> None:
    """Entry point for the application."""
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    run()

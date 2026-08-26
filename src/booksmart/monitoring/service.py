"""MonitoringService — asyncio background task for metrics collection and alerting.

Runs inside the main BookSmart process.  Every 30 s it:

1. Collects process / feed / DB health metrics into the registry.
2. Flushes the registry and writes the batch to ``system_metrics``.
3. Evaluates threshold rules and fires Telegram alerts for sustained violations.

A heartbeat message is sent to Telegram every 5 minutes during market hours.
"""

from __future__ import annotations

import asyncio
import os
import shutil
import sys
from collections import deque
from datetime import datetime, timezone
from decimal import Decimal

import psutil
import structlog
from sqlalchemy import text

from ..core.database import get_pg_session, pg_health_check
from ..core.models import SystemMetricModel
from ..products import get_active_product
from ..telegram.formatters import (
    format_monitoring_alert,
    format_monitoring_heartbeat,
    format_monitoring_started,
    format_monitoring_stopped,
)
from .heap_census import census
from .registry import MetricsRegistry

logger = structlog.get_logger(__name__)


def _market_open(now: datetime | None = None) -> bool:
    """Market-hours gate — delegates to the ACTIVE product spec (no GC pin)."""
    return get_active_product().market_hours.is_open(now)

# ── Threshold definitions ────────────────────────────────────────────────────

# The one staleness number, shared with the signal loop's emission gate
# (``main._record_stale_feed_skip``) so that an operator alert and a declined
# slot can never be calibrated apart. Its calibration is recorded on the rule
# that consumes it below. Note the two do not fire together: the gate declines
# at this value, while the alert needs two consecutive violating cycles and so
# pages at roughly 150 to 180 s.
FEED_STALE_THRESHOLD_SECONDS = 120

# The tape-stall detector, added after the 2026-08-19 outage
# (docs/tape-persistence-outage-2026-08-19.md). It watches the SYMPTOM, so it
# survives a cause nobody has thought of: the readiness race that caused that
# outage is fixed, and this fires whatever stops the writes next.
#
# It reads the stored record rather than any process's own opinion of itself.
# That is the lesson of the outage: four independent health signals stayed green
# for 24 hours and every one of them was a process reporting on itself, while
# the tape's absence existed only in the database.
#
# Calibrated 2026-08-20 over 2026-08-12 to 2026-08-18. The longest run of open
# minutes carrying no live trade row was 61 minutes, starting 2026-08-17 13:51Z,
# and every run at that scale sits inside RTH where public.trades has known
# permanent holes with no backfill. Three hours is just under 3x that ceiling,
# and it turns a 30-hour outage into a 3-hour one.
TAPE_STALE_THRESHOLD_SECONDS = 3 * 60 * 60

# The market-open proxy, and the reason this is a comparison rather than a plain
# freshness threshold: when the market shuts, both readings go stale together and
# the alarm sleeps. Minute bars are the right partner because they are written by
# whichever feed is serving, so they stayed current right through the outage --
# which is what a detector needs. Pairing against LIVE-stamped bars instead would
# have gone quiet in exactly the state this exists to catch, because a startup
# replay re-stamps source and the 08-14 to 08-19 bars all read 'history'.
BARS_FRESH_THRESHOLD_SECONDS = 10 * 60


def tape_is_stalled(
    *,
    tape_age_seconds: float | None,
    bars_age_seconds: float | None,
) -> bool:
    """True when bars are arriving and the live tape is not.

    Split out from the collector so it is testable without a database, the same
    shape ``monitoring/consumer_stall.py`` uses to keep ``observe`` off the
    clock. A missing reading is never an alarm: an empty table or a failed query
    is absence of evidence, and this rule pages at CRITICAL.
    """
    if tape_age_seconds is None or bars_age_seconds is None:
        return False
    if bars_age_seconds > BARS_FRESH_THRESHOLD_SECONDS:
        return False
    return tape_age_seconds > TAPE_STALE_THRESHOLD_SECONDS


_THRESHOLDS: list[dict] = [
    {
        "key": "process.memory_mb",
        "op": "gt",
        "value": 1500,
        "severity": "WARNING",
        "template": "Memory high: {value:.0f} MB",
    },
    {
        "key": "db.healthy",
        "op": "eq",
        "value": 0,
        "severity": "CRITICAL",
        "template": "Database unreachable",
    },
    {
        # Deliberately NOT conditioned on the recorder flags. The 2026-08-19
        # outage was invisible because every check asked a process whether it
        # thought it was healthy; this one asks the table what it actually
        # holds, and it should keep working when the reason is one no guard
        # anticipated.
        "key": "db.tape_stalled",
        "op": "eq",
        "value": 1,
        "severity": "CRITICAL",
        "template": (
            "TAPE NOT STORING: minute bars are current and no live trade has "
            "been written for over 3 hours. The market is open and the record "
            "is not being kept. Check the recorder and db.tape_live_age_seconds."
        ),
    },
    {
        "key": "feed.connected",
        "op": "eq",
        "value": 0,
        "severity": "CRITICAL",
        "template": "Feed disconnected",
    },
    {
        "key": "bridge.connected",
        "op": "eq",
        "value": 0,
        "severity": "CRITICAL",
        "template": "Rithmic bridge unreachable",
    },
    {
        "key": "bridge.heartbeat_rtt_ms",
        "op": "gt",
        "value": 5000,
        "severity": "WARNING",
        "template": "Bridge heartbeat RTT high: {value:.0f}ms",
    },
    {
        # The rule above cannot fire on the condition it appears to watch.
        # ``BridgeMetrics.HeartbeatRttMs`` is assigned only on the path that
        # handles a heartbeat REPLY, so when Rithmic stops answering the field
        # keeps its last good value: the gauge freezes at ~30ms rather than
        # climbing past 5000. ``bridge.connected`` misses it too, because the
        # bridge goes on publishing state STREAMING throughout.
        #
        # 120s is calibrated, not guessed: over one bridge process life
        # (2026-08-14, 73 minutes) the 152 gaps between answered heartbeats ran
        # 21.4s min, 30.0s median, 36.5s p95, 45.1s max against a 30s nominal
        # cadence, and the only gap above 45s sat at the edge of a degraded
        # episode. 120s is four missed heartbeats and 2.7x the worst legitimate
        # gap, so a bridge that is merely a beat late cannot trip it.
        #
        # WARNING, not CRITICAL: market data kept flowing through that same
        # degraded episode (feed.last_tick_age_seconds 0.0003-0.19s). This is a
        # control channel that has gone quiet, not a dark desk, and the alarm
        # for a dark desk already exists below.
        #
        # sustain 0 for the same reason as feed.last_tick_age_seconds: the
        # metric IS a duration, so a 120s age already means 120s of measured
        # silence and the default sustain would only double-count it.
        "key": "bridge.heartbeat_age_seconds",
        "op": "gt",
        "value": 120,
        "severity": "WARNING",
        "template": (
            "Bridge heartbeat stale: no reply for {value:.0f}s. The RTT gauge "
            "is frozen rather than high, so check the Rithmic link."
        ),
        "sustain": 0,
    },
    {
        # Data CURRENCY, which is not data ARRIVAL (2026-08-21 feed lag, D351).
        # The bridge served a tape 470-489s behind the market for most of one
        # cash session and every rule above stayed silent, because it had not
        # disconnected or stalled: it had fallen to ~38% of real time under the
        # ES/NQ option chains and was publishing 13,000-15,500 msg/s of
        # increasingly old data. feed.last_tick_age_seconds is the rule that
        # hurts here — it measures how long since a tick ARRIVED, and ticks
        # were arriving every 50 microseconds, so it read the healthiest number
        # on the board throughout.
        #
        # 180s is calibrated, not guessed. Reconstructed from 46 large_trade
        # emissions that day, each carrying the log's wall clock beside the
        # Rithmic exchange ssboe of the print behind it: 08:03 to 13:11 ran
        # 0-9s behind with three self-correcting spikes at 17.9s, 69.5s and
        # 83.6s, then climbed monotonically from the 13:30 cash open through
        # 47.8s, 86.6s, 175.2s to 491.0s. 180s is 2.15x the worst spike that
        # recovered unaided, and it is also where a human noticed with no
        # instrument at all.
        #
        # CRITICAL, unlike the heartbeat rule above. That one is a degraded
        # control channel while market data still flows. This is worse than a
        # dark feed: a dark feed is visibly dark, and this one looks live while
        # every price on it is wrong, so signals get emitted against it.
        #
        # sustain 0 for the same reason as its two neighbours: the metric IS a
        # duration, so a 180s age already means 180s of measured lag.
        "key": "bridge.feed_age_seconds",
        "op": "gt",
        "value": 180,
        "severity": "CRITICAL",
        "template": (
            "FEED LAGGING: data is {value:.0f}s behind the market. Ticks are "
            "still arriving, so the link is fine and the bridge cannot keep "
            "up. Check its CPU and the option-chain subscriptions."
        ),
        "sustain": 0,
    },
    {
        # Data freshness (2026-07-27 blackout, #119). The feed went dark for
        # 3h36m and NOTHING fired: feed.connected and bridge.connected both read
        # 1 the whole time because they measure the NATS link and the bridge's
        # status stream, neither of which notices that Rithmic stopped sending.
        # This is the only rule that watches the data itself.
        #
        # 120s is calibrated, not guessed: over 2026-07-27's open-and-connected
        # windows the worst gap between consecutive quotes was 15.0s (GCQ6,
        # thin overnight Globex; ES 6.6s, NQ 2.2s). Every gap above 60s that day
        # began within ~100ms across all three products and ended on the same
        # second — a shared-source outage, not market quiet. 120s is 8x the
        # worst legitimate gap, so an instrument that is merely illiquid cannot
        # trip it. The stamp behind this covers ALL tick types (trade, BBO,
        # book), so a product that simply is not printing still looks fresh.
        #
        # sustain 0 because the metric IS a duration — a 120s age already means
        # 120s of measured silence, and the default 120s sustain would only
        # double-count it. Evaluation still needs two consecutive violating
        # cycles (see _evaluate_thresholds), so this pages at ~150-180s of
        # silence rather than the 3h36m it took a human to notice.
        "key": "feed.last_tick_age_seconds",
        "op": "gt",
        "value": FEED_STALE_THRESHOLD_SECONDS,
        "severity": "CRITICAL",
        "template": (
            "FEED STALE: no market data for {value:.0f}s — the link is up but "
            "the source is silent; check the Rithmic gateway."
        ),
        "sustain": 0,
    },
    {
        "key": "options.connected",
        "op": "eq",
        "value": 0,
        "severity": "CRITICAL",
        "template": "Options feed down",
        # Documented warm-up/discovery is 70-110s+ and reconnects ~2-3 min,
        # so the global 120s sustain would false-fire at every reopen.
        "sustain": 300,
    },
    {
        # Event-loop stall (2026-06-09 slow-consumer incident): the max lag
        # sampled since the previous cycle. Sustained multi-second lag means
        # synchronous work is starving the NATS read path. Must stay high
        # across consecutive cycles to fire, so a single transient spike does
        # not page.
        "key": "event_loop.lag_ms",
        "op": "gt",
        "value": 2000,
        "severity": "WARNING",
        "template": "Event-loop lag sustained: {value:.0f}ms",
    },
    {
        # The half of "the tape is not being stored" that the boot guard in
        # main._require_postgres_for_recorder cannot see: the writer is alive
        # and every flush is failing. The counter has been collected since
        # before the 2026-08-19 outage and no rule has ever read it, so this
        # condition stored nothing and said nothing.
        #
        # Read it against recorder.flush_retries, which counts the batches a
        # retry saved: a rising pair says the database is unhealthy and the
        # retry is holding, and a rise here with a flat retry count says the
        # retry is not the right remedy.
        "key": "recorder.write_errors",
        "op": "delta_gt",
        "value": 0,
        "severity": "CRITICAL",
        "template": (
            "Recorder write failing: {value:.0f} flush errors total. Rows are "
            "being produced and not stored. Check DB health and the recorder "
            "queue before the queue cap turns this into ingest loss."
        ),
        "sustain": 0,
    },
    {
        "key": "recorder.rows_dropped",
        "op": "delta_gt",
        "value": 0,
        "severity": "WARNING",
        "template": "Recorder dropping rows: {value:.0f} total",
        "sustain": 120,
    },
    {
        # Commit-coupled ingest loss (Phase 5, C-1): any new loss row means a
        # batch was dropped before commit and data_coverage was force-closed.
        #
        # #156, 2026-08-12: the old wording promised the window was "preserved
        # as a gap for backfill", which reads as "this will be repaired". For
        # trades that was false, and measurement is what settled it: repair ran
        # through a LIMIT 1 over a backfill sub-range minutes to hours wide, and
        # every hole measured in production sat inside 383 to 12,013 surviving
        # rows, so synthesis was skipped and the range was re-detected and
        # re-skipped on every boot forever.
        #
        # T24 Layer 1 closed that on 2026-08-18: the check is a contiguity test
        # now, so the hole IS repaired. The wording still stands, for the second
        # reason rather than the first. The repair is synthetic, derived from
        # bar OHLCV and written source='backfill_vp', so what comes back is
        # approximated signed volume and not the real tick history the recorder
        # dropped. An alert that tells the operator the loss is already handled
        # is worse than one that says nothing.
        "key": "recorder.ingest_loss_rows",
        "op": "delta_gt",
        "value": 0,
        "severity": "CRITICAL",
        "template": (
            "INGEST LOSS: {value:.0f} rows dropped before commit. "
            "data_coverage force-closed, so the gap is recorded rather than "
            "hidden. Backfill repairs minute bars only: a lost TRADE range is "
            "NOT repairable once live rows survive anywhere near it. "
            "Check DB health / recorder queue."
        ),
        "sustain": 0,
    },
    {
        # Bridge gateway failover (Phase 10, C-4): a rotation means the current
        # Rithmic gateway hit repeated transport failures and we switched hosts.
        "key": "bridge.gateway_rotations",
        "op": "delta_gt",
        "value": 0,
        "severity": "WARNING",
        "template": (
            "BRIDGE FAILOVER: rotated Rithmic gateway ({value:.0f} rotation(s)) — "
            "verify feed continuity; regional gateway may be down."
        ),
        "sustain": 0,
    },
    {
        # Bridge NATS backpressure (Phase 10, C-11): the bounded tick queue dropped
        # ticks, so downstream stores may have gaps.
        "key": "bridge.nats_dropped_ticks",
        "op": "delta_gt",
        "value": 0,
        "severity": "WARNING",
        "template": (
            "BRIDGE BACKPRESSURE: {value:.0f} tick(s) dropped at the NATS publisher "
            "queue — downstream may have gaps; check NATS health."
        ),
        "sustain": 0,
    },
]

_SUSTAINED_SECONDS = 120  # condition must be true for this long before alerting
_COOLDOWN_SECONDS = 600  # 10 minutes between repeated alerts for same key
_COLLECTION_INTERVAL = 30  # seconds between collection cycles
_HEARTBEAT_INTERVAL = 300  # 5 minutes between Telegram heartbeats
_LAG_PROBE_INTERVAL = 1.0  # seconds between event-loop lag samples
# Seconds between heap censuses. The wedge cycle it was built for runs 1.4 to
# 2.7 hours, so 10 minutes gives 8 to 16 samples to read growth across while
# staying far sparser than the ~35 s collection cycle.
_HEAP_CENSUS_INTERVAL = 600.0

# Feed-reconnect rate alert (2026-06-09 incident signature: a reconnect every
# 30 min). Fire when this many reconnects land inside the window, then hold off
# for the cooldown so a flapping feed produces one alert per window, not a
# storm.
_RECONNECT_RATE_COUNT = 2
_RECONNECT_RATE_WINDOW_SECONDS = 1800  # 30 minutes
_RECONNECT_ALERT_COOLDOWN_SECONDS = 1800  # one rate alert per 30-min window

# Options pipeline-duration WARNING threshold (Phase A timing). Env-tunable so
# ops can retune without a redeploy.
#
# 30s, not the original 5s (bug register S24): the pipeline legitimately takes
# ~27s (measured: gex_ms=14850 + buckets_ms=12494), it runs every 30 MINUTES
# (OptionsEngine.PIPELINE_INTERVAL_SEC), and it runs OFF the event loop via
# asyncio.to_thread — a 1.5% duty cycle that costs nothing operationally. A 5s
# ceiling therefore fired on EVERY run, forever; the 10-minute cooldown only
# capped how fast it spammed. An alert that is always true is worse than no
# alert, because it trains the operator to ignore the channel — the same
# disease as the latched watchdog (S22). This flags a genuine regression in
# pipeline cost while staying quiet in normal operation.
_PIPELINE_DURATION_WARN_MS = float(
    os.getenv("OPTIONS_PIPELINE_DURATION_WARN_MS", "30000")
)
_PIPELINE_DURATION_COOLDOWN_SECONDS = 600  # one duration warning per 10 min
_HYPERTABLE_SIZE_TABLES = (
    "trades",
    "bbo_quotes",
    "mbp_snapshots",
    "options_trades",
    "large_trade_alerts",
    "large_trade_followthroughs",
    "svi_alerts",
    "uoa_events",
    "heatmap_columns",
)
# pgdata growth is measured over a TRAILING WINDOW of samples, not against the
# immediately preceding 30s cycle: extrapolating a single short cycle to GB/day
# false-fires on bursty WAL/autovacuum/chunk allocation (~745 KB in one 30s
# cycle already exceeds 2 GB/day). Hold the gauge at 0 until the window is at
# least MIN_WINDOW, then trim samples older than HORIZON.
#
# The window TRIMS and never resets, which is the whole of the difference from
# the baseline-roll this replaces (D422). That version rolled the baseline onto
# the current sample after HORIZON, which restarted the clock, so the gauge went
# back to publishing a hard 0.0 until the new window reached MIN_WINDOW again.
# Measured on GC over 24h: 30 such zero-runs, mean span 614s against the 600
# predicted. 0.0 is not "unknown" downstream - it lands in system_metrics and is
# read as a rate, where it cannot be told apart from a database that has stopped
# growing.
#
# The horizon is 6h rather than the previous 1h because 1h is not actually
# smooth: measured on GC over 24h the gauge's own non-zero readings have a
# standard deviation of 4.6 GB/day around a mean of 4.1, against a true net of
# 3.49. A single compression or vacuum event frees over a gigabyte at once (the
# largest measured drop is 1.4887 GB), which a 1h window cannot absorb and a 6h
# window can. Detection latency is not the binding constraint here: headroom is
# 84 days, so a rate that settles over hours is still orders of magnitude faster
# than the thing it is watching.
_PGDATA_GROWTH_MIN_WINDOW_SECONDS = 600.0  # 10 min minimum before extrapolating
_PGDATA_GROWTH_HORIZON_SECONDS = 21600.0  # trim samples older than ~6 h

# The path whose free space bounds pgdata. The container mount and the host's
# D:/booksmart-data/pgdata are the same physical volume, so this measures the
# disk the database actually grows into.
_PGDATA_VOLUME_PATH = os.getenv("PGDATA_VOLUME_PATH", "/app/data")

# Days of headroom below which the disk is worth acting on. A RATE threshold
# cannot make this call: measured 2026-08-26 the database grows 3.49 GB/day
# against 294.3 GB free, which is 84 days of headroom, and bbo_quotes reaches
# its 90-day retention in about 42, so growth plateaus long before the disk is
# threatened. Any rate threshold low enough to catch a real runaway also fires
# continuously on that benign, self-limiting growth. Days-to-full carries both
# terms and so can tell the two apart.
_PGDATA_DAYS_TO_FULL_WARN = float(os.getenv("PGDATA_DAYS_TO_FULL_WARN", "21"))

# Reported when growth is zero or not yet measurable. A large finite number
# rather than inf or 0: inf does not survive the numeric(20,4) column the
# metrics table uses, and 0 would read as "full now", which is the exact
# inversion of what a flat database means.
_PGDATA_DAYS_TO_FULL_SENTINEL = 9999.0

# Days-to-full needs a WIDER window than the rate gauge does, and the split is
# the point rather than an inconsistency.
#
# The rate is an informational series, so a noisy early reading is honest and
# 600 s is a reasonable place to start reporting one. Days-to-full is the input
# to an alert compared against a fixed threshold, so it inherits the whole
# extrapolation error instead of merely displaying it. At 600 s that error is a
# 144x multiplier to a day: the largest single pgdata movement measured on GC
# over 24h is 1.4887 GB, an ordinary compression or checkpoint event, and
# 1.4887 x 144 is 214 GB/day, which against 294 GB free is 1.4 days and fires a
# WARNING. The sample deque starts empty in a fresh process, so that fired ten
# minutes into every container recreate.
#
# Half the horizon is the floor because it is the first width at which a single
# largest-measured event cannot cross the threshold on its own: the alert needs
# a rate above free_gb / 21, which is 14.0 GB/day today, and 1.4887 GB has to
# spread over at least 1.4887 * 86400 / 14.0 = 9188 s to fall under it. 10800 s
# clears that with margin and lands at an 8x multiplier.
#
# Expressed against the horizon rather than as a bare 10800 so retuning one
# cannot silently leave the other behind.
_PGDATA_DAYS_TO_FULL_MIN_WINDOW_SECONDS = _PGDATA_GROWTH_HORIZON_SECONDS / 2


class MonitoringService:
    """Asyncio background service for metrics collection and alerting."""

    def __init__(
        self,
        bot,
        registry: MetricsRegistry,
        *,
        feed=None,
        orchestrator=None,
        options_feed=None,
        recorder=None,
        batch_writer=None,
        db_growth_warn_gb_per_day: float = 12.0,  # D428, derivation in config.py
        instrument: str | None = None,
    ) -> None:
        self._bot = bot
        self._registry = registry
        self._feed = feed
        self._orchestrator = orchestrator
        self._options_feed = options_feed
        self._recorder = recorder
        self._batch_writer = batch_writer
        # Shared-spine keying (WP5): every system_metrics row this process writes
        # is stamped with the product it serves, so the per-product watchdog's
        # heartbeat query filters only its own. Defaults to the active product's
        # root (no longer a GC pin) when the caller omits it.
        self._instrument = instrument or get_active_product().root_symbol
        self._thresholds = [
            *_THRESHOLDS,
            {
                "key": "db.pgdata_growth_gb_per_day",
                "op": "gt",
                "value": float(db_growth_warn_gb_per_day),
                "severity": "WARNING",
                "template": "Postgres growth high: {value:.2f} GB/day",
            },
            {
                # The actionable half of D422. The rate threshold above cannot
                # separate benign pre-plateau growth from a disk about to fill,
                # because it carries only one of the two terms that decide it.
                "key": "db.pgdata_days_to_full",
                "op": "lt",
                "value": _PGDATA_DAYS_TO_FULL_WARN,
                "severity": "WARNING",
                "template": "Postgres disk headroom low: {value:.1f} days left",
            },
            {
                # The only firehose-rate BYTEA table, and the one whose retention
                # is 7 days rather than 90, so it is the first place a runaway
                # write rate shows up. 8 GiB binary, not 8e9: the difference is
                # 590 MB, which is most of a day of tier 0 at 1 Hz, so the
                # decimal form would fire late rather than merely differently.
                "key": "db.hypertable_size.heatmap_columns",
                "op": "gt",
                "value": 8 * 1024**3,
                "severity": "WARNING",
                "template": "heatmap_columns above 8 GiB: {value:.0f} bytes",
            },
        ]

        # Alert state tracking
        self._alert_state: dict[str, datetime] = {}  # key → first-seen UTC
        self._alert_cooldown: dict[str, datetime] = {}  # key → last-fired UTC
        self._last_threshold_values: dict[str, float] = {}

        # True once the options feed has reported connected at least once this
        # service lifetime. The options.connected threshold is suppressed until
        # then so a feed that has never come up (cold open / Sunday reopen)
        # cannot fire a false CRITICAL.
        self._options_seen_connected = False

        self._last_heartbeat: datetime | None = None
        self._last_heap_census: datetime | None = None
        self._process = psutil.Process()
        self._task: asyncio.Task | None = None

        # Event-loop lag probe state: max drift (ms) observed since the last
        # collection cycle exported it.
        self._lag_max_ms = 0.0
        self._lag_probe_task: asyncio.Task | None = None

        # Feed-reconnect incident tracking. The cumulative counter is exported
        # as a gauge; the window holds recent reconnect timestamps for the rate
        # alert. Only reconnect-reason resets feed this — roll/daily resets are
        # expected and must never trip the rate alert.
        self._feed_reconnects = 0
        self._reconnect_window: list[datetime] = []
        self._reconnect_alert_last: datetime | None = None
        # Trailing window of (sampled_at, pgdata_bytes). Trimmed, never reset:
        # see the HORIZON comment for why a reset is the defect D422 fixes.
        self._pgdata_samples: deque[tuple[datetime, int]] = deque()
        self._pgdata_growth_gb_per_day: float = 0.0
        # How wide the window behind that rate currently is. Days-to-full reads
        # it to decide whether the rate is trustworthy enough to alert on.
        self._pgdata_growth_window_seconds: float = 0.0

    # ── Lifecycle ─────────────────────────────────────────────────────────

    async def start(self) -> None:
        """Send startup message and prepare for collection (loop started externally)."""
        now = datetime.now(timezone.utc)
        feed_mode = self._resolve_feed_mode()
        await self._bot.broadcast_monitoring(format_monitoring_started(now, feed_mode))
        logger.info("monitoring.started", feed_mode=feed_mode)

    async def stop(self) -> None:
        """Send shutdown message."""
        now = datetime.now(timezone.utc)
        await self._bot.broadcast_monitoring(format_monitoring_stopped(now))
        logger.info("monitoring.stopped")

    def set_gauge(
        self,
        key: str,
        value: float,
        *,
        labels: dict[str, str] | None = None,
    ) -> None:
        """Public passthrough so external objects push gauges without touching
        the private registry (e.g. the Flow Analyst runtime, FG-3)."""
        self._registry.set_gauge(key, value, labels=labels)

    def set_backfill_metrics(
        self,
        *,
        gaps_found: int,
        chunks_fetched: int,
        chunks_failed: int,
        chunks_skipped_live: int,
        duration_seconds: float,
        synthetic_trades_written: int,
    ) -> None:
        """Publish startup backfill gauges into the shared registry."""
        self._registry.set_gauge("backfill.gaps_found", float(gaps_found))
        self._registry.set_gauge("backfill.chunks_fetched", float(chunks_fetched))
        self._registry.set_gauge("backfill.chunks_failed", float(chunks_failed))
        self._registry.set_gauge(
            "backfill.chunks_skipped_live",
            float(chunks_skipped_live),
        )
        self._registry.set_gauge("backfill.duration_seconds", float(duration_seconds))
        self._registry.set_gauge(
            "backfill.synthetic_trades_written",
            float(synthetic_trades_written),
        )

    # ── Main collection loop (called as asyncio task from main.py) ───────

    async def run_loop(self) -> None:
        """Infinite collection loop — meant to be wrapped in ``asyncio.create_task``."""
        # Lag probe lives and dies with the collection loop (2026-06-09
        # slow-consumer incident: event-loop stalls must stay observable).
        self._lag_probe_task = asyncio.create_task(self._lag_probe_loop())
        try:
            while True:
                try:
                    await self._collect_cycle()
                except asyncio.CancelledError:
                    raise
                except Exception:
                    logger.exception("monitoring.cycle_error")
                await asyncio.sleep(_COLLECTION_INTERVAL)
        finally:
            self._lag_probe_task.cancel()

    async def _lag_probe_loop(self) -> None:
        """Sample event-loop scheduling lag: sleep 1 s, measure wake-up drift.

        Any positive drift means the loop was blocked by synchronous work.
        Only the max since the last collection cycle is kept so the 30 s
        collection cadence cannot hide a transient multi-second stall.
        """
        loop = asyncio.get_running_loop()
        while True:
            before = loop.time()
            await asyncio.sleep(_LAG_PROBE_INTERVAL)
            lag_ms = max(0.0, (loop.time() - before - _LAG_PROBE_INTERVAL) * 1000.0)
            if lag_ms > self._lag_max_ms:
                self._lag_max_ms = lag_ms

    # ── Internal: single collection cycle ─────────────────────────────────

    async def _collect_cycle(self) -> None:
        now = datetime.now(timezone.utc)

        # 1. Collect built-in metrics
        self._collect_process_metrics()
        self._log_heap_census(now)
        await self._collect_feed_metric()
        self._collect_options_metric()
        self._collect_recorder_metric()
        await self._collect_db_metric(now)
        self._registry.set_gauge("heartbeat.alive", 1.0)

        # Cumulative reconnect count — exported every cycle so it is always
        # visible (not only on the cycle a reconnect happens to land in).
        self._registry.set_gauge("feed.reconnects", float(self._feed_reconnects))

        # Max event-loop lag observed since the previous cycle, then reset.
        self._registry.set_gauge("event_loop.lag_ms", self._lag_max_ms)
        self._lag_max_ms = 0.0

        # 2. Flush & persist
        points = self._registry.flush()
        if points:
            await self._persist_metrics(points)

        market_open = _market_open(now)

        # 3. Evaluate thresholds
        snapshot = {f"{p.component}.{p.metric_name}": p.value for p in points}
        threshold_snapshot = snapshot
        if not market_open:
            threshold_snapshot = {
                key: value
                for key, value in snapshot.items()
                if not key.startswith(("feed.", "bridge.", "options."))
            }
            self._alert_state.pop("feed.connected", None)
            self._alert_state.pop("bridge.connected", None)
            self._alert_state.pop("bridge.heartbeat_rtt_ms", None)
            self._alert_state.pop("bridge.heartbeat_age_seconds", None)
            self._alert_state.pop("options.connected", None)
            # Required, not redundant with the filter above: _evaluate_thresholds
            # skips an absent key without clearing its state, so a sustain clock
            # started before the 17:00-18:00 ET break (or the ES/NQ 16:15 halt)
            # would survive it and fire on the first cycle after reopen.
            self._alert_state.pop("feed.last_tick_age_seconds", None)
            self._alert_state.pop("bridge.feed_age_seconds", None)
        await self._evaluate_thresholds(threshold_snapshot, now)

        # 4. Heartbeat to Telegram (every 5 min, market hours only)
        if market_open:
            if (
                self._last_heartbeat is None
                or (now - self._last_heartbeat).total_seconds() >= _HEARTBEAT_INTERVAL
            ):
                await self._send_heartbeat(now, snapshot)
                self._last_heartbeat = now

    # ── Metric collectors ─────────────────────────────────────────────────

    def _collect_process_metrics(self) -> None:
        mem_mb = self._process.memory_info().rss / 1024**2
        cpu_pct = psutil.cpu_percent(interval=None)
        self._registry.set_gauge("process.memory_mb", mem_mb)
        self._registry.set_gauge("process.cpu_pct", cpu_pct)
        # O(1). RSS says the process got bigger; this says whether more objects
        # are being retained, which is what separates a leak from allocator
        # fragmentation. The two are read together.
        self._registry.set_gauge("process.allocated_blocks", float(sys.getallocatedblocks()))

    def _log_heap_census(self, now: datetime) -> None:
        """Name the largest collections this process holds, on a cadence.

        Read as a series rather than a snapshot: the question is which path
        grows between samples. Wrapped because a diagnostic must not be able
        to end the cycle that carries the heartbeat.
        """
        if (
            self._last_heap_census is not None
            and (now - self._last_heap_census).total_seconds() < _HEAP_CENSUS_INTERVAL
        ):
            return
        roots = {
            name: obj
            for name, obj in (
                ("feed", self._feed),
                ("orchestrator", self._orchestrator),
                ("options_feed", self._options_feed),
                ("recorder", self._recorder),
                ("batch_writer", self._batch_writer),
            )
            if obj is not None
        }
        if not roots:
            return
        self._last_heap_census = now
        try:
            result = census(roots)
        except Exception as exc:  # pragma: no cover - exercised by the mock
            logger.warning("process.heap_census_failed", error=str(exc))
            return
        logger.info(
            "process.heap_census",
            instrument=self._instrument,
            allocated_blocks=sys.getallocatedblocks(),
            # `complete` decides whether `largest` may be read as a ranking at
            # all. Without it, a walk that stopped at its budget and one that
            # saw everything log identically, so a path that did not move
            # cannot be told from a path the walk never reached.
            complete=result.complete,
            visits=result.visits,
            elapsed_ms=round(result.elapsed_ms, 1),
            largest=[
                {"path": entry.path, "type": entry.type_name, "size": entry.size}
                for entry in result.entries
            ],
        )

    async def _collect_feed_metric(self) -> None:
        if self._feed is not None and hasattr(self._feed, "is_connected"):
            connected = 1.0 if self._feed.is_connected() else 0.0
        else:
            connected = 1.0  # no feed object → skip; assume OK
        self._registry.set_gauge("feed.connected", connected)

        # Data freshness (#119). Read from the accessor rather than get_status()
        # so the staleness alarm's only input does not sit behind the bridge
        # block's blanket `except Exception: pass` — a diagnostic may fail
        # silently, a CRITICAL alarm may not.
        #
        # No tick yet this process lifetime leaves the tick age at None, and
        # this used to leave the gauge unset, which makes _evaluate_thresholds
        # skip the rule entirely. That is the 2026-08-12 outage: the subscribe
        # commands were lost to a dead bridge, not one tick ever arrived, and
        # the alarm that exists for exactly this stayed silent for 5h11m
        # because it had nothing to compare. The worse case had no alarm.
        #
        # So fall back to how long we have been waiting for data we asked for.
        # This keeps the case the None was really protecting: before any
        # subscribe there is no wait to report, the key stays absent, and a
        # process that has not asked for anything cannot fire. After a
        # subscribe the wait starts at ~0 and crosses the threshold on the same
        # schedule a mid-session death does.
        age_fn = getattr(self._feed, "last_tick_age_seconds", None)
        if callable(age_fn):
            age = age_fn()
            if age is None:
                waited_fn = getattr(self._feed, "seconds_since_subscribe", None)
                if callable(waited_fn):
                    age = waited_fn()
            if age is not None:
                self._registry.set_gauge("feed.last_tick_age_seconds", float(age))

        # Collect bridge metrics if the feed exposes get_status() with bridge data
        if self._feed is not None and hasattr(self._feed, "get_status"):
            try:
                status = self._feed.get_status()
                if isinstance(status, dict) and "event_queue_depth" in status:
                    # Indicator-path backlog (#118): the recorder and the
                    # indicator feed hold separate NATS connections, and only
                    # this one buffers (50k slots). Exported for observation
                    # under load; no threshold until the normal range is known.
                    self._registry.set_gauge(
                        "feed.event_queue_depth",
                        float(status.get("event_queue_depth", 0)),
                    )
                if isinstance(status, dict) and "queue_overflow_drops" in status:
                    # #68 fix 2: depth says how far behind the consumer is;
                    # this says how much market data was destroyed getting
                    # there. Cumulative per process and exported like
                    # `bridge.reconnects`, so the reading that matters is the
                    # delta between samples. No threshold — D141 measured ES at
                    # the cap on 2.30 % of samples, so any alarm set today would
                    # sit permanently lit; the shape is an operator call.
                    self._registry.set_gauge(
                        "feed.queue_overflow_drops",
                        float(status.get("queue_overflow_drops", 0)),
                    )
                if isinstance(status, dict):
                    # #154 layer 1, export half. All seven counters go out:
                    # mbo_sequence.first, .absent, .repeat, .advance, .gap,
                    # .backwards and .missing. The ordinary outcomes are the
                    # denominator, so exporting the two anomalies alone would
                    # give a number with nothing to divide it by; and .repeat
                    # against .advance is what says whether one sequence still
                    # covers a whole DepthByOrder batch, which is the fact
                    # D296 defers the action half on.
                    #
                    # The prefix is the gate, which is why this block carries
                    # no `"mbo_sequence.gap" in status` clause like its
                    # neighbours above: a feed that decodes no MBO reports no
                    # such key and the loop publishes nothing, and keying the
                    # guard on one member of the set would silently drop the
                    # other six if the feed ever reported a subset.
                    #
                    # Iterated rather than enumerated, so the list stays
                    # maintained in nats_feed alone. The isinstance test is
                    # load-bearing, not defensive: mbo_sequence.by_instrument
                    # is a nested dict, float() raises on it, and this block
                    # sits inside a blanket except that would swallow the
                    # raise together with every bridge gauge below.
                    #
                    # No threshold, for D141's reason at
                    # feed.queue_overflow_drops above. The base rate is
                    # unmeasured, which is why the item exists, so an alert
                    # set today would either sit permanently lit or never fire
                    # and there is no way to tell which from here.
                    for key, value in status.items():
                        if key.startswith("mbo_sequence.") and isinstance(
                            value, (int, float)
                        ):
                            self._registry.set_gauge(key, float(value))
                if isinstance(status, dict) and "bridge.state" in status:
                    # Bridge-aware feed (NatsFeed)
                    # "connected" only covers the NATS link; the bridge keeps publishing
                    # status while Rithmic is unreachable (state CONNECTING), so the
                    # Rithmic-side state must be consulted too.
                    bridge_state = str(status.get("bridge.state", "")).upper()
                    streaming = bridge_state in ("STREAMING", "CONNECTED")
                    bridge_connected = 1.0 if status.get("connected", False) and streaming else 0.0
                    self._registry.set_gauge("bridge.connected", bridge_connected)
                    self._registry.set_gauge(
                        "bridge.heartbeat_rtt_ms",
                        float(status.get("bridge.heartbeat_rtt_ms", 0)),
                    )
                    # Guarded rather than defaulted: the feed reports None when
                    # the bridge's stamp is absent or unreadable, and a 0.0
                    # gauge would read as "replied this instant" and sit
                    # silently below the threshold forever.
                    hb_age = status.get("bridge.heartbeat_age_seconds")
                    if hb_age is not None:
                        self._registry.set_gauge(
                            "bridge.heartbeat_age_seconds", float(hb_age)
                        )
                    # Guarded for the same reason, and one the cold start hits:
                    # the bridge publishes last_trade_ssboe 0 before its first
                    # trade, which the feed reports as None.
                    feed_age = status.get("bridge.feed_age_seconds")
                    if feed_age is not None:
                        self._registry.set_gauge(
                            "bridge.feed_age_seconds", float(feed_age)
                        )
                    self._registry.set_gauge(
                        "bridge.reconnects",
                        float(status.get("bridge.reconnects", 0)),
                    )
                    self._registry.set_gauge(
                        "bridge.trade_count",
                        float(status.get("bridge.trade_count", 0)),
                    )
                    self._registry.set_gauge(
                        "bridge.mbo_count",
                        float(status.get("bridge.mbo_count", 0)),
                    )
                    self._registry.set_gauge(
                        "bridge.gateway_rotations",
                        float(status.get("bridge.gateway_rotations", 0)),
                    )
                    self._registry.set_gauge(
                        "bridge.nats_dropped_ticks",
                        float(status.get("bridge.nats_dropped_ticks", 0)),
                    )
            except Exception:
                pass  # Don't let bridge metric collection crash the cycle

    def _collect_options_metric(self) -> None:
        if self._options_feed is None or not hasattr(
            self._options_feed, "current_options_status"
        ):
            return
        try:
            connected, _message = self._options_feed.current_options_status()
            if connected:
                self._options_seen_connected = True
            self._registry.set_gauge("options.connected", 1.0 if connected else 0.0)
        except Exception:
            pass  # Don't let options metric collection crash the cycle

    def _collect_recorder_metric(self) -> None:
        # Published first, on every path, and outside the try below. The
        # 2026-08-19 tape outage was invisible for 24 hours because of the two
        # lines that used to start this method: with no writer it returned at
        # the gate, so every recorder series stopped EXISTING rather than going
        # to zero. Nothing can chart an absent series and no threshold can read
        # one, so the only signal was silence. Outside the try for the same
        # reason one line further in: the body ends in a bare except, and a
        # writer whose attributes raise is exactly the state worth recording.
        self._registry.set_gauge(
            "recorder.enabled", 0.0 if self._batch_writer is None else 1.0
        )
        if self._batch_writer is None:
            return
        try:
            self._registry.set_gauge(
                "recorder.rows_written", float(self._batch_writer.rows_written)
            )
            self._registry.set_gauge(
                "recorder.rows_dropped", float(self._batch_writer.rows_dropped)
            )
            self._registry.set_gauge(
                "recorder.write_errors", float(self._batch_writer.write_errors)
            )
            self._registry.set_gauge(
                "recorder.ingest_loss_rows",
                float(getattr(self._batch_writer, "ingest_loss_rows", 0)),
            )
            # #156: batches a retry saved. Read it against write_errors, which
            # counts the ones it did not: a rising pair says the database is
            # unhealthy and the retry is holding, and a rising write_errors
            # with a flat count here says the retry is not the right remedy.
            self._registry.set_gauge(
                "recorder.flush_retries",
                float(getattr(self._batch_writer, "flush_retries", 0)),
            )
            self._registry.set_gauge(
                "recorder.queue_depth_max",
                float(getattr(self._batch_writer, "queue_depth_max", 0)),
            )
            # Item I: which table owns a flush cycle. flush_once writes the
            # tables sequentially, so a slow table delays every other table by
            # its own duration and the aggregate below is the sum of the parts.
            # Published together because the number that picks the remedy is the
            # SHARE, and a share needs its denominator in the same table.
            # One gauge NAME per table: the registry keys gauges by name and
            # carries labels beside the value, so a single key relabelled per
            # table would keep only the last one written.
            self._registry.set_gauge(
                "recorder.flush_ms",
                float(getattr(self._batch_writer, "last_flush_ms", 0.0)),
            )
            by_table = getattr(self._batch_writer, "last_flush_ms_by_table", {}) or {}
            for table_key, elapsed_ms in by_table.items():
                self._registry.set_gauge(
                    f"recorder.flush_ms_{table_key}",
                    float(elapsed_ms),
                    labels={"table": table_key},
                )
            decode_errors = (
                float(getattr(self._recorder, "decode_errors", 0))
                if self._recorder is not None
                else 0.0
            )
            self._registry.set_gauge("recorder.decode_errors", decode_errors)
        except Exception:
            pass  # Don't let recorder metric collection crash the cycle

    async def _collect_db_metric(self, now: datetime) -> None:
        healthy = 1.0 if await pg_health_check() else 0.0
        self._registry.set_gauge("db.healthy", healthy)
        if healthy != 1.0:
            self._registry.set_gauge("db.pgdata_growth_gb_per_day", 0.0)
            return

        try:
            async with get_pg_session() as session:
                pgdata_bytes = await self._load_pgdata_bytes(session)
                if pgdata_bytes is not None:
                    self._registry.set_gauge("db.pgdata_bytes", float(pgdata_bytes))
                    self._update_pgdata_growth_gauge(pgdata_bytes, now)
                else:
                    self._registry.set_gauge("db.pgdata_growth_gb_per_day", 0.0)

                # Outside the pgdata_bytes branch: free disk is readable even
                # when the size query fails, and it is the term an operator
                # acts on. Losing both to one failed query is the avoidable
                # half of that outage.
                self._update_pgdata_headroom_gauges()

                for table_name in _HYPERTABLE_SIZE_TABLES:
                    total_bytes = await self._load_hypertable_size_bytes(
                        session,
                        table_name=table_name,
                    )
                    if total_bytes is None:
                        continue
                    # Unique key per table — the registry keys gauges on the key
                    # string alone, so a shared "db.hypertable_size" key would
                    # let each table overwrite the previous (only the last
                    # survives). One key per table keeps all series.
                    self._registry.set_gauge(
                        f"db.hypertable_size.{table_name}",
                        float(total_bytes),
                        labels={"table": table_name},
                    )

        except Exception:
            self._registry.set_gauge("db.pgdata_growth_gb_per_day", 0.0)
            logger.warning("monitoring.db_metric_failed", exc_info=True)

        # Its own session, and outside the block above, on purpose. Every probe
        # there swallows its own exception and none of them rolls back, so one
        # invalidated connection leaves the shared session raising
        # PendingRollbackError for the rest of the cycle. That is not
        # hypothetical: on 2026-08-20 all three products logged thirteen failed
        # probes per cycle for five consecutive cycles. Tape freshness is a
        # CRITICAL alert that must survive a failure no guard anticipated, and
        # tape_is_stalled treats a missing reading as absence of evidence, so a
        # poisoned session publishes an affirmative "not stalled" rather than
        # going absent. A capacity gauge must not be able to do that.
        try:
            async with get_pg_session() as session:
                await self._collect_tape_freshness(session)
        except Exception:
            logger.warning("monitoring.db_tape_freshness_failed", exc_info=True)

    async def _collect_tape_freshness(self, session) -> None:
        """Publish tape and bar age, and the stall flag derived from the pair."""
        tape_age = await self._load_tape_age_seconds(session)
        bars_age = await self._load_bars_age_seconds(session)

        if tape_age is not None:
            self._registry.set_gauge("db.tape_live_age_seconds", tape_age)
        if bars_age is not None:
            self._registry.set_gauge("db.bars_age_seconds", bars_age)

        stalled = tape_is_stalled(
            tape_age_seconds=tape_age, bars_age_seconds=bars_age
        )
        self._registry.set_gauge("db.tape_stalled", 1.0 if stalled else 0.0)

    async def _load_tape_age_seconds(self, session) -> float | None:
        """Seconds since the newest LIVE trade row.

        The source filter is the whole point. The 2026-08-19 hole was later
        covered by 166,077 backfill_vp rows, which are per-interval synthetic
        aggregates rather than real prints, so an unfiltered freshness check
        reads that day as healthy. The first gap sweep of this table found
        nothing for exactly that reason.

        The seven-day floor keeps the scan bounded to recent chunks and doubles
        as the answer when the window holds nothing at all: a tape silent for
        longer than a week reports a week, which is still an alarm.
        """
        try:
            result = await session.execute(
                text(
                    "SELECT EXTRACT(EPOCH FROM (now() - COALESCE("
                    "  MAX(ts), now() - interval '7 days'"
                    "))) FROM public.trades "
                    "WHERE ts > now() - interval '7 days' AND source = 'live'"
                )
            )
        except Exception:
            logger.warning("monitoring.db_tape_age_failed", exc_info=True)
            return None
        value = result.scalar_one_or_none()
        return None if value is None else float(value)

    async def _load_bars_age_seconds(self, session) -> float | None:
        """Seconds since the newest minute bar's tape ended, from any source.

        Any source on purpose: see BARS_FRESH_THRESHOLD_SECONDS. This is the
        market-open proxy, not a second tape check.

        The interval is added because ``timestamp`` labels the minute a bar
        OPENS, so the bar keyed ``T`` reports tape through ``T + 60``. Measuring
        from the label alone would report every fresh bar as a minute older than
        it is, and BARS_FRESH_THRESHOLD_SECONDS gates a critical alarm.
        """
        try:
            result = await session.execute(
                text(
                    "SELECT EXTRACT(EPOCH FROM "
                    "(now() - (MAX(timestamp) + interval '60 seconds'))) "
                    "FROM public.minute_bars "
                    "WHERE timestamp > now() - interval '1 day'"
                )
            )
        except Exception:
            logger.warning("monitoring.db_bars_age_failed", exc_info=True)
            return None
        value = result.scalar_one_or_none()
        return None if value is None else float(value)

    async def _load_pgdata_bytes(self, session) -> int | None:
        try:
            result = await session.execute(
                text("SELECT pg_database_size(current_database())")
            )
        except Exception:
            logger.warning("monitoring.db_pgdata_failed", exc_info=True)
            return None
        value = result.scalar_one_or_none()
        return None if value is None else int(value)

    async def _load_hypertable_size_bytes(
        self,
        session,
        *,
        table_name: str,
    ) -> int | None:
        try:
            result = await session.execute(
                text(
                    f"SELECT COALESCE(SUM(total_bytes), 0) "
                    f"FROM hypertable_detailed_size('{table_name}')"
                )
            )
        except Exception:
            logger.warning(
                "monitoring.db_hypertable_size_failed",
                table=table_name,
                exc_info=True,
            )
            return None
        value = result.scalar_one_or_none()
        return None if value is None else int(value)

    def _update_pgdata_growth_gauge(self, pgdata_bytes: int, now: datetime) -> None:
        self._pgdata_samples.append((now, pgdata_bytes))

        # Trim from the left while the SECOND sample is itself already older
        # than the horizon, which keeps the window spanning ~HORIZON without
        # ever emptying it. This is the trim-not-reset property: once the
        # window has opened it stays open, so the gauge never falls back to
        # publishing a hard 0.0 while the database is still growing.
        while (
            len(self._pgdata_samples) >= 2
            and (now - self._pgdata_samples[1][0]).total_seconds()
            >= _PGDATA_GROWTH_HORIZON_SECONDS
        ):
            self._pgdata_samples.popleft()

        oldest_at, oldest_bytes = self._pgdata_samples[0]
        elapsed_seconds = (now - oldest_at).total_seconds()
        self._pgdata_growth_window_seconds = elapsed_seconds

        # Too little history to extrapolate safely. This is the ONE legitimate
        # zero and it happens once per process, at cold start.
        if elapsed_seconds < _PGDATA_GROWTH_MIN_WINDOW_SECONDS:
            self._registry.set_gauge("db.pgdata_growth_gb_per_day", 0.0)
            return

        # Clamped at 0 rather than reported negative: "growth" is the name of
        # the series, a shrinking database is not an operational concern, and
        # the alert is a floor on headroom rather than a ceiling on rate. Over
        # a 6h window a single compression event no longer drags the whole
        # reading to zero the way it did against a 1h baseline.
        bytes_delta = max(0, pgdata_bytes - oldest_bytes)
        growth_gb_per_day = (bytes_delta / float(1024**3)) * (
            86400.0 / elapsed_seconds
        )
        self._pgdata_growth_gb_per_day = growth_gb_per_day
        self._registry.set_gauge("db.pgdata_growth_gb_per_day", growth_gb_per_day)

    def _update_pgdata_headroom_gauges(self) -> None:
        """Publish free disk and days-to-full for the volume pgdata grows into.

        Free space is the input DE-32 named as missing. Without it a rate is
        uninterpretable: 3.49 GB/day is alarming on a full disk and irrelevant
        on an empty one, and only the pair distinguishes them.
        """
        try:
            usage = shutil.disk_usage(_PGDATA_VOLUME_PATH)
        except OSError:
            logger.warning(
                "monitoring.pgdata_volume_unreadable",
                path=_PGDATA_VOLUME_PATH,
                exc_info=True,
            )
            return

        self._registry.set_gauge("db.pgdata_free_bytes", float(usage.free))

        growth_gb_per_day = self._pgdata_growth_gb_per_day
        window_seconds = self._pgdata_growth_window_seconds
        if (
            growth_gb_per_day <= 0.0
            or window_seconds < _PGDATA_DAYS_TO_FULL_MIN_WINDOW_SECONDS
        ):
            # Not growing, not yet measurable, or measured over a window too
            # narrow to extrapolate from. Report the sentinel rather than a
            # division by zero or a fabricated infinity: a gauge of 0 days
            # would read as "full now", which is the opposite of true.
            #
            # The window arm is what stops a compression event ten minutes
            # after a restart reading as a disk about to fill. Free space is
            # still published throughout, so the term an operator actually acts
            # on is never dark, only the extrapolation built on top of it.
            self._registry.set_gauge(
                "db.pgdata_days_to_full", _PGDATA_DAYS_TO_FULL_SENTINEL
            )
            return

        free_gb = usage.free / float(1024**3)
        self._registry.set_gauge(
            "db.pgdata_days_to_full", free_gb / growth_gb_per_day
        )

    # ── Persistence ───────────────────────────────────────────────────────

    def _metric_row(self, point) -> SystemMetricModel:
        return SystemMetricModel(
            time=point.time,
            component=point.component,
            metric_name=point.metric_name,
            instrument=self._instrument,
            value=Decimal(str(point.value)),
            labels=point.labels or {},
        )

    async def _persist_metrics(self, points) -> None:
        try:
            async with get_pg_session() as session:
                try:
                    session.add_all([self._metric_row(p) for p in points])
                    await session.flush()
                except Exception as exc:
                    # One poisoned point must not take the batch down with it
                    # (S39). On 2026-07-24 db.pgdata_bytes crossed 10 GB and
                    # overflowed numeric(14,4), which failed the whole INSERT —
                    # including the component='heartbeat' row the dead-man
                    # switch reads (watchdog.py) — so the watchdog latched.
                    # Migration 0024 removed that trigger; this removes the
                    # mechanism.
                    logger.warning(
                        "monitoring.persist_batch_failed",
                        points=len(points),
                        error_class=type(exc).__name__,
                        # The class alone is not diagnosable (M0b lesson): only
                        # the driver's message names the offending column/value.
                        # `.orig` (the DBAPI error) rather than str(exc): the
                        # SQLAlchemy wrapper appends [SQL: ...] AND the FULL
                        # executemany [parameters: ...] list, so with ~30-40
                        # points this is a multi-KB line emitted every 30 s for
                        # as long as the poison persists. The incident this
                        # guards against WAS disk growth — amplifying log
                        # volume on that exact failure is self-defeating. The
                        # per-point line below still names the culprit exactly.
                        error=str(getattr(exc, "orig", exc))[:500],
                    )
                    await self._persist_points_individually(session, points)
        except Exception:
            logger.exception("monitoring.persist_failed")

    async def _persist_points_individually(self, session, points) -> None:
        """Re-insert each point under its own SAVEPOINT after a batch failure.

        SAVEPOINTs rather than a session per point: the rows that do succeed
        stay in this transaction and land on the outer commit, and one bad row
        rolls back only itself. Reached ONLY after a batch failure, so the
        common case keeps its single flush and pays no extra round-trip per
        point.
        """
        # The failed flush aborted the transaction — nothing can run until it
        # is rolled back, and that also discards the whole poisoned batch.
        await session.rollback()

        failed = 0
        for point in points:
            try:
                async with session.begin_nested():
                    session.add(self._metric_row(point))
                    await session.flush()
            except Exception as exc:
                failed += 1
                logger.error(
                    "monitoring.persist_point_failed",
                    component=point.component,
                    metric_name=point.metric_name,
                    value=point.value,
                    error_class=type(exc).__name__,
                    error=str(exc),
                )
        logger.warning(
            "monitoring.persist_isolated",
            written=len(points) - failed,
            failed=failed,
        )

    # ── Threshold evaluation ──────────────────────────────────────────────

    async def _evaluate_thresholds(self, snapshot: dict[str, float], now: datetime) -> None:
        for rule in self._thresholds:
            key: str = rule["key"]

            # The options feed cannot alert until it has been up at least once
            # this lifetime — a cold open / Sunday reopen otherwise looks like a
            # sustained outage from the first cycle.
            if key == "options.connected" and not self._options_seen_connected:
                self._alert_state.pop(key, None)
                continue

            value = snapshot.get(key)
            if value is None:
                continue

            op = rule["op"]
            if op == "delta_gt":
                previous = self._last_threshold_values.get(key)
                self._last_threshold_values[key] = value
                delta = 0.0 if previous is None else value - previous
                violated = delta > rule["value"]
            else:
                violated = (
                    (op == "gt" and value > rule["value"])
                    or (op == "lt" and value < rule["value"])
                    or (op == "eq" and value == rule["value"])
                )

            if violated:
                if key not in self._alert_state:
                    self._alert_state[key] = now
                    continue

                elapsed = (now - self._alert_state[key]).total_seconds()
                if elapsed < rule.get("sustain", _SUSTAINED_SECONDS):
                    continue

                # Check cooldown
                last_fired = self._alert_cooldown.get(key)
                if last_fired and (now - last_fired).total_seconds() < _COOLDOWN_SECONDS:
                    continue

                # Fire alert
                severity = rule["severity"]
                message = rule["template"].format(value=value)
                await self._bot.broadcast_monitoring(
                    format_monitoring_alert(severity, message)
                )
                logger.warning(
                    "monitoring.alert_fired",
                    key=key,
                    severity=severity,
                    message=message,
                )

                del self._alert_state[key]
                self._alert_cooldown[key] = now
            else:
                # Condition cleared — reset tracking
                self._alert_state.pop(key, None)

    # ── Incident alerting (called from critical reset/reconnect paths) ────

    def _safe_alert(self, text: str, *, severity: str) -> None:
        """Deliver a Telegram alert without ever raising into the caller.

        Reset/reconnect handlers run on critical paths (2026-06-09 incident):
        a failing alert send must never abort the indicator reset. The send is
        scheduled as a fire-and-forget task; any failure is logged, not raised.

        ``severity`` is passed separately rather than baked into ``text`` as a
        ``"WARNING: "`` prefix. The prefix was not universal — the indicator-reset
        alert never carried one — so recovering it by splitting on ``": "`` would
        have been guesswork on exactly the message that has no severity to find.
        """
        try:
            loop = asyncio.get_running_loop()
            loop.create_task(self._deliver_alert(text, severity=severity))
        except RuntimeError:
            # No running loop (e.g. called from a sync context without one):
            # the alert is best-effort, so drop it rather than crash the caller.
            logger.warning("monitoring.alert_no_loop", text=text)
        except Exception:
            logger.exception("monitoring.alert_schedule_failed")

    async def _deliver_alert(self, text: str, *, severity: str) -> None:
        try:
            await self._bot.broadcast_monitoring(format_monitoring_alert(severity, text))
        except Exception:
            logger.exception("monitoring.alert_send_failed")

    def record_feed_reconnect(self, now: datetime | None = None) -> None:
        """Count a feed reconnect and alert if the rate crosses the threshold.

        Increments the cumulative ``feed.reconnects`` gauge and tracks recent
        reconnects in a 30-minute window. When the window holds at least
        ``_RECONNECT_RATE_COUNT`` reconnects, fires one WARNING per cooldown so
        a flapping feed produces one alert per window, not a storm. Roll/daily
        indicator resets never call this, so they cannot trip the rate alert.
        """
        now = now or datetime.now(timezone.utc)
        self._feed_reconnects += 1
        self._registry.set_gauge("feed.reconnects", float(self._feed_reconnects))

        cutoff = now.timestamp() - _RECONNECT_RATE_WINDOW_SECONDS
        self._reconnect_window = [
            ts for ts in self._reconnect_window if ts.timestamp() >= cutoff
        ]
        self._reconnect_window.append(now)

        if len(self._reconnect_window) < _RECONNECT_RATE_COUNT:
            return
        if (
            self._reconnect_alert_last is not None
            and (now - self._reconnect_alert_last).total_seconds()
            < _RECONNECT_ALERT_COOLDOWN_SECONDS
        ):
            return

        window_min = _RECONNECT_RATE_WINDOW_SECONDS // 60
        self._safe_alert(
            f"Feed reconnecting repeatedly: "
            f"{len(self._reconnect_window)} reconnects in {window_min} min "
            f"(total {self._feed_reconnects})",
            severity="WARNING",
        )
        self._reconnect_alert_last = now
        logger.warning(
            "monitoring.reconnect_rate_alert",
            window_count=len(self._reconnect_window),
            total=self._feed_reconnects,
        )

    def notify_indicator_reset(self, reason: str) -> None:
        """Alert that indicator state was wiped, tagged with the trigger reason.

        ``reason`` is one of ``reconnect`` / ``roll`` / ``daily``. Roll and
        daily are expected boundaries; reconnect is the 2026-06-09 incident
        signature. The reconnect-rate alert is driven by
        :meth:`record_feed_reconnect`, not this method, so roll/daily resets
        cannot trip it.
        """
        # INFO, not WARNING: roll/daily resets are expected boundaries. Only the
        # ``reconnect`` reason is the incident signature, and that is alerted by
        # ``record_feed_reconnect``, so tagging this WARNING would cry wolf twice
        # a day on the two benign reasons.
        self._safe_alert(f"Indicator state reset ({reason})", severity="INFO")
        logger.info("monitoring.indicator_reset", reason=reason)

    def report_pipeline_duration_ms(
        self,
        duration_ms: float,
        breakdown: str | None = None,
        now: datetime | None = None,
    ) -> None:
        """Record the options pipeline run duration and warn if it is slow.

        Exports ``options.pipeline_duration_ms`` and, when the run exceeds the
        env-tunable threshold (default 5s), fires a WARNING with the per-stage
        breakdown attached. Cooldown-limited so a persistently slow pipeline
        does not storm the channel.
        """
        now = now or datetime.now(timezone.utc)
        self._registry.set_gauge("options.pipeline_duration_ms", float(duration_ms))

        if duration_ms <= _PIPELINE_DURATION_WARN_MS:
            return

        last_fired = self._alert_cooldown.get("options.pipeline_duration_ms")
        if (
            last_fired is not None
            and (now - last_fired).total_seconds() < _PIPELINE_DURATION_COOLDOWN_SECONDS
        ):
            return

        text = f"Options pipeline slow: {duration_ms:.0f}ms"
        if breakdown:
            text = f"{text} ({breakdown})"
        self._safe_alert(text, severity="WARNING")
        self._alert_cooldown["options.pipeline_duration_ms"] = now
        logger.warning(
            "monitoring.pipeline_duration_alert",
            duration_ms=duration_ms,
            breakdown=breakdown,
        )

    # ── Heartbeat ─────────────────────────────────────────────────────────

    async def _send_heartbeat(self, now: datetime, snapshot: dict[str, float]) -> None:
        feed_status = "connected" if snapshot.get("feed.connected", 1.0) == 1.0 else "disconnected"
        mem = snapshot.get("process.memory_mb", 0)
        db_status = "healthy" if snapshot.get("db.healthy", 1.0) == 1.0 else "unreachable"

        # Include bridge status if available (NatsFeed). Both stay None when the
        # feed publishes no bridge metrics, which is what keeps the Bridge rows
        # out of the rendered table entirely rather than showing them as zero.
        bridge_state: str | None = None
        bridge_rtt: float | None = None
        if "bridge.connected" in snapshot:
            bridge_state = "unknown"
            bridge_rtt = snapshot.get("bridge.heartbeat_rtt_ms", 0)
            # Try to get the textual state from the feed's get_status()
            if self._feed and hasattr(self._feed, "get_status"):
                try:
                    fs = self._feed.get_status()
                    if isinstance(fs, dict):
                        bridge_state = fs.get("bridge.state", "unknown")
                except Exception:
                    pass

        await self._bot.broadcast_monitoring(
            format_monitoring_heartbeat(
                now,
                feed_status=feed_status,
                memory_mb=mem,
                db_status=db_status,
                bridge_state=bridge_state,
                bridge_heartbeat_rtt_ms=bridge_rtt,
            )
        )

    # ── Helpers ───────────────────────────────────────────────────────────

    def _resolve_feed_mode(self) -> str:
        if self._feed is None:
            return "unknown"
        cls_name = type(self._feed).__name__.lower()
        if "synthetic" in cls_name:
            return "synthetic"
        if "replay" in cls_name:
            return "replay"
        if "nats" in cls_name:
            return "nats"
        return "rithmic"

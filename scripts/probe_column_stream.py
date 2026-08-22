"""BENCH 3: the 50 ms column stream measured against success criterion S3.

``docs/heatmap-poc-plan.md`` step 2.9. S3's table is a set of BOUNDS, not a set
of statistics, so this exits non-zero when a bounded row fails. Rev 2 listed six
numbers with no bound on any of them and was therefore satisfied by producing
the report whatever the values; a sampler achieving 2 Hz with 90 percent index
loss yielded every listed number.

What this probe runs is the PRODUCTION objects, not a model of them:

* the real ``OrderBook``, fed by ``replace_mbp_levels`` from the same NATS MBP
  subject the product consumes;
* the real ``ColumnSampler``, at the deployed ``row_count`` and the 50 ms
  cadence, driven through ``ColumnSampler.run(live=...)`` and NOT through a loop
  of this probe's own. That is council gate G10, and it is the difference
  between measuring the clock that ships and measuring the clock written for the
  benchmark. The period distribution below is the production loop's.
* the real ``BboDivergenceMonitor`` on the ``extra_flags`` seam, because
  ``main.py`` attaches one and it is polled once per slot. Leaving it out would
  measure a sampler nothing deploys.

``emit`` is None on purpose. D345 puts the store and the wire behind separate
settings and the POC deploys with the store off, so the tier ladder does not
run here either; that is the configuration being benchmarked. It also means
``_accumulate`` is absent from the breakdown rather than measured at zero.

WHAT THE BREAKDOWN IS FOR, because the row it replaces was wrong. The plan's
original row was "the wall time ``sample()`` spends in ``get_resting_levels()``
and ``_to_ticks()``". Council major M2 measured those two at under 20 percent
while ``_recompute_scale_ref`` was stalling the loop, so the criterion run as
written would have reported a healthy number and passed while the loop was
196 ms late. The row is now whole-``sample()`` wall time, a per-method
breakdown, and the event-loop lateness of a co-resident ticker.

Read-only and PASSIVE ONLY. It subscribes to ``rithmic.mbp.*`` and
``rithmic.bbo.*`` and publishes nothing at all, so it cannot disturb a live
subscription. There is no fresh-subscribe branch: if the symbol is not already
on the tape the probe says so and exits, the same rule
``probe_scale_ref.py`` follows. With no subscribe there is no ``SNAPSHOT_IMAGE``
to seed from, so the book is rebuilt from increments and is synced on first
agreement with the independent BBO stream before any column is counted. Depth
for levels that never update is a lower bound, which biases the occupancy and
out-of-band rows DOWNWARD and is stated in the report rather than hidden.

Run it inside the compose network; the host cannot reach NATS (the caddy
overlay clears the published port on purpose, D323)::

    docker run --rm --network booksmart_default -v "<repo>/scripts:/probe:ro" \
      -e NATS_URL=nats://nats:4222 \
      booksmart-booksmart python /probe/probe_column_stream.py NQZ6 CME 600
"""

from __future__ import annotations

import asyncio
import os
import statistics
import sys
import time
from datetime import datetime, timezone

import msgpack
import nats

from booksmart.core.types import BBO
from booksmart.feeds.rithmic.order_book import OrderBook
from booksmart.heatmap import sampler as sampler_module
from booksmart.heatmap.column import FLAG_NO_MID, decode_header
from booksmart.heatmap.divergence import BboDivergenceMonitor
from booksmart.heatmap.sampler import ColumnSampler

SYMBOL = sys.argv[1] if len(sys.argv) > 1 else "NQZ6"
EXCHANGE = sys.argv[2] if len(sys.argv) > 2 else "CME"
WATCH = int(sys.argv[3]) if len(sys.argv) > 3 else 600

NATS_URL = os.environ.get("NATS_URL", "nats://localhost:4222")

# tick_size is an instrument fact off the ProductSpec (products/{gc,es,nq}.py).
TICK_SIZE = {"GC": 0.10, "ES": 0.25, "NQ": 0.25}.get(SYMBOL[:2], 0.25)

# The deployed cadence for the live tail. Quoted rather than read from Settings
# because Settings would resolve this container's env and not the product's, and
# a run that silently measured 1000 ms would pass every bound in S3 while
# measuring nothing S3 is about.
INTERVAL_MS = 50

# S3's bounds. Named constants so the verdict block cannot drift from the table
# in the plan, and so a failing run names the number it was held to.
BOUND_COLUMN_RATE = 19.5           # columns/s, SUSTAINED, not averaged
BOUND_PERIOD_P99_MS = 60.0
BOUND_PERIOD_MAX_MS = 150.0
BOUND_MISSING_SLOTS_PCT = 0.5

# Council minor N5's prior, measured on the harness at 20 Hz under a 10 ms
# co-resident ticker. Printed next to the measured value because the two
# disagree by 7x and the point of this run is which one production looks like.
N5_HARNESS_MISSED_PCT = 3.7

# The window the sustained rate is computed over. "Sustained over the run" is
# not the same claim as the mean: 25/s for five minutes and 14/s for five
# minutes averages 19.5 and is not sustained.
RATE_WINDOW_S = 10

_TICK_BBO = 2
_TICK_MBP = 4
_K_TYPE = 0
_K_BID_PRICE = 9
_K_BID_SIZE = 10
_K_ASK_PRICE = 11
_K_ASK_SIZE = 12
_K_MBP_BID_PRICES = 19
_K_MBP_BID_SIZES = 20
_K_MBP_ASK_PRICES = 21
_K_MBP_ASK_SIZES = 22
_K_MBP_UPDATE_TYPE = 23


def _unpack(data):
    """MessagePack frame to a key-indexed dict, or None if it is not one."""
    try:
        msg = msgpack.unpackb(data, raw=False, strict_map_key=False)
    except Exception:
        return None
    if isinstance(msg, (list, tuple)):
        msg = dict(enumerate(msg))
    return msg


def _levels(msg, kp, ks):
    prices = msg.get(kp) or []
    sizes = msg.get(ks) or []
    # strict=True matches nats_feed.py on purpose: unequal parallel arrays mean
    # a malformed frame, and truncating to the shorter one would feed a partial
    # book into the measurement.
    return [(float(p), int(s)) for p, s in zip(prices, sizes, strict=True) if p and p > 0]


def _pct(values, q):
    """The same nearest-rank percentile the sampler's own scale_ref uses."""
    if not values:
        return 0.0
    ordered = sorted(values)
    return float(ordered[min(len(ordered) - 1, int(q * len(ordered)))])


class _Timer:
    """Cumulative wall time and call count for one wrapped callable.

    Instance-level wrapping, so nothing in ``src/`` is touched and no other
    process sees it. The overhead is two ``perf_counter`` calls per wrapped call
    and is reported below rather than assumed negligible.
    """

    __slots__ = ("calls", "inner", "name", "total")

    def __init__(self, name, inner):
        self.name = name
        self.inner = inner
        self.total = 0.0
        self.calls = 0

    def __call__(self, *args, **kwargs):
        start = time.perf_counter()
        try:
            return self.inner(*args, **kwargs)
        finally:
            self.total += time.perf_counter() - start
            self.calls += 1


async def main() -> int:
    nc = await nats.connect(NATS_URL)
    book = OrderBook()

    mbp_seen = 0
    synced = False

    async def on_mbp(m):
        nonlocal mbp_seen
        msg = _unpack(m.data)
        if msg is None or msg.get(_K_TYPE) != _TICK_MBP:
            return
        mbp_seen += 1
        book.replace_mbp_levels(
            _levels(msg, _K_MBP_BID_PRICES, _K_MBP_BID_SIZES),
            _levels(msg, _K_MBP_ASK_PRICES, _K_MBP_ASK_SIZES),
            int(msg.get(_K_MBP_UPDATE_TYPE) or 0),
        )

    async def on_bbo(m):
        nonlocal synced
        msg = _unpack(m.data)
        if msg is None or msg.get(_K_TYPE) != _TICK_BBO:
            return
        bid, ask = msg.get(_K_BID_PRICE), msg.get(_K_ASK_PRICE)
        if not bid or not ask:
            return
        # Fed on every message, not only until sync: _resolve_mid's first link
        # is the BBO and the production book has one, so withholding it after
        # sync would measure a different mid chain than the one that ships.
        book.update_bbo(
            BBO(
                bid=float(bid),
                bid_size=int(msg.get(_K_BID_SIZE) or 0),
                ask=float(ask),
                ask_size=int(msg.get(_K_ASK_SIZE) or 0),
                timestamp=datetime.now(timezone.utc),
            )
        )
        if synced:
            return
        rb, ra = book.best_bid_ask()
        if rb is None or ra is None:
            return
        # No snapshot on the passive path, so the book is synced by AGREEMENT
        # with the independent BBO stream rather than by seed.
        if abs(rb - float(bid)) < 1e-9 and abs(ra - float(ask)) < 1e-9:
            synced = True

    await nc.subscribe(f"rithmic.mbp.{SYMBOL}.{EXCHANGE}", cb=on_mbp)
    await nc.subscribe(f"rithmic.bbo.{SYMBOL}.{EXCHANGE}", cb=on_bbo)
    await asyncio.sleep(2)

    if mbp_seen == 0:
        print(f"{SYMBOL}.{EXCHANGE} is NOT live on rithmic.mbp: no message in 2s.")
        print("This probe is passive only and will not subscribe. Nothing measured.")
        await nc.close()
        return 1

    print(f"PASSIVE mode: {SYMBOL}.{EXCHANGE} is already live. No command published.")
    print(f"tick_size {TICK_SIZE}, cadence {INTERVAL_MS} ms, waiting for BBO sync ...", flush=True)
    wait_started = time.monotonic()
    while not synced and time.monotonic() - wait_started < 30:
        await asyncio.sleep(0.1)
    if not synced:
        print("The reconstructed top never matched BBO in 30s. Nothing measured.")
        await nc.close()
        return 1

    monitor = BboDivergenceMonitor(book)
    column_sampler = ColumnSampler(
        book,
        TICK_SIZE,
        interval_ms=INTERVAL_MS,
        extra_flags=monitor.check,
    )

    # M2's per-method breakdown. _accumulate is deliberately absent: emit is
    # None, so the tier ladder does not run in the configuration under test.
    timers = {
        "get_resting_levels": _Timer("get_resting_levels", book.get_resting_levels),
        "_resolve_mid": _Timer("_resolve_mid", column_sampler._resolve_mid),
        "_to_ticks": _Timer("_to_ticks", column_sampler._to_ticks),
        "_recompute_scale_ref": _Timer(
            "_recompute_scale_ref", column_sampler._recompute_scale_ref
        ),
        "extra_flags (divergence)": _Timer("extra_flags (divergence)", monitor.check),
        "encode_column": _Timer("encode_column", sampler_module.encode_column),
    }
    book.get_resting_levels = timers["get_resting_levels"]
    column_sampler._resolve_mid = timers["_resolve_mid"]
    column_sampler._to_ticks = timers["_to_ticks"]
    column_sampler._recompute_scale_ref = timers["_recompute_scale_ref"]
    column_sampler._extra_flags = timers["extra_flags (divergence)"]
    # Module-level in sampler.py, so it is patched on the module rather than on
    # the instance. This process only.
    sampler_module.encode_column = timers["encode_column"]

    # M4's three out-of-band statistics. The frame header carries `dropped`, the
    # COUNT, and neither the total size nor the distance, so those two are
    # computed here off the same tick-keyed dict the encoder was handed. Reading
    # the book a second time would race and would answer about a later book.
    last_keyed: dict = {}
    inner_to_ticks = timers["_to_ticks"].inner

    def _to_ticks_capturing(levels):
        nonlocal last_keyed
        last_keyed = inner_to_ticks(levels)
        return last_keyed

    timers["_to_ticks"].inner = _to_ticks_capturing

    sample_timer = _Timer("sample", column_sampler.sample)
    column_sampler.sample = sample_timer

    frames = 0
    frame_bytes = 0
    stamps: list[int] = []
    intervals_ms: list[float] = []
    level_counts: list[int] = []
    scale_refs: list[int] = []
    no_mid_frames = 0
    oob_columns = 0
    oob_levels_total = 0
    oob_size_total = 0
    oob_max_distance = 0
    arrival: list[float] = []
    last_call: float | None = None

    def live(frame: bytes) -> None:
        nonlocal frames, frame_bytes, last_call, no_mid_frames
        nonlocal oob_columns, oob_levels_total, oob_size_total, oob_max_distance
        now = time.perf_counter()
        if last_call is not None:
            intervals_ms.append((now - last_call) * 1000.0)
        last_call = now
        arrival.append(now)

        frames += 1
        frame_bytes += len(frame)
        header = decode_header(frame)
        stamps.append(header.epoch_ms)
        scale_refs.append(header.scale_ref)
        if header.flags & FLAG_NO_MID:
            # A-D10's header-only frame: no mid was available, so there is no
            # band and out-of-band is undefined rather than zero. Detected on
            # the FLAG and not on mid_tick == 0, which is a real tick index that
            # a low-priced instrument could reach.
            no_mid_frames += 1
            return
        level_counts.append(header.level_count)

        if header.dropped:
            oob_columns += 1
            oob_levels_total += header.dropped
            # base_tick and row_count come off the header, so this uses the band
            # the ENCODER used rather than the sampler's row_count. The two are
            # separate values today: encode_column reads the module constant.
            low = header.base_tick
            high = header.base_tick + header.row_count
            for (_side, tick), size in last_keyed.items():
                if low <= tick < high:
                    continue
                oob_size_total += size
                distance = tick - header.mid_tick
                oob_max_distance = max(oob_max_distance, abs(distance))

    # M2's third element, and N5's floor. A 10 ms ticker co-resident on the same
    # loop: what it reports is how late the loop is running, which is the thing
    # that makes slots go missing. It is deliberately a SEPARATE task, because
    # measuring lateness from inside the sampler's own callback measures only
    # the part of the delay the sampler caused.
    ticker_lateness_ms: list[float] = []

    async def ticker() -> None:
        period = 0.010
        target = time.perf_counter() + period
        while True:
            delay = target - time.perf_counter()
            if delay > 0:
                await asyncio.sleep(delay)
            ticker_lateness_ms.append((time.perf_counter() - target) * 1000.0)
            target += period

    print(f"synced in {time.monotonic() - wait_started:.1f}s; "
          f"running the production sampler for {WATCH}s ...", flush=True)

    started = time.perf_counter()
    sampler_task = asyncio.create_task(column_sampler.run(live=live, live_wanted=lambda: True))
    ticker_task = asyncio.create_task(ticker())

    # Progress at the tier-4 period, so a ten-minute run says something four
    # times rather than going quiet for ten minutes on a shared terminal.
    reported = 0
    while time.perf_counter() - started < WATCH:
        await asyncio.sleep(1.0)
        elapsed = time.perf_counter() - started
        if elapsed - reported >= 120:
            reported = elapsed
            print(f"   [t={elapsed:6.1f}s] {frames} columns, "
                  f"{frames / max(1e-9, elapsed):.2f}/s, "
                  f"{column_sampler.failed_slots} failed slots", flush=True)

    elapsed = time.perf_counter() - started
    for task in (sampler_task, ticker_task):
        task.cancel()
    for task in (sampler_task, ticker_task):
        try:
            await task
        except asyncio.CancelledError:
            pass
    await nc.close()

    if frames < 2:
        print(f"\nOnly {frames} column(s) in {elapsed:.0f}s. Nothing to measure.")
        return 1

    # ---- the numbers -------------------------------------------------------

    mean_rate = frames / elapsed
    # Sustained: the WORST full window, because a bound that says "sustained"
    # is not a bound on the mean.
    window_counts: dict[int, int] = {}
    for stamp in arrival:
        index = int((stamp - started) // RATE_WINDOW_S)
        window_counts[index] = window_counts.get(index, 0) + 1
    full_windows = int(elapsed // RATE_WINDOW_S)
    window_rates = [
        window_counts.get(i, 0) / RATE_WINDOW_S for i in range(full_windows)
    ]
    sustained_rate = min(window_rates) if window_rates else mean_rate

    period_p50 = _pct(intervals_ms, 0.50)
    period_p90 = _pct(intervals_ms, 0.90)
    period_p99 = _pct(intervals_ms, 0.99)
    period_max = max(intervals_ms) if intervals_ms else 0.0

    unique_stamps = sorted(set(stamps))
    span = unique_stamps[-1] - unique_stamps[0]
    expected_slots = span // INTERVAL_MS + 1
    missing_slots = expected_slots - len(unique_stamps)
    missing_pct = 100.0 * missing_slots / max(1, expected_slots)

    print(f"\n===== BENCH 3, {SYMBOL}.{EXCHANGE}, S3 =====")
    print("   mode                    : PASSIVE, real OrderBook rebuilt from")
    print("                             increments, no snapshot; depth for")
    print("                             levels that never update is a LOWER BOUND")
    print("   driver                  : ColumnSampler.run(), the production loop (G10)")
    print(f"   run length              : {elapsed:.1f}s at {INTERVAL_MS} ms")
    print(f"   MBP messages consumed   : {mbp_seen}")
    print(f"   columns delivered       : {frames}")
    print(f"   failed slots (N4)       : {column_sampler.failed_slots}")
    print(f"   header-only frames      : {no_mid_frames} (A-D10, no mid available)")
    print(f"   scale_ref recomputes    : {column_sampler.scale_ref_recomputes}")
    print(f"   divergence firings      : {getattr(monitor, 'firings', 'n/a')} "
          f"(dwell {monitor.dwell_ms} ms)")

    print("\n   -- S3 bounded rows --")
    print(f"   column rate mean        : {mean_rate:.2f}/s")
    print(f"   column rate SUSTAINED   : {sustained_rate:.2f}/s "
          f"(worst of {len(window_rates)} x {RATE_WINDOW_S}s windows)")
    print(f"   emission interval p50   : {period_p50:.2f} ms")
    print(f"   emission interval p90   : {period_p90:.2f} ms")
    print(f"   emission interval p99   : {period_p99:.2f} ms")
    print(f"   emission interval max   : {period_max:.2f} ms")
    print(f"   missing 50 ms slots     : {missing_slots} of {expected_slots} expected "
          f"({missing_pct:.3f} %)")
    print(f"                             N5's harness floor was {N5_HARNESS_MISSED_PCT} %")

    print("\n   -- S3 reported rows --")
    print(f"   bytes per column mean   : {frame_bytes / frames:.1f} "
          f"(BKH2 is 40 + 4 * level_count)")
    if level_counts:
        print(f"   in-band occupancy p50   : {_pct(level_counts, 0.50):.0f} levels")
        print(f"   in-band occupancy p90   : {_pct(level_counts, 0.90):.0f} levels")
        print(f"   in-band occupancy p99   : {_pct(level_counts, 0.99):.0f} levels")
        print(f"   in-band occupancy max   : {max(level_counts)} levels")
    if scale_refs:
        print(f"   scale_ref (p99 size) p50: {_pct(scale_refs, 0.50):.0f}")
        print(f"   scale_ref (p99 size) max: {max(scale_refs)}")
    print(f"   OUT-OF-BAND columns     : {oob_columns} of {frames} "
          f"({100.0 * oob_columns / frames:.2f} %)")
    print(f"   OUT-OF-BAND levels      : {oob_levels_total} total, "
          f"{oob_levels_total / max(1, frames):.2f} per column")
    print(f"   OUT-OF-BAND total size  : {oob_size_total}")
    print(f"   OUT-OF-BAND max distance: {oob_max_distance} ticks from mid "
          f"(the band is +/- {1024 // 2})")
    print("   (M4: the count alone cannot falsify D7's width. The distance can.)")
    print("   server heat evictions   : NOT MEASURABLE HERE. The counter is")
    print("                             WebSocketServer._client_heat_evictions and")
    print("                             this probe runs no server and no client.")
    print("                             Read it from the product log line")
    print("                             websocket.heat_evictions over the run window.")

    print("\n   -- M2's replacement row: where sample() spends its time --")
    sample_ms = sample_timer.total * 1000.0
    print(f"   whole sample() total    : {sample_ms:.1f} ms over {sample_timer.calls} calls")
    print(f"   whole sample() mean     : {sample_ms / max(1, sample_timer.calls):.3f} ms")
    accounted = 0.0
    for name, timer in timers.items():
        share = 100.0 * timer.total / max(1e-9, sample_timer.total)
        accounted += timer.total
        print(f"      {name:<24}: {timer.total * 1000.0:9.1f} ms  {share:5.1f} %  "
              f"({timer.calls} calls)")
    print(f"      {'residual (unwrapped)':<24}: "
          f"{(sample_timer.total - accounted) * 1000.0:9.1f} ms  "
          f"{100.0 * (sample_timer.total - accounted) / max(1e-9, sample_timer.total):5.1f} %")
    wrapped_calls = sample_timer.calls + sum(t.calls for t in timers.values())
    print(f"   instrumentation         : {wrapped_calls} wrapped calls, two perf_counter")
    print("                             reads each. Stated so the breakdown can be")
    print("                             discounted rather than trusted blind.")

    if ticker_lateness_ms:
        print("\n   -- co-resident 10 ms ticker: how late the LOOP is running --")
        print(f"   ticks                   : {len(ticker_lateness_ms)}")
        print(f"   lateness p50            : {_pct(ticker_lateness_ms, 0.50):.2f} ms")
        print(f"   lateness p99            : {_pct(ticker_lateness_ms, 0.99):.2f} ms")
        print(f"   lateness max            : {max(ticker_lateness_ms):.2f} ms")
        print(f"   lateness mean           : {statistics.fmean(ticker_lateness_ms):.2f} ms")

    # ---- the verdict -------------------------------------------------------

    checks = [
        ("column rate sustained", sustained_rate >= BOUND_COLUMN_RATE,
         f"{sustained_rate:.2f}/s", f">= {BOUND_COLUMN_RATE}/s"),
        ("emission interval p99", period_p99 <= BOUND_PERIOD_P99_MS,
         f"{period_p99:.2f} ms", f"<= {BOUND_PERIOD_P99_MS} ms"),
        ("emission interval max", period_max <= BOUND_PERIOD_MAX_MS,
         f"{period_max:.2f} ms", f"<= {BOUND_PERIOD_MAX_MS} ms"),
        ("missing 50 ms slots", missing_pct <= BOUND_MISSING_SLOTS_PCT,
         f"{missing_pct:.3f} %", f"<= {BOUND_MISSING_SLOTS_PCT} %"),
    ]
    print("\n   -- VERDICT against S3 --")
    for name, ok, measured, bound in checks:
        print(f"   {'PASS' if ok else 'FAIL'}  {name:<24} {measured:>12}  {bound}")

    failed = [name for name, ok, _, _ in checks if not ok]
    if failed:
        print(f"\n   S3 FAILS on {len(failed)} of {len(checks)} bounded rows: "
              f"{', '.join(failed)}")
        print("   S3 is a gate. A failing row is a design decision to take, not a")
        print("   number to record: either the cadence, the band or the bound moves.")
        return 1
    print(f"\n   S3 PASSES on all {len(checks)} bounded rows.")
    return 0


sys.exit(asyncio.run(main()))

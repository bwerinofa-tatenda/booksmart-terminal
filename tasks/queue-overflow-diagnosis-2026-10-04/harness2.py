"""Queue-overflow harness. Throwaway, scratchpad only, ASCII only.

Runs inside a product container on that container's Python and installed code.
No DB, no NATS, no bridge: every message is synthetic and stays in-process.
Usage: python -B - [quick] < harness.py
"""
import asyncio
import cProfile
import gc
import io
import json
import logging
import pstats
import random
import sys
import threading
import time
import traceback
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import msgpack

logging.disable(logging.CRITICAL)

from booksmart.config import load_heatmap_config, load_volume_profile_config  # noqa: E402
from booksmart.core.event_bus import EventBus  # noqa: E402
from booksmart.core.types import BBOEvent, OrderBookSnapshot, TradeEvent  # noqa: E402
from booksmart.feeds.nats_feed import NatsFeed, NatsFeedConfig  # noqa: E402
from booksmart.feeds.rithmic.order_book import OrderBook  # noqa: E402
from booksmart.heatmap.divergence import BboDivergenceMonitor  # noqa: E402
from booksmart.heatmap.sampler import ColumnSampler  # noqa: E402
from booksmart.indicators.liquidity.cob import cob_config_from_template  # noqa: E402
from booksmart.indicators.liquidity.heatmap import LiquidityHeatmap  # noqa: E402
from booksmart.indicators.liquidity.level_reaction import LevelReactionMonitor  # noqa: E402
from booksmart.indicators.volume_profile.tracker import VolumeProfileTracker  # noqa: E402
from booksmart.products import get_product, load_profile_from_env  # noqa: E402
from booksmart.products.profiles import resolve_path  # noqa: E402
from booksmart.products.templates import apply_template, load_template  # noqa: E402
from booksmart.websocket.depth_streamer import DepthStreamer  # noqa: E402
from booksmart.websocket.serializers import serialize  # noqa: E402

QUICK = len(sys.argv) > 1 and sys.argv[1] == "quick"
T = time.perf_counter_ns
SYM, EX = "NQZ6", "CME"
MID0 = 24000.0


def p(*a):
    print(*a, flush=True)


def calib():
    t = T()
    x = 0
    for i in range(2_000_000):
        x += i
    return (T() - t) / 1e6


def pct(vals, q):
    s = sorted(vals)
    return s[min(len(s) - 1, int(q * len(s)))]


def summ(ds):
    return "mean %.3f p50 %.3f p95 %.3f max %.3f ms (n=%d)" % (
        sum(ds) / len(ds), pct(ds, 0.5), pct(ds, 0.95), max(ds), len(ds))


profile = load_profile_from_env()
inst = profile.instance
spec = get_product(inst.product)
tmpl = load_template(resolve_path(inst.template))
apply_template(tmpl, logger=logging.getLogger("harness"))
TICK = spec.tick_size
hm_cfg = load_heatmap_config(tmpl, tick_size=TICK)
vp_cfg = load_volume_profile_config(tmpl)


def make_stream(n, levels, seed_=11, mix=(0.63, 0.35, 0.02)):
    rnd = random.Random(seed_)
    half = levels // 2
    out, kinds = [], []
    now_s = int(time.time())
    for i in range(n):
        r = rnd.random()
        us = (i * 700) % 1_000_000
        ss = now_s + (i * 700) // 1_000_000
        t = [None] * 27
        t[1], t[2], t[3], t[4] = SYM, EX, ss, us
        if r < mix[0]:
            t[0] = 4
            near = rnd.random() < 0.9
            off = rnd.randint(1, 60) if near else rnd.randint(61, max(62, half))
            size = 0 if rnd.random() < 0.1 else rnd.randint(1, 40)
            if rnd.random() < 0.5:
                t[19], t[20], t[21], t[22] = [MID0 - TICK * off], [size], [], []
            else:
                t[19], t[20], t[21], t[22] = [], [], [MID0 + TICK * off], [size]
            t[23] = 0
            kinds.append("mbp")
        elif r < mix[0] + mix[1]:
            t[0] = 2
            t[9], t[10], t[11], t[12] = MID0 - TICK, rnd.randint(1, 20), MID0 + TICK, rnd.randint(1, 20)
            kinds.append("bbo")
        else:
            t[0] = 1
            buy = rnd.random() < 0.5
            t[5] = MID0 + TICK if buy else MID0 - TICK
            t[6] = rnd.randint(1, 5)
            t[7] = 1 if buy else 2
            kinds.append("trade")
        out.append(SimpleNamespace(data=msgpack.packb(t)))
    return out, kinds


def gen_deltas(rnd, half, n):
    out = []
    for _ in range(n):
        near = rnd.random() < 0.9
        off = rnd.randint(1, 60) if near else rnd.randint(61, max(62, half))
        size = 0 if rnd.random() < 0.1 else rnd.randint(1, 40)
        if rnd.random() < 0.5:
            out.append(([(MID0 - TICK * off, size)], []))
        else:
            out.append(([], [(MID0 + TICK * off, size)]))
    return out


def build(levels, ws_stub=True):
    e = SimpleNamespace()
    e.bus = EventBus()
    e.book = OrderBook()
    e.feed = NatsFeed(NatsFeedConfig(), event_bus=e.bus, order_book=e.book)
    e.feed._connected = True
    e.vp = VolumeProfileTracker.from_heatmap_config(hm_cfg, vp_config=vp_cfg, event_bus=e.bus)
    e.heatmap = LiquidityHeatmap(
        e.bus, hm_cfg, instrument=SYM, volume_profile=e.vp,
        cob_config=cob_config_from_template(tmpl.cob),
    )
    e.lrm = LevelReactionMonitor(e.bus, hm_cfg, instrument=SYM, value_reject_enabled=True)
    e.depth = DepthStreamer(e.book)
    if ws_stub:
        async def ws_on_event(event):
            json.dumps(serialize(event))

        e.bus.subscribe(TradeEvent, ws_on_event)
        e.bus.subscribe(BBOEvent, ws_on_event)
    half = levels // 2
    rnd = random.Random(7)
    bids = [(MID0 - TICK * i, rnd.randint(1, 40)) for i in range(1, half + 1)]
    asks = [(MID0 + TICK * i, rnd.randint(1, 40)) for i in range(1, half + 1)]
    e.book.replace_mbp_levels(bids, asks, update_type=3)
    e.book.update_bbo(BBOEvent(
        instrument=SYM, timestamp=datetime.now(timezone.utc),
        bid=MID0 - TICK, bid_size=5, ask=MID0 + TICK, ask_size=5,
    ))
    e.half = half
    e.rnd = random.Random(23)
    return e


def apply_some(e, n):
    for b, a in gen_deltas(e.rnd, e.half, n):
        e.book.replace_mbp_levels(b, a, update_type=0)


def make_sampler(e, interval_ms):
    mon = BboDivergenceMonitor(e.book, drop_counts=e.feed.get_drop_counts)
    return ColumnSampler(
        e.book, TICK, row_count=spec.heatmap_band_rows,
        price_per_row=spec.heatmap_price_per_row, interval_ms=interval_ms,
        extra_flags=mon.check, on_missed_observation=mon.observation_missed,
    )


def noop_emit(frame, ts_ms, tier):
    return None


# ---- the consumer path, copied from main.py process_feed -------------------

async def stream_with_idle_ticks(feed):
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


async def batch_source(feed, max_batch=256):
    """Candidate fix: drain up to max_batch events per loop turn, then yield once."""
    q = feed._event_queue
    while True:
        ev = await q.get()
        yield ev
        n = 1
        while n < max_batch:
            try:
                ev = q.get_nowait()
            except asyncio.QueueEmpty:
                break
            yield ev
            n += 1
        await asyncio.sleep(0)


def source_for(feed, mode):
    return batch_source(feed) if mode == "batch" else stream_with_idle_ticks(feed)


def new_stats():
    return SimpleNamespace(
        n=0, n_mbp=0, n_bbo=0, n_trade=0, ns_apply=0, ns_hm_skip=0, hm_frames=0, hm_frame_ns=0,
        hm_frame_max=0, lrm_evals=0, lrm_eval_ns=0, ns_lrm_skip=0, ns_bbo=0, ns_trade=0,
        samp_n=0, samp_ns=0, samp_max=0, emits=0, depth_n=0, depth_ns=0, lag_max=0.0,
        lag_sum=0.0, lag_n=0, heatmap_on=True, lrm_on=True,
    )


async def consumer(e, st, mode, body=True):
    book, hm, lrm, bus, vp = e.book, e.heatmap, e.lrm, e.bus, e.vp
    async for event in source_for(e.feed, mode):
        if event is None:
            continue
        if not body:
            st.n += 1
            continue
        t0 = T()
        if isinstance(event, OrderBookSnapshot):
            book.replace_mbp_levels(event.bids, event.asks, update_type=event.update_type)
            t1 = T()
            if st.heatmap_on:
                lc = hm._last_capture_mono
                hm.on_book_update(book, event.timestamp)
                t2 = T()
                if hm._last_capture_mono != lc:
                    st.hm_frames += 1
                    st.hm_frame_ns += t2 - t1
                    if t2 - t1 > st.hm_frame_max:
                        st.hm_frame_max = t2 - t1
                else:
                    st.ns_hm_skip += t2 - t1
            else:
                t2 = t1
            if st.lrm_on:
                le = lrm._last_book_eval_mono
                lrm.on_book(book)
                t3 = T()
                if lrm._last_book_eval_mono != le:
                    st.lrm_evals += 1
                    st.lrm_eval_ns += t3 - t2
                else:
                    st.ns_lrm_skip += t3 - t2
            st.ns_apply += t1 - t0
            st.n_mbp += 1
        elif isinstance(event, BBOEvent):
            await bus.publish(event)
            book.update_bbo(event)
            st.ns_bbo += T() - t0
            st.n_bbo += 1
        elif isinstance(event, TradeEvent):
            await bus.publish(event)
            vp.on_trade(event)
            lrm.on_trade(event)
            hm.on_trade(event)
            st.ns_trade += T() - t0
            st.n_trade += 1
        st.n += 1


def install_iter_counter(loop, slow=1.0, chunk=0.005):
    """Count loop iterations. With slow > 1, also dilate the loop thread's time.

    Dilation models a thread that gets 1/slow of a CPU: every second of work on the
    loop thread is followed by (slow - 1) seconds of time.sleep, paid in chunks.
    Idle time inside select() is not dilated. No CPU is burned.
    """
    it = SimpleNamespace(n=0, debt=0.0, slept=0.0, busy=0.0)
    orig = loop._run_once
    if slow <= 1.0:
        def run_once():
            it.n += 1
            orig()
    else:
        sel = loop._selector
        orig_select = sel.select
        idle = [0.0]
        pc = time.perf_counter

        def select(timeout=None):
            if timeout is not None and timeout <= 0:
                return orig_select(timeout)
            t = pc()
            r = orig_select(timeout)
            idle[0] += pc() - t
            return r

        sel.select = select
        k = slow - 1.0

        def run_once():
            it.n += 1
            idle[0] = 0.0
            t = pc()
            orig()
            busy = pc() - t - idle[0]
            it.busy += busy
            it.debt += busy * k
            if it.debt >= chunk:
                t2 = pc()
                time.sleep(it.debt)
                d = pc() - t2
                it.slept += d
                it.debt -= d

    loop._run_once = run_once
    return it


def remove_iter_counter(loop):
    try:
        del loop._run_once
    except AttributeError:
        pass
    try:
        del loop._selector.select
    except AttributeError:
        pass


def composition(q):
    c = {"mbp": 0, "bbo": 0, "trade": 0}
    for ev in q._queue:
        if isinstance(ev, OrderBookSnapshot):
            c["mbp"] += 1
        elif isinstance(ev, BBOEvent):
            c["bbo"] += 1
        else:
            c["trade"] += 1
    return c


def burn(stop_evt):
    x = 0
    while not stop_evt.is_set():
        for _ in range(20000):
            x += 1


import random as _rnd  # noqa: E402

_CBIG = [_rnd.random() for _ in range(150_000)]


def c_chunk_ms():
    t = T()
    sorted(_CBIG)
    return (T() - t) / 1e6


def burn_c(stop_evt):
    # One C call that holds the GIL for its whole length: the switch interval cannot interrupt it.
    while not stop_evt.is_set():
        sorted(_CBIG)


async def scenario(name, *, levels=1700, rate=1500, seconds=5.0, sampler_ms=50, heatmap_on=True,
                   lrm_on=True, depth_on=True, prefill="empty", busy=False, mode="real",
                   ws_stub=True, prof=False, body=True, drain=False, slow=1.0, chunk=0.005):
    gc.collect()
    e = build(levels, ws_stub)
    st = new_stats()
    st.heatmap_on, st.lrm_on = heatmap_on, lrm_on
    loop = asyncio.get_running_loop()
    feed = e.feed
    q = feed._event_queue
    STREAM = STREAMS[levels][0]
    NSTREAM = len(STREAM)
    idx = 0
    if prefill in ("full", "pinned"):
        while q.qsize() < q.maxsize:
            await feed._on_tick_message(STREAM[idx % NSTREAM])
            idx += 1
        if prefill == "pinned":
            for _ in range(80_000):
                await feed._on_tick_message(STREAM[idx % NSTREAM])
                idx += 1
    comp = composition(q)
    q0 = q.qsize()
    drops0 = feed._queue_overflow_drops
    stop = SimpleNamespace(flag=False)
    sent = SimpleNamespace(n=0)
    it = SimpleNamespace(n=0, debt=0.0, slept=0.0, busy=0.0)

    async def producer():
        t0 = time.perf_counter()
        i = idx
        while not stop.flag:
            due = int((time.perf_counter() - t0) * rate)
            while sent.n < due:
                await feed._on_tick_message(STREAM[i % NSTREAM])
                i += 1
                sent.n += 1
            await asyncio.sleep(0.001)

    tasks = []
    if sampler_ms:
        sampler = make_sampler(e, sampler_ms)
        orig_sample = sampler.sample

        def counted(now_ms, *, emit=None):
            t = T()
            r = orig_sample(now_ms, emit=emit)
            d = T() - t
            st.samp_ns += d
            st.samp_n += 1
            if d > st.samp_max:
                st.samp_max = d
            return r

        sampler.sample = counted

        def emit(frame, ts_ms, tier):
            st.emits += 1

        tasks.append(asyncio.create_task(sampler.run(emit)))

    async def depth_loop():
        while True:
            await asyncio.sleep(0.05)
            t = T()
            snap = e.depth.get_snapshot()
            if snap is None:
                continue
            json.dumps(snap)
            st.depth_ns += T() - t
            st.depth_n += 1

    async def lag():
        while True:
            t = time.perf_counter()
            await asyncio.sleep(0.01)
            d = time.perf_counter() - t - 0.01
            if d > st.lag_max:
                st.lag_max = d
            st.lag_sum += d
            st.lag_n += 1

    rows = []

    async def reporter():
        last = (0, feed._queue_overflow_drops, 0, 0, 0)
        tl = time.perf_counter()
        while True:
            await asyncio.sleep(1.0)
            now = time.perf_counter()
            cur = (st.n, feed._queue_overflow_drops, st.samp_n, it.n, sent.n)
            rows.append((round(now - tl, 2), q.qsize(), cur[0] - last[0], cur[1] - last[1],
                         cur[2] - last[2], cur[3] - last[3]))
            last, tl = cur, now

    gcs = {0: [0, 0.0, 0.0], 1: [0, 0.0, 0.0], 2: [0, 0.0, 0.0]}
    gstart = [0]

    def gc_cb(phase, info):
        if phase == "start":
            gstart[0] = T()
        else:
            d = (T() - gstart[0]) / 1e6
            g = gcs[info["generation"]]
            g[0] += 1
            g[1] += d
            g[2] = max(g[2], d)

    gc.callbacks.append(gc_cb)
    stop_evt = threading.Event()
    ths = []
    if busy == "c":
        ths = [threading.Thread(target=burn_c, args=(stop_evt,), daemon=True)]
    elif busy:
        ths = [threading.Thread(target=burn, args=(stop_evt,), daemon=True) for _ in range(int(busy))]
    for _t2 in ths:
        _t2.start()
    pr = None
    if prof:
        pr = cProfile.Profile()
        pr.enable()
    it = install_iter_counter(loop, slow, chunk)
    t_start = time.perf_counter()
    tasks.append(asyncio.create_task(consumer(e, st, mode, body)))
    if rate:
        tasks.append(asyncio.create_task(producer()))
    if depth_on:
        tasks.append(asyncio.create_task(depth_loop()))
    tasks.append(asyncio.create_task(lag()))
    tasks.append(asyncio.create_task(reporter()))
    if drain:
        while q.qsize() > 0 and time.perf_counter() - t_start < seconds:
            await asyncio.sleep(0.005)
    else:
        await asyncio.sleep(seconds)
    elapsed = time.perf_counter() - t_start
    if pr is not None:
        pr.disable()
    stop.flag = True
    q_end = q.qsize()
    drops = feed._queue_overflow_drops - drops0
    iters = it.n
    it_busy, it_slept = it.busy, it.slept
    remove_iter_counter(loop)
    for tk in tasks:
        tk.cancel()
    await asyncio.gather(*tasks, return_exceptions=True)
    stop_evt.set()
    for _t2 in ths:
        _t2.join(timeout=2)
    gc.callbacks.remove(gc_cb)
    remove_iter_counter(loop)

    p("")
    p("== %s ==" % name)
    p(" cfg: rate=%s/s sampler_ms=%s heatmap=%s levels=%d prefill=%s mode=%s busy_thread=%s body=%s"
      % (rate, sampler_ms, heatmap_on, levels, prefill, mode, busy, body))
    p(" queue at start: %d %s" % (q0, comp))
    p(" elapsed %.2f s | sent %d (%.0f/s) | consumed %d (%.0f/s) | drops %d (%.0f/s) | q_end %d"
      % (elapsed, sent.n, sent.n / elapsed, st.n, st.n / elapsed, drops, drops / elapsed, q_end))
    p(" loop: %.0f iter/s | lag probe max %.1f ms avg %.2f ms"
      % (iters / elapsed, st.lag_max * 1e3, (st.lag_sum / st.lag_n * 1e3) if st.lag_n else 0))
    if slow > 1.0:
        p(" dilation: slow=%.1f chunk=%.0f ms | loop busy %.2f s + stalled %.2f s of %.2f s wall"
          " = %.0f%% occupied (100%% means saturated) | share achieved 1/%.1f"
          % (slow, chunk * 1e3, it_busy, it_slept, elapsed, (it_busy + it_slept) / elapsed * 100,
             (it_busy + it_slept) / it_busy if it_busy else 0))
    if st.samp_n:
        p(" sampler: %d ticks (%.1f/s) mean %.2f ms max %.2f ms = %.1f%% of wall | tier emits %d"
          % (st.samp_n, st.samp_n / elapsed, st.samp_ns / st.samp_n / 1e6, st.samp_max / 1e6,
             st.samp_ns / 1e7 / elapsed, st.emits))
    if st.hm_frames:
        p(" heatmap indicator: %d frames (%.1f/s) mean %.2f ms max %.2f ms = %.1f%% of wall"
          % (st.hm_frames, st.hm_frames / elapsed, st.hm_frame_ns / st.hm_frames / 1e6,
             st.hm_frame_max / 1e6, st.hm_frame_ns / 1e7 / elapsed))
    if st.lrm_evals:
        p(" level_reaction: %d evals mean %.2f ms" % (st.lrm_evals, st.lrm_eval_ns / st.lrm_evals / 1e6))
    if st.depth_n:
        p(" depth streamer: %d snaps (%.1f/s) mean %.2f ms = %.1f%% of wall"
          % (st.depth_n, st.depth_n / elapsed, st.depth_ns / st.depth_n / 1e6, st.depth_ns / 1e7 / elapsed))
    if st.n_mbp:
        p(" per MBP event us: apply %.2f | heatmap throttled-return %.2f | level_reaction throttled-return %.2f"
          % (st.ns_apply / st.n_mbp / 1e3,
             st.ns_hm_skip / max(1, st.n_mbp - st.hm_frames) / 1e3,
             st.ns_lrm_skip / max(1, st.n_mbp - st.lrm_evals) / 1e3))
    if st.n_bbo:
        p(" per BBO event us (wall, includes the task switch): %.1f" % (st.ns_bbo / st.n_bbo / 1e3))
    if st.n_trade:
        p(" per trade event us (wall, includes the task switch): %.1f" % (st.ns_trade / st.n_trade / 1e3))
    p(" gc: " + " | ".join("gen%d n=%d total %.1f ms max %.1f ms" % (g, v[0], v[1], v[2]) for g, v in gcs.items()))
    p(" per-second [dt, qsize, consumed, drops, sampler ticks, loop iters]:")
    for r in rows:
        p("   ", r)
    if pr is not None:
        s = io.StringIO()
        ps = pstats.Stats(pr, stream=s).strip_dirs()
        ps.sort_stats("tottime").print_stats(28)
        ps.sort_stats("cumulative").print_stats(28)
        p(s.getvalue())
    return st


# ---- micro-benchmarks --------------------------------------------------------

def bench(fn, n):
    ds = []
    for _ in range(n):
        t = T()
        fn()
        ds.append((T() - t) / 1e6)
    return ds


def micro_book(levels):
    p("")
    p("-- book and periodic walkers at %d levels --" % levels)
    e = build(levels, ws_stub=False)
    book = e.book
    n = 30 if QUICK else 200
    for label, fn in (
        ("get_resting_levels()", book.get_resting_levels),
        ("get_depth(3000)", lambda: book.get_depth(n_levels=3000)),
        ("get_depth(20)", lambda: book.get_depth(20)),
        ("best_bid_ask()", book.best_bid_ask),
        ("DepthStreamer snapshot + json", lambda: json.dumps(e.depth._build_snapshot())),
    ):
        try:
            p("  %-32s %s" % (label, summ(bench(fn, n))))
        except Exception:
            p("  %-32s FAILED\n%s" % (label, traceback.format_exc()))
    try:
        args = gen_deltas(e.rnd, e.half, 10000)
        t = T()
        for b, a in args:
            book.replace_mbp_levels(b, a, update_type=0)
        p("  %-32s mean %.2f us" % ("replace_mbp_levels(1 level)", (T() - t) / len(args) / 1e3))
        p("  levels in the book now: %d" % len(book.get_resting_levels()))
    except Exception:
        p(traceback.format_exc())
    for interval, cnt, per in ((50, 400, 4), (1000, 60, 80)):
        try:
            s = make_sampler(e, interval)
            now_ms = int(time.time()) * 1000
            ds = []
            for k in range(20 if QUICK else cnt):
                apply_some(e, per)
                t = T()
                s.sample(now_ms + k * interval, emit=noop_emit)
                ds.append((T() - t) / 1e6)
            p("  %-32s %s" % ("ColumnSampler.sample @%dms" % interval, summ(ds)))
            s2 = make_sampler(e, interval)
            ds = []
            for k in range(20 if QUICK else cnt):
                apply_some(e, per)
                t = T()
                s2.sample(now_ms + k * interval)
                ds.append((T() - t) / 1e6)
            p("  %-32s %s" % ("  same, emit=None (no tiers)", summ(ds)))
        except Exception:
            p(traceback.format_exc())
    try:
        hm = e.heatmap
        ts0 = datetime.now(timezone.utc)
        ds = []
        took = 0
        for k in range(30 if QUICK else 300):
            apply_some(e, 12)
            hm._last_capture_mono = 0.0
            t = T()
            hm.on_book_update(book, ts0 + timedelta(milliseconds=100 * k))
            ds.append((T() - t) / 1e6)
            if hm._last_capture_mono != 0.0:
                took += 1
        p("  %-32s %s captured=%d" % ("LiquidityHeatmap frame capture", summ(ds), took))
    except Exception:
        p(traceback.format_exc())
    try:
        lrm = e.lrm
        ds = []
        for _ in range(50):
            lrm._last_book_eval_mono = 0.0
            t = T()
            lrm.on_book(book)
            ds.append((T() - t) / 1e6)
        p("  %-32s %s (no tracked levels)" % ("LevelReactionMonitor eval", summ(ds)))
    except Exception:
        p(traceback.format_exc())


def micro_heatmap_warm(levels, max_frames, cap_s):
    p("")
    p("-- heatmap indicator as its frame buffer fills, %d levels --" % levels)
    e = build(levels, ws_stub=False)
    hm, book = e.heatmap, e.book
    gc.collect()
    b0 = sys.getallocatedblocks()
    ts0 = datetime.now(timezone.utc)
    ds = []
    t_begin = time.perf_counter()
    k = 0
    while k < max_frames and time.perf_counter() - t_begin < cap_s:
        apply_some(e, 12)
        hm._last_capture_mono = 0.0
        t = T()
        hm.on_book_update(book, ts0 + timedelta(milliseconds=100 * k))
        ds.append((T() - t) / 1e6)
        k += 1
        if k in (100, 500, 1000, 2000, 4000, 8000, 16000):
            seg = ds[-100:]
            p("  frames %6d: last-100 mean %.3f ms max %.3f ms | allocated blocks +%.2fM"
              % (k, sum(seg) / len(seg), max(seg), (sys.getallocatedblocks() - b0) / 1e6))
    p("  reached %d frames in %.1f s; overall %s" % (k, time.perf_counter() - t_begin, summ(ds)))
    tracked = len(gc.get_objects())
    gds = []
    for _ in range(3):
        t = T()
        gc.collect()
        gds.append((T() - t) / 1e6)
    p("  gc: tracked objects %.2fM, allocated blocks %.2fM, full collect %s ms"
      % (tracked / 1e6, sys.getallocatedblocks() / 1e6, ["%.0f" % g for g in gds]))
    return e


async def micro_producer():
    p("")
    p("-- producer: NatsFeed._on_tick_message, us per message --")
    STREAM, KINDS = STREAMS[1700]
    by = {"mbp": [], "bbo": [], "trade": []}
    for m, k in zip(STREAM, KINDS, strict=False):
        if len(by[k]) < 20000:
            by[k].append(m)
    t = T()
    for m in by["mbp"]:
        msgpack.unpackb(m.data, raw=False, strict_map_key=False)
    p("  msgpack.unpackb alone (mbp)      %.2f us" % ((T() - t) / len(by["mbp"]) / 1e3))
    for kind in ("mbp", "bbo", "trade"):
        e = build(1700, ws_stub=False)
        msgs = by[kind]
        t = T()
        for m in msgs:
            await e.feed._on_tick_message(m)
        p("  %-5s queue not full            %.2f us (n=%d)" % (kind, (T() - t) / len(msgs) / 1e3, len(msgs)))
    e = build(1700, ws_stub=False)
    i = 0
    while e.feed._event_queue.qsize() < e.feed._event_queue.maxsize:
        await e.feed._on_tick_message(STREAM[i % len(STREAM)])
        i += 1
    for kind in ("mbp", "bbo", "trade"):
        msgs = by[kind]
        t = T()
        for m in msgs:
            await e.feed._on_tick_message(m)
        p("  %-5s queue FULL (evict or shed) %.2f us (n=%d)" % (kind, (T() - t) / len(msgs) / 1e3, len(msgs)))


async def micro_chain(mode, kind, n):
    e = build(1700, ws_stub=True)
    STREAM, KINDS = STREAMS[1700]
    msgs = [m for m, k in zip(STREAM, KINDS, strict=False) if k == kind][:n]
    for m in msgs:
        await e.feed._on_tick_message(m)
    n = e.feed._event_queue.qsize()
    loop = asyncio.get_running_loop()
    it = install_iter_counter(loop)
    cnt = [0]
    done = asyncio.Event()
    bus, book = e.bus, e.book

    async def cons():
        src = source_for(e.feed, mode)
        try:
            async for ev in src:
                if ev is None:
                    continue
                if kind == "bbo":
                    await bus.publish(ev)
                    book.update_bbo(ev)
                cnt[0] += 1
                if cnt[0] >= n:
                    break
        finally:
            done.set()
            await src.aclose()

    t = T()
    task = asyncio.create_task(cons())
    await done.wait()
    us = (T() - t) / n / 1e3
    iters = it.n
    remove_iter_counter(loop)
    e.feed._connected = False
    await asyncio.gather(task, return_exceptions=True)
    p("  %-6s %-4s: %.1f us per event, %.2f loop iterations per event, %.0f events/s on an idle loop"
      % (mode, kind, us, iters / n, 1e6 / us))


def micro_recorder():
    p("")
    p("-- recorder: build + compile one multi-row INSERT (no execute, no DB) --")
    try:
        from sqlalchemy.dialects.postgresql import asyncpg as pg_asyncpg
        from sqlalchemy.dialects.postgresql import insert as pg_insert

        from booksmart.recorder.batch_writer import _TABLES
        dialect = pg_asyncpg.dialect()
        now = datetime.now(timezone.utc)

        def trade_row(i):
            return {"ts": now + timedelta(microseconds=i), "instrument": SYM, "price": 24000.25,
                    "volume": 2, "side": "BUY", "aggressor_raw": 1,
                    "trade_id": "%s:%d:%d" % (SYM, 1, i), "source": "live"}

        def bbo_row(i):
            return {"ts": now + timedelta(microseconds=i), "instrument": SYM, "bid": 24000.0,
                    "ask": 24000.25, "bid_size": 3, "ask_size": 4}

        for key, mk in (("trades", trade_row), ("bbo_quotes", bbo_row)):
            model = _TABLES[key]
            for n in (100, 500, 2000):
                rows = [mk(i) for i in range(n)]
                best = None
                for _ in range(3):
                    t = T()
                    stmt = pg_insert(model).values(rows)
                    if key == "bbo_quotes":
                        stmt = stmt.on_conflict_do_update(
                            index_elements=[model.ts, model.instrument],
                            set_={"bid": stmt.excluded.bid, "ask": stmt.excluded.ask,
                                  "bid_size": stmt.excluded.bid_size, "ask_size": stmt.excluded.ask_size},
                        )
                    else:
                        stmt = stmt.on_conflict_do_nothing()
                    c = stmt.compile(dialect=dialect)
                    c.construct_params()
                    ms = (T() - t) / 1e6
                    best = ms if best is None else min(best, ms)
                p("  %-10s %5d rows: %.1f ms blocking, %.1f us per row" % (key, n, best, best / n * 1e3))
    except Exception:
        p(traceback.format_exc())


async def main():
    p("python", sys.version.split()[0], "| msgpack", msgpack.version, "| switchinterval",
      sys.getswitchinterval(), "| threads", threading.active_count(), "| quick", QUICK)
    p("product", inst.product, "| tick", TICK, "| band rows", spec.heatmap_band_rows,
      "| price_per_row", spec.heatmap_price_per_row)
    p("heatmap cfg: frame_interval_ms", hm_cfg.frame_interval_ms, "| depth_levels", hm_cfg.depth_levels,
      "| cluster_ticks", hm_cfg.cluster_ticks, "| max_frames", hm_cfg.max_frames,
      "| buffer_minutes", hm_cfg.buffer_minutes)
    p("calibration (2M-iteration pure Python loop): %.0f ms, %.0f ms, %.0f ms" % (calib(), calib(), calib()))

    if len(sys.argv) > 1 and sys.argv[1] == "dilate":
        # A thread that gets 1/slow of a CPU, modelled with sleeps on the loop thread.
        # No hog process and no busy thread: this run uses less CPU than the idle run.
        base = {"rate": 1500, "seconds": 5.0, "prefill": "pinned"}
        plan4 = [
            ("T0 pinned, real, sampler 50 ms, slow 1 (control)", {}),
            ("T1 pinned, real, sampler 50 ms, slow 4", {"slow": 4.0}),
            ("T2 pinned, real, sampler 50 ms, slow 6", {"slow": 6.0}),
            ("T3 pinned, real, sampler 50 ms, slow 9", {"slow": 9.0}),
            ("T4 pinned, real, sampler 1000 ms, slow 6", {"slow": 6.0, "sampler_ms": 1000}),
            ("T5 pinned, real, sampler 1000 ms, slow 9", {"slow": 9.0, "sampler_ms": 1000}),
            ("T6 pinned, BATCH, sampler 50 ms, slow 6", {"slow": 6.0, "mode": "batch"}),
            ("T7 pinned, BATCH, sampler 50 ms, slow 9", {"slow": 9.0, "mode": "batch"}),
            ("T8 pinned, real, sampler 50 ms, slow 9, stall chunk 20 ms", {"slow": 9.0, "chunk": 0.020}),
            ("T9 pinned, real, sampler 50 ms, slow 9, 600-level book", {"slow": 9.0, "levels": 600}),
            ("T10 pinned, real, sampler 50 ms, slow 14", {"slow": 14.0}),
            ("T11 pinned, BATCH, sampler 50 ms, slow 14", {"slow": 14.0, "mode": "batch"}),
        ]
        for name, kw in plan4:
            try:
                await scenario(name, **dict(base, **kw))
            except Exception:
                p("== %s == FAILED\n%s" % (name, traceback.format_exc()))
        p("")
        p("calibration at end: %.0f ms, %.0f ms" % (calib(), calib()))
        return

    if len(sys.argv) > 1 and sys.argv[1] == "dilate2":
        # Which fix holds under a starved thread: the batch consumer alone, or with less sampler load.
        base = {"rate": 1500, "seconds": 5.0, "prefill": "pinned"}
        plan5 = [
            ("B1 pinned, BATCH, sampler 1000 ms, slow 9", {"slow": 9.0, "mode": "batch", "sampler_ms": 1000}),
            ("B2 pinned, BATCH, sampler 50 ms, slow 9, 600-level book", {"slow": 9.0, "mode": "batch", "levels": 600}),
            ("B3 pinned, BATCH, sampler 1000 ms, slow 14", {"slow": 14.0, "mode": "batch", "sampler_ms": 1000}),
            ("R1 pinned, real, sampler 1000 ms, slow 14", {"slow": 14.0, "sampler_ms": 1000}),
            ("B4 EMPTY start, BATCH, sampler 50 ms, slow 6", {"slow": 6.0, "mode": "batch", "prefill": "empty"}),
            ("B5 pinned, BATCH, sampler 50 ms, slow 14, 600-level book",
             {"slow": 14.0, "mode": "batch", "levels": 600}),
            ("R2 EMPTY start, real, sampler 50 ms, slow 6", {"slow": 6.0, "prefill": "empty"}),
        ]
        for name, kw in plan5:
            try:
                await scenario(name, **dict(base, **kw))
            except Exception:
                p("== %s == FAILED\n%s" % (name, traceback.format_exc()))
        p("")
        p("calibration at end: %.0f ms, %.0f ms" % (calib(), calib()))
        return

    if len(sys.argv) > 1 and sys.argv[1] == "starve":
        # CPU starvation without GIL contention: pin this process to one vCPU and
        # run K busy PROCESSES on the same vCPU, so this thread gets about 1/(K+1).
        import os
        import subprocess
        cpu = max(os.sched_getaffinity(0))
        os.sched_setaffinity(0, {cpu})
        hog_src = ("import os,time\nos.sched_setaffinity(0,{%d})\nt=time.time()+150\n"
                   "while time.time()<t: pass\n" % cpu)
        p("starve mode: pinned to vCPU %d; hogs stop themselves after 150 s" % cpu)
        base = {"rate": 1500, "seconds": 5.0, "prefill": "pinned"}
        plan3 = [
            ("T0 pinned, real, sampler 50 ms, no hog", 0, {}),
            ("T1 pinned, real, sampler 50 ms, 3 hogs (share 1/4)", 3, {}),
            ("T2 pinned, real, sampler 50 ms, 5 hogs (share 1/6)", 5, {}),
            ("T3 pinned, real, sampler 50 ms, 8 hogs (share 1/9)", 8, {}),
            ("T4 pinned, real, sampler 1000 ms, 5 hogs (share 1/6)", 5, {"sampler_ms": 1000}),
            ("T5 pinned, real, sampler 1000 ms, 8 hogs (share 1/9)", 8, {"sampler_ms": 1000}),
            ("T6 pinned, BATCH, sampler 50 ms, 5 hogs (share 1/6)", 5, {"mode": "batch"}),
            ("T7 pinned, BATCH, sampler 50 ms, 8 hogs (share 1/9)", 8, {"mode": "batch"}),
        ]
        for name, k, kw in plan3:
            hogs = [subprocess.Popen([sys.executable, "-B", "-c", hog_src]) for _ in range(k)]
            try:
                await asyncio.sleep(0.5)
                p("")
                p("calibration with %d hogs: %.0f ms, %.0f ms" % (k, calib(), calib()))
                await scenario(name, **dict(base, **kw))
            except Exception:
                p("== %s == FAILED\n%s" % (name, traceback.format_exc()))
            finally:
                for h in hogs:
                    h.kill()
                for h in hogs:
                    h.wait()
        p("")
        p("calibration at end, no hog: %.0f ms, %.0f ms" % (calib(), calib()))
        return

    if len(sys.argv) > 1 and sys.argv[1] == "contend":
        p("C-chunk (sorted of 150k floats) holds the GIL for: %.0f ms, %.0f ms, %.0f ms" % (
            c_chunk_ms(), c_chunk_ms(), c_chunk_ms()))
        base = {"rate": 1500, "seconds": 5.0, "prefill": "pinned"}
        plan2 = [
            ("C1 pinned, real, sampler 50 ms, 1 Python busy thread", {"busy": 1}),
            ("C2 pinned, real, sampler 50 ms, 2 Python busy threads", {"busy": 2}),
            ("C3 pinned, real, sampler 50 ms, 4 Python busy threads", {"busy": 4}),
            ("C4 pinned, real, sampler 1000 ms, 1 Python busy thread", {"busy": 1, "sampler_ms": 1000}),
            ("C5 pinned, real, sampler 1000 ms, 4 Python busy threads", {"busy": 4, "sampler_ms": 1000}),
            ("C6 pinned, BATCH, sampler 50 ms, 4 Python busy threads", {"busy": 4, "mode": "batch"}),
            ("C7 pinned, real, sampler 50 ms, one thread holding the GIL in C chunks", {"busy": "c"}),
            ("C8 pinned, real, sampler 1000 ms, one thread holding the GIL in C chunks",
             {"busy": "c", "sampler_ms": 1000}),
            ("C9 pinned, BATCH, sampler 50 ms, one thread holding the GIL in C chunks",
             {"busy": "c", "mode": "batch"}),
        ]
        for name, kw in plan2:
            try:
                await scenario(name, **dict(base, **kw))
            except Exception:
                p("== %s == FAILED\n%s" % (name, traceback.format_exc()))
        p("")
        p("calibration at end: %.0f ms, %.0f ms" % (calib(), calib()))
        return

    for lv in ((1700,) if QUICK else (600, 1200, 2000)):
        micro_book(lv)
    try:
        await micro_producer()
    except Exception:
        p(traceback.format_exc())
    p("")
    p("-- consumer chain with an empty body: stream_with_idle_ticks (real) against a batch drain --")
    for mode in ("real", "batch"):
        for kind in ("mbp", "bbo"):
            try:
                await micro_chain(mode, kind, 2000 if QUICK else 20000)
            except Exception:
                p(traceback.format_exc())
    micro_recorder()
    try:
        micro_heatmap_warm(2000, 300 if QUICK else 6000, 5 if QUICK else 60)
    except Exception:
        p(traceback.format_exc())
    gc.collect()
    p("calibration again: %.0f ms, %.0f ms" % (calib(), calib()))

    sec = 1.5 if QUICK else 5.0
    plan = [
        ("D1 drain a full queue, no arrivals, sampler 50 ms (NQ shape)",
         {"rate": 0, "prefill": "full", "drain": True, "seconds": 40}),
        ("D2 drain a full queue, no arrivals, sampler 1000 ms (ES/GC shape)",
         {"rate": 0, "prefill": "full", "drain": True, "seconds": 40, "sampler_ms": 1000}),
        ("D3 drain a full queue, batch consumer, sampler 50 ms",
         {"rate": 0, "prefill": "full", "drain": True, "seconds": 40, "mode": "batch"}),
        ("S1 500/s, start empty, sampler 50 ms", {"rate": 500, "seconds": sec}),
        ("S2 1500/s, start empty, sampler 50 ms", {"rate": 1500, "seconds": sec}),
        ("S3 3000/s, start empty, sampler 50 ms", {"rate": 3000, "seconds": sec}),
        ("S4 6000/s, start empty, sampler 50 ms", {"rate": 6000, "seconds": sec}),
        ("S5 1500/s, start PINNED, sampler 50 ms", {"rate": 1500, "seconds": sec, "prefill": "pinned"}),
        ("S6 1500/s, start PINNED, sampler 1000 ms", {"rate": 1500, "seconds": sec, "prefill": "pinned", "sampler_ms": 1000}),
        ("S7 1500/s, start PINNED, sampler 50 ms, heatmap indicator off",
         {"rate": 1500, "seconds": sec, "prefill": "pinned", "heatmap_on": False}),
        ("S8 1500/s, start empty, sampler 50 ms, one CPU-bound thread",
         {"rate": 1500, "seconds": sec, "busy": True}),
        ("S9 1500/s, start PINNED, sampler 50 ms, one CPU-bound thread",
         {"rate": 1500, "seconds": sec, "prefill": "pinned", "busy": True}),
        ("S10 500/s, start empty, sampler 1000 ms, one CPU-bound thread",
         {"rate": 500, "seconds": sec, "sampler_ms": 1000, "busy": True}),
        ("S11 1500/s, start PINNED, batch consumer, one CPU-bound thread",
         {"rate": 1500, "seconds": sec, "prefill": "pinned", "busy": True, "mode": "batch"}),
        ("S12 6000/s, start PINNED, batch consumer, sampler 50 ms",
         {"rate": 6000, "seconds": sec, "prefill": "pinned", "mode": "batch"}),
        ("S13 1500/s, start empty, 600-level book, sampler 50 ms", {"rate": 1500, "seconds": sec, "levels": 600}),
        ("S14 1500/s, start empty, sampler 50 ms, under cProfile", {"rate": 1500, "seconds": sec, "prof": True}),
    ]
    if QUICK:
        plan = [x for x in plan if x[0].split()[0] in ("D1", "S2", "S5", "S9", "S13")]
        plan[0][1]["seconds"] = 6
    for name, kw in plan:
        try:
            await scenario(name, **kw)
        except Exception:
            p("== %s == FAILED\n%s" % (name, traceback.format_exc()))
    p("")
    p("calibration at end: %.0f ms, %.0f ms" % (calib(), calib()))


p("building synthetic streams ...")
_t = time.perf_counter()
STREAMS = {
    1700: make_stream(40_000 if QUICK else 170_000, 1700),
    600: make_stream(20_000 if QUICK else 40_000, 600, seed_=13),
}
_k = STREAMS[1700][1]
p("streams built in %.1f s; the 1700-level one has mbp %d, bbo %d, trade %d" % (
    time.perf_counter() - _t, _k.count("mbp"), _k.count("bbo"), _k.count("trade")))
asyncio.run(main())

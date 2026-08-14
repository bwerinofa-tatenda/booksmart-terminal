"""Answer ONE question for the heatmap study: is D8's ``scale_ref`` stationary?

``docs/heatmap-poc-plan.md`` D8 sets the heatmap's colour reference to the p99 of
the last 50,000 non-zero in-band level sizes, recomputed every 200 columns (10 s
at the 20 Hz sampler cadence) and clamped to ``[1, 65535]``. Nothing has measured
whether that reference holds still. ``docs/heatmap-feasibility.md`` section 60
found a rolling p99 swinging 5.8x over 240 s on a SYNTHETIC tape and labelled it
"not measured, and it matters". If the swing is real, the whole palette rebases
every few minutes and the display reads as a rendering fault.

What "in-band" means here is fixed by D7 and is not a choice this probe makes:
``row_count = 1024`` rows with ``base_tick = round(mid / tick_size) - 512``,
recomputed per column, so a level is in band when its tick index falls in
``[base_tick, base_tick + 1023]``. Mid comes from the reconstructed top of book.
Out-of-band levels are counted and reported, so the sensitivity of the result to
the band width is visible rather than assumed.

The window is fed the way the sampler would feed it: the book is sampled every
50 ms and every non-zero in-band level size in that column enters the window. It
is NOT fed one entry per MBP message, which would weight the reference by update
frequency instead of by what is displayed.

Read-only and PASSIVE ONLY. It subscribes to ``rithmic.mbp.*`` and
``rithmic.bbo.*`` and publishes nothing at all, so it cannot disturb a live
subscription. Unlike ``probe_bbo_mbp_divergence.py`` there is no fresh-subscribe
branch: if the symbol is not already on the tape the probe says so and exits. The
book therefore has no ``SNAPSHOT_IMAGE`` to seed from and is rebuilt from
increments, so it is synced on first agreement with the independent BBO stream
before any column is sampled, and depth for levels that never update is a lower
bound. The MessagePack key constants and the ``Book`` reconstruction below are
copied from ``probe_bbo_mbp_divergence.py`` rather than reinvented.

Run it inside the compose network; the host cannot reach NATS::

    docker run --rm --network booksmart_default -v "<repo>/scripts:/probe:ro" \
      -e NATS_URL=nats://nats:4222 \
      booksmart-booksmart python /probe/probe_scale_ref.py NQU6 CME 600
"""

import asyncio
import collections
import os
import sys
import time

import msgpack
import nats

SYMBOL = sys.argv[1] if len(sys.argv) > 1 else "NQU6"
EXCHANGE = sys.argv[2] if len(sys.argv) > 2 else "CME"
WATCH = int(sys.argv[3]) if len(sys.argv) > 3 else 600

NATS_URL = os.environ.get("NATS_URL", "nats://localhost:4222")

# tick_size is an instrument fact off the ProductSpec (products/{gc,es,nq}.py).
TICK_SIZE = {"GC": 0.10, "ES": 0.25, "NQ": 0.25}.get(SYMBOL[:2], 0.25)

_TICK_BBO = 2
_TICK_MBP = 4
_K_TYPE = 0
_K_BID_PRICE = 9
_K_ASK_PRICE = 11
_K_MBP_BID_PRICES = 19
_K_MBP_BID_SIZES = 20
_K_MBP_ASK_PRICES = 21
_K_MBP_ASK_SIZES = 22
_K_MBP_UPDATE_TYPE = 23

_CLEAR, _NO_BOOK, _SNAPSHOT, _BEGIN, _MIDDLE, _END, _SOLO = 1, 2, 3, 4, 5, 6, 7

# D8 / D7 constants, quoted rather than parameterised so a run cannot silently
# measure a different design than the one on the wire.
WINDOW = 50_000
RECOMPUTE_EVERY = 200
COLUMN_SECONDS = 0.05
ROW_COUNT = 1024
ROWS_BELOW_MID = 512


class Book:
    """Mirrors feeds/rithmic/order_book.py's MBP handling, including the fix."""

    def __init__(self) -> None:
        self.bids: dict[float, int] = {}
        self.asks: dict[float, int] = {}
        self.seeded = False
        self._batch = False
        self._pending_b: list[tuple[float, int]] = []
        self._pending_a: list[tuple[float, int]] = []

    def _apply(self, bids, asks) -> None:
        for price, size in bids:
            if size <= 0:
                self.bids.pop(price, None)
            else:
                self.bids[price] = size
        for price, size in asks:
            if size <= 0:
                self.asks.pop(price, None)
            else:
                self.asks[price] = size

    def update(self, update_type, bids, asks) -> None:
        if update_type == _SNAPSHOT:
            self.bids.clear()
            self.asks.clear()
            self._batch = False
            self._pending_b.clear()
            self._pending_a.clear()
            self._apply(bids, asks)
            self.seeded = True
            return
        if update_type in (_CLEAR, _NO_BOOK):
            self.bids.clear()
            self.asks.clear()
            return
        if update_type == _BEGIN:
            self._batch = True
            self._pending_b = list(bids)
            self._pending_a = list(asks)
            return
        if update_type == _MIDDLE and self._batch:
            self._pending_b.extend(bids)
            self._pending_a.extend(asks)
            return
        if update_type == _END and self._batch:
            self._pending_b.extend(bids)
            self._pending_a.extend(asks)
            self._apply(self._pending_b, self._pending_a)
            self._batch = False
            self._pending_b, self._pending_a = [], []
            return
        self._apply(bids, asks)

    def top(self):
        if not self.bids or not self.asks:
            return None, None
        return max(self.bids), min(self.asks)


def _levels(msg, kp, ks):
    prices = msg.get(kp) or []
    sizes = msg.get(ks) or []
    # strict=True matches nats_feed.py:1151-1160 on purpose: unequal parallel
    # arrays mean a malformed frame, and truncating to the shorter one would
    # feed a partial book into the measurement.
    return [(float(p), int(s)) for p, s in zip(prices, sizes, strict=True) if p and p > 0]


def _p99(values) -> int:
    ordered = sorted(values)
    raw = ordered[min(len(ordered) - 1, int(0.99 * len(ordered)))]
    return max(1, min(65535, int(round(raw))))  # D8's clamp


async def main() -> int:
    nc = await nats.connect(NATS_URL)
    book = Book()

    mbp_seen = 0
    synced = False
    sizes: collections.deque[int] = collections.deque(maxlen=WINDOW)
    in_band = 0
    out_of_band = 0
    columns = 0
    skipped = 0
    series: list[tuple[float, int]] = []

    async def on_mbp(m):
        nonlocal mbp_seen
        try:
            msg = msgpack.unpackb(m.data, raw=False, strict_map_key=False)
        except Exception:
            return
        if isinstance(msg, (list, tuple)):
            msg = dict(enumerate(msg))
        if msg.get(_K_TYPE) != _TICK_MBP:
            return
        mbp_seen += 1
        book.update(int(msg.get(_K_MBP_UPDATE_TYPE) or 0),
                    _levels(msg, _K_MBP_BID_PRICES, _K_MBP_BID_SIZES),
                    _levels(msg, _K_MBP_ASK_PRICES, _K_MBP_ASK_SIZES))

    async def on_bbo(m):
        nonlocal synced
        if synced:
            return
        try:
            msg = msgpack.unpackb(m.data, raw=False, strict_map_key=False)
        except Exception:
            return
        if isinstance(msg, (list, tuple)):
            msg = dict(enumerate(msg))
        if msg.get(_K_TYPE) != _TICK_BBO:
            return
        bid, ask = msg.get(_K_BID_PRICE), msg.get(_K_ASK_PRICE)
        if not bid or not ask:
            return
        rb, ra = book.top()
        if rb is None:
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
    print(f"tick_size {TICK_SIZE}, band {ROW_COUNT} rows, waiting for BBO sync ...", flush=True)
    wait_started = time.monotonic()
    while not synced and time.monotonic() - wait_started < 30:
        await asyncio.sleep(0.1)
    if not synced:
        print("The reconstructed top never matched BBO in 30s. Nothing measured.")
        await nc.close()
        return 1

    started = time.monotonic()
    print(f"synced in {started - wait_started:.1f}s; sampling {WATCH}s "
          f"at {COLUMN_SECONDS * 1000:.0f} ms per column ...", flush=True)

    next_column = started
    while time.monotonic() - started < WATCH:
        next_column += COLUMN_SECONDS
        delay = next_column - time.monotonic()
        if delay > 0:
            await asyncio.sleep(delay)
        columns += 1

        bid, ask = book.top()
        if bid is None:
            skipped += 1
            continue
        base_tick = round(((bid + ask) / 2.0) / TICK_SIZE) - ROWS_BELOW_MID
        for price, size in list(book.bids.items()) + list(book.asks.items()):
            if size <= 0:
                continue
            row = round(price / TICK_SIZE) - base_tick
            if 0 <= row < ROW_COUNT:
                sizes.append(size)
                in_band += 1
            else:
                out_of_band += 1

        if columns % RECOMPUTE_EVERY == 0 and sizes:
            t = time.monotonic() - started
            ref = _p99(sizes)
            series.append((t, ref))
            print(f"   [t={t:6.1f}s] scale_ref={ref:6d}  window={len(sizes)}", flush=True)

    await nc.close()

    print(f"\n===== scale_ref stationarity, {SYMBOL}.{EXCHANGE} =====")
    print("   mode                    : PASSIVE, book rebuilt from increments, no snapshot")
    print(f"   band                    : {ROW_COUNT} rows, "
          f"base_tick = round(mid / {TICK_SIZE}) - {ROWS_BELOW_MID}")
    print(f"   MBP messages consumed   : {mbp_seen}")
    print(f"   columns sampled         : {columns} ({skipped} skipped, book had no top)")
    print(f"   in-band level samples   : {in_band}")
    print(f"   out-of-band levels      : {out_of_band} "
          f"({100.0 * out_of_band / max(1, in_band + out_of_band):.3f} %)")
    per_col = in_band / max(1, columns - skipped)
    print(f"   non-zero levels/column  : {per_col:.1f}")
    print(f"   window spans about      : {WINDOW / max(1e-9, per_col / COLUMN_SECONDS):.1f}s "
          f"of tape once full")

    if len(series) < 2:
        print(f"\n   only {len(series)} recompute(s). Nothing to say about stationarity.")
        return 1

    refs = [r for _, r in series]
    ordered = sorted(refs)
    # strict=False: a sliding window's operands differ in length by construction.
    changed = sum(1 for a, b in zip(refs, refs[1:], strict=False) if a != b)
    steps = [(series[i + 1][0], refs[i], refs[i + 1]) for i in range(len(refs) - 1)]
    by_delta = max(steps, key=lambda s: abs(s[2] - s[1]))
    by_ratio = max(steps, key=lambda s: max(s[2], s[1]) / min(s[2], s[1]))

    series_p99 = ordered[min(len(ordered) - 1, int(0.99 * len(ordered)))]
    print(f"\n   recomputes              : {len(series)}")
    print(f"   scale_ref min           : {ordered[0]}")
    print(f"   scale_ref max           : {ordered[-1]}")
    print(f"   scale_ref median        : {ordered[len(ordered) // 2]}")
    print(f"   scale_ref p99           : {series_p99}")
    print(f"   MAX RATIO any two       : {ordered[-1] / ordered[0]:.2f}x"
          "        <- the synthetic study's number was 5.8x")
    print(f"   largest step by size    : {by_delta[1]} -> {by_delta[2]} "
          f"({by_delta[2] - by_delta[1]:+d}, {max(by_delta[1:]) / min(by_delta[1:]):.2f}x) "
          f"at t={by_delta[0]:.0f}s")
    print(f"   largest step by ratio   : {by_ratio[1]} -> {by_ratio[2]} "
          f"({by_ratio[2] - by_ratio[1]:+d}, {max(by_ratio[1:]) / min(by_ratio[1:]):.2f}x) "
          f"at t={by_ratio[0]:.0f}s")
    print(f"   moved vs held still     : {changed} of {len(refs) - 1} recomputes changed it, "
          f"{len(refs) - 1 - changed} left it identical")
    print("   (M5's per-slot ring copy costs what that first number costs.)")
    print("\n   series, t_seconds and scale_ref:")
    for t, r in series:
        print(f"      {t:7.1f}  {r}")
    return 0


sys.exit(asyncio.run(main()))

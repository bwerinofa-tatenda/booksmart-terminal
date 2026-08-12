"""Measure the received tape against Rithmic's OWN cumulative volume field.

This is T1's remaining question, asked without `minute_bars`. The bridge already
publishes Rithmic's cumulative session volume on every accepted print as
MessagePack key 8 (`NormalizedTick.TradeVolume`, set from `trade.Volume` at
`MessageRouter.cs:222`). `nats_feed.py` defines `_K_TRADE_VOLUME = 8` and then
never reads it, so the number is on the wire and thrown away.

The measurement. Key 8 advances with the exchange's true session volume whether or
not we receive every print, while key 6 is the size of the prints we DO receive.
So over one window:

    sum(key 6) / (last key 8 - first key 8)

is the fraction of the real tape reaching us, from the vendor, with no second
producer involved. T1 measured 25 to 31 percent against `minute_bars`. If this
lands in that band, the two independent producers agree and the loss is upstream
of the bridge. If it lands near 1.0, the received tape is complete and T1's
shortfall is a `minute_bars` question instead.

Read-only. Subscribes to a public subject and changes nothing. Run from the host:

    docker compose -p booksmart exec -T booksmart python - < scripts/probe_vendor_volume.py
"""

import asyncio
import os
from collections import defaultdict

import nats

try:
    import msgpack

    def unpack(raw):
        return msgpack.unpackb(raw, strict_map_key=False)

except ImportError:  # pragma: no cover - depends on image contents
    import ormsgpack

    def unpack(raw):
        return ormsgpack.unpackb(raw)


_K_SYMBOL = 1
_K_TRADE_SIZE = 6
_K_TRADE_VOLUME = 8


def field(tick, index, default=0):
    """Read one NormalizedTick field.

    MessagePack-CSharp serialises contiguous ``[Key(N)]`` indices positionally, so
    the tick arrives as an array here, not a map. Both shapes are accepted because
    a non-contiguous key set would switch it back to a map.
    """
    if isinstance(tick, dict):
        value = tick.get(index)
    elif isinstance(tick, (list, tuple)) and index < len(tick):
        value = tick[index]
    else:
        return default
    return default if value is None else value

WINDOW_SECONDS = int(os.environ.get("PROBE_WINDOW_S", "180"))


class SymbolStats:
    __slots__ = ("prints", "with_volume", "first_vol", "last_vol", "size_sum")

    def __init__(self):
        self.prints = 0
        self.with_volume = 0
        self.first_vol = None
        self.last_vol = None
        self.size_sum = 0


async def main():
    stats = defaultdict(SymbolStats)
    nc = await nats.connect(os.environ.get("NATS_URL", "nats://nats:4222"))

    async def on_msg(msg):
        try:
            tick = unpack(msg.data)
        except Exception:
            return
        symbol = field(tick, _K_SYMBOL, "?") or "?"
        size = field(tick, _K_TRADE_SIZE, 0) or 0
        vol = field(tick, _K_TRADE_VOLUME, 0) or 0

        s = stats[symbol]
        s.prints += 1
        s.size_sum += size
        if vol:
            s.with_volume += 1
            if s.first_vol is None:
                s.first_vol = vol
            s.last_vol = vol

    try:
        await nc.subscribe("rithmic.trade.>", cb=on_msg)
        print(f"listening on rithmic.trade.> for {WINDOW_SECONDS}s ...", flush=True)
        await asyncio.sleep(WINDOW_SECONDS)
    finally:
        await nc.close()

    print(f"\n==== received tape vs Rithmic's own cumulative volume ({WINDOW_SECONDS}s) ====")
    if not stats:
        print("  NO PRINTS RECEIVED. That is itself the finding; do not read a ratio from it.")
        return

    header = f"  {'symbol':<16}{'prints':>8}{'w/vol':>8}{'our size':>12}{'vendor adv':>13}{'RATIO':>9}"
    print(header)
    print("  " + "-" * (len(header) - 2))
    for symbol, s in sorted(stats.items()):
        if s.first_vol is None or s.last_vol is None or s.last_vol <= s.first_vol:
            adv, ratio = 0, None
        else:
            adv = s.last_vol - s.first_vol
            ratio = s.size_sum / adv
        shown = f"{ratio:8.3f}" if ratio is not None else "     n/a"
        print(
            f"  {symbol:<16}{s.prints:>8,}{s.with_volume:>8,}"
            f"{s.size_sum:>12,}{adv:>13,}{shown:>9}"
        )

    print(
        "\n  RATIO is received volume / vendor's own session-volume advance."
        "\n  T1 measured 25 to 31 percent against minute_bars. Near 0.25-0.31 means the"
        "\n  two independent producers agree. Near 1.0 means the tape we get is complete."
        "\n  'w/vol' well under 'prints' means key 8 is sparsely populated; treat with care."
    )


asyncio.run(main())

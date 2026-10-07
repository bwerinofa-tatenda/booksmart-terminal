"""Builds the numbered fact sheet the bias model reads. Deterministic; no model involved.

Four views share one pipeline. ``"30m"`` weighs the last closed 30m candle with 15m/1h/4h
context, and ``"4h"`` the last closed 4h candle with 1h/day context and longer flow and print
windows. ``"session"`` reads the session that just closed as one candle, and ``"day"`` reads the
trading day through its completed sessions; both add the scheduled releases (E facts).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any

from . import candles as cm
from .sessions import Session, sessions_of

if TYPE_CHECKING:
    from .loader import SheetInputs

PRODUCTS = {
    # tick, noise unit T3 (points), large-print threshold (contracts, informational),
    # cash session on the New York clock as minutes after midnight.
    "ES": {"tick": 0.25, "t3": 7.5, "cash": (9 * 60 + 30, 16 * 60), "decimals": 2},
    "NQ": {"tick": 0.25, "t3": 56.25, "cash": (9 * 60 + 30, 16 * 60), "decimals": 2},
    "GC": {"tick": 0.10, "t3": 9.0, "cash": (8 * 60 + 20, 13 * 60 + 30), "decimals": 1},
}

# The views read off sessions and the trading day; they also read the calendar.
HORIZON_VIEWS = ("session", "day")
VIEWS = ("30m", "4h", *HORIZON_VIEWS)
# Minute-bar history fetched per view: the 4h view reads a longer day series.
BARS_LOOKBACK = {"30m": 5 * 86400, "4h": 10 * 86400, "session": 10 * 86400, "day": 10 * 86400}
# Cumulative-delta windows per view; the fact text names the minutes.
FLOW_WINDOWS = {"30m": (60, 30, 15), "4h": (240, 120, 60), "session": (60,)}
# Large-print windows per view; the first value is how much history the query fetches.
# 72 hours on the session view, so Sunday's open still reads Friday's New York prints.
PRINTS_WINDOWS = {"30m": (60, 15), "4h": (240, 60), "session": (4320,), "day": (1440,)}
AVERAGE_MIN_SAMPLES = 3  # an average range over fewer earlier sessions or days isn't stated

STALE_BAR_S = 600  # newest minute bar older than this: market closed or feed down, no model call
STALE_BOOK_S = 900  # book snapshot older than this: book facts are left out
SETTLE_S = 150  # a candle counts as closed this long after its end, so its last minute is written
FLAT_FLOW_SHARE = 0.02  # same flat line as the candle model's FLOW_FLAT
BOOK_BALANCE_RATIO = 1.5
PRINTS_MIN_COUNT = 3
PRINTS_MIN_NET_SHARE = 0.33  # the large-trades study's lean share (D642)
NEAREST_ZONES = 3


class OutlookUnavailable(RuntimeError):
    """The request can't be answered from live data; the message is shown to the trader."""


@dataclass
class Fact:
    id: str
    lean: str  # UP, DOWN or NONE (context)
    text: str


@dataclass
class FactSheet:
    product: str
    contract: str
    as_of_ny: str
    timeframe: str = "30m"
    facts: list[Fact] = field(default_factory=list)
    # Extra answer checks for this sheet, passed to the validator as keyword arguments.
    checks: dict[str, Any] = field(default_factory=dict)

    def add(self, prefix: str, lean: str, text: str) -> None:
        n = sum(1 for f in self.facts if f.id[0] == prefix) + 1
        self.facts.append(Fact(f"{prefix}{n}", lean, text))

    def render(self) -> str:
        head = (
            f"FACTS for {self.product} ({self.contract}) on the {self.timeframe} frame "
            f"as of {self.as_of_ny} New York time"
        )
        return "\n".join([head] + [f"{f.id} [lean {f.lean}] {f.text}" for f in self.facts])

    def ids(self) -> dict[str, str]:
        return {f.id: f.lean for f in self.facts}


# ---------- helpers ----------


@dataclass(frozen=True)
class Bar:
    epoch: int
    ny: str
    ny_min: int
    sess_start: int
    sess_end: int
    open: float
    high: float
    low: float
    close: float
    volume: int
    delta: int


def _to_bars(rows: list[dict[str, str]]) -> list[Bar]:
    return [
        Bar(
            int(r["epoch"]),
            r["ny"],
            int(r["ny_min"]),
            int(r["sess_start"]),
            int(r["sess_end"]),
            float(r["open"]),
            float(r["high"]),
            float(r["low"]),
            float(r["close"]),
            int(r["volume"]),
            int(r["bid_volume"]) - int(r["ask_volume"]),
        )  # bid = BUY aggressor (D578)
        for r in rows
    ]


def _px(x: float, d: int) -> str:
    return f"{x:.{d}f}"


def _signed(n: float, d: int = 0) -> str:
    return f"{n:+.{d}f}"


def _pct(part: float, whole: float) -> str:
    return f"{100 * part / whole:.1f}%" if whole else "0.0%"


def _flow_lean(delta: int, volume: int) -> str:
    if volume <= 0 or abs(delta) / volume < FLAT_FLOW_SHARE:
        return "NONE"
    return "UP" if delta > 0 else "DOWN"


def _hm(epoch: int, bars_by_epoch: dict[int, Bar]) -> str:
    b = bars_by_epoch.get(epoch)
    return b.ny[11:] if b else "?"


def _add_minutes(hm: str, minutes: int) -> str:
    """'HH:MM' shifted by minutes on the New York clock."""
    t = (int(hm[:2]) * 60 + int(hm[3:5]) + minutes) % 1440
    return f"{t // 60:02d}:{t % 60:02d}"


def _aggregate(
    sel: list[Bar], start_ny: str, end_ny: str, expected_bars: int
) -> cm.Candle:
    """One candle from the minute bars that fall inside its window."""
    return cm.Candle(
        start=start_ny,
        end=end_ny,
        open=sel[0].open,
        high=max(b.high for b in sel),
        low=min(b.low for b in sel),
        close=sel[-1].close,
        volume=sum(b.volume for b in sel),
        delta=sum(b.delta for b in sel),
        bar_count=len(sel),
        expected_bars=expected_bars,
    )


def _candles(bars: list[Bar], timeframe: str, cutoff: int) -> list[tuple[cm.Candle, int, int]]:
    """Closed candles across every session in the window, oldest first, with their epochs."""
    step = {"15m": 900, "30m": 1800, "1h": 3600, "4h": 14400}[timeframe]
    by_bucket: dict[tuple[int, int], list[Bar]] = {}
    for b in bars:
        by_bucket.setdefault((b.sess_start, (b.epoch - b.sess_start) // step), []).append(b)
    out = []
    for (sess_start, idx), sel in sorted(by_bucket.items()):
        start = sess_start + idx * step
        end = min(start + step, sel[0].sess_end)
        if end > cutoff:
            continue
        expected = (end - start) // 60
        if len(sel) < cm.MIN_COVERAGE * expected:
            continue
        sel.sort(key=lambda b: b.epoch)
        start_ny = _add_minutes(sel[0].ny[11:], -((sel[0].epoch - start) // 60))
        out.append(
            (
                _aggregate(sel, start_ny, _add_minutes(start_ny, (end - start) // 60), expected),
                start,
                end,
            )
        )
    return out


def _day_candles(bars: list[Bar], cutoff: int) -> list[tuple[cm.Candle, int, int]]:
    """Whole trading-day candles (18:00 to 17:00 New York), oldest first, with their epochs."""
    by_session: dict[int, list[Bar]] = {}
    for b in bars:
        by_session.setdefault(b.sess_start, []).append(b)
    out = []
    for sess_start, sel in sorted(by_session.items()):
        end = sel[0].sess_end
        if end > cutoff:
            continue
        expected = (end - sess_start) // 60
        if len(sel) < cm.MIN_COVERAGE * expected:
            continue
        sel.sort(key=lambda b: b.epoch)
        start_ny = _add_minutes(sel[0].ny[11:], -((sel[0].epoch - sess_start) // 60))
        out.append(
            (
                _aggregate(sel, start_ny, _add_minutes(start_ny, (end - sess_start) // 60), expected),
                sess_start,
                end,
            )
        )
    return out


def _window(bars: list[Bar], lo: int, hi: int) -> list[Bar]:
    return [b for b in bars if lo <= b.epoch < hi]


# ---------- shared context ----------


@dataclass
class Context:
    """Everything the per-view fact sections need, resolved once per request."""

    product: str
    contract: str
    sheet: FactSheet
    inputs: SheetInputs
    d: int
    t3: float
    ref_epoch: int
    bars: list[Bar]
    price: float
    last: Bar
    sess_start: int
    session: list[Bar]
    prior: list[Bar]
    by_epoch: dict[int, Bar]
    cash_lo: int
    cash_hi: int
    phase: str
    cutoff: int
    bar_age: int

    def dist(self, level: float) -> str:
        """Signed distance from price in points and T3 units."""
        return (
            f"{_signed(level - self.price, self.d)} points, "
            f"{_signed((level - self.price) / self.t3, 2)} T3"
        )


def _context(product: str, inputs: SheetInputs, timeframe: str) -> Context:
    product = product.upper()
    if product not in PRODUCTS:
        raise OutlookUnavailable(f"Unknown product {product!r}. Use ES, NQ or GC.")
    spec = PRODUCTS[product]

    meta = inputs.resolved
    contract, ref_epoch = meta["instrument"], int(meta["ref_epoch"])
    bar_age = ref_epoch - (int(meta["last_bar_epoch"]) + 60)  # a bar is stamped at its open
    if bar_age > STALE_BAR_S:
        raise OutlookUnavailable(
            f"The newest {contract} minute bar is {bar_age // 60} minutes old. "
            "The market is closed or the feed is down, so there is no bias to give."
        )

    bars = _to_bars(inputs.bars)
    last = bars[-1]
    sess_start = last.sess_start
    session = [b for b in bars if b.sess_start == sess_start]
    prev_sessions = sorted({b.sess_start for b in bars if b.sess_start < sess_start})
    prior = [b for b in bars if prev_sessions and b.sess_start == prev_sessions[-1]]
    cash_lo, cash_hi = spec["cash"]
    phase = (
        "cash session"
        if cash_lo <= last.ny_min < cash_hi
        else "after the cash close"
        if cash_hi <= last.ny_min < 18 * 60
        else "overnight session"
    )
    return Context(
        product=product,
        contract=contract,
        sheet=FactSheet(product, contract, meta["ref_ny"], timeframe),
        inputs=inputs,
        d=spec["decimals"],
        t3=spec["t3"],
        ref_epoch=ref_epoch,
        bars=bars,
        price=last.close,
        last=last,
        sess_start=sess_start,
        session=session,
        prior=prior,
        by_epoch={b.epoch: b for b in bars},
        cash_lo=cash_lo,
        cash_hi=cash_hi,
        phase=phase,
        cutoff=ref_epoch - SETTLE_S,
        bar_age=bar_age,
    )


# ---------- the fact sections ----------


def _status_fact(ctx: Context) -> None:
    ctx.sheet.add(
        "S",
        "NONE",
        f"Price {_px(ctx.price, ctx.d)} (close of the minute bar that opened at "
        f"{ctx.last.ny[11:]}, {ctx.bar_age} seconds before the request). Phase: {ctx.phase}. "
        f"One noise unit T3 = {ctx.t3} points for {ctx.product}.",
    )


def _candle_fact(ctx: Context, label: str, tf: str, series: list, i: int) -> str | None:
    """Add one candle fact; returns the candle's lean so callers can relate two frames."""
    if len(series) < -i:
        return None
    c, start, _ = series[i]
    ratio = cm.size_ratio(c, [x[0] for x in series[:i]])
    size = f" Range {ratio:.1f}x the average of the 10 {tf} candles before it." if ratio else ""
    return _add_candle(ctx, label, c, start, size)


def _add_candle(ctx: Context, label: str, c: cm.Candle, start: int, size: str) -> str:
    """The candle sentence with its size sentence already written; returns the candle's lean."""
    day = " (prior trading day)" if start < ctx.sess_start else ""
    shape = cm.shape_of(c)
    state = cm.classify(shape)
    flow = cm.flow_state(c, shape)
    ctx.sheet.add(
        "C",
        cm.lean_of(state),
        f"{label} candle {c.start}-{c.end}{day}: {state}, {flow}. Open {_px(c.open, ctx.d)}, "
        f"high {_px(c.high, ctx.d)}, low {_px(c.low, ctx.d)}, close {_px(c.close, ctx.d)}. "
        f"Delta {_signed(c.delta)} of {c.volume} contracts ({_pct(c.delta, c.volume)}).{size}",
    )
    return cm.lean_of(state)


def _forming_candle(ctx: Context, tf: str, series: list) -> None:
    """The not-closed candle since the last closed one (or since the session open)."""
    fstart = series[-1][2] if series and series[-1][2] > ctx.sess_start else ctx.sess_start
    _add_forming(ctx, tf, _window(ctx.session, fstart, ctx.ref_epoch + 60))


def _add_forming(ctx: Context, label: str, forming: list[Bar]) -> None:
    """The forming-candle sentence for the minute bars of a candle that hasn't closed."""
    if not forming:
        return
    fv, fd = sum(b.volume for b in forming), sum(b.delta for b in forming)
    ctx.sheet.add(
        "C",
        "NONE",
        f"Forming {label} candle since {_hm(forming[0].epoch, ctx.by_epoch)} "
        f"({len(forming)} minutes, not closed): open {_px(forming[0].open, ctx.d)}, "
        f"high {_px(max(b.high for b in forming), ctx.d)}, "
        f"low {_px(min(b.low for b in forming), ctx.d)}, "
        f"now {_px(ctx.price, ctx.d)}. Delta so far {_signed(fd)} of {fv} contracts.",
    )


def _relation(ctx: Context, name: str, big: str, small: str, lean_big: str, lean_small: str) -> None:
    """One 'X and Y relation' fact, worded for this view's two frames."""
    if not lean_big or not lean_small:
        return
    state, words = cm.RELATION[(lean_big, lean_small)]
    ctx.sheet.add("C", "NONE", f"{name} relation: {state}, {words.format(big=big, small=small)}.")


def _candles_30m(ctx: Context) -> None:
    """The 30m view: last 15m and 30m candles, 1h and 4h context, their relation, forming 30m."""
    c15, c30, c1h, c4h = (_candles(ctx.bars, tf, ctx.cutoff) for tf in ("15m", "30m", "1h", "4h"))
    _candle_fact(ctx, "Last closed 15m", "15m", c15, -1)
    lean30 = _candle_fact(ctx, "Last closed 30m", "30m", c30, -1)
    _candle_fact(ctx, "Previous closed 30m", "30m", c30, -2)
    _candle_fact(ctx, "Last closed 1h", "1h", c1h, -1)
    lean4h = _candle_fact(ctx, "Last closed 4h", "4h", c4h, -1)
    _relation(ctx, "4h and 30m", "4h", "30m", lean4h, lean30)
    _forming_candle(ctx, "30m", c30)


def _candles_4h(ctx: Context) -> None:
    """The 4h view: last three closed 4h candles, the 1h inside them, the day and relations."""
    c4h = _candles(ctx.bars, "4h", ctx.cutoff)
    c1h = _candles(ctx.bars, "1h", ctx.cutoff)
    days = _day_candles(ctx.bars, ctx.cutoff)
    lean4h = _candle_fact(ctx, "Last closed 4h", "4h", c4h, -1)
    _candle_fact(ctx, "Previous closed 4h", "4h", c4h, -2)
    _candle_fact(ctx, "Third closed 4h back", "4h", c4h, -3)
    lean1h = _candle_fact(ctx, "Last closed 1h", "1h", c1h, -1)
    lean_day = _candle_fact(ctx, "Last closed day", "day", days, -1)
    _relation(ctx, "4h and 1h", "4h", "1h", lean4h, lean1h)
    _relation(ctx, "Day and 4h", "day", "4h", lean_day, lean4h)
    _forming_candle(ctx, "4h", c4h)


def _agreement(lean: str, move: float, delta: int) -> str:
    """How price moved against a window's delta, in the sheet's words."""
    if lean == "NONE":
        return "delta is flat"
    if (move > 0) == (delta > 0) and move != 0:
        return "price moved with the delta"
    if move == 0:
        return "price did not move"
    return "price moved against the delta"


def _day_flow(ctx: Context, name: str) -> None:
    """The cumulative delta of the trading day so far; ``name`` is what this view calls the day."""
    sv, sd = sum(b.volume for b in ctx.session), sum(b.delta for b in ctx.session)
    ctx.sheet.add(
        "F",
        _flow_lean(sd, sv),
        f"{name.capitalize()} cumulative delta since the 18:00 open: {_signed(sd)} of {sv} "
        f"contracts ({_pct(sd, sv)}). Price moved "
        f"{_signed(ctx.price - ctx.session[0].open, ctx.d)} points "
        f"from the {name} open {_px(ctx.session[0].open, ctx.d)}.",
    )


def _flow_windows(ctx: Context, windows: tuple[int, ...]) -> None:
    """One cumulative-delta fact per entry in ``windows``, each counted back from the request."""
    for minutes in windows:
        w = _window(ctx.bars, ctx.ref_epoch - minutes * 60 + 60, ctx.ref_epoch + 60)
        if not w:
            continue
        wv, wd = sum(b.volume for b in w), sum(b.delta for b in w)
        move = ctx.price - w[0].open
        lean = _flow_lean(wd, wv)
        ctx.sheet.add(
            "F",
            lean,
            f"Last {minutes} minutes: delta {_signed(wd)} of {wv} contracts ({_pct(wd, wv)}), "
            f"price {_signed(move, ctx.d)} points; {_agreement(lean, move, wd)}.",
        )


def _book_facts(ctx: Context) -> None:
    """Resting-liquidity facts: zones around price plus the support/resistance balance."""
    book = ctx.inputs.book
    if not book:
        ctx.sheet.add(
            "B",
            "NONE",
            "No resting-liquidity snapshot is stored for this contract. Book facts are absent.",
        )
        return
    age = ctx.ref_epoch - int(book[0]["epoch"])
    if age > STALE_BOOK_S:
        ctx.sheet.add(
            "B",
            "NONE",
            f"The newest resting-liquidity snapshot is {age // 60} minutes old, "
            "too old to use. Book facts are absent.",
        )
        return
    ctx.sheet.add(
        "B",
        "NONE",
        f"Resting-liquidity snapshot taken {age // 60} minutes before the request. "
        "Sizes are average resting contracts in each zone over the tracker's window; "
        "resting size can be pulled.",
    )
    zones = [
        dict(
            z,
            mid=float(z["price_zone"]),
            lo=float(z["bucket_start"]),
            hi=float(z["bucket_end"]),
            size=int(z["avg_volume"]),
        )
        for z in book
    ]
    above = sorted((z for z in zones if z["lo"] > ctx.price), key=lambda z: z["mid"])
    below = sorted((z for z in zones if z["hi"] < ctx.price), key=lambda z: -z["mid"])
    for z in (z for z in zones if z["lo"] <= ctx.price <= z["hi"]):
        ctx.sheet.add(
            "B",
            "NONE",
            f"Price is inside a resting zone {_px(z['lo'], ctx.d)}-{_px(z['hi'], ctx.d)}: "
            f"{z['size']} contracts, persistence {_pct(float(z['persistence_pct']), 1)}, "
            f"{z['trend']}.",
        )
    for label, group in (
        ("above", above[:NEAREST_ZONES]),
        ("below", below[:NEAREST_ZONES]),
    ):
        for z in group:
            ctx.sheet.add(
                "B",
                "NONE",
                f"Resting zone {label} price {_px(z['lo'], ctx.d)}-{_px(z['hi'], ctx.d)} "
                f"(mid {_px(z['mid'], ctx.d)}; {ctx.dist(z['mid'])}): {z['size']} contracts, "
                f"persistence {_pct(float(z['persistence_pct']), 1)}, {z['trend']}.",
            )
    up_sz = sum(z["size"] for z in zones if ctx.price < z["mid"] <= ctx.price + ctx.t3)
    dn_sz = sum(z["size"] for z in zones if ctx.price - ctx.t3 <= z["mid"] < ctx.price)
    if up_sz and dn_sz and dn_sz / up_sz >= BOOK_BALANCE_RATIO:
        bal = "UP"
    elif up_sz and dn_sz and up_sz / dn_sz >= BOOK_BALANCE_RATIO:
        bal = "DOWN"
    elif dn_sz and not up_sz:
        bal = "UP"
    elif up_sz and not dn_sz:
        bal = "DOWN"
    else:
        bal = "NONE"
    ctx.sheet.add(
        "B",
        bal,
        f"Within one T3 of price: {dn_sz} resting contracts below (support) against {up_sz} "
        f"above (resistance).",
    )


def _prints_facts(ctx: Context, windows: tuple[int, ...]) -> None:
    """Large-print facts: one net-flow fact per window plus the biggest clusters."""
    prints = ctx.inputs.prints
    for minutes in windows:
        sel = [p for p in prints if int(p["epoch"]) > ctx.ref_epoch - minutes * 60]
        _prints_net(ctx, sel, f"in the last {minutes} minutes")
    _prints_clusters(ctx, prints)


def _prints_net(ctx: Context, sel: list, where: str) -> None:
    """The net of the large prints in ``sel``; ``where`` names the window they were cut to."""
    prints = ctx.inputs.prints
    thr = prints[0]["threshold_contracts"] if prints else "the product's"
    bn = [p for p in sel if p["side"] == "BUY"]
    sn = [p for p in sel if p["side"] == "SELL"]
    bv, sv_ = sum(int(p["trade_volume"]) for p in bn), sum(int(p["trade_volume"]) for p in sn)
    net, tot = bv - sv_, bv + sv_
    lean = (
        "NONE"
        if len(sel) < PRINTS_MIN_COUNT or not tot or abs(net) / tot < PRINTS_MIN_NET_SHARE
        else "UP"
        if net > 0
        else "DOWN"
    )
    ctx.sheet.add(
        "P",
        lean,
        f"Large prints (single trades of {thr} contracts or more) {where}: "
        f"{len(bn)} buyer-initiated for {bv} contracts, {len(sn)} seller-initiated "
        f"for {sv_} contracts, net {_signed(net)}."
        f"{_position(ctx, 'buys', bn, bv, 1)}{_position(ctx, 'sells', sn, sv_, -1)}",
    )


def _position(ctx: Context, name: str, side: list, volume: int, sign: int) -> str:
    """One side's volume-weighted average price and whether it is in profit at the last price."""
    if not volume:
        return ""
    average = sum(float(p["price"]) * int(p["trade_volume"]) for p in side) / volume
    held = "in profit" if (ctx.price - average) * sign >= 0 else "out of profit"
    return f" Large {name} average {_px(average, ctx.d)}, {held} at the last price."


def _prints_clusters(ctx: Context, prints: list) -> None:
    """The five biggest print clusters among ``prints``, each with its distance from price."""
    # One order split across fills shows as several prints in the same minute at the same price.
    clusters: dict[tuple[str, str, str], list[dict[str, str]]] = {}
    for p in prints:
        clusters.setdefault((p["ny_hm"], p["side"], p["price"]), []).append(p)
    ranked = sorted(clusters.values(), key=lambda g: -sum(int(p["trade_volume"]) for p in g))
    for g in ranked[:5]:
        p, n = g[0], len(g)
        pp, vol = float(p["price"]), sum(int(x["trade_volume"]) for x in g)
        ago = (ctx.ref_epoch - int(p["epoch"])) // 60
        who = "buyer" if p["side"] == "BUY" else "seller"
        what = (
            f"{vol}-contract {who}-initiated print"
            if n == 1
            else f"{n} {who}-initiated prints totalling {vol} contracts"
        )
        ctx.sheet.add(
            "P",
            "UP" if p["side"] == "BUY" else "DOWN",
            f"{what} at {_px(pp, ctx.d)} at {p['ny_hm']} ({ago} minute{'' if ago == 1 else 's'} "
            f"ago), {ctx.dist(pp)} from price.",
        )


def _prior_day_level(ctx: Context) -> None:
    """The prior trading day's high, low and close, and where price sits against them."""
    ph, pl = max(b.high for b in ctx.prior), min(b.low for b in ctx.prior)
    where = (
        "above the prior day's high"
        if ctx.price > ph
        else "below the prior day's low"
        if ctx.price < pl
        else "inside the prior day's range"
    )
    ctx.sheet.add(
        "L",
        "NONE",
        f"Prior trading day: high {_px(ph, ctx.d)} ({ctx.dist(ph)}), "
        f"low {_px(pl, ctx.d)} ({ctx.dist(pl)}), close {_px(ctx.prior[-1].close, ctx.d)}. "
        f"Price is {where}.",
    )


def _level_facts(ctx: Context) -> None:
    """Location facts: session, prior day, prior cash session, overnight and the cash open."""
    sh, sl = max(b.high for b in ctx.session), min(b.low for b in ctx.session)
    ctx.sheet.add(
        "L",
        "NONE",
        f"Current session so far: high {_px(sh, ctx.d)} ({ctx.dist(sh)}), "
        f"low {_px(sl, ctx.d)} ({ctx.dist(sl)}).",
    )
    if ctx.prior:
        _prior_day_level(ctx)
        pc = [b for b in ctx.prior if ctx.cash_lo <= b.ny_min < ctx.cash_hi]
        if pc:
            ch, cl = max(b.high for b in pc), min(b.low for b in pc)
            ctx.sheet.add(
                "L",
                "NONE",
                f"Prior cash session ({ctx.cash_lo // 60:02d}:{ctx.cash_lo % 60:02d}-"
                f"{ctx.cash_hi // 60:02d}:{ctx.cash_hi % 60:02d}): high {_px(ch, ctx.d)} "
                f"({ctx.dist(ch)}), low {_px(cl, ctx.d)} ({ctx.dist(cl)}).",
            )
    on = [b for b in ctx.session if b.ny_min >= 18 * 60 or b.ny_min < ctx.cash_lo]
    if on and ctx.phase != "overnight session":
        oh, ol = max(b.high for b in on), min(b.low for b in on)
        ctx.sheet.add(
            "L",
            "NONE",
            f"Overnight session: high {_px(oh, ctx.d)} ({ctx.dist(oh)}), "
            f"low {_px(ol, ctx.d)} ({ctx.dist(ol)}).",
        )
    cash_today = [b for b in ctx.session if ctx.cash_lo <= b.ny_min < ctx.cash_hi]
    if cash_today:
        ctx.sheet.add(
            "L",
            "NONE",
            f"Today's cash open {_px(cash_today[0].open, ctx.d)} ({ctx.dist(cash_today[0].open)}).",
        )


# ---------- the fact builder ----------


def build(product: str, inputs: SheetInputs, timeframe: str = "30m") -> FactSheet:
    """Every fact the model may use."""
    timeframe = timeframe if timeframe in VIEWS else VIEWS[0]
    ctx = _context(product, inputs, timeframe)
    _status_fact(ctx)
    if timeframe == "session":
        _session_sheet(ctx)
    elif timeframe == "day":
        _day_sheet(ctx)
    else:
        _candle_sheet(ctx, timeframe)
    return ctx.sheet


def _candle_sheet(ctx: Context, timeframe: str) -> None:
    """The sections of a view that is read off one candle size: 30m or 4h."""
    if timeframe == "4h":
        _candles_4h(ctx)
    else:
        _candles_30m(ctx)
    _day_flow(ctx, "session")
    _flow_windows(ctx, FLOW_WINDOWS[timeframe])
    _book_facts(ctx)
    _prints_facts(ctx, PRINTS_WINDOWS[timeframe])
    _level_facts(ctx)


# ---------- the session and day views ----------


@dataclass(frozen=True)
class Span:
    """One session's window, the minute bars inside it and the candle they make."""

    name: str
    start: int
    end: int
    bars: list[Bar]
    candle: cm.Candle


@dataclass(frozen=True)
class Horizon:
    """The sessions around the request."""

    closed: list[Span]  # every whole closed session in the loaded bars, oldest first
    done: list[Span]  # the closed sessions of this trading day
    forming: Span | None  # the open session's bars so far
    window: Session | None  # the open session's window, known before its first bar is stored


def _ny_hm(anchor: Bar, epoch: int) -> str:
    """'HH:MM' on the New York clock for an epoch in the same trading week as ``anchor``."""
    return _add_minutes(anchor.ny[11:], (epoch - anchor.epoch) // 60)


def _session_spans(ctx: Context) -> list[Span]:
    """Every session the loaded bars reach, oldest first."""
    out = []
    for day_start, day_end in sorted({(b.sess_start, b.sess_end) for b in ctx.bars}):
        for s in sessions_of(day_start, day_end):
            sel = _window(ctx.bars, s.start, s.end)
            if not sel:
                continue
            start_ny = _add_minutes(sel[0].ny[11:], -((sel[0].epoch - s.start) // 60))
            minutes = (s.end - s.start) // 60
            candle = _aggregate(sel, start_ny, _add_minutes(start_ny, minutes), minutes)
            out.append(Span(s.name, s.start, s.end, sel, candle))
    return out


def _horizon(ctx: Context) -> Horizon:
    ref, first = ctx.ref_epoch, ctx.bars[0].epoch
    spans = _session_spans(ctx)
    # A session the load cut short, or one with thin coverage, is no candle and no sample.
    closed = [
        s
        for s in spans
        if s.end <= ref
        and s.start >= first
        and len(s.bars) >= cm.MIN_COVERAGE * s.candle.expected_bars
    ]
    return Horizon(
        closed=closed,
        done=[s for s in closed if s.start >= ctx.sess_start],
        forming=next((s for s in spans if s.start <= ref < s.end), None),
        window=next(
            (s for s in sessions_of(ctx.sess_start, ctx.last.sess_end) if s.start <= ref < s.end),
            None,
        ),
    )


def _average(ranges: list[float]) -> float | None:
    if len(ranges) < AVERAGE_MIN_SAMPLES:
        return None
    return sum(ranges) / len(ranges) or None


def _room_fact(
    ctx: Context, subject: str, plural: str, ranges: list[float], used: float | None
) -> None:
    """The average range of the earlier sessions or days, a quarter of it and the share used."""
    avg = _average(ranges)
    if avg is None:
        text = (
            f"There is no average range for {subject}: fewer than {AVERAGE_MIN_SAMPLES} "
            f"earlier {plural} are loaded."
        )
    else:
        quarter = avg / 4
        text = (
            f"The range of {subject} averaged {_px(avg, ctx.d)} points over the {len(ranges)} "
            f"{plural} before this one. A quarter of that average is {_px(quarter, ctx.d)} "
            f"points ({quarter / ctx.t3:.2f} T3)."
        )
    if used is not None:
        share = f", {_pct(used, avg)} of that average" if avg else ""
        text += f" The range so far is {_px(used, ctx.d)} points{share}."
    ctx.sheet.add("S", "NONE", text)


def _same_session_ranges(hz: Horizon, name: str, before: int) -> list[float]:
    return [
        s.candle.high - s.candle.low for s in hz.closed if s.name == name and s.start < before
    ]


def _session_candle(ctx: Context, hz: Horizon, label: str, span: Span) -> str:
    """One closed session as a candle, sized against the same session on earlier days."""
    ranges = _same_session_ranges(hz, span.name, span.start)
    avg = _average(ranges)
    size = (
        f" Range {(span.candle.high - span.candle.low) / avg:.1f}x the average of the "
        f"{len(ranges)} {span.name} sessions before it."
        if avg
        else ""
    )
    return _add_candle(ctx, label, span.candle, span.start, size)


def _when(ctx: Context, span: Span, forming: bool) -> str:
    if forming:
        return f"so far, since {span.candle.start}"
    prior = ", prior trading day" if span.start < ctx.sess_start else ""
    return f"{span.candle.start}-{span.candle.end}{prior}"


def _span_flow(ctx: Context, span: Span, forming: bool = False) -> None:
    """One session's delta and the move from its open."""
    c = span.candle
    move = c.close - c.open
    lean = _flow_lean(c.delta, c.volume)
    ctx.sheet.add(
        "F",
        lean,
        f"{span.name} session ({_when(ctx, span, forming)}): delta {_signed(c.delta)} of "
        f"{c.volume} contracts ({_pct(c.delta, c.volume)}), price {_signed(move, ctx.d)} points "
        f"from its open {_px(c.open, ctx.d)}; {_agreement(lean, move, c.delta)}.",
    )


def _span_prints(ctx: Context, span: Span, minutes: int, forming: bool = False) -> None:
    """The net of one session's large prints; nothing when the prints read starts inside it."""
    if span.start <= ctx.ref_epoch - minutes * 60:
        return
    sel = [p for p in ctx.inputs.prints if span.start <= int(p["epoch"]) < span.end]
    _prints_net(ctx, sel, f"in the {span.name} session ({_when(ctx, span, forming)})")


def _day_level(ctx: Context) -> None:
    """The trading day's high and low, each with its time and session, and the day's open."""
    today = sessions_of(ctx.sess_start, ctx.last.sess_end)

    def made(bar: Bar) -> str:
        name = next(s.name for s in today if s.start <= bar.epoch < s.end)
        return f"made at {bar.ny[11:]} in the {name} session"

    top = max(ctx.session, key=lambda b: b.high)
    bottom = min(ctx.session, key=lambda b: b.low)
    opened = ctx.session[0].open
    ctx.sheet.add(
        "L",
        "NONE",
        f"Trading day so far: high {_px(top.high, ctx.d)} ({ctx.dist(top.high)}) {made(top)}, "
        f"low {_px(bottom.low, ctx.d)} ({ctx.dist(bottom.low)}) {made(bottom)}, "
        f"open {_px(opened, ctx.d)} ({ctx.dist(opened)}).",
    )


def _event_facts(ctx: Context, lo: int, hi: int, where: str) -> tuple[str, ...]:
    """The scheduled releases inside one window; returns the IDs of those still ahead."""
    events = ctx.inputs.events
    if events is None:
        ctx.sheet.add(
            "E",
            "NONE",
            "The economic calendar was not read for this request, so scheduled releases are "
            "unknown.",
        )
        return ()
    by_time: dict[int, list] = {}
    for event in events:
        if lo <= int(event["epoch"]) < hi:
            by_time.setdefault(int(event["epoch"]), []).append(event)
    if not by_time:
        ctx.sheet.add(
            "E", "NONE", f"The stored calendar lists no high-impact USD release inside {where}."
        )
        return ()
    ahead = []
    for epoch, group in sorted(by_time.items()):
        side = "after" if epoch >= ctx.ref_epoch else "before"
        ctx.sheet.add(
            "E",
            "NONE",
            f"High-impact USD release{'s' if len(group) > 1 else ''} at {group[0]['ny_hm']} New "
            f"York time, {abs(epoch - ctx.ref_epoch) // 60} minutes {side} this request: "
            f"{'; '.join(event['name'] for event in group)}.",
        )
        if epoch >= ctx.ref_epoch:
            ahead.append(ctx.sheet.facts[-1].id)
    return tuple(ahead)


def _session_sheet(ctx: Context) -> None:
    """The session view: the session that just closed as one candle, then the one forming."""
    hz = _horizon(ctx)
    minutes = PRINTS_WINDOWS["session"][0]
    last = hz.closed[-1] if hz.closed else None
    if hz.window:
        name = hz.window.name
        ctx.sheet.timeframe = f"{name} session"
        ctx.sheet.add(
            "S",
            "NONE",
            f"The {name} session runs {_ny_hm(ctx.last, hz.window.start)}-"
            f"{_ny_hm(ctx.last, hz.window.end)} New York time and opened "
            f"{(ctx.ref_epoch - hz.window.start) // 60} minutes before the request.",
        )
        used = hz.forming.candle.high - hz.forming.candle.low if hz.forming else None
        ranges = _same_session_ranges(hz, name, hz.window.start)
        _room_fact(ctx, f"the {name} session", f"{name} sessions", ranges, used)
    else:
        ctx.sheet.add("S", "NONE", "No session is open: the trading day has ended.")

    lean_session = None
    if last:
        lean_session = _session_candle(ctx, hz, f"Last closed session ({last.name})", last)
    if len(hz.closed) > 1:
        previous = hz.closed[-2]
        _session_candle(ctx, hz, f"Previous closed session ({previous.name})", previous)
    lean_day = _candle_fact(
        ctx, "Last closed day", "day", _day_candles(ctx.bars, ctx.cutoff), -1
    )
    _candle_fact(ctx, "Last closed 4h", "4h", _candles(ctx.bars, "4h", ctx.cutoff), -1)
    _candle_fact(ctx, "Last closed 1h", "1h", _candles(ctx.bars, "1h", ctx.cutoff), -1)
    if lean_day and lean_session:
        # The ported relation words say one candle sits inside the other; a session that
        # closed today is outside the last closed day, so this fact states the two leans.
        state = cm.RELATION[(lean_day, lean_session)][0]
        ctx.sheet.add(
            "C",
            "NONE",
            f"Day and session relation: {state}, the last closed day candle leans {lean_day} "
            f"and the last closed session candle leans {lean_session}.",
        )
    if hz.forming:
        _add_forming(ctx, f"{hz.forming.name} session", hz.forming.bars)

    for span in hz.done or hz.closed[-1:]:
        _span_flow(ctx, span)
    if hz.forming:
        _span_flow(ctx, hz.forming, forming=True)
    if ctx.ref_epoch - ctx.sess_start >= 3600:  # earlier, the window is mostly the daily break
        _flow_windows(ctx, FLOW_WINDOWS["session"])
    _day_flow(ctx, "trading day")

    _book_facts(ctx)

    if last:
        _span_prints(ctx, last, minutes)
    if hz.forming:
        _span_prints(ctx, hz.forming, minutes, forming=True)
    since = last.start if last else ctx.sess_start
    _prints_clusters(ctx, [p for p in ctx.inputs.prints if int(p["epoch"]) >= since])

    if last:
        c = last.candle
        where = (
            "above its high"
            if ctx.price > c.high
            else "below its low"
            if ctx.price < c.low
            else "inside its range"
        )
        ctx.sheet.add(
            "L",
            "NONE",
            f"Last closed session ({last.name}): high {_px(c.high, ctx.d)} ({ctx.dist(c.high)}), "
            f"low {_px(c.low, ctx.d)} ({ctx.dist(c.low)}), close {_px(c.close, ctx.d)}. "
            f"Price is {where}.",
        )
    _day_level(ctx)
    if ctx.prior:
        _prior_day_level(ctx)

    ahead: tuple[str, ...] = ()
    if hz.window:
        ahead = _event_facts(ctx, hz.window.start, hz.window.end, f"the {hz.window.name} session")
    ctx.sheet.checks = {"change_family": "L", "ahead": ahead}


def _day_sheet(ctx: Context) -> None:
    """The day view: the trading day read through its completed sessions, in order."""
    hz = _horizon(ctx)
    minutes = PRINTS_WINDOWS["day"][0]
    ctx.sheet.timeframe = "day"
    open_now = f"the {hz.window.name} session is open" if hz.window else "no session is open"
    ctx.sheet.add(
        "S",
        "NONE",
        f"The trading day opened at {_ny_hm(ctx.last, ctx.sess_start)} New York time, "
        f"{(ctx.ref_epoch - ctx.sess_start) // 60} minutes before the request; {open_now}.",
    )
    days = _day_candles(ctx.bars, ctx.cutoff)
    first = ctx.bars[0].epoch
    used = max(b.high for b in ctx.session) - min(b.low for b in ctx.session)
    ranges = [c.high - c.low for c, start, _ in days if start >= first]
    _room_fact(ctx, "the trading day", "trading days", ranges, used)

    for span in hz.done:
        _session_candle(ctx, hz, f"Completed {span.name} session", span)
    if not hz.done and hz.closed:
        last = hz.closed[-1]
        _session_candle(ctx, hz, f"Last closed session ({last.name})", last)
    if hz.forming:
        _add_forming(ctx, f"{hz.forming.name} session", hz.forming.bars)
    _add_forming(ctx, "day", ctx.session)
    _candle_fact(ctx, "Last closed day", "day", days, -1)
    _candle_fact(ctx, "Last closed 4h", "4h", _candles(ctx.bars, "4h", ctx.cutoff), -1)

    _day_flow(ctx, "trading day")
    for span in hz.done:
        _span_flow(ctx, span)
    if hz.forming:
        _span_flow(ctx, hz.forming, forming=True)

    for span in hz.done:
        _span_prints(ctx, span, minutes)
    if hz.forming:
        _span_prints(ctx, hz.forming, minutes, forming=True)
    today = [p for p in ctx.inputs.prints if int(p["epoch"]) >= ctx.sess_start]
    if ctx.sess_start > ctx.ref_epoch - minutes * 60:
        _prints_net(ctx, today, "in this trading day")
    _prints_clusters(ctx, today)

    _day_level(ctx)
    if ctx.prior:
        _prior_day_level(ctx)

    ahead = _event_facts(ctx, ctx.sess_start, ctx.last.sess_end, "this trading day")
    ctx.sheet.checks = {"change_family": "L", "ahead": ahead}

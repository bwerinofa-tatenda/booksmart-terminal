"""Specialist historical-context provider (P8, decision 3/4 CRUD read path).

Each wave-1 specialist (liquidity, large_trades, buysell_program, options)
receives a budgeted, fail-open ``<historical_context>`` block sourced from the
``booksmart_data`` store plus the public indicator-event tables: today's session
plus up to the last ``k_sessions`` sessions of the outcomes near the current
price. It is committed history — evidence, not model memory.

Doctrine (locked, sprint plan §8.2):

* ``build_block`` NEVER raises. On any error, a missing spot, a disabled/empty
  table, or no renderable line it returns ``None`` (fail-open); the caller
  proceeds exactly as if history were off. It never logs above DEBUG.
* Every query is a SQLAlchemy Core/ORM select over the model classes (so the
  aiosqlite test backend works), LIMIT-bounded. The caller wraps each
  ``build_block`` in ``asyncio.wait_for(..., 1.0)``.
* Each rendered block is capped at ``_HISTORY_LINE_BUDGET`` (12) lines and is
  rendered from the verbatim §V.1 line templates; any line whose data is absent
  is omitted, and an empty block returns ``None``.
"""

from __future__ import annotations

import logging
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone

from sqlalchemy import select

from ...core.booksmart_data import get_bd_session
from ...core.booksmart_data_models import LevelReactionModel, OiDailyModel
from ...core.market_hours import CME_HOLIDAYS_2026, ET_TZ
from ...core.models import (
    AbsorptionEventModel,
    HedgingPressureModel,
    LargeTradeFollowThroughModel,
    ProgramDetectionModel,
    SweepEventModel,
    UOAEventModel,
)
from ...feeds.bars.repository import MinuteBarModel

logger = logging.getLogger(__name__)

# Hard cap on rendered lines per block (module const per plan §8.2).
_HISTORY_LINE_BUDGET = 12

# Wave-1 suites that own a history block (D-h: level history ships in liquidity).
WAVE1_SUITES: frozenset[str] = frozenset(
    {"liquidity", "large_trades", "buysell_program", "options"}
)

# Price band (dollars) around spot for the liquidity / level-reaction reads.
_BAND_DOLLARS = 5.0
# Strike band (dollars) around spot for the options OI-shift read.
_OI_BAND_DOLLARS = 100.0
# A minute-bar move at/above this many points away from an event price within
# 10 minutes counts the event as "rejected" (read-time join, D-d).
_REJECTION_POINTS = 5.0
# Nominal GC daily session length (18:00->17:00 ET minus the break) for the
# advisory detections/hour rate.
_SESSION_HOURS = 23.0

# LIMIT bounds (defensive; the windows are already day-bounded).
_EVENT_LIMIT = 2000
_BAR_LIMIT = 15000
_REACTION_LIMIT = 2000

# Severity rank for "max severity" over a symbol's UOA events.
_SEVERITY_RANK: dict[str, int] = {"LOW": 0, "MEDIUM": 1, "HIGH": 2, "EXTREME": 3}

# Level-reaction "held" scenarios (from reaction_calibration._RATE_SCENARIOS).
_HELD_SCENARIOS: frozenset[str] = frozenset({"S1_CONFIRMED", "NAKED_HOLD"})
_TRAP_SCENARIO = "S3_CONFIRMED"

# Opposite program regimes (NEUTRAL has no opposite, so it never "fades").
_OPPOSITE_REGIME: dict[str, str] = {
    "BUY_PROGRAM": "SELL_PROGRAM",
    "SELL_PROGRAM": "BUY_PROGRAM",
}


@dataclass(frozen=True)
class HistoryQueryContext:
    """The read parameters for one ``build_block`` call."""

    instrument: str
    spot: float | None
    session_date: date
    k_sessions: int


def _as_float(value) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _ensure_utc(dt: datetime | None) -> datetime | None:
    """Coerce a DB datetime to tz-aware UTC (SQLite reads back naive)."""
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _session_window(d: date) -> tuple[datetime, datetime]:
    """UTC [start, end] of the CME GC trading session for trading date ``d``.

    The GC session runs from the prior calendar day 18:00 ET (open) through ``d``
    17:00 ET (close); the 17:00-18:00 ET maintenance break is dark.
    """
    start = datetime.combine(
        d - timedelta(days=1), time(18, 0), tzinfo=ET_TZ
    ).astimezone(timezone.utc)
    end = datetime.combine(d, time(17, 0), tzinfo=ET_TZ).astimezone(timezone.utc)
    return start, end


def _trading_date(ts: datetime) -> date:
    """CME trading date owning UTC instant ``ts`` (the session rolls at 18:00 ET)."""
    et = ts.astimezone(ET_TZ)
    if et.time() >= time(18, 0):
        return et.date() + timedelta(days=1)
    return et.date()


def _is_trading_date(d: date) -> bool:
    """True when ``d`` is a CME trading date (weekday, not a CME holiday)."""
    if d.weekday() >= 5:
        return False
    return d not in CME_HOLIDAYS_2026


class SpecialistHistoryProvider:
    """Builds the per-suite ``<historical_context>`` block (fail-open)."""

    def __init__(self, session_factory=get_bd_session, settings=None) -> None:
        self._session_factory = session_factory
        self._settings = settings

    async def build_block(self, suite: str, ctx: HistoryQueryContext) -> str | None:
        """Return the rendered block for ``suite`` or ``None`` (never raises)."""
        if suite not in WAVE1_SUITES:
            return None
        if ctx.spot is None:
            return None
        try:
            async with self._session_factory() as db:
                if suite == "liquidity":
                    lines = await self._liquidity_lines(db, ctx)
                elif suite == "large_trades":
                    lines = await self._large_trades_lines(db, ctx)
                elif suite == "buysell_program":
                    lines = await self._buysell_lines(db, ctx)
                else:  # options
                    lines = await self._options_lines(db, ctx)
        except Exception:  # fail-open — history never breaks the panel
            logger.debug("history block %s failed", suite, exc_info=True)
            return None

        lines = [ln for ln in lines if ln][:_HISTORY_LINE_BUDGET]
        if not lines:
            return None
        return self._wrap(lines, ctx.k_sessions)

    # ── window helpers ───────────────────────────────────────────────────────
    @staticmethod
    def _today_window(ctx: HistoryQueryContext) -> tuple[datetime, datetime]:
        return _session_window(ctx.session_date)

    @staticmethod
    def _prior_dates(ctx: HistoryQueryContext) -> list[date]:
        """Up to ``k_sessions`` CME trading dates strictly before session_date.

        Walks backward over calendar dates, skipping weekends and CME holidays,
        newest-first (plan §0.3).
        """
        prior: list[date] = []
        cursor = ctx.session_date - timedelta(days=1)
        guard = 0
        while len(prior) < ctx.k_sessions and guard < ctx.k_sessions + 30:
            if _is_trading_date(cursor):
                prior.append(cursor)
            cursor -= timedelta(days=1)
            guard += 1
        return prior

    @staticmethod
    def _wrap(lines: list[str], k: int) -> str:
        body = "\n".join(lines)
        return (
            f'<historical_context source="booksmart_data" '
            f'window="today + prior {k} sessions">\n{body}\n</historical_context>'
        )

    async def _fetch_minute_bars(
        self, db, instrument: str, start: datetime, end: datetime
    ) -> list[tuple[datetime, float, float, float]]:
        """(ts, high, low, close) minute bars for ``instrument`` in [start, end]."""
        rows = (
            await db.execute(
                select(
                    MinuteBarModel.timestamp,
                    MinuteBarModel.high,
                    MinuteBarModel.low,
                    MinuteBarModel.close,
                )
                .where(
                    MinuteBarModel.instrument == instrument,
                    MinuteBarModel.timestamp >= start,
                    MinuteBarModel.timestamp <= end,
                )
                .order_by(MinuteBarModel.timestamp)
                .limit(_BAR_LIMIT)
            )
        ).all()
        bars: list[tuple[datetime, float, float, float]] = []
        for ts, hi, lo, close in rows:
            fh, fl, fc = _as_float(hi), _as_float(lo), _as_float(close)
            uts = _ensure_utc(ts)
            if uts is None or fh is None or fl is None or fc is None:
                continue
            bars.append((uts, fh, fl, fc))
        return bars

    @staticmethod
    def _rejection_points(
        bars: list[tuple[datetime, float, float, float]],
        event_ts: datetime,
        event_price: float,
    ) -> float:
        """Max points the price moved away from ``event_price`` within 10 min."""
        window_end = event_ts + timedelta(minutes=10)
        best = 0.0
        for ts, hi, lo, _close in bars:
            if ts < event_ts or ts > window_end:
                continue
            dev = max(abs(hi - event_price), abs(lo - event_price))
            if dev > best:
                best = dev
        return best

    # ── liquidity ────────────────────────────────────────────────────────────
    async def _liquidity_lines(self, db, ctx: HistoryQueryContext) -> list[str]:
        spot = ctx.spot
        lo, hi = spot - _BAND_DOLLARS, spot + _BAND_DOLLARS
        today_start, today_end = self._today_window(ctx)
        prior_dates = self._prior_dates(ctx)
        prior_start = (
            _session_window(min(prior_dates))[0] if prior_dates else today_start
        )

        # Pool absorption + sweep events in-band over [prior_start, today_end].
        events = await self._band_flow_events(db, ctx.instrument, lo, hi, prior_start, today_end)
        # One minute-bar fetch spanning prior..today (+15min for sweep follow-through).
        bars = await self._fetch_minute_bars(
            db, ctx.instrument, prior_start, today_end + timedelta(minutes=15)
        )

        lines: list[str] = []
        today_line = self._liquidity_today_line(events, bars, today_start, today_end, lo, hi)
        if today_line:
            lines.append(today_line)
        prior_line = self._liquidity_prior_line(events, bars, prior_dates, today_start, ctx.k_sessions)
        if prior_line:
            lines.append(prior_line)
        sweep_line = self._liquidity_sweep_line(events, bars, today_start, today_end)
        if sweep_line:
            lines.append(sweep_line)
        reaction_line = await self._liquidity_reaction_line(db, ctx, lo, hi, prior_start, today_end)
        if reaction_line:
            lines.append(reaction_line)
        return lines

    async def _band_flow_events(
        self, db, instrument, lo, hi, start, end
    ) -> list[dict]:
        """Pooled absorption + sweep events in-band, each as a normalised dict."""
        out: list[dict] = []
        for model, kind in ((AbsorptionEventModel, "absorption"), (SweepEventModel, "sweep")):
            rows = (
                await db.execute(
                    select(model.timestamp, model.price_level, model.side)
                    .where(
                        model.instrument == instrument,
                        model.timestamp >= start,
                        model.timestamp <= end,
                        model.price_level >= lo,
                        model.price_level <= hi,
                    )
                    .order_by(model.timestamp)
                    .limit(_EVENT_LIMIT)
                )
            ).all()
            for ts, price, side in rows:
                fp = _as_float(price)
                uts = _ensure_utc(ts)
                if uts is None or fp is None:
                    continue
                out.append({"ts": uts, "price": fp, "side": side or "?", "kind": kind})
        out.sort(key=lambda e: e["ts"])
        return out

    def _liquidity_today_line(self, events, bars, today_start, today_end, lo, hi) -> str | None:
        today = [e for e in events if today_start <= e["ts"] < today_end]
        if not today:
            return None
        n = len(today)
        side = self._majority(e["side"] for e in today)
        rejected = 0
        dev_total = 0.0
        for e in today:
            dev = self._rejection_points(bars, e["ts"], e["price"])
            if dev >= _REJECTION_POINTS:
                rejected += 1
                dev_total += dev
        mean_pts = dev_total / rejected if rejected else 0.0
        return (
            f"ABSORPTION near {lo:.1f}-{hi:.1f}: today {n} events, defender={side}, "
            f"rejected<=10min {rejected}/{n} (mean {mean_pts:.1f}pt)"
        )

    def _liquidity_prior_line(self, events, bars, prior_dates, today_start, k) -> str | None:
        if not prior_dates:
            return None
        prior_set = set(prior_dates)
        dates_with_events: set[date] = set()
        dev_total = 0.0
        rejected = 0
        for e in events:
            if e["kind"] != "absorption":
                continue  # "absorbed in m/K" counts absorption only (§8.2b)
            if e["ts"] >= today_start:
                continue
            td = _trading_date(e["ts"])
            if td not in prior_set:
                continue
            dates_with_events.add(td)
            dev = self._rejection_points(bars, e["ts"], e["price"])
            if dev >= _REJECTION_POINTS:
                rejected += 1
                dev_total += dev
        m = len(dates_with_events)
        if m == 0:
            return None
        prior_mean = dev_total / rejected if rejected else 0.0
        return f"PRIOR {k} SESSIONS: this band absorbed in {m}/{k}; mean rejection {prior_mean:.1f}pt"

    def _liquidity_sweep_line(self, events, bars, today_start, today_end) -> str | None:
        sweeps = [e for e in events if e["kind"] == "sweep" and today_start <= e["ts"] < today_end]
        if not sweeps:
            return None
        sweep = sweeps[-1]  # latest
        ft = self._sweep_follow_through(bars, sweep)
        if ft is None:
            return None
        hhmm = sweep["ts"].astimezone(ET_TZ).strftime("%H:%M")
        return f"SWEEP: {hhmm} ET swept {sweep['price']:.1f} -> {ft:+.1f}pt/15min"

    @staticmethod
    def _sweep_follow_through(bars, sweep) -> float | None:
        """Signed 15-min displacement in the sweep's direction, from minute bars."""
        target = sweep["ts"] + timedelta(minutes=15)
        after = [b for b in bars if b[0] >= target]
        if not after:
            return None
        close_15 = after[0][3]
        move = close_15 - sweep["price"]
        # BUY sweep continues up (positive follow-through); SELL sweep continues down.
        return move if str(sweep["side"]).upper().startswith("B") else -move

    async def _liquidity_reaction_line(self, db, ctx, lo, hi, prior_start, today_end) -> str | None:
        rows = (
            await db.execute(
                select(
                    LevelReactionModel.tier,
                    LevelReactionModel.scenario,
                )
                .where(
                    LevelReactionModel.instrument == ctx.instrument,
                    LevelReactionModel.created_at >= prior_start,
                    LevelReactionModel.created_at <= today_end,
                    LevelReactionModel.price >= lo,
                    LevelReactionModel.price <= hi,
                )
                .limit(_REACTION_LIMIT)
            )
        ).all()
        if not rows:
            return None
        totals: dict[str, int] = defaultdict(int)
        holds: dict[str, int] = defaultdict(int)
        traps = 0
        for tier, scenario in rows:
            t = tier or "?"
            totals[t] += 1
            if scenario in _HELD_SCENARIOS:
                holds[t] += 1
            if scenario == _TRAP_SCENARIO:
                traps += 1
        return (
            f"LEVEL REACTIONS in band: tier A {holds['A']}/{totals['A']} held, "
            f"tier B {holds['B']}/{totals['B']} held, traps {traps}"
        )

    # ── large_trades ─────────────────────────────────────────────────────────
    async def _large_trades_lines(self, db, ctx: HistoryQueryContext) -> list[str]:
        today_start, today_end = self._today_window(ctx)
        prior_dates = self._prior_dates(ctx)
        prior_start = (
            _session_window(min(prior_dates))[0] if prior_dates else today_start
        )
        rows = (
            await db.execute(
                select(
                    LargeTradeFollowThroughModel.triggered_at,
                    LargeTradeFollowThroughModel.originating_trade_id,
                    LargeTradeFollowThroughModel.side,
                    LargeTradeFollowThroughModel.net_volume,
                    LargeTradeFollowThroughModel.window_end,
                )
                .where(
                    LargeTradeFollowThroughModel.instrument == ctx.instrument,
                    LargeTradeFollowThroughModel.triggered_at >= prior_start,
                    LargeTradeFollowThroughModel.triggered_at <= today_end,
                )
                .limit(_EVENT_LIMIT)
            )
        ).all()
        records = [
            {
                "triggered_at": _ensure_utc(triggered_at),
                "order_id": order_id,
                "side": side,
                "net": _as_float(net_volume),
                "we": _ensure_utc(window_end) or _ensure_utc(triggered_at),
            }
            for triggered_at, order_id, side, net_volume, window_end in rows
            if triggered_at is not None
        ]
        if not records:
            return []

        today_orders = self._collapse_meta_orders(
            [r for r in records if today_start <= r["triggered_at"] < today_end]
        )
        prior_orders = self._collapse_meta_orders(
            [r for r in records if r["triggered_at"] < today_start]
        )

        lines: list[str] = []
        if today_orders:
            n = len(today_orders)
            n_buy = sum(1 for o in today_orders if str(o["side"]).upper().startswith("B"))
            n_sell = n - n_buy
            hits = [o for o in today_orders if o["net"] is not None and o["net"] > 0]
            ft_rate = len(hits) / n if n else 0.0
            nets = [o["net"] for o in today_orders if o["net"] is not None]
            mean_net = sum(nets) / len(nets) if nets else 0.0
            lines.append(
                f"META-ORDERS today: {n} ({n_buy} buy / {n_sell} sell), "
                f"follow-through {ft_rate:.0%}, mean net {mean_net:+.0f}"
            )
        if prior_orders:
            pn = len(prior_orders)
            phits = [o for o in prior_orders if o["net"] is not None and o["net"] > 0]
            prior_ft = len(phits) / pn if pn else 0.0
            lines.append(
                f"PRIOR {ctx.k_sessions} SESSIONS: follow-through {prior_ft:.0%} ({pn} orders)"
            )
        return lines

    @staticmethod
    def _collapse_meta_orders(records) -> list[dict]:
        """One record per originating meta-order (latest window_end stage wins)."""
        by_order: dict[str, dict] = {}
        for r in records:
            key = r["order_id"] or str(r["triggered_at"])
            cur = by_order.get(key)
            if cur is None or r["we"] >= cur["we"]:
                by_order[key] = {"side": r["side"], "net": r["net"], "we": r["we"]}
        return list(by_order.values())

    # ── buysell_program ──────────────────────────────────────────────────────
    async def _buysell_lines(self, db, ctx: HistoryQueryContext) -> list[str]:
        today_start, today_end = self._today_window(ctx)
        prior_dates = self._prior_dates(ctx)
        prior_start = (
            _session_window(min(prior_dates))[0] if prior_dates else today_start
        )
        rows = (
            await db.execute(
                select(
                    ProgramDetectionModel.timestamp,
                    ProgramDetectionModel.regime,
                    ProgramDetectionModel.duration_seconds,
                )
                .where(
                    ProgramDetectionModel.instrument == ctx.instrument,
                    ProgramDetectionModel.timestamp >= prior_start,
                    ProgramDetectionModel.timestamp <= today_end,
                )
                .order_by(ProgramDetectionModel.timestamp)
                .limit(_EVENT_LIMIT)
            )
        ).all()
        detections = [
            {"ts": _ensure_utc(ts), "regime": regime or "?", "dur": _as_float(dur)}
            for ts, regime, dur in rows
            if ts is not None
        ]
        if not detections:
            return []
        today = [d for d in detections if today_start <= d["ts"] < today_end]
        prior = [d for d in detections if d["ts"] < today_start]

        lines: list[str] = []
        if today:
            n = len(today)
            regime_counts: dict[str, int] = defaultdict(int)
            dur_total = 0.0
            dur_n = 0
            for d in today:
                regime_counts[d["regime"]] += 1
                if d["dur"] is not None:
                    dur_total += d["dur"]
                    dur_n += 1
            dir_counts = ", ".join(
                f"{regime} x{cnt}" for regime, cnt in sorted(regime_counts.items())
            )
            dur = dur_total / dur_n if dur_n else 0.0
            faded = self._faded_count(today)
            lines.append(
                f"PROGRAMS today: {n} ({dir_counts}), mean duration {dur:.0f}s, "
                f"faded<=20min {faded}/{n}"
            )
            now = datetime.now(timezone.utc)
            elapsed_h = max(1.0, min(_SESSION_HOURS, (now - today_start).total_seconds() / 3600.0))
            per_hr = n / elapsed_h
            prior_per_hr = (
                (len(prior) / len(prior_dates) / _SESSION_HOURS) if prior_dates else 0.0
            )
            lines.append(
                f"RATE: {per_hr:.1f}/hr today vs {prior_per_hr:.1f}/hr prior "
                f"{ctx.k_sessions}-session mean"
            )
        return lines

    @staticmethod
    def _faded_count(detections: list[dict]) -> int:
        """Detections with an opposite-regime detection within 20 min after."""
        faded = 0
        for i, d in enumerate(detections):
            opposite = _OPPOSITE_REGIME.get(str(d["regime"]))
            if opposite is None:
                continue
            limit = d["ts"] + timedelta(minutes=20)
            for other in detections[i + 1:]:
                if other["ts"] > limit:
                    break
                if other["regime"] == opposite:
                    faded += 1
                    break
        return faded

    # ── options ──────────────────────────────────────────────────────────────
    async def _options_lines(self, db, ctx: HistoryQueryContext) -> list[str]:
        today_start, today_end = self._today_window(ctx)
        lines: list[str] = []

        hp_line = await self._hedging_line(db)
        if hp_line:
            lines.append(hp_line)
        uoa_line = await self._uoa_line(db, today_start, today_end)
        if uoa_line:
            lines.append(uoa_line)
        oi_line = await self._oi_shift_line(db, ctx)
        if oi_line:
            lines.append(oi_line)
        return lines

    async def _hedging_line(self, db) -> str | None:
        rows = (
            await db.execute(
                select(
                    HedgingPressureModel.score,
                    HedgingPressureModel.direction,
                    HedgingPressureModel.regime,
                )
                .order_by(HedgingPressureModel.timestamp.desc())
                .limit(3)
            )
        ).all()
        if len(rows) < 3:
            return None  # the template renders exactly 3 cycles or nothing
        # rows are newest-first; render the trajectory oldest -> newest with the
        # most-recent cycle's regime in the parenthetical.
        cycles = list(reversed(rows))
        regime = cycles[-1][2] or "?"
        parts = [f"{_as_float(s) or 0.0:+.2f}/{d or '?'}" for s, d, _r in cycles]
        return f"HEDGING PRESSURE last 3 cycles: {' -> '.join(parts)} ({regime})"

    async def _uoa_line(self, db, today_start, today_end) -> str | None:
        rows = (
            await db.execute(
                select(UOAEventModel.symbol, UOAEventModel.severity)
                .where(
                    UOAEventModel.ts >= today_start,
                    UOAEventModel.ts <= today_end,
                )
                .limit(_EVENT_LIMIT)
            )
        ).all()
        if not rows:
            return None
        counts: dict[str, int] = defaultdict(int)
        max_sev: dict[str, str] = {}
        for symbol, severity in rows:
            if not symbol:
                continue
            counts[symbol] += 1
            sev = severity or "LOW"
            if symbol not in max_sev or _SEVERITY_RANK.get(sev, 0) > _SEVERITY_RANK.get(max_sev[symbol], 0):
                max_sev[symbol] = sev
        if not counts:
            return None
        top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
        parts = [f"{sym} x{cnt} (max {max_sev[sym]})" for sym, cnt in top]
        return f"UOA recurrence today: {', '.join(parts)}"

    async def _oi_shift_line(self, db, ctx: HistoryQueryContext) -> str | None:
        spot = ctx.spot
        lo, hi = spot - _OI_BAND_DOLLARS, spot + _OI_BAND_DOLLARS
        # Latest observation_date on/before session_date, and the one before it.
        dates = (
            await db.execute(
                select(OiDailyModel.observation_date)
                .where(OiDailyModel.observation_date <= ctx.session_date)
                .group_by(OiDailyModel.observation_date)
                .order_by(OiDailyModel.observation_date.desc())
                .limit(2)
            )
        ).all()
        if len(dates) < 2:
            return None
        today_date, prior_date = dates[0][0], dates[1][0]
        today_oi = await self._oi_by_symbol(db, today_date, lo, hi)
        prior_oi = await self._oi_by_symbol(db, prior_date, lo, hi)
        if not today_oi or not prior_oi:
            return None
        call_shift = 0.0
        put_shift = 0.0
        for symbol, (opt_type, oi) in today_oi.items():
            if symbol not in prior_oi:
                continue
            delta = oi - prior_oi[symbol][1]
            if str(opt_type).upper().startswith("C"):
                call_shift += delta
            elif str(opt_type).upper().startswith("P"):
                put_shift += delta
        if call_shift == 0.0 and put_shift == 0.0:
            return None
        dominant = "call" if call_shift >= put_shift else "put"
        return (
            f"OI SHIFT d/d near spot: calls {call_shift:+,.0f}, puts {put_shift:+,.0f} "
            f"(fresh {dominant}-side positioning)"
        )

    async def _oi_by_symbol(self, db, obs_date, lo, hi) -> dict[str, tuple[str, float]]:
        rows = (
            await db.execute(
                select(
                    OiDailyModel.symbol,
                    OiDailyModel.option_type,
                    OiDailyModel.open_interest,
                )
                .where(
                    OiDailyModel.observation_date == obs_date,
                    OiDailyModel.strike >= lo,
                    OiDailyModel.strike <= hi,
                )
                .limit(_EVENT_LIMIT)
            )
        ).all()
        out: dict[str, tuple[str, float]] = {}
        for symbol, opt_type, oi in rows:
            foi = _as_float(oi)
            if not symbol or foi is None:
                continue
            out[symbol] = (opt_type or "?", foi)
        return out

    # ── misc ─────────────────────────────────────────────────────────────────
    @staticmethod
    def _majority(values) -> str:
        counts: dict[str, int] = defaultdict(int)
        for v in values:
            counts[str(v)] += 1
        if not counts:
            return "?"
        return max(counts.items(), key=lambda kv: (kv[1], kv[0]))[0]

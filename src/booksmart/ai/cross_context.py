"""Cross-market sibling-context block (WP7d — ES↔NQ, prompt-pack §10).

Each ES/NQ market brief gains a sibling-context section: the sibling product's
last price, session Δ%, and relative volume vs its own 20-day pace (all from
``minute_bars``), plus its latest ``booksmart_data.market_briefs`` headline. GC
carries no ``features.cross_context`` so this never runs for gold — the brief is
byte-identical (feature absent → zero output, golden-safe).

Every read goes through ``get_bd_session`` — SQL only, no cross-process RPC, no
shared memory — following the ``ai/specialists/history.py`` durable-history read
precedent (data-sprint Phase 8). Bulkhead doctrine (implementation plan
WP7d / A.5): this NEVER raises and NEVER blocks brief generation. A sibling
whose latest ``minute_bars`` are older than ``staleness_minutes`` (default 30)
renders the "unavailable" variant with the data block omitted; a sibling with no
data at all renders nothing.

The two prompt strings are copied VERBATIM from ``docs/prompt-pack.md`` §10
(guarded against the pack by ``tests/ai/test_cross_context.py``); the
single-brace ``{FIELDS}`` are runtime-filled by :func:`render_cross_context_block`.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta, timezone
from typing import Callable

from sqlalchemy import func, select

from ..core.booksmart_data import get_bd_session
from ..core.booksmart_data_models import MarketBriefModel
from ..core.market_hours import ET_TZ
from ..feeds.bars.repository import MinuteBarModel
from ..feeds.bars.series import SOURCE_HISTORY, SOURCE_LIVE

logger = logging.getLogger(__name__)

# Default sibling-freshness threshold (minutes) when the template omits
# ``cross_context.staleness_minutes`` (plan §WP7d / template schema default).
CROSS_CONTEXT_STALENESS_DEFAULT = 30

# Calendar-day lookback for the front-month resolve + rvol pace window (≥ 20
# trading sessions plus weekend/holiday slack).
_RVOL_LOOKBACK_DAYS = 30
# Prior trading sessions averaged for the "20-day pace at this time of day".
_PRIOR_SESSIONS = 20
# Defensive row bound on the single-instrument bar read (30d of 1-min bars).
_BAR_LIMIT = 60000

# Both tapes (#153). ``minute_bars`` pools the live tape and replayed history, and
# the right tape differs per consumer, so every read states its own. This one is
# descriptive: it reports what the sibling already did over a 30-day window, and a
# window that deep is mostly backfilled, so the live tape alone would resolve to a
# thin contract or to nothing at all.
_SIBLING_TAPES = (SOURCE_LIVE, SOURCE_HISTORY)

# ── Prompt strings — VERBATIM from docs/prompt-pack.md §10 ───────────────────
_DATA_PRESENT_TEMPLATE = (
    "CROSS-MARKET CONTEXT — {SIBLING_NAME} ({SIBLING_ROOT}), as of "
    "{SIBLING_ASOF_HHMM} ET ({SIBLING_AGE_MIN}m ago)\n"
    "- Price: {SIBLING_PRICE} ({SIBLING_SESSION_CHANGE_PCT}% this session)\n"
    "- Relative volume: {SIBLING_RVOL}x its 20-day pace at this time of day\n"
    "- Latest {SIBLING_ROOT} brief headline: \"{SIBLING_BRIEF_HEADLINE}\"\n"
    "\n"
    "Doctrine: {ROOT} and {SIBLING_ROOT} track the same US equity complex "
    "(correlation ≈0.9), so treat this as correlated context, not confirmation "
    "— agreement is the default and carries little information. **Divergence is "
    "the signal:** if one breaks a level the other refuses to confirm, or their "
    "session directions split, say so explicitly and weigh it in the thesis. "
    "Never import {SIBLING_ROOT} price levels, walls, or targets as {ROOT} "
    "levels — structure does not translate across contracts."
)

_UNAVAILABLE_TEMPLATE = (
    "CROSS-MARKET CONTEXT — {SIBLING_ROOT}: unavailable (last update "
    "{SIBLING_AGE_MIN}m ago; freshness threshold {STALENESS_MIN}m). Build the "
    "brief from {ROOT} evidence alone and do not infer anything from this absence."
)


# ── Small coercers (aiosqlite reads back naive datetimes / Decimal numerics) ──
def _ensure_utc(dt: datetime | None) -> datetime | None:
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _as_float(value) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _as_int(value) -> int | None:
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


# ── Session windowing (generalised from ai/specialists/history.py) ────────────
def _trading_date(ts: datetime, mh) -> date:
    """CME trading date owning UTC instant ``ts`` (session rolls at ``mh.open``)."""
    local = ts.astimezone(mh.tz)
    if local.time() >= mh.open:
        return local.date() + timedelta(days=1)
    return local.date()


def _session_open_instant(d: date, mh) -> datetime:
    """UTC open instant of the session for trading date ``d`` (prior day ``mh.open``)."""
    return datetime.combine(
        d - timedelta(days=1), mh.open, tzinfo=mh.tz
    ).astimezone(timezone.utc)


def _session_close_instant(d: date, mh) -> datetime:
    """UTC close instant of the session for trading date ``d`` (``mh.close`` on ``d``)."""
    return datetime.combine(d, mh.close, tzinfo=mh.tz).astimezone(timezone.utc)


def _prior_trading_dates(trading_date: date, mh, k: int) -> list[date]:
    """Up to ``k`` trading dates strictly before ``trading_date`` (skip wknd/holiday)."""
    holidays = set(mh.holidays)
    out: list[date] = []
    cursor = trading_date - timedelta(days=1)
    guard = 0
    while len(out) < k and guard < k + 40:
        if cursor.weekday() < 5 and cursor not in holidays:
            out.append(cursor)
        cursor -= timedelta(days=1)
        guard += 1
    return out


# ── DB reads (all via get_bd_session — SQL only) ─────────────────────────────
async def _read_sibling(session_factory, sibling_root: str, now: datetime):
    """Return ``(bars, headline)`` for the sibling, or ``None`` when it has no bars.

    ``bars`` is an ascending list of ``(ts, open, close, volume)`` for the liquid
    front-month contract (max summed volume) over the lookback window; ``headline``
    is the first non-empty line of the sibling's most recent ``market_briefs`` row
    (``None`` when there is none).
    """
    window_start = now - timedelta(days=_RVOL_LOOKBACK_DAYS)
    async with session_factory() as db:
        front = (
            await db.execute(
                select(MinuteBarModel.instrument)
                .where(
                    MinuteBarModel.instrument.like(f"{sibling_root}%"),
                    MinuteBarModel.timestamp >= window_start,
                    MinuteBarModel.timestamp <= now,
                    MinuteBarModel.source.in_(_SIBLING_TAPES),
                )
                .group_by(MinuteBarModel.instrument)
                .order_by(func.sum(MinuteBarModel.volume).desc())
                .limit(1)
            )
        ).scalar_one_or_none()
        if front is None:
            return None

        rows = (
            await db.execute(
                select(
                    MinuteBarModel.timestamp,
                    MinuteBarModel.open,
                    MinuteBarModel.close,
                    MinuteBarModel.volume,
                )
                .where(
                    MinuteBarModel.instrument == front,
                    MinuteBarModel.timestamp >= window_start,
                    MinuteBarModel.timestamp <= now,
                    MinuteBarModel.source.in_(_SIBLING_TAPES),
                )
                .order_by(MinuteBarModel.timestamp)
                .limit(_BAR_LIMIT)
            )
        ).all()
        bars: list[tuple[datetime, float, float, int]] = []
        for ts, o, c, v in rows:
            uts = _ensure_utc(ts)
            fo, fc, iv = _as_float(o), _as_float(c), _as_int(v)
            if uts is None or fo is None or fc is None or iv is None:
                continue
            bars.append((uts, fo, fc, iv))
        if not bars:
            return None

        headline = await _latest_headline(db, sibling_root)
    return bars, headline


async def _latest_headline(db, sibling_root: str) -> str | None:
    content = (
        await db.execute(
            select(MarketBriefModel.content)
            .where(MarketBriefModel.instrument == sibling_root)
            .order_by(
                MarketBriefModel.generated_at.desc(), MarketBriefModel.id.desc()
            )
            .limit(1)
        )
    ).scalar_one_or_none()
    if not content:
        return None
    for line in content.splitlines():
        stripped = line.strip()
        if stripped:
            return stripped
    return None


def _session_metrics(bars, sibling_spec, now: datetime):
    """Return ``(session_change_pct, rvol)`` for the fresh path, or ``None``.

    ``session_change_pct`` is (last close − session-open) / session-open × 100;
    ``rvol`` is today's cumulative session volume over the mean cumulative volume
    to the same elapsed-into-session point across up to 20 prior sessions.
    """
    mh = sibling_spec.market_hours
    if mh is None:
        return None
    trading_date = _trading_date(now, mh)
    session_open = _session_open_instant(trading_date, mh)
    today = [b for b in bars if session_open <= b[0] <= now]
    if not today:
        return None
    session_open_price = today[0][1]
    if not session_open_price:
        return None
    last_price = bars[-1][2]
    change_pct = (last_price - session_open_price) / session_open_price * 100.0
    today_cumvol = sum(b[3] for b in today)

    elapsed = now - session_open
    cumvols: list[float] = []
    for prior in _prior_trading_dates(trading_date, mh, _PRIOR_SESSIONS):
        prior_open = _session_open_instant(prior, mh)
        prior_close = _session_close_instant(prior, mh)
        session_bars = [b for b in bars if prior_open <= b[0] <= prior_close]
        if not session_bars:
            continue
        cutoff = prior_open + elapsed
        cumvols.append(sum(b[3] for b in session_bars if b[0] <= cutoff))
    if not cumvols:
        return None
    expected = sum(cumvols) / len(cumvols)
    if expected <= 0:
        return None
    return change_pct, today_cumvol / expected


async def render_cross_context_block(
    *,
    active_spec,
    sibling_spec,
    staleness_minutes: int = CROSS_CONTEXT_STALENESS_DEFAULT,
    now: datetime | None = None,
    session_factory: Callable = get_bd_session,
) -> str | None:
    """Render the sibling cross-market block, or ``None`` (never raises).

    * Fresh sibling bars (age ≤ ``staleness_minutes``) with a computable
      price/Δ%/rvol and a brief headline → the data-present variant.
    * Sibling bars present but stale → the unavailable variant (real age).
    * No sibling bars, an incomputable metric, a missing headline, or any error
      → ``None`` (the block is omitted; the brief proceeds on own evidence).
    """
    now = _ensure_utc(now) or datetime.now(timezone.utc)
    sibling_root = sibling_spec.root_symbol
    active_root = active_spec.root_symbol
    try:
        data = await _read_sibling(session_factory, sibling_root, now)
    except Exception:  # fail-open — cross-context never breaks the brief
        logger.debug("cross-context read failed (sibling=%s)", sibling_root, exc_info=True)
        return None
    if data is None:
        return None

    bars, headline = data
    latest_ts, latest_close = bars[-1][0], bars[-1][2]
    age_min = max(0, int((now - latest_ts).total_seconds() // 60))

    if age_min > staleness_minutes:
        return _UNAVAILABLE_TEMPLATE.format(
            SIBLING_ROOT=sibling_root,
            SIBLING_AGE_MIN=age_min,
            STALENESS_MIN=staleness_minutes,
            ROOT=active_root,
        )

    metrics = _session_metrics(bars, sibling_spec, now)
    if metrics is None or headline is None:
        return None
    change_pct, rvol = metrics

    return _DATA_PRESENT_TEMPLATE.format(
        SIBLING_NAME=sibling_spec.name,
        SIBLING_ROOT=sibling_root,
        SIBLING_ASOF_HHMM=latest_ts.astimezone(ET_TZ).strftime("%H:%M"),
        SIBLING_AGE_MIN=age_min,
        SIBLING_PRICE=f"{latest_close:.{sibling_spec.price_decimals}f}",
        SIBLING_SESSION_CHANGE_PCT=f"{change_pct:+.2f}",
        SIBLING_RVOL=f"{rvol:.2f}",
        SIBLING_BRIEF_HEADLINE=headline,
        ROOT=active_root,
    )


@dataclass(frozen=True)
class CrossContextBinding:
    """Resolved cross-context inputs, handed to the brief orchestrator.

    ``None`` on the orchestrator (GC, or any product whose profile omits
    ``features.cross_context``) keeps the brief path byte-identical; main.py
    builds one only when the profile enables the feature and the sibling is
    registered.
    """

    active_spec: object
    sibling_spec: object
    staleness_minutes: int = CROSS_CONTEXT_STALENESS_DEFAULT
    session_factory: Callable = field(default=get_bd_session)

    async def render(self, now: datetime | None = None) -> str | None:
        return await render_cross_context_block(
            active_spec=self.active_spec,
            sibling_spec=self.sibling_spec,
            staleness_minutes=self.staleness_minutes,
            now=now,
            session_factory=self.session_factory,
        )

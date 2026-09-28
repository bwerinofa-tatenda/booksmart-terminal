"""Historical hi/lo reference-level provider for the key-levels pipeline.

Rolls up persisted one-minute bars into four families of historical high/low
reference prices (session-group, daily, weekly, monthly) and hands them to the
clusterer as fusion candidates ``(tag, price)``.  The provider is a leaf
collaborator: it owns no hot path, caches its last result, and never raises —
any repository failure degrades to an empty candidate set (mirroring the
best-effort ethos of ``BarRepository``).

Tag encoding (see spec):
  session-group  sghi:NY:Wed0610 / sglo:LON:Mon0609   (fam, group, weekday+MMDD)
  daily          dhi:0610        / dlo:0610            (MMDD of trading date)
  weekly         whi:W2406       / wlo:W2406           (year-week)
  monthly        mhi:Jun         / mlo:Jun             (month abbrev)

Renderers and the reaction tracker match on the family prefix (the text before
the first ``:``), not the full dated string.
"""

from __future__ import annotations

import asyncio
import logging
from datetime import date, datetime, timedelta, timezone
from typing import TYPE_CHECKING

from ...core.market_hours import ET_TZ
from ...feeds.bars.series import SOURCE_HISTORY, SOURCE_LIVE
from ...killzones.scheduler import recent_trading_dates, session_group_window_utc
from ...products.registry import get_active_product, get_product_for_symbol
from .session_references import (
    LOAD_DAYS,
    READY_FALLBACK_S,
    MinuteRow,
    Ref,
    day_bounds,
    last_open_minute_before,
    live_references,
    phase_boundary,
)

if TYPE_CHECKING:
    from ...feeds.bars.repository import BarRepository
    from ...products.base import MarketHoursSpec
    from .config import HeatmapConfig

logger = logging.getLogger(__name__)

# Prior-session, prior-day, prior-week and prior-month extremes are by
# definition read out of windows that have already closed, which is what the
# history tape is for. Restricting these to live bars would silently drop the
# older half of every horizon and quietly move the canonical levels.
_LEVEL_TAPES = (SOURCE_LIVE, SOURCE_HISTORY)

_HI_FAMILIES = frozenset({"sghi", "dhi", "whi", "mhi"})
_LO_FAMILIES = frozenset({"sglo", "dlo", "wlo", "mlo"})
HILO_FAMILIES = _HI_FAMILIES | _LO_FAMILIES

# family -> horizon name (used by reaction-provenance to bucket the level)
_FAMILY_HORIZON: dict[str, str] = {
    "sghi": "session", "sglo": "session",
    "dhi": "daily", "dlo": "daily",
    "whi": "weekly", "wlo": "weekly",
    "mhi": "monthly", "mlo": "monthly",
}

_SESSION_GROUPS: tuple[str, ...] = ("ASIA", "LON", "NY")


def parse_hilo_tag(tag: str) -> tuple[str, str] | None:
    """Split a source tag into ``(family, detail)`` or ``None``.

    ``None`` when the tag carries no ``:`` or its family prefix is not a hi/lo
    family — i.e. it is an ordinary structure source (poc/vah/resting/…).
    """
    if ":" not in tag:
        return None
    fam, detail = tag.split(":", 1)
    if fam not in HILO_FAMILIES:
        return None
    return fam, detail


def hilo_horizon(fam: str) -> str | None:
    """Map a hi/lo family prefix to its horizon name, or ``None``."""
    return _FAMILY_HORIZON.get(fam)


def hilo_provenance(
    sources: list[str] | None, *, now: datetime | None = None
) -> tuple[str | None, float | None]:
    """Derive ``(horizon, level_age_days)`` from a level's source tags.

    Scans ``sources`` for the first hi/lo family tag and maps it to its horizon
    plus the age (in days) of the level's anchor date. ``(None, None)`` when no
    hi/lo tag is present (ordinary structure level) or the detail is unparseable
    — provenance is best-effort metadata, never a hard dependency.
    """
    for tag in sources or []:
        parsed = parse_hilo_tag(tag)
        if parsed is None:
            continue
        fam, detail = parsed
        horizon = _FAMILY_HORIZON.get(fam)
        age = _level_age_days(fam, detail, now=now)
        return horizon, age
    return None, None


def _level_age_days(
    fam: str, detail: str, *, now: datetime | None = None
) -> float | None:
    """Age in days of the anchor date encoded in a hi/lo tag detail.

    Resolves the most recent occurrence of the encoded date at/before ``now``.
    ``None`` when the detail cannot be parsed.
    """
    now_utc = _coerce_utc(now)
    today = now_utc.date()
    anchor = _anchor_date(fam, detail, today)
    if anchor is None:
        return None
    # Floor at 0: the weekly anchor (ISO week-end Sunday) can be future-dated for
    # the current week, which would otherwise emit a negative age into the
    # reaction-provenance/calibration store.
    return float(max(0, (today - anchor).days))


def _anchor_date(fam: str, detail: str, today: date) -> date | None:
    horizon = _FAMILY_HORIZON.get(fam)
    if horizon in ("session", "daily"):
        # session detail is GROUP:WeekdayMMDD; daily detail is MMDD.
        mmdd = detail.rsplit(":", 1)[-1][-4:]
        return _most_recent_mmdd(mmdd, today)
    if horizon == "weekly":
        # detail = "WYYWW" (ISO year-week of the week end).
        return _iso_week_end(detail, today)
    if horizon == "monthly":
        return _most_recent_month_first(detail, today)
    return None


def _most_recent_mmdd(mmdd: str, today: date) -> date | None:
    if len(mmdd) != 4 or not mmdd.isdigit():
        return None
    month, day = int(mmdd[:2]), int(mmdd[2:])
    for year in (today.year, today.year - 1):
        try:
            candidate = date(year, month, day)
        except ValueError:
            return None
        if candidate <= today:
            return candidate
    return None


def _iso_week_end(label: str, today: date) -> date | None:
    if len(label) != 5 or not label.startswith("W") or not label[1:].isdigit():
        return None
    yy, ww = int(label[1:3]), int(label[3:5])
    year = 2000 + yy
    try:
        # ISO weekday 7 = Sunday end of the trading week.
        return date.fromisocalendar(year, ww, 7)
    except ValueError:
        return None


def _most_recent_month_first(abbrev: str, today: date) -> date | None:
    try:
        month = datetime.strptime(abbrev, "%b").month
    except ValueError:
        return None
    year = today.year if month <= today.month else today.year - 1
    return date(year, month, 1)


def _coerce_utc(now: datetime | None) -> datetime:
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        return current.replace(tzinfo=timezone.utc)
    return current.astimezone(timezone.utc)


def _epoch(dt: datetime) -> int:
    return int(dt.timestamp())


def _bar_key_bounds(start: datetime, end: datetime) -> tuple[int, int]:
    """Inclusive bar-key epochs for the wall-clock span ``[start, end)``.

    A bar is keyed at the opening edge of the minute it covers and
    ``load_front_month_range`` is inclusive at both ends, so the newest bar wholly
    inside the span is the one keyed a minute before ``end``. Every window here is
    a session or killzone boundary, where one foreign minute at either edge is a
    high or a low from a different session, so the rule is stated once rather than
    re-derived per call site.
    """
    return _epoch(start), _epoch(end) - 60


def _product_root(instrument: str) -> str:
    """Derive the product root from a contract symbol via the product registry.

    Length-agnostic: strips the registered root prefix regardless of the
    month/year suffix length. Falls back to the raw symbol for an unknown
    root, so the ``LIKE '<root>%'`` filter still matches the recorded
    contracts.
    """
    try:
        return get_product_for_symbol(instrument).root_symbol
    except KeyError:
        return instrument


class HistoricalLevelProvider:
    """Build and cache historical hi/lo fusion candidates from minute bars."""

    def __init__(
        self,
        bar_repo: "BarRepository",
        instrument: str,
        config: "HeatmapConfig",
    ) -> None:
        self._repo = bar_repo
        self._instrument = instrument
        # Front-month is resolved per trading-date by VOLUME from minute_bars, so
        # the provider queries by ROOT ("GCQ6" -> "GC") not by the live contract:
        # the recorded liquid front month per date is the max-volume gold contract
        # that date, which is how production chose the active contract (bridge
        # front-month push), NOT the contract calendar (it rolls ~4 weeks early).
        self._root = _product_root(instrument)
        self._config = config
        self._cached: list[tuple[str, float]] = []
        self._coverage: dict[str, dict] = {}

    # ── public API ───────────────────────────────────────────────────────────

    def candidates(self) -> list[tuple[str, float]]:
        """Return the cached candidate list (empty before the first refresh).

        Returns the SAME list object between refreshes so the clusterer's
        identity-stable cache stays warm frame-to-frame.
        """
        return self._cached

    @property
    def coverage(self) -> dict[str, dict]:
        return self._coverage

    def repoint(self, instrument: str) -> None:
        """Re-point at a new instrument (contract roll); clears the cache."""
        self._instrument = instrument
        self._cached = []
        self._coverage = {}

    async def session_references(
        self, phase: tuple[date, bool], now: datetime
    ) -> list[Ref] | None:
        """FAILED_AUCTION's references for ``phase``, or None until the store is ready.

        The contract is read once on entry, so a roll during the awaits can't mix
        two contracts' bars (tasks/book1-route-a-plan-2026-09-27.md, D21 and D22).
        """
        instrument = self._instrument
        day, _ = phase
        boundary = phase_boundary(phase)
        hours = get_product_for_symbol(instrument).market_hours
        if now < boundary + timedelta(seconds=READY_FALLBACK_S):
            last = last_open_minute_before(hours, boundary)
            if last is not None:
                latest = await self._repo.latest_epoch(instrument, sources=_LEVEL_TAPES)
                if latest is None or latest < _epoch(last):
                    return None
        start_epoch, end_epoch = _bar_key_bounds(
            day_bounds(day - timedelta(days=LOAD_DAYS))[0], boundary
        )
        bars = await self._repo.load_range(
            instrument, start_epoch, end_epoch, sources=_LEVEL_TAPES
        )
        if not bars:
            # load_range returns [] on a database error, and an empty install
            # would abandon every tracked reference with no retry.
            return None
        rows = [
            MinuteRow(
                at=datetime.fromtimestamp(bar.epoch, tz=timezone.utc),
                instrument=instrument,
                open=bar.open,
                high=bar.high,
                low=bar.low,
                close=bar.close,
                volume=bar.volume,
                bid_volume=bar.bid_volume,
                ask_volume=bar.ask_volume,
            )
            for bar in bars
        ]
        return await asyncio.to_thread(
            live_references, day, instrument, rows, hours,
            pit=_product_root(instrument) == "GC",
        )

    async def refresh(self, mid: float) -> list[tuple[str, float]]:
        """Recompute and cache candidates + coverage; never raises."""
        try:
            candidates, coverage = await self.compute(mid)
        except Exception:
            logger.warning(
                "hilo.refresh_failed instrument=%s", self._instrument, exc_info=True
            )
            return self._cached
        self._cached = candidates
        self._coverage = coverage
        self._log_coverage(coverage)
        return candidates

    async def compute(
        self, mid: float, now: datetime | None = None
    ) -> tuple[list[tuple[str, float]], dict[str, dict]]:
        """Compute hi/lo candidates and per-horizon coverage metadata.

        Each horizon reduces its loaded bars to ``max(high)``/``min(low)``,
        encodes the family-tagged candidate, and clips to ``mid ±
        distance_clip_dollars`` (when the clip is enabled). Coverage flags a
        horizon whose loaded history is short of the requested lookback.
        """
        if not self._config.hilo_enabled:
            return [], {}

        now_utc = _coerce_utc(now)
        candidates: list[tuple[str, float]] = []
        coverage: dict[str, dict] = {}

        candidates += await self._session_candidates(now_utc, coverage)
        candidates += await self._daily_candidates(now_utc, coverage)
        candidates += await self._weekly_candidates(now_utc, coverage)
        candidates += await self._monthly_candidates(now_utc, coverage)

        clipped = self._clip(candidates, mid)
        return clipped, coverage

    # ── per-horizon builders ─────────────────────────────────────────────────

    async def _session_candidates(
        self, now_utc: datetime, coverage: dict[str, dict]
    ) -> list[tuple[str, float]]:
        days = max(1, self._config.hilo_session_days)
        dates = recent_trading_dates(days, now=now_utc)
        out: list[tuple[str, float]] = []
        covered_groups = 0
        for group in _SESSION_GROUPS:
            best_high: tuple[float, date] | None = None
            best_low: tuple[float, date] | None = None
            for d in dates:
                start, end = session_group_window_utc(group, d)
                bars = await self._repo.load_front_month_range(
                    self._root, *_bar_key_bounds(start, end), sources=_LEVEL_TAPES
                )
                if not bars:
                    continue
                hi = max(b.high for b in bars)
                lo = min(b.low for b in bars)
                if best_high is None or hi > best_high[0]:
                    best_high = (hi, d)
                if best_low is None or lo < best_low[0]:
                    best_low = (lo, d)
            if best_high is not None and best_low is not None:
                covered_groups += 1
                out.append((f"sghi:{group}:{_weekday_mmdd(best_high[1])}", best_high[0]))
                out.append((f"sglo:{group}:{_weekday_mmdd(best_low[1])}", best_low[0]))
        coverage["session"] = {
            "requested_days": days,
            "actual_dates": len(dates),
            "covered_groups": covered_groups,
            "short": covered_groups < len(_SESSION_GROUPS),
        }
        return out

    async def _daily_candidates(
        self, now_utc: datetime, coverage: dict[str, dict]
    ) -> list[tuple[str, float]]:
        days = max(1, self._config.hilo_daily_days)
        dates = recent_trading_dates(days, now=now_utc)
        out: list[tuple[str, float]] = []
        covered = 0
        for d in dates:
            start, end = _trading_date_window_utc(d)
            bars = await self._repo.load_front_month_range(
                self._root, *_bar_key_bounds(start, end), sources=_LEVEL_TAPES
            )
            if not bars:
                continue
            covered += 1
            mmdd = d.strftime("%m%d")
            out.append((f"dhi:{mmdd}", max(b.high for b in bars)))
            out.append((f"dlo:{mmdd}", min(b.low for b in bars)))
        coverage["daily"] = {
            "requested_days": days,
            "actual_days": covered,
            "short": covered < days,
        }
        return out

    async def _weekly_candidates(
        self, now_utc: datetime, coverage: dict[str, dict]
    ) -> list[tuple[str, float]]:
        weeks = max(1, self._config.hilo_weekly_weeks)
        out: list[tuple[str, float]] = []
        covered = 0
        # Anchor on the ET trading date so weeks align with the CME session
        # convention (week edges bracketed by ET session open/close, not UTC day).
        anchor = now_utc.astimezone(ET_TZ).date()
        for w in range(weeks):
            week_end = anchor - timedelta(days=7 * w)
            week_start = week_end - timedelta(days=6)
            # A week can span a contract roll, so resolve the front month per
            # trading date by volume and aggregate max(high)/min(low) across dates.
            agg = await self._aggregate_window(week_start, week_end)
            if agg is None:
                continue
            covered += 1
            iso_year, iso_week, _ = week_end.isocalendar()
            label = f"W{iso_year % 100:02d}{iso_week:02d}"
            hi, lo = agg
            out.append((f"whi:{label}", hi))
            out.append((f"wlo:{label}", lo))
        coverage["weekly"] = {
            "requested_weeks": weeks,
            "actual_weeks": covered,
            "short": covered < weeks,
        }
        return out

    async def _monthly_candidates(
        self, now_utc: datetime, coverage: dict[str, dict]
    ) -> list[tuple[str, float]]:
        months = max(1, self._config.hilo_monthly_months)
        out: list[tuple[str, float]] = []
        covered = 0
        # Anchor on the ET trading date so month edges align with the CME session
        # convention (first/last day bracketed by ET session open/close).
        anchor = now_utc.astimezone(ET_TZ).date().replace(day=1)
        for m in range(months):
            month_first = _shift_month(anchor, -m)
            month_last = _shift_month(month_first, 1) - timedelta(days=1)
            # A month can span a contract roll, so resolve the front month per
            # trading date by volume and aggregate max(high)/min(low) across dates.
            agg = await self._aggregate_window(month_first, month_last)
            if agg is None:
                continue
            covered += 1
            label = month_first.strftime("%b")
            hi, lo = agg
            out.append((f"mhi:{label}", hi))
            out.append((f"mlo:{label}", lo))
        coverage["monthly"] = {
            "requested_months": months,
            "actual_months": covered,
            "short": covered < months,
        }
        return out

    async def _aggregate_window(
        self, window_start: date, window_end: date
    ) -> tuple[float, float] | None:
        """Aggregate max(high)/min(low) over a multi-day window, per-date roll-aware.

        Iterates the CME trading dates inside ``[window_start, window_end]``,
        loads each date's volume-resolved front-month bars (so a window spanning a
        contract roll picks the pre-roll contract for early dates and the post-roll
        contract afterwards), and reduces the union. ``None`` when no date in the
        window returns bars — equivalent to today's whole-span "no bars" outcome.
        """
        best_high: float | None = None
        best_low: float | None = None
        for d in _window_trading_dates(window_start, window_end):
            start, end = _trading_date_window_utc(d)
            bars = await self._repo.load_front_month_range(
                self._root, *_bar_key_bounds(start, end), sources=_LEVEL_TAPES
            )
            if not bars:
                continue
            hi = max(b.high for b in bars)
            lo = min(b.low for b in bars)
            if best_high is None or hi > best_high:
                best_high = hi
            if best_low is None or lo < best_low:
                best_low = lo
        if best_high is None or best_low is None:
            return None
        return best_high, best_low

    # ── helpers ──────────────────────────────────────────────────────────────

    def _clip(
        self, candidates: list[tuple[str, float]], mid: float
    ) -> list[tuple[str, float]]:
        clip = self._config.distance_clip_dollars
        if clip <= 0:
            return candidates
        lower, upper = mid - clip, mid + clip
        return [(tag, price) for tag, price in candidates if lower <= price <= upper]

    def _log_coverage(self, coverage: dict[str, dict]) -> None:
        for horizon, meta in coverage.items():
            if not meta.get("short"):
                continue
            requested = next(
                (v for k, v in meta.items() if k.startswith("requested_")), "?"
            )
            actual = next((v for k, v in meta.items() if k.startswith("actual_")), "?")
            logger.warning(
                "hilo.coverage_short horizon=%s requested=%s actual=%s "
                "(level still emitted over available history)",
                horizon,
                requested,
                actual,
            )


def _weekday_mmdd(d: date) -> str:
    return f"{d.strftime('%a')}{d.strftime('%m%d')}"


def _window_trading_dates(window_start: date, window_end: date) -> list[date]:
    """CME trading dates in ``[window_start, window_end]`` (weekend/holiday-skipped).

    Reuses ``recent_trading_dates`` for consistency with the session/daily
    horizons. The helper's ``now`` is the END of ``window_end``'s ET session
    (``_trading_date_window_utc(window_end)[1]``, the 17:00 ET close on that
    date), and ``recent_trading_dates`` floors it to a plain ET CALENDAR date, so
    the floor lands on ``window_end``. The requested count covers every calendar
    day in the span, then dates earlier than ``window_start`` are filtered out.
    """
    if window_end < window_start:
        return []
    _, end_utc = _trading_date_window_utc(window_end)
    span_days = (window_end - window_start).days + 1
    dates = recent_trading_dates(span_days, now=end_utc)
    return [d for d in dates if d >= window_start]


def _trading_date_window_utc(
    d: date, market_hours: MarketHoursSpec | None = None
) -> tuple[datetime, datetime]:
    """UTC window for a single trading date's CME session.

    The CME session for trading date ``d`` opens 18:00 ET the prior calendar day
    and closes 17:00 ET on ``d`` (matching the ``_current_gc_session_open``
    convention). Derived DST-aware from ET wall time so the prior session's RTH
    afternoon and the next session's 18:00 ET open are both excluded; the end is
    exclusive of the 17:00 ET close. ``load_range`` returns whatever bars exist
    inside the span (gaps are fine).

    This is a wall-clock span, not a pair of bar keys. Turning it into keys is
    ``_bar_key_bounds``'s job, and the two must not both compensate.
    """
    mh = market_hours or get_active_product().market_hours
    open_et = datetime.combine(
        d - timedelta(days=1), mh.open, tzinfo=ET_TZ
    )
    close_et = datetime.combine(d, mh.close, tzinfo=ET_TZ)
    start = open_et.astimezone(timezone.utc)
    end = close_et.astimezone(timezone.utc)
    return start, end


def _shift_month(first_of_month: date, delta: int) -> date:
    month_index = first_of_month.year * 12 + (first_of_month.month - 1) + delta
    year, month = divmod(month_index, 12)
    return date(year, month + 1, 1)

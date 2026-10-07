"""Replay-based startup seeding for trade-driven indicators."""

from __future__ import annotations

import asyncio
import json
import logging
import time
from datetime import datetime, timedelta, timezone
from datetime import time as wall_time
from typing import Any, AsyncIterator

from sqlalchemy import and_, func, or_, select

from ..core import runtime_flags
from ..core.active_instrument import get_active_instrument
from ..core.models import (
    BboQuoteModel,
    ClustererCheckpointModel,
    DataCoverageModel,
    LargeTradeAlertModel,
    OptionsTradeModel,
    TradeModel,
    UOAAdvStateModel,
)
from ..core.types import Side, TradeEvent
from ..indicators.large_trades import LargeTradeAlert
from ..indicators.large_trades.study import RETENTION as PRINT_RETENTION
from ..killzones.scheduler import _is_dst_active
from ..options.feeds.config import parse_option_symbol, resolve_option_expiry_datetime
from ..options.uoa.types import OptionSide, OptionTrade, TradeSide
from ..products import get_active_product

logger = logging.getLogger(__name__)

_PAGE_SIZE = 10_000
_ABSORPTION_WINDOW = timedelta(minutes=60)
_CLUSTERER_MAX_AGE = timedelta(hours=9)
_TRADE_SOURCES = ("live", "backfill_vp")
# Fallback for a settings object that omits the field, which in practice means a
# test double. It must equal Settings.seed_delta_hours, and a test pins the two
# together, because the two do not otherwise fail when they drift apart.
_DEFAULT_SEED_DELTA_HOURS = 16


def _coerce_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _query_end_ts(end_ts: datetime, *, end_inclusive: bool) -> datetime:
    return end_ts if end_inclusive else end_ts - timedelta(microseconds=1)


def _within_window(
    ts: datetime,
    *,
    start_ts: datetime,
    end_ts: datetime,
    end_inclusive: bool,
) -> bool:
    ts_utc = _coerce_utc(ts)
    if end_inclusive:
        return start_ts <= ts_utc <= end_ts
    return start_ts <= ts_utc < end_ts


def _current_gc_session_open(now: datetime) -> datetime | None:
    now_utc = _coerce_utc(now)
    # Active product's hours (no longer GC-pinned); the 18:00 ET open is shared by
    # GC/ES/NQ so the session-open math below holds for all three.
    if not get_active_product().market_hours.is_open(now_utc):
        return None

    # Intentional: seed against the true 18:00 ET session open, not the
    # 21/22 UTC daily-reset cron boundary; no trades occur in the break.
    open_hour = 22 if _is_dst_active(now_utc) else 23
    session_open = datetime.combine(
        now_utc.date(),
        wall_time(open_hour, 0),
        tzinfo=timezone.utc,
    )
    if session_open > now_utc:
        session_open -= timedelta(days=1)
    return session_open


def _trade_side_from_db(value: Any) -> Side:
    if value in (1, "1", Side.BUY, "BUY"):
        return Side.BUY
    if value in (2, "2", Side.SELL, "SELL"):
        return Side.SELL
    return Side.SELL


def _option_trade_side_from_db(value: Any) -> TradeSide:
    if value in (1, "1", Side.BUY, "BUY"):
        return TradeSide.BUY
    if value in (2, "2", Side.SELL, "SELL"):
        return TradeSide.SELL
    return TradeSide.UNKNOWN


class ReplaySeeder:
    def __init__(self, session_factory, indicators_bundle, settings) -> None:
        self._session_factory = session_factory
        self._bundle = indicators_bundle
        self._settings = settings

    async def seed(self, now: datetime, boundary: datetime | None = None) -> dict[str, Any]:
        now_utc = _coerce_utc(now)
        futures_replay_end = min(now_utc, _coerce_utc(boundary)) if boundary is not None else now_utc
        started = time.perf_counter()
        baseline_tasks = set(asyncio.all_tasks())
        summary = {
            "delta_trades": 0,
            "svi_buckets": 0,
            "vp_summary": "skipped",
            "absorption_trades": 0,
            "uoa_trades": 0,
            # T6: rows the futures replay actually read, before any per-indicator
            # window narrows them. Returned rather than only logged so the caller
            # can publish it as a gauge: the 2026-08-06 05:23 and 08:07 seeds came
            # back empty on all three products and the only record was a log line
            # that has since aged out of retention.
            "replay_rows": 0,
            # T22: how many suites threw and were swallowed by ``_run_suite``.
            # This is what makes the pair above readable: ``replay_rows == 0``
            # with no failed suite is an empty tape, and the same zero with
            # failed suites is a seed that never reached the database. On the
            # 09:10:10Z auto-heal recovery all five died on
            # ``CannotConnectNowError`` and the summary was byte-identical to a
            # clean seed of an empty tape.
            "suites_failed": 0,
        }
        failed_suites: list[str] = []

        runtime_flags.set_seeding_active(True)
        logger.info(
            "seed.start now=%s futures_replay_end=%s",
            now_utc.isoformat(),
            futures_replay_end.isoformat(),
        )
        try:
            try:
                instrument = await self._resolve_instrument()
            except Exception:
                logger.warning("seed.instrument_resolve_failed", exc_info=True)
                instrument = None
            if instrument is None:
                logger.info("seed.trade_suites_skipped: instrument unavailable")
            else:
                trade_stats = await self._run_suite(
                    "trade_indicators",
                    self._seed_trade_indicators(futures_replay_end, instrument),
                    default={},
                    failed=failed_suites,
                )
                summary["delta_trades"] = int(trade_stats.get("delta_trades", 0))
                summary["svi_buckets"] = int(trade_stats.get("svi_buckets", 0))
                summary["vp_summary"] = str(trade_stats.get("vp_summary", "skipped"))
                summary["absorption_trades"] = int(trade_stats.get("absorption_trades", 0))
                summary["replay_rows"] = int(trade_stats.get("replay_rows", 0))
                if summary["replay_rows"] == 0:
                    # Scoped to the case where the query RAN and returned nothing.
                    # An unresolved instrument logs seed.trade_suites_skipped above
                    # and is a different fact with a different remedy, so it must
                    # not land on this key.
                    logger.warning(
                        "seed.no_trades_replayed instrument=%s replay_end=%s: every "
                        "trade-driven indicator starts cold this process",
                        instrument,
                        futures_replay_end.isoformat(),
                    )
                await self._run_suite(
                    "large_trades",
                    self._seed_large_trades(now_utc, instrument),
                    default=0,
                    failed=failed_suites,
                )
                await self._run_suite(
                    "clusterer",
                    self._seed_clusterer(now_utc, instrument),
                    default=0,
                    failed=failed_suites,
                )

            await self._run_suite(
                "options_oi",
                self._seed_options_oi(now_utc),
                default=0,
                failed=failed_suites,
            )
            summary["uoa_trades"] = await self._run_suite(
                "uoa",
                self._seed_uoa(now_utc),
                default=0,
                failed=failed_suites,
            )
        finally:
            try:
                await self._drain_seed_tasks(baseline_tasks)
            finally:
                runtime_flags.set_seeding_active(False)

        summary["suites_failed"] = len(failed_suites)
        elapsed = time.perf_counter() - started
        logger.info(
            "seed.complete duration_seconds=%.3f suites_failed=%d",
            elapsed,
            len(failed_suites),
        )
        if failed_suites:
            logger.warning(
                "seed.incomplete suites=%s: these indicators start cold this process",
                ",".join(failed_suites),
            )
        logger.info(
            "Seeded: delta 8h/%d trades, svi %d buckets, vp %s, absorption 60m, "
            "uoa %d trades",
            summary["delta_trades"],
            summary["svi_buckets"],
            summary["vp_summary"],
            summary["uoa_trades"],
        )
        return summary

    async def _drain_seed_tasks(self, baseline_tasks: set[asyncio.Task[Any]]) -> None:
        current_task = asyncio.current_task()
        pending: list[asyncio.Task[Any]] = []
        for _ in range(5):
            pending = [
                task
                for task in asyncio.all_tasks()
                if task is not current_task and task not in baseline_tasks and not task.done()
            ]
            if not pending:
                return
            await asyncio.sleep(0)
        logger.debug("seed.pending_async_tasks_remaining count=%d", len(pending))

    async def _run_suite(self, suite: str, operation, *, default, failed: list[str]):
        started = time.perf_counter()
        try:
            result = await operation
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.warning("seed.%s_failed", suite, exc_info=True)
            # T22/T6: the swallow keeps one dead suite from costing the others,
            # but a caller that is never told cannot tell a seed that queried and
            # found nothing from one that never reached the database. The name
            # goes back to ``seed`` so the summary, the completion log and the
            # gauge can all say which it was.
            failed.append(suite)
            return default
        logger.info(
            "seed.%s_complete duration_seconds=%.3f",
            suite,
            time.perf_counter() - started,
        )
        return result

    async def _seed_trade_indicators(self, now: datetime, instrument: str) -> dict[str, Any]:
        delta = getattr(self._bundle, "delta", None)
        volume_profile = getattr(self._bundle, "volume_profile", None)
        svi = getattr(self._bundle, "svi", None)
        absorption = getattr(self._bundle, "absorption", None)

        delta_start = now - timedelta(
            hours=int(getattr(self._settings, "seed_delta_hours", _DEFAULT_SEED_DELTA_HOURS))
        )
        absorption_start = now - _ABSORPTION_WINDOW
        session_open = _current_gc_session_open(now)
        svi_cutoff = await self._compute_svi_cutoff(
            instrument,
            delta_start,
            now,
            end_inclusive=False,
        )
        replay_start = min(delta_start, session_open) if session_open is not None else delta_start

        stats = {
            "delta_trades": 0,
            "absorption_trades": 0,
            "vp_trades": 0,
            "vp_summary": "session" if session_open is not None else "skipped",
            "svi_trades": 0,
            "svi_buckets": 0,
            # Counted before any of the per-indicator windows below, so a zero
            # here means the query itself came back empty (T6) rather than the
            # tape arriving outside one indicator's cutoff.
            "replay_rows": 0,
        }
        session_cvd = 0

        async for row in self._iter_trade_rows(
            instrument=instrument,
            start_ts=replay_start,
            end_ts=now,
            end_inclusive=False,
        ):
            event = TradeEvent(
                instrument=row.instrument,
                exchange_timestamp=_coerce_utc(row.ts),
                price=float(row.price),
                volume=int(row.volume),
                side=_trade_side_from_db(row.side),
                trade_id=str(row.trade_id),
            )
            ts = event.exchange_timestamp
            stats["replay_rows"] += 1

            if absorption is not None and ts >= absorption_start:
                await absorption.on_trade(event)
                stats["absorption_trades"] += 1

            if delta is not None and ts >= delta_start:
                await delta.on_trade(event)
                stats["delta_trades"] += 1

            if delta is not None and session_open is not None and ts >= session_open:
                session_cvd += event.volume if event.side == Side.BUY else -event.volume

            if volume_profile is not None and session_open is not None and ts >= session_open:
                volume_profile.on_trade(event)
                stats["vp_trades"] += 1

            if svi is not None and svi_cutoff is not None and ts >= svi_cutoff:
                await svi.on_trade(event)
                stats["svi_trades"] += 1

        # The replay feeds the tracker from the delta window's start, which is
        # not the session's open, so its running day total covers another span.
        if delta is not None and session_open is not None:
            delta.seed_full_session_cvd(session_cvd)

        if svi is not None:
            state = await svi.get_current_state(instrument)
            stats["svi_buckets"] = int(state.get("buckets_completed", 0))

        logger.info(
            "seed.trade_stats instrument=%s replay_rows=%d delta_trades=%d "
            "absorption_trades=%d vp_trades=%d svi_trades=%d svi_buckets=%d "
            "replay_start=%s",
            instrument,
            stats["replay_rows"],
            stats["delta_trades"],
            stats["absorption_trades"],
            stats["vp_trades"],
            stats["svi_trades"],
            stats["svi_buckets"],
            replay_start.isoformat(),
        )
        return stats

    async def reseed_svi(self, now: datetime) -> int:
        """Re-warm the SVI tracker after the daily session reset.

        ``reset_session()`` zeroes ``_total_buckets_completed``, and the gate that
        defers the specialist wants ``warm_up_buckets`` buckets back — 20 x
        ``bucket_volume`` contracts, i.e. 10k on GC, 30k on NQ, 80k on ES. ES
        closes 1-2 buckets/hour overnight, so without this the reset leaves it
        warm-up gated from the 18:00 ET reopen through most of the European
        session on a perfect feed. Replaying the tape the reset just discarded
        restores the warm-up at once.

        This is not new behaviour: it is the same volume-anchored replay startup
        already runs (``_seed_trade_indicators``), which deliberately reaches back
        across a session boundary for SVI — only the volume profile is gated on
        the session open. The daily reset was simply missing the call.

        SVI alone is touched. Delta, absorption and the volume profile were not
        reset and would double-count.
        """
        svi = getattr(self._bundle, "svi", None)
        if svi is None:
            return 0

        now_utc = _coerce_utc(now)
        instrument = await self._resolve_instrument()
        if instrument is None:
            logger.warning("svi_reseed.skipped reason=instrument_unavailable")
            return 0

        lookback_hours = int(
            getattr(self._settings, "seed_delta_hours", _DEFAULT_SEED_DELTA_HOURS)
        )
        cutoff = await self._compute_svi_cutoff(
            instrument,
            now_utc - timedelta(hours=lookback_hours),
            now_utc,
            end_inclusive=False,
        )
        if cutoff is None:
            logger.warning(
                "svi_reseed.no_tape instrument=%s lookback_hours=%d",
                instrument,
                lookback_hours,
            )
            return 0

        # The indicator output handlers and the delta tracker read SEEDING_ACTIVE
        # directly; without it this replay would broadcast and persist every
        # bucket close as though it had just happened live.
        runtime_flags.set_seeding_active(True)
        trades = 0
        try:
            async for row in self._iter_trade_rows(
                instrument=instrument,
                start_ts=cutoff,
                end_ts=now_utc,
                end_inclusive=False,
            ):
                await svi.on_trade(
                    TradeEvent(
                        instrument=row.instrument,
                        exchange_timestamp=_coerce_utc(row.ts),
                        price=float(row.price),
                        volume=int(row.volume),
                        side=_trade_side_from_db(row.side),
                        trade_id=str(row.trade_id),
                    )
                )
                trades += 1
        finally:
            runtime_flags.set_seeding_active(False)

        state = await svi.get_current_state(instrument)
        buckets = int(state.get("buckets_completed", 0))
        logger.info(
            "svi_reseed.complete instrument=%s trades=%d buckets=%d cutoff=%s",
            instrument,
            trades,
            buckets,
            cutoff.isoformat(),
        )
        return buckets

    async def _seed_large_trades(self, now: datetime, instrument: str) -> int:
        tracker = getattr(self._bundle, "large_trades", None)
        if tracker is None:
            logger.info("seed.large_trades_skipped: dependency unavailable")
            return 0

        def to_alert(row: LargeTradeAlertModel) -> LargeTradeAlert:
            return LargeTradeAlert(
                instrument=row.instrument,
                alert_timestamp=_coerce_utc(row.ts),
                threshold_contracts=int(row.threshold_contracts or 0),
                trade_volume=int(row.trade_volume or 0),
                side=_trade_side_from_db(row.side),
                price=float(row.price),
                trade_id=str(row.trade_id),
            )

        async with self._session_factory() as session:
            result = await session.execute(
                select(LargeTradeAlertModel)
                .where(LargeTradeAlertModel.instrument == instrument)
                .order_by(LargeTradeAlertModel.ts.desc())
                .limit(10)
            )
            rows = list(result.scalars().all())
            result = await session.execute(
                select(LargeTradeAlertModel)
                .where(LargeTradeAlertModel.instrument == instrument)
                .where(LargeTradeAlertModel.ts > now - PRINT_RETENTION)
                .order_by(LargeTradeAlertModel.ts)
            )
            day_rows = list(result.scalars().all())

        alerts = [to_alert(row) for row in reversed(rows)]
        tracker.seed_recent_alerts(alerts)
        tracker.seed_prints([to_alert(row) for row in day_rows])
        logger.info(
            "seed.large_trades_restored instrument=%s alerts=%d prints=%d",
            instrument,
            len(alerts),
            len(day_rows),
        )
        return len(alerts)

    async def _seed_clusterer(self, now: datetime, instrument: str) -> int:
        heatmap = getattr(self._bundle, "heatmap", None)
        clusterer = getattr(heatmap, "_clusterer", None) if heatmap is not None else None
        if clusterer is None:
            clusterer = getattr(self._bundle, "clusterer", None)
        if clusterer is None:
            logger.info("seed.clusterer_skipped: dependency unavailable")
            return 0

        cutoff = now - _CLUSTERER_MAX_AGE
        async with self._session_factory() as session:
            result = await session.execute(
                select(ClustererCheckpointModel)
                .where(
                    ClustererCheckpointModel.instrument == instrument,
                    ClustererCheckpointModel.ts >= cutoff,
                )
                .order_by(ClustererCheckpointModel.ts.desc())
                .limit(1)
            )
            row = result.scalar_one_or_none()

        if row is None:
            logger.info("seed.clusterer_skipped: no recent checkpoint instrument=%s", instrument)
            return 0

        checkpoints = row.checkpoints
        if isinstance(checkpoints, str):
            checkpoints = json.loads(checkpoints)
        clusterer.restore_checkpoints(checkpoints or [])
        restored = len(checkpoints or [])
        logger.info(
            "seed.clusterer_restored instrument=%s checkpoints=%d ts=%s",
            instrument,
            restored,
            _coerce_utc(row.ts).isoformat(),
        )
        return restored

    async def _seed_options_oi(self, now: datetime) -> int:
        options_engine = getattr(self._bundle, "options_engine", None)
        if options_engine is None:
            logger.info("seed.options_oi_skipped: dependency unavailable")
            return 0
        return int(await options_engine.seed_oi_baseline(now))

    async def _seed_uoa(self, now: datetime) -> int:
        adv_fetcher = getattr(self._bundle, "adv_fetcher", None)
        uoa_detector = getattr(self._bundle, "uoa_detector", None)
        if adv_fetcher is None or uoa_detector is None:
            logger.info("seed.uoa_skipped: dependency unavailable")
            return 0

        async with self._session_factory() as session:
            dates_result = await session.execute(
                select(UOAAdvStateModel.trade_date)
                .distinct()
                .order_by(UOAAdvStateModel.trade_date.desc())
                .limit(5)
            )
            trade_dates = [row[0] for row in dates_result.all() if row[0] is not None]

            adv_rows: list[dict[str, Any]] = []
            if trade_dates:
                adv_result = await session.execute(
                    select(UOAAdvStateModel)
                    .where(UOAAdvStateModel.trade_date.in_(trade_dates))
                    .order_by(UOAAdvStateModel.trade_date, UOAAdvStateModel.symbol)
                )
                adv_rows = [
                    {
                        "symbol": row.symbol,
                        "trade_date": row.trade_date,
                        "session_volume": int(row.session_volume or 0),
                        "session_premium": float(row.session_premium or 0.0),
                    }
                    for row in adv_result.scalars().all()
                ]

            trade_rows: list[OptionsTradeModel] = []
            session_open = _current_gc_session_open(now)
            if session_open is not None:
                trades_result = await session.execute(
                    select(OptionsTradeModel)
                    .where(
                        OptionsTradeModel.ts >= session_open,
                        OptionsTradeModel.ts <= now,
                    )
                    .order_by(OptionsTradeModel.ts, OptionsTradeModel.trade_id)
                )
                trade_rows = list(trades_result.scalars().all())

        adv_fetcher.restore_state(adv_rows)

        replayed = 0
        default_underlying = getattr(
            getattr(getattr(self._bundle, "options_engine", None), "config", None),
            "symbol",
            "",
        )
        # Council #3: parse persisted option prints with the ACTIVE product's
        # option grammar and stamp its contract multiplier, not GC's OG parser /
        # 100. GC injects ``GCOptionSymbology`` (parse/expiry delegate to the same
        # module functions) + multiplier 100, so the GC replay stays byte-identical.
        symbology = getattr(self._bundle, "uoa_symbology", None)
        parse = symbology.parse if symbology is not None else parse_option_symbol
        resolve_expiry = getattr(
            symbology, "resolve_expiry_datetime", None
        ) or resolve_option_expiry_datetime
        contract_multiplier = int(getattr(self._bundle, "uoa_contract_multiplier", 100))
        for row in trade_rows:
            parsed = parse(str(row.symbol))
            if not parsed:
                continue
            # Exact expiry (weeklies use their nth-week weekday, monthlies the
            # third-Friday rule) so the replayed DTE matches the live path.
            expiry = resolve_expiry(str(row.symbol), parsed, as_of=now.date())
            option_trade = OptionTrade(
                timestamp=_coerce_utc(row.ts),
                symbol=str(row.symbol),
                underlying=str(row.underlying or default_underlying),
                strike=float(parsed["strike"]),
                expiry=expiry,
                option_type=(
                    OptionSide.CALL if parsed["option_type"] == "CALL" else OptionSide.PUT
                ),
                price=float(row.price),
                size=int(row.volume),
                exchange=str(row.exchange or ""),
                aggressor=_option_trade_side_from_db(row.aggressor),
                contract_multiplier=contract_multiplier,
            )
            uoa_detector.process_trade(option_trade)
            replayed += 1

        logger.info("seed.uoa_replayed trades=%d adv_rows=%d", replayed, len(adv_rows))
        return replayed

    async def _compute_svi_cutoff(
        self,
        instrument: str,
        start_ts: datetime,
        end_ts: datetime,
        *,
        end_inclusive: bool = True,
    ) -> datetime | None:
        svi = getattr(self._bundle, "svi", None)
        if svi is None:
            return None

        target_volume = int(svi.config.warm_up_buckets * svi.config.bucket_volume)
        running_volume = func.sum(TradeModel.volume).over(
            order_by=(TradeModel.ts.desc(), TradeModel.trade_id.desc())
        )
        query_end_ts = _query_end_ts(end_ts, end_inclusive=end_inclusive)

        async with self._session_factory() as session:
            ranked = (
                select(
                    TradeModel.ts.label("ts"),
                    TradeModel.trade_id.label("trade_id"),
                    running_volume.label("running_volume"),
                )
                .where(
                    TradeModel.instrument == instrument,
                    TradeModel.source.in_(_TRADE_SOURCES),
                    TradeModel.ts >= start_ts,
                    TradeModel.ts <= query_end_ts,
                )
                .subquery()
            )
            cutoff_result = await session.execute(
                select(ranked.c.ts)
                .where(ranked.c.running_volume >= target_volume)
                .order_by(ranked.c.ts.asc(), ranked.c.trade_id.asc())
                .limit(1)
            )
            cutoff = cutoff_result.scalar_one_or_none()
            if cutoff is not None:
                return _coerce_utc(cutoff)

            earliest_result = await session.execute(
                select(TradeModel.ts)
                .where(
                    TradeModel.instrument == instrument,
                    TradeModel.source.in_(_TRADE_SOURCES),
                    TradeModel.ts >= start_ts,
                    TradeModel.ts <= query_end_ts,
                )
                .order_by(TradeModel.ts.asc(), TradeModel.trade_id.asc())
                .limit(1)
            )
            earliest = earliest_result.scalar_one_or_none()
        return _coerce_utc(earliest) if earliest is not None else None

    async def _has_full_coverage(
        self,
        *,
        data_type: str,
        instrument: str,
        start_ts: datetime,
        end_ts: datetime,
        source: str | None = None,
    ) -> bool:
        intervals = await self._load_coverage_intervals(
            data_type=data_type,
            instrument=instrument,
            start_ts=start_ts,
            end_ts=end_ts,
            source=source,
        )
        cursor = start_ts
        for interval_start, interval_end in intervals:
            if interval_start > cursor:
                return False
            cursor = max(cursor, interval_end)
            if cursor >= end_ts:
                return True
        return cursor >= end_ts

    async def _load_coverage_intervals(
        self,
        *,
        data_type: str,
        instrument: str,
        start_ts: datetime,
        end_ts: datetime,
        source: str | None = None,
    ) -> list[tuple[datetime, datetime]]:
        async with self._session_factory() as session:
            conditions = [
                DataCoverageModel.data_type == data_type,
                DataCoverageModel.instrument == instrument,
                DataCoverageModel.start_ts < end_ts,
                DataCoverageModel.end_ts > start_ts,
            ]
            if source is not None:
                conditions.append(DataCoverageModel.source == source)
            result = await session.execute(
                select(DataCoverageModel.start_ts, DataCoverageModel.end_ts)
                .where(*conditions)
                .order_by(DataCoverageModel.start_ts, DataCoverageModel.end_ts)
            )
            intervals = [
                (_coerce_utc(row[0]), _coerce_utc(row[1]))
                for row in result.all()
                if row[0] is not None and row[1] is not None and row[1] > row[0]
            ]
        return self._merge_intervals(intervals)

    @staticmethod
    def _merge_intervals(
        intervals: list[tuple[datetime, datetime]],
    ) -> list[tuple[datetime, datetime]]:
        if not intervals:
            return []
        merged: list[tuple[datetime, datetime]] = [intervals[0]]
        for start_ts, end_ts in intervals[1:]:
            current_start, current_end = merged[-1]
            if start_ts <= current_end:
                merged[-1] = (current_start, max(current_end, end_ts))
            else:
                merged.append((start_ts, end_ts))
        return merged

    async def _load_bbo_rows(
        self,
        *,
        instrument: str,
        start_ts: datetime,
        end_ts: datetime,
        end_inclusive: bool = True,
    ) -> list[BboQuoteModel]:
        query_end_ts = _query_end_ts(end_ts, end_inclusive=end_inclusive)
        async with self._session_factory() as session:
            result = await session.execute(
                select(BboQuoteModel)
                .where(
                    BboQuoteModel.instrument == instrument,
                    BboQuoteModel.ts >= start_ts,
                    BboQuoteModel.ts <= query_end_ts,
                )
                .order_by(BboQuoteModel.ts)
            )
            return [
                row
                for row in result.scalars().all()
                if _within_window(
                    row.ts,
                    start_ts=start_ts,
                    end_ts=end_ts,
                    end_inclusive=end_inclusive,
                )
            ]

    async def _iter_trade_rows(
        self,
        *,
        instrument: str,
        start_ts: datetime,
        end_ts: datetime,
        end_inclusive: bool = True,
    ) -> AsyncIterator[TradeModel]:
        query_end_ts = _query_end_ts(end_ts, end_inclusive=end_inclusive)
        async with self._session_factory() as session:
            last_ts: datetime | None = None
            last_trade_id: str | None = None
            while True:
                conditions = [
                    TradeModel.instrument == instrument,
                    TradeModel.source.in_(_TRADE_SOURCES),
                    TradeModel.ts >= start_ts,
                    TradeModel.ts <= query_end_ts,
                ]
                if last_ts is not None and last_trade_id is not None:
                    conditions.append(
                        or_(
                            TradeModel.ts > last_ts,
                            and_(
                                TradeModel.ts == last_ts,
                                TradeModel.trade_id > last_trade_id,
                            ),
                        )
                    )
                result = await session.execute(
                    select(TradeModel)
                    .where(*conditions)
                    .order_by(TradeModel.ts, TradeModel.trade_id)
                    .limit(_PAGE_SIZE)
                )
                rows = list(result.scalars().all())
                if not rows:
                    return
                for row in rows:
                    if not _within_window(
                        row.ts,
                        start_ts=start_ts,
                        end_ts=end_ts,
                        end_inclusive=end_inclusive,
                    ):
                        continue
                    yield row
                if len(rows) < _PAGE_SIZE:
                    return
                last_ts = _coerce_utc(rows[-1].ts)
                last_trade_id = str(rows[-1].trade_id)

    async def _resolve_instrument(self) -> str | None:
        configured = getattr(self._settings, "active_instrument", "") or ""
        active_instrument = configured
        if not active_instrument:
            try:
                active_instrument = get_active_instrument()
            except Exception:
                active_instrument = ""

        if active_instrument:
            symbol, _, _exchange = active_instrument.partition(":")
            return symbol or None

        async with self._session_factory() as session:
            result = await session.execute(
                select(TradeModel.instrument)
                .where(TradeModel.source.in_(_TRADE_SOURCES))
                .order_by(TradeModel.ts.desc())
                .limit(1)
            )
            symbol = result.scalar_one_or_none()
        return str(symbol) if symbol else None

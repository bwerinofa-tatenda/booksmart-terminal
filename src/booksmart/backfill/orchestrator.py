"""Gap detection and startup backfill orchestration."""

from __future__ import annotations

import asyncio
import logging
import os
import time
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import func, select

from ..core.active_instrument import get_active_instrument
from ..core.models import DailyBarModel, DataCoverageModel, TradeModel
from ..feeds.bars.repository import MinuteBarModel
from ..feeds.bars.series import SOURCE_HISTORY, Bar
from ..feeds.historical import HistoricalBar, HistoricalBarFetcher
from ..products.registry import get_active_product, get_product_for_symbol

logger = logging.getLogger(__name__)

_BACKFILL_CHUNK_HOURS = 24
_BRIDGE_COMMAND_PACE_SECONDS = 1.0
_CHUNK_RETRY_DELAY_SECONDS = 5.0
_DAILY_BAR_LOOKBACK_DAYS = 30
_DEFAULT_FETCH_TIMEOUT_SECONDS = 90.0
_BUY_SIDE = 1
_SELL_SIDE = 2
_MINUTE_SLIVER_SECONDS = 120.0

# T24 Layer 1, ruled D231: a trade range counts as covered when its prints are
# CONTIGUOUS, not when at least one of them exists. Two consecutive prints at
# most this far apart are one covered stretch. Measured over 7 days on the ES,
# GC and NQ front months: every gap down to 9.32 minutes is shared by all three
# products in the same second, which is a feed loss rather than market quiet,
# and the largest product-specific quiet spell in the sample is 1.90 minutes.
# The band between the two is empty, so the constant sits in dead space and the
# choice is insensitive to where in the band it lands. It is calibrated on the
# least liquid product, which is why one value is safe for all three.
_TRADE_COVERAGE_TOLERANCE = timedelta(minutes=5)

# Resolution, not tuning: `_vp_bars_to_trade_rows` emits one timestamp per
# minute bar, so nothing can be synthesised for a shorter fragment. Without the
# floor an arithmetic sliver at a window boundary would mark a chunk uncovered
# on every run and re-fetch the whole tape forever, which is the login storm the
# skip exists to prevent (T4, T19).
_MIN_REPAIR_FRAGMENT = timedelta(minutes=1)

# Markers at or after this instant count as present only when a `source='history'`
# row exists for them; earlier markers count whatever their source. Every research
# harness reads `where source = 'history'`, so a source-blind presence check let a
# session the live feed had covered skip its history replay and stay invisible to
# the studies for good. The boundary is the first holdout day both trader-manual
# pre-registrations declare, which keeps every already-published study window
# exactly as it was measured.
_HISTORY_SOURCE_CUTOVER = datetime(2026, 8, 5, tzinfo=timezone.utc)


@dataclass(frozen=True)
class Gap:
    data_type: str
    instrument: str
    exchange: str
    start_ts: datetime
    end_ts: datetime

    @property
    def duration(self) -> timedelta:
        return self.end_ts - self.start_ts


@dataclass
class BackfillStats:
    gaps_found: int = 0
    chunks_fetched: int = 0
    chunks_failed: int = 0
    chunks_skipped_live: int = 0
    duration_seconds: float = 0.0
    synthetic_trades_written: int = 0
    minute_bars_written: int = 0
    daily_bars_written: int = 0


class BackfillOrchestrator:
    """Detect historical gaps and backfill minute bars plus VP-derived trades."""

    def __init__(
        self,
        feed_nats_client,
        bar_repository,
        session_factory,
        recorder,
        settings,
        batch_writer,
    ) -> None:
        if feed_nats_client is None:
            raise ValueError("feed_nats_client is required")
        if bar_repository is None:
            raise ValueError("bar_repository is required")
        if session_factory is None:
            raise ValueError("session_factory is required")
        if recorder is None:
            raise ValueError("recorder is required")
        if batch_writer is None:
            raise ValueError("batch_writer is required")

        self._bar_repository = bar_repository
        self._batch_writer = batch_writer
        self._fetcher = HistoricalBarFetcher(feed_nats_client)
        self._recorder = recorder
        self._session_factory = session_factory
        self._settings = settings

        self._symbol: str | None = None
        self._exchange: str | None = None
        self._last_bridge_command_at = 0.0

        self.last_run = BackfillStats()

    async def compute_gaps(self, now: datetime) -> list[Gap]:
        now_utc = _coerce_utc(now)
        recorder_started_at = getattr(self._recorder, "started_at", None)
        if recorder_started_at is None:
            logger.warning(
                "backfill.recorder_boundary_unavailable using_now=%s",
                now_utc.isoformat(),
            )
            gap_end = now_utc
        else:
            gap_end = min(now_utc, _coerce_utc(recorder_started_at))
        if gap_end <= datetime.min.replace(tzinfo=timezone.utc):
            return []

        symbol, exchange = await self._resolve_symbol_exchange()
        lookback_start = gap_end - timedelta(days=self._lookback_days)
        market_windows = _market_open_windows(lookback_start, gap_end)
        if not market_windows:
            return []

        gaps: list[Gap] = []
        for data_type in ("minute_bar", "trade"):
            coverage = await self._load_coverage_intervals(
                data_type=data_type,
                instrument=symbol,
                start_ts=lookback_start,
                end_ts=gap_end,
            )
            candidates = _subtract_intervals(market_windows, coverage)
            if data_type == "minute_bar":
                for start_ts, end_ts in candidates:
                    gaps.extend(
                        await self._minute_bar_gaps_from_candidate(
                            instrument=symbol,
                            exchange=exchange,
                            start_ts=start_ts,
                            end_ts=end_ts,
                        )
                    )
            else:
                gaps.extend(
                    Gap(
                        data_type=data_type,
                        instrument=symbol,
                        exchange=exchange,
                        start_ts=start_ts,
                        end_ts=end_ts,
                    )
                    for start_ts, end_ts in candidates
                    if end_ts > start_ts
                )

        gaps.sort(key=lambda gap: (gap.start_ts, gap.data_type))
        return self._truncate_oldest_gaps(gaps)

    async def fill(self, gaps: list[Gap]) -> BackfillStats:
        started = time.perf_counter()
        stats = BackfillStats(gaps_found=len(gaps))
        if not gaps:
            self.last_run = stats
            return stats

        symbol, exchange = await self._resolve_symbol_exchange()
        # Keep gaps typed end to end: merge and fill windows PER data_type so a
        # minute_bar gap never triggers synthetic-trade writes (and a trade gap
        # never fetches minute bars), and coverage is stamped only for the type
        # actually repaired (`backfill-type-blind-fill`).
        for data_type in ("minute_bar", "trade"):
            fill_windows = _merge_intervals(
                [
                    (gap.start_ts, gap.end_ts)
                    for gap in gaps
                    if gap.data_type == data_type and gap.end_ts > gap.start_ts
                ]
            )
            for start_ts, end_ts in fill_windows:
                for chunk_start, chunk_end in _chunk_intervals(
                    start_ts,
                    end_ts,
                    timedelta(hours=_BACKFILL_CHUNK_HOURS),
                ):
                    (
                        success,
                        minute_bar_count,
                        trade_count,
                        skipped_live,
                    ) = await self._fill_chunk(
                        data_type=data_type,
                        instrument=symbol,
                        exchange=exchange,
                        start_ts=chunk_start,
                        end_ts=chunk_end,
                    )
                    if skipped_live:
                        stats.chunks_skipped_live += 1
                    elif success:
                        stats.chunks_fetched += 1
                        stats.minute_bars_written += minute_bar_count
                        stats.synthetic_trades_written += trade_count
                    else:
                        stats.chunks_failed += 1

        stats.duration_seconds = time.perf_counter() - started
        self.last_run = stats
        logger.info(
            "backfill.summary gaps=%d chunks_fetched=%d chunks_failed=%d "
            "chunks_skipped_live=%d bars=%d "
            "synthetic_trades=%d duration_seconds=%.3f",
            stats.gaps_found,
            stats.chunks_fetched,
            stats.chunks_failed,
            stats.chunks_skipped_live,
            stats.minute_bars_written,
            stats.synthetic_trades_written,
            stats.duration_seconds,
        )
        return stats

    async def reconcile_minute_bar_coverage(self, now: datetime) -> int:
        """Stamp ``data_coverage`` for minute bars already present but unledgered.

        An out-of-band backfill (``scripts/backfill_minute_bars.py``) writes
        ``minute_bars`` directly WITHOUT touching ``data_coverage``, leaving the
        ledger stale. ``compute_gaps``/``fill`` never repair this on their own:
        they only stamp coverage for ranges they actually FETCH, and a range whose
        bars already exist produces no ``Gap`` (``_minute_bar_gaps_from_candidate``
        returns ``[]``), hence no ``_insert_backfill_coverage`` call. This method
        closes that hole. Within the lookback window it takes the market-open
        ranges the ledger marks uncovered, checks the ``minute_bars`` table for
        ACTUAL present bars, and upserts one coverage row per contiguous present
        span. It only ever claims coverage where bars physically exist, so it can
        never mask a genuine hole (an intra-span hole splits the run and the hole
        stays uncovered for ``compute_gaps`` to re-check). Returns the number of
        coverage spans written or extended.

        "Present" is ``_present_minute_markers``, which is source-aware from
        ``_HISTORY_SOURCE_CUTOVER``. A live-only span after that instant is
        therefore NOT ledgered, because ledgering it would subtract the range out
        of the candidate windows and hide the gap the detector now raises for it.
        """
        now_utc = _coerce_utc(now)
        recorder_started_at = getattr(self._recorder, "started_at", None)
        if recorder_started_at is None:
            gap_end = now_utc
        else:
            gap_end = min(now_utc, _coerce_utc(recorder_started_at))
        if gap_end <= datetime.min.replace(tzinfo=timezone.utc):
            return 0

        symbol, _exchange = await self._resolve_symbol_exchange()
        lookback_start = gap_end - timedelta(days=self._lookback_days)
        market_windows = _market_open_windows(lookback_start, gap_end)
        if not market_windows:
            return 0

        coverage = await self._load_coverage_intervals(
            data_type="minute_bar",
            instrument=symbol,
            start_ts=lookback_start,
            end_ts=gap_end,
        )
        candidates = _subtract_intervals(market_windows, coverage)
        written = 0
        for cand_start, cand_end in candidates:
            for span_start, span_end in await self._present_minute_bar_spans(
                instrument=symbol,
                start_ts=cand_start,
                end_ts=cand_end,
            ):
                await self._insert_backfill_coverage(
                    data_type="minute_bar",
                    instrument=symbol,
                    start_ts=span_start,
                    end_ts=span_end,
                )
                written += 1
        if written:
            logger.info(
                "backfill.coverage_reconciled instrument=%s spans=%d",
                symbol,
                written,
            )
        return written

    async def maintain_daily_bars(self, now: datetime) -> int:
        symbol, exchange = await self._resolve_symbol_exchange()
        end_ts = _coerce_utc(now)
        start_ts = end_ts - timedelta(days=_DAILY_BAR_LOOKBACK_DAYS)

        try:
            bars, status = await self._fetch_bars(
                symbol=symbol,
                exchange=exchange,
                start_ts=start_ts,
                end_ts=end_ts,
                bar_kind="daily",
            )
        except Exception:
            logger.warning("backfill.daily_bars_failed", exc_info=True)
            return 0

        if status.get("status") not in {"complete", "empty"}:
            logger.warning(
                "backfill.daily_bars_failed status=%s error=%s",
                status.get("status"),
                status.get("error"),
            )
            return 0

        if not bars:
            logger.info("backfill.daily_bars_summary rows=0 status=%s", status.get("status"))
            return 0

        async with self._session_factory() as session:
            for bar in bars:
                await session.merge(
                    DailyBarModel(
                        trade_date=bar.timestamp.date(),
                        instrument=symbol,
                        open=bar.open_price,
                        high=bar.high_price,
                        low=bar.low_price,
                        close=bar.close_price,
                        settlement_price=bar.settlement_price,
                        volume=int(bar.volume),
                        num_trades=int(bar.num_trades),
                        bid_volume=int(bar.bid_volume),
                        ask_volume=int(bar.ask_volume),
                        source="history",
                    )
                )

        logger.info("backfill.daily_bars_summary rows=%d", len(bars))
        return len(bars)

    async def minute_bar_presence(
        self,
        *,
        start_ts: datetime,
        end_ts: datetime,
    ) -> tuple[int, int]:
        """Coverage rows and minute bars overlapping ``[start_ts, end_ts)``.

        The bar window is half-open on the opening-edge axis: a bar keyed exactly
        at ``start_ts`` covers ground inside the window and counts, while one keyed
        at ``end_ts`` covers the minute after it and does not.
        """
        if end_ts <= start_ts:
            return 0, 0

        symbol, _exchange = await self._resolve_symbol_exchange()
        async with self._session_factory() as session:
            coverage_result = await session.execute(
                select(func.count())
                .select_from(DataCoverageModel)
                .where(
                    DataCoverageModel.data_type == "minute_bar",
                    DataCoverageModel.instrument == symbol,
                    DataCoverageModel.start_ts < end_ts,
                    DataCoverageModel.end_ts > start_ts,
                )
            )
            bar_result = await session.execute(
                select(func.count())
                .select_from(MinuteBarModel)
                .where(
                    MinuteBarModel.instrument == symbol,
                    MinuteBarModel.timestamp >= start_ts,
                    MinuteBarModel.timestamp < end_ts,
                )
            )

        return int(coverage_result.scalar_one() or 0), int(bar_result.scalar_one() or 0)

    async def _fill_chunk(
        self,
        *,
        data_type: str,
        instrument: str,
        exchange: str,
        start_ts: datetime,
        end_ts: datetime,
    ) -> tuple[bool, int, int, bool]:
        """Fill one chunk. Returns (success, minute_bars, trades, skipped_live)."""
        minute_bar_count = 0
        synthetic_trade_count = 0

        for attempt in range(2):
            try:
                write_coverage = True
                if data_type == "trade" and not await self._uncovered_trade_windows(
                    instrument=instrument, start_ts=start_ts, end_ts=end_ts
                ):
                    # Nothing is missing, so the history request would be fetched
                    # and then thrown away by `_write_synthetic_trades`. Asking
                    # before the fetch rather than after costs one indexed query
                    # and skips the round trip.
                    #
                    # T24 Layer 1 is what this check used to get wrong, and the
                    # history is kept because the wrong version is the tempting
                    # one. It was `_live_trades_present`, a `LIMIT 1` over the
                    # chunk, and `compute_gaps` has already subtracted live
                    # coverage before `_fill_chunk` is reached, so every range
                    # arriving here is a gap by construction whose own endpoints
                    # are trade rows. A `BETWEEN` test therefore matched its own
                    # boundary and discarded EVERY gap, including the 73.9% that
                    # held nothing at all, on every run forever. It is now a
                    # contiguity test that returns the sub-ranges genuinely
                    # missing, so the 159-of-160 chunk skip measured on GC was
                    # never the optimisation it looked like.
                    #
                    # It sits INSIDE the try deliberately. A transient database
                    # failure here takes the retry below and, if it persists,
                    # counts as one failed chunk. Hoisted above the try it would
                    # escape `_fill_chunk` and `fill()` instead, abandoning every
                    # remaining chunk and suppressing `backfill.summary` entirely
                    # on a blip the run could otherwise absorb.
                    logger.info(
                        "backfill.synthetic_trades_skipped instrument=%s start=%s "
                        "end=%s reason=live_trades_present",
                        instrument,
                        start_ts.isoformat(),
                        end_ts.isoformat(),
                    )
                    return True, 0, 0, True
                if data_type == "minute_bar":
                    minute_bars, minute_status = await self._fetch_bars(
                        symbol=instrument,
                        exchange=exchange,
                        start_ts=start_ts,
                        end_ts=end_ts,
                        bar_kind="minute",
                    )
                    self._require_chunk_status(
                        minute_status,
                        bar_kind="minute",
                        start_ts=start_ts,
                        end_ts=end_ts,
                    )
                    minute_bar_count = await self._write_minute_bars(
                        bars=minute_bars,
                        instrument=instrument,
                        exchange=exchange,
                        start_ts=start_ts,
                        end_ts=end_ts,
                    )
                else:  # trade
                    vp_bars, vp_status = await self._fetch_bars(
                        symbol=instrument,
                        exchange=exchange,
                        start_ts=start_ts,
                        end_ts=end_ts,
                        bar_kind="volume_profile",
                    )
                    self._require_chunk_status(
                        vp_status,
                        bar_kind="volume_profile",
                        start_ts=start_ts,
                        end_ts=end_ts,
                    )
                    synthetic_trade_count, arrived_late = (
                        await self._write_synthetic_trades(
                            bars=vp_bars,
                            instrument=instrument,
                            start_ts=start_ts,
                            end_ts=end_ts,
                        )
                    )
                    # A live trade landed while the fetch was in flight, so the
                    # check above could not have seen it. No synthesis happened:
                    # never stamp backfill coverage for a range we did not repair.
                    if arrived_late:
                        write_coverage = False
                if write_coverage:
                    await self._insert_backfill_coverage(
                        data_type=data_type,
                        instrument=instrument,
                        start_ts=start_ts,
                        end_ts=end_ts,
                    )
                return True, minute_bar_count, synthetic_trade_count, False
            except Exception:
                if attempt == 0:
                    logger.warning(
                        "backfill.chunk_retry instrument=%s start=%s end=%s",
                        instrument,
                        start_ts.isoformat(),
                        end_ts.isoformat(),
                        exc_info=True,
                    )
                    await asyncio.sleep(_CHUNK_RETRY_DELAY_SECONDS)
                    continue

                logger.warning(
                    "backfill.chunk_failed instrument=%s start=%s end=%s",
                    instrument,
                    start_ts.isoformat(),
                    end_ts.isoformat(),
                    exc_info=True,
                )
                return False, minute_bar_count, synthetic_trade_count, False

        return False, minute_bar_count, synthetic_trade_count, False

    async def _fetch_bars(
        self,
        *,
        symbol: str,
        exchange: str,
        start_ts: datetime,
        end_ts: datetime,
        bar_kind: str,
    ) -> tuple[list[HistoricalBar], dict[str, Any]]:
        await self._pace_bridge_command()
        return await self._fetcher.fetch_minute_bars(
            symbol=symbol,
            exchange=exchange,
            start_utc=start_ts,
            end_utc=end_ts,
            timeout_s=_DEFAULT_FETCH_TIMEOUT_SECONDS,
            bar_kind=bar_kind,
        )

    async def _pace_bridge_command(self) -> None:
        elapsed = time.perf_counter() - self._last_bridge_command_at
        if self._last_bridge_command_at and elapsed < _BRIDGE_COMMAND_PACE_SECONDS:
            await asyncio.sleep(_BRIDGE_COMMAND_PACE_SECONDS - elapsed)
        self._last_bridge_command_at = time.perf_counter()

    def _require_chunk_status(
        self,
        status: dict[str, Any],
        *,
        bar_kind: str,
        start_ts: datetime,
        end_ts: datetime,
    ) -> None:
        state = status.get("status")
        if state in {"complete", "empty"}:
            return
        if state == "truncated":
            # `history-replay-cap-reported-complete` (D-c): a capped replay is a
            # failure, not a partial success. No coverage row is written for it.
            logger.warning(
                "backfill.chunk_truncated bar_kind=%s start=%s end=%s "
                "reason=history_replay_cap_no_coverage_row",
                bar_kind,
                start_ts.isoformat(),
                end_ts.isoformat(),
            )
        if state not in {"complete", "empty"}:
            raise RuntimeError(
                f"{bar_kind} backfill incomplete for "
                f"{start_ts.isoformat()}..{end_ts.isoformat()}: "
                f"{state} {status.get('error')}"
            )

    async def _write_minute_bars(
        self,
        *,
        bars: list[HistoricalBar],
        instrument: str,
        exchange: str,
        start_ts: datetime,
        end_ts: datetime,
    ) -> int:
        series = [
            Bar(
                epoch=int(bar.timestamp.timestamp()),
                open=bar.open_price,
                high=bar.high_price,
                low=bar.low_price,
                close=bar.close_price,
                volume=int(bar.volume),
                bid_volume=int(bar.bid_volume),
                ask_volume=int(bar.ask_volume),
                num_trades=int(bar.num_trades),
                source=SOURCE_HISTORY,
            )
            for bar in bars
        ]
        if not series:
            return 0

        written = await self._bar_repository.upsert_many(
            series,
            instrument=instrument,
            exchange=exchange,
            source="history",
        )
        if written != len(series):
            logger.warning(
                "backfill.minute_bar_write_failed instrument=%s start=%s end=%s rows=%d "
                "reason=possible_compressed_chunk_or_upsert_error",
                instrument,
                start_ts.isoformat(),
                end_ts.isoformat(),
                len(series),
            )
            raise RuntimeError("minute bar upsert failed")
        return written

    async def _write_synthetic_trades(
        self,
        *,
        bars: list[HistoricalBar],
        instrument: str,
        start_ts: datetime,
        end_ts: datetime,
    ) -> tuple[int, bool]:
        """Write VP-derived synthetic trades. Returns (rows_written, skipped_live).

        ``skipped_live`` is ``True`` when the sub-range turns out to need no
        repair after all: synthesis is skipped and the caller must NOT stamp
        backfill coverage, because a ``source=backfill_vp`` row over an
        unrepaired range would make ``data_coverage`` lie
        (``backfill-type-blind-fill`` honesty).

        ``_fill_chunk`` asks the same question before it fetches, so in the common
        case this one never fires. It is not redundant: the fetch takes seconds,
        and a live trade landing inside that window is invisible to the earlier
        check. This is the one that catches it, and because it is the fresher of
        the two it is also the view the write is filtered against.

        The write is filtered rather than taken whole (D231): the repair is
        synthetic, derived from bar OHLCV rather than from real tick history, so
        a minute the live feed already recorded keeps its real prints. Filling
        more is not automatically better.
        """
        rows = _vp_bars_to_trade_rows(bars, instrument=instrument)
        if not rows:
            return 0, False

        windows = await self._uncovered_trade_windows(
            instrument=instrument, start_ts=start_ts, end_ts=end_ts
        )
        if not windows:
            # Distinct reason from the pre-fetch skip on purpose. Both sites used to
            # log `reason=live_trades_present`, so a skip that cost a full fetch and
            # withheld coverage was indistinguishable from one that cost a LIMIT 1
            # and did not. The pre-fetch string is left alone because it is the one
            # quoted as the measurement of record; this rare race gets the new name.
            logger.info(
                "backfill.synthetic_trades_skipped instrument=%s start=%s end=%s "
                "reason=live_trades_arrived_during_fetch",
                instrument,
                start_ts.isoformat(),
                end_ts.isoformat(),
            )
            return 0, True

        rows = [row for row in rows if _within_any(row["ts"], windows)]
        if not rows:
            # History had bars, but none of them fall in a range that needs
            # repairing. Coverage is still stamped, exactly as it is when the
            # fetch comes back empty: the range was asked of history and what it
            # holds is now written. Withholding it here would re-detect the same
            # gap and re-fetch it on every boot, which is the loop T24 closed.
            return 0, False

        try:
            await self._batch_writer.write_immediately("trades", rows)
        except Exception as exc:
            logger.warning(
                "backfill.trade_write_failed instrument=%s start=%s end=%s rows=%d "
                "reason=possible_compressed_chunk_or_upsert_error",
                instrument,
                start_ts.isoformat(),
                end_ts.isoformat(),
                len(rows),
            )
            raise RuntimeError("synthetic trade upsert failed") from exc
        return len(rows), False

    async def _uncovered_trade_windows(
        self,
        *,
        instrument: str,
        start_ts: datetime,
        end_ts: datetime,
    ) -> list[tuple[datetime, datetime]]:
        """Open-market sub-ranges of the chunk that stored trades do not cover.

        Empty means the range is genuinely covered and needs no repair, which is
        the only case that skips synthesis.

        This replaces an existence test that answered a different question from
        the one its own docstring claimed (T24 Layer 1, ruled D231). Coverage is
        CONTIGUITY: prints no more than ``_TRADE_COVERAGE_TOLERANCE`` apart are
        one covered stretch, and the closed market is removed structurally by
        ``_market_open_windows`` rather than absorbed into that tolerance. The
        structural half is not a refinement, it is the half that makes the rule
        usable at all: the daily halt runs 60.0 to 71.8 minutes and the weekend
        2,940, so a tolerance wide enough to swallow the halt would have to
        exceed 72 minutes and would then miss every real feed loss in the 9 to
        69 minute range.

        The ``_market_open_windows`` call is a no-op on both live call sites and
        is kept anyway, which is a decision rather than an oversight. Detection
        already subtracts coverage from the same windows, and the longest window
        is 23 hours against a 24-hour chunk, so a chunk reaching here always sits
        inside one open session. What the call buys is that the sub-ranges this
        returns are open-market ranges because the function says so, not because
        of an invariant held by a caller two layers up; they are handed straight
        to the synthetic write, and a closed-market range arriving there is the
        one failure D231 rules out by name.
        """
        open_windows = _market_open_windows(start_ts, end_ts)
        if not open_windows:
            return []

        async with self._session_factory() as session:
            result = await session.execute(
                select(TradeModel.ts)
                .where(
                    TradeModel.instrument == instrument,
                    TradeModel.ts >= start_ts,
                    TradeModel.ts <= end_ts,
                )
                .order_by(TradeModel.ts)
            )
            prints = [_coerce_utc(ts) for ts in result.scalars().all()]

        # Half the tolerance either side of each print is what makes two prints
        # a full tolerance apart merge into one covered stretch, which is the
        # contiguity rule stated directly. It also gives the chunk's own
        # boundaries that much grace, which is well above the 1.90-minute
        # largest legitimate quiet spell in D231's sample.
        radius = _TRADE_COVERAGE_TOLERANCE / 2
        covered = _merge_intervals([(ts - radius, ts + radius) for ts in prints])
        return [
            (window_start, window_end)
            for window_start, window_end in _subtract_intervals(open_windows, covered)
            if window_end - window_start >= _MIN_REPAIR_FRAGMENT
        ]

    async def _insert_backfill_coverage(
        self,
        *,
        data_type: str,
        instrument: str,
        start_ts: datetime,
        end_ts: datetime,
    ) -> None:
        # Idempotent on the (data_type, instrument, start_ts, source) natural key
        # (migration 0015): re-running the same repaired chunk, or retrying after
        # a partial run, must extend the existing coverage row's end_ts rather
        # than hit the unique index. Backfill is single-threaded, so a
        # select-then-write is safe and stays dialect-portable (aiosqlite tests).
        now = datetime.now(timezone.utc)
        async with self._session_factory() as session:
            existing = (
                await session.execute(
                    select(DataCoverageModel).where(
                        DataCoverageModel.data_type == data_type,
                        DataCoverageModel.instrument == instrument,
                        DataCoverageModel.start_ts == start_ts,
                        DataCoverageModel.source == "backfill",
                    )
                )
            ).scalar_one_or_none()
            if existing is None:
                session.add(
                    DataCoverageModel(
                        data_type=data_type,
                        instrument=instrument,
                        start_ts=start_ts,
                        end_ts=end_ts,
                        source="backfill",
                        created_at=now,
                        updated_at=now,
                    )
                )
            else:
                stored_end = existing.end_ts
                if stored_end is not None and stored_end.tzinfo is None:
                    stored_end = stored_end.replace(tzinfo=timezone.utc)
                if stored_end is None or end_ts > stored_end:
                    existing.end_ts = end_ts
                    existing.updated_at = now

    async def _present_minute_markers(
        self,
        *,
        instrument: str,
        first: datetime,
        last: datetime,
    ) -> set[datetime]:
        """Markers counting as PRESENT, for the gap detector and its inverse.

        Both callers must agree on what "present" means or they stop being
        inverses, so the rule lives here once. From ``_HISTORY_SOURCE_CUTOVER``
        only a ``source='history'`` row counts: the research harnesses all read
        ``where source = 'history'``, so a live-covered minute has to keep
        producing a gap until its history replay has run. Before the cutover any
        row counts, which is the forward-only half of the repair.
        """
        async with self._session_factory() as session:
            result = await session.execute(
                select(MinuteBarModel.timestamp, MinuteBarModel.source)
                .where(
                    MinuteBarModel.instrument == instrument,
                    MinuteBarModel.timestamp >= first,
                    MinuteBarModel.timestamp <= last,
                )
                .order_by(MinuteBarModel.timestamp)
            )
            rows = result.all()

        return {
            _coerce_utc(ts)
            for ts, source in rows
            if _coerce_utc(ts) < _HISTORY_SOURCE_CUTOVER or source == "history"
        }

    async def _minute_bar_gaps_from_candidate(
        self,
        *,
        instrument: str,
        exchange: str,
        start_ts: datetime,
        end_ts: datetime,
    ) -> list[Gap]:
        expected_markers = list(_expected_minute_markers(start_ts, end_ts))
        if not expected_markers:
            return []

        present_markers = await self._present_minute_markers(
            instrument=instrument,
            first=expected_markers[0],
            last=expected_markers[-1],
        )

        missing_markers = [
            marker for marker in expected_markers if _coerce_utc(marker) not in present_markers
        ]
        gaps: list[Gap] = []
        for missing_start, missing_end in _missing_marker_intervals(
            missing_markers,
            candidate_start=start_ts,
            candidate_end=end_ts,
        ):
            if (missing_end - missing_start).total_seconds() < _MINUTE_SLIVER_SECONDS:
                continue
            gaps.append(
                Gap(
                    data_type="minute_bar",
                    instrument=instrument,
                    exchange=exchange,
                    start_ts=missing_start,
                    end_ts=missing_end,
                )
            )
        return gaps

    async def _present_minute_bar_spans(
        self,
        *,
        instrument: str,
        start_ts: datetime,
        end_ts: datetime,
    ) -> list[tuple[datetime, datetime]]:
        """Contiguous spans of PRESENT minute bars within ``[start_ts, end_ts]``.

        The precise inverse of :meth:`_minute_bar_gaps_from_candidate`: it groups
        consecutive present markers into runs and returns each run as the interval
        ``[first_marker, last_marker + 1min]`` (markers are opening edges, so a bar
        at marker ``M`` covers the minute ``[M, M + 1min]``). Sub-sliver runs
        shorter than ``_MINUTE_SLIVER_SECONDS`` are dropped to match the gap
        detector's own sliver policy.
        """
        expected_markers = list(_expected_minute_markers(start_ts, end_ts))
        if not expected_markers:
            return []

        present = await self._present_minute_markers(
            instrument=instrument,
            first=expected_markers[0],
            last=expected_markers[-1],
        )

        present_markers = [
            marker for marker in expected_markers if _coerce_utc(marker) in present
        ]
        if not present_markers:
            return []

        one_minute = timedelta(minutes=1)
        spans: list[tuple[datetime, datetime]] = []
        run_start = present_markers[0]
        previous = present_markers[0]
        for marker in present_markers[1:]:
            if marker - previous > one_minute:
                spans.append((run_start, previous + one_minute))
                run_start = marker
            previous = marker
        spans.append((run_start, previous + one_minute))

        return [
            (span_start, span_end)
            for span_start, span_end in spans
            if (span_end - span_start).total_seconds() >= _MINUTE_SLIVER_SECONDS
        ]

    async def _load_coverage_intervals(
        self,
        *,
        data_type: str,
        instrument: str,
        start_ts: datetime,
        end_ts: datetime,
    ) -> list[tuple[datetime, datetime]]:
        async with self._session_factory() as session:
            result = await session.execute(
                select(DataCoverageModel.start_ts, DataCoverageModel.end_ts)
                .where(
                    DataCoverageModel.data_type == data_type,
                    DataCoverageModel.instrument == instrument,
                    DataCoverageModel.start_ts < end_ts,
                    DataCoverageModel.end_ts > start_ts,
                )
                .order_by(DataCoverageModel.start_ts, DataCoverageModel.end_ts)
            )
            intervals = [
                (_coerce_utc(row[0]), _coerce_utc(row[1]))
                for row in result.all()
                if row[1] is not None and row[0] is not None and row[1] > row[0]
            ]
        return _merge_intervals(intervals)

    async def _resolve_symbol_exchange(self) -> tuple[str, str]:
        if self._symbol and self._exchange:
            return self._symbol, self._exchange

        configured = getattr(self._settings, "active_instrument", "") or ""
        active_instrument = configured
        if not active_instrument:
            try:
                active_instrument = get_active_instrument()
            except Exception:
                active_instrument = ""

        if not active_instrument:
            async with self._session_factory() as session:
                result = await session.execute(
                    select(DataCoverageModel.instrument)
                    .where(DataCoverageModel.data_type.in_(("minute_bar", "trade")))
                    .order_by(DataCoverageModel.end_ts.desc())
                    .limit(1)
                )
                symbol = result.scalar_one_or_none()
            if not symbol:
                raise RuntimeError("backfill active instrument could not be resolved")
            self._symbol = str(symbol)
            self._exchange = get_product_for_symbol(self._symbol).exchange
            return self._symbol, self._exchange

        symbol, _, exchange = active_instrument.partition(":")
        self._symbol = symbol
        self._exchange = exchange or get_product_for_symbol(symbol).exchange
        return self._symbol, self._exchange

    def _truncate_oldest_gaps(self, gaps: list[Gap]) -> list[Gap]:
        truncated: list[Gap] = []
        for data_type in sorted({gap.data_type for gap in gaps}):
            type_gaps = [gap for gap in gaps if gap.data_type == data_type]
            type_truncated, dropped_seconds = self._truncate_oldest_gap_group(type_gaps)
            if dropped_seconds > 0.0:
                logger.info(
                    "backfill.gap_cap_applied data_type=%s dropped_hours=%.2f "
                    "max_gap_hours=%d remaining_gaps=%d",
                    data_type,
                    dropped_seconds / 3600.0,
                    self._max_gap_hours,
                    len(type_truncated),
                )
            truncated.extend(type_truncated)

        truncated.sort(key=lambda gap: (gap.start_ts, gap.data_type))
        return truncated

    def _truncate_oldest_gap_group(self, gaps: list[Gap]) -> tuple[list[Gap], float]:
        max_duration = timedelta(hours=self._max_gap_hours)
        total_duration = sum((gap.duration for gap in gaps), timedelta())
        if total_duration <= max_duration:
            return gaps, 0.0

        to_drop = total_duration - max_duration
        truncated: list[Gap] = []
        dropped_seconds = 0.0
        for gap in gaps:
            duration = gap.duration
            if to_drop >= duration:
                dropped_seconds += duration.total_seconds()
                to_drop -= duration
                continue
            if to_drop > timedelta():
                new_start = gap.start_ts + to_drop
                dropped_seconds += to_drop.total_seconds()
                truncated.append(
                    Gap(
                        data_type=gap.data_type,
                        instrument=gap.instrument,
                        exchange=gap.exchange,
                        start_ts=new_start,
                        end_ts=gap.end_ts,
                    )
                )
                to_drop = timedelta()
                continue
            truncated.append(gap)

        return truncated, dropped_seconds

    @property
    def _lookback_days(self) -> int:
        return max(1, _env_or_setting_int(self._settings, "backfill_lookback_days", "BACKFILL_LOOKBACK_DAYS", 3))

    @property
    def _max_gap_hours(self) -> int:
        return max(1, _env_or_setting_int(self._settings, "backfill_max_gap_hours", "BACKFILL_MAX_GAP_HOURS", 72))


def _coerce_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def _env_or_setting_int(settings, attr_name: str, env_name: str, default: int) -> int:
    configured = getattr(settings, attr_name, None)
    if configured is not None:
        return int(configured)
    return int(os.getenv(env_name, str(default)))


def _market_open_windows(
    start_ts: datetime,
    end_ts: datetime,
) -> list[tuple[datetime, datetime]]:
    if end_ts <= start_ts:
        return []

    # Active product's hours (no longer GC-pinned): an ES/NQ backfill honours its
    # own session â€” incl. the ES 16:15-16:30 halt â€” instead of GC's.
    market_hours = get_active_product().market_hours
    cursor = start_ts
    window_start: datetime | None = None
    windows: list[tuple[datetime, datetime]] = []

    while cursor < end_ts:
        next_cursor = min(_next_minute_boundary(cursor), end_ts)
        if market_hours.is_open(cursor):
            if window_start is None:
                window_start = cursor
        elif window_start is not None:
            windows.append((window_start, cursor))
            window_start = None
        cursor = next_cursor

    if window_start is not None:
        windows.append((window_start, end_ts))
    return windows


def _within_any(ts: datetime, windows: list[tuple[datetime, datetime]]) -> bool:
    # Half-open on purpose: a synthetic row is stamped at the START of the minute
    # it represents, so a minute whose window begins partway through it belongs
    # to the live tape that produced the boundary, not to the repair.
    moment = _coerce_utc(ts)
    return any(start <= moment < end for start, end in windows)


def _next_minute_boundary(ts: datetime) -> datetime:
    boundary = ts.replace(second=0, microsecond=0)
    if boundary <= ts:
        boundary += timedelta(minutes=1)
    return boundary


def _merge_intervals(
    intervals: list[tuple[datetime, datetime]],
) -> list[tuple[datetime, datetime]]:
    if not intervals:
        return []

    merged: list[tuple[datetime, datetime]] = []
    for start_ts, end_ts in sorted(intervals, key=lambda item: item[0]):
        if end_ts <= start_ts:
            continue
        if not merged:
            merged.append((start_ts, end_ts))
            continue
        last_start, last_end = merged[-1]
        if start_ts <= last_end:
            merged[-1] = (last_start, max(last_end, end_ts))
            continue
        merged.append((start_ts, end_ts))
    return merged


def _subtract_intervals(
    base: list[tuple[datetime, datetime]],
    coverage: list[tuple[datetime, datetime]],
) -> list[tuple[datetime, datetime]]:
    if not base:
        return []
    if not coverage:
        return list(base)

    remaining: list[tuple[datetime, datetime]] = []
    for base_start, base_end in base:
        cursor = base_start
        for cover_start, cover_end in coverage:
            if cover_end <= cursor:
                continue
            if cover_start >= base_end:
                break
            if cover_start > cursor:
                remaining.append((cursor, min(cover_start, base_end)))
            cursor = max(cursor, cover_end)
            if cursor >= base_end:
                break
        if cursor < base_end:
            remaining.append((cursor, base_end))
    return [(start_ts, end_ts) for start_ts, end_ts in remaining if end_ts > start_ts]


def _chunk_intervals(
    start_ts: datetime,
    end_ts: datetime,
    chunk_size: timedelta,
) -> list[tuple[datetime, datetime]]:
    chunks: list[tuple[datetime, datetime]] = []
    cursor = start_ts
    while cursor < end_ts:
        next_cursor = min(cursor + chunk_size, end_ts)
        chunks.append((cursor, next_cursor))
        cursor = next_cursor
    return chunks


def _expected_minute_markers(
    start_ts: datetime,
    end_ts: datetime,
) -> list[datetime]:
    """Every minute bar that should exist in ``[start_ts, end_ts]``, by its key.

    A bar is keyed at the opening edge of the minute it covers, so the grid starts
    at the minute containing ``start_ts`` and admits a marker only once its whole
    minute has elapsed by ``end_ts``. A range ending mid-minute yields no marker
    for that minute, because no bar for it exists yet.
    """
    if end_ts <= start_ts:
        return []

    marker = start_ts.replace(second=0, microsecond=0)
    last = end_ts - timedelta(minutes=1)
    markers: list[datetime] = []
    while marker <= last:
        markers.append(marker)
        marker += timedelta(minutes=1)
    return markers


def _missing_marker_intervals(
    missing_markers: list[datetime],
    *,
    candidate_start: datetime,
    candidate_end: datetime,
) -> list[tuple[datetime, datetime]]:
    """Collapse missing markers into the wall-clock spans that have to be refetched.

    The markers are bar keys, on the opening edge; the spans are wall-clock windows
    handed to the bridge. So a run of missing markers ``[M .. P]`` becomes the span
    ``[M, P + 60)``, which is the ground those bars actually cover. The span is the
    same as it was on the closing-edge axis, where the same minutes were named
    ``[M+60 .. P+60]`` and the span was built as ``[M+60-60, P+60]``; only the
    arithmetic that reaches it moves.
    """
    if not missing_markers:
        return []

    intervals: list[tuple[datetime, datetime]] = []
    current_start = missing_markers[0]
    previous = missing_markers[0]
    one_minute = timedelta(minutes=1)

    for marker in missing_markers[1:]:
        if marker - previous > one_minute:
            interval_start = max(candidate_start, current_start)
            interval_end = min(candidate_end, previous + one_minute)
            if interval_end > interval_start:
                intervals.append((interval_start, interval_end))
            current_start = marker
        previous = marker

    interval_start = max(candidate_start, current_start)
    interval_end = min(candidate_end, previous + one_minute)
    if interval_end > interval_start:
        intervals.append((interval_start, interval_end))
    return intervals


def _vp_bars_to_trade_rows(
    bars: list[HistoricalBar],
    *,
    instrument: str,
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    for bar in bars:
        prices = bar.profile_prices or []
        bid_volumes = bar.profile_bid_volumes or []
        ask_volumes = bar.profile_ask_volumes or []
        if not prices:
            continue

        # The fetcher already re-stamped this bar onto the minute it covers, so
        # there is nothing to subtract here. Doing it again was correct only while
        # the bar carried Rithmic's closing-edge label.
        minute_start = bar.timestamp
        minute_epoch = int(minute_start.timestamp())
        for idx, price in enumerate(prices):
            ask_volume = int(ask_volumes[idx]) if idx < len(ask_volumes) else 0
            bid_volume = int(bid_volumes[idx]) if idx < len(bid_volumes) else 0
            if ask_volume > 0:
                rows.append(
                    {
                        "ts": minute_start,
                        "instrument": instrument,
                        "price": float(price),
                        "volume": ask_volume,
                        "side": _BUY_SIDE,
                        # Synthetic VP rows carry no raw aggressor flag â€” leave
                        # aggressor_raw NULL rather than fabricating one.
                        "trade_id": f"vp:{minute_epoch}:{price:.4f}:B",
                        "source": "backfill_vp",
                    }
                )
            if bid_volume > 0:
                rows.append(
                    {
                        "ts": minute_start,
                        "instrument": instrument,
                        "price": float(price),
                        "volume": bid_volume,
                        "side": _SELL_SIDE,
                        "trade_id": f"vp:{minute_epoch}:{price:.4f}:S",
                        "source": "backfill_vp",
                    }
                )
    return rows

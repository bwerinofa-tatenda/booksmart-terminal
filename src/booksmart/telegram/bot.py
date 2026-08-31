"""Telegram bot — message routing to topic threads."""

from __future__ import annotations

import asyncio
import logging
import re
from collections.abc import Callable
from datetime import datetime, timedelta, timezone

from telegram import Bot, Update
from telegram.error import BadRequest, NetworkError, RetryAfter, TimedOut
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

from ..signals import attempts as signal_attempts
from ..signals import outcomes as signal_outcomes
from .formatters import (
    format_brief_message,
    format_key_levels_input_invalid,
    format_key_levels_top_n_updated,
    format_key_levels_update_failed,
    format_key_levels_width_updated,
    format_large_trade_input_invalid,
    format_large_trade_input_updated,
    format_level_reaction,
    format_signal,
    format_signal_stats,
    format_signal_stats_invalid_window,
    format_signal_update,
)
from .rate_limiter import ChatRateLimiter
from .rendering import TelegramMessage, split_message

logger = logging.getLogger(__name__)

# Upper bound on a single inter-retry sleep in _send_to_topic, so a large
# Telegram RetryAfter cannot hold the caller (and any lock it holds) for long.
_MAX_SEND_RETRY_WAIT_S = 10


class BookSmartBot:
    """Telegram bot for BookSmart trading intelligence."""

    def __init__(
        self,
        token: str,
        group_id: str = "",
        mode: str = "live",
        liquidity_thread_id: int | None = 1037,
        key_levels_thread_id: int | None = 2350,
        svi_thread_id: int | None = 1035,
        signals_thread_id: int | None = 4,
        delta_thread_id: int | None = 1041,
        liquidity_marker_thread_id: int | None = 11249,
        hedging_thread_id: int | None = 1046,
        hedging_0dte_thread_id: int | None = 0,
        signals_staging_thread_id: int | None = 0,
        large_trades_thread_id: int | None = 1039,
        absorption_thread_id: int | None = 1050,
        monitoring_thread_id: int | None = 1,
        monitoring_critical_thread_id: int | None = None,
        uoa_thread_id: int | None = 2,
        briefs_thread_id: int | None = 3,
        news_thread_id: int | None = 2353,
        brief_title: str = "GOLD MARKET BRIEF",
        key_level_bucket_ticks: int = 25,
        key_levels_top_n: int = 5,
        price_tick_size: float = 0.10,
        on_large_trade_threshold_update: Callable[[int], bool] | None = None,
        on_key_level_bucket_ticks_update: Callable[[int], bool] | None = None,
        orchestrator=None,
        killzone_scheduler=None,
    ) -> None:
        self.token = token
        self.group_id = group_id
        # Runtime delivery mode: "observe" suppresses every outbound send at the
        # choke point (full pipeline + DB persistence, no Telegram). GC = "live".
        self.mode = mode
        self.liquidity_thread_id = liquidity_thread_id
        self.key_levels_thread_id = key_levels_thread_id
        self.svi_thread_id = svi_thread_id
        self.signals_thread_id = signals_thread_id
        self.delta_thread_id = delta_thread_id
        self.liquidity_marker_thread_id = liquidity_marker_thread_id
        self.hedging_thread_id = hedging_thread_id
        self.hedging_0dte_thread_id = hedging_0dte_thread_id
        self.signals_staging_thread_id = signals_staging_thread_id
        self.large_trades_thread_id = large_trades_thread_id
        self.absorption_thread_id = absorption_thread_id
        self.monitoring_thread_id = monitoring_thread_id
        self.monitoring_critical_thread_id = monitoring_critical_thread_id
        self.uoa_thread_id = uoa_thread_id
        self.briefs_thread_id = briefs_thread_id
        self.news_thread_id = news_thread_id
        self.brief_title = brief_title
        self.key_level_bucket_ticks = max(1, int(key_level_bucket_ticks))
        self.key_levels_top_n = max(1, int(key_levels_top_n))
        self.price_tick_size = price_tick_size if price_tick_size > 0 else 0.10
        self._on_large_trade_threshold_update = on_large_trade_threshold_update
        self._on_key_level_bucket_ticks_update = on_key_level_bucket_ticks_update
        self.orchestrator = orchestrator
        self.killzone_scheduler = killzone_scheduler
        self._bot: Bot | None = None
        self._application: Application | None = None
        self._polling_started = False
        # Per-chat token bucket at the send choke point: isolates each chat's
        # Telegram throughput budget (hard prerequisite before a second live chat).
        self._rate_limiter = ChatRateLimiter()

    async def start(self) -> None:
        """Initialize the Telegram bot and start polling for thread-scoped inputs."""
        if not self.token:
            logger.warning("Telegram bot token not set — bot disabled")
            return
        if self._application is not None:
            return

        self._application = ApplicationBuilder().token(self.token).build()
        text_filter = filters.TEXT & ~filters.COMMAND
        self._application.add_handler(MessageHandler(text_filter, self._handle_thread_input))
        self._application.add_handler(
            CommandHandler("signal_stats", self._handle_signal_stats_command)
        )

        await self._application.initialize()
        await self._application.start()
        self._bot = self._application.bot

        if self._application.updater is not None:
            await self._application.updater.start_polling()
            self._polling_started = True

        logger.info("Telegram bot initialized")

    async def stop(self) -> None:
        if self._application is not None:
            if self._polling_started and self._application.updater is not None:
                await self._application.updater.stop()
                self._polling_started = False
            await self._application.stop()
            await self._application.shutdown()
            self._application = None
        self._bot = None

    # ── Internal helper ─────────────────────────────────────────────────────

    def _is_matching_thread(self, update: Update, thread_id: int | None) -> bool:
        # A suppressed category (absent from the delivery whitelist) has a None
        # thread id; it must never match an inbound update (a General-topic
        # message has message_thread_id None too).
        if thread_id is None:
            return False
        message = update.effective_message
        chat = update.effective_chat
        if message is None or chat is None:
            return False
        if self.group_id and str(chat.id) != str(self.group_id):
            return False
        return getattr(message, "message_thread_id", None) == thread_id

    @staticmethod
    def _parse_positive_int(text: str | None) -> int | None:
        if text is None:
            return None
        try:
            value = int(text.strip())
        except (TypeError, ValueError):
            return None
        return value if value > 0 else None

    @staticmethod
    def _parse_positive_float(text: str | None) -> float | None:
        if text is None:
            return None
        try:
            value = float(text.strip())
        except (TypeError, ValueError):
            return None
        return value if value > 0 else None

    def _parse_bucket_ticks(self, text: str | None) -> tuple[int, float] | None:
        if text is None:
            return None

        raw = text.strip().lower().replace(",", "")
        if not raw:
            return None

        explicit_ticks = "tick" in raw or raw.endswith("t")
        explicit_dollars = "$" in raw
        normalized = raw.replace("$", "")
        normalized = normalized.replace("ticks", "").replace("tick", "")
        if normalized.endswith("t"):
            normalized = normalized[:-1]
        normalized = normalized.strip()

        value = self._parse_positive_float(normalized)
        if value is None:
            return None

        if explicit_ticks or ("." not in normalized and not explicit_dollars):
            ticks = int(round(value))
        else:
            ticks = int(round(value / self.price_tick_size))

        ticks = max(1, ticks)
        return ticks, ticks * self.price_tick_size

    @staticmethod
    def _parse_key_levels_top_n(text: str | None) -> int | None:
        if text is None:
            return None

        compact = " ".join(text.strip().lower().split())
        if not compact:
            return None

        match = re.search(r"\btop\s*[:=]?\s*(\d+)\b", compact)
        if match is None:
            match = re.search(r"\b(\d+)\s*levels?\b", compact)
        if match is None:
            return None

        value = int(match.group(1))
        return value if value > 0 else None

    # ── Signal stats helpers ────────────────────────────────────────────────

    # Cap the requested window so a typo like ``/signal_stats 9999d`` does not
    # accidentally trigger a heavy query. 30 days covers any reasonable
    # operator inspection.
    _SIGNAL_STATS_MAX_HOURS: float = 24 * 30
    _SIGNAL_STATS_DEFAULT_HOURS: float = 24
    _SIGNAL_STATS_WINDOW_PATTERN = re.compile(
        r"^\s*(\d+(?:\.\d+)?)\s*([mhd])\s*$", re.IGNORECASE
    )

    @classmethod
    def _parse_signal_stats_window(
        cls, args: list[str] | None
    ) -> tuple[timedelta, str] | None:
        """Parse ``/signal_stats`` arguments into a ``(delta, label)`` tuple.

        Accepts ``None``/empty (defaults to 24h) or a single window token of the
        form ``<number><unit>`` (m/h/d). Returns ``None`` on malformed input so
        the handler can emit a guidance reply.

        Examples::

            /signal_stats             -> (24h, "last 24h")
            /signal_stats 6h          -> (6h, "last 6h")
        """
        if not args:
            hours = cls._SIGNAL_STATS_DEFAULT_HOURS
            return timedelta(hours=hours), f"last {int(hours)}h"

        if len(args) > 1:
            return None

        window_token = args[0]
        match = cls._SIGNAL_STATS_WINDOW_PATTERN.match(window_token)
        if match is None:
            return None
        value = float(match.group(1))
        unit = match.group(2).lower()
        if value <= 0:
            return None
        if unit == "m":
            hours = value / 60.0
            label = f"last {int(value)}m"
        elif unit == "h":
            hours = value
            label = f"last {value:g}h"
        else:  # "d"
            hours = value * 24.0
            label = f"last {value:g}d"

        if hours <= 0 or hours > cls._SIGNAL_STATS_MAX_HOURS:
            return None

        return timedelta(hours=hours), label

    async def _reply_in_thread(
        self, update: Update, thread_id: int, text: str | TelegramMessage
    ) -> None:
        message = update.effective_message
        if message is not None:
            parts = split_message(text)
            for part in parts:
                await message.reply_text(
                    part.text,
                    parse_mode=part.parse_mode,
                    disable_web_page_preview=part.disable_web_page_preview,
                )
            return
        await self._send_to_topic(thread_id, text)

    async def _send_to_topic(
        self,
        thread_id: int | None,
        text: str | TelegramMessage,
        parse_mode: str | None = None,
        *,
        allow_in_observe: bool = False,
    ) -> bool:
        """Send to a topic thread, retrying transient network failures.

        Returns True only if every part was delivered. A False return lets
        callers (e.g. brief broadcasts) log honestly and record the failure
        instead of assuming delivery succeeded.

        Two outbound suppressions live here (the single send choke point):
        ``mode == "observe"`` drops every send *except* those a caller marks
        ``allow_in_observe``; a ``None`` ``thread_id`` (category absent from the
        delivery whitelist) drops that category's send.

        ``allow_in_observe`` is granted per CALL SITE, not per thread id: News and
        Monitoring are shared topics, so an id-keyed allow-set could match a
        category it was never meant to release. Only the brief broadcasters set
        it — an observe-mode product publishes its briefs and stays silent on
        everything else, shadow signals included.
        """
        if self.mode == "observe" and not allow_in_observe:
            return False
        if thread_id is None:
            logger.debug("Suppressed send: category absent from delivery whitelist")
            return False
        if not self._bot or not self.group_id:
            return False
        if parse_mode is not None and isinstance(text, TelegramMessage):
            message = TelegramMessage(
                text.text,
                parse_mode=parse_mode,
                disable_web_page_preview=text.disable_web_page_preview,
            )
        elif parse_mode is not None:
            message = TelegramMessage(str(text), parse_mode=parse_mode)
        else:
            message = text
        parts = split_message(message)
        max_attempts = 3
        for index, part in enumerate(parts):
            kwargs: dict[str, object] = {
                "chat_id": self.group_id,
                "text": part.text,
                "parse_mode": part.parse_mode,
                "disable_web_page_preview": part.disable_web_page_preview,
            }
            if thread_id != 1:
                kwargs["message_thread_id"] = thread_id
            # One token per outbound part (each part is one send_message API call),
            # throttled per chat so bursts stay within Telegram's per-group limit.
            await self._rate_limiter.acquire(self.group_id)
            delivered = False
            for attempt in range(1, max_attempts + 1):
                try:
                    await self._bot.send_message(**kwargs)
                    delivered = True
                    break
                except BadRequest:
                    # Permanent (HTTP 400: malformed HTML, message too long, bad
                    # thread id). BadRequest subclasses NetworkError, so it must
                    # be caught before the transient branch — retrying cannot help.
                    logger.exception(
                        "Permanent send failure to topic thread %d (BadRequest, "
                        "parse_mode=%s, length=%d, parts=%d)",
                        thread_id,
                        getattr(parts[0], "parse_mode", None) if parts else None,
                        sum(len(p.text) for p in parts),
                        len(parts),
                    )
                    return False
                except (TimedOut, NetworkError, RetryAfter) as exc:
                    if attempt >= max_attempts:
                        break
                    wait = min(
                        getattr(exc, "retry_after", None) or attempt * 2,
                        _MAX_SEND_RETRY_WAIT_S,
                    )
                    logger.warning(
                        "Transient send failure to thread %d (part %d/%d, attempt %d/%d): "
                        "%s; retrying in %ss",
                        thread_id,
                        index + 1,
                        len(parts),
                        attempt,
                        max_attempts,
                        type(exc).__name__,
                        wait,
                    )
                    await asyncio.sleep(wait)
                except Exception:
                    logger.exception(
                        "Failed to send to topic thread %d (parse_mode=%s, length=%d, parts=%d)",
                        thread_id,
                        getattr(parts[0], "parse_mode", None) if parts else None,
                        sum(len(p.text) for p in parts),
                        len(parts),
                    )
                    return False
            if not delivered:
                logger.error(
                    "Giving up sending to topic thread %d after %d attempts (part %d/%d)",
                    thread_id,
                    max_attempts,
                    index + 1,
                    len(parts),
                )
                return False
        return True

    async def _handle_thread_input(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if self._is_matching_thread(update, self.large_trades_thread_id):
            await self._handle_large_trade_input(update, context)
            return
        if self._is_matching_thread(update, self.key_levels_thread_id):
            await self._handle_key_levels_input(update, context)

    async def _handle_large_trade_input(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        del context
        if not self._is_matching_thread(update, self.large_trades_thread_id):
            return
        message = update.effective_message
        value = self._parse_positive_int(message.text if message is not None else None)
        if value is None:
            await self._reply_in_thread(
                update,
                self.large_trades_thread_id,
                format_large_trade_input_invalid(),
            )
            return
        try:
            if self._on_large_trade_threshold_update is not None:
                self._on_large_trade_threshold_update(value)
        except Exception:
            logger.exception("Failed to apply large trade threshold update")
            await self._reply_in_thread(
                update,
                self.large_trades_thread_id,
                format_large_trade_input_invalid(),
            )
            return
        logger.info("Telegram large trade threshold updated: %d", value)
        await self._reply_in_thread(
            update,
            self.large_trades_thread_id,
            format_large_trade_input_updated(value),
        )

    async def _handle_key_levels_input(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        del context
        if not self._is_matching_thread(update, self.key_levels_thread_id):
            return
        message = update.effective_message
        message_text = message.text if message is not None else None

        top_n = self._parse_key_levels_top_n(message_text)
        if top_n is not None:
            self.key_levels_top_n = top_n
            logger.info("Telegram key-level top-N updated: %d", top_n)
            await self._reply_in_thread(
                update,
                self.key_levels_thread_id,
                format_key_levels_top_n_updated(top_n),
            )
            return

        parsed = self._parse_bucket_ticks(message_text)
        if parsed is None:
            await self._reply_in_thread(
                update,
                self.key_levels_thread_id,
                format_key_levels_input_invalid(),
            )
            return

        ticks, width = parsed
        try:
            if self._on_key_level_bucket_ticks_update is not None:
                self._on_key_level_bucket_ticks_update(ticks)
        except Exception:
            logger.exception("Failed to apply key-level bin width update")
            await self._reply_in_thread(
                update,
                self.key_levels_thread_id,
                format_key_levels_update_failed(),
            )
            return

        self.key_level_bucket_ticks = ticks
        logger.info("Telegram key-level bin width updated: %d ticks (%.2f)", ticks, width)
        await self._reply_in_thread(
            update,
            self.key_levels_thread_id,
            format_key_levels_width_updated(width, ticks),
        )

    async def _handle_signal_stats_command(
        self, update: Update, context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """Reply with a summary of recent signal-pipeline attempts.

        Usage::

            /signal_stats           # defaults to last 24h
            /signal_stats 6h
            /signal_stats 30m
            /signal_stats 2d

        The command is accepted from any thread of the configured group and
        the reply is posted back into the originating thread.
        """
        message = update.effective_message
        chat = update.effective_chat
        if message is None or chat is None:
            return
        if self.group_id and str(chat.id) != str(self.group_id):
            return

        args = list(context.args) if context is not None and getattr(context, "args", None) else []
        parsed = self._parse_signal_stats_window(args)
        thread_id = getattr(message, "message_thread_id", None) or self.signals_thread_id

        if parsed is None:
            await self._reply_in_thread(
                update,
                thread_id,
                format_signal_stats_invalid_window(),
            )
            return

        window_delta, window_label = parsed
        now = datetime.now(timezone.utc)
        since = now - window_delta

        try:
            summary = await signal_attempts.summarize(
                since=since, until=now
            )
        except Exception:
            logger.exception("signal_stats.summarize_failed window=%s", window_label)
            await self._reply_in_thread(
                update,
                thread_id,
                format_signal_stats_invalid_window(),
            )
            return

        summary["window"] = window_label
        try:
            summary["lifecycle"] = await signal_outcomes.summarize_signal_events(
                since=since, until=now
            )
        except Exception:
            logger.exception("signal_stats.lifecycle_failed window=%s", window_label)
            summary["lifecycle"] = None
        logger.info(
            "telegram.signal_stats",
            extra={
                "window": window_label,
                "total": summary.get("total"),
                "chat_id": str(chat.id),
                "thread_id": thread_id,
            },
        )
        await self._reply_in_thread(update, thread_id, format_signal_stats(summary))

    # ── Broadcast methods ───────────────────────────────────────────────────

    async def broadcast_signal(self, signal: dict | str) -> None:
        """Broadcast an AI-generated trading signal to the Signals thread."""
        text = format_signal(signal) if isinstance(signal, dict) else signal
        await self._send_to_topic(self.signals_thread_id, text)

    async def broadcast_signal_staging(self, signal: dict | str) -> None:
        """Broadcast a shadow "staging" signal to the staging Signals thread.

        Disabled until the staging thread id is configured — keeps prod silent
        until TELEGRAM_SIGNALS_STAGING_THREAD_ID is set in the env (the
        AI_SIGNAL_SHADOW_ENABLED master flag still gates the shadow pipeline).
        """
        if not self.signals_staging_thread_id:
            logger.debug("Signals staging thread id unset — skipping staging broadcast")
            return
        text = format_signal(signal) if isinstance(signal, dict) else signal
        await self._send_to_topic(self.signals_staging_thread_id, text)

    async def broadcast_signal_staging_text(self, text: str) -> None:
        """Post a pre-formatted text (e.g. the specialist GO/NO-GO digest) to the
        staging Signals thread. Consumed by ``publish_specialist_digest``, which
        guards on its own staging-thread-id before calling this."""
        await self._send_to_topic(self.signals_staging_thread_id, text)

    async def broadcast_signal_update(self, update: object) -> None:
        """Broadcast a signal status update (target hit, stop hit, etc.) to the Signals thread."""
        text = format_signal_update(update) if hasattr(update, "signal_id") else str(update)
        await self._send_to_topic(self.signals_thread_id, text)

    async def broadcast_signal_advisory(self, text: str | TelegramMessage) -> None:
        """Regime WATCH advisory → the Signals thread (Plan 2 §1.7). Pre-formatted;
        never routes through ``broadcast_signal`` (that would hit signal formatting)."""
        await self._send_to_topic(self.signals_thread_id, text)

    async def broadcast_liquidity_snapshot(self, text: str | TelegramMessage) -> None:
        await self._send_to_topic(self.liquidity_thread_id, text)

    async def broadcast_key_levels_snapshot(self, text: str | TelegramMessage) -> None:
        await self._send_to_topic(self.key_levels_thread_id, text)

    async def broadcast_level_reaction(self, event: object) -> None:
        """Broadcast a level-reaction state transition to the Key Levels thread."""
        text = format_level_reaction(event) if hasattr(event, "state") else str(event)
        await self._send_to_topic(self.key_levels_thread_id, text)

    async def broadcast_svi(self, text: str | TelegramMessage) -> None:
        await self._send_to_topic(self.svi_thread_id, text)

    async def broadcast_delta_snapshot(self, text: str | TelegramMessage) -> None:
        await self._send_to_topic(self.delta_thread_id, text)


    async def broadcast_liquidity_marker(self, text: str | TelegramMessage) -> None:
        await self._send_to_topic(self.liquidity_marker_thread_id, text)

    async def broadcast_hedging(self, text: str | TelegramMessage) -> None:
        await self._send_to_topic(self.hedging_thread_id, text)

    async def broadcast_hedging_0dte(self, text: str | TelegramMessage) -> None:
        # Disabled until the 0DTE thread id is configured — keeps prod silent
        # until TELEGRAM_HEDGING_0DTE_THREAD_ID is set in the env.
        if not self.hedging_0dte_thread_id:
            logger.debug("Hedging 0DTE thread id unset — skipping 0DTE broadcast")
            return
        await self._send_to_topic(self.hedging_0dte_thread_id, text)

    async def broadcast_large_trade(self, text: str | TelegramMessage) -> None:
        await self._send_to_topic(self.large_trades_thread_id, text)

    async def broadcast_absorption(self, text: str | TelegramMessage) -> None:
        await self._send_to_topic(self.absorption_thread_id, text)

    async def broadcast_sweep(self, text: str | TelegramMessage) -> None:
        await self._send_to_topic(self.absorption_thread_id, text)

    async def broadcast_svi_alert(self, text: str | TelegramMessage) -> None:
        await self.broadcast_svi(text)

    async def broadcast_uoa(self, text: str | TelegramMessage) -> None:
        await self._send_to_topic(self.uoa_thread_id, text)

    async def broadcast_brief_alert(self, text: str | TelegramMessage) -> None:
        await self._send_to_topic(self.briefs_thread_id, text, allow_in_observe=True)

    async def broadcast_brief(self, text: str | TelegramMessage) -> bool:
        if isinstance(text, TelegramMessage):
            return await self._send_to_topic(self.briefs_thread_id, text, allow_in_observe=True)
        return await self._send_to_topic(
            self.briefs_thread_id,
            format_brief_message(text, title=self.brief_title),
            allow_in_observe=True,
        )

    async def broadcast_news(self, text: str | TelegramMessage) -> None:
        await self._send_to_topic(self.news_thread_id, text)

    async def broadcast_monitoring(
        self, text: str | TelegramMessage, *, severity: str | None = None
    ) -> None:
        # Criticals get their own topic when one is configured; everything else,
        # heartbeats included, stays in the monitoring topic. An unconfigured
        # topic falls back rather than suppressing the page.
        if severity == "CRITICAL" and self.monitoring_critical_thread_id:
            await self._send_to_topic(self.monitoring_critical_thread_id, text)
            return
        await self._send_to_topic(self.monitoring_thread_id, text)

    async def broadcast_to_all_threads(self, text: str | TelegramMessage) -> None:
        """Send a message to every DISTINCT topic thread in the supergroup.

        The list below is of categories, not of topics, and nothing requires the
        two to be one-to-one: the delivery whitelist is free to point several
        categories at one topic id. Under the three profiles shipped today none
        of them do, so the dedup is dormant; it is here because the first draft
        of the ES/NQ fix pointed six categories at the Signals topic and this
        method then delivered every market-open notice there seven times.

        ``None`` is skipped rather than deduped: it is a category the delivery
        whitelist suppresses, so it can never send, and passing it through would
        only buy a pointless throttle sleep.
        """
        thread_ids = [
            self.signals_thread_id,
            self.liquidity_thread_id,
            self.key_levels_thread_id,
            self.svi_thread_id,
            self.delta_thread_id,
            self.liquidity_marker_thread_id,
            self.hedging_thread_id,
            self.large_trades_thread_id,
            self.absorption_thread_id,
            self.monitoring_thread_id,
            self.uoa_thread_id,
            self.briefs_thread_id,
            self.news_thread_id,
        ]
        seen: set[int] = set()
        for tid in thread_ids:
            if tid is None or tid in seen:
                continue
            seen.add(tid)
            await self._send_to_topic(tid, text)
            await asyncio.sleep(0.1)

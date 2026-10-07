from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from booksmart.core.active_instrument import contract_symbol
from booksmart.core.types import Side, SignalHorizon, TradeEvent
from booksmart.indicators.concentration import ConcentrationConfig, MetaOrderClusterer
from booksmart.indicators.liquidity.session_references import day_bounds, trading_day

from .config import LargeTradeConfig
from .study import RETENTION, build_study
from .types import LargeTradeAlert, LargeTradeFollowThroughAlert


@dataclass
class _FollowThroughWindow:
    instrument: str
    side: Side
    stage: str
    window_start: datetime
    window_seconds: float
    threshold: int
    originating_trade_id: str
    signal_horizon: SignalHorizon = SignalHorizon.SESSION
    volume_total: int = 0
    opposite_volume_total: int = 0
    contributing_trades: int = 0
    fired: bool = False

    @property
    def window_end(self) -> datetime:
        return self.window_start + timedelta(seconds=self.window_seconds)

    @property
    def net_volume(self) -> int:
        return self.volume_total - self.opposite_volume_total


class LargeTradeTracker:
    def __init__(
        self,
        config: LargeTradeConfig | None = None,
        concentration_config: ConcentrationConfig | None = None,
    ) -> None:
        self.config = config or LargeTradeConfig()
        # Template-fed (env > template > default) with the per-site burst-continuation
        # args (price_anchor="last", close_on_opposite=False) preserved. When unset,
        # falls back to the historical bare construction.
        self._concentration_config = concentration_config or ConcentrationConfig(
            price_anchor="last", close_on_opposite=False
        )
        self._recent_alerts: deque[LargeTradeAlert] = deque(maxlen=self.config.recent_alert_limit)
        # Bounded by age and kept across reset_session(): the study's windows span resets.
        self._prints: deque[LargeTradeAlert] = deque()
        self._recent_followthroughs: deque[LargeTradeFollowThroughAlert] = deque(
            maxlen=self.config.recent_alert_limit
        )
        self._pending_followthroughs: deque[LargeTradeFollowThroughAlert] = deque(
            maxlen=self.config.recent_alert_limit * 4
        )
        self._active_followthroughs: dict[tuple[str, Side, str], _FollowThroughWindow] = {}
        self._last_seen_trade: TradeEvent | None = None
        self._trades_seen = 0
        self._alerts_fired = 0
        self._followthroughs_fired = 0
        self._clusterer = MetaOrderClusterer(self._concentration_config)

    def reset_session(self) -> None:
        self._recent_alerts.clear()
        self._recent_followthroughs.clear()
        self._pending_followthroughs.clear()
        self._active_followthroughs.clear()
        self._last_seen_trade = None
        self._trades_seen = 0
        self._alerts_fired = 0
        self._followthroughs_fired = 0
        self._clusterer.reset()

    @property
    def threshold_contracts(self) -> int:
        return self.config.threshold_contracts

    def set_threshold_contracts(self, threshold_contracts: int) -> None:
        self.config = LargeTradeConfig(
            threshold_contracts=threshold_contracts,
            recent_alert_limit=self.config.recent_alert_limit,
            followthrough_1m_threshold=self.config.followthrough_1m_threshold,
            followthrough_5m_threshold=self.config.followthrough_5m_threshold,
            followthrough_1m_window_seconds=self.config.followthrough_1m_window_seconds,
            followthrough_5m_window_seconds=self.config.followthrough_5m_window_seconds,
            study_min_prints=self.config.study_min_prints,
            study_lean_share=self.config.study_lean_share,
        )
        self._recent_alerts = deque(self._recent_alerts, maxlen=self.config.recent_alert_limit)
        self._recent_followthroughs = deque(
            self._recent_followthroughs,
            maxlen=self.config.recent_alert_limit,
        )
        self._clusterer = MetaOrderClusterer(self._concentration_config)

    def seed_recent_alerts(self, alerts: list[LargeTradeAlert]) -> None:
        for alert in alerts:
            self._recent_alerts.append(alert)

    def seed_prints(self, prints: list[LargeTradeAlert]) -> None:
        """Restore stored prints, oldest first, that predate the ones already held."""
        first_held = self._prints[0].alert_timestamp if self._prints else None
        older = [p for p in prints if first_held is None or p.alert_timestamp < first_held]
        self._prints.extendleft(reversed(older))

    def on_trade(self, trade: TradeEvent) -> LargeTradeAlert | None:
        self._trades_seen += 1
        self._last_seen_trade = trade
        self._expire_followthroughs(trade.exchange_timestamp)
        self._clusterer.observe(
            side=trade.side,
            price=trade.price,
            volume=trade.volume,
            timestamp=trade.exchange_timestamp,
        )
        alert = None

        # Contribute to PRE-EXISTING follow-through windows before this trade opens
        # any window of its own, so a triggering print never counts toward the window
        # it creates (that window starts at volume_total=0).
        self._accumulate_followthroughs(trade)

        if trade.volume >= self.config.threshold_contracts:
            meta_order = self._clusterer.active_meta_order(trade.side)
            alert = LargeTradeAlert(
                instrument=trade.instrument,
                alert_timestamp=trade.exchange_timestamp,
                threshold_contracts=self.config.threshold_contracts,
                trade_volume=trade.volume,
                side=trade.side,
                price=trade.price,
                trade_id=trade.trade_id,
                meta_order_volume=meta_order["volume"] if meta_order else 0,
                meta_order_prints=meta_order["prints"] if meta_order else 0,
                meta_order_duration_seconds=(meta_order["duration_seconds"] if meta_order else 0.0),
                meta_order_concentration=self._clusterer.concentration(trade.side),
            )
            self._recent_alerts.append(alert)
            self._prints.append(alert)
            while self._prints[0].alert_timestamp <= alert.alert_timestamp - RETENTION:
                self._prints.popleft()
            self._alerts_fired += 1
            self._ensure_followthrough_windows(alert)

        return alert

    def drain_followthrough_alerts(self) -> list[LargeTradeFollowThroughAlert]:
        alerts = list(self._pending_followthroughs)
        self._pending_followthroughs.clear()
        return alerts

    def get_state(self, instrument: str | None = None, *, now: datetime) -> dict[str, Any]:
        reference_time = now
        self._expire_followthroughs(reference_time)
        # Alerts carry the bare contract ("GCQ6"); callers pass the
        # exchange-qualified form ("GCQ6:COMEX"). Compared raw these never
        # match, which reads as "no large trades" rather than as an error —
        # see contract_symbol() and bug register S06/B22.
        want = contract_symbol(instrument)
        alerts = [
            alert
            for alert in self._recent_alerts
            if want is None or contract_symbol(alert.instrument) == want
        ]
        last_alert = alerts[-1] if alerts else None
        last_alert_age_seconds = None
        if last_alert is not None:
            last_alert_age_seconds = max(
                0.0,
                (reference_time - last_alert.alert_timestamp).total_seconds(),
            )

        last_seen_trade = self._last_seen_trade
        if last_seen_trade is not None and want is not None:
            if contract_symbol(last_seen_trade.instrument) != want:
                last_seen_trade = None

        prints = [
            p
            for p in self._prints
            if p.alert_timestamp > reference_time - RETENTION
            and p.trade_volume >= self.config.threshold_contracts
            and (want is None or contract_symbol(p.instrument) == want)
        ]

        return {
            "threshold_contracts": self.config.threshold_contracts,
            "trades_seen": self._trades_seen,
            "alerts_fired": self._alerts_fired,
            "followthroughs_fired": self._followthroughs_fired,
            "recent_alerts": [self._alert_to_dict(alert) for alert in alerts],
            "last_alert_age_seconds": last_alert_age_seconds,
            "last_seen_trade_volume": last_seen_trade.volume if last_seen_trade else None,
            "last_seen_trade_side": last_seen_trade.side.value if last_seen_trade else None,
            "last_seen_trade_price": last_seen_trade.price if last_seen_trade else None,
            "signal_horizon": "SESSION",
            "active_followthrough_windows": [
                self._window_to_dict(window)
                for window in self._active_followthroughs.values()
                if want is None or contract_symbol(window.instrument) == want
            ],
            "recent_followthroughs": [
                self._followthrough_to_dict(alert)
                for alert in self._recent_followthroughs
                if want is None or contract_symbol(alert.instrument) == want
            ],
            "study": build_study(
                prints,
                now=reference_time,
                session_start=day_bounds(trading_day(reference_time))[0],
                last_price=last_seen_trade.price if last_seen_trade else None,
                floor=self.config.threshold_contracts,
                min_prints=self.config.study_min_prints,
                lean_share=self.config.study_lean_share,
                burst_gap_seconds=self._concentration_config.burst_timeout_seconds,
            ),
        }

    def _expire_followthroughs(self, now: datetime) -> None:
        expired_keys = [
            key for key, window in self._active_followthroughs.items() if now > window.window_end
        ]
        for key in expired_keys:
            del self._active_followthroughs[key]

    def _ensure_followthrough_windows(self, alert: LargeTradeAlert) -> None:
        specs = (
            (
                "1m",
                self.config.followthrough_1m_window_seconds,
                self.config.followthrough_1m_threshold,
            ),
            (
                "5m",
                self.config.followthrough_5m_window_seconds,
                self.config.followthrough_5m_threshold,
            ),
        )
        for stage, window_seconds, threshold in specs:
            key = (alert.instrument, alert.side, stage)
            if key in self._active_followthroughs:
                continue
            self._active_followthroughs[key] = _FollowThroughWindow(
                instrument=alert.instrument,
                side=alert.side,
                stage=stage,
                window_start=alert.alert_timestamp,
                window_seconds=window_seconds,
                threshold=threshold,
                originating_trade_id=alert.trade_id,
                signal_horizon=alert.signal_horizon,
            )

    def _accumulate_followthroughs(self, trade: TradeEvent) -> None:
        for window in list(self._active_followthroughs.values()):
            if window.instrument != trade.instrument:
                continue
            if trade.exchange_timestamp < window.window_start:
                continue
            if trade.exchange_timestamp > window.window_end:
                continue

            if window.side != trade.side:
                window.opposite_volume_total += trade.volume
            else:
                window.volume_total += trade.volume
                window.contributing_trades += 1
            if window.fired or window.net_volume <= window.threshold:
                continue

            window.fired = True
            alert = LargeTradeFollowThroughAlert(
                instrument=window.instrument,
                side=window.side,
                stage=window.stage,
                window_start=window.window_start,
                window_end=window.window_end,
                triggered_at=trade.exchange_timestamp,
                threshold=window.threshold,
                volume_total=window.volume_total,
                opposite_volume_total=window.opposite_volume_total,
                net_volume=window.net_volume,
                contributing_trades=window.contributing_trades,
                originating_trade_id=window.originating_trade_id,
                window_seconds=window.window_seconds,
            )
            self._pending_followthroughs.append(alert)
            self._recent_followthroughs.append(alert)
            self._followthroughs_fired += 1

    @staticmethod
    def _alert_to_dict(alert: LargeTradeAlert) -> dict[str, Any]:
        return {
            "instrument": alert.instrument,
            "alert_timestamp": alert.alert_timestamp.isoformat(),
            "threshold_contracts": alert.threshold_contracts,
            "trade_volume": alert.trade_volume,
            "side": alert.side.value,
            "price": alert.price,
            "trade_id": alert.trade_id,
            "signal_horizon": alert.signal_horizon.value,
            "meta_order_volume": alert.meta_order_volume,
            "meta_order_prints": alert.meta_order_prints,
            "meta_order_duration_seconds": alert.meta_order_duration_seconds,
            "meta_order_concentration": alert.meta_order_concentration,
        }

    @staticmethod
    def _followthrough_to_dict(alert: LargeTradeFollowThroughAlert) -> dict[str, Any]:
        return {
            "instrument": alert.instrument,
            "side": alert.side.value,
            "stage": alert.stage,
            "window_start": alert.window_start.isoformat(),
            "window_end": alert.window_end.isoformat(),
            "triggered_at": alert.triggered_at.isoformat(),
            "threshold": alert.threshold,
            "volume_total": alert.volume_total,
            "opposite_volume_total": alert.opposite_volume_total,
            "net_volume": alert.net_volume,
            "contributing_trades": alert.contributing_trades,
            "originating_trade_id": alert.originating_trade_id,
            "signal_horizon": alert.signal_horizon.value,
            "window_seconds": alert.window_seconds,
        }

    @staticmethod
    def _window_to_dict(window: _FollowThroughWindow) -> dict[str, Any]:
        return {
            "instrument": window.instrument,
            "side": window.side.value,
            "stage": window.stage,
            "window_start": window.window_start.isoformat(),
            "window_end": window.window_end.isoformat(),
            "threshold": window.threshold,
            "volume_total": window.volume_total,
            "opposite_volume_total": window.opposite_volume_total,
            "net_volume": window.net_volume,
            "contributing_trades": window.contributing_trades,
            "originating_trade_id": window.originating_trade_id,
            "fired": window.fired,
            "signal_horizon": window.signal_horizon.value,
            "window_seconds": window.window_seconds,
        }

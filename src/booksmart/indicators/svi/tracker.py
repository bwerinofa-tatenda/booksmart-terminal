"""Signed Volume Imbalance tracker."""

from __future__ import annotations

import logging
import math
from collections import deque
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from ...core.types import (
    Side,
    SignalHorizon,
    SVIAlert,
    SVIUpdate,
    TradeEvent,
    classify_horizon,
)
from .config import SVIConfig

logger = logging.getLogger(__name__)

FLOW_REGIMES = {
    "WARMING_UP",
    "TRENDING_LONG",
    "TRENDING_SHORT",
    "DRIFT_LONG",
    "DRIFT_SHORT",
    "ABSORBING",
    "CHOPPY",
    "NEUTRAL",
}
_REGIME_RANK = {
    "WARMING_UP": 0,
    "NEUTRAL": 0,
    "CHOPPY": 0,
    "DRIFT_LONG": 0,
    "DRIFT_SHORT": 0,
    "ABSORBING": 2,
    "TRENDING_LONG": 3,
    "TRENDING_SHORT": 3,
}
# Floor on dispersion so a perfectly coherent (zero-dispersion) window yields a
# large finite SNR instead of dividing by zero.
_SNR_EPSILON = 1e-9
_DRIFT_MIN_EPSILON = 0.02
# Window for the published buy/sell composition. A module constant rather than a
# config field on purpose: SVIConfig is pinned by a write-once golden snapshot, so
# a new field costs a deliberate gate break, and the value is product-blind by
# design. Three buckets is three buckets everywhere; what that buys in minutes
# differs by product because the clock is volume, not time.
_COMPOSITION_BUCKETS = 3


@dataclass
class _VolumeBucket:
    start_time: datetime | None = None
    end_time: datetime | None = None
    buy_volume: int = 0
    sell_volume: int = 0
    start_price: float = 0.0
    end_price: float = 0.0
    trade_count: int = 0

    @property
    def total_volume(self) -> int:
        return self.buy_volume + self.sell_volume

    @property
    def signed_volume(self) -> int:
        return self.buy_volume - self.sell_volume

    @property
    def signed_imbalance(self) -> float:
        total = self.total_volume
        if total == 0:
            return 0.0
        return self.signed_volume / total

    @property
    def duration_seconds(self) -> float:
        if self.start_time and self.end_time:
            return max((self.end_time - self.start_time).total_seconds(), 0.0)
        return 0.0

    @property
    def price_return(self) -> float:
        if self.start_price == 0.0 or self.end_price == 0.0:
            return 0.0
        return self.end_price - self.start_price


class SVITracker:
    def __init__(self, event_bus: Any, config: SVIConfig | None = None) -> None:
        self.event_bus = event_bus
        self.config = config or SVIConfig()
        self._current_bucket = _VolumeBucket()
        self._completed_buckets: deque[_VolumeBucket] = deque(
            maxlen=max(self.config.long_window, 200)
        )
        self._ema: float | None = None
        self._weighted_short: float | None = None
        self._cum_signed_volume: int = 0
        self._total_buckets_completed: int = 0
        # Confirmed-regime machine (D3): the per-bucket classifier output is the
        # instant regime; the published flow_regime is the confirmed regime,
        # which only changes once a pending label holds for k consecutive closes.
        self._confirmed_regime: str = "WARMING_UP"
        self._pending_regime: str | None = None
        self._pending_count: int = 0
        self._pending_started_at: datetime | None = None
        self._confirmed_started_at: datetime | None = None
        self._last_alert_ts: datetime | None = None
        # Bumped by reset_session(); _close_bucket abandons its post-await tail
        # if the generation changed mid-flight (D8).
        self._reset_generation: int = 0
        self._last_update: SVIUpdate | None = None

    async def on_trade(self, trade: TradeEvent) -> None:
        """Ingest one trade and close buckets as volume thresholds are reached.

        Single-caller invariant: a single sequential dispatcher must drive this
        method; concurrent callers are unsupported. ``reset_session()`` may fire
        synchronously (feed reconnect) from a handler awaited inside
        ``_close_bucket``; the reset-generation guard there protects against the
        resumed tail clobbering fresh state (D8).
        """
        bucket = self._current_bucket
        if bucket.start_time is None:
            bucket.start_time = trade.exchange_timestamp
            bucket.start_price = trade.price
        if trade.side == Side.BUY:
            bucket.buy_volume += trade.volume
        else:
            bucket.sell_volume += trade.volume
        bucket.trade_count += 1
        bucket.end_price = trade.price
        while self._current_bucket.total_volume >= self.config.bucket_volume:
            await self._close_bucket(trade.exchange_timestamp, trade.instrument, trade.side)

    async def _close_bucket(self, timestamp: datetime, instrument: str, last_side: Side) -> None:
        gen = self._reset_generation
        bucket = self._current_bucket
        bucket.end_time = timestamp
        overflow = bucket.total_volume - self.config.bucket_volume
        next_buy = 0
        next_sell = 0
        if overflow > 0:
            if last_side == Side.BUY:
                bucket.buy_volume -= overflow
                next_buy = overflow
            else:
                bucket.sell_volume -= overflow
                next_sell = overflow

        self._completed_buckets.append(bucket)
        self._cum_signed_volume += bucket.signed_volume
        self._total_buckets_completed += 1

        recent = list(self._completed_buckets)[-self.config.long_window :]
        imbs = [b.signed_imbalance for b in recent]
        signed_pressure_short = self._signed_pressure(self.config.short_window)
        signed_pressure_long = self._signed_pressure(self.config.long_window)
        weighted_alpha = 2.0 / (self.config.short_window + 1.0)
        self._weighted_short = self._ema_update(
            self._weighted_short, bucket.signed_imbalance, weighted_alpha
        )
        if self.config.ema_enabled:
            alpha = 2.0 / (self.config.ema_span + 1.0)
            self._ema = self._ema_update(self._ema, bucket.signed_imbalance, alpha)
        else:
            self._ema = None

        persistence_lag_k = self._autocorr_profile(imbs, self.config.k_persistence)
        persistence_lag1 = persistence_lag_k[0] if persistence_lag_k else 0.0
        signs = [_sign(value) for value in imbs]
        divergence_recent = list(self._completed_buckets)[-self.config.snr_window :]
        divergence_pressure = self._signed_pressure(self.config.snr_window)
        price_return_divergence_window = self._price_return(self.config.snr_window)
        # Per-bucket price moves over the divergence window, gap-inclusive: the first
        # term is the opening bucket's own return; subsequent terms bridge each
        # close to the next (telescopes to the window span when nonzero).
        price_moves = [divergence_recent[0].price_return] + [
            b.end_price - prev.end_price
            for prev, b in zip(divergence_recent, divergence_recent[1:], strict=False)
        ]
        # Population sd of per-bucket moves times sqrt(n) estimates the
        # window-span sd; the divergence counter-move floor scales with it.
        realized_span_sd = self._dispersion(price_moves) * math.sqrt(len(price_moves))
        min_move_eff = max(
            self.config.divergence_min_price_move,
            self.config.divergence_vol_scale * realized_span_sd,
        )
        pressure_price_divergence = _is_divergent(
            divergence_pressure,
            price_return_divergence_window,
            self.config.divergence_threshold,
            min_move_eff,
        )
        lead_corr_k = self._lead_corr(
            imbs,
            [b.price_return for b in recent],
            self.config.k_lead,
        )
        snr_imbs = [
            bucket.signed_imbalance
            for bucket in list(self._completed_buckets)[-self.config.snr_window :]
        ]
        signed_pressure_snr = self._signed_pressure(self.config.snr_window)
        snr = signed_pressure_snr / max(self._dispersion(snr_imbs), _SNR_EPSILON)
        snr = max(-99.9999, min(99.9999, snr))
        metrics = {
            "buckets_completed": self._total_buckets_completed,
            "signed_pressure_short": signed_pressure_short,
            "signed_pressure_long": signed_pressure_long,
            "weighted_short": self._weighted_short,
            "divergence_pressure": divergence_pressure,
            "snr": snr,
            "sign_flip_rate": self._sign_flip_rate(signs),
            "persistence_lag1": persistence_lag1,
            "pressure_price_divergence": pressure_price_divergence,
        }
        instant = self._classify_regime(metrics, self.config)
        # Confirmed-regime machine (D3): advance the pending counter, then confirm
        # once the pending label has held for the required number of closes. The
        # returned alert (if any) still needs horizon/window fields stamped below.
        alert: SVIAlert | None = self._advance_regime_machine(
            instant,
            timestamp,
            instrument,
            signed_pressure_short,
            persistence_lag1,
            snr,
        )

        regime_age_seconds = (
            max((timestamp - self._confirmed_started_at).total_seconds(), 0.0)
            if self._confirmed_started_at is not None
            else 0.0
        )
        window_seconds = sum(b.duration_seconds for b in recent)
        fill_pct = min(
            1.0, self._total_buckets_completed / float(max(1, self.config.long_window))
        )
        if self._confirmed_regime == "WARMING_UP":
            horizon = SignalHorizon.TACTICAL
        else:
            horizon = classify_horizon(regime_age_seconds)
        update = SVIUpdate(
            instrument=instrument,
            timestamp=timestamp,
            bucket_volume=self.config.bucket_volume,
            buckets_completed=self._total_buckets_completed,
            bucket_duration_seconds=bucket.duration_seconds,
            signed_imbalance=bucket.signed_imbalance,
            signed_pressure_short=signed_pressure_short,
            signed_pressure_long=signed_pressure_long,
            signed_pressure_ema=self._ema,
            composition_buy_pct=self._composition_buy_pct(),
            cum_signed_volume=self._cum_signed_volume,
            persistence_lag1=persistence_lag1,
            persistence_lag_k=persistence_lag_k,
            run_length=self._run_length(signs),
            sign_flip_rate=metrics["sign_flip_rate"],
            imbalance_dispersion=self._dispersion(imbs),
            lead_corr_k=lead_corr_k,
            pressure_price_divergence=pressure_price_divergence,
            flow_regime=self._confirmed_regime,
            signal_horizon=horizon,
            window_seconds=round(window_seconds, 2),
            sample_count=len(recent),
            window_fill_pct=round(fill_pct, 4),
            snr=snr,
            instant_regime=instant,
            regime_age_seconds=round(regime_age_seconds, 2),
        )
        self._last_update = update
        await self.event_bus.publish(update)
        if self._reset_generation != gen:
            logger.info("SVI reset during bucket close; abandoning in-flight close")
            return
        if alert is not None:
            alert.signal_horizon = horizon
            alert.window_seconds = update.window_seconds
            alert.regime_age_seconds = update.regime_age_seconds
            await self.event_bus.publish(alert)
            if self._reset_generation != gen:
                logger.info("SVI reset during bucket close; abandoning in-flight close")
                return

        if self._total_buckets_completed % 5 == 0:
            logger.info(
                "SVI diag bucket #%d: buy=%d sell=%d signed_imbalance=%.3f dur=%.1fs "
                "trades=%d short=%.3f long=%.3f snr=%.3f instant=%s confirmed=%s",
                self._total_buckets_completed,
                bucket.buy_volume,
                bucket.sell_volume,
                bucket.signed_imbalance,
                bucket.duration_seconds,
                bucket.trade_count,
                signed_pressure_short,
                signed_pressure_long,
                snr,
                instant,
                self._confirmed_regime,
            )

        next_bucket = _VolumeBucket(buy_volume=next_buy, sell_volume=next_sell)
        if overflow > 0:
            next_bucket.start_time = timestamp
            next_bucket.start_price = bucket.end_price
            next_bucket.end_price = bucket.end_price
        self._current_bucket = next_bucket

    def _advance_regime_machine(
        self,
        instant: str,
        timestamp: datetime,
        instrument: str,
        signed_pressure_short: float,
        persistence_lag1: float,
        snr: float,
    ) -> SVIAlert | None:
        """Advance the confirmation machine and return an SVIAlert on a confirmed
        transition (caller stamps horizon/window fields and publishes), else None.

        Directional labels confirm by LONG/SHORT family so DRIFT/TRENDING
        oscillation does not reset uninterrupted directional evidence. A newly
        confirmed family enters as DRIFT; TRENDING still requires the escalation
        count. State always updates on confirmation; cooldown only gates alerts.

        The confirmation count is the ONLY hysteresis here, and that is a ruling
        rather than an omission. A branch used to sit at the top of this method
        holding a confirmed DRIFT through a NEUTRAL close when the 50-bucket
        pressure was still directional and the 10-bucket pressure had not turned.
        It was deleted 2026-08-13, and with it this method's `signed_pressure_long`
        parameter. That statistic is NOT retired: `_classify_regime` still reads it
        at `aligned = flat_short * long > 0`, which gates ABSORBING, and
        `signals/trigger.py` still reads it for the 0.25 extremes pool. Only this
        method stopped using it. Three measurements, all over 30 days of
        production across four contracts, and each one alone is sufficient:

        * Its two conditions were a contradiction ANDed with a tautology. On the
          186 rows where it was consulted, the 50-bucket test passed 0 times (its
          gate is `neutral_threshold`, 0.05, and the field's maximum there was
          0.0487; the 50-bucket window is about 2.1x narrower by construction, so
          a threshold sized for the 10-bucket field is unreachable on it) and the
          not-turned test passed 186 times, because a close already classified
          NEUTRAL cannot carry strong opposite pressure.
        * The case it was built for is close to absent. Of 103 quiet runs that
          began under a running DRIFT, only 9 were exactly three closes long; 56
          ran five or longer. Quiet under a DRIFT does not blink, it persists.
        * Being in the state carries no forward information. Continuation of flow
          ran 0.350 to 0.619 against a control of 0.371 to 0.557, both signs; and
          continuation of PRICE at 15 and 30 minutes ran 0.417 to 0.636 against a
          control of 0.449 to 0.566, again both signs. So no statistic put here
          would be a predictor, and a count is an honest policy knob where a
          predictor is not.

        Re-adding a gate on a stored statistic needs new evidence, not a new
        threshold. The measurements are in `docs/market-dynamics-ledger.md` 2.7
        and 2.9.
        """
        confirmed_family = _direction_family(self._confirmed_regime)
        instant_family = _direction_family(instant)
        directional_family_change = (
            instant_family is not None and instant_family != confirmed_family
        )

        if instant == self._confirmed_regime:
            self._pending_regime = None
            self._pending_count = 0
            self._pending_started_at = None
            return None
        pending_label = instant_family if directional_family_change else instant
        if pending_label == self._pending_regime:
            self._pending_count += 1
        else:
            self._pending_regime = pending_label
            self._pending_count = 1
            self._pending_started_at = timestamp

        confirmed = self._confirmed_regime
        if confirmed == "WARMING_UP":
            need = 1
        elif not directional_family_change and _REGIME_RANK[instant] > _REGIME_RANK[confirmed]:
            need = self.config.confirmation_buckets_escalation
        else:
            need = self.config.confirmation_buckets_default
        if self._pending_count < need:
            return None

        previous = self._confirmed_regime
        count = self._pending_count
        resolved = (
            f"DRIFT_{instant_family}"
            if directional_family_change and instant_family is not None
            else instant
        )
        self._confirmed_regime = resolved
        self._confirmed_started_at = self._pending_started_at
        self._pending_regime = None
        self._pending_count = 0
        self._pending_started_at = None

        # Silent adoption out of warm-up into a neutral-rank regime.
        if previous == "WARMING_UP" and _REGIME_RANK[resolved] == 0:
            return None
        # Cooldown backstop: suppress only non-escalating alerts (state already
        # updated, so the next alert's previous_regime stays truthful).
        if (
            self._last_alert_ts is not None
            and (timestamp - self._last_alert_ts).total_seconds() < self.config.cooldown_seconds
            and _REGIME_RANK[resolved] <= _REGIME_RANK[previous]
        ):
            return None

        self._last_alert_ts = timestamp
        message = (
            f"SVI regime changed from {previous} to {resolved}: "
            f"short={signed_pressure_short:+.3f}, lag1={persistence_lag1:+.3f}, "
            f"snr={snr:+.3f}, confirmed over {count} buckets"
        )
        return SVIAlert(
            instrument=instrument,
            timestamp=timestamp,
            flow_regime=resolved,
            previous_regime=previous,
            signed_pressure_short=signed_pressure_short,
            persistence_lag1=persistence_lag1,
            message=message,
        )

    def _signed_pressure(self, window: int) -> float:
        buckets = list(self._completed_buckets)[-window:]
        if not buckets:
            return 0.0
        return sum(bucket.signed_imbalance for bucket in buckets) / len(buckets)

    def _composition_buy_pct(self) -> float | None:
        """Share of the last ``_COMPOSITION_BUCKETS`` buckets' volume that bought.

        Only CLOSED buckets count. The bucket still filling contributes nothing,
        which is the property worth knowing: on gold a bucket takes minutes, so
        the reading is deliberately a few minutes stale rather than jumping on
        every print. ``None`` until one has closed, because 0.0 and 0.5 are both
        real readings and neither can double as "no data yet".

        **This is exactly ``(1 + _signed_pressure(3)) / 2``, measured, not
        assumed.** ``_close_bucket`` trims overflow back to ``bucket_volume``, so
        every closed bucket carries identical total volume and the sum-over-sum
        below coincides with the mean of the per-bucket buy shares. Do not
        describe it as volume-weighted in contrast to a mean; here the two are
        the same number. What makes it worth its own field is the WINDOW: no
        published pressure runs over three buckets (``short_window`` is 10 on
        gold, 50 for the long one), and the panel renders it as a buy/sell split
        rather than a signed number.
        """
        buckets = list(self._completed_buckets)[-_COMPOSITION_BUCKETS:]
        total = sum(bucket.total_volume for bucket in buckets)
        if total == 0:
            return None
        return sum(bucket.buy_volume for bucket in buckets) / total

    @staticmethod
    def _ema_update(prev: float | None, x: float, alpha: float) -> float:
        if prev is None:
            return x
        return alpha * x + (1.0 - alpha) * prev

    @staticmethod
    def _autocorr(buckets: list[float], lag: int) -> float:
        if lag <= 0 or len(buckets) <= lag:
            return 0.0
        x = buckets[:-lag]
        y = buckets[lag:]
        return _pearson(x, y)

    @classmethod
    def _autocorr_profile(cls, buckets: list[float], k_max: int) -> list[float]:
        return [cls._autocorr(buckets, lag) for lag in range(1, k_max + 1)]

    @staticmethod
    def _run_length(signs: list[int]) -> int:
        if not signs or signs[-1] == 0:
            return 0
        latest = signs[-1]
        count = 0
        for sign in reversed(signs):
            if sign != latest:
                break
            count += 1
        return count

    @staticmethod
    def _sign_flip_rate(signs: list[int]) -> float:
        nonzero = [sign for sign in signs if sign != 0]
        if len(nonzero) < 2:
            return 0.0
        flips = sum(1 for prev, cur in zip(nonzero, nonzero[1:], strict=False) if prev != cur)
        return flips / (len(nonzero) - 1)

    @staticmethod
    def _dispersion(buckets: list[float]) -> float:
        if len(buckets) < 2:
            return 0.0
        mean = sum(buckets) / len(buckets)
        variance = sum((value - mean) ** 2 for value in buckets) / len(buckets)
        return math.sqrt(variance)

    @staticmethod
    def _lead_corr(imbs: list[float], rets: list[float], k_lead: int) -> float:
        if k_lead <= 0 or len(imbs) <= k_lead or len(rets) != len(imbs):
            return 0.0
        future_returns = []
        for index in range(len(rets) - k_lead):
            future_returns.append(sum(rets[index + 1 : index + k_lead + 1]))
        return _pearson(imbs[: len(future_returns)], future_returns)

    @staticmethod
    def _classify_regime(metrics: dict[str, Any], cfg: SVIConfig) -> str:
        total = metrics["buckets_completed"]
        # Tiered availability: directional reads (NEUTRAL/DRIFT_*) light up at
        # directional_min_buckets; CHOPPY/TRENDING_* need a full warm-up window;
        # ABSORBING needs a full SNR window so its fixed-horizon divergence evidence
        # is not part-filled-window inflated.
        if total < cfg.directional_min_buckets:
            return "WARMING_UP"
        absorbing_ok = total >= cfg.snr_window
        chop_trend_ok = total >= cfg.warm_up_buckets
        flat_short = metrics["signed_pressure_short"]
        short = metrics.get("weighted_short", flat_short)
        long = metrics["signed_pressure_long"]
        snr = metrics["snr"]
        flip = metrics["sign_flip_rate"]
        lag1 = metrics["persistence_lag1"]
        aligned = flat_short * long > 0
        snr_aligned = _sign(short) == _sign(snr)
        # ABSORBING uses fixed SNR-window divergence evidence, but is deliberately
        # gated by flat short-window magnitude and short/long alignment so stale
        # long-window leans cannot fire it on currently quiet or reversing flow.
        if (
            metrics["pressure_price_divergence"]
            and absorbing_ok
            and abs(flat_short) > cfg.neutral_threshold
            and aligned
        ):
            return "ABSORBING"
        # Low short-pressure is the base gate for chop: directional flow
        # (|short| >= neutral_threshold) can never be CHOPPY. Within low-pressure flow,
        # either high flip rate or genuine anti-persistence marks it as chop.
        if (
            abs(flat_short) < cfg.neutral_threshold
            and chop_trend_ok
            and (flip > cfg.chop_threshold or lag1 < cfg.persistence_chop_threshold)
        ):
            return "CHOPPY"
        # TRENDING is pressure + SNR + recent SNR-window alignment (no lag-1
        # conjunct): lag-1
        # collapses on steady trends and would select waviness over strength.
        if short > cfg.neutral_threshold:
            if (
                chop_trend_ok
                and short > cfg.regime_pressure_threshold
                and snr > cfg.regime_snr_threshold
                and snr_aligned
            ):
                return "TRENDING_LONG"
            return "DRIFT_LONG"
        if short < -cfg.neutral_threshold:
            if (
                chop_trend_ok
                and short < -cfg.regime_pressure_threshold
                and snr < -cfg.regime_snr_threshold
                and snr_aligned
            ):
                return "TRENDING_SHORT"
            return "DRIFT_SHORT"
        if (
            chop_trend_ok
            and abs(short) >= _DRIFT_MIN_EPSILON
            and abs(short) < cfg.regime_pressure_threshold
            and abs(snr) >= cfg.snr_drift_threshold
            and snr_aligned
        ):
            return "DRIFT_LONG" if short > 0 else "DRIFT_SHORT"
        return "NEUTRAL"

    async def get_current_state(self, instrument: str) -> dict:
        fill_pct = self._current_bucket.total_volume / self.config.bucket_volume
        if self._last_update is None:
            return {
                "instrument": instrument,
                "bucket_volume": self.config.bucket_volume,
                # Published so consumers grade warm-up against THIS product's
                # threshold instead of carrying their own copy of it (T11).
                # From config on both branches, not from the update: it is a
                # configured constant, not a per-bucket measurement.
                "warm_up_buckets": self.config.warm_up_buckets,
                "buckets_completed": self._total_buckets_completed,
                "current_bucket_fill_pct": round(min(fill_pct, 1.0), 3),
                "bucket_duration_seconds": 0.0,
                "signed_imbalance": 0.0,
                "signed_pressure_short": 0.0,
                "signed_pressure_long": 0.0,
                "signed_pressure_ema": None,
                # Computed, not a literal None like the zeros around it. The
                # method owns the empty-window answer, so this branch cannot
                # drift away from it, and the method's own guard stays reachable
                # from a test instead of being unkillable dead code.
                "composition_buy_pct": self._composition_buy_pct(),
                "cum_signed_volume": self._cum_signed_volume,
                "persistence_lag1": 0.0,
                "persistence_lag_k": [0.0 for _ in range(self.config.k_persistence)],
                "run_length": 0,
                "sign_flip_rate": 0.0,
                "imbalance_dispersion": 0.0,
                "lead_corr_k": 0.0,
                "pressure_price_divergence": False,
                "flow_regime": "WARMING_UP",
                "signal_horizon": SignalHorizon.TACTICAL.value,
                "window_seconds": 0.0,
                "window_fill_pct": 0.0,
                "snr": 0.0,
                "instant_regime": "WARMING_UP",
                "regime_age_seconds": 0.0,
                "last_update_timestamp": None,
            }
        update = self._last_update
        return {
            "instrument": instrument,
            "bucket_volume": update.bucket_volume,
            "warm_up_buckets": self.config.warm_up_buckets,
            "buckets_completed": update.buckets_completed,
            "current_bucket_fill_pct": round(min(fill_pct, 1.0), 3),
            "bucket_duration_seconds": update.bucket_duration_seconds,
            "signed_imbalance": update.signed_imbalance,
            "signed_pressure_short": update.signed_pressure_short,
            "signed_pressure_long": update.signed_pressure_long,
            "signed_pressure_ema": update.signed_pressure_ema,
            "composition_buy_pct": update.composition_buy_pct,
            "cum_signed_volume": update.cum_signed_volume,
            "persistence_lag1": update.persistence_lag1,
            "persistence_lag_k": list(update.persistence_lag_k),
            "run_length": update.run_length,
            "sign_flip_rate": update.sign_flip_rate,
            "imbalance_dispersion": update.imbalance_dispersion,
            "lead_corr_k": update.lead_corr_k,
            "pressure_price_divergence": update.pressure_price_divergence,
            "flow_regime": update.flow_regime,
            "signal_horizon": update.signal_horizon.value,
            "window_seconds": update.window_seconds,
            "window_fill_pct": update.window_fill_pct,
            "snr": update.snr,
            "instant_regime": update.instant_regime,
            "regime_age_seconds": update.regime_age_seconds,
            "last_update_timestamp": update.timestamp.isoformat(),
        }

    async def get_recent_buckets(self, instrument: str, n: int = 10) -> list[dict]:
        buckets = list(self._completed_buckets)[-n:]
        return [
            {
                "instrument": instrument,
                "start_time": bucket.start_time.isoformat() if bucket.start_time else None,
                "end_time": bucket.end_time.isoformat() if bucket.end_time else None,
                "buy_volume": bucket.buy_volume,
                "sell_volume": bucket.sell_volume,
                "signed_imbalance": bucket.signed_imbalance,
                "duration_seconds": bucket.duration_seconds,
                "trade_count": bucket.trade_count,
                "start_price": bucket.start_price,
                "end_price": bucket.end_price,
            }
            for bucket in buckets
        ]

    def reset_session(self) -> None:
        # Bump the generation first so any _close_bucket awaiting mid-flight
        # abandons its post-await tail (D8) rather than clobbering fresh state.
        self._reset_generation += 1
        self._current_bucket = _VolumeBucket()
        self._completed_buckets.clear()
        self._ema = None
        self._weighted_short = None
        self._cum_signed_volume = 0
        self._total_buckets_completed = 0
        self._confirmed_regime = "WARMING_UP"
        self._pending_regime = None
        self._pending_count = 0
        self._pending_started_at = None
        self._confirmed_started_at = None
        self._last_alert_ts = None
        self._last_update = None
        logger.info("SVI tracker reset")

    def on_feed_gap(self) -> None:
        """Drop the in-flight bucket across a feed gap; keep every closed one.

        A reconnect — or the scheduled market break — interrupts the trade tape
        but does not end the session, and it does not invalidate buckets that
        already closed. Those are historical fact, so the warm-up count, the
        EMAs, the cumulative signed volume and the confirmed regime all survive.

        Only ``_current_bucket`` is discarded. It holds pre-gap volume and would
        otherwise keep filling from post-gap trades, yielding a single bucket
        that straddles the gap with its middle missing and ``start_price`` /
        ``end_price`` measured across it.

        Contrast ``reset_session()``, which a genuine CME session boundary and a
        contract roll still call: there the prior tape belongs to another session
        (or another instrument) and must not carry over.
        """
        # Same D8 hazard as reset_session: bump the generation FIRST so a
        # _close_bucket awaiting mid-flight abandons its post-await tail rather
        # than restoring carry volume into the bucket we are about to replace.
        self._reset_generation += 1
        self._current_bucket = _VolumeBucket()
        logger.info(
            "SVI feed gap — in-flight bucket dropped, %d completed buckets retained",
            self._total_buckets_completed,
        )

    def _price_return(self, window: int) -> float:
        buckets = list(self._completed_buckets)[-window:]
        if not buckets:
            return 0.0
        first_price = next((bucket.start_price for bucket in buckets if bucket.start_price > 0), 0.0)
        last_price = next((bucket.end_price for bucket in reversed(buckets) if bucket.end_price > 0), 0.0)
        if first_price == 0.0 or last_price == 0.0:
            return 0.0
        return last_price - first_price


def _pearson(x: list[float], y: list[float]) -> float:
    if len(x) != len(y) or len(x) < 2:
        return 0.0
    mean_x = sum(x) / len(x)
    mean_y = sum(y) / len(y)
    dx = [value - mean_x for value in x]
    dy = [value - mean_y for value in y]
    var_x = sum(value * value for value in dx)
    var_y = sum(value * value for value in dy)
    if var_x == 0.0 or var_y == 0.0:
        return 0.0
    # len(x) != len(y) already returned 0.0 above, so strict is free here and
    # keeps that guard load-bearing.
    return sum(
        left * right for left, right in zip(dx, dy, strict=True)
    ) / math.sqrt(var_x * var_y)


def _sign(value: float) -> int:
    if value > 0:
        return 1
    if value < 0:
        return -1
    return 0


def _direction_family(regime: str) -> str | None:
    if regime.endswith("_LONG"):
        return "LONG"
    if regime.endswith("_SHORT"):
        return "SHORT"
    return None


def _is_divergent(
    pressure: float, price_return: float, threshold: float, min_move: float
) -> bool:
    if abs(pressure) <= threshold:
        return False
    if pressure > 0:
        return price_return <= -min_move
    return price_return >= min_move

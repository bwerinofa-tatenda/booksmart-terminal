"""Measurement-only price-path observer (Plan 4 §1.11).

``SignalPathSampler`` is a PURE, total state machine that reconstructs where an
emitted signal's price actually went AFTER an observed entry-zone activation. It
computes MFE/MAE from the activation price (never the LLM midpoint), records
first-cross times for each ladder target, and assigns exactly one terminal
reason per signal. It is telemetry ONLY: it never changes signal ``status``,
target ``hit`` flags, confidence, decisions, or events, and it emits no market
data. There is no feed subscription and no repository / EventBus import here —
the orchestrator owns persistence (via the existing ``update_signal_payload``)
and wires this observer at the once-per-second ``check_signal_levels`` seam.

State lives under ``signal["placement_path"]`` and is a plain JSON-serialisable
dict so it rides the existing signal payload with no table / migration. Every
method is defensive: a malformed path, a non-numeric price, or a missing field
yields a no-op outcome rather than raising, so the observer can never break the
hot feed loop.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

# Locked constants (§1.10 "Common"): the measurement horizon and the pending
# activation timeout are both 60 minutes; the flush cadence is 60 seconds. These
# are module constants, not environment configuration.
PATH_VERSION = 1
HORIZON_SECONDS = 3600
ACTIVATION_TIMEOUT_SECONDS = 3600
FLUSH_SECONDS = 60

STATE_PENDING = "PENDING_ENTRY"
STATE_ACTIVE = "ACTIVE"
STATE_TERMINAL = "TERMINAL"

# Terminal reasons (§1.11 precedence order).
TERMINAL_STOP_HIT = "STOP_HIT"
TERMINAL_TARGET_LADDER_COMPLETE = "TARGET_LADDER_COMPLETE"
TERMINAL_INVALIDATION = "INVALIDATION"
TERMINAL_REVERSED = "REVERSED"
TERMINAL_HORIZON = "HORIZON_60M"
TERMINAL_ENTRY_NOT_TOUCHED = "ENTRY_NOT_TOUCHED"

_LIFECYCLE_TERMINALS = frozenset({TERMINAL_INVALIDATION, TERMINAL_REVERSED})


@dataclass(frozen=True)
class SampleOutcome:
    """Result of a single observation.

    ``persist_now`` is set for the three immediate-persist events (activation,
    a new target cross, terminal); ``dirty`` marks an ordinary extrema/sample
    change the 60-second flush loop coalesces. ``terminal`` is the reason string
    when this observation terminalised the path, else ``None``.
    """

    dirty: bool = False
    persist_now: bool = False
    terminal: str | None = None
    activated: bool = False


_NOOP = SampleOutcome()


def _num(value) -> float | None:
    """Return ``value`` as a float, or ``None`` for bool / non-numeric / NaN."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        f = float(value)
        if f != f:  # NaN
            return None
        return f
    return None


def _iso(ts: datetime) -> str | None:
    if not isinstance(ts, datetime):
        return None
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return ts.isoformat()


def _parse_iso(value) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
    except (ValueError, TypeError):
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def _elapsed_seconds(start_iso, now: datetime) -> float | None:
    start = _parse_iso(start_iso)
    if start is None or not isinstance(now, datetime):
        return None
    if now.tzinfo is None:
        now = now.replace(tzinfo=timezone.utc)
    return (now - start).total_seconds()


class SignalPathSampler:
    """Pure per-product entry-activation + MFE/MAE observer (§1.11)."""

    def __init__(
        self,
        tick: float,
        *,
        horizon_seconds: int = HORIZON_SECONDS,
        activation_timeout_seconds: int = ACTIVATION_TIMEOUT_SECONDS,
        version: int = PATH_VERSION,
    ) -> None:
        self.tick = float(tick)
        self.horizon_seconds = int(horizon_seconds)
        self.activation_timeout_seconds = int(activation_timeout_seconds)
        self.version = int(version)

    # ── construction ────────────────────────────────────────────────────────

    def initialize(
        self,
        *,
        signal_type: str,
        entry_price,
        entry_zone_low,
        entry_zone_high,
        emission_price,
        emitted_at: datetime,
        stop,
        targets,
    ) -> dict | None:
        """Build the initial ``placement_path`` for a freshly-emitted signal.

        Returns ``None`` when the signal is not directional or the entry zone
        cannot be normalised — the caller then attaches no observer. Planned
        risk / T1 reward are PLANNED distances taken from the emission-time
        entry midpoint (never activation); MFE/MAE later measure from the
        observed activation price.
        """
        if signal_type not in ("LONG", "SHORT"):
            return None
        low = _num(entry_zone_low)
        high = _num(entry_zone_high)
        if low is None or high is None:
            return None
        if low > high:
            low, high = high, low

        entry = _num(entry_price)
        stop_p = _num(stop)
        target_prices = self._clean_targets(targets)

        planned_risk_pts = None
        if entry is not None and stop_p is not None:
            planned_risk_pts = abs(entry - stop_p)
        t1_reward_pts = None
        if entry is not None and target_prices:
            t1_reward_pts = abs(target_prices[0] - entry)

        return {
            "version": self.version,
            "state": STATE_PENDING,
            "emitted_at": _iso(emitted_at),
            "emission_price": _num(emission_price),
            "entry_zone_low": low,
            "entry_zone_high": high,
            "activation_at": None,
            "activation_price": None,
            "last_sample_at": None,
            "last_sample_price": None,
            "sample_count": 0,
            "min_price": None,
            "min_at": None,
            "max_price": None,
            "max_at": None,
            "mfe_points": None,
            "mfe_ticks": None,
            "mae_points": None,
            "mae_ticks": None,
            "planned_risk_points": planned_risk_pts,
            "planned_risk_ticks": self._ticks(planned_risk_pts),
            "t1_reward_points": t1_reward_pts,
            "t1_reward_ticks": self._ticks(t1_reward_pts),
            "target_crosses": [
                {
                    "index": i,
                    "planned_price": p,
                    "first_cross_at": None,
                    "first_cross_price": None,
                }
                for i, p in enumerate(target_prices)
            ],
            "terminal_at": None,
            "terminal_price": None,
            "terminal_reason": None,
        }

    # ── observation ─────────────────────────────────────────────────────────

    def observe(
        self,
        path,
        price,
        timestamp: datetime,
        *,
        signal_type: str,
        stop,
    ) -> SampleOutcome:
        """Process one once-per-second last-trade sample.

        Called BEFORE the production stop-first logic. Handles activation
        (inclusive touch or a prior→current segment cross), extrema + MFE/MAE,
        target crosses, and the price/time terminals in §1.11 precedence. Never
        raises; a malformed path or non-numeric price is a no-op.
        """
        if not isinstance(path, dict):
            return _NOOP
        if path.get("state") == STATE_TERMINAL:
            return _NOOP
        p = _num(price)
        if p is None or not isinstance(timestamp, datetime):
            return _NOOP
        is_long = signal_type == "LONG"
        if signal_type not in ("LONG", "SHORT"):
            return _NOOP

        prior_price = _num(path.get("last_sample_price"))
        low = _num(path.get("entry_zone_low"))
        high = _num(path.get("entry_zone_high"))

        activated_now = False
        # 1. Activation while pending.
        if path.get("state") == STATE_PENDING and low is not None and high is not None:
            act_price = _activation_price(low, high, prior_price, p)
            if act_price is not None:
                path["state"] = STATE_ACTIVE
                path["activation_at"] = _iso(timestamp)
                path["activation_price"] = act_price
                path["min_price"] = act_price
                path["min_at"] = _iso(timestamp)
                path["max_price"] = act_price
                path["max_at"] = _iso(timestamp)
                activated_now = True

        # 2. Sample bookkeeping (always advances).
        path["last_sample_at"] = _iso(timestamp)
        path["last_sample_price"] = p
        path["sample_count"] = int(path.get("sample_count") or 0) + 1

        persist_now = activated_now

        # 3. Measurement window boundary (§1.10 measurement horizon 3600s). A
        # sample whose elapsed-since-activation has reached the horizon lies
        # OUTSIDE the measurement window: it may TRIGGER the terminal but must not
        # be folded into extrema / MFE / MAE / target crosses (those freeze at the
        # last in-window sample). The termination threshold and the exclusion
        # threshold are the same (``>= horizon_seconds``), so the terminal-
        # triggering print is never measured.
        past_horizon = False
        if path.get("state") == STATE_ACTIVE:
            elapsed = _elapsed_seconds(path.get("activation_at"), timestamp)
            if elapsed is not None and elapsed >= self.horizon_seconds:
                past_horizon = True

        # 4. Extrema + MFE/MAE + target crosses (only for in-window ACTIVE samples).
        new_cross = False
        if path.get("state") == STATE_ACTIVE and not past_horizon:
            self._update_extrema(path, p, timestamp)
            self._recompute_mfe_mae(path, is_long)
            new_cross = self._update_target_crosses(path, is_long, p, timestamp)
            if new_cross:
                persist_now = True

        # 5. Terminals in precedence order.
        stop_p = _num(stop)
        if stop_p is not None:
            stop_hit = p <= stop_p if is_long else p >= stop_p
            if stop_hit:
                self._finalize(path, TERMINAL_STOP_HIT, timestamp, p)
                return SampleOutcome(True, True, TERMINAL_STOP_HIT, activated_now)

        if (
            path.get("state") == STATE_ACTIVE
            and not past_horizon
            and self._ladder_complete(path)
        ):
            self._finalize(path, TERMINAL_TARGET_LADDER_COMPLETE, timestamp, p)
            return SampleOutcome(True, True, TERMINAL_TARGET_LADDER_COMPLETE, activated_now)

        if past_horizon:
            self._finalize(path, TERMINAL_HORIZON, timestamp, p)
            return SampleOutcome(True, True, TERMINAL_HORIZON, activated_now)

        if path.get("state") == STATE_PENDING:
            elapsed = _elapsed_seconds(path.get("emitted_at"), timestamp)
            if elapsed is not None and elapsed >= self.activation_timeout_seconds:
                # Same boundary discipline: the timeout-triggering print
                # terminalises ENTRY_NOT_TOUCHED but is not measured (a PENDING
                # path never updates extrema, so activation/MFE/MAE stay null).
                self._finalize(path, TERMINAL_ENTRY_NOT_TOUCHED, timestamp, p)
                return SampleOutcome(True, True, TERMINAL_ENTRY_NOT_TOUCHED, activated_now)

        return SampleOutcome(True, persist_now, None, activated_now)

    def observe_terminal(
        self,
        path,
        reason: str,
        timestamp: datetime,
        *,
        price=None,
    ) -> SampleOutcome:
        """Terminalise on a lifecycle INVALIDATION / REVERSED transition (§1.11 #3).

        Uses the last sampled price when the update carries no price. A no-op if
        already terminal, if the reason is not a lifecycle terminal, or if the
        path is malformed.
        """
        if not isinstance(path, dict):
            return _NOOP
        if path.get("state") == STATE_TERMINAL:
            return _NOOP
        if reason not in _LIFECYCLE_TERMINALS:
            return _NOOP
        term_price = _num(price)
        if term_price is None:
            term_price = _num(path.get("last_sample_price"))
        self._finalize(path, reason, timestamp, term_price)
        return SampleOutcome(True, True, reason, False)

    # ── internals ───────────────────────────────────────────────────────────

    def _clean_targets(self, targets) -> list[float]:
        out: list[float] = []
        if not isinstance(targets, (list, tuple)):
            return out
        for t in targets:
            price = None
            if isinstance(t, dict):
                price = _num(t.get("price"))
            else:
                price = _num(t)
            if price is not None:
                out.append(price)
        return out

    def _ticks(self, points) -> float | None:
        if points is None or self.tick <= 0:
            return None
        return points / self.tick

    def _update_extrema(self, path: dict, price: float, ts: datetime) -> None:
        mn = _num(path.get("min_price"))
        mx = _num(path.get("max_price"))
        if mn is None or price < mn:
            path["min_price"] = price
            path["min_at"] = _iso(ts)
        if mx is None or price > mx:
            path["max_price"] = price
            path["max_at"] = _iso(ts)

    def _recompute_mfe_mae(self, path: dict, is_long: bool) -> None:
        act = _num(path.get("activation_price"))
        mn = _num(path.get("min_price"))
        mx = _num(path.get("max_price"))
        if act is None or mn is None or mx is None:
            return
        if is_long:
            mfe = max(0.0, mx - act)
            mae = max(0.0, act - mn)
        else:
            mfe = max(0.0, act - mn)
            mae = max(0.0, mx - act)
        path["mfe_points"] = mfe
        path["mfe_ticks"] = self._ticks(mfe)
        path["mae_points"] = mae
        path["mae_ticks"] = self._ticks(mae)

    def _update_target_crosses(
        self, path: dict, is_long: bool, price: float, ts: datetime
    ) -> bool:
        crosses = path.get("target_crosses")
        if not isinstance(crosses, list):
            return False
        new_cross = False
        for entry in crosses:
            if not isinstance(entry, dict) or entry.get("first_cross_at") is not None:
                continue
            planned = _num(entry.get("planned_price"))
            if planned is None:
                continue
            reached = price >= planned if is_long else price <= planned
            if reached:
                entry["first_cross_at"] = _iso(ts)
                entry["first_cross_price"] = price
                new_cross = True
        return new_cross

    def _ladder_complete(self, path: dict) -> bool:
        crosses = path.get("target_crosses")
        if not isinstance(crosses, list) or not crosses:
            return False
        last = crosses[-1]
        return isinstance(last, dict) and last.get("first_cross_at") is not None

    def _finalize(self, path: dict, reason: str, ts: datetime, price) -> None:
        path["state"] = STATE_TERMINAL
        path["terminal_reason"] = reason
        path["terminal_at"] = _iso(ts)
        path["terminal_price"] = _num(price)


def _activation_price(low: float, high: float, prior, price: float) -> float | None:
    """First activation price, or ``None`` if the zone was not touched/crossed.

    Inclusive touch returns the current price; a prior→current segment that
    spans the zone returns the FIRST zone boundary encountered from the prior
    price (the lower edge when moving up, the upper edge when moving down). No
    fill is ever inferred across an unobserved gap that does not span the zone.
    """
    if low <= price <= high:
        return price
    if prior is None:
        return None
    seg_lo, seg_hi = (prior, price) if prior <= price else (price, prior)
    if seg_hi < low or seg_lo > high:
        return None
    return low if price > prior else high

"""A study of the large prints inside time windows, the input of the LARGE-PRINTS read."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from booksmart.core.types import Side

from .types import LargeTradeAlert

RETENTION = timedelta(hours=24)
SESSION = "session"
WINDOWS: tuple[tuple[str, timedelta | None], ...] = (
    ("30m", timedelta(minutes=30)),
    ("1h", timedelta(hours=1)),
    ("4h", timedelta(hours=4)),
    (SESSION, None),
)


def _age(now: datetime, at: datetime) -> float:
    return max(0.0, (now - at).total_seconds())


def _volume(prints: Sequence[LargeTradeAlert]) -> int:
    return sum(p.trade_volume for p in prints)


def _net(prints: Sequence[LargeTradeAlert]) -> int:
    return sum(p.trade_volume if p.side is Side.BUY else -p.trade_volume for p in prints)


def _avg_price(prints: Sequence[LargeTradeAlert]) -> float | None:
    volume = _volume(prints)
    return sum(p.price * p.trade_volume for p in prints) / volume if volume else None


def _orders(prints: Sequence[LargeTradeAlert], gap_seconds: float) -> int:
    """Prints of one side, oldest first, with a pause no longer than the gap joined."""
    orders = 0
    previous: datetime | None = None
    for p in prints:
        if previous is None or (p.alert_timestamp - previous).total_seconds() > gap_seconds:
            orders += 1
        previous = p.alert_timestamp
    return orders


def _change(current: Sequence[LargeTradeAlert], prior: Sequence[LargeTradeAlert]) -> str | None:
    if not current and not prior:
        return None
    now_net, prior_net = _net(current), _net(prior)
    if now_net * prior_net < 0:
        return "FLIPPED"
    if abs(now_net) > abs(prior_net):
        return "BUILDING"
    if abs(now_net) < abs(prior_net):
        return "FADING"
    return "STEADY"


def _print_row(p: LargeTradeAlert, now: datetime) -> dict[str, Any]:
    return {
        "side": p.side.value,
        "volume": p.trade_volume,
        "price": p.price,
        "age_seconds": _age(now, p.alert_timestamp),
    }


def _window(
    name: str,
    length: timedelta | None,
    prints: Sequence[LargeTradeAlert],
    *,
    now: datetime,
    session_start: datetime,
    floor: int,
    burst_gap_seconds: float,
) -> dict[str, Any]:
    prior: list[LargeTradeAlert] | None
    if length is None:
        start, prior = session_start, None
        inside = [p for p in prints if p.alert_timestamp >= start]
    else:
        start = now - length
        inside = [p for p in prints if p.alert_timestamp > start]
        prior = [p for p in prints if start - length < p.alert_timestamp <= start]
    buys = [p for p in inside if p.side is Side.BUY]
    sells = [p for p in inside if p.side is Side.SELL]
    buy_volume, sell_volume = _volume(buys), _volume(sells)
    total = buy_volume + sell_volume
    seconds = (now - start).total_seconds()
    largest = max(inside, key=lambda p: (p.trade_volume, p.alert_timestamp), default=None)
    return {
        "name": name,
        "seconds": seconds,
        "buy_count": len(buys),
        "sell_count": len(sells),
        "buy_volume": buy_volume,
        "sell_volume": sell_volume,
        "net_volume": buy_volume - sell_volume,
        "net_share": (buy_volume - sell_volume) / total if total else None,
        "rate_per_hour": len(inside) * 3600.0 / seconds if seconds > 0 else None,
        "largest": None
        if largest is None
        else {**_print_row(largest, now), "floor_multiple": largest.trade_volume / floor},
        "buy_mean_size": buy_volume / len(buys) if buys else None,
        "sell_mean_size": sell_volume / len(sells) if sells else None,
        "buy_avg_price": _avg_price(buys),
        "sell_avg_price": _avg_price(sells),
        "buy_orders": _orders(buys, burst_gap_seconds),
        "sell_orders": _orders(sells, burst_gap_seconds),
        "prior_net_volume": None if prior is None else _net(prior),
        "change": None if prior is None else _change(inside, prior),
    }


def _run(ordered: Sequence[LargeTradeAlert], now: datetime) -> dict[str, Any] | None:
    if not ordered:
        return None
    side = ordered[-1].side
    run: list[LargeTradeAlert] = []
    for p in reversed(ordered):
        if p.side is not side:
            break
        run.append(p)
    return {
        "side": side.value,
        "prints": len(run),
        "volume": _volume(run),
        "since_seconds": _age(now, run[-1].alert_timestamp),
        "after_flip": len(run) < len(ordered),
    }


def build_study(
    prints: Sequence[LargeTradeAlert],
    *,
    now: datetime,
    session_start: datetime,
    last_price: float | None,
    floor: int,
    min_prints: int,
    lean_share: float,
    burst_gap_seconds: float,
) -> dict[str, Any]:
    """Each window's measures, then the recency and the run of the prints as a whole."""
    ordered = sorted(prints, key=lambda p: p.alert_timestamp)

    def since(side: Side) -> float | None:
        last = next((p for p in reversed(ordered) if p.side is side), None)
        return None if last is None else _age(now, last.alert_timestamp)

    return {
        "floor": floor,
        "min_prints": min_prints,
        "lean_share": lean_share,
        "last_price": last_price,
        "windows": [
            _window(
                name,
                length,
                ordered,
                now=now,
                session_start=session_start,
                floor=floor,
                burst_gap_seconds=burst_gap_seconds,
            )
            for name, length in WINDOWS
        ],
        "last_print": _print_row(ordered[-1], now) if ordered else None,
        "seconds_since_buy": since(Side.BUY),
        "seconds_since_sell": since(Side.SELL),
        "run": _run(ordered, now),
    }


@dataclass(frozen=True)
class StudyRead:
    """What the study's deciding window says; ``window`` is None when no window holds a print."""

    window: dict[str, Any] | None
    state: str
    side: str | None
    enough: bool
    in_profit: bool | None

    @property
    def votes(self) -> bool:
        return self.side is not None and self.enough and self.in_profit is True


def _count(window: dict[str, Any]) -> int:
    return window["buy_count"] + window["sell_count"]


def read_study(study: dict[str, Any]) -> StudyRead:
    """The first window holding the print floor decides, else the first holding any print."""
    windows = study["windows"]
    min_prints = study["min_prints"]
    window = next(
        (w for w in windows if _count(w) >= min_prints),
        next((w for w in windows if _count(w) > 0), None),
    )
    if window is None:
        return StudyRead(None, "QUIET", None, False, None)

    if not window["sell_count"] or not window["buy_count"]:
        state, side = "ONE_SIDED", "BUY" if window["buy_count"] else "SELL"
    elif abs(window["net_share"]) >= study["lean_share"]:
        state, side = "LEANING", "BUY" if window["net_volume"] > 0 else "SELL"
    else:
        return StudyRead(window, "BALANCED", None, False, None)

    last_price = study["last_price"]
    if last_price is None:
        in_profit = None
    elif side == "BUY":
        in_profit = last_price >= window["buy_avg_price"]
    else:
        in_profit = last_price <= window["sell_avg_price"]
    return StudyRead(window, state, side, _count(window) >= min_prints, in_profit)

"""Synthetic minute bars for the outlook's session and day sheets.

Every session opens at 4000.0 and moves one tick a minute: Sydney and New York down, Asia and
London up. Each bar trades 100 contracts, 60 on the side it moves to, so a session's delta is
20 contracts a minute with the sign of its move.
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.outlook.loader import SheetInputs, session_fields
from booksmart.products.registry import get_product_by_root

MH = get_product_by_root("GC").market_hours
CONTRACT = "GCZ6"
OPEN_PRICE = 4000.0
TICK = 0.1
SLOPES = {"Sydney": -1, "Asia": 1, "London": 1, "New York": -1}
LOOKBACK_S = 10 * 86400


def utc(*args: int) -> datetime:
    return datetime(*args, tzinfo=timezone.utc)


def epoch(*args: int) -> int:
    return int(utc(*args).timestamp())


def _session(at: int, fields: dict) -> tuple[str, int]:
    """The session that holds ``at`` and its open, derived from the UTC clock."""
    midnight = at - at % 86400
    hour = (at - midnight) // 3600
    if hour < 7:
        return "Asia", midnight
    if hour < 13:
        return "London", midnight + 7 * 3600
    if fields["ny_min"] >= 18 * 60:
        return "Sydney", fields["sess_start"]
    return "New York", midnight + 13 * 3600


def _bar(at: int) -> dict:
    fields = session_fields(datetime.fromtimestamp(at, tz=timezone.utc), MH)
    name, opened_at = _session(at, fields)
    slope = SLOPES[name]
    minute = (at - opened_at) // 60
    opened = round(OPEN_PRICE + slope * TICK * minute, 1)
    closed = round(OPEN_PRICE + slope * TICK * (minute + 1), 1)
    return {
        "epoch": at,
        "ny": fields["ny"],
        "ny_min": fields["ny_min"],
        "sess_start": fields["sess_start"],
        "sess_end": fields["sess_end"],
        "open": opened,
        "high": max(opened, closed),
        "low": min(opened, closed),
        "close": closed,
        "volume": 100,
        "bid_volume": 60 if slope > 0 else 40,
        "ask_volume": 40 if slope > 0 else 60,
    }


def large_print(at: int, side: str = "BUY", volume: int = 25, price: float = 4010.0) -> dict:
    fields = session_fields(datetime.fromtimestamp(at, tz=timezone.utc), MH)
    return {
        "epoch": at,
        "ny_hm": fields["ny_hm"],
        "side": side,
        "trade_volume": volume,
        "price": price,
        "threshold_contracts": 20,
    }


def release(at: int, name: str) -> dict:
    fields = session_fields(datetime.fromtimestamp(at, tz=timezone.utc), MH)
    return {"epoch": at, "ny_hm": fields["ny_hm"], "name": name}


def horizon_inputs(ref: int, *, prints=(), events=None, bar_age: int = 90) -> SheetInputs:
    """What the loader gives for a request at ``ref``: ten days of bars up to the stored one."""
    last_bar = ref - bar_age - 60
    first = -(-(ref - LOOKBACK_S + 1) // 60) * 60
    bars = [
        _bar(at)
        for at in range(first, last_bar + 1, 60)
        if MH.is_open(datetime.fromtimestamp(at, tz=timezone.utc))
    ]
    resolved = {
        "instrument": CONTRACT,
        "ref_epoch": ref,
        "ref_ny": session_fields(datetime.fromtimestamp(ref, tz=timezone.utc), MH)["ny"],
        "last_bar_epoch": bars[-1]["epoch"],
    }
    calendar = {} if events is None else {"events": list(events)}
    return SheetInputs(resolved=resolved, bars=bars, book=[], prints=list(prints), **calendar)

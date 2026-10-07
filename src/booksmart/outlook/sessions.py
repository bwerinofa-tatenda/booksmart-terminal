"""The four trading sessions inside one trading day, as epoch windows."""

from __future__ import annotations

from dataclasses import dataclass

NAMES = ("Sydney", "Asia", "London", "New York")
# Asia, London and New York open at these UTC hours. Sydney opens with the trading day.
UTC_OPEN_HOURS = (0, 7, 13)


@dataclass(frozen=True)
class Session:
    name: str
    start: int
    end: int


def sessions_of(day_start: int, day_end: int) -> list[Session]:
    """The sessions of the trading day that runs ``day_start`` to ``day_end``, oldest first."""
    midnight = (day_start // 86400 + 1) * 86400
    opens = [day_start, *(midnight + hour * 3600 for hour in UTC_OPEN_HOURS)]
    return [
        Session(name, start, end)
        for name, start, end in zip(NAMES, opens, [*opens[1:], day_end], strict=True)
    ]

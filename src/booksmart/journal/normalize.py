"""Turn a parsed export into storable deals: the clock and the symbol.

**The clock is the dangerous half of this module.** MetaTrader stamps every deal
in the broker's own server time and returns it with no timezone attached. The
rest of BookSmart is timezone-aware UTC. If the offset is wrong, every trade is
filed into the wrong session and against the wrong market regime, and nothing
about the result looks wrong: the timestamps are plausible, the ordering is
correct, and only a comparison against something external reveals it.

So the offset is never assumed. The Expert Advisor records the server clock
against GMT at the moment it writes the file, and this module refuses to
normalise anything unless the configured timezone agrees with that recording.
A disagreement is an error, not a warning, because a warning would be read past.

The recording itself is imperfect, and the comparison allows for that. The EA
computes the offset as ``TimeCurrent() - TimeGMT()``, and ``TimeCurrent()`` is
the time of the last quote received rather than the server clock, so the two
readings are not simultaneous. During trading hours the gap is seconds. Real
timezone offsets are whole minutes and the closest distinct pair anywhere is
fifteen minutes apart, so a tolerance of five minutes absorbs the jitter without
ever confusing two genuine zones.

Limitations, stated rather than hidden:

  * A naive time inside the repeated hour at the end of daylight saving is
    genuinely ambiguous, and :func:`to_utc` resolves it to the first occurrence.
    At most one hour per year, and unresolvable from what MetaTrader provides.
  * A quote stale by a few HOURS yields a number that is still a plausible UTC
    offset, and nothing here can tell that apart from a genuinely different
    zone. Only readings far outside the range of any real offset are caught.
  * One offset measured at one instant is evidence about that instant. It does
    not establish that the configured zone has the broker's daylight-saving
    rules, which is what every deal on another date depends on. See
    :func:`normalize_deals`, which records per deal whether its own conversion
    was covered by the measurement.
"""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .records import JournalDeal, JournalExport
from .symbols import DEFAULT_PROVIDER

logger = logging.getLogger(__name__)

#: How far the recorded offset may sit from the configured zone's before the two
#: are treated as disagreeing. Sized to absorb a stale quote, not a zone: real
#: offsets are whole minutes and the closest distinct pair is fifteen apart.
_OFFSET_TOLERANCE_SECONDS = 300

#: No real UTC offset lies outside this. A reading beyond it is not a timezone
#: at all, it is arithmetic on a quote that was hours or days old.
_MAX_PLAUSIBLE_OFFSET_SECONDS = 14 * 3600


class TimezoneNotConfigured(ValueError):
    """No broker timezone is configured, so no deal can be placed in UTC."""


class TimezoneMismatch(ValueError):
    """The configured timezone contradicts the offset the export recorded."""


class ClockReadingUnusable(ValueError):
    """The export's own clock measurement is not a UTC offset.

    A different failure from a misconfiguration, and it needs a different
    action: the export must be taken again, not the configuration changed.
    """


def check_timezone(
    *,
    timezone_name: str,
    server_time: datetime,
    recorded_offset_seconds: int,
) -> None:
    """Verify the configured zone against the offset the EA measured.

    Raises rather than warns. Ingesting under a disagreement would write
    timestamps that are wrong by whole hours and indistinguishable from correct
    ones once stored.
    """
    if abs(recorded_offset_seconds) > _MAX_PLAUSIBLE_OFFSET_SECONDS:
        raise ClockReadingUnusable(
            f"the export recorded {recorded_offset_seconds} seconds from GMT, "
            "which is not a UTC offset any timezone has. This is the export's "
            "measurement failing, not your configuration: the EA derives it from "
            "the last quote it received, so an export taken while the market was "
            "closed subtracts a stale time. Take the export again while the "
            "market is active. Do not go looking for a zone that matches this "
            "number."
        )

    if not timezone_name:
        raise TimezoneNotConfigured(
            "JOURNAL_SERVER_TIMEZONE is not set, so the broker's clock cannot be "
            "placed in UTC. The export measured the server clock at "
            f"{recorded_offset_seconds} seconds from GMT "
            f"({recorded_offset_seconds / 3600:+.2f} hours) at server time "
            f"{server_time.isoformat()}. That narrows the choice but does not "
            "settle it, because several zones share an offset on any given date "
            "and differ on their daylight-saving rules. Confirm the server's "
            "zone with the broker, and prefer the real regional zone over a "
            "fixed-offset one such as Etc/GMT-3: a fixed offset agrees today and "
            "is silently an hour wrong for half the year."
        )

    configured = offset_seconds(timezone_name, server_time)
    drift = abs(configured - recorded_offset_seconds)
    if drift > _OFFSET_TOLERANCE_SECONDS:
        raise TimezoneMismatch(
            f"configured timezone {timezone_name!r} is {configured} seconds from "
            f"GMT at server time {server_time.isoformat()}, but the export "
            f"measured {recorded_offset_seconds} seconds. One of the two is "
            "wrong and guessing which would misfile every trade in this file by "
            f"{drift / 3600:.2f} hours. If the difference is close to a whole "
            "hour, the likeliest cause is a daylight-saving rule the configured "
            "zone does not share with the broker."
        )


def to_utc(server_time: datetime, *, timezone_name: str) -> datetime:
    """Convert a naive broker timestamp to timezone-aware UTC."""
    if not timezone_name:
        raise TimezoneNotConfigured(
            "JOURNAL_SERVER_TIMEZONE is not set, so a naive broker timestamp "
            "cannot be converted."
        )
    return server_time.replace(tzinfo=_zone(timezone_name)).astimezone(timezone.utc)


def normalize_deals(
    export: JournalExport,
    *,
    timezone_name: str,
    symbol_map: dict[str, str | None],
    provider: str = DEFAULT_PROVIDER,
) -> list[JournalDeal]:
    """Resolve every deal's UTC timestamp and BookSmart product.

    The timezone check runs first and covers the whole file, so a
    misconfiguration fails before a single row is built.
    """
    check_timezone(
        timezone_name=timezone_name,
        server_time=export.server_time,
        recorded_offset_seconds=export.gmt_offset_seconds,
    )

    _warn_about_unmeasured_conversions(export, timezone_name)

    return [
        JournalDeal(
            provider=provider,
            account=export.account,
            ticket=deal.ticket,
            order_ticket=deal.order_ticket,
            position_id=deal.position_id,
            ts=to_utc(deal.ts_raw, timezone_name=timezone_name),
            ts_raw=deal.ts_raw,
            time_msc=deal.time_msc,
            offset_applied_seconds=offset_seconds(timezone_name, deal.ts_raw),
            export_offset_seconds=export.gmt_offset_seconds,
            export_server_time=export.server_time,
            broker_symbol=deal.broker_symbol,
            product=symbol_map.get(deal.broker_symbol),
            deal_type=deal.deal_type,
            type_name=deal.type_name,
            entry=deal.entry,
            entry_name=deal.entry_name,
            reason=deal.reason,
            reason_name=deal.reason_name,
            volume=deal.volume,
            price=deal.price,
            commission=deal.commission,
            swap=deal.swap,
            fee=deal.fee,
            profit=deal.profit,
            comment=deal.comment,
        )
        for deal in export.deals
    ]


#: A deal this far from the measurement can easily sit on the other side of a
#: daylight-saving change, so a fixed-offset zone stops being checkable.
_SEASON_SECONDS = 90 * 24 * 3600


def _warn_about_unmeasured_conversions(
    export: JournalExport, timezone_name: str
) -> None:
    """Say which conversions the export's own measurement does not cover.

    Neither case is an error. Both are conversions resting on the configured
    zone's daylight-saving rules matching the broker's, which one reading at one
    instant cannot show, and which would otherwise be indistinguishable from a
    verified one once stored.
    """
    measured = export.gmt_offset_seconds
    # The same tolerance :func:`check_timezone` uses, and for the same reason.
    # Exact equality here compares a whole-minute offset against a measurement
    # carrying quote lag, so two seconds of ordinary jitter reported every deal
    # in the file as crossing a daylight-saving change, naming a cause that was
    # not true and burying the deals that really do.
    unmeasured = sum(
        1
        for deal in export.deals
        if abs(offset_seconds(timezone_name, deal.ts_raw) - measured)
        > _OFFSET_TOLERANCE_SECONDS
    )
    if unmeasured:
        logger.warning(
            "journal.offset_not_measured deals=%d of %d; these were converted "
            "with an offset the export never measured, because they fall on the "
            "other side of a daylight-saving change in %s. Their "
            "offset_applied_seconds differs from export_offset_seconds, so they "
            "can be found and recomputed if the zone turns out to be wrong",
            unmeasured,
            len(export.deals),
            timezone_name,
        )

    if not export.deals or _observes_dst(timezone_name, export.server_time):
        return

    oldest = min(deal.ts_raw for deal in export.deals)
    if (export.server_time - oldest).total_seconds() > _SEASON_SECONDS:
        logger.warning(
            "journal.fixed_offset_zone timezone=%s span_days=%d; this zone never "
            "changes offset, so every deal above passed the check by "
            "construction and none can ever be flagged. If the broker observes "
            "daylight saving, roughly half the year is silently an hour out. "
            "Confirm the server's zone against a second export from the other "
            "side of a daylight-saving change",
            timezone_name,
            (export.server_time - oldest).days,
        )


def _observes_dst(timezone_name: str, near: datetime) -> bool:
    """Whether the zone's offset changes across the year containing ``near``."""
    january = offset_seconds(timezone_name, datetime(near.year, 1, 15, 12))
    july = offset_seconds(timezone_name, datetime(near.year, 7, 15, 12))
    return january != july


def _zone(timezone_name: str) -> ZoneInfo:
    try:
        return ZoneInfo(timezone_name)
    except ZoneInfoNotFoundError as exc:
        raise TimezoneNotConfigured(
            f"{timezone_name!r} is not a known IANA timezone"
        ) from exc


def offset_seconds(timezone_name: str, server_time: datetime) -> int:
    offset = _zone(timezone_name).utcoffset(server_time)
    if offset is None:
        raise TimezoneNotConfigured(
            f"{timezone_name!r} yields no UTC offset at {server_time.isoformat()}"
        )
    return int(offset.total_seconds())

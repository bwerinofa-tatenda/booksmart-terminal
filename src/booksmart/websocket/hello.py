"""HELLO payload builder for the frontend v2 data plane.

ONE function (:func:`build_hello`) assembles the product-metadata payload sent
right after a successful authenticated handshake (before replay) and on demand
via the ``get_hello`` action. The product block is shaped to ``ProductSpec``
field names so the symbol-agnostic sprint's WP1 landing turns this module into
a one-function swap (frontend-v2 plan D32).
"""

from __future__ import annotations

# Literal 4-session table (frontend-v2 plan §4.1). Rendered client-side; the
# killzone scheduler remains the runtime authority for session transitions.
SESSIONS: tuple[dict[str, str], ...] = (
    {"name": "SYDNEY", "start_utc": "21:00", "end_utc": "00:00"},
    {"name": "ASIA", "start_utc": "00:00", "end_utc": "07:00"},
    {"name": "LONDON", "start_utc": "07:00", "end_utc": "13:00"},
    {"name": "NEW_YORK", "start_utc": "13:00", "end_utc": "21:00"},
)

WS_CONTRACT_VERSION = 2

# Honest per-domain retention (days; None = unlimited) — frontend-v2 plan §4.1.
# Feeds the client RangePicker bounds; kept as a literal server constant.
RETENTION_DAYS: dict[str, int | None] = {
    "bars": None,
    "volume_profile": None,
    "delta": 30,
    "svi": 30,
    "events": 365,
    "hedging": 365,
    "uoa": 365,
    "level_reactions": 730,
    "signal_events": 730,
    "options_strikes": 90,
}


def build_hello() -> dict:
    """Build the full HELLO message from the active product spec + instrument.

    ``contract`` is the current front month from the active-instrument
    provider (sync best-available answer — never blocks).

    ``roll_epoch`` is when that contract was rolled to, in whole UTC seconds,
    or null when nothing has rolled. Seconds because the chart's whole time
    axis is in them. Read off the provider rather than out of
    ``active_contract``, for two reasons that are both hard requirements: this
    function is synchronous, and the roll gate writes the row only AFTER
    ``commit_roll`` has fired the listener that broadcasts this payload.
    """
    from booksmart.core.active_instrument import get_active_instrument_provider
    from booksmart.products import get_active_product

    spec = get_active_product()
    provider = get_active_instrument_provider()
    confirmed_at = provider.confirmed_at
    return {
        "eventType": "HELLO",
        "data": {
            "product": {
                "product_id": spec.product_id,
                "root_symbol": spec.root_symbol,
                "exchange": spec.exchange,
                "name": spec.name,
                "tick_size": spec.tick_size,
                "tick_value": spec.tick_value,
                "price_decimals": spec.price_decimals,
                "contract": provider.get_symbol(),
                "roll_epoch": (
                    int(confirmed_at.timestamp()) if confirmed_at is not None else None
                ),
                "sessions": [dict(session) for session in SESSIONS],
                # Four fields only: the client resolves range presets in trading
                # DAYS, and an intraday break does not close a trading day.
                "market_hours": {
                    "tz": spec.market_hours.tz.key,
                    "open": spec.market_hours.open.strftime("%H:%M"),
                    "close": spec.market_hours.close.strftime("%H:%M"),
                    "holidays": [d.isoformat() for d in spec.market_hours.holidays],
                },
            },
            "server": {
                "ws_contract": WS_CONTRACT_VERSION,
                "retention_days": dict(RETENTION_DAYS),
            },
        },
    }

"""Exchange-local expiry walltime (H1 of the hedging-pressure fixes).

Pins the new ``expiry_datetime_utc`` helper and its application across the
discovery expiry map and the third-Friday fallback, plus the downstream effect
that matters: a 0DTE option carries time-to-expiry > 0 during the session, so
greeks (and therefore GEX) are non-zero instead of collapsing to zero all day.

WHY fixed dates: expiry/greeks math must never depend on the real current date,
and DST correctness (CDT vs CST) is the whole point of the helper — a July date
must resolve to 17:30 UTC and a January date to 18:30 UTC.
"""

from __future__ import annotations

from datetime import date, datetime, timezone

from booksmart.options.feeds.config import RithmicOptionsConfig, expiry_datetime_utc
from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed
from booksmart.options.greeks import GreeksCalculator
from booksmart.options.types import OptionQuote, OptionType


# ── helper: 12:30 America/Chicago in UTC, DST-aware ──────────────────────────


def test_expiry_walltime_july_is_cdt_1730_utc():
    """July expiry: America/Chicago is CDT (UTC-5) -> 12:30 local == 17:30 UTC."""
    dt = expiry_datetime_utc(date(2026, 7, 17))
    assert dt == datetime(2026, 7, 17, 17, 30, tzinfo=timezone.utc)
    assert dt.tzinfo == timezone.utc


def test_expiry_walltime_january_is_cst_1830_utc():
    """January expiry: America/Chicago is CST (UTC-6) -> 12:30 local == 18:30 UTC."""
    dt = expiry_datetime_utc(date(2026, 1, 16))
    assert dt == datetime(2026, 1, 16, 18, 30, tzinfo=timezone.utc)


# ── _populate_expiry_map stores the walltime ─────────────────────────────────


def _feed() -> NatsOptionsFeed:
    """Feed built on default config — no NATS connection needed for the map."""
    return NatsOptionsFeed(config=RithmicOptionsConfig())


def test_populate_expiry_map_stores_walltime_for_discovery_instrument():
    """A discovered instrument expiring 2026-06-19 is stored at 17:30 UTC (CDT),
    not the legacy midnight-UTC date-only datetime."""
    feed = _feed()
    feed._populate_expiry_map(
        [{"symbol": "OGM6 C2000", "expiration": "20260619"}]
    )
    stored = feed._expiry_by_root["OGM6"]
    assert stored == expiry_datetime_utc(date(2026, 6, 19))
    assert stored == datetime(2026, 6, 19, 17, 30, tzinfo=timezone.utc)


# ── _resolve_expiry third-Friday fallback carries the walltime ───────────────


def test_resolve_expiry_fallback_carries_walltime_for_unknown_root():
    """With an empty expiry map, an unknown root falls back to the third-Friday
    heuristic, which now anchors to 12:30 CT (June 2026 third Friday = 06-19)."""
    feed = _feed()
    assert feed._expiry_by_root == {}
    parsed = {"month": 6, "year_digit": 6, "option_type": "CALL", "strike": 2000.0}
    resolved = feed._resolve_expiry("OGM6 C2000", parsed)
    assert resolved == expiry_datetime_utc(date(2026, 6, 19))
    assert resolved == datetime(2026, 6, 19, 17, 30, tzinfo=timezone.utc)


# ── 0DTE enrichment: walltime expiry -> non-zero gamma intraday ──────────────


class _NoGreeksFeed:
    """Feed stub that does not provide greeks (engine/calculator enrich)."""

    def provides_greeks(self) -> bool:
        return False


def test_0dte_quote_with_walltime_expiry_enriches_to_positive_gamma():
    """A 0DTE ATM quote priced at 13:00 UTC on its expiry day still has T > 0
    (termination is 17:30 UTC), so client-side greeks yield a positive gamma —
    the bug fixed by the walltime expiry (date-only midnight gave T <= 0)."""
    spot = 2000.0
    expiry = expiry_datetime_utc(date(2026, 6, 19))  # 17:30 UTC
    quote = OptionQuote(
        symbol="OGM6 C2000",
        underlying="GC",
        strike=2000.0,
        expiration=expiry,
        option_type=OptionType.CALL,
        bid=4.5,
        ask=5.5,
        volume=100,
        open_interest=500,
        timestamp=datetime(2026, 6, 19, 13, 0, tzinfo=timezone.utc),
    )
    enriched = GreeksCalculator(spot_price=spot).enrich_quote(quote)
    assert enriched.gamma is not None
    assert enriched.gamma > 0

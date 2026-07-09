"""Phase 9 feed-hygiene tests: session-volume reset, expiry eviction, spot
provenance, and the discovery-root derivation from the resolved underlying."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed
from booksmart.options.types import OptionQuote, OptionType


def _quote(symbol, expiration, *, volume=100):
    return OptionQuote(
        symbol=symbol,
        underlying="GC",
        strike=3000.0,
        expiration=expiration,
        option_type=OptionType.CALL,
        bid=10.0,
        ask=11.0,
        volume=volume,
        open_interest=500,
        timestamp=datetime.now(timezone.utc),
    )


def _feed() -> NatsOptionsFeed:
    return NatsOptionsFeed()


# ── P9.5a session-volume reset ───────────────────────────────────────────────


def test_reset_session_volumes_zeroes_cached_volume() -> None:
    feed = _feed()
    future = datetime.now(timezone.utc) + timedelta(days=5)
    feed._quotes = {"OGQ6 C3000": _quote("OGQ6 C3000", future, volume=1234)}
    feed.reset_session_volumes()
    assert feed._quotes["OGQ6 C3000"].volume == 0
    # All other fields preserved (frozen rebuild).
    assert feed._quotes["OGQ6 C3000"].open_interest == 500


# ── P9.5b expiry eviction ────────────────────────────────────────────────────


def test_evict_expired_quotes_drops_past_expiry() -> None:
    feed = _feed()
    past = datetime.now(timezone.utc) - timedelta(hours=1)
    future = datetime.now(timezone.utc) + timedelta(days=1)
    feed._quotes = {
        "OGQ6 C3000": _quote("OGQ6 C3000", past),
        "OGQ6 C3100": _quote("OGQ6 C3100", future),
    }
    feed._evict_expired_quotes()
    assert "OGQ6 C3000" not in feed._quotes
    assert "OGQ6 C3100" in feed._quotes


# ── P9.6 spot provenance on the snapshot ─────────────────────────────────────


def test_build_snapshot_marks_fallback_when_no_live_spot() -> None:
    feed = _feed()
    feed._quotes = {"OGQ6 C3000": _quote("OGQ6 C3000", datetime.now(timezone.utc) + timedelta(days=1))}
    feed._spot_price = None
    feed._spot_price_ts = None
    snap = feed._build_snapshot("GC")
    assert snap.spot_source == "fallback"


def test_build_snapshot_marks_live_and_stale() -> None:
    feed = _feed()
    feed._quotes = {"OGQ6 C3000": _quote("OGQ6 C3000", datetime.now(timezone.utc) + timedelta(days=1))}
    now = datetime.now(timezone.utc)
    feed._spot_price = 3300.0
    feed._spot_price_ts = now
    assert feed._build_snapshot("GC").spot_source == "live"

    # Age the spot past the staleness window -> stale, and the cached spot is
    # invalidated so a fresh BBO must re-seed it.
    feed._spot_price = 3300.0
    feed._spot_price_ts = now - timedelta(seconds=feed._config.spot_stale_seconds + 10)
    snap = feed._build_snapshot("GC")
    assert snap.spot_source == "stale"
    assert feed._spot_price is None


# ── P9.8 discovery roots from resolved underlying ────────────────────────────


def test_candidate_contracts_track_resolved_underlying() -> None:
    feed = _feed()
    feed._config.options_underlying_contract = "GCQ6"
    codes = feed._candidate_option_contracts()
    assert codes[0] == "OGQ6"  # first root derives from the resolved contract
    assert len(codes) == 2
    assert all(c.startswith("OG") and len(c) == 4 for c in codes)

"""Tests for options feed configuration and NatsOptionsFeed."""

from __future__ import annotations

import asyncio
import importlib.util
from datetime import date, datetime, timedelta, timezone
from unittest.mock import MagicMock

import pytest

from booksmart.options.feeds.config import (
    DEFAULT_GC_OPTION_PRODUCTS,
    MONTH_CODES,
    RithmicOptionsConfig,
    build_option_symbol,
    calculate_strike_range,
    expiry_datetime_utc,
    get_third_friday,
    parse_option_symbol,
    resolve_option_expiration,
)


class TestBuildOptionSymbol:
    """Tests for CME option symbol construction."""

    def test_call_symbol(self):
        """Build April 2026 Gold Call at $2800."""
        symbol = build_option_symbol(month=4, year=2026, option_type="C", strike=2800)
        assert symbol == "OGJ6C2800"

    def test_put_symbol(self):
        """Build June 2026 Gold Put at $2600."""
        symbol = build_option_symbol(month=6, year=2026, option_type="P", strike=2600)
        assert symbol == "OGM6P2600"

    def test_lowercase_option_type(self):
        """Option type should be uppercased."""
        symbol = build_option_symbol(month=1, year=2026, option_type="c", strike=3000)
        assert symbol == "OGF6C3000"

    def test_all_month_codes(self):
        """Verify all month codes are correct."""
        expected = {
            1: "F",
            2: "G",
            3: "H",
            4: "J",
            5: "K",
            6: "M",
            7: "N",
            8: "Q",
            9: "U",
            10: "V",
            11: "X",
            12: "Z",
        }
        assert MONTH_CODES == expected

    def test_year_digit_extraction(self):
        """Year should use last digit only."""
        symbol = build_option_symbol(month=12, year=2029, option_type="C", strike=2500)
        assert symbol == "OGZ9C2500"

    def test_strike_as_integer(self):
        """Strike should be formatted as integer."""
        symbol = build_option_symbol(month=4, year=2026, option_type="C", strike=2800.50)
        assert symbol == "OGJ6C2800"


class TestParseOptionSymbol:
    """Tests for CME option symbol parsing."""

    def test_parse_call(self):
        """Parse a call option symbol."""
        result = parse_option_symbol("OGJ6C2800")
        assert result == {
            "month": 4,
            "year_digit": 6,
            "option_type": "CALL",
            "strike": 2800.0,
            "is_weekly": False,
            "week": None,
        }

    def test_parse_put(self):
        """Parse a put option symbol."""
        result = parse_option_symbol("OGM6P2600")
        assert result == {
            "month": 6,
            "year_digit": 6,
            "option_type": "PUT",
            "strike": 2600.0,
            "is_weekly": False,
            "week": None,
        }

    def test_invalid_prefix(self):
        """Non-OG prefix should return None."""
        assert parse_option_symbol("GCJ6C2800") is None

    def test_invalid_month_code(self):
        """Invalid month code should return None."""
        assert parse_option_symbol("OGA6C2800") is None

    def test_invalid_option_type(self):
        """Invalid option type should return None."""
        assert parse_option_symbol("OGJ6X2800") is None

    def test_too_short(self):
        """Too short symbol should return None."""
        assert parse_option_symbol("OGJ6C") is None

    def test_roundtrip(self):
        """Build and parse should be consistent."""
        original = build_option_symbol(month=9, year=2027, option_type="P", strike=3100)
        parsed = parse_option_symbol(original)
        assert parsed["month"] == 9
        assert parsed["year_digit"] == 7
        assert parsed["option_type"] == "PUT"
        assert parsed["strike"] == 3100.0

    def test_parse_spaced_call(self):
        """Parse a live spaced call symbol (Rithmic format)."""
        assert parse_option_symbol("OGQ6 C2650") == {
            "month": 8,
            "year_digit": 6,
            "option_type": "CALL",
            "strike": 2650.0,
            "is_weekly": False,
            "week": None,
        }

    def test_parse_spaced_put(self):
        """Parse a live spaced put symbol with a five-digit strike."""
        assert parse_option_symbol("OGQ6 P10000") == {
            "month": 8,
            "year_digit": 6,
            "option_type": "PUT",
            "strike": 10000.0,
            "is_weekly": False,
            "week": None,
        }

    def test_spaced_invalid_option_type(self):
        """Spaced symbol with a non-C/P type returns None."""
        assert parse_option_symbol("OGQ6 X2650") is None

    def test_spaced_empty_strike(self):
        """Spaced symbol with no strike returns None."""
        assert parse_option_symbol("OGQ6 ") is None

    def test_spaced_malformed_root(self):
        """Spaced symbol with an unparseable root length (6 chars) returns None."""
        assert parse_option_symbol("OG1AQ6 C2650") is None

    def test_compact_with_extra_digit_still_rejected(self):
        """Legacy guard: compact symbol with a stray digit stays unsupported."""
        assert parse_option_symbol("OG1J6C2800") is None

    def test_parse_weekly_thursday_call(self):
        """Parse a Mon/Tue/Wed/Thu weekly call (G1R = Thursday week 1)."""
        assert parse_option_symbol("G1RM6 C3250") == {
            "month": 6,
            "year_digit": 6,
            "option_type": "CALL",
            "strike": 3250.0,
            "is_weekly": True,
            "week": 1,
        }

    def test_parse_weekly_friday_put(self):
        """Parse a Friday weekly put (OG1 = Friday week 1) with a five-digit strike."""
        assert parse_option_symbol("OG1M6 P5755") == {
            "month": 6,
            "year_digit": 6,
            "option_type": "PUT",
            "strike": 5755.0,
            "is_weekly": True,
            "week": 1,
        }

    def test_parse_weekly_week_digit_extraction(self):
        """Week digit comes from product[1] for G{w}{D} and product[2] for OG{w}."""
        assert parse_option_symbol("G3WM6 C3500")["week"] == 3
        assert parse_option_symbol("OG4M6 C3500")["week"] == 4

    def test_parse_weekly_month_year_extraction(self):
        """Weekly month/year come from the trailing two root characters."""
        parsed = parse_option_symbol("OG2N6 C3250")
        assert parsed["month"] == 7  # N = July
        assert parsed["year_digit"] == 6
        assert parsed["is_weekly"] is True

    def test_weekly_invalid_month_code_rejected(self):
        """A 5-char root with a non-month letter in the month slot returns None."""
        assert parse_option_symbol("G1RA6 C3250") is None

    def test_weekly_invalid_option_type_rejected(self):
        """A weekly root with a non-C/P type returns None."""
        assert parse_option_symbol("G1RM6 X3250") is None


class TestMonthlyOptionPolicy:
    """Tests for the canonical supported GC option symbol policy."""

    def test_default_products_monthly_only(self):
        assert DEFAULT_GC_OPTION_PRODUCTS == ["OG"]

    def test_resolve_option_expiration_uses_the_og_termination_rule(self):
        """OGJ6 terminates 2026-03-26. The third Friday of April is 2026-04-17,
        22 days late, and is what this returned until the OG rule landed."""
        expiration = resolve_option_expiration(month=4, year_digit=6, as_of=date(2026, 1, 1))
        assert expiration == date(2026, 3, 26)
        assert expiration != get_third_friday(2026, 4)

    def test_adv_fetcher_uses_shared_monthly_parser(self):
        from booksmart.options.uoa.adv_fetcher import ADVFetcher

        parsed = ADVFetcher()._parse_option_symbol("OGJ6C2800")
        assert parsed == {
            "strike": 2800.0,
            "expiration": date(2026, 3, 26),
            "option_type": "C",
        }

    def test_adv_fetcher_rejects_unsupported_symbol_format(self):
        from booksmart.options.uoa.adv_fetcher import ADVFetcher

        assert ADVFetcher()._parse_option_symbol("OG1J6C2800") is None


class TestCalculateStrikeRange:
    """Tests for strike range calculation."""

    def test_basic_range(self):
        """Calculate strikes within ±15% of spot."""
        strikes = calculate_strike_range(
            spot_price=3000.0,
            range_pct=0.15,
            interval_near=10.0,
            interval_far=50.0,
            near_threshold=0.05,
        )

        # Should include strikes from 2550 to 3450
        assert min(strikes) >= 2550
        assert max(strikes) <= 3450

        # Should include ATM strikes
        assert 3000.0 in strikes

        assert strikes == sorted(strikes)

    def test_near_atm_fine_intervals(self):
        """Near ATM should use $10 intervals."""
        strikes = calculate_strike_range(
            spot_price=3000.0,
            range_pct=0.15,
            interval_near=10.0,
            interval_far=50.0,
            near_threshold=0.05,
        )

        # Near ATM (2850-3150), should have $10 intervals
        near_strikes = [s for s in strikes if 2850 <= s <= 3150]
        for i in range(1, len(near_strikes)):
            diff = near_strikes[i] - near_strikes[i - 1]
            assert diff <= 10.0, f"Near ATM interval too large: {diff}"

    def test_far_otm_coarse_intervals(self):
        """Far OTM should use $50 intervals."""
        strikes = calculate_strike_range(
            spot_price=3000.0,
            range_pct=0.15,
            interval_near=10.0,
            interval_far=50.0,
            near_threshold=0.05,
        )

        # Far OTM below (< 2850)
        far_low = sorted([s for s in strikes if s < 2850])
        if len(far_low) >= 2:
            for i in range(1, len(far_low)):
                diff = far_low[i] - far_low[i - 1]
                assert diff >= 10.0  # At least $10 apart

    def test_no_duplicates(self):
        """Strike list should have no duplicates."""
        strikes = calculate_strike_range(spot_price=3000.0)
        assert len(strikes) == len(set(strikes))


class TestRithmicOptionsConfig:
    """Tests for RithmicOptionsConfig."""

    def test_default_values(self):
        """Config should have sensible defaults."""
        config = RithmicOptionsConfig()
        assert config.underlying == "GC"
        assert config.exchange == "COMEX"
        assert config.strike_range_pct == 0.15
        assert config.expirations_months == 3
        assert config.risk_free_rate == 0.05

    def test_weekly_defaults(self):
        """Weekly allow-list defaults to the 25 probe codes; cap defaults to 14."""
        config = RithmicOptionsConfig()
        assert config.weekly_max_days_to_expiry == 14
        assert len(config.weekly_option_products) == 25
        assert "OG1" in config.weekly_option_products
        assert "G1R" in config.weekly_option_products
        # Monthly allow-list stays OG-only.
        assert config.option_products == ["OG"]

    def test_weekly_env_overrides(self, monkeypatch):
        """RITHMIC_WEEKLY_* env vars override the weekly allow-list and cap."""
        monkeypatch.setenv("RITHMIC_WEEKLY_OPTION_PRODUCTS", '["OG1", "G1R"]')
        monkeypatch.setenv("RITHMIC_WEEKLY_MAX_DAYS_TO_EXPIRY", "7")
        config = RithmicOptionsConfig()
        assert config.weekly_option_products == ["OG1", "G1R"]
        assert config.weekly_max_days_to_expiry == 7


@pytest.mark.skipif(
    not (importlib.util.find_spec("msgpack") and importlib.util.find_spec("nats")),
    reason="msgpack not installed (NATS deps optional locally)",
)
class TestNatsOptionsFeed:
    """Tests for NatsOptionsFeed."""

    def _make_feed(self):
        from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed

        return NatsOptionsFeed()

    def _make_connected_feed(self):
        feed = self._make_feed()
        feed._connected = True
        feed._shared_nc = MagicMock()
        feed._shared_nc.is_connected = True
        return feed

    def test_provides_greeks_false(self):
        """NATS feed does not provide greeks."""
        feed = self._make_feed()
        assert feed.provides_greeks() is False

    def test_is_streaming_true(self):
        """NATS feed is a streaming feed."""
        feed = self._make_feed()
        assert feed.is_streaming() is True

    def test_initial_status(self):
        """Initial status should show disconnected."""
        feed = self._make_feed()
        status = feed.get_status()
        assert status.connected is False
        assert status.streaming is False
        assert status.provider == "nats"

    def test_current_status_connected_without_subscription(self):
        feed = self._make_connected_feed()
        assert feed.current_options_status() == (
            False,
            "Options feed connected — chain not subscribed",
        )

    def test_current_status_waiting_for_first_quote(self):
        feed = self._make_connected_feed()
        feed._subscribe_requested_underlying = "GC"
        feed._last_discovered_count = 12
        feed._last_matched_count = 8
        feed._subscribed_symbols = {"OGJ6C2800"}
        feed._awaiting_first_quote = True

        assert feed.current_options_status() == (False, "Waiting for first live options quote")

    def test_current_status_connected_after_first_quote(self):
        feed = self._make_connected_feed()
        feed._subscribe_requested_underlying = "GC"
        feed._last_discovered_count = 12
        feed._last_matched_count = 8
        feed._subscribed_symbols = {"OGJ6C2800"}
        feed._quotes["OGJ6C2800"] = MagicMock()

        assert feed.current_options_status() == (True, "")

    def test_filter_discovered_options_monthly_only(self):
        feed = self._make_feed()
        kept = feed._filter_discovered_options(
            [
                {
                    "symbol": "OGJ6C2800",
                    "put_call_indicator": "C",
                    "product_code": "OG",
                    "strike_price": 2800.0,
                    "expiration": "",
                },
                {
                    "symbol": "OG1J6C2800",
                    "put_call_indicator": "C",
                    "product_code": "OG1",
                    "strike_price": 2800.0,
                    "expiration": "",
                },
            ],
            spot=2800.0,
        )

        assert kept == ["OGJ6C2800"]

    def test_enqueue_snapshot_keeps_latest_snapshot_on_overflow(self):
        from booksmart.options.types import OptionsChainSnapshot

        feed = self._make_feed()
        feed._update_queue = asyncio.Queue(maxsize=1)

        first = OptionsChainSnapshot(
            underlying="GC",
            spot_price=2800.0,
            quotes=[],
            timestamp=datetime(2026, 4, 15, tzinfo=timezone.utc),
            provider="nats",
        )
        second = OptionsChainSnapshot(
            underlying="GC",
            spot_price=2810.0,
            quotes=[],
            timestamp=datetime(2026, 4, 15, 0, 0, 1, tzinfo=timezone.utc),
            provider="nats",
        )

        feed._enqueue_snapshot(first)
        feed._enqueue_snapshot(second)

        assert feed.queue_overflow_drops == 1
        assert feed._update_queue.get_nowait() is second

    @pytest.mark.asyncio
    async def test_fetch_chain_not_connected(self):
        """fetch_chain should return None if not connected."""
        feed = self._make_feed()
        result = await feed.fetch_chain("GC")
        assert result is None

    def test_filter_passes_spaced_symbol_within_new_dte_cap(self):
        """Spaced live symbols pass the filter; OGQ6 at 54 DTE clears the 75 cap."""
        feed = self._make_feed()
        today = datetime.now(timezone.utc).date()
        exp = (today + timedelta(days=54)).strftime("%Y%m%d")
        kept = feed._filter_discovered_options(
            [
                {
                    "symbol": "OGQ6 C2650",
                    "put_call_indicator": "C",
                    "product_code": "OG",
                    "strike_price": 2650.0,
                    "expiration": exp,
                },
                {
                    "symbol": "OGQ6 P2600",
                    "put_call_indicator": "P",
                    "product_code": "OG",
                    "strike_price": 2600.0,
                    "expiration": exp,
                },
            ],
            spot=2650.0,
        )
        assert kept == ["OGQ6 C2650", "OGQ6 P2600"]

    def test_filter_rejects_beyond_dte_cap(self):
        """Instruments past the 75-day cap are dropped."""
        feed = self._make_feed()
        today = datetime.now(timezone.utc).date()
        exp = (today + timedelta(days=120)).strftime("%Y%m%d")
        kept = feed._filter_discovered_options(
            [
                {
                    "symbol": "OGZ6 C2650",
                    "put_call_indicator": "C",
                    "product_code": "OG",
                    "strike_price": 2650.0,
                    "expiration": exp,
                }
            ],
            spot=2650.0,
        )
        assert kept == []

    def test_resolve_expiry_prefers_discovery_map(self):
        """_resolve_expiry returns the discovered expiry over the heuristic."""
        from booksmart.options.feeds.config import parse_option_symbol as _p

        feed = self._make_feed()
        feed._expiry_by_root["OGQ6"] = datetime(2026, 7, 28, tzinfo=timezone.utc)
        parsed = _p("OGQ6 C2650")
        assert feed._resolve_expiry("OGQ6 C2650", parsed) == datetime(
            2026, 7, 28, tzinfo=timezone.utc
        )

    def test_resolve_expiry_falls_back_to_heuristic(self):
        """Without a discovery entry, _resolve_expiry uses the third-Friday heuristic."""
        from booksmart.options.feeds.config import (
            parse_option_symbol as _p,
        )
        from booksmart.options.feeds.config import (
            resolve_option_expiration,
        )

        feed = self._make_feed()
        parsed = _p("OGQ6 C2650")
        heuristic = resolve_option_expiration(parsed["month"], parsed["year_digit"])
        resolved = feed._resolve_expiry("OGQ6 C2650", parsed)
        assert resolved.date() == heuristic
        assert resolved.tzinfo is not None

    def test_candidate_option_contracts_are_og_codes(self):
        """Candidate option contracts map GC futures roots to OG codes."""
        feed = self._make_feed()
        codes = feed._candidate_option_contracts()
        assert len(codes) == 2
        assert all(c.startswith("OG") and len(c) == 4 for c in codes)

    def test_populate_expiry_map_from_instruments(self):
        """Discovery instruments seed _expiry_by_root keyed by root."""
        feed = self._make_feed()
        feed._populate_expiry_map(
            [
                {"symbol": "OGQ6 C2650", "expiration": "20260728"},
                {"symbol": "OGQ6 P2600", "expiration": "20260728"},
                {"symbol": "BAD", "expiration": "20260728"},
                {"symbol": "OGZ6 C2650", "expiration": "bogus"},
            ]
        )
        assert feed._expiry_by_root == {
            "OGQ6": expiry_datetime_utc(date(2026, 7, 28))
        }

    def test_populate_expiry_map_keeps_weekly_roots(self):
        """Weekly spaced symbols seed the per-root map under their full root."""
        feed = self._make_feed()
        feed._populate_expiry_map(
            [{"symbol": "G1RM6 C3250", "expiration": "20260604"}]
        )
        assert feed._expiry_by_root == {
            "G1RM6": expiry_datetime_utc(date(2026, 6, 4))
        }

    def test_root_of_returns_full_weekly_token(self):
        """_root_of keeps the full spaced token (5-char weekly root intact)."""
        feed = self._make_feed()
        assert feed._root_of("G1RM6 C3250") == "G1RM6"
        assert feed._root_of("OGQ6 C2650") == "OGQ6"
        # Legacy compact form stays OG + month + year.
        assert feed._root_of("OGJ6C3000") == "OGJ6"

    def test_underlying_for_root_monthly_uses_settlement_contract(self):
        """A monthly root settles into the contract its own chain terminates in.

        OGQ6 exercises into GCQ6. Not date-independent any more: the anchor is
        computed from the expiry, and both dates below are on or before OGQ6's
        2026-07-28 termination, so both land on GCQ6. The second is the
        inclusive boundary and it is what kills the strict-comparator mutant.
        """
        feed = self._make_feed()
        for expiry in (
            datetime(2026, 6, 4, tzinfo=timezone.utc),
            datetime(2026, 7, 28, tzinfo=timezone.utc),
        ):
            assert feed._underlying_for_root("OGQ6", expiry) == "GCQ6"

    def test_underlying_for_root_weekly(self):
        """Weekly G1RM6 (expiry 2026-06-04) settles into GCQ6 (probe-pinned).

        ``calculate_option_expiry('M', 2026)`` is before this weekly's expiry
        and ``calculate_option_expiry('Q', 2026)`` is on or after it, so GCQ6
        is the anchor. The seeded map is now inert here.
        """
        feed = self._make_feed()
        feed._expiry_by_root["OGQ6"] = datetime(2026, 7, 28, tzinfo=timezone.utc)
        underlying = feed._underlying_for_root(
            "G1RM6", datetime(2026, 6, 4, tzinfo=timezone.utc)
        )
        assert underlying == "GCQ6"

    def test_underlying_for_root_weekly_back_half_of_monthly_window(self):
        """A July-2 weekly still anchors to GCQ6.

        ``get_front_month`` would answer GCV6 here, because it rolls on first
        notice (2026-06-30) while the OGQ6 chain runs to 2026-07-28. This is
        the case that separates the calendar walk from the front month.
        """
        feed = self._make_feed()
        feed._expiry_by_root["OGQ6"] = datetime(2026, 7, 28, tzinfo=timezone.utc)
        feed._expiry_by_root["OGV6"] = datetime(2026, 9, 28, tzinfo=timezone.utc)
        underlying = feed._underlying_for_root(
            "G1RN6", datetime(2026, 7, 2, tzinfo=timezone.utc)
        )
        assert underlying == "GCQ6"

    def test_underlying_for_root_weekly_past_monthly_boundary(self):
        """A weekly expiring after OGQ6's expiry anchors to the next monthly."""
        feed = self._make_feed()
        feed._expiry_by_root["OGQ6"] = datetime(2026, 7, 28, tzinfo=timezone.utc)
        feed._expiry_by_root["OGV6"] = datetime(2026, 9, 28, tzinfo=timezone.utc)
        underlying = feed._underlying_for_root(
            "G1MQ6", datetime(2026, 8, 7, tzinfo=timezone.utc)
        )
        assert underlying == "GCV6"

    def test_underlying_for_root_weekly_with_no_discovered_monthlies(self):
        """Discovery is not consulted at all, so an empty map changes nothing."""
        feed = self._make_feed()
        assert feed._expiry_by_root == {}
        underlying = feed._underlying_for_root(
            "G1RM6", datetime(2026, 6, 4, tzinfo=timezone.utc)
        )
        assert underlying == "GCQ6"

    def test_underlying_for_root_serial_monthly_anchors_to_a_cycle_month(self):
        """A serial-month OG root settles into the next listed GC contract.

        COMEX lists gold options on Jan/Mar/May/Jul/Sep/Nov as well, and there
        is no GCU6 or GCX6 future for those to exercise into. Spelling the
        underlying from the root's own letter therefore asks the bridge for a
        contract that does not exist, and a template-105 subscription on one
        returns no trades and no open interest while the per-symbol quotes
        keep arriving (D-A1.1).

        The last two cases pass before the fix as well as after. They are the
        boundary: an option terminating on the same day as a cycle month's own
        OG chain settles into that month, which is what makes the comparator
        inclusive (D-A1.3).
        """
        feed = self._make_feed()
        cases = [
            ("OGU6", datetime(2026, 8, 25, tzinfo=timezone.utc), "GCV6"),
            ("OGX6", datetime(2026, 10, 27, tzinfo=timezone.utc), "GCZ6"),
            ("OGQ6", datetime(2026, 7, 28, tzinfo=timezone.utc), "GCQ6"),
            ("OGV6", datetime(2026, 9, 24, tzinfo=timezone.utc), "GCV6"),
        ]
        for root, expiry, expected in cases:
            got = feed._underlying_for_root(root, expiry)
            assert got == expected, (
                f"{root} expiring {expiry.date()} anchored to {got}, expected "
                f"{expected}: the first listed GC contract whose own OG chain "
                f"terminates on or after this option's expiry"
            )

    def test_underlying_for_root_weekly_ignores_the_discovered_monthlies(self):
        """A weekly anchors on the calendar, not on what discovery returned.

        The map below is this morning's live one: the September serial chain
        timed out inside the bridge, so only OGV6 and the serial OGX6 came
        back. The old rule read the letter of the nearest monthly ON or AFTER
        the weekly, which made every weekly's anchor a function of the last
        search rather than of the listing calendar.

        The 2026-09-25 case is the one date where anchoring on the monthly OG
        termination and anchoring on the calendar's futures date disagree:
        OGV6 terminates 09-24, so a 09-25 weekly is past the October chain and
        belongs to December, while GCV6's own ``expiry_date`` is 09-28. It is
        the case with no tape behind it and it is the one to watch (D-A1.1).
        """
        feed = self._make_feed()
        feed._expiry_by_root["OGV6"] = datetime(2026, 9, 24, tzinfo=timezone.utc)
        feed._expiry_by_root["OGX6"] = datetime(2026, 10, 27, tzinfo=timezone.utc)
        cases = [
            (datetime(2026, 10, 1, tzinfo=timezone.utc), "GCZ6"),
            (datetime(2026, 9, 25, tzinfo=timezone.utc), "GCZ6"),
            (datetime(2026, 9, 18, tzinfo=timezone.utc), "GCV6"),
        ]
        for expiry, expected in cases:
            got = feed._underlying_for_root("G1WV6", expiry)
            assert got == expected, (
                f"weekly expiring {expiry.date()} anchored to {got}, expected "
                f"{expected}; _expiry_by_root held {sorted(feed._expiry_by_root)}"
            )

    def test_underlying_for_root_reads_no_other_root_from_the_payload(self):
        """Deleting a monthly from the expiry map must move no anchor.

        This is the defect stated as a property. On 2026-09-18 the bridge
        answered without OGV6 and every weekly's anchor moved with it. The
        anchor still reads the expiring instrument's OWN expiration; what it
        stops reading is every OTHER root's, so the two answers below are
        equal by construction (D-A1.1).
        """
        expiries = [
            datetime(2026, 9, 18, tzinfo=timezone.utc),
            datetime(2026, 9, 25, tzinfo=timezone.utc),
            datetime(2026, 10, 1, tzinfo=timezone.utc),
        ]
        empty = self._make_feed()
        seeded = self._make_feed()
        seeded._expiry_by_root["OGV6"] = datetime(2026, 9, 24, tzinfo=timezone.utc)
        seeded._expiry_by_root["OGX6"] = datetime(2026, 10, 27, tzinfo=timezone.utc)
        for expiry in expiries:
            without = empty._underlying_for_root("G1WV6", expiry)
            with_map = seeded._underlying_for_root("G1WV6", expiry)
            assert without == with_map, (
                f"weekly expiring {expiry.date()} anchored to {without} with an "
                f"empty expiry map and {with_map} with OGV6 and OGX6 in it; the "
                f"anchor must not depend on what discovery returned"
            )

    def test_filter_weekly_rejected_beyond_weekly_cap(self):
        """A weekly product at 15 DTE is dropped by the 14-day weekly cap."""
        feed = self._make_feed()
        now = datetime(2026, 6, 4, tzinfo=timezone.utc)
        exp = (now.date() + timedelta(days=15)).strftime("%Y%m%d")
        kept = feed._filter_discovered_options(
            [
                {
                    "symbol": "OG1M6 C3250",
                    "put_call_indicator": "C",
                    "product_code": "OG1",
                    "strike_price": 3250.0,
                    "expiration": exp,
                }
            ],
            spot=3250.0,
            now=now,
        )
        assert kept == []

    def test_filter_weekly_keeps_0dte(self):
        """A weekly 0DTE chain (expiry == today) is kept all day."""
        feed = self._make_feed()
        now = datetime(2026, 6, 4, 18, tzinfo=timezone.utc)
        exp = now.date().strftime("%Y%m%d")
        kept = feed._filter_discovered_options(
            [
                {
                    "symbol": "G1RM6 C3250",
                    "put_call_indicator": "C",
                    "product_code": "G1R",
                    "strike_price": 3250.0,
                    "expiration": exp,
                }
            ],
            spot=3250.0,
            now=now,
        )
        assert kept == ["G1RM6 C3250"]

    def test_filter_drops_expired_root(self):
        """An expired weekly root (DTE < 0) is dropped even though searchable."""
        feed = self._make_feed()
        now = datetime(2026, 6, 4, tzinfo=timezone.utc)
        exp = (now.date() - timedelta(days=3)).strftime("%Y%m%d")
        kept = feed._filter_discovered_options(
            [
                {
                    "symbol": "G1MM6 C3250",
                    "put_call_indicator": "C",
                    "product_code": "G1M",
                    "strike_price": 3250.0,
                    "expiration": exp,
                }
            ],
            spot=3250.0,
            now=now,
        )
        assert kept == []

    def test_filter_monthly_keeps_60d(self):
        """A monthly OG chain at 60 DTE clears the 75-day monthly cap."""
        feed = self._make_feed()
        now = datetime(2026, 6, 4, tzinfo=timezone.utc)
        exp = (now.date() + timedelta(days=60)).strftime("%Y%m%d")
        kept = feed._filter_discovered_options(
            [
                {
                    "symbol": "OGQ6 C2650",
                    "put_call_indicator": "C",
                    "product_code": "OG",
                    "strike_price": 2650.0,
                    "expiration": exp,
                }
            ],
            spot=2650.0,
            now=now,
        )
        assert kept == ["OGQ6 C2650"]


def _pack_tick(fields: dict[int, object]) -> bytes:
    """Pack a NormalizedTick as the MessagePack int-keyed array the C# bridge sends."""
    import msgpack

    arr = [None] * max(25, max(fields) + 1)
    for key, value in fields.items():
        arr[key] = value
    return msgpack.packb(arr, use_bin_type=True)


class _Msg:
    """Minimal NATS message stand-in carrying a msgpack payload."""

    def __init__(self, data: bytes) -> None:
        self.data = data


@pytest.mark.skipif(
    not (importlib.util.find_spec("msgpack") and importlib.util.find_spec("nats")),
    reason="msgpack not installed (NATS deps optional locally)",
)
class TestOptionTradeHandler:
    """Tests for NatsOptionsFeed._on_option_trade."""

    def _make_feed(self):
        from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed

        feed = NatsOptionsFeed()
        feed._expiry_by_root["OGQ6"] = datetime(2026, 7, 28, tzinfo=timezone.utc)
        return feed

    @pytest.mark.asyncio
    async def test_trade_volume_cumulative(self):
        """Key 8 (cumulative session volume) is used verbatim when present."""
        feed = self._make_feed()
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 30, 8: 500}))
        )
        assert feed._quotes["OGQ6 C2650"].volume == 500

    @pytest.mark.asyncio
    async def test_trade_volume_accumulates_when_absent(self):
        """With key 8 == 0 the handler accumulates prior volume + trade size."""
        feed = self._make_feed()
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 100, 8: 0}))
        )
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.7, 6: 30, 8: 0}))
        )
        assert feed._quotes["OGQ6 C2650"].volume == 130

    @pytest.mark.asyncio
    async def test_trade_sets_last_price(self):
        """The rebuilt quote carries the trade price as last."""
        feed = self._make_feed()
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 13.25, 6: 5, 8: 5}))
        )
        assert feed._quotes["OGQ6 C2650"].last == 13.25

    @pytest.mark.asyncio
    async def test_snapshot_frame_is_not_delivered_as_a_print(self):
        """A vendor snapshot restates a trade that already happened (B7/D-B7b)."""
        captured = []
        feed = self._make_feed()
        feed.set_trade_callback(lambda t: captured.append(t) or _noop())
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 30, 8: 500, 26: True}))
        )
        assert captured == []
        assert feed.snapshot_frames_skipped == 1

    @pytest.mark.asyncio
    async def test_snapshot_frame_moves_last_and_not_volume(self):
        """The price is real information; the size and the session volume are not."""
        feed = self._make_feed()
        feed._connected = True  # arrange: fetch_chain returns None when disconnected
        feed._streaming = True  # arrange: and subscribes, then sleeps, when not streaming
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 100, 8: 0}))
        )
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.9, 6: 30, 8: 0, 26: True}))
        )
        chain = await feed.fetch_chain("GC")
        quote = next(q for q in chain.quotes if q.symbol == "OGQ6 C2650")
        assert quote.volume == 100
        assert quote.last == 12.9

    @pytest.mark.asyncio
    async def test_snapshot_frame_still_clears_the_first_quote_gate(self):
        """D-B7c: a snapshot IS the last known price, so it must not leave a symbol dark."""
        feed = self._make_feed()
        # arrange: connected and subscribed, so the gate is all that stands between the
        # feed and a healthy status
        feed._connected = True
        feed._shared_nc = MagicMock(is_connected=True)
        feed._subscribe_requested_underlying = "GC"
        feed._subscribed_symbols = {"OGQ6 C2650"}
        feed._awaiting_first_quote = True  # arrange: the state a resubscribe leaves
        published = []
        feed.set_status_callback(lambda ok, reason: published.append((ok, reason)))
        assert published == [(False, "Waiting for first live options quote")]
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 30, 8: 500, 26: True}))
        )
        assert published[-1] == (True, ""), f"after the snapshot the feed said {published[-1]}"

    @pytest.mark.asyncio
    async def test_trade_uses_discovered_expiry(self):
        """Trade quote/expiry use the discovered expiration, not the heuristic."""
        captured = []
        feed = self._make_feed()
        feed.set_trade_callback(lambda t: captured.append(t) or _noop())
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 5, 8: 5}))
        )
        assert captured[0].expiry == datetime(2026, 7, 28, tzinfo=timezone.utc)

    @pytest.mark.asyncio
    async def test_aggressor_buy_mapping(self):
        """Aggressor code 1 maps to TradeSide.BUY."""
        from booksmart.options.uoa.types import TradeSide

        captured = []
        feed = self._make_feed()
        feed.set_trade_callback(lambda t: captured.append(t) or _noop())
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 5, 7: 1, 8: 5}))
        )
        assert captured[0].aggressor == TradeSide.BUY
        assert captured[0].trade_side == TradeSide.BUY

    @pytest.mark.asyncio
    async def test_aggressor_sell_mapping(self):
        """Aggressor code 2 maps to TradeSide.SELL."""
        from booksmart.options.uoa.types import TradeSide

        captured = []
        feed = self._make_feed()
        feed.set_trade_callback(lambda t: captured.append(t) or _noop())
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 5, 7: 2, 8: 5}))
        )
        assert captured[0].aggressor == TradeSide.SELL

    @pytest.mark.asyncio
    async def test_aggressor_unknown_is_none(self):
        """Aggressor code 0 leaves aggressor unset (None)."""
        captured = []
        feed = self._make_feed()
        feed.set_trade_callback(lambda t: captured.append(t) or _noop())
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 5, 7: 0, 8: 5}))
        )
        assert captured[0].aggressor is None

    @pytest.mark.asyncio
    async def test_callback_fired_with_option_trade(self):
        """The trade callback receives a populated OptionTrade."""
        from booksmart.options.uoa.types import OptionSide, OptionTrade

        captured = []

        async def _cb(trade):
            captured.append(trade)

        feed = self._make_feed()
        feed.set_trade_callback(_cb)
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 7, 8: 7}))
        )
        assert len(captured) == 1
        trade = captured[0]
        assert isinstance(trade, OptionTrade)
        assert trade.symbol == "OGQ6 C2650"
        assert trade.option_type == OptionSide.CALL
        assert trade.strike == 2650.0
        assert trade.size == 7
        assert trade.price == 12.5

    @pytest.mark.asyncio
    async def test_callback_exception_is_logged_not_raised(self, caplog):
        """A failing trade callback logs at exception level and never propagates."""
        import logging

        async def _boom(trade):
            raise RuntimeError("uoa pipeline broken")

        feed = self._make_feed()
        feed.set_trade_callback(_boom)
        with caplog.at_level(logging.ERROR, logger="booksmart.options.feeds.nats_options_feed"):
            await feed._on_option_trade(
                _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 5, 8: 5}))
            )
        assert "Option trade callback failed" in caplog.text
        # The quote update itself still landed despite the callback failure.
        assert feed._quotes["OGQ6 C2650"].last == 12.5

    @pytest.mark.asyncio
    async def test_trade_bid_ask_from_cached_quote(self):
        """Trade bid/ask come from the cached BBO quote when available."""
        feed = self._make_feed()
        # Seed a BBO first so the trade can attach bid/ask context.
        await feed._on_option_bbo(
            _Msg(_pack_tick({1: "OGQ6 C2650", 9: 12.4, 11: 12.6}))
        )
        captured = []
        feed.set_trade_callback(lambda t: captured.append(t) or _noop())
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 12.5, 6: 5, 8: 5}))
        )
        assert captured[0].bid == 12.4
        assert captured[0].ask == 12.6

    @pytest.mark.asyncio
    async def test_bbo_after_trade_preserves_volume_and_last(self):
        """A BBO update keeps trade-populated volume/last and refreshes bid/ask."""
        feed = self._make_feed()
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "OGQ6 C2650", 5: 13.0, 6: 40, 8: 250}))
        )
        await feed._on_option_bbo(
            _Msg(_pack_tick({1: "OGQ6 C2650", 9: 12.9, 11: 13.1}))
        )
        quote = feed._quotes["OGQ6 C2650"]
        assert quote.volume == 250
        assert quote.last == 13.0
        assert quote.bid == 12.9
        assert quote.ask == 13.1

    @pytest.mark.asyncio
    async def test_oi_only_bbo_preserves_prior_bid_ask(self):
        """An OI-only BBO tick (bid==ask==0) carries OI forward without wiping bid/ask."""
        feed = self._make_feed()
        # Seed a real two-sided BBO.
        await feed._on_option_bbo(
            _Msg(_pack_tick({1: "OGQ6 C2650", 9: 12.4, 11: 12.6}))
        )
        # OI carrier (template 158): BBO-typed tick with only open_interest set.
        await feed._on_option_bbo(
            _Msg(_pack_tick({1: "OGQ6 C2650", 24: 1234}))
        )
        quote = feed._quotes["OGQ6 C2650"]
        assert quote.bid == 12.4
        assert quote.ask == 12.6
        assert quote.open_interest == 1234

    @pytest.mark.asyncio
    async def test_bbo_monthly_is_not_weekly(self):
        """A monthly BBO builds a quote flagged is_weekly=False."""
        feed = self._make_feed()
        await feed._on_option_bbo(
            _Msg(_pack_tick({1: "OGQ6 C2650", 9: 12.4, 11: 12.6}))
        )
        assert feed._quotes["OGQ6 C2650"].is_weekly is False

    @pytest.mark.asyncio
    async def test_bbo_weekly_symbol_sets_is_weekly(self):
        """A weekly spaced BBO is accepted and the quote is flagged is_weekly."""
        feed = self._make_feed()
        feed._expiry_by_root["G1RM6"] = datetime(2026, 6, 4, tzinfo=timezone.utc)
        await feed._on_option_bbo(
            _Msg(_pack_tick({1: "G1RM6 C3250", 9: 8.0, 11: 9.0}))
        )
        quote = feed._quotes["G1RM6 C3250"]
        assert quote.is_weekly is True
        assert quote.strike == 3250.0
        assert quote.expiration == datetime(2026, 6, 4, tzinfo=timezone.utc)

    @pytest.mark.asyncio
    async def test_trade_weekly_symbol_sets_is_weekly(self):
        """A weekly spaced trade is accepted end-to-end and flagged is_weekly."""
        feed = self._make_feed()
        feed._expiry_by_root["G1RM6"] = datetime(2026, 6, 4, tzinfo=timezone.utc)
        captured = []
        feed.set_trade_callback(lambda t: captured.append(t) or _noop())
        await feed._on_option_trade(
            _Msg(_pack_tick({1: "G1RM6 C3250", 5: 8.5, 6: 5, 8: 5}))
        )
        quote = feed._quotes["G1RM6 C3250"]
        assert quote.is_weekly is True
        assert quote.last == 8.5
        # The UOA-facing OptionTrade still carries the weekly strike/expiry.
        assert captured[0].symbol == "G1RM6 C3250"
        assert captured[0].strike == 3250.0


def _noop():
    """Return a completed awaitable so a sync lambda can register as the callback."""

    async def _inner():
        return None

    return _inner()


@pytest.mark.skipif(
    not (importlib.util.find_spec("msgpack") and importlib.util.find_spec("nats")),
    reason="msgpack not installed (NATS deps optional locally)",
)
class TestOptionsCommandPayloads:
    """Tests for the NATS command payloads sent to the C# bridge."""

    class _FakeSub:
        async def unsubscribe(self):
            return None

    class _FakeNats:
        """Captures published commands and subscribed subjects."""

        def __init__(
            self, expiration: str = "20260728", symbol: str = "OGQ6 C2650"
        ) -> None:
            self.is_connected = True
            self.published: list[tuple[str, dict]] = []
            self.subscribed: list[str] = []
            self.expiration = expiration
            self.symbol = symbol
            self._reply_cb = None
            self._reply_subject = None

        async def publish(self, subject, data):
            import json

            payload = json.loads(data.decode("utf-8"))
            self.published.append((subject, payload))
            # When the feed publishes list_options, immediately answer on the
            # discovered subject so _discover_listed_options resolves.
            if payload.get("action") == "list_options" and self._reply_cb is not None:
                reply = json.dumps(
                    {
                        "instruments": [
                            {
                                "symbol": self.symbol,
                                "put_call_indicator": "C",
                                "product_code": "OG",
                                "strike_price": 2650.0,
                                "expiration": self.expiration,
                            }
                        ]
                    }
                ).encode()
                await self._reply_cb(_Msg(reply))

        async def subscribe(self, subject, cb=None, **kwargs):
            self.subscribed.append(subject)
            if subject.startswith("rithmic.options.discovered."):
                self._reply_cb = cb
                self._reply_subject = subject
            return TestOptionsCommandPayloads._FakeSub()

    def _make_feed(self, fake_nc):
        from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed

        feed = NatsOptionsFeed(shared_nats_client=fake_nc)
        feed._connected = True
        return feed

    @pytest.mark.asyncio
    async def test_list_options_command_carries_option_contracts(self):
        """_discover_listed_options sends list_options with underlying + option_contracts."""
        fake = self._FakeNats()
        feed = self._make_feed(fake)

        instruments = await feed._discover_listed_options("GCQ6", "COMEX", spot=2650.0)

        assert instruments and instruments[0]["symbol"] == "OGQ6 C2650"
        list_cmds = [p for s, p in fake.published if p.get("action") == "list_options"]
        assert len(list_cmds) == 1
        cmd = list_cmds[0]
        assert cmd["underlying"] == "GCQ6"
        assert cmd["exchange"] == "COMEX"
        assert isinstance(cmd["option_contracts"], list)
        assert all(c.startswith("OG") for c in cmd["option_contracts"])
        # The weekly product allow-list rides along for the bridge's narrow
        # per-product searches.
        assert isinstance(cmd["option_products"], list)
        assert "OG1" in cmd["option_products"]
        assert "G1R" in cmd["option_products"]
        # Filter fields let the bridge prune the merged chain before it
        # serialises the reply (the full chain exceeds NATS's 1MiB default).
        assert cmd["spot"] == 2650.0
        assert cmd["strike_band_dollars"] == feed._config.strike_band_dollars
        assert cmd["max_days_to_expiry"] == feed._config.max_days_to_expiry
        assert cmd["weekly_max_days_to_expiry"] == feed._config.weekly_max_days_to_expiry
        assert "expiration_dates" not in cmd
        assert "symbols" not in cmd
        # Discovered expiry seeded the per-root map (12:30 CT wall time).
        assert feed._expiry_by_root["OGQ6"] == expiry_datetime_utc(date(2026, 7, 28))

    @pytest.mark.asyncio
    async def test_subscribe_options_underlying_command_shape(self):
        """_do_subscribe_chain emits subscribe_options_underlying per root with expiration_date."""
        # Use a relative expiration within the DTE cap so the discovery filter
        # always keeps the instrument, regardless of the wall-clock date.
        exp_date = datetime.now(timezone.utc).date() + timedelta(days=54)
        exp = exp_date.strftime("%Y%m%d")
        # The underlying is computed from the expiry (D-A1.1) and this expiry
        # is relative to today, so no literal contract can be named here.
        fake = self._FakeNats(expiration=exp)
        feed = self._make_feed(fake)

        await feed._do_subscribe_chain("GC", spot=2650.0)

        sub_cmds = [
            p for s, p in fake.published if p.get("action") == "subscribe_options_underlying"
        ]
        assert len(sub_cmds) == 1
        cmd = sub_cmds[0]
        assert cmd["underlying"][:2] == "GC" and cmd["underlying"][2] in "GJMQVZ", (
            f"published underlying {cmd['underlying']!r} names a month COMEX "
            f"lists no gold future for, for an option expiring {exp}"
        )
        assert cmd["exchange"] == "COMEX"
        assert cmd["expiration_date"] == exp
        # No legacy per-symbol subscribe_options command is sent.
        assert not [p for s, p in fake.published if p.get("action") == "subscribe_options"]
        # Both BBO and trade subjects are subscribed with the sanitized token.
        assert "rithmic.options.bbo.OGQ6_C2650.COMEX" in fake.subscribed
        assert "rithmic.options.trade.OGQ6_C2650.COMEX" in fake.subscribed
        # Raw (spaced) symbol stays the subscribed-symbols key.
        assert "OGQ6 C2650" in feed._subscribed_symbols

    @pytest.mark.asyncio
    async def test_subscribe_underlying_never_names_an_unlisted_contract(self):
        """The published underlying is always a month COMEX lists a GC for.

        Asserted on the wire rather than on the helper, because this payload
        is what the bridge turns into a template-105 subscription. A relative
        expiry keeps the discovery filter's DTE cap satisfied whatever the
        wall-clock date, so the assertion is on the month LETTER rather than
        on a literal contract that would rot (D-A1.2).
        """
        exp = (datetime.now(timezone.utc).date() + timedelta(days=54)).strftime("%Y%m%d")
        fake = self._FakeNats(expiration=exp, symbol="OGU6 C2650")
        feed = self._make_feed(fake)

        await feed._do_subscribe_chain("GC", spot=2650.0)

        sub_cmds = [
            p for s, p in fake.published if p.get("action") == "subscribe_options_underlying"
        ]
        assert len(sub_cmds) == 1
        underlying = sub_cmds[0]["underlying"]
        assert underlying[2] in "GJMQVZ", (
            f"published underlying {underlying!r} names a month COMEX lists no "
            f"gold future for; the bridge answers a template-105 subscription "
            f"on an unlisted contract with no trades and no open interest"
        )

    @pytest.mark.asyncio
    async def test_status_degrades_when_a_requested_root_returned_nothing(self):
        """A chain missing a root the bridge was asked for reports degraded.

        Measured 2026-09-18 on the live GC feed: one requested root timed out
        inside the bridge, discovery answered with the others, and every check
        in the status ladder still passed because quotes for the roots that DID
        come back kept arriving. The hole is invisible by construction, since
        the missing symbols are absent rather than wrong (D-A1.4).
        """
        exp = (datetime.now(timezone.utc).date() + timedelta(days=54)).strftime("%Y%m%d")
        fake = self._FakeNats(expiration=exp, symbol="OGQ6 C2650")
        feed = self._make_feed(fake)
        feed._subscribe_requested_underlying = "GC"
        feed._candidate_option_contracts = lambda: ["OGQ6", "OGV6"]

        await feed._do_subscribe_chain("GC", spot=2650.0)
        feed._quotes["OGQ6 C2650"] = MagicMock()
        feed._awaiting_first_quote = False

        ok, reason = feed.current_options_status()
        assert ok is False, (
            f"status reported healthy with reason={reason!r} while discovery "
            f"returned no OGV6 listing at all"
        )
        assert "OGV6" in reason, (
            f"degraded reason {reason!r} does not name the missing root, so the "
            f"monitoring line cannot say which part of the chain is dark"
        )

    @pytest.mark.asyncio
    async def test_trade_only_tap_never_reports_missing_roots(self, caplog):
        """A UOA tap is exempt: its payload never carries a monthly root.

        Measured 2026-09-18 on the persisted ES and NQ chains: every requested
        monthly root is absent from both, 0 of 2,160 and 0 of 826 instruments,
        so an unscoped check reports both products degraded on every discovery
        cycle forever. The tap has no chain-completeness contract because
        nothing consumes its snapshots (D-A1.10, D236).
        """
        import logging

        from booksmart.options.feeds.nats_options_feed import NatsOptionsFeed

        exp = (datetime.now(timezone.utc).date() + timedelta(days=54)).strftime("%Y%m%d")
        fake = self._FakeNats(expiration=exp, symbol="OGQ6 C2650")
        feed = NatsOptionsFeed(shared_nats_client=fake, trade_only=True)
        feed._connected = True
        feed._subscribe_requested_underlying = "GC"
        feed._candidate_option_contracts = lambda: ["OGQ6", "OGV6"]

        with caplog.at_level(logging.WARNING, logger="booksmart.options.feeds.nats_options_feed"):
            await feed._do_subscribe_chain("GC", spot=2650.0)
        feed._quotes["OGQ6 C2650"] = MagicMock()
        feed._awaiting_first_quote = False

        ok, reason = feed.current_options_status()
        assert ok is True, (
            f"trade-only tap reported degraded with reason={reason!r}; the ES "
            f"and NQ taps never receive a monthly-rooted instrument, so this "
            f"fires on every discovery cycle and reports nothing"
        )
        warned = [r.getMessage() for r in caplog.records if "returned no listings" in r.getMessage()]
        assert warned == [], (
            f"trade-only tap logged {warned!r}; a tap has no chain-completeness "
            f"contract, so it must not warn about a root it never receives"
        )

    @pytest.mark.asyncio
    async def test_disconnect_sends_unsubscribe_options_underlying(self):
        """disconnect emits unsubscribe_options_underlying per active root."""
        fake = self._FakeNats()
        feed = self._make_feed(fake)
        feed._subscribed_symbols = {"OGQ6 C2650", "OGQ6 P2600"}
        feed._expiry_by_root["OGQ6"] = datetime(2026, 7, 28, tzinfo=timezone.utc)

        await feed.disconnect()

        unsub = [
            p for s, p in fake.published if p.get("action") == "unsubscribe_options_underlying"
        ]
        assert len(unsub) == 1
        # Monthly root OGQ6 unsubscribes under its settlement contract GCQ6
        # (date-independent slice), matching the original subscribe key.
        assert unsub[0]["underlying"] == "GCQ6"
        assert unsub[0]["expiration_date"] == "20260728"
        assert not [p for s, p in fake.published if p.get("action") == "unsubscribe_options"]

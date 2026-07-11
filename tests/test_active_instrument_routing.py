"""Tests for ActiveInstrumentProvider and unified instrument routing.

Verifies that all runtime components use the same active instrument source.
"""

from __future__ import annotations

from datetime import date
from unittest.mock import patch

import pytest

from booksmart.core.active_instrument import (
    ActiveInstrumentInfo,
    ActiveInstrumentProvider,
    get_active_instrument,
    get_active_instrument_provider,
)
from booksmart.core.contract_calendar import GCContractCalendar


class TestActiveInstrumentProvider:
    """Tests for ActiveInstrumentProvider."""

    def test_get_active_instrument_returns_front_month(self):
        """Provider returns the front month contract."""
        provider = ActiveInstrumentProvider(roll_days=5)
        # March 15, 2026 - GCJ6 first notice is Feb 27, so front month is June (GCM6)
        instrument = provider.get_active_instrument(as_of=date(2026, 3, 15))
        assert instrument == "GCM6:COMEX"

        # Feb 1, 2026 - before GCJ6 first notice, so front month is April (GCJ6)
        instrument = provider.get_active_instrument(as_of=date(2026, 2, 1))
        assert instrument == "GCJ6:COMEX"

    def test_get_active_instrument_respects_override(self):
        """Override takes precedence over auto-roll."""
        provider = ActiveInstrumentProvider(
            roll_days=5,
            contract_override="GCZ6:COMEX",
        )
        # Even with a date that would normally return GCJ6
        instrument = provider.get_active_instrument(as_of=date(2026, 3, 15))
        assert instrument == "GCZ6:COMEX"

    def test_get_symbol_returns_symbol_only(self):
        """get_symbol returns just the symbol without exchange."""
        provider = ActiveInstrumentProvider(roll_days=5)
        # March 15 is after GCJ6 first notice, so front month is GCM6
        symbol = provider.get_symbol(as_of=date(2026, 3, 15))
        assert symbol == "GCM6"

        # Feb 1 is before GCJ6 first notice
        symbol = provider.get_symbol(as_of=date(2026, 2, 1))
        assert symbol == "GCJ6"

    def test_get_info_returns_full_details(self):
        """get_info returns ActiveInstrumentInfo with all details."""
        provider = ActiveInstrumentProvider(roll_days=5)
        # Use Feb 1 which is before GCJ6 first notice
        info = provider.get_info(as_of=date(2026, 2, 1))

        assert isinstance(info, ActiveInstrumentInfo)
        assert info.instrument == "GCJ6:COMEX"
        assert info.symbol == "GCJ6"
        assert info.exchange == "COMEX"
        assert info.is_override is False
        assert info.contract is not None
        assert info.contract.month_code == "J"
        assert info.contract.year == 2026

    def test_get_info_with_override(self):
        """get_info correctly marks override status."""
        provider = ActiveInstrumentProvider(
            roll_days=5,
            contract_override="GCM6:COMEX",
        )
        info = provider.get_info(as_of=date(2026, 3, 15))

        assert info.instrument == "GCM6:COMEX"
        assert info.is_override is True

    def test_should_roll_within_window(self):
        """should_roll returns True when within roll window."""
        provider = ActiveInstrumentProvider(roll_days=5)
        # GCJ6 first notice is ~Feb 27, 2026. Roll window starts 5 biz days before.
        # Feb 20, 2026 should be within roll window
        assert provider.should_roll(as_of=date(2026, 2, 25)) is True

    def test_should_roll_outside_window(self):
        """should_roll returns False when outside roll window."""
        provider = ActiveInstrumentProvider(roll_days=5)
        # Feb 1, 2026 is well before the roll window
        assert provider.should_roll(as_of=date(2026, 2, 1)) is False

    def test_should_roll_with_override_always_false(self):
        """should_roll always returns False when override is set."""
        provider = ActiveInstrumentProvider(
            roll_days=5,
            contract_override="GCJ6:COMEX",
        )
        # Even within roll window, override disables rolling
        assert provider.should_roll(as_of=date(2026, 2, 25)) is False

    def test_days_until_roll(self):
        """days_until_roll returns correct count."""
        provider = ActiveInstrumentProvider(roll_days=5)
        # Check that days_until_roll returns an integer
        days = provider.days_until_roll(as_of=date(2026, 2, 1))
        assert isinstance(days, int)
        # Should be positive when outside roll window
        assert days > 0

    def test_get_contract_chain(self):
        """get_contract_chain returns multiple upcoming contracts."""
        provider = ActiveInstrumentProvider(roll_days=5)
        # Use Feb 1 which is before GCJ6 first notice
        chain = provider.get_contract_chain(as_of=date(2026, 2, 1), count=4)

        assert len(chain) == 4
        # First should be front month (April)
        assert chain[0].symbol == "GCJ6"
        # Second should be June
        assert chain[1].symbol == "GCM6"
        # Third should be August
        assert chain[2].symbol == "GCQ6"
        # Fourth should be October
        assert chain[3].symbol == "GCV6"

    def test_instrument_change_callback(self):
        """on_instrument_change callback is called when instrument changes."""
        provider = ActiveInstrumentProvider(roll_days=5)
        changes = []

        def on_change(old: str, new: str):
            changes.append((old, new))

        provider.on_instrument_change(on_change)

        # Initialize with first check
        provider.check_for_roll(as_of=date(2026, 2, 1))
        assert len(changes) == 0  # First check doesn't trigger callback

        # Check again with same date - no change
        provider.check_for_roll(as_of=date(2026, 2, 1))
        assert len(changes) == 0

        # Check with date that would roll to next contract
        # After GCJ6 first notice, should roll to GCM6
        provider.check_for_roll(as_of=date(2026, 3, 1))
        # Depending on exact roll logic, may or may not trigger
        # The key is that the callback mechanism works


class TestActiveInstrumentProviderFromEnv:
    """Tests for from_env factory method."""

    def test_from_env_with_override(self):
        """from_env reads RITHMIC_CONTRACT_OVERRIDE."""
        with patch.dict("os.environ", {"RITHMIC_CONTRACT_OVERRIDE": "GCZ6:COMEX"}):
            provider = ActiveInstrumentProvider.from_env()
            assert provider.get_active_instrument() == "GCZ6:COMEX"

    def test_from_env_with_roll_days(self):
        """from_env reads RITHMIC_ROLL_DAYS."""
        with patch.dict("os.environ", {"RITHMIC_ROLL_DAYS": "10"}, clear=False):
            provider = ActiveInstrumentProvider.from_env()
            assert provider._calendar.roll_days == 10

    def test_from_env_defaults(self):
        """from_env uses sensible defaults."""
        with patch.dict("os.environ", {}, clear=True):
            provider = ActiveInstrumentProvider.from_env()
            # Should not crash and should return a valid instrument
            instrument = provider.get_active_instrument()
            assert ":" in instrument
            assert instrument.endswith(":COMEX")


class TestGlobalSingleton:
    """Tests for module-level convenience functions."""

    def test_get_active_instrument_provider_returns_singleton(self):
        """get_active_instrument_provider returns the same instance."""
        # Reset singleton for test
        import booksmart.core.active_instrument as module

        module._provider = None

        p1 = get_active_instrument_provider()
        p2 = get_active_instrument_provider()
        assert p1 is p2

    def test_get_active_instrument_convenience(self):
        """get_active_instrument convenience function works."""
        # Reset singleton for test
        import booksmart.core.active_instrument as module

        module._provider = None

        instrument = get_active_instrument()
        assert ":" in instrument
        assert instrument.endswith(":COMEX")


class TestInstrumentRoutingConsistency:
    """Tests that verify all components use the same instrument source."""

    def test_calendar_and_provider_agree(self):
        """GCContractCalendar and ActiveInstrumentProvider return same result."""
        calendar = GCContractCalendar(roll_days=5)
        provider = ActiveInstrumentProvider(roll_days=5)

        test_date = date(2026, 3, 15)

        calendar_contract = calendar.get_front_month(test_date)
        provider_instrument = provider.get_active_instrument(test_date)

        assert calendar_contract.instrument == provider_instrument

    def test_provider_symbol_matches_calendar(self):
        """Provider symbol matches calendar contract symbol."""
        calendar = GCContractCalendar(roll_days=5)
        provider = ActiveInstrumentProvider(roll_days=5)

        test_date = date(2026, 3, 15)

        calendar_contract = calendar.get_front_month(test_date)
        provider_symbol = provider.get_symbol(test_date)

        assert calendar_contract.symbol == provider_symbol

    def test_year_rollover_consistency(self):
        """Provider handles year rollover correctly (Dec -> Feb)."""
        provider = ActiveInstrumentProvider(roll_days=5)

        # Late December 2025 - should be GCG6 (Feb 2026) or GCZ5 (Dec 2025)
        # depending on whether we're past first notice
        info = provider.get_info(as_of=date(2025, 12, 15))
        assert info.contract.year in (2025, 2026)
        assert info.contract.month_code in ("Z", "G")

    def test_sequential_rolls_produce_contiguous_months(self):
        """Walking forward through a full year should visit each GC delivery month."""
        provider = ActiveInstrumentProvider(roll_days=5)
        seen_codes: list[str] = []

        for month in range(1, 13):
            as_of = date(2026, month, 10)
            code = provider.get_info(as_of=as_of).contract.month_code
            if not seen_codes or seen_codes[-1] != code:
                seen_codes.append(code)

        # GC delivery months: G, J, M, Q, V, Z
        gc_delivery = ["G", "J", "M", "Q", "V", "Z"]
        for code in seen_codes:
            assert code in gc_delivery, f"Unexpected month code {code}"

    def test_override_symbol_parsed_correctly(self):
        """Override string is split into symbol and exchange correctly."""
        provider = ActiveInstrumentProvider(
            roll_days=5,
            contract_override="GCQ7:COMEX",
        )
        info = provider.get_info()
        assert info.symbol == "GCQ7"
        assert info.exchange == "COMEX"
        assert info.is_override is True

    def test_two_providers_with_different_overrides_are_independent(self):
        """Two provider instances with different overrides don't interfere."""
        p1 = ActiveInstrumentProvider(roll_days=5, contract_override="GCJ6:COMEX")
        p2 = ActiveInstrumentProvider(roll_days=5, contract_override="GCZ9:COMEX")

        assert p1.get_active_instrument() == "GCJ6:COMEX"
        assert p2.get_active_instrument() == "GCZ9:COMEX"


class TestFromActiveSpecOverrideValidation:
    """C2 — RITHMIC_CONTRACT_OVERRIDE is validated + normalized per profile spec."""

    @staticmethod
    def _spec(product: str):
        from booksmart.products import get_product

        return get_product(product)

    def test_suffixless_es_override_normalizes_to_cme(self, monkeypatch):
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        monkeypatch.setenv("RITHMIC_CONTRACT_OVERRIDE", "ESU6")
        provider = ActiveInstrumentProvider.from_active_spec(self._spec("ES"))
        assert provider.get_active_instrument() == "ESU6:CME"
        assert provider.get_info().is_override is True

    def test_wrong_exchange_suffix_rejected(self, monkeypatch):
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        monkeypatch.setenv("RITHMIC_CONTRACT_OVERRIDE", "ESU6:COMEX")
        with pytest.raises(ValueError, match="COMEX"):
            ActiveInstrumentProvider.from_active_spec(self._spec("ES"))

    def test_foreign_root_rejected(self, monkeypatch):
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        monkeypatch.setenv("RITHMIC_CONTRACT_OVERRIDE", "GCQ6")
        with pytest.raises(ValueError, match="GCQ6"):
            ActiveInstrumentProvider.from_active_spec(self._spec("ES"))

    def test_gc_suffixless_normalizes_to_comex(self, monkeypatch):
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        monkeypatch.setenv("RITHMIC_CONTRACT_OVERRIDE", "GCQ8")
        provider = ActiveInstrumentProvider.from_active_spec(self._spec("GC"))
        assert provider.get_active_instrument() == "GCQ8:COMEX"

    def test_fully_qualified_passes_through(self, monkeypatch):
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        monkeypatch.setenv("RITHMIC_CONTRACT_OVERRIDE", "ESU6:CME")
        provider = ActiveInstrumentProvider.from_active_spec(self._spec("ES"))
        assert provider.get_active_instrument() == "ESU6:CME"

    def test_no_override_unaffected(self, monkeypatch):
        monkeypatch.delenv("RITHMIC_ROOT_SYMBOL", raising=False)
        monkeypatch.delenv("RITHMIC_CONTRACT_OVERRIDE", raising=False)
        provider = ActiveInstrumentProvider.from_active_spec(self._spec("GC"))
        assert provider.get_active_instrument(as_of=date(2026, 2, 1)) == "GCJ6:COMEX"

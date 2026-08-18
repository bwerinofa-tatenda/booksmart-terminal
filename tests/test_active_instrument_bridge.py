"""Tests for ActiveInstrumentProvider bridge-driven resolution.

Covers the new 5-tier priority added in Phase 3:
    1. RITHMIC_CONTRACT_OVERRIDE
    2. Cached push from NatsFeed
    3. On-demand async pull (resolve_active_instrument_async only)
    4. NATS_INSTRUMENTS / RITHMIC_INSTRUMENTS env fallback
    5. GCContractCalendar local computation

Also covers:
    - on_instrument_change wiring (push → listener fire)
    - Initial seed does NOT fire change listeners
    - Override suppresses push propagation
    - Decade-decode bug fix (_decode_decade)
"""

from __future__ import annotations

import asyncio
from datetime import date
from typing import Awaitable, Callable

from booksmart.core.active_instrument import (
    ActiveInstrumentProvider,
    _decode_decade,
    _parse_env_instrument,
)

# ── Fake NatsFeed ──────────────────────────────────────────────────────────────


class FakeFeed:
    """Minimal stand-in for NatsFeed exposing only the surface
    ActiveInstrumentProvider depends on."""

    def __init__(self):
        self._cache: dict[str, str] = {}
        self._listeners: list[Callable[..., Awaitable[None] | None]] = []
        # Configurable response for query_front_month
        self.next_query_result: str | Exception | None = None
        self.queries: list[tuple[str, str, float]] = []

    def on_front_month_change(self, listener) -> None:
        self._listeners.append(listener)

    def get_cached_front_month(self, symbol: str, exchange: str) -> str | None:
        return self._cache.get(f"{symbol}:{exchange}")

    async def query_front_month(
        self, symbol: str, exchange: str, timeout: float = 10.0
    ) -> str:
        self.queries.append((symbol, exchange, timeout))
        result = self.next_query_result
        if isinstance(result, Exception):
            raise result
        if result is None:
            raise RuntimeError("FakeFeed.next_query_result not configured")
        return result

    # Test helper: simulate a push from the bridge
    async def simulate_push(
        self, symbol: str, exchange: str, old: str | None, new: str
    ) -> None:
        self._cache[f"{symbol}:{exchange}"] = new
        for listener in self._listeners:
            result = listener(symbol, exchange, old, new)
            if asyncio.iscoroutine(result):
                await result


# ── _decode_decade ─────────────────────────────────────────────────────────────


class TestDecodeDecade:
    def test_current_year_digit_picks_current_decade(self):
        assert _decode_decade(2026, 6) == 2026
        assert _decode_decade(2026, 7) == 2027
        assert _decode_decade(2026, 5) == 2025

    def test_year_rollover_late_in_decade_picks_next(self):
        # December 2029 looking at "GCH0" (March 2030) → 2030 not 2020
        assert _decode_decade(2029, 0) == 2030
        assert _decode_decade(2029, 1) == 2031

    def test_year_rollover_early_in_decade_picks_previous(self):
        # January 2030 looking at "GCZ9" (December 2029) → 2029 not 2039
        assert _decode_decade(2030, 9) == 2029

    def test_midpoint_uses_current_decade(self):
        # Year-digit equally distant from candidate decades — stays in current
        assert _decode_decade(2025, 0) == 2020  # 2020 vs 2030, closer to 2025

    def test_decade_boundary_consistent(self):
        # Ensure no off-by-one at the edges
        assert _decode_decade(2020, 0) == 2020
        assert _decode_decade(2020, 9) == 2019  # 2019 vs 2029, 2019 wins


# ── _parse_env_instrument ──────────────────────────────────────────────────────


class TestParseEnvInstrument:
    def test_extracts_matching_root(self):
        assert _parse_env_instrument("GCM6:COMEX", "GC") == "GCM6:COMEX"

    def test_extracts_from_multi_value_csv(self):
        assert _parse_env_instrument(
            "ESM6:CME,GCM6:COMEX,NQM6:CME", "GC"
        ) == "GCM6:COMEX"

    def test_strips_whitespace(self):
        assert _parse_env_instrument("  GCM6:COMEX  ,  ESM6:CME  ", "GC") == "GCM6:COMEX"

    def test_returns_none_when_no_match(self):
        assert _parse_env_instrument("ESM6:CME", "GC") is None

    def test_returns_none_for_malformed_entries(self):
        assert _parse_env_instrument("GCM6,no_colon", "GC") is None

    def test_first_match_wins(self):
        assert _parse_env_instrument("GCM6:COMEX,GCQ6:COMEX", "GC") == "GCM6:COMEX"


# ── Tier resolution (sync path) ────────────────────────────────────────────────


def test_tier1_override_beats_everything():
    feed = FakeFeed()
    feed._cache["GC:COMEX"] = "GCQ6"
    provider = ActiveInstrumentProvider(contract_override="GCV6:COMEX")
    provider.set_feed(feed)

    assert provider.get_active_instrument() == "GCV6:COMEX"


def test_tier2_bridge_push_used_when_no_override():
    feed = FakeFeed()
    feed._cache["GC:COMEX"] = "GCM6"
    provider = ActiveInstrumentProvider()
    provider.set_feed(feed)

    assert provider.get_active_instrument() == "GCM6:COMEX"


def test_tier4_env_used_when_no_feed_or_cache(monkeypatch):
    monkeypatch.setenv("NATS_INSTRUMENTS", "GCQ6:COMEX")
    monkeypatch.delenv("RITHMIC_CONTRACT_OVERRIDE", raising=False)
    provider = ActiveInstrumentProvider()

    assert provider.get_active_instrument() == "GCQ6:COMEX"


def test_tier4_rithmic_instruments_also_consulted(monkeypatch):
    monkeypatch.delenv("NATS_INSTRUMENTS", raising=False)
    monkeypatch.setenv("RITHMIC_INSTRUMENTS", "GCV6:COMEX")
    provider = ActiveInstrumentProvider()

    assert provider.get_active_instrument() == "GCV6:COMEX"


def test_nats_instruments_preferred_over_rithmic_instruments(monkeypatch):
    monkeypatch.setenv("NATS_INSTRUMENTS", "GCM6:COMEX")
    monkeypatch.setenv("RITHMIC_INSTRUMENTS", "GCQ6:COMEX")
    provider = ActiveInstrumentProvider()

    assert provider.get_active_instrument() == "GCM6:COMEX"


def test_tier5_calendar_fallback_when_nothing_set(monkeypatch):
    monkeypatch.delenv("NATS_INSTRUMENTS", raising=False)
    monkeypatch.delenv("RITHMIC_INSTRUMENTS", raising=False)
    monkeypatch.delenv("RITHMIC_CONTRACT_OVERRIDE", raising=False)
    provider = ActiveInstrumentProvider()

    # Calendar always has an answer. Just check shape.
    result = provider.get_active_instrument(as_of=date(2026, 3, 15))
    assert result.startswith("GC")
    assert result.endswith(":COMEX")


def test_bridge_push_overrides_env(monkeypatch):
    monkeypatch.setenv("NATS_INSTRUMENTS", "GCM6:COMEX")
    feed = FakeFeed()
    feed._cache["GC:COMEX"] = "GCQ6"  # newer answer from bridge

    provider = ActiveInstrumentProvider()
    provider.set_feed(feed)

    assert provider.get_active_instrument() == "GCQ6:COMEX"


def test_source_field_in_info():
    feed = FakeFeed()
    feed._cache["GC:COMEX"] = "GCM6"

    provider = ActiveInstrumentProvider()
    provider.set_feed(feed)
    info = provider.get_info()

    assert info.source == "bridge_push"
    assert info.instrument == "GCM6:COMEX"


def test_source_override():
    provider = ActiveInstrumentProvider(contract_override="GCV6:COMEX")
    info = provider.get_info()
    assert info.source == "override"
    assert info.is_override is True


# ── Async resolution + bridge pull (Tier 3) ────────────────────────────────────


async def test_async_resolution_uses_cached_push_first():
    feed = FakeFeed()
    feed._cache["GC:COMEX"] = "GCM6"
    feed.next_query_result = RuntimeError("should not be called")

    provider = ActiveInstrumentProvider()
    provider.set_feed(feed)

    result = await provider.resolve_active_instrument_async()
    assert result == "GCM6:COMEX"
    assert feed.queries == []  # cache hit, no pull


async def test_async_resolution_falls_back_to_pull_when_cache_empty():
    feed = FakeFeed()
    feed.next_query_result = "GCQ6"

    provider = ActiveInstrumentProvider()
    provider.set_feed(feed)

    result = await provider.resolve_active_instrument_async(pull_timeout=1.0)
    assert result == "GCQ6:COMEX"
    assert feed.queries == [("GC", "COMEX", 1.0)]


async def test_async_resolution_falls_back_to_env_on_pull_failure(monkeypatch):
    monkeypatch.setenv("NATS_INSTRUMENTS", "GCV6:COMEX")
    feed = FakeFeed()
    feed.next_query_result = RuntimeError("bridge unavailable")

    provider = ActiveInstrumentProvider()
    provider.set_feed(feed)

    result = await provider.resolve_active_instrument_async()
    assert result == "GCV6:COMEX"


async def test_async_resolution_falls_back_to_calendar_when_pull_fails_and_no_env(monkeypatch):
    monkeypatch.delenv("NATS_INSTRUMENTS", raising=False)
    monkeypatch.delenv("RITHMIC_INSTRUMENTS", raising=False)

    feed = FakeFeed()
    feed.next_query_result = RuntimeError("bridge unavailable")

    provider = ActiveInstrumentProvider()
    provider.set_feed(feed)

    result = await provider.resolve_active_instrument_async(as_of=date(2026, 3, 15))
    # Calendar fallback — shape check only.
    assert result.startswith("GC") and result.endswith(":COMEX")


async def test_async_resolution_with_override_skips_bridge_entirely():
    feed = FakeFeed()
    feed.next_query_result = RuntimeError("should not be called")

    provider = ActiveInstrumentProvider(contract_override="GCJ6:COMEX")
    provider.set_feed(feed)

    result = await provider.resolve_active_instrument_async()
    assert result == "GCJ6:COMEX"
    assert feed.queries == []


# ── Push → change listener wiring ──────────────────────────────────────────────


async def test_initial_seed_does_not_fire_change_listeners():
    feed = FakeFeed()
    provider = ActiveInstrumentProvider()
    provider.set_feed(feed)

    fired: list[tuple] = []
    provider.on_instrument_change(lambda old, new: fired.append((old, new)))

    await feed.simulate_push("GC", "COMEX", old=None, new="GCM6")
    assert fired == []


async def test_seed_mismatch_no_longer_triggers_a_roll():
    """INVERTED by D9, deliberately, and this is the assertion the roll gate
    exists to change.

    It used to read: a bridge seed naming a different front month must fire a
    roll, "otherwise the app stays stuck on the expired contract". That is
    exactly the behaviour that pointed GC at a contract nobody was trading,
    because the Rithmic front-month flag carries no liquidity gate at all. The
    push is now observability: it logs, and only `commit_roll` moves anything.

    The mismatch is still reported. What it no longer does is act.
    """
    feed = FakeFeed()
    provider = ActiveInstrumentProvider()
    provider.set_feed(feed)

    provider.prime_initial_instrument("GCM6:COMEX")

    fired: list[tuple] = []
    provider.on_instrument_change(lambda old, new: fired.append((old, new)))

    await feed.simulate_push("GC", "COMEX", old=None, new="GCQ6")
    assert fired == []
    assert provider.get_active_instrument() == "GCM6:COMEX"


async def test_seed_matching_primed_does_not_fire():
    """When seed matches what startup resolved, no roll should fire."""
    feed = FakeFeed()
    provider = ActiveInstrumentProvider()
    provider.set_feed(feed)

    provider.prime_initial_instrument("GCM6:COMEX")

    fired: list[tuple] = []
    provider.on_instrument_change(lambda old, new: fired.append((old, new)))

    await feed.simulate_push("GC", "COMEX", old=None, new="GCM6")
    assert fired == []


async def test_an_actual_bridge_change_fires_nothing():
    """INVERTED by D9. A genuine old-to-new push is the strongest case the old
    behaviour had, and it is still not evidence of volume, so it still does not
    roll. The bridge cache is left below the confirmed contract for the boot
    path that has nothing confirmed yet."""
    feed = FakeFeed()
    provider = ActiveInstrumentProvider()
    provider.set_feed(feed)
    provider.prime_initial_instrument("GCM6:COMEX")

    fired: list[tuple] = []
    provider.on_instrument_change(lambda old, new: fired.append((old, new)))

    await feed.simulate_push("GC", "COMEX", old=None, new="GCM6")  # seed
    await feed.simulate_push("GC", "COMEX", old="GCM6", new="GCQ6")  # actual

    assert fired == []
    assert provider.get_active_instrument() == "GCM6:COMEX"


async def test_override_suppresses_push_propagation():
    feed = FakeFeed()
    provider = ActiveInstrumentProvider(contract_override="GCV6:COMEX")
    provider.set_feed(feed)

    fired: list[tuple] = []
    provider.on_instrument_change(lambda old, new: fired.append((old, new)))

    await feed.simulate_push("GC", "COMEX", old="GCM6", new="GCQ6")
    assert fired == []
    # And the override answer stays consistent.
    assert provider.get_active_instrument() == "GCV6:COMEX"


async def test_push_for_other_pair_is_ignored():
    feed = FakeFeed()
    provider = ActiveInstrumentProvider(root_symbol="GC", exchange="COMEX")
    provider.set_feed(feed)

    fired: list[tuple] = []
    provider.on_instrument_change(lambda old, new: fired.append((old, new)))

    # ES on CME — different pair, should be ignored.
    await feed.simulate_push("ES", "CME", old="ESM6", new="ESQ6")
    assert fired == []


async def test_async_listener_is_not_scheduled_by_a_push():
    """INVERTED by D9. The async-scheduling behaviour this used to cover is
    real and still needs a guard, so it moved to
    `test_confirmed_contract.py::test_commit_roll_schedules_an_async_listener`
    where the call site now is. What is asserted here is the other half: the
    push reaches no listener at all, sync or async."""
    feed = FakeFeed()
    provider = ActiveInstrumentProvider()
    provider.set_feed(feed)
    # Primed on purpose. Without it the pushes below never reach the branch
    # that used to roll, because that branch needs a confirmed contract to
    # disagree with, and the test would pass against a provider that still
    # rolls on every push.
    provider.prime_initial_instrument("GCM6:COMEX")

    fired_event = asyncio.Event()

    async def async_listener(old, new):
        fired_event.set()

    provider.on_instrument_change(async_listener)
    await feed.simulate_push("GC", "COMEX", old=None, new="GCQ6")
    await feed.simulate_push("GC", "COMEX", old="GCQ6", new="GCV6")

    # One loop turn is more than the scheduler needs; nothing should appear.
    await asyncio.sleep(0)
    assert not fired_event.is_set()


# ── check_for_roll (legacy polling path) ───────────────────────────────────────


def test_check_for_roll_does_not_fire_on_first_call(monkeypatch):
    monkeypatch.delenv("NATS_INSTRUMENTS", raising=False)
    monkeypatch.delenv("RITHMIC_INSTRUMENTS", raising=False)

    provider = ActiveInstrumentProvider()
    fired: list[tuple] = []
    provider.on_instrument_change(lambda old, new: fired.append((old, new)))

    result = provider.check_for_roll(as_of=date(2026, 3, 1))
    assert result is None
    assert fired == []


def test_check_for_roll_fires_when_calendar_says_so(monkeypatch):
    monkeypatch.delenv("NATS_INSTRUMENTS", raising=False)
    monkeypatch.delenv("RITHMIC_INSTRUMENTS", raising=False)

    provider = ActiveInstrumentProvider()
    fired: list[tuple] = []
    provider.on_instrument_change(lambda old, new: fired.append((old, new)))

    provider.check_for_roll(as_of=date(2026, 3, 1))  # seeds
    result = provider.check_for_roll(as_of=date(2026, 5, 1))  # roll happened
    assert result is not None
    assert len(fired) == 1


# ── Decade fix in get_info() ───────────────────────────────────────────────────


def test_get_info_decade_decoded_correctly_for_override():
    # Asking about GCM6 in 2026 → year 2026.
    provider = ActiveInstrumentProvider(contract_override="GCM6:COMEX")
    info = provider.get_info(as_of=date(2026, 1, 15))
    assert info.contract.year == 2026


def test_get_info_decade_decoded_correctly_late_in_decade():
    # Asking about GCH0 in late 2029 — must pick 2030, not 2020 (the legacy
    # bug).
    provider = ActiveInstrumentProvider(contract_override="GCH0:COMEX")
    info = provider.get_info(as_of=date(2029, 12, 20))
    assert info.contract.year == 2030

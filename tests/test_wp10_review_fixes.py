"""WP10 council-review fix proofs — the ES/NQ-correctness gates the earlier
per-fix proofs lacked (they asserted the in-memory attribute, never the path).

Covers the operator-approved review fixes:

* A1 — the OptionsEngine PERSIST path forwards the active spec contract
  multiplier to ``insert_snapshot_with_strikes`` (was omitted → repository
  defaulted 100, overstating ES 2× / NQ 5×). Drives BOTH persist call sites
  (``run`` and ``run_stream``) and asserts the kwarg the repository receives.
* A2 — a BLANK ``OPTIONS_SYMBOL`` (shipped in ``.env.example``, read as "" by
  pydantic) still relabels ES/NQ options analytics to the CBOE underlying rather
  than persisting an empty symbol; GC's default-"GLD" resolution is unchanged.

Pattern mirrors ``tests/test_wp10_fix_a_esnq.py``: prove the consumer resolves
the ES/NQ value on the real path, with GC byte-identical.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import AsyncIterator

import pytest

from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.feeds.base import BaseOptionsFeed
from booksmart.options.types import (
    FeedStatus,
    OptionsChainSnapshot,
    OptionQuote,
    OptionType,
)
from booksmart.products import get_product

_SPOT = 3300.0


# ── A1: PERSIST path forwards the active contract multiplier ──────────────────
class _RecordingRepo:
    """Repository stub that records the ``insert_snapshot_with_strikes`` kwargs.

    Mirrors the real OptionsRepository default (``multiplier: int = 100``) so an
    omitted kwarg is observably 100 — exactly the bug A1 fixes.
    """

    def __init__(self) -> None:
        self.calls: list[dict] = []

    async def get_oi_shift_inputs(self, spot: float):  # fail-open, like real repo
        return None

    async def insert_snapshot_with_strikes(
        self, snapshot_data, quotes, spot_price, multiplier: int = 100
    ) -> int:
        self.calls.append({"multiplier": multiplier, "spot_price": spot_price})
        return 1


def _quote(strike: float, option_type: OptionType) -> OptionQuote:
    now = datetime.now(timezone.utc)
    return OptionQuote(
        symbol=f"OGQ6 {'C' if option_type == OptionType.CALL else 'P'}{int(strike)}",
        underlying="GCQ6",
        strike=strike,
        expiration=now + timedelta(days=30),
        option_type=option_type,
        bid=10.0,
        ask=11.0,
        volume=100,
        open_interest=200,
        timestamp=now,
        delta=None,
        gamma=None,
        iv=None,
    )


def _chain() -> OptionsChainSnapshot:
    quotes = [
        _quote(3300.0, OptionType.CALL),
        _quote(3300.0, OptionType.PUT),
        _quote(3250.0, OptionType.PUT),
        _quote(3350.0, OptionType.CALL),
    ]
    return OptionsChainSnapshot(
        underlying="GCQ6",
        spot_price=_SPOT,
        quotes=quotes,
        timestamp=datetime.now(timezone.utc),
        provider="rithmic",
    )


class _StubFeed(BaseOptionsFeed):
    """Minimal feed (no greeks → engine computes them) usable for run + run_stream."""

    def __init__(self, chain: OptionsChainSnapshot, *, streaming: bool) -> None:
        self._chain = chain
        self._streaming = streaming

    async def connect(self) -> None:  # pragma: no cover
        ...

    async def disconnect(self) -> None:  # pragma: no cover
        ...

    async def fetch_chain(self, underlying: str) -> OptionsChainSnapshot | None:
        return self._chain

    async def subscribe_chain(self, underlying: str) -> None:  # pragma: no cover
        ...

    async def stream(self) -> AsyncIterator[OptionsChainSnapshot]:
        yield self._chain

    def provides_greeks(self) -> bool:
        return False

    def is_streaming(self) -> bool:
        return self._streaming

    def is_market_open(self) -> bool:  # pragma: no cover
        return True

    def get_status(self) -> FeedStatus:  # pragma: no cover
        return FeedStatus(
            connected=True,
            streaming=self._streaming,
            market_open=True,
            last_update=datetime.now(timezone.utc),
            provider="rithmic",
        )


@pytest.mark.asyncio
@pytest.mark.parametrize("root,mult", [("ES", 50), ("NQ", 20), ("GC", 100)])
async def test_run_persist_forwards_active_multiplier(root, mult):
    """``run()`` (first persist call site) forwards spec.contract_multiplier."""
    repo = _RecordingRepo()
    engine = OptionsEngine(
        feed=_StubFeed(_chain(), streaming=False),
        config=OptionsEngineConfig(symbol=root),
        repository=repo,
        contract_multiplier=get_product(root).contract_multiplier,
    )
    await engine.run()
    assert repo.calls, "persist must have been invoked"
    assert repo.calls[-1]["multiplier"] == mult


@pytest.mark.asyncio
@pytest.mark.parametrize("root,mult", [("ES", 50), ("NQ", 20), ("GC", 100)])
async def test_run_stream_persist_forwards_active_multiplier(root, mult):
    """``run_stream()`` (second persist call site) forwards the same multiplier."""
    repo = _RecordingRepo()
    engine = OptionsEngine(
        feed=_StubFeed(_chain(), streaming=True),
        config=OptionsEngineConfig(symbol=root),
        repository=repo,
        contract_multiplier=get_product(root).contract_multiplier,
    )
    await engine.run_stream()
    assert repo.calls, "persist must have been invoked"
    assert repo.calls[-1]["multiplier"] == mult


@pytest.mark.asyncio
async def test_default_engine_persists_gc_multiplier():
    """An engine constructed WITHOUT contract_multiplier persists GC 100 (byte-identical)."""
    repo = _RecordingRepo()
    engine = OptionsEngine(
        feed=_StubFeed(_chain(), streaming=False),
        config=OptionsEngineConfig(symbol="GC"),
        repository=repo,
    )
    await engine.run()
    assert repo.calls[-1]["multiplier"] == 100


# ── A2: blank OPTIONS_SYMBOL still relabels ES/NQ; GC unchanged ───────────────
def test_load_options_config_reads_blank_symbol_as_empty(monkeypatch):
    """Precondition for A2: a blank OPTIONS_SYMBOL env resolves to "" (not GLD)."""
    from booksmart.config import load_options_config

    monkeypatch.setenv("OPTIONS_SYMBOL", "")
    assert load_options_config().symbol == ""


@pytest.mark.parametrize("root", ["ES", "NQ"])
def test_blank_options_symbol_relabels_cboe_underlying(monkeypatch, root):
    """Boot/resolve es-draft & nq-draft with OPTIONS_SYMBOL blank → the resolved
    options label is the CBOE underlying_symbol, never the empty string."""
    from booksmart.config import load_options_config
    from booksmart.main import _resolve_options_analytics_label

    monkeypatch.setenv("OPTIONS_SYMBOL", "")
    opt_settings = load_options_config()
    assert opt_settings.symbol == ""  # the blank-env bug precondition

    arm = get_product(root).options
    assert arm.source == "cboe"
    # effective_options_provider defaults from the arm source when OPTIONS_PROVIDER
    # is unset (main.py resolution) → "cboe" for ES/NQ.
    resolved = _resolve_options_analytics_label(
        opt_settings.symbol, arm.source, opt_settings.rithmic_underlying, arm
    )
    assert resolved == arm.underlying_symbol == root


def test_blank_options_symbol_gc_resolves_product_default(monkeypatch):
    """GC (rithmic arm) with a blank OPTIONS_SYMBOL relabels to the configured
    rithmic underlying (the product default), never persisting ""."""
    from booksmart.config import load_options_config
    from booksmart.main import _resolve_options_analytics_label

    monkeypatch.setenv("OPTIONS_SYMBOL", "")
    monkeypatch.delenv("OPTIONS_RITHMIC_UNDERLYING", raising=False)
    monkeypatch.delenv("RITHMIC_UNDERLYING", raising=False)
    opt_settings = load_options_config()

    resolved = _resolve_options_analytics_label(
        opt_settings.symbol, "rithmic", opt_settings.rithmic_underlying, get_product("GC").options
    )
    assert resolved == opt_settings.rithmic_underlying
    assert resolved != ""


def test_gc_default_gld_label_unchanged():
    """GC byte-identity: the pre-existing default-"GLD" resolution is untouched —
    the guard change only ADDS the blank branch, it does not alter the GLD path."""
    from booksmart.main import _resolve_options_analytics_label

    gc_arm = get_product("GC").options
    # rithmic arm, default proxy "GLD" → configured rithmic underlying (unchanged).
    assert _resolve_options_analytics_label("GLD", "rithmic", "GC", gc_arm) == "GC"
    # an EXPLICIT non-default OPTIONS_SYMBOL is still left untouched.
    assert _resolve_options_analytics_label("SPY", "cboe", "GC", get_product("ES").options) == "SPY"

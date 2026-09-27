"""P/C is absent, not 1.00, when nothing traded on the call side.

A put-only chain today publishes pc_ratio 1.0, which the page renders as a
confident neutral reading of a number that was never measured.
"""

from __future__ import annotations

from datetime import datetime, timezone

from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.options.config import OptionsEngineConfig
from booksmart.options.engine import OptionsEngine
from booksmart.options.types import OptionQuote, OptionsChainSnapshot, OptionType
from booksmart.telegram.formatters import format_hedging_pressure_0dte

NOW = datetime(2026, 6, 4, 12, 0, tzinfo=timezone.utc)
EXP = datetime(2026, 6, 25, 18, 0, tzinfo=timezone.utc)


class _GreeksFeed:
    def provides_greeks(self) -> bool:
        return True


def _put_only_chain() -> OptionsChainSnapshot:
    put = OptionQuote(
        symbol="OGM6 P3200",
        underlying="GC",
        strike=3200.0,
        expiration=EXP,
        option_type=OptionType.PUT,
        bid=10.0,
        ask=11.0,
        volume=400,
        open_interest=900,
        timestamp=NOW,
        gamma=0.01,
        iv=0.20,
    )
    return OptionsChainSnapshot(
        underlying="GC", spot_price=3300.0, quotes=[put], timestamp=NOW, provider="test"
    )


def _snapshot() -> dict:
    engine = OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))
    return engine._calculate_from_chain(_put_only_chain(), now=NOW)


def test_pc_ratio_is_none_when_no_call_traded() -> None:
    snap = _snapshot()
    assert snap["total_call_volume"] == 0
    assert snap["pc_ratio"] is None


def test_pc_trend_component_is_absent_not_zero() -> None:
    engine = OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))
    hedging = engine._compute_hedging_pressure(_snapshot())
    assert hedging["pc_trend_score"] is None
    assert "P/C ratio: unavailable" in hedging["narrative"]


def test_composite_score_is_unchanged_by_the_absent_component() -> None:
    engine = OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))
    snap = _snapshot()
    absent = engine._compute_hedging_pressure(snap)
    neutral = engine._compute_hedging_pressure({**snap, "pc_ratio": 1.0})
    assert absent["score"] == neutral["score"]


def test_prompt_options_block_reads_na_for_absent_pc_ratio() -> None:
    out = PromptBuilder()._format_context_sections({"options": _snapshot()})
    assert "- P/C Ratio: n/a (" in out


def test_prompt_hedging_block_reads_na_for_absent_pc_trend() -> None:
    engine = OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))
    hedging = engine._compute_hedging_pressure(_snapshot())
    out = PromptBuilder()._format_context_sections({"hedging_pressure": hedging})
    assert "pc_trend=n/a" in out


def test_hedging_card_reads_na_for_absent_pc_trend() -> None:
    engine = OptionsEngine(feed=_GreeksFeed(), config=OptionsEngineConfig(symbol="GC"))
    hedging = engine._compute_hedging_pressure(_snapshot())
    card = format_hedging_pressure_0dte({"snapshot": {}, "hedging": hedging}, "GC", NOW)
    assert "| pc n/a" in card.text

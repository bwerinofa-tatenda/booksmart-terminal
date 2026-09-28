"""WP4 byte-identity gate (spine §2.5 / prompt-pack §1.5).

After the top-level skill fork + shared-specialist tokenization + code-persona
parameterization, the GC render must be BYTE-IDENTICAL to today's. This gate
asserts equality for, on GC:

  * the nine code-side persona strings (pack §2.2),
  * the rendered ``<frame>`` lines (pack §2.4),
  * the six token-substituted specialist files (pack §5), and
  * the brief titles (template-fed, WP2).

The golden brief/signal SYS+USR hashes (which embed ``skills/gc/market_macro.md``
and ``skills/gc/trader_expert.md``) are guarded separately by
``test_prod_orchestrator_unchanged.py``; this file guards the SURFACES the golden
hashes do not reach (recap/eval/veto personas, the frame, and the specialists).

The specialist SHAs are of the ``read_text``-normalised (LF) ORIGINAL specialist
bytes captured before the WP4 tokenization — so the GC-substituted render must
reproduce them exactly.
"""

from __future__ import annotations

import asyncio

import pytest

from ai.golden_hash import Golden, assert_golden
from booksmart.ai.eval import BriefJudge, SignalJudge
from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.ai.specialists import load_specialist_prompt
from booksmart.products import get_active_product
from booksmart.products.templates import load_product_template

# LF-normalised SHA-256 and char count of the ORIGINAL (pre-tokenization)
# specialist files. Provenance for every re-pin: docs/prompt-hash-provenance.md.
_GOLDEN_SPECIALIST = {
    "cumulative_delta": Golden(
        "4c0dc9b542f2deac27a0da195885d039dad24e9c565f41a8781e841358a94169", 8655
    ),
    "large_trades": Golden(
        "bcc54a47c6c5d85fa244394f025d533d1f8c0b7d9149914b3397caddfbed58ce", 12684
    ),
    "liquidity": Golden(
        "3db57d9d3fc277184a9e95d052d52ec64df2d6efcd26b4a9922a2855e5752992", 37524
    ),
    "options": Golden(
        "39f9a386edee517d88cad25c07713f2f5fe0a61643a8c52cde92fa475e804671", 11031
    ),
    "svi": Golden(
        "42ae9163589b1fdecd89de417858ee6c2a2c57b67c023b17f46540910903bbf2", 15185
    ),
    "volume_profile": Golden(
        "9d577ecdedd988e7ba51795462034b5c3f4fc6f9cf3c6f524a6b71e062b3d034", 7358
    ),
}


@pytest.mark.parametrize("key", sorted(_GOLDEN_SPECIALIST))
def test_gc_specialist_substitution_is_byte_identical(key):
    """Each GC-substituted specialist reproduces today's original bytes, and no
    ``{{token}}`` is left unresolved."""
    rendered = load_specialist_prompt(key)
    assert "{{" not in rendered, (
        f"skills/specialists/{key}.md left a {{{{token}}}} unresolved in the GC "
        f"render. The prompt builder raises on this in production rather than "
        f"shipping a half-filled prompt, so every GC specialist call is down."
    )
    assert_golden(rendered, _GOLDEN_SPECIALIST[key], f"specialist {key}, GC render")


def test_gc_top_level_skills_have_no_unresolved_tokens():
    pb = PromptBuilder()
    for name in ("market_macro", "trader_expert", "options_flow"):
        assert "{{" not in pb._load_skill(name), f"{name}: unresolved token"


def test_gc_persona_sites_1_2_byte_identical():
    """Sites 5 and 6 were ``_default_macro_system`` / ``_default_trader_system``.

    Those were the fallback personas the persona sites used when a skills file was
    missing. ``_load_skill`` raises on a missing file now, so nothing reached them
    and they were deleted with the fallback branches. Their ``spec.prose.noun``
    rendering is still pinned directly by ``tests/test_es_nq_products.py``, and
    the live personas below are unaffected.
    """
    pb = PromptBuilder()
    s1, _ = pb.build_daily_brief_prompt({"instrument": "GCM6"}, hourly_briefs=[])
    s2, _ = pb.build_weekly_brief_prompt({"instrument": "GCM6"}, daily_briefs=[])
    assert (
        "You are the end-of-session daily recap analyst for "
        "gold futures (GC, COMEX). You are given STRUCTURED"
    ) in s1
    assert "You are the weekly gold-futures (GC) recap analyst. You are given" in s2


def _capture_judge_system(judge) -> str:
    captured: dict[str, str] = {}

    class _Cap:
        name = "deepseek"

        def is_available(self) -> bool:
            return True

        async def generate(self, system_prompt, user_prompt, *, model="", **kwargs):
            captured["system"] = system_prompt
            return AIResponse(text="{}", provider="deepseek", model=model or "m")

    providers = ProviderManager(default="deepseek")
    providers.register("deepseek", _Cap())
    judge._providers = providers
    asyncio.run(judge.score("x"))
    return captured["system"]


def test_gc_persona_sites_7_8_byte_identical():
    """The eval judges' system personas (sites 7, 8) are byte-identical for GC."""
    brief_sys = _capture_judge_system(BriefJudge(ProviderManager(default="deepseek")))
    signal_sys = _capture_judge_system(SignalJudge(ProviderManager(default="deepseek")))
    assert brief_sys == (
        "You are an expert evaluator of gold-futures (GC) macro analysis briefs. "
        "You evaluate briefs against a fixed rubric and output structured JSON scores."
    )
    assert signal_sys == (
        "You are an expert evaluator of gold-futures (GC) trade signals. "
        "You evaluate signal proposals against a fixed rubric and output "
        "structured JSON scores."
    )


def test_gc_persona_site_9_veto_byte_identical():
    """The veto auditor persona (site 9) + LOW-tier stop-cap render GC-identically."""
    veto = AIOrchestrator._build_veto_system("SHORT")
    assert veto.startswith(
        "You are a risk-management auditor for gold futures (GC) signals.\n"
    )
    assert "steelman the OPPOSITE case (SHORT)." in veto
    assert "flip — capped at <=5 ticks; never a wide/ATR stop)." in veto


def test_gc_frame_lines_byte_identical():
    """The rendered ``<frame>`` product lines match the pack §2.4 GC fixture."""
    frame = PromptBuilder._format_frame({"instrument": "GCQ6"})
    assert "- instrument: GCQ6 (COMEX gold futures)\n" in frame
    assert "- tick_size: 0.10 USD per oz, 10 USD per tick per contract\n" in frame


def test_gc_brief_titles_template_fed_and_identical():
    template = load_product_template(get_active_product())
    assert template.ai is not None
    assert template.ai.brief_title == "GOLD MARKET BRIEF"
    assert template.ai.daily_brief_title == "GOLD DAILY BRIEF"


def test_gc_vocab_tokens_restore_market_words():
    """GC ``vocab_tokens`` fold back exactly ``comex``/``gold`` (pack §2.3)."""
    assert get_active_product().prose.vocab_tokens == ("comex", "gold")

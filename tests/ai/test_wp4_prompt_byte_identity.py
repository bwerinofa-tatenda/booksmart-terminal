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
import hashlib

import pytest

from booksmart.ai.eval import BriefJudge, SignalJudge
from booksmart.ai.orchestrator import AIOrchestrator
from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.ai.providers import AIResponse, ProviderManager
from booksmart.ai.specialists import load_specialist_prompt
from booksmart.products import get_active_product
from booksmart.products.templates import load_product_template


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


# LF-normalised SHA-256 of the ORIGINAL (pre-tokenization) specialist files.
# `svi` re-pinned 2026-07-25 (SVI volume-clock recalibration, M1/S32): svi.md's
# staleness section had to move with the code — it carried a competing ≳600s
# watch line and the claim "there is no 600s gate in the code" (false both
# before and after), and its warmup tier said the flow vote turns on at 5
# buckets when the runtime forces a degraded defer below 20. The other five
# hashes are UNCHANGED, which is the check that this edit touched only svi.
#
# `svi` re-pinned again 2026-08-10 (T8, `ema_enabled` now defaults True) for the
# same class of reason: the file told the specialist that `signed_pressure_ema`
# "is dead by default (ema_enabled=False → None)", and T8 makes that false in the
# very prompt the sentence ships in. `skills/` is mounted `./skills:/app/skills`
# and drives the prompts, so a stale claim here is not documentation drift, it is
# a contradiction handed to the model. The replacement also tells it how to read
# a blank on an older row (never calculated, not flat flow), which the bare
# removal would not have. The other five hashes are again UNCHANGED, which is the
# check that this edit touched only svi.
#
# `svi` re-pinned a third time 2026-08-10 (T12), and this one moves for a
# different reason from the other two: `skills/specialists/svi.md` is untouched,
# but the GC value of `{{svi_dmin_note}}` changed from "= 5 on GC, the for_gold()
# config" to "= 5 on GC, the template value". `SVIConfig.for_gold()` does not
# exist and no `for_gold()` classmethod survives anywhere in src/ (WP2 deleted
# them all), so the old text named a config path to a model that could not be
# reached. ES and NQ already said "the template value"; GC now matches them, and
# it is accurate, since `gc-default.yaml` sets `directional_min_buckets: 5`
# explicitly. A token-value change reaches exactly one hash here, so the other
# five being unchanged is again the check.
#
# Five re-pinned 2026-08-13 (A4 follow-through, the counting half): A4 dropped
# volume_profile from `fusion._DIM_OF_KEY`, so the roster paragraph each of these
# files opens with — "BookSmart reads every market through FIVE dimensions …, and
# VOLUME-PROFILE" — became a count the code cannot reach, and `volume_profile.md`
# additionally told its own specialist that "the brain counts ~1.5 votes, not 2"
# for a level shared with the book. `skills/` is mounted `./skills:/app/skills`,
# so those are contradictions handed to the live model, not documentation drift.
# The roster is now FOUR with Volume Profile named as the map. `svi` is UNCHANGED
# and deliberately NOT re-pinned — svi.md carries no dimension roster — and that
# asymmetry is the check that this edit touched only the counting doctrine. The
# volume_profile SPECIALIST, its roster entry and its data sections are untouched
# (2026-08-12 ruling): what moved is what its output is COUNTED as.
_GOLDEN_SPECIALIST_SHA = {
    "cumulative_delta": "9f3626f612706817e7490903c1fe4fef22325f4c095c4bb40ade751b5d48a657",
    "large_trades": "9cbbaee87ceb5f169c927831f8af4a65860ad91a8d3a30025b0b034c485ca766",
    "liquidity": "05eb7ff9ee2bc876f4597c879efac19657fa0b234c114d15dd0b900e5a8ca79b",
    "options": "1f13a9107447e340b043462c31fd66990f406797922314d4d63801e075a7b148",
    "svi": "02360f9c6e33bb28862e02e1640e818128faf779508130c8a030646ba691465b",
    "volume_profile": "67e77cb591366ac73179ad3f90b23e9fd44ff48aff99d1e17349ca8420a2592b",
}


@pytest.mark.parametrize("key", sorted(_GOLDEN_SPECIALIST_SHA))
def test_gc_specialist_substitution_is_byte_identical(key):
    """Each GC-substituted specialist reproduces today's original bytes, and no
    ``{{token}}`` is left unresolved."""
    rendered = load_specialist_prompt(key)
    assert "{{" not in rendered, f"{key}: unresolved token in GC render"
    assert _sha(rendered) == _GOLDEN_SPECIALIST_SHA[key], f"{key}: GC render moved"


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

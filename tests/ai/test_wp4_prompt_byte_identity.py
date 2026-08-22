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
#
# ALL SIX re-pinned 2026-08-13, the FLOW fold one level down. The dimension ledger
# says FLOW is ONE vote; how many readings collapse into it is a second claim, and
# it had gone stale the same way. `buysell_program` was retired as a specialist
# (`repository.py` calls the key RETIRED, there is no `indicators/buysell_program/`,
# and `_FLOW_LEGS` is `("svi", "cumulative_delta")`), but all six files still taught
# a THREE-legged fold, and `cumulative_delta.md` split a 45/30/25 weighting across
# the leg that does not run. The fold is now the surviving PAIR everywhere; the
# weighting is renormalised to the same 45:30 ratio (SVI ~60 / delta ~40, which
# preserves 1.5 exactly and so adds no new claim), and the "~40% on sub-1h" figure
# became "toward parity" rather than a freshly invented number, because `svi.md`
# already states these are doctrine guidance and that no such weights exist in the
# confluence logic. `svi` moves this time, which does NOT contradict the note above:
# svi.md still carries no dimension roster, but it does carry the FLOW-leg count,
# and that is the ledger this edit moves. All six moving is expected here, since
# every one of them named the retired leg. `tests/ai/test_skill_dimension_ledger.py`
# now derives the leg count from `_FLOW_LEGS`, so the next retirement fails there
# first with the reason, and only then here with a hash.
#
# `liquidity` ALONE re-pinned 2026-08-13 (F16 task C — the stack/pull doctrine).
# Its doctrine 4 was the four-way side x dominant sign flip and now names the five
# `marker_state` readings; doctrines 2 and 6 and the CRB states moved with it, as
# did the absorption half's control-shift and refill caveats. The other FIVE are
# unchanged and deliberately not re-pinned: no other specialist carries stack/pull
# doctrine, so a second hash moving here would mean the edit reached a file it had
# no business in.
#
# `svi` ALONE re-pinned again 2026-08-13, later the same day, for a different
# reason: the file misattributed a calibration. It said `neutral_threshold = 0.05`
# was "calibrated near p95 of |signed_pressure_short|". Measured that day over
# 6,639 production buckets, 0.05 sits near p95 of |signed_pressure_LONG| and only
# around p65 to p85 of |signed_pressure_short|; the p95-of-short description
# belongs to `regime_pressure_threshold = 0.13`, which `svi/config.py` documents
# and which was re-measured at GC's 0.1316. The sentence mattered beyond tidiness
# because it was quoted as the provenance for why `tracker.py:330`'s DRIFT-hold
# branch is dead, and a wrong provenance for a real defect is how a re-rooting
# starts. The other five are unchanged and deliberately not re-pinned: no other
# specialist quotes an SVI gate's calibration, so a second hash moving here would
# mean the edit reached a file it had no business in.
#
# `svi` ALONE re-pinned a THIRD time 2026-08-13, closing the ambiguity the two
# edits above kept circling. The file used short and long in both senses without
# ever saying so: as LOOKBACKS in the window names and in
# signed_pressure_short/long, and as SIDES in the flow_regime values and in the
# CURRENT_BIAS the model emits. Ten lines separate the two uses. A convention
# paragraph now states the split, both consequences of it (the 50-bucket field is
# about 2.1x narrower by construction, so no threshold carries between windows;
# and a sign disagreement is ordinary, 32.5% to 36.6% of warm buckets), and one
# sentence that said "if you read those states on a short window" now says "on too
# few buckets", which was the third sense in the same file.
#
# The other five are unchanged and deliberately not re-pinned. `cumulative_delta`
# was checked and left alone on purpose: it uses "short windows" and "long
# windows" for DURATIONS next to 4h/8h deltas, where no side reading is available,
# so amending it would add noise to a file that has no defect. A second hash
# moving here would mean the edit reached a file it had no business in.
# Re-pinned 2026-08-13 (f16 five-state doctrine withdrawn from the live prompt):
# skills/ is a bind mount and _load_skill runs per prompt build, so d98be62 reached
# the live specialist with no deploy, while src/ still runs the four-way sign flip
# it needs an image rebuild to replace. Measured in all three containers that day:
# zero files under /app/src/booksmart/indicators/liquidity/ mention marker_state.
# liquidity.md item 6 therefore promised a filter the code does not apply, so the
# skill body is reverted to the deployed doctrine until the rebuild ships.
#   * Only `liquidity` moves. The other five are unchanged and deliberately not
#     re-pinned, which is the check that the revert stayed in the one file it
#     names. A second hash moving here would mean it reached a file it had no
#     business in.
# `svi` ALONE re-pinned a FOURTH time 2026-08-15, and this one is not an edit to
# the skill file at all: svi.md is unchanged and the move came from underneath it.
# {{svi_bucket}} substitutes config/templates/gc-default.yaml's bucket_volume,
# which D234's follow-on took from 500 to 400, so line 9 now reads "fixed-VOLUME
# buckets (400 GC contracts)". Verified as the ONLY line that moved before this
# hash was touched, by rendering the prompt and printing every line containing
# 400 or 500: exactly one. That is the token working as designed -- the prompt
# quotes the bucket size the tracker actually uses, and a stale 500 here would
# have told the model the wrong unit for every number it reads.
# Worth knowing when reading this file: config/ is a bind mount, so this render
# moved in production the moment the yaml was written, for every process started
# after it. The other five are unchanged and deliberately not re-pinned; a second
# hash moving here would mean the calibration reached a file it had no business
# in.
# `svi` ALONE re-pinned a FIFTH time 2026-08-15, hours after the fourth and in the
# same paragraph the fourth one left alone: regime_pressure_threshold was a literal
# 0.13 and is now {{svi_gate}}, resolved per product through load_svi_config. This
# is the held-back half of 7ba3a54, which 6f5ce22 reverted off the mount because
# the running image could not fill the token; that image is now deployed and all
# three containers were confirmed rendering it before this hash was touched.
# The reason it needed re-deriving rather than restoring: 7ba3a54's own message
# said "GC's rendered VALUE does not move; its bytes do", and that has stopped
# being true. GC's gate moved 0.13 -> 0.145 with bucket_volume in ee5ecf2, so the
# GC prompt had been quoting a gate its own tracker no longer classified on, and
# this substitution closes that too. The worked example beside it moved with the
# gate, because it carried its own 0.11-versus-0.13 literal that inverts for both
# index products. Confirmed by diffing the GC render before and after: one hunk,
# that paragraph, nothing else. The other five are unchanged and deliberately not
# re-pinned; no other specialist states an SVI gate, so a second hash moving here
# would mean the edit reached a file it had no business in.
# `volume_profile` ALONE re-pinned 2026-08-18 (D272, council major 4), and this one
# is both halves at once: the skill body moved AND the token underneath it moved.
# The paragraph told this specialist that its own bars and Book-Liquidity's clusters
# bin the same traded volume on one shared grid, and {{vp_grid}} printed that shared
# width as a single figure. D268 gave the profile its own finer width and moved no
# prose with it, so the single figure was necessarily one grid stated as the other,
# and it was the heatmap's on all three products. {{vp_grid}} now carries BOTH
# widths -- GC "$1.00 / 10 ticks" against "$2.00 / 20 ticks" -- and the paragraph
# says an exact price match is no longer the tell that a value level has landed on a
# book level, so judge it by proximity. What is deliberately NOT changed is the
# doctrine the paragraph exists for: the profile still does not vote, and the shared
# level is still one piece of evidence wearing two hats rather than two
# confirmations or one and a half.
# Redefining the existing token rather than adding a second one is the point of the
# shape: a new {{token}} in a mounted skill that the deployed image cannot fill
# raises `unresolved skill token(s)` on the next restart, which is the 2026-08-14
# incident. This edit therefore ships WITH the rebuild and could also survive
# arriving ahead of it.
# The other five are unchanged and deliberately not re-pinned. No other specialist
# body states a grid width and none substitutes {{vp_grid}}, so a second hash moving
# here would mean the token reached a file it has no business in.
#
# Re-pinned 2026-08-22: LIQUIDITY only, the F16 five-state doctrine RE-APPLIED
# (reverting 6c25e41e). This is the re-apply that commit was written to trigger.
# d98be626 taught the specialist the five marker states on 2026-08-13 and 6c25e41e
# withdrew them the same day, because the DEPLOYED image still ran the four-way
# stacking/pulling producer and the prompt would have named a vocabulary absent from
# its own input. The producer has since deployed: measured 2026-08-22,
# public.liquidity_dynamics carries all five states over the last three days with no
# NULLs, so the withdrawal's stated condition is met.
# The edit adds NO new {{token}}, which is what makes it safe on a live mount in both
# directions: a new token the deployed image cannot fill raises `unresolved skill
# token(s)` on the next restart, and that hazard is absent here. Verified by grepping
# the staged diff for added lines carrying `{{`, which returned nothing.
# The other five stay unchanged and are deliberately not re-pinned. Only the liquidity
# specialist describes the marker states, so a second hash moving here would mean the
# doctrine reached a file it has no business in.
_GOLDEN_SPECIALIST_SHA = {
    "cumulative_delta": "e6890fad08297100e1c2eb0fc199e2cd6a9226d5fea9f9df7639c65d855b8255",
    "large_trades": "b311ad36be607c3241b92ffba08f6fbef201400fe223126bbd70c61c55d40a7a",
    "liquidity": "e6874c146f0d28653b265b39efea89ce290ab23595d3ce38afd90a0d3e2a7400",
    "options": "4338e60f4760e38c65b4c65fae2eec62519126fc927b9de357c9bf86b44ce3f7",
    "svi": "42ae9163589b1fdecd89de417858ee6c2a2c57b67c023b17f46540910903bbf2",
    "volume_profile": "d81588223278edcffc87ab2a697a8ab473ebf345b94d301e1ba2463d50290883",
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

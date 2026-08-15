"""Phase 0.1 — tracked, Docker-visible specialist prompts.

Asserts all 6 runtime prompts load non-empty, exceed 500 chars (no empty/garbage
ship), and resolve under ``SKILLS_DIR`` (Docker-copied) — never under the
gitignored ``docs/``.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from booksmart.ai.prompt_builder import SKILLS_DIR
from booksmart.ai.specialists import SPECIALISTS, load_specialist_prompt
from booksmart.ai.specialists.registry import OWN_PAYLOAD_KEYS


@pytest.mark.parametrize("key", SPECIALISTS)
def test_prompt_loads_non_empty(key):
    text = load_specialist_prompt(key)
    assert isinstance(text, str)
    assert text.strip(), f"{key}: empty prompt"


@pytest.mark.parametrize("key", SPECIALISTS)
def test_prompt_exceeds_500_chars(key):
    assert len(load_specialist_prompt(key)) > 500, f"{key}: prompt < 500 chars"


@pytest.mark.parametrize("key", SPECIALISTS)
def test_prompt_resolves_under_skills_dir_not_docs(key):
    from booksmart.ai.prompt_builder import PromptBuilder

    path = SKILLS_DIR / "specialists" / f"{key}.md"
    assert path.exists(), f"{key}: not under SKILLS_DIR ({path})"
    # The file the loader reads is exactly the SKILLS_DIR artefact — after the WP4
    # shared-specialist ``{{token}}`` substitution (pack §5). Every token resolves.
    loaded = load_specialist_prompt(key)
    raw = path.read_text(encoding="utf-8")
    assert loaded == PromptBuilder()._substitute_skill_tokens(raw)
    assert "{{" not in loaded
    # And it is NOT loaded from docs/ (the gitignored design source).
    resolved = str(path.resolve())
    assert (Path("docs") / "specialists").as_posix() not in Path(resolved).as_posix()
    assert "skills" in Path(resolved).parts


def test_liquidity_prompt_carries_absorption_substream():
    text = load_specialist_prompt("liquidity")
    assert "ABSORPTION-AT-LEVELS SUB-STREAM" in text
    # A doctrine sentence unique to the folded absorption spec.
    assert "candidate-lifecycle OUTCOME engine" in text


def test_each_product_is_told_its_own_svi_trend_gate():
    """The SVI prompt must state the gate the SVI tracker actually classifies on.

    The number was a literal, so all three products were told gold's 0.13 while ES
    classified on 0.065 and NQ on 0.075 — roughly half the stated value. A model
    told a gate twice the real one reads genuine TRENDING pressure as "below the
    trend gate, correct, not a miss", which is the specialist declining to call the
    regime the code has already entered.

    Resolved through ``load_svi_config``, not off the template field, because the
    tracker resolves it that way: an ``SVI_REGIME_PRESSURE_THRESHOLD`` env var
    outranks the template, and rendering the template value would reintroduce the
    same defect one layer up. Neither ``.env.prod`` nor a repo-root ``.env`` sets
    it today, so the concrete numbers below are also the live ones.

    GC's is 0.145 rather than the 0.13 this test first pinned: the gold gate moved
    with ``bucket_volume`` on 2026-08-15 and the two are not independent. That the
    literal here had to move with it is the point of the test, not damage to it.
    """
    from booksmart.ai.prompt_builder import PromptBuilder
    from booksmart.config import load_svi_config
    from booksmart.products import get_product_by_root
    from booksmart.products.templates import load_product_template

    gates = {}
    for root in ("GC", "ES", "NQ"):
        spec = get_product_by_root(root)
        template = load_product_template(spec)
        gates[root] = load_svi_config(template).regime_pressure_threshold
        text = PromptBuilder(spec=spec, template=template)._load_skill("specialists/svi")
        assert f"regime_pressure_threshold = {gates[root]:g}" in text, root
        for other in (g for r, g in gates.items() if r != root):
            if other != gates[root]:
                assert f"regime_pressure_threshold = {other:g}" not in text, root

    assert gates == {"GC": 0.145, "ES": 0.065, "NQ": 0.075}


def test_the_svi_worked_example_holds_at_every_gate():
    """The paragraph's example must not contradict the gate substituted above it.

    It read "short=+0.11 staying NEUTRAL/DRIFT (not TRENDING) is correct ... it is
    below the 0.13 trend gate". True for gold, and inverted for ES and NQ, whose
    gates are below 0.11 — so the moment the gate became a real number the example
    started teaching the opposite of the rule it illustrates. A worked example
    carrying its own literal cannot survive a parameterized gate.
    """
    from booksmart.ai.prompt_builder import PromptBuilder
    from booksmart.config import load_svi_config
    from booksmart.products import get_product_by_root
    from booksmart.products.templates import load_product_template

    for root in ("GC", "ES", "NQ"):
        spec = get_product_by_root(root)
        template = load_product_template(spec)
        gate = load_svi_config(template).regime_pressure_threshold
        text = PromptBuilder(spec=spec, template=template)._load_skill("specialists/svi")
        # Whitespace-normalised, because the sentence wraps and the wrap point moves
        # with the substituted value. Sentences split on ". "; a decimal never
        # contains a period followed by a space, so no number is split.
        flat = " ".join(text.split())
        example = next(
            s for s in flat.split(". ") if "NEUTRAL/DRIFT (not TRENDING)" in s
        )
        cited = re.findall(r"\d+\.\d+", example)
        assert cited, f"{root}: the example cites no number at all"
        for number in cited:
            assert float(number) == gate, f"{root}: example cites {number}, gate is {gate}"


def test_no_docs_path_prompt_for_any_key():
    # Every key resolves to a skills/specialists file that exists.
    for key in SPECIALISTS:
        assert (SKILLS_DIR / "specialists" / f"{key}.md").is_file()


def test_liquidity_prompt_payload_reality_matches_owned_payload():
    text = load_specialist_prompt("liquidity")
    for field in OWN_PAYLOAD_KEYS["liquidity"]:
        assert field in text
    assert "heatmap KEY LEVELS only" not in text
    assert "Do NOT currently" not in text


def test_options_prompt_payload_reality_matches_owned_payload():
    text = load_specialist_prompt("options")
    for field in OWN_PAYLOAD_KEYS["options"]:
        assert field in text
    assert "per-expiry buckets (0dte / 1dte / weekly / monthly)" not in text
    assert "options_0dte" in text
    assert "UOA is not in your payload" in text
    assert "`<calendar>` block" in text
    assert "UOA directional bias" not in text
    assert "UOA ~30%" not in text
    assert "the `<calendar>` block hands me" not in text
    assert "what UOA committed" not in text
    assert "INTENT (not delivered)" in text

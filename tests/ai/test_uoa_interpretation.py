"""`PromptBuilder._extract_uoa_interpretation` against the skill files it actually parses.

Measured 2026-08-20 under full-suite branch coverage: 18 dark of 18 arms, the only
zero-coverage function on a live prompt path. `prompt_builder.py:464` calls it whenever
`uoa_context` is non-empty and injects the result straight into the signal-generation
prompt, so every branch here shapes what the micro model is asked.

WHAT THIS FUNCTION IS FOR, AND THEREFORE WHAT IS WORTH ASSERTING

It scrapes three sections out of a product's `options_flow.md` skill by matching their
headings, and falls back to a short hardcoded summary when it recovers fewer than five
lines. The failure mode that matters is not a crash. It is a heading being renamed in a
skill file, after which the scrape silently recovers nothing and the model is handed the
seven-line generic blurb instead of the product's own doctrine, with nothing in the logs
or the prompt to say so.

So the load-bearing test here is `test_shipped_skills_extract`, which runs the real
shipped skill files rather than a fixture. A fixture would keep passing through exactly
the rename this function cannot survive.

The anchors, from the skill files themselves:
    "### BULLISH Flow Patterns"  -> **UOA Signal Classification:**
    "### When UOA Aligns"        -> **Integration with Microstructure:**
    "## Principles"              -> **Flow Reading Principles:**
A line starting "## " closes the section. A "### " line does not, which is what lets each
captured block keep its own subheadings.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from booksmart.ai.prompt_builder import PromptBuilder

_REPO = Path(__file__).resolve().parents[2]
_SKILLS = sorted((_REPO / "skills").glob("*/options_flow.md"))

_CLASSIFICATION = "**UOA Signal Classification:**"
_INTEGRATION = "**Integration with Microstructure:**"
_PRINCIPLES = "**Flow Reading Principles:**"
_FALLBACK_HEAD = "**UOA Interpretation:**"


@pytest.fixture()
def builder():
    return PromptBuilder()


def test_the_skill_files_exist():
    """Guards the guard: an empty glob would make every parametrised case vacuous."""
    assert [p.parent.name for p in _SKILLS] == ["es", "gc", "nq"]


@pytest.mark.parametrize("skill", _SKILLS, ids=lambda p: p.parent.name)
def test_shipped_skills_extract(builder, skill):
    """Every shipped skill must scrape, not fall back.

    This is the regression that protects the prompt: rename an anchor heading in
    `options_flow.md` and this fails, where a fixture-based test would not.
    """
    out = builder._extract_uoa_interpretation(skill.read_text(encoding="utf-8"))

    assert not out.startswith(_FALLBACK_HEAD), f"{skill.parent.name} fell back to the generic summary"
    for label in (_CLASSIFICATION, _INTEGRATION, _PRINCIPLES):
        assert label in out
    # Order matters: the prompt reads classification, then integration, then principles.
    assert out.index(_CLASSIFICATION) < out.index(_INTEGRATION) < out.index(_PRINCIPLES)


@pytest.mark.parametrize("skill", _SKILLS, ids=lambda p: p.parent.name)
def test_shipped_skills_carry_real_doctrine(builder, skill):
    """The scrape must return the product's own text, not just its own three labels."""
    out = builder._extract_uoa_interpretation(skill.read_text(encoding="utf-8"))
    body = [ln for ln in out.split("\n") if ln.strip() and not ln.startswith("**")]
    assert len(body) >= 20


def test_each_anchor_captures_until_the_next_h2(builder):
    # The body is padded past four lines on purpose. Under five recovered lines the
    # function discards the scrape and returns the generic summary, so a shorter
    # fixture here would exercise the fallback and prove nothing about the section
    # boundaries this test is actually about. Do not trim it.
    content = "\n".join(
        [
            "# Title",
            "intro that must not be captured",
            "### BULLISH Flow Patterns",
            "bullish line",
            "second bullish line",
            "### BEARISH Flow Patterns",
            "bearish line",
            "second bearish line",
            "## Some Other Section",
            "excluded tail",
        ]
    )
    out = builder._extract_uoa_interpretation(content)

    assert _CLASSIFICATION in out
    assert "bullish line" in out
    assert "bearish line" in out, "a '### ' subheading must not close the section"
    assert "intro that must not be captured" not in out
    assert "excluded tail" not in out
    assert "## Some Other Section" not in out


def test_all_three_sections_are_captured(builder):
    content = "\n".join(
        [
            "### BULLISH Flow Patterns",
            "classification body",
            "## Interpreting UOA",
            "skipped middle",
            "### When UOA Aligns with Microstructure",
            "integration body",
            "## Futures Cross-Check",
            "skipped tail",
            "## Principles",
            "principles body",
        ]
    )
    out = builder._extract_uoa_interpretation(content)

    assert "classification body" in out
    assert "integration body" in out
    assert "principles body" in out
    assert "skipped middle" not in out
    assert "skipped tail" not in out


def test_no_anchors_falls_back(builder):
    out = builder._extract_uoa_interpretation("# Title\n\nnothing this scraper looks for\n")
    assert out.startswith(_FALLBACK_HEAD)
    assert "Call buying / put selling = BULLISH flow" in out


def test_empty_skill_falls_back(builder):
    """A skill file that failed to load must not yield an empty interpretation block."""
    assert builder._extract_uoa_interpretation("").startswith(_FALLBACK_HEAD)


def test_anchor_with_too_little_content_falls_back(builder):
    """Under five recovered lines is treated as a failed scrape, not as a thin section."""
    out = builder._extract_uoa_interpretation("### BULLISH Flow Patterns\nonly one line\n")
    assert out.startswith(_FALLBACK_HEAD)


def test_a_repeated_integration_anchor_is_separated(builder):
    """The first 'When UOA Aligns' block gets no separator; later ones get a blank line.

    Both halves are asserted. A mutant that separates *every* block reads as harmless
    against the second assertion alone, so the no-separator case has to be pinned too.
    """
    body = ["filler"] * 4
    content = "\n".join(
        ["### When UOA Aligns with Microstructure", *body]
        + ["## Break"]
        + ["### When UOA Aligns again", *body]
    )
    out = builder._extract_uoa_interpretation(content)

    assert out.count(_INTEGRATION) == 2
    assert out.startswith(_INTEGRATION), "the first block must not be pushed down by a separator"
    assert "\n\n" + _INTEGRATION in out, "the second block must be separated by a blank line"


def test_blank_lines_inside_a_section_are_kept(builder):
    """Paragraph and table spacing has to survive into the prompt.

    A note for anyone reading this function's branch report rather than its behaviour: the
    guard here is `if line.strip() or lines`, and its false arm is unreachable. Every
    anchor appends its label before setting the capture flag, so `lines` is never empty by
    the time the capture branch runs. `or lines` is the half that carries the behaviour,
    and this test is what pins it.
    """
    content = "\n".join(
        [
            "### BULLISH Flow Patterns",
            "first paragraph",
            "",
            "second paragraph",
            "third line",
            "fourth line",
        ]
    )
    out = builder._extract_uoa_interpretation(content)

    assert "first paragraph\n\nsecond paragraph" in out

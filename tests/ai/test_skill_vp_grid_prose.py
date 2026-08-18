"""The prompt prose must name the grid the volume profile actually bins on.

Nine renderings state a tick width for the volume profile: the ``vp_grid`` token
in ``prompt_builder._SPECIALIST_PROSE_TOKENS``, substituted into
``skills/specialists/volume_profile.md``, and a hand-written number in each of
``skills/{es,gc,nq}/{market_macro,trader_expert}.md``. Every one of them was the
HEATMAP's ``cluster_ticks``, which was the profile's width too right up until
D268 gave the profile its own finer grid and moved none of the prose. Each site
therefore told the model that a $1.00 bar was $2.00 wide, and, worse, that a
value level and a book level land on one price by construction.

``skills/`` is bind-mounted into the running containers and IS the prompt, so
this is not documentation rot: the model is handed a false fact about the
instrument it is reading, and a doctrine that depends on that fact.

Both expectations are DERIVED from the shipped config, so the test fails
whichever side moves next. D272.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.config import load_heatmap_config, load_volume_profile_config
from booksmart.products import get_product
from booksmart.products.templates import load_template, template_path_by_product

_SKILLS = Path(__file__).resolve().parents[2] / "skills"
_PRODUCTS = ("ES", "GC", "NQ")
_FORKS = ("market_macro.md", "trader_expert.md")


def _grids(product: str) -> tuple[int, int]:
    """``(profile bin ticks, book-liquidity cluster ticks)`` as the code loads them."""
    spec = get_product(product)
    template = load_template(template_path_by_product()[product])
    return (
        load_volume_profile_config(template).cluster_ticks,
        load_heatmap_config(template, tick_size=spec.tick_size).cluster_ticks,
    )


def _claim(text: str) -> str:
    """The one paragraph teaching that VP and book-liquidity are one evidence."""
    blocks = [b for b in re.split(r"\n\s*\n", text) if "wearing two hats" in b]
    assert len(blocks) == 1, f"{len(blocks)} paragraphs make the two-hats claim"
    return re.sub(r"\s+", " ", blocks[0])


def _tick_figures(claim: str) -> set[int]:
    return {int(m.group(1)) for m in re.finditer(r"(\d+)[- ]ticks?\b", claim)}


# "the SAME shared 15-point / 60-tick grid". Bounded in WORDS rather than in
# characters: a character window has to decide what a sentence boundary is, and
# `[^.]` is not it -- ES and GC passed this guard while making the claim in full,
# because the decimal point in `4.0-point` ended the window early.
_ONE_GRID = re.compile(r"\b(?:same|shared|single|one)\b(?:\s+\S+){0,4}\s+grids?\b", re.I)


@pytest.mark.parametrize("product", _PRODUCTS)
def test_the_two_grids_are_genuinely_different(product):
    """Anchors both guards below.

    If the profile is ever put back on the heatmap's grid this fails FIRST,
    which is the signal to restore the one-grid prose rather than to delete the
    guards that forbid it.
    """
    profile_ticks, book_ticks = _grids(product)
    assert profile_ticks != book_ticks


@pytest.mark.parametrize("product", _PRODUCTS)
def test_the_rendered_specialist_prose_carries_both_grids(product):
    """Covers the ``vp_grid`` token, which is only ever seen substituted."""
    spec = get_product(product)
    template = load_template(template_path_by_product()[product])
    tokens = PromptBuilder._build_skill_tokens(spec, template)
    text = (_SKILLS / "specialists" / "volume_profile.md").read_text(encoding="utf-8")
    claim = _claim(text.replace("{{vp_grid}}", tokens["vp_grid"]))

    assert _tick_figures(claim) >= set(_grids(product)), claim


@pytest.mark.parametrize("fork", _FORKS)
@pytest.mark.parametrize("product", _PRODUCTS)
def test_each_product_fork_carries_both_grids(product, fork):
    claim = _claim((_SKILLS / product.lower() / fork).read_text(encoding="utf-8"))
    assert _tick_figures(claim) >= set(_grids(product)), claim


@pytest.mark.parametrize("fork", _FORKS)
@pytest.mark.parametrize("product", _PRODUCTS)
def test_no_fork_still_calls_it_one_shared_grid(product, fork):
    """The number being wrong is the smaller half of the defect.

    The doctrine is unchanged: a value level and a book level agreeing is one
    piece of evidence wearing two hats. What changed is how the model is meant
    to SPOT that overlap. On one grid the two prices were equal by
    construction, so exact coincidence was the tell; on two grids it is
    proximity, and prose that still promises a shared grid teaches the model to
    look for a match that can no longer occur.
    """
    claim = _claim((_SKILLS / product.lower() / fork).read_text(encoding="utf-8"))
    assert not _ONE_GRID.search(claim), claim


@pytest.mark.parametrize("product", _PRODUCTS)
def test_the_specialist_prose_does_not_claim_one_shared_grid(product):
    spec = get_product(product)
    template = load_template(template_path_by_product()[product])
    tokens = PromptBuilder._build_skill_tokens(spec, template)
    text = (_SKILLS / "specialists" / "volume_profile.md").read_text(encoding="utf-8")
    claim = _claim(text.replace("{{vp_grid}}", tokens["vp_grid"]))

    assert not _ONE_GRID.search(claim), claim

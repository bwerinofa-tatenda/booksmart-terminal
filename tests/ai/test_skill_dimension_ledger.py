"""The prompt prose must teach the ledger the code actually votes on.

Three copies of one ledger ship in every prompt: `fusion._COLLINEARITY_LEGEND`
(rendered inside `<specialist_panel>`), `prompt_builder._dimensions_legend()`
(the no-panel path), and the static tables in the three product skill forks.
All three are hand-maintained, and they have drifted twice. First the code
folded absorption-at-levels into BOOK-LIQUIDITY while the prose kept teaching it
as an independent dimension 3; then A4 removed volume_profile while the prose
kept teaching it as dimension 6.

Drift here is not documentation rot. `skills/` is bind-mounted into the running
containers and IS the prompt, so a stale row hands the model a dimension the
code cannot represent, and `validate_directive` then rejects the count the model
emitted from it.

Every expectation below is DERIVED from the shipped legend rather than written
out, so the test fails whichever side moves.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.ai.specialists.fusion import _COLLINEARITY_LEGEND

_SKILLS = Path(__file__).resolve().parents[2] / "skills"
_PRODUCTS = ("es", "gc", "nq")


def _normalise(name: str) -> str:
    """`OPTIONS / GAMMA` and `OPTIONS/GAMMA` are the same dimension."""
    return re.sub(r"\s*/\s*", "/", name).strip()


def _rows_of(legend: str) -> list[str]:
    """The ordered dimension names of a rendered `<dimensions>` legend."""
    return [
        _normalise(m.group(1))
        for m in re.finditer(r"^\d+\. ([A-Z][A-Z/ -]*?)(?: \(|:)", legend, re.M)
    ]


CODE_DIMENSIONS = _rows_of(_COLLINEARITY_LEGEND)


def test_the_code_legend_is_the_five_dimensions_the_tally_counts():
    # Anchors the derivation itself: if this drifts, every assertion below is
    # comparing prose against the wrong list and would silently agree.
    assert CODE_DIMENSIONS == [
        "FLOW",
        "BOOK-LIQUIDITY",
        "OPTIONS/GAMMA",
        "LARGE-PRINTS",
        "CANDLES",
    ]


def test_both_rendered_legends_carry_the_same_rows():
    """The panel legend and the no-panel legend are one ledger, not two.

    They are never in the same prompt (`include_dimensions_legend=not
    specialist_panel`), so a difference is invisible at runtime and shows up
    only as the model counting differently depending on whether the specialists
    answered. That is the drift this pair of constants has already produced
    twice.
    """
    assert _rows_of(PromptBuilder._dimensions_legend()) == CODE_DIMENSIONS


def _section(text: str, heading_word: str) -> str:
    """The body of the one `## ...` section whose heading carries `heading_word`."""
    parts = re.split(r"^## ", text, flags=re.M)
    matched = [p for p in parts if heading_word in p.splitlines()[0]]
    assert len(matched) == 1, f"{len(matched)} sections mention {heading_word!r}"
    return matched[0]


@pytest.mark.parametrize("product", _PRODUCTS)
def test_macro_prose_lists_exactly_the_code_dimensions(product):
    text = (_SKILLS / product / "market_macro.md").read_text(encoding="utf-8")
    body = _section(text, "Independent Dimensions")
    listed = [
        _normalise(m.group(1))
        for m in re.finditer(r"^\d+\. \*\*([A-Z][A-Z/ -]*?)\*\*", body, re.M)
    ]
    assert listed == CODE_DIMENSIONS


@pytest.mark.parametrize("product", _PRODUCTS)
def test_trader_prose_table_lists_exactly_the_code_dimensions(product):
    text = (_SKILLS / product / "trader_expert.md").read_text(encoding="utf-8")
    listed = [
        _normalise(m.group(1))
        for m in re.finditer(r"^\| \d+ \| \*\*([A-Z][A-Z/ -]*?)\*\*", text, re.M)
    ]
    assert listed == CODE_DIMENSIONS


@pytest.mark.parametrize("product", _PRODUCTS)
def test_no_fork_claims_a_dimension_count_the_code_cannot_reach(product):
    """The emitted `dimensions_aligned` is bounded by the counted set.

    A prose range of `0-6` invites a count the validator must then repair, and
    the repair costs a whole extra brief call.
    """
    ceiling = len(CODE_DIMENSIONS)
    for name in ("market_macro.md", "trader_expert.md", "options_flow.md"):
        text = (_SKILLS / product / name).read_text(encoding="utf-8")
        for line in text.splitlines():
            if "dimensions_aligned" not in line and "dimensions agreeing" not in line:
                continue  # 0-16 tick grids and 30-60 minute windows are not counts
            for m in re.finditer(r"\b0\s*[-–]\s*([0-9]+)", line):
                assert int(m.group(1)) <= ceiling, f"{product}/{name}: 0-{m.group(1)}"
        assert not re.search(r"\bsix\b[- ]?(?:independent\s+)?dimension", text, re.I), (
            f"{product}/{name} still teaches a six-dimension ledger"
        )


# ── The FLOW fold's legs, same concern one level down ────────────────────────
#
# The dimension ledger says FLOW is ONE vote. How many readings collapse INTO
# that vote is a second claim, and it went stale the same way: `buysell_program`
# was retired as a specialist, `_FLOW_LEGS` dropped to two, and the specialist
# prose kept teaching a three-legged fold with a weighting split across the leg
# that no longer runs.

_SPECIALIST_FILES = sorted((_SKILLS / "specialists").glob("*.md"))


def _flat(path: Path) -> str:
    """File text with wrapping collapsed: these claims run across line breaks."""
    return re.sub(r"\s+", " ", path.read_text(encoding="utf-8"))


def test_the_retired_flow_leg_is_genuinely_retired():
    """Anchors the two tests below.

    If `buysell_program` is ever re-enabled this fails FIRST, which is the
    signal to restore the prose rather than to delete the guards.
    """
    from booksmart.ai.specialists.fusion import _FLOW_LEGS
    from booksmart.ai.specialists.registry import SPECIALISTS

    assert set(_FLOW_LEGS) == {"svi", "cumulative_delta"}
    assert "buysell_program" not in SPECIALISTS
    assert "buysell_program" not in _FLOW_LEGS


@pytest.mark.parametrize("path", _SPECIALIST_FILES, ids=lambda p: p.name)
def test_no_specialist_prose_names_the_retired_flow_leg(path):
    """`skills/` IS the prompt, so a retired leg here is handed to the model.

    Both spellings shipped (`Buy/Sell-Program` and `Buy/Sell Program`), plus a
    bare lowercase `the program`, which is why this matches the word and not a
    phrase. Nothing else in these files uses it.
    """
    assert not re.search(r"\bprogram\b", _flat(path), re.I), (
        f"{path.name} names the retired buysell_program leg"
    )


@pytest.mark.parametrize("path", _SPECIALIST_FILES, ids=lambda p: p.name)
def test_no_specialist_prose_counts_more_flow_legs_than_exist(path):
    """`trio`, and any claim that N readings collapse to the flow vote."""
    from booksmart.ai.specialists.fusion import _FLOW_LEGS

    flat = _flat(path)
    assert "trio" not in flat.lower(), f"{path.name} calls the flow fold a trio"
    for m in re.finditer(
        r"\b(two|three|four|2|3|4)\s+(?:collinear|transforms|readings)", flat, re.I
    ):
        word = m.group(1).lower()
        count = {"two": 2, "three": 3, "four": 4}.get(word, None) or int(word)
        assert count == len(_FLOW_LEGS), (
            f"{path.name} says {word} readings collapse to the flow vote; "
            f"_FLOW_LEGS has {len(_FLOW_LEGS)}"
        )

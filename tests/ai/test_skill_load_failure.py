"""A missing or empty skills file must fail loudly, never degrade the prompt.

``registry.load_specialist_prompt`` already refuses an empty specialist prompt on
the rule that "an empty prompt must never ship", but that guard sits at one of the
five ``_load_skill`` call sites. At the other four a missing file returned ``""``
and the persona sites swapped in a short generic in-code prompt, so a mis-pathed
``ai.skills`` entry, or a skills file lost in a bad image build, kept emitting live
signals off the wrong system prompt with a single WARNING line to show for it.

These tests hold the top-level skills to the same rule as the specialists. They
resolve through the production path: a real product spec and a real loaded
template with one ``ai.skills`` field repointed, which is exactly the shape of the
config fault being guarded.
"""

from dataclasses import replace

import pytest

from booksmart.ai.prompt_builder import PromptBuilder
from booksmart.products import get_product_by_root
from booksmart.products.templates import load_product_template


def _builder_with_skill(field: str, path: str) -> PromptBuilder:
    """A real GC builder with one ``ai.skills`` field repointed at ``path``."""
    spec = get_product_by_root("GC")
    template = load_product_template(spec)
    skills = replace(template.ai.skills, **{field: path})
    return PromptBuilder(spec=spec, template=replace(template, ai=replace(template.ai, skills=skills)))


def test_missing_skill_file_raises():
    """A configured path that does not exist is a config fault, not a default.

    Matches on ``template ai.skills path``, not on the filename: an open() of a
    missing file raises ``FileNotFoundError`` naming the path all by itself, so a
    filename match would pass with this guard deleted. The guard earns its place
    by naming the template field that carries the bad value, which is what turns
    the traceback into a config fix.
    """
    pb = _builder_with_skill("trader", "skills/gc/no-such-skill.md")
    with pytest.raises(FileNotFoundError, match=r"template ai\.skills path"):
        pb._load_skill("trader_expert")


def test_empty_skill_file_raises(tmp_path):
    """A present but empty file is the same fault: an empty prompt must not ship."""
    empty = tmp_path / "empty_skill.md"
    empty.write_text("   \n\n", encoding="utf-8")
    pb = _builder_with_skill("macro", str(empty))
    with pytest.raises(FileNotFoundError, match="empty"):
        pb._load_skill("market_macro")


def test_signal_prompt_refuses_the_generic_persona():
    """The production path fails rather than degrading to the in-code persona.

    Before the fix this returned a system prompt starting "You are a precision
    gold futures (GC) signal generator." - the 9-line built-in - in place of the
    several-hundred-line ``skills/gc/trader_expert.md``.
    """
    pb = _builder_with_skill("trader", "skills/gc/no-such-skill.md")
    with pytest.raises(FileNotFoundError):
        pb.build_signal_prompt({"instrument": "GCM6"})


def test_uoa_interpretation_is_not_silently_dropped():
    """A missing options skill must not quietly remove the UOA guidance block."""
    pb = _builder_with_skill("options", "skills/gc/no-such-skill.md")
    with pytest.raises(FileNotFoundError):
        pb.build_signal_prompt({"instrument": "GCM6"}, uoa_context="CALL SWEEP 3050")


def _reset_specialist_caches():
    """``load_specialist_prompt`` is lru_cached over a module-level PromptBuilder."""
    from booksmart.ai.specialists import registry

    registry.load_specialist_prompt.cache_clear()
    registry._PROMPTS._skills_cache.clear()


@pytest.mark.parametrize("make_empty_file", [False, True], ids=["missing", "empty"])
def test_load_specialist_prompt_refuses_a_missing_or_empty_file(
    tmp_path, monkeypatch, make_empty_file
):
    """The specialists boundary keeps refusing an unusable prompt.

    ``registry.load_specialist_prompt`` used to carry its own
    ``if not text or not text.strip()`` check, which was reachable only because
    ``_load_skill`` returned ``""``. Now that ``_load_skill`` raises, that check
    could never fire and was deleted, so this pins the boundary contract instead
    of leaving it stated in unreachable code.

    The match is on ``_load_skill``'s wording, which records WHICH layer enforces
    the rule now; a test that only asserted the exception type would pass whether
    the deleted duplicate were restored or not.
    """
    from booksmart.ai import prompt_builder as pb_mod

    if make_empty_file:
        (tmp_path / "specialists").mkdir()
        (tmp_path / "specialists" / "svi.md").write_text("  \n", encoding="utf-8")

    monkeypatch.setattr(pb_mod, "SKILLS_DIR", tmp_path)
    _reset_specialist_caches()
    try:
        with pytest.raises(FileNotFoundError, match="skills file for"):
            from booksmart.ai.specialists import load_specialist_prompt

            load_specialist_prompt("svi")
    finally:
        _reset_specialist_caches()


def test_configured_skills_still_load():
    """Positive control, built from the real templates, not from a loosened guard.

    Every path the shipped templates name resolves and carries content, so the
    guard above cannot be passing merely because it rejects everything.
    """
    for root in ("GC", "ES", "NQ"):
        spec = get_product_by_root(root)
        pb = PromptBuilder(spec=spec, template=load_product_template(spec))
        for name in ("market_macro", "trader_expert", "options_flow"):
            text = pb._load_skill(name)
            assert text.strip(), f"{root}/{name} loaded empty"

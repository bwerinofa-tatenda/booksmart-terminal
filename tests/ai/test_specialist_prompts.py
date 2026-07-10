"""Phase 0.1 — tracked, Docker-visible specialist prompts.

Asserts all 8 runtime prompts load non-empty, exceed 500 chars (no empty/garbage
ship), and resolve under ``SKILLS_DIR`` (Docker-copied) — never under the
gitignored ``docs/``.
"""

from __future__ import annotations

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

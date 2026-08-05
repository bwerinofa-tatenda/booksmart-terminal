"""Council #8 — the mech switches are only safe in certain combinations.

Each of the three flags removes one LLM dependency and each was verified on its
own. They are set independently by env, though, and nothing at their use sites
can see the others: ``mech_dimensions_enabled`` is handed to the specialist
orchestrator, ``mech_candidate_enabled`` to the prod one, ``brief_mode`` decides
whether the synthesizer's directive is used at all. The bad combinations produce
signals that an LLM decided, stamped ``provider='mech'``, with the micro skipped
and the veto retired — and they fail SILENTLY.

These pin the refusal at construction, which is the last point before a
container boots into one of them.
"""

from __future__ import annotations

import pytest

from booksmart.config import AIConfig


def _detach(monkeypatch) -> None:
    """Ignore the developer's .env — this suite is about explicit combinations."""
    for var in (
        "AI_MECH_CANDIDATE_ENABLED",
        "AI_MECH_DIMENSIONS_ENABLED",
        "AI_BRIEF_MODE",
    ):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setitem(AIConfig.model_config, "env_file", None)


def test_the_default_configuration_is_accepted(monkeypatch):
    """All three at their defaults must construct — otherwise every other test
    here would pass for the wrong reason and prod would refuse to start."""
    _detach(monkeypatch)
    config = AIConfig()
    assert config.mech_candidate_enabled is False
    assert config.mech_dimensions_enabled is False


def test_the_full_mechanical_combination_is_accepted(monkeypatch):
    """The combination the sprint is switching ON is not what is being refused."""
    _detach(monkeypatch)
    config = AIConfig(
        mech_candidate_enabled=True,
        mech_dimensions_enabled=True,
        brief_mode="mech",
    )
    assert config.mech_candidate_enabled is True


def test_mech_shadow_is_accepted_as_well(monkeypatch):
    """``mech_shadow`` also makes the synthesizer canonical (it only adds the
    reference brain call), so it is a legal producer mode."""
    _detach(monkeypatch)
    assert AIConfig(
        mech_candidate_enabled=True,
        mech_dimensions_enabled=True,
        brief_mode="mech_shadow",
    ).brief_mode == "mech_shadow"


@pytest.mark.parametrize("mode", ["llm", "shadow"])
def test_the_candidate_producer_is_refused_where_the_brain_writes_the_directive(
    monkeypatch, mode
):
    """In ``llm``/``shadow`` the mech override is WITHHELD — the brain writes the
    ``<brief_directive>``. Build a candidate from it and an LLM decided the trade.
    """
    _detach(monkeypatch)
    with pytest.raises(ValueError, match="AI_BRIEF_MODE"):
        AIConfig(
            mech_candidate_enabled=True,
            mech_dimensions_enabled=True,
            brief_mode=mode,
        )


def test_the_candidate_producer_is_refused_without_the_mechanical_dimensions(
    monkeypatch,
):
    """Without the dimensions the directive is mechanical only in its RULES.

    Every rule is a predicate over the panel's findings; leave those coming from
    the model chain and the candidate's direction and conviction still come from
    the LLM the switch claims to have removed.
    """
    _detach(monkeypatch)
    with pytest.raises(ValueError, match="AI_MECH_DIMENSIONS_ENABLED"):
        AIConfig(
            mech_candidate_enabled=True,
            mech_dimensions_enabled=False,
            brief_mode="mech",
        )


def test_the_dimensions_alone_are_not_refused(monkeypatch):
    """Phase 4a shipped the dimensions independently and they are safe alone —
    the refusal is scoped to what the CANDIDATE producer needs, not a blanket
    "all three or none"."""
    _detach(monkeypatch)
    config = AIConfig(mech_dimensions_enabled=True, brief_mode="llm")
    assert config.mech_dimensions_enabled is True


def test_the_refusal_reads_from_the_environment_too(monkeypatch):
    """The combination arrives by env in production, not by keyword."""
    _detach(monkeypatch)
    monkeypatch.setenv("AI_MECH_CANDIDATE_ENABLED", "true")
    monkeypatch.setenv("AI_MECH_DIMENSIONS_ENABLED", "true")
    monkeypatch.setenv("AI_BRIEF_MODE", "llm")
    with pytest.raises(ValueError, match="AI_BRIEF_MODE"):
        AIConfig()

"""P4 step 1: the bias ledger's configuration surface.

Red first. Three things are pinned here and each exists to stop a specific
failure this repo has already had.

1. The emission breaker defaults OFF. P4 wires the emission predicate,
   evaluates it and logs it; nothing reaches a trader until P7. Where the flag
   LIVES is DE-24 and is deliberately NOT settled here: D390 records that the
   session shipping a flag does not get to choose its home, and this is that
   session. The `Settings` field is the provisional home by D390's precedent,
   not a decision.

2. An unknown key inside `episodes:` is a hard error, matching every other
   template section (`_section` in products/templates.py).

3. Every detector's `episode_type` resolves to a weight. This is the arm that
   fails when a seventh detector lands without one, rather than the ledger
   silently scoring it at zero.

No `config/templates/*.yaml` file is edited by this step. `load_template`
raises `TemplateError` on an unknown top-level SECTION, and `config/` is a live
bind mount, so an `episodes:` block written ahead of the image that parses it
crash-loops every process that starts after it. Code ships first and the YAML
follows the rebuild, which is D386's precedent.
"""

from __future__ import annotations

import pytest
from booksmart.episodes.ledger import LedgerConfig

from booksmart.config import Settings, load_episodes_config
from booksmart.products.templates import TemplateError, load_template

# The six detectors P2 and P3 shipped, by the `episode_type` each one declares.
EPISODE_TYPES = (
    "STOP_RUN_RECLAIM",
    "BREAK_ACCEPT",
    "FLOW_ABSORPTION",
    "LOADING_AGGRESSIVE",
    "LOADING_PASSIVE",
    "LEVEL_RESOLUTION",
)


def test_emission_breaker_defaults_off():
    """Off at merge. P4 evaluates and logs the predicate; it emits nothing."""
    assert Settings().episode_emission_enabled is False


def test_emission_breaker_binds_to_its_env_var(monkeypatch):
    """The name an operator would have to set is the one that has to work.

    Pinned rather than assumed: `episode_log_enabled` shipped with a mutation
    survivor because an arm matched the field name without proving the binding.
    """
    monkeypatch.setenv("EPISODE_EMISSION_ENABLED", "true")
    assert Settings().episode_emission_enabled is True


def test_defaults_are_the_shipped_priors():
    """The priors are stated constants (locked decision 6), logged, and are the
    thing P5's scorer moves away from. None of them is measured yet."""
    config = load_episodes_config(None)
    assert config == LedgerConfig()
    assert config.decay_half_life_s == 1800.0
    assert config.freshness_window_s == 900.0
    assert config.conviction_threshold == 0.60


def test_freshness_window_is_tighter_than_the_half_life():
    """Otherwise the AND limb is not a constraint.

    The emission rule is "conviction is high AND a fresh episode confirms". A
    freshness window wider than the half-life admits every episode still
    carrying meaningful weight, so the second limb stops discriminating and the
    rule collapses back to the conviction threshold alone - which is the
    'right signal, wrong timing' bug the phase exists to fix.
    """
    config = LedgerConfig()
    assert config.freshness_window_s < config.decay_half_life_s


@pytest.mark.parametrize("episode_type", EPISODE_TYPES)
def test_every_detector_type_has_a_weight(episode_type):
    assert LedgerConfig().weight_for(episode_type) > 0.0


def test_an_unknown_episode_type_raises_rather_than_scoring_zero():
    """A seventh detector reaching the ledger with no weight is a defect, and a
    silent zero would make it look like an episode that simply did not move the
    case. Fail where it can be seen."""
    with pytest.raises(KeyError, match="NOT_A_PATTERN"):
        LedgerConfig().weight_for("NOT_A_PATTERN")


def test_template_section_overrides_the_default(tmp_path):
    p = tmp_path / "t.yaml"
    p.write_text("episodes:\n  conviction_threshold: 0.75\n", encoding="utf-8")
    config = load_episodes_config(load_template(p))
    assert config.conviction_threshold == 0.75
    # Untouched keys keep the prior rather than resetting to zero.
    assert config.decay_half_life_s == 1800.0


def test_unknown_key_in_episodes_section_rejected(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text("episodes:\n  not_a_field: 1\n", encoding="utf-8")
    with pytest.raises(TemplateError, match="unknown key"):
        load_template(p)


def test_no_shipped_template_carries_an_episodes_block():
    """The deploy-ordering guard, as a test rather than as a comment.

    `config/templates/` is a live bind mount and `load_template` hard-errors on
    an unknown section, so a block committed here before the parser is deployed
    crash-loops the running image. This arm fails the moment someone adds one.
    Delete it in the commit that adds the blocks, after the parser is live.
    """
    from booksmart.products.templates import TEMPLATES_DIR

    for path in sorted(TEMPLATES_DIR.glob("*.yaml")):
        assert "\nepisodes:" not in path.read_text(encoding="utf-8"), path.name

"""P4 step 1: the bias ledger's configuration surface.

Red first. Three things are pinned here and each exists to stop a specific
failure this repo has already had.

1. Two breakers, both on the product template and neither in `Settings`, which
   is DE-24 (D439). `emission_enabled` defaults OFF because arming is a
   delivery decision; `log_enabled` defaults ON because a layer that publishes
   nothing produces no evidence while it is off. The arms below pin both new
   homes AND that both old ones are gone.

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

import importlib
import pkgutil

import pytest

from booksmart.config import Settings, load_episodes_config
from booksmart.episodes import detectors as detectors_package
from booksmart.episodes.base import EpisodeDetector
from booksmart.episodes.ledger import _WEIGHT_FIELDS, LedgerConfig
from booksmart.products.templates import TemplateError, load_template


def _declared_episode_types() -> frozenset[str]:
    """Every `episode_type` any detector class declares, read off the modules.

    Derived rather than hand-copied, and the distinction is the whole point:
    a seventh detector landing without a weight has to fail the arm below on
    its own, which a literal tuple in a test file cannot do because whoever
    adds the detector has no reason to open this file.

    Two things the walk gets right that the obvious version does not. It
    imports every module in the package first, because `__subclasses__` only
    sees what some import has already reached, and `detectors/__init__.py`
    exports the composed `LoadingDetector` rather than the two classes that
    declare the loading types. And it recurses, because `_AggressiveLoading`
    and `_PassiveLoading` subclass `_CampaignDetector`, not `EpisodeDetector`
    directly, so a single `__subclasses__()` call drops both.

    `vars(cls)` rather than `cls.episode_type` so the base's empty default and
    `_CampaignDetector`'s inherited blank are skipped without naming either.
    """
    for module_info in pkgutil.iter_modules(detectors_package.__path__):
        importlib.import_module(f"{detectors_package.__name__}.{module_info.name}")

    def walk(cls: type) -> set[str]:
        found: set[str] = set()
        for subclass in cls.__subclasses__():
            # Test doubles elsewhere in the suite subclass the base too, and
            # collection order decides whether they are imported yet. Scope to
            # the package so this arm does not depend on it.
            if subclass.__module__.startswith(detectors_package.__name__):
                declared = vars(subclass).get("episode_type", "")
                if declared:
                    found.add(declared)
            found |= walk(subclass)
        return found

    return frozenset(walk(EpisodeDetector))


EPISODE_TYPES = tuple(sorted(_declared_episode_types()))


def test_emission_breaker_defaults_off():
    """Off with no template, so a product that says nothing emits nothing."""
    assert load_episodes_config(None).emission_enabled is False


def test_the_template_arms_the_breaker(tmp_path):
    """The new home, and the value an operator would actually write.

    `true` rather than `false`, because a default of False makes the off case
    pass on a loader that ignores the key entirely.
    """
    p = tmp_path / "armed.yaml"
    p.write_text("episodes:\n  emission_enabled: true\n", encoding="utf-8")
    assert load_episodes_config(load_template(p)).emission_enabled is True


def test_the_template_can_also_disarm_it(tmp_path):
    """`_pick` skips a `None`, so a False has to be distinguished from absent.

    An explicit `false` in a product's block is how a breaker gets thrown while
    another product stays armed. If `_pick` treated falsey as unset it would
    still pass the default-off arm above while silently refusing to disarm.
    """
    p = tmp_path / "disarmed.yaml"
    p.write_text(
        "episodes:\n  emission_enabled: false\n  conviction_threshold: 0.75\n",
        encoding="utf-8",
    )
    config = load_episodes_config(load_template(p))
    assert config.emission_enabled is False
    # The control: the section WAS read, so the False above is a value and not
    # a section the loader skipped.
    assert config.conviction_threshold == 0.75


def test_the_log_breaker_defaults_on():
    """ON with no template: the opposite default to emission, per D390."""
    assert load_episodes_config(None).log_enabled is True


def test_the_template_can_disarm_the_log_breaker(tmp_path):
    """A template `false` beating a TRUTHY default, which is new here.

    The first field defaulting True, so it is where `_pick`'s `is not None`
    stops agreeing with a bare truthiness test. Kills mutant M7 (D439).
    """
    p = tmp_path / "log-off.yaml"
    p.write_text(
        "episodes:\n  log_enabled: false\n  conviction_threshold: 0.75\n",
        encoding="utf-8",
    )
    config = load_episodes_config(load_template(p))
    assert config.log_enabled is False
    # The control: the section WAS read, so the False is a value, not a skip.
    assert config.conviction_threshold == 0.75


@pytest.mark.parametrize(
    ("env_name", "field"),
    [
        ("EPISODE_EMISSION_ENABLED", "episode_emission_enabled"),
        ("EPISODE_LOG_ENABLED", "episode_log_enabled"),
    ],
)
def test_the_env_var_home_is_gone(monkeypatch, env_name, field):
    """Replace, do not accumulate: two homes for one breaker is worse than one.

    `Settings` carries `extra: "ignore"`, so a leftover variable is swallowed
    rather than raising: the operator sets the name they remember, sees no
    error, and believes the breaker is where they left it.
    """
    monkeypatch.setenv(env_name, "true")
    assert not hasattr(Settings(), field)


@pytest.mark.parametrize(
    "field",
    ["emission_enabled", "log_enabled", "fade_promoted_break_accept", "file_break_accept"],
)
def test_a_flag_value_that_is_not_a_bool_is_refused(field):
    """The YAML foot-gun, and it is specific to these fields being bools.

    `_section` validates key NAMES only and `_pick` takes anything that is not
    None, so `emission_enabled: "false"` - quoted, which YAML reads as a string
    rather than as a bool - arrives as a truthy `"false"` and ARMS the product.
    Every other template key is numeric, where a wrong value is caught by its
    range check; a bool has no range, so the type is the check.
    """
    with pytest.raises(ValueError, match=field):
        LedgerConfig(**{field: "false"})


def test_the_fade_defaults_on():
    assert load_episodes_config(None).fade_promoted_break_accept is True


def test_the_template_can_turn_the_fade_off(tmp_path):
    path = tmp_path / "fade-off.yaml"
    path.write_text(
        "episodes:\n  fade_promoted_break_accept: false\n  conviction_threshold: 0.75\n",
        encoding="utf-8",
    )
    config = load_episodes_config(load_template(path))
    assert config.fade_promoted_break_accept is False
    assert config.conviction_threshold == 0.75


def test_a_template_that_omits_the_fade_key_keeps_the_fade_on(tmp_path):
    path = tmp_path / "fade-unset.yaml"
    path.write_text("episodes:\n  conviction_threshold: 0.75\n", encoding="utf-8")
    config = load_episodes_config(load_template(path))
    assert config.fade_promoted_break_accept is True
    assert config.conviction_threshold == 0.75


def test_break_accept_filing_defaults_on():
    assert load_episodes_config(None).file_break_accept is True


def test_the_template_can_turn_break_accept_filing_off(tmp_path):
    path = tmp_path / "filing-off.yaml"
    path.write_text(
        "episodes:\n  file_break_accept: false\n  conviction_threshold: 0.75\n",
        encoding="utf-8",
    )
    config = load_episodes_config(load_template(path))
    assert config.file_break_accept is False
    assert config.conviction_threshold == 0.75


def test_a_template_that_omits_the_filing_key_keeps_filing_on(tmp_path):
    path = tmp_path / "filing-unset.yaml"
    path.write_text("episodes:\n  conviction_threshold: 0.75\n", encoding="utf-8")
    config = load_episodes_config(load_template(path))
    assert config.file_break_accept is True
    assert config.conviction_threshold == 0.75


def test_defaults_are_the_shipped_priors():
    """The priors are stated constants (locked decision 6), logged, and are the
    thing P5's scorer moves away from. None of them is measured yet."""
    config = load_episodes_config(None)
    assert config == LedgerConfig()
    assert config.decay_half_life_s == 1800.0
    assert config.freshness_window_s == 900.0
    assert config.conviction_threshold == 0.60
    # Added after a mutation pass: `epsilon: 0.005 -> 0.004` survived the whole
    # suite. It sets the prune floor, the changelog's suppression threshold and
    # the residual's reporting threshold at once, and every arm reading it
    # derives its own bounds from it, so this line is what pins the value.
    assert config.epsilon == 0.005
    assert config.invalidated_fraction == 0.5
    # P7's emission budget, and it is not fitted to anything: D433 measured
    # zero emissions at this threshold. It bounds a burst; a sustained fault is
    # what the breaker is for.
    assert config.max_emissions_per_session == 3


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


def test_a_contribution_pruned_before_the_window_closes_is_refused():
    """The prune and the freshness limb are two windows, and the shorter wins.

    `_prune` drops a contribution under `epsilon`; `_fresh_confirmation` reads
    the survivors for a contradiction inside `freshness_window_s`. An epsilon
    that outruns the window hides an INVALIDATION from the veto while it is
    still fresh. Every field is in range on its own, so no per-field bound
    catches it. Margin and derivation: D457.

    The boundary is EXCLUSIVE. Survival exactly equal to the window is safe,
    since the contribution is pruned as the window closes rather than inside
    it. Pinning that takes exact arithmetic: `boundary` below lands at
    899.9999999999998 and raises, so an arm built from it reads the comparison
    as `<=` and pins the opposite of the truth.
    """
    defaults = LedgerConfig()
    smallest = (
        min(getattr(defaults, f) for f in _WEIGHT_FIELDS.values())
        * defaults.invalidated_fraction
    )
    # The epsilon at which that contribution decays out exactly as the window
    # closes. Derived rather than written down, so a moved prior moves the arms.
    boundary = smallest * 2 ** (-defaults.freshness_window_s / defaults.decay_half_life_s)

    assert LedgerConfig(epsilon=boundary * 0.99).epsilon < smallest
    with pytest.raises(ValueError, match="freshness_window_s"):
        LedgerConfig(epsilon=boundary * 1.01)

    # ON the boundary, which the two arms above only straddle. `log2` is exact
    # only on a power of two, so halving `smallest` is the one epsilon whose
    # survival lands on the window; the half-life moves to put it there.
    exact = LedgerConfig(epsilon=smallest / 2, decay_half_life_s=900.0)
    assert exact.freshness_window_s == exact.decay_half_life_s

    # The smallest weight is READ, not assumed. At the defaults it happens to
    # be `weight_loading_passive`, so a hardcoded 0.05 passes every other arm.
    with pytest.raises(ValueError, match="freshness_window_s"):
        LedgerConfig(weight_loading_passive=0.008)

    # Zero prunes nothing, so nothing can vanish from the veto and the guard
    # must skip rather than divide by it. Dropping that guard survived every
    # arm above; this is the arm the mutation pass asked for. D457.
    assert LedgerConfig(epsilon=0.0).epsilon == 0.0


def test_the_walk_finds_the_types_declared_below_the_top_level():
    """The derivation's own guard, and it pins the case that breaks it.

    Four of the six types are declared on a class the package exports.
    `LOADING_AGGRESSIVE` and `LOADING_PASSIVE` are not: they sit on
    `_AggressiveLoading` and `_PassiveLoading`, which are private, are not
    exported, and subclass `_CampaignDetector` rather than `EpisodeDetector`.
    A walk that stops at one level of `__subclasses__`, or that reads only
    what `detectors/__init__.py` exports, returns four and the parametrized
    arm below then passes while covering two thirds of the detectors.

    An empty or near-empty walk is the other silent failure: `parametrize`
    over an empty tuple collects zero tests and reports no failure at all.
    """
    declared = _declared_episode_types()
    assert {"LOADING_AGGRESSIVE", "LOADING_PASSIVE"} <= declared
    assert len(declared) == 7


@pytest.mark.parametrize("episode_type", EPISODE_TYPES)
def test_every_detector_type_has_a_weight(episode_type):
    assert LedgerConfig().weight_for(episode_type) > 0.0


def test_an_unknown_episode_type_raises_rather_than_scoring_zero():
    """A seventh detector reaching the ledger with no weight is a defect, and a
    silent zero would make it look like an episode that simply did not move the
    case. Fail where it can be seen."""
    with pytest.raises(KeyError, match="NOT_A_PATTERN"):
        LedgerConfig().weight_for("NOT_A_PATTERN")


def test_the_shipped_weights_are_the_ones_written_down():
    """Every weight as a literal, because `> 0.0` pins none of them.

    The arm above proves each type resolves to something. Four of the six
    weights were pinned by nothing else at all, so any of them could be
    edited to any positive number and the whole suite stayed green. That
    matters more here than it looks: these are stated priors under locked
    decision 6, they are what P5's scorer will be measured as having moved
    away from, and a silent edit between now and then destroys the baseline
    rather than showing up as a failure.

    The two equal-looking pairs are why this is a dict of literals and not
    an ordering: `weight_for` reaches each one through `_WEIGHT_FIELDS`, and
    swapping two entries in that mapping is invisible wherever the two
    weights happen to be equal. Passive loading is the only value the table
    separates, so it is the only swap an ordering arm could ever catch.
    """
    config = LedgerConfig()
    assert {t: config.weight_for(t) for t in EPISODE_TYPES} == {
        "BREAK_ACCEPT": 0.10,
        "FAILED_AUCTION": 0.10,
        "FLOW_ABSORPTION": 0.08,
        "LEVEL_RESOLUTION": 0.08,
        "LOADING_AGGRESSIVE": 0.08,
        "LOADING_PASSIVE": 0.05,
        "STOP_RUN_RECLAIM": 0.10,
    }


def test_lifted_size_outweighs_resting_size():
    """The one weight ordering the table actually asserts, kept as its own arm.

    Resting size can be pulled; lifted size is already spent. The literal
    dict above would keep passing if both values moved together, which is
    exactly what a later tuning pass would do, so state the relation as well
    as the numbers. This is the shape locked decision 7's other orderings
    take once the row carries the fields to discriminate them.
    """
    config = LedgerConfig()
    assert config.weight_loading_aggressive > config.weight_loading_passive


@pytest.mark.parametrize(
    ("field", "value", "why"),
    [
        # ZeroDivisionError inside `decayed` on the first episode, caught by
        # `_feed_ledger` and logged once per episode forever. The ledger is
        # dead and the process is healthy, which is the worst pairing.
        ("decay_half_life_s", 0.0, "zero half-life divides by zero"),
        # `0.5 ** (dt / -1800)` is `2 ** (dt / 1800)`, so evidence GROWS with
        # age, the score pins at 1.0 permanently and `_prune` never prunes
        # because magnitudes only increase.
        ("decay_half_life_s", -1800.0, "negative half-life grows evidence"),
        # Nothing is ever inside the window, so the confirm limb can never be
        # satisfied and the gate is off in a way no log line distinguishes
        # from tape that simply produced no fresh episode.
        ("freshness_window_s", -1.0, "negative window admits nothing"),
        # An INVALIDATED episode would file POSITIVE evidence and could then
        # satisfy the confirm limb, which is exactly what locked decision 7
        # forbids: a high long case confirmed at the moment a long failed.
        ("invalidated_fraction", -0.5, "negative fraction inverts an invalidation"),
        # An invalidation counting for more than the promotion it reverses.
        ("invalidated_fraction", 1.5, "fraction above one outweighs a promotion"),
        # Zero is refused rather than merely useless, and the reason is the
        # freshness limb rather than the score. A zero-weight contribution
        # still enters the case, and `_fresh_confirmation` separates evidence
        # for from evidence against by SIGN - so a zero sits on neither side,
        # and one relational operator decides whether an invalidation that
        # files nothing can nonetheless confirm the side it invalidated.
        # Wanting invalidations not to count is EXPIRED's semantics, which is
        # `_signed_weight` returning None, not a weight of zero.
        ("invalidated_fraction", 0.0, "zero files a contribution with no sign"),
        # Fires on every episode regardless of the case.
        ("conviction_threshold", 0.0, "zero threshold is always met"),
        # Never fires, and reads identically to quiet tape in the log.
        ("conviction_threshold", 1.01, "threshold above one is never met"),
        # Nothing is ever pruned and every move is reportable.
        ("epsilon", -0.001, "negative epsilon prunes nothing"),
        # A type that files no evidence at all, presenting as a pattern that
        # fires and never moves the score.
        ("weight_break_accept", 0.0, "zero weight files nothing"),
        # Evidence FOR the case filed against it.
        ("weight_stop_run_reclaim", -0.10, "negative weight files the wrong way"),
        # A budget of zero is the breaker spelled somewhere the breaker is not,
        # so the gate would arm, log that it armed, and deliver nothing.
        ("max_emissions_per_session", 0, "zero budget emits nothing"),
    ],
)
def test_a_prior_outside_its_range_is_refused(field, value, why):
    """Range validation, because `_section` only checks key NAMES.

    `products/templates.py` validates that a key exists on the section and
    `_pick` takes anything that is not `None`, so every value here is
    reachable from a future `episodes:` block. None of them raises where it is
    used: each one produces a ledger that runs, logs, and is wrong, and three
    of them produce one that is silently dead while the process stays healthy.

    Refused at construction so a bad block fails the boot it ships on rather
    than the first episode after it. That is the louder failure and the one
    an operator can act on.
    """
    with pytest.raises(ValueError, match=field):
        LedgerConfig(**{field: value})


def test_the_shipped_defaults_pass_their_own_validation():
    """The positive control, and it is not free: validation written against
    the priors could exclude a bound one of them sits exactly on."""
    assert LedgerConfig().conviction_threshold == 0.60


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


def test_failed_auction_carries_its_own_weight():
    assert LedgerConfig().weight_for("FAILED_AUCTION") == 0.10


def test_the_template_can_move_the_failed_auction_weight(tmp_path):
    p = tmp_path / "fa.yaml"
    p.write_text("episodes:\n  weight_failed_auction: 0.25\n", encoding="utf-8")
    assert load_episodes_config(load_template(p)).weight_for("FAILED_AUCTION") == 0.25


def test_main_builds_the_ledger_from_the_product_template():
    """The last leg of the template path, and the only one nothing pinned.

    `test_template_section_overrides_the_default` proves the loader reads a
    section. Nothing proved `main.py` hands it one: mutating that call site to
    `load_episodes_config(None)` killed no test.

    Zero impact today, because no template carries an `episodes:` block, so
    both branches produce identical defaults - which is also why the mutation
    is invisible. It becomes real in the commit that adds the YAML, at which
    point a per-product weight set would silently not reach the running ledger
    and all three products would score on the GC defaults. That commit is the
    declared next step, so the arm is worth having before it rather than after.

    Read off the AST rather than by importing `main`, which builds a process.
    The precedent is `test_the_episode_layer_imports_no_delivery_path`.
    """
    import ast
    from pathlib import Path

    main_py = Path(__file__).resolve().parents[2] / "src" / "booksmart" / "main.py"
    tree = ast.parse(main_py.read_text(encoding="utf-8"))

    calls = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "BiasLedger"
    ]
    assert len(calls) == 1, "more than one construction site, so this arm is blind"

    config_args = [kw.value for kw in calls[0].keywords if kw.arg == "config"]
    assert len(config_args) == 1
    loader = config_args[0]
    assert isinstance(loader, ast.Call)
    assert isinstance(loader.func, ast.Name)
    assert loader.func.id == "load_episodes_config"
    # The whole point: the argument is the product's template, not `None`.
    assert [ast.unparse(arg) for arg in loader.args] == ["analysis_template"]


def test_main_reads_the_breaker_from_the_template_config():
    """P7.4a's last leg, blind for the same reason as the two arms around it.

    The loader arms are unit tests of the loader. Nothing proves the RUNNER is
    handed the template's answer: while `Settings` still carried the field, both
    spellings evaluated to False and the whole suite stayed green either way.
    That equivalence ends the moment a template arms a product, at which point
    the wrong spelling reads an env var nobody set and GC never emits, with the
    gate logging that it armed.

    Read off the AST rather than by importing `main`, which builds a process.
    """
    import ast
    from pathlib import Path

    main_py = Path(__file__).resolve().parents[2] / "src" / "booksmart" / "main.py"
    tree = ast.parse(main_py.read_text(encoding="utf-8"))

    built = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "EpisodeRunner"
    ]
    assert len(built) == 1, "more than one construction site, so this arm is blind"

    flags = [kw.value for kw in built[0].keywords if kw.arg == "emission_enabled"]
    assert [ast.unparse(f) for f in flags] == [
        "lambda: bias_ledger.config.emission_enabled"
    ]


def test_main_subscribes_the_emission_service_to_the_bus():
    """The last leg again, one layer further on, and blind for the same reason.

    A service constructed and never subscribed reaches no bus, so an armed
    decision is published to nobody and P8 scores an empty table. Nothing about
    the running process would say so: the gate still logs that it armed.

    Read off the AST rather than by importing `main`, which builds a process.
    """
    import ast
    from pathlib import Path

    main_py = Path(__file__).resolve().parents[2] / "src" / "booksmart" / "main.py"
    tree = ast.parse(main_py.read_text(encoding="utf-8"))

    built = [
        node
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name)
        and node.func.id == "EpisodeEmissionService"
    ]
    assert len(built) == 1, "more than one construction site, so this arm is blind"
    # P7.3: subscribed and wired to nothing is the same silent leg one further
    # on, so the delivery target is pinned here rather than in a comment.
    assert "deliver" in {kw.arg for kw in built[0].keywords}

    subscribed = [
        ast.unparse(node)
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "subscribe"
        and ast.unparse(node.func.value) == "emission_service"
    ]
    assert subscribed == ["emission_service.subscribe(event_bus)"]
